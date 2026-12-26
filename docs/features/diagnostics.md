# Diagnostics that survive a restart

## Why it was made

With the firmware I started from, my clock froze now and then: the displays went dark while the LED strip stayed on, and only a power cycle brought it back. It doesn't any more. This is what was known when the diagnostics were made:

- **It is not a crash.** The firmware is built with core dumps to flash (`CONFIG_ESP_COREDUMP_ENABLE_TO_FLASH`,
  ELF format, in Arduino-ESP32 2.0.14's prebuilt sdkconfig). A crash would have written one to the
  `coredump` partition. The partition saved on 2026-12-17 holds old image data (Photoshop/ICC strings), not
  a dump, so there was no crash since EleksTubeIPS was flashed.
- **Nothing notices a hang.** The task watchdog only watches core 0's idle task
  (`CONFIG_ESP_TASK_WDT_CHECK_IDLE_TASK_CPU0`). A task that blocks forever, rather than spinning, trips
  nothing.
- **The symptom fits the clock task.** One task (`clockTaskFn`) draws the displays, reads the button, runs
  the schedule and MQTT. The LED strip has its own task (`ledTaskFn`). A stuck clock task gives exactly
  dark displays, a dead button and LEDs that stay on.

So the diagnostics have to catch a stuck task, say where it was, and keep that through the power cycle
that follows.

## What it does

Everything is in `src/Diagnostics.{h,cpp}` and is built only with `-D DIAGNOSTICS`. It's set for the
`ipstube` and `ipstube_dim` environments. Without it, the `DIAG_` macros compile to nothing.

**Heartbeats and a stall monitor.** The clock, Wi-Fi and LED tasks call `DIAG_AT(task, "where")` at a
few points in their loops. That stores a heartbeat time and a short label (`"displays"`, `"unpacking"`,
`"waiting for wsMutex"` ...) in RTC memory (`RTC_NOINIT_ATTR`), which a restart or crash leaves alone.

Every 5 s an `esp_timer` checks the heartbeats against a limit per task:

| Task | Limit |
|---|---|
| clock | 90 s |
| Wi-Fi | 120 s |
| LED | 30 s |

Unpacking beats as it goes. When a task is over its limit, the monitor records which task, where and
for how long, then calls `abort()`. That is a crash on purpose: the core dump then holds every task's
stack, including where the stuck one waits, and the clock restarts by itself instead of staying dark.

**Event log.** Lines like

```
2026-12-21 08:57:03 up 4d02:11:40 Wi-Fi disconnected, reason 200
```

go through a queue (never blocks the caller; dropped if full) to a low-priority writer task. That task
appends them to `/diag/events.log` in LittleFS and rotates it to `events.old.log` at 24 KB. That's
about 2 x 300 lines, a week or more. Logged:

- each boot: the reset reason and the firmware version
- what the previous boot left in RTC memory (uptime, last seen time, where the clock and Wi-Fi tasks were)
- a stall, if that was the reason
- a new core dump's summary, logged once per dump
- Wi-Fi: the first disconnect and the reconnect, with the number of failed tries in between
- the first time sync, and each time sync failure
- weather fetch failures
- unpacks, with their time, and unpack failures
- displays on/off
- an **"alive" line every 30 minutes** with heap figures and where the clock task is. A power cut clears
  RTC memory, so after a freeze and a power cycle these lines show when the clock stopped. Expect the
  last "alive" before the gap to be at most 30 minutes before the freeze.

LittleFS commits a file on close, so a power cut during a write loses at most that line.

**Info page.** A Diagnostics section, shown only when the firmware sends its fields:

- the last restart, with what the boot before left behind
- the core dump summary: task, PC, exception cause, backtrace
- a download link for the raw dump
- the last 80 log lines, with links to both files

No settings are added, so the settings checksum and `upgradeEEPROM()` are not affected.

## Routes

| | |
|---|---|
| `GET /diag/events.log`, `/diag/events.old.log` | served by the existing `serveStatic("/", LittleFS)` |
| `GET /diag/coredump.bin` | the raw core dump from the partition, 404 if there is none |
| `POST /diag/test?what=stall` | stops the clock task in its next `DIAG_AT()`. Expect a restart within ~2 minutes |
| `POST /diag/test?what=crash` | crashes at once, to check that a dump is written and decodes |

The test route is POST so that no link, prefetch or crawler can trigger it. The web login, if set,
protects it like everything else.

## Decoding a core dump

Keep the `.elf` of every build that goes on the clock (`builds/<name>/firmware.elf`): a dump only
decodes with the exact image that ran.

```sh
pip install esp-coredump
curl -o coredump.bin http://ipstube.local/diag/coredump.bin
esp-coredump info_corefile --core coredump.bin --core-format raw builds/<build>/firmware.elf
```

This prints every task's backtrace with file and line. For a stall, look at the task the log names. Its
stack shows what it waits on. A mutex wait usually points at the task holding the mutex.

## Test on the clock

1. [Install the firmware](../building.md)
2. Info page: "Last Restart" says power on (or restart), Core Dump "none"; the log shows the boot line.
3. `curl -X POST "http://ipstube.local/diag/test?what=crash"`. The clock restarts. Info shows "crash", a
   core dump summary with task `async_tcp`. Download the dump and decode it as above.
4. `curl -X POST "http://ipstube.local/diag/test?what=stall"`. The displays stop updating. Within about
   95 s the clock restarts by itself. The log says "the clock task had been stuck at 'test stall' for
   9x s", and the dump decodes with the clock task in `Diagnostics::at()`.
5. Cut the power for a few seconds. The log shows a boot with "power on" and no "before that" line (RTC
   memory is gone). The last "alive" line before it is within 30 minutes of the cut.
6. Then leave it running. If it ever freezes again the clock should restart by itself within 90 s. Read the
   log and the dump before anything else.

## Cost

| | `ipstube_dim` without | with | |
|---|---|---|---|
| Flash (app) | 1,315,965 B | 1,329,557 B | +13.6 KB, 88.2% of the partition |
| Static RAM | 119,128 B | 120,496 B | +1.4 KB |
| Heap at run time | | | about 6 KB: the queue (10 x 200 B), the writer task's 4 KB stack |

The heap is the one to watch. The clock is short of memory when TLS fetches the weather, which the code
works around by lending the display buffer. The "alive" lines record the heap's low-water mark, so a
squeeze shows up in the log.

## Files

- `src/Diagnostics.h`, `src/Diagnostics.cpp`: new
- `src/main.cpp`:
  - `Diagnostics::begin()` after LittleFS is mounted, and `addRoutes()`
  - `DIAG_AT` in the clock and Wi-Fi task loops, `DIAG_BEAT` in the LED task
  - events for time sync, weather and displays on/off
- `src/ImageUnpacker.cpp`: heartbeat while unpacking, unpack time and failures
- `src/WSInfoHandler.cpp`: `Diagnostics::status()` adds two fields
- `src/LibraryStubs.cpp`: with `DIAGNOSTICS`, the core-dump stubs call the real functions
- `web/src/info.html`: the Diagnostics section (hidden unless the fields arrive)
- `web/src/theme.css`: the Info table style also for `#diag-info`
- `platformio.ini`: `-D DIAGNOSTICS` for `ipstube` and `ipstube_dim`

## Porting notes

- Generic: nothing is specific to this hardware. To offer it upstream, the flag could go in `[env]`
  for every board, or stay opt-in.
- The stall monitor changes behaviour: a stuck task now means a restart instead of a dark clock. That's
  why it sits behind the flag. Upstream might prefer the restart without the deliberate crash, or the
  other way round.
- Since v2.2.1 upstream wraps out the core-dump functions (`-Wl,--wrap=esp_core_dump_*`,
  `src/LibraryStubs.cpp`), to save 12 KB of flash and 5.7 KB of memory. With `DIAGNOSTICS` the stubs
  call the real functions (`__real_esp_core_dump_init()` / `__real_esp_core_dump_to_flash()`), so the
  linker flags stay as upstream has them and other builds keep the savings. `nm firmware.elf` must
  show `esp_core_dump_write`.
- The test route and the log contain no secrets: no passwords, keys or MQTT credentials are logged.
