"""Makers who each have their own hand: every one of them another digit (see personas.py)"""
from personas30 import *
from things import cut


def grad(stops, strength=1.0, low=-.84, high=.84):
    """Light that goes from one colour to the next, bottom to top"""
    o = fade(-5, stops, low, high, strength); m = o.data.materials[0]; bpy.data.objects.remove(o); return m


def aura(name, font, q, much=.10, wide=1.0, z=-.05, **box):
    """The light around a digit, in steps too small to see"""
    for k in range(7): R = (.006 + .0085 * k + .0016 * k * k) * wide; num(name, font, see_through(q, much * (1 - k / 7.5) ** 2 * .55), depth=.001, bevel=0, offset=R, at=(0, 0, z - R * .3), **box)


def painted(name, font, pick, g=.0056, q='ffffff', much=.08, **box):
    """A digit coloured point by point, in its own hand: pick(x, y, how far inside)"""
    t = where(name, font, **box); A, B = field(t, g, int(.60 / g) + 2, int(.92 / g) + 2); F = {}
    for (i, j), d in B.items():
        if d: F.setdefault(pick(i * g, j * g, d), []).append((i * g, j * g))
    rect(0, 0, 9, 9, -.3, lamp('010206', 1), .001); cells(F, g, 0, 1.05); aura(name, font, q, much, **box); front(2.4)


# ---- Gino Ferraris, still has the sign of a disco that closed in 1981, Rimini ----

@face('Eras', disco_lines=dict(k=1))
def ferraris(name, o):
    start(.0, samples=48); B = dict(w=1.04, h=1.62); rect(0, 0, 9, 9, -.3, lamp('030108', 1), .001); num(name, 'monoton', grad(((0, '20d0ff'), (.5, '9050ff'), (1, 'ff3090')), 2.4), depth=.001, bevel=0, **B); aura(name, 'monoton', '9040ff', .09, .6, **B); front(2.4)


# ---- Violette Lacombe, polishes the lift doors of the grand hotel, Nice ----

@face('Eras', deco_flutes=dict(k=1))
def lacombe(name, o):
    start(.0, samples=32)
    def pick(x, y, d):
        if d < 2.4: return 'fff0c0'
        if d < 4.2: return '140c04'
        s = (x * 21) % 1; v = .5 + .5 * math.cos((s - .5) * math.tau); fan = .5 + .5 * math.sin(math.hypot(x, y + 1.0) * 26); return mix(mix('3c2004', 'e8a028', v), 'fff0b8', max(0, v * fan * 1.5 - .75))
    painted(name, 'limelight', pick, q='ffb030', w=1.04, h=1.66)


# ---- Signe Holmberg, rows out when there's a moon and leaves the lantern home, Fårö ----

@face('Nature', moonlit_sea=dict(k=1))
def sholmberg(name, o):
    start(.0, samples=32); r = random.Random('signe'); S = [(r.uniform(-.6, .6), r.uniform(.0, .9), r.random()) for _ in range(90)]
    def pick(x, y, d):
        if d < 3.6: return 'd0e8ff'
        m = math.hypot(x - .10, y - .42)
        if y > -.02:
            if m < .155: return mix('fffce8', 'd8d0b0', max(0, noise.noise((x * 14, y * 14, 2)) * 1.6))
            q = mix('1430a0', '5890e8', max(0, 1 - (m - .155) * 1.9) ** 2 + (1 - y) * .16)
            return 'ffffff' if any(math.hypot(x - a, y - b) < .0062 * (.6 + c_) for a, b, c_ in S) and m > .24 else q
        w = math.sin(y * 95 + noise.noise((x * 5, y * 22, 5)) * 5); path = max(0, 1 - abs(x - .10 + noise.noise((x * 6, y * 26, 1)) * .10) / (.10 + (-y) * .26)); return mix(mix('0c2878', '2c60c0', .5 + .5 * w), 'fff4d0', path * (.45 + .55 * w))
    painted(name, 'AbrilFatface', pick, q='4078e0', w=1.02, h=1.62)


# ---- Mungo Tate, paints ice cream vans and nothing else, Margate ----

@face('Eras', retro_rays=dict(k=1))
def tate(name, o):
    start(.0, samples=32); C = ('ff3828', 'ff8820', 'ffd038', 'fff4d0')
    def pick(x, y, d):
        if d < 2.2: return 'fff4d0'
        f = math.atan2(y + .62, x) / math.tau * 36; q = math.hypot(x, y + .62)
        if q < .13: return 'fff4d0'
        if q < .19: return 'ff3828'
        return C[int(math.floor(f)) % 3] if abs(f - round(f)) > .05 else '300808'
    painted(name, 'shrikhand', pick, q='ff6020', w=1.04, h=1.60)


# ---- Josiah Crane, burnt the saloon sign and liked it better, Abilene ----

@face('Film poster genres', charred_sign=dict(k=1))
def jcrane(name, o):
    start(.0, samples=32)
    def pick(x, y, d):
        n = noise.noise((x * 7, y * 7, 1)) * 5 + noise.noise((x * 22, y * 22, 4)) * 2.2; k = d + n * .8; grain = .5 + .5 * math.sin(x * 60 + noise.noise((x * 5, y * 1.2, 7)) * 10)
        if k < 2.2: return 'fff0a0'
        if k < 4.0: return 'ffa020'
        if k < 6.0: return 'e84808'
        if k < 8.4: return '701404'
        crack = abs(noise.noise((x * 6, y * 2.2, 9))); return 'ff7010' if crack < .022 and k > 10 else mix('140806', '4a2814', grain * .8)
    painted(name, 'rye', pick, .0052, q='ff5008', much=.11, w=1.04, h=1.62)


# ---- Unit 7 Commander Aya Sato, reads it at four g, Tanegashima ----

@face('Space', visor_readout=dict(k=1))
def asato(name, o):
    start(.0, samples=32)
    def pick(x, y, d):
        scan = (y / .0225) % 1; lit = .5 + .5 * math.sin(y * 3.4 + 1.1)
        if d < 2.6: return 'd8ffff'
        return mix('021820', mix('0890b0', '60f8ff', lit), .92 if scan < .52 else .16)
    painted(name, 'orbitron', pick, .0050, q='20d8ff', much=.10, w=1.04, h=1.52)


# ---- Brother Anselm Vogt, illuminates by hand, at night, against the rules, Admont ----

@face('Civilisations', gothic_window=dict(k=1))
def avogt(name, o):
    start(.0, samples=32); C = ('d02038', '2848d8', '18a868', 'f0b020', '8830c0')
    def pick(x, y, d):
        if d < 2.2: return 'ffd870'
        u, v = x / .200, y / .200; i, j = math.floor(u), math.floor(v); a, b = u - i - .5, v - j - .5; lead = min(abs(abs(a) - .5), abs(abs(b) - .5), abs(abs(a) + abs(b) - .5) * .7)
        if lead < .045: return '0c080c'
        k = (i * 3 + j * 7 + (0 if abs(a) + abs(b) < .5 else 1 + (a > 0) + 2 * (b > 0))) % 5; return mix(C[k], 'ffffff', max(0, .38 - math.hypot(a, b) * .8 + noise.noise((x * 18, y * 18, 3)) * .3))
    painted(name, 'unifrakturcook', pick, .0052, q='ffc050', w=1.02, h=1.60)


# ---- Anneliese Roth, uses one line and takes a week over it, Weimar ----

@face('Typography', thin_aurora=dict(k=1))
def aroth(name, o):
    start(.0, samples=48); B = dict(w=.96, h=1.60); rect(0, 0, 9, 9, -.3, lamp('010208', 1), .001); num(name, 'poiretone', grad(((0, '30ffb0'), (.45, '30c8ff'), (1, 'b060ff')), 3.0), depth=.001, bevel=0, offset=.010, **B); num(name, 'poiretone', see_through('ffffff', 1.0), depth=.001, bevel=0, at=(0, 0, .01), offset=-.002, **B); aura(name, 'poiretone', '30a0ff', .12, .75, **B); front(2.4)


# ---- Dino Bassani, has driven everything with a number on it, Modena ----

@face('Sport', slipstream=dict(k=1))
def bassani(name, o):
    start(.0, samples=48); B = dict(w=1.06, h=1.50); rect(0, 0, 9, 9, -.3, lamp('040102', 1), .001); num(name, 'fasterone', grad(((0, 'ff2010'), (.55, 'ff8010'), (1, 'ffe060')), 2.0), depth=.001, bevel=0, **B); aura(name, 'fasterone', 'ff4010', .10, .8, **B); front(2.4)


# ---- Marta Kowalczyk, cuts the plate at noon and lights it at dusk, Gdynia ----

@face('Workbench', stencil_lantern=dict(k=1))
def kowalczyk(name, o):
    start(.05, samples=64); B = dict(w=1.00, h=1.60); m = bump(material(color=hexcolor('2c3038'), metal=.8, rough=.45), 40, .4, 6, .006); p = rect(0, 0, 3, 3, .03, m, .06); q = num(name, 'stardosstencil', m, depth=.4, bevel=0, at=(0, 0, -.2), **B)
    if q: cut(p, q)
    rect(0, 0, 3, 3, -.22, lamp('ffb850', 2.6), .001); aura(name, 'stardosstencil', 'ffa030', .13, 1.4, z=.06, **B); L((-2.2, 2.4, 2.6), 26, '90a8ff', .5, 2); front(2.4)


# ---- DJ Kelpie, fills them to where the bass sits, Glasgow ----

@face('Music scenes', half_tide=dict(k=1))
def kelpie(name, o):
    start(.0, samples=32); r = random.Random('kelpie'); S = [(r.uniform(-.55, .55), r.uniform(-.85, .1), r.choice((.008, .013, .020))) for _ in range(46)]
    def pick(x, y, d):
        if d < 3: return 'c8fff4' if d < 1.8 else '40f0e0'
        top = .12 + math.sin(x * 9 + 1) * .045 + math.sin(x * 21) * .014
        if y > top: return '06141c' if y - top > .016 else 'e8fffc'
        for a, b, s in S:
            q = math.hypot(x - a, y - b)
            if q < s: return 'a8fff4' if q > s * .55 else '30d8d8'
        return mix('1040c8', '20e0d0', (y + .85) / .97 + math.sin(x * 13 + y * 9) * .05)
    painted(name, 'righteous', pick, q='20c8e0', much=.10, w=1.02, h=1.62)


# ---- Paloma Rey, letters taxis, and signs every one of them behind the mirror, Mexico City ----

@face('Typography', shade_neon=dict(k=1))
def prey(name, o):
    start(.0, samples=48); B = dict(w=1.06, h=1.60); rect(0, 0, 9, 9, -.3, lamp('030108', 1), .001); num(name, 'bungeeshade', grad(((0, 'ff2080'), (.6, 'ff60d0'), (1, '60d0ff')), 2.2), depth=.001, bevel=0, **B); aura(name, 'bungeeshade', 'ff30a0', .09, .8, **B); front(2.4)
