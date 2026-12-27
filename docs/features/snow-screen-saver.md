# Snow, a second screen saver

![Snow after a minute, in the simulator](snow-screen-saver.png)

A third choice on the Screen Saver page, next to Blank and Matrix. Snow falls on all six displays, different on each. The flakes have three sizes: larger ones are nearer, so they're brighter and faster. They sway, and settle into drifts at the bottom that grow for about half
an hour, up to 36 pixels. Each time it starts the sky is clear again.

It stays above a status message, follows the brightness, and only runs as the screen saver, not while the displays are off.

## How it works

- **Only what moved is drawn.** A full picture for each display would take 80 ms for every frame. Here each flake is erased and drawn at its new place, straight onto the display: a few small rectangles, a few ms a frame, at 20 frames a second.
- **The drift slides.** A flake that lands goes down a step of 2 pixels or more, so there are mounds and not a comb of spikes.
- **No new setting.** It's value 2 of `screen_saver`. Firmware without it shows the matrix for that, so you can go back safely.
- **After a break of more than a second** it starts again, as something else was drawn in between.

It takes 2 KB of the firmware, and 3 KB of memory once it runs.

## Files

- `firmware/src/SnowAnimation.*`: the snow
- `firmware/src/ScreenSaver.h`, `TFTs.*` (`animateSnow()`, `hasStatusOn()`), `main.cpp` (`runSnowAnimation()`)
- `firmware/web/src/matrix.html`: the choice
- `simulator/public/snow.js`: the same snow in the simulator

## Check it

1. Choose Snow and start the screen saver: it's different on each display. A press of the button brings the digits back at once.
2. Leave it for half an hour: the mounds stop at about a seventh of the height.
3. Let a status message appear, such as by restarting Wi-Fi: the snow stays above it, without flicker.

## In another firmware

It works on any clock. `SnowAnimation` is also a good start for a screen saver of your own: a class with `loop()` and `animate()`, that draws a little on each display.
