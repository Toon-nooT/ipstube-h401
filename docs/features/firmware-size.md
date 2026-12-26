# Room in the firmware

A firmware may be 1,572,864 bytes, as there are two of them on the flash for [updates over Wi-Fi](update-over-wifi.md). On 2026-12-24 there were 3.6 KB left, too few for another live face.
After this there were 90.7 KB, and with live bees and another fair, whose drawings are in the file system, 88 KB; with that, `delaunay` and the films 74 KB, and after the review of that night, with three live faces fewer and a new `ferro`, 69 KB. With the diorama 48 KB: that's what's left next to `firmware.bin` itself. PlatformIO's count is some 6 KB lower than that file, and the numbers before this one are from there. After the pages and the icon, below, 62 KB.

## What was done

| | Freed | |
|---|---|---|
| `printf()` and its relatives | 62 KB | The C library has four of them in a firmware: for strings and for files, each with and without floating point, and one that finds the last digit of a `double`. With `sscanf()` that's some 50 KB, and it brings in more. `SmallPrintf.cpp` does what's needed in about 4 KB, for the libraries too: the linker takes the first it finds |
| Drawings to the file system | 25 KB | The digits of the flip clock and the balloons, and the snow crystals. `/art.bin`, loaded while a face or effect needs them. See `Art.h` and `tools/facekit/pack-art.py` |

On 2026-12-25 another 17 KB:

- **What the pages share is in there once** (13 KB). They were packed already, but each had the same script for the theme and for passwords in it, inlined. That's `/common.js` now, served by the firmware as `/theme.css`
  is: see `gulpfile.js`. In the sources nothing changed. Packing them harder, with zopfli, would give another 1 KB.
- **The icon for the home screen of a phone** has 64 colours (4 KB).

Earlier than that: the drawings of the nixie tubes (17 KB, `/tubes.bin.gz`), the half of TLS that's for servers (8 KB, `LibraryStubs.cpp`), and the library that unpacked faces (15 KB, [here](unpacking.md)).

**Without the files** the clock still works: the cards and balloons are empty, all snowflakes are specks. So after an update from before this, `art.bin` has to be sent too.

## Is that printf right?

`firmware/test/printf/compare.cpp` compares it with a full one on a computer: 3 million formats and values by chance, and the reading of time zones as the C library does it. None differ. What it doesn't
do as the standard says: no more than 9 digits behind the point, `inf` from 1e18 on, and `%e` and `%g` come out as `%f`. Nothing in the firmware uses those.

The chip has small versions of these in ROM. They can't be used: they don't print 64 bits, and on chips before revision 3 with extra memory code in ROM runs into a bug of that chip.

## What's left, and what it would cost

Measured in the build of that day, in KB:

| | KB | |
|---|---|---|
| Wi-Fi itself | 290 | Comes compiled. 10 of it is WPA3, which your router may want |
| Network: TCP/IP and mDNS | 128 | mDNS is 25: `ipstube.local` and finding the clock |
| Live faces | 255 | 3 each |
| Encryption | up to 140 | For the weather, which has to come over https. Wi-Fi needs a part of it too, so less than that could go |
| Web pages | 43 | 30 of it could move to the file system, where `app.html` is. Then pages and firmware can be of different versions after an update, which is why they're in there |
| Web server | 32 | |
| Displays | 32 | |
| Reading and writing files | 29 | |
| MQTT, for Home Assistant | 28 | |
| Records of crashes | 19 | Diagnostics, which have found every fault so far |
| Setting up Wi-Fi over USB | 6 | Improv |

Next in line, if it's ever needed: the pages, with a check that says when they don't match.
