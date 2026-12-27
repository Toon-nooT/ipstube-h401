# Faces at 4 bits a pixel

A picture with 16 colours, chosen well, looks good on a display of 135 x 240 pixels, and takes half the room of one with 256. EleksTubeIPS draws such BMPs as it is: **this needs no other firmware.**

All faces in [the collection](../../clock-faces/README.md) come this way. As an example `belgian_frites_cone`:

| | 4 bits | 8 bits |
|---|---|---|
| The `.tar.gz`, which stays on the clock | 111 KB | 206 KB |
| Unpacked | 284 KB | 508 KB |

Take 8 bits for a face with soft gradients if you see steps in them, and have room to spare.

## Convert your own

```sh
cd tools/repack-bpp
node repack.js my_face.tar.gz                    # -> out/my_face_4bpp.tar.gz
node repack.js my_face.tar.gz --method smooth,detail --sheet --pick 2,3,colon --zoom 2     # Compare the two methods
```

It needs Node.js and nothing else. All options are in [its README](../../tools/repack-bpp/README.md). Each file it writes is read back the way the firmware does it, and it stops if that would look different.

## What it saves

| Face | Was | On the flash, unpacked | At 4 bits | PSNR, average / worst | Colour off, worst picture |
|---|---|---|---|---|---|
| original | 8 bits | 424 KB | 240 KB (57%) | 29.0 / 26.4 dB | 5.9% |
| flip_clock | 8 bits | 504 KB | 264 KB (52%) | 36.4 / 35.5 dB | 0 |
| neon | 8 bits | 312 KB | 164 KB (53%) | 35.0 / 33.4 dB | 0.07% |
| divergence | 8 bits | 240 KB | 120 KB (50%) | 33.5 / 31.6 dB | 0.13% |
| ribbon_blue | 8 bits | 228 KB | 116 KB (51%) | 37.5 / 35.0 dB | 0.18% |
| A nixie of 24 bits | 24 bits | 880 KB | 160 KB (18%) | 30.1 / 29.1 dB | 1.1% |

*The first five come with EleksTubeIPS. "On the flash" counts whole blocks of 4 KB, as LittleFS does. "Colour off" is the share of pixels that are off by more than ΔE 20 in CIELAB, which reads as another
colour instead of a shade nearby. It finds lost details, which an average like PSNR hides.*

Faces with 16 colours or fewer, such as many white ones, lose nothing at all.

![original at 3x: source (top), Bayer, Floyd-Steinberg, no dithering (bottom)](4-bit-faces.png)

## How the 16 colours are chosen

Each picture has its own palette. The first entry is black, the other 15 come from the picture. There are two methods:

| | `smooth` (default) | `detail` |
|---|---|---|
| Colours are compared in | RGB, with weights 2/4/3 | CIELAB, which is closer to what the eye sees |
| Steps | Median cut, k-means | The same, and then a rescue of small details |
| Good at | Gradients: sky, glow, wood | Small coloured things: dots, figures, thin wires |
| Weak at | A small detail can take the colour of what's around it | Gradients show slightly coarser steps |

![original, 2, 3 and the colon at 2x: source (top), smooth, detail (bottom)](4-bit-methods.png)

- **`smooth` is the default**, as coarser gradients show on every face and a lost detail only on some.
- **The rescue** in `detail` looks for groups of at least 0.1% of the pixels that are off by more than ΔE 20. In the total error such a group hardly counts. It gets an entry of its own, in place of the one
  that's missed least, as long as the total gets better with those errors counted four times.
- **Black stays black.** Every pixel with all channels at 6 or less (`--black`) becomes pure black and is never dithered, or the background would sparkle.
- **Palette colours are rounded to RGB565 before pixels are assigned to them.** The displays do that anyway, and two entries could end up as the same colour.

**No dithering, by default:**

| | Look | PSNR | Colour off | `.tar.gz` |
|---|---|---|---|---|
| Bayer 8x8 | A regular pattern, clearly visible in dark parts | 25.5 dB | 15.1% | 118 KB |
| Floyd-Steinberg | Grain on the glow | 27.2 dB | 9.3% | 117 KB |
| **None** | Slight steps in the outer glow, otherwise the closest | **29.0 dB** | **5.9%** | **106 KB** |

*For the face `original`.* Dithering also makes the file larger. Try `--dither fs` for photos and skies.

## Even smaller

The collection has every face twice, with the same pictures in both:

| Folder | 500 faces | One | Who can read it |
|---|---|---|---|
| `4bit/`, `.tar.gz` | 33.3 MB | 67 KB | **Any clock** with EleksTubeIPS |
| `4bit-xz/`, `.tar.xz` | 28.6 MB | 57 KB, 14% less | **Only this firmware**, on a clock with [extra memory](extra-memory.md) |

- `tools/facekit/squeeze.py` makes both. The `.tar.gz` files are packed with zopfli, which takes its time to find the smallest: 7% less than usual.
- **The clock reads `.xz`** with `firmware/src/Unxz.*`, some 350 lines of plain C++. An `.xz` needs everything that was unpacked before as its dictionary, so it suits [unpacking in memory](images-in-memory.md) in one piece, and not writing
  to files. The archives have to have one block, a CRC32 and `lc + lp` of at most 3. A face of 98 KB takes 0.37 seconds, and its `.gz` 0.2. Damaged files are refused: tested with 2,004 of them.
- **Browsers can't open `.xz`**, so the web page has its own unpacker, in `firmware/web/src/facepack.js`.
- **Compared with an ordinary `.tar.gz`**, measured on 25 faces: zstd 13% less, brotli 18%, xz 21%.
- **An idea for who wants more:** a format of its own that guesses each pixel from the ones around it and in the picture before, and only stores where that's wrong. Estimated at 28% less than the `.xz`, but it would take the
  clock a second or more for each face, and no other program could open it.

## Good to know

- On a clock that dims its backlights, such as the H401, 4 bits dim like 8. On one that dims in the colours, 16 of them may show steps at night.
- Names on the clock are 25 characters at most. The tool shortens the longest word of a name, so that names stay different, and stops if two would still be the same.

## Files

- `tools/repack-bpp/repack.js`: the command
- `tools/repack-bpp/lib/quantize.js`: palettes and dithering
- `tools/repack-bpp/lib/bmp.js`: reading and writing BMPs, and `firmwareDecode()`
- `firmware/src/Unxz.*`, `Archives.h`: reading `.xz` on the clock
