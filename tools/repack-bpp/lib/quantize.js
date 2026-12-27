'use strict';
/*
 * Reduces an RGB image to a small palette for the clock. Two methods:
 *
 * - 'smooth' (default): colours compared in RGB with weights 2/4/3. Gradients (sky, glow, wood) get
 *   the finest steps; a small detail can take the colour of its surroundings.
 * - 'detail': colours compared in CIELAB, where distance follows what the eye sees, plus a detail
 *   rescue that gives small but clearly different areas an entry of their own. In RGB a dark teal and a
 *   brown-grey are close (about 30 levels apart), so 'smooth' may draw one as the other. Costs
 *   slightly coarser gradients.
 *
 * - Palette colours are snapped to RGB565, which is all the display can show anyway, so what you see
 *   in the comparison sheet is what the clock shows.
 * - Pure black stays black: near-black pixels are the background and are never dithered, so the area
 *   around a digit stays clean (dither noise on black is very visible on an IPS panel at night).
 * - Colours are chosen by weighted median cut, refined with k-means.
 * - Dithering: 'none', 'bayer' (ordered 8x8: stable, no crawling between digits) or 'fs' (Floyd-Steinberg).
 */

const snap565 = ([r, g, b]) => {
    // Round to the nearest representable value, then expand the way the panel does (top bits repeated)
    const q = (v, bits) => {
        const max = (1 << bits) - 1;
        const n = Math.max(0, Math.min(max, Math.round((v * max) / 255)));
        return Math.round((n * 255) / max);
    };
    return [q(r, 5), q(g, 6), q(b, 5)];
};
// What the firmware really does with a palette entry: truncate to 5/6/5 bits (no rounding)
const firmware565 = ([r, g, b]) => [(r >> 3) << 3, (g >> 2) << 2, (b >> 3) << 3];

/** sRGB (0..255) to CIELAB, D65 */
function lab([r, g, b]) {
    const lin = (v) => ((v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
    const R = lin(r), G = lin(g), B = lin(b);
    const f = (t) => (t > 216 / 24389 ? Math.cbrt(t) : ((24389 / 27) * t + 16) / 116);
    const x = f((0.4124 * R + 0.3576 * G + 0.1805 * B) / 0.95047);
    const y = f(0.2126 * R + 0.7152 * G + 0.0722 * B);
    const z = f((0.0193 * R + 0.1192 * G + 0.9505 * B) / 1.08883);
    return [116 * y - 16, 500 * (x - y), 200 * (y - z)];
}
// 'smooth': RGB scaled by the square roots of the channel weights, so plain squared distance on it is
// the weighted RGB distance 2*dr^2 + 4*dg^2 + 3*db^2
const RGB_SCALE = [Math.SQRT2, 2, Math.sqrt(3)];
const SPACES = {
    smooth: { of: (c) => [c[0] * RGB_SCALE[0], c[1] * RGB_SCALE[1], c[2] * RGB_SCALE[2]], split: RGB_SCALE },
    detail: { of: lab, split: [1, 1, 1] },
};

/** Squared ΔE (CIE76) */
const dE2 = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2;

// ΔE above this reads as a different colour rather than a nearby shade
const NOTICEABLE_DE = 20;
const NOTICEABLE = NOTICEABLE_DE ** 2;
// How much worse a noticeable error counts than a fine one, in the detail rescue. Median cut and
// k-means minimise the plain squared error, in which a small detail's few pixels hardly count.
const NOTICEABLE_PENALTY = 4;
const cost = (d) => (d > NOTICEABLE ? d * NOTICEABLE_PENALTY : d);

function isBackground(r, g, b, blackLevel) {
    return r <= blackLevel && g <= blackLevel && b <= blackLevel;
}

/** The image's colours: { c: rgb, l: lab, n: pixel count }, background left out */
function histogram(rgb, blackLevel, space) {
    const map = new Map();
    for (let i = 0; i < rgb.length; i += 3) {
        const r = rgb[i], g = rgb[i + 1], b = rgb[i + 2];
        if (isBackground(r, g, b, blackLevel)) continue;
        const key = (r << 16) | (g << 8) | b;
        map.set(key, (map.get(key) || 0) + 1);
    }
    return [...map].map(([k, n]) => {
        const c = [(k >> 16) & 255, (k >> 8) & 255, k & 255];
        return { c, v: space.of(c), n };
    });
}

/** A palette entry for a set of colours: their weighted mean in RGB (what gets drawn) */
function centre(members, space) {
    const n = members.reduce((s, e) => s + e.n, 0);
    const c = [0, 1, 2].map((ch) => members.reduce((s, e) => s + e.c[ch] * e.n, 0) / n);
    return { c, v: space.of(c) };
}

function medianCut(colors, boxes, space) {
    let queue = [colors];
    while (queue.length < boxes) {
        // Split the box with the most weighted spread (for 'smooth': range x channel weight, as before)
        let best = -1, bestScore = -1, bestCh = 0;
        queue.forEach((box, i) => {
            if (box.length < 2) return;
            const n = box.reduce((s, e) => s + e.n, 0);
            for (let ch = 0; ch < 3; ch++) {
                let lo = Infinity, hi = -Infinity;
                for (const { v } of box) {
                    lo = Math.min(lo, v[ch]);
                    hi = Math.max(hi, v[ch]);
                }
                const score = (hi - lo) * space.split[ch] * Math.sqrt(n);
                if (score > bestScore) [best, bestScore, bestCh] = [i, score, ch];
            }
        });
        if (best < 0) break;
        const box = queue[best].slice().sort((a, b) => a.v[bestCh] - b.v[bestCh]);
        const total = box.reduce((s, e) => s + e.n, 0);
        let acc = 0, cut = 1;
        for (; cut < box.length - 1; cut++) {
            acc += box[cut - 1].n;
            if (acc >= total / 2) break;
        }
        queue.splice(best, 1, box.slice(0, cut), box.slice(cut));
    }
    return queue.map((box) => centre(box, space));
}

function nearestIndex(v, centers) {
    let best = 0, bd = Infinity;
    for (let i = 0; i < centers.length; i++) {
        const d = dE2(v, centers[i].v);
        if (d < bd) [best, bd] = [i, d];
    }
    return best;
}

function kmeans(colors, centers, space, iterations = 8) {
    for (let it = 0; it < iterations; it++) {
        const groups = centers.map(() => []);
        for (const e of colors) groups[nearestIndex(e.v, centers)].push(e);
        centers = centers.map((p, i) => (groups[i].length ? centre(groups[i], space) : p));
    }
    return centers;
}

/**
 * Detail rescue: give a group of poorly matched pixels a palette entry of its own, dropping the entry
 * whose loss costs least, as long as that lowers the total error with noticeable errors weighted up.
 * Groups smaller than minPixels are left alone (noise, anti-aliasing).
 */
function rescueDetails(colors, centers, minPixels) {
    const space = SPACES.detail;   // .v is Lab here
    for (let round = 0; round < 2 * centers.length; round++) {
        // Per colour: the cheapest and second cheapest entry, so trying a swap is one pass
        let current = 0;
        const near = colors.map((e) => {
            let b1 = Infinity, i1 = -1, b2 = Infinity;
            centers.forEach((p, i) => {
                const d = cost(dE2(e.v, p.v));
                if (d < b1) [b2, b1, i1] = [b1, d, i];
                else if (d < b2) b2 = d;
            });
            current += e.n * b1;
            return { b1, i1, b2 };
        });

        // The poorly matched colours, worst first
        const bad = colors
            .map((e, k) => ({ ...e, d: dE2(e.v, centers[near[k].i1].v) }))
            .filter((e) => e.d > NOTICEABLE)
            .sort((a, b) => b.n * b.d - a.n * a.d);
        if (!bad.length) break;

        // Group them around seeds: colours one palette entry could draw well. Biggest group first,
        // then the next among what is left, so a small detail gets its turn too.
        const groups = [];
        let left = bad;
        while (left.length && groups.length < 8) {
            let group = null, weight = 0;
            for (const seed of left.slice(0, 40)) {
                const members = left.filter((e) => dE2(e.v, seed.v) <= NOTICEABLE);
                const w = members.reduce((s, e) => s + e.n, 0);
                if (w > weight) [group, weight] = [members, w];
            }
            if (weight < minPixels) break;
            groups.push(group);
            const taken = new Set(group);
            left = left.filter((e) => !taken.has(e));
        }

        // Swap in the first group that lowers the total, for the entry whose loss hurts least
        let best = null, bestCost = current;
        for (const group of groups) {
            const added = centre(group, space);
            const toAdded = colors.map((e) => cost(dE2(e.v, added.v)));
            for (let i = 0; i < centers.length; i++) {
                let t = 0;
                for (let k = 0; k < colors.length; k++) {
                    const others = near[k].i1 === i ? near[k].b2 : near[k].b1;
                    t += colors[k].n * Math.min(others, toAdded[k]);
                }
                if (t < bestCost) {
                    bestCost = t;
                    best = centers.slice();
                    best[i] = added;
                }
            }
            if (best) break;
        }
        if (!best) break;
        centers = best;
    }
    return centers;
}

/** Builds the palette: [black, ...up to size-1 colours], all RGB565-exact. */
function buildPalette(rgb, size, blackLevel, method) {
    const space = SPACES[method];
    if (!space) throw new Error(`unknown method '${method}': use smooth or detail`);
    const colors = histogram(rgb, blackLevel, space);
    const pixels = colors.reduce((s, e) => s + e.n, 0);
    let centers;
    const distinct = new Map();
    for (const e of colors) {
        const s = snap565(e.c).join();
        if (!distinct.has(s)) distinct.set(s, snap565(e.c));
    }
    if (distinct.size <= size - 1) {
        centers = [...distinct.values()];
    } else {
        let lc = kmeans(colors, medianCut(colors, size - 1, space), space);
        if (method === 'detail') lc = rescueDetails(colors, lc, Math.max(12, pixels / 1000));
        centers = lc.map((p) => snap565(p.c));
    }
    const seen = new Set(['0,0,0']);
    const palette = [[0, 0, 0]];
    for (const c of centers) {
        const k = c.join();
        if (!seen.has(k)) {
            seen.add(k);
            palette.push(c);
        }
    }
    return palette;
}

// Bayer 8x8, values 0..63
const BAYER = (() => {
    let cur = [[0]];
    for (let n = 1; n < 8; n *= 2) {
        const next = Array.from({ length: n * 2 }, () => new Array(n * 2));
        for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
            const v = cur[y][x] * 4;
            next[y][x] = v;
            next[y][x + n] = v + 2;
            next[y + n][x] = v + 3;
            next[y + n][x + n] = v + 1;
        }
        cur = next;
    }
    return cur;
})();

/** Nearest palette entry for an RGB colour, measured as the method does, cached */
function nearestFn(palette, space) {
    const cache = new Map();
    const pl = palette.map((c) => ({ v: space.of(c) }));
    return (r, g, b) => {
        r = Math.max(0, Math.min(255, Math.round(r)));
        g = Math.max(0, Math.min(255, Math.round(g)));
        b = Math.max(0, Math.min(255, Math.round(b)));
        const key = (r << 16) | (g << 8) | b;
        let idx = cache.get(key);
        if (idx === undefined) {
            idx = nearestIndex(space.of([r, g, b]), pl);
            cache.set(key, idx);
        }
        return idx;
    };
}

/**
 * @returns { palette, indices: Uint8Array }
 */
function quantize(img, { colors = 16, dither = 'none', strength = 1, blackLevel = 6, method = 'smooth' } = {}) {
    const { width, height, rgb } = img;
    const palette = buildPalette(rgb, colors, blackLevel, method);
    const nearest = nearestFn(palette, SPACES[method]);
    const indices = new Uint8Array(width * height);

    // Ordered dither spread: the typical RGB gap between palette colours
    let spread = 0;
    if (dither === 'bayer' && palette.length > 2) {
        const v = SPACES.smooth.of;
        const rgbDist = (p, q) => Math.sqrt(dE2(v(p), v(q)) / 3);   // weighted RGB, as the spread is added in RGB
        const gaps = palette.slice(1).map((p, i) => Math.min(...palette.filter((_, j) => j !== i + 1).map((q) => rgbDist(p, q))));
        spread = (gaps.reduce((a, b) => a + b, 0) / gaps.length) * strength;
    }

    const err = dither === 'fs' ? new Float32Array(width * height * 3) : null;
    for (let y = 0; y < height; y++) {
        const ltr = y % 2 === 0;
        for (let k = 0; k < width; k++) {
            const x = dither === 'fs' && !ltr ? width - 1 - k : k;
            const i = y * width + x;
            let r = rgb[i * 3], g = rgb[i * 3 + 1], b = rgb[i * 3 + 2];
            if (isBackground(r, g, b, blackLevel)) {
                indices[i] = 0;
                continue;
            }
            if (dither === 'bayer') {
                const t = (BAYER[y & 7][x & 7] + 0.5) / 64 - 0.5;
                r += t * spread; g += t * spread; b += t * spread;
            } else if (dither === 'fs') {
                r += err[i * 3]; g += err[i * 3 + 1]; b += err[i * 3 + 2];
            }
            const idx = nearest(r, g, b);
            indices[i] = idx;
            if (dither === 'fs') {
                const p = palette[idx];
                const e = [r - p[0], g - p[1], b - p[2]];
                const dx = ltr ? 1 : -1;
                const spreadTo = (xx, yy, f) => {
                    if (xx < 0 || xx >= width || yy >= height) return;
                    const o = (yy * width + xx) * 3;
                    if (isBackground(rgb[o], rgb[o + 1], rgb[o + 2], blackLevel)) return;   // keep the background clean
                    err[o] += e[0] * f * strength; err[o + 1] += e[1] * f * strength; err[o + 2] += e[2] * f * strength;
                };
                spreadTo(x + dx, y, 7 / 16);
                spreadTo(x - dx, y + 1, 3 / 16);
                spreadTo(x, y + 1, 5 / 16);
                spreadTo(x + dx, y + 1, 1 / 16);
            }
        }
    }
    return { palette, indices };
}

const rgbOf565 = (v) => [(v >> 11) << 3, ((v >> 5) & 63) << 2, (v & 31) << 3];

/** PSNR (dB) between two RGB565 renderings of the same image. */
function psnr565(a, b) {
    let se = 0;
    for (let i = 0; i < a.length; i++) {
        const p = rgbOf565(a[i]), q = rgbOf565(b[i]);
        se += (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2;
    }
    const mse = se / (a.length * 3);
    return mse === 0 ? Infinity : 10 * Math.log10((255 * 255) / mse);
}

/**
 * Share of pixels (0..1) drawn in a noticeably different colour (ΔE > NOTICEABLE_DE): catches lost
 * details that PSNR averages away.
 */
function offShare565(a, b) {
    const cache = new Map();
    const labOf = (v) => cache.get(v) || (cache.set(v, lab(rgbOf565(v))), cache.get(v));
    let off = 0;
    for (let i = 0; i < a.length; i++) if (a[i] !== b[i] && dE2(labOf(a[i]), labOf(b[i])) > NOTICEABLE) off++;
    return off / a.length;
}

module.exports = { quantize, psnr565, offShare565, firmware565, lab, NOTICEABLE_DE, METHODS: Object.keys(SPACES) };
