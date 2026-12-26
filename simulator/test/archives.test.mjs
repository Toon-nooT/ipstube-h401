// The .tar.xz faces: the web page's own unpacker gives the same as the .tar.gz they were made from, and says no to what's damaged
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), faces = path.join(here, '..', '..', 'clock-faces');
globalThis.window = globalThis.window || {};
(0, eval)(fs.readFileSync(path.join(here, '..', '..', 'firmware', 'web', 'src', 'facepack.js'), 'utf8'));
const { unpack } = globalThis.window.FacePack, bytes = async (data) => Buffer.from(await unpack(new Blob([data])));
const names = fs.readdirSync(path.join(faces, '4bit-xz')).map((f) => f.slice(0, -7));

test('every .tar.gz has a .tar.xz, and that is smaller', () => {
    assert.deepEqual(names, fs.readdirSync(path.join(faces, '4bit')).map((f) => f.slice(0, -7)));
    const size = (d, end) => names.reduce((n, f) => n + fs.statSync(path.join(faces, d, f + end)).size, 0);
    assert.ok(size('4bit-xz', '.tar.xz') < size('4bit', '.tar.gz') * 0.9);
});

test('unpacked they are the same', async () => {
    const every = process.env.ALL ? 1 : 25;
    for (const f of names.filter((_, i) => i % every === 0)) {
        const gz = zlib.gunzipSync(fs.readFileSync(path.join(faces, '4bit', f + '.tar.gz')));
        assert.ok(gz.equals(await bytes(fs.readFileSync(path.join(faces, '4bit-xz', f + '.tar.xz')))), f);
    }
});

test('a .tar.gz still opens, and half a file or something else does not', async () => {
    const gz = fs.readFileSync(path.join(faces, '4bit', names[0] + '.tar.gz')), xz = fs.readFileSync(path.join(faces, '4bit-xz', names[0] + '.tar.xz'));
    assert.ok(zlib.gunzipSync(gz).equals(await bytes(gz)));
    await assert.rejects(bytes(xz.subarray(0, xz.length >> 1)));
    await assert.rejects(bytes(Buffer.concat([xz.subarray(0, 6), Buffer.alloc(200)])));
});
