"""The other ways of personas48 and 49 again, elsewhere, and three more: on a shirt, on sticky notes, in lit windows"""
from personas49 import *


def lay_shirt(name, o):
    """The back of a shirt on a hook, another team for each digit"""
    start(.05, samples=56); front(2.4); rect(0, 0, 9, 9, -.5, bump(c(o['wall'], rough=.95), 40, .2, 4, .006)); a, b = of(name, o['teams']); S = [(-.30, .86), (-.62, .70), (-.66, .22), (-.50, .20), (-.47, .42), (-.47, -.98), (.47, -.98), (.47, .42), (.50, .20), (.66, .22), (.62, .70), (.30, .86), (.18, .80), (.0, .765), (-.18, .80)]
    m, t = bump(c(a, rough=.85), 160, .15, 3, .003), c(b, rough=.8); q = mesh('shirt', [(x, y, -.2) for x, y in S], [tuple(range(len(S) - 1, -1, -1))], m); k = q.modifiers.new('s', 'SOLIDIFY'); k.thickness, k.offset = .10, 0; k = q.modifiers.new('b', 'BEVEL'); k.width, k.segments = .035, 4
    tube([Vector(p) for p in ((-.30, .85, -.13), (-.17, .79, -.13), (0, .755, -.13), (.17, .79, -.13), (.30, .85, -.13))], .022, t)
    for e in (-1, 1): rect(e * .575, .235, .16, .045, -.135, t, .02, e * .06); rect(e * .435, -.36, .028, 1.16, -.14, t, .012)
    rect(0, -.93, .90, .045, -.14, t, .015); num(name, o['font'], t, w=.70, h=1.0, at=(0, -.16, -.145), depth=.012, bevel=.004); disc(0, 1.02, .05, -.30, c('b8a070', rough=.3), .1); tube([Vector((0, 1.02, -.2)), Vector((0, .90, -.2))], .010, c('484850')); tube([Vector((-.34, .84, -.2)), Vector((0, .92, -.2)), Vector((.34, .84, -.2))], .014, c('c89058')); daylight(much=290)


DOTS = {'0': '01110 10001 10001 10001 10001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110', '2': '01110 10001 00001 00110 01000 10000 11111', '3': '11110 00001 00001 01110 00001 00001 11110', '4': '10001 10001 10001 11111 00001 00001 00001', '5': '11111 10000 11110 00001 00001 10001 01110',
        '6': '01110 10000 10000 11110 10001 10001 01110', '7': '11111 00001 00010 00010 00100 00100 00100', '8': '01110 10001 10001 01110 10001 10001 01110', '9': '01110 10001 10001 01111 00001 00001 01110', 'colon': '00000 01100 01100 00000 01100 01100 00000', 'am': '010 101 111 101 000 101 111 101 101', 'pm': '110 101 110 100 000 101 111 101 101'}


def lay_notes(name, o):
    """Sticky notes on an office window"""
    start(.05, samples=56); front(2.4); C = o['behind']; sky(tuple((k / (len(C) - 1), q) for k, q in enumerate(C))); r = random.Random(name + 'notes')
    for k in range(9): x, h = -.7 + k * .17 + r.uniform(-.03, .03), r.uniform(.3, .9); rect(x, -1.2 + h / 2, .16, h, -1.0, lamp(r.choice(o['town']), 1), .01)
    B = DOTS.get(name, '').split(); W = .218 if len(B) < 8 else .20
    for j, row in enumerate(B):
        for i, on in enumerate(row):
            if on == '1': q = rect((i - (len(row) - 1) / 2 + (.5 if name == 'colon' else 0)) * W * 1.04, .10 + ((len(B) - 1) / 2 - j) * W * 1.07, W * .96, W * .96, r.uniform(-.02, .03), c(r.choice(o['inks']), rough=.9), .006, r.gauss(0, .05)); q.rotation_euler.x = r.uniform(-.22, -.05)
    for e in (-1, 1): rect(e * .70, 0, .07, 3, .05, c('e8e8ec', rough=.4), .1)
    daylight(much=280)


def lay_windows(name, o):
    """A tower at dusk, and just those lamps are on"""
    start(.05, samples=48); front(2.4); r = random.Random(name + o['wall']); rect(0, 0, 9, 9, -.3, bump(c(o['wall'], rough=.9), 30, .3, 4, .006)); t = opening(name, where(name, o['font'], w=1.10, h=1.90)); W, H = .100, .112; fr, off = c(o['frame'], rough=.7), c(o['off'], rough=.15, coat=1)
    for j in range(-10, 11):
        rect(0, (j - .5) * H, 3, .010, -.24, fr, .06)
        for i in range(-6, 7):
            x, y = i * W * 1.04, j * H; on = sum(t(x + a * W * .28, y + b * H * .28) for a in (-1, 0, 1) for b in (-1, 0, 1)) >= 5; rect(x, y, W * .80, H * .74, -.27, fr, .02); rect(x, y, W * .66, H * .62, -.255, lamp(r.choice(o['lit']), r.uniform(1.0, 1.5)) if on else off, .01)
            if on and r.random() < .14: s = r.uniform(.050, .066); q = put(thing('e:' + r.choice(o['who'])), (x, y - H * .31 + s * .5, -.235), s); q.scale = (q.scale.x, q.scale.y, q.scale.z * .1); shade_all(q, c('38180c'))
            elif r.random() < .10: rect(x, y - H * .30, W * .8, .02, -.20, c(r.choice(('d85848', '58a868', 'e8b850')), rough=.8), .05)
    light('AREA', (-2, 2, 4), (0, 0, 0), 120, hexcolor(o['sky']), 3, 3); surroundings('ffffff a0a8d8 584878', .45, 2)


TEAMS = (('d82030', 'ffffff'), ('1848b0', 'f8d020'), ('f8d020', '187838'), ('ffffff', 'c01838'), ('101418', 'f07818'), ('188858', 'ffffff'), ('60b0e8', '182860'), ('f07818', '101418'), ('782080', 'f8e8c0'), ('801828', '88d0f0'))
big('Sport', lay_shirt, team_shirts=dict(wall='d8dce0', teams=TEAMS, font='SairaStencilOne'))
big('Everyday life', lay_notes, sticky_notes=dict(behind=('d8e8f0', 'b0d0e8', '80b0e0'), town=('98b0c8', '88a0bc', 'a8bcd0'), inks=('f8e040', 'f88098', '68d0a0', 'f8a040', '70c0f0')))
big('Travel', lay_windows,
    lit_windows=dict(font='LilitaOne', wall='c05840', frame='f0d8c0', off='283048', lit=('ffd070', 'ffc050', 'ffe0a0'), who=('cat', 'potted_plant', 'guitar', 'dog', 'teapot', 'bust_in_silhouette'), sky='c0a8ff'),
    lit_hotel=dict(font='LilitaOne', wall='40889c', frame='d8f0f0', off='182c48', lit=('ffb870', 'ff9880', 'ffd890'), who=('bust_in_silhouette', 'potted_plant', 'cat', 'busts_in_silhouette'), sky='b0c0ff'))
# ---- Again, elsewhere ----
big('Travel', lay_dusk, dusk_camp=dict(sky=('ffd890', 'f0a088', '8878b8', '384888'), hills=((-.05, '8c80b8', .24), (-.36, '5c5898', .20)), font='chango', on=('owl', 'eagle', 'cat'), near=(('evergreen_tree', .52, -.66, .40), ('tent', -.44, -.72, .32)), trees=('evergreen_tree', 7, -.42, '4c4888'), sun=(.2, .30, .20, 'fff4d8'), flock=3))
big('Winter festivities', lay_dusk, dusk_sleigh=dict(sky=('f8e0e8', 'b8c8f0', '6888d0', '284090'), hills=((-.20, 'c8d8f4', .18), (-.50, '98b0e0', .14)), font='LilitaOne', on=('deer', 'snowman', 'owl'), near=(('christmas_tree', .46, -.60, .52), ('house', -.44, -.70, .34)), trees=('evergreen_tree', 6, -.44, '88a0d8'), sun=(.22, .52, .20, 'ffffff')))
big('Animals', lay_dusk, dusk_dinosaurs=dict(sky=('ffe070', 'f8a848', 'd86050', '683058'), hills=((.10, 'e08850', .34), (-.34, 'a84c48', .16)), font='rammettoone', on=('sauropod', 't-rex', 'eagle'), near=(('palm_tree', .48, -.62, .54),), sun=(.1, .36, .30, 'fff8d0'), wave=2.2, size=.34))
big('Art movements', lay_cast,
    cast_toys=dict(wall='70b8d8', table='e8dcc8', font='LilitaOne', heap=('teddy_bear', 'rocket', 'yo-yo', 'game_die', 'locomotive', 'automobile', 'soccer_ball', 'crayon', 'kite')),
    cast_kitchen=dict(wall='e89080', table='f0e8d8', font='galindo', heap=('teapot', 'cooking', 'garlic', 'tomato', 'bread', 'cheese_wedge', 'bottle_with_popping_cork', 'eggplant', 'carrot', 'jar')))
big('Typography', lay_word, spelled_soft=dict(font='chango', inks=(('f8d8e0', 'd83868', '702850'), ('d0ecd8', '207858', 'e87038'), ('fff0c0', 'e86830', '903020'), ('d0e4f8', '2858b0', 'e04870'), ('e4d8f8', '6838a8', 'e87828'))))
big('Everyday life', lay_square, market_square=dict(floor='a85c40', joint='8c4830', font='baloo2', r=.074, inks=('fff8e8', 'f8e0a0', 'f0f4f8', 'f8d0b8')))
big('Winter festivities', lay_gap, holly_gap=dict(font='fredoka', behind=('fff4d0', 'ffe0a0', 'ffd080'), inks=('1c6030', '287838', '14482c', '389048'), what=('red_circle', 'glowing_star', 'bell', 'red_circle')))
