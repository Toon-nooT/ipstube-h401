# Plan: new clock faces that don't look like the ones we have

> From before this firmware went its own way: folders, branches and plans in here may be gone. [What there is now](../README.md).

Status: proposal, 2026-12-22. Nothing of this is built yet.

## What was wrong

All 1130 image faces were looked at side by side, and 339 taken out. The weak ones share four faults:

1. **One digit.** Nearly all have the same rounded skeleton, thicker or thinner. That's what makes them look alike.
2. **The digit floats over a picture.** Below it is a small scene that has nothing to do with it.
3. **The style is a filter.** Oil, pastel, felt and so on were applied to a finished flat drawing, so they all wobble the same way.
4. **Crude figures.** People and animals made of circles and lines, too small for 135 x 240 pixels.

The best ones, such as `popcorn_bucket`, `graph_calculator`, `koi_pond` and `penrose`, have in common that the digit *is* the thing.

## Rules for the new ones

- **The digit is made by the subject**: built, grown, lit, cut, spilled or left open by it. No digit pasted on a scene.
- **One idea, one face.** No five takes. At most three faces per theme and four per technique.
- **Every technique has its own digits.** Never the existing skeleton.
- **No people or animals** unless the technique can really make them (as a 3D model or a silhouette).
- **Not again:** oil, gouache, watercolour, pastel, airbrush, pencil, ink, engraving, woodcut, risograph, comic, cut paper, clay, felt, embroidery, cross-stitch, mosaic, stained glass, old film, video tape, plain neon, nixie and 8-bit sprites.
- As before: no existing artworks, characters, posters or brands.

## Five ways of making pictures

### A. Photographed objects: real 3D, ray traced

Blender (free) without a window, driven by scripts. Real light, shadow, glass, metal, depth of field. This is the largest step up in quality.

| Face | The digit is |
|---|---|
| Glass on a lit table | solid glass that throws coloured caustics |
| Tilt-shift town | the street plan of a miniature town at dusk |
| Draped silk | under a cloth that fell over it |
| Poured honey | a mould filling up |
| Domino run | a row of dominoes, half fallen |
| Ice block | air frozen inside clear ice |
| Balloon chrome | inflated mirror foil in a studio |
| Watch movement | the bridge of a mechanical watch, with wheels and jewels |
| Architect's model | a white card building with lit rooms |
| Sushi counter, spice market | laid out as food, seen from above |
| Coral reef | what the coral grew on |
| Cooling tower, dam, stairwell | concrete at the scale of a building |

### B. Grown and simulated

Own code that runs a process, with the digit as its seed, wall or food.

| Face | Process |
|---|---|
| Frost fern, copper crystal | crystals that grow outward (diffusion-limited aggregation) |
| Leopard to coral | reaction and diffusion that changes pattern inside the digit |
| Slime mould | a network between food in the shape of the digit |
| River delta | erosion of a landscape, seen from a satellite |
| Dried mud, crackle glaze | cracks that follow the digit |
| Iron filings | field lines around magnets |
| Smoke and marbled paper | fluid that flows around it |
| Leaf skeleton | veins that feed the shape |

### C. Made of light

| Face | Effect |
|---|---|
| Shadow sculpture | odd objects whose shadow is the digit |
| X-ray luggage | things in a suitcase, coloured by density |
| Thermal camera | a warm handprint of a digit |
| Prism, soap film, oil slick | real interference colours |
| Long exposure | car lights on a mountain road |
| Swimming pool | light on the floor of the water |
| Polarised plastic | stress colours in clear plastic |
| Deep-sea glow | luminous plankton stirred up in the dark |

### D. Seen, not drawn

Optical and geometric. Exact mathematics, few colours.

| Face | Trick |
|---|---|
| Relief lines | straight lines that bend over a hidden shape |
| Moiré | two patterns, and the digit only where they meet |
| Anamorphosis | bars in a room that line up from one spot |
| Hidden in depth | equal dots, only size and spacing differ |
| One-bit shading | a 3D render in pure black and white dots |
| Circle packing, truchet tiles | density or direction makes the digit |
| Interlace | bands woven over and under |

### E. Constructed illustration

Designed as systems, on a grid and with a limited palette, not doodled.

| Face | System |
|---|---|
| Isometric cutaway | rooms of a house in the shape of the digit |
| Negative space | two silhouettes with the digit between them |
| Metro map | lines and stations |
| Botanical plate | leaves placed by growth rules |
| Topographic night city | seen from an aeroplane |
| Playing-card court pattern | rotational symmetry |
| Circuit of pipes, marble machine | a mechanism that works |
| Star atlas, tide table, knitting chart | scientific and technical sheets |

## Digits

Some twelve new families, each belonging to a technique: heavy grotesque, high-contrast didone, stencil, squarish industrial, monoline geometric, blackletter, slab, inflated, ribbon, interlaced, cut from a cube, and digits by negative space.

These can be drawn here, or come from fonts with an open licence (SIL OFL). Pictures made with those may be published; the fonts get named in the credits. **To decide.**

## Quality control

Each face goes through these before you see it:

1. **At real size**: rendered large, scaled down, and judged at 135 x 240.
2. **Readable**: all ten digits measured against each other and their background. Confusable or low-contrast ones go back.
3. **Different**: compared with every face in the collection, by shape, colour and texture. Too close to another means it's out.
4. **All fourteen pictures** are looked at, not just one digit.
5. **On the clock's terms**: 256 colours, size, 4-bit version. Smooth renders may need dithering, or be 8-bit only.

At least twice as many are made as are kept.

## Steps

| Step | What | Result |
|---|---|---|
| 1 | Tools: Blender by script, simulation code, new digits, the checks above | - |
| 2 | Pilot: twelve faces, at least two of each way | you judge them on the review page |
| 3 | Adjust to what you kept and rejected | rules updated |
| 4 | Series of about 30, mixed over all five ways | about 150 new faces |
| 5 | Remake the galleries, readme and catalogue, then release | trial 3 |

After each series the thin themes get priority: animals, food, science, sport, everyday life, countries outside Europe.

## Pilot

| | Face | Way | Digits |
|---|---|---|---|
| 1 | Glass with caustics | A | heavy grotesque |
| 2 | Tilt-shift town | A | street plan |
| 3 | Watch movement | A | didone |
| 4 | Draped silk | A | inflated |
| 5 | Copper crystal | B | monoline seed |
| 6 | River delta | B | negative space |
| 7 | Iron filings | B | slab |
| 8 | Shadow sculpture | C | stencil |
| 9 | X-ray luggage | C | made of the contents |
| 10 | Relief lines | D | inflated |
| 11 | One-bit shading | D | cut from a cube |
| 12 | Isometric cutaway | E | squarish industrial |

## Risks

- **Rendering takes time.** This PC has no separate graphics card, so Blender uses the processor. The pilot measures how long a face takes, and that sets how many of kind A there will be.
- **Detail gets lost** on a display of 25 mm high. Hence the check at real size.
- **Larger files.** Smooth renders compress less well than flat drawings.
