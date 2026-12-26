# Another clock face every so often

![The Clock page's new Rotate Clock Faces setting, in the simulator](face-rotation.png)

## What it does

A setting on the Clock page, **Rotate Clock Faces**: Off (default), 15 min, 1 h, 6 h, 24 h.
`face_cycle` holds the minutes, 0 = off.

Every period the clock shows the next clock face. A newly uploaded face joins the rotation by itself; a deleted one drops out.

- **A tick for each face: In rotation** (since 2026-12-25), in the list on the Clock Faces page. All of them have it. Without it a face is left out, such as one for
  Halloween that should wait for its day. It stays on the clock, and can still be chosen: on the page, with the button, over MQTT or [from a script](api.md). Live faces have
  the tick too. The page says how many take turns now. Replacing a face by a newer version keeps its tick as it was, deleting it forgets that.
- **Next face** (since 2026-12-25), a button in the same block on the Clock page: goes on to the next one within a second. The one after that comes at the usual time.
- **Which: All** (default), **Pictures** or **Live** (`face_kind`, 0 to 2; since 2026-12-25). Before that it stayed with the kind that was on: after a live face came another one. The settings that belong to
  rotating are one block on the page, that's only there if it's on.

- The face is **worked out from the time**: `faces[(utc_seconds / (face_cycle * 60)) % count]`. After a
  restart the clock shows the face the schedule says, there's no drift, and two clocks with the same
  faces show the same one.
- A face **chosen by hand** (web page, MQTT, the button) stays until the next period starts.
- Only the **clock face** rotates: weather icons and slides don't.
- **Order: By name** (default) **or Random** (`face_order`, 0 or 1; since 2026-12-23). Random shuffles the faces, shows each of
  them once, and shuffles again: the first of a round is never the last of the round before. The order is worked out from the
  time too (`shuffled()`), so a restart doesn't change it, and nothing has to be stored.
- **Random takes a picture and a live face in turn** (since 2026-12-25), each kind with a shuffled order of its own. The kind there's least of comes round more often.
- Nothing happens until the time is known (network time, or the RTC on clocks that have one).

## Design decisions

- **A period, not a list.** A config string holds at most 255 characters, so a list of
  names would stop at about 9. Name order needs no list, and picks up new uploads.
- **A picture and a live face in turn.** At first Random shuffled everything together. That was fair, but it didn't look it: with 83 live faces and the 20 pictures of a
  new clock, there were three live ones in a row half of the time, as pure chance has it. It also means that uploading a picture no longer changes the order of the live faces.
- **The ticks are in a file of their own**, `/ips/face_rotation.json`, with only the faces that have none: `{"<face>":false}`. So a new face has its tick by itself, there's no
  limit to how many, and the settings stay as they were. Without a single one the file is gone. The page changes them with [`POST /api/faces/rotation`](api.md).
- **If no face has a tick**, the clock keeps the one it shows, and the page says so.
- **Taking away the tick of the face that's showing** doesn't change it: it stays until the next change.
- **Next is a number added to the schedule** (`skippedTurns`), so the faces go on from the one it went to, instead of coming back to where they were. It's only in memory:
  after a restart, or turning the rotation off and on, the clock is back on the schedule that follows from the time.
- **Scheduled faces aren't saved.** `IPSClock::showClockFace()` sets the face without `put()`, so
  `checkIconPack()` doesn't write the settings every period. The stored face stays the last one chosen
  by hand; after a restart the schedule replaces it within a second, once the time is known.
- **Turning it on, or changing the period, changes the face straight away** to the one for the
  current period.
- **The next face is unpacked at the change**, [in memory](images-in-memory.md), which takes 0.2 to 0.4 s. It used to be done two minutes ahead, from when a change took
  3 to 4 s. A clock without extra memory still does that, into the second [cache directory](face-cache.md), if there's room.
- **Radio buttons, not a slider**: five useful values, as with the button settings. Other values can be
  set over the web socket, but the page shows none of the buttons selected for them.
- **No MQTT entity**: `MQTTBroker` publishes a fixed list of settings. It would go there (`NUMBER`, in
  minutes) if wanted.

## Settings checksum and upgrade

A new group `face_rotation` with one item, `face_cycle`, last in `configSetRoot`. Since v2.2.1,
`upgradeEEPROM()` finds the stored layout as a prefix and writes defaults for the groups after it, so
no upgrade step is needed. Existing settings are kept.

**Order with other added groups:** it comes after `button`. A clock that ran a build
with a different set or order of them doesn't match any prefix and starts with default settings
(Wi-Fi is kept, it's stored apart). So stay on one line of builds.

`face_order` is in a group of its own, `face_rotation_order`, at the end: adding it to `face_rotation` would have moved the
settings of the groups after that. So is `face_kind`, in `face_rotation_kind`.

## Files

- `src/FaceRotation.*`: the ticks. `src/JsonFile.*`: reading and writing such a small file, also for the [colours](face-colours.md)
- `src/FaceApi.cpp`: `/api/faces/rotation` and `/api/faces/next`
- `web/src/facelist.js`: the ticks on the Clock Faces page
- `src/main.cpp`: the `face_rotation` group, `nextInRotation()`, `rotateClockFaces()` (called once a second from the clock
  task, next to `updateSchedule()`), and `face_cycle` in `clockCallback()`
- `src/IPSClock.h`, `src/IPSClock.cpp`: `showClockFace()`, and `checkIconPack()` saves only faces chosen
  by hand
- `web/src/clock.html`: the Rotate Clock Faces section, hidden unless the firmware sends `face_cycle`
- Simulator: `public/clock-logic.js` `rotateFaces()`, called from `public/app.js`; `server.js` sends
  `face_cycle` to the Clock page; one new test (22 in all). The simulator saves the scheduled face,
  as it goes through the same message as a choice by hand. Checked: turning it on at 15 min switched
  to the face `faces[(now / 900) % 17]` names.

## Test on the clock

1. Clock page: Rotate Clock Faces = 15 min. The face changes at once to the one for this period (unless
   it already shows it), and again at :00, :15, :30, :45.
2. Choose a face by hand: it stays until the next quarter.
3. Restart in the middle of a period: once the time is known, the same face as before the restart.
4. With only two faces on the clock: every change after the first two is instant (no meter).
5. Take away the tick of a face, and press Next face until all have been: it doesn't come. With Random and All, pictures and live faces take turns.
6. Off: the face stays. After a restart, the last face chosen by hand comes back.

## Porting notes

- Generic: any board; nothing depends on the button or the hardware.
