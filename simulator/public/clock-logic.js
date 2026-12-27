/*
 * What the clock firmware decides, without drawing anything: which image goes on which display,
 * whether the displays are on, what the button does. Pure (no DOM), so it runs in Node tests.
 *
 * Each part names the firmware function it mirrors. When the firmware changes behaviour, change it
 * here too - the tests in ../test/ pin the current behaviour of v2.1.16.
 *
 * Displays are indexed like the firmware (GLOBAL_DEFINES.h): 0 = SECONDS_ONES (rightmost) ...
 * 5 = HOURS_TENS (leftmost).
 */

export const SECONDS_ONES = 0, SECONDS_TENS = 1, MINUTES_ONES = 2, MINUTES_TENS = 3, HOURS_ONES = 4, HOURS_TENS = 5;
export const TIME = 0, DATE = 1, WEATHER = 2, SLIDE_SHOW = 3;              // IPSClock::TimeOrDate
export const BLANK = 0, DIM = 1, MATRIX = 2;                               // IPSClock::Dimming
export const EURO = 0, USA = 1, ISO = 2;                                   // IPSClock::DateFormat
export const SIX = 0, FOUR = 1, FOUR_WITH_WEATHER = 2, FOUR_WITH_SLIDESHOW = 3;   // IPSClock::Display
export const SAVER_BLANK = 0, SAVER_MATRIX = 1, SAVER_SNOW = 2;           // ScreenSaver::Mode (SNOW)
export const LONG_PRESS_MS = 500;                                          // Button.cpp
export const BUTTON_HOLD_MS = 1500;                                        // main.cpp, with button_hold set
export const NEXT_DISPLAY = 0, NEXT_FACE = 1, BRIGHTNESS_STEP = 2, START_SCREEN_SAVER = 3;   // main.cpp ButtonAction
const BRIGHTNESS_STEPS = [255, 160, 80, 30];

// main.cpp shuffled(): the same order as the clock's
export function shuffled(round, place, count) {
    if (count < 3) return place;
    const shuffle = (round) => {
        const order = [...Array(count).keys()];
        let seed = Math.imul(round + 1, 2654435761) >>> 0;
        for (let i = count - 1; i > 0; i--) {
            seed = (seed ^ (seed << 13)) >>> 0;
            seed = (seed ^ (seed >>> 17)) >>> 0;
            seed = (seed ^ (seed << 5)) >>> 0;
            const k = seed % (i + 1);
            [order[i], order[k]] = [order[k], order[i]];
        }
        return order;
    };
    const order = shuffle(round);
    if (round > 0 && order[0] === shuffle(round - 1)[count - 1]) [order[0], order[1]] = [order[1], order[0]];
    return order[place];
}

// main.cpp sameKind(): a picture follows a picture, and a live face that's built in another one
const sameKind = (current, faces, live) => (live.includes(current) ? live : faces.filter((f) => !live.includes(f)));

export class ClockLogic {
    /**
     * @param config  the clock's settings, kept up to date by the caller (key -> value)
     * @param random  () => [0,1), replaceable for tests
     */
    constructor(config, random = Math.random) {
        this.config = config;
        this.random = random;
        this.onOverride = -Infinity;       // IPSClock::onOverride
        this.temporaryOverride = false;    // IPSClock::temporaryOverride
        this.prevScheduleOn = true;
        this.saverResetTime = 0;           // ScreenSaver::resetTime
        this.saverForceOn = false;
        this.lastDisplayChange = 0;        // main.cpp lastDisplayChange
        this.slides = null;                // what each display shows in SLIDE_SHOW
        this.lastSlideTick = -1;
        this.slideDigit = null;            // FOUR_WITH_SLIDESHOW's random slide
        this.skippedTurns = 0;
        this.lastPeriod = -1;              // main.cpp rotateClockFaces()
    }

    // IPSClock::updateSchedule()
    scheduledOn(tm) {
        const on = this.config.display_on, off = this.config.display_off;
        if (on === off) return true;
        if (on < off) return tm.tm_hour >= on && tm.tm_hour < off;
        return !(tm.tm_hour >= off && tm.tm_hour < on);
    }

    // IPSClock::clockOn()
    clockOn(ms, tm) {
        if (ms - this.onOverride <= 10000) return true;
        let on = this.scheduledOn(tm);
        if (this.temporaryOverride) {
            if (this.prevScheduleOn === on) on = !on;
            else this.temporaryOverride = false;
        }
        return on;
    }

    // ScreenSaver::isOn()
    screenSaverOn(ms) {
        if (this.saverForceOn) return true;
        const delayMs = this.config.screen_saver_delay * 60000;
        return !(delayMs === 0 || ms - this.saverResetTime <= delayMs);
    }

    // ScreenSaver::reset(): returns whether it was on
    resetScreenSaver(ms) {
        const wasOn = this.screenSaverOn(ms);
        this.saverForceOn = false;
        this.saverResetTime = ms;
        return wasOn;
    }

    startScreenSaver() {
        this.saverForceOn = true;
    }

    // IPSClock::getBrightness()
    brightness(ms, tm) {
        const b = this.config.brightness_config;
        return this.config.dimming === DIM && !this.clockOn(ms, tm) ? Math.floor(b / 6) : b;
    }

    /**
     * main.cpp onButtonEvent() for a clock with only BUTTON_POWER_PIN (the IPSTube).
     * @param evt 'click' | 'long' | 'hold' (hold only with button_hold set)
     * @param faces the clock face names, for NEXT_FACE
     * @returns settings to change, as [key, value] pairs (the firmware puts and broadcasts them)
     */
    button(evt, ms, tm, faces = [], live = []) {
        const saverWasOn = this.resetScreenSaver(ms);
        if (saverWasOn && this.clockOn(ms, tm)) return [];              // the press only wakes it
        if (evt === 'long') {                                          // overrideUntilNextChange()
            this.prevScheduleOn = this.clockOn(ms, tm);
            this.temporaryOverride = true;
            return [];
        }
        if (!this.clockOn(ms, tm)) {                                   // setOnOverride()
            this.onOverride = ms;
            return [];
        }
        if (evt === 'hold') {
            const hold = this.config.button_hold || 0;
            return hold > 0 ? this.buttonAction(hold - 1, sameKind(this.config.clock_face, faces, live)) : [];
        }
        return this.buttonAction(this.config.button_click || 0, sameKind(this.config.clock_face, faces, live));
    }

    // main.cpp doButtonAction()
    buttonAction(action, faces) {
        if (action === NEXT_FACE) {
            const current = this.config.clock_face;
            const sorted = [...faces].sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));   // String's operator<, bytewise
            const next = sorted.find((f) => f > current) || sorted[0];
            return next && next !== current ? [['clock_face', next]] : [];
        }
        if (action === BRIGHTNESS_STEP) {
            const b = this.config.brightness_config;
            return [['brightness_config', BRIGHTNESS_STEPS.find((s) => s < b) ?? BRIGHTNESS_STEPS[0]]];
        }
        if (action === START_SCREEN_SAVER) {
            this.startScreenSaver();
            return [];
        }
        return [['time_or_date', (this.config.time_or_date + 1) % 4]];
    }

    /**
     * main.cpp rotateClockFaces(): every face_cycle minutes the next face, by name or shuffled, worked out from
     * the time. Shuffled, a picture and a live face take turns. Returns ['clock_face', name] or null. The firmware doesn't save a scheduled face.
     * @param epochSec  UTC seconds
     * @param all       the names of the clock faces on the clock, in any order
     * @param live      those that are built in
     * @param left      FaceRotation.h: { name: false } for those without a tick, which don't take turns
     */
    rotateFaces(epochSec, all, live = [], left = {}) {
        const kind = +this.config.face_kind || 0, pictures = all.filter((f) => !live.includes(f));
        const ticked = (list) => list.filter((f) => left[f] !== false);
        const kinds = [ticked(kind !== 2 ? pictures : []), ticked(kind !== 1 ? live : [])];
        const faces = kinds.flat();
        const minutes = this.config.face_cycle || 0;
        if (minutes <= 0) {
            this.lastPeriod = -1;
            this.skippedTurns = 0;
            return null;
        }
        const period = Math.floor(epochSec / (minutes * 60)) + this.skippedTurns;
        const random = +this.config.face_order === 1;
        if ((period === this.lastPeriod && random === this.lastRandom && kind === this.lastKind) || faces.length === 0) return null;
        this.lastPeriod = period;
        this.lastRandom = random;
        this.lastKind = kind;
        const face = this.faceOfPeriod(period, kinds, random);
        return face !== this.config.clock_face ? ['clock_face', face] : null;
    }

    // main.cpp faceOfPeriod()
    faceOfPeriod(period, [pictures, live], random) {
        let faces = [...pictures, ...live];
        if (random && pictures.length && live.length) {
            faces = period % 2 ? [...live] : [...pictures];
            period = Math.floor(period / 2);
        }
        const n = faces.length, place = period % n;
        return faces.sort()[random ? shuffled(Math.floor(period / n), place, n) : place];   // String's operator<, for ASCII names
    }

    /** main.cpp nextInRotation(), the Next button: the next call of rotateFaces() shows it. */
    skipTurn() {
        this.skippedTurns++;
    }

    /** Call when time_or_date changes from anywhere, as its notify() does. */
    displayChanged(ms) {
        this.lastDisplayChange = ms;
    }

    // main.cpp cycleDisplays(): returns [key, value] or null
    cycle(ms) {
        const seconds = this.config.display_cycle;
        if (seconds === 0 || ms - this.lastDisplayChange < seconds * 1000) return null;
        const d = this.config.time_or_date;
        let next = TIME;
        if (d === TIME) next = DATE;
        else if (d === DATE && (this.config.weather_token || '').length > 0) next = WEATHER;
        this.lastDisplayChange = ms;
        return ['time_or_date', next];
    }

    /**
     * main.cpp updateDisplays() + IPSClock::loop(): what the six displays show now.
     * @returns { mode: 'digits'|'weather'|'matrix'|'blank'|'off', brightness, clockOn, tubes[6] }
     *   tubes[i] = { set: 'faces'|'slides'|'weather', name, weather?: { temp } }
     */
    frame(ms, tm) {
        const c = this.config;
        const on = this.clockOn(ms, tm);
        const base = { clockOn: on, brightness: this.brightness(ms, tm), screenSaver: this.screenSaverOn(ms) };

        if (c.dimming === MATRIX && !on) return { ...base, mode: 'matrix' };
        if (on && this.screenSaverOn(ms)) {
            // Firmware without snow shows the matrix for it (the switch's default), so the model says which
            const mode = c.screen_saver === SAVER_BLANK ? 'blank' : c.screen_saver === SAVER_SNOW && this.hasSnow ? 'snow' : 'matrix';
            return { ...base, mode };
        }
        if (!on && c.dimming !== DIM) return { ...base, mode: 'off' };

        const tubes = new Array(6).fill(null);
        if (c.time_or_date === WEATHER) {
            for (let i = 0; i < 6; i++) tubes[5 - i] = { set: 'weather', name: 'unknown', weather: { day: i, temp: '--' } };
            return { ...base, mode: 'weather', tubes };
        }

        const face = (name) => ({ set: 'faces', name });
        const slide = (name) => ({ set: 'slides', name });
        const custom = c.custom_data || '';

        if (custom.length > 0) {
            const order = [HOURS_TENS, HOURS_ONES, MINUTES_TENS, MINUTES_ONES, SECONDS_TENS, SECONDS_ONES];
            for (let i = 0; i < 6; i++) {
                const ch = custom[i];
                let name = 'space';
                if (ch === ':') name = 'colon';
                else if (ch === 'a') name = 'am';
                else if (ch === 'p') name = 'pm';
                else if (ch >= '0' && ch <= '9') name = ch;
                tubes[order[i]] = face(name);
            }
        } else if (c.time_or_date === TIME) {
            let hour = tm.tm_hour;
            const twelve = c.hour_format && !this.live24;       // TFTs::isLiveFor24Hours()
            if (c.four_digit_display === SIX) {
                tubes[SECONDS_ONES] = face(String(tm.tm_sec % 10));
                tubes[SECONDS_TENS] = face(String(Math.floor(tm.tm_sec / 10)));
                tubes[MINUTES_ONES] = face(String(tm.tm_min % 10));
                tubes[MINUTES_TENS] = face(String(Math.floor(tm.tm_min / 10)));
            } else {
                if (c.four_digit_display === FOUR) {
                    tubes[SECONDS_ONES] = face(twelve ? (hour < 12 ? 'am' : 'pm') : 'space');
                } else if (c.four_digit_display === FOUR_WITH_SLIDESHOW) {
                    if (tm.tm_sec % 10 === 3 || this.slideDigit === null) this.slideDigit = String(Math.floor(this.random() * 10));
                    tubes[SECONDS_ONES] = slide(this.slideDigit);
                } else {                                            // FOUR_WITH_WEATHER: Weather::drawSingleDay()
                    tubes[SECONDS_ONES] = { set: 'weather', name: 'unknown', weather: { day: 0, temp: '--' } };
                }
                tubes[SECONDS_TENS] = face(String(tm.tm_min % 10));
                tubes[MINUTES_ONES] = face(String(Math.floor(tm.tm_min / 10)));
                tubes[MINUTES_TENS] = face(tm.tm_sec % 2 === 0 ? 'space' : 'colon');
            }
            if (twelve) {
                if (tm.tm_hour > 12) hour = tm.tm_hour - 12;
                else if (tm.tm_hour === 0) hour = 12;
            }
            tubes[HOURS_ONES] = face(String(hour % 10));
            tubes[HOURS_TENS] = hour < 10 && !c.leading_zero ? face('space') : face(String(Math.floor(hour / 10)));
        } else if (c.time_or_date === DATE) {
            let day = tm.tm_mday, month = tm.tm_mon, year = tm.tm_year;
            if (c.date_format === USA) {
                day = tm.tm_mon;
                month = tm.tm_mday;
            } else if (c.date_format !== EURO) {
                day = tm.tm_year;
                year = tm.tm_mday;
            }
            tubes[SECONDS_ONES] = face(String(year % 10));
            tubes[SECONDS_TENS] = face(String(Math.floor(year / 10)));
            tubes[MINUTES_ONES] = face(String(month % 10));
            tubes[MINUTES_TENS] = face(String(Math.floor(month / 10)));
            tubes[HOURS_ONES] = face(String(day % 10));
            tubes[HOURS_TENS] = face(String(Math.floor(day / 10)));
        } else if (c.time_or_date === SLIDE_SHOW) {
            if (!this.slides) this.slides = ['0', '1', '2', '3', '4', '5'];
            const tick = Math.floor(ms / 1000);
            if (tm.tm_sec % 10 === 0 && tick !== this.lastSlideTick) {
                this.lastSlideTick = tick;
                this.slides[Math.floor(this.random() * 6)] = String(Math.floor(this.random() * 10));
            }
            for (let i = 0; i < 6; i++) tubes[i] = slide(this.slides[i]);
        }
        if (c.time_or_date !== SLIDE_SHOW) this.slides = null;
        return { ...base, mode: 'digits', tubes };
    }
}

// ColorConversion.cpp hsv2rgb565(), returned as CSS rgb() - hue, saturation and value are 0-255
export function hsvToRgb(h, s, v) {
    h = Math.floor((h * 192) / 256);
    const i = Math.floor(h / 32);
    const f = (h % 32) * 8;
    const sInv = 255 - s, fInv = 255 - f;
    const div = (a, b) => Math.floor(a / b);
    const p = div(v * sInv, 256) & 0xff;
    const q = div(v * (255 - div(s * f, 256)), 256) & 0xff;
    const t = div(v * (255 - div(s * fInv, 256)), 256) & 0xff;
    let [r, g, b] = [[v, t, p], [q, v, p], [p, v, t], [p, q, v], [t, p, v], [v, p, q]][i] || [0, 0, 0];
    r &= 0xf8;      // RGB565 keeps 5, 6 and 5 bits
    g &= 0xfc;
    b &= 0xf8;
    return `rgb(${r}, ${g}, ${b})`;
}
