#ifndef _FACE_API_H
#define _FACE_API_H

class AsyncWebServer;

/*
 * The clock faces, for scripts and home automation:
 *
 *   GET    /api/faces               all of them: the uploaded ones with the oldest first, then the live ones
 *   POST   /api/faces               uploads one, as a form with a file. With ?make_room=1 the oldest go if it doesn't fit,
 *                                   and with ?show=1 the clock shows it
 *   POST   /api/faces/show?name=    shows one
 *   POST   /api/faces/rotation?name=&on=   whether one takes turns when the clock rotates its faces, 1 or 0
 *   POST   /api/faces/next          moves the rotation on to its next face, if the clock is rotating them
 *   DELETE /api/faces?name=         deletes one
 *
 * Unlike /upload_face and /delete_face/ these don't depend on what's chosen on the Clock Faces page. They answer in JSON, with
 * an "error" if it went wrong. See docs/features/api.md.
 */
namespace FaceApi {
	void addRoutes(AsyncWebServer *server);
}

#endif
