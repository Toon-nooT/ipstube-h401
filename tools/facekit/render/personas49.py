"""More other ways to a digit: counted, spelled, cropped, left open, held by hands of clocks, printed on real things"""
from personas48 import *

CLOCKS = {  # Which ways the two hands of each of 3 x 5 small clocks point: r, l, u, d
    '0': 'rd lr ld|ud -- ud|ud -- ud|ud -- ud|ru lr lu', '1': '-- -- dd|-- -- ud|-- -- ud|-- -- ud|-- -- uu', '2': 'rr lr ld|-- -- ud|rd lr lu|ud -- --|ru lr ll', '3': 'rr lr ld|-- -- ud|rr lr lud|-- -- ud|rr lr lu', '4': 'dd -- dd|ud -- ud|ru lr lud|-- -- ud|-- -- uu',
    '5': 'rd lr ll|ud -- --|ru lr ld|-- -- ud|rr lr lu', '6': 'rd lr ll|ud -- --|udr lr ld|ud -- ud|ru lr lu', '7': 'rr lr ld|-- -- ud|-- -- ud|-- -- ud|-- -- uu', '8': 'rd lr ld|ud -- ud|udr lr lud|ud -- ud|ru lr lu', '9': 'rd lr ld|ud -- ud|ru lr lud|-- -- ud|rr lr lu', 'colon': '-- -- --|-- dd --|-- -- --|-- dd --|-- -- --'}


def lay_clocks(name, o):
    """Fifteen clocks on a wall, and their hands draw the digit"""
    start(.05, samples=56); rect(0, 0, 9, 9, -.3, bump(c(of(name, o['walls']), rough=.95), 60, .15, 4, .004)); r = random.Random(name); face_, rim, hand, idle = c(o['face'], rough=.5), c(o['rim'], rough=.3, coat=.8), c(o['hand'], rough=.4), c(o['idle'], rough=.6); W = .425; rows = CLOCKS.get(name)
    if not rows and name != 'space': num(name, 'fredoka', hand, depth=.06, w=.9, h=1.1, at=(0, 0, 0)); daylight(much=260); return
    for j in range(5):
        for i in range(3):
            x, y = (i - 1) * W, (2 - j) * W; disc(x, y, W * .485, 0, rim, .10); disc(x, y, W * .43, .012, face_, .02); k = rows.split('|')[j].split()[i] if rows else '--'
            if k == '--':
                for e in (.0, .06): rect(x - .055, y - .055 , W * .30, .020, .03, idle, .01, math.radians(45))
                continue
            for q in k: dx, dy = {'r': (1, 0), 'l': (-1, 0), 'u': (0, 1), 'd': (0, -1)}[q]; rect(x + dx * W * .20, y + dy * W * .20, W * (.46 if dx else .19), W * (.46 if dy else .19), .055, hand, .025, bevel=.02)
            disc(x, y, W * .10, .075, hand, .03)
    daylight(much=300)


def lay_count(name, o):
    """No digit at all: count them"""
    start(.05, samples=48); C = o['sky']; sky(tuple((k / (len(C) - 1), q) for k, q in enumerate(C))); r = random.Random(name + o['who'][0]); n = nr(name)
    if n > 9:
        if name == 'colon': [put(thing('e:' + o['who'][0]), (0, y, 0), .34) for y in (.28, -.28)]
        elif name != 'space': num(name, 'LilitaOne', c(o['ink'], rough=.6), depth=.08, w=.9, h=1.1)
        daylight(much=250); return
    wire = c(o['ink'], rough=.5); L = [y + o.get('up', 0) for y in (.70, .16, -.36)]; at = {0: (), 1: ((1, 0),), 2: ((1, -.22), (1, .22)), 3: ((0, .1), (1, -.2), (2, .15)), 4: ((0, -.24), (0, .22), (2, -.2), (2, .26)), 5: ((0, -.26), (0, .24), (1, 0), (2, -.24), (2, .26))}
    rows = {0: (0, 0, 0), 1: (0, 1, 0), 2: (0, 2, 0), 3: (1, 1, 1), 4: (2, 0, 2), 5: (2, 1, 2), 6: (2, 2, 2), 7: (2, 3, 2), 8: (3, 2, 3), 9: (3, 3, 3)}[n]
    for y, k in zip(L, rows):
        f = lambda x: y - .05 * (1 - (x / .7) ** 2); tube([Vector((x / 10, f(x / 10), 0)) for x in range(-9, 10)], .011, wire)
        for i in range(k): x = (i - (k - 1) / 2) * .40 + r.uniform(-.02, .02); s = .37; q = put(thing('e:' + r.choice(o['who'])), (x, f(x) + s * o.get('sit', .42), .02), s, (0, 0, r.gauss(0, .05))); q.scale = (q.scale.x * r.choice((-1, 1)), q.scale.y, q.scale.z * .7)
    for e in (-1, 1): rect(e * .69, -.2, .05, 2.6, -.05, wire, .05)
    num(name, 'LilitaOne', c(o['ink'], rough=.6), depth=.02, w=.42, h=.36, at=(0, -.93, .06)); daylight(much=250)


WORD = dict(zip('0123456789', ('ZE RO', 'ONE', 'TWO', 'TH REE', 'FO UR', 'FI VE', 'SIX', 'SE VEN', 'EI GHT', 'NI NE'))); LINES = {'1': 'O N E', '2': 'T W O', '6': 'S I X', '0': 'ZE RO', '3': 'TH RE E', '4': 'FO UR', '5': 'FI VE', '7': 'SE VE N', '8': 'EI GH T', '9': 'NI NE'}
def lay_word(name, o):
    """The word fills the display, as on a wood-type poster, with the figure small beside it"""
    start(.05, samples=40); paper, a, b = of(name, o['inks']); rect(0, 0, 9, 9, -.2, bump(c(paper, rough=.95), 90, .10, 4, .002)); daylight(much=290); I = [bump(c(q, rough=.7), 60, .12, 4, .002) for q in (a, b)]
    if name in ('colon', 'space', 'am', 'pm'):
        if name != 'space': num(name, o['font'], I[0], w=1.14, h=1.5, depth=.05, bevel=.006)
        return
    L_ = LINES[name].split(); H = 2.24 / len(L_)
    for i, t in enumerate(L_): num(t, o['font'], I[i % 2], w=1.20, h=H * .93, at=(0, 1.12 - H * (i + .5), -.15), depth=.05, bevel=.006, stretch=4)
    n = nr(name); disc(.44, -.94 if n % 2 else .94, .17, .06, c(paper, rough=.7), .10); num(name, o['font'], I[0], w=.22, h=.22, at=(.44, -.94 if n % 2 else .94, .06), depth=.02, bevel=.002)


def lay_crop(name, o):
    """Far too large for its display, two colours, nothing else"""
    start(.0, samples=36); n = nr(name); bg, ink, third = of(name, o['inks']); rect(0, 0, 9, 9, -.4, c(bg, rough=.95))
    if name in ('colon', 'am', 'pm'): num(name, o['font'], c(ink, rough=.8), w=1.2, h=2.0, depth=.05, bevel=.0)
    elif name != 'space':
        q = c(third, rough=.9); k = n % 4
        if k == 0: disc(.42, -.78, .62, -.32, q, .02)
        elif k == 1: rect(0, -.80, 3, .80, -.32, q, .02)
        elif k == 2: rect(-.40, 0, .62, 3, -.32, q, .02)
        else: rect(.2, .7, 3, .55, -.32, q, .02, .5)
        num(name, o['font'], c(ink, rough=.8), w=1.62, h=2.62, at=((-.10, .10)[n % 2], (.10, -.10, .0)[n % 3], -.2), depth=.05, bevel=.0, stretch=2)
    daylight('ffffff', 'ffffff', much=300)


def opening(name, t):
    """Is this point in the digit? The colon's dots are larger than the font's"""
    if name == 'space': return lambda x, y: False
    return (lambda x, y: min(math.hypot(x, y - .34), math.hypot(x, y + .34)) < .185) if name == 'colon' else t


def lay_gap(name, o):
    """Everything is there but the digit: what you read is the opening"""
    start(.05, samples=64); C = o['behind']; sky(tuple((k / (len(C) - 1), q) for k, q in enumerate(C)), z=-1.2, strength=1.15); r = random.Random(name + o['font']); t = opening(name, where(name, o['font'], w=1.04, h=1.74)); K = [c(q, rough=.6, coat=.2) for q in o['inks']]; W = o['what']; full = [0]
    for z, s0, s1, many in ((-.30, .20, .28, 520), (-.05, .12, .18, 760), (.14, .08, .12, 620), (.18, .045, .07, 1500)):
        for _ in range(many):
            x, y, s = r.uniform(-.74, .74), r.uniform(-1.26, 1.26), r.uniform(s0, s1); R = s * .43
            if any(t(x + R * math.cos(a), y + R * math.sin(a)) for a in (0, .785, 1.571, 2.356, 3.142, 3.927, 4.712, 5.498)) or t(x, y): continue
            w = r.choice(W) if r.random() < .16 and full[0] < 70 and z > -.3 else 'leaf'
            if w == 'leaf': leaf_at(x, y, z + r.uniform(-.06, .06), s, r.uniform(0, math.tau), r.choice(K), r)
            else: full[0] += 1; q = put(thing('e:' + w), (x, y, z + .10), s * 1.25, (0, 0, r.uniform(0, math.tau) if o.get('spin', True) else r.gauss(0, .2)))
    if o.get('sun'): disc(.1, .2, .30, -1.1, lamp(o['sun'], 1.3), .001)
    daylight(much=260)


def leaf_at(x, y, z, s, a, m, r):
    n = 7; V = []; w = s * r.uniform(.20, .28)
    for k in range(n + 1): u = k / n; b = math.sin(math.pi * u ** .8) * w; V += [(u * s - s / 2, b, .02 * math.sin(u * 3)), (u * s - s / 2, 0, -.018 + .02 * math.sin(u * 3)), (u * s - s / 2, -b, .02 * math.sin(u * 3))]
    q = mesh('leaf', V, [f for k in range(n) for f in ((k * 3, k * 3 + 1, k * 3 + 4, k * 3 + 3), (k * 3 + 1, k * 3 + 2, k * 3 + 5, k * 3 + 4))], m, smooth=True); q.location = (x, y, z); q.rotation_euler = (r.uniform(-.4, .4), r.uniform(-.4, .4), a); return q


def lay_square(name, o):
    """A square from above, and everybody with an umbrella happens to stand in a digit"""
    start(.05, samples=56); r = random.Random(name + o['floor']); m = bump(c(o['floor'], rough=.9), 60, .2, 4, .004); rect(0, 0, 9, 9, -.40, m); g = c(o['joint'], rough=.9)
    for k in range(-8, 9): rect(k * .17, 0, .008, 3, -.396, g, .004); rect(0, k * .17, 3, .008, -.396, g, .004)
    t = opening(name, where(name, o['font'], w=1.06, h=1.86)); U = [c(q, rough=.45, coat=.3) for q in o['inks']]; P = []; R = o.get('r', .070); stick = c('302820')
    for _ in range(9000):
        x, y = r.uniform(-.62, .62), r.uniform(-1.05, 1.05)
        if t(x, y) and all(math.hypot(x - a, y - b) > R * 1.50 for a, b in P): P.append((x, y))
    for x, y in P:
        q, a0, z = r.choice(U), r.uniform(0, 1), r.uniform(-.30, -.20); n = 8; V = [(x, y, z + .06)]; F = []
        for j, (rr, h) in enumerate(((.45, .045), (.8, .015), (1.0, -.02))): V += [(x + R * rr * (1 if k % 2 == 0 else (.985, .95, .90)[j]) * math.cos(a0 + math.tau * k / 16), y + R * rr * (1 if k % 2 == 0 else (.985, .95, .90)[j]) * math.sin(a0 + math.tau * k / 16), z + h - (.004 if k % 2 else 0)) for k in range(16)]
        F = [(0, 1 + k, 1 + (k + 1) % 16) for k in range(16)] + [(1 + j * 16 + k, 1 + (j + 1) * 16 + k, 1 + (j + 1) * 16 + (k + 1) % 16, 1 + j * 16 + (k + 1) % 16) for j in range(2) for k in range(16)]; mesh('umbrella', V, F, q); ball((x, y, z + .066), .008, stick, sub=2)
    out = 0
    for _ in range(400):
        x, y = r.uniform(-.62, .62), r.uniform(-1.12, 1.12)
        if out < 5 and not any(t(x + R * 2 * math.cos(a), y + R * 2 * math.sin(a)) for a in range(7)) and not t(x, y): out += 1; ball((x, y, -.30), .028, c(r.choice(('402820', 'e0b080', '201810'))), (1, 1, .8), 3); ball((x, y, -.34), .05, c(r.choice(o['inks'])), (1.2, .7, .5), 3)
    front(2.4); light('SUN', (-2, 2, 4), (0, 0, 0), 3.4, hexcolor('fff0d8'), .02); surroundings('ffffff d8e8ff b0c0e0', .75, 2)


def lay_ball(name, o):
    """Balls from a pool table, each digit its own colour as it is there"""
    start(.05, samples=80); rect(0, 0, 9, 9, -.55, bump(c('108058', rough=1), 300, .3, 3, .002)); n = nr(name); Q = ('f4f0e4', 'f0b810', '1838a8', 'd01c20', '582080', 'f06010', '106838', '780c18', '181418', 'f0b810', 'f4f0e4', 'd01c20', '1838a8', 'f4f0e4'); m = c(Q[n], rough=.08, coat=1)
    ball((0, .0, .0), .62, m if n != 9 else c('f4f0e4', rough=.08, coat=1), sub=6)
    if name == 'space': daylight(much=200); return
    if n == 9:
        b = ball((0, 0, 0), .623, c(Q[9], rough=.08, coat=1), sub=6); bm = b.data; keep = [p.index for p in bm.polygons if abs(p.center.y) < (.34 if abs(bm.vertices[0].co.x) < 2 else .3)]; V = [tuple(v.co) for v in bm.vertices]; F = [tuple(bm.polygons[i].vertices) for i in keep]; e = mesh('stripe', V, F, c(Q[9], rough=.08, coat=1), smooth=True); e.location = b.location; e.scale = b.scale; e.rotation_euler = b.rotation_euler; b.hide_render = True
    d = ball((0, 0, .322), .43, c('fffcf0', rough=.10, coat=1), (1, 1, .74), 6); num(name, 'archivoblack', c('100c10', rough=.2, coat=.6), depth=.02, bevel=.0, w=.40, h=.50, at=(0, 0, .632)); chalk = c('3080d0', rough=1); s = 1 if n % 2 else -1; rect(.44 * s, -.90, .20, .20, -.36, chalk, .18, .4, bevel=.02); front(2.4); disc(.44 * s, -.90, .06, -.352, c('184878', rough=1), .004); light('AREA', (0, 1.2, 4.2), (0, 0, 0), 130, hexcolor('fff4e0'), 1.4, .6); surroundings('ffffff 90a898 102818', .35, 2)


PRINT = (('f0ead8', 'd83020', '181818'), ('f0b820', '181818', 'd83020'), ('2858b8', 'f8f0e0', 'f0b820'), ('e87868', '182848', 'f8e8d0'), ('88c8b8', 'c02838', 'f8f0dc'))
big('Art movements', lay_clocks,
    clock_wall=dict(walls=('f0a890', '88c0b8', 'f0cc78', 'a8b0e0'), face='fffcf4', rim='282c38', hand='181c28', idle='d8d4cc'))
big('Animals', lay_count,
    count_birds=dict(sky=('fff0c8', 'b8e4f0', '68b8e8'), ink='28304c', who=('bird', 'blackbird', 'dove', 'parrot')),
    count_socks=dict(sky=('d8f0c0', 'c8ecf4', '80ccf0'), ink='8c5c38', who=('socks', 't-shirt', 'jeans', 'dress', 'gloves'), sit=-.40, up=.16))
big('Typography', lay_word, spelled_out=dict(font='Anton', inks=PRINT))
big('Art movements', lay_crop, poster_crop=dict(font='archivoblack', inks=(('f4ece0', '181818', 'f04830'), ('f8c020', '2038a0', 'f8f0e4'), ('f08cb0', 'c01830', 'f8d8e0'), ('183c70', 'f8f0e4', 'f09830'), ('f8e070', '187048', 'f8f4e8'), ('f05838', 'f8ecd8', '601828'))))
big('Nature', lay_gap,
    leaf_gap=dict(font='fredoka', behind=('fff8c0', 'd8f4ff', '88d0f8'), inks=('2c7c30', '48a038', '1c5c30', '80c040', '3c8c50'), what=('leaf',)),
    autumn_gap=dict(font='baloo2', behind=('fff0d0', 'c8ecf8', '70b8e8'), inks=('d85018', 'f09020', 'b02818', 'f0c030', '8c3c18'), what=('leaf',)),
    flower_gap=dict(font='fredoka', behind=('ffffff', 'fff4d8', 'ffe0e8'), inks=('48a038', '2c7c30'), what=('cherry_blossom', 'hibiscus', 'blossom', 'sunflower', 'rosette')))
big('Everyday life', lay_square, umbrella_square=dict(floor='d8d0c4', joint='b8b0a4', font='fredoka', inks=('e03038', 'f8c028', '2878d0', '30a860', 'f06898', '8848b8', 'f88028')))
big('Everyday life', lay_ball, pool_balls=dict())
