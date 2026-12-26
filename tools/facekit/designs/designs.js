/*
 * Clock faces drawn from scratch on a 135x240 canvas, one image at a time: drawFace(face, image) with image
 * one of 0-9, colon, space, am, pm. Everything here is made in this file (a 5x7 pixel font, stroke letters,
 * shapes), so the faces carry no one else's artwork or fonts.
 *
 * Black is the background throughout: on an IPS display anything else shows as a grey glow.
 */
'use strict';

const W = 135, H = 240;

// ---- Shared bits ----

// A 5x7 pixel font: digits and the letters AM/PM need
const FONT = {
    0: ['01110', '10001', '10011', '10101', '11001', '10001', '01110'],
    1: ['00100', '01100', '00100', '00100', '00100', '00100', '01110'],
    2: ['01110', '10001', '00001', '00010', '00100', '01000', '11111'],
    3: ['11111', '00010', '00100', '00010', '00001', '10001', '01110'],
    4: ['00010', '00110', '01010', '10010', '11111', '00010', '00010'],
    5: ['11111', '10000', '11110', '00001', '00001', '10001', '01110'],
    6: ['00110', '01000', '10000', '11110', '10001', '10001', '01110'],
    7: ['11111', '00001', '00010', '00100', '01000', '01000', '01000'],
    8: ['01110', '10001', '10001', '01110', '10001', '10001', '01110'],
    9: ['01110', '10001', '10001', '01111', '00001', '00010', '01100'],
    A: ['01110', '10001', '10001', '11111', '10001', '10001', '10001'],
    M: ['10001', '11011', '10101', '10101', '10001', '10001', '10001'],
    P: ['11110', '10001', '10001', '11110', '10000', '10000', '10000'],
};
const isDigit = (n) => /^[0-9]$/.test(n);

function forEachPixel(ch, fn) {
    FONT[ch].forEach((row, y) => [...row].forEach((bit, x) => { if (bit === '1') fn(x, y); }));
}

// Small pixel text, e.g. labels: each font pixel a square of size s
function pixelText(ctx, text, cx, cy, s, color) {
    const w = text.length * 6 * s - s, x0 = Math.round(cx - w / 2), y0 = Math.round(cy - 3.5 * s);
    ctx.fillStyle = color;
    [...text].forEach((ch, i) => forEachPixel(ch, (x, y) => ctx.fillRect(x0 + (i * 6 + x) * s, y0 + y * s, s, s)));
}

// Repeatable randomness, so a face looks the same every time it's built
function rng(seed) {
    let a = 0;
    for (const c of String(seed)) a = (Math.imul(a ^ c.charCodeAt(0), 2654435761) >>> 0);
    return () => {
        a = (a + 0x6d2b79f5) >>> 0;
        let t = a;
        t = Math.imul(t ^ (t >>> 15), t | 1);
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
}

function roundRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
}

function glow(ctx, color, blur, draw) {
    ctx.save();
    ctx.shadowColor = color;
    ctx.shadowBlur = blur;
    draw();
    ctx.restore();
}

// Stroke letters in a unit box (x 0-1, y 0-1, top down): lists of polylines
const STROKES = {
    I: [[[0.5, 0], [0.5, 1]]],
    V: [[[0, 0], [0.5, 1], [1, 0]]],
    X: [[[0, 0], [1, 1]], [[1, 0], [0, 1]]],
    N: [[[0, 1], [0, 0], [1, 1], [1, 0]]],
    A: [[[0, 1], [0.5, 0], [1, 1]], [[0.22, 0.62], [0.78, 0.62]]],
    M: [[[0, 1], [0, 0], [0.5, 0.6], [1, 0], [1, 1]]],
    P: [[[0, 1], [0, 0], [0.62, 0], ...arcPoints(0.62, 0.26, 0.26, -Math.PI / 2, Math.PI / 2, 10), [0, 0.52]]],
};
function arcPoints(cx, cy, r, a0, a1, n) {
    const pts = [];
    for (let i = 0; i <= n; i++) {
        const a = a0 + (a1 - a0) * i / n;
        pts.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]);
    }
    return pts;
}
const LETTER_WIDTH = { I: 0.18, V: 0.8, X: 0.8, N: 0.75, A: 0.8, M: 0.85, P: 0.62 };

// ---- 5. CRT phosphor: the pixel font on a terminal, with bloom and scan lines ----

function crt(color, ghost) {
    return (ctx, name) => {
        const s = 21, rowH = 26;                   // a font pixel: 21 wide, 26 tall (CRT pixels are tall)
        const gw = 5 * s, gh = 7 * rowH;
        const x0 = Math.round((W - gw) / 2), y0 = Math.round((H - gh) / 2);
        const cell = (x, y, c, blur) => glow(ctx, c, blur, () => {
            ctx.fillStyle = c;
            roundRect(ctx, x0 + x * s + 2, y0 + y * rowH + 2, s - 4, rowH - 4, 5);
            ctx.fill();
        });

        // The unlit phosphor of the 5x7 cell, barely there, so a digit sits in its place like on a terminal
        for (let y = 0; y < 7; y++) for (let x = 0; x < 5; x++) cell(x, y, ghost, 0);

        if (isDigit(name)) {
            forEachPixel(name, (x, y) => cell(x, y, color, 18));
        } else if (name === 'colon') {
            cell(2, 2, color, 18);
            cell(2, 4, color, 18);
        } else if (name === 'am' || name === 'pm') {
            // The two letters, smaller and stacked, in place of the 5x7 cell
            ctx.clearRect(0, 0, W, H);
            const k = 13;
            [name[0].toUpperCase(), 'M'].forEach((ch, i) => {
                const lx = Math.round((W - 5 * k) / 2), ly = 18 + i * 110;
                forEachPixel(ch, (x, y) => glow(ctx, color, 14, () => {
                    ctx.fillStyle = color;
                    roundRect(ctx, lx + x * k + 1, ly + y * 14 + 1, k - 2, 12, 3);
                    ctx.fill();
                }));
            });
        }

        // Scan lines: every third row darker
        ctx.fillStyle = 'rgba(0,0,0,0.5)';
        for (let y = 2; y < H; y += 3) ctx.fillRect(0, y, W, 1);
    };
}

// ---- 6a. Dice: two dice, top + bottom = the digit ----

const PIPS = {
    0: [], 1: [[1, 1]], 2: [[0, 0], [2, 2]], 3: [[0, 0], [1, 1], [2, 2]],
    4: [[0, 0], [2, 0], [0, 2], [2, 2]], 5: [[0, 0], [2, 0], [1, 1], [0, 2], [2, 2]],
};

function die(ctx, x, y, size, pips, rnd) {
    // Ivory body with a soft shade towards the bottom right, a darker rim
    glow(ctx, 'rgba(255,240,210,0.25)', 10, () => {
        const g = ctx.createLinearGradient(x, y, x + size, y + size);
        g.addColorStop(0, '#fffaf0');
        g.addColorStop(1, '#d9cfbf');
        ctx.fillStyle = g;
        roundRect(ctx, x, y, size, size, size * 0.18);
        ctx.fill();
    });
    ctx.strokeStyle = '#a89b88';
    ctx.lineWidth = 1.5;
    roundRect(ctx, x + 0.75, y + 0.75, size - 1.5, size - 1.5, size * 0.18);
    ctx.stroke();
    const r = size * 0.095;
    for (const [px, py] of PIPS[pips]) {
        const cx = x + size * (0.25 + 0.25 * px), cy = y + size * (0.25 + 0.25 * py);
        const g = ctx.createRadialGradient(cx - r * 0.3, cy - r * 0.3, r * 0.1, cx, cy, r);
        const red = pips === 1;   // the one is red, as on many dice
        g.addColorStop(0, red ? '#e0303a' : '#3a3a44');
        g.addColorStop(1, red ? '#8a0f18' : '#0e0e14');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
        ctx.fill();
    }
}

function dice(ctx, name) {
    const size = 96, x = (W - size) / 2;
    if (isDigit(name)) {
        const d = +name;
        die(ctx, x, 16, size, Math.ceil(d / 2));
        die(ctx, x, 128, size, Math.floor(d / 2));
    } else if (name === 'colon') {
        for (const cy of [88, 152]) {
            ctx.fillStyle = '#e8dfd0';
            ctx.beginPath();
            ctx.arc(W / 2, cy, 11, 0, Math.PI * 2);
            ctx.fill();
        }
    } else if (name === 'am' || name === 'pm') {
        // The letters as pips on a die
        [name[0].toUpperCase(), 'M'].forEach((ch, i) => {
            const y = 16 + i * 112;
            die(ctx, x, y, size, 0);
            ctx.fillStyle = '#1a1a22';
            forEachPixel(ch, (px, py) => {
                ctx.beginPath();
                ctx.arc(x + 24 + px * 12, y + 12 + py * 12, 4.6, 0, Math.PI * 2);
                ctx.fill();
            });
        });
    }
}

// ---- 6b. Chalk tally marks ----

function chalkLine(ctx, x1, y1, x2, y2, rnd, width = 7) {
    // Many thin, slightly offset passes with gaps, like chalk dragged over a board
    for (let p = 0; p < 9; p++) {
        const o = (rnd() - 0.5) * width;
        const a = Math.atan2(y2 - y1, x2 - x1) + Math.PI / 2;
        const dx = Math.cos(a) * o, dy = Math.sin(a) * o;
        const steps = 24;
        for (let i = 0; i < steps; i++) {
            if (rnd() < 0.12) continue;
            const t0 = i / steps, t1 = (i + 1) / steps;
            const wob = (t) => Math.sin(t * 7 + p) * 1.2;
            ctx.strokeStyle = `rgba(245,245,238,${0.35 + rnd() * 0.45})`;
            ctx.lineWidth = 1.2 + rnd() * 1.6;
            ctx.beginPath();
            ctx.moveTo(x1 + (x2 - x1) * t0 + dx + wob(t0), y1 + (y2 - y1) * t0 + dy);
            ctx.lineTo(x1 + (x2 - x1) * t1 + dx + wob(t1), y1 + (y2 - y1) * t1 + dy);
            ctx.stroke();
        }
    }
}

function tallyGroup(ctx, n, top, rnd) {
    // n strokes (1-5) in a 110 x 92 box; five is four crossed by a diagonal
    const gap = 24, h = 92;
    const left = W / 2 - 6 - (Math.min(n, 4) - 1) * gap / 2;
    for (let i = 0; i < Math.min(n, 4); i++) {
        const x = left + 6 + i * gap + (rnd() - 0.5) * 4;
        chalkLine(ctx, x + (rnd() - 0.5) * 5, top + (rnd() - 0.5) * 6, x + (rnd() - 0.5) * 5, top + h + (rnd() - 0.5) * 6, rnd);
    }
    if (n === 5) chalkLine(ctx, left - 4, top + h - 14, left + 3 * gap + 20, top + 12, rnd);
}

function chalkLetters(ctx, text, cx, top, size, rnd) {
    const widths = [...text].map((ch) => LETTER_WIDTH[ch] * size);
    const spacing = size * 0.22;
    let x = cx - (widths.reduce((a, b) => a + b, 0) + spacing * (text.length - 1)) / 2;
    [...text].forEach((ch, i) => {
        for (const line of STROKES[ch]) {
            for (let k = 0; k + 1 < line.length; k++) {
                const [ax, ay] = line[k], [bx, by] = line[k + 1];
                const lw = LETTER_WIDTH[ch];
                const X = (u) => x + (u - (ch === 'I' ? 0.5 - lw / 2 : 0)) * (ch === 'I' ? 1 : lw) * size;
                chalkLine(ctx, X(ax), top + ay * size, X(bx), top + by * size, rnd, 5);
            }
        }
        x += widths[i] + spacing;
    });
}

function chalk(ctx, name) {
    const rnd = rng('chalk' + name);
    if (isDigit(name)) {
        const d = +name;
        if (d === 0) {
            // An empty ring for nothing counted
            ctx.save();
            for (let p = 0; p < 9; p++) {
                ctx.strokeStyle = `rgba(245,245,238,${0.3 + rnd() * 0.4})`;
                ctx.lineWidth = 1.5 + rnd() * 1.5;
                ctx.beginPath();
                ctx.ellipse(W / 2 + (rnd() - 0.5) * 4, H / 2 + (rnd() - 0.5) * 4, 40 + rnd() * 4, 62 + rnd() * 4, 0.1, rnd(), rnd() + Math.PI * 1.97);
                ctx.stroke();
            }
            ctx.restore();
        } else if (d <= 5) {
            tallyGroup(ctx, d, 74, rnd);
        } else {
            tallyGroup(ctx, 5, 18, rnd);
            tallyGroup(ctx, d - 5, 130, rnd);
        }
    } else if (name === 'colon') {
        for (const cy of [88, 152]) {
            for (let p = 0; p < 30; p++) {
                ctx.fillStyle = `rgba(245,245,238,${0.3 + rnd() * 0.5})`;
                ctx.fillRect(W / 2 - 7 + rnd() * 14, cy - 7 + rnd() * 14, 2, 2);
            }
        }
    } else if (name === 'am' || name === 'pm') {
        chalkLetters(ctx, name[0].toUpperCase(), W / 2, 30, 74, rnd);
        chalkLetters(ctx, 'M', W / 2, 136, 74, rnd);
    }
}

// ---- 6c. Roman numerals in gold, on a plaque ----

const ROMAN = ['N', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX'];   // N: nulla, as medieval tables wrote zero

function goldLetters(ctx, text, cx, top, height) {
    const maxW = 100;   // inside the plaque, with room for the serifs at both ends
    const spacing = height * 0.12;
    let widths = [...text].map((ch) => LETTER_WIDTH[ch] * height * 0.62);
    let total = widths.reduce((a, b) => a + b, 0) + spacing * (text.length - 1);
    const squeeze = Math.min(1, maxW / total);
    widths = widths.map((w) => w * squeeze);
    total *= squeeze;
    const stroke = Math.max(5, 11 * squeeze);
    const gold = ctx.createLinearGradient(0, top, 0, top + height);
    gold.addColorStop(0, '#fff1b0');
    gold.addColorStop(0.45, '#e2b13c');
    gold.addColorStop(0.55, '#b8861b');
    gold.addColorStop(1, '#f5d27a');
    let x = cx - total / 2;
    const path = () => {
        ctx.beginPath();
        let lx = x;
        [...text].forEach((ch, i) => {
            const w = widths[i];
            for (const line of STROKES[ch]) {
                line.forEach(([u, v], k) => {
                    const px = ch === 'I' ? lx + w / 2 : lx + u * w, py = top + v * height;
                    if (k === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
                });
            }
            // Serifs: a short bar where a stroke ends on the top or bottom line
            for (const line of STROKES[ch]) {
                for (const [u, v] of [line[0], line[line.length - 1]]) {
                    if (v !== 0 && v !== 1) continue;
                    const px = ch === 'I' ? lx + w / 2 : lx + u * w, py = top + v * height;
                    ctx.moveTo(px - stroke * 1.1, py); ctx.lineTo(px + stroke * 1.1, py);
                }
            }
            lx += w + spacing * squeeze;
        });
    };
    // Shadow under, the gold, a thin light edge on top
    ctx.lineCap = 'butt';
    ctx.lineJoin = 'miter';
    ctx.miterLimit = 2.5;   // sharp joins (V, A, M) get cut off rather than spiking out
    ctx.save(); ctx.translate(2, 3); path(); ctx.strokeStyle = 'rgba(0,0,0,0.9)'; ctx.lineWidth = stroke; ctx.stroke(); ctx.restore();
    glow(ctx, 'rgba(255,200,80,0.35)', 10, () => { path(); ctx.strokeStyle = gold; ctx.lineWidth = stroke; ctx.stroke(); });
    path(); ctx.strokeStyle = 'rgba(255,250,220,0.55)'; ctx.lineWidth = 1.2; ctx.stroke();
}

function plaque(ctx) {
    ctx.strokeStyle = '#7a5a1c';
    ctx.lineWidth = 2;
    roundRect(ctx, 5, 5, W - 10, H - 10, 10); ctx.stroke();
    ctx.strokeStyle = '#3d2d0e';
    ctx.lineWidth = 1;
    roundRect(ctx, 10, 10, W - 20, H - 20, 7); ctx.stroke();
}

function roman(ctx, name) {
    plaque(ctx);
    if (isDigit(name)) {
        goldLetters(ctx, ROMAN[+name], W / 2, 62, 116);
    } else if (name === 'colon') {
        for (const cy of [92, 148]) {
            glow(ctx, 'rgba(255,200,80,0.4)', 8, () => {
                ctx.fillStyle = '#e2b13c';
                ctx.beginPath();
                ctx.moveTo(W / 2, cy - 10); ctx.lineTo(W / 2 + 10, cy); ctx.lineTo(W / 2, cy + 10); ctx.lineTo(W / 2 - 10, cy);
                ctx.fill();
            });
        }
    } else if (name === 'am' || name === 'pm') {
        goldLetters(ctx, name[0].toUpperCase(), W / 2, 34, 70);
        goldLetters(ctx, 'M', W / 2, 136, 70);
    }
}

// ---- 6d. Morse code on signal lamps ----

const MORSE = { 0: '-----', 1: '.----', 2: '..---', 3: '...--', 4: '....-', 5: '.....', 6: '-....', 7: '--...', 8: '---..', 9: '----.',
    A: '.-', M: '--', P: '.--.' };

function lamp(ctx, kind, cx, cy, lit) {
    const amber = lit ? '#ffb030' : '#2a1a08';
    const draw = () => {
        const g = ctx.createLinearGradient(0, cy - 11, 0, cy + 11);
        g.addColorStop(0, lit ? '#fff0c0' : '#3a2810');
        g.addColorStop(0.5, amber);
        g.addColorStop(1, lit ? '#d07010' : '#1c1206');
        ctx.fillStyle = g;
        if (kind === '.') {
            ctx.beginPath();
            ctx.arc(cx, cy, 12, 0, Math.PI * 2);
            ctx.fill();
        } else {
            roundRect(ctx, cx - 38, cy - 11, 76, 22, 11);
            ctx.fill();
        }
    };
    if (lit) glow(ctx, 'rgba(255,160,40,0.9)', 16, draw); else draw();
}

function morseRows(ctx, code, top, step) {
    [...code].forEach((k, i) => lamp(ctx, k, W / 2, top + i * step, true));
}

function morse(ctx, name) {
    if (isDigit(name)) {
        morseRows(ctx, MORSE[name], 30, 38);
        pixelText(ctx, name, W / 2, 222, 2, '#6a4a20');
    } else if (name === 'colon') {
        lamp(ctx, '.', W / 2, 92, true);
        lamp(ctx, '.', W / 2, 148, true);
    } else if (name === 'space') {
        // All five unlit
        for (let i = 0; i < 5; i++) lamp(ctx, '.', W / 2, 30 + i * 38, false);
    } else if (name === 'am' || name === 'pm') {
        const first = name[0].toUpperCase();
        // Each letter's code across, its name under it
        [[first, 46], ['M', 146]].forEach(([ch, y]) => {
            const code = MORSE[ch];
            const widths = [...code].map((k) => (k === '.' ? 24 : 40));
            let x = W / 2 - (widths.reduce((a, b) => a + b, 0) + 8 * (code.length - 1)) / 2;
            [...code].forEach((k, i) => {
                const draw = () => {
                    ctx.fillStyle = '#ffb030';
                    if (k === '.') { ctx.beginPath(); ctx.arc(x + 12, y, 12, 0, Math.PI * 2); ctx.fill(); }
                    else { roundRect(ctx, x, y - 11, 40, 22, 11); ctx.fill(); }
                };
                glow(ctx, 'rgba(255,160,40,0.9)', 14, draw);
                x += widths[i] + 8;
            });
            pixelText(ctx, ch, W / 2, y + 42, 3, '#6a4a20');
        });
    }
}

// ---- 6e. A gauge: the needle points at the digit ----

function gauge(ctx, name) {
    const cx = W / 2, cy = 78, R = 60;
    const angleOf = (d) => Math.PI * 0.75 + (d / 9) * Math.PI * 1.5;   // 0 at bottom left, 9 at bottom right, clockwise

    // Bezel and face
    const bezel = ctx.createLinearGradient(0, cy - R - 6, 0, cy + R + 6);
    bezel.addColorStop(0, '#d8d8dc'); bezel.addColorStop(0.5, '#6c6c74'); bezel.addColorStop(1, '#b8b8c0');
    ctx.fillStyle = bezel;
    ctx.beginPath(); ctx.arc(cx, cy, R + 5, 0, Math.PI * 2); ctx.fill();
    const face = ctx.createRadialGradient(cx, cy - 20, 5, cx, cy, R);
    face.addColorStop(0, '#26262c'); face.addColorStop(1, '#0c0c10');
    ctx.fillStyle = face;
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.fill();

    // Scale: a tick and a number for each digit, small ticks between
    for (let i = 0; i <= 18; i++) {
        const a = angleOf(i / 2), big = i % 2 === 0;
        ctx.strokeStyle = big ? '#f0f0f0' : '#8a8a92';
        ctx.lineWidth = big ? 2.5 : 1.2;
        ctx.beginPath();
        ctx.moveTo(cx + Math.cos(a) * (R - (big ? 12 : 7)), cy + Math.sin(a) * (R - (big ? 12 : 7)));
        ctx.lineTo(cx + Math.cos(a) * (R - 3), cy + Math.sin(a) * (R - 3));
        ctx.stroke();
        if (big) pixelText(ctx, String(i / 2), cx + Math.cos(a) * (R - 22), cy + Math.sin(a) * (R - 22), 1.6, '#d8d8d8');
    }
    // A red zone at the top end
    ctx.strokeStyle = '#b02020';
    ctx.lineWidth = 4;
    ctx.beginPath(); ctx.arc(cx, cy, R - 4, angleOf(7.5), angleOf(9)); ctx.stroke();

    const showNeedle = (d) => {
        const a = angleOf(d);
        glow(ctx, 'rgba(255,60,40,0.8)', 8, () => {
            ctx.strokeStyle = '#ff3b2a';
            ctx.lineWidth = 3.5;
            ctx.lineCap = 'round';
            ctx.beginPath();
            ctx.moveTo(cx - Math.cos(a) * 12, cy - Math.sin(a) * 12);
            ctx.lineTo(cx + Math.cos(a) * (R - 10), cy + Math.sin(a) * (R - 10));
            ctx.stroke();
        });
        const cap = ctx.createRadialGradient(cx - 2, cy - 2, 1, cx, cy, 8);
        cap.addColorStop(0, '#f4f4f4'); cap.addColorStop(1, '#4a4a50');
        ctx.fillStyle = cap;
        ctx.beginPath(); ctx.arc(cx, cy, 8, 0, Math.PI * 2); ctx.fill();
    };

    // A counter window under the gauge
    const window_ = (text) => {
        ctx.fillStyle = '#9a9aa2';
        roundRect(ctx, cx - 34, 158, 68, 72, 8); ctx.fill();
        const g = ctx.createLinearGradient(0, 162, 0, 226);
        g.addColorStop(0, '#060606'); g.addColorStop(0.5, '#1c1c1c'); g.addColorStop(1, '#060606');
        ctx.fillStyle = g;
        roundRect(ctx, cx - 30, 162, 60, 64, 6); ctx.fill();
        if (text) pixelText(ctx, text, cx, 194, text.length > 1 ? 4 : 7, '#f2f2f2');
    };

    if (isDigit(name)) {
        showNeedle(+name);
        window_(name);
    } else if (name === 'colon') {
        showNeedle(4.5);
        window_(':');
    } else if (name === 'space') {
        showNeedle(0);
        window_('');
    } else {
        showNeedle(name === 'am' ? 3 : 7.5);
        window_(name.toUpperCase());
    }
}
FONT[':'] = ['00000', '01100', '01100', '00000', '01100', '01100', '00000'];

// ---- 6f. Halloween: a pumpkin with the digit carved in ----

function pumpkin(ctx, cx, cy, carve) {
    const rx = 62, ry = 56;
    // Ribs: overlapping ellipses, darker at the edges
    const ribs = [[-42, 22, '#b85410'], [42, 22, '#b85410'], [-24, 34, '#d8681a'], [24, 34, '#d8681a'], [0, 40, '#ef7f22']];
    for (const [dx, w, c] of ribs) {
        const g = ctx.createRadialGradient(cx + dx - 6, cy - 18, 4, cx + dx, cy, ry);
        g.addColorStop(0, '#ffb060'); g.addColorStop(0.5, c); g.addColorStop(1, '#6a2a06');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.ellipse(cx + dx * 0.9, cy, w, ry, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = 'rgba(80,30,0,0.6)';
        ctx.lineWidth = 1.5;
        ctx.stroke();
    }
    // Stem
    ctx.fillStyle = '#3f6a1e';
    ctx.beginPath();
    ctx.moveTo(cx - 7, cy - ry + 6); ctx.quadraticCurveTo(cx - 4, cy - ry - 16, cx + 8, cy - ry - 22);
    ctx.lineTo(cx + 13, cy - ry - 17); ctx.quadraticCurveTo(cx + 4, cy - ry - 8, cx + 7, cy - ry + 6);
    ctx.fill();
    if (carve) carve(cx, cy, rx, ry);
}

function carvedGlyph(ctx, ch, cx, cy, k, rnd) {
    // The glyph's pixels as roughly cut blocks, glowing from inside
    const x0 = cx - 2.5 * k, y0 = cy - 3.5 * k * 1.15;
    // Each grid corner moved a little, the same for every block that shares it: a hand-cut look, no seams
    const jitter = {};
    const corner = (gx, gy) => {
        const key = gx + ',' + gy;
        if (!jitter[key]) jitter[key] = [(rnd() - 0.5) * 3, (rnd() - 0.5) * 3];
        return [x0 + gx * k + jitter[key][0], y0 + gy * k * 1.15 + jitter[key][1]];
    };
    const cells = [];
    forEachPixel(ch, (x, y) => cells.push([x, y]));
    const shape = () => {
        ctx.beginPath();
        for (const [x, y] of cells) {
            const pts = [corner(x, y), corner(x + 1, y), corner(x + 1, y + 1), corner(x, y + 1)];
            ctx.moveTo(...pts[0]);
            for (const p of pts.slice(1)) ctx.lineTo(...p);
            ctx.closePath();
        }
    };
    // The cut edge: a dark rim around the opening, deeper at the bottom right
    ctx.save(); ctx.translate(1.5, 2); shape(); ctx.strokeStyle = '#260a01'; ctx.lineWidth = 7; ctx.lineJoin = 'round'; ctx.stroke(); ctx.restore();
    const fire = ctx.createRadialGradient(cx, cy, 2, cx, cy, 5 * k);
    fire.addColorStop(0, '#fffbe0'); fire.addColorStop(0.5, '#ffe45a'); fire.addColorStop(1, '#ffb020');
    // Filled and stroked in its own colour, so the blocks join into one opening
    glow(ctx, 'rgba(255,200,60,0.9)', 12, () => { shape(); ctx.fillStyle = fire; ctx.strokeStyle = fire; ctx.lineWidth = 1; ctx.fill(); ctx.stroke(); });
}

function halloween(ctx, name) {
    const rnd = rng('pumpkin' + name);
    if (isDigit(name)) {
        pumpkin(ctx, W / 2, 140, (cx, cy) => carvedGlyph(ctx, name, cx, cy + 2, 13, rnd));
    } else if (name === 'space') {
        pumpkin(ctx, W / 2, 140, null);
    } else if (name === 'colon') {
        // Two candy corns
        for (const cy of [84, 150]) {
            const tri = (y0, y1, c, w0, w1) => {
                ctx.fillStyle = c;
                ctx.beginPath();
                ctx.moveTo(W / 2 - w0, y0); ctx.lineTo(W / 2 + w0, y0); ctx.lineTo(W / 2 + w1, y1); ctx.lineTo(W / 2 - w1, y1);
                ctx.fill();
            };
            tri(cy + 14, cy + 6, '#ffd23a', 13, 10.5);
            tri(cy + 6, cy - 4, '#ff8a1a', 10.5, 6);
            tri(cy - 4, cy - 14, '#f8f4e8', 6, 1);
        }
    } else {
        // Two small pumpkins, A or P and M carved
        const ch = name[0].toUpperCase();
        ctx.save(); ctx.translate(W / 2, 62); ctx.scale(0.62, 0.62); ctx.translate(-W / 2, -62);
        pumpkin(ctx, W / 2, 62, (cx, cy) => carvedGlyph(ctx, ch, cx, cy + 2, 13, rnd));
        ctx.restore();
        ctx.save(); ctx.translate(W / 2, 180); ctx.scale(0.62, 0.62); ctx.translate(-W / 2, -180);
        pumpkin(ctx, W / 2, 180, (cx, cy) => carvedGlyph(ctx, 'M', cx, cy + 2, 13, rnd));
        ctx.restore();
    }
}

// ---- The faces ----

const FACES = {
    crt: crt('#f4f4f4', '#181818'),   // white, for the Color button: any phosphor
    dice,
    chalk_tally: chalk,
    roman_gold: roman,
    morse_lamp: morse,
    gauge,
    pumpkin: halloween,
};

window.FACE_NAMES = Object.keys(FACES);
window.drawFace = (face, image) => {
    const canvas = document.createElement('canvas');
    canvas.width = W;
    canvas.height = H;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, W, H);
    FACES[face](ctx, image);
    return canvas;
};
