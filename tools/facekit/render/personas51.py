"""Digits of plain shapes, on sails, wiped into steam, counted on dominoes; and the earlier ways elsewhere"""
from personas50 import *

# 3 x 5 cells. s a square, the letters q w e r a quarter circle with its round corner at the top left, top right, bottom right, bottom left, o a disc, . nothing
BLOCKS = {'0': 'qsw s.s s.s s.s rse', '1': '.qs ..s ..s ..s ..s', '2': 'qsw ..s qse s.. rss', '3': 'ssw ..s .se ..s sse', '4': 's.. s.s rss ..s ..s', '5': 'sss s.. ssw ..s sse', '6': 'qs. s.. ssw s.s rse', '7': 'ssw ..s ..s ..s ..s', '8': 'qsw s.s qsw s.s rse', '9': 'qsw s.s rss ..s .se', 'colon': '... .o. ... .o. ...'}


def quarter(x, y, w, k, m, z=-.10, depth=.10):
    """A square with one corner that's a whole quarter of a circle"""
    sx, sy = {'q': (-1, 1), 'w': (1, 1), 'e': (1, -1), 'r': (-1, -1)}[k]; h = w / 2; P = [(-h, -h)] + [(-h + w * math.cos(a), -h + w * math.sin(a)) for a in (math.pi / 2 * j / 24 for j in range(25))]; P = [(x + sx * a, y + sy * b, z) for a, b in P]
    if sx * sy < 0: P.reverse()
    q = mesh('quarter', P, [tuple(range(len(P)))], m); t = q.modifiers.new('s', 'SOLIDIFY'); t.thickness, t.offset = depth, 1; t = q.modifiers.new('b', 'BEVEL'); t.width, t.segments, t.limit_method = .008, 2, 'ANGLE'; return q


def lay_shapes(name, o):
    """Squares, quarter circles and discs from a box of blocks"""
    start(.03, samples=44); bg = of(name, o['grounds']); rect(0, 0, 9, 9, -.2, bump(c(bg, rough=.95), 60, .1, 4, .002)); front(2.4); r = random.Random(name + bg); K = [c(q, rough=.55, coat=.15) for q in o['inks'] if q != bg]; W = .385; last = None
    if name in ('am', 'pm'): num(name, 'fredoka', K[0], w=.95, h=1.3, depth=.08)
    for j, row in enumerate(BLOCKS.get(name, '').split()):
        for i, k in enumerate(row):
            if k == '.': continue
            m = r.choice([q for q in K if q is not last]); last = m; x, y = (i - 1) * W, (2 - j) * W; z = r.choice((-.10, -.10, -.06))
            if k == 's': rect(x, y, W * .985, W * .985, z, m, .10, bevel=.008)
            elif k == 'o': disc(x, y, W * .49, z, m, .10)
            else: quarter(x, y, W * .985, k, m, z - .10)
            if o.get('eyes') and k in 'sq' and r.random() < .22: disc(x, y, W * .26, z + .02, c('ffffff', rough=.4), .02); disc(x + .02, y - .02, W * .13, z + .035, c('181818', rough=.3), .02)
    daylight(much=290)


def lay_sail(name, o):
    """A boat with its number in the sail, as in a race"""
    start(.05, samples=56); front(2.4); C = o['sky']; sky(tuple((k / (len(C) - 1), q) for k, q in enumerate(C))); r = random.Random(name); a, b = of(name, o['sails']); side = 1 if nr(name) % 2 else -1
    for k in range(2): puff(r.uniform(-.6, .6), r.uniform(.55, 1.05), -1.2, r.uniform(.16, .26), c('ffffff', rough=.9), r)
    for x, s in ((-.52 * side, .10), (.50 * side, .07)): q = mesh('far', [(x, -.60, -1.0), (x, -.60 + s * 2.6, -1.0), (x + s * 1.1 * side, -.60, -1.0)], [(0, 1, 2) if side < 0 else (0, 2, 1)], c(r.choice(('ffffff', 'f88050', 'ffe070')), rough=.8))
    n = 18; V = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, z) for i in range(1) for x0, x1, y0, y1, z in ()]; S = []
    for j in range(n + 1):
        v = j / n; w = .56 * (1 - v ** 2.6) + .16; y = -.66 + v * 1.78
        for i in range(n + 1): u = i / n * 2 - 1; S.append((u * w + .06 * v * side, y + .03 * u * side * (1 - v), -.30 + .16 * (1 - u * u) * (1 - .5 * v)))
    q = mesh('sail', S, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], c(a, rough=.8), smooth=True)
    for v in (.80, .885): w = .56 * (1 - v ** 2.6) + .16; rect(.06 * v * side, -.66 + v * 1.78, w * 1.92, .035, -.135, c(b, rough=.8), .01)
    num(name, o['font'], c(b, rough=.8), w=.86, h=1.16, at=(.02 * side, -.03, -.13), depth=.012, bevel=.002); tube([Vector((0, -.80, -.33)), Vector((.05 * side, 1.16, -.33))], .018, c('d8c8a8')); hull = c(b, rough=.3, coat=.6)
    q = mesh('hull', [(-.60, -.74, 0), (.60, -.74, 0), (.46, -1.0, 0), (-.46, -1.0, 0)], [(3, 2, 1, 0)], hull); k = q.modifiers.new('s', 'SOLIDIFY'); k.thickness, k.offset = .24, 0; k = q.modifiers.new('b', 'BEVEL'); k.width, k.segments = .05, 4; rect(0, -.79, 1.10, .03, .13, c(a, rough=.5), .02)
    for k, (z, y, w_) in enumerate(((-.9, -.62, 'a'), (-.3, -.86, 'b'), (.20, -.99, 'c'))): hill(z, y, c(o['sea'][k], rough=.25, coat=.6), 5 + nr(name) + k * 3, .035, wave=5)
    daylight(much=300)


def lay_steam(name, o):
    """With a finger on a bathroom window that has steamed over"""
    start(.05, samples=72); front(2.4); C = o['behind']; sky(tuple((k / (len(C) - 1), q) for k, q in enumerate(C)), z=-1.3, strength=1.0); r = random.Random(name + 'steam'); L_ = paths(name, .88, .92)
    for _ in range(0 if name == 'colon' else 26): disc(r.uniform(-.8, .8), r.uniform(-1.2, 1.2), r.uniform(.07, .20), -1.2 + r.uniform(0, .1), see_through(r.choice(o['lights']), .45), .001)
    if name in ('am', 'pm'): t = where(name, 'fredoka', w=.9, h=1.3)
    else:
        P = [q for p in L_ for q, _ in walk(p, .02)]; g = {}
        for q in P: g.setdefault((round(q.x / .1), round(q.y / .1)), []).append(q)
        def t(x, y, R=.088): i, j = round(x / .1), round(y / .1); return any((q.x - x) ** 2 + (q.y - y) ** 2 < R * R for a in (-1, 0, 1) for b in (-1, 0, 1) for q in g.get((i + a, j + b), ()))
    drips = []; low = sorted((P if name not in ('am', 'pm') else []), key=lambda q: q.y)
    for _ in range(3 if low and name != 'colon' else 0): q = r.choice(low[:max(8, len(low) // 4)]); drips.append((q.x + r.uniform(-.03, .03), q.y, q.y - r.uniform(.14, .42), r.uniform(.012, .018)))
    W, H = 270, 480; img = np.zeros((H, W, 4), np.float32); y, x = np.mgrid[0:H, 0:W]; X, Y = (x / W - .5) * 1.35, (y / H - .5) * 2.4; near = np.full((H, W), 9.)
    if name in ('am', 'pm'): near = np.array([[.0 if t(X[j, i], Y[j, i]) else 9. for i in range(W)] for j in range(H)])
    else:
        for q in P[::2]: near = np.minimum(near, np.hypot(X - q.x, Y - q.y))
    a = np.clip((near - .082) / .012, 0, 1)
    for dx, y0, y1, w in drips: a = np.minimum(a, np.where((Y < y0) & (Y > y1), np.clip((np.abs(X - dx - .006 * np.sin(Y * 30)) - w) / .006, 0, 1), 1)); a = np.minimum(a, np.clip((np.hypot(X - dx, Y - y1) - w * 1.5) / .006, 0, 1))
    g = np.random.default_rng(nr(name)); f = g.random((H, W)); s = np.kron(g.random((H // 30 + 1, W // 30 + 1)), np.ones((30, 30)))[:H, :W]
    for _ in range(12): s = (s + np.roll(s, 4, 0) + np.roll(s, -4, 0) + np.roll(s, 4, 1) + np.roll(s, -4, 1)) / 5
    img[..., :3] = np.array(hexcolor(o['steam'])[:3]) * (.90 + .12 * f + .10 * (s - .5))[..., None]; img[..., 3] = a * np.clip(.955 + .05 * (s - .5) + .02 * f, 0, 1); im = bpy.data.images.new('steam' + name, W, H, alpha=True, float_buffer=True); im.pixels = img.ravel(); im.pack()
    m = bpy.data.materials.new('steam'); m.use_nodes = True; N = m.node_tree; N.nodes.clear(); i, e, tr, mx, out = (N.nodes.new('ShaderNode' + k) for k in ('TexImage', 'Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial')); i.image = im; N.links.new(i.outputs['Color'], e.inputs['Color']); N.links.new(i.outputs['Alpha'], mx.inputs[0]); N.links.new(tr.outputs[0], mx.inputs[1]); N.links.new(e.outputs[0], mx.inputs[2]); N.links.new(mx.outputs[0], out.inputs[0])
    q = mesh('pane', [(-.675, -1.2, 0), (.675, -1.2, 0), (.675, 1.2, 0), (-.675, 1.2, 0)], [(0, 1, 2, 3)], m); uv = q.data.uv_layers.new()
    for l, v in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = v
    drop = material(color=(1, 1, 1), rough=.02, glass=1, ior=1.33)
    for dx, y0, y1, w in drips: ball((dx, y1, .01), w * 1.7, drop, (1, 1.25, .6), 4)
    for _ in range(40): dx, dy = r.uniform(-.65, .65), r.uniform(-1.18, 1.18); ball((dx, dy, .01), r.uniform(.006, .016), drop, (1, 1.2, .6), 3)
    daylight(much=120)


PIPS = {0: (), 1: ((0, 0),), 2: ((-1, 1), (1, -1)), 3: ((-1, 1), (0, 0), (1, -1)), 4: ((-1, 1), (1, 1), (-1, -1), (1, -1)), 5: ((-1, 1), (1, 1), (-1, -1), (1, -1), (0, 0)), 6: ((-1, 1), (1, 1), (-1, -1), (1, -1), (-1, 0), (1, 0))}
def lay_domino(name, o):
    """A domino: its two halves together are the digit"""
    start(.05, samples=60); front(2.4); rect(0, 0, 9, 9, -.4, bump(c(o['table'], rough=.9), 60, .25, 4, .005)); n = nr(name); body_ = c(of(name, o['stones']), rough=.18, coat=1); W = .86; k = rect(0, .12, W, W * 2.16, -.05, body_, .26, bevel=.07)
    if n < 10:
        a = n // 2 if n < 7 else n - 4 if n < 9 else 5; a, b = {0: (0, 0), 1: (0, 1), 2: (1, 1), 3: (1, 2), 4: (2, 2), 5: (2, 3), 6: (3, 3), 7: (3, 4), 8: (4, 4), 9: (4, 5)}[n]; w = c(o['pip'], rough=.5)
        rect(0, .12, W * .74, .022, -.045, w, .01)
        for y, k in ((W * .54, a), (-W * .54, b)):
            for i, j in PIPS[k]: disc(i * W * .27, .12 + y + j * W * .27, W * .105, -.044, w, .01)
        num(name, 'LilitaOne', c('f8f0e0', rough=.6), w=.34, h=.21, at=(0, -1.01, -.38), depth=.02, bevel=.002)
    elif name != 'space': num(name, 'LilitaOne', c(o['pip'], rough=.5), w=.6, h=1.2, at=(0, .12, -.045), depth=.01, bevel=.0)
    daylight(much=280)


big('Art movements', lay_shapes,
    shape_blocks=dict(grounds=('f4ecdc',), inks=('d83828', '2858a8', 'f0b828', '282828')),
    shape_party=dict(grounds=('283868', 'e85838', '208878', 'f0b030'), inks=('f8f0e0', 'f0b030', 'f08898', 'e85838', '68c0c8', '283868'), eyes=True))
big('Sport', lay_sail, regatta=dict(sky=('fff4d8', 'b8e4f8', '50a8e8'), sails=(('ffffff', 'd82838'), ('f8d030', '183878'), ('e04838', 'ffffff'), ('ffffff', '1868b0'), ('28a098', 'fff0c8'), ('f88838', '381858'), ('ffffff', '188048')), sea=('78c0d8', '3890c0', '1c68a0'), font='archivoblack'))
big('Everyday life', lay_steam,
    steamed_window=dict(behind=('183858', '305878', 'e89858', 'f8c878'), lights=('ffb050', 'ffd890', 'ff7848', '80c0ff'), steam='c8d8e0'),
    steamed_garden=dict(behind=('104028', '207040', '58a048', 'b0e080'), lights=('f0f060', 'ff90a0', '60c860', 'ffffff'), steam='dce8e4'))
big('Games of thought', lay_domino, domino_stones=dict(table='38886c', stones=('f8f0e0', 'f0c8a0', 'c8e0e8', 'f0d8e0'), pip='241c30'))
# ---- Again, elsewhere ----
big('Travel', lay_dusk, dusk_fair=dict(sky=('ffe0a0', 'ff9888', 'b05898', '382868'), hills=((-.40, 'd06890', .06), (-.60, '783878', .06)), font='chango', on=('monkey', 'cat', 'balloon', 'bird'), near=(('ferris_wheel', .42, -.52, .56), ('circus_tent', -.44, -.68, .42)), sun=(.1, .3, .30, 'fff4d0')))
big('Feasts and special days', lay_house, snow_houses=dict(sky=('f0f4ff', 'b8ccf0', '7090d0'), walls=('c84838', 'e8b050', '487898', '58885c', 'd87858'), roofs='f8fcff', roof=('snowman', 'cat', 'christmas_tree', 'owl', 'wrapped_gift'), street=('sled', 'deer', 'snowman', 'wrapped_gift'), green=('christmas_tree', 'evergreen_tree'), font='LilitaOne'))
big('Animals', lay_beast, long_tiger=dict(ground=('88c878',), skin='f8a030', spots='201410', head='tiger_face', legs=True, paws='fff4e0', every=5, thick=.13), long_unicorn=dict(ground=('b8a0e8',), skin='fff4fc', spots='f080b8', head='unicorn', every=6, thick=.115))
big('Feasts and special days', lay_door, winter_doors=dict(doors=('a82028', '1c5038', '283c70', '6c2838'), walls=('e8e4e0', '9c5840', 'c8d0d8'), font='cinzeldecorative', by=('wrapped_gift', 'snowman', 'christmas_tree', 'sled', 'cat'), metal='f0d078'))
