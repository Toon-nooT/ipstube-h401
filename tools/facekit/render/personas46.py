"""Digits as places seen from above: roads, rivers, tracks and gardens that follow their shape (see personas44.py)"""
from personas45 import *


def middle(D, m, wide=2.2):
    """How close to the line that runs through the middle of the strokes, 0 to 1"""
    gy, gx = np.gradient(D * UNIT); a = (np.hypot(gy, gx) < .80) & (D > m * .42); S = a.astype(float)
    for _ in range(int(wide)): P = np.pad(S, 1); S = np.maximum.reduce([S, P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]])
    P = np.pad(S, 1); return (S * 2 + P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 6


def along(N, long_=.12):
    """Goes from 0 to 1 again and again along the strokes"""
    dy, dx = N[..., 0] - YY, N[..., 1] - XX; l = np.hypot(dy, dx) + 1e-6; return (np.abs((YY * dx - XX * dy) / l) / UNIT / long_) % 1


def dashes(D, m, gap=.17, long_=.050, wide=2.2):
    """The same line, broken into pieces about this far apart"""
    a = middle(D, m, wide); P = np.argwhere(a > .95); out = []; near = np.full((PH, PW), 9e9)
    if not len(P): return a
    p = P[0]
    while True:         # Each time the nearest one that's far enough from all before
        out.append(p); near = np.minimum(near, (YY - p[0]) ** 2 + (XX - p[1]) ** 2); d = near[P[:, 0], P[:, 1]]; ok = d > (gap * UNIT) ** 2
        if not ok.any() or len(out) > 60: break
        Q = P[ok]; p = Q[np.argmin((Q[:, 0] - p[0]) ** 2 + (Q[:, 1] - p[1]) ** 2)]
    return a * np.clip(long_ * UNIT - np.sqrt(near) + .5, 0, 1)


def line(I, D, at, q, wide=.006, soft=.004): return over(I, q, np.clip((wide - np.abs(D - at)) / soft + .5, 0, 1))


def road(D, N, r, m):
    n = smooth(r, 2.5); I = np.where((D < .022)[..., None], hexa('4c9c38') * (.7 + .5 * n)[..., None], hexa('54565f') * (.80 + .34 * n)[..., None]); I = line(I, D, .040, 'f0f0e8', .005); return over(I, 'ffd030', dashes(D, m)), n * .5 + (D < .022) * .8
def race(D, N, r, m):
    n = smooth(r, 2.5); k = along(N, .085) < .5; I = np.where((D < .030)[..., None], np.where(k[..., None], hexa('e82028'), hexa('f8f8f4')), hexa('505260') * (.80 + .34 * n)[..., None]); s = smooth(r, 20) * np.clip(1 - np.abs(D - m * .7) / (m * .3), 0, 1); return over(I, '0c0c10', np.clip(s - .35, 0, 1) * 1.1), n * .4 + (D < .030) * .9
def lanes(D, N, r, m):
    n = smooth(r, 2); I = hexa('c84028') * (.84 + .28 * n)[..., None]; w = max(m / 4.2, .026); k = np.abs(((D - .010) / w + .5) % 1 - .5) * w; I = over(I, 'fff4e8', np.clip((.0052 - k) / .003 + .5, 0, 1)); return I, n * .7
def river(D, N, r, m):
    n = smooth(r, 3); k = D + (smooth(r, 13) - .5) * .030; I = layers(k, ((0, '2c7428'), (.034, '58a838'), (.040, 'd8b870'), (.052, 'e8d090'), (.056, '58c0d8'), (.085, '2890c8'), (.2, '1468a8'))); w = np.clip(np.sin((k * 330) + smooth(r, 24) * 12) - .72, 0, 1) * 2 * (k > .062); I = over(I, 'd0f4ff', w * .55); H = np.where(k < .040, n * 1.4, w * .3)
    for p in spread(r, np.where(k < .034, D + 1e-4, 0), 1e-3, .05, .070, 90): R = r.uniform(3.2, 6.2); e = np.hypot(YY - p[0], XX - p[1]) / R; a = np.clip((1 - e) * R * .7, 0, 1); I = over(I, ('1c5c24', '347c2c', '205028')[r.integers(3)], a); I = over(I, '78c048', np.clip(1 - np.hypot(YY - p[0] + R * .3, XX - p[1] + R * .3) / (R * .5), 0, 1) * .6); H = np.maximum(H, 2.4 * np.sqrt(np.clip(1 - e * e, 0, 1)))
    return I, H
def pool(D, N, r, m):
    w = smooth(r, 9) + smooth(r, 5) * .5; c1 = np.clip(1 - np.abs(((w * 3.2) % 1) - .5) * 5, 0, 1); t = ((XX % 9 < 1) | (YY % 9 < 1)); I = np.where((D < .032)[..., None], np.where(t[..., None], hexa('b8c4c8'), hexa('f4f8f8')), hexa('28b8e0') * (.86 + .2 * (1 - t))[..., None]); I = over(I, 'e0fcff', c1 * (D > .032) * .60); I = line(I, D, .035, '1470a8', .004); a = middle(D, m, 1.5) * (D > .032); k = dashes(D, m, .062, .016, 1.5) > .5; I = np.where((a > .5)[..., None], np.where(k[..., None], hexa('f03838'), hexa('ffffff')), I); return I, np.where(D < .032, .9 - t * .4, c1 * .3) + (a > .5) * .9
def zen(D, N, r, m):
    n = smooth(r, 2); P = spread(r, D, m * .62, 9, .40, 4); E = np.full((PH, PW), 9.)
    for p in P: E = np.minimum(E, np.hypot((YY - p[0]) / UNIT * 1.15, (XX - p[1]) / UNIT) - m * .34)
    k = np.minimum(D, np.clip(E, 0, 9) + .012 * 0) ; s = .5 + .5 * np.sin(k * 260); I = layers(s, ((0, 'a89878'), (.5, 'd8ccb0'), (1, 'f4ecd8'))) * (.92 + .14 * n)[..., None]; H = s * 1.1 + n * .25
    a = np.clip(-E * UNIT * .8, 0, 1); q = np.clip(-E / (m * .34), 0, 1); g = smooth(r, 6); I = I * (1 - a[..., None]) + (hexa('585c64') * (.62 + .6 * g)[..., None]) * a[..., None]; ring = np.clip(1 - np.abs(E - .012) / .012, 0, 1); I = over(I, '58903c', ring * .85); return I, np.where(a > .5, 1.2 + 2.6 * np.sqrt(q), H)
def isle(D, N, r, m):
    k = D / m + (smooth(r, 11) - .5) * .20 + (smooth(r, 5) - .5) * .08; n = smooth(r, 3); I = bands(k, ((-9, '1468b0'), (.05, '30a8d8'), (.13, '80e0e0'), (.20, 'f4dc98'), (.32, '78c048'), (.50, '3c8c34'), (.68, '8c7450'), (.82, 'b0a090'), (.93, 'ffffff')), .02); I = I * (.88 + .22 * n)[..., None]; return I, np.clip(k - .2, 0, 1) * 3.4 + n * .3
def finger(D, N, r, m):
    k = D + (smooth(r, 40) - .5) * .10 + (smooth(r, 15) - .5) * .016; s = np.sin(k * 215); g = smooth(r, 5); I = np.where((np.clip(s * 2.2 + .5, 0, 1) > .5)[..., None], hexa('50f0c0'), hexa('062420')); a = np.clip(s * 2.2 + .5, 0, 1) * (.70 + .5 * g); return hexa('062420') * (1 - a[..., None]) + hexa('58ffd0') * a[..., None], a * .8
def maze(D, N, r, m):
    n = smooth(r, 2.5); w = max(m / 2.6, .036); k = (D / w) % 1; ringi = np.floor(D / w); hedge = (k < .42) & (D < m * .98); g1, g2, w1, w2 = (cells(r, N, D, q) for q in (.46, .52, .40, .44)); gap = (np.where(ringi % 2 == 1, g1, g2) < 13) & (ringi > 0); spoke = (np.where(ringi % 2 == 1, w1, w2) < 4.5) & ((D / w) % 1 > .3) & (D < m * .92); H_ = (hedge & ~gap) | spoke; I = np.where(H_[..., None], hexa('348c30') * (.55 + .85 * n)[..., None], hexa('e0cc98') * (.84 + .22 * smooth(r, 2))[..., None]); return I, np.where(H_, 2.0 + n * 1.2, n * .3)
def runway(D, N, r, m):
    n = smooth(r, 3); I = hexa('343a4c') * (.80 + .4 * n)[..., None]; H = n * .4; a = dashes(D, m, .19, .058, 3); I = over(I, 'e8ecf0', a); g = along(N, .072); d1 = np.hypot((g - .5) * .072, D - .024) / .0105; I = over(I, '4090ff', np.clip(1.25 - d1 * .55, 0, 1) * .5); I = over(I, 'd0ecff', np.clip((1 - d1) * 3, 0, 1)); d2 = np.hypot((g - .5) * .072, D - .058) / .007; return over(I, 'ffd060', np.clip((1.1 - d2) * 2, 0, 1) * (m > .09)), H
def pitch(D, N, r, m):
    n = smooth(r, 2); s = np.floor((UP + 1.0) / .17) % 2; I = np.where((s > 0)[..., None], hexa('38a83c'), hexa('2c8c34')) * (.80 + .36 * n)[..., None]; I = line(I, D, .034, 'ffffff', .0065); I = over(I, 'ffffff', np.clip((.0065 - np.abs(UP + .02)) / .004 + .5, 0, 1) * (D > .034)); return I, n * 1.0
def lily(D, N, r, m):
    n = smooth(r, 14); I = layers(D + (n - .5) * .02, ((0, '3c6c2c'), (.016, '58902c'), (.024, '184c50'), (.2, '0c3040'))); w = np.clip(np.sin(smooth(r, 30) * 30) - .8, 0, 1) * 3 * (D > .03); I = over(I, '80c8c0', w * .4); H = w * .2
    for p in spread(r, D, .040, 9, .105, 80):
        R = r.uniform(.034, .058) * UNIT; e = np.hypot(YY - p[0], XX - p[1]) / R; f = (np.arctan2(YY - p[0], XX - p[1]) - r.random() * 6.28) % 6.28; a = np.clip((1 - e) * R * .7, 0, 1) * (f > .5) * (D > .024); I = over(I, ('58b040', '409838', '78c850')[r.integers(3)], a); I = over(I, 'b8e888', a * np.clip(1 - np.abs(((f * 1.6) % 1) - .5) * 9, 0, 1) * .5); H = np.where(a > .5, 1 + e * .4, H)
    return I, H


# ---- Wilhelmina Aas, draws maps from a balloon, Voss ----
big('Travel', lay_layers,
    from_road=dict(inside=road, rind='3c8030', rough=1, wet=.7, coat=0, bg='060a06', font='sigmarone', bits=('taxi', 'bus', 'delivery_truck', 'automobile', 'motorcycle', 'fire_engine'), size=.22, gap=.44, many=3),
    from_runway=dict(inside=runway, rind='181c28', rough=.8, wet=.5, glow=.35, bg='04060c', font='passionone', bits=('airplane', 'small_airplane', 'helicopter'), size=.24, gap=.7, many=1),
    from_river=dict(inside=river, rind='2c6c28', rough=1, wet=.3, bg='060a08', font='chango', bits=('canoe', 'duck', 'sailboat', 'swan', 'fish', 'beaver'), size=.21, gap=.50, many=2, relief=.9),
    from_island=dict(inside=isle, rind='1468b0', wet=.5, bg='040a12', font='sigmarone', relief=1))
big('Sport', lay_layers,
    from_circuit=dict(inside=race, rind='d82028', wet=.5, bg='0a0608', font='rammettoone', bits=('racing_car',), size=.24, gap=.46, many=3),
    from_track=dict(inside=lanes, rind='a83018', rough=.9, wet=.7, coat=0, bg='0a0606', font='sigmarone', bits=('running_shoe', '1st_place_medal', 'stopwatch'), size=.22, gap=.8, many=1),
    from_pool=dict(inside=pool, rind='d8e4e8', wet=.12, coat=1, bg='040a10', font='chango', bits=('ring_buoy', 'goggles', 'duck', 'sailboat'), size=.21, gap=.6, many=2),
    from_pitch=dict(inside=pitch, rind='246c2c', rough=1, wet=.8, coat=0, bg='060a06', font='passionone', bits=('soccer_ball',), size=.17, gap=.9, many=1))
big('Nature', lay_layers,
    from_zen=dict(inside=zen, rind='6c5c44', rough=.9, wet=.8, coat=0, bg='0a0908', font='sigmarone', relief=.9),
    from_pond=dict(inside=lily, rind='345c28', wet=.2, coat=1, bg='040a0a', font='chango', bits=('lotus', 'frog', 'hibiscus', 'turtle'), size=.19, gap=.36, many=4),
    from_maze=dict(inside=maze, rind='2c6c28', rough=1, wet=.8, coat=0, relief=1, bg='080a06', font='sigmarone'))
big('Everyday life', lay_layers, finger_print=dict(inside=finger, rind='0c3830', wet=.4, glow=.45, bg='040a0a', font='chango'))
