"""Someone large looks over the top of the digit, and digits kept under glass (see personas34.py and personas35.py)"""
from personas37 import *


def lay_peek(name, o):
    """A large head behind the digit, with its paws on top of it"""
    start(.05, samples=52); ground(o); who = of(name, o['who']); w, paw = who if isinstance(who, tuple) else (who, o['paw'])
    q = put(thing('e:' + w), (0, .56, -.62), o.get('size', 1.06)); q.scale = (q.scale.x, q.scale.y, q.scale.z * .6)
    sign = len(name) > 1; y, box = (-.50, (1.0, 1.04)) if sign else (-.36, (1.04, 1.24)); cs = o['ink']; a = num(name, o['font'], ink(of(name, cs)), depth=.26, bevel=.025, at=(0, y, -.05), w=box[0], h=box[1]); num(name, o['font'], c(o['edge'], rough=.5, coat=.4), depth=.18, bevel=.018, offset=.034, at=(0, y, -.062), w=box[0], h=box[1])
    if a and not sign:      # On a colon the paws would hide a dot
        top = max(v.co.y for v in a.data.vertices); X = [v.co.x for v in a.data.vertices if v.co.y > top - .10]; mid, half = (min(X) + max(X)) / 2, min(.27, max(.13, (max(X) - min(X)) / 2 - .06))
        for s in (-1, 1):
            m = c(paw, rough=.7); ball((mid + s * half, y + top + .01, .16), .105, m, (1, .92, .8), 4)
            for k in (-1, 0, 1): ball((mid + s * half + k * .058, y + top - .070 + abs(k) * .014, .20), .040, m, (1, 1.2, .8), 3)
    daylight(much=o.get('light', 230))


def lay_jar(name, o):
    """The digit and one large thing, on a foot under a glass bell jar"""
    start(.05, samples=72, bounces=8); ground(o); r = random.Random(name + o['font']); wood = bump(c(o.get('foot', '4a2814'), rough=.45, coat=.5), 26, .3, 4, .006, stretch=(1, 7, 1))
    for y, w, h in ((-.93, 1.16, .13), (-.82, 1.06, .09)): rect(0, y, w, h, .22, wood, .50, bevel=.035)
    P = [(-.50, -.77), (-.50, .46)] + [(-.50 * math.cos(t), .46 + .50 * math.sin(t)) for t in (math.pi * k / 40 for k in range(1, 40))] + [(.50, .46), (.50, -.77)]
    tube([Vector((x, y, .10)) for x, y in P], .014, material(color=hexcolor('e8f4ff'), rough=.08, coat=1, emit=hexcolor('b8d8f0'), strength=.35)); ball((0, .985, .10), .045, material(color=hexcolor('e8f4ff'), rough=.08, coat=1, emit=hexcolor('b8d8f0'), strength=.25))
    sheet([(x * .99, y) for x, y in P], -.50, c(o.get('back', '182030'), rough=.9), .02)      # What is behind the glass, a little lighter than the room
    outlined(name, o['font'], of(name, o['ink']), o.get('edge'), -.30, o.get('w', .80), 1.12, at=(0, .10), depth=.20, wide=.028)
    w = of(name, o['with']); s = 1 if nr(name) % 2 else -1; stand(w, .17 * s, -.52, .02, o.get('size', .52))
    if 'specks' in o:
        q, n, b, glow = o['specks']
        for _ in range(n): ball((r.uniform(-.42, .42), r.uniform(-.7, .75), r.uniform(-.4, .1)), b * r.uniform(.6, 1.3), lamp(q, glow), sub=2)
    for x, y0, y1, k in ((-.40, -.55, .48, .020), (-.345, -.10, .40, .009), (.42, -.60, -.05, .010)): tube([Vector((x, y0 + (y1 - y0) * t / 8, .26)) for t in range(9)], k, see_through('ffffff', .06))      # The windows of the room, in the glass
    daylight(much=o.get('light', 220))


# ---- Ingrid Vossen, runs a home for animals that nobody fetched, Zwolle ----
big('Animals', lay_peek,
    cat_shift=dict(who=(('cat_face', 'f0a030'), ('tiger_face', 'f0a020'), ('lion', 'f0b040')), size=1.02, ink=('fff4d8',), edge='6a3010', bg='100c14', font='rammettoone'),
    dog_shift=dict(who=(('dog_face', 'e8d8c0'), ('wolf', '8890a0'), ('fox', 'e87028'), ('raccoon', '707480')), ink=('58c8f0',), edge='103048', bg='0a0c14', font='chango'),
    bear_shift=dict(who=(('bear', '9a5830'), ('panda', '302c38'), ('polar_bear', 'e8f0f8'), ('koala', '98a0b0')), ink=('ffb838',), edge='4a2408', bg='0c0c10', font='londrinasolid'),
    farm_shift=dict(who=(('pig_face', 'f0a0b8'), ('cow_face', 'e8e0d8'), ('rabbit_face', 'e8e4ec'), ('horse_face', 'a06030'), ('mouse_face', 'a8acb8')), ink=('98e058',), edge='1c4010', bg='0a100c', font='galindo'),
    pond_shift=dict(who=(('frog', '60b848'), ('hamster', 'e8a050'), ('monkey_face', '9a6038'), ('owl', '8a5830')), ink=('ff80b0',), edge='4a1030', bg='0a1010', font='baloo2'))
big('Horror', lay_peek,
    night_shift=dict(who=(('ghost', 'f0f0f8'), ('ogre', 'd03028'), ('skull', 'e0e0e8'), ('jack-o-lantern', 'f08018'), ('goblin', 'c02830')), ink=('90f050',), edge='183808', bg='0a0812', font='creepster'))
big('Space', lay_peek,
    alien_shift=dict(who=(('alien', '90b0a8'), ('robot', 'a0b0c0'), ('alien_monster', '8858d8')), ink=('70ffd8',), edge='0c3840', bg='060818', font='audiowide'))
big('Children', lay_peek,
    toy_shift=dict(who=(('teddy_bear', 'b87038'), ('unicorn', 'e8e0f0'), ('clown_face', 'f8f0f0'), ('dragon_face', '58b048')), ink=('ffd840', 'ff7898', '68d0ff'), edge='302050', bg='0e0a18', font='bubblegumsans'))

# ---- Dorothea Lamm, winds the clocks of a closed museum, Weimar ----
big('Eras', lay_jar,
    jar_rose=dict(w=.784, **{T: ('rose', 'wilted_flower', 'butterfly', 'rose')}, ink=('ffc8d0',), edge='581020', back='201020', bg='0a0608', font='yesevaone', specks=('ffd890', 14, .008, 1.6)),
    jar_travels=dict(**{T: ('globe_showing_europe-africa', 'compass', 'sailboat', 'world_map', 'telescope')}, ink=('ffd078',), edge='3c2008', back='142430', bg='080a0c', font='metamorphous'))
big('Nature', lay_jar,
    jar_garden=dict(**{T: ('mushroom', 'potted_plant', 'cactus', 'four_leaf_clover', 'tulip', 'sunflower', 'lotus')}, ink=('d0f890',), edge='183c10', back='10281c', foot='383028', bg='060c08', font='hennypenny', specks=('e0ff90', 18, .008, 1.8)),
    jar_sea=dict(**{T: ('spiral_shell', 'coral', 'crab', 'tropical_fish', 'octopus', 'turtle', 'blowfish')}, ink=('a0f0ff',), edge='083848', back='083448', foot='c8a068', bg='040a10', font='gorditas', specks=('c0f0ff', 20, .010, .8)))
big('Winter festivities', lay_jar,
    jar_snow=dict(**{T: ('snowman', 'christmas_tree', 'house', 'penguin', 'evergreen_tree', 'deer', 'church')}, ink=('ffffff',), edge='a01830', back='183058', foot='801828', bg='080a14', font='lobster', specks=('ffffff', 46, .012, 1.1)))
big('Horror', lay_jar,
    jar_witch=dict(**{T: ('skull', 'spider', 'eye', 'bat', 'crystal_ball', 'candle', 'snake')}, ink=('c088ff',), edge='200838', back='201030', foot='282028', bg='08060c', font='griffy', specks=('b0ff70', 16, .009, 2.0)))
big('Space', lay_jar,
    jar_planets=dict(**{T: ('ringed_planet', 'rocket', 'full_moon', 'comet', 'flying_saucer', 'astronaut', 'satellite')}, ink=('ffe888',), edge='302058', back='14103c', foot='687088', bg='05060e', font='zendots', specks=('ffffff', 34, .007, 1.8)))
big('Food', lay_jar,
    jar_patisserie=dict(**{T: ('cupcake', 'croissant', 'shortcake', 'birthday_cake', 'pancakes', 'doughnut', 'pie')}, ink=('ffb0c8',), edge='6c2038', back='382028', foot='e8d8c8', bg='100a0c', font='oleoscript'))
