#!/usr/bin/env node
// Builds the clock faces drawn in designs/designs.js: each one a .tar.gz of 8 bpp BMPs (0-9, colon, space,
// am, pm), checked with the firmware's decoder, plus a preview strip.
//
//   node design.mjs [--out dir] [face ...]        (default: all faces, into ./out)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { openBrowser, toImage, PAGE_HELPERS } from './lib/browser.mjs';
import { encode, packSet, previewPng, NAMES } from './lib/pack.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
let out = path.join(here, 'out');
const wanted = [];
for (let i = 0; i < args.length; i++) {
    if (args[i] === '--out') out = args[++i];
    else wanted.push(args[i]);
}
fs.mkdirSync(out, { recursive: true });

const page = await openBrowser([path.join(here, 'designs')]);
let failed = 0;
try {
    await page.goto(page.url(0, 'page.html'));
    await page.eval(PAGE_HELPERS);
    const faces = wanted.length ? wanted : await page.eval('FACE_NAMES');
    for (const face of faces) {
        const files = [];
        let worst = Infinity;
        // The grain of paint and paper hides a small palette, and compresses a third better with one
        const colors = await page.eval(`(window.MADE_OF || {})[${JSON.stringify(face)}] ? 48 : 256`);
        for (const name of NAMES) {
            const img = toImage(await page.eval(`rgbOf(drawFace(${JSON.stringify(face)}, ${JSON.stringify(name)}))`));
            const { data, psnr } = encode(img, { colors });
            worst = Math.min(worst, psnr);
            files.push({ name: name + '.bmp', data });
        }
        const { gz, unpacked, flash } = packSet(files);
        fs.writeFileSync(path.join(out, face + '.tar.gz'), gz);
        fs.writeFileSync(path.join(out, face + '.png'), previewPng(files));
        fs.writeFileSync(path.join(out, face + '_all.png'), previewPng(files, NAMES));
        console.log(`${face.padEnd(14)} ${(gz.length / 1024).toFixed(0).padStart(4)} KB .tar.gz, ${(flash / 1024).toFixed(0)} KB on the clock, ` +
            `palette PSNR worst ${worst === Infinity ? 'lossless' : worst.toFixed(1) + ' dB'}`);
    }
    if (page.errors.length) {
        console.error(page.errors.join('\n'));
        failed++;
    }
} catch (e) {
    console.error(e.message);
    failed++;
} finally {
    await page.close();
}
process.exit(failed ? 1 : 0);
