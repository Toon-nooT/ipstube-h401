#ifndef JSON_FILE_H
#define JSON_FILE_H

#include <ArduinoJson.h>

/*
 * Something small that's kept for each clock face, as a JSON object in a file: {"<face>": ...}. Apart from the settings, which
 * have no room for it, and from the faces themselves. Not safe to call from two tasks at once for the same file.
 */
namespace JsonFile {
  // An empty object, if there's no file or it can't be read
  void load(const char *path, JsonDocument &doc);
  // An empty object removes the file
  bool save(const char *path, const JsonDocument &doc);
}

#endif
