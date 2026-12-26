import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Review, withoutEntries, withoutFaces, withTotals, inWords } from '../lib/face-review.mjs';
import { readCategories } from '../../tools/facekit/catalog.mjs';

const real = fileURLToPath(new URL('../../clock-faces', import.meta.url));
const README = `# Faces

4 clock faces, and two that are drawn live. All of them may be passed on: 3, and the live ones, were made here and 1 come from others.

Most look the same; \`seg14\`, \`tango_a\`, \`robot\` lose colours.

## Live faces

| Face | What |
|---|---|
| \`cat_live\` | A cat |
| \`ufo_live\` | A saucer |

## Drawn for this repository (3)

\`seg7\` \`seg14\`

### Ideas (1)

**Animals** (1)

\`toy_\` robot

## By others, MIT licence (1)

| Author | Faces | Licence |
|---|---|---|
| [av01d](x) | \`dosis\` (converted) | MIT |
`;

function collection() {
    const top = fs.mkdtempSync(path.join(os.tmpdir(), 'face-review-')), root = path.join(top, 'clock-faces');
    for (const d of ['8bit', '4bit', 'live']) fs.mkdirSync(path.join(root, d), { recursive: true });
    const four = path.join(real, '4bit', 'seg7_4bpp.tar.gz'), sums = [];
    for (const n of ['seg7', 'seg14', 'toy_robot', 'dosis']) for (const f of [`8bit/${n}.tar.gz`, `4bit/${n}_4bpp.tar.gz`]) { fs.copyFileSync(four, path.join(root, f)); sums.push(`${'0'.repeat(64)} *${f}`); }
    for (const n of ['cat', 'ufo']) { fs.copyFileSync(path.join(real, 'live', n + '_live.tar.gz'), path.join(root, 'live', n + '_live.tar.gz')); sums.push(`${'0'.repeat(64)} *live/${n}_live.tar.gz`); }
    fs.writeFileSync(path.join(root, 'README.md'), README);
    fs.writeFileSync(path.join(root, 'SHA256SUMS.txt'), sums.join('\n') + '\n');
    fs.writeFileSync(path.join(top, 'readme.md'), 'The **[4 clock faces](x)** and the two live ones');
    const face = (name, tags, files, more) => ({ name, category: 'x', tags, ...more, files });
    const set = (n) => ({ '8bit': `8bit/${n}.tar.gz`, '4bit': `4bit/${n}_4bpp.tar.gz` });
    const faces = [face('cat_live', ['live'], { live: 'live/cat_live.tar.gz' }), face('dosis', ['white'], set('dosis'), { author: 'av01d' }), face('seg14', ['red'], set('seg14')), face('seg7', ['red'], set('seg7')), face('toy_robot', ['clay'], set('toy_robot')), face('ufo_live', ['live'], { live: 'live/ufo_live.tar.gz' })];
    fs.writeFileSync(path.join(root, 'faces.json'), `{"version":1,"same":{},"looks":["red","clay"],"faces":[\n${faces.map((f) => JSON.stringify(f)).join(',\n')}\n]}\n`);
    return { top, root, open: () => new Review({ root, bin: path.join(top, 'rejected-faces'), file: path.join(root, 'review.json'), readmes: [path.join(top, 'readme.md')] }) };
}
const everything = (dir) => Object.fromEntries(fs.readdirSync(dir, { recursive: true }).filter((f) => fs.statSync(path.join(dir, f)).isFile() && !f.includes('review.json')).sort().map((f) => [f, fs.readFileSync(path.join(dir, f), 'base64')]));

test('verdicts are kept, but not for a face that was drawn anew', () => {
    const { top, root, open } = collection();
    open().set(['seg7'], 'keep');
    assert.equal(open().verdictOf('seg7'), 'keep');
    fs.appendFileSync(path.join(root, '8bit', 'seg7.tar.gz'), 'x');
    assert.equal(open().verdictOf('seg7'), '');
    assert.throws(() => open().set(['../seg7'], 'reject'));
    fs.rmSync(top, { recursive: true });
});

test('taking out the rejected faces moves their files and updates the lists, and can be undone', () => {
    const { top, root, open } = collection(), before = everything(top), r = open();
    r.set(['toy_robot', 'dosis', 'cat_live'], 'reject');
    assert.equal(r.remove(), 3);
    assert.deepEqual(r.faces.map((f) => f.name).sort(), ['seg14', 'seg7', 'ufo_live']);
    assert.ok(!fs.existsSync(path.join(root, '4bit', 'toy_robot_4bpp.tar.gz')));
    const md = fs.readFileSync(path.join(root, 'README.md'), 'utf8');
    assert.match(md, /^2 clock faces, and one that are drawn live\. .*: 2, and the live ones, were made here and 0 come/m);
    assert.match(md, /repository \(2\)/); assert.match(md, /Ideas \(0\)/); assert.match(md, /licence \(0\)/);
    assert.ok(!/cat_live|dosis|toy_/.test(md + fs.readFileSync(path.join(root, 'faces.json'), 'utf8') + fs.readFileSync(path.join(root, 'SHA256SUMS.txt'), 'utf8')));
    assert.match(fs.readFileSync(path.join(top, 'readme.md'), 'utf8'), /\[2 clock faces\].*the one live/);
    const again = open();
    assert.equal(again.state().undo, 3);
    assert.equal(again.undo(), 3);
    assert.deepEqual(everything(top), before);
    fs.rmSync(top, { recursive: true });
});

test('when something goes wrong, nothing was taken out', () => {
    const { top, root, open } = collection();
    fs.writeFileSync(path.join(root, 'README.md'), README.replace('`seg7` ', ''));      // It's not on the list
    const before = everything(top), r = open();
    r.set(['seg14'], 'reject');
    assert.throws(() => r.remove(), /wrong about seg7/);
    assert.deepEqual(everything(top), before);
    fs.rmSync(top, { recursive: true });
});

test('every face of the real collection can be taken off its README', () => {
    const md = fs.readFileSync(path.join(real, 'README.md'), 'utf8'), all = [...readCategories(md).of.keys()];
    const third = new Set(all.filter((n, i) => i % 3 === 0)), left = withoutFaces(md, third);
    assert.deepEqual([...readCategories(left).of.keys()].sort(), all.filter((n) => !third.has(n)).sort());
    assert.equal(withoutFaces(md, new Set()), md);
    const json = fs.readFileSync(path.join(real, 'faces.json'), 'utf8');
    assert.equal(withoutEntries(json, new Set()), json.replace(/\r\n/g, '\n'));
    assert.equal(readCategories(withoutFaces(md, new Set(all))).of.size, 0);
    const images = +md.match(/^(\d+) clock faces/m)[1], own = images;
    assert.match(withTotals(md, { images, own, others: images - own, live: 29 }, { images: images - 1, own: own - 1, others: images - own, live: 29 }), new RegExp(`^${images - 1} clock faces, and `, 'm'));
    assert.equal(inWords(29), 'twenty-nine');
});
