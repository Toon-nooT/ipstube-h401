"""More faces with something else on each digit: python tales.py out-folder [face ...]

fairy_tales: another old story each. clocks_of_all_times: another way to tell the time each. decades: each digit as its own decade would have
drawn it, so 2 is of the twenties and 8 of the eighties. All drawn here. Needs what movies.py needs.
"""
import math
import os
import random
import sys
import numpy as np
from PIL import Image
from paintings import NAMES, H, W, rgb
from lettering import K, done, flat, lay, mask, nr, paper, shift
from cinema import ROWS, X, Y, area, box, cast, edt, fade, gaussian_filter, glow, line, on, oval, smooth
from movies import R, down, put, stars


def sky(*stops): return fade('s', *stops)
def ground(q, *rest): return on(flat(q), *rest)
def pine(x, y, h, q): w = h * .42; return area(f'M{x} {y - h} ' + ' '.join(f'L{x + w * (k + 1) / 3:.0f} {y - h + h * (k + 1) / 3.3:.0f} L{x + w * (k + .4) / 3:.0f} {y - h + h * (k + 1) / 3.3:.0f}' for k in range(3)) + f' L{x + 4} {y} H{x - 4} ' + ' '.join(f'L{x - w * (k + .4) / 3:.0f} {y - h + h * (k + 1) / 3.3:.0f} L{x - w * (k + 1) / 3:.0f} {y - h + h * (k + 1) / 3.3:.0f}' for k in (2, 1, 0)) + 'Z', q)


# ---- Fairy tales ----

def hood(name):
    r = R(name, 'wood'); s = box(0, 0, W, H, 'url(#s)') + ''.join(box(x, 0, w, 420, q) for x, w, q in ((6, 26, '2c4c4c'), (70, 18, '34585a'), (190, 20, '34585a'), (238, 28, '2c4c4c'), (120, 14, '3c6466'))) + area('M96 480 Q150 430 128 392 Q120 372 140 360 L150 360 Q146 378 158 396 Q190 440 190 480Z', 'c8a870') + area('M0 400 Q60 380 116 388 L96 480 H0Z M270 396 Q200 378 156 390 Q190 440 190 480 H270Z', '1c3430')
    s += area('M196 396 Q196 352 214 346 L210 326 L224 338 L240 326 L240 348 Q262 356 262 400Z', '0c1816') + area('M214 352 l12 4 l-10 5z M240 352 l-11 4 l9 5z', 'f8d838') + area('M218 372 L228 378 L238 372 L234 382 H222Z', 'f4f0e0')
    A = put(ground('244040', s, sky((0, '5c8c84'), (1, '1c3834'))), name, 'chango', 184, 262, 'fbf0d8', 0, -62, '1c2c2c', 6); g = '<g transform="translate(136 412) scale(1.2)">' + area('M0 -58 Q-20 -54 -18 -34 L-30 18 H30 L18 -34 Q20 -54 0 -58Z', 'd01c24') + oval(0, -36, 10, 11, 'f4c8a4') + area('M-10 -38 Q0 -50 10 -38 Q8 -46 0 -48 Q-8 -46 -10 -38Z', '5c3420') + oval(-3.6, -35, 1.5, 1.8, '2c1810') + oval(3.6, -35, 1.5, 1.8, '2c1810') + box(-9, 18, 5, 12, '3c2418') + box(4, 18, 5, 12, '3c2418') + area('M18 -2 h20 l-3 16 h-14z', 'a87038') + line('M20 -2 q8 -16 16 0', '7c4c24', 2.6) + area('M0 -58 Q-20 -54 -18 -34 L-30 18 H-12 L-6 -20 Q-14 -40 0 -58Z', 'a81018') + '</g>'
    return done(paper(on(A, g), .04))


def beanstalk(name):
    s = box(0, 0, W, H, 'url(#s)') + ''.join(oval(x + a, y + b, c, c * .6, 'ffffff') for x, y in ((40, 70), (222, 96)) for a, b, c in ((-26, 6, 28), (0, -6, 36), (28, 6, 28))) + '<g transform="translate(214 58)">' + box(-26, -20, 52, 30, 'c0b4d8') + ''.join(box(x, -44, 13, 54, 'a898c8') + area(f'M{x - 3} -44 h19 l-9.5 -18z', 'd84858') for x in (-34, -7, 21)) + box(-5, -4, 10, 14, '5c4c7c', 5) + '</g>' + area('M0 436 Q135 410 270 436 V480 H0Z', '58a040')
    A = put(ground('78c0e8', s, sky((0, '48a0e0'), (1, 'd8f0f0'))), name, 'sniglet', 172, 292, 'fffbe8', 4, 26, '2c5c30', 7, .25); P = [(56 + 34 * math.sin(k * .52), 480 - k * 11.6) for k in range(36)]; g = ''.join(line(' '.join(f'{"M" if k == 0 else "L"}{x + o:.1f} {y:.1f}' for k, (x, y) in enumerate(P)), q, w) for q, w, o in (('2c6c28', 17, 0), ('58a838', 11, -1), ('98d858', 3, -4)))
    for k in range(2, 34, 3): x, y = P[k]; e = 1 if k % 2 else -1; g += area(f'M{x} {y} q{e * 12} -24 {e * 36} -20 q{-e * 6} 24 {-e * 36} 20z', '48a030') + line(f'M{x} {y} l{e * 26} -14', '2c6c28', 1.6)
    return done(paper(on(A, g + '<g transform="translate(94 300) rotate(-12)">' + oval(0, -13, 6, 6.6, 'f4c8a4') + area('M-7 -15 L8 -20 L0 -24Z', 'd84030') + line('M0 -6 V8 M0 8 L-6 20 M0 8 L7 18 M0 -3 L-12 -10 M0 -3 L-10 4', '3c4c90', 4.4) + '</g>'), .03))


def gingerbread(name):
    r = R(name, 'sweet'); C = ('f04858', 'f8c838', '58c070', '48a8e0', 'f088c0'); s = box(0, 0, W, H, 'url(#s)') + ''.join(pine(x, 402, h, q) for x, h, q in ((10, 230, '2c5450'), (60, 190, '244844'), (214, 200, '244844'), (262, 240, '2c5450'))) + box(0, 398, W, 90, 'f4f0f8') + box(36, 236, 198, 172, 'b8703c') + box(36, 236, 198, 172, 'url(#d)') + area('M16 246 L135 118 L254 246Z', '8c4c24')
    s += area('M8 250 L135 112 L262 250 q-8 16 -18 2 q-8 16 -18 0 q-8 16 -18 0 q-9 16 -18 0 q-9 16 -18 0 q-9 16 -18 0 q-9 16 -18 0 q-9 16 -18 0 q-9 16 -18 0 q-9 16 -18 0 q-9 14 -18 0 q-9 14 -18 0 q-9 14 -18 -2z', 'fbf4fc') + ''.join(oval(x, y, 9, 9, C[k % 5]) + oval(x - 3, y - 3, 2.6, 2.6, 'ffffff') for k, (x, y) in enumerate(((135, 146), (108, 176), (162, 176), (80, 208), (190, 208), (135, 200)))) + box(190, 120, 24, 60, '9c5830') + box(187, 114, 30, 12, 'fbf4fc', 5)
    for x in (30, 240): s += ''.join(area(f'M{x - 7} {398 - k * 18} l14 -9 v9 l-14 9z', 'e83848') for k in range(8)) + line(f'M{x - 7} 400 V256 M{x + 7} 400 V256', 'fbf4fc', 3)
    A = put(ground('304c78', s, sky((0, '284878'), (1, 'b8a0c8')) + fade('d', (0, '00000000'), (1, '3c180850'))), name, 'chango', 154, 176, 'fbf4fc', 0, 88, '5c2c14', 7, .3); M = shift(mask(name, 'chango', 154, 176), 0, 88)
    q = np.argwhere(M & (edt(M) / K > 9)); g = ''
    if len(q): g = ''.join(f'<g transform="translate({x / K:.0f} {y / K:.0f}) rotate({r.uniform(0, 180):.0f})">' + box(-5, -1.7, 10, 3.4, r.choice(C), 1.7) + '</g>' for y, x in q[[r.randrange(len(q)) for _ in range(34)]])
    return done(paper(on(A, g), .03))


def pigs(name):
    def pig(x, y, s, e, hat): return f'<g transform="translate({x} {y}) scale({s * e} {s})">' + oval(0, 6, 19, 17, 'f4a8b0') + oval(0, -16, 15, 13.6, 'f8b8c0') + area('M-13 -24 l-2 -12 l10 6z M13 -24 l2 -12 l-10 6z', 'e88c98') + oval(0, -13, 6.4, 4.8, 'e88c98') + oval(-2.3, -13, 1.2, 1.7, '8c3c4c') + oval(2.3, -13, 1.2, 1.7, '8c3c4c') + oval(-6, -20, 1.6, 2.1, '2c1820') + oval(6, -20, 1.6, 2.1, '2c1820') + area('M-19 6 h38 v10 q-19 12 -38 0z', hat) + '</g>'
    s = box(0, 0, W, H, 'url(#s)') + area('M0 370 Q80 344 160 362 T270 350 V480 H0Z', '78b850') + ''.join(oval(x + a, 60 + b, c, c * .6, 'ffffff', 'opacity=".9"') for x in (60, 210) for a, b, c in ((-18, 4, 18), (0, -4, 24), (20, 4, 18)))
    A = put(ground('88ccf0', s, sky((0, '78c4f0'), (1, 'f0f4d8'))), name, 'bubblegumsans', 188, 280, 'f07888', 0, -76, 'fffaf0', 7, .25)
    g = area('M10 420 V378 H78 V420Z', 'f0cc60') + area('M0 384 L44 338 L88 384Z', 'd8a838') + ''.join(line(f'M{x} 384 l3 34', 'c89830', 2) for x in range(14, 78, 9)) + box(34, 396, 20, 24, '8c6420', 2) + box(100, 372, 70, 48, 'a86c3c') + ''.join(line(f'M100 {y} H170', '7c4824', 2) for y in range(380, 420, 9)) + area('M92 376 L135 334 L178 376Z', '6c3c20') + box(126, 394, 18, 26, '4c2814', 2) + box(192, 364, 72, 56, 'c04c38') + ''.join(line(f'M192 {y} H264', 'f0d0b8', 1.4) + ''.join(line(f'M{x + (y // 9 % 2) * 7} {y} v9', 'f0d0b8', 1.4) for x in range(196, 262, 14)) for y in range(373, 420, 9)) + area('M184 368 L228 326 L272 368Z', '4c5470') + box(246, 326, 13, 28, 'a03c2c') + box(219, 392, 18, 28, '3c4460', 2)
    return done(paper(on(A, g + box(0, 418, W, 64, '5c9c40') + pig(46, 440, .92, 1, '4888d0') + pig(136, 442, .92, 1, 'd84838') + pig(226, 440, .92, 1, '388c58')), .03))


def slipper(name):
    r = R(name, 'midnight'); s = box(0, 0, W, H, 'url(#s)') + stars(r, 60, 220) + oval(206, 66, 38, 38, 'fbf4d0') + '<g opacity=".9">' + box(86, 196, 98, 90, '6c74b8') + ''.join(box(x, y, w, 290 - y, '7c84c8') + area(f'M{x - 4} {y} h{w + 8} l{-(w + 8) / 2} -46z', 'c8a8e0') + box(x + w / 2 - 3, y + 14, 6, 12, 'fce890', 3) for x, y, w in ((74, 170, 24), (172, 170, 24), (122, 126, 28))) + '</g>'
    for k in range(9): s += box(80 - k * 11, 286 + k * 22, 110 + k * 22, 23, ('a8a4dc', '9890d0')[k % 2]) + box(110 - k * 4, 286 + k * 22, 50 + k * 8, 23, ('c83c5c', 'b03050')[k % 2])
    A = put(ground('20285c', s, sky((0, '141c4c'), (1, '7c78c0'))), name, 'yesevaone', 176, 262, 'f4f8ff', 0, -58, '2c2c6c', 6, .3)
    return done(paper(on(A, '<g transform="translate(140 424) rotate(-8) scale(1.3)">' + oval(0, 26, 52, 6, '141c4c', 'opacity=".3"') + area('M-44 -26 Q-34 -34 -26 -20 Q-10 4 20 6 Q48 8 52 20 Q52 26 40 26 H6 Q-12 22 -26 2 L-30 26 H-36 L-38 0 Q-46 -14 -44 -26Z', 'c8f0ff', 'opacity=".92"') + area('M-38 -22 Q-30 -24 -24 -14 Q-10 8 18 11 Q-14 14 -30 -8Z', 'ffffff', 'opacity=".9"') + line('M-44 -26 Q-34 -34 -26 -20 Q-10 4 20 6 Q48 8 52 20 Q52 26 40 26 H6 Q-12 22 -26 2 L-30 26 H-36 L-38 0 Q-46 -14 -44 -26Z', '6cb0e0', 2.4) + ''.join(area(f'M{x} {y - z} l{z * .28} {z * .72} l{z * .72} {z * .28} l{-z * .72} {z * .28} l{-z * .28} {z * .72} l{-z * .28} {-z * .72} l{-z * .72} {-z * .28} l{z * .72} {-z * .28}z', 'ffffff') for x, y, z in ((-52, -34, 9), (44, -12, 11), (8, -16, 7))) + '</g>'), .03))


def apple(name):
    s = box(0, 0, W, H, 'url(#s)') + oval(135, 226, 170, 190, 'url(#g)') + line('M150 72 Q144 44 166 18', '4c2c14', 9) + area('M160 52 Q196 14 238 34 Q216 76 160 52Z', '4c9c38') + line('M164 51 Q196 40 230 36', '2c6c24', 2.4) + area('M135 84 Q108 56 66 70 Q8 92 18 194 Q28 300 96 336 Q122 348 135 338 Q148 348 174 336 Q242 300 252 194 Q262 92 204 70 Q162 56 135 84Z', 'url(#a)') + f'<ellipse cx="66" cy="136" rx="16" ry="40" transform="rotate(18 66 136)" fill="#ffffff" opacity=".6"/>'
    s += area('M34 112 Q62 62 112 74 L135 84 L158 74 Q210 62 236 112 Q238 146 228 146 Q218 146 218 124 Q206 116 202 132 V178 Q202 192 192 192 Q182 192 182 178 V140 Q172 126 164 140 V156 Q164 168 154 168 Q145 168 145 156 V134 Q132 122 122 136 V204 Q122 218 111 218 Q100 218 100 204 V138 Q90 126 82 138 V166 Q82 178 73 178 Q64 178 64 166 V126 Q52 118 50 136 Q48 154 40 150 Q32 144 34 112Z', '88d838', 'opacity=".94"') + ''.join(line(d, 'd8f8a0', 4, 'opacity=".7"') for d in ('M106 146 V198', 'M188 138 V172', 'M70 140 V160')) + ''.join(area(f'M{x} {y} q-9 14 0 20 q9 -6 0 -20z', '88d838') for x, y in ((111, 226), (192, 206))) + area('M0 480 V430 Q135 392 270 430 V480Z', '2c2444') + oval(135, 372, 96, 13, '000000', 'opacity=".35"') + ''.join(area(f'M{x} {y - z} l{z * .2} {z * .8} l{z * .8} {z * .2} l{-z * .8} {z * .2} l{-z * .2} {z * .8} l{-z * .2} {-z * .8} l{-z * .8} {-z * .2} l{z * .8} {-z * .2}z', 'c8f088') for x, y, z in ((30, 400, 12), (238, 392, 15), (200, 440, 10), (72, 446, 9)))
    A = put(ground('1c1c34', s, sky((0, '14142c'), (1, '40305c')) + glow('g', (0, '98f05880'), (.7, '58a03c40'), (1, '00000000')) + '<radialGradient id="a" cx=".36" cy=".3" r=".85"><stop offset="0" stop-color="#ff6058"/><stop offset=".5" stop-color="#d01824"/><stop offset="1" stop-color="#6c0814"/></radialGradient>'), name, 'yesevaone', 150, 186, 'fff4e0', 0, 16, '4c0810', 5, .3); return done(paper(A, .03))


def swan(name):
    r = R(name, 'lake'); s = box(0, 0, W, 330, 'url(#s)') + stars(r, 30, 160) + ''.join(pine(x, 324, h, q) for x, h, q in ((14, 120, '243c5c'), (48, 90, '1c3050'), (92, 70, '243c5c'), (180, 74, '243c5c'), (222, 96, '1c3050'), (256, 126, '243c5c'))) + box(0, 320, W, 160, 'url(#w)') + ''.join(line(f'M{r.uniform(-10, 240):.0f} {y} h{r.uniform(20, 60):.0f}', 'ffffff', 1.8, f'opacity="{r.uniform(.2, .6):.2f}"') for y in range(332, 478, 8))
    A = put(ground('243c6c', s, sky((0, '1c2c60'), (1, 'e8a8b8')) + fade('w', (0, 'c898b8'), (1, '2c4478'))), name, 'chonburi', 180, 260, 'fcf8f4', 0, -84, '2c3c68', 6, .25)
    return done(paper(on(A, '<g transform="translate(138 410)">' + oval(4, 30, 78, 9, '1c2c50', 'opacity=".35"') + area('M-62 6 Q-70 -78 -34 -92 Q-6 -98 -6 -74 Q-6 -52 -28 -46 Q-36 -20 -20 -14 Q20 -46 84 -28 Q76 30 14 32 Q-52 34 -62 6Z', 'ffffff') + area('M-22 -72 Q0 -78 6 -62 Q-6 -56 -22 -60Z', 'f08830') + area('M-28 -80 Q-14 -78 -10 -72 L-24 -64Z', '141418') + oval(-32, -78, 2.6, 3, '141418') + area('M0 -12 Q36 -36 80 -26 Q70 14 20 18 Q-6 14 0 -12Z', 'dce4f0') + line('M14 6 Q44 0 70 -14 M10 -4 Q40 -12 72 -22', 'b8c4d8', 2.6) + area('M-46 -92 l3 -14 l6 8 l6 -11 l5 11 l7 -7 l0 14z', 'f8d040') + '</g>'), .03))


def mermaid(name):
    r = R(name, 'waves'); s = box(0, 0, W, 330, 'url(#s)') + oval(135, 172, 122, 122, 'fbf0c8') + stars(r, 40, 120) + box(0, 318, W, 170, 'url(#w)') + ''.join(line(f'M{135 - w} {y} h{2 * w}', 'fbf0c8', 3, f'opacity="{.8 - k * .06:.2f}"') for k, (y, w) in enumerate((328 + i * 11, r.uniform(24, 96)) for i in range(10)))
    A = put(ground('1c5078', s, sky((0, '14345c'), (1, '58b0b8')) + fade('w', (0, '2c84a0'), (1, '0c3458'))), name, 'yesevaone', 156, 214, '1c5078', 0, -68, None, 6, 0); q = '0c2438'
    g = area('M60 480 Q70 420 104 412 Q130 392 166 408 Q210 416 216 480Z', '14304c') + '<g transform="translate(140 408)">' + area('M-12 -2 Q-18 -30 -8 -46 Q-16 -52 -13 -66 Q-8 -78 4 -76 Q16 -72 13 -58 Q24 -40 18 -14 Q14 -6 8 -2Z', q) + area('M-16 -8 Q10 -20 30 -4 Q52 12 74 0 Q90 -8 92 -30 Q104 -26 104 -12 Q118 -18 126 -8 Q112 -2 102 2 Q86 24 56 22 Q20 22 -14 8Z', '1c8c84') + ''.join(line(f'M{x} {-4 + (x > 40) * 8} q6 6 2 14', '58c8b0', 2) for x in (4, 18, 34, 50, 66)) + line('M-8 -40 L-26 -22 L-22 -4', q, 6) + '</g>'
    return done(paper(on(A, g + ''.join(line(f'M{x} {y} q9 -8 18 0 t18 0', 'b8e8f0', 2.2, 'opacity=".6"') for x, y in ((10, 440), (222, 430), (20, 466), (214, 462)))), .03))


def frog(name):
    s = box(0, 0, W, H, 'url(#s)') + ''.join(line(f'M{x} 480 Q{x + a} 300 {x + b} {y}', q, 6) for x, a, b, y, q in ((10, 6, 20, 90, '3c7c38'), (28, -4, 6, 160, '4c9444'), (250, -8, -22, 80, '3c7c38'), (264, -4, -8, 170, '4c9444'))) + ''.join(box(x - 6, y, 12, 46, '7c4c28', 6) for x, y in ((30, 66), (228, 56))) + box(0, 380, W, 110, 'url(#w)') + ''.join(line(f'M{x} {y} h{w}', 'ffffff', 2, 'opacity=".4"') for x, y, w in ((14, 396, 40), (204, 404, 50), (30, 462, 34), (196, 458, 46))) + oval(135, 436, 92, 22, '3c9444') + oval(135, 432, 88, 19, '58b858') + area('M135 432 L226 420 L220 442Z', '389090')
    A = put(ground('a8dcc0', s, sky((0, '78c8c0'), (1, 'e8f4c8')) + fade('w', (0, '48a8b0'), (1, '1c6480'))), name, 'LilitaOne', 178, 250, 'fffbe8', 0, -78, '2c6040', 7, .25)
    return done(paper(on(A, '<g transform="translate(135 392) scale(1.1)">' + oval(-36, 24, 24, 13, '48a038') + oval(36, 24, 24, 13, '48a038') + oval(0, 8, 38, 27, '68c048') + oval(0, 18, 24, 15, 'd8f0a0') + oval(-19, -18, 12, 13, '68c048') + oval(19, -18, 12, 13, '68c048') + ''.join(oval(e * 19, -19, 7.6, 8.6, 'ffffff') + oval(e * 18, -18, 3.8, 4.6, '181c10') for e in (-1, 1)) + line('M-24 4 Q0 20 24 4', '2c6820', 3.4) + area('M-17 -26 L-21 -50 L-9 -38 L0 -54 L9 -38 L21 -50 L17 -26Z', 'f8c828') + ''.join(oval(x, y, 2.8, 2.8, 'e83848') for x, y in ((-21, -52), (0, -56), (21, -52))) + '</g>' + oval(226, 440, 14, 14, 'url(#b)'), '<radialGradient id="b" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff8c0"/><stop offset=".5" stop-color="#f8c028"/><stop offset="1" stop-color="#a86810"/></radialGradient>'), .03))


def lamp(name):
    r = R(name, 'genie'); s = box(0, 0, W, H, 'url(#s)') + stars(r, 60, 330) + ''.join(area(f'M{x - w} 392 V{392 - h} Q{x - w} {392 - h - w * 1.1:.0f} {x} {392 - h - w * 1.8:.0f} Q{x + w} {392 - h - w * 1.1:.0f} {x + w} {392 - h} V392Z', '3c1c5c') for x, w, h in ((34, 24, 26), (84, 15, 50), (228, 26, 30), (184, 14, 56))) + area('M0 392 Q135 372 270 392 V480 H0Z', 'c87838')
    s += area('M206 392 Q250 350 200 322 Q262 300 246 214 Q250 90 160 40 Q90 6 40 70 Q-6 140 22 230 Q40 320 112 332 Q188 340 186 372Z', 'url(#m)') + ''.join(f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round" opacity=".35"/>' for d in ('M50 110 Q70 50 130 46', 'M40 200 Q50 280 110 306', 'M210 120 Q236 190 214 260'))
    A = put(ground('1c0c3c', s, sky((0, '140a34'), (1, 'b04870')) + fade('m', (0, '58d8e8e0'), (.6, '3c8ce0e0'), (1, '7c58d0e0'))), name, 'chango', 158, 228, 'fffbe0', -4, -56, '28387c', 6, .3)
    return done(paper(on(A, '<g transform="translate(118 428) scale(1.15)">' + oval(0, 28, 60, 8, '6c3818', 'opacity=".45"') + area('M-46 -8 Q-10 -22 34 -10 Q58 -14 74 -34 L84 -28 Q66 4 34 14 Q10 26 -14 20 Q-44 14 -46 -8Z', 'url(#l)') + area('M-18 18 H18 L26 30 H-26Z', 'c88018') + f'<path d="M-42 -4 Q-78 -22 -74 4 Q-70 20 -38 10" fill="none" stroke="#e8a828" stroke-width="7"/>' + area('M-16 -16 Q0 -34 16 -15Z', 'f8d060') + oval(0, -31, 4.4, 4.4, 'f8d060') + line('M-30 0 Q0 -10 28 0', 'fff4b0', 3) + '</g>', fade('l', (0, 'fce888'), (.5, 'f0a820'), (1, 'a86010'))), .03))


def braid(name):
    r = R(name, 'tower'); s = box(0, 0, W, H, 'url(#s)') + ''.join(oval(x + a, y + b, c, c * .55, 'ffffff', 'opacity=".8"') for x, y in ((50, 60), (60, 330)) for a, b, c in ((-20, 4, 22), (2, -4, 28), (24, 4, 20))) + area('M0 420 Q90 396 270 424 V480 H0Z', '60a048') + box(190, 118, 66, 320, 'b8a898') + ''.join(box(190 + (j % 2) * 11 + i * 22, 122 + j * 16, 20, 14, ('c8bcac', 'a89888')[(i + j) % 2], 2) for j in range(19) for i in range(3) if 190 + (j % 2) * 11 + i * 22 < 240) + area('M176 122 L223 34 L270 122Z', '8c4878') + box(206, 144, 34, 42, '3c2838', 17) + oval(222, 166, 10, 11, 'f4c8a4') + area('M210 168 Q206 148 222 148 Q240 150 234 170 Q232 156 222 156 Q214 156 210 168Z', 'f8c830')
    s += ''.join(area(f'M{205 - math.sin(k * .12) * 8:.0f} {178 + k * 12} q-10 6 0 13 q10 -6 0 -13z M{213 - math.sin(k * .12) * 8:.0f} {184 + k * 12} q-10 6 0 13 q10 -6 0 -13z', ('f8c830', 'e8a820')[k % 2]) for k in range(20)) + area('M194 424 l12 20 l10 -16z', 'd84060'); return done(paper(put(ground('88c8e8', s, sky((0, '70b8e8'), (1, 'f8f0d8'))), name, 'chonburi', 150, 260, 'fffaf0', -38, 0, '6c3868', 6, .25), .03))


# ---- Clocks of all times ----

def sundial(name):
    s = box(0, 0, W, H, 'url(#s)') + ''.join(area(f'M{r_ * 41 + 6} 480 q-6 -30 {8 if r_ % 2 else -8} -44 q10 14 6 44z', '4c8c38') for r_ in range(7)) + area('M96 480 L108 410 H162 L174 480Z', 'c8b898') + oval(135, 400, 126, 34, '8c7c60') + oval(135, 390, 126, 34, 'e8dcc0') + oval(135, 389, 104, 26, 'd4c4a0') + ''.join(line(f'M{135 + 106 * math.cos(a):.1f} {389 + 27 * math.sin(a):.1f} L{135 + 120 * math.cos(a):.1f} {389 + 31 * math.sin(a):.1f}', '6c5c40', 3) for a in np.linspace(0, math.tau, 24, endpoint=False)) + area('M135 392 L222 372 L226 380Z', '5c4c34', 'opacity=".6"') + area('M100 394 L176 388 L176 326Z', 'b87c30') + area('M100 394 L176 388 L172 384Z', '7c4c18')
    return done(paper(put(ground('f8d878', s + oval(42, 48, 30, 30, 'fff8d0'), sky((0, '58b0e0'), (.7, 'd8f0e8'), (1, 'a8d088'))), name, 'cinzeldecorative' if name not in '15' else 'chonburi', 184, 262, 'fff8e0', 0, -88, '6c4c1c', 6, .25), .05))


def candle(name):
    s = box(0, 0, W, H, 'url(#s)') + oval(135, 96, 190, 190, 'url(#g)') + box(62, 118, 146, 320, 'url(#c)', 14) + oval(135, 122, 73, 15, 'fff4d0') + area('M62 124 Q58 190 74 186 Q86 184 82 150 Q92 130 102 140 Q104 176 114 172 Q122 170 118 138 H62Z', 'fff0c8') + line('M135 124 V98', '2c2018', 5) + area('M135 28 Q166 74 156 96 Q148 112 135 112 Q122 112 114 96 Q106 70 135 28Z', 'f88c18') + area('M135 58 Q152 86 147 98 Q142 106 135 106 Q128 106 123 98 Q120 84 135 58Z', 'fff4b0') + area('M20 438 H250 Q250 466 220 470 H50 Q20 466 20 438Z', 'b8883c') + box(14, 430, 242, 13, 'e0b458', 6) + ''.join(line(f'M{186} {y} H208', '8c5c28', 3) for y in range(160, 430, 27)); A = put(ground('140c14', s, sky((0, '1c1424'), (1, '0c0810')) + glow('g', (0, 'ffb848c0'), (1, 'ff900000')) + fade('c', (0, 'fce8b8'), (.4, 'f0d090'), (1, 'a87c40'), across=False)), name, 'chonburi', 104, 206, '7c2c18', -8, 52, None, 6, .15); return done(paper(A, .03))


def hourglass(name):
    s = box(0, 0, W, H, 'url(#s)') + ''.join(box(x, 40, 11, 400, 'url(#w)', 4) for x in (26, 233)) + box(12, 18, 246, 28, '7c4420', 6) + box(12, 434, 246, 28, '7c4420', 6) + box(12, 18, 246, 8, 'b87440', 4) + box(12, 434, 246, 8, 'b87440', 4); glass = 'M44 46 H226 Q230 180 150 232 Q144 240 150 248 Q230 300 226 434 H44 Q40 300 120 248 Q126 240 120 232 Q40 180 44 46Z'
    s += area(glass, 'dcecec', 'opacity=".32"') + area('M54 120 Q135 132 216 120 Q206 186 146 228 H124 Q64 186 54 120Z', 'f0b850') + box(133, 226, 4, 180, 'f0b850') + area('M52 434 Q56 392 104 372 Q135 340 166 372 Q214 392 218 434Z', 'e8a838') + line(glass, 'f4fcfc', 3.4, 'opacity=".8"') + line('M58 60 Q54 150 96 196 M58 420 Q56 340 92 296', 'ffffff', 6, 'opacity=".5"'); return done(paper(put(ground('2c4858', s, sky((0, '3c6474'), (1, '1c2c3c')) + fade('w', (0, '9c5c30'), (.5, '6c3818'), (1, '9c5c30'), across=True)), name, 'bevan', 168, 262, 'fff6e0', 0, 0, '3c2010', 7, .4), .03))


def cuckoo(name):
    s = box(0, 0, W, H, 'c8d4b0') + ''.join(line(f'M{x} 0 V480', 'b4c49c', 9) for x in range(12, 280, 26)) + line('M100 380 V452 M172 380 V436', '4c3c20', 3) + ''.join(area(f'M{x - 10} {y} q10 -10 20 0 l2 26 q-12 8 -24 0z', '6c4c24') for x, y in ((100, 446), (172, 430))) + box(44, 138, 182, 250, '7c4420') + box(54, 148, 162, 230, '9c5c30') + area('M14 156 L135 30 L256 156 L240 166 L135 60 L30 166Z', '5c2c14') + ''.join(area(f'M{x} {y} q{e * 26} -20 {e * 40} 4 q{-e * 22} 16 {-e * 40} -4z', '4c8c38') for x, y, e in ((58, 126, -1), (212, 126, 1), (100, 78, -1), (170, 78, 1), (52, 372, -1), (218, 372, 1), (62, 230, -1), (208, 230, 1)))
    s += box(108, 78, 54, 58, '2c140a', 6) + area('M108 78 L88 70 V130 L108 136Z M162 78 L182 70 V130 L162 136Z', 'b87440') + oval(135, 112, 17, 15, '48a0d8') + oval(135, 96, 11, 11, '58b0e8') + oval(131, 94, 2.4, 2.8, '181410') + area('M124 97 L108 101 L124 104Z', 'f8a020') + area('M146 112 L168 104 L160 120Z', '3080b8'); return done(paper(put(on(flat('c8d4b0'), s), name, 'bevan', 132, 200, 'fbf0d8', 0, 24, '3c1c0c', 6, .35), .04))


def longcase(name):
    r = R(name, 'tick'); s = box(0, 0, W, H, '2c4840') + ''.join(line(f'M{x} 0 V400', '24403a', 12) for x in range(14, 280, 28)) + box(0, 420, W, 60, '5c3420') + box(0, 414, W, 8, '7c4c2c') + area('M46 62 Q90 14 135 34 Q180 14 224 62 V80 H46Z', '6c3014') + oval(135, 30, 10, 10, 'e0b048') + ''.join(oval(x, 48, 8, 8, 'e0b048') for x in (54, 216)) + box(40, 76, 190, 14, '8c4c24') + box(50, 90, 170, 300, 'url(#m)') + box(38, 388, 194, 62, '6c3014') + box(30, 446, 210, 16, '8c4c24') + box(64, 100, 142, 266, '1c0c06', 8) + box(68, 104, 134, 258, '3c2010', 6) + line('M135 104 V320', 'e0b048', 5) + oval(135, 336, 25, 25, 'c08828') + oval(132, 333, 20, 20, 'f0cc68') + box(60, 400, 150, 38, '7c3c1c', 4) + line('M66 406 H204 V432 H66Z', 'a86434', 2.4)
    s += ''.join(line(f'M{x} 104 V{y}', '8c6c30', 1.6) + box(x - 7, y, 14, 44, 'e0b048', 5) + box(x - 5, y + 2, 4, 40, 'fcecb0', 2) for x, y in ((90, 296), (180, 274))); return done(paper(put(on(flat('2c4840'), s, fade('m', (0, '7c3c1c'), (.5, 'a85c30'), (1, '6c3014'), across=True)), name, 'playfairdisplay' if name not in '4' else 'chonburi', 122, 180, 'fcf0d0', 0, -44, '2c1408', 6, .4), .03))


def watch(name):
    s = box(0, 0, W, H, 'url(#s)') + ''.join(f'<ellipse cx="{135 + math.sin(k * .7) * 16 + (k - 6) * 9:.1f}" cy="{58 - k * 6 + abs(k - 5) * 3:.1f}" rx="9" ry="6" transform="rotate({k * 34} {135 + math.sin(k * .7) * 16 + (k - 6) * 9:.1f} {58 - k * 6 + abs(k - 5) * 3:.1f})" fill="none" stroke="#e8c060" stroke-width="3.4"/>' for k in range(14)) + '<circle cx="135" cy="70" r="20" fill="none" stroke="#c89030" stroke-width="8"/>' + box(121, 84, 28, 26, 'e8b848', 5) + ''.join(line(f'M{124 + i * 5.4:.1f} 86 V108', '9c6820', 2) for i in range(5)) + oval(141, 292, 132, 158, '1c0c10', 'opacity=".4"') + oval(135, 280, 130, 156, 'url(#g)') + oval(135, 280, 116, 141, 'a87420') + oval(135, 280, 111, 136, 'fdf8ec')
    s += ''.join(line(f'M{135 + 107 * math.sin(a):.1f} {280 - 131 * math.cos(a):.1f} L{135 + (94 if k % 5 == 0 else 101) * math.sin(a):.1f} {280 - (116 if k % 5 == 0 else 124) * math.cos(a):.1f}', '2c2420', 3.4 if k % 5 == 0 else 1.4) for k, a in ((k, math.tau * k / 60) for k in range(60))); return done(paper(put(ground('5c1c30', s, sky((0, '7c2c40'), (1, '3c1020')) + fade('g', (0, 'fce8a0'), (.4, 'd89c30'), (.7, '9c6418'), (1, 'f0c858'))), name, 'chonburi', 136, 190, '2c2830', 0, 40, None, 6, .15), .03))


def station(name):
    s = box(0, 0, W, H, 'url(#s)') + ''.join(line(f'M-10 {y} Q135 {y - 90} 280 {y}', '5c7484', 5) for y in (90, 60)) + ''.join(line(f'M{x} {-20 + (x - 135) ** 2 / 400:.0f} V{64 + (x - 135) ** 2 / 420:.0f}', '5c7484', 3) for x in range(0, 280, 27)) + line('M135 0 V60', '1c2024', 9) + area('M0 480 V430 H270 V480Z', '3c4850') + box(0, 424, W, 8, 'f0c828') + '<g transform="translate(0 6)">' + area('M-10 420 V396 Q-10 380 20 380 H240 Q262 382 268 400 L272 420Z', 'c82c28') + box(6, 388, 200, 15, 'c8e4ec', 3) + ''.join(box(x, 388, 4, 15, 'c82c28') for x in (54, 104, 154)) + area('M216 388 H236 Q252 390 256 403 H216Z', 'c8e4ec') + box(-10, 410, 280, 5, 'f4f0e4') + '</g>'
    s += oval(135, 210, 130, 146, '1c2024') + oval(135, 210, 120, 136, 'fbfaf4') + ''.join(area(f'M-{4 if k % 3 == 0 else 2.6} -{128} h{8 if k % 3 == 0 else 5.2} v{20 if k % 3 == 0 else 13} h-{8 if k % 3 == 0 else 5.2}z', '1c2024', f'transform="translate(135 210) scale({112 / 128:.3f} 1) rotate({k * 30})"') for k in range(12)); A = put(ground('a8c4d0', s, sky((0, '88a8b8'), (1, 'dce8e8'))), name, 'archivoblack', 126, 178, '1c2024', 0, -30, None, 6, 0); return done(paper(on(A, line('M226 240 L58 172', 'd82820', 4) + oval(74, 178, 11, 11, 'd82820') + oval(135, 203, 6, 6, 'd82820')), .02))


def flip(name):
    s = box(0, 0, W, H, 'url(#s)') + box(0, 396, W, 90, 'a8703c') + ''.join(line(f'M0 {y} Q135 {y + 5} 270 {y - 3}', '8c5828', 2) for y in range(408, 480, 14)) + box(14, 40, 246, 366, 'e85c28', 34) + box(14, 40, 246, 366, 'url(#o)', 34) + box(30, 58, 214, 300, '18181a', 18) + box(44, 74, 186, 268, '2c2c30', 12) + box(44, 74, 186, 134, '36363c', 12) + ''.join(oval(x, 382, 9, 9, 'fbe8c8') for x in (92, 178)) + box(114, 376, 42, 12, 'b83c14', 6); A = put(ground('78a898', s, sky((0, '6ca090'), (1, 'a8c8b0')) + fade('o', (0, 'ffffff50'), (.2, 'ffffff00'), (.8, '00000000'), (1, '3c100070'))), name, 'archivoblack', 150, 226, 'f8f4ea', 0, -32, None, 6, 0); A = np.where((np.abs(Y - 208) < 2.0)[..., None] & (X > 44)[..., None] & (X < 230)[..., None], rgb('0c0c0e'), A); m = (Y > 210) & (Y < 226) & (X > 44) & (X < 230); A = np.where(m[..., None], A * (.70 + .30 * (Y - 210) / 16)[..., None], A); return done(on(A, box(38, 196, 10, 24, '8c9094', 3) + box(226, 196, 10, 24, '8c9094', 3)))


SEGMENTS = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
def segments(name, x, y, w, h, t, q, lean=.08):
    """A digit of seven strokes, or two dots"""
    m = h / 2; P = dict(a=((0, 0), (w, 0)), b=((w, 0), (w, m)), c=((w, m), (w, h)), d=((0, h), (w, h)), e=((0, m), (0, h)), f=((0, 0), (0, m)), g=((0, m), (w, m)))
    if name == 'colon': return ''.join(area(f'M{x + w / 2 - t * .8 - (v - m) * lean:.0f} {y + v - t * .8:.0f} h{t * 1.6:.0f} v{t * 1.6:.0f} h{-t * 1.6:.0f}z', q) for v in (h * .28, h * .72))
    s = ''
    for c in SEGMENTS.get(name, ''):
        (a, b), (e, f) = P[c]; dx, dy = np.sign(e - a), np.sign(f - b); g, k = t * .16, t / 2; a, b, e, f = a + dx * g, b + dy * g, e - dx * g, f - dy * g; L = [(a, b), (a + dx * k + dy * k, b + dy * k + dx * k), (e - dx * k + dy * k, f - dy * k + dx * k), (e, f), (e - dx * k - dy * k, f - dy * k - dx * k), (a + dx * k - dy * k, b + dy * k - dx * k)]; s += area('M' + ' L'.join(f'{x + u - (v - m) * lean:.1f} {y + v:.1f}' for u, v in L) + 'Z', q)
    return s


def radio(name):
    s = box(0, 0, W, H, '0c0c14') + oval(135, 210, 220, 240, 'url(#g)') + box(0, 418, W, 62, '2c1c14') + box(8, 50, 254, 376, '4c2c18', 12) + ''.join(line(f'M10 {y} Q135 {y + 6} 260 {y - 4}', '3c2010', 2.4) for y in range(60, 424, 13)) + box(20, 62, 230, 296, '100406', 8) + box(24, 372, 222, 40, '1c1410', 5) + ''.join(line(f'M{x} 380 V404', '4c4034', 2.4) for x in range(34, 150, 7)) + ''.join(oval(x, 392, 11, 11, 'a8a498') + line(f'M{x} 392 l5 -8', '2c2820', 2.6) for x in (176, 208, 236)); A = on(flat('0c0c14'), s, glow('g', (0, 'f0201850'), (1, '00000000'))); G = on(np.zeros_like(A), segments(name, 72, 104, 130, 212, 31, 'ffffff')); m = G[..., 0]; A = np.clip(A + gaussian_filter(m, 11 * K)[..., None] * rgb('ff1c10') * .9, 0, 1); A = on(A, segments('8', 72, 104, 130, 212, 31, '2c0a0a')) * 1.0 if name != 'colon' else A; A = np.clip(A * (1 - m[..., None]) + (rgb('ff3020') + .25 * gaussian_filter(m, 4 * K)[..., None] * rgb('ffc090')) * m[..., None], 0, 1); return done(A)


def digital(name):
    s = box(0, 0, W, H, 'url(#s)') + box(62, -10, 146, 96, '1c1c20') + box(62, 402, 146, 90, '1c1c20') + ''.join(line(f'M70 {y} H200', '34343a', 3) for y in (*range(8, 60, 13), *range(424, 480, 13))) + area('M50 66 H220 L250 98 V382 L220 414 H50 L20 382 V98Z', '2c2c32') + area('M58 76 H212 L240 104 V376 L212 404 H58 L30 376 V104Z', 'c8ccd4') + area('M62 84 H208 L232 108 V372 L208 396 H62 L38 372 V108Z', '24407c') + box(50, 112, 170, 246, '141418', 10) + box(57, 119, 156, 232, 'b8c4a4', 5) + box(57, 119, 156, 34, 'a8b494', 5) + ''.join(box(x, y, 11, 26, '8c9098', 4) for x, y in ((12, 134), (12, 318), (247, 134), (247, 318))) + ''.join(box(66 + i * 13, 128, 8 if i % 4 else 5, 14, '3c4434', 1) for i in range(10)) + line('M57 153 H213', '3c4434', 2)
    A = ground('e8b838', s, sky((0, 'f0c850'), (1, 'd89028'))); A = on(A, f'<g opacity=".22" transform="translate(4 5)">{segments(name, 86, 178, 100, 146, 23, "2c3424")}</g>' + ('' if name == 'colon' else f'<g opacity=".08">{segments("8", 86, 178, 100, 146, 23, "2c3424")}</g>') + segments(name, 86, 178, 100, 146, 23, '1c2418')); return done(paper(A, .02))


def tower(name):
    s = box(0, 0, W, H, '4c6484') + ''.join(box((j % 2) * 23 - 23 + i * 46, j * 28, 44, 26, ('8c8478', '847c70', '948c80')[(i * 5 + j * 3) % 3], 2) for j in range(18) for i in range(8)) + oval(135, 240, 134, 156, '2c2418') + oval(135, 240, 126, 148, 'd8a838') + oval(135, 240, 118, 140, '1c3c78') + oval(135, 240, 90, 107, 'd8a838') + oval(135, 240, 86, 103, '2c5ca8') + ''.join(oval(135 + 104 * math.sin(a), 240 - 123.5 * math.cos(a), 6, 6, 'f8d868') for a in np.linspace(0, math.tau, 12, endpoint=False)) + ''.join(line(f'M{135 + 118 * math.sin(a):.1f} {240 - 140 * math.cos(a):.1f} L{135 + 112 * math.sin(a):.1f} {240 - 133 * math.cos(a):.1f}', 'f8d868', 2) for a in np.linspace(0, math.tau, 48, endpoint=False)) + area('M58 288 Q135 236 212 288 Q190 343 135 343 Q80 343 58 288Z', '101c40') + ''.join(oval(x, y, 1.8, 1.8, 'f8e8a0') for x, y in ((92, 300), (170, 306), (116, 326), (154, 330)))
    s += ''.join(area(f'M{x - 18} {y} h36 l-6 18 h-24z', '6c645c') + box(x - 13, y - 40, 26, 40, '5c544c', 13) + oval(x, y - 26, 6, 7, 'd8a838') + area(f'M{x - 8} {y} q8 -22 16 0z', 'a83c28') for x, y in ((40, 58), (230, 58), (40, 458), (230, 458))); return done(paper(put(on(flat('4c6484'), s), name, 'chonburi', 118, 164, 'fce8a0', 0, 0, '0c1430', 5, .3), .06))


# ---- Decades ----

def nineteen_ten(name):
    s = box(0, 0, W, H, 'e8d8b0') + line('M12 12 H258 V468 H12Z', '2c5048', 5) + ''.join(line(d, '2c5048', 6) for d in ('M24 456 C24 330 70 340 60 230 C52 150 20 150 30 70 C36 34 80 24 92 50', 'M246 456 C246 330 200 340 210 230 C218 150 250 150 240 70 C234 34 190 24 178 50', 'M24 456 Q80 420 135 446 Q190 420 246 456')) + ''.join('<g transform="translate(%s %s) rotate(%s)">' % (x, y, a) + ''.join(f'<ellipse cx="0" cy="-15" rx="9" ry="17" transform="rotate({k * 60})" fill="#{q}" stroke="#2c5048" stroke-width="2.4"/>' for k in range(6)) + oval(0, 0, 7, 7, 'f0b838') + '</g>' for x, y, a, q in ((60, 60, 0, 'd87858'), (210, 60, 0, 'd87858'), (135, 446, 0, 'e8a0a0'), (44, 250, 12, 'f0d8d0'), (226, 250, -12, 'f0d8d0'))) + ''.join(area(f'M{x} {y} q{e * 30} -20 {e * 40} 10 q{-e * 20} 16 {-e * 40} -10z', '7ca070', 'stroke="#2c5048" stroke-width="2.4"') for x, y, e in ((44, 380, 1), (226, 380, -1), (50, 160, 1), (220, 160, -1)))
    return done(paper(put(on(flat('e8d8b0'), s), name, 'spicyrice', 158, 274, 'a83c28', 0, 4, 'f4ead0', 8, .15), .06))


def twenties(name):
    s = box(0, 0, W, H, '101418') + ''.join(area(f'M135 480 L{135 + 420 * math.sin(a):.0f} {480 - 560 * math.cos(a):.0f} L{135 + 420 * math.sin(a + .045):.0f} {480 - 560 * math.cos(a + .045):.0f}Z', 'd8a848') for a in np.linspace(-1.2, 1.16, 23)) + ''.join(f'<path d="M{135 - w} 480 V{y} Q{135 - w} {y - w} 135 {y - w} Q{135 + w} {y - w} {135 + w} {y} V480" fill="#{q}" stroke="#d8a848" stroke-width="4"/>' for w, y, q in ((122, 170, '101418'), (108, 178, '143c38'), (94, 186, '101418'))) + line('M8 8 H262 V472 H8Z', 'd8a848', 4) + ''.join(area(f'M{x} {y} l12 12 l-12 12 l-12 -12z', 'd8a848') for x, y in ((135, 30), (30, 30), (240, 30)))
    return done(paper(put(on(flat('101418'), s), name, 'limelight', 158, 290, down((.15, 'fff0b8'), (.45, 'e0b04c'), (.52, 'a87420'), (.85, 'f8dc90')), 0, 46, '101418', 6, .3), .03))


def thirties(name):
    s = box(0, 0, W, H, 'url(#s)') + ''.join(box(0, y, W, h, 'f8e0b0', 0, f'opacity="{o}"') for y, h, o in ((250, 5, .7), (264, 8, .6), (282, 12, .5))) + area('M0 330 L60 250 L110 312 L170 226 L270 330Z', '2c6474') + area('M170 226 L192 252 L176 256 L166 246 L152 252Z M60 250 L76 270 L62 274 L46 268Z', 'f8f0e0') + box(0, 326, W, 160, 'd87c30') + area('M0 480 L40 326 H60 L88 480Z', 'a85020') + area('M-30 440 Q-30 372 70 362 H188 Q262 364 276 420 L276 440Z', '1c2c40') + area('M-30 400 Q0 362 80 362 H188 Q236 364 262 388 Q180 380 -30 400Z', 'e8ecec') + box(-20, 404, 284, 5, 'e84c28') + box(-20, 412, 288, 3, 'e8ecec') + ''.join(box(x, 384, 24, 13, 'f8e0a0', 5) for x in (20, 54, 88, 122)) + area('M196 380 Q232 382 246 396 H196Z', 'f8e0a0') + ''.join(oval(x, 440, 15, 15, '0c141c') + oval(x, 440, 7, 7, 'c8ccd0') for x in (20, 62, 104, 146, 188, 228)) + area('M170 362 Q190 300 60 296 Q-20 296 -30 320 Q60 312 130 330 Q152 340 152 362Z', 'ffffff', 'opacity=".85"')
    return done(paper(put(ground('3c98a8', s, sky((0, '1c5c78'), (1, 'f8c878'))), name, 'limelight' if name not in ('8', '2', '5') else 'righteous', 188, 230, 'fbf0d8', 0, -104, '143444', 6, .25), .06))


def forties(name):
    s = box(0, 0, W, H, 'e8c468') + ''.join(area(f'M135 200 L{135 + 500 * math.cos(a):.0f} {200 + 500 * math.sin(a):.0f} L{135 + 500 * math.cos(a + .13):.0f} {200 + 500 * math.sin(a + .13):.0f}Z', 'f4e0a4') for a in np.linspace(0, math.tau, 24, endpoint=False)) + '<g transform="translate(150 396) rotate(-10)">' + area('M-170 10 Q-150 -18 -60 -26 Q10 -40 70 -26 Q104 -20 112 0 Q104 22 60 26 H-60 Q-140 26 -170 10Z', '5c7048') + area('M-168 -4 L-186 -56 L-160 -56 L-128 -14Z', '5c7048') + area('M-20 6 Q20 -4 40 4 L-6 74 L-44 74Z', '4c5c3c') + area('M-26 -34 Q0 -58 34 -34Z', 'c8e4ec') + line('M-4 -46 V-32 M14 -47 V-32', '4c5c3c', 2.4) + oval(112, 0, 9, 17, 'd83020') + f'<ellipse cx="120" cy="0" rx="6" ry="58" fill="#2c2c28" opacity=".35"/>' + area('M60 -4 L92 -10 L88 12 Q74 16 60 8Z', 'fbf4e0') + ''.join(area(f'M{64 + k * 7} {-4 - k} l3 8 l4 -9z', 'c82820') for k in range(4)) + oval(78, -16, 4, 4, '1c1c18') + oval(-90, 2, 15, 15, '24407c') + area('M-90 -12 l4 9 h10 l-8 6 l3 10 l-9 -6 l-9 6 l3 -10 l-8 -6 h10z', 'ffffff') + '</g>'
    return done(paper(put(on(flat('e8c468'), s), name, 'SairaStencilOne', 186, 268, 'b82c1c', 0, -70, 'fbf4e0', 6, .25), .08))


def fifties(name):
    r = R(name, 'diner'); s = box(0, 0, W, H, '58b8b0') + ''.join(box((i + j) % 2 * 27 + i * 54, 400 + j * 27, 27, 27, '1c1c20') + box((i + j + 1) % 2 * 27 + i * 54, 400 + j * 27, 27, 27, 'f8f4ec') for i in range(6) for j in range(3)) + box(0, 388, W, 13, 'd0d4d8') + line('M0 394 H270', 'f8f8f8', 3) + ''.join('<g transform="translate(%d %d)">' % (x, y) + ''.join(line(f'M0 0 L{L * math.cos(a):.1f} {L * math.sin(a):.1f}', 'fbf4e0', 2.6) + oval(L * math.cos(a), L * math.sin(a), 4.2, 4.2, q) for a, L in ((math.tau * k / 8, z * (1 if k % 2 else .7)) for k in range(8))) + '</g>' for x, y, z, q in ((38, 48, 30, 'f04c48'), (236, 70, 34, 'f8d048'), (30, 330, 24, 'f8d048'), (244, 340, 26, 'f04c48'))) + area('M96 6 Q180 -20 220 28 Q190 40 150 30 Q110 34 96 6Z', '48a0a0')
    A = put(on(flat('58b8b0'), s), name, 'lobster', 190, 288, 'f04c48', 0, -34, 'fbf4e0', 7, .35); return done(paper(on(A, '<g transform="translate(226 404)">' + area('M-24 -52 H24 L14 28 H-14Z', 'f8a8c0') + area('M-24 -52 H24 L22 -36 H-22Z', 'fbf4f0') + area('M-24 -52 Q-26 -68 -10 -66 Q-6 -80 6 -74 Q24 -76 24 -52Z', 'fffaf4') + oval(4, -78, 6, 6, 'd81c28') + line('M12 -62 L24 -96', 'e83c40', 5) + area('M-14 28 H14 L20 38 H-20Z', 'd8e4e8') + '</g>'), .03))


def sixties(name):
    r = R(name, 'peace'); C = ('f04c88', 'f8a020', '58b848', '38a0d8', 'a050c8', 'f8d838'); s = box(0, 0, W, H, 'f8a020')
    for k, R_ in enumerate(range(330, 20, -30)): s += area(smooth([(135 + (R_ + 13 * math.sin(6 * t + k)) * math.cos(t), 240 + (R_ + 13 * math.sin(6 * t + k)) * math.sin(t)) for t in np.linspace(0, math.tau, 48, endpoint=False)]), C[k % 5])
    s += ''.join(f'<g transform="translate({x} {y}) rotate({r.uniform(0, 60):.0f})">' + ''.join(f'<ellipse cx="0" cy="{-z * .62:.0f}" rx="{z * .36:.0f}" ry="{z * .5:.0f}" transform="rotate({k * 60})" fill="#{q}" stroke="#2c1838" stroke-width="2.6"/>' for k in range(6)) + oval(0, 0, z * .30, z * .30, 'f8d838', 'stroke="#2c1838" stroke-width="2.6"') + '</g>' for x, y, z, q in ((36, 44, 34, 'ffffff'), (238, 40, 30, 'f04c88'), (30, 438, 32, 'f04c88'), (238, 434, 36, 'ffffff')))
    return done(paper(put(on(flat('f8a020'), s), name, 'gorditas', 186, 290, 'fffbe8', 0, 0, '2c1838', 8, .25), .03))


def seventies(name):
    s = box(0, 0, W, H, '4c2414') + ''.join(f'<path d="M{-10} {470 - k * 15} H{60 + k * 0} Q{196 - k * 15} {470 - k * 15} {196 - k * 15} {330} V{-10}" fill="none" stroke="#{q}" stroke-width="15.6"/>' for k, q in enumerate(('d84820', 'f08028', 'f8b438', 'fce8b0'))) + '<g transform="translate(222 60)">' + line('M0 -70 V-34', 'c8c8c8', 2) + oval(0, 0, 36, 36, '8c90a0') + ''.join(box(-36 + i * 9, -36 + j * 9, 8, 8, ('f4f8ff', 'a8b4d0', 'f8d8a8', 'd8a0c8', '7c88a8')[(i * 3 + j * 7 + i * j) % 5], 1) for i in range(8) for j in range(8) if math.hypot(-31.5 + i * 9, -31.5 + j * 9) < 33) + ''.join(area(f'M{x} {y - z} l{z * .2} {z * .8} l{z * .8} {z * .2} l{-z * .8} {z * .2} l{-z * .2} {z * .8} l{-z * .2} {-z * .8} l{-z * .8} {-z * .2} l{z * .8} {-z * .2}z', 'ffffff') for x, y, z in ((-14, -14, 15), (18, 12, 11))) + '</g>'
    return done(paper(put(on(flat('4c2414'), s), name, 'shrikhand', 196, 270, 'fcf0d0', 4, 26, '4c2414', 9, .2), .05))


def eighties(name):
    s = box(0, 0, W, 330, 'url(#s)') + stars(R(name, 'neon'), 50, 170) + oval(135, 236, 104, 104, 'url(#u)') + ''.join(box(20, y, 230, 3 + k * 1.9, '5c1470') for k, y in enumerate(range(232, 330, 15))) + box(0, 320, W, 170, '14062c') + ''.join(line(f'M{135 + x * 16} 320 L{135 + x * 74} 480', 'f038c0', 2.4) for x in range(-9, 10)) + ''.join(line(f'M0 {320 + 160 * (k / 8) ** 2:.0f} H270', 'f038c0', 2.4) for k in range(9)) + area('M0 320 V280 L34 262 L74 320Z M270 320 V276 L236 256 L198 320Z', '2c0c48', 'stroke="#38e0f0" stroke-width="2.4"')
    A = put(ground('14062c', s, sky((0, '10042c'), (1, 'a82c88')) + fade('u', (0, 'fce848'), (.6, 'f87848'), (1, 'f02c90'))), name, 'racingsansone', 196, 262, down((.10, '38f0f8'), (.30, 'f4fcff'), (.36, '2c48c8'), (.62, 'f068e0')), 0, -42, 'ffffff', 5, 0); return done(A)


def nineties(name):
    r = R(name, 'fresh'); C = ('f03c8c', '28c8c8', 'f8d020', '7c3cc8', '58d048'); s = box(0, 0, W, H, '20184c')
    for _ in range(30):
        x, y, a, k, c = r.uniform(0, W), r.uniform(0, H), r.uniform(0, 360), r.randrange(4), r.choice(C); s += f'<g transform="translate({x:.0f} {y:.0f}) rotate({a:.0f})">' + (line('M-24 0 q6 -14 12 0 t12 0 t12 0 t12 0', c, 6) if k == 0 else area('M0 -15 L14 11 H-14Z', 'none', f'stroke="#{c}" stroke-width="5"').replace('#none', 'none') if k == 1 else ''.join(oval(-14 + i * 9, 0, 2.8, 2.8, c) for i in range(4)) if k == 2 else box(-16, -4, 32, 8, c, 4)) + '</g>'
    A = on(flat('20184c'), s); M = mask(name, 'bungee', 190, 290); far = edt(~M) / K; S = np.zeros_like(M)
    for k in range(1, 13 * K, 2): S |= np.roll(np.roll(far < 6, k, 0), k, 1)
    lay(A, S, '100a28'); lay(A, far < 6, 'ffffff'); A[M] = rgb('f03c8c'); lay(A, M & (((X * .8 + Y) % 30) < 12), 'f8d020'); return done(paper(A, .03))


def noughties(name):
    s = box(0, 0, W, H, 'url(#s)') + ''.join(oval(x, y, z, z, 'ffffff', f'opacity="{o}"') + f'<circle cx="{x}" cy="{y}" r="{z}" fill="none" stroke="#ffffff" stroke-width="2" opacity=".5"/>' for x, y, z, o in ((40, 70, 44, .16), (236, 120, 60, .14), (60, 420, 66, .15), (226, 430, 40, .2), (150, 30, 22, .2))) + area('M0 380 Q90 330 270 400 V480 H0Z', '8ce048', 'opacity=".9"') + area('M0 420 Q120 370 270 440 V480 H0Z', '58b828') + ''.join(line(f'M{x} {y} q3 -22 {k} -34', '3c9820', 3) for x, y, k in ((30, 420, -6), (44, 418, 8), (222, 440, -5), (236, 444, 8)))
    A = ground('48b0f0', s, sky((0, '1c78d8'), (1, 'a8e8ff'))); M = mask(name, 'fredoka', 184, 300); D = edt(M) / K; far = edt(~M) / K; A = cast(A, M, 4, 9, 9, .45); lay(A, far < 4, 'ffffff'); t = np.clip((Y - 90) / 300, 0, 1)[..., None]; q = rgb('ff9828') * (1 - t) + rgb('f04c10') * t; A = np.where(M[..., None], q, A); shine = M & (D > 4) & (Y < 226 + 16 * np.sin((X - 40) / 60)); A = np.where(shine[..., None], A * .52 + .48, A); lay(A, M & (D < 2), 'c83808'); return done(A)


def now(name):
    s = box(0, 0, W, H, 'f4f4f8') + ''.join(oval(x, y, z, z, f'url(#{g})') for x, y, z, g in ((40, 90, 190, 'a'), (240, 220, 190, 'b'), (70, 420, 200, 'c'))); A = on(flat('f4f4f8'), s, glow('a', (0, 'a890ffff'), (1, 'a890ff00')) + glow('b', (0, 'ff98b8ff'), (1, 'ff98b800')) + glow('c', (0, '88e0f0ff'), (1, '88e0f000'))); A = on(A, box(26, 44, 218, 392, 'ffffff', 40, 'opacity=".45"') + f'<rect x="26" y="44" width="218" height="392" rx="40" fill="none" stroke="#ffffff" stroke-width="3" opacity=".9"/>'); return done(put(A, name, 'fredoka', 168, 284, '1c1c30', 0, 0, None, 6, .12))


FACES = {
    'fairy_tales': (hood, beanstalk, gingerbread, pigs, slipper, apple, swan, mermaid, frog, lamp, braid, hood, slipper, lamp),
    'clocks_of_all_times': (sundial, candle, hourglass, cuckoo, longcase, watch, station, flip, radio, digital, tower, candle, watch, tower),
    'decades': (noughties, nineteen_ten, twenties, thirties, forties, fifties, sixties, seventies, eighties, nineties, now, nineteen_ten, now, now),
}

if __name__ == '__main__':
    to, only = sys.argv[1], sys.argv[2:]
    for face, scenes in FACES.items():
        if only and face not in only: continue
        os.makedirs(os.path.join(to, face), exist_ok=True)
        for name, how in zip(NAMES, scenes): Image.fromarray((np.clip(how(name), 0, 1) * 255).round().astype('uint8')).convert('RGBA').save(os.path.join(to, face, name + '.png'))
        print(face, flush=True)
