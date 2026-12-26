"""Cars in a jam, books on a shelf, a stadium with coloured cards, eggs in a box, keys, road signs, stripes and balloons"""
from personas51 import *


def lay_jam(name, o):
    """Bumper to bumper from above, all along the digit"""
    start(.05, samples=56); front(2.4); r = random.Random(name + 'jam'); g = bump(c(of(name, o['grounds']), rough=1), 70, .5, 5, .01); rect(0, 0, 9, 9, -.40, g); L_ = paths(name, .86, .90) if name not in ('am', 'pm') else []; road, edge = c(o['road'], rough=.95), c('e8e4d8', rough=.9); glass = c('182838', rough=.1, coat=1); K = [c(q, rough=.2, coat=1) for q in o['cars']]
    if name in ('am', 'pm'): outlined(name, 'LilitaOne', o['cars'][nr(name) % 3], o['road'], -.3, .95, 1.4); daylight(much=280); return
    for p in L_:
        P = [q for q, _ in walk(p, .02)] or p
        if name == 'colon' or len(P) < 4: disc(P[0].x, P[0].y, .215, -.355, edge, .02); disc(P[0].x, P[0].y, .200, -.345, road, .02); car(P[0], Vector((1, 0, 0)) if P[0].y > 0 else Vector((-1, 0, 0)), r.choice(K), glass, r); continue
        for w, z, m in ((.128, -.365, edge), (.116, -.350, road)):
            for k, q in enumerate(P[::2]): disc(q.x, q.y, w, z + k * .00004, m, .02, 32)
    done = []; last = None
    for p in L_:
        for q, t in (walk(p, .205, .07) if name != 'colon' else ()):
            if any((q - d).length < .132 for d in done): continue
            m = r.choice([k for k in K if k is not last]); last = m; done.append(q); car(q + Vector((r.uniform(-.010, .010), r.uniform(-.010, .010), 0)), t, m, glass, r)
    n = 0
    for _ in range(500):
        x, y = r.uniform(-.68, .68), r.uniform(-1.18, 1.18)
        if n < 34 and all(math.hypot(x - q.x, y - q.y) > .20 for p in L_ for q, _ in walk(p, .06)): n += 1; s = r.uniform(.035, .075); tree = c(r.choice(o['trees']), rough=.9); [ball((x + r.uniform(-.4, .4) * s, y + r.uniform(-.4, .4) * s, -.34 + r.uniform(0, .05)), s * r.uniform(.6, .9), tree, sub=2) for _ in range(4)]
    light('SUN', (-2, 2, 3.4), (0, 0, 0), 2.6, hexcolor('fff0d8'), .03); surroundings('ffffff d8e8ff a0b8d8', .7, 2)


def car(q, t, m, glass, r, s=1):
    a = math.atan2(t.y, t.x); f = lambda u, v: (q.x + u * math.cos(a) - v * math.sin(a), q.y + u * math.sin(a) + v * math.cos(a)); L, W = .165 * s, .084 * s
    rect(q.x, q.y, L, W, -.285, m, .045, a, bevel=.018); x, y = f(-.008, 0); rect(x, y, L * .58, W * .84, -.262, glass, .03, a, bevel=.012); rect(x, y, L * .36, W * .78, -.252, m, .03, a, bevel=.012)
    for e in (-1, 1): x, y = f(L * .47, e * W * .32); disc(x, y, .009, -.280, lamp('fff4c0', 1.6), .02, 12); x, y = f(-L * .47, e * W * .32); disc(x, y, .008, -.280, lamp('ff3020', 1.2), .02, 12)


ROWS = {'0': '### #.# #.# #.# ###', '1': '.#. ##. .#. .#. ###', '2': '### ..# ### #.. ###', '3': '### ..# ### ..# ###', '4': '#.# #.# ### ..# ..#', '5': '### #.. ### ..# ###', '6': '### #.. ### #.# ###', '7': '### ..# ..# ..# ..#', '8': '### #.# ### #.# ###', '9': '### #.# ### ..# ###', 'colon': '... .#. ... .#. ...'}
def lay_shelf(name, o):
    """Somebody has put the coloured books where they make a digit"""
    start(.05, samples=56); front(2.4); r = random.Random(name + o['wood']); wood = bump(c(o['wood'], rough=.6), 14, .15, 4, .003, (1, 9, 1)); rect(0, 0, 9, 9, -.42, bump(c(o['back'], rough=.9), 30, .1, 3, .002)); H = .455; M = ROWS.get(name, '... ... ... ... ...').split(); hot = of(name, o['hot'])
    for e in (-1, 1): rect(e * .655, 0, .05, 3, .0, wood, .40)
    for j in range(6): rect(0, 1.10 - j * H, 1.30, .042, .0, wood, .40)
    for j in range(5):
        y0 = 1.10 - (j + 1) * H + .021
        for i in range(-1, 4):
            a, b = {-1: (-.63, -.555), 3: (.555, .63)}.get(i, (-.555 + i * .37, -.555 + (i + 1) * .37)); on = 0 <= i < 3 and M[j][i] == '#'; n = 1 if i in (-1, 3) else r.choice((5, 6)); w = (b - a) / n
            for k in range(n):
                h = r.uniform(.335, .395) if on else r.uniform(.28, .385); q = r.choice(hot if on else o['pale']); x = a + (k + .5) * w; z = r.uniform(-.06, .0); rect(x, y0 + h / 2, w * .93, h, z, c(q, rough=.55), .26, bevel=.006)
                for v in r.choice(((.18, .82), (.80,), (.22, .30))): rect(x, y0 + h * v, w * .80, .010, z + .004, c('f8e8c0' if on else 'b8b0a4', rough=.4), .005)
    if name in ('am', 'pm'): num(name, 'LilitaOne', c(hot[0], rough=.5), w=.95, h=1.4, at=(0, -.02, .02), depth=.08, bevel=.01)
    daylight(much=300)


def lay_stadium(name, o):
    """Everybody on the stand holds up a card"""
    start(.05, samples=48); front(2.4); r = random.Random(name + o['base']); rect(0, 0, 9, 9, -.3, c(o['base'], rough=.95)); a, b = of(name, o['cards']); t = opening(name, where(name, o['font'], w=1.12, h=1.92)); W, H = .104, .100; Ka, Kb = [[bump(c(q, rough=.8), 40, .05, 2, .001) for q in (x, tint(x, .90), tint(x, 1.08))] for x in (a, b)]; skin = [c(q, rough=.8) for q in ('f0c8a0', 'c88858', '8c5838', '5c3420', 'f8d8b8')]; hair = [c(q, rough=.9) for q in ('201410', '5c3818', 'c89848', '88858c', '903818')]
    for j in range(-12, 13):
        rect(0, j * H - .052, 3, .010, -.10, c('60646c', rough=.9), .02)
        for i in range(-7, 8):
            x, y = (i + (j % 2) * .5 - .25) * W + r.gauss(0, .002), j * H; on = t(x, y); z = r.uniform(-.01, .02); q = rect(x, y - .012, W * .90, H * .74, z, r.choice(Ka if on else Kb), .006, r.gauss(0, .05)); q.rotation_euler.x = r.uniform(-.15, .10); h = r.choice(hair); ball((x, y + H * .40, -.03), .021, r.choice(skin), sub=2); ball((x, y + H * .47, -.034), .021, h, sub=2)
    daylight(much=290)


def tint(q, k): return ''.join('%02x' % max(0, min(255, int(int(q[i:i + 2], 16) * k))) for i in (0, 2, 4))


def lay_eggs(name, o):
    """A box for nine eggs, and as many as it takes"""
    start(.05, samples=60); front(2.4); rect(0, 0, 9, 9, -.55, bump(c(o['cloth'], rough=.95), 90, .2, 3, .003)); n = nr(name); W = .405; box = bump(c(o['box'], rough=1), 220, .5, 4, .004); Y = .17
    if o.get('checks'):
        for i in range(-4, 5):
            for j in range(-7, 8):
                if (i + j) % 2: rect(i * .17, j * .17, .17, .17, -.548, c(o['checks'], rough=.95), .004)
    if n > 9:
        if name == 'colon':
            for y in (.30, -.30): ball((0, y, -.40), .17, bump(c(o['eggs'][0 if y > 0 else 2], rough=.45, coat=.15), 200, .05, 2, .001), (1, 1.25, 1), 5)
        elif name != 'space': num(name, 'chango', c(o['ink'], rough=.6), w=.9, h=1.2, depth=.10, at=(0, 0, -.54))
        daylight(much=280); return
    rect(0, Y, W * 3 + .06, W * 3 + .06, -.36, box, .18, bevel=.05); fill_ = {1: (4,), 2: (3, 5), 3: (0, 4, 8), 4: (0, 2, 6, 8), 5: (0, 2, 4, 6, 8), 6: (0, 2, 3, 5, 6, 8), 7: (0, 2, 3, 4, 5, 6, 8), 8: (0, 1, 2, 3, 5, 6, 7, 8), 9: range(9), 0: ()}[n]; r = random.Random(name)
    for k in range(9):
        x, y = (k % 3 - 1) * W, Y + (1 - k // 3) * W; disc(x, y, W * .455, -.345, c(tint(o['box'], .62), rough=1), .02); disc(x, y, W * .40, -.335, c(tint(o['box'], .42), rough=1), .02)
        if k in fill_: ball((x, y, -.24), W * .385, bump(c(r.choice(o['eggs']), rough=.45, coat=.15), 200, .05, 2, .001), (1, 1.02, 1.1), 5)
    for i in range(2):
        for j in range(2): ball(((i - .5) * W, Y + (j - .5) * W, -.36), .075, box, (1, 1, 1.9), 3)
    num(name, 'LilitaOne', c(o['ink'], rough=.6), w=.50, h=.40, at=(0, -.84, -.50), depth=.05, bevel=.008); daylight(much=280)


def lay_keys(name, o):
    """A hotel's key with its heavy tag, on the board behind the desk"""
    start(.05, samples=72); front(2.4); r = random.Random(name); rect(0, 0, 9, 9, -.5, bump(c(o['board'], rough=.6, coat=.2), 10, .25, 5, .004, (1, 10, 1))); brass = material(color=hexcolor('e0b050'), metal=1, rough=.24); a, b = of(name, o['tags']); m = c(a, rough=.25, coat=.8); disc(0, 1.06, .05, -.22, brass, .24); T = .34
    tube([Vector((.10 * math.cos(q), .98 + .10 * math.sin(q), -.24)) for q in (math.tau * k / 40 for k in range(41))], .013, brass)
    P = [(0, .90), (.20, .82), (.52, .30), (.52, -.62), (.36, -.86), (-.36, -.86), (-.52, -.62), (-.52, .30), (-.20, .82)]; q = mesh('tag', [(x, y, -.25) for x, y in P], [tuple(range(len(P) - 1, -1, -1))], m); k = q.modifiers.new('s', 'SOLIDIFY'); k.thickness, k.offset = .10, 0; k = q.modifiers.new('b', 'BEVEL'); k.width, k.segments = .045, 5
    disc(0, .76, .045, -.19, brass, .02); num(name, o['font'], c(b, rough=.4), w=.74, h=1.0, at=(0, -.20, -.20), depth=.02, bevel=.004); e = 1 if nr(name) % 2 else -1
    kx, ky = .47 * e, .60; tube([Vector((.09 * e, .99, -.16)), Vector((.26 * e, .93, -.13)), Vector((kx - .06 * e, ky + .10, -.12))], .010, brass); tube([Vector((kx + .085 * math.cos(q), ky + .085 * math.sin(q), -.10)) for q in (math.tau * k / 30 for k in range(31))], .026, brass)
    rect(kx, ky - .36, .050, .56, -.075, brass, .05, bevel=.018); [rect(kx + .055 * e, ky - y, .085, h, -.08, brass, .035, bevel=.006) for y, h in ((.46, .045), (.53, .035), (.60, .050))]; rect(kx, ky - .13, .085, .035, -.07, brass, .06, bevel=.01); daylight(much=300)


def lay_sign(name, o):
    """A road sign somewhere in the country"""
    start(.05, samples=52); front(2.4); C = of(name, o['skies']); sky(tuple((k / (len(C) - 1), q) for k, q in enumerate(C))); r = random.Random(name + 'sign'); n = nr(name); side = 1 if n % 2 else -1
    for k in range(2): puff(r.uniform(-.6, .6), r.uniform(.8, 1.15), -1.2, r.uniform(.14, .24), c('ffffff', rough=.9), r)
    H = of(name, o['hills'])
    for k, q in enumerate(H): hill(-1.0 + k * .30, -.50 - k * .20, c(q, rough=.95), 9 + n + k * 4, .10)
    stand(of(name, o['who']), .40 * side, -.80, .10, .42); stand(of(name, o['trees']), -.46 * side, -.58, -.3, .50); post = material(color=hexcolor('b8c0c8'), metal=1, rough=.35); rect(0, -.70, .075, 1.6, -.12, post, .05, bevel=.02); kind = n % 3; Y = .28; ring, face_, ink = (('d82028', 'ffffff', '181818'), ('ffffff', '1860b0', 'ffffff'), ('181818', 'f8c820', '181818'))[kind]
    if kind == 2:
        rect(0, Y, 1.02, 1.02, -.04, c(ring, rough=.3, coat=.6), .05, math.pi / 4, bevel=.05).scale.y *= 1.0; rect(0, Y, .94, .94, -.02, c(face_, rough=.3, coat=.6), .05, math.pi / 4, bevel=.045)
    else: disc(0, Y, .62, -.04, c(ring, rough=.3, coat=.6), .05); disc(0, Y, .505 if kind == 0 else .585, -.02, c(face_, rough=.3, coat=.6), .05)
    num(name, 'archivoblack', c(ink, rough=.5), w=.62, h=.80 if name != 'colon' else 1.0, at=(0, Y, -.02), depth=.012, bevel=.0); daylight(much=300)


def lay_stripes(name, o):
    """Only the way of the stripes changes where the digit is"""
    start(.0, samples=40); front(2.4); a, b, e, d = of(name, o['inks']); W = o.get('w', .075); A, B = c(a, rough=.8), c(b, rough=.8); rect(0, 0, 9, 9, -.30, B)
    for k in range(-24, 25): rect(k * W * 2 * .7071, k * W * 2 * .7071 * (1 if o.get('slant', 1) else 0), W, 5, -.28, A, .02, -math.pi / 4 if False else math.pi / 4)
    if name != 'space':
        t = where(name, o['font'], w=1.12, h=1.86); num(name, o['font'], c(d, rough=.8), w=1.12, h=1.86, at=(0, 0, -.27), depth=.06, bevel=.0); n = int(2.4 / W); E = c(e, rough=.8)
        for k in range(-n, n + 1):          # Across the digit the other way, cut to its shape
            run_ = None; s = -1.7
            while s <= 1.7:
                x, y = (s + k * W * 2) * .7071, (-s + k * W * 2) * .7071; on = abs(x) < .7 and abs(y) < 1.15 and t(x, y)
                if on and run_ is None: run_ = s
                if not on and run_ is not None:
                    m = (run_ + s) / 2
                    if s - run_ > .03: rect((m + k * W * 2) * .7071, (-m + k * W * 2) * .7071, s - run_, W, -.205, E, .010, -math.pi / 4)
                    run_ = None
                s += .008
    daylight('ffffff', 'ffffff', much=290)


def lay_aloft(name, o):
    """A hot-air balloon with its number, over the country"""
    start(.05, samples=60); front(2.4); C = o['sky']; sky(tuple((k / (len(C) - 1), q) for k, q in enumerate(C))); r = random.Random(name + 'up'); n = nr(name); a, b = of(name, o['silk']); side = 1 if n % 2 else -1
    for k in range(3): puff(r.uniform(-.7, .7), r.uniform(-.5, 1.1), -1.25, r.uniform(.14, .22), c('ffffff', rough=.9), r)
    for x, y, s in ((-.50 * side, -.42, .13), (.54 * side, -.60, .09)): q = c(r.choice(o['silk'])[0], rough=.5); ball((x, y, -.9), s, q, (1, 1.1, 1), 4); rect(x, y - s * 1.6, s * .4, s * .3, -.88, c('8c5c30'), .05)
    for k, q in enumerate(o['land']): hill(-1.0 + k * .25, -.78 - k * .12, c(q, rough=.95), 14 + n + k * 3, .07)
    ns, nv = 64, 30; V, F = [], []; R = .585; Y = .27
    for j in range(nv + 1):
        v = j / nv; q = math.pi * v * .86; rr = math.sin(q) * (1 - .10 * v * v) + (.0 if v < .5 else 0); y = math.cos(q) * 1.12 - (.18 * max(0, v - .55) ** 1.0)
        for i in range(ns): w = 1 + .012 * math.cos(i / ns * math.tau * 16); V.append((R * rr * w * math.cos(math.tau * i / ns), Y + R * y * 1.20, R * rr * w * math.sin(math.tau * i / ns) * .55 - .25))
    for j in range(nv): F += [(j * ns + i, j * ns + (i + 1) % ns, (j + 1) * ns + (i + 1) % ns, (j + 1) * ns + i) for i in range(ns)]
    q = mesh('silk', V, F, c(a, rough=.55, coat=.1), smooth=True); q.data.materials.append(c(b, rough=.55, coat=.1))
    for f in q.data.polygons: f.material_index = 1 if f.index // ns < 5 or f.index // ns >= nv - 5 else 0
    q.data.update(); bot = min(v[1] for v in V)
    for e in (-.11, .11): tube([Vector((e * 1.6, bot + .02, -.2)), Vector((e, bot - .20, -.2))], .006, c('403020'))
    rect(0, bot - .27, .26, .16, -.10, bump(c('a86c38', rough=.9), 60, .8, 2, .01), .2, bevel=.03); s = .15; stand(of(name, o['who']), 0, bot - .14, -.16, s)
    num(name, o['font'], c(b if b != a else 'ffffff', rough=.6), w=.78, h=.88, at=(0, Y + .03, .05), depth=.03, bevel=.004); daylight(much=300)


big('Travel', lay_jam, traffic_jam=dict(grounds=('78b050', '88b858'), road='585c68', trees=('3c8038', '4c9040', '2c6c34'), cars=('e03030', 'f8c020', '2878d0', 'f8f8f8', '30a868', 'f07820', '383c48', '80c8e8')))
big('Everyday life', lay_shelf, book_shelf=dict(wood='b07840', back='6c4828', pale=('e8dcc8', 'd8c8b0', 'f0e8d8', 'c8b8a0', 'e0d0b8'), hot=(('d83030', 'e85040', 'c02028'), ('2860b0', '3878c8', '204c90'), ('208858', '30a068', '186c48'), ('e88020', 'f09838', 'd06818'), ('783898', '9048b0', '602878'))))
big('Sport', lay_stadium, stadium_cards=dict(font='LilitaOne', base='484c58', cards=(('e02830', 'f8f4ec'), ('1c50a8', 'f8d030'), ('ffffff', '188050'), ('f8c828', '181c28'), ('f07018', 'f8f4ec'))))
big('Food', lay_eggs, egg_box=dict(cloth='f8f4ec', checks='78a8d0', box='a8a098', eggs=('e8b888', 'f4e4d0', 'd89868', 'f0d0b0'), ink='c03828'), easter_eggs=dict(cloth='c8e8b8', box='e8d8b0', eggs=('f078a0', '58b8e0', 'f8d040', '88d070', 'b880e0', 'f89858'), ink='885020'))
big('Travel', lay_keys, hotel_keys=dict(board='7c4424', font='LilitaOne', tags=(('c02030', 'fff0d8'), ('186858', 'f8e0a8'), ('f0e4c8', '802028'), ('1c3c78', 'f8f0e0'), ('e09028', '381810'))))
big('Travel', lay_sign, road_signs=dict(skies=(('fff0d0', 'a8dcf4', '58a8e0'), ('ffe0c0', 'f0a898', '8878b8'), ('f0f8ff', 'b8d8e8', '78a8c8')), hills=(('88c060', '58a048', '3c8038'), ('e0b860', 'c89848', 'a87838'), ('a8c8a0', '78a880', '508868')), who=('ewe', 'deer', 'cow', 'hedgehog', 'duck', 'kangaroo', 'camel', 'horse', 'bear'), trees=('deciduous_tree', 'evergreen_tree', 'cactus')))
big('Art movements', lay_stripes, stripe_turn=dict(font='archivoblack', inks=(('f8f0e0', '182848', 'f04830', 'f8f0e0'), ('f8c830', 'c02840', '182848', 'f8f0e0'), ('88d0c8', '185060', 'f8e8c8', 'e85838'), ('f8b8c0', 'a02060', 'f8f0e0', '381850'))))
big('Travel', lay_aloft, balloon_race=dict(font='LilitaOne', sky=('ffe8c8', 'c0e4f4', '58acE8'.lower()), land=('a8c878', '78b058', '4c8c40'), silk=(('e03038', 'fff0d0'), ('f8c028', 'b02830'), ('2870c0', 'f8f0e0'), ('f07828', '482068'), ('28a088', 'fff4c8'), ('9048a8', 'f8d868'), ('f8f4ec', 'd83048')), who=('cat', 'dog_face', 'bear', 'rabbit_face', 'panda', 'fox')))
