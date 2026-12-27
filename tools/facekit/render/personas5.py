"""More makers for the studio (see personas.py). All of them work with light in the dark: that's what's kept most.
Each piece is another idea, not another colour of the same one."""
import math, random
from fk3d import *
from mats import mat, h as hexcolor
from things import things, put, torus, melted, join
from build import paths, walk, soft, long_
from series import L, surroundings
from personas import face, start, c, lamp, front, sheet, disc, rect, fade, num, where, in_parts
from personas2 import spots, gradient, flat_light
from personas3 import inside_points, rim, thin

BLACK = '030305'


def see_through(hexa, much, edge=0.0):
    """Light that adds up where you look through more of it"""
    m = bpy.data.materials.new('haze'); m.use_nodes = True; t = m.node_tree; n, l = t.nodes, t.links; n.clear()
    o, ad, tr, em = n.new('ShaderNodeOutputMaterial'), n.new('ShaderNodeAddShader'), n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeEmission'); em.inputs[0].default_value, em.inputs[1].default_value = (*hexcolor(hexa), 1), much
    if edge: lw, k = n.new('ShaderNodeLayerWeight'), n.new('ShaderNodeMath'); lw.inputs['Blend'].default_value = .3; k.operation, k.inputs[1].default_value, k.inputs[2].default_value = 'MULTIPLY_ADD', edge, much; l.new(lw.outputs['Facing'], k.inputs[0]); l.new(k.outputs[0], em.inputs[1])
    l.new(tr.outputs[0], ad.inputs[0]); l.new(em.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], o.inputs[0]); return m


def halo(points, hexa, sizes=((.10, .012), (.065, .02), (.04, .04)), z=-.02):
    """A glow around a line of light, in soft steps"""
    for r, much in sizes:
        m = see_through(hexa, much)
        for p in points:
            if len(p) > 1: tube([Vector((v.x, v.y, z)) for v in p], r, m, res=4)


def strokes(name, w=.98, h=.98, dy=0.0, step=.014): return [[Vector((v.x, v.y + dy, 0)) for v, _ in walk(p, step)] for p in paths(name, w, h)]
def pond(y=-.90, rough=.05, wave=.3): return mesh('pond', [(-6, y, -5), (6, y, -5), (6, y, 5), (-6, y, 5)], [(3, 2, 1, 0)], bump(material(color=(.003, .004, .007), rough=rough), 6, wave, 4, .03))


# ---- Leo Marchetti, light painter. An empty harbour, thirty seconds, and a burning ball of steel wool ----

@face('Physics and science', light_sparks=dict(k='sparks', a='ffa030'), light_ribbon=dict(k='ribbon', a='30b8ff'))
def marchetti(name, o):
    start(.0, samples=48); rect(0, 0, 12, 12, -4, c(BLACK)); pond(-.92); r = random.Random('leo' + name); S = strokes(name, 1.0, .92, .10); A = lamp(o['a'], 5)
    if o['k'] == 'sparks':
        for p in S:
            if len(p) > 1: tube(p, .013, lamp('fff0c8', 8), res=3)
        halo(S, o['a']); cu = bpy.data.curves.new('sparks', 'CURVE'); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = '3D', .0021, 1
        for p in S:
            for i, v in enumerate(p):
                for _ in range(5):         # They fly off along the way it went, and fall
                    d = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]); a = math.atan2(d.y, d.x) + r.gauss(0, 1.0); q = abs(r.gauss(0, .13)) + .02; vx, vy = math.cos(a) * q, math.sin(a) * q; s = cu.splines.new('POLY'); s.points.add(5)
                    for k in range(6): t = .35 + k * .13; s.points[k].co = (v.x + vx * t, v.y + vy * t - .10 * t * t, v.z + r.uniform(-.002, .002), 1); s.points[k].radius = 1.3 - k * .2
        cu.materials.append(lamp(o['a'], 5)); link(bpy.data.objects.new('sparks', cu))
    else:
        for k in range(9):       # A row of lamps on a stick, waved about
            off = (k - 4) * .017; m = lamp(('ff2a6a', 'ff5a3a', 'ffb030', 'f0f060', '50f090', '30d0f0', '3080ff', '7040ff', 'd030f0')[k], 3.2)
            for p in S:
                if len(p) > 2: tube([v + Vector((off * math.cos(i * .035 + 1) , off * math.sin(i * .05 + 2), k * .004)) for i, v in enumerate(p)], .0052, m, res=2)
        halo(S, '6060ff', ((.13, .010), (.09, .012)))
    front(2.4, frm=(0, .5, 9), ortho=False)


# ---- Dr. Lena Vogt, demonstrations, a lecture hall in Göttingen. The room goes dark and she says: look ----

@face('Physics and science', vogt_prism=dict(k='prism'), vogt_plasma=dict(k='plasma'), vogt_waves=dict(k='waves'))
def vogt(name, o):
    start(.0, samples=56, bounces=10); r = random.Random('vogt' + name); k = o['k']
    if k == 'prism':         # White goes in, every colour comes out
        rect(0, 0, 9, 9, -1, c('000000')); G = material(color=(.86, .93, 1), rough=0, glass=1, ior=1.5); t = where(name, 'archivoblack', w=.84, h=1.42); q = num(name, 'archivoblack', G, w=.84, h=1.42, depth=.26, bevel=.045, at=(0, 0, -.1)); num(name, 'archivoblack', see_through('9cc8ff', .10, 1.3), w=.84, h=1.42, depth=.26, bevel=.045, at=(0, 0, -.1)); num(name, 'archivoblack', see_through('ffffff', .75), w=.84, h=1.42, depth=.01, bevel=0, at=(0, 0, -.14), offset=.010); num(name, 'archivoblack', c('05080e', rough=1), w=.84, h=1.42, depth=.012, bevel=0, at=(0, 0, -.137))
        y0 = next((y / 100 for y in range(20, -60, -1) if t(-.30, y / 100) or t(0, y / 100)), 0); xl = next((x / 100 for x in range(-60, 60) if t(x / 100, y0)), 0); xr = next((x / 100 for x in range(60, -60, -1) if t(x / 100, y0)), 0)
        for w, e in ((.004, 5), (.012, .5), (.03, .08)): sheet([(-.75, -.42 - w), (xl + .02, y0 - w), (xl + .02, y0 + w), (-.75, -.42 + w)], -.12, lamp('ffffff', e) if e > 1 else see_through('d8e4ff', e), .002)
        for i, q in enumerate(('ff1818', 'ff7a10', 'ffe020', '30e040', '20a0ff', '4040ff', '9020e0')): a, b = .30 - i * .125, .30 - (i + 1) * .125; sheet([(xr - .02, y0 + .02 - i * .006), (xr - .02, y0 + .02 - (i + 1) * .006), (.75, y0 + b - .1), (.75, y0 + a - .1)], -.12 - i * .001, lamp(q, 1.1), .002)
        L((-2, 3, 3), 26, 'c8dcff', .3, 2); surroundings('405880 a0c0ff 304870', .8, 2); front(2.4)
    elif k == 'plasma':      # A globe that reaches for the digit
        rect(0, 0, 9, 9, -1.6, c('04020a')); q = num(name, 'russoone', material(color=(.02, .02, .03), metal=1, rough=.12), w=.86, h=1.44, depth=.22, bevel=.05, at=(0, 0, -.12)); t = where(name, 'russoone', w=.86, h=1.44); edge = rim(t, .02); cu = [bpy.data.curves.new('arc', 'CURVE') for _ in range(2)]
        for u, w in zip(cu, (.0032, .012)): u.dimensions, u.bevel_depth, u.bevel_resolution = '3D', w, 1
        def bolt(x, y, a, n, w, depth=0):
            pts = [(x, y)]
            for _ in range(n):
                a += r.gauss(0, .55); x, y = x + math.cos(a) * .028, y + math.sin(a) * .028
                if abs(x) > .70 or abs(y) > 1.22: break
                pts.append((x, y))
                if depth < 2 and r.random() < .16: bolt(x, y, a + r.choice((-1, 1)) * r.uniform(.4, 1.1), n // 2, w * .6, depth + 1)
            if len(pts) > 1:
                for u in cu:
                    s = u.splines.new('POLY'); s.points.add(len(pts) - 1)
                    for i, (p, (a_, b_)) in enumerate(zip(s.points, pts)): p.co = (a_, b_, .02, 1); p.radius = w * (1 - .7 * i / len(pts))
        for x, y in thin(edge, .11): gx = sum(a for a in (-1, 0, 1) for b in (-1, 0, 1) if not t(x + a * .03, y + b * .03)); gy = sum(b for a in (-1, 0, 1) for b in (-1, 0, 1) if not t(x + a * .03, y + b * .03)); bolt(x, y, math.atan2(gy, gx) if gx or gy else r.uniform(0, 6), r.randint(7, 20), r.uniform(.8, 1.4))
        cu[0].materials.append(lamp('f0d8ff', 6)); cu[1].materials.append(see_through('9040ff', .55)); [link(bpy.data.objects.new('arc', u)) for u in cu]
        if q: num(name, 'russoone', see_through('a050ff', .02, .9), w=.86, h=1.44, depth=.23, bevel=.05, at=(0, 0, -.12), offset=.004); num(name, 'russoone', lamp('c090ff', 2.2), w=.86, h=1.44, depth=.01, bevel=0, at=(0, 0, -.14), offset=.012)
        L((-2, 2.4, 3), 60, 'b080ff', .4, 2); L((2.2, -1, 3), 40, '4080ff', .4, 2); surroundings('8040ff e0c0ff 3060ff', 1.2, 2); front(2.4)
    else:                    # Ripples from the digit's outline, drawn in light
        rect(0, 0, 9, 9, -1, c('010308')); t = where(name, 'chango', w=.86, h=1.44); import numpy as np
        g, nx, ny = .01, 140, 246; ins = np.array([[t((i - nx / 2) * g, (j - ny / 2) * g) for i in range(nx)] for j in range(ny)]); e = np.array([[i, j] for j in range(ny) for i in range(nx) if ins[j, i] and not (0 < i < nx - 1 and 0 < j < ny - 1 and ins[j, i - 1] and ins[j, i + 1] and ins[j - 1, i] and ins[j + 1, i])], float)
        yy, xx = np.mgrid[0:ny, 0:nx]; dist = np.sqrt(np.min((xx[..., None] - e[:, 0]) ** 2 + (yy[..., None] - e[:, 1]) ** 2, -1)) if len(e) else np.hypot(xx - nx / 2, yy - ny / 2)
        lines = [[] for _ in range(4)]; step = .036
        for j in range(ny):
            for i in range(nx):
                if ins[j, i]: continue
                d = dist[j, i] * g; q = (d % .062) / .062
                if q < .20: lines[min(3, int(d / .13))].append(((i - nx / 2) * g, (j - ny / 2) * g, -.2, g * .5, g * .5, .002, 0))
        for v, (q, s) in zip(lines, (('60f0ff', 1.6), ('30a8ff', .9), ('3060e0', .5), ('30308a', .3))):
            if v: boxes('ring', v, lamp(q, s))
        num(name, 'chango', lamp('eaffff', 1.25), w=.86, h=1.44, depth=.02, bevel=0, at=(0, 0, 0)); front(2.4)


# ---- Iwan Petrov, valves, Leningrad, then a shed in Tallinn. If it glows and holds a vacuum, he can make it show a number ----

@face('Old computers', valve_bulb=dict(k='bulb'), valve_teal=dict(k='vfd'), valve_minitron=dict(k='mini'), valve_scope=dict(k='scope'))
def petrov(name, o):
    start(.05, samples=56, bounces=10); k = o['k']; rect(0, 0, 9, 9, -1.6, c('050405')); B = mat('oldgold'); glass = material(color=(.95, .97, 1), rough=.01, glass=1, ior=1.08)
    if k == 'bulb':          # A filament in the shape of the digit, in a bulb of its own
        S = strokes(name, .72, .66, .22); W = lamp('ffc060', 9)
        for p in S:
            if len(p) < 3: continue
            pts = []
            for i, v in enumerate(p): d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]; d = d.normalized() if d.length else Vector((1, 0, 0)); a = i * 1.15; pts.append(v + Vector((-d.y, d.x, 0)) * math.cos(a) * .013 + Vector((0, 0, math.sin(a) * .013)))
            tube(pts, .0055, W, res=3)
        halo(S, 'ff8a20', ((.13, .010), (.08, .022), (.045, .05)))
        prof = [(0, .98), (.20, .955), (.38, .87), (.52, .70), (.585, .46), (.575, .20), (.50, -.08), (.38, -.34), (.29, -.52), (.255, -.68)]; seg = 64; v = [(x * math.cos(a), y, x * math.sin(a)) for x, y in prof for a in [i * math.tau / seg for i in range(seg)]]; f = [(j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg) for j in range(len(prof) - 1) for i in range(seg)]; mesh('bulb', v, f, see_through('ffb870', .004, .22), True).location = (0, .06, 0)
        for y in range(5): q = torus(.262, .022, B, 48, 10); q.location = (0, -.68 - y * .052, 0); q.rotation_euler = (math.pi / 2, .06, 0)
        cylinder((0, -.79, 0), .255, .30, B, (math.pi / 2, 0, 0)); cylinder((0, -.98, 0), .10, .10, c('101010', rough=.4), (math.pi / 2, 0, 0)); [tube([(s * .10, -.66, 0), (s * .16, -.30, 0), (s * .20, -.16, 0)], .006, mat('steel')) for s in (-1, 1)]; L((-2, 2.4, 3), 40, 'c8d8ff', .3, 2); L((2.4, 0, 2.4), 24, 'ffd0a0', .3, 2); surroundings('ffd8a0 ffffff c0d8ff', .5, 2)
    elif k == 'vfd':         # Teal segments behind a fine mesh
        num(name, 'audiowide', lamp('48ffd8', 1.5), w=.86, h=1.46, depth=.01, bevel=0, at=(0, 0, -.1)); num(name, 'audiowide', see_through('20ffc0', .05), w=.86, h=1.46, depth=.01, bevel=0, at=(0, 0, -.12), offset=.03); num(name, 'audiowide', see_through('20ffc0', .035), w=.86, h=1.46, depth=.01, bevel=0, at=(0, 0, -.13), offset=.07); num('8', 'audiowide', c('0a1816'), w=.86, h=1.46, depth=.01, bevel=0, at=(0, 0, -.16))
        items = [((i + (.5 if j % 2 else 0)) * .046, j * .040, 0, .0022, .0135, .002, a) for i in range(-16, 17) for j in range(-31, 32) for a in (0,)] + [((i + (.5 if j % 2 else 0)) * .046 + s * .0115, j * .040 + .020, 0, .0022, .0135, .002, s * 1.05) for i in range(-16, 17) for j in range(-31, 32) for s in (-1, 1)]
        boxes('mesh', items, c('16181a', rough=.4, metal=.8)); [tube([(-.8, y, .05), (.8, y, .05)], .0022, lamp('ff5010', .5), res=1) for y in (-.62, 0, .62)]; [rect(s * .635, 0, .05, 2.5, .02, mat('steel')) for s in (-1, 1)]; L((-2, 2.6, 3), 50, 'c8e0ff', .3, 2)
    elif k == 'mini':        # Straight wires, glowing red, between posts
        seg = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}; X, Y = .36, .60; P = dict(a=((-X, Y), (X, Y)), b=((X, Y), (X, 0)), c=((X, 0), (X, -Y)), d=((-X, -Y), (X, -Y)), e=((-X, 0), (-X, -Y)), f=((-X, Y), (-X, 0)), g=((-X, 0), (X, 0)))
        def coil(a, b, on):
            a, b = Vector((*a, 0)), Vector((*b, 0)); d = (b - a).normalized(); a, b = a + d * .045, b - d * .045; n = 150; pts = [a.lerp(b, i / n) + Vector((-d.y, d.x, 0)) * .016 * math.cos(i * .95) + Vector((0, 0, .016 * math.sin(i * .95))) for i in range(n + 1)]; tube(pts, .0062, lamp('ff6a18', 6) if on else c('3a3230', metal=.8, rough=.4), res=2)
            if on: halo([[a, b]], 'ff3a08', ((.085, .02), (.05, .045)))
        if name in seg: [coil(*P[s], s in seg[name]) for s in P]
        elif name == 'colon': [ball((0, y, 0), .06, lamp('ff6a18', 5)) for y in (.3, -.3)]; halo([[Vector((0, y - .001, 0)), Vector((0, y + .001, 0))] for y in (.3, -.3)], 'ff3a08', ((.16, .03), (.11, .05)))
        elif name in ('am', 'pm'): S = strokes(name, .8, .7); [tube(p, .011, lamp('ff6a18', 5), res=3) for p in S]; halo(S, 'ff3a08', ((.07, .02), (.04, .045)))
        [cylinder((x, y, -.05), .017, .16, mat('steel')) for x in (-X, X) for y in (-Y, 0, Y)]; rect(0, 0, .98, 1.56, -.16, c('0c0a0a', rough=.6), .02, 0, .02); rr = .55
        for s in (-1, 1): tube([(s * rr, -1.02, .1), (s * rr, .72, .1)] + [(s * rr * math.cos(a), .72 + .42 * math.sin(a), .1) for a in [i * math.pi / 2 / 14 for i in range(1, 15)]], .008, see_through('c8dcff', .06, .5), res=4)
        rect(0, -1.02, 1.16, .16, .1, c('0a0a0c', rough=.3, coat=.6), .5, 0, .02); L((-2.2, 2.4, 3), 60, 'c8d8ff', .3, 2)
    else:                    # A trace on a round screen
        S = strokes(name, .82, .72, .16); [tube(p, .010, lamp('90ffb0', 4), res=3) for p in S]; halo(S, '20ff60', ((.10, .012), (.06, .025), (.03, .06))); disc(0, .16, .62, -.06, c('02100a', rough=.3), .02, 96); q = lamp('0c5a30', .8); [rect(x * .124, .16, .0035, 1.20 * math.sqrt(max(0, 1 - (x / 5) ** 2)), -.045, q, .004) for x in range(-4, 5)]; [rect(0, .16 + y * .124, 1.20 * math.sqrt(max(0, 1 - (y / 5) ** 2)), .0035, -.045, q, .004) for y in range(-4, 5)]
        torus(.635, .035, c('1c1e22', rough=.35, metal=.7), 96, 14).location = (0, .16, .0); rect(0, 0, 1.6, 2.6, -.10, c('20262a', rough=.6), .1); [cylinder((x, -.78, .02), .075, .12, c('101214', rough=.4), bevel=.01) for x in (-.38, 0, .38)]; [rect(x + .02, -.75, .010, .055, .085, c('e8e8e0'), .006, -.5) for x in (-.38, 0, .38)]; [cylinder((x, -1.03, .0), .035, .06, mat('steel')) for x in (-.45, -.15, .15)]; ball((.45, -1.03, .0), .022, lamp('ff3018', 3), sub=2); L((-2, 2.8, 3), 60, 'fff0e0', .5, 2)
    front(2.4)


# ---- Ingrid Holm, winter windows, Stockholm. Eleven months of planning for four weeks of dark afternoons ----

@face('Winter festivities', holm_globe=dict(k='globe'), holm_lantern=dict(k='ice'), holm_lights=dict(k='lights'), holm_candles=dict(k='candles'), holm_cabin=dict(k='cabin'), holm_crystal=dict(k='crystal'))
def holm(name, o):
    start(.15, samples=52, bounces=10); k = o['k']; r = random.Random('ingrid' + name); S = c('eef4ff', rough=.9)
    if k == 'globe':
        rect(0, 0, 9, 9, -2, c('060a18')); num(name, 'bevan', c('d02028', rough=.25, coat=.6), w=.62, h=.86, at=(0, .30, -.10), depth=.16, bevel=.02); t = where(name, 'bevan', w=.62, h=.86, at=(0, .30, 0)); parts = [(x, y + .012, -.02, .022) for x, y in thin([(i * .012, j * .012) for i in range(-32, 33) for j in range(-15, 66) if t(i * .012, j * .012) and not t(i * .012, j * .012 + .014)], .020)]
        if parts: melted(parts, .011, 5, S)
        ball((0, -.38, 0), .50, S, (1, .42, 1)); [ball((.55 * math.cos(a) * u, .30 + .55 * math.sin(a) * u, r.uniform(-.3, .35)), r.uniform(.005, .012), S, sub=1) for a, u in [(r.uniform(0, 6.3), math.sqrt(r.random())) for _ in range(120)]]
        ball((0, .28, 0), .60, see_through('a8d0ff', .006, .30), sub=5); cylinder((0, -.50, 0), .46, .16, mat('walnut'), (math.pi / 2, 0, 0), 64, r2=.42, bevel=.015); cylinder((0, -.68, 0), .54, .22, mat('walnut'), (math.pi / 2, 0, 0), 64, r2=.48, bevel=.02); q = torus(.49, .014, mat('gold'), 64, 8); q.location = (0, -.585, 0); q.rotation_euler = (math.pi / 2, 0, 0)
        L((-2.2, 2.8, 3.2), 120, 'fff0dc', .5, 1.4); L((2.6, .6, 2.4), 60, '80b0ff', .4, 2); light('POINT', (0, .7, .4), power=3, color=hexcolor('ffe0b0'), size=.1); surroundings('c0d8ff ffffff ffe0b0', .6, 2); front(2.2, at=(0, .06, 0), frm=(0, .5, 9), ortho=False)
    elif k == 'ice':         # A light inside a block that was frozen overnight
        mesh('snow', [(-5, -.86, -4), (5, -.86, -4), (5, -.86, 5), (-5, -.86, 5)], [(3, 2, 1, 0)], bump(S, 9, .5, 6, .03)); fade(-3, [(0, '0c1c3c'), (.5, '060e24'), (1, '02040c')], -1.4, 2, .7); num(name, 'bowlbyone', lamp('ff9020', 1.1), w=.86, h=1.44, at=(0, .0, -.40), depth=.02, bevel=0, offset=-.06); I = bump(material(color=(.70, .88, 1), rough=.16, glass=.85, ior=1.31), 12, .5, 5, .02); q = num(name, 'bowlbyone', I, w=.90, h=1.52, at=(0, -.02, -.28), depth=.38, bevel=.05)
        if q: soft(q, .016, 8, .012, 7)
        [light('POINT', (x, y, -.05), power=.35, color=hexcolor('ff9030'), size=.05) for x, y in inside_points(where(name, 'bowlbyone', w=.86, h=1.44), r, .42, .04, 2500, 7)]; light('POINT', (0, -.6, .6), power=5, color=hexcolor('ffa050'), size=.2); L((-2, 3, 2), 70, '80b0ff', .8); surroundings('5090ff c0e0ff ffb060', .8, 2); front(2.4, frm=(.3, .7, 9), ortho=False)
    elif k == 'lights':      # A string of lamps, wound through fir
        rect(0, 0, 9, 9, -.3, c('02060a')); G = c('123a20', rough=.8); cu = bpy.data.curves.new('fir', 'CURVE'); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = '3D', .0035, 0; SS = strokes(name, 1.0, .95, 0, .02)
        for p in SS:
            for i, v in enumerate(p):
                for _ in range(16): a = r.uniform(0, 6.3); q = r.uniform(.07, .15); s = cu.splines.new('POLY'); s.points.add(1); s.points[0].co = (v.x, v.y, -.02, 1); s.points[1].co = (v.x + math.cos(a) * q, v.y + math.sin(a) * q - .02, r.uniform(-.05, .10), 1); s.points[1].radius = .3
        cu.materials.append(G); link(bpy.data.objects.new('fir', cu)); cs = ('ff3020', 'ffb020', '30e050', '3090ff', 'ff40c0'); n = 0
        for p in SS:
            for i, v in enumerate(p):
                if i % 5: continue
                q = cs[n % 5]; n += 1; x, y = v.x + .035 * math.sin(n * 2.2), v.y + .035 * math.cos(n * 1.7); ball((x, y, .12), .021, lamp(q, 5), (1, 1.35, 1), sub=2); [disc(x, y, s, .10 - s * .2, see_through(q, e), .001, 24) for s, e in ((.085, .035), (.055, .07))]; light('POINT', (x, y, .17), power=.10, color=hexcolor(q), size=.02)
        L((-2, 2.8, 4), 60, 'b0c8ff', 1); front(2.4)
    elif k == 'candles':     # Hundreds, in the snow, on the longest night
        mesh('snow', [(-5, -5, -.03), (5, -5, -.03), (5, 5, -.03), (-5, 5, -.03)], [(0, 1, 2, 3)], bump(c('c8d8f0', rough=.95), 7, .8, 7, .05)); wax = c('f8e8c8', rough=.5); fl = lamp('ffd070', 9); pts = []
        for p in paths(name, 1.0, .96):
            n = max(1, round(long_(p) / .098)); pts += [v for v, _ in walk(p, long_(p) / n * .9999)]
        for v in pts: cylinder((v.x, v.y, .05), .024, .16, wax, bevel=.004); ball((v.x, v.y + .004, .165), .011, fl, (1, 1.0, 2.0), sub=2); [disc(v.x, v.y, s, .02 + s * .1, see_through('ff9030', e), .001, 24) for s, e in ((.13, .018), (.075, .045), (.04, .11))]; light('POINT', (v.x, v.y, .24), power=.22, color=hexcolor('ff9a40'), size=.02)
        L((-2, 3, 4), 26, '6090ff', 2); front(2.4, frm=(0, -2.2, 8.6))
    elif k == 'cabin':       # One window with a light on, and a sky that moves
        fade(-4, [(0, '103c3c'), (.35, '0a2438'), (1, '03050f')], -1.0, 2.2, .8); [ball((r.uniform(-1.2, 1.2), r.uniform(-.4, 1.7), -3.8), r.choice((.005, .008, .011)), lamp('ffffff', 2), sub=1) for _ in range(90)]
        for q, col in enumerate(('30ff90', '40e0b0', '7050ff')):          # Northern lights: curtains
            m = see_through(col, .012); [mesh('aurora', [(x, .55 + .16 * math.sin(x * 3 + q * 2) + q * .10, -3 - q * .1), (x + .03, .55 + .16 * math.sin((x + .03) * 3 + q * 2) + q * .10, -3 - q * .1), (x + .03, 1.25 + .3 * noise.noise((x * 4, q, 0)) + q * .12, -3 - q * .1), (x, 1.25 + .3 * noise.noise((x * 4, q, 0)) + q * .12, -3 - q * .1)], [(0, 1, 2, 3)], m) for x in [i * .03 - 1.2 for i in range(80)]]
        q = num(name, 'holtwoodonesc', material(color=hexcolor('f4f8ff'), rough=.8, emit=hexcolor('b8d8ff'), strength=.35), w=.98, h=1.46, at=(0, .10, -.3), depth=.30, bevel=.03)
        if q: soft(q, .016, 7, .010, 8)
        sheet([(-1.2, -1.6)] + [(x / 20 - 1.2, -.62 + .09 * math.sin(x / 7)) for x in range(49)] + [(1.2, -1.6)], -.1, bump(S, 9, .4, 6, .02), 1.5); [sheet([(x - .10 * (1 - w * .22), y + w * .085), (x + .10 * (1 - w * .22), y + w * .085), (x, y + w * .085 + .16)], .1 + w * .003, c('0a2018'), .02) for x, y in ((-.56, -.70), (-.40, -.76), (.60, -.72)) for w in range(4)]
        boxes('hut', [(.20, -.80, .16, .15, .085, .10, 0)], c('5a1c14', rough=.8)); sheet([(.02, -.725), (.38, -.725), (.20, -.58)], .28, S, .24); rect(.20, -.80, .07, .07, .27, lamp('ffb040', 5), .01); light('POINT', (.20, -.80, .40), power=1.6, color=hexcolor('ffa040'), size=.03); L((-1.6, 3, 2.6), 90, '70f0b8', 1); L((2.4, 2, 3), 50, '8090ff', 1); front(2.4, frm=(0, .25, 9), ortho=False)
    else:                    # One snow crystal, and the digit in the middle of it
        fade(-2, [(0, '0c2458'), (.5, '081838'), (1, '030814')], -1.3, 1.3, .7); I = material(color=hexcolor('d8f0ff'), rough=.08, coat=1, emit=hexcolor('60b0ff'), strength=.25)
        def arm(a):
            f = lambda u, v: (math.cos(a) * u - math.sin(a) * v, math.sin(a) * u + math.cos(a) * v, -.4); tube([f(.36, 0), f(.98, 0)], .016, I, res=2)
            for u, w in ((.48, .16), (.60, .20), (.72, .15), (.84, .09)): [tube([f(u, 0), f(u + w * .6, s * w)], .011, I, res=2) for s in (-1, 1)]; [tube([f(u + w * .33, s * w * .55), f(u + w * .33 + .055, s * w * .55 + s * -.012)], .007, I, res=1) for s in (-1, 1)]
        [arm(i * math.pi / 3 + math.pi / 6) for i in range(6)]; [tube([(math.cos(i * math.pi / 3 + d) * q, math.sin(i * math.pi / 3 + d) * q, -.42) for i in range(7)], .012, I, res=2) for q, d in ((.40, 0), (.52, 0))]; num(name, 'chonburi', c('ffffff', rough=.10, coat=1), w=.74, h=1.22, depth=.16, bevel=.035, at=(0, 0, -.2)); [ball((r.uniform(-.66, .66), r.uniform(-1.18, 1.18), r.uniform(-1, .3)), r.uniform(.004, .013), c('ffffff'), sub=1) for _ in range(70)]
        L((-2, 2.6, 3.4), 130, 'd8e8ff', .6, 2); L((2.4, -1, 3), 70, '6090ff', .5, 2); surroundings('80b8ff ffffff 4070ff', .8, 2); front(2.4)


# ---- Noor Haddad, light boxes. Twelve sheets of white paper, a strip of lamps, and a knife as fine as a hair ----

@face('Nature', box_forest=dict(k='forest', far='ffd890', near='0a2430', d='fff4d0'), box_reef=dict(k='reef', far='50e8f0', near='04142c', d='ffb870'), box_canyon=dict(k='canyon', far='ffc060', near='2a0818', d='fff0c0'), box_peaks=dict(k='peaks', far='c8d8ff', near='080a28', d='ffffff'))
def haddad(name, o):
    start(.0, samples=40); k = o['k']; r = random.Random(k); far, near_ = hexcolor(o['far']), hexcolor(o['near']); N = 7; rect(0, 0, 9, 9, -2.2, lamp(o['far'], 1.0)); mix = lambda f: tuple(a * (1 - f) + b * f for a, b in zip(far, near_)); hx = lambda v: '%02x%02x%02x' % tuple(int(max(0, min(1, q)) ** (1 / 2.2) * 255) for q in v)
    num(name, 'chonburi', lamp(o['d'], 1.35), w=.80, h=1.28, at=(0, .08, -1.0), depth=.02, bevel=0); num(name, 'chonburi', c(hx(mix(.85)), rough=1), w=.80, h=1.28, at=(0, .08, -1.03), depth=.02, bevel=0, offset=.022)
    for q in range(N):       # Each sheet is darker, and its hole a little larger
        f = .28 + .72 * q / (N - 1); m = material(color=mix(f), rough=1, emit=mix(f), strength=.30 * (1 - f) + .03); z = -1.6 + q * .24 if q > 2 else -1.9 + q * .22; a_, b_ = .50 + .036 * max(0, q - 2), .86 + .058 * max(0, q - 2); pts = []
        for i in range(120):
            a = i * math.tau / 120; w = 1 + .05 * noise.noise((math.cos(a) * 3 + q * 7, math.sin(a) * 3, q)); x, y = math.copysign(abs(math.cos(a)) ** .75, math.cos(a)) * a_ * w, .06 + math.copysign(abs(math.sin(a)) ** .75, math.sin(a)) * b_ * w; pts.append((x, y))
        if q > 1:
            v = [(x, y, z) for x, y in pts] + [(x * 6, y * 6, z) for x, y in pts]; n = len(pts); mesh('sheet', v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m)
        base = -.98 + .09 * (N - q) * .55; s = 1 - .06 * (N - q)
        if k == 'forest':
            for _ in range(5): x = r.choice((-1, 1)) * r.uniform(.24 + .04 * q, .66); y = base - .12; [sheet([(x - .12 * s * (1 - w * .2), y + (.10 + w * .10) * s), (x + .12 * s * (1 - w * .2), y + (.10 + w * .10) * s), (x, y + (.30 + w * .10) * s)], z + .01 + w * .001, m, .006) for w in range(4)]
        elif k == 'reef':
            for _ in range(5):
                x = r.choice((-1, 1)) * r.uniform(.22 + .04 * q, .66); y = base - .16
                def twig(x, y, a, l_, w, d):
                    x1, y1 = x + math.cos(a) * l_, y + math.sin(a) * l_; tube([(x, y, z + .01), (x1, y1, z + .01)], w, m, res=1)
                    if d: [twig(x1, y1, a + s_ * r.uniform(.25, .6), l_ * .78, w * .75, d - 1) for s_ in (-1, 1)]
                twig(x, y, math.pi / 2 + r.uniform(-.2, .2), .13 * s, .018 * s, 4)
        elif k == 'canyon': [sheet([(e * .72, -1.4), (e * (.42 + .03 * q + .05 * math.sin(w)), -1.4)] + [(e * (.40 + .035 * q + .07 * noise.noise((y * 2.4 + w * 3, q * 4, 1))), y) for y in [-1.3 + u * .1 for u in range(27)]] + [(e * .72, 1.4)] if e > 0 else ([(e * .72, 1.4)] + [(e * (.40 + .035 * q + .07 * noise.noise((y * 2.4 + 9, q * 4, 1))), y) for y in [1.3 - u * .1 for u in range(27)]] + [(e * .72, -1.4)]), z + .01, m, .006) for w, e in enumerate((-1, 1))]
        else: sheet([(-1, -1.6)] + [(x / 30 - 1, base + .10 - q * .05 + .34 * (1 - q / N) * abs(noise.noise((x * .075 + q * 5, q, 3)))) for x in range(61)] + [(1, -1.6)], z + .01, m, .006)
    if k == 'forest': d = things(['e:deer'], r)[0]; d.data.materials.clear(); d.data.materials.append(c(o['near'], rough=1)); d.data.polygons.foreach_set('material_index', [0] * len(d.data.polygons)); p = put(d, (.27, -.80, -.45), .30); p.scale = (.30, .30, .02)
    if k == 'reef': d = things(['e:fish'], r)[0]; d.data.materials.clear(); d.data.materials.append(c(o['near'], rough=1)); d.data.polygons.foreach_set('material_index', [0] * len(d.data.polygons)); [setattr(put(d, (x, y, -.6), w), 'scale', (w, w, .02)) for x, y, w in ((-.36, .80, .10), (-.22, .86, .07), (.40, -.60, .09))]
    L((-1.6, 2.4, 4), 34, 'fff0dc', 1); front(2.4)


# ---- Giulio Barbini, glass, Murano. His family has blown it since 1291, and he still burns his fingers ----

@face('Materials', murano_ribbon=dict(k='ribbon'), murano_flowers=dict(k='flowers'))
def barbini(name, o):
    start(.1, samples=60, bounces=12); rect(0, 0, 9, 9, -.6, material(color=(.004, .004, .006), rough=.12)); r = random.Random('giulio' + name); S = strokes(name, 1.0, .95, 0, .012); w = .105
    if o['k'] == 'ribbon':       # Threads of colour, twisted into clear glass
        cs = ('f8f4e8', 'e01830', 'f8f4e8', '1848e0', 'f0b020', '18a890')
        for p in S:
            if len(p) < 3: continue
            for i, q in enumerate(cs):
                pts = []
                for j, v in enumerate(p): d = p[min(j + 1, len(p) - 1)] - p[max(j - 1, 0)]; d = d.normalized() if d.length else Vector((1, 0, 0)); a = j * .20 + i * math.tau / len(cs); pts.append(v + Vector((-d.y, d.x, 0)) * math.cos(a) * .068 + Vector((0, 0, math.sin(a) * .068)))
                tube(pts, .017, c(q, rough=.1, coat=1), res=4)
            tube(p, .022, mat('gold'), res=4)
    else:                        # Slices of rods that are flowers all the way through
        t = where(name, 'chango', w=.94, h=1.60); done = []
        for s in (.062, .045, .030):
            for x, y in inside_points(t, r, s * 2.02, s * .80, 5000):
                if any(math.dist((x, y), q[:2]) < (q[2] + s) * .98 for q in done): continue
                done.append((x, y, s)); a, b, e = r.sample(('e01830', '1848e0', 'f0b020', '18a890', 'f8f4e8', 'f070a0', '7030c0', '101018'), 3); disc(x, y, s, 0, c(a, rough=.2), .05, 22); [disc(x + math.cos(u * math.tau / 7) * s * .58, y + math.sin(u * math.tau / 7) * s * .58, s * .24, .004, c(b, rough=.2), .01, 12) for u in range(7)]; disc(x, y, s * .30, .006, c(e, rough=.2), .01, 14); disc(x, y, s * .13, .009, c('f8f4e8', rough=.2), .01, 10)
        num(name, 'chango', c('0a0a10', rough=.3), w=.94, h=1.60, depth=.05, bevel=0, at=(0, 0, -.06))
    G = material(color=(.97, .99, 1), rough=.0, glass=1, ior=1.25)
    if o['k'] == 'ribbon': [tube(p, w, G, res=8) for p in S if len(p) > 1]; [[ball(v, w, G, sub=4) for v in (p[0], p[-1])] for p in S]
    else:
        q = num(name, 'chango', G, w=.98, h=1.64, depth=.20, bevel=.08, at=(0, 0, .015))
        if q: soft(q, .014, 14)
    L((-2, 2.6, 3.2), 170, 'fff4e8', .4, 2); L((2.6, .4, 2.6), 80, 'c8dcff', .4, 2.4); L((0, 0, 8), 60, 'ffffff', 4).visible_glossy = False; surroundings('ffffff ffe8d0 c8e0ff', .8, 2); front(2.4)


# ---- Cassia Bright, charts of the heavens, Prague, 1610. Copper plates, gold ink, and a duke who doesn't pay ----

@face('Space', atlas_heavens=dict(k='atlas'), atlas_eclipse=dict(k='eclipse'))
def bright(name, o):
    start(.1, samples=44); r = random.Random('cassia'); G = material(color=hexcolor('f0c060'), metal=.8, rough=.3, emit=hexcolor('f0b040'), strength=.35)
    if o['k'] == 'eclipse':      # The sun behind the digit, for a minute and a half
        rect(0, 0, 9, 9, -2, c('010104')); [ball((r.uniform(-.7, .7), r.uniform(-1.2, 1.2), -1.9), r.choice((.003, .005, .007)), lamp('d8e0ff', 1.6), sub=1) for _ in range(110)]; q = dict(w=.92, h=1.52, bevel=0, depth=.01); [num(name, 'chonburi', see_through(col, e), at=(0, 0, -.6 - i * .02), offset=s, **q) for i, (s, col, e) in enumerate(((.012, 'fff8e8', 1.6), (.030, 'ffe0a0', .40), (.060, 'ffb050', .16), (.10, 'ff8030', .07), (.15, 'c05020', .035), (.21, '803018', .02)))]
        t = where(name, 'chonburi', w=.92, h=1.52); e = rim(t, .03); m = see_through('ffd8a0', .05)
        for x, y in e:            # Rays, longer here and there
            a = math.atan2(y, x) + r.gauss(0, .25); l_ = .10 + .34 * abs(noise.noise((math.cos(a) * 2.4, math.sin(a) * 2.4, 4))) ; sheet([(x - math.sin(a) * .012, y + math.cos(a) * .012), (x + math.sin(a) * .012, y - math.cos(a) * .012), (x + math.cos(a) * l_, y + math.sin(a) * l_)], -.8, m, .001)
        num(name, 'chonburi', c('000000', rough=1), at=(0, 0, 0), **q); front(2.4); return
    rect(0, 0, 9, 9, -.1, bump(c('0a1434', rough=.9), 30, .2, 5, .005)); cy = .0
    for R, w in ((.60, .006), (.575, .003), (.46, .003), (.34, .003), (.22, .003)): torus(R, w * .7, G, 128, 6).location = (0, cy, -.09)
    for i in range(72): a = i * math.tau / 72; q = .022 if i % 6 else .04; tube([(math.cos(a) * .575, math.sin(a) * .575, -.09), (math.cos(a) * (.575 - q), math.sin(a) * (.575 - q), -.09)], .0018, G, res=1)
    for i in range(12): a = i * math.tau / 12; tube([(math.cos(a) * .22, math.sin(a) * .22, -.092), (math.cos(a) * .575, math.sin(a) * .575, -.092)], .0012, G, res=1)
    for sy in (-1, 1):       # Corners: figures made of stars
        pts = [(r.uniform(-.58, .58), sy * r.uniform(.72, 1.12)) for _ in range(9)]; pts.sort(); [tube([(*a, -.08), (*b, -.08)], .0018, G, res=1) for a, b in zip(pts, pts[1:])]
        for x, y in pts: s = r.uniform(.016, .034); v = [(x + math.cos(i * math.pi / 4) * (s if i % 2 == 0 else s * .32), y + math.sin(i * math.pi / 4) * (s if i % 2 == 0 else s * .32)) for i in range(8)]; sheet(v, -.07, G, .01)
    [ball((r.uniform(-.66, .66), r.uniform(-1.2, 1.2), -.08), r.choice((.003, .005)), G, sub=1) for _ in range(130)]; q = dict(w=.86, h=1.44); num(name, 'yesevaone', c('0a1434', rough=.9), at=(0, 0, -.05), depth=.03, bevel=0, offset=.040, **q); num(name, 'yesevaone', mat('gold'), at=(0, 0, 0), depth=.10, bevel=.02, **q)
    for w in (1.27, 1.23): [rect(s * w / 2, 0, .005, 2.3 * w / 1.27, -.08, G, .006) for s in (-1, 1)]; [rect(0, s * 1.15 * w / 1.27, w, .005, -.08, G, .006) for s in (-1, 1)]
    L((-2, 2.6, 3.4), 140, 'fff0d8', .5, 1.6); L((2.4, -.6, 3), 50, 'a8c0ff', .5, 2); surroundings('ffe8b0 ffffff ffd080', 1.2, 2); front(2.4)
