"""The faces that are rendered in Blender:  blender -b --python faces3d.py -- face out_dir [name ...]
Writes out_dir/<name>.png at three times the size of a display."""
import math, os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fk3d import *


def studio(colors, scale=1.0, strength=1.0):
    """Coloured strips of light all around, that only show in what reflects or refracts them"""
    w = bpy.context.scene.world.node_tree
    n, l = w.nodes, w.links
    out = next(k for k in n if k.type == 'OUTPUT_WORLD')
    co, sep, nz, ramp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeValToRGB')
    sep.inputs['Scale'].default_value = (0.8 * scale, 1.6 * scale, 0.6 * scale)
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value, nz.inputs['Distortion'].default_value = 1.7, 0.6, 0.9
    e = ramp.color_ramp.elements
    while len(e) > 1: e.remove(e[0])
    e[0].position, e[0].color = 0.0, (*colors[0][1], 1)
    for p, c in colors[1:]: e.new(p).color = (*c, 1)
    e[0].position = colors[0][0]
    bg, black, mix, path = n.new('ShaderNodeBackground'), n.new('ShaderNodeBackground'), n.new('ShaderNodeMixShader'), n.new('ShaderNodeLightPath')
    bg.inputs[1].default_value, black.inputs[0].default_value = strength, (0, 0, 0, 1)
    l.new(co.outputs['Generated'], sep.inputs[0]); l.new(sep.outputs[0], nz.inputs['Vector']); l.new(nz.outputs[0], ramp.inputs[0]); l.new(ramp.outputs[0], bg.inputs[0])
    l.new(path.outputs['Is Camera Ray'], mix.inputs[0]); l.new(bg.outputs[0], mix.inputs[1]); l.new(black.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], out.inputs[0])


def lit_glass(name):
    """A solid glass digit in the dark, with a studio full of coloured light around it"""
    s = reset(samples=140, exposure=0.1, bounces=14, look='AgX - High Contrast')
    s.cycles.sample_clamp_indirect = 0
    studio([(0.30, (0, 0, 0)), (0.40, (0.02, 0.05, 0.6)), (0.455, (0.0, 0.75, 1.3)), (0.49, (0.0, 0.01, 0.05)), (0.525, (0.02, 0, 0.03)), (0.565, (1.5, 0.08, 0.5)), (0.62, (2.4, 0.75, 0.08)), (0.70, (0.05, 0.01, 0))], 1.5, 1.7)
    glass = material(color=(0.97, 0.98, 1.0), rough=0.0, glass=1.0, ior=1.52)
    o = digit(name, 'RubikMonoOne', glass, w=1.0, h=1.86, depth=0.42, bevel=0.13, steps=10, at=(0, 0, 0), stretch=1.6)
    if o:
        o.rotation_euler = (math.radians(-9), math.radians(12), 0)
    camera(at=(0, 0, 0.2), frm=(0, 0, 6.5), height=2.42)
    light('AREA', (-2.2, 3.2, 3.2), (0, 0, 0.2), 60, (1, 1, 1), 0.25, 2.5)
    light('AREA', (2.6, -2.2, 2.4), (0, 0, 0.2), 25, (0.7, 0.85, 1), 0.2, 2)


def gear(at, r, teeth, mat, thick=0.03, spokes=5, turn=0.0, hub=0.25):
    bm = bmesh.new()
    out = []
    for i in range(teeth * 4):
        a = turn + (i / (teeth * 4)) * math.tau
        k = r if i % 4 in (1, 2) else r * (1 - min(0.16, 2.2 / teeth))
        out.append(bm.verts.new((math.cos(a) * k, math.sin(a) * k, 0)))
    n = len(out)
    rim = [bm.verts.new((math.cos(turn + i / n * math.tau) * r * 0.74, math.sin(turn + i / n * math.tau) * r * 0.74, 0)) for i in range(n)]
    for i in range(n):
        bm.faces.new((out[i], out[(i + 1) % n], rim[(i + 1) % n], rim[i]))
    d = bpy.data.meshes.new('gear'); bm.to_mesh(d); bm.free()
    o = link(bpy.data.objects.new('gear', d)); o.location = at; d.materials.append(mat)
    m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness, m.offset = thick, 0
    b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments, b.limit_method = 0.0035, 2, 'ANGLE'
    boxes('spokes', [(at[0] + math.cos(turn + k * math.tau / spokes) * r * 0.4, at[1] + math.sin(turn + k * math.tau / spokes) * r * 0.4, at[2], r * 0.38, r * 0.045, thick * 0.42, turn + k * math.tau / spokes) for k in range(spokes)], mat)
    cylinder((at[0], at[1], at[2] + thick * 0.3), r * hub, thick * 1.7, mat, bevel=0.004)
    return o


def jewel(at, r, gold, ruby):
    cylinder(at, r * 1.55, 0.03, gold, bevel=0.006)
    ball((at[0], at[1], at[2] + 0.012), r, ruby, (1, 1, 0.45))
    cylinder((at[0], at[1], at[2] + 0.02), r * 0.24, 0.03, gold)


def screw(at, r, steel, dark, turn=0.6):
    cylinder(at, r, 0.03, steel, bevel=0.005)
    boxes('slot', [(at[0], at[1], at[2] + 0.0145, r * 0.9, r * 0.14, 0.003, turn)], dark)


def watch_movement(name):
    """The digit is the main bridge of a blackened watch movement"""
    reset(samples=110, exposure=0.55, look='AgX - High Contrast')
    r = random.Random(5)
    plate = material(color=(0.022, 0.023, 0.027), metal=1, rough=0.34)
    t, n, l, b = nodes(plate)       # Perlage: overlapping rings that were ground into it
    co, vo, wv, bp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeTexVoronoi'), n.new('ShaderNodeMath'), n.new('ShaderNodeBump')
    vo.inputs['Scale'].default_value, vo.inputs['Randomness'].default_value = 11, 0
    wv.operation, wv.inputs[1].default_value = 'SINE', 130
    mu = n.new('ShaderNodeMath'); mu.operation, mu.inputs[1].default_value = 'MULTIPLY', 150
    l.new(co.outputs['Object'], vo.inputs['Vector']); l.new(vo.outputs['Distance'], mu.inputs[0]); l.new(mu.outputs[0], wv.inputs[0])
    l.new(wv.outputs[0], bp.inputs['Height']); bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 0.35, 0.004; l.new(bp.outputs[0], b.inputs['Normal'])
    mesh('plate', [(-2, -2, 0), (2, -2, 0), (2, 2, 0), (-2, 2, 0)], [(0, 1, 2, 3)], plate)
    brass = bump(material(color=(0.86, 0.5, 0.16), metal=1, rough=0.24), 300, 0.05)
    steel, blue = material(color=(0.62, 0.65, 0.7), metal=1, rough=0.16), material(color=(0.03, 0.09, 0.42), metal=1, rough=0.16)
    dark, ruby = material(color=(0.01, 0.01, 0.01), rough=0.6), material(color=(0.75, 0.008, 0.05), rough=0.03, glass=0.55, ior=1.76, coat=1)
    gear((-0.36, 0.72, 0.05), 0.42, 64, brass, turn=0.1); gear((0.42, 0.30, 0.09), 0.36, 54, steel, turn=0.3, spokes=4)
    gear((-0.42, -0.30, 0.07), 0.38, 56, brass, turn=0.2, spokes=6); gear((0.36, -0.78, 0.05), 0.45, 72, brass, turn=0.05)
    gear((0.50, 1.02, 0.06), 0.24, 30, steel, turn=0.4, spokes=3); gear((-0.5, -1.05, 0.06), 0.26, 34, steel, turn=0.2, spokes=4)
    gear((0.02, 0.02, 0.05), 0.2, 24, steel, spokes=3)
    pts = [(0.36 + math.cos(a * 0.35) * (0.05 + a * 0.0021), -0.78 + math.sin(a * 0.35) * (0.05 + a * 0.0021), 0.11) for a in range(108)]
    tube(pts, 0.0035, blue)
    gold = material(color=(0.98, 0.62, 0.24), metal=1, rough=0.2, aniso=0.5)
    t, n, l, b = nodes(gold)       # Stripes, as on a good one
    co, sp, w1, bp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeTexWave'), n.new('ShaderNodeBump')
    w1.wave_profile, w1.bands_direction = 'SAW', 'DIAGONAL'; w1.inputs['Scale'].default_value = 3.4
    l.new(co.outputs['Object'], w1.inputs['Vector']); l.new(w1.outputs[0], bp.inputs['Height'])
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 0.4, 0.05; l.new(bp.outputs[0], b.inputs['Normal'])
    o = digit(name, 'AbrilFatface', gold, w=1.06, h=1.84, depth=0.09, bevel=0.017, steps=3, at=(0, 0, 0.17), stretch=1.7)
    hit = inside(o)
    put = []
    for _ in range(4000):           # Jewels and screws where there's room for them
        x, y = r.uniform(-0.55, 0.55), r.uniform(-0.95, 0.95)
        if len(put) < 5 and all(math.dist((x, y), p) > 0.42 for p in put) and all(hit(x + math.cos(a) * 0.085, y + math.sin(a) * 0.085) for a in [k * 0.785 for k in range(8)]):
            put.append((x, y))
    for k, (x, y) in enumerate(put):
        jewel((x, y, 0.262), 0.036, brass, ruby) if k % 2 == 0 else screw((x, y, 0.262), 0.045, blue, dark, k)
    for x, y in ((-0.6, 1.1), (0.6, -1.1), (0.6, 0.72), (-0.6, 0.2)):
        screw((x, y, 0.03), 0.05, steel, dark, x + y)
    camera(frm=(0.25, -0.5, 7), height=2.36, focus=(0, 0, 0.26), fstop=0.35)
    light('AREA', (-2.5, 3, 3), (0, 0, 0), 120, (1, 0.93, 0.85), 1.2, 3)
    light('AREA', (3.2, 0.5, 2.2), (0, 0, 0), 45, (0.55, 0.72, 1), 0.5, 3)
    light('AREA', (0, -4, 2.5), (0, 0, 0), 26, (1, 0.8, 0.6), 3, 0.3)
    light('AREA', (-0.8, 0.7, 8), (0, 0, 0.2), 230, (1, 0.94, 0.86), 5)


def draped_silk(name):
    """Satin drawn tight over a digit. Its shape comes from faces2d.py: silk out/silk"""
    import numpy as np
    reset(samples=110, exposure=0.0, look='AgX - High Contrast')
    h = np.load(os.path.join(OUT, '..', 'silk', name + '.npy')) / 300
    ny, nx = h.shape
    x, y = (np.arange(nx) + 0.5 - nx / 2) / 300, -(np.arange(ny) + 0.5 - ny / 2) / 300
    v = np.stack([np.broadcast_to(x, h.shape), np.broadcast_to(y[:, None], h.shape), h], -1).reshape(-1, 3)
    i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel()
    f = np.stack([i, i + nx, i + nx + 1, i + 1], -1)
    silk = material(color=(0.012, 0.16, 0.13), rough=0.3, metal=0.55, sheen=0.35, sheen_color=(0.4, 1, 0.8))
    mesh('silk', v.tolist(), f.tolist(), bump(silk, 420, 0.04), smooth=True)
    camera(frm=(0, -0.5, 7), height=2.32)
    light('AREA', (-3.0, 2.2, 1.0), (0, 0, 0.05), 105, (1, 0.95, 0.85), 0.5, 2.6)
    light('AREA', (3.0, 0.6, 0.7), (0, 0, 0.05), 42, (0.35, 0.6, 1), 0.35, 2.6)
    light('AREA', (0.4, 3.6, 0.9), (0, 0, 0), 40, (0.7, 1, 0.9), 2, 0.3)
    light('AREA', (-1.3, 1.9, 6), (0, 0, 0), 420, (0.85, 1, 0.95), 1.6, 3)


def island_city(name):
    """A city on an island at night, from the air. The island is the digit."""
    s = reset(samples=90, exposure=0.4, look='AgX - High Contrast', world=(0.0015, 0.003, 0.008))
    r = random.Random(7)
    base = digit(name, 'Anton', material(color=(0.05, 0.05, 0.055), rough=0.7), w=1.08, h=2.18, depth=0.03, bevel=0, stretch=1.7)
    hit = inside(base)
    sea = bump(material(color=(0.002, 0.006, 0.013), rough=0.09, ior=1.33), 26, 0.35, 5, 0.02, (1, 1.6, 1))
    mesh('sea', [(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [(0, 1, 2, 3)], sea)
    walls = [windows((0.12, 0.14, 0.2), 0.55, 3.4), windows((0.17, 0.15, 0.15), 0.65, 3.0), windows((0.08, 0.1, 0.15), 0.5, 4.2)]
    street = material(color=(0.08, 0.05, 0.03), emit=(1, 0.36, 0.06), strength=0.32)
    digit(name, 'Anton', street, w=1.02, h=2.12, depth=0.002, bevel=0, stretch=1.7, at=(0, 0, 0.031))
    lots, step, tops, lamps = [[], [], []], 0.074, [], []
    for j in range(-17, 18):
        for i in range(-10, 11):
            x, y = i * step, j * step
            half = step * 0.5
            if not all(hit(x + a * half * 0.95, y + b * half * 0.95) for a, b in ((0, 0), (1, 1), (-1, 1), (1, -1), (-1, -1))):
                continue
            if r.random() < 0.05: continue
            deep = sum(hit(x + math.cos(a) * 0.12, y + math.sin(a) * 0.12) for a in [k * 0.785 for k in range(8)]) / 8
            hgt = 0.04 + deep ** 3 * (0.05 + 0.20 * r.random() ** 2)
            w1, w2 = half * r.uniform(0.6, 0.84), half * r.uniform(0.6, 0.84)
            lots[r.randrange(3)].append((x, y, 0.03 + hgt / 2, w1, w2, hgt / 2, 0))
            if hgt > 0.13:
                lots[0].append((x, y, 0.03 + hgt + 0.012, w1 * 0.55, w2 * 0.55, 0.014, 0))
                if r.random() < 0.6: tops.append((x, y, 0.03 + hgt + 0.036, 0.0035, 0.0035, 0.004, 0))
    for k, l in enumerate(lots):
        if l: boxes(f'town{k}', l, walls[k])
    if tops: boxes('beacons', tops, material(emit=(1, 0.04, 0.02), strength=60))
    for j in range(-110, 111):
        for i in range(-62, 63):
            x, y = i * 0.0125, j * 0.0125
            if hit(x, y) and (i + j) % 3 == 0 and not all(hit(x + a * 0.014, y + b * 0.014) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                lamps.append((x, y, 0.045, 0.0032, 0.0032, 0.0032, 0))
    if lamps: boxes('shore', lamps, material(emit=(1, 0.6, 0.22), strength=42))
    boats = [(r.uniform(-0.66, 0.66), r.uniform(-1.15, 1.15)) for _ in range(16)]
    boats = [(x, y) for x, y in boats if not any(hit(x + a, y + b) for a in (-0.09, 0, 0.09) for b in (-0.09, 0, 0.09))]
    if boats: boxes('boats', [(x, y, 0.012, 0.004, 0.007, 0.006, x * 9) for x, y in boats], material(emit=(0.8, 0.95, 1), strength=26))
    light('AREA', (-3, 5, 5), (0, 0, 0), 300, (0.12, 0.26, 0.9), 5)
    camera(at=(0, 0, 0), frm=(0, -3.5, 5.4), height=2.34)


def windows(color, share, bright):
    m = material(color=color, rough=0.5)
    t, n, l, b = nodes(m)
    geo, sep, sepn = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Position'], sep.inputs[0]); l.new(geo.outputs['Normal'], sepn.inputs[0])
    def f(op, a, b=None):
        k = n.new('ShaderNodeMath'); k.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if hasattr(v, 'links'): l.new(v, k.inputs[i])
            else: k.inputs[i].default_value = v
        return k.outputs[0]
    along, up = f('ADD', f('MULTIPLY', sep.outputs[0], 88.0), f('MULTIPLY', sep.outputs[1], 88.0)), f('MULTIPLY', sep.outputs[2], 62.0)
    cell, wn, ramp = n.new('ShaderNodeCombineXYZ'), n.new('ShaderNodeTexWhiteNoise'), n.new('ShaderNodeValToRGB')
    l.new(f('FLOOR', along), cell.inputs[0]); l.new(f('FLOOR', up), cell.inputs[1]); l.new(cell.outputs[0], wn.inputs['Vector'])
    pane = f('MULTIPLY', f('GREATER_THAN', f('FRACT', along), 0.3), f('GREATER_THAN', f('FRACT', up), 0.35))
    side = f('LESS_THAN', f('ABSOLUTE', sepn.outputs[2]), 0.5)
    e = ramp.color_ramp.elements
    e[0].color, e[1].color = (1, 0.45, 0.12, 1), (0.7, 0.88, 1, 1)
    e.new(0.7).color = (1, 0.66, 0.3, 1)
    l.new(wn.outputs['Color'], ramp.inputs[0]); l.new(ramp.outputs[0], b.inputs['Emission Color'])
    l.new(f('MULTIPLY', f('MULTIPLY', f('MULTIPLY', f('LESS_THAN', wn.outputs['Value'], share), pane), side), bright), b.inputs['Emission Strength'])
    return m


def shadow_sculpture(name):
    """A heap of odds and ends that hangs in the light, and throws the digit on the wall"""
    reset(samples=128, exposure=0.5, look='AgX - High Contrast')
    r = random.Random(12)
    # The wall is z = 0. The light is in front, low and to the left; the things hang between them.
    lamp = Vector((-0.12, -2.3, 4.0))
    wall = bump(material(color=(0.62, 0.52, 0.42), rough=0.9), 14, 0.25, 8, 0.02)
    mesh('wall', [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [(0, 1, 2, 3)], wall)
    m = digit(name, 'SairaStencilOne', material(), w=1.0, h=1.36, depth=0.01, bevel=0, stretch=1.9, at=(0, 0.33, 0))
    hit = inside(m)
    if m: bpy.data.objects.remove(m)
    mats = [material(color=(0.75, 0.30, 0.09), rough=0.4, coat=1), material(color=(0.55, 0.36, 0.08), rough=0.45), material(color=(0.45, 0.03, 0.03), rough=0.35, coat=1), material(color=(0.32, 0.17, 0.08), rough=0.6), material(color=(0.7, 0.66, 0.58), rough=0.5), material(color=(0.02, 0.12, 0.17), rough=0.35, coat=1)]
    items = {k: [] for k in range(len(mats))}
    # Each bit of the digit is covered by something somewhere on its ray to the lamp
    g = 0.015
    left = {(i, j) for i in range(-42, 43) for j in range(-40, 90) if hit(i * g, j * g)}
    while left:
        i, j = r.choice(sorted(left))
        x, y = i * g, j * g
        a = b = 0          # As large a box as fits in the digit
        long = r.random() < 0.6
        limit = r.choice(((1, 13), (13, 1), (3, 8), (8, 3))) if long else (6, 6)
        grow = True
        while grow:
            grow = False
            if a < limit[0] and all((i + s * (a + 1), j + t) in ALL(hit, g) for s in (-1, 1) for t in range(-b, b + 1)): a += 1; grow = True
            if b < limit[1] and all((i + t, j + s * (b + 1)) in ALL(hit, g) for s in (-1, 1) for t in range(-a, a + 1)): b += 1; grow = True
        for u in range(-a, a + 1):
            for v in range(-b, b + 1): left.discard((i + u, j + v))
        k = r.uniform(0.40, 0.56)       # How far towards the lamp
        p = Vector((x, y, 0)).lerp(lamp, k)
        hw, hh = (a + 0.55) * g * (1 - k), (b + 0.55) * g * (1 - k)
        q = r.randrange(len(mats))
        if a == b and a > 0 and r.random() < 0.7:
            ball(tuple(p), hw * 1.05, mats[q])
        else:
            items[q].append((*p, hw, hh, min(hw, hh) * r.uniform(0.5, 1.4), 0))
    for q, l in items.items():
        if l:
            o = boxes('bits', l, mats[q]); k = o.modifiers.new('b', 'BEVEL'); k.width, k.segments = 0.003, 2
    sp = light('SPOT', lamp, (0, 0.36, 0), 420, (1, 0.74, 0.44), 0.004, spot=27, blend=0.7)
    light('AREA', (3, 1, 3.5), (0, -0.4, 1.4), 5, (0.35, 0.5, 1), 1.5)
    camera(at=(0, 0, 0), frm=(0.5, 0.4, 9), height=2.42)


def one_bit(name):
    """A tall block in low light, in grey: faces2d.py turns it into dots"""
    reset(samples=64, look='AgX - High Contrast', exposure=0.3)
    white, black = material(color=(0.85, 0.85, 0.85), rough=0.8), material(color=(0.018, 0.018, 0.018), rough=0.6)
    digit(name, 'RubikMonoOne', white, w=0.98, h=1.62, depth=0.75, bevel=0.012, steps=2, stretch=1.7)
    mesh('floor', [(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [(0, 1, 2, 3)], black)
    for k in range(-9, 10):        # A floor of tiles
        boxes('joint', [(k * 0.25, 0, 0.001, 0.006, 4, 0.002, 0), (0, k * 0.25, 0.001, 4, 0.006, 0.002, 0)], white)
    light('SPOT', (-4.5, 3.0, 4.2), (0, 0, 0.3), 2600, size=0.05, spot=34, blend=0.8)
    light('AREA', (3, -4, 2.0), (0, 0, 0.3), 5, size=2)
    camera(at=(0.03, -0.12, 0.3), frm=(1.9, -3.1, 6.3), height=2.42)


def xray_luggage(name):
    """A suitcase in the scanner. What's in it is made of tubes and shells, and the digit is packed on top."""
    s = reset(samples=48, look='None', bounces=4, exposure=0)
    s.view_settings.view_transform = 'Standard'
    s.cycles.transparent_max_bounces = 96
    r = random.Random(31)
    def ray(color, edge, body):
        """Adds light where there's more of it to go through: at its edges"""
        m = bpy.data.materials.new('x'); m.use_nodes = True
        t = m.node_tree; n, l = t.nodes, t.links
        n.clear()
        out, add, tr, em, lw, mr = n.new('ShaderNodeOutputMaterial'), n.new('ShaderNodeAddShader'), n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeEmission'), n.new('ShaderNodeLayerWeight'), n.new('ShaderNodeMath')
        lw.inputs['Blend'].default_value = 0.35
        mr.operation, mr.inputs[1].default_value, mr.inputs[2].default_value = 'MULTIPLY_ADD', edge, body
        em.inputs[0].default_value = (*color, 1)
        l.new(lw.outputs['Facing'], mr.inputs[0]); l.new(mr.outputs[0], em.inputs[1]); l.new(em.outputs[0], add.inputs[0]); l.new(tr.outputs[0], add.inputs[1]); l.new(add.outputs[0], out.inputs[0])
        return m
    organic, green, metal, steel = ray((1, 0.33, 0.04), 0.12, 0.012), ray((0.12, 0.85, 0.30), 0.18, 0.02), ray((0.06, 0.34, 1), 0.5, 0.045), ray((0.35, 0.70, 1), 0.8, 0.10)
    hot = ray((0.70, 0.92, 1), 0.95, 0.085)
    def rr(cx, cy, a, b, rad, z, n=8):
        return [(cx + sx * (a - rad) + math.cos(t) * rad, cy + sy * (b - rad) + math.sin(t) * rad, z) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in [(t0 + k / n) * math.pi / 2 for k in range(n + 1)]]
    # The case: shell, zip, wheels, handle
    for z in (-0.3, 0.3): tube(rr(0, -0.03, 0.60, 1.0, 0.13, z), 0.014, metal, True)
    tube(rr(0, -0.03, 0.575, 0.975, 0.12, 0), 0.006, organic, True)
    boxes('zip', [(x, y, 0, 0.0045, 0.0045, 0.006, 0) for x, y, _ in [p for a, b in zip(rr(0, -0.03, 0.60, 1.0, 0.13, 0), rr(0, -0.03, 0.60, 1.0, 0.13, 0)[1:] + rr(0, -0.03, 0.60, 1.0, 0.13, 0)[:1]) for p in [tuple(Vector(a).lerp(Vector(b), k / max(1, int((Vector(a) - Vector(b)).length / 0.022)))) for k in range(max(1, int((Vector(a) - Vector(b)).length / 0.022)))]]], steel)
    for x in (-0.25, 0.25): tube([(x, -0.95, -0.28), (x, 1.10, -0.28)], 0.012, metal)
    tube([(-0.25, 1.1, -0.28), (-0.2, 1.14, -0.28), (0.2, 1.14, -0.28), (0.25, 1.1, -0.28)], 0.022, metal)
    for x in (-0.44, 0.44): cylinder((x, -1.09, -0.1), 0.06, 0.05, steel, (0, math.pi / 2, 0)); cylinder((x, -1.09, -0.1), 0.02, 0.09, metal, (0, math.pi / 2, 0))
    # Clothes: rolls and folded edges
    for k in range(7):
        y = -0.85 + k * 0.27
        pts = [(x * 0.1, y + 0.05 * math.sin(x * 0.9 + k), -0.15 + 0.03 * math.cos(x + k)) for x in range(-5, 6)]
        for q in range(3): tube([(a, b + q * 0.022, c) for a, b, c in pts], 0.05 - q * 0.012, organic)
    # A camera, an alarm clock, a bottle, keys, headphones, a pen, a charger with its cable
    boxes('camera', [(-0.34, 0.66, 0, 0.17, 0.12, 0.06, 0.12), (-0.34, 0.66, 0, 0.155, 0.105, 0.045, 0.12)], metal)
    for q in (0.092, 0.074, 0.05, 0.022): cylinder((-0.33, 0.65, 0.06), q, 0.1, metal)
    c = (0.34, 0.02, 0)
    tube([(c[0] + math.cos(a) * 0.14, c[1] + math.sin(a) * 0.14, 0) for a in [k * math.tau / 40 for k in range(40)]], 0.016, metal, True)
    for x in (-0.09, 0.09): ball((c[0] + x, c[1] + 0.17, 0), 0.055, metal, (1, 0.8, 0.8))
    gear((c[0] - 0.03, c[1] - 0.03, 0.02), 0.07, 22, metal, 0.01); gear((c[0] + 0.05, c[1] + 0.04, 0), 0.05, 16, metal, 0.01, 4)
    tube([(c[0], c[1], 0.03), (c[0] + 0.06, c[1] + 0.07, 0.03)], 0.005, steel); tube([(c[0], c[1], 0.03), (c[0] - 0.02, c[1] + 0.1, 0.03)], 0.005, steel)
    for q in (1.0, 0.88): cylinder((-0.40, -0.42, 0), 0.085 * q, 0.42, green, (math.pi / 2, 0, 0.12)); cylinder((-0.427, -0.17, 0), 0.032 * q, 0.12, green, (math.pi / 2, 0, 0.12))
    for a in (0.3, 0.8, 1.4):
        x, y = 0.36 + math.cos(a) * 0.14, -0.62 + math.sin(a) * 0.14
        tube([(0.36, -0.62, a * 0.03), (x, y, a * 0.03)], 0.007, steel); tube([(0.33 + math.cos(k) * 0.03, -0.65 + math.sin(k) * 0.03, a * 0.03) for k in [j * 0.6 for j in range(11)]], 0.006, steel, True)
        boxes('bit', [(x - 0.012, y + 0.01, a * 0.03, 0.012, 0.006, 0.004, a)], steel)
    tube([(0.12 + math.cos(k * 0.33) * (0.05 + k * 0.0016), 0.74 + math.sin(k * 0.33) * (0.05 + k * 0.0016), k * 0.001) for k in range(70)], 0.0065, metal)
    boxes('plug', [(0.42, 0.72, 0, 0.055, 0.075, 0.04, 0.3), (0.40, 0.72, 0.02, 0.035, 0.02, 0.02, 0.3), (0.43, 0.69, 0.0, 0.02, 0.04, 0.02, 0.3)], metal)
    tube([(-0.12, -0.86, 0.03), (0.2, -0.8, 0.03)], 0.012, organic); tube([(-0.12, -0.86, 0.03), (0.2, -0.8, 0.03)], 0.004, metal)
    # The digit: hollow and heavy, with bolts
    o = digit(name, 'BlackOpsOne', hot, w=0.88, h=1.56, depth=0.12, bevel=0.03, steps=6, stretch=1.7, at=(0, -0.03, 0.2))
    if o:
        q = digit(name, 'BlackOpsOne', steel, w=0.88, h=1.56, depth=0.05, bevel=0.0, steps=3, stretch=1.7, at=(0, -0.03, 0.23))
        w = q.modifiers.new('w', 'WIREFRAME'); w.thickness = 0.02
        hit = inside(o); put = []
        for _ in range(3000):
            x, y = r.uniform(-0.5, 0.5), r.uniform(-0.85, 0.8)
            if len(put) < 9 and all(math.dist((x, y), p) > 0.24 for p in put) and all(hit(x + math.cos(a) * 0.055, y + math.sin(a) * 0.055) for a in [k * 0.785 for k in range(8)]): put.append((x, y))
        for x, y in put:
            cylinder((x, y, 0.26), 0.032, 0.2, metal, verts=6); cylinder((x, y, 0.26), 0.015, 0.3, metal)
    camera(at=(0, 0, 0), frm=(0.2, 0.15, 9), height=2.42)


# The digits of the house: rooms on a grid of 3 x 5
ROOMS = {'0': 'xxx x.x x.x x.x xxx', '1': '.x. xx. .x. .x. xxx', '2': 'xxx ..x xxx x.. xxx', '3': 'xxx ..x xxx ..x xxx', '4': 'x.x x.x xxx ..x ..x', '5': 'xxx x.. xxx ..x xxx', '6': 'xxx x.. xxx x.x xxx',
         '7': 'xxx ..x ..x ..x ..x', '8': 'xxx x.x xxx x.x xxx', '9': 'xxx x.x xxx ..x xxx', 'colon': '... .x. ... .x. ...', 'space': '... ... ... ... ...', 'am': '.x. x.x xxx x.x x.x', 'pm': 'xx. x.x xx. x.. x..'}


def cutaway_house(name):
    """A house at night with its front off. Its rooms are the digit."""
    s = reset(samples=110, exposure=0.55, look='AgX - Medium High Contrast', world=(0.002, 0.004, 0.012), bounces=6)
    r = random.Random('house' + name)
    A, B, D = 0.37, 0.385, 0.34        # A room: wide, high, deep
    rows = ROOMS[name].split()
    is_room = lambda i, j: 0 <= i < 3 and 0 <= j < 5 and rows[j][i] == 'x'
    outer = material(color=(0.05, 0.055, 0.07), rough=0.8)
    wood, white, dark = material(color=(0.32, 0.15, 0.06), rough=0.45), material(color=(0.75, 0.72, 0.66), rough=0.6), material(color=(0.02, 0.022, 0.03), rough=0.5)
    papers = [material(color=c, rough=0.8) for c in ((0.55, 0.12, 0.06), (0.05, 0.28, 0.30), (0.62, 0.36, 0.08), (0.10, 0.14, 0.38), (0.42, 0.08, 0.18), (0.20, 0.32, 0.12), (0.55, 0.42, 0.28))]
    cloth = [material(color=c, rough=0.9, sheen=0.5) for c in ((0.6, 0.05, 0.04), (0.04, 0.25, 0.4), (0.65, 0.4, 0.05), (0.35, 0.1, 0.35), (0.1, 0.35, 0.2))]
    leaf, brass, bulb = material(color=(0.03, 0.22, 0.04), rough=0.5), material(color=(0.8, 0.5, 0.15), metal=1, rough=0.3), material(emit=(1, 0.62, 0.26), strength=22)
    books = [material(color=c, rough=0.7) for c in ((0.5, 0.05, 0.05), (0.05, 0.12, 0.35), (0.55, 0.4, 0.1), (0.08, 0.25, 0.12), (0.6, 0.55, 0.45))]
    T = 0.017
    kinds = ['bed', 'sofa', 'books', 'table', 'bath', 'plants', 'desk', 'stairs', 'kitchen']
    r.shuffle(kinds); last = 0
    for j in range(5):
        for i in range(3):
            if not is_room(i, j): continue
            x, y = (i - 1) * A, (2 - j) * B
            L, R, F, C = x - A / 2, x + A / 2, y - B / 2, y + B / 2
            q = (i * 3 + j * 5 + r.randrange(2)) % len(papers)
            boxes('back', [(x, y, -D - T / 2, A / 2 + T / 2, B / 2 + T / 2, T / 2, 0)], papers[q])
            sides = [(L, y, -D / 2, T / 2, B / 2 + T / 2, D / 2, 0), (R, y, -D / 2, T / 2, B / 2 + T / 2, D / 2, 0), (x, C, -D / 2, A / 2 + T / 2, T / 2, D / 2, 0)]
            boxes('walls', sides, white)
            boxes('floor', [(x, F, -D / 2, A / 2 + T / 2, T / 2, D / 2 + 0.004, 0)], wood)
            f = F + T / 2
            kind = kinds[last % len(kinds)]; last += 1
            flip = r.choice((-1, 1))
            bx = lambda px, h0, h1, w, z0, z1, m: boxes('b', [(x + flip * px, f + (h0 + h1) / 2, (z0 + z1) / 2, w / 2, (h1 - h0) / 2, abs(z1 - z0) / 2, 0)], m)
            c1 = r.choice(cloth)
            if kind == 'bed':
                bx(-0.02, 0.02, 0.055, 0.27, -0.28, -0.08, wood); bx(0.02, 0.055, 0.09, 0.19, -0.285, -0.075, c1); bx(-0.115, 0.055, 0.105, 0.06, -0.26, -0.1, white); bx(-0.155, 0.0, 0.14, 0.012, -0.29, -0.07, wood)
            elif kind == 'sofa':
                bx(0, 0.02, 0.07, 0.25, -0.28, -0.14, c1); bx(0, 0.07, 0.14, 0.25, -0.3, -0.25, c1); bx(-0.125, 0.02, 0.1, 0.03, -0.29, -0.13, c1); bx(0.125, 0.02, 0.1, 0.03, -0.29, -0.13, c1); bx(0, 0.18, 0.28, 0.13, -D, -D + 0.012, brass); bx(0, 0.188, 0.272, 0.115, -D, -D + 0.015, r.choice(cloth))
            elif kind == 'books':
                for h in range(4):
                    bx(-0.04, h * 0.075, h * 0.075 + 0.008, 0.25, -D, -D + 0.09, wood)
                    px = -0.155
                    while px < 0.07:
                        w = r.uniform(0.012, 0.024); bx(px, h * 0.075 + 0.008, h * 0.075 + r.uniform(0.045, 0.064), w * 0.9, -D, -D + 0.08, r.choice(books)); px += w
                bx(0.12, 0.0, 0.06, 0.08, -0.18, -0.08, c1)
            elif kind == 'table':
                bx(0, 0.10, 0.112, 0.2, -0.24, -0.09, wood); bx(0, 0, 0.1, 0.018, -0.18, -0.15, wood)
                for k in (-1, 1): bx(k * 0.13, 0.05, 0.062, 0.055, -0.2, -0.13, c1); bx(k * 0.155, 0.0, 0.15, 0.01, -0.2, -0.13, wood)
                ball((x, f + 0.128, -0.16), 0.02, r.choice(cloth))
            elif kind == 'bath':
                bx(0, 0.02, 0.085, 0.25, -0.26, -0.1, white); bx(0, 0.075, 0.09, 0.22, -0.24, -0.12, material(color=(0.2, 0.5, 0.6), rough=0.1)); tube([(x + flip * 0.10, f + 0.08, -0.26), (x + flip * 0.10, f + 0.22, -0.27), (x + flip * 0.06, f + 0.24, -0.25)], 0.006, brass); ball((x - flip * 0.05, f + 0.1, -0.18), 0.022, material(color=(0.9, 0.6, 0.02), rough=0.3))
            elif kind == 'plants':
                for k in range(3):
                    px, h = (k - 1) * 0.11, r.uniform(0.06, 0.13)
                    cylinder((x + px, f + 0.03, -0.18 + 0.05 * (k % 2)), 0.026, 0.06, r.choice(cloth), (math.pi / 2, 0, 0))
                    for g in range(9): ball((x + px + r.uniform(-0.035, 0.035), f + 0.07 + r.random() * h, -0.18 + r.uniform(-0.03, 0.03)), r.uniform(0.014, 0.028), leaf, sub=2)
            elif kind == 'desk':
                bx(0, 0.10, 0.112, 0.26, -0.3, -0.16, wood); bx(-0.11, 0, 0.1, 0.03, -0.3, -0.17, wood); bx(0.11, 0, 0.1, 0.03, -0.3, -0.17, wood)
                bx(0, 0.125, 0.205, 0.12, -0.28, -0.27, dark); bx(0, 0.132, 0.198, 0.108, -0.271, -0.268, material(emit=(0.25, 0.6, 1), strength=3)); bx(0.03, 0.0, 0.07, 0.06, -0.12, -0.06, c1)
            elif kind == 'stairs':
                for h in range(9): bx(-0.15 + h * 0.034, h * 0.037, h * 0.037 + 0.012, 0.036, -0.32, -0.18, wood)
                tube([(x + flip * -0.15, f + 0.09, -0.18), (x + flip * 0.13, f + 0.36, -0.18)], 0.005, brass)
            else:
                bx(0, 0, 0.11, 0.3, -D, -0.22, white); bx(0, 0.11, 0.12, 0.31, -D, -0.21, wood); bx(0, 0.2, 0.29, 0.3, -D, -0.26, c1)
                for k in (-1, 0, 1): bx(k * 0.09, 0.12, 0.15, 0.03, -0.29, -0.26, r.choice(books))
            tube([(x, C - T, -0.15), (x, C - 0.055, -0.15)], 0.0025, dark)
            ball((x, C - 0.066, -0.15), 0.014, bulb, sub=3)
            light('POINT', (x, C - 0.09, -0.12), power=r.uniform(1.0, 1.7), color=(1, r.uniform(0.52, 0.68), r.uniform(0.22, 0.36)), size=0.03)
            if not is_room(i, j - 1):       # A roof, sometimes a chimney
                boxes('roof', [(x, C + 0.018, -D / 2, A / 2 + 0.03, 0.014, D / 2 + 0.03, 0)], outer)
                if r.random() < 0.4: boxes('chimney', [(x + flip * 0.1, C + 0.055, -0.2, 0.022, 0.035, 0.022, 0)], outer)
    # The night: stars, a moon, hills
    star = material(emit=(0.8, 0.88, 1), strength=7)
    boxes('stars', [(r.uniform(-1.1, 1.1), r.uniform(-0.6, 1.7), -2.2, q, q, q, 0.7) for q in [r.uniform(0.002, 0.005) for _ in range(120)]], star)
    if name in ('space', 'colon', '1', '7'): cylinder((0.62 if name != '7' else -0.66, 1.18, -2.1), 0.13, 0.01, material(emit=(1, 0.93, 0.75), strength=2.2))
    ground = material(color=(0.012, 0.03, 0.022), rough=0.95)
    ball((0, -3.12, -0.6), 2.0, ground, (1.6, 1, 0.7), sub=5)
    light('AREA', (-3, 3, 3), (0, 0, 0), 26, (0.25, 0.4, 1), 3)
    camera(at=(0, 0, -0.1), frm=(0.75, 0.55, 6.5), height=2.42)


_all = {}
def ALL(hit, g):
    if _all.get('h') is not hit:
        _all['h'], _all['s'] = hit, {(i, j) for i in range(-42, 43) for j in range(-40, 90) if hit(i * g, j * g)}
    return _all['s']


FACES = {f.__name__: f for f in (lit_glass, island_city, watch_movement, draped_silk, shadow_sculpture, one_bit, xray_luggage, cutaway_house)}
NAMES = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'colon', 'space', 'am', 'pm']
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    OUT = os.path.abspath(a[1])
    os.makedirs(OUT, exist_ok=True)
    for name in a[2:] or NAMES:
        t = time.time()
        FACES[a[0]](name)
        t1 = time.time()
        render(os.path.abspath(os.path.join(a[1], name + '.png')))
        print(f'FACE {a[0]} {name}: scene {t1 - t:.1f} s, picture {time.time() - t1:.1f} s', flush=True)
