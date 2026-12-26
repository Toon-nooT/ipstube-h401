# Faces at 4 bits a pixel

**4 bits is what I use on my clock, for every face.** It looks good on displays this small, and nearly twice as many faces fit. I compared both
versions of `belgian_frites_cone` on the clock itself (2026-12-23):

| | 4 bits | 8 bits |
|---|---|---|
| The `.tar.gz`, which stays on the clock | 119 KB | 206 KB |
| Unpacked | 284 KB | 508 KB |

The 8-bit versions are there for faces with soft gradients, if you see steps in them and have room to spare. All faces in the
[collection](../../clock-faces/README.md) come as 4 bits, and the collection browser chooses those by itself.

The tool is `tools/repack-bpp`. Its output is checked against a port of the firmware's BMP loader.

![original at 3x zoom: source (top), Bayer, Floyd-Steinberg, no dithering (bottom)](4-bit-faces.png)

*`original`, digit 3 and the colon, at 3x zoom, drawn by `firmwareDecode()` as the clock would draw them.
Rows from top to bottom: the shipped 8 bpp set, then 4 bpp with Bayer, Floyd-Steinberg and no dithering.*

## Result

The firmware already draws 4 bpp palette BMPs (`TFTs.cpp` accepts 1/2/4/8/16/24 bpp), so a repacked set
just uploads like any other.

Default method (`smooth`, see below):

| Set | Source | Flash before | Flash at 4 bpp | PSNR avg / worst | Colour off (worst image) |
|---|---|---|---|---|---|
| original | 8 bpp | 424 KB | 240 KB (57%) | 29.0 / 26.4 dB | 5.9% |
| flip_clock | 8 bpp | 504 KB | 264 KB (52%) | 36.4 / 35.5 dB | 0 |
| neon | 8 bpp | 312 KB | 164 KB (53%) | 35.0 / 33.4 dB | 0.07% |
| divergence | 8 bpp | 240 KB | 120 KB (50%) | 33.5 / 31.6 dB | 0.13% |
| ribbon_blue | 8 bpp | 228 KB | 116 KB (51%) | 37.5 / 35.0 dB | 0.18% |
| RealisticNixie | 24 bpp | 880 KB | 160 KB (18%) | 30.1 / 29.1 dB | 1.1% |
| digits_nixie_* (12 sets) | 24 bpp | 960 KB each | 200 KB each (21%) | 29.5 - 33.2 dB | 0 - 3.8% |
| pikmin_flowers (photo-like) | 8 bpp | 504 KB | 280 KB (56%) | 26.9 / 24.4 dB | 16% |
| classic_white, 9_white, ... | 8 bpp | 400-500 KB | ~45-55% | lossless | 0 |

*Flash means 4 KB LittleFS blocks per file, which is what unpacking really uses. Both measures compare
the clock's RGB565 output of the source with that of the 4 bpp set. "Colour off" is the share of pixels
whose colour changes by more than ΔE 20 in CIELAB, so that it reads as a different colour rather than
a nearby shade. It catches lost details, which PSNR averages away. The method doesn't change the size.*

Across all 65 sets here (the 5 shipped with the firmware plus `clock-faces/ready-to-upload`):
**35.1 MB -> 12.2 MB unpacked**.

- 8 bpp sets about halve, as expected.
- 24 bpp sets shrink to a fifth.
- Many `_white` sets use 16 colours or fewer, so they convert with no loss at all.

- The average set is 192 KB at 4 bpp (median 200 KB), so 15 typical sets need about 2.8 MB.
- The 15 largest need 3.7 MB, against 14.1 MB as shipped.

A 4 bpp conversion of a 24 bpp set also avoids the 24-bit colour bug in v1.8.0 to v2.2.1
(`24-bit-colours.md`): palette images never take that code path. So converting is a way to use those
sets on unfixed firmware too.

## Two methods for choosing the 16 colours

Each image gets its own palette: entry 0 is black, and the other 15 come from the image. There are two
ways to choose them, with `--method`:

| | `smooth` (default) | `detail` |
|---|---|---|
| Colour distance | RGB, weights 2/4/3 | CIELAB (follows what the eye sees) |
| Steps | median cut, k-means | median cut, k-means, then the detail rescue |
| Good at | smooth gradients: sky, glow, wood grain | small coloured details: dots, small figures, thin wires |
| Weak at | a small detail can take the colour of its surroundings | gradients show slightly coarser steps |
| original: PSNR / colour off | 29.0 dB / 5.9% | 28.1 dB / 2.6% |
| pikmin_flowers | 26.9 dB / 16% | 25.4 dB / 1.7% |
| led_zepp | 29.6 dB / 9.1% | 27.9 dB / 2.1% |

![original, 2, 3 and the colon at 2x: source (top), smooth, detail (bottom)](4-bit-methods.png)

*`original` at 2x. Rows: the shipped set, `smooth`, `detail`. With `detail` the faint purple wires keep
their colour; with `smooth` the glow is a little smoother.*

**`smooth` is the default** because the coarser gradients of `detail` are visible on every face, while a
lost detail is only visible on some faces. On `pikmin_flowers`, `smooth` draws the blue figure (a dark
teal, about 56,88,88) in brown-grey (115,101,74): in RGB those are only about 30 levels apart, but they
look like different colours. With `detail` the figure stays blue. Use `detail` for a face where a small
colour matters. To decide per set, compare both on one sheet:

```sh
node repack.js pikmin_flowers.tar.gz --method smooth,detail --sheet --pick 2,3,colon --zoom 2
```

**The detail rescue** (`detail` only): median cut and k-means minimise the total squared error, and in that
sum a small but clearly different area hardly counts. The rescue looks for groups of at least 0.1% of the
pixels whose colour is off by more than ΔE 20. It gives such a group an entry of its own, dropping the
entry whose loss costs least, as long as that lowers the total error with noticeable errors counted 4x.
Pixels are then mapped to the nearest entry, in CIELAB too.

(Two tool bugs found on the way, both fixed:

- The comparison sheet paired the 4 bpp images with the source images in tar order, not by name. On
  `pikmin_flowers` this put `space.bmp` under `colon.bmp`, which looked like the colon's dots had vanished.
- Shortening names to 25 characters by cutting off the end gave the four `digits_nixie_big_grid_*`
  colours the same name. Now the longest word is shortened instead, giving `dig_nix_big_gri_blue_4bpp`,
  and the tool stops if two outputs would still get the same name.)

## Dithering: none by default

Three modes were compared at 1x and 3x on `original`, `RealisticNixie`, `flip_clock`, `ribbon_blue` and
`Quantico_colored`:

| Mode | Look | PSNR (original) | Colour off | .tar.gz (original) |
|---|---|---|---|---|
| Bayer 8x8 | regular cross-hatch, clearly visible on the dark mesh at 3x | 25.5 dB | 15.1% | 118 KB |
| Floyd-Steinberg | grain on the glow and the mesh | 27.2 dB | 9.3% | 117 KB |
| **none** | slight banding in the outer glow, otherwise closest | **29.0 dB** | **5.9%** | **106 KB** |

*With the default `smooth` method. Dithering and method can be combined, for example `--method detail --dither fs`.*

Nixie-style faces are mostly black with a few strong hues, so a 16-colour palette chosen per image
has enough steps that the banding is hard to see, and dithering only adds noise.
Dithering also compresses worse, so the upload gets bigger. The tool therefore defaults to `--dither none`.
Try `fs` for faces with long smooth gradients (photos, skies).

Two details that matter on these faces:

- Palette index 0 is always pure black. Background pixels (every channel <= `--black`, default 6) are mapped
  to it and never dithered, so the black around the tube stays black and doesn't sparkle.
- Palette colours are snapped to RGB565 before mapping, because the loader truncates them to 5/6/5 bits.
  Otherwise two palette entries can end up as the same colour on the display.

## Even smaller

The collection has every 4-bit face twice, with the same images in both. All 668 together (2026-12-23):

| Folder | Together | For one | Who can read it |
|---|---|---|---|
| `4bit/`, `.tar.gz` | 40.9 MB | 63 KB | **Any clock** with EleksTubeIPS |
| `4bit-xz/`, `.tar.xz` | 35.5 MB | 54 KB, 13% less | **Only this firmware**, on a clock with [extra memory](extra-memory.md) |

I use the second one. The collection browser offers it only to a clock that can read it, and then as the first choice.

Both are made by `tools/facekit/squeeze.py`. The `.tar.gz` files are packed by zopfli, that takes its time to find the smallest one: 7% less than usual.
`belgian_frites_cone` went from 119 KB to 111, and to 98 as `.xz`. On the clock that takes 0.37 seconds to unpack, and the `.gz` 0.2.

**How the clock reads them:** `src/Unxz.*`, some 350 lines with no Arduino in them. An `.xz` needs all that was unpacked before as its dictionary. That's no trouble
[when a face is unpacked in memory](images-in-memory.md) in one piece, but would be when writing it to files. They're ordinary `.xz` files that any computer opens,
with one block, a CRC32 and `lc + lp` of at most 3. Tested on a computer with all 668, and with 2,004 damaged ones: every one of those was refused. Browsers can't open
`.xz`, so the web page has an unpacker of its own in `facepack.js`.

**Others I measured**, on 25 faces, compared with an ordinary `.tar.gz`: zstd 13% less, brotli 18%, xz 21%.

**A format made for these images** could do much better. An estimate on 40 faces: 37% less than the `.tar.gz` that are here now, and 28% less than the `.xz`. It guesses each pixel from
the ones around it and in the image before, and only stores where it's wrong. It would take the clock a second or more for a face, and no other program could open the files. Not made.

## Dimming

This clock dims with its backlights, so 4 bits dim like 8. On a clock that dims in the colours, 16 of them may show steps at night.

## Files

- `tools/repack-bpp/repack.js`: the CLI (see its README)
- `tools/repack-bpp/lib/quantize.js`: palette and dithering
- `tools/repack-bpp/lib/bmp.js`: BMP reading and writing, plus `firmwareDecode()`, a port of
  `TFTs::LoadImageBytesIntoSprite()` used to verify every written file
- `tools/repack-bpp/lib/tar.js`, `lib/png.js`: no dependencies

## Porting notes

Nothing to port to the firmware. Two options for upstream:

- offer the tool (or a web version of it on the Clock Faces page: the browser can decode the set with
  `facepack.js` and re-encode, which would let users shrink a set before uploading)
- convert the five shipped sets, which saves 0.8 MB of the LittleFS image (1708 -> 904 KB)

Both are the maintainer's call. The look is a matter of taste, so nothing should change by default.
