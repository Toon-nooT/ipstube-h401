# 24-bit faces in the right colours

EleksTubeIPS v1.8.0 to v2.2.1 draws clock faces of 24-bit BMPs in the wrong colours. It takes three lines to fix. If you use another
firmware that's made from it, this is worth taking along.

![What the original draws for a 24-bit face (top) and what it should draw (bottom)](24-bit-colours.png)

*Drawn on a computer with `firmwareDecode()` in [`tools/repack-bpp/lib/bmp.js`](../../tools/repack-bpp/lib/bmp.js), which does what the firmware does.*

## The fault

`TFTs::LoadImageBytesIntoSprite()` turns every pixel into RGB565 with

```cpp
uint16_t finalPixel = (r << 11) | (g << 5) | b;
```

That expects `r`, `g` and `b` of 5, 6 and 5 bits. The code for palettes (1, 2, 4 and 8 bits per pixel) and for 16 bits sees to that. The code for 24 bits loads all 8 bits of each, so red loses its
highest bits, green spills into red and blue into green.

## The fix

```cpp
case 24:
  b = *inputPtr++ >> 3;
  g = *inputPtr++ >> 2;
  r = *inputPtr++ >> 3;
```

A 24-bit picture and its 8-bit version then look the same. It adds 8 bytes to the firmware, and no settings. It's in `firmware/src/TFTs.cpp`.

## Good to know

- Faces of 1, 4, 8 and 16 bits don't have the fault. All faces in [the collection](../../clock-faces/README.md) are 4 bits.
- Without changing the firmware: [convert the face to 4 bits](4-bit-faces.md). It gets a fifth of the size too.
- **32 bits per pixel is still wrong.** `case 32` skips the first byte and then reads blue, green, red, where most files have the unused byte last.

## Check it

Upload a 24-bit face and the same one in 8 bits: they should look alike. On a build that dims in the colours (`ipstube`), the 24-bit one should dim evenly.
