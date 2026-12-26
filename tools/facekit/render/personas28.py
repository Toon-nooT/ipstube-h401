"""Makers who fill a digit to the edge (see personas.py)"""
from personas27 import *


def halo(name, q, much=.05, z=-.05, **box):
    """The light around a digit"""
    for R, m in ((.03, much), (.07, much * .4)): num(name, 'paytoneone', see_through(q, m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, z - R), **{'w': 1.03, 'h': 1.69, **box})


# ---- Sunita Rao, starts from the middle and stops when the lamp does, Mysuru ----

@face('Countries', mandala_glow=dict(k=1))
def srao(name, o):
    start(.0, samples=40); t = where(name, 'paytoneone', w=1.03, h=1.69); rect(0, 0, 9, 9, -.2, lamp('030108', 1), .001); C = ('ffd040', 'ff6830', 'ff2880', 'c040ff', '30c8ff', '40f0a0'); LI = {}
    for cx, cy, n0 in ((0, .46, 0), (0, -.46, 3)):
        for ring in range(1, 40):
            R = ring * .0245; n = 24 if ring < 6 else 48 if ring < 14 else 72 if ring < 24 else 96
            if ring < 3: n = 8 * ring
            for k in range(n):
                a = (k + (.5 if ring % 2 else 0)) * math.tau / n; w = R + math.cos(a * (8 if ring < 14 else 16)) * .010; x, y = cx + math.cos(a) * w, cy + math.sin(a) * w
                if (y > 0) != (cy > 0) or not t(x, y): continue
                big = k % max(1, n // 24) == 0; LI.setdefault((C[(ring // 2 + n0) % 6], 2.2 if big else 1.4), []).append((x, y, .0085 if big else .0055))
    for (q, m), P in LI.items():
        V, F = [], []
        for x, y, s in P: b = len(V); V += [(x + math.cos(k * math.tau / 10) * s, y + math.sin(k * math.tau / 10) * s, 0) for k in range(10)]; F.append(tuple(range(b, b + 10)))
        mesh('dots', V, F, lamp(q, m))
    num(name, 'paytoneone', lamp('180828', .8), depth=.001, bevel=0, at=(0, 0, -.02), w=1.03, h=1.69); halo(name, 'a030ff', .05); front(2.4)


# ---- Eilidh MacRae, finds them, tumbles them and puts a lamp behind, Tobermory ----

@face('Nature', glow_stones=dict(k=1))
def macrae(name, o):
    start(.0, samples=32); r = random.Random('eilidh'); t = where(name, 'paytoneone', w=1.03, h=1.69); g = .0060; A, B = field(t, g, 94, 154); S = []; F = {}
    for _ in range(9000):
        p = (r.uniform(-.62, .62), r.uniform(-.98, .98))
        if all(math.dist(p, q) > .088 for q in S): S.append(p)
    H = [r.choice(('18c8a0', '38a8e0', '88d848', 'f0b030', '20a0c0', '60e0b0')) for _ in S]; shade = lambda q, l: '%02x%02x%02x' % tuple(min(255, int(int(q[k:k + 2], 16) * l / 16) * 16 + (int(max(0, l - 1) * 5) * 24)) for k in (0, 2, 4))
    for (i, j), d in B.items():
        if d == 0: continue
        x, y = i * g, j * g; D = sorted((math.hypot(x - a, y - b), k) for k, (a, b) in enumerate(S))[:2]; e = min(D[1][0] - D[0][0], (d - 1.5) * g * 1.7); q = '04060a' if e < .013 else shade(H[D[0][1]], max(.45, min(1.28, .45 + (e - .013) / .058))); F.setdefault(q, []).append((x, y))
    rect(0, 0, 9, 9, -.2, lamp('010306', 1), .001); cells(F, g, 0, 1.0); halo(name, '30c0a0'); front(2.4)


# ---- Izel Cruz, weaves with what the sign shop throws out, Oaxaca ----

@face('Typography', neon_weave=dict(k=1))
def icruz(name, o):
    start(.0, samples=32); t = where(name, 'paytoneone', w=1.03, h=1.69); g = .0058; A, B = field(t, g, 97, 160); F = {}; W1 = ('ff2888', 'ff70b8', 'ffd0e8'); W2 = ('10b8e8', '60e0ff', 'd8fcff'); p = .094
    for (i, j), d in B.items():
        if d == 0: continue
        x, y = i * g, j * g; u, v = (x + y) * .7071, (y - x) * .7071; cu, cv = math.floor(u / p), math.floor(v / p); fu, fv = abs(u / p - cu - .5), abs(v / p - cv - .5); over = (cu + cv) % 2; f, along_ = (fu, fv) if over else (fv, fu); f2 = fv if over else fu; C = W1 if over else W2
        if f < .34: q = C[2] if f < .07 else C[1] if f < .19 else C[0]
        elif f2 < .34 and along_ > .43: q = (W2 if over else W1)[0]
        else: q = '06040c'
        F.setdefault('06040c' if d < 1.6 else q, []).append((x, y))
    rect(0, 0, 9, 9, -.2, lamp('030208', 1), .001); cells(F, g, 0, 1.05); halo(name, 'b050ff', .06); front(2.4)


# ---- Rolf Baumann, prints the sun with one screen and one ink, Offenbach ----

@face('Typography', halftone_sun=dict(k=1))
def baumann(name, o):
    start(.0, samples=40); t = where(name, 'paytoneone', w=1.04, h=1.70); rect(0, 0, 9, 9, -.2, lamp('050204', 1), .001); g = .0400; G = {}
    for j in range(-34, 35):
        for i in range(-24, 25):
            x, y = (i + j * .5 - (j // 2)) * g, j * g * .866
            if not t(x, y): continue
            d = math.hypot(x, (y - .15) * .8); s = g * (.17 + .34 * (.5 + .5 * math.cos(d * 13))); u = max(0, min(3, int((y + .88) / 1.76 * 4))); G.setdefault(u, []).append((x, y, s))
    for u, P in G.items():
        V, F = [], []
        for x, y, s in P: b = len(V); V += [(x + math.cos(k * math.tau / 20) * s, y + math.sin(k * math.tau / 20) * s, 0) for k in range(20)]; F.append(tuple(range(b, b + 20)))
        mesh('dots', V, F, lamp(('ff2858', 'ff5430', 'ff8c20', 'ffc828')[u], 1.5))
    halo(name, 'ff6020', .07); num(name, 'paytoneone', lamp('280a08', .8), depth=.001, bevel=0, at=(0, 0, -.02), w=1.04, h=1.70); front(2.4)


# ---- Marguerite Doyle, has painted the same rooftop two hundred evenings running, Chicago ----

@face('Travel', sunset_skyline=dict(k=1))
def doyle(name, o):
    start(.0, samples=32); r = random.Random('doyle'); t = where(name, 'paytoneone', w=1.03, h=1.69); g = .0058; A, B = field(t, g, 97, 160); F = {}; SKY = ('ffe080', 'ffb848', 'ff8838', 'f85848', 'd03870', '902888', '502080', '281868'); L1 = []; x = -.66
    while x < .66: w = r.uniform(.055, .115); L1.append((x, x + w, r.uniform(-.40, .16), r.uniform(-.62, -.28))); x += w
    for (i, j), d in B.items():
        if d == 0: continue
        x, y = i * g, j * g; k = max(0, min(7, int((y + .50 + noise.noise((x * 3, y * 14, 2)) * .10) / 1.36 * 8))); q = SKY[k]
        if math.hypot(x - .06, y + .10) < .235: q = 'fff8d0' if not (y < -.10 and int((y + 2) / .030) % 2) else SKY[0]
        for a, b, h, h2 in L1:
            if a <= x < b and y < h: q = '481858'
        for a, b, h, h2 in L1:
            if a + .03 <= x < b + .03 and y < h2 - .02 + .10: q = '140824'; q = 'ffd068' if (int((x - a) / .0195) % 2 and int((y + 2) / .034) % 2 and random.Random(int(x / .0195) * 71 + int((y + 2) / .034)).random() < .5) else q
        F.setdefault('0c0410' if d < 1.7 else q, []).append((x, y))
    rect(0, 0, 9, 9, -.2, lamp('030108', 1), .001); cells(F, g, 0, 1.0); halo(name, 'ff6048', .05); front(2.4)


# ---- Vittorio Sanna, holds the match and never watches the sky, Cagliari. He watches the faces ----

@face('Winter festivities', firework_bursts=dict(k=1))
def sanna(name, o):
    start(.0, samples=44); r = random.Random('vittorio' + name); t = where(name, 'paytoneone', w=1.03, h=1.69); rect(0, 0, 9, 9, -.2, lamp('010108', 1), .001); C = ('ffd040', 'ff4060', '40d8ff', '60ff90', 'ff70e0', 'ff9030', 'b080ff'); done = []
    for s in (.20, .155, .115, .08):
        for x, y in inside_points(t, r, s * 1.05, .012, 4000, 300):
            if any(math.dist((x, y), q[:2]) < (q[2] + s) * .62 for q in done): continue
            done.append((x, y, s))
    for x, y, s in done:
        q = r.choice(C); m, w = lamp(q, 2.0), lamp('fff8e0', 2.8); n = int(12 + s * 90); a0 = r.random()
        for ring, e0, e1 in ((0, .30, 1.0), (1, .14, .62)):
            for k in range(n if ring == 0 else n // 2):
                a = a0 + (k + ring * .5) * math.tau / (n if ring == 0 else n // 2); L_ = s * e1 * r.uniform(.88, 1.06); P = []
                for e in range(6): v = Vector((x + math.cos(a) * L_ * (e0 + (1 - e0) * e / 5), y + math.sin(a) * L_ * (e0 + (1 - e0) * e / 5) - (e / 5) ** 2 * s * .07, .002 * ring)); (P.append(v) if t(v.x, v.y) else None)
                if len(P) > 1: radii(tube(P, 1, m, res=1), lambda e, n_: .0012 + .0030 * e / n_); disc(P[-1].x, P[-1].y, .0062, .008, w, .001, 10)
        disc(x, y, s * .10, .006, w, .001, 16)
    num(name, 'paytoneone', lamp('0c0a24', .9), depth=.001, bevel=0, at=(0, 0, -.06), w=1.03, h=1.69); halo(name, '6060ff', .05, -.08); front(2.4)


# ---- Chiyo Hughes, sweeps up on the first of January and keeps every scrap, Swansea ----

@face('Feasts and special days', confetti_heap=dict(k=1))
def chughes(name, o):
    start(.05, samples=52); r = random.Random('chiyo' + name); rect(0, 0, 9, 9, -.09, c('08081a', rough=.9)); t = where(name, 'paytoneone', w=1.00, h=1.64); C = [c(q, rough=.45, coat=.4) for q in ('ff3050', 'ffd030', '30c8ff', '50e070', 'ff70c8', 'ff8828', 'a060ff', 'fff8f0')]; G = {k: ([], []) for k in range(8)}
    for n, (x, y) in enumerate(inside_points(t, r, .0165, .010, 16000, 2600)):
        a = r.random() * math.tau; u, w = Vector((math.cos(a), math.sin(a), r.uniform(-.35, .35))), Vector((-math.sin(a), math.cos(a), r.uniform(-.35, .35))); l, b = r.choice(((.030, .012), (.019, .019), (.024, .015))); p = Vector((x, y, r.uniform(0, .055))); V, F = G[r.randrange(8)]; k = len(V); V += [tuple(p + u * l * i + w * b * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F.append((k, k + 1, k + 2, k + 3))
    for k, (V, F) in G.items():
        if V: mesh('bits', V, F, C[k])
    studio_light('ffffff', much=240)
