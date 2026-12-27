"""Something runs down a digit from its top, and digits on a wet floor at night (see personas34.py)"""
from personas42 import *


def tops(a, n=46):
    """Where a digit is highest, from left to right: where snow would stay"""
    V = [v.co for v in a.data.vertices]; lo, hi, up = min(v.x for v in V), max(v.x for v in V), max(v.y for v in V); z = max(v.z for v in V) * .5; P = []
    for k in range(n):
        x = lo + (hi - lo) * (k + .5) / n; ok, p, *_ = a.ray_cast(Vector((x, up + 1, z)), Vector((0, -1, 0)))
        if ok: P.append((x, p.y))
    return P, up


def lay_drip(name, o):
    """Thick stuff on top, that runs down in drops of different lengths"""
    start(.05, samples=56); ground(o); y = o.get('y', 0); a = num(name, o['font'], shiny(of(name, o['ink']), .24, .10), depth=.30, bevel=.04, at=(0, y, -.15), w=1.02, h=1.74)
    if 'edge' in o: num(name, o['font'], c(o['edge'], rough=.5, coat=.4), depth=.20, bevel=.018, offset=.032, at=(0, y, -.165), w=1.02, h=1.74)
    r = random.Random(name + o['font']); bpy.context.view_layer.update()
    if a:
        P, up = tops(a); m = shiny(o['stuff'], o.get('gloss', .16), o.get('glow', .06)); parts = []; t = o.get('thick', .075); last = -9
        for x, h in P:
            if h < up - o.get('reach', .62): continue          # Not on what lies far below
            for z in (-.10, .02, .13): parts.append((x, y + h - .010 + r.uniform(-.006, .006), z, t * r.uniform(.84, 1.0)))
            if x - last > o.get('apart', .10) * r.uniform(.8, 1.5):
                last = x; long_ = r.choice((.07, .12, .20, .30)) * o.get('long', 1); b = r.uniform(.034, .050) * o.get('fat', 1)
                n = max(8, round(long_ / .022))
                for k in range(n + 1): parts.append((x, y + h - long_ * k / n, .175 - .02 * (k == 0), b * (.84 + .22 * max(0, 1 - (n - k) * long_ / n / .04) + .12 * (k < 2))))
        if parts: q = melted(parts, .016, 6, m)
        if 'sprinkle' in o:
            C = [shiny(k, .2, .1) for k in o['sprinkle']]
            for _ in range(26):
                x, h = r.choice(P)
                if h < up - .62: continue
                q = ball((x, y + h - r.uniform(-.03, .03), .20 + r.uniform(-.01, .02)), .016, r.choice(C), (2.2, 1, 1), 3); q.rotation_euler = (0, 0, r.uniform(0, 3))
    if 'by' in o: side = 1 if nr(name) % 2 else -1; stand(of(name, o['by']), .30 * side, -.80, .26, o.get('size', .48), -.08 * side)
    if 'specks' in o:
        q_, n_, b, glow = o['specks']
        for _ in range(n_): ball((r.uniform(-.66, .66), r.uniform(-1.1, 1.1), -1.0), b * r.uniform(.6, 1.4), lamp(q_, glow), sub=2)
    daylight(much=o.get('light', 230))


def lay_mirror(name, o):
    """Night, and a floor so wet that all that stands on it is there twice"""
    start(.05, samples=60); b = o['sky']; line = -.44; rect(0, 0, 9, 9, -1.4, c('030306', rough=1)); fade(-1.35, tuple((k / (len(b) - 1), q) for k, q in enumerate(b)), line, 1.25, .8); r = random.Random(name + o['font']); side = 1 if nr(name) % 2 else -1
    q = of(name, o['ink']); g = o.get('glow', .55); m = shiny(q, .2, g); w = of(name, o['by']); made = []
    d = num(name, o['font'], m, depth=.24, bevel=o.get('bevel', .03), at=(0, line + (.74 if name != 'colon' else 1.0), -.30), w=o.get('w', 1.02), h=1.44); made += [d] if d else []; made.append(stand(w, .30 * side, line + .27, .05, o.get('size', .56)))
    for k in range(o.get('lamps', 16)): x, yy = r.uniform(-.66, .66), r.uniform(line + .10, 1.0); made.append(ball((x, yy, -1.1), .012 * r.uniform(.6, 1.8), lamp(r.choice(o['dots']), 1.8), sub=3))
    bpy.context.view_layer.update()
    for k in made:
        for t in [k, *k.children_recursive]:
            if t.type != 'MESH': continue
            u = t.copy(); u.data = t.data.copy(); bpy.context.collection.objects.link(u); u.parent = None; u.matrix_world = Matrix.Translation((0, 2 * line, 0)) @ Matrix.Diagonal((1, -1, 1, 1)) @ t.matrix_world; u.data.flip_normals()
    n = bpy.data.materials.new('wet'); n.use_nodes = True; t = n.node_tree; t.nodes.clear(); a, e = t.nodes.new('ShaderNodeOutputMaterial'), t.nodes.new('ShaderNodeBsdfTransparent'); e.inputs[0].default_value = (*(v * .62 + .06 for v in hexcolor(o.get('wet', 'a0b0d0'))), 1); t.links.new(e.outputs[0], a.inputs[0])
    for k in range(5): rect(0, line - .06 - .11 * k - .6, 3, 1.2, .62 + k * .01, n if k == 0 else n2(k), .001)
    rect(0, line, 3, .008, .60, lamp(q, .5), .002); light('AREA', (0, line + .5, .9), (0, line, -.3), 4, hexcolor(q), .9, .3); daylight(much=o.get('light', 150))


def n2(k):
    """Deeper down there's less of it"""
    n = bpy.data.materials.new('deep'); n.use_nodes = True; t = n.node_tree; t.nodes.clear(); a, e = t.nodes.new('ShaderNodeOutputMaterial'), t.nodes.new('ShaderNodeBsdfTransparent'); e.inputs[0].default_value = (.80, .82, .86, 1); t.links.new(e.outputs[0], a.inputs[0]); return n


# ---- Philippa Quill, ices cakes that are never eaten, Bath ----
big('Winter festivities', lay_drip,
    snow_cap=dict(stuff='f4f8ff', gloss=.7, ink=('d82c3c', '2c9c54', '2c78d0'), edge='101828', bg='081020', font='chango', long=.45, thick=.095, by=('snowman', 'penguin', 'deer', 'polar_bear', 'christmas_tree'), specks=('ffffff', 36, .010, .9)))
big('Food', lay_drip,
    icing_run=dict(stuff='ff8cc0', ink=('e8b070',), edge='4c2410', bg='100a0c', font='galindo', sprinkle=('ffe040', '50c8ff', '70e060', 'ffffff', 'ff4060'), by=('cupcake', 'doughnut', 'birthday_cake', 'cookie', 'soft_ice_cream')),
    choco_run=dict(stuff='4a2010', gloss=.10, ink=('fff0d0',), edge='70401c', bg='0e0806', font='rammettoone', by=('strawberry', 'chocolate_bar', 'cherries', 'banana', 'cookie')),
    honey_run=dict(stuff='f0a010', gloss=.05, glow=.22, ink=('fff4d8',), edge='603808', bg='100a04', font='baloo2', long=1.5, by=('honeybee', 'honey_pot', 'bear', 'sunflower')))
big('Horror', lay_drip,
    slime_run=dict(stuff='70f030', gloss=.06, glow=.25, ink=('8850d0',), edge='180830', bg='06080a', font='creepster', long=1.6, by=('skull', 'spider', 'eye', 'ghost', 'jack-o-lantern')),
    blood_run=dict(stuff='c00818', gloss=.05, ink=('f0ece4',), edge='300408', bg='0a0406', font='metalmania', long=1.8, by=('bat', 'dagger', 'coffin', 'candle', 'wolf')))
big('Nature', lay_drip,
    lava_run=dict(stuff='ff3000', gloss=.45, glow=.30, ink=('786a6c',), edge='100808', bg='100604', font='holtwoodonesc', long=1.5, by=('volcano', 't-rex', 'fire', 'sauropod'), specks=('ff8030', 22, .010, 1.8)))
big('Children', lay_drip,
    paint_run=dict(stuff='30b8f0', gloss=.08, ink=('ffd030', 'ff6070'), edge='301840', bg='0c0a14', font='bubblegumsans', long=1.3, by=('artist_palette', 'paintbrush', 'crayon', 'bucket', 'rainbow')))

# ---- Tadeusz Wolny, drives the last tram and photographs what is left of the day, Lodz ----
big('Travel', lay_mirror,
    wet_taxi=dict(by=('taxi', 'bus', 'motorcycle', 'racing_car', 'tram_car', 'motor_scooter'), sky=('402048', '181030', '05060e'), ink=('ffc830',), dots=('ffd070', 'ff6050', '60c0ff'), font='passionone'),
    wet_harbour=dict(by=('sailboat', 'ship', 'motor_boat', 'canoe', 'passenger_ship'), sky=('1c5070', '0c2440', '030814'), ink=('60e0ff',), dots=('ffe090', 'ffffff', 'ff8060'), font='SairaStencilOne'),
    wet_neon=dict(by=('tokyo_tower', 'statue_of_liberty', 'japanese_castle', 'cityscape', 'ferris_wheel'), sky=('601060', '281048', '08061a'), ink=('ff50b0', '50e8ff'), dots=('ff60c0', '60e0ff', 'ffe060'), font='righteous'))
big('Animals', lay_mirror,
    wet_cats=dict(by=('black_cat', 'cat', 'fox', 'owl', 'raccoon', 'mouse'), sky=('304068', '141c3c', '060814'), ink=('ffd888',), dots=('fff0b0', 'ffd070'), font='griffy'),
    wet_swans=dict(bevel=.014, by=('swan', 'duck', 'flamingo', 'frog', 'goose', 'turtle'), sky=('206858', '0c3038', '030c14'), ink=('c0ffe0',), dots=('ffffb0', 'c0ffd0'), font='yesevaone'))
big('Winter festivities', lay_mirror,
    wet_christmas=dict(by=('christmas_tree', 'snowman', 'deer', 'santa_claus', 'wrapped_gift', 'penguin'), sky=('284878', '101c44', '040818'), ink=('ff5858', '70f090'), dots=('ffe080', 'ff6060', '80ff90', '80c0ff'), font='lobster'))
