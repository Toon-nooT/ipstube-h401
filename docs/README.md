# How it works, and why

For anyone who wants to understand this firmware, take a part of it, or build something like it for another clock.

**Point your AI assistant at this folder.** Each page is about one part and can be read by itself: what it does, how it works, why it's done that way, which files it's in, how to check it, and what it takes to use it in another firmware.
The numbers were measured on an H401, unless a page says otherwise. Ask for something like: *"Read docs/porting.md and docs/features/images-in-memory.md, and tell me what it takes to add this to my own firmware."*

**Start here**

| | |
|---|---|
| [How it works](how-it-works.md) | The whole of it: what runs when, how a digit gets on a display, where the memory goes |
| [Porting](porting.md) | For each part: what it needs, what's tied to this hardware, and how much work it is to take along |
| [Hardware](hardware.md) | The H401: chip, pins, displays, and how to tell whether yours is the same |
| [Building it, and putting it on a clock](building.md) | What I did on mine, not instructions |

**What each part does**

| Clock faces | |
|---|---|
| [Live faces](features/live-faces.md) | Eighty-three faces drawn by the clock itself. The largest part by far |
| [Snow, rain or stars](features/effects-behind-digits.md) | Behind the digits of an ordinary face |
| [Recolouring](features/face-colours.md) | A hue and a strength for each face |
| [Rotation](features/face-rotation.md) | Another face every so often, by name or random, and which ones take turns |
| [Unpacked in memory](features/images-in-memory.md) | Another face in a quarter of a second, and 1.5 MB more room |
| [Two caches](features/face-cache.md) | Going back to a face at once, on a clock without extra memory |
| [Unpacking](features/unpacking.md) | Why it takes 20 seconds in the original, and how to make that 4 |
| [4-bit faces](features/4-bit-faces.md) | Half the size, and hardly a difference |
| [24-bit faces](features/24-bit-colours.md) | A fix for wrong colours |
| [Fading](features/fade.md) | Through black, when all displays change |

| Web pages | |
|---|---|
| [The Clock Faces page](features/clock-faces-page.md) | How it's put together |
| [Previews](features/face-previews.md) | Made in the browser, from the clock's own files |
| [Browsing a collection](features/collection-browser.md) | Pick faces from a folder or .zip and upload them |
| [Hardware](features/hardware-info.md) | The chip, and what's in the flash |
| [The menu](features/menu.md) | Always within reach |
| [Commands for a script](features/api.md) | List, upload, show and delete faces |

| The clock itself | |
|---|---|
| [Updates over Wi-Fi](features/update-over-wifi.md) | Two firmwares side by side, and going back by itself |
| [Extra memory](features/extra-memory.md) | 2 MB that nobody used |
| [Room in the firmware](features/firmware-size.md) | How 175 KB came free, and what I decided to keep |
| [Back on Wi-Fi](features/wifi-recovery.md) | When the router doesn't answer |
| [Diagnostics](features/diagnostics.md) | What happened before it restarted |
| [The button](features/button.md) | What a click and a hold do |
| [The snow screen saver](features/snow-screen-saver.md) | |

**Making clock faces:** [what works and what doesn't](../.claude/skills/clock-faces/SKILL.md), written as a skill for AI assistants.

[Ideas for later](ideas.md) has what's noted, but not built.
