# 24-bit faces in the right colours

![What v2.1.16 draws for a 24-bit face (top) and what it should draw (bottom)](24-bit-colours.png)

*Rendered by `tools/repack-bpp`'s port of the firmware loader (`firmwareDecode()` in `lib/bmp.js`), not
photographed. Confirm on the clock.*

## Cause

`TFTs::LoadImageBytesIntoSprite()` turns every pixel into RGB565 with

```cpp
uint16_t finalPixel = (r << 11) | (g << 5) | b;
```

which expects `r`, `g`, `b` already reduced to 5, 6 and 5 bits. The palette paths (1/2/4/8 bpp) do that
(`b = (c >> 3) & 0x1f; ...`), and the 16 bpp path shifts with its masks. The 24 bpp path (and 32 bpp, which
falls through into it) still loads full 8-bit values:

```cpp
case 24:
  b = *inputPtr++;
  g = *inputPtr++;
  r = *inputPtr++;
```

So red loses its top 3 bits, green spills into red, and blue spills into green: colour noise.

Regression from upstream `107439b` (2025-11-09, "Add support for ARGB4444 and ARGB1555 image formats").
Before it, the packing took 8-bit channels (`(r & 0xF8) | ((g & 0xFC) >> 5)` ...), so 24-bit images were
right. Upstream issue #59 (2025-10-03) shows a correct 24-bit render, from before the change. Every
release since contains it: v1.8.0 ... v2.1.6 (on this clock) ... v2.2.1.

## Fix

```cpp
case 24:
  b = *inputPtr++ >> 3;
  g = *inputPtr++ >> 2;
  r = *inputPtr++ >> 3;
```

Same truncation as the palette paths, so a 24-bit image and its 8-bit palette version look the same. The
software-dimming build (`ipstube`) scales the 5/6/5 values like it already does for palette images.
Firmware +8 bytes. No settings and no web UI change.

## Who is affected

Anyone using 24-bit BMP sets: in `clock-faces/ready-to-upload/` that is 21 of 63 sets (Aircoookie's
themes, upiir's conversions, RealisticNixie, ...). 8-bit and 1-bit sets (all sets that ship with the
firmware) are not affected.

## Not fixed here

32 bpp: `case 32` skips the *first* byte and then reads B, G, R. For the usual BGRA/BGRX layout that
reads G, R, A instead. This predates the regression and is left alone. No known set uses 32 bpp.

## Test on the clock

- [ ] Upload a 24-bit set (e.g. `RealisticNixie`), select it: colours as in the bottom row
- [ ] 8-bit sets look unchanged
- [ ] `ipstube` (software dimming) build: a 24-bit set dims evenly
