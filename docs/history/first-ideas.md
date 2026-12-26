# Improvement ideas

> From before this firmware went its own way: folders, branches and plans in here may be gone. [What there is now](../README.md).

The research behind each feature, from before it was built: what the firmware did, what could be changed and what
would go wrong. All but 12 are built now, see [the plan](firmware-plan.md) and the documents in
[docs/features](../features). Those call this file "the readme", where it used to be, and its
chapters "TODO 1" and so on. Line numbers are of EleksTubeIPS v2.1.6.

## 0. Have a simulation, to test firmware changes and functionality (mainly UI)
The webinsterface together with a mockup of how the clock would look like. This will help to test further improvements.

## 1. Let the one button do what you choose

**Today** the click is hardcoded to advance the display mode (`main.cpp:646-655`, the `#else` of
`BUTTON_MENU_PINS`), and no `button*` config item exists anywhere in the sources. So on a
one-button clock the only physical control cycles time/date/weather/slideshow, while the thing
worth reaching for - the clock face - is web-only.

**Wanted:** a `button_click_action` setting, kept as a radio group on `/clock.html`:

| value | a short click does | notes |
|---|---|---|
| 0 | cycle the display mode | today's behaviour, stays the default |
| 1 | next clock face | the interesting one |
| 2 | next brightness step | `brightness_config` is 0-255; needs a step size |
| 3 | start/stop the screensaver | |

Long press must stay the on/off override, and the screensaver-wake check must stay first
(`main.cpp:572-575`), or the first press after idle starts doing something unexpected.

**Where the hooks already are:**

* `onButtonEvent` (`main.cpp:567-658`) - one click branch to rewrite, nothing else touches the button
* a new `ByteConfigItem` next to the existing ones (`main.cpp:236-420`) plus its entry in the
  broadcast list, which is what feeds the web UI and MQTT
* faces: `IPSClock::getClockFace().fromString(name)` then `ipsClock->reloadClockFace()`. The list of
  available names is what `clockFacesCallback()` (`main.cpp:1873`) already builds by walking
  `/ips/faces/*.tar.gz`, so enumeration is solved
* brightness: `IPSClock::getBrightnessConfig()` (already `setCallback`-ed, `main.cpp:853`, which
  redraws the weather), so a step is just `.value ± step; .put()` - pick round numbers
* `setFace()` (`main.cpp:1745`) is tempting to reuse because it is what the faces menu calls, but it
  is *context sensitive*: in WEATHER mode it changes the icon pack and in SLIDE_SHOW the slides
  set. Decide whether the button should inherit that or always mean "clock face"

**Gotchas:** every face change unpacks a tar.gz (`IPSClock::checkIconPack`, `IPSClock.cpp:89-101`),
so debounce rapid clicks unless you enjoy flash wear and stalls; save with `.put()` the way the mode
cycle does so the choice survives a reboot; and only `ipstube`/`ipstube_dim` have one button, so no
other build changes.

**Cost:** this is the first change that needs a build rather than a prebuilt binary -
`pio run -e ipstube_dim` with PlatformIO, the pinned patched TFT_eSPI, and Node for the pages (Node
26.13 / npm 11.20 are already installed on this laptop). The saving grace is `platformio.ini:29-32`:
the settings pages are embedded in the **app** image as well as in the filesystem image - *"so
installing only the firmware updates them too"* - which means logic + UI together are still an
`-AppOnly` flash, ~20 s, no LittleFS rewrite.

**Until then, no rebuild needed:** set the face from `/faces.html`, or over MQTT - every config
item is writable with `~/set/<item>`, including file selections like `clock_face`
(`mqttBroker.cpp:337-362`), so `time_or_date`, `clock_face` and `brightness_config` can all be driven
from Home Assistant. That also means the TODO is only about the *local* control.

## 2. Make switching a face take less than a few seconds

**Today** a face change deletes the whole cache and re-unpacks ~424 KB into flash, serially, with the
displays frozen on the progress meter - see "Why switching a clock face takes a few seconds" above.

**Cheap wins, in order of effort:**

* `setTarVerify(false)` (`ImageUnpacker.cpp:39`) - drops the tar health checks the code's own comment
  says slow the process. Risk: a corrupt `.tar.gz` is caught later or not at all, so the fallback in
  `unpackImages()` (unpack the old set again, `ImageUnpacker.cpp:182-184`) would stop working for
  that case. Keep it on for uploads, off for sets already on the clock.
* Unpack into a second cache directory and swap pointers, instead of deleting the old one first -
  no gap where nothing is valid, and a failed unpack leaves the old set intact for free. TODO 3
  generalises this into keeping several sets unpacked.
* Move the unpack off `updateDisplays()`/`memMutex` onto the low priority task that already does the
  weather fetch, so the clock keeps showing the time and the web UI keeps answering while it works.
  Needs care: the display buffer is the unpacker's working memory (`ImageUnpacker.cpp:46-51`), so
  that booking has to move with it.
* Pre-unpack on upload rather than on selection, so the delay happens while the user is already
  waiting for an upload.

**Not worth it:** re-compressing the sets. `flip_clock` already shows compressed size does not
predict the write cost; the bytes written are 128x128x2 per BMP either way.

## 3. Keep several face sets unpacked, so switching is instant

**Feasible: yes.** The unpacked set is nothing but a directory of BMPs, so keeping N of them means
giving each its own directory and pointing the draw path at the active one. The limit is flash, not
architecture - and how many fit depends on which sets, because the sizes vary more than the
compressed files suggest (measured, see the table above): 228 KB (`ribbon_blue`) to 504 KB
(`flip_clock`), 424 KB for `original`.

**Space budget** (littlefs partition is `0x670000` = 6.75 MB, `partitions_8M.csv:5`):

* 3.5 MB free = ~3500 KB of 4 KB blocks
* so ~7 cached sets if they were all `flip_clock`-sized, ~15 if all `ribbon_blue`, realistically
  **8-10 sets**
* that means 15 sets cannot all stay unpacked at once - keep the handful actually rotated through,
  and evict least-recently-used
* keep headroom: uploads are refused unless `contentLength + 8192 <= fsFreeBytes()`
  (`main.cpp:1448`), and the weather and slide caches need room too

**What has to change** (all app-side, so still an `-AppOnly` flash):

1. A directory per set. `IPSClock::checkIconPack()` already takes the destination as an argument -
   make it `"/ips/cache/" + getClockFace()` instead of `"/ips/cache"` (`IPSClock.cpp:92`). Weather
   and slides can keep their single directories (`Weather.cpp:168`, `main.cpp:761`).
2. The read path is the only hardcoded piece: `TFTs::drawImage()` builds
   `"/ips/cache/" + name + ".bmp"` (`TFTs.cpp:1128-1136`). Give `TFTs` a cache-dir string, set next
   to `setShowDigits()`.
3. Skip the unpack when the directory is already there: `checkIconPack()` (`IPSClock.cpp:89-101`)
   should just swap the pointer and `invalidateAllDigits()`. Switching to a cached set then costs six
   BMP loads, no flash writing.
4. Eviction: when free space reaches a floor, delete the least recently used cache directory.
   `spaceUsed()` (`ImageUnpacker.cpp:80-95`) and the fit check (`ImageUnpacker.cpp:159-173`) currently
   reason about one directory and must count all of them, and must not count space that eviction
   could reclaim, or a switch fails while the room is plainly there. Note `fsFreeBytes()` is cached
   and only recalculates after `fsChanged()` (`main.cpp:200-232`).
5. Invalidation: replacing a set by upload, or deleting it, must drop that set's cache directory -
   `filesChanged()` (`main.cpp:1371-1385`) already receives `dir` and `name`, so it is the place.
6. A partial unpack must never be treated as cached: unpack into a temporary directory, or write a
   `done` marker file afterwards, and treat a directory without its marker as absent. Otherwise an
   interrupted switch leaves the clock drawing missing digits forever.
7. UI: the Files page already shows **Free space** (`/faces.html`, `fs_free`). Add how much the
   caches use and a way to clear them, or a `face_cache_keep` count next to `display_cycle`.

**Risks, and what to decide before writing code:**

* This competes with the same flash as the uploaded `.tar.gz` files, so "keep lots of faces" and
  "keep them all cached" are alternatives, not both. The clock should say what it dropped, never
  half-delete a cache.
* Deleting 14 files triggers LittleFS garbage collection; with LRU that is rare, but it is the one
  operation that is slower than the unpack it saves.
* Nothing is unpacked at startup today - keep it that way, or boot gets slower by one unpack.
* A cache directory that no longer matches its `.tar.gz` (re-uploaded set) is a correctness bug, not
  just a stale image: invalidation in step 5 is not optional.

**Small version, if the full one is too much:** keep exactly two directories and alternate between
them (the bullet in TODO 2). No eviction logic, no settings, and switching back and forth between
the two becomes instant - probably most of the value for a fraction of the work.

## 4. Investigate smaller image formats (or just a lower bit depth)

**Why BMP today** - it is not a lazy choice, it is the only format with *no decoder*. The loader
reads one row straight out of LittleFS into a small buffer, converts it (palette lookup for indexed
images), and pushes that row band to the LCD with `pushImageDMA` (`TFTs.cpp:846-935`). There is no
entropy decoding, no whole-image allocation, no library. A digit can therefore be redrawn every
second without the clock task hitching.

The sets are already smarter than "BMP" suggests - measured on the shipped faces:

| Face | image | bit depth | bytes/image |
|---|---|---|---|
| ribbon_blue | 103x152 | 8 bpp palette | 16.9 KB |
| divergence | 118x190 | 8 bpp palette | 23.9 KB |
| original | 119x205 | 8 bpp palette | 25.7 KB |
| neon, flip_clock | 135x240 | 8 bpp palette | 33.7 KB |
| monochrome weather icons | 52x52 | **1 bpp** | **0.4 KB** |

So 8 bpp indexed is already half of 16 bpp RGB565, and the 1 bpp monochrome weather icons prove the
loader handles single-bit art (`TFTs.cpp:709` accepts 1, 2, 4, 8, 16 and 24 bpp).

**What actually costs what.** The display is 135x240 and the SPI bus runs at 40 MHz (`platformio.ini:53-55`):

* SPI transfer per digit: 119x205x2 B = 48.8 KB -> **~10 ms**; a full-height 135x240 face = 64.8 KB
  -> **~13 ms**
* flash read: 25.7 KB per digit, overlapped row by row with the transfer
* decode: a palette lookup over ~24k pixels, low milliseconds

The transfer dominates, so **no file format makes the display faster**. What a smaller format buys is
flash - which is exactly what TODO 3 needs - plus less to read.

**Options, best first:**

| Option | size vs 8 bpp | decode | verdict |
|---|---|---|---|
| 4 bpp palette BMP | 1/2 | same palette lookup, 16 colours | **try this first** - no firmware change, needs dithering when authoring |
| 2 bpp palette BMP | 1/4 | same | only for flat art; 4 colours bands badly |
| 1 bpp + `setMonochromeColor` | 1/8 | already implemented | single-colour faces only - the monochrome weather icons are the proof |
| RLE inside BMP (BI_RLE8/4) | ~1/3 | needs a new branch | **currently unsupported**: only compression 3 and 6 (bitfields) are handled (`TFTs.cpp:747-750`), so an RLE BMP is read as raw rows and draws garbage |
| custom row/band RLE stream | ~1/3 | ~50-100 lines + a repacker | keeps the streaming-to-DMA property, best of the "new format" ideas |
| gz/deflate payload + uzlib | 1/1.7 | 100-250 ms per 25 KB | **no**: uzlib inflate is far too slow for a per-second redraw, even though it is already linked in |
| JPEG / PNG | 1/3 - 1/6 | 30-60 ms, new library, full-image buffer | last resort; ringing artifacts on digit edges |

**Why this pairs with TODO 3:** 15 sets x 14 files x 25 KB is roughly 5 MB at 8 bpp, which does not
fit in 3.5 MB free. The same sets at 4 bpp are ~2.6 MB, which fits *and* leaves headroom for
uploads. Bit depth is the lever that makes "keep everything unpacked" affordable.

**How to test it without writing firmware:** re-author `original` at 4 bpp with ordered dithering,
keep the same filenames, repack the `.tar.gz`, upload it under a new name and switch to it. Then
compare: legibility in daylight, banding in gradients, the look at night with dimming (for indexed
images `dimColor` is applied per pixel, `TFTs.cpp:1036`, while 1 bpp uses the monochrome colour
instead, line 925 - check both), and that nothing hitches. Building with `DEBUG_OUTPUT` prints
`img transfer: ms` per digit (`TFTs.cpp:1148-1151`), which shows whether the transfer really is the
dominant cost.

**Watch out:**

* dimensions are validated against `TFT_WIDTH`/`TFT_HEIGHT` (135x240) in `TFTs.cpp:694` - smaller
  images are allowed and cheaper (`ribbon_blue` is only 103x152), larger are rejected
* rows must keep BMP's 4-byte alignment: `rowSize = ((bitDepth * w + 31) >> 5) * 4` (`TFTs.cpp:782`)
* the palette may be shorter than `2^bitDepth` (`TFTs.cpp:736-738`), which is what makes a 4 bpp file
  with 12 used colours legal
* a smaller file does not reduce the SPI traffic, so expect space to improve and latency to barely
  move - do not sell this as a speed fix

## 5. Show a thumbnail of each face on the Files page

**The good news: no new firmware route is needed.** `server->serveStatic("/", LittleFS, "/")`
(`main.cpp:1724`) already exposes the whole filesystem, checked live on this clock:

| URL | Result |
|---|---|
| `/ips/faces/original.tar.gz` | HTTP 200, 223,160 B, gzip magic `1f 8b` |
| `/ips/cache/0.bmp` | HTTP 200, 8 bpp palette BMP, ~15 KB - but sent as `Content-Type: text/plain`, so it needs wrapping in a `Blob` before an `<img>` will take it |

So the browser can read a set's `.tar.gz` directly, and the **active** set's unpacked BMPs too.
What the faces JSON carries today is only names (`clockFacesCallback()`, `main.cpp:1873-1906`
builds `{"fs_free":N,"face_files":{"name":"name.tar.gz"}}`) - no sizes, no imagery - so a preview
must be produced either in the browser or on the clock.

**Recommended: build it in the browser.** Nothing in the firmware's C++ changes; the work is JS in
`app.html`, where the list is assembled at `app.html:184-193` and a set is chosen by `setFace(key)`
at `app.html:435`:

1. `fetch('/ips/faces/' + name + '.tar.gz')`, then `DecompressionStream('gzip')` to inflate
   (Chrome 80+, Firefox 113+, Safari 16.4+).
2. Walk the tar 512-byte blocks and collect `0.bmp` .. `9.bmp`, `colon.bmp`, `am.bmp`, `pm.bmp`,
   `space.bmp` as `Uint8Array`s.
3. **Let the browser decode them** - no BMP parser needed. Browsers do handle palette BMPs:
   Chromium's decoder has colour-table and 1-7 bit lookup paths and even RLE. The catch is the clock
   serves `.bmp` as `Content-Type: text/plain` (`serveStatic` does not know the extension), so wrap
   each member: `URL.createObjectURL(new Blob([bytes], {type: 'image/bmp'}))` and draw an `<img>`.
   Keep a small canvas decoder only as a fallback if some browser refuses.
4. Compose six tiles side by side, like the real clock (`1 2 : 3 4` plus two blanks, or the set's own
   `space.bmp`), scaled down to ~200 px wide, and insert the result into the list item.
5. Generate lazily (on expand, or in a `requestIdleCallback` queue) and keep finished previews in
   memory: 15 sets x 218 KB of tarball is ~3 MB of fetching if everything is rendered at once, which
   is fine on a LAN but pointless on a phone.

Do not take previews from `/ips/cache/*.bmp` instead: that directory only ever holds the **selected**
set (it was 14,970 bytes for a 92x151 set and 33,718 for a 135x240 one during this investigation), so
it cannot preview anything else - only the tarballs can.

No JPEG is needed anywhere in that design - the canvas is the preview, and `toDataURL('image/png')`
if a file is ever wanted. (A `.jpg` would need an encoder on the clock, which it does not have;
TFT_eSPI only decodes.)

**Fallback for old browsers without `DecompressionStream`** (older Android WebViews): either hide
previews when it is absent, or bundle a small inflate library - note the app partition has only
**196,304 bytes** of headroom (`0x170000` app0 vs a 1,311,024-byte firmware), so `pako` at ~45 KB
would eat a quarter of what is left. Prefer the graceful hide.

**Optional hybrid, for author control:** if the `.tar.gz` also contains a `preview.png`, the browser
shows that instead of composing one - it is unpacked into the cache like the BMPs and served
statically (`/ips/cache/preview.png`), so a `<img>` tag is enough. Costs a few KB of cache per set,
and only works for sets whose author added one, so it complements step 1-5 rather than replacing it.

**Rejected: render the preview on the clock.** Two blockers that the browser path does not have: the
device only keeps the **selected** set unpacked, so previewing any other set means either unpacking
it first (seconds each, see TODO 2) or streaming the tarball through uzlib on every request; and
`TFT_eSPI` cannot scale raw bitmaps, so the downscale into the 64.8 KB display buffer
(`StaticSprite::output_buffer`, 135x240) would be hand-written, to then emit a BMP or a JPEG the
firmware has no encoder for. The browser already has both the bytes and the scaling.

**Watch out:**

* the Files page is one of the pages embedded in the app image (`platformio.ini:29-32`), so this ships
  as an `-AppOnly` flash - convenient, but the JS is fixed at build time, no editing on the device
* tar entries include the trailing `./`-style names and 512-byte padding in some writers - validate
  before trusting a member name
* do not fetch tarballs while the clock is unpacking (memMutex is held and the filesystem lock is
  busy); a preview request during a face switch should simply retry after a second
* sizes vary a lot between sets (the active one here is 92x151 while `neon` is 135x240), so scale
  each tile to a common height rather than assuming dimensions

## 6. Rotate the clock face on a schedule

**Today** the face changes only when something selects it (web UI, MQTT, the faces menu on 3-button
clocks). `display_cycle` rotates time/date/weather on a timer (`cycleDisplays()`,
`main.cpp:538-554`), but the artwork never moves - so a clock with 15 sets shows exactly one.

**The plumbing already reacts.** `checkIconPack()` fires whenever `clock_face` differs from the face
in use (`IPSClock.cpp:89-101`), so a scheduler only has to set the config item and the unpack,
redraw and broadcast follow. No new timer is needed either: `updateSchedule()` already runs once a
second (`IPSClock.cpp:44-69`) and is the natural place to compare the index computed below against
the one in use.

**One design constraint settles the shape: a config string cannot exceed 255 characters.**
`BaseConfigItem::maxSize` is a `byte`, and `StringConfigItem::fromString()` / `operator=` truncate to
`maxSize` (verified in the pinned ESPConfig 1.0.0 `ConfigItem.h`; master's differs by one). With names
up to 25 characters, an explicit list tops out around 9 names - so do not design around a long list:

* `face_cycle` - `IntConfigItem`, **seconds between changes, 0 = off**. That is the whole feature.
* rotate through the sets **in directory order**, which `clockFacesCallback()` already enumerates
  (`main.cpp:1873-1906`) - no list needed, and it picks up newly uploaded sets for free
* optional `face_cycle_skip` (a short comma-separated exclude list, well under 255 chars) for "not
  this one" cases like a heavy set that takes seconds to unpack

Adding either item is not free: settings are checksummed by name, and `upgradeEEPROM()`
(`main.cpp:1970-1989`) migrates old layouts by recognising the previous checksums (see the 2.0.2 /
2.0.5 / 2.0.7 branches). A new item needs its own entry there, or existing clocks will not be
recognised on upgrade.

**Derive the index from the clock, do not count ticks:**

```
index = (utcEpochSeconds / face_cycle) % numberOfSets
```

Deterministic, so a reboot lands on the face the schedule says rather than restarting the rotation;
no drift; and no need to persist an index. Two consequences to respect: skip the rotation until the
time is synced (`timeSync->initialized()`, already guarded in `main.cpp:784`), and do **not** call
`getClockFace().put()` for a scheduled change - `checkIconPack()` does that unconditionally today
(`IPSClock.cpp:93`), which would rewrite the config every period; that needs a flag to say "changed
by the schedule, not by the user".

**It depends on TODO 3 to be usable.** Without cached sets, every rotation re-unpacks ~424 KB: a few
seconds frozen on the progress meter, hourly, at whatever moment the period boundary falls - which
could be seconds after the displays come on at `display_on`. With TODO 3 the change is six BMP loads.

**Flash wear is not the blocker** (worth checking, because it looks like one): 24 rotations a day at
424 KB is 10.2 MB/day, 3.7 GB/year; LittleFS wear-levelling spreads that over the 6.75 MB partition
(~550 sweeps/year), which against 100k erase cycles is of the order of a century. Settings are even
less of a worry: they are EEPROM-emulated over NVS and committed by `commitEEPROMTaskFn()` once a
minute (`main.cpp:1959-1965`), so `put()` is RAM-only in between - which is also why losing up to
60 seconds of settings on an abrupt power cut is expected, and why a derived index (rather than a
stored one) is the right design. The unpack itself remains the thing to avoid repeating hourly.

**Interactions to decide:**

* a manual selection (web UI, MQTT, or the button in TODO 1) - does it last until the next boundary
  (simplest, and matches how `overrideUntilNextChange()` behaves for on/off) or pause the schedule?
* `SLIDE_SHOW` and `WEATHER` already use "the face" to mean the slide set and the icon pack
  (`setFace()`, `main.cpp:1745-1754`) - decide whether the schedule rotates those too or only
  `clock_face`
* a set deleted from the Files page while it is in rotation - the enumerator skips it naturally, but
  the stored `clock_face` may then name a missing set; fall back to the first available

**UI and remote control:** a slider/stepper for `face_cycle` on the Files page (`/faces.html`) and
nothing else - a period and "off" is a complete feature. Every config item is automatically writable
over MQTT with `~/set/<item>` (`mqttBroker.cpp:337-362`), so Home Assistant gets it for free.

**Workaround today, no firmware:** an HA automation or cron job publishing
`clock/<id>/set/clock_face` with the next name every hour does the same thing, if an MQTT broker is
already set up - which is also the cheapest way to try the idea before building it.

## 7. A second gesture on the one button: double click

**Why this is a design question, not a coding one.** The state machine in `Button::getEvent()`
(`Button.cpp:45-98`) emits `button_clicked` at *release* within 500 ms, and `long_press` the moment
500 ms pass while held. To tell a double click from a single one, the single click has to be **held
back** for the double-click window (~350 ms) - so every existing single-click function (cycling
time/date/weather on the IPSTube) would respond a third of a second later. That tradeoff is the whole
problem.

The polling supports it easily: `readButtons()` runs every 10 ms (`DEFAULT_MAIN_SLEEP`,
`main.cpp:688,904`) and `Button::state()` already debounces 50 ms (`Button.cpp:15-24`), so a 350 ms
window is about 35 polls - plenty of resolution.

**Three ways to pay for it, cheapest first:**

1. **A hold ladder instead of a second click** - click < 500 ms = next mode (today), hold 500-1500 ms
   = display on/off override (today), hold > 1500 ms = the new action (next face, or open the faces
   menu). Zero added latency, about ten lines, no interaction with the screensaver wake. Take this
   unless a double click is wanted for its own sake.
2. **Optimistic click with rollback** - act on the first click immediately, and if a second click
   arrives within the window, undo it and do the other thing. Cheap only when the single-click action
   is reversible: mode cycling is (remember the previous `time_or_date`), a face change is not, because
   it already triggered an unpack.
3. **Defer the single click** - the textbook double click. Needs `Event::double_click` added to
   `Button.h:15`, a `lastClickTime`, and a tick that emits the pending single click when the window
   expires. Cost: 350 ms on every single click.

**A compromise worth considering:** defer only while the displays are **off**. A press there already
just shows the clock for 10 s (`IPSClock.cpp:71-74`), so 350 ms is invisible, and at night the second
gesture can change the mode or face without touching the daytime feel.

**The subtle bug in option 3:** `onButtonEvent()` swallows any event while the screensaver is running
(`main.cpp:572-575`). With deferred clicks, "wake press, then another press 200 ms later" pairs into
a double click *after* the wake was swallowed - so waking the clock would also fire an action the user
never asked for. The pending click has to be cleared when an event is swallowed, which couples
`Button` to the screensaver logic. Test that sequence specifically.

**What the second gesture should do** - this is the natural companion to TODO 1's `button_click_action`,
as `button_double_action` or one gesture map:

* cycle the clock face - the thing the button cannot do at all today
* open and close the **faces menu**: `initFacesMenu()` and `menu->up()/down()` already exist
  (`main.cpp:1772`, used at 607) and `setFace()` applies a choice (`main.cpp:1745`), so a one-button
  menu is "click = next entry, hold = choose, double click = open". That is the biggest win available
  to a one-button clock, and it needs no new drawing code
* step the brightness (`brightness_config`, 0-255)
* force an NTP resync, or toggle the screensaver

**Details that will bite:**

* the window must stay well under the 500 ms long-press threshold or the gestures collide, and a *held*
  second press has to remain a long press - long press should win, because it fires while held
* `Button::clicked()` (`Button.cpp:41-43`) is a trap: it calls `getEvent()` again and consumes the
  event. It is unused today; delete it rather than build on it
* events are queued (`queueButtonEvent`, `main.cpp:670-674`, 8 slots) and only dispatched when the
  clock task can take `memMutex` (`main.cpp:911-914`), so they can arrive late but stay in order - a
  deferred click must survive that delay
* none of this is testable without a rebuild: add temporary `Serial` prints in `getEvent()` and try a
  350 ms window for a couple of minutes before settling on the constant

## 8. Effects other than the matrix rain

**What exists, and the shape it has.** `DigitalRainAnimation` is the only effect, and it is a good
template rather than a one-off: static config items, `init()`, `loop()` answering "should I draw a
frame?", `animate(brightness)`, `pause()`/`resume()`. It draws into the **shared** `StaticSprite` and
pushes it with `chip_select.setAll()` (`TFTs.cpp:449-470`), so one frame goes to **all six tubes at
once**. Two things that look like effects are dead code in this build: the `TFTS_FX` GREYSCALE/TINT
colour transforms (`TFTs.h:44-52`, applied while decoding at `TFTs.cpp:1022`) and the `SMOOTH_FONT`
variant of the rain - neither flag is set in `platformio.ini`. So new effects start from nothing, but
the pattern is established and the colour transforms are half-built already.

**Image based or procedural? The matrix is procedural** - a font, an HSV colour, a per-column state
machine, no assets at all. Both are possible; the choice is flash against code, plus one number that
decides what is even possible:

> a full 135x240 16-bit frame is 64.8 KB, which is **~13 ms** on the 40 MHz SPI bus
> (`SPI_FREQUENCY=40000000`). One push broadcasts to all six tubes, so a full-frame effect tops out
> around 40-50 fps; give each tube a *different* frame and it is six pushes, ~78 ms, **12 fps**.

That last point is the one that catches people: anything with per-tube differences - a wave running
along the tube, balloons entering at one end and leaving at the other - must draw **sparse** (only the
pixels that changed, as the rain does when it clears one 15 px column, `DigitalRainAnimation.cpp:110-132`),
not full frames.

**Procedural** (snow, fireworks, confetti, balloons):
* no flash, starts instantly, and it can react to state - brightness, hue, the hour it is celebrating
* each effect is bespoke code and cannot be authored by anyone who does not write C++
* a celebration with balloons is a good fit: ~30 particles, each an ellipse plus a string, drawn into
  dirty rectangles at 15-20 fps, and it can spell the hour instead of being generic

**Image based**:
* reuses the face machinery - BMP frames plus `.info` `refresh_delay`, unpacked by `ImageUnpacker`
* an effect should be **one image per frame, broadcast** (like the rain), not 14 files like a face set
  (379 KB unpacked, `readme.md:371-376`): 64.8 KB per frame at 16-bit, 32.4 KB at 8-bit, 16.2 KB at
  4-bit, 4 KB at 1-bit. So 20 frames is 1.3 MB today - a fifth of the 6.75 MB partition - or 324 KB at
  4 bit. **TODO 4 is what makes image-based effects affordable**, and 4-bit BMPs already decode.
* the unpack is the tax: a few seconds per 424 KB (TODO 2), competing with face sets for flash, so this
  only feels right after TODO 3/4
* a hybrid is probably best where a designed look matters: bitmap background, procedural motion on top,
  with `StaticSprite::pushImageWithAlpha()` already there (`TFTs.h:18-19`)

**Compositing with the clock is not needed**, which simplifies everything: an effect can draw full
screen on black and, when it ends, `invalidateAllDigits()` repaints the face from the cache - that is a
re-read of the BMPs, not an unpack. **When it could play** (hooks that already exist):

* **hourly** - `updateSchedule()` already runs once a second (`IPSClock.cpp:44-69`), so a top-of-hour
  check belongs there. Two traps: `struct tm now` is only filled when `display_on != display_off`, so
  read the time in the new code rather than reusing `now`; and guard on `clockOn()` so an effect cannot
  light the tubes at 3 am, and on time being valid - `timeSync->initialized() || rtcTimeSync->initialized()`,
  as `main.cpp:784` does
* **a date** - same place, `tm_mday`/`tm_mon` against a short list (`"24/12,01/01"` is nowhere near the
  255 character limit), which is what a birthday or anniversary actually wants
* **instead of the rain** - `screen_saver` is a byte with 0 = blank, 1 = matrix (`ScreenSaver.h:8-11`),
  so 2, 3, 4... are free, plus a "random effect each time" mode
* **on demand** - MQTT (the discovery code around `mqttBroker.cpp:600-630` shows how a text or select
  entity is published), the web UI, or the second button gesture from TODO 7
* **at transitions already announced by a status message** - wifi connected, unpack finished, NTP
  resync. `setStatus()` is the existing "cover the face for five seconds" mechanism, and
  `checkStatus()` (`TFTs.cpp:259-286`) is exactly the "cover, then `invalidateAllDigits()` on expiry"
  pattern an effect should copy rather than invent
* **never** while a menu is open (`menuDrawn`), while images are unpacking, or while TLS has the
  display buffer - and an effect must not be a way to wake displays that the schedule turned off

**What adding one actually costs.** The drawing is the easy part. An effect touches the effect class,
a `matrixConfig`-style config set *and* its root checksum groups (`main.cpp:373-421`) *and*
`upgradeEEPROM()` (see TODO 6), the MQTT entity table (`mqttBroker.cpp:78-84`), the settings page
(`matrix.html` via the `SETTINGS_PAGE` macro, `main.cpp:1568,1586`) and the `updateDisplays()` switch
(`main.cpp:741-751`). Five files before a pixel moves - so pick the effect that earns it, and reuse the
shared sprite (`StaticSprite::output_buffer`, 64.8 KB static, `TFTs.h:22`) rather than allocating a
second full-screen buffer: unpacking and TLS already fight over RAM.

**Cheapest things to try first:** a second procedural effect behind the existing `screen_saver` byte
(nothing new in the config, no new page), and reviving the dormant `TFTS_FX` transforms as a
decode-time look - they cost one `#define` and a dropdown.

## 9. Fade a new image in, instead of snapping to it

**Today** every image change is instant: the new BMP is decoded into the sprite and pushed. That covers
a face change (`checkIconPack()` then `invalidateAllDigits()`, `IPSClock.cpp:89-101`), the
time/date/weather/slideshow modes (`IPSClock::loop()`, `IPSClock.cpp:167`), weather icons and custom
data. All of them funnel through `TFTs::showDigit()`/`drawImage()`, which is the one place a transition
would need to hook.

**There are already two brightness mechanisms, and which one you get depends on the build** - this
decides everything:

* `ipstube_dim` sets `DIM_WITH_TFT_BACKLIGHT_PIN`, and then `SET_DIMMING(lvl)` is one
  `ledcWrite(TFT_PWM_CHANNEL, ...)` on the shared backlight pin 4 (`TFTs.cpp:17-27`). There a fade is a
  handful of PWM writes: dip towards 0, swap the images, ramp back. Free, perfectly smooth, whole
  panel, no extra RAM
* the plain `ipstube` build does not define it, so `SET_DIMMING(lvl)` is `invalidateAllDigits()`
  (`TFTs.cpp:28-30`) and brightness is applied **per pixel while decoding** (`TFTs.cpp:1035-1040`).
  A fade there is pixel work

**The constraint that decides the design: there is exactly one frame of RAM.**
`StaticSprite::init()` sets `_img8 = output_buffer` (`TFTs.cpp:171`), so the sprite's pixels *are* the
single static 64,802 byte buffer (`TFTs.h:22`). There is no second frame, no PSRAM (`board =
esp32dev8MB`, whose `maximum_ram_size` is all the board has: 327,680 bytes, and no `BOARD_HAS_PSRAM`
anywhere), and the weather task already borrows the display buffer for TLS (`main.cpp:987`). A real
crossfade - old pixels and new pixels blended - needs another 64.8 KB, a fifth of the chip's RAM, that
is not obviously there.

**And it would not be worth the RAM.** One push per digit is 64.8 KB, about 13 ms at 40 MHz, and a full
face change is six digits, so **~78 ms per step: a crossfade runs at roughly 6-12 fps**, which reads as a
grey smear rather than a dissolve. **A dip through black looks smoother for exactly the same money and
needs no second buffer.**

**So: fade through black, inside the digit draw path.**

* fade *in* by decoding the new BMP with a temporary brightness ramp and pushing once per step - the
  decoder already scales by `dimming`, so this is a loop rather than new maths. Four steps is four
  pushes per digit, about 310 ms for all six tubes plus ~600 KB of flash reads
* fade *out* is the same in reverse, but note the old pixels are gone the moment the sprite is
  overwritten, and after `drawImage(digit)` the sprite holds only the last-drawn digit - so a per-digit
  fade out has to re-read the old name first. Skipping the fade out and fading in is 90% of the effect
  for none of that cost

**The trap that will bite:** do not drive the ramp through the public `setDimming()`. On the non-dim
build `SET_DIMMING` **is** `invalidateAllDigits()`, so every step would invalidate the digits it just
drew and the clock would redraw forever; `setDimming()` also caches on `dimming != this->dimming`. Use a
separate field that the decoder reads during the transition, then restore it. Also `USE_DMA` is in play:
pushes go through `pushImageDMA`, so wait for `dmaBusy()` before touching the buffer - the existing code
already does that.

**When it must not fade:** at boot while `enableAllDisplays()` runs, during an unpack (the progress meter
*is* the transition), with the menu open (`menuDrawn`), when the display is off (`!clockOn()`), and on
every one second tick. The last one is free: `setDigit()` already knows whether the name changed
(`changed`, `TFTs.cpp:611-616`), so only fade real image changes.

**Where it would be seen most:** the slide show, which changes images every 10 s, and the weather icons.
A clock face change takes seconds to unpack anyway (TODO 2), so the fade is the small part of that wait.

**Config:** `image_fade` in steps, 0 = off, maybe 0-8 - which means the same pipeline as TODOs 6 and 8:
a config set, the root checksum groups, `upgradeEEPROM()`, the MQTT entity table and a settings page.

**Cheapest experiment first:** on `ipstube_dim`, dip the backlight around the existing face swap. About
ten lines, no config, and it answers "does a transition look good?" before anyone writes the pixel
version. Before ever allocating a second frame, add `ESP.getFreeHeap()` logging next to the existing
`"Draw image took %d ms"` message (`TFTs.cpp:639-641`, needs `DEBUG_OUTPUT`) - there is no heap logging
in the firmware today.

## 10. Keep diagnostics across reboots and show them in the web UI

**Problem:** the Info page shows live values such as uptime and free heap, but they disappear on a
reset. Serial/debug logs are not persisted for later viewing in the UI, and a hard lockup may not
produce a panic message at all. That leaves a black display and an unresponsive button with no record
of what happened immediately before it.

### Freeze investigation on 2026-12-17

EVERY 4-5 days this happens. All displays went dark while the background LEDs stayed on. The displays came back after a
normal power cycle. We made no changes to firmware or settings.

1. We unplugged the clock, held the button while connecting USB-C to the PC, then released it
   after about one second. This starts the ESP32 ROM downloader and leaves the displays dark.
   The CH340 appeared on COM6 this time. Check the port each time, as it was previously COM5.
2. Before starting the clock firmware again, we read the partition table at `0x8000` and confirmed
   the 64 KiB `coredump` partition at `0x7F0000`. We verified the transfer checksum and saved
   the raw partition. It contained image metadata including Adobe Photoshop
   and ICC profile strings. We found no recognizable crash report. The origin of those bytes is unknown.
3. We started a serial logger at 115200 baud, unplugged the clock for five seconds and reconnected
   it to the same port **without holding the button**. The startup log
   initially captured just these two lines at 08:57 local time.

```text
setup() running on core 1
240
```

The cause remains unknown. The logger saw the new boot only and may have missed early output
while USB reconnected. The absence of a panic or watchdog message does not rule out either event.

**Next time**, if the clock is already connected to the PC, save any live serial output before
cutting power. A power cycle loses volatile state. Save each investigation under fresh filenames.
When implementing diagnostics, verify that a test panic produces a decodable dump and that the
last saved checkpoint survives a power cut even when no panic occurs.

### Proposed diagnostics

**Wanted:** add a Diagnostics page, or a section on Info, that shows the previous boot and a small,
persistent history:

* reboot time, reset reason, firmware revision, and uptime at the last checkpoint
* a bounded ring of events stamped with RTC/NTP time when known and uptime otherwise: WiFi
  disconnect/reconnect, NTP result, weather fetch result, face/icon unpack result, watchdog or panic,
  display on/off state, and critical heap snapshots
* the panic summary/backtrace and a way to download the raw core dump for offline symbol decoding

The current Info page fields can remain as the live section. Preserve the prior boot's final known
state separately, then append only meaningful events to a rotated, size-limited LittleFS log; do not
write on every main-loop iteration or every second. Use an atomic update or temporary-file-and-rename
pattern so a power cut during a log write does not destroy the previous record. Keep WiFi passwords,
MQTT credentials, and API keys out of the diagnostic data and UI.

**Use the partition already present:** the installed 8 MB partition table reserves a 64 KB `coredump`
partition at `0x7F0000`. Confirm ESP-IDF core-dump capture is enabled and retain the matching firmware
symbols with each build. After a panic and reboot, read that partition and expose a concise reset reason
and backtrace in the UI; offer the raw dump for the full offline analysis. A pure deadlock may not
create a core dump, so add a task-heartbeat/watchdog path that can distinguish a stalled display or
network task from an ordinary reset and preserve its last checkpoint before restarting.

**Cost:** this needs firmware and web UI changes, and a rebuild. The settings pages are embedded in the
app image, so it should still be possible to install the feature with `-AppOnly`; the coredump partition
must stay in the partition table during upgrades.

## 11. Recolor an uploaded clock face, preview it, then save and use it

**Wanted:** add a Color control to each clock-face row on the Files page. Let the user adjust a hue
slider (0-360 degrees) and color strength, see the result on a six-digit preview, then choose **Save &
Use**. Keep the uploaded archive untouched and allow the saved color to be reset to the original.

Support both common cases: shift the hues of an already-coloured face, and colorize a monochrome face
while preserving its light and dark shading. Store the chosen transform per face so switching to another
face and back restores its color. Keep it scoped to clock faces; weather icons and slide-show images
should retain their existing colors.

**Preview plumbing already has a TODO:** TODO 5 fetches the uploaded `.tar.gz` and composes a browser
preview from its BMP digits. Apply the color transform to those decoded pixels as the hue slider moves;
do not select or unpack the face just to preview it. Saving applies the same transform in the firmware's
BMP draw path, saves the small per-face color setting, and selects the face. The next draw should be
invalidated so the active clock updates immediately.

**Implementation lead:** `TFTS_FX` already has dormant GREYSCALE/TINT transforms (`TFTs.h:44-52`,
`TFTs.cpp:1022`), and the BMP decoder handles palette and true-color images. Extend that path with the
same hue/colorize operation used by the browser preview. Preserve alpha and luminance, then let the
existing brightness/dimming path continue to control day and night intensity. Store only hue and
strength metadata per face rather than rewriting or duplicating every BMP in flash.

**Watch out:** the preview and device renderer must use the same color math or the saved face will look
different from the preview. Include grayscale, indexed-palette, and 16-bit alpha BMPs in the preview
checks, and keep the original archive available for reset or a later hue choice.

**Cost:** browser UI, firmware draw-path, and per-face setting changes, so this needs a rebuild. As with
the other embedded settings pages, the app-only flash should be enough; previewing an inactive face
stays in the browser and does not trigger the several-second unpack described in TODO 2.

## 12. Update the firmware through the web UI

**Possible, with a one-time partition change.** The current 8 MB layout has `otadata` but only one
1.44 MiB application slot (`0x10000`-`0x180000`), so it cannot safely keep the running firmware while
writing an update. The 2.1.6 app image is about 1.31 MB, so two slots of the current size fit in flash.

**Wanted:** add an authenticated Firmware Update page that accepts the correct IPSTube image, streams
it directly into the inactive OTA slot (never buffer the whole image in RAM), verifies it, and reboots
into it. Keep the previous slot as rollback if the new image fails to boot. Check the image and board
variant before selecting it, and show upload, verification, reboot, and rollback status in the UI.

**Partition change:** retain NVS, `otadata`, and the 64 KB `coredump`; add an `ota_1` slot of `0x170000`
bytes after the existing `ota_0` slot. This moves the filesystem start from `0x180000` to `0x2F0000`
and shrinks LittleFS from `0x670000` (6.5 MiB) to `0x500000` (5 MiB). First measure current filesystem
use and back up uploaded faces/files. Enabling OTA needs one USB flash with the new partition table and
a filesystem migration/restore; subsequent firmware-only updates can then happen over WiFi without
rewriting LittleFS or NVS.

**Watch out:** test interrupted uploads, bad hashes, wrong hardware variants, and failed boots to verify
that the current firmware still starts and uploaded files survive. Do not add an endpoint that writes
arbitrary flash offsets; it must only update the inactive application partition.

**Cost:** OTA upload/verification/rollback handling, UI, and a new partition layout, plus migration and
failure testing. Budget roughly 3-6 development days, not counting time to back up and restore the
clock's files during the one-time USB conversion.
