# The IPSTube H401

What's in the clock this is made for, and how to find out what's in yours.

| | |
|---|---|
| Chip | ESP32-D0WDR2-V3, revision 3, two cores at 240 MHz. [2 MB of PSRAM inside](features/extra-memory.md) |
| Flash | 8 MB, at 40 MHz in `dout` mode |
| Displays | Six of 135 x 240 pixels, ST7789, on one SPI bus |
| Dimming | A transistor (Q1) switches the displays' backlights, so they're dimmed with PWM. Older clocks may not have it |
| LEDs | WS2812, behind the displays |
| Clock | DS1302, keeps the time without power |
| USB | CH340, for power and serial. Only its RTS is wired, so it can't put the chip into download mode |
| Button | One |

## Pins

| Pin | What |
|---|---|
| 32, 33 | SPI data and clock, for all displays |
| 25, 26 | Data/command and reset of the displays |
| 15, 2, 27, 14, 12, 13 | Select a display, from the left: tens of hours to seconds |
| 4 | Backlights. Low is on |
| 5 | LEDs |
| 22, 19, 21 | DS1302: clock, data, enable |
| 0 | The button, low when pressed. Also: held at power-on, the chip starts in download mode |
| 16 | The PSRAM inside the chip |

All of these are in `firmware/platformio.ini` (`[ipstube_base]`) and `firmware/src/GLOBAL_DEFINES.h`.

## Is yours the same?

| What | How to find out | Why it matters |
|---|---|---|
| Model | On the box: H401 or H402. It isn't in the chip or in the firmware | Both are taken to be the same for the firmware |
| Chip and flash | `esptool flash_id`, in download mode. It says `ESP32-D0WDR2-V3` and `Detected flash size: 8MB` | 4 MB is too little for two firmwares. The "R2" in the name is the PSRAM |
| Dimming | Does the slider for brightness dim the digits, or only the light behind the displays? A transistor marked `A19TF` next to the displays is what does it. Clocks from before the middle of 2024 may not have it | With it take a build with `_dim`. Without it take `ipstube`, which dims in the colours. The wrong one does no damage |
| A strip of 28 LEDs under the clock | A recess in the bottom that light can come through. Mine doesn't have it | `led_count` on the web page |

The factory firmware on mine was `IPSTube_A3` V1.0.3. It keeps its Wi-Fi password in the same place as EleksTubeIPS, so the clock is on your Wi-Fi at once after changing to that.

## Good to know

- **Download mode takes a hand.** Unplug it, hold the button, plug it in, hold for a second, let go. The displays stay dark: that's right.
  Software can't do it on this chip, which is why [updates go over Wi-Fi](features/update-over-wifi.md). `scripts/start-clock.py` gets a clock out of it
  without unplugging. esptool says `No serial data received` if the clock isn't in it.
- **The displays' wiring disturbs Wi-Fi.** It's right next to the antenna. A face that moves all the time, sent at 40 MHz, cost a third of the
  pings and sometimes the connection. At 26.7 MHz with weaker pins it doesn't: [the measurements](features/live-faces.md#the-wire-and-wi-fi).
- **80 MHz doesn't work** for the displays: five of the six stayed black.
- **Which display command arrives matters.** With pins that are too weak the displays went dark: "set the columns" is one bit away from "display off".
- **The model number isn't in the chip.** H401 or H402 is only on the box.

## What's in the flash

| From | Size | Name | What |
|---|---|---|---|
| 0x0 | 36 KB | | Starts the chip, and this table |
| 0x9000 | 20 KB | `nvs` | Settings and the Wi-Fi password |
| 0xe000 | 8 KB | `otadata` | Which firmware to start |
| 0x10000 | 1.5 MB | `app0` | A firmware |
| 0x190000 | 1.5 MB | `app1` | Another one, to go back to |
| 0x310000 | 4.9 MB | `spiffs` | The files, in LittleFS: faces, weather icons, slides, the main web page |
| 0x7f0000 | 64 KB | `coredump` | What the last crash left |

`nvs` is where the factory firmware and EleksTubeIPS have it too, so the clock stays on your Wi-Fi when you change between them.
