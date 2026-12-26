"""Makers who look at what a thing is made of (see personas.py)"""
from personas19 import *


def field(t, g, nx, ny, most=99):
    """For every cell of a grid how far it is to the digit, and how far inside of it: in cells"""
    I = range(-nx, nx + 1); J = range(-ny, ny + 1); on = {(i, j): t(i * g, j * g) for j in J for i in I}; A = {k: 0 if v else most for k, v in on.items()}; B = {k: most if v else 0 for k, v in on.items()}
    for grid in (A, B):
        for o_ in (1, -1):
            for j in J[::o_]:
                for i in I[::o_]:
                    m = grid[(i, j)]
                    for a, b, w in ((-1, 0, 1), (0, -1, 1), (-1, -1, 1.41), (1, -1, 1.41)): m = min(m, grid.get((i + a * o_, j + b * o_), most) + w)
                    grid[(i, j)] = m
    return A, B


def cells(F, g, z=0, strength=1.0):
    """Little squares, by colour"""
    for q, L_ in F.items():
        v, f = [], []; e = g * .505
        for x, y in L_: b = len(v); v += [(x - e, y - e, z), (x + e, y - e, z), (x + e, y + e, z), (x - e, y + e, z)]; f.append((b, b + 1, b + 2, b + 3))
        if v: mesh('cells', v, f, lamp(q, strength))


# ---- Gemma Stein, saws them open and holds her breath, Idar-Oberstein ----

@face('Nature', agate_bands=dict(k=1))
def stein(name, o):
    start(.0, samples=32); r = random.Random('gemma' + name); t = where(name, 'paytoneone', w=1.04, h=1.70); g = .0070; A, B = field(t, g, 78, 126); C = ('5a1c10', 'c8481c', 'f08838', 'fce0b0', 'e86020', '8c2c14', 'fcb868', 'fff4e0', 'd85020', 'f0a050', '702010', 'fcd090'); F = {}
    for (i, j), d in B.items():
        if d == 0: continue
        n = noise.noise((i * .022, j * .022, 3)) * 3.2; k = d + n * min(1, d / 8); q = '1c1424' if d < 2.2 else C[int(max(0, k) * .52) % 12]; F.setdefault(q, []).append((i * g, j * g))
    rect(0, 0, 12, 12, -.02, lamp('07050c', 1), .001); cells(F, g, 0, 1.0); num(name, 'paytoneone', see_through('ffffff', .02), depth=.001, bevel=0, at=(0, 0, .01), w=1.04, h=1.70); front(2.4)


# ---- Captain Efua Mensah, draws the coasts nobody has walked yet, Cape Coast ----

@face('Travel', island_chart=dict(k=1))
def mensah(name, o):
    start(.0, samples=32); t = where(name, 'paytoneone', w=.98, h=1.62); g = .0085; A, B = field(t, g, 82, 142); r = random.Random('efua'); F = {}; seas = ('1c6c90', '14567c', '0e4468', '0a3454', '072744', '051c34'); land = ('ecd898', '9cc850', '6cac3c', '4a9034', '7c7440', '9c8c68', 'c8c0b0', 'fcfcff')
    for (i, j), d in A.items():
        n = noise.noise((i * .05, j * .05, 2)) * 2.4 + noise.noise((i * .15, j * .15, 5)) * 1.1
        if d > 0: k = int(max(0, d + n) / 3.6); q = seas[min(5, k)] if (d + n) % 3.6 > .75 or k > 5 else '2c86ac' if k < 2 else seas[max(0, min(5, k - 1))]
        else: k = B[(i, j)] + n * 1.1; q = land[max(0, min(7, int(k / 2.9)))]
        F.setdefault(q, []).append((i * g, j * g))
    cells(F, g, 0, 1.0); front(2.4)


# ---- Turbo Terry, wrote it in eighteen lines, Sheffield, 1993. Nobody believed the frame rate ----

@face('Old computers', pixel_flames=dict(k=1))
def terry(name, o):
    start(.0, samples=32); r = random.Random('terry' + name); t = where(name, 'paytoneone', w=.98, h=1.50); g = .0215; nx, ny = 33, 57; I = {(i, j) for j in range(-ny, ny + 1) for i in range(-nx, nx + 1) if t(i * g, j * g + .13)}; H = {(i, j): 0 for j in range(-ny, ny + 1) for i in range(-nx, nx + 1)}; P = ('050308', '1c0508', '3c0808', '6c0c08', '9c1808', 'c83008', 'e85008', 'f87810', 'fca020', 'fcc838', 'fcec80', 'ffffe8')
    for _ in range(70):
        N = {}
        for j in range(-ny, ny + 1):
            for i in range(-nx, nx + 1): b = H.get((i + r.choice((-1, 0, 0, 1)), j - 1), 0); N[(i, j)] = max(0, b - r.choice((0, 1, 1, 2))) if (i, j) not in I else r.choice((9, 10, 10, 11, 11))
        H = N
    F = {}
    for (i, j), k in H.items(): F.setdefault(P[k], []).append((i * g, j * g))
    cells(F, g, 0, 1.15); front(2.4)


# ---- Loic Le Goff, lays floors you don't dare to walk on, Nantes ----

@face('Materials', parquet_chevron=dict(k=1))
def legoff(name, o):
    start(.05, samples=52); r = random.Random('loic' + name); rect(0, 0, 9, 9, -.24, c('08090c', rough=.8)); box = dict(w=1.03, h=1.70); num(name, 'paytoneone', c('2a160a', rough=.5), depth=.16, bevel=.006, at=(0, 0, -.18), **box); t = where(name, 'paytoneone', w=1.02, h=1.69); C = [material(color=hexcolor(q), rough=.28, coat=.6) for q in ('c88848', 'a86830', 'e0a860', '8a5024', 'd89850', 'b87838')]; G = {k: ([], []) for k in range(6)}; g = .0062; col, wide = .172, .062
    for j in range(-140, 141):
        for i in range(-86, 87):
            x, y = i * g, j * g
            if not t(x, y): continue
            c_ = math.floor(x / col); u = x - c_ * col; v = y - (u if c_ % 2 else col - u) * .8; b = math.floor(v / wide); edge = u < .0045 or v - b * wide < .0060
            if edge: continue
            k = random.Random(c_ * 91 + b * 7 + 5).randrange(6); V, F = G[k]; n = len(V); e = g * .51; V += [(x - e, y - e, 0), (x + e, y - e, 0), (x + e, y + e, 0), (x - e, y + e, 0)]; F.append((n, n + 1, n + 2, n + 3))
    for k, (V, F) in G.items(): mesh('wood', V, F, bump(C[k], 26, .5, 6, .008, (1, 7, 1))) if V else None
    studio_light('fff0d8', much=230)


# ---- Bronagh Kelly, has walked it a thousand times and still counts the sides, Bushmills ----

@face('Nature', basalt_glow=dict(k=1))
def kelly(name, o):
    start(.0, samples=56); r = random.Random('bronagh' + name); rect(0, 0, 9, 9, -.3, c('040304', rough=1)); box = dict(w=1.02, h=1.68); num(name, 'paytoneone', lamp("ff5a10", 2.0), depth=.01, bevel=0, at=(0, 0, -.12), **box); t = where(name, 'paytoneone', w=1.04, h=1.70); K = [bump(c(q, rough=.85), 24, .7, 7, .012) for q in ('34363c', '2a2c32', '40434a')]; g = .094
    for j in range(-14, 15):
        for i in range(-8, 9):
            x, y = (i + (.5 if j % 2 else 0)) * g, j * g * .866
            if sum(t(x + math.cos(a) * .035, y + math.sin(a) * .035) for a in [q * math.tau / 6 for q in range(6)]) + 2 * t(x, y) < 5: continue
            h = r.uniform(.0, .075); s = .0492; q = cylinder((x + r.gauss(0, .002), y + r.gauss(0, .002), h - .07), s, .14, K[r.randrange(3)], (0, 0, math.pi / 6 + r.gauss(0, .03)), 6, bevel=.004)
    for R, m in ((.05, .05), (.09, .018)): num(name, 'paytoneone', see_through('ff4000', m), depth=.001, bevel=0, offset=R * .5, at=(0, 0, -.2 - R * .1), **box)
    L((-2.4, 2.4, 3.0), 210, 'ffe8d8', .4, 1.8); L((2.6, -.4, 2.6), 60, '80a0ff', .5, 2); front(2.4)


# ---- Sanna Virtanen, walks the shore after storms, Hanko. Every pocket of every coat ----

@face('Nature', beach_pebbles=dict(k=1))
def virtanen(name, o):
    start(.05, samples=52); r = random.Random('sanna' + name); rect(0, 0, 9, 9, -.08, c('0a0d12', rough=.9)); t = where(name, 'paytoneone', w=1.03, h=1.70); C = [bump(c(q, rough=.4, coat=.3), 40, .15, 5, .005) for q in ('d8d0c4', 'a8b4bc', '788894', 'c49878', 'e8e4dc', '9c7c68', '5c6c78', 'b8a890')]; done = []
    for s in (.062, .048, .036, .026, .018):
        for x, y in inside_points(t, r, s * 1.8, s * .72, 5000, 900):
            if any(math.dist((x, y), q[:2]) < (q[2] + s) * .93 for q in done): continue
            done.append((x, y, s)); q = lump(r, x, y, 0, s * 1.26, C[r.randrange(8)], .14, r.random() * 60); q.scale = (1.05, r.uniform(.72, .95), .55)
    studio_light('ffffff', much=240)


# ---- Jin Park, solders until the sun is up, Seoul. The whole street knows which window ----

@face('Nerd things', led_strip=dict(k=1))
def jpark(name, o):
    start(.0, samples=48); rect(0, 0, 9, 9, -.14, c('040508', rough=.9)); T_ = c('e8ecf0', rough=.5); K = c('c89848', rough=.4, metal=.8); S = strokes(name, .94, .94); total = sum(len(p) for p in S); done = 0
    for si, p in enumerate(S):
        z = Vector((0, 0, .008 * si))
        if len(p) > 6:
            for i in range(0, len(p) - 3, 3): a, b = p[i], p[min(i + 3, len(p) - 1)]; d = (b - a).normalized(); bar((a + b) / 2 + z - Vector((0, 0, .03)), d, (b - a).length + .006, .072, .006, c('14181e', rough=.6), 0)
        for j in (every(p, .066) if len(p) > 6 else [0]):
            d, n = along(p, j); h = rainbow((done + j) / total * .86 + .0); v = p[j] + z; bar(v, d, .034, .034, .02, T_, .003); disc(v.x, v.y, .0125, v.z + .002, lamp(h, 5), .001, 18); disc(v.x, v.y, .0060, v.z + .004, lamp('ffffff', 8), .001, 14); [bar(v + d * .034 + n * s * .020 - Vector((0, 0, .026)), d, .010, .012, .004, K, 0) for s in (-1, 1)]
            for R, m in ((.030, .55), (.058, .16), (.10, .05), (.15, .018)): disc(v.x, v.y, R, .03 + R * .05 + (j % 7) * .0002, see_through(h, m), .0004, 26)
        done += len(p)
    L((0, 0, 4), 10, 'a0b0ff', 2); front(2.4)


# ---- Walter Hodd, one on two and two on one, Stoke. Four hundred on a good day ----

@face('Everyday life', brick_stack=dict(k=1))
def hodd(name, o):
    start(.05, samples=52); r = random.Random('walter' + name); rect(0, 0, 9, 9, -.24, c('0a0b10', rough=.9)); box = dict(w=1.03, h=1.71); num(name, 'paytoneone', bump(c('a89c8c', rough=1), 120, .9, 3, .008), depth=.14, bevel=.004, at=(0, 0, -.16), **box); t = where(name, 'paytoneone', w=1.03, h=1.71); C = [bump(c(q, rough=.92), 70, .8, 5, .010) for q in ('a83c24', '943420', 'b84a2c', '7c2c1c', 'c05c38')]; w, h = .138, .057
    for j in range(-16, 17):
        for i in range(-6, 7):
            x0 = (i + (.5 if j % 2 else 0)) * w - w / 2 + .004; y = j * h; run = None; m = C[r.randrange(5)]; z = r.uniform(.006, .016); n = 23
            for k in range(n + 1):
                x = x0 + (w - .009) * k / n; ok = k < n and t(x, y - h * .34) and t(x, y + h * .34)
                if ok and run is None: run = x
                if not ok and run is not None:
                    if x - run > .016: rect((run + x) / 2, y, x - run, h - .010, z, m, .03, 0, .003)
                    run = None
    studio_light('fff0e0', much=230)


# ---- Poppy Lane, can't leave a sheet of it alone, Slough ----

@face('Everyday life', bubble_wrap=dict(k=1))
def lane(name, o):
    start(.05, samples=56); r = random.Random('poppy' + name); rect(0, 0, 9, 9, -.10, c('060a14', rough=.5)); t = where(name, 'paytoneone', w=1.04, h=1.71); C = [material(color=hexcolor(q), rough=.06, coat=1, emit=hexcolor(q), strength=.22) for q in ('58b8f0', '78c8f8', '48a0e0')]; F = material(color=hexcolor('2c70a8'), rough=.15, coat=1); num(name, 'paytoneone', F, depth=.01, bevel=0, at=(0, 0, -.02), w=1.04, h=1.71); g = .077
    for j in range(-16, 17):
        for i in range(-9, 10):
            x, y = (i + (.5 if j % 2 else 0)) * g, j * g * .866
            if t(x, y) and sum(t(x + math.cos(a) * .030, y + math.sin(a) * .030) for a in [q * math.tau / 8 for q in range(8)]) >= 7: ball((x, y, -.008), .0335, C[r.randrange(3)], (1, 1, .62), 4)
    studio_light('ffffff', much=230)
