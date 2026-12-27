"""Makers who wait for the dark (see personas.py)"""
from personas21 import *


def beside(t, r, x, y): return any(t(x + math.cos(a) * r, y + math.sin(a) * r) for a in [k * math.tau / 10 for k in range(10)])


# ---- Teodora Ilic, lies in the field every August, Tara. Has run out of wishes ----

@face('Space', meteor_shower=dict(k=1))
def ilic(name, o):
    start(.0, samples=40); r = random.Random('teodora' + name); t = where(name, 'paytoneone', w=.98, h=1.62); fade(-.3, ((0, '0a1030'), (.5, '040614'), (1, '010208')), strength=1); d = Vector((-.50, -.866, 0)); C = ('ffffff', 'c8e4ff', 'fff0c8', 'a0d0ff')
    for _ in range(170): x, y = r.uniform(-.7, .7), r.uniform(-1.2, 1.2); disc(x, y, r.choice((.0022, .003, .0042)), -.2, lamp(r.choice(C), r.uniform(.3, 1.2)), .001, 8)
    for x, y in inside_points(t, r, .034, .004, 9000, 900):
        v = Vector((x, y, r.random() * .02)); n = r.uniform(.09, .24); q = r.choice(C); radii(tube([v - d * n * (k / 6) for k in range(7)], 1, see_through(q, .55), res=2), lambda e, m: .0070 * (1 - e / m) + .0004); radii(tube([v - d * n * .5 * (k / 4) for k in range(5)], 1, lamp(q, 1.6), res=1), lambda e, m: .0042 * (1 - e / m) + .0003); disc(x, y, .0082, .04, lamp('ffffff', 4), .001, 14)
    num(name, 'paytoneone', see_through('3060c0', .10), depth=.001, bevel=0, at=(0, 0, -.1), w=1.02, h=1.66); front(2.4)


# ---- Aslak Sara, digs lamps into the snow so people find the door, Karasjok ----

@face('Winter festivities', snow_glow=dict(k=1))
def sara(name, o):
    start(.0, samples=60); W, H, g = 84, 144, .0086; t = where(name, 'paytoneone', w=1.00, h=1.66); A, B = field(t, g, W, H); V, F = [], []; n_ = 2 * W + 1
    for j in range(-H, H + 1):
        for i in range(-W, W + 1):
            x, y = i * g, j * g; soft = noise.noise((x * 3, y * 3, 1)) * .030 + noise.noise((x * 14, y * 14, 5)) * .006; k = B[(i, j)] if B[(i, j)] else -A[(i, j)]; u = max(0, min(1, (k + 3.5) / 8)); u = u * u * (3 - 2 * u); V.append((x, y, soft * (1 - u) - .15 * u + (.018 * math.exp(-((k + 5) / 3) ** 2))))
    for j in range(2 * H):
        for i in range(2 * W): a = j * n_ + i; F.append((a, a + 1, a + n_ + 1, a + n_))
    mesh('snow', V, F, bump(c('e4ecff', rough=.9), 260, .25, 3, .004), smooth=True); num(name, 'paytoneone', lamp('ffa030', 2.3), depth=.001, bevel=0, offset=-.030, at=(0, 0, -.128), w=1.00, h=1.66)
    for R, m in ((.0, .08), (.03, .04), (.07, .018)): num(name, 'paytoneone', see_through('ff8820', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, .06 + R), w=1.0, h=1.66)
    L((-2.6, 2.4, 1.6), 17, '6890ff', .6, 2.4); front(2.4)


# ---- Dr Amara Diallo, has stood in the shadow of eleven eclipses, Dakar. Cried at every one ----

@face('Space', solar_corona=dict(k=1))
def diallo(name, o):
    start(.0, samples=48); r = random.Random('amara' + name); box = dict(w=.86, h=1.44); t = where(name, 'paytoneone', **box); g = .0125; A, B = field(t, g, 58, 100); rect(0, 0, 9, 9, -.3, lamp('000001', 1), .001); rim = [q for q, d in A.items() if 0 < d < 1.3]
    for i, j in r.sample(rim, min(len(rim), 900)) if rim else []:
        gx = A.get((i + 3, j), 9) - A.get((i - 3, j), 9); gy = A.get((i, j + 3), 9) - A.get((i, j - 3), 9); v = Vector((gx, gy, 0))
        if v.length < .1: continue
        v.normalize(); s = .05 + .16 * max(0, noise.noise((i * g * 3.2, j * g * 3.2, 2)) + .45) * r.uniform(.6, 1.2); p = Vector((i * g, j * g, -.02)) - v * .012; w = Vector((-v.y, v.x, 0)) * r.gauss(0, .16); q = r.choice(('fff4e0', 'ffe0b0', 'e8f0ff', 'ffd0a0')); radii(tube([p + (v + w * (k / 6)) * s * (k / 6) for k in range(7)], 1, see_through(q, .30), res=1), lambda e, m: .0085 * (1 - e / m) ** 1.3 + .0004)
    for R, m, q in ((.012, .9, 'ffffff'), (.026, .30, 'ffe8c8'), (.050, .12, 'ffc890'), (.085, .05, 'ff9c60')): num(name, 'paytoneone', see_through(q, m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, -.1 - R), **box)
    num(name, 'paytoneone', lamp('000000', 1), depth=.001, bevel=0, at=(0, 0, .05), **box); front(2.4)


# ---- Noor van Aalst, spins light because wool ran out, Tilburg ----

@face('Materials', silk_threads=dict(k=1))
def aalst(name, o):
    start(.0, samples=48); r = random.Random('noor' + name); rect(0, 0, 9, 9, -.2, lamp('020206', 1), .001); C = [('%02x%02x%02x' % tuple(int(a + (b - a) * k / 21) for a, b in zip((32, 200, 220), (255, 120, 60)))) for k in range(22)]
    for p in strokes(name, .86, .88):
        o_ = dot(p)
        if o_:
            for k in range(18): f = r.random() * 6; s = r.uniform(.020, .078); tube([o_ + Vector((math.cos(a * math.tau / 40) * s, math.sin(a * math.tau / 40) * s * r.uniform(.995, 1.005), .001 * k)) for a in range(41)], .0024, lamp(C[k], 2.0), res=1)
            continue
        N = len(p)
        for k in range(44):
            f, h, w0, z = r.random() * 6, r.uniform(.5, 1.6), r.gauss(0, .040), r.random() * .05; a0, a1 = r.randrange(0, max(1, N // 12)), N - r.randrange(1, max(2, N // 12)); P = []
            for i in range(a0, a1, 2):
                d, n = along(p, i, 8); u = i / N; s = w0 + math.sin(u * math.tau * h + f) * .040 + math.sin(u * math.tau * h * 2.3 + f * 2) * .014; P.append(p[i] + n * s + Vector((0, 0, z)))
            if len(P) > 3: tube(P, r.choice((.0018, .0026, .0036)), lamp(C[(k * 5) % 22], r.uniform(.9, 2.6)), res=1)
        tube([Vector((v.x, v.y, -.05)) for v in p], .10, see_through('804060', .05), res=5)
    front(2.4)


# ---- Prof. Wendell Strick, two million volts and a sheet of acrylic, Nebraska. Stands well back ----

@face('Physics and science', lichtenberg_tree=dict(k=1))
def strick(name, o):
    start(.0, samples=48); r = random.Random('wendell' + name); t = where(name, 'paytoneone', w=1.02, h=1.68); rect(0, 0, 9, 9, -.2, lamp('010108', 1), .001); g = .0135; S = {(i, j) for j in range(-66, 67) for i in range(-42, 43) if t(i * g, j * g)}; left = set(S)
    while left:
        a = min(left, key=lambda q: (q[1], abs(q[0]))); par = {a: None}; order = [a]; edge = [(0, a, None)]; import heapq; W_ = {}; seen = {}
        cost = {a: 0}; H_ = [(0, a)]
        while H_:                       # The cheapest way to everywhere, over ground that's uneven: that branches as a discharge does
            d, q = heapq.heappop(H_)
            if q in seen: continue
            seen[q] = 1; order.append(q)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                n = (q[0] + dx, q[1] + dy)
                if n in left and n not in seen:
                    k = d + (r.random() ** 3 * 3 + .12) * (1.41 if dx and dy else 1)
                    if k < cost.get(n, 1e9): cost[n] = k; par[n] = q; heapq.heappush(H_, (k, n))
        load = {q: 1 for q in seen}
        for q in reversed(order[1:]):
            if par[q] is not None: load[par[q]] += load[q]
        jit = {q: Vector((q[0] * g + r.uniform(-.4, .4) * g, q[1] * g + r.uniform(-.4, .4) * g, 0)) for q in seen}; bands = ((160, .0085, 'ffffff', 3.2), (50, .0062, 'e8e8ff', 2.6), (16, .0042, 'b0b8ff', 2.0), (5, .0028, '7880ff', 1.5), (2, .0019, '5048e0', 1.1)); kids = {}
        for q in seen:
            if par[q] is not None: kids.setdefault(par[q], []).append(q)
        for low, w, q_, m in bands:
            mat = lamp(q_, m); hi = {160: 1e9, 50: 160, 16: 50, 5: 16, 2: 5}[low]
            for q in seen:
                if par[q] is None or not low <= load[q] < hi: continue
                p_ = par[q]
                if par[p_] is not None and low <= load[p_] < hi and max(kids[p_], key=lambda e: load[e]) == q: continue
                P = [jit[p_], jit[q]]; e = q
                while e in kids:
                    e = max(kids[e], key=lambda b: load[b])
                    if not low <= load[e] < hi: break
                    P.append(jit[e])
                tube([v + Vector((0, 0, w * 3)) for v in P], w, mat, res=1)
        left -= set(seen)
    for R, m in ((.0, .10), (.03, .05), (.07, .022)): num(name, 'paytoneone', see_through('4838e0', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, -.05 - R), w=1.02, h=1.68)
    front(2.4)


# ---- Ewan Drummond, drops two pebbles and waits, Loch Awe ----

@face('Physics and science', ripple_tank=dict(k=1))
def drummond(name, o):
    start(.0, samples=32); t = where(name, 'paytoneone', w=1.02, h=1.68); g = .0062; nx, ny = 112, 196; F = {}; IN = ('0840a0', '1070d0', '20a8f0', '70dcff', 'd0f8ff', 'ffffff'); OUT = ('01030a', '02060f', '030a18', '051022', '07162e', '0a1e3c'); S = ((-.45, 1.0), (.50, -.95), (.2, .1))
    for j in range(-ny, ny + 1):
        for i in range(-nx, nx + 1):
            x, y = i * g, j * g; v = sum(math.sin(math.dist((x, y), s) * 62) for s in S) / 3; k = max(0, min(5, int((v * .9 + .62) / 1.3 * 6))); F.setdefault((IN if t(x, y) else OUT)[k], []).append((x, y))
    cells(F, g, 0, 1.0)
    for R, m in ((.04, .07), (.09, .03)): num(name, 'paytoneone', see_through('1878e0', m), depth=.001, bevel=0, offset=R * .6, at=(0, 0, .02), w=1.02, h=1.68)
    front(2.4)


# ---- Fizz Okonjo, bends tubes and fills them with things that glow, Accra. Don't drink it ----

@face('Physics and science', liquid_tube=dict(k=1))
def fizz(name, o):
    start(.0, samples=64); r = random.Random('fizz' + name); rect(0, 0, 9, 9, -.3, c('050609', rough=.6)); G = see_through('90c0d8', .02, .30); S = strokes(name, .82, .86)
    for si, p in enumerate(S):
        o_ = dot(p); z = Vector((0, 0, .03 * si))
        if o_: q = ('28ff90', 'ff38a8')[si % 2]; ball(o_, .062, lamp(q, 1.5)); ball(o_ + Vector((0, 0, .01)), .084, G); [disc(o_.x, o_.y, .062 + R, -.05 - R * .1, see_through(q, m), .0004, 48) for R, m in HALO]; continue
        N = len(p); k0 = 0
        while k0 < N - 1:               # From one colour into the next, as they don't mix
            k1 = min(N - 1, k0 + 3); u = (k0 + si * 40) / 230; q = rainbow(.38 + .50 * u); tube([v + z for v in p[k0:k1 + 1]], .054, lamp(q, 1.35), res=8); k0 = k1
        hi = [v + z + Vector((-.016, .014, .056)) for v in p[3:-3]]
        if len(hi) > 3: tube(hi, .0055, lamp('ffffff', 1.5), res=3)
        tube([v + z for v in p], .076, G, res=10)
        for _ in range(N // 6): i = r.randrange(4, N - 4); d, n = along(p, i); ball(p[i] + z + n * r.uniform(-.034, .034) + Vector((0, 0, .050)), r.uniform(.0045, .010), lamp('f4ffff', 1.6), sub=2)
        for R, m in HALO: tube([Vector((v.x, v.y, -.10)) for v in p], .06 + R, see_through('3090c0', m * .22), res=5)
        for e in (0, -1): d, n = along(p, e % N); tube([p[e] + z - d * .012, p[e] + z + d * .012], .084, material(color=hexcolor('d8dce4'), metal=1, rough=.25), res=10)
    studio_light('ffffff', much=60)
