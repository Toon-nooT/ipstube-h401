# Unpacked faces in memory, not in the file system

A clock face is a `.tar.gz` of BMPs. To show it, it has to be unpacked. That used to go into the file system, and for each kind (faces, weather
icons, slides) [two sets stayed there](face-cache.md). With [2 MB of extra memory](extra-memory.md) they're unpacked there instead.

Measured on the clock (2026-12-23), with 21 faces on it:

| | In the file system | In memory |
|---|---|---|
| Changing to a new face | 3.2 to 3.8 s | **0.2 to 0.3 s** |
| Room the unpacked sets take on the flash | 1.5 MB | **none** |
| Free for faces | 0.4 MB | **1.9 MB** |
| Written to the flash at each change | 250 to 500 KB | **nothing** |

## Where the space went

"My 21 faces are 2 MB together, so why is a partition of 4.9 MB full?" In KB:

| | |
|---|---|
| The 21 faces | 2,100 |
| **Unpacked: two faces, weather icons, slides** | **1,564** |
| Weather icons and slides, packed | 472 |
| The web pages, and their copies for older firmware | 330 |
| Folders and logs | some 130 |

Every file takes whole blocks of 4 KB, and so does every folder, twice.

## How it works

- `src/ImageStore.*`. An archive is unzipped **as a whole into one block**, by the decompressor in the chip's ROM, or [`Unxz`](4-bit-faces.md#even-smaller) for a `.tar.xz`. The tar stays as it is: a list says where in it each
  image starts. Nothing is copied. Its checksum is checked.
- **An image is read as a file.** `MemoryFile` is an Arduino `File` whose contents are in memory, so what draws BMPs didn't have to change. While one is open its set
  can't disappear.
- **As many sets stay as there's room for**, four to six with the weather icons and slides. The one that was used longest ago makes way, but never one that's in use. 256 KB
  stays free for the web server and secure connections. So going back to a face from before takes no time at all.
- **If a new face doesn't fit next to the one it replaces**, the old one makes way first. It's on the displays already, and nothing reads it meanwhile. Without this a large
  8-bit face went to the flash now and then, which took 15 s.
- **After a restart** the sets in use are unpacked again, in 0.7 s for all three.
- **Nothing is unpacked ahead of time** any more, not for the [rotation](face-rotation.md) either. A change takes 0.2 to 0.4 s, so there's nothing left to win.
- **What's in the file system from before goes** five and a half minutes after a start. Not sooner: [after an update](update-over-wifi.md) the firmware from before may still
  come back until then, and that one needs it.

## What if

- **There's no PSRAM:** then everything works as it did, in the file system.
- **A set doesn't fit**, or is over 1.5 MB unpacked: the same, for that set.
- **The archive of the face in use was deleted, and then the clock restarts:** there used to be an unpacked copy. Now it shows the first face it finds.
- **An archive is damaged:** the face from before stays, and the page says so.

## Not done

A format of its own for the images, that would make the archives another 28% smaller: [the estimate](4-bit-faces.md#even-smaller).
