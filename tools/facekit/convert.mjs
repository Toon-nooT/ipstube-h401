#!/usr/bin/env node
// Converts downloaded clock faces into sets the clock takes as they are: a flat .tar.gz of 0-9 (and colon,
// space, am, pm when the source has them) as BMPs no bigger than 135x240 in 1, 4 or 8 bpp.
//
//   node convert.mjs <recipe.json> --out <dir> [--existing <dir>] [--only name,...]
//
// The recipe lists the sets: [{ "name": "dark_tube", "dir": "path/to/folder", "pattern": "2{d}.bmp" }, ...]
// or { "name": ..., "tar": "path/to/set.tar.gz" } for a set that is already packed. Paths are relative to
// the recipe. Without "pattern" the best complete source in the folder is picked: an 8-bit palette folder,
// BMPs the clock can draw as they are, then other BMPs, PNGs and JPGs.
//
// Images:
// - a BMP the clock draws as it is (1-8 bpp, fits the display) is kept byte for byte
// - anything else (24/32-bit BMP, PNG, JPG) is drawn by a headless browser onto black, scaled down only if it
//   is bigger than 135x240, and written as an 8 bpp palette BMP; each one is read back with the firmware's
//   decoder, see lib/pack.mjs
// A set that looks like one already in --existing, or made earlier in the run, is reported and not written:
// close in a coarse fingerprint, then under 1.5% of pixels clearly different in digits 0, 3 and 8.
import fs from 'node:fs';
import path from 'node:path';
import { openBrowser, toImage, PAGE_HELPERS } from './lib/browser.mjs';
import { encode, keepable, packSet, previewPng, fingerprint, fingerprintDistance, closeLook, closeDifference, readTarGz, NAMES, W, H } from './lib/pack.mjs';

const args = process.argv.slice(2);
const recipeFile = args[0];
let out = 'out', existing = null, only = null, previews = null;
for (let i = 1; i < args.length; i++) {
    if (args[i] === '--out') out = args[++i];
    else if (args[i] === '--existing') existing = args[++i];
    else if (args[i] === '--only') only = args[++i].split(',');
    else if (args[i] === '--previews') previews = args[++i];
}
if (!recipeFile) {
    console.error('usage: node convert.mjs <recipe.json> --out <dir> [--existing <dir>] [--only a,b] [--previews dir]');
    process.exit(2);
}
const base = path.dirname(path.resolve(recipeFile));
const recipe = JSON.parse(fs.readFileSync(recipeFile, 'utf8')).filter((r) => !only || only.includes(r.name));
fs.mkdirSync(out, { recursive: true });
if (previews) fs.mkdirSync(previews, { recursive: true });

// The firmware's name check (ImageUnpacker::isValidName()) and the upload's: 1-25 printable, no / \ "
const validName = (n) => n.length > 0 && n.length <= 25 && ![...n].some((c) => c < ' ' || c > '~' || '/\\"'.includes(c));

// ---- Which files make the set ----

function pickFiles(dir, pattern) {
    const list = fs.existsSync(dir) ? fs.readdirSync(dir) : [];
    const has = (rel) => fs.existsSync(path.join(dir, rel));
    const complete = (pat) => [...'0123456789'].every((d) => has(pat.replace('{d}', d)));
    const candidates = [];
    if (pattern) {
        candidates.push(pattern);
    } else {
        for (const sub of ['palette_256_colors', '8bit', '4bit', '']) {
            const p = sub ? sub + '/' : '';
            if (sub && !list.includes(sub)) continue;
            candidates.push(p + '{d}.bmp');
            // EleksTubeHAX numbering: set n is n0.bmp to n9.bmp
            const subList = sub ? fs.readdirSync(path.join(dir, sub)) : list;
            const tens = new Set(subList.map((f) => f.match(/^(\d+)\d\.bmp$/i)).filter(Boolean).map((m) => m[1]));
            for (const t of [...tens].sort()) candidates.push(`${p}${t}{d}.bmp`);
        }
        candidates.push('{d}.png', '{d}.jpg', '{d}.jpeg', 'png/{d}.png');
    }
    const usable = candidates.filter(complete);
    if (!usable.length) return null;
    // Prefer a source the clock draws as it is
    const asIs = usable.find((pat) => pat.endsWith('.bmp') && [...'0123456789'].every((d) => keepable(fs.readFileSync(path.join(dir, pat.replace('{d}', d))))));
    const chosen = asIs || usable.find((pat) => pat.endsWith('.bmp')) || usable[0];
    const files = [...'0123456789'].map((d) => ({ name: d, file: path.join(dir, chosen.replace('{d}', d)) }));
    // The other images, if the source has them next to the digits
    const extDir = path.dirname(path.join(dir, chosen));
    for (const n of ['colon', 'space', 'am', 'pm']) {
        for (const ext of ['.bmp', '.png', '.jpg']) {
            const f = path.join(extDir, n + ext);
            if (fs.existsSync(f)) { files.push({ name: n, file: f }); break; }
        }
    }
    return { chosen, files };
}

// ---- Turning a file into a BMP the clock draws ----

// The browser's server shows it only the recipe's folder (the sources) and the output folder (temporary files)
let page = null;
const roots = [base, path.resolve(out)];
async function browserImage(file) {
    if (!page) {
        page = await openBrowser(roots);
        await page.goto(page.blank);
        await page.eval(PAGE_HELPERS);
    }
    const abs = path.resolve(file);
    const root = roots.findIndex((r) => !path.relative(r, abs).startsWith('..'));
    if (root < 0) throw new Error(`${file} is outside the recipe's folder`);
    const url = page.url(root, path.relative(roots[root], abs));
    return toImage(await page.eval(`(async () => {
        const img = new Image();
        img.src = ${JSON.stringify(url)};
        await img.decode();
        const k = Math.min(1, ${W} / img.naturalWidth, ${H} / img.naturalHeight);   // only ever smaller
        const c = document.createElement('canvas');
        c.width = Math.round(img.naturalWidth * k);
        c.height = Math.round(img.naturalHeight * k);
        const ctx = c.getContext('2d');
        ctx.imageSmoothingQuality = 'high';
        ctx.drawImage(img, 0, 0, c.width, c.height);
        return rgbOf(c);
    })()`));
}

async function toClockBmp(name, data, file) {
    if (/\.bmp$/i.test(file) && keepable(data)) return { data, kept: true };
    // The browser reads the file itself, so a tar member goes through a temporary file
    let src = file;
    if (!fs.existsSync(file)) {
        src = path.join(out, `.tmp_${process.pid}_${name}.bmp`);
        fs.writeFileSync(src, data);
    }
    try {
        const img = await browserImage(src);
        const { data: bmp, psnr } = encode(img);
        return { data: bmp, kept: false, psnr };
    } finally {
        if (src !== file) fs.rmSync(src, { force: true });
    }
}

// ---- The sets already there, to find duplicates ----

const known = [];
if (existing) {
    for (const f of fs.readdirSync(existing).filter((f) => f.endsWith('.tar.gz'))) {
        try {
            const files = readTarGz(fs.readFileSync(path.join(existing, f))).filter((x) => /\.bmp$/i.test(x.name));
            known.push({ name: f.replace(/\.tar\.gz$/, ''), fp: fingerprint(files), look: closeLook(files) });
        } catch { /* not a set */ }
    }
}

const report = [];
let failures = 0;
try {
    for (const r of recipe) {
        const line = { name: r.name, source: r.source || '' };
        report.push(line);
        try {
            if (!validName(r.name)) throw new Error(`"${r.name}" is not a name the clock accepts`);
            let inputs;
            if (r.tar) {
                inputs = readTarGz(fs.readFileSync(path.resolve(base, r.tar)))
                    .filter((f) => /\.bmp$/i.test(f.name) && NAMES.includes(f.name.replace(/\.bmp$/i, '')))
                    .map((f) => ({ name: f.name.replace(/\.bmp$/i, ''), data: f.data, file: f.name }));
                line.from = path.basename(r.tar);
            } else {
                const picked = pickFiles(path.resolve(base, r.dir), r.pattern);
                if (!picked) throw new Error('no complete set of 0-9 found');
                inputs = picked.files.map((f) => ({ ...f, data: fs.readFileSync(f.file) }));
                line.from = picked.chosen;
            }
            const files = [];
            let kept = 0, worst = Infinity;
            for (const inp of inputs) {
                const res = await toClockBmp(inp.name, inp.data, inp.file);
                if (res.kept) kept++; else worst = Math.min(worst, res.psnr);
                files.push({ name: inp.name + '.bmp', data: res.data });
            }
            const fp = fingerprint(files), look = closeLook(files);
            const twin = known.find((k) => fingerprintDistance(k.fp, fp) < 8 && closeDifference(k.look, look) < 0.015);
            if (twin) {
                line.result = `same face as ${twin.name}, skipped`;
                console.log(`${line.name.padEnd(26)} ${(line.from || '').padEnd(28)} ${line.result}`);
                continue;
            }
            const { gz, flash } = packSet(files);
            let outName = r.name;
            if (fs.existsSync(path.join(out, outName + '.tar.gz')) || known.some((k) => k.name === outName)) {
                throw new Error(`a different ${outName} is already there; give this one another name`);
            }
            fs.writeFileSync(path.join(out, outName + '.tar.gz'), gz);
            if (previews) fs.writeFileSync(path.join(previews, outName + '.png'), previewPng(files));
            known.push({ name: outName, fp, look });
            line.result = `${files.length} images, ${kept} kept, ${files.length - kept} converted` +
                (worst < Infinity ? ` (PSNR worst ${worst.toFixed(1)} dB)` : '') +
                `, ${(gz.length / 1024).toFixed(0)} KB, ${(flash / 1024).toFixed(0)} KB on the clock`;
            line.ok = true;
        } catch (e) {
            line.result = 'FAILED: ' + e.message;
            failures++;
        }
        console.log(`${line.name.padEnd(26)} ${(line.from || '').padEnd(28)} ${line.result}`);
    }
} finally {
    if (page) await page.close();
}
fs.writeFileSync(path.join(base, 'convert-report.json'), JSON.stringify(report, null, 1));
process.exit(failures ? 1 : 0);
