# repack-bpp

Repacks a clock face set (`.tar.gz` of BMPs) at a lower bit depth, 4 bpp by default. This roughly halves
the flash an 8 bpp set uses, and cuts a 24 bpp set to a fifth. The clock already draws 1/2/4/8 bpp palette
BMPs, so the output uploads as is: no firmware change. Background and results are in
`docs/features/4-bit-faces.md`.

Needs Node 18 or newer. No npm install: it has no dependencies.

```sh
node repack.js original.tar.gz                          # -> out/original_4bpp.tar.gz
node repack.js sets/*.tar.gz --out shrunk               # many sets at once
node repack.js original.tar.gz --dither bayer,fs,none --sheet           # compare dithering modes
node repack.js pikmin.tar.gz --method detail                           # keep small coloured details
node repack.js original.tar.gz --dither bayer,fs,none --sheet --pick 3,colon --zoom 3
```

| Option | Default | |
|---|---|---|
| `--bits` | 4 | 1, 2, 4 or 8 |
| `--colors` | 2^bits | palette size, can be smaller than 2^bits (the loader allows a short palette) |
| `--dither` | `none` | `none`, `fs` (Floyd-Steinberg), `bayer` (8x8 ordered), or a comma list to compare |
| `--strength` | 1 | dither strength |
| `--method` | `smooth` | `smooth`: finest gradients, may give a small detail its surroundings' colour; `detail`: keeps small coloured details, slightly coarser gradients; `smooth,detail` to compare |
| `--black` | 6 | pixels with every channel at or below this are background: pure black, never dithered |
| `--out` | `out` | output folder |
| `--sheet` | off | also write `<set>_compare.png`: the source and each variant as the clock draws them |
| `--pick`, `--zoom` | all, 1 | only these images in the sheet (names without `.bmp`), magnified |

For each set it prints the `.tar.gz` size, the unpacked size and the flash it takes on the clock (4 KB
blocks). It also prints two quality measures against the source, both on the clock's RGB565 output:

- PSNR
- **colour off**: the share of pixels in the worst image whose colour changes by more than ΔE 20, which
  catches lost details

The two methods are explained, with numbers and a picture, in `docs/features/4-bit-faces.md`. When in
doubt, compare them on a sheet and pick per set:
`node repack.js set.tar.gz --method smooth,detail --sheet --pick 1,2,colon --zoom 2`.

**Every BMP it writes is read back with `firmwareDecode()`**, a port of the firmware's
`TFTs::LoadImageBytesIntoSprite()`. A file that the clock would draw differently from what was intended
stops the run with exit code 1.

Output names keep the clock's 25-character limit (`ImageUnpacker::isValidName()`). If needed, the
longest word of the set's name is shortened, so the parts that tell sets apart survive:
`digits_nixie_big_grid_blue` becomes `dig_nix_big_gri_blue_4bpp`. If two outputs would still get the same
name, the tool says so and exits with code 1.

24 bpp sources are compared with how they should look. Firmware v1.8.0 to v2.2.1 draws them with garbled
colours; see `docs/features/24-bit-colours.md`. A 4 bpp conversion doesn't use that code path, so it
also works on unfixed firmware.

`lib/` is reusable: `tar.js` (read/write `.tar.gz`), `bmp.js` (decode, encode palette BMPs, firmware
decoder), `quantize.js` (both palette methods + dithering), `png.js` (minimal PNG writer).
