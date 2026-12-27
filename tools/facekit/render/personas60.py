"""A quilt, honeycomb, a flock of sheep, a sealed letter, a matchbox, a suitcase, and two more cut from paper"""
from personas59 import *


def lay_quilt(name, o):
    """Patchwork: somebody kept the warm scraps for the digit"""
    start(.05, samples=56); front(2.4); r = random.Random(name + 'quilt'); rect(0, 0, 9, 9, -.40, c(o['thread'], rough=1)); t = shape_of(name, o); W = .118; cloth = lambda q: bump(c(q, rough=.95, sheen=.3), 260, .5, 2, .002)
    for j in range(-11, 12):
        for i in range(-6, 7):
            x, y = i * W, j * W; on = sum(t(x + a * W * .33, y + b * W * .33) for a in (-1, 0, 1) for b in (-1, 0, 1)) >= 5 if name != 'colon' else abs(i) < 2 and 1 < abs(j) < 5; q = pick(r, o, on); p = c(tint(q, r.choice((.72, 1.28))), rough=.95); z = -.352; s = W * .5; rect(x, y, W * .975, W * .975, z, cloth(q), .05, bevel=.016); z += .001; k = r.random()
            if k < .28: a = r.randrange(4); P = [(-s, -s), (s, -s), (s, s), (-s, s)]; mesh('half', [(x + u * .86, y + v * .86, z) for u, v in (P[a], P[(a + 1) % 4], P[(a + 2) % 4])], [(0, 1, 2)], p)
            elif k < .52: [disc(x + u * W * .26, y + v * W * .26, W * .075, z, p, .002, 14) for u in (-1, 0, 1) for v in (-1, 0, 1) if (u + v) % 2 == 0]
            elif k < .74: a = r.choice((0, math.pi / 2)); [rect(x + (0 if a == 0 else v * W * .26), y + (v * W * .26 if a == 0 else 0), W * .80, W * .10, z, p, .002, a) for v in (-1, 0, 1)]
            elif k < .88: rect(x, y, W * .48, W * .48, z, p, .002, math.pi / 4)
    daylight(much=320)


def lay_honey(name, o):
    """Honeycomb: the bees have filled the cells of the digit first"""
    start(.05, samples=72); front(2.4); r = random.Random(name + 'honey'); t = shape_of(name, o); W = .096; R = W / math.sqrt(3); wax, dark = c(o['wax'], rough=.5, coat=.3), [c(q, rough=.8) for q in o['rest']]; gold = [c(q, rough=.06, coat=1) for q in o['hot']]; rect(0, 0, 9, 9, -.46, dark[0]); free = []
    for j in range(-15, 16):
        for i in range(-9, 10):
            x, y = (i + (j % 2) * .5) * W, j * W * .866
            if abs(x) > .76 or abs(y) > 1.28: continue
            on = t(x, y); H = lambda s, z: [(x + R * s * math.cos(math.pi / 6 + math.pi / 3 * k), y + R * s * math.sin(math.pi / 6 + math.pi / 3 * k), z) for k in range(6)]; V = H(1.0, -.28) + H(.84, -.28) + H(.80, -.42)
            mesh('wax', V, [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)] + [(6 + k, 6 + (k + 1) % 6, 12 + (k + 1) % 6, 12 + k) for k in range(6)], wax)
            if on: ball((x, y, -.315), R * .86, r.choice(gold), (1, 1, .42), 3)
            else:
                mesh('floor', H(.82, -.41), [tuple(range(6))], r.choice(dark)); free.append((x, y))
    r.shuffle(free); used = []
    for x, y in free:
        if len(used) < 4 and abs(x) < .56 and abs(y) < 1.1 and all(math.hypot(x - a, y - b) > .45 for a, b in used) and not any(t(x + .09 * math.cos(k), y + .09 * math.sin(k)) for k in range(7)): used.append((x, y)); q = put(thing('e:honeybee'), (x, y, -.16), .20, (0, 0, r.uniform(-.6, .6))); q.scale = (q.scale.x, q.scale.y, q.scale.z * .5)
    daylight(much=330)


def lay_flock(name, o):
    """Sheep on a meadow from above, who happen to stand like this"""
    start(.05, samples=56); r = random.Random(name + 'flock'); rect(0, 0, 9, 9, -.40, bump(c(of(name, o['grass']), rough=1), 60, .8, 5, .010)); t = shape_of(name, o); wool = [bump(c(q, rough=1), 120, .9, 3, .006) for q in ('fcf8ec', 'f4ecdc', 'fffcf4')]; face_ = c('2c2420', rough=.8); G = [c(q, rough=.9) for q in ('5ca044', '78b850', '4c8c3c')]
    def sheep(x, y, m, f):
        a = r.gauss(.5, .9); C, S = math.cos(a), math.sin(a); s = r.uniform(.92, 1.08) * .054; q = ball((x, y, -.31), s, m, (1.32, .95, .95), 3); q.rotation_euler.z = a
        for k in range(7): b = math.tau * k / 7; u, v = 1.0 * s * math.cos(b), .62 * s * math.sin(b); ball((x + u * C - v * S, y + u * S + v * C, -.295), s * .50, m, sub=2)
        q = ball((x + 1.42 * s * C, y + 1.42 * s * S, -.262), s * .50, f, (1.35, .85, .8), 3); q.rotation_euler.z = a
        for e in (-1, 1): ball((x + 1.22 * s * C - e * .42 * s * S, y + 1.22 * s * S + e * .42 * s * C, -.250), s * .20, f, sub=2)
    P = pack_(r, t, .068, tries=40000, tight=1.62)
    if name == 'colon': P = [(x, y, False) for x, y, _ in P if min(math.hypot(x, y - .34), math.hypot(x, y + .34)) > .24] + [(.118 * math.cos(k * math.pi / 3 + .3) * (k < 6), y + .118 * math.sin(k * math.pi / 3 + .3) * (k < 6), True) for y in (.34, -.34) for k in range(7)]
    for x, y, on in P:
        if on: sheep(x, y, r.choice(wool), face_)
        elif r.random() < .75:
            for _ in range(4): leaf_at(x + r.uniform(-.03, .03), y + r.uniform(-.03, .03), -.385, r.uniform(.03, .05), r.uniform(0, 6), r.choice(G), r)
        elif r.random() < .10: disc(x, y, .012, -.385, c(r.choice(('fff4c0', 'f8f8f8', 'f0b0c8'))), .004, 8)
    out = [(x, y) for x, y, on in P if not on and abs(x) < .55 and abs(y) < 1.1 and not any(t(x + .13 * math.cos(k), y + .13 * math.sin(k)) for k in range(7))]
    if out: x, y = r.choice(out); sheep(x, y, bump(c('3c3430', rough=1), 120, .9, 3, .006), c('181414', rough=.8))
    sun_({'sun': 4.2})


def lay_letter(name, o):
    """A letter with a seal, that's gilded where the digit is"""
    start(.05, samples=72); front(2.4); n = nr(name); r = random.Random(name + 'letter'); paper = bump(c(of(name, o['papers']), rough=.95), 60, .2, 5, .004); rect(0, 0, 9, 9, -.50, wood_('4c2c18')); poly([(-.62, -1.12), (.62, -1.12), (.62, 1.12), (-.62, 1.12)], -.44, paper, .02, .003); flap = c(tint(of(name, o['papers']), .93), rough=.95)
    poly([(-.61, 1.11), (.61, 1.11), (0, -.10)], -.416, flap, .012, .003); poly([(-.61, -1.11), (.61, -1.11), (0, -.02)], -.420, c(tint(of(name, o['papers']), .97), rough=.95), .008, .003); ink = c('3c2c4c', rough=.7)
    for k, (y, w) in enumerate(((-.90, .52), (-1.0, .36))): tube([Vector((-w / 2 + w * i / 50, y + .014 * math.sin(i * 1.3 + k) + .010 * math.sin(i * .7), -.408)) for i in range(51)], .0045, ink, res=2)
    q = of(name, o['waxes']); wax = c(q, rough=.28, coat=.7); rib = c(tint(q, .62), rough=.6, sheen=.5)
    for e in (-1, 1): poly([(e * .03, .0), (e * .15, .0), (e * .30, -.80), (e * .235, -.75), (e * .17, -.82)], -.400, rib, .008, .002)
    N = 64; f = [.505 + .022 * math.sin(3 * a + n) + .016 * math.sin(5 * a + 2 * n) + .010 * math.sin(9 * a) for a in (math.tau * k / N for k in range(N))]; poly([(f[k] * math.cos(math.tau * k / N), .06 + f[k] * 1.06 * math.sin(math.tau * k / N)) for k in range(N)], -.395, wax, .07, .025)
    ring_(0, .06, .405, .020, -.325, wax); disc(0, .06, .395, -.318, c(tint(q, .82), rough=.3, coat=.6), .012, 96); rivets([(.440 * math.cos(math.tau * k / 40), .06 + .440 * math.sin(math.tau * k / 40)) for k in range(40)], -.326, wax, .010)
    num(name, o['font'], metal_('f4d078', .2), w=.50, h=.60, at=(0, .06, -.318), depth=.018, bevel=.005); daylight(much=320)


def lay_matches(name, o):
    """The label of a matchbox: two inks on paper, and what the brand is called after"""
    start(.04, samples=48); front(2.4); n = nr(name); bg, a, ink = of(name, o['prints']); what, brand = o['brands'][n % len(o['brands'])]; rect(0, 0, 9, 9, -.60, c('c8b8a0', rough=.95)); rect(0, 0, 1.28, 2.30, -.40, c('d8b484', rough=.9), .16, bevel=.012); [rect(e * .605, 0, .060, 2.26, -.396, bump(c('5c3020', rough=1), 180, .9, 3, .004), .008) for e in (-1, 1)]
    rect(0, 0, 1.12, 2.24, -.394, bump(c(bg, rough=.9), 80, .1, 4, .002), .004); I, A = c(ink, rough=.8), c(a, rough=.8); z = -.392
    for w, h, t in ((1.06, 2.18, .016), (1.01, 2.13, .006)):
        for e in (-1, 1): rect(e * w / 2, 0, t, h + t, z + .005, I, .002); rect(0, e * h / 2, w + t, t, z + .005, I, .002)
    fan(0, .16, .30, 1.10, 0, math.tau, 28, z - .0195, A, .48)
    rect(0, -.80, 1.00, .30, z + .003, A, .003); rect(0, .945, 1.00, .22, z + .003, A, .003); [rect(e * .635, 0, .15, 3, z + .001, c('d8b484', rough=.9), .012) for e in (-1, 1)]; [rect(e * .605, 0, .060, 2.26, z + .004, bump(c('5c3020', rough=1), 180, .9, 3, .004), .004) for e in (-1, 1)]; [rect(0, e * 1.18, 3, .12, z + .001, c('d8b484', rough=.9), .012) for e in (-1, 1)]; disc(0, .16, .50, z + .003, c(bg, rough=.9), .003, 96); ring_(0, .16, .50, .009, z + .003, I)
    num(name, o['font'], I, w=.66, h=.78, at=(0, .16, z + .004), depth=.004, bevel=0); num(brand, 'bevan', c(bg, rough=.8), w=.66, h=.12, at=(.13, -.80, z + .005), depth=.003, bevel=0, stretch=3); num('SAFETY MATCHES', 'BebasNeue', c(bg, rough=.8), w=.88, h=.12, at=(0, .945, z + .005), depth=.003, bevel=0, stretch=3)
    q = put(thing('e:' + what), (-.355, -.80, z + .012), .24); q.scale = (q.scale.x, q.scale.y, q.scale.z * .04); shade_all(q, c(bg, rough=.8)); daylight(much=310)


def lay_luggage(name, o):
    """A label on a suitcase that has been around"""
    start(.05, samples=64); front(2.4); n = nr(name); r = random.Random(name + 'case'); q = of(name, o['cases']); rect(0, 0, 9, 9, -.50, bump(c(q, rough=.6, coat=.25), 45, .5, 5, .008)); belt, brass = bump(c(tint(q, .55), rough=.5, coat=.3), 60, .3, 4, .003), metal_('d8ac54', .28); bg, a, ink = of(name, o['prints']); I, A, B = c(ink, rough=.7), c(a, rough=.7), c(bg, rough=.75)
    for x in (-.545, .545):
        rect(x, 0, .13, 3, -.44, belt, .05, bevel=.012); [tube([Vector((x + e * .052, y, -.436)), Vector((x + e * .052, y + .035, -.436))], .0035, c('e8d8b0', rough=.9), res=2) for e in (-1, 1) for y in (k * .06 - 1.3 for k in range(44))]
        y = 1.06 if x < 0 else -1.04; [rect(x + e * .085, y, .020, .17, -.40, brass, .03, bevel=.006) for e in (-1, 1)]; [rect(x, y + e * .085, .19, .020, -.40, brass, .03, bevel=.006) for e in (-1, 1)]; rect(x, y, .012, .16, -.385, brass, .014)
    tilt = (-.07, .05, .0, .08, -.04)[n % 5]; way = n % 3; z = -.385
    if way == 0: disc(0, 0, .60, z, c('fcf8ec', rough=.8), .010, 128); disc(0, 0, .575, z + .003, B, .004, 128); ring_(0, 0, .54, .010, z + .003, A)
    elif way == 1: rect(0, 0, 1.06, 1.62, z, c('fcf8ec', rough=.8), .010, tilt, bevel=.003); rect(0, 0, 1.00, 1.56, z + .003, B, .004, tilt)
    else: poly([(0, .98), (.62, 0), (0, -.98), (-.62, 0)], z - .010, c('fcf8ec', rough=.8), .010, 0); poly([(0, .93), (.585, 0), (0, -.93), (-.585, 0)], z, B, .003, 0)
    city = ('OSLO', 'CAIRO', 'WIEN', 'NAPOLI', 'TANGER', 'LISBOA', 'OSTENDE', 'ATHENS', 'HAVANA', 'ZERMATT')[n % 10]; zz = z + .006; k = {0: (.56, .64, .06, -.37, .52), 1: (.72, .90, .12, -.56, .78), 2: (.52, .72, .04, -.45, .44)}[way]
    if way == 1: rect(0, -.56, .98, .26, zz - .002, A, .002, tilt)
    q_ = num(name, o['font'], I, w=k[0], h=k[1], at=(0, k[2], zz), depth=.004, bevel=0)
    num(city, 'righteous', B if way == 1 else A, w=k[4], h=.13, at=(0, k[3], zz + .001), depth=.004, bevel=0, stretch=3)
    if way == 1: num('GRAND HOTEL', 'righteous', A, w=.72, h=.085, at=(0, .67, zz), depth=.004, bevel=0, stretch=3)
    daylight(much=320)


def lay_birds_cut(name, o):
    """Birds cut from paper, on their way past the digit"""
    start(.03, samples=48); r = random.Random(name + 'birds'); bg, a, b_, ink = of(name, o['prints']); sheet(bg, r); e = 1 if nr(name) % 2 else -1; B = [(-1, .02), (-.42, .16), (-.12, .10), (.04, .66), (.20, .62), (.26, .10), (.62, .14), (1.0, .34), (.84, .02), (1.0, -.16), (.55, -.10), (.10, -.20), (.0, -.62), (-.14, -.58), (-.20, -.14), (-.62, -.10)]
    for k, (x, y, s, w) in enumerate(((-.36, .98, .20, .3), (.22, 1.02, .13, .2), (.46, .80, .17, .4), (-.44, -.90, .16, .2), (.02, -.98, .20, .35), (.44, -.86, .13, .1))): w += r.uniform(-.15, .15); piece([(e * (x + s * (u * math.cos(w) - v * math.sin(w))), y + s * (u * math.sin(w) + v * math.cos(w))) for u, v in B], -.37 + k * .001, pap(a if k % 3 else b_), r, .004)
    cut_digit(name, -.33, pap(ink), r, h=1.24)


def lay_stairs_cut(name, o):
    """Somebody climbs towards it"""
    start(.03, samples=48); r = random.Random(name + 'stairs'); bg, a, b_, ink = of(name, o['prints']); sheet(bg, r); e = 1 if nr(name) % 2 else -1; N = 7; W = 1.5 / N; H = .115; P = [(.8, -1.4), (-.8, -1.4)]
    for k in range(N): P += [(-.8 + k * W, -1.10 + k * H), (-.8 + (k + 1) * W, -1.10 + k * H)]
    P[-1] = (.8, P[-1][1]); piece([(x * e, y) for x, y in P], -.375, pap(a), r, .008); piece([(x * e, y - .17) for x, y in P[2:]] + [(.8 * e, -1.6), (-.8 * e, -1.6)], -.37, pap(b_), r, .008)
    q = put(thing('e:person_walking'), (-.37 * e, -.755, -.33), .33); q.scale = (q.scale.x * -e, q.scale.y, q.scale.z * .05); shade_all(q, pap(ink)); cut_digit(name, -.33, pap(ink), r, h=1.36, at=(0, .34))


big('Everyday life', lay_quilt, patchwork_quilt=dict(thread='e8e0d0', hot=('d84838', 'e87850', 'c83058', 'f0a058', 'b83048'), rest=('88b0c0', '5888a8', 'c8dcd8', 'a0c0a8', 'e4e8dc', '7098a0')))
big('Nature', lay_honey, honeycomb_cells=dict(wax='e8b858', hot=('f8a818', 'f0980c', 'fcb830'), rest=('4c2c10', '5c3818', '3c220c')))
big('Animals', lay_flock, sheep_flock=dict(font='baloo2', grass=('6cac4c', '78b454', '60a048')))
big('Eras', lay_letter, sealed_letter=dict(font='yesevaone', papers=('f4e8cc', 'f0e0c4', 'ece4d4'), waxes=('a01c28', '1c4c6c', '2c5c38', '5c2458')))
big('Everyday life', lay_matches, matchbox_label=dict(font='bevan', prints=(('f4e4bc', 'd83828', '241c28'), ('f8d860', 'c83020', '1c2c4c'), ('f4e8d0', '1c6c74', '3c1c20'), ('f8e0b0', 'e86828', '1c3850')), brands=(('elephant', 'JUMBO'), ('sailboat', 'CLIPPER'), ('rooster', 'CHANTICLEER'), ('crown', 'REGENT'), ('swan', 'CYGNET'), ('tiger', 'BENGAL'), ('glowing_star', 'POLARIS'))))
big('Travel', lay_luggage, luggage_labels=dict(font='yesevaone', cases=('8c4c24', '2c4c44', '6c2828', '3c3c58'), prints=(('f8dc9c', 'c83828', '1c3450'), ('b8dcd8', '1c5c74', 'a82c20'), ('f8c8a0', '7c2c48', '1c3c4c'))))
big("Artists' manners", lay_birds_cut, cutpaper_birds=dict(prints=(('e8503c', K_, 'f8f0dc', K_), ('78acb0', 'f8f0dc', K_, K_), ('f0b43c', 'd84430', 'f8f0dc', K_), ('24304c', 'f0a838', 'e85838', 'f8f0dc'))))
big("Artists' manners", lay_stairs_cut, cutpaper_stairs=dict(prints=(('f0a42c', 'd84430', '8c2420', K_), ('f4ead4', '3c8490', '1c4c5c', K_), ('d84430', 'f0b43c', K_, 'f8f0dc'), ('88b4ac', 'f4ead4', 'e05838', K_))))
