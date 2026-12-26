# How it works

The firmware is C++ for the ESP32's Arduino framework, built with PlatformIO. The web pages are HTML and JavaScript that are
built into it. This is the whole of it from above; the [documents of each part](README.md) go into the details.

## Who does what

FreeRTOS runs these tasks. The ones marked * are only there while they're needed.

| Task | Core | Priority | Stack | What it does |
|---|---|---|---|---|
| Clock | 1 | 1 | 5,000 | Everything on the displays: digits, faces, unpacking, the button, screen savers. Also MQTT's messages |
| Live face * | 0 | 1 | 4,096 | Draws every other display of a live face, so both cores draw |
| Effect * | 0 | 1 | 3,584 | Moves the snow, rain or stars while the clock task reads an image |
| Unpacker * | 1 | 0 | 5,120 | Only without PSRAM: unpacks the next face of the rotation ahead of time. With it, removes what older firmware left unpacked in the flash |
| `async_tcp` | any | 10 | 8,192 | The web server and the web socket. One request at a time, so what's slow here holds up all pages |
| Wi-Fi manager | 0 | 2 | 3,000 | Connecting, the access point, the watchdog that gets it back |
| Weather | 1 | 0 | 6,144 | Fetches the forecast |
| LEDs | 1 | 2 | 1,500 | The lights behind the displays |
| Improv, commit, diagnostics | 0, 1, 0 | 3, 0, 1 | 4,096, 3,072, 4,096 | The web installer, saving settings, writing the log |

Two rules keep them apart:

- **Only the clock task draws**, or a helper it gave a display to. Whoever sends to the displays holds a lock (`TFTs::claim()`).
- **`memMutex`** is for whoever borrows the display buffer: unpacking into the file system needs 36 KB and a secure connection 50 KB, and nothing else had that much. With
  [the extra memory](features/extra-memory.md) neither happens any more.

## From a second to a picture

`clockTaskFn()` in `main.cpp` goes round and round: button, status messages, screen saver or not, and then `IPSClock::loop()`, that knows the
time and says which character goes on which display.

**An image face** is ten or more BMPs in a `.tar.gz`. Choosing one unpacks it [in the extra memory](features/images-in-memory.md), where the last few stay. When a digit changes, `TFTs` reads its BMP row by row, recolours it if
[a colour was chosen](features/face-colours.md), and sends it. An effect behind the digits is mixed in at that moment, where the image is dark.

**A live face** has no images. `LiveClock` is told which character each display shows, and is then asked for a frame 25 times a second:

1. `step()` moves everything on. If the last frame took too long it takes several steps, so the animation keeps its pace.
2. `render()` works out a display row by row, and calls back with the pixels that changed. Sending is what takes the time: a full display is 64.8 KB.

`LiveClock` knows nothing of Arduino, displays or files, and uses whole numbers only. So [the same source](features/live-faces.md) runs on the clock, in
the simulator and in the clock's own web page, there compiled to WebAssembly.

## The web pages

`app.html` is the frame with the menu. It's in the file system. The pages in it are in the firmware, so an update brings them along.

A web socket at `/ws` does the settings. The page sends the number of a page, and gets its settings as JSON. It sends `9:<page>:<name>:<value>` to change
one, and every browser that's open hears about it. Numbers and titles are in `WSMenuHandler.cpp`.

| Request | |
|---|---|
| `POST /upload_face`, `DELETE /delete_face/<file>` | Clock faces, weather icons and slides, whichever the page has open |
| `POST /face_color` | A face's colour and sliders. With `try=1` it's shown but not kept |
| `GET /face_sizes?set=faces` | How much room each takes |
| `GET /hardware` | Chip and partitions |
| `GET /update`, `POST /update` | Which firmware runs, and a new one. Needs the header `X-Update` |
| `GET /diag/events.log` | What happened |

There are no passwords on these unless you set a web login on the Network page. Keep the clock on a network you trust.

## Settings

A setting is a `ConfigItem` with a name and a default. They're in groups, and the groups in `configSetRoot` in `main.cpp`. They're stored one after the other with a
checksum of their names and order. **Add a new group at the end:** then what was stored stays valid and only the new ones get their default. Anywhere else, and
everything goes back to its default.

What belongs to a face, its colour and sliders, isn't there but in `/ips/face_colors.json`. Which faces are left out of the [rotation](features/face-rotation.md) is in `/ips/face_rotation.json`.

## Where the memory goes

There are two kinds, and they're easily mixed up.

**The flash** (8 MB) keeps what's there without power: firmware, faces, settings. [Its layout](hardware.md#whats-in-the-flash). What fills it up is clock faces.

**The working memory** is what the firmware does its work in, and there's little of it:

| | |
|---|---|
| Reserved when it's built | 121 KB, of which 65 KB is the buffer for one display |
| Left for everything else at the start | 229 KB |
| Free with an image face | 82 KB |
| Free with a live face | 61 KB |
| In the PSRAM, besides | 2 MB, slower. Unpacked faces take most of it |

What to know before changing anything:

- The display buffer is the largest block there is. A live face keeps its light and its maps in it, because nothing else uses it then.
- With PSRAM, any block over 512 bytes comes from there by itself. What's used for every pixel has to ask for `MALLOC_CAP_INTERNAL`.
- The clock task has a small stack. Large things are in a scratch area, see `Canvas::scratch()`, not in local variables.
- A web page sends many files at once, and each takes memory while it's sent. That's when it runs low.

## When something goes wrong

- **New firmware is on trial** for a minute, and has to get on Wi-Fi. Otherwise the clock [starts the one before it](features/update-over-wifi.md).
- **[Diagnostics](features/diagnostics.md)** has a heartbeat of each task. If one stops, the log says where it was. A crash leaves a dump that says the same to a computer.
- **[Wi-Fi](features/wifi-recovery.md)** is restarted if it's gone for three minutes, and the clock after fifteen.
- **After a restart it always starts with an image face**, not with a live one. Then a live face that does something wrong can't keep it down.
