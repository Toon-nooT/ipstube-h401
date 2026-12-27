"""Digits covered in rows that follow their edge: scales, stones, stitches and beads (see personas44.py)"""
from personas46 import *


def run(N, D):
    """How far along the edge the nearest point of it is, and how long that edge is, for each pixel"""
    E = {tuple(p) for p in np.argwhere((D == 0) & (np.hypot(N[..., 0] - YY, N[..., 1] - XX) < .5))}; S, L_ = np.zeros((PH, PW)), np.ones((PH, PW)); near = [(0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    while E:
        p = min(E); path, at = [p], 0.; E.remove(p); far = [0.]
        while True:
            q = next(((p[0] + a, p[1] + b) for a, b in near if (p[0] + a, p[1] + b) in E), None)
            if q is None:       # A corner that was passed by: go on from the closest one
                q = min(E, key=lambda e: (e[0] - p[0]) ** 2 + (e[1] - p[1]) ** 2, default=None)
                if q is None or (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 > 30: break
            at += math.dist(p, q); E.remove(q); path.append(q); far.append(at); p = q
        for q, f in zip(path, far): S[q] = f; L_[q] = max(at, 1)
    a, b = np.clip(N[..., 0], 0, PH - 1).astype(int), np.clip(N[..., 1], 0, PW - 1).astype(int); return S[a, b] / UNIT, L_[a, b] / UNIT


def rings(D, high):
    """For each row its own way round: how far along it each pixel is, and how long it is. The edge itself won't do: at an inside corner all of a row is nearest to one point"""
    out = []
    while True:
        M = D > (len(out) + .5) * high
        if M.sum() < 30: break
        d, N = depths(M); out.append(run(N, d))
    return out or [(np.zeros((PH, PW)), np.ones((PH, PW)))]


def tiles(N, D, wide, high, brick=True):
    """Rows of tiles along the edge: which row, which tile in it, and where in that, -.5 to .5 and 0 to 1"""
    Q = rings(D, high); row = np.floor(D / high).astype(int); at = np.minimum(row, len(Q) - 1); s, l = (np.take_along_axis(np.stack([q[k] for q in Q]), at[None], 0)[0] for k in (0, 1)); n = np.maximum(np.round(l / wide), 1); k = s / l * n + (.5 * (row % 2) if brick else 0); i = np.floor(k); return row, (i % n).astype(int), k - i - .5, D / high - row, s / l * n


def scales(N, D, wide, high, bulge=.75):
    """The same, but each has a round end that lies over the next row"""
    Q = rings(D, high); S, L_ = np.stack([q[0] for q in Q]), np.stack([q[1] for q in Q]); row = np.floor(D / high).astype(int); done = np.zeros((PH, PW), bool); R, I, U, V = np.zeros((PH, PW), int), np.zeros((PH, PW), int), np.zeros((PH, PW)), np.zeros((PH, PW))
    for back in (1, 0):
        r_ = row - back; at = np.clip(r_, 0, len(Q) - 1)[None]; s, l = np.take_along_axis(S, at, 0)[0], np.take_along_axis(L_, at, 0)[0]; n = np.maximum(np.round(l / wide), 1); k = s / l * n + .5 * (r_ % 2); i = np.floor(k); u = k - i - .5; v = D / high - r_; w = ~done & (r_ >= 0)
        if back: w &= v < 1 + bulge * np.sqrt(np.clip(1 - (2 * u) ** 2, 0, 1))
        R[w], I[w], U[w], V[w] = r_[w], (i % n).astype(int)[w], u[w], v[w]; done |= w
    return R, I, U, V, 1 + bulge * np.sqrt(np.clip(1 - (2 * U) ** 2, 0, 1))


def pick(r, A, B, C):
    """A colour for each tile, always the same one"""
    t = r.integers(0, 1 << 20); return np.array([hexa(q) for q in C])[((A * 7919 + B * 104729 + t) ^ (A * 31 + B * 17)) % len(C)]


def shade(r, A, B): g = r.random(4099); return g[(A * 7919 + B * 1299) % 4099]


def dragon(D, N, r, m):
    A, B, u, v, e = scales(N, D, .125, .062); f = shade(r, A, B); I = hexa('b01c18') * (.45 + .55 * np.clip(v / e, 0, 1) + .35 * f)[..., None]; I = over(I, 'ff9030', np.clip(1 - (e - v) * 5, 0, 1) * .8); I = over(I, '300808', np.clip((np.abs(u) - .42) * 9, 0, 1) * .7); return I, np.clip(v / e, 0, 1) * 2.0 - np.abs(u) * 1.4
def mermaid(D, N, r, m):
    A, B, u, v, e = scales(N, D, .105, .054); f = shade(r, A, B); t = np.clip(UP * .55 + .5 + (f - .5) * .5, 0, 1); I = layers(t, ((0, '7030c0'), (.35, '2878e0'), (.65, '18c0b0'), (1, '90f0a0'))); I = I * (.55 + .60 * np.clip(v / e, 0, 1))[..., None]; I = over(I, 'e8fff8', np.clip(1 - np.abs(e - v - .22) * 8, 0, 1) * .65); return I, np.clip(v / e, 0, 1) * 1.7 - np.abs(u)
def snake(D, N, r, m):
    A, B, u, v, k = tiles(N, D, .062, .042); f = shade(r, A, B); s, l = run(N, D); w = np.round(l / .42); g = np.abs((s / l * w) % 1 - .5) * 2; d = g + D / m * .75; I = np.where((d < .62)[..., None], hexa('8c4c1c'), np.where((d < .80)[..., None], hexa('f4e8b0'), hexa('b89040'))) * (.80 + .34 * f)[..., None]; q = np.abs(u) * 2 + np.abs(v - .5) * 2; I = I * np.clip(1.5 - q * .62, .25, 1.05)[..., None]; return I, np.clip(1.4 - q, 0, 1) * 1.6
def peacock(D, N, r, m):
    n = smooth(r, 3); I = hexa('0c4830') * (.6 + .6 * n)[..., None]; I = over(I, '30a060', np.clip(np.sin(np.arctan2(YY - PH * .5, XX - PW / 2) * 160 + smooth(r, 14) * 8), 0, 1) * .5); H = n * .4
    for p in sorted(spread(r, D, .045, 9, .185, 60), key=lambda p: p[0]):
        dy, dx = (YY - p[0]) / UNIT, (XX - p[1]) / UNIT; e = np.hypot(dx * 1.12, dy)
        for R, q in ((.098, '146c40'), (.088, 'c8a020'), (.074, '30b070'), (.060, 'b87820'), (.047, '18a8c8'), (.033, '1838b0')): I = over(I, q, np.clip((R - e) * UNIT * .7, 0, 1) * (D > 0))
        I = over(I, '0c1048', np.clip((.018 - np.hypot(dx, dy - .010)) * UNIT, 0, 1)); H = np.where(e < .098, 1 + np.cos(e * 40) * .3, H)
    return I, H
def shell(D, N, r, m):
    P = np.array(spread(r, D, .03, 9, .165, 90) or [(PH // 2, PW // 2)]); A = np.stack([np.hypot(YY - p[0], XX - p[1]) for p in P]); o = np.argsort(A, 0)[:2]; a1 = np.take_along_axis(A, o[:1], 0)[0]; a2 = np.take_along_axis(A, o[1:2], 0)[0] if len(P) > 1 else a1 + 40; gap = (a2 - a1) / UNIT; f = r.random(len(P))[o[0]]; ring = .5 + .5 * np.sin(gap * 190); I = layers(np.clip(gap / .13, 0, 1), ((0, '2c3c14'), (.22, '6c7c24'), (.6, 'b89838'), (1, '7c5418'))) * (.70 + .36 * f + .16 * ring)[..., None]; I = over(I, '18240c', np.clip(1 - gap / .016, 0, 1)); I = np.where((D < .026)[..., None], hexa('5c9030') * (.7 + .5 * smooth(r, 3))[..., None], I); return I, np.clip(gap / .07, 0, 1) * 1.8 + ring * .3
def monarch(D, N, r, m):
    W = cells(r, N, D, .20) / UNIT; I = layers(D / m, ((0, 'f04c08'), (.5, 'ff8010'), (1, 'ffb030'))) * (.88 + .2 * smooth(r, 5))[..., None]; vein = np.maximum(np.clip(1.5 - W / .012, 0, 1), np.clip(1.5 - np.abs(D - m * .80) / .010, 0, 1)); I = over(I, '100a0c', vein); I = np.where((D < .050)[..., None], hexa('100a0c'), I); A, B, u, v, k = tiles(N, D, .060, .025, True); a = (A < 2) * np.clip((.27 - np.hypot(u, (v - .5) * .42)) * 9, 0, 1); return over(I, 'fff8f0', a), vein * .8 + a * .8
def mosaic(D, N, r, m):
    A, B, u, v, k = tiles(N, D, .044, .040); f = shade(r, A, B); C1 = pick(r, A, B, ('d8c8a8', 'e8dcc0', 'c8b490', 'f0e8d4')); C2 = pick(r, A, B, ('a03020', '8c2818', 'b84430')); C3 = pick(r, A, B, ('284878', '38609c', '203c68')); C4 = pick(r, A, B, ('d8a030', 'c89028', 'e8b848')); I = np.where((A == 0)[..., None], C3, np.where((A == 1)[..., None], C1, np.where((A == 2)[..., None], C2, np.where((A == 3)[..., None], C1, C4)))) * (.84 + .28 * f)[..., None]; g = np.clip((np.maximum(np.abs(u), np.abs(v - .5)) - .39) * 14, 0, 1); return over(I, '5c5448', g), (1 - g) * (1.2 + f * .6)
def satin(D, N, r, m):
    s, l = run(N, D); t = (s / .0105) % 1; q = np.floor(s / .0105).astype(int); f = shade(r, q, q * 0 + 3); c_ = .5 + .5 * np.sin(t * 6.28); mid = middle(D, m, 1.2) > .4; I = layers(D / m, ((0, 'd81860'), (.55, 'ff4890'), (1, 'ff90c0'))) * (.62 + .42 * c_ + .16 * f)[..., None]; I = over(I, '8c0838', mid * .7); A, B, u, v, k = tiles(N, D, .050, .020, False); edge = A == 0; I = np.where(edge[..., None], hexa('ffd860') * (.6 + .5 * np.clip(1 - np.abs(u) * 2, 0, 1))[..., None], I); return I, np.where(edge, 1.7 - np.abs(u) * 2 - np.abs(v - .5), c_ * .5 + .9 * np.sin(np.clip(D / m, 0, 1) * 2.6))
def sequins(D, N, r, m):
    A, B, u, v, k = tiles(N, D, .060, .052); f = shade(r, A, B); e = np.hypot(u, (v - .5) * .87); t = smooth(r, 60) > .52; I = np.where(t[..., None], hexa('f0a818'), hexa('d82078')) * (.42 + .75 * f)[..., None]; a = np.clip((.50 - e) * 12, 0, 1); I = hexa('200818') * (1 - a[..., None]) + I * a[..., None]; I = over(I, 'ffffff', a * np.clip(1 - np.hypot(u + .16, v - .34) * 6, 0, 1) * (.4 + .6 * (f > .55))); I = over(I, '180810', np.clip((.08 - e) * 16, 0, 1)); return I, a * (1.2 + (f - .5) * 1.6 * (u * 2)) 
def castle(D, N, r, m):
    A, B, u, v, k = tiles(N, D, .115, .070); f = shade(r, A, B); n = smooth(r, 3); I = pick(r, A, B, ('a4a4ae', '8c909c', 'b8b4b0', '80848c')) * (.72 + .34 * n + .16 * f)[..., None]; g = np.maximum(np.clip((np.abs(u) - .455) * 22, 0, 1), np.clip((np.abs(v - .5) - .42) * 14, 0, 1)); I = over(I, '282a30', g); moss = np.clip(smooth(r, 18) - .60, 0, 1) * 4 * g; return over(I, '4c8c30', np.clip(moss, 0, 1)), (1 - g) * (1.4 + n * .8 + f * .5)
def quilt(D, N, r, m):
    P = np.floor((XX + 3) / 27).astype(int), np.floor((YY + 9) / 27).astype(int); fx, fy = ((XX + 3) % 27) / 27 - .5, ((YY + 9) % 27) / 27 - .5; k = (P[0] * 5 + P[1] * 3) % 7; B = np.array([hexa(q) for q in ('e85870', '58b0d8', 'f8c850', '78c078', 'f8f0e0', 'a878d0', 'f08848')])[k]; W = np.array([hexa(q) for q in ('ffe8f0', 'e8f8ff', 'c85020', 'f0ffe0', 'e06080', 'f8e8ff', 'fff0d8')])[k]; t = (P[0] + P[1] * 2) % 4; a = np.where(t == 0, np.hypot((fx * 5) % 1 - .5, (fy * 5) % 1 - .5) < .26, np.where(t == 1, (fx * 5) % 1 < .34, np.where(t == 2, ((fx * 4) % 1 < .3) | ((fy * 4) % 1 < .3), np.hypot(fx, fy) < .22))); I = np.where(a[..., None], W, B); e = np.maximum(np.abs(fx), np.abs(fy)); st = (e > .415) & (e < .45) & (((XX + YY) // 3) % 2 == 0); I = over(I, 'ffffff', st * .9); I = I * np.clip(1.6 - np.clip(e - .44, 0, 1) * 14, .45, 1)[..., None]; A, B2, u, v, q = tiles(N, D, .085, .030, False); I = np.where((D < .030)[..., None], hexa('b03050') * (.85 + .3 * (np.abs(u) < .3))[..., None], I); return I, np.clip((.5 - e) * 5, 0, 1) * 1.6 + (D < .03) * .7 - st * .4
def beads(D, N, r, m):
    A, B, u, v, k = tiles(N, D, .046, .040); C = ('f04060', 'ffffff', 'ffc030', '30b0e8', 'ffffff', '60c850', 'a060e0'); q = np.array([hexa(c_) for c_ in C])[A % 7]; e = np.hypot(u, (v - .5) * .87) * 2; z = np.sqrt(np.clip(1 - e * e, 0, 1)); I = q * (.35 + .75 * z)[..., None]; I = over(I, 'ffffff', np.clip(1 - np.hypot(u + .16, v - .30) * 7, 0, 1) * .9); a = np.clip((1.02 - e) * 6, 0, 1); return hexa('140c18') * (1 - a[..., None]) + I * a[..., None], z * 2.4


# ---- Evangeline Marsh, sews one scale at a time onto costumes for the opera, Leeds ----
big('Animals', lay_layers,
    row_snake=dict(inside=snake, rind='4c3418', wet=.3, bg='0a0806', font='rammettoone'), row_peacock=dict(inside=peacock, rind='0c5838', wet=.2, coat=1, bg='040a08', font='sigmarone'), row_turtle=dict(inside=shell, rind='4c6c20', wet=.3, bg='060a04', font='chango', relief=1), row_monarch=dict(inside=monarch, rind='181014', wet=.35, bg='0a0604', font='sigmarone'))
big('Role playing', lay_layers,
    row_dragon=dict(inside=dragon, rind='581010', wet=.38, coat=.4, relief=1, bg='0a0404', font='chango'), row_castle=dict(inside=castle, rind='50525c', rough=1, wet=.8, coat=0, relief=1, bg='08080a', font='sigmarone'), row_mermaid=dict(inside=mermaid, rind='184c88', wet=.12, coat=1, relief=.9, bg='04080e', font='rammettoone'))
big('Civilisations', lay_layers, row_mosaic=dict(inside=mosaic, rind='8c7c60', rough=.9, wet=.35, bg='0a0806', font='sigmarone', relief=.8))
big('Everyday life', lay_layers,
    row_satin=dict(inside=satin, rind='a81048', rough=.7, wet=.4, coat=.2, bg='0c0408', font='chango', relief=.8), row_sequins=dict(inside=sequins, rind='801048', wet=.10, coat=1, relief=.8, bg='0a0408', font='rammettoone'), row_quilt=dict(inside=quilt, rind='b03050', rough=.9, wet=.8, coat=0, bg='0a080a', font='chango'), row_beads=dict(inside=beads, rind='301838', wet=.10, coat=1, relief=.9, bg='0a060c', font='sigmarone'))
