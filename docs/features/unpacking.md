# Changing the clock face: from 20 seconds to 4

> Since then it takes 0.2 to 0.3 seconds, [in memory](images-in-memory.md). This is about unpacking into the file system, as a clock without extra memory does.
>
> On 2026-12-24 the library that did it, ESP32-targz, was taken out: a part of it, TinyUntar, has the GPL, which can't go with a licence that asks for
> permission to sell. `QuietUnpacker` does it now, which was written here from the descriptions of the formats. It only looks at the space when a write fails. On the clock,
> with the extra memory switched off: `gingerbread` 8.5 s, `nixie` 6.7 s, `christmas` 7.0 s. It made the firmware 15 KB smaller.

Measured on an H401 with 29-34 sets on it (2026-12-22), before the fix: 16.9 to 22.1 s to unpack a set. It hardly
matters how big: a live face of 18 KB took 19.6 s.

## Cause

ESP32-targz asks for the free space before every file it writes. `LittleFS.usedBytes()` finds that out by walking
the whole filesystem. A comment in `main.cpp` puts that at a quarter of a second; it takes longer the more there is
on it. A set has 12 files or more.

## Change

In `ImageUnpacker.cpp` the space is looked up once, before unpacking, and what each file takes (whole blocks of
4 KB) is subtracted. A set that doesn't fit is still refused, and a write that fails is still reported.

No settings change, so the settings checksum stays the same.

## To test on the clock

1. Choose a face that isn't cached. `/diag/events.log` (with [diagnostics](diagnostics.md)) says how long unpacking took.
2. Fill the filesystem until a set just doesn't fit: "Not enough space!", and the face before it is still there.
