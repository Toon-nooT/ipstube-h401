"""Three more makers for the studio (see personas.py). Dark, and one plain subject each."""
from personas5 import *


# ---- Ida Lindqvist, field biologist with a camera, Gotland. She sits still until the small lights come out ----

@face('Nature', field_fireflies=dict(k='flies'), field_plankton=dict(k='plankton'))
def lindqvist(name, o):
    start(.0, samples=48); r = random.Random('ida' + name)
    if o['k'] == 'flies':        # A summer night: they gather on the digit, and the grass is black before the sky
        [rect(0, -1.2 + i * .06, 2, .062, -4, lamp(q, 1)) for i in range(41) for q in ['%02x%02x%02x' % tuple(int(u + (v - u) * min(1, i / 26)) for u, v in zip((22, 72, 78), (3, 7, 20)))]]; t = where(name, 'fredoka', w=1.0, h=1.50); P = [(x, y + .10) for x, y in inside_points(t, r, .058, .012, 9000)]
        for hexa, k, s in (('e8ff50', 14, .0135), ('c8f040', 9, .011)): m = lamp(hexa, k); [ball((x, y, r.uniform(-.05, .05)), s * r.uniform(.8, 1.25), m, sub=2) for i, (x, y) in enumerate(P) if (i % 2 == 0) == (k == 14)]
        for z, s, much in ((-.10, .026, .10), (-.12, .042, .035), (-.14, .062, .014), (-.16, .09, .006)): m = see_through('b8f030', much); [disc(x, y, s, z - i * .0002, m, .0001, 16) for i, (x, y) in enumerate(P)]
        [ball((r.uniform(-.64, .64), r.uniform(-.9, 1.15), -.3), .007, lamp('d0f050', 5), sub=1) for _ in range(9)]; g = c('010302', rough=1)
        for _ in range(150): x = r.uniform(-.72, .72); q = r.uniform(.10, .40); b = r.gauss(0, .07); w = r.uniform(.006, .012); sheet([(x - w, -1.22), (x + w, -1.22), (x + b * .5 + w * .6, -1.22 + q * .6), (x + b, -1.22 + q), (x + b * .5 - w * .6, -1.22 + q * .6)], .2 + r.random() * .1, g, .001)
    else:                        # A wave breaks at night, and wherever it moves the sea lights up
        rect(0, 0, 12, 12, -4, c(BLACK)); S = strokes(name, 1.0, .98, .0)
        for hexa, spread, n, s, k in (('10a0ff', .055, 9, .0045, 3), ('30e8ff', .030, 9, .0055, 6), ('d0ffff', .012, 4, .006, 12)):
            m = lamp(hexa, k)
            for p in S: spots([(v.x + r.gauss(0, spread), v.y + r.gauss(0, spread), s * r.uniform(.6, 1.5)) for v in p for _ in range(n)], .001 * k, m, 8)
        halo(S, '0870ff', ((.17, .020), (.12, .035), (.075, .06)))
        for i in range(10):      # Lines of surf behind it
            y = -1.12 + i * .245; pts = [(-.8 + j * .02, y + math.sin(j * .11 + i * 2) * .035 + noise.noise((j * .06, i * 3.1, 0)) * .05) for j in range(81)]; tube([(*q, -.3) for q in pts], .0022, lamp('0a4a90', .55), res=1)
            spots([(q[0], q[1] + r.gauss(0, .008), r.uniform(.001, .003)) for q in pts for _ in range(3)], -.29, lamp('1878c8', .8), 6)
    front(2.4)


# ---- Tomasz Brandt, network planner, night shift. Every line ends where another begins ----

@face('Travel', night_metro=dict(k='metro'))
def brandt(name, o):
    start(.0, samples=40); rect(0, 0, 12, 12, -1, c('06080e', rough=1)); S = strokes(name, .84, .92, .0); C = ('ff3040', 'ffc020', '20b8ff', '30e080')
    for i, q in enumerate(C):
        off = (i - 1.5) * .056; m = lamp(q, 1.5)
        for p in S:
            if len(p) < 3: disc(p[0].x + off, p[0].y, .026, 0, m, .01); continue
            pts = []
            for j, v in enumerate(p): a, b = p[max(j - 4, 0)], p[min(j + 4, len(p) - 1)]; d = (b - a).normalized(); pts.append(v + Vector((-d.y, d.x, 0)) * off + Vector((0, 0, i * .002)))
            tube(pts, .0225, m, res=4); [ball(e, .0225, m, sub=3) for e in (pts[0], pts[-1])]
    for p in S:                  # Stations: across all four lines
        if len(p) < 9: continue
        n = max(1, round(len(p) * .014 / .42))
        for k in range(n + 1):
            j = min(len(p) - 1, round(k * (len(p) - 1) / n)); a, b = p[max(j - 4, 0)], p[min(j + 4, len(p) - 1)]; d = (b - a).normalized(); s = Vector((-d.y, d.x, 0)) * .088; v = p[j]
            for w, z, m in ((.043, .06, c('06080e', rough=1)), (.027, .09, lamp('ffffff', 1.25))): q = [v - s + Vector((0, 0, z)), v + s + Vector((0, 0, z))]; tube(q, w, m, res=5); [ball(e, w, m, sub=3) for e in q]
    front(2.4)


# ---- Ada Okonjo, stands on a mountain with a telescope and a thermos. An hour is one exposure ----

@face('Space', summit_trails=dict(k='trails'), summit_moon=dict(k='moon'))
def okonjo(name, o):
    r = random.Random('ada')
    if o['k'] == 'trails':       # The sky turns round the pole star; the digit only shows where the stars are bright
        start(.0, samples=40); rect(0, 0, 12, 12, -4, gradient(((0, '101a38'), (1, '02030a')), -1.2, 1.2, 1)); t = where(name, 'paytoneone', w=1.06, h=1.62); cx, cy = .0, .0; dim, M = [], {q: [] for q in ('ffffff', 'a8ccff', 'ffd8a0', '78a8ff')}
        for k in range(230):
            R = .02 + k * .0062; a = r.uniform(0, 7); n = 3 + int(R * 5)
            for _ in range(n):
                q = r.uniform(.35, 1.3); hexa = r.choice(list(M)); steps = max(4, int(q * R / .008)); now = []; dark = []
                for i in range(steps + 1):
                    x, y = cx + math.cos(a + q * i / steps) * R, cy + math.sin(a + q * i / steps) * R
                    if abs(x) > .70 or abs(y) > 1.22: now, dark = (M[hexa].append(now) or []) if now else [], (dim.append(dark) or []) if dark else []; continue
                    if t(x, y):
                        now.append((x, y, .01))
                        if dark: dim.append(dark); dark = []
                    else:
                        dark.append((x, y, 0))
                        if now: M[hexa].append(now); now = []
                if now: M[hexa].append(now)
                if dark: dim.append(dark)
                a += q + r.uniform(.05, .3)
        for hexa, L_, w, k in [(q, v, .0027, 3.2) for q, v in M.items()] + [('4060a0', dim, .0013, .30)]:
            cu = bpy.data.curves.new('trails', 'CURVE'); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = '3D', w, 1
            for p in L_:
                if len(p) < 2: continue
                s = cu.splines.new('POLY'); s.points.add(len(p) - 1)
                for i, v in enumerate(p): s.points[i].co = (*v, 1)
            cu.materials.append(lamp(hexa, k)); link(bpy.data.objects.new('trails', cu))
        pts = [(-.8, -1.3)] + [(-.8 + i * .04, -1.10 + .10 * noise.noise((i * .17, 5, 0)) + .03 * noise.noise((i * .7, 2, 0))) for i in range(41)] + [(.8, -1.3)]; sheet(pts, .2, c('000001', rough=1), .001)
    else:                        # The digit is a piece of the moon, with the sun low beside it
        start(.0, samples=48); rect(0, 0, 9, 9, -3, c('010104')); [ball((r.uniform(-.7, .7), r.uniform(-1.2, 1.2), -2.9), r.choice((.002, .003, .005)), lamp('d8e0ff', 1.6), sub=1) for _ in range(90)]; q = num(name, 'paytoneone', c('b8b4ac', rough=1), w=1.0, h=1.68, depth=.30, bevel=0)
        if q:
            remesh(q, .0075, 14); me = q.data; H = [(r.uniform(-.55, .55), r.uniform(-.9, .9), r.choice((.03, .04, .05, .07, .10, .15))) for _ in range(110)]
            for v in me.vertices:
                if v.co.z < .12: continue
                dz = noise.noise(v.co * 9) * .010 + noise.noise(v.co * 30) * .004
                for x, y, R in H:
                    dx, dy = v.co.x - x, v.co.y - y
                    if abs(dx) < R * 1.5 and abs(dy) < R * 1.5: d = math.hypot(dx, dy) / R; dz += R * (.13 * (d * d - 1) + .05 if d < 1 else .05 * max(0, 1 - (d - 1) * 2.2))
                v.co.z += max(dz, -.035)
        L((-3.2, 2.0, 2.4), 330, 'fff6e8', .25); L((3, -2, 1.5), 14, '6080c0', 1)
    front(2.4)
