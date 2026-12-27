#!/usr/bin/env node
/*
 * Look at every clock face and reject the bad ones: node review.mjs [--port 8100]
 * Only this computer can open it, as it can take faces out of the collection.
 */
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import express from 'express';
import { Review } from './lib/face-review.mjs';

const here = path.dirname(fileURLToPath(import.meta.url)), project = path.join(here, '..');
const opt = (name, def) => { const i = process.argv.indexOf('--' + name); return i > 0 ? process.argv[i + 1] : def; };
const PORT = +opt('port', 8100), root = path.resolve(opt('faces', path.join(project, 'clock-faces')));
if (!fs.existsSync(path.join(root, '8bit'))) console.warn("clock-faces/8bit isn't there (it's too large for the repository), so you see the faces at 4 bits per pixel");
console.log('Reading the collection...');
const review = new Review({ root, bin: path.join(root, '..', 'rejected-faces'), file: path.join(root, 'review.json'), readmes: root === path.join(project, 'clock-faces') ? [path.join(project, 'README.md')] : [] });

const app = express();
app.use((req, res, next) => /^(localhost|127\.0\.0\.1)(:\d+)?$/.test(req.headers.host || '') ? next() : res.sendStatus(403));
const answer = (f) => (req, res) => {
    try { res.json({ done: f(req.body || {}), ...review.state() }); } catch (e) { console.error(e); res.status(500).json({ error: e.message }); }
};
app.get('/api/state', answer(() => { review.refresh(); return 0; }));      // Faces made since show up when the page is loaded again
app.post('/api/verdict', express.json(), (req, res) => {
    try { review.set(req.body.names, req.body.verdict); res.json({}); } catch (e) { res.status(400).json({ error: e.message }); }
});
app.post('/api/remove', express.json(), answer((b) => { if (!b.sure) throw new Error('not confirmed'); return review.remove(); }));
app.post('/api/undo', express.json(), answer((b) => { if (!b.sure) throw new Error('not confirmed'); return review.undo(); }));
app.use('/faces', express.static(root, { index: false }));
app.get('/facepack.js', (req, res) => res.sendFile(path.join(project, 'firmware', 'web', 'src', 'facepack.js')));
app.get('/', (req, res) => res.sendFile(path.join(here, 'public', 'review.html')));
app.use(express.static(path.join(here, 'public')));
app.listen(PORT, '127.0.0.1', () => console.log(`${review.faces.length} faces to look at on http://127.0.0.1:${PORT}/`));
