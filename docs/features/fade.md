# Fade through black when all displays change

![The Clock page's new Fade setting, in the simulator](fade.png)

## What it does

A setting on the Clock page, **Fade**: Off (default), Quick, Slow. `image_fade` holds the time each
way in tenths of a second: 0, 1 (0.1 s out, 0.1 s in) or 3 (0.3 s each way).

When a new picture goes on **all** displays, the backlight fades to black, the new images are drawn in
the dark, and the backlight fades back up. That happens on:

- another display mode: time, date, weather, slide show; by hand, by the button, or by `display_cycle`
- another clock face, weather icon pack or slide set: after the unpack (the progress meter fades out),
  or at once for a set in the second cache directory ([face-cache](face-cache.md)), or by `face_cycle`

It does **not** fade when a single digit changes (each second, each minute), nor in the slide show's
10-second change of one display: the backlight is shared by all six displays, so a dip there would
flash all of them for one image.

Only on builds that dim with the backlight (`DIM_WITH_TFT_BACKLIGHT_PIN`, i.e. `ipstube_dim`). Other
builds don't get the setting, and the page doesn't show it.

## Design decisions

- **Backlight dip, not pixels.** The readme's "cheapest experiment first": there's one frame of RAM, so
  no crossfade; on this build the backlight is a PWM channel, so a dip is a few `ledcWrite()`s, smooth,
  for the whole panel, with no extra RAM or flash reads. The per-pixel version (fading an image in by
  decoding it at rising brightness) is what a fade on single digits, the slide show or non-dim builds
  would need; it's left for later, once this shows whether a transition is worth having.
- **The ramp is squared** (`brightness * x²`, about 15 ms a step): the eye sees a change at low
  brightness much more than at high, so a linear ramp looks like a snap at the dark end.
- **Not through `setDimming()`** (the readme's trap): the ramp writes the PWM directly. While faded
  out, `setDimming()` only stores the new brightness and `enableAllDisplays()` (which `IPSClock::loop()`
  calls on every pass) leaves the backlight off, so nothing lights it before the new pictures are drawn.
- **Requested by any task, done by the clock task.** A mode change can come from the web socket task;
  it only sets a flag. `updateDisplays()` fades out right before it draws (after the unpack checks), and
  `clockTaskFn()` fades in once `updateDisplays()` has returned, whichever way it drew. While the menu,
  the matrix rain or the screen saver runs, the request waits for the next normal draw.
- **When off, nothing changes**: `requestFade()` does nothing with a fade time of 0.
- **Cost:** the clock task is busy for the fade time each way (up to 0.6 s for Slow), holding
  `memMutex`; buttons are read again right after. Flash +652 B (`ipstube_dim`), no RAM.

## Settings checksum and upgrade

A new group `fade` with one item, `image_fade`, last in `configSetRoot`, only on dim builds. Since
v2.2.1 `upgradeEEPROM()` handles it without an upgrade step. Here the added groups are
`button`, `face_rotation`, `fade`, in that order; see `face-rotation.md` on switching between builds.

## Files

- `src/TFTs.h`, `src/TFTs.cpp`: `setFadeTime()`, `requestFade()`, `fadeOut()`, `fadeIn()`,
  `rampBacklight()`; `setDimming()` and `enableAllDisplays()` respect a fade
- `src/main.cpp`: the `fade` group; `onDisplayChanged()` and the slide set change request a fade;
  `updateDisplays()` fades out before drawing; `clockTaskFn()` fades in after; `image_fade` in
  `clockCallback()`
- `src/IPSClock.cpp`, `src/Weather.cpp`: a new face or icon pack requests a fade
- `web/src/clock.html`: the Fade section, hidden unless the firmware sends `image_fade`
- Simulator: `public/app.js` dims the tubes the same way, keeping the old pictures on the way out;
  `server.js` sends `image_fade`. Checked by sampling the tubes' brightness over the browser's
  debugging protocol: 1.0 -> 0 over 0.3 s, new picture, 0 -> 1.0 over 0.3 s for Slow.

## Test on the clock

1. Fade = Off: everything as before.
2. Fade = Slow. Display Time -> Date on the web page: the displays fade out, the date fades in. The
   seconds keep ticking without any fade.
3. Brightness at 30 and at night dimming (Off State = Dim, outside the schedule): the fade goes to black
   and back to that brightness, not to full.
4. Choose a face that has to unpack: the meter shows as before, then fades out, the digits fade in.
   Choose the face before (cached): a fade only.
5. Display cycle on (e.g. 10 s), and Rotate Clock Faces: each change fades.
6. Start the screen saver during a fade, and use the button quickly several times: the displays never
   stay dark; at worst a fade is skipped.
7. Fade = Quick: hardly noticeable dip, no flicker.

## Porting notes

- Generic for every build with `DIM_WITH_TFT_BACKLIGHT_PIN`. For other builds the hooks compile to
  nothing (`requestFade()` with no fade time does nothing; `fadeOut()` only clears the flag).
- The two guards in `setDimming()` / `enableAllDisplays()` are the parts upstream would need to accept;
  they change nothing while no fade runs.
