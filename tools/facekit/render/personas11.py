"""Makers with a kitchen, a party and a race on Sunday (see personas.py)"""
from personas10 import *


def turned(at, m, s, a, sub=3): q = ball(at, 1, m, s, sub); q.rotation_euler = (0, 0, a); return q
def radii(q, f): [s.__setattr__('radius', f(i, len(q.data.splines[0].points) - 1)) for i, s in enumerate(q.data.splines[0].points)]; return q


# ---- Kenji Mori, cuts rolls for the night shift, Tsukiji ----

@face('Food', maki_rolls=dict(k=1))
def mori(name, o):
    start(.05, samples=52); r = random.Random('kenji' + name); rect(0, 0, 9, 9, -.05, bump(c('0a0c10', rough=.5), 9, .5, 5, .02)); N = c('0c1a12', rough=.45); R = bump(c('f8f6ee', rough=.7), 70, .9, 2, .02); C = [c(q, rough=.35, coat=.4) for q in ('ff7038', 'e02828', '58b048', 'f8c830')]
    for i, v in enumerate(in_row(name, .150)):
        z = .06 + i * .001; disc(v.x, v.y, .073, z, N, .11, 40); disc(v.x, v.y, .064, z + .004, R, .02, 40); k = i % 4; a = r.random() * 6
        for j in range((1, 3, 2, 3)[k]): q = j * math.tau / (1, 3, 2, 3)[k] + a; f = 0 if k == 0 else .016; m = C[(k + j) % 4]; disc(v.x + math.cos(q) * f, v.y + math.sin(q) * f, .030 if k == 0 else .015, z + .008, m, .02, 24)
        [ball((v.x + math.cos(q) * .048, v.y + math.sin(q) * .048, z + .005), .010, R, (1.3, .8, .7), 1) for q in [r.random() * 6.3 for _ in range(9)]]
    studio_light()


# ---- Bibi Laurent, twists balloons at weddings, Marseille. The dog is extra ----

@face('Children', balloon_twist=dict(k=1))
def laurent(name, o):
    start(.05, samples=56); r = random.Random('bibi' + name); rect(0, 0, 9, 9, -.12, c('0a0a18', rough=.6)); C = [material(color=hexcolor(q), rough=.06, coat=1) for q in ('f01838', 'ffb800', '1890f0', '20b850', 'f050a8', '8838e0')]; k = 0
    for si, p in enumerate(strokes(name, .92, .92)):
        z = Vector((0, 0, .02 * si))
        if name == 'colon': ball(sum(p, Vector()) / len(p), .078, C[2 * (k % 3)], sub=4); k += 1; continue
        js = every(p, .27)
        for a, b in zip(js, js[1:]):
            q = tube([p[i] + z for i in range(a, b + 1)], 1, C[k % 6], res=8); radii(q, lambda i, n: .012 + .066 * max(0, 1 - abs(2 * i / n - 1) ** 4.5) ** .5); k += 1
    studio_light('ffffff')


# ---- Norma Pike, records office, Croydon, thirty-one years. Has never lost a page ----

@face('Everyday life', paperclip_chain=dict(k=1))
def pike(name, o):
    start(.05, samples=52); rect(0, 0, 9, 9, -.05, c('0e1220', rough=.6)); C = [material(color=hexcolor(q), rough=.18, coat=1) for q in ('f03040', 'ffc020', '20a0f0', '30c060', 'f4f4f8', 'f070b0')]; k = 0
    for p in strokes(name, .94, .94):
        if len(p) < 6: js = [0]; ds = [Vector((0, 1, 0))]; vs = p[:1]
        else: js = every(p, .170); vs = [(p[a] + p[b]) / 2 for a, b in zip(js, js[1:])]; ds = [(p[b] - p[a]).normalized() for a, b in zip(js, js[1:])]
        for v, d in zip(vs, ds):
            n = Vector((-d.y, d.x, 0)); q = []; z = .012 * (k % 2)
            def bend(e, w, R, f, t): [q.append((e + math.cos(f + (t - f) * i / 10) * R, w + math.sin(f + (t - f) * i / 10) * R)) for i in range(11)]
            q.append((-.045, .040)); bend(.066, .003, .037, math.pi / 2, -math.pi / 2); bend(-.072, -.004, .030, -math.pi / 2, -math.pi * 1.5); bend(.045, .002, .0235, math.pi / 2, -math.pi / 2); q.append((-.030, -.0215))
            tube([v + d * e + n * w + Vector((0, 0, z + .010 * i / len(q))) for i, (e, w) in enumerate(q)], .0082, C[k % 6], res=5); k += 1
    studio_light('ffffff')


# ---- Lukas Brandl, bakes from two in the morning, Munich. Salt first, then talk ----

@face('Food', salted_pretzel=dict(k=1))
def brandl(name, o):
    start(.05, samples=52); r = random.Random('lukas' + name); rect(0, 0, 9, 9, -.13, bump(c('140c08', rough=.7), 3, .5, 6, .03, (1, 10, 1))); D = [bump(material(color=hexcolor(q), rough=.22, coat=.8), 11, .35, 5, .02) for q in ('a04a10', '9a4610')]; S = c('ffffff', rough=.4); I = c('f0d090', rough=.8)
    for si, p in enumerate(strokes(name, .90, .90)):
        z = Vector((0, 0, .035 * si))
        if len(p) < 6: ball(p[0], .092, D[0], (1, 1, .8), 4); [boxes_(p[0] + Vector((r.uniform(-.05, .05), r.uniform(-.05, .05), .068)), r, S) for _ in range(5)]; continue
        radii(tube([v + z for v in p], 1, D[si % 2], res=9), lambda i, n: .080 + .014 * math.sin(i * .05 + si)); [ball(e + z, .082, D[si % 2], sub=4) for e in (p[0], p[-1])]
        for j in every(p, .34)[1:-1]: d, n = along(p, j); q = turned(p[j] + z + Vector((0, 0, .060)), I, (.058, .014, .028), math.atan2(d.y, d.x) + .5)
        for _ in range(int(len(p) * .62)): j = r.randrange(len(p)); d, n = along(p, j); w = r.gauss(0, .032); w = max(-.055, min(.055, w)); boxes_(p[j] + n * w + z + Vector((0, 0, math.sqrt(.084 ** 2 - w * w) + .004)), r, S)
    studio_light('ffe8c8')


def boxes_(v, r, m): q = rect(0, 0, .017, .014, .007, m, .013, 0, .002); q.location = v; q.rotation_euler = (r.uniform(-.5, .5), r.uniform(-.5, .5), r.random() * 6); return q


# ---- Nonna Assunta, feeds the whole street, Bologna. Nobody has ever seen her measure anything ----

@face('Food', spaghetti_night=dict(k=1))
def assunta(name, o):
    start(.05, samples=52); r = random.Random('assunta' + name); rect(0, 0, 9, 9, -.10, c('100c0e', rough=.35, coat=.5)); P = [c(q, rough=.3, coat=.4) for q in ('f4cc60', 'f0c050', 'f8d878')]; T_ = [material(color=hexcolor(q), rough=.12, coat=1) for q in ('c81c0c', 'b81408')]; B = bump(c('5a2a14', rough=.5, coat=.4), 26, 1, 6, .02); G = c('2c9030', rough=.5)
    for si, p in enumerate(strokes(name, .92, .92)):
        if len(p) < 6: v = p[0]; [torus(R, .010, P[k], 36, 6).__setattr__('location', (v.x, v.y, h)) for k, (R, h) in enumerate(((.078, 0), (.058, .012), (.038, .022)))]; ball(v + Vector((0, 0, .05)), .040, B, sub=3); continue
        for s in range(17):
            w, f, u, g = r.gauss(0, .040), r.random() * 7, r.uniform(.05, .10), r.random() * 7; tube([v + along(p, i)[1] * (w + math.sin(i * u + f) * .028) + Vector((0, 0, .02 + math.sin(i * u * .8 + g) * .026 + si * .02)) for i, v in enumerate(p)], .0098, r.choice(P), res=3)
        for j in every(p, .44)[(1 if len(p) > 70 else 0):(-1 if len(p) > 70 else None)]:
            d, n = along(p, j); v = p[j] + Vector((0, 0, .055 + si * .02)); [turned(v + Vector((r.gauss(0, .030), r.gauss(0, .030), -.008)), r.choice(T_), (r.uniform(.03, .055), r.uniform(.025, .04), .022), r.random() * 6) for _ in range(5)]; ball(v + Vector((0, 0, .022)), .044, B, sub=3); a = r.random() * 6; turned(v + Vector((math.cos(a) * .045, math.sin(a) * .045, .042)), G, (.026, .013, .006), a)
    studio_light('ffe8c8')


# ---- Rosa Weil, opens stones that look like nothing, Idar-Oberstein ----

@face('Nature', amethyst_druse=dict(k=1))
def weil(name, o):
    start(.05, samples=60); r = random.Random('rosa' + name); rect(0, 0, 9, 9, -.10, c('08060c', rough=.8)); A = [material(color=hexcolor(q), rough=.06, coat=1, emit=hexcolor(q), strength=s) for q, s in (('8030e0', .20), ('a050ff', .28), ('6018b8', .15), ('c890ff', .35))]; box = dict(w=1.02, h=1.68); num(name, 'paytoneone', bump(c('4a4250', rough=1), 20, 1, 8, .04), depth=.10, bevel=.02, at=(0, 0, -.09), **box); t = where(name, 'paytoneone', w=.98, h=1.64)
    for s, z in ((.052, 1), (.036, .8), (.024, .6)):
        for x, y in inside_points(t, r, s * 1.35, s * .62, 5000):
            ln = s * r.uniform(1.6, 2.8); d = Vector((r.gauss(0, .34), r.gauss(0, .34), 1)).normalized(); e = Vector((0, 0, 1)).rotation_difference(d).to_euler(); m = r.choice(A); R = s * r.uniform(.5, .75)
            for at, h, r2 in ((ln / 2, ln, R), (ln + R * .55, R * 1.1, .0006)):
                bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=R, radius2=r2, depth=h); me = bpy.data.meshes.new('gem'); bm.to_mesh(me); bm.free(); q = link(bpy.data.objects.new('gem', me)); me.materials.append(m); q.rotation_euler = e; q.location = Vector((x, y, -.01)) + d * at
    L((-2.2, 2.4, 2.4), 240, 'fff4ff', .3, 1.6); L((2.6, -.6, 2.2), 110, '8090ff', .4, 1.8); surroundings('ffffff e0c0ff a0b0ff', 1.0, 2); front(2.4)


# ---- Enzo Moretti, draws circuits on napkins, Modena. Every hour has one good corner ----

@face('Sport', race_circuit=dict(k=1))
def moretti(name, o):
    start(.05, samples=52); r = random.Random('enzo' + name); rect(0, 0, 9, 9, -.03, bump(c('0a2210', rough=1), 90, .6, 4, .01)); A = c('24262c', rough=.8); W, R = c('f4f4f4', rough=.5), c('e01818', rough=.5); C = [material(color=hexcolor(q), rough=.12, coat=1) for q in ('ff2020', 'ffd000', '20a0ff', 'ff7010', 'f0f0f0')]; K = c('060608', rough=.3); S = strokes(name, .90, .92); k = 0
    for si, p in enumerate(S):
        if len(p) < 6: v = p[0]; disc(v.x, v.y, .098, .012, W, .02); disc(v.x, v.y, .082, .016, A, .02); continue
        js = every(p, .042)
        for f, (a, b) in enumerate(zip(js, js[1:])):
            for s in (-1, 1): sheet([tuple((p[i] + along(p, i)[1] * s * w)[:2]) for i, w in ((a, .080), (b, .080), (b, .101), (a, .101))][::s], .008 + si * .0006, W if f % 2 else R, .01)
    for si, p in enumerate(S):
        if len(p) < 6: continue
        flat_ = tube([v + Vector((0, 0, 0)) for v in p], .084, A, res=6); flat_.scale = (1, 1, .16); flat_.location.z = .004 + si * .001
        for j in every(p, .085)[1:-1]: d, n = along(p, j); bar(p[j] + Vector((0, 0, .0205)), d, .036, .008, .003, W, 0)
    for si, p in enumerate(S):
        if len(p) < 40: continue
        for j in every(p, .62)[(0 if len(p) < 80 else 1):(None if len(p) < 80 else -1)][:3]:
            j = min(len(p) - 6, max(6, j)); d, n = along(p, j); v = p[j] + n * r.choice((-.034, .034)); m = C[k % 5]; k += 1; bar(v + Vector((0, 0, .050)), d, .105, .034, .022, m, .008); bar(v + d * .050 + Vector((0, 0, .042)), n, .062, .016, .008, m, .003); bar(v - d * .052 + Vector((0, 0, .062)), n, .060, .018, .008, m, .003); ball(v + d * .002 + Vector((0, 0, .054)), .0125, K, sub=2)
            for e in (-.036, .034):
                for s in (-1, 1): bar(v + d * e + n * s * .029 + Vector((0, 0, .044)), d, .030, .016, .028, K, .005)
    studio_light('fff4e0')


# ---- Maud Ashby, decorates the parish church, Dorset. Gloves are for beginners ----

@face('Winter festivities', holly_twine=dict(k=1))
def ashby(name, o):
    start(.05, samples=52); r = random.Random('maud' + name); rect(0, 0, 9, 9, -.10, c('100608', rough=.8)); G = [material(color=hexcolor(q), rough=.2, coat=.9) for q in ('0c6a24', '128030', '085a1c')]; V = c('70c070', rough=.4); B = material(color=hexcolor('e81020'), rough=.08, coat=1, emit=hexcolor('ff1020'), strength=.12); T_ = c('4a3018', rough=.9)
    shape = [(0, 0), (.14, .20), (.26, .15), (.40, .34), (.52, .20), (.68, .32), (.78, .13), (1, 0)]; shape += [(e, -w) for e, w in shape[-2:0:-1]]
    for p in strokes(name, .92, .92):
        if len(p) > 6: tube([v + Vector((0, 0, -.02)) for v in p], .010, T_, res=3)
        for i, j in enumerate(every(p, .062) if len(p) > 6 else [0, 0, 0]):
            d, n = along(p, j); a = math.atan2(d.y, d.x) + (i % 2 * 2 - 1) * r.uniform(.5, 1.0) + (i * 2.1 if len(p) < 6 else 0); ln = r.uniform(.125, .16); u, w = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); z = .01 + (i % 3) * .014; e0 = p[j] - u * ln * .32; sheet([tuple((e0 + u * ln * e + w * ln * f)[:2]) for e, f in shape][::-1], z, r.choice(G), .006, .002); tube([e0 + Vector((0, 0, z + .001)), e0 + u * ln * .95 + Vector((0, 0, z + .001))], .0022, V, res=1)
        for j in (every(p, .20) if len(p) > 6 else [0]): [ball(p[j] + Vector((math.cos(q) * .021, math.sin(q) * .021, .062)), .0215, B, sub=3) for q in (.3, 2.4, 4.5)]
    studio_light()


# ---- Tilly Marsh, head gardener who can't bring herself to spray, Kent ----

@face('Animals', caterpillar_walk=dict(k=1))
def marsh(name, o):
    start(.05, samples=52); r = random.Random('tilly' + name); rect(0, 0, 9, 9, -.08, bump(c('0a1a10', rough=.8), 5, .6, 6, .05)); G = [c(q, rough=.35, coat=.4) for q in ('8cd030', '70bc28')]; Y = c('ffd020', rough=.4); K = c('0a0a0c', rough=.15, coat=1); W = c('ffffff', rough=.3); O = c('ff7820', rough=.4)
    for si, p in enumerate(strokes(name, .90, .92)):
        js = every(p, .098) if len(p) > 6 else [0]; js = js[::-1] if len(p) > 6 and p[0].y < p[-1].y - .2 else js
        for i, j in enumerate(js):
            d, n = along(p, j); v = p[j] + Vector((0, 0, .012 * si + .002 * (i % 2)))
            if i == 0: continue
            ball(v, .062, G[i % 2], sub=4); [ball(v + n * s * .036 + Vector((0, 0, .040)), .0115, Y, (1, 1, .7), 2) for s in (-1, 1)]; [ball(v + n * s * .064 + Vector((0, 0, -.02)), .014, O, sub=2) for s in (-1, 1)]
        h = p[js[0]] + Vector((0, 0, .03 + .012 * si)); ball(h, .078, O, sub=4); [ball(h + Vector((s * .030, .014, .062)), .021, W, (1, 1.15, .6), 3) for s in (-1, 1)]; [ball(h + Vector((s * .027, .012, .073)), .0105, K, (1, 1.2, .6), 2) for s in (-1, 1)]; tube([h + Vector((math.cos(q) * .030, -.018 + math.sin(q) * .020, .071)) for q in [math.pi * (1.1 + .08 * k) for k in range(11)]], .0042, K, res=2)
        for s in (-1, 1): tube([h + Vector((s * .024, .066, .02)), h + Vector((s * .036, .100, .03)), h + Vector((s * .056, .122, .035))], .0055, G[1], res=2); ball(h + Vector((s * .056, .122, .035)), .0125, Y, sub=2)
    studio_light()
