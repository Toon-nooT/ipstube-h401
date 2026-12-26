/*
 * Local time from a POSIX TZ string, as the clock's time_zone setting holds it
 * ("EST5EDT,M3.2.0,M11.1.0", "CET-1CEST,M3.5.0,M10.5.0/3"). Supports the Mm.w.d rules that the
 * web UI's zone list produces, plus Jn and n day rules. Anything unparsable falls back to UTC.
 */

function parseOffset(s) {
    // "5", "-1", "+5:30", "-10:30:15" -> seconds *west* of UTC, as POSIX defines it
    const m = s.match(/^([+-]?)(\d{1,2})(?::(\d{1,2}))?(?::(\d{1,2}))?/);
    if (!m) return null;
    const secs = +m[2] * 3600 + (+m[3] || 0) * 60 + (+m[4] || 0);
    return { secs: m[1] === '-' ? -secs : secs, len: m[0].length };
}

function parseName(s) {
    const m = s.match(/^(<[^>]+>|[A-Za-z]{3,})/);
    return m ? m[0].length : 0;
}

export function parseTZ(tz) {
    let s = (tz || '').trim();
    const n1 = parseName(s);
    if (!n1) return null;
    s = s.slice(n1);
    const std = parseOffset(s);
    if (!std) return null;
    s = s.slice(std.len);
    const out = { std: std.secs, dst: null };
    const n2 = parseName(s);
    if (!n2) return out;
    s = s.slice(n2);
    let dstOff = std.secs - 3600;
    const d = parseOffset(s);
    if (d && s[0] !== ',') {
        dstOff = d.secs;
        s = s.slice(d.len);
    }
    const rules = s.replace(/^,/, '').split(',');
    if (rules.length !== 2) return out;
    const rule = (r) => {
        const [day, time] = r.split('/');
        const t = time ? parseOffset(time).secs : 7200;
        let m;
        if ((m = day.match(/^M(\d+)\.(\d)\.(\d)$/))) return { kind: 'M', month: +m[1], week: +m[2], wday: +m[3], t };
        if ((m = day.match(/^J(\d+)$/))) return { kind: 'J', n: +m[1], t };
        if ((m = day.match(/^(\d+)$/))) return { kind: 'n', n: +m[1], t };
        return null;
    };
    const start = rule(rules[0]);
    const end = rule(rules[1]);
    if (start && end) out.dst = { offset: dstOff, start, end };
    return out;
}

// UTC milliseconds of a transition in a given year, given the offset in force before it
function transitionUtc(year, r, offsetBefore) {
    let dayMs;
    if (r.kind === 'M') {
        const first = new Date(Date.UTC(year, r.month - 1, 1));
        let day = 1 + ((r.wday - first.getUTCDay() + 7) % 7) + (r.week - 1) * 7;
        const dim = new Date(Date.UTC(year, r.month, 0)).getUTCDate();
        while (day > dim) day -= 7;                          // week 5 = the last one
        dayMs = Date.UTC(year, r.month - 1, day);
    } else if (r.kind === 'J') {
        const leap = (year % 4 === 0 && year % 100 !== 0) || year % 400 === 0;
        dayMs = Date.UTC(year, 0, 1) + (r.n - 1 + (leap && r.n >= 60 ? 1 : 0)) * 86400000;
    } else {
        dayMs = Date.UTC(year, 0, 1) + r.n * 86400000;
    }
    return dayMs + r.t * 1000 + offsetBefore * 1000;
}

/** Broken-down local time like struct tm, with the clock's TimeSync conventions: tm_mon 1-12, tm_year 0-99. */
export function localTime(utcMs, tz) {
    const z = typeof tz === 'string' ? parseTZ(tz) : tz;
    let offset = z ? z.std : 0;
    if (z && z.dst) {
        const year = new Date(utcMs).getUTCFullYear();
        const start = transitionUtc(year, z.dst.start, z.std);
        const end = transitionUtc(year, z.dst.end, z.dst.offset);
        const inDst = start < end ? utcMs >= start && utcMs < end : !(utcMs >= end && utcMs < start);
        if (inDst) offset = z.dst.offset;
    }
    const d = new Date(utcMs - offset * 1000);
    return {
        tm_hour: d.getUTCHours(), tm_min: d.getUTCMinutes(), tm_sec: d.getUTCSeconds(),
        tm_mday: d.getUTCDate(), tm_mon: d.getUTCMonth() + 1, tm_year: d.getUTCFullYear() % 100,
        tm_wday: d.getUTCDay(), valid: !!z,
    };
}
