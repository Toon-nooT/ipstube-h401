"""Makers from the crypt, the harbour and the television workshop (see personas.py)"""
from personas16 import *


# ---- Osgood Grimm, sexton, Whitby. Everything goes back where he found it ----

@face('Horror', old_bones=dict(k=1))
def grimm(name, o):
    start(.05, samples=56); r = random.Random('osgood' + name); rect(0, 0, 9, 9, -.12, bump(c('0e0a0c', rough=1), 12, .9, 8, .05)); B = [bump(c(q, rough=.6), 22, .35, 6, .012) for q in ('efe4c8', 'e6d8b8', 'f4ecd6')]
    for si, p in enumerate(strokes(name, .90, .90)):
        if len(p) < 6 or name == 'colon': m = sum(p, Vector()) / len(p); [ball(m + Vector((x, y, 0)), .048, B[0], sub=3) for x, y in ((-.034, .026), (.034, .026), (-.034, -.026), (.034, -.026))]; ball(m, .046, B[0], sub=3); continue
        js = every(p, .30)
        for k, (a, b) in enumerate(zip(js, js[1:])):
            u, v = p[a], p[b]; d = (v - u).normalized(); n = Vector((-d.y, d.x, 0)); z = Vector((0, 0, .02 * si + .012 * (k % 2))); u, v = u + d * .034 + z, v - d * .034 + z; m = B[(k + si) % 3]; q = tube([u.lerp(v, f / 8) for f in range(9)], 1, m, res=7); [s.__setattr__('radius', .030 + .016 * abs(f / 4 - 1) ** 2.4) for f, s in enumerate(q.data.splines[0].points)]
            for e, w in ((u, -1), (v, 1)): [ball(e + d * w * .012 + n * h * .030, .040, m, (1, 1, .9), 3) for h in (-1, 1)]
    studio_light('fff0d8')


# ---- Zahra Fathy, re-wraps what the museum unwrapped, Luxor. Always leaves room to see ----

@face('Horror', mummy_wrap=dict(k=1))
def fathy(name, o):
    start(.05, samples=56); r = random.Random('zahra' + name); rect(0, 0, 9, 9, -.40, c('0a0808', rough=1)); box = dict(w=1.02, h=1.68); num(name, 'paytoneone', c('241a12', rough=1), depth=.22, bevel=.03, at=(0, 0, -.25), **box); t = where(name, 'paytoneone', w=1.04, h=1.70); W = [bump(c(q, rough=.9), 90, .6, 3, .008) for q in ('d8c8a0', 'c8b488', 'e4d6b4', 'b8a478')]; n = 0
    for k in range(-26, 27):             # Strip over strip, each a little askew
        a = r.gauss(.16 if k % 2 else -.10, .07); d = Vector((math.cos(a), math.sin(a), 0)); o_ = Vector((0, k * .056 + r.gauss(0, .006), 0)); run = []
        for e in range(-75, 76):
            v = o_ + d * e * .010
            if t(v.x, v.y): run.append(v)
            if (not t(v.x, v.y) or e == 75) and len(run) > 3:
                z = -.012 + (k % 3) * .006 + r.uniform(0, .004); h = r.uniform(.029, .035); u = Vector((-d.y, d.x, 0)); pts = [(v + u * h * (1 + .10 * noise.noise(v * 40))) for v in run] + [(v - u * h * (1 + .10 * noise.noise(v * 40 + Vector((7, 0, 0))))) for v in reversed(run)]; sheet([(q.x, q.y) for q in pts][::-1], z, W[n % 4], .012); n += 1; run = []
    P = [q for q in inside_points(t, r, .5, .115, 4000, 1)]
    for x, y in P: disc(x, y, .098, .0165, c('0c0806'), .002, 40).scale = (1, .52, 1); [(ball((x + s * .040, y, .018), .0185, lamp('ffe040', 4), (1, 1, .5), 3), disc(x + s * .040, y, .036, .026, see_through('ffb020', .30), .0004, 24)) for s in (-1, 1)]
    studio_light('fff0d0')


# ---- Lilith Moor, never dusts, Bran. Everyone in the house has a corner of their own ----

@face('Horror', spider_web=dict(k=1))
def moor(name, o):
    start(.0, samples=44); r = random.Random('lilith' + name); night((26, 14, 44), (4, 2, 10), -1); t = where(name, 'paytoneone', w=1.03, h=1.70); W = lamp('e8e4ff', 1.5); T_ = lamp('b0a8e0', .8); num(name, 'paytoneone', lamp('0c0716', 1), depth=.002, bevel=0, at=(0, 0, -.02), w=1.03, h=1.70); spots([(x, y, .0085) for x, y in rim(t, .009)], .002, lamp('f4f0ff', 1.9), 8); H = inside_points(t, r, .30, .055, 6000); far, ring, dew = [], [], []
    for x, y in H:
        n = 15; ends = []
        for k in range(n):
            a = k * math.tau / n + r.gauss(0, .06); R = .0
            while R < .34 and t(x + math.cos(a) * R, y + math.sin(a) * R) and all(math.dist((x + math.cos(a) * R, y + math.sin(a) * R), h) > R for h in H if h != (x, y)): R += .006
            ends.append((a, R)); far.append([(x, y, 0), (x + math.cos(a) * R, y + math.sin(a) * R, 0)])
        for f in range(1, 9):
            R = f * .026
            for (a, A), (b, B_) in zip(ends, ends[1:] + ends[:1]):
                if R < A and R < B_: b = b + math.tau if b < a else b; m = (a + b) / 2; s = R * .90; ring.append([(x + math.cos(a) * R, y + math.sin(a) * R, .001), (x + math.cos(m) * s, y + math.sin(m) * s, .001), (x + math.cos(b) * R, y + math.sin(b) * R, .001)]); dew += [(x + math.cos(a) * R, y + math.sin(a) * R, .0040)] if r.random() < .28 else []
    lines(far, W, .0030, 1); lines(ring, T_, .0024, 1); spots(dew, .004, lamp('ffffff', 4), 8); front(2.4)


# ---- Mei-Ling Tan, does the books faster than the machine, Malacca. The machine has stopped asking ----

@face('Old computers', abacus_beads=dict(k=1))
def tan(name, o):
    start(.05, samples=52); r = random.Random('meiling' + name); rect(0, 0, 9, 9, -.10, c('0c0806', rough=.7)); t = where(name, 'paytoneone', w=1.05, h=1.72); gx, gy = .084, .068; R = [shiny(q, .14) for q in ('e02818', 'd02010')]; D = material(color=hexcolor('3a2014'), rough=.3, coat=.8); S = material(color=hexcolor('d8a850'), metal=1, rough=.3)
    lines([[(i * gx, -1.3, 0), (i * gx, 1.3, 0)] for i in range(-9, 10)], S, .0065, 3)
    for j in range(-18, 19):
        for i in range(-8, 9):
            x, y = i * gx, j * gy; m = R[(i + j) % 2] if t(x, y) else D
            if m is D and (i * 7 + j * 3) % 5 == 0: continue
            q = ball((x, y, 0), 1, m, (.0400, .0325, .036), 3)
    studio_light('fff0d8')


# ---- Bosun Karl Dahlgren, counts links when he can't sleep, Gothenburg ----

@face('Travel', anchor_chain=dict(k=1))
def dahlgren(name, o):
    start(.05, samples=56); r = random.Random('karl' + name); rect(0, 0, 9, 9, -.14, bump(c('06141e', rough=.35, coat=.4), 9, .5, 5, .03)); M = [bump(material(color=hexcolor(q), metal=1, rough=.30), 26, .35, 6, .010) for q in ('b8bcc4', 'a8a4a0', 'c4c0b8')]
    for si, p in enumerate(strokes(name, .94, .94)):
        js = every(p, .098) if len(p) > 6 and name != 'colon' else [0, len(p) // 2]
        for k, (a, b) in enumerate(zip(js, js[1:])):
            u, v = p[a], p[b]; d = (v - u); d = d.normalized() if d.length > .01 else Vector((0, 1, 0)); n = Vector((-d.y, d.x, 0)); m = (u + v) / 2 + Vector((0, 0, .014 * si)); w = n if k % 2 == 0 else (n * .25 + Vector((0, 0, .97))); l_, h = .050, .036
            tube([m + d * (l_ * (1 if math.cos(f) > 0 else -1) * (abs(math.cos(f)) > .02) * .55 + math.cos(f) * .036) + w * math.sin(f) * h for f in [e * math.tau / 28 for e in range(28)]], .0165, M[(k + si) % 3], closed=True, res=5)
    studio_light('ffffff', 'ffb878')


# ---- Rex Fenwick, repairs sets nobody makes any more, Bradford. Still hits them first ----

@face('Old computers', tv_static=dict(k=1))
def fenwick(name, o):
    start(.0, samples=36); r = random.Random('rex' + name); rect(0, 0, 12, 12, -1, c('030305')); t = where(name, 'paytoneone', w=1.05, h=1.72); g = .0128; L_ = {k: ([], []) for k in ('ffffff', 'c8d0e0', '8890a8', '404658', '14161e', '0a0b10')}; K = list(L_)
    for j in range(-94, 95):
        y = j * g; tear = .030 * math.sin(y * 60) if abs(y - .42) < .045 else 0; i = -56
        while i < 57:
            n = r.choice((1, 1, 2, 3)); x = i * g; lit = t(x + tear, y); q = r.choices(K, (6, 6, 4, 1, 0, 0) if lit else (0, 0, .25, 1.3, 5, 7))[0]; v, f = L_[q]; b = len(v); v += [(x, y, 0), (x + g * n * .96, y, 0), (x + g * n * .96, y + g * .70, 0), (x, y + g * .70, 0)]; f.append((b, b + 1, b + 2, b + 3)); i += n
    for q, k in zip(K, (2.0, 1.5, 1, 1, 1, 1)): mesh('static', *L_[q], lamp(q, k))
    num(name, 'paytoneone', see_through('6090ff', .10), depth=.001, bevel=0, at=(0, 0, .01), w=1.05, h=1.72); front(2.4)


# ---- Dr. Anneli Koskinen, looks for warm things in cold places, Tampere. Mostly it's foxes ----

@face('Physics and science', thermal_view=dict(k=1))
def koskinen(name, o):
    start(.0, samples=36); r = random.Random('anneli' + name); t = where(name, 'paytoneone', w=1.04, h=1.70); C = ('060418', '0c0a38', '1c1070', '4010a0', '8010a0', 'c01880', 'e83848', 'ff7018', 'ffb010', 'ffe850', 'fffce0'); g = .0135; F = {q: ([], []) for q in C}; D = {}
    for j in range(-92, 93):
        for i in range(-53, 54): D[(i, j)] = 0 if t(i * g, j * g) else 99
    for go in (1, -1):                   # How far every spot is from the cold, and how far from the digit
        pass
    ins = {k: (99 if v == 0 else 0) for k, v in D.items()}
    for grid in (D, ins):
        for order in (1, -1):
            for j in range(-92, 93)[::order]:
                for i in range(-53, 54)[::order]:
                    m = grid[(i, j)]
                    for a, b, w in ((-1, 0, 1), (0, -1, 1), (-1, -1, 1.41), (1, -1, 1.41)): m = min(m, grid.get((i + a * order, j + b * order), 99) + w)
                    grid[(i, j)] = m
    for (i, j), out in D.items():
        w = noise.noise((i * .055, j * .055, 2)) * 1.3 + noise.noise((i * .16, j * .16, 7)) * .4; k = 4.6 + min(ins[(i, j)], 11) * .52 + w if out == 0 else 3.6 - out * .28 + w * .5; q = C[max(0, min(10, int(round(k))))]; v, f = F[q]; b = len(v); x, y = i * g, j * g; e = g * .5; v += [(x - e, y - e, 0), (x + e, y - e, 0), (x + e, y + e, 0), (x - e, y + e, 0)]; f.append((b, b + 1, b + 2, b + 3))
    rect(0, 0, 12, 12, -.01, lamp(C[0], 1), .001); [mesh('heat', *F[q], lamp(q, 1.15)) for q in C if F[q][0]]; front(2.4)


# ---- Benoit Lefevre, chocolatier, Lyon. Breaks the first bar of every batch himself ----

@face('Food', chocolate_bar=dict(k=1))
def lefevre(name, o):
    start(.05, samples=56); r = random.Random('benoit' + name); rect(0, 0, 9, 9, -.08, c('100c14', rough=.6)); t = where(name, 'paytoneone', w=1.06, h=1.74); C = [material(color=hexcolor(q), rough=.24, coat=.6) for q in ('8a4a22', '7c401c')]; W = material(color=hexcolor('f4dcb0'), rough=.26, coat=.6); g = .116; D = {(i, j) for j in range(-8, 9) for i in range(-5, 6) if sum(t((i + a) * g, (j + b) * g) for a in (-.3, 0, .3) for b in (-.3, 0, .3)) >= 5}
    for i, j in D:
        x, y = i * g, j * g; m = W if (i * 5 + j * 3) % 11 == 0 else C[(i + j) % 2]; rect(x, y, g * .995, g * .995, .012, m, .05, 0, .002); rect(x, y, g * .86, g * .86, .036, m, .03, 0, .012); rect(x, y, g * .52, g * .52, .0375, m, .004, 0, .002); sheet([(x + math.cos(e * math.pi / 5 + math.pi / 2) * (.022 if e % 2 == 0 else .010), y + math.sin(e * math.pi / 5 + math.pi / 2) * (.022 if e % 2 == 0 else .010)) for e in range(10)], .042, m, .005, .001)
    studio_light('fff0d8', much=230)
