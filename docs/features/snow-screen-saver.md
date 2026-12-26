# Snow, a second screen saver

![Snow after a minute, in the simulator](snow-screen-saver.png)

## What it does

A third choice for the screen saver on the Screen Saver page: Blank, Matrix, **Snow**
(`screen_saver` = 2).

Snow falls on all six displays, different on each. Flakes come in three sizes; bigger ones are
nearer, so brighter and faster, and they sway as they fall. Where they land they settle into drifts at
the bottom, which slide into smooth mounds and fill up (36 px) over about half an hour, then stay.
Each time the screen saver starts, the sky is clear again.

Like the rain, it:
- runs only as the screen saver, so never while the displays are off by the schedule
- keeps above a status message: the drifts settle on top of it, and it isn't drawn over
- follows the brightness

## Design decisions

- **Behind the existing `screen_saver` byte**, the readme's cheapest start: no new setting, no
  settings checksum change, no new page. Firmware without it shows the matrix for 2 (the `switch`'s
  `default`), so going back to the release is safe.
- **Procedural, not images**: no flash for frames, nothing to unpack, starts at once.
- **Drawn sparse, different on each display.** The rain draws one full frame and pushes it to all six
  displays at once (64.8 KB, ~13 ms). Different snow on each display as full frames would be six
  pushes, ~80 ms, for every frame. So only what moved is drawn again: each flake is erased (with the
  drift under it drawn again) and drawn at its new place, straight onto the display, one display at a
  time. That's a few small rectangles per flake, a few ms a frame at 20 frames a second.
- **The drift slides**: a landing flake goes down a step of 2 px or more, so the drifts are mounds,
  not a comb of spikes.
- **It starts again after a break** of more than a second (the screen saver ended, the menu opened):
  a clear sky and no drifts, as the displays were drawn on in between.
- **Not for Off State.** `dimming` = Matrix (rain while the schedule has the displays off) is a
  different setting, `IPSClock::Dimming`; adding Snow there would be a second, similar change.

## Cost

Flash +2.1 KB (`ipstube_dim`); about 3 KB of heap once it first runs (14 flakes and 135 drift heights
on each display). No new settings.

## Files

- `src/SnowAnimation.h`, `src/SnowAnimation.cpp`: new
- `src/ScreenSaver.h`: `SNOW = 2`
- `src/TFTs.h`, `src/TFTs.cpp`: `animateSnow()`, `hasStatusOn()`
- `src/main.cpp`: `runSnowAnimation()` and its `case` in `updateDisplays()`
- `web/src/matrix.html`: the Snow choice
- Simulator: `public/snow.js` (the same flakes, sway, drifts and colours), drawn by `public/app.js`;
  `clock-logic.js` shows snow for 2 only if the firmware has `SnowAnimation.cpp`, the matrix
  otherwise; 3 new tests (25 in all)

## Test on the clock

1. Screen Saver page: Snow. "Start screen saver" (or wait for the delay, or the button with
   Button Click = Screen Saver): snow on all six displays, different on each, smooth.
2. A press ends it and the digits come back at once.
3. Leave it for half an hour: the drifts grow into mounds and stop at about 1/7 of the height.
4. Brightness low, and at night with Off State = Dim: the snow is dimmer too.
5. While it runs, make a status appear (e.g. restart Wi-Fi from the Network page): the status
   shows, the snow keeps above it, no flicker.
6. Watch the clock task: buttons and the web page should stay as quick as with the matrix. The
   diagnostics' heartbeat must not report a stall.

## Porting notes

- Generic: any board. The displays from the left come from `HOURS_TENS`..`SECONDS_ONES`, so boards
  with reversed numbering work too.
- The pattern (an animation class with `loop()` / `animate()`, sparse drawing per display) is the one
  further procedural effects can follow; a "random effect" choice becomes worthwhile with a third.
