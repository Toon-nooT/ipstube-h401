#include "JsonFile.h"
#include <Arduino.h>
#include <LittleFS.h>

namespace JsonFile {
  // Through a String rather than straight from the file: the clock already has ArduinoJson's code for
  // Strings, and the file is small
  void load(const char *path, JsonDocument &doc) {
    fs::File file = LittleFS.open(path, "r");
    if (file) {
      String json = file.readString();
      file.close();
      if (deserializeJson(doc, json)) {
        doc.clear();
      }
    }
    if (!doc.is<JsonObject>()) {
      doc.to<JsonObject>();
    }
  }

  bool save(const char *path, const JsonDocument &doc) {
    if (doc.size() == 0) {
      return !LittleFS.exists(path) || LittleFS.remove(path);
    }

    // Written next to it and then swapped, so a power cut leaves either the old file or the new one
    String json, temp = String(path) + ".tmp";
    serializeJson(doc, json);
    fs::File file = LittleFS.open(temp, "w");
    bool ok = file && file.print(json) == json.length();
    if (file) {
      file.close();
    }
    if (ok && !LittleFS.rename(temp, path)) {
      // LittleFS replaces the old file, but don't count on every file system doing that
      LittleFS.remove(path);
      ok = LittleFS.rename(temp, path);
    }
    if (!ok) {
      LittleFS.remove(temp);
    }
    return ok;
  }
}
