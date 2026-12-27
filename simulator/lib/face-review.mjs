/*
 * What the review page (review.mjs) does with clock-faces/: verdicts, and taking the rejected faces out of
 * the collection. Taking out moves files to rejected-faces/, never erases them, and can be undone.
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { readCategories } from '../../tools/facekit/catalog.mjs';

const SMALL = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen'];
const TENS = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'];
export const inWords = (n) => n < 20 ? SMALL[n] : n > 99 ? String(n) : TENS[Math.floor(n / 10)] + (n % 10 ? '-' + SMALL[n % 10] : '');

const escape = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// The README without these faces: off its lists, and the numbers in its headings lower
export function withoutFaces(md, gone) {
    const eol = md.includes('\r\n') ? '\r\n' : '\n', lines = md.split(/\r?\n/), out = [];
    const headings = [];      // { at, level, less }: ## is 2, ### is 3, **category** is 9
    const less = (n) => { for (const h of headings) h.less += n; };
    const heading = (level) => { while (headings.length && headings.at(-1).level >= level) close(headings.pop()); headings.push({ at: out.length, level, less: 0 }); };
    const close = (h) => { if (h.less) out[h.at] = out[h.at].replace(/\((\d+)\)$/, (m, n) => `(${n - h.less})`); };
    let live = false, others = false;
    for (let line of lines) {
        const h = line.match(/^(#+) (.*)/);
        if (h) { heading(h[1].length); live = /^Live faces/.test(h[2]); others = /^By others/.test(h[2]); out.push(line); continue; }
        if (/^\*\*(.+?)\*\*( \(\d+\))?$/.test(line)) { heading(9); out.push(line); continue; }
        if (live) {
            const row = line.match(/^\| `([^`]+)` \|/);
            if (row && gone.has(row[1])) { less(1); continue; }
        } else if (others && line.startsWith('| [')) {
            const cells = line.split('|');
            let n = 0;
            cells[2] = cells[2].replace(/`([^`]+)` ?/g, (m, name) => gone.has(name) ? (n++, '') : m);
            less(n);
            if (n && !cells[2].includes('`')) continue;
            line = cells.join('|');
        } else if (line.startsWith('`')) {
            line = line.split(' · ').map((part) => {
                const takes = part.match(/^`([a-z0-9_]+_)` (.+)$/);
                if (takes) {
                    const all = takes[2].split(', '), left = all.filter((t) => !gone.has(takes[1] + t.trim()));
                    less(all.length - left.length);
                    return left.length ? `\`${takes[1]}\` ${left.join(', ')}` : '';
                }
                return part.replace(/`([^`]+)` ?/g, (m, name) => gone.has(name) ? (less(1), '') : m).trimEnd();
            }).filter(Boolean).join(' · ');
        } else {
            for (const name of gone) if (line.includes('`' + name + '`')) line = line.replace(new RegExp('`' + escape(name) + '`, |, `' + escape(name) + '`'), '');
        }
        out.push(line);
    }
    while (headings.length) close(headings.pop());
    return out.join(eol);
}

// "1130 clock faces, and twenty-nine that are drawn live": the totals in a text
export function withTotals(text, before, after) {
    const swap = (pattern, a, b) => { if (a !== b) text = text.replace(pattern, (m) => m.replace(String(a), String(b))); };
    swap(new RegExp(`\\b${before.images} (image |clock )?faces`, 'g'), before.images, after.images);
    swap(new RegExp(`\\b${before.own}(?= were drawn|, and the live)`, 'g'), before.own, after.own);
    swap(new RegExp(`\\b${before.others}(?= come from| faces by others)`, 'g'), before.others, after.others);
    swap(new RegExp(`by-others-mit-licence-${before.others}\\b`, 'g'), before.others, after.others);
    if (before.live !== after.live) {
        const a = inWords(before.live), b = inWords(after.live), big = (s) => s[0].toUpperCase() + s.slice(1);
        text = text.replace(new RegExp(`\\b${a}\\b`, 'g'), b).replace(new RegExp(`\\b${big(a)}\\b`, 'g'), big(b));
    }
    return text;
}

// faces.json has a face on each line, and before them the looks that a face can have
export function withoutEntries(json, gone) {
    const catalog = JSON.parse(json), used = new Set();
    catalog.faces = catalog.faces.filter((f) => !gone.has(f.name));
    for (const f of catalog.faces) for (const t of f.tags) used.add(t);
    const { faces, ...top } = catalog;
    if (top.looks) top.looks = top.looks.filter((t) => used.has(t));
    return `${JSON.stringify(top).slice(0, -1)},"faces":[\n${faces.map((f) => JSON.stringify(f)).join(',\n')}\n]}\n`;
}

export class Review {
    // root: clock-faces/. readmes: others that say how many faces there are
    constructor({ root, bin, file, readmes = [] }) {
        Object.assign(this, { root, bin, file, readmes });
        this.verdicts = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
        this.refresh();
    }

    // Reads the collection again. A verdict is about a file: a face that was drawn anew has none.
    refresh() {
        const { faces } = JSON.parse(fs.readFileSync(path.join(this.root, 'faces.json'), 'utf8'));
        this.sums = new Map();
        this.faces = faces.filter((f) => {
            const file = this.fileOf(f);
            if (!file) return false;
            this.sums.set(f.name, crypto.createHash('sha256').update(fs.readFileSync(path.join(this.root, file))).digest('hex').slice(0, 16));
            return true;
        });
    }

    // The best there is: a clone of the repository doesn't have the 8-bit ones
    fileOf(f) { return [f.files.live, f.files['8bit'], f.files['4bit']].find((file) => file && fs.existsSync(path.join(this.root, file))); }

    verdictOf(name) {
        const v = this.verdicts[name];
        return v && v.sum === this.sums.get(name) ? v.verdict : '';
    }

    state() {
        return { faces: this.faces.map((f) => ({ name: f.name, category: f.category, tags: f.tags, live: !!f.files.live, file: this.fileOf(f), sum: this.sums.get(f.name), verdict: this.verdictOf(f.name) })), undo: this.lastRemoval()?.names.length || 0 };
    }

    set(names, verdict) {
        const unknown = names.filter((n) => !this.sums.has(n));
        if (unknown.length) throw new Error(`no face called ${unknown.join(', ')}`);
        if (!['keep', 'reject', ''].includes(verdict)) throw new Error('keep, reject or nothing');
        for (const name of names) {
            if (verdict) this.verdicts[name] = { verdict, sum: this.sums.get(name) };
            else delete this.verdicts[name];
        }
        this.save();
    }

    save() {
        fs.writeFileSync(this.file + '.new', JSON.stringify(this.verdicts, null, 1));
        for (let tries = 0; ; tries++) {      // Windows refuses while a virus scanner looks at the file
            try { return fs.renameSync(this.file + '.new', this.file); } catch (e) {
                if (tries > 20) throw e;
                Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 25);
            }
        }
    }

    rejected() { return this.faces.filter((f) => this.verdictOf(f.name) === 'reject'); }

    texts() { return [...['README.md', 'faces.json', 'SHA256SUMS.txt'].map((f) => path.join(this.root, f)), ...this.readmes].filter((f) => fs.existsSync(f)); }

    lastRemoval() {
        if (!fs.existsSync(this.bin)) return null;
        for (const d of fs.readdirSync(this.bin).sort().reverse()) {
            const f = path.join(this.bin, d, 'removal.json');
            if (fs.existsSync(f)) return { dir: path.join(this.bin, d), ...JSON.parse(fs.readFileSync(f, 'utf8')) };
        }
        return null;
    }

    // Takes the rejected faces out: their files to rejected-faces/<time>/, and off the lists. All of it or nothing.
    remove() {
        const out = this.rejected(), gone = new Set(out.map((f) => f.name));
        if (!out.length) return 0;
        const dir = path.join(this.bin, new Date().toISOString().replace(/[:.]/g, '-')), removal = { names: [...gone], files: [], texts: [] };
        fs.mkdirSync(dir, { recursive: true });
        for (const [i, file] of this.texts().entries()) {
            fs.copyFileSync(file, path.join(dir, `text-${i}`));
            removal.texts.push({ file, copy: `text-${i}` });
        }
        const note = () => fs.writeFileSync(path.join(dir, 'removal.json'), JSON.stringify(removal, null, 1));
        note();
        try {
            const count = (faces) => ({ images: faces.filter((f) => !f.files.live).length, own: faces.filter((f) => !f.files.live && !f.author).length, others: faces.filter((f) => f.author).length, live: faces.filter((f) => f.files.live).length });
            const before = count(this.faces), after = count(this.faces.filter((f) => !gone.has(f.name)));
            const lost = new Set();
            for (const f of out) {
                // The .gif stays: the docs show it, as the firmware still has the style
                for (const file of [...Object.values(f.files), `previews/${f.name}.png`, `previews/${f.name}_all.png`]) {
                    const from = path.join(this.root, file), to = path.join(dir, file);
                    if (!fs.existsSync(from)) continue;
                    fs.mkdirSync(path.dirname(to), { recursive: true });
                    removal.files.push(file);
                    note();
                    fs.renameSync(from, to);
                    lost.add(file);
                }
            }
            const edit = (file, change) => fs.existsSync(file) && fs.writeFileSync(file, change(fs.readFileSync(file, 'utf8')));
            edit(path.join(this.root, 'README.md'), (s) => withTotals(withoutFaces(s, gone), before, after));
            for (const f of this.readmes) edit(f, (s) => withTotals(s, before, after));
            edit(path.join(this.root, 'SHA256SUMS.txt'), (s) => s.split(/(?<=\n)/).filter((l) => !lost.has(l.trim().split(' *')[1])).join(''));
            edit(path.join(this.root, 'faces.json'), (s) => withoutEntries(s, gone));
            const listed = readCategories(fs.readFileSync(path.join(this.root, 'README.md'), 'utf8')).of;
            const wrong = this.faces.filter((f) => listed.has(f.name) === gone.has(f.name));
            if (wrong.length) throw new Error(`the README would be wrong about ${wrong.map((f) => f.name).join(', ')}`);
            removal.after = removal.texts.map(({ file }) => fs.readFileSync(file, 'utf8'));
            note();
        } catch (e) {
            this.putBack(dir, removal);
            throw e;
        }
        this.refresh();
        return out.length;
    }

    putBack(dir, removal) {
        for (const file of removal.files) {
            const from = path.join(dir, file);
            if (fs.existsSync(from)) fs.renameSync(from, path.join(this.root, file));
        }
        for (const { file, copy } of removal.texts) fs.copyFileSync(path.join(dir, copy), file);
        fs.rmSync(dir, { recursive: true });
        this.refresh();
    }

    // The last removal, as if it never was. Not if the lists were changed since: that would be lost.
    undo() {
        const last = this.lastRemoval();
        if (!last) return 0;
        const changed = last.texts.filter(({ file }, i) => !last.after || fs.readFileSync(file, 'utf8') !== last.after[i]);
        if (changed.length) throw new Error(`${changed.map((t) => path.basename(t.file)).join(', ')} changed since, so put the files back by hand from ${last.dir}`);
        this.putBack(last.dir, last);
        return last.names.length;
    }
}
