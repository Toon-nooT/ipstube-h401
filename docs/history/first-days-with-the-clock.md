# Notes on an IPSTube H401

> From before this firmware went its own way: folders, branches and plans in here may be gone. [What there is now](../README.md).

How one IPSTube clock was identified, backed up and moved from its factory firmware to
[EleksTubeIPS](https://github.com/judge2005/EleksTubeIPS), and how that firmware behaves on it. Written as it happened, so
versions and line numbers are of that moment. The clock's own addresses are left out.

**Make your own backup first.** A dump of the factory firmware only works on the clock it came from, and it contains
your Wi-Fi password: never publish or share it.

## The clock (identified 2026-11-09)

| Item | Value | How it was determined |
|---|---|---|
| Model | **IPSTube**, manufacturer model **H401 or H402** (the repo documents both as one model line) | the H-number cannot be read from the clock - it is on the box label / PCB; see "H401 or H402?" below |
| MCU | ESP32-D0WDR2-V3 (ESP32, rev v3.1, 240 MHz) | esptool `flash_id` -> "Chip is ESP32-D0WDR2-V3-V3" |
| Flash | **8 MB** (8 388 608 bytes) | esptool `flash_id` -> "Detected flash size: 8MB" |
| MAC | `xx:xx:xx:xx:xx:xx` | esptool `flash_id` |
| USB-UART | CH340 on **COM5** | Device Manager / PnP ("USB-SERIAL CH340") |
| Download mode | **manual** - unplug USB-C, hold button, plug in, hold ~1 s, release | esptool cannot auto-reset it (only RTS wired) |
| Firmware | **original factory firmware** `IPSTube_A3` **V1.0.3** (project `pio-ipstube`, IDF 4.4.5, built 2024-05-24) | factory version string in the image + ESP-IDF app description; no `EleksTubeHAX` marker anywhere in the dump |
| Layout | nvs 20 kB, otadata 8 kB, app0 2 MB, app1 2 MB, littlefs 4 MB | partition table at 0x8000 |
| Active slot | app0 (app1 is empty/erased) | otadata at 0xE000: ota_seq=1 -> slot (1-1) % 2 = 0 |

Note: the clock still runs the untouched factory firmware, the clone in `EleksTubeHAX/` carries EleksTubeHAX **v1.3.14** (flashing it replaces the factory firmware - the backup below is what brings it back).

### Download mode = hold the button while plugging in (special boot mode)

This clock has **no working auto-reset circuit** (only RTS is wired, DTR/GPIO0 is not), so
esptool can never put it into download mode by itself. Force it manually, every single time you
read or write the flash:

1. unplug the USB-C cable (it also powers the clock),
2. press and **hold** the clock button,
3. plug the cable back in while keeping the button pressed,
4. keep it held for about a second, then release it.

Result: the ESP32 stays in the ROM bootloader (download mode). **The displays stay dark and show
nothing - that is the expected, correct state**, not a fault. The normal clock firmware does not
start in this mode.

Leaving it again: any esptool command ending with `--after hard_reset` (both modes of
`scripts/backup-ipstube.ps1` do this) reboots the clock into its firmware, or simply unplug and
replug the cable *without* touching the button.

Symptoms if the button step was missed: esptool prints `Connecting......` and fails with
`Failed to connect to Espressif device: No serial data received`.

### 4 MB or 8 MB?

`esptool flash_id` asks the SPI flash chip for its JEDEC ID:

* `Device: 4017` + `Detected flash size: 8MB` -> 8 MB part (this clock)
* `Device: 4016` -> 4 MB part (older EleksTube/IPSTube variants)

Cross-checks: the dump is exactly 8 388 608 bytes and the last partition ends at 0x800000.
 
### Which firmware version?

Three independent sources inside the dump:

1. the factory version string in the app image: `IPSTube_A3` + `V1.0.3` (flash `0x04B5AE`)
2. the ESP-IDF app description (`0xABCD5432` magic at flash `0x010020`): project name
   `pio-ipstube`, build 2024-05-24 12:30:38, IDF 4.4.5
3. absence test: every EleksTubeHAX build contains the literal `EleksTubeHAX`
   (`main.cpp` prints `"EleksTubeHAX https://github.com/aly-fly/EleksTubeHAX"` on the serial
   port); the dump contains 0 occurrences -> it is *not* EleksTubeHAX.

(The `1.2.0` string found in the dump is WiFi-coexistence library code, not a firmware version.)

### H401 or H402? (this cannot be read out of the clock)

Nothing in the dump identifies the H-number, and neither does the firmware try: EleksTubeHAX
uses one PlatformIO environment (`IPSTube`) for both and hardcodes
`DEVICE_HW_VERSION "H401/H402"` (`include/GLOBAL_DEFINES.h:277`).

**H401 and H402 are manufacturer model designations, printed on the box.** The repo documents
them as one model line with photos of both boxes and PCBs in `docs/Hardware IPSTUBE/H401` and
`docs/Hardware IPSTUBE/H402`, and the summary in `docs/Hardware IPSTUBE/Clock Components.md`.
So: read the H-number from the box label - it is not a software property.

What actually varies between individual units (independent of the H-number) and *does* matter
for the firmware:

| Feature | How to check it on the hardware | Firmware switch |
|---|---|---|
| LED stripe, 28 x WS2812B under the bottom | clock bottom: recess in the metal cover and the 3-pin socket in use (**this unit: no stripe**) | `HARDWAREMOD_IPSTUBE_CLOCK_WITH_LED_STRIPE` |
| Q1 transistor -> real hardware dimming / display off | PCB next to the displays: transistor marked `A19TF`; units before mid-2024 lack it | `HARDWAREMOD_IPSTUBE_CLOCK_WITHOUT_DIMMING_TRANSISTOR` |
| PCB revision (Rev D / G / T seen so far) | silkscreen on the board | - |

Both switches are `#define`s in `platformio.ini` / `include/GLOBAL_DEFINES.h` and require a
rebuild - there is no runtime setting for them.

### Hardware variants on this unit (observed 2026-11-09)

| Feature | Observation | Consequence for the build |
|---|---|---|
| LED stripe, 28 x WS2812B under the bottom | **not present** - no stripe and no light-through recess visible on the bottom of the closed housing | do **not** set `HARDWAREMOD_IPSTUBE_CLOCK_WITH_LED_STRIPE`; the default 6 backlight LEDs apply. Harmless either way, nothing gets damaged |
| Q1 transistor -> hardware dimming / display off | **present - confirmed** (2026-11-09): the factory firmware switched the displays off during the night, and after flashing EleksTubeIPS the brightness slider visibly changes the display brightness | hardware dimming is correct, so the `ipstube_dim` build is the final choice. First inference below, now backed by the slider test |
| PCB revision (Rev D / G / T) | unknown - not opened | only relevant for documentation |

So: **no LED stripe, hardware dimming present**. Both answers came without opening the housing.

Why the slider test is conclusive: in the `_dim` build there is no software dimming at all -
`dimColor()` returns the colour unchanged (`TFTs.cpp:813-817`) and `SET_DIMMING()` only calls
`ledcWrite()` on the backlight pin (`TFTs.cpp:17-30`). A visible change therefore has to come
through that PWM pin, i.e. through the transistor. (With Q1 absent, only the RGB glow behind the
LCDs could change; the digits themselves would keep full brightness.)

History: the repo says units **older than ~06/2024** may lack Q1 (`GLOBAL_DEFINES.h`: "If you notice,
that the night time dimming or manual dimming does not work, you will have a clock without the Q1
transistor"). This clock's factory firmware was built 2024-05-24, right on that boundary - which is
why the night-shut-off behaviour was the deciding evidence, and why a fallback build exists at all.
Neither choice can damage the clock (the repo says so explicitly; the wrong one simply does not
dim).

### Corroboration from the repo's component list

`docs/Hardware IPSTUBE/Clock Components.md` lists for both models: ESP32-D0WD-V3, **XT25F64**
(64 Mbit = 8 MB SPI flash), DS1302 RTC, CH340N USB-UART, ME6118A33 LDO, ST7789 1.14"
ER-TFT1.14-2 displays, WS2812B backlight LEDs. What was measured matches that list:

* MCU `ESP32-D0WDR2-V3` -> ESP32-D0WD-V3 family
* flash JEDEC `Manufacturer: 0b` / `Device: 4017` -> XTX **XT25F64**, 8 MB
* `USB-SERIAL CH340` on COM5 -> CH340N

## Backup of the original flash (2026-11-09)

`backups/` (outside the git clone):

* `flashbackup_ESP32-D0WDR2-V3-V3_<mac>_20261109-094609_full8MB.bin` - full 8 MB dump of
  the **pristine factory firmware** (bootloader + partition table + app + LittleFS clock faces +
  NVS with the WiFi settings). MAC-bound, so a backup from another clock will not do.
* `..._full8MB.bin.sha256` - `<sha256>`
* `..._full8MB_info.txt` - full report (chip, partitions, firmware versions, restore command)

Verified: same 8 MB read back with `esptool verify_flash` -> "verify OK (digest matched)".

The dump contains the stored WiFi credentials - keep it private.

## Before flashing anything

* `write_flash --erase-all 0x0 <FW_*.bin>` (the command inside `firmware/_ESP32 write flash.cmd`,
  and what `flash-ipstube.ps1` uses) erases the **whole** flash: the 4 MB LittleFS clock-face
  partition and the stored WiFi settings are gone. The dump above is the only way back.
  Exception: `flash-elekstubeips.ps1` writes five regions and leaves the `nvs` partition alone -
  that is intentional, see its section below.
* The factory firmware is bound to this ESP32's MAC (`xx:xx:xx:xx:xx:xx`) - a backup taken from
  another owner's clock will not work.
* Every esptool action needs the manual download mode: unplug, hold the button, plug in, release
  (see "Download mode = hold the button while plugging in" above). There is no working DTR
  auto-reset on this clock.
* Build environment for this model: `pio run -e IPSTube` in `EleksTubeHAX` (8 MB layout
  `partition_8MB.csv`) or `pio run -e ipstube` in `EleksTubeIPS` (`partitions_8M.csv`). Neither
  build is needed - both firmwares are installed from prebuilt binaries.

## Trying EleksTubeHAX v1.3.14 (prepared 2026-11-09, not flashed yet)

Image: `EleksTubeHAX\firmware\FW_IPSTube_v1.3.14.bin` - 8 323 072 bytes, SHA256
`421636767A9984EF89BF06631253ED445E20C30D56CEEA82DF85A8AAF0840C38`.

Verified before use: contains the `EleksTubeHAX`, `1.3.14` and `IPSTube` markers and none of the
`EleksTube_Gen2` / `MarvelTubes` ones, and is a merged 0x0 image (bootloader `0xE9` at `0x1000`,
partition table `0x50AA` at `0x8000`). Its partition table is **not** the factory one - nvs 28 kB at
`0x9000`, a single 1.19 MB app slot at `0x10000`, littlefs 6.7 MB at `0x140000`, coredump at
`0x7F0000` - which is harmless because the image is written wholesale with `--erase-all`.
Building it yourself would need PlatformIO; the prebuilt image avoids that.

Already configured in this prebuilt image (`firmware/README.md` section 1.1): LED stripe
**disabled**, hardware dimming **enabled** (i.e. exactly this unit), night dimming 22:00-07:00,
IP based time zone/DST, 6 sets of clock faces in LittleFS, MQTT/Home Assistant **off**, debug
output off.

**Blocker on this unit:** the prebuilt image has **no access point / web config** - WiFi is paired
via **WPS only** (while the clock boots, press the WPS button on the router). Checked in the
source: there is no `softAP`, no web server, no serial console anywhere, `WifiBegin()` forces WPS
whenever `stored_config.config.wifi.WPS_connected != 0x55`, and the connected path is
`WiFi.begin()` with no arguments, i.e. credentials that only WPS (or a compiled-in
`WiFi.begin(ssid, passwd)`) can create. The only other option is a self-built image with
`WIFI_USE_WPS` commented out and the credentials in `_USER_DEFINES.h`.
This router has no WPS → see the EleksTubeIPS section below.

```powershell
# inspect only - resolves image, checks the backup checksum, prints the command
.\scripts\flash-ipstube.ps1 -Port COM5 -DryRun

# flash (clock in download mode: unplug, hold button, plug in, hold ~1 s, release)
.\scripts\flash-ipstube.ps1 -Port COM5

# undo - write the factory dump back
.\scripts\flash-ipstube.ps1 -Port COM5 -Restore
```

`flash-ipstube.ps1` refuses to write if `backups\` has no matching, checksum-verified factory
dump, shows the image and its SHA256, and asks for a literal `YES` before touching the clock.

## Chosen route: EleksTubeIPS v2.1.6 (captive-portal WiFi, no WPS, no rebuild)

<https://github.com/judge2005/EleksTubeIPS> - cloned to `EleksTubeIPS/`, installed **from the
prebuilt release binaries**, no build needed. Release `v2.1.6`, published 2026-11-07 (repo is
actively maintained; HEAD `e5f1e65` of 2026-11-07).

Why this one: it configures WiFi through its **own access point and captive portal**, so a router
without WPS is no problem - and the WiFi settings can be changed later without USB.

Confirmed in the source, not just in the docs:

* `src/main.cpp:8` `#include <AsyncWiFiManager.h>`, `src/main.cpp:121`
  `AsyncWiFiManager *wifiManager = new AsyncWiFiManager(server, dns)` with a real `DNSServer`
  (captive portal), `main.cpp:803` `wifiManager->isAP()` feeds the displays, `main.cpp:2289`
  `setAPCallback`, `main.cpp:1198` `setAPCredentials(...)`.
* `docs/user-guide.md:17` and the repo wiki describe the flow: the bottom row of displays
  alternates between the access point name (e.g. `EleksTubeB2C3`) and its **password**, you join
  it, the portal opens (or `http://192.168.4.1`), **Configure WiFi** -> choose network -> password
  -> save. If it fails, the displays say **Wrong password? / Network not found / Can't connect**
  and the AP stays up.
* After it connects: full web UI at `http://ipstube.local/` (default hostname `ipstube`,
  `main.cpp:161`), and the **Network page can re-open the access point** at any time.

IPSTube support is first class: PlatformIO envs `ipstube` and `ipstube_dim`, board
`esp32dev8MB`, layout `partitions_8M.csv`, `-D HARDWARE_IPSTube_CLOCK`, `-D DS1302`,
MOSI 32 / SCLK 33 / DC 25 / RST 26 / backlight 4, `-D NUM_LEDS=34`, flash mode `dout`.

### Files (downloaded, digests verified against the release `SHA256SUMS`)

In `firmware\elekstubeips-2.1.6\` (only `SHA256SUMS` is in this repository; get the rest from the
[release](https://github.com/judge2005/EleksTubeIPS/releases/tag/v2.1.6)):

| File | Bytes | Flash offset |
|---|---|---|
| `bootloader8MB.bin` | 17 536 | `0x1000` |
| `partitions8MB.bin` | 3 072 | `0x8000` |
| `boot_app0.bin` | 8 192 | `0xe000` |
| `firmware-ipstube-2.1.6.bin` | 1 305 040 | `0x10000` |
| `firmware-ipstube_dim-2.1.6.bin` | 1 311 024 | `0x10000` (alternative app) |
| `littlefs8MB-2.1.6.bin` | 6 750 208 | `0x180000` |

`firmware-ipstube` vs `firmware-ipstube_dim`: `_dim` dims with PWM on the backlight pin (through
the Q1 transistor); plain `ipstube` uses that pin only for on/off and dims in software
(`TFTs.cpp:7-30`). **Default here is `_dim`, and it is the confirmed choice** (brightness slider verified working on
2026-11-09). The first reason was behavioural: this clock's factory firmware switched its displays
off during the night, and that pin is the only display on/off mechanism on this hardware (both
builds use it for that), so the transistor had to be populated. EleksTubeHAX states the same from
the other side: without Q1 "the LCD power switch will not work". The slider then proved the PWM
path end to end, see "Hardware variants" above.

The software-dimming build remains available if this clock is ever swapped for one without Q1 - a
single region, ~20 s, nothing else touched:

```powershell
.\scripts\flash-elekstubeips.ps1 -Port COM5 -Variant ipstube -AppOnly
```

Their `partitions8MB.bin` is **not** a factory-compatible table, but it keeps `nvs` at `0x9000`
with 20 kB - exactly the factory offset and size - and the installer therefore uses **no
`--erase-all`**: only the five regions above are written, the NVS block is left alone. (That detail
turned out to matter a lot - see the result below.)

```powershell
# inspect only: backup gate + all six pinned checksums + the exact esptool line
.\scripts\flash-elekstubeips.ps1 -Port COM5 -DryRun

# install, hardware dimming build (the default; clock in download mode first)
.\scripts\flash-elekstubeips.ps1 -Port COM5

# fallback if the displays never dim: software-dimming build, app region only (~20 s)
.\scripts\flash-elekstubeips.ps1 -Port COM5 -Variant ipstube -AppOnly

# undo - back to the factory firmware
.\scripts\flash-ipstube.ps1 -Port COM5 -Restore
```

`-AppOnly` writes just the app at `0x10000`, which is what the release notes call an *upgrade*:
bootloader, partition table, clock faces, settings and WiFi details are all kept, so switching
between the two builds is a 20-second operation.

`flash-elekstubeips.ps1` pins the six release SHA256 values, so a corrupted download is refused
(verified with a deliberately corrupted copy - it stopped with a checksum mismatch).

### Result (2026-11-09): installed and running

`.\scripts\flash-elekstubeips.ps1 -Port COM5` finished in **66 s**; esptool reported
"Hash of data verified" for all five regions (app 1 311 024 B, littlefs 6 750 208 B written at
~1.37 Mbit/s).

The clock did **not** reboot by itself: `--after hard_reset` needs DTR *and* RTS and only RTS is
wired, so it stayed in the bootloader until the USB-C cable was unplugged and plugged back in
(without touching the button). That is the same limitation as with the backup reads - nothing is
wrong with the write.

Nice surprise: **no access point appeared, because the clock joined the WiFi with the credentials
that survived in NVS.** Leaving `nvs` untouched meant the factory firmware's stored WiFi settings
were still valid, and the new firmware reused them instead of opening its portal.

Verified afterwards in the factory dump's NVS region (`0x9000` + `0x5000`): it contains the
ESP-IDF WiFi driver's own storage - namespace `nvs.net80211` with the keys `sta.ssid`, `sta.pswd`
and `sta.apinfo` - which is exactly what `WiFi.begin()` without arguments reads. So the credentials
were never re-entered or transmitted anywhere; they simply stayed in flash because the install
skips that block. (NTP then synced and the clock shows the correct time.)

| Check | Result |
|---|---|
| Boot state | esptool can no longer sync at 115200 **or** 921600 -> the app is running, not the bootloader |
| MAC on the LAN | `xx:xx:xx:xx:xx:xx` - the ESP32's own MAC from `flash_id` |
| DHCP address | `192.168.x.x` |
| mDNS | `http://ipstube.local/` resolves and serves the UI (HTTP 200, ~597 kB) |
| Web pages | `/` app, `/app.html` configure clock, `/network.html` network (can re-open the AP), `/info.html` info |
| Dimming | **confirmed working** - the Brightness slider in the web UI visibly dims the displays, i.e. PWM on GPIO4 through Q1 works. `ipstube_dim` is correct; no fallback needed |
| NTP | synced - the clock shows the correct time |

If the access point is ever needed (e.g. the router password changes), open `/network.html` and
switch the AP on - no USB, no reflash.

## What the button does

The IPSTube has **one** button, on GPIO0 (also the ESP32's boot-mode pin - that is why "hold it
while plugging in" gets you into download mode). The firmware supports one button for this
hardware: only `BUTTON_POWER_PIN` is defined (`GLOBAL_DEFINES.h:43-54`) and `BUTTON_MENU_PINS` is
never defined for the `ipstube`/`ipstube_dim` environments, so all the left/mode/right menu code is
compiled out.

So the button does **not** cycle clock faces. A **short click (<0.5 s) cycles the display mode**
(`main.cpp:646-655`, the `#else` of `BUTTON_MENU_PINS`):

| Presses | Display mode | What the 6 displays show |
|---|---|---|
| 1st | `TIME` (0) | the time |
| 2nd | `DATE` (1) | the date, in the chosen `date_format` (EURO / USA / ISO) |
| 3rd | `WEATHER` (2) | 6 days of weather icons + high/low. **Needs an OpenWeatherMap API key** - without one the temperatures read `--` |
| 4th | `SLIDE_SHOW` (3) | random digits every 10 s, drawn from the `/ips/slides/` image set |
| 5th | back to `TIME` | |

The mode is `(value + 1) % 4` and then `put()`, i.e. it **is saved to NVS**, so the mode you leave
it in survives a power cut. The web UI shows the same setting: the **Time / Date / Weather / Slide
Show** radio buttons on the *Configure Clock* page (`/clock.html`, `name="time_or_date"`). Next to
them, `display_cycle` ("Cycle Time, Date, Weather", seconds each, 0 = off) can rotate the first
three automatically - weather is skipped there while no API key is set, but *not* when the button
selects it.

Other button behaviour (`onButtonEvent`, `main.cpp:567-658`):

* **Hold >= 0.5 s** - forces the displays on/off **until the next scheduled change**, via
  `ipsClock->overrideUntilNextChange()`. This is the "turn it off now" gesture, and it is
  temporary: at the next `display_on` / `display_off` boundary the schedule takes over again.
  (Threshold: `Button.cpp:74,88`, `now - clickTime > 500`.)
* **While the displays are off** (night window) - any press shows the clock for 10 s
  (`setOnOverride`, `IPSClock.cpp:71-74`).
* **While the screensaver is running** - the first press only dismisses it and does nothing else
  (`main.cpp:572-575`), so you never change the mode by accident when waking the clock.

Watch out for the **screensaver**: by default `screen_saver` = Matrix, `screen_saver_delay` = 20
minutes (`ScreenSaver.h:16-17`), so after 20 idle minutes all six displays start the matrix rain
animation instead of the time. The first button press brings the clock back. To change it, use the
**Screen Saver** page (`/matrix.html`): `Delay` in minutes (**0 = never**), `Off State` = Blank or
Matrix.

Clock faces are **not** on the button: they are the `clock_face` setting (`original`, `Classic`,
...) chosen on the web UI's **faces** page (`/faces.html`), or via MQTT - the faces menu in the
firmware needs the 3-button EleksTube/Si-Hai hardware.

That is the one thing about this clock that feels wrong: the only physical control does a job
nobody needs daily, and what *would* be nice to reach without a phone - the face - is web-only.
-> TODO 1 below.

Upstream agrees with the reading above (`docs/user-guide.md:199,217`): *"the IPSTube has just
power"*, and *"On the IPSTube, pressing power switches between the time, the date, the weather and
the slide show, and holding it works as above."* (The same docs' Files section also says sets can be
chosen with the buttons - that is the **mode** button on the 3- and 4-button clocks, see line 208.)

## Why switching a clock face takes a few seconds

Tapping a face on the Files page does not load an image, it **rewrites the image cache**, and the
circle on the six displays is the firmware's own progress meter: `ImageUnpacker::unpackProgressCallback()`
calls `TFTs::drawMeter(progress, first, filename)` (`TFTs.cpp:478-541`), which draws the ring, the
percentage in the middle and the name of the BMP being unpacked under it.

Measured on the shipped sets (`data/ips/faces/*.tar.gz` in the clone, 4 KB LittleFS blocks):

| Face | files | `.tar.gz` | unpacked | written to flash |
|---|---|---|---|---|
| ribbon_blue | 13 | 45 KB | 191 KB | 228 KB |
| divergence | 10 | 130 KB | 224 KB | 240 KB |
| neon | 10 | 87 KB | 288 KB | 312 KB |
| **original** (default) | 14 | 218 KB | 379 KB | 424 KB |
| flip_clock | 14 | 53 KB | 461 KB | 504 KB |

Note the compressed size does not predict the cost - `flip_clock` is the smallest download and the
biggest write.

Where the time goes, and why it cannot overlap with anything else:

* `IPSClock::checkIconPack()` (`IPSClock.cpp:89-101`) fires when `clock_face` differs from the one in
  use, and `ImageUnpacker::unpackImages()` first **deletes every file in the cache** it is about to
  replace (`ImageUnpacker.cpp:194-200`), then
* streams the `.tar.gz` through uzlib inflate and writes each BMP back into `/ips/cache/`
  (`tarGzExpander`, line 204): 14 files, ~424 KB of sectors erased and programmed for the default
  face. The unpacked copy is kept, so nothing is unpacked again on reboot or while that face stays
  selected - only on a change (or an upload that replaces the set).
* `setTarVerify(true)` is enabled (line 39) - the code's own comment: *"true = enables health checks
  but slows down the overall process"*.
* All of it runs inside `updateDisplays()` while holding `memMutex` (`main.cpp:716, 911-913`), and the
  unpacker's 36 KB of buffers are borrowed from the display buffer (`ImageUnpacker.cpp:46-51`), so
  nothing draws, the weather fetch waits, and other memMutex users block. That is why the displays
  freeze on the meter instead of finishing the digits gradually.

The browser is not what is slow: the Files page only sends a websocket message, and its loader
circle is for uploads and websocket reconnects (`app.html:482,561`). A spinner there means the page
is reconnecting, not the unpack.

None of this is a fault - it is documented upstream (`docs/user-guide.md:106`): *"Changing takes a
few seconds while the clock unpacks the images, and the displays show its progress."* The only
lever without changing firmware is picking a cheaper set: `ribbon_blue` writes about half of what
`original` does.

## Tools

* `EleksTubeIPS/` - clone of <https://github.com/judge2005/EleksTubeIPS> (**the chosen firmware**,
  v2.1.6 prebuilt binaries are used, no build needed)
* `EleksTubeHAX/` - clone of <https://github.com/aly-fly/EleksTubeHAX> (alternative firmware;
  also provides the bundled `esptool.exe` 4.7.0 that all scripts use)
* `firmware/elekstubeips-2.1.6/` - the six release files + `SHA256SUMS`, digests verified
* `scripts/backup-ipstube.ps1` - backup / verify helper around that esptool (read-only)
* `scripts/flash-ipstube.ps1` - write helper for merged 0x0 images (EleksTubeHAX, factory dump):
  `-Restore` writes the dump back. Refuses to run without a checksum-verified backup
* `scripts/flash-elekstubeips.ps1` - installer for EleksTubeIPS (five regions, no `--erase-all`,
  `-Variant ipstube_dim|ipstube` with `_dim` as the default, `-AppOnly` for an app-only swap),
  pins the release SHA256 values

Both write scripts support `-DryRun`, which prints the exact esptool command and touches nothing.

Note: the PlatformIO Core 6.2.0 install done while evaluating the (abandoned) build route is not
needed for any of the above - `python -m pip uninstall platformio` removes it again.

```powershell
# 1) full read-only backup (clock in download mode first)
.\scripts\backup-ipstube.ps1 -Port COM5

# 2) verify an existing dump byte for byte (clock in download mode again)
.\scripts\backup-ipstube.ps1 -Port COM5 -VerifyDump .\backups\<dump>.bin

# 3) restore the factory firmware only if really needed (writes all 8 MB, incl. clock faces)
.\scripts\flash-ipstube.ps1 -Port COM5 -Restore
```
