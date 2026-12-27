/*
 * Live clock faces: the firmware's own LiveClock.cpp, compiled to live.wasm by
 * live/build.mjs, so what moves here is what moves on the clock.
 */
const FRAME_MS = 40, W = 135, H = 240;
const GLYPHS = { colon: ':', space: ' ', am: 'a', pm: 'p' };

// What the face's live.txt says, if it has one: checkLiveFace()
export async function liveName(url) {
    const res = await fetch(url, { cache: 'no-cache' });
    if (!res.ok) return '';
    const tar = new Uint8Array(await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    const text = (from, len) => new TextDecoder().decode(tar.subarray(from, from + len)).split('\0')[0];
    for (let pos = 0; pos + 512 <= tar.length && tar[pos];) {
        const size = parseInt(text(pos + 124, 12).trim() || '0', 8);
        if (text(pos, 100).split('/').pop() === 'live.txt') return text(pos + 512, size).split('\n')[0].trim();
        pos += 512 + Math.ceil(size / 512) * 512;
    }
    return '';
}

export class LiveFace {
    // Null if the firmware has no style with this name
    static async load(source, name, seed = Date.now()) {
        const { instance } = await WebAssembly.instantiate(source, {});
        const wasm = instance.exports;
        if (wasm._initialize) wasm._initialize();
        const bytes = new TextEncoder().encode(name.slice(0, 31) + '\0');
        new Uint8Array(wasm.memory.buffer, wasm.name(), bytes.length).set(bytes);
        const style = wasm.style_of();
        return style < 0 ? null : new LiveFace(wasm, style, seed);
    }

    constructor(wasm, style, seed) {
        this.wasm = wasm;
        wasm.begin(style, seed >>> 0);
        this.is24 = !!wasm.is_24(style);
        const text = new Uint8Array(wasm.memory.buffer, wasm.slider_of(style), 40);
        this.slider = new TextDecoder().decode(text.slice(0, text.indexOf(0)));   // What the face's own slider is for
        this.half = 0;
        this.at = 0;
        this.color = '';
        this.sent = 0;   // Bytes the last frame would send to the displays
    }

    // name: an image name such as '5' or 'colon', or null for a display that shows something else. d: from the left
    set(d, name) {
        this.wasm.set_glyph(d, name === null ? 0 : (GLYPHS[name] || (/^[0-9]$/.test(name) ? name : ' ')).charCodeAt(0));
    }

    setColor(color) {
        const key = String(color || '');
        if (key === this.color) return;
        this.color = key;
        this.wasm.set_color(color ? color[0] : 0, color ? color[1] : 0);
    }

    // In percent: 25-200, and the face's own slider, 0-100. See LiveClock::setSpeed() and setClarity().
    setLook(speed = 100, readability = 0) {
        this.wasm.set_look(speed, readability);
    }

    // One frame, as TFTs::animateLiveFace(): half of the displays. show(d, ImageData) for each.
    frame(show) {
        this.wasm.step();
        this.half ^= 1;
        this.sent = 0;
        for (let d = this.half; d < 6; d += 2) {
            const bytes = this.wasm.render(d, H);
            this.sent += bytes;
            if (bytes && show) show(d, this.picture(d));
        }
    }

    // Frames that are due at now (ms), not catching up after a break
    animate(now, show) {
        if (now - this.at < FRAME_MS) return;
        this.at = now - this.at > 5 * FRAME_MS ? now : this.at + FRAME_MS;
        this.frame(show);
    }

    picture(d) {
        const p = new Uint8Array(this.wasm.memory.buffer, this.wasm.picture(d), W * H * 2);
        const rgba = new Uint8ClampedArray(W * H * 4);
        for (let i = 0; i < W * H; i++) {
            const v = p[i * 2] << 8 | p[i * 2 + 1];
            rgba[i * 4] = (v >> 11) * 255 / 31; rgba[i * 4 + 1] = (v >> 5 & 63) * 255 / 63; rgba[i * 4 + 2] = (v & 31) * 255 / 31; rgba[i * 4 + 3] = 255;
        }
        return typeof ImageData === 'undefined' ? rgba : new ImageData(rgba, W, H);
    }
}
