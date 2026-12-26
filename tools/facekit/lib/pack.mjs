// Turns RGB images into a clock face set: 8 bpp palette BMPs (or the source BMP kept as it is), each read
// back with the firmware's own decoder (repack-bpp's firmwareDecode), packed as a flat .tar.gz.
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { writeTarGz, readTarGz } = require('../../repack-bpp/lib/tar');
const { decode, encodePalette, firmwareDecode } = require('../../repack-bpp/lib/bmp');
const { quantize, psnr565 } = require('../../repack-bpp/lib/quantize');
const { encodePng } = require('../../repack-bpp/lib/png');
firmwareDecode.FIXED_24 = true;

export const NAMES = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'colon', 'space', 'am', 'pm'];
export const W = 135, H = 240;
export const blocks = (n) => Math.ceil(n / 4096) * 4096;   // LittleFS writes whole 4 KB blocks

const to565 = (r, g, b) => ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3);
function px565(img) {
    const px = new Uint16Array(img.width * img.height);
    for (let i = 0; i < px.length; i++) px[i] = to565(img.rgb[i * 3], img.rgb[i * 3 + 1], img.rgb[i * 3 + 2]);
    return px;
}

// An RGB image -> { data: 8 bpp BMP, psnr } checked against what the clock will draw
export function encode(img, { method = 'smooth', dither = 'none', colors = 256 } = {}) {
    const { palette, indices } = quantize(img, { colors, method, dither, blackLevel: 6 });
    const data = encodePalette(img.width, img.height, indices, palette, 8);
    const fw = firmwareDecode(data);
    if (!fw.ok) throw new Error(`the firmware would refuse it: ${fw.reason}`);
    for (let i = 0; i < indices.length; i++) {
        const [r, g, b] = palette[indices[i]];
        if (fw.px[i] !== to565(r, g, b)) throw new Error(`pixel ${i} decodes differently on the clock`);
    }
    return { data, psnr: psnr565(px565(img), fw.px) };
}

// A BMP file as it is, if the clock draws it right on every firmware: <= 8 bpp, fits the display
export function keepable(buf) {
    try {
        const info = decode(buf);
        if (info.bitDepth > 8 || info.width > W || info.height > H) return null;
        const fw = firmwareDecode(buf);
        return fw.ok ? info : null;
    } catch {
        return null;
    }
}

// files: [{ name: '0.bmp', data }]. Checks the set and returns its .tar.gz with sizes.
export function packSet(files) {
    const names = files.map((f) => f.name);
    if (new Set(names).size !== names.length) throw new Error('two images with one name');
    for (const d of '0123456789') if (!names.includes(d + '.bmp')) throw new Error(`no ${d}.bmp`);
    const gz = writeTarGz(files, 0);
    const back = readTarGz(gz);   // read it again as the clock's unpacker would see it
    if (back.length !== files.length || back.some((f, i) => !f.data.equals(files[i].data))) throw new Error('the archive does not read back');
    const unpacked = files.reduce((s, f) => s + f.data.length, 0);
    return { gz, unpacked, flash: files.reduce((s, f) => s + blocks(f.data.length), 0) };
}

// A preview strip: the images of a set side by side, as the clock draws them (RGB565), on dark grey
export function previewPng(files, pick = ['1', '2', 'colon', '3', '4', 'am']) {
    const images = pick.map((n) => files.find((f) => f.name === n + '.bmp')).filter(Boolean).map((f) => {
        const fw = firmwareDecode(f.data);
        return fw.ok ? fw : null;
    }).filter(Boolean);
    const gap = 6;
    const Wt = gap + images.length * (W + gap), Ht = H + 2 * gap;
    const out = new Uint8Array(Wt * Ht * 3).fill(30);
    images.forEach((im, k) => {
        const ox = gap + k * (W + gap), oy = gap;
        for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
            const d = ((oy + y) * Wt + ox + x) * 3;
            out[d] = out[d + 1] = out[d + 2] = 0;
        }
        const x0 = ox + Math.floor((W - im.width) / 2), y0 = oy + Math.floor((H - im.height) / 2);
        for (let y = 0; y < im.height; y++) for (let x = 0; x < im.width; x++) {
            const v = im.px[y * im.width + x], d = ((y0 + y) * Wt + x0 + x) * 3;
            out[d] = (v >> 11) << 3; out[d + 1] = ((v >> 5) & 63) << 2; out[d + 2] = (v & 31) << 3;
        }
    });
    return encodePng(Wt, Ht, out);
}

// A small fingerprint of how a set's digits look, to find the same face under another name:
// digits 0, 3 and 8, each averaged down to 9x16 cells, red, green and blue apart (so a red and a green
// version of one face are different faces)
export function fingerprint(files) {
    const fp = [];
    for (const n of ['0', '3', '8']) {
        const f = files.find((x) => x.name === n + '.bmp');
        let img;
        try { img = f && decode(f.data); } catch { img = null; }
        const cells = new Array(9 * 16 * 3).fill(0);
        if (img) {
            // centred in the display, as the clock draws it
            const ox = Math.floor((W - img.width) / 2), oy = Math.floor((H - img.height) / 2);
            for (let y = 0; y < img.height; y++) for (let x = 0; x < img.width; x++) {
                const X = ox + x, Y = oy + y;
                if (X < 0 || Y < 0 || X >= W || Y >= H) continue;
                const i = (y * img.width + x) * 3;
                const c = (Math.floor(Y / 15) * 9 + Math.floor(X / 15)) * 3;
                cells[c] += img.rgb[i] / 225; cells[c + 1] += img.rgb[i + 1] / 225; cells[c + 2] += img.rgb[i + 2] / 225;
            }
        }
        fp.push(...cells);
    }
    return fp;
}

// Digits 0, 3 and 8 at full size, placed on the display as the clock draws them: for a close comparison
export function closeLook(files) {
    return ['0', '3', '8'].map((n) => {
        const f = files.find((x) => x.name === n + '.bmp');
        const c = new Uint8Array(W * H * 3);
        let img;
        try { img = f && decode(f.data); } catch { img = null; }
        if (!img) return c;
        const ox = Math.floor((W - img.width) / 2), oy = Math.floor((H - img.height) / 2);
        for (let y = 0; y < img.height; y++) for (let x = 0; x < img.width; x++) {
            const X = ox + x, Y = oy + y;
            if (X < 0 || Y < 0 || X >= W || Y >= H) continue;
            for (let k = 0; k < 3; k++) c[(Y * W + X) * 3 + k] = img.rgb[(y * img.width + x) * 3 + k];
        }
        return c;
    });
}

// Share of pixels (0-1) that look clearly different (summed RGB difference over 60). Converting a face to
// 8 bpp changes ~0-1%; a different mesh or crop of the same digits changes 2% or more.
// The same artwork cropped differently lands a pixel or two away, so the best of small shifts counts.
export function closeDifference(a, b) {
    let best = 1;
    for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) {
        let strong = 0, n = 0;
        for (let i = 0; i < a.length; i++) {
            for (let y = 3; y < H - 3; y++) for (let x = 3; x < W - 3; x++, n++) {
                const p = (y * W + x) * 3, q = ((y + dy) * W + x + dx) * 3;
                if (Math.abs(a[i][p] - b[i][q]) + Math.abs(a[i][p + 1] - b[i][q + 1]) + Math.abs(a[i][p + 2] - b[i][q + 2]) > 60) strong++;
            }
        }
        best = Math.min(best, strong / n);
    }
    return best;
}

export function fingerprintDistance(a, b) {
    let s = 0;
    for (let i = 0; i < a.length; i++) s += Math.abs(a[i] - b[i]);
    return s / a.length;   // mean difference per cell and colour, 0-255
}

export { readTarGz };
