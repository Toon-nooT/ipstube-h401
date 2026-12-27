/*
 * The simulator's access to image sets. The reading itself is the firmware's own
 * firmware/web/src/facepack.js (served at /facepack.js), the same code the Files page's
 * thumbnails use, so the simulator and the clock's web UI can't disagree about a set.
 */
import '/facepack.js';

const FacePack = window.FacePack;
const cache = new Map();   // url -> Promise<Map<name, { url, width, height, bitDepth, bytes }>>

export function loadPack(url) {
    if (!cache.has(url)) {
        const p = FacePack.load(url).then((images) => {
            FacePack.forget(url);
            const out = new Map();
            for (const [name, e] of images) out.set(name, { ...e, url: URL.createObjectURL(e.blob) });
            return out;
        });
        p.catch(() => cache.delete(url));
        cache.set(url, p);
    }
    return cache.get(url);
}

export function forgetPack(url) {
    const p = cache.get(url);
    cache.delete(url);
    if (p) p.then((images) => images.forEach((img) => URL.revokeObjectURL(img.url)), () => {});
}

const imageCache = new Map();
export function imageOf(entry) {
    if (!imageCache.has(entry.url)) {
        imageCache.set(entry.url, new Promise((resolve, reject) => {
            const img = new Image();
            img.onload = () => resolve(img);
            img.onerror = () => reject(new Error('BMP not decodable'));
            img.src = entry.url;
        }));
    }
    return imageCache.get(entry.url);
}
