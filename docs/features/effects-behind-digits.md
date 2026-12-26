# Snow, rain or stars behind the digits

![Snow, rain and stars on six clock faces](effects-behind-digits.png)

**Clock page > FX behind the digits (not live)**: Nothing (the default), Snow, Rain or Stars. It works with any ordinary clock face that
has a dark, even background. On a face without one, nothing shows.

- **Snow**: ice crystals of 13 shapes and sizes that turn slowly, and specks far away. The crystals are made by
  [make.py](../../tools/snowflakes/make.py), 14 KB.
- **Rain**: three distances. The near drops splash on the digits, and all of them make rings on the ground.
- **Stars**: a night sky, with a falling star now and then.

## How it works

The clock has no memory for six pictures (64.8 KB each), and reading a piece of one again for every flake takes too long.
So `FaceEffect` finds out what's background when a picture is drawn, and only draws there:

- Cells of 8 x 8 pixels that are one colour, or nearly, and dark, from the edges of the display inward: that's background.
  So is what looks the same inside the digits, such as in the 0.
- For each pixel a bit says whether it's background, and each cell has a colour to put back. That's 6 KB for each display,
  35 KB in all, and only while an effect is on. It's read and written 32 bits at a time, so it can be in memory that an
  ESP32 has no other use for: with it in ordinary memory only 15 KB of that was left at the lowest point, now 44 KB.

Flakes therefore go behind the digits, which stay as sharp as they were. 16 to 22 frames a second, of 8 KB (stars), 25 KB
(snow) or 37 KB (rain) for all six displays; one picture is 65 KB. Rain made Wi-Fi slower (52 ms for a ping), and doesn't with
[the quiet wire](live-faces.md#the-wire-and-wi-fi) of the live faces (14 ms).

When a digit changes, opening its picture takes 50 ms and reading it as long. The other core draws the effect meanwhile, and
what falls is drawn into the new picture before that is shown. Movement follows the clock's time, so a late frame doesn't slow it
down. Measured on an H401, with the seconds changing:

| | First version | Now |
|---|---|---|
| A frame of rain, for all displays | 55 ms (there are 45) | 31 ms |
| Finding the background of a picture | 36 ms | 6 ms |
| Longest between two frames, rain | 184 ms and more | 88 ms |

It isn't used on the weather, the slide show, or a live face. `FaceEffect` doesn't know about the clock or the displays, so
it can be tested on a PC: it gets a picture, and calls a function with what has to be drawn.

## Settings

`face_effect` (0-3), in a group of its own, `effects`, at the end of `configSetRoot`. As with other settings added after v2.2.1
the clock keeps what was stored, and the new one starts at 0.

## To test on the clock

1. Each effect on a face with a dark background, such as `night_cats`: no trails, and the digits aren't touched.
2. While the seconds change, a status message shows, and the screen saver comes and goes.
3. Free memory (Info page) with an effect on, and the weather still being fetched.
4. Wi-Fi: as many pings answered as without it.
