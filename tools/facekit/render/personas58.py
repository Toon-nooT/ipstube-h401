"""More old clocks, a chemist's, a typewriter, a book that opens, an airship and a jazz band"""
from personas57 import *


def poly(P, z, m, thick=.05, bevel=.006):
    q = mesh('poly', [(x, y, z) for x, y in P], [tuple(range(len(P)))], m); area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))
    if area < 0: q.data.flip_normals()
    k = q.modifiers.new('s', 'SOLIDIFY'); k.thickness, k.offset = thick, 1
    if bevel: k = q.modifiers.new('b', 'BEVEL'); k.width, k.segments = bevel, 3
    return q


def lay_cuckoo(name, o):
    """A cuckoo clock: the digit on its dial, and with every third one the bird is out"""
    start(.05, samples=80); front(2.4); n = nr(name); q = of(name, o['walls']); rect(0, 0, 9, 9, -.60, bump(c(q, rough=.95), 40, .15, 4, .003)); W, D, L_ = wood_('8c5024'), wood_('4c2814'), wood_('b87840'); green, brass = c('3c7434', rough=.6), metal_('e0b050')
    poly([(-.44, -.52), (.44, -.52), (.44, .42), (0, .90), (-.44, .42)], -.42, W, .22)
    for e in (-1, 1):
        q = rect(e * .30, .70, .86, .11, -.12, D, .34, -e * .83, bevel=.015); q = rect(e * .30, .745, .84, .03, -.08, L_, .34, -e * .83, bevel=.01)
        for k in range(5): u = k / 4; leaf_at(e * (.10 + .46 * u), .90 - .50 * u, -.02, .20, math.pi / 2 + e * (.5 + .4 * (k % 2)), green, random.Random(k))
        for k in range(4): leaf_at(e * .45, .22 - k * .20, -.14, .17, math.pi / 2 - e * .5 + (k % 2) * .5 * e, green, random.Random(k + 9))
    rect(0, -.56, 1.02, .08, -.12, D, .34, bevel=.02); out = n % 3 == 0
    rect(0, .56, .20, .22, -.19, c('201008', rough=.9), .02); [rect(e * (.155 if out else .052), .56, .10, .22, -.16, L_, .02) for e in (-1, 1)]
    if out: k = put(thing('e:bird'), (0, .55, -.05), .22)
    disc(0, -.04, .425, -.18, D, .05, 64); disc(0, -.04, .385, -.15, c('fcf4e0', rough=.4, coat=.5), .02, 64); ink = c('38180c', rough=.5)
    for k in range(12): a = math.tau * k / 12; rect(math.sin(a) * .345, -.04 + math.cos(a) * .345, .012, .045, -.138, ink, .003, -a)
    num(name, o['font'], ink, w=.42, h=.52, at=(0, -.04, -.138), depth=.010, bevel=0)
    a = (-.30, .0, .30, .15)[n % 4]; px, py = math.sin(a) * .44, -.58 - math.cos(a) * .44; tube([Vector((0, -.58, -.22)), Vector((px, py, -.22))], .011, L_); disc(px, py, .085, -.20, brass, .02, 48)
    for e, y in ((-1, -.98 + .03 * (n % 4)), (1, -.86 - .03 * (n % 4))): tube([Vector((e * .30, -.58, -.20)), Vector((e * .30, y, -.20))], .005, brass); k = ball((e * .30, y - .09, -.20), .055, c('5c3418', rough=.7), (.8, 1.9, .8), 4)
    daylight(much=320)


def lay_station(name, o):
    """The clock over a platform, on its iron arm"""
    start(.05, samples=64); front(2.4); n = nr(name); C = of(name, o['skies']); sky(tuple((k / (len(C) - 1), q) for k, q in enumerate(C))); iron, white = c('1c2c28', rough=.4, coat=.5), c('fcfaf2', rough=.35, coat=.6)
    for k in range(-3, 4): tube([Vector((k * .30 - .9, 1.3, -1.1)), Vector((k * .30 + .5, .45, -1.1))], .010, c('6c7c84', rough=.7))
    for k in range(-5, 6): rect(k * .16, .98 - abs(k) * .012, .012, .9, -1.15, c('8c9ca0', rough=.7), .01)
    rect(0, -1.12, 3, .30, -.50, c('b0a494', rough=.9), .6); rect(0, -.985, 3, .03, -.18, c('f0c030', rough=.7), .30); e = 1 if n % 2 else -1; k = stand('locomotive', .30 * e, -.74, -.60, .56); [puff(.30 * e + x, y, -.8, s, c('f8f4f0', rough=.9), random.Random(name)) for x, y, s in ((-.12 * e, -.38, .10), (-.22 * e, -.22, .14))]
    rect(-.60 * e, .20, .09, 2.8, -.40, iron, .10, bevel=.02); rect(-.28 * e, .92, .70, .05, -.36, iron, .06, bevel=.015)
    tube([Vector((-.56 * e + .46 * e * math.sin(a), .92 - .44 * math.cos(a) + .0, -.34)) for a in (math.pi / 2 * k / 16 for k in range(17))], .016, iron); rect(0, .82, .05, .22, -.34, iron, .06)
    disc(0, .18, .565, -.16, iron, .20, 96); ring_(0, .18, .535, .030, -.15, metal_('c8a050', .3)); disc(0, .18, .51, -.14, white, .02, 96); ink = c('141c20', rough=.5)
    for k in range(60): a = math.tau * k / 60; rect(math.sin(a) * .475, .18 + math.cos(a) * .475, .007 if k % 5 else .020, .025 if k % 5 else .050, -.128, ink, .003, -a)
    num(name, o['font'], ink, w=.56, h=.66, at=(0, .18, -.128), depth=.010, bevel=0); daylight(much=290)


def lay_chemist(name, o):
    """A jar from a Victorian chemist's, with something in it that shouldn't glow"""
    start(.05, samples=96); front(2.4); r = random.Random(name + 'jar'); n = nr(name); q = of(name, o['brews']); rect(0, 0, 9, 9, -.80, wood_('38200f')); shelf = wood_('6c3c1c'); rect(0, -1.06, 3, .16, -.10, shelf, .70, bevel=.02); rect(0, 1.12, 3, .12, -.20, shelf, .60, bevel=.02)
    for k, (x, h, qq) in enumerate(((-.56, .9, '3c6c4c'), (.56, .74, '6c3c5c'))): kk = cylinder((0, 0, 0), .15, h, c(qq, rough=.15, coat=1), verts=40, bevel=.02); kk.matrix_world = Matrix.Translation((x, -.98 + h / 2, -.52)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    turned = lambda R, h, y, z, m, b=0: setattr(cylinder((0, 0, 0), R, h, m, verts=96, bevel=b), 'matrix_world', Matrix.Translation((0, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    turned(.47, 1.36, -.30, -.42, c(q, rough=.08, coat=1), .06); turned(.475, .10, -.92, -.42, c(tint(q, .6), rough=.1, coat=1), .03); turned(.20, .26, .50, -.42, c(q, rough=.08, coat=1), .03); turned(.25, .06, .60, -.42, c(tint(q, 1.25), rough=.1, coat=1), .02); turned(.17, .20, .72, -.42, bump(c('b8864c', rough=.9), 60, .8, 4, .008), .02); ball((0, .86, -.42), .13, metal_('d8a848', .25), (1, .8, 1), 4)
    paper = bump(c('f4e8c8', rough=.9), 60, .15, 4, .002); K = c('2c1c14', rough=.7)
    # The label goes around the glass
    m = 24; V = [(.475 * math.sin(a), y, -.42 + .478 * math.cos(a)) for y in (-.80, .16) for a in ((k / m - .5) * 2.0 for k in range(m + 1))]; mesh('label', V, [(k, k + 1, m + 2 + k, m + 1 + k) for k in range(m)], paper, smooth=True)
    for y in (-.76, .12): tube([Vector((.475 * math.sin(a), y, -.42 + .482 * math.cos(a))) for a in ((k / m - .5) * 1.9 for k in range(m + 1))], .006, K)
    num(name, o['font'], K, w=.52, h=.56, at=(0, -.35, .066), depth=.004, bevel=0)
    t = ('NO CURE', 'TONIC', 'ELIXIR', 'POTION', 'REMEDY', 'SPIRITS', 'BITTERS', 'POISON', 'DROPS', 'BALSAM')[n % 10]; num(t, 'rye', K, w=.44, h=.080, at=(0, .045, .066), depth=.003, bevel=0, stretch=3) if n < 10 else None
    for _ in range(9): ball((r.uniform(-.30, .30), r.uniform(.18, .34), .02), r.uniform(.010, .022), c(tint(q, 1.7), rough=.1, coat=1), (1, 1, .4), 3)
    light('AREA', (-1.4, 1.6, 3.2), (0, 0, 0), 150, hexcolor('fff0d8'), 1.0, 2.0); surroundings('ffffff e0d0c0 806050', .55, 2)


def lay_pocket(name, o):
    """A pocket watch, open, on velvet"""
    start(.05, samples=80); front(2.4); n = nr(name); q = of(name, o['cloths']); rect(0, 0, 9, 9, -.45, bump(c(q, rough=.8, sheen=.9), 7, .8, 3, .06)); gold, pale = metal_('e8bc5c', .2), metal_('f8dc98', .16)
    P = [Vector((.02 + .30 * math.sin(k * .22 + n) * min(k / 10, 1), .78 + k * .022, -.30 + .02 * math.sin(k))) for k in range(34)]; [ring_(p.x, p.y, .030, .009, p.z + (.012 if i % 2 else 0), gold, 20) for i, p in enumerate(P)]
    ring_(0, .72, .085, .020, -.28, gold, 48); kk = cylinder((0, 0, 0), .055, .11, pale, verts=20, bevel=.01); kk.matrix_world = Matrix.Translation((0, .60, -.26)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    disc(0, -.06, .625, -.18, gold, .16, 128); ring_(0, -.06, .595, .032, -.18, pale); [ring_(0, -.06, .565 - k * .012, .004, -.165, gold) for k in range(3)]; disc(0, -.06, .53, -.165, c('fcf8ec', rough=.25, coat=1), .02, 128); K = c('1c1820', rough=.4)
    for k in range(60): a = math.tau * k / 60; disc(math.sin(a) * .505, -.06 + math.cos(a) * .505, .0045 if k % 5 else .009, -.155, K, .002, 12)
    for k, t in enumerate(ROMAN): a = math.tau * k / 12; upright(t, 'playfairdisplay', K, .11 if len(t) > 2 else .075 if len(t) > 1 else .035, .088, math.sin(a) * .432, -.06 + math.cos(a) * .432, -.155, -a)
    num(name, o['font'], material(color=hexcolor('1c3c90'), metal=.6, rough=.25), w=.42, h=.54, at=(0, -.06, -.155), depth=.022, bevel=.006); daylight(much=320)


def lay_popup(name, o):
    """A book that's opened, and what stands up from it"""
    start(.05, samples=64); front(2.4); n = nr(name); C = of(name, o['skies']); rect(0, 0, 9, 9, -.90, c(C[0], rough=.95)); page = c('fcf4e0', rough=.9); K = c('8c7c68', rough=.9); r = random.Random(name + 'pop'); G = [c(q, rough=.85) for q in C[1:]]
    poly([(-.64, -1.10), (.64, -1.10), (.60, -.56), (-.60, -.56)], -.10, c('8c2c28', rough=.7), .05)
    for e in (-1, 1):
        for k in range(4): poly([(e * .012, -1.075 + k * .008), (e * (.61 - k * .008), -1.075 + k * .010), (e * (.575 - k * .008), -.58 + k * .008), (e * .012, -.575 + k * .008)], -.05 + k * .008, page, .006, 0)
        for k in range(5): rect(e * .31, -1.02 + k * .075, .44 - k * .012, .010, -.008, K, .003)
    for k, (h, z) in enumerate(((.30, -.70), (.10, -.55), (-.14, -.40))): hill(z, h - .30, G[k % len(G)], 21 + k * 5 + n, .10)
    w = STORIES[name][1] if name in STORIES else 'key'; e = 1 if n % 2 else -1
    for x, y, s, what, z in ((-.46 * e, -.36, .34, 'evergreen_tree', -.26), (.50 * e, -.32, .40, 'deciduous_tree' if n % 3 else 'castle', -.30)): kk = put(thing('e:' + what), (x, y, z), s); kk.scale = (kk.scale.x, kk.scale.y, kk.scale.z * .06)
    for x, y, s in ((-.40, .92, .26), (.42, 1.02, .22), (.10, 1.10, .16)): kk = put(thing('e:cloud'), (x * e, y, -.60), s); kk.scale = (kk.scale.x, kk.scale.y, kk.scale.z * .08)
    ink = of(name, o['inks']); num(name, o['font'], c('fffaf0', rough=.9), w=.98, h=1.30, at=(0, .20, -.24), depth=.02, bevel=0); num(name, o['font'], c(ink, rough=.85), w=.90, h=1.20, at=(0, .20, -.20), depth=.03, bevel=.003)
    for x in (-.16, .16): rect(x, -.50, .06, .22, -.23, c('fffaf0', rough=.9), .012)
    kk = put(thing('e:' + w), (.34 * e, -.62, .02), .36); kk.scale = (kk.scale.x, kk.scale.y, kk.scale.z * .08); daylight(much=320)


def lay_typewriter(name, o):
    """One key of a typewriter, with those around it"""
    start(.05, samples=72); front(2.4); n = nr(name); rect(0, 0, 9, 9, -.90, bump(c('14181c', rough=.5, coat=.4), 60, .2, 4, .004)); chrome = metal_('d8dce0', .16); K, white = c('f8f0dc', rough=.4), c('101418', rough=.25, coat=1)
    def key(x, y, R, z, t, face_, ink):
        tube([Vector((x, y, z - .5)), Vector((x, y, z))], .05, chrome); disc(x, y, R, z, face_, .10, 96); ring_(x, y, R, R * .085, z + .005, chrome); ring_(x, y, R * .80, R * .012, z + .008, ink, 64)
        if t: num(t, o['font'], ink, w=R * 1.06, h=R * 1.20, at=(x, y, z + .006), depth=.006, bevel=0)
    q = of(name, o['faces']); near = 'QWERTYUIOPASDF'
    for k, (x, y) in enumerate(((-.42, .92), (.24, 1.02), (.72, .72), (-.74, .44), (-.72, -.44), (.70, -.50), (-.34, -.92), (.32, -1.00))): key(x, y, .27, -.50, near[(n * 3 + k * 5) % 14], white, c('b8b4a8', rough=.5))
    key(0, 0, .56, -.10, None, c(q, rough=.22, coat=1), K); num(name, o['font'], K if sum(int(q[i:i + 2], 16) for i in (0, 2, 4)) < 420 else c('201810', rough=.5), w=.62, h=.74, at=(0, 0, -.092), depth=.008, bevel=0); daylight(much=330)


def lay_airship(name, o):
    """An airship of brass and canvas, seen from the front"""
    start(.05, samples=72); front(2.4); n = nr(name); C = of(name, o['skies']); sky(tuple((k / (len(C) - 1), q) for k, q in enumerate(C))); r = random.Random(name + 'air'); brass, dark = metal_('d8a448', .25), metal_('8c6438', .4)
    for k in range(7): puff(r.uniform(-.7, .7), r.uniform(-1.2, 1.1), -1.2 + k * .02, r.uniform(.16, .30), c('f8ecd8', rough=.95), r)
    canvas = [c(q, rough=.7) for q in of(name, o['sails'])]; R, Y = .60, .28; N = 16
    for k in range(N):
        a0, a1 = math.tau * k / N, math.tau * (k + 1) / N; V, F = [], []; J, I_ = 14, 5
        for j in range(J + 1):
            q = math.pi / 2 * j / J
            for i in range(I_ + 1): a = a0 + (a1 - a0) * i / I_; b = 1 + .018 * math.sin(math.pi * i / I_); V.append((R * math.sin(q) * b * math.cos(a), Y + R * math.sin(q) * b * math.sin(a), -.52 + .42 * math.cos(q)))
        F = [(j * (I_ + 1) + i, (j + 1) * (I_ + 1) + i, (j + 1) * (I_ + 1) + i + 1, j * (I_ + 1) + i + 1) for j in range(J) for i in range(I_)]; mesh('panel', V, F, canvas[k % 2], smooth=True); tube([Vector((R * 1.004 * math.sin(q) * math.cos(a0), Y + R * 1.004 * math.sin(q) * math.sin(a0), -.52 + .424 * math.cos(q))) for q in (math.pi / 2 * j / 14 for j in range(3, 15))], .009, brass)
    ring_(0, Y, R, .022, -.52, brass); disc(0, Y, .40, -.075, brass, .06, 96); disc(0, Y, .365, -.06, c('f8ecd0', rough=.5), .02, 96); rivets([(.383 * math.cos(math.tau * k / 24), Y + .383 * math.sin(math.tau * k / 24)) for k in range(24)], -.07, dark, .011)
    num(name, o['font'], c('3c1c10', rough=.5), w=.44, h=.56, at=(0, Y, -.048), depth=.012, bevel=.002)
    for x in (-.24, .24): tube([Vector((x * 1.7, Y - .44, -.40)), Vector((x, -.56, -.34))], .007, dark)
    poly([(-.32, -.54), (.32, -.54), (.24, -.86), (-.24, -.86)], -.44, wood_('8c4c24'), .22, .02); rect(0, -.53, .70, .035, -.34, brass, .26, bevel=.01); [disc(x, -.67, .052, -.21, brass, .02, 32) for x in (-.17, 0, .17)]; [disc(x, -.67, .038, -.20, lamp('ffd880', 1.3), .012, 32) for x in (-.17, 0, .17)]
    for e in (-1, 1):
        rect(e * .40, -.70, .18, .03, -.36, dark, .03)
        for k in range(3): a = n * .5 + math.tau * k / 3; q = ball((e * .50 + .075 * math.cos(a), -.70 + .075 * math.sin(a), -.32), .075, brass, (1, .26, .12), 3); q.rotation_euler.z = a
        ball((e * .50, -.70, -.32), .026, dark)
    daylight(much=310)


def lay_jazz(name, o):
    """A poster for a jazz band: shapes that don't sit still"""
    start(.03, samples=40); front(2.4); n = nr(name); r = random.Random(name + 'jazz'); bg, a, b, c_, ink = of(name, o['prints']); L = lambda q: lamp(q, .96); rect(0, 0, 9, 9, -1.0, L(bg)); e = 1 if n % 2 else -1; P = lambda pts, z, q: mesh('shape', [(x * e, y, z) for x, y in pts], [tuple(range(len(pts)))], L(q))
    P([(-.8, 1.3), (.1, 1.3), (-.8, -.2)], -.95, a); P([(.8, -1.3), (.8, .3), (-.3, -1.3)], -.94, b); disc(.30 * e, .70, .34, -.92, L(c_), .002, 64); disc(.30 * e, .70, .16, -.91, L(bg), .002, 48)
    for k in range(5): rect((-.52 + k * .012) * e, -.36 - k * .10, .30, .022, -.90, L(ink), .002, .5 * e)
    k = put(thing('e:' + ('saxophone', 'trumpet', 'guitar', 'violin')[n % 4]), (-.30 * e, -.78, -.70), .60, (0, 0, .25 * e)); k.scale = (k.scale.x, k.scale.y, k.scale.z * .05); shade_all(k, L(ink))
    for k in range(4): x, y = r.uniform(-.55, .55), (1.06, .96, -.34, -.42)[k]; kk = put(thing('e:musical_note'), (x, y, -.60), .15, (0, 0, r.gauss(0, .3))); kk.scale = (kk.scale.x, kk.scale.y, kk.scale.z * .05); shade_all(kk, L((c_, bg, a, ink)[k] if k != 1 else ink))
    num(name, o['font'], L(bg), w=1.06, h=1.30, at=(0, .17, -.50), depth=.004, bevel=0); num(name, o['font'], L(ink), w=1.00, h=1.24, at=(0, .17, -.45), depth=.004, bevel=0)
    num(('ALL THAT', 'LATE SET', 'TONIGHT', 'SWING', 'RAGTIME', 'BIG BAND')[n % 6], 'limelight', L(ink), w=.62, h=.13, at=(.24 * e, -1.05, -.40), depth=.004, bevel=0, stretch=3)


big('Everyday life', lay_cuckoo, cuckoo_clock=dict(font='chonburi', walls=('c8dcc0', 'e8d4b0', 'c0d4dc')))
big('Travel', lay_station, station_clock=dict(font='archivoblack', skies=(('f8d8b0', 'c8dce4', '88b0c8'), ('f0b890', 'd8a8b0', '7888b0'), ('e8f0f0', 'b8d4e0', '80a8c0'))))
big('Eras', lay_chemist, chemist_jars=dict(font='bevan', brews=('4c9c5c', 'a84c70', '4878b0', 'c88c34', '7850a0')))
big('Eras', lay_pocket, pocket_watch=dict(font='yesevaone', cloths=('7c1c38', '1c4c48', '2c3470', '4c2860')))
big('Children', lay_popup, popup_book=dict(font='LilitaOne', skies=(('a8dcf0', '88c878', '5cac5c', '3c8c4c'), ('f8d0a0', 'e8a060', 'c87848', '985038'), ('c8b8e8', '9888d0', '7060b0', '504890')), inks=('e04838', '2868b0', 'c83078', '6c3898')))
big('Everyday life', lay_typewriter, typewriter_key=dict(font='bevan', faces=('8c1c20', '1c4c3c', 'f0e4c4', '1c3460', '181818')))
big('Eras', lay_airship, steam_airship=dict(font='chonburi', skies=(('f8d8a0', 'e8b888', '9cb0b8'), ('f0c090', 'c89090', '707898'), ('f8e8c0', 'b8d0c8', '7ca0b0')), sails=(('a83c28', 'e8d0a0'), ('2c5c5c', 'e8d0a0'), ('7c4420', 'd8a860'))))
big('Eras', lay_jazz, jazz_poster=dict(font='limelight', prints=(('f4e4c0', 'e8503c', '2c7c88', 'f0b030', '1c1c30'), ('f0b43c', '2c3c70', 'c83840', 'f8ecd0', '201828'), ('d8e4d0', 'f08040', '6c3c78', 'e8c040', '1c2838'))))
