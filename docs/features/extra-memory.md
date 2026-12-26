# The H401's extra memory

A build of its own, `ipstube_dim_psram`. No settings.

The chip in this H401 is an ESP32-D0WDR2-V3, which has 2 MB of PSRAM inside. No build for these clocks used it: Arduino
leaves all code for it out unless the build says `BOARD_HAS_PSRAM`, and the clock had 3.6 KB of memory left at worst.

Measured on the clock (2026-12-23), with a live face on:

| | Without | With |
|---|---|---|
| Free, pictures | 55 KB | 82 KB |
| Free, a live face | 32 KB | 61 KB |
| Least, with live faces and the web page loading | 3.6 KB | 40 KB |
| PSRAM free | - | 2,023 KB |

Live faces are as fast as before, within what one measurement differs from the next. Three times the web page during a live face,
40 pings of 40 answered, 10 ms on average.

- **Blocks over 512 bytes come from PSRAM** by themselves, as upstream has it for the S2 clocks, see `setup()`. That's mostly
  the web server and what it sends.
- **What's used all the time stays in the fast memory**: the display buffer, a live face's particles, the background effects, the palette and
  the row that an image is read into.
- **The weather no longer borrows the display buffer.** Its secure connection takes some 50 KB, that come from PSRAM. So the displays go on
  meanwhile, and a live face doesn't start from dark after it.
- It takes GPIO 16, which these clocks don't use.
- **A clock with another chip** should work with this build as it does without: at the start no PSRAM is found, and `psramFound()` says so.
  Not tried. The Info page says which chip a clock has.

**What it's mostly used for since**: [unpacked faces](images-in-memory.md).
