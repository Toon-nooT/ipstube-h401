#include "OTAUpdate.h"

#ifdef OTA_UPDATE

#include <Arduino.h>
#include <ESPAsyncWebServer.h>
#include <LittleFS.h>
#include <WiFi.h>
#include <EEPROMConfig.h>
#include <esp_ota_ops.h>
#include "TFTs.h"

extern EEPROMConfig config;
extern void fsChanged();
extern void uploadComesIn(AsyncWebServerRequest *request, bool first, bool update);

// In every build with this in it, so that one for other hardware can be refused. Its first character isn't
// used again, which keeps looking for it simple.
static const char marker[] = "\x01OTA build: " OTA_UPDATE;

static const char *const pageFile = "/app.html.gz";
static const char *const liveFile = "/live.wasm.gz";	// See livefaces.js
static const char *const tubesFile = "/tubes.bin.gz";	// See LiveTubePacked.h
static const char *const strokesFile = "/strokes.bin";	// See LiveClock::strokesFor()
static const char *const artFile = "/art.bin";	// See Art.h
static const char *const fairFile = "/fair.bin.gz";	// See LiveFairArt.h
static const char *const filmsFile = "/films.bin.gz";	// See LiveFilmsArt.h
static const char *const dioramaFile = "/diorama.bin.gz";	// See LiveDioramaArt.h
static const char *const pageTempFile = "/update.tmp";

static const uint32_t KEEP_AFTER = 60000;		// ms of uptime, and that much of it on Wi-Fi
static const uint32_t GIVE_UP_AFTER = 300000;	// ms without Wi-Fi

// The upload there is, one at a time. Only the web server's task uses these, but for restartAt.
static AsyncWebServerRequest *uploading = NULL;
static bool isPage;
static bool finished;
static int code;
static const char *message;
static const esp_partition_t *target;
static esp_ota_handle_t handle;
static bool writing = false;
static uint8_t matched;			// How much of the marker the last bytes were
static uint8_t shownPercent;

static volatile uint32_t restartAt = 0;

// Arduino keeps new firmware as soon as it starts, unless this says it'll be done later
extern "C" bool verifyRollbackLater() {
	return true;
}

static void stop() {
	if (writing) {
		esp_ota_abort(handle);
		writing = false;
	}
}

static void fail(int status, const char *why) {
	stop();
	code = status;
	message = why;
}

static void beginFirmware(AsyncWebServerRequest *request, const uint8_t *data, size_t len) {
	target = esp_ota_get_next_update_partition(NULL);
	if (target == NULL) {
		fail(501, "There's no second app partition");
	} else if (len < 1 || data[0] != 0xe9) {
		fail(415, "This isn't firmware");
	} else if (request->contentLength() > target->size + 1024) {	// What's around the file takes a little too
		fail(413, "The firmware is too big");
	} else {
		// Erases as it goes: all at once would keep the web server's task longer than its watchdog allows
		esp_err_t error = esp_ota_begin(target, OTA_WITH_SEQUENTIAL_WRITES, &handle);
		if (error == ESP_ERR_OTA_ROLLBACK_INVALID_STATE) {
			fail(409, "The clock is still trying out its new firmware. Try again in a minute.");
		} else if (error != ESP_OK) {
			fail(500, "Couldn't start writing");
		} else {
			writing = true;
			matched = 0;
			shownPercent = 0;
			tfts->setStatus("Updating...");
		}
	}
}

static void writeFirmware(AsyncWebServerRequest *request, size_t index, const uint8_t *data, size_t len) {
	for (size_t i = 0; i < len && matched < sizeof(marker); i++) {	// Up to and with the 0 it ends with
		matched = data[i] == marker[matched] ? matched + 1 : data[i] == marker[0] ? 1 : 0;
	}
	if (esp_ota_write(handle, data, len) != ESP_OK) {
		fail(500, "Couldn't write the firmware");
		return;
	}
	uint8_t percent = (uint64_t)(index + len) * 100 / request->contentLength();
	if (percent >= shownPercent + 10) {
		shownPercent = percent / 10 * 10;
		char text[24];
		snprintf(text, sizeof(text), "Updating %u%%", shownPercent);
		tfts->setStatus(text);
	}
}

static void endFirmware() {
	if (matched < sizeof(marker)) {
		fail(415, "This firmware is for another clock");
		return;
	}
	writing = false;	// Also if this fails
	if (esp_ota_end(handle) != ESP_OK) {		// Which checks the checksum
		fail(422, "The firmware is damaged");
	} else if (esp_ota_set_boot_partition(target) != ESP_OK) {
		fail(500, "Couldn't switch to the new firmware");
	} else {
		message = "Installed. The clock restarts now.\n";
		tfts->setStatus("Restarting...");
		restartAt = millis() + 1500;	// Let the reply go
	}
}

static void handleUpload(AsyncWebServerRequest *request, String filename, size_t index, uint8_t *data, size_t len, bool final) {
	uploadComesIn(request, index == 0, true);
	if (index == 0 && uploading == NULL && restartAt == 0) {
		uploading = request;
		finished = false;
		code = 200;
		message = "Installed\n";
		request->onDisconnect([]() {	// Whether or not it was done
			stop();
			uploading = NULL;
		});

		isPage = filename == pageFile + 1 || filename == liveFile + 1 || filename == tubesFile + 1 || filename == strokesFile + 1 || filename == artFile + 1 || filename == fairFile + 1 || filename == filmsFile + 1 || filename == dioramaFile + 1;
		if (!request->hasHeader("X-Update")) {
			fail(403, "The header X-Update is missing");
		} else if (!isPage) {
			beginFirmware(request, data, len);
		} else if (filename != strokesFile + 1 && filename != artFile + 1 && (len < 2 || data[0] != 0x1f || data[1] != 0x8b)) {
			fail(415, "This isn't a .gz file");
		} else {
			request->_tempFile = LittleFS.open(pageTempFile, "w");
			if (!request->_tempFile) {
				fail(500, "Couldn't create the file");
			}
		}
	}
	if (request != uploading || code != 200 || finished) {
		return;
	}

	if (isPage) {
		if (request->_tempFile.write(data, len) != len) {
			request->_tempFile.close();
			LittleFS.remove(pageTempFile);
			fail(507, "Couldn't write the file");
		} else if (final) {
			request->_tempFile.close();
			if (LittleFS.rename(pageTempFile, "/" + filename)) {		// Replaces it
				message = "Installed. The clock restarts now.\n";
				restartAt = millis() + 1500;	// Its ETag is only worked out once
			} else {
				fail(500, "Couldn't save the file");
			}
		}
		fsChanged();
	} else {
		writeFirmware(request, index, data, len);
		if (final && code == 200) {
			endFirmware();
		}
	}
	finished = final;
}

static void handleUploadDone(AsyncWebServerRequest *request) {
	if (request != uploading) {
		request->send(uploading || restartAt ? 409 : 400, "text/plain", uploading || restartAt ? "Another update is going on\n" : "There's no file\n");
	} else if (code == 200 && !finished) {
		request->send(400, "text/plain", "The file isn't whole\n");
	} else {
		request->send(code, "text/plain", message);
	}
}

static bool onTrial() {
	esp_ota_img_states_t state;
	return esp_ota_get_state_partition(esp_ota_get_running_partition(), &state) == ESP_OK && state == ESP_OTA_IMG_PENDING_VERIFY;
}

static void handleStatus(AsyncWebServerRequest *request) {
	const esp_partition_t *running = esp_ota_get_running_partition(), *next = esp_ota_get_next_update_partition(NULL);
	const esp_partition_t *failed = esp_ota_get_last_invalid_partition();
	const esp_app_desc_t *app = esp_ota_get_app_description();
	char text[240];
	snprintf(text, sizeof(text), "{\"build\":\"%s\",\"id\":\"%02x%02x%02x%02x\",\"partition\":\"%s\",\"room\":%u,\"trial\":%s,\"failed\":%s,\"uptime\":%lu}",
		OTA_UPDATE, app->app_elf_sha256[0], app->app_elf_sha256[1], app->app_elf_sha256[2], app->app_elf_sha256[3], running->label,
		next != NULL && next != running ? (unsigned)next->size : 0, onTrial() ? "true" : "false", failed != NULL ? "true" : "false", millis() / 1000);
	AsyncWebServerResponse *response = request->beginResponse(200, "application/json", text);
	response->addHeader("Cache-Control", "no-store");
	request->send(response);
}

void OTAUpdate::addRoutes(AsyncWebServer *server) {
	server->on("/update", HTTP_GET, handleStatus);
	server->on("/update", HTTP_POST, handleUploadDone, handleUpload);
}

void OTAUpdate::loop() {
	static bool trial = onTrial();
	static uint32_t lastOffline = 0, lastOnline = 0;

	uint32_t now = millis();
	if (restartAt != 0 && (int32_t)(now - restartAt) >= 0) {
		config.commit();
		WiFi.disconnect();	// So the router knows it's gone, and lets it in again
		delay(300);
		ESP.restart();
	}

	if (!trial) {
		return;
	}
	if (WiFi.status() == WL_CONNECTED) {
		lastOnline = now;
	} else {
		lastOffline = now;
	}
	if (now - lastOffline >= KEEP_AFTER) {
		esp_ota_mark_app_valid_cancel_rollback();
		trial = false;
	} else if (now - lastOnline >= GIVE_UP_AFTER) {
		config.commit();
		esp_ota_mark_app_invalid_rollback_and_reboot();
		trial = false;		// There was nothing to go back to
	}
}

#endif
