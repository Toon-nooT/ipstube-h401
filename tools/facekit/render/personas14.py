"""Makers who learned it from their grandmothers, and two who didn't (see personas.py)"""
from personas13 import *


def shiny(hexa, rough=.12, glow=0.0): return material(color=hexcolor(hexa), rough=rough, coat=1, emit=hexcolor(hexa), strength=glow)


# ---- Naserian Lekishon, threads beads for weddings, Narok. The pattern says whose daughter you are ----

@face('Countries', bead_weaving=dict(k=1))
def lekishon(name, o):
    start(.05, samples=52); rect(0, 0, 9, 9, -.04, c('0c0808', rough=.8)); t = where(name, 'paytoneone', w=1.04, h=1.70); C = [shiny(q) for q in ('e01c24', 'f4f4f0', '1858d8', 'ff9010', '18a050', '141418')]; g = .0400; P = {}
    for j in range(-23, 24):
        for i in range(-14, 15):
            x, y = i * g, j * g * .92
            if not t(x, y): continue
            z = abs((i + 40) % 10 - 5); k = (j + z + 60) % 12; P.setdefault((0, 0, 0, 1, 2, 2, 2, 1, 3, 3, 4, 5)[k], []).append((x, y))
    for k, v in P.items():
        for x, y in v: q = torus(.0125, .0088, C[k], 14, 7); q.location = (x, y, 0); q.rotation_euler = (math.radians(24), 0, 0)
    studio_light()


# ---- Seo Jin-ho, cuts shell thinner than paper, Tongyeong. Black lacquer, forty coats ----

@face('Countries', pearl_inlay=dict(k=1))
def seo(name, o):
    start(.05, samples=56); r = random.Random('seo' + name); rect(0, 0, 9, 9, -.02, material(color=(.004, .003, .005), rough=.12, coat=1)); t = where(name, 'paytoneone', w=1.03, h=1.70); F = {}
    S = [(r.uniform(-.6, .6), r.uniform(-.95, .95)) for _ in range(420)]; S = [p for p in S if t(*p)]; N = 210; h = 1.9 / N; near = {}
    for j in range(N + 1):
        for i in range(int(1.2 / h) + 1):
            x, y = -.6 + i * h, -.95 + j * h
            if not t(x, y): continue
            a = sorted(((x - p[0]) ** 2 + (y - p[1]) ** 2, k) for k, p in enumerate(S) if abs(x - p[0]) < .2 and abs(y - p[1]) < .2)[:2]
            if len(a) == 2 and math.sqrt(a[1][0]) - math.sqrt(a[0][0]) > .0095: near.setdefault(a[0][1], []).append((x, y))
    for k, v in near.items():        # Each piece of shell catches the light in its own way
        u = noise.noise((S[k][0] * 2.2, S[k][1] * 2.2, 4)) * .55 + .50 + r.gauss(0, .07); q = '%02x%02x%02x' % tuple(int(255 * f) for f in colorsys.hsv_to_rgb(u % 1, r.uniform(.22, .55), 1)); F.setdefault((q, round(r.uniform(.25, .85), 1)), []).extend(v)
    for (q, s), v in F.items():
        m = material(color=hexcolor(q), metal=.5, rough=.2, coat=1, emit=hexcolor(q), strength=s); vs, fs = [], []
        for x, y in v: b = len(vs); e = h * .52; vs += [(x - e, y - e, .001), (x + e, y - e, .001), (x + e, y + e, .001), (x - e, y + e, .001)]; fs.append((b, b + 1, b + 2, b + 3))
        mesh('shell', vs, fs, m)
    lines([[(x, y, .002) for x, y in p] for p in ()] or [[(9, 9, 9), (9, 9, 9.1)]], c('000000'), .001); studio_light('ffffff', much=130)


# ---- Edwin Marlowe, lights the front of the theatre, London, 1849. With a pole, a taper and good eyebrows ----

@face('Eras', gas_jets=dict(k=1))
def marlowe(name, o):
    start(.0, samples=48); r = random.Random('edwin' + name); rect(0, 0, 9, 9, -.14, bump(c('0c0a0c', rough=.7), 7, .6, 5, .03)); B = material(color=hexcolor('b07830'), metal=1, rough=.3)
    for p in strokes(name, .94, .92):
        if len(p) > 6: tube([v + Vector((0, 0, -.06)) for v in p], .0125, B, res=5)
    for i, v in enumerate(in_row(name, .072, .94, .92)):
        s = r.uniform(.85, 1.2); lean = r.gauss(0, .012); z = i * .0006; cylinder((v.x, v.y - .012, -.045), .0085, .03, B, None, 16)
        for hexa, k, w, h, q in (('ff8a18', 1.6, .0205, .098, 0), ('ffc848', 3.6, .0145, .074, .012), ('fff4c8', 8, .0080, .046, .018)):
            n = 9; L_ = [(w * s * math.sin(math.pi * (e / n) ** .62) * (1 - .25 * e / n), h * s * e / n) for e in range(n + 1)]; pts = [(v.x + lean * (y / .1) + x, v.y - .010 + y) for x, y in L_] + [(v.x + lean * (y / .1) - x, v.y - .010 + y) for x, y in L_[-2:0:-1]]; sheet(pts, q + z, lamp(hexa, k), .001)
        ball((v.x, v.y - .004, .02 + z), 1, lamp('3060ff', 1.8), (.0075, .009, .003), 2)
        for R, m in ((.045, .05), (.080, .020), (.12, .008)): disc(v.x, v.y + .03 * s, R, -.02 - R * .1 + z, see_through('ff8020', m), .0005, 24)
    L((0, 0, 3), 16, 'ffb060', 2); front(2.4)


# ---- Tomas Xuana, paints animals nobody has seen, Oaxaca. One dot at a time, with a cactus spine ----

@face('Countries', painted_dots=dict(k=1))
def xuana(name, o):
    start(.05, samples=52); r = random.Random('xuana' + name); rect(0, 0, 9, 9, -.24, c('050308', rough=.7)); box = dict(w=1.03, h=1.70); num(name, 'paytoneone', c('2a0c50', rough=.5, coat=.3), depth=.18, bevel=.012, at=(0, 0, -.182), **box); t = where(name, 'paytoneone', **box); C = ('ff3080', 'ffd020', '20e0c0', 'ff7818', '60a0ff', 'b8f030', 'ffffff')
    def deep(x, y):                  # How far it is to the edge
        for k in range(1, 16):
            if not all(t(x + math.cos(a * math.pi / 6) * k * .0125, y + math.sin(a * math.pi / 6) * k * .0125) for a in range(12)): return k * .0125
        return .2
    P = [(x, y, deep(x, y)) for x, y in ((i * .0085, j * .0085) for i in range(-66, 67) for j in range(-108, 109)) if t(x, y)]
    for k in range(7):               # Row after row, from the edge in
        d = .0245 + k * .0300; s = (.0112, .0078, .0125, .0070, .0110, .0078, .0110)[k]; out = []; row = [(x, y) for x, y, q in P if abs(q - d) < .0068]; row.sort(key=lambda p: (math.atan2(p[1], p[0]), p[1]))
        for x, y in row:
            if all((x - a) ** 2 + (y - b) ** 2 > (s * 2.35) ** 2 for a, b in out): out.append((x, y))
        m = shiny(C[k], .3, .55); [ball((x, y, .001), 1, m, (s, s, s * .45), 2) for x, y in out]
    studio_light('ffffff', much=130)


# ---- Captain Lena Okafor, first one to go faster than light, so she says. Nobody could follow her to check ----

@face('Space', warp_streaks=dict(k=1))
def okafor(name, o):
    start(.0, samples=40); r = random.Random('lena'); rect(0, 0, 12, 12, -1, c('010208')); t = where(name, 'paytoneone', w=1.05, h=1.72); on = {q: [] for q in ('ffffff', 'b0d8ff', '60a8ff', 'c0a0ff')}; off = []
    for k in range(760):
        a = k * math.tau / 760 + r.gauss(0, .004); R = r.uniform(.012, .05); q = r.choice(list(on))
        while R < 1.42:
            ln = R * r.uniform(.12, .34) + .012; e = R + ln; now = []; dark = []; u = R
            while u <= e:
                x, y = math.cos(a) * u, math.sin(a) * u; w = .55 + u * .9
                if abs(x) > .72 or abs(y) > 1.22: break
                if t(x, y): now.append((x, y, .01, w)); dark = dark if len(dark) < 2 else (off.append(dark) or [])
                else: dark.append((x, y, 0, w)); now = now if len(now) < 2 else (on[q].append(now) or [])
                u += .006
            if len(now) > 1: on[q].append(now)
            if len(dark) > 1: off.append(dark)
            R = e + ln * r.uniform(.05, .35)
    for (q, v), k in zip(on.items(), (4.5, 3.2, 2.4, 2.4)): lines(v, lamp(q, k), .0030, 1)
    lines(off[::2], lamp('2848a0', .42), .0015, 1); front(2.4)
