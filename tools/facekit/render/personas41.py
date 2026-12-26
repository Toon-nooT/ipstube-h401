"""Digits that look back at you, with something on their heads, and digits that come out of something (see personas34.py)"""
from personas40 import *


def lay_look(name, o):
    """A digit with big eyes stuck on, and a hat"""
    start(.05, samples=56); ground(o); wear = of(name, o['wear']); sign = name not in '0123456789'; y, h = (-.30, 1.34) if not sign else (-.36, 1.10)
    q = of(name, o['ink']); a = num(name, o['font'], shiny(q, .22, .10), depth=.30, bevel=.04, at=(0, y, -.10), w=1.02, h=h); num(name, o['font'], c(o['edge'], rough=.5, coat=.4), depth=.20, bevel=.018, offset=.032, at=(0, y, -.115), w=1.02, h=h)
    if not a: daylight(much=o.get('light', 230)); return
    V = [v.co for v in a.data.vertices]; top = max(v.y for v in V); X = [v.x for v in V if v.y > top - .10]; mid = max(-.24, min(.24, (min(X) + max(X)) / 2)); r = random.Random(name + o['font'])
    if name != 'colon' and not sign:
        look = ((-.35, .1), (.35, -.1), (0, -.4), (.3, .35), (-.3, -.3))[nr(name) % 5]
        for s, R in ((-1, .165), (1, .145)):
            x, e = mid + s * .155, y + top - .30; ball((x, e, .22), R, shiny('ffffff', .12, .12), (1, 1, .55), 5); ball((x + look[0] * R * .8, e + look[1] * R * .8, .22 + R * .42), R * .52, shiny('0a0a12', .08, 0), (1, 1, .45), 4); ball((x + look[0] * R * .8 - R * .16, e + look[1] * R * .8 + R * .20, .22 + R * .62), R * .13, lamp('ffffff', 1.4), sub=3)
    w, up, size = wear if isinstance(wear, tuple) else (wear, .16, .62)
    p = put(thing('e:' + w), (mid, y + top + up, .06), size * (.8 if sign else 1), (0, 0, r.gauss(0, .10))); p.scale = (p.scale.x, p.scale.y, p.scale.z * .7); daylight(much=o.get('light', 230))


def lay_out(name, o):
    """The digit comes out of something large that stands before it"""
    start(.05, samples=52); ground(o); w = of(name, o['of']); r = random.Random(name + w)
    q = put(thing('e:' + w), (0, 0, .16), o.get('size', 1.10)); q.scale = (q.scale.x, q.scale.y, q.scale.z * .6); bpy.context.view_layer.update()
    B = [q.matrix_world @ Vector(v) for v in q.bound_box]; low, high = min(v.y for v in B), max(v.y for v in B); q.location.y += -1.04 - low; rim = high - 1.04 - low; foot = rim - o.get('deep', .26)
    if len(name) > 1: foot = rim - o.get('froth', 0) + .06      # All of a colon has to be seen
    h = 1.02 - foot
    outlined(name, o['font'], of(name, o['ink']), o.get('edge'), -.40, 1.02, min(h, 1.60), at=(0, foot + min(h, 1.60) / 2), depth=.26, wide=.032, turn=r.gauss(0, .03))
    if 'specks' in o:
        k_, n, s, glow = o['specks']
        for _ in range(n): x = r.uniform(-.56, .56); ball((x, rim - o.get('froth', 0) + abs(r.gauss(0, .13 if 'froth' in o else .24)) - .02, r.uniform(.0, .3)), s * r.uniform(.5, 1.5), shiny(k_, .08, glow), sub=3)
    daylight(much=o.get('light', 240))


# ---- Hortense Mirabeau, has a hat shop where nobody takes themselves seriously, Lyon ----
big('Comics and funny', lay_look,
    gents_club=dict(wear=(('top_hat', .22, .66), ('womans_hat', .12, .72), ('graduation_cap', .14, .72), ('billed_cap', .12, .66)), ink=('ff7a48', '58c8f0', 'ffd040'), edge='1c1420', bg='0c0a12', font='chango'),
    royal_family=dict(wear=(('crown', .16, .62),), ink=('8848e0', 'd83868', '3878e8', '30b078'), edge='181030', bg='0a0814', font='rammettoone'),
    work_crew=dict(wear=(('rescue_workers_helmet', .13, .70), ('military_helmet', .12, .70), ('billed_cap', .12, .66)), ink=('ffb828',), edge='402008', bg='0c0a0a', font='passionone'))
big('Winter festivities', lay_look,
    winter_mates=dict(wear=(('christmas_tree', .32, .58), ('wrapped_gift', .20, .46), ('bell', .20, .44), ('glowing_star', .20, .46), ('snowflake', .20, .46)), ink=('e83848', '38b060', '78c0ff'), edge='101c30', bg='080c1a', font='bubblegumsans'))
big('Animals', lay_look,
    bird_heads=dict(wear=(('hatching_chick', .20, .50), ('owl', .22, .48), ('parrot', .24, .54), ('penguin', .22, .50), ('duck', .20, .50), ('dove', .18, .52)), ink=('58d090', 'ffb040', '70b8ff'), edge='102018', bg='080e0c', font='baloo2'))
big('Food', lay_look,
    fruit_heads=dict(wear=(('pineapple', .30, .60), ('strawberry', .20, .46), ('cherries', .20, .48), ('watermelon', .16, .56), ('banana', .20, .56), ('grapes', .22, .50)), ink=('ff6888', 'a0e050', 'ffd850'), edge='301020', bg='0e080c', font='sniglet'))

# ---- Oskar Lindgren, empties houses and finds a number in everything, Malmo ----
big('Everyday life', lay_out,
    bath_time_big=dict(of=('bathtub',), size=1.16, deep=.66, froth=.44, ink=('ff90c0', '70d0ff', 'ffe060'), edge='203048', bg='081018', font='baloo2', specks=('e8f8ff', 26, .050, .05)),
    in_the_bag=dict(of=('backpack', 'handbag', 'shopping_bags', 'luggage', 'clutch_bag'), size=.98, ink=('ffc850',), edge='402010', bg='0c0a10', font='chelaone'),
    shopping_trip=dict(of=('shopping_cart', 'basket'), size=1.10, deep=.40, ink=('ff6848', '60c870', 'ffd048'), edge='201820', bg='0a0a12', font='chango'))
big('Food', lay_out,
    movie_snack=dict(of=('popcorn', 'french_fries', 'takeout_box'), size=.98, deep=.40, ink=('ffe060',), edge='601010', bg='100808', font='chango'),
    coffee_break=dict(of=('hot_beverage', 'teacup_without_handle', 'beer_mug', 'bubble_tea', 'teapot'), size=.96, ink=('f0d0a0',), edge='4c2810', bg='0c0806', font='lobster'),
    soup_kitchen=dict(of=('pot_of_food', 'steaming_bowl', 'bowl_with_spoon', 'green_salad', 'cooking'), size=1.10, ink=('ff8848',), edge='4c1808', bg='0c0a08', font='bubblegumsans'))
big('Horror', lay_out,
    out_of_grave=dict(of=('coffin', 'headstone', 'jack-o-lantern', 'crystal_ball'), size=.98, ink=('a0ff58',), edge='183008', bg='08060c', font='creepster'))
big('Children', lay_out,
    surprise_box=dict(of=('wrapped_gift', 'top_hat', 'nest_with_eggs', 'package'), size=1.0, ink=('ff70a0', '60d8f8', 'ffe058', 'a0e860'), edge='281840', bg='0c0a14', font='galindo', specks=('ffe080', 16, .030, .5)))
