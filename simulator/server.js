#!/usr/bin/env node
'use strict';
/*
 * IPSTube simulator: the clock's web server and web socket, without the clock.
 *
 *   /            the firmware's own pages, served from firmware/web/src (edit them, reload)
 *   /sim/        the simulator page: the six tubes plus the web UI side by side
 *   /ws          the clock's web socket protocol (see main.cpp: handleWSMsg, updateValue)
 *   /ips/...     the clock's filesystem, kept in runtime/fs
 *
 * Settings, their defaults and which page shows them are read from the firmware sources at
 * start (lib/firmware-model.js), so a setting added to the firmware needs no change here.
 * Behaviour that is code in the firmware (password rules, uploads, the faces list) is mirrored
 * here by hand and marked with the function it mirrors.
 */
const fs = require('fs');
const path = require('path');
const http = require('http');
const express = require('express');
const { WebSocketServer } = require('ws');
const Busboy = require('busboy');
const { buildModel } = require('./lib/firmware-model');

// --- options --------------------------------------------------------------------------------------
const args = process.argv.slice(2);
const opt = (name, def) => {
    const i = args.indexOf('--' + name);
    return i >= 0 ? args[i + 1] : def;
};
const FIRMWARE = path.resolve(opt('firmware', path.join(__dirname, '..', 'firmware')));
const ENV = opt('env', 'ipstube_dim');
const PORT = +opt('port', process.env.PORT || 8080);
const RUNTIME = path.resolve(opt('runtime', path.join(__dirname, 'runtime')));
const RESET = args.includes('--reset');
const BUILT = args.includes('--built');

const model = buildModel(FIRMWARE, ENV);
// Two cache directories per kind: a set unpacked into one stays there while the
// next goes into the other, so switching back needs no unpack. ImageUnpacker.cpp says which.
// The Snow screen saver
// Live clock faces
model.hasLive = fs.existsSync(path.join(FIRMWARE, 'src', 'LiveClock.cpp'));
// The live faces that are always there, by the names in looks[]: LiveClock::ofFace()
model.liveFaces = [];
if (model.hasLive) {
    const code = fs.readFileSync(path.join(FIRMWARE, 'src', 'LiveClock.cpp'), 'utf8');
    const looks = code.slice(code.indexOf('looks[LiveClock::STYLES]'));
    if (/LiveClock::ofFace/.test(code)) model.liveFaces = [...looks.slice(0, looks.indexOf('\n};')).matchAll(/^\t(?:\{ |SCENE\()"(\w+)"/gm)].map((m) => m[1] + '_live');
}
model.hasSnow = fs.existsSync(path.join(FIRMWARE, 'src', 'SnowAnimation.cpp'));
model.cacheDirs = /destDir \+ "_2"/.test(fs.readFileSync(path.join(FIRMWARE, 'src', 'ImageUnpacker.cpp'), 'utf8')) ? 2 : 1;
for (const w of model.warnings) console.warn('model warning:', w);

// --- the filesystem -------------------------------------------------------------------------------
const FS_ROOT = path.join(RUNTIME, 'fs');
const STATE_FILE = path.join(RUNTIME, 'state.json');
const FILE_SETS = ['faces', 'weather', 'slides'];

if (RESET) fs.rmSync(RUNTIME, { recursive: true, force: true });
if (!fs.existsSync(FS_ROOT)) {
    // A fresh clock: what the filesystem image ships with
    for (const set of FILE_SETS) {
        const from = path.join(FIRMWARE, 'data', 'ips', set);
        const to = path.join(FS_ROOT, 'ips', set);
        fs.mkdirSync(to, { recursive: true });
        if (fs.existsSync(from)) for (const f of fs.readdirSync(from)) fs.copyFileSync(path.join(from, f), path.join(to, f));
    }
}

// The LittleFS partition, from the environment's partition table
function partitionTable() {
    const ini = fs.readFileSync(path.join(FIRMWARE, 'platformio.ini'), 'utf8');
    const find = (name) => ini.split(/^\[/m).find((s) => s.startsWith(name + ']')) || '';
    for (let name = 'env:' + ENV; name;) {      // An environment has it from the one it extends, if not itself
        const csvName = (find(name).match(/^board_build\.partitions\s*=\s*(\S+)/m) || [])[1];
        if (csvName) return path.join(FIRMWARE, csvName);
        name = (find(name).match(/^extends\s*=\s*(\S+)/m) || [])[1];
    }
    return path.join(FIRMWARE, 'partitions.csv');
}
function fsTotalBytes() {
    for (const line of fs.readFileSync(partitionTable(), 'utf8').split(/\r?\n/)) {
        const c = line.split(',').map((s) => s.trim());
        if (c[1] === 'data' && (c[2] === 'spiffs' || c[2] === 'littlefs')) return parseInt(c[4], 16);
    }
    return 0x670000;
}
const FS_SIZE = fsTotalBytes();

// Rough LittleFS use: every file rounded up to 4 KB blocks, plus a guess for the unpacked caches
function fsUsedBytes() {
    let used = 0;
    const walk = (dir) => {
        for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else used += Math.ceil(fs.statSync(p).size / 4096) * 4096 || 4096;
        }
    };
    walk(FS_ROOT);
    return used + 3 * 400 * 1024;   // cache, weather_cache, slides_cache: ~400 KB each (readme measurements)
}
const fsFreeBytes = () => Math.max(0, FS_SIZE - fsUsedBytes());

// Archives.h: a set comes as .tar.gz or .tar.xz
const nameOf = (file) => (/\.tar\.[gx]z$/.test(file) ? file.slice(0, -7) : '');
const endingFor = (d) => (d[0] === 0x1f && d[1] === 0x8b ? '.tar.gz' : d.subarray(0, 6).equals(Buffer.from('fd377a585a00', 'hex')) ? '.tar.xz' : null);
function listFiles(set) {
    const dir = path.join(FS_ROOT, 'ips', set);
    return fs.existsSync(dir) ? fs.readdirSync(dir).filter(nameOf).sort() : [];
}

// --- settings -------------------------------------------------------------------------------------
const state = {};
for (const [key, item] of Object.entries(model.items)) state[key] = item.default;
let saved = {};
if (fs.existsSync(STATE_FILE)) {
    try {
        saved = JSON.parse(fs.readFileSync(STATE_FILE, 'utf8'));
    } catch (e) {
        console.warn('runtime/state.json unreadable, starting from defaults');
    }
}
for (const [k, v] of Object.entries(saved)) if (k in model.items) state[k] = v;
if (!state.ap_password) state.ap_password = Math.random().toString(36).slice(2, 10);  // randomAPPassword()

let saveTimer = null;
function save() {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => {
        const out = {};
        for (const [k, item] of Object.entries(model.items)) if (!item.notStored) out[k] = state[k];
        fs.mkdirSync(RUNTIME, { recursive: true });
        fs.writeFileSync(STATE_FILE, JSON.stringify(out, null, 2));
    }, 200);
}

// ConfigItem<T>::fromString() in ESPConfig
function fromString(item, s) {
    const toInt = (x) => {
        const m = String(x).trim().match(/^[-+]?\d+/);
        return m ? parseInt(m[0], 10) : 0;
    };
    switch (item.type) {
        case 'boolean': return String(s).toLowerCase() === 'true';
        case 'byte': return toInt(s) & 0xff;
        case 'int': return toInt(s) | 0;
        case 'string': return String(s).substring(0, item.maxSize);
        default: return s;
    }
}

const json = (key) => JSON.stringify(state[key]);
const PLACEHOLDER = '********';
const passwordJSON = (key) => `"${key}":` + JSON.stringify(state.redact_passwords ? (state[key] ? PLACEHOLDER : '') : state[key]);

// main.cpp validLogin()
function validLogin(key, value) {
    const item = model.items[key];
    if (value.length > item.maxSize) return false;
    for (const c of value) {
        if (key === 'web_user' ? !/[A-Za-z0-9]/.test(c) && !'._-@'.includes(c) : c < ' ' || c > '~') return false;
    }
    return true;
}

// --- the page callbacks (main.cpp: clockCallback() and friends) ------------------------------------
const callbacks = {
    clockCallback: () => `"display_cycle":${json('display_cycle')}` +
        ('button_click' in model.items ? `,"button_click":${json('button_click')},"button_hold":${json('button_hold')}` : '') +
        ('face_cycle' in model.items ? `,"face_cycle":${json('face_cycle')}` : '') +
        ('image_fade' in model.items ? `,"image_fade":${json('image_fade')}` : '') +
        ('face_order' in model.items ? `,"face_order":${json('face_order')}` : '') +
        ('face_kind' in model.items ? `,"face_kind":${json('face_kind')}` : '') +
        ('face_effect' in model.items ? `,"face_effect":${json('face_effect')}` : ''),
    mqttCallback: () => passwordJSON('mqtt_password'),
    weatherCallback: () => passwordJSON('weather_token'),
    wifiCallback: () => `"wifi_ap":${sim.wifiAP},"hostname":${json('hostname')},"web_user":${json('web_user')},` +
        `${passwordJSON('web_password')},${passwordJSON('ap_password')},"redact_passwords":${json('redact_passwords')}`,
    clockFacesCallback: () => {
        const files = {};
        for (const f of listFiles(state.file_set)) files[nameOf(f)] = f;
        if (state.file_set === 'faces') for (const f of model.liveFaces) files[f] ??= '';
        return `"fs_free":${fsFreeBytes()},"face_files":${JSON.stringify(files)}`;
    },
};

const sim = { wifiAP: false, startedAt: Date.now(), clockOn: true, brightness: 255 };

function pageData(page) {
    if (page.kind === 'menu') return JSON.stringify({ type: 'sv.init.menu', value: model.menu });
    if (page.kind === 'info') return JSON.stringify({ type: 'sv.init.info', value: infoValues() });
    const parts = page.keys.map((k) => `"${k}":${json(k)}`);
    if (page.callback) {
        if (callbacks[page.callback]) parts.push(callbacks[page.callback]());
        else console.warn(`no simulation for ${page.callback}() - page ${page.name} is sent without it`);
    }
    return `{"type":"sv.init.${page.name}", "value":{${parts.join(',')}}}`;
}

// WSInfoHandler: what a real clock reports, with plausible numbers
function infoValues() {
    const fsFree = fsFreeBytes();
    const up = Math.floor((Date.now() - sim.startedAt) / 1000);
    return {
        esp_free_iram_heap: 51234, esp_free_heap: 98765, esp_free_heap_min: 61234, esp_max_alloc_heap: 45056,
        esp_sketch_size: 1322256, esp_sketch_space: 1507328, esp_chip_id: '3',
        wifi_ip_address: '127.0.0.1', wifi_mac_address: '00:00:00:00:00:00', wifi_ssid: 'simulator',
        wifi_ap_ssid: 'EleksTube0000', mqtt_id: 'ipstube-sim', hostname: state.hostname,
        software_revision: 'simulator', description: `Simulator (${ENV})`,
        fs_size: FS_SIZE, fs_free: fsFree, brightness: sim.brightness, triggered: false, clock_on: sim.clockOn,
        rtc_state: 'simulated', up_time: `${Math.floor(up / 3600)}h ${Math.floor(up / 60) % 60}m ${up % 60}s`,
        sync_time: new Date().toISOString(), sync_failed_msg: '', sync_failed_cnt: 0,
        // Diagnostics::status(), on firmware built with DIAGNOSTICS
        ...(model.defines.DIAGNOSTICS ? { diag_last_boot: 'power on (simulated)', diag_core_dump: 'none' } : {}),
    };
}

// Diagnostics: the event log lives in LittleFS at /diag, and the simulator starts it like a boot would
if (model.defines.DIAGNOSTICS) {
    const dir = path.join(FS_ROOT, 'diag');
    fs.mkdirSync(dir, { recursive: true });
    const t = new Date();
    const pad = (n) => String(n).padStart(2, '0');
    const stamp = `${t.getFullYear()}-${pad(t.getMonth() + 1)}-${pad(t.getDate())} ${pad(t.getHours())}:${pad(t.getMinutes())}:${pad(t.getSeconds())}`;
    fs.appendFileSync(path.join(dir, 'events.log'), `${stamp} up 0d00:00:00 boot, reset by power on, firmware simulator\n`);
}

// --- web socket -----------------------------------------------------------------------------------
const app = express();
const server = http.createServer(app);
const wss = new WebSocketServer({ server, path: '/ws' });

function broadcast(msg) {
    for (const c of wss.clients) if (c.readyState === 1) c.send(msg);
}
const broadcastItem = (key) => broadcast(`{"type":"sv.update","value":{"${key}":${json(key)}}}`);
const facesPage = () => model.pages.find((p) => p.name === 'faces');

// main.cpp updateValue()
function updateValue(screen, pair) {
    const index = pair.indexOf(':');
    const key = pair.substring(0, index);
    const value = pair.substring(index + 1);
    const item = model.items[key];

    if (key === 'web_user' || key === 'web_password') {                 // setWebLogin()
        if (validLogin(key, value)) state[key] = value;
        broadcast(`{"type":"sv.update","value":{"web_user":${json('web_user')},${passwordJSON('web_password')}}}`);
    } else if (key === 'mqtt_password' || key === 'weather_token') {    // setSecret()
        if (validLogin(key, value) && value !== PLACEHOLDER) state[key] = value;
        broadcast(`{"type":"sv.update","value":{${passwordJSON(key)}}}`);
    } else if (key === 'ap_password') {                                 // setAPPassword()
        const pw = value.length > 0 ? value : Math.random().toString(36).slice(2, 10);
        if (pw.length >= 8 && validLogin(key, pw)) state[key] = pw;
        broadcastItem(key);
    } else if (key === 'redact_passwords') {
        state[key] = value === 'true';
        broadcastItem(key);
    } else if (key === 'hostname' && !/^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$/.test(value)) {
        broadcastItem(key);                                             // validHostname() refused it
    } else if (item) {
        state[key] = fromString(item, value);
        broadcastItem(key);
        onChanged(key);
        if (key === 'hostname') console.log('(a real clock restarts here)');
    } else if (key === 'get_weather') {
        console.log('(a real clock fetches the weather here)');
    } else if (key === 'wifi_ap') {
        sim.wifiAP = value === 'true';
        broadcast(`{"type":"sv.update","value":{"wifi_ap":${sim.wifiAP}}}`);
    } else {
        console.warn(`unknown setting '${key}' from screen ${screen}`);
        return;
    }
    save();
}

// The item->notify() side effects that the web UI can see
function onChanged(key) {
    if (key === 'file_set') {                                           // onFileSetChanged()
        broadcast(`{"type":"sv.update","value":{"clock_face":${json('clock_face')},"weather_icons":${json('weather_icons')},` +
            `"slide_show":${json('slide_show')},${callbacks.clockFacesCallback()}}}`);
    }
    if (key === 'clock_face' && !model.liveFaces.includes(state.clock_face) && !listFiles('faces').map(nameOf).includes(state.clock_face)) {
        console.warn(`clock_face '${state.clock_face}' has no file - the real clock keeps the old face`);
    }
}

wss.on('connection', (ws) => {
    ws.on('message', (data) => {
        const message = data.toString();
        const code = parseInt(message.substring(0, message.indexOf(':')), 10);
        if (code < 9) {                                                 // handleWSMsg()
            const page = model.pages.find((p) => p.code === code);
            if (page) ws.send(pageData(page));
        } else {
            const rest = message.substring(message.indexOf(':') + 1);
            updateValue(parseInt(rest, 10), rest.substring(rest.indexOf(':') + 1));
        }
    });
});

// --- HTTP -----------------------------------------------------------------------------------------
app.use((req, res, next) => {
    if (!req.path.startsWith('/sim/') && !req.path.startsWith('/ips/')) console.log(req.method, req.originalUrl);
    next();
});

// handleUpload(): same checks, same status codes and messages
app.post('/upload_face', (req, res) => {
    let result = null;
    let pending = null;
    const bb = Busboy({ headers: req.headers });
    bb.on('file', (field, stream, info) => {
        const filename = info.filename || '';
        const name = nameOf(filename);
        const chunks = [];
        stream.on('data', (c) => chunks.push(c));
        pending = new Promise((resolve) => stream.on('end', () => {
            const data = Buffer.concat(chunks);
            const contentLength = +req.headers['content-length'] || data.length;
            const validName = name.length > 0 && name.length <= 25 && ![...name].some((c) => c < ' ' || c > '~' || '/\\"'.includes(c));
            if (!endingFor(data) || !filename.endsWith(endingFor(data)) || !validName) {
                result = [415, 'Invalid file name or type'];
            } else if (contentLength + 8192 > fsFreeBytes()) {
                result = [507, 'Not enough space'];
            } else {
                for (const end of ['.tar.gz', '.tar.xz']) fs.rmSync(path.join(FS_ROOT, 'ips', state.file_set, name + end), { force: true });
                fs.writeFileSync(path.join(FS_ROOT, 'ips', state.file_set, filename), data);
                result = [200, 'File uploaded'];
                console.log(`uploaded ${state.file_set}/${filename} (${data.length} B)`);
                broadcast(pageData(facesPage()));                       // filesChanged()
            }
            resolve();
        }));
    });
    bb.on('close', async () => {
        if (pending) await pending;
        const [status, msg] = result || [400, 'No file'];
        res.status(status).type('text/plain').send(msg);
    });
    req.pipe(bb);
});

// handleDelete()
app.delete(/^\/delete_face\/(.*)$/, (req, res) => {
    const filename = decodeURIComponent(req.params[0]);
    const file = path.join(FS_ROOT, 'ips', state.file_set, filename);
    if (nameOf(filename) && !filename.includes('/') && fs.existsSync(file)) {
        fs.rmSync(file);
        if (state.file_set === 'faces') forgetFace(filename.slice(0, -7));   // filesChanged()
        res.type('text/plain').send('File deleted');
        broadcast(pageData(facesPage()));
    } else {
        res.status(500).type('text/plain').send('Delete failed');
    }
});

// FaceApi.cpp: the clock faces for scripts, whatever set the Clock Faces page is on
const FACES = path.join(FS_ROOT, 'ips', 'faces');
const isFace = (name) => !!name && !name.includes('/') && listFiles('faces').map(nameOf).includes(name);
const facesByAge = () => listFiles('faces').map((f) => ({ file: f, name: nameOf(f), ...(({ size, mtimeMs }) => ({ size, mtimeMs }))(fs.statSync(path.join(FACES, f))) }))
    .sort((a, b) => a.mtimeMs - b.mtimeMs || (a.name < b.name ? -1 : 1));
const localTime = (ms) => new Date(ms - new Date(ms).getTimezoneOffset() * 60000).toISOString().slice(0, 19);
// FaceRotation.cpp: /ips/face_rotation.json, {"<face>":false} for those that don't take turns
const FACE_ROTATION = path.join(FS_ROOT, 'ips', 'face_rotation.json');
function leftOut() {
    try { return JSON.parse(fs.readFileSync(FACE_ROTATION, 'utf8')); } catch (e) { return {}; }
}
function setRotation(name, on) {
    const left = leftOut();
    if (on) delete left[name];
    else left[name] = false;
    if (Object.keys(left).length) fs.writeFileSync(FACE_ROTATION, JSON.stringify(left));
    else fs.rmSync(FACE_ROTATION, { force: true });
}
function forgetFace(name) {     // Deleted: its colour and its place in the rotation go with it
    setFaceColor(name, 0, 0);
    setRotation(name, true);
}
function removeFace(name) {
    for (const end of ['.tar.gz', '.tar.xz']) fs.rmSync(path.join(FACES, name + end), { force: true });
}
function showFace(name) {
    state.clock_face = name;
    save();
    broadcast(`{"type":"sv.update","value":{"clock_face":${json('clock_face')}}}`);
}
app.get('/api/faces', (req, res) => {
    const faces = facesByAge().map((f) => ({ name: f.name, live: model.liveFaces.includes(f.name), size: f.size, uploaded: localTime(f.mtimeMs), in_memory: f.name === state.clock_face }));
    const live = model.liveFaces.filter((name) => !isFace(name)).map((name) => ({ name, live: true }));
    const left = leftOut();
    res.json({ showing: state.clock_face, free: fsFreeBytes(), total: FS_SIZE, faces: [...faces, ...live].map((f) => ({ ...f, rotation: left[f.name] !== false })) });
});
// nextInRotation(): the page with the displays knows which turn it is, so ask that and see what it chooses
app.post('/api/faces/next', async (req, res) => {
    const before = state.clock_face;
    if (+state.face_cycle > 0) broadcast('{"type":"sv.next"}');
    for (let i = 0; i < 20 && +state.face_cycle > 0 && state.clock_face === before; i++) await new Promise((r) => setTimeout(r, 50));
    if (state.clock_face === before) return res.status(409).json({ error: "Rotating is off, or there's no other face in the rotation" });
    res.json({ showing: state.clock_face });
});
app.post('/api/faces/rotation', express.urlencoded({ extended: false }), (req, res) => {
    const { name = '', on } = { ...req.query, ...req.body };
    if (!name || !['0', '1'].includes(on)) return res.status(400).json({ error: name ? 'on has to be 1 or 0' : 'The name is missing' });
    if (!isFace(name) && !model.liveFaces.includes(name)) return res.status(404).json({ error: "There's no such clock face" });
    setRotation(name, on === '1');
    res.json({ name, rotation: on === '1' });
});
app.post('/api/faces/show', express.urlencoded({ extended: false }), (req, res) => {
    const name = String(req.query.name || (req.body || {}).name || '');
    if (!name) return res.status(400).json({ error: 'The name is missing' });
    if (!isFace(name) && !model.liveFaces.includes(name)) return res.status(404).json({ error: "There's no such clock face" });
    showFace(name);
    res.json({ showing: name });
});
app.delete('/api/faces', (req, res) => {
    const name = String(req.query.name || '');
    if (!name) return res.status(400).json({ error: 'The name is missing' });
    if (!isFace(name)) {
        const live = model.liveFaces.includes(name);
        return res.status(live ? 409 : 404).json({ error: live ? 'The live faces are part of the firmware' : "There's no such clock face" });
    }
    removeFace(name);
    forgetFace(name);
    broadcast(pageData(facesPage()));
    res.json({ deleted: name });
});
app.post('/api/faces', (req, res) => {
    const wants = (what) => what in req.query && !['0', 'false'].includes(String(req.query[what]));
    const removed = [];
    let result = [400, { error: "There's no file" }];
    if (!String(req.headers['content-type']).startsWith('multipart/')) return res.status(400).json(result[1]);
    const bb = Busboy({ headers: req.headers });
    bb.on('file', (field, stream, info) => {
        const chunks = [], filename = info.filename || '', name = nameOf(filename);
        stream.on('data', (c) => chunks.push(c));
        stream.on('end', () => {
            const data = Buffer.concat(chunks), needed = (+req.headers['content-length'] || data.length) + 8192;
            const fail = (code, error) => { result = [code, { error, removed }]; };
            if (!endingFor(data) || !filename.endsWith(endingFor(data))) return fail(415, 'It has to be a .tar.gz, or on a clock with extra memory a .tar.xz');
            if (!name || name.length > 25 || [...name].some((c) => c < ' ' || c > '~' || '/\\"'.includes(c))) return fail(415, "The name is too long, or has characters that aren't allowed");
            if (needed > fsFreeBytes()) {
                if (!wants('make_room')) return fail(507, 'Not enough space. With make_room=1 the oldest faces make room.');
                const old = facesByAge().filter((f) => f.name !== state.clock_face).sort((a, b) => (b.name === name) - (a.name === name)).slice(0, 12);
                if (needed > fsFreeBytes() + old.reduce((sum, f) => sum + Math.ceil(f.size / 4096) * 4096, 0)) return fail(507, 'Not enough space, not even without the oldest faces');
                while (needed > fsFreeBytes() && old.length) {
                    const f = old.shift();
                    removeFace(f.name);
                    if (f.name !== name) removed.push(f.name), forgetFace(f.name);
                }
            }
            removeFace(name);
            fs.writeFileSync(path.join(FACES, filename), data);
            if (wants('show')) showFace(name);
            broadcast(pageData(facesPage()));
            result = [200, { uploaded: name, showing: state.clock_face, removed }];
        });
    });
    bb.on('close', () => res.status(result[0]).json(result[1]));
    req.pipe(bb);
});

// handleFaceColor() and FaceColors::set(): /ips/face_colors.json, {"<face>":[hue,strength]},
// with speed and readability behind them for a live face
const FACE_COLORS = path.join(FS_ROOT, 'ips', 'face_colors.json');
let tried = {};      // What a live face shows without it being saved: try=1
function setFaceColor(name, hue, strength, speed = 100, readability = 0) {
    const moves = speed !== 100 || readability !== 0;
    let colors = {};
    try { colors = JSON.parse(fs.readFileSync(FACE_COLORS, 'utf8')); } catch (e) { /* none yet */ }
    if (hue % 360 !== 0 || strength !== 0 || moves) colors[name] = [hue % 360, Math.min(strength, 100), ...(moves ? [speed, readability] : [])];
    else if (!(name in colors)) return;
    else delete colors[name];
    if (Object.keys(colors).length) fs.writeFileSync(FACE_COLORS, JSON.stringify(colors));
    else fs.rmSync(FACE_COLORS, { force: true });
}
app.post('/face_color', express.urlencoded({ extended: false }), (req, res) => {
    const name = String(req.body.name || '');
    const hue = parseInt(req.body.hue, 10) || 0;
    const strength = parseInt(req.body.strength, 10) || 0;
    const speed = 'speed' in req.body ? parseInt(req.body.speed, 10) || 0 : 100, readability = parseInt(req.body.readability, 10) || 0;
    if (!name || name.includes('/') || (!model.liveFaces.includes(name) && !listFiles('faces').map(nameOf).includes(name))) {
        res.status(404).type('text/plain').send('No such clock face');
    } else if (hue < 0 || hue > 359 || strength < 0 || strength > 100) {
        res.status(400).type('text/plain').send('Hue is 0-359 and strength 0-100');
    } else if (speed < 25 || speed > 200 || readability < 0 || readability > 100) {
        res.status(400).type('text/plain').send('Speed is 25-200 and readability 0-100');
    } else if ('try' in req.body) {
        tried = req.body.try === '0' ? {} : { [name]: [hue, strength, speed, readability] };
        res.type('text/plain').send('Not saved');
    } else {
        tried = {};
        setFaceColor(name, hue, strength, speed, readability);
        console.log(`face color ${name}: hue ${hue}, strength ${strength}, speed ${speed}, readability ${readability}`);
        res.type('text/plain').send('Color saved');
    }
});

// mainHandler()
app.get('/', (req, res) => res.redirect('/app.html'));

// The simulator page and its scripts
app.use('/sim', express.static(path.join(__dirname, 'public')));
app.get('/sim/tried.json', (req, res) => res.set('Cache-Control', 'no-store').json(tried));
app.get('/sim/model.json', (req, res) => res.json(model));
// The clock faces' names, for the button's "next face" (main.cpp nextClockFace() reads the directory)
app.get('/sim/faces.json', (req, res) => res.json(listFiles('faces').map(nameOf)));
// The clock pushes what it draws to the simulator page: the same values the firmware's clock task reads
app.post('/sim/status', express.json(), (req, res) => {
    Object.assign(sim, req.body || {});
    res.sendStatus(204);
});

// faceSizesHandler()
app.get('/face_sizes', (req, res) => {
    const set = String(req.query.set || '');
    if (!FILE_SETS.includes(set)) return res.status(400).type('text/plain').send('The set is faces, weather or slides');
    const files = Object.fromEntries(listFiles(set).map((f) => [nameOf(f), fs.statSync(path.join(FS_ROOT, 'ips', set, f)).size]));
    const now = state[{ faces: 'clock_face', weather: 'weather_icons', slides: 'slide_show' }[set]];
    res.json({ files, unpacked: {}, memory: now in files ? { [now]: 480000 } : {} });
});

// HardwareInfo.cpp: the partitions of the environment's table, and some plausible figures
app.get('/hardware', (req, res) => {
    if (!fs.existsSync(path.join(FIRMWARE, 'src', 'HardwareInfo.cpp'))) return res.status(404).end();
    const uses = { nvs: ['settings', 0.32], ota: ['choice', 1], ota_0: ['running', 0.94], ota_1: ['firmware', 0.93], spiffs: ['files', fsUsedBytes() / FS_SIZE], coredump: ['crash', 0.4] };
    const partitions = [{ name: 'bootloader', use: 'start', address: 0, size: 0x9000, used: 0x9000 }];
    for (const line of fs.readFileSync(partitionTable(), 'utf8').split(/\r?\n/)) {
        const c = line.split(',').map((x) => x.trim());
        if (c.length < 5 || c[0].startsWith('#')) continue;
        const [use, part] = uses[c[2]] || ['', 0], size = parseInt(c[4], 16);
        partitions.push({ name: c[0], address: parseInt(c[3], 16), size, used: Math.round(size * Math.min(part, 1)), use });
    }
    res.json({ model: 'Simulator of ' + ENV, chip: 'ESP32-D0WD-V3', revision: 3, cores: 2, mhz: 240, ram: 300000, psram: 2094879, flash: 0x800000, flash_mhz: 40, idf: 'v4.4.7', partitions });
});

// Diagnostics::addRoutes(): the simulator never crashes, so there is no core dump
app.get('/diag/coredump.bin', (req, res) => res.status(404).type('text/plain').send('No core dump'));
app.use('/diag', express.static(path.join(FS_ROOT, 'diag'), { setHeaders: (res) => res.type('text/plain') }));

// The clock's filesystem, as serveStatic("/", LittleFS, "/") exposes it
// The simulator's displays ask for a name as .tar.gz: what's in it says what it is
app.get(/^\/ips\/(faces|weather|slides)\/(.+)\.tar\.gz$/, (req, res, next) => {
    const file = path.join(FS_ROOT, 'ips', req.params[0], path.basename(decodeURIComponent(req.params[1])));
    return !fs.existsSync(file + '.tar.gz') && fs.existsSync(file + '.tar.xz') ? res.sendFile(file + '.tar.xz') : next();
});
app.use('/ips', express.static(path.join(FS_ROOT, 'ips'), { setHeaders: (res, p) => {
    if (p.endsWith('.bmp')) res.type('text/plain');   // what the clock really sends
} }));

// --built: the pages exactly as the firmware embeds them (minified, inlined, gzipped by
// web/gulpfile.js into data/), to check what ships. Run a firmware build or `npx gulp` in web/ first.
if (BUILT) {
    app.get(/^\/([\w.-]+\.(?:html|css|js|svg|png))$/, (req, res, next) => {
        const gz = path.join(FIRMWARE, 'data', req.params[0] + '.gz');
        if (!fs.existsSync(gz)) return next();
        res.set('Content-Encoding', 'gzip').type(path.extname(req.params[0])).send(fs.readFileSync(gz));
    });
}

// The firmware's pages, unbuilt, so edits show on reload
app.use(express.static(path.join(FIRMWARE, 'web', 'src')));

server.listen(PORT, () => {
    console.log(`IPSTube simulator (${ENV}) on http://localhost:${PORT}/sim/`);
    console.log(`  web UI only: http://localhost:${PORT}/app.html`);
    console.log(`  firmware:    ${FIRMWARE}`);
    console.log(`  runtime:     ${RUNTIME}  (--reset starts from a fresh clock)`);
    if (BUILT) console.log('  pages:       built (firmware/data/*.gz), as the firmware embeds them');
});
