#!/usr/bin/env node
// Writes clock-faces/faces.json, which the Files page's collection browser reads: for each face its category,
// tags and files. node catalog.mjs [--tags] (prints how many faces each tag has)
// Categories come from the headings of clock-faces/README.md, colours from the pictures, and the other tags
// from the rules below: a face has a tag if its name or its category matches.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), root = path.join(here, '..', '..', 'clock-faces');
const require = createRequire(import.meta.url), lib = '../repack-bpp/lib/';
const { readTarGz } = require(lib + 'tar'), { decode } = require(lib + 'bmp');

// tag: words that start a part of the name (between underscores), or "=category"
export const RULES = {
    // Occasions
    christmas: 'advent candy_cane fairy_lights fir_garland gift_ribbon glass_bauble gingerbread hot_cocoa knitted_jumper snowman snow_globe christmas santa reindeer nativity mistletoe stocking elf nutcracker santa reindeer xmas',
    winter: '=Winter festivities snow icerink frozen ice_paths platformer_ice frosted ski ice_skat igloo penguin winter santa penguins reindeer nordic weather_snow',
    'new year': 'foil_balloon sparkler champagne fireworks new_year countdown lunar_lantern fireworks',
    easter: 'painted_eggs easter chicks eggs_nest chicken_nest chicken_hatching',
    halloween: 'pumpkin haunted zombie graveyard creepy tentacles_summon pixel_farm_pumpkins witch halloween bat_ candy_bucket scarecrow',
    birthday: 'birthday party cake pride_balloon foil_balloon balloon_live pinata streamers cupcakes',
    valentine: 'valentine heart love romcom kiss romance rose_ dreamvillage_lovers',
    wedding: 'wedding invitation bouquet rings_ bride',
    carnival: 'carnival circus festival_ferris pinata samba',
    diwali: 'festival_lamps colour_powder diya rangoli diwali',
    ramadan: 'crescent_moon lantern_ramadan carpet_prayer mosque ramadan',
    hanukkah: 'menorah dreidel hanukkah',
    'lunar new year': 'lunar_lantern red_envelope lion_dance kung_fu_dragon lunar_year',
    'mothers day': 'flower_bouquet mothers breakfast_tray for_mum', 'fathers day': 'shirt_and_tie fathers tool_belt barbecue for_dad',
    graduation: 'graduation school_notebook', baby: 'baby stork rattle pram', pride: 'rainbow_flag pride',
    thanksgiving: 'harvest thanksgiving turkey_ cornucopia', 'st patricks day': 'st_patrick lucky_clover leprechaun shamrock',
    'day of the dead': 'sugar_skull papel_picado marigold', midsummer: 'midsummer',
    // Seasons and weather
    spring: 'cherry_blossom meadow tulip spring painted_eggs butterfly blossom', summer: 'beach summer ice_lollies seaside sunflower hammock camp_fire surf pool_ sandcastle lemonade',
    autumn: 'autumn harvest leaves pumpkin mushroom scarecrow acorn', rain: 'rain umbrella storm', night: 'night moon stars dark midnight fireworks', weather: 'storm lightning rain snow rainbow wind tornado sun_ cloud weather',
    // Living things
    animals: 'cat dog puppy pet lizard ant ape cobra tiger dragon peacock elephant crows jaguar llama bull leopard zebra koi fish birds goat bee cows pigs sheep chicks horses chicken monkey snake magpie raccoon seagull parrot whale ducks dinosaurs jellyfish lion penguin owl fox bear bunny rabbit hamster turtle frog shark crab octopus horse hedgehog dolphin flamingo panda sloth reindeer dachshund aquarium butterfly eagle bat_ dogs penguins under_sea octopus toucan scarab chick',
    cats: 'cat code_cat pet_clip', dogs: 'dog puppy dachshund dogs', birds: 'birds birdtracks crows peacock parrot seagull magpie chicken owl flamingo penguin eagle ducks chicks penguins toucan stork', sea: 'sea ocean wave koi fish submarine shark octopus whale beach boats ship pier aquarium deep turtle dolphin lighthouse mermaid surf crab sail anchor under_sea lemon_coast wave_promenade',
    dinosaurs: 'dinosaurs', unicorns: 'unicorn', dragons: 'dragon', flowers: 'flower tulip sunflower blossom rose_ bouquet meadow garden lotus marigold daisy', nature: '=Nature forest jungle meadow garden leaves tree mountain canyon desert gardening jungle_river',
    // Places
    japan: 'japanese ukiyo manga kawaii koi cherry_blossom karaoke noodle nixie_kanji kanji sushi samurai', china: 'lunar seal_red kung_fu', india: 'bollywood indus festival_lamps colour_powder rangoli', mexico: 'papel_picado pinata sugar_skull talavera aztec maya marigold mariachi',
    greece: 'greek', netherlands: 'dutch delft de_stijl', belgium: 'belgian', france: 'paris art_nouveau', scotland: 'tartan', egypt: 'papyrus egypt hieratic pyramid', italy: 'pompeii pizza roman gondola espresso italian', africa: 'benin safari kente', norway: 'subtitled_fjord norse viking nordic', brazil: 'samba brazil brazilian', spain: 'flamenco spanish', usa: 'western diner number_plate',
    // Themes
    food: '=Food frites waffle chocolate bakery cheese cupcakes noodle coffee cake popcorn omelette sushi burger espresso cookie candy pie berries market lemonade cocktail barbecue breakfast drinks turkey doughnuts dates_ vegetables baker_ pie_', drinks: 'coffee cocoa beer champagne wine cocktail espresso cafe teapot lemonade paper_cup drinks beer mug_',
    space: '=Space space galaxy solar_system moon rocket constellation mission_patch cockpit alien crop_circle', aliens: 'alien saucer crop_circle ufo', robots: 'robot rover', cars: 'racing racer taxi highway number_plate motorway car_ buggy sports_car campervan wagon', trains: 'train metro station_tiles funicular tram',
    aircraft: 'aircraft airplane jet cockpit airfield airship hot_air', boats: 'boat ship sail submarine gondola canal', bicycles: 'bicycle cycling', transport: 'train taxi bicycle airplane ship boat tram bus_ motorway racing scooter gondola longship sledge',
    sport: 'football stadium team_jersey ten_pins dartboard billiard racing_number basketball tennis cycling golf boxing hockey baseball chess surf skateboard climbing gym yoga swimming_lane sports bicycle for_dad_fishing', football: 'football stadium team_jersey', games: '=8-bit games =Games of thought =Role playing =Games and everyday things pinball slot_machine dice versus dungeon mine_field card_cascade pipe_maze',
    pixels: '=8-bit games pixel dungeon_pixels mine_field ascii 8bit', fantasy: '=Role playing dragon castle unicorn magic potion space_opera_queen wizard fairy mermaid', pirates: 'pirate treasure', knights: 'knights castle', cowboys: 'western cowboy wanted', superheroes: 'hero_', detective: 'detective spy noir heist',
    music: '=Music scenes vinyl guitar mixtape equaliser karaoke musical piano fiddle bagpipes patio_guitar harp', film: '=Film poster genres =Nouvelle vague and art house film clapper popcorn silent', comics: '=Belgian and French comics =Comics and funny comic manga pop_panels', funny: '=Comics and funny silly rubber_hose', horror: '=Horror haunted', art: '=Art movements =Artists\' manners', children: '=Children toy crayon finger_paint kawaii baby santa easter baby',
    history: '=Civilisations cave papyrus clay greek_vase knights norse codex pompeii illuminated egyptian longship arena', religion: 'menorah advent crescent nativity temple stained_glass zen hanukkah ramadan diwali egyptian', science: '=Physics and science chem equations periodic microscope telescope', maths: '=Mathematics equations slide_rule', computers: '=Old computers =AI =Nerd things retro_window blue_terminal floppy keyboard printout punch_card', ai: '=AI', electronics: 'resistor schematic circuit oscilloscope breadboard multimeter solder nixie server_rack', tools: '=Workbench construction tape_measure measuring gauge tool_', school: 'school chalk equations graduation blackboard', office: 'spreadsheet office desk label printout post_it', social: '=Social video', work: 'office construction chef barber firefighter doctor jobs',
    // Looks
    nixie: 'nixie filament lightbulb', neon: 'neon hologram synth', segments: 'seg7 seg14 seg_rings', led: 'led dots', retro: '=Eras retro split_flap crt synth pixel test_card tape', minimal: 'flat_pen soft_line hairline minimal swiss one_line digits_simplest dosis thin concrete', elegant: 'fashion hairline gold marble champagne wedding deco art_nouveau roman', lettering: '=Typography', light: 'neon lamp candle lantern bulb sparkler fairy_lights lights fireworks diwali lanterns nine_candles', patterns: 'carpet tartan tiles mosaic op_ quilt lace papel zebra leopard stripes', cute: 'kawaii plush unicorn cat puppy bunny penguin chicks hamster sock_puppets crayon baby dogs penguins easter baby', calm: 'zen meadow water soft lake pond snow moon hammock lotus yoga nap_ polar', plants: 'cactus leaves jungle bamboo monstera bonsai succulent garden forest gardening shamrocks sunflower',
    live: '=Live',
};
const SAME = { watercolour: 'watercolor', 'cross stitch': 'embroidery', risograph: 'riso print', 'video tape': 'vhs', 'old film': 'noir', felt: 'fabric', clay: 'plasticine', 'comic print': 'ben day', christmas: 'xmas noel', 'new year': 'nye', pride: 'lgbt rainbow', football: 'soccer', film: 'movie cinema', music: 'song', computers: 'pc nerd geek', maths: 'math', sea: 'ocean', autumn: 'fall', aircraft: 'plane', children: 'kids', valentine: 'love', funny: 'humour', transport: 'vehicle', aliens: 'ufo', pixels: '8-bit 8bit', science: 'geek', games: 'gaming' };

const parsed = Object.entries(RULES).map(([tag, rule]) => ({ tag, rule, words: [], cats: new Set() }));

// As repack.js does it, so that _4bpp fits in the 25 characters that a name can have
function shorten(name, max) {
    const parts = name.split(/([_\-. ]+)/);
    while (parts.join('').length > max) {
        let longest = 0;
        for (let i = 0; i < parts.length; i += 2) if (parts[i].length > parts[longest].length) longest = i;
        parts[longest] = parts[longest].slice(0, -1);
    }
    return parts.join('');
}

// Categories that the rules know, but that may have no faces left
const EMPTY = ['8-bit games', 'AI', 'Animals', 'Art movements', "Artists' manners", 'Belgian and French comics', 'Children', 'Christmas and winter', 'Civilisations', 'Comics and funny', 'Countries', 'Eras', 'Everyday life', 'Feasts and special days', 'Film poster genres', 'Food', 'Games and everyday things', 'Games of thought', 'Horror', 'Materials', 'Mathematics', 'Music scenes', 'Nature', 'Nerd things', 'Nouvelle vague and art house', 'Occasions', 'Old computers', 'Physics and science', 'Popular culture', 'Role playing', 'Social video', 'Space', 'Sport', 'Travel', 'Typography', 'Winter festivities', 'Workbench', 'Classics', 'Live', 'By others'];

export function tagsOf(name, category, categories) {
    const tags = [];
    for (const p of parsed) {
        if (!p.done) {
            let rest = p.rule;
            // A category can have spaces: match the longest known name
            for (const c of [...new Set([...categories, ...EMPTY])].sort((a, b) => b.length - a.length)) if (rest.includes('=' + c)) { p.cats.add(c); rest = rest.replace('=' + c, ' '); }
            if (rest.includes('=')) throw new Error(`Unknown category in the rule for ${p.tag}: ${rest}`);
            p.words = rest.split(/\s+/).filter(Boolean);
            p.done = true;
        }
        const n = '_' + name.toLowerCase().replace(/-/g, '_') + '_';
        if (p.cats.has(category) || p.words.some((w) => n.includes('_' + w + (w.length < 4 && !w.endsWith('_') ? '_' : '')))) tags.push(p.tag);
    }
    return tags;
}

// What a face is made of: designs/media.js
const MATERIAL = { oil: 'oil paint', gouache: 'gouache', watercolor: 'watercolour', pastel: 'pastel', airbrush: 'airbrush', pencil: 'pencil', ink: 'pen and ink', engraving: 'engraving', woodcut: 'woodcut', riso: 'risograph', comic: 'comic print', papercut: 'paper cut', clay: 'clay', felt: 'felt', embroidery: 'embroidery', crossstitch: 'cross stitch', mosaic: 'mosaic', glass: 'stained glass', film: 'old film', vhs: 'video tape' };
function materials() {
    const read = (f) => fs.readFileSync(path.join(here, 'designs', f), 'utf8'), of = new Map(), kinds = {};
    for (const l of read('media.js').match(/fromEntries\(`\n([\s\S]*?)\n`/)[1].split('\n')) { const [base, ...five] = l.split(' '); kinds[base] = five; }
    for (const f of fs.readdirSync(path.join(here, 'designs')).filter((n) => /^ideas-\d+\.js$/.test(n))) for (const [, base, takes] of read(f).matchAll(/^    ([a-z0-9_]+): \['([a-z0-9_ ]+)'/gm)) takes.split(' ').forEach((take, i) => { const k = (kinds[base] || [])[i]; if (k && k !== '-') of.set(`${base}_${take}`, MATERIAL[k.split(':')[0]]); });
    return of;
}

// The colours a face is mostly made of, by the share of its lit pixels
function coloursOf(file) {
    const im = decode(readTarGz(fs.readFileSync(file)).find((x) => x.name === '3.bmp').data), count = {}, W = im.width;
    let all = 0, lit = 0, bright = 0;
    for (let i = 0; i < im.rgb.length; i += 21) {
        const [r, g, b] = [im.rgb[i], im.rgb[i + 1], im.rgb[i + 2]], max = Math.max(r, g, b), min = Math.min(r, g, b), d = max - min;
        all++;
        bright += max > 150 ? 1 : 0;
        if (max < 60) continue;
        lit++;
        let c;
        if (d < max * 0.22) c = max > 170 ? 'white' : 'grey';
        else {
            let h = max === r ? ((g - b) / d + 6) % 6 : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
            h *= 60;
            c = h < 14 || h >= 345 ? (max > 200 && d < max * 0.55 ? 'pink' : 'red') : h < 42 ? (max < 150 ? 'brown' : 'orange') : h < 68 ? 'yellow' : h < 165 ? 'green' : h < 255 ? 'blue' : h < 290 ? 'purple' : 'pink';
        }
        count[c] = (count[c] || 0) + 1;
    }
    const colours = Object.entries(count).filter(([c, n]) => c !== 'grey' && n > lit * 0.28).sort((a, b) => b[1] - a[1]).slice(0, 2).map(([c]) => c);
    return [...colours, ...(Object.values(count).filter((n) => n > lit * 0.12).length > 4 ? ['colourful'] : []), bright > all * 0.6 ? 'light background' : lit < all * 0.35 ? 'dark background' : ''].filter(Boolean);
}

// README: "**Category** (n)" and then the names between `backticks`, with ideas as `idea_` take, take
export function readCategories(md) {
    const of = new Map(), author = new Map();
    let category = null, section = '';
    for (const line of md.split(/\r?\n/)) {
        let m;
        if ((m = line.match(/^#+ (.*)/))) { section = m[1]; category = /^Drawn for/.test(section) ? 'Classics' : /^Live faces/.test(section) ? 'Live' : /^By others/.test(section) ? 'By others' : null; continue; }
        if ((m = line.match(/^\*\*(.+?)\*\*( \(\d+\))?$/))) { category = m[1]; continue; }
        if (!category) continue;
        if (category === 'By others') {
            if ((m = line.match(/^\| \[([^\]]+)\]/))) for (const n of line.split('|')[2].matchAll(/`([^`]+)`/g)) { of.set(n[1], category); author.set(n[1], m[1]); }
        } else if (category === 'Live') {
            if ((m = line.match(/^\| `([^`]+)` \|/))) of.set(m[1], category);
        } else if (line.startsWith('`')) {
            for (const part of line.split(' · ')) {
                const takes = part.match(/^`([a-z0-9_]+_)` (.+)$/);
                if (takes) for (const t of takes[2].split(', ')) of.set(takes[1] + t.trim(), category);
                else for (const n of part.matchAll(/`([^`]+)`/g)) of.set(n[1], category);
            }
        }
    }
    return { of, author };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
    if (!fs.existsSync(path.join(root, '8bit'))) throw new Error('clock-faces/8bit is needed: it comes from clock-faces.zip in the releases');
    const { of, author } = readCategories(fs.readFileSync(path.join(root, 'README.md'), 'utf8')), categories = new Set(of.values()), faces = [], problems = [], madeOf = materials();
    const list = (d) => fs.readdirSync(path.join(root, d)).filter((f) => f.endsWith('.tar.gz')).map((f) => f.slice(0, -7));
    const small = new Set(list('4bit')), files = [...list('8bit').map((n) => [n, '8bit']), ...list('live').map((n) => [n, 'live'])];
    for (const [name, dir] of files) {
        const category = of.get(name);
        if (!category) { problems.push(`${name} isn't in the README`); continue; }
        const face = { name, category, tags: [...tagsOf(name, category, categories), ...(madeOf.has(name) ? [madeOf.get(name)] : []), ...coloursOf(path.join(root, dir, name + '.tar.gz'))], files: {} };
        if (!face.tags.length) face.tags.push('plain');
        if (author.has(name)) face.author = author.get(name);
        face.files[dir] = `${dir}/${name}.tar.gz`;
        const four = shorten(name, 20) + '_4bpp';
        if (dir === '8bit') { if (small.delete(four)) { face.files['4bit'] = `4bit/${four}.tar.gz`; if (fs.existsSync(path.join(root, '4bit-xz', four + '.tar.xz'))) face.files['4bit-xz'] = `4bit-xz/${four}.tar.xz`; } else problems.push(`${name} has no 4-bit version`); }
        faces.push(face);
        of.delete(name);
    }
    problems.push(...[...of.keys()].map((n) => `${n} is in the README only`), ...[...small].map((n) => `4bit/${n} has no 8-bit version`));
    faces.sort((a, b) => a.name.localeCompare(b.name));
    const used = {};
    for (const f of faces) for (const t of f.tags) used[t] = (used[t] || 0) + 1;
    fs.writeFileSync(path.join(root, 'faces.json'), `{"version":1,"same":${JSON.stringify(SAME)},"looks":${JSON.stringify(Object.keys(used).filter((t) => !(t in RULES)))},"faces":[\n${faces.map((f) => JSON.stringify(f)).join(',\n')}\n]}\n`);
    console.log(`${faces.length} faces, ${categories.size} categories, ${Object.keys(used).length} tags; ${faces.filter((f) => !f.tags.some((t) => t in RULES)).length} without a subject tag`);
    if (process.argv.includes('--tags')) console.log(Object.keys(RULES).map((t) => `${t} ${used[t] || 0}`).sort((a, b) => a.match(/\d+$/)[0] - b.match(/\d+$/)[0]).join(', '), '\n', Object.entries(used).filter(([t]) => !(t in RULES)));
    for (const p of problems.slice(0, 40)) console.log('!', p);
    if (process.argv.includes('--untagged')) console.log(faces.filter((f) => !f.tags.some((t) => t in RULES)).map((f) => f.name).join(' '));
}
