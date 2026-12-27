"""More faces with something else on each digit: python worlds.py out-folder [face ...]

city_trips: another city each, as a travel poster. steam_age: another invention of the nineteenth century each. music_styles: another kind of
music each. All drawn here, without names. Needs what movies.py needs.
"""
import math
import os
import random
import sys
import numpy as np
from PIL import Image
from paintings import NAMES, H, W, rgb
from lettering import K, done, flat, lay, mask, paper, shift
from cinema import X, Y, area, box, cast, edt, fade, gaussian_filter, glow, line, on, oval, smooth
from movies import R, down, put, stars


def sky(*stops): return fade('s', *stops)
def scene(s, *stops, defs=''): return on(flat(stops[0][1]), box(0, 0, W, H, 'url(#s)') + s, sky(*stops) + defs)
def at(x, y, s, body, turn=0, e=1): return f'<g transform="translate({x} {y}) rotate({turn}) scale({s * e} {s})">{body}</g>'
def hoop(x, y, r, q, w, more=''): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#{q}" stroke-width="{w}" {more}/>'
def gear(x, y, r, n, q, hole, deep=.16): return area('M' + ' L'.join(f'{x + (r if k % 4 in (1, 2) else r * (1 - deep)) * math.cos(math.tau * (k + .5) / n / 4):.1f} {y + (r if k % 4 in (1, 2) else r * (1 - deep)) * math.sin(math.tau * (k + .5) / n / 4):.1f}' for k in range(n * 4)) + 'Z', q) + oval(x, y, r * .62, r * .62, hole) + ''.join(line(f'M{x} {y} L{x + r * .7 * math.cos(a):.1f} {y + r * .7 * math.sin(a):.1f}', q, r * .13) for a in np.linspace(0, math.tau, 5, endpoint=False)) + oval(x, y, r * .2, r * .2, q) + oval(x, y, r * .08, r * .08, hole)


# ---- Cities ----

def rome(name):
    s = oval(208, 84, 44, 44, 'fce8b0') + ''.join(area(f'M{x} 480 V{y} q-3 -40 6 -80 q9 40 6 80 V480Z', '2c5c48') for x, y in ((18, 380), (40, 400), (236, 384), (256, 402))) + area('M22 410 V330 Q26 306 60 300 L150 288 Q230 292 250 322 V410 Q135 440 22 410Z', 'd89860') + area('M150 288 Q230 292 250 322 V410 Q200 424 150 426Z', 'b87448')
    for j, (y, h) in enumerate(((324, 22), (356, 24), (390, 24))): s += ''.join(area(f'M{x} {y + h + abs(x - 135) * -.06:.0f} v{-h * .6:.0f} q6 -10 12 0 v{h * .6:.0f}z', '6c3828') for x in range(34, 240, 19)) + line(f'M22 {y - 8} Q135 {y + 6} 250 {y - 8}', 'f4c890', 3)
    return done(paper(put(scene(s + area('M0 420 Q135 440 270 420 V480 H0Z', '8c4c30'), (0, 'e87848'), (1, 'fcd890')), name, 'cinzeldecorative' if name not in '15' else 'chonburi', 176, 250, 'fff6e0', 0, -88, '6c2c20', 6, .25), .06))


def paris(name):
    r = R(name, 'nuit'); s = stars(r, 40, 240) + ''.join(box(x, y, w, 440 - y, 'a86c8c') + area(f'M{x - 2} {y} L{x + 4} {y - 14} H{x + w - 4} L{x + w + 2} {y}Z', '7c4870') + ''.join(box(x + 6 + i * 13, y + 10 + j * 20, 6, 11, 'fce0a0' if r.random() < .6 else '8c5478') for i in range(int(w / 13) - 0) for j in range(int((430 - y) / 20)) if x + 6 + i * 13 < x + w - 6) for x, w, y in ((-6, 58, 356), (50, 40, 376), (184, 40, 372), (222, 54, 350)))
    s += area('M135 60 L141 150 Q146 270 214 440 H178 Q160 386 135 386 Q110 386 92 440 H56 Q124 270 129 150Z', '34204c') + area('M120 262 H150 L156 292 H114Z M104 330 H166 L176 354 H94Z', '4c3064') + ''.join(line(d, '4c3064', 2) for d in ('M130 160 L141 200 L127 240 L146 262', 'M140 160 L129 200 L143 240 L124 262', 'M116 296 L160 328 M154 296 L108 328')) + box(120, 446, 30, 4, '34204c'); s += area('M0 440 H270 V480 H0Z', '4c3064') + ''.join(oval(x, 456, 14, 9, '58884c') for x in range(6, 270, 26)); return done(paper(put(scene(s, (0, '3c2c6c'), (.6, 'd87890'), (1, 'fcc898')), name, 'limelight' if name not in '8' else 'AbrilFatface', 190, 268, 'fff0d8', 0, 6, '34204c', 7, .25), .05))


def venice(name):
    s = ''.join(box(x, y, w, 350 - y, q) + ''.join(area(f'M{x + 9 + i * 20} {y + 44 + j * 44} v-18 q5 -12 10 0 v18z', '5c3040') for i in range(int(w / 20)) for j in range(int((340 - y) / 48))) for x, y, w, q in ((-8, 176, 62, 'e89868'), (52, 206, 44, 'f0c078'), (182, 196, 46, 'e8a880'), (226, 170, 52, 'd87c5c'))) + box(0, 346, W, 140, 'url(#w)') + ''.join(line(f'M{x} {y} h{w}', 'fce8c0', 2.4, 'opacity=".55"') for x, y, w in ((10, 362, 60), (180, 370, 70), (30, 392, 50), (200, 402, 46), (12, 446, 70), (170, 456, 80), (90, 470, 60))) + ''.join(box(x, 268, 7, 110, q, 3) + ''.join(area(f'M{x} {280 + k * 18} l7 -7 v9 l-7 7z', 'fbf4e4') for k in range(5)) for x, q in ((26, 'c83030'), (244, '2858a0')))
    s += at(135, 422, 1.0, area('M-112 -30 Q-118 -8 -84 6 Q0 24 86 6 Q116 -4 112 -44 L104 -42 Q102 -16 78 -10 Q0 2 -78 -10 Q-98 -14 -104 -32Z', '14141c') + area('M-112 -30 l-6 -10 l4 -2 l-4 -6 l5 -2 l-4 -6 l12 2 l-1 24z', '14141c') + box(-22, -20, 42, 14, 'c82c34', 5) + line('M70 -8 L66 -44 M70 -8 L78 -4', '14141c', 7) + area('M56 -44 h20 l3 -26 q-13 -10 -26 0z', 'fbf4ec') + ''.join(line(f'M54 {y} h24', '2c4c90', 2.6) for y in (-64, -57, -50)) + oval(66, -80, 7, 8, 'e8b088') + oval(66, -86, 15, 3.4, 'f0d078') + box(58, -93, 16, 7, 'f0d078', 2) + line('M54 -62 L36 -48 M36 -70 L12 40', '7c5030', 3.4))
    return done(paper(put(scene(s, (0, '58a8c0'), (1, 'fce0b0'), defs=fade('w', (0, 'e8a878'), (1, '1c6c80'))), name, 'yesevaone', 176, 232, 'fff8ec', 0, -98, '1c4858', 6, .25), .05))


def cairo(name):
    s = oval(66, 86, 48, 48, 'fce8a8') + ''.join(area(f'M{x - w} {y} L{x} {y - h} L{x + w} {y}Z', 'e8b458') + area(f'M{x} {y - h} L{x + w} {y} H{x + w * .24}Z', 'b47c38') + ''.join(line(f'M{x - w * k * .2:.0f} {y - h + h * k * .2:.0f} H{x + w * k * .2:.0f}', 'c89040', 1.4, 'opacity=".6"') for k in range(1, 5)) for x, y, w, h in ((196, 392, 84, 116), (70, 396, 96, 140), (150, 412, 60, 76))) + area('M0 396 Q90 372 180 396 T290 390 V480 H0Z', 'd89c48') + area('M0 440 Q110 404 270 446 V480 H0Z', 'b87830')
    camel = area('M-30 -4 Q-24 -30 -10 -26 Q0 -44 12 -26 Q24 -24 28 -8 L38 -34 Q36 -46 48 -46 L60 -40 L58 -34 L48 -34 L40 4 Q30 14 22 10 L20 36 H14 L12 12 H-14 L-18 36 H-24 L-26 10 Q-32 6 -30 -4Z', '4c2410') + area('M-6 -30 Q0 -56 8 -56 Q18 -54 14 -28Z', 'c83c30') + oval(8, -60, 5, 6, '4c2410'); return done(paper(put(scene(s + at(62, 434, .9, camel) + at(158, 442, .9, camel), (0, 'e86848'), (1, 'fcd080')), name, 'bevan', 178, 236, 'fff4d8', 0, -96, '7c3018', 6, .25), .06))


def newyork(name):
    r = R(name, 'lights'); s = ''
    for x, w, y, q in ((-6, 44, 250, '2c5470'), (34, 30, 300, '386480'), (62, 38, 216, '2c5470'), (98, 28, 286, '386480'), (124, 34, 180, '244860'), (158, 32, 268, '386480'), (188, 40, 226, '2c5470'), (226, 50, 290, '386480')): s += box(x, y, w, 440 - y, q) + ''.join(box(x + 5 + i * 9, y + 9 + j * 14, 4.6, 7, 'fce08c', 0, f'opacity="{r.choice((.25, .9))}"') for i in range(int((w - 6) / 9)) for j in range(int((430 - y) / 14)))
    s += area('M124 180 L131 152 H136 L141 100 L146 152 H151 L158 180Z', '244860') + box(0, 424, W, 60, '183c50') + ''.join(line(f'M{x} {y} h{w}', '8cc0cc', 2, 'opacity=".5"') for x, y, w in ((10, 440, 50), (90, 452, 40), (200, 446, 50), (30, 466, 60), (160, 468, 60))); s += at(222, 424, 1.0, box(-24, 0, 48, 20, 'a89c80') + box(-17, -26, 34, 28, 'c4b898') + area('M-12 -26 Q-18 -80 -8 -100 L8 -100 Q16 -80 12 -26Z', '68b098') + oval(0, -110, 7, 9, '68b098') + ''.join(line(f'M0 -114 L{16 * math.cos(a):.0f} {-116 + 16 * math.sin(a):.0f}', '68b098', 2.6) for a in np.linspace(math.pi * 1.08, math.pi * 1.92, 7)) + line('M7 -94 L20 -128', '68b098', 7) + area('M14 -130 h12 l-3 -9 h-6z', '4c9080') + area('M20 -156 q9 12 0 17 q-9 -5 0 -17z', 'f8b030') + box(-14, -84, 9, 16, '4c9080', 1))
    return done(paper(put(scene(s, (0, '1c3c5c'), (.7, 'e89c80'), (1, 'fcd8a0')), name, 'archivoblack', 172, 236, 'fff4e0', -10, -102, '183c50', 6, .25), .05))


def sydney(name):
    shell = lambda x, y, w, h, e=1: area(f'M{x} {y} Q{x + e * w * .10} {y - h * .8} {x + e * w} {y - h} Q{x + e * w * .82} {y - h * .3} {x + e * w * .9} {y}Z', 'fffaf0') + area(f'M{x + e * w * .42} {y} Q{x + e * w * .55} {y - h * .62} {x + e * w} {y - h} Q{x + e * w * .82} {y - h * .3} {x + e * w * .9} {y}Z', 'd8c8b0')
    s = oval(210, 74, 36, 36, 'fff4c8') + ''.join(f'<path d="M-20 {356 + k * 9} Q135 {212 + k * 14} 290 {356 + k * 9}" fill="none" stroke="#5c7c90" stroke-width="{5 - k}"/>' for k in (0, 1)) + ''.join(line(f'M{x} {356 - 72 * (1 - ((x - 135) / 155) ** 2):.0f} V372', '5c7c90', 2) for x in range(0, 270, 15)) + box(-5, 366, 280, 7, '5c7c90') + box(0, 398, W, 90, 'url(#w)') + ''.join(line(f'M{x} {y} q8 -6 16 0 t16 0', 'ffffff', 2.4, 'opacity=".7"') for x, y in ((14, 424), (70, 446), (150, 430), (210, 452), (30, 468), (120, 470))) + box(34, 390, 206, 13, 'b89878')
    s += shell(48, 392, 58, 72) + shell(86, 392, 64, 104) + shell(136, 392, 56, 82) + shell(232, 392, 46, 54, -1) + at(40, 436, .8, area('M-22 6 H22 L14 18 H-14Z', 'c83c30') + area('M-2 4 V-46 Q22 -20 20 4Z', 'fffaf0') + area('M-5 4 V-38 Q-20 -14 -20 4Z', 'f8c840')); return done(paper(put(scene(s, (0, '2c9cc8'), (1, 'c8ecec'), defs=fade('w', (0, '38a8b8'), (1, '14607c'))), name, 'righteous', 176, 222, 'fffaf0', -4, -112, '1c5878', 6, .25), .05))


def amsterdam(name):
    C = ('a83c30', '2c4c60', 'c8783c', '6c2c34', '3c6450'); s = oval(40, 60, 90, 24, 'ffffff', 'opacity=".5"') + oval(210, 90, 80, 20, 'ffffff', 'opacity=".4"')
    for k in range(5):
        x, w, y = k * 55 - 3, 53, (250, 276, 240, 268, 254)[k]; top = (f'M{x} {y} h8 v-12 h9 v-12 h9 v-12 h{w - 52} v12 h9 v12 h9 v12 h8z', f'M{x} {y} Q{x + 6} {y - 26} {x + 14} {y - 28} Q{x + 14} {y - 48} {x + w / 2} {y - 50} Q{x + w - 14} {y - 48} {x + w - 14} {y - 28} Q{x + w - 6} {y - 26} {x + w} {y}Z')[k % 2]; s += box(x, y - 1, w, 400 - y, C[k]) + area(top, C[k]) + line(top[:-1], 'fbf0dc', 3) + ''.join(box(x + 7 + i * 14.4, y + 10 + j * 38, 10, 25, 'fbf0dc', 1) + box(x + 8.4 + i * 14.4, y + 12 + j * 38, 7.2, 21, 'fce090' if (i + j + k) % 3 else '5c7c8c') for i in range(3) for j in range(int((392 - y) / 38))) + line(f'M{x + w / 2} {y - 40} h9', '2c2020', 3)
    s += box(0, 396, W, 12, '7c6c5c') + box(0, 406, W, 80, 'url(#w)') + ''.join(line(f'M{x} {y} h{w}', 'c8dcd8', 2.4, 'opacity=".5"') for x, y, w in ((14, 420, 60), (190, 424, 60), (40, 446, 50), (150, 452, 70), (90, 470, 60))) + at(140, 384, 1.0, hoop(-24, 0, 14, '181818', 3) + hoop(24, 0, 14, '181818', 3) + line('M-24 0 L-10 -24 H14 L2 0 H-24 M2 0 L-12 -28 M24 0 L13 -31 L20 -35 M-18 -29 H-6', '181818', 3.4)); return done(paper(put(scene(s, (0, '7cb4c8'), (1, 'f4ead0'), defs=fade('w', (0, '3c6c74'), (1, '1c3c48'))), name, 'chonburi', 170, 214, 'fff8e8', 0, -124, '2c3c48', 6, .25), .05))


def frisco(name):
    s = area('M0 330 Q70 290 130 326 T270 306 V400 H0Z', '6c8c98') + box(0, 372, W, 120, 'url(#w)') + ''.join(box(x, 176, 14, 250, 'd8442c') + box(x + 26, 176, 14, 250, 'd8442c') + ''.join(box(x, y, 40, 10, 'd8442c') for y in (176, 218, 262, 306)) + box(x + 9, 176, 5, 250, 'a82c1c') + box(x + 35, 176, 5, 250, 'a82c1c') for x in (30, 200)) + f'<path d="M-40 260 Q0 240 50 180 Q135 400 220 180 Q260 240 310 260" fill="none" stroke="#d8442c" stroke-width="5"/>' + ''.join(line(f'M{x} {180 + 110 * (1 - ((x - 135) / 85) ** 2):.0f} V348', 'd8442c', 1.8) for x in range(60, 214, 10)) + box(-5, 344, 280, 12, 'c03824')
    s += ''.join(oval(x + a, y + b, c, c * .42, 'f8f4f0', f'opacity="{o}"') for x, y, o in ((40, 392, .95), (150, 404, .9), (250, 390, .95), (90, 430, .8), (210, 440, .8)) for a, b, c in ((-34, 4, 34), (0, -4, 44), (36, 4, 34))); return done(paper(put(scene(s, (0, 'f0986c'), (1, 'fce8c8'), defs=fade('w', (0, '78a8b0'), (1, '2c5c70'))), name, 'fugazone', 176, 222, 'fff8ec', 0, -118, '7c2418', 6, .25), .05))


def tokyo(name):
    s = oval(135, 170, 112, 112, 'e03830') + area('M-20 400 L96 236 Q135 222 174 236 L290 400Z', '5c6c98') + area('M96 236 Q135 222 174 236 L196 268 L176 262 L160 280 L142 262 L122 282 L104 262 L76 266Z', 'fbf8f4') + area('M0 396 Q135 376 270 396 V480 H0Z', '3c5c50')
    pag = ''.join(area(f'M{-w} {y} Q{-w * .6} {y - 5} {-w * .5} {y - 17} H{w * .5} Q{w * .6} {y - 5} {w} {y} Q{w * .4} {y - 3} 0 {y - 3} Q{-w * .4} {y - 3} {-w} {y}Z', '34303c') + box(-w * .42, y - 3, w * .84, 20, 'c83c30') + ''.join(box(-w * .36 + i * w * .2, y + 2, w * .1, 12, 'f8e0a8') for i in range(4)) for y, w in ((-110, 28), (-76, 34), (-42, 41), (-8, 48))) + line('M0 -126 V-156', '34303c', 3.4) + box(-26, 12, 52, 8, '6c6470'); s += at(62, 420, 1.0, pag) + line('M270 330 Q210 316 176 262 M226 312 Q222 284 240 262 M196 292 Q176 296 160 316', '4c3028', 6)
    r = R(name, 'sakura'); s += ''.join(at(x, y, 1, ''.join(f'<ellipse cx="0" cy="-5" rx="3.6" ry="5.4" transform="rotate({k * 72})" fill="#f8b0c4"/>' for k in range(5)) + oval(0, 0, 2.2, 2.2, 'e85c80'), r.uniform(0, 70)) for x, y in ((176, 262), (188, 276), (240, 262), (232, 284), (222, 300), (160, 316), (206, 304), (250, 322), (244, 252), (168, 274), (200, 440), (150, 456), (120, 440), (228, 420), (256, 458))); return done(paper(put(scene(s, (0, 'fbeed8'), (1, 'f8d8c0')), name, 'chango', 156, 218, 'fffaf2', 0, -84, '34303c', 6, .2), .05))


def london(name):
    r = R(name, 'fog'); s = ''.join(oval(r.uniform(0, W), r.uniform(20, 330), r.uniform(60, 110), r.uniform(8, 18), 'ffffff', 'opacity=".16"') for _ in range(14)) + ''.join(box(x, y, w, 420 - y, '6c7088') + area(f'M{x - 2} {y} h{w + 4} l{-(w + 4) / 2} -20z', '585c74') for x, y, w in ((112, 326, 26), (142, 340, 22), (168, 330, 26), (198, 344, 20), (222, 322, 28), (252, 340, 24))) + box(106, 350, 170, 70, '6c7088') + ''.join(box(x, 362, 5, 26, 'f8dc98', 2) for x in range(114, 268, 12))
    s += box(26, 120, 60, 306, 'b89858') + ''.join(box(x, 208, 6, 200, '8c6c38') for x in (34, 47, 60, 73)) + box(20, 116, 72, 10, '7c5c2c') + box(20, 196, 72, 9, '7c5c2c') + area('M22 116 L38 66 H74 L90 116Z', '4c5468') + box(42, 46, 28, 22, 'b89858') + area('M40 46 L56 4 L72 46Z', '4c5468') + oval(56, 162, 25, 25, '3c3020') + oval(56, 162, 21, 21, 'fbf4dc') + line('M56 162 V147 M56 162 L66 168', '1c1814', 3.4) + ''.join(line(f'M{56 + 19 * math.cos(a):.1f} {162 + 19 * math.sin(a):.1f} L{56 + 15.5 * math.cos(a):.1f} {162 + 15.5 * math.sin(a):.1f}', '1c1814', 1.8) for a in np.linspace(0, math.tau, 12, endpoint=False)) + box(0, 418, W, 70, '3c4050')
    s += at(178, 420, 1.0, box(-66, -58, 132, 84, 'c81c24', 9) + box(-60, -50, 120, 22, 'c8dce4', 4) + box(-60, -16, 92, 20, 'c8dce4', 4) + ''.join(box(x, -50, 4, 54, 'c81c24') for x in (-32, -4, 26)) + box(40, -18, 20, 40, '5c1014', 3) + box(-66, -24, 132, 5, 'f4e4c0') + ''.join(oval(x, 27, 12, 12, '14141c') + oval(x, 27, 5, 5, 'a8acb4') for x in (-38, 28))); return done(paper(put(scene(s, (0, '98a4b8'), (1, 'e8dcc8')), name, 'chonburi', 160, 250, 'fbf8f0', 36, -72, '2c3448', 6, .25), .05))


def agra(name):
    dome = lambda x, y, w, q, z: area(f'M{x - w * .82} {y} Q{x - w * 1.25} {y - w * .9} {x} {y - w * 1.95} Q{x + w * 1.25} {y - w * .9} {x + w * .82} {y}Z', q) + area(f'M{x + w * .1} {y} Q{x + w * .8} {y - w * .9} {x} {y - w * 1.95} Q{x + w * 1.25} {y - w * .9} {x + w * .82} {y}Z', z) + line(f'M{x} {y - w * 1.95} v-{w * .3}', 'c89848', 2.6); s = oval(135, 200, 128, 128, 'fce4b8', 'opacity=".7"')
    s += '<g transform="translate(23 92) scale(.83 .80)">' + ''.join(box(x - 5, 254, 10, 154, 'f8ece0') + box(x - 7, 292, 14, 4, 'c8a898') + box(x - 7, 340, 14, 4, 'c8a898') + dome(x, 254, 8, 'f8ece0', 'd8b8b0') for x in (22, 248)) + dome(80, 316, 17, 'f8ece0', 'd8b8b0') + dome(190, 316, 17, 'f8ece0', 'd8b8b0') + dome(135, 306, 42, 'fffaf4', 'e0c0b8') + box(54, 314, 162, 94, 'f8ece0') + box(100, 304, 70, 104, 'fffaf4') + area('M112 408 V346 Q114 326 135 316 Q156 326 158 346 V408Z', 'b88c88') + ''.join(area(f'M{x} {y + 30} v-16 q8 -14 16 0 v16z', 'c8a09c') for x in (62, 82, 172, 192) for y in (322, 366)) + box(10, 404, 250, 10, 'd8b8b0') + '</g>' + box(0, 412, W, 80, '5c9484') + box(98, 412, 74, 80, '8cc8c8') + ''.join(area(f'M{x} 470 q-2 -26 8 -46 q10 20 8 46z', '2c5c48') for x in (18, 52, 78, 176, 204, 238)); return done(paper(put(scene(s, (0, 'e07c8c'), (1, 'fcd8b0')), name, 'chonburi', 150, 214, 'fffaf0', 0, -52, '7c2c4c', 6, .25), .05))


# ---- The age of steam ----

BRASS = '<linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fce8a8"/><stop offset=".4" stop-color="#d8982c"/><stop offset=".75" stop-color="#8c5414"/><stop offset="1" stop-color="#e0b050"/></linearGradient><linearGradient id="t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ecc060"/><stop offset=".5" stop-color="#b87820"/><stop offset="1" stop-color="#6c3c10"/></linearGradient>'
def rivets(P, q='6c3c10'): return ''.join(oval(x, y, 4.4, 4.4, q) + oval(x - 1, y - 1, 2.4, 2.4, 'fce8a8') for x, y in P)


def helmet(name):
    r = R(name, 'deep'); s = ''.join(area(f'M{x} -10 L{x + 34} -10 L{x - 20} 480 H{x - 90}Z', 'ffffff', 'opacity=".07"') for x in (80, 150, 230)) + area('M18 480 Q22 412 84 392 H186 Q248 412 252 480Z', 'a86c34') + area('M44 412 Q135 380 226 412 L236 446 Q135 414 34 446Z', 'url(#b)') + rivets([(60 + k * 30, 420 - 14 * math.sin(math.pi * (k + .5) / 6)) for k in range(6)]) + oval(135, 214, 122, 172, 'url(#b)') + oval(135, 222, 92, 136, '6c3c10') + oval(135, 222, 84, 128, '14404c') + ''.join(at(135 + 88 * math.cos(a), 222 + 132 * math.sin(a), 1, oval(0, 0, 6.4, 6.4, 'fce8a8') + line('M-4 0 H4', '6c3c10', 2)) for a in np.linspace(0, math.tau, 12, endpoint=False)) + ''.join(oval(x, 216, 15, 26, '6c3c10') + oval(x, 216, 10, 20, '14404c') for x in (18, 252)) + area('M118 46 h34 v-34 h-34z', 'url(#t)') + line('M135 14 Q150 -10 220 -6', '3c2c24', 13)
    s2 = ''.join(hoop(f'{r.uniform(20, W - 20):.0f}', f'{r.uniform(10, 380):.0f}', f'{r.uniform(3, 10):.1f}', 'c8f4f4', 2, 'opacity=".6"') for _ in range(18)); A = put(scene(s, (0, '2c8c98'), (1, '0c3440'), defs=BRASS), name, 'bevan', 124, 196, 'fbf0d0', 0, -18, None, 6, .3); return done(paper(on(A, s2 + '<path d="M72 170 Q82 128 112 110" fill="none" stroke="#ffffff" stroke-width="8" stroke-linecap="round" opacity=".45"/>'), .04))


def engine(name):
    r = R(name, 'steam'); s = ''.join(oval(r.uniform(-10, 280), r.uniform(0, 170), z, z * .8, 'fbf4ec', f'opacity="{r.uniform(.35, .8):.2f}"') for z in (r.uniform(24, 60) for _ in range(20))) + box(104, 24, 62, 80, '1c1c20') + box(94, 14, 82, 18, 'url(#b)', 4) + box(26, 372, 218, 40, 'a82420', 6) + area('M36 408 L6 470 H264 L234 408Z', '2c2c30') + ''.join(line(f'M{135 + k * 14} 408 L{135 + k * 27} 470', 'c8a040', 5) for k in range(-6, 7)) + ''.join(oval(x, 384, 22, 22, '1c1c20') + oval(x, 384, 14, 14, 'c8a040') for x in (52, 218)) + oval(135, 236, 118, 142, '1c1c20') + oval(135, 236, 110, 134, 'url(#b)') + oval(135, 236, 98, 121, '2c2c32') + rivets([(135 + 104 * math.cos(a), 236 + 127.5 * math.sin(a)) for a in np.linspace(0, math.tau, 20, endpoint=False)]) + box(120, 82, 30, 30, 'url(#b)', 5) + oval(135, 97, 10, 10, 'fff4c0')
    return done(paper(put(scene(s, (0, '6c8c9c'), (1, 'c8b8a0'), defs=BRASS), name, 'AlfaSlabOne', 136, 194, down((.24, 'fff0b8'), (.50, 'e0a838'), (.74, 'a86c1c')), 0, -4, '141014', 5, .4), .04))


def penny(name):
    s = area('M0 420 Q135 404 270 420 V480 H0Z', '7c9c58') + box(0, 440, W, 44, 'c8b088') + ''.join(area(f'M{x} 424 q-18 -30 0 -60 q18 30 0 60z', '5c8448') for x in (16, 254)) + hoop(108, 330, 98, '2c2420', 7) + hoop(108, 330, 92, 'c89c40', 3) + ''.join(line(f'M108 330 L{108 + 92 * math.cos(a):.0f} {330 + 92 * math.sin(a):.0f}', '8c7c64', 1.6) for a in np.linspace(0, math.tau, 24, endpoint=False)) + oval(108, 330, 9, 9, 'c89c40') + hoop(238, 400, 27, '2c2420', 5) + ''.join(line(f'M238 400 L{238 + 25 * math.cos(a):.0f} {400 + 25 * math.sin(a):.0f}', '8c7c64', 1.4) for a in np.linspace(0, math.tau, 10, endpoint=False)) + f'<path d="M108 330 L114 226 Q196 220 238 400" fill="none" stroke="#a83428" stroke-width="8"/>' + line('M88 212 H138 M114 226 V206', '2c2420', 6) + area('M124 214 q22 -12 40 4 l-10 7 h-26z', '6c3818') + line('M108 330 l-20 26 M76 358 h22', '2c2420', 5)
    return done(paper(put(scene(s, (0, '98c0c0'), (1, 'f4e8c8')), name, 'playfairdisplay' if name not in '1' else 'chonburi', 170, 200, '6c2820', 0, -132, 'fbf4e0', 6, .2), .08))


def gramophone(name):
    s = ''.join(line(f'M{x} 0 V400', 'a83c48', 10) for x in range(12, 280, 30)) + box(0, 404, W, 80, '5c3420') + area('M152 372 Q120 330 112 300 Q20 280 14 150 Q40 30 150 34 Q256 44 252 160 Q230 270 150 296 Q160 336 178 366Z', 'url(#b)') + oval(133, 158, 114, 118, 'url(#t)') + ''.join(area(f'M133 176 L{133 + 116 * math.cos(a):.0f} {158 + 120 * math.sin(a):.0f} L{133 + 116 * math.cos(a + .22):.0f} {158 + 120 * math.sin(a + .22):.0f}Z', 'fce8a8', 'opacity=".22"') for a in np.linspace(0, math.tau, 14, endpoint=False)) + oval(135, 172, 86, 90, '4c2408', 'opacity=".55"') + oval(110, 386, 88, 13, '14141c') + oval(110, 383, 88, 13, '24242c') + oval(110, 383, 26, 4.6, 'c83c30') + box(18, 392, 206, 52, '8c4c24', 5) + box(26, 402, 190, 32, 'a8602c', 4) + line('M224 420 H246 V404', 'c89c40', 6) + oval(246, 402, 6, 6, 'c89c40') + line('M178 366 L132 378', 'c89c40', 6)
    return done(paper(put(on(flat('8c2c3c'), s, BRASS), name, 'chonburi', 116, 170, 'fff4d8', 0, -78, '4c2408', 5, .3), .06))


def typewriter(name):
    s = box(0, 396, W, 90, '6c4428') + box(62, 14, 146, 250, 'fbf6e8', 2) + box(20, 250, 230, 34, '2c2c30', 15) + oval(20, 267, 13, 20, 'c89c40') + oval(250, 267, 13, 20, 'c89c40') + area('M36 284 H234 L252 420 H18Z', '1c2c34') + area('M50 292 H220 L226 322 H44Z', '2c444c') + box(92, 298, 86, 16, 'c89c40', 3) + ''.join(oval(x, y + 3, 12.4, 10, '0c1014') + oval(x, y, 11.4, 9.4, 'c8ccc8') + oval(x, y, 8.8, 7, 'fbf6e8') for y, n, dx in ((340, 8, 0), (364, 9, -6), (388, 9, 0)) for x in (135 + (i - (n - 1) / 2) * 23.6 + dx * .3 for i in range(n))) + box(74, 404, 122, 10, 'c8ccc8', 5) + ''.join(line(f'M84 {y} H{w}', 'c8c0ac', 2.4) for y, w in ((32, 184), (44, 160)))
    return done(paper(put(scene(s, (0, 'c8b490'), (1, 'e8dcc0')), name, 'bevan', 126, 184, '24242c', 0, -88, None, 6, .0), .06))


def airship(name):
    s = ''.join(oval(x + a, y + b, c, c * .5, 'fff4e8', 'opacity=".9"') for x, y in ((40, 60), (230, 34), (50, 420), (220, 440), (130, 462)) for a, b, c in ((-24, 4, 26), (0, -5, 34), (28, 4, 26))) + at(135, 226, 1.0, area('M-90 -8 L-128 -66 H-100 L-62 -30Z M-90 8 L-128 66 H-100 L-62 30Z', 'a83428') + oval(6, 0, 126, 118, 'e0c090') + area('M-120 0 Q0 24 132 0 Q132 118 6 118 Q-120 112 -120 0Z', '8c5c34', 'opacity=".35"') + ''.join(f'<ellipse cx="6" cy="0" rx="{w}" ry="118" fill="none" stroke="#a87c48" stroke-width="3"/>' for w in (30, 78, 126))) + line('M80 330 L104 372 M190 330 L168 372 M135 344 V372', '4c3020', 3) + area('M70 372 H204 Q206 398 186 408 H92 Q70 400 70 372Z', '6c3818') + box(64, 366, 146, 8, 'c89c40', 4) + ''.join(oval(x, 388, 7, 7, 'fce090') for x in (92, 114, 136, 158, 180)) + line('M64 388 H40', 'c89c40', 5) + f'<ellipse cx="38" cy="388" rx="5" ry="30" fill="#4c3020" opacity=".55"/>'
    return done(paper(put(scene(s, (0, 'e89868'), (1, 'fce0b0')), name, 'yesevaone', 142, 192, 'fff8e8', 6, -14, '6c2c18', 6, .3), .06))


def submarine(name):
    r = R(name, 'giant'); tentacle = ''.join(f'<path d="{d}" fill="none" stroke="#a83c50" stroke-width="{w}" stroke-linecap="round"/>' for d, w in (('M-10 480 Q40 420 24 360 Q10 310 44 290 Q70 284 66 310', 20), ('M280 480 Q214 430 240 380 Q262 340 232 318 Q210 310 212 332', 18))) + ''.join(oval(x, y, 4, 4, 'f0a0a8') for x, y in ((14, 448), (26, 416), (28, 384), (22, 350), (30, 316), (246, 452), (236, 420), (240, 388), (250, 354)))
    s = ''.join(area(f'M{x} -10 h30 L{x - 40} 480 h-70z', 'ffffff', 'opacity=".06"') for x in (90, 170, 250)) + at(135, 222, 1.0, area('M-128 0 Q-100 -104 0 -112 Q104 -104 132 0 Q104 104 0 112 Q-100 104 -128 0Z', 'url(#b)') + area('M-24 -106 L-14 -146 H40 L48 -106Z', 'url(#t)') + line('M12 -146 V-174 H30', 'c89c40', 7) + ''.join(f'<path d="M{x} {-h} Q{x + 10} 0 {x} {h}" fill="none" stroke="#6c3c10" stroke-width="2.4"/>' for x, h in ((-80, 78), (82, 78))) + rivets([(-80 + 3, y) for y in range(-60, 70, 20)] + [(84, y) for y in range(-60, 70, 20)]) + area('M-128 0 L-150 -34 V34Z', '8c5414') + oval(0, 0, 76, 96, '6c3c10') + oval(0, 0, 68, 88, '1c5464')) + tentacle; A = put(scene(s, (0, '1c7c8c'), (1, '082430'), defs=BRASS), name, 'ribeye', 98, 138, 'fff0c0', 0, -18, None, 6, .3)
    return done(paper(on(A, ''.join(hoop(f'{r.uniform(20, W - 20):.0f}', f'{r.uniform(10, 440):.0f}', f'{r.uniform(3, 9):.1f}', 'c8f4f4', 2, 'opacity=".55"') for _ in range(16))), .04))


def telephone(name):
    s = ''.join(box(i * 54 - 27 * (j % 2), j * 54, 50, 50, ('3c5c50', '34544a')[(i + j) % 2]) for i in range(6) for j in range(9)) + box(40, 40, 190, 400, '6c3818', 10) + box(50, 50, 170, 380, 'a8602c', 7) + ''.join(oval(x, 78, 26, 26, 'url(#b)') + oval(x - 6, 71, 8, 8, 'fff8d8') for x in (98, 172)) + box(130, 66, 10, 20, '4c2810', 3) + area('M120 362 L104 402 H166 L150 362Z', '2c2c30') + oval(135, 404, 33, 11, '14141c') + oval(135, 402, 25, 7, '3c3c44') + box(34, 418, 202, 26, '8c4c24', 5) + line('M50 128 H22', 'c89c40', 8) + area('M10 116 h24 l-4 22 v52 l8 16 h-32 l8 -16 v-52z', '1c1c20') + f'<path d="M22 206 Q14 330 60 340" fill="none" stroke="#1c1c20" stroke-width="4"/>' + line('M220 180 h22 v22', 'c89c40', 6) + oval(242, 208, 7, 7, '1c1c20')
    return done(paper(put(on(flat('2c4840'), s, BRASS), name, 'chonburi', 128, 198, 'fbf0d0', 0, -10, '4c2008', 6, .35), .05))


def orrery(name):
    s = ''.join(gear(x, y, z, n, q, '1c1418') for x, y, z, n, q in ((40, 60, 70, 18, '6c4418'), (236, 110, 60, 16, '8c5c20'), (30, 410, 64, 16, '8c5c20'), (226, 420, 78, 20, '6c4418'), (132, 28, 34, 11, 'a87428'), (140, 458, 32, 10, 'a87428'))) + oval(135, 240, 122, 150, '6c3c10') + oval(135, 240, 114, 142, 'url(#b)') + oval(135, 240, 100, 126, '241820') + rivets([(135 + 107 * math.cos(a), 240 + 134 * math.sin(a)) for a in np.linspace(0, math.tau, 16, endpoint=False)]); return done(paper(put(on(flat('1c1418'), s, BRASS), name, 'bevan', 140, 200, down((.26, 'fff0b8'), (.50, 'e8a838'), (.74, 'b06c1c')), 0, 0, '0c0608', 5, .3), .06))


def camera(name):
    s = line('M100 330 L40 480 M170 330 L230 480 M135 330 V480', '6c3818', 13) + box(26, 60, 218, 280, '6c3818', 8) + box(38, 72, 194, 256, 'a8602c', 5) + ''.join(area(f'M{52 + k * 7} {86 + k * 7} H{218 - k * 7} V{314 - k * 7} H{52 + k * 7}Z', ('2c1c1c', '4c2c2c')[k % 2]) for k in range(4)) + oval(135, 200, 84, 104, 'url(#b)') + oval(135, 200, 74, 93, '6c3c10') + oval(135, 200, 68, 87, '1c2c3c') + rivets([(46, 80), (224, 80), (46, 320), (224, 320)]) + line('M92 60 V34 H178 V60', 'c89c40', 7) + area('M214 60 h40 l14 -34 h-68z', 'e8ecec') + ''.join(line(f'M234 30 L{234 + 62 * math.cos(a):.0f} {30 + 62 * math.sin(a):.0f}', 'fff4c0', 4, 'opacity=".8"') for a in np.linspace(math.pi * 1.0, math.pi * 1.9, 7)); A = put(scene(s, (0, '3c4c54'), (1, '8c8068'), defs=BRASS), name, 'chonburi', 104, 148, 'fff4dc', 0, -40, None, 6, .3); return done(paper(on(A, '<path d="M88 160 Q98 128 122 118" fill="none" stroke="#ffffff" stroke-width="7" stroke-linecap="round" opacity=".4"/>'), .07))


def bulb(name):
    s = oval(135, 190, 220, 230, 'url(#g)') + area('M135 20 Q250 24 250 150 Q246 236 178 306 Q172 330 172 344 H98 Q98 330 92 306 Q24 236 20 150 Q20 24 135 20Z', 'fce8a0', 'opacity=".30"') + line('M135 20 Q250 24 250 150 Q246 236 178 306 Q172 330 172 344 H98 Q98 330 92 306 Q24 236 20 150 Q20 24 135 20Z', 'fff4d0', 4) + ''.join(box(96 + k * 1.5, 344 + k * 17, 78 - k * 3, 13, ('c89c40', 'a87828')[k % 2], 5) for k in range(5)) + area('M112 430 H158 L146 452 H124Z', '2c2420') + line('M116 344 V300 L78 220 M154 344 V300 L192 220', 'c8a868', 4) + '<path d="M44 130 Q58 64 110 44" fill="none" stroke="#ffffff" stroke-width="9" stroke-linecap="round" opacity=".5"/>'; A = scene(s, (0, '1c1418'), (1, '2c2028'), defs=glow('g', (0, 'ffc858c0'), (1, 'ff900000'))); M = shift(mask(name, 'chonburi', 130, 190), 0, -76).astype(float); A = np.clip(A + gaussian_filter(M, 9 * K)[..., None] * rgb('ff9820') * 1.0, 0, 1); return done(A * (1 - M[..., None]) + rgb('fff8dc') * M[..., None])


# ---- Music ----

def rave(name):
    s = ''.join(area(f'M135 240 L{135 + 500 * math.cos(a):.0f} {240 + 500 * math.sin(a):.0f} L{135 + 500 * math.cos(a + .14):.0f} {240 + 500 * math.sin(a + .14):.0f}Z', '2c1458') for a in np.linspace(0, math.tau, 22, endpoint=False)); A = on(flat('4820a0'), s)
    if name == '0': return done(paper(on(A, oval(135, 240, 118, 196, '181018') + oval(135, 240, 109, 187, 'f8e020') + oval(135, 240, 55, 128, '181018') + oval(135, 240, 46, 119, '4820a0') + ''.join(oval(135 + e * 82, 178, 9, 24, '181018') for e in (-1, 1)) + '<path d="M56 276 Q70 412 135 402 Q200 412 214 276" fill="none" stroke="#181018" stroke-width="9" stroke-linecap="round"/>'), .03))
    return done(paper(put(A, name, 'chango', 190, 300, 'f8e020', 0, 0, '181018', 9, .3), .03))


def jazz(name):
    r = R(name, 'club'); s = oval(150, 170, 190, 220, 'url(#g)') + ''.join(f'<path d="M{x} {y} q30 -26 60 0 t60 0 t60 0 t60 0" fill="none" stroke="#a8c8f0" stroke-width="7" stroke-linecap="round" opacity=".14"/>' for x, y in ((-20, 60), (-40, 110), (0, 160), (-30, 330)))
    s2 = at(196, 330, 1.05, '<path d="M-14 -190 Q-34 -196 -40 -184 M-14 -190 Q4 -190 6 -160 L22 40 Q24 96 -20 98 Q-62 96 -62 44 L-60 10" fill="none" stroke="#a86c18" stroke-width="23"/>' + '<path d="M-14 -190 Q-34 -196 -40 -184 M-14 -190 Q4 -190 6 -160 L22 40 Q24 96 -20 98 Q-62 96 -62 44 L-60 10" fill="none" stroke="#f0b838" stroke-width="16"/>' + area('M-74 24 L-102 -36 Q-70 -58 -36 -40 L-50 24Z', 'f0b838') + oval(-69, -40, 34, 12, '7c4810') + ''.join(oval(11 + k * 2.4, -120 + k * 28, 9, 9, 'fce8a0') + oval(11 + k * 2.4, -120 + k * 28, 5, 5, 'a86c18') for k in range(6)) + line('M26 -130 L36 30', 'fce8a0', 3.4)); A = put(on(flat('0c1c44'), s, glow('g', (0, '3c78d0c0'), (1, '0c1c4400'))), name, 'limelight' if name not in '8' else 'AbrilFatface', 170, 300, 'e8f0ff', -34, -20, None, 6, .4); return done(paper(on(A, s2 + ''.join(at(x, y, z, oval(-5, 14, 7, 5, 'fce8a0') + line('M1 14 V-14 Q12 -8 12 2', 'fce8a0', 3.4), t) for x, y, z, t in ((38, 420, 1.2, -10), (92, 446, .9, 12), (246, 60, 1.0, 8)))), .06))


def country(name):
    s = oval(135, 220, 116, 116, 'fce8a0') + area('M0 350 L30 350 V300 H70 V336 H96 V350 H180 V280 H232 V318 H254 V350 H270 V480 H0Z', 'a84828') + area('M0 386 Q135 368 270 386 V480 H0Z', '7c3020') + ''.join(line(f'M{x} 400 V{y} M{x - 13} {y + 24} v22 h13 M{x + 13} {y + 14} v20 h-13', '3c1c18', 9) for x, y in ((30, 330),))
    s2 = at(168, 372, .92, area('M-24 -20 Q-56 -30 -58 10 Q-60 34 -46 44 Q-70 66 -50 92 Q-22 112 20 100 Q56 88 48 58 Q44 40 30 32 Q38 -4 12 -18Z', 'c87830') + area('M-24 -20 Q-56 -30 -58 10 Q-60 34 -46 44 Q-70 66 -50 92 Q-22 112 20 100 Q56 88 48 58 Q44 40 30 32 Q38 -4 12 -18Z', 'none').replace('fill="#none"', 'fill="none" stroke="#4c2010" stroke-width="4"') + oval(-10, 24, 17, 17, '2c140c') + box(-34, 66, 42, 8, '2c140c', 2) + line('M-10 20 L38 -150', '4c2010', 12) + area('M30 -146 l18 5 l10 -38 l-20 -6z', '2c140c') + ''.join(line(f'M{-20 + k * 5} 70 L{36 + k * 3} -146', 'f4e4c0', .9) for k in range(4)), 18) + at(70, 420, 1.0, oval(0, 12, 56, 12, '5c3018') + area('M-30 8 Q-30 -34 -14 -36 Q0 -24 14 -36 Q30 -34 30 8 Q0 18 -30 8Z', '7c4420') + area('M-31 0 Q0 12 31 0 V8 Q0 20 -31 8Z', 'f0c050')); return done(paper(on(put(scene(s, (0, 'e86c3c'), (1, 'fcc870')), name, 'bevan', 172, 236, 'fff0d0', 0, -98, '5c2014', 6, .25), s2), .06))


def reggae(name):
    s = box(0, 0, W, 160, '1c8c48') + box(0, 160, W, 160, 'f8c828') + box(0, 320, W, 160, 'd82c2c') + oval(135, 214, 124, 124, 'fce070', 'opacity=".5"') + ''.join(at(x, y, z, line('M0 200 Q-10 90 0 0', '182818', 11) + ''.join(area(f'M0 0 Q{38 * math.cos(a) - 0:.0f} {38 * math.sin(a) - 26:.0f} {80 * math.cos(a):.0f} {60 * math.sin(a) + 12:.0f} Q{34 * math.cos(a):.0f} {34 * math.sin(a):.0f} 0 0Z', '182818') for a in (3.5, 4.1, 5.0, 5.9, 6.4, 2.9))) for x, y, z in ((36, 310, .9), (240, 290, 1.0))) + at(135, 430, 1.0, box(-64, -36, 128, 86, '241814', 6) + ''.join(oval(e * 34, 8, 26, 26, '3c2c24') + oval(e * 34, 8, 15, 15, 'a88c70') + oval(e * 34, 8, 6, 6, '241814') for e in (-1, 1)) + box(-56, -30, 112, 8, 'f8c828', 3)); return done(paper(put(on(flat('f8c828'), s), name, 'sniglet', 178, 268, 'fffbe8', 0, -58, '182818', 8, .25), .06))


def rocknroll(name):
    s = ''.join(box((i + j) % 2 * 27 + i * 54, 400 + j * 27, 27, 27, 'f8f0e4') + box((i + j + 1) % 2 * 27 + i * 54, 400 + j * 27, 27, 27, '181818') for i in range(6) for j in range(3)) + area('M26 440 V150 Q30 24 135 20 Q240 24 244 150 V440Z', '8c2020') + ''.join(f'<path d="M{34 + k * 9} 436 V{152 + k * 2} Q{40 + k * 9} {36 + k * 10} 135 {32 + k * 10} Q{230 - k * 9} {36 + k * 10} {236 - k * 9} {152 + k * 2} V436" fill="none" stroke="#{q}" stroke-width="7"/>' for k, q in enumerate(('f8d040', 'f07028', '58d0c0'))) + area('M62 330 V160 Q66 74 135 68 Q204 74 208 160 V330Z', 'fbecc8') + box(62, 344, 146, 86, '5c1414', 6) + ''.join(line(f'M{x} 350 V424', 'f8d040', 3.4) for x in range(72, 204, 12)) + box(74, 330, 122, 12, 'd0d4d8', 4)
    return done(paper(put(on(flat('2c8c90'), s), name, 'lobster', 128, 210, 'd82420', 0, -32, None, 6, .15), .04))


def punk(name):
    r = R(name, 'gob'); A = paper(flat('f02c84'), .10); A = on(A, ''.join(area(smooth([(x + z * r.uniform(.5, 1.3) * math.cos(t), y + z * r.uniform(.5, 1.3) * math.sin(t)) for t in np.linspace(0, math.tau, 12, endpoint=False)]), '141014') for x, y, z in ((30, 40, 34), (246, 60, 26), (20, 440, 40), (240, 450, 34))) + ''.join(oval(r.uniform(0, W), r.uniform(0, H), c, c, '141014') for c in (r.uniform(.8, 4) for _ in range(70)))); M = mask(name, 'archivoblack', 176, 280); g = np.random.default_rng(3); tear = gaussian_filter(g.random(M.shape), 4 * K); tear = (tear - tear.mean()) / tear.std(); box_ = (np.abs(X - 135) + 4 * tear < 106) & (np.abs(Y - 240) + 4 * tear < 172); A = cast(A, box_, 5, 7, 4, .45); lay(A, box_, 'f8f020'); lay(A, M, '141014'); A = on(A, ''.join(line(f'M{x} {y} l{r.uniform(-12, 12):.0f} {r.uniform(-12, 12):.0f}', 'f8f020', 1.6) for x, y in ((r.uniform(40, 230), r.uniform(100, 380)) for _ in range(60))) + at(70, 88, 1.0, '<path d="M-44 6 H40 Q56 4 54 -10 Q50 -22 36 -18 L-44 -6 M-44 6 Q-56 6 -56 0 Q-54 -8 -44 -6" fill="none" stroke="#e8ecf0" stroke-width="5"/>' + oval(44, -7, 13, 12, 'e8ecf0') + oval(44, -7, 5, 5, 'f02c84'), 16) + at(200, 396, 1.0, '<path d="M-44 6 H40 Q56 4 54 -10 Q50 -22 36 -18 L-44 -6 M-44 6 Q-56 6 -56 0 Q-54 -8 -44 -6" fill="none" stroke="#e8ecf0" stroke-width="5"/>' + oval(44, -7, 13, 12, 'e8ecf0') + oval(44, -7, 5, 5, 'f8f020'), 194)); return done(A)


def metal(name):
    r = R(name, 'loud'); s = oval(135, 420, 220, 200, 'url(#g)')
    for q, z, o in (('a81408', 190, 0), ('e84c10', 140, 9), ('f8a820', 84, 4)):
        P = [(-10, 490)]
        for k in range(14): P += [(-10 + k * 22 + o, 490 - z * r.uniform(.35, .6)), (k * 22 + o, 490 - z * r.uniform(.8, 1.35))]
        s += area('M' + ' L'.join(f'{x:.0f} {y:.0f}' for x, y in P) + ' L290 490Z', q)
    s += area('M150 -10 L112 110 L138 104 L100 210 L170 80 L142 86 L188 -10Z', '6c88c0', 'opacity=".5"'); A = scene(s, (0, '0c0a14'), (1, '2c0c10'), defs=glow('g', (0, 'f0501890'), (1, 'f0501800'))); A = put(A, name, 'metalmania', 186, 300, down((.14, 'ffffff'), (.40, 'a8b4c4'), (.44, '3c4454'), (.70, 'dce4ec'), (.80, '8c98a8')), 0, -26, 'c01810', 6, .4); return done(on(A, ''.join(oval(r.uniform(0, W), r.uniform(120, 460), c, c, 'fcc040', f'opacity="{r.uniform(.5, 1):.2f}"') for c in (r.uniform(.8, 2.4) for _ in range(50)))))


def disco(name):
    r = R(name, 'fever'); s = ''.join(area(f'M{x} -10 L{x + a} 480 h{w} Z', q, 'opacity=".28"') for x, a, w, q in ((40, -80, 90, 'f038a0'), (40, 60, 90, '38c8f0'), (230, -120, 90, 'f8d038'), (230, 0, 90, 'a050f0')))
    for j in range(5):
        y0, y1 = 372 + 108 * (j / 5) ** 1.5, 372 + 108 * ((j + 1) / 5) ** 1.5; f0, f1 = 24 + j * 9, 24 + (j + 1) * 9; s += ''.join(area(f'M{135 + i * f0:.0f} {y0:.0f} L{135 + (i + 1) * f0:.0f} {y0:.0f} L{135 + (i + 1) * f1:.0f} {y1:.0f} L{135 + i * f1:.0f} {y1:.0f}Z', r.choice(('f03890', 'f8c828', '38b8f0', '9c48e8', '48d878')), 'stroke="#180828" stroke-width="2.4"') for i in range(-7, 7))
    s += line('M135 0 V26', 'd0d0e0', 3) + oval(135, 108, 86, 86, '5c6080'); C = ('f4f8ff', 'a8b4e0', 'f0a8d8', '7c88b8', 'fce8b0', '98e0f0')
    for j in range(-6, 6):
        a0, a1 = j * math.pi / 12, (j + 1) * math.pi / 12; w0, w1 = 86 * math.cos(a0), 86 * math.cos(a1)
        for i in range(-6, 6): b0, b1 = math.sin(i * math.pi / 12), math.sin((i + 1) * math.pi / 12); s += area(f'M{135 + w0 * b0:.1f} {108 + 86 * math.sin(a0):.1f} L{135 + w0 * b1:.1f} {108 + 86 * math.sin(a0):.1f} L{135 + w1 * b1:.1f} {108 + 86 * math.sin(a1):.1f} L{135 + w1 * b0:.1f} {108 + 86 * math.sin(a1):.1f}Z', r.choice(C), 'stroke="#3c4060" stroke-width="1.4"')
    return done(paper(put(on(flat('240c44'), s), name, 'shrikhand', 186, 220, down((.34, 'fff0a8'), (.56, 'f8a828'), (.78, 'e83880')), 0, 60, '180828', 7, .35), .03))


def hiphop(name):
    r = R(name, 'block'); s = ''.join(box(i * 45 - 22 * (j % 2), j * 22, 42, 19, ('8c4838', '7c3c30', '985444')[(i * 3 + j * 5) % 3], 1) for i in range(8) for j in range(23)) + box(0, 440, W, 44, '4c4c54'); A = on(flat('5c342c'), s); M = shift(mask(name, 'knewave', 196, 250), 0, -76); far = edt(~M) / K; S = np.zeros_like(M)
    for k in range(1, 15 * K, 2): S |= np.roll(np.roll(far < 8, k, 0), k, 1)
    lay(A, gaussian_filter((far < 8).astype(float), 12 * K) > .12, '38b8d8'); lay(A, S, '141018'); lay(A, far < 8, 'ffffff'); lay(A, far < 4, '141018'); t = np.clip((Y - 40) / 240, 0, 1)[..., None]; A = np.where(M[..., None], rgb('f8e030') * (1 - t) + rgb('f03c90') * t, A)
    s2 = at(135, 392, 1.0, box(-110, -50, 220, 106, '24242c', 10) + box(-104, -44, 208, 94, '3c3c48', 7) + ''.join(oval(e * 64, 6, 36, 36, '14141c') + oval(e * 64, 6, 28, 28, '5c6070') + oval(e * 64, 6, 14, 14, '14141c') + oval(e * 64, 6, 6, 6, 'a8acbc') for e in (-1, 1)) + box(-22, -10, 44, 30, '14141c', 3) + ''.join(hoop(e * 9, 5, 6, 'e8e8ec', 2.4) for e in (-1, 1)) + ''.join(box(-22 + i * 9, 30, 7, 9, 'f04848' if i == 0 else 'c8ccd4', 1.6) for i in range(5)) + box(-96, -40, 192, 7, 'f8c030', 2) + '<path d="M-80 -50 V-70 H80 V-50" fill="none" stroke="#24242c" stroke-width="8"/>'); return done(paper(on(A, s2 + ''.join(line(f'M{x} {y} V{y + l}', 'f03c90', 4) for x, y, l in ((92, 262, 34), (160, 268, 24), (190, 240, 40)))), .04))


def classical(name):
    s = ''.join(line(f'M-10 {60 + k * 12 + g * 118} Q80 {30 + k * 12 + g * 118} 150 {62 + k * 12 + g * 118} T290 {54 + k * 12 + g * 118}', 'c8b490', 2) for g in range(4) for k in range(5)) + ''.join(at(x, y, 1.0, oval(-4, 10, 7, 5, '8c7450') + line('M2 10 V-24', '8c7450', 3)) for x, y in ((30, 70), (60, 60), (232, 76), (24, 190), (240, 196), (40, 310), (230, 306), (26, 424)))
    s2 = at(182, 330, 1.05, area('M-6 -72 Q-44 -78 -44 -40 Q-44 -14 -26 0 Q-48 14 -50 54 Q-46 98 0 98 Q46 98 50 54 Q48 14 26 0 Q44 -14 44 -40 Q44 -78 6 -72Z', 'a84c18') + area('M6 -72 Q44 -78 44 -40 Q44 -14 26 0 Q48 14 50 54 Q46 98 0 98 Q30 70 26 30 Q18 0 28 -30 Q30 -60 6 -72Z', '7c3010') + ''.join(f'<path d="M{e * 20} 0 q{e * 8} 14 {-e * 2} 28 q{-e * 6} 10 {e * 2} 14" fill="none" stroke="#2c1008" stroke-width="3.6" stroke-linecap="round"/>' for e in (-1, 1)) + area('M-7 20 L-5 -190 H5 L7 20Z', '241410') + box(-12, 24, 24, 5, 'e8c890', 1) + area('M-9 50 H9 L5 84 H-5Z', '241410') + f'<path d="M-4 -188 Q-12 -214 4 -214 Q14 -210 8 -200" fill="none" stroke="#7c3010" stroke-width="7"/>' + ''.join(line(f'M{e * 5} {y} H{e * 17}', '241410', 5) for e in (-1, 1) for y in (-196, -182)) + ''.join(line(f'M{x} -186 L{x * 1.4} 52', 'f4e4c0', .9) for x in (-3, -1, 1, 3)), 20); A = put(on(flat('f0e4c8'), s), name, 'chonburi', 150, 292, '7c1c24', -40, 0, None, 6, .15); return done(paper(on(A, s2), .07))


def techno(name):
    g = np.random.default_rng(nr_(name) + 5); s = ''; C = ('38f0c0', '38c8f0', '6c88f8', 'b058f0', 'f048b8')
    for i in range(9):
        h = int(g.integers(4, 21)); s += ''.join(box(8 + i * 28.4, 456 - j * 20, 25, 15, C[min(j // 4, 4)] if j < h else '1c1c30', 3) for j in range(23))
    A = on(flat('0a0a14'), s); A = np.clip(A + .55 * np.stack([gaussian_filter(A[..., k], 6 * K) for k in range(3)], 2), 0, 1); return done(put(A, name, 'orbitron' if name != 'colon' else 'chango', 190, 270, 'ffffff', 0, 0, '0a0a14', 10, .3))


def nr_(name): return NAMES.index(name)


FACES = {
    'city_trips': (rome, paris, venice, cairo, newyork, sydney, amsterdam, frisco, tokyo, london, agra, rome, venice, agra),
    'steam_age': (helmet, engine, penny, gramophone, typewriter, airship, submarine, telephone, orrery, camera, bulb, helmet, orrery, camera),
    'music_styles': (rave, jazz, country, reggae, rocknroll, punk, metal, disco, hiphop, classical, techno, reggae, rocknroll, disco),
}

if __name__ == '__main__':
    to, only = sys.argv[1], sys.argv[2:]
    for face, scenes in FACES.items():
        if only and face not in only: continue
        os.makedirs(os.path.join(to, face), exist_ok=True)
        for name, how in zip(NAMES, scenes): Image.fromarray((np.clip(how(name), 0, 1) * 255).round().astype('uint8')).convert('RGBA').save(os.path.join(to, face, name + '.png'))
        print(face, flush=True)
