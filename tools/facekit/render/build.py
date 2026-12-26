"""Ways to build a digit, for series.py. Each gets (spec, name, r) and gives a test for where it is in the picture."""
import json, math, os, random
import numpy as np
from fk3d import *
from mats import mat, M, h as hexcolor
from things import things, put, melted, torus, join, paint, cut

STROKES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'strokes.json')))


def flat(s, name):
    m = digit(name, s['font'], mat('black'), w=s['w'], h=s['h'], depth=0.01, bevel=0, stretch=s.get('stretch', 1.7), at=s['at'])
    t = inside(m)
    if m: bpy.data.objects.remove(m)
    return t


def body(s, name, m, depth=None, bevel=None, z=0.0, **k):
    return digit(name, s['font'], m, w=s['w'], h=s['h'], depth=s.get('depth', 0.22) if depth is None else depth, bevel=s.get('bevel', 0.03) if bevel is None else bevel,
                 steps=4, stretch=s.get('stretch', 1.7), at=(s['at'][0], s['at'][1], s['at'][2] + z), **k)


def soft(o, voxel=0.016, times=14, much=0.0, scale=5.0, seed=0):
    ms = list(o.data.materials)
    remesh(o, voxel, times)
    if ms: paint(o, ms[0])
    if much:
        me = o.data; n = len(me.vertices); co, no = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
        me.vertices.foreach_get('co', co); me.vertices.foreach_get('normal', no); co, no = co.reshape(-1, 3), no.reshape(-1, 3)
        k = np.array([noise.fractal((p[0] * scale + seed, p[1] * scale, p[2] * scale), 1.0, 2.0, 4) for p in co.astype(float).tolist()], np.float32)
        me.vertices.foreach_set('co', (co + no * k[:, None] * much).ravel()); me.update()
    return o


def b_solid(s, name, r):
    """The digit, of one material"""
    t = flat(s, name); o = body(s, name, mat(s['mat']))
    if o and s.get('soft'): soft(o, 0.014, s['soft'])
    if o and s.get('tilt'): o.rotation_euler = [math.radians(a) for a in s['tilt']]; o.location.z += 0.12
    return t


def b_puffy(s, name, r):
    """Blown up"""
    t = flat(s, name); o = body(s, name, mat(s['mat']), 0.34, 0.09)
    if o: soft(o, 0.015, 26)
    return t


def b_rough(s, name, r):
    """Weathered and lumpy"""
    t = flat(s, name); o = body(s, name, mat(s['mat']), 0.26, 0.03)
    if o: soft(o, 0.012, 5, s.get('noise', 0.028), s.get('noise_scale', 6), 1)
    return t


def b_melt(s, name, r):
    """Drips from every lower edge"""
    t = flat(s, name); m = mat(s['mat']); o = body(s, name, m, 0.26, 0.08)
    if not o: return t
    soft(o, 0.015, 22); parts = [o]
    for i in range(-34, 35):
        x = i * 0.02 + r.uniform(-0.006, 0.006)
        for j in range(-60, 61):
            y = j * 0.02
            if t(x, y) and not t(x, y - 0.02) and r.random() < 0.42:
                L, q = r.uniform(0.04, 0.30) * r.uniform(0.5, 1), r.uniform(0.018, 0.034)
                parts += [tube([(x, y + 0.05, 0.1), (x, y - L * 0.5, 0.09), (x, y - L, 0.08)], q * 0.7, m, res=4), ball((x, y - L, 0.08), q * 1.15, m, (1, 1.35, 1), sub=2)]
    o = paint(join(parts), m); soft(o, 0.011, 9)
    return t


def b_iced(s, name, r):
    """A base with a thick layer on it, and things strewn over that"""
    t = flat(s, name); base = body(s, name, mat(s['mat']), 0.14, 0.03)
    if not base: return t
    soft(base, 0.014, 8, 0.008, 9)
    soft(body(s, name, mat(s.get('top', 'pinkicing')), 0.12, 0.02, z=0.10, offset=-0.012), 0.013, 14, 0.014, 5)
    strew(t, things(s.get('fill', ['x:pill:plastic_red|plastic_yellow|plastic_blue|plastic_green|plastic_white']), r), r, s.get('size', 0.05), 0.225, s.get('gap', 1.5), 0.04)
    return t


def strew(t, items, r, size, z, gap=1.0, edge=0.0, lie=True, jitter=0.25, tries=9000, most=900):
    pts = []
    for _ in range(tries):
        x, y = r.uniform(-0.66, 0.66), r.uniform(-1.15, 1.15)
        if all((x - u) ** 2 + (y - v) ** 2 > (size * gap) ** 2 for u, v in pts) and t(x, y) and (not edge or all(t(x + a * edge, y + b * edge) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))):
            pts.append((x, y))
            if len(pts) >= most: break
    for x, y in pts:
        a = r.uniform(0, math.tau)
        put(r.choice(items), (x, y, z + r.uniform(0, size * 0.25)), size * r.uniform(1 - jitter, 1 + jitter), (r.uniform(-.25, .25), r.uniform(-.25, .25), a) if lie else (r.uniform(0, 6), r.uniform(0, 6), a))
    return pts


def b_pile(s, name, r):
    """Nothing but things, heaped up in its shape"""
    t = flat(s, name); items = things(s['fill'], r); q = s.get('size', 0.13); lie = s.get('lie', True)
    if s.get('mat'): body(s, name, mat(s['mat']), 0.05, 0.012)
    z = 0.06 if s.get('mat') else 0
    strew(t, items, r, q, z + q * 0.2, 0.62, q * 0.22, lie)
    strew(t, items, r, q * 0.95, z + q * 0.55, 0.85, q * 0.25, lie)
    return t


def b_cutout(s, name, r):
    """A hole in its shape, with something in it"""
    t = flat(s, name); deep = s.get('deep', 0.3); m = mat(s['mat'])
    plate = boxes('plate', [(0, 0, 0, 1.1, 1.7, 0.1, 0)], m)
    q = body(s, name, m, 0.9, 0, z=-0.5)
    if q:
        b = plate.modifiers.new('b', 'BOOLEAN'); b.operation, b.object, b.solver = 'DIFFERENCE', q, 'EXACT'
        k = plate.modifiers.new('v', 'BEVEL'); k.width, k.segments, k.limit_method, k.angle_limit = s.get('bevel', 0.018), 3, 'ANGLE', math.radians(60)
        apply(plate); bpy.data.objects.remove(q); smooth(plate)
        if s.get('soft'): soft(plate, 0.018, 4, 0.02, 5)
    glow = s.get('top', 'glow_orange')
    if glow.startswith('glow'):       # Lamps in it, that light its walls
        c = hexcolor(M[glow][0]); boxes('bottom', [(0, 0, -deep, 1.1, 1.7, 0.02, 0)], material(color=tuple(0.02 + 0.75 * v for v in c), rough=0.9))
        spots = []
        for _ in range(4000):
            x, y = r.uniform(-0.55, 0.55), r.uniform(-0.98, 0.98)
            if len(spots) < 11 and t(x, y) and all(math.dist((x, y), p) > 0.27 for p in spots): spots.append((x, y))
        for x, y in spots: light('POINT', (x, y, -deep * 0.55), power=s.get('lamps', 0.75), color=c, size=0.04)
    else: boxes('bottom', [(0, 0, -deep, 1.1, 1.7, 0.02, 0)], mat(glow))
    if s.get('fill'):
        q = s.get('size', 0.16)
        strew(lambda x, y: any(t(x + a * q * .3, y + b * q * .3) for a in (-1, 0, 1) for b in (-1, 0, 1)), things(s['fill'], r), r, q, -deep + 0.02 + q * 0.3, 0.7, 0, s.get('lie', True))
    return t


def b_relief(s, name, r):
    """The ground itself rises (or sinks) in its shape"""
    t = flat(s, name); nx, ny, W2, H2, up = 190, 330, 1.6, 2.8, s.get('rise', 0.2)
    g = np.array([[1.0 if t((i / nx - .5) * W2, (j / ny - .5) * H2) else 0.0 for i in range(nx + 1)] for j in range(ny + 1)], np.float32)
    k = np.exp(-np.arange(-6, 7) ** 2 / (2 * s.get('blur', 1.6) ** 2)); k /= k.sum()
    for axis in (0, 1): g = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 6, 'edge'), k, 'valid'), axis, g)
    v = [((i / nx - .5) * W2, (j / ny - .5) * H2, float(g[j, i]) * up + noise.fractal(((i / nx - .5) * W2 * 3, (j / ny - .5) * H2 * 3, 2), 1, 2, 4) * s.get('noise', 0.035)) for j in range(ny + 1) for i in range(nx + 1)]
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    o = mesh('ground', v, f, mat(s['mat']), True)
    if s.get('top'):
        o.data.materials.append(mat(s['top']))
        o.data.polygons.foreach_set('material_index', [1 if g[j, i] > 0.45 else 0 for j in range(ny) for i in range(nx)])
    if s.get('fill'): strew(t, things(s['fill'], r), r, s.get('size', 0.08), up + 0.01, s.get('gap', 1.2), 0.03)
    return t


def b_fur(s, name, r):
    """Hair, grass or feathers all over it"""
    t = flat(s, name); o = body(s, name, mat(s['mat']), 0.24, 0.06)
    if o: soft(o, 0.018, 12); hair(o, s, r)
    return t


def hair(o, s, r):
    colors, op = M[s['mat']]; cs = [hexcolor(c) for c in colors.split()]
    L, n, wide = s.get('hair', 0.07), s.get('hairs', 24000), s.get('hair_wide', 0.0055)
    me = o.data; me.calc_loop_triangles(); tri = me.loop_triangles
    area = np.array([a.area for a in tri]); pick = np.random.default_rng(3).choice(len(tri), n, p=area / area.sum())
    v, f, mi = [], [], []; kind = op.get('t', ('none',))[0]; mw = o.matrix_world.copy()
    for q in pick:
        a = tri[int(q)]
        if a.normal.z < -0.3: continue
        u, w = r.random(), r.random()
        if u + w > 1: u, w = 1 - u, 1 - w
        p0, p1, p2 = [me.vertices[k].co for k in a.vertices]; p = p0 + (p1 - p0) * u + (p2 - p0) * w; e = mw @ p
        k = noise.noise((e.x * 3, e.y * 3, 1))
        if kind == 'tiger': c = 1 if math.sin(e.y * 21 + 7 * noise.noise((e.x * 4, e.y * 2, 0))) > 0.55 else 0
        elif kind == 'rings': z = noise.voronoi((e.x * 7, e.y * 7, 0))[0][0]; c = 1 if 0.12 < z < 0.27 + 0.1 * k else 0
        elif kind == 'noisecut': c = 1 if k > 0.12 else 0
        elif kind == 'cells': z = noise.voronoi((e.x * 5, e.y * 5, 0))[0]; c = 0 if z[1] - z[0] < 0.09 else 1
        elif kind == 'bands': c = min(len(cs) - 1, max(0, int((0.5 - e.y / 2.0) * len(cs))))
        else: c = min(len(cs) - 1, int(max(0, min(0.999, 0.5 + k * 0.9 + r.uniform(-.25, .25))) * len(cs)))
        d = (a.normal + Vector((r.uniform(-.5, .5) + 0.3 * k, -0.45 + r.uniform(-.4, .3), r.uniform(-.2, .2)))).normalized()
        side = d.cross(Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0.6))).normalized() * wide * r.uniform(.7, 1.2); l_ = L * r.uniform(.6, 1.15)
        m_ = p + d * l_ * 0.55; e_ = m_ + (d + Vector((0, -0.55, -0.1))).normalized() * l_ * 0.5
        i = len(v); v += [p - side, p + side, m_ - side * .75, m_ + side * .75, e_]; f += [(i, i + 1, i + 3, i + 2), (i + 2, i + 3, i + 4)]; mi += [c, c]
    q = mesh('hair', v, f); q.matrix_world = mw
    for c in cs: q.data.materials.append(material('hair', c, rough=.5, sheen=.4))
    q.data.polygons.foreach_set('material_index', mi); q.data.update()


def b_blocks(s, name, r):
    """Small blocks, balls or bricks on a grid"""
    t = flat(s, name); g = s.get('size', 0.1); items = things(s['fill'], r); hx, br = s.get('hex'), s.get('bricks'); gy = g * (0.5 if br else 0.866 if hx else 1)
    for j in range(-int(1.1 / gy), int(1.1 / gy) + 1):
        for i in range(-int(0.7 / g) - 1, int(0.7 / g) + 2):
            x, y = (i + (0.5 if (hx or br) and j % 2 else 0)) * g, j * gy
            if sum(t(x + a * g * .25, y + b * gy * .25) for a in (-1, 0, 1) for b in (-1, 0, 1)) >= 5:
                z = s.get('steps', 0.6) * g * (0.5 + 0.5 * noise.noise((x * 2.2, y * 2.2, 5)) + r.uniform(-.2, .2)) + g * 0.45
                q = r.choice(items) if not s.get('fade') else items[min(len(items) - 1, max(0, int((0.5 - y / 2) * len(items))))]
                put(q, (x, y, z), g * s.get('fit', 1.08))
    return t


def b_shards(s, name, r):
    """Broken into pieces"""
    t = flat(s, name); m = mat(s['mat']); o = body(s, name, m, 0.22, 0)
    if not o: return t
    pieces, mw = [o.data], o.location.copy()
    for _ in range(s.get('cuts', 5)):
        nxt = []
        for d in pieces:
            co = np.array([v.co[:] for v in d.vertices]); c = co.mean(0) + (co.max(0) - co.min(0)) * np.array([r.uniform(-.2, .2), r.uniform(-.2, .2), 0]); a, w = r.uniform(0, math.pi), r.uniform(-.25, .25)
            for side in (1, -1):
                bm = bmesh.new(); bm.from_mesh(d)
                x = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=c.tolist(), plane_no=(math.cos(a) * side, math.sin(a) * side, w * side), clear_outer=True)
                bmesh.ops.holes_fill(bm, edges=[e for e in x['geom_cut'] if isinstance(e, bmesh.types.BMEdge)], sides=0); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                if len(bm.verts) > 3: e = bpy.data.meshes.new('p'); bm.to_mesh(e); nxt.append(e)
                bm.free()
        pieces = nxt
    bpy.data.objects.remove(o); gap = s.get('gap', 0.05)
    for d in pieces:
        co = np.array([v.co[:] for v in d.vertices]); c = Vector(((co.max(0) + co.min(0)) / 2).tolist()); d.transform(Matrix.Translation(-c)); d.materials.clear(); d.materials.append(m)
        q = link(bpy.data.objects.new('piece', d)); q.location = mw + c * (1 + gap) + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 2))) * gap * 0.25
        q.rotation_euler = [r.uniform(-1, 1) * gap * 2.0 for _ in range(3)]; q.scale = (0.985,) * 3
        k = q.modifiers.new('b', 'BEVEL'); k.width, k.segments, k.limit_method = 0.006, 2, 'ANGLE'
    if s.get('top'): body(s, name, mat(s['top']), 0.05, 0)
    return t


def b_layers(s, name, r):
    """A stack of sheets, each smaller by inset"""
    t = flat(s, name); ms = [mat(m, i) for i, m in enumerate(s['mat'].split('|'))]; d, q = s.get('sheet', 0.035), s.get('slip', 0.012)
    for k in range(s.get('n', 7)):
        o = body(s, name, ms[k % len(ms)], d * 0.93, 0.004, z=k * d, offset=-s.get('inset', 0) * k)
        if o: o.location.x += r.uniform(-q, q); o.location.y += r.uniform(-q, q); o.rotation_euler.z = r.uniform(-q, q)
    return t


# ---- Along its strokes ----

def paths(name, w=1.0, h=1.0):
    p = STROKES.get(name)
    if not p: return []
    out, cur = [], [p[0]]
    for a, b in zip(p, p[1:]):
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) > 16: out.append(cur); cur = []
        cur.append(b)
    out.append(cur); res = []
    for c in out:
        q = [Vector(((x - 67.5) / 100 * w, (128 - y) / 100 * h, 0)) for x, y in c]; d = [q[0]]
        for v in q[1:]:
            if (v - d[-1]).length > 0.012: d.append(v)
        for _ in range(2):
            if len(d) > 2: d = [d[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(d, d[1:], d[2:])] + [d[-1]]
        if len(d) > 1: res.append(d)
        elif len(d) == 1: res.append([d[0], d[0] + Vector((0.02, 0, 0))])
    return res


def walk(p, step, start=0.0):
    """Points every step along a path, with the way it goes there"""
    out, need = [], start
    for a, b in zip(p, p[1:]):
        L = (b - a).length
        while need <= L: out.append((a.lerp(b, need / L), (b - a).normalized())); need += step
        need -= L
    return out


def long_(p): return sum((b - a).length for a, b in zip(p, p[1:]))


def near(name, wide, w, h):
    pts = [q for p in paths(name, w, h) for q, _ in walk(p, 0.04)]
    return lambda x, y: any((x - q.x) ** 2 + (y - q.y) ** 2 < wide * wide for q in pts)


def b_bones(s, name, r):
    """Long bones along its strokes, and a skull where it starts"""
    bone, skull = things([f"x:bone:{s['mat']}", f"x:skull:{s['mat']}"], r); q = s.get("size", 0.42); first = s.get('skull', True) and name not in ('am', 'pm', 'colon')
    for p in paths(name, 1.08, 1.03):
        n = max(1, round(long_(p) / (q * 0.86))); ends = [e[0] for e in walk(p, long_(p) / n * 0.9999)]
        if len(ends) <= n: ends.append(p[-1])
        for i, (a, b) in enumerate(zip(ends, ends[1:])):
            d = b - a
            o = put(bone, (a + b) / 2 + Vector((0, 0, 0.14 + 0.035 * (i % 2))), 1, (r.uniform(-.3, .3), 0, math.atan2(d.y, d.x))); L = max(d.length * 1.12, 0.16); o.scale = (L, 0.58, 0.58)
        if first: put(skull, p[0] + Vector((0, 0, 0.26)), 0.44, (-0.25, 0.1, r.uniform(-.2, .2))); first = False
    return near(name, 0.14, 1.08, 1.03)


def b_chain(s, name, r):
    """Things one after the other along its strokes"""
    items = things(s['fill'], r); q = s.get('size', 0.17); i = 0
    for p in paths(name, 1.06, 1.03):
        if s.get('mat'): tube([(v.x, v.y, 0.05) for v in p], s.get('thick', 0.02), mat(s['mat']))
        n = max(1, round(long_(p) / (q * s.get('gap', 0.92))))
        for v, d in walk(p, long_(p) / n * 0.9999):
            a = math.atan2(d.y, d.x) if s.get('follow') else r.uniform(-.35, .35)
            put(items[i % len(items)], v + Vector((0, 0, q * 0.35 + 0.02 * (i % 2) + s.get('lift', 0))), q * r.uniform(.94, 1.06), (r.uniform(-.12, .12), r.uniform(-.12, .12), a)); i += 1
    return near(name, max(0.09, q * 0.6), 1.06, 1.03)


def b_rope(s, name, r):
    """Two or more strands twisted"""
    n, q, turn = s.get('strands', 3), s.get('size', 0.055), s.get('turn', 17); ms = [mat(m, i) for i, m in enumerate((s['mat'].split('|') * n)[:n])]; items = things(s['fill'], r) if s.get('fill') else []
    for p in paths(name, 1.06, 1.03):
        w = walk(p, 0.012)
        for k in range(n):
            pts = []
            for i, (v, d) in enumerate(w):
                a = i * 0.012 * turn + k * math.tau / n; pts.append(v + Vector((-d.y, d.x, 0)) * math.cos(a) * q + Vector((0, 0, q * 1.7 + math.sin(a) * q)))
            if len(pts) > 1: tube(pts, q * (0.98 if n > 2 else 0.8), ms[k], res=5)
        if items:
            for v, d in walk(p, s.get('each', 0.17), 0.05):
                a = r.uniform(0, 6.28); put(r.choice(items), v + Vector((math.cos(a) * q * 1.2, math.sin(a) * q * 1.2, q * 2.7)), s.get('itemsize', 0.1) * r.uniform(.8, 1.2), (r.uniform(-.4, .4), r.uniform(-.4, .4), a))
    return near(name, q * 2.2, 1.06, 1.03)


def b_tube(s, name, r):
    """A thick round tube: pipe, snake, tentacle, sausage"""
    q, taper, m = s.get('size', 0.1), s.get('taper', 0), mat(s['mat'])
    for p in paths(name, 1.04, 1.02):
        w = walk(p, 0.015); n = len(w)
        if n < 2: continue
        c = bpy.data.curves.new('t', 'CURVE'); c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = '3D', q, 8, True; z = c.splines.new('POLY'); z.points.add(n - 1)
        for i, (v, d) in enumerate(w): z.points[i].co = (v.x, v.y, q + 0.02 * math.sin(i * 0.2), 1); z.points[i].radius = 1 - taper * i / n + (0.10 * math.sin(i * s['ribs']) if s.get('ribs') else 0)
        c.materials.append(m); link(bpy.data.objects.new('t', c))
        if not s.get('open'): ball((w[0][0].x, w[0][0].y, q), q * s.get('head', 1.0), m, sub=4); ball((w[-1][0].x, w[-1][0].y, q), q * (1 - taper), m, sub=3)
        if s.get('suckers'):
            k = mat(s['suckers'])
            for i, (v, d) in enumerate(walk(p, q * 0.75, q)):
                e = 1 - taper * i * q * 0.75 / max(0.1, n * 0.015)
                for g in (-1, 1) if e > 0.15 else (): torus(q * 0.27 * e, q * 0.11 * e, k, 18, 8).location = v + Vector((-d.y, d.x, 0)) * g * q * 0.42 * e + Vector((0, 0, q + q * 0.88 * e))
        if s.get('eyes'):
            a = w[0][1]; e = things(['x:eye'], r)[0]
            for g in (-1, 1): put(e, w[0][0] + Vector((-a.y, a.x, 0)) * g * q * 0.62 + Vector((0, 0, q * 1.75)), q * 0.85)
        if s.get('joints'):
            k = mat(s['joints'])
            for v, d in walk(p, s.get('each', 0.32), 0.03): cylinder((v.x, v.y, q), q * 1.28, 0.055, k, Vector((d.x, d.y, 0)).to_track_quat('Z', 'Y').to_euler(), 28, bevel=0.008)
    if s.get('fill'): b_chain({**s, 'mat': None, 'size': s.get('itemsize', 0.14), 'gap': s.get('gap', 2.2), 'lift': q * 1.6}, name, r)
    return near(name, q * 1.2, 1.04, 1.02)


def b_stand(s, name, r):
    """A monument: upright on the ground, seen from the front"""
    t = flat(s, name); o = body(s, name, mat(s['mat']), 0.32, None, z=-0.2)
    if o and s.get('soft'): soft(o, 0.014, s['soft'], s.get('noise', 0))
    return t


BUILD = {k[2:]: v for k, v in list(globals().items()) if k.startswith('b_')}
