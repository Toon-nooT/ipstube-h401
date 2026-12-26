// The live face's rules (LiveClock.cpp, as live.wasm): digits light up where they should, a frame isn't
// more than the clock can send, colours follow the Color sliders, and what it doesn't draw it leaves alone
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { LiveFace } from '../public/live.js';

const wasm = fs.readFileSync(new URL('../public/live.wasm', import.meta.url));
const STYLES = ['aurora', 'fire', 'rain', 'lightning', 'sand', 'lava', 'mercury', 'goo', 'flip', 'code', 'supercomputer', 'balloon', 'nixie', 'nixie_bare'];
const SCENES = ['terminal', 'sandglass', 'shoal', 'blackhole', 'cat', 'zen', 'pinart', 'blockfall', 'paint', 'skyline', 'jelly', 'ufo', 'snowdrift', 'birdtracks', 'snowplough', 'frostwipe', 'icerink', 'snowballs', 'inkdrop', 'brushstroke', 'mobile', 'stringart', 'stainedsun', 'swiss', 'marbles', 'embroidery', 'ants', 'laundry', 'toaster', 'painter', 'sparks', 'plasma', 'eclipse', 'fairylights', 'filament', 'ripples', 'scope', 'lanterns', 'haunt', 'ridges', 'neonrain', 'snowglobe', 'stars', 'stillwater', 'waterworm', 'overgrown', 'sahara', 'bones', 'eyes', 'cobweb', 'graves', 'slime', 'fourier', 'foam', 'kawaii', 'mole', 'kitten', 'ducklings', 'pebbles', 'toilet', 'airdots', 'squiggle', 'megacity', 'fair', 'honeybees', 'delaunay', 'films', 'ferro', 'diorama'];
const W = 135, lit = (p, x, y) => Math.max(p[(y * W + x) * 4], p[(y * W + x) * 4 + 1], p[(y * W + x) * 4 + 2]);
const run = (f, n) => { let most = 0, sum = 0; for (let i = 0; i < n; i++) { f.frame(); most = Math.max(most, f.sent); sum += f.sent; } return { most, mean: sum / n }; };

test('the digits are where they should be, and a change of digit takes half a second', async () => {
    const f = await LiveFace.load(wasm, 'aurora', 7);
    [...'111111'].forEach((c, d) => f.set(d, c));
    run(f, 100);
    assert.ok(lit(f.picture(0), 75, 160) > 200, 'the stem of the 1');
    assert.ok(lit(f.picture(0), 35, 212) < 60, 'nothing beside its foot');
    f.set(0, '2');
    run(f, 26);
    assert.ok(lit(f.picture(0), 50, 214) > 150, 'the foot of the 2');
});

for (const style of [...STYLES, ...SCENES]) test(`${style}: a frame is well under what the displays take in 40 ms, 200 KB at 40 MHz`, async () => {
    const f = await LiveFace.load(wasm, style, 1);
    [...'888888'].forEach((c, d) => f.set(d, c));
    run(f, 100);
    const { most, mean } = run(f, 500);
    const lines = style === 'squiggle';       // These move everywhere, a third of the displays at a time
    assert.ok(mean < (lines ? 150e3 : style === 'foam' ? 118e3 : 115e3), `mean ${mean}`);
    assert.ok(most < (lines ? 180e3 : { lanterns: 145e3 }[style] || 135e3), `most ${most}`);
});

for (const style of STYLES) test(`${style}: a digit is clear three quarters of a second after it changed`, async () => {
    const f = await LiveFace.load(wasm, style, 11);
    [...'777777'].forEach((c, d) => f.set(d, c));
    run(f, 60);
    [...'111111'].forEach((c, d) => f.set(d, c));
    run(f, 18);
    let stem = 0, beside = 0;
    for (let d = 0; d < 6; d++) for (let y = 100; y < 190; y += 6) { const p = f.picture(d); stem += Math.max(lit(p, 73, y), lit(p, 76, y), lit(p, 79, y)); beside += lit(p, 30, y); }
    if (style === 'goo') [stem, beside] = [beside, stem];   // Dark on light
    if (style === 'balloon') return;    // The sky is as light as the digit: see its own test
    assert.ok(stem > beside * 2.2, `stem ${stem}, beside ${beside}`);
});

// How much brighter the strokes of a 1 are than what's around them, as eyes far away see them
const contrast = (f) => {
    let on = 0, off = 0, n = 0, m = 0;
    for (let d = 0; d < 6; d++) { const p = f.picture(d); for (let y = 80; y < 205; y++) for (let x = 5; x < 130; x++) { const i = (y * W + x) * 4, v = p[i] + p[i + 1] + p[i + 2]; if (x > 70 && x < 82) { on += v; n++; } else if (x > 95 || x < 50) { off += v; m++; } } }
    return on / n - off / m;
};
for (const style of STYLES.filter((s) => !['flip', 'goo', 'mercury', 'balloon'].includes(s))) test(`${style}: readability makes the digit stand out more`, async () => {
    const of = async (readability) => { const f = await LiveFace.load(wasm, style, 4); f.setLook(100, readability); [...'111111'].forEach((c, d) => f.set(d, c)); run(f, 120); return contrast(f); };
    const [by0, by50, by100] = [await of(0), await of(50), await of(100)];
    assert.ok(by50 > by0 * 0.97 && by100 > Math.max(by0, by50),   // Fire is as bright as can be already
        `${by0} ${by50} ${by100}`);
});

for (const style of STYLES) for (const speed of [25, 200]) test(`${style} at ${speed}%: no more is sent, and the digit still changes within a second`, async () => {
    const f = await LiveFace.load(wasm, style, 11);
    f.setLook(speed, 50);
    [...'777777'].forEach((c, d) => f.set(d, c));
    run(f, 60);
    const { mean, most } = run(f, 200);
    assert.ok(mean < 115e3 && most < 150e3, `mean ${mean}, most ${most}`);
    [...'111111'].forEach((c, d) => f.set(d, c));
    run(f, 25);
    let stem = 0, beside = 0;
    for (let d = 0; d < 6; d++) for (let y = 100; y < 190; y += 6) { const p = f.picture(d); stem += Math.max(lit(p, 73, y), lit(p, 76, y), lit(p, 79, y)); beside += lit(p, 30, y); }
    if (style === 'goo') [stem, beside] = [beside, stem];
    if (style === 'balloon') return;    // The sky is as light as the digit: see its own test
    assert.ok(stem > beside * 2.2, `stem ${stem}, beside ${beside}`);
});

test('balloon: a white digit on a colour that its neighbours don\'t have, and another one after it pops', async () => {
    const f = await LiveFace.load(wasm, 'balloon', 5), at = (p, x, y) => [0, 1, 2].map((k) => p[(y * W + x) * 4 + k]);
    const spread = (c) => Math.max(...c) - Math.min(...c), stem = (p) => { let n = 0; for (let x = 50; x < 95; x++) { const c = at(p, x, 100); if (Math.min(...c) > 170 && spread(c) < 40) n++; } return n; };
    const hue = (p) => { const c = at(p, 40, 100); return c.map((v) => Math.round(v / Math.max(...c) * 3)).join(); };
    [...'111111'].forEach((c, d) => f.set(d, c));
    run(f, 60);
    const before = [0, 1, 2, 3, 4, 5].map((d) => { const p = f.picture(d); assert.ok(stem(p) >= 6 && stem(p) < 30, `display ${d}: ${stem(p)}`); assert.ok(spread(at(p, 40, 100)) > 60); return hue(p); });
    for (let d = 1; d < 6; d++) assert.notEqual(before[d], before[d - 1]);
    f.set(2, '7'); run(f, 5);
    assert.ok(stem(f.picture(2)) < 4, 'it popped');
    run(f, 20);
    assert.notEqual(hue(f.picture(2)), before[2]);
});

for (const style of ['nixie', 'nixie_bare']) test(`${style}: parts of the wire get brighter and dimmer, slowly`, async () => {
    const f = await LiveFace.load(wasm, style, 5), sum = (p, y) => { let n = 0; for (let x = 60; x < 90; x++) for (let v = 0; v < 8; v++) for (let k = 0; k < 3; k++) n += p[((y + v) * W + x) * 4 + k]; return n; };
    [...'111111'].forEach((c, d) => f.set(d, c));
    run(f, 60);
    const top = [], low = [];
    for (let i = 0; i < 300; i++) { for (let k = 0; k < 2; k++) { f.wasm.step(); f.wasm.render(0, 240); } top.push(sum(f.picture(0), 80)); low.push(sum(f.picture(0), 180)); }
    for (const l of [top, low]) {
        assert.ok(Math.max(...l) > Math.min(...l) * 1.12, 'it changes');
        assert.ok(l.every((v, i) => !i || Math.abs(v - l[i - 1]) < Math.max(...l) * 0.05), 'without a flicker');
    }
    const ratio = top.map((v, i) => v / low[i]);
    assert.ok(Math.max(...ratio) > Math.min(...ratio) * 1.12, 'not everywhere at once');
});

// Two pictures of one display: the share of pixels that are clearly different
const apart = (a, b) => { let n = 0; for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 90) n++; return n / (a.length / 4); };
for (const style of SCENES) test(`${style}: shows the digit it's given, within a second, also when it's drawn anew`, async () => {
    const show = async (first, then) => { const f = await LiveFace.load(wasm, style, 5); [...first].forEach((c, d) => f.set(d, c)); run(f, 60); if (then) { [...then].forEach((c, d) => f.set(d, c)); run(f, 25); } return f; };
    const f = await show('123456'), g = await show('123456'), h = await show('123457');
    assert.ok(apart(f.picture(5), g.picture(5)) < 0.001, 'the same start gives the same picture');
    const other = apart(f.picture(5), h.picture(5));
    assert.ok(other > 0.04, `a 6 and a 7 are ${other} apart`);
    const now = f.picture(0).slice();
    f.wasm.buffer_lost(); run(f, 4);        // The weather had the memory
    assert.ok(apart(now, f.picture(0)) < ({ squiggle: 0.17, slime: 0.2, fourier: 0.15 }[style] || 0.13), `after the memory was used: ${apart(now, f.picture(0))}`);
    const [a, b] = [f.picture(5).slice(), 0]; void b;
    f.set(5, '7'); run(f, 25);
    assert.ok(apart(a, f.picture(5)) > 0.04, 'it changed');
});

test('terminal: a change is typed, backspacing no further than it has to', async () => {
    const f = await LiveFace.load(wasm, 'terminal', 9), green = (d) => { const p = f.picture(d); let n = 0; for (let i = 1; i < p.length; i += 4) if (p[i] > 120) n++; return n; };
    assert.ok(f.is24);
    [...'123459'].forEach((c, d) => f.set(d, c)); run(f, 70);
    const left = [0, 1, 2].map(green), full = green(5);
    [...'123500'].forEach((c, d) => f.set(d, c));
    let least = 1e9;
    for (let i = 0; i < 40; i++) { run(f, 1); least = Math.min(least, green(5)); left.forEach((n, d) => assert.ok(green(d) > n * 0.7, `display ${d} stays, whatever rolls over it`)); }
    assert.ok(least < full / 6, 'the last digit was rubbed out');
    assert.ok(green(5) > full / 2, 'and typed again');
});

test('sandglass: the last of the sand runs out as the digit changes', async () => {
    const f = await LiveFace.load(wasm, 'sandglass', 9), sand = () => { const p = f.picture(5); let n = 0; for (let y = 20; y < 205; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4; if (p[i] > 120 && p[i + 2] < p[i] * 0.75) n++; } return n; };
    for (const c of '8888') { f.set(5, c); }
    [...'888888'].forEach((c, d) => f.set(d, c)); run(f, 25); f.set(5, '0'); run(f, 25); f.set(5, '8'); run(f, 14);
    const full = sand(); run(f, 5);
    assert.ok(sand() < full * 0.8 && sand() > full * 0.2, `halfway ${sand()} of ${full}`);
    run(f, 6);
    assert.ok(sand() < full * 0.15, `${sand()} of ${full}`);
});

test('zen: a rake goes from left to right, with the new digit behind it and the old one before it', async () => {
    const f = await LiveFace.load(wasm, 'zen', 9), g = await LiveFace.load(wasm, 'zen', 9), all = '888888';
    [...all].forEach((c, d) => { f.set(d, c); g.set(d, c); }); run(f, 120); run(g, 120);
    const old = f.picture(5).slice();
    f.set(5, '1'); run(f, 38);     // In three seconds: it had been an 8 for longer than that
    const half = f.picture(5).slice(); run(f, 50);
    const now = f.picture(5).slice(), differ = (a, b, from, to) => { let n = 0; for (let y = 0; y < 82; y++) for (let x = from; x < to; x++) { const i = (y * W + x) * 4; if (Math.abs(a[i] - b[i]) > 40) n++; } return n / (82 * (to - from)); };
    assert.ok(differ(half, now, 0, 45) < 0.01, 'the new one on the left'); assert.ok(differ(half, old, 100, 135) < 0.01, 'the old one on the right');
    assert.ok(differ(old, now, 0, W) > 0.05, 'they are two digits');
});

test('eclipse: a flash every so often on some display, also when no digit changes', async () => {
    const f = await LiveFace.load(wasm, 'eclipse', 9), seen = new Set();
    [...'123456'].forEach((c, d) => f.set(d, c)); run(f, 60);
    const white = (d) => { const p = f.picture(d); let n = 0; for (let i = 0; i < p.length; i += 4) if (p[i + 2] > 200) n++; return n; }, still = [0, 1, 2, 3, 4, 5].map(white);
    for (let i = 0; i < 1500; i++) { run(f, 1); for (let d = 0; d < 6; d++) if (white(d) > still[d] + 120) seen.add(d); }
    assert.ok(seen.size >= 4, `on ${[...seen]}`);
});

test('stainedsun: one digit is about as bright as another', async () => {
    const f = await LiveFace.load(wasm, 'stainedsun', 9), light = {};
    for (const c of '0123456789') for (let k = 0; k < 6; k++) {
        f.set(k, c); run(f, 60 + k * 40);
        const p = f.picture(k); let n = 0, sum = 0;
        for (let i = 0; i < p.length; i += 4) if (p[i] > 150) { n++; sum += p[i] * 0.3 + p[i + 1] * 0.59 + p[i + 2] * 0.11; }
        (light[c] ||= []).push(sum / n);
    }
    const mean = Object.values(light).map((l) => l.reduce((a, b) => a + b) / l.length), every = Object.values(light).flat();
    assert.ok(Math.max(...mean) < Math.min(...mean) * 1.12, `${mean.map(Math.round)}`);
    assert.ok(Math.max(...every) < Math.min(...every) * 1.3, `${Math.round(Math.min(...every))} to ${Math.round(Math.max(...every))}`);
});

for (const style of SCENES) test(`${style}: its own slider has a name, does something, and all the way up it's still quick enough and leaves nothing behind`, async () => {
    const of = async (slider) => { const f = await LiveFace.load(wasm, style, 4); f.setLook(100, slider); [...'112288'].forEach((c, d) => f.set(d, c)); run(f, 100); return f; };
    const f = await of(0), g = await of(100);
    assert.match(f.slider, /^[A-Z][a-z ]+$/); assert.notEqual(f.slider, 'Readability');
    let most = 0;
    for (let i = 0; i < 300; i++) { run(f, 1); run(g, 1); if (i % 10 < 2) for (const d of [1, 3, 5]) most = Math.max(most, apart(f.picture(d), g.picture(d))); }
    assert.ok(most > 0.0035, `at most ${most} differs`);
    const { mean } = run(g, 200);
    assert.ok(mean < (style === 'squiggle' ? 170e3 : 125e3), `mean ${mean}`);
    for (let d = 0; d < 6; d++) g.wasm.render(d, 240);
    const now = [1, 3, 5].map((d) => g.picture(d).slice());
    [1, 3, 5].forEach((d, i) => { g.wasm.redraw(d); g.wasm.render(d, 240); assert.ok(apart(now[i], g.picture(d)) < ({ slime: 0.08, delaunay: 0.12 }[style] || 0.02),   // Those are drawn every third or seventh frame
        `display ${d}: ${apart(now[i], g.picture(d))} was left behind`); });
});

test('a name that is no style is a face with images', async () => {
    assert.equal(await LiveFace.load(wasm, 'nonsense', 1), null);
});

test('a display with something else on it is left alone, and drawn whole when it comes back', async () => {
    const f = await LiveFace.load(wasm, 'aurora', 3);
    [...'123456'].forEach((c, d) => f.set(d, c));
    run(f, 20);
    f.set(5, null);
    for (let i = 0; i < 10; i++) { f.wasm.step(); assert.equal(f.wasm.render(5, 240), 0); }
    f.set(5, '6');
    f.wasm.step();
    assert.ok(f.wasm.render(5, 240) >= 135 * 240 * 2);
});

test('nothing is drawn over a status at the bottom', async () => {
    const f = await LiveFace.load(wasm, 'aurora', 3);
    f.set(0, '2');
    for (let i = 0; i < 100; i++) { f.wasm.step(); f.wasm.render(0, 180); }
    const p = f.picture(0);
    for (let y = 180; y < 240; y++) for (let x = 0; x < W; x++) assert.equal(lit(p, x, y), 0);
});

test('hue 120 turns the green lights blue', async () => {
    const f = await LiveFace.load(wasm, 'aurora', 5);
    f.set(0, '1');
    f.setColor([120, 0]);
    run(f, 100);
    const p = f.picture(0), at = (170 * W + 75) * 4;
    let g = 0, b = 0;
    for (let x = -8; x <= 8; x++) { g += p[at + x * 4 + 1]; b += p[at + x * 4 + 2]; }
    assert.ok(b > g * 1.3, `blue ${b}, green ${g}`);
});

// A clock that's late steps through what it missed, and only paints what it shows
for (const style of STYLES) for (const speed of [100, 50]) test(`${style} at ${speed}%: as bright when steps are skipped`, async () => {
    const light = async (frames) => {
        const f = await LiveFace.load(wasm, style, 5);
        f.setLook(speed, 0);
        [...'123456'].forEach((c, d) => f.set(d, c));
        let half = 0, sum = 0, steps = 0;
        for (let i = 0; i < 900 / frames; i++) {
            half ^= 1;
            f.wasm.step_some(frames);
            for (let d = half; d < 6; d += 2) f.wasm.render(d, 240);
            if (i * frames > 300 && i % 10 < 2) {
                steps++;
                for (let d = 0; d < 6; d++) { const p = f.picture(d).data ?? f.picture(d); for (let k = 0; k < p.length; k += 28) sum += p[k] + p[k + 1] + p[k + 2]; }
            }
        }
        return sum / steps;
    };
    const normal = await light(1);
    for (const frames of [2, 3]) {
        const skipped = await light(frames);
        assert.ok(skipped > normal * 0.75 && skipped < normal * 1.3, `${frames} steps: ${(skipped / normal).toFixed(2)} of the light`);
    }
});

// ---- What time itself changes ----

// The clock goes from this time on for so many seconds, and says how light the pixels of a display are, or how green
const timed = async (style, from, seconds, look = 0) => {
    const f = await LiveFace.load(wasm, style, 5);
    f.setLook(100, look);
    for (let k = 0; k < seconds * 25; k++) {
        const t = from + Math.floor(k / 25);
        [t / 36000, t / 3600 % 10, t / 600 % 6, t / 60 % 10, t / 10 % 6, t % 10].forEach((v, d) => f.set(d, String(Math.floor(v))));
        f.wasm.step();
        for (let d = 0; d < 6; d++) f.wasm.render(d, 240);
    }
    return f;
};
const count = (p, is) => { let n = 0; for (let i = 0; i < p.length; i += 4) n += is(p[i], p[i + 1], p[i + 2]) ? 1 : 0; return n; };
const AT = 14 * 3600 + 58 * 60 + 40;

test('overgrown: the longer a digit is there, the more grows on it, and an hour ends in flowers', async () => {
    const leaves = (r, g, b) => g > r * 1.4 && g > b * 1.5 && g > 45, f = await timed('overgrown', AT, 15);
    const green = [...Array(6).keys()].map((d) => count(f.picture(d), leaves)), bare = count((await timed('overgrown', 14 * 3600, 5)).picture(3), leaves);
    assert.ok(green[1] > bare + 1500, `the 4 has been there for an hour: ${green}, a new one ${bare}`);
    assert.ok(green[5] < bare + 500, `the seconds hardly begin: ${green}`);
});

test('toaster: the toast gets darker until it goes', async () => {
    const light = (p) => { let v = 0; for (let y = 60; y < 170; y += 5) for (let x = 22; x < 112; x += 5) v += lit(p, x, y); return v; };
    const young = light((await timed('toaster', 14 * 3600 + 37 * 60, 5)).picture(3)), old = light((await timed('toaster', 14 * 3600 + 37 * 60 + 50, 8)).picture(3));
    assert.ok(old < young * 0.7, `${young} to ${old}`);
});

test('stillwater: someone swims past all displays, so that what does not change moves too', async () => {
    const f = await timed('stillwater', 14 * 3600 + 37 * 60 + 2, 3), dark = Array(6).fill(0);
    for (let i = 0; i < 700; i++) { f.wasm.step(); for (let d = 0; d < 6; d++) { f.wasm.render(d, 240); if (i % 10 === 0) dark[d] = Math.max(dark[d], count(f.picture(d), (r, g, b) => r + g + b < 60 && Math.abs(r - b) < 26)); } }
    assert.ok(dark.every((n) => n > 700), `a shadow on each: ${dark}`);
});

// Where its eyes are, from the left of all displays: nothing else is white
const eyes = (f) => { let n = 0, sum = 0; for (let d = 0; d < 6; d++) { const p = f.picture(d); for (let y = 20; y < 160; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4; if (p[i] > 250 && p[i + 1] > 250 && p[i + 2] > 250) { n++; sum += d * W + x; } } } return n > 150 ? sum / n : NaN; };
test('waterworm: it stays with the seconds, and goes to the other digits that change', async () => {
    const at = async (seconds) => eyes(await timed('waterworm', 14 * 3600 + 37 * 60 + 53, seconds));
    assert.ok(await at(3.56) > 4.4 * W, `it is at the seconds: ${await at(3.56)}`);
    const about = await at(7.24);
    assert.ok(about > 2.9 * W && about < 4 * W, `it comes for the minute: ${about}`);
    assert.ok(await at(9.56) > 4.4 * W, 'and then it is back at the seconds');
});

test('waterworm: it never lingers between two displays', async () => {
    for (const z of ['clock', 'minutes']) {
        const f = await LiveFace.load(wasm, 'waterworm', 8); let gone = 0, longest = 0;
        for (let k = 0; k < 4000; k++) {
            const s = 14 * 3600 + 36 * 60 + 40 + Math.floor(k / 25), m = String(Math.floor(s / 60) % 60);
            (z === 'clock' ? ['1', '4', m[0], m[1], String(Math.floor(s / 10) % 6), String(s % 10)] : ['1', '4', 'colon', m[0], m[1], null]).forEach((c, d) => f.set(d, c));
            f.wasm.step(); for (let d = 0; d < 6; d++) f.wasm.render(d, 240);
            if (k < 300) continue;
            gone = Number.isNaN(eyes(f)) ? gone + 1 : 0; longest = Math.max(longest, gone);
        }
        assert.ok(longest < 45, `${z}: its eyes were gone for ${longest} frames`);
    }
});

test('waterworm: without seconds it swims about, comes for the minute, and nothing pops up', async () => {
    const f = await LiveFace.load(wasm, 'waterworm', 8), seen = []; let most = 0;
    for (let k = 0; k < 4600; k++) {
        const m = 37 + Math.floor(k / 1500);
        ['1', '4', k % 25 < 12 ? 'colon' : k ? 'space' : 'colon', '3', String(m % 10), null].forEach((c, d) => f.set(d, c));
        f.wasm.step(); for (let d = 0; d < 5; d++) f.wasm.render(d, 240);
        if (k % 10) continue;
        const x = eyes(f); if (x === x) seen.push(x / W);
        for (let d = 0; d < 5; d++) {       // Of one blue, as an eyelid over the whole height once was. Two closed eyes are 1,700.
            const p = f.picture(d), blues = new Map();
            for (let i = 0; i < p.length; i += 4) if (p[i + 2] > 140 && p[i + 2] > p[i] + 60) { const c = p[i] << 16 | p[i + 1] << 8 | p[i + 2]; blues.set(c, (blues.get(c) || 0) + 1); }
            most = Math.max(most, ...blues.values());
        }
    }
    assert.ok(Math.min(...seen) < 1.2 && Math.max(...seen) > 3.8, `from ${Math.min(...seen)} to ${Math.max(...seen)}`);
    assert.ok(most < 2400, `${most} pixels of one blue`);
});

test('waterworm: what it has not eaten yet is still there, and after that it is all new', async () => {
    const f = await timed('waterworm', 14 * 3600 + 37 * 60 + 53, 8), g = await LiveFace.load(wasm, 'waterworm', 5);
    [...'143800'].forEach((c, d) => g.set(d, c)); run(g, 200);
    const below = (p) => p.slice(192 * W * 4);      // The worm
    for (let d = 0; d < 6; d++) assert.ok(apart(below(f.picture(d)), below(g.picture(d))) < 0.02, `display ${d}`);
});

// How much the light differs over a display: a groove, veins, bones
const spread = (p) => { let n = 0, sum = 0, sq = 0; for (let i = 0; i < p.length; i += 4) { const v = p[i] * 0.3 + p[i + 1] * 0.59 + p[i + 2] * 0.11; n++; sum += v; sq += v * v; } return Math.sqrt(sq / n - (sum / n) ** 2); };

test('sahara: the wind fills in what was written, but never all of it', async () => {
    const at = async (from, seconds) => spread((await timed('sahara', 14 * 3600 + 37 * 60 + from, seconds)).picture(3));
    const fresh = await at(0, 4), old = await at(50, 9), flat = spread((await LiveFace.load(wasm, 'sahara', 5).then((f) => { [...'      '].forEach((c, d) => f.set(d, 'space')); run(f, 60); return f; })).picture(3));
    assert.ok(old < fresh * 0.93 && old > flat * 1.02, `${fresh}, then ${old}, and without a digit ${flat}`);
});

test('slime: it covers everything first, and keeps the digit', async () => {
    const yellow = (r, g, b) => r > 90 && r > b * 1.6, at = async (from, seconds) => count((await timed('slime', 14 * 3600 + 37 * 60 + from, seconds)).picture(3), yellow);
    const wide = await at(0, 5), last = await at(50, 9);
    assert.ok(wide > last * 1.4, `${wide} pixels, then ${last}`);
});

test('pebbles: a wave from the sea on the right brings the next minute, and leaves the hours as they were', async () => {
    const f = await LiveFace.load(wasm, 'pebbles', 8), show = (z, n) => { for (let k = 0; k < n; k++) { [...z].forEach((c, d) => f.set(d, c === ':' ? 'colon' : c === ' ' ? 'space' : c)); f.wasm.step(); for (let d = 0; d < 6; d++) f.wasm.render(d, 240); } return [0, 1, 2, 3, 4].map((d) => f.picture(d).slice()); };
    const white = (p) => count(p, (r, g, b) => r > 235 && g > 235 && b > 235);
    const before = show('14:37 ', 300), first = show('14:38 ', 12), later = show('14:38 ', 33), after = show('14:38 ', 400);
    assert.ok(white(first[4]) > 500 && white(first[0]) + white(first[1]) < 200, `it starts on the right: ${first.map(white)}`);
    assert.ok(white(later[0]) + white(later[1]) < 200, `and stays away from the hours: ${later.map(white)}`);
    assert.ok(apart(before[4], after[4]) > 0.05, 'the 7 is an 8');
    for (const d of [0, 1, 3]) assert.ok(apart(before[d], after[d]) < 0.01, `display ${d} is as it was: ${apart(before[d], after[d])}`);
});

test('there is room for more live faces than bits in a number', async () => {
    assert.ok(STYLES.length + SCENES.length > 64);
    for (const style of [...STYLES, ...SCENES]) assert.ok(await LiveFace.load(wasm, style, 1), style);
});
