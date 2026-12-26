"""Makers who wait until it's dark, and until it freezes (see personas.py)"""
from personas11 import *


def night(low, high, z=-3, to=28): [rect(0, -1.2 + i * .06, 2, .062, z, lamp('%02x%02x%02x' % tuple(int(u + (v - u) * min(1, i / to)) for u, v in zip(low, high)), 1)) for i in range(41)]


def lines(items, m, r=.002, res=1):
    """Many thin lines as one thing"""
    cu = bpy.data.curves.new('lines', 'CURVE'); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = '3D', r, res
    for p in items:
        s = cu.splines.new('POLY'); s.points.add(len(p) - 1)
        for i, v in enumerate(p): s.points[i].co = (v[0], v[1], v[2], 1); s.points[i].radius = v[3] if len(v) > 3 else 1
    cu.materials.append(m); return link(bpy.data.objects.new('lines', cu))


# ---- Marguerite Sol, night pilot, Dakar to Lyon. The towns below spell things if you're tired enough ----

@face('Travel', night_flight=dict(k=1))
def sol(name, o):
    start(.0, samples=40); r = random.Random('sol' + name); rect(0, 0, 12, 12, -1, c('02040a')); S = strokes(name, .98, .98); far = random.Random('land')
    for n in range(26): x, y = far.uniform(-.68, .68), far.uniform(-1.18, 1.18); spots([(x + far.gauss(0, .022), y + far.gauss(0, .022), far.uniform(.0014, .0030)) for _ in range(16)], -.2, lamp('c07828', .55), 6)
    for hexa, k, wide, dens, s in (('ff9a30', 2.0, .050, 7, .0040), ('ffc860', 4.0, .026, 6, .0045), ('fff4d0', 8, .011, 2, .0050)): spots([(v.x + r.gauss(0, wide), v.y + r.gauss(0, wide), s * r.uniform(.6, 1.4)) for p in S for v in p for _ in range(dens)], .001 * k, lamp(hexa, k), 7)
    roads = []
    for p in S:
        for j in range(4, len(p), 11):   # Roads out of town, dotted with lamps
            a = r.random() * 7; x, y = p[j].x, p[j].y; q = []
            for _ in range(r.randrange(8, 22)): a += r.gauss(0, .16); x += math.cos(a) * .011; y += math.sin(a) * .011; q.append((x, y, .0022))
            roads += q
    spots(roads, .0005, lamp('ff9030', 1.8), 6); halo(S, 'ff8820', ((.15, .010), (.10, .022), (.06, .035))); front(2.4)


# ---- Halvard Lie, sits on the jetty, Lofoten. Says the moon writes better than he does ----

@face('Nature', moon_glitter=dict(k=1))
def lie(name, o):
    start(.0, samples=40); r = random.Random('lie' + name); rect(0, 0, 12, 12, -1, c('02060e')); t = where(name, 'paytoneone', w=1.06, h=1.74); out = {k: [] for k in range(3)}; dim = []
    y = -1.2
    while y < 1.2:
        x = -.74 + r.uniform(0, .04); near = (1.2 - y) / 2.4
        while x < .74:
            ln = r.uniform(.018, .058) * (.7 + .8 * near); h = r.uniform(.0030, .0058) * (.7 + .7 * near); q = [(x, y, .001 * r.random(), .15)] + [(x + ln * k / 4, y + math.sin(k * .8) * .003, .001, 1) for k in (1, 2, 3)] + [(x + ln, y, .001, .15)]
            if t(x + ln / 2, y) and t(x + ln * .1, y) and t(x + ln * .9, y): out[r.choice((0, 0, 1, 1, 2))].append((q, h))
            elif r.random() < .30: dim.append((q, h * .6))
            x += ln + r.uniform(.004, .018)
        y += .0165
    for k, (hexa, s) in enumerate((('fff8e0', 5), ('d8e8ff', 3.2), ('90b8f0', 1.7))): lines([p for p, _ in out[k]], lamp(hexa, s), .0052, 2)
    lines([p for p, _ in dim], lamp('1c3c68', .8), .0030); front(2.4)


# ---- Hassan Idrissi, punches lanterns, Marrakech. Eleven thousand holes, and he knows when one is missing ----

@face('Countries', punched_lantern=dict(k=1))
def idrissi(name, o):
    start(.03, samples=52); r = random.Random('hassan'); M = bump(material(color=hexcolor('7a4a20'), metal=1, rough=.36), 40, .35, 5, .01); rect(0, 0, 9, 9, -.01, M); t = where(name, 'paytoneone', w=1.02, h=1.66); hot, warm, small = [], [], []; g = .047
    for j in range(-30, 31):
        for i in range(-18, 19):
            x, y = (i + (.5 if j % 2 else 0)) * g, j * g * .866
            if abs(x) > .72 or abs(y) > 1.22: continue
            if t(x, y): hot.append((x, y, .0165))
            elif (i + j) % 2 == 0 or not any(t(x + a * g, y + b * g) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): small.append((x, y, .0048))
    spots(hot, .003, lamp('ffb038', 5), 8); spots([(x, y, s * .55) for x, y, s in hot], .004, lamp('fff0c0', 9), 8); spots(small, .003, lamp('d05c10', 1.3), 8)
    for x, y, s in hot:
        if r.random() < .5: torus(s * 1.12, .0022, M, 12, 5).location = (x, y, .002)
    for s_, m in ((.030, .05), (.045, .02)): spots([(x, y, s_) for x, y, _ in hot], .006 + s_ * .01, see_through('ff9020', m), 14)
    L((-2.4, 2.6, 2.6), 60, 'ffd0a0', .6, 1.8); L((2.6, -1, 2.4), 24, '6080ff', .6, 2); front(2.4)


# ---- Aleksi Niemi, walks home from the late shift, Oulu. Somebody has to be first ----

@face('Winter festivities', snow_steps=dict(k=1))
def niemi(name, o):
    start(.05, samples=56); r = random.Random('aleksi' + name); S = strokes(name, .92, .92); D = []
    for p in S:
        js = every(p, .088) if len(p) > 6 else [0]
        for i, j in enumerate(js): d, n = along(p, j); D.append((p[j] + n * (.036 if i % 2 else -.036) * (len(p) > 6), d))
    N = 300; W, H = 1.5, 2.5; v, f = [], []; near = [(q.x, q.y, d.x, d.y) for q, d in D]
    for b in range(int(N * H / W) + 1):
        y = -H / 2 + b * W / N; row = [q for q in near if abs(q[1] - y) < .11]
        for a in range(N + 1):
            x = -W / 2 + a * W / N; z = noise.noise((x * 2.2, y * 2.2, 0)) * .035 + noise.noise((x * 24, y * 24, 5)) * .0022
            for qx, qy, dx, dy in row:
                ex, ey = x - qx, y - qy
                if abs(ex) > .11: continue
                e, w = ex * dx + ey * dy, -ex * dy + ey * dx; k1 = (e - .022) ** 2 / .036 ** 2 + w ** 2 / .0255 ** 2; k2 = (e + .040) ** 2 / .021 ** 2 + w ** 2 / .0205 ** 2; k = min(k1, k2)
                if k < 1: z = min(z, -.062 + (.010 if int((e + 1) / .0095) % 2 else 0))
                elif k < 1.9: z += .012 * (1.9 - k)
            v.append((x, y, z))
    n = N + 1; f = [(i, i + 1, i + 1 + n, i + n) for b in range(int(N * H / W)) for i in range(b * n, b * n + N)]; mesh('snow', v, f, material(color=(.72, .82, 1), rough=.6), True)
    L((-2.6, 1.9, 1.15), 66, '90b4ff', .3); L((2.8, -1.6, 1.0), 26, 'ffb060', .5); L((0, 0, 7), 6, '4070d0', 4); front(2.4)


# ---- Vera Morozova, never scrapes her windows, Yakutsk. Would you scrape a painting? ----

@face('Winter festivities', frost_ferns=dict(k=1))
def morozova(name, o):
    start(.0, samples=44); r = random.Random('vera' + name); night((10, 26, 64), (3, 7, 24), -1); t = where(name, 'paytoneone', w=1.04, h=1.72); out = {0: [], 1: [], 2: []}
    def fern(x, y, a, ln, lv, bend):
        q = []; n = max(3, int(ln / .010))
        for i in range(n):
            if not t(x, y): break
            q.append((x, y, .002 * lv, 1.1 - i / n)); a += bend / n; x += math.cos(a) * .010; y += math.sin(a) * .010
            if lv < 2 and i > 1 and i % (3 if lv == 0 else 2) == 0:
                for s in (-1, 1): fern(x, y, a + s * r.uniform(.75, 1.0), (ln * .42 if lv == 0 else ln * .45) * (1 - i / n * .75), lv + 1, s * -.35)
        if len(q) > 1: out[lv].append(q)
    e = thin(rim(t, .03), .085)
    for x, y in e:                   # From the edge inwards, as on glass
        a = max((k * math.tau / 16 for k in range(16)), key=lambda q: sum(t(x + math.cos(q) * s, y + math.sin(q) * s) for s in (.03, .08, .14, .2))); fern(x + math.cos(a) * .012, y + math.sin(a) * .012, a + r.gauss(0, .25), r.uniform(.22, .40), 0, r.gauss(0, .9))
    for lv, (hexa, k, w) in enumerate((('ffffff', 2.6, .0050), ('d0e8ff', 1.7, .0032), ('90c0ff', 1.1, .0020))): lines(out[lv], lamp(hexa, k), w, 1)
    num(name, 'paytoneone', see_through('3080e0', .16), depth=.002, bevel=0, at=(0, 0, -.05), w=1.04, h=1.72); spots([(x, y, r.uniform(.004, .008)) for x, y in rim(t, .012)], .004, lamp('e8f4ff', 1.8), 6); front(2.4)


# ---- Greta Holzer, carves villages for shop windows, Erzgebirge. The church is always too big ----

@face('Winter festivities', winter_village=dict(k=1))
def holzer(name, o):
    start(.05, samples=52); r = random.Random('greta' + name); rect(0, 0, 9, 9, -.08, bump(c('0a1836', rough=.8), 5, .6, 6, .04)); W = [c(q, rough=.8) for q in ('8c3422', 'a8682c', '4a5a78', '7c2c3c', '3c6858')]; N = c('f0f6ff', rough=.8); G = lamp('ffc040', 3.2); D = c('24140c', rough=.8)
    for i, v in enumerate(in_row(name, .165)):
        z = .03 + i * .006; w, h = r.uniform(.100, .118), r.uniform(.070, .088); m = W[r.randrange(5)]; x, y = v.x, v.y; rect(x, y - .030, w, h, z + .02, m, .05, 0, .002); top = y - .030 + h / 2; roof = r.uniform(.050, .066); sheet([(x - w / 2, top), (x + w / 2, top), (x, top + roof * .9)], z + .02, m, .05)
        for s in (-1, 1): a = math.atan2(roof, w / 2); ln = math.hypot(roof, w / 2) + .022; rect(x + s * (w / 4 + .003), top + roof / 2 + .006, ln, .024, z + .036, N, .078, -s * a, .009)
        if r.random() < .5: rect(x + w * .24, top + roof * .86, .018, .044, z + .012, D, .02); rect(x + w * .24, top + roof * .86 + .024, .025, .011, z + .016, N, .028, 0, .004)
        for s in (-1, 1): rect(x + s * w * .25, y - .024, .024, .028, z + .023, G, .004); rect(x + s * w * .25, y - .024, .003, .028, z + .025, D, .002)
        rect(x, y - .050, .022, .042, z + .023, D, .004); disc(x, top + .016, .0085, z + .023, G, .003, 16); ball((x, y - .072, z + .01), 1, N, (w * .62, .014, .035), 3) if False else turned((x, y - .076, z + .006), N, (w * .64, .015, .034), 0)
    L((-2.2, 2.6, 3.0), 120, 'c0d8ff', .5, 1.8); L((2.6, -.3, 2.6), 50, 'ffb070', .6, 2); surroundings('ffffff a0c0ff 6080c0', .6, 2); front(2.4)


# ---- Dieter Voss, sold lamps in 1974 and still has one of each, Essen ----

@face('Eras', fibre_lamp=dict(k=1))
def voss(name, o):
    start(.0, samples=44); r = random.Random('dieter' + name); rect(0, 0, 12, 12, -2, c('030208')); t = where(name, 'paytoneone', w=1.04, h=1.62); P = [(x, y + .10) for x, y in inside_points(t, r, .034, .012, 14000, 900)]; hue = lambda y: ('ff30a0', 'c040ff', '5060ff', '20b0ff', '30f0d0')[max(0, min(4, int((y + .85) / 1.9 * 5)))]; F = {}
    for x, y in P: F.setdefault(hue(y + r.gauss(0, .12)), []).append((x, y))
    for q, v in F.items():
        spots([(x, y, .0075) for x, y in v], .02, lamp('ffffff', 3.5), 8); spots([(x, y, .0125) for x, y in v], .015, lamp(q, 3.2), 10); spots([(x, y, .024) for x, y in v], .010, see_through(q, .12), 12)
        lines([[(x * (u ** 1.7) + .03 * r.uniform(-1, 1) * (1 - u), -1.16 + (y + 1.16) * (1 - (1 - u) ** 1.45), -.4 * (1 - u) - .05) for u in [k / 9 for k in range(10)]] for x, y in v[::2]], lamp(q, .16), .0011)
    cylinder((0, -1.19, -.2), .13, .12, material(color=(.7, .7, .74), metal=1, rough=.2), (math.pi / 2, 0, 0), 40); L((-1.5, 0, 3), 30, 'c0a0ff', 1); front(2.4)


# ---- Mina Park, flies four hundred drones and no fireworks, Busan. The dogs thank her ----

@face('Feasts and special days', drone_show=dict(k=1))
def park(name, o):
    start(.0, samples=44); r = random.Random('mina'); night((30, 22, 70), (2, 3, 14), -3, 22); t = where(name, 'paytoneone', w=1.0, h=1.46); C = ('20f0ff', '40a0ff', '9060ff', 'ff50c0'); F = {q: [] for q in C}
    for j in range(-20, 21):
        for i in range(-12, 13):
            x, y = (i + (.5 if j % 2 else 0)) * .056, j * .0485
            if t(x, y): F[C[max(0, min(3, int((.75 - y) / 1.5 * 4)))]].append((x, y + .22))
    for q, v in F.items(): spots([(x, y, .0082) for x, y in v], .01, lamp('ffffff', 3), 10); spots([(x, y, .0150) for x, y in v], .008, lamp(q, 3), 12); [spots([(x, y, R) for x, y in v], .006 - R * .02, see_through(q, m), 14) for R, m in ((.026, .10), (.042, .035))]; spots([(x + r.gauss(0, .004), -1.02 - (y + .55) * .075, .006) for x, y in v], .02, see_through(q, .30), 6)
    K, G = lamp('05060c', 1), lamp('ffc060', 1.2); x = -.72
    while x < .72:                   # The city looks up
        w, h = r.uniform(.05, .11), r.uniform(.05, .20); rect(x + w / 2, -1.0 + h / 2, w - .004, h, .05, K, .01); spots([(x + .012 + a * .016, -.99 + b * .018, .0032) for a in range(int(w / .016) - 1) for b in range(int(h / .018)) if r.random() < .35], .06, G, 4); x += w
    rect(0, -1.12, 2, .24, -.5, lamp('0a0c24', 1), .01); front(2.4)
