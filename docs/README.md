# How it works, and why

For anyone who wants to understand this firmware, take a part of it, or build something like it for another clock.

**Start here**

| | |
|---|---|
| [How it works](how-it-works.md) | The whole of it: what runs when, how a digit gets on a display, where the memory goes |
| [Porting](porting.md) | For each part: what it needs, what's tied to this hardware, and how much work it is to take along |
| [Hardware](hardware.md) | The H401: chip, pins, displays, and what surprised me |
| [What I did to build it and put it on my clock](building.md) | Notes, not instructions |

**What each part does, and why it's done that way**

Each of these says what it does, how, what was chosen and what wasn't, which files it's in, and how to check it.

| Clock faces | |
|---|---|
| [Live faces](features/live-faces.md) | Eighty-three faces drawn by the clock itself. The largest part by far |
| [Snow, rain or stars](features/effects-behind-digits.md) | Behind the digits of an ordinary face |
| [Recolouring](features/face-colours.md) | A hue and a strength for each face |
| [Rotation](features/face-rotation.md) | Another face every so often, by name or random, and which ones take turns |
| [Unpacked in memory](features/images-in-memory.md) | Another face in a quarter of a second, and 1.5 MB more room |
| [Two caches](features/face-cache.md) | The same for a clock without extra memory |
| [Unpacking](features/unpacking.md) | From 20 seconds to 4 |
| [Fading](features/fade.md), [24-bit faces](features/24-bit-colours.md), [4-bit faces](features/4-bit-faces.md) | |

| Web pages | |
|---|---|
| [The Clock Faces page](features/clock-faces-page.md) | |
| [Previews](features/face-previews.md) | Made in the browser, from the clock's own files |
| [Browsing a collection](features/collection-browser.md) | Pick faces from a folder or .zip and upload them |
| [Hardware](features/hardware-info.md), [the menu](features/menu.md) | |

| The clock itself | |
|---|---|
| [Updates over Wi-Fi](features/update-over-wifi.md) | Two firmwares side by side, and going back by itself |
| [Extra memory](features/extra-memory.md) | 2 MB that nobody used |
| [Room in the firmware](features/firmware-size.md) | What takes the space, and how 87 KB came free |
| [Back on Wi-Fi](features/wifi-recovery.md) | When the router doesn't answer |
| [Diagnostics](features/diagnostics.md) | What happened before it restarted |
| [The button](features/button.md), [the snow screen saver](features/snow-screen-saver.md) | |

**How it came about:** [history](history) has the first ideas, the plans and the notes from moving this clock off its factory firmware. They're as they
were written, so they speak of folders, branches and plans that are gone.

**Making clock faces:** [what works and what doesn't](../.claude/skills/clock-faces/SKILL.md), written as a skill for AI assistants.

[Ideas for later](ideas.md) has what's noted, but not built.
