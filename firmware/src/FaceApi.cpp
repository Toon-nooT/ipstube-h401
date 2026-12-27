#include "FaceApi.h"

#include <Arduino.h>
#include <ArduinoJson.h>
#include <ESPAsyncWebServer.h>
#include <LittleFS.h>
#include <algorithm>
#include <dirent.h>
#include <sys/stat.h>
#include <time.h>
#include <vector>
#include "Archives.h"
#include "Diagnostics.h"
#include "FaceRotation.h"
#include "IPSClock.h"
#include "ImageStore.h"
#include "ImageUnpacker.h"
#include "LiveClock.h"

extern size_t fsTotalBytes();
extern size_t fsFreeBytes();
extern void fsChanged();
extern void uploadComesIn(AsyncWebServerRequest *request, bool first, bool update);
extern String nextInRotation();
extern void filesChanged(const String &dir, const String &name, bool uploaded);

static const char *const DIRECTORY = "/ips/faces/";
static const char *const tempFile = "/ips/api_upload.tmp";	// So an upload that fails doesn't cost the face it was replacing
static const size_t SPARE = 8192;		// Of the file system, for directories
static const size_t MOST_REMOVED = 12;	// By one upload. More than that isn't making room, it's a mistake.
static const time_t KNOWN = 1600000000;	// Before this, the clock didn't know the time when the file was written

struct Face {
	String name;
	size_t size;
	time_t uploaded;

	size_t room() const { return (size + 4095) / 4096 * 4096; }	// Whole blocks
};

// The oldest first, so that's the order in which they make room
static std::vector<Face> uploadedFaces() {
	std::vector<Face> faces;
	String path = String("/littlefs") + DIRECTORY;
	DIR *dir = opendir(path.substring(0, path.length() - 1).c_str());
	while (struct dirent *entry = dir != NULL ? readdir(dir) : NULL) {
		String name = Archives::nameOf(entry->d_name);
		struct stat info;
		if (name.length() > 0 && stat((path + entry->d_name).c_str(), &info) == 0) {
			faces.push_back({ name, (size_t)info.st_size, info.st_mtime > KNOWN ? info.st_mtime : 0 });
		}
	}
	if (dir != NULL) {
		closedir(dir);
	}
	std::sort(faces.begin(), faces.end(), [](const Face &a, const Face &b) {
		return a.uploaded != b.uploaded ? a.uploaded < b.uploaded : a.name < b.name;
	});
	return faces;
}

static bool isLive(const String &name) {
	return LiveClock::ofFace(name.c_str()) != LiveClock::STYLES;
}

static bool exists(const String &name) {
	return name.length() > 0 && name.indexOf('/') < 0 && (isLive(name) || Archives::exists(DIRECTORY, name));
}

static void answer(AsyncWebServerRequest *request, int code, const JsonDocument &doc) {
	String json;
	serializeJson(doc, json);
	AsyncWebServerResponse *response = request->beginResponse(code, "application/json", json + "\n");
	response->addHeader("Cache-Control", "no-store");
	request->send(response);
}

static void refuse(AsyncWebServerRequest *request, int code, const String &why) {
	JsonDocument doc;
	doc["error"] = why;
	answer(request, code, doc);
}

static void handleList(AsyncWebServerRequest *request) {
	JsonDocument doc;
	String showing = IPSClock::getClockFace().value;
	doc["showing"] = showing;
	doc["free"] = fsFreeBytes();
	doc["total"] = fsTotalBytes();

	JsonArray list = doc["faces"].to<JsonArray>();
	std::vector<Face> faces = uploadedFaces();
	for (const Face &face : faces) {
		JsonObject item = list.add<JsonObject>();
		item["name"] = face.name;
		item["live"] = isLive(face.name);
		item["size"] = face.size;
		if (face.uploaded != 0) {
			char when[24];
			struct tm tm;
			localtime_r(&face.uploaded, &tm);
			strftime(when, sizeof(when), "%Y-%m-%dT%H:%M:%S", &tm);
			item["uploaded"] = when;
		} else {
			item["uploaded"] = nullptr;
		}
		item["in_memory"] = ImageStore::has("/ips/cache", face.name);
	}
	for (uint8_t style = 0; style < LiveClock::STYLES; style++) {
		String name = String(LiveClock::nameOf(style)) + "_live";
		if (std::none_of(faces.begin(), faces.end(), [&](const Face &face) { return face.name == name; })) {
			JsonObject item = list.add<JsonObject>();
			item["name"] = name;
			item["live"] = true;
		}
	}
	std::vector<String> turns;
	for (JsonObject item : list) {
		turns.push_back(item["name"].as<String>());
	}
	FaceRotation::filter(turns);	// Reads the file once. They stay in the same order.
	size_t next = 0;
	for (JsonObject item : list) {
		bool on = next < turns.size() && turns[next] == item["name"].as<String>();
		item["rotation"] = on;
		next += on;
	}
	answer(request, 200, doc);
}

// As the button does it: only the name changes here, and the clock task unpacks and saves it, see checkIconPack()
static void show(const String &name) {
	IPSClock::getClockFace().fromString(name);
}

static void handleShow(AsyncWebServerRequest *request) {
	String name = request->arg("name");
	if (!exists(name)) {
		refuse(request, name.length() > 0 ? 404 : 400, name.length() > 0 ? "There's no such clock face" : "The name is missing");
		return;
	}
	show(name);
	JsonDocument doc;
	doc["showing"] = name;
	answer(request, 200, doc);
}

// The tick on the Clock Faces page. The face that's showing stays until the next change.
static void handleRotation(AsyncWebServerRequest *request) {
	String name = request->arg("name"), on = request->arg("on");
	if (name.length() == 0 || (on != "0" && on != "1")) {
		refuse(request, 400, name.length() == 0 ? "The name is missing" : "on has to be 1 or 0");
	} else if (!exists(name)) {
		refuse(request, 404, "There's no such clock face");
	} else if (!FaceRotation::set(name, on == "1")) {
		refuse(request, 500, "Couldn't save it");
	} else {
		fsChanged();
		JsonDocument doc;
		doc["name"] = name;
		doc["rotation"] = on == "1";
		answer(request, 200, doc);
	}
}

static void handleNext(AsyncWebServerRequest *request) {
	String face = nextInRotation();
	if (face.length() == 0) {
		refuse(request, 409, "Rotating is off, or there's no other face in the rotation");
		return;
	}
	JsonDocument doc;
	doc["showing"] = face;
	answer(request, 200, doc);
}

static void handleDelete(AsyncWebServerRequest *request) {
	String name = request->arg("name");
	if (name.length() == 0) {
		refuse(request, 400, "The name is missing");
	} else if (name.indexOf('/') >= 0 || !Archives::exists(DIRECTORY, name)) {
		refuse(request, isLive(name) ? 409 : 404, isLive(name) ? "The live faces are part of the firmware" : "There's no such clock face");
	} else if (!Archives::remove(DIRECTORY, name)) {
		refuse(request, 500, "Couldn't delete it");
	} else {
		fsChanged();
		filesChanged("faces", name, false);
		JsonDocument doc;
		doc["deleted"] = name;
		answer(request, 200, doc);
	}
}

// The upload there is, one at a time. Only the web server's task uses it.
static struct {
	AsyncWebServerRequest *request;
	int code;
	String error, name, ending;
	std::vector<String> removed;
} upload;

static void fail(AsyncWebServerRequest *request, int code, const String &why) {
	upload.code = code;
	upload.error = why;
	if (request->_tempFile) {
		request->_tempFile.close();
		LittleFS.remove(tempFile);
		fsChanged();
	}
}

// Removes the oldest faces until there's this much room. But not the one that's showing, nor the one the clock starts with, and
// none at all if it wouldn't be enough.
static bool makeRoom(size_t needed) {
	size_t room = fsFreeBytes();
	if (needed <= room) {
		return true;
	}
	StringConfigItem stored = IPSClock::getClockFace();
	stored.get();	// During a rotation or a live face it's another one
	std::vector<Face> faces = uploadedFaces();
	faces.erase(std::remove_if(faces.begin(), faces.end(), [&](const Face &face) {
		return face.name == IPSClock::getClockFace().value || face.name == stored.value;
	}), faces.end());
	// One that's being replaced goes anyway
	std::stable_partition(faces.begin(), faces.end(), [](const Face &face) { return face.name == upload.name; });

	size_t can = room;
	for (size_t i = 0; i < faces.size() && i < MOST_REMOVED; i++) {
		can += faces[i].room();
	}
	if (needed > can) {
		return false;
	}
	for (size_t i = 0; i < faces.size() && i < MOST_REMOVED; i++) {
		if (!Archives::remove(DIRECTORY, faces[i].name)) {
			continue;
		}
		fsChanged();
		room += faces[i].room();
		if (faces[i].name != upload.name) {
			upload.removed.push_back(faces[i].name);
			DIAG_EVENT("%s made room for %s", faces[i].name.c_str(), upload.name.c_str());
			filesChanged("faces", faces[i].name, false);
		}
		if (needed <= room && needed <= fsFreeBytes()) {	// Asking the file system takes a while, so not each time
			return true;
		}
	}
	return false;
}

static bool wants(AsyncWebServerRequest *request, const char *what) {
	return request->hasArg(what) && request->arg(what) != "0" && request->arg(what) != "false";
}

static void handleUpload(AsyncWebServerRequest *request, String filename, size_t index, uint8_t *data, size_t len, bool final) {
	uploadComesIn(request, index == 0, false);
	if (index == 0 && upload.request == NULL) {
		upload.request = request;
		upload.code = 200;
		upload.error = "";
		upload.removed.clear();
		upload.name = Archives::nameOf(filename);
		request->onDisconnect([request]() {		// Also when it's done
			if (upload.request == request) {
				if (request->_tempFile) {
					fail(request, 400, "");
				}
				upload.request = NULL;
			}
		});

		if (LittleFS.exists(tempFile)) {	// From an upload that a restart cut short
			LittleFS.remove(tempFile);
			fsChanged();
		}
		const char *ending = Archives::endingFor(data, len);
		size_t needed = request->contentLength() + SPARE;
		if (ending == NULL || !filename.endsWith(ending)) {
			fail(request, 415, "It has to be a .tar.gz, or on a clock with extra memory a .tar.xz");
		} else if (!ImageUnpacker::isValidName(upload.name)) {
			fail(request, 415, "The name is too long, or has characters that aren't allowed");
		} else if (!wants(request, "make_room") && needed > fsFreeBytes()) {
			fail(request, 507, "Not enough space. With make_room=1 the oldest faces make room.");
		} else if (!makeRoom(needed)) {
			fail(request, 507, "Not enough space, not even without the oldest faces");
		} else {
			upload.ending = ending;
			request->_tempFile = LittleFS.open(tempFile, "w");
			if (!request->_tempFile) {
				fail(request, 500, "Couldn't create the file");
			}
		}
	}

	if (upload.request != request || !request->_tempFile) {
		return;		// Failed already, or it isn't its turn
	}
	if (len > 0) {
		if (request->_tempFile.write(data, len) != len) {
			fail(request, 500, "Couldn't write the file");
			return;
		}
		fsChanged();
	}
	if (final) {
		request->_tempFile.close();
		Archives::remove(DIRECTORY, upload.name);
		bool renamed = LittleFS.rename(tempFile, DIRECTORY + upload.name + upload.ending);
		fsChanged();
		if (!renamed) {
			fail(request, 500, "Couldn't save the file");
			return;
		}
		filesChanged("faces", upload.name, true);
		if (wants(request, "show")) {
			show(upload.name);
		}
	}
}

static void handleUploadDone(AsyncWebServerRequest *request) {
	if (upload.request != request) {
		refuse(request, upload.request != NULL ? 409 : 400, upload.request != NULL ? "Another upload is going on" : "There's no file");
		return;
	}
	JsonDocument doc;
	if (upload.code != 200) {
		doc["error"] = upload.error;
	} else {
		doc["uploaded"] = upload.name;
		doc["showing"] = IPSClock::getClockFace().value;
	}
	JsonArray removed = doc["removed"].to<JsonArray>();
	for (const String &name : upload.removed) {
		removed.add(name);
	}
	int code = upload.code;
	upload.request = NULL;
	answer(request, code, doc);
}

void FaceApi::addRoutes(AsyncWebServer *server) {
	server->on("/api/faces/show", HTTP_POST, handleShow);	// First, as the other also matches what's below it
	server->on("/api/faces/rotation", HTTP_POST, handleRotation);
	server->on("/api/faces/next", HTTP_POST, handleNext);
	server->on("/api/faces", HTTP_GET, handleList);
	server->on("/api/faces", HTTP_POST, handleUploadDone, handleUpload);
	server->on("/api/faces", HTTP_DELETE, handleDelete);
}
