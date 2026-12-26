/*
 * Twenty faces for the winter festivities: Christmas, Hanukkah, Advent, New Year, Lunar New Year and plain
 * winter. Loaded after designs.js, whose helpers it uses. Same rule: every shape is made here, no artwork
 * or fonts from elsewhere.
 *
 * Most faces share one set of smooth skeleton glyphs (GLYPHS) and differ in what they make them from.
 */
'use strict';

// ---- Shared bits ----

// Skeletons in a 100 x 170 box, one stroke wide
const GLYPHS = {
    0: 'M50 0C85 0 100 35 100 85C100 135 85 170 50 170C15 170 0 135 0 85C0 35 15 0 50 0Z',
    1: 'M20 36L60 0L60 170',
    2: 'M4 46C4 16 24 0 50 0C78 0 96 18 96 46C96 82 58 106 2 170L100 170',
    3: 'M4 32C12 10 30 0 50 0C76 0 92 16 92 41C92 66 74 80 42 80C78 80 98 97 98 124C98 152 78 170 48 170C24 170 8 158 1 136',
    4: 'M72 170L72 0L0 118L100 118',
    5: 'M90 0L18 0L10 78C20 67 34 62 50 62C80 62 98 84 98 115C98 148 78 170 47 170C24 170 8 158 1 138',
    6: 'M84 4C38 18 2 60 2 116C2 150 22 170 50 170C80 170 98 148 98 117C98 87 78 68 52 68C26 68 6 88 2 112',
    7: 'M0 0L100 0C66 50 44 100 38 170',
    8: 'M50 80C22 80 8 62 8 40C8 16 26 0 50 0C74 0 92 16 92 40C92 62 78 80 50 80C20 80 0 98 0 125C0 152 20 170 50 170C80 170 100 152 100 125C100 98 80 80 50 80Z',
    9: 'M16 166C62 152 98 110 98 54C98 20 78 0 50 0C20 0 2 22 2 53C2 83 22 102 48 102C74 102 94 82 98 58',
    A: 'M0 170L50 0L100 170M20 108L80 108',
    M: 'M0 170L0 0L50 100L100 0L100 170',
    P: 'M8 170L8 0L52 0C82 0 98 18 98 46C98 74 82 92 52 92L8 92',
};

const isLetters = (n) => n === 'am' || n === 'pm';
const COLON = [90, 150];   // where the colon's two dots go

// What to draw where: [[glyph, x, y, w, h]] for a digit in the box, or the two letters of am/pm stacked in
// it (across: side by side). Nothing for colon and space.
function layout(name, [x, y, w, h], { gap = 0.16, across = false } = {}) {
    if (isDigit(name)) return [[name, x, y, w, h]];
    if (!isLetters(name)) return [];
    const [a, b] = name.toUpperCase();
    if (across) {
        const lw = w * (1 - gap) / 2;
        return [[a, x, y, lw, h], [b, x + w - lw, y, lw, h]];
    }
    const lh = h * (1 - gap) / 2, lw = Math.min(w, lh * 0.95);
    return [[a, x + (w - lw) / 2, y, lw, lh], [b, x + (w - lw) / 2, y + h - lh, lw, lh]];
}

// A glyph's outline scaled into its place, so line widths stay what they are
function glyphPath([ch, x, y, w, h]) {
    const p = new Path2D();
    p.addPath(new Path2D(GLYPHS[ch]), new DOMMatrix([w / 100, 0, 0, h / 170, x, y]));
    return p;
}

// Points along a glyph, about `step` pixels apart: { x, y, a: direction, s: distance, line }.
// Each separate line of a glyph starts anew.
function along([ch, x, y, w, h], step) {
    const out = [];
    GLYPHS[ch].split(/(?=M)/).forEach((d, line) => {
        const el = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        el.setAttribute('d', d);
        const total = el.getTotalLength(), pts = [];
        for (let i = 0; i <= 600; i++) {
            const p = el.getPointAtLength(total * i / 600);
            pts.push([x + p.x * w / 100, y + p.y * h / 170]);
        }
        const cum = [0];
        for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
        const len = cum[600], closed = d.endsWith('Z');
        const n = Math.max(1, Math.round(len / step));
        for (let k = 0, i = 0; k < (closed ? n : n + 1); k++) {
            const s = len * k / n;
            while (i < 599 && cum[i + 1] < s) i++;
            const t = Math.min(1, (s - cum[i]) / (cum[i + 1] - cum[i] || 1));
            out.push({
                x: pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, y: pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t,
                a: Math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0]), s, line,
            });
        }
    });
    return out;
}

function strokeGlyph(ctx, g, color, width) {
    ctx.lineCap = ctx.lineJoin = 'round';
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.stroke(glyphPath(g));
}

function blurred(ctx, px, draw) {
    ctx.save(); ctx.filter = `blur(${px}px)`; draw(); ctx.restore();
}

// A transparent canvas of its own, drawn over ctx when done
function layer(ctx, draw) {
    const c = document.createElement('canvas');
    c.width = W; c.height = H;
    draw(c.getContext('2d'));
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(c, 0, 0); ctx.restore();
}

function mix(a, b, t) {
    const p = (c, i) => parseInt(c.slice(1 + i * 2, 3 + i * 2), 16);
    return '#' + [0, 1, 2].map((i) => Math.round(p(a, i) + (p(b, i) - p(a, i)) * t).toString(16).padStart(2, '0')).join('');
}

// A round tube: from the edge colour to the middle one, the light coming from the top left
function tube(ctx, g, width, edge, middle, lift) {
    const n = Math.ceil(width / 1.5);
    for (let i = 0; i <= n; i++) {
        const t = i / n;
        ctx.save();
        ctx.translate(-lift * width * t * 0.6, -lift * width * t);
        strokeGlyph(ctx, g, mix(edge, middle, Math.sin(t * Math.PI / 2)), Math.max(1, width * (1 - t * 0.9)));
        ctx.restore();
    }
}

function disc(ctx, x, y, r, color) {
    ctx.fillStyle = color;
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
}
function ball(ctx, x, y, r, light, base, dark) {
    const g = ctx.createRadialGradient(x - r * 0.35, y - r * 0.4, r * 0.05, x, y, r);
    g.addColorStop(0, light); g.addColorStop(0.45, base); g.addColorStop(1, dark);
    disc(ctx, x, y, r, g);
}
function trace(ctx, pts) {
    ctx.beginPath();
    pts.forEach((p, i) => (i ? ctx.lineTo(...p) : ctx.moveTo(...p)));
}
function poly(ctx, pts, color) {
    ctx.fillStyle = color;
    trace(ctx, pts); ctx.closePath(); ctx.fill();
}
function line(ctx, pts, color, width) {
    ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineCap = ctx.lineJoin = 'round';
    trace(ctx, pts); ctx.stroke();
}
function vertical(ctx, y0, y1, ...stops) {
    const g = ctx.createLinearGradient(0, y0, 0, y1);
    stops.forEach((c, i) => g.addColorStop(i / (stops.length - 1), c));
    return g;
}
function across(ctx, x0, x1, ...stops) {
    const g = ctx.createLinearGradient(x0, 0, x1, 0);
    stops.forEach((c, i) => g.addColorStop(i / (stops.length - 1), c));
    return g;
}
function stars(ctx, rnd, n, y1) {
    for (let i = 0; i < n; i++) disc(ctx, rnd() * W, rnd() * y1, 0.5 + rnd() * 0.8, `rgba(255,255,255,${0.4 + rnd() * 0.6})`);
}
// A little fir tree standing on (x, y)
function fir(ctx, x, y, h, color, snow) {
    for (let i = 2; i >= 0; i--) {
        const top = y - h + i * h * 0.24, w = h * (0.17 + i * 0.08), bottom = top + h * 0.42;
        poly(ctx, [[x, top], [x + w, bottom], [x - w, bottom]], color);
        if (snow) poly(ctx, [[x, top], [x + w * 0.5, top + h * 0.21], [x + w * 0.1, top + h * 0.16], [x - w * 0.5, top + h * 0.21]], snow);
    }
    ctx.fillStyle = color; ctx.fillRect(x - h * 0.04, y - h * 0.12, h * 0.08, h * 0.12);
}
// A flame standing on (x, y)
function flame(ctx, x, y, h) {
    glow(ctx, 'rgba(255,150,30,1)', h * 0.8, () => {
        const g = ctx.createRadialGradient(x, y - h * 0.3, 0.5, x, y - h * 0.4, h * 0.65);
        g.addColorStop(0, '#fffdf0'); g.addColorStop(0.45, '#ffe066'); g.addColorStop(1, '#ff8a10');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.moveTo(x, y - h);
        ctx.bezierCurveTo(x + h * 0.12, y - h * 0.65, x + h * 0.32, y - h * 0.45, x + h * 0.25, y - h * 0.2);
        ctx.bezierCurveTo(x + h * 0.18, y + h * 0.03, x - h * 0.18, y + h * 0.03, x - h * 0.25, y - h * 0.2);
        ctx.bezierCurveTo(x - h * 0.32, y - h * 0.45, x - h * 0.12, y - h * 0.65, x, y - h);
        ctx.fill();
    });
}
const TWIGS = [[0.5, 0.36], [0.45, 0.25, 0.75, 0.22], [0.35, 0.2, 0.62, 0.34], [0.72, 0.3]];
function snowflake(ctx, x, y, r, kind, color, width, turn = 0) {
    const twigs = TWIGS[kind % 4];
    ctx.save(); ctx.translate(x, y); ctx.rotate(turn);
    for (let i = 0; i < 6; i++) {
        line(ctx, [[0, 0], [0, -r]], color, width);
        for (let k = 0; k < twigs.length; k += 2) {
            const at = -r * twigs[k], l = r * twigs[k + 1];
            line(ctx, [[-l * 0.87, at - l * 0.5], [0, at], [l * 0.87, at - l * 0.5]], color, width * 0.85);
        }
        if (kind % 4 === 3) line(ctx, [[0, -r * 0.35], [r * 0.303, -r * 0.175]], color, width * 0.8);
        ctx.rotate(Math.PI / 3);
    }
    ctx.restore();
}
const berry = (ctx, x, y, r) => ball(ctx, x, y, r, '#ffc0b8', '#d8141e', '#5a0208');

// ---- 1. Candy cane ----

function candyCane(ctx, name) {
    for (const g of layout(name, [24, 24, 87, 192])) {
        const width = isDigit(name) ? 25 : 19;
        layer(ctx, (c) => {
            strokeGlyph(c, g, '#fffdf8', width);
            c.globalCompositeOperation = 'source-atop';
            const stripe = (p, w, color) => {
                const nx = -Math.sin(p.a) * width * 0.62, ny = Math.cos(p.a) * width * 0.62;
                const tx = Math.cos(p.a) * width * 0.32, ty = Math.sin(p.a) * width * 0.32;
                c.lineCap = 'butt'; c.strokeStyle = color; c.lineWidth = w;
                c.beginPath(); c.moveTo(p.x + nx + tx, p.y + ny + ty); c.lineTo(p.x - nx - tx, p.y - ny - ty); c.stroke();
            };
            along(g, width / 2).forEach((p, i) => (i % 2 ? stripe(p, 1.8, '#e0434c') : stripe(p, width * 0.34, '#d3121f')));
            // Round it: darker towards the edges, a wet highlight
            c.globalCompositeOperation = 'multiply';
            layer(c, (m) => tube(m, g, width, '#8a7f8c', '#ffffff', 0.1));
            c.globalCompositeOperation = 'source-atop';
            c.translate(-width * 0.17, -width * 0.2);
            strokeGlyph(c, g, 'rgba(255,255,255,0.7)', 2.6);
        });
    }
    if (name === 'colon') for (const cy of COLON) {
        // Peppermints
        const cx = W / 2, r = 17;
        disc(ctx, cx, cy, r, '#fffdf8');
        for (let i = 0; i < 6; i++) {
            const a = i * Math.PI / 3;
            ctx.fillStyle = '#d3121f';
            ctx.beginPath(); ctx.moveTo(cx, cy);
            ctx.quadraticCurveTo(cx + Math.cos(a - 0.3) * 10, cy + Math.sin(a - 0.3) * 10, cx + Math.cos(a) * r, cy + Math.sin(a) * r);
            ctx.arc(cx, cy, r, a, a + Math.PI / 6);
            ctx.quadraticCurveTo(cx + Math.cos(a + 0.22) * 10, cy + Math.sin(a + 0.22) * 10, cx, cy);
            ctx.fill();
        }
        disc(ctx, cx - 6, cy - 7, 3, 'rgba(255,255,255,0.8)');
    }
}

// ---- 2. A string of fairy lights ----

const BULBS = [['#ff3b30', '#ffb0a8'], ['#ffc21a', '#fff0b8'], ['#2fd158', '#c0ffd0'], ['#2f8cff', '#c0deff'], ['#ff4fd0', '#ffd0f2']];

function bulb(ctx, x, y, turn, size, [c, light]) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(turn);
    ctx.fillStyle = '#2c5a34'; ctx.fillRect(-size * 0.32, -size * 0.2, size * 0.64, size * 0.7);
    glow(ctx, c, size * 2.4, () => {
        const g = ctx.createRadialGradient(0, size * 0.95, size * 0.1, 0, size, size);
        g.addColorStop(0, '#ffffff'); g.addColorStop(0.35, light); g.addColorStop(1, c);
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.moveTo(-size * 0.4, size * 0.4);
        ctx.bezierCurveTo(-size * 0.95, size * 1.1, -size * 0.4, size * 1.7, 0, size * 2);
        ctx.bezierCurveTo(size * 0.4, size * 1.7, size * 0.95, size * 1.1, size * 0.4, size * 0.4);
        ctx.fill();
    });
    ctx.restore();
}

function fairyLights(ctx, name) {
    let k = 0;
    for (const g of layout(name, [27, 27, 81, 186])) {
        const wire = along(g, 3);
        for (const l of new Set(wire.map((p) => p.line))) {
            const pts = wire.filter((p) => p.line === l).map((p) => {
                const o = Math.sin(p.s / 7) * 2.5;
                return [p.x - Math.sin(p.a) * o, p.y + Math.cos(p.a) * o];
            });
            if (GLYPHS[g[0]].endsWith('Z')) pts.push(pts[0]);
            line(ctx, pts, '#1f4a28', 3);
        }
        const size = isDigit(name) ? 8 : 6.5;
        for (const p of along(g, size * 1.95)) {
            // Each bulb sits on the line and leans over it, so the string reads as a digit from afar
            const c = BULBS[k++ % BULBS.length], turn = p.a - Math.PI / 2 + (k % 2 ? 0.55 : -0.55);
            blurred(ctx, 5, () => disc(ctx, p.x, p.y, size * 1.2, c[0]));
            bulb(ctx, p.x + Math.sin(turn) * size, p.y - Math.cos(turn) * size, turn, size, c);
        }
    }
    if (name === 'colon') COLON.forEach((cy, i) => bulb(ctx, W / 2, cy - 12, 0, 11, BULBS[i ? 2 : 0]));
}

// ---- 3. Glass baubles ----

const GLASS = [['#ff9a90', '#c8141e', '#3c0206'], ['#a8f0b8', '#12803a', '#02250e'], ['#a8c8ff', '#1f55c8', '#040f3a'],
    ['#ffe9a0', '#c98a10', '#3e2200'], ['#e8b0ff', '#7a24b0', '#1e0434']];

function bauble(ctx, x, y, r, [light, base, dark], stringTop) {
    line(ctx, [[x, stringTop], [x, y - r - r * 0.24]], '#8a7440', 1.4);
    ctx.strokeStyle = '#d8b860'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(x, y - r - r * 0.2, r * 0.09, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = vertical(ctx, y - r * 1.14, y - r * 0.92, '#fff0b0', '#a8801e');
    roundRect(ctx, x - r * 0.2, y - r * 1.13, r * 0.4, r * 0.22, 2); ctx.fill();
    glow(ctx, base, r * 0.25, () => ball(ctx, x, y, r, light, base, dark));
    // Light bounced back along the lower edge, and a window reflected at the top left
    ctx.save();
    ctx.strokeStyle = light; ctx.globalAlpha = 0.35; ctx.lineWidth = r * 0.07; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.arc(x, y, r * 0.9, 0.3, 1.5); ctx.stroke();
    ctx.restore();
    ctx.save(); ctx.translate(x - r * 0.52, y - r * 0.56); ctx.rotate(-0.72);
    ctx.fillStyle = 'rgba(255,255,255,0.75)';
    ctx.beginPath(); ctx.ellipse(0, 0, r * 0.2, r * 0.09, 0, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
}

function baubleFace(ctx, name) {
    const letter = (g, w) => {
        glow(ctx, 'rgba(0,0,0,0.6)', 5, () => strokeGlyph(ctx, g, '#fff6d8', w));
        strokeGlyph(ctx, g, '#ffffff', w * 0.4);
    };
    if (name === 'colon') {
        COLON.forEach((cy, i) => bauble(ctx, W / 2, cy, 17, GLASS[i ? 1 : 0], cy - 32));
    } else if (isLetters(name)) {
        [62, 184].forEach((cy, i) => {
            bauble(ctx, W / 2, cy, 46, GLASS[name === 'am' ? 3 - i : 2 + i * 2], cy - 62);
            letter([name.toUpperCase()[i], W / 2 - 19, cy - 25, 38, 52], 8);
        });
    } else {
        bauble(ctx, W / 2, 146, 63, GLASS[name === 'space' ? 0 : +name % GLASS.length], 0);
        if (isDigit(name)) letter([name, W / 2 - 27, 102, 54, 90], 12);
    }
}

// ---- 4. Snow globe ----

function snowGlobe(ctx, name) {
    const rnd = rng('globe' + name), cx = W / 2, cy = 90, r = 64, digit = isDigit(name);
    if (name === 'colon') {
        for (const y of COLON) ball(ctx, cx, y, 15, '#ffffff', '#cfe2f6', '#5f82aa');
        return;
    }
    ctx.save();
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.clip();
    ctx.fillStyle = vertical(ctx, cy - r, cy + r, '#0a1640', '#1c3a80', '#4470b8'); ctx.fillRect(0, 0, W, H);
    fir(ctx, 18, 142, 46, '#123c34', '#d8e8f8'); fir(ctx, 117, 144, 54, '#123c34', '#d8e8f8');
    ctx.fillStyle = vertical(ctx, 126, 154, '#ffffff', '#a8c4e8');
    ctx.beginPath(); ctx.ellipse(cx, 160, 84, 28, 0, 0, Math.PI * 2); ctx.fill();
    for (let i = 0; i < 60; i++) disc(ctx, rnd() * W, 26 + rnd() * 120, 0.8 + rnd() * 1.5, `rgba(255,255,255,${0.35 + rnd() * 0.6})`);
    for (const g of layout(name, digit ? [41, 43, 53, 91] : [25, 62, 85, 60], { across: true, gap: 0.22 })) {
        glow(ctx, 'rgba(0,10,40,0.9)', 6, () => strokeGlyph(ctx, g, '#c81e28', digit ? 14 : 10));
        strokeGlyph(ctx, g, '#ff5a50', digit ? 7 : 5);
        // Snow lying on it
        for (const p of along(g, 3)) if (Math.abs(Math.cos(p.a)) > 0.75) disc(ctx, p.x, p.y - (digit ? 6 : 4), 2.6 + rnd() * 1.6, '#ffffff');
    }
    ctx.restore();
    // The glass
    ctx.strokeStyle = 'rgba(190,220,255,0.75)'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(cx, cy, r - 1, 0, Math.PI * 2); ctx.stroke();
    ctx.strokeStyle = 'rgba(255,255,255,0.6)'; ctx.lineWidth = 4; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.arc(cx, cy, r - 8, Math.PI * 1.08, Math.PI * 1.32); ctx.stroke();
    // The foot
    ctx.fillStyle = across(ctx, 9, 126, '#3a1408', '#a8522a', '#6a2c14', '#2c0e05');
    ctx.beginPath();
    ctx.moveTo(28, 146); ctx.lineTo(107, 146); ctx.quadraticCurveTo(110, 186, 126, 212); ctx.lineTo(126, 226);
    ctx.lineTo(9, 226); ctx.lineTo(9, 212); ctx.quadraticCurveTo(25, 186, 28, 146);
    ctx.fill();
    ctx.fillStyle = '#d8a840'; ctx.fillRect(27, 148, 81, 4); ctx.fillRect(9, 212, 117, 3);
    ctx.fillStyle = vertical(ctx, 168, 200, '#ffe9a0', '#a87a1c'); roundRect(ctx, 44, 170, 47, 28, 4); ctx.fill();
    snowflake(ctx, cx, 184, 10, 2, '#6a4408', 1.5);
}

// ---- 5. A knitted jumper ----

function jumper(ctx, name) {
    const cols = 14, rows = 30, cw = W / cols, ch = H / rows;
    const red = '#a3121c', cream = '#f6ecd6', green = '#1f7a45';
    const map = Array.from({ length: rows }, () => new Array(cols).fill(red));
    const star = ['...1...', '.1.1.1.', '..111..', '1112111', '..111..', '.1.1.1.', '...1...'];
    for (const top of [0, 23]) star.forEach((row, y) => {
        for (let x = 0; x < cols; x++) if (row[x % 7] !== '.') map[top + y][x] = row[x % 7] === '2' ? green : cream;
    });
    for (const y of [7, 22]) for (let x = 0; x < cols; x++) map[y][x] = x % 2 ? green : red;
    const put = (c, x0, y0, k) => forEachPixel(c, (x, y) => {
        for (let j = 0; j < k; j++) for (let i = 0; i < k; i++) map[y0 + y * k + j][x0 + x * k + i] = cream;
    });
    if (isDigit(name)) put(name, 2, 8, 2);
    else if (isLetters(name)) { put(name[0].toUpperCase(), 1, 11, 1); put('M', 8, 11, 1); }
    else if (name === 'colon') for (const y of [11, 16]) for (let j = 0; j < 3; j++) for (let i = 0; i < 2; i++) map[y + j][6 + i] = cream;
    const rnd = rng('knit');
    ctx.fillStyle = '#2a0306'; ctx.fillRect(0, 0, W, H);
    map.forEach((row, y) => row.forEach((c, x) => {
        // A stitch: two slanted loops making a V
        const px = (x + 0.5) * cw, py = (y + 0.5) * ch, shade = rnd() * 0.12;
        for (const side of [-1, 1]) {
            ctx.save(); ctx.translate(px + side * cw * 0.24, py); ctx.rotate(side * 0.48);
            ctx.fillStyle = mix(c, '#000000', 0.5);
            ctx.beginPath(); ctx.ellipse(0, 1, cw * 0.27, ch * 0.68, 0, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = mix(c, '#000000', shade);
            ctx.beginPath(); ctx.ellipse(0, 0, cw * 0.22, ch * 0.62, 0, 0, Math.PI * 2); ctx.fill();
            line(ctx, [[-0.6, -ch * 0.32], [-0.6, ch * 0.25]], mix(c, '#ffffff', 0.28), 1);
            ctx.restore();
        }
    }));
}

// ---- 6. Menorah: as many lights as the digit ----

function menorah(ctx, name) {
    const cx = W / 2, gap = 14, armY = 128;
    if (name === 'colon') { COLON.forEach((y) => flame(ctx, cx, y + 14, 30)); return; }
    if (isLetters(name)) {
        for (const g of layout(name, [24, 30, 87, 180])) {
            glow(ctx, 'rgba(255,180,60,0.6)', 10, () => strokeGlyph(ctx, g, vertical(ctx, g[2], g[2] + g[4], '#fff0b0', '#d8a030', '#a87018'), 13));
        }
        return;
    }
    const lit = name === 'space' ? 0 : +name;
    const gold = vertical(ctx, 90, 200, '#fff0b0', '#d8a030', '#8a5a10');
    ctx.strokeStyle = gold; ctx.lineWidth = 5;
    for (let i = 1; i <= 4; i++) { ctx.beginPath(); ctx.arc(cx, armY, i * gap, 0, Math.PI); ctx.stroke(); }
    ctx.fillStyle = gold;
    ctx.fillRect(cx - 3.5, 108, 7, 86);
    ctx.beginPath(); ctx.moveTo(cx - 5, 184); ctx.quadraticCurveTo(cx - 8, 194, cx - 32, 198); ctx.lineTo(cx + 32, 198); ctx.quadraticCurveTo(cx + 8, 194, cx + 5, 184); ctx.fill();
    for (const y of [142, 156, 170]) disc(ctx, cx, y, 5.5, '#ffe08a');
    // The helper candle in the middle first, then from the right
    [0, 4, 3, 2, 1, -1, -2, -3, -4].forEach((slot, i) => {
        const x = cx + slot * gap, base = slot === 0 ? 106 : armY - 1, h = 40;
        const [a, b] = slot === 0 ? ['#ffffff', '#b8c4d8'] : ['#8ab8ff', '#1f4ea8'];
        ctx.fillStyle = across(ctx, x - 4, x + 4, a, b); ctx.fillRect(x - 3.5, base - 2 - h, 7, h);
        ctx.fillStyle = '#ffe08a'; roundRect(ctx, x - 5.5, base - 3, 11, 6, 2); ctx.fill();
        line(ctx, [[x, base - h - 2], [x, base - h - 6]], '#50483c', 1.4);
        if (i < lit) flame(ctx, x, base - h - 3, 20);
    });
    if (isDigit(name)) pixelText(ctx, name, cx, 220, 5, '#ffc850');
}

// ---- 7. Advent house: a lit window for each one, the number on the door ----

function adventHouse(ctx, name) {
    const rnd = rng('house'), cx = W / 2;
    const cross = (x, y, w, h, color, width) => {
        line(ctx, [[x + w / 2, y], [x + w / 2, y + h]], color, width);
        line(ctx, [[x, y + h / 2], [x + w, y + h / 2]], color, width);
    };
    if (name === 'colon') {
        for (const y of COLON) {
            glow(ctx, 'rgba(255,190,70,0.9)', 14, () => { ctx.fillStyle = '#ffd468'; ctx.fillRect(cx - 11, y - 13, 22, 26); });
            cross(cx - 11, y - 13, 22, 26, '#6a3a14', 2);
        }
        return;
    }
    ctx.fillStyle = vertical(ctx, 0, H, '#030718', '#0c1a44'); ctx.fillRect(0, 0, W, H);
    stars(ctx, rnd, 34, 90);
    // Brick walls
    ctx.fillStyle = '#7a2a1e'; ctx.fillRect(15, 78, 105, 150);
    ctx.fillStyle = '#4a1710';
    for (let y = 83, k = 0; y < 228; y += 7, k++) {
        ctx.fillRect(15, y, 105, 1);
        for (let x = 22 + (k % 2) * 7; x < 118; x += 14) ctx.fillRect(x, y, 1, 7);
    }
    // Chimney, gable and roof, under snow
    ctx.fillStyle = '#5a2018'; ctx.fillRect(92, 22, 15, 36);
    ctx.fillStyle = '#f0f6ff'; roundRect(ctx, 89, 17, 21, 8, 4); ctx.fill();
    poly(ctx, [[cx, 24], [120, 80], [15, 80]], '#7a2a1e');
    line(ctx, [[8, 84], [cx, 22], [127, 84]], '#3a1a14', 10);
    line(ctx, [[8, 79], [cx, 17], [127, 79]], '#eef5ff', 9);
    for (let x = 14; x <= 121; x += 8) {
        const l = 5 + rnd() * 8, y = 21 + Math.abs(x - cx) * 1.03;
        poly(ctx, [[x - 2, y], [x + 2, y], [x, y + l]], '#cfe2fa');
    }
    glow(ctx, '#ffd040', 10, () => {
        const pts = [];
        for (let i = 0; i < 10; i++) { const r = i % 2 ? 4 : 10, a = i * Math.PI / 5 - Math.PI / 2; pts.push([cx + r * Math.cos(a), 58 + r * Math.sin(a)]); }
        poly(ctx, pts, '#ffe27a');
    });
    const n = isDigit(name) ? +name : { am: 3, pm: 9, space: 0 }[name];
    const order = [4, 0, 8, 2, 6, 1, 7, 3, 5];
    for (let i = 0; i < 9; i++) {
        const x = 26 + (i % 3) * 32, y = 88 + Math.floor(i / 3) * 32, on = order.indexOf(i) < n;
        const pane = () => { ctx.fillStyle = on ? vertical(ctx, y, y + 23, '#fff2b0', '#ffb02c') : '#141c38'; ctx.fillRect(x, y, 19, 23); };
        if (on) glow(ctx, 'rgba(255,190,70,1)', 12, pane); else pane();
        ctx.strokeStyle = on ? '#fff0d8' : '#6a5a5a'; ctx.lineWidth = 2; ctx.strokeRect(x, y, 19, 23);
        cross(x, y, 19, 23, on ? '#b06a20' : '#4a4452', 1.4);
        ctx.fillStyle = '#eef5ff'; roundRect(ctx, x - 2, y + 22, 23, 4, 2); ctx.fill();
    }
    // The door
    ctx.fillStyle = '#f0e0c0'; roundRect(ctx, cx - 25, 184, 50, 50, 4); ctx.fill();
    ctx.fillStyle = '#145a34'; roundRect(ctx, cx - 22, 187, 44, 50, 3); ctx.fill();
    if (name !== 'space') pixelText(ctx, name.toUpperCase(), cx, 209, isDigit(name) ? 5 : 3, '#ffe9a8');
    ctx.fillStyle = '#eef5ff';
    ctx.beginPath(); ctx.moveTo(0, H); ctx.lineTo(0, 224); ctx.quadraticCurveTo(24, 216, 44, 230); ctx.lineTo(91, 230); ctx.quadraticCurveTo(112, 216, W, 224); ctx.lineTo(W, H); ctx.fill();
}

// ---- 8. A frosted window: the digit wiped clear, a warm room behind ----

// A feather of frost: a curling stem with leaning barbs, shorter towards the tip
function frostFeather(ctx, x, y, a, len, curl, rnd) {
    const n = Math.round(len / 3);
    for (let i = 0; i < n; i++) {
        const t = i / n, barb = len * 0.3 * Math.sin(Math.PI * Math.min(1, 0.25 + t * 0.75)) * (0.75 + rnd() * 0.5);
        a += curl / n;
        const nx = x + Math.cos(a) * 3, ny = y + Math.sin(a) * 3;
        for (const s of [-1, 1]) {
            const b = a + s * 0.75, mx = nx + Math.cos(b) * barb * 0.55, my = ny + Math.sin(b) * barb * 0.55;
            ctx.strokeStyle = `rgba(214,234,255,${0.3 + rnd() * 0.35})`; ctx.lineWidth = 1.5; ctx.lineCap = 'round';
            ctx.beginPath(); ctx.moveTo(nx, ny); ctx.quadraticCurveTo(mx, my, nx + Math.cos(b - s * 0.45) * barb, ny + Math.sin(b - s * 0.45) * barb); ctx.stroke();
        }
        line(ctx, [[x, y], [nx, ny]], 'rgba(240,248,255,0.75)', 1.8 - t);
        x = nx; y = ny;
    }
}

function frostedWindow(ctx, name) {
    const rnd = rng('frost' + name);
    // The room: lamplight and the soft lights of a tree
    const room = ctx.createRadialGradient(W / 2, H * 0.52, 10, W / 2, H * 0.52, 140);
    room.addColorStop(0, '#ffdc78'); room.addColorStop(0.5, '#ff9a28'); room.addColorStop(1, '#b84408');
    ctx.fillStyle = room; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 26; i++) disc(ctx, rnd() * W, rnd() * H, 4 + rnd() * 6, ['rgba(255,250,200,0.55)', 'rgba(255,80,40,0.4)', 'rgba(255,220,90,0.5)'][i % 3]);
    layer(ctx, (c) => {
        c.fillStyle = vertical(c, 0, H, '#16305c', '#24477c', '#3a649c'); c.fillRect(0, 0, W, H);
        // Thickest at the edges, thinning towards the middle
        for (let i = 0; i < 46; i++) {
            const t = rnd() * 2 * (W + H), [x, y, a] = t < W ? [t, 6, 1.57] : t < 2 * W ? [t - W, H - 12, -1.57] : t < 2 * W + H ? [6, t - 2 * W, 0] : [W - 6, t - 2 * W - H, 3.14];
            frostFeather(c, x, y, a + (rnd() - 0.5) * 1.2, 26 + rnd() * 34, (rnd() < 0.5 ? -1 : 1) * (0.5 + rnd() * 1.1), rnd);
        }
        for (let i = 0; i < 500; i++) disc(c, rnd() * W, rnd() * H, 0.4 + rnd() * 0.8, `rgba(225,240,255,${0.2 + rnd() * 0.4})`);
        c.globalCompositeOperation = 'destination-out';
        for (const g of layout(name, [28, 30, 79, 176])) {
            const w = isDigit(name) ? 23 : 17;
            for (const p of along(g, 3)) disc(c, p.x + (rnd() - 0.5) * 2, p.y + (rnd() - 0.5) * 2, w / 2 + (rnd() - 0.5) * 2.5, '#000');
            // Water running down from the wiped edges
            for (const p of along(g, 24)) if (rnd() < 0.35) {
                const y = p.y + w / 2 + 10 + rnd() * 26;
                line(c, [[p.x, p.y], [p.x, y]], '#000', 2.4);
                disc(c, p.x, y, 2.4, '#000');
            }
        }
        if (name === 'colon') for (const y of COLON) disc(c, W / 2, y, 14, '#000');
    });
    // The frame, snow on the sill
    ctx.strokeStyle = '#e4ddd0'; ctx.lineWidth = 10; ctx.strokeRect(4, 4, W - 8, H - 8);
    ctx.strokeStyle = '#8a8478'; ctx.lineWidth = 1.5; ctx.strokeRect(9.5, 9.5, W - 19, H - 19);
    ctx.fillStyle = '#f6faff'; ctx.beginPath(); ctx.moveTo(0, H); ctx.lineTo(0, 226);
    for (let x = 0; x <= W; x += 15) ctx.quadraticCurveTo(x + 7, 219 + rnd() * 6, x + 15, 226 + rnd() * 3);
    ctx.lineTo(W, H); ctx.fill();
}

// ---- 9. A present, the digit in satin ribbon ----

const PAPER = [['#b0141e', '#e0404a'], ['#0f6a3a', '#2f9a5c'], ['#1a3a90', '#4068c8'], ['#6a1a78', '#9a48a8']];

function bow(ctx, x, y, s) {
    const light = '#fff0a8', base = '#e0a828', dark = '#8a5a08';
    for (const side of [-1, 1]) {
        ctx.save(); ctx.translate(x, y); ctx.scale(side * s, s);
        poly(ctx, [[2, 2], [22, 22], [13, 22], [10, 28], [-1, 6]], dark);
        const g = ctx.createLinearGradient(0, -14, 34, 8);
        g.addColorStop(0, dark); g.addColorStop(0.5, light); g.addColorStop(1, base);
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(10, -26, 40, -26, 38, -4); ctx.bezierCurveTo(36, 12, 12, 8, 0, 0); ctx.fill();
        ctx.fillStyle = dark;
        ctx.beginPath(); ctx.moveTo(8, -3); ctx.bezierCurveTo(16, -14, 30, -14, 29, -4); ctx.bezierCurveTo(28, 3, 16, 2, 8, -3); ctx.fill();
        ctx.restore();
    }
    ctx.fillStyle = vertical(ctx, y - 7 * s, y + 7 * s, light, base);
    roundRect(ctx, x - 6 * s, y - 7 * s, 12 * s, 14 * s, 4 * s); ctx.fill();
}

function gift(ctx, name) {
    const box = (x, y, w, h, [base, print]) => {
        const rnd = rng('paper');
        ctx.fillStyle = base; ctx.fillRect(x, y, w, h);
        ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip();
        for (let j = 0, k = 0; j < h + 10; j += 17, k++) for (let i = (k % 2) * 10; i < w + 10; i += 20) snowflake(ctx, x + i, y + 8 + j, 5, (i + k) % 3, print, 1, rnd());
        ctx.restore();
        ctx.fillStyle = across(ctx, x, x + w, 'rgba(255,255,255,0.12)', 'rgba(0,0,0,0)', 'rgba(0,0,0,0.45)');
        ctx.fillRect(x, y, w, h);
    };
    if (name === 'colon') {
        COLON.forEach((y, i) => {
            box(W / 2 - 16, y - 8, 32, 26, PAPER[i]);
            ctx.fillStyle = '#ffd35a'; ctx.fillRect(W / 2 - 3, y - 8, 6, 26);
            bow(ctx, W / 2, y - 9, 0.42);
        });
        return;
    }
    const paper = PAPER[isDigit(name) ? +name % 4 : { am: 1, pm: 2, space: 0 }[name]];
    box(12, 58, 111, 176, paper);
    ctx.fillStyle = mix(paper[0], '#000000', 0.55); ctx.fillRect(12, 66, 111, 5);
    ctx.fillStyle = vertical(ctx, 42, 66, paper[1], paper[0]); roundRect(ctx, 6, 42, 123, 24, 3); ctx.fill();
    ctx.fillStyle = vertical(ctx, 42, 66, '#fff0a8', '#d89a1c'); ctx.fillRect(W / 2 - 8, 42, 16, 24);
    bow(ctx, W / 2, 34, 1.2);
    for (const g of layout(name, [36, 90, 63, 124])) {
        const w = isDigit(name) ? 17 : 12;
        ctx.save(); ctx.translate(3, 4); strokeGlyph(ctx, g, 'rgba(0,0,0,0.55)', w); ctx.restore();
        strokeGlyph(ctx, g, '#8a5a08', w + 1.5);
        // Satin: brighter where the ribbon turns to the light
        layer(ctx, (c) => {
            strokeGlyph(c, g, '#e0a828', w - 0.5);
            c.globalCompositeOperation = 'source-atop';
            for (const p of along(g, 1.5)) disc(c, p.x, p.y, w * 0.55, `rgba(255,246,190,${0.32 * Math.max(0, Math.cos(2 * p.a + p.s / 13))})`);
        });
        strokeGlyph(ctx, g, 'rgba(255,250,215,0.5)', 1.5);
    }
}

// ---- 10. Snowman, the digit in coal ----

function snowman(ctx, name) {
    const cx = W / 2;
    const snow = (x, y, r) => ball(ctx, x, y, r, '#ffffff', '#e2edf9', '#7f9fc6');
    const coal = (x, y, r) => ball(ctx, x, y, r, '#7a7f8c', '#22242c', '#06070a');
    const inCoal = (g, step, r) => { for (const p of along(g, step)) coal(p.x, p.y, r * (0.9 + 0.2 * Math.abs(Math.sin(p.s)))); };
    if (name === 'colon') { for (const y of COLON) snow(cx, y, 16); return; }
    for (const s of [-1, 1]) {
        line(ctx, [[cx + s * 45, 140], [cx + s * 61, 112], [cx + s * 65, 100]], '#6a4426', 4);
        line(ctx, [[cx + s * 61, 112], [cx + s * 53, 100]], '#6a4426', 3);
    }
    snow(cx, 172, 64);
    snow(cx, 70, 34);
    // Hat, face, scarf
    ctx.fillStyle = '#2a2d3a'; roundRect(ctx, cx - 21, 4, 42, 38, 4); ctx.fill(); roundRect(ctx, cx - 33, 38, 66, 7, 3.5); ctx.fill();
    ctx.fillStyle = '#c8202c'; ctx.fillRect(cx - 21, 29, 42, 9);
    ctx.fillStyle = 'rgba(255,255,255,0.16)'; ctx.fillRect(cx - 16, 7, 5, 21);
    for (const s of [-1, 1]) coal(cx + s * 12, 61, 4);
    poly(ctx, [[cx - 3, 67], [cx - 2, 76], [cx + 24, 75]], '#ff8a1e');
    for (let i = -3; i <= 3; i++) disc(ctx, cx + i * 5, 90 - i * i * 0.7, 1.8, '#1c1e26');
    const scarf = (dy, color, width) => {
        line(ctx, [[cx - 27, 98 + dy], [cx, 105 + dy], [cx + 27, 98 + dy]], color, width);
        line(ctx, [[cx + 27, 100 + dy], [cx + 37, 124 + dy]], color, width);
    };
    scarf(0, '#8a0f1a', 12); scarf(-1, '#d82834', 9);
    if (isDigit(name)) inCoal([name, cx - 26, 129, 52, 86], 9.5, 5.6);
    else if (isLetters(name)) for (const g of layout(name, [cx - 42, 144, 84, 54], { across: true, gap: 0.24 })) inCoal(g, 7.5, 4.2);
    else for (const y of [140, 168, 196]) coal(cx, y, 5.5);
}

// ---- 11. Written with a sparkler ----

function sparkler(ctx, name) {
    const rnd = rng('spark' + name), digit = isDigit(name);
    const burst = (x, y, n, r) => {
        for (let i = 0; i < n; i++) {
            const a = rnd() * Math.PI * 2, r1 = r * (0.3 + rnd() * 0.7), x1 = x + Math.cos(a) * r1, y1 = y + Math.sin(a) * r1;
            const g = ctx.createLinearGradient(x, y, x1, y1);
            g.addColorStop(0, 'rgba(255,250,220,0.95)'); g.addColorStop(1, 'rgba(255,140,20,0)');
            line(ctx, [[x, y], [x1, y1]], g, 0.7 + rnd());
            if (rnd() < 0.35) disc(ctx, x1, y1, 0.6 + rnd(), '#fff0b0');
        }
    };
    ctx.globalCompositeOperation = 'lighter';
    for (const g of layout(name, [30, 30, 75, 172])) {
        const pts = along(g, 2), end = pts[pts.length - 1];
        blurred(ctx, 6, () => strokeGlyph(ctx, g, 'rgba(255,110,10,0.75)', digit ? 18 : 13));
        blurred(ctx, 1.5, () => strokeGlyph(ctx, g, 'rgba(255,190,70,0.9)', digit ? 8 : 6));
        for (const p of pts) for (let k = 0; k < 2; k++) {
            // Sparks thrown off the line, bent down a little by their weight
            const a = rnd() * Math.PI * 2, l = 5 + rnd() * rnd() * 24;
            const x1 = p.x + Math.cos(a) * l, y1 = p.y + Math.sin(a) * l + l * 0.12;
            line(ctx, [[p.x, p.y], [x1, y1]], `rgba(255,${170 + Math.floor(rnd() * 70)},90,${0.12 + rnd() * 0.3})`, 0.8);
            if (rnd() < 0.2) disc(ctx, x1, y1, 0.5 + rnd() * 0.9, '#ffe6a0');
        }
        strokeGlyph(ctx, g, '#fffbe8', digit ? 3.6 : 2.8);
        if (digit) burst(end.x, end.y, 60, 32);
    }
    if (name === 'colon') for (const y of COLON) { burst(W / 2, y, 90, 26); disc(ctx, W / 2, y, 4, '#fffbe8'); }
}

// ---- 12. Fir garland with berries ----

function garland(ctx, name) {
    const rnd = rng('fir' + name);
    const greens = ['#0c3a1c', '#14582a', '#1f7a3a', '#3a9a52'];
    for (const g of layout(name, [27, 27, 81, 186])) {
        const digit = isDigit(name), k = digit ? 1 : 0.78;
        for (let pass = 0; pass < 4; pass++) for (const p of along(g, 1.6)) {
            const a = p.a + (rnd() < 0.5 ? 1 : -1) * (0.45 + rnd() * 0.75), l = (15 - pass * 1.6) * k * (0.75 + rnd() * 0.4);
            line(ctx, [[p.x, p.y], [p.x + Math.cos(a) * l, p.y + Math.sin(a) * l]], greens[pass], 1.5);
        }
        for (const p of along(g, 5)) if (rnd() < 0.5) disc(ctx, p.x + (rnd() - 0.5) * 18 * k, p.y - 4 - rnd() * 5, 0.8 + rnd() * 1.1, '#f2f8ff');
        along(g, digit ? 27 : 24).forEach((p, i) => {
            if (i % 2) glow(ctx, 'rgba(255,200,80,0.7)', 6, () => ball(ctx, p.x, p.y, 6.5 * k, '#fffbe0', '#e8b030', '#6a4204'));
            else for (const [dx, dy] of [[-4, 1], [4, 2], [0, -5]]) berry(ctx, p.x + dx * k, p.y + dy * k, 4 * k);
        });
    }
    if (name === 'colon') for (const y of COLON) {
        // Holly: two leaves and three berries
        for (const s of [-1, 1]) {
            ctx.save(); ctx.translate(W / 2, y); ctx.scale(s, 1); ctx.rotate(-0.3);
            ctx.fillStyle = '#1f7a3a'; ctx.beginPath(); ctx.moveTo(0, 0);
            for (const q of [[6, -4, 8, -10], [13, -5, 18, -9], [20, -4, 30, 0], [20, 4, 18, 9], [13, 5, 8, 10], [6, 4, 0, 0]]) ctx.quadraticCurveTo(...q);
            ctx.fill(); line(ctx, [[2, 0], [26, 0]], '#5ab870', 1.2);
            ctx.restore();
        }
        for (const [dx, dy] of [[-5, 2], [5, 2], [0, -5]]) berry(ctx, W / 2 + dx, y + dy, 5);
    }
}

// ---- 13. Stained glass ----

function stainedGlass(ctx, name) {
    const rnd = rng('glass' + name);
    // What is digit and what is background
    const mask = document.createElement('canvas'); mask.width = W; mask.height = H;
    const m = mask.getContext('2d');
    for (const g of layout(name, [30, 48, 75, 160])) strokeGlyph(m, g, '#fff', isDigit(name) ? 25 : 18);
    if (name === 'colon') for (const y of [100, 160]) disc(m, W / 2, y, 16, '#fff');
    const inGlyph = m.getImageData(0, 0, W, H).data;
    // Loose panes: the nearest of jittered points
    const seeds = [], S = 25;
    for (let y = -1; y < H / S + 1; y++) for (let x = -1; x < W / S + 1; x++) seeds.push([(x + 0.15 + rnd() * 0.7) * S, (y + 0.15 + rnd() * 0.7) * S, rnd(), rnd()]);
    const cold = [[20, 50, 150], [30, 90, 190], [14, 110, 120], [90, 30, 140], [16, 100, 60], [150, 16, 40]];
    const warm = [[255, 214, 90], [255, 186, 50], [255, 234, 150]];
    // Inside a pointed arch, d pixels from its edge
    const inside = (x, y, d) => {
        if (x < 5 + d || x > W - 5 - d || y > H - 5 - d) return false;
        const spring = 78, R = (W - 10) * 0.8;
        return y >= spring || (Math.hypot(x - 5 - R, y - spring) < R - d && Math.hypot(x - W + 5 + R, y - spring) < R - d);
    };
    const GLYPH = 10000, id = new Int32Array(W * H).fill(-1);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
        if (!inside(x, y, 4)) continue;
        let best = Infinity, k = 0;
        seeds.forEach(([sx, sy], i) => { const d = (sx - x) ** 2 + (sy - y) ** 2; if (d < best) { best = d; k = i; } });
        id[y * W + x] = k + (inGlyph[(y * W + x) * 4 + 3] > 127 ? GLYPH : 0);
    }
    // Lead: thick around the digit, thin between panes
    const isLead = (x, y, v) => {
        for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) {
            const X = x + dx, Y = y + dy;
            if (X < 0 || Y < 0 || X >= W || Y >= H) continue;
            const q = id[Y * W + X], d = Math.hypot(dx, dy);
            if (q !== v && (d < 1.2 || ((q >= GLYPH) !== (v >= GLYPH) && d < 2.5))) return true;
        }
        return false;
    };
    const img = ctx.getImageData(0, 0, W, H);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
        const o = (y * W + x) * 4, v = id[y * W + x];
        if (v < 0) {
            if (inside(x, y, 0)) { img.data[o] = 96; img.data[o + 1] = 92; img.data[o + 2] = 100; }
            continue;
        }
        const s = seeds[v % GLYPH], set = v >= GLYPH ? warm : cold, c = set[Math.floor(s[2] * set.length)];
        const light = isLead(x, y, v) ? 0.05
            : (0.78 + s[3] * 0.4) * (1.12 - Math.hypot(x - W / 2, y - 120) / 330) * (0.95 + 0.07 * Math.sin(x * 0.35 + y * 0.22 + s[2] * 9));
        for (let k = 0; k < 3; k++) img.data[o + k] = Math.min(255, c[k] * light);
    }
    ctx.putImageData(img, 0, 0);
}

// ---- 14. Made of snowflakes ----

function flakes(ctx, name) {
    let k = 0;
    for (const g of layout(name, [27, 27, 81, 186])) {
        const digit = isDigit(name);
        blurred(ctx, 5, () => strokeGlyph(ctx, g, 'rgba(50,120,230,0.7)', digit ? 20 : 15));
        for (const p of along(g, digit ? 21 : 18)) {
            const big = k % 2 === 0;
            glow(ctx, '#58a8ff', 6, () => snowflake(ctx, p.x, p.y, (big ? 14 : 10) * (digit ? 1 : 0.82), k, big ? '#ffffff' : '#cfe8ff', 1.9, k * 0.37));
            k++;
        }
    }
    if (name === 'colon') COLON.forEach((y, i) => glow(ctx, '#58a8ff', 10, () => snowflake(ctx, W / 2, y, 21, i + 1, '#ffffff', 2.4)));
}

// ---- 15. Northern lights ----

function aurora(ctx, name) {
    const rnd = rng('aurora' + name);
    ctx.fillStyle = vertical(ctx, 0, H, '#01030e', '#041030', '#0a2a48'); ctx.fillRect(0, 0, W, H);
    stars(ctx, rng('sky'), 60, 200);
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    // One ray, standing on (x, y)
    const ray = (x, y, h, k) => {
        ctx.fillStyle = vertical(ctx, y - h, y + 3, 'rgba(150,40,220,0)', `rgba(110,60,220,${0.12 * k})`, `rgba(20,220,140,${0.25 * k})`, `rgba(90,255,170,${0.5 * k})`);
        ctx.fillRect(x - 0.9, y - h, 1.8, h + 3);
    };
    for (const g of layout(name, [27, 48, 81, 146])) {
        const digit = isDigit(name), w = digit ? 11 : 8;
        // Each ray hangs from the line's shape; steep parts get fewer, or they'd pile up into a white bar
        for (const p of along(g, 1.2)) {
            const flat = Math.abs(Math.cos(p.a)), fold = Math.abs(Math.sin(p.x * 0.21 + p.y * 0.05));
            ray(p.x, p.y, (digit ? 1 : 0.65) * (26 + 34 * fold + rnd() * 10), 0.12 + 1.15 * flat * (0.45 + 0.55 * fold));
        }
        blurred(ctx, 6, () => strokeGlyph(ctx, g, 'rgba(20,210,120,0.6)', w + 7));
        // The bright edge, uneven along its length
        blurred(ctx, 2.4, () => { for (const p of along(g, 2)) disc(ctx, p.x, p.y, w * (0.42 + 0.16 * Math.sin(p.s * 0.13)), `rgba(70,255,160,${0.38 + 0.14 * Math.sin(p.s * 0.21 + 1)})`); });
    }
    if (name === 'colon') for (const y of [100, 156]) {
        for (let x = -9; x <= 9; x++) ray(W / 2 + x, y, 28 + rnd() * 14, 0.6);
        blurred(ctx, 2, () => disc(ctx, W / 2, y, 10, '#8affc0'));
    }
    if (name === 'space') for (let x = 0; x < W; x++) ray(x, 110 + Math.sin(x * 0.05) * 22, 60 + 20 * Math.sin(x * 0.4), 0.7);
    ctx.restore();
    // Snowy ground and firs, the light on the snow
    ctx.fillStyle = vertical(ctx, 208, H, '#4a9a98', '#12304a');
    ctx.beginPath(); ctx.moveTo(0, H); ctx.lineTo(0, 218); ctx.quadraticCurveTo(40, 206, 80, 216); ctx.quadraticCurveTo(110, 222, W, 212); ctx.lineTo(W, H); ctx.fill();
    const wood = rng('firs');
    for (const x of [4, 15, 27, 104, 117, 130]) fir(ctx, x, 222 + wood() * 6, 24 + wood() * 20, '#020a12');
}

// ---- 16. Lunar New Year lantern ----

function lantern(ctx, name) {
    const cx = W / 2;
    const one = (y, rx, ry, tassel) => {
        const cap = (cy) => { ctx.fillStyle = vertical(ctx, cy, cy + 11, '#fff0a8', '#c88a1c', '#7a4a08'); roundRect(ctx, cx - rx * 0.48, cy, rx * 0.95, 11, 3); ctx.fill(); };
        line(ctx, [[cx, y - ry - 28], [cx, y - ry]], '#c88a1c', 2);
        glow(ctx, 'rgba(255,40,20,0.8)', 16, () => {
            const g = ctx.createRadialGradient(cx, y, ry * 0.1, cx, y, rx * 1.12);
            g.addColorStop(0, '#ff5a30'); g.addColorStop(0.55, '#dc1a18'); g.addColorStop(1, '#6a0408');
            ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(cx, y, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
        });
        ctx.strokeStyle = 'rgba(90,0,4,0.55)'; ctx.lineWidth = 1.4;
        for (const k of [0.2, 0.42, 0.64, 0.84]) { ctx.beginPath(); ctx.ellipse(cx, y, rx * k, ry, 0, 0, Math.PI * 2); ctx.stroke(); }
        cap(y - ry - 6); cap(y + ry - 5);
        if (tassel) {
            const t = y + ry + 6;
            for (let i = -5; i <= 5; i++) line(ctx, [[cx + i * 0.7, t + 12], [cx + i * 1.7, t + tassel]], i % 2 ? '#e02a20' : '#ff6a40', 1.5);
            line(ctx, [[cx, t], [cx, t + 9]], '#ffd35a', 2); disc(ctx, cx, t + 10, 4.5, '#ffd35a');
        }
    };
    if (name === 'colon') {
        for (const y of COLON) glow(ctx, 'rgba(255,40,20,0.9)', 14, () => { ball(ctx, cx, y, 16, '#ff9a60', '#dc1a18', '#6a0408'); disc(ctx, cx, y, 5, '#ffd35a'); });
        return;
    }
    one(104, 63, 76, 48);
    for (const g of layout(name, [cx - 29, 56, 58, 96])) {
        const w = isDigit(name) ? 13 : 9;
        strokeGlyph(ctx, g, '#5a0206', w + 4);
        glow(ctx, 'rgba(255,220,90,0.7)', 7, () => strokeGlyph(ctx, g, vertical(ctx, 54, 154, '#fff4b8', '#ffc83a', '#ffe890'), w));
    }
}

// ---- 17. Advent candle: burns lower as the digit grows ----

function adventCandle(ctx, name) {
    const cx = W / 2, digit = isDigit(name);
    if (name === 'colon') { COLON.forEach((y) => flame(ctx, cx, y + 14, 30)); return; }
    const top = digit ? 48 + +name * 7 : 60, w = 84, x = cx - w / 2, lit = name !== 'space';
    if (lit) {
        // Its light on the dark behind
        const halo = ctx.createRadialGradient(cx, top - 18, 4, cx, top - 18, 92);
        halo.addColorStop(0, 'rgba(255,150,40,0.42)'); halo.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = halo; ctx.fillRect(0, 0, W, H);
    }
    ctx.fillStyle = across(ctx, x, x + w, '#6a0810', '#d8242c', '#b8141e', '#4a0409'); ctx.fillRect(x, top, w, 226 - top);
    // Glowing from inside near the flame, melted at the rim
    if (lit) { ctx.fillStyle = vertical(ctx, top, top + 40, 'rgba(255,150,60,0.6)', 'rgba(255,120,40,0)'); ctx.fillRect(x, top, w, 40); }
    for (const [dx, l] of [[-37, 22], [-28, 12], [30, 15], [38, 26]]) line(ctx, [[cx + dx, top + 4], [cx + dx, top + l]], '#e8483c', 6);
    ctx.fillStyle = '#ff8a58'; ctx.beginPath(); ctx.ellipse(cx, top, w / 2, 8, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#d83a28'; ctx.beginPath(); ctx.ellipse(cx, top + 1, w / 2 - 6, 5, 0, 0, Math.PI * 2); ctx.fill();
    line(ctx, [[cx, top], [cx + 1, top - 9]], '#5a4030', 2.5);
    if (lit) flame(ctx, cx + 1, top - 5, 36);
    for (const g of layout(name, [cx - 25, 134, 50, 70], { across: true, gap: 0.26 })) {
        ctx.save(); ctx.translate(1.5, 2); strokeGlyph(ctx, g, 'rgba(50,0,4,0.7)', digit ? 12 : 6.5); ctx.restore();
        strokeGlyph(ctx, g, '#fff2d0', digit ? 11 : 6);
    }
    // Fir twigs around the foot
    const rnd = rng('foot');
    for (let i = 0; i < 260; i++) {
        const px = 8 + rnd() * 119, a = -Math.PI / 2 + (px - cx) / 60 + (rnd() - 0.5) * 1.5, l = 7 + rnd() * 9;
        line(ctx, [[px, 236], [px + Math.cos(a) * l, 236 + Math.sin(a) * l]], ['#0c3a1c', '#1a6a32', '#2f8a48'][i % 3], 1.5);
    }
    for (const [px, py] of [[20, 226], [27, 231], [19, 234], [108, 231], [115, 226], [116, 234]]) berry(ctx, px, py, 4);
}

// ---- 18. Ski tracks ----

function skiTracks(ctx, name) {
    const rnd = rng('ski' + name), box = [32, 32, 71, 172];
    // Moonlit snow from above, soft dunes
    ctx.fillStyle = vertical(ctx, 0, H, '#8fb4e0', '#a9c8ec', '#7ea4d4'); ctx.fillRect(0, 0, W, H);
    blurred(ctx, 9, () => {
        for (let i = 0; i < 9; i++) {
            ctx.fillStyle = i % 2 ? 'rgba(220,236,255,0.55)' : 'rgba(80,116,176,0.35)';
            ctx.beginPath(); ctx.ellipse(rnd() * W, rnd() * H, 40, 12, -0.3, 0, Math.PI * 2); ctx.fill();
        }
    });
    const tree = (x, y, r) => {
        ctx.fillStyle = 'rgba(30,54,110,0.5)';
        ctx.beginPath(); ctx.ellipse(x + r * 0.7, y + r * 0.7, r * 1.15, r * 0.75, 0.78, 0, Math.PI * 2); ctx.fill();
        [['#0c3a2c', 1], ['#17604a', 0.72], ['#2f8a68', 0.44]].forEach(([c, k], j) => {
            const pts = [];
            for (let i = 0; i < 18; i++) { const q = r * k * (i % 2 ? 0.7 : 1), a = i * Math.PI / 9 + j * 0.2; pts.push([x + q * Math.cos(a), y + q * Math.sin(a)]); }
            poly(ctx, pts, c);
        });
        disc(ctx, x - r * 0.1, y - r * 0.1, r * 0.16, '#eef6ff');
    };
    for (const g of layout(name, box)) {
        const o = isDigit(name) ? 6 : 4.5;
        // Pressed snow with a groove for each ski
        strokeGlyph(ctx, g, '#dcebff', o * 2 + 13);
        strokeGlyph(ctx, g, '#4a6fae', o * 2 + 9);
        strokeGlyph(ctx, g, '#16305f', o * 2 + 5);
        strokeGlyph(ctx, g, '#6f96d0', o * 2 - 5);
    }
    for (const [x, y, r] of [[8, 14, 13], [125, 226, 15], [10, 226, 11], [126, 10, 10]]) tree(x, y, r);
    if (name === 'colon') for (const y of COLON) tree(W / 2, y, 18);
    if (isDigit(name)) {
        // The skier who made them
        const pts = along([name, ...box], 2), e = pts[pts.length - 1];
        ctx.save(); ctx.translate(e.x, e.y); ctx.rotate(e.a);
        for (const s of [-1, 1]) { line(ctx, [[-13, s * 5], [15, s * 5]], '#ffd23a', 3); line(ctx, [[2, s * 6], [-8, s * 14]], '#30343c', 1.5); }
        ctx.fillStyle = '#e0242c'; ctx.beginPath(); ctx.ellipse(0, 0, 6, 9, 0, 0, Math.PI * 2); ctx.fill();
        disc(ctx, 2, 0, 5, '#fff4e0'); disc(ctx, 0.5, 0, 4.6, '#1f56c0'); disc(ctx, -2, 0, 2, '#ffffff');
        ctx.restore();
    }
}

// ---- 19. Hot chocolate, the digit in its steam ----

function cocoa(ctx, name) {
    const cx = W / 2;
    const mallow = (x, y, s, turn) => {
        ctx.save(); ctx.translate(x, y); ctx.rotate(turn);
        ctx.fillStyle = vertical(ctx, -s, s, '#ffffff', '#e0c8c0'); roundRect(ctx, -s, -s * 0.8, s * 2, s * 1.6, s * 0.45); ctx.fill();
        ctx.restore();
    };
    if (name === 'colon') { COLON.forEach((y, i) => mallow(cx, y, 14, i ? 0.25 : -0.2)); return; }
    const warmth = ctx.createRadialGradient(cx, 178, 5, cx, 150, 110);
    warmth.addColorStop(0, 'rgba(150,70,20,0.55)'); warmth.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = warmth; ctx.fillRect(0, 0, W, H);
    blurred(ctx, 4, () => {
        for (const x of [cx - 28, cx, cx + 28]) {
            const pts = [];
            for (let y = 172; y >= (name === 'space' ? 50 : 146); y -= 3) pts.push([x + Math.sin(y * 0.07 + x) * 6, y]);
            line(ctx, pts, 'rgba(240,225,210,0.45)', 7);
        }
    });
    const rnd = rng('steam' + name);
    for (const g of layout(name, [31, 16, 73, 122])) {
        const w = isDigit(name) ? 17 : 12;
        blurred(ctx, 7, () => strokeGlyph(ctx, g, 'rgba(255,210,170,0.65)', w + 6));
        blurred(ctx, 2.2, () => strokeGlyph(ctx, g, 'rgba(255,246,236,0.92)', w * 0.72));
        // Curls coming off it
        blurred(ctx, 1.6, () => {
            for (const p of along(g, 16)) {
                if (rnd() < 0.4) continue;
                const s = rnd() < 0.5 ? -1 : 1;
                ctx.strokeStyle = 'rgba(255,240,225,0.4)'; ctx.lineWidth = 2.5;
                ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.bezierCurveTo(p.x + s * 12, p.y - 4, p.x + s * 12, p.y - 14, p.x + s * 4, p.y - 17); ctx.stroke();
            }
        });
    }
    // The mug
    ctx.strokeStyle = '#a8141e'; ctx.lineWidth = 9; ctx.beginPath(); ctx.ellipse(111, 199, 14, 17, 0, -1.6, 1.6); ctx.stroke();
    ctx.fillStyle = across(ctx, 18, 112, '#8a0c16', '#e83640', '#b8202a', '#7a0a12');
    ctx.beginPath(); ctx.moveTo(18, 172); ctx.lineTo(112, 172); ctx.lineTo(108, 222); ctx.quadraticCurveTo(106, 236, 92, 236); ctx.lineTo(38, 236); ctx.quadraticCurveTo(24, 236, 22, 222); ctx.fill();
    ctx.fillStyle = '#f0525a'; ctx.beginPath(); ctx.ellipse(65, 172, 47, 10, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#4a200c'; ctx.beginPath(); ctx.ellipse(65, 173, 42, 7.5, 0, 0, Math.PI * 2); ctx.fill();
    mallow(46, 169, 8, -0.3); mallow(66, 171, 8, 0.2); mallow(85, 169, 7.5, 0.5);
    for (const x of [36, 65, 94]) snowflake(ctx, x, 208, x === 65 ? 15 : 10, x === 65 ? 1 : 0, '#fff4ea', 1.9);
}

// ---- 20. New Year foil balloons ----

function foil(ctx, name) {
    const rnd = rng('foil' + name);
    const confetti = ['#ff4f6a', '#3ac0ff', '#ffd23a', '#7adf6a', '#c878ff'];
    for (let i = 0; i < 34; i++) {
        ctx.save(); ctx.translate(rnd() * W, rnd() * H); ctx.rotate(rnd() * 3);
        ctx.fillStyle = confetti[i % 5]; ctx.globalAlpha = 0.75; ctx.fillRect(-2.5, -1.3, 5, 2.6);
        ctx.restore();
    }
    const shine = (x, y, r) => {
        const q = r * 0.16;
        poly(ctx, [[x, y - r], [x + q, y - q], [x + r, y], [x + q, y + q], [x, y + r], [x - q, y + q], [x - r, y], [x - q, y - q]], '#ffffff');
    };
    for (const g of layout(name, [30, 26, 75, 184])) {
        const w = isDigit(name) ? 34 : 24;
        glow(ctx, 'rgba(255,180,60,0.45)', 12, () => strokeGlyph(ctx, g, '#5a3404', w));
        layer(ctx, (c) => {
            tube(c, g, w, '#6a3c04', '#ffd766', 0.12);
            c.globalCompositeOperation = 'source-atop';
            // Creases running in from the seam
            for (const p of along(g, 11)) for (const s of [-1, 1]) {
                if (rnd() < 0.35) continue;
                const a = p.a + s * Math.PI / 2 + (rnd() - 0.5) * 0.9, l = w * (0.18 + rnd() * 0.16);
                const x = p.x + Math.cos(p.a + s * Math.PI / 2) * w * 0.5, y = p.y + Math.sin(p.a + s * Math.PI / 2) * w * 0.5;
                const tip = [x - Math.cos(a) * l, y - Math.sin(a) * l], sx = Math.cos(p.a) * 2.6, sy = Math.sin(p.a) * 2.6;
                poly(c, [[x - sx, y - sy], [x, y], tip], 'rgba(90,48,0,0.38)');
                poly(c, [[x + sx, y + sy], [x, y], tip], 'rgba(255,244,190,0.4)');
            }
            // The highlight, and a darker reflection of the room below it
            blurred(c, 1.2, () => { c.translate(-w * 0.13, -w * 0.18); strokeGlyph(c, g, 'rgba(255,252,225,0.85)', w * 0.13); });
            blurred(c, 1.5, () => { c.translate(w * 0.16, w * 0.2); strokeGlyph(c, g, 'rgba(150,84,8,0.5)', w * 0.13); });
        });
        const p = along(g, 30)[1];
        shine(p.x - w * 0.15, p.y - w * 0.18, w * 0.34);
    }
    if (name === 'colon') for (const y of COLON) {
        glow(ctx, 'rgba(255,180,60,0.5)', 10, () => ball(ctx, W / 2, y, 18, '#fffbe0', '#ffcf58', '#6a3c04'));
        shine(W / 2 - 6, y - 7, 7);
    }
}

const WINTER = {
    candy_cane: candyCane,
    fairy_lights: fairyLights,
    glass_bauble: baubleFace,
    snow_globe: snowGlobe,
    knitted_jumper: jumper,
    menorah,
    advent_house: adventHouse,
    frosted_window: frostedWindow,
    gift_ribbon: gift,
    snowman,
    sparkler,
    fir_garland: garland,
    stained_glass: stainedGlass,
    snowflakes: flakes,
    northern_lights: aurora,
    lunar_lantern: lantern,
    advent_candle: adventCandle,
    ski_tracks: skiTracks,
    hot_cocoa: cocoa,
    foil_balloon: foil,
};
Object.assign(FACES, WINTER);
window.FACE_NAMES = Object.keys(FACES);
