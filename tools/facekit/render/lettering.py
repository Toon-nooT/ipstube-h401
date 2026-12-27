"""Faces in the manner of famous lettering and of painters, all drawn here: python lettering.py out-folder [face ...]

Nothing is copied from a poster: each has what's typical of it. Needs numpy, scipy and Pillow, and the fonts of FACEKIT_FONTS.
"""
import math
import os
import random
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_fill_holes, distance_transform_edt as edt, gaussian_filter, map_coordinates
from paintings import digit, moved, rgb, soft, W, H, NAMES, FONTS

K = 3


def nr(name): return NAMES.index(name)
def tint(q): return tuple(int(round(v * 255)) for v in rgb(q))
def mask(name, font, wide=226, high=360):
    """The digit K times as large, as yes or no"""
    return np.asarray(Image.fromarray((digit(name, font, wide, high) * 255).astype('uint8')).resize((W * K, H * K), Image.BICUBIC)) > 127
def flat(q): return np.ones((H * K, W * K, 3)) * rgb(q)
def lay(A, M, q): A[M] = rgb(q); return A
def done(A): return np.clip(A, 0, 1).reshape(H, K, W, K, 3).mean((1, 3))
def paper(A, much=.05, seed=3): r = np.random.default_rng(seed); g = gaussian_filter(r.random(A.shape[:2]), 1.2); g = (g - g.mean()) / (g.std() + 1e-6); w = gaussian_filter(r.random(A.shape[:2]), 30); w = (w - w.mean()) / (w.std() + 1e-6); return A * (1 + much * .5 * g + much * .5 * w)[..., None]
def canvas(q): I = Image.new('RGB', (W * K, H * K), tint(q)); return I, ImageDraw.Draw(I)
def pic(I): return np.asarray(I, float) / 255
def shift(M, dx, dy): return np.roll(np.roll(M, int(dy * K), 0), int(dx * K), 1)
def words(d, text, x, y, font, size, q, anchor='mm'): d.text((x * K, y * K), text, tint(q), ImageFont.truetype(os.path.join(FONTS, font + '.ttf'), int(size * K)), anchor=anchor)


def mexico(name, o):
    """Lines that run on from the digit to the edge, as for the games of 1968"""
    M = mask(name, 'fredoka', 170, 300); D = edt(~M) / K; bg, ink = o['prints'][nr(name) % len(o['prints'])]; A = flat(bg); return done(lay(lay(A, (D % 15) < 7.6, ink), M, ink) if not o.get('core') else lay(lay(A, (D % 15) < 7.6, ink), M, o['core']))


def seventies(name, o):
    """Stripes that follow the digit, within it"""
    M = mask(name, 'paytoneone', 240, 384); D = edt(M) / K; bg, *Q = o['prints'][nr(name) % len(o['prints'])]; A = flat(bg); w = o.get('step', 6.4)
    for k, q in enumerate(Q): lay(A, M & (D > k * w), q)
    return done(paper(A, .03))


def bifur(name, o):
    """Half of it is there, and half is only lines: Paris, 1929"""
    M = mask(name, 'archivoblack', 226, 350); Y, X = np.mgrid[0:H * K, 0:W * K] / K; bg, full, thin = o['prints'][nr(name) % len(o['prints'])]; c = X[M].mean() if M.any() else W / 2; left = X < c; lines = (Y % 10) < 4.0; D = edt(M) / K; A = flat(bg); lay(A, M & ~left & (lines | (D < 3.4)), thin); return done(lay(A, M & left, full))


def concert(name, o):
    """Arcs that grow, on a grid of eighths of a turn, as Zurich announced its concerts"""
    bg, ring, ink = o['prints'][nr(name) % len(o['prints'])]; r = random.Random(name + 'arcs'); Y, X = np.mgrid[0:H * K, 0:W * K] / K; e = 1 if nr(name) % 2 else -1; cx, cy = W / 2 + e * 60, H * .60; R, T = np.hypot(X - cx, Y - cy), np.degrees(np.arctan2(Y - cy, X - cx)) % 360; A = flat(bg); w = 7
    lo = 96
    while lo < 480:
        a = r.randrange(0, 360, 45); n = r.choice((90, 135, 180)); lay(A, (R > lo) & (R < lo + w) & ((T - a) % 360 < n), ring); lo += w * 1.55; w *= 1.34
    M = mask(name, 'archivoblack', 200, 290); lay(A, (edt(~M) / K < 10) | binary_fill_holes(M), bg); return done(paper(lay(A, M, ink), .03))


FOUNDRY = [('AbrilFatface', 'FAT FACE', '1810'), ('bevan', 'EGYPTIENNE', '1815'), ('playfairdisplay', 'TRANSITIONAL', '1757'), ('archivoblack', 'GROTESQUE', '1896'), ('rozhaone', 'DIDONE', '1784'), ('AlfaSlabOne', 'ANTIQUE', '1838'), ('yesevaone', 'OLD STYLE', '1530'), ('rye', 'TUSCAN', '1817'), ('Anton', 'GOTHIC CONDENSED', '1850'), ('lobster', 'SCRIPT', '1933'), ('poiretone', 'GEOMETRIC', '1927'), ('playfairdisplay', 'TRANSITIONAL', '1757'), ('AbrilFatface', 'FAT FACE', '1810'), ('bevan', 'EGYPTIENNE', '1815')]


def specimen(name, o):
    """A page from a type founder's book, another letter for each digit"""
    font, kind, year = FOUNDRY[nr(name)]; font = 'righteous' if font == 'poiretone' else font; I, d = canvas('efe3c8'); q = '2a201a'
    for a, w in ((12, 3.4), (18, 1.2)): d.rectangle([a * K, a * K, (W - a) * K, (H - a) * K], outline=tint(q), width=int(w * K))
    words(d, kind, W / 2, 44, 'AbrilFatface' if len(kind) < 13 else 'Anton', 22 if len(kind) < 13 else 20, q); words(d, 'No. ' + (str(nr(name) or 10) if nr(name) < 10 else '12'), W / 2, H - 62, 'playfairdisplay', 22, 'a8281c'); words(d, year, W / 2, H - 36, 'playfairdisplay', 18, q)
    for y in (64, H - 82): d.line([(34 * K, y * K), ((W - 34) * K, y * K)], tint(q), int(1.6 * K)); d.polygon([((W / 2 - 6) * K, y * K), (W / 2 * K, (y - 4) * K), ((W / 2 + 6) * K, y * K), (W / 2 * K, (y + 4) * K)], tint(q))
    A = pic(I); return done(paper(lay(A, mask(name, font, 200, 280), q), .07))


def ransom(name, o):
    """Cut from a newspaper, and stuck on"""
    r = random.Random(name + 'cut'); fonts = ['Anton', 'AbrilFatface', 'bevan', 'archivoblack', 'passionone', 'rozhaone', 'AlfaSlabOne', 'lobster', 'bowlbyone', 'chonburi', 'blackhansans', 'paytoneone', 'Anton', 'archivoblack']; bg, *_ = o['prints'][nr(name) % len(o['prints'])]; I, d = canvas(bg); Q = [('f4ecd8', '1c1a1a'), ('d83028', 'f8f0dc'), ('f4c838', '1c1a1a'), ('1c1a1a', 'f8f0dc'), ('38889c', 'f8f0dc'), ('f0a0b0', '2c1c30')]
    def scrap(x0, y0, x1, y1, q, n=9, j=5): e = [(x0 + (x1 - x0) * k / n, y0 + r.uniform(-j, j)) for k in range(n)] + [(x1 + r.uniform(-j, j), y0 + (y1 - y0) * k / n) for k in range(n)] + [(x1 - (x1 - x0) * k / n, y1 + r.uniform(-j, j)) for k in range(n)] + [(x0 + r.uniform(-j, j), y1 - (y1 - y0) * k / n) for k in range(n)]; fall = Image.new('L', I.size); ImageDraw.Draw(fall).polygon([((x + 5) * K, (y + 7) * K) for x, y in e], 120); I.paste(Image.new('RGB', I.size, (10, 6, 4)), (0, 0), Image.fromarray(gaussian_filter(np.asarray(fall), 5 * K))); d.polygon([(x * K, y * K) for x, y in e], tint(q))
    for _ in range(9):          # Columns of a paper, under it
        x, y, w = r.uniform(-60, W - 40), r.uniform(-30, H - 40), r.uniform(80, 150); scrap(x, y, x + w, y + 110, 'e8dcc0', j=3)
        for k in range(9): d.line([((x + 10) * K, (y + 14 + k * 10) * K), ((x + w - 10 - (30 if k % 4 == 3 else 0)) * K, (y + 14 + k * 10) * K)], tint('9c9280'), int(3.4 * K))
    a, b = Q[nr(name) % len(Q)]; scrap(30, 62, W - 30, H - 62, a); A = pic(I); return done(paper(lay(A, mask(name, fonts[nr(name)], 176, 300), b), .06))


def overprint(name, o):
    """Two inks, and the paper moved in between"""
    M = mask(name, 'Anton', 214, 370); bg, a, b = o['prints'][nr(name) % len(o['prints'])]; A = flat(bg); r = np.random.default_rng(nr(name)); worn = gaussian_filter(r.random((H * K, W * K)), 1.0); worn = 1 - .16 * np.clip((worn - .55) * 9, 0, 1)
    for q, dx, dy in ((a, -13, -9), (b, 13, 9)): m = shift(M, dx, dy).astype(float) * worn; A = A * (1 - m[..., None] * (1 - rgb(q)))
    return done(paper(A, .04))


def albers(name, o):
    """From nothing but squares and quarters of a circle, with a gap between them"""
    # Of each square where its round corner is: 1 top left, 2 top right, 3 bottom left, 4 bottom right, 0 none and . nothing
    G = {'0': ('102', '0.0', '0.0', '0.0', '304'), '1': ('10.', '.0.', '.0.', '.0.', '.0.'), '2': ('102', '..0', '104', '0..', '300'), '3': ('102', '..0', '.00', '..0', '304'), '4': ('0.0', '0.0', '300', '..0', '..0'), '5': ('100', '0..', '302', '..0', '304'), '6': ('102', '0..', '002', '0.0', '304'), '7': ('000', '..0', '.14', '.0.', '.0.'), '8': ('102', '0.0', '000', '0.0', '304'), '9': ('102', '0.0', '300', '..0', '304'), 'colon': ('...', '.o.', '...', '.o.', '...')}
    bg, ink = o['prints'][nr(name) % len(o['prints'])]; I, d = canvas(bg); s, g = 72, 5
    def cell(x, y, c, s):
        if c in '. ': return
        a, b, e, f = x * K, y * K, (x + s - g) * K, (y + s - g) * K; L = (s - g) * K
        if c == 'o': d.ellipse([a, b, e, f], tint(ink))
        elif c == '0': d.rectangle([a, b, e, f], tint(ink))
        else: dx, dy = {'1': (0, 0), '2': (-L, 0), '3': (0, -L), '4': (-L, -L)}[c]; st = {'1': 180, '2': 270, '3': 90, '4': 0}[c]; d.pieslice([a + dx, b + dy, a + dx + 2 * L, b + dy + 2 * L], st, st + 90, tint(ink))
    if name in ('am', 'pm'):
        A = pic(I); return done(lay(A, mask(name, 'archivoblack'), ink))
    if name != 'space':
        for j, row in enumerate(G[name]):
            for i, c in enumerate(row): cell((W - 3 * s + g) / 2 + i * s + (s * .5 if name == '1' else 0), (H - 5 * s + g) / 2 + j * s, c, s)
    return done(paper(pic(I), .03))


def universal(name, o):
    """Drawn with a compass and a ruler, and the lines are there still"""
    M = mask(name, 'righteous', 200, 320); bg, ink, line = o['prints'][nr(name) % len(o['prints'])]; I, d = canvas(bg); ys, xs = np.nonzero(M) if M.any() else (np.array([H * K // 4, H * K * 3 // 4]), np.array([W * K // 4, W * K * 3 // 4])); x0, x1, y0, y1 = xs.min() / K, xs.max() / K, ys.min() / K, ys.max() / K; q = tint(line); w = int(1.8 * K)
    for y in (y0, (y0 + y1) / 2, y1): d.line([(0, y * K), (W * K, y * K)], q, w)
    for x in ((x0 + x1) / 2, 34, W - 34): d.line([(x * K, 0), (x * K, H * K)], q, w)
    A = pic(I); lay(A, M, ink); I = Image.fromarray((A * 255).astype('uint8')); d = ImageDraw.Draw(I); r = (W - 68) / 2; light = tint(o.get('over', 'f4b8a8'))
    for cy in (y0 + r, y1 - r):
        for R in (r, r * .5): d.ellipse([(W / 2 - R) * K, (cy - R) * K, (W / 2 + R) * K, (cy + R) * K], outline=q, width=w)
        d.line([((W / 2 - 9) * K, cy * K), ((W / 2 + 9) * K, cy * K)], q, w); d.line([(W / 2 * K, (cy - 9) * K), (W / 2 * K, (cy + 9) * K)], q, w)
    return done(paper(pic(I), .03))


def fashion(name, o):
    """The cover of a magazine: hairlines, and one digit as large as it goes"""
    bg, ink, small_ = o['prints'][nr(name) % len(o['prints'])]; I, d = canvas(bg); words(d, 'L A   M O D E', W / 2, 36, 'playfairdisplay', 21, small_); d.line([(24 * K, 56 * K), ((W - 24) * K, 56 * K)], tint(small_), int(1.6 * K)); d.line([(24 * K, (H - 52) * K), ((W - 24) * K, (H - 52) * K)], tint(small_), int(1.6 * K)); words(d, ('PRINTEMPS', 'ETE', 'AUTOMNE', 'HIVER')[nr(name) % 4], W / 2, H - 32, 'playfairdisplay', 18, small_); return done(paper(lay(pic(I), mask(name, 'AbrilFatface', 234, 340), ink), .03))


def futurist(name, o):
    """A block that stands in three flat colours, before rays: Italy in the twenties"""
    M = mask(name, 'Anton', 176, 300); M = shift(M, -14, -14); bg, ray, face, side, under = o['prints'][nr(name) % len(o['prints'])]; Y, X = np.mgrid[0:H * K, 0:W * K] / K; e = 1 if nr(name) % 2 else -1; T = np.degrees(np.arctan2(Y - H - 20, X - W / 2 - e * 160)) % 360; A = flat(bg); lay(A, T % 18 < 9, ray)
    S, right, down = (np.zeros_like(M) for _ in range(3))
    for s in range(1, 34 * K, 2): S |= np.roll(np.roll(M, s, 0), s, 1); right |= np.roll(np.roll(M & ~np.roll(M, -2, 1), s, 0), s, 1); down |= np.roll(np.roll(M & ~np.roll(M, -2, 0), s, 0), s, 1)
    edge = S & ~M; near = edt(~right) <= edt(~down); lay(A, edge & near, side); lay(A, edge & ~near, under); return done(paper(lay(A, M, face), .04))


def banknote(name, o):
    """Engraved: a rosette of fine lines, and a digit in shaded lines"""
    ink, bg, red = o['prints'][nr(name) % len(o['prints'])]; I, d = canvas(bg)
    for k in range(12): P = [((W / 2 + (150 + 26 * math.sin(8 * t + k * math.tau / 12)) * math.cos(t) * .82) * K, (H / 2 + (150 + 26 * math.sin(8 * t + k * math.tau / 12)) * math.sin(t) * 1.35) * K) for t in np.linspace(0, math.tau, 700)]; d.line(P, tint(ink), int(1.5 * K))
    for k in range(9): P = [((W / 2 + (84 + 20 * math.sin(6 * t + k * math.tau / 9)) * math.cos(t)) * K, (H / 2 + (84 + 20 * math.sin(6 * t + k * math.tau / 9)) * math.sin(t) * 1.4) * K) for t in np.linspace(0, math.tau, 700)]; d.line(P, tint(red), int(1.3 * K))
    A = pic(I); M = mask(name, 'bevan', 196, 300); far = edt(~M) / K; deep = edt(M) / K; Y, X = np.mgrid[0:H * K, 0:W * K] / K; lay(A, far < 11, bg); lay(A, (far < 4) & ~M, ink); lay(A, shift(M, 5, 6) & ~M & (far > 0), ink); t = np.clip(1.0 - (Y - H * .2) / (H * .6), 0, 1); lay(A, M, bg); lay(A, M & ((Y + X * .35) % 7.5 < 2.2 + 4.2 * (1 - t)), ink); return done(paper(lay(A, M & (deep < 2.4), ink), .05))


# ---- In the manner of painters ----

def kandinsky(name, o):
    """Rings within rings, warm in the digit and cool around it"""
    r = random.Random(name + 'rings'); D = digit(name, 'Anton', 236, 420); n, m = 11, 20; s = W / n; warm = ('e8402c', 'f0a020', 'f8d048', 'e86c50', 'fce8b8', 'd02850', 'f88c30'); cool = ('1c3c6c', '2c6c8c', '385048', '6c98a8', '281c48', '4c7c70', '88a4c0', '3c3468'); I, d = canvas('201c38')
    for j in range(m):
        for i in range(n):
            x, y = i * s, j * s; on = D[int(y):int(y + s), int(x):int(x + s)].mean() > .46; Q = r.sample(warm if on else cool, 4); d.rectangle([x * K, y * K, (x + s) * K, (y + s) * K], tint(Q[0])); cx, cy = x + s / 2, y + s / 2
            for k, q in enumerate(Q[1:]): R = s * (.45 - k * .14) * r.uniform(.92, 1.05); d.ellipse([(cx - R + r.uniform(-1, 1)) * K, (cy - R * r.uniform(.94, 1.04)) * K, (cx + R) * K, (cy + R * r.uniform(.94, 1.04)) * K], tint(q))
    return done(paper(pic(I), .10))


def klimt(name, o):
    """Gold with spirals, and the digit in the pattern of a cloak"""
    r = random.Random(name + 'gold'); g = np.random.default_rng(nr(name)); leaf = gaussian_filter(g.random((H * K, W * K)), 14); leaf = (leaf - leaf.mean()) / leaf.std(); A = flat('c8942c') * (1 + .10 * leaf)[..., None]; I = Image.fromarray((np.clip(A, 0, 1) * 255).astype('uint8')); d = ImageDraw.Draw(I); P = []
    for _ in range(300):
        x, y, R = r.uniform(0, W), r.uniform(0, H), r.uniform(15, 30)
        if all(math.hypot(x - a, y - b) > R + c - 2 for a, b, c in P): P.append((x, y, R)); t0, e = r.uniform(0, 6), r.choice((-1, 1)); d.line([((x + R * t / 14 * math.cos(t0 + e * t)) * K, (y + R * t / 14 * math.sin(t0 + e * t)) * K) for t in np.linspace(.6, 14, 90)], tint(r.choice(('7c4c10', '8c5c18', 'f8e09c'))), int(3.0 * K), joint='curve')
    J, e = canvas('f0d480'); y = 0
    while y < H:
        h, x = r.uniform(18, 40), 0
        while x < W:
            w = r.uniform(12, 30); q = r.choice(('181410', 'f8f0dc', '181410', 'c8c4bc', '303c6c', 'f8f0dc', '9c2c28', '2c6c5c')); e.rectangle([x * K, y * K, (x + w - 1.6) * K, (y + h - 1.6) * K], tint(q))
            if r.random() < .45: a = min(w, h) * .26; e.ellipse([(x + w / 2 - a) * K, (y + h / 2 - a) * K, (x + w / 2 + a) * K, (y + h / 2 + a) * K], tint('e8b838' if q != 'f8f0dc' else '181410'))
            x += w
        y += h
    A = pic(I); M = mask(name, 'bowlbyone', 236, 380); D = edt(~M) / K; A = A * (1 - .5 * gaussian_filter(shift(M, 5, 7).astype(float), 5 * K))[..., None]; lay(A, D < 6, 'f8e4a0'); lay(A, (D < 6) & (D > 3.4), '7c4c10'); A[M] = pic(J)[M]; return done(paper(A, .06))


def delaunay(name, o):
    """Discs in quarters, and in the digit the colours from across the wheel"""
    r = random.Random(name + 'disc'); Y, X = np.mgrid[0:H * K, 0:W * K] / K; dark = ('1c2c68', '6c1c50', '14584c', '3c2070', '8c2030', '20507c', '4c3018'); light = ('f8d040', 'f8a088', 'f8f0d8', 'a8e0d0', 'f88040', 'f8b8d0', 'c8e070'); A = flat('1c2c68'); B = flat('f8d040')
    for cx, cy, R in sorted(((r.uniform(-20, W + 20), y + r.uniform(-30, 30), r.uniform(110, 170)) for y in (40, 170, 300, 440)), key=lambda c: -c[2]):
        D, T = np.hypot(X - cx, Y - cy), np.arctan2(Y - cy, X - cx) + r.uniform(0, 6)
        for k in range(5):
            for z in range(4): m = (D < R * (1 - k * .2)) & (((T % math.tau) // (math.pi / 2)) == z); i = r.randrange(7); lay(A, m, dark[i]); lay(B, m, light[(i + k) % 7])
    M = mask(name, 'blackhansans', 226, 370); A[M] = B[M]; return done(paper(A, .10))


def cutouts(name, o):
    """Leaves cut from painted paper, as in the south of France"""
    r = random.Random(name + 'leaf'); Q = o['prints'][nr(name) % len(o['prints'])]; I, d = canvas(Q[0]); d.rectangle([0, 0, W * K * .5, H * K * .5], tint(Q[1])); d.rectangle([W * K * .5, H * K * .5, W * K, H * K], tint(Q[2]))
    for x, y, a in ((42, 78, -.4), (W - 40, 84, .5), (38, H - 76, -2.6), (W - 44, H - 80, 2.7), (W - 24, H / 2, 1.6), (20, H / 2 + 8, -1.6)):
        q = r.choice(Q[3:]); n, L = 5, r.uniform(84, 108); ux, uy = math.sin(a), -math.cos(a); x, y = x - ux * L * .45, y - uy * L * .45; d.line([(x * K, y * K), ((x + ux * L) * K, (y + uy * L) * K)], tint(q), int(11 * K))
        for k in range(n + 1):
            for e in (-1, 1):
                b = a + e * (1.05 - k * .10); px, py = x + ux * L * (k + .4) / (n + .6), y + uy * L * (k + .4) / (n + .6); l = L * (.40 - .03 * k) * r.uniform(.9, 1.1); tx, ty = px + math.sin(b) * l, py - math.cos(b) * l; d.line([(px * K, py * K), (tx * K, ty * K)], tint(q), int(10 * K)); d.ellipse([(tx - 6.6) * K, (ty - 6.6) * K, (tx + 6.6) * K, (ty + 6.6) * K], tint(q))
    A = pic(I); M = mask(name, 'passionone', 216, 340); A = A * (1 - .38 * gaussian_filter(shift(M, 4, 6).astype(float), 3 * K))[..., None]; return done(paper(lay(A, M, o['ink']), .08))


def cubist(name, o):
    """Seen from many sides at once: facets, each with a light of its own"""
    r = np.random.default_rng(nr(name) + 5); n = 58; P = np.stack([r.uniform(-20, W + 20, n), r.uniform(-20, H + 20, n)], 1); Y, X = np.mgrid[0:H * K, 0:W * K] / K; near = np.argmin((X[..., None] - P[:, 0]) ** 2 + ((Y[..., None] - P[:, 1]) * .8) ** 2, axis=2); a = r.uniform(0, math.tau, n); s = r.uniform(.006, .014, n); G = ((X - P[near, 0]) * np.cos(a[near]) + (Y - P[near, 1]) * np.sin(a[near])) * s[near]; low, high = [np.array([rgb(q) for q in L]) for L in o['tones']]; i, j = r.integers(0, len(low), n), r.integers(0, len(high), n); A = low[i[near]] * (1 + .9 * G)[..., None]; M = mask(name, 'Anton', 224, 390); B = high[j[near]] * (1 + .55 * G)[..., None]
    line = (near != np.roll(near, 3, 1)) | (near != np.roll(near, 3, 0)); A = A * (1 - .45 * gaussian_filter(shift(M, 5, 7).astype(float), 4 * K))[..., None]; A[M] = B[M]; A = np.where(line[..., None], A * .55, A); rim = M & (edt(M) / K < 2.0); A[rim] = A[rim] * .45; return done(paper(A, .12))


def fillmore(name, o):
    """Everything flows, in colours that fight: San Francisco, 1967"""
    M = mask(name, 'chango', 236, 400).astype(float); r = np.random.default_rng(nr(name) + 9); Y, X = np.mgrid[0:H * K, 0:W * K].astype(float); A = gaussian_filter(r.random(M.shape) - .5, 34 * K); B = gaussian_filter(r.random(M.shape) - .5, 34 * K); A, B = A / A.std() * 5 * K, B / B.std() * 7 * K; M = map_coordinates(M, [Y + B, X + A], order=1, mode='nearest') > .5; D = edt(~M) / K; ink, *Q = o['prints'][nr(name) % len(o['prints'])]; w = 13 + 3 * np.sin(Y / K / 31 + X / K / 23); P = flat(Q[0]); k = (D / w).astype(int)
    for i, q in enumerate(Q): lay(P, k % len(Q) == i, q)
    return done(paper(lay(P, M, ink), .04))


def sleeve(name, o):
    """The sleeve of a jazz record: rows of the same digit, and one of them large"""
    bg, dim, ink = o['prints'][nr(name) % len(o['prints'])]; A = flat(bg); small_ = np.asarray(Image.fromarray((mask(name, 'Anton', 226, 380) * 255).astype('uint8')).resize((W * K // 5, H * K // 6), Image.LANCZOS)) > 127; h, w = small_.shape
    for j in range(6):
        for i in range(5): lay(A[j * h:(j + 1) * h, i * w:(i + 1) * w], small_, dim)
    M = mask(name, 'archivoblack', 206, 290); lay(A, edt(~M) / K < 9, bg); return done(paper(lay(A, M, ink), .05))


def bars(name, o):
    """Thirteen bars, as a maker of computers liked it in the seventies"""
    M = mask(name, 'bowlbyone', 236, 344); Y = np.mgrid[0:H * K, 0:W * K][0] / K; bg, ink = o['prints'][nr(name) % len(o['prints'])]; return done(lay(flat(bg), M & (((Y - 68) % 28.7) < 19.5), ink))


def shadow(name, o):
    """Only the shade tells what it is: letters of 1932"""
    M = mask(name, 'Anton', 190, 320); M = shift(M, -8, -8); q, dark = o['prints'][nr(name) % len(o['prints'])]; S = np.zeros_like(M)
    for s in range(1, 22 * K, 2): S |= np.roll(np.roll(M, s, 0), s, 1)
    A = flat(q); fall = gaussian_filter(np.roll(np.roll(S, 6 * K, 0), 7 * K, 1).astype(float), 6 * K); A = A * (1 - .22 * fall)[..., None]; lay(A, S & ~M, dark); return done(paper(lay(A, M, q), .04))


def stamp(name, o):
    """Post, with a digit that gets lighter downwards, as on stamps of the seventies"""
    a, b, ink = o['prints'][nr(name) % len(o['prints'])]; Y, X = np.mgrid[0:H * K, 0:W * K] / K; t = np.clip((Y - 30) / (H - 60), 0, 1)[..., None]; A = flat('2c2a30'); box = (X > 14) & (X < W - 14) & (Y > 14) & (Y < H - 14); lay(A, box, 'f8f4ea')
    for c, n, along in ((14, 25, 0), (H - 14, 25, 0), (14, 15, 1), (W - 14, 15, 1)):
        L, C2, Z = (X, Y, W) if along == 0 else (Y, X, H); m = 13 if along == 0 else 25; s = (Z - 28) / m; u = (L - 14) % s - s / 2; lay(A, np.hypot(u, C2 - c) < 5.6, '2c2a30')
    inner = (X > 30) & (X < W - 30) & (Y > 30) & (Y < H - 30); G = rgb(a) * (1 - t) + rgb(b) * t; A = np.where(inner[..., None], G, A); M = mask(name, 'archivoblack', 176, 280); M = shift(M, 0, -10); A = np.where(M[..., None], rgb(ink) * (1 - .18 * t), A); I = Image.fromarray((np.clip(A, 0, 1) * 255).astype('uint8')); words(ImageDraw.Draw(I), 'post', W / 2, H - 50, 'archivoblack', 23, ink); return done(paper(pic(I), .03))


def memphis(name, o):
    """Milan, 1981: dots, zigzags and steps, and none of it goes together"""
    r = random.Random(name + 'milan'); bg, ink, side = o['prints'][nr(name) % len(o['prints'])]; I, d = canvas(bg); Q = [q for q in ('f86c8c', '28b4b0', 'f8c828', '3c50b8', 'f87c3c', '181818', 'f8f4ec') if q != bg]
    for x, y in ((40, 48), (W - 50, 60), (30, H / 2 + 20), (W - 30, H / 2 - 10), (48, H - 56), (W - 48, H - 50), (W / 2 + 10, 26), (W / 2, H - 24)):
        q, k, a = tint(r.choice(Q)), r.randrange(5), r.uniform(0, 6)
        if k == 0: d.line([((x + (i - 3) * 13 * math.cos(a) - (i % 2 * 2 - 1) * 8 * math.sin(a)) * K, (y + (i - 3) * 13 * math.sin(a) + (i % 2 * 2 - 1) * 8 * math.cos(a)) * K) for i in range(7)], q, 6 * K, joint='curve')
        elif k == 1: d.ellipse([(x - 24) * K, (y - 24) * K, (x + 24) * K, (y + 24) * K], q); [d.ellipse([(x + u - 3) * K, (y + v - 3) * K, (x + u + 3) * K, (y + v + 3) * K], tint(bg)) for u in (-12, 0, 12) for v in (-12, 0, 12)]
        elif k == 2: d.polygon([((x + 30 * math.cos(a + i * math.tau / 3)) * K, (y + 30 * math.sin(a + i * math.tau / 3)) * K) for i in range(3)], q)
        elif k == 3: d.pieslice([(x - 30) * K, (y - 30) * K, (x + 30) * K, (y + 30) * K], math.degrees(a), math.degrees(a) + 180, q)
        else: [d.rectangle([(x - 26 + i * 12) * K, (y - 20) * K, (x - 20 + i * 12) * K, (y + 20) * K], q) for i in range(5)]
    A = pic(I); M = mask(name, 'bowlbyone', 196, 300); S = np.zeros_like(M); Y, X = np.mgrid[0:H * K, 0:W * K] / K
    for s in range(1, 13 * K, 2): S |= np.roll(np.roll(M, s, 0), s, 1)
    lay(A, edt(~(M | S)) / K < 5, bg); lay(A, S & ~M, side); lay(A, S & ~M & ((X + Y * 1.0) % 9 < 3.4), bg); return done(paper(lay(A, M, ink), .03))


def fields(name, o):
    """Fields of one colour that float, with a digit made of light"""
    Q = o['prints'][nr(name) % len(o['prints'])]; r = np.random.default_rng(nr(name) + 3); Y, X = np.mgrid[0:H * K, 0:W * K] / K; A = flat(Q[0]); cloud = gaussian_filter(r.random(A.shape[:2]), 16 * K); cloud = (cloud - cloud.mean()) / cloud.std(); rough = gaussian_filter(r.random(A.shape[:2]), 4 * K); rough = (rough - rough.mean()) / rough.std()
    for (y0, y1), q in zip(((26, 216), (232, 330), (346, 456)), Q[1:]): E = np.minimum(np.minimum(X - 22, W - 22 - X), np.minimum(Y - y0, y1 - Y)) + 2.6 * rough; m = np.clip(E / 9, 0, 1) * (.88 + .06 * cloud); A = A * (1 - m[..., None]) + rgb(q) * m[..., None]
    M = mask(name, 'archivoblack', 176, 300).astype(float); m = np.clip(gaussian_filter(M, 2.6 * K) * 1.15 - .05, 0, 1) * (.93 + .05 * rough); glow = gaussian_filter(M, 15 * K) * .35; A = A + (rgb(Q[-1]) - A) * np.clip(glow, 0, 1)[..., None]; return done(paper(A * (1 - m[..., None]) + rgb(Q[-1]) * m[..., None], .05))


FACES = {
    'type_mexico': (mexico, dict(prints=(('f8f4ea', '181418'), ('f0c8d8', 'c81c5c'), ('d8ecf0', '1450a0'), ('f8e4b0', 'd84c18')))),
    'type_seventies': (seventies, dict(prints=(('3c2014', 'a83c1c', 'e87820', 'f8b838', 'fcecc0', '3c2014'), ('f4e4c0', '5c2c14', 'c84c1c', 'f09428', 'f8cc50', '5c2c14'), ('184c4c', '0c2c30', 'e06c28', 'f4b040', 'fcf0d0', '184c4c')))),
    'type_bifur': (bifur, dict(prints=(('f0e8d8', '181818', 'd83828'), ('20304c', 'f0e8d8', 'f0a838'), ('d84830', '181818', 'f8ecd4'), ('a8c4bc', '181818', 'd83828')))),
    'type_concert': (concert, dict(prints=(('e8e4d8', '181818', 'd82818'), ('d83020', 'f4ece0', '181418'), ('2c3c58', 'a8bccc', 'f8f4e8'), ('e8b428', '181818', 'c82818')))),
    'type_specimen': (specimen, {}),
    'type_ransom': (ransom, dict(prints=(('a08058',), ('6c7c78',), ('8c5444',)))),
    'type_overprint': (overprint, dict(prints=(('f8f2e2', 'f04c3c', '28a0b8'), ('f8f2e2', 'f8c020', 'd83c78'), ('f8f2e2', '40b078', 'f07c3c'), ('f8f2e2', '3c70c8', 'f0a030')))),
    'type_albers': (albers, dict(prints=(('f4f0e6', 'c81c20'), ('c81c20', 'f4f0e6'), ('f0b828', '181818'), ('24386c', 'f4f0e6')))),
    'type_compass': (universal, dict(prints=(('f0e8d4', 'd03020', '28587c'), ('f0e8d4', '1c1c20', 'c84028'), ('e8dcc0', '20508c', 'b83020')))),
    'type_fashion': (fashion, dict(prints=(('f4b8c4', '181418', '181418'), ('f4f0e8', 'c81828', '181418'), ('181418', 'f8f0e4', 'e8c070'), ('b8d4d8', '181418', '181418')))),
    'type_futurist': (futurist, dict(prints=(('f0a030', 'e86c28', 'f8f0dc', 'c02c24', '301c2c'), ('2c7c88', '1c5c70', 'f8d040', 'e05028', '28182c'), ('e0dcc8', 'c8c0a8', 'd82c24', '203c60', '141c30'), ('7c2c48', '5c1c3c', 'f4b8a0', 'f08838', '2c1428')))),
    'type_banknote': (banknote, dict(prints=(('1c4c3c', 'e4ecd8', 'a8506c'), ('5c2440', 'f0e4e0', '5c7c98'), ('24386c', 'e4e8ec', 'b87038'), ('6c3818', 'f4e8d0', '4c8078')))),
    'type_fillmore': (fillmore, dict(prints=(('f8e040', 'e02860', '3c1c8c'), ('f86820', '1c8c50', '20205c'), ('f8f0d0', 'e0301c', '2c50b8'), ('f890c0', '5c1c84', 'e85018')))),
    'type_sleeve': (sleeve, dict(prints=(('183c78', '28549c', 'f8f0dc'), ('e8dcc0', 'd0c09c', 'c82c20'), ('201c20', '3c3438', 'f0a830'), ('b83020', '982418', 'f8ecd4')))),
    'type_bars': (bars, dict(prints=(('f4f4f0', '1c54b0'), ('14181c', '3cb8e8'), ('f4e8d0', 'c83c24'), ('18342c', '90d8a0')))),
    'type_shade': (shadow, dict(prints=(('f4ece0', '3c3834'), ('f0b838', '8c3c18'), ('88c4c0', '1c4c5c'), ('e87c68', '6c1c2c')))),
    'type_stamp': (stamp, dict(prints=(('e8502c', 'f8b848', 'fcf8ee'), ('1c5ca8', '88c8e0', 'fcf8ee'), ('1c7c58', 'b8d870', 'fcf8ee'), ('7c3488', 'f098b0', 'fcf8ee')))),
    'type_memphis': (memphis, dict(prints=(('f8d8dc', '181818', 'f86c8c'), ('c8ece4', 'f8503c', '181818'), ('f8f0d0', '3c50b8', '181818'), ('f8c828', '181818', 'f8f4ec')))),
    'manner_fields': (fields, dict(prints=(('5c1418', 'a82420', 'd8501c', '7c1820', 'fce0a0'), ('1c2040', '28407c', '3c6c8c', '20284c', 'f8e4c0'), ('8c5410', 'e8a020', 'f0c848', 'd87818', 'fffae8'), ('1c2c20', '2c5838', '80843c', '244028', 'f4eccc')))),
    'manner_rings': (kandinsky, {}), 'manner_gold': (klimt, {}), 'manner_discs': (delaunay, {}),
    'manner_cutouts': (cutouts, dict(ink='fcf8ec', prints=(('f0a820', '2858a8', 'e8508c', '2c8c58', 'd83020', '181830'), ('e84c34', 'f4c038', '3c90b8', '20386c', '388c50', 'f088a8'), ('3c9c88', 'e86c98', '2c3c90', 'f8c840', 'e04828', '182048')))),
    'manner_facets': (cubist, dict(tones=(('4c4434', '6c5c40', '383c40', '5c6058', '7c6444', '2c2c30'), ('f0d8a0', 'e8c078', 'f8ecc8', 'd8a860', 'c8ccb8')))),
    'manner_guitar': (cubist, dict(tones=(('1c3458', '28507c', '182440', '3c6c8c', '30406c', '204858'), ('f8b850', 'f07c48', 'f8dca0', 'e85c50', 'f8c8b0')))),
}

if __name__ == '__main__':
    to, only = sys.argv[1], sys.argv[2:]
    for face, (how, o) in FACES.items():
        if only and face not in only: continue
        os.makedirs(os.path.join(to, face), exist_ok=True)
        for name in NAMES: Image.fromarray((np.clip(how(name, o), 0, 1) * 255).round().astype('uint8')).convert('RGBA').save(os.path.join(to, face, name + '.png'))
        print(face, flush=True)
