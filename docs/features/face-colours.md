# Recolour a clock face

![The Color popup on the Clock Faces page, in the simulator, with a generated test face (16-bit ARGB4444:
a rainbow ring with soft edges and grey digits) at hue 90, strength 50](face-colours.png)

## What it does

Each clock face on the Clock Faces page gets a round **Color** button. It opens a popup with a preview of
the face's digits 1 to 6 and two sliders:

- **Hue** (0-359 degrees) turns every colour around the colour wheel: a red face at 120 turns green,
  a blue one red.
- **Strength** (0-100 %) mixes each pixel towards the colour at that hue, at the pixel's own
  brightness. This colours a white or grey face (a grey nixie becomes an amber or a blue one) and
  keeps its light and dark. At 100 % every pixel is that colour.

The preview changes as the sliders move, in the browser, from the face's `.tar.gz`. The clock does
nothing until **Save & Use**. That stores the two numbers for that face and selects the face, and
the digits change at once. **Reset** puts the sliders back to 0; Save & Use then shows the face as
it was uploaded. The face keeps its colour when you switch to another face and back, and when a
newer version with the same name is uploaded. Deleting the face removes its colour.

The face's thumbnail in the list shows the saved colour, and the button shows it as a dot (a colour
wheel when there is none).

Only clock faces are recoloured: weather icons and slide shows keep their own colours, even when
they are on the same displays.

## Design decisions

- **Recoloured as it's drawn, not stored recoloured.** The archive stays as uploaded, nothing is
  unpacked again, and Reset or a new hue costs nothing. The transform runs in
  `LoadImageBytesIntoSprite()` where every BMP type has become RGB565 parts: before the dimming, so
  the brightness still works the same, and alpha is untouched.
- **One piece of math in two places.** `src/FaceColor.h` (the clock) and `web/src/facecolor.js` (the
  preview) are the same integer steps in the same order: RGB565 -> 8 bit -> hue/saturation/value
  with 1536 hues -> turned -> mixed -> RGB565. A test compares the JS against the C++, compiled on a
  PC, over all 65,536 RGB565 colours and a sample of palette entries at ten settings: identical. The
  preview cuts the browser's pixels to RGB565 first, so it starts from the same values as the
  clock (true for 16 and 24 bit and palette BMPs; 24 bit needs [24-bit-colours](24-bit-colours.md)).
- **Palettes are recoloured once**, as they're read (16 or 256 entries), not per pixel. 16 and 24 bit
  images go per pixel, with the last pixel's answer reused for runs of the same colour. Black stays
  black, so 1-bit faces' transparency is kept.
- **Hue 0 with strength 0 is exactly the original**: nothing is recoloured and the fast path for
  RGB565 images stays.
- **Not in the settings.** The colours are in `/ips/face_colors.json`, `{"<face>":[hue,strength]}`,
  next to the faces: one entry per face, any number of faces, no settings checksum change, no
  `upgradeEEPROM()`. Written to a temporary file and renamed, so a power cut leaves the old or new
  file. The page reads it directly (`serveStatic` already serves `/ips`).
- **`POST /face_color`** (`name`, `hue`, `strength`) saves; the page then selects the face the usual
  way, over the web socket, so "Use" is the same as clicking the face. The clock task reads the
  colour again when the face changes or a colour was saved (`checkFaceColor()`), not per digit.
- **Thumbnails** recolour the composed preview. They're scaled, so a soft edge can differ from the
  clock by a little; the popup's preview is at the real size and recolours before blending onto
  black, as the clock does.

## Cost

Flash +7.7 KB (`ipstube_dim`): the Clock Faces page's popup and preview code, the decoder's recolouring
(the math is inlined for palettes and pixels), the route and the colour store. The JSON file goes
through a `String`, which reuses ArduinoJson code the firmware already has (reading and writing the
file directly cost 1.25 KB more).
RAM +40 B. No settings change.

Drawing time: nothing changes without a colour. With one, palette faces cost a few dozen palette
entries per digit; 16 and 24 bit faces cost the math for each new colour along a row (runs of the same
colour reuse the answer). Not measured on the clock yet, see step 7 below.

## Files

- `src/FaceColor.h`: new, the math
- `src/FaceColors.h`, `src/FaceColors.cpp`: new, `/ips/face_colors.json`
- `src/TFTs.h`, `src/TFTs.cpp`: `setFaceColor()`; the palette and per-pixel recolouring when
  `drawImage()` draws a clock face digit
- `src/main.cpp`: `POST /face_color`, `checkFaceColor()` in `updateDisplays()`, a deleted face loses
  its colour in `filesChanged()`
- `web/src/facecolor.js`, `web/src/facecolor.css`: new, the math again, the button and the popup
- `web/src/faces.html`: the popup
- `web/src/thumbnails.js`, `thumbnails.css`: thumbnails in the saved colour
- Simulator: `POST /face_color` in `server.js`; the tubes are recoloured the same way
  (`public/app.js` with the firmware's `facecolor.js`); 5 new tests (30 in all), including the
  comparison with the C++

## Test on the clock

1. Clock Faces page, Clock Faces: each face has a colour-wheel dot. Tap it on a colourful 8-bit face, e.g.
   one with a palette: the preview shows 1-6. Move Hue: the preview turns. Save & Use: the face is
   selected and the displays look like the preview.
2. The same on a 24-bit face (with [24-bit-colours](24-bit-colours.md)) and a grey face with Strength at 60-100 %:
   grey becomes the hue, light and dark kept.
3. Night dimming / brightness low: the colour stays, only darker.
4. Switch to another face and back: the colour comes back. Weather mode / slide show: their images
   are not recoloured.
5. Reset, Save & Use: the face is as uploaded; `/ips/face_colors.json` loses its entry (or is gone).
6. Delete a coloured face: its entry is gone. Upload it again: no colour.
7. Time a digit change with a colour on a 24-bit face against without: the clock should still keep
   up with the seconds (diagnostics: no stall).

## Porting notes

- Generic: any board, both dimming kinds. The `recolor` flag is only set while `drawImage()` draws a
  clock face digit, so menus, status and weather drawing are never recoloured.
- The dormant `TFTS_FX` GREYSCALE/TINT block is left alone; this could replace it upstream.
- `face_colors.json` can carry other per-face settings: [live-faces](live-faces.md) adds speed and readability.
