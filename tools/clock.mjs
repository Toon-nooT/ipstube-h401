// What has to be done with the clock itself while working on it. Its address is in CLOCK, or after --clock.
//   node clock.mjs state                        which firmware it has, and which face it shows
//   node clock.mjs upload firmware.bin          any file of the clock: firmware.bin, live.wasm.gz, films.bin.gz... It restarts, and this waits until that went well
//   node clock.mjs show aurora_live             until the next restart: it isn't saved
//   node clock.mjs measure 25 fair_live ...     shows each for so many seconds: frames a second, and whether it keeps answering
//   node clock.mjs log [20]                     the last lines of its log
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2), i = args.indexOf('--clock'), address = i < 0 ? process.env.CLOCK : args.splice(i, 2)[1], [what, ...rest] = args;
if (!address || !what) { console.error('CLOCK=<address> node clock.mjs state | upload <file> [name] | show <face> | measure <seconds> <face...> | log [lines]'); process.exit(1); }
const url = `http://${address}`, wait = (s) => new Promise((done) => setTimeout(done, s * 1000)), get = (p, seconds = 5, more = {}) => fetch(url + p, { signal: AbortSignal.timeout(seconds * 1000), ...more });
const state = async () => (await get('/update')).json(), show = (face) => get(`/api/faces/show?name=${encodeURIComponent(face)}`, 10, { method: 'POST' });

// Its frame rate comes over the web socket. Only that is looked at: there's more in there that isn't for a log.
const speed = () => new Promise((done) => {
    let is = '?'; const socket = new WebSocket(`ws://${address}/ws`), end = () => { socket.close(); done(is); };
    socket.onmessage = (e) => { try { is = JSON.parse(e.data)?.value?.live_speed ?? is; } catch { /* Not JSON */ } }; socket.onopen = () => socket.send('5:'); socket.onerror = () => {}; setTimeout(end, 4500);
});

if (what === 'state') console.log(await state(), 'shows', (await (await get('/api/faces', 10)).json()).showing);
else if (what === 'show') console.log((await show(rest[0])).status);
else if (what === 'log') console.log((await (await get('/diag/events.log', 30)).text()).trimEnd().split('\n').slice(-(rest[0] || 20)).join('\n'));
else if (what === 'upload') {
    const form = new FormData(), before = await state(); form.append('file', new Blob([fs.readFileSync(rest[0])]), rest[1] || path.basename(rest[0]));
    console.log((await get('/update', 300, { method: 'POST', headers: { 'X-Update': '1' }, body: form })).status, 'sent');
    await wait(25);
    for (let k = 0; k < 40; k++, await wait(5)) {
        const now = await state().catch(() => null);
        if (now && !now.trial) { console.log(now.failed ? 'It went back to the firmware it had:' : now.id === before.id ? 'It runs, with the firmware it had:' : 'It runs, with the new firmware:', now); process.exit(now.failed ? 1 : 0); }
    }
    console.log("It doesn't answer"); process.exit(1);
} else if (what === 'measure') for (const face of rest.slice(1)) {
    await show(face); await wait(6);
    let asked = 0, missed = 0, slowest = 0; const until = Date.now() + rest[0] * 1000;
    while (Date.now() < until) { const t = Date.now(); asked++; await get('/update', 4).then((r) => r.text()).catch(() => missed++); slowest = Math.max(slowest, Date.now() - t); await wait(1); }
    console.log(`${face}: ${await speed()}, ${missed} of ${asked} not answered, slowest ${slowest} ms`);
} else console.error(`${what}?`);
