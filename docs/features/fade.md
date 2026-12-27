# Fade through black when all displays change

![The setting Fade on the Clock page, in the simulator](fade.png)

When there's a new picture on **all** displays, the backlights fade to black, the pictures are drawn in the dark, and the light comes back. **Fade** on the Clock page: Off (the default), Quick (0.1 s each way) or Slow (0.3 s). `image_fade` has it in tenths of a second.

- **It fades** when the clock goes to the time, the date, the weather or slides, and to another face or set of icons.
- **It doesn't** when a single digit changes: all displays share one backlight, so the others would flash along.

This only works on a clock that dims its backlights (`DIM_WITH_TFT_BACKLIGHT_PIN`). On others the setting isn't there.

## How it works

- **Only the backlight fades.** There's memory for one picture, not for mixing two. The backlight is a PWM channel, so this takes a few `ledcWrite()`s, and no memory at all.
- **The ramp is squared** (`brightness * x²`, some 15 ms a step). The eye sees a change in the dark much better than in the light, so a straight ramp looks like a jump at the end.
- **Any task can ask for a fade, only the clock's task does it.** `requestFade()` sets a flag. `updateDisplays()` fades out just before it draws, and `clockTaskFn()` fades in after.
- **Meanwhile nothing may switch the light on.** While it's faded out, `setDimming()` only remembers the new brightness and `enableAllDisplays()` leaves the light off.
- The clock's task is busy for that time, up to 0.6 s. The button is read again right after.

It takes 0.7 KB of the firmware.

## Files

- `firmware/src/TFTs.*`: `setFadeTime()`, `requestFade()`, `fadeOut()`, `fadeIn()`, `rampBacklight()`
- `firmware/src/main.cpp`, `IPSClock.cpp`, `Weather.cpp`: where a fade is asked for
- `firmware/web/src/clock.html`: the setting

## Check it

1. Slow, and from Time to Date on the web page: out and in, while the seconds go on without a fade.
2. At a low brightness, and at night: it comes back at that brightness, not at full.
3. Start the screen saver during a fade, or press the button quickly several times: the displays never stay dark.

## In another firmware

It works on every clock with a dimmable backlight. The two checks in `setDimming()` and `enableAllDisplays()` are what matters most.
