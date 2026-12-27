#!/usr/bin/env node
// Adds packed faces to clock-faces/: node add.mjs packed_dir categories.json
// categories.json is { face: category }, or the specs that series.py reads. It copies the 8-bit sets, makes the
// 4-bit ones (dithered: these are photo-like), lists them in the README, and updates the checksums and faces.json.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { readCategories } from './catalog.mjs';
import { withTotals } from '../../simulator/lib/face-review.mjs';

const here = path.dirname(fileURLToPath(import.meta.url)), root = path.join(here, '..', '..', 'clock-faces'), front = path.join(here, '..', '..', 'README.md');
const [dir, list] = process.argv.slice(2), json = JSON.parse(fs.readFileSync(list, 'utf8')), categoryOf = Array.isArray(json) ? Object.fromEntries(json.map((s) => [s.face, s.category])) : json;
const readme = path.join(root, 'README.md'), text = fs.readFileSync(readme, 'utf8'), eol = text.includes('\r\n') ? '\r\n' : '\n', before = readCategories(text), have = before.of;
const faces = fs.readdirSync(dir).filter((f) => f.endsWith('.tar.gz')).map((f) => f.slice(0, -7)).filter((f) => categoryOf[f]), fresh = faces.filter((f) => !have.has(f));
if (!faces.length) throw new Error('nothing to add');

execFileSync(process.execPath, [path.join(here, '..', 'repack-bpp', 'repack.js'), ...faces.map((f) => path.join(dir, f + '.tar.gz')), '--dither', 'fs', '--strength', '0.8', '--out', path.join(root, '4bit')], { stdio: ['ignore', 'pipe', 'inherit'] });
for (const f of faces) {
    fs.copyFileSync(path.join(dir, f + '.tar.gz'), path.join(root, '8bit', f + '.tar.gz'));
    fs.mkdirSync(path.join(root, 'previews'), { recursive: true });
    for (const p of [f + '.png', f + '_all.png']) if (fs.existsSync(path.join(dir, p))) fs.copyFileSync(path.join(dir, p), path.join(root, 'previews', p));
}

// Their own part of the README, by category
const TITLE = '### Rendered and grown', lines = text.split(eol), start = lines.findIndex((l) => l.startsWith(TITLE)), others = lines.findIndex((l) => /^## (By others|Rebuilding)/.test(l)), mine = new Map();
if (start >= 0) { let c; for (const l of lines.slice(start, others)) { const m = l.match(/^\*\*(.+?)\*\*/); if (m) c = m[1]; else if (c && l.startsWith('`')) mine.set(c, [...l.matchAll(/`([^`]+)`/g)].map((x) => x[1])); } }
for (const f of fresh) mine.set(categoryOf[f], [...(mine.get(categoryOf[f]) || []), f]);
const total = [...mine.values()].reduce((n, v) => n + v.length, 0);
const part = [`${TITLE} (${total})`, '', 'Rendered in 3D with [Blender](https://www.blender.org), or grown by a simulation. The digit is made by what the face is about: built of it, cut out of it or lit by it. [How they are made](../tools/facekit/render/README.md), and whose fonts and models are in them.', '',
    ...[...mine].flatMap(([c, v]) => [`**${c}** (${v.length})`, '', `![${c}, rendered](gallery-3d-${c.toLowerCase().replace(/[^a-z0-9]+/g, '-')}.png)`, '', v.sort().map((n) => '`' + n + '`').join(' '), ''])];
lines.splice(start >= 0 ? start : others, start >= 0 ? others - start : 0, ...part);
const count = (of) => { const names = [...of.of.entries()]; return { images: names.filter(([, c]) => c !== 'Live').length, own: names.filter(([, c]) => c !== 'Live' && c !== 'By others').length, others: names.filter(([, c]) => c === 'By others').length, live: names.filter(([, c]) => c === 'Live').length }; };
let now = lines.join(eol);
const a = count(before), b = count(readCategories(now));
now = withTotals(now, a, b).replace(/^(## Drawn for this repository) \(\d+\)/m, `$1 (${b.own})`);
fs.writeFileSync(readme, now);
fs.writeFileSync(front, withTotals(fs.readFileSync(front, 'utf8'), a, b));

const sums = path.join(root, 'SHA256SUMS.txt'), old = fs.readFileSync(sums, 'utf8').split(/\r?\n/).filter(Boolean), byFile = new Map(old.map((l) => [l.split(' *')[1], l]));
for (const d of ['8bit', '4bit']) for (const f of fs.readdirSync(path.join(root, d))) { const n = `${d}/${f}`; if (!byFile.has(n) || faces.some((x) => n === `8bit/${x}.tar.gz`) || d === '4bit') byFile.set(n, `${crypto.createHash('sha256').update(fs.readFileSync(path.join(root, d, f))).digest('hex')} *${n}`); }
fs.writeFileSync(sums, [...byFile.values()].sort((x, y) => { const k = (l) => l.split(' *')[1]; return k(x) < k(y) ? -1 : 1; }).join('\n') + '\n');
console.log(`${fresh.length} new, ${faces.length - fresh.length} replaced; ${b.images} faces now`);
if (faces.length > fresh.length) console.log('REPLACED, is that right? ' + faces.filter((f) => !fresh.includes(f)).join(' '));
console.log(execFileSync(process.execPath, [path.join(here, 'catalog.mjs')]).toString().trim());
