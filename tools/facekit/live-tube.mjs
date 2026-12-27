#!/usr/bin/env node
// Writes the glass and metal of the live nixie tubes as firmware/src/LiveTube.h: node live-tube.mjs <that file> [preview.png]
// For each pixel how light it is in a dim room, and how much of the digit's own light it throws back, both in
// 16 steps. The engine lights them: see renderNixie() in LiveClock.cpp.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { openBrowser } from './lib/browser.mjs';

const { encodePng } = createRequire(import.meta.url)('../repack-bpp/lib/png');
const here = path.dirname(fileURLToPath(import.meta.url)), W = 135, H = 240;
const page = await openBrowser([here]);
let maps, bare;
try {
    await page.goto(page.blank);
    maps = await page.eval(`(${draw})()`);
    bare = await page.eval(`(${innards})()`);
} finally { await page.close(); }

// Runs in the page. Two drawings at 4 times the size, in grey: room (light from outside) and neon (what the digit lights).
function draw() {
    const K = 4, W = 135, H = 240, L = 7, R = 128, C = 67.5, TOP = 14, SHOULDER = 74, BASE = 226;
    const make = () => { const m = document.createElement('canvas'); m.width = W * K; m.height = H * K; const c = m.getContext('2d', { willReadFrequently: true }); c.scale(K, K); c.fillStyle = '#000'; c.fillRect(0, 0, W, H); return c; };
    const room = make(), neon = make(), g = (v, a = 1) => `rgba(${v},${v},${v},${a})`;
    const glass = (c, d = 0) => { c.beginPath(); c.moveTo(L + d, BASE + 4); c.lineTo(L + d, SHOULDER); c.bezierCurveTo(L + d, 38, 34, TOP + d, 58, TOP - 1 + d); c.bezierCurveTo(62, TOP - 2 + d, 63, 5 + d, C, 4 + d); c.bezierCurveTo(72, 5 + d, 73, TOP - 2 + d, 77, TOP - 1 + d); c.bezierCurveTo(101, TOP + d, R - d, 38, R - d, SHOULDER); c.lineTo(R - d, BASE + 4); c.closePath(); };
    const inside = (c, f) => { c.save(); glass(c); c.clip(); f(); c.restore(); };
    const soft = (c, px, f) => { c.save(); c.filter = `blur(${px * K}px)`; f(); c.restore(); };
    const across = (c, x0, x1, ...s) => { const q = c.createLinearGradient(x0, 0, x1, 0); s.forEach(([t, v, a]) => q.addColorStop(t, g(v, a))); return q; };
    const down = (c, y0, y1, ...s) => { const q = c.createLinearGradient(0, y0, 0, y1); s.forEach(([t, v, a]) => q.addColorStop(t, g(v, a))); return q; };

    // Air and glass: a little haze, much lighter where the glass is seen edge-on
    inside(room, () => {
        room.fillStyle = across(room, L, R, [0, 58], [0.03, 34], [0.09, 15], [0.22, 8], [0.5, 6], [0.78, 8], [0.92, 14], [0.975, 30], [1, 50]); room.fillRect(0, 0, W, H);
        room.fillStyle = down(room, TOP, 80, [0, 40, 0.8], [0.35, 18, 0.5], [1, 0, 0]); room.fillRect(0, 0, W, 80);
    });
    inside(neon, () => {
        neon.fillStyle = across(neon, L, R, [0, 70], [0.025, 200], [0.05, 96], [0.1, 44], [0.2, 26], [0.5, 22], [0.8, 26], [0.9, 44], [0.95, 96], [0.975, 200], [1, 70]); neon.fillRect(0, 0, W, H);
        // The getter: a silvery mirror inside the dome
        soft(neon, 4, () => { neon.fillStyle = g(110, 0.8); neon.beginPath(); neon.ellipse(C, 29, 34, 10, 0, 0, 7); neon.fill(); });
    });
    inside(room, () => { soft(room, 5, () => { room.fillStyle = g(46, 0.85); room.beginPath(); room.ellipse(C, 27, 36, 10, 0, 0, 7); room.fill(); }); soft(room, 1.6, () => { room.fillStyle = g(120, 0.55); room.beginPath(); room.ellipse(C - 13, 24, 13, 2.6, -0.16, 0, 7); room.fill(); }); });

    // The two rods that hold the stack, with spacers of ceramic above and below
    for (const [x, s] of [[20.5, 1], [114.5, -1]]) {
        room.fillStyle = across(room, x - 2, x + 2, [0, 10], [0.3, 74], [0.45, 96], [0.7, 34], [1, 8]); room.fillRect(x - 2, 43, 4, BASE - 43);
        neon.fillStyle = s > 0 ? across(neon, x - 2, x + 2, [0, 20], [0.5, 90], [0.82, 235], [1, 120]) : across(neon, x - 2, x + 2, [0, 120], [0.18, 235], [0.5, 90], [1, 20]); neon.fillRect(x - 2, 43, 4, BASE - 43);
    }
    for (const [y, up] of [[41, 1], [220, -1]]) {
        const plate = (c, top, side, edge) => { c.fillStyle = side; c.beginPath(); c.ellipse(C, y + 3.4, 51, 5, 0, 0, Math.PI); c.lineTo(C - 51, y); c.lineTo(C + 51, y); c.fill(); c.fillRect(C - 51, y, 102, 3.4); c.fillStyle = top; c.beginPath(); c.ellipse(C, y, 51, 5, 0, 0, 7); c.fill(); c.strokeStyle = edge; c.lineWidth = 0.6; c.stroke(); };
        plate(room, across(room, 16, 119, [0, 22], [0.25, 62], [0.5, 40], [1, 20]), across(room, 16, 119, [0, 14], [0.22, 58], [0.5, 30], [1, 12]), g(70, 0.8));
        plate(neon, up > 0 ? g(46) : down(neon, y - 5, y + 5, [0, 150], [1, 235]), up > 0 ? down(neon, y, y + 8, [0, 120], [1, 240]) : g(120), g(200, 0.7));
        for (const x of [20.5, 42, 67.5, 93, 114.5]) { room.fillStyle = g(8); room.beginPath(); room.ellipse(x, y, 2.4, 1.1, 0, 0, 7); room.fill(); neon.fillStyle = g(20); neon.beginPath(); neon.ellipse(x, y, 2.4, 1.1, 0, 0, 7); neon.fill(); }
    }
    // Leads from the stack down through the foot
    for (let i = 0; i < 9; i++) { const x = 28 + i * 9.9; room.fillStyle = g(46); room.fillRect(x, 223, 0.8, 6); neon.fillStyle = g(150); neon.fillRect(x, 223, 0.9, 6); }

    // Reflections on the outside of the glass: a tall window on the left with a bar across it, its echo on the right
    const pane = (a, b, y0, y1, bend) => { room.beginPath(); room.moveTo(a, y1); room.lineTo(a, y0 + bend); room.quadraticCurveTo(a + 1, y0 + bend * 0.3, a + bend * 0.55, y0); room.lineTo(b + bend * 0.62, y0 + 2); room.quadraticCurveTo(b + 1, y0 + bend * 0.5, b, y0 + bend + 4); room.lineTo(b, y1); room.closePath(); room.fill(); };
    room.globalCompositeOperation = 'lighter';
    inside(room, () => {
        soft(room, 0.55, () => { room.fillStyle = down(room, 34, 122, [0, 150, 0.75], [0.4, 128, 0.62], [1, 84, 0.42]); pane(13, 20.5, 36, 114, 26); room.fillStyle = down(room, 118, 200, [0, 84, 0.42], [1, 30, 0.1]); room.fillRect(13, 118, 7.5, 80); });
        soft(room, 0.7, () => { room.fillStyle = down(room, 60, 190, [0, 84, 0.45], [0.6, 56, 0.3], [1, 10, 0]); room.fillRect(119, 62, 2.6, 128); });
        soft(room, 3, () => { room.fillStyle = down(room, 50, 200, [0, 60, 0.24], [1, 20, 0]); room.fillRect(22, 52, 13, 140); });
    });
    room.globalCompositeOperation = 'source-over';
    // The edge of the glass, and the tip where it was sealed
    for (const [c, v, w] of [[room, 118, 0.8], [neon, 190, 0.9]]) { glass(c, 0.5); c.strokeStyle = g(v, 0.8); c.lineWidth = w; c.stroke(); }
    soft(room, 0.5, () => { room.fillStyle = g(210, 0.9); room.beginPath(); room.ellipse(C - 1.8, 8.4, 1.1, 2.2, 0.3, 0, 7); room.fill(); });

    // The collar it stands in: turned metal
    const collar = (c, y, h, s) => { c.fillStyle = across(c, 1, 134, ...s); c.fillRect(1, y, 133, h); };
    const metal = (k) => [[0, 4 * k], [0.07, 20 * k], [0.15, 96 * k], [0.2, 130 * k], [0.27, 48 * k], [0.5, 24 * k], [0.78, 34 * k], [0.87, 66 * k], [0.94, 18 * k], [1, 3 * k]];
    collar(room, 228, 12, metal(0.8)); collar(room, 228, 1.6, metal(1.5)); collar(room, 229.8, 0.8, metal(0.15)); collar(room, 235, 0.9, metal(0.12)); collar(room, 236, 1, metal(1.2));
    collar(neon, 228, 12, [[0, 6], [0.2, 26], [0.5, 46], [0.8, 26], [1, 6]]); collar(neon, 227.6, 2, [[0, 30], [0.2, 130], [0.5, 230], [0.8, 130], [1, 30]]); collar(neon, 236, 1, [[0, 6], [0.5, 90], [1, 6]]);

    const small = (c) => { const d = c.getImageData(0, 0, W * K, H * K).data, out = []; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let s = 0; for (let j = 0; j < K; j++) for (let i = 0; i < K; i++) s += d[((y * K + j) * W * K + x * K + i) * 4]; out.push(s / K / K); } return out; };
    return [small(room), small(neon)];
}

// What's in the tube, without its glass, up to the edges of the display. Only the left half is kept: the right
// one is its mirror image.
function innards() {
    const K = 4, W = 135, H = 240, C = 67.5;
    const make = () => { const m = document.createElement('canvas'); m.width = W * K; m.height = H * K; const c = m.getContext('2d', { willReadFrequently: true }); c.scale(K, K); c.fillStyle = '#000'; c.fillRect(0, 0, W, H); return c; };
    const room = make(), neon = make(), g = (v, a = 1) => `rgba(${v},${v},${v},${a})`, both = (f) => { f(room, 0); f(neon, 1); };
    const grad = (c, x0, y0, x1, y1, ...s) => { const q = c.createLinearGradient(x0, y0, x1, y1); s.forEach(([t, v, a]) => q.addColorStop(t, g(v, a))); return q; };
    const box = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
    const soft = (c, px, f) => { c.save(); c.filter = `blur(${px * K}px)`; f(); c.restore(); };
    let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;

    // The shield behind the digits: pressed metal, dished, with rows of holes
    room.fillStyle = grad(room, 0, 0, 0, H, [0, 34], [0.3, 22], [0.7, 14], [1, 20]); room.fillRect(0, 0, W, H);
    neon.fillStyle = grad(neon, 0, 0, C, 0, [0, 84], [0.12, 70], [0.4, 52], [1, 46]); neon.fillRect(0, 0, C, H); neon.fillStyle = grad(neon, C, 0, W, 0, [0, 46], [0.6, 52], [0.88, 70], [1, 84]); neon.fillRect(C, 0, C, H);
    for (let y = 0; y < H * 2; y++) { const a = rnd() * 0.11; both((c) => { c.fillStyle = rnd() < 0.5 ? g(0, a) : g(150, a * 0.7); c.fillRect(0, y / 2, W, 0.5); }); }    // Brushed
    for (let j = 0; j < 23; j++) for (let i = -8; i <= 8; i++) { const x = C + i * 8.4 + (j & 1 ? 4.2 : 0), y = 44 + j * 8.1; if (y > 222 || Math.abs(x - C) > 53) continue; both((c, n) => { c.fillStyle = g(n ? 7 : 2); c.beginPath(); c.arc(x, y, 2.1, 0, 7); c.fill(); c.strokeStyle = g(n ? 130 : 44, 0.75); c.lineWidth = 0.45; c.beginPath(); c.arc(x, y, 2.25, 0.3, 2.6); c.stroke(); }); }
    soft(room, 7, () => { room.strokeStyle = g(0, 0.75); room.lineWidth = 14; room.strokeRect(9, 34, W - 18, 194); });

    // A sheet of mica above, cloudy and see-through, held by eyelets; a ceramic foot below with the leads
    both((c, n) => {
        c.fillStyle = n ? grad(c, 0, 4, 0, 34, [0, 40], [0.75, 92], [1, 190]) : grad(c, 0, 4, 0, 34, [0, 52], [0.4, 40], [1, 60]); box(c, 8, 4, 119, 28, 7); c.fill();
        c.strokeStyle = g(n ? 170 : 96, 0.7); c.lineWidth = 0.7; c.stroke();
        c.save(); box(c, 8, 4, 119, 28, 7); c.clip(); for (let i = 0; i < 26; i++) { c.fillStyle = g(n ? 150 : 90, 0.09); c.beginPath(); c.ellipse(rnd() * W, 4 + rnd() * 28, 6 + rnd() * 16, 1 + rnd() * 4, rnd() * 3, 0, 7); c.fill(); } c.restore();
        c.fillStyle = n ? grad(c, 0, 221, 0, 240, [0, 235], [0.25, 130], [1, 34]) : grad(c, 0, 221, 0, 240, [0, 112], [0.2, 74], [1, 26]); box(c, 5, 222, 125, 22, 5); c.fill();
        c.strokeStyle = g(n ? 240 : 130, 0.8); c.lineWidth = 0.6; c.beginPath(); c.moveTo(9, 222.3); c.lineTo(126, 222.3); c.stroke();
    });
    for (let i = 0; i < 6; i++) for (const s of [-1, 1]) {        // Leads, bent to their holes
        const x = C + s * (5 + i * 9.6), top = 224;
        both((c, n) => { c.lineCap = 'round'; c.strokeStyle = g(n ? 60 : 12); c.lineWidth = 2.2; c.beginPath(); c.moveTo(x - s * 2, top); c.quadraticCurveTo(x, 225, x, 230); c.stroke(); c.strokeStyle = g(n ? 220 : 120); c.lineWidth = 1; c.beginPath(); c.moveTo(x - s * 2, top); c.quadraticCurveTo(x, 225, x, 230); c.stroke(); c.fillStyle = g(n ? 26 : 6); c.beginPath(); c.ellipse(x, 230.5, 2.1, 1.2, 0, 0, 7); c.fill(); });
    }
    for (const s of [-1, 1]) for (const d of [24, 45]) both((c, n) => { const x = C + s * d; c.fillStyle = g(n ? 190 : 108); c.beginPath(); c.arc(x, 18, 3.2, 0, 7); c.fill(); c.fillStyle = g(n ? 60 : 30); c.beginPath(); c.arc(x + 0.4, 18.4, 2.3, 0, 7); c.fill(); c.fillStyle = g(0); c.beginPath(); c.arc(x, 18, 1.4, 0, 7); c.fill(); });
    // The getter: a ring on a stalk
    both((c, n) => { c.lineWidth = 2.4; c.strokeStyle = g(n ? 120 : 34); c.beginPath(); c.ellipse(C, 16, 9, 6, 0, 0, 7); c.stroke(); c.lineWidth = 1; c.strokeStyle = g(n ? 225 : 132); c.beginPath(); c.ellipse(C, 15.6, 9, 6, 0, 0, 7); c.stroke(); c.beginPath(); c.moveTo(C, 22); c.lineTo(C, 33); c.stroke(); });

    // The frame that carries the mesh, folded from sheet: light on its upper left, the digit's on its inside
    for (const [d, w, r, n] of [[1.2, 5.2, [22, 58, 108], [40, 70, 120]]]) {
        both((c, k) => { const v = k ? n : r; soft(c, 1.6, () => { c.strokeStyle = g(0, 0.85); c.lineWidth = 4; box(c, 9, 37, 117, 183, 10); c.stroke(); }); c.lineWidth = w; c.strokeStyle = g(v[1]); box(c, 5.6, 34, 123.8, 189, 12); c.stroke(); c.lineWidth = 1; c.strokeStyle = g(v[2]); box(c, 5.6 - d, 34 - d, 123.8 + d * 2, 189 + d * 2, 13); c.stroke(); c.lineWidth = 1.2; c.strokeStyle = g(k ? 255 : 26); box(c, 7.9, 36.3, 119.2, 184.4, 10); c.stroke(); });
        for (let i = 0; i < 9; i++) for (const s of [-1, 1]) both((c, k) => { c.fillStyle = g(k ? 40 : 18); c.beginPath(); c.arc(C + s * 61.8, 56 + i * 18.5, 0.8, 0, 7); c.fill(); });      // Where the mesh is welded on
    }
    // Studs through the stack: a washer of ceramic, a nut and the end of the thread
    for (const y of [47, 211]) for (const s of [-1, 1]) {
        const x = C + s * 55, hex = (c, q, t) => { c.beginPath(); for (let i = 0; i < 6; i++) c.lineTo(x + q * Math.cos(t + i * Math.PI / 3), y + q * Math.sin(t + i * Math.PI / 3)); c.closePath(); };
        both((c, n) => {
            soft(c, 1, () => { c.fillStyle = g(0, 0.9); c.beginPath(); c.arc(x + 0.8, y + 1.2, 8, 0, 7); c.fill(); });
            const q = c.createRadialGradient(x - (n ? s * 4 : 2.5), y - (n ? 0 : 3), 1, x, y, 8); q.addColorStop(0, g(n ? 255 : 190)); q.addColorStop(0.7, g(n ? 150 : 122)); q.addColorStop(1, g(n ? 70 : 56)); c.fillStyle = q; c.beginPath(); c.arc(x, y, 7.2, 0, 7); c.fill();
            c.fillStyle = g(n ? 40 : 14, 0.9); hex(c, 5.2, 0.35); c.fill(); c.fillStyle = grad(c, x - 5, y - 5, x + 5, y + 5, [0, n ? 120 : 150], [0.5, n ? 170 : 66], [1, n ? 90 : 28]); hex(c, 4.7, 0.35); c.fill();
            c.fillStyle = g(n ? 60 : 20); c.beginPath(); c.arc(x, y, 2.5, 0, 7); c.fill(); c.fillStyle = grad(c, x - 2, y - 2, x + 2, y + 2, [0, n ? 200 : 170], [1, n ? 80 : 40]); c.beginPath(); c.arc(x, y, 1.9, 0, 7); c.fill();
        });
    }
    const small = (c) => { const d = c.getImageData(0, 0, W * K, H * K).data, out = []; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let s = 0; for (let j = 0; j < K; j++) for (let i = 0; i < K; i++) s += d[((y * K + j) * W * K + x * K + i) * 4]; out.push(s / K / K); } return out; };
    return [small(room), small(neon)];
}

// To 16 steps, closer together in the dark, with what's lost passed on to the pixels after it
const levels = Array.from({ length: 16 }, (v, i) => (i / 15) ** 2 * 255);
function steps(map) {
    const m = Float64Array.from(map), out = new Uint8Array(m.length);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x; let k = 0; for (let n = 1; n < 16; n++) if (Math.abs(levels[n] - m[i]) < Math.abs(levels[k] - m[i])) k = n; out[i] = k; const e = m[i] - levels[k]; if (x < W - 1) m[i + 1] += e * 7 / 16; if (y < H - 1) { if (x) m[i + W - 1] += e * 3 / 16; m[i + W] += e * 5 / 16; if (x < W - 1) m[i + W + 1] += e / 16; } }
    return out;
}
const [room, neon] = maps.map(steps), bytes = Array.from(room, (v, i) => v << 4 | neon[i]);
const HALF = 68, [room2, neon2] = bare.map(steps), half = Array.from({ length: HALF * H }, (v, i) => { const p = (i / HALF | 0) * W + i % HALF; return room2[p] << 4 | neon2[p]; });

// The mesh: hexagons of fine wire on a cylinder, so they get narrower to the sides. How much light it lets through.
const MESH = 14, mesh = [], flat = [], P = 8, Q = 4;
for (const [out, wide] of [[mesh, W], [flat, P]]) for (let y = 0; y < MESH; y++) for (let x = 0; x < wide; x++) {
    let sum = 0;
    for (let j = 0; j < Q; j++) for (let i = 0; i < Q; i++) {
        const u = Math.max(-0.999, Math.min(0.999, (x + (i + 0.5) / Q - 67.5) / 58)), X = out === flat ? x + (i + 0.5) / Q : Math.asin(u) * 50, Y = y + (j + 0.5) / Q; let a = 1e9, b = 1e9;
        for (let r = -2; r < 5; r++) for (let c = -14; c < 15; c++) { const d = Math.hypot(X - (c + (r & 1 ? 0.5 : 0)) * P, Y - r * MESH / 2); if (d < a) { b = a; a = d; } else if (d < b) b = d; }
        sum += b - a < 0.72 ? 0 : 1;
    }
    out.push(Math.round(140 + 115 * sum / Q / Q));
}
const list = (a, k) => { let s = ''; for (let i = 0; i < a.length; i += k) s += '\t' + a.slice(i, i + k).join(',') + ',\n'; return s; };
fs.writeFileSync(process.argv[2], `#ifndef _LIVE_TUBE_H
#define _LIVE_TUBE_H

#include <stdint.h>

// Generated by tools/facekit/live-tube.mjs in the fork's repository. A nixie tube without its digit: for each of
// 135 x 240 pixels how light it is in a dim room (high 4 bits), and how much of the digit's light it throws
// back (low 4 bits). The steps are squares: 15 is all, 8 about a quarter.
static const uint8_t tubePixels[${bytes.length}] = {
${list(bytes, 45)}};

// How much light the mesh in front of the digits lets through, of 255. It repeats every ${MESH} rows.
static const uint8_t MESH_ROWS = ${MESH};
static const uint8_t tubeMesh[${mesh.length}] = {
${list(mesh, 45)}};

// The left half of what's inside, without the glass, and a mesh that's flat: it repeats every ${P} pixels too
static const uint8_t INNARDS_WIDTH = ${HALF}, FLAT_COLUMNS = ${P};
static const uint8_t innardsPixels[${half.length}] = {
${list(half, 34)}};
static const uint8_t flatMesh[${flat.length}] = {
${list(flat, 8)}};

#endif
`);
if (process.argv[3]) { const rgb = new Uint8Array((W * 2 + 6) * H * 3); [room2, neon2].forEach((m, k) => m.forEach((v, i) => rgb.fill(levels[v], ((i / W | 0) * (W * 2 + 6) + k * (W + 6) + i % W) * 3, ((i / W | 0) * (W * 2 + 6) + k * (W + 6) + i % W) * 3 + 3))); fs.writeFileSync(process.argv[3], encodePng(W * 2 + 6, H, rgb)); }
console.log('wrote', process.argv[2], bytes.length + mesh.length + half.length + flat.length, 'bytes');
