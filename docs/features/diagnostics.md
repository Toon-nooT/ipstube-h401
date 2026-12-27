# Diagnostics that survive a restart

If a clock hangs, its displays go dark and nothing says why. This finds a task that's stuck, writes down where it was, restarts the clock, and keeps all of that so you can read it afterwards. It works on any ESP32 with this kind of firmware.

**Why a hang needs more than a crash report:** the ESP32 writes a core dump when it crashes, but a task that waits forever doesn't crash. The watchdog that Arduino switches on only looks at the idle task of core 0, so it doesn't notice either.

## What it does

Everything is in `firmware/src/Diagnostics.*`, and only built with `-D DIAGNOSTICS`. Without that, its `DIAG_` macros are nothing.

**Heartbeats.** The clock, Wi-Fi and LED tasks call `DIAG_AT(task, "where")` at a few points in their loops. That keeps the time and a short label, such as `"displays"` or `"unpacking"`, in RTC memory (`RTC_NOINIT_ATTR`), which a restart or a crash leaves alone.

**A check every 5 seconds.** A task may be silent for this long:

| Task | |
|---|---|
| Clock | 90 s |
| Wi-Fi | 120 s |
| LEDs | 30 s |

After that it writes down which task it was, where and for how long, and calls `abort()`. That's a crash on purpose: the core dump then has the stack of every task, including what the stuck one was waiting for. And the clock restarts, instead of staying dark.

**A log**, with lines such as

```
<date and time> up 4d02:11:40 Wi-Fi disconnected, reason 200
```

They go through a queue to a task of low priority, so whoever writes one never waits. It appends them to `/diag/events.log`, which becomes `events.old.log` at 24 KB. Together that's some 600 lines. It has:

- each start: why it restarted, the version, and what was left in RTC memory from before
- a task that was stuck, and a summary of a new core dump
- Wi-Fi: disconnected, connected again, and how many tries that took
- the time from the network, the weather and unpacking, if they fail
- displays on and off
- **"alive" every 30 minutes**, with the free memory. RTC memory doesn't survive pulling the plug, but these lines do: they show when the clock stopped, to within half an hour

**A section on the Info page** with the last restart, the core dump's summary and a link to it, and the last 80 lines of the log.

## Addresses

| | |
|---|---|
| `GET /diag/events.log`, `/diag/events.old.log` | The log |
| `GET /diag/coredump.bin` | The core dump, or 404 if there's none |
| `POST /diag/test?what=stall` | Stops the clock's task. It should restart within 2 minutes |
| `POST /diag/test?what=crash` | Crashes at once |

The tests are a POST, so that no link can start them by accident. If the web pages have a login, so do these. There are no passwords, keys or tokens in the log.

## Read a core dump

**Keep the `firmware.elf` of every build you install.** A dump can only be read with the one of that very build.

```sh
pip install esp-coredump
curl -o coredump.bin http://ipstube.local/diag/coredump.bin
esp-coredump info_corefile --core coredump.bin --core-format raw firmware.elf
```

That shows where every task was, with file and line. After a stall, look at the task that the log names. If it waits for a mutex, look for the task that has it.

## What it costs

14 KB of firmware, 1.4 KB of memory, and some 6 KB more while it runs: the queue (10 lines of 200 bytes) and a stack of 4 KB.

## Files

- `firmware/src/Diagnostics.*`
- `firmware/src/main.cpp`: `Diagnostics::begin()` once LittleFS is there, `addRoutes()`, and the heartbeats
- `firmware/src/ImageUnpacker.cpp`: a heartbeat while it unpacks
- `firmware/src/LibraryStubs.cpp`: see below
- `firmware/web/src/info.html`: the section, hidden unless the firmware sends it

## Check it

1. `curl -X POST "http://ipstube.local/diag/test?what=crash"`: the clock restarts, and the Info page has a core dump of the task `async_tcp`.
2. The same with `what=stall`: the displays stop, and within about 95 seconds the clock restarts. The log says where the clock's task was stuck.
3. Pull the plug for a few seconds: the log has a start with "power on", and the last "alive" is at most 30 minutes older.

## In another firmware

- It needs a partition of the type `coredump`. The original's table for 8 MB has one.
- **EleksTubeIPS v2.2.1 leaves out the code for core dumps**, to save room (`-Wl,--wrap=esp_core_dump_*` and `LibraryStubs.cpp`). With `DIAGNOSTICS` the stand-ins call the real functions. `nm firmware.elf` has to show `esp_core_dump_write`.
- A stuck task now means a restart. If you'd rather not have that, take only the log.
