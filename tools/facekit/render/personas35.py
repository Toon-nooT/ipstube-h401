"""Whole little worlds, with the digit standing in them (see personas34.py)"""
from personas34 import *


def hill(z, height, m, seed=1, rough=.10, low=-1.6, wave=1.6):
    """Land from one side to the other, to stand something behind or before"""
    P = [(-1.2 + 2.4 * k / 60, height + noise.noise((k / 60 * wave * 2, seed * 3.7, 0)) * rough * 2 + noise.noise((k / 60 * wave * 6, seed * 9.1, 1)) * rough * .5) for k in range(61)]; return sheet(P + [(1.2, low), (-1.2, low)][:2], z, m, .10, .02)


def stand(word, x, y, z, size, turn=0, flat=.6): q = put(thing('e:' + word), (x, y, z), size, (0, 0, turn)); q.scale = (q.scale.x, q.scale.y, q.scale.z * flat); return q


def puff(x, y, z, s, m, r, n=7):
    for k in range(n): ball((x + (k - (n - 1) / 2) * s * .42, y + r.uniform(-.10, .16) * s + (.18 * s if 1 < k < n - 2 else 0), z + r.uniform(-.05, .05) * s), s * r.uniform(.30, .44), m, (1, .9, .6), 4)


def digit_in(name, o, z=-.45, w=1.0, h=1.44, y=.06, depth=.26):
    outlined(name, o.get('font', 'LilitaOne'), of(name, o['ink']), o.get('edge'), z, w, h, at=(0, y), depth=depth, wide=.034)


def lay_world(name, o):
    start(.05, samples=56); ground(o); r = random.Random(str(o['ink']) + name); digit_in(name, o, y=o.get('y', .08), h=o.get('h', 1.44), w=o.get('w', 1.0)); F = c
    for k, (height, q, z, seed, rough) in enumerate(o.get('hills', ())): hill(z, height, bump(F(q, rough=.9), 30, .3, 4, .01), seed + nr(name) * .13, rough)
    if 'clouds' in o:
        for x, y, z, s in o['clouds']: puff(x + r.gauss(0, .05), y + r.gauss(0, .03), z, s, F(o.get('cloud', 'ffffff'), rough=.9), r)
    for w, x, y, z, s, *t in o.get('things', ()):
        w_ = of(name, w) if isinstance(w, tuple) else w; side = -1 if o.get('swap', True) and nr(name) % 2 else 1; stand(w_, x * side, y, z, s, (t[0] if t else 0) * side)
    if 'specks' in o:
        q, n, s, glow = o['specks']
        for _ in range(n): x, y = r.uniform(-.7, .7), r.uniform(o.get('from', -1.2), 1.2); ball((x, y, r.uniform(-1.1, .5)), s * r.uniform(.6, 1.3), lamp(q, glow) if glow else F(q, rough=.6), sub=2)
    daylight(*o.get('sun', ('fff4e0', 'c0d8ff')), much=o.get('light', 250))


NIGHT = ('8090ff', '4060c0')

# ---- Matilde Bruun, builds them on her kitchen table with the lamp low, Odense ----
big('Winter festivities', lay_world,
    snowy_village=dict(ink=('fff0d0',), edge='802818', font='ribeye', bg=('2848a0', '101848', '080c28'), hills=((-.62, 'dce8ff', -.10, 1, .06), (-.86, 'f4f8ff', .10, 2, .05)), things=(('house', .36, -.60, .0, .46), ('evergreen_tree', -.38, -.58, .02, .52), ('snowman', -.05, -.92, .22, .42)), specks=('ffffff', 60, .012, 0), sun=NIGHT, light=300),
    ice_world=dict(ink=('f0faff',), edge='184890', font='lemon', bg=('80d8f8', '3888d8', '1c4098'), hills=((-.60, 'b8e8ff', -.10, 3, .10), (-.90, 'e8f8ff', .12, 4, .04)), things=((('penguin', 'polar_bear', 'seal', 'whale', 'otter'), .28, -.72, .20, .62), ('ice', -.42, -.66, .05, .34)), specks=('ffffff', 40, .012, 0)))
big('Nature', lay_world,
    farm_morning=dict(ink=('fffaf0',), edge='a04818', font='holtwoodonesc', bg=('ffe0a0', '90d8f8', '58b0f0'), hills=((-.50, '88c840', -.12, 5, .10), (-.80, '58a830', .10, 6, .06)), clouds=((-.40, .92, -.9, .34), (.45, 1.02, .0, .26)), things=((('cow', 'rooster', 'pig', 'horse', 'ewe', 'duck'), .30, -.70, .20, .58), ('tractor', -.40, -.52, -.02, .40))),
    desert_day=dict(ink=('fff0c8',), edge='803010', font='rye', bg=('ffd890', 'ff9858', 'e85860'), hills=((-.52, 'e8a050', -.12, 7, .16), (-.84, 'f8c070', .10, 8, .08)), things=(('cactus', .40, -.52, .06, .66), (('camel', 'lizard', 'scorpion', 'snake'), -.28, -.86, .24, .50), ('sun', -.44, .92, -.8, .40))),
    autumn_wood=dict(ink=('fff4d8',), edge='581c08', font='chelaone', bg=('f8b048', 'e07030', '883020'), hills=((-.60, 'a85020', -.10, 9, .10), (-.90, 'c87028', .10, 10, .06)), things=((('fox', 'hedgehog', 'owl', 'raccoon', 'deer', 'bear', 'chipmunk'), .30, -.70, .22, .58), ('brown_mushroom', -.42, -.80, .22, .32), ('maple_leaf', -.42, .90, .05, .30, .4), ('fallen_leaf', .46, .62, .05, .28, -.5))),
    mountain_lake=dict(ink=('ffffff',), edge='204868', font='Anton', bg=('f8d0b0', '88b8e8', '3868b8'), hills=((-.18, '6880a8', -.95, 11, .42), (-.46, '486898', -.80, 12, .20), (-.70, '3890b8', .05, 13, .015)), things=(('evergreen_tree', .46, -.44, .02, .50), ('evergreen_tree', .30, -.52, .06, .40), ('canoe', -.22, -.86, .20, .56))),
    volcano_isle=dict(ink=('ffe070',), edge='701008', font='hanaleifill', bg=('ff7030', '902040', '301038'), hills=((-.66, '183c50', .0, 14, .03), (-.90, '1c5870', .14, 15, .03)), things=(('volcano', .36, -.56, .06, .58), (('t-rex', 'sauropod', 'turtle', 'crab'), -.28, -.84, .28, .52)), specks=('ffb040', 24, .012, 2.0)))
big('Travel', lay_world,
    balloon_morning=dict(ink=('ffffff',), edge='c03868', font='bubblegumsans', bg=('ffd8b0', 'ff9ca8', '8890e0'), h=1.36, clouds=((-.30, -.96, .22, .62), (.40, -1.04, .30, .56), (-.48, .30, -.9, .40), (.50, .72, -.9, .36)), cloud='fff4f0', things=((('airplane', 'parachute', 'balloon', 'kite', 'helicopter', 'flying_saucer', 'dove'), .34, .80, .10, .56),)),
    beach_holiday=dict(ink=('ff5060', 'ffa020', '18a8b8'), edge='ffffff', font='knewave', bg=('58d0e8', '38b0e8', '1c88d8'), hills=((-.54, '30b8d0', -.30, 16, .02), (-.70, 'f0d090', .04, 17, .06)), things=(('palm_tree', .50, -.34, .10, .80), (('crab', 'beach_with_umbrella', 'coconut', 'tropical_fish', 'turtle', 'ice_cream'), -.30, -.84, .24, .46))),
    night_city=dict(ink=('ffe050', 'ff60b0', '50e0ff'), edge='180830', font='Bungee', bg=('d84890', '482080', '0c0c30'), things=(('cityscape_at_dusk', .0, -1.02, .06, 1.06), (('taxi', 'bus', 'motor_scooter', 'automobile', 'bicycle'), .26, -.98, .34, .44)), specks=('ffffff', 30, .008, 1.2), h=1.34, y=.28, **{'from': .3}),
    harbour_day=dict(ink=('fff8e8',), edge='982018', font='AbrilFatface', bg=('f8e0b8', '88d0f0', '3898d8'), hills=((-.56, '2888b0', -.06, 18, .025), (-.82, '1c6c98', .14, 19, .025)), clouds=((.42, .98, -.9, .34),), things=((('sailboat', 'ferry', 'motor_boat', 'passenger_ship', 'canoe'), .22, -.62, .06, .66), ('anchor', -.42, -.88, .28, .36))))
big('Children', lay_world,
    candy_land=dict(ink=('ffffff',), edge='d03078', font='modak', bg=('ffb0d8', 'd8a8ff', '98d8ff'), hills=((-.58, 'ff90c0', -.10, 20, .12), (-.86, '98e8d0', .10, 21, .07)), clouds=((-.42, .90, -.9, .36),), cloud='fff0fa', things=(('lollipop', .40, -.46, .06, .70), (('candy', 'cupcake', 'doughnut', 'soft_ice_cream', 'cookie', 'shaved_ice'), -.30, -.80, .24, .46))),
    fairy_castle=dict(ink=('ffe068',), edge='582080', font='mysteryquest', bg=('ffc0e0', 'a890f0', '4848b8'), hills=((-.60, '78c868', -.10, 22, .10), (-.88, '58a858', .10, 23, .06)), things=(('castle', .30, -.46, .04, .74), (('unicorn', 'dragon', 'princess', 'crown', 'frog', 'magic_wand'), -.30, -.84, .26, .52)), specks=('fff8c0', 26, .010, 1.6)),
    circus_day=dict(ink=('ffffff',), edge='b01828', font='sancreek', bg=('ffe890', 'f8b040', 'e06028'), hills=((-.80, 'd89850', .06, 24, .03),), things=(('circus_tent', .28, -.52, .04, .78), (('lion', 'elephant', 'clown_face', 'monkey', 'tiger', 'horse'), -.30, -.84, .26, .52))))
big('Horror', lay_world,
    haunted_hill=dict(ink=('ff9020',), edge='200838', font='metalmania', bg=('e87038', '682868', '140c30'), hills=((-.56, '281848', -.10, 25, .16), (-.86, '180c30', .10, 26, .10)), things=(('derelict_house', .34, -.44, .04, .62), (('jack-o-lantern', 'ghost', 'black_cat', 'headstone', 'bat', 'spider'), -.30, -.80, .26, .46), ('full_moon', -.38, .84, -.8, .46)), sun=('ffc090', '8060ff'), light=280))
big('Space', lay_world,
    red_planet=dict(ink=('f8f8ff',), edge='602018', font='audiowide', bg=('f09868', 'a04848', '281430'), hills=((-.54, 'b05030', -.10, 27, .14), (-.84, 'd87848', .10, 28, .07)), things=((('robot', 'astronaut', 'satellite', 'flying_saucer', 'alien'), .30, -.70, .24, .60), ('ringed_planet', -.36, .86, -.7, .46, .3)), specks=('ffffff', 30, .009, 1.4), **{'from': .4}))
big('Role playing', lay_world,
    dragon_cave=dict(ink=('ffd050',), edge='401008', font='unifrakturcook', bg=('ff8028', '601818', '100810'), hills=((-.60, '482028', -.08, 29, .14), (-.88, 'e0a020', .12, 30, .10)), things=(('dragon', .26, -.70, .10, .72), (('gem_stone', 'crown', 'crossed_swords', 'old_key', 'money_bag', 'coin'), -.36, -.88, .32, .38)), sun=('ffb060', 'ff5030'), light=260))
big('Food', lay_world,
    pizza_night_big=dict(ink=('fff4d8',), edge='901810', font='lobster', bg=('781818', '381010'), things=(('pizza', .22, -.62, .10, .84, .3), (('wine_glass', 'olive', 'mushroom', 'tomato', 'cheese_wedge', 'hot_pepper', 'garlic'), -.36, -.80, .32, .46)), h=1.40, y=.20))
