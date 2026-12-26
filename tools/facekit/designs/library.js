/*
 * General-purpose faces, one per idea that clocks like this are known for: segments, nixies, neon, dots,
 * flaps, paint, retro screens. They stand in for faces found elsewhere that can't be passed on (no licence,
 * or somebody else's characters). Drawn from the idea only: no image, outline or font of those was used.
 *
 * Loaded after designs.js and winter.js, whose helpers it uses.
 */
'use strict';

// ---- More glyphs, in the same 100 x 170 box ----

// Straight lines only: 'a' + character
Object.assign(GLYPHS, {
    a0: 'M22 0L78 0L100 22L100 148L78 170L22 170L0 148L0 22Z',
    a1: 'M22 28L58 0L58 170',
    a2: 'M0 24L22 0L78 0L100 22L100 66L0 142L0 170L100 170',
    a3: 'M0 0L100 0L48 66L78 66L100 88L100 148L78 170L22 170L0 148',
    a4: 'M74 170L74 0L0 112L0 124L100 124',
    a5: 'M94 0L6 0L6 70L78 70L100 92L100 148L78 170L22 170L0 148',
    a6: 'M84 0L48 0L0 60L0 148L22 170L78 170L100 148L100 98L78 76L4 76',
    a7: 'M0 0L100 0L100 22L38 112L38 170',
    a8: 'M22 78L4 60L4 20L24 0L76 0L96 20L96 60L78 78L22 78L0 100L0 148L22 170L78 170L100 148L100 100L78 78',
    a9: 'M16 170L52 170L100 110L100 22L78 0L22 0L0 22L0 72L22 94L96 94',
    aA: 'M0 170L0 40L36 0L64 0L100 40L100 170M0 104L100 104',
    aM: 'M0 170L0 0L50 70L100 0L100 170',
    aP: 'M0 170L0 0L78 0L100 22L100 74L78 96L0 96',
    // Kanji numerals: 'k' + digit
    k0: 'M50 35C82 35 96 60 96 88C96 118 82 140 50 140C18 140 4 118 4 88C4 60 18 35 50 35Z',
    k1: 'M4 85L96 85',
    k2: 'M18 50L82 50M4 128L96 128',
    k3: 'M12 36L88 36M20 86L80 86M4 138L96 138',
    k4: 'M8 38L92 38L92 136L8 136ZM38 38C38 72 34 88 20 98M62 38L62 84C62 94 68 94 88 94',
    k5: 'M12 34L88 34M46 34L34 136M20 84L74 84L70 136M4 136L96 136',
    k6: 'M50 18L50 50M5 64L95 64M36 86L14 142M62 86L88 142',
    k7: 'M4 84L96 64M42 24L42 122C42 136 50 136 92 132L92 114',
    k8: 'M38 40C36 80 24 116 6 138M56 34C62 80 76 116 96 138',
    k9: 'M10 62L70 62L68 122C68 138 76 138 96 134L96 114M40 24C40 80 30 116 6 140',
    // The colon's dot: round, and square for straight glyphs
    '.': 'M50 85L50.5 85',
    'a.': 'M0 85L100 85',
});

const straight = (g) => ['a' + g[0], ...g.slice(1)];

// A face from its parts: bg behind, draw for each glyph, dot for the colon (draw with a dot glyph if
// left out), over on top. w: line width of a digit, lw of am/pm's letters.
function make({ box = [27, 27, 81, 186], w = 22, lw = w * 0.72, across = false, lbox, angular = false, bg, draw, dot, over }) {
    return (ctx, name) => {
        const rnd = rng(name + w + (angular ? 'a' : ''));
        if (bg) bg(ctx, name, rnd);
        layout(name, isLetters(name) && lbox ? lbox : box, { across, gap: across ? 0.24 : 0.16 })
            .forEach((g, i) => draw(ctx, angular ? straight(g) : g, isDigit(name) ? w : lw, rnd, name, i));
        if (name === 'colon') COLON.forEach((y, i) => {
            const s = Math.max(14, w * 1.05);
            if (dot) dot(ctx, W / 2, y, rnd, i);
            else draw(ctx, [angular ? 'a.' : '.', W / 2 - s / 2, y - s / 2, s, s], s, rnd, name, i);
        });
        if (over) over(ctx, name, rnd);
    };
}

// A stroke with square ends and pointed corners (the colon's round dot keeps its round end)
function hard(ctx, g, color, width, join = 'miter') {
    ctx.lineCap = g[0] === '.' ? 'round' : 'butt'; ctx.lineJoin = join; ctx.miterLimit = 4;
    ctx.strokeStyle = color; ctx.lineWidth = width;
    ctx.stroke(glyphPath(g));
}

// Paint that only lands on the glyph
function painted(ctx, g, width, paint, stroke = strokeGlyph) {
    layer(ctx, (c) => {
        stroke(c, g, '#fff', width);
        c.globalCompositeOperation = 'source-atop';
        paint(c);
    });
}

function shifted(ctx, dx, dy, draw) { ctx.save(); ctx.translate(dx, dy); draw(); ctx.restore(); }
function fillAll(ctx, color) { ctx.fillStyle = color; ctx.fillRect(0, 0, W, H); }
function slant(ctx, x0, y0, x1, y1, ...stops) {
    const g = ctx.createLinearGradient(x0, y0, x1, y1);
    stops.forEach((c, i) => g.addColorStop(i / (stops.length - 1), c));
    return g;
}
// A gas-filled line: halo, coloured body, white-hot middle
function neon(ctx, g, w, color, hot, halo = 9) {
    blurred(ctx, halo, () => strokeGlyph(ctx, g, color, w * 2.4));
    blurred(ctx, halo * 0.35, () => strokeGlyph(ctx, g, color, w * 1.5));
    strokeGlyph(ctx, g, color, w);
    blurred(ctx, 0.8, () => strokeGlyph(ctx, g, hot, w * 0.5));
}
function hexGrid(ctx, r, color, width) {
    ctx.strokeStyle = color; ctx.lineWidth = width;
    const dx = r * Math.sqrt(3), dy = r * 1.5;
    for (let j = -1; j < H / dy + 1; j++) for (let i = -1; i < W / dx + 1; i++) {
        const cx = i * dx + (j % 2 ? dx / 2 : 0), cy = j * dy;
        ctx.beginPath();
        for (let k = 0; k < 4; k++) { const a = Math.PI / 6 + k * Math.PI / 3; ctx.lineTo(cx + r * Math.cos(a), cy + r * Math.sin(a)); }
        ctx.stroke();
    }
}
function speckle(ctx, rnd, n, color, r0, r1) { for (let i = 0; i < n; i++) disc(ctx, rnd() * W, rnd() * H, r0 + rnd() * (r1 - r0), color); }
function bricks(ctx, rnd, base, joint, h = 15, len = 34) {
    fillAll(ctx, joint);
    for (let y = 0, k = 0; y < H; y += h, k++) for (let x = -(k % 2) * len / 2; x < W; x += len) {
        ctx.fillStyle = mix(base, rnd() < 0.5 ? '#000000' : '#ffffff', rnd() * 0.14);
        ctx.fillRect(x + 1, y + 1, len - 2, h - 2);
    }
}

// ---- Segment displays ----

// Segments between the corners of a box; which ones each character lights
const SEGMENT = {
    a: [0, 0, 1, 0], b: [1, 0, 1, 1], c: [1, 1, 1, 2], d: [0, 2, 1, 2], e: [0, 1, 0, 2], f: [0, 0, 0, 1], g: [0, 1, 1, 1],
    G: [0, 1, 0.5, 1], H: [0.5, 1, 1, 1], i: [0.5, 0, 0.5, 1], m: [0.5, 1, 0.5, 2],
    h: [0, 0, 0.5, 1], j: [1, 0, 0.5, 1], k: [0.5, 1, 0, 2], l: [0.5, 1, 1, 2],
};
const SEVEN = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg', A: 'abcefg', P: 'abefg' };
const FOURTEEN = { 0: 'abcdefjk', 1: 'jbc', 2: 'abHkd', 3: 'ajHcd', 4: 'fGHbc', 5: 'afGld', 6: 'afedcGH', 7: 'ajm', 8: 'abcdefGH', 9: 'abcdfGH', A: 'abcefGH', P: 'abefGH', M: 'efbchj' };

function segment(ctx, [, x, y, w, h], id, t, color, gap) {
    const [ax, ay, bx, by] = SEGMENT[id];
    let x0 = x + ax * w, y0 = y + ay * h / 2, x1 = x + bx * w, y1 = y + by * h / 2;
    const upright = ax === bx, flat = ay === by, L = Math.hypot(x1 - x0, y1 - y0), ux = (x1 - x0) / L, uy = (y1 - y0) / L;
    const slope = !upright && !flat, tt = slope ? t * 0.8 : t, back = slope ? t * 0.68 : gap;
    x0 += ux * back; y0 += uy * back; x1 -= ux * back; y1 -= uy * back;
    const nx = -uy * tt / 2, ny = ux * tt / 2, p = slope ? 0 : tt / 2;
    if (slope) {
        // A slanted bar cut off flat at the top and bottom
        const half = tt / 2 / Math.abs(uy);
        poly(ctx, [[x0 - half, y0], [x0 + half, y0], [x1 + half, y1], [x1 - half, y1]], color);
    } else poly(ctx, [[x0, y0], [x0 + ux * p + nx, y0 + uy * p + ny], [x1 - ux * p + nx, y1 - uy * p + ny], [x1, y1], [x1 - ux * p - nx, y1 - uy * p - ny], [x0 + ux * p - nx, y0 + uy * p - ny]], color);
}

function segments(table, { on, off, t = 17, halo, all = 'abcdefg', gap = 1.6, lean = 0, bg }) {
    return (ctx, name) => {
        if (bg) bg(ctx);
        ctx.save(); ctx.transform(1, 0, -lean, 1, lean * H / 2, 0);
        const cell = (g, t, lit) => {
            for (const id of all) segment(ctx, g, id, t, off, gap);
            const draw = () => { for (const id of lit) segment(ctx, g, id, t, on, gap); };
            if (halo) glow(ctx, halo, 14, draw); else draw();
        };
        if (isDigit(name)) cell([name, 27, 26, 81, 188], t, table[name]);
        else if (name === 'space') cell(['', 27, 26, 81, 188], t, '');
        else if (name === 'colon') for (const y of COLON) { const d = () => { ctx.fillStyle = on; ctx.fillRect(W / 2 - 9, y - 9, 18, 18); }; if (halo) glow(ctx, halo, 14, d); else d(); }
        else for (const g of layout(name, [36, 26, 63, 188])) {
            const lt = t * 0.68, c = g[0], small = [c, g[1], g[2], g[3], g[4]];
            if (table[c]) cell(small, lt, table[c]);
            else { const d = () => { for (const id of 'bcefhj') segment(ctx, small, id, lt, on, gap); }; if (halo) glow(ctx, halo, 14, d); else d(); }
        }
        ctx.restore();
    };
}

// Two stacked rings cut into quarters, with straight pieces to bridge them
function ringSegments(ctx, name) {
    const cx = W / 2, r = 43, y1 = 70, y2 = 170, t = 28, on = '#ffffff', off = '#181818';
    const arc = (cy, q, c) => { ctx.strokeStyle = c; ctx.lineWidth = t; ctx.lineCap = 'butt'; ctx.beginPath(); ctx.arc(cx, cy, r, q * Math.PI / 2 + 0.035, (q + 1) * Math.PI / 2 - 0.035); ctx.stroke(); };
    const bar = (x, a, b, c) => { ctx.fillStyle = c; ctx.fillRect(x - t / 2, a, t, b - a); };
    const parts = {
        A: (c) => arc(y1, 2, c), B: (c) => arc(y1, 3, c), C: (c) => arc(y1, 1, c), D: (c) => arc(y1, 0, c),
        E: (c) => arc(y2, 2, c), F: (c) => arc(y2, 3, c), G: (c) => arc(y2, 1, c), H: (c) => arc(y2, 0, c),
        L: (c) => bar(cx - r, y1 + 1.5, y2 - 1.5, c), R: (c) => bar(cx + r, y1 + 1.5, y2 - 1.5, c), I: (c) => bar(cx, 14, 226, c),
        U: (c) => { ctx.fillStyle = c; ctx.fillRect(cx - r - t / 2, y2 + r - t / 2, 2 * r + t, t); },
        T: (c) => { ctx.fillStyle = c; ctx.fillRect(cx - r - t / 2, y1 - r - t / 2, r + t / 2 - 1.5, t); },
        K: (c) => bar(cx + r, 14, 226, c),
    };
    const lit = { 0: 'ABLRGH', 1: 'I', 2: 'ABDEU', 3: 'ABDFHG', 4: 'ACDK', 5: 'ABCFHG', 6: 'ABLEFGH', 7: 'TBRH', 8: 'ABCDEFGH', 9: 'ABCDRHG' };
    if (isDigit(name) || name === 'space') {
        for (const p of 'ABCDEFGH') parts[p](off);
        // The lit parts, with a thin dark line around each so they read as segments
        for (const p of lit[name] || '') parts[p](on);
    } else if (name === 'colon') for (const y of COLON) disc(ctx, cx, y, 15, on);
    else for (const g of layout(name, [36, 28, 63, 184])) hard(ctx, g, on, 17, 'round');
}

// A 3 x 5 wall of tiles
const TILES = { 0: '111101101101111', 1: '010110010010111', 2: '111001111100111', 3: '111001011001111', 4: '101101111001001', 5: '111100111001111', 6: '111100111101111', 7: '111001001001001', 8: '111101111101111', 9: '111101111001111', A: '111101111101101', M: '101111111101101', P: '110101110100100' };
function tiles({ round, on, off, bevel }) {
    return (ctx, name) => {
        const wall = (ch, x0, y0, s) => {
            const bits = TILES[ch] || '0'.repeat(15), at = (x, y) => x >= 0 && y >= 0 && x < 3 && y < 5 && bits[y * 3 + x] === '1';
            for (let y = 0; y < 5; y++) for (let x = 0; x < 3; x++) {
                const lit = at(x, y), px = x0 + x * s + 1, py = y0 + y * s + 1, q = s - 2, R = round && lit ? s * 0.62 : 2;
                // Corners with nothing next to them are rounded off
                const r = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([dx, dy]) => (round && lit && !at(x + dx, y) && !at(x, y + dy) ? R : 1));
                const c = lit ? (typeof on === 'function' ? on(x, y, ch) : on) : off;
                ctx.fillStyle = c; ctx.beginPath(); ctx.roundRect(px, py, q, q, r); ctx.fill();
                if (lit && bevel) {
                    poly(ctx, [[px, py], [px + q, py], [px + q - 5, py + 5], [px + 5, py + 5], [px + 5, py + q - 5], [px, py + q]], 'rgba(255,255,255,0.35)');
                    poly(ctx, [[px + q, py + q], [px, py + q], [px + 5, py + q - 5], [px + q - 5, py + q - 5], [px + q - 5, py + 5], [px + q, py]], 'rgba(0,0,0,0.35)');
                }
            }
        };
        if (isDigit(name)) wall(name, 3, 13, 43);
        else if (name === 'space') wall('', 3, 13, 43);
        else if (name === 'colon') for (const y of COLON) { ctx.fillStyle = typeof on === 'function' ? on(1, 1, '1') : on; ctx.fillRect(W / 2 - 14, y - 14, 28, 28); }
        else { wall(name[0].toUpperCase(), 34, 8, 22); wall('M', 34, 124, 22); }
    };
}

// ---- Dots ----

// The 5x7 font as round lamps
function lamps({ color, off, r = 9.5, halo, hot, square = false }) {
    return (ctx, name) => {
        const put = (x, y, r, c, lit) => {
            const d = () => {
                let f = c;
                if (lit && hot) { f = ctx.createRadialGradient(x, y, 0, x, y, r); f.addColorStop(0, hot); f.addColorStop(1, c); }
                if (square) { ctx.fillStyle = f; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); } else disc(ctx, x, y, r, f);
            };
            if (lit && halo) glow(ctx, c, halo, d); else d();
        };
        const field = (ch, x0, y0, dx, dy, r) => {
            const lit = new Set();
            if (ch) forEachPixel(ch, (x, y) => lit.add(x + ',' + y));
            for (let y = 0; y < 7; y++) for (let x = 0; x < 5; x++) {
                const on = lit.has(x + ',' + y);
                if (on || off) put(x0 + x * dx, y0 + y * dy, r, on ? (typeof color === 'function' ? color(x, y, ch) : color) : off, on);
            }
        };
        const c = typeof color === 'function' ? color(1, 1, '1') : color;
        if (isDigit(name)) field(name, 19.5, 27, 24, 31, r);
        else if (name === 'space') field('', 19.5, 27, 24, 31, r);
        else if (name === 'colon') for (const y of COLON) put(W / 2, y, r * 1.2, c, true);
        else { field(name[0].toUpperCase(), 35.5, 12, 16, 16, r * 0.64); field('M', 35.5, 132, 16, 16, r * 0.64); }
    };
}

// Small round LEDs on a fine grid that fill a smooth digit
function ledFill(on, off, hot) {
    return (ctx, name) => {
        const m = document.createElement('canvas'); m.width = W; m.height = H;
        const mc = m.getContext('2d');
        for (const g of layout(name, [29, 29, 77, 182])) strokeGlyph(mc, g, '#fff', isDigit(name) ? 25 : 16);
        if (name === 'colon') for (const y of COLON) disc(mc, W / 2, y, 14, '#fff');
        const a = mc.getImageData(0, 0, W, H).data;
        for (let y = 5; y < H; y += 8) for (let x = 3.5; x < W; x += 8) {
            const lit = a[(y * W + Math.round(x)) * 4 + 3] > 100;
            if (!lit) { disc(ctx, x, y, 2.4, off); continue; }
            glow(ctx, on, 5, () => disc(ctx, x, y, 3.3, on)); disc(ctx, x - 0.6, y - 0.6, 1.5, hot);
        }
    };
}

// ---- Split flaps ----

function flap(card, ink, edge) {
    return (ctx, name) => {
        const x = 8, w = W - 16, mid = 120;
        const half = (y, h, top) => { ctx.fillStyle = top ? vertical(ctx, y, y + h, mix(card, '#ffffff', 0.1), card) : vertical(ctx, y, y + h, mix(card, '#000000', 0.28), mix(card, '#ffffff', 0.05)); ctx.beginPath(); ctx.roundRect(x, y, w, h, top ? [10, 10, 2, 2] : [2, 2, 10, 10]); ctx.fill(); };
        // The pack of flaps below, seen edge-on
        for (let i = 3; i > 0; i--) { ctx.fillStyle = mix(card, '#000000', 0.25 + i * 0.12); roundRect(ctx, x + i, 20, w - 2 * i, 208 + i * 3, 10); ctx.fill(); }
        half(14, mid - 15, true); half(mid + 1, 104, false);
        for (const g of layout(name, [38, 42, 59, 156])) hard(ctx, g, ink, isDigit(name) ? 19 : 14, 'round');
        if (name === 'colon') for (const y of [82, 158]) disc(ctx, W / 2, y, 12, ink);
        // The upper half throws a shadow on the lower; the gap and its hinges
        ctx.fillStyle = vertical(ctx, mid, mid + 22, 'rgba(0,0,0,0.45)', 'rgba(0,0,0,0)'); ctx.fillRect(x, mid, w, 22);
        ctx.fillStyle = '#000'; ctx.fillRect(x, mid - 1.5, w, 3);
        for (const hx of [x - 3, x + w - 6]) { ctx.fillStyle = vertical(ctx, mid - 11, mid + 11, '#f0f0f0', edge, '#303030'); roundRect(ctx, hx, mid - 11, 9, 22, 2); ctx.fill(); }
    };
}

// ---- Paper and colour ----

// A paper strip, turned over at every corner: the lengths meet along the fold, each shaded from it
function folded(light, dark) {
    return make({ angular: true, w: 26, draw(ctx, g, w) {
        const [ch, x, y, gw, gh] = g;
        for (const part of GLYPHS[ch].split(/(?=M)/)) {
            const pts = part.match(/-?[\d.]+ -?[\d.]+/g).map((p) => p.split(' ').map(Number)).map(([a, b]) => [x + a * gw / 100, y + b * gh / 170]);
            const closed = part.endsWith('Z'), n = pts.length, count = closed ? n : n - 1;
            const dir = (i) => { const a = pts[i % n], b = pts[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(b[0] - a[0]) / L, (b[1] - a[1]) / L]; };
            // The strip's two edges at point i: square at an end, halfway between both directions at a fold
            const edges = (i) => {
                const p = pts[i % n], end = !closed && (i === 0 || i === n - 1);
                const u = dir(end ? (i === 0 ? 0 : n - 2) : (i - 1 + n) % n), v = end ? u : dir(i % n);
                let mx = -(u[1] + v[1]), my = u[0] + v[0]; const L = Math.hypot(mx, my); mx /= L; my /= L;
                const k = Math.min(w * 0.95, w / 2 / (mx * -u[1] + my * u[0]));
                return [[p[0] + mx * k, p[1] + my * k], [p[0] - mx * k, p[1] - my * k]];
            };
            for (let i = 0; i < count; i++) {
                const a = pts[i], b = pts[(i + 1) % n], [a1, a2] = edges(i), [b1, b2] = edges(i + 1);
                const c = i % 2 ? slant(ctx, ...a, ...b, mix(dark, '#000000', 0.45), dark, mix(dark, light, 0.3)) : slant(ctx, ...a, ...b, mix(light, dark, 0.45), light, mix(light, '#ffffff', 0.15));
                poly(ctx, [a1, b1, b2, a2], c); ctx.strokeStyle = c; ctx.lineWidth = 0.7; ctx.stroke();
            }
        }
    } });
}

function gradientFace(pick) {
    return make({ w: 30, box: [31, 31, 73, 178], draw(ctx, g, w, rnd, name, i) {
        const [a, b] = pick(name, i);
        const pts = along(g, 1);
        // The colour runs along the stroke
        const total = pts.length;
        pts.forEach((p, k) => {
            disc(ctx, p.x, p.y, w / 2, mix(a, b, k / total));
        });
    } });
}
const PAIRS = [['#ff5f8f', '#ffb36b'], ['#36c5ff', '#4b5dff'], ['#ffd43a', '#ff7a2a'], ['#5ae68c', '#12a0a8'], ['#c06bff', '#ff5fb0'], ['#ff6a4a', '#d81e6a'], ['#8ef04a', '#1fb35a'], ['#6ae0ff', '#a070ff'], ['#ff9ad0', '#8a6bff'], ['#ffe27a', '#4ad0a0']];

// ---- Nixie tubes ----

function nixie({ color, hot, mesh, ghosts = true, glass = true, halo = 10 }) {
    return make({ box: [33, 42, 69, 158], w: 5.5, lw: 4.6, bg(ctx, name) {
        if (glass) {
            // The tube: a dome of dark glass on a base with pins
            ctx.fillStyle = across(ctx, 8, 127, '#14100f', '#050404', '#050404', '#1a1513');
            ctx.beginPath(); ctx.moveTo(8, 226); ctx.lineTo(8, 60); ctx.bezierCurveTo(8, 14, 40, 8, 60, 8); ctx.lineTo(75, 8); ctx.bezierCurveTo(95, 8, 127, 14, 127, 60); ctx.lineTo(127, 226); ctx.fill();
            blurred(ctx, 18, () => disc(ctx, W / 2, 125, 42, color + '55'));
        }
        // The other cathodes stacked behind, unlit
        if (ghosts && name !== 'colon') for (const d of '0123456789') if (d !== name) strokeGlyph(ctx, [d, 33 + (+d - 4.5) * 0.5, 42, 69, 158], mix(color, '#1a0f0a', 0.86), 1.3);
    }, draw(ctx, g, w) { neon(ctx, g, w, color, hot, halo); }, over(ctx) {
        if (mesh) hexGrid(ctx, 6.2, mesh, 0.8);
        if (!glass) return;
        line(ctx, [[17, 206], [17, 70]], 'rgba(255,255,255,0.22)', 3);
        ctx.strokeStyle = 'rgba(200,210,230,0.35)'; ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.moveTo(8, 226); ctx.lineTo(8, 60); ctx.bezierCurveTo(8, 14, 40, 8, 60, 8); ctx.lineTo(75, 8); ctx.bezierCurveTo(95, 8, 127, 14, 127, 60); ctx.lineTo(127, 226); ctx.stroke();
        ctx.fillStyle = vertical(ctx, 218, 238, '#4a4648', '#141214'); roundRect(ctx, 5, 218, 125, 20, 4); ctx.fill();
    } });
}

// A single tube in a panel, with four lamps that say the same in binary
function nixiePanel(ctx, name) {
    fillAll(ctx, slant(ctx, 0, 0, W, H, '#3c5a50', '#2a433b', '#1c302a'));
    for (const [x, y] of [[10, 10], [125, 10], [10, 230], [125, 230]]) { ball(ctx, x, y, 4.5, '#ffffff', '#a0a4a8', '#3a3c40'); line(ctx, [[x - 3, y - 1.5], [x + 3, y + 1.5]], '#2a2c30', 1.2); }
    ctx.fillStyle = '#b08a3a'; roundRect(ctx, 21, 18, 93, 160, 46); ctx.fill();
    ctx.fillStyle = '#0a0605'; roundRect(ctx, 27, 24, 81, 148, 40); ctx.fill();
    if (isDigit(name)) for (const d of '147') if (d !== name) strokeGlyph(ctx, [d, 45, 44, 45, 106], '#2a1610', 1.2);
    for (const g of layout(name, [45, 44, 45, 106])) neon(ctx, g, isDigit(name) ? 5 : 4, '#ff6a14', '#ffe2a8', 7);
    if (name === 'colon') for (const y of [76, 120]) { glow(ctx, '#ff6a14', 12, () => disc(ctx, W / 2, y, 6, '#ffb060')); }
    const n = isDigit(name) ? +name : { am: 0, pm: 15, colon: 0, space: 0 }[name];
    [8, 4, 2, 1].forEach((bit, i) => {
        const x = 28 + i * 26.5, lit = n & bit;
        disc(ctx, x, 200, 9, '#b08a3a');
        if (lit) glow(ctx, '#ff4a2a', 12, () => ball(ctx, x, 200, 7, '#fff0d8', '#ff5a30', '#c01808')); else ball(ctx, x, 200, 7, '#7a3a30', '#3a1210', '#180605');
        pixelText(ctx, String(bit), x, 222, 1.6, '#d8c890');
    });
}

// ---- Things with a story ----

function toyBlock(ctx, name) {
    // A wooden play cube, its number painted in the frame
    if (name === 'colon') { COLON.forEach((y, i) => { ball(ctx, W / 2, y, 16, '#fff0c8', i ? '#3a8ad0' : '#e0503a', i ? '#12305a' : '#6a1408'); }); return; }
    const c = ['#e0503a', '#3a8ad0', '#3aa85a', '#e8a21c', '#8a5ac8'][isDigit(name) ? +name % 5 : 1];
    const face = (x, y, s) => {
        poly(ctx, [[x, y], [x + 12, y - 12], [x + s + 12, y - 12], [x + s, y]], '#f8e0ae');
        poly(ctx, [[x + s, y], [x + s + 12, y - 12], [x + s + 12, y + s - 12], [x + s, y + s]], '#a87a42');
        ctx.fillStyle = slant(ctx, x, y, x + s, y + s, '#f2d096', '#dcae68'); ctx.fillRect(x, y, s, s);
        ctx.strokeStyle = 'rgba(140,90,36,0.35)'; ctx.lineWidth = 1;
        for (let i = 1; i < 9; i++) { ctx.beginPath(); ctx.moveTo(x, y + i * s / 9); ctx.bezierCurveTo(x + s * 0.3, y + i * s / 9 - 5, x + s * 0.6, y + i * s / 9 + 6, x + s, y + i * s / 9 - 2); ctx.stroke(); }
        ctx.strokeStyle = c; ctx.lineWidth = 5; roundRect(ctx, x + 7, y + 7, s - 14, s - 14, 8); ctx.stroke();
    };
    const letters = isLetters(name) ? name.toUpperCase() : '';
    if (letters) [0, 1].forEach((i) => { face(16, 20 + i * 112, 92); strokeGlyph(ctx, [letters[i], 42, 42 + i * 112, 40, 48], c, 10); });
    else {
        // One tall block
        poly(ctx, [[6, 26], [18, 12], [130, 12], [118, 26]], '#f8e0ae'); poly(ctx, [[118, 26], [130, 12], [130, 216], [118, 232]], '#a87a42');
        ctx.fillStyle = slant(ctx, 6, 26, 118, 232, '#f2d096', '#dcae68'); ctx.fillRect(6, 26, 112, 206);
        ctx.strokeStyle = 'rgba(140,90,36,0.35)'; ctx.lineWidth = 1.1;
        for (let i = 1; i < 12; i++) { const y = 26 + i * 17; ctx.beginPath(); ctx.moveTo(6, y); ctx.bezierCurveTo(40, y - 7, 78, y + 8, 118, y - 3); ctx.stroke(); }
        ctx.strokeStyle = c; ctx.lineWidth = 6; roundRect(ctx, 15, 35, 94, 188, 11); ctx.stroke();
        if (isDigit(name)) { shifted(ctx, 1.5, 2, () => strokeGlyph(ctx, [name, 38, 66, 48, 126], 'rgba(90,50,10,0.5)', 17)); strokeGlyph(ctx, [name, 38, 66, 48, 126], c, 17); }
    }
}

function robot(ctx, name) {
    const cx = W / 2;
    if (name === 'colon') { for (const y of COLON) { ball(ctx, cx, y, 13, '#ffffff', '#9ab0c0', '#33424e'); disc(ctx, cx, y, 5, '#3affd0'); } return; }
    line(ctx, [[cx, 34], [cx, 16]], '#8a9aa8', 3.5);
    glow(ctx, '#ff6a4a', 12, () => ball(ctx, cx, 13, 6.5, '#ffe0d0', '#ff6a4a', '#8a1a08'));
    // Head
    ctx.fillStyle = vertical(ctx, 32, 92, '#dfe9f0', '#8fa4b4'); roundRect(ctx, 27, 32, 81, 58, 18); ctx.fill();
    for (const s of [-1, 1]) { ctx.fillStyle = '#6a7e8e'; roundRect(ctx, cx + s * 44 - 5, 48, 10, 24, 4); ctx.fill(); }
    ctx.fillStyle = '#0c1a24'; roundRect(ctx, 36, 42, 63, 34, 12); ctx.fill();
    for (const s of [-1, 1]) glow(ctx, '#3affd0', 8, () => { ctx.fillStyle = '#8affea'; if (name === 'space') ctx.fillRect(cx + s * 15 - 7, 58, 14, 3); else { roundRect(ctx, cx + s * 15 - 5, 50, 10, 17, 5); ctx.fill(); } });
    // Body with the screen, arms, feet
    ctx.fillStyle = '#5a6c7a'; ctx.fillRect(cx - 12, 90, 24, 9);
    for (const s of [-1, 1]) { line(ctx, [[cx + s * 58, 118], [cx + s * 62, 172]], '#7a90a0', 9); disc(ctx, cx + s * 62, 178, 7, '#ff9a3a'); ctx.fillStyle = '#5a6c7a'; roundRect(ctx, cx + s * 27 - 15, 226, 30, 12, 5); ctx.fill(); }
    ctx.fillStyle = vertical(ctx, 98, 228, '#dfe9f0', '#7f95a6'); roundRect(ctx, 14, 98, 107, 130, 18); ctx.fill();
    ctx.fillStyle = '#06141a'; roundRect(ctx, 24, 108, 87, 110, 10); ctx.fill();
    for (const g of layout(name, [44, 122, 47, 82])) { glow(ctx, '#3affd0', 10, () => strokeGlyph(ctx, g, '#4affd8', isDigit(name) ? 11 : 7)); }
}

function cat(ctx, name) {
    const cx = W / 2, fur = '#e88a2e', dark = '#b05c12', cream = '#ffe9cc';
    const yarn = (y) => { ball(ctx, cx, y, 17, '#a8dcff', '#3a88d8', '#103058'); ctx.strokeStyle = 'rgba(210,236,255,0.7)'; ctx.lineWidth = 1.5; for (const k of [0.3, 0.65]) { ctx.beginPath(); ctx.ellipse(cx, y, 16, 16 * k, 0.6, 0, Math.PI * 2); ctx.stroke(); } };
    if (name === 'colon') { COLON.forEach(yarn); return; }
    // Tail, body, ears, head
    ctx.strokeStyle = fur; ctx.lineWidth = 13; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(108, 214); ctx.bezierCurveTo(142, 200, 128, 168, 122, 150); ctx.stroke();
    ctx.fillStyle = fur; ctx.beginPath(); ctx.moveTo(24, 234); ctx.bezierCurveTo(4, 160, 24, 96, cx, 96); ctx.bezierCurveTo(111, 96, 131, 160, 111, 234); ctx.fill();
    for (const s of [-1, 1]) { poly(ctx, [[cx + s * 40, 58], [cx + s * 38, 8], [cx + s * 8, 32]], fur); poly(ctx, [[cx + s * 34, 44], [cx + s * 33, 20], [cx + s * 17, 32]], '#ffb8a0'); }
    ctx.fillStyle = fur; ctx.beginPath(); ctx.ellipse(cx, 62, 43, 36, 0, 0, Math.PI * 2); ctx.fill();
    for (const dx of [-11, 0, 11]) line(ctx, [[cx + dx, 28], [cx + dx * 0.8, 40]], dark, 4);
    for (const s of [-1, 1]) {
        const ex = cx + s * 17;
        if (name === 'space') line(ctx, [[ex - 8, 60], [ex, 64], [ex + 8, 60]], '#3a1e08', 2.5);
        else { ctx.fillStyle = '#d8f07a'; ctx.beginPath(); ctx.ellipse(ex, 60, 8.5, 9.5, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#14100a'; ctx.beginPath(); ctx.ellipse(ex, 60, 3.4, 8, 0, 0, Math.PI * 2); ctx.fill(); disc(ctx, ex + 2, 56, 2, '#fff'); }
        for (const k of [0, 1]) line(ctx, [[cx + s * 14, 78 + k * 4], [cx + s * 46, 74 + k * 9]], '#fff4e4', 1.2);
    }
    ctx.fillStyle = cream; ctx.beginPath(); ctx.ellipse(cx, 80, 13, 9, 0, 0, Math.PI * 2); ctx.fill();
    poly(ctx, [[cx - 4, 74], [cx + 4, 74], [cx, 79]], '#d0506a'); line(ctx, [[cx - 6, 84], [cx - 2, 85], [cx, 80], [cx + 2, 85], [cx + 6, 84]], '#5a2c10', 1.5);
    // The number on its bib
    ctx.fillStyle = cream; ctx.beginPath(); ctx.ellipse(cx, 168, 39, 58, 0, 0, Math.PI * 2); ctx.fill();
    line(ctx, [[cx - 32, 101], [cx, 109], [cx + 32, 101]], '#d0283a', 7); ball(ctx, cx, 113, 6, '#fff8c8', '#f0c030', '#7a5208');
    for (const g of layout(name, [cx - 20, 134, 40, 68])) strokeGlyph(ctx, g, '#7a3408', isDigit(name) ? 11 : 6.5);
    for (const s of [-1, 1]) { ctx.fillStyle = cream; ctx.beginPath(); ctx.ellipse(cx + s * 20, 233, 15, 7, 0, 0, Math.PI * 2); ctx.fill(); }
}

function testCard(ctx, name) {
    const cx = W / 2, cy = H / 2;
    fillAll(ctx, '#5c6068');
    for (let x = cx % 15; x < W; x += 15) { ctx.fillStyle = '#c8ccd4'; ctx.fillRect(x, 0, 1, H); }
    for (let y = 0; y < H; y += 15) ctx.fillRect(0, y, W, 1);
    ['#c8c8c8', '#c8c820', '#20c0c8', '#20c030', '#c030c0', '#c82828', '#2838c8'].forEach((c, i) => { ctx.fillStyle = c; ctx.fillRect(7 + i * 17.3, 14, 17.5, 32); });
    for (let i = 0; i < 6; i++) { const v = Math.round(i * 51).toString(16).padStart(2, '0'); ctx.fillStyle = '#' + v + v + v; ctx.fillRect(7 + i * 20.2, 194, 20.5, 16); }
    for (let i = 0; i < 40; i++) { ctx.fillStyle = i % 2 ? '#fff' : '#000'; ctx.fillRect(7 + i * 3.03, 212, 3.03, 15); }
    disc(ctx, cx, cy, 63, '#f0f2f4'); disc(ctx, cx, cy, 60, '#101216');
    ctx.strokeStyle = '#f0f2f4'; ctx.lineWidth = 1; for (const r of [54, 51]) { ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.stroke(); }
    for (let i = 0; i < 60; i++) { const a = i * Math.PI / 30; line(ctx, [[cx + 54 * Math.cos(a), cy + 54 * Math.sin(a)], [cx + (i % 5 ? 57 : 60) * Math.cos(a), cy + (i % 5 ? 57 : 60) * Math.sin(a)]], '#f0f2f4', 1); }
    for (const g of layout(name, isDigit(name) ? [cx - 22, cy - 36, 44, 72] : [cx - 34, cy - 22, 68, 44], { across: true, gap: 0.26 })) hard(ctx, g, '#ffffff', isDigit(name) ? 13 : 8, 'round');
    if (name === 'colon') for (const y of [cy - 17, cy + 17]) disc(ctx, cx, y, 8, '#fff');
}

function meadow(ctx, name, rnd = rng('meadow' + name)) {
    fillAll(ctx, vertical(ctx, 0, H, '#58b0ea', '#a8dcf4', '#dff4e0'));
    blurred(ctx, 4, () => { for (const [x, y, r] of [[24, 24, 13], [40, 20, 17], [58, 26, 12], [104, 44, 13], [120, 40, 16]]) disc(ctx, x, y, r, 'rgba(255,255,255,0.9)'); });
    ctx.fillStyle = '#4a9a3a'; ctx.beginPath(); ctx.ellipse(50, 238, 100, 34, 0, 0, Math.PI * 2); ctx.fill();
    const flower = (x, y, r, petal, heart) => {
        const t = rnd() * 6;
        for (let i = 0; i < 6; i++) { const a = t + i * Math.PI / 3; ctx.save(); ctx.translate(x + Math.cos(a) * r * 0.62, y + Math.sin(a) * r * 0.62); ctx.rotate(a); ctx.fillStyle = i % 2 ? petal : mix(petal, '#ffffff', 0.2); ctx.beginPath(); ctx.ellipse(0, 0, r * 0.52, r * 0.33, 0, 0, Math.PI * 2); ctx.fill(); ctx.restore(); }
        ball(ctx, x, y, r * 0.34, '#fff4b0', heart, '#8a5204');
    };
    const colors = ['#e8347a', '#ffffff', '#f0502a', '#9a4ad8', '#ffd02a'];
    const bloom = (g, digit) => {
        strokeGlyph(ctx, g, '#1f6a24', digit ? 19 : 13);
        for (const p of along(g, 3)) { const a = rnd() * 6.3; line(ctx, [[p.x, p.y], [p.x + Math.cos(a) * 12, p.y + Math.sin(a) * 12]], rnd() < 0.5 ? '#2f8a30' : '#1c5c20', 2.5); }
        along(g, digit ? 14.5 : 12).forEach((p, i) => flower(p.x, p.y, digit ? 11 : 8.5, colors[i % 5], '#f0b01c'));
    };
    for (const g of layout(name, [31, 32, 73, 166])) bloom(g, isDigit(name));
    if (name === 'colon') for (const y of COLON) flower(W / 2, y, 20, '#e8347a', '#f0b01c');
    for (let i = 0; i < 150; i++) { const x = rnd() * W, l = 14 + rnd() * 24; line(ctx, [[x, H], [x + (rnd() - 0.5) * 12, H - l]], ['#2f7a28', '#4a9a3a', '#6ab84a'][i % 3], 1.8); }
    for (let i = 0; i < 6; i++) flower(8 + i * 24 + rnd() * 6, 222 + rnd() * 10, 5, colors[i % 5], '#f0b01c');
}

// Counting rods: one to five upright, a rod across standing for five more
function rods(ctx, name) {
    const rod = (a, b) => {
        glow(ctx, 'rgba(255,60,30,0.7)', 9, () => line(ctx, [a, b], '#8a120a', 11));
        line(ctx, [a, b], '#e0301c', 8); line(ctx, [[a[0] - 1.5, a[1] - 1], [b[0] - 1.5, b[1] - 1]], '#ff9a78', 2);
    };
    const cx = W / 2;
    if (isDigit(name)) {
        const n = +name, up = n > 5 ? n - 5 : n, top = n > 5 ? 74 : 38;
        if (n === 0) { ctx.strokeStyle = '#e0301c'; ctx.lineWidth = 9; glow(ctx, 'rgba(255,60,30,0.8)', 9, () => { ctx.beginPath(); ctx.arc(cx, 110, 42, 0, Math.PI * 2); ctx.stroke(); }); }
        for (let i = 0; i < up; i++) { const x = cx + (i - (up - 1) / 2) * 23; rod([x, top], [x, 182]); }
        if (n > 5) rod([16, 44], [119, 44]);
        pixelText(ctx, name, cx, 218, 4, '#a84a30');
    } else if (name === 'colon') for (const y of COLON) rod([cx - 5, y], [cx + 5, y]);
    else if (isLetters(name)) for (const g of layout(name, [30, 30, 75, 176])) { glow(ctx, 'rgba(255,60,30,0.7)', 9, () => strokeGlyph(ctx, g, '#8a120a', 11)); strokeGlyph(ctx, g, '#e0301c', 8); }
}

function runeStone(ctx, name) {
    const rnd = rng('stone');
    // A standing stone with moss, the digit cut in and glowing faintly
    const edge = [[20, 236], [10, 170], [13, 90], [26, 36], [52, 10], [86, 7], [112, 30], [124, 92], [126, 172], [116, 236]];
    ctx.save(); trace(ctx, edge); ctx.closePath(); ctx.clip();
    fillAll(ctx, slant(ctx, 0, 0, W, H, '#8c9296', '#5e6468', '#33383c'));
    for (let i = 0; i < 900; i++) disc(ctx, rnd() * W, rnd() * H, 0.5 + rnd() * 1.8, rnd() < 0.5 ? 'rgba(20,24,28,0.25)' : 'rgba(210,216,220,0.16)');
    for (let i = 0; i < 260; i++) { const x = rnd() * W; disc(ctx, x, 238 - rnd() * rnd() * 70, 1.5 + rnd() * 3.5, ['rgba(74,110,40,0.7)', 'rgba(110,148,56,0.55)'][i % 2]); }
    line(ctx, [[96, 6], [88, 26], [98, 40]], 'rgba(20,24,28,0.7)', 1.5); line(ctx, [[10, 196], [30, 188], [36, 204]], 'rgba(20,24,28,0.7)', 1.5);
    ctx.restore();
    const cut = (g, w) => {
        shifted(ctx, 1.6, 1.8, () => hard(ctx, g, '#c0c8cc', w)); hard(ctx, g, '#0c1418', w);
        glow(ctx, '#38d8ff', 10, () => hard(ctx, g, '#5ae4ff', w * 0.42));
    };
    for (const g of layout(name, [40, 48, 55, 140])) cut(straight(g), isDigit(name) ? 13 : 9);
    if (name === 'colon') for (const y of COLON) cut(['a.', W / 2 - 7, y - 7, 14, 14], 14);
}

function comic(ctx, name) {
    const cx = W / 2, cy = 118, c = [['#ffd21a', '#e8342a'], ['#38b8f0', '#ffd21a'], ['#ff6aa0', '#38b8f0'], ['#7ad83a', '#e8342a']][isDigit(name) ? +name % 4 : 1];
    fillAll(ctx, c[1]);
    for (let i = 0; i < 24; i += 2) { const a = i * Math.PI / 12, b = a + Math.PI / 12; poly(ctx, [[cx, cy], [cx + 260 * Math.cos(a), cy + 260 * Math.sin(a)], [cx + 260 * Math.cos(b), cy + 260 * Math.sin(b)]], mix(c[1], '#ffffff', 0.35)); }
    // Printer's dots, growing towards the bottom
    for (let y = 100, k = 0; y < H + 6; y += 6, k++) for (let x = (k % 2) * 3.5; x < W + 4; x += 7) disc(ctx, x, y, Math.max(0, (y - 100) / 140) * 2.8, 'rgba(20,20,60,0.4)');
    const burst = [];
    for (let i = 0; i < 28; i++) { const a = i * Math.PI / 14 - 0.1, r = i % 2 ? 0.8 : 1; burst.push([cx + 68 * r * Math.cos(a), cy + 112 * r * Math.sin(a)]); }
    trace(ctx, burst); ctx.closePath(); ctx.fillStyle = '#fff'; ctx.fill(); ctx.strokeStyle = '#141420'; ctx.lineWidth = 4; ctx.lineJoin = 'miter'; ctx.stroke();
    const word = (g, w) => { shifted(ctx, 4, 5, () => hard(ctx, g, '#141420', w + 7, 'round')); hard(ctx, g, '#141420', w + 7, 'round'); hard(ctx, g, c[0], w, 'round'); shifted(ctx, -w * 0.2, -w * 0.2, () => hard(ctx, g, 'rgba(255,255,255,0.6)', 2.5)); };
    for (const g of layout(name, [42, 54, 51, 126])) word(g, isDigit(name) ? 19 : 13);
    if (name === 'colon') for (const y of [90, 146]) { disc(ctx, cx, y, 16, '#141420'); disc(ctx, cx, y, 12, c[0]); }
}

// A pixel digit in space, a rocket on its way past the planets: the higher the digit, the further it is
const SPRITES = {
    rocket: ['...1...', '..111..', '..1.1..', '..111..', '.11111.', '11.1.11'],
    ringed: ['...111...', '..11111..', '111111111', '..11111..', '...111...'],
    moon: ['.111.', '11.11', '11111', '1.111', '.111.'],
};
function sprite(ctx, rows, cx, y, s, color) {
    ctx.fillStyle = color;
    rows.forEach((r, j) => [...r].forEach((b, i) => { if (b === '1') ctx.fillRect(Math.round(cx - r.length * s / 2) + i * s, y + j * s, s, s); }));
}
function pixelRocket(ctx, name) {
    const at = (x) => { ctx.fillStyle = x; };
    if (name === 'colon') { for (const y of COLON) { at('#4ab8ff'); ctx.fillRect(W / 2 - 11, y - 11, 22, 22); } return; }
    stars(ctx, rng('rocket' + name), 40, H);
    const block = (ch, x0, y0, s) => forEachPixel(ch, (x, y) => { at(vertical(ctx, y0, y0 + 7 * s, '#6affff', '#4a8aff', '#d050ff')); ctx.fillRect(x0 + x * s, y0 + y * s, s, s); at('rgba(255,255,255,0.35)'); ctx.fillRect(x0 + x * s, y0 + y * s, s, 2.5); });
    if (isDigit(name)) block(name, 20, 42, 19);
    else if (isLetters(name)) { block(name[0].toUpperCase(), 40, 42, 11); block('M', 40, 127, 11); }
    sprite(ctx, SPRITES.ringed, 25, 10, 4, '#ffb04a'); sprite(ctx, SPRITES.moon, 113, 9, 4, '#c8ccd8');
    const x = 16 + (isDigit(name) ? +name : 5) * 11.4;
    sprite(ctx, SPRITES.rocket, x, 200, 3, '#f0f4ff'); at('#ff7a2a'); ctx.fillRect(x - 4.5, 219, 9, 5); at('#ffe04a'); ctx.fillRect(x - 1.5, 219, 3, 12);
}

function deco(ctx, name) {
    const cx = W / 2, gold = vertical(ctx, 0, H, '#fff0b8', '#c8942c', '#ffe08a', '#a87418');
    fillAll(ctx, '#06100e');
    ctx.strokeStyle = gold; ctx.lineWidth = 2.5; ctx.strokeRect(5, 5, W - 10, H - 10); ctx.lineWidth = 1; ctx.strokeRect(10, 10, W - 20, H - 20);
    // Rising sun above, stepped tower below
    ctx.save(); ctx.beginPath(); ctx.rect(11, 11, W - 22, H - 22); ctx.clip();
    for (let i = 0; i <= 14; i++) { const a = Math.PI + i * Math.PI / 14; line(ctx, [[cx + 14 * Math.cos(a), 50 + 14 * Math.sin(a)], [cx + (i % 2 ? 34 : 44) * Math.cos(a), 50 + (i % 2 ? 34 : 44) * Math.sin(a)]], '#d8a83c', 1.6); }
    disc(ctx, cx, 50, 9, gold); ctx.fillStyle = '#06100e'; ctx.fillRect(11, 50, W - 22, 12); ctx.fillStyle = gold; ctx.fillRect(20, 51, W - 40, 2);
    for (let i = 0; i < 5; i++) { ctx.strokeStyle = gold; ctx.lineWidth = 1.6; ctx.strokeRect(cx - 50 + i * 10, 222 - i * 7, 100 - i * 20, 30); }
    ctx.restore();
    for (const g of layout(name, [44, 70, 47, 106])) {
        // Thick on one side, a hairline beside it
        const w = isDigit(name) ? 10 : 7;
        shifted(ctx, 2.5, 0, () => hard(ctx, g, gold, w, 'round')); shifted(ctx, -w * 0.9, 0, () => hard(ctx, g, gold, 1.6, 'round'));
    }
    if (name === 'colon') for (const y of [100, 146]) poly(ctx, [[cx, y - 11], [cx + 8, y], [cx, y + 11], [cx - 8, y]], gold);
}

function seal(ctx, name) {
    const rnd = rng('seal' + name);
    fillAll(ctx, '#f2e8d4');
    for (let i = 0; i < 300; i++) { const x = rnd() * W, y = rnd() * H; line(ctx, [[x, y], [x + rnd() * 9, y + rnd() * 3]], 'rgba(150,124,84,0.16)', 0.8); }
    layer(ctx, (c) => {
        c.fillStyle = '#c0281c'; c.beginPath(); c.ellipse(W / 2, H / 2, 58, 104, 0, 0, Math.PI * 2); c.fill();
        c.globalCompositeOperation = 'destination-out';
        c.strokeStyle = '#000'; c.lineWidth = 3; c.beginPath(); c.ellipse(W / 2, H / 2, 50, 96, 0, 0, Math.PI * 2); c.stroke();
        for (const g of layout(name, isDigit(name) ? [38, 62, 59, 116] : [38, 52, 59, 136])) strokeGlyph(c, isDigit(name) ? ['k' + g[0], ...g.slice(1)] : g, '#000', isDigit(name) ? 10 : 8);
        if (name === 'colon') for (const y of COLON) disc(c, W / 2, y, 11, '#000');
        // Where the ink didn't take
        for (let i = 0; i < 420; i++) disc(c, rnd() * W, rnd() * H, rnd() * 1.3, `rgba(0,0,0,${0.3 + rnd() * 0.6})`);
    });
    if (isDigit(name)) strokeGlyph(ctx, [name, 113, 208, 12, 20], '#5a4428', 2.6);
}

function retroWindow(ctx, name) {
    fillAll(ctx, vertical(ctx, 0, H, '#ffb0d8', '#c8a0f0', '#80d8f0'));
    // Checkered floor running off
    for (let i = 0; i < 8; i++) { const y = 196 + i * i * 0.95, h = 1.9 * i + 1; for (let k = -9; k < 9; k++) if ((k + i) % 2 === 0) { const f = (yy) => 9 + (yy - 190) * 0.55; poly(ctx, [[W / 2 + k * f(y), y], [W / 2 + (k + 1) * f(y), y], [W / 2 + (k + 1) * f(y + h), y + h], [W / 2 + k * f(y + h), y + h]], 'rgba(255,255,255,0.75)'); } }
    const x = 9, y = 24, w = 117, h = 168;
    ctx.fillStyle = 'rgba(70,30,110,0.35)'; ctx.fillRect(x + 6, y + 6, w, h);
    ctx.fillStyle = '#d0ccd8'; ctx.fillRect(x, y, w, h); line(ctx, [[x, y + h], [x, y], [x + w, y]], '#fff', 2); line(ctx, [[x, y + h], [x + w, y + h], [x + w, y]], '#5a5468', 2);
    ctx.fillStyle = across(ctx, x, x + w, '#6a3ad0', '#f070c0'); ctx.fillRect(x + 4, y + 4, w - 8, 15);
    for (let i = 0; i < 3; i++) { ctx.fillStyle = '#d0ccd8'; ctx.fillRect(x + w - 17 - i * 13, y + 6, 11, 11); }
    line(ctx, [[x + w - 14, y + 9], [x + w - 9, y + 14]], '#2a2438', 1.5); line(ctx, [[x + w - 9, y + 9], [x + w - 14, y + 14]], '#2a2438', 1.5); ctx.strokeStyle = '#2a2438'; ctx.strokeRect(x + w - 27.5, y + 8.5, 6, 6); ctx.fillStyle = '#2a2438'; ctx.fillRect(x + w - 41, y + 13, 6, 2);
    ctx.fillStyle = '#1c1240'; ctx.fillRect(x + 6, y + 23, w - 12, h - 29);
    for (const g of layout(name, [44, 62, 47, 112])) { const s = isDigit(name) ? 15 : 10; shifted(ctx, 3.5, 3.5, () => strokeGlyph(ctx, g, '#30c8e8', s)); strokeGlyph(ctx, g, vertical(ctx, 60, 176, '#fff0f8', '#ff80c8', '#e050b0'), s); }
    if (name === 'colon') for (const yy of [98, 140]) { disc(ctx, W / 2 + 3, yy + 3, 9, '#30c8e8'); disc(ctx, W / 2, yy, 9, '#ff90d0'); }
}

function terminal(ctx, name) {
    fillAll(ctx, '#0a1ea0');
    ctx.strokeStyle = '#b8c4f0'; ctx.lineWidth = 2; ctx.strokeRect(7, 21, W - 14, H - 42); ctx.lineWidth = 1; ctx.strokeRect(11, 25, W - 22, H - 50);
    ctx.fillStyle = '#b8c4f0'; ctx.fillRect(0, 0, W, 13); ctx.fillRect(0, H - 13, W, 13);
    ctx.fillStyle = '#0a1ea0'; for (let i = 0; i < 3; i++) ctx.fillRect(8 + i * 28, 5, 18, 3); for (let i = 0; i < 4; i++) ctx.fillRect(8 + i * 32, H - 8, 20, 3);
    const block = (ch, x0, y0, sx, sy) => { for (const pass of [0, 1]) forEachPixel(ch, (x, y) => { ctx.fillStyle = pass ? '#fff27a' : '#04093c'; ctx.fillRect(x0 + x * sx + (pass ? 0 : 5), y0 + y * sy + (pass ? 0 : 5), sx, sy); }); };
    if (isDigit(name)) block(name, 27, 50, 16, 20);
    else if (isLetters(name)) { block(name[0].toUpperCase(), 42, 42, 10, 10); block('M', 42, 128, 10, 10); }
    else if (name === 'colon') for (const y of COLON) { ctx.fillStyle = '#04093c'; ctx.fillRect(W / 2 - 6, y - 6, 22, 22); ctx.fillStyle = '#fff27a'; ctx.fillRect(W / 2 - 11, y - 11, 22, 22); }
    if (name !== 'colon') { ctx.fillStyle = '#ffffff'; ctx.fillRect(20, 203, 10, 4); }
}

function gingerbread(ctx, name) {
    const rnd = rng('ginger' + name);
    const cookie = (g, w) => {
        const icing = (color, width, wave) => { for (const l of new Set(along(g, 2).map((p) => p.line))) for (const s of [-1, 1]) { const pts = along(g, 2).filter((p) => p.line === l).map((p) => { const o = s * w * 0.33 + Math.sin(p.s * 0.42) * wave; return [p.x - Math.sin(p.a) * o, p.y + Math.cos(p.a) * o]; }); line(ctx, pts, color, width); } };
        shifted(ctx, 2, 3, () => strokeGlyph(ctx, g, '#4a2208', w + 1)); strokeGlyph(ctx, g, '#8a4a1c', w);
        painted(ctx, g, w - 3, (c) => { fillAll(c, vertical(c, g[2], g[2] + g[4], '#d08a48', '#b46c30')); for (let i = 0; i < 700; i++) disc(c, rnd() * W, rnd() * H, 0.4 + rnd() * 1.1, rnd() < 0.5 ? 'rgba(90,44,12,0.35)' : 'rgba(255,214,150,0.3)'); });
        icing('#fff8f0', 2.6, 1.6);
        along(g, w * 0.92).forEach((p, i) => { const c = ['#e0283a', '#2f9a4a', '#f0b428'][i % 3]; ball(ctx, p.x, p.y, w * 0.15, '#ffffff', c, mix(c, '#000000', 0.6)); });
    };
    for (const g of layout(name, [29, 29, 77, 182])) cookie(g, isDigit(name) ? 33 : 23);
    if (name === 'colon') for (const y of COLON) { disc(ctx, W / 2 + 2, y + 3, 19, '#4a2208'); disc(ctx, W / 2, y, 19, '#c07a3a'); ctx.strokeStyle = '#fff8f0'; ctx.lineWidth = 2.6; ctx.beginPath(); for (let i = 0; i <= 60; i++) { const a = i * Math.PI / 30, r = 13 + Math.sin(i * 1.25) * 1.6; ctx.lineTo(W / 2 + r * Math.cos(a), y + r * Math.sin(a)); } ctx.stroke(); ball(ctx, W / 2, y, 5, '#fff', '#e0283a', '#5a0810'); }
}

// ---- The faces ----

const calligraphy = (color) => make({ w: 1, box: [32, 40, 71, 160], draw(ctx, g, w, rnd, name) {
    // A flat pen held at 40 degrees
    const k = isDigit(name) ? 9 : 6, dx = Math.cos(-0.7) * k, dy = Math.sin(-0.7) * k, c = color(name);
    for (const p of along(g, 0.7)) poly(ctx, [[p.x - dx, p.y - dy], [p.x + dx, p.y + dy], [p.x + dx + 1.4, p.y + dy + 2.4], [p.x - dx + 1.4, p.y - dy + 2.4]], c);
}, dot(ctx, x, y) { poly(ctx, [[x, y - 13], [x + 11, y], [x, y + 13], [x - 11, y]], color('1')); } });
const HUES = ['#ff5a4a', '#ff9a2a', '#ffd83a', '#a8e83a', '#3ad86a', '#2ad8c0', '#3aa8ff', '#6a7aff', '#b46aff', '#ff6ac8'];
const plain = (width, angular, color) => make({ w: width, angular, box: [34, 34, 67, 172], draw(ctx, g, w, rnd, name) { (angular ? hard : strokeGlyph)(ctx, g, color(name), w); } });
const white = () => '#ffffff';

function glitch(bg, a, b, body) {
    return make({ w: 24, box: [32, 34, 71, 172], bg(ctx) { if (bg) bg(ctx); }, draw(ctx, g, w, rnd) {
        // The digit in slices, some knocked sideways
        const c = document.createElement('canvas'); c.width = W; c.height = H;
        const cc = c.getContext('2d');
        shifted(cc, -4.5, 1, () => hard(cc, g, a, w, 'round')); shifted(cc, 4.5, -1, () => hard(cc, g, b, w, 'round')); hard(cc, g, body, w, 'round');
        for (let y = 0; y < H;) { const h = 5 + Math.floor(rnd() * 20), dx = rnd() < 0.36 ? Math.round((rnd() - 0.5) * 26) : 0; ctx.drawImage(c, 0, y, W, h, dx, y, W, h); y += h; }
    } });
}

function wires(ctx, g, rnd, digit, node, color) {
    const pts = along(g, digit ? 23 : 17).map((p) => [p.x + (rnd() - 0.5) * 5, p.y + (rnd() - 0.5) * 5, p.line]);
    return { pts, draw() { for (let i = 1; i < pts.length; i++) if (pts[i][2] === pts[i - 1][2]) line(ctx, [pts[i - 1], pts[i]], color, 2.6); if (GLYPHS[g[0]].endsWith('Z')) line(ctx, [pts[pts.length - 1], pts[0]], color, 2.6); pts.forEach(node); } };
}

const LIBRARY = {
    // One version of each, made to be coloured with the fork's Color button. Glowing faces are pure red, hue
    // 0, so the Hue slider reads as the colour you get and the white-hot parts stay white; flat ones are
    // white, for the Strength slider.
    // Segments
    seg7: segments(SEVEN, { on: '#ff2424', off: '#260404', halo: 'rgba(255,30,30,0.75)', t: 15, lean: 0.07 }),
    seg7_bold: segments(SEVEN, { on: '#ffffff', off: '#161616', t: 25, gap: 1.2 }),
    seg14: segments(FOURTEEN, { on: '#ffffff', off: '#161616', t: 19, all: 'abcdefGHhijklm' }),
    seg_rings: ringSegments,
    tiles_round: tiles({ round: true, on: '#ffffff', off: '#151515' }),
    tiles_mosaic: tiles({ on: (x, y, ch) => HUES[(x * 3 + y * 2 + (ch.charCodeAt(0) % 10)) % 10], off: '#17181c', bevel: true }),
    // Plain lettering
    angular: plain(17, true, white),
    flat_pen: calligraphy(white),
    soft_line: plain(14, false, white),
    // Dots
    dots: lamps({ color: '#ffffff', r: 11.6 }),
    led_board: lamps({ color: '#ff2828', off: '#220606', halo: 10, hot: '#ffd8d8', square: true, r: 9.5 }),
    led_fine: ledFill('#ff2828', '#220707', '#ffd8d8'),
    honeycomb: make({ w: 27, draw(ctx, g, w) {
        painted(ctx, g, w, (c) => { fillAll(c, vertical(c, 0, H, '#ffe27a', '#ffb01c', '#e87a08')); hexGrid(c, 6.5, '#5a2a02', 2.2); });
    }, bg(ctx) { hexGrid(ctx, 6.5, '#1f1403', 1.4); } }),
    // Mechanical and nixie
    split_flap: flap('#24262a', '#f4f2ea', '#9a9a9a'),
    nixie_tube: nixie({ color: '#ff5a14', hot: '#ffe0a0' }),
    nixie_mesh: nixie({ color: '#ff3a10', hot: '#ffcf80', mesh: 'rgba(0,0,0,0.75)', glass: false, halo: 13 }),
    nixie_panel: nixiePanel,
    filament: make({ w: 2.4, lw: 2.2, box: [32, 34, 71, 172], draw(ctx, g, w, rnd) {
        // A coiled wire, glowing
        blurred(ctx, 9, () => strokeGlyph(ctx, g, 'rgba(255,130,20,0.75)', 12));
        const pts = along(g, 0.8), coil = (l) => pts.filter((p) => p.line === l).map((p) => [p.x - Math.sin(p.a) * Math.sin(p.s * 1.15) * 5, p.y + Math.cos(p.a) * Math.sin(p.s * 1.15) * 5]);
        for (const l of new Set(pts.map((p) => p.line))) { line(ctx, coil(l), '#ff9a28', w); line(ctx, coil(l), '#fff2c0', 1); }
    } }),
    // Neon
    neon_tube: make({ w: 8, lw: 6, draw(ctx, g, w) { neon(ctx, g, w, '#ff1c1c', '#ffecec', 10); } }),
    neon_double: make({ w: 9, lw: 6, box: [31, 32, 73, 176], bg(ctx) { bricks(ctx, rng('b'), '#150f22', '#0a0712', 13, 30); }, draw(ctx, g, w) {
        shifted(ctx, 5, 5, () => neon(ctx, g, w * 0.55, '#2ad0ff', '#e8fcff', 7)); shifted(ctx, -4, -4, () => neon(ctx, g, w * 0.7, '#ff2ac0', '#ffe8f8', 8));
    } }),
    neon_square: make({ w: 7, lw: 5, angular: true, draw(ctx, g, w) {
        blurred(ctx, 9, () => hard(ctx, g, '#ff7a1a', w * 2.4)); blurred(ctx, 3, () => hard(ctx, g, '#ff7a1a', w * 1.5)); hard(ctx, g, '#ff9a3a', w); hard(ctx, g, '#fff2d8', w * 0.45);
    } }),
    neon_circuit: make({ w: 6, lw: 5, angular: true, draw(ctx, g, w, rnd, name) {
        const c = isDigit(name) ? HUES[(+name * 3 + 6) % 10] : '#2ad8c0';
        blurred(ctx, 7, () => hard(ctx, g, c, w * 2)); hard(ctx, g, c, w); hard(ctx, g, '#ffffff', w * 0.3);
        // Pads where the track ends
        const pts = along(g, 2);
        for (const p of g[0] === 'a.' ? [] : [pts[0], pts[pts.length - 1]]) { glow(ctx, c, 8, () => disc(ctx, p.x, p.y, w * 1.35, c)); disc(ctx, p.x, p.y, w * 0.6, '#000'); }
    } }),
    neon_contours: make({ w: 10, lw: 7, box: [36, 36, 63, 168], draw(ctx, g, w) {
        // Outlines around outlines: draw wide, cut out, draw again
        [['#4a2aff', 3.9], ['#c02aff', 2.7], ['#ff2a9a', 1.5]].forEach(([c, k]) => { glow(ctx, c, 5, () => strokeGlyph(ctx, g, c, w * k + 2.6)); strokeGlyph(ctx, g, '#000', w * k); });
        strokeGlyph(ctx, g, '#ffd8f0', w * 0.4);
    } }),
    synth_grid: make({ w: 13, lw: 9, box: [33, 28, 69, 132], bg(ctx) {
        fillAll(ctx, vertical(ctx, 0, 184, '#04060c', '#06222a'));
        ctx.save(); ctx.beginPath(); ctx.rect(0, 182, W, 58); ctx.clip(); fillAll(ctx, '#021014');
        for (let i = -9; i <= 9; i++) line(ctx, [[W / 2 + i * 9, 182], [W / 2 + i * 42, 240]], '#1a9a94', 1.2);
        for (let i = 0; i < 7; i++) line(ctx, [[0, 182 + i * i * 1.6], [W, 182 + i * i * 1.6]], '#1a9a94', 1.2);
        ctx.restore(); glow(ctx, '#6affe8', 8, () => line(ctx, [[0, 182], [W, 182]], '#aafff0', 1.8));
    }, draw(ctx, g, w) {
        glow(ctx, '#2affe0', 12, () => strokeGlyph(ctx, g, '#4affe4', w + 4)); strokeGlyph(ctx, g, '#04181a', w - 1);
        strokeGlyph(ctx, g, '#0e4a4a', w * 0.3);
    } }),
    hologram: make({ w: 20, lw: 13, box: [38, 24, 59, 132], bg(ctx) {
        const cx = W / 2;
        poly(ctx, [[cx - 26, 206], [cx + 26, 206], [132, 10], [3, 10]], vertical(ctx, 206, 10, 'rgba(40,190,255,0.5)', 'rgba(40,120,255,0)'));
        for (const [ry, y, c] of [[13, 212, '#1a3a5a'], [10, 207, '#2ac8ff'], [6, 206, '#d8f8ff']]) { ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(cx, y, ry * 3.9, ry, 0, 0, Math.PI * 2); ctx.fill(); }
        ctx.fillStyle = '#10202e'; ctx.beginPath(); ctx.ellipse(cx, 222, 52, 14, 0, 0, Math.PI); ctx.fill();
    }, draw(ctx, g, w) {
        blurred(ctx, 8, () => strokeGlyph(ctx, g, 'rgba(60,150,255,0.7)', w + 6));
        for (let i = 9; i > 0; i--) shifted(ctx, i * 0.7, i * 0.9, () => strokeGlyph(ctx, g, mix('#5a28d8', '#1a5ad0', i / 9), w));
        painted(ctx, g, w, (c) => { fillAll(c, vertical(c, 24, 160, '#e0fbff', '#58c8ff', '#a068ff')); c.fillStyle = 'rgba(10,40,110,0.35)'; for (let y = 0; y < H; y += 4) c.fillRect(0, y, W, 1.5); });
    } }),
    // Paper, paint, metal
    folded_ribbon: folded('#ffa03a', '#c0206a'),
    gradient_run: gradientFace((name, i) => PAIRS[isDigit(name) ? +name : 3 + i]),
    toy_block: toyBlock,
    steel_plate: make({ w: 28, lw: 20, angular: true, box: [31, 31, 73, 178], draw(ctx, g, w, rnd, name) {
        shifted(ctx, 3, 4, () => hard(ctx, g, '#101214', w)); hard(ctx, g, '#4a5058', w);
        painted(ctx, g, w - 3, (c) => { fillAll(c, slant(c, 0, 0, W, H, '#f0f3f6', '#98a0a8', '#dfe4e8', '#7c848c')); for (let i = 0; i < 420; i++) { const y = rnd() * H, x = rnd() * W; line(c, [[x, y], [x + 8 + rnd() * 26, y]], rnd() < 0.5 ? 'rgba(255,255,255,0.22)' : 'rgba(40,46,52,0.18)', 0.7); } }, hard);
        const pts = along(g, name === 'colon' ? 99 : 34);
        if (name !== 'colon') for (const p of pts) { ball(ctx, p.x, p.y, w * 0.13, '#ffffff', '#8a929a', '#2a2e34'); }
    } }),
    splatter: make({ w: 24, lw: 16, draw(ctx, g, w, rnd) {
        const drop = (x, y, r) => disc(ctx, x, y, r, '#f4f4f0');
        for (const p of along(g, 2)) drop(p.x + (rnd() - 0.5) * 4, p.y + (rnd() - 0.5) * 4, w * (0.36 + rnd() * 0.16));
        for (const p of along(g, 5)) if (rnd() < 0.7) { const a = rnd() * 6.3, d = w * (0.6 + rnd() * rnd() * 1.1); drop(p.x + Math.cos(a) * d, p.y + Math.sin(a) * d, 0.6 + rnd() * rnd() * 4); }
        for (const p of along(g, 26)) if (rnd() < 0.5) { const l = 14 + rnd() * 26; line(ctx, [[p.x, p.y], [p.x, p.y + l]], '#f4f4f0', 2.6); drop(p.x, p.y + l, 2.6); }
        for (const p of along(g, 3)) if (rnd() < 0.55) { const a = rnd() * 6.3, d = rnd() * w * 0.45; disc(ctx, p.x + Math.cos(a) * d, p.y + Math.sin(a) * d, rnd() * rnd() * 3, '#000'); }
    } }),
    ink_brush: make({ w: 22, lw: 14, box: [34, 36, 67, 160], bg(ctx, name, rnd) {
        fillAll(ctx, '#f4eedd'); for (let i = 0; i < 260; i++) { const x = rnd() * W, y = rnd() * H; line(ctx, [[x, y], [x + rnd() * 12, y + (rnd() - 0.5) * 4]], 'rgba(140,120,80,0.13)', 0.8); }
        blurred(ctx, 3, () => { ctx.fillStyle = 'rgba(60,70,84,0.28)'; ctx.beginPath(); ctx.moveTo(0, 228); ctx.lineTo(34, 196); ctx.lineTo(58, 214); ctx.lineTo(96, 184); ctx.lineTo(W, 222); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill(); });
        disc(ctx, 112, 26, 12, '#d0382a');
    }, draw(ctx, g, w, rnd) {
        // Heavy at the start, dry at the end: hairs that run out one by one
        const pts = along(g, 1), n = pts.length;
        for (let h = 0; h < 46; h++) { const o = (h / 45 - 0.5) * w, stop = n * (0.62 + rnd() * 0.5), a = 0.55 + rnd() * 0.45; let run = []; const flush = () => { if (run.length > 1) line(ctx, run, `rgba(18,16,20,${a})`, 1.1); run = []; };
            pts.forEach((p, i) => { const k = 0.62 + 0.38 * Math.abs(Math.sin(p.a + 0.6)); if (i > stop || (i && pts[i - 1].line !== p.line) || (i > n * 0.6 && rnd() < 0.03)) flush(); if (i <= stop) run.push([p.x - Math.sin(p.a) * o * k, p.y + Math.cos(p.a) * o * k]); }); flush(); }
    }, dot(ctx, x, y) { ctx.fillStyle = '#121014'; ctx.beginPath(); ctx.ellipse(x, y, 13, 10, -0.5, 0, Math.PI * 2); ctx.fill(); } }),
    seal_red: seal,
    // Street
    spray_wall: make({ w: 22, lw: 14, box: [32, 40, 71, 156], bg(ctx) { bricks(ctx, rng('wall'), '#a4553a', '#5c3a30'); }, draw(ctx, g, w, rnd) {
        blurred(ctx, 5, () => strokeGlyph(ctx, g, 'rgba(255,240,120,0.55)', w + 16));
        for (const p of along(g, 30)) if (rnd() < 0.45) { const l = w * 0.7 + 8 + rnd() * 20; line(ctx, [[p.x, p.y + w * 0.6], [p.x, p.y + l]], '#1a1420', 2.6); }
        strokeGlyph(ctx, g, '#1a1420', w + 11); strokeGlyph(ctx, g, '#ffffff', w + 4);
        painted(ctx, g, w, (c) => { fillAll(c, vertical(c, 34, 204, '#4af0e0', '#3a8aff', '#a03af0')); for (let i = 0; i < 26; i++) disc(c, rnd() * W, 110 + rnd() * 90, 2 + rnd() * 5, 'rgba(255,255,255,0.2)'); });
        shifted(ctx, -w * 0.22, -w * 0.22, () => strokeGlyph(ctx, g, 'rgba(255,255,255,0.7)', 2.4));
    } }),
    chrome_bubble: make({ w: 28, lw: 19, box: [34, 36, 67, 160], bg(ctx) { fillAll(ctx, '#1a1c22'); const r = rng('c'); for (let i = 0; i < 700; i++) disc(ctx, r() * W, r() * H, r() * 1.6, 'rgba(255,255,255,0.05)'); }, draw(ctx, g, w) {
        strokeGlyph(ctx, g, '#ff3a8a', w + 14); strokeGlyph(ctx, g, '#0a0a10', w + 7);
        const c = vertical(ctx, g[2] - w / 2, g[2] + g[4] + w / 2, '#ffffff', '#8ab8e8', '#e8f4ff', '#28303c', '#8a96a8', '#ffffff', '#6a7a90');
        strokeGlyph(ctx, g, c, w); shifted(ctx, -w * 0.18, -w * 0.2, () => strokeGlyph(ctx, g, 'rgba(255,255,255,0.8)', w * 0.12));
    } }),
    stencil: make({ w: 24, lw: 16, box: [34, 36, 67, 168], bg(ctx) {
        fillAll(ctx, slant(ctx, 0, 0, W, H, '#a8a69e', '#8c8a84')); const r = rng('concrete'); for (let i = 0; i < 1100; i++) disc(ctx, r() * W, r() * H, r() * 1.7, r() < 0.5 ? 'rgba(40,40,36,0.14)' : 'rgba(255,255,250,0.14)');
        for (const x of [16, 119]) for (const y of [20, 220]) { disc(ctx, x, y, 5, '#6a6862'); disc(ctx, x, y + 1, 3.6, '#4c4a46'); }
    }, draw(ctx, g, w, rnd) {
        blurred(ctx, 3, () => hard(ctx, g, 'rgba(200,70,10,0.4)', w + 5, 'round'));
        layer(ctx, (c) => {
            hard(c, g, '#d8500c', w, 'round'); c.globalCompositeOperation = 'destination-out';
            // The bridges that hold a stencil together
            c.fillStyle = '#000'; if (g[0] !== '.') for (const k of [0.27, 0.73]) c.fillRect(0, g[2] + g[4] * k - 2.6, W, 5.2);
            for (let i = 0; i < 500; i++) disc(c, rnd() * W, rnd() * H, rnd() * 1.1, `rgba(0,0,0,${rnd() * 0.7})`);
        });
    }, dot(ctx, x, y) { disc(ctx, x, y, 13, '#d8500c'); } }),
    slime_drip: make({ w: 25, lw: 17, box: [33, 28, 69, 150], bg(ctx) { fillAll(ctx, vertical(ctx, 0, H, '#1a0630', '#32104e')); }, draw(ctx, g, w, rnd) {
        const drips = along(g, 11).filter(() => g[0] !== '.' && rnd() < 0.5).map((p) => [p.x, p.y, w * 0.5 + 8 + rnd() * 26, 3.5 + rnd() * 3.5]);
        const body = (c, grow, dx, dy) => shifted(ctx, dx, dy, () => { strokeGlyph(ctx, g, c, w + grow); for (const [x, y, l, r] of drips) { line(ctx, [[x, y], [x, y + l]], c, r * 1.3 + grow); disc(ctx, x, y + l, r + grow / 2, c); } });
        glow(ctx, 'rgba(140,255,40,0.5)', 14, () => body('#2a6a08', 6, 0, 0)); body('#7ae01c', 0, 0, 0);
        shifted(ctx, -w * 0.18, -w * 0.2, () => { strokeGlyph(ctx, g, '#c8ff6a', w * 0.24); }); for (const [x, y, l, r] of drips) disc(ctx, x - r * 0.3, y + l - r * 0.3, r * 0.32, '#f4ffd8');
    }, over(ctx) { ctx.fillStyle = '#7ae01c'; ctx.beginPath(); ctx.moveTo(0, H); ctx.lineTo(0, 226); for (let x = 0; x <= W; x += 27) ctx.quadraticCurveTo(x + 13, x % 54 ? 232 : 214, x + 27, 226); ctx.lineTo(W, H); ctx.fill(); } }),
    // Graphic
    sliced: make({ w: 26, lw: 18, draw(ctx, g, w) {
        const c = document.createElement('canvas'); c.width = W; c.height = H; hard(c.getContext('2d'), g, '#fff', w, 'round');
        // One slanted cut, the two halves slid along it
        const cut = (up, dx, dy) => { ctx.save(); ctx.beginPath(); const y = g[2] + g[4] / 2; if (up) { ctx.moveTo(0, 0); ctx.lineTo(W, 0); ctx.lineTo(W, y - 24); ctx.lineTo(0, y + 20); } else { ctx.moveTo(0, H); ctx.lineTo(W, H); ctx.lineTo(W, y - 18); ctx.lineTo(0, y + 26); } ctx.clip(); ctx.drawImage(c, dx, dy); ctx.restore(); };
        if (g[0] === '.') { ctx.drawImage(c, 0, 0); strokeGlyph(ctx, g, '#fff', w); return; }
        cut(true, 4, -1.3); cut(false, -4, 1.3);
    } }),
    speed_lines: make({ w: 24, lw: 16, box: [40, 36, 66, 168], draw(ctx, g, w, rnd) {
        for (let i = 34; i > 0; i--) shifted(ctx, -i, 0, () => hard(ctx, g, `rgba(150,170,200,${0.05 * (1 - i / 34)})`, w, 'round'));
        painted(ctx, g, w, (c) => { fillAll(c, '#ffffff'); c.fillStyle = '#000'; for (let y = 0; y < H; y += 9) c.fillRect(0, y, 38 + ((y * 7) % 23), 2.4); }, (c, gg, col, ww) => hard(c, gg, col, ww, 'round'));
        for (let i = 0; i < 12; i++) { const y = 30 + rnd() * 180, x = rnd() * 30; line(ctx, [[x, y], [x + 10 + rnd() * 16, y]], 'rgba(200,215,240,0.35)', 1); }
    } }),
    blueprint: make({ w: 20, lw: 14, box: [34, 40, 67, 160], bg(ctx) {
        fillAll(ctx, '#0c3a78'); for (let i = 0; i < 25; i++) { ctx.fillStyle = i % 4 ? 'rgba(150,200,255,0.13)' : 'rgba(150,200,255,0.3)'; ctx.fillRect(i * 10 + 7, 0, 1, H); ctx.fillRect(0, i * 10, W, 1); }
    }, draw(ctx, g, w, rnd, name) {
        const [, x, y, gw, gh] = g; strokeGlyph(ctx, g, '#e8f4ff', w + 3); strokeGlyph(ctx, g, '#12468c', w);
        ctx.save(); ctx.setLineDash([7, 3, 1.5, 3]); ctx.lineCap = 'butt'; ctx.strokeStyle = '#8ac4ff'; ctx.lineWidth = 1.2; ctx.stroke(glyphPath(g)); ctx.restore();
        if (!isDigit(name)) return;
        // Its measurements
        const e = w / 2 + 2, yy = y + gh + e + 9, xx = x - e - 8;
        line(ctx, [[x - e, yy], [x + gw + e, yy]], '#c8e4ff', 1); line(ctx, [[xx, y - e], [xx, y + gh + e]], '#c8e4ff', 1);
        for (const q of [x - e, x + gw + e]) line(ctx, [[q - 3, yy + 3], [q + 3, yy - 3]], '#fff', 1.4); for (const q of [y - e, y + gh + e]) line(ctx, [[xx - 3, q + 3], [xx + 3, q - 3]], '#fff', 1.4);
    } }),
    constellation: make({ w: 4, box: [30, 34, 75, 172], bg(ctx, name) { fillAll(ctx, vertical(ctx, 0, H, '#02030c', '#0a0f2c')); stars(ctx, rng('night' + name), 90, H); blurred(ctx, 14, () => { ctx.fillStyle = 'rgba(90,70,190,0.28)'; ctx.beginPath(); ctx.ellipse(70, 120, 24, 130, 0.5, 0, Math.PI * 2); ctx.fill(); }); }, draw(ctx, g, w, rnd, name) {
        wires(ctx, g, rnd, isDigit(name), ([x, y], i) => glow(ctx, '#8ab8ff', 11, () => { const r = i % 3 ? 3.2 : 5; disc(ctx, x, y, r, '#ffffff'); if (i % 3 === 0) { line(ctx, [[x - r * 2, y], [x + r * 2, y]], '#fff', 1); line(ctx, [[x, y - r * 2], [x, y + r * 2]], '#fff', 1); } }), 'rgba(150,185,255,0.75)').draw();
    } }),
    wire_mesh: make({ w: 26, lw: 18, draw(ctx, g, w, rnd, name) {
        // Edges of a net of triangles over the stroke
        const pts = along(g, w * 0.62), side = pts.map((p, i) => { const o = (i % 2 ? 1 : -1) * w / 2; return [p.x - Math.sin(p.a) * o, p.y + Math.cos(p.a) * o, p.line]; });
        if (name === 'colon') { ctx.strokeStyle = '#fff'; ctx.lineWidth = 1.6; const [x, y] = [pts[0].x, pts[0].y], hex = []; for (let i = 0; i < 6; i++) hex.push([x + 13 * Math.cos(i * 1.0472), y + 13 * Math.sin(i * 1.0472)]); hex.forEach((p, i) => { line(ctx, [p, hex[(i + 1) % 6]], '#fff', 1.6); line(ctx, [p, [x, y]], '#8a94a4', 1); disc(ctx, ...p, 2.4, '#fff'); }); return; }
        for (let i = 1; i < side.length; i++) { if (side[i][2] === side[i - 1][2]) line(ctx, [side[i - 1], side[i]], '#8a9ab0', 1.3); if (i > 1 && side[i][2] === side[i - 2][2]) line(ctx, [side[i - 2], side[i]], '#ffffff', 2.2); }
        if (GLYPHS[g[0]].endsWith('Z')) { const n = side.length; line(ctx, [side[n - 1], side[0]], '#8a9ab0', 1.3); line(ctx, [side[n - 2], side[0]], '#fff', 2.2); line(ctx, [side[n - 1], side[1]], '#fff', 2.2); }
        for (const p of side) disc(ctx, p[0], p[1], 2.6, '#ffffff');
    } }),
    iridescent: make({ w: 32, lw: 22, box: [32, 32, 71, 176], draw(ctx, g, w, rnd) {
        // Soap-film colours that follow the curve of the tube
        const [, x, y] = g; glow(ctx, 'rgba(160,120,255,0.5)', 10, () => strokeGlyph(ctx, g, '#2a1a5a', w));
        const n = 15; for (let i = 0; i <= n; i++) { const t = i / n; shifted(ctx, -w * 0.1 * t, -w * 0.12 * t, () => strokeGlyph(ctx, g, slant(ctx, x, y, x + 60, y + 180, ...[0, 1, 2, 3, 4, 5, 6, 7].map((k) => `hsl(${(k * 74 + i * 26) % 360},92%,${42 + 26 * Math.sin(t * 2.6 + k)}%)`)), Math.max(1.5, w * (1 - t * 0.92)))); }
        blurred(ctx, 0.8, () => shifted(ctx, -w * 0.2, -w * 0.24, () => strokeGlyph(ctx, g, 'rgba(255,255,255,0.75)', w * 0.09)));
    } }),
    glitch_shift: glitch(null, '#ff2a4a', '#1ae0ff', '#ffffff'),
    glitch_dusk: glitch((ctx) => { fillAll(ctx, vertical(ctx, 0, H, '#12083a', '#5a1478', '#e8387a')); ctx.fillStyle = 'rgba(0,0,0,0.16)'; for (let y = 0; y < H; y += 4) ctx.fillRect(0, y, W, 1.5); }, '#ff50c0', '#40f0ff', '#fff6fa'),
    sunset_stripes: make({ w: 24, lw: 16, box: [34, 36, 67, 160], bg(ctx) {
        fillAll(ctx, '#140a26'); disc(ctx, W / 2, 128, 64, vertical(ctx, 64, 192, '#ffe04a', '#ff7a3a', '#e0287a')); ctx.fillStyle = '#140a26'; for (let i = 0; i < 6; i++) ctx.fillRect(0, 138 + i * 10, W, 1.5 + i * 1.1);
    }, draw(ctx, g, w) { shifted(ctx, 4, 4, () => hard(ctx, g, '#0a0414', w + 8, 'round')); hard(ctx, g, '#0a0414', w + 8, 'round'); hard(ctx, g, '#ffffff', w + 1, 'round'); [['#1ac8d8', 0.72], ['#ffffff', 0.4], ['#ff4a8a', 0.24]].forEach(([c, k]) => hard(ctx, g, c, w * k, 'round')); } }),
    party_shapes: make({ w: 23, lw: 15, box: [36, 40, 63, 156], bg(ctx, name) {
        fillAll(ctx, '#fdf3e4'); const r = rng('shapes' + name), cs = ['#ff5a7a', '#1ab8b0', '#ffc42a', '#4a5ae0'];
        const spots = [[18, 20], [66, 14], [116, 24], [14, 78], [122, 88], [14, 150], [122, 156], [20, 216], [68, 226], [116, 214]];
        spots.forEach(([x, y], i) => { const c = cs[Math.floor(r() * 4)]; ctx.save(); ctx.translate(x, y); ctx.rotate(r() * 6); if (i % 5 === 0) poly(ctx, [[0, -9], [9, 7], [-9, 7]], c); else if (i % 5 === 1) line(ctx, [[-14, 0], [-9, -6], [-4, 0], [1, -6], [6, 0], [11, -6]], c, 3); else if (i % 5 === 2) { ctx.strokeStyle = c; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(0, 0, 7, 0, 6.3); ctx.stroke(); } else if (i % 5 === 3) { for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) disc(ctx, a * 6, b * 6, 1.7, c); } else { line(ctx, [[-7, 0], [7, 0]], c, 4); line(ctx, [[0, -7], [0, 7]], c, 4); } ctx.restore(); });
    }, draw(ctx, g, w, rnd, name) {
        const i = isDigit(name) ? +name : 1, c = ['#ff5a7a', '#1ab8b0', '#4a5ae0'][i % 3];
        shifted(ctx, 5, 5, () => hard(ctx, g, '#1a1a2a', w + 5, 'round'));
        hard(ctx, g, '#1a1a2a', w + 5, 'round'); hard(ctx, g, c, w, 'round');
    } }),
    hatched: make({ w: 24, lw: 16, draw(ctx, g, w) {
        const c = slant(ctx, 0, 20, W, 220, '#7a5cff', '#ff3ad8', '#ff8a5a');
        hard(ctx, g, c, w + 4, 'round'); hard(ctx, g, '#000', w - 1, 'round');
        painted(ctx, g, w - 6, (cc) => { cc.globalCompositeOperation = 'source-in'; cc.strokeStyle = c; cc.lineWidth = 3.6; cc.beginPath(); for (let i = -H; i < W; i += 6) { cc.moveTo(i, H); cc.lineTo(i + H, 0); } cc.stroke(); }, (cc, gg, col, ww) => hard(cc, gg, col, ww, 'round'));
    } }),
    low_poly: make({ w: 30, lw: 20, box: [32, 32, 71, 176], draw(ctx, g, w, rnd, name) {
        painted(ctx, g, w, (c) => {
            const S = 17, P = []; for (let y = -1; y < H / S + 2; y++) { P.push([]); for (let x = -1; x < W / S + 2; x++) P[y + 1].push([(x + rnd() * 0.75) * S, (y + rnd() * 0.75) * S]); }
            const base = isDigit(name) ? +name * 36 : 200;
            for (let y = 0; y + 1 < P.length; y++) for (let x = 0; x + 1 < P[y].length; x++) for (const t of [[P[y][x], P[y][x + 1], P[y + 1][x]], [P[y][x + 1], P[y + 1][x + 1], P[y + 1][x]]]) { const col = `hsl(${(base + t[0][1] * 0.45 + rnd() * 24) % 360},85%,${38 + rnd() * 34}%)`; poly(c, t, col); c.strokeStyle = col; c.lineWidth = 0.8; c.stroke(); }
        });
    } }),
    pixel_echo: (ctx, name) => {
        // A pixel digit in outlines that spread like rings in water
        const set = new Set(), put = (ch, x0, y0, k) => forEachPixel(ch, (x, y) => { for (let j = 0; j < k; j++) for (let i = 0; i < k; i++) set.add((x0 + x * k + i) + ',' + (y0 + y * k + j)); });
        if (isDigit(name)) put(name, 4, 9, 3); else if (isLetters(name)) { put(name[0].toUpperCase(), 9, 6, 1); put('M', 9, 24, 1); } else if (name === 'colon') for (const y of [14, 25]) for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) set.add((10 + i) + ',' + (y + j));
        const s = 6; let ring = set; const cs = ['#fff27a', '#000000', '#2ae06a', '#000000', '#0f7a4a', '#000000', '#0a3a2a']; const all = new Set(set);
        cs.forEach((c, k) => { ctx.fillStyle = c; for (const p of ring) { const [x, y] = p.split(',').map(Number); ctx.fillRect(x * s - 3, y * s - 3, s, s); } if (k === cs.length - 1) return; const next = new Set(); for (const p of ring) { const [x, y] = p.split(',').map(Number); for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const q = (x + dx) + ',' + (y + dy); if (!all.has(q)) { all.add(q); next.add(q); } } } ring = next; });
    },
    magnetic_ink: make({ w: 9, lw: 7, angular: true, box: [28, 32, 79, 176], draw(ctx, g, w, rnd, name) {
        hard(ctx, g, '#38e06a', w);
        if (name === 'colon') { hard(ctx, g, '#38e06a', w * 1.6); return; }
        // Heavy blocks on the lower right, for a machine to read
        for (const p of along(g, 1.5)) { const up = Math.abs(Math.sin(p.a)) > 0.9, fx = (p.x - g[1]) / g[3], fy = (p.y - g[2]) / g[4]; if (up && ((fx > 0.5 && fy > 0.56) || (fx < 0.3 && fy < 0.4))) { ctx.fillStyle = '#38e06a'; ctx.fillRect(p.x - w * 1.15, p.y - 1.5, w * 2.3, 3); } }
    } }),
    // Scenes and characters
    robot, cat, comic, meadow, pixel_rocket: pixelRocket, test_card: testCard, counting_rods: rods, rune_stone: runeStone,
    deco_sunrise: deco, retro_window: retroWindow, blue_terminal: terminal, gingerbread_icing: gingerbread,
};
LIBRARY.nixie_kanji = (ctx, name) => {
    const tube = { color: '#ff6a1a', hot: '#ffe4a8', ghosts: false };
    if (!isDigit(name)) { nixie(tube)(ctx, name); return; }
    nixie(tube)(ctx, 'space');
    neon(ctx, ['k' + name, 32, 42, 71, 150], 5, tube.color, tube.hot, 8);
};
// A different face for every digit
const BAG = ['iridescent', 'filament', 'low_poly', 'gingerbread_icing', 'folded_ribbon', 'chrome_bubble', 'neon_contours', 'steel_plate', 'honeycomb', 'gradient_run'];
LIBRARY.mixed_bag = (ctx, name) => LIBRARY[isDigit(name) ? BAG[+name] : 'low_poly'](ctx, name);

Object.assign(FACES, LIBRARY);
window.FACE_NAMES = Object.keys(FACES);
window.LIBRARY_NAMES = Object.keys(LIBRARY);
