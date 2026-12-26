/*
 * A small lettering engine for the styles-*.js faces: skeleton digits drawn with any pen. A style says how
 * wide the line is at each point, how the ends look and how the whole digit is bent, so one skeleton can be a
 * fashion-magazine serif, a wood type, a blackletter or a wobbly brush.
 *
 * style = {
 *   set    skeletons: '' round, 'a' straight lines, 's' rounded squares, 'g' circles and lines
 *   w      line width, or (p, g) => width; p has x, y, a (direction), s, t (0-1 along the line), v (0-1 down)
 *   ends   'round' (default) or 'flat'
 *   pen    [angle, half width, thickness]: a flat pen instead of w
 *   serif  [width, height] of a bar on upright ends
 *   ball   radius of a dot on the other ends
 *   warp   (x, y, p, g) => [x, y]
 *   box    [x, y, w, h] of a digit; dot: radius of the colon's dots; square: square dots
 * }
 */
'use strict';

const sq = {
    0: 'M26 0L74 0Q100 0 100 26L100 144Q100 170 74 170L26 170Q0 170 0 144L0 26Q0 0 26 0Z',
    1: 'M22 30Q46 24 58 0L58 170',
    2: 'M0 34L0 26Q0 0 26 0L74 0Q100 0 100 26L100 58Q100 84 74 84L26 84Q0 84 0 110L0 170L100 170',
    3: 'M0 28L0 26Q0 0 26 0L74 0Q100 0 100 26L100 56Q100 82 74 82L34 82L74 82Q100 82 100 108L100 144Q100 170 74 170L26 170Q0 170 0 144L0 140',
    4: 'M14 0L0 96Q0 118 22 118L100 118M74 62L74 170',
    5: 'M94 0L4 0L4 72L74 72Q100 72 100 98L100 144Q100 170 74 170L26 170Q0 170 0 144L0 138',
    6: 'M96 24Q94 0 70 0L26 0Q0 0 0 26L0 144Q0 170 26 170L74 170Q100 170 100 144L100 102Q100 76 74 76L4 76',
    7: 'M0 0L100 0L100 20Q100 40 84 64Q48 118 46 170',
    8: 'M28 80Q4 80 4 56L4 24Q4 0 28 0L72 0Q96 0 96 24L96 56Q96 80 72 80L28 80Q0 80 0 108L0 142Q0 170 28 170L72 170Q100 170 100 142L100 108Q100 80 72 80Z',
    9: 'M4 146Q6 170 30 170L74 170Q100 170 100 144L100 26Q100 0 74 0L26 0Q0 0 0 26L0 68Q0 94 26 94L96 94',
    A: 'M0 170L0 34Q0 0 34 0L66 0Q100 0 100 34L100 170M0 100L100 100',
    M: 'M0 170L0 26Q0 0 26 0Q50 0 50 26L50 110M50 26Q50 0 74 0Q100 0 100 26L100 170',
    P: 'M0 170L0 0L70 0Q100 0 100 30L100 66Q100 96 70 96L0 96',
};
const geo = {
    0: 'M0 50A50 50 0 0 1 100 50L100 120A50 50 0 0 1 0 120Z',
    1: 'M22 26L56 0L56 170',
    2: 'M0 50A50 50 0 0 1 100 50Q100 76 78 98L4 170L100 170',
    3: 'M8 0L92 0L46 66A52 52 0 1 1 2 136',
    4: 'M70 170L70 0L0 120L100 120',
    5: 'M88 0L22 0L10 74A52 52 0 1 1 4 146',
    6: 'M78 0L8 94M0 120A50 50 0 1 0 100 120A50 50 0 1 0 0 120Z',
    7: 'M0 0L100 0L30 170',
    8: 'M12 38A38 38 0 1 0 88 38A38 38 0 1 0 12 38ZM3 123A47 47 0 1 0 97 123A47 47 0 1 0 3 123Z',
    9: 'M0 50A50 50 0 1 0 100 50A50 50 0 1 0 0 50ZM92 76L22 170',
    A: 'M0 170L50 0L100 170M22 112L78 112',
    M: 'M0 170L0 0L50 90L100 0L100 170',
    P: 'M0 170L0 0L54 0A48 48 0 0 1 54 96L0 96',
};
for (const k in sq) GLYPHS['s' + k] = sq[k];
for (const k in geo) GLYPHS['g' + k] = geo[k];

const CX = W / 2, CY = H / 2, TAU = Math.PI * 2;
const style = (o) => ({ set: '', w: 20, box: [32, 32, 71, 176], ...o });
const num = (n, other = 5) => (isDigit(n) ? +n : other);
const contrast = (thick, thin) => (p) => thin + (thick - thin) * Math.abs(Math.sin(p.a)) ** 1.4;

const trackCache = new Map();
function lines(g, s) {
    const key = (s.set || '') + g.join();
    if (!trackCache.has(key)) trackCache.set(key, along([(s.set || '') + g[0], ...g.slice(1)], 1.3));
    const out = [];
    for (const p of trackCache.get(key)) (out[p.line] = out[p.line] || []).push({ ...p });
    for (const L of out) {
        L.len = L[L.length - 1].s;
        for (const p of L) { p.t = p.s / (L.len || 1); p.v = (p.y - g[2]) / g[4]; }
        if (s.warp) {
            for (const p of L) [p.x, p.y] = s.warp(p.x, p.y, p, g);
            L.forEach((p, i) => { const a = L[Math.max(0, i - 1)], b = L[Math.min(L.length - 1, i + 1)]; if (a !== b) p.a = Math.atan2(b.y - a.y, b.x - a.x); });
        }
        const a = L[0], b = L[L.length - 1];
        L.closed = L.length > 9 && Math.hypot(a.x - b.x, a.y - b.y) < 4;
        if (L.closed) L.push({ ...a, s: L.len, t: 1 });
    }
    return out;
}

// One glyph; grow makes it wider all round, k scales the line for am/pm's smaller letters
function inkGlyph(c, g, s, color, grow = 0, k = 1) {
    c.fillStyle = color; c.strokeStyle = color; c.lineJoin = 'round';
    for (const L of lines(g, s)) {
        const half = (p) => (typeof s.w === 'function' ? s.w(p, g) : s.w) * k / 2 + grow;
        if (s.pen) {
            const [a, r, t] = s.pen, dx = Math.cos(a) * r * k, dy = Math.sin(a) * r * k;
            c.lineWidth = (t || 1.5) + 2 * grow;
            for (let i = 1; i < L.length; i++) {
                const p = L[i - 1], q = L[i];
                trace(c, [[p.x - dx, p.y - dy], [p.x + dx, p.y + dy], [q.x + dx, q.y + dy], [q.x - dx, q.y - dy]]); c.closePath(); c.fill(); c.stroke();
            }
            continue;
        }
        const flat = s.ends === 'flat' && !L.closed;
        L.forEach((p, i) => {
            const h = half(p);
            if (!flat || (p.s >= h - grow && L.len - p.s >= h - grow)) { c.beginPath(); c.arc(p.x, p.y, Math.max(0.3, h), 0, TAU); c.fill(); }
            if (flat && i) {
                const q = L[i - 1], hq = half(q);
                c.lineWidth = 0.7;
                trace(c, [[p.x - Math.sin(p.a) * h, p.y + Math.cos(p.a) * h], [p.x + Math.sin(p.a) * h, p.y - Math.cos(p.a) * h], [q.x + Math.sin(q.a) * hq, q.y - Math.cos(q.a) * hq], [q.x - Math.sin(q.a) * hq, q.y + Math.cos(q.a) * hq]]);
                c.closePath(); c.fill(); c.stroke();
            }
        });
        if (flat && grow) for (const p of [L[0], L[L.length - 1]]) {
            const h = half(p); c.lineCap = 'butt'; c.lineWidth = 2 * grow; c.beginPath(); c.moveTo(p.x - Math.sin(p.a) * h, p.y + Math.cos(p.a) * h); c.lineTo(p.x + Math.sin(p.a) * h, p.y - Math.cos(p.a) * h); c.stroke();
        }
        if (L.closed || g[0] === '.') continue;
        for (const [p, other] of [[L[0], L[3]], [L[L.length - 1], L[L.length - 4]]]) {
            const upright = Math.abs(Math.sin(p.a)) > 0.62 && (p.v < 0.05 || p.v > 0.95);
            if (upright && s.serif) {
                const sw = s.serif[0] * k / 2 + grow, sh = s.serif[1] * k;
                const y = p.v < 0.5 ? p.y - sh * 0.3 : p.y - sh * 0.7;
                c.fillRect(p.x - sw, y - grow, 2 * sw, sh + 2 * grow);
            } else if (!upright && s.ball) disc(c, p.x, p.y, s.ball * k + grow, color);
        }
    }
}

// The whole image's lettering in one colour: the digit, am/pm's two letters, or the colon's dots
function type(c, n, s, color, grow = 0, dx = 0, dy = 0) {
    if (c.shadowBlur > 0) {   // In a glow: all at once, or each part's glow would lie over the parts before it
        const m = stamp(n, s, color, grow);
        c.drawImage(m, dx, dy); c.drawImage(m, dx, dy);   // Twice, for a halo that shows
        return;
    }
    c.save(); c.translate(dx, dy);
    if (n === 'colon') {
        const [x, y, w, h] = s.box, r = (s.dot || (typeof s.w === 'number' && !s.pen ? Math.max(7, s.w * 0.56) : 11)) + grow;
        for (const f of [0.34, 0.66]) {
            if (s.square) { c.fillStyle = color; c.fillRect(x + w / 2 - r, y + h * f - r, 2 * r, 2 * r); } else disc(c, x + w / 2, y + h * f, r, color);
        }
    }
    const digit = isDigit(n);
    for (const g of layout(n, s.box)) inkGlyph(c, g, s, color, grow, digit ? 1 : 0.64);
    c.restore();
}
// The lettering as its own canvas, to stamp or cut with
function stamp(n, s, color = '#fff', grow = 0) {
    const m = document.createElement('canvas'); m.width = W; m.height = H;
    type(m.getContext('2d'), n, s, color, grow);
    return m;
}
// Paint that only lands on the lettering
function inside(ctx, n, s, paint, grow = 0) {
    layer(ctx, (c) => {
        c.save(); paint(c); c.restore();
        c.globalCompositeOperation = 'destination-in'; c.drawImage(stamp(n, s, '#fff', grow), 0, 0);
    });
}
// Depth: the lettering repeated step by step towards (dx, dy)
function extrude(ctx, n, s, color, steps, dx, dy, grow = 0) {
    const m = stamp(n, s, color, grow);
    for (let i = steps; i > 0; i--) ctx.drawImage(m, dx * i, dy * i);
}
// Is this pixel part of the lettering?
function hitTest(n, s, grow = 0) {
    const a = stamp(n, s, '#fff', grow).getContext('2d').getImageData(0, 0, W, H).data;
    return (x, y) => { x = Math.round(x); y = Math.round(y); return x >= 0 && y >= 0 && x < W && y < H && a[(y * W + x) * 4 + 3] > 127; };
}

// ---- Backgrounds and bits ----

function radial(ctx, x, y, r, ...stops) {
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    stops.forEach((c, i) => g.addColorStop(i / (stops.length - 1), c));
    return g;
}
function rays(ctx, x, y, n, color, turn = 0) {
    for (let i = 0; i < n; i++) { const a = turn + i * TAU / n, b = a + Math.PI / n; poly(ctx, [[x, y], [x + 300 * Math.cos(a), y + 300 * Math.sin(a)], [x + 300 * Math.cos(b), y + 300 * Math.sin(b)]], color); }
}
function grain(ctx, r, n, dark = 'rgba(0,0,0,0.1)', light = 'rgba(255,255,255,0.1)', size = 1.4) {
    for (let i = 0; i < n; i++) disc(ctx, r() * W, r() * H, 0.4 + r() * size, i % 2 ? dark : light);
}
function paper(ctx, r, color, fibre = 'rgba(120,90,50,0.14)') {
    fillAll(ctx, color);
    for (let i = 0; i < 260; i++) { const x = r() * W, y = r() * H; line(ctx, [[x, y], [x + r() * 9, y + (r() - 0.5) * 5]], fibre, 0.8); }
    const g = ctx.createRadialGradient(CX, CY, 60, CX, CY, 150); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(60,30,0,0.2)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}
function ring(ctx, x, y, r, color, width) { ctx.strokeStyle = color; ctx.lineWidth = width; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.stroke(); }
function oval(ctx, x, y, rx, ry, color, turn = 0) { ctx.fillStyle = color; ctx.beginPath(); ctx.ellipse(x, y, rx, ry, turn, 0, TAU); ctx.fill(); }
function rect(ctx, x, y, w, h, color, r = 0) { ctx.fillStyle = color; if (r) { roundRect(ctx, x, y, w, h, r); ctx.fill(); } else ctx.fillRect(x, y, w, h); }
function frame(ctx, x, y, w, h, color, width, r = 0) { ctx.strokeStyle = color; ctx.lineWidth = width; if (r) { roundRect(ctx, x, y, w, h, r); ctx.stroke(); } else ctx.strokeRect(x, y, w, h); }
function star(ctx, x, y, r, color, points = 5, inner = 0.45, turn = -Math.PI / 2) {
    const p = []; for (let i = 0; i < points * 2; i++) { const a = turn + i * Math.PI / points, q = i % 2 ? r * inner : r; p.push([x + q * Math.cos(a), y + q * Math.sin(a)]); } poly(ctx, p, color);
}
function heart(ctx, x, y, r, color, turn = 0) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(turn); ctx.scale(r, r); ctx.fillStyle = color; ctx.beginPath(); ctx.moveTo(0, 0.95);
    ctx.bezierCurveTo(-1.5, -0.1, -0.9, -1.1, 0, -0.45); ctx.bezierCurveTo(0.9, -1.1, 1.5, -0.1, 0, 0.95); ctx.fill(); ctx.restore();
}
function leaf(ctx, x, y, l, turn, color, vein) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(turn); ctx.fillStyle = color; ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(l * 0.5, -l * 0.42, l, 0); ctx.quadraticCurveTo(l * 0.5, l * 0.42, 0, 0); ctx.fill();
    if (vein) line(ctx, [[0, 0], [l * 0.85, 0]], vein, 1); ctx.restore();
}
function blossom(ctx, x, y, r, petal, heart_, n = 5, turn = 0) {
    for (let i = 0; i < n; i++) { const a = turn + i * TAU / n; oval(ctx, x + Math.cos(a) * r * 0.58, y + Math.sin(a) * r * 0.58, r * 0.5, r * 0.36, petal, a); }
    disc(ctx, x, y, r * 0.26, heart_);
}
function wavy(ctx, y, amp, len, color, width, phase = 0, x0 = -5, x1 = W + 5) { const p = []; for (let x = x0; x <= x1; x += 2) p.push([x, y + Math.sin(x / len * TAU + phase) * amp]); line(ctx, p, color, width); }
function hsl(h, s, l, a = 1) { return `hsla(${((h % 360) + 360) % 360},${s}%,${l}%,${a})`; }
const pick = (r, list) => list[Math.floor(r() * list.length)];

// Adds faces: { name: (ctx, name, rnd) => ... }
function addFaces(faces) {
    for (const [face, draw] of Object.entries(faces)) {
        if (FACES[face]) throw new Error(`two faces called ${face}`);
        FACES[face] = (ctx, n) => draw(ctx, n, rng(face + n), face);
    }
    window.FACE_NAMES = Object.keys(FACES);
}
