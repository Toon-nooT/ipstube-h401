# Clock faces

500 clock faces, and eighty-three that are drawn live, for the IPSTube / EleksTube IPS firmware. All of them were made for this repository, by Toon Beerten, and may be passed on: [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), with credit and not commercially.

Upload a `.tar.gz` on the clock's **Clock Faces** page (**Files** in EleksTubeIPS) and it appears in the list of clock faces.

| Folder | What's in it |
|---|---|
| `4bit/` | **For any clock.** Every face at 4 bits per pixel, for half the space ([compared](../docs/features/4-bit-faces.md)). Most look the same; `butterfly_garden`, `dutch_tulip_rows`, `fairy_lights`, `gold_leaf_meadow`, `gold_mosaic`, `halloween_candy_bucket`, `kung_fu_neon`, `laser_show`, `lottery_ball`, `meadow`, `moustache_barber`, `neon_double`, `outlines_kids`, `polyhedral_dice`, `pride_waving_flag`, `rose_window`, `synthaction_highway`, `techno_flyer_laser_fog`, `tiles_mosaic` lose colours, so take those at 8 bits |
| `4bit-xz/` | **For this firmware.** The same, packed 13% smaller: what I use on my own clock. Other firmware can't read these ([more](../docs/features/4-bit-faces.md#even-smaller)) |
| `8bit/` | Every face at 8 bits per pixel: finer shades, for twice the space. Too large for the repository, so this folder isn't here yet: they'll come with the first release |
| `live/` | Eighty-three faces the clock draws itself, see below: 7-30 KB each, 60 KB unpacked |

**[All of them on one picture](overview.jpg)**, a large one.

## Who made them

An AI assistant drew them, and I decided what they became: many of the ideas are mine, I went through the faces by hand and threw out more than I kept, and the live ones were adjusted time and again after
watching them on the clock. So this is a selection that was worked on, not whatever came out. [More about that](../README.md#made-with-ai-and-by-hand).

## Getting them on your clock

1. **[Download all 500 faces](https://github.com/Toon-nooT/ipstube-h401/releases/latest/download/ipstube-h401-faces-4bit-xz.zip)**: one .zip of 28 MB. Don't unpack it.
2. On the clock's page, under **Clock Faces**, press **Get more faces** and open that file. On a computer you can also drop it there.
3. You see all of them, with the time on them. Search, filter by category or tag, select what you like and press **Upload**.

**Get more faces** opens this folder as well. It reads [`faces.json`](faces.json), which `node ../tools/facekit/catalog.mjs` makes. Needs [this firmware](../README.md) ([how it works](../docs/features/collection-browser.md)).

## Live faces

These move all the time. They need [this firmware](../README.md) ([how it works](../docs/features/live-faces.md)); any other shows their stills.

| Face | What it is |
|---|---|
| `aurora_live` | Northern lights: rays rise from the digits, a curtain waves behind them across all displays ([moving](live/aurora_live.gif)) |
| `fire_live` | Digits that burn, with sparks ([moving](live/fire_live.gif)) |
| `stars_live` | Twinkling stars, blue and warm ones, some with rays. They fly past you when the digit changes, and now and then one falls ([moving](live/stars_live.gif)) |
| `rain_live` | Neon-blue digits in the rain, washed down at a change ([moving](live/rain_live.gif)) |
| `lightning_live` | Digits of electric arcs that never strike twice the same ([moving](live/lightning_live.gif)) |
| `sand_live` | Sand that falls into place, and falls down at a change ([moving](live/sand_live.gif)) |
| `lava_live` | Slow glowing blobs that rise and melt ([moving](live/lava_live.gif)) |
| `mercury_live` | Liquid metal: the digit melts, flows into the next one and drips into a pool with waves ([moving](live/mercury_live.gif)) |
| `goo_live` | The same in black tar against a sunset orange ([moving](live/goo_live.gif)) |
| `flip_live` | A split-flap clock: the cards fall, bounce and catch the light ([moving](live/flip_live.gif)) |
| `code_live` | Falling characters, everywhere and always. Squint, or step back, and the time is in there ([moving](live/code_live.gif)) |
| `ferro_live` | Ferrofluid: black and glossy, on a pale table. The magnets behind the digit pull it into spikes, that rise and sink in waves. For the next digit they lie down, the liquid thins to a thread, flows together again and stands up ([moving](live/ferro_live.gif)) |
| `supercomputer_live` | A panel of LEDs that flash by themselves, each at its own pace so they drift apart. Those in the digit are on for more of each blink ([moving](live/supercomputer_live.gif)) |
| `balloon_live` | Balloons that sway in the wind, each in another colour with the digit on it. It pops at a change, and the next one drifts in from any side ([moving](live/balloon_live.gif)) |
| `nixie_live` | Nixie tubes of glass and metal, lit by their digit. Parts of the wire slowly glow brighter while others dim ([moving](live/nixie_live.gif)) |
| `nixie_bare_live` | The same without the glass, for a clock that has real glass over its displays: just what's inside the tube, up to the edges ([moving](live/nixie_bare_live.gif)) |
| `terminal_live` | A green terminal of the seventies: chunky dots, thick scan lines and phosphor that glows on. A bar rolls down now and then, each time at another pace. Someone types the time, and corrects it with backspace from the right. Always 24 hours ([moving](live/terminal_live.gif)) |
| `sandglass_live` | Digits of glass full of sand. The last of it runs out as they turn into the next one ([moving](live/sandglass_live.gif)) |
| `shoal_live` | A shoal of fish that swims along the digit, takes fright and finds its new shape ([moving](live/shoal_live.gif)) |
| `blackhole_live` | A black hole with a glowing disc, whose far side shows above it as its light bends. It eats the digit bit by bit, then as a whole, and lets go of the next one ([moving](live/blackhole_live.gif)) |
| `cat_live` | A cat on a shelf, that pushes the digit off ([moving](live/cat_live.gif)) |
| `zen_live` | A garden of raked sand around a digit of pebbles. A rake is pulled from left to right, with the next digit behind it ([moving](live/zen_live.gif)) |
| `pinart_live` | A board of metal pins that stand out where the digit is, with a wave through them at a change ([moving](live/pinart_live.gif)) |
| `blockfall_live` | The rows of the digit flash and go, and blocks fall into place for the next ([moving](live/blockfall_live.gif)) |
| `paint_live` | A roller paints the wall in another colour, and a brush the digit. It drips ([moving](live/paint_live.gif)) |
| `skyline_live` | A city at night: the digits are lit windows. Cars and a plane pass all displays ([moving](live/skyline_live.gif)) |
| `jelly_live` | Jelly that lands on a plate and wobbles ([moving](live/jelly_live.gif)) |
| `ufo_live` | A saucer beams the digit up, and the next one down ([moving](live/ufo_live.gif)) |
| `snowdrift_live` | Snow settles on the digit until there's hardly anything left to read, and it shakes it off ([moving](live/snowdrift_live.gif)) |
| `birdtracks_live` | A robin walks the digit into fresh snow, and new snow covers it again ([moving](live/birdtracks_live.gif)) |
| `snowplough_live` | A snow plough clears a road in the shape of the digit ([moving](live/snowplough_live.gif)) |
| `frostwipe_live` | A frozen window with a street at night behind it. A mitten wipes the digit clear, and it slowly freezes over ([moving](live/frostwipe_live.gif)) |
| `icerink_live` | A skater carves the digit, and a machine makes the ice smooth again. It comes from the right, and if displays next to each other change it goes on from one to the next ([moving](live/icerink_live.gif)) |
| `snowballs_live` | Snowballs hit a brick wall until there's a digit ([moving](live/snowballs_live.gif)) |
| `inkdrop_live` | Drops of ink fall in water, another number of them in other places each time. The digit spreads from where they land, with thin veils that sink. Now and then one falls beside it ([moving](live/inkdrop_live.gif)) |
| `brushstroke_live` | One stroke of a brush on rice paper, that runs dry at the end ([moving](live/brushstroke_live.gif)) |
| `mobile_live` | A mobile of coloured shapes that turn, and line up as the next digit ([moving](live/mobile_live.gif)) |
| `stringart_live` | Thread wound from nail to nail ([moving](live/stringart_live.gif)) |
| `stainedsun_live` | Stained glass that the sun slowly goes past ([moving](live/stainedsun_live.gif)) |
| `swiss_live` | A poster: bold shapes slide over a grid and lock into the digit ([moving](live/swiss_live.gif)) |
| `marbles_live` | Marbles drop into a groove in the wood and roll through it: the first ones go furthest, until it's full. For the next digit the floor opens ([moving](live/marbles_live.gif)) |
| `embroidery_live` | A needle stitches the digit on linen, and the thread is pulled out again ([moving](live/embroidery_live.gif)) |
| `ants_live` | Ants carry crumbs to where they should be. One always goes the wrong way ([moving](live/ants_live.gif)) |
| `laundry_live` | The digit hangs on a washing line in the wind, that comes in gusts ([moving](live/laundry_live.gif)) |
| `toaster_live` | Each digit pops up on a slice of white bread, that gets darker until it goes, and smokes at the end ([moving](live/toaster_live.gif)) |
| `painter_live` | A small man on a ladder paints the digit, and takes a nap until the next one ([moving](live/painter_live.gif)) |
| `sparks_live` | Sparks fly off along the digit, as from burning steel wool ([moving](live/sparks_live.gif)) |
| `plasma_live` | Threads of lightning feel their way out of the digit ([moving](live/plasma_live.gif)) |
| `eclipse_live` | The digit stands before the sun, and its rays flicker around it. Every so often a flash gets past its edge ([moving](live/eclipse_live.gif)) |
| `fairylights_live` | A string of coloured lights in the shape of the digit, that twinkle ([moving](live/fairylights_live.gif)) |
| `filament_live` | A light bulb for each digit, whose glowing wire is the digit ([moving](live/filament_live.gif)) |
| `ripples_live` | Rings of light keep leaving the digit ([moving](live/ripples_live.gif)) |
| `scope_live` | A green beam draws the digit on an oscilloscope ([moving](live/scope_live.gif)) |
| `lanterns_live` | Lanterns on a dark pond ([moving](live/lanterns_live.gif)) |
| `haunt_live` | A hill, a churchyard and things that fly past, under a red sky. One blood moon goes slowly over all displays ([moving](live/haunt_live.gif)) |
| `ridges_live` | Lines that bend over a digit that isn't drawn ([moving](live/ridges_live.gif)) |
| `neonrain_live` | A neon sign in an alley where it never stops raining ([moving](live/neonrain_live.gif)) |
| `snowglobe_live` | A snow globe with the digit in it, that is shaken when it changes ([moving](live/snowglobe_live.gif)) |
| `stillwater_live` | A dark pool with the digits on its bottom. Every change is a drop, whose rings bend them and run on to the next display. Someone does lengths past all of them, seen from above as a shadow, with a wake ([moving](live/stillwater_live.gif)) |
| `waterworm_live` | A big, see-through worm of water with eyes and a mouth. It eats the digit that changes and leaves the new one behind, and you see it go down. It knows what is next: just before the minute it goes back left, eats, turns around and has the rest on its way. Without seconds it swims about until there is something to eat ([moving](live/waterworm_live.gif)) |
| `overgrown_live` | Digits of stone. The longer one is there, the more grows on it: a first sprout on the seconds, ivy on the minutes, and flowers and butterflies on the hours. The wind takes it all when they change ([moving](live/overgrown_live.gif)) |
| `sahara_live` | A digit is written in the sand, stroke by stroke, and the wind slowly fills it in again. The sand is measured from a photo ([moving](live/sahara_live.gif)) |
| `slime_live` | Slime mould, simulated: hundreds of tiny crawlers leave a trail and follow it, and a fine yellow web comes about by itself. The digit is laid out in oat flakes, as in a lab, and the longer it's there the less there is left of the web around it ([moving](live/slime_live.gif)) |
| `fourier_live` | A Fourier series: arms on arms, each turning at its own pace, that draw the digit. They start as a wild pendulum, and with every pair that joins in the line gets closer to it ([moving](live/fourier_live.gif)) |
| `foam_live` | Foam that froths up from below. A simulation: 64 bubbles on each display that push each other away, grow and pop ([moving](live/foam_live.gif)) |
| `bones_live` | Digits of bones over a misty graveyard. They fall apart and find each other again, and the colon is two skulls that talk ([moving](live/bones_live.gif)) |
| `eyes_live` | Eyes in the dark that all follow something, and now and then look at you. They close, and open again as the next digit ([moving](live/eyes_live.gif)) |
| `cobweb_live` | A spider for each digit, that spins it, climbs up and waits. Dew comes on the threads ([moving](live/cobweb_live.gif)) |
| `graves_live` | A graveyard at full moon. Hands of bone come up, take hold of the digit and drag it into the ground, for seconds each time from another place. In between they feel around, slowly. A bat sits on one of the stones, and now and then takes another ([moving](live/graves_live.gif)) |
| `kawaii_live` | Digits that are somebody. A new one hops in and waves, one that has been there for long falls asleep, and gets nervous when it has to go ([moving](live/kawaii_live.gif)) |
| `mole_live` | A mole digs the digit in a lawn and looks out of its tunnel now and then. The grass grows back ([moving](live/mole_live.gif)) |
| `kitten_live` | A kitten runs after a ball of wool, that unrolls into the digit. Then it plays or sleeps, and pulls it away again ([moving](live/kitten_live.gif)) |
| `ducklings_live` | A duck with her ducklings, in line. One dives, one swims off, and one is always late ([moving](live/ducklings_live.gif)) |
| `pebbles_live` | A beach of round pebbles, with the digits in light, warm ones. A wave comes in from the sea on the right, as far as the digit that has to change, turns the pebbles under its foam and goes back, and what got wet dries slowly ([moving](live/pebbles_live.gif)) |
| `toilet_live` | What it says. Seconds sink and the next one drops in; minutes and hours are flushed. With a fly on the rim ([moving](live/toilet_live.gif)) |
| `airdots_live` | Dots in warm orange and red, that each take another colour when they feel like it. After a sketch in Processing by Toon Beerten, 2025, inspired by the sleeve of 'Premiers Symptomes' by AIR ([moving](live/airdots_live.gif)) |
| `squiggle_live` | White lines that squiggle, and sink where the digit is. After another sketch of his, that does it with what a webcam sees ([moving](live/squiggle_live.gif)) |
| `megacity_live` | A city at night, some decades from now, as one view over all displays. Each digit is somewhere else in it: a neon tube on a tower, a hologram in the street, a swarm of drones with lamps, the lit windows of a skyscraper, what a searchlight throws on the clouds, and a screen on a roof. Without seconds the drones make a colon of two balls that turn. If the last one has no digit an eye looks around on it. With rain, traffic in the air, and a koi of light that swims by ([moving](live/megacity_live.gif)) |
| `fair_live` | A fair in the evening, drawn like an old poster, as one view over all displays: the drum of a carousel with horses under it, a teacup before a Ferris wheel, a balloon, a bucket of popcorn, a tin to throw at between the prizes, and candy floss. The digits are painted on them. They go around until they're out of sight, and the new one comes from the other side ([moving](live/fair_live.gif)) |
| `honeybees_live` | A honeycomb where the cells of the digit are full of honey. At a change a swarm comes in from all sides, fills and empties the cells that differ, and flies off again. In between a few bees stroll about, and now and then one flies past all displays ([moving](live/honeybees_live.gif)) |
| `delaunay_live` | Points along the digit and around it, and the triangulation of Delaunay between them, worked out anew in every frame. At rest it wobbles a little. At a change a wave goes through it: the points go to the next digit, the triangles change partners on the way, and circles show the rule, that no point is within the circle through a triangle's corners ([moving](live/delaunay_live.gif)) |
| `films_live` | Another film on each display, known by one thing in it, with digits in the lettering that suits it: a bicycle crosses the moon, a sword and blood on yellow, the barrel of a gun, a shark that comes up, a red balloon in the rain, and somebody who climbs out of a television. A digit that changes turns around, the film goes on ([moving](live/films_live.gif)) |
| `diorama_live` | A town of a model railway, where people change the numbers: lit windows in a block of flats, a waiter with chalk, an advertising column that turns, a man who pastes posters, a crane, and a board at the station. Day and night come and go with the time, trains stop, and a mouse runs along the edge of the table ([moving](live/diorama_live.gif)) |

The **Color** button has two sliders for these: **Speed**, and one that differs by face: how readable it is, or how many fish, sparks, bats...

## One face, any colour

Where a face used to come in several colours there is now one, meant for the **Color** button that this firmware adds:

- Glowing faces (`seg7`, `led_fine`, `neon_tube`) are pure red, so the **Hue** slider is the colour you get: 0 red, 60 yellow, 120 green, 210 blue, 300 magenta. White-hot parts stay white. Leave Strength at 0.
- White faces (`seg7_bold`, `seg14`, `tiles_round`, `angular`, `dots`, `crt`, `splatter`, `sliced`, `wire_mesh`) take their colour from **Strength** 100 and a Hue. A lower Strength gives a pastel.
- Every other face can be turned with Hue as well. `nixie_tube` is orange to begin with (about hue 20).

On firmware without the Color button the faces show as they are.

## Drawn for this repository (500)

The flat ones are drawn by code in [`../tools/facekit/designs`](../tools/facekit/designs), without outside images or fonts. The rendered ones, further down, also use free fonts and models: [which ones](../tools/facekit/render/README.md). Licence: [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/): use, change and pass them on as you like, with credit to Toon Beerten (Toon-nooT) and not commercially.

![Library faces, one digit each](gallery-library.png)

`seg7` `seg7_bold` `seg14` `tiles_round` `tiles_mosaic` `angular` `dots` `led_fine` `honeycomb` `split_flap` `nixie_mesh` `filament` `neon_tube` `neon_double` `neon_circuit` `hologram` `toy_block` `splatter` `ink_brush` `chrome_bubble` `slime_drip` `sliced` `blueprint` `constellation` `wire_mesh` `glitch_dusk` `sunset_stripes` `party_shapes` `pixel_echo` `deco_sunrise` `cat` `comic` `meadow` `gingerbread_icing` `crt` `dice` `morse_lamp` `pumpkin`

**Winter festivities**

![Winter faces, one digit each](gallery-winter.png)

`advent_candle` `advent_house` `candy_cane` `fairy_lights` `fir_garland` `foil_balloon` `gift_ribbon` `glass_bauble` `hot_cocoa` `knitted_jumper` `lunar_lantern` `menorah` `northern_lights` `ski_tracks` `snowflakes` `snowman` `snow_globe` `sparkler` `stained_glass`

### Styles, eras and occasions (115)

These are after art movements, lettering traditions, eras and genres, never after one work: no existing artwork, character, film poster, logo or font is copied.

**Art movements** (23)

![Art movements, one digit each](gallery-art-movements.png)

`de_stijl` `bauhaus` `swirling_night` `woodcut` `art_nouveau` `op_art` `suprematism` `constructivism` `futurism` `surreal_melt` `action_painting` `one_line` `maze_doodle` `gold_mosaic` `pompeii_fresco` `illuminated_initial` `rose_window` `delft_tile` `moorish_tiles` `papel_picado` `risograph` `cyanotype` `atomic_age`

**Typography** (12)

![Typography, one digit each](gallery-typography.png)

`banknote` `blackletter` `bubble_letters` `construction_sketch` `dithered` `enamel_number` `hairline` `number_plate` `printout` `raffle_ticket` `sign_painter` `wood_type`

**Eras** (19)

![Eras, one digit each](gallery-eras.png)

`cave_painting` `clay_tablet` `greek_vase` `knights_shield` `norse_carving` `champagne_party` `bakelite_radio` `aircraft_tail` `chrome_diner` `flower_power` `groovy_stripes` `laser_show` `equaliser` `floppy_disk` `blob_chrome` `tape_tracking` `oscilloscope` `radar_sweep` `lava_lamp`

**Popular culture** (17)

![Popular culture, one digit each](gallery-popular-culture.png)

`film_leader` `clapperboard` `film_noir` `popcorn_bucket` `theatre_marquee` `dungeon_pixels` `casino_chip` `hero_emblem` `cockpit_hud` `haunted_house` `mission_patch` `team_jersey` `stadium_scoreboard` `lottery_ball` `manga_impact` `street_dance_wall` `detective_case`

**Occasions** (18)

![Occasions, one digit each](gallery-occasions.png)

`birthday_cake` `party_balloons` `party_streamers` `valentine_hearts` `wedding_invitation` `baby_mobile` `painted_eggs` `cherry_blossom` `lucky_clover` `carnival_mask` `festival_lamps` `midsummer_wreath` `harvest_leaves` `silly_eyes` `shirt_and_tie` `school_notebook` `camp_fire` `beach_day`

**Nature** (12)

![Nature, one digit each](gallery-nature.png)

`butterfly_garden` `city_lights` `deep_sea` `desert_cactus` `galaxy` `jungle_leaves` `koi_pond` `molten_lava` `mountain_layers` `peacock_feathers` `solar_system` `storm_lightning`

**Materials** (7)

![Materials, one digit each](gallery-materials.png)

`marble_gold` `hoop_embroidery` `pressed_leather` `dewy_glass` `burning` `string_art` `circuit_board`

**Food** (1)

![Food, one digit each](gallery-food.png)

`ice_lollies`

**Games and everyday things** (6)

![Games and everyday things, one digit each](gallery-games-and-everyday-things.png)

`jigsaw_puzzle` `billiard_table` `dartboard` `barcode` `measuring_tape` `finger_paint`

### Geek (26)

Drawn closely after the real thing. What can be computed is: the fractals, the Penrose tiling, the digits of pi, the Fourier circles, the prime spiral, the orbitals. The mines are where the numbers say, the breadboard's lamps show the digit in binary, and the neural network lights the right neuron.

**Old computers** (8)

![Old computers](gallery-geek-old-computers.png)

`mine_field` `card_cascade` `disk_defrag` `crash_screen` `pipe_maze` `bios_post` `git_branches` `beige_pc`

**AI** (5)

![AI](gallery-geek-ai.png)

`neural_net` `handwritten_set` `decision_tree` `ai_chip` `feature_maps`

**Role playing** (2)

![Role playing](gallery-geek-role-playing.png)

`polyhedral_dice` `dungeon_map`

**Mathematics** (4)

![Mathematics](gallery-geek-mathematics.png)

`mandelbrot` `life_automaton` `pi_spiral` `strange_attractor`

**Physics and science** (1)

![Physics and science](gallery-geek-physics-and-science.png)

`dna_helix`

**Workbench** (4)

![Workbench](gallery-geek-workbench.png)

`breadboard_build` `graph_calculator` `multimeter` `handheld_console`

**Games of thought** (2)

![Games of thought](gallery-geek-games-of-thought.png)

`chess_set` `go_board`

### Takes on 120 ideas (61)

Each idea up to five times, each time another scene and other lettering: `gold_leaf_meadow`... After genres and manners; no existing character, work, band, brand or person is in them.

Each take is made of something else: oil paint, gouache, watercolour, pastel, airbrush, pencil, pen and ink, copper engraving, woodcut, risograph, comic print, cut paper, clay, felt, embroidery, cross-stitch, mosaic, stained glass, old film or video tape. That's a tag too. The pixel games, terminals and neon are as they were. All that texture makes them larger to upload, some 200 KB at 8 bits; unpacked they're like any other.

**Artists' manners** (9)

![Artists' manners](gallery-artists-manners.png)

`gold_leaf_` meadow · `dot_infinity_` room, net · `blobs_` garden · `outlines_` heartbeat, night, kids · `fruit_` summer · `impossible_` loop

**Film poster genres** (10)

![Film poster genres](gallery-film-poster-genres.png)

`bmovie_` saucer, blob · `synthaction_` highway, city · `spy_spiral_` target · `kung_fu_` neon, sunrise · `space_opera_` lances · `submarine_` sonar · `musical_` piano

**Nouvelle vague and art house** (4)

![Nouvelle vague and art house](gallery-nouvelle-vague-and-art-house.png)

`jump_cut_` contact · `title_card_` tricolour, red · `silent_card_` iris

**Horror** (3)

![Horror](gallery-horror.png)

`blood_` white, black · `graveyard_` gate

**Comics and funny** (1)

![Comics and funny](gallery-comics-and-funny.png)

`moustache_` barber

**Children** (2)

![Children](gallery-children.png)

`unicorn_` stars · `castle_` pink_dawn

**Nerd things** (8)

![Nerd things](gallery-nerd-things.png)

`code_` terminal · `twenty_sided_` red_gem · `chem_lab_` molecule · `slide_rule_` yellow_metal · `equations_` physics · `vector_` wireframe, tanks_field · `schematic_` gold_ink

**8-bit games** (1)

![8-bit games](gallery-8-bit-games.png)

`blocks_` stack

**Space** (3)

![Space](gallery-space.png)

`black_hole_` lensing · `nebula_` green_veil · `alien_` crystal_dunes

**Music scenes** (5)

![Music scenes](gallery-music-scenes.png)

`psych_` mushrooms_gig · `techno_flyer_` minimal_dots, laser_fog · `jazz_club_` smoky_piano · `lightstick_` stage_hearts

**Civilisations** (6)

![Civilisations](gallery-civilisations.png)

`aztec_` feathers, turquoise_mask · `inca_` sun_god, llama_weave · `carpet_` medallion · `indus_` elephant_seal

**Countries** (9)

![Countries](gallery-countries.png)

`greek_` key_border, columns_sun · `dutch_` tulip_rows, bicycle_bridge · `belgian_` frites_cone, waffle_grid, lace_doily · `talavera_` blue_white · `tartan_` red_check

### Feasts, sport and everyday life (27)

What the tags showed to be missing, five times each.

**Christmas and winter** (3)

![Christmas and winter](gallery-christmas-and-winter.png)

`santa_` chimney · `reindeer_` jumper · `fireworks_` city_night

**Feasts and special days** (13)

![Feasts and special days](gallery-feasts-and-special-days.png)

`ramadan_` mosque_dusk, gold_crescent, star_tiles · `diwali_` marigolds · `lunar_year_` red_envelopes · `easter_` bunny_meadow · `halloween_` bats, candy_bucket, black_cat · `thanksgiving_` turkey_tail · `st_patrick_` green_hat, pot_of_gold · `pride_` waving_flag

**Animals** (1)

![Animals](gallery-animals.png)

`under_sea_` shark_blue

**Sport** (4)

![Sport](gallery-sport.png)

`sports_` tennis, golf_green · `football_` floodlights · `bicycle_` mountain_pass

**Travel** (5)

![Travel](gallery-travel.png)

`brazilian_` wave_promenade · `egyptian_` three_pyramids, scarab, nile_sail · `italian_` espresso_bar

**Everyday life** (1)

![Everyday life](gallery-everyday-life.png)

`weather_` sunny_day

### Rendered and grown (214)

Rendered in 3D with [Blender](https://www.blender.org), or grown by a simulation. The digit is made by what the face is about: built of it, cut out of it or lit by it. [How they are made](../tools/facekit/render/README.md), and whose fonts and models are in them.

**Physics and science** (7)

![Physics and science, rendered](gallery-3d-physics-and-science.png)

`infinity_mirror` `iron_filings` `lichtenberg_tree` `light_sparks` `vogt_plasma` `vogt_waves` `wind_map`

**Everyday life** (12)

![Everyday life, rendered](gallery-3d-everyday-life.png)

`at_work` `bath_time_big` `book_shelf` `cuckoo_clock` `cutaway_house` `enamel_dial` `front_doors` `matchbox_label` `paperclip_chain` `power_cable` `row_quilt` `school_morning`

**Materials** (5)

![Materials, rendered](gallery-3d-materials.png)

`draped_silk` `ink_bloom` `lava_crust` `mended_jade` `ribbon_glass`

**Travel** (9)

![Travel, rendered](gallery-3d-travel.png)

`balloon_race` `from_island` `hotel_keys` `house_row` `luggage_labels` `on_suitcase` `shadow_fair` `shadow_kyoto` `station_clock`

**Old computers** (4)

![Old computers, rendered](gallery-3d-old-computers.png)

`arcade` `valve_bulb` `valve_minitron` `valve_teal`

**Mathematics** (1)

![Mathematics, rendered](gallery-3d-mathematics.png)

`ring_pack`

**Nature** (20)

![Nature, rendered](gallery-3d-nature.png)

`autumn_gap` `autumn_wood` `bamboo_canes` `beach_pebbles` `cut_log` `desert_day` `farm_morning` `field_fireflies` `flower_gap` `from_pond` `giant_sunflower` `glow_mushrooms` `honeycomb_cells` `jungle_window` `lavender_heap` `layer_ground` `layer_sea` `moonlit_sea` `river_delta` `wreath_meadow`

**Popular culture** (3)

![Popular culture, rendered](gallery-3d-popular-culture.png)

`alley_pink` `pop_dancers` `stencil_rat`

**Eras** (18)

![Eras, rendered](gallery-3d-eras.png)

`charleston` `chemist_jars` `decades` `deco_emerald` `deco_flutes` `disco_lines` `jazz_poster` `ocean_liner` `pocket_watch` `rainbow_waves` `retro_rays` `sealed_letter` `steam_age` `steam_boiler` `steam_engine` `steam_porthole` `tomorrow_night` `victorian_tiles`

**Feasts and special days** (5)

![Feasts and special days, rendered](gallery-3d-feasts-and-special-days.png)

`altar_marigold` `drone_show` `easter_hill` `pumpkin_patch` `sugar_skulls`

**Civilisations** (4)

![Civilisations, rendered](gallery-3d-civilisations.png)

`gothic_window` `lattice_blue` `rose_tracery` `tomb_blue`

**Horror** (8)

![Horror, rendered](gallery-3d-horror.png)

`candle_wax` `crowe_moon` `drop_web` `ectoplasm_melt` `mummy_wrap` `night_guests` `shadow_haunt` `witch_brew`

**Christmas and winter** (1)

![Christmas and winter, rendered](gallery-3d-christmas-and-winter.png)

`sund_house`

**Typography** (17)

![Typography, rendered](gallery-3d-typography.png)

`basel_blue` `shade_neon` `spelled_out` `spelled_soft` `thin_aurora` `type_albers` `type_banknote` `type_bars` `type_bifur` `type_compass` `type_fillmore` `type_futurist` `type_memphis` `type_mexico` `type_overprint` `type_ransom` `type_shade`

**Art movements** (11)

![Art movements, rendered](gallery-3d-art-movements.png)

`clock_wall` `course_black` `pop_brush` `pop_four` `poster_crop` `shape_blocks` `stripe_turn` `warsaw_ochre` `wave_dada` `wave_paris` `wave_surreal`

**Countries** (5)

![Countries, rendered](gallery-3d-countries.png)

`cross_stitch` `forest_walnut` `kundan_emerald` `lantern_river` `mexico_party`

**Comics and funny** (1)

![Comics and funny, rendered](gallery-3d-comics-and-funny.png)

`panel_red`

**Space** (4)

![Space, rendered](gallery-3d-space.png)

`alien_shift` `atlas_heavens` `cosmos_mosaic` `solar_corona`

**Artists' manners** (15)

![Artists' manners, rendered](gallery-3d-artists-manners.png)

`cutpaper_eyes` `cutpaper_hand` `cutpaper_rays` `cutpaper_stairs` `detail_athens` `dots_infinity` `manner_cutouts` `manner_facets` `manner_fields` `manner_gold` `papers_morris` `prints_fuji` `vienna_dark` `window_starry_night` `window_wave`

**Food** (11)

![Food, rendered](gallery-3d-food.png)

`chocolate_drops` `cut_melon` `cut_pizza` `egg_box` `gateau_mint` `icing_run` `maki_rolls` `on_cupcake` `raspberry_tart` `salted_pretzel` `spaghetti_night`

**Winter festivities** (8)

![Winter festivities, rendered](gallery-3d-winter-festivities.png)

`candy_twist` `christmas_night` `holm_crystal` `holm_globe` `ice_world` `roof_icicles` `sleigh_bells` `wreath_noel`

**Children** (6)

![Children, rendered](gallery-3d-children.png)

`balloon_twist` `crooked_plum` `giant_lollipop` `rainbow_slinky` `rubber_ducks` `toy_bricks`

**8-bit games** (1)

![8-bit games, rendered](gallery-3d-8-bit-games.png)

`cabinet_one`

**Animals** (18)

![Animals, rendered](gallery-3d-animals.png)

`aviary` `big_reef` `cat_shift` `count_birds` `dusk_cats` `dusk_dinosaurs` `fox_fur` `fox_row` `giraffe_coat` `night_cats` `octopus_arm` `parrot_feathers` `penguin_parade` `sheep_flock` `tiger_stripes` `wet_cats` `wreath_reef` `zebra_gloss`

**Workbench** (2)

![Workbench, rendered](gallery-3d-workbench.png)

`hazard_block` `torch_cut`

**Nerd things** (1)

![Nerd things, rendered](gallery-3d-nerd-things.png)

`led_strip`

**Games of thought** (2)

![Games of thought, rendered](gallery-3d-games-of-thought.png)

`domino_stones` `matchstick_row`

**Sport** (6)

![Sport, rendered](gallery-3d-sport.png)

`from_pool` `regatta` `slipstream` `team_shirts` `tennis_balls` `trophy_night`

**Music scenes** (3)

![Music scenes, rendered](gallery-3d-music-scenes.png)

`music_styles` `on_drum` `shadow_jazz`

**Film poster genres** (5)

![Film poster genres, rendered](gallery-3d-film-poster-genres.png)

`charred_sign` `movies_classic` `movies_cult` `movies_night_out` `venetian_blind`

**Role playing** (1)

![Role playing, rendered](gallery-3d-role-playing.png)

`wizard_tower`

## Rebuilding

```
cd ../tools/facekit
node design.mjs --out out            # every face drawn here
node ../repack-bpp/repack.js out/*.tar.gz --out out4
```
