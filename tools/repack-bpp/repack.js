#!/usr/bin/env node
'use strict';
/*
 * Repacks a clock image set (.tar.gz) at a lower bit depth: "4 bpp palette BMP".
 * No firmware change is needed: the clock already draws 1, 2, 4 and 8 bpp palette BMPs.
 *
 *   node repack.js <set.tar.gz>... [--bits 4] [--dither none|bayer|fs|bayer,fs,none] [--out out] [--sheet]
 *
 * --method smooth (default) keeps gradients finest; --method detail keeps small coloured details (CIELAB plus
 * detail rescue, see lib/quantize.js). Give several, comma-separated, to compare them.
 *
 * For every input it writes <name>_<bits>bpp.tar.gz (with _<method>/_<dither> when comparing several), checks each BMP it
 * wrote by reading it back the way the firmware does (lib/bmp.js firmwareDecode), and prints what it saves.
 * --sheet also writes <name>_compare.png: the original and each variant as the clock would show them;
 * --pick 3,colon --zoom 3 limits it to some images, magnified, to see the dithering.
 *
 * 24-bit sources are compared with how they should look (the loader fixed, see
 * docs/features/24-bit-colours.md), not with the garbled colours v2.1.16 draws.
 */
const fs = require('fs');
const path = require('path');
const { readTarGz, writeTarGz } = require('./lib/tar');
const { decode, encodePalette, firmwareDecode } = require('./lib/bmp');
firmwareDecode.FIXED_24 = true;   // the reference is the intended look
const { quantize, psnr565, offShare565, METHODS } = require('./lib/quantize');
const { encodePng } = require('./lib/png');

// --- arguments ------------------------------------------------------------------------------------
const argv = process.argv.slice(2);
const inputs = [];
const opts = { bits: 4, dither: ['none'], out: 'out', sheet: false, strength: 1, black: 6, colors: 0, pick: null, zoom: 1, method: ['smooth'] };
for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--bits') opts.bits = +argv[++i];
    else if (a === '--dither') opts.dither = argv[++i].split(',');
    else if (a === '--out') opts.out = argv[++i];
    else if (a === '--strength') opts.strength = +argv[++i];
    else if (a === '--black') opts.black = +argv[++i];
    else if (a === '--colors') opts.colors = +argv[++i];
    else if (a === '--sheet') opts.sheet = true;
    else if (a === '--method') opts.method = argv[++i].split(',');
    else if (a === '--pick') opts.pick = argv[++i].split(',');
    else if (a === '--zoom') opts.zoom = Math.max(1, +argv[++i] | 0);
    else if (a.startsWith('--')) throw new Error(`unknown option ${a}`);
    else inputs.push(a);
}
if (!inputs.length || ![1, 2, 4, 8].includes(opts.bits)) {
    console.error('usage: node repack.js <set.tar.gz>... [--bits 1|2|4|8] [--dither bayer,fs,none] [--colors n] [--strength 1] [--black 6] [--method smooth|detail|smooth,detail] [--out dir] [--sheet [--pick 0,colon] [--zoom 3]]');
    process.exit(2);
}
const colors = opts.colors || 1 << opts.bits;
if (colors > 1 << opts.bits) throw new Error(`--colors ${colors} does not fit in ${opts.bits} bits`);
fs.mkdirSync(opts.out, { recursive: true });

const KB = (n) => (n / 1024).toFixed(1).padStart(7) + ' KB';
const blocks = (n) => Math.ceil(n / 4096) * 4096;       // LittleFS writes whole 4 KB blocks
const toRgb = (px) => {
    const rgb = new Uint8Array(px.length * 3);
    for (let i = 0; i < px.length; i++) {
        const v = px[i];
        rgb[i * 3] = (v >> 11) << 3;
        rgb[i * 3 + 1] = ((v >> 5) & 63) << 2;
        rgb[i * 3 + 2] = (v & 31) << 3;
    }
    return rgb;
};

/**
 * ImageUnpacker::isValidName() allows 25 characters. Cutting off the end would give
 * digits_nixie_big_grid_blue and digits_nixie_big_grid_red the same name, so shorten the longest
 * word instead, one letter at a time: dig_nix_big_gri_blue.
 */
function shorten(name, max) {
    const parts = name.split(/([_\-. ]+)/);   // words, with their separators kept at odd indexes
    const length = () => parts.join('').length;
    while (length() > max) {
        let longest = -1;
        for (let i = 0; i < parts.length; i += 2) if (longest < 0 || parts[i].length > parts[longest].length) longest = i;
        if (parts[longest].length <= 1) return parts.join('').slice(0, max);
        parts[longest] = parts[longest].slice(0, -1);
    }
    return parts.join('');
}

if (!opts.method.every((m) => METHODS.includes(m))) {
    console.error(`--method must be one of: ${METHODS.join(', ')}`);
    process.exit(2);
}

let failures = 0;
const written = new Map();   // output name -> the set it came from
for (const input of inputs) {
    const base = path.basename(input).replace(/\.tar\.gz$/, '');
    const files = readTarGz(fs.readFileSync(input));
    const bmps = files.filter((f) => /\.bmp$/i.test(f.name)).sort((a, b) => a.name.localeCompare(b.name, 'en', { numeric: true }));
    const srcTotal = bmps.reduce((s, f) => s + f.data.length, 0);
    const srcFlash = bmps.reduce((s, f) => s + blocks(f.data.length), 0);
    const original = bmps.map((f) => ({ name: f.name, fw: firmwareDecode(f.data), img: decode(f.data) }));

    console.log(`\n${base}: ${bmps.length} images, ${original[0] ? original[0].img.width + 'x' + original[0].img.height : '?'}, ` +
        `${[...new Set(original.map((o) => o.img.bitDepth))].join('/')} bpp, ${KB(fs.statSync(input).size).trim()} .tar.gz, ` +
        `${KB(srcTotal).trim()} unpacked, ${KB(srcFlash).trim()} written to flash`);

    const rows = [{ label: 'original', images: original.map((o) => (o.fw.ok ? o.fw : null)) }];
    const variants = opts.method.flatMap((method) => opts.dither.map((dither) => ({ method, dither })));
    for (const { method, dither } of variants) {
        // Several methods or dither modes to compare: name each output after its own
        const label = [opts.method.length > 1 ? method : '', opts.dither.length > 1 ? dither : ''].filter(Boolean).join('_');
        const suffix = `_${opts.bits}bpp${label ? '_' + label : ''}`;
        const name = shorten(base, 25 - suffix.length) + suffix;
        if (written.has(name)) {
            console.error(`  ${name}: ${written.get(name)} got this name too; rename one of them before converting`);
            failures++;
            continue;
        }
        written.set(name, base);
        const outFiles = [];
        const rendered = new Array(original.length).fill(null);   // in the order of `original`, not of the tar
        const scores = [];
        const offs = [];
        for (const f of files) {
            const src = original.find((o) => o.name === f.name);
            if (!src || src.img.bitDepth <= opts.bits) {
                outFiles.push(f);                           // not a BMP, or already small enough: keep as is
                if (src) rendered[original.indexOf(src)] = src.fw.ok ? src.fw : null;
                continue;
            }
            const { palette, indices } = quantize(src.img, { colors, dither, strength: opts.strength, blackLevel: opts.black, method });
            const data = encodePalette(src.img.width, src.img.height, indices, palette, opts.bits);

            // Read it back as the clock will, and check it is exactly what was meant
            const fw = firmwareDecode(data);
            if (!fw.ok) {
                console.error(`  ${f.name}: the firmware would refuse it (${fw.reason})`);
                failures++;
            } else {
                for (let i = 0; i < indices.length; i++) {
                    const [r, g, b] = palette[indices[i]];
                    if (fw.px[i] !== (((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3))) {
                        console.error(`  ${f.name}: pixel ${i} decodes differently on the clock`);
                        failures++;
                        break;
                    }
                }
                if (src.fw.ok) {
                    scores.push(psnr565(src.fw.px, fw.px));
                    offs.push({ name: f.name, share: offShare565(src.fw.px, fw.px) });
                }
            }
            rendered[original.indexOf(src)] = fw.ok ? fw : null;
            outFiles.push({ name: f.name, data });
        }
        const outBmps = outFiles.filter((f) => /\.bmp$/i.test(f.name));
        const total = outBmps.reduce((s, f) => s + f.data.length, 0);
        const flash = outBmps.reduce((s, f) => s + blocks(f.data.length), 0);
        const gz = writeTarGz(outFiles);
        fs.writeFileSync(path.join(opts.out, name + '.tar.gz'), gz);
        const lossy = scores.filter(Number.isFinite);
        const lossless = scores.length - lossy.length;
        const quality = lossy.length
            ? `PSNR avg ${(lossy.reduce((a, b) => a + b, 0) / lossy.length).toFixed(1)} dB, worst ${Math.min(...lossy).toFixed(1)} dB` +
              (lossless ? `, ${lossless} image(s) lossless` : '')
            : 'all images lossless';
        const worstOff = offs.reduce((w, o) => (!w || o.share > w.share ? o : w), null);
        const off = worstOff && worstOff.share > 0 ? `; colour off: ${(100 * worstOff.share).toFixed(2)}% px in ${worstOff.name}` : '';
        console.log(`  ${name.padEnd(26)} ${KB(gz.length)} .tar.gz ${KB(total)} unpacked ${KB(flash)} flash ` +
            `(${Math.round((100 * flash) / srcFlash)}%)  ${quality}${off}`);
        rows.push({ label: label || method, images: rendered });
    }

    if (opts.sheet) {
        // Every image of the set in a row, one row per variant, on dark grey, at 1:1
        const z = opts.zoom;
        const gap = 6;
        const cols = original.map((o, i) => i).filter((i) => !opts.pick || opts.pick.includes(original[i].name.replace(/\.bmp$/i, '')));
        const cellW = Math.max(...cols.map((i) => original[i].img.width)) * z;
        const cellH = Math.max(...cols.map((i) => original[i].img.height)) * z;
        const W = gap + cols.length * (cellW + gap);
        const H = gap + rows.length * (cellH + gap);
        const sheet = new Uint8Array(W * H * 3).fill(40);
        rows.forEach((row, r) => {
            cols.forEach((i, c) => {
                const im = row.images[i];
                if (!im) return;
                const rgb = toRgb(im.px);
                const ox = gap + c * (cellW + gap) + Math.floor((cellW - im.width * z) / 2);
                const oy = gap + r * (cellH + gap) + Math.floor((cellH - im.height * z) / 2);
                for (let y = 0; y < im.height * z; y++) {
                    for (let x = 0; x < im.width * z; x++) {
                        const s = (Math.floor(y / z) * im.width + Math.floor(x / z)) * 3, d = ((oy + y) * W + ox + x) * 3;
                        sheet[d] = rgb[s]; sheet[d + 1] = rgb[s + 1]; sheet[d + 2] = rgb[s + 2];
                    }
                }
            });
        });
        const file = path.join(opts.out, `${base}_compare${opts.pick || z > 1 ? '_zoom' : ''}.png`);
        fs.writeFileSync(file, encodePng(W, H, sheet));
        console.log(`  sheet: ${file} (rows: ${rows.map((r) => r.label).join(', ')})`);
    }
}
if (failures) {
    console.error(`\n${failures} problem(s): see above`);
    process.exit(1);
}
