// Live faces in the simulator, as pictures on one sheet, to judge them: a row of six displays for each face, text and frame
//   node live-sheet.mjs out.png face,face [--frames 3,12,30,150] [--text "012345|6789: "] [--was 888888] [--slider 0] [--zoom 1] [--displays 0-5]
// The text is what the six displays show: digits, a colon, a and p for AM and PM, and spaces. It's shown after 8 seconds of --was, so the frames are of the
// change. 25 frames are a second. Below --was the digits had a long life: --quick has them change each second, as seconds do.
// Build the simulator first, if the firmware's sources changed: node ../../simulator/live/build.mjs <zig>
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), web = path.join(here, '..', '..', 'simulator', 'public');
const { LiveFace } = await import(pathToFileURL(path.join(web, 'live.js')));
const args = process.argv.slice(2), option = (name, usual) => { const i = args.indexOf('--' + name); return i < 0 ? usual : args.splice(i, 2)[1]; }, flag = (name) => { const i = args.indexOf('--' + name); return i >= 0 && !!args.splice(i, 1); };
const frames = option('frames', '3,12,30,150').split(',').map(Number), texts = option('text', '012345|6789: ').split('|'), was = option('was', '888888'), slider = +option('slider', 0), zoom = +option('zoom', 1);
const [first, last = first] = option('displays', '0-5').split('-').map(Number), quick = flag('quick'), [out, faces] = args, W = 135, H = 240, GAP = 4;
if (!faces) { console.error('node live-sheet.mjs out.png face,face [--frames ...] [--text ...]'); process.exit(1); }

const wasm = fs.readFileSync(path.join(web, 'live.wasm')), rows = [];
for (const name of faces.split(',')) for (const text of texts) {
    const f = await LiveFace.load(wasm, name.replace(/_live$/, ''), 3);
    if (!f) throw new Error(`There's no live face ${name}`);
    f.setLook(100, slider);
    const show = (t) => [...t.padEnd(6)].forEach((c, d) => f.wasm.set_glyph(d, c.charCodeAt(0))), step = () => { f.wasm.step(); for (let d = 0; d < 6; d++) f.wasm.render(d, H); };
    for (let k = 0; k < 200; k++) { if (k === 0 || (quick && k % 25 === 0)) show(k % 50 ? text : was); step(); }
    if (quick) { show(was); for (let k = 0; k < 25; k++) step(); }
    show(text);
    for (let k = 0; k <= Math.max(...frames); k++) { step(); if (frames.includes(k)) rows.push([0, 1, 2, 3, 4, 5].slice(first, last + 1).map((d) => Uint8Array.from(f.picture(d)))); }
}

const wide = ((last - first + 1) * (W + GAP) + GAP) * zoom, high = (rows.length * (H + GAP) + GAP) * zoom, raw = Buffer.alloc((wide * 3 + 1) * high, 40);
for (let y = 0; y < high; y++) {
    const at = y * (wide * 3 + 1), Y = Math.floor(y / zoom) - GAP, r = Math.floor(Y / (H + GAP)), py = Y - r * (H + GAP); raw[at] = 0;
    for (let x = 0; x < wide; x++) {
        const X = Math.floor(x / zoom) - GAP, d = Math.floor(X / (W + GAP)), px = X - d * (W + GAP);
        if (rows[r]?.[d] && py >= 0 && py < H && px >= 0 && px < W) for (let i = 0; i < 3; i++) raw[at + 1 + x * 3 + i] = rows[r][d][(py * W + px) * 4 + i];
    }
}
const chunk = (type, data) => { const b = Buffer.concat([Buffer.from(type), data]), n = Buffer.alloc(4), c = Buffer.alloc(4); n.writeUInt32BE(data.length); c.writeUInt32BE(zlib.crc32(b)); return Buffer.concat([n, b, c]); };
const head = Buffer.alloc(13); head.writeUInt32BE(wide, 0); head.writeUInt32BE(high, 4); head[8] = 8; head[9] = 2;
fs.writeFileSync(out, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]));
console.log(`${out}: ${rows.length} rows`);
