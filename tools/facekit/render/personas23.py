"""Makers who leave a light on (see personas.py)"""
from personas22 import *


# ---- Halvard Moe, freezes lamps in blocks for the winter market, Tromso ----

@face('Winter festivities', ice_neon=dict(k=1))
def moe(name, o):
    start(.0, samples=56); r = random.Random('halvard' + name); t = where(name, 'paytoneone', w=1.04, h=1.70); rect(0, 0, 9, 9, -.3, c('02040a', rough=.8)); g = .0068; A, B = field(t, g, 86, 140); S = [(r.uniform(-.6, .6), r.uniform(-.95, .95)) for _ in range(150)]; F = {}; C = ('0c3c78', '1460a8', '2088d0', '40b0ec', '88d8fc', 'd8f8ff')
    for (i, j), d in B.items():
        if d == 0: continue
        x, y = i * g, j * g; D = sorted((x - a) ** 2 + (y - b) ** 2 for a, b in S)[:2]; e = math.sqrt(D[1]) - math.sqrt(D[0]); n = noise.noise((x * 4, y * 4, 2)); k = 5 if e < .006 or d < 1.8 else 4 if d < 3.2 else max(0, min(3, int(1.7 + n * 2.4 + (y + .8) * .5))); F.setdefault(C[k], []).append((x, y))
    cells(F, g, 0, .8)
    for p in strokes(name, .80, .84):
        o_ = dot(p); P = [o_ + Vector((math.cos(a) * .035, math.sin(a) * .035, .05)) for a in [k * math.tau / 30 for k in range(31)]] if o_ else [v + Vector((0, 0, .05)) for v in p]; tube(P, .013, lamp('ff4088', 2.6), res=5); tube([v + Vector((0, 0, .014)) for v in P], .0055, lamp('ffffff', 2.4), res=3); [tube([Vector((v.x, v.y, .02)) for v in P], .013 + R, see_through('ff2070', m), res=5) for R, m in ((.014, .14), (.032, .07), (.055, .035))]
    front(2.4)


# ---- Rosalind Achterberg, keeps a jar on the porch and opens it before bed, Ohio ----

@face('Nature', firefly_jar=dict(k=1))
def achterberg(name, o):
    start(.0, samples=48); r = random.Random('rosalind' + name); t = where(name, 'paytoneone', w=1.00, h=1.64); fade(-.4, ((0, '0a1c10'), (.6, '040c10'), (1, '02040c')), strength=.8); K = lamp('04100a', 1)
    for _ in range(150):                # Grass, in front of the night
        x = r.uniform(-.75, .75); h = r.uniform(.10, .34); b = r.gauss(0, .06); radii(tube([Vector((x + b * (k / 6) ** 2, -1.25 + h * k / 6, -.1)) for k in range(7)], 1, lamp(r.choice(('0c2c14', '08200f', '103818')), .7), res=1), lambda e, n: .007 * (1 - e / n) + .001)
    for x, y in inside_points(t, r, .037, .004, 9000, 900):
        q = r.choice(('d8ff40', 'f8ff70', 'b0f030', 'ffe860')); s = r.uniform(.006, .0115); disc(x, y, s, .01, lamp(q, 3.2), .001, 16); [disc(x, y, s * R, -.01 * R, see_through(q, m), .0004, 24) for R, m in ((2.0, .22), (3.4, .07), (5.5, .022))]
    for _ in range(16): x, y = r.uniform(-.65, .65), r.uniform(-1.0, 1.1); disc(x, y, .005, .01, lamp('c0e040', .9), .001, 12); disc(x, y, .016, 0, see_through('a0d030', .06), .0004, 20)
    front(2.4)


# ---- Captain Lindqvist, flies the last mail at midnight and knows every street from above, Malmo ----

@face('Travel', city_grid=dict(k=1))
def lindqvist(name, o):
    start(.0, samples=40); r = random.Random('lindqvist' + name); t = where(name, 'paytoneone', w=1.03, h=1.69); rect(0, 0, 9, 9, -.2, lamp('010206', 1), .001); g = .046; a0 = .32; C = ('ffb040', 'ffc868', 'ff9828', 'ffe0a0', 'fff4d8'); LI = {}
    def lampje(x, y, q, m, s): LI.setdefault((q, m), []).append((x, y, s))
    for i in range(-34, 35):
        for j in range(-34, 35):
            for u, v in ((1, 0), (0, 1)):
                if (u and j % 2 and r.random() < .5) or (v and i % 3 == 1 and r.random() < .5): continue
                for k in range(3):
                    x, y = (i + u * k / 3) * g, (j + v * k / 3) * g; X, Y = x * math.cos(a0) - y * math.sin(a0), x * math.sin(a0) + y * math.cos(a0)
                    if abs(X) > .7 or abs(Y) > 1.22: continue
                    big = (u and j % 4 == 0) or (v and i % 6 == 0)
                    if t(X, Y): lampje(X, Y, r.choice(C), 2.6 if big else 1.7, .0072 if big else .0052)
                    elif r.random() < (.16 if big else .05): lampje(X, Y, '806040', .35, .0036)
    for (q, m), P in LI.items():
        V, F = [], []
        for x, y, s in P: b = len(V); V += [(x + math.cos(k * math.tau / 8) * s, y + math.sin(k * math.tau / 8) * s, 0) for k in range(8)]; F.append(tuple(range(b, b + 8)))
        mesh('lamps', V, F, lamp(q, m))
    for R, m in ((.0, .035), (.03, .022), (.07, .010)): num(name, 'paytoneone', see_through('ff8020', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, -.05 - R), w=1.03, h=1.69)
    front(2.4)


# ---- Old Mrs Pham, folds one star for every wish the street has, Hoi An. Hangs them at dusk ----

@face('Winter festivities', star_lanterns=dict(k=1))
def pham(name, o):
    start(.0, samples=48); r = random.Random('pham' + name); fade(-.4, ((0, '100818'), (1, '03030c')), strength=.7); C = (('ffb030', 'fff0b0'), ('ff5038', 'ffd0a0'), ('ff8028', 'ffe8b0'), ('f04878', 'ffd0d8'))
    for i, v in enumerate(in_row(name, .148, .88, .90)):
        q, w = C[i % 4]; R, a0, z = .086, math.pi / 2 + r.gauss(0, .12), .02 + i * .004; P = [(v.x + math.cos(a0 + k * math.pi / 5) * (R if k % 2 == 0 else R * .46), v.y + math.sin(a0 + k * math.pi / 5) * (R if k % 2 == 0 else R * .46)) for k in range(10)]
        for k in range(10): x, y = P[k]; X, Y = P[(k + 1) % 10]; mesh('fold', [(v.x, v.y, z), (x, y, z), (X, Y, z)], [(0, 1, 2)], lamp(q if k % 2 else w, 1.25 if k % 2 else 1.0)); tube([Vector((v.x, v.y, z + .002)), Vector((x, y, z + .002))], .0022, lamp(w, 1.8), res=1)
        [disc(v.x, v.y, R * e, -.1 - e * .02 - i * .0003, see_through(q, m), .0004, 36) for e, m in ((1.02, .035), (1.12, .032), (1.24, .028), (1.38, .022), (1.55, .016), (1.75, .011), (2.0, .007))]
    front(2.4)
