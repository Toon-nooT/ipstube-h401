"""Shadows in front of a digit that gives light, and wreaths with a digit in the middle (see personas34.py and personas35.py)"""
from personas38 import *


def shade(q, m):
    """The same shape, all of one material"""
    for k in [q, *q.children_recursive]:
        if k.type == 'MESH':
            k.data = k.data.copy()
            for i in range(len(k.data.materials)): k.data.materials[i] = m
            if not k.data.materials: k.data.materials.append(m)
    return q


STUBBORN = {('limelight', '3'), ('londrinasolid', '7')}      # No width is right for these


def melt(name, font, q, much, wide, at, w, h):
    """The same, out of copies all around that are melted together"""
    m = see_through(q, much / 2); parts = [num(name, font, m, depth=.03, bevel=0, at=(at[0] + math.cos(t) * wide, at[1] + math.sin(t) * wide, at[2]), w=w, h=h) for t in (math.pi * k / 10 for k in range(20))]
    o = join(parts); k = o.modifiers.new('r', 'REMESH'); k.mode, k.voxel_size = 'VOXEL', .007


def halo(name, font, q, much, wide, at, w, h):
    """A digit this much wider. Blender sometimes fills in what isn't in it: then it covers more than it should, and another width is tried"""
    def covers(o): return sum(f.area for f in o.data.polygons)
    if (font, name) in STUBBORN: return melt(name, font, q, much, wide, at, w, h)
    m = see_through(q, much); a = num(name, font, m, depth=0, bevel=0, at=at, w=w, h=h)
    if not a: return
    ends, V = {}, a.data.vertices
    for f in a.data.polygons:
        for e in f.edge_keys: ends[e] = ends.get(e, 0) + 1
    round_it, plain = sum((V[i].co - V[j].co).length for (i, j), n in ends.items() if n == 1), covers(a); bpy.data.objects.remove(a); best = None
    for k in (1, .96, 1.05, .9, 1.12, .82, 1.2, .72, .6):
        b = num(name, font, m, depth=0, bevel=0, offset=wide * k, at=at, w=w, h=h); off = abs(covers(b) / (plain + round_it * wide * k) - 1)
        if best is None or off < best[0]:
            if best: bpy.data.objects.remove(best[1])
            best = (off, b)
        else: bpy.data.objects.remove(b)
        if off < .035: break


def lay_shadow(name, o):
    """The digit gives light, there is a little left of the evening, and what stands before that is black"""
    start(.0, samples=40); front(2.4); sky(tuple(zip((0, .20, .52, 1), o['sky']))); K = material(color=(.002, .002, .004), rough=1); r = random.Random(name + o['font']); w, h, y = 1.04, 1.40, .26; q = of(name, o['ink'])
    for R, m in ((.03, .10), (.07, .05), (.13, .022)): halo(name, o['font'], q, m, R * .6, (0, y, -.5 - R), w, h)
    num(name, o['font'], lamp(q, 1.0), depth=.02, bevel=0, at=(0, y, -.4), w=w, h=h)
    hill(.0, o.get('land', -.84), K, o.get('seed', 5) + nr(name) * .17, o.get('rough', .05))
    side = -1 if nr(name) % 2 else 1
    for w_, x, y_, s, *t in o['things']: a = stand(of(name, w_) if isinstance(w_, tuple) else w_, x * side, y_, .1, s, (t[0] if t else 0) * side); shade(a, K)
    if 'specks' in o:
        q_, n, s, glow = o['specks']
        for _ in range(n): ball((r.uniform(-.66, .66), r.uniform(-.7, 1.1), -.9), s * r.uniform(.6, 1.4), lamp(q_, glow), sub=2)


def lay_wreath(name, o):
    """A dozen large things in a ring, and the digit in the middle"""
    start(.05, samples=52); ground(o); r = random.Random(str(o['ring'])); n = o.get('n', 14); rx, ry = .485, .905; T_ = [thing('e:' + w) for w in o['ring']]
    P = [Vector((rx * math.cos(t), ry * math.sin(t), 0)) for t in (2 * math.pi * k / 400 for k in range(400))]; L_ = [0]
    for k in range(400): L_.append(L_[-1] + (P[(k + 1) % 400] - P[k]).length)
    if 'twig' in o: tube([Vector((v.x, v.y, -.62)) for v in P], .06, c(o['twig'], rough=.9), closed=True)
    for i in range(n):
        d = (i + .5) / n * L_[-1]; k = next(j for j in range(400) if L_[j + 1] >= d); v = P[k]; q = put(T_[i % len(T_)], (v.x, v.y, -.45 + (i % 2) * .10), o.get('size', .34) * r.uniform(.94, 1.06), (0, 0, r.gauss(0, .22))); q.scale = (q.scale.x, q.scale.y, q.scale.z * .6)
    outlined(name, o['font'], of(name, o['ink']), o.get('edge'), -.20, .66, 1.16, depth=.20, wide=.028); daylight(much=o.get('light', 240))


# ---- Edvard Moen, plays shadow theatre in a room above a bakery, Trondheim ----
big('Horror', lay_shadow,
    shadow_haunt=dict(ink=('ff8418',), sky=('b04808', '702c10', '1c0c1c', '06040c'), font='creepster', things=((('black_cat', 'castle', 'derelict_house'), .20, -.62, .60), ('headstone', -.40, -.78, .30, .1), ('bat', -.34, .72, .30, .2)), specks=('ffb060', 14, .007, 1.0)))
big('Animals', lay_shadow,
    shadow_safari=dict(ink=('ffa028', 'ff7830'), sky=('c04010', '7c2010', '200a14', '08040c'), font='bowlbyone', things=((('elephant', 'giraffe', 'camel', 'zebra', 'kangaroo'), .18, -.60, .62), ('deciduous_tree', -.42, -.56, .52))),
    shadow_dinos=dict(ink=('70f090', 'c8f060'), sky=('207848', '104838', '061a20', '02080c'), font='chelaone', things=((('sauropod', 't-rex'), .14, -.52, .78), ('palm_tree', -.42, -.58, .54))))
big('Travel', lay_shadow,
    shadow_harbour=dict(ink=('58d8ff',), sky=('1870a0', '104468', '061828', '02060e'), font='londrinasolid', rough=.02, land=-.80, things=((('sailboat', 'spouting_whale', 'ship'), .12, -.58, .66), ('anchor', -.44, -.74, .28, .3)), specks=('c0f0ff', 24, .006, 1.2)),
    shadow_kyoto=dict(ink=('ff7060',), sky=('a01838', '60102c', '1c081c', '06030c'), font='rammettoone', things=((('japanese_castle', 'shinto_shrine'), .16, -.58, .64), ('pine_decoration', -.42, -.68, .38), ('red_paper_lantern', -.46, .84, .30))),
    shadow_fair=dict(ink=('ff60c8', 'ffc040', '60d8ff'), sky=('90307c', '541c5c', '180c2c', '06040e'), font='rye', things=((('ferris_wheel', 'circus_tent', 'roller_coaster', 'carousel_horse'), .16, -.56, .68), ('balloon', -.42, .66, .30)), specks=('ffe0a0', 20, .008, 1.4)))
big('Children', lay_shadow,
    shadow_tales=dict(ink=('c078ff', '78a8ff'), sky=('5038a0', '302068', '100c28', '04040c'), font='hennypenny', things=((('castle', 'dragon', 'unicorn'), .16, -.58, .64), ('mushroom', -.42, -.74, .34), ('star', .44, .92, .20)), specks=('ffffff', 24, .007, 1.4)))
big('Music scenes', lay_shadow,
    shadow_jazz=dict(ink=('ffc850',), sky=('8c5010', '502c10', '180c10', '080408'), font='limelight', land=-.92, rough=.003, things=((('saxophone', 'violin', 'trumpet', 'guitar', 'microphone', 'drum'), .20, -.56, .66, -.15), ('cocktail_glass', -.42, -.74, .34))))

# ---- Rosalind Achterberg, binds a wreath for every door in her street, Bruges ----
big('Winter festivities', lay_wreath,
    wreath_noel=dict(ring=('evergreen_tree', 'red_apple', 'candle', 'bell', 'evergreen_tree', 'glowing_star', 'wrapped_gift'), twig='1c4824', ink=('ffe070',), edge='581018', bg='08060c', font='lobster'))
big('Nature', lay_wreath,
    wreath_meadow=dict(ring=('sunflower', 'blossom', 'hibiscus', 'cherry_blossom', 'tulip', 'white_flower', 'rose'), twig='28582c', ink=('fff4d0',), edge='38601c', bg='060c0a', font='yesevaone'),
    wreath_autumn=dict(ring=('maple_leaf', 'fallen_leaf', 'mushroom', 'chestnut', 'maple_leaf', 'hedgehog', 'fallen_leaf'), twig='4c2c14', ink=('ffb848',), edge='501c08', bg='0c0806', font='hennypenny'))
big('Food', lay_wreath,
    wreath_orchard=dict(ring=('red_apple', 'lemon', 'grapes', 'strawberry', 'tangerine', 'kiwi_fruit', 'cherries', 'pear', 'blueberries'), n=18, size=.29, twig='305820', ink=('d8f878',), edge='204010', bg='080c08', font='chango'),
    wreath_bakery=dict(ring=('doughnut', 'cupcake', 'cookie', 'croissant', 'pretzel', 'shortcake', 'lollipop'), ink=('ffb8d0',), edge='602040', bg='0c080a', font='sniglet'))
big('Animals', lay_wreath,
    wreath_reef=dict(ring=('tropical_fish', 'spiral_shell', 'coral', 'blowfish', 'crab', 'octopus', 'turtle'), ink=('90f0ff',), edge='084058', bg='020a14', font='gorditas'))
big('Space', lay_wreath,
    wreath_orbit=dict(ring=('ringed_planet', 'full_moon', 'rocket', 'globe_showing_americas', 'comet', 'sun', 'flying_saucer'), ink=('e8ecff',), edge='383080', bg='04040c', font='audiowide'))
big('Feasts and special days', lay_wreath,
    wreath_valentine=dict(ring=('red_heart', 'rose', 'pink_heart', 'love_letter', 'red_heart', 'two_hearts', 'heart_with_arrow'), ink=('ffffff',), edge='901838', bg='0c0408', font='oleoscript'))
