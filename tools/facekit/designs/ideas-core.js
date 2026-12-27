/*
 * For the ideas-*.js faces: five takes on each idea, each with its own scene and lettering. This file has the
 * registration, a set of ready-made lettering styles, and props (people, creatures, vehicles, buildings,
 * instruments) to build scenes from. All props are generic and drawn here.
 */
'use strict';

// ideas({ base: ['word1 word2 word3 word4 word5', (c, n, r, v) => ...] }) makes base_word1 ... base_word5, v = 0-4
function ideas(list) {
    for (const [base, [words, draw]] of Object.entries(list)) {
        const w = words.split(' ');
        if (w.length !== 5) throw new Error(base + ' needs five names');
        addFaces(Object.fromEntries(w.map((word, v) => [`${base}_${word}`, (c, n, r) => {
            draw(c, n, r, v);
            const kind = (window.MEDIA[base] || [])[v];     // See media.js
            if (kind && kind !== '-') media(c, kind, rng(base + word + n));
        }])));
        w.forEach((word, v) => { const kind = (window.MEDIA[base] || [])[v]; if (kind && kind !== '-') (window.MADE_OF = window.MADE_OF || {})[`${base}_${word}`] = kind; });
        (window.IDEAS = window.IDEAS || {})[base] = w.map((word) => `${base}_${word}`);
    }
}
const o5 = (v, ...a) => a[v];

// ---- Lettering ----

const BOX = { big: [32, 32, 71, 176], mid: [38, 44, 59, 152], up: [40, 22, 55, 136], low: [40, 76, 55, 140], small: [46, 62, 43, 112], xs: [50, 88, 35, 72] };
const lettering = (o) => (b = BOX.big) => {
    const k = b[2] / 71, m = { ...o };
    if (typeof o.w === 'function') m.w = (p, g) => o.w(p, g) * k; else if (o.w) m.w = o.w * k;
    if (o.pen) m.pen = [o.pen[0], o.pen[1] * k, o.pen[2]];
    if (o.serif) m.serif = o.serif.map((x) => x * k);
    if (o.ball) m.ball = o.ball * k;
    m.dot = Math.max(6, (o.dot || 12) * k);
    return style({ ...m, box: b });
};
const F = {
    serif: lettering({ w: contrast(23, 10), serif: [36, 7], ball: 10 }),
    slab: lettering({ w: contrast(26, 15), serif: [45, 14], ball: 11, dot: 14 }),
    fash: lettering({ w: contrast(27, 4), serif: [35, 3], ball: 9 }),
    round: lettering({ w: 21 }),
    fat: lettering({ w: 32, dot: 18 }),
    line: lettering({ w: 9, dot: 8 }),
    geo: lettering({ set: 'g', w: 22, ends: 'flat' }),
    square: lettering({ set: 's', w: 21, ends: 'flat', square: true }),
    ang: lettering({ set: 'a', w: 24, ends: 'flat', square: true }),
    black: lettering({ set: 'a', pen: [-0.785, 11.5, 2] }),
    pen: lettering({ pen: [-0.6, 10, 2] }),
    wob: lettering({ w: 19, warp: (x, y, p) => [x + Math.sin(p.s / 13) * 2.2, y + Math.cos(p.s / 11) * 2] }),
    lean: lettering({ set: 'a', w: 23, ends: 'flat', square: true, warp: (x, y) => [x + (CY - y) * 0.18, y] }),
    script: lettering({ w: contrast(20, 9), ball: 8, warp: (x, y) => [x + (CY - y) * 0.18, y] }),
    bell: lettering({ w: (p) => 14 + 18 * p.v, dot: 14 }),
    spike: lettering({ set: 'a', w: (p) => 26 - 18 * Math.abs(p.v - 0.45), dot: 12 }),
};

// Lettering with the usual trimmings. fill: a colour or a list of them from top to bottom.
// o: sh [colour, dx, dy] shadow; ex [colour, steps, dx, dy] depth; o [colour, width] outline; gl [colour, blur]; hi highlight; in(c) pattern
function put(c, n, s, fill, o = {}) {
    const ow = o.o ? o.o[1] : 0;
    if (o.sh) type(c, n, s, o.sh[0], ow, o.sh[1], o.sh[2]);
    if (o.ex) extrude(c, n, s, ...o.ex, ow);
    if (o.o) type(c, n, s, ...o.o);
    const f = Array.isArray(fill) ? vertical(c, s.box[1] - 8, s.box[1] + s.box[3] + 8, ...fill) : fill;
    if (o.gl) glow(c, o.gl[0], o.gl[1] || 10, () => type(c, n, s, f)); else type(c, n, s, f);
    if (o.in) inside(c, n, s, o.in);
    if (o.hi) type(c, n, { ...s, w: 3, pen: null, serif: null, ball: 0, dot: 2 }, o.hi, 0, -s.box[2] * 0.07, -s.box[2] * 0.07);
}
function hatch(q, color, gap = 5, width = 1.2, tilt = 1) { for (let i = -H; i < W + H; i += gap) line(q, [[i, H], [i + H * tilt, 0]], color, width); }
// Things running down from the lettering
function drips(c, n, s, r, color, chance = 0.5, len = 26, width = 4) {
    strew(n, s, 9, (x, y, a, i, k) => { if (r() > chance) return; const l = (8 + r() * len) * k; line(c, [[x, y], [x, y + l + 6]], color, width * (0.6 + r() * 0.6)); disc(c, x, y + l + 6, width * 0.62, color); });
}

// ---- Scenery ----

function cloud(c, x, y, k, color = '#fff') { for (const [dx, dy, q] of [[-14, 2, 8], [-5, -4, 11], [7, -2, 10], [16, 3, 7], [0, 4, 10]]) disc(c, x + dx * k, y + dy * k, q * k, color); }
function crescent(c, x, y, q, color) { layer(c, (z) => { disc(z, x, y, q, color); z.globalCompositeOperation = 'destination-out'; disc(z, x + q * 0.42, y - q * 0.22, q * 0.86, '#000'); }); }
function hills(c, y, amp, len, color, ph = 0) { const p = [[0, H]]; for (let x = 0; x <= W; x += 3) p.push([x, y + Math.sin(x / len + ph) * amp]); p.push([W, H]); poly(c, p, color); }
function peaks(c, y, color, r, high = 46, snow) { let x = -20; while (x < W + 10) { const w = 34 + r() * 34, h = high * (0.6 + r() * 0.5); poly(c, [[x, y], [x + w / 2, y - h], [x + w, y]], color); if (snow) poly(c, [[x + w / 2, y - h], [x + w * 0.62, y - h * 0.74], [x + w / 2, y - h * 0.8], [x + w * 0.38, y - h * 0.74]], snow); x += w * 0.7; } }
function skyline(c, r, y, color, lit) { for (let x = -5; x < W;) { const w = 12 + r() * 15, t = y - r() * 48; rect(c, x, t, w, H - t, color); if (r() < 0.3) rect(c, x + w / 2 - 1, t - 11, 2, 11, color); if (lit) for (let yy = t + 5; yy < H - 4; yy += 8) for (let xx = x + 3; xx < x + w - 4; xx += 6) if (r() < 0.4) rect(c, xx, yy, 2.8, 4, lit); x += w + 1; } }
function beam(c, x, y, x2, y2, w, color) { const a = Math.atan2(y2 - y, x2 - x) + Math.PI / 2; poly(c, [[x, y], [x2 + Math.cos(a) * w, y2 + Math.sin(a) * w], [x2 - Math.cos(a) * w, y2 - Math.sin(a) * w]], color); }
function checker(c, x, y, w, h, q, a, b) { for (let j = 0; j * q < h; j++) for (let i = 0; i * q < w; i++) rect(c, x + i * q, y + j * q, Math.min(q, w - i * q), Math.min(q, h - j * q), (i + j) % 2 ? a : b); }
function floorGrid(c, y, color) { for (let i = -9; i <= 9; i++) line(c, [[CX + i * 9, y], [CX + i * 44, H]], color, 1.2); for (let i = 0; i < 8; i++) line(c, [[0, y + i * i * (H - y) / 49], [W, y + i * i * (H - y) / 49]], color, 1.2); }
function night(c, r, top = '#050818', low = '#1a2450', k = 60) { fillAll(c, vertical(c, 0, H, top, low)); stars(c, r, k, H); }
function halftone(c, color, y0 = 110, size = 3) { for (let y = y0, k = 0; y < H + 6; y += 6, k++) for (let x = (k % 2) * 3; x < W + 4; x += 6) disc(c, x, y, Math.max(0.2, (y - y0) / (H - y0)) * size, color); }
function planet(c, x, y, q, color, ringColor) { ball(c, x, y, q, mix(color, '#ffffff', 0.6), color, mix(color, '#000000', 0.8)); if (ringColor) { c.strokeStyle = ringColor; c.lineWidth = Math.max(1.5, q * 0.14); c.beginPath(); c.ellipse(x, y, q * 1.7, q * 0.45, -0.35, -0.35, Math.PI + 0.35); c.stroke(); } }
function sunburst(c, x, y, a, b, k = 14, turn = 0) { fillAll(c, a); rays(c, x, y, k, b, turn); }
function curtain(c, color, w = 26) { for (const m of [0, 1]) for (let i = 0; i < 4; i++) { const x = m ? W - w + i * w / 4 : i * w / 4; rect(c, x, 0, w / 4 + 0.5, H, across(c, x, x + w / 4, mix(color, '#000000', 0.45), color, mix(color, '#000000', 0.3))); } for (let i = 0; i < 5; i++) { c.fillStyle = i % 2 ? color : mix(color, '#000000', 0.2); c.beginPath(); c.ellipse(i * 34, 0, 20, 20, 0, 0, Math.PI); c.fill(); } }

// ---- Speech and noise ----

function balloon(c, x, y, w, h, tail = [0.3, 1], color = '#fff', edge = '#111') {
    c.beginPath(); c.ellipse(x + w / 2, y + h / 2, w / 2, h / 2, 0, 0, TAU); c.fillStyle = color; c.strokeStyle = edge; c.lineWidth = 2.6; c.stroke();
    const tx = x + w * tail[0], ty = tail[1] > 0 ? y + h : y, d = tail[1] * 20; trace(c, [[tx, ty - tail[1] * 7], [tx - 5, ty + d], [tx + 15, ty - tail[1] * 5]]); c.stroke(); c.fill(); c.beginPath(); c.ellipse(x + w / 2, y + h / 2, w / 2, h / 2, 0, 0, TAU); c.fill();
}
function boom(c, x, y, rx, ry, k, color, edge = '#111', deep = 0.72) { const p = []; for (let i = 0; i < k * 2; i++) { const a = i * Math.PI / k - 0.2, q = i % 2 ? deep : 1; p.push([x + rx * q * Math.cos(a), y + ry * q * Math.sin(a)]); } trace(c, p); c.closePath(); c.fillStyle = color; c.fill(); if (edge) { c.lineJoin = 'miter'; c.strokeStyle = edge; c.lineWidth = 3; c.stroke(); } }
function scribble(c, x, y, w, rows, color, gap = 6) { for (let i = 0; i < rows; i++) rect(c, x, y + i * gap, w * (i === rows - 1 ? 0.6 : 0.85 + 0.15 * ((i * 7) % 3) / 2), 2.2, color); }

// ---- Creatures and people ----

function person(c, x, y, h, color, { hat, coat, arm = 0, legs = 1, head } = {}) {
    const k = h / 60; c.save(); c.translate(x, y); c.scale(k, k);
    for (const m of [-1, 1]) line(c, [[m * 3, -24], [m * (3 + legs * 4), 0]], color, 6);
    if (coat) poly(c, [[-8, -46], [8, -46], [13, -12], [-13, -12]], color); else rect(c, -8, -46, 16, 26, color, 5);
    line(c, [[-7, -43], [-13, -26]], color, 5); line(c, [[7, -43], [13 + arm * 4, -26 - arm * 24]], color, 5);
    disc(c, 0, -53, 6.6, head || color);
    if (hat) { oval(c, 0, -57, 11, 2.6, hat === true ? color : hat); rect(c, -6, -66, 12, 9, hat === true ? color : hat, 2); }
    c.restore();
}
function skull(c, x, y, k, bone = '#f0ead8', dark = '#15101a') { c.save(); c.translate(x, y); c.scale(k, k); oval(c, 0, -3, 14, 13, bone); rect(c, -8, 5, 16, 11, bone, 3); for (const m of [-1, 1]) oval(c, m * 5.6, -1, 4.2, 4.8, dark); poly(c, [[0, 4], [-2.2, 8], [2.2, 8]], dark); for (const q of [-4, 0, 4]) rect(c, q - 0.6, 11, 1.3, 5, dark); c.restore(); }
function ghost(c, x, y, k, color = '#f4f6ff') { c.save(); c.translate(x, y); c.scale(k, k); c.fillStyle = color; c.beginPath(); c.arc(0, -6, 12, Math.PI, 0); c.lineTo(12, 14); for (let i = 0; i < 4; i++) c.quadraticCurveTo(9 - i * 6, i % 2 ? 18 : 8, 6 - i * 6, 14); c.fill(); for (const m of [-1, 1]) oval(c, m * 4.4, -6, 2.4, 3.4, '#1a1a2a'); oval(c, 0, 2, 2.4, 3.2, '#1a1a2a'); c.restore(); }
function bat(c, x, y, k, color) { c.save(); c.translate(x, y); c.scale(k, k); c.fillStyle = color; for (const m of [-1, 1]) { c.beginPath(); c.moveTo(0, -2); c.quadraticCurveTo(m * 8, -12, m * 19, -6); c.quadraticCurveTo(m * 14, -3, m * 13, 4); c.quadraticCurveTo(m * 8, -1, m * 6, 6); c.quadraticCurveTo(m * 3, 2, 0, 7); c.fill(); } disc(c, 0, -2, 3.6, color); c.restore(); }
function almond(c, x, y, w, iris, turn = 0, white = '#fff', edge = '#111') { c.save(); c.translate(x, y); c.rotate(turn); c.fillStyle = white; c.beginPath(); c.moveTo(-w, 0); c.quadraticCurveTo(0, -w * 0.85, w, 0); c.quadraticCurveTo(0, w * 0.85, -w, 0); c.fill(); if (edge) { c.strokeStyle = edge; c.lineWidth = Math.max(1, w * 0.1); c.stroke(); } disc(c, 0, 0, w * 0.36, iris); disc(c, 0, 0, w * 0.17, '#111'); disc(c, w * 0.12, -w * 0.12, w * 0.07, '#fff'); c.restore(); }
function claw(c, x, y, k, color, turn = 0) { c.save(); c.translate(x, y); c.rotate(turn); c.scale(k, k); rect(c, -6, 0, 12, 60, color, 4); oval(c, 0, 0, 10, 11, color); for (const [a, l] of [[-0.75, 16], [-0.3, 21], [0.08, 22], [0.45, 19], [1.2, 14]]) { const x1 = Math.sin(a) * l, y1 = -Math.cos(a) * l; line(c, [[0, -2], [x1 * 0.6, y1 * 0.7], [x1 * 1.15, y1 * 1.05]], color, 4.6); } c.restore(); }
function tentacle(c, x, y, dir, len, w, color, sucker) { const p = []; for (let i = 0; i <= 40; i++) { const t = i / 40, a = dir + Math.sin(t * 5) * 0.7 * t + t * t * 2.2; p.push([x, y, w * (1 - t) + 1.4, a]); x += Math.cos(a) * len / 40; y += Math.sin(a) * len / 40; } for (const [a, b, q] of p) disc(c, a, b, q, color); if (sucker) p.forEach(([a, b, q, d], i) => { if (i % 3 === 0) disc(c, a - Math.sin(d) * q * 0.45, b + Math.cos(d) * q * 0.45, q * 0.32, sucker); }); }
function animal(c, x, y, k, kind) {
    const A = { cow: ['#fff', '#f4b0b8'], pig: ['#ffb0c0', '#ff8aa4'], sheep: ['#4a4048', '#4a4048'], dog: ['#c88a4a', '#f0dcc0'], bear: ['#9a6238', '#e0b88a'], fox: ['#f07a24', '#fff'], rabbit: ['#e8e4ee', '#fff'], chick: ['#ffd83a', '#ff9a2a'], frog: ['#6ac84a', '#b8f08a'], panda: ['#fff', '#fff'], lion: ['#f0b04a', '#ffe4b0'], unicorn: ['#fff', '#ffd8ea'], horse: ['#a8683a', '#d8a878'] }[kind];
    c.save(); c.translate(x, y); c.scale(k, k); const ear = (dx, dy, a, b, col, t = 0) => { for (const m of [-1, 1]) oval(c, m * dx, dy, a, b, col, m * t); };
    if (kind === 'sheep') for (let i = 0; i < 9; i++) disc(c, Math.cos(i * 0.7) * 12, Math.sin(i * 0.7) * 11 - 2, 6.5, '#fff');
    if (kind === 'lion') for (let i = 0; i < 14; i++) disc(c, Math.cos(i * 0.45) * 13, Math.sin(i * 0.45) * 13, 5, '#b8641e');
    if (kind === 'rabbit') { ear(5.5, -19, 3.8, 11, A[0], 0.15); ear(5.5, -19, 1.8, 8, '#ffb0c8', 0.15); }
    if (kind === 'fox' || kind === 'pig') for (const m of [-1, 1]) poly(c, [[m * 13, -4], [m * 13, -19], [m * 3, -11]], A[0]);
    if (kind === 'cow' || kind === 'sheep') ear(15, -4, 6, 3.4, kind === 'cow' ? '#fff' : A[0], 0.3); if (kind === 'cow') for (const m of [-1, 1]) line(c, [[m * 7, -11], [m * 10, -18]], '#d8c8a0', 3.4);
    if (kind === 'dog') ear(13, -1, 4.6, 10, '#8a5a2a', 0.25); if (kind === 'bear' || kind === 'panda' || kind === 'lion') ear(10, -11, 5, 5, kind === 'panda' ? '#222' : A[0]);
    if (kind === 'unicorn' || kind === 'horse') { ear(8, -13, 3, 6, A[0], 0.2); if (kind === 'unicorn') { poly(c, [[-3, -12], [3, -12], [0, -30]], '#ffc83a'); for (let i = 0; i < 5; i++) disc(c, -12 - i % 2 * 2, -10 + i * 6, 5, ['#ff7ac0', '#ffd84a', '#7ae0c0', '#8ab0ff', '#c08aff'][i]); } }
    if (kind === 'frog') ear(8, -11, 5.6, 5.6, A[0]); if (kind === 'horse' || kind === 'unicorn') {
        // A long face with a soft muzzle, and a forelock
        oval(c, 0, -3, 9.6, 13, A[0]); poly(c, [[-9, -3], [9, -3], [7, 14], [-7, 14]], A[0]); oval(c, 0, 14, 8.4, 6.4, A[1]); for (const m of [-1, 1]) { disc(c, m * 3.4, 14, 1.3, '#6a4a4a'); oval(c, m * 6, -3, 1.9, 2.6, '#1a1418'); disc(c, m * 6 + 0.6, -3.8, 0.7, '#fff'); }
        if (kind === 'horse') { for (let i = 0; i < 4; i++) disc(c, -9.5 - i % 2, -9 + i * 6, 3.6, '#4a2410'); poly(c, [[-4, -17], [5, -16], [1, -5]], '#4a2410'); }
        c.restore(); return;
    }
    oval(c, 0, 0, 14, 13, A[0]);
    if (kind === 'cow') oval(c, -7, -5, 5.4, 6, '#3a2c2a'); if (kind === 'panda') ear(6, -2, 4.6, 5, '#222', 0.4); if (kind === 'frog') { ear(8, -12, 3.6, 3.6, '#fff'); ear(8, -12, 1.8, 1.8, '#111'); line(c, [[-8, 3], [0, 6], [8, 3]], '#2a6a1a', 1.6); }
    else { if (kind === 'chick') { poly(c, [[-4, 1], [4, 1], [0, 6]], A[1]); poly(c, [[-2, -12], [2, -12], [0, -18]], A[1]); } else { oval(c, 0, 6, kind === 'fox' ? 8 : 7.4, 5.2, A[1]); if (kind === 'pig' || kind === 'cow') { disc(c, -2.6, 6, 1.4, '#8a3a4a'); disc(c, 2.6, 6, 1.4, '#8a3a4a'); } else oval(c, 0, 3.6, 2.4, 1.7, kind === 'sheep' ? '#c8b8c0' : '#2a1a1a'); } for (const m of [-1, 1]) { disc(c, m * 5.4, -2.4, kind === 'sheep' || kind === 'panda' ? 2.6 : 2, kind === 'sheep' || kind === 'panda' ? '#fff' : '#1a1418'); disc(c, m * 5.4, -2.6, 1, kind === 'sheep' || kind === 'panda' ? '#111' : '#fff'); } }
    c.restore();
}
function dino(c, x, y, k, color, long) { c.save(); c.translate(x, y); c.scale(k, Math.abs(k)); if (long) { c.strokeStyle = color; c.lineWidth = 7; c.lineCap = 'round'; c.beginPath(); c.moveTo(12, -14); c.bezierCurveTo(26, -20, 18, -44, 30, -46); c.stroke(); oval(c, 33, -46, 6, 4, color); oval(c, 0, -14, 19, 11, color); poly(c, [[-14, -20], [-38, -6], [-14, -8]], color); for (const q of [-11, -3, 7, 13]) rect(c, q - 3, -10, 6, 11, color, 2); disc(c, 34, -47, 1.1, '#fff'); } else { poly(c, [[-6, -34], [8, -34], [10, -12], [-10, -10], [-34, -4], [-14, -20]], color); rect(c, 0, -46, 21, 13, color, 4); rect(c, -7, -16, 7, 17, color, 2); rect(c, 4, -14, 7, 15, color, 2); line(c, [[9, -28], [16, -26], [16, -22]], color, 3); disc(c, 9, -42, 1.4, '#fff'); for (let i = 0; i < 4; i++) rect(c, 9 + i * 3, -35, 1.8, 2.6, '#fff'); for (let i = 0; i < 4; i++) poly(c, [[-6 - i * 6, -32 + i * 6], [-13 - i * 6, -33 + i * 7], [-11 - i * 6, -24 + i * 6]], mix(color, '#ffffff', 0.4)); } c.restore(); }
function moustache(c, x, y, k, color = '#2a1a10') { c.save(); c.translate(x, y); c.scale(k, k); c.fillStyle = color; for (const m of [-1, 1]) { c.beginPath(); c.moveTo(0, -3); c.bezierCurveTo(m * 7, -8, m * 13, 1, m * 22, -6); c.bezierCurveTo(m * 19, 6, m * 7, 8, 0, 2); c.fill(); } c.restore(); }

// ---- Things ----

function rocket(c, x, y, k, color = '#f4f4f0', trim = '#e0342a', turn = 0, fire = true) { c.save(); c.translate(x, y); c.rotate(turn); c.scale(k, k); if (fire) { poly(c, [[-5, 16], [5, 16], [0, 36]], '#ff8a1e'); poly(c, [[-2.6, 16], [2.6, 16], [0, 27]], '#ffe66a'); } for (const m of [-1, 1]) poly(c, [[m * 6, 4], [m * 14, 20], [m * 5, 15]], trim); c.fillStyle = color; c.beginPath(); c.moveTo(0, -26); c.bezierCurveTo(11, -12, 9, 8, 6, 17); c.lineTo(-6, 17); c.bezierCurveTo(-9, 8, -11, -12, 0, -26); c.fill(); poly(c, [[0, -26], [5.4, -16], [-5.4, -16]], trim); disc(c, 0, -5, 4, '#2a6ab0'); ring(c, 0, -5, 4, '#8a949c', 1.3); c.restore(); }
function car(c, x, y, k, color) { c.save(); c.translate(x, y); c.scale(k, Math.abs(k)); rect(c, -26, -13, 52, 11, color, 4); poly(c, [[-16, -13], [-9, -23], [9, -23], [17, -13]], color); poly(c, [[-12, -13], [-7, -20.5], [-1, -20.5], [-1, -13]], '#bfe4f4'); poly(c, [[1.5, -13], [1.5, -20.5], [7, -20.5], [13, -13]], '#bfe4f4'); for (const q of [-15, 15]) { disc(c, q, -2, 6, '#16181c'); disc(c, q, -2, 2.6, '#c8ccd0'); } rect(c, 23, -11, 4, 3.6, '#ffe88a'); c.restore(); }
function sailship(c, x, y, k, hull = '#5a3214', sail = '#f4ead0', flagColor = '#16161a') { c.save(); c.translate(x, y); c.scale(k, k); poly(c, [[-30, -10], [30, -14], [22, 4], [-22, 4]], hull); for (const [q, h] of [[-12, 44], [8, 52]]) { rect(c, q - 1.2, -h - 10, 2.4, h, hull); c.fillStyle = sail; c.beginPath(); c.moveTo(q - 11, -h - 4); c.lineTo(q + 11, -h - 4); c.quadraticCurveTo(q + 17, -h / 2 - 6, q + 11, -16); c.lineTo(q - 11, -16); c.quadraticCurveTo(q - 5, -h / 2 - 6, q - 11, -h - 4); c.fill(); } rect(c, 8, -72, 13, 8, flagColor); c.restore(); }
function castle(c, x, y, k, color, roof) { c.save(); c.translate(x, y); c.scale(k, k); rect(c, -24, -28, 48, 28, color); for (let i = 0; i < 5; i++) rect(c, -23 + i * 10, -33, 6, 6, color); for (const [q, h] of [[-26, 46], [26, 46], [0, 60]]) { rect(c, q - 8, -h, 16, h, color); poly(c, [[q - 11, -h], [q + 11, -h], [q, -h - 24]], roof); rect(c, q - 2, -h + 8, 4, 8, '#3a2a4a', 2); line(c, [[q, -h - 24], [q, -h - 32]], roof, 1.4); poly(c, [[q, -h - 32], [q + 8, -h - 29], [q, -h - 26]], roof); } rect(c, -6, -14, 12, 14, '#3a2a4a', 5); c.restore(); }
function house(c, x, y, k, color, roof, lit = '#ffd86a') { c.save(); c.translate(x, y); c.scale(k, k); rect(c, -14, -22, 28, 22, color); poly(c, [[-18, -22], [18, -22], [0, -40]], roof); rect(c, -9, -17, 6, 7, lit); rect(c, 3, -17, 6, 7, lit); rect(c, -3, -9, 6, 9, roof); c.restore(); }
function palm(c, x, y, h, color, leafColor = color) { c.strokeStyle = color; c.lineWidth = h * 0.07; c.lineCap = 'round'; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + h * 0.02, y - h * 0.5, x + h * 0.16, y - h); c.stroke(); for (const a of [-2.9, -2.3, -1.5, -0.7, -0.1, 0.4, 2.7]) leaf(c, x + h * 0.16, y - h, h * 0.46, a, leafColor); }
function saguaro(c, x, y, h, color) { line(c, [[x, y], [x, y - h]], color, h * 0.2); line(c, [[x, y - h * 0.35], [x - h * 0.3, y - h * 0.4], [x - h * 0.3, y - h * 0.68]], color, h * 0.14); line(c, [[x, y - h * 0.48], [x + h * 0.28, y - h * 0.52], [x + h * 0.28, y - h * 0.8]], color, h * 0.14); }
function tulip(c, x, y, h, color) { line(c, [[x, y], [x, y - h * 0.7]], '#2f8a3a', h * 0.07); leaf(c, x, y, h * 0.5, -1.05, '#3aa04a'); leaf(c, x, y, h * 0.45, -2.1, '#2f8a3a'); const t = y - h * 0.68, q = h * 0.2; c.fillStyle = color; c.beginPath(); c.moveTo(x - q, t - h * 0.3); c.lineTo(x - q * 0.45, t - h * 0.18); c.lineTo(x, t - h * 0.34); c.lineTo(x + q * 0.45, t - h * 0.18); c.lineTo(x + q, t - h * 0.3); c.quadraticCurveTo(x + q * 1.15, t, x, t + h * 0.03); c.quadraticCurveTo(x - q * 1.15, t, x - q, t - h * 0.3); c.fill(); }
function windmill(c, x, y, k, turn = 0.4, body = '#8a4a2a') { c.save(); c.translate(x, y); c.scale(k, k); poly(c, [[-13, 0], [13, 0], [8, -38], [-8, -38]], body); poly(c, [[-10, -38], [10, -38], [0, -50]], '#3a2a22'); rect(c, -3, -10, 6, 10, '#3a2a22'); c.translate(0, -40); c.rotate(turn); for (let i = 0; i < 4; i++) { c.rotate(Math.PI / 2); line(c, [[0, 0], [0, -31]], '#3a2a22', 2); rect(c, 1, -30, 7, 22, '#f8f0dc'); for (let q = -26; q < -9; q += 5) rect(c, 1, q, 7, 0.9, '#8a7a5a'); } c.restore(); }
function torii(c, x, y, k, color = '#d83a24') { c.save(); c.translate(x, y); c.scale(k, k); for (const m of [-1, 1]) poly(c, [[m * 17, 0], [m * 22, 0], [m * 19.5, -48], [m * 15.5, -48]], color); rect(c, -23, -41, 46, 4.6, color); c.fillStyle = '#1c1418'; c.beginPath(); c.moveTo(-32, -58); c.quadraticCurveTo(0, -50, 32, -58); c.lineTo(29, -51); c.quadraticCurveTo(0, -46, -29, -51); c.fill(); rect(c, -26, -51, 52, 4, color); rect(c, -2, -48, 4, 8, color); c.restore(); }
function columns(c, x, y, w, h, k, color, dark = 'rgba(0,0,0,0.18)') { poly(c, [[x - 5, y + 13], [x + w / 2, y - 7], [x + w + 5, y + 13]], color); rect(c, x - 3, y + 14, w + 6, 6, color); for (let i = 0; i < k; i++) { const q = x + i * (w - 9) / (k - 1); rect(c, q, y + 23, 9, h - 30, color); for (const d of [2, 4.6, 7]) rect(c, q + d, y + 23, 0.9, h - 30, dark); rect(c, q - 2, y + 20, 13, 3.4, color); } rect(c, x - 4, y + h - 7, w + 8, 7, color); }
function stepPyramid(c, x, y, w, h, k, color) { for (let i = 0; i < k; i++) { const q = w * (1 - i / k * 0.78); rect(c, x - q / 2, y - (i + 1) * h / k, q, h / k + 0.5, mix(color, i % 2 ? '#ffffff' : '#000000', 0.1)); } rect(c, x - w * 0.07, y - h, w * 0.14, h, mix(color, '#000000', 0.25)); }
function guitar(c, x, y, k, turn, color, vee) { c.save(); c.translate(x, y); c.rotate(turn); c.scale(k, k); rect(c, -2, -46, 4, 44, '#6a3a1a'); rect(c, -4, -56, 8, 11, '#1a1410', 2); if (vee) poly(c, [[0, -10], [18, 24], [6, 20], [0, 8], [-6, 20], [-18, 24]], color); else { oval(c, 0, 14, 15, 13, color); oval(c, 0, -1, 11, 10, color); } disc(c, 0, 5, 4.2, '#1a1410'); for (const q of [-1, 0, 1]) rect(c, q - 0.25, -48, 0.5, 64, '#f0f0f0'); rect(c, -5, 15, 10, 2.6, '#1a1410'); c.restore(); }
function note(c, x, y, k, color, twin) { c.save(); c.translate(x, y); c.scale(k, k); oval(c, 0, 0, 5, 3.8, color, -0.3); line(c, [[4.4, -1], [4.4, -22]], color, 2); if (twin) { oval(c, 14, -3, 5, 3.8, color, -0.3); line(c, [[18.4, -4], [18.4, -25]], color, 2); line(c, [[4.4, -21], [18.4, -24]], color, 4.4); } else line(c, [[4.4, -22], [11, -15]], color, 2.6); c.restore(); }
function speaker(c, x, y, w, h, color = '#1c1c20') { rect(c, x, y, w, h, color, 3); frame(c, x + 1, y + 1, w - 2, h - 2, '#4a4a52', 1.4, 3); for (const [q, s] of [[0.27, 0.24], [0.68, 0.38]]) { disc(c, x + w / 2, y + h * q, w * s, '#3a3a42'); disc(c, x + w / 2, y + h * q, w * s * 0.75, '#101014'); disc(c, x + w / 2, y + h * q, w * s * 0.28, '#5a5a64'); } }
function microphone(c, x, y, k, turn = 0) { c.save(); c.translate(x, y); c.rotate(turn); c.scale(k, k); poly(c, [[-4, 4], [4, 4], [2.4, 36], [-2.4, 36]], '#2a2a30'); disc(c, 0, -3, 9, '#a8adb4'); for (let i = -6; i <= 6; i += 3) { line(c, [[i, -10], [i, 4]], '#5a5e66', 0.8); line(c, [[-8, i - 3], [8, i - 3]], '#5a5e66', 0.8); } rect(c, -8, 1, 16, 4, '#d8b03a', 1.5); c.restore(); }
function flask(c, x, y, k, color, roundB) { c.save(); c.translate(x, y); c.scale(k, k); const body = () => { c.beginPath(); if (roundB) { c.arc(0, 0, 17, -1.25, Math.PI + 1.25); c.lineTo(-5, -32); c.lineTo(5, -32); } else { c.moveTo(-5, -32); c.lineTo(-5, -14); c.lineTo(-19, 16); c.lineTo(19, 16); c.lineTo(5, -14); c.lineTo(5, -32); } c.closePath(); }; body(); c.fillStyle = 'rgba(220,240,250,0.25)'; c.fill(); c.save(); body(); c.clip(); rect(c, -20, -2, 40, 22, color); for (const [a, b, q] of [[-6, 6, 2], [4, 10, 2.6], [1, 2, 1.4]]) disc(c, a, b, q, 'rgba(255,255,255,0.6)'); c.restore(); body(); c.strokeStyle = '#e8f4fa'; c.lineWidth = 1.8; c.stroke(); rect(c, -7, -35, 14, 4, '#e8f4fa', 2); c.restore(); }
function banana(c, x, y, k, turn = 0) { c.save(); c.translate(x, y); c.rotate(turn); c.scale(k, k); c.fillStyle = '#ffd92e'; c.beginPath(); c.moveTo(-20, -9); c.quadraticCurveTo(0, 16, 22, -6); c.quadraticCurveTo(20, 9, 2, 12); c.quadraticCurveTo(-19, 11, -20, -9); c.fill(); line(c, [[-20, -9], [-22, -13]], '#7a5a1a', 3.4); disc(c, 22, -6, 2, '#5a4214'); c.restore(); }
function flag(c, x, y, w, h, cols, upright) { cols.forEach((col, i) => (upright ? rect(c, x + i * w / cols.length, y, w / cols.length + 0.4, h, col) : rect(c, x, y + i * h / cols.length, w, h / cols.length + 0.4, col))); }
function d20(c, x, y, q, color, edge = '#fff') { const o = [], t = []; for (let i = 0; i < 6; i++) o.push([x + q * Math.cos(i * TAU / 6 - Math.PI / 2), y + q * Math.sin(i * TAU / 6 - Math.PI / 2)]); for (let i = 0; i < 3; i++) t.push([x + q * 0.62 * Math.cos(i * TAU / 3 - Math.PI / 2), y + q * 0.62 * Math.sin(i * TAU / 3 - Math.PI / 2)]); poly(c, o, color); const tri = (a, col) => { poly(c, a, col); line(c, [...a, a[0]], edge, Math.max(0.8, q * 0.03)); }; for (let i = 0; i < 3; i++) { const a = o[i * 2], b = o[(i * 2 + 1) % 6], d = o[(i * 2 + 2) % 6], T = t[i], U = t[(i + 1) % 3]; tri([a, b, T], mix(color, '#ffffff', 0.22 - i * 0.1)); tri([b, T, U], mix(color, '#000000', 0.12 + i * 0.1)); tri([b, d, U], mix(color, '#000000', 0.28)); } tri(t, mix(color, '#ffffff', 0.12)); }
function pix(c, rows, x, y, s, pal) { rows.forEach((row, j) => [...row].forEach((b, i) => { if (b !== '.') rect(c, x + i * s, y + j * s, s + 0.3, s + 0.3, pal[b]); })); }
// The 5x7 font as blocks: a digit k pixels per dot, letters half that; col may be fn(y 0-6)
function pixelType(c, n, x, y, k, col, shade) { const go = (ch, x0, y0, s) => { for (const p of shade ? [1, 0] : [0]) forEachPixel(ch, (i, j) => rect(c, x0 + i * s + p * s * 0.34, y0 + j * s + p * s * 0.34, s + 0.3, s + 0.3, p ? shade : typeof col === 'function' ? col(j) : col)); }; if (isDigit(n)) go(n, x, y, k); else if (isLetters(n)) { const s = k * 0.48; go(n[0].toUpperCase(), x + 1.3 * k, y, s); go('M', x + 1.3 * k, y + 3.7 * k, s); } else if (n === 'colon') for (const j of [2, 4]) rect(c, x + 2 * k, y + j * k, k, k, typeof col === 'function' ? col(j) : col); }
function phone(c, bg) { fillAll(c, '#0a0a0c'); rect(c, 4, 4, W - 8, H - 8, '#2a2a30', 16); c.save(); roundRect(c, 7, 7, W - 14, H - 14, 13); c.clip(); bg(); c.restore(); rect(c, 48, 10, 39, 7, '#0a0a0c', 4); }
function person2(c, x, y, k, skin, top, hair) { c.save(); c.translate(x, y); c.scale(k, k); rect(c, -24, 18, 48, 50, top, 14); rect(c, -6, 8, 12, 14, mix(skin, '#000000', 0.12)); if (hair) oval(c, 0, -10, 17, 19, hair); oval(c, 0, -5, 13, 16, skin); if (hair) { c.fillStyle = hair; c.beginPath(); c.arc(0, -11, 14, Math.PI, TAU); c.fill(); } c.restore(); }
