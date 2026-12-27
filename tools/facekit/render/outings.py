"""More faces with something else on each digit: python outings.py out-folder [face ...]

months: 1 is January, 2 is February and so on; 0 is the tenth, and the colon the last. animal_world: another animal each, where it lives.
sports_day: another sport each. The scenes are drawn here; animals and some things in them are Microsoft's Fluent Emoji (MIT), from
FACEKIT/assets/fluent. Needs what movies.py needs.
"""
import glob
import math
import os
import random
import sys
import numpy as np
from PIL import Image
from paintings import FONTS, NAMES, H, W, rgb
from lettering import K, done, lay, mask, paper, shift
from cinema import X, Y, area, box, cast, edt, fade, glow, line, on, oval, smooth
from movies import R, down, put, stars
from worlds import at, hoop, scene

FLUENT = os.path.join(os.path.dirname(FONTS), 'assets', 'fluent', 'assets')


def emoji(name, x, y, size, flip=False, turn=0, opacity=1):
    """One of them, by its middle"""
    f = (glob.glob(os.path.join(FLUENT, name, 'Flat', '*.svg')) or glob.glob(os.path.join(FLUENT, name, 'Default', 'Flat', '*.svg')))[0]; s = open(f, encoding='utf8').read(); s = s[s.index('>') + 1:s.rindex('</svg>')]; k = size / 32
    return f'<g transform="translate({x} {y}) rotate({turn}) scale({-k if flip else k:.4f} {k:.4f}) translate(-16 -16)" opacity="{opacity}">{s}</g>'


def clouds(*P, q='ffffff', o=.9): return ''.join(oval(x + a * z, y + b * z, c * z, c * .6 * z, q, f'opacity="{o}"') for x, y, z in P for a, b, c in ((-24, 5, 24), (0, -5, 32), (27, 5, 24)))
def tree(x, y, h, q, z=.42): w = h * z; return box(x - 4, y - 8, 8, 14, '5c3820') + ''.join(area(f'M{x - w * (.5 + k * .25)} {y - h * .28 * (2 - k) - 6} L{x} {y - h * .28 * (2 - k) - h * .44} L{x + w * (.5 + k * .25)} {y - h * .28 * (2 - k) - 6}Z', q) for k in range(3))
def snowfall(r, n): return ''.join(oval(r.uniform(0, W), r.uniform(0, H), c, c, 'ffffff', f'opacity="{r.uniform(.6, 1):.2f}"') for c in (r.uniform(1.4, 4.4) for _ in range(n)))
def round_tree(x, y, r_, q, light): return box(x - 5, y, 10, r_ * 1.3, '6c4428') + oval(x, y - r_ * .4, r_, r_ * 1.05, q) + oval(x - r_ * .25, y - r_ * .62, r_ * .62, r_ * .62, light)


# ---- The year ----

def january(name):
    r = R(name, 'new'); s = stars(r, 40, 300) + ''.join(''.join(line(f'M{x + z * .25 * math.cos(a):.0f} {y + z * .25 * math.sin(a):.0f} L{x + z * math.cos(a):.0f} {y + z * math.sin(a):.0f}', q, 3) + oval(x + z * 1.12 * math.cos(a), y + z * 1.12 * math.sin(a), 2.6, 2.6, 'fff4d0') for a in np.linspace(0, math.tau, 16, endpoint=False)) for x, y, z, q in ((52, 66, 46, 'f8c838'), (222, 92, 52, 'f04878'), (42, 230, 34, '48c8f0'), (236, 246, 32, '98e058'))) + ''.join(tree(x, 420, h, '24486c') for x, h in ((20, 110), (60, 80), (212, 90), (252, 120))) + area('M0 414 Q80 392 150 408 T270 400 V480 H0Z', 'e8f0fc') + emoji('Snowman', 135, 424, 92) + snowfall(r, 40); return done(paper(put(scene(s, (0, '0c1440'), (1, '38589c')), name, 'chango', 160, 280, 'fffaf0', 0, -36, '1c2c64', 7, .3), .03))


def february(name):
    r = R(name, 'love'); heart = lambda x, y, z, q, t=0: at(x, y, z, area('M0 14 Q-26 -6 -16 -20 Q-6 -30 0 -16 Q6 -30 16 -20 Q26 -6 0 14Z', q), t); s = ''.join(heart(r.uniform(6, 264), r.uniform(10, 470), r.uniform(.4, 1.1), r.choice(('f8a0b4', 'f47890', 'fcc8d0')), r.uniform(-30, 30)) for _ in range(46)) + at(135, 420, 1.0, box(-64, -40, 128, 84, 'fbf4e8', 4) + line('M-62 -38 L0 10 L62 -38', 'd8b8a0', 3.4) + line('M-62 42 L-16 0 M62 42 L16 0', 'd8b8a0', 2.4)) + heart(135, 430, 1.4, 'd82840'); return done(paper(put(scene(s, (0, 'f890a4'), (1, 'e85870')), name, 'lobster', 186, 280, 'fffaf4', 0, -52, 'a81c38', 7, .25), .03))


def march(name):
    s = clouds((40, 60, 1), (226, 120, .8), (60, 230, .7)) + ''.join(line(f'M{x} {y} q30 -14 60 0 q20 12 8 22 q-12 4 -10 -8', 'ffffff', 4, 'opacity=".7"') for x, y in ((10, 300), (170, 200), (150, 330))) + area('M0 420 Q90 380 180 408 T270 396 V480 H0Z', '78b848') + area('M0 446 Q120 416 270 446 V480 H0Z', '589c38') + emoji('Kite', 212, 66, 96) + f'<path d="M190 100 Q170 240 220 300 T204 420" fill="none" stroke="#5c4c4c" stroke-width="2"/>' + ''.join(at(x, 440, z, line('M0 34 V0', '3c8c30', 4) + area('M0 30 q-16 -8 -18 -26 q16 4 18 26z', '48a038') + ''.join(f'<ellipse cx="0" cy="-10" rx="4.6" ry="10" transform="rotate({k * 60})" fill="#f8d838"/>' for k in range(6)) + oval(0, 0, 7, 7, 'f09020')) for x, z in ((26, 1), (62, .8), (98, 1.05), (140, .85), (244, 1.0))); return done(paper(put(scene(s, (0, '58b0e0'), (1, 'e0f4f0')), name, 'fredoka', 170, 300, 'fffbe8', -16, -28, '2c6c88', 7, .25), .03))


def april(name):
    s = clouds((60, 50, .9), (220, 80, .7)) + area('M0 396 Q90 366 180 390 T270 380 V480 H0Z', '88cc58') + area('M0 430 Q130 400 270 432 V480 H0Z', '68b040') + emoji('Rabbit', 58, 404, 84) + emoji('Hatching chick', 214, 414, 78) + ''.join(at(x, y, 1, oval(0, 0, 14, 19, q) + line('M-13 -3 q6 -6 13 0 t13 0', 'fffbe8', 3.4) + ''.join(oval(a, 9, 2.4, 2.4, 'fffbe8') for a in (-6, 0, 6)), t) for x, y, q, t in ((112, 446, 'f06888', -14), (140, 454, '48a8e0', 8), (168, 446, 'f8b830', 16), (22, 462, 'a868d0', -8))); return done(paper(put(scene(s, (0, '8cd0f0'), (1, 'f4f8d8')), name, 'sniglet', 184, 290, 'f8d838', 0, -52, '5c8c28', 8, .2), .03))


def may(name):
    s = clouds((40, 50, .8), (224, 60, .9)) + area('M0 390 H270 V480 H0Z', '78b84c') + ''.join(emoji('Tulip', x, y, z) for x, y, z in ((24, 414, 72), (74, 424, 78), (126, 414, 72), (178, 424, 78), (232, 414, 74), (50, 446, 70), (102, 452, 70), (154, 446, 70), (206, 452, 70), (252, 450, 66), (4, 454, 66))) + emoji('Honeybee', 222, 130, 58, True) + emoji('Honeybee', 40, 262, 46) + ''.join(line(d, 'fffbe8', 2.6, 'stroke-dasharray="2 8"') for d in ('M262 200 Q230 210 236 170', 'M4 320 Q30 330 34 290')); return done(paper(put(scene(s, (0, '68c0e8'), (1, 'f0f8e0')), name, 'bubblegumsans', 184, 290, 'e83c78', 0, -44, 'fffbf0', 8, .2), .03))


def june(name):
    s = oval(218, 58, 40, 40, 'fff0a0') + clouds((56, 70, .8)) + ''.join(area(f'M{x} 480 Q{x + a} 420 {x + a * 1.6} {390 - abs(a)}', 'none').replace('fill="#none"', 'fill="none" stroke="#4c9c3c" stroke-width="5"') for x, a in ((10, 8), (40, -10), (240, 10), (262, -8))) + area('M0 420 Q135 394 270 420 V480 H0Z', '58a840') + emoji('Strawberry', 60, 416, 92, turn=-12) + emoji('Strawberry', 206, 420, 86, turn=14) + emoji('Strawberry', 134, 430, 80, turn=4) + emoji('Lady beetle', 236, 330, 34, turn=20); return done(paper(put(scene(s, (0, '48b8e0'), (1, 'e8f8d0')), name, 'chango', 180, 290, 'fffaf0', 0, -50, 'd02838', 8, .25), .03))


def july(name):
    s = oval(56, 62, 40, 40, 'fff0a0') + box(0, 250, W, 100, 'url(#w)') + ''.join(line(f'M{x} {y} q9 -7 18 0 t18 0', 'ffffff', 3, 'opacity=".8"') for x, y in ((14, 280), (190, 272), (220, 306), (30, 318))) + area('M0 340 Q60 326 130 342 T270 334 V480 H0Z', 'f8dc98') + area('M0 344 Q60 330 130 346 T270 338', 'fffbf0').replace('fill="#fffbf0"', 'fill="none" stroke="#fffbf0" stroke-width="8"') + emoji('Palm tree', 232, 270, 170, True) + emoji('Beach with umbrella', 62, 404, 120) + at(196, 436, 1, oval(0, 0, 24, 24, 'f4f4f4') + ''.join(area(f'M0 0 L{24 * math.cos(a):.1f} {24 * math.sin(a):.1f} A24 24 0 0 1 {24 * math.cos(a + .52):.1f} {24 * math.sin(a + .52):.1f}Z', q) for a, q in ((0, 'f04848'), (1.05, '48a8e8'), (2.1, 'f8c830'), (3.14, 'f04848'), (4.2, '48a8e8'), (5.25, 'f8c830')))); return done(paper(put(scene(s, (0, '38b0e8'), (.55, 'd0f0f0'), (1, 'd0f0f0'), defs=fade('w', (0, '28a0c8'), (1, '88e0e0'))), name, 'LilitaOne', 176, 280, 'fffbf0', -18, -40, 'f07028', 8, .25), .03))


def august(name):
    r = R(name, 'camp'); s = stars(r, 90, 330) + oval(216, 66, 34, 34, 'fcf4c8') + oval(204, 58, 30, 30, '1c2860') + ''.join(tree(x, 410, h, q) for x, h, q in ((14, 210, '1c4440'), (62, 160, '24544c'), (206, 170, '24544c'), (256, 220, '1c4440'))) + area('M0 404 Q135 384 270 404 V480 H0Z', '2c5c3c') + emoji('Tent', 72, 404, 116) + oval(204, 420, 60, 40, 'url(#g)') + at(204, 440, 1.0, area('M0 -52 Q28 -20 16 2 H-16 Q-28 -20 0 -52Z', 'f07820') + area('M0 -30 Q14 -12 8 2 H-8 Q-14 -12 0 -30Z', 'fce060') + line('M-24 8 L24 -2 M-24 -2 L24 8', '6c3c20', 8)); return done(paper(put(scene(s, (0, '14184c'), (1, '3c6c8c'), defs=glow('g', (0, 'ffb84090'), (1, 'ff900000'))), name, 'yesevaone', 176, 270, 'fce8a8', 0, -52, '14184c', 7, .3), .03))


def september(name):
    r = R(name, 'leaves'); s = ''.join(line(f'M-5 {y} H275', 'c8dcec', 2) for y in range(30, 480, 24)) + line('M44 0 V480', 'f0a0a8', 2.6) + emoji('Backpack', 70, 408, 112) + emoji('Red apple', 206, 422, 74) + box(130, 440, 136, 12, 'f0b830', 2) + area('M130 440 l-18 6 l18 6z', 'f0d8b0') + area('M118 444 l-6 2 l6 2z', '2c2420') + box(250, 440, 16, 12, 'f07888', 3) + ''.join(emoji(('Maple leaf', 'Fallen leaf')[k % 2], x, y, z, turn=r.uniform(0, 360)) for k, (x, y, z) in enumerate(((236, 50, 50), (34, 80, 40), (246, 250, 38), (28, 300, 34)))); return done(paper(put(on(np.ones((H * K, W * K, 3)) * rgb('fbf8ec'), s), name, 'fredoka', 160, 280, 'd87020', 0, -54, 'fffdf6', 8, .15), .03))


def october(name):
    r = R(name, 'pumpkin'); s = oval(135, 180, 130, 130, 'f8b848') + ''.join(emoji('Bat', x, y, z, turn=t) for x, y, z, t in ((40, 60, 52, -12), (232, 86, 44, 14), (30, 250, 34, 10), (246, 240, 36, -8))) + ''.join(line(d, '1c1024', w) for d, w in (('M262 480 Q240 330 256 200', 16), ('M252 300 Q220 270 206 280 M250 260 Q230 230 236 206 M254 340 Q226 330 214 346', 6))) + area('M0 420 Q135 390 270 420 V480 H0Z', '241430') + emoji('Jack-o-lantern', 80, 412, 116) + emoji('Jack-o-lantern', 190, 430, 78) + emoji('Ghost', 232, 370, 56, opacity=.9); return done(paper(put(scene(s, (0, '2c1848'), (1, 'c85428')), name, 'chelaone', 172, 270, 'fff4d8', 0, -54, '2c1430', 8, .3), .03))


def december(name):
    r = R(name, 'tree'); s = stars(r, 50, 300) + area('M0 404 Q90 380 180 400 T270 392 V480 H0Z', 'eef4fc') + emoji('Christmas tree', 135, 392, 148) + emoji('Wrapped gift', 48, 432, 68) + emoji('Wrapped gift', 222, 436, 60) + snowfall(r, 60)
    if name == 'colon': return done(paper(on(put(scene(s, (0, '14284c'), (1, '5c84a8')), name, 'chango', 170, 240, 'f04040', 0, -16, 'fff4d0', 6, .35), ''.join(box(127, 113 + k * 132, 16, 13, 'f0c040', 3) + oval(122, 146 + k * 132, 7, 9, 'ffffff', 'opacity=".55"') for k in (0, 1))), .03))
    return done(paper(put(scene(s, (0, '14284c'), (1, '5c84a8')), name, 'chango', 170, 240, 'd82c34', 0, -70, 'fffaf0', 8, .3), .03))


# ---- Animals ----

def ice(name):
    r = R(name, 'cold'); s = ''.join(area(f'M{x} {330} l{w * .3} {-h} l{w * .25} {h * .3} l{w * .2} {-h * .4} l{w * .25} {h * 1.1}z', q) for x, w, h, q in ((-20, 130, 90, 'c8e4f4'), (150, 150, 110, 'b8dcf0'))) + box(0, 326, W, 160, '3c88b0') + ''.join(area(f'M{x} {y} h{w} l-10 12 h-{w - 18}z', 'f4fafc') + area(f'M{x + 8} {y + 12} h{w - 20} l-8 10 h-{w - 34}z', '88c4dc') for x, y, w in ((-14, 440, 120), (120, 452, 164), (178, 360, 80))) + emoji('Polar bear', 92, 408, 104) + emoji('Penguin', 192, 416, 72) + emoji('Penguin', 236, 424, 56, True) + ''.join(line(f'M{x} -5 Q{x + 40} 60 {x - 10} 140', q, 26, 'opacity=".28"') for x, q in ((40, '58f0b0'), (110, '48d8e8'), (190, '98f080'))) + snowfall(r, 24); return done(paper(put(scene(s, (0, '1c3c70'), (1, 'a8dcec')), name, 'sniglet', 186, 280, 'fbfeff', 0, -62, '1c4c78', 7, .25), .03))


def savanna(who, two=None, air=('f07840', 'fcc870'), rim='6c2c14'):
    def draw(name):
        s = oval(135, 200, 124, 124, 'fce090') + area('M0 380 Q135 362 270 380 V480 H0Z', 'd89840') + line('M232 384 Q228 330 214 300 M230 340 Q246 310 250 296', '4c2c18', 8) + ''.join(oval(x, y, a, 13, '5c7828') for x, y, a in ((212, 288, 48), (250, 276, 34), (176, 298, 26))) + ''.join(line(f'M{x} 480 q-3 -22 {-8 if x % 2 else 8} -38', 'a87028', 4) for x in range(3, 270, 13)) + who; return done(paper(put(scene(s, (0, air[0]), (1, air[1])), name, 'bevan', 170, 236, 'fff6e0', *(two or (0, -92)), rim, 7, .25), .05))
    return draw


def flamingos(name):
    s = oval(212, 70, 36, 36, 'fff0c0') + box(0, 340, W, 140, 'url(#w)') + ''.join(line(f'M{x} {y} h{w}', 'ffffff', 2.4, 'opacity=".55"') for x, y, w in ((10, 360, 60), (180, 372, 70), (40, 440, 60), (170, 456, 80), (100, 400, 50))) + ''.join(line(f'M{x} 480 Q{x + a} 380 {x + a * 1.4} {y}', '4c8c48', 5) for x, a, y in ((8, 6, 250), (24, -6, 290), (262, -8, 240), (246, 4, 290))) + emoji('Flamingo', 74, 384, 150) + emoji('Flamingo', 206, 396, 124, True); return done(paper(put(scene(s, (0, 'f8a8a0'), (1, 'fce8d0'), defs=fade('w', (0, 'f0b8b0'), (1, '58a8b0'))), name, 'yesevaone', 176, 246, 'fffaf4', 0, -90, 'c83c68', 7, .25), .04))


def outback(name):
    s = oval(135, 226, 120, 120, 'fcd078') + area('M10 340 Q30 268 90 266 H180 Q240 270 262 340Z', 'b84c28') + ''.join(line(f'M{x} 272 Q{x - 8} 300 {x - 12} 338', '943818', 4) for x in (70, 104, 140, 176, 210)) + area('M0 336 Q135 324 270 336 V480 H0Z', 'd87838') + ''.join(area(f'M{x} {y} q-10 -24 -20 -26 q12 2 18 10 q-2 -18 -8 -24 q14 6 14 24 q6 -14 14 -18 q-6 10 -6 22 q8 -10 20 -10 q-14 4 -20 22z', '7c8c3c') for x, y in ((40, 460), (240, 470), (226, 360))) + emoji('Kangaroo', 128, 398, 150); return done(paper(put(scene(s, (0, '40a8c8'), (1, 'e8f0d8')), name, 'chango', 164, 230, 'fff6e0', 0, -102, '7c2c14', 7, .25), .05))


def reef(name):
    r = R(name, 'coral'); s = ''.join(area(f'M{x} -5 h30 L{x - 40} 480 h-80z', 'ffffff', 'opacity=".09"') for x in (70, 150, 240)) + ''.join(line(f'M{x} 484 Q{x + a} {484 - h * .6:.0f} {x + a * .3:.0f} {484 - h}', q, 11) for x, a, h, q in ((14, 12, 90, 'f06888'), (40, -14, 70, 'f8a040'), (66, 10, 96, 'c868d0'), (208, -10, 80, 'f8a040'), (232, 14, 100, 'f06888'), (258, -8, 72, 'c868d0'))) + area('M0 456 Q135 436 270 456 V480 H0Z', 'f4dca0') + emoji('Octopus', 136, 408, 118) + emoji('Tropical fish', 40, 300, 56) + emoji('Tropical fish', 236, 326, 48, True) + emoji('Turtle', 226, 60, 60, True, 12) + ''.join(hoop(f'{r.uniform(20, W - 20):.0f}', f'{r.uniform(10, 420):.0f}', f'{r.uniform(3, 8):.1f}', 'e0fcff', 2, 'opacity=".6"') for _ in range(18)); return done(paper(put(scene(s, (0, '48d0e0'), (1, '0c5c90')), name, 'bubblegumsans', 176, 260, 'fffbe8', -4, -70, '0c4870', 7, .3), .03))


def snowwood(name):
    r = R(name, 'owl'); s = oval(200, 78, 46, 46, 'fcf4d0') + stars(r, 50, 260) + ''.join(box(x, 0, w, 480, q) + ''.join(area(f'M{x} {y} h{w * .55} l-4 5 h-{w * .55 - 4}z', '2c3440') for y in range(24, 470, 53)) for x, w, q in ((2, 26, 'e4e8ec'), (240, 30, 'd8dee4'))) + line('M20 330 Q130 310 262 336', '5c4430', 15) + area('M20 324 Q130 304 262 330 L258 322 Q130 294 22 316Z', 'f4f8fc') + emoji('Owl', 92, 262 + 10, 106) + emoji('Fox', 170, 420, 104) + area('M0 454 Q135 436 270 454 V480 H0Z', 'f4f8fc') + snowfall(r, 40); return done(paper(put(scene(s, (0, '1c2c58'), (1, '6c8cb0')), name, 'fredoka', 150, 200, 'fffbf0', 12, -122, '1c2c58', 7, .3), .03))


def jungle(name):
    r = R(name, 'vines'); leaf = lambda x, y, z, t, q: at(x, y, z, area('M0 0 Q-26 -40 0 -96 Q26 -40 0 0Z', q) + line('M0 0 V-86', '1c4c28', 2), t); s = ''.join(leaf(r.uniform(-10, 280), r.uniform(30, 480), r.uniform(.8, 1.4), r.uniform(0, 360), r.choice(('1c5c34', '2c7c40', '3c9448', '246c4c'))) for _ in range(42)) + ''.join(f'<path d="M{x} -10 Q{x + a} 160 {x - a} 330" fill="none" stroke="#4c7c2c" stroke-width="6"/>' for x, a in ((30, 18), (238, -16))) + emoji('Parrot', 218, 372, 104, True) + emoji('Monkey', 72, 402, 120) ; return done(paper(put(scene(s, (0, '2c8c58'), (1, '0c3c28')), name, 'chango', 174, 246, 'fff8d8', 0, -76, '0c3420', 9, .4), .04))


def bamboo(name):
    s = ''.join(box(x, 0, w, 480, q) + ''.join(line(f'M{x - 1} {y} h{w + 2}', '4c7c2c', 4) for y in range(k * 17 % 60, 480, 66)) for k, (x, w, q) in enumerate(((6, 20, '8cbc48'), (40, 15, 'a0cc5c'), (76, 18, '8cbc48'), (176, 16, 'a0cc5c'), (208, 20, '8cbc48'), (244, 17, 'a0cc5c')))) + ''.join(area(f'M{x} {y} q{e * 26} -14 {e * 46} 6 q{-e * 24} 8 {-e * 46} -6z', '5c9c34') for x, y, e in ((26, 60, 1), (60, 130, 1), (208, 90, -1), (244, 180, -1), (26, 260, 1), (244, 320, -1), (176, 30, 1))) + area('M0 440 Q135 420 270 440 V480 H0Z', '4c8c3c') + emoji('Panda', 135, 392, 148); return done(paper(put(scene(s, (0, 'e4f4c0'), (1, 'a8d478')), name, 'chango', 168, 232, '1c2420', 0, -100, 'fffdf0', 9, .25), .03))


def wings(name):
    r = R(name, 'garden'); s = clouds((50, 50, .8), (220, 70, .7)) + area('M0 410 Q135 384 270 410 V480 H0Z', '78bc50') + ''.join(emoji('Sunflower', x, y, z) for x, y, z in ((36, 412, 88), (232, 410, 92), (92, 440, 64), (184, 442, 62))) + ''.join(emoji('Butterfly', x, y, z, turn=t) for x, y, z, t in ((52, 146, 72, -14), (222, 190, 80, 16), (56, 312, 60, 12), (214, 318, 54, -10))) + emoji('Lady beetle', 136, 436, 46); return done(paper(put(scene(s, (0, '78c8f0'), (1, 'f4f8dc')), name, 'chango', 160, 250, 'fffaf0', 0, 0, '3c6ca8', 7, .25), .03))


# ---- Sports ----

def hoops(name):
    s = ''.join(box(0, y, W, 38, q) for y, q in zip(range(330, 480, 38), ('d88c48', 'c87c3c', 'd88c48', 'c87c3c'))) + ''.join(oval(x, y, 10, 11, q) for y in range(214, 330, 24) for x, q in ((14 + i * 22 + (y // 24 % 2) * 11, ('5c4878', '6c5488', '4c3c68')[(i + y) % 3]) for i in range(12))) + box(38, 30, 194, 150, 'f8f8fc', 8) + line('M38 30 H232 V180 H38Z', 'd83828', 7) + line('M96 76 H174 V148 H96Z', 'd83828', 5) + f'<ellipse cx="135" cy="176" rx="56" ry="13" fill="none" stroke="#e85020" stroke-width="8"/>' + ''.join(line(f'M{82 + k * 15} 182 L{98 + k * 10.6:.0f} 262 M{82 + k * 15 + 15 if k < 7 else 188} 182 L{98 + k * 10.6 - 6:.0f} 262', 'ffffff', 2.4) for k in range(8)) + emoji('Basketball', 222, 416, 82) ; return done(paper(put(scene(s, (0, '3c2c5c'), (1, '6c4c80')), name, 'chango', 150, 210, 'fffaf0', -26, 108, '3c1c2c', 8, .3), .03))


def surf(name):
    s = oval(210, 70, 42, 42, 'fff0a0') + area('M-10 480 V240 Q60 120 170 140 Q250 160 262 240 Q230 190 180 200 Q130 214 140 280 Q160 370 280 380 V480Z', '1c98b8') + area('M-10 480 V300 Q50 190 130 190 Q100 260 130 320 Q170 400 280 400 V480Z', '38b8c8') + ''.join(area(f'M{x} {y} q14 -22 30 -10 q14 -12 24 4 q-8 14 -24 10 q-16 8 -30 -4z', 'ffffff') for x, y in ((190, 226), (214, 250), (150, 176), (106, 150), (228, 196))) + ''.join(line(d, 'ffffff', 4, 'opacity=".6"') for d in ('M20 340 Q70 250 120 230', 'M10 400 Q70 320 122 300', 'M60 450 Q140 400 230 430')) + emoji('Person surfing', 100, 396, 124); return done(paper(put(scene(s, (0, 'f8a870'), (1, 'fce8c0')), name, 'bangers', 150, 250, 'fffbf0', 26, -76, '0c5c78', 7, .25), .03))


def tennis(name):
    s = ''.join(box(0, y, W, 40, ('c85c34', 'd06840')[(y // 40) % 2]) for y in range(0, 480, 40)) + line('M30 -10 V490 M240 -10 V490 M30 60 H240 M135 60 V210', 'fbf4e8', 6) + box(-5, 196, 280, 46, 'ffffff', 0, 'opacity=".16"') + ''.join(line(f'M{x} 198 V242', 'fbf4e8', 1.2, 'opacity=".55"') for x in range(0, 270, 10)) + ''.join(line(f'M0 {y} H270', 'fbf4e8', 1.2, 'opacity=".55"') for y in range(206, 242, 10)) + line('M-5 196 H275', 'fbf4e8', 6) + at(194, 400, 1.0, oval(0, -10, 42, 54, 'none').replace('fill="#none"', 'fill="#ffffff" fill-opacity=".25" stroke="#24408c" stroke-width="8"') + ''.join(line(f'M{a} {-10 - 48 * math.sqrt(max(1 - (a / 42) ** 2, 0)):.0f} V{-10 + 48 * math.sqrt(max(1 - (a / 42) ** 2, 0)):.0f}', 'fbf4e8', 1.6) for a in range(-32, 40, 9)) + ''.join(line(f'M{-38 * math.sqrt(max(1 - (b / 52) ** 2, 0)):.0f} {b - 10} H{38 * math.sqrt(max(1 - (b / 52) ** 2, 0)):.0f}', 'fbf4e8', 1.6) for b in range(-40, 48, 10)) + line('M0 44 V92', '24408c', 12) + line('M0 66 V96', '1c1c24', 13), 32) + oval(72, 420, 25, 25, 'd8ec48') + '<path d="M54 404 Q72 420 56 440 M90 402 Q72 420 90 438" fill="none" stroke="#fbfcf0" stroke-width="4"/>'; return done(paper(put(on(np.ones((H * K, W * K, 3)) * rgb('c85c34'), s), name, 'archivoblack', 170, 236, 'fffaf0', -4, -54, '5c2414', 7, .3), .05))


def football(name):
    s = ''.join(box(0, y, W, 34, ('48a040', '58b04c')[(y // 34) % 2]) for y in range(272, 480, 34)) + ''.join(oval(12 + i * 21 + (j % 2) * 10, 24 + j * 22, 9, 10, ('e84c40', 'f4f0e8', '3868c0', 'f8c838')[(i * 3 + j * 5) % 4]) for j in range(8) for i in range(13)) + box(0, 196, W, 78, '2c3c5c') + ''.join(line(f'M{x} 84 V330', 'ffffff', 1.4, 'opacity=".5"') for x in range(34, 240, 13)) + ''.join(line(f'M28 {y} H242', 'ffffff', 1.4, 'opacity=".5"') for y in range(90, 330, 13)) + line('M26 336 V78 H244 V336', 'ffffff', 9) + line('M0 340 H270', 'ffffff', 5) + emoji('Soccer ball', 208, 412, 92) + line('M20 470 L140 432', 'ffffff', 4, 'opacity=".5"'); return done(paper(put(scene(s, (0, '1c2c4c'), (1, '3c5c8c')), name, 'archivoblack', 172, 230, 'f8d838', -8, -32, '1c2c4c', 8, .35), .03))


def swimming(name):
    s = ''.join(line(' '.join(f'{"M" if k == 0 else "L"}{x + 7 * math.sin(k * .7 + x):.0f} {k * 16}' for k in range(32)), 'a8f0f8', 2, 'opacity=".5"') for x in range(10, 270, 16)) + ''.join(''.join(oval(x, y, 7.4, 7.4, ('e83838', 'fbf8f0')[(y // 16) % 2]) for y in range(4, 480, 16)) for x in (18, 252)) + box(128, 0, 14, 480, '1c4c88', 0, 'opacity=".35"') + ''.join(line(f'M{x} {y} q10 -9 20 0 t20 0 t20 0', 'ffffff', 4, 'opacity=".7"') for x, y in ((40, 330), (170, 340), (60, 452), (150, 460))) + emoji('Person swimming', 135, 394, 140); return done(paper(put(scene(s, (0, '28b8d8'), (1, '1888c0')), name, 'racingsansone', 190, 280, 'fffbf0', -4, -62, '104c80', 8, .3), .03))


def cycling(name):
    s = area('M-10 330 L50 220 L92 268 L150 176 L212 262 L280 214 V400 H-10Z', '6c84a8') + area('M150 176 L172 206 L156 210 L146 200 L132 206Z M50 220 L66 238 L52 244 L40 238Z', 'fbfaf4') + area('M0 330 Q90 296 170 326 T270 312 V480 H0Z', '88b84c') + area('M-10 480 Q40 420 150 408 Q230 398 226 370 Q214 350 130 346 L132 340 Q240 340 254 372 Q262 408 180 430 Q120 446 110 480Z', '5c5c64') + ''.join(tree(x, y, h, '3c7c3c') for x, y, h in ((24, 372, 56), (48, 384, 46), (250, 350, 40), (100, 360, 34))) + emoji('Person biking', 150, 402, 118) + clouds((50, 60, .8), (226, 110, .7)); return done(paper(put(scene(s, (0, '68b8e8'), (1, 'f0f4d8')), name, 'racingsansone', 184, 250, 'f8d020', 0, -96, '2c3c5c', 8, .25), .03))


def skiing(name):
    r = R(name, 'slope'); s = area('M-10 300 L60 170 L110 240 L180 130 L280 290 V400 H-10Z', 'b8d0ec') + area('M180 130 L230 210 L200 204 L184 222 L164 200 L146 184Z', 'ffffff') + area('M0 270 Q120 280 270 400 V480 H0Z', 'f8fbff') + line('M0 330 Q120 340 250 470 M0 350 Q110 356 226 480', 'c0d4ec', 6) + ''.join(tree(x, y, h, '2c6c64') + tree(x, y - 4, h * .9, 'e8f2fc', .30) for x, y, h in ((28, 300, 70), (232, 372, 80), (250, 400, 60))) + at(126, 392, 1.2, line('M-58 14 L62 52 M-52 2 L66 40', 'e83c30', 7) + line('M-4 24 L-14 -4 L12 -14 M12 -14 L10 -46', '24408c', 13) + line('M10 -44 L34 -26 L44 -30 M34 -26 L-20 22', 'f8b830', 9) + line('M44 -30 L-34 -2', '5c5c6c', 3) + oval(14, -62, 13, 13, 'e83c30') + box(16, -66, 14, 8, '1c1c28', 3)) + snowfall(r, 50); return done(paper(put(scene(s, (0, '3888d0'), (1, 'd8ecfc')), name, 'fugazone', 190, 250, 'fffdf8', 0, -98, 'c82c34', 8, .25), .03))


def golf(name):
    s = clouds((50, 60, .9), (220, 40, .8)) + ''.join(round_tree(x, y, z, '3c8840', '58a850') for x, y, z in ((16, 280, 36), (64, 290, 28), (252, 276, 40), (214, 294, 24))) + area('M0 330 Q90 300 180 322 T270 312 V480 H0Z', '68b848') + oval(150, 412, 116, 44, '98d868') + area('M10 400 Q30 380 70 390 Q84 410 50 416 Q14 420 10 400Z', 'f4e0a8') + oval(196, 412, 16, 5.6, '2c4c24') + line('M196 412 V262', 'fbfaf4', 5) + area('M196 262 L246 280 L196 300Z', 'e83838') + oval(96, 432, 12, 12, 'ffffff') + ''.join(oval(96 + a, 432 + b, 1.5, 1.5, 'c8ccd0') for a in (-6, 0, 6) for b in (-5, 1, 6)); return done(paper(put(scene(s, (0, '58b8e8'), (1, 'ecf8e4')), name, 'chonburi', 180, 260, 'fffdf4', -26, -92, '2c6c3c', 7, .25), .03))


def skating(name):
    r = R(name, 'rink'); s = ''.join(box(x, 60 + (x * 7 % 40), 34, 190, q) + ''.join(box(x + 6 + i * 12, 78 + (x * 7 % 40) + j * 26, 7, 13, 'fce08c') for i in range(2) for j in range(6)) for x, q in ((-6, '3c4878'), (40, '4c5888'), (196, '4c5888'), (240, '3c4878'))) + ''.join(f'<path d="M{x} 40 Q{x + 45} 74 {x + 90} 40" fill="none" stroke="#1c2448" stroke-width="2.4"/>' + ''.join(oval(x + 45 + a, 57 - a * a / 120, 4.4, 5.4, q) for a, q in ((-32, 'f8d048'), (-12, 'f05858'), (12, '58d088'), (32, '58b0f0'))) for x in (0, 90, 180)) + oval(135, 412, 170, 98, 'e4f2fc') + f'<path d="M60 400 Q80 350 135 400 T210 400 Q190 450 135 400 T60 400" fill="none" stroke="#a0c4e0" stroke-width="5"/>' + emoji('Ice skate', 74, 420, 98) + emoji('Ice skate', 200, 412, 92, True) + snowfall(r, 46); return done(paper(put(scene(s, (0, '1c2858'), (1, '7898c8')), name, 'chango', 166, 250, 'fffdf8', 0, -44, '24407c', 8, .3), .03))


def bowling(name):
    pin = lambda x, y, z: at(x, y, z, area('M0 -62 Q15 -62 13 -42 Q9 -28 15 -10 Q26 16 13 46 H-13 Q-26 16 -15 -10 Q-9 -28 -13 -42 Q-15 -62 0 -62Z', 'fffdf6') + area('M4 -62 Q15 -60 13 -42 Q9 -28 15 -10 Q26 16 13 46 H2 Q12 10 4 -14 Q0 -32 4 -62Z', 'd8d4cc') + line('M-12 -34 H12 M-11 -26 H11', 'd82c34', 4)); s = box(0, 0, W, 130, '1c1c3c') + ''.join(oval(x, 24, 9, 9, q) for x, q in zip(range(20, 270, 28), ('f04878', 'f8c838', '48c8f0') * 4)) + area('M70 130 H200 L290 480 H-20Z', 'e0a860') + ''.join(line(f'M{70 + k * 18.6:.0f} 130 L{-20 + k * 44:.0f} 480', 'c08840', 2) for k in range(8)) + area('M70 130 L-20 480 H-60 L40 130Z M200 130 L290 480 H330 L230 130Z', '3c2c4c') + ''.join(pin(x, y, z) for x, y, z in ((84, 112, .74), (118, 112, .74), (152, 112, .74), (186, 112, .74), (101, 126, .82), (135, 126, .82), (169, 126, .82))) + oval(196, 414, 52, 52, 'url(#b)') + ''.join(oval(x, y, 7, 8, '0c1c38') for x, y in ((186, 388), (206, 386), (199, 404))); return done(paper(put(on(np.ones((H * K, W * K, 3)) * rgb('1c1c3c'), s, '<radialGradient id="b" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#78b8ff"/><stop offset=".5" stop-color="#2858c0"/><stop offset="1" stop-color="#101c58"/></radialGradient>'), name, 'LilitaOne', 164, 220, 'f04050', -36, 42, 'fffdf4', 8, .3), .03))


def boxing(name):
    s = area('M0 400 H270 V480 H0Z', '3868b0') + ''.join(area(f'M135 -60 L{x} 400 h60z', 'fff4c0', 'opacity=".12"') for x in (-20, 60, 140, 220)) + ''.join(line(f'M-5 {y} H275', q, 9) for y, q in ((330, 'e83838'), (362, 'fbf8f0'), (394, '3878d8'))) + box(6, 300, 24, 130, 'd83030', 4) + box(240, 300, 24, 130, 'd83030', 4) + emoji('Boxing glove', 72, 410, 120) + emoji('Boxing glove', 198, 410, 120, True); return done(paper(put(scene(s, (0, '14141c'), (1, '4c3c54')), name, 'chango', 160, 250, 'f8c830', 0, -22, '3c1418', 8, .3), .04))


giraffe = savanna(emoji('Giraffe', 62, 366, 176), (36, -70), ('3ca0b8', 'd8f0dc'), '1c4c5c')
elephant = savanna(emoji('Elephant', 116, 398, 150))
camels = savanna(emoji('Lion', 128, 402, 128) + emoji('Zebra', 230, 410, 84, True))
FACES = {
    'months': (october, january, february, march, april, may, june, july, august, september, december, january, july, december),
    'animal_world': (ice, giraffe, flamingos, outback, elephant, reef, camels, snowwood, bamboo, jungle, wings, ice, bamboo, wings),
    'sports_day': (hoops, surf, tennis, football, swimming, cycling, skiing, golf, skating, bowling, boxing, surf, football, boxing),
}

if __name__ == '__main__':
    to, only = sys.argv[1], sys.argv[2:]
    for face, scenes in FACES.items():
        if only and face not in only: continue
        os.makedirs(os.path.join(to, face), exist_ok=True)
        for name, how in zip(NAMES, scenes): Image.fromarray((np.clip(how(name), 0, 1) * 255).round().astype('uint8')).convert('RGBA').save(os.path.join(to, face, name + '.png'))
        print(face, flush=True)
