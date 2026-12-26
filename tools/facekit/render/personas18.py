"""Makers with a field, a forge and a shelf of tin robots (see personas.py)"""
from personas17 import *


# ---- Hank Dutton, grows it nine feet high, Olivia, Minnesota ----

@face('Food', corn_kernels=dict(k=1))
def dutton(name, o):
    start(.05, samples=52); r = random.Random('hank' + name); rect(0, 0, 9, 9, -.08, c('0a0e08', rough=.8)); t = where(name, 'paytoneone', w=1.05, h=1.72); C = [shiny(q, .2) for q in ('ffc820', 'ffd44c', 'f8b410', 'ffe070')]; gx, gy = .066, .052
    for i in range(-10, 11):
        for j in range(-22, 23):
            x, y = i * gx, (j + (.5 if i % 2 else 0)) * gy
            if t(x, y): turned((x, y, r.uniform(0, .006)), C[r.choices((0, 1, 2, 3), (5, 3, 3, 1))[0]], (.0335, .0275, .030), r.gauss(0, .08))
    studio_light('fff4d8')


# ---- Dorothea Finch, one square an evening, Whitstable. The blanket is for whoever is cold ----

@face('Everyday life', granny_squares=dict(k=1))
def dfinch(name, o):
    start(.05, samples=52); r = random.Random('dorothea' + name); rect(0, 0, 9, 9, -.06, c('0c0a12', rough=.9)); t = where(name, 'paytoneone', w=1.06, h=1.74); W = {q: bump(c(q, rough=.95), 150, .8, 2, .006) for q in ('e02840', 'ff9020', 'ffd030', '30a860', '3080d8', '8848c0', 'f070a8', 'f4ecdc', '18181e')}; K = [q for q in W if q != '18181e']; g = .148
    for j in range(-7, 8):
        for i in range(-4, 5):
            x, y = i * g, j * g
            if sum(t(x + a * g, y + b * g) for a in (-.32, 0, .32) for b in (-.32, 0, .32)) < 5: continue
            a, b, d = r.sample(K, 3)
            for q, s, z in (('18181e', .5, 0), (d, .43, .006), (b, .32, .012), (a, .20, .018)):
                e = s * g; n = max(3, int(e / .0105)); pts = [(x - e + 2 * e * k / n, y + w * e) for w in (-1, 1) for k in range(n + 1)] + [(x + w * e, y - e + 2 * e * k / n) for w in (-1, 1) for k in range(1, n)]; rect(x, y, e * 1.96, e * 1.96, z, W[q], .008); [ball((u, v, z), .0082, W[q], (1, 1, .8), 1) for u, v in pts]
            ball((x, y, .024), .012, W[d], (1, 1, .6), 2)
    studio_light()


# ---- Ragnhild Ek, thirty thousand rings to a shirt, Visby. She has stopped counting, her knees haven't ----

@face('Role playing', chainmail_rings=dict(k=1))
def ek(name, o):
    start(.05, samples=52); r = random.Random('ragnhild' + name); rect(0, 0, 9, 9, -.08, c('08090c', rough=.7)); t = where(name, 'paytoneone', w=1.03, h=1.70); S = [material(color=hexcolor(q), metal=1, rough=.22) for q in ('d8dce4', 'c4c8d2')]; G = material(color=hexcolor('f0b848'), metal=1, rough=.22); g = .066
    for j in range(-28, 29):
        for i in range(-10, 11):
            x, y = (i + (.5 if j % 2 else 0)) * g, j * g * .56
            if not t(x, y): continue
            edge = not all(t(x + math.cos(a) * .062, y + math.sin(a) * .062) for a in [q * math.tau / 8 for q in range(8)]); q = torus(.0315, .0072, G if edge else S[(i + j) % 2], 22, 7); q.location = (x, y, 0); q.rotation_euler = (math.radians(26 if j % 2 else -26), 0, 0)
    studio_light('ffffff', much=240)


# ---- Old Marrow, keeper of the last one, somewhere above the tree line. Sheds every spring ----

@face('Role playing', dragon_scales=dict(k=1))
def marrow(name, o):
    start(.05, samples=56); r = random.Random('marrow' + name); rect(0, 0, 9, 9, -.10, c('0a0706', rough=.9)); t = where(name, 'paytoneone', w=1.02, h=1.68); C = [material(color=hexcolor(q), metal=.55, rough=.22, coat=1) for q in ('a01018', 'c01c18', '801020', 'd84018')]; E = material(color=hexcolor('f0a838'), metal=1, rough=.25); gx, gy = .092, .060; n = 0
    for j in range(16, -17, -1):         # From the bottom up they lie over each other
        for i in range(-8, 9):
            x, y = (i + (.5 if j % 2 else 0)) * gx, -j * gy + .02
            if not t(x, y): continue
            z = .012 + (j + 16) * .0004; k = 1.0; pts = [(-.050, .030), (-.047, -.006), (-.034, -.034), (-.014, -.056), (0, -.070), (.014, -.056), (.034, -.034), (.047, -.006), (.050, .030), (.026, .046), (-.026, .046)]
            for s, m, h in ((1.0, E, 0), (.86, C[r.randrange(4)], .006)): q = sheet([(a * s, b * s) for a, b in pts], 0, m, .010, .003); q.location = (x, y, z + h + n * .0000); q.rotation_euler = (math.radians(-13), 0, r.gauss(0, .03))
            tube([(x, y + .030, z + .012), (x, y - .052, z + .026)], .0036, C[3], res=2)
    studio_light('ffe8d0', 'a0b0ff', 230)


# ---- Gareth Pugh, puts them out at ten, takes them in at five, M4 junction 32 ----

@face('Travel', cone_row=dict(k=1))
def pugh(name, o):
    start(.05, samples=52); r = random.Random('gareth' + name); rect(0, 0, 9, 9, -.08, bump(c('121318', rough=.95), 90, .8, 4, .010)); O = c('ff5a08', rough=.4, coat=.4); W = material(color=hexcolor('f8f8f8'), rough=.3, emit=hexcolor('ffffff'), strength=.25)
    for i, v in enumerate(in_row(name, .152, .92, .92)):
        z = .03 + i * .005; s = 1.08; rect(v.x, v.y - .058 * s, .100 * s, .017, z, O, .05, 0, .004); f = lambda y: (.036 * (1 - (y + .050) / .125) + .008) * s
        for a, b, m in ((-.050, -.026, O), (-.026, -.004, W), (-.004, .020, O), (.020, .038, W), (.038, .068, O)): sheet([(v.x - f(a), v.y + a * s), (v.x + f(a), v.y + a * s), (v.x + f(b), v.y + b * s), (v.x - f(b), v.y + b * s)], z + .022, m, .03, .002)
    studio_light('ffffff')


# ---- Valentina Koroleva, paints them red because red ones go faster, Kaluga ----

@face('Space', rocket_row=dict(k=1))
def koroleva(name, o):
    start(.0, samples=52); r = random.Random('valentina' + name); rect(0, 0, 9, 9, -.4, c('03040e')); spots([(r.uniform(-.7, .7), r.uniform(-1.2, 1.2), r.uniform(.0014, .0032)) for _ in range(110)], -.35, lamp('c0c8f0', 1.1), 6); W = shiny('f4f4f8', .2); R = [shiny(q, .2) for q in ('e02028', '2070e0', 'f0a010')]; G = lamp('60d8ff', 1.4); F, H = lamp('ff8010', 3), lamp('fff0a0', 5)
    for i, v in enumerate(in_row(name, .128, .92, .90)):
        z = Vector((0, 0, i * .004)); a = -.42 + r.gauss(0, .08); u = Vector((math.sin(-a), math.cos(a), 0)); w = Vector((u.y, -u.x, 0)); m = R[i % 3]; p = lambda e, f: tuple((v + u * e + w * f)[:2]); q = tube([v + z + u * e for e in (-.040, -.020, .006, .030, .048)], 1, W, res=8); [s.__setattr__('radius', k) for s, k in zip(q.data.splines[0].points, (.017, .025, .027, .021, .012))]; q = tube([v + z + u * e for e in (.036, .052, .070)], 1, m, res=8); [s.__setattr__('radius', k) for s, k in zip(q.data.splines[0].points, (.0192, .0125, .001))]
        for s in (-1, 1): sheet([p(-.012, s * .022), p(-.052, s * .044), p(-.046, s * .016)][::s], z.z + .010, m, .010, .001)
        ball(v + z + u * .012 + Vector((0, 0, .022)), .0115, m, (1, 1, .7), 2); ball(v + z + u * .012 + Vector((0, 0, .026)), .0080, G, (1, 1, .7), 2); sheet([p(-.040, -.012), p(-.078 - r.uniform(0, .014), 0), p(-.040, .012)][::-1], z.z, F, .002); sheet([p(-.040, -.006), p(-.062, 0), p(-.040, .006)][::-1], z.z + .003, H, .002)
    studio_light('ffffff')


# ---- Penelope Batch, one dozen is thirteen, Ludlow. The thirteenth is hers ----

@face('Feasts and special days', cupcake_row=dict(k=1))
def batch(name, o):
    start(.05, samples=52); r = random.Random('penelope' + name); rect(0, 0, 9, 9, -.08, c('100a14', rough=.8)); I = [c(q, rough=.35, coat=.3) for q in ('ff80b0', 'fff0d8', '80d8d0', 'b088f0', 'ffc850')]; P = [c(q, rough=.6) for q in ('e03050', '3080d0', '40a860', 'f09020')]; R = shiny('e01020', .1); S = [c(q, rough=.4) for q in ('ffffff', 'ffd020', '30a0f0', 'ff4060')]
    for i, v in enumerate(in_row(name, .160, .92, .92)):
        z = .03 + i * .005; m = P[i % 4]; [sheet([(v.x + (k - 3.5) * .0125 * .80, v.y - .066), (v.x + (k - 2.5) * .0125 * .80, v.y - .066), (v.x + (k - 2.5) * .0142, v.y - .018), (v.x + (k - 3.5) * .0142, v.y - .018)], z + .020 - abs(k - 3) * .004 + (k % 2) * .004, m, .02, .001) for k in range(7)]; f = I[i % 5]
        for y, s in ((-.012, .054), (.012, .042), (.034, .028)): e = torus(s * .62, s * .42, f, 28, 10); e.location = (v.x, v.y + y, z + .012); e.rotation_euler = (math.radians(74), 0, 0); ball((v.x, v.y + y, z + .012), s * .62, f, (1, .6, 1), 2)
        ball((v.x, v.y + .062, z + .020), .0145, R, sub=3); [ball((v.x + r.uniform(-.042, .042) * (1 - k / 11), v.y - .016 + k * .006, z + .050 - k * .001), .0042, S[k % 4], (1.6, .8, .8), 1) for k in range(8)]
    studio_light('fff4e8')


# ---- Little Ines, seven, folds them out of homework, Porto. The rain does the rest ----

@face('Children', paper_boats=dict(k=1))
def ines(name, o):
    start(.05, samples=52); r = random.Random('ines' + name); rect(0, 0, 9, 9, -.06, bump(material(color=hexcolor('04203c'), rough=.10, coat=1), 8, .7, 3, .04)); C = [(c(a, rough=.7), c(b, rough=.7)) for a, b in (('f8f8fc', 'c4ccdc'), ('ff5060', 'c83040'), ('ffd040', 'd8a010'), ('60c8f0', '3090c0'), ('f8f8fc', 'c4ccdc'), ('80d870', '48a040'))]; L_ = lamp('5a9cc8', .6)
    for i, v in enumerate(in_row(name, .158, .92, .92)):
        a, b = C[i % 6]; z = .02 + i * .004; q = r.gauss(0, .10); at = lambda x, y: (v.x + x * math.cos(q) - y * math.sin(q), v.y + x * math.sin(q) + y * math.cos(q)); sheet([at(-.030, -.004), at(.030, -.004), at(0, .062)], z, a, .004); sheet([at(0, -.004), at(.030, -.004), at(0, .062)], z + .004, b, .003); sheet([at(-.076, .006), at(-.040, -.046), at(.040, -.046), at(.076, .006), at(0, -.006)], z + .010, a, .006, .001); sheet([at(0, -.006), at(.076, .006), at(.040, -.046), at(0, -.046)][::-1], z + .013, b, .003)
        lines([[(v.x + math.cos(e) * R, v.y - .046 + math.sin(e) * R * .22, -.045) for e in [k * math.pi / 14 + math.pi for k in range(15)]] for R in (.062, .078)], L_, .0016, 1)
    studio_light('fff8e8')


# ---- Masato Ueda, collects tin ones from before the war, Kita-Kyushu. They walk at night, he's sure ----

@face('Nerd things', robot_row=dict(k=1))
def ueda(name, o):
    start(.05, samples=52); r = random.Random('masato' + name); rect(0, 0, 9, 9, -.08, c('0a0c14', rough=.7)); M = [material(color=hexcolor(q), metal=.75, rough=.26, coat=.6) for q in ('c8d0dc', '40a8b0', 'd04038', 'e0a030', '6078c0')]; K = c('0c0e14', rough=.4); Y = [lamp(q, 3) for q in ('ffe040', '60f0ff', 'ff5040')]; S = material(color=(.8, .82, .86), metal=1, rough=.25)
    for i, v in enumerate(in_row(name, .172, .92, .92)):
        z = .03 + i * .005; m = M[i % 5]; y_ = Y[i % 3]; x, y = v.x, v.y; rect(x, y - .010, .066, .056, z + .03, m, .06, 0, .005); rect(x, y + .046, .054, .040, z + .03, m, .05, 0, .005); rect(x, y - .010, .040, .026, z + .033, K, .006, 0, .002); [ball((x + (k - 1) * .012, y - .010, z + .034), .0044, Y[(i + k) % 3], sub=2) for k in range(3)]; [ball((x + s * .0135, y + .050, z + .030), .0085, y_, (1, 1, .6), 2) for s in (-1, 1)]; rect(x, y + .034, .028, .006, z + .034, K, .006)
        tube([(x, y + .066, z), (x, y + .080, z)], .0028, S, res=2); ball((x, y + .083, z), .0066, y_, sub=2)
        for s in (-1, 1): tube([(x + s * .036, y + .008, z), (x + s * .050, y - .006, z), (x + s * .048, y - .030, z + .01)], .0075, S, res=3); ball((x + s * .048, y - .034, z + .01), .0105, m, sub=2); rect(x + s * .017, y - .050, .018, .030, z + .02, S, .04, 0, .003); rect(x + s * .019, y - .068, .028, .013, z + .034, m, .05, 0, .003)
    studio_light('ffffff')


# ---- Dr. Bram Visser, walks the forest without a torch, Borneo. Then you see where they are ----

@face('Nature', glow_mushrooms=dict(k=1))
def visser(name, o):
    start(.0, samples=48); r = random.Random('bram' + name); rect(0, 0, 12, 12, -1, c('010805')); C = (('30ffb0', 'd0ffe8'), ('40e0ff', 'd8f8ff'), ('80ff70', 'e8ffd8'))
    for i, v in enumerate(in_row(name, .148, .92, .92)):
        a, b = C[i % 3]; z = i * .004; s = r.uniform(.88, 1.14); q = r.gauss(0, .16); at = lambda x, y: (v.x + (x * math.cos(q) - y * math.sin(q)) * s, v.y + (x * math.sin(q) + y * math.cos(q)) * s); n = 18
        for R, m in ((.125, .022), (.090, .045), (.065, .07)): disc(v.x, v.y + .010, R, -.02 - R * .05 - i * .0001, see_through(a, m), .0004, 26)
        sheet([at(-.0085, .012), at(-.0125, -.064), at(.0125, -.064), at(.0085, .012)], z, lamp(b, .95), .001); cap = lambda w, h: [at(math.cos(k * math.pi / n) * w, .006 + math.sin(k * math.pi / n) * h) for k in range(n + 1)] + [at(-w * .5, -.002), at(0, .004), at(w * .5, -.002)]
        sheet(cap(.062, .054), z + .002, lamp(a, 1.15), .001); sheet(cap(.050, .043), z + .003, lamp(a, 1.7), .001); [ball((*at(x, y), z + .004), 1, lamp(b, 2.2), (k * s, k * s * .8, .001), 2) for x, y, k in ((-.026, .022, .0075), (.008, .036, .0085), (.034, .018, .0060))]; lines([[(*at(x, .004), z + .0025, 1), (*at(x * .35, -.010), z + .0025, .5)] for x in [(-.050 + k * .0125) for k in range(9)]], lamp(b, 1.3), .0016, 1)
    front(2.4)
