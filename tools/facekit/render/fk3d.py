"""Blender side of the rendered faces: scene, camera, materials, digits. See README.md.

The picture is 1.35 x 2.4 units, so 100 pixels to a unit. x is right, y is up in the picture, z comes towards you.
"""
import mathutils.geometry
import math, os, random, sys
import bpy, bmesh
from mathutils import Vector, Matrix, noise

W, H = 1.35, 2.4
FONTS = os.environ.get('FACEKIT_FONTS', os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(bpy.app.binary_path))), 'facekit', 'fonts'))
TEXT = {'colon': ':', 'space': '', 'am': 'A\nM', 'pm': 'P\nM'}


def reset(samples=96, scale=3, look='AgX - Medium High Contrast', world=(0, 0, 0), exposure=0.0, bounces=8):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    c = s.cycles
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = samples, True, 0.03
    c.use_denoising, c.denoiser = True, 'OPENIMAGEDENOISE'
    c.max_bounces, c.transparent_max_bounces, c.transmission_bounces, c.glossy_bounces = bounces, 32, 12, 6
    c.sample_clamp_indirect = 6
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 135 * scale, 240 * scale, 100
    s.render.use_persistent_data = False
    s.render.image_settings.file_format = 'PNG'
    s.view_settings.view_transform = 'Khronos PBR Neutral' if look == 'vivid' else 'AgX'       # Vivid: colours stay what they are
    if look != 'vivid':
        s.view_settings.look = look
    s.view_settings.exposure = exposure
    w = bpy.data.worlds.new('w')
    s.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = (*world, 1)
    return s


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def camera(at=(0, 0, 0), frm=(0, 0, 6), up='Y', ortho=False, height=H, lens=85, focus=None, fstop=2.8):
    d = bpy.data.cameras.new('cam')
    o = link(bpy.data.objects.new('cam', d))
    a, f = Vector(at), Vector(frm)
    z = (f - a).normalized()
    u = Vector((0, 1, 0)) if up == 'Y' else Vector((0, 0, 1))
    x = u.cross(z).normalized()
    y = z.cross(x)
    o.matrix_world = Matrix.Translation(f) @ Matrix((x, y, z)).transposed().to_4x4()
    d.sensor_fit = 'VERTICAL'
    if ortho:
        d.type, d.ortho_scale = 'ORTHO', height
    else:       # What's at `at` is `height` high in the picture
        d.sensor_height = 24
        d.lens = 24 * (f - a).length / height
    if focus is not None:
        d.dof.use_dof, d.dof.focus_distance, d.dof.aperture_fstop = True, (f - Vector(focus)).length, fstop
    bpy.context.scene.camera = o
    return o


def light(kind, at, to=(0, 0, 0), power=50, color=(1, 1, 1), size=0.5, size_y=None, spot=40, blend=0.3):
    d = bpy.data.lights.new('l', kind)
    d.energy, d.color = power, color
    if kind == 'AREA':
        d.size = size
        if size_y:
            d.shape, d.size_y = 'RECTANGLE', size_y
    elif kind == 'SUN':
        d.angle = size
    else:
        d.shadow_soft_size = size
        if kind == 'SPOT':
            d.spot_size, d.spot_blend = math.radians(spot), blend
    o = link(bpy.data.objects.new('l', d))
    o.location = at
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    return o


def material(name='m', color=(0.8, 0.8, 0.8), metal=0.0, rough=0.5, glass=0.0, ior=1.45, emit=None, strength=1.0, coat=0.0, sheen=0.0, sheen_color=(1, 1, 1), aniso=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    i = b.inputs
    i['Base Color'].default_value = (*color, 1)
    i['Metallic'].default_value, i['Roughness'].default_value, i['IOR'].default_value = metal, rough, ior
    i['Transmission Weight'].default_value = glass
    i['Coat Weight'].default_value, i['Coat Roughness'].default_value = coat, 0.05
    i['Sheen Weight'].default_value, i['Sheen Tint'].default_value = sheen, (*sheen_color, 1)
    i['Anisotropic'].default_value = aniso
    if emit:
        i['Emission Color'].default_value, i['Emission Strength'].default_value = (*emit, 1), strength
    return m


def nodes(m):
    t = m.node_tree
    return t, t.nodes, t.links, t.nodes.get('Principled BSDF')


def bump(m, scale=60, strength=0.2, detail=4, distance=0.01, stretch=(1, 1, 1)):
    t, n, l, b = nodes(m)
    co, mp, nz, bp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeBump')
    mp.inputs['Scale'].default_value = stretch
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = scale, detail
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = strength, distance
    l.new(co.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], nz.inputs['Vector']); l.new(nz.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    return m


def mesh(name, verts, faces, mat=None, smooth=False):
    d = bpy.data.meshes.new(name)
    d.from_pydata(verts, [], faces)
    d.update()
    o = link(bpy.data.objects.new(name, d))
    if mat:
        d.materials.append(mat)
    if smooth:
        d.polygons.foreach_set('use_smooth', [True] * len(d.polygons))
    return o


def boxes(name, items, mat=None):
    """Many boxes as one mesh: (x, y, z of the middle, half sizes, turn about z)"""
    v, f = [], []
    for (x, y, z, a, b, c, t) in items:
        n, co, si = len(v), math.cos(t), math.sin(t)
        for k in range(8):
            px, py, pz = (a if k & 1 else -a), (b if k & 2 else -b), (c if k & 4 else -c)
            v.append((x + px * co - py * si, y + px * si + py * co, z + pz))
        f += [tuple(n + i for i in q) for q in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))]
    return mesh(name, v, f, mat)


def cylinder(at, r, depth, mat, turn=None, verts=48, r2=None, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    d = bpy.data.meshes.new('cyl')
    bm.to_mesh(d); bm.free()
    o = link(bpy.data.objects.new('cyl', d))
    o.location = at
    if turn:
        o.rotation_euler = turn
    d.materials.append(mat)
    if bevel:
        m = o.modifiers.new('b', 'BEVEL'); m.width, m.segments, m.limit_method = bevel, 3, 'ANGLE'
    smooth(o)
    return o


def ball(at, r, mat, scale=(1, 1, 1), sub=4):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    d = bpy.data.meshes.new('ball')
    bm.to_mesh(d); bm.free()
    o = link(bpy.data.objects.new('ball', d))
    o.location, o.scale = at, scale
    d.materials.append(mat)
    d.polygons.foreach_set('use_smooth', [True] * len(d.polygons))
    return o


def smooth(o, angle=35):
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    try:
        o.data.set_sharp_from_angle(angle=math.radians(angle))
    except AttributeError:
        pass


def tube(points, r, mat, closed=False, res=6):
    c = bpy.data.curves.new('tube', 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution = '3D', r, res
    s = c.splines.new('POLY')
    s.points.add(len(points) - 1)
    for p, q in zip(s.points, points):
        p.co = (*q, 1)
    s.use_cyclic_u = closed
    c.use_fill_caps = True
    c.materials.append(mat)
    return link(bpy.data.objects.new('tube', c))


def thinned(o, near):
    """The outline of a text object as straight pieces, without points nearer to each other than this"""
    bpy.context.view_layer.update(); a = o.to_curve(bpy.context.evaluated_depsgraph_get()); q = bpy.data.curves.new('digit', 'CURVE'); q.dimensions, q.fill_mode = '2D', 'BOTH'
    for s in a.splines:
        P, B = [], s.bezier_points
        for i in range(len(B)):
            u, v = B[i], B[(i + 1) % len(B)]; straight = (u.handle_right - u.co).cross(v.co - u.co).length < 1e-6 and (v.handle_left - v.co).cross(v.co - u.co).length < 1e-6
            for p in ([u.co.copy()] if straight else mathutils.geometry.interpolate_bezier(u.co, u.handle_right, v.handle_left, v.co, 17)[:-1]):
                if not P or (p - P[-1]).length > near: P.append(p)
        while len(P) > 3 and (P[0] - P[-1]).length <= near: P.pop()
        if len(P) < 3: continue
        t = q.splines.new('POLY'); t.points.add(len(P) - 1); t.use_cyclic_u = True
        for w, p in zip(t.points, P): w.co = (p.x, p.y, 0, 1)
    return q


def digit(name, font, mat, w=1.0, h=1.85, at=(0, 0, 0), depth=0.1, bevel=0.02, steps=4, stretch=1.3, offset=0.0, res=24):
    """One of the 14 names, in the box w x h around at, its back at z = at[2]. None for the space."""
    text = TEXT.get(name, name)
    if not text:
        return None
    c = bpy.data.curves.new('digit', 'FONT')
    c.font = bpy.data.fonts.load(os.path.join(FONTS, font + '.ttf'), check_existing=True)
    c.body, c.align_x, c.space_line, c.resolution_u = text, 'CENTER', 0.78, res
    o = link(bpy.data.objects.new('digit', c))
    bpy.context.view_layer.update()
    if '\n' in text:
        h *= 0.86; bevel *= 0.45
    if text == ':':
        h *= 0.5
    dim, lo = o.dimensions.copy(), [min(v[i] for v in o.bound_box) for i in range(2)]
    sy = h / dim.y
    sx = min(w / dim.x, sy * stretch)
    if text in '0123456789' and text != '1':
        sx = max(sx, min(w / dim.x, sy * 0.7))
    if text in ':1':
        sx = min(sx, sy)
    sy = min(sy, sx * stretch * 1.1)
    c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = 0, 0, steps, offset / sy      # Thinner or fatter, in the same place
    bpy.context.view_layer.update()
    if offset > 0:
        # Where two points of a letter nearly coincide, Blender shoots the wider outline far out to one side.
        # Without the points that lie too close, or else with another width by a hair, it doesn't
        def spike(k=1):
            o.data.offset = offset / sy * k; bpy.context.view_layer.update(); b = o.bound_box
            return max(lo[0] - min(v[0] for v in b), max(v[0] for v in b) - lo[0] - dim.x, lo[1] - min(v[1] for v in b), max(v[1] for v in b) - lo[1] - dim.y) * sy - offset
        bad = offset * 1.2 + .02
        if spike() > bad:
            c.offset = 0; o.data = thinned(o, .006); W = (1, .97, 1.04, .92, 1.09, .85, 1.16, .75, .6, .4)
            if spike() > bad: spike(next((k for k in W if spike(k) <= bad), None) or min(W, key=spike))
    # Flat outline first, so depth and bevel are in units of the picture
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    cx, cy = lo[0] + dim.x / 2, lo[1] + dim.y / 2
    for v in me.vertices:
        v.co = Vector(((v.co.x - cx) * sx, (v.co.y - cy) * sy, 0))
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts, edges=bm.edges)
    if depth:
        r = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
        bmesh.ops.translate(bm, vec=(0, 0, depth), verts=[g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new('digit', me))
    o.location = at
    me.materials.clear(); me.materials.append(mat)
    if depth and bevel:
        m = o.modifiers.new('b', 'BEVEL'); m.width, m.segments, m.limit_method, m.angle_limit = bevel, steps, 'ANGLE', math.radians(50)
        m.use_clamp_overlap = True
    if depth:
        smooth(o, 40)
    return o


def remesh(o, size=0.012, times=6):
    """An even mesh of its shape, for simulation or for a soft look"""
    m = o.modifiers.new('r', 'REMESH'); m.mode, m.voxel_size = 'VOXEL', size
    if times:
        k = o.modifiers.new('s', 'SMOOTH'); k.iterations, k.factor = times, 0.5
    apply(o)
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return o


def apply(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    o.data = me
    return o


def inside(o):
    """A test for whether x, y of the picture is within a digit, seen from the front"""
    from mathutils.bvhtree import BVHTree
    if o is None:
        return lambda x, y: False
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    t = BVHTree.FromObject(e, dg)
    inv = o.matrix_world.inverted()
    p = Vector(o.location)
    return lambda x, y: t.ray_cast(Vector((x - p.x, y - p.y, 50)), Vector((0, 0, -1)))[0] is not None


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
