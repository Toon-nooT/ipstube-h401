/*
 * The review page (review.mjs): all clock faces, a page at a time or one large, with a key to keep and a key to
 * reject. With ?screen it's only the six displays, and shows what the other window is looking at.
 */
import { LiveFace, liveName } from '/live.js';

const $ = (id) => document.getElementById(id), W = 135, H = 240;
let PAGE = 40;      // As many as fit in the window: Space keeps a page, so all of it has to be in sight
const SCREEN = new URLSearchParams(location.search).has('screen');
const channel = new BroadcastChannel('face-review');
const NAMES = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9'], MORE = ['colon', 'am', 'pm'];

// ---- Pictures of a set, kept for the last sixty ----
const packs = new Map();
function pack(face) {
    const url = `/faces/${face.file}?${face.sum}`;
    let p = packs.get(url);
    if (!p) {
        p = window.FacePack.load(url).then((images) => {
            window.FacePack.forget(url);
            return new Map([...images].filter(([, e]) => e.blob).map(([name, e]) => [name, URL.createObjectURL(e.blob)]));
        });
        p.catch(() => packs.delete(url));
    } else packs.delete(url);
    packs.set(url, p);
    if (packs.size > 60 + PAGE) {
        const [old, set] = packs.entries().next().value;
        packs.delete(old);
        set.then((images) => images.forEach((u) => URL.revokeObjectURL(u)), () => {});
    }
    return p;
}
const picture = (src) => new Promise((resolve, reject) => { const i = new Image(); i.onload = () => resolve(i); i.onerror = reject; i.src = src; });

// ---- The six displays ----
const tubes = [...Array(6)].map(() => { const c = document.createElement('canvas'); c.width = W; c.height = H; $('tubes').append(c); return c.getContext('2d'); });
let shown = null, running = 0;
async function show(face) {
    if (shown && face && shown.name === face.name && shown.sum === face.sum) return;
    shown = face;
    const mine = ++running;
    tubes.forEach((t) => t.clearRect(0, 0, W, H));
    if (!face) return;
    // A time that uses all digits soon, and has a change of all displays at the start
    const start = performance.now(), time = () => { const t = (19 * 3600 + 59 * 60 + 56 + Math.floor((performance.now() - start) / 1000)) % 86400, two = (n) => String(n).padStart(2, '0'); return two(Math.floor(t / 3600)) + two(Math.floor(t / 60) % 60) + two(t % 60); };
    let tick;
    if (face.live) {
        const [name, wasm] = await Promise.all([liveName('/faces/' + face.file), fetch('/live.wasm').then((r) => r.arrayBuffer())]);
        const live = await LiveFace.load(wasm, name);
        if (!live) throw new Error(`live.wasm has no style called ${name}: build it again`);
        tick = (now) => { [...time()].forEach((c, d) => live.set(d, c)); live.animate(now, (d, p) => tubes[d].putImageData(p, 0, 0)); };
    } else {
        const set = await pack(face), images = {};
        await Promise.all(NAMES.map(async (n) => { if (set.has(n)) images[n] = await picture(set.get(n)); }));
        let last = '      ';
        tick = () => {
            const now = time();
            [...now].forEach((c, d) => {
                if (c === last[d]) return;
                tubes[d].fillRect(0, 0, W, H);
                const i = images[c];
                if (i) tubes[d].drawImage(i, Math.round((W - i.width) / 2), Math.round((H - i.height) / 2));
            });
            last = now;
        };
    }
    const frame = (now) => { if (mine !== running) return; tick(now); requestAnimationFrame(frame); };
    requestAnimationFrame(frame);
}
const real = (on) => { $('tubes').classList.toggle('real', on); };

if (SCREEN) {
    document.body.classList.add('screen');
    document.title = 'Clock faces: second screen';
    $('grid').hidden = true;
    $('one').hidden = false;
    channel.onmessage = ({ data }) => { if ('face' in data) { real(data.real); show(data.face).catch(console.error); } };
    channel.postMessage({ hello: 1 });
    addEventListener('keydown', (e) => { if (e.key === 'F11' || e.ctrlKey || e.altKey || e.metaKey) return; e.preventDefault(); if (e.key === 'f') document.documentElement.requestFullscreen(); else channel.postMessage({ key: e.key }); });
    addEventListener('dblclick', () => document.documentElement.requestFullscreen());
} else main();

function main() {
    let faces = [], list = [], at = 0, single = false, actual = false, undoable = 0;
    const history = [];      // { at, was: [[face, verdict]] }
    const fail = (e) => { $('error').textContent = e ? e.message || String(e) : ''; };
    const post = async (url, body) => {
        const res = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }), data = await res.json();
        if (!res.ok) throw new Error(data.error);
        return data;
    };

    function take(state) {
        faces = state.faces;
        undoable = state.undo;
        const chosen = $('category').value, names = [...new Set(faces.map((f) => f.category))].sort();
        $('category').replaceChildren(new Option('All categories', ''), ...names.map((n) => new Option(n, n)));
        $('category').value = names.includes(chosen) ? chosen : '';
        choose();
    }

    // The list stays as it is while you judge, so nothing moves under your hands
    function choose() {
        const which = $('which').value, category = $('category').value, words = $('search').value.toLowerCase().split(/\s+/).filter(Boolean);
        list = faces.filter((f) => (which === 'all' || (which === 'new' ? !f.verdict : f.verdict === which)) && (!category || f.category === category) &&
            words.every((w) => f.name.includes(w) || f.tags.some((t) => t.includes(w))));
        at = 0;
        history.length = 0;
        draw(true);
    }

    const TILE = 206, GAP = 10, EDGE = 12;
    function fit() {
        const box = document.querySelector('main'), columns = Math.max(1, Math.floor((box.clientWidth - 2 * EDGE + GAP) / (TILE + GAP)));
        const wide = (box.clientWidth - 2 * EDGE - (columns - 1) * GAP) / columns, high = ((wide - 14 - 8) / 5) * 240 / 135 * 2 + 2 + 14 + 22;
        PAGE = columns * Math.max(1, Math.floor((box.clientHeight - 2 * EDGE + GAP) / (high + GAP)));
    }
    addEventListener('resize', () => draw());

    let drawn = '';
    const tiles = new Map();
    function draw(anew) {
        fail();
        fit();
        const count = (v) => faces.filter((f) => f.verdict === v).length, page = Math.floor(at / PAGE), pages = Math.ceil(list.length / PAGE);
        $('count').textContent = `${list.length ? (single ? `${at + 1} of ${list.length}` : `page ${page + 1} of ${pages}`) + ' · ' : ''}${count('')} to go, ${count('keep')} kept, ${count('reject')} rejected`;
        $('remove').textContent = `Take out the rejected (${count('reject')})`;
        $('remove').disabled = !count('reject');
        $('undo').hidden = !undoable;
        $('view').textContent = single ? 'Overview' : 'One at a time';
        $('none').hidden = list.length > 0;
        $('grid').hidden = single || !list.length;
        $('one').hidden = !single || !list.length;
        const face = list[at] || null;
        channel.postMessage({ face, real: actual });
        const keys = single
            ? [['K', 'keep', 'k', 'keep'], ['X', 'reject', 'x', 'reject'], ['←', 'back', 'ArrowLeft'], ['→', 'skip', 'ArrowRight'], ['U', 'no verdict', 'u'], ['Z', actual ? 'large' : 'about real size', 'z'], ['Ctrl Z', 'undo', 'undo'], ['G', 'overview', 'g']]
            : [['X or click', 'reject', 'x', 'reject'], ['Space', 'keep the rest of this page, next page', ' ', 'keep'], ['Enter', 'look at it large', 'Enter'], ['K', 'keep', 'k'], ['U', 'no verdict', 'u'], ['PgUp', 'page back', 'PageUp'], ['PgDn', 'page on', 'PageDown'], ['Ctrl Z', 'undo', 'undo']];
        $('keys').replaceChildren(...keys.map(([k, text, key, cls]) => { const b = document.createElement('button'), i = document.createElement('kbd'); i.textContent = k; b.append(i, text); if (cls) b.className = cls; b.tabIndex = -1; b.onclick = () => { b.blur(); press(key); }; return b; }));
        if (single) {
            if (!face) return show(null);
            const small = document.createElement('small');
            small.textContent = `  ${face.category} · ${face.tags.join(', ')}`;
            $('title').replaceChildren(face.name, small);
            $('title').dataset.verdict = face.verdict;
            show(face).catch(fail);
            pack(face).then((set) => { if (list[at] === face) $('strip').replaceChildren(...[...NAMES, ...MORE].filter((n) => set.has(n)).map((n) => { const i = new Image(); i.src = set.get(n); i.alt = n; return i; })); }).catch(fail);
            for (const next of list.slice(at + 1, at + 3)) pack(next).catch(() => {});
            return;
        }
        show(null);
        const key = `${page} ${PAGE} ${list.length}`;
        if (anew || drawn !== key) {
            drawn = key;
            tiles.clear();
            $('grid').replaceChildren(...list.slice(page * PAGE, (page + 1) * PAGE).map((f, i) => tile(f, page * PAGE + i)));
            $('grid').parentElement.scrollTop = 0;
            setTimeout(() => list.slice((page + 1) * PAGE, (page + 1) * PAGE + 20).forEach((f) => pack(f).catch(() => {})), 1500);
        }
        for (const [f, el] of tiles) { el.dataset.verdict = f.verdict; el.classList.toggle('at', f === face); }
        tiles.get(face)?.scrollIntoView({ block: 'nearest' });
    }

    function tile(face, i) {
        const el = document.createElement('div'), ten = document.createElement('div'), name = document.createElement('div');
        el.className = 'tile'; ten.className = 'ten'; name.className = 'name';
        name.textContent = face.name + (face.live ? ' (live: Enter to see it move)' : '');
        el.title = `${face.name}\n${face.category}`;
        el.append(ten, name);
        el.onclick = () => { at = i; judge([face], face.verdict === 'reject' ? '' : 'reject'); };
        pack(face).then((set) => ten.append(...NAMES.map((n) => { const p = new Image(); p.src = set.get(n) || ''; p.alt = ''; return p; }))).catch(() => { ten.textContent = "can't be read"; });
        tiles.set(face, el);
        return el;
    }

    let saving = Promise.resolve();      // One after the other, so the last one counts
    function set(changes) {
        for (const [f, v] of changes) f.verdict = v;
        for (const verdict of new Set(changes.map((c) => c[1]))) {
            const names = changes.filter((c) => c[1] === verdict).map(([f]) => f.name);
            saving = saving.then(() => post('/api/verdict', { names, verdict })).catch((e) => fail(new Error(`Not saved: ${e.message}`)));
        }
    }
    function judge(which, verdict, to = at) {
        const change = which.filter((f) => f.verdict !== verdict);
        history.push({ at, was: change.map((f) => [f, f.verdict]) });
        set(change.map((f) => [f, verdict]));
        at = Math.min(Math.max(to, 0), Math.max(list.length - 1, 0));
        draw();
    }

    function press(key) {
        const face = list[at], columns = Math.max(1, getComputedStyle($('grid')).gridTemplateColumns.split(' ').length), page = Math.floor(at / PAGE);
        const go = (to) => { at = Math.min(Math.max(to, 0), Math.max(list.length - 1, 0)); draw(); };
        if (key === 'undo') {
            const last = history.pop();
            if (last) { at = last.at; set(last.was); draw(); }
            return true;
        }
        if (!face) return false;
        switch (key.length === 1 ? key.toLowerCase() : key) {
            case 'x': case 'Delete': judge([face], 'reject', at + 1); break;
            case 'k': judge([face], 'keep', at + 1); break;
            case 'u': judge([face], ''); break;
            case ' ':
                if (single) judge([face], 'keep', at + 1);
                else judge(list.slice(page * PAGE, (page + 1) * PAGE).filter((f) => !f.verdict), 'keep', (page + 1) * PAGE);
                break;
            case 'Enter': case 'g': single = key === 'Enter' ? true : !single; draw(); break;
            case 'Escape': single = false; draw(); break;
            case 'z': actual = !actual; real(actual); draw(); break;
            case 'ArrowLeft': go(at - 1); break;
            case 'ArrowRight': go(at + 1); break;
            case 'ArrowUp': go(single ? at - 1 : at - columns); break;
            case 'ArrowDown': go(single ? at + 1 : at + columns); break;
            case 'PageUp': go((page - 1) * PAGE); break;
            case 'PageDown': go((page + 1) * PAGE); break;
            default: return false;
        }
        return true;
    }
    addEventListener('keydown', (e) => {
        if (e.target.closest('input, select') || (e.target.closest('button') && (e.key === ' ' || e.key === 'Enter'))) return;
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); press('undo'); return; }
        if (!e.ctrlKey && !e.metaKey && !e.altKey && !(e.repeat && /^[xk u]$/i.test(e.key)) && press(e.key)) e.preventDefault();
    });
    channel.onmessage = ({ data }) => { if (data.hello) draw(); if (data.key) press(data.key); };

    $('which').onchange = $('category').onchange = (e) => { e.target.blur(); choose(); };
    $('search').oninput = choose;
    $('view').onclick = (e) => { e.target.blur(); press('g'); };
    $('screen').onclick = (e) => { e.target.blur(); if (!single) { single = true; } window.open('/?screen', 'face-review-screen', 'width=1100,height=420'); draw(); };
    const big = (url, question) => async (e) => {
        e.target.blur();
        if (!confirm(question())) return;
        $('count').textContent = 'Working...';
        try { await saving; take(await post(url, { sure: true })); } catch (err) { draw(); fail(err); }
    };
    $('remove').onclick = big('/api/remove', () => `Take ${faces.filter((f) => f.verdict === 'reject').length} rejected faces out of the collection?\n\nTheir files go to the folder rejected-faces, and the readme, the catalogue and the checksums are updated.`);
    $('undo').onclick = big('/api/undo', () => `Put the ${undoable} faces of the last removal back?`);

    fetch('/api/state').then((r) => r.json()).then(take).catch(fail);
}
