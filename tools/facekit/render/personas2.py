"""More makers for the studio (see personas.py): designers of posters, titles, sleeves and walls."""
import math, random
from fk3d import *
from mats import mat, h as hexcolor
from things import things, put
from build import paths, walk, soft
from series import L
from personas import face, start, c, lamp, front, sheet, disc, rect, fade, num, where


def rows(name, font, step=0.01, **box):
    """The digit as rows of runs: (from, to, y). To cut, shift, print or wear it off."""
    t, out = where(name, font, **box), []
    for j in range(int(-1.2 / step), int(1.2 / step) + 1):
        y, a = j * step, None
        for i in range(-68, 70):
            x = i * 0.01
            if t(x, y):
                a = x if a is None else a
            elif a is not None: out.append((a - .005, x - .005, y)); a = None
    return out


def runs(items, z, m, step=0.01, thick=0.004):
    if items: return boxes('runs', [((a + b) / 2, y, z, (b - a) / 2, step * 0.52, thick, 0) for a, b, y in items], m)


def ink(hexa, much=1.0):
    """Ink that lets through what's below, as in overprinting"""
    m = bpy.data.materials.new('ink'); m.use_nodes = True
    t = m.node_tree; n, l = t.nodes, t.links; n.clear()
    out, b = n.new('ShaderNodeOutputMaterial'), n.new('ShaderNodeBsdfTransparent'); b.inputs[0].default_value = (*[1 - (1 - v) * much for v in hexcolor(hexa)], 1); l.new(b.outputs[0], out.inputs[0])
    return m


def flat_light(power=230, sun=0.0, warm='ffffff', turn=(-1.6, 2.2, 4)):
    L((0, 0, 8), power, warm, 7)
    if sun: light('SUN', turn, (0, 0, 0), sun, (1, .98, .94), 0.03)


def ragged(o, much, scale, seed=0, fine=True):
    """Moves the outline of a flat digit about: torn, or cut in a hurry"""
    if not o: return o
    bm = bmesh.new(); bm.from_mesh(o.data)
    if fine: bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.03], cuts=6)
    for v in bm.verts:
        p = (v.co.x * scale + seed, v.co.y * scale, seed * 3.1); v.co.x += noise.noise(p) * much; v.co.y += noise.noise((p[1], p[0], 7 + seed)) * much
    bm.to_mesh(o.data); bm.free(); return o


# ---- Lottie Brand, foundation course, Bauhaus, 1926. An alphabet from a box of building blocks ----

GRID = {'0': ('a#b', '#.#', '#.#', '#.#', 'c#d'), '1': ('.a#', '.##', '..#', '..#', '..#'), '2': ('a#b', '..#', 'a#d', '#..', '###'), '3': ('##b', '..#', '.##', '..#', '##d'), '4': ('#.#', '#.#', 'c##', '..#', '..#'),
        '5': ('###', '#..', '##b', '..#', '##d'), '6': ('a#.', '#..', '##b', '#.#', 'c#d'), '7': ('###', '..#', '.ad', '.#.', '.#.'), '8': ('a#b', '#.#', '###', '#.#', 'c#d'), '9': ('a#b', '#.#', 'c##', '..#', '.#d'),
        'colon': ('...', '.o.', '...', '.o.', '...'), 'space': ('...',) * 5, 'am': ('a#b', '###', '#.#', '...', '...'), 'pm': ('##b', '##d', '#..', '...', '...')}
EM = ('a#b', '###', '#.#')


@face('Art movements', course_blocks=dict(bg='efe6d2', c=('d42a1e', '1d4fa8', 'f2b81a', '16161a')), course_black=dict(bg='101013', c=('e23a24', '2a66cc', 'f6c224', 'f2ead8')), course_red=dict(bg='c4281c', c=('f2b81a', '16161a', 'f2ead8', '1d4fa8')))
def brand(name, o):
    start(0.45); rect(0, 0, 9, 9, -0.05, c(o['bg'], rough=.9)); ms = [c(q, rough=.55) for q in o['c']]; g = 0.36; r = random.Random('lottie' + name)
    def block(k, x, y, g, m, z):
        n = 20
        if k == '#': rect(x, y, g, g, z, m, z + .05, 0, 0.004)
        elif k == 'o': disc(x, y, g * .5, z, m, z + .05)
        else:
            sx, sy = {'a': (1, -1), 'b': (-1, -1), 'c': (1, 1), 'd': (-1, 1)}[k]; cx, cy = x + sx * g / 2, y + sy * g / 2
            p = [(cx, cy)] + [(cx - sx * g * math.cos(q * math.pi / 2 / n), cy - sy * g * math.sin(q * math.pi / 2 / n)) for q in range(n + 1)]
            sheet(p if sx * sy > 0 else p[::-1], z, m, z + .05, 0.004)
    last = None
    def lay(rows_, y0, g):
        nonlocal last
        for j, row in enumerate(rows_):
            for i, k in enumerate(row):
                if k == '.': continue
                q = (i * 2 + j * 3 + (i * j)) % 4 if last is None else r.choice([v for v in range(4) if v != last]); last = q
                block(k, (i - 1) * g, y0 - j * g, g, ms[q], (0.10, 0.16, 0.22)[(i + j * 2) % 3])
    if name in ('am', 'pm'): lay({'am': EM, 'pm': ('##b', '##d', '#..')}[name], 0.86, 0.32); lay(('#.#', '###', '#.#'), -0.26, 0.32)
    else: lay(GRID[name], 2 * g, g)
    flat_light(120, 2.6); front(2.4, frm=(0.9, 1.1, 9))


# ---- A title designer, New York, late fifties. A few pieces of black paper, and you already feel uneasy ----

@face('Film poster genres', title_orange=dict(bg='e8641a', d='0c0a0a', bars=('f4ead8', 'b81c14')), title_crimson=dict(bg='b0141a', d='0c0a0a', bars=('f4ead8', 'e8641a')), title_black=dict(bg='0c0a0a', d='f4ead8', bars=('e8641a', 'b0141a')), title_arm=dict(bg='1a4a6a', d='0c0a0a', bars=('f4ead8', 'e8b020')))
def titles(name, o):
    start(0.45); r = random.Random(o['bg'] + 'bars'); rect(0, 0, 9, 9, -0.2, c(o['bg'], rough=1))
    A, B = c(o['bars'][0], rough=1), c(o['bars'][1], rough=1)
    for k in range(9):       # Slats that come in from the edges, none of them straight
        s = -1 if k % 2 else 1; y = 1.08 - k * 0.27 + r.uniform(-.05, .05); e = r.uniform(.05, .32); w = r.uniform(.05, .13)
        p = [(s * 1.4, y + w), (s * e, y + r.uniform(-.03, .06)), (s * (e + r.uniform(-.05, .05)), y - r.uniform(.02, .07)), (s * 1.4, y - w)]
        sheet(p if s > 0 else p[::-1], -0.10 + k * .004, A if k % 3 else B, 0.012)
    D = c(o['d'], rough=1)
    ragged(num(name, 'protestguerrilla', D, w=1.02, h=1.72, at=(0, 0, 0.02), depth=0.02, bevel=0, res=2), 0.11, 2.6, ord(name[0]) * .37, False)
    flat_light(150, 1.9); front(2.4, tilt=-2.5)


# ---- Artie Kessler, title cutter, Hollywood, 1958. Tears it, tilts it, shoots it ----

@face('Film poster genres', torn_orange=dict(bg='14100e', p=('e86a1c', 'f4ecdc', 'c02418'), d='14100e'), torn_white=dict(bg='e4601a', p=('14100e', 'e8b43a', 'f4ecdc'), d='14100e'), torn_night=dict(bg='0c1c30', p=('d8d0bc', '2a7a9c', 'e8c040'), d='0c1c30'))
def kessler(name, o):
    start(0.45); rect(0, 0, 9, 9, -0.2, c(o['bg'], rough=1)); r = random.Random('artie' + name)
    def torn(x, y, a, b, z, col, turn, seed):       # Paper is white where it tore
        n = 60; edge = lambda q, s: [(math.copysign(min(1, abs(math.cos(t)) * 1.5), math.cos(t)) * a / 2 * (1 + q) + noise.noise((t * 9 + s, s, 0)) * .035, math.copysign(min(1, abs(math.sin(t)) * 1.5), math.sin(t)) * b / 2 * (1 + q) + noise.noise((t * 11 + s, 5, s)) * .035) for t in [k * math.tau / n for k in range(n)]]
        rot = lambda p: [(x + u * math.cos(turn) - v * math.sin(turn), y + u * math.sin(turn) + v * math.cos(turn)) for u, v in p]
        sheet(rot(edge(.035, seed + 3)), z - .012, c('fbf6ea', rough=1), .008); sheet(rot(edge(0, seed)), z, c(col, rough=1), .008)
    torn(0.05, 0.42, 1.25, 1.10, -0.13, o['p'][0], r.uniform(-.16, -.06), 1 + r.random()); torn(-0.10, -0.50, 1.30, 0.95, -0.09, o['p'][1], r.uniform(.05, .14), 5 + r.random()); torn(0.30, -0.06, 0.62, 0.34, -0.05, o['p'][2], r.uniform(-.3, .2), 9 + r.random())
    for q, z, m in ((0.022, 0.0, c('fbf6ea', rough=1)), (0, 0.025, c(o['d'], rough=1))):
        d = num(name, 'bowlbyone', m, w=0.98, h=1.62, at=(0, 0, z), depth=0.012, bevel=0, offset=q)
        if d: ragged(d, 0.030, 9, 2 + q * 50); ragged(d, 0.012, 38, 4 + q * 40, False); d.rotation_euler.z = math.radians(-4)
    flat_light(130, 2.4); front(2.4)


# ---- Henk van der Zee, total design, Amsterdam, 1967. The grid decides ----

@face('Typography', grid_cyan=dict(bg='1a1c1f', off='2c2f34', on='f4f6f6', x='00b4e0'), grid_orange=dict(bg='e2e2de', off='cfcfca', on='17181a', x='ff5a10'), grid_white=dict(bg='ff5a10', off='f26a28', on='f8f8f4', x='17181a'))
def vanderzee(name, o):
    start(0.45); g = 0.105; rect(0, 0, 9, 9, -0.1, c(o['bg'], rough=.7)); t = where(name, 'squadaone', w=0.98, h=1.70); on, off, x_ = [], [], []
    for j in range(-10, 11):
        for i in range(-6, 7):
            x, y = i * g, j * g; k = sum(t(x + a * g * .3, y + b * g * .3) for a in (-1, 0, 1) for b in (-1, 0, 1)) >= 5; up = 0.05 + 0.016 * (j + 10)        # It climbs
            if k: (x_ if j == 10 - 13 else on).append((x, y, up / 2 - .05, g * .47, g * .47, up / 2 + .05, 0))
            else: off.append((x, y, -.09, g * .47, g * .47, .012, 0))
    for v, m in ((on, o['on']), (off, o['off']), (x_, o['x'])):
        if v: boxes('cells', v, c(m, rough=.6))
    flat_light(110, 3.0, turn=(-2.6, 2.2, 3.4)); front(2.4)


# ---- Zofia Kowalska, posters, Warsaw, 1964. A few strokes, slightly crooked, and it looks back at you ----

@face('Art movements', warsaw_crimson=dict(bg='3a424c', d='c4202a', x='e0b040', w='efe8d8'), warsaw_ochre=dict(bg='14161a', d='d89a28', x='c4202a', w='efe8d8'), warsaw_slate=dict(bg='d8c8a4', d='1c222c', x='c4202a', w='f6f0e2'))
def kowalska(name, o):
    start(0.45); r = random.Random('zofia' + name); rect(0, 0, 9, 9, -0.3, bump(c(o['bg'], rough=1), 5, .5, 8, .02, (1, 9, 1)))
    def strokes(ps, wide, hairs, z, m, dry, seed):
        b, W = [], []
        for p in ps:
            w = walk(p, 0.012); n = len(w)
            if n < 3: continue
            for k in range(hairs):
                u = (k + r.random()) / hairs * 2 - 1; run = []; q = r.random() * 9
                for i, (v, d) in enumerate(w):
                    e = i / n; lift = wide * (0.72 + 0.28 * math.sin(min(1, e * 5) * math.pi / 2)) * (1 - .25 * e); side = Vector((-d.y, d.x, 0))
                    if noise.noise((e * 5 + q, u * 6 + seed, seed)) * .5 + .5 > dry * e ** .7 + .06 * abs(u) ** 6: run.append(v + side * (u * lift + noise.noise((e * 3, seed, 1)) * .03) + Vector((0, 0, z + .012 * r.random())))
                    elif len(run) > 2: b.append(run); run = []
                    else: run = []
                if len(run) > 2: b.append(run)
        cu = bpy.data.curves.new('hair', 'CURVE'); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = '3D', wide / hairs * 1.7, 1
        for run in b:
            s = cu.splines.new('POLY'); s.points.add(len(run) - 1)
            for q, v in zip(s.points, run): q.co = (*v, 1)
        cu.materials.append(m); link(bpy.data.objects.new('hair', cu))
    bent = [[Vector((v.x * 1.12 + 0.05 * math.sin(v.y * 3.2 + 1), v.y * 1.02 + 0.04 * math.sin(v.x * 5), 0)) for v in p] for p in paths(name, 0.98, 0.98)]
    strokes([[Vector((-0.62, -0.92, 0)), Vector((-0.2, -0.99, 0)), Vector((0.25, -0.95, 0)), Vector((0.66, -1.02, 0))]], 0.10, 40, -0.2, c(o['x'], rough=1), .7, 4)
    strokes(bent, 0.155, 60, 0.0, c(o['d'], rough=1), .62, 2)
    if bent and name not in ('am', 'pm', 'colon'):        # An eye, where the stroke begins
        w = walk(bent[0], .02); v = w[min(3, len(w) - 1)][0]; eye = lambda a, b, z, m: sheet([(v.x + math.cos(t) * a, v.y + math.sin(t) * b * (1 - .35 * abs(math.cos(t)))) for t in [k * math.tau / 40 for k in range(40)]], z, m, .01)
        eye(.125, .078, .06, c(o['w'], rough=1)); disc(v.x + .02, v.y - .005, .045, .075, c('0c0c10', rough=1), .01); disc(v.x + .034, v.y + .012, .012, .085, c(o['w'], rough=1), .01)
    flat_light(170, 1.6); front(2.4, tilt=2)


# ---- Buster Vance, dance concerts, San Francisco, 1967. If you can read it at once it isn't finished ----

@face('Music scenes', ballroom_magenta=dict(c=('ff1890', '4a10b8', 'ff7a10', '18082c')), ballroom_lime=dict(c=('a8f010', 'e81890', '1a8a5a', '10143c')), ballroom_sun=dict(c=('ffb810', 'e82818', '7a14a0', '2a0828')))
def vance(name, o):
    start(.55); ms = [lamp(q, .75) for q in o['c']]; rect(0, 0, 9, 9, -0.7, ms[3])
    def swim(q):
        if not q: return
        bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .05], cuts=5)
        for v in bm.verts: x, y = v.co.x, v.co.y; v.co.x = x + .055 * math.sin(y * 4.4 + 1.2) + .02 * math.sin(y * 11); v.co.y = y + .05 * math.sin(x * 5.2)
        bm.to_mesh(q.data); bm.free()
    for k in range(17, 0, -1):       # Every line repeats the one before
        q = num(name, 'shrikhand', ms[(0, 3, 1, 3, 2, 3)[k % 6]], w=1.0, h=1.7, at=(0, 0, -k * 0.03), depth=0.012, bevel=0, offset=0.012 + k * 0.034); swim(q)
    q = num(name, 'shrikhand', c('ffffff', rough=.12, coat=1), w=1.0, h=1.7, at=(0, 0, 0), depth=0.10, bevel=0)
    if q:
        swim(q); q.data.materials.clear(); q.data.materials.append(gradient([(0, o['c'][2]), (.5, o['c'][0]), (1, o['c'][1])]))
        soft(q, 0.013, 14)
    L((-1.4, 2.6, 4), 90, 'ffffff', .8, 2); L((0, 0, 8), 70, 'ffffff', 6).visible_glossy = False; front(2.4)


def gradient(stops, low=-.85, high=.85, rough=.15):
    m = material(rough=rough, coat=1); t, n, l, b = nodes(m); co, sp, mr, r = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeMapRange'), n.new('ShaderNodeValToRGB')
    mr.inputs[1].default_value, mr.inputs[2].default_value = low, high; l.new(co.outputs['Object'], sp.inputs[0]); l.new(sp.outputs[1], mr.inputs[0]); l.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = stops[0][0], (*hexcolor(stops[0][1]), 1), stops[-1][0], (*hexcolor(stops[-1][1]), 1)
    for p, q in stops[1:-1]: e.new(p).color = (*hexcolor(q), 1)
    l.new(r.outputs[0], b.inputs['Base Color']); return m


# ---- Penny Sterling, silkscreens, 1965. One panel of a comic, as large as a door ----

@face('Comics and funny', panel_yellow=dict(bg='f8d818', dot='f0a010', fill='f6f0e0', d2='e81848'), panel_cyan=dict(bg='18a8e0', dot='f6f0e0', fill='f8d818', d2='e81848'), panel_red=dict(bg='e02030', dot='a01020', fill='f6f0e0', d2='1890d8'))
def sterling(name, o):
    start(0.45); rect(0, 0, 9, 9, -0.2, c(o['bg'], rough=.9)); K = c('0c0c0e', rough=.8); g = 0.082; dots, more = [], []
    t = where(name, 'bangers', w=0.98, h=1.62); turn = math.radians(-6)
    for j in range(-24, 25):
        for i in range(-24, 25):
            x, y = (i + j) * g / 1.414, (i - j) * g / 1.414
            if abs(x) > .72 or abs(y) > 1.25: continue
            r = g * .56 * max(0, min(1, .92 - (y + 1.2) / 2.6))
            if r > .008: dots.append((x, y, r))
            u, v = x * math.cos(turn) + y * math.sin(turn), -x * math.sin(turn) + y * math.cos(turn); q = g * .52 * max(0, min(1, .15 + (.9 - y) / 1.7))
            if q > .008 and all(t(u + a * q, v + b * q) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))): more.append((x, y, q))
    spots(dots, -0.185, c(o['dot'], rough=.9)); spots(more, 0.062, c(o['d2'], rough=.8))
    for off, z, m in ((0.052, 0.0, K), (0.0, 0.03, c(o['fill'], rough=.8))):
        q = num(name, 'bangers', m, w=0.98, h=1.62, at=(0, 0, z), depth=.025, bevel=0, offset=off)
        if q: q.rotation_euler.z = turn
    q = num(name, 'bangers', K, w=0.98, h=1.62, at=(0.05, -0.055, -0.05), depth=.03, bevel=0, offset=0.052)
    if q: q.rotation_euler.z = turn
    for a, b, x, y in ((1.5, .05, 0, 1.19), (1.5, .05, 0, -1.19), (.05, 2.5, .665, 0), (.05, 2.5, -.665, 0)): rect(x, y, a, b, .1, K, .02)
    flat_light(300); front(2.4)


def spots(items, z, m, n=18):
    v, f = [], []
    for x, y, r in items: k = len(v); v += [(x + math.cos(a * math.tau / n) * r, y + math.sin(a * math.tau / n) * r, z) for a in range(n)]; f.append(tuple(range(k, k + n)))
    if v: return mesh('spots', v, f, m)


# ---- Martin Keller, typesetter gone astray, Basel, 1978. Lines out of register, films over films ----

@face('Typography', basel_red=dict(p='ece8e0', a='3a5a80', b='e0301c', k='26262a'), basel_blue=dict(p='101216', a='e8e4da', b='2a7ae0', k='e0301c', dark=1), basel_green=dict(p='e8e8dc', a='1a8a6a', b='f08a1c', k='26262a'))
def keller(name, o):
    start(0.55); rect(0, 0, 9, 9, -0.3, c(o['p'], rough=1)); r = random.Random('basel' + o['a']); rs = rows(name, 'archivoblack', .01, w=.98, h=1.62); I = (lambda q: lamp(q, .5)) if o.get('dark') else ink
    band = lambda y: int((y + 1.2) / 0.118); off = [r.choice((-.16, -.09, -.04, 0, 0, .05, .10, .17)) for _ in range(30)]
    dots = [(i * .034, j * .034, .016 * max(.1, min(1, .5 + .5 * math.sin(i * .11 + j * .05)))) for i in range(-20, 21) for j in range(-35, 36) if (i + j) % 2 == 0 and (j * .034 > .30 or j * .034 < -.62) and i * .034 > -.45]
    spots(dots, -0.28, c(o['a'], rough=1) if not o.get('dark') else lamp(o['a'], .16))
    runs([(a + off[band(y)] * .5 - .05, b + off[band(y)] * .5 - .05, y + .03) for a, b, y in rs], -0.10, I(o['b'])); runs([(a + off[band(y)], b + off[band(y)], y) for a, b, y in rs if (y + 1.2) % .118 > .012], 0.0, I(o['a']))
    K = I(o['k'])
    for k in range(5): y = .98 - k * .47 + r.uniform(-.06, .06); x = r.choice((-.42, -.2, .22, .45)); rect(x, y, r.uniform(.25, .6), .020, .05, K, .01); rect(x + .05, y - .036, r.uniform(.15, .4), .007, .05, K, .01)
    for k in range(4): rect(-.56, .25 - k * .055, .12 - k * .025, .035, .05, I(o['b']), .01)
    flat_light(300); front(2.4)


# ---- Rory MacLeod, magazines, 1994. Copies it until it breaks, then cuts it up ----

@face('Typography', toner_bone=dict(p='d8d2c0', k='0e0e0e', x='f0600c', g='5a5a34'), toner_black=dict(p='0e0e0f', k='d8d2c0', x='f0600c', g='4a4a2c'), toner_orange=dict(p='e8580c', k='0e0e0e', x='d8d2c0', g='5a2a0c'))
def macleod(name, o):
    start(0.5); r = random.Random('rory' + name); rect(0, 0, 9, 9, -0.3, c(o['p'], rough=1)); rs = rows(name, 'rubikdirt', .0075, w=1.02, h=1.74); K, X = c(o['k'], rough=1), c(o['x'], rough=1); cuts = [-.95, -.62, -.40, -.05, .17, .55, .80, 1.3]; sh = [r.uniform(-.09, .09) for _ in cuts]; sl = [r.uniform(-.10, .10) for _ in cuts]
    strip = lambda y: next((k for k, q in enumerate(cuts) if y < q), len(cuts) - 1)
    ghost, main = [], []
    for a, b, y in rs:
        k = strip(y); s = sh[k] + (y - cuts[k]) * sl[k]; a, b = a + s, b + s; ghost.append((a + .05, b + .05, y - .04)); x = a       # The toner didn't hold everywhere
        while x < b:
            e = min(b, x + r.uniform(.012, .07)); n_ = noise.noise((x * 5, y * 7, 2)) * .5 + noise.noise((x * 26, y * 26, 5)) * .5
            if n_ > -.20: main.append((x, e, y))
            x = e
    if o['x'] != 'd8d2c0' or True: runs(ghost, -.12, X, .0075)
    runs(main, .0, K, .0075); bits, pale = [], []
    for _ in range(2600):
        x, y = r.uniform(-.7, .7), r.uniform(-1.22, 1.22); q = noise.noise((x * 3, y * 3, 9)); s = abs(r.gauss(0, .0055)) * (1 + 2 * max(0, q))
        if q > -.1: (bits if r.random() < .62 else pale).append((x, y, s))
    spots(bits, .02, K, 5); spots(pale, .024, c(o['p'], rough=1), 5)
    for k in range(5): y = cuts[r.randrange(6)] + r.uniform(-.01, .01); rect(r.uniform(-.3, .3), y, r.uniform(.5, 1.4), .008, .03, c(o['p'], rough=1), .006, r.uniform(-.06, .06))
    for k in range(3): rect(r.uniform(-.5, .5), r.uniform(-1.1, 1.1), r.uniform(.2, .5), r.uniform(.012, .05), -.16, c(o['g'], rough=1), .01, r.uniform(-.5, .5))
    for k in range(26): x = r.uniform(-.68, .68); rect(x, r.uniform(-.9, .9), .0025, r.uniform(.3, 1.6), .03, K if r.random() < .5 else c(o['p'], rough=1), .004)
    L((-1.2, 0, 6), 210, 'eef6ff', .8, 5); L((1.5, 0, 8), 90, 'ffffff', 5); front(2.4, tilt=1.5)


# ---- Nobody knows who. One night, one stencil, gone before the paint is dry ----

@face('Popular culture', stencil_rat=dict(wall='concrete', d='0c0c0e', fig='rat', fx=(.33, -.80, .46), red='flower'), stencil_umbrella=dict(wall='brick', d='0c0c0e', fig='umbrella', fx=(0.0, 0.86, .62), red='fig'),
      stencil_monkey=dict(wall='concrete', d='0c0c0e', fig='monkey', fx=(-.38, -.78, .5), red='digit'), stencil_kite=dict(wall='concrete', d='0c0c0e', fig='kite', fx=(.34, .90, .44), red='fig'), stencil_cat=dict(wall='concrete', d='b81418', fig='black cat', fx=(.34, -.83, .5), red=''))
def stencil(name, o):
    start(0.75); r = random.Random('wall' + name); W = mat('concrete') if o['wall'] == 'concrete' else mat('brick', 1); rect(0, 0, 9, 9, 0, W, .05); red = c('c8141a', rough=.9); D = red if o['red'] == 'digit' else c(o['d'], rough=.9)
    up = o['fig'] in ('umbrella',); box = dict(w=.94, h=1.44, at=(0, -.16 if up else .14 if o['fx'][1] < 0 else -.12, 0))
    num(name, 'SairaStencilOne', D, depth=.0015, bevel=0, **{**box, 'at': (box['at'][0], box['at'][1], .001)})
    t = where(name, 'SairaStencilOne', **box); mist, drops = [], []
    for _ in range(14000):       # What went under the edge of the card
        x, y = r.uniform(-.66, .66), r.uniform(-1.1, 1.15)
        if t(x, y): continue
        a, e = r.uniform(0, 6.283), abs(r.gauss(0, .035))
        if t(x + math.cos(a) * e, y + math.sin(a) * e): mist.append((x, y, r.uniform(.0015, .0045)))
    spots(mist, .0035, D, 6)
    for i in range(-60, 61):
        for j in range(-110, 110):
            x, y = i * .011, j * .011
            if t(x, y) and not t(x, y - .012) and r.random() < .06: n_ = r.uniform(.05, .26); rect(x, y - n_ / 2, .0085, n_, .003, D, .002); drops.append((x, y - n_, .0075))
    spots(drops, .0035, D, 14)
    x, y, w = o['fx']; col = red if o['red'] == 'fig' else c('0c0c0e', rough=.9) if o['d'] != 'f2f0ea' else c('f2f0ea', rough=.9)
    q = things([f"e:{o['fig']}"], r)[0]; bw = []
    for m in q.data.materials: v = m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value; bw.append(sum(v[:3]))
    mid = sorted(bw)[len(bw) // 2]
    for k, m in enumerate(list(q.data.materials)): q.data.materials[k] = c('ecebe6', rough=.9) if bw[k] > max(mid * 1.6, .9) and len(bw) > 2 else col       # Two cards: black, and the highlights
    p = put(q, (x, y, .004), w); p.scale = (w, w, .012)
    if o['red'] == 'flower': f = things(['e:rose'], r)[0]; z = put(f, (x - .22, y + .16, .006), .2, (0, 0, .5)); z.scale = (.2, .2, .012); [f.data.materials.__setitem__(k, red) for k in range(len(f.data.materials))]
    L((-1.8, 2.6, 4.5), 170, 'fff2dc', 1.2); L((1.5, -1, 7), 60, 'cfe0ff', 4); front(2.4)
