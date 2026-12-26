"""Old grandfather clocks, and the 1920s"""
from personas55 import *

_num = num
def num(name, font, *a, **k): return _num(name, 'AbrilFatface' if font == 'limelight' and name == '8' else font, *a, **k)      # Its own 8 is an S at a glance

ROMAN = ('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')


def ring_(x, y, R, r, z, m, n=96): tube([Vector((x + R * math.cos(math.tau * k / n), y + R * math.sin(math.tau * k / n), z)) for k in range(n)], r, m, closed=True)
def wood_(q, s=1): return bump(c(q, rough=.35, coat=.55), 16 * s, .22, 5, .004, (7, 1, 1))
def metal_(q, rough=.22): return material(color=hexcolor(q), metal=1, rough=rough)
def upright(text, font, m, w, h, x, y, z, a=0):
    q = num(text, font, m, w=w, h=h, at=(0, 0, 0), depth=.004, bevel=0, stretch=3); q.location = (x, y, z); q.rotation_euler.z = a; return q


def lay_longcase(name, o):
    """A grandfather clock, all of it: the digit is on its dial, and the pendulum swings"""
    start(.05, samples=80); front(2.4); r = random.Random(name + o['wood']); n = nr(name); wall = bump(c(of(name, o['walls']), rough=.95), 40, .15, 4, .003); rect(0, 0, 9, 9, -.60, wall)
    for k in range(-6, 7): rect(k * .15, 0, .012, 3, -.595, c(tint(of(name, o['walls']), .90), rough=.95), .006)
    W, D, brass = wood_(o['wood']), wood_(tint(o['wood'], .66)), metal_('e0b050'); dark = c('140c08', rough=.6)
    rect(0, -.10, 1.18, 2.30, -.30, W, .30, bevel=.02); rect(0, 1.06, 1.30, .10, -.16, D, .40, bevel=.02); rect(0, .155, 1.26, .055, -.16, D, .30, bevel=.015); rect(0, -1.12, 1.30, .16, -.12, D, .36, bevel=.02)
    for e in (-1, 1): rect(e * .53, .61, .075, .80, -.10, D, .12, bevel=.03); ball((e * .53, 1.02, -.08), .045, brass); ball((e * .53, .21, -.08), .045, brass)
    # The dial
    rect(0, .61, .94, .82, -.20, metal_('caa050', .3), .06, bevel=.01); disc(0, .61, .405, -.165, c(o['dial'], rough=.3, coat=.8), .02, 96); ring_(0, .61, .405, .014, -.16, brass)
    for e in (-1, 1):
        for f in (-1, 1): ball((e * .395, .61 + f * .345, -.165), .040, brass, (1, 1, .4), 4)
    ink = c(o['ink'], rough=.5)
    for k in range(60): a = math.tau * k / 60; rect(math.sin(a) * .375, .61 + math.cos(a) * .375, .004 if k % 5 else .009, .016, -.153, ink, .002, -a)
    if name in ('colon', 'space'): num(name, o['font'], ink, w=.36, h=.50, at=(0, .61, -.153), depth=.006, bevel=0)
    else: num(name, o['font'], ink, w=.44, h=.56, at=(0, .61, -.153), depth=.006, bevel=0)
    # The door, and behind its glass the pendulum and the weights
    rect(0, -.46, .82, 1.10, -.13, D, .05, bevel=.015); rect(0, -.46, .64, .92, -.12, dark, .06); a = (-.26, .0, .26, .13, -.13, .20, -.20)[n % 7]; px, py = math.sin(a) * .74, -.02 - math.cos(a) * .74
    tube([Vector((0, .02, -.045)), Vector((px, py, -.045))], .009, brass); disc(px, py, .115, -.03, metal_('f0c868', .16), .03, 64); disc(px, py, .075, -.022, metal_('d8a848', .3), .01, 48); disc(px, py, .02, -.014, brass, .01)
    for e, y in ((-1, -.24 - .035 * n % .3), (1, -.38 + .03 * n % .25)): tube([Vector((e * .24, .02, -.06)), Vector((e * .24, y, -.06))], .004, brass); k = cylinder((0, 0, 0), .038, .22, metal_('d8b058', .2), verts=32, bevel=.006); k.matrix_world = Matrix.Translation((e * .24, y - .10, -.06)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    for e in (-1, 1): rect(e * .33, -.46, .018, .95, -.09, brass, .015)
    for e in (-1, 1): rect(0, -.46 + e * .47, .68, .018, -.09, brass, .015)
    ball((.375, -.46, -.08), .018, brass); daylight(much=320)


def lay_dial(name, o):
    """Close by: the enamel of an old dial, its Roman numerals and its blued hands, and a digit where the maker's name would be"""
    start(.05, samples=72); front(2.4); n = nr(name); W, brass = wood_(o['wood']), metal_('d8ac50', .25); rect(0, 0, 9, 9, -.50, W); blue = material(color=hexcolor(o['hands']), metal=.7, rough=.25); e_ = c(o['dial'], rough=.22, coat=1); ink = c('201820', rough=.4)
    rect(0, 0, 1.24, 2.26, -.36, brass, .08, bevel=.03); Y = .0; RX, RY = .565, 1.06
    disc_ = mesh('oval', [(RX * math.cos(math.tau * k / 120), RY * math.sin(math.tau * k / 120), -.30) for k in range(120)], [tuple(range(120))], e_); tube([Vector((RX * math.cos(math.tau * k / 120), RY * math.sin(math.tau * k / 120), -.30)) for k in range(120)], .022, brass, closed=True)
    for k in range(60): a = math.tau * k / 60; rect(math.sin(a) * RX * .93, math.cos(a) * RY * .95, .005 if k % 5 else .012, .030, -.293, ink, .002, -math.atan2(math.sin(a) * RX, math.cos(a) * RY))
    for k, t in enumerate(ROMAN): a = math.tau * k / 12; upright(t, 'playfairdisplay', ink, .12 if len(t) > 2 else .075 if len(t) > 1 else .040, .115, math.sin(a) * RX * .76, math.cos(a) * RY * .835, -.293)
    for e in (-1, 1):
        for f in (-1, 1): ball((e * .54, f * 1.06, -.30), .045, brass, (1, 1, .5), 4)
    num(name, o['font'], blue, w=.60, h=1.02, at=(0, 0, -.29), depth=.05, bevel=.010); daylight(much=310)


def fan(x, y, R0, R1, a0, a1, n, z, m, gap=.35):
    for k in range(n): a, b = a0 + (a1 - a0) * (k + gap / 2) / n, a0 + (a1 - a0) * (k + 1 - gap / 2) / n; q = mesh('ray', [(x + R * math.cos(t), y + R * math.sin(t), z) for R, t in ((R0, a), (R1, a), (R1, b), (R0, b))], [(0, 1, 2, 3)], m); s = q.modifiers.new('s', 'SOLIDIFY'); s.thickness, s.offset = .02, 1


def lay_deco(name, o):
    """The door of an elevator in 1928: rays, steps and fans in two metals on lacquer"""
    start(.05, samples=64); front(2.4); bg = of(name, o['grounds']); rect(0, 0, 9, 9, -.40, c(bg, rough=.25, coat=.9)); gold, pale = metal_(o['gold'], .24), metal_(o['pale'], .30); n = nr(name)
    fan(0, -1.22, .30, 2.9, .42, math.pi - .42, 15, -.385, metal_(tint(o['gold'], .36), .5), .55)
    for k, (w, h) in enumerate(((1.30, 2.34), (1.20, 2.24), (1.16, 2.20))):
        m = (gold, pale, gold)[k]
        for e in (-1, 1): rect(e * w / 2, 0, .016, h, -.35, m, .03); rect(0, e * h / 2, w, .016, -.35, m, .03)
    for f in (-1, 1):
        for k in range(5): R = .10 + k * .05; tube([Vector((R * math.cos(a) * 1.0, f * (1.10 - R * math.sin(a)), -.35)) for a in (math.pi * i / 30 for i in range(31))], .008, gold if k % 2 == 0 else pale)
        for e in (-1, 1):
            for k in range(4): rect(e * (.52 - k * .055), f * (1.03 - .0), .020, .16 - k * .030, -.34, gold if k % 2 else pale, .03)
    k = num(name, o['font'], c(tint(bg, .55), rough=.3, coat=.8), w=1.04, h=1.52, at=(0, 0, -.34), depth=.03, bevel=.0); num(name, o['font'], gold, w=.96, h=1.42, at=(0, 0, -.30), depth=.06, bevel=.016); daylight(much=320)


def lay_ocean(name, o):
    """A poster for a crossing, in the manner of those days: flat planes, and an enormous bow"""
    start(.03, samples=40); front(2.4); q0, q1, hull, ink, sea, light_ = of(name, o['prints']); fade(-1.2, ((0, q0), (.55, q1), (1, q1)), -.9, 1.1, 1.0); n = nr(name); side = 1 if n % 2 else -1; L = lambda q: lamp(q, .95)
    fan(-.30 * side, -.52, .1, 2.6, .25, math.pi - .25, 11, -1.1, see_through('ffffff', .16), .5)
    P = lambda *p, z=-.8, q=hull: mesh('plane', [(x * side, y, z) for x, y in p], [tuple(range(len(p)))], L(q))
    P((-.10, 1.02), (.70, .80), (.70, -.75), (.10, -.80), z=-.9, q=hull); P((-.10, 1.02), (.10, -.80), (-.52, -.80), (-.30, .72), z=-.88, q=tint(hull, .62)); P((-.115, 1.05), (.70, .83), (.70, .77), (-.105, .98), z=-.86, q='f8f0e0'); P((-.115, 1.05), (-.105, .98), (-.305, .68), (-.31, .74), z=-.86, q='d8ccb8')
    for k in range(5): disc((.18 + k * .11) * side, .66 - k * .028, .016, -.85, L(light_), .002, 20)
    rect(0, -1.02, 3, .50, -.7, L(sea), .01)
    for k in range(5): x = -.5 + k * .27; P((x, -.78 + .02 * (k % 2)), (x + .24, -.80), (x + .10, -.84), z=-.68, q=tint(sea, 1.5))
    out = num(name, o['font'], L(tint(hull, .35)), w=1.02, h=1.40, at=(.018, -.06 - .018, -.55), depth=.01, bevel=0); num(name, o['font'], L(ink), w=1.00, h=1.38, at=(0, -.06, -.50), depth=.01, bevel=0); rect(0, -1.02, 1.12, .012, -.45, L(ink), .002); rect(0, -1.09, .84, .012, -.45, L(ink), .002)
    for w in (1.27,):
        for e in (-1, 1): rect(e * w / 2, 0, .022, 2.32, -.4, L('f8f0e0'), .002); rect(0, e * 1.15, w, .022, -.4, L('f8f0e0'), .002)


def lay_charleston(name, o):
    """A round mirror in a dance hall: rings of bulbs, feathers, pearls"""
    start(.05, samples=64); front(2.4); q = of(name, o['grounds']); rect(0, 0, 9, 9, -.45, bump(c(q, rough=.6, sheen=.5), 30, .2, 4, .004)); gold = metal_('e8bc58', .2); pearl = c('f8f0e4', rough=.18, coat=1)
    for k in range(9): a = math.pi / 2 + (k - 4) * .20; L_ = .95; P = [Vector((math.cos(a) * s * L_ * .9, .30 + math.sin(a) * s * L_, -.36)) for s in (i / 14 for i in range(15))]; tube(P, .012, c(tint(q, 1.55), rough=.7)); [ball(p + Vector((0, 0, .0)), .035 + .050 * (i / 14), c(tint(q, 1.35 + .05 * (k % 3)), rough=.85, sheen=.6), (1, 1, .3), 2) for i, p in enumerate(P) if i > 4]
    disc(0, -.10, .60, -.28, gold, .04, 96); disc(0, -.10, .56, -.24, c(o['mirror'], rough=.35, coat=.7), .02, 96); ring_(0, -.10, .60, .022, -.25, gold)
    for k in range(30): a = math.tau * k / 30; ball((.585 * math.cos(a), -.10 + .585 * math.sin(a), -.20), .022, lamp('ffe8b0', 1.7), sub=3)
    for j in range(3):
        for k in range(23): u = k / 22 * 2 - 1; ball((u * (.60 - j * .02), -.86 - (.10 + j * .075) * (1 - u * u) + .10 * abs(u), -.22), .017, pearl, sub=3)
    num(name, o['font'], c(q if sum(int(q[i:i + 2], 16) for i in (0, 2, 4)) < 380 else tint(q, .5), rough=.3, coat=.6), w=.66, h=.86, at=(0, -.10, -.225), depth=.04, bevel=.008); daylight(much=250)


big('Everyday life', lay_longcase, grandfather_walnut=dict(wood='74401c', walls=('5c7c68', '7c9080', '486858'), dial='f8f0dc', ink='1c1828', font='playfairdisplay'), grandfather_painted=dict(wood='2c5870', walls=('e8d0a8', 'f0dcc0', 'dcc090'), dial='fcf8ec', ink='8c2020', font='chonburi'))
big('Everyday life', lay_dial, enamel_dial=dict(wood='6c3818', dial='f8f4e8', hands='1c3c8c', font='yesevaone'))
big('Eras', lay_deco, elevator_1928=dict(grounds=('0c4844', '5c1428', '14305c', '2c2440'), gold='e8b850', pale='e0dcd0', font='limelight'))
big('Eras', lay_ocean, ocean_liner=dict(font='limelight', prints=(('f8c878', 'f0e0b8', '1c3854', 'c03020', '2c7084', 'f8e8a0'), ('f0a080', 'f8dcb8', '6c1c28', 'f8d8a0', '386878', 'f8d880'), ('88c0b8', 'f0e8c8', '2c2c3c', 'd05828', '1c5868', 'f8d868'))))
big('Eras', lay_charleston, charleston=dict(grounds=('0c5c58', '7c1c40', '283c78', '6c3488'), mirror='f8e8c8', font='limelight'))
