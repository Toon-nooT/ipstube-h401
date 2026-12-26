/*
 * What a face is made of. The ideas-*.js faces are drawn as flat shapes; media(c, kind, r) paints, prints, cuts or
 * stitches such a drawing again in a real material, so that five takes on an idea don't all look like the same
 * vector drawing. It works on the finished picture, at three times its size, and puts it back.
 *
 *   paint    oil, gouache, watercolor, pastel, airbrush
 *   draw     pencil, ink, engraving
 *   print    woodcut, riso, comic
 *   make     papercut, clay, felt, embroidery, crossstitch, mosaic, glass
 *   screen   film, vhs
 *
 * Which face gets which is in MEDIA at the end.
 */
'use strict';

const K3 = 3, MW = W * K3, MH = H * K3;

// ---- Tools: pictures are { d: Uint8ClampedArray of RGBA }, MW x MH ----

function big(c) {
    const m = document.createElement('canvas'); m.width = MW; m.height = MH;
    const q = m.getContext('2d', { willReadFrequently: true }); q.imageSmoothingQuality = 'high'; q.drawImage(c.canvas, 0, 0, MW, MH);
    return q;
}
const pixels = (q) => q.getImageData(0, 0, MW, MH);
function back(c, q) { c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.imageSmoothingQuality = 'high'; c.drawImage(q.canvas, 0, 0, W, H); c.restore(); }
function blurOf(q, px) { const m = document.createElement('canvas'); m.width = MW; m.height = MH; const z = m.getContext('2d', { willReadFrequently: true }); z.filter = `blur(${px}px)`; z.drawImage(q.canvas, 0, 0); z.filter = 'none'; const g = z.getImageData(0, 0, MW, MH), d = g.data; for (let i = 3; i < d.length; i += 4) if (d[i] && d[i] < 255) { const k = 255 / d[i]; d[i - 3] *= k; d[i - 2] *= k; d[i - 1] *= k; d[i] = 255; } return g; }
const clamp = (v, a = 0, b = 255) => (v < a ? a : v > b ? b : v);
const lumOf = (d, i) => d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11;

// Smooth noise from 0 to 1, features s pixels large
function noiseMap(r, s, turns = 1) {
    const out = new Float32Array(MW * MH); let amp = 1, sum = 0;
    for (let t = 0; t < turns; t++, s /= 2, amp /= 2) {
        const gw = Math.ceil(MW / s) + 2, gh = Math.ceil(MH / s) + 2, g = Float32Array.from({ length: gw * gh }, () => r()); sum += amp;
        for (let y = 0, i = 0; y < MH; y++) { const v = y / s, j = v | 0, b = v - j, fy = b * b * (3 - 2 * b); for (let x = 0; x < MW; x++, i++) { const u = x / s, k = u | 0, a = u - k, fx = a * a * (3 - 2 * a), p = j * gw + k; out[i] += amp * ((g[p] * (1 - fx) + g[p + 1] * fx) * (1 - fy) + (g[p + gw] * (1 - fx) + g[p + gw + 1] * fx) * fy); } }
    }
    for (let i = 0; i < out.length; i++) out[i] /= sum;
    return out;
}
// The picture with its shapes pushed about, as a hand would draw them
function wobble(q, r, amount, s) {
    const g = pixels(q), o = new Uint8ClampedArray(g.data), a = noiseMap(r, s), b = noiseMap(r, s);
    for (let y = 0, i = 0; y < MH; y++) for (let x = 0; x < MW; x++, i++) { const u = clamp(Math.round(x + (a[i] - 0.5) * amount * 2), 0, MW - 1), v = clamp(Math.round(y + (b[i] - 0.5) * amount * 2), 0, MH - 1), p = (v * MW + u) * 4, t = i * 4; g.data[t] = o[p]; g.data[t + 1] = o[p + 1]; g.data[t + 2] = o[p + 2]; }
    q.putImageData(g, 0, 0);
}
// The k colours a picture is mostly made of, the most common first, and which of them each pixel has
function colours(g, k, apart = 46) {
    const d = g.data, bins = new Map();
    for (let i = 0; i < d.length; i += 20) { const b = (d[i] >> 4) << 8 | (d[i + 1] >> 4) << 4 | d[i + 2] >> 4, e = bins.get(b) || [0, 0, 0, 0]; e[0]++; e[1] += d[i]; e[2] += d[i + 1]; e[3] += d[i + 2]; bins.set(b, e); }
    const all = [...bins.values()].map(([n, a, b, c]) => [a / n, b / n, c / n, n]).sort((a, b) => b[3] - a[3]), pal = [];
    const dist = (p, a, b, c) => Math.hypot(p[0] - a, p[1] - b, p[2] - c);
    for (const gap of [apart, apart * 0.6]) for (const e of all) if (pal.length < k && e[3] > 30 && pal.every((p) => dist(p, e[0], e[1], e[2]) > gap)) pal.push(e);
    const memo = new Int8Array(32768).fill(-1), at = new Uint8Array(MW * MH);
    for (let i = 0, j = 0; i < d.length; i += 4, j++) { const m = (d[i] >> 3) << 10 | (d[i + 1] >> 3) << 5 | d[i + 2] >> 3; if (memo[m] < 0) { let best = 1e9; pal.forEach((p, n) => { const e = dist(p, d[i], d[i + 1], d[i + 2]); if (e < best) { best = e; memo[m] = n; } }); } at[j] = memo[m]; }
    // of(i): the pixel's own shade if it's near its palette colour, which keeps the soft shading of a sky
    const T = tidy(at), of = (i) => { const p = pal[T[i]], j = i * 4; return dist(p, d[j], d[j + 1], d[j + 2]) < apart * 1.3 ? [d[j], d[j + 1], d[j + 2]] : p.slice(0, 3); };
    const J = joined(T, d); J.src = d; return { pal, at: J, of };
}
// Gives neighbouring regions that only fade into each other one number, so there's no edge between them
function joined(at, d) {
    const meet = new Map(), n = 64; for (let y = 6; y < MH - 6; y += 2) for (let x = 6; x < MW - 6; x += 2) { const i = y * MW + x; for (const [j, a, b] of [[i + 2, i - 4, i + 6], [i + 2 * MW, i - 4 * MW, i + 6 * MW]]) if (at[i] !== at[j]) { const k = Math.min(at[i], at[j]) * n + Math.max(at[i], at[j]), e = meet.get(k) || [0, 0], p = a * 4, q = b * 4; e[0]++; if (Math.abs(d[p] - d[q]) + Math.abs(d[p + 1] - d[q + 1]) + Math.abs(d[p + 2] - d[q + 2]) < 16) e[1]++; meet.set(k, e); } }
    const to = Uint8Array.from({ length: n }, (v, i) => i); const root = (v) => { while (to[v] !== v) v = to[v]; return v; };
    for (const [k, [all, soft]] of meet) if (soft > all * 0.2 && all > 8) { const a = root(k / n | 0), b = root(k % n); to[Math.max(a, b)] = Math.min(a, b); }
    return at.map((v) => root(v));
}
// How large the region is that each pixel is in, 0 to 1: small things get thinner lines, specks none
function girth(at, D, full = 9) {
    const out = new Float32Array(at.length), seen = new Uint8Array(at.length), stack = new Int32Array(at.length), list = new Int32Array(at.length);
    for (let s = 0; s < at.length; s++) { if (seen[s]) continue; let top = 0, n = 0, most = 0; stack[top++] = s; seen[s] = 1; while (top) { const i = stack[--top], x = i % MW; list[n++] = i; if (D[i] > most) most = D[i]; for (const j of [x ? i - 1 : -1, x < MW - 1 ? i + 1 : -1, i - MW, i + MW]) if (j >= 0 && j < at.length && !seen[j] && at[j] === at[i]) { seen[j] = 1; stack[top++] = j; } } const v = clamp((most - 3) / (full - 3), 0, 1); for (let k = 0; k < n; k++) out[list[k]] = v; }
    return out;
}
// Without the thin lines of in-between colours that smooth edges leave
function tidy(at, q = 2) { const o = new Uint8Array(at.length), n = new Uint8Array(64); for (let y = 0, i = 0; y < MH; y++) for (let x = 0; x < MW; x++, i++) { n.fill(0); let best = at[i]; for (let v = -q; v <= q; v += q) for (let u = -q; u <= q; u += q) { const yy = y + v, xx = x + u; if (yy < 0 || xx < 0 || yy >= MH || xx >= MW) continue; const c = at[yy * MW + xx]; if (++n[c] > n[best]) best = c; } o[i] = best; } return o; }
// How far every pixel is inside its own region, up to far. Where two of them fade into each other isn't an edge.
function depth(at, far) {
    const d = new Float32Array(at.length).fill(far), c = at.src, N = at.length;
    const hard = (i, step) => { const p = clamp(i - 4 * step, 0, N - 1) * 4, q = clamp(i + 3 * step, 0, N - 1) * 4; return Math.abs(c[p] - c[q]) + Math.abs(c[p + 1] - c[q + 1]) + Math.abs(c[p + 2] - c[q + 2]) > 30; };
    for (let y = 0, i = 0; y < MH; y++) for (let x = 0; x < MW; x++, i++) { if (x && at[i - 1] !== at[i] && hard(i, 1)) d[i] = d[i - 1] = 0; if (y && at[i - MW] !== at[i] && hard(i, MW)) d[i] = d[i - MW] = 0; }
    for (let y = 0, i = 0; y < MH; y++) for (let x = 0; x < MW; x++, i++) { let v = d[i]; if (x) v = Math.min(v, d[i - 1] + 1); if (y) { v = Math.min(v, d[i - MW] + 1); if (x) v = Math.min(v, d[i - MW - 1] + 1.4); if (x < MW - 1) v = Math.min(v, d[i - MW + 1] + 1.4); } d[i] = v; }
    for (let y = MH - 1, i = N - 1; y >= 0; y--) for (let x = MW - 1; x >= 0; x--, i--) { let v = d[i]; if (x < MW - 1) v = Math.min(v, d[i + 1] + 1); if (y < MH - 1) { v = Math.min(v, d[i + MW] + 1); if (x < MW - 1) v = Math.min(v, d[i + MW + 1] + 1.4); if (x) v = Math.min(v, d[i + MW - 1] + 1.4); } d[i] = v; }
    return d;
}
// Which way the shapes run at each point, from a blurred picture
function flow(g) {
    const d = g.data, a = new Float32Array(MW * MH), s = new Float32Array(MW * MH), L = (x, y) => lumOf(d, (clamp(y, 0, MH - 1) * MW + clamp(x, 0, MW - 1)) * 4);
    for (let y = 0, i = 0; y < MH; y++) for (let x = 0; x < MW; x++, i++) { const gx = L(x + 3, y) - L(x - 3, y), gy = L(x, y + 3) - L(x, y - 3); s[i] = Math.hypot(gx, gy); a[i] = Math.atan2(gy, gx) + Math.PI / 2; }
    return { a, s };
}
// each(x, y, i, pixel) gives [r, g, b]
function paintAll(q, each) { const g = pixels(q), d = g.data; for (let y = 0, i = 0; y < MH; y++) for (let x = 0; x < MW; x++, i++) { const o = each(x, y, i, d, i * 4); d[i * 4] = o[0]; d[i * 4 + 1] = o[1]; d[i * 4 + 2] = o[2]; d[i * 4 + 3] = 255; } q.putImageData(g, 0, 0); }
// Light from the top left on a surface of a certain height
function light(q, h, strength, shine = 0) { paintAll(q, (x, y, i, d, p) => { const l = x ? h[i - 1] : h[i], t = y ? h[i - MW] : h[i], v = clamp((h[i] - l + h[i] - t) * strength, -0.6, 0.6), s = v > 0.22 ? (v - 0.22) * shine : 0; return [0, 1, 2].map((k) => (v > 0 ? d[p + k] + (255 - d[p + k]) * v * 0.62 : d[p + k] * (1 + v)) + s * 255); }); }

const nearest = (pal, c) => { let k = 0, best = 1e9; for (let i = 0; i < pal.length; i++) { const e = Math.abs(pal[i][0] - c[0]) + Math.abs(pal[i][1] - c[1]) + Math.abs(pal[i][2] - c[2]); if (e < best) { best = e; k = i; } } return k; };

const MAKE = {
    // Loaded brushes: large strokes first, then smaller ones where they're needed, each of a few hairs
    oil(q, r, o = {}) {
        const src = blurOf(q, 1.5), soft = blurOf(q, 7), f = flow(blurOf(q, 5)), sd = src.data, turn = noiseMap(r, 130), relief = document.createElement('canvas'); relief.width = MW; relief.height = MH; const z = relief.getContext('2d', { willReadFrequently: true }); z.fillStyle = '#808080'; z.fillRect(0, 0, MW, MH);
        q.putImageData(soft, 0, 0); q.lineCap = z.lineCap = 'round';
        for (const [w, gap, need] of [[o.w || 21, 14, 0], [11, 8, 26], [6, 5, 34]]) {
            const now = pixels(q).data, spots = [];
            for (let y = 0; y < MH + gap; y += gap) for (let x = 0; x < MW + gap; x += gap) spots.push([x + (r() - 0.5) * gap * 1.6, y + (r() - 0.5) * gap * 1.6]);
            for (let i = spots.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [spots[i], spots[j]] = [spots[j], spots[i]]; }
            for (const [x, y] of spots) {
                const i = clamp(y | 0, 0, MH - 1) * MW + clamp(x | 0, 0, MW - 1), p = i * 4;
                if (need && Math.abs(now[p] - sd[p]) + Math.abs(now[p + 1] - sd[p + 1]) + Math.abs(now[p + 2] - sd[p + 2]) < need) continue;
                let a = f.s[i] > 9 ? f.a[i] : turn[i] * 7 + (o.turn || 0), len = 0, X = x, Y = y; const pts = [[x, y]];
                for (let k = 0; k < 7; k++) { const nx = X + Math.cos(a) * w * 0.6, ny = Y + Math.sin(a) * w * 0.6, j = clamp(ny | 0, 0, MH - 1) * MW + clamp(nx | 0, 0, MW - 1), e = j * 4; if (Math.abs(sd[e] - sd[p]) + Math.abs(sd[e + 1] - sd[p + 1]) + Math.abs(sd[e + 2] - sd[p + 2]) > 60) break; X = nx; Y = ny; pts.push([X, Y]); if (f.s[j] > 9) a = Math.cos(f.a[j] - a) < 0 ? f.a[j] + Math.PI : f.a[j]; len++; }
                const tint = (r() - 0.5) * (o.vary || 30), hairs = w > 8 ? 5 : 3;
                for (let h = 0; h < hairs; h++) { const off = (h / (hairs - 1) - 0.5) * w * 0.8, v = tint + (r() - 0.5) * 22, ox = -Math.sin(a) * off, oy = Math.cos(a) * off; for (const [k, col] of [[q, `rgb(${sd[p] + v},${sd[p + 1] + v},${sd[p + 2] + v * 0.8})`], [z, `rgb(${[0, 0, 0].fill(clamp(128 + v * 3.2)).join()})`]]) { k.strokeStyle = col; k.lineWidth = w / hairs * 1.7; k.beginPath(); pts.forEach(([u, t], n) => (n ? k.lineTo(u + ox, t + oy) : k.moveTo(u + ox, t + oy))); k.stroke(); } }
            }
        }
        const h = pixels(z).data, H1 = new Float32Array(MW * MH); for (let i = 0; i < H1.length; i++) H1[i] = h[i * 4] / 255; light(q, H1, o.bump || 0.75, 0.5);
    },
    // Opaque and dry: the brush leaves streaks in which the paper shows
    gouache(q, r) { wobble(q, r, 5, 34); const g = colours(pixels(q), 14, 26), a = noiseMap(r, 46, 2), fine = noiseMap(r, 3), D = depth(g.at, 12), n = r() * 9; paintAll(q, (x, y, i) => { const p = g.of(i), t = g.at[i] * 1.3 + n, s = Math.sin((x * Math.cos(t) + y * Math.sin(t)) * 0.9 + a[i] * 26) * 0.5 + 0.5, v = (a[i] - 0.5) * 46 + (s - 0.5) * 15 + (fine[i] - 0.5) * 12, dry = s > 0.8 && a[i] > 0.56 ? 0.24 : 0, e = D[i] < 2.4 ? -14 : 0; return [0, 1, 2].map((k) => { const c = p[k] + v + e; return c + ((k === 2 ? 224 : 240) - c) * dry; }); }); },
    // Washes on rough paper: pale in the middle, a dark rim where they dried, and they run a little
    watercolor(q, r) { wobble(q, r, 8, 40); const g = blurOf(q, 2.4), f = colours(pixels(q), 12, 34), D = depth(f.at, 16), wash = noiseMap(r, 90, 3), grit = noiseMap(r, 2.6), run = noiseMap(r, 16, 2), s = g.data; paintAll(q, (x, y, i, d, p) => { const rim = D[i] < 5 ? (5 - D[i]) / 5 * 0.34 : 0, gap = D[i] < 2 && run[i] > 0.62 ? 0.75 : 0, k = clamp(0.52 + wash[i] * 0.62 + rim + (grit[i] - 0.5) * 0.22, 0, 1.25) * (1 - gap); return [250, 247, 238].map((w, n) => w - (w - s[p + n]) * k); }); },
    // Chalky sticks over the grain of dark paper
    pastel(q, r) { wobble(q, r, 7, 28); const g = blurOf(q, 3).data, grain = noiseMap(r, 3.2), wide = noiseMap(r, 60, 2), t = 0.9; paintAll(q, (x, y, i, d, p) => { const L = lumOf(g, p) / 255, streak = Math.sin((x * Math.cos(t) + y * Math.sin(t)) * 0.55 + wide[i] * 30) * 0.16, cover = clamp((grain[i] + streak + 0.18 + L * 0.42 - 0.42) * 4, 0, 1), v = (wide[i] - 0.5) * 34; return [38, 36, 44].map((b, k) => b + (g[p + k] * 1.06 + 8 + v - b) * cover * 0.97); }); },
    // The grainy shading of old travel posters: every shape gets lighter to one side, in a spray of dots
    airbrush(q, r) { const g = colours(pixels(q), 12, 32), soft = [], D = depth(g.at, 60), s = noiseMap(r, 1.6), wide = noiseMap(r, 110); for (let k = 0; k < g.pal.length; k++) soft.push((r() - 0.5) * 0.3); paintAll(q, (x, y, i) => { const p = g.of(i), up = Math.max(0, i - 9 * MW - 9), side = g.at[up] !== g.at[i] ? 0.55 : 0, dn = Math.min(MW * MH - 1, i + 14 * MW + 14), low = g.at[dn] !== g.at[i] ? 0.62 : 0, v = (y / MH - 0.45) * 0.5 + soft[g.at[i]] + (wide[i] - 0.5) * 0.7 + low - side * 0.9, dot = s[i] * 0.86 + r() * 0.14; const m = v > 0 ? (dot < v * 0.62 ? 0.66 : 1) : 1, h = v < 0 ? (dot < -v * 0.6 ? 0.42 : 0) : 0; return [0, 1, 2].map((k) => { const c = p[k] * m; return c + ([255, 246, 224][k] - c) * h; }); }); },
    // Coloured pencil: layers of strokes on paper, pressed harder for deeper colours, with drawn outlines
    pencil(q, r) { wobble(q, r, 7, 30); const g = blurOf(q, 1.6).data, f = colours(pixels(q), 12, 34), D = depth(f.at, 8), tooth = noiseMap(r, 2.4), a = noiseMap(r, 36, 2); paintAll(q, (x, y, i, d, p) => { const deep = 1 - Math.min(g[p], g[p + 1], g[p + 2]) / 255; let cover = 0; for (const [t, s, need] of [[0.7, 6.4, 0], [1.0, 5.2, 0.35], [-0.5, 7, 0.62]]) { if (deep < need) continue; const u = (x * Math.cos(t) + y * Math.sin(t) + (a[i] - 0.5) * 26) / s, w = Math.abs(u - Math.floor(u) - 0.5) * 2; cover = 1 - (1 - cover) * (1 - clamp((0.72 + deep * 0.5 - w - tooth[i] * 0.75) * 2.2, 0, 0.94)); } const edge = D[i] < 3 && tooth[i] < 0.7 ? 0.7 : 0; return [252, 249, 240].map((w, k) => { const c = g[p + k] * 0.92, v = w + (c - w) * cover; return v + (c * 0.35 - v) * edge; }); }); },
    // A scratchy pen, with a wash of colour that doesn't keep to the lines
    ink(q, r) { wobble(q, r, 8, 26); const g = blurOf(q, 5).data, f = colours(pixels(q), 9, 46), D = depth(f.at, 9), G = girth(f.at, D), a = noiseMap(r, 24, 2), wash = noiseMap(r, 70, 2), hair = noiseMap(r, 5); paintAll(q, (x, y, i, d, p) => { const j = clamp(i + 5 + 4 * MW, 0, MW * MH - 1) * 4, L = lumOf(g, p) / 255, w = 0.42 + wash[i] * 0.5; let c = [251, 247, 236].map((v, k) => v - (v - Math.min(255, g[j + k] * 1.12 + 12)) * w), pen = G[i] && D[i] < (0.9 + a[i] * 3.2) * (0.35 + 0.65 * G[i]) ? 0.95 : 0; for (const [t, need, s] of [[0.8, 0.5, 8], [-0.8, 0.3, 8], [0, 0.16, 7]]) if (L < need) { const u = (x * Math.cos(t) + y * Math.sin(t) + (a[i] - 0.5) * 18) / s; if (Math.abs(u - Math.floor(u) - 0.5) * 2 < 0.3 * (0.6 + (need - L)) && hair[i] < 0.74) pen = Math.max(pen, 0.72); } return c.map((v, k) => v + ([26, 22, 30][k] - v) * pen); }); },
    // Lines cut in copper that swell where it's dark, printed on cream paper in one ink, with a tint by hand
    engraving(q, r, o = {}) { const g = blurOf(q, 2).data, f = colours(pixels(q), 9, 44), D = depth(f.at, 9), G = girth(f.at, D), a = noiseMap(r, 80, 2), dirt = noiseMap(r, 3), ink = o.ink || [44, 30, 28]; paintAll(q, (x, y, i, d, p) => { const L = lumOf(g, p) / 255, bend = Math.sin(x / 34 + f.at[i]) * 5 + a[i] * 34, u = (y + bend + f.at[i] * 2) / 7, w = Math.abs(u - Math.floor(u) - 0.5) * 2, v = (x + y * 0.35 + bend) / 8, w2 = Math.abs(v - Math.floor(v) - 0.5) * 2, dark = 0.98 - L * 0.94, on = w < dark * 1.02 || (L < 0.34 && w2 < (0.42 - L) * 1.7) || (G[i] && D[i] < 0.5 + G[i]); const t = o.tint === undefined ? 0.42 : o.tint; return [243, 232, 206].map((b, k) => { const c = b - (b - (g[p + k] * 0.8 + 50)) * t - (dirt[i] - 0.5) * 9; return on ? ink[k] + (c - ink[k]) * (dirt[i] > 0.8 ? 0.45 : 0.06) : c; }); }); },
    // Cut in wood: few inks, gouges along the grain and where light falls, ink that didn't take everywhere
    woodcut(q, r) { wobble(q, r, 6, 20); const g = colours(pixels(q), 6, 58), D = depth(g.at, 40), G = girth(g.at, D), a = noiseMap(r, 60, 2), n = noiseMap(r, 13), dry = noiseMap(r, 2.2), pal = g.pal.map((p) => [p[0] * 0.9 + 8, p[1] * 0.86 + 6, p[2] * 0.8 + 6]), dark = pal.reduce((b, p) => (lumOf(p, 0) < lumOf(b, 0) ? p : b)).map((v) => v * 0.42 + 8); paintAll(q, (x, y, i) => { const p = pal[nearest(g.pal, g.of(i))], L = lumOf(p, 0) / 255, t = g.at[i] * 1.1 + 0.3, u = (x * Math.sin(t) + y * Math.cos(t) + a[i] * 60) / 11, w = Math.abs(u - Math.floor(u) - 0.5) * 2; if (G[i] && D[i] < 0.6 + 2 * G[i] && n[i] < 0.86) return dark; const cut = w < 0.34 * (0.3 + n[i]) && n[i] > 0.4 && D[i] > 6; if (cut) return L > 0.45 ? p.map((v) => v * 0.72) : p.map((v, k) => v + ([240, 226, 196][k] - v) * 0.6); return dry[i] > 0.84 ? p.map((v, k) => v + ([240, 228, 200][k] - v) * 0.4) : p; }); },
    // Three fluorescent inks in screens of dots, that never quite line up
    riso(q, r, o = {}) { const g = blurOf(q, 1).data, inks = o.inks || [[0, 120, 191], [255, 72, 140], [255, 224, 20]], sh = inks.map(() => [Math.round((r() - 0.5) * 9), Math.round((r() - 0.5) * 9)]), s = noiseMap(r, 1.7), wide = noiseMap(r, 70, 2), ang = [0.26, 1.3, 0.78]; paintAll(q, (x, y, i) => { const c = [246, 241, 230]; for (let k = 0; k < 3; k++) { const u = clamp(x + sh[k][0], 0, MW - 1), v = clamp(y + sh[k][1], 0, MH - 1), p = (v * MW + u) * 4, much = 1 - g[p + k] / 255, a = ang[k], X = (x * Math.cos(a) + y * Math.sin(a)) / 6.2, Y = (y * Math.cos(a) - x * Math.sin(a)) / 6.2, dot = Math.hypot(X - Math.round(X), Y - Math.round(Y)) * 1.42, on = much > 0.86 ? 1 : dot < Math.sqrt(much) * 0.98 ? 1 : 0, t = on * (0.94 - (s[i] > 0.74 ? 0.4 : 0) - (wide[i] - 0.5) * 0.24); for (let n = 0; n < 3; n++) c[n] *= 1 - t * (1 - inks[k][n] / 255); } return c; }); },
    // Cheap print on yellowed paper: heavy black outlines, flat inks and dots for the tints
    comic(q, r) { wobble(q, r, 5, 40); const g = colours(pixels(q), 9, 42), D = depth(g.at, 9), G = girth(g.at, D), f = noiseMap(r, 22), age = noiseMap(r, 120, 3), s = noiseMap(r, 2), INK = [[232, 40, 40], [250, 206, 30], [30, 110, 200], [30, 150, 90], [240, 130, 40], [250, 214, 180], [250, 246, 232], [120, 70, 160], [130, 200, 232], [40, 36, 48], [244, 150, 170], [150, 96, 60]], near = g.pal.map((p) => [...INK].sort((a, b) => Math.hypot(a[0] - p[0], a[1] - p[1], a[2] - p[2]) - Math.hypot(b[0] - p[0], b[1] - p[1], b[2] - p[2])).slice(0, 2)); paintAll(q, (x, y, i) => { const j = clamp(i + 3 + 2 * MW, 0, MW * MH - 1), k0 = nearest(g.pal, g.of(j)), p = g.pal[k0], [a, b] = near[k0], da = Math.hypot(a[0] - p[0], a[1] - p[1], a[2] - p[2]), db = Math.hypot(b[0] - p[0], b[1] - p[1], b[2] - p[2]), t = da / (da + db), X = (x + y) / 8.4, Y = (y - x) / 8.4, dot = Math.hypot(X - Math.round(X), Y - Math.round(Y)); let c = t > 0.12 && dot < Math.sqrt(t) * 0.72 ? b : a; if (G[i] && D[i] < (2 + f[i] * 2.4) * (0.25 + 0.75 * G[i])) c = [24, 20, 26]; const y2 = (age[i] - 0.3) * 34; return [c[0] * 0.97 + 6 - y2 * 0.3 - (s[i] > 0.8 ? 14 : 0), c[1] * 0.95 + 4 - y2 * 0.55, c[2] * 0.86 - y2]; }); },
    // Sheets of coloured paper on top of each other, each with its own shadow
    papercut(q, r) {
        const g = colours(blurOf(q, 1.6), 9, 40), n = g.pal.length, fibre = noiseMap(r, 2), wide = noiseMap(r, 34, 2), edge = new Array(n).fill(0); for (let x = 0; x < MW; x += 3) { edge[g.at[x]]++; edge[g.at[(MH - 1) * MW + x]]++; } for (let y = 0; y < MH; y += 3) { edge[g.at[y * MW]]++; edge[g.at[y * MW + MW - 1]]++; }
        const order = g.pal.map((p, i) => i).sort((a, b) => edge[b] - edge[a] || g.pal[b][3] - g.pal[a][3]), rank = []; order.forEach((c, i) => { rank[c] = i; });
        { const im = q.createImageData(MW, MH); for (let i = 0; i < g.at.length; i++) im.data.set([...(g.at[i] === order[0] ? g.of(i) : g.pal[order[0]].slice(0, 3)), 255], i * 4); q.putImageData(im, 0, 0); }
        for (let k = 1; k < n; k++) { const m = document.createElement('canvas'); m.width = MW; m.height = MH; const z = m.getContext('2d'), im = z.createImageData(MW, MH), p = g.pal[order[k]]; for (let i = 0; i < g.at.length; i++) if (g.at[i] === order[k]) im.data.set([...g.of(i), 255], i * 4); void p; z.putImageData(im, 0, 0); q.save(); q.shadowColor = 'rgba(0,0,0,0.62)'; q.shadowBlur = 9; q.shadowOffsetX = 5; q.shadowOffsetY = 7; q.drawImage(m, 0, 0); q.restore(); }
        const up = (i) => (i > 2 * MW + 2 ? i - 2 * MW - 2 : i); paintAll(q, (x, y, i, d, p) => { const lip = rank[g.at[up(i)]] < rank[g.at[i]] ? 34 : 0, v = (fibre[i] - 0.5) * 20 + (wide[i] - 0.5) * 22 + lip; return [d[p] + v, d[p + 1] + v, d[p + 2] + v]; });
    },
    // Modelled by hand: round edges, dents and the prints of fingers
    clay(q, r) { wobble(q, r, 6, 26); const g = colours(blurOf(q, 1.5), 10, 38), R = 15, D = depth(g.at, R), dent = noiseMap(r, 26, 2), print = noiseMap(r, 70), h = new Float32Array(MW * MH), wide = noiseMap(r, 60, 2); for (let y = 0, i = 0; y < MH; y++) for (let x = 0; x < MW; x++, i++) { const t = 1 - D[i] / R, ridge = print[i] > 0.6 ? Math.sin(Math.hypot(x - 200, y - 330) * 0.95 + dent[i] * 9) * 0.05 * (print[i] - 0.6) * 5 : 0; h[i] = Math.sqrt(Math.max(0, 1 - t * t)) * 3.4 + dent[i] * 3 + ridge * 3; } paintAll(q, (x, y, i) => { const p = g.of(i), v = (wide[i] - 0.5) * 22, e = D[i] < 1.5 ? 0.72 : 1; return [0, 1, 2].map((k) => (p[k] * 0.94 + 8 + v) * e); }); light(q, h, 1.05, 0.55); },
    // Woolly cut-outs, sewn on with a running stitch
    felt(q, r) { wobble(q, r, 4, 24); const g = colours(blurOf(q, 1.8), 9, 40), D = depth(g.at, 16), hair = noiseMap(r, 1.8), fuzz = noiseMap(r, 7, 2), wide = noiseMap(r, 40, 2); const f = flow(blurOf(q, 4)); paintAll(q, (x, y, i) => { const p = g.of(i), shade = D[i] < 5 ? 0.66 + D[i] * 0.068 : 1, v = (hair[i] - 0.5) * 62 + (fuzz[i] - 0.5) * 40 + (wide[i] - 0.5) * 16; let c = [0, 1, 2].map((k) => (p[k] * 0.9 + 12 + v) * shade); if (g.at[i] !== 0 && D[i] > 7 && D[i] < 9.6) { const along = x * Math.cos(f.a[i]) + y * Math.sin(f.a[i]); if (((along % 17) + 17) % 17 < 10) { const lift = lumOf(p, 0) > 140 ? 0.45 : 1.7; c = c.map((s) => s * lift + (lift > 1 ? 60 : 0)); } } return c; }); },
    // Satin stitch: shiny threads side by side, another direction for each shape, on linen
    embroidery(q, r) { const g = colours(blurOf(q, 1.4), 10, 38), D = depth(g.at, 7), a = noiseMap(r, 50), jit = Float32Array.from({ length: 997 }, () => r()), n = r() * 3; paintAll(q, (x, y, i) => { const k = g.at[i], p = g.of(i); if (k === 0) { const w = ((x >> 2) + (y >> 2)) & 1, v = (w ? 13 : -13) + (x % 4 === 0 || y % 4 === 0 ? -15 : 0) + jit[((x >> 2) * 31 + (y >> 2) * 17) % 997] * 18 - 8; return [p[0] + v, p[1] + v, p[2] + v]; } const t = k * 0.83 + n, u = x * Math.cos(t) + y * Math.sin(t) + (a[i] - 0.5) * 12, v = y * Math.cos(t) - x * Math.sin(t), thread = Math.floor(u / 5) + 2000, across = u / 5 - Math.floor(u / 5), stitch = ((v + jit[thread % 997] * 46) % 46 + 46) % 46, shine = Math.sin(across * Math.PI) * 0.6 + 0.52 + (stitch > 14 && stitch < 26 ? 0.2 : 0) - (stitch < 2.2 ? 0.3 : 0) + (jit[(thread * 7) % 997] - 0.5) * 0.18, rim = D[i] < 2 ? 0.6 : 1; return [0, 1, 2].map((c) => (p[c] * shine + (shine > 1 ? 24 : 0)) * rim); }); },
    // Counted on squares of canvas, three pixels each
    crossstitch(q, r) { const s = 9, src = blurOf(q, 3).data, g = colours(blurOf(q, 1), 16, 26); q.fillStyle = '#e9e0cc'; q.fillRect(0, 0, MW, MH); for (let y = 0; y < MH; y += s) for (let x = 0; x < MW; x += s) { disc(q, x, y, 1.6, '#a59a80'); const i = (y + 4) * MW + x + 4, p = g.pal[nearest(g.pal, g.of(i))], j = (r() - 0.5) * 24, col = (v) => `rgb(${[0, 1, 2].map((k) => clamp(Math.round(p[k] * v + j))).join()})`; q.lineCap = 'round'; for (const [x1, y1, x2, y2, v] of [[x + 1, y + s - 1, x + s - 1, y + 1, 0.74], [x + 1, y + 1, x + s - 1, y + s - 1, 1]]) { line(q, [[x1, y1], [x2, y2]], col(v * 0.72), 6); line(q, [[x1, y1 - 0.6], [x2, y2 - 0.6]], col(v), 4.6); line(q, [[x1, y1 - 1.8], [x2, y2 - 1.8]], col(v * 1.22), 1.3); } } void src; },
    // Little stones in cement, laid along the shapes
    mosaic(q, r, o = {}) {
        const s = o.s || 12, src = blurOf(q, 2).data, gw = Math.ceil(MW / s) + 2, gh = Math.ceil(MH / s) + 2, sx = new Float32Array(gw * gh), sy = new Float32Array(gw * gh), col = [], tilt = [];
        for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) { const k = j * gw + i; sx[k] = (i - 0.5 + (j & 1 ? 0.5 : 0) + (r() - 0.5) * 0.45) * s; sy[k] = (j - 0.5 + (r() - 0.5) * 0.45) * s; const p = (clamp(Math.round(sy[k]), 0, MH - 1) * MW + clamp(Math.round(sx[k]), 0, MW - 1)) * 4, v = (r() - 0.5) * 44; col.push([src[p] + v, src[p + 1] + v, src[p + 2] + v * 0.8]); tilt.push([(r() - 0.5) * 0.07, (r() - 0.5) * 0.07]); }
        const rough = noiseMap(r, 3); paintAll(q, (x, y, i) => { const cx = Math.floor(x / s + 0.5), cy = Math.floor(y / s + 0.5); let a = 1e9, b = 1e9, k = 0; for (let v = -1; v <= 2; v++) for (let u = -1; u <= 1; u++) { const n = clamp(cy + v, 0, gh - 1) * gw + clamp(cx + u, 0, gw - 1), e = Math.max(Math.abs(sx[n] - x), Math.abs(sy[n] - y)) * 0.6 + Math.hypot(sx[n] - x, sy[n] - y) * 0.4; if (e < a) { b = a; a = e; k = n; } else if (e < b && n !== k) b = e; } const gap = b - a; if (gap < 1.5) return [118 + rough[i] * 40, 110 + rough[i] * 38, 100 + rough[i] * 34]; const l = (tilt[k][0] * (x - sx[k]) + tilt[k][1] * (y - sy[k])) * 3 + (gap < 3.4 ? (x + y < sx[k] + sy[k] ? 0.22 : -0.26) : 0) + (rough[i] - 0.5) * 0.12; return col[k].map((c) => (l > 0 ? c + (255 - c) * l : c * (1 + l))); });
    },
    // Coloured glass in lead, with light through it
    glass(q, r) {
        const g = colours(blurOf(q, 1.5), 11, 34), D = depth(g.at, 14), G = girth(g.at, D), s = 62, gw = Math.ceil(MW / s) + 2, gh = Math.ceil(MH / s) + 2, pts = [], tint = []; for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) { pts.push([(i - 0.5 + (r() - 0.5) * 0.9) * s, (j - 0.5 + (r() - 0.5) * 0.9) * s]); tint.push((r() - 0.5) * 0.42); }
        const flaw = noiseMap(r, 15, 2), wide = noiseMap(r, 110); paintAll(q, (x, y, i) => { const cx = Math.floor(x / s + 0.5), cy = Math.floor(y / s + 0.5); let a = 1e9, b = 1e9, k = 0; for (let v = -1; v <= 2; v++) for (let u = -1; u <= 2; u++) { const n = clamp(cy + v, 0, gh - 1) * gw + clamp(cx + u, 0, gw - 1), e = Math.hypot(pts[n][0] - x, pts[n][1] - y); if (e < a) { if (n !== k) b = a; a = e; k = n; } else if (e < b && n !== k) b = e; } const lead = Math.min(D[i] - 0.6, (b - a) * 0.7), p = g.of(i), wide2 = 0.9 + 1.8 * Math.min(1, G[i] + (D[i] - 0.6 > (b - a) * 0.7 ? 1 : 0)); if (lead < wide2 && (G[i] || D[i] - 0.6 > (b - a) * 0.7)) { const v = lead < wide2 * 0.55 ? 58 : 24; return [v, v, v + 5]; } const v = 0.86 + tint[k] + (flaw[i] - 0.5) * 0.4 + (wide[i] - 0.4) * 0.6 - (lead < 5 ? 0.18 : 0); return [0, 1, 2].map((c) => (p[c] * 1.02 + 12) * v + (v > 1 ? (v - 1) * 110 : 0)); });
    },
    // Old film: silver grain, light that spills, dust, scratches, darker corners
    film(q, r, o = {}) { const soft = blurOf(q, 12).data, s = noiseMap(r, 1.7), s2 = noiseMap(r, 3), cr = Array.from({ length: 5 }, () => [r() * MW, r() * 3, r()]), tone = o.tone; paintAll(q, (x, y, i, d, p) => { const vig = 1 - 0.62 * Math.pow(Math.hypot(x / MW - 0.5, y / MH - 0.5) * 1.35, 2.6), grain = (s[i] - 0.5) * 58 + (s2[i] - 0.5) * 24, L = lumOf(d, p); let v = 0; for (const [cx, w, k] of cr) if (Math.abs(x - cx - Math.sin(y / 60 + k * 9) * 2) < 0.9 && Math.sin(y / 90 + k * 20) > w - 1.6) v = 34; return [0, 1, 2].map((k) => { let c = d[p + k] * 0.9 + Math.max(0, soft[p + k] - 110) * 0.42; if (tone) { const m = (L * 0.92 + Math.max(0, lumOf(soft, p) - 110) * 0.4) / 255, m2 = m * m * (3 - 2 * m); c = tone[0][k] + (tone[1][k] - tone[0][k]) * m2; } return (c + grain + v) * vig; }); }); for (let i = 0; i < 16; i++) line(q, [[0, 0], [4 + r() * 9, r() * 8 - 4], [9 + r() * 8, r() * 9]].map(([a, b], n, l) => (l.ox = l.ox || r() * MW, l.oy = l.oy || r() * MH, [a + l.ox, b + l.oy])), i % 3 ? 'rgba(255,250,235,0.55)' : 'rgba(10,8,8,0.6)', 1.3); },
    // A tape that was played too often
    vhs(q, r) { const g = blurOf(q, 1.4).data, wide = blurOf(q, 9).data, s = noiseMap(r, 1.8), jump = Float32Array.from({ length: MH }, (v, y) => (Math.sin(y / 31) + Math.sin(y / 11 + 2)) * 1.1), t = 60 + r() * 520; for (let y = 0; y < MH; y++) { const e = Math.abs(y - t); if (e < 20) jump[y] += (20 - e) * 0.9 * (r() + 0.4); } paintAll(q, (x, y, i) => { const u = x + jump[y], at = (dx) => (y * MW + clamp(Math.round(u + dx), 0, MW - 1)) * 4, a = at(-7), b = at(0), c = at(8), scan = y % 6 < 2 ? 0.72 : 1.06, n = (s[i] - 0.5) * 34 + (Math.abs(y - t) < 9 && s[i] > 0.62 ? 120 : 0); return [(g[a] * 0.8 + wide[a] * 0.3) * scan + n, (g[b + 1] * 0.8 + wide[b + 1] * 0.26) * scan + n, (g[c + 2] * 0.8 + wide[c + 2] * 0.34) * scan + n + 8]; }); },
};

function media(c, kind, r) {
    const [name, option] = kind.split(':'), q = big(c);
    MAKE[name](q, r, option ? MEDIA_OPTIONS[option] : undefined);
    back(c, q);
}
const MEDIA_OPTIONS = {
    sepia: { tone: [[24, 14, 10], [252, 232, 196]] }, noir: { tone: [[6, 7, 10], [240, 242, 240]] }, blue: { tone: [[4, 10, 30], [226, 240, 255]] },
    bold: { w: 30, vary: 46, bump: 1.05 }, swirl: { w: 16, vary: 40, bump: 0.9, turn: 1.4 }, bank: { ink: [24, 60, 56], tint: 0.5 }, red: { ink: [110, 26, 24], tint: 0.3 },
    small: { s: 9 }, large: { s: 17 }, warm: { inks: [[0, 131, 138], [255, 90, 70], [255, 200, 60]] }, cool: { inks: [[50, 60, 170], [240, 90, 190], [130, 230, 150]] },
};

// For each idea, the material of its five takes. "-" leaves it as it's drawn.
const MEDIA = window.MEDIA = Object.fromEntries(`
gold_leaf clay oil oil:swirl embroidery papercut
thin_bronze oil clay engraving oil:bold clay
dreamvillage oil:swirl gouache pastel watercolor oil
dot_infinity clay - felt - glass
blobs gouache oil papercut felt oil:swirl
outlines comic - riso gouache pencil
impossible engraving pencil woodcut engraving:bank woodcut
fruit oil:bold oil gouache watercolor pastel
candlelit oil oil:bold oil pastel pastel
ballet pastel oil:swirl pastel watercolor gouache
streetart - riso - airbrush film
wrapped oil papercut gouache pencil felt
bmovie comic riso airbrush film:sepia comic
western airbrush woodcut film:sepia engraving oil:bold
disaster oil:bold woodcut airbrush riso gouache
synthaction vhs - vhs airbrush -
heist riso:warm papercut airbrush film:noir ink
spy_spiral riso papercut riso:warm airbrush -
kung_fu ink woodcut airbrush ink vhs
space_opera airbrush oil gouache airbrush riso:cool
romcom gouache watercolor airbrush pencil papercut
submarine airbrush film:blue woodcut comic riso
musical airbrush gouache oil papercut film:noir
bollywood oil:bold gouache woodcut comic embroidery
jump_cut film:noir film film:noir film:sepia film:noir
paris_cafe oil:swirl watercolor film:noir vhs ink
title_card film film - - -
handheld film film:blue film:noir film:sepia film
symmetry gouache papercut airbrush watercolor airbrush
corridor film airbrush film:blue - papercut
subtitled film:blue oil film watercolor film:noir
silent_card film:sepia film:noir film:sepia engraving film:noir
blood - film woodcut film ink
flicker_bulb film film:noir ink film:blue film:sepia
scratched - - - - -
tv vhs vhs vhs film:noir vhs
graveyard ink papercut watercolor engraving film:noir
creepy_doll clay felt ink film pencil
tentacles engraving ink watercolor clay airbrush
zombie_hands comic ink film:noir woodcut riso:cool
clean_line - comic - gouache -
moontrip - comic gouache - riso
oldvillage ink comic watercolor comic pencil
lone_cowboy comic ink riso:warm comic watercolor
forest_folk watercolor pencil gouache papercut felt
gadget comic ink pencil comic -
desertscifi ink airbrush watercolor ink riso:cool
balloons comic riso ink comic papercut
strip ink comic pencil watercolor ink
hero_splash comic comic riso comic woodcut
comix comic ink riso:cool comic ink
rubber_hose film:noir film:sepia papercut film:noir comic
stickmen pencil ink pencil - ink
chicken clay papercut felt woodcut gouache
banana_peel comic riso:warm oil - ink
sock_puppets felt felt papercut crossstitch felt
thief ink papercut comic woodcut gouache
moustache engraving riso:warm gouache ink woodcut
crayon pencil pastel pencil pastel pencil
block_train clay papercut felt gouache crossstitch
dinosaurs papercut felt woodcut oil clay
unicorn felt papercut embroidery gouache clay
pirate_ship woodcut watercolor papercut embroidery ink
farm felt clay felt crossstitch gouache
castle papercut watercolor gouache embroidery engraving
bath_time clay papercut gouache watercolor felt
monster clay felt pencil papercut clay
play_dough clay clay clay clay clay
binary_rain - - vhs - -
code - - vhs - -
resistor airbrush - - papercut clay
twenty_sided glass oil woodcut comic felt
chem_lab glass riso pencil - watercolor
slide_rule woodcut airbrush engraving - clay
equations - - - - -
vector - vhs - - -
schematic - - - riso:cool engraving
server_rack - airbrush vhs - papercut
black_hole oil:swirl airbrush woodcut pastel riso:warm
launch airbrush film gouache riso clay
moon_walk film papercut comic airbrush engraving
mars_rover airbrush oil woodcut gouache watercolor
visor airbrush oil comic riso:cool gouache
station papercut airbrush watercolor pencil riso
nebula oil:swirl pastel airbrush glass oil
alien gouache watercolor papercut clay airbrush
punk_zine riso riso woodcut comic riso:cool
psych oil:swirl embroidery airbrush glass gouache
heavy_metal airbrush ink film:blue engraving embroidery
hip_hop airbrush vhs riso:warm comic pencil
techno_flyer - - - vhs airbrush
reggae woodcut riso:warm watercolor papercut gouache
jazz_club woodcut papercut film:noir riso oil
lightstick - vhs - airbrush -
synth_pop airbrush - clay papercut vhs
festival crossstitch gouache airbrush watercolor papercut
video - vhs film - papercut
ring_light airbrush - clay film felt
dance - - riso:cool papercut clay
likes - clay papercut comic -
aztec clay embroidery woodcut mosaic mosaic:small
maya glass clay gouache woodcut oil
inca mosaic embroidery pastel engraving watercolor
carpet embroidery crossstitch embroidery crossstitch embroidery
indus clay clay clay woodcut clay
benin clay clay woodcut embroidery clay
greek watercolor gouache oil mosaic airbrush
dutch oil:swirl engraving gouache oil crossstitch
belgian comic airbrush embroidery oil papercut
talavera gouache clay watercolor watercolor mosaic
tartan embroidery embroidery felt felt oil
japanese woodcut ink papercut embroidery ink
santa airbrush felt papercut gouache watercolor
reindeer clay papercut woodcut crossstitch oil
xmas_tree oil gouache felt - pastel
penguins papercut pencil clay comic felt
fireworks pastel riso:warm glass oil:swirl papercut
hanukkah papercut oil glass watercolor mosaic
ramadan oil airbrush embroidery papercut mosaic
diwali oil:bold mosaic pastel embroidery glass
lunar_year papercut comic embroidery ink woodcut
easter watercolor crossstitch clay pencil felt
halloween woodcut papercut clay oil papercut
thanksgiving felt oil gouache woodcut embroidery
st_patrick airbrush papercut embroidery engraving:bank riso:cool
for_mum watercolor gouache felt pastel crossstitch
for_dad woodcut comic engraving airbrush ink
baby papercut clay pencil felt watercolor
pride oil:bold clay crossstitch comic -
dogs clay ink papercut pastel gouache
under_sea airbrush clay glass airbrush comic
sports oil riso:warm airbrush film:noir gouache
football gouache papercut film comic riso
bicycle airbrush watercolor engraving pencil riso:warm
spanish oil:bold watercolor gouache papercut mosaic:large
brazilian papercut airbrush oil gouache watercolor
egyptian airbrush glass woodcut engraving gouache
nordic woodcut gouache crossstitch pastel clay
italian oil:swirl comic film:sepia pencil mosaic
drinks airbrush woodcut oil watercolor papercut
weather clay oil:swirl ink felt papercut
gardening pencil embroidery oil:swirl watercolor clay
jobs airbrush papercut comic gouache felt
`.trim().split('\n').map((l) => l.split(' ')).map(([base, ...five]) => [base, five]));
