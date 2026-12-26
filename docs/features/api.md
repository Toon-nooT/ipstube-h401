# Clock faces from a script

Six commands to list, upload, show and delete clock faces and to steer their rotation, such as from a script or home automation.

| Command | What it does |
|---|---|
| `GET /api/faces` | Lists all faces: the uploaded ones with the oldest first, then the live ones |
| `POST /api/faces` | Uploads a `.tar.gz`, or a `.tar.xz` on a clock with [extra memory](extra-memory.md) |
| `POST /api/faces/show?name=<name>` | Shows a face, uploaded or live |
| `POST /api/faces/rotation?name=<name>&on=0` | Leaves a face out when the clock [rotates its faces](face-rotation.md). `on=1` puts it back |
| `POST /api/faces/next` | Goes on to the next face of the rotation |
| `DELETE /api/faces?name=<name>` | Deletes an uploaded face |

An upload has two options, which can be used together:

- **`make_room=1`**: if there's no room, the faces that were uploaded longest ago are removed until there is.
- **`show=1`**: the clock shows the new face.

## Examples

```sh
curl http://<clock>/api/faces
curl -F file=@northern_lights_4bpp.tar.xz "http://<clock>/api/faces?make_room=1&show=1"
curl -X POST "http://<clock>/api/faces/show?name=lava_live"
curl -X POST "http://<clock>/api/faces/rotation?name=pumpkin_4bpp&on=0"
curl -X POST http://<clock>/api/faces/next
curl -X DELETE "http://<clock>/api/faces?name=northern_lights_4bpp"
```

If the web pages need a login, so does this: add `--digest -u <user>:<password>`.

The name of a face is that of its file, without `.tar.gz` or `.tar.xz`.

## What it answers

Always JSON. The list:

```json
{
  "showing": "northern_lights_4bpp", "free": 1798144, "total": 5111808,
  "faces": [
    { "name": "nixie", "live": false, "size": 165692, "uploaded": "2026-12-22T23:53:13", "in_memory": false, "rotation": true },
    { "name": "lava_live", "live": true, "rotation": false }
  ]
}
```

`uploaded` is in the clock's own time, and `null` if the clock didn't know the time then. Such a face counts as the oldest. The faces that came with the file system have
the time it was made.

`rotation` is whether the face has its tick, not whether the clock is rotating them.

An upload answers with what was removed: `{"uploaded":"northern_lights_4bpp","showing":"northern_lights_4bpp","removed":["neon"]}`. If something is wrong there's an `error` in it:

| Status | Why |
|---|---|
| 400 | The name or the file is missing, or `on` isn't 0 or 1 |
| 404 | There's no such face |
| 409 | Another upload is going on, it's a live face, which can't be deleted, or there's no next face: rotating is off, or no other has a tick |
| 415 | It isn't a `.tar.gz` or `.tar.xz`, or its name can't be used |
| 507 | There's no room, or `make_room` can't make enough |

## Making room

- **Only when asked.** Otherwise a full clock refuses an upload, as it did.
- **Never the face that's showing, nor the one the clock starts with.** During a rotation or a live face those are two different ones.
- **All or nothing.** It first adds up whether it would be enough, and removes nothing if it wouldn't. At most 12 faces go for one upload.
- **It happens before the upload**, as the new face is written next to the others first. So if the connection drops halfway, the oldest faces are gone and the new one
  isn't there. The type and the name of the file are checked before anything is removed.
- **By date, not by use.** The file system keeps when a file was written. When a face was last shown isn't kept anywhere, and would be a write to the flash for each change.

## How it works

- `src/FaceApi.*`. The Clock Faces page still uses `/upload_face` and `/delete_face/`, which act on the set that was chosen there: faces, weather icons or slides. These
  commands are always about clock faces.
- **Showing** only changes the name, as the button does. The clock's own task unpacks the face and saves the choice, so the answer comes before it's on the displays. In
  memory that's 0.2 to 0.4 s later. There's no command to unpack a face ahead of time, as there's nothing to win.
- **One upload at a time**, first to `/ips/api_upload.tmp`. If it's cut short that's removed.
- The simulator has the same commands, and `simulator/test/face-api.test.mjs` tests them.

It takes 8 KB of the firmware, and next to no memory while nothing is asked.

## Over MQTT

With [MQTT](https://github.com/judge2005/EleksTubeIPS) set up there was already: `<clock>/set/clock_face` to show a face, and `<clock>/files/upload/faces/<name>` and
`<clock>/files/delete/faces/<name>`.
