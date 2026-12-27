# Unpacked faces in memory, not in the file system

A clock face is a `.tar.gz` with BMPs, which has to be unpacked before it can be shown. EleksTubeIPS unpacks it into files. On a clock with [extra memory](extra-memory.md) it can be done there, which makes everything faster and leaves more room for faces.

Measured on an H401 with 21 faces:

| | In files | In memory |
|---|---|---|
| Changing to another face | 3.2 to 3.8 s, [with a fix](unpacking.md) | **0.2 to 0.3 s** |
| Room on the flash for what's unpacked | 1.5 MB | **None** |
| Free for faces | 0.4 MB | **1.9 MB** |
| Written to the flash at each change | 250 to 500 KB | **Nothing** |

That 1.5 MB is a lot: two faces, weather icons and slides stay unpacked, and every file and folder takes whole blocks of 4 KB. The 21 faces themselves are only 2.1 MB.

## How it works

- **An archive is unpacked as a whole into one block**, by the code for it in the chip's ROM, or by [`Unxz`](4-bit-faces.md#even-smaller) for a `.tar.xz`. The tar stays as it is: a list says where in it each picture starts, and nothing is copied. Its checksum is checked.
- **A picture is read as a file.** `MemoryFile` is an Arduino `File` whose contents are in memory, so the code that draws BMPs didn't have to change. While one is open its set can't disappear.
- **As many sets stay as there's room for**, four to six with the weather icons and slides. The one that was used longest ago makes way, but never one that's in use. 256 KB stays free for the web server and secure connections.
- **If a new face doesn't fit next to the one it replaces**, the old one makes way first. It's on the displays already, and nothing reads it meanwhile.
- **After a restart** the sets in use are unpacked again, in 0.7 s for all three.
- **What older firmware left unpacked in the files is removed**, five and a half minutes after a start. Not sooner: [after an update](update-over-wifi.md) the older firmware may still come back until then, and needs it.

## If something is wrong

- **There's no PSRAM, or a set is over 1.5 MB or doesn't fit:** it goes [into files](face-cache.md), as in the original.
- **The file of the face in use was deleted, and the clock restarts:** it shows the first face it finds.
- **An archive is damaged:** the face from before stays, and the page says so.

## Files

- `firmware/src/ImageStore.*`: all of it. `load()`, `use()`, `forget()` and `open()` are what the rest of the firmware needs
- `firmware/src/ImageUnpacker.cpp`: tries it first, and goes on with files if that fails

## Check it

The log at `/diag/events.log` ([diagnostics](diagnostics.md)) says `unpacked in memory`, how large it is and how long it took.

## In another firmware

**With PSRAM this is the part to take first.** It works on any ESP32 that has some 500 KB to spare for a set.
