"""Things to build and decorate with, for series.py. Each comes about 1 unit large, around 0, its front to the viewer.

Words: 'e:black_cat' a motif (Fluent emoji, made solid), 'p:rubber_duck_toy' a scanned model (Poly Haven),
'k:coffin' a KayKit model, 'x:bone:gold' one that's made here. A material after it paints all of it.
"""
import glob, math, os, random
import numpy as np
from fk3d import *
from mats import mat, h as hexcolor

ASSETS = os.path.join(os.path.dirname(FONTS), 'assets')
UP = Matrix.Rotation(math.radians(-90), 4, 'X')        # From z up to y up
_svg = {}
round_ = [5]     # Into how many pieces a curve of a motif goes: more for one that fills a display


def _motifs():
    if not _svg:
        root = os.path.join(ASSETS, 'fluent', 'assets')
        for f in sorted(glob.glob(os.path.join(root, '**', '*.svg'), recursive=True)):
            _svg.setdefault(os.path.relpath(f, root).replace('\\', '/').split('/')[0].lower(), f)
    return _svg


def emoji(word):
    if word not in _motifs():
        raise KeyError(f'no motif called "{word}"; near: ' + ', '.join(k for k in _svg if any(w in k for w in word.split()))[:300])
    have = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=_svg[word])
    new, out = [o for o in bpy.data.objects if o not in have], []
    for o in new:
        o.data.dimensions, o.data.fill_mode, o.data.resolution_u = '2D', 'BOTH', round_[0]
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for i, o in enumerate(new):
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        if len(me.polygons):
            me.transform(o.matrix_world)
            out.append((i, me, o.data.materials[0] if o.data.materials else None))
    lo = [min(v.co[k] for _, m, _ in out for v in m.vertices) for k in (0, 1)]
    hi = [max(v.co[k] for _, m, _ in out for v in m.vertices) for k in (0, 1)]
    size = max(hi[0] - lo[0], hi[1] - lo[1])
    whole, slots, d = bmesh.new(), {}, bpy.data.meshes.new(word)
    for i, me, m in out:
        bm = bmesh.new(); bm.from_mesh(me)
        for v in bm.verts:
            v.co = Vector(((v.co.x - (lo[0] + hi[0]) / 2) / size, (v.co.y - (lo[1] + hi[1]) / 2) / size, 0))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
        r = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
        bmesh.ops.translate(bm, vec=(0, 0, 0.16 + 0.022 * i), verts=[g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        c = tuple(m.diffuse_color[:3]) if m else (0.8, 0.8, 0.8)
        if c not in slots:
            slots[c] = len(slots)
            d.materials.append(material(word, c, rough=0.28, coat=0.5))
        for f in bm.faces: f.material_index = slots[c]
        t = bpy.data.meshes.new('t'); bm.to_mesh(t); bm.free()
        whole.from_mesh(t)
    whole.to_mesh(d); whole.free()
    for o in new: bpy.data.objects.remove(o)
    o = bpy.data.objects.new(word, d)
    b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments, b.limit_method, b.angle_limit = 0.022, 3, 'ANGLE', math.radians(60)
    smooth(o, 50)
    return o


def model(path):
    have = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in have]
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bm, d = bmesh.new(), bpy.data.meshes.new('model')
    for o in new:
        if o.type != 'MESH': continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(o.matrix_world)
        n = len(d.materials)
        for s in o.material_slots: d.materials.append(s.material)
        for p in me.polygons: p.material_index += n
        bm.from_mesh(me)
    bm.to_mesh(d); bm.free()
    for o in new: bpy.data.objects.remove(o)
    d.transform(UP)
    co = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    lo, hi = co.min(0), co.max(0)
    d.transform(Matrix.Scale(1 / float(max(hi - lo)), 4) @ Matrix.Translation([-float(v) for v in (lo + hi) / 2]))
    d.polygons.foreach_set('use_smooth', [True] * len(d.polygons))
    d.set_sharp_from_angle(angle=math.radians(50))
    return bpy.data.objects.new('model', d)


def melted(parts, voxel=0.03, times=8, m=None):
    """One soft shape out of balls (x, y, z, r) and rods (two of those)"""
    bm = bmesh.new()
    for p in parts:
        if not hasattr(p[0], '__len__'):
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=p[3], matrix=Matrix.Translation(p[:3]))
        else:
            a, b = Vector(p[0][:3]), Vector(p[1][:3])
            q = (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=p[0][3], radius2=p[1][3], depth=(b - a).length, matrix=Matrix.Translation((a + b) / 2) @ q)
            for e in p: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=e[3], matrix=Matrix.Translation(e[:3]))
    d = bpy.data.meshes.new('melted'); bm.to_mesh(d); bm.free()
    o = link(bpy.data.objects.new('melted', d))
    remesh(o, voxel, times)
    if m: paint(o, m)
    return o


def paint(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
    o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
    return o


def torus(R, q, m, seg=40, ring=14):
    v = [((R + q * math.cos(b)) * math.cos(a), (R + q * math.cos(b)) * math.sin(a), q * math.sin(b)) for a in [i * math.tau / seg for i in range(seg)] for b in [j * math.tau / ring for j in range(ring)]]
    f = [(i * ring + j, ((i + 1) % seg) * ring + j, ((i + 1) % seg) * ring + (j + 1) % ring, i * ring + (j + 1) % ring) for i in range(seg) for j in range(ring)]
    return mesh('torus', v, f, m, True)


def join(parts):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    bm, d = bmesh.new(), bpy.data.meshes.new('join')
    for o in parts:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
        n = len(d.materials)
        for s in o.data.materials: d.materials.append(s)
        for p in me.polygons: p.material_index += n
        bm.from_mesh(me)
    bm.to_mesh(d); bm.free()
    for o in parts: bpy.data.objects.remove(o)
    return link(bpy.data.objects.new('join', d))


def cut(o, q, op='DIFFERENCE', solver='EXACT'):
    b = o.modifiers.new('b', 'BOOLEAN'); b.operation, b.object = op, q
    try: b.solver = solver
    except TypeError: b.solver = 'FLOAT'      # What FAST is called from Blender 5 on
    apply(o); bpy.data.objects.remove(q)
    return o


# ---- Made here ----

def x_bone(m, r):
    return melted([((-0.36, 0, 0, 0.075), (0.36, 0, 0, 0.085)), (-0.40, 0.085, 0, 0.115), (-0.40, -0.085, 0, 0.105), (0.40, 0.09, 0, 0.12), (0.40, -0.085, 0, 0.11)], 0.024, 7, m)


def x_skull(m, r):
    o = melted([(0, 0.13, 0, 0.36), (0, 0.06, 0.08, 0.33), (-0.17, -0.1, 0.17, 0.13), (0.17, -0.1, 0.17, 0.13), ((-0.12, -0.3, 0.16, 0.10), (0.12, -0.3, 0.16, 0.10)),
                ((-0.16, -0.12, 0.08, 0.12), (-0.10, -0.32, 0.12, 0.08)), ((0.16, -0.12, 0.08, 0.12), (0.10, -0.32, 0.12, 0.08))], 0.028, 6, m)
    cut(o, melted([(-0.145, 0.0, 0.36, 0.105), (0.145, 0.0, 0.36, 0.105), ((0, -0.12, 0.38, 0.035), (0, -0.17, 0.38, 0.055))], 0.02, 3))
    paint(o, m); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    dark = material(color=(0.004, 0.003, 0.003), rough=0.9)
    parts = [o, boxes('teeth', [(x * 0.052, y, 0.265 - abs(x) * 0.012, 0.020, 0.036, 0.02, 0) for x in (-2, -1, 0, 1, 2) for y in (-0.285, -0.365)], m), boxes('gap', [(0, -0.325, 0.255, 0.135, 0.012, 0.016, 0)], dark)]
    return join(parts + [ball((x, 0.0, 0.27), 0.092, dark, sub=3) for x in (-0.145, 0.145)])


def x_box(m, r):
    o = boxes('box', [(0, 0, 0, .42, .42, .42, 0)], m)
    k = o.modifiers.new('b', 'BEVEL'); k.width, k.segments = 0.05, 3
    apply(o); smooth(o)
    return o


def x_nut(m, r):
    o = cut(cylinder((0, 0, 0), 0.5, 0.34, m, verts=6), cylinder((0, 0, 0), 0.26, 1, m, verts=24))
    k = o.modifiers.new('v', 'BEVEL'); k.width, k.segments, k.limit_method = 0.03, 2, 'ANGLE'
    apply(o); smooth(o)
    return o


def x_star(m, r):
    v = [(math.sin(k * math.pi / 5) * (0.5 if k % 2 == 0 else 0.23), math.cos(k * math.pi / 5) * (0.5 if k % 2 == 0 else 0.23), 0) for k in range(10)]
    return mesh('star', v + [(0, 0, 0.17), (0, 0, -0.17)], [((k + 1) % 10, k, 10) for k in range(10)] + [(k, (k + 1) % 10, 11) for k in range(10)], m)


def x_gem(m, r):
    n, v = 8, []
    for q, z, o in ((0.28, 0.22, 0), (0.5, 0.06, 0.5)): v += [(math.cos((k + o) * math.tau / n) * q, math.sin((k + o) * math.tau / n) * q, z) for k in range(n)]
    f = [tuple(range(n))] + [(k, n + k, (k + 1) % n) for k in range(n)] + [(n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)] + [(n + (k + 1) % n, n + k, 2 * n) for k in range(n)]
    return mesh('gem', v + [(0, 0, -0.42)], f, m)


def x_crystal(m, r):
    v, f = [], []
    for k in range(6): a = k * math.tau / 6; v += [(math.cos(a) * 0.17, -0.5, math.sin(a) * 0.17), (math.cos(a) * 0.17, 0.25, math.sin(a) * 0.17)]
    for k in range(6): a, b = 2 * k, 2 * ((k + 1) % 6); f += [(b, a, a + 1, b + 1), (b + 1, a + 1, 12)]
    return mesh('crystal', v + [(0, 0.5, 0)], f, m)


def x_leaf(m, r):
    v = [(0, -0.5, 0)] + [(s * 0.21 * math.sin(math.pi * (k / 6) ** 0.8), -0.5 + k / 6, 0.07 * math.sin(math.pi * k / 6) * abs(s)) for k in range(1, 6) for s in (-1, 0, 1)] + [(0, 0.5, 0)]
    f = [(0, 2, 1), (0, 3, 2)] + [q for k in range(4) for q in ((1 + 3 * k, 2 + 3 * k, 5 + 3 * k, 4 + 3 * k), (2 + 3 * k, 3 + 3 * k, 6 + 3 * k, 5 + 3 * k))] + [(13, 14, 16), (14, 15, 16)]
    return mesh('leaf', v, f, m, True)


def x_flower(m, r):
    parts = []
    for k in range(7):
        a = k * math.tau / 7
        q = ball((math.cos(a) * 0.29, math.sin(a) * 0.29, 0), 0.2, m, (1.15, 0.72, 0.28), sub=3); q.rotation_euler = (0, -0.35, a); parts.append(q)
    return join(parts + [ball((0, 0, 0.03), 0.14, mat('plastic_yellow'), (1, 1, 0.7), sub=3)])


def x_eye(m, r):
    c = r.choice(('2060ff', '20a040', 'c06a10', 'b01010'))
    return join([ball((0, 0, 0), 0.5, mat('porcelain'), sub=4), ball((0, 0, 0.30), 0.27, material(color=hexcolor(c), rough=0.1, coat=1), (1, 1, 0.8), sub=3), ball((0, 0, 0.42), 0.13, mat('onyx'), (1, 1, 0.7), sub=3)])


def x_die(m, r):
    w = mat('onyx') if m.name.startswith(('plastic_white', 'bone', 'porcelain')) else mat('plastic_white')
    p = [x_box(m, r)] + [ball((x, y, 0.42), 0.075, w, (1, 1, .3), sub=2) for x, y in ((-.22, -.22), (.22, .22), (0, 0), (-.22, .22), (.22, -.22))]
    for x, y in ((-.2, -.2), (.2, .2)): p += [ball((0.42, x, y), 0.075, w, (.3, 1, 1), sub=2), ball((x, 0.42, y), 0.075, w, (1, .3, 1), sub=2)]
    return join(p)


def x_gear(m, r):
    import faces3d
    have = set(bpy.data.objects)
    faces3d.gear((0, 0, 0), 0.5, 18, m, 0.12, 5)
    return join([o for o in bpy.data.objects if o not in have])


X = {'bone': x_bone, 'skull': x_skull, 'box': x_box, 'nut': x_nut, 'star': x_star, 'gem': x_gem, 'crystal': x_crystal, 'leaf': x_leaf, 'flower': x_flower, 'eye': x_eye, 'die': x_die, 'gear': x_gear,
     'ball': lambda m, r: ball((0, 0, 0), 0.5, m, sub=4),
     'coin': lambda m, r: join([cylinder((0, 0, 0), 0.5, 0.10, m, bevel=0.02), cylinder((0, 0, 0.012), 0.40, 0.09, m, bevel=0.01)]),
     'pill': lambda m, r: melted([((-0.27, 0, 0, 0.2), (0.27, 0, 0, 0.2))], 0.03, 2, m),
     'bean': lambda m, r: melted([((-0.22, 0, 0, 0.24), (0.0, 0.07, 0, 0.23)), ((0.0, 0.07, 0, 0.23), (0.24, 0, 0, 0.24))], 0.035, 5, m),
     'ring': lambda m, r: torus(0.33, 0.13, m),
     'drop': lambda m, r: melted([(0, -0.15, 0, 0.3), ((0, -0.1, 0, 0.25), (0, 0.42, 0, 0.03))], 0.03, 5, m),
     'heart': lambda m, r: melted([(-0.2, 0.16, 0, 0.24), (0.2, 0.16, 0, 0.24), ((-0.2, 0.1, 0, 0.22), (0, -0.36, 0, 0.09)), ((0.2, 0.1, 0, 0.22), (0, -0.36, 0, 0.09)), (0, 0.02, 0, 0.24)], 0.028, 8, m),
     'tooth': lambda m, r: melted([(-0.14, 0.2, 0, 0.2), (0.14, 0.2, 0, 0.2), ((-0.16, 0.1, 0, 0.16), (-0.18, -0.4, 0, 0.06)), ((0.16, 0.1, 0, 0.16), (0.18, -0.4, 0, 0.06))], 0.028, 5, m),
     'brick': lambda m, r: join([boxes('b', [(0, 0, 0, 0.49, 0.245, 0.15, 0)], m)] + [cylinder((x, y, 0.18), 0.075, 0.07, m, verts=20) for x in (-0.375, -0.125, 0.125, 0.375) for y in (-0.125, 0.125)]),
     'stud': lambda m, r: join([boxes('b', [(0, 0, 0, 0.49, 0.49, 0.3, 0)], m), cylinder((0, 0, 0.36), 0.3, 0.14, m, verts=28)]),
     'log': lambda m, r: join([cylinder((0, 0, 0), 0.16, 1.0, m, (0, math.pi / 2, 0)), cylinder((0, 0, 0), 0.145, 1.01, mat('birch'), (0, math.pi / 2, 0))]),
     'candle': lambda m, r: join([cylinder((0, -0.12, 0), 0.13, 0.7, m, (math.pi / 2, 0, 0), bevel=0.02), melted([(0, 0.32, 0, 0.055), ((0, 0.33, 0, 0.05), (0, 0.46, 0, 0.01))], 0.015, 4, mat('glow_yellow'))]),
     'bulb': lambda m, r: join([melted([(0, -0.08, 0, 0.3), ((0, 0, 0, 0.24), (0, 0.3, 0, 0.13))], 0.03, 5, m), cylinder((0, 0.38, 0), 0.14, 0.2, mat('gunmetal'), (math.pi / 2, 0, 0))])}


def things(words, r):
    out, made = [], bpy.context.scene.collection.objects
    for w in words:
        kind, name, *m = w.split(':')
        if kind == 'x':
            for i, q in enumerate((m[0] if m else 'gold').split('|')): out.append(X[name](mat(q, i), r))
            continue
        if kind == 'e': o = emoji(name.replace('_', ' '))
        elif kind == 'p': o = model(os.path.join(ASSETS, 'polyhaven', name, name + '.gltf'))
        else:
            f = glob.glob(os.path.join(ASSETS, 'kaykit-*', '**', name + '.gl*'), recursive=True)
            if not f: raise KeyError(f'no model called {name}')
            o = model(sorted(f, key=len)[0])
        out.append(link(o))
        if m: paint(o, mat(m[0]))
    for o in out:       # Modifiers once, not for each copy; and out of the picture
        if o.modifiers: apply(o)
        bpy.context.view_layer.update()
        if any(abs(v) > 1e-6 for v in (*o.location, *o.rotation_euler)) or tuple(o.scale) != (1, 1, 1):
            o.data = o.data.copy(); o.data.transform(o.matrix_world); o.matrix_world = Matrix()
        made.unlink(o)
    return out


def put(o, at, size, turn=(0, 0, 0)):
    q = link(bpy.data.objects.new('put', o.data))
    q.location, q.scale, q.rotation_euler = at, (size,) * 3, turn
    return q
