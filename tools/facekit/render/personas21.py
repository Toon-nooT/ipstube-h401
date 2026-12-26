"""Makers who work with light, wire and paper on edge (see personas.py)"""
from personas20 import *


def dot(p):
    """The middle of a stroke that's only a dot, as in the colon"""
    m = sum(p, Vector()) / len(p); return m if len(p) < 7 or max((v - m).length for v in p) < .10 else None


# ---- Henrike Voss, engraves glass and lights it from below, Jena. Never touches the front ----

@face('Eras', edge_lit=dict(k=1))
def voss(name, o):
    start(.0, samples=48); t = where(name, 'paytoneone', w=.90, h=1.50); G = lamp('b8fff0', 5); H = lamp('28e8c0', 2.6); rect(0, 0, 9, 9, -.3, lamp('010304', 1), .001); g = .0345
    for j in range(-26, 27):
        for i in range(-16, 17):
            x, y = (i + (.5 if j % 2 else 0)) * g, j * g * .866 + .05
            if not t(x, y - .05): continue
            edge = not all(t(x + a * g, y - .05 + b * g) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))); disc(x, y, .0125 if edge else .0085, 0, G if edge else H, .001, 14)
    for R, m in ((.03, .10), (.07, .045), (.13, .018)): num(name, 'paytoneone', see_through('18e0b0', m), depth=.001, bevel=0, offset=R * .6, at=(0, .05, -.05 - R * .1), w=.90, h=1.50)
    for z, m, q in ((.10, .9, '20c8a0'), (.06, .45, '188c78'), (.02, .22, '106050')):
        k = .60 + z * .35; tube([Vector((-k, -1.02, -z)), Vector((-k, .92, -z)), Vector((-k + .08, 1.00, -z)), Vector((k - .08, 1.00, -z)), Vector((k, .92, -z)), Vector((k, -1.02, -z))], .0045, lamp(q, m), res=2)
    for k in range(9): rect(0, -1.02 - k * .012, 1.24, .012, -.02, lamp('30f0c0', 1.6 * .62 ** k), .001)
    front(2.4)


# ---- Mirela Dunca, two mirrors and a string of lamps, Cluj. Still looking for the last one ----

@face('Physics and science', infinity_mirror=dict(k=1))
def dunca(name, o):
    start(.0, samples=48); rect(0, 0, 30, 30, -9, lamp('000000', 1), .001); C = ('ff30a0', 'e030ff', '9040ff', '5060ff', '3090ff', '20c0f8', '18d8d0', '18d8a0', '20c070')
    for k, q in enumerate(C):
        m = .74 ** k; o_ = num(name, 'paytoneone', lamp(q, 1), depth=.001, bevel=0, at=(0, 0, 0), w=1.02, h=1.66)
        if not o_: continue
        me = o_.data; use = {}
        for f in me.polygons:
            if all(me.vertices[v].co.z < .0005 for v in f.vertices):
                for e in f.edge_keys: use[e] = use.get(e, 0) + 1
        s = .93 ** k; Q = lamp(q, 3.4 * m); W_ = lamp('ffffff', 4.0 * m)
        for a, b in [e for e, n in use.items() if n == 1]:
            a, b = me.vertices[a].co, me.vertices[b].co; z = Vector((0, .02 * k, -.12 * k)); tube([Vector((a.x * s, a.y * s, 0)) + z, Vector((b.x * s, b.y * s, 0)) + z], .0105 * s, Q, res=3)
            if k < 2: tube([Vector((a.x * s, a.y * s, .009)) + z, Vector((b.x * s, b.y * s, .009)) + z], .0045 * s, W_, res=2)
        bpy.data.objects.remove(o_)
    front(2.4)


# ---- Aki Tanaka, draws what the wind did today, Sapporo. Deletes it at midnight ----

@face('Physics and science', wind_map=dict(k=1))
def atanaka(name, o):
    start(.0, samples=40); r = random.Random('aki' + name); t = where(name, 'paytoneone', w=1.02, h=1.68); rect(0, 0, 9, 9, -.2, lamp('02040a', 1), .001); IN = [lamp(q, m) for q, m in (('ffe070', 2.2), ('ffa838', 2.0), ('ff6840', 1.8), ('fff8d8', 2.4), ('ff4878', 1.7))]; OUT = [lamp(q, m) for q, m in (('1c4878', .7), ('143460', .6), ('24588c', .7))]
    def flow(x, y): a = noise.noise((x * 1.3, y * 1.3, 4)) * 5 + .5; return math.cos(a), math.sin(a)
    for n in range(2300):
        x, y = r.uniform(-.68, .68), r.uniform(-1.2, 1.2); inside = t(x, y)
        if not inside and n % 4: continue
        P = [Vector((x, y, 0))]
        for _ in range(r.randrange(10, 26)):
            u, v = flow(x, y); x += u * .011; y += v * .011
            if t(x, y) != inside: break
            P.append(Vector((x, y, 0)))
        if len(P) < 4: continue
        z = Vector((0, 0, r.random() * .02 + (.03 if inside else 0))); w = .0042 if inside else .0024; radii(tube([p + z for p in P], 1, r.choice(IN if inside else OUT), res=1), lambda e, n_: w * (.25 + .75 * e / n_))
    num(name, 'paytoneone', lamp('30100c', .6), depth=.001, bevel=0, at=(0, 0, -.02), w=1.02, h=1.68); front(2.4)


# ---- Oluwaseun Bright, bends circles until the shop next door complains, Lagos ----

@face('Mathematics', ring_pack=dict(k=1))
def bright(name, o):
    start(.0, samples=48); r = random.Random('seun' + name); t = where(name, 'paytoneone', w=1.04, h=1.70); rect(0, 0, 9, 9, -.2, lamp('030208', 1), .001); C = ('ff3070', 'ffb020', '20d8ff', '8858ff', '30f090', 'ff6830'); done = []
    for s in (.120, .095, .070, .050, .034, .022, .015):
        for _ in range(5000):
            x, y = r.uniform(-.6, .6), r.uniform(-.95, .95)
            if any(math.dist((x, y), q[:2]) < q[2] + s + .007 for q in done): continue
            if t(x, y) and all(t(x + math.cos(a) * s, y + math.sin(a) * s) for a in [k * math.tau / 14 for k in range(14)]): done.append((x, y, s))
    for x, y, s in done:
        q = r.choice(C); k = s - .004; n = 0
        while k > .006 and n < 3: a = torus(k, .0056 - n * .0010, lamp(q, 2.6 - n * .7), 48, 8); a.location = (x, y, 0); k -= .024; n += 1
        a = torus(s - .004, .0020, lamp('ffffff', 2.4), 48, 6); a.location = (x, y, .006); disc(x, y, s + .012, -.02, see_through(q, .10), .0004, 40)
    front(2.4)


HALO = ((.012, .10), (.024, .06), (.038, .04), (.054, .026), (.072, .017), (.094, .010))


# ---- DJ Fennick, empties his pockets on Monday, Leeds. They still work ----

@face('Music scenes', glow_sticks=dict(k=1))
def fennick(name, o):
    start(.0, samples=48); r = random.Random('fennick' + name); rect(0, 0, 9, 9, -.14, c('06060c', rough=.4)); C = ('38ff50', 'ff38b0', '30b8ff', 'ffe030', 'ff7020', 'a848ff'); k = r.randrange(6)
    for p in strokes(name, .92, .92):
        o_ = dot(p)
        if o_: q = C[k % 6]; k += 1; disc(o_.x, o_.y, .062, .03, lamp(q, 1.7), .05, 40); disc(o_.x, o_.y, .034, .034, lamp('ffffff', 1.3), .002, 40); [disc(o_.x, o_.y, .062 + R, .02 - R * .1, see_through(q, m), .0004, 48) for R, m in HALO]; continue
        n = max(1, round(len(p) * .014 / .46)); cut_ = [round(i * (len(p) - 1) / n) for i in range(n + 1)]
        for a, b in zip(cut_, cut_[1:]):
            q = C[k % 6]; k += 1; P = p[a:b + 1]
            if len(P) > 12: P = P[2:-2]
            P = [v + Vector((0, 0, .04)) for v in P]; tube(P, .042, lamp(q, 1.7), res=8); hi = '%02x%02x%02x' % tuple(int(int(q[i:i + 2], 16) * .35 + 255 * .65) for i in (0, 2, 4)); tube([v + Vector((0, 0, .030)) for v in P[1:-1]], .020, lamp(hi, 2.0), res=5)
            for e, f in ((0, 1), (-1, -2)): d = (P[e] - P[f]).normalized(); tube([P[e], P[e] + d * .020], .046, c('e8f0f0', rough=.3), res=8)
            for R, m in HALO: tube([Vector((v.x, v.y, 0)) for v in P], .042 + R, see_through(q, m * .5), res=6)
    L((0, 1, 4), 14, 'b0c0ff', 2); front(2.4)


# ---- Big Ron Maddox, cuts ships up for a living, Barrow. Signs nothing ----

@face('Workbench', torch_cut=dict(k=1))
def maddox(name, o):
    start(.05, samples=56); r = random.Random('ron' + name); t = where(name, 'paytoneone', w=1.02, h=1.66); g = .0085; A, B = field(t, g, 82, 142); F = {}; hot = ('fffbe0', 'ffe070', 'ffb028', 'ff7810', 'e84808', 'a82c06', '641804', '340c04')
    for (i, j), d in A.items():
        n = noise.noise((i * .3, j * .3, 2)) * .8 + noise.noise((i * .05, j * .05, 7)) * 1.4
        if d > 0:
            k = int(max(0, d + n - .6) / 1.15)
            if k < 8: F.setdefault(hot[k], []).append((i * g, j * g))
    P = bump(material(color=hexcolor('30343c'), metal=.7, rough=.55), 26, .7, 9, .012); rect(0, 0, 3, 3, -.01, P); cells(F, g, .0, 1.5); num(name, 'paytoneone', lamp('020102', 1), depth=.001, bevel=0, at=(0, 0, .004), w=1.02, h=1.66)
    for _ in range(50):
        x, y = r.uniform(-.62, .62), r.uniform(-1.1, 1.1)
        if t(x, y): disc(x, y, r.uniform(.002, .005), .01, lamp(r.choice(hot[:4]), 4), .001, 10)
    L((-2.2, 2.2, 2.4), 60, 'a0b8ff', .5, 2); front(2.4)


# ---- Lin Xiuying, rolls paper on a hairpin, Suzhou. One strip, no glue you can see ----

@face('Everyday life', quilled_paper=dict(k=1))
def xiuying(name, o):
    start(.05, samples=60); r = random.Random('xiuying' + name); t = where(name, 'paytoneone', w=1.03, h=1.70); rect(0, 0, 9, 9, -.09, c('0a0c18', rough=1)); C = [c(q, rough=.8) for q in ('f04858', 'ff9030', 'ffd048', '48c088', '38a0e0', '9068d8', 'f880b0')]; done = []
    def strip_(P, m, h=.085, w=.0052):
        V, F = [], []
        for i, p in enumerate(P): d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((-d.y, d.x, 0)) * w / 2; V += [(*(p + n).xy, h), (*(p - n).xy, h), (*(p + n).xy, 0), (*(p - n).xy, 0)]
        for i in range(len(P) - 1): a = i * 4; b = a + 4; F += [(a, a + 1, b + 1, b), (a + 2, a, b, b + 2), (a + 1, a + 3, b + 3, b + 1)]
        mesh('strip', V, F, m)
    for s in (.085, .066, .050, .036, .025):
        for _ in range(6000):
            x, y = r.uniform(-.6, .6), r.uniform(-.95, .95)
            if any(math.dist((x, y), q[:2]) < (q[2] + s) * .98 for q in done): continue
            if t(x, y) and all(t(x + math.cos(a) * s, y + math.sin(a) * s) for a in [k * math.tau / 12 for k in range(12)]): done.append((x, y, s))
    for x, y, s in done:
        a0 = r.random() * 6; turns = max(1.6, s / .0165); n = int(turns * 26); w = r.choice((1, -1)); strip_([Vector((x, y, 0)) + Vector((math.cos(a0 + w * k / 26 * math.tau), math.sin(a0 + w * k / 26 * math.tau), 0)) * (s * .97 * (k / n) if k < n - 26 else s * .97 * min(1, k / n + .0)) for k in range(3, n + 1)], r.choice(C))
        strip_([Vector((x + math.cos(k * math.tau / 40) * s * .97, y + math.sin(k * math.tau / 40) * s * .97, 0)) for k in range(41)], r.choice(C))
    num(name, 'paytoneone', c('181c34', rough=1), depth=.006, bevel=0, at=(0, 0, -.02), w=1.05, h=1.72); studio_light('fff4e4', much=230)


# ---- Beatriz Lobo, one metre of wire a day, Gondomar. Her grandmother did two ----

@face('Materials', filigree_gold=dict(k=1))
def lobo(name, o):
    start(.1, samples=64); r = random.Random('beatriz' + name); t = where(name, 'paytoneone', w=1.02, h=1.68); rect(0, 0, 9, 9, -.09, c('050306', rough=1)); M = material(color=hexcolor('ffc040'), metal=1, rough=.2); done = []
    o_ = num(name, 'paytoneone', M, depth=.001, bevel=0, w=1.04, h=1.70)
    if o_:
        me = o_.data; use = {}
        for f in me.polygons:
            if all(me.vertices[v].co.z < .0005 for v in f.vertices):
                for e in f.edge_keys: use[e] = use.get(e, 0) + 1
        for a, b in [e for e, n in use.items() if n == 1]: a, b = me.vertices[a].co, me.vertices[b].co; tube([Vector((a.x, a.y, .01)), Vector((b.x, b.y, .01))], .0125, M, res=4)
        bpy.data.objects.remove(o_)
    for s in (.088, .066, .048, .034, .024):
        for _ in range(6000):
            x, y = r.uniform(-.6, .6), r.uniform(-.95, .95)
            if any(math.dist((x, y), q[:2]) < (q[2] + s) * 1.0 for q in done): continue
            if t(x, y) and all(t(x + math.cos(a) * s, y + math.sin(a) * s) for a in [k * math.tau / 12 for k in range(12)]): done.append((x, y, s))
    for x, y, s in done:
        a0 = r.random() * 6; turns = max(1.0, s / .026); n = int(turns * 24); w = r.choice((1, -1)); tube([Vector((x + math.cos(a0 + w * k / 24 * math.tau) * s * (.16 + .84 * k / n), y + math.sin(a0 + w * k / 24 * math.tau) * s * (.16 + .84 * k / n), .004)) for k in range(n + 1)], .0058, M, res=3); ball((x, y, .010), min(.0125, s * .24), M, sub=2)
    studio_light('fff0d0', much=230)


# ---- Zadie Tran, has one for every staircase she has lived on, Melbourne ----

@face('Children', rainbow_slinky=dict(k=1))
def tran(name, o):
    start(.05, samples=52); rect(0, 0, 9, 9, -.16, c('080a12', rough=.5)); S = strokes(name, .84, .88); total = sum(len(p) for p in S); done = 0
    for si, p in enumerate(S):
        z = .02 * si
        o_ = dot(p)
        if o_:
            for k in range(6): q = torus(.088 - k * .012, .0078, shiny(rainbow(si * .45 + k * .06), .2, .12), 44, 8); q.location = (o_.x, o_.y, k * .012)
            continue
        for j in every(p, .0205):
            d, n = along(p, j); q = torus(.088, .0078, shiny(rainbow((done + j) / total * .92), .2, .12), 44, 8); q.location = p[j] + Vector((0, 0, z)); q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = (d * .93 + Vector((0, 0, .36))).normalized().to_track_quat('Z', 'Y')
        done += len(p)
    studio_light('ffffff', much=230)


# ---- Gunnar Eld, mends toasters nobody makes any more, Eskilstuna ----

@face('Everyday life', heater_coil=dict(k=1))
def eld(name, o):
    start(.0, samples=56); rect(0, 0, 9, 9, -.12, bump(c('17141a', rough=.9), 80, .4, 4, .006)); W_ = lamp('ff5408', 2.5); Q = c('d8d0c4', rough=.5)
    for si, p in enumerate(strokes(name, .92, .92)):
        z = .05 + .02 * si; n = max(8, int((len(p) - 1) * .014 / .0235)); P = []
        o_ = dot(p)
        if o_:
            tube([o_ + Vector((math.cos(a * .3) * (.010 + a * .0009), math.sin(a * .3) * (.010 + a * .0009), .05)) for a in range(76)], .0080, W_, res=4); [disc(o_.x, o_.y, R, .02, see_through('ff4808', m), .0004, 40) for R, m in ((.08, .22), (.12, .08), (.17, .03))]; continue
        for k in range(n * 14 + 1):
            u = k / (n * 14) * (len(p) - 1); i = min(int(u), len(p) - 2); v = p[i].lerp(p[i + 1], u - i); d, w = along(p, i); a = k / 14 * math.tau; P.append(v + w * math.cos(a) * .045 + Vector((0, 0, z + math.sin(a) * .045)))
        tube(P, .0072, W_, res=3); tube([v + Vector((0, 0, z)) for v in p], .020, Q, res=5)
        for e in (0, -1): d, w = along(p, e % len(p)); bar(p[e] + Vector((0, 0, z + .06)), d, .030, .125, .11, Q, .008)
        for R, m in ((.062, .10), (.095, .045), (.14, .018)): tube([Vector((v.x, v.y, 0)) for v in p], R, see_through('ff4808', m), res=6)
    L((-1.5, 2, 3), 24, 'c0c8ff', 1); front(2.4)


# ---- Coralie Jacquet, swims at night when the hotel is asleep, Antibes ----

@face('Travel', night_pool=dict(k=1))
def jacquet(name, o):
    start(.05, samples=48); t = where(name, 'paytoneone', w=1.00, h=1.66); r = random.Random('coralie'); g = .0068; A, B = field(t, g, 88, 142); S = [(r.uniform(-.62, .62), r.uniform(-.98, .98)) for _ in range(330)]; F = {}; water = ('0890b8', '0ca8cc', '18c0dc', '58dcec', 'b0f8fc', 'f4ffff')
    rect(0, 0, 9, 9, -.05, bump(c('16181e', rough=.9), 60, .5, 5, .008)); num(name, 'paytoneone', bump(c('e8dccc', rough=.6), 90, .3, 3, .004), depth=.05, bevel=.010, offset=.020, at=(0, 0, -.05), w=1.05, h=1.71)
    for (i, j), d in B.items():
        if d == 0: continue
        x, y = i * g, j * g; u, v = x + noise.noise((x * 5, y * 5, 1)) * .05, y + noise.noise((x * 5, y * 5, 9)) * .05; D = sorted((u - a) ** 2 + (v - b) ** 2 for a, b in S)[:2]; e = math.sqrt(D[1]) - math.sqrt(D[0]); k = 5 if e < .0045 else 4 if e < .010 else 3 if e < .018 else 2 if e < .032 else 1 if e < .05 else 0; q = '0c6c90' if d < 2.4 else water[k]; F.setdefault(q, []).append((x, y))
    cells(F, g, .004, 1.0)
    for R, m in ((.06, .06), (.12, .028), (.20, .012)): num(name, 'paytoneone', see_through('20c0e0', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, .02), w=1.0, h=1.66)
    L((-2, 2.4, 3), 40, 'a0b8ff', .5, 2); front(2.4)


# ---- Professor Ignatius Bell, only collects the ones that shine, Oxford. Pins nothing alive ----

@face('Animals', jewel_beetles=dict(k=1))
def ibell(name, o):
    start(.05, samples=60); r = random.Random('ignatius' + name); rect(0, 0, 9, 9, -.05, c('0c0a10', rough=.9)); C = [material(color=hexcolor(q), metal=.85, rough=.18, coat=1) for q in ('20c850', '18a8e0', '9040e0', 'f0a018', 'e83858', '10c0a0')]; K = c('08080c', rough=.3, coat=1)
    for i, v in enumerate(in_row(name, .162, .88, .90)):
        z = .03 + i * .002; a = math.pi / 2 + r.gauss(0, .35); u = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-u.y, u.x, 0)); B = 1.5; o_ = v + Vector((0, 0, z)); m = C[(i * 5 + r.randrange(2)) % 6]
        for s in (1, -1): turned(o_ - u * .021 + w * s * .0262, m, (.084, .040, .039), a + s * .06, 4); [tube([o_ + u * e * B, o_ + u * (e + b * .5) * B + w * s * .078, o_ + u * (e + b) * B + w * s * .108 - Vector((0, 0, .02))], .0056, K, res=3) for e, b in ((.030, .022), (.0, .0), (-.030, -.026))]
        turned(o_ + u * .066, m, (.033, .052, .033), a, 3); turned(o_ + u * .102, K, (.021, .030, .021), a, 3); [tube([o_ + u * .114 + w * s * .012, o_ + u * .140 + w * s * .036], .0036, K, res=2) for s in (1, -1)]
    studio_light('ffffff', much=240)
