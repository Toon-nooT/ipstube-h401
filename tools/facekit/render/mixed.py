"""Faces with something else on each digit: python mixed.py folder-with-paintings out-folder [face ...]

arcade: another old game each, drawn here in large pixels, without names or anybody's figures. The galleries: another famous painting each, in a
frame. Those are listed in PAINTINGS.md, and all are in the public domain. Needs what cinema.py needs.
"""
import math
import os
import random
import sys
import numpy as np
from PIL import Image, ImageDraw
from paintings import NAMES, H, W, rgb
from lettering import K, done, lay, mask, nr, shift
from cinema import ROWS, X, Y, cast, edt

PW, PH, P = 54, 96, 5          # A game has this many pixels, and each is that large


# ---- Games ----

def q(s): return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
def start(c): I = Image.new('RGB', (PW, PH), q(c)); return I, ImageDraw.Draw(I)
def cells(name): return [(i, j) for j, row in enumerate(ROWS[name].split()) for i, c in enumerate(row) if c == '1']
def bits(d, x, y, rows, c):
    for j, r in enumerate(rows):
        for i, b in enumerate(r):
            if b != '.' and b != ' ': d.point((x + i, y + j), q(c) if isinstance(c, str) else q(c[b]))
def big(d, name, x, y, s, c, high=None):
    for i, j in cells(name): d.rectangle([x + i * s, y + j * (high or s), x + i * s + s - 1, y + j * (high or s) + (high or s) - 1], q(c))


def maze(name):
    I, d = start('000008'); on = np.zeros((PH, PW), bool)
    for i, j in cells(name): on[20 + j * 8:28 + j * 8, 7 + i * 8:15 + i * 8] = True
    edge = on & ~(np.roll(on, 1, 0) & np.roll(on, -1, 0) & np.roll(on, 1, 1) & np.roll(on, -1, 1)); wide = on.copy()
    for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)): wide |= np.roll(on, b, a)
    for y, x in zip(*np.nonzero(on)): d.point((int(x), int(y)), q('2038c8'))
    for y, x in zip(*np.nonzero(edge)): d.point((int(x), int(y)), q('a0c0ff'))
    d.rectangle([1, 1, PW - 2, PH - 2], outline=q('2c50f0')); d.rectangle([3, 3, PW - 4, PH - 4], outline=q('2c50f0'))
    for y in (10, 15, 82, 87):
        for x in range(7, PW - 6, 5): d.point((x, y), q('ffd8b0'))
    d.rectangle([4, 8, 24, 17], q('000008')); d.pieslice([9, 8, 18, 17], 35, 325, q('ffe020')); [d.point((x, 12), q('ffd8b0')) for x in range(20, 28, 4)]
    for x, c in ((29, 'ff5088'), (40, '40e0f0')): bits(d, x, 80, ('..oooo..', '.oooooo.', 'owwoowwo', 'owkoowko', 'oooooooo', 'oooooooo', 'oooooooo', 'o.oo.oo.'), dict(o=c, w='ffffff', k='1830c0'))
    return I


def block(d, x, y, s, c): a = np.array(q(c)); d.rectangle([x, y, x + s - 1, y + s - 1], tuple(a)); d.line([(x, y + s - 1), (x, y), (x + s - 1, y)], tuple(np.minimum(a + 70, 255))); d.line([(x + s - 1, y + 1), (x + s - 1, y + s - 1), (x + 1, y + s - 1)], tuple(a * 6 // 10))
def blocks(name):
    r = random.Random(name + 'fall'); I, d = start('10101c'); C = ('f04848', 'f8a020', 'f8e040', '40c860', '38b8f0', '4860f0', 'b050e0')
    for x in range(3, PW, 8): d.line([(x, 0), (x, PH)], q('1c1c2c'))
    for y in range(4, PH, 8): d.line([(0, y), (PW, y)], q('1c1c2c'))
    for i, j in cells(name): block(d, 7 + i * 8, 24 + j * 8, 8, C[(j * 2 + i // 2 + nr(name)) % 7])
    for i in range(6): [block(d, 3 + i * 8, 84 + j * 8, 8, r.choice(C)) for j in range(2) if (i, j) != (4, 0)]
    for i, j in ((2, 0), (3, 0), (4, 0), (3, 1)): block(d, 3 + i * 8, 4 + j * 8, 8, 'b050e0')
    return I


def invaders(name):
    I, d = start('020208'); A = ('..o..o..', '...oo...', '..oooo..', '.o.oo.o.', 'oooooooo', 'o.oooo.o', 'o.o..o.o', '...oo...'); B = ('...oo...', '..oooo..', '.oooooo.', 'oo.oo.oo', 'oooooooo', '.o.oo.o.', 'o......o', '.o....o.')
    for j, (s, c) in enumerate(((A, 'f050c0'), (B, '50d8f0'))): [bits(d, 4 + i * 12, 4 + j * 10, s, c) for i in range(4)]
    big(d, name, 7, 25, 8, '50f050', 7)
    for x in (4, 23, 42): d.rectangle([x, 79, x + 7, 83], q('f8a030')); d.rectangle([x + 2, 82, x + 5, 83], q('020208'))
    bits(d, 22, 88, ('....o....', '...ooo...', '.ooooooo.', 'ooooooooo', 'ooooooooo'), '50f050'); d.line([(26, 84), (26, 86)], q('ffffff')); d.line([(36, 73), (35, 75)], q('ffffff')); d.line([(35, 75), (36, 77)], q('ffffff')); return I


def bricks(name):
    I, d = start('14142c'); C = ('f04040', 'f87828', 'f8c828', '58c848', '30b0e0', '4868f0', 'a850e0'); d.rectangle([0, 0, PW - 1, 2], q('8890a8')); d.rectangle([0, 0, 1, PH], q('8890a8')); d.rectangle([PW - 2, 0, PW - 1, PH], q('8890a8'))
    for i, j in cells(name): x, y = 7 + i * 8, 12 + j * 8; [(d.rectangle([x, y + k * 4, x + 6, y + k * 4 + 2], q(C[j])), d.line([(x, y + k * 4), (x + 6, y + k * 4)], tuple(min(v + 60, 255) for v in q(C[j])))) for k in (0, 1)]
    d.rectangle([19, 88, 35, 90], q('e0e4f0')); d.rectangle([19, 88, 21, 90], q('f04040')); d.rectangle([33, 88, 35, 90], q('f04040')); d.rectangle([38, 76, 40, 78], q('ffffff')); [d.point((40 + k * 2, 80 - 0 + k * 2), q('606888')) for k in range(1, 4)]; return I


def road(name):
    I, d = start('18181c'); d.rectangle([0, 0, PW, 9], q('30a040')); d.rectangle([0, 10, PW, 31], q('2050c0')); d.rectangle([0, 86, PW, PH], q('30a040')); d.rectangle([0, 32, PW, 36], q('8850c0'))
    for x, y, w in ((-4, 12, 24), (28, 12, 20), (8, 22, 30), (46, 22, 14)): d.rectangle([x, y, x + w, y + 6], q('a06838')); d.line([(x, y + 1), (x + w, y + 1)], q('c89058')); d.rectangle([x + w - 1, y + 1, x + w, y + 5], q('e0b888'))
    for y in (53, 70): [d.line([(x, y), (x + 4, y)], q('d0d0d0')) for x in range(1, PW, 9)]
    for x, y, c, e in ((2, 40, 'f0c020', 1), (38, 43, 'f04040', 0), (30, 57, '40c0f0', 1), (4, 75, 'f060b0', 0), (40, 75, 'f8f8f8', 1)): d.rectangle([x, y, x + 12, y + 6], q(c)); d.rectangle([x + 3, y + 1, x + 9, y + 5], q('203048')); [d.rectangle([x + k, y + m, x + k + 2, y + m], q('000000')) for k in (1, 9) for m in (-1, 7)]
    bits(d, 24, 87, ('o..oo..o', 'oo.oo.oo', '.oooooo.', '.owoowo.', '..oooo..', '.oooooo.', 'oo.oo.oo', 'o......o'), dict(o='90f050', w='181818'))
    on = np.zeros((PH, PW), bool)
    for i, j in cells(name): on[20 + j * 8:28 + j * 8, 7 + i * 8:15 + i * 8] = True
    rim = on.copy()
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): rim |= np.roll(np.roll(on, a, 0), b, 1)
    A = np.asarray(I).copy(); A[rim] = q('101014'); A[on] = q('fff8d8'); return Image.fromarray(A)


def snake(name):
    I, d = start('98b858'); d.rectangle([2, 2, PW - 3, PH - 3], outline=q('28381c')); d.rectangle([3, 3, PW - 4, PH - 4], outline=q('28381c')); d.line([(3, 14), (PW - 4, 14)], q('28381c')); bits(d, 7, 6, ('ooo.ooo.ooo', 'o.o.o.o.o.o', 'o.o.o.o.o.o', 'o.o.o.o.o.o', 'ooo.ooo.ooo'), '28381c'); D = cells(name)
    for i, j in D:
        x, y = 7 + i * 8, 24 + j * 8; d.rectangle([x, y, x + 6, y + 6], q('28381c')); d.point((x + 3, y + 3), q('98b858')); d.point((x + 2, y + 2), q('5c7838'))
        if (i + 1, j) in D: d.rectangle([x + 7, y + 1, x + 7, y + 5], q('28381c'))
        if (i, j + 1) in D: d.rectangle([x + 1, y + 7, x + 5, y + 7], q('28381c'))
    if D: x, y = 7 + D[0][0] * 8, 24 + D[0][1] * 8; d.rectangle([x + 1, y + 1, x + 2, y + 2], q('98b858')); d.rectangle([x - 3, y + 2, x - 1, y + 2], q('28381c'))
    d.rectangle([42, 84, 45, 87], q('28381c')); d.point((43, 83), q('28381c')); return I


def jump(name):
    I, d = start('68a8f8')
    for x, y in ((4, 6), (34, 12)): bits(d, x, y, ('....oooo....', '..oooooooo..', '.oooooooooo.', 'oooooooooooo', '.oooooooooo.'), 'ffffff')
    d.ellipse([-10, 70, 22, 110], q('38a848')); d.rectangle([0, 86, PW, PH], q('c06830'))
    for y in (86, 91): [d.rectangle([x, y, x + 5, y + 3], q('e08848')) for x in range(-(y % 2) * 3, PW, 7)]
    for i, j in cells(name):
        x, y = 7 + i * 8, 22 + j * 8; d.rectangle([x, y, x + 7, y + 7], q('401808')); d.rectangle([x, y, x + 6, y + 6], q('f8b830')); d.line([(x, y), (x + 6, y)], q('fff0a0')); d.line([(x, y), (x, y + 6)], q('fff0a0')); [d.point(p, q('a05818')) for p in ((x + 1, y + 1), (x + 5, y + 1), (x + 1, y + 5), (x + 5, y + 5))]
    d.rectangle([41, 76, 51, 86], q('28a030')); d.rectangle([39, 72, 53, 77], q('38c840')); d.line([(41, 73), (41, 85)], q('90f080')); d.rectangle([39, 77, 53, 77], q('186020'))
    d.ellipse([28, 78, 32, 84], q('f8d838')); d.line([(30, 79), (30, 83)], q('a87010')); return I


def race(name):
    I, d = start('f87858')
    for y in range(58): t = y / 58; d.line([(0, y), (PW, y)], tuple(int(a + (b - a) * t) for a, b in zip(q('301860'), q('f88858'))))
    d.ellipse([10, 26, 43, 59], q('f8d858')); d.rectangle([0, 58, PW, PH], q('288040')); [d.rectangle([0, y, PW, y + 2], q('309850')) for y in range(60, PH, 7)]
    for y in range(58, PH): w = 3 + (y - 58) * .62; d.line([(27 - w - 2, y), (27 + w + 2, y)], q('f04040' if (y // 4) % 2 else 'f8f8f8')); d.line([(27 - w, y), (27 + w, y)], q('50505c')); (y // 5) % 2 and d.line([(27, y), (27 + (y > 76), y)], q('f8f8f8'))
    for x, e in ((4, 1), (49, -1)): d.line([(x, 40), (x + e, 64)], q('582818'), 2); bits(d, x - 7, 33, ('..ooo..ooo..', '.oooooooooo.', 'oo..oooo..oo', 'o...oooo...o', '...oo..oo...', '...o....o...'), '105830')
    big(d, name, 8, 9, 8, '181030'); big(d, name, 7, 8, 8, 'fff068', 8); d.rectangle([20, 84, 34, 90], q('e02838')); d.rectangle([22, 80, 32, 84], q('e02838')); d.rectangle([24, 81, 30, 83], q('203048')); d.rectangle([20, 90, 23, 93], q('101010')); d.rectangle([31, 90, 34, 93], q('101010')); d.rectangle([21, 86, 23, 87], q('fff068')); d.rectangle([31, 86, 33, 87], q('fff068')); return I


def cards(name):
    I, d = start('107838')
    def card(x, y, red): d.rectangle([x, y, x + 15, y + 21], q('ffffff'), q('181818')); bits(d, x + 2, y + 2, ('.o.', 'ooo', '.o.'), 'd02020' if red else '181818'); bits(d, x + 5, y + 8, ('..o..', '.ooo.', 'ooooo', '.ooo.', '..o..') if red else ('.ooo.', '.ooo.', 'ooooo', 'oo.oo', '..o..'), 'd02020' if red else '181818')
    for x in (3, 20, 37): d.rectangle([x, 3, x + 13, 13], outline=q('0c5828'))
    for e, x0 in ((1, -10), (-1, 50)):
        x, y, v = x0, 2.0, 0.0
        for k in range(26): x += e * 2.3; v += .62; y += v; y, v = (PH - 23, -v * .78) if y > PH - 23 else (y, v); card(int(x), int(y), e > 0)
    d.rectangle([4, 14, 49, 79], q('ffffff'), q('181818')); big(d, name, 9, 21, 7, 'd02020' if nr(name) % 2 else '181818'); return I


def rocks(name):
    I = Image.new('RGB', (PW * 4, PH * 4), q('020408')); d = ImageDraw.Draw(I); r = random.Random(name + 'rocks')
    for x, y, R in ((34, 40, 26), (186, 60, 20), (26, 330, 22), (190, 316, 28), (110, 22, 14)): L = [(x + R * r.uniform(.62, 1.1) * math.cos(math.tau * k / 11), y + R * r.uniform(.62, 1.1) * math.sin(math.tau * k / 11)) for k in range(11)]; d.line(L + L[:1], q('c8d8e8'), 3)
    D = set(cells(name))
    for i, j in D:
        x, y = 28 + i * 32, 84 + j * 28
        for a, b, s in ((0, -1, (x, y, x + 32, y)), (0, 1, (x, y + 28, x + 32, y + 28)), (-1, 0, (x, y, x, y + 28)), (1, 0, (x + 32, y, x + 32, y + 28))):
            if (i + a, j + b) not in D: d.line(s, q('ffffff'), 5)
    d.line([(108, 330), (94, 366), (108, 358), (122, 366), (108, 330)], q('ffffff'), 3); d.line([(102, 364), (108, 378), (114, 364)], q('f8b030'), 3); [d.ellipse([x - 3, y - 3, x + 3, y + 3], q('ffffff')) for x, y in ((108, 312), (108, 298))]; return I


def tennis(name):
    I, d = start('060808'); [d.rectangle([26, y, 27, y + 3], q('70787c')) for y in range(2, PH, 8)]; d.rectangle([3, 18, 5, 36], q('f0f4f0')); d.rectangle([PW - 6, 58, PW - 4, 76], q('f0f4f0'))
    if name == 'colon': d.rectangle([20, 26, 33, 39], q('f0f4f0')); d.rectangle([20, 56, 33, 69], q('f0f4f0'))
    else: big(d, name, 7, 20, 8, 'f0f4f0')
    return I


GAMES = dict(zip(NAMES, (maze, blocks, invaders, bricks, road, snake, jump, race, cards, rocks, tennis, blocks, maze, invaders)))


def arcade(name, o):
    I = GAMES[name](name); A = np.asarray(I.resize((W * K, H * K), Image.LANCZOS if I.width > PW else Image.NEAREST), float) / 255
    if I.width == PW and name != '5': A = A * (1 - .10 * ((Y % P) > P - 1.1))[..., None]          # The lines of a screen
    if name == '9': from scipy.ndimage import gaussian_filter as soft; A = np.clip(A + .8 * np.stack([soft(A[..., k], 5 * K) for k in range(3)], 2) * np.array([.7, .9, 1.3]), 0, 1)
    return done(A)


# ---- Paintings ----

def gallery(name, o):
    """Its middle and how much of its height is in the frame. The digit is low down, so that you see what it is"""
    file, cx, cy, much = o['walls'][NAMES.index(name)]; I = Image.open(os.path.join(PICTURES, file + '.jpg')).convert('RGB'); w, h = I.size; F = 15; ph = h * much; pw = ph * (W - 2 * F) / (H - 2 * F)
    if pw > w: pw, ph = w, w * (H - 2 * F) / (W - 2 * F)
    x, y = min(max(cx * w - pw / 2, 0), w - pw), min(max(cy * h - ph / 2, 0), h - ph); inner = np.asarray(I.crop((int(x), int(y), int(x + pw), int(y + ph))).resize(((W - 2 * F) * K, (H - 2 * F) * K), Image.LANCZOS), float) / 255; grey = (inner @ np.array([.3, .59, .11])).mean(); inner = inner ** np.clip(math.log(.46) / math.log(min(max(grey, .06), .9)), .5, 1.2)
    D = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y)); side = np.where(np.minimum(X, W - X) < np.minimum(Y, H - Y), np.where(X < W / 2, 1.08, .80), np.where(Y < H / 2, 1.16, .70)); gold = rgb(o['frame'])[None, None] * (side * (.82 + .30 * np.sin(D / F * math.pi * 1.5) + .14 * np.sin(D * 2.4)))[..., None]; A = np.clip(gold, 0, 1); f = F * K; A[f:-f, f:-f] = inner; A = np.where(((D > F) & (D < F + 7))[..., None], A * (.45 + .55 * (D - F) / 7)[..., None], A); lay(A, (D > F - 2.2) & (D < F), '2c1c08')
    M = shift(mask(name, o['font'], 148, 206), 0, 104); far = edt(~M) / K; wide = far < 6.5; A = cast(A, wide, 4, 6, 5, .5); lay(A, wide, o['rim']); return done(lay(A, M, o['ink']))


FACES = {
    'arcade': (arcade, {}),
    'gallery_masters': (gallery, dict(frame='d8a03c', font='chonburi', ink='fdf6e4', rim='2c1c14', walls=(('pearl', .47, .42, .92), ('wave', .30, .46, .92), ('starry', .30, .46, .98), ('nightwatch', .47, .55, .72), ('milkmaid', .50, .46, .92), ('kiss', .50, .32, .56), ('jatte', .82, .52, .98), ('bedroom', .60, .5, 1), ('babel', .52, .5, .98), ('hunters', .17, .56, .84), ('lilies', .5, .5, .8), ('almond', .5, .5, .8), ('almond', .6, .5, .8), ('wave', .3, .46, .92)))),
    'gallery_modern': (gallery, dict(frame='e8e4dc', font='archivoblack', ink='fcfaf4', rim='181820', walls=(('sisters', .52, .44, .80), ('rainy', .74, .52, .98), ('kandinsky', .42, .5, .9), ('cypresses', .78, .5, .86), ('moulin', .36, .42, .84), ('macke', .5, .45, .9), ('murnau', .4, .45, .96), ('circus', .52, .5, .96), ('troika', .42, .50, .80), ('delaunay', .5, .5, .96), ('haystack', .45, .55, .9), ('redon', .5, .4, .7), ('redon', .5, .4, .7), ('haystack', .5, .5, .9)))),
    'gallery_old': (gallery, dict(frame='a87428', font='bevan', ink='fbeecb', rim='3c1410', walls=(('summer', .52, .42, .80), ('unicorn', .50, .56, .62), ('athens', .505, .60, .56), ('ruysch', .50, .42, .74), ('lady', .46, .52, .84), ('proverbs', .62, .56, .52), ('harvesters', .22, .58, .80), ('childrens', .34, .60, .48), ('apples', .44, .56, .84), ('babel', .24, .84, .40), ('thief', .30, .5, .50), ('unicorn', .5, .5, .5), ('lady', .2, .5, .5), ('thief', .5, .5, .5)))),
}

if __name__ == '__main__':
    PICTURES, to, only = sys.argv[1], sys.argv[2], sys.argv[3:]
    for face, (how, o) in FACES.items():
        if only and face not in only: continue
        os.makedirs(os.path.join(to, face), exist_ok=True)
        for name in NAMES: Image.fromarray((np.clip(how(name, o), 0, 1) * 255).round().astype('uint8')).convert('RGBA').save(os.path.join(to, face, name + '.png'))
        print(face, flush=True)
