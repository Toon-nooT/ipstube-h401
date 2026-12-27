"""Makers who turn the lights down first (see personas.py)"""
from personas28 import *


def paint(name, pick, g=.0058, w=1.03, h=1.69, q='ffffff', much=.05):
    """A digit coloured point by point: pick(x, y, how far inside) says how"""
    t = where(name, 'paytoneone', w=w, h=h); A, B = field(t, g, int(.56 / g) + 2, int(.90 / g) + 2); F = {}
    for (i, j), d in B.items():
        if d: F.setdefault(pick(i * g, j * g, d), []).append((i * g, j * g))
    rect(0, 0, 9, 9, -.2, lamp('010206', 1), .001); cells(F, g, 0, 1.05); halo(name, q, much, w=w, h=h); front(2.4)


def mix(a, b, u): u = max(0, min(1, u)); return '%02x%02x%02x' % tuple(int((int(a[k:k + 2], 16) * (1 - u) + int(b[k:k + 2], 16) * u) / 12) * 12 for k in (0, 2, 4))


# ---- Ragnhild Dahl, dyes with onion skins and one secret, Voss ----

@face('Countries', nordic_knit_glow=dict(k=1))
def dahl(name, o):
    start(.0, samples=32); R = ('....#....', '...###...', '..#####..', '.##.#.##.', '##..#..##', '.##.#.##.', '..#####..', '...###...', '....#....', '.........', '#.#.#.#.#', '.#.#.#.#.', '.........'); C = ('ff4838', 'fff0d8', '40b0e0'); s = .0215
    def pick(x, y, d):
        i, j = math.floor(x / s), math.floor(y / s); on = R[j % 13][i % 9] == '#'; u, v = x / s - i, y / s - j; k = (j // 13) % 2; leg = abs(abs(u - .5) * .9 - (v * .9 - .22)) < .30; q = C[1] if on else (C[0], 'c02838')[k] if (j % 13) < 9 else '1c5880'; return mix(q, '000000', 0 if leg else .55) if d > 1.5 else '100408'
    paint(name, pick, .0052, q='ff5040')


# ---- Demetrio Ruiz, chases the light down every street at five to nine, Seville ----

@face('Materials', liquid_gold=dict(k=1))
def druiz(name, o):
    start(.0, samples=32); S = ('201004', '6c3808', 'b86c10', 'f0a820', 'ffd860', 'fff8d0')
    def pick(x, y, d):
        h = lambda x, y: noise.noise((x * 3.2 + noise.noise((x * 2, y * 2, 4)) * 1.4, y * 3.2, 2)) + noise.noise((x * 7, y * 7, 6)) * .35; e = .012; b = min(1, d / 9); nx, ny = (h(x + e, y) - h(x - e, y)) / (2 * e), (h(x, y + e) - h(x, y - e)) / (2 * e); v = .5 + .22 * math.sin(nx * .9 + ny * 1.3 + 1) + .26 * math.sin(ny * 1.9 - nx * .7); v = v * (.55 + .45 * b) + (.18 if d < 3 else 0); k = max(0, min(4.99, v * 5.6 - .2)); return mix(S[int(k)], S[int(k) + 1], k % 1)
    paint(name, pick, q='ffb020', much=.06)


# ---- Siv Lindberg, photographs lichen on her knees, Umea ----

@face('Nature', lichen_glow=dict(k=1))
def slindberg(name, o):
    start(.0, samples=32); r = random.Random('siv'); S = []
    for s in (.105, .075, .052, .034):
        for _ in range(3000):
            p = (r.uniform(-.6, .6), r.uniform(-.95, .95))
            if all(math.dist(p, q[:2]) > (s + q[2]) * .84 for q in S): S.append((*p, s, r.randrange(4)))
    C = (('f0a020', 'ffe080'), ('60c088', 'd0ffd8'), ('e86830', 'ffc890'), ('48a0a0', 'c0fff0'))
    def pick(x, y, d):
        best = None
        for a, b, s, k in S:
            u = math.hypot(x - a, y - b)
            if u > s * 1.25: continue
            f = math.atan2(y - b, x - a); e = s * (1 + .13 * math.sin(f * 9 + a * 50) + .07 * math.sin(f * 17 + b * 70))
            if u < e and (best is None or u / e < best[0]): best = (u / e, k, f)
        if best is None: return '10180c' if d > 2 else '081008'
        u, k, f = best; ring = .5 + .5 * math.sin(u * 17 + math.sin(f * 11) * .8); return mix(mix(C[k][0], '100c04', .55), C[k][1], u * u * .75 + ring * .35 - (.35 if u > .94 else 0))
    paint(name, pick, q='80d080', much=.04)


# ---- Tomasz Wilk, blows glass with his eyes on the colour, never the shape, Krosno ----

@face('Materials', lava_glass=dict(k=1))
def wilk(name, o):
    start(.0, samples=32); S = ('180008', '700818', 'd01c10', 'ff5808', 'ffa820', 'fff080', 'ffffe8')
    def pick(x, y, d):
        b = min(1, d / 26); v = b * .95 + noise.noise((x * 3, y * 3, 3)) * .28 + noise.noise((x * 9, y * 9, 7)) * .09; g_ = (.30 if abs(noise.noise((x * 2.2 + 3, y * 5, 9))) < .035 and d > 5 else 0); k = max(0, min(5.99, (v + g_) * 5.4 + .6)); return mix(S[int(k)], S[int(k) + 1], k % 1)
    paint(name, pick, q='ff3808', much=.08)


# ---- Yewande Cole, prints on indigo by lamplight, Abeokuta ----

@face('Countries', adire_blue=dict(k=1))
def wcole(name, o):
    start(.0, samples=32); s = .196
    def pick(x, y, d):
        if d < 2.2: return 'e8f4ff'
        i, j = math.floor(x / s), math.floor(y / s); u, v = x - (i + .5) * s, y - (j + .5) * s; r_ = math.hypot(u, v); f = math.atan2(v, u); k = (i + j) % 3; edge = max(abs(u), abs(v)) > s * .455
        on = edge and (int((x + y) / .012) % 2 == 0) or not edge and ((k == 0 and (int(r_ / .0135) % 2 == 0 and r_ < s * .43)) or (k == 1 and abs(r_ - s * (.24 + .16 * math.cos(f * 6))) < .010) or (k == 1 and r_ < .016) or (k == 2 and (abs((abs(u) + abs(v)) - s * .38) < .009 or abs((abs(u) + abs(v)) - s * .20) < .009 or r_ < .013)))
        return mix('d0e8ff', '80b8f0', abs(noise.noise((x * 30, y * 30, 2)))) if on else mix('1428a0', '2048d8', .5 + noise.noise((x * 5, y * 5, 5)))
    paint(name, pick, .0054, q='3060ff', much=.06)


# ---- Neve Gallagher, listens to the ice settle before she steps on it, Donegal ----

@face('Winter festivities', deep_ice=dict(k=1))
def gallagher(name, o):
    start(.0, samples=32); r = random.Random('neve'); K = []
    for _ in range(26):
        x, y, a = r.uniform(-.55, .55), r.uniform(-.9, .9), r.random() * math.tau; P = [(x, y)]
        for _ in range(r.randrange(8, 26)): a += r.gauss(0, .30); x += math.cos(a) * .035; y += math.sin(a) * .035; P.append((x, y))
        K.append((P, r.uniform(.004, .009)))
    seg = [(P[k], P[k + 1], w) for P, w in K for k in range(len(P) - 1)]; bub = [(r.uniform(-.55, .55), r.uniform(-.9, .9), r.choice((.006, .010, .016))) for _ in range(110)]
    def pick(x, y, d):
        b = min(1, d / 30); v = .22 + (1 - b) * .42 + noise.noise((x * 2.5, y * 2.5, 1)) * .30; near = 9
        for (a, b1), (c1, d1), w in seg:
            if abs(x - a) > .06 or abs(y - b1) > .06: continue
            ux, uy = c1 - a, d1 - b1; u = max(0, min(1, ((x - a) * ux + (y - b1) * uy) / (ux * ux + uy * uy))); near = min(near, math.hypot(x - a - u * ux, y - b1 - u * uy) / w)
        if near < 1: return 'f4ffff'
        if near < 3.4: v += .34 * (3.4 - near) / 2.4
        for a, b1, s in bub:
            q = math.hypot(x - a, y - b1)
            if q < s: v = max(v, .95 if q > s * .55 else .55)
        return mix(mix('021838', '0c80c8', v * 1.7), 'c8f8ff', v * 1.5 - .75)
    paint(name, pick, q='30a0ff', much=.06)
