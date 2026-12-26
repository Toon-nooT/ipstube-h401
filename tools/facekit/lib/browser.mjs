// A headless Edge (or Chrome) driven over the DevTools protocol, with a small web server in front of a
// folder, so pages can load images from it and draw on a canvas without tainting it.
// Needs Node 22+ (global WebSocket).
import { spawn } from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const BROWSERS = [
    process.env.FACEKIT_BROWSER,
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
    'C:/Program Files/Google/Chrome/Application/chrome.exe',
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/microsoft-edge',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
].filter(Boolean);

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.png': 'image/png',
    '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.bmp': 'image/bmp', '.gif': 'image/gif' };

// Serves everything under each of roots; the URL's first part names the root: /0/..., /1/...
function serve(roots) {
    const server = http.createServer((req, res) => {
        const parts = decodeURIComponent(new URL(req.url, 'http://x').pathname).split('/').filter(Boolean);
        if (parts.length === 1 && parts[0] === 'blank') {
            // A page on this origin, so canvases can read the images it serves
            res.writeHead(200, { 'Content-Type': 'text/html' }).end('<!DOCTYPE html><title>facekit</title>');
            return;
        }
        const root = roots[+parts.shift()];
        const file = root && path.resolve(root, ...parts);
        if (!file || !file.startsWith(path.resolve(root)) || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
            res.writeHead(404).end();
            return;
        }
        res.writeHead(200, { 'Content-Type': TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream' });
        fs.createReadStream(file).pipe(res);
    });
    return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve(server)));
}

export async function openBrowser(roots) {
    const exe = BROWSERS.find((b) => fs.existsSync(b));
    if (!exe) throw new Error('No Edge or Chrome found; set FACEKIT_BROWSER to its path');
    const server = await serve(roots);
    const base = `http://127.0.0.1:${server.address().port}`;
    const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'facekit-'));
    const port = 9400 + Math.floor(Math.random() * 500);
    const proc = spawn(exe, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
        `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, 'about:blank'], { stdio: 'ignore' });

    let targets;
    for (let i = 0; i < 80 && !targets; i++) {
        try { targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); } catch { await new Promise((r) => setTimeout(r, 250)); }
    }
    if (!targets) throw new Error('The browser did not start');
    const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl);
    await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
    let id = 0;
    const pending = new Map();
    const errors = [];
    ws.onmessage = (m) => {
        const d = JSON.parse(m.data);
        if (pending.has(d.id)) { pending.get(d.id)(d); pending.delete(d.id); }
        if (d.method === 'Runtime.exceptionThrown') errors.push(d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text);
    };
    const cmd = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
    await cmd('Runtime.enable');

    const page = {
        blank: `${base}/blank`,
        url: (root, rel) => `${base}/${root}/${rel.split(/[\\/]/).map(encodeURIComponent).join('/')}`,
        async goto(url) {
            await cmd('Page.enable');
            const loaded = new Promise((r) => {
                const prev = ws.onmessage;
                ws.onmessage = (m) => { prev(m); if (JSON.parse(m.data).method === 'Page.loadEventFired') { ws.onmessage = prev; r(); } };
            });
            await cmd('Page.navigate', { url });
            await loaded;
        },
        async eval(expression) {
            const d = await cmd('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
            if (d.result?.exceptionDetails) throw new Error(d.result.exceptionDetails.exception?.description || d.result.exceptionDetails.text);
            return d.result?.result?.value;
        },
        errors,
        async close() {
            // Ending the process that was started leaves its children running on Windows, so ask first
            await Promise.race([cmd('Browser.close'), new Promise((r) => setTimeout(r, 2000))]);
            ws.close();
            proc.kill();
            server.close();
            await new Promise((r) => setTimeout(r, 300));
            try { fs.rmSync(profile, { recursive: true, force: true }); } catch { /* Edge may still hold it */ }
        },
    };
    return page;
}

// RGB pixels from the page: the page function returns { w, h, b64 } with 3 bytes per pixel, top row first
export function toImage({ w, h, b64 }) {
    return { width: w, height: h, rgb: new Uint8Array(Buffer.from(b64, 'base64')) };
}

// Page-side helper, put on the page with page.eval(PAGE_HELPERS): canvas -> { w, h, b64 } of RGB on black
export const PAGE_HELPERS = `
window.rgbOf = (canvas) => {
    const d = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
    const out = new Uint8Array(canvas.width * canvas.height * 3);
    for (let i = 0, j = 0; i < d.length; i += 4, j += 3) {
        const a = d[i + 3] / 255;   // onto black, as the clock draws it
        out[j] = Math.round(d[i] * a); out[j + 1] = Math.round(d[i + 1] * a); out[j + 2] = Math.round(d[i + 2] * a);
    }
    let s = '';
    for (let i = 0; i < out.length; i += 0x8000) s += String.fromCharCode.apply(null, out.subarray(i, i + 0x8000));
    return { w: canvas.width, h: canvas.height, b64: btoa(s) };
};
`;
