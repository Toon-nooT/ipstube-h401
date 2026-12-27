#!/usr/bin/env node
// An animation of the live face for the docs: node live-gif.mjs out.gif [style] [hhmmss] [seconds] [pixels between the displays]
// All six displays from hh:mm:ss, each frame as the clock draws it, at half size.
import fs from 'node:fs';
import { LiveFace } from '../../simulator/public/live.js';
const wasm = fs.readFileSync(new URL('../../simulator/public/live.wasm', import.meta.url));
const [out, style = 'aurora', start = '195655', seconds = '8', apart = '5'] = process.argv.slice(2);
const x = (await LiveFace.load(wasm, style, 99)).wasm;
const HALF_W = 67, HALF_H = 120, GAP = +apart, W = 6 * (HALF_W + GAP) + GAP, EDGE = 5, H = HALF_H + 2 * EDGE;
let t = +start.slice(0, 2) * 3600 + +start.slice(2, 4) * 60 + +start.slice(4);
const show = () => { const p = (n) => String(n).padStart(2, '0'); [...(p(Math.floor(t / 3600) % 24) + p(Math.floor(t / 60) % 60) + p(t % 60))].forEach((c, d) => x.set_glyph(d, c.charCodeAt(0))); };
show();
for (let i = 0; i < 100; i++) { x.step(); for (let d = 0; d < 6; d++) x.render(d, 240); }
const frames = [];
for (let i = 0; i < seconds * 25; i++) {
    if (i % 25 === 0) { t++; show(); }
    x.step();
    for (let d = i & 1; d < 6; d += 2) x.render(d, 240);
    if (i % 2) {
        const f = new Uint16Array(W * H).fill(0x2104);
        for (let d = 0; d < 6; d++) { const p = new Uint8Array(x.memory.buffer, x.picture(d), 135 * 480); for (let y = 0; y < HALF_H; y++) for (let c = 0; c < HALF_W; c++) { const at = (i, j) => { const o = ((y * 2 + j) * 135 + c * 2 + i) * 2; return p[o] << 8 | p[o + 1]; }, four = [at(0, 0), at(1, 0), at(0, 1), at(1, 1)], mean = (shift, mask) => four.reduce((n, v) => n + (v >> shift & mask), 0) >> 2; f[(y + EDGE) * W + GAP + d * (HALF_W + GAP) + c] = mean(11, 31) << 11 | mean(5, 63) << 5 | mean(0, 31); } }
        frames.push(f);
    }
}
// A palette of the most used colours; the others take the nearest
const count = new Map(); for (const f of frames) for (const v of f) count.set(v, (count.get(v) || 0) + 1);
const pal = [...count].sort((a, b) => b[1] - a[1]).slice(0, 128).map((e) => e[0]), rgb = (v) => [(v >> 11) << 3, (v >> 5 & 63) << 2, (v & 31) << 3], index = new Map();
for (const v of count.keys()) { const a = rgb(v); let best = 0, bd = 1e9; pal.forEach((q, i) => { const b = rgb(q), e = (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2; if (e < bd) { bd = e; best = i; } }); index.set(v, best); }
const bytes = [...Buffer.from('GIF89a'), W & 255, W >> 8, H & 255, H >> 8, 0xf6, 0, 0]; for (let i = 0; i < 128; i++) bytes.push(...rgb(pal[i] ?? 0)); bytes.push(0x21, 0xff, 11, ...Buffer.from('NETSCAPE2.0'), 3, 1, 0, 0, 0);
const parts = [Buffer.from(bytes)];
for (const f of frames) {
    const head = [0x21, 0xf9, 4, 4, 8, 0, 0, 0, 0x2c, 0, 0, 0, 0, W & 255, W >> 8, H & 255, H >> 8, 0, 7], data = []; let acc = 0, n = 0, size = 8, next = 130, dict = new Map(); const put = (c) => { acc |= c << n; n += size; while (n >= 8) { data.push(acc & 255); acc >>>= 8; n -= 8; } };
    put(128); let cur = index.get(f[0]);
    for (let i = 1; i < f.length; i++) { const k = index.get(f[i]), key = cur * 256 + k; if (dict.has(key)) { cur = dict.get(key); continue; } put(cur); if (next < 4096) { dict.set(key, next++); if (next - 1 === 1 << size && size < 12) size++; } else { put(128); dict = new Map(); next = 130; size = 8; } cur = k; }
    put(cur); put(129); if (n > 0) data.push(acc & 255);
    const b = []; for (let i = 0; i < data.length; i += 255) { const s = data.slice(i, i + 255); b.push(s.length, ...s); } parts.push(Buffer.from(head), Buffer.from(b), Buffer.from([0]));
}
parts.push(Buffer.from([0x3b])); fs.writeFileSync(out, Buffer.concat(parts)); console.log(out, frames.length, 'frames', (fs.statSync(out).size / 1024).toFixed(0), 'KB');
