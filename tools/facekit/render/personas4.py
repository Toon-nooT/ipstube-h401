"""More makers for the studio (see personas.py): engineers, animators, printers, and people who build small worlds."""
import math, random
from fk3d import *
from mats import mat, h as hexcolor
from things import things, put, torus, melted, join
from build import paths, walk, soft, long_
from series import L, surroundings
from personas import face, start, c, lamp, front, sheet, disc, rect, fade, num, where, in_parts
from personas2 import spots, ragged, gradient, flat_light, rows, runs
from personas3 import inside_points, rim, thin


def steps_of(name, font, g, **box):
    """The digit on a grid: the cells (i, j) that are in it"""
    t = where(name, font, **box); n, m = int(.75 / g), int(1.25 / g)
    return {(i, j) for i in range(-n, n + 1) for j in range(-m, m + 1) if sum(t((i + a) * g, (j + b) * g) for a in (-.3, 0, .3) for b in (-.3, 0, .3)) >= 5}


def edge_path(cells, g, z):
    """The outline of cells, as rods"""
    return [((i + a * .5) * g, (j + b * .5) * g, z, *(q for q in ((.03 * g, .53 * g) if a else (.53 * g, .03 * g))), .03 * g, 0) for i, j in cells for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i + a, j + b) not in cells]


# ---- Vic Sterne, title screens, 1984. A grid, a sun, and chrome that has never seen rain ----

@face('Eras', grid_runner=dict(sky=[(0, 'ff2a8a'), (.35, '8a1a9a'), (1, '08041c')], sun=('ffe040', 'ff3a7a'), line='30e0ff'), grid_miami=dict(sky=[(0, 'ff9a5a'), (.35, 'e0408a'), (1, '1c1050')], sun=('fff0a0', 'ff6a4a'), line='ff50c0'))
def sterne(name, o):
    start(.05); fade(-6, o['sky'], -.5, 3.6, .9); n = 40; ms = [lamp(o['sun'][0], 1.0), lamp(o['sun'][1], 1.0)]
    for k in range(22):      # The sun goes down in slices
        y0 = 1.62 - k * .115; w = 1.28; h_ = .115 if k < 9 else .115 * max(.25, 1 - (k - 8) * .075); a = lambda y: math.sqrt(max(0, w * w - (y - .42) ** 2))
        if abs(y0 - .42) < w: f = min(1, k / 18); rect(0, y0, 2 * a(y0), h_, -5.5, lamp('%02x%02x%02x' % tuple(int(int(o['sun'][0][i:i + 2], 16) * (1 - f) + int(o['sun'][1][i:i + 2], 16) * f) for i in (0, 2, 4)), 1.0), .01)
    mesh('floor', [(-14, -.95, -6), (14, -.95, -6), (14, -.95, 5), (-14, -.95, 5)], [(3, 2, 1, 0)], material(color=(.01, .005, .03), rough=.2)); G = lamp(o['line'], 1.6)
    boxes('grid', [(x * .32, -.945, -.5, .006, .003, 5.5, 0) for x in range(-30, 31)] + [(0, -.945, z * .32 - 5.8, 14, .003, .006, 0) for z in range(0, 30)], G)
    q = num(name, 'racingsansone', gradient([(0, '180830'), (.44, 'f04aa0'), (.50, 'ffffff'), (.54, '101a60'), (1, 'a8f0ff')], -.9, .9, .05), w=1.02, h=1.58, at=(0, .02, -.2), depth=.22, bevel=.03); num(name, 'racingsansone', lamp(o['line'], 2.2), w=1.02, h=1.58, at=(0, .02, -.22), depth=.03, bevel=0, offset=.018)
    L((-2, 2.6, 4), 120, 'ffffff', .5, 2); L((2.4, 1, 3), 60, o['line'], .5, 2); front(2.4, frm=(0, .5, 9), ortho=False)


# ---- Hollis Grey, stop motion, 1993. Everything leans, everything curls, and it's always almost midnight ----

@face('Children', crooked_hill=dict(sky=[(0, '2c4a5a'), (.6, '141c34'), (1, '08081a')], a='c8c4b8', b='16161c', moon='f4e8b8'), crooked_plum=dict(sky=[(0, '6a2a5a'), (.6, '2a1038'), (1, '0c0418')], a='d8b8d0', b='180c20', moon='f8d8a0'))
def grey(name, o):
    start(.25); fade(-2, o['sky'], -1.2, 1.3, .7); disc(-.30, .72, .36, -1.9, lamp(o['moon'], .95), .01, 72); K, A = c(o['b'], rough=.8), c(o['a'], rough=.8)
    def curl(x, y, s, w, z, way=1):          # A hill that ends in a curl
        p = [Vector((x + way * s * (.9 - .9 * k / 30), y + s * .95 * (k / 30) ** 1.6, z)) for k in range(31)]; e = p[-1]; p += [Vector((e.x - way * math.sin(a) * s * .30 * (1 - a / 11), e.y + s * .30 * (1 - a / 11) * math.cos(a) - s * .30 + s * .30, z)) for a in [k * .25 for k in range(1, 38)]]
        cu = tube(p, w, K, res=6); n = len(p); [setattr(q, 'radius', 1.5 - 1.25 * i / n) for i, q in enumerate(cu.data.splines[0].points)]
    curl(-.10, -1.05, .62, .085, -.9, -1); curl(.26, -1.10, .46, .065, -.7, 1)
    sheet([(-1, -1.5)] + [(x / 20 - 1, -.90 + .10 * math.sin(x / 9 + .6)) for x in range(41)] + [(1, -1.5)], -.35, K, .3)
    q = num(name, 'mysteryquest', A, w=.92, h=1.56, at=(0, .08, -.3), depth=.24, bevel=.02)
    if q:           # Striped, like stockings
        bm = bmesh.new(); bm.from_mesh(q.data)
        for k in range(-20, 21): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, k * .085, 0), plane_no=(.14, 1, 0))
        bm.to_mesh(q.data); bm.free(); in_parts(q, [A, K], lambda p, n: int(((p.y - .08 + p.x * .14) + 5) / .085) % 2); q.data.polygons.foreach_set('use_smooth', [False] * len(q.data.polygons)); q.rotation_euler.z = .05
    for x, y, s in ((-.52, -.70, .5), (.56, -.72, .42)):        # Trees that point somewhere else
        tube([(x + .10 * math.sin(k * .5) * k / 10, y + k * .034 * s / .5, -.1) for k in range(16)], .010, K); [tube([(x + .10 * math.sin(k * .5) * k / 10, y + k * .034 * s / .5, -.1), (x + .10 * math.sin(k * .5) * k / 10 + w * .12, y + k * .034 * s / .5 + .07, -.1), (x + .10 * math.sin(k * .5) * k / 10 + w * .17, y + k * .034 * s / .5 + .04, -.1)], .005, K) for k, w in ((8, 1), (11, -1), (14, 1))]
    L((-2, 2.6, 4), 150, 'd8e4ff', .7); L((2.4, -.6, 3), 50, 'ffc890', 1); L((0, 0, 8), 50, 'ffffff', 4); front(2.4)


# ---- Papier Tigre, pop-up books, Paris. You open the page and it stands up ----

@face('Children', popup_forest=dict(p='f4ecd8', cs=('1c5a48', '2c7a58', '58a070', 'a8c878'), d='e8582c', sky='bfe0e4'), popup_city=dict(p='f0e4e0', cs=('2c3458', '4a5a8a', '7a8ab8', 'b8c0dc'), d='f0b428', sky='f4b8a8'), popup_sea=dict(p='f0f0e8', cs=('0c3a5a', '1c6a8a', '4aa0b0', 'a0d8d0'), d='e84a50', sky='fbe0b0'))
def tigre(name, o):
    start(.25); P = c(o['p'], rough=1); kind = 'forest' if o['cs'][0] == '1c5a48' else 'city' if o['cs'][0] == '2c3458' else 'sea'; r = random.Random(kind)
    mesh('back', [(-.66, -.62, -.9), (.66, -.62, -.9), (.66, 1.16, -.9), (-.66, 1.16, -.9)], [(0, 1, 2, 3)], c(o['sky'], rough=1)); boxes('page', [(0, -.64, -.10, .66, .012, .80, 0), (0, .27, -.92, .66, .90, .012, 0)], P); boxes('cover', [(0, -.665, -.10, .69, .012, .83, 0), (0, .27, -.945, .69, .94, .012, 0)], c(o['d'], rough=.6)); rect(0, 0, 9, 9, -1.3, c('101216', rough=1)); mesh('table', [(-5, -.68, -2), (5, -.68, -2), (5, -.68, 5), (-5, -.68, 5)], [(3, 2, 1, 0)], c('101216', rough=.8))
    for k in range(4):       # Layer behind layer
        z = -.78 + k * .20; m = c(o['cs'][3 - k], rough=1); top = .55 - k * .22
        if kind == 'forest':
            for i in range(5): x = -.52 + i * .26 + (.13 if k % 2 else 0); s = r.uniform(.8, 1.15) * (1 - k * .12); [sheet([(x - .15 * s * (1 - q * .22), -.62 + (.12 + q * .17) * s), (x + .15 * s * (1 - q * .22), -.62 + (.12 + q * .17) * s), (x, -.62 + (.40 + q * .17) * s)], z + q * .002, m, .01) for q in range(3)]; rect(x, -.58, .03, .16, z - .012, m, .01)
        elif kind == 'city':
            x = -.64
            while x < .6: w = r.uniform(.10, .19); h_ = r.uniform(.45, 1) * (top + .75); sheet([(x, -.63), (x + w, -.63), (x + w, -.63 + h_)] + ([(x + w / 2, -.63 + h_ + .08)] if r.random() < .4 else []) + [(x, -.63 + h_)], z, m, .01); x += w + .008
        else: sheet([(-.64, -.63)] + [(q / 40 * 1.28 - .64, -.45 + (3 - k) * .13 + .05 * abs(math.sin(q / 40 * math.pi * (3 + k % 2) + k))) for q in range(41)] + [(.64, -.63)], z, m, .01)
    if name != 'space': num(name, 'paytoneone', P, w=.92, h=1.36, at=(0, .12, -.20), depth=.012, bevel=0, offset=.030); num(name, 'paytoneone', c(o['d'], rough=.9), w=.92, h=1.36, at=(0, .12, -.185), depth=.012, bevel=0)
    for x in (-.30, .30): boxes('strap', [(x, -.58, -.55, .012, .05, .36, 0)], P)
    L((-2.2, 3, 3.4), 230, 'fff4e4', .7); L((2, 0, 5), 60, 'e0e8ff', 3); front(2.3, frm=(.7, 1.9, 9), ortho=False, at=(0, .12, -.1))


# ---- Ada Lindqvist, isometric worlds, one screen at a time. If the tile fits, it stays ----

@face('8-bit games', iso_island=dict(top='6ab04a', side=('a8703c', '7a4a24'), sea='2a8ac0', bg='0c2a44'), iso_snow=dict(top='f0f4fa', side=('9ab0c8', '6a80a0'), sea='3a6a9a', bg='101a34'), iso_lava=dict(top='4a3a44', side=('2a2028', '18121a'), sea='ff5a10', bg='14060a'))
def lindqvist(name, o):
    start(.1); g = .105; cells = steps_of(name, 'pressstart2p', g, w=.98, h=1.62); r = random.Random('iso' + name); lava = o['sea'] == 'ff5a10'; rect(0, 0, 9, 9, -.9, c(o['bg'], rough=1))
    T, S, D = c(o['top'], rough=.9), c(o['side'][0], rough=.9), c(o['side'][1], rough=.9); W = lamp(o['sea'], .75) if lava else material(color=hexcolor(o['sea']), rough=.12, coat=1)
    for i in range(-14, 15):
        for j in range(-18, 19):
            if (i, j) not in cells: boxes('sea', [(i * g, j * g, -.30 + .02 * noise.noise((i * .4, j * .4, 2)), g * .5, g * .5, .05, 0)], W)
    up = {q: int(2.2 + 1.8 * noise.noise((q[0] * .5, q[1] * .4, 7))) for q in cells}
    boxes('earth', [(i * g, j * g, -.30 + up[i, j] * g * .25, g * .497, g * .497, up[i, j] * g * .25 + .05, 0) for i, j in cells], S); boxes('top', [(i * g, j * g, -.25 + up[i, j] * g * .5 + .012, g * .499, g * .499, .016, 0) for i, j in cells], T)
    for i, j in sorted(cells):
        z = -.25 + up[i, j] * g * .5 + .03; q = r.random()
        if q < .16 and not lava: cylinder((i * g, j * g, z + .03), .010, .06, D, verts=6); [cylinder((i * g, j * g, z + .07 + k * .035), .042 - k * .010, .05, c('2c6a34' if o['top'] != 'f0f4fa' else 'c8d8e8', rough=.9), verts=6, r2=.006) for k in range(3)]
        elif q < .20: boxes('house', [(i * g, j * g, z + .025, .032, .032, .03, 0)], c('f4ecdc')); cylinder((i * g, j * g, z + .075), .052, .045, c('c8402c'), (0, 0, math.pi / 4), 4, r2=.002)
        elif q < .24 and lava: ball((i * g, j * g, z), .02, lamp('ffb030', 4), sub=2)
    light('SUN', (-2.4, 1.4, 3.0), (0, 0, 0), 3.4, (1, .95, .86), .02); L((0, 0, 8), 110, 'dfe8ff', 6); front(2.16, frm=(1.9, -3.4, 8.6))


# ---- Prof. Emil Roth, plates for a book of anatomy, Leipzig, 1887. Every part has a number ----

@face('Physics and science', plate_heart=dict(p='e8dcc0', a='b8342c', b='2c4a7a', d='e8c8a0'), plate_night=dict(p='14161a', a='e0483c', b='4a8ad0', d='d8b890'))
def roth(name, o):
    start(.2, samples=40); rect(0, 0, 9, 9, -.2, bump(c(o['p'], rough=1), 60, .2, 4, .004)); I = c('2a1c10' if o['p'] != '14161a' else 'a89878', rough=1); F_ = material(color=hexcolor(o['d']), rough=.3, coat=.5); b = nodes(F_)[3]; b.inputs['Subsurface Weight'].default_value, b.inputs['Subsurface Scale'].default_value = .4, .05
    r = random.Random('emil' + name); q = num(name, 'chango', bump(F_, 30, .3, 5, .006), w=.80, h=1.42, at=(0, .06, -.12), depth=.22, bevel=.06); t = where(name, 'chango', w=.80, h=1.42, at=(0, .06, 0))
    if q: soft(q, .014, 18)
    A, B = c(o['a'], rough=.15, coat=1), c(o['b'], rough=.15, coat=1)
    def vessel(p, w, m, d, a):           # Branches and gets thinner
        pts = [Vector((*p, .10))]; x, y = p
        for _ in range(int(26 * w / .02) + 6):
            a += r.gauss(0, .22); u, v = x + math.cos(a) * .016, y + math.sin(a) * .016
            if not all(t(u + e * .03, v + f * .03) for e, f in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))): a += r.choice((-1, 1)) * .9; continue
            x, y = u, v; pts.append(Vector((x, y, .10 + .004 * r.random())))
            if d and r.random() < .16 and w > .005: vessel((x, y), w * .66, m, d - 1, a + r.choice((-1, 1)) * r.uniform(.5, 1))
        if len(pts) > 3: tube(pts, w, m, res=3)
    for k, (x, y) in enumerate(inside_points(t, r, .26, .06, 4000, 9)): vessel((x, y), .0145, A if k % 2 else B, 3, r.uniform(0, 6.3))
    for k, (s, y) in enumerate(((-1, .72), (1, .50), (-1, .12), (1, -.18), (-1, -.52))):         # Lines with a letter
        x = s * .62; e = next((s * u / 100 for u in range(60, -1, -1) if t(s * u / 100, y)), 0); tube([(x, y, .16), (e, y - .02, .16)], .0022, I, res=1); num('0123456789'[(k + 1) % 10], 'playfairdisplay', I, w=.05, h=.065, at=(x + s * .022, y, .1), depth=.004, bevel=0)
    for w, z in ((1.26, 0), (1.22, 0)): [rect(s * w / 2, 0, .004, 2.26 * w / 1.26, -.19, I, .006) for s in (-1, 1)]; [rect(0, s * 1.13 * w / 1.26, w, .004, -.19, I, .006) for s in (-1, 1)]
    rect(0, -.94, .34, .007, -.19, I, .006); rect(0, -.98, .20, .004, -.19, I, .006); L((-2.2, 2.6, 3.6), 170, 'fff0d8', .7); L((0, 0, 8), 120, 'ffffff', 5).visible_glossy = False; front(2.4)


# ---- Tomás Herrera, travel posters, for a railway that no longer runs. Flat hills, long shadows, come and see ----

@face('Travel', poster_alps=dict(sky=[(0, 'f8d8a0'), (.6, 'e88a5a'), (1, '7a3a5a')], hills=('f4ecdc', '8a9ac0', '4a5a8a', '1c2a4a'), d='f8f0dc', sun='fbe8b0'), poster_desert=dict(sky=[(0, 'f8c878'), (.6, 'f0906a'), (1, '4a4a8a')], hills=('e88a4a', 'c85a34', '8a3428', '3a1820'), d='fbe8c8', sun='fff4d0'), poster_fjord=dict(sky=[(0, 'c8e4d8'), (.6, '5aa0a8'), (1, '1c4a6a')], hills=('a8d0c0', '4a8a88', '1c5a60', '0c2c3a'), d='f8f0dc', sun='f8f4dc'), poster_night=dict(sky=[(0, '3a4a8a'), (.6, '1c2458'), (1, '080a24')], hills=('5a6ab0', '34408a', '1c2458', '0a0e2c'), d='f8e8b0', sun='f8f4e0'))
def herrera(name, o):
    start(.05); fade(-1.2, o['sky'], -.4, 1.3); disc(.24, .60, .24, -1.1, lamp(o['sun'], .95), .01, 72); r = random.Random(o['d'] + o['hills'][0]); seed = r.random() * 50
    num(name, 'bebasneue', c(o['d'], rough=.9), w=1.0, h=1.66, at=(0, .20, -.62), depth=.05, bevel=0)
    for k, q in enumerate(o['hills']):
        y0 = -.24 - k * .24; amp = .26 - k * .045; m = c(q, rough=1); pk = lambda x: y0 + amp * (abs(noise.noise((x * 1.9 + seed + k * 9, k, 1))) * 2.2 - .25) if k < 2 else y0 + amp * noise.noise((x * 1.3 + seed + k * 5, k, 1))
        pts = [(x / 40 - 1, pk(x / 40 - 1)) for x in range(81)]; sheet([(-1, -1.5)] + pts + [(1, -1.5)], -.95 + k * .30 if k == 0 else -.60 + k * .22, m, .02)
        if k == 1: sheet([(-1, -1.5)] + [(x, y - .05 - .05 * abs(math.sin(x * 23))) for x, y in pts] + [(1, -1.5)], -.60 + k * .22 + .004, c(o['hills'][2], rough=1), .003)
    P = c(o['hills'][3], rough=1)
    for x, s in ((-.56, .55), (-.40, .42), (.58, .60)): [sheet([(x - .10 * s * (1 - q * .20), -1.02 + q * .15 * s), (x + .10 * s * (1 - q * .20), -1.02 + q * .15 * s), (x, -1.02 + (q * .15 + .26) * s)], .16 + q * .002, P, .01) for q in range(4)]
    light('SUN', (-2.2, 2.4, 3.4), (0, 0, 0), 2.6, (1, .95, .88), .05); L((0, 0, 8), 170, 'ffffff', 6); front(2.4)


# ---- Rosa Winkler, cuckoo clocks, the Black Forest. Eleven carvers in the family, she's the twelfth ----

@face('Countries', forest_walnut=dict(w='4a2412', l='6a3a1c', d='f0dcb0', bg='14241c'), forest_dark=dict(w='241008', l='3a1c0e', d='e8c070', bg='301414'))
def winkler(name, o):
    start(.3, samples=36); W, Lf = bump(c(o['w'], rough=.45, coat=.3), 9, .5, 5, .012, (7, .6, 3)), bump(c(o['l'], rough=.4, coat=.4), 14, .4, 5, .008, (3, 1, 2)); rect(0, 0, 9, 9, -.6, c(o['bg'], rough=1)); D = c(o['d'], rough=.35, coat=.4)
    sheet([(-.50, -.72), (.50, -.72), (.50, .62), (0, 1.02), (-.50, .62)], -.18, W, .30, .012)
    for s in (-1, 1): rect(s * .315, .84, .82, .085, -.02, Lf, .40, -s * math.radians(38.5), .012)
    leaf = things(['x:leaf:gold'], random.Random(1))[0]; leaf.data.materials.clear(); leaf.data.materials.append(Lf); r = random.Random(3)
    for s in (-1, 1):
        for k in range(8): y = .62 - k * .185; put(leaf, (s * (.545 + .03 * math.sin(k * 2)), y, -.02), .27, (.3, s * .3, -s * (1.9 + .3 * math.sin(k * 1.7))))
        for k in range(4): put(leaf, (s * (.10 + k * .145), 1.045 - k * .115, .06), .22, (.2, 0, -s * (1.0 + .1 * k)))
    for k in range(5): put(leaf, ((k - 2) * .20, -.80, .0), .26, (.3, 0, math.pi + (k - 2) * .28))
    bird = things(['e:bird'], r)[0]; [bird.data.materials.__setitem__(i, Lf) for i in range(len(bird.data.materials))]; put(bird, (0, 1.06, .10), .24)
    num(name, 'rozhaone', D, w=.74, h=1.16, at=(0, -.06, -.17), depth=.09, bevel=.012)
    for x, y in ((-.22, -1.10), (.20, -1.02)):          # Pine cones on chains
        for k in range(12): t_ = torus(.012, .0035, mat('oldgold'), 10, 5); t_.location = (x, -.80 - k * (abs(y) - .84) / 12, -.10); t_.rotation_euler = (0, (k % 2) * math.pi / 2, 0)
        for k in range(6): [ball((x + math.cos(a * math.tau / 7 + k) * .034 * math.sin((k + 1) / 7 * math.pi), y - .02 - k * .024, -.10 + math.sin(a * math.tau / 7 + k) * .034 * math.sin((k + 1) / 7 * math.pi)), .015, Lf, (1, .8, 1), sub=1) for a in range(7)]
    L((-2.4, 2.6, 3.4), 190, 'ffe8c8', .7, 1.5); L((2.6, -.4, 3), 60, 'ffb070', .7, 2); L((0, 0, 8), 60, 'fff4e4', 3); front(2.45, frm=(.5, .2, 9), ortho=False)


# ---- Bao Linh, water puppets, Hanoi. The stage is a pond, and the lacquer has to last ----

@face('Countries', lantern_river=dict(a='e02818', g='ffb040', w='0a2430'), lantern_jade=dict(a='14784a', g='ffd060', w='0c1c30'))
def linh(name, o):
    start(.25, samples=48); fade(-3, [(0, '1a1024'), (.5, o['w']), (1, '04060c')], -1, 2, .6); mesh('pond', [(-6, -.78, -4), (6, -.78, -4), (6, -.78, 5), (-6, -.78, 5)], [(3, 2, 1, 0)], bump(material(color=(.004, .01, .014), rough=.04), 5, .35, 4, .03))
    A = material(color=hexcolor(o['a']), rough=.35, emit=hexcolor(o['a']), strength=.55); G = mat('gold'); box = dict(w=.84, h=1.24, at=(0, .16, -.3))
    q = num(name, 'blackhansans', A, depth=.42, bevel=.09, **box)
    if q: soft(q, .014, 16)
    num(name, 'blackhansans', G, depth=.03, bevel=0, offset=.018, **{**box, 'at': (0, .16, -.11)}); num(name, 'blackhansans', G, depth=.03, bevel=0, offset=-.01, **{**box, 'at': (0, .16, .09)}) ; num(name, 'blackhansans', lamp(o['g'], 1.1), depth=.035, bevel=0, offset=-.030, **{**box, 'at': (0, .16, .09)})
    for x, y, z, s in ((-.52, .94, -1.6, .10), (.50, 1.04, -1.9, .085), (.56, .50, -2.2, .06), (-.58, .36, -2.4, .055)):         # More of them, further off
        ball((x, y, z), s, lamp(o['a'], .9), (1, .82, 1), sub=3); [cylinder((x, y + e * s * .82, z), s * .42, s * .14, G, (math.pi / 2, 0, 0), 20) for e in (-1, 1)]; tube([(x, y + s, z), (x, y + s + .5, z)], .003, G, res=1); tube([(x, y - s * .9, z), (x, y - s * 2, z)], .006, lamp(o['a'], .6), res=1)
    for x, z in ((-.36, .3), (.30, .55), (.02, .9), (-.5, -.6), (.52, -.4)):         # Lights on lotus leaves
        [ball((x + math.cos(k * math.tau / 7) * .042, -.765, z + math.sin(k * math.tau / 7) * .042), .026, c('f8a8b8', rough=.5), (1, .9, 1), sub=2) for k in range(7)]; ball((x, -.735, z), .016, lamp('ffd070', 7), (1, 1.6, 1), sub=2); light('POINT', (x, -.66, z), power=.8, color=hexcolor('ffb050'), size=.02)
    light('POINT', (0, .1, .5), power=5, color=hexcolor(o['g']), size=.3); L((-2.2, 2.6, 4), 60, 'c8d8ff', 1.4); front(2.4, frm=(0, .55, 9), ortho=False, at=(0, .02, 0))


# ---- Sam Okoro, arcade cabinets, he keeps the last ones running. Insert coin ----

@face('8-bit games', cabinet_one=dict(side='1c1c28', trim='f02850', px='40ff70', mar='ffd020'), cabinet_two=dict(side='2a0c3a', trim='20d0ff', px='ffb020', mar='ff50a0'))
def okoro(name, o):
    start(.2, samples=44); rect(0, 0, 9, 9, -1.4, c('0a0a12', rough=1)); mesh('floor', [(-5, -1.18, -2), (5, -1.18, -2), (5, -1.18, 5), (-5, -1.18, 5)], [(3, 2, 1, 0)], material(color=(.012, .012, .02), rough=.18)); S, T, K = c(o['side'], rough=.4, coat=.4), lamp(o['trim'], 1.8), c('08080a', rough=.3)
    for s in (-1, 1): boxes('side', [(s * .60, 0, -.35, .035, 1.20, .42, 0)], S); boxes('trim', [(s * .60, 0, .078, .012, 1.19, .006, 0)], T)
    boxes('body', [(0, -.93, -.35, .57, .26, .36, 0), (0, 1.10, -.45, .57, .10, .30, 0)], S); rect(0, .98, 1.10, .28, -.02, lamp(o['mar'], .9), .05, 0, .008); [rect((k - 3) * .15, .98, .085, .085, -.012 + .002, c(('e02020', '101010')[k % 2]), .012, math.pi / 4) for k in range(7)]
    rect(0, .16, 1.13, 1.30, -.30, K, .05); g = .068; cells = steps_of(name, 'pressstart2p', g, w=.86, h=1.06, at=(0, .16, 0)); r = random.Random('arc')
    P, Q = lamp(o['px'], 1.7), lamp(o['trim'], 1.5); off = lambda i, j: (i * g, j * g, -.27, g * .43, g * .43, .008, 0)
    if cells: boxes('px', [off(i, j) for i, j in cells], P)
    boxes('row', [((k - 5.5) * .085, .74, -.27, .024, .012, .008, 0) for k in range(12)] + [((k - 5.5) * .085, -.40, -.27, .030, .020, .008, 0) for k in range(12) if k % 3], Q)
    boxes('scan', [(0, -.48 + k * .017, -.255, .56, .0022, .002, 0) for k in range(76)], K)
    q = boxes('panel', [(0, -.60, .02, .57, .035, .22, 0)], S); q.rotation_euler.x = .35; q.location = (0, -.03, .22); cylinder((-.28, -.53, .10), .013, .17, mat('steel')); [cylinder((-.28, -.60 + 0, .10), .001, .001, K)]; tube([(-.28, -.62, .06), (-.26, -.46, .10)], .013, mat('steel')); ball((-.26, -.44, .10), .042, c('e01828', rough=.1, coat=1))
    for x, y, m in ((.12, -.56, 'ffd020'), (.26, -.54, '20c0ff'), (.40, -.56, '40e060')): cylinder((x, y, .10), .038, .035, lamp(m, .8), (-1.2, 0, 0), 24)
    rect(0, -.95, .26, .18, .02, K, .02, 0, .006); [rect(x, -.95, .012, .07, .03, lamp('ff3020', 2), .01) for x in (-.05, .05)]; light('POINT', (0, .2, .3), power=2.2, color=hexcolor(o['px']), size=.3); L((-2.2, 2.6, 4), 60, 'c8d4ff', .8); L((2.4, .5, 3), 30, o['trim'], .6, 2); front(2.46, frm=(.9, .5, 9), ortho=False)
