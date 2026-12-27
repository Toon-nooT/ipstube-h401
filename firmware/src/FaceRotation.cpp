#include "FaceRotation.h"
#include "JsonFile.h"
#include <algorithm>

#define FACE_ROTATION_FILE "/ips/face_rotation.json"

namespace FaceRotation {
  // The web server's task writes, the clock task reads
  static SemaphoreHandle_t mutex = xSemaphoreCreateMutex();

  void filter(std::vector<String> &faces) {
    xSemaphoreTake(mutex, portMAX_DELAY);
    JsonDocument doc;
    JsonFile::load(FACE_ROTATION_FILE, doc);
    xSemaphoreGive(mutex);
    faces.erase(std::remove_if(faces.begin(), faces.end(), [&](const String &face) { return !(doc[face] | true); }), faces.end());
  }

  bool set(const String &face, bool on) {
    xSemaphoreTake(mutex, portMAX_DELAY);
    JsonDocument doc;
    JsonFile::load(FACE_ROTATION_FILE, doc);
    bool ok = true;
    if ((doc[face] | true) != on) {	// Otherwise there's nothing to write
      if (on) {
        doc.remove(face);
      } else {
        doc[face] = false;
      }
      ok = JsonFile::save(FACE_ROTATION_FILE, doc);
    }
    xSemaphoreGive(mutex);
    return ok;
  }
}
