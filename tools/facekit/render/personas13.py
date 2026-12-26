"""Makers with a laboratory, a telescope or a computer that fills the room (see personas.py)"""
import colorsys
from personas12 import *


def rainbow(u, light=1.0):
    r, g, b = colorsys.hsv_to_rgb(u % 1, .82, light); return '%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))


# ---- Ruth Adler, threaded memory by hand, Waltham, 1958. One bit, one ring, one good pair of glasses ----

@face('Old computers', core_memory=dict(k=1))
def adler(name, o):
    start(.05, samples=52); rect(0, 0, 9, 9, -.10, c('0a0f0c', rough=.6)); t = where(name, 'paytoneone', w=1.04, h=1.70); g = .070; W = material(color=hexcolor('d87838'), metal=1, rough=.25); F = c('2a2c30', rough=.45, coat=.3); O = material(color=hexcolor('ff9020'), rough=.3, emit=hexcolor('ff7a10'), strength=2.2); on = []
    lines([[(i * g, -1.3, 0), (i * g, 1.3, 0)] for i in range(-10, 11)], W, .0042, 2); lines([[(-.8, j * g, .010), (.8, j * g, .010)] for j in range(-18, 19)], W, .0042, 2)
    lines([[(-.8, (j - 10) * g - .01, .02), (-.8 + 1.6, (j - 10) * g + 1.6 - .01, .02)] for j in range(-16, 12, 1)], c('c02020', rough=.4), .0028, 2)
    for j in range(-17, 18):
        for i in range(-9, 10):
            x, y = i * g, j * g; lit = t(x, y); q = torus(.0225, .0085, O if lit else F, 20, 8); q.location = (x, y, .006); q.rotation_euler = (math.radians(58), 0, math.radians(45 if (i + j) % 2 else -45))
            if lit: on.append((x, y))
    for R, m in ((.034, .10), (.052, .035)): spots([(x, y, R) for x, y in on], .055 + R * .1, see_through('ff8010', m), 16)
    studio_light('fff0dc', much=120)


# ---- Professor Ngozi Eze, weighs planets for a living, Nsukka. Would like to be asked about the rings ----

@face('Space', banded_giant=dict(k=1))
def eze(name, o):
    start(.0, samples=56); r = random.Random('ngozi'); rect(0, 0, 9, 9, -3, c('010104')); [ball((r.uniform(-.7, .7), r.uniform(-1.2, 1.2), -2.9), r.choice((.002, .003, .005)), lamp('d8e0ff', 1.6), sub=1) for _ in range(90)]; q = num(name, 'paytoneone', c('e0b080'), w=1.0, h=1.62, depth=.34, bevel=.0, at=(0, 0, -.17)); B = ('e8c890', 'c88a50', 'f0dcb0', 'a86038', 'e0a868', 'f4e4c0', 'b87444', 'd8a870')
    if q:
        remesh(q, .0085, 22); me = q.data; me.materials.clear(); [me.materials.append(c(b, rough=.75)) for b in B]; tilt = .30
        def band(p): y = p.y + p.x * tilt + noise.noise((p.x * 5, p.y * 14, p.z * 5)) * .020; return int((y + 3) / .052 + noise.noise((0, round(y / .052) * 3.3, 0)) * 1.2) * 5 % 8
        me.polygons.foreach_set('material_index', [band(p.center) for p in me.polygons]); me.update()
    for k, (R, w, h, m) in enumerate(((.60, .020, 'd8b888', .8), (.655, .026, 'f0dcb8', 1), (.72, .010, 'a88860', .6), (.755, .022, 'e0c8a0', .9))):
        n = 160; v = []; f = []
        for i in range(n + 1): a = i * math.tau / n; [v.append((math.cos(a) * s, math.sin(a) * s, 0)) for s in (R - w, R + w)]
        f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; e = mesh('ring', v, f, material(color=hexcolor(h), rough=.6, emit=hexcolor(h), strength=.10 * m)); e.rotation_euler = (math.radians(74), math.radians(-16), 0); e.location = (0, 0, 0)
    L((-2.8, 2.0, 3.2), 300, 'fff4e0', .3); L((3, -2, 1.5), 12, '6080c0', 1); front(2.4)


# ---- Paulina Reiss, lecture assistant, Vienna. Blows the bubbles, turns off the light, says nothing ----

@face('Physics and science', soap_foam=dict(k=1))
def reiss(name, o):
    start(.0, samples=44); r = random.Random('paulina' + name); rect(0, 0, 12, 12, -1, c('020208')); t = where(name, 'paytoneone', w=1.02, h=1.68); done = []; F = {}
    for s in (.098, .078, .058, .042, .030, .020, .013):
        for x, y in inside_points(t, r, s * 1.7, s * .90, 5000, 900):
            if any(math.dist((x, y), q[:2]) < (q[2] + s) * .985 for q in done): continue
            done.append((x, y, s))
    for x, y, s in done:
        u = r.random(); n = 40
        for k, (f, w, k2) in enumerate(((1, .055, 2.4), (.90, .030, 1.3), (.80, .018, .7))):
            for part in range(8):        # Its colours run round it
                h = rainbow(round((u + part / 8 + k * .22) * 12) / 12); F.setdefault((h, k2), []).append([(x + math.cos(a) * s * f, y + math.sin(a) * s * f, .001 * k, w * s) for a in [(part + e / 5) * math.tau / 8 for e in range(6)]])
        a0 = 2.2; F.setdefault(('ffffff', 5), []).append([(x + math.cos(a0 + e * .12) * s * .66, y + math.sin(a0 + e * .12) * s * .66, .004, s * .07 * (1 - abs(e - 2.5) / 3)) for e in range(6)]); disc(x, y, s * .97, -.02, see_through(rainbow(u), .035), .001, 30)
    for (h, k), p in F.items(): lines(p, lamp(h, k), 1.0, 2)
    front(2.4)


# ---- Station engineer Yuki Tanabe, unfolds things in orbit. Two hours for the left wing ----

@face('Space', solar_array=dict(k=1))
def tanabe(name, o):
    start(.0, samples=56); r = random.Random('yuki'); rect(0, 0, 9, 9, -4, c('010104')); [ball((r.uniform(-.75, .75), r.uniform(-.7, 1.2), -3.9), r.choice((.002, .003, .004)), lamp('d8e0ff', 1.6), sub=1) for _ in range(80)]
    for R, h, k in ((3.10, '0a3a90', .25), (3.06, '1860c8', .5), (3.03, '50a8ff', 1.0), (3.012, 'c0e8ff', 1.8), (3.0, '041026', 1)): disc(.35, -4.02, R, -2 + (3.1 - R), lamp(h, k), .001, 256)
    t = where(name, 'paytoneone', w=1.04, h=1.70); g, h = .064, .056; C = [material(color=hexcolor(q), metal=.6, rough=.16, coat=1, emit=hexcolor(q), strength=.16) for q in ('1838a0', '1c44b8', '142e88', '2450cc')]; G = material(color=hexcolor('f0b040'), metal=1, rough=.25); num(name, 'paytoneone', G, depth=.05, bevel=.008, at=(0, 0, -.06), w=1.04, h=1.70, offset=.004); D = c('0a0c14', rough=.5); num(name, 'paytoneone', D, depth=.01, bevel=0, at=(0, 0, -.008), w=1.04, h=1.70, offset=-.014); bus = []
    for j in range(-17, 18):
        for i in range(-10, 11):
            x, y = i * g, j * h
            if all(t(x + a * g * .46, y + b * h * .46) for a in (-1, 1) for b in (-1, 1)): rect(x, y, g * .92, h * .92, .008, r.choice(C), .005, 0, .001); bus += [[(x + s * g * .2, y - h * .45, .010), (x + s * g * .2, y + h * .45, .010)] for s in (-1, 1)]
    lines(bus, material(color=(.8, .84, .95), metal=1, rough=.3), .0011); L((-2.6, 2.4, 3.2), 260, 'fffaf0', .3, 1.4); L((1.0, -3, 2.5), 110, '4090ff', 1.0); surroundings('ffffff 80b0ff 2040a0', .7, 2); front(2.4)


# ---- Karl Oster, names elements by their light, Heidelberg. Sodium is always first at the party ----

@face('Physics and science', spectral_lines=dict(k=1))
def oster(name, o):
    start(.0, samples=40); r = random.Random('karl'); rect(0, 0, 12, 12, -1, c('020204')); t = where(name, 'paytoneone', w=1.06, h=1.74); x = -.60; X = []
    while x < .60: w = r.choice((.0022, .0032, .0032, .0050, .0085)); x += w + r.uniform(.004, .016); X.append((x, w)); x += w
    for x, w in X:
        h = rainbow(.0 + (x + .6) / 1.2 * .78); run = []; far = []; y = -1.15
        while y <= 1.15:
            if t(x, y): run.append((x, y, 0))
            elif run: far.append(run); run = []
            y += .004
        if run: far.append(run)
        far = [p for p in far if len(p) > 4]
        if not far: continue
        for p in far: a, b = p[0], p[-1]; rect(x, (a[1] + b[1]) / 2, w * 2, b[1] - a[1], .004, lamp(h, r.choice((1.6, 2.6, 4))), .002); [rect(x, (a[1] + b[1]) / 2, w * 2 + e, b[1] - a[1] + e * .3, -.002 - e * .1, see_through(h, m), .0005) for e, m in ((.012, .10), (.028, .035))]
        rect(x, 0, w * .8, 2.6, -.02, lamp(h, .045), .001)
    front(2.4)


# ---- Roland Fuchs, keeps the last departure board alive, Frankfurt. Listen ----

@face('Travel', flip_dots=dict(k=1))
def fuchs(name, o):
    start(.05, samples=52); r = random.Random('roland' + name); rect(0, 0, 9, 9, -.03, c('08090a', rough=.6)); t = where(name, 'paytoneone', w=1.06, h=1.72); g = .062; Y = [material(color=hexcolor(q), rough=.42, emit=hexcolor(q), strength=.22) for q in ('f4e020', 'ecd818', 'f8e838')]; K = c('17191c', rough=.4, coat=.2); D = c('030304', rough=.9)
    for j in range(-19, 20):
        for i in range(-11, 12):
            x, y = i * g, j * g; lit = t(x, y); disc(x, y, .0295, -.006, D, .004, 24); a = r.gauss(0, .03) if r.random() > .02 else .9; q = cylinder((x, y, .002), .0262, .004, r.choice(Y) if lit else K, (a * .7, a * .7, 0), 22); disc(x + .019, y - .019, .0082, .008, D, .012, 10)
    studio_light('ffffff', much=150)


# ---- Ingrid Solberg, builds crystals out of balls and sticks, Trondheim. The real ones are smaller ----

@face('Physics and science', atom_lattice=dict(k=1))
def solberg(name, o):
    start(.05, samples=52); r = random.Random('ingrid' + name); rect(0, 0, 9, 9, -.20, c('080a12', rough=.6)); t = where(name, 'paytoneone', w=1.02, h=1.66); C = [material(color=hexcolor(q), rough=.14, coat=1) for q in ('e02838', '2870f0', 'f4f4f8')]; S = material(color=(.72, .74, .80), metal=1, rough=.25); g = .118; P = {}
    for j in range(-11, 12):
        for i in range(-7, 8):
            x, y = (i + (.5 if j % 2 else 0)) * g, j * g * .84
            if t(x, y): P[(i, j)] = Vector((x, y, .02 if (i + j) % 2 else -.05))
    pts = list(P.items()); links = []
    for a, (k, p) in enumerate(pts):
        links += [(p, q) for _, q in pts[a + 1:] if (p - q).length < g * 1.32]; ball(p, (.041, .035, .030)[(k[0] + 2 * k[1]) % 3], C[(k[0] + 2 * k[1]) % 3], sub=4)
    lines([[p, q] for p, q in links], S, .0085, 4); studio_light('ffffff')


# ---- Salma Nasser, keeps the calendar, Sanaa. Twenty-nine days, or thirty, she'll tell you tonight ----

@face('Space', moon_phases=dict(k=1))
def nasser(name, o):
    start(.0, samples=44); r = random.Random('salma'); rect(0, 0, 12, 12, -1, c('03040e')); spots([(r.uniform(-.7, .7), r.uniform(-1.2, 1.2), r.uniform(.0012, .0032)) for _ in range(110)], -.9, lamp('a0b0e0', 1), 6); V = in_row(name, .152, .94, .96); D = lamp('3a4a86', 1); M = lamp('fff2cc', 1.5); G = lamp('dcc898', 1.35); s = .066
    order = sorted(range(len(V)), key=lambda i: (-round(V[i].y / .10), V[i].x))
    for k, i in enumerate(order):
        x, y = V[i].x, V[i].y; u = (k + 2.5) % 9 / 9; e = math.cos(u * math.tau); right = u < .5; n = 24; rim_ = [(x + math.sin(a) * s * (1 if right else -1), y + math.cos(a) * s) for a in [math.pi * q / n for q in range(n + 1)]]; inner = [(x + math.sin(a) * s * e * (1 if right else -1), y + math.cos(a) * s) for a in [math.pi * q / n for q in range(n, -1, -1)]]
        disc(x, y, s, 0, D, .002, 48); v = [(a, b, .004) for a, b in rim_] + [(a, b, .004) for a, b in inner[::-1]]; f = [(q, q + 1, q + 1 + n + 1, q + n + 1) for q in range(n)]; mesh('moon', v, f, M); [disc(x, y, R, -.003 - R * .01, see_through('fff0c0', m * (1 - e) / 2), .0005, 36) for R, m in ((.082, .06), (.105, .025))]
        for cx, cy, w in ((-.018, .020, .013), (.016, .008, .010), (.004, -.026, .015), (-.026, -.012, .008), (.030, -.014, .006)):
            lit = (cx * (1 if right else -1)) > math.sqrt(max(0, s * s - cy * cy)) * e + w
            if lit: disc(x + cx, y + cy, w, .006, G, .001, 18)
    front(2.4)
