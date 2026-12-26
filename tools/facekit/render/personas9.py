"""Makers who empty their drawers and walk in the woods (see personas.py)"""
from personas8 import *


def studio_light(warm='fff0dc', cold='a8c8ff', much=190):
    L((-2.2, 2.6, 3.0), much, warm, .4, 1.8); L((2.6, -.3, 2.6), 60, cold, .5, 2); surroundings('ffffff ffe8c8 c8d8ff', .8, 2); front(2.4)


# ---- Yara Mendes, keeps reptiles nobody else wants, Belem. Red to yellow: keep your distance ----

@face('Animals', coral_snake=dict(k=1))
def mendes(name, o):
    start(.05, samples=52); rect(0, 0, 9, 9, -.10, bump(c('14100a', rough=1), 16, .8, 8, .05)); C = [bump(material(color=hexcolor(q), rough=.22, coat=.8), 90, .35, 2, .006) for q in ('d01818', 'f4c820', '0c0c10', 'f4c820')]; W = (13, 3, 8, 3); K = c('050506', rough=.1, coat=1)
    S = strokes(name, .94, .94); S = [p for p in S if len(p) >= 6] + [p for p in S if len(p) < 6]
    for si, p in enumerate(S):
        z = Vector((0, 0, .02 * si))
        if len(p) < 6: [torus(R, .030, C[k], 40, 10).__setattr__('location', p[0] + Vector((0, 0, h))) for R, k, h in ((.070, 0, 0), (.030, 2, .03))]; continue
        n = len(p); i = 0; b = 0
        fat = lambda j: .062 * min(1, .25 + (n - 1 - j) / 26)
        while i < n - 1:
            e = min(n - 1, i + W[b % 4]); q = tube([p[j] + z for j in range(i, e + 1)], 1, C[b % 4], res=6)
            for s_, j in zip(q.data.splines[0].points, range(i, e + 1)): s_.radius = fat(j)
            i = e; b += 1
        d, m = along(p, 0, 6); h = p[0] + z - d * .030; a = math.atan2(-d.y, -d.x); q = ball(h, 1, C[2], (.100, .070, .055), 4); q.rotation_euler = (0, 0, a); [ball(h - d * .040 + m * s * .040 + Vector((0, 0, .036)), .014, C[1], (1, 1, 1), 2) for s in (-1, 1)]; [ball(h - d * .046 + m * s * .042 + Vector((0, 0, .046)), .007, K, (1, 1, 1), 2) for s in (-1, 1)]
        g = h - d * .15; T_ = c('ff5060', rough=.4); tube([h - d * .08, g], .0055, T_, res=2); [tube([g, g - d * .035 + m * s * .022], .0045, T_, res=2) for s in (-1, 1)]
    studio_light()


# ---- Captain Isolde Finch, finds what others lost, Bristol. Nine tenths of it is sand ----

@face('Popular culture', treasure_coins=dict(k=1))
def finch(name, o):
    start(.05, samples=52); r = random.Random('isolde' + name); rect(0, 0, 9, 9, -.05, bump(c('100804', rough=.6), 3, .4, 6, .03, (1, 9, 1))); M = [material(color=hexcolor(q), metal=1, rough=.22) for q in ('f0b030', 'e8a020', 'f4c860')]; S = material(color=(.86, .86, .88), metal=1, rough=.22); J = [material(color=hexcolor(q), rough=.02, glass=.4, coat=1, emit=hexcolor(q), strength=.25) for q in ('e01030', '10a050', '2050e0')]; t = where(name, 'paytoneone', w=1.02, h=1.68)
    for layer in range(3):
        for x, y in inside_points(t, r, .080, .046, 6000):
            z = layer * .022 + r.uniform(0, .012); m = S if r.random() < .10 else r.choice(M); tilt = (r.gauss(0, .16), r.gauss(0, .16), r.random() * 6); q = cylinder((x, y, z), .056, .013, m, tilt, 36, bevel=.003); g = torus(.045, .0035, m, 36, 6); g.location = (x, y, z + .008); g.rotation_euler = tilt
            f = sheet([(math.cos(k * math.pi / 5) * (.028 if k % 2 else .013), math.sin(k * math.pi / 5) * (.028 if k % 2 else .013)) for k in range(10)], .012, m, .006); f.location = (x, y, z); f.rotation_euler = tilt
    for x, y in inside_points(t, r, .30, .05, 1500): q = ball((x, y, .085), .036, r.choice(J), (1, 1, .7), 1)
    studio_light('ffe0a0', much=210)


# ---- Hettie Brown, seamstress, Leeds. Three tins of buttons, and she knows which coat each one was on ----

@face('Everyday life', button_tin=dict(k=1))
def brown(name, o):
    start(.05, samples=52); r = random.Random('hettie' + name); rect(0, 0, 9, 9, -.03, bump(c('10131f', rough=1), 120, .7, 3, .008)); M = [c(q, rough=.18, coat=1) for q in ('e02c3c', 'f4b820', '2090d8', '28a868', 'f4ecdc', 'f07028', '9048c0', 'f078a8')]; D = c('0a0a10', rough=1); t = where(name, 'paytoneone', w=1.02, h=1.68); done = []
    for s in (.076, .058, .042, .030, .021):
        for x, y in inside_points(t, r, s * 2, s * .78, 5000):
            if any(math.dist((x, y), q[:2]) < (q[2] + s) * .99 for q in done): continue
            done.append((x, y, s)); m = r.choice(M); z = r.uniform(0, .02); a = r.random() * 3; disc(x, y, s * .92, z + .012, m, .020, 40); torus(s * .84, s * .15, m, 40, 8).location = (x, y, z + .014); [disc(x + math.cos(a + k * math.pi / 2) * s * .30, y + math.sin(a + k * math.pi / 2) * s * .30, s * .13, z + .0135, D, .004, 14) for k in range(4)]
            if r.random() < .5: th = r.choice(M); [tube([(x + math.cos(a + k * math.pi / 2) * s * .30, y + math.sin(a + k * math.pi / 2) * s * .30, z + .016), (x - math.cos(a + k * math.pi / 2) * s * .30, y - math.sin(a + k * math.pi / 2) * s * .30, z + .018)], s * .07, th, res=2) for k in (0, 1)]
    studio_light()


# ---- Eino Salo, stacks firewood as if someone will come and look, Kuopio ----

@face('Nature', birch_logs=dict(k=1), tree_rings=dict(k=2))
def salo(name, o):
    start(.05, samples=52); r = random.Random('eino' + name)
    if o['k'] == 1:
        rect(0, 0, 9, 9, -.10, bump(c('0c140e', rough=1), 8, .8, 8, .05)); B = [bump(c(q, rough=.7), 18, .5, 6, .012) for q in ('f0ece2', 'e4ded0', 'f6f2ea')]; K = c('16120e', rough=1); E_ = c('d8a868', rough=.8); I = c('a87438', rough=.8)
        for si, p in enumerate(strokes(name, .92, .92)):
            z = .015 * si
            if len(p) < 6: v = p[0]; disc(v.x, v.y, .085, .06, B[0], .08); disc(v.x, v.y, .074, .064, E_, .01); [torus(q, .003, I, 40, 6).__setattr__('location', (v.x, v.y, .065)) for q in (.02, .04, .058)]; continue
            js = every(p, .30)
            for a, b in zip(js, js[1:]):
                u, v = p[a], p[b]; d = (v - u).normalized(); n = Vector((-d.y, d.x, 0)); R = .068; e0, e1 = u - d * .016 + Vector((0, 0, z)), v + d * .016 + Vector((0, 0, z + .012)); tube([e0, e1], R, r.choice(B), res=8)
                for e, s in ((e0, -1), (e1, 1)): q = cylinder(e + d * s * .002, R * .93, .004, E_, None, 32); q.rotation_euler = Vector((0, 0, 1)).rotation_difference(d * s).to_euler()
                for _ in range(11): f = r.uniform(.08, .92); w = r.uniform(-1.1, 1.1); g = r.uniform(.15, .5); arc = [e0.lerp(e1, f) + n * math.sin(w + h * g) * R * 1.01 + Vector((0, 0, math.cos(w + h * g) * R * 1.01)) for h in (-1, -.5, 0, .5, 1)]; tube(arc, r.uniform(.003, .007), K, res=2)
        studio_light()
    else:
        rect(0, 0, 9, 9, -.3, c('0a0806', rough=.9)); box = dict(w=1.02, h=1.68); num(name, 'paytoneone', bump(c('3c2414', rough=1), 30, 1, 8, .05), depth=.22, bevel=.02, at=(0, 0, -.25), **box); num(name, 'paytoneone', c('e0b070', rough=.6), depth=.02, bevel=0, offset=-.030, at=(0, 0, -.025), **box); t = where(name, 'paytoneone', w=.955, h=1.615); cx, cy = r.uniform(-.1, .1), r.uniform(-.25, .25); M = [c(q, rough=.7) for q in ('9c6428', 'b87c3c', '84501c')]; R = .02
        while R < 1.35:                  # Good years and bad ones
            run = []; n = max(24, int(R * 420)); m = r.choice(M); w = r.choice((.0022, .0030, .0046))
            for i in range(n + 1):
                a = i * math.tau / n; q = R * (1 + .10 * noise.noise((math.cos(a) * 1.1, math.sin(a) * 1.1, 3)) + .016 * noise.noise((math.cos(a) * 5, math.sin(a) * 5, R * 2))); x, y = cx + math.cos(a) * q, cy + math.sin(a) * q * 1.12
                if t(x, y): run.append((x, y, -.004))
                else:
                    if len(run) > 1: tube(run, w, m, res=1)
                    run = []
            if len(run) > 1: tube(run, w, m, res=1)
            R += r.uniform(.016, .034)
        for _ in range(3): a = r.random() * 7; tube([(cx + math.cos(a + k * .02) * k * .035, cy + math.sin(a + k * .02) * k * .035, -.003) for k in range(1, 9) if t(cx + math.cos(a + k * .02) * k * .035, cy + math.sin(a + k * .02) * k * .035)] or [(9, 9, 9), (9, 9, 9.1)], .0035, c('2a1608', rough=1), res=1)
        studio_light('ffe8c8')


# ---- Pip Harlow, does tricks in pubs, Cork. Move two and make a different hour ----

@face('Games of thought', matchstick_row=dict(k=1))
def harlow(name, o):
    start(.05, samples=52); r = random.Random('pip' + name); rect(0, 0, 9, 9, -.02, c('0b1020', rough=.8)); W = [c(q, rough=.7) for q in ('f0d098', 'e8c488', 'f4dcb0')]; H = [bump(c(q, rough=.8), 60, .5, 4, .006) for q in ('d82020', 'c81818')]
    for si, p in enumerate(strokes(name, .94, .94)):
        for j in (every(p, .040) if len(p) > 6 else [0]):
            d, n = along(p, j); a = math.atan2(n.y, n.x) + r.gauss(0, .05); n = Vector((math.cos(a), math.sin(a), 0)); v = p[j] + n * r.gauss(0, .006) + Vector((0, 0, .015 + si * .018)); bar(v, n, .230, .0225, .0225, r.choice(W), .002); e = v + n * .112 - Vector((0, 0, .011)); q = ball(e, 1, r.choice(H), (.029, .0175, .0175), 3); q.rotation_euler = (0, 0, a)
    studio_light()


# ---- Lin Haoyu, gardener of a temple, Hangzhou. It grows a hand a day if you don't look ----

@face('Nature', bamboo_canes=dict(k=1))
def haoyu(name, o):
    start(.05, samples=52); r = random.Random('lin' + name); rect(0, 0, 9, 9, -.12, c('06100c', rough=.9)); G = [c(q, rough=.3, coat=.5) for q in ('6cae38', '7cbc40', '5c9e30')]; N = c('c8d890', rough=.6); F = [c(q, rough=.5) for q in ('48a038', '3c8c30', '60b840')]
    for si, p in enumerate(strokes(name, .92, .92)):
        z = Vector((0, 0, .02 * si))
        if len(p) < 6: v = p[0]; disc(v.x, v.y, .080, .05, G[0], .08); disc(v.x, v.y, .056, .054, N, .01); disc(v.x, v.y, .042, .058, c('14200c'), .01); continue
        js = every(p, .20)
        for a, b in zip(js, js[1:]): q = tube([p[i] + z for i in range(a, b + 1)], 1, r.choice(G), res=7); m = len(q.data.splines[0].points) - 1; [s.__setattr__('radius', .050 + .009 * abs(2 * i / m - 1) ** 5) for i, s in enumerate(q.data.splines[0].points)]
        for k, j in enumerate(js):
            d, n = along(p, j); tube([p[j] + z - d * .008, p[j] + z + d * .008], .064, N, res=7)
            if 0 < k < len(js) - 1 and r.random() < .55:
                s = r.choice((-1, 1)); o_ = p[j] + n * s * .05 + z
                for f in range(r.choice((2, 3))): a = math.atan2(n.y * s, n.x * s) + (f - 1) * .55 + r.gauss(0, .15); ln = r.uniform(.11, .17); u = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-u.y, u.x, 0)); sheet([(o_ + u * ln * e + w * ln * .13 * h)[:2] for e, h in ((0, 0), (.25, -.9), (.55, -.8), (1, 0), (.55, .8), (.25, .9))], .075 + f * .008, r.choice(F), .003)
    studio_light()


# ---- Greta Volt, electrician, Bremen. It's always the plug ----

@face('Everyday life', power_cable=dict(k=1))
def volt(name, o):
    start(.05, samples=52); rect(0, 0, 9, 9, -.09, bump(c('14161c', rough=.8), 20, .4, 6, .02)); O = c('ff6a10', rough=.35, coat=.4); K = c('16181e', rough=.4); S = material(color=(.88, .88, .9), metal=1, rough=.2); G = lamp('40ff70', 4)
    for si, p in enumerate(strokes(name, .92, .90)):
        z = Vector((0, 0, .03 * si))
        if len(p) < 6: v = p[0]; disc(v.x, v.y, .090, .05, K, .10); disc(v.x, v.y, .074, .052, c('08090c'), .01); [disc(v.x + s * .030, v.y, .013, .056, S, .01) for s in (-1, 1)]; continue
        tube([v + z for v in p], .040, O, res=8)
        for j, s in ((0, -1), (len(p) - 1, 1)):
            d, n = along(p, j); d = d * s; e = p[j] + z
            [tube([e - d * (.075 - k * .018), e - d * (.066 - k * .018)], .050 - k * .001, K, res=6) for k in range(4)]; bar(e + d * .035 + Vector((0, 0, .055)), d, .11, .135, .11, K, .022)
            if s > 0: [tube([e + d * .08 + n * w * .032, e + d * .165 + n * w * .032], .0115, S, res=5) for w in (-1, 1)]
            else: disc((e + d * .035).x, (e + d * .035).y, .014, .064 + z.z, G, .012, 20)
    studio_light()
