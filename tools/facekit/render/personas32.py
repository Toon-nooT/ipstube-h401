"""More makers with a hand of their own (see personas.py)"""
from personas31 import *


# ---- Sylvie Auclair, only paints the sky, and only after nine, Quebec ----

@face('Nature', dusk_clouds=dict(k=1))
def auclair(name, o):
    start(.0, samples=32); S = ('ffb050', 'ff7048', 'e84068', '9030a0', '402088', '141048')
    def pick(x, y, d):
        if d < 1.8: return 'ffd8b0'
        h = (y + .82) / 1.64; n = sum(noise.noise((x * f + 3, y * f * 2.6, f)) / k for f, k in ((2, 1), (5, 2.2), (11, 4.5))); k = max(0, min(4.99, h * 5 + n * .5)); q = mix(S[int(k)], S[int(k) + 1], k % 1); c_ = max(0, min(1, n * 1.9 - .12)); return mix(q, mix('ffe0b0', 'ff90b0', h), c_ * (.95 - h * .55))
    painted(name, 'rozhaone', pick, q='ff7060', w=1.03, h=1.62)


# ---- Hector Bravo, welds them from what the shipyard leaves, Callao ----

@face('Materials', rust_and_light=dict(k=1))
def bravo(name, o):
    start(.0, samples=32)
    def pick(x, y, d):
        n = noise.noise((x * 5, y * 5, 2)) + noise.noise((x * 13, y * 13, 5)) * .5 + noise.noise((x * 34, y * 34, 8)) * .28; seam = min(abs(y - .27), abs(y + .27)); b = min(1, d / 5)
        if seam < .010: return 'ffd890' if seam < .004 else 'ff8020'
        if seam < .026: return mix('ff6010', '401408', (seam - .010) / .016)
        rivet = math.hypot((x / .11) % 1 - .5, (abs(abs(y) - .36) - .0) / .11) * .11
        if rivet < .017: return mix('f0a060', '582410', rivet / .017)
        return mix(mix('2c1008', 'b84c18', .5 + n * .8), 'e89040', max(0, n - .45) * 1.2 + (1 - b) * .35)
    painted(name, 'BlackOpsOne', pick, q='ff6818', w=1.04, h=1.56)


# ---- Yuki Aizawa, writes one word a day with a brush as wide as her hand, Nara ----

@face('Countries', ink_and_gold=dict(k=1))
def aizawa(name, o):
    start(.0, samples=32)
    def pick(x, y, d):
        s = noise.noise((x * 3 + y * 1.6, y * 34 - x * 22, 3)); dry = noise.noise((x * 4, y * 4, 9)) * .35 + s * .95 + (.12 if d < 4 else 0); fleck = noise.noise((x * 46, y * 46, 1))
        if fleck > .72 and d > 3: return 'ffd860'
        return mix('d02018', 'ff7850', max(0, s) * .9) if dry < .27 else mix('8c100c', '40060a', min(1, (dry - .27) * 3))
    painted(name, 'yujiboku', pick, q='ff4030', w=1.02, h=1.60)


# ---- Theodora Finch-Hale, waters the glasshouse and talks to the big one, Kew ----

@face('Nature', night_jungle=dict(k=1))
def finchhale(name, o):
    start(.0, samples=32); r = random.Random('theodora'); S = [(r.uniform(-.6, .6), r.uniform(-.9, .9), r.random() * math.tau, r.uniform(.17, .32), r.randrange(5)) for _ in range(190)]; C = ('107048', '18a060', '0c5868', '40b838', '086050')
    def pick(x, y, d):
        if d < 2: return 'a0ffc8'
        for a, b, t_, s, k in S:                    # Leaves on top of each other, with a midrib and side veins
            u, v = (x - a) * math.cos(t_) + (y - b) * math.sin(t_), -(x - a) * math.sin(t_) + (y - b) * math.cos(t_); e = u / s
            if not 0 < e < 1: continue
            w = s * .34 * math.sin(math.pi * e ** .72)
            if abs(v) > w: continue
            if abs(v) < .0042 or (abs(v) > w - .0045): return mix(C[k], 'd0ffb0', .55)
            return mix(mix(C[k], 'c0ff90', .30) if abs((u - abs(v) * .8) / s * 7 % 1 - .5) < .10 else C[k], '000c08', .55 * abs(v) / w * (.4 if v > 0 else 1))
        return '021008'
    painted(name, 'yesevaone', pick, q='30d080', w=1.02, h=1.64)


# ---- Bruno Castellani, fixes jukeboxes and hums the wrong song, Turin ----

@face('Music scenes', jukebox=dict(k=1))
def castellani(name, o):
    start(.0, samples=32); C = ('ff3050', 'ff9020', 'ffe040', '40e080', '30b0ff', 'a050ff')
    def pick(x, y, d):
        if d < 2: return 'fffff0'
        band = int((d - 2) / 4.6); f = (d - 2) / 4.6 - band
        if f < .20: return '0c0610'
        t_ = (band + y * 1.6 + 4) % 6; q = mix(C[int(t_)], C[(int(t_) + 1) % 6], t_ % 1); return mix(q, 'ffffff', max(0, .75 - abs(f - .55) * 3.4))
    painted(name, 'chango', pick, .0052, q='ff60a0', much=.07, w=1.05, h=1.56)


# ---- Agent Marlowe, never took his hat off, not even for the photograph, Los Angeles ----

@face('Film poster genres', venetian_blind=dict(k=1))
def marlowe(name, o):
    start(.0, samples=32)
    def pick(x, y, d):
        s = ((y + x * .34) / .098) % 1; lit = max(0, min(1, (.30 - abs(s - .5)) * 14)); far = max(0, 1 - math.hypot(x + .15, y - .25) * .75); smoke = .5 + noise.noise((x * 3 + noise.noise((x * 5, y * 5, 2)) * .5, y * 2, 6)); return mix('14100c' if d > 1.5 else '806030', mix('c88830', 'fff0c0', far), lit * (.35 + .65 * far) * (.75 + .4 * smoke))
    painted(name, 'playfairdisplay', pick, q='c89040', much=.05, w=1.02, h=1.62)


# ---- Linnea Strom, embroiders pillow cases nobody dares to sleep on, Uppsala ----

@face('Countries', cross_stitch=dict(k=1))
def lstrom(name, o):
    start(.0, samples=32); s = .0330; t = where(name, 'bevan', w=1.04, h=1.58)
    def pick(x, y, d):
        i, j = math.floor(x / s), math.floor(y / s); u, v = x / s - i - .5, y / s - j - .5; edge = not all(t((i + .5 + a) * s, (j + .5 + b) * s) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))); q = ('fff0e0' if edge else ('e82038', 'e82038', 'fff0e0', 'e82038', '2858c8', 'e82038')[(abs(i) + abs(j)) % 6] if (abs(i) + abs(j)) % 6 in (2, 4) else 'c81830'); a, b = abs(u - v), abs(u + v)
        if max(abs(u), abs(v)) > .46: return '240810'
        if b < .20: return mix(q, 'ffffff', .30 - b)
        if a < .20: return mix(q, '000000', .20)
        return '3c0c18'
    painted(name, 'bevan', pick, .0050, q='ff4058', much=.06, w=1.04, h=1.58)


# ---- Captain Orla Dunne, has the night shift at the beacon and a thermos, Hook Head ----

@face('Travel', lighthouse_beam=dict(k=1))
def dunne(name, o):
    start(.0, samples=32)
    def pick(x, y, d):
        if d < 1.8: return 'c8dcff'
        ax, ay = -.34, .50; f = math.atan2(y - ay, x - ax); q = math.hypot(x - ax, y - ay); beam = max(0, 1 - abs(f + .62) / .20) * max(0, 1.15 - q * .72) + max(0, 1 - abs(f - 2.52) / .20) * max(0, 1 - q); sea = y < -.52 + .008 * math.sin(x * 40)
        base = mix('0a1a3c', '02060f', (y + .8) / 1.6) if not sea else mix('0c2444', '183c64', .5 + .5 * math.sin(y * 120 + noise.noise((x * 8, y * 30, 2)) * 4))
        return 'ffffff' if q < .034 else mix(mix(base, 'fff0b0', beam * (.7 if not sea else .5)), 'ffe890', max(0, 1 - q / .12) ** 2)
    painted(name, 'SquadaOne', pick, q='6090ff', w=1.00, h=1.64)


# ---- Esperanza Luz, sells them by the metre, by weight if she likes you, Oaxaca ----

@face('Feasts and special days', papel_glow=dict(k=1))
def eluz(name, o):
    start(.0, samples=32); C = ('ff2080', 'ff9010', '20c060', '8030e0', '10a0f0'); s = .165
    def pick(x, y, d):
        if d < 3: return 'ffffff' if d < 1.6 else C[int((y + 2) / .33) % 5]
        i, j = round(x / s), round(y / s); u, v = x - i * s, y - j * s; r_, f = math.hypot(u, v), math.atan2(v, u); hole = (r_ < s * (.13 + .22 * abs(math.cos(2.5 * f)))) and r_ > s * .07 or math.hypot(abs(u) - s * .5, abs(v) - s * .5) < s * .13 or (abs(abs(u) - abs(v)) < .005 and r_ > s * .42 and r_ < s * .56); q = C[int((y + 2) / .33) % 5]; return mix('1c0818', q, .14) if hole else mix(q, 'ffffff', .10 + .10 * math.sin(x * 30))
    painted(name, 'galindo', pick, .0050, q='ff70a0', much=.06, w=1.04, h=1.60)


# ---- Rutger de Wit, sleeps under the machine that blows them, Leerdam ----

@face('Materials', ribbon_glass=dict(k=1))
def dewit(name, o):
    start(.0, samples=48); rect(0, 0, 9, 9, -.3, lamp('020208', 1), .001); C = ('20e0ff', '4080ff', 'a050ff', 'ff40b0', 'ff8040', 'ffd040')
    for si, p in enumerate(strokes(name, .72, .78)):
        o_ = dot(p); n = 6
        for k in range(n):
            e = (k - (n - 1) / 2) * .036; q = C[k]
            P = [o_ + Vector((math.cos(a) * (.016 + k * .014), math.sin(a) * (.016 + k * .014), k * .004)) for a in [j * math.tau / 40 for j in range(41)]] if o_ else [p[i] + along(p, i, 8)[1] * e + Vector((0, 0, .004 * k + si * .03)) for i in range(0, len(p), 2)] + [p[-1] + along(p, len(p) - 1, 8)[1] * e + Vector((0, 0, .004 * k + si * .03))]
            tube(P, .0125, lamp(q, 1.7), res=4); tube([v + Vector((0, 0, .012)) for v in P], .0040, lamp('ffffff', 1.5), res=2); [tube([v - Vector((0, 0, .08 + R)) for v in P], .0125 + R, see_through(q, m), res=4) for R, m in ((.018, .06), (.042, .022))]
    front(2.4)
