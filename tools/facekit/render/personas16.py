"""Makers with a kitchen garden, a standing stone and a sack of presents (see personas.py)"""
from personas15 import *


def edge_of(t, x, y, most=.16, step=.01):
    """How far it is from here to the edge of the digit"""
    k = step
    while k < most:
        if not all(t(x + math.cos(a * math.pi / 6) * k, y + math.sin(a * math.pi / 6) * k) for a in range(12)): return k
        k += step
    return most


# ---- Sigrun Aas, cleans moss off stones nobody can read, Uppland. She reads them aloud anyway ----

@face('Role playing', rune_monolith=dict(k=1))
def aas(name, o):
    start(.0, samples=56); r = random.Random('sigrun' + name); rect(0, 0, 9, 9, -.4, c('04060a', rough=1)); box = dict(w=1.04, h=1.70); q = num(name, 'paytoneone', bump(c('7c8690', rough=.95), 9, 1, 10, .07), depth=.26, bevel=.03, at=(0, 0, -.26), **box); t = where(name, 'paytoneone', **box); G = lamp('60e8ff', 4.5); done = []
    R = (((0, -1, 0, 1), (0, 1, .5, .6), (0, .4, .5, 0)), ((0, -1, 0, 1), (0, .5, .5, 0), (.5, 0, 0, -.5)), ((-.4, -1, -.4, 1), (.4, -1, .4, 1), (-.4, .4, .4, -.2)), ((0, -1, 0, 1), (-.5, .5, 0, 1), (.5, .5, 0, 1)), ((-.4, -1, -.4, 1), (-.4, 1, .4, .3), (.4, .3, .4, -1)), ((0, -1, 0, 1), (-.45, .1, .45, .5)), ((-.4, 1, .4, 0), (.4, 0, -.4, -1)), ((-.4, -1, .4, 1), (-.4, 1, .4, -1)))
    for x, y in inside_points(t, r, .150, .060, 9000):
        a = r.gauss(0, .10); done.append((x, y)); L_ = [[(x + (u * math.cos(a) - v * math.sin(a)) * .040, y + (u * math.sin(a) + v * math.cos(a)) * .046, .004) for u, v in ((p[0], p[1]), (p[2], p[3]))] for p in r.choice(R)]; lines(L_, G, .0062, 2); lines([[(a_, b_, .002) for a_, b_, _ in p] for p in L_], see_through('30b8ff', .5), .016, 3)
    L((-2.4, 2.4, 2.4), 230, 'd8e4ff', .4, 1.6); L((2.6, -1, 2), 60, '6080c0', .6, 2); front(2.4)


# ---- Esperanza Ruiz, waters them twice a year and talks to them daily, Tucson ----

@face('Nature', cactus_spines=dict(k=1))
def ruiz(name, o):
    start(.05, samples=56); r = random.Random('esperanza' + name); rect(0, 0, 9, 9, -.16, bump(c('1a0e14', rough=1), 30, .6, 5, .02)); G = [c(q, rough=.55) for q in ('3c9a48', '2c8038')]; W = c('fff4d8', rough=.5); P = [c(q, rough=.5) for q in ('ff4090', 'ff70b0')]; Y = c('ffd030'); V = c('1c5c28', rough=.6); out = []
    S = strokes(name, .88, .88)
    for si, p in enumerate(S):
        z = Vector((0, 0, .025 * si))
        if len(p) < 6 or name == 'colon': m = sum(p, Vector()) / len(p); ball(m, .092, G[0], sub=4); p = None; ends = [m + Vector((0, .07, .03))]
        else:
            tube([v + z for v in p], .082, G[si % 2], res=9); [ball(e + z, .082, G[si % 2], sub=4) for e in (p[0], p[-1])]
            for w in (-.9, -.45, 0, .45, .9): tube([v + z + along(p, i)[1] * math.sin(w) * .0825 + Vector((0, 0, math.cos(w) * .0825)) for i, v in enumerate(p)], .0042, V, res=2)
            for i in range(3, len(p) - 2, 5):
                for w in (-1.35, -.68, -.22, .22, .68, 1.35):
                    n = along(p, i)[1]; u = n * math.sin(w) + Vector((0, 0, math.cos(w))); e = p[i] + z + u * .082
                    for k in range(3): a = u + Vector((r.gauss(0, .55), r.gauss(0, .55), 0)); out.append([tuple(e) + (1,), tuple(e + a.normalized() * .040) + (.25,)])
            ends = [max((p[0], p[-1]), key=lambda v: v.y) + z + Vector((0, 0, .055))] if si == 0 or name in ('am', 'pm') else []
        for e in ends:
            for ring, (n, ln, m) in enumerate(((9, .070, P[0]), (7, .048, P[1]))):
                for k in range(n): a = k * math.tau / n + ring * .3; u, w = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); sheet([tuple((e + u * ln * f + w * ln * g)[:2]) for f, g in ((.1, -.08), (.55, -.24), (1, 0), (.55, .24), (.1, .08))], e.z + .03 + ring * .008, m, .004)
            ball(e + Vector((0, 0, .046)), .016, Y, (1, 1, .6), 2)
    lines(out, W, .0026, 1); studio_light('fff0d8')


# ---- Urs Aebi, knocks on it and listens, Trubschachen. The big holes are the good ones ----

@face('Food', swiss_cheese=dict(k=1))
def aebi(name, o):
    start(.05, samples=56); r = random.Random('urs' + name); rect(0, 0, 9, 9, -.42, bump(c('140c08', rough=.7), 3, .5, 6, .03, (1, 10, 1))); box = dict(w=1.04, h=1.70); q = num(name, 'paytoneone', bump(material(color=hexcolor('ffc83c'), rough=.38, coat=.3), 7, .25, 4, .02), depth=.30, bevel=.022, at=(0, 0, -.30), **box); t = where(name, 'paytoneone', **box); done = []
    for s in (.066, .048, .034, .022):
        for x, y in inside_points(t, r, s * 2.5, s * 1.02, 4000):
            if any(math.dist((x, y), e[:2]) < (e[2] + s) * 1.12 for e in done): continue
            done.append((x, y, s))
    D, E, F = c('a86408', rough=.6), c('d08c14', rough=.5), c('ffe078', rough=.35)
    for i, (x, y, s) in enumerate(done): z = .001 + i * .0002; disc(x, y, s * 1.10, z, F, .0008, 36); disc(x - s * .05, y + s * .06, s, z + .0008, D, .0008, 36); disc(x + s * .12, y - s * .15, s * .80, z + .0016, E, .0008, 36)
    studio_light('fff0d0')


# ---- Yiannis Pappas, taps every melon in the market, Amaliada. They all sound fine to him ----

@face('Food', melon_slice=dict(k=1))
def pappas(name, o):
    start(.05, samples=52); r = random.Random('yiannis' + name); rect(0, 0, 9, 9, -.3, c('0a0c10', rough=.6)); box = dict(w=1.04, h=1.72); t = where(name, 'paytoneone', **box); thin_ = .55 if name in ('am', 'pm') else 1
    for hexa, off, d, f in (('0e5a20', 0, .16, .3), ('9cd060', -.018, .172, .4), ('f0f8d8', -.028, .180, .5), ('f03040', -.044, .190, .32)): num(name, 'paytoneone', bump(material(color=hexcolor(hexa), rough=f, coat=.5), 60, .20, 3, .006), depth=d, bevel=.004, offset=off * thin_, at=(0, 0, -.2), **box)
    for x, y in rim(t, .012):
        if noise.noise((x * 9, y * 9, 3)) > .12: ball((x, y, -.10), .014, c('2c8c3c', rough=.4), (1, 1, 3), 1)
    K = shiny('180a08', .12)
    for x, y in inside_points(t, r, .098, .085 * thin_, 5000): a = r.random() * 6; turned((x, y, -.008), K, (.0165, .0095, .008), a, 3)
    spots([(x, y, r.uniform(.002, .004)) for x, y in inside_points(t, r, .026, .07 * thin_, 3000)], -.0092, c('ff7880', rough=.3), 6); studio_light('ffffff')


# ---- Walt Kozlowski, sews a hundred and eight stitches each, Cooperstown. Nobody has ever counted but him ----

@face('Sport', baseball_stitch=dict(k=1))
def kozlowski(name, o):
    start(.05, samples=52); rect(0, 0, 9, 9, -.16, bump(c('0c2a14', rough=1), 90, .8, 4, .012)); H = [bump(material(color=hexcolor('f4efe2'), rough=.42, coat=.15), 70, .16, 3, .004)] * 2; R = c('d01424', rough=.55); D = c('b8b09c', rough=.7)
    for si, p in enumerate(strokes(name, .84, .86)):
        low = Vector((0, 0, -.118 + .002 * si))
        if len(p) < 6 or name == 'colon': m = sum(p, Vector()) / len(p); p = [m + Vector(((k - 15) * .0045, 0, 0)) for k in range(31)]
        tube([v + low for v in p], .118, H[0], res=10); [ball(e + low, .118, H[0], sub=4) for e in (p[0], p[-1])]
        tube([v + Vector((0, 0, .001)) for v in p], .0042, D, res=2)
        for j in every(p, .036)[1:-1]: d, n = along(p, j); [tube([p[j] + n * s * .006 + Vector((0, 0, .004)), p[j] + n * s * .026 + d * .010 + Vector((0, 0, .012)), p[j] + n * s * .046 + d * .020 + Vector((0, 0, .000))], .0056, R, res=3) for s in (-1, 1)]
    studio_light()


# ---- Bea Winters, wraps for the whole department, Bath. Two metres of ribbon and no tape ----

@face('Winter festivities', gift_row=dict(k=1))
def winters(name, o):
    start(.05, samples=52); r = random.Random('bea' + name); rect(0, 0, 9, 9, -.08, c('0a0a18', rough=.7)); C = [(shiny(a, .3), shiny(b, .2)) for a, b in (('d01828', 'ffd050'), ('188848', 'f4f4f0'), ('2860c8', 'ffd050'), ('f0ece0', 'd01828'), ('8030b0', 'ff90c0'), ('f0a818', 'c01828'))]
    for i, v in enumerate(in_row(name, .162, .92, .92)):
        a, b = C[i % 6]; z = .03 + i * .004; q = r.gauss(0, .10); d = Vector((math.cos(q), math.sin(q), 0)); n = Vector((-d.y, d.x, 0)); w, h = r.uniform(.100, .118), r.uniform(.086, .104); e = v + Vector((0, 0, z)) - n * .012; bar(e + Vector((0, 0, .040)), d, w, h, .08, a, .006); top = Vector((0, 0, .043)); bar(e + top, d, .020, h + .003, .006, b, .001); bar(e + top, d, w + .003, .020, .006, b, .001); bar(e + n * h * .5 * .62 + top + Vector((0, 0, .002)), d, w + .010, h * .34, .012, a, .003); bar(e + n * h * .5 * .62 + top + Vector((0, 0, .004)), d, .020, h * .345, .012, b, .001); k = e + n * (h * .5 + .004) + Vector((0, 0, .050))
        for s in (-1, 1): l_ = [k + d * s * math.sin(u) * .034 + d * s * .006 + n * (math.sin(u * 2) * .013 + .016 * math.sin(u)) for u in [m * math.pi / 12 for m in range(13)]]; tube(l_, .0068, b, res=4)
        ball(k + Vector((0, 0, .004)), .0115, b, sub=2)
    studio_light('fff4e0')


# ---- Nils Bergqvist, plants two for every one he cuts, Jokkmokk ----

@face('Winter festivities', pine_row=dict(k=1))
def bergqvist(name, o):
    start(.05, samples=52); r = random.Random('nils' + name); rect(0, 0, 9, 9, -.08, bump(c('081634', rough=.8), 4, .6, 6, .04)); G = [c(q, rough=.8) for q in ('1c6c38', '165a2e', '248044')]; N = c('f4f8ff', rough=.8); T_ = c('4a2c18', rough=.9); Y = lamp('ffd860', 3); B = [lamp(q, 1.6) for q in ('ff4040', 'ffc040', '50b0ff', 'ff70c0')]
    for i, v in enumerate(in_row(name, .168, .92, .92)):
        z = .02 + i * .006; s = r.uniform(.92, 1.08); rect(v.x, v.y - .070 * s, .018, .030, z, T_, .02)
        for k, (y, w, h) in enumerate(((-.060, .062, .062), (-.024, .050, .056), (.010, .036, .054))): p = [(v.x - w * s, v.y + y * s), (v.x + w * s, v.y + y * s), (v.x, v.y + (y + h) * s)]; sheet(p, z + .010 + k * .012, G[(i + k) % 3], .012, .002); f = .46; sheet([(v.x - w * s * f, v.y + (y + h * (1 - f)) * s), (v.x - w * s * f * .3, v.y + (y + h * (1 - f) - .010) * s), (v.x + w * s * f * .4, v.y + (y + h * (1 - f) - .004) * s), (v.x + w * s * f, v.y + (y + h * (1 - f)) * s), (v.x, v.y + (y + h + .002) * s)], z + .0125 + k * .012, N, .004)
        for k in range(6): x, y = ((-.034, -.044), (.030, -.040), (0, -.050), (-.022, -.008), (.024, -.006), (.004, .020))[k]; ball((v.x + x * s, v.y + y * s, z + .046), .0062, B[(i + k) % 4], sub=2)
        a0 = math.pi / 2; sheet([(v.x + math.cos(a0 + e * math.pi / 5) * (.0165 if e % 2 == 0 else .007), v.y + .068 * s + math.sin(a0 + e * math.pi / 5) * (.0165 if e % 2 == 0 else .007)) for e in range(10)], z + .055, Y, .003)
    studio_light('e8f0ff', 'ffc080')
