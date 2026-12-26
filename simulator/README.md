# IPSTube simulator

The clock's web UI and its six displays in a browser, without the clock and without a firmware build.
Use it to try web UI and display changes before flashing anything.

```powershell
cd simulator
npm install
npm start            # http://localhost:8080/sim/
npm run reset        # start again from a fresh clock (default settings, shipped image sets)
npm test             # display/button logic and the settings model
```

Options: `node server.js --port 8091 --env ipstube --firmware <path to EleksTubeIPS> --runtime <dir> --reset --built`.

`--built` serves the pages as the firmware embeds them (minified, scripts inlined, gzipped into
`firmware/data/` by a firmware build or `npx gulp` in `web/`). Without it the pages come unbuilt
from `web/src`, which is quicker to edit but doesn't show what minifying does.

`/sim/?page=Files` opens the web UI on that page.

## Reviewing the faces

`npm run review` opens the whole collection on http://127.0.0.1:8100/ to pick out the bad ones, as many at a time as fit in the window.

- **Overview**: click the bad ones (or `X`), then `Space`: that keeps the rest of the page and turns to the next.
- **One at a time** (`Enter`): six displays that run the time, all pictures below. `K` keeps, `X` rejects, `Z` shows
  it at about its real size. Live faces move, as they do on the clock.
- **Second screen** opens a window with only the six displays. Put it on another screen and press `F`.
- `Ctrl Z` takes back a verdict. They're saved as you go, in `clock-faces/review.json`; a face that is drawn anew
  is up for review again.
- **Take out the rejected** moves their files to `rejected-faces/` and takes them off the README, `faces.json` and
  the checksums. **Undo last removal** puts all of it back. The gallery pictures still show them until they're made again,
  and a rejected live face stays in the firmware as a style.

## What you get

`/sim/` shows the six tubes on the left and the clock's real web UI (`/app.html`) on the right. Change
a setting in the web UI and the tubes follow, as they would on the clock.

- **Button**: click it or press Space. A click is shorter than 0.5 s, a hold of 0.5 s is a long press,
  as in `Button.cpp`. It does what the IPSTube's one button does in `onButtonEvent()`.
- **Time**: shift it, or run it 10-600 times faster, to test the night schedule, Dim/Matrix/Blank
  and the screen saver. Local time comes from the clock's own `time_zone` setting (POSIX TZ).
- **Face changes** show the unpack progress meter for about as long as the real clock takes. This is
  an estimate at about 120 KB/s; switch it off under Clock. On firmware with two cache directories
  ([face-cache](../docs/features/face-cache.md), read from `ImageUnpacker.cpp`), going back to the face before shows no meter.
- **Fade** (`image_fade`, [fade](../docs/features/fade.md), dim builds): a change of mode, face, icons or slides dips
  the tubes to black and back as the backlight does, keeping the old pictures on the way out.
- **Snow** (`screen_saver` = 2, [snow-screen-saver](../docs/features/snow-screen-saver.md)): the same flakes and drifts as `SnowAnimation.cpp`
  (`public/snow.js`); on firmware without it the screen saver shows the matrix, as the clock would.
- **Live faces** ([live-faces](../docs/features/live-faces.md)): a face with a `live.txt` is drawn by the firmware's own
  `LiveClock.cpp`, compiled to `public/live.wasm` by `node live/build.mjs` (needs zig). Build it again
  when that file changes.
- **Face colours** ([face-colours](../docs/features/face-colours.md)): the Clock Faces page's Color popup saves to
  `runtime/fs/ips/face_colors.json` through the same `POST /face_color`, and the tubes are recoloured with
  the firmware's own `web/src/facecolor.js`, as the clock does.
- **Face rotation** (`face_cycle`, [face-rotation](../docs/features/face-rotation.md)) runs while the page is open, on the simulated
  time, so a faster speed shows the rotation. **Next face** needs that page too. Unlike the clock, the simulator saves the scheduled face.
- **Uploads and deletes** on the Clock Faces page work, with the firmware's checks and messages.
  Files live in `runtime/fs`, and settings in `runtime/state.json`.
- `/app.html` alone is the web UI as a phone sees it. `/sim/model.json` is the settings model.

## How it stays in step with the firmware

| Part | Source of truth | Maintenance |
|---|---|---|
| settings, defaults, which page shows which (`lib/firmware-model.js`) | read from `firmware/src` and `platformio.ini` at start, including `#if` branches for the chosen build | none: a new config item appears by itself |
| web UI pages | served unbuilt from `firmware/web/src` | none: edit a page, reload |
| shipped image sets | copied from `firmware/data/ips` on first start | `npm run reset` |
| what the displays show, the button, the schedule (`public/clock-logic.js`) | mirrors `IPSClock::loop()`, `onButtonEvent()`, `clockOn()`, `cycleDisplays()` and `ScreenSaver` | **by hand**: change it with the firmware, `test/clock-logic.test.mjs` pins it |
| server-side rules (passwords, hostname, uploads) (`server.js`) | mirrors `updateValue()`, `handleUpload()`, `handleDelete()` and the page callbacks | **by hand**: each part names the function it copies |

A page callback that the simulator doesn't know is logged, and the page is sent without it. If you add
`fooCallback()` to the firmware, add it to `callbacks` in `server.js`. If you add a setting, update
`test/firmware-model.test.js`.

## What it does not simulate

Weather data (the tubes show the no-data icon and `--`), MQTT, Wi-Fi and the access point, the exact
look of status text, the meter and the matrix rain, SPI and flash timing, and anything a build flag
changes in C++ beyond the settings model. On the real clock the `_dim` build dims through the
backlight and `ipstube` dims pixel by pixel. Both look the same here.

## Reusable pieces

`public/facepack.js` opens an image set's `.tar.gz` in the browser (`DecompressionStream` plus a tar
reader) and lets the browser decode the BMPs. It doesn't depend on the simulator. It is meant to
move into the firmware's `app.html` for the face thumbnails and the recolour preview.
It now lives in the firmware as `web/src/facepack.js` (branch [face-previews](../docs/features/face-previews.md)), and
`public/facepack.js` only imports it. On a branch without it, the server takes it from
[face-previews](../docs/features/face-previews.md) with `git show`, so the tubes work on any branch.

On firmware built with `DIAGNOSTICS` the Info page gets its Diagnostics section. The simulator writes a
boot line to `runtime/fs/diag/events.log` at each start, serves `/diag/*` from there, and has no core
dump.
