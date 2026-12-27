"""Makers who look very closely (see personas.py)"""
from personas29 import *


# ---- Anselm Kreuz, cuts gems no jeweller asks for, Idar ----

@face('Materials', opal_fire=dict(k=1))
def kreuz(name, o):
    start(.0, samples=32); r = random.Random('anselm'); S = [(r.uniform(-.6, .6), r.uniform(-.95, .95), r.random()) for _ in range(260)]; import colorsys
    def pick(x, y, d):
        u, v = x + noise.noise((x * 6, y * 6, 1)) * .05, y + noise.noise((x * 6, y * 6, 8)) * .05; D = sorted(((u - a) ** 2 + (v - b) ** 2, h) for a, b, h in S)[:2]; e = math.sqrt(D[1][0]) - math.sqrt(D[0][0]); h = (.30 + D[0][1] * .62 + (x + y) * .25) % 1; l = min(1, .35 + e * 13) * (.55 + .45 * abs(math.sin(D[0][1] * 40 + x * 9 - y * 5))); q = colorsys.hsv_to_rgb(int(h * 24) / 24, .72, l); return mix('%02x%02x%02x' % tuple(int(w * 255) for w in q), 'e8f0ff', .16 if d > 3 else .5)
    paint(name, pick, q='a0c0ff')


# ---- Beatrix Oyelaran, slices leaves so thin the light forgets them, Ibadan ----

@face('Nature', leaf_cells=dict(k=1))
def oyelaran(name, o):
    start(.0, samples=32); r = random.Random('beatrix'); S = []
    for _ in range(9000):
        p = (r.uniform(-.6, .6), r.uniform(-.95, .95))
        if all(math.dist(p, q) > .062 for q in S): S.append(p)
    dots = [(a + r.gauss(0, .014), b + r.gauss(0, .014)) for a, b in S for _ in range(5)]; G = {}
    for a, b in dots: G.setdefault((int((a + 2) / .03), int((b + 2) / .03)), []).append((a, b))
    N = {}
    for a, b in S: N.setdefault((int((a + 2) / .08), int((b + 2) / .08)), []).append((a, b))
    def pick(x, y, d):
        i, j = int((x + 2) / .08), int((y + 2) / .08); D = sorted(math.hypot(x - a, y - b) for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b in N.get((i + u, j + v), ()))[:2]
        if len(D) < 2: return '103810'
        e = D[1] - D[0]; i, j = int((x + 2) / .03), int((y + 2) / .03); near = min((math.hypot(x - a, y - b) for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b in G.get((i + u, j + v), ())), default=9)
        if e < .010 or d < 2: return 'e0ff90'
        return '38c020' if near < .0085 else mix('0c5010', '208828', min(1, e / .05))
    paint(name, pick, q='80ff40')


# ---- Lorcan Quinn, draws the tide with a comb, Sligo ----

@face('Mathematics', topo_neon=dict(k=1))
def quinn(name, o):
    start(.0, samples=32); C = ('ff2878', 'ff7830', 'ffd030', '40f090', '20c8ff', '8060ff')
    def pick(x, y, d):
        h = noise.noise((x * 2.1, y * 2.1, 3)) * 1.5 + noise.noise((x * 5, y * 5, 9)) * .32 + y * .35; k = h * 9; e = abs(k - round(k)); g = max(.5, abs(noise.noise((x * 2.1 + .02, y * 2.1, 3)) - noise.noise((x * 2.1, y * 2.1, 3))) * 260); w = .14 * g; q = C[int(round(k)) % 6]
        return mix('ffffff', q, min(1, e / w * 1.6)) if e < w * .8 else mix(q, '080612', .62 + min(.38, (e - w * .8) * 1.5))
    paint(name, pick, q='a040ff', much=.06)


# ---- Ingeborg Falk, has photographed one waterfall for thirty winters, Geiranger ----

@face('Winter festivities', frozen_fall=dict(k=1))
def falk(name, o):
    start(.0, samples=32)
    def pick(x, y, d):
        w = noise.noise((x * 1.5, y * .6, 4)) * .10; c_ = (x + w) * 17 + noise.noise((x * 9, y * 1.4, 2)) * 1.1; f = .5 + .5 * math.sin(c_ * 2.2); drip = .5 + .5 * math.sin(y * 21 + math.floor(c_ * .35) * 2.3 + noise.noise((x * 14, y * 3, 6)) * 3); v = f * .62 + drip * .20 + (noise.noise((x * 34, y * 7, 1)) + .3) * .22; return mix(mix('04204c', '1478c0', v * 1.5), 'eafcff', v * 2.1 - 1.0 + (.5 if d < 2 else 0))
    paint(name, pick, q='60c0ff', much=.06)


# ---- Ulla Brandt, repairs church windows and never signs them, Lund ----

@face('Civilisations', rose_tracery=dict(k=1))
def ubrandt(name, o):
    start(.0, samples=32); C = ('c81830', '1838c0', 'e8a018', '108858', '7020a8', '18a0d0')
    def pick(x, y, d):
        if d < 2.6: return '100c10'
        cy = .44 if y > 0 else -.44; u, v = x, y - cy; q = math.hypot(u, v); f = math.atan2(v, u); lead = lambda e, w=.0085: abs(e) < w
        rings = (.075, .19, .33, .50); k = sum(q > w for w in rings)
        if any(lead(q - w) for w in rings) or abs(y) < .009: return '100c10'
        n = (1, 8, 12, 16, 24)[k]; s = f / math.tau * n + (.5 if k % 2 else 0); e = abs(s - round(s)) * math.tau / n * q
        if n > 1 and e < .0075: return '100c10'
        if k in (1, 2, 3):
            m = (rings[k - 1] + rings[k]) / 2; a = (math.floor(s) + .5 - (.5 if k % 2 else 0)) * math.tau / n; w = math.hypot(u - math.cos(a) * m, v - math.sin(a) * m); R_ = (rings[k] - rings[k - 1]) * .36
            if lead(w - R_, .0065): return '100c10'
            if w < R_: return mix(C[(math.floor(s) + k * 2 + 2) % 6], 'ffffff', .30 + .25 * noise.noise((x * 20, y * 20, 1)))
        return mix(C[(math.floor(s) * (1 if k % 2 else 5) + k) % 6], 'ffffff' if noise.noise((x * 15, y * 15, 3)) > 0 else '000000', abs(noise.noise((x * 15, y * 15, 3))) * .5)
    paint(name, pick, .0052, q='8060ff', much=.05)


# ---- Dr Hamid Tehrani, counts rings under a microscope and names none of them, Shiraz ----

@face('Physics and science', polarised_crystals=dict(k=1))
def tehrani(name, o):
    start(.0, samples=32); r = random.Random('hamid'); S = [(r.uniform(-.6, .6), r.uniform(-.95, .95), r.random() * math.pi, r.random()) for _ in range(70)]; import colorsys
    def pick(x, y, d):
        u, v = x + noise.noise((x * 4, y * 4, 1)) * .05, y + noise.noise((x * 4, y * 4, 8)) * .05; D = min(((u - a) ** 2 + (v - b) ** 2, a, b, t_, h) for a, b, t_, h in S); f = math.atan2(v - D[2], u - D[1]); q = math.sqrt(D[0]); blade = abs(math.sin(f * 11 + noise.noise((x * 12, y * 12, 4)) * 2 + D[3] * 9)); cross = abs(math.sin(2 * (f + D[3] * .3))); h = (D[4] + q * 2.6 + blade * .12) % 1; c_ = colorsys.hsv_to_rgb(int(h * 30) / 30, .82, max(.06, (.25 + .75 * cross) * (.45 + .55 * blade))); return '%02x%02x%02x' % tuple(int(w * 15) * 17 for w in c_)
    paint(name, pick, q='ff80ff')


# ---- Marisol Vega, sews the night before the parade, Barranquilla ----

@face('Music scenes', sequin_gown=dict(k=1))
def mvega(name, o):
    start(.0, samples=32); s = .0315; C = ('ff2090', 'ff50b0', 'd010a0', 'a020d0')
    def pick(x, y, d):
        best = None; j0 = math.floor(y / (s * .62))
        for j in (j0 + 1, j0, j0 - 1):              # The row above lies on the one below
            i = round(x / s - (.5 if j % 2 else 0)); cx, cy = (i + (.5 if j % 2 else 0)) * s, j * s * .62; q = math.hypot(x - cx, y - cy) / (s * .60)
            if q < 1: best = (q, i, j, x - cx, y - cy)
        if best is None: return '200420'
        q, i, j, u, v = best; t_ = random.Random(i * 7919 + j * 104729); tilt = .5 + .5 * math.sin(i * .5 + j * .33 + noise.noise((i * .12, j * .12, 2)) * 7 + t_.random() * 1.4); shine = max(0, 1 - math.hypot(u + s * .16, v - s * .18) / (s * .34)); return mix(mix('280828', C[(i + j) % 4], .25 + tilt * .75), 'ffffff', shine * tilt * 1.2 + (tilt > .93) * .6 - (q > .86) * .5) if q < .93 else '180318'
    paint(name, pick, .0050, q='ff30b0', much=.06)
