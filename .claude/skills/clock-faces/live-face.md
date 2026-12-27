# A live face, step by step

A live face is a function in the firmware that paints rows of pixels. The simulator runs the same code, so nearly everything can be judged there.
Background: [live-faces.md](../../../docs/features/live-faces.md), which also has how some of them are made, and what makes one fast.

## Which kind

| | For | Look at |
|---|---|---|
| Worked out | patterns, liquids, light, weather | `LiveFluidScenes.cpp` |
| Drawn beforehand | things, people, places | `LiveDioramaScene.cpp` with `tools/facekit/diorama.py`, `LiveFilmScene.cpp` with `films.py` |

The second is quicker to make well. A script draws everything as SVG: a picture for each display, the digits as runs of pixels, and things that move, each with a few frames. The firmware has only
what they do. The file is packed and in the file system, so it hardly costs room in the firmware.

## Where it's put

1. `LiveClock.h`: its name at the end of the list of styles, and its functions.
2. `LiveClock.cpp`: `SCENE("name", "Slider")`, in the same order as that list. `strokesFor()` if it draws its digits with strokes.
3. `LiveHauntedScenes.cpp`: a line in `setHauntedColors()` and one in `drawHaunted()`.
4. `simulator/live/live.cpp`: include the source. `simulator/test/live-face.test.mjs`: its name in `SCENES`. Then all general tests go for it too.
5. With a file of its own as well: `TFTs.cpp` (the table `drawings`), `OTAUpdate.cpp`, `firmware/web/gulpfile.js`, `simulator/live/build.mjs` and `live.cpp`. Search for `diorama`: it's in all of them.

## Inside

- `ages[d]` is how many frames ago the digit changed, `flipFrom[d]` the old one and `shapes[d]` the new one, `lives[d]` how long digits last there. `takes(d, most)` gives a change as much time as
  there is. Always make a quick version too: seconds have less than 25 frames.
- `things[d]` is a small memory for each display, that's **cleared when its digit changes**.
- `chance(a, b)` is a fixed random number: use it for places and moments, so that the same frame always looks the same.
- `c.same(y, key)` skips a row that's still right. Give rows in which something moves the key 0, and put everything else that can change in `c.look(...)`. This is what makes a face fast.
- What moves slowly needs drawing only every second frame, and not on all displays in the same one.
- `more(n)` is the slider, from 0 to n.
- When all colours change at once, set `c.all`: rows are only sent if a checksum of 16 bits differs, and by chance it doesn't.

## Look, measure, finish

```sh
node simulator/live/build.mjs <zig>                                                   # The simulator, from the firmware's sources
node tools/facekit/live-sheet.mjs sheet.png name --text "012345|6789: |12:34p"         # All digits, at four moments of a change
node tools/facekit/live-sheet.mjs change.png name --was 094128 --text 143725 --frames 2,10,20,40,80,160
node tools/facekit/live-sheet.mjs near.png name --displays 2-3 --zoom 4 --frames 60
node tools/facekit/live-sheet.mjs seconds.png name --quick --frames 2,6,10,14          # If it changes each second
cd simulator && node --test test/                                                      # Size of a frame, slider, nothing left behind
cd firmware && pio run -e ipstube_dim_psram
CLOCK=<address> node tools/clock.mjs upload firmware/.pio/build/ipstube_dim_psram/firmware.bin       # Then files that changed, from firmware/data
CLOCK=<address> node tools/clock.mjs measure 25 name_live                              # Frames a second. It also has to keep answering
```

- The clock's data to the displays disturbs its Wi-Fi. A face that sends much all the time is a problem for more than its speed.
- At night the clock may be set to dim. It still draws then, so it can be measured.
- Then: the archive (`tools/facekit/live.mjs`), an animation (`live-gif.mjs`, then `live-small.py`), the overview (`overview.py`), `catalog.mjs`, a row in `docs/features/live-faces.md` and `clock-faces/README.md`, the counts in the
  READMEs, `binaries/`, and a commit.

## Limits

| | |
|---|---|
| Firmware | 1,572,864 bytes at most. A face takes 3 to 13 KB |
| Drawings | some 700 KB unpacked, in the extra memory |
| While drawing | 6 KB for each of two workers, and a small stack |
| Colours | 256, or 128 for each display and time of day as in the diorama |
