"""Makers who line things up in a row (see personas.py)"""
from personas9 import *


def in_row(name, gap, w=.92, h=.92):
    """Places along the strokes, no two on top of each other, from top to bottom: so what's lower stands in front"""
    out = []
    for p in strokes(name, w, h):
        for j in (every(p, gap) if len(p) > 6 else [0]):
            if all((p[j] - q).length > gap * .72 for q in out): out.append(p[j].copy())
    return sorted(out, key=lambda v: -v.y)


# ---- Wim Peeters, runs the bath toys stall at the fair, Ostend ----

@face('Children', rubber_ducks=dict(k=1))
def peeters(name, o):
    start(.05, samples=52); r = random.Random('wim' + name); rect(0, 0, 9, 9, -.05, bump(material(color=hexcolor('062a48'), rough=.12, coat=1), 7, .6, 3, .04)); Y = material(color=hexcolor('ffc40c'), rough=.22, coat=.8); O = c('ff6a10', rough=.3); K = c('08080a', rough=.1, coat=1); W = c('ffffff', rough=.3)
    for i, v in enumerate(in_row(name, .165)):
        s = r.choice((-1, 1)); z = .02 + i * .004; at = lambda x, y, q: (v.x + x * s, v.y + y, z + q)
        ball(at(0, -.028, 0), 1, Y, (.080, .052, .060), 4); q = ball(at(-.068, .002, 0), 1, Y, (.034, .022, .03), 3); q.rotation_euler = (0, 0, -.8 * s); ball(at(.030, .040, .012), .046, Y, sub=4); q = ball(at(-.012, -.022, .046), 1, Y, (.042, .025, .022), 3); q.rotation_euler = (0, 0, .25 * s); ball(at(.076, .032, .020), 1, O, (.024, .011, .018), 3); ball(at(.044, .054, .050), .0115, W, (1, 1, .6), 2); ball(at(.048, .055, .056), .0065, K, (1, 1, .6), 2)
        torus(.088, .003, c('4a90c0', rough=.2), 40, 6).location = (v.x, v.y - .045, -.045); bpy.context.scene.collection.objects[-1].scale = (1.12, .5, 1)
    studio_light('fff4e0')


# ---- Signe Dahl, forager, Jotunheimen. Shows you these first, so you know what not to eat ----

@face('Nature', toadstool_ring=dict(k=1))
def dahl(name, o):
    start(.05, samples=52); r = random.Random('signe' + name); rect(0, 0, 9, 9, -.08, bump(c('0c1a0e', rough=1), 14, .9, 8, .06)); R = [material(color=hexcolor(q), rough=.18, coat=1) for q in ('d81818', 'e42c10', 'c01018')]; W = c('f8f0e0', rough=.6)
    for i, v in enumerate(in_row(name, .150)):
        s = r.uniform(.86, 1.14); z = .02 + i * .006; a = r.gauss(0, .16); d, n = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); at = lambda x, y, q: v + d * x * s + n * y * s + Vector((0, 0, z + q)); q = tube([at(0, -.080, 0), at(0, -.04, 0), at(0, .02, 0)], 1, W, res=5); [k.__setattr__('radius', f * s) for k, f in zip(q.data.splines[0].points, (.030, .022, .020))]
        q = ball(at(0, -.002, .012), 1, W, (.050 * s, .010 * s, .03), 3); q.rotation_euler = (0, 0, a)
        m = 22; top = [(math.cos(k * math.pi / m) * .080, .004 + math.sin(k * math.pi / m) * .072) for k in range(m + 1)]; g = sheet([tuple(at(x, y, 0)[:2]) for x, y in top], z + .045, r.choice(R), .05, .014)
        for x, y, f in ((0, .050, .0135), (-.038, .030, .011), (.040, .028, .012), (.012, .020, .008), (-.016, .062, .006), (-.058, .012, .007), (.060, .012, .006)): ball(at(x, y, .046), f * s, W, (1, 1, .5), 2)
    studio_light()


# ---- Dr. Hugo Lam, counts them twice a year, Cape Crozier. They count him too ----

@face('Animals', penguin_parade=dict(k=1))
def lam(name, o):
    start(.05, samples=52); r = random.Random('hugo' + name); rect(0, 0, 9, 9, -.06, bump(c('0c2440', rough=.6), 4, .6, 6, .05)); K = c('0a0c12', rough=.35, coat=.4); W = c('f8f8f4', rough=.5); O = c('ff9010', rough=.4); Y = c('ffc830', rough=.5); H = c('dfe8f4', rough=.6)
    for i, v in enumerate(in_row(name, .158)):
        z = .02 + i * .006; a = r.gauss(0, .10); look = r.choice((-1, 1)) * r.uniform(.2, 1); at = lambda x, y, q: (v.x + x * math.cos(a) - y * math.sin(a), v.y + x * math.sin(a) + y * math.cos(a), z + q)
        def part(x, y, q, m, s, turn=0, sub=3): b = ball(at(x, y, q), 1, m, s, sub); b.rotation_euler = (0, 0, a + turn)
        part(0, -.020, 0, H, (.066, .078, .040), sub=4); part(0, -.018, .004, K, (.060, .074, .042), sub=4); part(0, -.026, .020, W, (.042, .058, .034), sub=4); part(0, .056, .008, K, (.040, .036, .036), sub=4); [part(s * .024, .036, .030, Y, (.012, .015, .010)) for s in (-1, 1)]; [part(s * .062, -.012, .010, K, (.012, .046, .016), s * .32) for s in (-1, 1)]; [part(s * .022, -.092, .012, O, (.020, .010, .012)) for s in (-1, 1)]
        part(look * .020, .054, .044, O, (.016, .007, .010)); [part(look * .008 + s * .016, .066, .038, W, (.0065, .0065, .005), sub=2) for s in (-1, 1)]
    studio_light('ffffff')


# ---- Renzo Galli, services crossings at night, Milan. He is the only one who sees all three at once ----

@face('Travel', traffic_lamps=dict(k=1))
def galli(name, o):
    start(.05, samples=52); r = random.Random('renzo' + name); rect(0, 0, 9, 9, -.12, c('06070a', rough=.7)); C = (('ff2018', 'b00c08'), ('ffb010', 'b06a00'), ('20f068', '08903a')); K = c('15171c', rough=.4, coat=.4); S = strokes(name, .94, .94)
    for p in S:
        if len(p) > 6: tube([v + Vector((0, 0, -.05)) for v in p], .088, K, res=6)
    for i, v in enumerate(in_row(name, .142, .94, .94)):
        h, d = C[i % 3]; torus(.060, .012, K, 40, 10).location = (v.x, v.y, .045); q = ball((v.x, v.y, .035), 1, lamp(h, 1.5), (.055, .055, .022), 4); [torus(R, .0018, lamp(d, 1), 32, 4).__setattr__('location', (v.x, v.y, .058 - R * .22)) for R in (.018, .034)]; ball((v.x - .016, v.y + .018, .054), .008, lamp('ffffff', 2), (1.3, 1, .4), 2)
        for R, much in ((.085, .05), (.11, .025), (.14, .010)): disc(v.x, v.y, R, .070 + i * .0002, see_through(h, much), .0005, 28)
    studio_light('ffffff', much=90)


# ---- Vic Doyle, wrote it on the wall of cell nine, Kilmainham ----

@face('Horror', barbed_wire=dict(k=1))
def doyle(name, o):
    start(.05, samples=52); r = random.Random('vic' + name); rect(0, 0, 9, 9, -.10, bump(c('1a0a0c', rough=.9), 5, .9, 8, .06)); M = material(color=(.80, .82, .86), metal=1, rough=.24); B = material(color=(.62, .64, .70), metal=1, rough=.3)
    for p in strokes(name, .96, .94):
        if len(p) < 6: v = p[0]; [tube([v - Vector((math.cos(a), math.sin(a), 0)) * .085, v + Vector((math.cos(a), math.sin(a), 0)) * .085], .012, M, res=4) for a in (.4, 1.45, 2.5)]; torus(.032, .012, B, 30, 8).location = v; continue
        for f in (0, math.pi): tube([v + along(p, i)[1] * math.cos(i * .42 + f) * .020 + Vector((0, 0, math.sin(i * .42 + f) * .020 + .02)) for i, v in enumerate(p)], .0155, M, res=5)
        for j in every(p, .155)[0 if len(p) > 40 else 1:]:
            d, n = along(p, j); v = p[j] + Vector((0, 0, .03))
            for k in (-1, 0, 1): tube([v + d * k * .020 + n * math.cos(u) * .040 + Vector((0, 0, math.sin(u) * .040)) for u in [q * math.tau / 14 for q in range(15)]], .0105, B, res=3)
            for a in (.75, -.75, math.pi - .75, math.pi + .75): u = math.atan2(d.y, d.x) + math.pi / 2 + a * 1.0; e = Vector((math.cos(u), math.sin(u), 0)); q = tube([v + e * .030, v + e * .088], 1, B, res=4); q.data.splines[0].points[0].radius, q.data.splines[0].points[1].radius = .0110, .0012
    studio_light('ffe8e0', 'ff5050')
