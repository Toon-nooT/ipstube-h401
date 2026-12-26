"""The drawings of the live face films: python films.py ../../firmware/web/src/films.bin.gz ../../firmware/src/LiveFilmsArt.h

Another film on each display, as on the picture faces movies_*: nothing but what everybody knows it by, drawn here, without a title, name or still.
Of each there's a picture, all digits in the lettering that suits it, and things that move over it, or behind the digit. How they move is a list too,
so another film takes no new code. LiveFilmScene.cpp draws them. FACEKIT_FONTS is the folder with fonts. Needs what render/movies.py needs.
"""
import gzip
import math
import os
import random
import struct
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'render'))
from paintings import FONTS, W, H, rgb          # 270 x 480: twice as large as a display
from lettering import K, flat, lay, mask, shift
from cinema import X, Y, area, box, edt, fade, gaussian_filter, glow, layer, line, on, oval, smooth, splash
from movies import crow, down, plane, put, stars
from outings import tree
from worlds import at, hoop, scene

COLORS, BIT = 127, 128          # Of each film. The bit says that a pixel is in front of what moves behind it.
SWAY, CROSS, BLINK, EASE = range(4)
RAIN, BUBBLES, STATIC = 1, 2, 8
GLYPHS = [*'0123456789', 'colon', 'am', 'pm']


class Film:
    """What's behind, what's in front of that, and what moves: its frames, how, where its middle is, how far it goes, how long that takes, and when"""
    def __init__(s, back): s.back, s.front, s.moves, s.what, s.room = back, np.zeros((H * K, W * K, 4)), [], 0, (0, 0, W, H)
    def over(s, svg, defs=''): s.pile(layer(svg, defs)); return s
    def pile(s, L): a = L[..., 3:]; b = s.front[..., 3:]; o = a + b * (1 - a); s.front = np.concatenate([np.where(o > 0, (L[..., :3] * a + s.front[..., :3] * b * (1 - a)) / np.maximum(o, 1e-6), 0), o], 2); return s
    def digit(s, font, w, h, ink, dx=0, dy=0, rim=None, thick=6, fall=.35, cut=None, on=None):
        """It's drawn over what's behind, under what's in front. With on it goes along with that move."""
        s.ink, s.rim, s.on, s.axis = ink, rim or ink, on, 135 + dx; s.glyph = lambda name: Film.layers(shift(mask(name, font, w, h) if len(name) != 2 else half(name, font, w, h), dx, dy), rim, thick, fall, cut); return s
    @staticmethod
    def layers(M, rim, thick, fall, cut):
        """How much of the shadow, the rim and the digit itself is in each pixel of a display"""
        if cut: M = cut(M)
        wide = edt(~M) / K < thick if rim else M; far = gaussian_filter(shift(wide, 5, 7).astype(float), 5 * K) * fall; much = lambda a: a.reshape(240, 2 * K, 135, 2 * K).mean((1, 3)); return much(far), much(wide.astype(float)) if rim else None, much(M.astype(float))
    def move(s, svgs, size, how, x, y, dx=0, dy=0, takes=200, when=0, behind=False, rate=6, defs='', share=128, back=False):
        """svgs are drawn around 0, 0, in a box of that size. With back they go to and fro."""
        w, h = size; F = []
        for g in ([svgs] if isinstance(svgs, (str, np.ndarray)) else svgs): F.append(g if isinstance(g, np.ndarray) else layer(at(w / 2, h / 2, 1, g), defs)[:h * K, :w * K])
        s.moves.append(dict(F=F, how=how, x=x - w / 2, y=y - h / 2, dx=dx, dy=dy, takes=takes, when=when, behind=behind, rate=rate + 128 * back, share=share)); return s


def half(name, font, w, h):
    """AM and PM, one letter above the other, together as tall as a digit"""
    M = mask(name, font, w, h); out = np.zeros_like(M); full = np.nonzero(M.any(1))[0]; cut = full[np.argmax(np.diff(full))] + 1
    for part, y in ((M[:cut], H / 2 - h * .26), (M[cut:], H / 2 + h * .26)):
        a, b = np.nonzero(part.any(1))[0], np.nonzero(part.any(0))[0]; I = Image.fromarray(part[a[0]:a[-1] + 1, b[0]:b[-1] + 1]).resize((int(min(w * .8, h * .5) * K), int(h * .44 * K))); x0, y0 = int(W / 2 * K - I.width / 2), int(y * K - I.height / 2); out[y0:y0 + I.height, x0:x0 + I.width] = np.asarray(I)
    return out


# ---- The films ----

def bicycle():
    r = random.Random(5); f = Film(scene(stars(r, 60, 330) + oval(135, 200, 200, 200, 'url(#g)') + oval(135, 200, 132, 132, 'f8efcc') + ''.join(oval(135 + x, 200 + y, c, c * .92, 'ead9a6') for x, y, c in ((-84, -30, 17), (-60, -78, 10), (88, -34, 13), (70, 62, 18), (-78, 52, 12), (20, -104, 11), (98, 20, 8))), (0, '081030'), (.7, '24408c'), (1, '4868a8'), defs=glow('g', (0, 'f8efcc'), (.66, 'f8efccb0'), (1, 'f8efcc00')))); f.digit('chango', 146, 190, '243c80', 0, -64, None, 6, 0); q = '060a1c'
    f.over(box(0, 462, W, 20, '080e24') + ''.join(tree(x, 480 - z * 4, h, ('080e24', '182858')[z > 4]) for x, h, z in ((10, 110, 5), (56, 86, 6), (100, 100, 5), (150, 84, 6), (196, 104, 5), (244, 92, 6), (-8, 84, 0), (34, 100, 0), (80, 74, 0), (124, 92, 0), (172, 80, 0), (220, 98, 0), (264, 82, 0))))
    def bike(t): return ''.join(hoop(x, 14, 13, q, 3) + ''.join(line(f'M{x} 14 L{x + 12 * math.cos(a + t):.1f} {14 + 12 * math.sin(a + t):.1f}', q, 1.2) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.24)) for x in (-20, 24)) + line('M-20 14 L-8 -8 L16 -8 L4 14 L-20 14 M4 14 L-10 -14 M24 14 L15 -13 L21 -17', q, 3.2) + area('M-14 -16 h11 v4 h-11z M-12 -16 Q-14 -34 -2 -40 L6 -36 Q2 -26 12 -20 L20 -17 L18 -13 Q4 -16 -2 -26 Q-4 -20 2 -13 L6 6 L10 13 L4 14 L-3 -8Z', q) + line(f'M-2 -8 L{6 + 3 * math.cos(t * 6):.1f} 4 L{4 + 5 * math.cos(t * 6):.1f} {14 + 5 * math.sin(t * 6):.1f}', q, 5) + oval(5, -46, 6.8, 7.4, q) + area('M-3 -46 q0 -10 9 -9 l6 5 h-6z', q) + box(21, -30, 17, 14, q, 2) + oval(30, -32, 6.4, 6, q)
    f.move([bike(t) for t in (0, .26, .52, .78)], (76, 88), CROSS, -50, 356, 370, -36, 520, 60, True, 5); [f.move(oval(0, 0, 3.4, 3.4, 'ffffff'), (8, 8), BLINK, x, y, takes=p, when=w) for x, y, p, w in ((30, 40, 70, 0), (244, 60, 90, 30), (18, 300, 60, 20), (252, 330, 80, 50))]; return f


def sword():
    r = random.Random(3); A = flat('f8d010'); A = on(A, box(236, 0, 9, H, '141210') + box(251, 0, 4, H, '141210')); f = Film(A); a, b = (-30, 176), (300, 350); t = math.atan2(b[1] - a[1], b[0] - a[0]); side = (X - a[0]) * -math.sin(t) + (Y - a[1]) * math.cos(t); cut = lambda M: np.roll(M & (side < 0), (-7 * K, -7 * K), (0, 1)) | np.roll(M & (side >= 0), (7 * K, 7 * K), (0, 1)); f.digit('Anton', 196, 350, '161214', -8, 0, None, 6, 0, cut); mid = (135, 263)
    red = splash(r, 122, 258, 21, 'c01018', 3) + splash(r, 66, 398, 13, 'c01018', 1) + splash(r, 196, 90, 10, 'c01018', 1, drops=10); f.over(red)
    blade = area('M-92 -6.5 Q40 -13 158 -4 Q150 6 134 8 Q30 1.5 -92 6.5Z', '4c5058') + area('M-92 -5 Q40 -11.5 155 -3.4 Q146 4 132 6.6 Q30 0 -92 5Z', 'url(#s)') + line('M-90 2.2 Q30 -3 138 3.6', 'ffffff', 1.6, 'opacity=".9"') + area('M20 -9 Q70 -10 112 -6 L104 4 Q60 0 26 0Z', 'c01018', 'opacity=".85"') + box(-101, -15, 9, 30, '241c18', 3) + box(-99, -13, 3, 26, 'c89838', 1.5) + box(-176, -7.5, 76, 15, '241c18', 5) + ''.join(area(f'M{-166 + k * 13} -7.5 l6 7.5 l-6 7.5 l-6 -7.5z', 'e8dcc0') for k in range(5)); f.over(at(*mid, 1, blade, math.degrees(t)), fade('s', (0, '8c949c'), (.45, 'f4f8fa'), (1, 'b4bcc4')))
    drop = area('M0 -9 Q7 2 0 8 Q-7 2 0 -9Z', 'c01018')
    f.move(at(0, 0, 1, area('M-11 -6 L3 -7 L11 4 L-3 5Z', 'ffffff'), math.degrees(t)), (32, 32), CROSS, 66, 227, 200, 105, 130, 0, share=56); f.move(drop, (16, 20), CROSS, 112, 318, 0, 190, 120, 40, share=90); f.move(drop, (16, 20), CROSS, 134, 330, 0, 180, 170, 110, share=80); f.move(drop, (14, 20), CROSS, 238, 326, 0, 180, 210, 20, share=70); return f


def shark():
    f = Film(scene(box(0, 0, W, 60, 'e8f0ec') + box(0, 60, W, 420, 'url(#w)') + ''.join(area(f'M{x} 60 h26 L{x - 30} 480 h-70z', 'ffffff', 'opacity=".07"') for x in (60, 130, 210)), (0, 'e8f0ec'), (1, 'e8f0ec'), defs=fade('w', (0, '58b4cc'), (.5, '1c6c9c'), (1, '082c50')))); f.digit('AlfaSlabOne', 170, 210, 'd8201c', 0, -50, 'fcfaf2', 5, .3); big = area('M0 -134 Q71 -68 89 140 H-89 Q-71 -68 0 -134Z', '5c6c78') + area('M0 -134 Q15 -120 27 -102 Q61 -18 65 140 H-65 Q-61 -18 -27 -102 Q-15 -120 0 -134Z', '7c8c98') + area('M-53 140 Q-51 32 -27 -18 Q0 -46 27 -18 Q51 32 53 140Z', '2c0c10') + area('M-37 140 Q-35 52 -17 24 Q0 8 17 24 Q35 52 37 140Z', '9c2830')
    for e in (-1, 1): big += ''.join(area(f'M{e * x:.0f} {y} l{e * 5} 12 l{-e * 15} 7z', 'fcfaf2') for x, y in ((8, -30), (20, -22), (30, -6), (38, 14), (44, 38), (48, 62), (51, 88), (52, 112))) + oval(e * 52, -48, 5.4, 6.4, '0c0c10') + line(f'M{e * 66} 72 q{e * 9} 10 {e * 6} 34 M{e * 78} 76 q{e * 9} 10 {e * 6} 32', '3c4854', 2.6)
    f.move(big, (190, 284), EASE, 135, 400, 0, -52, 230, 0, True); swims = lambda a: oval(24, -9, 7, 7, '5c3420') + line(f'M20 -3 Q0 2 -30 0 M14 -4 L{14 + 30 * math.cos(a):.0f} {-4 - 26 * math.sin(a):.0f} l14 10 M-30 0 L-48 {-6 + 9 * math.cos(a * 2):.0f}', 'e8b088', 6.6); f.move([swims(a) for a in (.2, .8, 1.4, 1.9)], (112, 72), SWAY, 135, 58, 44, 3, 330, 0, rate=7, back=True)
    wave = 'M-190 0 ' + 'q17 -9 34 0 t34 0 ' * 5 + 'V34 H-190Z'; f.move(area(wave, '58b4cc') + line('M-190 0 ' + 'q17 -9 34 0 t34 0 ' * 5, 'ffffff', 5), (268, 44), SWAY, 135, 62, 0, 4, 90, 0); f.what = BUBBLES; f.room = (10, 90, 260, 470); return f


def balloon():
    f = Film(scene(''.join(box(x, y, w, 340 - y, q) for x, y, w, q in ((-10, 120, 70, '56666e'), (200, 90, 80, '56666e'), (56, 190, 40, '606f76'), (160, 170, 50, '606f76'))) + box(0, 330, W, 36, '7c888c') + box(0, 330, W, 4, '98a4a6') + box(0, 366, W, 26, '48545a') + box(0, 392, W, 90, 'url(#r)') + area('M64 372 q0 -12 12 -12 h118 q12 0 12 12 v34 q0 6 -6 6 h-130 q-6 0 -6 -6z', '3a444a') + area('M72 376 q0 -8 8 -8 h110 q8 0 8 8 v28 h-126z', '05070a'), (0, '94a4a8'), (.7, 'b8c4c4'), defs=fade('r', (0, '2c363c'), (1, '66767c')))); eye = ''.join(oval(e * 11, 0, 3.8, 4.4, 'ffc820') + oval(e * 11, 0, 1.5, 3.2, '301000') for e in (-1, 1)); f.move(eye, (36, 12), SWAY, 135, 388, 16, 0, 400, 0); f.move(box(-18, -6, 36, 12, '05070a'), (56, 14), BLINK, 135, 388, takes=170, share=9)
    I = layer(at(135, 0, 1, line('M0 268 q-10 30 3 56 t-3 36', 'f0e8e0', 1.8) + area('M0 266 C-73 224 -109 164 -109 108 A109 112 0 0 1 109 108 C109 164 73 224 0 266Z', 'url(#b)') + area('M-13 276 h26 l-13 -14z', 'a00c14') + '<ellipse cx="-61" cy="58" rx="15" ry="32" transform="rotate(34 -61 58)" fill="#ffffff" opacity=".55"/>'), '<radialGradient id="b" cx=".36" cy=".28" r=".85"><stop offset="0" stop-color="#ff5a50"/><stop offset=".45" stop-color="#d8141c"/><stop offset="1" stop-color="#7c0810"/></radialGradient>'); f.digit('AlfaSlabOne', 124, 158, 'fff2e8', 0, 212 - 186 - 127, None, 6, 0, on=2); f.move(I[:372 * K, 22 * K:248 * K], (226, 372), SWAY, 135, 212, 9, 7, 210, 0)
    f.move(area('M-34 6 L34 6 L22 28 H-22Z', 'f4f0e4') + area('M0 -20 L18 6 H-18Z', 'ffffff') + area('M0 -20 L18 6 H0Z', 'd4d0c4') + area('M-34 6 L0 6 L-22 28Z', 'dcd8cc'), (72, 56), CROSS, -40, 444, 350, 4, 700, 260); f.what = RAIN; return f


def telly():
    A = on(flat('0c1218'), oval(135, 206, 210, 230, 'url(#g)') + box(16, 62, 238, 300, '2c2420', 16) + box(22, 68, 226, 288, '3c322c', 14) + box(30, 76, 210, 240, '0c0c0e', 22) + ''.join(oval(x, 336, 9, 9, '1c1814') + line(f'M{x} 336 l5 -6', 'a89878', 2.4) for x in (196, 224)) + ''.join(line(f'M44 {326 + k * 7} H140', '1c1814', 3) for k in range(4)) + line('M112 62 L70 8 M150 62 L206 14', '5c5450', 4) + area('M50 362 h24 l-8 30 h-10z M196 362 h24 l-6 30 h-10z', '1c1814'), glow('g', (0, '5c84a0a0'), (1, '0c121800'))); f = Film(on(A, box(38, 84, 194, 224, '8c9ca8', 26))); f.screen = layer(box(38, 84, 194, 224, 'ffffff', 26))[..., 3] > .5; f.digit('Anton', 142, 196, '101418', 0, -44, None, 6, 0); f.what = STATIC; f.room = (38, 84, 232, 308); f.extra = [f'{int(v * .88):02x}{v:02x}{min(int(v * 1.1), 255):02x}' for v in (10, 26, 44, 84, 112, 138, 164, 190, 214, 236)]; k = '08080a'
    f.move(area('M-60 78 Q-66 -2 -48 -46 Q-40 -96 0 -102 Q41 -96 49 -46 Q63 -2 59 78Z', k) + ''.join(line(f'M{x} {-92 + abs(x) * .6:.0f} Q{x * 1.5:.0f} -2 {x * 1.35:.0f} 78', '26262c', 2) for x in range(-37, 43, 9)), (132, 208), EASE, 135, 420, 0, -26, 520, 0)
    hand = area('M-14 28 Q-17 -8 -11 -20' + ''.join(f' L{-10 + i * 6} {-34 + abs(i - 1.5) * 5:.0f} q3 -4 5 0 l0 16' for i in range(4)) + ' Q17 8 12 28Z', 'b8c4c0') + ''.join(area(f'M{-9 + i * 6} {-30 + abs(i - 1.5) * 5:.0f} h3 v4 h-3z', '3c2c2c') for i in range(4)); [f.move(hand, (40, 76), EASE, x, 392, 0, -34, 520, w) for x, w in ((48, 40), (218, 0))]; return f


def barrel():
    t = np.arctan2(Y - H / 2, X - W / 2); D = np.hypot(X - W / 2, Y - H / 2); a = ((t + D * .020) % (math.tau / 7)) / (math.tau / 7); A = rgb('3c3c42') * (.45 + .9 * np.clip(np.abs(a * 2 - 1), 0, 1))[..., None]; w = np.clip((126 - D) * 1.2, 0, 1)[..., None]; A = A * (1 - w) + rgb('f6f4ee') * w; A = np.where(((D > 126) & (D < 133))[..., None], rgb('0a0a0c'), A); f = Film(A); f.digit('Anton', 126, 188, '121214', 0, 0, None, 6, 0); foot = [46, 66, 58, 96, 88, 60, 74, 120, 92, 64, 80, 52]
    f.move(area('M-135 -80 H135 V-50 ' + ' '.join(f'Q{135 - i * 23.5 - 2:.0f} {v - 46} {135 - i * 23.5 - 12:.0f} {v - 80} T{135 - (i + 1) * 23.5:.0f} {v - 104}' for i, v in enumerate(foot)) + ' V-80Z', 'b80c14'), (270, 176), EASE, 135, 20, 0, 62, 420, 0, True); return f


FILMS = [bicycle, sword, barrel, shark, balloon, telly]          # From left to right. A colon would be on the third.


# ---- Together ----

def small(a, k=2 * K): h, w = a.shape[0] // k, a.shape[1] // k; p = a[:h * k, :w * k].copy(); p[..., :3] *= p[..., 3:]; p = p.reshape(h, k, w, k, 4).mean((1, 3)); p[..., :3] = np.where(p[..., 3:] > 0, p[..., :3] / np.maximum(p[..., 3:], 1e-6), 0); return p
def trim(m, frames):
    """Without the empty rows and columns that all its frames have around them"""
    a = np.max([g[..., 3] for g in frames], 0) > .04; y, x = np.nonzero(a.any(1))[0], np.nonzero(a.any(0))[0]; m['x'] += x[0] * 2; m['y'] += y[0] * 2; return [g[y[0]:y[-1] + 1, x[0]:x[-1] + 1] for g in frames]
def codes(far, wide, M):
    """What each pixel of a digit is, see the header"""
    level = lambda a: (a * 8).round().astype(int); code = np.minimum(level(far), 7)
    if wide is not None: code = np.where(level(wide) > 0, 7 + level(wide), code); code = np.where((level(M) > 0) & (level(wide) > 7), 23 + level(M), code)
    return code if wide is not None else np.where(level(M) > 0, 15 + level(M), code)
def runs(code):
    """A digit in rows of runs"""
    has = np.nonzero(code.any(1))[0]; top, n = has[0], has[-1] - has[0] + 1; starts, data = [], bytearray()
    for y in range(top, top + n):
        starts.append(2 + n * 2 + len(data)); x = np.nonzero(code[y])[0]
        if not len(x): data += bytes((0, 0)); continue
        a, b = x[0], x[-1] + 1; data.append(a)
        while a < b:
            e = a
            while e < b and code[y, e] == code[y, a]: e += 1
            data += bytes((e - a, code[y, a])); a = e
        data.append(0)
    return bytes((top, n)) + struct.pack(f'<{n}H', *starts) + bytes(data)
def near(I, pal): f = I.reshape(-1, 3); return np.concatenate([((f[i:i + 20000, None] - pal[None]) ** 2 @ np.array([.35, .5, .15])).argmin(1) for i in range(0, len(f), 20000)]).astype('u1').reshape(I.shape[:-1])


def main():
    out, header = sys.argv[1:3]; blob, films, sprites, moves, letters = bytearray(), [], [], [], []; pals = []
    def add(b):
        while len(blob) % 4: blob.append(0)
        blob.extend(b); return len(blob) - len(b)
    for how in FILMS:
        f = how(); back = small(np.concatenate([f.back, np.ones((H * K, W * K, 1))], 2))[..., :3]; front = small(f.front); I = back * (1 - front[..., 3:]) + front[..., :3] * front[..., 3:]; S = [[small(g) for g in m['F']] for m in f.moves]; S = [trim(m, s) for m, s in zip(f.moves, S)]; extra = [rgb(q) for q in [*getattr(f, 'extra', []), f.ink, f.rim]]; ink = len(extra) - 2
        see = [I.reshape(-1, 3)] + [g[g[..., 3] > .4][:, :3] for s in S for g in s[:2]] * 2; n = COLORS - len(extra); q = Image.fromarray((np.concatenate(see).clip(0, 1) * 255).round().astype('u1')[None]).quantize(n, Image.Quantize.MEDIANCUT, kmeans=3).getpalette()[:n * 3]; pal = np.concatenate([np.array(extra).reshape(-1, 3), np.array(q, float).reshape(-1, 3) / 255]); pal = np.concatenate([pal, np.zeros((128 - len(pal), 3))]); number = len(pals); pals.append(pal)
        # Dithered: a picture has skies in it. What's flat stays flat.
        J, P = I.copy(), np.zeros(I.shape[:2], 'u1'); pick = pal[:COLORS]
        for y in range(240):
            for x in range(135):
                v = J[y, x]; k = int((((pick - v) ** 2) @ np.array([.35, .5, .15])).argmin()); P[y, x] = k; e = (v - pick[k]).clip(-.06, .06) * .85
                if x < 134: J[y, x + 1] += e * 7 / 16
                if y < 239:
                    J[y + 1, x] += e * 5 / 16
                    if x: J[y + 1, x - 1] += e * 3 / 16
                    if x < 134: J[y + 1, x + 1] += e / 16
        if hasattr(f, 'screen'): P[(small(np.concatenate([np.zeros((H * K, W * K, 3)), f.screen[..., None].astype(float)], 2))[..., 3] > .5) & (front[..., 3] < .5)] = 126          # Where it snows
        P |= (front[..., 3] > .5).astype('u1') * BIT; picture = add(P.tobytes()); first = len(moves); digits = [f.glyph(g) for g in GLYPHS]; letters.append([add(runs(codes(*g))) for g in digits])
        for m, s in zip(f.moves, S):
            h, w = s[0].shape[:2]; a = add(b''.join(np.stack([near(g[..., :3], pick), (g[..., 3] * 15).round().astype('u1')], 2).tobytes() for g in s)); sprites.append((a, w, h, len(s), m['rate'])); moves.append((len(sprites) - 1, m['how'], int(m['behind']), min(m['share'], 255), round(m['x'] * 8 / 2), round(m['y'] * 8 / 2), round(m['dx'] * 8 / 2), round(m['dy'] * 8 / 2), m['takes'], m['when']))
        films.append((picture, number, first, len(f.moves), f.what, *[round(v / 2) for v in f.room], int(((pick - rgb('eaf4ff')) ** 2).sum(1).argmin()), ink, round(f.axis / 2), 255 if f.on is None else f.on)); print(how.__name__, len(f.moves), 'move', flush=True)
    colors = add(struct.pack(f'<{len(pals) * 128}H', *[(r >> 3) << 11 | (g >> 2) << 5 | b >> 3 for p in pals for r, g, b in (p.clip(0, 1) * 255).round().astype(int).tolist()])); packed = gzip.compress(bytes(blob), 9, mtime=0); open(out, 'wb').write(packed); rows = lambda L: '\n'.join('\t{ ' + ', '.join(map(str, x)) + ' },' for x in L)
    open(header, 'w', newline='\n').write(f'''#ifndef _LIVE_FILMS_ART_H
#define _LIVE_FILMS_ART_H

#include <stdint.h>

// Generated by tools/facekit/films.py. What's where in /films.bin.gz of the file system, once it's unpacked: of each film a picture,
// 7 bits of colour and one for what's in front, all digits, and things that move, as pairs of a colour and how much of it. See LiveFilmScene.cpp.
static const uint32_t FILMS_SIZE = {len(blob)}, FILMS_FILE = {len(packed)}, FILMS_COLORS = {colors};
static const uint8_t FILMS_PALETTES = {len(pals)};
struct FilmThing {{
	uint32_t at;
	uint8_t wide, high, frames, rate;		// With 128 the frames go to and fro
}};
static const FilmThing filmThings[{len(sprites)}] = {{
{rows(sprites)}
}};
// How it moves: to and fro, across, there for a part of the time, or slowly there and back. From where, how far, in 1/8 pixel, in how many frames
struct FilmMove {{
	uint8_t thing, how, behind, share;
	int16_t x, y, dx, dy;
	uint16_t takes, when;
}};
static const FilmMove filmMoves[{len(moves)}] = {{
{rows(moves)}
}};
struct Film {{
	uint32_t picture;
	uint8_t palette, first, moves, what;
	uint8_t left, top, right, foot;			// Of where it snows or bubbles
	uint8_t light;							// The lightest colour
	uint8_t ink, axis, on;					// The digit's colour, with that of its rim after it, the column it turns around, and what it goes along with
}};
static const Film films[{len(films)}] = {{
{rows(films)}
}};
// 0 to 9, a colon, AM and PM of each: the first row, how many, where each row starts from here, and then from which column a row goes, and pairs of
// how many pixels and what: 0 nothing, then up to 7/8 shadow, then from 8 on 1/8 to all of the rim, of the digit, and of the digit on its rim
static const uint32_t filmDigits[{len(films)}][{len(GLYPHS)}] = {{
{rows(letters)}
}};

#endif
'''); print('raw', len(blob) // 1024, 'KB, file', len(packed) // 1024, 'KB,', len(pals), 'palettes,', len(sprites), 'things')


if __name__ == '__main__': main()
