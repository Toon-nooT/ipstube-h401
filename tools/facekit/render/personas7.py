"""Makers who mend, build and freeze (see personas.py)"""
from personas5 import *


# ---- Emi Harada, mends pots with lacquer and gold, Kanazawa. What broke is the best part of it ----

@face('Materials', mended_jade=dict(k=1))
def harada(name, o):
    start(.05, samples=56); r = random.Random('emi' + name); rect(0, 0, 9, 9, -.4, c('0a0806', rough=.8)); box = dict(w=1.0, h=1.66); num(name, 'paytoneone', bump(material(color=hexcolor('1c8a78'), rough=.16, coat=1), 14, .10, 3, .01), depth=.20, bevel=.05, at=(0, 0, -.2), **box); t = where(name, 'paytoneone', **box); G = material(color=hexcolor('ffb838'), metal=1, rough=.18, emit=hexcolor('ff9a20'), strength=.25)
    num(name, 'paytoneone', G, depth=.16, bevel=.02, offset=.016, at=(0, 0, -.22), **box)
    S = [(r.uniform(-.6, .6), r.uniform(-.95, .95)) for _ in range(34)]
    for i in range(len(S)):          # The cracks: as far from one middle as from the next
        for j in range(i):
            a, b = Vector((*S[i], 0)), Vector((*S[j], 0)); m, d = (a + b) / 2, (b - a); n = Vector((-d.y, d.x, 0)).normalized(); run = []
            for k in range(-80, 81):
                p = m + n * k * .0125; near = min(((p.x - x) ** 2 + (p.y - y) ** 2) for q, (x, y) in enumerate(S) if q not in (i, j)); w = noise.noise((p.x * 9, p.y * 9, 1)) * .012
                if (p - a).length_squared <= near and t(p.x, p.y): run.append((p.x + w, p.y - w, .002))
                else:
                    if len(run) > 2: tube(run, .0095 * r.uniform(.7, 1.35), G, res=4)
                    run = []
            if len(run) > 2: tube(run, .0095, G, res=4)
    L((-2.2, 2.6, 3.2), 170, 'fff0dc', .5, 1.8); L((2.6, -.4, 2.6), 60, 'a8c0ff', .5, 2); surroundings('ffffff ffe0b0 a0b8ff', .8, 2); front(2.4)


# ---- August Klee, builds clocks that show how they do it, La Chaux-de-Fonds ----

@face('Workbench', clockwork_brass=dict(k=1))
def klee(name, o):
    start(.05, samples=56); r = random.Random('august' + name); rect(0, 0, 9, 9, -.5, c('0c0a0a', rough=.7)); box = dict(w=1.02, h=1.68); B, S, K, D = material(color=hexcolor('d8a040'), metal=1, rough=.24), mat('steel'), material(color=hexcolor('d0683a'), metal=1, rough=.26), c('0a0808', rough=.5)
    num(name, 'paytoneone', B, depth=.26, bevel=.015, at=(0, 0, -.28), **box); num(name, 'paytoneone', D, depth=.02, bevel=0, offset=-.022, at=(0, 0, -.025), **box); t = where(name, 'paytoneone', **box); done = []
    def gear(x, y, R, z, m):
        n = max(9, int(R * 150)); q = []
        for i in range(n):
            for u, f in ((-.30, .84), (-.17, 1), (.17, 1), (.30, .84)): a = (i + u) * math.tau / n + x * 9; q.append((x + math.cos(a) * R * f, y + math.sin(a) * R * f))
        sheet(q, z, m, .018); torus(R * .55, R * .09, m, 40, 8).location = (x, y, z + .01); disc(x, y, R * .42, z + .004, D, .01); [tube([(x, y, z + .008), (x + math.cos(i * math.tau / 5) * R * .5, y + math.sin(i * math.tau / 5) * R * .5, z + .008)], R * .06, m, res=2) for i in range(5)]; disc(x, y, R * .15, z + .022, c('b01828', rough=.1), .012); torus(R * .17, R * .04, B, 20, 6).location = (x, y, z + .022)
    for s in (.125, .095, .070, .048, .032):
        for x, y in inside_points(t, r, s * 1.7, s * .92 + .012, 5000):
            if any(math.dist((x, y), q[:2]) < (q[2] + s) * .97 for q in done): continue
            done.append((x, y, s)); gear(x, y, s, r.choice((.0, .012, .024)), r.choice((B, B, S, K)))
    L((-2.2, 2.6, 3.2), 190, 'fff0d8', .4, 1.8); L((2.6, -.2, 2.6), 70, 'a8c8ff', .5, 2); surroundings('ffe8c0 ffffff c0d0ff', 1.0, 2); front(2.4)


# ---- Aino Virta, hangs lamps behind ice, Rovaniemi. It has to be colder than ten below ----

@face('Winter festivities', roof_icicles=dict(k=1))
def virta(name, o):
    start(.05, samples=64); r = random.Random('aino' + name); rect(0, 0, 9, 9, -.7, c('030814', rough=.9)); box = dict(w=1.0, h=1.48, at=(0, .10, -.10)); I = bump(material(color=(.62, .86, 1), rough=.10, glass=.55, ior=1.31, emit=hexcolor('1c78d8'), strength=.32, coat=1), 7, .5, 5, .03); q = num(name, 'paytoneone', I, depth=.20, bevel=.05, **box); t = where(name, 'paytoneone', w=1.0, h=1.48, at=(0, .10, 0))
    if q:
        x = -.60
        while x < .60:               # Under every edge, long and short
            for i in range(-100, 100):
                y = i * .01
                if t(x, y) and not t(x, y - .01) and r.random() < .92: ln = r.choice((.07, .11, .15, .22)) * r.uniform(.8, 1.2); w = .014 + ln * .09; tube([(x, y + .03, .02), (x, y - .0, .02)], w, I, res=5); cylinder((x + r.uniform(-.004, .004), y - ln / 2, .02), w, ln, I, (math.pi / 2, 0, 0), 14, r2=.0015)
            x += r.uniform(.030, .055)
        for x, y in rim(t, .03):     # Snow on top
            if t(x, y) and not t(x, y + .04): ball((x, y + .012, .0), r.uniform(.026, .038), c('f4f8ff', rough=.9), (1.2, .62, 1.6), sub=2)
    L((-2, 2.8, 3), 130, 'e0f0ff', .5, 1.8); L((0, .2, -.55), 26, '2880ff', 1.2); L((2.4, -1, 2.6), 60, '60a8ff', .5, 2); surroundings('ffffff a0d0ff 60a0ff', .9, 2); front(2.4)
