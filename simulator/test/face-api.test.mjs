// The clock faces for scripts: FaceApi.cpp, as the simulator mirrors it
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), PORT = 8197, base = `http://localhost:${PORT}/api/faces`;
const from = path.join(here, '..', '..', 'clock-faces', '4bit-xz'), runtime = fs.mkdtempSync(path.join(os.tmpdir(), 'face-api-'));
const faces = path.join(runtime, 'fs', 'ips', 'faces');
let server;

test.before(async () => {
    server = spawn(process.execPath, [path.join(here, '..', 'server.js'), '--port', PORT, '--runtime', runtime, '--env', 'ipstube_dim_psram'], { stdio: 'ignore' });
    for (let i = 0; i < 100; i++) {
        if (await fetch(base).then((r) => r.ok, () => false)) return;
        await new Promise((r) => setTimeout(r, 100));
    }
    throw new Error('The simulator did not start');
});
test.after(() => server.kill());

const list = async () => (await fetch(base)).json();
const ask = async (method, rest, body) => { const r = await fetch(base + rest, { method, body }); return [r.status, await r.json()]; };
const send = (file, rest = '', as = file) => { const form = new FormData(); form.append('file', new Blob([fs.readFileSync(path.join(from, file))]), as); return ask('POST', rest, form); };

test('uploads, shows, lists and deletes a face, whatever the page is on', async () => {
    assert.deepEqual(await send('northern_lights_4bpp.tar.xz', '?show=1'), [200, { uploaded: 'northern_lights_4bpp', showing: 'northern_lights_4bpp', removed: [] }]);
    const now = await list(), face = now.faces.find((f) => f.name === 'northern_lights_4bpp');
    assert.equal(now.showing, 'northern_lights_4bpp');
    assert.equal(face.size, fs.statSync(path.join(from, 'northern_lights_4bpp.tar.xz')).size);
    assert.match(face.uploaded, /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d$/);
    assert.ok(now.faces.some((f) => f.live && f.name === 'aurora_live'));
    assert.deepEqual(await ask('POST', '/show?name=aurora_live'), [200, { showing: 'aurora_live' }]);
    assert.deepEqual(await ask('DELETE', '?name=northern_lights_4bpp'), [200, { deleted: 'northern_lights_4bpp' }]);
    assert.ok(!(await list()).faces.some((f) => f.name === 'northern_lights_4bpp'));
});

test('a face loses its tick for the rotation, keeps that when it is replaced, and gets it back when it is deleted', async () => {
    const file = 'northern_lights_4bpp.tar.xz', name = 'northern_lights_4bpp', takes = async (n) => (await list()).faces.find((f) => f.name === n).rotation;
    await send(file);
    assert.equal(await takes(name), true);
    assert.deepEqual(await ask('POST', `/rotation?name=${name}&on=0`), [200, { name, rotation: false }]);
    assert.deepEqual(await ask('POST', '/rotation?name=aurora_live&on=0'), [200, { name: 'aurora_live', rotation: false }]);
    await send(file);
    assert.equal(await takes(name), false);
    await ask('DELETE', `?name=${name}`);
    await send(file);
    assert.equal(await takes(name), true);
    assert.equal(await takes('aurora_live'), false);
    await ask('POST', '/rotation?name=aurora_live&on=1');
    assert.ok(!fs.existsSync(path.join(runtime, 'fs', 'ips', 'face_rotation.json')));
    await ask('DELETE', `?name=${name}`);
    assert.equal((await ask('POST', '/rotation?name=nope&on=0'))[0], 404);
    assert.equal((await ask('POST', '/rotation?name=aurora_live&on=maybe'))[0], 400);
});

test('says what is wrong', async () => {
    assert.equal((await ask('POST', '/show'))[0], 400);
    assert.equal((await ask('POST', '/show?name=nope'))[0], 404);
    assert.equal((await ask('DELETE', '?name=nope'))[0], 404);
    assert.equal((await ask('DELETE', '?name=aurora_live'))[0], 409);
    assert.equal((await ask('POST', ''))[0], 400);
    assert.equal((await send('northern_lights_4bpp.tar.xz', '', 'northern_lights_4bpp.tar.gz'))[0], 415);
});

test('the oldest makes room, but only when asked, and not the one that shows', async () => {
    const big = path.join(faces, 'old_but_showing.tar.gz'), next = path.join(faces, 'second_oldest.tar.gz'), young = path.join(faces, 'young.tar.gz');
    const { free } = await list();
    fs.writeFileSync(big, Buffer.alloc(4096)); fs.writeFileSync(next, Buffer.alloc(200000)); fs.writeFileSync(young, Buffer.alloc(free - 200000 - 4096 - 20000));
    fs.utimesSync(big, 1, 1); fs.utimesSync(next, 2, 2);
    await ask('POST', '/show?name=old_but_showing');
    assert.equal((await list()).faces[0].name, 'old_but_showing');
    assert.equal((await send('northern_lights_4bpp.tar.xz'))[0], 507);
    const [code, answer] = await send('northern_lights_4bpp.tar.xz', '?make_room=1');
    assert.equal(code, 200);
    assert.deepEqual(answer.removed, ['second_oldest']);
    assert.ok(fs.existsSync(big) && fs.existsSync(young) && !fs.existsSync(next));
});
