#ifndef FACE_ROTATION_H
#define FACE_ROTATION_H

#include <Arduino.h>
#include <vector>

/*
 * Which clock faces take turns when the clock rotates them, see rotateClockFaces(): all of them, but for those that lost their
 * tick on the Clock Faces page. Those are in /ips/face_rotation.json, as {"<face>":false,...}. The web page reads the file
 * directly. Choosing a face, on the web page, with the button or from a script, has nothing to do with it.
 *
 * Safe to call from any task.
 */
namespace FaceRotation {
  // Takes out those that don't take turns
  void filter(std::vector<String> &faces);
  bool set(const String &face, bool on);
}

#endif
