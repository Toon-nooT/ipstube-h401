"""More real things in numbers (see personas54.py): containers, pencils, spools of thread, bottles, fruit, stamps, tulips"""
from personas54 import *


def cells(name, N):
    """The digit as rows of dots, with as many empty rows above as below"""
    B = DOTS.get(name, '').split(); up = (N - len(B)) // 2; return [''] * up + B + [''] * (N - len(B) - up)
def lit(B, j, x, wide=1.24, colon=False):
    row = B[j] if 0 <= j < len(B) else ''
    if len(row) < 2: return False
    w = wide / max(len(row), 3); i = int((x + w * len(row) / 2 - (w / 2 if colon else 0)) // w); return 0 <= i < len(row) and row[i] == '1'


def lay_port(name, o):
    """Containers on the quay, stacked by somebody with a sense of humour"""
    start(.05, samples=56); front(2.4); r = random.Random(name + 'port'); N = 18; B = cells(name, 9); H = 2.40 / N; rect(0, 0, 9, 9, -.40, c('2c3440', rough=.9))
    for j in range(N):
        y = 1.20 - (j + .5) * H; x = -.76 + r.uniform(-.10, 0)
        while x < .72:
            w = r.choice((.124, .248)); on = lit(B, j // 2, x + w / 2, colon=name == 'colon')
            if w > .2 and lit(B, j // 2, x + .06, colon=name == 'colon') != lit(B, j // 2, x + .19, colon=name == 'colon'): w = .124; on = lit(B, j // 2, x + w / 2, colon=name == 'colon')
            q = pick(r, o, on); m = c(q, rough=.55, coat=.1); z = r.uniform(-.05, .02); rect(x + w / 2, y, w * .965, H * .93, z - .012, m, .20, bevel=.003)
            for k in range(int(w / .0135)): rect(x + .010 + k * .0135, y, .0062, H * .80, z, m, .012)
            if r.random() < .35: rect(x + w * r.choice((.3, .7)), y + H * .14, w * .30, H * .24, z + .004, c(r.choice(('f8f4ec', 'f8f4ec', tint(q, .6))), rough=.6), .004)
            x += w
    light('AREA', (-1.6, 2.2, 3.6), (0, 0, 0), 190, hexcolor('fff0d8'), 1.4, 1.4); surroundings('ffffff c8d8f0 8090a8', .8, 2)


def lay_pencils(name, o):
    """New pencils from their end, hundreds of them"""
    start(.05, samples=56); r = random.Random(name + 'pencils'); rect(0, 0, 9, 9, -.45, c('181410', rough=1)); t = shape_of(name, o); W = .078; wood = bump(c('e8c08c', rough=.8), 90, .2, 3, .003)
    for j in range(-19, 20):
        for i in range(-11, 12):
            x, y = (i + (j % 2) * .5) * W, j * W * .866
            if abs(x) > .74 or abs(y) > 1.28: continue
            q = pick(r, o, t(x, y)); m = c(q, rough=.3, coat=.8); z = r.uniform(-.09, .03); a = math.pi / 6; R = W * .555; ring = lambda s, zz: [(x + R * s * math.cos(a + math.tau * k / 6), y + R * s * math.sin(a + math.tau * k / 6), z + zz) for k in range(6)]
            mesh('pencil', ring(1, -.30) + ring(1, 0), [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)], m); mesh('wood', ring(1, 0) + ring(.86, .012), [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)], m); mesh('end', ring(.86, .012), [tuple(range(6))], m); disc(x, y, R * .40, z + .0135, wood, .002, 20); disc(x, y, R * .22, z + .0155, c('282420', rough=.6), .002, 14)
    daylight(much=330)


def lay_spools(name, o):
    """Thread on a tailor's wall"""
    start(.05, samples=56); front(2.4); r = random.Random(name + 'thread'); N = 9; B = cells(name, N); H = 2.36 / N; rect(0, 0, 9, 9, -.32, bump(c(o['wall'], rough=.8), 14, .2, 4, .003, (9, 1, 1))); W = 1.24 / 15; up = Matrix.Rotation(math.pi / 2, 4, 'X'); cap = c('e8c898', rough=.7)
    for j in range(N):
        y = 1.18 - (j + .5) * H
        for i in range(-9, 10):
            x = i * W; q = pick(r, o, lit(B, j, x, colon=name == 'colon')); m = c(q, rough=.6, sheen=.4); h = H * .80
            for yy, hh, R, mm, bev in ((y, h * .82, W * .43, m, 0), (y - h * .45, h * .09, W * .47, cap, .003), (y + h * .45, h * .09, W * .47, cap, .003)): k = cylinder((0, 0, 0), R, hh, mm, verts=28); k.matrix_world = Matrix.Translation((x, yy, -.10)) @ up
            tube([Vector((x + W * .43 * math.sin(a), y - h * .39 + h * .78 * a / (math.tau * 13), -.10 + W * .43 * math.cos(a))) for a in (math.tau * 13 * k / 230 for k in range(231))], .0036, c(tint(q, .84), rough=.6), res=2)
        rect(0, y - H * .5 + .004, 1.5, .014, -.12, cap, .22)
    light('AREA', (-1.4, 2.2, 3.4), (0, 0, 0), 170, hexcolor('fff2e0'), 1.6, 1.6); surroundings('ffffff f0e8e0 a09080', .75, 2)


def lay_cellar(name, o):
    """Bottles in a wine cellar, from the front"""
    start(.05, samples=64); r = random.Random(name + 'cellar'); rect(0, 0, 9, 9, -.50, c('3c2818', rough=1)); t = shape_of(name, o); W = .100; glass_ = c('4c7450', rough=.12, coat=1)
    for j in range(-15, 16):
        for i in range(-9, 10):
            x, y = (i + (j % 2) * .5) * W, j * W * .866
            if abs(x) > .76 or abs(y) > 1.28: continue
            q = pick(r, o, t(x, y)); z = r.uniform(-.02, .03); ball((x, y, z - .20), W * .485, glass_, (1, 1, .9), 4); cylinder((x, y, z - .02), W * .30, .20, c(q, rough=.3, metal=.35), verts=28, bevel=.004); disc(x, y, W * .345, z + .055, c(q, rough=.3, metal=.35), .030, 28); disc(x, y, W * .17, z + .0565, c(tint(q, .7), rough=.35, metal=.3), .002, 20)
    daylight(much=330)


def lay_fruit(name, o):
    """A market stall, sorted for once"""
    start(.05, samples=64); r = random.Random(name + 'fruit'); rect(0, 0, 9, 9, -.42, c('30401c', rough=1)); t = shape_of(name, o); stem, green = c('5c3c1c', rough=.9), c('4c8c34', rough=.5, coat=.3)
    for x, y, on in pack_(r, t, .058, tries=40000, tight=1.60):
        R, z, q = r.uniform(.054, .062), r.uniform(-.24, -.18), pick(r, o, on); m = bump(c(q, rough=.35, coat=.4), 420, .25, 2, .002) if on else c(q, rough=.22, coat=.8); ball((x, y, z), R, m, (1, r.uniform(.92, 1.0), .95), 4); a = r.uniform(0, math.tau); dx, dy = R * .35 * math.cos(a), R * .35 * math.sin(a)
        if on: disc(x + dx, y + dy, R * .13, z + R * .90, c('6c7c2c', rough=.8), .008, 6)
        else: tube([Vector((x + dx, y + dy, z + R * .80)), Vector((x + dx * 1.5, y + dy * 1.5, z + R * 1.22))], .0045, stem)
        if r.random() < .13: leaf_at(x + dx * 1.8, y + dy * 1.8, z + R * 1.05, R * 1.3, a, green, r)
    daylight(much=310)


def lay_stamps(name, o):
    """A page from an album"""
    start(.05, samples=48); front(2.4); r = random.Random(name + 'stamps'); rect(0, 0, 9, 9, -.10, bump(c('f0e8d8', rough=.95), 90, .1, 3, .002)); t = shape_of(name, o); W, H = .098, .118; white = c('fcf8f0', rough=.9)
    for j in range(-10, 11):
        for i in range(-7, 8):
            x, y = i * W, j * H; on = sum(t(x + a * W * .3, y + b * H * .3) for a in (-1, 0, 1) for b in (-1, 0, 1)) >= 5; q, a = pick(r, o, on), r.gauss(0, .035); z = r.uniform(-.08, -.07); w, h = W * .84, H * .85; hole = [(k / 6 - .5) * w for k in range(7)]; rect(x, y, w, h, z, white, .006, a); R = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
            rect(x, y, w * .80, h * .82, z + .002, c(q, rough=.8), .003, a); k = r.random(); ink = c(tint(q, r.choice((.55, 1.45))), rough=.8)
            if k < .35: p = R(0, h * .04); disc(p[0], p[1], w * .24, z + .004, ink, .002, 24)
            elif k < .6: p = R(0, -h * .10); mesh('hill', [(*R(-w * .36, -h * .34), z + .0045), (*R(w * .36, -h * .34), z + .0045), (*R(w * .10, h * .18), z + .0045), (*R(-w * .10, h * .02), z + .0045)], [(0, 1, 2, 3)], ink)
            elif k < .8: [rect(*R(0, h * v), w * .56, h * .06, z + .004, ink, .002, a) for v in (-.2, -.05, .1)]
            else: p = R(0, h * .10); disc(p[0], p[1], w * .15, z + .004, ink, .002, 20); p = R(0, -h * .16); rect(p[0], p[1], w * .44, h * .24, z + .004, ink, .002, a, bevel=.001)
            for u in hole:
                for v in (-h / 2, h / 2): p = R(u, v); disc(p[0], p[1], .0042, z + .0005, c('f0e8d8', rough=.95), .006, 8)
    daylight(much=310)


def lay_tulips(name, o):
    """Tulips from right above, in a bed the gardener planned"""
    start(.05, samples=56); r = random.Random(name + 'tulips'); rect(0, 0, 9, 9, -.42, c('284018', rough=1)); t = shape_of(name, o); G = [c(q, rough=.6, coat=.2) for q in ('4c8c34', '5ca040', '3c7830')]
    for _ in range(520): leaf_at(r.uniform(-.74, .74), r.uniform(-1.26, 1.26), r.uniform(-.38, -.28), r.uniform(.09, .15), r.uniform(0, math.tau), r.choice(G), r)
    for x, y, on in pack_(r, t, .050, tries=40000, tight=1.56):
        q = pick(r, o, on); m, inner = c(q, rough=.45, coat=.25), c(tint(q, .72), rough=.6); z, a0, R = r.uniform(-.20, -.14), r.uniform(0, 2), r.uniform(.042, .050); ball((x, y, z - .02), R * .60, c('302810', rough=.9), (1, 1, .6), 3)
        for k in range(6): a = a0 + math.tau * k / 6; e = R * (.58 if k % 2 else .48); p = ball((x + e * math.cos(a), y + e * math.sin(a), z), R * .56, m if k % 2 else inner, (.42, 1.0, 1.15), 3); p.rotation_euler.z = a
        for k in range(3): a = a0 + math.tau * k / 3; ball((x + R * .14 * math.cos(a), y + R * .14 * math.sin(a), z + R * .30), R * .09, c('f8e070', rough=.6), sub=2)
    sun_({'sun': 6.0})


big('Travel', lay_port, container_port=dict(hot=('d84828', 'e86838', 'c03828', 'e88848', 'b83020'), rest=('2c5c88', '48809c', '285068', '7898a8', '386c70', '90a8b0', '305078', 'b0bcc0')))
big('Everyday life', lay_pencils, pencil_tips=dict(hot=('f0c020', 'f8d848', 'f0a818', 'f8e070', 'e89820'), rest=('3860b0', '5088c8', '6858b0', '3c98a8', '285890', '7078c0', '48a898')))
big('Everyday life', lay_spools, thread_wall=dict(wall='c89868', hot=('c82858', 'e05080', 'a82048', 'e87898', 'd03868'), rest=('88a898', 'a8c0b0', '6c9088', 'c0ccb8', '7898a0', 'd8dccc', '588078')))
big('Food', lay_cellar, wine_cellar=dict(hot=('e8c058', 'd8a840', 'f0d078', 'c89838'), rest=('781828', '902038', '581020', 'a03048', '40141c')))
big('Food', lay_fruit, fruit_stall=dict(hot=('f08818', 'f09c28', 'e87810', 'f8a838'), rest=('78a830', '8cb83c', '98c048', '6c9c2c', 'a8c850')))
big('Everyday life', lay_stamps, stamp_album=dict(hot=('c83830', 'd85848', 'b02838', 'e07858', 'c84858'), rest=('4878a0', '609878', '8098b0', '587890', '88a888', '7088a8', 'a0b0a8')))
big('Nature', lay_tulips, tulip_crowd=dict(hot=('e82040', 'f04058', 'd81838', 'f05868'), rest=('f8d840', 'f8f0d8', 'f8e470', 'f8f8ec', 'f0c838')))
