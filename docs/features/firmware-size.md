# Room in the firmware

The firmware is the program that runs on the clock. The clock keeps two of them, so that [an update over Wi-Fi](update-over-wifi.md) that doesn't start can go back to the one before. That's safe, but it leaves only 1.5 MB (1,536 KB) for each.

That was nearly full: each [live face](live-faces.md) needs about 3 KB, and there was no room for another one. So I made the rest smaller. **That freed about 175 KB**, and with all 83 live faces in it there's still 54 KB left.
Without it, this firmware would be some 120 KB too large to fit.

## What was done

| | Freed |
|---|---|
| **A small `printf`.** That's the function that turns numbers into text. The standard one can do far more than a clock needs, so I replaced it with [a small one](../../firmware/src/SmallPrintf.cpp) | 62 KB |
| **The drawings of the nixie tubes moved out**, to the part of the memory where the clock faces are | 48 KB |
| **So did those of the flip clock, the balloons and the snow** | 25 KB |
| **An unpacker of its own** for the clock faces, instead of a library ([more](unpacking.md)) | 15 KB |
| **What the web pages share is stored once**, instead of in each page | 13 KB |
| **No code for being a secure web server.** The clock only visits secure websites, for the weather, and never is one | 8 KB |
| **Fewer colours in the icon** that a phone puts on its home screen: 64 | 4 KB |
| **Together** | **175 KB** |

## What I decided

- **Drawings don't belong in the firmware.** They're files now, next to the clock faces, where there's much more room. A live face loads its drawings while it's on. The large ones that came later, for the fair, the films and the miniature town, went straight there.
  The downside: if such a file is missing, that face is incomplete. The clock itself still works.
- **The two firmwares stay.** With only one there'd be twice the room, but an update that fails could then only be repaired with a USB cable.
- **The web pages stay in the firmware**, though moving them would free another 30 KB. This way, pages and firmware always belong together after an update.
- **Nothing useful was taken out.** These could go, but I'd rather have them:

| | Takes about |
|---|---|
| Home Assistant (MQTT) | 28 KB |
| Finding the clock as `ipstube.local` | 25 KB |
| Records of crashes, which helped to find every fault so far | 19 KB |
| WPA3, the newest security for Wi-Fi | 10 KB |
| Setting up Wi-Fi over USB | 6 KB |

Most of what's left is Wi-Fi itself (about 290 KB), the live faces (255 KB), the network, and the encryption that Wi-Fi and the weather need.

If it ever gets full again, the web pages are next, with a check that they match the firmware.

## For who wants to do the same

- `SmallPrintf.cpp` replaces the standard functions for the libraries as well, as the linker takes the first one it finds. [A test](../../firmware/test/printf/compare.cpp) compares it with a full one on 3 million random numbers and formats: no differences.
  It has limits that don't matter here: at most 9 digits behind the point, and `%e` and `%g` are written as `%f`.
- The chip has a small `printf` of its own, but it can't be used: it can't print 64-bit numbers, and on older chips with extra memory it runs into a fault of the chip.
- The code for secure servers is left out in [`LibraryStubs.cpp`](../../firmware/src/LibraryStubs.cpp), and the drawings are packed by `pack-art.py` and `pack-tube.py` in [`tools/facekit`](../../tools/facekit).
