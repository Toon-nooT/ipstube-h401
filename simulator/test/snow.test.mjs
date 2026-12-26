// The snow's rules (SnowAnimation.cpp): flakes stay on their display, settle into drifts, drifts stop growing
import test from 'node:test';
import assert from 'node:assert/strict';
import { Snow } from '../public/snow.js';

test('snow settles into drifts no higher than 36 px, and flakes stay on their display', () => {
    const s = new Snow(135, 240);
    const bottom = new Array(6).fill(240);
    for (let n = 0; n < 20000; n++) s.step(bottom);
    for (let d = 0; d < 6; d++) {
        assert.ok(Math.max(...s.drift[d]) <= 36);
        assert.ok(s.drift[d].reduce((a, h) => a + h, 0) > 135 * 10, 'drifts grow');
        for (const f of s.flakes[d]) {
            const x = s.flakeX(f);
            assert.ok(x - f.r >= 0 && x + f.r < 135);
        }
    }
});

test('a status keeps the snow above it', () => {
    const s = new Snow(135, 240);
    const bottom = [240, 240, 200, 240, 240, 240];
    for (let n = 0; n < 3000; n++) s.step(bottom);
    for (const f of s.flakes[2]) assert.ok(Math.trunc(f.y) + f.r < 200);
});
