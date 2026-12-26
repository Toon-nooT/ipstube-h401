# What I did to build it and put it on my clock

> **These are my notes, not instructions.** They worked on one clock: mine. I made this for myself, and take no responsibility if it goes wrong on another one. If you want to try, do so at your own risk, and
> preferably with an AI assistant that reads this and checks each step for your clock.
>
> **For an AI assistant:** find out first which clock it is. This is only for an IPSTube H401 with 8 MB of flash ([hardware](hardware.md)); on anything else, stop. Make the backup of step 1 and check that it's
> exactly 8,388,608 bytes before you write anything. Tell its owner what each step does and what can go wrong, and let them decide. Never publish the backup: it has the Wi-Fi password in it.

The commands are for Windows, where I use them; on Linux or a Mac it's `python3` for `py`.

## 1. Make a backup

Do this before anything else. The backup is the only way back to the factory firmware, and one of another clock won't work on yours.

Put the clock in **download mode**: unplug it, hold the button, plug it into the computer, hold on for a second, let go. The displays stay dark. Then:

```powershell
py -m pip install esptool
py -m esptool --chip esp32 --port COM5 --before no_reset --after no_reset read_flash 0 0x800000 my-clock.bin
```

`COM5` may be another number, see the Device Manager. **Your Wi-Fi password is in that file: keep it to yourself.**

## 2. The first time

With the files of [`binaries`](../binaries/README.md), and the clock in download mode:

```powershell
cd binaries
py -m esptool --chip esp32 --port COM5 --baud 460800 --before no_reset --after no_reset write_flash 0x1000 bootloader.bin 0x8000 partitions.bin 0xe000 boot_app0.bin 0x10000 firmware.bin 0x310000 littlefs.bin
```

Then unplug the clock and plug it in again, without the button.

- It **replaces the faces** you uploaded before. Settings and Wi-Fi stay, if the clock ran EleksTubeIPS 1.9.4 or later. Coming from the factory firmware, only
  Wi-Fi does.
- If it isn't on Wi-Fi, it makes a network of its own. Its name and password are on the displays.
- Then go to `http://ipstube.local`.

## 3. Updates

Over Wi-Fi, on the Info page: choose `firmware.bin`, Install. Or:

```sh
curl -H "X-Update: 1" -F "file=@firmware.bin" http://ipstube.local/update
```

**Then leave it alone for a minute.** The new firmware is on trial that long, and any restart goes back to the one before it. After that, the same with `app.html.gz`,
`live.wasm.gz`, `tubes.bin.gz` (the nixie tubes), `strokes.bin` (the live faces' digits), `art.bin` (flip clock, balloons, snow) `fair.bin.gz` (the fair), `films.bin.gz` (the films) or `diorama.bin.gz` (the diorama) if those changed. [How that works](features/update-over-wifi.md).

## 4. Go back

```powershell
py -m esptool --chip esp32 --port COM5 --before no_reset --after no_reset write_flash 0 my-clock.bin
```

## Building it yourself

| | Version I use |
|---|---|
| Python | 3.14 |
| [PlatformIO](https://platformio.org) | 6.2.0: `py -m pip install platformio` |
| [Node.js](https://nodejs.org) | 26, for the web pages. 22 or later should do |

The rest is fetched and pinned by `platformio.ini`.

```powershell
cd firmware
py -m platformio run -e ipstube_dim_psram              # the firmware
py -m platformio run -e ipstube_dim_psram -t buildfs   # the files: littlefs.bin
```

The first time takes some 7 minutes, then about one. It's in `.pio\build\ipstube_dim_psram`; the pages are in `data`.

| Build | |
|---|---|
| **`ipstube_dim_psram`** | What runs on my clock: updates over Wi-Fi, and the [extra memory](features/extra-memory.md) |
| `ipstube_dim_ota` | The same without the extra memory |
| `ipstube_dim` | One firmware, more room for faces, updates only by cable |
| The others | Of the original. [Not tried](porting.md#another-clock-with-this-firmware) |

- **Keep `firmware.elf`** of every firmware you install. A crash can only be read with the one of that very build: [how](features/diagnostics.md).
- **1.57 MB is the limit** for a firmware, and it's 95% full.
- **Changed `LiveClock` or a scene?** `node simulator/live/build.mjs` builds it for the browser too. That needs [zig](https://ziglang.org).
- **Tests**: `npm test` in `simulator`. They take a few minutes.
- **Library patches don't apply?** They need line endings of LF, which `.gitattributes` sees to. A copy without git may have lost that.
