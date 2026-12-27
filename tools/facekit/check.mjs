#!/usr/bin/env node
// Looks for faces that are hard to read, or too much like another: node check.mjs dir_or_set ... [--against dir]
//
// Readable: how much of a digit's own shape there is in its pictures (what differs from the average of all ten),
// and how far apart the two most alike digits are, at a quarter of the size: what's left from across the room.
// Alike: the digits 2 and 8 of both faces as small pictures, by colour and by edges. 0 is the same picture.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { readTarGz } = require('../repack-bpp/lib/tar'), { decode } = require('../repack-bpp/lib/bmp');

const args = process.argv.slice(2), k = args.indexOf('--against'), against = k >= 0 ? args.splice(k, 2)[1] : null;
const sets = (p) => fs.statSync(p).isDirectory() ? fs.readdirSync(p).filter((f) => f.endsWith('.tar.gz')).map((f) => path.join(p, f)) : [p];
const GW = 34, GH = 60;

// A picture as GW x GH linear-ish RGB, centred on the display
function small(set, name) {
    const f = set.find((x) => x.name === name + '.bmp'), out = new Float32Array(GW * GH * 3);
    if (!f) return out;
    const im = decode(f.data), ox = (135 - im.width) >> 1, oy = (240 - im.height) >> 1, n = new Uint16Array(GW * GH);
    for (let y = 0; y < 240; y++) for (let x = 0; x < 135; x++) {
        const g = Math.min(y >> 2, GH - 1) * GW + Math.min(x >> 2, GW - 1), u = x - ox, v = y - oy;
        n[g]++;
        if (u >= 0 && v >= 0 && u < im.width && v < im.height) for (let c = 0; c < 3; c++) out[g * 3 + c] += im.rgb[(v * im.width + u) * 3 + c];
    }
    return out.map((v, i) => v / n[(i / 3) | 0]);
}
const far = (a, b) => { let s = 0; for (let i = 0; i < a.length; i++) s += (a[i] - b[i]) ** 2; return Math.sqrt(s / a.length); };
const edges = (a) => { const e = new Float32Array(GW * GH); for (let y = 1; y < GH - 1; y++) for (let x = 1; x < GW - 1; x++) { const l = (i, j) => { const o = ((y + j) * GW + x + i) * 3; return a[o] * 0.3 + a[o + 1] * 0.59 + a[o + 2] * 0.11; }; e[y * GW + x] = Math.hypot(l(1, 0) - l(-1, 0), l(0, 1) - l(0, -1)); } return e; };
const print = (file) => { const set = readTarGz(fs.readFileSync(file)); return ['2', '8'].map((n) => { const p = small(set, n); return { p, e: edges(p) }; }); };

const others = against ? sets(against).map((f) => ({ name: path.basename(f, '.tar.gz'), print: print(f) })) : [];
for (const file of args.flatMap(sets)) {
    const name = path.basename(file, '.tar.gz'), set = readTarGz(fs.readFileSync(file)), ten = [...'0123456789'].map((n) => small(set, n));
    const mean = ten[0].map((v, i) => ten.reduce((s, t) => s + t[i], 0) / 10), own = Math.min(...ten.map((t) => far(t, mean)));
    let close = [1e9];
    for (let i = 0; i < 10; i++) for (let j = 0; j < i; j++) { const d = far(ten[i], ten[j]); if (d < close[0]) close = [d, j, i]; }
    const me = print(file), like = others.filter((o) => o.name !== name).map((o) => [me.reduce((s, m, i) => s + far(m.p, o.print[i].p) + far(m.e, o.print[i].e) * 0.7, 0) / 2, o.name]).sort((a, b) => a[0] - b[0]).slice(0, 2);
    const bad = [own < 14 && 'HARD TO READ', close[0] < 16 && 'CONFUSABLE', like[0] && like[0][0] < 24 && 'ALIKE'].filter(Boolean).join(', ');
    console.log(`${name.padEnd(24)} own shape ${own.toFixed(0).padStart(3)}  closest ${close[1]}-${close[2]} ${close[0].toFixed(0).padStart(3)}  ${like.map(([d, n]) => `${n} ${d.toFixed(0)}`).join(', ')}  ${bad}`);
}
