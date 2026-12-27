# IPSTube, customised

<img src="docs/pictures/ipstube.jpg" width="860" alt="Close-up of the clock: small screens under glass domes, on which a duck and her ducklings swim in the shape of the digits">

An IPSTube is a clock with six small colour screens under glass, made to look like old nixie tubes. You can buy it like that, and it shows the time with ten pictures: one for each digit.

I wanted to change the look of mine. That was not as easy as I thought. So I installed other firmware, [EleksTubeIPS](https://github.com/judge2005/EleksTubeIPS) by Paul Andrews. It's excellent. But I still missed a preview of the faces, I had no idea how many would fit,
and changing to another one took about 20 seconds. And now and then, my clock froze.

I had to find out why, so I rolled up my sleeves. It got a bit out of hand. There's a mole living in it now.

This is what it can do now, on video:

<a href="https://youtu.be/5Nts43MLuLI"><img src="docs/pictures/video.jpg" width="860" alt="Watch the video on YouTube: the clock with a city at night over its displays, and a play button"></a>

## What changed?

| | Before | Now |
|---|---|---|
| **Choosing&nbsp;a&nbsp;face** | A&nbsp;list&nbsp;of&nbsp;names | [A preview of every face](#see-a-face-before-you-choose-it), before anything changes on the clock |
| **Changing&nbsp;to&nbsp;it** | About&nbsp;20&nbsp;seconds | [A quarter of a second](docs/features/images-in-memory.md) |
| **Room&nbsp;on&nbsp;the&nbsp;clock** | About&nbsp;20&nbsp;faces | [Hundreds](#how-so-many-faces-fit-on-one-clock), if you pick small ones: the 83 animated ones, and some 55 others of average size or over 130 small ones |
| **What&nbsp;a&nbsp;face&nbsp;can&nbsp;do** | Ten&nbsp;still&nbsp;pictures | [Move](#faces-that-move): the clock draws it itself, up to 25 times a second |
| **The&nbsp;look&nbsp;of&nbsp;it** | As&nbsp;it&nbsp;was&nbsp;made | [Any colour](docs/features/face-colours.md), and [snow, rain or stars](docs/features/effects-behind-digits.md) behind the digits |
| **New&nbsp;firmware** | With&nbsp;a&nbsp;USB&nbsp;cable | [Over Wi-Fi](docs/features/update-over-wifi.md). If it doesn't start, the old one comes back |
| **Freezing** | Now&nbsp;and&nbsp;then | Not any more, and it [keeps a log](docs/features/diagnostics.md), so I can see what it's up to |

It's all here: the code, the faces and the pitfalls. It's made for one clock, mine, but take what's useful for yours. [Can I put it on my clock?](#can-i-put-it-on-my-clock)

## Faces that move

What I missed most was the soft glow of real nixie tubes. They're a little brighter one moment and a little dimmer the next, and they light up the glass around them. A picture can't do that. So I checked if the clock could also animate. It could, and then I got carried away.

<table>
<tr>
<td width="50%" valign="top"><img src="clock-faces/live/nixie_live.gif" width="100%" alt="Nixie tubes whose digits glow in their glass, and light up the metal around them"><br><b><a href="docs/features/live-faces.md">Nixie tubes</a></b>. The wire breathes, its light falls on the glass and the metal, and a digit fades out before the next one comes on. Before, this was a fixed picture</td>
<td width="50%" valign="top"><img src="clock-faces/live/megacity_live.gif" width="100%" alt="A city at night over six displays, each digit made of light in another way"><br><b>A city, some decades from now</b>. One view over all six displays, with each digit somewhere else in it: neon, a hologram, drones that fly to the next digit, lit windows, a searchlight, a screen. With rain and traffic</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="clock-faces/live/mole_live.gif" width="100%" alt="A mole that digs the digits in a lawn"><br><b>The mole</b>. It digs the digits in a lawn, and looks out of its tunnel now and then. The grass grows back</td>
<td width="50%" valign="top"><img src="clock-faces/live/ducklings_live.gif" width="100%" alt="A duck and her ducklings that swim in the shape of the digits"><br><b>Ducklings</b>. They swim in line behind their mother. One dives, one swims off, and one is always late</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="clock-faces/live/cat_live.gif" width="100%" alt="A black cat on a shelf that pushes the old digit off"><br><b>A cat</b>. It can't leave things on a shelf: when the time changes, it pushes the old digit off</td>
<td width="50%" valign="top"><img src="clock-faces/live/diorama_live.gif" width="100%" alt="A town in miniature where people change the numbers"><br><b>A town in miniature</b>, where people change the numbers: a waiter with chalk, a man who pastes posters, a crane. Lights go on in the flats, and in the evening it gets dark</td>
</tr>
</table>

There are [83 of these](docs/features/live-faces.md): also a graveyard, a black hole and northern lights. Each has a slider for its speed, and one of its own.

## All of them on one picture

Besides those I made 500 faces of pictures. Click for the whole overview, it's a large one:

<a href="clock-faces/overview.jpg?raw=true"><img src="clock-faces/overview-small.jpg" width="860" alt="Part of the overview: rows of live faces, with the text: click to see all 583 faces"></a>

[The list by category](clock-faces/README.md), with what each live face does.

## See a face before you choose it

<img src="docs/pictures/previews.gif" width="300" align="right" alt="Scrolling through the Clock Faces page: each face has a preview, and those of the live ones move">

You used to get a list of names: click on one, wait, and only then see on the clock what it was. **Now you just scroll through them.** Every face on the page has a picture with the time on it, and [the live ones move there as well](docs/features/live-faces.md), as your browser draws them with the clock's own code. So
you see what you get before anything changes on the clock.

- **[Previews](docs/features/face-previews.md)** of every face, and of the weather icons and slides too. They're made in your browser from the clock's own files, so they always match and take no room.
- **[All 500 in the same way](#get-more-of-them-on-your-clock)**: from one file on your computer or phone, to search, filter and send to the clock.
- **[A quarter of a second](docs/features/images-in-memory.md)** later the clock shows the one you clicked. It took up to 20 at first.

<br clear="right">

### Get more of them on your clock

The clock has 20 faces from pictures to begin with, and room for some 55. They're files of their own: a new firmware doesn't touch them. All the others are in one file, that you choose from on the clock's own page. It takes you through it:

1. **[Download all 500 faces](https://github.com/Toon-nooT/ipstube-h401/releases/latest/download/ipstube-h401-faces-4bit-xz.zip)**: one .zip of 28 MB. Don't unpack it.
2. On the clock's page, under **Clock Faces**, press **Get more faces** and open that file. On a computer you can also drop it there.
3. You see all of them, with the time on them. Search, filter by category or tag, select what you like and press **Upload**.

<img src="docs/features/collection-browser.png" width="860" alt="The window More clock faces: a grid with previews, with a search field, categories and tags above it, and an Upload button">

Nothing goes to the clock before you press Upload: the file stays on your computer or phone. Your browser remembers it, so the next time all faces are there at once. The [live ones](docs/features/live-faces.md) are part of the
firmware, so they're always there.

The .zip from step 1 is only for my firmware. For a clock with EleksTubeIPS there's [another one](https://github.com/Toon-nooT/ipstube-h401/releases/latest/download/ipstube-h401-faces-elekstubeips.zip), of 33 MB: unpack it, and upload the faces you like on its Files page.

### Make it your own

Behind the colour wheel next to each face are its sliders. The preview shows all six displays and follows them at once, and so does the clock if it has that face on. Nothing is kept until you save it.

<img src="docs/pictures/colour-sliders.png" width="860" alt="Two windows with sliders for hue, strength, speed and one more. On the left the nixie tubes, in blue. On the right the city, in purple and green, with a slider for traffic">

- **[Hue and strength](docs/features/face-colours.md)** give any face another colour, the picture faces too: here the nixie tubes are blue.
- **Speed**, for the live ones, from a quarter to twice as fast.
- **[One slider of its own](docs/features/live-faces.md)** for each live face: more traffic in the city, more fish, wind, bees or balloons, or digits that are easier to read.

## What this is, and what it isn't

This is the software of **one clock: mine**. It started from [EleksTubeIPS](https://github.com/judge2005/EleksTubeIPS) by Paul Andrews,
version 2.2.1, an excellent firmware for many of these clocks. Then I changed it to my own liking, until it was a project of
its own. It's made for my H401, tried on my H401, and set up the way I like it.

**Its base is still theirs, but only the code.** All faces, weather icons and slides are this project's own. Nearly all of the original C++ is in here, some 7,100 lines: settings, Wi-Fi, weather, time zones, MQTT, the LEDs and the button. That's a quarter of the C++ there is now. What I added is the other
three quarters: the live faces, how faces are stored and unpacked, updates over Wi-Fi, diagnostics, and more than half of what's on the web pages.

- **It isn't a firmware for every clock.** For another model, or if you just want something that works, take
  [EleksTubeIPS](https://github.com/judge2005/EleksTubeIPS) or [EleksTubeHAX](https://github.com/aly-fly/EleksTubeHAX). Making this work on
  other hardware isn't my goal, and I don't follow new versions of the original.
- **It is meant to be taken apart.** How everything works, why it's done that way and what I measured is
  [written down](docs/README.md), so that you, or the AI assistant you point at it, can port a part you like or build it again in your own firmware. Start with
  [porting](docs/porting.md): it says for each part what it needs and what's tied to this hardware. Mine has the first kind of ESP32, and everything is made to run well on that. So on a clock with a newer chip
  [it will probably run faster](docs/porting.md#would-it-run-faster-on-another-clock).
- The [clock faces](clock-faces/README.md) are ordinary `.tar.gz` files. They work with EleksTubeIPS as it is.

## How so many faces fit on one clock

I wanted a clock with as many different faces as possible. It has 8 MB of flash: 3 MB for the firmware and the one before it, and 5.1 MB for files, which are the faces, weather icons and slides. A face is fourteen pictures: 1.4 MB, if you'd simply store them. This is how a face got
smaller, on average over the 500 in the collection:

| | One face | |
|---|---|---|
| Fourteen pictures in full colour | 1,361 KB | |
| The usual way: 256 colours, packed as `.tar.gz` | 138 KB | |
| [4 bits per pixel](docs/features/4-bit-faces.md): 16 colours for each picture, chosen well | 67 KB | Most look the same on these displays |
| [Packed as `.tar.xz`](docs/features/4-bit-faces.md#even-smaller), with an unpacker of 350 lines on the clock | 57 KB | |
| **[Drawn by the clock itself](docs/features/live-faces.md)** | **10 KB** | Under 4 KB of it is code, the rest is drawings. And these move |

**So a live face takes less than a tenth of an ordinary one.** All 83 together are as large as six ordinary picture faces.

The other half of it is what's no longer in the way:

- **Faces are unpacked in memory, not on the flash.** The unpacked pictures of the faces in use took 1.5 MB there. The chip turned out to have [2 MB of memory that nobody used](docs/features/extra-memory.md), so
  they [go there now](docs/features/images-in-memory.md), and changing to another face takes a quarter of a second.
- **Nothing is stored twice.** Pages share their script, and the preview on the web page draws the live faces with the same files as the clock does.
- **The firmware was put on a diet** to make [room for more of them](docs/features/firmware-size.md): its own `printf`, its own unpacker, and no code for what the clock never does.

Together that's room for some 55 picture faces next to all 83 live ones. In the ordinary way it would be about 20, by the same sums.

## Made with AI, and by hand

I made this together with an AI assistant, Claude Code. It wrote most of the code and drew the faces. But what's here isn't its output as it came out. The ideas for many faces, the choices and
the last word are mine, and I spent a lot of time on getting them right:

- **I looked at the faces one by one**, in several rounds. Of the picture faces I threw out over 900, and kept 500.
- **The live faces were tuned on the real clock**, from what I saw there: digits that weren't readable, a wave that came from the wrong side, ink that looked like smoke, marbles that didn't roll as marbles
  do. Many were changed several times, some were started again, and some went.
- **What works and what doesn't** came out of that, and is [written down](.claude/skills/clock-faces/SKILL.md) for whoever goes on with it.

## What it can do

| | |
|---|---|
| **[Live faces](docs/features/live-faces.md)** | Eighty-three faces that the clock draws itself, always moving: nixie tubes, a black hole, liquid metal, northern lights, a cat that pushes digits off a shelf. Each has a slider for its speed and one of its own: more fish, wind, sparks |
| **[Clock faces](clock-faces/README.md)** | 500 image faces, many of them made in 3D, with categories and tags |
| **Weather and slides** | Three sets of weather icons, drawn for this clock: paper on threads, glowing tubes, and lines in the colour you choose. And ten slides with [famous works of art](tools/facekit/render/PAINTINGS.md) |
| **[Snow, rain or stars](docs/features/effects-behind-digits.md)** | Move behind the digits of any face with a dark background |
| **[A page for your faces](docs/features/clock-faces-page.md)** | [Previews](docs/features/face-previews.md) and sizes, the settings you change most, and a [browser](docs/features/collection-browser.md) to pick faces from a collection on your computer or phone |
| **[Recolouring](docs/features/face-colours.md)** | Give any face another colour, with a preview |
| **[Another face every so often](docs/features/face-rotation.md)** | By name, or a random picture and live face in turn. A tick for each face says whether it joins in, so the Halloween ones can wait for Halloween |
| **[Quick changes](docs/features/images-in-memory.md)** | Another face in a quarter of a second, instead of 20. Faces are unpacked in memory, which leaves 1.5 MB more room for them, and [packed smaller](docs/features/4-bit-faces.md#even-smaller) |
| **[Updates over Wi-Fi](docs/features/update-over-wifi.md)** | With a way back: firmware that doesn't start is replaced by the one before it |
| **[One button, more uses](docs/features/button.md)** | Choose what a click does and what holding it does |
| **[Hardware page](docs/features/hardware-info.md)** | The chip, and what's in the flash and how full it is |
| **[Faces from a script](docs/features/api.md)** | List, upload, show and delete clock faces, or go on to the next, with `curl` or home automation. On a full clock the oldest face can make room |
| **[Black box](docs/features/diagnostics.md)** | Restarts, stalls and crashes are kept across restarts. And it [gets itself back on Wi-Fi](docs/features/wifi-recovery.md) |
| **[More memory](docs/features/extra-memory.md)** | It uses the 2 MB inside the H401's chip, which leaves it twice the room while a live face is on |
| **Smaller things** | [Fading](docs/features/fade.md) between pictures, a [snow screen saver](docs/features/snow-screen-saver.md), [24-bit faces](docs/features/24-bit-colours.md) in the right colours, a [menu](docs/features/menu.md) that's always there |

<img src="docs/pictures/clock-faces-page.png" width="420" alt="The Clock Faces page: uploads and settings on top, then a list of faces with previews, sizes, and buttons for colour and delete"> <img src="docs/pictures/hardware-page.png" width="420" alt="The Info page: the chip, and a ring with what's in the flash">

What EleksTubeIPS can do is still there too: the weather, dates, slide shows, MQTT and Home Assistant, the LEDs, night times.

## Try it without a clock

The simulator runs the real web pages and draws the live faces with the clock's own code. It needs [Node.js](https://nodejs.org) 22 or later.

```sh
cd simulator
npm install
npm start          # then open http://localhost:8080/sim/
```

## Can I put it on my clock?

> **I made this for myself, and take no responsibility if it goes wrong on yours.** It has run on one clock: mine. Clocks that look the same can have other parts inside, and a wrong step can
> leave you with one that doesn't start any more. So this isn't a product, and I give no support for it.

That's why there's no installation guide here. If you still want to try, at your own risk:

- **Let an AI assistant help you**, one that can read this repository and run commands on your computer. Have it read [what I did on my clock](docs/building.md) and [the hardware](docs/hardware.md), and find out
  first whether yours is the same: an H401 with 8 MB of flash. If it isn't, or you're not sure, don't.
- **Make a full backup of your clock before anything else**, and check that it's complete. It's the only way back to the firmware it came with.
- **Only want the clock faces?** If your clock already runs EleksTubeIPS you don't need my firmware. Download [the faces for EleksTubeIPS](https://github.com/Toon-nooT/ipstube-h401/releases/latest/download/ipstube-h401-faces-elekstubeips.zip), unpack the .zip, and upload the ones you like on its Files page. The other .zip is only for my firmware.

## What's where

| Folder | |
|---|---|
| [`firmware`](firmware) | The source, for PlatformIO. In `src` the C++, in `web/src` the pages |
| [`binaries`](binaries) | The firmware that's on my clock now, ready to install |
| [`clock-faces`](clock-faces) | The faces, with pictures of all of them |
| [`docs`](docs/README.md) | How it works and why |
| [`simulator`](simulator) | The clock on your computer, and the tests |
| [`tools`](tools) | What draws, converts and checks the faces |
| [`scripts`](scripts) | Backing up and restoring the clock (PowerShell) |

## Thanks, and the licences

This stands on the work of others:

- [EleksTubeIPS](https://github.com/judge2005/EleksTubeIPS) by **Paul Andrews (judge2005)** and contributors, which `firmware` is made from, version 2.2.1. MIT.
- [EleksTubeHAX](https://github.com/aly-fly/EleksTubeHAX) by **aly-fly** and others, whose documentation of the hardware helped a lot.
- Microsoft's Fluent emoji (MIT), some of which are part of a face, and [free fonts, models and old paintings](tools/facekit/render/README.md#whose-work-is-in-them) that others were made with.

| What | Licence |
|---|---|
| The code: `firmware`, `simulator`, `tools`, `scripts`, and what's built from it (`binaries`, `live.wasm`) | **[PolyForm Noncommercial 1.0.0](LICENSE-CODE.md)**: for your own clock, a hobby, study or a charity you can use it, change it and pass it on. For anything commercial, such as selling it or putting it on clocks you sell, ask first |
| The code in the firmware that comes from EleksTubeIPS | [MIT](firmware/LICENSE-EleksTubeIPS.txt), as it was. The original is [here](https://github.com/judge2005/EleksTubeIPS) |
| The faces, weather icons, pictures and documentation, except the photos in `firmware/docs`, which come with EleksTubeIPS | **[CC BY-NC 4.0](LICENSE)**: use it, change it, pass it on, with credit to Toon Beerten (Toon-nooT) and not commercially |
| The libraries in the firmware | Their own, such as the LGPL. Everything it takes to build it with another version of them is here |

**For commercial use**, open an issue here and tell what you have in mind.

Not affiliated with the makers of the IPSTube or EleksTube clocks.
