"""Makers who look through things, and two with pets (see personas.py)"""
from personas24 import *


# ---- Isolde Faber, leaves the lens out of focus on purpose, Dusseldorf. The city looks kinder ----

@face('Travel', bokeh_lights=dict(k=1))
def faber(name, o):
    start(.0, samples=40); r = random.Random('isolde' + name); t = where(name, 'paytoneone', w=.98, h=1.62); rect(0, 0, 9, 9, -.3, lamp('020208', 1), .001); C = ('ff9830', 'ffc850', 'ff5040', '40c8ff', 'ff60b0', 'fff0c0', '60ffb0')
    for k, (x, y) in enumerate(inside_points(t, r, .052, .012, 9000, 900)):
        q = r.choice(C); s = r.choice((.034, .044, .056)); disc(x, y, s, k * .0004, see_through(q, .55), .0002, 40); a = torus(s, .0028, see_through(q, .8), 44, 6); a.location = (x, y, k * .0004 + .0002)
    for _ in range(16): x, y = r.uniform(-.7, .7), r.uniform(-1.2, 1.2); disc(x, y, r.uniform(.03, .07), -.1, see_through(r.choice(C), .035), .0002, 40)
    front(2.4)


# ---- Teun Mulder, turns the tube once and writes down what he saw, Zwolle ----

@face('Mathematics', kaleidoscope=dict(k=1))
def mulder(name, o):
    start(.0, samples=32); t = where(name, 'paytoneone', w=1.03, h=1.69); g = .0064; A, B = field(t, g, 88, 144); F = {}; C = ('140828', '5010a0', 'c01890', 'ff4060', 'ff9030', 'ffe060', '30e0c0', '1080e0'); s = .46
    for (i, j), d in B.items():
        if d == 0: continue
        x, y = i * g, j * g; row = round(y / (s * .866)); X = x - (s / 2 if row % 2 else 0); X -= round(X / s) * s; Y = y - row * s * .866; a = math.atan2(Y, X) % (math.pi / 3); a = min(a, math.pi / 3 - a); q = math.hypot(X, Y); u, v = q * math.cos(a), q * math.sin(a); f = math.sin(u * 46) + math.sin(v * 70 + 1) + math.sin((u + v * 1.7) * 38 + 2) + math.sin(q * 60); k = int((f + 4) / 8 * 7.99); e = '08040f' if d < 1.8 else C[k]; F.setdefault(e, []).append((x, y))
    rect(0, 0, 9, 9, -.2, lamp('030208', 1), .001); cells(F, g, 0, 1.0)
    for R, m in ((.03, .04), (.07, .016)): num(name, 'paytoneone', see_through('c040ff', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, -.05 - R), w=1.03, h=1.69)
    front(2.4)


# ---- Oona Byrne, grows them in a cellar under a violet lamp, Galway ----

@face('Nature', fern_glow=dict(k=1))
def byrne(name, o):
    start(.0, samples=44); r = random.Random('oona' + name); rect(0, 0, 9, 9, -.2, lamp('010503', 1), .001); C = ('b8ff60', '58f070', '20d080', '18a870')
    for si, p in enumerate(strokes(name, .84, .88)):
        o_ = dot(p)
        if o_:
            for k in range(9): a = k * math.tau / 9; u = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-u.y, u.x, 0)); radii(tube([o_ + u * e * .085 for e in (0, .5, 1)], 1, lamp(C[k % 3], 1.8), res=2), lambda e, n: (.006, .010, .001)[e])
            continue
        N = len(p); tube([v + Vector((0, 0, .01)) for v in p], .0075, lamp('e0ffa0', 1.8), res=3)
        for n_, j in enumerate(every(p, .034)):
            d, n = along(p, j); L_ = .125 * (.72 + .28 * math.sin(math.pi * min(1, j / N * 1.0 + .08)))
            for s in (1, -1):
                u = (n * s + d * .55).normalized(); w = Vector((-u.y, u.x, 0)); b = p[j]; m = lamp(C[(n_ + (s > 0)) % 4], 1.5); radii(tube([b + u * L_ * e + d * L_ * .22 * e * e for e in (0, .35, .7, 1)], 1, m, res=2), lambda e, q: (.0034, .0030, .0022, .0006)[e])
                for e in (.25, .42, .58, .74, .88):
                    c_ = b + u * L_ * e + d * L_ * .22 * e * e; l = .030 * (1.15 - e)
                    for z in (1, -1): radii(tube([c_, c_ + (w * z + u * .5).normalized() * l * .6, c_ + (w * z + u * .8).normalized() * l], 1, m, res=1), lambda f, q: (.0028, .0046, .0006)[f])
        for R, m in ((.06, .07), (.11, .03), (.16, .012)): tube([Vector((v.x, v.y, -.1)) for v in p], R, see_through('20c060', m), res=5)
    front(2.4)


# ---- Mina Sorensen, counts them every night and always gets a different number, Odense ----

@face('Animals', bunny_row=dict(k=1))
def msorensen(name, o):
    start(.05, samples=52); r = random.Random('mina' + name); rect(0, 0, 9, 9, -.09, c('0c1024', rough=1)); B = [c(q, rough=.8) for q in ('f4ece4', 'c89870', 'a8a4b0', 'ecd0a8')]; P = c('f8a0b0', rough=.7); K = c('08060a', rough=.15, coat=1)
    for i, v in enumerate(in_row(name, .138, .64, .66)):
        o_ = v + Vector((0, 0, .02 + i * .004)); m = B[(i * 3) % 4]; a = r.gauss(0, .12); ball(o_, .058, m, (1.06, .94, .75), 4)
        for s in (1, -1):
            f = a + s * (.22 + r.random() * .14); u = Vector((math.sin(f), math.cos(f), 0)); e = o_ + Vector((s * .024, .040, -.004)); q = turned(e + u * .046, m, (.0175, .054, .012), -f, 3); q = turned(e + u * .044 + Vector((0, 0, .007)), P, (.0095, .040, .008), -f, 3); ball(o_ + Vector((s * .024, .006, .040)), .0085, K, sub=3); ball(o_ + Vector((s * .022, .009, .0475)), .0026, lamp('ffffff', 1.4), sub=2); ball(o_ + Vector((s * .012, -.018, .036)), .0155, m, (1, .85, .7), 3)
        ball(o_ + Vector((0, -.009, .050)), .0068, P, (1.3, .8, .7), 2)
    studio_light('fff0e4', much=230); front(1.80)


# ---- Augustin Mbeki, hears which one is which, Kwazulu-Natal. In the dark, from the bath ----

@face('Animals', frog_row=dict(k=1))
def mbeki(name, o):
    start(.05, samples=52); r = random.Random('augustin' + name); rect(0, 0, 9, 9, -.09, c('04140e', rough=.5, coat=.4)); B = [shiny(q, .22, .05) for q in ('58d830', '30b848', 'a0e030', 'ff7020')]; W = c('f8f8e0', rough=.4); K = c('060606', rough=.1, coat=1); G = shiny('ffc820', .1, .3)
    for i, v in enumerate(in_row(name, .136, .64, .66)):
        o_ = v + Vector((0, 0, .02 + i * .004)); m = B[(i * 3) % 4]; ball(o_, .062, m, (1.10, .82, .7), 4); ball(o_ + Vector((0, -.022, .006)), .050, W, (1.05, .62, .8), 3)
        for s in (1, -1): e = o_ + Vector((s * .034, .042, .012)); ball(e, .024, m, sub=3); ball(e + Vector((0, 0, .010)), .0185, G, sub=3); ball(e + Vector((0, 0, .022)), .0095, K, (1.25, .8, .8), 3); [tube([o_ + Vector((s * .050, -.034, .010)), o_ + Vector((s * (.064 + q * .010), -.054 - (1 - abs(q)) * .006, .012))], .0060, m, res=3) for q in (-1, 0, 1)]
        tube([o_ + Vector((math.sin(a) * .040, -.004 - math.cos(a) * .012, .046 - abs(a) * .010)) for a in [k * .28 - 1.12 for k in range(9)]], .0026, c('183010', rough=.5), res=2)
    studio_light('f0ffe8', much=240); front(1.80)


# ---- Salvador Quiroga, two sheets of lines and a steady hand, Mendoza ----

@face('Mathematics', moire_rings=dict(k=1))
def quiroga(name, o):
    start(.0, samples=32); t = where(name, 'paytoneone', w=1.03, h=1.69); g = .0058; nx, ny = 120, 208; F = {}; IN = ('200810', '8c1040', 'ff3058', 'ffa040', 'fff0b0'); OUT = ('020308', '04060e', '060a16', '08101f', '0a1428')
    for j in range(-ny, ny + 1):
        for i in range(-nx, nx + 1):
            x, y = i * g, j * g; a = math.sin(math.hypot(x + .22, y - .30) * 88); b = math.sin(math.hypot(x - .24, y + .34) * 88); v = (a * b + 1) / 2 * .65 + (a + b + 2) / 4 * .35; F.setdefault((IN if t(x, y) else OUT)[min(4, int(v * 5))], []).append((x, y))
    cells(F, g, 0, 1.0)
    for R, m in ((.03, .05), (.07, .02)): num(name, 'paytoneone', see_through('ff3060', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, .02), w=1.03, h=1.69)
    front(2.4)
