# Two cache directories: going back to a face is instant

> With the H401's extra memory this is only the way out for a set that doesn't fit there: [unpacked in memory](images-in-memory.md).

## What it does

Each image cache (clock faces, weather icons, slides) gets a second directory next to it:

| cache | directories |
|---|---|
| clock faces | `/ips/cache`, `/ips/cache_2` |
| weather icons | `/ips/weather_cache`, `/ips/weather_cache_2` |
| slides | `/ips/slides_cache`, `/ips/slides_cache_2` |

A set is unpacked into the directory **not** in use. Once all of it is there, a small file `.set` in that
directory names the set, and the displays switch over. So:

- **Switching to the set used before needs no unpacking**: only the six images are drawn. Going back
  and forth between two faces (or rotating between two with `face_cycle`) is instant.
- **A failed unpack leaves the set in use whole**: before, the cache was emptied first, and the old set
  had to be unpacked again.
- **A restart finds the set in use by its `.set` file.** Nothing is unpacked while the clock starts, as
  before.

Any other set still takes the same few seconds: the time goes into erasing and writing ~424 KB of
flash, see "Why switching a clock face takes a few seconds" in
[the notes](../history/first-days-with-the-clock.md).

## Design decisions

- **Two directories, not an LRU of N.** The first plan "small version": no eviction, no settings,
  and most of the value (going back, A/B rotation). The full version stays possible: the `.set` file
  and the "unpack beside, then switch" step are what it needs too.
- **Tar verify stays on**, as long as that library was used, [until 2026-12-24](unpacking.md) (TODO 2's first "cheap win" is dropped). ESP32-targz unpacks without an
  intermediate file, so the health checks only re-open each written file to compare sizes, about 14
  opens a set: tens of milliseconds against seconds of flash writes. They are also what reports a full
  filesystem (`ESP32_TARGZ_FS_*` errors, `outOfSpace()`), and the Clock Faces page message depends on that.
  The diagnostics build logs `unpacked <set> in <n> ms`, so this can be measured on the clock.
- **The `.set` file is written last and removed first.** An interrupted unpack leaves a directory
  without it, and such a directory is never taken for a set.
- **Short of space, it falls back to one directory.** If the new set doesn't fit beside the one in use,
  the other directory is emptied and the set in use is replaced, as before. It never fails where the
  old code would have succeeded.
- **Upgrading from one directory:** the first time the clock starts with this firmware and finds no
  `.set` files and no `_2` directory, it takes `/ips/cache` (or the filesystem image's) to hold the set
  in use, as the old firmware did, writes its `.set` file and creates the `_2` directory, so this is
  done only once.
- **Invalidation:** replacing a set by upload (web or MQTT, both go through `filesChanged()`) removes
  the `.set` file of a directory holding it. The set in use is then unpacked again, into the other
  directory. Deleting a set leaves its directory alone: it can't be chosen any more, and if a set with
  that name is uploaded later, the upload forgets the old one.
- **A scheduled face isn't saved** (`face_cycle`, see `face-rotation.md`), and the config is committed
  only once a minute. After a power cut the stored face is often the one before; it's still in its
  directory, so the clock starts with whole images either way.

## Space

The second directory holds up to one more unpacked set: 228-504 KB per cache, measured in the parent
readme (`original` 424 KB). The unpack's space check counts both directories as reclaimable, so a set
that fit before still fits. The **upload** check (`contentLength + 8192 <= fsFreeBytes()`) doesn't: with
a nearly full filesystem, an upload can be refused where it was accepted before. Delete a set, or switch
to a smaller one twice, to free that space.

## Settings checksum and upgrade

No settings added: the checksum and `upgradeEEPROM()` are not affected.

## Files

- `src/ImageUnpacker.h`, `src/ImageUnpacker.cpp`: the two directories, the `.set` file, `inUse()`,
  `cacheDir()`, `forget()`; `unpackImages()` unpacks into the directory not in use
- `src/TFTs.cpp`: `drawImage()` reads from `ImageUnpacker::cacheDir()`
- `src/IPSClock.cpp`, `src/Weather.cpp`, `src/main.cpp` (slides): the check also runs once after a
  restart, to find the directory; a reload forgets the set first
- `src/main.cpp` `filesChanged()`: an upload forgets the set
- Simulator: `server.js` tells the page whether the firmware has two directories (`model.cacheDirs`);
  `public/app.js` skips the unpack time for the face before. Not simulated: invalidation by upload.

## Test on the clock

The Diagnostics log on the Info page shows every unpack with its time.

1. First start: the face shown is the one from before the flash, with no unpack. The filesystem now has
   `/ips/cache_2` (empty).
2. Choose face B: it unpacks (meter), as before. The log says `unpacked /ips/faces/B.tar.gz in n ms`.
3. Choose face A again: **no meter**, the digits change at once, and no new `unpacked` line.
4. Choose C, then B: both unpack (only the one before is kept).
5. Restart (power cycle) after step 3, and again a minute after choosing a new face: the face shown is
   whole each time, with no unpack while starting.
6. Upload a new version of the face in use: it unpacks again and shows the new images. Upload a new
   version of the face before, then choose it: it unpacks (not the old images).
7. Weather icons and slides: switch between two packs and back, as in 2-3.
8. Compare the `unpacked ... in n ms` times with the release's switch time (stopwatch) to confirm the
   flash writes, not the verify, are the cost.

## Porting notes

- Generic: no hardware dependence; all boards get it.
- The `_2` directories and `.set` files are invisible to the web UI and to an older firmware, which
  keeps using `/ips/cache` only. After going back to the release, the displays can show the set
  `/ips/cache` last held instead of the chosen one, until the face is next changed. The `_2`
  directories then only take up space; deleting them needs a filesystem tool.
- Upstream might prefer `/ips/cache/<set>/` directories (the full TODO 3); this is the step before it.
