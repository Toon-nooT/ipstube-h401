"""Makers who lay things along a line (see personas.py): what it's made of says what it is"""
from personas5 import *


def along(p, i, k=4):
    """Which way a stroke goes at a point, and to its left"""
    d = (p[min(i + k, len(p) - 1)] - p[max(i - k, 0)]); d = d.normalized() if d.length else Vector((1, 0, 0)); return d, Vector((-d.y, d.x, 0))


def every(p, gap, step=.014):
    """Points along a stroke, as evenly as they fit, with both ends"""
    n = max(1, round((len(p) - 1) * step / gap)); return [round(k * (len(p) - 1) / n) for k in range(n + 1)]


def bar(v, d, long, wide, high, m, bevel=.004): return rect(v.x, v.y, long, wide, v.z, m, high, math.atan2(d.y, d.x), bevel)


# ---- Oskar Lind, lays toy railways through the whole house, Malmo ----

@face('Children', toy_railway=dict(k=1))
def lind(name, o):
    start(.05, samples=52); r = random.Random('oskar' + name); rect(0, 0, 9, 9, -.03, bump(c('12301c', rough=1), 60, .5, 6, .01)); W = [c(q, rough=.55) for q in ('a86a34', '98602e', 'b87840')]; S = strokes(name, .92, .94)
    for p in S:
        if len(p) < 6: disc(p[0].x, p[0].y, .085, .04, W[0], .05); torus(.055, .012, mat('steel'), 40, 8).location = (p[0].x, p[0].y, .05); continue
        for j in every(p, .066): d, n = along(p, j); bar(p[j] + Vector((0, 0, .025)), n, .225, .036, .05, r.choice(W))
        for s in (-1, 1): tube([v + along(p, i)[1] * s * .062 + Vector((0, 0, .040)) for i, v in enumerate(p)], .0125, mat('steel'), res=4)
    L((-2.2, 2.6, 3.0), 200, 'fff0d8', .4, 1.8); L((2.6, -.4, 2.6), 60, 'a8c8ff', .5, 2); surroundings('ffffff ffe8c0 c8d8ff', .8, 2); front(2.4)


# ---- Bruna Costa, mends racing bikes, Ghent. She can hear which link is worn ----

@face('Workbench', bike_chain=dict(k=1))
def costa(name, o):
    start(.05, samples=52); rect(0, 0, 9, 9, -.12, c('0a0b0e', rough=.5)); A = material(color=(.86, .88, .92), metal=1, rough=.2); B = material(color=hexcolor('d8a040'), metal=1, rough=.25); K = c('101014', rough=.4)
    for p in strokes(name, .96, .96):
        if len(p) < 6: torus(.06, .022, A, 40, 10).location = p[0]; ball(p[0], .03, B, (1, 1, .6)); continue
        q = [p[j] for j in every(p, .088)]
        for i, (a, b) in enumerate(zip(q, q[1:])):
            z = .035 if i % 2 else .012; m = A if i % 2 else B; d = (b - a).normalized(); n = Vector((-d.y, d.x, 0)); l_ = (b - a).length; pts = []
            for k in range(29):          # A plate like an 8: wide at the pins, a waist between
                u = k / 28 * math.pi; e = math.cos(u) * (l_ / 2 + .040); w = .046 * min(1, math.sqrt(max(0, 1 - ((abs(e) - l_ / 2) / .046) ** 2))) if abs(e) > l_ / 2 else .046 - .014 * (1 - (abs(e) / (l_ / 2)) ** 2); pts.append((e, w))
            mid = (a + b) / 2; g = [mid + d * e + n * w for e, w in pts] + [mid + d * e - n * w for e, w in reversed(pts[1:-1])]; sheet([(v.x, v.y) for v in g][::-1], z, m, .016, .003)
        for v in q: disc(v.x, v.y, .022, .046, K, .02, 20); disc(v.x, v.y, .0165, .052, A, .02, 20)
    L((-2.2, 2.6, 3.0), 180, 'ffffff', .35, 1.8); L((2.6, -.4, 2.6), 80, '90b8ff', .5, 2); surroundings('ffffff c8d8ff ffe0b0', 1.1, 2); front(2.4)


# ---- Mirela Stan, cuts leather jackets, Bucharest. Nothing says yes or no like a zip ----

@face('Everyday life', leather_zip=dict(k=1))
def stan(name, o):
    start(.05, samples=52); rect(0, 0, 9, 9, -.02, bump(material(color=(.012, .011, .013), rough=.38, coat=.3), 34, .55, 8, .02)); G = material(color=hexcolor('f0b848'), metal=1, rough=.2); R = c('c01424', rough=.8)
    for p in strokes(name, .98, .96):
        if len(p) < 6: ball(p[0], .05, G, (1, 1, .5)); continue
        for s, w, m in ((1, .092, R),): tube([Vector((v.x, v.y, -.075)) for v in p], w, m, res=6)
        for i, j in enumerate(every(p, .021)): d, n = along(p, j); s = 1 if i % 2 else -1; bar(p[j] + n * s * .020 + Vector((0, 0, .046)), n, .064, .0150, .03, G, .003)
        d, n = along(p, len(p) - 1); e = p[-1]; bar(e + Vector((0, 0, .075)), d, .10, .105, .05, G, .02); torus(.030, .009, G, 28, 8).location = (e.x, e.y, .085); g = e + Vector((.0, -.085, 0)); bar(g + Vector((0, 0, .095)), Vector((0, 1, 0)), .13, .044, .014, G, .006)
    L((-2.2, 2.6, 2.6), 190, 'fff0e0', .4, 1.8); L((2.6, .4, 2.2), 90, 'a0b8ff', .5, 2); surroundings('ffffff ffe0c0 b0c0ff', 1.0, 2); front(2.4)


# ---- Desmond Achebe, draws towers, Lagos. Always asks who still works at that hour ----

@face('Travel', late_office=dict(k=1))
def achebe(name, o):
    start(.0, samples=44); r = random.Random('desmond' + name); [rect(0, -1.2 + i * .06, 2, .062, -3, lamp(q, 1)) for i in range(41) for q in ['%02x%02x%02x' % tuple(int(u + (v - u) * min(1, i / 28)) for u, v in zip((44, 20, 64), (3, 4, 14)))]]
    box = dict(w=1.06, h=1.78); num(name, 'paytoneone', c('0b0f1a', rough=.4), depth=.25, bevel=0, at=(0, 0, -.25), **box); num(name, 'paytoneone', lamp('2a3c68', 1), depth=.01, bevel=0, offset=.008, at=(0, 0, -.27), **box); t = where(name, 'paytoneone', **box); M = [lamp(q, k) for q, k in (('ffd070', 1.9), ('ffe8b8', 1.7), ('ffb040', 1.6), ('a8d8ff', 1.4))]; D = c('1c2a48', rough=.15); gx, gy = .058, .068
    for j in range(-14, 15):
        busy = r.uniform(.45, .92)
        for i in range(-10, 11):
            x, y = i * gx, j * gy
            if all(t(x + a * .020, y + b * .025) for a in (-1, 1) for b in (-1, 1)): rect(x, y, .036, .044, .004, r.choices(M, (6, 4, 3, 1))[0] if r.random() < busy else D, .006)
    L((-2, 2, 4), 40, '6080c0', 1); front(2.4)


# ---- Fleur Dubois, counts insects for the city, Lyon. A bad year for aphids is a good year for these ----

@face('Animals', ladybird_line=dict(k=1))
def dubois(name, o):
    start(.05, samples=52); r = random.Random('fleur' + name); rect(0, 0, 9, 9, -.05, bump(c('0c2412', rough=.7), 5, .5, 6, .05)); R = [material(color=hexcolor(q), rough=.12, coat=1) for q in ('d81414', 'e83010', 'c00c18')]; K = material(color=(.006, .006, .008), rough=.2, coat=1); W = c('f4f4f0')
    for p in strokes(name, .94, .94):
        for j in (every(p, .150) if len(p) > 6 else [0]):
            d, n = along(p, j); a = math.atan2(d.y, d.x) + r.gauss(0, .22); d, n = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); v = p[j]; at = lambda e, w, z: v + d * e + n * w + Vector((0, 0, z)); z = lambda e, w: .060 * math.sqrt(max(0, 1 - (e / .074) ** 2 - (w / .066) ** 2)) + .008
            q = ball(at(0, 0, .008), 1, r.choice(R), (.074, .066, .060), 4); q.rotation_euler = (0, 0, a); q = ball(at(.066, 0, .008), 1, K, (.030, .042, .034), 3); q.rotation_euler = (0, 0, a)
            tube([at(e, 0, z(e, 0) + .0005) for e in [k * .0072 - .072 for k in range(18)]], .0030, K, res=2)
            for e, w in ((.030, .030), (-.004, .040), (-.040, .026)): [ball(at(e, w * s, z(e, w)), .0125, K, (1, 1, .45), 2) for s in (-1, 1)]
            [ball(at(.078, .022 * s, .032), .0075, W, (1, 1, .6), 2) for s in (-1, 1)]; [tube([at(e, .05 * s, .004), at(e * 1.35, .088 * s, -.02)], .0055, K, res=2) for e in (-.04, 0, .04) for s in (-1, 1)]
    L((-2.2, 2.6, 3.0), 190, 'fffaf0', .4, 1.8); L((2.6, -.2, 2.6), 60, 'a8d8ff', .5, 2); surroundings('ffffff e8ffe0 c8e0ff', .8, 2); front(2.4)
