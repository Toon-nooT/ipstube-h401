"""Other ways to a digit: as a dark shape in a landscape, as a shadow on a wall, as a building, as an animal, on a front door"""
from personas47 import *


def dark(q, m): return shade_all(q, m)
def shade_all(q, m):
    for k in [q, *q.children_recursive]:
        if k.type == 'MESH':
            k.data = k.data.copy()
            for i in range(len(k.data.materials)): k.data.materials[i] = m
            if not k.data.materials: k.data.materials.append(m)
    return q


def lay_dusk(name, o):
    """The digit is part of the landscape: dark before a bright sky, with somebody on it"""
    start(.0, samples=44); front(2.4); C = o['sky']; fade(-1.5, tuple((k / (len(C) - 1), q) for k, q in enumerate(C)), -1.0, 1.25, 1.0); r = random.Random(name + o['font']); K = material(color=hexcolor(o.get('dark', '06040a')), rough=1)
    sx, sy, sr, sq = o.get('sun', (.22, .34, .34, 'fff0c0')); side = 1 if nr(name) % 2 else -1; disc(sx * side, sy, sr, -1.40, lamp(sq, 1.0), .001); disc(sx * side, sy, sr * 1.35, -1.42, see_through(sq, .10), .001)
    for k, (h, q, rough) in enumerate(o['hills']): hill(-1.25 + k * .16, h, lamp(q, 1.0), 11 + k * 5 + nr(name) * .3, rough, wave=o.get('wave', 1.6))
    if 'trees' in o:
        for k in range(o['trees'][1]): x = r.uniform(-.70, .70); q = stand(o['trees'][0], x, o['trees'][2] + r.uniform(-.03, .03), -.80, r.uniform(.22, .38)); shade_all(q, lamp(o['trees'][3], 1.0))
    y, h = o.get('y', .02), 1.52; a = num(name, o['font'], K, depth=.05, bevel=.004, at=(0, y, -.30), w=1.0, h=h); hill(-.20, -.80, K, 40 + nr(name), .05, wave=2.2); bpy.context.view_layer.update()
    if a:
        P, up = tops(a); W = o['on']; n = 0 if name == 'colon' else o.get('many', 2); used = []
        good = [p for p in P if p[1] > up - .10] or P
        for k in range(n):
            for _ in range(30):
                x, hh = r.choice(good if k == 0 else P)
                if all(abs(x - u) > .30 for u in used): break
            else: continue
            used.append(x); w = W[(nr(name) + k * 2) % len(W)]; s = o.get('size', .30) * r.uniform(.85, 1.1); q = put(thing('e:' + w), (x, y + hh + s * .40, -.28), s, (0, 0, r.gauss(0, .06))); q.scale = (q.scale.x * r.choice((-1, 1)), q.scale.y, q.scale.z * .1); shade_all(q, K)
    for w, x, yy, s in o.get('near', ()): q = stand(w, x * side, yy, -.12, s); shade_all(q, K)
    for k in range(o.get('flock', 0)):
        x, yy, s = r.uniform(-.6, .6), r.uniform(.55, 1.08), r.uniform(.035, .06)
        for e in (-1, 1): tube([Vector((x + e * s * t, yy + s * .55 * math.sin(t * 2.6), -.9)) for t in (0, .25, .5, .75, 1)], .006, K)


def lay_cast(name, o):
    """Somebody left a heap of things on a table. Its shadow on the wall is what counts"""
    start(.05, samples=90); r = random.Random(name + o['wall']); wall = bump(c(o['wall'], rough=.95), 60, .18, 5, .004); rect(0, 0, 9, 9, -.90, wall); rect(0, -1.62, 9, 1.3, .60, c(o['table'], rough=.6, coat=.2), 1.6, bevel=.02)
    a = num(name, o['font'], c('000000'), depth=.02, bevel=0, at=(-.61, .31, .55), w=.74, h=1.10)
    if a: a.visible_camera = False; a.visible_glossy = False
    x = -.50
    while x < .52: s = r.uniform(.26, .40); w = r.choice(o['heap']); q = put(thing('e:' + w), (x, -.97 + s * .42, r.uniform(-.25, .25)), s, (0, 0, r.gauss(0, .14))); q.visible_shadow = False; x += s * .52
    light('SPOT', (-2.3, .62, 4.6), (.10, .14, -.9), o.get('light', 900), hexcolor('fff2d8'), .03, spot=36, blend=.5); front(2.4); surroundings('ffffff ffe8c8 c8d8ff', .35, 2)


def lay_house(name, o):
    """Someone built it, and people live in it"""
    start(.05, samples=56); C = o['sky']; sky(tuple((k / (len(C) - 1), q) for k, q in enumerate(C))); r = random.Random(name + o['font']); y, h = .06, 1.62
    for k in range(3): puff(r.uniform(-.6, .6), r.uniform(.5, 1.1), -1.2, r.uniform(.22, .34), c('ffffff', rough=.9), r)
    q = of(name, o['walls']); a = num(name, o['font'], bump(c(q, rough=.9), 70, .15, 3, .003), depth=.46, bevel=.008, at=(0, y, -.55), w=1.06, h=h); bpy.context.view_layer.update()
    if a:
        z = -.09; t = where(name, o['font'], w=1.06, h=h); step = o.get('step', .125); glass, lit, frame_ = c('2c4458', rough=.1, coat=1), lamp('ffd890', 1.1), c('fff8ec', rough=.6)
        for j in range(int(h / (step * 1.15)) + 1):
            for i in range(int(1.06 / step) + 1):
                x, yy = -.53 + (i + .5) * step, y - h / 2 + (j + .5) * step * 1.15
                if all(t(x + e * step * .40, yy - y + g * step * .46) for e in (-1, 0, 1) for g in (-1, 0, 1)):
                    rect(x, yy, step * .62, step * .74, z, frame_, .012); rect(x, yy, step * .46, step * .58, z + .008, lit if r.random() < .30 else glass, .008); rect(x, yy, step * .05, step * .58, z + .014, frame_, .006)
                    if r.random() < .22: rect(x, yy - step * .40, step * .80, step * .10, z + .03, c(r.choice(('d84848', '48a058', '3878b8', 'e8b040')), rough=.7), .05)
        P, up = tops(a); last = -9
        for x, hh in P:
            if x - last > .17 and hh > up - .75: last = x; w = r.choice(o['roof']); s = r.uniform(.13, .22); k = put(thing('e:' + w), (x, y + hh + s * .42, -.32), s)
        rf = c(o['roofs'], rough=.8)
        for x, hh in P: rect(x, y + hh + .006, .030, .024, -.05, rf, .54)
    rect(0, -1.02, 3, .42, .20, c('585c68', rough=.95), .8); rect(0, -.83, 3, .03, .24, c('c8c4bc', rough=.9), .5); side = 1 if nr(name) % 2 else -1; stand(of(name, o['street']), .28 * side, -.86, .42, .34); stand(r.choice(o['green']), -.42 * side, -.72, .30, .34); daylight(much=250)


def pipe(P, R, m, n=20):
    """A tube that's not everywhere as thick"""
    V, F = [], []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = Vector((-t.y, t.x, 0)); w = Vector((0, 0, 1)); V += [p + (u * math.cos(a) + w * math.sin(a)) * R[i] for a in (math.tau * k / n for k in range(n))]
    for i in range(len(P) - 1): F += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    V += [P[0], P[-1]]; F += [(len(V) - 2, (k + 1) % n, k) for k in range(n)] + [(len(V) - 1, (len(P) - 1) * n + k, (len(P) - 1) * n + (k + 1) % n) for k in range(n)]
    return mesh('pipe', V, F, m, smooth=True)


def lay_beast(name, o):
    """Somebody very long, who lies down as the digit"""
    start(.05, samples=56); B = o['ground']; sky(tuple((k / (len(B) - 1), q) for k, q in enumerate(B)), z=-.75, strength=.85) if len(B) > 1 else rect(0, 0, 9, 9, -.7, bump(c(B[0], rough=.95), 80, .3, 4, .006)); r = random.Random(name); R = o.get('thick', .125); base = c(o['skin'], rough=o.get('rough', .55), coat=o.get('coat', .3)); L_ = [p for p in paths(name, .92, .92)] or []
    parts = [[q for q, _ in walk(p, .022)] for p in L_]; parts = [p for p in parts if len(p) > 3]
    if name in ('colon', 'space', 'am', 'pm') or not parts:
        if name == 'colon':
            for yy in (.26, -.26): put(thing('e:' + o['head']), (0, yy, 0), .40)
        elif name != 'space': outlined(name, 'chango', o['skin'], o.get('spots', '402010'), -.2, .9, 1.2)
        daylight(much=o.get('light', 240)); return
    for i, p in enumerate(parts):
        n = len(p); first, last = i == 0, i == len(parts) - 1; Q = [R * min(1, .55 + k * .06 if first else 1) * (max(.12, (n - k) / (n * .55)) if last and o.get('tail', True) and (n - k) < n * .55 else 1) * (1 + .03 * math.sin(k * .5)) for k in range(n)]; pipe(p, Q, base)
        if 'belly' in o: pipe([q + Vector((0, 0, R * .28)) for q in p], [v * .80 for v in Q], c(o['belly'], rough=.6))
        if 'spots' in o:
            for k in range(6, n - 4, o.get('every', 5)):
                t = (p[k + 1] - p[k - 1]).normalized(); u = Vector((-t.y, t.x, 0)); m = c(o['spots'], rough=.6)
                if o.get('bands', True): tube([p[k] + (u * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)) * Q[k] * 1.0 for a in (math.pi * j / 12 for j in range(13))], .017, m)
                else: ball(p[k] + u * r.uniform(-.5, .5) * R + Vector((0, 0, Q[k] * .86)), r.uniform(.020, .036), m, (1, 1, .4), 3)
        if o.get('legs') and n > 30:
            for k in (int(n * .16), int(n * .24), int(n * .62), int(n * .72)):
                t = (p[k + 1] - p[k - 1]).normalized(); u = Vector((-t.y, t.x, 0)); e = 1 if k % 2 else -1; f = p[k] + u * e * (R + .055) + Vector((0, 0, -.02)); tube([p[k] + u * e * R * .5, f], .042, base); ball(f, .050, c(o.get('paws', o['skin']), rough=.6), (1, 1, .8), 4)
    p = parts[0]; t = (p[0] - p[3]).normalized(); q = put(thing('e:' + o['head']), p[0] + t * .07 + Vector((0, 0, .16)), o.get('size', .46), (0, 0, 0)); q.scale = (q.scale.x, q.scale.y, q.scale.z * .7); daylight(much=o.get('light', 240))


def lay_door(name, o):
    """The number on the front door, of another house each time"""
    start(.05, samples=60); r = random.Random(name + 'door'); q = of(name, o['doors']); wall = of(name, o['walls']); rect(0, 0, 9, 9, -.5, bump(c(wall, rough=.95), 30, .4, 5, .01)); fr = c('f4efe4', rough=.5, coat=.3)
    rect(0, -.02, 1.22, 2.30, -.28, fr, .22, bevel=.02); m = bump(c(q, rough=.35, coat=.7), 50, .05, 2, .002); rect(0, -.06, 1.02, 2.16, -.12, m, .20, bevel=.012)
    for x in (-.25, .25):
        for y, h in ((-.72, .60),): rect(x, y, .38, h, -.098, m, .05, bevel=.02); rect(x, y, .28, h - .10, -.075, m, .04, bevel=.018)
    brass = material(color=hexcolor(o.get('metal', 'e8b848')), metal=1, rough=.22); rect(0, -.24, .40, .09, -.06, brass, .05, bevel=.012); rect(0, -.24, .32, .018, -.03, c('201810'), .02); ball((.40, -.24, .02), .060, brass, (1, 1, .8), 5)
    a = num(name, o['font'], brass, depth=.06, bevel=.014, at=(0, .46, -.10), w=.80, h=1.06)
    w = of(name, o['by']); stand(w, .34 * (1 if nr(name) % 2 else -1), -.86, .30, .40); rect(0, -1.16, 3, .16, .30, c('a49c90', rough=.9), .7, bevel=.02); daylight(much=300)


SKY = dict(gold=('ff9838', 'ffc860', 'ffe8b0', '88c0d8'), rose=('ff7860', 'ff9c90', 'f0b0c8', '8898d8'), mist=('e8f0e0', 'c0dcd8', '88b8c8', '5088a8'), noon=('fff0c0', 'c8ecf0', '78c8e8', '3890d0'), jungle=('f8f8a0', 'b8e080', '58b878', '207868'), ember=('ffd058', 'ff8030', 'd03838', '601848'), moon=('d8e0ff', '90a0e8', '4858b8', '181c60'), candy=('ffe0a0', 'ffa8c0', 'c888e0', '6868d0'))
# ---- Edvard Moen again, now by day (see personas39.py) ----
big('Animals', lay_dusk,
    dusk_cats=dict(sky=SKY['gold'], hills=((-.30, 'f0a050', .10), (-.55, 'c06838', .12)), font='chango', on=('cat', 'black_cat', 'bird'), sun=(.18, .30, .36, 'fff4d0'), flock=3),
    dusk_jungle=dict(sky=SKY['jungle'], hills=((-.10, '90c878', .16), (-.45, '40885c', .18)), font='rammettoone', on=('monkey', 'parrot', 'gorilla', 'snake'), near=(('palm_tree', .48, -.62, .56),), sun=(.1, .5, .30, 'ffffe0'), trees=('palm_tree', 4, -.30, '58a068')),
    dusk_savanna=dict(sky=SKY['ember'], hills=((-.40, 'c84828', .05), (-.62, '7c2420', .05)), font='LilitaOne', on=('eagle', 'monkey', 'bird'), near=(('giraffe', .40, -.60, .44), ('deciduous_tree', -.46, -.58, .50)), sun=(.0, .1, .46, 'fff0a0'), flock=4))
big('Nature', lay_dusk,
    dusk_mist=dict(sky=SKY['mist'], hills=((.30, 'a8ccd0', .24), (.0, '78a8b4', .22), (-.34, '487c8c', .18)), font='yesevaone', on=('owl', 'bird', 'dove'), trees=('evergreen_tree', 7, -.40, '406c78'), sun=(.26, .72, .16, 'ffffff'), wave=2.4, flock=5),
    dusk_peaks=dict(sky=SKY['rose'], hills=((.24, 'c890b8', .40), (-.12, '9060a0', .36), (-.46, '583878', .26)), font='galindo', on=('eagle', 'ram', 'goat'), sun=(.24, .56, .22, 'fff0e0'), wave=3.0))
big('Travel', lay_dusk, dusk_harbour=dict(sky=SKY['noon'], hills=((-.56, '4898c8', .01), (-.70, '286ca0', .01)), font='LilitaOne', on=('seal', 'dove', 'penguin', 'bird'), near=(('sailboat', .42, -.66, .40),), sun=(.25, .62, .17, 'ffffff'), flock=6))
big('Horror', lay_dusk, dusk_haunt=dict(sky=SKY['moon'], hills=((-.30, '5868c0', .14), (-.56, '303880', .14)), font='chango', on=('bat', 'black_cat', 'owl', 'ghost'), near=(('headstone', .44, -.70, .30), ('derelict_house', -.44, -.62, .40)), sun=(.10, .36, .40, 'f8faff')))
big('Children', lay_dusk, dusk_kites=dict(sky=SKY['candy'], hills=((-.36, 'e890b8', .10), (-.58, '9860b8', .10)), font='bubblegumsans', on=('rabbit', 'kite', 'balloon', 'dog', 'hatching_chick'), many=3, sun=(.20, .50, .20, 'fffae8')))
big('Art movements', lay_cast,
    cast_junk=dict(wall='f0b838', table='7c3c20', font='chango', heap=('teapot', 'books', 'alarm_clock', 'telephone', 'potted_plant', 'trophy', 'hammer', 'teddy_bear', 'umbrella', 'violin')))
big('Travel', lay_house, house_row=dict(sky=('d8f4ff', '90d0f0', '58a8e0'), walls=('f0785c', '58b8a8', 'f8c858', '8890d8', 'f0a0b8'), roofs='78402c', roof=('potted_plant', 'cat', 'satellite_antenna', 'deciduous_tree', 'bird', 'tent'), street=('taxi', 'bus', 'bicycle', 'delivery_truck', 'motor_scooter'), green=('deciduous_tree', 'evergreen_tree', 'potted_plant'), font='rammettoone'))
big('Animals', lay_beast,
    long_cat=dict(ground=('48b8b0',), skin='f09830', spots='b85c18', head='cat_face', legs=True, paws='fff4e0', every=6),
    long_dog=dict(ground=('f0c850',), skin='8c5028', head='dog_face', legs=True, thick=.115),
    long_snake=dict(ground=('e8a070',), skin='48a848', spots='f8e850', head='dragon_face', every=7, thick=.105))
big('Everyday life', lay_door, front_doors=dict(doors=('c02830', '205c48', '283c70', '28242c', '583068', '2888a0'), walls=('b86048', 'd8ccb8', 'e8d8c8', '7c8c94'), font='playfairdisplay', by=('potted_plant', 'cat', 'package', 'umbrella', 'hiking_boot', 'dog')))
