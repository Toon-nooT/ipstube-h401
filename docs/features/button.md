# What the one button does

An IPSTube has one button. In EleksTubeIPS a click goes to the next display mode. Here you choose what it does.

<img src="button.png" width="360" alt="The Button section on the Clock page">

Two settings on the Clock page, only on clocks with a single button:

| `button_click` | A short click |
|---|---|
| **0** (default) | Next display mode: time, date, weather, slide show |
| 1 | Next clock face, by name |
| 2 | Brightness a step down: 255, 160, 80, 30, and 255 again |
| 3 | Starts the screen saver |

| `button_hold` | Holding it |
|---|---|
| **0** (default) | Displays on or off, as soon as it's been down for 0.5 s |
| 1-4 | Let go between 0.5 and 1.5 s: displays on or off. Hold on until 1.5 s: action 0-3 above |

A press while the screen saver runs only ends it, and one while the displays are off shows them for 10 seconds. So nothing else happens by accident.

## Why it's done this way

- **Holding longer, not a double click.** To tell a double click from a single one, every click would have to wait some 350 ms. This adds no delay. With `button_hold` on, the displays go on or off when the button is let go, as it
  may still become the longer hold.
- **The next face is always a clock face**, also while the weather or a slide show is on. A button that does different things in each mode is hard to use without looking.
- **Quick clicks cost one unpack.** A click only changes the name; the face is unpacked when the displays are next drawn. Clicks in between wait in a queue of 8, and each goes on from the name the last one set.
- **The settings are a group of their own**, `button`, after those of the original. Since v2.2.1 EleksTubeIPS keeps what was stored when a group is added at the end: [more](../how-it-works.md#settings).

## Files

- `firmware/src/Button.h`, `Button.cpp`: `setHoldTime()` and the event `hold`. Without a hold time everything is as in the original
- `firmware/src/main.cpp`: `ONE_BUTTON`, the group `button`, `nextClockFace()`, `doButtonAction()`, `onButtonEvent()`, `readButtons()`
- `firmware/web/src/clock.html`: the section, hidden unless the firmware sends `button_click`
- `simulator/public/clock-logic.js`: the same actions in the simulator

## Check it

1. With both settings at 0 the button does what it did in the original.
2. `button_click` 1, and three quick clicks: three faces further, but only one is unpacked.
3. `button_hold` 2 (next face). Hold for a second: displays off. Hold for two: another face, and the displays stay on.
4. During the screen saver, and while the displays are off: the first press only wakes the clock.

## In another firmware

It isn't tied to the H401: any clock with one button can use it. The longer hold is chosen for each button, so clocks with more buttons could use it too, such as to open a menu.
