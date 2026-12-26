"""Real things in numbers, and the digit is only where they have a related colour: as the books of personas53, elsewhere"""
from personas53 import *


def pack_(r, t, R, tries=16000, tight=1.72, w=.74, h=1.26):
    """Places as far apart as things of size R are, and whether each is in the digit"""
    P, g = [], {}
    for _ in range(tries):
        x, y = r.uniform(-w, w), r.uniform(-h, h); i, j = int(x // (R * 2)), int(y // (R * 2))
        if all(math.hypot(x - a, y - b) >= R * tight for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b in g.get((i + u, j + v), ())): g.setdefault((i, j), []).append((x, y)); P.append((x, y))
    return [(x, y, bool(t(x, y))) for x, y in P]


def shape_of(name, o): return opening(name, where(name, o.get('font', 'LilitaOne'), w=1.10, h=1.88))
def pick(r, o, on): return tint(r.choice(o['hot'] if on else o['rest']), r.uniform(.86, 1.12))
def sun_(o): front(2.4); light('SUN', (-2, 2, 3), (0, 0, 0), o.get('sun', 3.0), hexcolor('fff0d4'), .03); surroundings('ffffff d8e8ff 98a8c0', .65, 2)


def lay_forest(name, o):
    """A forest from above, where some trees turn first"""
    start(.05, samples=48); r = random.Random(name + 'forest'); rect(0, 0, 9, 9, -.40, c(o['ground'], rough=1)); t = shape_of(name, o); K = {}
    for x, y, on in pack_(r, t, .046):
        q = pick(r, o, on)[:]; m = bump(c(q, rough=.95), 90, .8, 3, .010); z = r.uniform(-.30, -.20); R = r.uniform(.040, .054); ball((x, y, z), R, m, (1, 1, 1.1), 3)
        for k in range(5): a = r.uniform(0, math.tau); ball((x + math.cos(a) * R * .55, y + math.sin(a) * R * .55, z + r.uniform(-.01, .03)), R * r.uniform(.45, .62), m, sub=2)
    sun_(o)


def lay_town(name, o):
    """An old town from above, and some streets have other roofs"""
    start(.05, samples=48); r = random.Random(name + 'town'); rect(0, 0, 9, 9, -.40, bump(c(o['ground'], rough=1), 60, .2, 3, .003)); t = shape_of(name, o); W, H = .098, .112
    for j in range(-12, 13):
        x = -.78 + r.uniform(0, .05); y = j * H + (0 if j % 2 else -.012)
        while x < .78:
            w = r.uniform(.070, .112); d = H * r.uniform(.74, .84); on = sum(t(x + w * a, y + d * b) for a in (.2, .8) for b in (-.3, .3)) >= 2; m = bump(c(pick(r, o, on), rough=.9), 260, .35, 2, .003); z, h = r.uniform(-.33, -.27), d * .42
            if r.random() < .05 and not on: tree = c(r.choice(('4c8c40', '3c7834', '60a04c')), rough=.95); [ball((x + w / 2 + r.uniform(-.015, .015), y + r.uniform(-.015, .015), -.30), .030, tree, sub=2) for _ in range(3)]; x += w + .006; continue
            if r.random() < .5: V = [(x, y - d / 2, z), (x + w, y - d / 2, z), (x + w, y, z + h), (x, y, z + h), (x + w, y + d / 2, z), (x, y + d / 2, z)]
            else: V = [(x, y + d / 2, z), (x, y - d / 2, z), (x + w / 2, y - d / 2, z + h), (x + w / 2, y + d / 2, z + h), (x + w, y - d / 2, z), (x + w, y + d / 2, z)]
            mesh('roof', V, [(0, 1, 2, 3), (3, 2, 4, 5)], m); rect(x + w * r.uniform(.25, .75), y + d * r.uniform(-.2, .2), .014, .014, z + h + .008, c('6c5048', rough=.9), .05)
            if r.random() < .3: rect(x + w * .5, y - d * .24, .016, .020, z + h * .62, c('d8ecf8', rough=.2, coat=1), .01).rotation_euler.x = math.atan2(h, d / 2)
            x += w + .003
    sun_(o)


def lay_beans(name, o):
    """Sweets, thrown on a table"""
    start(.05, samples=56); r = random.Random(name + o['ground']); rect(0, 0, 9, 9, -.32, c(o['ground'], rough=.7)); t = shape_of(name, o); s = o.get('s', .040)
    for z in (-.27, -.22):
        for x, y, on in pack_(r, t, s, tight=1.62):
            q = ball((x, y, z + r.uniform(-.01, .02)), s * 1.05, c(pick(r, o, on), rough=.16, coat=1), (1.36, .92, .86) if o.get('bean', True) else (1, 1, .55), 4); q.rotation_euler = (r.uniform(-.4, .4), r.uniform(-.4, .4), r.uniform(0, math.pi))
    daylight(much=300)


def lay_buttons(name, o):
    """The contents of a button box"""
    start(.05, samples=56); r = random.Random(name + 'buttons'); rect(0, 0, 9, 9, -.32, bump(c(o['ground'], rough=.95), 160, .3, 3, .003)); t = shape_of(name, o)
    for z in (-.29, -.25):
        for x, y, on in pack_(r, t, .047, tight=1.66):
            R, q = r.uniform(.040, .056), pick(r, o, on); m = c(q, rough=r.choice((.2, .45)), coat=.6); k = c(tint(q, .45), rough=.9); a = r.uniform(0, 3); disc(x, y, R, z, m, .022, 32); tube([Vector((x + R * .86 * math.cos(b), y + R * .86 * math.sin(b), z)) for b in (math.tau * i / 24 for i in range(25))], R * .15, m); n = r.choice((2, 4, 4))
            for i in range(n): b = a + math.tau * i / n; disc(x + R * .30 * math.cos(b), y + R * .30 * math.sin(b), R * .13, z + .002, k, .004, 12)
    daylight(much=300)


def lay_parking(name, o):
    """A full car park on a Saturday"""
    start(.05, samples=48); r = random.Random(name + 'park'); rect(0, 0, 9, 9, -.36, bump(c('585c64', rough=.95), 90, .3, 3, .003)); t = shape_of(name, o); glass, line = c('182838', rough=.1, coat=1), c('e8e8e4', rough=.9); W, L = .074, .142
    for j in range(-9, 9):
        y = (j + .5) * L + (j // 2) * .008
        for i in range(-10, 11):
            x = i * W; rect(x + W / 2, y, .006, L * .82, -.352, line, .004); on = sum(t(x + a * .02, y + b * .035) for a in (-1, 1) for b in (-1, 1)) >= 2
            if on or r.random() > .05: car(Vector((x + r.gauss(0, .003), y + r.gauss(0, .006), 0)), Vector((0, r.choice((1, 1, -1)), 0)), c(pick(r, o, on), rough=.2, coat=1), glass, r, .76)
    sun_(o)


def lay_tins(name, o):
    """A shop's shelves, filled by somebody with a plan"""
    start(.05, samples=56); front(2.4); r = random.Random(name + 'tins'); B = DOTS.get(name, '').split(); N = 9; B = ['0'] * ((N - len(B)) // 2) + B + ['0'] * ((N - len(B)) // 2); H = 2.36 / N; shelf = c(o['shelf'], rough=.5); rect(0, 0, 9, 9, -.40, c(tint(o['shelf'], .55), rough=.9)); tin = material(color=hexcolor('d8dce0'), metal=1, rough=.25)
    for j in range(N + 1): rect(0, 1.18 - j * H, 1.5, .024, .02, shelf, .42)
    for j in range(N):
        y0, row = 1.18 - (j + 1) * H + .012, B[j] if len(B) == N else '0'; n = max(len(row), 3); w = 1.24 / n; x = -.66
        while x < .66:
            R = r.uniform(.040, .052); h = r.uniform(.140, .205); i = int((x + R + 1.24 / 2 - (w / 2 if name == 'colon' else 0)) // w); on = len(row) > 1 and 0 <= i < len(row) and row[i] == '1'; q = pick(r, o, on); up = Matrix.Rotation(math.pi / 2, 4, 'X')
            for y, hh, RR, m in ((y0 + h / 2, h, R * .97, tin), (y0 + h / 2, h * .80, R, c(q, rough=.4, coat=.4))): k = cylinder((0, 0, 0), RR, hh, m, verts=32); k.matrix_world = Matrix.Translation((x + R, y, .10)) @ up
            z = .10 + R + .001; b = r.random(); ink = c(r.choice(('fff8e8', 'f8e8b0', '282828')), rough=.6)
            if b < .4: disc(x + R, y0 + h * .55, R * .52, z + .002, ink, .003, 24); disc(x + R, y0 + h * .55, R * .34, z + .005, c(tint(q, .7), rough=.6), .003, 20)
            elif b < .75: rect(x + R, y0 + h * .55, R * 1.2, h * .20, z + .001, ink, .004)
            else: [rect(x + R, y0 + h * v, R * 1.1, h * .05, z + .001, ink, .004) for v in (.35, .5, .65)]
            x += R * 2 + .004
    light('AREA', (-1.2, 2.2, 3.4), (0, 0, 0), 210, hexcolor('fff4e4'), 1.8, 1.8); surroundings('ffffff f0f0f0 b0b0b0', .9, 2)


big('Nature', lay_forest, turning_forest=dict(sun=5.2, ground='4c5c30', hot=('d87020', 'e89828', 'c84820', 'e8b438', 'b83c1c'), rest=('4c8c3c', '609c44', '3c7c40', '70a850', '44844c', '588c34')))
big('Travel', lay_town, old_town=dict(ground='a8a094', hot=('c85c38', 'd87048', 'b84c30', 'd88458', 'c06840'), rest=('5c6878', '788490', '4c5868', '889098', '6c7480', '98a0a4')))
big('Food', lay_beans, jelly_beans=dict(ground='f4ece0', hot=('e83048', 'f04870', 'd82060', 'f06858', 'c81c40'), rest=('f8d048', '70c058', '58b8d8', 'f8f0e0', 'a8d868', '88d0d8', 'f8e078')), chocolate_drops=dict(ground='e8d0a8', bean=False, s=.044, hot=('f8f0e0', 'f0e0c0', 'fff8ec', 'e8d0a8'), rest=('5c3018', '7c4424', '482410', '8c5430', '683820')))
big('Everyday life', lay_buttons, button_box=dict(ground='e8e0d4', hot=('d83c50', 'e87078', 'c02848', 'f090a0', 'b83c60'), rest=('4878a0', '78a8b8', '385878', 'a8c0c0', '587c78', 'd8dcd4', '88a898')))
big('Travel', lay_parking, saturday_parking=dict(hot=('d82830', 'e84c38', 'b81c28', 'f06c40', 'c83848'), rest=('e8eaec', 'a8b0b8', '585f68', '303840', '4c6c98', 'c8ccd0', '788898')))
big('Food', lay_tins, corner_shop=dict(shelf='f0ece4', hot=('d83028', 'e85830', 'c02030', 'f07838', 'b82838'), rest=('3c7ca0', '58a890', '88b8c8', '386878', 'd8e4e4', '6888a8', '98c8b0')))
