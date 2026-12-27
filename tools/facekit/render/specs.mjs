#!/usr/bin/env node
// Turns a list of faces (specs-*.txt) into what series.py reads, and checks every word in it:
//   node specs.mjs specs-1.txt out.json [assets_dir fonts_dir]
// A line is: name | way to build it | font | material | options. A # line is the category for what follows.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), home = process.env.FACEKIT || '';
const [from, to, assets = path.join(home, 'assets'), fonts = path.join(home, 'fonts')] = process.argv.slice(2);
const read = (f) => fs.readFileSync(path.join(here, f), 'utf8');
const mats = new Set([...read('mats.py').matchAll(/'(\w+)': \('[0-9a-f ]+'/g)].map((m) => m[1]));
const builds = new Set([...read('build.py').matchAll(/^def b_(\w+)/gm)].map((m) => m[1]));
const shapes = new Set([...read('things.py').split('\nX = {')[1].matchAll(/'(\w+)': (?:x_|lambda)/g)].map((m) => m[1]));
const lights = new Set([...read('series.py').matchAll(/^    '(\w+)': lambda/gm)].map((m) => m[1]));
const files = (d) => fs.existsSync(d) ? fs.readdirSync(d) : [];
const fontOf = new Map(files(fonts).map((f) => [f.replace(/\.ttf$/, '').toLowerCase(), f.replace(/\.ttf$/, '')]));
const motifs = new Set(files(path.join(assets, 'fluent', 'assets')).map((f) => f.toLowerCase()).filter((f) => fs.readdirSync(path.join(assets, 'fluent', 'assets', f), { recursive: true }).some((x) => x.endsWith('.svg'))));
const scans = new Set(files(path.join(assets, 'polyhaven')));
const kits = new Set(files(assets).filter((f) => f.startsWith('kaykit')).flatMap((f) => fs.readdirSync(path.join(assets, f), { recursive: true })).filter((f) => /\.gl(tf|b)$/.test(f)).map((f) => path.basename(f).replace(/\.gl.*/, '')));
const wrong = [], out = [], seen = new Set();
let category = '';
for (const [i, line] of fs.readFileSync(from, 'utf8').split(/\r?\n/).entries()) {
    if (!line.trim()) continue;
    if (line.startsWith('#')) { category = line.slice(1).trim(); continue; }
    const [face, build, font, mat, options = ''] = line.split(/ \| /).map((s) => s.trim()), s = { face, category, build }, no = (what) => wrong.push(`${path.basename(from)}:${i + 1} ${face}: ${what}`);
    if (!/^[a-z0-9_]{1,20}$/.test(face)) no('the name is too long or has other characters');
    if (seen.has(face)) no('is there twice'); seen.add(face);
    if (!builds.has(build)) no(`no way to build called ${build}`);
    if (font !== '-') { if (!fontOf.has(font.toLowerCase())) no(`no font ${font}`); s.font = fontOf.get(font.toLowerCase()); }
    const check = (m) => { for (const q of m.split('|')) if (!mats.has(q)) no(`no material ${q}`); };
    if (mat !== '-') { check(mat); s.mat = mat; }
    for (const o of options.split(/\s+/).filter(Boolean)) {
        const [k, v] = [o.slice(0, o.indexOf('=')), o.slice(o.indexOf('=') + 1)];
        if (k === 'fill' || k === 'props') {
            s[k] = v.split(',');
            for (const w of s[k]) {
                const [kind, name, m] = w.split(':');
                if (m) check(m);
                if (kind === 'x' ? !shapes.has(name) : kind === 'e' ? !motifs.has(name.replaceAll('_', ' ')) : kind === 'p' ? !scans.has(name) : !kits.has(name)) no(`nothing called ${w}`);
            }
        } else if (['bg', 'wall', 'top', 'joints', 'suckers'].includes(k)) { check(v); s[k] = v; }
        else if (k === 'light') { if (!lights.has(v)) no(`no light ${v}`); s[k] = v; }
        else if (Number.isFinite(+v)) s[k] = +v;
        else no(`what is ${o}?`);
    }
    out.push(s);
}
fs.writeFileSync(to, JSON.stringify(out));
console.log(`${out.length} faces, ${wrong.length} mistakes`);
for (const w of wrong) console.log(w);
process.exitCode = wrong.length ? 1 : 0;
