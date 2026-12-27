"""Big things, in four ways: on it, with it, a few of them, and in the middle of it (see personas33.py)"""
from personas33 import *


def ink(q, glow=.10): return shiny(q, .18, glow)


def ground(o):
    """Behind it all: dark (one colour), or in full colour (from one to the next)"""
    b = o.get('bg', '0c1024')
    if isinstance(b, str): rect(0, 0, 9, 9, -1.3, c(b, rough=1))
    else: sky(tuple((k / (len(b) - 1), q) for k, q in enumerate(b)))


def top_of(q):
    bpy.context.view_layer.update(); return max((q.matrix_world @ Vector(v)).z for v in q.bound_box)


def outlined(name, font, q, edge, z, w, h, at=(0, 0), depth=.09, wide=.028, turn=0):
    a = num(name, font, ink(q), depth=depth, bevel=.025, at=(*at, z), w=w, h=h); b = num(name, font, c(edge, rough=.5, coat=.4), depth=depth * .7, bevel=.018, offset=wide, at=(*at, z - .012), w=w, h=h) if edge else None
    for k in (a, b):
        if k and turn: k.rotation_euler = (0, 0, turn)


def lay_on(name, o):
    """One large thing that carries the digit"""
    start(.05, samples=52); ground(o); w_ = of(name, o['on']) if isinstance(o['on'], tuple) else o['on']; q = put(thing('e:' + w_), (o.get('x', 0), o.get('y', 0), -.55), o.get('size', 1.5), (0, 0, o.get('turn', 0))); q.scale = (q.scale.x * o.get('wide', 1), q.scale.y, q.scale.z * o.get('flat', .5)); cs = o.get('ink', ('fffaf0',)); outlined(name, o.get('font', 'LilitaOne'), of(name, cs), o.get('edge'), top_of(q) - .02, *(v * 1.10 for v in o.get('box', (.62, .84))), at=o.get('at', (0, 0))); daylight(much=o.get('light', 250))


def lay_with(name, o):
    """The digit, and with each another large thing"""
    start(.05, samples=52); ground(o); C = o['ink']; place = o.get('place', 'top'); w_ = None if name == 'space' else of(name, o['with'])
    X = {'top': ((0, -.24), (1.02, 1.36), (0, .74, -.02), .66), 'under': ((0, .22), (1.02, 1.36), (0, -.80, .10), .66), 'corner': ((0, .06), (1.04, 1.62), (.24 if nr(name) % 2 else -.24, -.62, .30), .74), 'behind': ((0, -.28), (.86, 1.12), (0, .20, -.80), 1.26), 'left': ((.10, .10), (.96, 1.50), (-.34, -.70, .30), .62)}[place]
    if place == 'corner' and name == 'colon': X = ((0, .16), X[1], (0, -.80, .1), .62)
    outlined(name, o.get('font', 'LilitaOne'), of(name, C), o.get('edge'), -.05 if place != 'behind' else .10, *X[1], at=X[0], depth=.26 if place != 'behind' else .16, wide=.034)
    if w_: q = put(thing('e:' + w_), X[2], X[3] * o.get('size', 1), (0, 0, o.get('lean', .12) * (1 if nr(name) % 2 else -1) if place in ('corner', 'left') else 0)); q.scale = (q.scale.x, q.scale.y, q.scale.z * .7)
    daylight(much=o.get('light', 250))


# Three wide and five high: along its strokes a 4 of ten large things can't be told from a 1
GRID = {'0': '7 5 5 5 7', '1': '2 6 2 2 7', '2': '7 1 7 4 7', '3': '7 1 7 1 7', '4': '5 5 7 1 1', '5': '7 4 7 1 7', '6': '7 4 7 5 7', '7': '7 1 1 1 1', '8': '7 5 7 5 7', '9': '7 5 7 1 7'}


def in_grid(name, dx=.31, dy=.325):
    return [Vector(((c - 1) * dx, (2 - row) * dy, 0)) for row, bits in enumerate(GRID[name].split()) for c in range(3) if int(bits) >> (2 - c) & 1]


def lay_few(name, o):
    """The digit out of a few large things"""
    start(.05, samples=52); ground(o); r = random.Random(name + str(o['few'])); T_ = [thing('e:' + w) for w in (o['few'] if isinstance(o['few'], tuple) else (o['few'],))]
    for i, v in enumerate(in_grid(name) if o.get('grid') and name in GRID else in_row(name, o.get('gap', .285), o.get('w', .74), o.get('h', .80))): q = put(T_[(i * o.get('step', 1) + nr(name)) % len(T_)], (v.x, v.y, -.3 + i * .012), o.get('size', .33), (0, 0, r.gauss(0, o.get('sway', .15)))); q.scale = (q.scale.x, q.scale.y, q.scale.z * .7)
    daylight(much=o.get('light', 250))


def big(category, how, **pieces): face(category, **pieces)(how)


# ---- Pippa Lund, thinks a digit is only as good as what it's written on, Bergen ----
big('Food', lay_on, on_red_apple=dict(on='red_apple', size=1.48, y=.02, at=(0, -.12), box=(.72, .96), ink=('fff8e8',), edge='7c0c10', bg='140a1c', font='gorditas'), on_cheese=dict(on='cookie', size=1.36, box=(.74, .98), ink=('fff4d8',), edge='4c240c', bg=('48b8c8', 'a8e8e0'), font='chango'), on_cupcake=dict(on='cupcake', size=1.80, y=.08, at=(0, -.42), box=(.56, .72), ink=('ffffff',), edge='a02858', bg=('ffb8d8', 'fff0c8'), font='bubblegumsans'), on_watermelon=dict(on='watermelon', size=1.52, turn=.25, box=(.66, .92), ink=('fffff0',), edge='184818', bg=('0c5878', '38b8c0'), font='spicyrice'), on_honey=dict(on='honey_pot', size=1.60, at=(0, -.16), box=(.70, .84), ink=('5c2808',), edge='ffe8a0', bg='1c1008', font='chelaone'))
big('Everyday life', lay_on, on_backpack=dict(on='backpack', size=1.90, at=(0, -.30), box=(.62, .78), ink=('ffffff',), edge='581018', bg=('2858a8', '68c0e8'), font='RubikMonoOne'))
big('Feasts and special days', lay_on, on_balloon=dict(on='balloon', size=2.10, y=-.12, at=(0, .30), box=(.68, .88), ink=('ffffff',), edge='901020', bg=('58b0f0', 'c8ecff'), font='bubblegumsans'), on_heart=dict(on=('red_heart', 'blue_heart', 'green_heart', 'purple_heart', 'orange_heart', 'yellow_heart'), size=1.34, at=(0, .02), box=(.62, .80), ink=('ffffff',), edge='28081c', bg='120818', font='lobster'))
big('Sport', lay_on, on_ball=dict(on=('basketball', 'baseball', 'volleyball', 'tennis', 'soccer_ball', 'bowling'), size=1.30, box=(.62, .82), ink=('ffffff',), edge='10101c', bg=('107048', '48b860'), font='racingsansone'), on_jersey=dict(on='running_shirt', size=1.70, at=(0, -.12), box=(.66, .84), ink=('ffffff',), edge='102848', bg='0c1428', font='SquadaOne'))
big('Role playing', lay_on, on_shield=dict(on='shield', size=1.70, box=(.74, .98), ink=('ffd860',), edge='101838', bg='0a0c18', font='unifrakturcook', at=(0, .06)))
big('Space', lay_on, on_moon=dict(on='full_moon', size=1.30, box=(.74, .98), ink=('fff8d8',), edge='302840', bg='060818', font='audiowide'))
big('Travel', lay_on, on_suitcase=dict(on='luggage', size=1.90, at=(0, -.22), box=(.60, .84), ink=('ffffff',), edge='182040', bg=('f0a050', 'ffe0a0'), font='stardosstencil'))

# ---- Casper Odhiambo, never draws the same friend twice, Mombasa ----
big('Food', lay_with, big_fruit=dict(**{'with': ('red_apple', 'banana', 'cherries', 'strawberry', 'pineapple', 'watermelon', 'grapes', 'lemon', 'peach', 'kiwi_fruit', 'mango', 'pear')}, ink=('ff4858', 'ffd038', 'e02848', 'ff5070', 'f8b820', '38b858', 'a058d8', 'ffe050', 'ff9868', '88c838'), place='corner', bg='101a14', font='TitanOne'), big_kitchen=dict(**{'with': ('doughnut', 'french_fries', 'hamburger', 'pizza', 'hot_dog', 'taco', 'pretzel', 'cupcake', 'pancakes', 'popcorn', 'cookie')}, ink=('fff0d8',), edge='802010', place='corner', bg=('d83828', 'f88038'), font='Bungee'))
big('Animals', lay_with, farm_friends=dict(**{'with': ('cow_face', 'pig_face', 'chicken', 'horse_face', 'ewe', 'goat', 'duck', 'rabbit_face', 'mouse_face', 'rooster', 'dog_face', 'cat_face')}, ink=('fffaf0',), edge='5c2c10', place='top', bg=('58a838', 'a8d858', '78c8f0', 'b8e8ff'), font='holtwoodonesc'), dino_land=dict(**{'with': ('sauropod', 't-rex', 'dodo', 'sauropod', 'mammoth', 't-rex', 'crocodile', 'lizard', 'turtle', 'sauropod')}, ink=('ffb030', '78d050', 'ff7048', '48c8c0', 'd888f0'), place='corner', bg='10200c', font='chelaone'), sky_birds=dict(**{'with': ('parrot', 'flamingo', 'owl', 'eagle', 'swan', 'peacock', 'dove', 'penguin', 'duck', 'rooster', 'bird', 'turkey')}, ink=('fff8f0',), edge='204880', place='corner', bg=('ffb878', 'f88898', '7878d8'), font='tradewinds'), tiny_garden=dict(**{'with': ('lady_beetle', 'butterfly', 'honeybee', 'snail', 'bug', 'spider', 'ant', 'cricket', 'beetle', 'worm', 'fly')}, ink=('f8ffe0',), edge='205018', place='corner', size=1.1, bg=('287838', '90d048'), font='spicyrice'))
big('Travel', lay_with, big_traffic=dict(**{'with': ('automobile', 'locomotive', 'fire_engine', 'racing_car', 'tractor', 'bus', 'helicopter', 'sailboat', 'motor_scooter', 'airplane', 'taxi', 'delivery_truck')}, ink=('ffd028', 'ff6838', '40b8f0', '78d848', 'ff5080'), place='under', bg='14161e', font='RussoOne'), big_sights=dict(**{'with': ('ferris_wheel', 'statue_of_liberty', 'castle', 'tokyo_tower', 'moai', 'desert_island', 'japanese_castle', 'hot_springs', 'classical_building', 'roller_coaster', 'mount_fuji')}, ink=('ffffff',), edge='602080', place='corner', bg=('ff9060', 'c858a0', '5048b0'), font='limelight'))
big('Music scenes', lay_with, big_band=dict(**{'with': ('drum', 'guitar', 'saxophone', 'trumpet', 'violin', 'accordion', 'banjo', 'microphone', 'maracas', 'long_drum', 'flute')}, ink=('ff4890', '40d0f0', 'ffc030', 'a070ff', '60e088'), place='left', bg='120a20', font='righteous'))
big('Sport', lay_with, big_games=dict(**{'with': ('soccer_ball', 'boxing_glove', 'basketball', 'trophy', 'tennis', 'ice_skate', 'baseball', 'skateboard', 'bowling', 'american_football', 'volleyball')}, ink=('ffffff',), edge='103078', place='corner', bg=('1848c8', '30a0f0'), font='fugazone'))
big('Children', lay_with, toy_box=dict(**{'with': ('teddy_bear', 'yo-yo', 'nesting_dolls', 'kite', 'puzzle_piece', 'balloon', 'game_die', 'magic_wand', 'carousel_horse', 'crayon', 'piñata')}, ink=('ff5868', 'ffc828', '48c0f0', '70d050', 'b078f0'), place='corner', bg=('fff0c8', 'ffd0d8'), edge='ffffff', font='rammettoone'), monster_friends=dict(**{'with': ('alien_monster', 'ghost', 'ogre', 'goblin', 'robot', 'alien', 'jack-o-lantern', 'clown_face', 'skull', 'dragon_face', 'unicorn')}, ink=('70e850', 'b060ff', 'ff7028', '40d8d0', 'ff50a0'), place='top', bg='100c20', font='rubikbeastly'))
big('Winter festivities', lay_with, xmas_friends=dict(**{'with': ('santa_claus', 'christmas_tree', 'snowman', 'deer', 'bell', 'wrapped_gift', 'polar_bear', 'mrs_claus', 'penguin', 'candle', 'socks')}, ink=('fff8f0',), edge='a01020', place='corner', bg=('0c4830', '188050'), font='lobster'))
big('Horror', lay_with, night_guests=dict(**{'with': ('jack-o-lantern', 'bat', 'spider', 'ghost', 'skull', 'black_cat', 'coffin', 'bone', 'headstone', 'spider_web', 'crystal_ball', 'owl')}, ink=('ff8018',), edge='28083c', place='corner', bg=('180828', '582078', 'd05830'), font='creepster'))
big('Nature', lay_with, flower_show=dict(**{'with': ('sunflower', 'tulip', 'rose', 'hibiscus', 'cherry_blossom', 'hyacinth', 'lotus', 'blossom', 'bouquet', 'cactus', 'four_leaf_clover')}, ink=('fffaf4',), edge='903058', place='corner', bg=('ffc0d0', 'f8e0f8', 'b8e0f8'), font='yesevaone'))
big('Everyday life', lay_with, work_day=dict(**{'with': ('hammer', 'wrench', 'carpentry_saw', 'toolbox', 'screwdriver', 'ladder', 'bucket', 'gear', 'nut_and_bolt', 'paintbrush', 'flashlight')}, ink=('ffc818',), edge='181818', place='left', bg=('38424c', '788490'), font='SairaStencilOne'))

# ---- Umberto Greco, buys by the dozen and uses eleven, Bologna ----
big('Food', lay_few, big_strawberries=dict(few='strawberry', gap=.265, size=.34, bg='1c0a10'), big_lemons=dict(few=('lemon', 'lime', 'tangerine'), gap=.232, size=.31, bg=('0c6068', '38b0a8')))
big('Animals', lay_few, cat_gang=dict(grid=1, few=('cat_face', 'smiling_cat_with_heart-eyes', 'grinning_cat', 'kissing_cat', 'weary_cat'), gap=.27, size=.34, bg='101430', sway=.10), ladybird_big=dict(few='lady_beetle', gap=.265, size=.33, bg=('186028', '68b838'), sway=1.2), happy_faces=dict(grid=1, few=('panda', 'fox', 'koala', 'tiger_face', 'frog', 'rabbit_face', 'bear', 'monkey_face'), gap=.27, size=.34, bg=('f8c050', 'ffe8a0'), step=3))
big('Space', lay_few, big_planets=dict(grid=1, few=('ringed_planet', 'full_moon', 'globe_showing_europe-africa', 'sun', 'new_moon', 'globe_showing_americas'), gap=.236, size=.31, bg='05061a', step=1))
big('Feasts and special days', lay_few, heart_parade=dict(grid=1, few=('red_heart', 'orange_heart', 'yellow_heart', 'green_heart', 'blue_heart', 'purple_heart'), gap=.255, size=.31, bg='140818', sway=.2))
big('Nature', lay_few, big_mushrooms=dict(few=('mushroom', 'brown_mushroom'), gap=.27, size=.34, bg=('102c18', '487828')))
