#include "FaceColors.h"
#include "FaceColor.h"
#include "JsonFile.h"

#define FACE_COLORS_FILE "/ips/face_colors.json"

namespace FaceColors {
  // The web server's task writes, the clock task reads
  static SemaphoreHandle_t mutex = xSemaphoreCreateMutex();

  FaceLook get(const String &face) {
    FaceLook look;
    xSemaphoreTake(mutex, portMAX_DELAY);
    JsonDocument doc;
    JsonFile::load(FACE_COLORS_FILE, doc);
    JsonArray color = doc[face];
    look.hue = color[0] | 0;
    look.strength = color[1] | 0;
    look.speed = color[2] | 100;
    look.readability = color[3] | 0;
    xSemaphoreGive(mutex);
    return look;
  }

  bool set(const String &face, const FaceLook &look) {
    uint16_t hue = look.hue % 360;
    uint8_t strength = look.strength > 100 ? 100 : look.strength;
    bool changes = FaceColor::changes(hue, strength) || look.moves();

    xSemaphoreTake(mutex, portMAX_DELAY);
    JsonDocument doc;
    JsonFile::load(FACE_COLORS_FILE, doc);
    if (!changes && !doc[face].is<JsonArray>()) {
      xSemaphoreGive(mutex);
      return true;  // Nothing to take away
    }

    if (changes) {
      JsonArray color = doc[face].to<JsonArray>();
      color.add(hue);
      color.add(strength);
      if (look.moves()) {
        color.add(look.speed);
        color.add(look.readability);
      }
    } else {
      doc.remove(face);
    }

    bool ok = JsonFile::save(FACE_COLORS_FILE, doc);
    xSemaphoreGive(mutex);

    return ok;
  }
}
