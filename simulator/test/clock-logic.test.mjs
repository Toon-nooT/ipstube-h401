// Pins the display and button behaviour of EleksTubeIPS v2.1.16 (IPSClock::loop(), onButtonEvent()).
// When a fork feature changes that behaviour on purpose, change the expectation here in the same commit.
import test from 'node:test';
import assert from 'node:assert/strict';
import { ClockLogic, TIME, DATE, WEATHER, SLIDE_SHOW, SIX, FOUR, FOUR_WITH_WEATHER, EURO, USA, ISO, BLANK, DIM, MATRIX, hsvToRgb } from '../public/clock-logic.js';
import { localTime, parseTZ } from '../public/tz.js';

const defaults = () => ({
    time_or_date: TIME, date_format: USA, hour_format: true, four_digit_display: FOUR_WITH_WEATHER,
    leading_zero: true, display_on: 0, display_off: 24, dimming: MATRIX, brightness_config: 255,
    display_cycle: 0, screen_saver: 1, screen_saver_delay: 20, weather_token: '', custom_data: '',
});
const tm = (h, m, s, extra = {}) => ({ tm_hour: h, tm_min: m, tm_sec: s, tm_mday: 21, tm_mon: 12, tm_year: 26, ...extra });
// left to right, as on the clock
const shown = (frame) => [5, 4, 3, 2, 1, 0].map((i) => frame.tubes[i] && frame.tubes[i].name).join(' ');

test('six digits, 24 hour', () => {
    const c = { ...defaults(), four_digit_display: SIX, hour_format: false };
    assert.equal(shown(new ClockLogic(c).frame(0, tm(9, 5, 7))), '0 9 0 5 0 7');
});

test('12 hour without leading zero', () => {
    const c = { ...defaults(), four_digit_display: SIX, leading_zero: false };
    assert.equal(shown(new ClockLogic(c).frame(0, tm(21, 5, 7))), 'space 9 0 5 0 7');
    assert.equal(shown(new ClockLogic(c).frame(0, tm(0, 0, 0))), '1 2 0 0 0 0');
    assert.equal(shown(new ClockLogic(c).frame(0, tm(12, 0, 0))), '1 2 0 0 0 0');
});

test('four digits: blinking colon, am/pm, weather on the right', () => {
    const c = { ...defaults(), four_digit_display: FOUR };
    assert.equal(shown(new ClockLogic(c).frame(0, tm(13, 45, 1))), '0 1 colon 4 5 pm');
    assert.equal(shown(new ClockLogic(c).frame(0, tm(13, 45, 2))), '0 1 space 4 5 pm');
    const w = new ClockLogic(defaults()).frame(0, tm(13, 45, 1));
    assert.equal(w.tubes[0].set, 'weather');
});

test('date formats', () => {
    const at = tm(10, 0, 0, { tm_mday: 3, tm_mon: 12, tm_year: 26 });
    assert.equal(shown(new ClockLogic({ ...defaults(), time_or_date: DATE, date_format: EURO }).frame(0, at)), '0 3 1 2 2 6');
    assert.equal(shown(new ClockLogic({ ...defaults(), time_or_date: DATE, date_format: USA }).frame(0, at)), '1 2 0 3 2 6');
    assert.equal(shown(new ClockLogic({ ...defaults(), time_or_date: DATE, date_format: ISO }).frame(0, at)), '2 6 1 2 0 3');
});

test('slide show starts with 5 4 3 2 1 0 from the left', () => {
    const f = new ClockLogic({ ...defaults(), time_or_date: SLIDE_SHOW }, () => 0).frame(0, tm(1, 1, 1));
    assert.equal(shown(f), '5 4 3 2 1 0');
    assert.equal(f.tubes[0].set, 'slides');
});

test('custom data overrides the time', () => {
    const f = new ClockLogic({ ...defaults(), custom_data: '12:3a' }).frame(0, tm(1, 1, 1));
    assert.equal(shown(f), '1 2 colon 3 am space');
});

test('schedule: off window, and matrix/dim/blank while off', () => {
    const c = { ...defaults(), display_on: 7, display_off: 22 };
    const l = new ClockLogic(c);
    assert.equal(l.clockOn(0, tm(6, 59, 0)), false);
    assert.equal(l.clockOn(0, tm(7, 0, 0)), true);
    assert.equal(l.frame(0, tm(23, 0, 0)).mode, 'matrix');
    assert.equal(new ClockLogic({ ...c, dimming: BLANK }).frame(0, tm(23, 0, 0)).mode, 'off');
    const dim = new ClockLogic({ ...c, dimming: DIM, brightness_config: 200 }).frame(0, tm(23, 0, 0));
    assert.equal(dim.mode, 'digits');
    assert.equal(dim.brightness, 33);
    // wrapping window: on at 22, off at 6
    assert.equal(new ClockLogic({ ...c, display_on: 22, display_off: 6 }).clockOn(0, tm(23, 0, 0)), true);
});

test('button: click cycles the mode, wake press does nothing else', () => {
    const c = defaults();
    const l = new ClockLogic(c);
    l.resetScreenSaver(0);
    assert.deepEqual(l.button('click', 1000, tm(12, 0, 0)), [['time_or_date', DATE]]);
    c.time_or_date = SLIDE_SHOW;
    assert.deepEqual(l.button('click', 2000, tm(12, 0, 0)), [['time_or_date', TIME]]);
    // after 21 idle minutes the screen saver runs; the first press only wakes it
    const later = 2000 + 21 * 60000;
    assert.equal(l.frame(later, tm(12, 21, 0)).mode, 'matrix');
    assert.deepEqual(l.button('click', later, tm(12, 21, 0)), []);
    assert.equal(l.frame(later + 10, tm(12, 21, 0)).mode, 'digits');
});

test('button: long press overrides until the next schedule change', () => {
    const c = { ...defaults(), display_on: 7, display_off: 22 };
    const l = new ClockLogic(c);
    l.resetScreenSaver(0);
    assert.deepEqual(l.button('long', 100, tm(12, 0, 0)), []);
    assert.equal(l.clockOn(200, tm(12, 0, 0)), false);           // forced off
    assert.equal(l.clockOn(300, tm(23, 0, 0)), false);           // schedule went off too: override ends
    assert.equal(l.clockOn(400, tm(8, 0, 0)), true);             // and the schedule rules again
});

test('button: a press while off shows the clock for 10 s', () => {
    const c = { ...defaults(), display_on: 7, display_off: 22, dimming: BLANK, screen_saver_delay: 0 };
    const l = new ClockLogic(c);
    assert.deepEqual(l.button('click', 1000, tm(23, 0, 0)), []);
    assert.equal(l.clockOn(5000, tm(23, 0, 0)), true);
    assert.equal(l.clockOn(11001, tm(23, 0, 0)), false);
});

test('display cycle skips the weather without an API key', () => {
    const c = { ...defaults(), display_cycle: 5 };
    const l = new ClockLogic(c);
    l.displayChanged(0);
    assert.equal(l.cycle(4000), null);
    assert.deepEqual(l.cycle(5000), ['time_or_date', DATE]);
    c.time_or_date = DATE;
    assert.deepEqual(l.cycle(10000), ['time_or_date', TIME]);
    c.weather_token = 'x';
    assert.deepEqual(l.cycle(15000), ['time_or_date', WEATHER]);
});

test('hsv2rgb565 colours', () => {
    assert.equal(hsvToRgb(0, 255, 255), 'rgb(248, 0, 0)');
    assert.equal(hsvToRgb(85, 255, 255), 'rgb(0, 252, 0)');
});

test('POSIX time zones', () => {
    // 2026-07-01 12:00 UTC: New York is on EDT (UTC-4), Brussels on CEST (UTC+2)
    const july = Date.UTC(2026, 6, 1, 12, 0, 0);
    assert.equal(localTime(july, 'EST5EDT,M3.2.0,M11.1.0').tm_hour, 8);
    assert.equal(localTime(july, 'CET-1CEST,M3.5.0,M10.5.0/3').tm_hour, 14);
    const jan = Date.UTC(2026, 0, 15, 12, 0, 0);
    assert.equal(localTime(jan, 'CET-1CEST,M3.5.0,M10.5.0/3').tm_hour, 13);
    assert.equal(localTime(jan, 'IST-5:30').tm_min, 30);
    // the switch to CEST on 2026-03-29 at 01:00 UTC
    assert.equal(localTime(Date.UTC(2026, 2, 29, 0, 59), 'CET-1CEST,M3.5.0,M10.5.0/3').tm_hour, 1);
    assert.equal(localTime(Date.UTC(2026, 2, 29, 1, 0), 'CET-1CEST,M3.5.0,M10.5.0/3').tm_hour, 3);
    assert.equal(parseTZ('garbage'), null);
    // conventions of the clock's TimeSync: month 1-12, two-digit year
    const t = localTime(Date.UTC(2026, 11, 21, 12), 'UTC0');
    assert.deepEqual([t.tm_mon, t.tm_year, t.tm_mday], [12, 26, 21]);
});

// Fork feature: button_click and button_hold (main.cpp doButtonAction(), docs/features/button.md)
test('button_click: next face in name order, going round', () => {
    const c = { ...defaults(), button_click: 1, clock_face: 'original' };
    const l = new ClockLogic(c);
    l.resetScreenSaver(0);
    const faces = ['ribbon_blue', 'flip_clock', 'original', 'neon', 'divergence'];
    assert.deepEqual(l.button('click', 1000, tm(12, 0, 0), faces), [['clock_face', 'ribbon_blue']]);
    c.clock_face = 'ribbon_blue';
    assert.deepEqual(l.button('click', 2000, tm(12, 0, 0), faces), [['clock_face', 'divergence']]);
    c.clock_face = 'original';
    assert.deepEqual(l.button('click', 3000, tm(12, 0, 0), ['original']), []);   // nothing else to go to
});

test('button_click: brightness steps down, then back to full', () => {
    const c = { ...defaults(), button_click: 2, brightness_config: 255 };
    const l = new ClockLogic(c);
    l.resetScreenSaver(0);
    const seen = [];
    for (let i = 0; i < 5; i++) {
        const [[, b]] = l.button('click', 1000 + i, tm(12, 0, 0));
        seen.push(b);
        c.brightness_config = b;
    }
    assert.deepEqual(seen, [160, 80, 30, 255, 160]);
    c.brightness_config = 100;                                    // set on the web page in between
    assert.deepEqual(l.button('click', 2000, tm(12, 0, 0)), [['brightness_config', 80]]);
});

test('button_click: screen saver starts, and the next press only wakes it', () => {
    const c = { ...defaults(), button_click: 3 };
    const l = new ClockLogic(c);
    l.resetScreenSaver(0);
    assert.deepEqual(l.button('click', 1000, tm(12, 0, 0)), []);
    assert.equal(l.frame(1010, tm(12, 0, 0)).mode, 'matrix');
    assert.deepEqual(l.button('click', 2000, tm(12, 0, 0)), []);
    assert.equal(l.frame(2010, tm(12, 0, 0)).mode, 'digits');
});

test('button_hold: hold does its action, long press is still on/off, off by default', () => {
    const c = { ...defaults(), display_on: 7, display_off: 22, button_hold: 1 + 1 };   // hold: next face
    const l = new ClockLogic(c);
    l.resetScreenSaver(0);
    assert.deepEqual(l.button('hold', 1000, tm(12, 0, 0), ['a', 'b']), [['clock_face', 'a']]);
    assert.deepEqual(l.button('long', 2000, tm(12, 0, 0)), []);
    assert.equal(l.clockOn(2100, tm(12, 0, 0)), false);
    c.button_hold = 0;
    const l2 = new ClockLogic(c);
    l2.resetScreenSaver(0);
    assert.deepEqual(l2.button('hold', 1000, tm(12, 0, 0), ['a']), []);
});

test('face_cycle: the face for the period, in name order; a face chosen by hand stays until the next period', () => {
    const c = { ...defaults(), face_cycle: 60, clock_face: 'b' };
    const l = new ClockLogic(c);
    const faces = ['c', 'a', 'b'];                                // as LittleFS lists them: in no order
    const hour = 3600;
    assert.equal(l.rotateFaces(4 * hour + 10, faces), null);     // period 4: 'b', already shown
    c.clock_face = 'c';                                           // chosen by hand
    assert.equal(l.rotateFaces(4 * hour + 900, faces), null);    // stays for the rest of the period
    assert.equal(l.rotateFaces(5 * hour, faces), null);          // period 5: 'c', already shown
    assert.deepEqual(l.rotateFaces(6 * hour, faces), ['clock_face', 'a']);
    c.face_cycle = 0;
    assert.equal(l.rotateFaces(7 * hour, faces), null);
    c.face_cycle = 60;
    c.clock_face = 'a';
    assert.deepEqual(l.rotateFaces(7 * hour, faces), ['clock_face', 'b']);   // turned on again: straight away
    assert.equal(l.rotateFaces(8 * hour, []), null);                         // no faces (yet): nothing
});

test('screen_saver 2: snow on firmware that has it, the matrix on firmware that doesn\'t', () => {
    const c = { ...defaults(), screen_saver: 2 };
    const l = new ClockLogic(c);
    l.resetScreenSaver(0);
    l.startScreenSaver();
    assert.equal(l.frame(1000, tm(12, 0, 0)).mode, 'matrix');     // ScreenSaver's switch: default
    l.hasSnow = true;
    assert.equal(l.frame(1000, tm(12, 0, 0)).mode, 'snow');
});

test('a live face for 24 hours shows them, whatever the setting is (the terminal)', () => {
    const l = new ClockLogic({ ...defaults(), four_digit_display: SIX });
    assert.equal(shown(l.frame(0, tm(19, 5, 6))), '0 7 0 5 0 6');
    l.live24 = true;
    assert.equal(shown(l.frame(0, tm(19, 5, 6))), '1 9 0 5 0 6');
});

test('rotation: all faces, only pictures or only live ones, whichever is on now', () => {
    const live = ['aurora_live', 'cat_live'], faces = ['neon', 'zebra', 'cat_live'];     // One was uploaded too
    const seen = (kind, now) => { const l = new ClockLogic({ clock_face: now, face_cycle: 1, face_kind: kind, display_on: 0, display_off: 0 }); return [...new Set(Array.from({ length: 8 }, (_, i) => l.rotateFaces(i * 60, faces, live)?.[1]).filter(Boolean))].sort(); };
    assert.deepEqual(seen(0, 'x'), ['aurora_live', 'cat_live', 'neon', 'zebra']);
    assert.deepEqual(seen(1, 'cat_live'), ['neon', 'zebra']);
    assert.deepEqual(seen(2, 'neon'), ['aurora_live', 'cat_live']);
});

test('rotation: faces without a tick are left out, in either order, and with none left the face stays', () => {
    const live = ['aurora_live'], faces = ['neon', 'pumpkin', 'zebra'], left = { pumpkin: false, aurora_live: false };
    for (const face_order of [0, 1]) {
        const l = new ClockLogic({ ...defaults(), clock_face: 'pumpkin', face_cycle: 1, face_order });
        assert.deepEqual([...new Set(Array.from({ length: 12 }, (_, i) => l.rotateFaces(i * 60, faces, live, left)?.[1]))].sort(), ['neon', 'zebra']);
    }
    const l = new ClockLogic({ ...defaults(), clock_face: 'x', face_cycle: 1, face_kind: 2 });
    assert.equal(l.rotateFaces(60, faces, live, left), null);
});

test('rotation in random order: a picture and a live face take turns, and all of each kind come before any comes back', () => {
    const live = Array.from({ length: 83 }, (_, i) => `l${i}_live`), pictures = Array.from({ length: 20 }, (_, i) => `p${i}`);
    const c = { ...defaults(), clock_face: 'x', face_cycle: 1, face_order: 1 }, l = new ClockLogic(c);
    const seen = Array.from({ length: 2 * 83 * 20 }, (_, i) => l.rotateFaces(i * 60, pictures, live)[1]);
    seen.forEach((f, i) => assert.equal(f.endsWith('_live'), i % 2 === 1));
    for (const [kind, all] of [[0, pictures], [1, live]]) {
        const own = seen.filter((_, i) => i % 2 === kind);
        for (let at = 0; at < own.length; at += all.length) assert.equal(new Set(own.slice(at, at + all.length)).size, all.length);
        own.forEach((f, i) => assert.notEqual(f, own[i + 1]));
    }
});

test('rotation: Next goes on to the next face, and the schedule goes on from there', () => {
    const l = new ClockLogic({ ...defaults(), clock_face: 'x', face_cycle: 60 }), faces = ['a', 'b', 'c', 'd'], hour = 3600;
    assert.equal(l.rotateFaces(4 * hour, faces)[1], 'a');
    l.skipTurn();
    assert.equal(l.rotateFaces(4 * hour + 60, faces)[1], 'b');
    assert.equal(l.rotateFaces(4 * hour + 120, faces), null);
    assert.equal(l.rotateFaces(5 * hour, faces)[1], 'c');
});

test('faces in random order: each of them once a round, and never the same one twice in a row', async () => {
    const { shuffled } = await import('../public/clock-logic.js');
    for (const n of [3, 4, 7, 30, 250]) {
        let before = -1, orders = new Set();
        for (let round = 0; round < 60; round++) {
            const order = Array.from({ length: n }, (_, i) => shuffled(round, i, n));
            assert.deepEqual([...order].sort((a, b) => a - b), [...Array(n).keys()]);
            assert.notEqual(order[0], before);
            before = order[n - 1];
            orders.add(order.join());
        }
        if (n > 6) assert.ok(orders.size > 55);
    }
});
