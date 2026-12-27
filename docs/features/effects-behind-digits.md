# Snow, rain or stars behind the digits

![Snow, rain and stars on six clock faces](effects-behind-digits.png)

Something that moves behind the digits of an ordinary clock face. **Clock page > FX behind the digits**: Nothing (the default), Snow, Rain or Stars. It works with any face that has a dark, even background. On a face without one, nothing shows.

- **Snow**: ice crystals of 13 shapes and sizes that turn slowly, and specks far away.
- **Rain**: at three distances. The near drops splash on the digits, and all of them make rings on the ground.
- **Stars**: a night sky, with a falling star now and then.

## How it works

The clock has no memory for six pictures of 64.8 KB, and reading a piece of one again for every flake takes too long. So `FaceEffect` finds out what's background when a picture is drawn, and only draws there:

- **Cells of 8 x 8 pixels** that are dark and of one colour, or nearly, from the edges of the display inward: that's background. So is what looks the same inside a digit, such as in the 0.
- **For each pixel a bit** says whether it's background, and each cell has a colour to put back. That's 6 KB for each display, 35 KB in all, and only while an effect is on.
- **That memory is read and written 32 bits at a time**, so it can be in the part of an ESP32's memory that's of no use for anything else (IRAM). In ordinary memory only 15 KB would be left at the lowest point; now it's 44 KB.

So flakes go behind the digits, which stay as sharp as they were.

**While a digit changes**, opening its picture takes 50 ms and reading it as long. The other core goes on drawing the effect, and what falls is drawn into the new picture before that's shown. Movement follows the clock's time, so a late frame doesn't slow it down.

## Speed

On an H401, with the seconds changing: 16 to 22 frames a second.

| | |
|---|---|
| Sent for a frame, all six displays | Stars 8 KB, snow 25 KB, rain 37 KB. A single full picture is 65 KB |
| A frame of rain, for all displays | 31 ms, of the 45 there are |
| Finding the background of a picture | 6 ms |
| Longest time between two frames, rain | 88 ms |
| Time for a ping | 14 ms, with [the quiet wire](live-faces.md#the-wire-and-wi-fi). Without it rain made that 52 ms |

## Files

- `firmware/src/FaceEffect.*`: all of the drawing. It doesn't know about the clock or its displays: it gets a picture, and calls a function with what has to be drawn. So it can be tested on a computer
- `firmware/src/Art.h` and `/art.bin` in the file system: the snow crystals, made by [`tools/snowflakes/make.py`](../../tools/snowflakes/make.py). Without that file all flakes are specks
- `firmware/src/TFTs.cpp`: where it's drawn and mixed in
- The setting `face_effect` (0-3), in a group of its own, `effects`

It isn't used on the weather, a slide show or a live face.

## Check it

1. Each effect on a face with a dark background: no trails, and the digits aren't touched.
2. While the seconds change, a status message shows, and the screen saver comes and goes.
3. Free memory on the Info page with an effect on, and whether the weather is still fetched.
4. Wi-Fi: as many pings answered as without it.
