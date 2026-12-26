#!/usr/bin/env node
// Packs pictures into clock faces: node pack.mjs pictures_dir out_dir face ...
// Reads pictures_dir/<face>/<name>.png, scales them to a display, and writes the 8-bit set and its previews.
import fs from 'node:fs';
import path from 'node:path';
import { openBrowser, toImage, PAGE_HELPERS } from '../lib/browser.mjs';
import { encode, packSet, previewPng, NAMES, W, H } from '../lib/pack.mjs';

const [from, out, ...faces] = process.argv.slice(2);
const PLAIN = new Set(['one_bit']);     // To the pixel already
fs.mkdirSync(out, { recursive: true });
const page = await openBrowser([path.resolve(from)]);
try {
    for (const face of faces) {
        const files = [];
        let worst = Infinity;
        for (const name of NAMES) {
            const url = 'data:image/png;base64,' + fs.readFileSync(path.join(from, face, name + '.png')).toString('base64');
            const img = toImage(await page.eval(`(async () => {
                const i = new Image(); i.src = ${JSON.stringify(url)}; await i.decode();
                const c = document.createElement('canvas'); c.width = ${W}; c.height = ${H};
                const g = c.getContext('2d'); g.imageSmoothingEnabled = ${!PLAIN.has(face)}; g.imageSmoothingQuality = 'high'; g.drawImage(i, 0, 0, ${W}, ${H});
                ${PAGE_HELPERS}
                return rgbOf(c);
            })()`));
            const { data, psnr } = encode(img);
            worst = Math.min(worst, psnr);
            files.push({ name: name + '.bmp', data });
        }
        const { gz, flash } = packSet(files);
        fs.writeFileSync(path.join(out, face + '.tar.gz'), gz);
        fs.writeFileSync(path.join(out, face + '.png'), previewPng(files));
        fs.writeFileSync(path.join(out, face + '_all.png'), previewPng(files, NAMES));
        console.log(`${face.padEnd(18)} ${(gz.length / 1024).toFixed(0).padStart(4)} KB .tar.gz, ${flash / 1024} KB on the clock, worst ${worst.toFixed(1)} dB`);
    }
} finally {
    await page.close();
}
