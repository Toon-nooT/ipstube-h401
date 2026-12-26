# What the one button does

![The Clock page's new Button section, in the simulator](button.png)

## What it does

Two settings on the Clock page, only on clocks with a single button (`BUTTON_POWER_PIN` without the
menu buttons, i.e. `ipstube` and `ipstube_dim`):

| `button_click` | a short click does |
|---|---|
| **0** | next display mode: time, date, weather, slide show. As before, and the default |
| 1 | next clock face, in name order, going round |
| 2 | brightness one step down: 255, 160, 80, 30, then 255 again |
| 3 | start the screen saver |

| `button_hold` | |
|---|---|
| **0** | nothing. Long press works as before: on/off as soon as the button has been down for 0.5 s. Default |
| 1-4 | the hold ladder: let go between 0.5 and 1.5 s for the on/off override; hold on to 1.5 s for action 0-3 above |

Unchanged, and still checked first:

- a press while the screen saver runs only wakes the clock
- a press while the displays are off only shows them for 10 s

So the new actions never fire on a wake-up press.

MQTT doesn't offer them: `MQTTBroker` handles a fixed list of settings (brightness, display mode, face,
...), and the button is a local control anyway.

## Design decisions

- **A hold ladder, not a double click.** The first plan compares the options. The ladder adds no delay to the
  click: a double click would hold back every single click by ~350 ms. It also can't pair a wake-up
  press with the next one. With the ladder on, the on/off override fires when the button is let go
  rather than at 0.5 s: a hold has to be able to grow into the longer action without first switching
  the displays. With the ladder off, nothing about the timing changes.
- **Next face means the clock face**, also in weather or slide show mode. `setFace()` would change the
  icon pack or the slides set there, but a button that does different things per mode is hard to use
  blind. In those modes the new face shows when the clock returns to the time.
- **Quick clicks cost one unpack.** A face click only changes the name. The set is unpacked when the
  displays are next drawn, which holds the clock task for a few seconds. Clicks during that time are
  queued (8 slots) and handled together afterwards, each going on from the name the last one set, so
  three quick clicks unpack one set, not three.
- **Brightness steps** are round numbers above the web slider's minimum of 10. A value set on the web
  page steps down to the next lower step.
- **`Button::clicked()` is removed.** It was unused and called `getEvent()` again, which would have eaten
  an event: the trap the readme warned about.

## Settings checksum and upgrade

The two settings form a new group `button`, stored after all the others, only on one-button builds.
Since v2.2.1, `upgradeEEPROM()` is generic: it matches the stored checksum against every prefix of
`configSetRoot` and writes defaults for the groups after it. So appending `buttonConfig` last is all
it takes; from 2.2.1, from 2.1.16 (which lacks `led_count` too) or older, the new settings start at
their defaults and the existing ones are kept. Other boards' settings, and their checksum, don't
change.

(On v2.1.16 this branch needed its own upgrade step, with a `2.1.16` set and `buttonConfig.put()` in
every older branch. The rebase onto v2.2.1 dropped it.)

**When rebasing onto a newer upstream** that adds its own settings group, keep ours last.

## Files

- `src/Button.h`, `src/Button.cpp`:
  - `setHoldTime()` and the `hold` event; without it, `getEvent()` behaves as before
  - `clicked()` removed
- `src/main.cpp`:
  - `ONE_BUTTON` and the `button` settings group, last in `configSetRoot`
  - `nextClockFace()` and `doButtonAction()`
  - in `onButtonEvent()`, the hold branch, and the click now calls `doButtonAction()`
  - in `readButtons()`, the hold time
  - in `clockCallback()`, the two fields for the page
- `web/src/clock.html`: the Button section, hidden unless the firmware sends `button_click`
- Simulator:
  - `simulator/public/clock-logic.js`: the same actions and the ladder
  - `simulator/public/app.js`: press timing
  - `sim/server.js`: `clockCallback`, `/sim/faces.json`
  - `sim/lib/firmware-model.js`: now follows `#define`, so it sees `ONE_BUTTON` and the pins in
    `GLOBAL_DEFINES.h`
  - 4 new tests, 21 in all

## Test on the clock

1. Flash (app only). Clock page: Button Click = Display, Button Hold = Nothing. The button behaves
   exactly as before: click = next mode, hold 0.5 s = displays off/on.
2. Button Click = Face. Click: the next face unpacks. Click three times quickly: one face further per
   click, but one unpack (the meter runs once, or twice if the first click had already started).
3. Button Click = Brightness: 255, 160, 80, 30, 255.
4. Button Hold = Face. Hold ~1 s and let go: displays toggle on release. Hold 2 s: next face at 1.5 s,
   displays stay on.
5. While the screen saver runs, and while the displays are off by schedule: the first press only wakes
   the clock, whatever the settings.
6. Restart (power cycle): the settings are still there. Earlier settings (face, Wi-Fi, schedule) are
   kept after the first flash of this build.

## Porting notes

- Generic: any one-button board gets it. Menu boards are untouched.
- The hold ladder in `Button` is opt-in per button, so it could serve the menu boards too, for example
  to open the faces menu with a hold on the power button.
- Upstream might prefer the actions as a list in one setting, or MQTT/Home Assistant entries for them
  (they'd go in `MQTTBroker`'s list). Neither is needed for the fork.
