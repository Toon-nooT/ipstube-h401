// Reading a collection of clock faces in the browser (web/src/facebrowser.js): folders, .zip files, faces.json
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), file = path.join(here, '..', '..', 'firmware', 'web', 'src', 'facebrowser.js');
const skip = fs.existsSync(file) ? false : 'this branch has no face browser';
if (!skip) vm.runInThisContext(fs.readFileSync(file, 'utf8'));
const FB = globalThis.FaceBrowser;

const at = (p, data = 'x') => { const f = new File([data], p.split('/').pop()); Object.defineProperty(f, 'webkitRelativePath', { value: p }); return f; };
const CATALOG = JSON.stringify({ version: 1, same: { christmas: 'xmas noel' }, faces: [
    { name: 'candy_cane', category: 'Winter', tags: ['christmas', 'red'], files: { '8bit': '8bit/candy_cane.tar.gz', '4bit': '4bit/candy_cane_4bpp.tar.gz' } },
    { name: 'black_cat', category: 'Animals', tags: ['cats'], author: 'Someone', files: { '8bit': '8bit/black_cat.tar.gz' } },
    { name: 'missing', category: 'Animals', tags: [], files: { '8bit': '8bit/missing.tar.gz' } }] });
const FOLDER = { 'faces/faces.json': CATALOG, 'faces/8bit/candy_cane.tar.gz': 'eight', 'faces/4bit/candy_cane_4bpp.tar.gz': 'four', 'faces/8bit/black_cat.tar.gz': 'cat', 'faces/8bit/new_one.tar.gz': 'new', 'faces/README.md': '', 'other/copy.tar.gz': '' };
const names = (l) => l.map((f) => f.name);

// A .zip with every other file deflated
function zip(files) {
    const parts = [], central = [];
    let pos = 0;
    Object.entries(files).forEach(([name, text], i) => {
        const raw = Buffer.from(text), data = i % 2 ? zlib.deflateRawSync(raw) : raw, n = Buffer.from(name), local = Buffer.alloc(30), c = Buffer.alloc(46);
        local.writeUInt32LE(0x04034b50, 0); local.writeUInt16LE(n.length, 26); local.writeUInt16LE(4, 28);   // With an extra field, as real ones have
        c.writeUInt32LE(0x02014b50, 0); c.writeUInt16LE(i % 2 ? 8 : 0, 10); c.writeUInt32LE(data.length, 20); c.writeUInt32LE(raw.length, 24); c.writeUInt16LE(n.length, 28); c.writeUInt32LE(pos, 42);
        parts.push(local, n, Buffer.alloc(4), data); central.push(c, n); pos += 34 + n.length + data.length;
    });
    const list = Buffer.concat(central), end = Buffer.alloc(22);
    end.writeUInt32LE(0x06054b50, 0); end.writeUInt32LE(list.length, 12); end.writeUInt32LE(pos, 16);
    return new File([Buffer.concat([...parts, list, end])], 'faces.zip');
}

test('a folder with a faces.json: its names and versions, what was added since, and nothing from elsewhere', { skip }, async () => {
    const l = await FB.read(Object.entries(FOLDER).map(([p, d]) => at(p, d)));
    assert.deepEqual(names(l), ['black_cat', 'candy_cane', 'new_one']);
    assert.deepEqual(Object.keys(l[1].files), ['8bit', '4bit']);
    assert.equal(await (await l[1].files['4bit'].blob()).text(), 'four');
});

test('the same in a .zip, stored or compressed', { skip }, async () => {
    const l = await FB.read([zip(FOLDER)]);
    assert.deepEqual(names(l), ['black_cat', 'candy_cane', 'new_one']);
    assert.equal(await (await l[1].files['8bit'].blob()).text(), 'eight');
    assert.equal(await (await l[1].files['4bit'].blob()).text(), 'four');
    assert.equal(l[1].files['8bit'].size, 5);
});

test('something else called .zip says so', { skip }, async () => {
    await assert.rejects(FB.read([new File(['no'], 'a.zip')]), /not a .zip/);
});

test('without a faces.json: the folder is the category, and versions go together', { skip }, async () => {
    const l = await FB.read(['mine/Nixies/tube.tar.gz', 'mine/Nixies/4bit/tube_4bpp.tar.gz', 'mine/Pets/cat.tar.gz', 'mine/Pets/dog.png', 'mine/Pets/._cat.tar.gz', 'mine/fire_live.tar.gz'].map((p) => at(p)));
    assert.deepEqual(l.map((f) => [f.name, f.category, Object.keys(f.files).join()]), [['cat', 'Pets', '8bit'], ['fire_live', 'mine', 'live'], ['tube', 'Nixies', '8bit,4bit']]);
});

test('two faces with one name in different folders both stay', { skip }, async () => {
    assert.equal((await FB.read(['a/one/cat.tar.gz', 'a/two/cat.tar.gz'].map((p) => at(p)))).length, 2);
});

test('searching: the start of words, in names, categories, authors, tags and other words for those', { skip }, async () => {
    const l = await FB.read(Object.entries(FOLDER).map(([p, d]) => at(p, d))), find = (words, ...tags) => names(l.filter((f) => FB.matches(f, words, tags)));
    assert.deepEqual(find('xmas'), ['candy_cane']);
    assert.deepEqual(find('CANDY win'), ['candy_cane']);
    assert.deepEqual(find('someone'), ['black_cat']);
    assert.deepEqual(find('andy'), []);
    assert.deepEqual(find('', 'christmas', 'red'), ['candy_cane']);
    assert.deepEqual(find('', 'christmas', 'cats'), []);
    assert.equal(find(' ').length, 3);
});

const collection = path.join(here, '..', '..', 'clock-faces');
test('the collection\'s own faces.json is up to date', { skip: skip || !fs.existsSync(path.join(collection, 'faces.json')) }, () => {
    const { faces } = JSON.parse(fs.readFileSync(path.join(collection, 'faces.json'), 'utf8')), listed = new Set(faces.flatMap((f) => Object.values(f.files)));
    const dirs = ['8bit', '4bit', 'live'].filter((d) => fs.existsSync(path.join(collection, d)));     // 8bit is only in the releases
    const there = dirs.flatMap((d) => fs.readdirSync(path.join(collection, d)).filter((f) => f.endsWith('.tar.gz')).map((f) => `${d}/${f}`));
    assert.deepEqual([there.filter((f) => !listed.has(f)), [...listed].filter((f) => dirs.includes(f.split('/')[0]) && !there.includes(f))], [[], []]);
    assert.ok(faces.every((f) => f.category && f.tags.length));
});
