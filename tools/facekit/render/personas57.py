"""Steampunk, Victorian, and books: bindings with gold on cloth, and covers of our own for famous old stories"""
from personas56 import *


def cog(x, y, R, teeth, z, m, turn=0, thick=.05, spokes=5):
    n = teeth * 4; P = [(x + R * (1 if k % 4 < 2 else .86) * math.cos(turn + math.tau * k / n), y + R * (1 if k % 4 < 2 else .86) * math.sin(turn + math.tau * k / n)) for k in range(n)]; I = [(x + R * .64 * math.cos(turn + math.tau * k / n), y + R * .64 * math.sin(turn + math.tau * k / n)) for k in range(n)]
    V = [(a, b, zz) for zz in (z, z + thick) for L in (P, I) for a, b in L]; f = lambda s, l, k: s * 2 * n + l * n + k % n; F = []
    for k in range(n): F += [(f(1, 0, k), f(1, 0, k + 1), f(1, 1, k + 1), f(1, 1, k)), (f(0, 0, k), f(0, 0, k + 1), f(1, 0, k + 1), f(1, 0, k)), (f(1, 1, k), f(1, 1, k + 1), f(0, 1, k + 1), f(0, 1, k))]
    mesh('cog', V, F, m)
    for k in range(spokes): a = turn + math.tau * k / spokes; rect(x + R * .38 * math.cos(a), y + R * .38 * math.sin(a), R * .62, R * .11, z + thick * .8, m, thick * .7, a)
    disc(x, y, R * .20, z + thick * 1.3, m, thick * 1.3, 32); disc(x, y, R * .08, z + thick * 1.5, c('201008', rough=.5), .01, 20)


def rivets(P, z, m, R=.017):
    for x, y in P: ball((x, y, z), R, m, (1, 1, .6), 3)
def around(w, h, n, k): return [(-w + 2 * w * i / n, e * h) for i in range(n + 1) for e in (-1, 1)] + [(e * w, -h + 2 * h * i / k) for i in range(1, k) for e in (-1, 1)]


def lay_boiler(name, o):
    """A pressure gauge on a boiler: the needle points at the digit too"""
    start(.05, samples=80); front(2.4); n = nr(name); r = random.Random(name + 'boiler'); copper, brass, iron = bump(metal_('b86840', .38), 60, .25, 5, .004), metal_('e0b050', .2), bump(metal_('484c50', .5), 80, .4, 4, .004)
    rect(0, 0, 9, 9, -.50, copper); [rect(0, y, 3, .16, -.47, iron, .03, bevel=.008) for y in (.80, -.80)]; rivets([(x * .125, y) for x in range(-6, 7) for y in (.80, -.80)], -.46, brass, .020)
    for x, q in ((-.56, 0), (.56, 1)):
        tube([Vector((x, -1.4, -.34)), Vector((x, 1.4, -.34))], .055, metal_('d08050' if q else 'c89850', .25))
        for y in (-.42, .44): k = cylinder((0, 0, 0), .076, .09, brass, verts=8); k.matrix_world = Matrix.Translation((x, y + .06 * q, -.34)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    cog(-.30, -1.04, .26, 14, -.36, brass, n * .11); cog(.16, -.98, .20, 11, -.36, metal_('c07848', .3), .2 - n * .14); cog(.34, 1.05, .24, 13, -.36, metal_('c07848', .3), n * .12); cog(-.13, 1.00, .22, 12, -.36, brass, .1 - n * .13)
    disc(0, 0, .63, -.20, brass, .14, 96); ring_(0, 0, .60, .035, -.20, metal_('f0c868', .16)); disc(0, 0, .555, -.19, c('f8f0dc', rough=.3, coat=.9), .02, 96); rivets([(.605 * math.cos(math.tau * k / 12), .605 * math.sin(math.tau * k / 12)) for k in range(12)], -.155, iron, .020); ink = c('241810', rough=.5); red = c('c02818', rough=.5)
    lo, hi = math.radians(220), math.radians(-40); at = lambda v: lo + (hi - lo) * v / 9
    for k in range(46): v = k / 5; a = at(v); R0 = .47 if k % 5 == 0 else .50; tube([Vector((R0 * math.cos(a), R0 * math.sin(a), -.185)), Vector((.53 * math.cos(a), .53 * math.sin(a), -.185))], .0055 if k % 5 == 0 else .0028, red if v > 7.4 else ink, res=2)
    a = at(n if n < 10 else 4.5); tube([Vector((.33 * math.cos(a), .33 * math.sin(a), -.16)), Vector((.50 * math.cos(a), .50 * math.sin(a), -.16))], .012, red); ball((.50 * math.cos(a), .50 * math.sin(a), -.16), .013, red, sub=3)
    num(name, o['font'], ink, w=.52, h=.62, at=(0, -.02, -.185), depth=.012, bevel=.002); daylight(much=310)


def lay_engine(name, o):
    """A digit of riveted copper, before the clockwork that moves it"""
    start(.05, samples=80); front(2.4); n = nr(name); r = random.Random('engine' + str(n % 3)); rect(0, 0, 9, 9, -.80, wood_('2c1a10')); T = [metal_(q, .3) for q in ('d8a848', 'b87040', '8c7458', 'c08c50', '706860')]
    for k, (x, y, R, t) in enumerate(((-.36, .66, .42, 22), (.34, .92, .28, 15), (.44, .30, .30, 16), (-.44, -.10, .30, 16), (.20, -.38, .38, 20), (-.36, -.78, .36, 19), (.42, -.98, .28, 15), (.02, 1.20, .20, 11), (-.02, .24, .18, 10))): cog(x, y, R, t, -.62 + (k % 3) * .06, T[(k + n) % 5], (n * .13 + k) * (1 if k % 2 else -1), .05, 5 + k % 2)
    num(name, o['font'], metal_('1c1008', .7), w=1.06, h=1.72, at=(.012, -.016, -.40), depth=.04, bevel=0); num(name, o['font'], bump(metal_('e08850', .26), 50, .15, 4, .003), w=1.00, h=1.64, at=(0, 0, -.30), depth=.12, bevel=.018); t = where(name, o['font'], w=1.00, h=1.64); inner = lambda x, y, d: all(t(x + d * math.cos(a), y + d * math.sin(a)) for a in (math.tau * k / 12 for k in range(12))); P = []
    if name != 'space':
        for i in range(-48, 49):
            for j in range(-84, 85):
                x, y = i * .011, j * .011
                if inner(x, y, .036) and not inner(x, y, .050) and all(math.hypot(x - a, y - b) > .098 for a, b in P): P.append((x, y))
        rivets(P, -.165, metal_('f8d078', .18), .0165)
    daylight(much=330)


def lay_porthole(name, o):
    """Twenty thousand leagues down, and somebody looks in"""
    start(.05, samples=72); front(2.4); n = nr(name); r = random.Random(name + 'deep'); sea = of(name, (('0c3c50', '1c7888', '58c0b8'), ('0c2c58', '1c589c', '60a8d8'), ('10404c', '248070', '78c8a0'))); fade(-1.4, ((0, sea[0]), (.5, sea[1]), (1, sea[2])), -.8, .8, .9); iron = bump(metal_('5c5850', .45), 60, .4, 5, .006); brass = metal_('e0b050', .2)
    for k in range(4): x = r.uniform(-.4, .4); mesh('beam', [(x - .04, .8, -1.3), (x + .05, .8, -1.3), (x + .26 + k * .06, -.8, -1.3), (x - .10 + k * .04, -.8, -1.3)], [(0, 3, 2, 1)], see_through('ffffff', .10))
    w = of(name, ('octopus', 'tropical_fish', 'whale', 'fish', 'jellyfish', 'shark', 'squid', 'turtle')); q = put(thing('e:' + w), (.27 * (1 if n % 2 else -1), .30 if n % 3 else -.32, -1.0), .30); q.scale = (q.scale.x, q.scale.y, q.scale.z * .3); shade_all(q, lamp(tint(sea[1], .62), 1.0))
    for _ in range(26): ball((r.uniform(-.5, .5), r.uniform(-.55, .55), r.uniform(-1.0, -.6)), r.uniform(.006, .020), see_through('ffffff', .5), sub=3)
    P = [(x, y) for x, y in ((-1.2, -1.6), (1.2, -1.6), (1.2, 1.6), (-1.2, 1.6))]; m = 96; ring = [(.56 * math.cos(math.tau * k / m), .56 * math.sin(math.tau * k / m)) for k in range(m)]; sq = lambda k: (lambda a: (lambda s: (math.cos(a) * s, math.sin(a) * s))(min(1.2 / max(abs(math.cos(a)), 1e-6), 1.6 / max(abs(math.sin(a)), 1e-6))))(math.tau * k / m); V = [(x, y, -.40) for x, y in ring] + [(*sq(k), -.40) for k in range(m)]; mesh('hull', V, [(k, m + k, m + (k + 1) % m, (k + 1) % m) for k in range(m)], iron)
    for y in (-.88, .88): rect(0, y, 3, .05, -.38, iron, .03, bevel=.01)
    rivets([(x * .14, y + e * .06) for x in range(-5, 6) for y in (-.88, .88) for e in (-1, 1)], -.375, iron, .020); ring_(0, 0, .59, .062, -.33, brass); ring_(0, 0, .52, .022, -.33, metal_('b88038', .3)); rivets([(.655 * math.cos(math.tau * k / 16 + .2), .655 * math.sin(math.tau * k / 16 + .2)) for k in range(16)], -.36, brass, .028)
    num(name, o['font'], c('fcf0cc', rough=.35, coat=.7), w=.66, h=.84, at=(0, 0, -.34), depth=.07, bevel=.012); daylight(much=290)


def sprig(x, y, s, a, z, m):
    """A bit of ornament: a stem that curls, with leaves"""
    R = lambda u, v: (x + s * (u * math.cos(a) - v * math.sin(a)), y + s * (u * math.sin(a) + v * math.cos(a)))
    for e in (-1, 1): tube([Vector((*R(e * .34 * (1 - k / 22) * math.sin(k * .27) + e * .05 * k / 22, -.5 + k / 22 * .85), z)) for k in range(23)], .030 * s, m, res=2)
    for u, v, w, h, t in ((0, .42, .13, .26, 0), (.25, .10, .09, .20, -.8), (-.25, .10, .09, .20, .8), (.17, -.32, .08, .17, -1.2), (-.17, -.32, .08, .17, 1.2)): p = R(u, v); q = ball((p[0], p[1], z), s, m, (w, h, .05), 3); q.rotation_euler.z = a + t


def lay_cameo(name, o):
    """A cameo in a gilt frame, on the wallpaper of a drawing room"""
    start(.05, samples=64); front(2.4); q = of(name, o['walls']); rect(0, 0, 9, 9, -.50, c(q, rough=.9)); m = c(tint(q, 1.32), rough=.55, sheen=.4); gold = metal_('e0b050', .24)
    for j in range(-5, 6):
        for i in range(-3, 4): sprig((i + (j % 2) * .5) * .36, j * .27, .25, 0, -.495, m)
    oval = lambda R, k: (R * math.cos(k), R * 1.36 * math.sin(k)); N = 120; mesh('back', [(*oval(.50, math.tau * k / N), -.38) for k in range(N)], [tuple(range(N))], c(o['stone'], rough=.45, coat=.6))
    for R, t, z, mm in ((.545, .050, -.36, gold), (.49, .016, -.35, metal_('f8d888', .18)), (.60, .018, -.38, metal_('c08838', .3))): tube([Vector((*oval(R, math.tau * k / N), z)) for k in range(N)], t, mm, closed=True)
    for k in range(44): a = math.tau * k / 44; ball((*oval(.545, a), -.315), .017, metal_('f8d888', .18), sub=3)
    for f in (-1, 1): sprig(0, f * .85, .22, 0 if f > 0 else math.pi, -.34, gold)
    tube([Vector((0, .96, -.40)), Vector((0, 1.4, -.40))], .010, gold); num(name, o['font'], c('fcf4e8', rough=.4, coat=.4), w=.62, h=.94, at=(0, 0, -.375), depth=.05, bevel=.014); daylight(much=310)


def lay_playbill(name, o):
    """A playbill of 1870: as many sorts of type as the printer had"""
    start(.04, samples=44); front(2.4); r = random.Random(name + 'bill'); paper = of(name, o['papers']); rect(0, 0, 9, 9, -.40, bump(c(paper, rough=.95), 60, .15, 5, .003)); daylight(much=300); K, R_ = bump(c('201810', rough=.8), 90, .15, 3, .002), bump(c(of(name, o['inks']), rough=.8), 90, .15, 3, .002); n = nr(name); z = -.40
    for e in (-1, 1): rect(e * .61, 0, .016, 2.24, z, K, .003); rect(e * .585, 0, .005, 2.20, z, K, .003); rect(0, e * 1.115, 1.236, .016, z, K, .003); rect(0, e * 1.09, 1.18, .005, z, K, .003)
    A = (('THEATRE ROYAL', 'rye'), ('GRAND CIRCUS', 'sancreek'), ('ASTOUNDING', 'ewert'), ('TO-NIGHT', 'bevan'), ('POSITIVELY', 'rye'), ('THE CELEBRATED', 'sancreek')); B = ('ONLY %s NIGHTS', 'AT %s O\'CLOCK', '%s MARVELS', 'THE GREAT %s', '%s TRAINED FLEAS', 'ADMIT %s'); W = dict(zip('0123456789', ('NO', 'ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE')))
    t, f = A[n % 6]; num(t, f, K, w=1.08, h=.17, at=(0, .955, z), depth=.004, bevel=0, stretch=3); b = B[(n * 5 + 1) % 6] % W.get(name, 'MANY'); b = 'ONE NIGHT ONLY' if b == 'ONLY ONE NIGHTS' else b; num(b, 'AlfaSlabOne', R_, w=1.06, h=.13, at=(0, -.80, z), depth=.004, bevel=0, stretch=3); num(('Doors open early', 'No money returned', 'Ladies half price', 'Children in arms free')[n % 4], 'playfairdisplay', K, w=.96, h=.085, at=(0, -.985, z), depth=.004, bevel=0, stretch=3)
    for y in (.80, -.68, -.90): rect(-.30, y, .46, .007, z, K, .003); rect(.30, y, .46, .007, z, K, .003); q = rect(0, y, .040, .040, z, R_, .003, math.pi / 4)
    num(name, o['font'], R_ if n % 2 else K, w=1.00, h=1.30, at=(0, .06, z), depth=.006, bevel=0)


def lay_tiles(name, o):
    """The hall of a townhouse: encaustic tiles, and the digit has other ones"""
    start(.05, samples=52); r = random.Random(name + 'hall'); B = cells(name, 11); W = .222; G = c('c8bca8', rough=.95); rect(0, 0, 9, 9, -.42, G); cream, dark = c(o['cream'], rough=.35, coat=.5), c(o['dark'], rough=.35, coat=.5); hot, rest = [[c(q, rough=.35, coat=.5) for q in Q] for Q in (o['hot'], o['rest'])]
    for j in range(-1, 12):
        for i in range(-4, 5):
            row = B[j] if 0 <= j < 11 else ''; w = len(row); x, y = (i + (.5 if name == 'colon' else 0)) * W, (5 - j) * W; k = i + w // 2 if w % 2 else i; on = 0 <= k < w and row[k] == '1'; a, b = (hot if on else rest)[(i + j) % 2], (hot if on else rest)[(i + j + 1) % 2]; s = W * .965; rect(x, y, s, s, -.40, a if on else cream, .02, bevel=.004); q = a if not on else cream
            rect(x, y, s * .66, s * .66, -.399, b, .003, math.pi / 4); rect(x, y, s * .44, s * .44, -.397, cream if on else dark, .003); disc(x, y, s * .16, -.395, a, .003, 24)
            for u in (-1, 1):
                for v in (-1, 1): disc(x + u * s * .39, y + v * s * .39, s * .075, -.398, dark if on else a, .003, 16)
    front(2.4); daylight(much=320)


STORIES = {'0': ('MOBY\nDICK', 'spouting_whale', '1c4460'), '1': ('ALICE', 'rabbit_face', '2c6c5c'), '2': ('20,000\nLEAGUES', 'octopus', '1c5c6c'), '3': ('DRACULA', 'bat', '6c1420'), '4': ('TREASURE\nISLAND', 'sailboat', '7c4818'), '5': ('THE JUNGLE\nBOOK', 'tiger', '2c5c28'), '6': ('SLEEPY\nHOLLOW', 'jack-o-lantern', '4c2c58'), '7': ('SHERLOCK\nHOLMES', 'magnifying_glass_tilted_left', '3c4c38'), '8': ('AROUND\nTHE WORLD', 'locomotive', '8c3820'), '9': ('THE TIME\nMACHINE', 'hourglass_done', '2c3868'), 'colon': ('', 'key', '4c3828'), 'am': ('', 'sun', '7c5818'), 'pm': ('', 'crescent_moon', '1c2c54'), 'space': ('', 'key', '4c3828')}


def lay_binding(name, o):
    """Gold on cloth: an old book for each digit, with a binding made here"""
    start(.05, samples=72); front(2.4); title, motif, q = STORIES[name]; rect(0, 0, 9, 9, -.60, wood_('3c2414')); cloth = bump(c(q, rough=.85, sheen=.3), 230, .5, 2, .003); gold = metal_('f0c458', .26); rect(.02, 0, 1.20, 2.26, -.46, c('ece0c4', rough=.9), .10); rect(0, 0, 1.24, 2.30, -.36, cloth, .10, bevel=.018); rect(-.555, 0, .012, 2.28, -.358, c(tint(q, .6), rough=.9), .004); z = -.358; X = .035
    line = lambda P, t=.0055, closed=False: tube([Vector((x + X, y, z)) for x, y in P], t, gold, closed=closed, res=2); box = lambda w, h: [(-w, -h), (w, -h), (w, h), (-w, h)]
    line(box(.525, 1.075), .009, True); line(box(.495, 1.045), .004, True)
    for e in (-1, 1):
        for f in (-1, 1): sprig(X + e * .405, f * .945, .16, math.atan2(-f, -e) + math.pi / 2 + math.pi, z, gold)
    for f in (-1, 1): line([(-.27, f * 1.0), (-.06, f * 1.0)]); line([(.06, f * 1.0), (.27, f * 1.0)]); ball((X, f * 1.0, z), .018, gold, (1, 1, .3), 3)
    if title:
        L_ = title.split('\n')
        for k, t in enumerate(L_): num(t, o['font'], gold, w=.60, h=.090, at=(X, .855 - k * .118 - (0 if len(L_) > 1 else .06), z), depth=.005, bevel=0, stretch=3)
    line([(.30 * math.cos(math.tau * k / 80), -.70 + .235 * math.sin(math.tau * k / 80)) for k in range(80)], .006, True); k = put(thing('e:' + motif), (X, -.70, z + .004), .34); k.scale = (k.scale.x, k.scale.y, k.scale.z * .05); shade_all(k, gold)
    num(name, o['digit'], gold, w=.76, h=.92, at=(X, .055, z), depth=.012, bevel=.004); daylight(much=330)


def lay_paperback(name, o):
    """The same stories on paperbacks: two or three colours, the digit, and who it is about"""
    start(.04, samples=44); front(2.4); title, motif, _ = STORIES[name]; n = nr(name); bg, ink, extra = of(name, o['prints']); rect(0, 0, 9, 9, -.50, c('d8d0c4', rough=.9)); rect(.012, -.012, 1.26, 2.32, -.46, c('8c8478', rough=1), .02); rect(0, 0, 1.25, 2.31, -.42, c(bg, rough=.55, coat=.25), .04, bevel=.004); z = -.418; I, E_ = c(ink, rough=.6), c(extra, rough=.6); daylight('ffffff', 'ffffff', much=310)
    way = n % 4
    if way == 0: disc(0, -.28, .55, z, E_, .003, 96)
    elif way == 1: [rect(0, -1.05 + k * .13, 1.25, .065, z, E_, .003) for k in range(7)]
    elif way == 2: mesh('wedge', [(-.625, -1.155, z + .002), (.625, -1.155, z + .002), (.625, .10, z + .002), (-.625, -.62, z + .002)], [(0, 1, 2, 3)], E_)
    else: [disc(0, -.42, .62 - k * .13, z + k * .003, E_ if k % 2 == 0 else c(bg, rough=.6), .003, 96) for k in range(4)]
    num(name, o['font'], I, w=.92, h=1.20, at=(0, .02, z + .012), depth=.006, bevel=0); s = .50; k = put(thing('e:' + motif), (.24 * (1 if n % 2 else -1), -.80, z + .03), s); k.scale = (k.scale.x, k.scale.y, k.scale.z * .05); shade_all(k, c(tint(bg, .30) if sum(int(bg[i:i + 2], 16) for i in (0, 2, 4)) > 260 else 'f8f0e0', rough=.6))
    if title:
        t = title.replace('\n', ' '); num(t, 'BebasNeue', I, w=1.06, h=.15, at=(0, .95, z), depth=.003, bevel=0, stretch=2.2); rect(0, .80, 1.06, .010, z, I, .002)


big('Eras', lay_boiler, steam_boiler=dict(font='yesevaone'))
big('Eras', lay_engine, steam_engine=dict(font='AlfaSlabOne'))
big('Eras', lay_porthole, steam_porthole=dict(font='chonburi'))
big('Eras', lay_cameo, victorian_cameo=dict(walls=('5c1c30', '1c4c40', '2c3c64', '5c4420'), stone='38586c', font='playfairdisplay'))
big('Eras', lay_playbill, victorian_playbill=dict(papers=('ecdcb8', 'e4d0a4', 'f0e4c8'), inks=('b02818', '1c4c7c', '2c6438'), font='bevan'))
big('Eras', lay_tiles, victorian_tiles=dict(cream='f0e4cc', dark='2c2c34', hot=('b84828', '8c2c20'), rest=('4c7c88', '88a8a0')))
big('Everyday life', lay_binding, gilt_bindings=dict(font='cinzeldecorative', digit='playfairdisplay'))
big('Everyday life', lay_paperback, story_paperbacks=dict(font='archivoblack', prints=(('f0b428', '1c2c4c', 'e85830'), ('e84c38', 'fcf0dc', 'b02828'), ('78b8b0', '14303c', 'f8e8c0'), ('181c28', 'f0d048', '7c2030'), ('f4e8d0', 'c83828', '3c80a0'))))
