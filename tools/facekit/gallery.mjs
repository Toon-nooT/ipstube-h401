#!/usr/bin/env node
// Makes the gallery pictures of clock-faces/README.md again: one digit of each face that's listed below a picture.
// Categories without faces go, and so do pictures that nothing uses. Run it after faces were added or taken out.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url), { readTarGz } = require('../repack-bpp/lib/tar'), { decode } = require('../repack-bpp/lib/bmp'), { encodePng } = require('../repack-bpp/lib/png');

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..', 'clock-faces'), file = path.join(root, 'README.md');
const CW = 68, CH = 120, GAP = 4, COLS = 12;
let text = fs.readFileSync(file, 'utf8'); const eol = text.includes('\r\n') ? '\r\n' : '\n';
const namesIn = (line) => line.split(' · ').flatMap((part) => { const t = part.match(/^`([a-z0-9_]+_)` (.+)$/); return t ? t[2].split(', ').map((q) => t[1] + q.trim()) : [...part.matchAll(/`([^`]+)`/g)].map((m) => m[1]); });
let lines = text.split(eol);
for (let i = 0; i < lines.length; i++) if (/^\*\*.+\*\* \(0\)$/.test(lines[i])) { let j = i + 1; while (j < lines.length && !/^(\*\*.+\*\*|#)/.test(lines[j])) j++; lines.splice(i, j - i); i--; }
const pictureOf = (name) => { const f = path.join(root, '8bit', name + '.tar.gz'); return fs.existsSync(f) ? readTarGz(fs.readFileSync(f)) : null; };
let made = 0;
for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^!\[([^\]]*)\]\((gallery-[\w-]+\.png)\)/);
    if (!m) continue;
    const names = [];
    for (let j = i + 1; j < lines.length && !/^(#|!\[|\*\*)/.test(lines[j]); j++) if (/^(`|\| \[)/.test(lines[j])) names.push(...namesIn(lines[j].startsWith('|') ? lines[j].split('|')[2] : lines[j]).filter((n) => fs.existsSync(path.join(root, '8bit', n + '.tar.gz'))));
    if (!names.length) { lines.splice(i, lines[i + 1] === '' ? 2 : 1); i--; continue; }
    const rows = Math.ceil(names.length / COLS), cols = Math.min(COLS, names.length), W = cols * (CW + GAP) + GAP, H = rows * (CH + GAP) + GAP, out = new Uint8Array(W * H * 3).fill(30);
    names.forEach((n, k) => {
        const im = decode(pictureOf(n).find((x) => x.name === `${(k + 1) % 10}.bmp`).data), ox = (135 - im.width) >> 1, oy = (240 - im.height) >> 1, x0 = GAP + (k % COLS) * (CW + GAP), y0 = GAP + Math.floor(k / COLS) * (CH + GAP);
        for (let y = 0; y < CH; y++) for (let x = 0; x < CW; x++) {
            const s = [0, 0, 0];
            for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const u = Math.min(134, x * 2 + a) - ox, v = y * 2 + b - oy; if (u >= 0 && v >= 0 && u < im.width && v < im.height) for (let c = 0; c < 3; c++) s[c] += im.rgb[(v * im.width + u) * 3 + c]; }
            for (let c = 0; c < 3; c++) out[((y0 + y) * W + x0 + x) * 3 + c] = s[c] >> 2;
        }
    });
    fs.writeFileSync(path.join(root, m[2]), encodePng(W, H, out)); made++;
}
fs.writeFileSync(file, lines.join(eol));
const used = new Set([...lines.join('\n').matchAll(/gallery-[\w-]+\.png/g)].map((m) => m[0])), old = fs.readdirSync(root).filter((f) => /^gallery-.*\.png$/.test(f) && !used.has(f));
for (const f of old) fs.unlinkSync(path.join(root, f));
console.log(`${made} galleries, ${old.length} old ones gone`);
