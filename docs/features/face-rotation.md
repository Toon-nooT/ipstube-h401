# Another clock face every so often

![The setting Rotate Clock Faces on the Clock page, in the simulator](face-rotation.png)

The clock can show another face every 15 minutes, 1, 6 or 24 hours. The settings are in one block on the Clock page:

| Setting | | |
|---|---|---|
| Rotate Clock Faces | `face_cycle` | Minutes. 0 is off, the default |
| Which | `face_kind` | All (0), pictures (1) or live faces (2) |
| Order | `face_order` | By name (0) or random (1) |
| **Next face** | | Goes on to the next one within a second |

- **In rotation**, a tick for each face on the Clock Faces page. Without it a face is left out, such as one for Halloween that should wait for its day. You can still choose it yourself.
- A new face joins by itself.
- **A face that you choose** stays until the next change.
- Weather icons and slides don't rotate.

## How it works

- **Which face it is follows from the time**: `faces[(utc_seconds / (face_cycle * 60)) % count]`. So after a restart it's the same one, it doesn't drift, and two clocks with the same faces show the same. It starts once the time is known.
- **Random follows from the time too**, see `shuffled()`. Every face comes once, and then they're shuffled again, without the same one twice in a row.
- **With random, a picture and a live face take turns**, each kind in an order of its own. Shuffled together, with 83 live faces and 20 pictures, there would be three live ones in a row half of the time. That's fair, but it doesn't look like it.
- **Next adds a number to that schedule** (`skippedTurns`), so it goes on from there. It's only in memory: after a restart the clock is back on the schedule.
- **What the clock rotates to isn't stored**, see `IPSClock::showClockFace()`. That saves writing the flash each time, and the face you last chose comes back when you turn the rotation off.
- **The ticks are in a file**, `/ips/face_rotation.json`, with only the faces that have none: `{"<face>":false}`. So there's no limit to how many there are, and a new face has its tick by itself. If no face has one, the clock keeps the one it shows.
- **The next face is unpacked when it's needed**, which takes 0.2 to 0.4 s [in memory](images-in-memory.md). A clock without extra memory does it two minutes ahead, into [the second directory](face-cache.md).

Each setting has a group of its own at the end of `configSetRoot`, so nothing that was stored gets lost: [more](../how-it-works.md#settings).

## Files

- `firmware/src/main.cpp`: `faceOfPeriod()`, `shuffled()`, `nextInRotation()`, `rotateClockFaces()`
- `firmware/src/FaceRotation.*`: the ticks. `JsonFile.*`: reading and writing such a small file, also for the [colours](face-colours.md)
- `firmware/src/FaceApi.cpp`: `/api/faces/rotation` and `/api/faces/next`, see [the API](api.md)
- `firmware/web/src/clock.html`, `facelist.js`: the settings and the ticks
- `simulator/public/clock-logic.js`: `rotateFaces()`, the same in the simulator

## Check it

1. Set it to 15 minutes: the face changes at once to the one for this quarter, and again at :00, :15, :30 and :45.
2. Restart in between: the same face is back once the time is known.
3. Take away the tick of a face and press Next face until all have been: it doesn't come.
4. Turn it off, and restart: the face that you last chose yourself.

## In another firmware

It isn't tied to any hardware. Start with `face_cycle` and `rotateClockFaces()`; the order, the ticks and unpacking ahead can each be left out.
