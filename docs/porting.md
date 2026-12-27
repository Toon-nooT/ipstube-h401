# Taking a part of this along

Nothing here is offered to other projects as a finished piece. This page is meant to save you, or your AI assistant, the time to find out what depends on what. The code is
[free for noncommercial use](../LICENSE-CODE.md), so for a hobby project: take it. What came from EleksTubeIPS is [MIT](../firmware/LICENSE-EleksTubeIPS.txt).

The original is [EleksTubeIPS v2.2.1](https://github.com/judge2005/EleksTubeIPS/releases/tag/v2.2.1). To see all that changed since, compare
`firmware` with that tag:

```sh
git remote add original https://github.com/judge2005/EleksTubeIPS.git
git fetch original tag v2.2.1
git diff v2.2.1 HEAD:firmware
```

## What each part needs

"Easy" is a file or two and a few calls. "Some work" touches how digits are drawn or settings are stored.

| Part | Its files in `firmware` | It needs | Tied to this clock? | Effort |
|---|---|---|---|---|
| [Live faces](features/live-faces.md) | `src/Live*` | Six displays of 135 x 240, 65 KB for a buffer, 14 KB more | The drawing isn't tied to anything. How it's sent is, see below | Easy in a program of your own: four calls. Some work in a firmware |
| [Effects behind the digits](features/effects-behind-digits.md) | `src/FaceEffect.*`, `Art.h` and its `art.bin` | 6 KB of memory for each display | Size of the displays | Some work: it hooks into how an image is drawn |
| [Recolouring](features/face-colours.md) | `src/FaceColor.h`, `FaceColors.*`, `web/src/facecolor.js` | Nothing | No | Easy |
| [Previews](features/face-previews.md) | `web/src/thumbnails.js`, `facepack.js` | The original's web page | No | Easy, only the page |
| [Collection browser](features/collection-browser.md) | `web/src/facebrowser.*` | `facepack.js`, and `/upload_face` | No | Easy, only the page |
| [Faces in memory](features/images-in-memory.md) | `src/ImageStore.*`, a few lines in `ImageUnpacker.cpp` | PSRAM, some 500 KB for a set | No: any ESP32 with PSRAM | Easy, and the best thing you can do for it |
| [`.xz` archives](features/4-bit-faces.md#even-smaller) | `src/Unxz.*`, `Archives.h`, `web/src/facepack.js` | Faces in memory, 21 KB while it unpacks | No: plain C++ | Easy |
| [Two caches](features/face-cache.md) | `src/ImageUnpacker.*` | Room for a second set, up to 500 KB | No | Easy |
| [Faster unpacking](features/unpacking.md) | `src/ImageUnpacker.cpp` | - | No: the library of the original asks for the free space before every file | Easy, and worth it for any clock |
| [Rotation](features/face-rotation.md) | `src/main.cpp`, `QuietUnpacker.*` | Two caches, and 32 KB of memory that can hold code for unpacking ahead | The ESP32's kind of memory | Easy without unpacking ahead |
| [Fading](features/fade.md) | `src/TFTs.cpp` | Backlights that can be dimmed | Yes, `DIM_WITH_TFT_BACKLIGHT_PIN` | Easy |
| [24-bit faces](features/24-bit-colours.md) | `src/TFTs.cpp` | - | No: a fault in the original | A few lines |
| [Updates over Wi-Fi](features/update-over-wifi.md) | `src/OTAUpdate.*`, `partitions_8M_ota.csv` | 8 MB of flash, and once a cable | The partition table | Easy, but try the way back first |
| [Extra memory](features/extra-memory.md) | `platformio.ini`, a few places | A chip that has it | Yes. For another chip check which pins it takes | Easy |
| [Wi-Fi recovery](features/wifi-recovery.md) | `src/WiFiWatchdog.*` | - | No | Easy |
| [Diagnostics](features/diagnostics.md) | `src/Diagnostics.*` | A partition for core dumps | No | Easy |
| [Button](features/button.md) | `src/Button.*`, `main.cpp` | - | Clocks with one button | Easy |
| [Clock Faces page](features/clock-faces-page.md) | `web/src/facelist.*`, `faces.html` | Nearly all of the above | No | Take what you like |

## Live faces somewhere else

They're the part that's easiest to take: four headers and four source files with no Arduino in them. This is all a program has to do:

```cpp
static uint8_t buffer[LiveClock::BUFFER_SIZE];
LiveClock clock;
clock.begin(LiveClock::styleOf("blackhole"), buffer, 1234);     // The number is for its random choices
for (int d = 0; d < 6; d++) clock.setGlyph(d, "123456"[d]);     // Also ':', 'a' for AM, 'p' for PM and ' '
// 25 times a second:
clock.step();
for (int d = 0; d < 6; d++) clock.render(d, LiveClock::HEIGHT, push, &display[d]);
```

`push(context, x, y, w, h, pixels)` gets the rectangles that changed, as RGB565 with the high byte first. `simulator/live/live.cpp` is a complete example of 60 lines.

- **Another size of display** takes work: the digits are points on 135 x 240, and many scenes are drawn for that size.
- **Fewer displays** is easier: give those that aren't there the glyph `NONE`.
- **Speed**: a face sends 20 to 75 KB for a frame, half of the displays at a time. A full redraw every frame would be 389 KB.
- **On an ESP32 with Wi-Fi**, look at [what the displays' wire does to it](features/live-faces.md#the-wire-and-wi-fi) before you choose a clock speed.

## Would it run faster on another clock?

Quite likely, if that one has a newer chip. I only have mine, so this is worked out and not tried.

The H401 has the first kind of ESP32, with two cores at 240 MHz and 2 MB of extra memory. Everything here was made to fit in that: it draws only what moves, sends only what changed, and does its sums in whole numbers.
All of that helps on any other chip too.

| Chip | Compared with mine |
|---|---|
| ESP32-S3, in the original's build for the third generation of the IPSTube | Two newer cores, at the same 240 MHz, that do more in each tick. Up to 16 MB of extra memory inside, with a faster connection to it: room for more and larger drawings |
| ESP32-S2, in its build for the MarvelTubes | **One** core. Here two draw at the same time, so on this one the heavy faces would be slower |

**But the chip is only half of it. The other half is the wire to the displays**, that all six share. A new picture on all of them is 389 KB, and at the 26.7 MHz that's used here that takes 0.12 seconds: no more than 8 a
second, however fast the chip is. I can't go faster because in my clock that wire sits next to the antenna, and at 40 MHz it [disturbs Wi-Fi](features/live-faces.md#the-wire-and-wi-fi). In a clock where it doesn't, that alone makes it one and a half times as
fast.

- What gains most are the faces that are slow here, at 8 to 13 frames a second: `foam`, `inkdrop`, `lanterns`, `pebbles`, `ferro` and `megacity`.
- The others already run at 20 to 25, and 25 is the most there is: `FRAME_MS` in `LiveClock.h`. For more than that everything that counts in frames has to be looked at.

## Another clock with this firmware

The original's builds for other clocks are still in `platformio.ini`. **They may well build, but I never tried any of them.** What to look at:

1. Pins and display type: `platformio.ini`, `src/GLOBAL_DEFINES.h`.
2. Flash of 4 MB: there's no room for two firmwares, and the live faces make one 1.5 MB.
3. Backlights without a transistor: no fading, and dimming is done in the colours.
4. More buttons: the button settings are only for clocks with one.

## Clock faces

They're not tied to this firmware at all. A face is a `.tar.gz` with `0.bmp` to `9.bmp`, `colon.bmp`, `space.bmp`, `am.bmp` and `pm.bmp`, of 135 x 240
at 4 or 8 bits. How they're made is in [`tools/facekit`](../tools/facekit/README.md).
