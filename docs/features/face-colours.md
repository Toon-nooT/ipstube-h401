# Recolour a clock face

![The colour window on the Clock Faces page, with a test face at hue 90 and strength 50](face-colours.png)

Any clock face can have another colour, without uploading another file. The round button next to a face opens a window with a preview and sliders:

- **Hue** (0-359) turns every colour around the colour wheel. At 120 a red face becomes green.
- **Strength** (0-100%) mixes each pixel towards that colour, at its own brightness. That gives a white or grey face a colour, with its light and dark.

The preview follows the sliders, in the browser. **Save & Use** keeps the two numbers for that face and shows it at once. **Reset** puts them back to 0. A face keeps its colour when a newer version of it is uploaded, and loses it when it's deleted. [Live faces](live-faces.md)
have two more sliders. Weather icons and slides aren't recoloured.

## How it works

- **It's recoloured while it's drawn.** The file stays as it is, and nothing has to be unpacked again. It happens in `LoadImageBytesIntoSprite()`, where every kind of BMP has become RGB565, and before the dimming.
- **The same sums in two places.** `FaceColor.h` on the clock and `facecolor.js` in the browser take the same steps in the same order, in whole numbers: RGB565, to 8 bits, to hue, saturation and value with 1,536 hues, turned, mixed, and back.
  A test compares them over all 65,536 colours at ten settings.
- **A palette is recoloured once**, when it's read: 16 or 256 colours. Faces of 16 and 24 bits go pixel by pixel, and the last answer is used again for pixels of the same colour.
- **Black stays black**, and with both sliders at 0 nothing is changed at all.
- **The colours aren't in the settings** but in `/ips/face_colors.json`, next to the faces: `{"<face>":[hue,strength]}`. So there's no limit to how many there are. It's written to another file first and then renamed, so pulling the plug can't damage it.
- **`POST /face_color`** with `name`, `hue` and `strength` keeps them. With `try=1` the clock shows them without keeping them.

It takes 8 KB of the firmware.

## Files

- `firmware/src/FaceColor.h`: the sums, without any Arduino
- `firmware/src/FaceColors.*`: the file with the colours
- `firmware/src/TFTs.*`: `setFaceColor()`, and where it's applied
- `firmware/src/main.cpp`: `POST /face_color` and `checkFaceColor()`
- `firmware/web/src/facecolor.js`, `facecolor.css`, `faces.html`: the button and the window
- `simulator/test/face-color.test.mjs`: compares the browser's sums with the clock's

## Check it

1. A colourful face: move Hue, and the preview turns. Save & Use: the displays look like the preview.
2. A grey face with Strength at 60 to 100%: it gets the colour, with its light and dark.
3. At a low brightness the colour stays the same, only darker. The weather and slides aren't recoloured.
4. Delete the face and upload it again: its colour is gone.

## In another firmware

It works on any clock, whether that dims its backlights or its colours. `FaceColor.h` and `facecolor.js` can be used by themselves. For faces of 24 bits, take [that fix](24-bit-colours.md) as well.
