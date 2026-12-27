// The Files page's recolouring math (web/src/facecolor.js) against the clock's (src/FaceColor.h).
// The checksums were printed by src/FaceColor.h compiled on a PC, over every RGB565 colour and a
// sample of palette entries; the preview shows what the clock draws only while these match.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const FC = createRequire(import.meta.url)(path.join(here, '..', '..', 'firmware', 'web', 'src', 'facecolor.js'));

const FROM_C = [
    [0, 0, 2130739200, 715104512],
    [0, 50, 2848741376, 2785932288],
    [0, 100, 3752132608, 128974848],
    [90, 0, 2284263249, 1027099040],
    [180, 0, 794051095, 2845561232],
    [270, 30, 1508548713, 1631760056],
    [359, 100, 3752132608, 128974848],
    [45, 7, 1237906536, 1302877440],
    [120, 65, 238445130, 2178255864],
    [200, 0, 3353295269, 1664336416],
];

const parts = (p) => [p >> 11, (p >> 5) & 0x3f, p & 0x1f];

test('every RGB565 colour and palette entry comes out as on the clock', () => {
    for (const [hue, strength, pixels, palette] of FROM_C) {
        const shift = FC.shiftOf(hue);
        let sum = 0;
        for (let p = 0; p < 65536; p++) {
            const out = FC.changes(hue, strength) ? FC.apply(...parts(p), shift, strength) : p;
            sum = (Math.imul(sum, 31) + out) >>> 0;
        }
        let pal = 0;
        for (let c = 0; c < 0x1000000; c += 4099) {
            const o = FC.apply((c >> 19) & 0x1f, (c >> 10) & 0x3f, (c >> 3) & 0x1f, shift, strength);
            pal = (Math.imul(pal, 31) + ((((o >> 11) << 19) | (((o >> 5) & 0x3f) << 10) | ((o & 0x1f) << 3)) >>> 0)) >>> 0;
        }
        assert.deepEqual([sum, pal], [pixels, palette], `hue ${hue}, strength ${strength}`);
    }
});

test('black stays black, and hue 0 with strength 0 changes nothing', () => {
    assert.equal(FC.apply(0, 0, 0, FC.shiftOf(200), 100), 0);
    assert.equal(FC.changes(0, 0), false);
    assert.equal(FC.changes(360, 0), false);
    const rgba = new Uint8ClampedArray([10, 20, 30, 255, 200, 100, 50, 128]);
    FC.recolor(rgba, 0, 0);
    assert.deepEqual([...rgba], [10, 20, 30, 255, 200, 100, 50, 128]);
});

test('hue turns colours around the wheel', () => {
    assert.deepEqual(parts(FC.apply(31, 0, 0, FC.shiftOf(120), 0)), [0, 63, 0]);   // red -> green
    assert.deepEqual(parts(FC.apply(0, 63, 0, FC.shiftOf(120), 0)), [0, 0, 31]);   // green -> blue
    assert.deepEqual(parts(FC.apply(10, 0, 0, FC.shiftOf(180), 0)), [0, 20, 10]);  // dark red -> dark cyan
});

test('strength colours a grey face and keeps its light and dark', () => {
    assert.deepEqual(parts(FC.apply(31, 63, 31, FC.shiftOf(120), 100)), [0, 63, 0]);   // white -> green
    assert.deepEqual(parts(FC.apply(16, 32, 16, FC.shiftOf(120), 100)), [0, 33, 0]);   // grey -> darker green
    const half = parts(FC.apply(16, 32, 16, FC.shiftOf(120), 50));
    assert.ok(half[1] > half[0] * 2 && half[0] > 0, 'half way: a greyish green');
});

test('recolor keeps alpha and works on RGB565 values', () => {
    const rgba = new Uint8ClampedArray([255, 0, 0, 77]);
    FC.recolor(rgba, 240, 0);
    assert.deepEqual([...rgba], [0, 0, 255, 77]);
});
