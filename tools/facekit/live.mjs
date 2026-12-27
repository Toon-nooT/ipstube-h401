#!/usr/bin/env node
// Builds the archives of the live clock faces: live.txt, which tells the fork's firmware which style to draw
// the digits in, and stills for everything that doesn't draw them (stock firmware, the previews on the Files
// page). The stills come from the firmware's own code, compiled to simulator/public/live.wasm by simulator/live/build.mjs.
// They are 64 x 114 at 4 bits per pixel, so each takes one 4 KB block of the clock's flash.
//
//   node live.mjs [--out dir] [style ...]
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { packSet, previewPng, NAMES, W, H } from './lib/pack.mjs';
import { LiveFace } from '../../simulator/public/live.js';

const require = createRequire(import.meta.url);
const { encodePalette, firmwareDecode } = require('../repack-bpp/lib/bmp');
const { quantize } = require('../repack-bpp/lib/quantize');
const here = path.dirname(fileURLToPath(import.meta.url));
let out = path.join(here, 'out');
const styles = [];
for (let i = 2; i < process.argv.length; i++) {
    if (process.argv[i] === '--out') out = process.argv[++i];
    else styles.push(process.argv[i]);
}
if (!styles.length) styles.push('aurora', 'fire', 'stars', 'rain', 'lightning', 'sand', 'lava', 'mercury', 'goo', 'flip', 'code', 'ferro', 'supercomputer', 'balloon', 'nixie', 'nixie_bare', 'terminal', 'sandglass', 'shoal', 'blackhole', 'cat', 'zen', 'pinart', 'blockfall', 'paint', 'skyline', 'jelly', 'ufo', 'snowdrift', 'birdtracks', 'snowplough', 'frostwipe', 'icerink', 'snowballs', 'inkdrop', 'brushstroke', 'mobile', 'stringart', 'stainedsun', 'swiss', 'marbles', 'embroidery', 'ants', 'laundry', 'toaster', 'painter', 'sparks', 'plasma', 'eclipse', 'fairylights', 'filament', 'ripples', 'scope', 'lanterns', 'haunt', 'ridges', 'neonrain', 'snowglobe', 'stillwater', 'waterworm', 'overgrown', 'sahara', 'slime', 'fourier', 'foam', 'bones', 'eyes', 'cobweb', 'graves', 'kawaii', 'mole', 'kitten', 'ducklings', 'pebbles', 'toilet', 'airdots', 'squiggle', 'megacity', 'fair', 'honeybees', 'delaunay', 'films');
fs.mkdirSync(out, { recursive: true });
const wasm = fs.readFileSync(path.join(here, '..', '..', 'simulator', 'public', 'live.wasm'));

const SW = 64, SH = 114;
function small(picture) {
    const rgba = picture.data || picture, rgb = new Uint8Array(SW * SH * 3);
    for (let y = 0; y < SH; y++) for (let x = 0; x < SW; x++) for (let k = 0; k < 3; k++) {
        let sum = 0, n = 0;
        for (let j = Math.floor(y * H / SH); j < (y + 1) * H / SH && j < H; j++) {
            for (let i = Math.floor(x * W / SW); i < (x + 1) * W / SW && i < W; i++) { sum += rgba[(j * W + i) * 4 + k]; n++; }
        }
        rgb[(y * SW + x) * 3 + k] = Math.min(255, sum / n * 1.15);
    }
    return { width: SW, height: SH, rgb };
}

for (const style of styles) {
    const files = [];
    for (const [i, name] of NAMES.entries()) {
        // Each as it looks on another display, after five seconds: what's behind them differs
        const f = await LiveFace.load(wasm, style, 2026 + i);
        if (!f) throw new Error(`no style called ${style}`);
        f.set(i % 6, name);
        for (let n = 0; n < 125; n++) f.wasm.step();
        f.wasm.render(i % 6, H);
        const { palette, indices } = quantize(small(f.picture(i % 6)), { colors: 16, method: 'smooth', dither: 'none', blackLevel: 6 });
        const data = encodePalette(SW, SH, indices, palette, 4);
        const fw = firmwareDecode(data);
        if (!fw.ok || data.length > 4096) throw new Error(`${name}: ${fw.reason || data.length + ' bytes'}`);
        files.push({ name: name + '.bmp', data });
    }
    const { gz, flash } = packSet([...files, { name: 'live.txt', data: Buffer.from(style + '\n') }]);
    fs.writeFileSync(path.join(out, style + '_live.tar.gz'), gz);
    fs.writeFileSync(path.join(out, style + '_live_all.png'), previewPng(files, NAMES));
    console.log(`${(style + '_live').padEnd(15)} ${(gz.length / 1024).toFixed(0).padStart(3)} KB .tar.gz, ${flash / 1024} KB on the clock`);
}
