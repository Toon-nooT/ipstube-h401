"""Makers with a barbecue, a haunted attic and a box of bottle caps (see personas.py)"""
from personas14 import *


def lump(r, x, y, z, s, m, rough=.35, seed=0):
    q = ball((0, 0, 0), s, m, sub=3); me = q.data
    for v in me.vertices: v.co *= 1 + rough * noise.noise(v.co * (1.6 / s) + Vector((seed, x * 9, y * 9)))
    q.location = (x, y, z); q.scale = (1, r.uniform(.72, .95), .7); q.rotation_euler = (0, 0, r.random() * 6); return q


# ---- Big Earl Watts, pitmaster, Lockhart, Texas. Never lifts the lid to look ----

@face('Nature', hot_coals=dict(k=1))
def watts(name, o):
    start(.0, samples=60); r = random.Random('earl' + name); rect(0, 0, 9, 9, -.2, c('060404', rough=1)); box = dict(w=1.02, h=1.68); num(name, 'paytoneone', lamp('ff4a04', 1.5), depth=.02, bevel=0, at=(0, 0, -.05), **box); t = where(name, 'paytoneone', **box); K = [bump(material(color=hexcolor(q), rough=.95, emit=hexcolor('ff3000'), strength=e), 30, 1, 8, .03) for q, e in (('201a18', .01), ('2e2624', .03), ('5a4e48', .03))]; done = []
    for s in (.062, .048, .034):
        for x, y in inside_points(t, r, s * 1.86, s * .55, 6000):
            if any(math.dist((x, y), q[:2]) < (q[2] + s) * .90 for q in done): continue
            done.append((x, y, s)); lump(r, x, y, .0, s * 1.34, r.choice(K), .30, r.random() * 50)
    spots([(x + r.gauss(0, .03), y + abs(r.gauss(0, .10)), r.uniform(.002, .004)) for x, y in inside_points(t, r, .09, .01, 800)], .12, lamp('ffa030', 5), 6)
    L((-1.5, 1.8, 3), 60, 'ffd8c0', 1); front(2.4)


# ---- Dr. Coralie Petit, follows them with a small red lamp, Villefranche. A thousand metres of rope ----

@face('Animals', jelly_swarm=dict(k=1))
def petit(name, o):
    start(.0, samples=48); r = random.Random('coralie' + name); rect(0, 0, 12, 12, -2, c('01040e')); spots([(r.uniform(-.7, .7), r.uniform(-1.2, 1.2), r.uniform(.001, .0028)) for _ in range(130)], -1, lamp('3060a0', .8), 6); C = (('ff60c0', 'ffc0e8'), ('50c8ff', 'd0f4ff'), ('a070ff', 'e0d0ff'))
    for i, v in enumerate(in_row(name, .150, .92, .92)):
        a, b = C[i % 3]; z = i * .004; s = r.uniform(.92, 1.1); q = r.gauss(0, .22); at = lambda x, y: (v.x + (x * math.cos(q) - y * math.sin(q)) * s, v.y + .018 + (x * math.sin(q) + y * math.cos(q)) * s); n = 18
        dome = lambda w, h: [at(math.cos(k * math.pi / n) * w, math.sin(k * math.pi / n) * h) for k in range(n + 1)]
        for w, h, m, d in ((.060, .062, see_through(a, .55), .0), (.044, .046, see_through(a, .5), .001), (.026, .028, lamp(b, 1.6), .002)): sheet(dome(w, h), z + d, m, .0004)
        lines([[(*p, z + .003, 1) for p in dome(.060, .062)]], lamp(b, 2.2), .0024, 2); lines([[(*at(x, 0), z, 1)] + [(*at(x + math.sin(k * .9 + x * 60 + i) * .007 * (k / 4), -k * ln / 8), z, 1 - k / 9) for k in range(1, 9)] for x, ln in ((-.050, .05), (-.034, .085), (-.017, .070), (0, .095), (.017, .075), (.034, .088), (.050, .052))], lamp(a, 1.5), .0026, 1); disc(v.x, v.y + .02, .10, -.02 - i * .0002, see_through(a, .05), .0004, 26)
    front(2.4)


# ---- Marjolein Smit, picks for the auction at five, Naaldwijk. Eats exactly one ----

@face('Food', strawberry_row=dict(k=1))
def smit(name, o):
    start(.05, samples=52); r = random.Random('marjolein' + name); rect(0, 0, 9, 9, -.10, c('0c0a10', rough=.7)); R = [shiny(q, .16) for q in ('e01420', 'd00c1c', 'f02424')]; Y = c('ffd878', rough=.4); G = [c(q, rough=.5) for q in ('3c9c28', '2c8420')]
    for i, v in enumerate(in_row(name, .160, .92, .92)):
        z = .02 + i * .005; q = tube([v + Vector((0, y, z)) for y in (-.072, -.050, -.020, .012, .036, .048)], 1, R[i % 3], res=8); [p.__setattr__('radius', f) for p, f in zip(q.data.splines[0].points, (.004, .030, .053, .061, .050, .012))]
        for row, (y, w) in enumerate(((.026, 3), (.004, 4), (-.018, 3), (-.038, 2))):
            for k in range(w): x = (k - (w - 1) / 2) * .026; f = (.057, .060, .052, .038)[row]; ball((v.x + x, v.y + y, v.z + z + math.sqrt(max(.0001, f * f - x * x)) * .98), .0052, Y, (.7, 1.15, .7), 1)
        for k in range(6): a = k * math.tau / 6 + .3; u = Vector((math.cos(a), math.sin(a) * .55, 0)); w = Vector((-u.y, u.x, 0)); e = v + Vector((0, .046, 0)); sheet([tuple((e + u * d + w * f)[:2]) for d, f in ((0, -.010), (.030, -.013), (.054, 0), (.030, .013), (0, .010))], z + .052, G[k % 2], .003)
        tube([v + Vector((0, .046, z + .05)), v + Vector((.010, .076, z + .06))], .0055, G[1], res=3)
    studio_light()


# ---- Algernon Pyke, lives with eleven of them, York. Only one is any trouble ----

@face('Horror', little_ghosts=dict(k=1))
def pyke(name, o):
    start(.0, samples=48); r = random.Random('algernon' + name); rect(0, 0, 12, 12, -1, c('06040e')); K = lamp('0a0614', 1)
    for i, v in enumerate(in_row(name, .160, .92, .92)):
        z = i * .004; s = r.uniform(.94, 1.08); at = lambda x, y: (v.x + x * s, v.y + y * s); lean = r.gauss(0, .010); top = [(math.cos(a) * .052 + lean, .022 + math.sin(a) * .058) for a in [k * math.pi / 16 for k in range(17)]]; hem = [(-.056 + k * .112 / 18, -.066 + (.012 if (k // 3) % 2 else 0) + math.sin(k * 1.05) * .006) for k in range(19)]
        body = [at(*p) for p in top] + [at(*p) for p in hem]
        for R, m in ((.10, .030), (.075, .05)): disc(v.x, v.y, R, -.02 - R * .05 - i * .0001, see_through('80b0ff', m), .0004, 26)
        sheet(body[::1], z, lamp('c8d8ff', 1.05), .001); inner = [(v.x + (x - v.x) * .80, v.y + .002 + (y - v.y) * .84) for x, y in body]; sheet(inner, z + .0012, lamp('f4f8ff', 1.35), .0008)
        look = r.choice((-1, 1)) * .005; [ball((*at(x + look + lean * .7, .034), z + .002), 1, K, (.0095, .0140, .001), 2) for x in (-.019, .019)]; ball((*at(look + lean * .5, .006), z + .002), 1, K, (.0085, .0115 if i % 3 else .005, .001), 2); [ball((*at(x + look, .018), z + .0016), 1, lamp('ffa0b8', .9), (.008, .0045, .001), 2) for x in (-.034, .034)]
    front(2.4)


# ---- Noor Haddad, paints models for the planetarium, Amman. Has strong feelings about Pluto ----

@face('Space', planet_beads=dict(k=1))
def noor(name, o):
    start(.0, samples=56); r = random.Random('noor'); rect(0, 0, 9, 9, -3, c('010106')); [ball((r.uniform(-.7, .7), r.uniform(-1.2, 1.2), -2.9), r.choice((.002, .003, .004)), lamp('d8e0ff', 1.5), sub=1) for _ in range(90)]; P = (('9a8a7a', 'b8a898', 0), ('e8c070', 'f4dca0', 0), ('2060c0', '40a050', 1), ('d05028', 'a03818', 1), ('e0b080', 'b07848', 2), ('e8d090', 'c8a860', 3), ('70d0d8', '90e0e8', 0), ('3060e0', '2048b0', 2))
    for i, v in enumerate(in_row(name, .152, .92, .94)):
        a, b, k = P[i % 8]; s = (.046, .058, .060, .052, .070, .056, .058, .060)[i % 8]; q = ball((v.x, v.y, i * .001), s, c(a, rough=.7), sub=4)
        if k:
            q.data.materials.append(c(b, rough=.7)); me = q.data; f = (lambda p: int((p.y + .3 * p.x) / s * 4.5 + 20 + noise.noise(p * 30) * .5) % 2) if k in (2, 3) else (lambda p: int(noise.noise(p * 34 + Vector((i, 0, 0))) > .06)); me.polygons.foreach_set('material_index', [f(p.center) for p in me.polygons]); me.update()
        if k == 3: e = torus(s * 1.55, s * .13, c('d8c090', rough=.6), 48, 6); e.scale = (1, 1, .12); e.location = (v.x, v.y, i * .001); e.rotation_euler = (math.radians(70), math.radians(-18), 0)
    L((-2.8, 2.2, 3.4), 300, 'fff4e0', .3); L((3, -2, 1.5), 16, '6080ff', 1); front(2.4)


# ---- Pekka Salonen, builds one for every child in the village, Kuusamo. Twenty-six this year ----

@face('Winter festivities', snowman_row=dict(k=1))
def salonen(name, o):
    start(.05, samples=52); r = random.Random('pekka' + name); rect(0, 0, 9, 9, -.10, bump(c('0a1a40', rough=.8), 5, .6, 6, .04)); W = c('f4f8ff', rough=.75); K = c('101014', rough=.4); O = c('ff7a10', rough=.5); S = [c(q, rough=.7) for q in ('e02030', '20a050', 'f0b020', '3080e0', 'c040b0')]
    for i, v in enumerate(in_row(name, .172, .92, .92)):
        z = .03 + i * .006; ball((v.x, v.y - .042, z), .050, W, (1, .92, .8), 4); ball((v.x, v.y + .026, z + .004), .036, W, sub=4); s = S[i % 5]; e = torus(.029, .0088, s, 28, 8); e.location = (v.x, v.y + .000, z + .012); e.scale = (1, .55, 1); bar(Vector((v.x + .018, v.y - .020, z + .046)), Vector((.25, -1, 0)).normalized(), .040, .014, .008, s, .003)
        rect(v.x, v.y + .052, .066, .010, z + .034, K, .03, 0, .003); rect(v.x, v.y + .072, .042, .036, z + .034, K, .03, 0, .004); rect(v.x, v.y + .060, .043, .008, z + .036, s, .03)
        [ball((v.x + x, v.y + .034, z + .036), .0052, K, sub=2) for x in (-.012, .012)]; tube([(v.x, v.y + .024, z + .036), (v.x + r.choice((-1, 1)) * .024, v.y + .020, z + .056)], .0048, O, res=3); [ball((v.x, v.y - y, z + .040), .0052, K, sub=2) for y in (.030, .048)]
        for q in (-1, 1): tube([(v.x + q * .040, v.y - .026, z + .010), (v.x + q * .074, v.y - .004, z + .016)], .0040, c('5a3a20', rough=.9), res=2)
    studio_light('fff4e8', 'a0c0ff')


# ---- Magda Kowal, runs the bolt shop, Lodz. Can tell eight millimetres from eight and a half in the dark ----

@face('Workbench', hex_nuts=dict(k=1))
def kowal(name, o):
    start(.05, samples=52); r = random.Random('magda' + name); rect(0, 0, 9, 9, -.06, c('0a0b0e', rough=.6)); t = where(name, 'paytoneone', w=1.03, h=1.70); M = [material(color=hexcolor(q), metal=1, rough=f) for q, f in (('d8dce4', .20), ('c0c6d0', .28), ('e8b050', .22), ('d87a48', .25))]; g = .098; mesh_ = {}
    for k, m in enumerate(M):
        v, f = [], []; n = 6; s = 24
        for z, w, h in ((.0, .046, .026), (.032, .046, .026), (.038, .040, .029)):
            v += [(math.cos(a) * w, math.sin(a) * w, z) for a in [i * math.tau / s for i in range(s)] for w in ()]
        me = bpy.data.meshes.new('nut'); bm = bmesh.new(); outer = [bm.verts.new((math.cos(math.pi / 6 + i * math.pi / 3) * .054, math.sin(math.pi / 6 + i * math.pi / 3) * .054, 0)) for i in range(6)]; bm.faces.new(outer); e = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces)); bmesh.ops.translate(bm, vec=(0, 0, .034), verts=[q for q in e['geom'] if isinstance(q, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(m); mesh_[k] = me
    D = c('050506', rough=.8)
    for j in range(-13, 14):
        for i in range(-8, 9):
            x, y = (i + (.5 if j % 2 else 0)) * g, j * g * .866
            if not (t(x, y) and sum(t(x + math.cos(a) * .045, y + math.sin(a) * .045) for a in [q * math.tau / 8 for q in range(8)]) >= 6): continue
            k = r.choices((0, 1, 2, 3), (5, 4, 2, 1))[0]; q = link(bpy.data.objects.new('nut', mesh_[k])); q.location = (x, y, r.uniform(0, .008)); q.rotation_euler = (r.gauss(0, .04), r.gauss(0, .04), r.gauss(0, .07)); b = q.modifiers.new('b', 'BEVEL'); b.width, b.segments = .005, 2; torus(.031, .0042, M[k], 28, 6).location = (x, y, .040); disc(x, y, .029, .0425, D, .002, 24)
    studio_light('ffffff', much=200)


# ---- Joao Teixeira, bends down for every one of them, Porto. His floor is made of them ----

@face('Everyday life', bottle_caps=dict(k=1))
def teixeira(name, o):
    start(.05, samples=52); r = random.Random('joao' + name); rect(0, 0, 9, 9, -.05, c('0c0c12', rough=.6)); t = where(name, 'paytoneone', w=1.03, h=1.70); C = (('e01820', 'ffffff'), ('f0b818', '181818'), ('1860c8', 'ffffff'), ('18904c', 'f4e8a0'), ('f4f4f0', 'e01820'), ('8c3cc0', 'ffffff'), ('f07018', 'ffffff')); M = {q: material(color=hexcolor(q), metal=.35, rough=.22, coat=1) for p in C for q in p}; g = .108
    for j in range(-12, 13):
        for i in range(-7, 8):
            x, y = (i + (.5 if j % 2 else 0)) * g, j * g * .866
            if not (t(x, y) and sum(t(x + math.cos(a) * .045, y + math.sin(a) * .045) for a in [q * math.tau / 8 for q in range(8)]) >= 6): continue
            a, b = r.choice(C); n = 42; u = r.random() * 6; k = r.randrange(5); sheet([(x + math.cos(u + e * math.tau / n) * (.0535 if e % 2 else .0475), y + math.sin(u + e * math.tau / n) * (.0535 if e % 2 else .0475)) for e in range(n)], .010, M[a], .016, .002); cylinder((x, y, .018), .044, .020, M[a], None, 36, r2=.040, bevel=.004); q = lambda pts: sheet([(x + math.cos(u) * e - math.sin(u) * f, y + math.sin(u) * e + math.cos(u) * f) for e, f in pts], .0305, M[b], .003)
            if k == 0: q([(math.cos(e * math.pi / 5) * (.028 if e % 2 else .012), math.sin(e * math.pi / 5) * (.028 if e % 2 else .012)) for e in range(10)])
            elif k == 1: torus(.024, .0042, M[b], 28, 6).location = (x, y, .029); disc(x, y, .010, .0305, M[b], .003, 18)
            elif k == 2: q([(-.026, -.008), (.026, -.008), (.026, .008), (-.026, .008)])
            elif k == 3: q([(0, .026), (-.020, 0), (0, -.026), (.020, 0)])
            else: q([(math.cos(e * math.tau / 3 + .5) * .026, math.sin(e * math.tau / 3 + .5) * .026) for e in range(3)])
    studio_light('ffffff')
