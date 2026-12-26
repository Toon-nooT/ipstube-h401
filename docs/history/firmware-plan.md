# Plan: IPSTube H401 fork of EleksTubeIPS

> From before this firmware went its own way: folders, branches and plans in here may be gone. [What there is now](../README.md).

The firmware fork for an IPSTube **H401** (one hardware button, colour backlight LEDs, hardware
dimming through Q1), built on [judge2005/EleksTubeIPS](https://github.com/judge2005/EleksTubeIPS)
v2.2.1. The improvement TODOs it implements are described in
[docs/improvement-ideas.md](first-ideas.md); this file is the order and the rules for doing them.

## Decisions

| Decision | Choice |
|---|---|
| Folder | `ipstube-fork-h401/` |
| Firmware source | git **submodule** pointing to a GitHub fork of `judge2005/EleksTubeIPS`, remote `upstream` = judge2005 |
| Order | simulator first (Phase 1), diagnostics after the browser-only work (Phase 3) |

## Guiding rules (every TODO)

1. **One feature = one branch + one doc.** Each TODO is a branch on top of upstream's code, plus
   `docs/features/NN-<name>.md`. Any feature can then go upstream as its own PR, or be ported by hand
   from the doc.
2. **Upstream behaviour stays the default.** Every new setting defaults to today's behaviour
   (`button_click_action = 0`, `face_cycle = 0`, ...). An untouched clock behaves exactly like stock.
3. **Generic first, H401-specific only where unavoidable.** Write features for all supported clocks;
   use the existing `#ifdef`s (`BUTTON_MENU_PINS`, `DIM_WITH_TFT_BACKLIGHT_PIN`) where hardware
   genuinely differs, never fork-only flags in shared code.
4. **Match upstream's style.** No reformatting, no renames, minimal diffs - so rebasing onto new
   upstream releases stays cheap.
5. **Settings migration is explicit.** Every new config item changes the settings checksum and needs
   an `upgradeEEPROM()` entry (see TODO 6). Each feature doc records the checksum it adds - this is
   the part of a port most likely to go wrong.

## Folder layout

```
ipstube-fork-h401/
  PLAN.md                      this file
  README.md                    what this is, relation to upstream, build + flash
  EleksTubeIPS/                submodule -> GitHub fork; branch per feature + "ipstube-h401" integration branch
  sim/                         TODO 0: simulator (Node, no firmware build needed)
  tools/                       face tooling: 4 bpp repacker (TODO 4), tar/preview helpers
  docs/
    build.md                   toolchain, pinned versions, flashing an own build with -AppOnly
    features/NN-<name>.md      design, files touched, config/checksum impact, test steps,
                               porting notes for upstream
```

The existing `scripts/` stay where they are; `flash-elekstubeips.ps1` gets a `-Firmware <path>` option
to flash a self-built app image.

## Phase 0 - setup (no feature work)

**Status 2026-12-21:** the fork is rebased onto **v2.2.1** (via v2.1.16; the old branches are kept as
`backup/2.1.16/*`) and builds clean (see `docs/build.md`, which also lists what 2.2.x changed for the fork).
Still open: flash the own build onto the clock (re-clone EleksTubeHAX first, for its esptool), and
the check on the clock.

1. Fork `judge2005/EleksTubeIPS` on GitHub; add it as a submodule at `ipstube-fork-h401/EleksTubeIPS`,
   branched from tag `v2.2.1` (rebased from v2.1.6, which the clock runs, via v2.1.16; an app-only upgrade).
2. **Reproduce the stock build**: `pio run -e ipstube_dim` (+ `npm` for the pages). Compare size with
   the release binary, flash it with `-AppOnly`, confirm identical behaviour. This proves the
   toolchain before anything changes.
3. Pin the toolchain in `docs/build.md` (PlatformIO version, patched TFT_eSPI, Node version).
4. **Prepare the outer repo for going public** (done 2026-12-22):
   - `.gitignore`: `backups/` (the dump contains WiFi credentials), `clock-esptool.exe`
   - remove the MAC address and LAN IP from the notes
   - check the licences of upstream and of each `clock-faces/` source before publishing them

## Phase 1 - TODO 0: simulator

**Status 2026-12-21: first version done** - see `sim/README.md`. The server reads the settings model
from the firmware sources; the tubes, button, schedule and screen saver mirror v2.1.16 (2.2.1 changed none of them, only added
`NO_RTC` guards for the new boards); 21 tests. For 2.2.1 the model learned `extends =` in
`platformio.ini` and numeric `-D` defaults (`led_count` defaults to `NUM_LEDS`).
Not done yet: the optional PlatformIO `native` unit tests, and a check against the real clock's web
socket. When the clock is back, compare `/sim/model.json` with what `ws://ipstube.local/ws` sends for
codes 0-8.

Most TODOs are UI work, and every on-device test costs a USB flash with the manual download mode.

- **`sim/server`**: Node server serving the **real** pages straight from `EleksTubeIPS/data` (no
  copies). Emulates the websocket protocol (config item broadcast/set, faces JSON, `fs_free`), serves
  `/ips/faces/*.tar.gz` from a local folder, persists settings to a JSON file.
- **`sim/mockup`**: six tubes rendering the selected face's BMPs in the browser; time/date/modes,
  virtual button (click / long press), brightness.
- **Reuse by design**: the tar + BMP decoding is the same code TODO 5 (thumbnails) and TODO 11
  (recolour preview) need. Write it once, inside the firmware's `data/` JS, and have the simulator
  import it.
- **Later, optional**: a PlatformIO `native` environment with unit tests for pure logic - the `Button`
  state machine (TODO 1/7), the face-cycle index (TODO 6), the cache LRU/space accounting (TODO 3).
- **Rejected**: full ESP32 emulation (e.g. Wokwi) - six ST7789s plus LittleFS cost too much for the
  insight. The simulator does not reproduce timing (unpack stalls, SPI); that stays on the real clock.

## Phase 2 - no C++ changes (lowest risk)

**Status 2026-12-21:** TODO 5 done on branch `feature/face-thumbnails` (see `docs/features/face-previews.md`),
tested in the simulator, not yet on the clock. Note: `app.html` lives only in LittleFS, so web UI changes
belong in the embedded pages (`faces.html` etc.) to stay app-only.
TODO 4 done: `tools/repack-bpp` (no firmware change, so no branch), see `docs/features/4-bit-faces.md`.
All 65 sets: 35.1 MB -> 12.2 MB; no dithering looks best; two palette methods, `smooth` (default) and `detail` (CIELAB + detail rescue). On the way it found a 24 bpp colour bug,
fixed on `fix/24bpp-colours` (`docs/features/24-bit-colours.md`). Both still to be seen on the clock.

| TODO | Work | Ships as |
|---|---|---|
| 5 Face thumbnails | JS in `app.html` using the shared decoder; hide previews when `DecompressionStream` is missing | `-AppOnly` (pages are embedded) |
| 4 4 bpp experiment | `tools/repack-bpp`: re-author sets at 4 bpp, repack, upload, compare | no firmware change |

## Phase 3 - TODO 10: diagnostics (first C++ change)

**Status 2026-12-21:** built on branch `feature/diagnostics` (62383ec), see `docs/features/diagnostics.md`.
Heartbeats + stall monitor (crash on purpose for a core dump, then restart), an event log in LittleFS with
"alive" lines every 30 min, and a Diagnostics section on the Info page. Checked in the simulator; the
clock test (crash, stall, power cut) is still to do. Finding: the 2026-12-17 coredump partition held no
dump, so the freeze is a hang, not a crash, most likely in the clock task.

The clock freezes every 4-5 days. Confirm core-dump capture works (v2.2.1 wraps it out; with `DIAGNOSTICS` `LibraryStubs.cpp` calls the real functions again) and keep each build's `.elf`; add a
persistent, crash-safe event ring in LittleFS (write temp + rename, size-limited) and a task heartbeat
that tells a stall from a reset; add a Diagnostics section to the Info page. Let it run on the clock
while Phase 4 is built.

## Phase 4 - the button

**Status 2026-12-21:** TODO 1 + 7 built on branch `feature/button-actions` (e98cb1f), see
`docs/features/button.md`: `button_click` (display / face / brightness / screen saver) and
`button_hold` (the hold ladder, off by default). Simulator and 21 unit tests updated; not yet on the clock.

**Trial build:** `trial/all-features` (2d836b7) merges thumbnails, the 24 bpp fix, diagnostics, the
button, the face cache, face rotation, the fade, snow, face colours, live faces and the collection browser onto `ipstube-h401` (v2.2.1), for one
flash that tests them all: `builds/trial-all-features-221-2d836b7/` (1,411,024 B, sha256 `e8237dd2...`;
RAM 121,056 B). It is also
the first flash of 2.2.1 on the clock, so check the basics (time, faces, LEDs, dimming) before the
features. Settings groups in it, after upstream's: `button`, `face_rotation`, then `fade`; see
`docs/features/face-rotation.md` on switching between builds.
Merge a feature into `ipstube-h401` once it has passed on the clock.

- **TODO 1** `button_click_action` (0 = today). Debounce face changes.
- **TODO 7** the **hold ladder** option (no added latency). Delete the `Button::clicked()` trap.
- Both: native unit tests + the simulator's virtual button first, then the clock.

## Phase 5 - face switching, in this order

**Status 2026-12-21:** built, see `docs/features/face-cache.md` and `docs/features/face-rotation.md`;
checked in the simulator (22 tests), not yet on the clock.

- TODO 2 + 3 on branch `feature/face-cache` (34ecd4f): two cache directories per cache, unpack into
  the one not in use, a `.set` file written last. Going back to the face before is instant, and a
  failed unpack leaves the shown set whole. "Tar verify off" was dropped: ESP32-targz unpacks without
  an intermediate file, so the verify is ~14 file re-opens, not where the seconds go (the flash writes
  are), and it is what reports a full filesystem. The trial's diagnostics log the unpack times to confirm.
- TODO 6 on branch `feature/face-cycle` (3b42def, on top of `feature/face-cache`): `face_cycle` in
  minutes on the Clock page (off / 15 min / 1 h / 6 h / 24 h), name order, scheduled faces not saved.
  Rotating among more than two faces still unpacks each change.


1. **TODO 2** cheap wins: tar verify off for sets already on the clock; unpack into a temp folder, then swap.
2. **TODO 3** small version first (two alternating cache folders); full LRU only if that proves too little.
3. **TODO 6** rotation: `face_cycle`, index = `epoch / period % N`. Only usable after TODO 3.

## Phase 6 - visuals

**Status 2026-12-21:** TODO 9 built on branch `feature/image-fade` (99bf31c), see
`docs/features/fade.md`: `image_fade` (off / quick / slow) dips the backlight around a change of
all displays (mode, face, icons, slides) on `ipstube_dim`. Checked in the simulator; not yet on the clock.
Single digits and the slide show's one-display change don't fade: that needs the pixel version, which
waits for the verdict on the clock.

TODO 8 built on branch `feature/snow` (e6039cb), see `docs/features/snow-screen-saver.md`: Snow as `screen_saver` = 2,
different on each display, drawn sparse, settling into drifts. No new settings.

TODO 11 built on branch `feature/face-color` (b4a1397, on top of `feature/face-thumbnails`), see
`docs/features/face-colours.md`: a Color button per clock face on the Files page, hue + strength with a
live preview, Save & Use. The clock recolours face digits as it draws them; colours are kept in
`/ips/face_colors.json`, not the settings. The C++ and JS math were compared over every RGB565 colour
(identical). The dormant `TFTS_FX` block was left alone rather than reused: it sits on its own setting.


- **TODO 9** fade: start with the ten-line backlight dip on `ipstube_dim`.
- **TODO 8** effects: a second effect behind the existing `screen_saver` byte.
- **TODO 11** recolour: reuses the Phase 1 decoder and the dormant `TFTS_FX` path.

**TODO 13 live clock faces** built on branch `feature/live-face` (c767f0f, on top of `feature/face-color`), see
`docs/features/live-faces.md`: a face archive with a `live.txt` is drawn by the clock itself. There are
sixty-one, among them aurora, fire, stars, rain, lightning, sand, lava, mercury, goo, flip, code, console, ferro,
supercomputer, balloon, nixie, nixie_bare, terminal, sandglass, shoal, blackhole, cat, zen, pinart, blockfall, paint, skyline, jelly, ufo, snowdrift, birdtracks, snowplough, frostwipe, icerink, snowballs, inkdrop, brushstroke, kintsugi, mobile, stringart, stainedsun, swiss, paperfold, marbles, embroidery, ants, laundry, toaster and painter, with speed and readability sliders in the Color popup. To test on the
clock, above all their speed (Info page, Live Face).

**TODO 15 update over Wi-Fi** built on branch `feature/ota-update`, see `docs/features/update-over-wifi.md`: build `ipstube_dim_ota`, two app
partitions, going back if new firmware fails.

**TODO 14 collection browser** built on branch `feature/face-browser` (bf01de9, on top of `feature/face-thumbnails`),
see `docs/features/collection-browser.md`: opens a folder or .zip of faces in the browser, with search, categories, tags
and previews, and uploads a selection. Web page only.

**Also built**, each with a doc in `docs/features/`: snow, rain and stars behind the digits (16), hardware on the Info page (17), the Clock
Faces page that was called Files (18), Wi-Fi recovery (`wifi-recovery.md`) and the menu (`menu.md`).

The H401's 2 MB of PSRAM is in use with build `ipstube_dim_psram` (extra-memory.md).

## Phase 7 - TODO 12: firmware update over WiFi (last)

New partition table, LittleFS shrinks 6.5 -> 5 MiB (competes with TODO 3's budget), one USB
migration. Do it once the features are stable - or move it earlier, since it makes every later flash
cheaper, but only after deciding the flash budget.

## Definition of done, per feature

- [ ] branch based on upstream, default behaviour unchanged
- [ ] tried in the simulator (if it has UI) and on the clock via `-AppOnly`
- [ ] `docs/features/NN-*.md` written: design, files touched, config/checksum impact, test steps, porting notes
- [ ] merged into the `ipstube-h401` integration branch; binary archived together with its `.elf`
