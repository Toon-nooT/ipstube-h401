# Back on Wi-Fi without pulling the plug

On 2026-12-23 the clock lost its connection (reason 200, no beacons heard) and was still off the network an hour later,
though it kept running. Pulling the plug brought it back.

## Cause

Live faces disturbed the reception, see [live-faces.md](live-faces.md#the-wire-and-wi-fi), and free memory had been
down to 3.5 KB. The Wi-Fi manager does try to connect again every 10 seconds, but nothing happens when that keeps
failing.

## Change

In `WiFiWatchdog.cpp`, for a clock that has been connected since it started:

- after a minute without a connection it stops and starts Wi-Fi, sets the power it sends with again, and does so every minute
- after 5 minutes it restarts the clock. Only once: after that restart it has to have been connected first

Not while someone is on the clock's own access point. With [diagnostics](diagnostics.md) the event log now also says when Wi-Fi
stays away, after 10 failed tries and then after every 100.

No settings change, so the settings checksum stays the same.

## It took 15 minutes at first

On 2026-12-24 at 13:51 it happened again: no beacons, then no router to be found, for all of 15 minutes. Starting Wi-Fi again, every 3 minutes then, didn't help. Restarting the clock did, within
seconds. So that comes after 5 minutes now: longer than most routers need to restart, as the clock shouldn't restart for that. The event log says what it tried.

## Live faces kept it from finding the router

At 23:09 and 23:18 that evening the same happened with `films`. What they have in common: while the clock looked for the router, the live face went on. The data to the displays disturbs the
reception, and looking for a router is when the clock hears it worst. So it kept missing it, whatever it tried. A restart helped because the clock starts with a face made of pictures, that sends nothing
between two seconds.

Now it's quiet when that matters:

- if the clock hears nothing from the router for a moment, the driver says so before the connection is lost (`WIFI_EVENT_STA_BEACON_TIMEOUT`). From then on a live face stands still, and only a display
  whose digit changes is drawn, once. The event log says "beacons missed".
- the same goes for the time it looks for the router: up to 5.5 minutes, in every 10
- the driver waits 15 seconds without a beacon before it gives up the connection, instead of 6

Tested with `films`, `megacity` and `delaunay` for five minutes each: over 1,300 requests, none without an answer, and the connection wasn't lost.

## To test on the clock

Turn the router's Wi-Fi off for 5 minutes and on again: the clock should be back within about a minute. Off for 10
minutes: `/diag/events.log` should show one restart.
