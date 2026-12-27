# facekit

These tools make clock-face sets for the IPSTube / EleksTube IPS firmware. Each set is a `.tar.gz` holding `0`–`9`, `colon`, `space`, `am` and `pm` `.bmp`, at most 135x240 each. Every image is written as an 8-bit palette BMP and then read back with a port of the firmware's own BMP decoder (`../repack-bpp/lib/bmp.js`). That way a set that passes here also draws correctly on the clock.

You need Node 22 or newer (for its built-in WebSocket) and Microsoft Edge or Chrome, which the tools run headless. Nothing needs to be installed with npm.

## design.mjs: draw your own faces

```
node design.mjs [--out dir] [face ...]
```

This draws the faces defined in [designs/designs.js](designs/designs.js) and [designs/winter.js](designs/winter.js) (and `library.js`, below) on a canvas. For each face it writes `<face>.tar.gz`, a preview strip `<face>.png` and a sheet of every image, `<face>_all.png`. With no face names it builds all of them:

| Face | What it shows |
|---|---|
| `crt` | Phosphor pixel digits with scanlines and faint "burnt-in" ghost cells, in white: pick a phosphor with this firmware's Color button |
| `dice` | Two dice whose pips add up to the digit |
| `chalk_tally` | Tally marks on a blackboard |
| `roman_gold` | Roman numerals on a gold plaque (N for zero) |
| `morse_lamp` | The digit's Morse code as lamps |
| `gauge` | A needle gauge with a counter window |
| `pumpkin` | The digit carved into a glowing pumpkin |

The winter festivities set, in `winter.js`:

| Face | What it shows |
|---|---|
| `candy_cane` | Striped candy; peppermints for the colon |
| `fairy_lights` | A string of coloured bulbs |
| `glass_bauble` | A hanging glass bauble, five colours in turn |
| `snow_globe` | The digit snowed in, inside a globe |
| `knitted_jumper` | Knitted stitch by stitch between snowflake bands |
| `menorah` | As many lights as the digit (the middle one first, then from the right), the number below |
| `advent_house` | As many lit windows as the digit, the number on the door |
| `frosted_window` | The digit wiped clear in the frost, a warm room behind |
| `gift_ribbon` | Gold ribbon on a wrapped present, four papers in turn |
| `snowman` | The digit in coal on its belly |
| `sparkler` | Written in the dark with a sparkler |
| `fir_garland` | Fir branches with berries and gold balls; holly for the colon |
| `stained_glass` | A church window, the digit in gold glass |
| `snowflakes` | Built from small snowflakes |
| `northern_lights` | Aurora over a snowy forest |
| `lunar_lantern` | A red Lunar New Year lantern |
| `advent_candle` | A candle that burns lower from 0 to 9 |
| `ski_tracks` | Tracks in the snow from above, with the skier who made them |
| `hot_cocoa` | The digit in the steam of a mug |
| `foil_balloon` | Gold New Year balloons and confetti |

[designs/library.js](designs/library.js) holds 64 more: segments, dots, nixies, neon, paint, retro screens and a few characters. [`../../clock-faces`](../../clock-faces) shows them all, built.

[designs/styles-art.js](designs/styles-art.js), [styles-eras.js](designs/styles-eras.js) and [styles-life.js](designs/styles-life.js) hold 202 more: art movements, lettering, eras, popular culture, occasions, nature, materials, food and games. They use the lettering engine in [styles-core.js](designs/styles-core.js): a style says how wide the line is at each point, how it ends and how the digit is bent, so one skeleton can be a magazine serif, a wood type or a wobbly brush. `type()` draws it, `inside()` paints a pattern in it, `extrude()` gives it depth, `strew()` places things along it.

`designs/ideas-1.js` to `ideas-4.js` hold 120 ideas with five takes each (`idea_take`), built from the props in `ideas-core.js`: people, creatures, vehicles, buildings, instruments. `designs/geek-1.js` and `geek-2.js` hold 65 closely drawn geek faces, and complete the pixel font with capitals and signs.

[designs/media.js](designs/media.js) is what those are made of. The ideas are drawn as flat shapes, and `media()` then paints, prints, cuts or stitches the picture again: oil, gouache, watercolour, pastel, airbrush, pencil, ink, engraving, woodcut, risograph, comic print, cut paper, clay, felt, embroidery, cross-stitch, mosaic, stained glass, film and video tape. The list at its end says which take gets which; `-` leaves it as drawn.

`designs/ideas-5.js` holds 31 more ideas: feasts, special days, sports, countries, drinks, weather and work. They fill what [catalog.mjs](catalog.mjs) showed to be missing. That writes `clock-faces/faces.json`, the categories and tags for the Files page's collection browser; run it after adding a face, and `node catalog.mjs --tags` counts the faces of each tag.

[live.mjs](live.mjs) makes the archives of the live faces, `live-glyphs.mjs` the strokes their particles run along, `live-cards.mjs` the digits of the flip clock, `live-tube.mjs` the glass and metal of the nixie tubes, and `live-gif.mjs` an animation of one.

Make one version of a face, not one per colour: this firmware's Color button does the rest. Pure red (hue 0) suits a glowing face, white a flat one.

To add a face, write a function `(ctx, image)` and add it to the `FACES` list in `designs.js` (or `WINTER` in `winter.js`, `LIBRARY` in `library.js`). `image` is one of the 14 names. `designs.js` includes a 5x7 pixel font, stroke letters and helpers for glow and rounded rectangles; `winter.js` adds smooth one-stroke glyphs that can be drawn in any material, with `along()` giving points along them to hang things on. Everything in these files was made here, with no outside fonts or images, so the faces are free to publish together with this repository.

## convert.mjs: bring faces from elsewhere into shape

```
node convert.mjs recipe.json --out dir [--existing dir] [--previews dir] [--only name,...]
```

A recipe is a JSON list of `{ "name": ..., "src": ... }` entries. `src` is a folder or a `.tar.gz`, relative to the recipe. For each entry, the converter:

- finds the images: `palette_256_colors` / `8bit` / `4bit` subfolders, `0.bmp` or `N0.bmp` series, and PNG or JPG files. It prefers files the clock can already draw.
- keeps BMPs the clock can draw as they are, byte for byte. Anything else (24/32-bit BMP, PNG, JPG) is drawn in the browser, scaled down to fit 135x240 when needed (never up), and written as 8-bit.
- skips a set that is the same face as one in `--existing` or one converted earlier in the same run. It compares the digits 0, 3 and 8, first as small colour fingerprints and then at full size, allowing for a shift of up to 3 pixels.
- writes `convert-report.json` next to the recipe, recording what happened to each entry.

Set names must be 1–25 printable characters, without `/`, `\` or `"`.

To shrink a finished set to 4 bits per pixel, use [`../repack-bpp`](../repack-bpp).

## Licences

The tools are [free for noncommercial use](../../LICENSE-CODE.md), like the other code here. The faces made with them are [CC BY-NC 4.0](../../LICENSE). A converted face keeps the licence of its source. Check that licence before you publish a converted face.

`live-mesh.py` finds the points of the digits for the live face delaunay, and `fair.py` draws the live fair: the pictures of all six displays, and what's painted on the things that turn. It writes `/fair.bin.gz` for the file system and `LiveFairArt.h`.

`films.py` draws the live films. Another one is a function that says what's behind, what's in front, and what moves, and a place in the list `FILMS`.

`diorama.py` draws the town of the live face diorama, for the day and for the night.

`weather.py` draws the three sets of weather icons that come with the firmware, with 16 colours or one, and `slides.py` cuts its slides from [old paintings](render/PAINTINGS.md).

`overview.py` makes the large picture with all faces, `clock-faces/overview.jpg`: run it after faces were added or taken out.

`live-small.py` makes the small moving previews in [the list of live faces](../../docs/features/live-faces.md) from the large ones of `live-gif.mjs`.

`live-sheet.mjs` puts live faces on a sheet, at some moments of a change: to judge them without a clock. `../clock.mjs` uploads files to a clock and measures its frame rate.

How to come to a good face is in [a skill for AI assistants](../../.claude/skills/clock-faces/SKILL.md), that's as useful for people.
