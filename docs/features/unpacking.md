# Unpacking a face into the file system

This is for a clock **without extra memory**, where a face has to be unpacked into files before it can be shown. With PSRAM it's done [in memory](images-in-memory.md), in 0.2 to 0.3 seconds.

## Why it was slow, and the fix

In EleksTubeIPS up to v2.2.1, with some 30 faces on the clock, changing to another one takes 17 to 22 seconds. It hardly matters how large the face is.

**The cause:** its library, ESP32-targz, asks for the free space before every file it writes. `LittleFS.usedBytes()` finds that out by walking the whole file system, which takes longer the more there is on it, and a face has 12 files or more.

**The fix:** look it up once, before unpacking, and subtract what each file takes, in whole blocks of 4 KB. That brings it down to some 4 seconds, and it's the easiest change with the largest effect for any clock with this firmware.

## An unpacker of its own

This firmware doesn't use ESP32-targz any more. A part of it, TinyUntar, is under the GPL, which can't be combined with [the licence of this project](../../LICENSE-CODE.md). `QuietUnpacker` takes its place:

- It reads a flat `.tar.gz` with ordinary files, and refuses anything else or anything damaged.
- **It takes 5 KB of ordinary memory**, and 32 KB that's only read and written 32 bits at a time. An ESP32 has such memory (IRAM) that's of no use for anything else, so the clock can go on while it unpacks.
- It only looks at the free space when a write fails.
- It took 15 KB off the firmware.
- A face takes 7 to 8.5 seconds this way. That's slower than the library with the fix, but it can be done [ahead of time](face-rotation.md) while the clock goes on.

## Files

- `firmware/src/QuietUnpacker.*`: unpacks, and knows nothing of Arduino. It gets functions to read, create and write
- `firmware/src/ImageUnpacker.*`: which face goes where, and what to do if it fails

## Check it

1. Choose a face that isn't unpacked yet. The log at `/diag/events.log` ([diagnostics](diagnostics.md)) says how long it took.
2. Fill the file system until a face just doesn't fit: the page says "Not enough space!", and the face from before is still there.
