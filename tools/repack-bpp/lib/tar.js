'use strict';
// Minimal ustar reading and writing, enough for the clock's image sets (flat archives of small files).
const zlib = require('zlib');

function readTarGz(buffer) {
    const tar = zlib.gunzipSync(buffer);
    const files = [];
    const text = (from, len) => {
        let s = '';
        for (let i = from; i < from + len && tar[i]; i++) s += String.fromCharCode(tar[i]);
        return s;
    };
    for (let pos = 0; pos + 512 <= tar.length;) {
        const name = text(pos, 100);
        if (!name) break;
        const size = parseInt(text(pos + 124, 12).trim() || '0', 8);
        const type = String.fromCharCode(tar[pos + 156] || 48);
        const prefix = text(pos + 257, 6) === 'ustar' ? text(pos + 345, 155) : '';
        const full = (prefix ? prefix + '/' : '') + name;
        if (type === '0' || type === '\0') {
            files.push({ name: full.split('/').pop(), path: full, data: Buffer.from(tar.subarray(pos + 512, pos + 512 + size)) });
        }
        pos += 512 + Math.ceil(size / 512) * 512;
    }
    return files.filter((f) => !f.name.startsWith('._'));
}

function header(name, size, mtime) {
    const h = Buffer.alloc(512, 0);
    const put = (str, off, len) => h.write(str, off, Math.min(len, Buffer.byteLength(str)), 'ascii');
    const octal = (n, len) => n.toString(8).padStart(len - 1, '0') + '\0';
    put(name, 0, 100);
    put(octal(0o644, 8), 100, 8);
    put(octal(0, 8), 108, 8);
    put(octal(0, 8), 116, 8);
    put(octal(size, 12), 124, 12);
    put(octal(mtime, 12), 136, 12);
    h.fill(0x20, 148, 156);          // checksum counts as spaces while summing
    h[156] = 0x30;                   // '0': regular file
    put('ustar\0', 257, 6);
    put('00', 263, 2);
    let sum = 0;
    for (const b of h) sum += b;
    put(sum.toString(8).padStart(6, '0') + '\0 ', 148, 8);
    return h;
}

function writeTarGz(files, mtime = Math.floor(Date.now() / 1000)) {
    const parts = [];
    for (const f of files) {
        parts.push(header(f.name, f.data.length, mtime), f.data);
        const pad = (512 - (f.data.length % 512)) % 512;
        if (pad) parts.push(Buffer.alloc(pad, 0));
    }
    parts.push(Buffer.alloc(1024, 0));
    return zlib.gzipSync(Buffer.concat(parts), { level: 9 });
}

module.exports = { readTarGz, writeTarGz };
