#include "HardwareInfo.h"

#include <Arduino.h>
#include <ArduinoJson.h>
#include <ESPAsyncWebServer.h>
extern "C" {
#include "esp_core_dump.h"
#include "esp_image_format.h"
#include "esp_ota_ops.h"
#include "esp_partition.h"
#include "nvs.h"
}

extern size_t fsTotalBytes();
extern size_t fsFreeBytes();

// Which clock it is can't be read from the hardware: each kind has firmware of its own. In the order of
// GLOBAL_DEFINES.h, except that a PunkCyber also has the define of the EleksTube.
static const char *model() {
#if defined(HARDWARE_PunkCyber_CLOCK)
	return "PunkCyber";
#elif defined(HARDWARE_IPSTube_GEN3_CLOCK)
	return "IPSTube, third generation";
#elif defined(HARDWARE_IPSTube_CLOCK) && defined(DIM_WITH_TFT_BACKLIGHT_PIN)
	return "IPSTube with dimmable backlight, such as the H401";
#elif defined(HARDWARE_IPSTube_CLOCK)
	return "IPSTube";
#elif defined(HARDWARE_SI_HAI_CLOCK)
	return "SI HAI";
#elif defined(HARDWARE_NovelLife_SE_CLOCK)
	return "NovelLife SE";
#elif defined(HARDWARE_Elekstube_CLOCK_V2)
	return "EleksTube IPS, version 2";
#elif defined(HARDWARE_Elekstube_CLOCK)
	return "EleksTube IPS";
#elif defined(HARDWARE_MARVELTUBES_CLOCK)
	return "MarvelTubes";
#else
	return "Unknown";
#endif
}

// Bytes in use, and what for: the page has the words for each of these
static size_t usedOf(const esp_partition_t *partition, const char *&use) {
	if (partition->type == ESP_PARTITION_TYPE_APP) {
		const esp_partition_t *running = esp_ota_get_running_partition();
		use = running != NULL && running->address == partition->address ? "running" : "firmware";
		// Only its headers are read, not all of it
		const esp_partition_pos_t place = { .offset = partition->address, .size = partition->size };
		esp_image_metadata_t image;
		return esp_image_get_metadata(&place, &image) == ESP_OK ? image.image_len : 0;
	}
	switch (partition->subtype) {
		case ESP_PARTITION_SUBTYPE_DATA_NVS: {
			use = "settings";
			nvs_stats_t stats;
			if (nvs_get_stats(partition->label, &stats) != ESP_OK || stats.total_entries == 0) {
				return 0;
			}
			return (uint64_t)partition->size * stats.used_entries / stats.total_entries;
		}
		case ESP_PARTITION_SUBTYPE_DATA_OTA:
			use = "choice";
			return partition->size;
		case ESP_PARTITION_SUBTYPE_DATA_SPIFFS:		// LittleFS has no type of its own
			use = "files";
			return fsTotalBytes() - fsFreeBytes();
		case ESP_PARTITION_SUBTYPE_DATA_COREDUMP: {
			use = "crash";
			size_t address, size;
			return esp_core_dump_image_get(&address, &size) == ESP_OK ? size : 0;
		}
		default:
			use = "";
			return 0;
	}
}

static void handleHardware(AsyncWebServerRequest *request) {
	JsonDocument doc;
	doc["model"] = model();
	doc["chip"] = ESP.getChipModel();
	doc["revision"] = ESP.getChipRevision();
	doc["cores"] = ESP.getChipCores();
	doc["mhz"] = ESP.getCpuFreqMHz();
	doc["ram"] = ESP.getHeapSize();
	doc["psram"] = ESP.getPsramSize();
	doc["flash"] = ESP.getFlashChipSize();
	doc["flash_mhz"] = ESP.getFlashChipSpeed() / 1000000;
	doc["idf"] = esp_get_idf_version();

	// What's before the first partition: the code that starts the chip, and the table with the others
	JsonArray partitions = doc["partitions"].to<JsonArray>();
	JsonObject start = partitions.add<JsonObject>();
	start["name"] = "bootloader";
	start["use"] = "start";
	start["address"] = 0;

	size_t first = ESP.getFlashChipSize();
	const esp_partition_type_t types[] = { ESP_PARTITION_TYPE_DATA, ESP_PARTITION_TYPE_APP };	// "Any" doesn't exist before IDF 5
	for (esp_partition_type_t type : types) {
		for (esp_partition_iterator_t it = esp_partition_find(type, ESP_PARTITION_SUBTYPE_ANY, NULL); it != NULL; it = esp_partition_next(it)) {
			const esp_partition_t *partition = esp_partition_get(it);
			const char *use = "";
			JsonObject item = partitions.add<JsonObject>();
			item["name"] = partition->label;
			item["address"] = partition->address;
			item["size"] = partition->size;
			item["used"] = usedOf(partition, use);
			item["use"] = use;
			first = partition->address < first ? partition->address : first;
		}
	}
	start["size"] = first;
	start["used"] = first;

	String json;
	serializeJson(doc, json);
	AsyncWebServerResponse *response = request->beginResponse(200, "application/json", json);
	response->addHeader("Cache-Control", "no-store");
	request->send(response);
}

void HardwareInfo::addRoutes(AsyncWebServer *server) {
	server->on("/hardware", HTTP_GET, handleHardware);
}
