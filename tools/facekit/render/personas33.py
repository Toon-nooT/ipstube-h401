"""Makers who think big: one or a few large things with every digit (see personas.py)"""
from personas32 import *
from things import things, put, cut, torus, round_

R0 = random.Random(1)


def thing(word):
    round_[0] = 18
    try: return things([word], R0)[0]
    finally: round_[0] = 5
def nr(name): return int(name) if name in '0123456789' else {'colon': 10, 'am': 11, 'pm': 12}.get(name, 13)
def of(name, words): return words[nr(name) % len(words)]


def sky(stops, z=-1.4, strength=.9): return fade(z, stops, -1.2, 1.2, strength)
def daylight(warm='fff4e0', cold='c0d8ff', much=260):
    L((-2.2, 2.8, 4.0), much, warm, 1.2, 2.6); L((2.8, .4, 3.4), much * .30, cold, 1.6, 2.6); surroundings('ffffff ffe8c8 c8d8ff', .9, 2); front(2.4)


# ---- Tallulah Marsh, draws the ones that look back at you, Perth ----

ZOO = ('lion', 'giraffe', 'elephant', 'tiger_face', 'zebra', 'koala', 'hippopotamus', 'fox', 'panda', 'bear', 'owl', 'monkey_face', 'frog')

@face('Animals', big_zoo=dict(k=1))
def tmarsh(name, o):
    start(.05, samples=56); rect(0, 0, 9, 9, -.7, c('0c1428', rough=1)); C = ('ffb020', 'ff6838', '40c8a0', 'ff4878', '58a8ff', 'a070ff', 'ff8858', '30b8d8', '78d048', 'f8c838')
    num(name, 'chelaone', shiny(C[nr(name) % 10], .18), depth=.26, bevel=.05, at=(0, -.24, -.05), w=1.02, h=1.36)
    if name != 'space': put(thing('e:' + of(name, ZOO)), (0, .74, -.02), .66, (0, 0, 0))
    daylight()


# ---- Commander Jo Bright, packed one suitcase and a camera, Baikonur ----

SPACE = ('ringed_planet', 'rocket', 'astronaut', 'flying_saucer', 'comet', 'satellite', 'alien', 'full_moon', 'sun', 'rocket')

@face('Space', big_orbit=dict(k=1))
def jobright(name, o):
    start(.05, samples=56); r = random.Random('jo' + name); rect(0, 0, 9, 9, -1.4, lamp('03051a', 1), .001)
    for _ in range(80): x, y = r.uniform(-.7, .7), r.uniform(-1.2, 1.2); disc(x, y, r.choice((.0035, .005, .008)), -1.3, lamp('ffffff', r.uniform(.4, 1.5)), .001, 8)
    num(name, 'zendots', c('f4f6fc', rough=.3, coat=.8), depth=.24, bevel=.04, w=.98, h=1.60, at=(0, 0, -.12))
    if name != 'space': put(thing('e:' + of(name, SPACE)), (0, -.82, .1) if name == 'colon' else (.20 if nr(name) % 2 else -.20, -.62 if nr(name) % 3 else .60, .30), .58 if name == 'colon' else .72, (0, 0, .25 if nr(name) % 2 else -.25))
    daylight('fff0e0', '6080ff', 230)


# ---- Benedetta Fiori, grows one flower a year and it's always this one, Imola ----

@face('Nature', giant_sunflower=dict(k=1))
def fiori(name, o):
    start(.05, samples=60); r = random.Random('benedetta'); sky(((0, '2070c8'), (1, '60b8f8'))); G = [c(q, rough=.6) for q in ('2c8030', '3c9838')]; P = [c(q, rough=.5, coat=.2) for q in ('ffc010', 'ffd030', 'ffa808')]
    for ring, (n, l, w, z) in enumerate(((16, .70, .15, -.10), (16, .62, .15, .0), (16, .54, .14, .08))):
        for k in range(n):
            a = (k + ring * .5) * math.tau / n; u = Vector((math.cos(a), math.sin(a) * 1.28, 0)); q = ball((u.x * l, u.y * l, z), 1, P[(k + ring) % 3], (.30, w * .62, .035), 4); q.rotation_euler = (0, r.gauss(0, .10), math.atan2(u.y, u.x))
    ball((0, 0, .02), 1, bump(c('381c0c', rough=.9), 60, .8, 4, .02), (.50, .66, .14), 5)
    for k in range(260): a = k * 2.39996; q = .036 * math.sqrt(k); x, y = q * math.cos(a) * .82, q * math.sin(a) * 1.08; ball((x, y, .02 + .14 * math.sqrt(max(0, 1 - (x / .5) ** 2 - (y / .66) ** 2))), .017, c(('5c3010', '7c4414')[k % 2], rough=.7), sub=2)
    num(name, 'spicyrice', shiny('fffaf0', .25, .12), depth=.09, bevel=.025, at=(0, 0, .16), w=.66, h=.88); daylight()


# ---- Pepper Lowe, runs the stall by the big wheel, Blackpool ----

@face('Children', giant_lollipop=dict(k=1))
def plowe(name, o):
    start(.05, samples=60); C = (('ff3070', 'fff4f8'), ('20b8f0', 'fffce0'), ('ff8a10', 'fff8e0'), ('50c838', 'f8ffe8'), ('a050f0', 'ffe8ff'))[nr(name) % 5]; sky(((0, 'ff9cc8'), (1, 'ffd8a8'))); cylinder((0, -1.0, -.12), .055, 1.2, shiny('fffaf4', .2), (math.pi / 2, 0, 0)); cylinder((0, .16, -.16), .60, .16, shiny(C[1], .1), verts=96, bevel=.05); m = shiny(C[0], .1)
    for arm in range(5): radii(tube([Vector((math.cos(a + arm * math.tau / 5) * q, .16 + math.sin(a + arm * math.tau / 5) * q, -.06)) for q, a in ((.03 + .55 * k / 30, k / 30 * 3.4) for k in range(31))], 1, m, res=5), lambda e, n: .012 + .050 * e / n)
    num(name, 'modak', shiny('ffffff', .15, .15), depth=.10, bevel=.03, at=(0, .16, .02), w=.72, h=.86); num(name, 'modak', c('40103c', rough=.5), depth=.06, bevel=.02, offset=.030, at=(0, .16, .0), w=.72, h=.86); daylight()


# ---- Tomas Arrieta, follows the noise and carries the ladder, Iquitos ----

JUNGLE = ('parrot', 'tiger_face', 'frog', 'monkey', 'snake', 'butterfly', 'sloth', 'leopard', 'lizard', 'gorilla', 'flamingo')

def big_leaf(at, a, l, w, m, m2, curl=.25):
    u = Vector((math.cos(a), math.sin(a), 0)); n = Vector((-u.y, u.x, 0)); V, F = [], []
    for i in range(13):
        e = i / 12; q = w * math.sin(math.pi * e ** .75) ** .8
        for j in range(-3, 4): V.append(tuple(Vector(at) + u * l * e + n * q * j / 3 + Vector((0, 0, -curl * e * e + .05 * abs(j) / 3 * (1 if j else 0) + (.012 if (i % 2) else 0) * abs(j) / 3))))
    for i in range(12):
        for j in range(6): b = i * 7 + j; F.append((b, b + 1, b + 8, b + 7))
    mesh('leaf', V, F, m, True); tube([Vector(at) + u * l * e + Vector((0, 0, -curl * e * e + .012)) for e in (0, .25, .5, .75, .97)], .010, m2, res=3)

@face('Nature', jungle_window=dict(k=1))
def arrieta(name, o):
    start(.05, samples=60); r = random.Random('tomas' + name); sky(((0, '063828'), (.6, '0c6840'), (1, '40a858')), strength=.8); M = [c(q, rough=.35, coat=.5) for q in ('1c8038', '28a048', '0c6038', '58b830', '107058')]; V_ = c('b0e878', rough=.5)
    for k in range(14): a = r.random() * math.tau; big_leaf((math.cos(a) * -.9, math.sin(a) * -1.5, -.75), a + r.gauss(0, .3), r.uniform(.8, 1.2), r.uniform(.18, .28), M[r.randrange(5)], V_)
    num(name, 'hanaleifill', shiny('ffc828', .16, .10), depth=.24, bevel=.05, at=(0, .08, -.25), w=1.0, h=1.42)
    for k, (x, y, a, l) in enumerate(((-.85, -1.30, .95, 1.0), (.85, -1.35, 2.15, 1.0), (-.95, 1.05, -.55, .72), (.95, 1.20, -2.55, .72), (.0, -1.45, 1.75, .72), (-.35, -1.5, 1.3, .7))): big_leaf((x, y, .22), a + r.gauss(0, .08), l, .21, M[(k * 2 + 1) % 5], V_)
    if name != 'space': put(thing('e:' + of(name, JUNGLE)), (.30 if nr(name) % 2 else -.30, -.74, .42), .60)
    daylight('fff0c0', '80ffc0', 250)


# ---- Nerida Cole, holds her breath for four minutes and her pencil for five, Cairns ----

SEA = ('octopus', 'tropical_fish', 'turtle', 'blowfish', 'dolphin', 'crab', 'squid', 'shark', 'lobster', 'spouting_whale', 'shrimp')

@face('Animals', big_reef=dict(k=1))
def ncole(name, o):
    start(.05, samples=60); r = random.Random('nerida' + name); sky(((0, '042858'), (.55, '0878b0'), (1, '50d8e8')), strength=.95); num(name, 'knewave', shiny('ffe8b0', .2, .12), depth=.26, bevel=.06, at=(0, .12, -.25), w=1.0, h=1.44); C = [bump(c(q, rough=.6), 60, .5, 3, .01) for q in ('ff5878', 'ff9048', 'b050d8', 'ffc040')]
    for k in range(9):          # Corals in front, along the bottom
        x = -.66 + k * .165 + r.gauss(0, .02); m = C[k % 4]
        for j in range(5): a = math.pi / 2 + (j - 2) * .30 + r.gauss(0, .08); l = r.uniform(.22, .40); b = Vector((x, -1.24, .12 + (k % 2) * .10)); radii(tube([b, b + Vector((math.cos(a), math.sin(a), 0)) * l * .5, b + Vector((math.cos(a + .2), math.sin(a + .2), 0)) * l], 1, m, res=6), lambda e, n: (.040, .032, .026)[e])
    for _ in range(12): x, y, s = r.uniform(-.62, .62), r.uniform(-.6, 1.15), r.uniform(.02, .05); ball((x, y, .2), s, material(color=hexcolor('d0f8ff'), rough=.02, glass=.9, ior=1.1), sub=3)
    if name != 'space': put(thing('e:' + of(name, SEA)), (.26 if nr(name) % 2 else -.26, -.52, .36), .70, (0, 0, .1 if nr(name) % 2 else -.1))
    daylight('e8fcff', '60c0ff', 250)


# ---- Odette Blanchard, never measures anything and is always right, Lyon ----

@face('Food', giant_doughnuts=dict(k=1))
def blanchard(name, o):
    start(.05, samples=60); r = random.Random('odette' + name); rect(0, 0, 9, 9, -.35, c('30103c', rough=1)); D = bump(c('d89048', rough=.7), 30, .3, 3, .01); I = [shiny(q, .12) for q in ('ff70a8', '6c3818', 'fff4e8', '78d0f0', 'ffd048')]; S = [c(q, rough=.3, coat=.5) for q in ('ff3050', 'ffe040', '40d070', '40a0ff', 'ffffff')]
    for i, v in enumerate(in_row(name, .305, .74, .80)):
        k = r.randrange(5); a = torus(.108, .062, D, 40, 16); a.location = (v.x, v.y, i * .006); b = torus(.108, .0625, I[(i * 2 + nr(name)) % 5], 40, 16); b.location = (v.x, v.y, .016 + i * .006); b.scale = (1.0, 1.0, .92)
        for _ in range(16): f, q = r.random() * math.tau, .108 + r.uniform(-.036, .036); p = Vector((v.x + math.cos(f) * q, v.y + math.sin(f) * q, .014 + i * .006 + math.sqrt(max(0, .0625 ** 2 - (q - .108) ** 2)))); g_ = r.random() * 6; u = Vector((math.cos(g_), math.sin(g_), 0)) * .013; tube([p - u, p + u], .0048, S[r.randrange(5)], res=3)
    daylight()


# ---- Hugo Lindgren, wraps it so well that nobody dares, Gothenburg ----

@face('Winter festivities', giant_present=dict(k=1))
def hlindgren(name, o):
    start(.05, samples=56); C = (('d81830', 'ffe8b0'), ('107848', 'ffd040'), ('1848a8', 'f0f4ff'), ('8028a0', 'ffc0f0'), ('e87810', 'fff4d8'))[nr(name) % 5]; rect(0, 0, 9, 9, -.8, c('0c1024', rough=1)); m, w = c(C[0], rough=.4, coat=.6), shiny(C[1], .15); rect(0, -.16, 1.12, 1.56, .10, m, .7, 0, .04); rect(0, .52, 1.20, .26, .16, m, .8, 0, .03); rect(0, .52, .22, .27, .175, w, .8, 0, .01)
    for s in (1, -1): q = torus(.17, .062, w, 40, 14); q.location = (s * .20, .86, .06); q.scale = (1.15, .82, 1.5); q.rotation_euler = (0, s * -.25, s * .55)
    ball((0, .76, .12), .10, w, (1, .8, .9)); num(name, 'oleoscript', w, depth=.09, bevel=.03, at=(0, -.24, .10), w=.86, h=1.12); daylight()
