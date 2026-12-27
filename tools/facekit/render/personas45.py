"""More digits that were cut through, most of them in layers from top to bottom (see personas44.py)"""
from personas44 import *

YY, XX = np.mgrid[0:PH, 0:PW]; UP = 1.2 - (YY + .5) / UNIT; SIDE = (XX + .5) / UNIT - .675      # Where a pixel is


def lay_layers(name, o):
    """As lay_cut(), with a few real things stuck in it"""
    seen = {}
    def inside(D, N, r, m): seen['D'], seen['m'] = D, float(m); return o['inside'](D, N, r, m)
    lay_cut(name, {**o, 'inside': inside})
    if 'bits' in o and seen:
        r = np.random.default_rng(nr(name) * 31 + 5); D, m = seen['D'], seen['m']; low, high = o.get('from', -1), o.get('to', 1); P = spread(r, np.where((UP > low) & (UP < high), D, 0), m * .66, 9, o.get('gap', .40), o.get('many', 4))
        for i, p in enumerate(P): s = min(o.get('size', .26), m * 2.1); dry = 'dry' in o and 1.2 - p[0] / UNIT > o['dry'][0]; W_ = o['dry'][1] if dry else o['bits']; q = put(thing('e:' + W_[(i + nr(name)) % len(W_)]), ((p[1] + .5) / UNIT - .675, 1.2 - (p[0] + .5) / UNIT, .03), s, (0, 0, r.normal(0, .35))); q.scale = (q.scale.x, q.scale.y, q.scale.z * .5)


def wavy(r, much=.03, cells=40): return UP + (smooth(r, cells) - .5) * 2 * much


def bands(u, stops, blur=.004):
    """Layers from the bottom up: (from which height, colour)..., with hard edges"""
    I = np.zeros((PH, PW, 3)) + hexa(stops[0][1])
    for h, q in stops[1:]: I = over(I, q, np.clip((u - h) / blur * .5 + .5, 0, 1))
    return I


def rim(I, D, q, wide=.018, soft=.004): return over(I, q, np.clip((wide - D) / soft + .5, 0, 1))


def earth(D, N, r, m):
    k = (D + (smooth(r, 12) - .5) * .008) / m; n = smooth(r, 7); I = layers(k, ((0, '1c70c0'), (.10, '3098e0'), (.12, '58a040'), (.17, '6c4c28'), (.20, 'a02810'), (.45, 'e84c10'), (.52, 'ff8010'), (.74, 'ffb020'), (.80, 'ffe070'), (1, 'fffce0'))); a = (k > .2) * np.clip(1 - np.abs(((k * 6 + n * .5) % 1) - .5) * 4, 0, 1) * .16; return I * (1 - a[..., None]), n * .3
def ground(D, N, r, m):
    u = wavy(r, .035); n = smooth(r, 3); I = bands(u, ((-9, '3c2a24'), (-.62, '5c4030'), (-.36, '8c6040'), (-.10, 'b08050'), (.20, '7c5030'), (.52, '4c3420'), (.70, '40a030'))); I = I * (.82 + .34 * n)[..., None]; H = n * .4
    for p in spread(r, np.where(UP < .5, D, 0), .02, 9, .075, 130): R = r.uniform(.010, .026) * UNIT; e = np.hypot((YY - p[0]) / R * 1.3, (XX - p[1]) / R); I = over(I, r.choice(['8c8880', 'a8a298', '706860', 'c0b8a8']), np.clip((1 - e) * R * .8, 0, 1)); H = np.maximum(H, 1.1 * np.sqrt(np.clip(1 - e * e, 0, 1)))
    return I, H
def ants(D, N, r, m):
    n = smooth(r, 3); I = bands(wavy(r, .02), ((-9, 'c88848'), (-.3, 'd89c58'), (.3, 'e4b070'), (.72, '58a838'))) * (.88 + .22 * n)[..., None]; H = n * .4 + .6; T = np.full((PH, PW), 9.); P = spread(r, D, m * .55, 9, .20, 40)
    for i, p in enumerate(P):
        T = np.minimum(T, np.hypot((YY - p[0]) / 1.0, XX - p[1]) - (.030 + .034 * (i % 3 == 0)) * UNIT)
        for q in sorted(P[:i], key=lambda q: (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)[:1]:
            if (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 > (.42 * UNIT) ** 2: continue
            a, b = np.array(p, float), np.array(q, float); t = np.clip(((YY - a[0]) * (b - a)[0] + (XX - a[1]) * (b - a)[1]) / max(((b - a) ** 2).sum(), 1), 0, 1); T = np.minimum(T, np.hypot(YY - a[0] - t * (b - a)[0] + 5 * np.sin(t * 6.28), XX - a[1] - t * (b - a)[1]) - .020 * UNIT)
    T = np.maximum(T, (.022 - D) * UNIT); a = np.clip(.5 - T / 2, 0, 1); I = over(I, '4c2810', a); return over(I, '2c1408', a * np.clip(-T / 9, 0, 1)), H * (1 - a) - a * .8
def cake(D, N, r, m):
    n = smooth(r, 3); u = wavy(r, .008, 20); k = ((u + 1.0) / .30) % 1; I = np.where((k < .72)[..., None], hexa('f0c070') * (.80 + .30 * n)[..., None], np.where((k < .84)[..., None], hexa('fff8ec'), hexa('e83858'))); I = np.where((np.floor((u + 1.0) / .30) % 2 == 1)[..., None] & (k < .72)[..., None], hexa('5c3018') * (.75 + .5 * n)[..., None], I); return rim(I, D, 'ffc0dc', .030), np.where(k < .72, n * 1.1, .9) + (D < .03) * .6
def burger(D, N, r, m):
    k = ((wavy(r, .012, 16) + .90) / .60) % 1; n = smooth(r, 3); C = ((0, 'e8a850'), (.24, 'f8dca0'), (.28, '6cc030'), (.36, 'ffc020'), (.43, '6c3418'), (.64, 'e03828'), (.72, 'f8f0e0'), (.77, 'f8dca0'), (.80, 'e8a850')); I = bands(k, C, .012); I = I * np.where((k > .43) & (k < .64), .70 + .6 * n, .92 + .14 * n)[..., None]; H = np.where((k > .43) & (k < .64), n * 1.3, .5); Q = [p for p in spread(r, np.where((k > .84) | (k < .1), D, 0), .02, 9, .045, 90)]
    for p in Q: e = np.hypot((YY - p[0]) / 2.6, (XX - p[1]) / 4.2); I = over(I, 'fff4d0', np.clip((1 - e) * 3, 0, 1)); H = np.maximum(H, np.clip(1 - e, 0, 1) * 1.6)
    return rim(I, D, 'c07828', .014) , H
def sea(D, N, r, m):
    u = UP + (smooth(r, 30) - .5) * .05; I = layers(np.clip(-u + .9, 0, 2), ((0, 'd8f8ff'), (.10, '70e0f0'), (.45, '18a0d8'), (.9, '0c509c'), (1.35, '082458'), (1.8, '040c28'))); w = .5 + .5 * np.sin(XX * .10 + YY * .02 + smooth(r, 40) * 7); I = I + (np.clip(UP - .1, 0, 1) * .28 * w ** 3)[..., None]; H = smooth(r, 14) * .2; sand = UP + .70 + .05 * np.sin(XX * .05) < 0; I = np.where(sand[..., None], hexa('5c6070') * (.8 + .4 * smooth(r, 3))[..., None], I)
    for p in spread(r, np.where(UP > -.6, D, 0), .015, 9, .07, 60): R = r.uniform(1.5, 4.2); e = np.hypot(YY - p[0], XX - p[1]) / R; I = over(I, 'e0fcff', np.clip(1 - np.abs(e - .8) * 3, 0, 1) * .75)
    return rim(I, D, 'b0f0ff', .012), H
def jelly(D, N, r, m):
    C = ('e83050', 'ff8020', 'ffd020', '50c840', '28a0f0', '8050e0'); k = (UP + .90) / .30; i = np.clip(np.floor(k).astype(int), 0, 5); f = k - np.floor(k); I = np.array([hexa(q) for q in C[::-1]])[i]; I = I * (.70 + .45 * f)[..., None] + (.14 * np.clip(1 - np.abs(D / m - .3) * 5, 0, 1))[..., None]; H = np.sqrt(np.clip(D / m, 0, 1)) * 2.5
    for p in spread(r, D, .02, 9, .10, 40): R = r.uniform(1.5, 3.4); e = np.hypot(YY - p[0], XX - p[1]) / R; I = over(I, 'ffffff', np.clip(1 - np.abs(e - .7) * 3, 0, 1) * .5)
    return I, H
def sandart(D, N, r, m):
    n = r.random((PH, PW)); C = ('ff5080', 'ffd040', '30b0d0', 'fff0e0', '8050c0', '40c080', 'ff8030', '3060c0'); u = UP + .045 * np.sin(SIDE * 9 + 1) + .03 * np.sin(SIDE * 21) + (smooth(r, 30) - .5) * .06; k = (u + 1.1) / .125 + (n - .5) * .16; i = np.floor(k).astype(int) % 8; I = np.array([hexa(q) for q in C])[i] * (.80 + .36 * n)[..., None]; return rim(I, D, 'd8f0f8', .012), n * .5
def cell(D, N, r, m):
    n = smooth(r, 12); I = layers(D, ((0, 'ffb0d8'), (.012, 'e04890'), (.022, 'ffd0e8'), (.028, '6c2c8c'), (.2, 'a850b8'))); I = I * (.86 + .28 * n)[..., None]; H = np.clip(1 - np.abs(D - .015) * 90, 0, 1) * 1.4 + n * .3
    for j, p in enumerate(spread(r, D, .055, 9, .105, 60)):
        t = r.random() * 3.14; dy, dx = YY - p[0], XX - p[1]; e = np.hypot((dx * math.cos(t) + dy * math.sin(t)) / 9.5, (-dx * math.sin(t) + dy * math.cos(t)) / 5.2); q = ('ff9030', '50d8a0', 'ffe050')[j % 3]; a = np.clip((1 - e) * 5, 0, 1); I = over(I, q, a); I = over(I, '5c1c5c', a * np.clip(np.abs(e - .62) * -9 + 1, 0, 1) * .6); H = np.where(a > .5, 1 + (1 - e), H)
    for p in spread(r, D, m * .82, 9, .55, 3): R = m * .60 * UNIT; e = np.hypot(YY - p[0], XX - p[1]) / R; a = np.clip((1 - e) * R * .6, 0, 1); I = over(I, '3018a0', a); I = over(I, '7c60f0', a * np.clip(1 - e * 1.2, 0, 1)); I = over(I, 'e0d0ff', np.clip((.30 - e) * R * .6, 0, 1)); H = np.where(a > .5, 1.2 + 1.4 * np.sqrt(np.clip(1 - e * e, 0, 1)), H)
    return I, H
def cable(D, N, r, m):
    I = layers(D, ((0, '181820'), (.020, '30303c'), (.026, 'a8a8b0'), (.034, 'd8d8e0'), (.040, '2c2c38'))); H = np.clip(1 - D / .03, 0, 1); C = ('e83030', '30a0f0', 'ffd020', '40c050', 'ffffff', 'ff8020', 'a050e0'); R = .041 * UNIT
    for j, p in enumerate(spread(r, D, .078, 9, .083, 260)):
        e = np.hypot(YY - p[0], XX - p[1]) / R; a = np.clip((1 - e) * R, 0, 1); I = over(I, C[r.integers(7)], a); H = np.where(a > .5, 1.2, H); f = np.arctan2(YY - p[0], XX - p[1]); c_ = np.clip((.60 - e) * R, 0, 1); I = over(I, 'd87838', c_); I = over(I, 'ffc890', c_ * np.clip(np.cos(f * 6) * np.cos(e * 16), 0, 1)); H = np.where(c_ > .5, 1.5 + .5 * np.cos(f * 6) * np.cos(e * 16), H)
    return I, H
def iceberg(D, N, r, m):
    line = .34 + .02 * np.sin(SIDE * 14); f = smooth(r, 24); g = smooth(r, 7); I = layers(np.clip(line - UP, 0, 2), ((0, 'c8f8ff'), (.12, '68d0f0'), (.6, '2080c8'), (1.2, '0c3c80'))); I = I * (.78 + .5 * np.round(f * 6) / 6)[..., None]; top = UP > line; I = np.where(top[..., None], hexa('f4faff') * (.80 + .26 * np.round(g * 5) / 5)[..., None], I); I = over(I, 'ffffff', np.clip(1 - np.abs(UP - line) * 90, 0, 1)); return I, np.where(top, g * 1.4, f * 1.8)
def night(D, N, r, m):
    I = layers(np.clip(UP + .9, 0, 2), ((0, 'ffb060'), (.25, 'f06070'), (.55, '8038a0'), (1.0, '4444c8'), (1.7, '24309c'))); H = np.zeros((PH, PW))
    for p in spread(r, np.where(UP > -.1, D, 0), .01, 9, .055, 110): R = r.uniform(.8, 2.4); I = over(I, 'fff8e0', np.clip((1.3 - np.hypot(YY - p[0], XX - p[1]) / R), 0, 1))
    for h, q, w, s in ((-.34, '5c2c70', .10, 9), (-.52, '38205c', .12, 7), (-.72, '180c30', .09, 13)): I = np.where((UP < h + w * np.sin(SIDE * s + h * 9) + .05 * np.sin(SIDE * s * 2.7))[..., None], hexa(q), I)
    return rim(I, D, 'ffe0b0', .010), H


# ---- Cornelius Vane, digs holes to see what is under everything, Bristol ----
big('Nature', lay_layers,
    layer_ground=dict(inside=ground, rind='4c3420', rough=1, wet=.8, coat=0, bg='080a08', font='sigmarone', relief=.9, bits=('bone', 'gem_stone', 't-rex', 'coin', 'spiral_shell', 'skull'), to=.45, size=.27, gap=.42),
    layer_ants=dict(inside=ants, rind='b87838', rough=1, wet=.8, coat=0, bg='0a0806', font='chango', relief=1, bits=('ant',), size=.17, gap=.30, many=6),
    layer_sea=dict(inside=sea, rind='1c78b0', wet=.1, coat=1, bg='02060e', font='rammettoone', bits=('tropical_fish', 'octopus', 'turtle', 'blowfish', 'jellyfish', 'squid'), size=.25, gap=.44),
    layer_iceberg=dict(inside=iceberg, rind='a0d8f0', wet=.12, coat=1, bg='040a12', font='sigmarone', relief=.8, bits=('spouting_whale', 'fish', 'shark', 'turtle'), dry=(.34, ('penguin', 'seal', 'polar_bear')), size=.24, gap=.7, many=2),
    layer_night=dict(inside=night, rind='281848', wet=.3, bg='06060e', font='chango'))
big('Space', lay_layers, layer_earth=dict(inside=earth, rind='2080d0', wet=.4, glow=.35, bg='020208', font='rammettoone'))
big('Food', lay_layers,
    layer_cake_cut=dict(inside=cake, rind='ffb0d0', wet=.5, bg='0e080c', font='chango', relief=.9), layer_burger=dict(inside=burger, rind='c88030', wet=.4, bg='0c0806', font='sigmarone', relief=.9),
    layer_jelly=dict(inside=jelly, rind='e0f0f8', wet=.05, coat=1, glow=.25, bg='0a0a10', font='chango'))
big('Physics and science', lay_layers, layer_cell=dict(inside=cell, rind='e04890', wet=.12, coat=1, glow=.2, relief=.9, bg='0c040c', font='rammettoone'))
big('Workbench', lay_layers, layer_cable=dict(inside=cable, rind='202028', rough=.7, wet=.25, relief=.8, bg='08080c', font='sigmarone'))
big('Materials', lay_layers, layer_sand_art=dict(inside=sandart, rind='c8e0e8', wet=.7, coat=.2, bg='0a0a0c', font='chango'))
