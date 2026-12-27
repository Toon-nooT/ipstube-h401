"""More makers for the studio (see personas.py): crafts, kitchens, workshops and a few painters."""
import math, random
from fk3d import *
from mats import mat, h as hexcolor
from things import things, put, torus, melted, join
from build import paths, walk, soft, long_
from series import L, surroundings
from personas import face, start, c, lamp, front, sheet, disc, rect, fade, num, where
from personas2 import spots, ragged, gradient, flat_light


def inside_points(t, r, gap, edge, tries=6000, most=600):
    out = []
    for _ in range(tries):
        x, y = r.uniform(-.62, .62), r.uniform(-1.05, 1.05)
        if t(x, y) and all(math.dist((x, y), p) > gap for p in out) and all(t(x + a * edge, y + b * edge) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            out.append((x, y))
            if len(out) >= most: break
    return out


def rim(t, step=.02):
    """Points along the outline of a digit"""
    out = []
    for i in range(int(-.66 / step), int(.66 / step) + 1):
        for j in range(int(-1.15 / step), int(1.15 / step) + 1):
            x, y = i * step, j * step
            if t(x, y) and not all(t(x + a * step, y + b * step) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): out.append((x, y))
    return out


def thin(pts, gap):
    out = []
    for p in pts:
        if all(math.dist(p, q) > gap for q in out): out.append(p)
    return out


# ---- Meera Soni, court jeweller, Jaipur. Every stone gets its own bed of gold, and pearls go around the lot ----

@face('Countries', kundan_ruby=dict(s=('ruby', 'emerald', 'clearglass'), cloth='4a0418'), kundan_emerald=dict(s=('emerald', 'ruby', 'pearl'), cloth='04241c'), kundan_sapphire=dict(s=('sapphire', 'clearglass', 'ruby'), cloth='0a0c2c'))
def soni(name, o):
    start(.35, samples=44, bounces=9); r = random.Random('meera' + name); G = mat('gold'); rect(0, 0, 9, 9, -.02, c(o['cloth'], rough=1, sheen=.6))
    q = num(name, 'rozhaone', G, w=.98, h=1.70, depth=.08, bevel=.02); t = where(name, 'rozhaone', w=.98, h=1.70)
    for x, y in thin(rim(t, .014), .050): ball((x, y, .055), .025, PEARL(), sub=2)
    ms = [mat(k, i) for i, k in enumerate(o['s'])]; done = []
    for size, gap, edge, m in ((.085, .30, .115, 0), (.052, .105, .070, 1), (.026, .056, .040, 2)):
        for x, y in inside_points(t, r, gap, edge):
            if any(math.dist((x, y), p[:2]) < p[2] + size + .012 for p in done): continue
            done.append((x, y, size)); torus(size, .008, G, 24, 8).location = (x, y, .085); g = ball((x, y, .085), size * .97, ms[m], (1, 1, .62), sub=3)
            if m == 0:
                for k in range(8): a = k * math.pi / 4; ball((x + math.cos(a) * (size + .020), y + math.sin(a) * (size + .020), .088), .0085, G, sub=2)
    L((-1.8, 2.4, 3.2), 130, 'fff0dc', .5, 1.6); L((2.4, .6, 2.8), 60, 'd8e8ff', .4, 2); L((0, 0, 8), 60, 'fff4e4', 3).visible_glossy = False
    surroundings('ffe0b0 ffffff ffd090', 1.4, 2); front(2.4)


_pearl = {}
def PEARL():
    if _pearl.get('n') not in bpy.data.materials.keys(): m = mat('pearl'); m.name = 'PEARLS'; _pearl['n'] = m.name
    return bpy.data.materials[_pearl['n']]


# ---- Kwame Asante, caster of weights, Kumasi. Wax thread first, then bronze ----

@face('Civilisations', goldweight_bronze=dict(m='bronze', g='1a0c06', p='oldgold'), goldweight_gold=dict(m='oldgold', g='0c0a08', p='gold'))
def asante(name, o):
    start(.45, samples=40); M_, P = mat(o['m']), mat(o['p']); rect(0, 0, 9, 9, -.02, bump(c(o['g'], rough=.95), 40, .5, 5, .01))
    t = where(name, 'passionone', w=1.0, h=1.74); q = num(name, 'passionone', M_, w=1.0, h=1.74, depth=.09, bevel=.02)
    for off in (0, .03): e = thin(rim(t, .012), .018); [ball((x, y, .09), .013, P, sub=1) for x, y in e] if off == 0 else None
    r = random.Random(3); used = []
    for x, y in inside_points(t, r, .20, .10):       # Spirals, combs and suns of wax thread
        k = len(used) % 3; used.append((x, y))
        if k == 0: tube([(x + math.cos(a * .5) * a * .0040, y + math.sin(a * .5) * a * .0040, .098) for a in range(1, 24)], .0085, P, res=3)
        elif k == 1:
            for j in range(-2, 3): rect(x, y + j * .030, .13 - abs(j) * .018, .013, .106, P, .016, 0, .003)
        else:
            ball((x, y, .095), .026, P, (1, 1, .7), sub=2)
            for j in range(10): a = j * math.tau / 10; rect(x + math.cos(a) * .060, y + math.sin(a) * .060, .040, .010, .105, P, .015, a, .002)
    L((-2.6, 2.2, 1.7), 150, 'ffe4c0', .5, 2); L((2.6, -.5, 2), 60, 'ff9a50', .5, 2); L((0, 0, 8), 70, 'fff0dc', 3).visible_glossy = False; surroundings('ffd090 ffffff ff9a50', 1.1, 2); front(2.4)


# ---- Brother Caedmon, illuminator, an island in the west, around 800. One line, over and under, without an end ----

@face('Civilisations', knot_gold=dict(b='f0b83a', b2='b83a1c', bg='0c3424', f='f0b83a'), knot_red=dict(b='c8341c', b2='f0c860', bg='e8dcc0', f='1c4a3a'), knot_night=dict(b='e8e0cc', b2='3a8a9c', bg='0c1428', f='c89a3a'))
def caedmon(name, o):
    start(.1); rect(0, 0, 9, 9, -.05, bump(c(o['bg'], rough=.95), 30, .3, 5, .006)); A, B, K = c(o['b'], rough=.4), c(o['b2'], rough=.4), c('0a0a0a' if o['bg'] != '0c1428' else '000000', rough=.9)
    def band(pts, w, m, z=lambda i: 0.0):      # A flat ribbon with a dark edge
        for ww, mm, up in ((w * 1.45, K, -.006), (w, m, 0)):
            v, f = [], []
            for i, p in enumerate(pts):
                d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d = d.normalized() if d.length > 1e-6 else Vector((1, 0, 0)); s = Vector((-d.y, d.x, 0)) * ww; k = z(i) + up; v += [tuple(p + s + Vector((0, 0, k))), tuple(p - s + Vector((0, 0, k)))]
                if i: f.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
            mesh('band', v, f, mm)
    for p in paths(name, .98, .94):
        w = walk(p, .006); n = len(w); turns = max(1, round(long_(p) / .235))
        if n < 4: ball((p[0].x, p[0].y, 0), .10, A, (1, 1, .3)); continue
        for s, m in ((1, A), (-1, B)):
            pts, zs = [], []
            for i, (v, d) in enumerate(w):
                a = i / (n - 1) * turns * math.pi; pts.append(v + Vector((-d.y, d.x, 0)) * s * .105 * math.sin(a + (0 if turns > 1 else .8))); zs.append(.03 + .022 * s * math.cos(a) * (1 if True else 0))
            band(pts, .034, m, lambda i, zs=zs: zs[i])
    F = c(o['f'], rough=.4); n = 220         # A braid around the page
    for s, m in ((1, F), (-1, B)):
        for x0, y0, x1, y1 in ((-.61, -1.12, .61, -1.12), (-.61, 1.12, .61, 1.12), (-.61, -1.12, -.61, 1.12), (.61, -1.12, .61, 1.12)):
            a, b = Vector((x0, y0, 0)), Vector((x1, y1, 0)); k = round((b - a).length / .10); d = (b - a).normalized(); pts = [a.lerp(b, i / n) + Vector((-d.y, d.x, 0)) * s * .026 * math.sin(i / n * k * math.pi) for i in range(n + 1)]
            band(pts, .0085, m, lambda i, k=k, s=s: .01 + .008 * s * math.cos(i / n * k * math.pi))
    for x in (-.61, .61):
        for y in (-1.12, 1.12): rect(x, y, .085, .085, .05, F, .03, math.pi / 4)
    flat_light(200, 1.6); front(2.4)


# ---- Fleur Dubois, pastry, a shop window in Lyon. It's too beautiful to cut ----

@face('Food', gateau_pink=dict(a='f8a8bc', b='fff6ea', w='5c1c34', f='c81e3c'), gateau_choc=dict(a='3c1c10', b='f4e4cc', w='1c3c44', f='c81e3c'), gateau_mint=dict(a='a8e4cc', b='fff6ea', w='2c1c3c', f='6a1c4a'))
def dubois(name, o):
    start(.15); A, B, F = c(o['a'], rough=.35, coat=.4), c(o['b'], rough=.45), c(o['f'], rough=.12, coat=1); rect(0, 0, 9, 9, -.9, c(o['w'], rough=.9)); r = random.Random(2)
    for k in range(-6, 7): rect(k * .12, 0, .058, 5, -.89, c(o['w'], rough=.6, sheen=.6), .01)
    box = dict(w=.92, h=1.42, at=(0, .10, -.35)); q = num(name, 'chango', A, depth=.36, bevel=.05, **box); t = where(name, 'chango', **{**box, 'at': (0, .10, 0)})
    def rose(x, y, z, s):        # Piped with a star nozzle
        for k in range(3): torus(s * (.62 - k * .2), s * .30, B, 14, 8).location = (x, y, z + k * s * .30)
        ball((x, y, z + s * .95), s * .30, B, sub=2)
    for x, y in thin(rim(t, .014), .088): rose(x, y, .02, .040)
    for x, y in inside_points(t, r, .20, .13, 5000, 9): ball((x, y, .075), .052, F, sub=3); tube([(x, y, .12), (x + .02, y + .05, .16), (x + .05, y + .085, .165)], .004, c('3a5a1c'), res=2)
    for a, z, y in ((.58, 0, -.72), (.30, 0, -.80)): cylinder((0, y, -.18), a, .035 if a > .5 else .12, c('fffaf0', rough=.15, coat=1), (math.pi / 2, 0, 0), 64)
    cylinder((0, -1.0, -.18), .055, .34, c('fffaf0', rough=.15, coat=1), (math.pi / 2, 0, 0)); cylinder((0, -1.18, -.18), .30, .04, c('fffaf0', rough=.15, coat=1), (math.pi / 2, 0, 0), 64)
    for k in range(24): a = k * math.tau / 24; ball((math.cos(a) * .58, -.735, -.18 + math.sin(a) * .58), .020, c('fffaf0', rough=.15, coat=1), sub=2)
    L((-2.2, 2.8, 4), 200, 'fff2e4', 1.4); L((2.6, 0, 4), 60, 'ffd8e8', 2); L((0, 0, 8), 80, 'ffffff', 4); front(2.4, frm=(.3, .8, 9), ortho=False)


# ---- Master Guillaume, mason, the north rose of a cathedral that took two hundred years ----

@face('Civilisations', rose_blue=dict(g=('1040d0', '3080ff', 'c01830', 'f0b020')), rose_red=dict(g=('b01020', 'f04020', '1840c0', 'f0c040')), rose_green=dict(g=('0a7a4a', '30c080', 'c08010', 'e0e8a0')))
def guillaume(name, o):
    start(.1, samples=48); S = bump(c('2c2a2a', rough=.95), 30, .6, 6, .01); r = random.Random('rose'); gl = [lamp(q, .85) for q in o['g']]; cx, cy, R = 0, .30, .62
    rect(0, 0, 9, 9, -.55, c('060608')); disc(cx, cy, R, -.45, lamp(o['g'][0], .35), .01, 96)
    for ring, n, rr, w in ((.52, 24, .068, 3), (.375, 12, .080, 0), (.22, 12, .048, 2)):
        for k in range(n): a = (k + .5 * (ring < .4)) * math.tau / n; disc(cx + math.sin(a) * ring, cy + math.cos(a) * ring, rr, -.43, gl[(w + k % 2) % 4], .01, 28); q = torus(rr, .011, S, 26, 8); q.location = (cx + math.sin(a) * ring, cy + math.cos(a) * ring, -.40)
    for rad, th in ((R, .035), (.45, .012), (.30, .012), (.155, .014)): torus(rad, th, S, 96, 10).location = (cx, cy, -.39)
    for k in range(12): a = k * math.tau / 12; rect(cx + math.sin(a) * .38, cy + math.cos(a) * .38, .013, .46, -.37, S, .05, -a)
    lance = lambda x, w, y0, y1: [(x - w, y0)] + [(x - w + w * (1 - math.cos(q * math.pi / 2 / 10)) , y1 + w * 1.5 * math.sin(q * math.pi / 2 / 10)) for q in range(11)] + [(x + w - w * (1 - math.cos(q * math.pi / 2 / 10)), y1 + w * 1.5 * math.sin(q * math.pi / 2 / 10)) for q in range(9, -1, -1)] + [(x + w, y0)]
    for i in range(5):
        x = (i - 2) * .255; p = lance(x, .092, -1.3, -.62); sheet(p[::-1], -.43, gl[(i * 3) % 4], .01); tube([(u, v, -.40) for u, v in p], .013, S, res=3)
        for y in (-.72, -.92, -1.12): rect(x, y, .18, .010, -.40, S, .02); rect(x, y - .10, .10, .10, -.42, gl[(i + 1) % 4], .006, math.pi / 4)
    num(name, 'uncialantiqua', S, w=.92, h=1.50, at=(0, .04, -.30), depth=.05, bevel=0, offset=.045); num(name, 'uncialantiqua', mat('gold'), w=.92, h=1.50, at=(0, .04, -.25), depth=.12, bevel=.022)
    L((-2, 2.6, 3.4), 90, 'fff0d8', .8); L((2.4, -.6, 3), 40, 'a8c0ff', 1); surroundings('ffe8c0 ffffff ffd890', 1.2, 2); front(2.4)


# ---- Otto Blech, tin toys, Nuremberg, 1955. Printed, folded, and wound up with a key ----

@face('Children', tin_red=dict(a='d02018', b='f4c020', d='f4ecd8', bg='12303c'), tin_blue=dict(a='1c5ab0', b='f0801c', d='f4ecd8', bg='381414'), tin_green=dict(a='1c8a50', b='f4c020', d='f4ecd8', bg='241a38'))
def blech(name, o):
    start(.2); T = lambda q: material(color=hexcolor(q), metal=.55, rough=.26, coat=.8); A, B, D, S = T(o['a']), T(o['b']), T(o['d']), mat('steel'); rect(0, 0, 9, 9, -.7, c(o['bg'], rough=.9))
    mesh('floor', [(-5, -.98, -1), (5, -.98, -1), (5, -.98, 5), (-5, -.98, 5)], [(3, 2, 1, 0)], c(o['bg'], rough=.35))
    thinner = .4 if name in ('am', 'pm') else 1; box = dict(w=.94, h=1.56, at=(0, .02, -.3)); num(name, 'paytoneone', A, depth=.42, bevel=.022, **box); num(name, 'paytoneone', B, depth=.43, bevel=.006, offset=-.030 * thinner, **box); num(name, 'paytoneone', D, depth=.44, bevel=.006, offset=-.044 * thinner, **box)
    t = where(name, 'paytoneone', **{**box, 'at': (0, .02, 0)}); r = random.Random(1)
    for x, y in thin(rim(t, .012), .098): ball((x * .985, y * .988 + .0, .122), .0125, S, (1, 1, .6), sub=2)
    e = inside_points(t, r, .5, .115, 4000, 2)
    for k, (x, y) in enumerate(e[:1]): disc(x, y, .085, .158, B, .02); disc(x, y, .058, .166, D, .02); disc(x, y, .028, .172, A, .02)
    for s, x in ((1, .56),):         # The key
        tube([(x - .10, .05, -.08), (x + .06, .05, -.08)], .022, S)
        for v in (-1, 1): q = torus(.055, .017, S, 24, 8); q.location = (x + .075, .05 + v * .062, -.08)
    for x in (-.30, .30): cylinder((x, -.88, -.05), .10, .10, T('181818'), (0, math.pi / 2, 0)); cylinder((x, -.88, -.05), .05, .112, B, (0, math.pi / 2, 0))
    L((-2.4, 2.8, 3.6), 190, 'fff4e4', .7, 1.6); L((2.8, .8, 3), 60, 'cfe0ff', .5, 2); L((0, 0, 8), 60, 'ffffff', 4); surroundings('ffffff ffe8d0 d0e0ff', .9, 2); front(2.4, frm=(1.3, .7, 9), ortho=False)


# ---- Nefer, outline scribe, Thebes. First red, then black, then the colours, then the gods may look ----

@face('Civilisations', tomb_gold=dict(w='e0b868', d='1c4a8a', x=('b8341c', '1c8a7a', 'e8a020', '14100c')), tomb_blue=dict(w='14285a', d='f0b830', x=('c8401c', '30a898', 'f4ecd8', '0a0c18')))
def nefer(name, o):
    start(.1); X = [c(q, rough=.85) for q in o['x']]; rect(0, 0, 9, 9, -.05, bump(c(o['w'], rough=1), 24, .5, 6, .008)); r = random.Random(4)
    for s in (-1, 1):        # Columns of bands, left and right
        rect(s * .615, 0, .13, 2.6, -.02, X[3], .02); [rect(s * .615, -1.2 + k * .075, .105, .060, -.012, X[(k + (s > 0)) % 3], .02) for k in range(33)]
    disc(0, .86, .20, -.01, c('d0301c', rough=.6), .02, 64); torus(.205, .016, c(o['d'] if o['d'] != '1c4a8a' else 'e8a020', rough=.4, metal=.6), 64, 10).location = (0, .86, .005)
    for s in (-1, 1):        # The winged sun
        for row, (n, L_, y0) in enumerate(((7, .125, .0), (6, .10, .045))):
            for k in range(n): x = s * (.215 + k * .042); y = .86 + y0 - k * .012 + .03; ln = L_ * (1 - k * .05); sheet([(x - .018, y), (x + .018, y), (x + .018 + s * .02, y - ln), (x + s * .02, y - ln - .02), (x - .018 + s * .02, y - ln)][:: -1], .0 + row * .008, X[(k + row) % 3], .012)
    box = dict(w=.86, h=1.36, at=(0, -.12, 0)); num(name, 'metamorphous', X[3], depth=.05, bevel=0, offset=.030, **box); num(name, 'metamorphous', c(o['d'], rough=.35, metal=.6 if o['d'] == 'f0b830' else 0), depth=.09, bevel=.014, **box)
    for k in range(17): x = (k - 8) * .066; sheet([(x - .022, -1.12), (x + .022, -1.12), (x + .030, -.99), (x, -.955), (x - .030, -.99)][::-1], .0, X[k % 3], .012) if abs(x) < .54 else None       # Lotus, along the bottom
    rect(0, -1.14, 1.10, .03, .005, X[3], .012); rect(0, -.925, 1.10, .012, .005, X[3], .012); L((-2.8, 2.2, 2.6), 150, 'ffd8a0', .5); L((0, 0, 8), 150, 'fff4e4', 5); front(2.4)


# ---- Galina Orlova, mosaics for a palace of science, Tashkent, 1969. The cosmos, tile by tile ----

@face('Space', cosmos_mosaic=dict(sky=('0a1a4a', '14307a', '1c4a9c'), d=('f4c030', 'ffe080', 'f08a20'), x='e03020'), cosmos_dawn=dict(sky=('3a0c14', '7a1c1c', 'b8401c'), d=('f4ecd8', 'ffd890', 'e8c0a0'), x='30a8b8'))
def orlova(name, o):
    start(.25, samples=36); r = random.Random('galina' + name); t = where(name, 'russoone', w=.94, h=1.44, at=(0, -.10, 0)); g = .033; cells = {}; sx, sy = .10, .42
    for j in range(-37, 38):
        for i in range(-21, 22):
            x, y = i * g, j * g; a = math.atan2(y - sy, x - sx); d = math.hypot(x - sx, y - sy)
            ell = lambda A, B, w, turn: abs(math.hypot(((x) * math.cos(turn) + (y + .05) * math.sin(turn)) / A, (-(x) * math.sin(turn) + (y + .05) * math.cos(turn)) / B) - 1) < w
            if t(x, y): k = ('d', int(abs(noise.noise((x * 4, y * 4, 1))) * 5.9) % 3)
            elif any(t(x + u * g, y + v * g) for u in (-1, 0, 1) for v in (-1, 0, 1)): k = ('k', 0)
            elif ell(.66, .24, .07, .5) or ell(.66, .24, .07, -.5): k = ('x', 0)
            elif math.hypot(x + .42, y - .98) < .085: k = ('d', 0)
            elif int((a / math.tau + .5) * 28) % 2 and d > .3: k = ('s', 2)
            else: k = ('s', int(abs(noise.noise((x * 5, y * 5, 8))) * 3.9) % 2)
            cells.setdefault(k, []).append((x + r.uniform(-.002, .002), y + r.uniform(-.002, .002), r.uniform(-.004, .004) + (.012 if k[0] == 'd' else 0), g * .43, g * .43, .012, r.uniform(-.10, .10)))
    rect(0, 0, 9, 9, -.012, c('8a8478', rough=1)); col = lambda k: o['d'][k[1]] if k[0] == 'd' else o['sky'][k[1]] if k[0] == 's' else o['x'] if k[0] == 'x' else '08080c'
    for k, v in cells.items(): q = boxes('tesserae', v, material(color=hexcolor(col(k)), rough=.14, coat=1, metal=.5 if k[0] == 'd' else 0))
    L((-2.2, 2.6, 3.6), 170, 'fff2e0', .7); L((2.4, -1, 5), 60, 'c0d4ff', 1.5); L((0, 0, 8), 120, 'ffffff', 5).visible_glossy = False; front(2.4)


# ---- Vincenzo, painter, a rented room in the south, the 1880s. Paint straight from the tube, and nothing stands still ----

@face("Artists' manners", swirl_night=dict(bg=('0c1c5a', '1c4aa0', '4a90d0', 'c8d890'), d=('f0c020', 'ffe880', 'e88a10')), swirl_field=dict(bg=('b87a10', 'e8b020', 'f0d860', '4a7a3a'), d=('1c3a8a', '4a80c8', '0c1c4a')), swirl_almond=dict(bg=('1c8a90', '50b8b0', '8ad8c8', 'e8f4e0'), d=('b81c2c', 'e8583c', '6a0c20')))
def vincenzo(name, o):
    start(.25, samples=30); r = random.Random('v' + name); t = where(name, 'bowlbyone', w=.98, h=1.62); rect(0, 0, 9, 9, -.03, c(o['bg'][0], rough=.6)); eyes = [(-.36, .92, .30), (.42, .62, .24), (.30, -1.0, .28), (-.48, -.55, .22), (.05, .15, .36)]
    B, D = [[] for _ in o['bg']], [[] for _ in o['d']]
    def flow(x, y):
        a = .35 * math.sin(y * 2.1) + .25 * math.sin(x * 3 + 1); vx, vy = math.cos(a), math.sin(a)
        for u, v, q in eyes: d2 = ((x - u) ** 2 + (y - v) ** 2) / q ** 2; k = 3.2 * math.exp(-d2); l_ = math.hypot(x - u, y - v) + 1e-3; vx += -k * (y - v) / l_; vy += k * (x - u) / l_
        n_ = math.hypot(vx, vy); return vx / n_, vy / n_
    grad = lambda x, y: (sum(t(x + .05 * a, y) for a in (.5, 1)) - sum(t(x - .05 * a, y) for a in (.5, 1)), sum(t(x, y + .05 * a) for a in (.5, 1)) - sum(t(x, y - .05 * a) for a in (.5, 1)))
    def dab(x, y, on):
        pts = []; n_ = r.randint(4, 8)
        for k in range(n_):
            if t(x, y) != on: break
            pts.append((x, y))
            if on:
                gx, gy = grad(x, y); l_ = math.hypot(gx, gy); vx, vy = (-gy / l_, gx / l_) if l_ else flow(x, y + .3)
            else: vx, vy = flow(x, y)
            x, y = x + vx * .021, y + vy * .021
        return pts
    for on, count, bins, z in ((False, 3000, B, .0), (True, 1500, D, .022)):
        for _ in range(count):
            x, y = r.uniform(-.72, .72), r.uniform(-1.24, 1.24)
            if t(x, y) != on: continue
            p = dab(x, y, on)
            if len(p) < 3: continue
            if on: k = 1 if r.random() < .3 else 2 if r.random() < .25 else 0
            else: m = min(math.hypot(x - u, y - v) / q for u, v, q in eyes); k = 3 if m < .35 or (m < 1.2 and int(m * 9) % 4 == 0) else int(abs(noise.noise((x * 2.4, y * 2.4, 2))) * 7) % 3
            bins[k].append((p, z + r.uniform(0, .012)))
    for bins, cs in ((B, o['bg']), (D, o['d'])):
        for v, q in zip(bins, cs):
            cu = bpy.data.curves.new('dab', 'CURVE'); cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', .0125, 2, True
            for p, z in v:
                s = cu.splines.new('POLY'); s.points.add(len(p) - 1)
                for i, (a, (x, y)) in enumerate(zip(s.points, p)): a.co = (x, y, z, 1); a.radius = 1.1 - .6 * abs(i / (len(p) - 1) - .4)
            cu.materials.append(c(q, rough=.38, coat=.3)); link(bpy.data.objects.new('dab', cu))
    L((-2.8, 2.6, 2.4), 170, 'fff0d8', .5); L((0, 0, 8), 130, 'ffffff', 5).visible_glossy = False; front(2.4)


# ---- Klara Gold, panels for a dance hall, Vienna, 1908. Flat gold, and a thousand little shapes that mean something ----

@face("Artists' manners", vienna_gold=dict(bg='c89a30', d='1c1410', e=('f0d070', '14100c', 'f4ecd8', 'a83a1c', '2a6a5a')), vienna_dark=dict(bg='1c1410', d='e0b040', e=('14100c', 'f4ecd8', 'a83a1c', '1c4a7a', '6a8a3a')))
def klara(name, o):
    start(.35, samples=36); r = random.Random('klara' + name); g = o['bg'] != '1c1410'; rect(0, 0, 9, 9, -.02, bump(material(color=hexcolor(o['bg']), metal=.75 if g else 0, rough=.42), 34, .35, 6, .008)); E = [material(color=hexcolor(q), rough=.4, metal=.7 if q in ('f0d070',) else 0) for q in o['e']]
    for _ in range(95):          # Spirals and eyes in the ground
        x, y, s = r.uniform(-.7, .7), r.uniform(-1.22, 1.22), r.uniform(.035, .075); m = material(color=hexcolor('8a641c' if g else '5a4418'), metal=.7, rough=.4) if _ == 0 else m
        tube([(x + math.cos(a * .55) * a / 24 * s, y + math.sin(a * .55) * a / 24 * s, -.018) for a in range(1, 25)], .0045, m, res=2)
    t = where(name, 'yesevaone', w=.98, h=1.70); num(name, 'yesevaone', material(color=hexcolor('f0d070' if g else '14100c'), metal=.6 if g else 0, rough=.4), w=.98, h=1.70, depth=.03, bevel=0, offset=.018); num(name, 'yesevaone', material(color=hexcolor(o['d']), metal=0 if g else .75, rough=.4), w=.98, h=1.70, depth=.045, bevel=.004); done = []
    for size, edge in ((.050, .054), (.034, .037), (.020, .022)):
        for x, y in inside_points(t, r, size * 2.12, edge, 5000):
            if any(math.dist((x, y), p[:2]) < (p[2] + size) * 1.02 for p in done): continue
            done.append((x, y, size)); k = r.randrange(4); a, b = r.sample(E, 2); s = size * .92
            if k == 0: rect(x, y, s * 1.7, s * 1.7, .053, a, .008); rect(x, y, s * .8, s * .8, .058, b, .008)
            elif k == 1: disc(x, y, s, .053, a, .008, 26); disc(x, y, s * .6, .057, b, .008, 24); disc(x, y, s * .26, .061, a, .008, 18)
            elif k == 2: sheet([(x + math.cos(q) * s * .55, y + math.sin(q) * s * (1 - .3 * abs(math.cos(q)))) for q in [v * math.tau / 24 for v in range(24)]], .053, a, .008); disc(x, y, s * .30, .058, b, .008, 16)
            else: sheet([(x - s * .85, y - s * .7), (x + s * .85, y - s * .7), (x, y + s * .8)], .053, a, .008); disc(x, y - s * .2, s * .22, .058, b, .008, 14)
    L((-2.4, 2.6, 3.4), 160, 'fff0d4', .7, 2); L((2.4, -1, 4), 60, 'ffe0b0', 1.5); L((0, 0, 8), 110, 'fff8ec', 5); surroundings('ffe0a0 ffffff ffc870', .7, 2); front(2.4)


# ---- Yumi Tanaka, dots, Matsumoto and New York. They started when she was ten and never stopped ----

@face("Artists' manners", dots_pumpkin=dict(bg='0a0a0a', d='f8c010', x='0a0a0a', n='f8c010'), dots_red=dict(bg='f4f0ea', d='d8141c', x='f4f0ea', n='d8141c'), dots_infinity=dict(bg='04040a', d='101018', x='ff5a20', n='30b0ff', glow=1))
def tanaka(name, o):
    start(.1, samples=36); r = random.Random('yumi'); glow = o.get('glow'); rect(0, 0, 9, 9, -.06, c(o['bg'], rough=.5)); C = lamp(o['n'], 2.4) if glow else c(o['n'], rough=.5)
    pts = []
    for _ in range(9000):       # The room has them too
        x, y, s = r.uniform(-.72, .72), r.uniform(-1.24, 1.24), r.choice((.012, .02, .03, .042))
        if all(math.dist((x, y), p[:2]) > (p[2] + s) * 1.22 for p in pts): pts.append((x, y, s))
    if glow: [ball((x, y, -.04), s * .5, C, sub=2) for x, y, s in pts[:260]]
    else: spots(pts, -.055, C, 26)
    q = num(name, 'chango', c(o['d'], rough=.12, coat=1), w=1.0, h=1.68, depth=.34, bevel=.09)
    if not q: flat_light(150); front(2.4); return
    soft(q, .014, 24); from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); tree = BVHTree.FromObject(q, bpy.context.evaluated_depsgraph_get()); t = where(name, 'chango', w=1.0, h=1.68); X = lamp(o['x'], 4) if glow else c(o['x'], rough=.12, coat=1); ps = paths_mid(t); v, f = [], []
    for x, y, s in ps:           # Large in the middle of a stroke, small at its edge
        k = len(v); ok = True; ring = []
        for a in range(20):
            hit = tree.ray_cast(Vector((x + math.cos(a * math.tau / 20) * s, y + math.sin(a * math.tau / 20) * s, 5)), Vector((0, 0, -1)))
            if hit[0] is None or hit[0].z < .05: ok = False; break
            ring.append((hit[0].x, hit[0].y, hit[0].z + .003))
        hit = tree.ray_cast(Vector((x, y, 5)), Vector((0, 0, -1)))
        if ok and hit[0] is not None: v += ring + [(x, y, hit[0].z + .004)]; f += [(k + a, k + (a + 1) % 20, k + 20) for a in range(20)]
    mesh('dots', v, f, X, True); L((-2, 2.8, 3.8), 150, 'fff6ea', .8, 1.6); L((2.6, 0, 4), 50, 'd8e4ff', 1); L((0, 0, 8), 110 if not glow else 14, 'ffffff', 5).visible_glossy = False; front(2.4)


def paths_mid(t):
    """Dots that fit in a digit: the largest first"""
    g = .02; inn = [(i * g, j * g) for i in range(-31, 32) for j in range(-52, 53) if t(i * g, j * g)]; out_ = [(i * g, j * g) for i in range(-34, 35) for j in range(-56, 57) if not t(i * g, j * g) and any(t((i + a) * g, (j + b) * g) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    depth = sorted(((min(math.dist(p, q) for q in out_) if out_ else .1, p) for p in inn), reverse=True); done = []
    for d, (x, y) in depth:
        s = max(.010, min(.058, d * .36))
        if d > s * 1.25 and all(math.dist((x, y), p[:2]) > (p[2] + s) * 1.18 for p in done): done.append((x, y, s))
    return done
