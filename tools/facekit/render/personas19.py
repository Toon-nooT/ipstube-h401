"""Makers with full pockets: beans, keys, dominoes, acorns (see personas.py)"""
from personas18 import *


# ---- Moana Rapata, counts arms at low tide, Kaikoura ----

@face('Animals', starfish_row=dict(k=1))
def rapata(name, o):
    start(.05, samples=52); r = random.Random('moana' + name); rect(0, 0, 9, 9, -.07, bump(c('06182a', rough=.6), 40, .8, 6, .02)); C = [bump(c(q, rough=.6), 60, .7, 3, .012) for q in ('ff7020', 'ff9030', 'f04838', 'ffb040')]; D = c('ffe0a0', rough=.5)
    for i, v in enumerate(in_row(name, .146, .92, .92)):
        z = .01 + i * .004; a0 = r.random() * 6; m = C[i % 4]; R = r.uniform(.074, .086)
        for k in range(5):
            a = a0 + k * math.tau / 5; u = Vector((math.cos(a), math.sin(a), 0)); radii(tube([v + Vector((0, 0, z + .010 - e * .02)) + u * R * e for e in (0, .3, .6, .85, 1)], 1, m, res=6), lambda e, n: (.0215, .0190, .0145, .0095, .004)[e]); [ball(v + u * R * e + Vector((0, 0, z + .010 - e * .02 + .0195 - e * .0125)), .0038, D, sub=1) for e in (.18, .36, .54, .72)]
        ball(v + Vector((0, 0, z + .008)), .024, m, sub=3)
    studio_light('ffffff')


# ---- Tilde Holm, plants half of what she finds, Djurgarden. The jays plant the rest ----

@face('Nature', acorn_row=dict(k=1))
def tholm(name, o):
    start(.05, samples=52); r = random.Random('tilde' + name); rect(0, 0, 9, 9, -.08, bump(c('100c08', rough=1), 14, .9, 8, .05)); N = [shiny(q, .2) for q in ('c87828', 'b86820', 'd89038')]; K = bump(c('7a5228', rough=.9), 130, 1, 2, .012); S = c('4a3018', rough=.8)
    for i, v in enumerate(in_row(name, .132, .92, .92)):
        z = .01 + i * .004; a = -math.pi / 2 + r.gauss(0, .35); u = Vector((math.cos(a), math.sin(a), 0)); o_ = v + Vector((0, 0, z)); radii(tube([o_ + u * e for e in (-.020, .0, .025, .050, .064, .072)], 1, N[i % 3], res=8), lambda e, n: (.036, .0385, .036, .023, .008, .002)[e]); radii(tube([o_ + u * e for e in (-.048, -.040, -.022, -.004)], 1, K, res=8), lambda e, n: (.012, .034, .0445, .0425)[e]); tube([o_ - u * .046, o_ - u * .064 + Vector((.006, 0, 0))], .0058, S, res=3)
    studio_light('ffe8c8')


# ---- Cornelius Lock, has one for every door in the old town and some for doors that are gone, Bruges ----

@face('Everyday life', key_row=dict(k=1))
def lock(name, o):
    start(.05, samples=52); r = random.Random('cornelius' + name); rect(0, 0, 9, 9, -.05, bump(c('0e0a12', rough=.9), 60, .5, 5, .01)); M = [material(color=hexcolor(q), metal=1, rough=.26) for q in ('f0b848', 'd8dce4', 'd08050', 'c8a048')]
    for i, v in enumerate(in_row(name, .082, .90, .92)):
        z = .01 + (i % 3) * .010; m = M[(i * 3) % 4]; a = math.pi / 2 + (.55 if i % 2 else -.55) + r.gauss(0, .12); u = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-u.y, u.x, 0)); o_ = v + Vector((0, 0, z)); q = torus(.0225, .0068, m, 28, 8); q.location = o_ + u * .046; tube([o_ + u * .024, o_ - u * .070], .0072, m, res=4); q = torus(.0090, .0035, m, 18, 6); q.location = o_ + u * .016; [bar(o_ - u * e + w * .013 + Vector((0, 0, .003)), w, .022, .0095, .009, m, .001) for e in (.050, .066)]
    studio_light('fff0d0', much=230)


# ---- Yirga Bekele, roasts by ear, Addis Ababa. Second crack, and not a moment later ----

@face('Food', coffee_beans=dict(k=1))
def bekele(name, o):
    start(.05, samples=52); r = random.Random('yirga' + name); rect(0, 0, 9, 9, -.10, c('0a0c10', rough=.7)); t = where(name, 'paytoneone', w=1.02, h=1.68); C = [shiny(q, .24) for q in ('8a4c20', '7a4018', '9c5c2a', '6c3816')]; K = c('2a1206', rough=.7)
    for layer in range(2):
        for x, y in inside_points(t, r, .050, .026, 9000, 900):
            a = r.random() * 6; z = layer * .022 + r.uniform(0, .008); u = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-u.y, u.x, 0)); e = Vector((x, y, z)); turned(e, C[r.randrange(4)], (.0385, .0275, .019), a, 3)
            if layer or r.random() < .4: tube([e + u * (k - 3) * .0108 + w * math.sin((k - 3) * .9) * .0035 + Vector((0, 0, .0185 * math.sqrt(max(.05, 1 - ((k - 3) * .0108 / .040) ** 2)))) for k in range(7)], .0028, K, res=2)
    studio_light('ffe8c8', much=260)


# ---- Billie Sharpe, picks them up for a living, Wimbledon. Has never been hit, she says ----

@face('Sport', tennis_balls=dict(k=1))
def sharpe(name, o):
    start(.05, samples=52); r = random.Random('billie' + name); rect(0, 0, 9, 9, -.09, bump(c('0a2412', rough=1), 120, .8, 3, .010)); Y = [bump(c(q, rough=1), 170, .9, 2, .006) for q in ('d8f020', 'ccec18')]; W = c('f8fce8', rough=.8)
    for i, v in enumerate(in_row(name, .142, .92, .92)):
        s = .066; o_ = v + Vector((0, 0, i * .001)); ball(o_, s, Y[i % 2], sub=4); R = Matrix.Rotation(r.random() * 6, 4, 'Z') @ Matrix.Rotation(r.uniform(-.6, .6), 4, 'X'); pts = []
        for k in range(49): f = k * math.tau / 48; q = Vector((math.cos(f) + .32 * math.cos(3 * f), math.sin(f) - .32 * math.sin(3 * f), 1.05 * math.sin(2 * f))); pts.append(o_ + (R @ q).normalized() * s * 1.004)
        tube(pts, .0036, W, res=2)
    studio_light('ffffff')


# ---- Ramon Castillo, plays on the same corner since 1961, Havana. The table is older ----

@face('Games of thought', domino_line=dict(k=1))
def castillo(name, o):
    start(.05, samples=52); r = random.Random('ramon' + name); rect(0, 0, 9, 9, -.05, bump(c('0c1c14', rough=.8), 90, .5, 3, .006)); I = [shiny(q, .22) for q in ('f8f2e0', 'f4ecd6')]; K = c('101014', rough=.35); P = {1: ((0, 0),), 2: ((-1, 1), (1, -1)), 3: ((-1, 1), (0, 0), (1, -1)), 4: ((-1, 1), (1, 1), (-1, -1), (1, -1)), 5: ((-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)), 6: ((-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)), 0: ()}; n0 = r.randrange(7)
    for si, p in enumerate(strokes(name, .90, .90)):
        js = every(p, .162) if len(p) > 6 and name != 'colon' else [0, len(p) - 1]
        for a, b in zip(js, js[1:]):
            u, v = p[a], p[b]; d = (v - u); L0 = d.length; d = d.normalized() if L0 > .02 else Vector((0, 1, 0)); w = Vector((-d.y, d.x, 0)); m = (u + v) / 2 + Vector((0, 0, si * .016)); n1 = r.randrange(7); bar(m + Vector((0, 0, .016)), d, .150, .078, .03, I[si % 2], .008); bar(m + Vector((0, 0, .0172)), w, .060, .0036, .002, K, 0)
            for s, k in ((-1, n0), (1, n1)): [disc(*(m + d * (s * .0375 + y * .0205) + w * x * .0205)[:2], .0072, m.z + .0178, K, .002, 14) for x, y in P[k]]
            n0 = n1
    studio_light()


# ---- Aurelie Blanc, up at five for the wind, Chateau-d'Oex. Lands where she lands ----

@face('Travel', airballoon_row=dict(k=1))
def blanc(name, o):
    start(.05, samples=52); r = random.Random('aurelie' + name); [rect(0, -1.2 + i * .06, 2, .062, -.4, lamp(q, 1)) for i in range(41) for q in ['%02x%02x%02x' % tuple(int(u + (v - u) * min(1, i / 30)) for u, v in zip((52, 30, 70), (6, 8, 32)))]]; C = [(shiny(a, .35), shiny(b, .35)) for a, b in (('e82838', 'ffd040'), ('2080e0', 'f8f8f0'), ('ff8018', 'ffe8b0'), ('8040c0', 'ff90c0'), ('20a060', 'f0f080'))]; B = c('8a5a2c', rough=.8); K = c('d8c8a8', rough=.7)
    for i, v in enumerate(in_row(name, .164, .92, .90)):
        z = .03 + i * .004; pair = C[i % 5]
        for k in range(7):
            f0, f1 = (k - 3.5) / 3.5, (k - 2.5) / 3.5; pts = []
            for e in range(11): h = e / 10; w = .056 * (math.sin(math.pi * (.16 + .84 * h)) ** .62 if h < 1 else 0); pts.append((v.x + math.sin(f1 * math.pi / 2) * w, v.y - .026 + h * .104))
            for e in range(10, -1, -1): h = e / 10; w = .056 * (math.sin(math.pi * (.16 + .84 * h)) ** .62 if h < 1 else 0); pts.append((v.x + math.sin(f0 * math.pi / 2) * w, v.y - .026 + h * .104))
            sheet(pts, z + .030 * math.cos((f0 + f1) / 2 * math.pi / 2), pair[k % 2], .006, .001)
        rect(v.x, v.y - .062, .028, .022, z + .02, B, .024, 0, .003); [tube([(v.x + s * .013, v.y - .052, z + .015), (v.x + s * .026, v.y - .026, z + .015)], .0018, K, res=1) for s in (-1, 1)]; ball((v.x, v.y - .034, z + .016), .0062, lamp('ffc040', 4), (.8, 1.3, .8), 2)
    studio_light('fff0d8')


# ---- Hansi Riegel, pours the moulds and eats the heads, Bonn ----

@face('Food', gummy_bears=dict(k=1))
def riegel(name, o):
    start(.05, samples=56); r = random.Random('hansi' + name); rect(0, 0, 9, 9, -.08, c('0c0a14', rough=.6)); C = [material(color=hexcolor(q), rough=.10, coat=1, emit=hexcolor(q), strength=.28) for q in ('f01828', 'ff8a10', 'ffe020', '20c040', 'f8f0d0')]
    for i, v in enumerate(in_row(name, .158, .92, .92)):
        m = C[i % 5]; z = .01 + i * .004; at = lambda x, y, h=0: (v.x + x, v.y + y, z + h); B = lambda x, y, h, s: ball(at(x, y, h), 1, m, s, 3)
        B(0, -.018, 0, (.036, .046, .030)); B(0, .040, .002, (.031, .029, .026)); [B(s * .021, .064, 0, (.0115, .0115, .010)) for s in (-1, 1)]; B(0, .034, .022, (.0125, .0095, .0095)); [B(s * .026, .002, .018, (.0115, .0195, .0115)) for s in (-1, 1)]; [B(s * .024, -.054, .012, (.0155, .0180, .0165)) for s in (-1, 1)]
    studio_light('ffffff', much=230)


# ---- Father Ailbhe, looks after one garden and one bench, Glendalough. It took forty years to look untouched ----

@face('Nature', moss_cushion=dict(k=1))
def ailbhe(name, o):
    start(.05, samples=56); r = random.Random('ailbhe' + name); rect(0, 0, 9, 9, -.14, bump(c('14161a', rough=1), 11, 1, 9, .06)); box = dict(w=.98, h=1.62); q = num(name, 'paytoneone', c('2a5a14', rough=1), depth=.10, bevel=.04, at=(0, 0, -.12), **box); t = where(name, 'paytoneone', w=1.02, h=1.66); G = [c(q, rough=1) for q in ('5a9a20', '78b428', '3e7c18', '98cc38')]; W = c('fff8f0', rough=.6); Y = c('ffd020', rough=.6)
    for x, y in inside_points(t, r, .030, .004, 26000, 1700): s = r.uniform(.016, .028); h = noise.noise((x * 6, y * 6, 1)) * .03; ball((x, y, -.015 + h), s, G[min(3, max(0, int(1.6 + noise.noise((x * 9, y * 9, 5)) * 3 + r.gauss(0, .6))))], (1, 1, .8), 1)
    for x, y in inside_points(t, r, .21, .05, 2000): z = .025 + noise.noise((x * 6, y * 6, 1)) * .03; [ball((x + math.cos(k * math.tau / 5) * .0115, y + math.sin(k * math.tau / 5) * .0115, z), .0088, W, (1, 1, .5), 1) for k in range(5)]; ball((x, y, z + .004), .0066, Y, sub=1)
    studio_light('fff8e0')


# ---- Zelda Krug, chases storms in a hatchback, Tulsa. The hatchback has opinions about that ----

@face('Physics and science', bolt_row=dict(k=1))
def krug(name, o):
    start(.0, samples=44); r = random.Random('zelda' + name); rect(0, 0, 12, 12, -1, c('03030c')); P = [(.012, .078), (-.036, -.010), (-.006, -.010), (-.022, -.078), (.040, .018), (.008, .018), (.030, .078)]; Y = (('ffd818', 'fffbe0'), ('ffb810', 'fff4c0'))
    for i, v in enumerate(in_row(name, .140, .92, .92)):
        a, b = Y[i % 2]; z = i * .004; q = r.gauss(0, .10); s = r.uniform(.94, 1.08); at = lambda x, y, k: (v.x + (x * k * math.cos(q) - y * k * math.sin(q)) * s, v.y + (x * k * math.sin(q) + y * k * math.cos(q)) * s)
        for R, m in ((.130, .022), (.095, .045), (.068, .06)): disc(v.x, v.y, R, -.02 - R * .05 - i * .0001, see_through('ff9010', m), .0004, 26)
        sheet([at(x, y, 1) for x, y in P], z, lamp(a, 1.6), .001); sheet([at(x * .52, y * .74, 1) for x, y in P], z + .002, lamp(b, 2.6), .001)
    front(2.4)


# ---- Edda Kauz, rings them at midnight, Bavarian Forest. They look at her as if she's late ----

@face('Animals', owl_row=dict(k=1))
def kauz(name, o):
    start(.05, samples=52); r = random.Random('edda' + name); rect(0, 0, 9, 9, -.08, c('060814', rough=.9)); C = [(bump(c(a, rough=.9), 90, .6, 3, .006), c(b, rough=.9)) for a, b in (('a86c38', 'f0d8a8'), ('c0c4d0', 'f8f8fc'), ('8a5c3a', 'e0c090'), ('d89848', 'fce8c0'))]; Y = lamp('ffc818', 2.6); K = c('060608', rough=.1, coat=1); O = c('ff9018', rough=.4)
    for i, v in enumerate(in_row(name, .158, .92, .92)):
        a, b = C[i % 4]; z = .01 + i * .004; at = lambda x, y, h=0: (v.x + x, v.y + y, z + h); ball(at(0, -.008), 1, a, (.050, .066, .036), 4); ball(at(0, -.026, .018), 1, b, (.032, .040, .022), 3)
        for s in (-1, 1): sheet([at(s * .014, .044)[:2], at(s * .044, .034)[:2], at(s * .040, .076)[:2]][::s], z + .022, a, .012, .002); ball(at(s * .019, .024, .022), 1, b, (.0215, .0215, .014), 3); ball(at(s * .018, .024, .032), 1, Y, (.0145, .0145, .008), 3); ball(at(s * .017, .024, .0385), 1, K, (.0070, .0070, .004), 2); turned(at(s * .046, -.016, .004), a, (.014, .042, .026), s * .18); [ball(at(s * .014 + k * .008, -.072, .014), .0062, O, (1, 1.4, 1), 1) for k in (-1, 0, 1)]
        sheet([at(-.0075, .012)[:2], at(.0075, .012)[:2], at(0, -.008)[:2]][::-1], z + .046, O, .008, .001)
    studio_light('ffffff')


# ---- Granny Osei, shells them on the step, Kumasi. Whoever passes gets a bowl to do ----

@face('Food', green_peas=dict(k=1))
def osei(name, o):
    start(.05, samples=52); r = random.Random('osei' + name); rect(0, 0, 9, 9, -.10, c('0a0c12', rough=.7)); t = where(name, 'paytoneone', w=1.02, h=1.68); C = [shiny(q, .22) for q in ('68c020', '7cd030', '58ac18', '90dc48')]; g = .061
    for layer, off in ((0, 0), (1, .5)):
        for j in range(-32, 33):
            for i in range(-11, 12):
                x, y = (i + (.5 if j % 2 else 0) + off) * g + r.gauss(0, .004), (j + off * .67) * g * .866 + r.gauss(0, .004)
                if t(x, y) and (layer == 0 or r.random() < .55 and all(t(x + a * .03, y + b * .03) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))): ball((x, y, layer * .044 + r.uniform(0, .006)), r.uniform(.0275, .0315), C[r.randrange(4)], sub=3)
    studio_light('ffffff')
