"""Makers who like company, and two who like fire and oil (see personas.py)"""
from personas23 import *


# ---- Prudence Hale, leaves the gate open for them at dusk, Dorset ----

@face('Animals', hedgehog_row=dict(k=1))
def hale(name, o):
    start(.05, samples=52); r = random.Random('prudence' + name); rect(0, 0, 9, 9, -.09, c('0a120c', rough=1)); F = c('e8c498', rough=.8); K = c('0a0808', rough=.2, coat=1); S = [c(q, rough=.7) for q in ('a8764c', 'c89a68', 'f0d0a0', '7c5434')]
    for i, v in enumerate(in_row(name, .140, .64, .67)):
        z = .02 + i * .004; w = 1 if (i % 2) else -1; o_ = v + Vector((0, 0, z)); ball(o_, .062, c('4a3424', rough=.9), (1.08, .92, .8), 3); turned(o_ + Vector((w * .056, -.016, .012)), F, (.036, .030, .030), 0, 3); ball(o_ + Vector((w * .092, -.020, .016)), .0088, K, sub=2); ball(o_ + Vector((w * .064, -.002, .040)), .0062, K, sub=2); ball(o_ + Vector((w * .036, .020, .040)), .0125, F, (1, 1, .5), 2); [ball(o_ + Vector((w * e, -.056, .012)), .0125, F, (1.2, .8, 1), 2) for e in (.034, -.024)]
        for _ in range(150):
            a, b = r.random() * math.tau, math.acos(r.uniform(.0, 1)); d = Vector((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b)))
            if d.x * w > .55 or d.y < -.72: continue
            p = Vector((d.x * .064, d.y * .054, d.z * .048)); radii(tube([o_ + p, o_ + p + (d + Vector((-w * .45, .1, 0))).normalized() * .034], 1, r.choice(S), res=1), lambda e, n: (.0036, .0006)[e])
    studio_light('ffe8c8', much=300); front(1.80)


# ---- Yusuf Aydin, feeds eleven of them and has named none, Istanbul. They've named him ----

@face('Animals', night_cats=dict(k=1))
def aydin(name, o):
    start(.05, samples=52); r = random.Random('yusuf' + name); rect(0, 0, 9, 9, -.09, c('0a0e20', rough=1)); B = [c(q, rough=.65, coat=.3) for q in ('343848', '5c6074', 'd88838', 'e8e0d8')]; N = c('f08088', rough=.5)
    for i, v in enumerate(in_row(name, .138, .64, .67)):
        z = .02 + i * .004; k = (0, 2, 0, 1, 3)[i % 5]; m = B[k]; o_ = v + Vector((0, 0, z)); E = lamp(('ffd020', '60ff80', 'ffc030', 'a0ff50', '50c8ff')[i % 5], 2.4); ball(o_, .066, m, (1.08, .92, .7), 4); a = r.gauss(0, .10)
        for s in (1, -1):
            p = o_ + Vector((s * .043, .046, .004)); mesh('ear', [(p.x - .026, p.y - .014, z + .030), (p.x + .026, p.y - .014, z + .030), (p.x + s * .012, p.y + .046, z + .012), (p.x, p.y - .012, z - .02)], [(0, 1, 2), (0, 2, 3), (1, 3, 2)], m); ball(o_ + Vector((s * .026, .008, .042)), .0165, E, (1, .92, .35), 3); ball(o_ + Vector((s * .026 + a * .02, .008, .0475)), .0150, c('020204', rough=.2), (.26, .85, .35), 3)
            for q in (-.12, .10): tube([o_ + Vector((s * .024, -.018, .046)), o_ + Vector((s * .086, -.018 + q * .16, .036))], .0012, c('d8d8e0', rough=.5), res=1)
        ball(o_ + Vector((0, -.014, .046)), .0068, N, (1.2, .8, .8), 2)
    studio_light('e8f0ff', much=260); front(1.80)


# ---- Torvald Rask, tends the midsummer fire and goes home last, Skagen ----

@face('Nature', ember_swarm=dict(k=1))
def rask(name, o):
    start(.0, samples=44); r = random.Random('torvald' + name); t = where(name, 'paytoneone', w=1.00, h=1.60); rect(0, 0, 9, 9, -.2, lamp('030101', 1), .001); C = (('fff8d0', 3.4), ('ffd060', 3.0), ('ff9828', 2.6), ('ff5810', 2.2), ('d02808', 1.6)); LI = {}
    for _ in range(26000):
        x, y = r.uniform(-.56, .56), r.uniform(-.88, .80); up = r.expovariate(9) if r.random() < .22 else 0
        if not t(x, y): continue
        X = x + math.sin((y + up) * 9 + x * 5) * up * .22 + r.gauss(0, .003); Y = y + up
        if Y > 1.18: continue
        k = min(4, int(r.random() * 3.2 + up * 7)); s = r.choice((.0028, .0036, .0048, .0066)) * (1 - min(.6, up)); LI.setdefault(k, []).append((X, Y, s))
        if sum(map(len, LI.values())) > 3600: break
    for k, P in LI.items():
        V, F = [], []
        for x, y, s in P: b = len(V); V += [(x + math.cos(q * math.tau / 7) * s, y + math.sin(q * math.tau / 7) * s * 1.35, .001 * k) for q in range(7)]; F.append(tuple(range(b, b + 7)))
        mesh('embers', V, F, lamp(*C[k]))
    for R, m in ((.0, .10), (.03, .05), (.07, .022)): num(name, 'paytoneone', see_through('ff4808', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, -.05 - R), w=1.0, h=1.60)
    front(2.4)


# ---- Delphine Roy, takes the long way round every puddle, Lyon ----

@face('Physics and science', oil_film=dict(k=1))
def roy(name, o):
    start(.0, samples=32); t = where(name, 'paytoneone', w=1.03, h=1.69); g = .0064; A, B = field(t, g, 88, 144); F = {}; import colorsys
    for (i, j), d in B.items():
        if d == 0: continue
        x, y = i * g, j * g; a = noise.noise((x * 1.7, y * 1.7, 1)) * 1.6; b = noise.noise((x * 1.7, y * 1.7, 6)) * 1.6; h = noise.noise((x * 1.6 + a, y * 1.6 + b, 3)) * 2.6 + y * .5; k = (h * 1.15) % 1; u = int(k * 40) / 40; l = .42 + .58 * (.5 + .5 * math.sin(h * 19)); e = min(1, d / 5); q = colorsys.hsv_to_rgb(u, .80, max(.12, l * e)); F.setdefault('%02x%02x%02x' % tuple(int(int(v * 15) * 17) for v in q), []).append((x, y))
    rect(0, 0, 9, 9, -.2, lamp('020206', 1), .001); cells(F, g, 0, 1.05)
    for R, m in ((.03, .04), (.07, .016)): num(name, 'paytoneone', see_through('8050ff', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, -.05 - R), w=1.03, h=1.69)
    front(2.4)
