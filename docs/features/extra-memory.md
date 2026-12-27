# The H401's extra memory

The chip in an H401 is an ESP32-D0WDR2-V3. The "R2" means that it has **2 MB of PSRAM inside**, and EleksTubeIPS doesn't use it for this clock. Arduino leaves out all code for it unless the build says `BOARD_HAS_PSRAM`.
It's one line, and the best thing you can do for this clock. The build here is `ipstube_dim_psram`.

Measured with a live face on:

| | Without | With |
|---|---|---|
| Free, a face of pictures | 55 KB | 82 KB |
| Free, a live face | 32 KB | 61 KB |
| Least, while the web page loads | 3.6 KB | 40 KB |
| PSRAM free | - | 2,023 KB |

Live faces are just as fast, and the web server answers all requests.

## What goes where

- **Blocks over 512 bytes come from PSRAM** by themselves, see `setup()`. That's mostly the web server and what it sends.
- **What's used all the time stays in the fast memory**: the display buffer, a live face's particles, the effects behind the digits, the palette, and the row that's being read. Ask for it with `MALLOC_CAP_INTERNAL`.
- **Secure connections get their 50 KB from PSRAM**, instead of borrowing the display buffer. So the displays go on while the weather is fetched.
- **Most of it is for [unpacked faces](images-in-memory.md)**, which makes changing to another one a matter of 0.2 to 0.3 seconds, and for the drawings of [some live faces](live-faces.md).

## Good to know

- **Find out which chip you have**: esptool says it when it connects, and the Info page here does too.
- It takes GPIO 16, which these clocks don't use. Check that for yours.
- A clock without PSRAM should run this build as well: `psramFound()` says that there's none, and everything goes the way it does without. That hasn't been tried.
- An ESP32 of before revision 3 has a fault with PSRAM that the compiler has to work around. The H401's is revision 3.
