# Back on Wi-Fi without pulling the plug

A clock that loses its connection should come back by itself. EleksTubeIPS tries to connect again every 10 seconds, but if that keeps failing, nothing else happens. `WiFiWatchdog` goes further. It also keeps [live faces](live-faces.md) from disturbing the reception when that matters most.

## What it does

For a clock that has been connected since it started:

- **After a minute without a connection** it stops and starts Wi-Fi, and does so every minute.
- **After 5 minutes** it restarts the clock. That helps when starting Wi-Fi doesn't, and it's longer than most routers need to restart. It does so only once: after that it has to have been connected first.
- **If it's connected but nothing gets out** for 15 seconds, with 10 failed tries or more, it connects again.
- **Not while someone is on the clock's own access point.**

## Quiet while it listens

The wire to the displays is next to the antenna, and a live face uses it all the time. [What that does to Wi-Fi](live-faces.md#the-wire-and-wi-fi) matters most when the clock is looking for its router: it may keep missing it. So then a live face stands still, and
only a display whose digit changes is drawn:

- **When the router isn't heard for a moment.** The driver says so before the connection is lost, with `WIFI_EVENT_STA_BEACON_TIMEOUT`. The log says "beacons missed".
- **While the clock looks for the router**, for up to 5.5 of every 10 minutes, see `findingWiFi()`.
- The driver waits 15 seconds without hearing the router before it gives up the connection, instead of 6.

## Good to know

- With [diagnostics](diagnostics.md) the log says why a connection was lost. Reason 200 means that the router wasn't heard any more.
- If a clock loses its connection often, look at its place, the channel of the router and its power supply too. This only gets it back.

## Files

- `firmware/src/WiFiWatchdog.*`: all but the quiet
- `firmware/src/main.cpp`: `findingWiFi()`. `firmware/src/TFTs.*`: `setLiveQuiet()`

There are no settings.

## Check it

Turn the router's Wi-Fi off for 4 minutes and on again: the clock is back within about a minute. Off for 10 minutes: the log shows one restart.

## In another firmware

Take the two files and call `WiFiWatchdog::loop()` from the Wi-Fi task. `findingWiFi()` is only of use if something keeps the displays busy.
