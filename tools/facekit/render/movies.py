"""Faces with another film for each digit: python movies.py out-folder [face ...]

Everybody knows a film by one thing in it: a balloon over a drain, a sword on yellow, a shark under somebody who swims. That's what's drawn here,
by hand and without a title, name, logo or still. Each scene takes any digit, so what's on which one is a list at the end. Needs what cinema.py needs.
"""
import math
import os
import random
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
from paintings import FONTS, rgb, W, H, NAMES
from lettering import K, done, flat, lay, mask, nr, paper, shift
from cinema import X, Y, area, box, cast, fade, glow, layer, line, on, oval, smooth, splash
import cinema

R = lambda name, what: random.Random(name + what)


def put(A, name, font, w, h, ink, dx=0, dy=0, rim=None, thick=6, fall=.4):
    """The digit, with a rim and a shadow if it needs those"""
    M = shift(mask(name, font, w, h), dx, dy); far = edt(~M) / K; wide = far < (thick if rim else 0) if rim else M; A = cast(A, wide, 5, 7, 5, fall) if fall else A
    if rim: lay(A, wide, rim)
    return lay(A, M, ink) if isinstance(ink, str) else np.where(M[..., None], ink, A)


def down(*stops):
    """Colours from the top to the foot, as an ink"""
    t = Y / H; q = np.array([rgb(c) for _, c in stops]); at = [a for a, _ in stops]; return np.stack([np.interp(t, at, q[:, k]) for k in range(3)], 2)


def stars(r, n, foot=H): return ''.join(oval(r.uniform(0, W), r.uniform(0, foot), c, c, 'ffffff', f'opacity="{r.uniform(.4, 1):.2f}"') for c in (r.uniform(.6, 1.8) for _ in range(n)))


# ---- Old ones ----

def spiral(name):
    """Somebody who can't stand heights"""
    s = ''.join(f'<ellipse cx="135" cy="236" rx="{176 - k * 1.2:.1f}" ry="{70 + k * 1.0:.1f}" transform="rotate({k * 6} 135 236)" fill="none" stroke="#fbeedd" stroke-width="1.7" opacity=".8"/>' for k in range(30))
    A = paper(on(flat('e4481c'), s), .05); A = put(A, name, 'Anton', 176, 300, 'fbeedd', 0, -10, '1a1416', 7)
    return done(on(A, '<g transform="translate(214 414) rotate(24) scale(1.35)">' + area('M-5 -30 q5 -8 10 0 l0 7 l14 -13 l5 4 l-13 17 l2 20 l12 20 l-6 4 l-15 -20 l-15 14 l-13 -2 l1 -6 l10 0 l8 -14 l-2 -14 l-17 -2 l-9 -12 l5 -4 l9 9 l14 0z', '141012') + '</g>'))


def crow(x, y, s, how, e=1):
    if how == 'sits': d = 'M-22 10 L-4 -2 Q0 -14 10 -15 Q17 -15 18 -10 L26 -7 L17 -5 Q17 6 6 10 L4 18 L2 18 L2 10 L-2 11 L-3 18 L-5 18 L-5 10Z'
    else: d = 'M-30 -14 Q-14 -18 -4 -4 Q8 -26 32 -26 Q18 -16 13 -2 Q22 -4 27 1 L18 4 Q10 10 -2 7 L-16 14 L-10 4 Q-14 -8 -30 -14Z'
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({s * e:.2f} {s:.2f})">' + area(d, '0c0c10') + '</g>'


def birds(name):
    """They sit there, and there are more of them every time you look"""
    r = R(name, 'crows'); A = on(flat('c8d4cc'), box(0, 0, W, H, 'url(#s)') + ''.join(oval(r.uniform(0, W), r.uniform(30, 300), r.uniform(50, 100), r.uniform(8, 20), 'ffffff', 'opacity=".25"') for _ in range(9)) + area('M0 440 Q80 420 150 434 T280 426 V480 H0Z', '4c5a48') + line('M34 480 V20 M14 44 H54 M18 62 H50', '2c2824', 6), fade('s', (0, '8ca4a8'), (.8, 'e4dcc0')))
    A = put(A, name, 'archivoblack', 186, 290, 'a8201c', 10, 14); M = shift(mask(name, 'archivoblack', 186, 290), 10, 14); s = ''.join(line(f'M-6 {y} Q140 {y + 22} 280 {y - 6}', '2c2824', 1.8) for y in (48, 66)); seats = []
    for x in range(52, 236, 6):
        c = np.nonzero(M[:, x * K])[0]
        if len(c) and all(abs(x - a) > 34 for a, _ in seats): seats.append((x, c[0] / K))
    s += ''.join(crow(x, y - 16, 1.0, 'sits', r.choice((-1, 1))) for x, y in seats[:4]) + ''.join(crow(x, 48 + 22 * 4 * (x / 280) * (1 - x / 280) - 17, .85, 'sits', r.choice((-1, 1))) for x in (76, 112, 190, 232)) + ''.join(crow(x, y, z, 'flies', r.choice((-1, 1))) for x, y, z in ((228, 140, .9), (36, 200, .8), (232, 392, 1.25), (50, 418, 1.0), (120, 452, .8)))
    return done(paper(on(A, s), .05))


def lamppost(name):
    """It pours, and he doesn't mind at all"""
    r = R(name, 'wet'); A = on(flat('142450'), box(0, 0, W, H, 'url(#n)') + ''.join(box(x, y, w, 420 - y, q) for x, w, y, q in ((120, 60, 110, '1c3064'), (176, 100, 60, '182a5a'))) + ''.join(box(188 + i * 22, 84 + j * 40, 11, 20, 'f8d878', 1, f'opacity="{r.choice((.2, .75))}"') for i in range(4) for j in range(8)) + box(0, 416, W, 70, 'url(#g)') + oval(52, 92, 150, 150, 'url(#l)'), fade('n', (0, '0c1838'), (1, '2c4c90')) + fade('g', (0, '3c5ca0'), (1, '182850')) + glow('l', (0, 'fff0b0'), (.2, 'ffe080b0'), (1, 'ffd86000')))
    A = put(A, name, 'oleoscript', 178, 290, 'fff0c8', 34, 12); q = '080c1c'
    s = box(48, 96, 8, 340, q) + box(38, 428, 28, 16, q, 3) + area('M36 92 L40 56 H64 L68 92Z', 'fff4c0') + line('M36 92 L40 56 H64 L68 92Z M52 56 V44', q, 4) + area('M34 56 L52 40 L70 56Z', q)
    s += '<g transform="translate(52 250)">' + line('M2 -34 Q30 -28 40 6 L46 40 M46 40 L30 84 L36 124 M46 40 L78 70 L104 60', q, 15) + line('M4 -40 L34 -26', q, 10) + line('M36 -14 L66 -34 L84 -30', q, 9) + oval(36, -46, 13, 14, q) + area('M16 -52 Q36 -62 60 -50 L52 -52 Q50 -72 36 -72 Q24 -72 22 -54Z', q) + line('M84 -32 L104 -70', q, 3.4) + area('M66 -88 Q96 -118 134 -76 Q122 -84 112 -74 Q102 -86 90 -78 Q78 -92 66 -88Z', q) + '</g>'
    return done(on(A, s + ''.join(line(f'M{x:.0f} {y:.0f} l-6 {l:.0f}', 'cfe0ff', 1.4, f'opacity="{r.uniform(.25, .7):.2f}"') for x, y, l in ((r.uniform(0, W + 20), r.uniform(-20, H), r.uniform(18, 40)) for _ in range(90))) + ''.join(f'<ellipse cx="{r.uniform(0, W):.0f}" cy="{r.uniform(430, 474):.0f}" rx="11" ry="3" fill="none" stroke="#cfe0ff" stroke-width="1.3" opacity=".6"/>' for _ in range(12))))


def plane(x, y, s, e=1): return f'<g transform="translate({x} {y}) scale({s * e} {s}) rotate(-12)">' + area('M-26 0 Q-6 -8 20 -5 L26 0 L20 5 Q-6 7 -26 3Z', '181018') + box(-6, -17, 24, 4, '181018', 2) + box(-8, 6, 24, 4, '181018', 2) + line('M0 -14 V8 M13 -14 V8', '181018', 1.6) + area('M-28 -10 h7 l5 10 h-12z', '181018') + line('M28 -12 V12', '181018', 2) + oval(4, 14, 4, 4, '181018') + '</g>'


def tower(name):
    """The highest tower in town, and who's on top of it"""
    r = R(name, 'town'); A = on(flat('f09858'), box(0, 0, W, H, 'url(#s)') + ''.join(box(x, y, w, H - y, q) for x, w, y, q in ((-4, 40, 380, '6c3c5c'), (30, 34, 410, '5c3050'), (182, 38, 396, '6c3c5c'), (216, 30, 370, '5c3050'), (244, 34, 408, '6c3c5c'))), fade('s', (0, '3c2c60'), (.5, 'c85c5c'), (1, 'fcc070'))); A = put(A, name, 'limelight' if name not in '8' else 'AbrilFatface', 186, 250, 'fff0d0', 0, -92, '2c1430', 5); q = '1c1020'
    s = area('M100 480 V440 H110 V400 H120 V372 H130 L135 330 L140 372 H150 V400 H160 V440 H170 V480Z', '3c2440') + ''.join(box(124 + i * 8, 404 + j * 12, 4, 7, 'fcd880') for i in range(3) for j in range(6)) + '<g transform="translate(135 352) scale(1.15)">' + area('M-10 22 Q-30 14 -27 -12 Q-24 -30 -10 -34 Q-12 -50 2 -51 Q15 -50 13 -35 Q24 -34 30 -46 L38 -70 L46 -67 L42 -44 Q38 -20 24 -12 Q28 10 12 20 L18 40 L6 42 L2 24 L-6 26 L-12 44 L-24 40Z', q) + area('M-6 -42 h4 v3 h-4z M4 -42 h4 v3 h-4z', 'fcd880') + '</g>'
    return done(paper(on(A, s + plane(48, 318, .9) + plane(224, 296, .8, -1) + plane(228, 372, .6, -1)), .04))


def shower(name):
    """You'd better lock the door next time"""
    A = on(flat('dcdcd8'), ''.join(box(i * 34 + 1.5, j * 34 + 1.5, 31, 31, 'e9e9e6' if (i * 7 + j * 3) % 5 else 'dedfdc', 2) for i in range(8) for j in range(15))); r = R(name, 'red'); folds = ''.join(area(f'M{x} 26 Q{x + 6} 240 {x - 3} 480 H{x + 14} Q{x + 22} 240 {x + 17} 26Z', 'ffffff' if k % 2 else 'c4c8c8', 'opacity=".55"') for k, x in enumerate(range(0, 270, 17)))
    who = '<g opacity=".7" transform="translate(66 0)">' + area('M150 480 Q150 330 176 300 Q160 276 172 250 Q190 226 212 246 Q226 268 212 298 Q258 316 262 380 L268 480Z M168 316 Q120 290 116 214 Q112 178 122 160 L136 164 Q134 210 146 238 Q160 270 190 290Z', '2c2c30') + area('M108 166 L146 158 L148 150 L110 156Z M124 156 L112 62 Q136 84 138 152Z', '1c1c20') + '</g>'
    A = on(A, who + folds + line('M0 24 H270', '8c9094', 7) + ''.join(oval(x, 26, 5, 7, 'aab0b4') for x in range(8, 270, 26))); A = put(A, name, 'Anton', 160, 296, '121214', -34, 44)
    return done(paper(on(A, splash(r, 54, 70, 15, 'b00c14', 3) + splash(r, 214, 392, 19, 'b00c14', 2) + splash(r, 60, 430, 9, 'b00c14', 0)), .03))


def moonface(name):
    """1902: they hit it right in the eye"""
    r = R(name, 'sky'); s = stars(r, 60) + oval(135, 146, 124, 124, 'f4e8c8') + oval(118, 132, 104, 106, 'fbf4de') + ''.join(oval(x, y, c, c * .8, 'e0cfa4') for x, y, c in ((52, 90, 11), (200, 62, 9), (228, 170, 13), (62, 206, 12), (106, 40, 8), (216, 220, 9))) + area('M64 118 Q86 100 108 118 Q86 132 64 118Z', '8c7450') + oval(87, 118, 7, 8, '2c2018') + line('M60 100 Q86 84 110 102', '8c7450', 5) + line('M136 116 Q126 156 120 166 Q134 178 150 168', 'b89c6c', 5) + line('M92 204 Q132 230 176 198', '8c5040', 7) + area('M100 206 Q132 226 168 202 Q134 246 100 206Z', '6c2c24')
    s += '<g transform="translate(184 112) rotate(38)">' + oval(0, 8, 26, 17, 'c0a470') + area('M-17 6 V-52 Q-17 -84 0 -98 Q17 -84 17 -52 V6 Q0 14 -17 6Z', '4c545c') + area('M4 9 Q17 8 17 6 V-52 Q17 -84 0 -98 Q9 -70 9 -40Z', '2c3238') + line('M-17 -8 Q0 -1 17 -8 M-17 -50 Q0 -43 17 -50', 'a8b0b4', 3) + oval(-2, -28, 6, 7, 'f8d870') + '</g>' + line('M206 134 q6 22 0 34 M192 142 q3 14 -2 24', 'a8c4d0', 4)
    A = on(flat('1c1a28'), s); return done(paper(put(A, name, 'chonburi', 180, 196, 'fbf4de', 0, 124, '1c1a28', 8), .08))


def standoff(name):
    """Noon, and only one of them will ride away"""
    A = on(flat('d84818'), box(0, 0, W, H, 'url(#s)') + oval(135, 196, 128, 128, 'fce4a0') + area('M0 372 L40 350 L90 366 L150 344 L210 368 L270 350 V480 H0Z', 'a83414') + box(0, 384, W, 100, '7c2410'), fade('s', (0, 'b82c14'), (1, 'f8a040'))); A = put(A, name, 'bevan', 160, 212, '2c0e08', 0, -44, None, 6, 0); q = '140604'
    def gunman(x, s, e): return f'<g transform="translate({x} 392) scale({s * e} {s})">' + area('M-9 -8 L-15 60 H-6 L0 6 L7 60 H16 L10 -8Z', q) + area('M-24 0 Q-20 -46 -7 -54 H8 Q22 -46 26 -4 L10 6 L-10 8Z', q) + oval(0, -63, 8.5, 10, q) + area('M-22 -66 Q0 -58 22 -66 Q12 -72 10 -84 Q0 -78 -10 -84 Q-12 -72 -22 -66Z', q) + line('M22 -12 L30 14', q, 6) + '</g>' + area(f'M{x - 12 * s} {392 + 58 * s} L{x + 14 * s} {392 + 58 * s} L{x + 40 * e} 480 H{x + 4 * e}Z', q, 'opacity=".4"')
    return done(paper(on(A, gunman(46, 1.18, 1) + gunman(226, .80, -1) + line('M142 392 V346 M142 372 h-14 v-14 M142 380 h13 v-18', q, 8)), .07))


def rings(name):
    """1927: a city of towers, and rings of light that bring something to life"""
    s = box(0, 0, W, H, 'url(#s)'); r = R(name, 'towers')
    for e in (-1, 1):
        for k in range(6): x = 135 + e * (44 + k * 17); y = 210 - k * 36; s += area(f'M{x} 480 V{y} l{e * 6} -14 v-12 l{e * 6} 0 v12 l{e * 6} 14 V480Z', ('2c2010', '3c2c14', '4c381a')[k % 3]) + ''.join(box(x + (4 if e > 0 else -15) + i * 6, y + 14 + j * 15, 2.6, 7, 'fcd068', 0, f'opacity="{r.choice((.15, .85))}"') for j in range(int((400 - y) / 15)) for i in range(2))
    s += ''.join(line(f'M135 0 L{x} 480', 'fce8a8', 9, 'opacity=".07"') for x in range(-60, 360, 42)); A = on(flat('140e08'), s, fade('s', (0, '6c4c18'), (.5, '2c1e0c'), (1, '0c0804'))); hoop = lambda y, part: ''.join(f'<path d="M{135 - w} {y} A{w} {w * .22} 0 0 {part} {135 + w} {y}" fill="none" stroke="#{q}" stroke-width="{z}" opacity="{o}"/>' for w, q, z, o in ((122, 'fcd068', 13, .20), (122, 'fce08c', 6, .5), (122, 'fffbe4', 2.4, 1)))
    A = on(A, ''.join(hoop(y, 1) for y in (120, 200, 280, 360))); A = put(A, name, 'righteous', 164, 316, down((.15, 'fff4c4'), (.5, 'e8b040'), (.52, '8c5c14'), (.85, 'f8dc80')), 0, 0, '1c1206', 5); return done(on(A, ''.join(hoop(y, 0) for y in (120, 200, 280, 360))))


def liner(name):
    """She can't sink, they said"""
    r = R(name, 'cold'); s = box(0, 0, W, H, 'url(#s)') + stars(r, 80, 300) + ''.join(box(x - 8, 44, 16, 62, 'd89038', 2) + box(x - 8, 44, 16, 16, '181418', 2) for x in (108, 162)) + box(70, 96, 130, 30, 'f0ece0', 3) + ''.join(box(76 + i * 13, 104, 7, 8, 'f8d060', 1) for i in range(10)) + box(48, 122, 174, 24, 'f0ece0', 3) + ''.join(oval(58 + i * 14, 134, 3.4, 3.4, 'f8d060') for i in range(12)) + line('M135 98 V14', 'c8b890', 3)
    s += area('M8 144 Q135 128 262 144 Q250 330 176 440 H94 Q20 330 8 144Z', '14161c') + area('M135 134 Q200 136 262 144 Q250 330 176 440 H135Z', '1e222c') + area('M64 380 Q135 396 206 380 Q194 412 176 440 H94 Q76 412 64 380Z', '8c2018') + line('M8 150 Q135 134 262 150', 'e8d8a0', 3.6) + line('M135 136 V438', '2c323e', 2)
    s += box(0, 430, W, 60, '081828') + ''.join(line(f'M{r.uniform(-10, W):.0f} {y} q12 -5 24 0', '3c6484', 2) for y in range(438, 480, 9) for _ in range(4)) + area('M196 440 L212 372 L226 390 L240 340 L262 384 L280 370 V440Z', 'd4e8f0') + area('M240 340 L262 384 L280 370 V440 H236Z', '9cc0d4') + area('M66 440 Q94 418 135 436 Q176 418 204 440 Z', 'dceaf0')
    return done(paper(put(on(flat('0c1428'), s, fade('s', (0, '081020'), (1, '1c3860'))), name, 'archivoblack', 136, 196, 'f4ecd8', 0, 28, None, 6, 0), .03))


def barrel(name):
    """He turns, and he's faster than you"""
    r = R(name, 'shot'); t = np.arctan2(Y - H / 2, X - W / 2); D = np.hypot(X - W / 2, Y - H / 2); a = ((t + D * .020) % (math.tau / 7)) / (math.tau / 7); A = flat('101012'); A = np.where((D < 330)[..., None], (rgb('3c3c42') * (.45 + .9 * np.clip(np.abs(a * 2 - 1), 0, 1))[..., None]), A); w = np.clip((126 - D) * 1.2, 0, 1)[..., None]; A = A * (1 - w) + rgb('f6f4ee') * w; A = np.where(((D > 126) & (D < 133))[..., None], rgb('0a0a0c'), A)
    A = put(A, name, 'Anton', 126, 188, '121214', 0, 0, None, 6, 0); foot = [46, 66, 58, 96, 88, 60, 74, 120, 92, 64, 80, 52]; s = area('M-5 -5 H275 V40 ' + ' '.join(f'Q{270 - i * 23.5 - 2:.0f} {f + 34} {270 - i * 23.5 - 12:.0f} {f} T{270 - (i + 1) * 23.5:.0f} {f - 24}' for i, f in enumerate(foot)) + ' V-5Z', 'b80c14', 'opacity=".93"'); return done(on(A, s + splash(r, 60, 60, 6, 'b80c14', 1, drops=0)))


# ---- Cult ----

def lash(name):
    """Milk, a bowler hat, and one eye that's made up"""
    A = on(flat('f07c18'), area('M135 10 L292 470 H-22Z', 'fbf4e8') + line('M135 10 L292 470 H-22Z', '141014', 9)); A = put(A, name, 'chango', 172, 226, '141014', 0, 72, None, 6, 0); M = shift(mask(name, 'chango', 172, 226), 0, 72)
    s = '<g transform="translate(135 128) rotate(-8)">' + oval(0, 26, 66, 11, '141014') + area('M-42 24 Q-46 -34 0 -36 Q46 -34 42 24 Q0 36 -42 24Z', '1c181c') + area('M-43 12 Q0 26 43 12 V24 Q0 36 -42 24Z', 'e02818') + line('M-26 -10 Q-22 -24 -8 -28', '5c545c', 5) + '</g><g transform="translate(46 428)">' + ''.join(area(f'M{-3 + k * 9 - 2} 8 L{k * 13 - 4} {38 - abs(k) * 3} L{3 + k * 9 + 2} 8Z', '141014') for k in range(-3, 4)) + area('M-36 0 Q0 -30 36 0 Q0 26 -36 0Z', 'ffffff') + line('M-36 0 Q0 -30 36 0 Q0 26 -36 0Z', '141014', 5) + oval(0, -2, 12, 12, '3c8cc8') + oval(0, -2, 6, 6, '141014') + '</g>'
    return done(paper(on(A, s), .04))


def van(name):
    """A yellow bus that only starts when everybody pushes"""
    A = on(flat('fcc818'), box(0, 370, W, 74, 'fdf6e4') + box(0, 444, W, 40, 'f0b008')); A = put(A, name, 'fredoka', 186, 270, '2464a8', 0, -46, 'fdf6e4', 6, .15); q = '2c2420'
    def runs(x, y, s): return f'<g transform="translate({x} {y}) scale({s})">' + oval(3, -40, 6, 7, q) + line('M0 -30 L-4 -8 M-4 -8 L8 4 L4 20 M-4 -8 L-12 6 L-24 4 M0 -28 L14 -20 L20 -26 M0 -28 L-12 -18 L-8 -8', q, 5.4) + '</g>'
    s = '<g transform="translate(176 402)">' + area('M-70 22 V-22 Q-70 -46 -46 -46 H52 Q70 -46 74 -16 L76 22Z', 'f8b400') + area('M-70 -4 V-24 Q-70 -46 -46 -46 H52 Q68 -46 73 -20 V-4Z', 'fdf6e4') + ''.join(box(-60 + i * 29, -37, 24, 21, '9cd0e0', 4) for i in range(4)) + area('M58 -37 H60 Q68 -34 70 -16 H58Z', '9cd0e0') + line('M-70 -4 H75', 'c88800', 2.4) + line('M0 -14 V22 M28 -14 V22', 'c88800', 1.8) + box(70, 12, 9, 8, 'd0d4d8', 2) + oval(72, 2, 4.6, 5.4, 'fffbe0') + ''.join(oval(x, 24, 14, 14, q) + oval(x, 24, 6.4, 6.4, 'd8dce0') for x in (-42, 48)) + '</g>'
    return done(paper(on(A, s + runs(76, 420, 1.0) + runs(48, 422, .86) + runs(20, 420, 1.05)), .04))


def idol(name):
    """Take it, put the bag of sand there, and run"""
    r = R(name, 'temple'); s = box(0, 0, W, H, 'url(#s)') + ''.join(box(x - 4, y, 60, 28, q, 3) for j, y in enumerate(range(0, 480, 32)) for x, q in ((-j % 2 * 30, '3c3420'), (62 - j % 2 * 30, '342c1a'), (150 + j % 2 * 30, '342c1a'), (212 + j % 2 * 30, '3c3420'))) + oval(135, 176, 142, 142, 'url(#b)') + ''.join(line(smooth([(x + c * math.cos(t) * r.uniform(.6, 1.2), y + c * math.sin(t) * r.uniform(.6, 1.2)) for t in np.linspace(0, 5.4, 6)]), '4c4436', 2, 'opacity=".5"') for x, y, c in ((70, 110, 20), (196, 96, 26), (90, 250, 24), (206, 226, 18), (140, 60, 14))) + area('M96 0 H174 L250 480 H20Z', 'fce8a0', 'opacity=".20"')
    s += area('M56 480 V424 H40 V396 H230 V424 H214 V480Z', '6c5c40') + box(40, 396, 190, 9, '948060') + ''.join(box(66 + i * 30, 436, 20, 30, '54462e', 2) + line(f'M{70 + i * 30} 442 h12 v8 h-8 v8 h10', '948060', 2.4) for i in range(5)); A = on(flat('1c160c'), s, fade('s', (0, '1c1a10'), (1, '0c0a06')) + '<radialGradient id="b" cx=".4" cy=".3" r=".8"><stop offset="0" stop-color="#a89c84"/><stop offset=".6" stop-color="#6c6250"/><stop offset="1" stop-color="#2c281e"/></radialGradient>')
    ink = down((.18, 'fff0a0'), (.36, 'f8c030'), (.50, 'b87414'), (.56, 'f0b028'), (.72, 'fcdc70'), (.84, 'a86410')); A = put(A, name, 'bowlbyone', 166, 280, ink, 0, 4, '3c2408', 6, .6); M = shift(mask(name, 'bowlbyone', 166, 280), 0, 4); far = edt(M) / K; A = np.where((M & (far > 3) & (far < 5.4) & ~shift(M, 7, 7))[..., None], rgb('fffbe0'), A); return done(A)


def bench(name):
    """A box of chocolates, and somebody who has a lot to tell"""
    A = on(flat('a8d4ec'), box(0, 0, W, H, 'url(#s)') + oval(44, 40, 90, 54, '5c9c4c') + oval(140, 10, 90, 44, '4c8c40') + oval(246, 44, 70, 58, '5c9c4c') + ''.join(oval(x, y, 26, 17, '74b05c') for x, y in ((30, 56), (90, 34), (180, 32), (238, 66))) + area('M0 392 Q135 372 270 392 V480 H0Z', '78b058') + box(0, 440, W, 44, 'd8ccb0'), fade('s', (0, '88c0e4'), (1, 'e8f4f4'))); A = put(A, name, 'yesevaone', 178, 258, 'fcfaf2', 0, -8, '2c4c78', 6, .2); q = '4c3424'
    s = ''.join(box(30, 372 + k * 13, 210, 9, '7c5438', 2) for k in range(3)) + box(24, 416, 222, 10, '8c6040', 3) + line('M46 424 V456 M224 424 V456 M34 368 V424 M236 368 V424', q, 7) + '<g transform="translate(178 398)">' + area('M-22 22 Q-27 -26 0 -32 Q27 -26 22 22Z', 'f0e8d4') + area('M-5 -32 L0 -8 L5 -32Z', '5c7ca4') + line('M-10 22 V54 M10 22 V54', 'e4d8bc', 13) + oval(-11, 57, 10, 5, 'd8dce0') + oval(9, 57, 10, 5, 'd8dce0') + oval(0, -46, 12, 14, 'e8b890') + area('M-13 -48 Q-13 -62 0 -62 Q13 -62 13 -48 Q0 -55 -13 -48Z', q) + '</g>' + box(94, 396, 46, 20, 'c02838', 3) + line('M117 396 V416 M94 406 H140', 'f8d878', 3) + box(56, 392, 32, 24, '8c6844', 4) + line('M66 392 q6 -8 12 0', '6c4c30', 3)
    return done(paper(on(A, s + '<g transform="translate(222 142) rotate(-32) scale(1.1)">' + area('M0 -40 Q17 -18 10 14 L3 26 L0 46 L-2 26 Q-15 -8 0 -40Z', 'ffffff') + line('M0 -30 L1 44', 'b8c4cc', 1.6) + '</g>'), .03))


def dream(name):
    """If it falls, you're awake"""
    r = R(name, 'fold'); s = box(0, 0, W, H, 'url(#s)')
    for f in (1, -1):
        for k in range(11): x, w, h = k * 26 - 10, 24, r.uniform(50, 120); y = 330 - h if f == 1 else 0; q = ('4c5c6c', '3c4a58', '5c6c7a')[k % 3]; s += box(x, y, w, h, q) + ''.join(box(x + 4 + i * 6, y + 6 + j * 11, 3.4, 6, 'f0d8a0' if r.random() < .4 else '2c3844') for j in range(int(h / 11) - 1) for i in range(3))
    s += box(0, 326, W, 160, 'url(#t)') + oval(135, 432, 70, 10, '1c0c04', 'opacity=".5"') + '<g transform="translate(135 410) rotate(5)">' + oval(0, 0, 46, 11, 'url(#g)') + area('M-46 0 Q0 26 46 0 Q22 18 4 24 L0 36 L-4 24 Q-22 18 -46 0Z', '8c6428') + box(-4, -38, 8, 38, 'd8b060', 4) + oval(0, -40, 6, 5, 'f8e4a0') + '<ellipse rx="58" ry="15" fill="none" stroke="#f8e4a0" stroke-width="1.6" opacity=".45"/></g>'
    return done(paper(put(on(flat('8ca4b4'), s, fade('s', (0, '6c8494'), (1, 'dce0dc')) + fade('t', (0, '6c4424'), (1, '3c2210')) + fade('g', (0, '8c6428'), (.4, 'fcecb0'), (1, 'a87c34'), across=True)), name, 'archivoblack', 176, 252, 'f8f4ea', 0, -40, '1c2834', 7), .03))


# ---- Adventure, and what comes at night ----

def tracks(name):
    """At eighty-eight miles an hour"""
    r = R(name, 'fast'); s = box(0, 0, W, H, 'url(#s)') + stars(r, 50, 240) + area('M0 330 L60 306 L130 322 L200 300 L270 324 V350 H0Z', '10142c') + area('M116 330 H154 L300 480 H-30Z', '20222c') + ''.join(area(f'M{134 - w} {y} h{2 * w} l{w * .5} {h} h{-3 * w}z', 'e8dcb0') for y, h, w in ((352, 10, 1.6), (376, 16, 2.6), (412, 26, 4)))
    bolt = 'M212 -6 L186 62 L206 58 L170 132 L188 128 L158 200'; s += line(bolt, '6cb8ff', 13, 'opacity=".35"') + line(bolt, 'eaf6ff', 4.4)
    for e in (-1, 1):
        for q, w, up in (('e83010', 1.0, 46), ('f88018', .72, 34), ('fce060', .40, 20)):
            P, Q = [], []
            for k in range(15): u = k / 14; x = 135 + e * (13 + u ** 1.7 * 108); y = 334 + u ** 1.7 * 150; z = (2 + u ** 1.7 * 17) * w; P.append((x - z, y - (up * (.3 + u) * (1 if k % 2 else .35)) * r.uniform(.7, 1.1))); Q.append((x + z, y))
            s += area('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in P + Q[::-1]) + 'Z', q)
    A = on(flat('0c1030'), s, fade('s', (0, '060a20'), (.7, '3c2c70'), (1, 'e87848'))); return done(put(A, name, 'fugazone', 200, 240, down((.10, 'fcf080'), (.30, 'f8a020'), (.46, 'd82818'), (.60, 'f87028')), 0, -56, '1c50b0', 7))


def shark(name):
    """She only went for a swim"""
    r = R(name, 'sea'); s = box(0, 0, W, 64, 'e8f0ec') + box(0, 60, W, 420, 'url(#s)') + line('M0 62 q17 -9 34 0 t34 0 t34 0 t34 0 t34 0 t34 0 t34 0 t34 0', 'ffffff', 5) + '<g transform="translate(150 60)">' + oval(24, -9, 7, 7, '5c3420') + line('M20 -3 Q0 2 -30 0 M14 -4 L36 -26 L52 -14 M-30 0 L-48 -6', 'e8b088', 6.6) + '</g>'
    s += area('M135 214 Q206 280 224 480 H46 Q64 280 135 214Z', '5c6c78') + area('M135 214 Q150 228 162 246 Q196 330 200 480 H70 Q74 330 108 246 Q120 228 135 214Z', '7c8c98') + area('M82 480 Q84 380 108 330 Q135 302 162 330 Q186 380 188 480Z', '2c0c10') + area('M98 480 Q100 400 118 372 Q135 356 152 372 Q170 400 172 480Z', '9c2830')
    for e in (-1, 1): s += ''.join(area(f'M{135 + e * x:.0f} {y} l{e * 5} 12 l{-e * 15} 7z', 'fcfaf2') for x, y in ((8, 318), (20, 326), (30, 342), (38, 362), (44, 386), (48, 410), (51, 436), (52, 460))) + oval(135 + e * 52, 300, 5.4, 6.4, '0c0c10') + line(f'M{135 + e * 66} 420 q{e * 9} 10 {e * 6} 34 M{135 + e * 78} 424 q{e * 9} 10 {e * 6} 32', '3c4854', 2.6)
    s += ''.join(f'<circle cx="{r.uniform(20, W - 20):.0f}" cy="{r.uniform(90, 300):.0f}" r="{r.uniform(2, 6):.1f}" fill="none" stroke="#dff4ff" stroke-width="1.4" opacity=".6"/>' for _ in range(22)); return done(paper(put(on(flat('2c7ca8'), s, fade('s', (0, '58b4cc'), (.5, '1c6c9c'), (1, '082c50'))), name, 'AlfaSlabOne', 176, 226, 'd8201c', 0, -46, 'fcfaf2', 5, .3), .03))


def code(name):
    """None of it is real"""
    r = R(name, 'rain'); I = Image.new('L', (W * K, H * K)); d = ImageDraw.Draw(I); f = ImageFont.truetype(os.path.join(FONTS, 'electrolize.ttf'), 19 * K); signs = '0123456789ZXKJHTELFVAZ:=*+<>'; M = mask(name, 'Anton', 224, 400); M = shift(M, 0, 0); n = int(W / 13.5)
    for i in range(n):
        head, long_ = r.randrange(0, 34), r.randrange(12, 30)
        for j in range(28):
            G = Image.new('L', (15 * K, 20 * K)); ImageDraw.Draw(G).text((1 * K, -2 * K), r.choice(signs), 255, f); G = G.transpose(Image.Transpose.FLIP_LEFT_RIGHT); u = (head - j) % 34; v = max(1 - u / long_, 0); x, y = int((i * 13.5 + 1) * K), int((j * 17.4 - 2) * K); lit = M[min(y + 9 * K, H * K - 1), min(x + 6 * K, W * K - 1)]; b = (214 + 41 * v) if lit else (12 + 46 * v); I.paste(int(b), (x, y), G)
    L = np.asarray(I, float) / 255; A = flat('000602') + gaussian_filter(L, 3 * K)[..., None] * rgb('10ff50') * .75 + gaussian_filter(M.astype(float), 7 * K)[..., None] * rgb('0c7c30') * .75; hot = np.clip((L - .82) * 6, 0, 1)[..., None]; q = rgb('18d848') * (1 - hot) + rgb('d8ffe0') * hot; return done(A * (1 - L[..., None]) + q * np.maximum(L, 0)[..., None])


def amber(name):
    """There's a drop of blood in it, and that turned out to be enough"""
    r = R(name, 'old'); P = [(135 + (118 + 9 * math.sin(3 * t + 1) + 6 * math.sin(5 * t)) * math.cos(t), 240 + (206 + 12 * math.sin(2 * t) + 9 * math.sin(4 * t + 2)) * math.sin(t)) for t in np.linspace(0, math.tau, 40, endpoint=False)]; s = box(0, 0, W, H, '14100c') + ''.join(oval(r.uniform(0, W), r.uniform(0, H), c * 1.4, c, '241c14') for c in (r.uniform(8, 26) for _ in range(60))) + area(smooth(P), 'url(#a)') + ''.join(oval(r.uniform(50, 220), r.uniform(60, 420), c, c, 'fff0b0', 'opacity=".5"') for c in (r.uniform(1.5, 5) for _ in range(26))) + line(smooth([(135 + (x - 135) * .93, 240 + (y - 240) * .95) for x, y in P]), 'fff0a8', 3, 'opacity=".35"') + f'<ellipse cx="78" cy="118" rx="16" ry="50" transform="rotate(24 78 118)" fill="#fff8d8" opacity=".6"/>'
    A = put(on(flat('14100c'), s, '<radialGradient id="a" cx=".42" cy=".36" r=".7"><stop offset="0" stop-color="#ffd858"/><stop offset=".45" stop-color="#f89818"/><stop offset=".8" stop-color="#c05808"/><stop offset="1" stop-color="#6c2804"/></radialGradient>'), name, 'archivoblack', 154, 232, '4c1804', 0, 34, None, 6, .2); q = '2c1004'
    return done(on(A, '<g transform="translate(150 92) rotate(-14) scale(1.25)">' + oval(0, 0, 7, 9, q) + oval(18, 3, 17, 5.4, q) + oval(-9, 4, 5, 5, q) + line('M-12 7 L-28 22', q, 2) + line('M-2 7 L-14 18 L-12 36 M2 8 L-2 22 L4 38 M6 7 L14 20 L10 38 M8 5 L24 16 L28 34', q, 1.7) + f'<ellipse cx="18" cy="-13" rx="22" ry="6" transform="rotate(-28 18 -13)" fill="#{q}" opacity=".45"/>' + '</g>'))


def house(name):
    """You can take your house along, with enough balloons"""
    r = R(name, 'up'); s = box(0, 0, W, H, 'url(#s)') + ''.join(oval(x + a, y + b, c, c * .62, 'ffffff', 'opacity=".9"') for x, y in ((36, 396), (244, 350), (238, 446)) for a, b, c in ((-20, 4, 22), (0, -4, 28), (22, 4, 22))); P = []
    for _ in range(4000):
        t, u = r.uniform(0, math.tau), math.sqrt(r.random()); x, y = 135 + 124 * u * math.cos(t), 172 + 158 * u * math.sin(t)
        if all((x - a) ** 2 + (y - b) ** 2 > 21 ** 2 for a, b in P): P.append((x, y))
    s += ''.join(line(f'M{x:.0f} {y:.0f} Q{(x + 135) / 2:.0f} 350 135 388', '7c8c98', .8) for x, y in P[::3]) + ''.join(f'<g transform="translate({x:.1f} {y:.1f})">' + oval(0, 0, 15, 17.5, q) + oval(-5, -6, 3.4, 5, 'ffffff', 'opacity=".55"') + area('M-3 20 L0 16 L3 20Z', q) + '</g>' for (x, y), q in ((p, r.choice(('f04848', 'f89028', 'f8d030', '58c060', '38a8d8', '7c68d0', 'f078b0'))) for p in sorted(P, key=lambda p: p[1])))
    s += '<g transform="translate(135 422)">' + box(-32, -6, 64, 40, 'f4d8a0') + area('M-40 -4 L0 -36 L40 -4Z', '7c5c94') + box(16, -32, 9, 22, 'b05840') + box(-7, 8, 14, 26, 'a85838', 1) + box(-26, 4, 13, 13, 'a8dcec', 1) + box(13, 4, 13, 13, 'a8dcec', 1) + area('M-10 -8 L0 -18 L10 -8Z', 'f4d8a0') + box(-36, 34, 72, 5, '8c7050') + '</g>'
    return done(put(on(flat('78c0e8'), s, fade('s', (0, '58a8e0'), (1, 'd4eef8'))), name, 'LilitaOne', 176, 250, 'ffffff', 0, -66, '2c3c68', 7, .3))


def fish(name):
    """Somewhere in all that sea is his son"""
    r = R(name, 'reef'); s = box(0, 0, W, H, 'url(#s)') + ''.join(area(f'M{x} -5 L{x + 26} -5 L{x - 30} 480 H{x - 96}Z', 'ffffff', 'opacity=".08"') for x in (60, 130, 210, 280))
    for x, q in ((14, 'e86ca0'), (62, 'c858b8'), (112, 'f08cb0'), (160, 'b850a8'), (210, 'e86ca0'), (256, 'c858b8')): s += ''.join(line(f'M{x + k * 9 - 18} 486 q{r.uniform(-14, 14):.0f} -30 {r.uniform(-12, 12):.0f} {-r.uniform(46, 80):.0f}', q, 9) for k in range(5))
    s += ''.join(f'<circle cx="{r.uniform(14, W - 14):.0f}" cy="{r.uniform(10, 400):.0f}" r="{r.uniform(2, 7):.1f}" fill="none" stroke="#e8fcff" stroke-width="1.6" opacity=".7"/>' for _ in range(16)); A = on(flat('1c8cb8'), s, fade('s', (0, '48c8dc'), (1, '0c5080'))); M = shift(mask(name, 'chango', 196, 330), 0, -18); far = edt(~M) / K; A = cast(A, far < 6, 5, 8, 6, .35); lay(A, far < 6, '141418'); v = Y + 7 * np.sin(X / 26) - 18; lay(A, M, 'f87818'); lay(A, M & ((v % 104) < 46), '141418'); lay(A, M & ((v % 104) > 7) & ((v % 104) < 39), 'fcfaf4'); shade = np.clip(1.08 - (X / W) * .22, 0, 1.1)[..., None]; A = np.where(M[..., None], np.clip(A * shade, 0, 1), A); e = -1 if nr(name) % 2 else 1
    g = f'<g transform="translate({135 + e * 78} 424) scale({e} 1)">' + area('M-30 0 L-46 -13 Q-40 0 -46 13Z', 'f87818') + oval(0, 0, 31, 18, 'f87818') + area('M8 -17 Q2 0 8 17 L16 15 Q10 0 16 -15Z M-14 -16 Q-20 0 -14 16 L-6 17 Q-12 0 -6 -17Z', 'fcfaf4') + oval(21, -4, 4.4, 4.4, 'ffffff') + oval(22, -4, 2.4, 2.4, '141418') + area('M-6 -16 Q2 -28 12 -15Z', 'f87818') + '</g>'; return done(on(A, g))


def telly(name):
    """Seven days, and it's not plugged in"""
    g = np.random.default_rng(nr(name) + 70); A = on(flat('0c1218'), oval(135, 206, 210, 230, 'url(#g)') + box(16, 62, 238, 300, '2c2420', 16) + box(22, 68, 226, 288, '3c322c', 14) + box(30, 76, 210, 240, '0c0c0e', 22) + ''.join(oval(x, 336, 9, 9, '1c1814') + line(f'M{x} 336 l5 -6', 'a89878', 2.4) for x in (196, 224)) + ''.join(line(f'M44 {326 + k * 7} H140', '1c1814', 3) for k in range(4)) + line('M112 62 L70 8 M150 62 L206 14', '5c5450', 4) + area('M50 362 h24 l-8 30 h-10z M196 362 h24 l-6 30 h-10z', '1c1814'), glow('g', (0, '5c84a0a0'), (1, '0c121800')))
    screen = layer(box(38, 84, 194, 224, 'ffffff', 26))[..., 3] > .5; n = np.repeat(np.repeat(g.random((H, W // 2 + 1)), K, 0), K * 2, 1)[:H * K, :W * K]; rows = np.repeat(g.random(H // 6 + 1), 6 * K)[:H * K, None] * .3; M = shift(mask(name, 'Anton', 142, 196), 0, -44); slip = (g.random(H // 9 + 1) < .22) * g.integers(-9, 9, H // 9 + 1); L = np.stack([np.roll(M[y], int(slip[y // (9 * K)] * K)) for y in range(H * K)]); q = np.where(L, .05 + .16 * n, .46 + .46 * n + rows * .4); q *= 1 - .45 * np.clip(np.hypot((X - 135) / 120, (Y - 196) / 140), 0, 1.3) ** 3; A = np.where(screen[..., None], np.clip(q[..., None] * np.array([.88, 1.0, 1.10]), 0, 1), A); k = '08080a'
    s = area('M76 480 Q72 400 88 356 Q96 306 135 300 Q176 306 184 356 Q198 400 194 480Z', k) + ''.join(line(f'M{x} {310 + abs(x - 135) * .6:.0f} Q{x + (x - 135) * .5:.0f} 400 {x + (x - 135) * .35:.0f} 480', '26262c', 2) for x in range(98, 178, 9)) + ''.join(area(f'M{x - 14} 392 Q{x - 17} 356 {x - 11} 344' + ''.join(f' L{x - 10 + i * 6} {330 + abs(i - 1.5) * 5:.0f} q3 -4 5 0 l0 16' for i in range(4)) + f' Q{x + 17} 372 {x + 12} 392Z', 'b8c4c0') + ''.join(area(f'M{x - 9 + i * 6} {334 + abs(i - 1.5) * 5:.0f} h3 v4 h-3z', '3c2c2c') for i in range(4)) for x in (48, 218)); return done(on(A, s))


def ring(name):
    """One of them, for all the others"""
    r = R(name, 'fire'); s = box(0, 0, W, H, 'url(#s)') + area('M-10 480 L70 330 L104 300 H166 L200 330 L290 480Z', '0c0606') + oval(135, 292, 90, 60, 'url(#v)') + ''.join(oval(r.uniform(0, W), r.uniform(0, 440), c, c, 'fcb040', f'opacity="{r.uniform(.4, 1):.2f}"') for c in (r.uniform(.8, 2.6) for _ in range(60))); A = on(flat('140404'), s, fade('s', (0, '0c0408'), (.6, '4c100c'), (1, '1c0604')) + glow('v', (0, 'ffc040'), (.4, 'f8501880'), (1, '4c100c00')))
    q = lambda w, c, o: f'<ellipse cx="135" cy="212" rx="112" ry="150" fill="none" stroke="{c}" stroke-width="{w}" opacity="{o}"/>'; marks = ''.join(f'<g transform="translate({135 + 112 * math.cos(a):.1f} {212 + 150 * math.sin(a):.1f}) rotate({math.degrees(math.atan2(150 * math.cos(a), -112 * math.sin(a))):.0f})">' + line('M-7 4 q3 -9 7 -2 q4 8 7 -3 M-3 -5 h5', 'fff4b0', 1.8) + '</g>' for a in np.linspace(0, math.tau, 38, endpoint=False)); A = on(A, q(46, '#f88018', .16) + q(30, '#5c3008', 1) + q(26, 'url(#o)', 1) + q(9, '#fff4c0', .35) + marks, '<linearGradient id="o" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff0a8"/><stop offset=".3" stop-color="#d89820"/><stop offset=".55" stop-color="#8c5410"/><stop offset=".75" stop-color="#f8cc50"/><stop offset="1" stop-color="#a86c18"/></linearGradient>')
    return done(put(A, name, 'chonburi', 128, 178, down((.24, 'fff0b0'), (.45, 'f0b030'), (.64, 'c87818')), 0, -28, '2c0a04', 5, .5))


# ---- What's on which digit ----

old = lambda how, o: lambda name: how(name, o)
O = cinema.FACES
FILMS = dict(spiral=spiral, birds=birds, lamppost=lamppost, tower=tower, shower=shower, moonface=moonface, standoff=standoff, rings=rings, liner=liner, barrel=barrel, lash=lash, van=van, idol=idol, bench=bench, dream=dream, tracks=tracks, shark=shark, code=code, amber=amber, house=house, fish=fish, telly=telly, ring=ring,
             **{k: old(*O[f]) for k, f in dict(monolith='film_monolith', katana='film_katana', corridor='film_corridor', moonride='film_moon_ride', balloon='film_red_balloon', noir='film_red_and_rain', hotel='film_pink_hotel', lights='film_red_lights', dunes='film_dunes', paris='wave_paris').items()})
FACES = {        # For 0 to 9, ':', AM, PM and nothing
    'movies_classic': 'spiral monolith birds lamppost tower shower moonface standoff rings liner barrel lamppost standoff rings'.split(),
    'movies_cult': 'lash katana van corridor idol lights noir paris hotel bench dream van bench lights'.split(),
    'movies_night_out': 'moonride tracks shark balloon code amber dunes house fish telly ring house dunes code'.split(),
}

if __name__ == '__main__':
    to, only = sys.argv[1], sys.argv[2:]
    if only and only[0] == 'try':          # Each scene with some digit: movies.py out try [scene ...]
        os.makedirs(os.path.join(to, 'try'), exist_ok=True)
        for k, film in enumerate(only[1:] or FILMS): Image.fromarray((np.clip(FILMS[film](str(k % 10)), 0, 1) * 255).round().astype('uint8')).save(os.path.join(to, 'try', film + '.png'))
        sys.exit()
    for face, films in FACES.items():
        if only and face not in only: continue
        os.makedirs(os.path.join(to, face), exist_ok=True)
        for name, film in zip(NAMES, films): Image.fromarray((np.clip(FILMS[film](name), 0, 1) * 255).round().astype('uint8')).convert('RGBA').save(os.path.join(to, face, name + '.png'))
        print(face, flush=True)
