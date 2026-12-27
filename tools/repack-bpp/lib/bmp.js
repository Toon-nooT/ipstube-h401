'use strict';
/*
 * BMP reading and writing for the clock's images.
 *
 * decode()          any BMP the clock accepts -> { width, height, bitDepth, rgb: Uint8Array (r,g,b per pixel, top row first) }
 * encodePalette()   indexed pixels + palette -> a 1/2/4/8 bpp BMP (BITMAPINFOHEADER, bottom-up, uncompressed)
 * firmwareDecode()  reads a BMP the way EleksTubeIPS v2.1.16 does (TFTs::LoadBMPImageIntoBuffer() and
 *                   LoadImageBytesIntoSprite(), palette paths) and returns RGB565 per pixel, so a written
 *                   file can be checked against what the clock will really draw
 */

function decode(buf) {
    if (buf.readUInt16LE(0) !== 0x4d42) throw new Error('not a BMP');
    const dataOffset = buf.readUInt32LE(10);
    const headerSize = buf.readUInt32LE(14);
    const width = buf.readInt32LE(18);
    const rawHeight = buf.readInt32LE(22);
    const height = Math.abs(rawHeight);
    const bitDepth = buf.readUInt16LE(28);
    const compression = buf.readUInt32LE(30);
    const rowSize = ((bitDepth * width + 31) >> 5) * 4;
    const rgb = new Uint8Array(width * height * 3);

    let palette = null;
    if (bitDepth <= 8) {
        let n = buf.readUInt32LE(46) || 1 << bitDepth;
        const palStart = 14 + headerSize + (compression === 3 ? 12 : compression === 6 ? 16 : 0);
        palette = [];
        for (let i = 0; i < n; i++) {
            const o = palStart + i * 4;
            palette.push([buf[o + 2], buf[o + 1], buf[o]]);
        }
    }
    let masks = null;
    if (bitDepth === 16 || bitDepth === 32) {
        masks = compression === 3 || compression === 6
            ? { r: buf.readUInt32LE(54), g: buf.readUInt32LE(58), b: buf.readUInt32LE(62) }
            : bitDepth === 16 ? { r: 0x7c00, g: 0x03e0, b: 0x001f } : { r: 0xff0000, g: 0xff00, b: 0xff };
    }
    const channel = (v, mask) => {
        if (!mask) return 0;
        let shift = 0;
        while (!((mask >>> shift) & 1)) shift++;
        const bits = (mask >>> shift).toString(2).length;
        return Math.round((((v & mask) >>> shift) * 255) / ((1 << bits) - 1));
    };

    for (let y = 0; y < height; y++) {
        const srcRow = rawHeight > 0 ? height - 1 - y : y;      // positive height = bottom-up
        const row = dataOffset + srcRow * rowSize;
        for (let x = 0; x < width; x++) {
            let r, g, b;
            if (bitDepth <= 8) {
                const bitPos = x * bitDepth;
                const byte = buf[row + (bitPos >> 3)];
                const idx = (byte >> (8 - bitDepth - (bitPos & 7))) & ((1 << bitDepth) - 1);
                [r, g, b] = palette[idx] || [0, 0, 0];
            } else if (bitDepth === 24) {
                const o = row + x * 3;
                [b, g, r] = [buf[o], buf[o + 1], buf[o + 2]];
            } else if (bitDepth === 16) {
                const v = buf.readUInt16LE(row + x * 2);
                [r, g, b] = [channel(v, masks.r), channel(v, masks.g), channel(v, masks.b)];
            } else if (bitDepth === 32) {
                const v = buf.readUInt32LE(row + x * 4);
                [r, g, b] = [channel(v, masks.r), channel(v, masks.g), channel(v, masks.b)];
            } else {
                throw new Error(`unsupported bit depth ${bitDepth}`);
            }
            const o = (y * width + x) * 3;
            rgb[o] = r;
            rgb[o + 1] = g;
            rgb[o + 2] = b;
        }
    }
    return { width, height, bitDepth, rgb, paletteSize: palette ? palette.length : 0 };
}

function encodePalette(width, height, indices, palette, bitDepth) {
    const rowSize = ((bitDepth * width + 31) >> 5) * 4;
    const palBytes = palette.length * 4;
    const dataOffset = 14 + 40 + palBytes;
    const buf = Buffer.alloc(dataOffset + rowSize * height, 0);
    buf.write('BM', 0, 'ascii');
    buf.writeUInt32LE(buf.length, 2);
    buf.writeUInt32LE(dataOffset, 10);
    buf.writeUInt32LE(40, 14);
    buf.writeInt32LE(width, 18);
    buf.writeInt32LE(height, 22);           // bottom-up, like the shipped sets
    buf.writeUInt16LE(1, 26);
    buf.writeUInt16LE(bitDepth, 28);
    buf.writeUInt32LE(0, 30);               // BI_RGB
    buf.writeUInt32LE(rowSize * height, 34);
    buf.writeInt32LE(2835, 38);
    buf.writeInt32LE(2835, 42);
    buf.writeUInt32LE(palette.length, 46);  // shorter than 2^bitDepth is fine, see firmwareDecode()
    buf.writeUInt32LE(palette.length, 50);
    palette.forEach(([r, g, b], i) => {
        const o = 54 + i * 4;
        buf[o] = b;
        buf[o + 1] = g;
        buf[o + 2] = r;
    });
    for (let y = 0; y < height; y++) {
        const row = dataOffset + (height - 1 - y) * rowSize;
        for (let x = 0; x < width; x++) {
            const idx = indices[y * width + x];
            const bitPos = x * bitDepth;
            buf[row + (bitPos >> 3)] |= idx << (8 - bitDepth - (bitPos & 7));
        }
    }
    return buf;
}

/** RGB565 of an 8-bit colour, the way the firmware packs a palette entry. */
const to565 = (r, g, b) => ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3);

/**
 * TFTs::LoadBMPImageIntoBuffer() + LoadImageBytesIntoSprite() for palette images, line for line where it
 * matters: header checks, palette position and length, row size, row order, nibble order.
 * Returns { ok, reason?, width, height, px: Uint16Array of RGB565, top row first }.
 */
function firmwareDecode(buf, TFT_WIDTH = 135, TFT_HEIGHT = 240) {
    let pos = 2;
    const read16 = () => { const v = buf.readUInt16LE(pos); pos += 2; return v; };
    const read32 = () => { const v = buf.readUInt32LE(pos); pos += 4; return v; };
    if (buf.readUInt16LE(0) !== 0x4d42) return { ok: false, reason: 'magic' };
    pos += 8;
    const bmpStart = read32();
    const headerSize = read32();
    const bmpWidth = buf.readInt32LE(pos); pos += 4;
    const bmpHeight = buf.readInt32LE(pos); pos += 4;
    if (bmpWidth <= 0 || bmpWidth > TFT_WIDTH || bmpHeight === 0 || Math.abs(bmpHeight) > TFT_HEIGHT) return { ok: false, reason: 'size' };
    if (read16() !== 1) return { ok: false, reason: 'planes' };
    const bitDepth = read16();
    if (![24, 16, 1, 4, 2, 8].includes(bitDepth)) return { ok: false, reason: 'bitDepth' };
    const compression = read32();
    const w = bmpWidth, h = Math.abs(bmpHeight);
    const rowSize = ((bitDepth * w + 31) >> 5) * 4;
    const reversed = bmpHeight > 0;
    const px = new Uint16Array(w * h);
    if (bitDepth === 24) {
        // LoadImageBytesIntoSprite() case 24, as written in v2.1.16: the 8-bit values go into
        // finalPixel = (r << 11) | (g << 5) | b without being reduced to 5/6/5 bits first.
        // Set FIXED_24 to see what a corrected loader would draw instead.
        for (let row = 0; row < h; row++) {
            const start = bmpStart + row * rowSize;
            if (start + rowSize > buf.length) return { ok: false, reason: 'short read' };
            const y = reversed ? h - 1 - row : row;
            for (let col = 0; col < w; col++) {
                const o = start + col * 3;
                let b = buf[o], g = buf[o + 1], r = buf[o + 2];
                if (firmwareDecode.FIXED_24) { r >>= 3; g >>= 2; b >>= 3; }
                px[y * w + col] = ((r << 11) | (g << 5) | b) & 0xffff;
            }
        }
        return { ok: true, width: w, height: h, px, note: firmwareDecode.FIXED_24 ? '24 bpp (fixed)' : '24 bpp as v2.1.16 draws it' };
    }
    if (bitDepth > 8) return { ok: false, reason: '16 bpp is not modelled here' };
    read32(); read32(); read32();
    let paletteSize = read32();
    if (paletteSize === 0) paletteSize = 1 << bitDepth;
    if (paletteSize > 1 << bitDepth) return { ok: false, reason: 'palette too long' };
    const palette = new Uint32Array(1 << bitDepth);     // calloc: unused entries are black
    pos = 14 + headerSize + (compression === 3 ? 12 : compression === 6 ? 16 : 0);
    for (let i = 0; i < paletteSize; i++) palette[i] = read32();

    for (let row = 0; row < h; row++) {
        const start = bmpStart + row * rowSize;
        if (start + rowSize > buf.length) return { ok: false, reason: 'short read' };
        let p = start;
        const y = reversed ? h - 1 - row : row;
        for (let col = 0; col < w; col++) {
            let c;
            switch (bitDepth) {
                case 8: c = palette[buf[p++]]; break;
                case 4: c = palette[(buf[p] >> ((col & 1) ? 0 : 4)) & 0x0f]; if (col & 1) p++; break;
                case 2: c = palette[(buf[p] >> ((3 - (col & 3)) << 1)) & 3]; if ((col & 3) === 3) p++; break;
                case 1: c = palette[(buf[p] >> (7 - (col & 7))) & 1]; if ((col & 7) === 7) p++; break;
            }
            const b = (c >> 3) & 0x1f, g = (c >> 10) & 0x3f, r = (c >> 19) & 0x1f;
            px[y * w + col] = (r << 11) | (g << 5) | b;
        }
    }
    return { ok: true, width: w, height: h, px };
}

module.exports = { decode, encodePalette, firmwareDecode, to565 };
