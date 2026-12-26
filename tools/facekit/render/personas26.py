"""Makers with a coat, a wing or a glass of something (see personas.py)"""
from personas25 import *


# ---- Aoife Lynch, moved to the edge of town for them, Cork. The bins are never safe ----

@face('Animals', fox_row=dict(k=1))
def lynch(name, o):
    start(.05, samples=52); r = random.Random('aoife' + name); rect(0, 0, 9, 9, -.09, c('0a1420', rough=1)); O_ = [c(q, rough=.7) for q in ('f07820', 'e06018', 'f89038')]; W = c('fff4e8', rough=.7); K = c('0c0808', rough=.2, coat=1); D = c('3a2018', rough=.8)
    for i, v in enumerate(in_row(name, .138, .64, .66)):
        z = .02 + i * .004; o_ = v + Vector((0, 0, z)); m = O_[i % 3]; a = r.gauss(0, .08)
        def tri(P, h, q): mesh('part', [(o_.x + x, o_.y + y, z + h) for x, y in P] + [(o_.x + x, o_.y + y, z + h - .03) for x, y in P], [tuple(range(len(P)))] + [(k, k + len(P), (k + 1) % len(P) + len(P), (k + 1) % len(P)) for k in range(len(P))], q)
        ball(o_ + Vector((0, .006, 0)), .058, m, (1.12, .86, .7), 4); radii(tube([o_ + Vector((0, y, .022 + (.03 - y) * .22)) for y in (.0, -.026, -.050, -.062)], 1, W, res=6), lambda e, n: (.020, .018, .012, .007)[e]); ball(o_ + Vector((0, -.060, .042)), .0095, K, sub=3)
        for s in (1, -1): tri([(s * .012, .040), (s * .062, .030), (s * .050, .100)], .020, m); tri([(s * .026, .046), (s * .052, .040), (s * .046, .080)], .024, D); ball(o_ + Vector((s * .040, -.024, .016)), .021, W, (1, .66, .7), 3); ball(o_ + Vector((s * .027, .010, .038)), .0095, K, sub=3); ball(o_ + Vector((s * .025, .013, .0440)), .0024, lamp('ffffff', 1.4), sub=2)
    studio_light('fff0dc', much=230); front(1.80)


# ---- Edith Crabtree, taps the window at seven sharp and so do they, Skipton ----

@face('Winter festivities', robin_row=dict(k=1))
def crabtree(name, o):
    start(.05, samples=52); r = random.Random('edith' + name); rect(0, 0, 9, 9, -.09, c('0e1a34', rough=1)); B = c('8c6c50', rough=.8); R_ = [c(q, rough=.75) for q in ('ff4818', 'f83c10', 'ff5c20')]; W = c('f4f0ec', rough=.8); K = c('080608', rough=.12, coat=1); S = c('f8fcff', rough=.8); Y = c('e0a030', rough=.5)
    for i, v in enumerate(in_row(name, .136, .64, .66)):
        o_ = v + Vector((0, 0, .02 + i * .004)); ball(o_, .062, B, (1.0, .96, .7), 4); ball(o_ + Vector((0, -.012, .012)), .051, R_[i % 3], (1, 1.0, .75), 4); ball(o_ + Vector((0, -.042, .016)), .034, W, (1.1, .62, .8), 3)
        for s in (1, -1): turned(o_ + Vector((s * .054, -.010, .006)), B, (.016, .038, .024), s * .25, 3); ball(o_ + Vector((s * .021, .018, .046)), .0072, K, sub=3); ball(o_ + Vector((s * .019, .021, .0525)), .0022, lamp('ffffff', 1.4), sub=2)
        q = cylinder(o_ + Vector((0, .004, .056)), .0085, .020, Y, (.9, 0, 0), 12, r2=.0008)
        if i % 4 == 0: ball(o_ + Vector((0, .050, .006)), .036, S, (1.15, .42, .8), 3); ball(o_ + Vector((.010, .060, .008)), .020, S, (1, .6, .8), 3)
    studio_light('fff4e8', much=230); front(1.80)


# ---- Rani Deshmukh, saw one once, for four seconds, Ranthambore. Has drawn nothing else since ----

@face('Animals', tiger_stripes=dict(k=1))
def deshmukh(name, o):
    start(.0, samples=32); t = where(name, 'paytoneone', w=1.03, h=1.69); g = .0060; A, B = field(t, g, 94, 154); F = {}; C = ('a83804', 'd85808', 'f87c10', 'ffa028', 'ffc860')
    for (i, j), d in B.items():
        if d == 0: continue
        x, y = i * g, j * g; w = noise.noise((x * 2.2, y * 2.2, 3)) * .16 + noise.noise((x * 7, y * 7, 8)) * .035; s = math.sin((y + w + abs(x) * .22) * 34 + noise.noise((x * 3, y * 1.2, 5)) * 3.2); wide = .30 + noise.noise((x * 4, y * 4, 12)) * .75; e = min(1, d / 14); k = max(0, min(4, int(e * 3.4 + noise.noise((x * 40, y * 12, 2)) * 1.3 + .6))); F.setdefault('0a0504' if s > wide else C[k], []).append((x, y))
    rect(0, 0, 9, 9, -.2, lamp('030201', 1), .001); cells(F, g, 0, 1.05)
    for R, m in ((.03, .05), (.07, .02)): num(name, 'paytoneone', see_through('ff7010', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, -.05 - R), w=1.03, h=1.69)
    front(2.4)


# ---- Gilberto Reyes, sits still for six hours so one will land, Iquitos ----

@face('Animals', morpho_wing=dict(k=1))
def reyes(name, o):
    start(.0, samples=32); r = random.Random('gilberto'); t = where(name, 'paytoneone', w=1.03, h=1.69); g = .0062; A, B = field(t, g, 90, 148); S = [(r.uniform(-.62, .62), r.uniform(-.98, .98)) for _ in range(85)]; F = {}; C = ('0c1878', '1030b8', '1858e8', '2888ff', '48b8ff', '90e8ff')
    for (i, j), d in B.items():
        if d == 0: continue
        x, y = i * g, j * g; D = sorted(((x - a) ** 2 * 2.6 + (y - b) ** 2) for a, b in S)[:2]; e = math.sqrt(D[1]) - math.sqrt(D[0]); sheen = .5 + .5 * math.sin(x * 5 + y * 3.4 + noise.noise((x * 2, y * 2, 4)) * 3); k = int(sheen * 4.2 + min(1, e / .09) * 1.6 + (.35 if (i + j) % 3 == 0 else 0)); q = '04040c' if e < .010 or d < 3.4 else C[max(0, min(5, k))]
        F.setdefault(q, []).append((x, y))
    rect(0, 0, 9, 9, -.2, lamp('010206', 1), .001); cells(F, g, 0, 1.05)
    for R, m in ((.03, .06), (.07, .025)): num(name, 'paytoneone', see_through('2070ff', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, -.05 - R), w=1.03, h=1.69)
    front(2.4)


# ---- Ottoline Marsh, lays tiles with her eyes shut, Bath. They always meet ----

@face('Mathematics', truchet_neon=dict(k=1))
def marsh(name, o):
    start(.0, samples=44); r = random.Random('ottoline' + name); t = where(name, 'paytoneone', w=1.03, h=1.69); rect(0, 0, 9, 9, -.2, lamp('020208', 1), .001); g = .098; M = [lamp(q, 2.4) for q in ('20e8ff', 'ff40c0')]; H = [see_through(q, .10) for q in ('10a0ff', 'ff1090')]
    for j in range(-10, 11):
        for i in range(-7, 8):
            cx, cy = i * g, j * g; turn = r.random() < .5
            for s in (1, -1):
                ox, oy = (cx + s * g / 2, cy + s * g / 2) if turn else (cx + s * g / 2, cy - s * g / 2); a0 = math.atan2(cy - oy, cx - ox); run = []
                for k in range(17):
                    a = a0 + (k / 16 - .5) * math.pi / 2; v = Vector((ox + math.cos(a) * g / 2, oy + math.sin(a) * g / 2, 0))
                    if t(v.x, v.y): run.append(v)
                    if (not t(v.x, v.y) or k == 16) and run:
                        if len(run) > 1: q = (i + j + (s > 0)) % 2; tube(run, .0085, M[q], res=3); tube([p + Vector((0, 0, .008)) for p in run], .0032, lamp('ffffff', 1.8), res=2); tube([p - Vector((0, 0, .04)) for p in run], .026, H[q], res=4)
                        run = []
    front(2.4)


# ---- Hana Kobayashi, sweeps the temple steps in November and never finishes, Kyoto ----

@face('Nature', ginkgo_gold=dict(k=1))
def hkobayashi(name, o):
    start(.05, samples=52); r = random.Random('hana' + name); rect(0, 0, 9, 9, -.09, c('0a0c14', rough=.8)); t = where(name, 'paytoneone', w=.98, h=1.62); C = [material(color=hexcolor(q), rough=.45, coat=.3, emit=hexcolor(q), strength=.10) for q in ('ffc818', 'f8b010', 'ffd840', 'e89c10')]; K = c('c89820', rough=.6)
    for n, (x, y) in enumerate(inside_points(t, r, .047, .018, 9000, 800)):
        a0 = r.random() * math.tau; s = r.uniform(.062, .082); z = r.uniform(0, .05) + n * .00004; tilt = r.uniform(-.25, .25); O_ = Vector((x, y, z)) - Vector((math.cos(a0), math.sin(a0), 0)) * s * .55; V, F = [tuple(O_)], []
        for k in range(19): f = (k / 18 - .5) * 2.1; q = s * (1 - .30 * math.exp(-(f / .10) ** 2)) * (1 + .03 * math.sin(k * 2.4)); V.append((O_.x + math.cos(a0 + f) * q, O_.y + math.sin(a0 + f) * q, z + .010 + math.sin(f * 2) * s * tilt + (k % 2) * .0022))
        F = [(0, k + 1, k + 2) for k in range(18)]; mesh('leaf', V, F, C[r.randrange(4)]); tube([O_, O_ - Vector((math.cos(a0 + .2), math.sin(a0 + .2), -.02)) * s * .55], .0022, K, res=2)
    studio_light('fff0d0', much=240)


# ---- Lucien Marchetti, opens the last bottle at a minute to twelve, Reims ----

@face('Feasts and special days', champagne_bubbles=dict(k=1))
def lmarchetti(name, o):
    start(.0, samples=48); r = random.Random('lucien' + name); t = where(name, 'paytoneone', w=1.02, h=1.68); fade(-.3, ((0, '140a02'), (1, '040201')), strength=.8); done = []; G = ('ffd878', 'ffe8a8', 'ffc850', 'fff4d0')
    for s in (.042, .032, .024, .017, .012, .008):
        for x, y in inside_points(t, r, s * 1.7, s * .8, 5000, 600):
            if any(math.dist((x, y), q[:2]) < (q[2] + s) * .92 for q in done): continue
            done.append((x, y, s)); q = r.choice(G); disc(x, y, s, 0, see_through(q, .16), .0004, 32); a = torus(s * .93, s * .085 + .0008, lamp(q, 1.9), 40, 6); a.location = (x, y, .004); disc(x - s * .36, y + s * .40, s * .20, .012, lamp('ffffff', 2.6), .001, 14); disc(x + s * .30, y - s * .42, s * .10, .012, lamp('ffe0a0', 1.8), .001, 12)
    for _ in range(26): x, y, s = r.uniform(-.66, .66), r.uniform(-1.1, 1.15), r.uniform(.004, .009); a = torus(s, .0014, lamp('c89840', .7), 20, 5); a.location = (x, y, -.05)
    for R, m in ((.0, .07), (.04, .035), (.08, .014)): num(name, 'paytoneone', see_through('ffb030', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, -.1 - R), w=1.02, h=1.68)
    front(2.4)
