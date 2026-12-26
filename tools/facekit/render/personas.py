"""The studio:  blender -b --python personas.py -- out_dir [face,...|all] [names]

Each of these makers is made up, but works in a tradition that's real: an era, a craft, a culture. They have their own
way to build a picture: their letters, colours, light, camera and stage. What a face is about is in how the digit is made
and where it stands, not in things that lie around it. No existing work is copied.

The picture is 1.35 x 2.4 units. z comes towards you.
"""
import json, math, os, random, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fk3d import *
from mats import mat, h as hexcolor, M
from things import things, put, torus, join, paint, melted
from build import paths, walk, long_, soft, flat
import series
from series import L, surroundings

FACES = {}


def face(category, **pieces):
    """@face('Travel', name=dict(...), other=dict(...)): one maker, several pieces"""
    def add(f):
        for n, o in pieces.items(): FACES[n] = (f, category, o)
        return f
    return add


def start(exposure=0.0, samples=32, world=(0, 0, 0), bounces=6):
    s = reset(samples=samples, scale=2, look='vivid', exposure=exposure, bounces=bounces, world=world)
    series.SHINES = True
    return s


def c(hexa, **k): return material(color=hexcolor(hexa), **{'rough': 0.8, **k})
def lamp(hexa, strength): return material(color=(0, 0, 0), emit=hexcolor(hexa), strength=strength)


def front(height=2.4, tilt=0.0, frm=(0, 0, 9), ortho=True, at=(0, 0, 0)):
    o = camera(at=at, frm=frm, ortho=ortho, height=height)
    if tilt: o.matrix_world = o.matrix_world @ Matrix.Rotation(math.radians(tilt), 4, 'Z')
    return o


def sheet(points, z, m, thick=0.03, bevel=0.0):
    """A board, cut along these points"""
    n = len(points)
    o = mesh('sheet', [(x, y, z) for x, y in points] + [(x, y, z - thick) for x, y in points], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], m)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments, b.limit_method = bevel, 2, 'ANGLE'
    return o


def disc(x, y, r, z, m, thick=0.03, n=64): return cylinder((x, y, z - thick / 2), r, thick, m, verts=n)
def rect(x, y, a, b, z, m, thick=0.03, turn=0.0, bevel=0.0):
    o = boxes('rect', [(x, y, z - thick / 2, a / 2, b / 2, thick / 2, turn)], m)
    if bevel: k = o.modifiers.new('b', 'BEVEL'); k.width, k.segments = bevel, 3
    return o


def fade(z, stops, low=-1.3, high=1.3, strength=None):
    """A backdrop from one colour to the next, bottom to top"""
    m = bpy.data.materials.new('fade'); m.use_nodes = True
    t, n, l, b = nodes(m); co, sp, mr, r = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeMapRange'), n.new('ShaderNodeValToRGB')
    mr.inputs[1].default_value, mr.inputs[2].default_value = low, high
    l.new(co.outputs['Object'], sp.inputs[0]); l.new(sp.outputs[1], mr.inputs[0]); l.new(mr.outputs[0], r.inputs[0])
    e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = stops[0][0], (*hexcolor(stops[0][1]), 1), stops[-1][0], (*hexcolor(stops[-1][1]), 1)
    for p, q in stops[1:-1]: e.new(p).color = (*hexcolor(q), 1)
    if strength is None: l.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1
    else: b.inputs['Base Color'].default_value = (0, 0, 0, 1); l.new(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = strength
    return mesh('fade', [(-4, -4, z), (4, -4, z), (4, 4, z), (-4, 4, z)], [(0, 1, 2, 3)], m)


def num(name, font, m, w=0.95, h=1.6, at=(0, 0, 0), depth=0.15, bevel=0.01, stretch=1.7, **k): return digit(name, font, m, w=w, h=h, at=at, depth=depth, bevel=bevel, stretch=stretch, **k)
def where(name, font, **k): return flat({'font': font, 'w': 0.95, 'h': 1.6, 'at': (0, 0, 0), **k}, name)


def in_parts(o, ms, pick):
    """Gives each face of a mesh one of these materials"""
    if not o: return
    apply(o); o.data.materials.clear()
    for m in ms: o.data.materials.append(m)
    mw = o.matrix_world.copy()
    o.data.polygons.foreach_set('material_index', [pick(mw @ p.center, p.normal) % len(ms) for p in o.data.polygons]); o.data.update()


# ---- Hana Mizushima, block carver, Edo, 1830s. Cuts every colour from its own cherry-wood board and stacks them ----

@face('Countries', edo_sea=dict(sky=[(0, 'e8d8b0'), (.55, 'e6c89a'), (.8, 'd88a5a'), (1, '28406a')], sun='c8321e', wave=('14305c', '2a5a8c', '7aa6b8', 'f0e6cc'), ink='0c1a34'),
      edo_snow=dict(sky=[(0, '2c3c5c'), (.6, '1a2848'), (1, '0a1024')], sun='f0e8d0', wave=('8aa0b4', 'c0ccd2', 'e4e8e4', 'f8f6ee'), ink='b8281e', snow=1),
      edo_maple=dict(sky=[(0, 'ecd9a8'), (.5, 'e8c078'), (1, 'b8542c')], sun='f6ecd0', wave=('5a1e14', 'a8381c', 'd8702c', 'f0c070'), ink='1c2a20'))
def mizushima(name, o):
    start(-0.1)
    fade(-1.0, o['sky'], -1.2, 1.2)
    disc(0.22, 0.42, 0.47, -0.8, c(o['sun']))
    for x, y, w in ((-0.42, 0.92, 0.7), (0.5, 0.98, 0.5), (-0.55, 0.80, 0.4)):        # Bands of mist
        rect(x, y, w, 0.035, -0.6, c(o['wave'][3])); rect(x + 0.12, y - 0.05, w * 0.7, 0.028, -0.62, c(o['wave'][3]))
    num(name, 'YujiBoku' if False else 'chonburi', c(o['ink'], rough=0.6), w=1.0, h=1.62, at=(0, 0.16, -0.3), depth=0.1, bevel=0.004)
    ms = [c(q) for q in o['wave']]
    for row in range(5):        # Waves of rings, the oldest pattern there is
        y, z = -0.66 - row * 0.145, 0.0 + row * 0.05
        for i in range(-3, 4):
            x = i * 0.34 + (0.17 if row % 2 else 0)
            for k, (r, m) in enumerate(((0.200, 3), (0.182, 0), (0.140, 2), (0.122, 1), (0.080, 3), (0.062, 0))): disc(x, y, r, z + 0.012 * k, ms[m], 0.05, 48)
    if o.get('snow'):
        r = random.Random(name)
        for _ in range(70): disc(r.uniform(-.67, .67), r.uniform(-0.8, 1.2), r.uniform(0.007, 0.018), 0.5, c('f8f6ee'), 0.01, 16)
    light('SUN', (-1.2, 2, 4), (0, 0, 0), 3.4, (1, 0.97, 0.92), 0.12); L((0, 0, 8), 160, 'ffffff', 6)
    front()


# ---- Anton Keil, stage workshop, Dessau, 1926. Three colours, three shapes, one hard lamp ----

@face('Art movements', stage_workshop=dict(bg='e9dfca', a='d2281c', b='1c4a9c', y='f0b414'), stage_night=dict(bg='15161a', a='f0b414', b='d2281c', y='ece4d2'))
def keil(name, o):
    start(-0.05)
    bg, A, B, Y, K = c(o['bg']), c(o['a']), c(o['b']), c(o['y']), c('121214')
    rect(0, 0, 9, 9, -0.6, bg)
    disc(0.30, 0.62, 0.52, -0.42, Y, 0.06); rect(-0.52, 0.1, 0.10, 3, -0.40, K, 0.05); rect(-0.40, 0.1, 0.035, 3, -0.40, A, 0.05)
    sheet([(math.cos(a) * 0.62 - 0.68, math.sin(a) * 0.62 - 1.2) for a in [k * math.pi / 2 / 24 for k in range(25)]] + [(-0.68, -1.2)], -0.30, B, 0.06)
    for k in range(4): rect(0.36, -1.13 + k * 0.075, 0.66 - k * 0.10, 0.07, 0.10 - k * 0.05, K if k % 2 else A, 0.3)
    q = num(name, 'righteous', A, w=0.98, h=1.62, at=(0, 0.02, -0.1), depth=0.26, bevel=0)
    in_parts(q, [K, A, B, Y, c('f4eee0')], lambda p, n: 0 if n.z < 0.5 else 4)
    light('SUN', (-2.4, 2.8, 3.0), (0, 0, 0), 4.0, (1, 0.97, 0.9), 0.01); L((0, 0, 8), 90, 'dfe8ff', 6)
    front(2.42, frm=(1.2, 1.4, 9))


# ---- Ginevra Sala, furniture, Milan, 1982. Laminate, squiggles, and nothing that matches ----

def squiggle(dark, pale):
    m = mat('leopard'); t, n, l, b = nodes(m)
    for r in [k for k in n if k.type == 'VALTORGB']: e = r.color_ramp.elements; e[0].color, e[-1].color = (*hexcolor(pale), 1), (*hexcolor(dark), 1)
    for k in n:
        if k.type == 'MAPPING': k.inputs['Scale'].default_value = (1.6, 3.2, 1.6)
    b.inputs['Roughness'].default_value = 0.3
    return m


@face('Eras', milan_totem=dict(bg='f4a8b8', floor='2ab4b0', p=('101010', 'f8f4ea'), a='f8d020', b='e8402c'), milan_night=dict(bg='1c1c3c', floor='f06a9c', p=('101010', 'f8f4ea'), a='30c0a0', b='f8b020'))
def sala(name, o):
    start(0.0)
    rect(0, 0, 9, 9, -1.0, c(o['bg'])); g = c('ffffff', rough=0.9)
    for k in range(-5, 6): rect(k * 0.22, 0, 0.008, 5, -0.985, g, 0.01); rect(0, k * 0.22, 5, 0.008, -0.985, g, 0.01)
    mesh('floor', [(-5, -0.93, -1), (5, -0.93, -1), (5, -0.93, 4), (-5, -0.93, 4)], [(3, 2, 1, 0)], c(o['floor'], rough=0.4))
    P, A, B, K = squiggle(*o['p']), c(o['a'], rough=0.25, coat=0.5), c(o['b'], rough=0.25, coat=0.5), c('101010', rough=0.3)
    q = num(name, 'Bungee', P, w=1.0, h=1.45, at=(0, 0.10, -0.3), depth=0.34, bevel=0.012)
    in_parts(q, [P, A, B], lambda p, n: 0 if n.z > 0.5 else 1 if abs(n.y) > abs(n.x) else 2)
    boxes('foot', [(0, -0.72, -0.12, 0.60, 0.045, 0.28, 0)], K); boxes('foot', [(0, -0.785, -0.12, 0.60, 0.022, 0.28, 0)], c('f8f4ea'))
    for x in (-0.44, 0.44): ball((x, -0.87, 0.0), 0.075, A if x < 0 else B); cylinder((x, 1.0 if x > 0 else 0.99, -0.2), 0.0001, 0.0001, K)
    L((-2.4, 3, 4), 210, 'fff4e4', 1.0); L((3, 1, 4), 60, 'd8e4ff', 3); L((0, 0, 8), 90, 'ffffff', 5)
    front(2.4, frm=(1.6, 0.9, 9), ortho=False)


# ---- Tekla Voronina, agitprop, Moscow, 1924. Red, black, paper, and everything on a slant ----

@face('Art movements', red_wedge=dict(bg='e8dcc0', r='c81e14', k='141210'), black_beam=dict(bg='141210', r='c81e14', k='e8dcc0'))
def voronina(name, o):
    start(-0.05)
    R, K, P = c(o['r'], rough=0.9), c(o['k'], rough=0.9), c('f2e8d0' if o['bg'] != 'e8dcc0' else '8a8070', rough=0.9)
    rect(0, 0, 9, 9, -0.5, c(o['bg'], rough=1))
    disc(-0.18, 0.30, 0.66, -0.34, K, 0.04, 96); disc(-0.18, 0.30, 0.50, -0.31, c(o['bg']), 0.03, 96)
    sheet([(1.4, -0.35), (1.4, 0.95), (-0.42, 0.18)], -0.22, R if o['bg'] != 'e8dcc0' else c('8a8070', rough=0.9), 0.04)
    for k, w in enumerate((0.11, 0.05, 0.025)): rect(0.1, -0.86 - k * 0.12, 3.2, w, -0.12 - k * 0.03, K if k != 1 else R, 0.05)
    num(name, 'Anton', R if o['bg'] == 'e8dcc0' else c('f2e8d0', rough=0.9), w=0.92, h=1.62, at=(0, 0.04, 0.0), depth=0.16, bevel=0)
    num(name, 'Anton', K if o['bg'] == 'e8dcc0' else R, w=0.92, h=1.62, at=(0.055, -0.03, -0.10), depth=0.08, bevel=0)
    light('SUN', (-2, 2.6, 3.4), (0, 0, 0), 3.7, (1, 0.96, 0.88), 0.03); L((0, 0, 8), 110, 'ffffff', 6)
    front(2.5, tilt=13)


# ---- Odile Marchand, jeweller, rue de la Paix, 1925. Onyx, gold, one stone, and perfect symmetry ----

@face('Eras', deco_emerald=dict(stone='emerald', metal='gold', ground='onyx'), deco_sapphire=dict(stone='sapphire', metal='silver', ground='onyx'), deco_ruby=dict(stone='ruby', metal='rosegold', ground='blacklacquer'))
def marchand(name, o):
    start(0.35, samples=48, bounces=9)
    G, K, S = mat(o['metal']), mat(o['ground']), mat(o['stone'])
    rect(0, 0, 4, 4, -0.10, c('050507', rough=0.7))
    for i in range(-9, 10):      # The sun comes up in rays
        a = i * math.radians(9.4); r0, r1 = 0.30, 1.62 if i % 2 == 0 else 1.40; w = 0.030 if i % 2 == 0 else 0.012
        x, y = math.sin(a), math.cos(a)
        rect(x * (r0 + r1) / 2, -0.98 + y * (r0 + r1) / 2, w, r1 - r0, -0.06, G, 0.04, -a, 0.004)
        if i % 2 == 0: ball((x * (r1 + 0.05), -0.98 + y * (r1 + 0.05), -0.06), 0.024, G, sub=3)
    for k in range(4):           # Steps, left and right
        for s in (-1, 1): rect(s * (0.655 - k * 0.05), -0.20, 0.018, 1.96 - k * 0.32, -0.02 + k * 0.012, G, 0.05, 0, 0.004)
    for k in range(3): rect(0, -1.13 + k * 0.05, 1.30 - k * 0.24, 0.022, -0.01, G, 0.06, 0, 0.004)
    if name != '3': num(name, 'limelight', K, w=0.88, h=1.48, at=(0, 0.0, -0.05), depth=0.10, bevel=0, offset=0.055)
    num(name, 'limelight', G, w=0.88, h=1.48, at=(0, 0.0, 0.0), depth=0.12, bevel=0.008, offset=0 if name == '3' else 0.020)
    gem = num(name, 'limelight', S, w=0.84 if name == '3' else 0.88, h=1.42 if name == '3' else 1.48, at=(0, 0.0, 0.05), depth=0.13, bevel=0.012)
    if gem: soft(gem, 0.011, 12)       # Domed, so that it catches the light
    for q in (L((-1.6, 2.4, 3.0), 130, 'fff0dc', .5, 2), L((2.2, 0.5, 2.6), 70, 'cfe0ff', .4, 2.4), L((0.5, -2, 5), 90, 'fff6ea', 2)): q.visible_glossy = False
    surroundings('ffe8c0 ffffff ffd890', 2.0, 3.4); front(2.4, frm=(0, -0.7, 9))


# ---- Lupita Arce, altar maker, Oaxaca. Every November she builds an arch of flowers ----

@face('Feasts and special days', altar_marigold=dict(wall='7a1458', f=('plastic_orange', 'cheese'), d='f8f0e0'), altar_rose=dict(wall='0c5a6c', f=('plastic_pink', 'plastic_purple'), d='f8f0e0'))
def arce(name, o):
    start(0.1)
    r = random.Random(4); W = c(o['wall'])
    rect(0, 0, 6, 6, -0.5, c(o['wall'])); arch = lambda R, H, n=40: [(-R, -1.25)] + [(math.cos(math.pi - k * math.pi / n) * R, H + math.sin(math.pi - k * math.pi / n) * R) for k in range(n + 1)] + [(R, -1.25)]
    sheet(arch(0.60, 0.42), -0.42, c('140a18'), 0.05)
    fl = things([f'x:flower:{"|".join(o["f"])}'], r)
    pts = arch(0.60, 0.42)[1:-1]; line = [Vector((-0.60, -1.2, 0))] + [Vector((*p, 0)) for p in pts] + [Vector((0.60, -1.2, 0))]
    for ring, (off, z) in enumerate(((0.0, -0.30), (0.055, -0.33), (-0.045, -0.34))):
        for v, d in walk([Vector((v.x * (1 + off), v.y + (off if v.y > 0.4 else 0), 0)) for v in line], 0.088, ring * 0.03): put(r.choice(fl), (v.x, v.y, z + r.uniform(0, .04)), r.uniform(0.12, 0.155), (r.uniform(-.4, .4), r.uniform(-.4, .4), r.uniform(0, 6)))
    q = num(name, 'ribeyemarrow' if False else 'ribeye', c(o['d'], rough=0.35, coat=0.6), w=0.74, h=1.22, at=(0, 0.10, -0.3), depth=0.2, bevel=0.03)
    t = where(name, 'ribeye', w=0.74, h=1.22, at=(0, 0.10, 0)); put_ = []
    for _ in range(1500):        # Dots and petals, by hand
        x, y = r.uniform(-.4, .4), r.uniform(-.55, .75)
        if len(put_) < 40 and all(math.dist((x, y), p) > 0.085 for p in put_) and all(t(x + a * .03, y + b * .03) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): put_.append((x, y)); ball((x, y, -0.095), 0.016, c(r.choice(('e0286c', '18a0a8', 'f08020', '6a2aa0')), rough=.4), (1, 1, .5), sub=2)
    for k in range(3): boxes('step', [(0, -0.80 - k * 0.16, -0.30 + k * 0.12, 0.52 + k * 0.07, 0.08, 0.12, 0)], c(('e0286c', 'f0a020', '18a0a8')[k]))
    cd = things(['x:candle:cream'], r)[0]
    for x in (-0.42, -0.25, 0.25, 0.42): put(cd, (x, -0.60, -0.14), 0.22); light('POINT', (x, -0.46, 0.0), power=1.1, color=hexcolor('ffa040'), size=.02)
    L((-2, 2.4, 4), 120, 'fff0dc', 1.5); L((0, 0, 8), 90, 'ffffff', 4); front(2.4, frm=(0, 0.3, 9), ortho=False)


# ---- Yusuf al-Rahmani, screen carver, Granada. Geometry in front, lamplight behind ----

@face('Civilisations', lattice_gold=dict(light='ffa030', wood='3a1c0c', d='gold'), lattice_blue=dict(light='30b8ff', wood='0c1c34', d='silver'))
def rahmani(name, o):
    start(0.0, samples=48)
    r0 = 0.62; W = c(o['wood'], rough=0.45, coat=0.3); rect(0, 0, 6, 6, -0.9, c('100804')); fade(-0.8, [(0, '000000'), (.35, o['light']), (.65, o['light']), (1, '000000')], -1.5, 1.6, 2.2)
    items = []; g = 0.225
    for j in range(-7, 8):       # Eight-pointed stars, from squares and turned squares
        for i in range(-4, 5):
            x, y = i * g, j * g
            for t in (0, math.pi / 4):
                for k in range(4):
                    a = t + k * math.pi / 2; items.append((x + math.cos(a) * 0.076, y + math.sin(a) * 0.076, -0.45, 0.0075, 0.079, 0.035, a))
            items += [(x + g / 2, y, -0.45, 0.034, 0.006, 0.03, 0), (x, y + g / 2, -0.45, 0.006, 0.034, 0.03, 0)]
    boxes('lattice', items, W)
    pts = [(-r0, -1.3)] + [(-r0, 0.42)] + [(math.cos(math.pi - k * math.pi / 2 / 16) * r0 * 1.0, 0.42 + math.sin(k * math.pi / 2 / 16) ** 0.9 * 0.62) for k in range(17)] + [(math.cos(math.pi / 2 - k * math.pi / 2 / 16) * r0, 0.42 + math.cos(k * math.pi / 2 / 16) ** 0.9 * 0.62) for k in range(1, 17)] + [(r0, 0.42), (r0, -1.3)]
    hole = pts; big = [(-2, -1.3), (-2, 2), (2, 2), (2, -1.3)]       # The wall around the arch
    for a, b in zip(hole, hole[1:]):
        s = -1 if (a[0] + b[0]) < 0 else 1
        if abs(a[1] - b[1]) > 1e-4 or abs(a[0] - b[0]) > 1e-4: sheet([a, b, (s * 2, max(b[1], a[1]) + (0.0 if a[1] < 0.43 and b[1] < 0.43 else 2)), (s * 2, min(a[1], b[1]))] if False else [a, b, (b[0] + s * 1.2 if b[1] < 0.43 else b[0], b[1] if b[1] < 0.43 else 2), (a[0] + s * 1.2 if a[1] < 0.43 else a[0], a[1] if a[1] < 0.43 else 2)], -0.30, W, 0.12)
    for s in (-1, 1): rect(s * 1.0, 1.0, 0.77, 1.2, -0.30, W, 0.12)
    tube([(x, y, -0.29) for x, y in pts], 0.016, mat(o['d']))
    num(name, 'cinzeldecorative', W, w=0.80, h=1.26, at=(0, -0.10, -0.42), depth=0.06, bevel=0, offset=0.035); num(name, 'cinzeldecorative', mat(o['d']), w=0.80, h=1.26, at=(0, -0.10, -0.36), depth=0.12, bevel=0.02)
    L((-2, 2.6, 4), 90, 'ffe8c8', 1); L((2.4, -1, 5), 45, 'c8dcff', 2); surroundings('ffe8c0 ffffff ffd890', 1.2, 2.5); front(2.4)


# ---- Ixchel Canul, stone cutter, Uxmal, ninth century. The sun has to reach every edge ----

@face('Civilisations', temple_sun=dict(stone='c89058', red='9c2c14', back='183a1c'), temple_jade=dict(stone='6a8a74', red='1c6a4c', back='2c1810'))
def canul(name, o):
    start(0.55)
    S, R, D = bump(c(o['stone']), 26, .6, 6, .012), bump(c(o['red']), 26, .6, 6, .012), bump(c('4a3420'), 26, .6, 6, .012)
    rect(0, 0, 6, 6, -0.5, bump(c(o['back']), 14, 1, 6, .04))
    for k in range(6): boxes('step', [(0, -1.12 + k * 0.13, -0.32 - k * 0.03, 0.72 - k * 0.10, 0.065, 0.22, 0)], S if k % 2 == 0 else D)
    disc(0, 0.42, 0.50, -0.34, R, 0.08); disc(0, 0.42, 0.42, -0.31, D, 0.08)
    for k in range(16):
        a = k * math.tau / 16; rect(math.sin(a) * 0.56, 0.42 + math.cos(a) * 0.56, 0.085, 0.10, -0.33, S if k % 2 else R, 0.09, -a)
    t = where(name, 'blackhansans', w=0.86, h=1.46, at=(0, 0.02, 0)) if name != 'colon' else lambda x, y: abs(x) < 0.16 and (abs(y - 0.60) < 0.16 or abs(y - 0.10) < 0.16); g = 0.072; it, ed = [], []
    for j in range(-12, 13):
        for i in range(-7, 8):
            x, y = i * g, j * g
            if t(x, y): (it if all(t(x + a * g, y + b * g) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) else ed).append((x, y, -0.10, g * .5, g * .5, 0.14 if all(t(x + a * g, y + b * g) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) else 0.10, 0))
    if ed: boxes('edge', ed, S)
    if it: boxes('in', it, R)
    light('SUN', (-3.2, 2.2, 1.7), (0, 0, 0), 4.6, (1, 0.86, 0.66), 0.02); L((2, 0, 7), 80, 'a8c8ff', 5); front(2.4, frm=(0.4, 0.5, 9))


# ---- Silas Crowe, scene painter, a travelling theatre of fright, 1890s. All shapes, and one enormous moon ----

@face('Horror', crowe_moon=dict(sky=[(0, '3a1c08'), (.45, 'c05a10'), (1, '1c0a14')], moon='ffe9a8'), crowe_fog=dict(sky=[(0, '1c3030'), (.45, '4a7a74'), (1, '060c14')], moon='e8fff4'), crowe_blood=dict(sky=[(0, '1a0204'), (.45, '8a0c10'), (1, '0a0206')], moon='ffb090'))
def crowe(name, o):
    start(0.0)
    r = random.Random(name + 'crowe'); K = c('050305', rough=1); fade(-1.5, o['sky'], -1.2, 1.3, 1.0); disc(0, 0.16, 0.655, -1.4, lamp(o['moon'], 1.05), 0.01, 96)
    for x, y, q in ((-0.2, 0.42, 0.10), (0.26, 0.28, 0.07), (0.1, -0.12, 0.13), (-0.34, -0.06, 0.06)): disc(x, y, q, -1.39, lamp(o['moon'], 0.86), 0.01)
    num(name, 'creepster', K, w=0.86, h=1.36, at=(0, 0.06, -0.6), depth=0.12, bevel=0)
    hill = lambda b, a, f, p: [(-0.9, -1.4)] + [(x / 20 - 0.9, b + a * math.sin(x / 20 * f + p) + r.uniform(0, .012)) for x in range(37)] + [(0.9, -1.4)]
    sheet(hill(-0.62, 0.05, 3.1, 0.6), -0.5, K); sheet(hill(-0.80, 0.06, 2.4, 3), -0.3, lamp(o['sky'][1][1], 0.30)); sheet(hill(-1.12, 0.03, 2.9, 1), -0.1, K)
    def tree(x, y, a, L_, w, z):         # Bare trees, crooked, from the sides
        x1, y1 = x + math.cos(a) * L_, y + math.sin(a) * L_
        sheet([(x - math.sin(a) * w, y + math.cos(a) * w), (x1 - math.sin(a) * w * .6, y1 + math.cos(a) * w * .6), (x1 + math.sin(a) * w * .6, y1 - math.cos(a) * w * .6), (x + math.sin(a) * w, y - math.cos(a) * w)], z, K, 0.02)
        if L_ > 0.05:
            for s in (-1, 1): tree(x1, y1, a + s * r.uniform(.25, .75), L_ * r.uniform(.62, .8), w * .6, z)
    for s in (-1, 1): tree(s * 0.70, -0.8, math.pi / 2 + s * 0.10, 0.36, 0.042, -0.45)
    for k in range(-7, 8):
        x = k * 0.098; y = -0.98 + 0.03 * math.sin(k); turn = r.uniform(-.09, .09); rect(x, y, 0.014, 0.30, -0.2, K, 0.02, turn); sheet([(x - 0.022, y + 0.14), (x + 0.022, y + 0.14), (x - turn * .15, y + 0.20)], -0.2, K, 0.02)
    rect(0, -0.92, 1.5, 0.013, -0.2, K); rect(0, -1.05, 1.5, 0.013, -0.2, K); front(2.4)


# ---- Marit Sund, toy houses, Lillehammer. One tall house, and everyone is home for Christmas ----

@face('Christmas and winter', sund_house=dict(sky=[(0, '1c3458'), (.6, '0c1a38'), (1, '050a1c')], wall='a82418', roof='f4f8ff'), sund_blue=dict(sky=[(0, '3a2a5a'), (.6, '1a1440'), (1, '080618')], wall='1c5a8a', roof='f4f8ff'))
def sund(name, o):
    start(0.1)
    r = random.Random(3); fade(-1.6, o['sky'], -1.2, 1.3, 0.8)
    for _ in range(60): x, y = r.uniform(-.7, .7), r.uniform(-.7, 1.25); ball((x, y, -1.4), r.choice((.004, .006, .009)), lamp('fff4dc', 2.2), sub=1)
    W, T, S = c(o['wall'], rough=0.55), c('f6efe0'), c(o['roof'], rough=0.9)
    q = num(name, 'bevan', W, w=0.96, h=1.50, at=(0, 0.02, -0.5), depth=0.36, bevel=0.006); t = where(name, 'bevan', w=0.96, h=1.50, at=(0, 0.02, 0))
    g = [k * 0.052 for k in range(-19, 20)]; planks = [(0, y, -0.137, 0.6, 0.0015, 0.004, 0) for y in g]
    wins, taken = [], []
    for y in [0.66 - k * 0.205 for k in range(8)]:
        x = -0.46
        while x < 0.47:
            if all(t(x + a * .052, y + b * .068) for a in (-1, 0, 1) for b in (-1, 0, 1)): wins.append((x, y)); x += 0.165
            else: x += 0.012
    for x, y in wins:       # Lit windows, with a cross in them
        rect(x, y, 0.094, 0.124, -0.120, T, 0.03, 0, 0.003); rect(x, y, 0.074, 0.104, -0.117, lamp('ffb040', 2.6), 0.02); rect(x, y, 0.008, 0.104, -0.112, T, 0.012); rect(x, y + 0.012, 0.074, 0.008, -0.112, T, 0.012)
        light('POINT', (x, y, 0.02), power=0.10, color=hexcolor('ffa848'), size=.02)
    if q:       # Snow on whatever faces up
        parts = []
        for i in range(-60, 61):
            for j in range(-60, 61):
                x, y = i * 0.01, j * 0.018
                if t(x, y) and not t(x, y + 0.02) and i % 3 == 0: parts.append((x, y + 0.028, -0.32, 0.040 + 0.012 * math.sin(i))); parts.append((x, y + 0.028, -0.18, 0.038))
        if parts: melted(parts, 0.016, 8, S)
    sheet([(-0.9, -1.4)] + [(x / 20 - 0.9, -0.76 + 0.03 * math.sin(x / 4)) for x in range(37)] + [(0.9, -1.4)], 0.1, S, 1.2)
    for s, y in ((-1, -0.62), (1, -0.66)):
        for k in range(4): sheet([(s * 0.60 - 0.13 + k * .025, y + k * 0.09), (s * 0.60 + 0.13 - k * .025, y + k * 0.09), (s * 0.60, y + k * 0.09 + 0.17)], 0.02 - k * .01, c('0c3a24'), 0.05)
    L((-2.4, 2.4, 3.4), 80, 'a8c4ff', 1.4); L((0, 0, 8), 46, 'e4ecff', 4); front(2.4, frm=(0.7, 0.7, 9), ortho=False)


# ---- Dot Finch, night exteriors, a studio lot, 1947. She lights what isn't there ----

@face('Film poster genres', noir_blinds=dict(tint='e8e4dc', wall='5a5c60'), noir_amber=dict(tint='ffb860', wall='5a4430'))
def finch(name, o):
    start(0.35, samples=64)
    W = bump(c(o['wall'], rough=0.9), 30, .25, 5, .008); rect(0, 0, 8, 8, -0.7, W)
    mesh('floor', [(-5, -1.0, -1), (5, -1.0, -1), (5, -1.0, 5), (-5, -1.0, 5)], [(3, 2, 1, 0)], bump(material(color=(0.02, 0.02, 0.022), rough=0.12), 9, .25, 4, .02))
    num(name, 'playfairdisplay', c('d8d4cc', rough=0.45), w=0.86, h=1.42, at=(-0.06, -0.26, -0.15), depth=0.16, bevel=0.01)
    a = Vector((-3.4, 2.2, 4.2)); items = []       # Blinds, in front of the lamp
    d = (Vector((0.1, 0.05, -0.7)) - a).normalized(); at = a + d * 2.0; o_ = boxes('blinds', [(0, k * 0.062, 0, 1.2, 0.019, 0.004, 0) for k in range(-16, 17)] + [(0.0, 0, 0.0, 0.012, 1.2, 0.004, 0), (-0.80, 0, 0, 0.2, 1.4, .004, 0), (0.80, 0, 0, 0.2, 1.4, .004, 0)], c('000000'))
    o_.location = at; o_.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler(); light('SPOT', a, (0.1, 0.05, -0.7), 5200, hexcolor(o['tint']), 0.012, spot=34, blend=.4)
    L((3.4, 0.6, 1.0), 60, '90a8d0', .3, 2.6); front(2.4, frm=(0.4, 0.1, 9), ortho=False)


# ---- Ren Takeda, sign maker, an alley that never sleeps. Glass tubes, bent by hand, in the rain ----

@face('Popular culture', alley_pink=dict(a='ff2878', b='18d0ff', frame='181420'), alley_green=dict(a='38ff70', b='ff40c0', frame='101a18'))
def takeda(name, o):
    start(0.0, samples=64)
    rect(0, 0, 8, 8, -0.7, mat('darkbrick')); mesh('floor', [(-5, -0.96, -1), (5, -0.96, -1), (5, -0.96, 5), (-5, -0.96, 5)], [(3, 2, 1, 0)], bump(material(color=(0.012, 0.012, 0.016), rough=0.06), 7, .35, 5, .03))
    F, r = c(o['frame'], rough=0.35, metal=0.8), random.Random(2)
    rect(0, 0.18, 0.98, 1.92, -0.40, F, 0.16, 0, 0.02); rect(0, 0.18, 0.90, 1.84, -0.385, c('050507', rough=0.3), 0.16)
    A, B = lamp(o['a'], 7), lamp(o['b'], 5)
    k = 0.80
    for p in paths(name, 0.86, 0.80):
        w = [Vector((v.x, v.y + 0.18, -0.30)) for v, _ in walk(p, 0.02)]
        if len(w) < 2: continue
        tube(w, 0.020, A, res=5); tube([v + Vector((0, 0, -0.03)) for v in w], 0.052, material(color=hexcolor(o['a']), rough=.1, glass=1, ior=1.1), res=5) if False else None
        for v, d in walk([Vector((q.x, q.y, 0)) for q in w], 0.28, 0.06): cylinder((v.x, v.y, -0.35), 0.011, 0.09, mat('steel'), verts=12)
    x, y = 0.41, 0.88
    tube([(s * (x - (0.05 if c_ else 0)), 0.18 + t * (y - (0 if c_ else 0.05)), -0.31) for s, t, c_ in ((1, 1, 1), (-1, 1, 1), (-1, 1, 0), (-1, -1, 0), (-1, -1, 1), (1, -1, 1), (1, -1, 0), (1, 1, 0))], 0.0095, B, True)
    for q in (0.26, 0.42): tube([(-q, 1.10, -0.44), (-q, 1.5, -0.46)], 0.012, F); tube([(q, 1.10, -0.44), (q, 1.5, -0.46)], 0.012, F)
    tube([(-0.60, 1.4, -0.6), (-0.58, 0.1, -0.6), (-0.62, -1, -0.6)], 0.022, F)
    for _ in range(90): u, v = r.uniform(-.75, .75), r.uniform(-1.2, 1.3); tube([(u, v, 0.6), (u - .006, v - r.uniform(.05, .12), 0.6)], 0.0011, material(emit=(0.5, 0.65, 0.9), strength=0.22), res=1)
    L((0, 3, 3), 90, '5060a0', 2); L((-3, 0, 2), 30, o['a'], 1); front(2.4, frm=(0, 0.35, 9), ortho=False, at=(0, -0.02, 0))


# ---- Walt Perrin, exhibits of tomorrow, 1962. The future is turquoise and stands on one leg ----

@face('Eras', tomorrow_sign=dict(sky=[(0, 'f8d8a0'), (.5, 'f0a878'), (1, '2a8a98')], a='e8482c', b='f8f0dc', s='f8c030'), tomorrow_night=dict(sky=[(0, '3a3c78'), (.5, '1c2458'), (1, '0a0c28')], a='18a8a8', b='f8f0dc', s='f86848'))
def perrin(name, o):
    start(0.0)
    fade(-1.5, o['sky'], -1.2, 1.3, 0.85); A, B, S, K = c(o['a'], rough=.3, coat=.6), c(o['b'], rough=.3, coat=.6), c(o['s'], rough=.3, coat=.6), c('14141c', rough=.4)
    boom = [(-0.62, 0.50), (-0.30, 1.00), (0.40, 0.98), (0.66, 0.62), (0.58, -0.30), (0.24, -0.70), (-0.44, -0.62), (-0.66, -0.10)]       # A soft slab, like a boomerang
    pts = []
    for i in range(len(boom)):
        p0, p1, p2, p3 = [Vector((*boom[(i + k) % len(boom)], 0)) for k in (-1, 0, 1, 2)]
        pts += [tuple((0.5 * ((2 * p1) + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))[:2]) for u in [k / 10 for k in range(10)]]
    pts.reverse()
    sheet(pts, -0.25, A, 0.10, 0.02); tube([(x, y, -0.20) for x, y in pts], 0.014, S, True)
    for x, t in ((-0.16, 0.05), (0.10, -0.04)): rect(x, -0.95, 0.035, 0.75, -0.36, K, 0.04, t)
    sheet([(-0.9, -1.4), (-0.9, -1.13), (0.9, -1.10), (0.9, -1.4)], -0.2, K)
    num(name, 'lemon' if False else 'righteous', B, w=0.78, h=1.24, at=(0, 0.16, -0.22), depth=0.14, bevel=0.012)
    for x, y, q in ((0.46, 1.00, 0.20), (-0.55, -0.68, 0.11)):       # Stars that burst
        for k in range(8): a = k * math.pi / 8; rect(x, y, 0.012, q * (2 if k % 2 == 0 else 1.2), -0.12, S, 0.02, a)
        ball((x, y, -0.10), q * 0.22, B, sub=3)
    L((-2.2, 2.6, 4), 170, 'fff4e0', 1); L((0, 0, 8), 120, 'ffffff', 5); front(2.4, frm=(0.6, -0.5, 9))


# ---- Captain Ilse Brandt, dioramas, a museum of the sea. Behind glass, at four hundred fathoms ----

@face('Nature', reef_diorama=dict(deep='012a44', light='70e0ff', reef=('ff5a4a', 'ff9a3a', 'c03a8a', 'f0d060')), wreck_diorama=dict(deep='02201c', light='90ffc8', reef=('4a7a5a', '8a9a4a', '6a4a2a', 'c08a4a')))
def brandt(name, o):
    start(0.35, samples=48)
    r = random.Random('reef' + name); fade(-2.0, [(0, '000408'), (.45, o['deep']), (1, o['light'])], -1.6, 2.6, 0.55)
    for k in range(5):        # Light from far above
        x = -0.7 + k * 0.34; m = bpy.data.materials.new('ray'); m.use_nodes = True; t, n, l, b = nodes(m); tr, em, ad = n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeEmission'), n.new('ShaderNodeAddShader'); em.inputs[0].default_value, em.inputs[1].default_value = (*hexcolor(o['light']), 1), 0.05 + 0.03 * (k % 2)
        l.new(tr.outputs[0], ad.inputs[0]); l.new(em.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], next(q for q in n if q.type == 'OUTPUT_MATERIAL').inputs[0]); mesh('ray', [(x, 1.5, -1.2), (x + .12, 1.5, -1.2), (x + .42, -0.9, -1.0), (x + .06, -0.9, -1.0)], [(0, 1, 2, 3)], m)
    q = num(name, 'passionone', mat('darkstone'), w=0.90, h=1.60, at=(0, 0.06, -0.45), depth=0.26, bevel=0.03)
    if q: soft(q, 0.02, 6, 0.03, 6)
    t = where(name, 'passionone', w=0.90, h=1.60, at=(0, 0.06, 0)); ms = [c(k, rough=.6) for k in o['reef']]; pts = []
    for _ in range(5000):
        x, y = r.uniform(-.55, .55), r.uniform(-.85, .95)
        if t(x, y) and all(math.dist((x, y), p) > 0.052 for p in pts): pts.append((x, y))
        if len(pts) > 260: break
    parts = {k: [] for k in range(4)}
    for x, y in pts:         # Coral, everywhere it can hold on
        k = int((0.5 + 0.5 * noise.noise((x * 2.6, y * 2.6, 3))) * 3.99); z = -0.16
        if k == 0:
            for _ in range(4): a = r.uniform(0, 6.28); parts[0].append(((x, y, z, .013), (x + math.cos(a) * .035, y + math.sin(a) * .035 + .02, z + r.uniform(.05, .10), .009)))
        elif k == 1: parts[1].append((x, y, z + .01, r.uniform(.028, .05)))
        elif k == 2: parts[2] += [(x + r.uniform(-.02, .02), y + r.uniform(-.02, .02), z + r.uniform(.01, .05), r.uniform(.012, .022)) for _ in range(4)]
        else: parts[3].append(((x, y, z, .020), (x + r.uniform(-.02, .02), y + .03, z + .07, .026)))
    for k, v in parts.items():
        if v: melted(v, 0.0085, 2, ms[k])
    fish = things(['e:fish:silver'], r)[0]
    for i in range(34): a = i * 0.34; put(fish, (0.05 + math.cos(a) * (0.36 + i * .009), 0.78 - i * 0.028 + math.sin(a) * 0.10, -1.0 + math.sin(a) * .2), 0.055, (0, 0.4, 0.2 * math.cos(a)))
    sheet([(-0.9, -1.4)] + [(x / 20 - 0.9, -0.90 + 0.05 * math.sin(x / 3.1)) for x in range(37)] + [(0.9, -1.4)], 0.0, bump(c('6a5a3a'), 60, .6, 5, .01), 1)
    L((-0.6, 4, 1.2), 260, o['light'], 1.4); L((0.4, 0.3, 8), 110, 'fff0e0', 3); L((-2.6, -1, 3), 30, 'ff9a70', 1); front(2.4, ortho=False)


# ---- Jun Okafor, steel in the desert, 1970s. One plate, one horizon, and a long afternoon ----

@face('Art movements', desert_steel=dict(sky=[(0, 'ffd8a0'), (.25, 'f8a070'), (.6, '8a6a9c'), (1, '1c2a58')], sand='c87a48', d='7a3414', sun=(-3.4, 0.9, 1.4)), salt_mirror=dict(sky=[(0, 'f8e8e4'), (.25, 'e8b8c0'), (.6, '8a9cc8'), (1, '2a3c78')], sand='e8e4e8', d='14161c', sun=(3.4, 1.2, 1.2)))
def okafor(name, o):
    start(-0.05)
    fade(-14, o['sky'], -1.0, 7.0, 0.95).scale = (4, 4, 1); G = bump(c(o['sand'], rough=.95), 5, .5, 8, .03)
    mesh('ground', [(-20, -0.86, -16), (20, -0.86, -16), (20, -0.86, 6), (-20, -0.86, 6)], [(3, 2, 1, 0)], G)
    r = random.Random(5)
    for k in range(3): sheet([(-9, -1)] + [(x * .5 - 9, -0.86 + 0.25 + 0.16 * k + (0.32 - 0.05 * k) * noise.noise((x * .33, k * 7, 1))) for x in range(37)] + [(9, -1)], -10 - k, c(('8a4a48', '7a4a68', '5a4a80')[k] if o['sand'] != 'e8e4e8' else ('a090a8', '8a88b0', '7480b0')[k], rough=1))
    q = num(name, 'rubikmonoone', mat('rust') if o['d'] == '7a3414' else c(o['d'], rough=.2, metal=.6), w=0.94, h=1.64, at=(0, -0.02, -0.4), depth=0.34, bevel=0.004)
    light('SUN', o['sun'], (0, 0, 0), 4.6, hexcolor('ffd0a0'), 0.01); L((0, 6, 4), 160, 'a8b8ff', 6); front(2.4, frm=(0.5, 0.0, 8), ortho=False, at=(0, 0.05, 0))
