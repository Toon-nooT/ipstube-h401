/*
 * The simulator page: keeps a copy of the clock's settings over the same web socket the web UI
 * uses, asks ClockLogic what the displays show, and draws it.
 */
import { loadPack, forgetPack, imageOf } from './facepack.js';
import { localTime } from './tz.js';
import { Snow, SNOW_FRAME_MS } from './snow.js';
import { LiveFace, liveName } from './live.js';
import { ClockLogic, hsvToRgb, LONG_PRESS_MS, BUTTON_HOLD_MS, DIM } from './clock-logic.js';

const W = 135, H = 240;   // TFT_WIDTH x TFT_HEIGHT

// ?page=Files opens the web UI on that page: app.html remembers the last one in this cookie
const startPage = new URLSearchParams(location.search).get('page');
if (startPage) document.cookie = `activePageTitle=${encodeURIComponent(startPage)}; path=/`;
document.getElementById('webui').src = '/app.html';
const UNPACK_BYTES_PER_SEC = 120 * 1024;

const model = await (await fetch('model.json')).json();
const config = {};
for (const [k, item] of Object.entries(model.items)) config[k] = item.default;
const matrixKeys = new Set((model.pages.find((p) => p.name === 'matrix') || { keys: [] }).keys);
const isDimBuild = 'DIM_WITH_TFT_BACKLIGHT_PIN' in model.defines;

const logic = new ClockLogic(config);
logic.hasSnow = !!model.hasSnow;

// --- simulated time -------------------------------------------------------------------------------
let timeBase = Date.now(), realBase = performance.now(), speed = 1;
const simNow = () => timeBase + (performance.now() - realBase) * speed;
function setTime(ms) {
    timeBase = ms;
    realBase = performance.now();
    render();
}
document.querySelectorAll('[data-shift]').forEach((b) => b.addEventListener('click', () => setTime(simNow() + +b.dataset.shift * 1000)));
document.getElementById('timeNow').addEventListener('click', () => setTime(Date.now()));
document.getElementById('speed').addEventListener('change', (e) => {
    timeBase = simNow();
    realBase = performance.now();
    speed = +e.target.value;
});
// ClockLogic's timers (overrides, screen saver) run on the same simulated milliseconds
const nowState = () => {
    const ms = simNow();
    return { ms, tm: localTime(ms, config.time_zone) };
};
// The clock just started: the screen saver and display cycle count from now (millis() starts at 0)
logic.resetScreenSaver(simNow());
logic.displayChanged(simNow());

// --- displays -------------------------------------------------------------------------------------
const tubesEl = document.getElementById('tubes');
const tubes = [];
for (let i = 5; i >= 0; i--) {                                    // leftmost is HOURS_TENS (5)
    const wrap = document.createElement('div');
    wrap.className = 'tube';
    const canvas = document.createElement('canvas');
    canvas.width = W;
    canvas.height = H;
    const glow = document.createElement('div');
    glow.className = 'glow';
    wrap.append(canvas, glow);
    tubesEl.append(wrap);
    tubes[i] = { canvas, ctx: canvas.getContext('2d'), glow, key: null };
}

const packUrl = (set) => {
    const name = set === 'faces' ? config.clock_face : set === 'slides' ? config.slide_show : config.weather_icons;
    return `/ips/${set}/${encodeURIComponent(name)}.tar.gz`;
};

let unpacking = null;      // { until, start, files[], set }
let fade = null;           // TFTs::fadeOut()/fadeIn() with image_fade: { start, way } in ms
const FADE_KEYS = new Set(['time_or_date', 'clock_face', 'weather_icons', 'slide_show']);
let lastFace = null;
let cachedFaces = [];      // The faces in the cache directories, the one in use last (ImageUnpacker)
let cacheDirs = 1;
fetch('/sim/model.json').then((r) => r.json()).then((m) => { cacheDirs = m.cacheDirs || 1; }).catch(() => {});

// The colours saved on the Files page: FaceColors, read by checkFaceColor()
let faceColors = {};
async function readFaceColors() {
    try {
        const r = await fetch('/ips/face_colors.json', { cache: 'no-cache' });
        const saved = r.ok ? await r.json() : {};
        faceColors = { ...saved, ...await (await fetch('tried.json')).json() };
    } catch (e) {
        faceColors = {};
    }
}
readFaceColors();
setInterval(readFaceColors, 500);
const faceColor = () => {
    const c = window.FaceColor && faceColors[config.clock_face];
    return c && window.FaceColor.changes(c[0], c[1]) ? c : null;
};

// A live face moves all the time: render() says which digits, this draws them
let live = null, liveOf = null, liveShown = false;
async function checkLiveFace() {
    const url = packUrl('faces');
    if (!model.hasLive || liveOf === url) return;
    liveOf = url;
    live = null;
    logic.live24 = false;
    const builtIn = model.liveFaces && model.liveFaces.includes(config.clock_face);
    const name = builtIn ? config.clock_face.replace(/_live$/, '') : await liveName(url).catch(() => '');
    if (liveOf !== url || !name) return;
    const face = await LiveFace.load(await (await fetch('live.wasm')).arrayBuffer(), name);
    if (liveOf === url) live = face;
    logic.live24 = !!(live && live.is24);
}
setInterval(() => {
    if (!live || !liveShown) return;
    live.setColor(faceColor());
    live.setLook(...(faceColors[config.clock_face] || []).slice(2));
    live.animate(performance.now(), (d, picture) => {
        if (tubes[5 - d].key === 'live') tubes[5 - d].ctx.putImageData(picture, 0, 0);
    });
}, 10);

async function drawTube(i, t, frameKey) {
    const tube = tubes[i];
    if (tube.key === frameKey) return;
    tube.key = frameKey;
    const { ctx } = tube;
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, W, H);
    if (!t) return;
    let images;
    try {
        images = await loadPack(packUrl(t.set));
    } catch (e) {
        if (tube.key === frameKey) drawText(ctx, 'no set', '#844', 20, H / 2);
        return;
    }
    if (tube.key !== frameKey) return;
    const entry = images.get(t.name);
    if (t.weather) return drawWeather(ctx, entry, t.weather, frameKey, tube);
    if (!entry) return;                                         // the firmware leaves a missing image black
    const img = await imageOf(entry);
    if (tube.key !== frameKey) return;
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, W, H);
    const x = Math.floor((W - img.width) / 2), y = Math.floor((H - img.height) / 2);   // MIDDLE_CENTER
    const color = t.set === 'faces' ? faceColor() : null;
    if (!color) return ctx.drawImage(img, x, y);
    // TFTs::LoadImageBytesIntoSprite() with recolor: each pixel recoloured, then blended onto black
    const off = new OffscreenCanvas(img.width, img.height).getContext('2d');
    off.drawImage(img, 0, 0);
    const pixels = off.getImageData(0, 0, img.width, img.height);
    const d = pixels.data;
    window.FaceColor.recolor(d, color[0], color[1]);
    for (let p = 0; p < d.length; p += 4) {
        if (d[p + 3] !== 255) {
            d[p] = d[p] * d[p + 3] / 255; d[p + 1] = d[p + 1] * d[p + 3] / 255; d[p + 2] = d[p + 2] * d[p + 3] / 255;
            d[p + 3] = 255;
        }
    }
    ctx.putImageData(pixels, x, y);
}

// Weather::drawDisplay(), roughly: the icon at the top in the weather colour, temperatures below
async function drawWeather(ctx, entry, w, frameKey, tube) {
    const color = hsvToRgb(config.weather_hue, config.weather_saturation, config.weather_value);
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, W, H);
    if (entry) {
        const img = await imageOf(entry);
        if (tube.key !== frameKey) return;
        const x = Math.floor((W - Math.min(img.width, 128)) / 2);
        if (entry.bitDepth === 1) {                             // monochrome icons take the weather colour
            const off = new OffscreenCanvas(img.width, img.height);
            const o = off.getContext('2d');
            o.drawImage(img, 0, 0);
            o.globalCompositeOperation = 'multiply';
            o.fillStyle = color;
            o.fillRect(0, 0, img.width, img.height);
            ctx.drawImage(off, x, 4);
        } else {
            ctx.drawImage(img, x, 4);
        }
    }
    drawText(ctx, w.temp, color, 40, H * 3 / 4 - 2);
    drawText(ctx, w.day === 0 ? 'Today' : '', '#d4a017', 16, H - 10);
}

function drawText(ctx, text, color, size, y) {
    ctx.fillStyle = color;
    ctx.font = `bold ${size}px sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'alphabetic';
    ctx.fillText(text, W / 2, y);
}

// TFTs::drawMeter(), roughly: the ring, the percentage and the file being unpacked
function drawMeter(i, progress, file) {
    const tube = tubes[i];
    tube.key = 'meter';
    const { ctx } = tube;
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, W, H);
    const r = W / 2 - 8;
    ctx.lineWidth = r / 5;
    ctx.strokeStyle = '#303030';
    ctx.beginPath();
    ctx.arc(W / 2, H / 2, r - ctx.lineWidth / 2, Math.PI * 0.67, Math.PI * 2.33);
    ctx.stroke();
    ctx.strokeStyle = '#e0e0e0';
    ctx.beginPath();
    ctx.arc(W / 2, H / 2, r - ctx.lineWidth / 2, Math.PI * 0.67, Math.PI * (0.67 + 1.66 * progress));
    ctx.stroke();
    drawText(ctx, Math.round(progress * 100) + '%', '#fff', 22, H / 2 + 8);
    drawText(ctx, file, '#d4a017', 14, H / 2 + r + 18);
}

// DigitalRainAnimation, roughly
const rain = tubes.map(() => ({ drops: Array.from({ length: 9 }, () => Math.random() * -H) }));
let snow = null, snowAt = 0;   // TFTs::animateSnow(): starts again after a break of more than a second
function drawSnow(frame) {
    const now = performance.now();
    if (!snow || now - snowAt > 1000) { snow = new Snow(W, H); snowAt = now - SNOW_FRAME_MS; }
    const bottom = new Array(6).fill(H);
    for (let n = Math.min(4, Math.floor((now - snowAt) / SNOW_FRAME_MS)); n > 0; n--) {
        snow.step(bottom);
        snowAt += SNOW_FRAME_MS;
    }
    for (let i = 0; i < 6; i++) {
        tubes[i].key = 'snow';
        snow.draw(tubes[i].ctx, 5 - i, frame.brightness, H);      // from the left: HOURS_TENS (5) first
    }
}
function drawMatrix(i) {
    const tube = tubes[i];
    tube.key = 'matrix';
    const { ctx } = tube;
    ctx.fillStyle = 'rgba(0,0,0,0.18)';
    ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = hsvToRgb(config.matrix_hue, config.matrix_saturation, config.matrix_value);
    ctx.font = '14px monospace';
    ctx.textAlign = 'left';
    const drops = rain[i].drops;
    for (let c = 0; c < drops.length; c++) {
        ctx.fillText(String.fromCharCode(0x30a0 + Math.floor(Math.random() * 96)), c * 15, drops[c]);
        drops[c] += 14 * (config.matrix_speed / 16);
        if (drops[c] > H + 20 && Math.random() > 0.9) drops[c] = Math.random() * -60;
    }
}

function clear(i) {
    const tube = tubes[i];
    if (tube.key === 'off') return;
    tube.key = 'off';
    tube.ctx.fillStyle = '#000';
    tube.ctx.fillRect(0, 0, W, H);
}

// Backlights, roughly: one LED under each display
function drawBacklights(frame, ms) {
    const patterns = ['dark', 'test', 'constant', 'rainbow', 'pulse', 'breath', 'aurora'];
    const p = patterns[config.led_pattern] || 'dark';
    const on = frame.clockOn && p !== 'dark';
    for (let i = 0; i < 6; i++) {
        const glow = tubes[i].glow;
        if (!on) {
            glow.style.opacity = 0;
            continue;
        }
        let hue = config.led_hue, val = config.led_value;
        if (p === 'rainbow' || p === 'aurora') hue = (hue + i * config.hue_per_led + ms / 40) % 256;
        if (p === 'pulse' || p === 'breath') val = Math.round(val * (0.55 + 0.45 * Math.sin((ms / 60000) * config.breath_per_min * 2 * Math.PI)));
        if (p === 'test') hue = (Math.floor(ms / 1000) * 43) % 256;
        glow.style.background = hsvToRgb(Math.floor(hue), config.led_saturation, val);
        glow.style.opacity = 0.9;
    }
}

// --- the frame loop -------------------------------------------------------------------------------
const clockEl = document.getElementById('clock');
const readout = document.getElementById('readout');
const timeEl = document.getElementById('simTime');
let lastFrame = null;

function render() {
    const { ms, tm } = nowState();
    const pad = (n) => String(n).padStart(2, '0');
    timeEl.textContent = `${pad(tm.tm_mday)}-${pad(tm.tm_mon)}-${pad(tm.tm_year)} ${pad(tm.tm_hour)}:${pad(tm.tm_min)}:${pad(tm.tm_sec)}  (${config.time_zone})`;

    const cycled = logic.cycle(ms);                             // cycleDisplays()
    if (cycled) send(1, ...cycled);
    const rotated = logic.rotateFaces(Math.floor(ms / 1000), faceNames, model.liveFaces, leftOut);   // rotateClockFaces()
    if (rotated) send(1, ...rotated);

    const frame = logic.frame(ms, tm);
    lastFrame = frame;

    // A fade dims the backlight (squared, as the firmware does), keeping the old pictures on the way out
    let fadeFactor = 1, fadingOut = false;
    if (fade && unpacking) fade.start = performance.now();   // It starts once the unpack is done
    if (fade) {
        const t = performance.now() - fade.start;
        if (t < fade.way) { fadeFactor = (1 - t / fade.way) ** 2; fadingOut = true; }
        else if (t < 2 * fade.way) fadeFactor = ((t - fade.way) / fade.way) ** 2;
        else fade = null;
    }

    // Brightness: the _dim build dims the whole panel with the backlight PWM; the other dims pixels
    clockEl.style.setProperty('--b', frame.brightness / 255 * fadeFactor);
    for (const t of tubes) t.canvas.style.filter = `brightness(${Math.max(frame.brightness / 255, 0.04) * fadeFactor})`;

    if (fadingOut && !unpacking) {
        // the old pictures stay until the backlight is off
    } else if (unpacking && performance.now() < unpacking.until) {
        const progress = (performance.now() - unpacking.start) / (unpacking.until - unpacking.start);
        const file = unpacking.files[Math.min(unpacking.files.length - 1, Math.floor(progress * unpacking.files.length))] || '';
        for (let i = 0; i < 6; i++) drawMeter(i, progress, file + '.bmp');
    } else {
        unpacking = null;
        checkLiveFace();
        liveShown = !['snow', 'matrix', 'blank', 'off'].includes(frame.mode);
        if (frame.mode === 'snow') drawSnow(frame);
        else for (let i = 0; i < 6; i++) {
            if (frame.mode === 'matrix') drawMatrix(i);
            else if (frame.mode === 'blank' || frame.mode === 'off') clear(i);
            else {
                const t = frame.tubes[i];
                if (live) {
                    const digit = t && t.set === 'faces' && !t.weather;
                    live.set(5 - i, digit ? t.name : null);
                    if (digit) {
                        if (tubes[i].key !== 'live') live.wasm.redraw(5 - i);
                        tubes[i].key = 'live';
                        continue;
                    }
                }
                const key = t ? `${t.set}:${t.set === 'faces' ? config.clock_face + (faceColor() || '') : t.set === 'slides' ? config.slide_show : config.weather_icons}:${t.name}:${t.weather ? JSON.stringify(t.weather) + config.weather_hue + config.weather_saturation + config.weather_value : ''}` : 'none';
                drawTube(i, t, key);
            }
        }
    }
    drawBacklights(frame, ms);

    const modes = ['time', 'date', 'weather', 'slide show'];
    const saverLeft = config.screen_saver_delay > 0 && !frame.screenSaver
        ? Math.max(0, Math.round((logic.saverResetTime + config.screen_saver_delay * 60000 - ms) / 1000)) : null;
    readout.innerHTML =
        `Display: <b>${modes[config.time_or_date] ?? config.time_or_date}</b> · showing <b>${frame.mode}</b> · ` +
        `clock <b>${frame.clockOn ? 'on' : 'off'}</b> (schedule ${config.display_on}-${config.display_off} h) · ` +
        `brightness <b>${frame.brightness}</b>${isDimBuild ? ' (backlight PWM)' : ''}<br>` +
        `Face <b>${config.clock_face}</b> · screen saver ${frame.screenSaver ? '<b>running</b>' : saverLeft === null ? 'off' : `in ${saverLeft} s`}` +
        (logic.temporaryOverride ? ' · <b>on/off override</b> until the next schedule change' : '');
}
setInterval(render, 100);   // the firmware redraws once a second; 100 ms keeps fast time and the rain smooth

// Report to the server what the Info page shows
setInterval(() => {
    if (!lastFrame) return;
    fetch('status', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ clockOn: lastFrame.clockOn, brightness: lastFrame.brightness }) }).catch(() => {});
}, 2000);

// --- face changes: the unpack the real clock does --------------------------------------------------
async function faceChanged() {
    if (lastFace === config.clock_face) return;
    const first = lastFace === null;
    lastFace = config.clock_face;
    for (const t of tubes) t.key = null;
    const cached = cachedFaces.includes(lastFace);
    cachedFaces = cachedFaces.filter((f) => f !== lastFace).concat(lastFace).slice(-cacheDirs);
    if (first || cached || !document.getElementById('unpackDelay').checked) return;
    try {
        const images = await loadPack(packUrl('faces'));
        const files = [...images.keys()];
        // The written size: every BMP rounded to 4 KB blocks, as measured in the readme
        const bytes = [...images.values()].reduce((a, e) => a + Math.ceil(e.bytes / 4096) * 4096, 0);
        const start = performance.now();
        unpacking = { start, until: start + (bytes / UNPACK_BYTES_PER_SEC) * 1000, files };
    } catch (e) { /* missing set: the clock keeps the old one */ }
}

// --- the button -----------------------------------------------------------------------------------
const btn = document.getElementById('button');
let downAt = null, longFired = false, longTimer = null;
// Button::getEvent(). Without button_hold, long_press fires while still held at 0.5 s. With it, the
// hold ladder: long_press when let go between 0.5 and 1.5 s, hold once down for 1.5 s.
const ladder = () => (config.button_hold || 0) > 0;
function press() {
    if (downAt !== null) return;
    downAt = performance.now();
    longFired = false;
    btn.classList.add('down');
    longTimer = setTimeout(() => {
        longFired = true;
        buttonEvent(ladder() ? 'hold' : 'long');
    }, ladder() ? BUTTON_HOLD_MS : LONG_PRESS_MS);
}
function release() {
    if (downAt === null) return;
    clearTimeout(longTimer);
    btn.classList.remove('down');
    if (!longFired) buttonEvent(performance.now() - downAt > LONG_PRESS_MS ? 'long' : 'click');
    downAt = null;
}
let faceNames = [], leftOut = {};
async function readFaceNames() {
    try {
        faceNames = await (await fetch('/sim/faces.json', { cache: 'no-cache' })).json();
    } catch (e) { /* keep the last list */ }
}
async function readLeftOut() {                                  // FaceRotation.h. The Clock Faces page changes it without a message.
    try {
        const r = await fetch('/ips/face_rotation.json', { cache: 'no-cache' });
        leftOut = r.ok ? await r.json() : {};
    } catch (e) { /* keep the last ones */ }
}
readFaceNames();
readLeftOut();
setInterval(readLeftOut, 3000);
function buttonEvent(evt) {
    const { ms, tm } = nowState();
    for (const [k, v] of logic.button(evt, ms, tm, faceNames, model.liveFaces)) send(1, k, v);
    render();
}
btn.addEventListener('pointerdown', press);
btn.addEventListener('pointerup', release);
btn.addEventListener('pointerleave', release);
document.addEventListener('keydown', (e) => {
    if (e.code === 'Space' && !e.repeat && e.target === document.body) {
        e.preventDefault();
        press();
    }
});
document.addEventListener('keyup', (e) => {
    if (e.code === 'Space' && e.target === document.body) release();
});
document.getElementById('saverNow').addEventListener('click', () => {
    logic.startScreenSaver();
    render();
});

// --- the web socket -------------------------------------------------------------------------------
const conn = document.getElementById('conn');
let ws = null;
function send(screen, key, value) {
    if (ws && ws.readyState === 1) ws.send(`9:${screen}:${key}:${value}`);
}
function connect() {
    ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws`);
    ws.onopen = () => {
        conn.textContent = 'connected';
        conn.className = 'pill ok';
        for (const p of model.pages) if (p.kind === 'config') ws.send(`${p.code}:`);
    };
    ws.onmessage = (ev) => {
        const msg = JSON.parse(ev.data);
        if (!msg.type.startsWith('sv.')) return;
        const { ms } = nowState();
        for (const [k, v] of Object.entries(msg.value || {})) {
            if (!(k in model.items)) continue;
            const changed = config[k] !== v;
            config[k] = v;
            if (msg.type === 'sv.update' && changed) {
                if (!matrixKeys.has(k)) logic.resetScreenSaver(ms);  // updateValue() resets it unless from screen 8
                if (k === 'time_or_date') logic.displayChanged(ms);
                if (FADE_KEYS.has(k) && isDimBuild && config.image_fade > 0) {
                    fade = { start: performance.now(), way: config.image_fade * 100 };
                }
                if (k === 'clock_face') faceChanged();
            }
        }
        if (msg.type === 'sv.init.faces') faceChanged();
        if (msg.type === 'sv.next') {                               // nextInRotation(): may first come to the one chosen by hand
            for (let i = 0, next = null; i < 3 && !next; i++) {
                logic.skipTurn();
                next = logic.rotateFaces(Math.floor(ms / 1000), faceNames, model.liveFaces, leftOut);
                if (next) send(1, ...next);
            }
        }
        if ('face_files' in (msg.value || {})) {                    // a set was uploaded or deleted: read it again
            readFaceNames();
            for (const set of ['faces', 'weather', 'slides']) forgetPack(packUrl(set));
            liveOf = null;
            for (const t of tubes) t.key = null;
        }
        render();
    };
    ws.onclose = () => {
        conn.textContent = 'disconnected - retrying';
        conn.className = 'pill bad';
        setTimeout(connect, 1000);
    };
}
connect();
render();
