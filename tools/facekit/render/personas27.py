"""Makers for the last days of the year (see personas.py)"""
from personas26 import *


# ---- Bao Zhang, volunteers on Sundays and smells of bamboo till Wednesday, Chengdu ----

@face('Animals', panda_row=dict(k=1))
def baozhang(name, o):
    start(.05, samples=52); r = random.Random('bao' + name); rect(0, 0, 9, 9, -.09, c('12402a', rough=1)); W = c('fcf8f4', rough=.8); B = c('16161c', rough=.7, coat=.2); K = c('040404', rough=.1, coat=1)
    for i, v in enumerate(in_row(name, .138, .64, .66)):
        o_ = v + Vector((0, 0, .02 + i * .004)); a = r.gauss(0, .10); ball(o_, .062, W, (1.08, .94, .72), 4); ball(o_ + Vector((0, -.018, .040)), .0125, B, (1.2, .75, .7), 3); tube([o_ + Vector((x, -.036 + abs(x) * -.25 + .004, .042)) for x in (-.012, 0, .012)], .0018, B, res=2)
        for s in (1, -1): ball(o_ + Vector((s * .046, .050, .006)), .0250, B, (1, 1, .7), 3); turned(o_ + Vector((s * .026, .006, .033)), B, (.0150, .0205, .012), s * -.6, 3); ball(o_ + Vector((s * .024, .010, .0445)), .0062, W, sub=2); ball(o_ + Vector((s * .024, .010, .0480)), .0042, K, sub=2)
    studio_light('ffffff', much=220); front(1.80)


# ---- Marit Nygaard, keeps the lamp on over the box, Easter to October, Stavanger ----

@face('Animals', chick_row=dict(k=1))
def nygaard(name, o):
    start(.05, samples=52); r = random.Random('marit' + name); rect(0, 0, 9, 9, -.09, c('10182c', rough=1)); Y = [bump(c(q, rough=.95), 90, .5, 4, .006) for q in ('ffd820', 'ffc818', 'ffe450')]; K = c('080604', rough=.1, coat=1); O_ = c('ff8010', rough=.45)
    for i, v in enumerate(in_row(name, .136, .64, .66)):
        o_ = v + Vector((0, 0, .02 + i * .004)); m = Y[i % 3]; ball(o_, .061, m, (1.04, .96, .72), 4)
        for s in (1, -1): turned(o_ + Vector((s * .056, -.012, .004)), m, (.014, .030, .022), s * .5, 3); ball(o_ + Vector((s * .024, .014, .039)), .0084, K, sub=3); ball(o_ + Vector((s * .022, .0175, .0465)), .0026, lamp('ffffff', 1.4), sub=2); ball(o_ + Vector((s * .036, -.006, .036)), .0100, c('ffa050', rough=.9), (1, .7, .4), 2)
        mesh('beak', [(o_.x - .014, o_.y, o_.z + .040), (o_.x + .014, o_.y, o_.z + .040), (o_.x, o_.y - .018, o_.z + .044), (o_.x, o_.y - .004, o_.z + .066)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], O_); [tube([o_ + Vector((s * .004, .052, 0)), o_ + Vector((s * .014, .074, .004))], .0036, m, res=2) for s in (-1, 0, 1)]
    studio_light('fff4e0', much=230); front(1.80)


# ---- Wilhelmina Pott, bakes four hundred and eats the broken ones, Nuremberg ----

@face('Winter festivities', ginger_men=dict(k=1))
def pott(name, o):
    start(.05, samples=52); r = random.Random('mina pott' + name); rect(0, 0, 9, 9, -.09, c('081c20', rough=1)); G = [bump(c(q, rough=.75), 80, .35, 4, .006) for q in ('b86828', 'a85c20', 'c47430')]; I = c('fffaf4', rough=.4, coat=.5); B = [shiny(q, .15) for q in ('f02838', '20b050', 'ffc020')]
    for i, v in enumerate(in_row(name, .136, .62, .65)):
        o_ = v + Vector((0, 0, .02 + i * .004)); m = G[i % 3]; a = r.gauss(0, .12); R = Matrix.Rotation(a, 4, 'Z'); P = lambda x, y, z=0: o_ + R @ Vector((x, y, z)); ball(P(0, .036), .032, m, (1, 1, .42), 4)
        for p, q in (((0, .010), (0, -.022)), ((-.052, .004), (.052, .004)), ((0, -.018), (-.030, -.058)), ((0, -.018), (.030, -.058))): k = tube([P(p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e) for e in (0, .5, 1)], .0170, m, res=5); k.scale = (1, 1, 1); ball(P(*q), .0172, m, sub=3); ball(P(*p), .0172, m, sub=3)
        [ball(P(s * .011, .042, .0135), .0040, I, (1, 1, .5), 2) for s in (1, -1)]; tube([P(math.sin(b) * .014, .036 - math.cos(b) * .012, .0140) for b in (-.9, -.5, 0, .5, .9)], .0022, I, res=2); [ball(P(0, y, .0165), .0052, B[(i + k) % 3], (1, 1, .7), 2) for k, y in enumerate((.004, -.012))]
        for (x, y), u in (((-.046, .004), (0, 1)), ((.046, .004), (0, 1)), ((-.026, -.051), (.8, -.6)), ((.026, -.051), (.8, .6))): tube([P(x + u[0] * e, y + u[1] * e, .0170 - abs(e) * .35) for e in (-.014, -.005, .005, .014)], .0021, I, res=2)
    studio_light('fff0dc', much=240); front(1.80)


# ---- Socorro Vidal, grows them in the dark, fourteen hours a night, Taxco ----

@face('Winter festivities', poinsettia=dict(k=1))
def vidal(name, o):
    start(.05, samples=52); r = random.Random('socorro' + name); rect(0, 0, 9, 9, -.09, c('05100a', rough=1)); t = where(name, 'paytoneone', w=.98, h=1.62); C = [c(q, rough=.5, coat=.35) for q in ('e81828', 'd01020', 'f83038', 'c00c20')]; G = c('186830', rough=.6); Y = shiny('ffd030', .3, .3)
    def leaf(p, a, l, w, z, m):
        u = Vector((math.cos(a), math.sin(a), 0)); n = Vector((-u.y, u.x, 0)); V = [p + Vector((0, 0, z))]; V += [p + u * l * e + n * s * w * f + Vector((0, 0, z + .012 * math.sin(e * 3) + (.0 if s else .006))) for e, f in ((.25, .7), (.5, 1), (.75, .62)) for s in (-1, 0, 1)] + [p + u * l + Vector((0, 0, z - .004))]
        mesh('leaf', [tuple(x) for x in V], [(0, 1, 2), (0, 2, 3), (1, 4, 5, 2), (2, 5, 6, 3), (4, 7, 8, 5), (5, 8, 9, 6), (7, 10, 8), (8, 10, 9)], m)
    for n_, (x, y) in enumerate(inside_points(t, r, .108, .030, 9000, 300)):
        p = Vector((x, y, r.uniform(0, .02))); a0 = r.random() * 6; [leaf(p, a0 + k * math.tau / 5 + .3, .094, .024, -.018, G) for k in range(5)]; [leaf(p, a0 + k * math.tau / 6, .086, .026, 0, C[r.randrange(4)]) for k in range(6)]; [leaf(p, a0 + (k + .5) * math.tau / 5, .054, .018, .014, C[r.randrange(4)]) for k in range(5)]; [ball(p + Vector((math.cos(b) * .008, math.sin(b) * .008, .030)), .0052, Y, sub=2) for b in (0, 2.1, 4.2)]
    studio_light('fff4ec', much=250)


# ---- Kofi Annor, wires the cells himself and sleeps under them, Kumasi ----

@face('Nerd things', hex_pulse=dict(k=1))
def annor(name, o):
    start(.0, samples=40); t = where(name, 'paytoneone', w=1.04, h=1.70); rect(0, 0, 9, 9, -.2, lamp('010308', 1), .001); g = .076; C = [lamp(q, m) for q, m in (('0c7888', 1.3), ('1094a0', 1.4), ('18b8b8', 1.5), ('48e8d8', 1.7), ('c0fff4', 2.0))]; D = lamp('04101a', 1)
    for j in range(-17, 18):
        for i in range(-10, 11):
            x, y = (i + (.5 if j % 2 else 0)) * g, j * g * .866; on = sum(t(x + math.cos(a) * .024, y + math.sin(a) * .024) for a in [k * math.tau / 6 for k in range(6)]) + 2 * t(x, y) >= 5
            if on: k = max(0, min(4, int((math.sin(math.hypot(x + .1, y - .2) * 9 + noise.noise((x * 3, y * 3, 2)) * 2.4) + 1) * 2.4 + .3))); cylinder((x, y, 0), .0385, .01, C[k], (0, 0, math.pi / 6), 6)
            elif abs(x) < .75: cylinder((x, y, -.02), .0385, .01, D, (0, 0, math.pi / 6), 6)
    for R, m in ((.03, .05), (.07, .02)): num(name, 'paytoneone', see_through('20c0c0', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, -.05 - R), w=1.04, h=1.70)
    front(2.4)


# ---- Elisabet Roos, lets go of the brush and waits, Turku ----

@face('Materials', ink_bloom=dict(k=1))
def roos(name, o):
    start(.0, samples=32); t = where(name, 'paytoneone', w=1.03, h=1.69); g = .0060; A, B = field(t, g, 94, 154); F = {}; import colorsys
    for (i, j), d in B.items():
        if d == 0: continue
        x, y = i * g, j * g; a = noise.noise((x * 2.1, y * 2.1, 1)); b = noise.noise((x * 2.1, y * 2.1, 9)); u, v = x + a * .30, y + b * .30; n = noise.noise((u * 2.4, v * 2.4, 5)); f = abs(noise.noise((u * 8, v * 8, 3))) + abs(noise.noise((u * 19, v * 19, 7))) * .5; l = max(.10, min(1, 1.12 - f * 1.7)); h = (.60 + n * .62) % 1; e = min(1, .35 + d / 9); q = colorsys.hsv_to_rgb(int(h * 36) / 36, max(.25, .92 - max(0, .22 - f) * 3), l * e); F.setdefault('%02x%02x%02x' % tuple(int(int(w * 15) * 17) for w in q), []).append((x, y))
    rect(0, 0, 9, 9, -.2, lamp('020206', 1), .001); cells(F, g, 0, 1.05)
    for R, m in ((.03, .04), (.07, .016)): num(name, 'paytoneone', see_through('6060ff', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, -.05 - R), w=1.03, h=1.69)
    front(2.4)


# ---- Tavita Leota, paints the bus shelter again every spring, Apia ----

@face('Eras', rainbow_waves=dict(k=1))
def leota(name, o):
    start(.0, samples=32); t = where(name, 'paytoneone', w=1.03, h=1.69); g = .0058; A, B = field(t, g, 97, 160); F = {}; C = ('ff2850', 'ff6820', 'ffb818', 'f8f030', '40e060', '18c8e0', '3070ff', '9040f0', 'f040c0')
    for (i, j), d in B.items():
        if d == 0: continue
        x, y = i * g, j * g; w = y + math.sin(x * 7.5 + y * 1.6) * .085 + math.sin(x * 15 - y * 3) * .018; k = w / .078; e = k - math.floor(k); F.setdefault('08060c' if e < .13 else C[int(math.floor(k)) % 9], []).append((x, y))
    rect(0, 0, 9, 9, -.2, lamp('020206', 1), .001); cells(F, g, 0, 1.05)
    for R, m in ((.03, .04), (.07, .016)): num(name, 'paytoneone', see_through('ff80c0', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, -.05 - R), w=1.03, h=1.69)
    front(2.4)
