"""More faces with something else on each digit: python daily.py out-folder [face ...]

world_kitchen: a dish from another country each, on a cloth of that place. inventions: another thing of the twentieth century each, with the
digit on it or in it. at_work: another trade each. The scenes are drawn here; dishes, people and some things are Microsoft's Fluent Emoji (MIT).
Needs what outings.py needs.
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
from worlds import at, hoop, scene
from outings import clouds, emoji, round_tree
from tales import segments


# ---- Kitchens ----

def cloth(q, *more): return box(0, 0, W, H, q) + ''.join(more)
def gingham(a, b, s=34): return box(0, 0, W, H, a) + ''.join(box(x, 0, s / 2, H, b, 0, 'opacity=".5"') for x in np.arange(0, W, s)) + ''.join(box(0, y, W, s / 2, b, 0, 'opacity=".5"') for y in np.arange(0, H, s))
def plate(y=390, rx=104, ry=66, rim='4878b8'): return oval(135, y + 9, rx + 6, ry + 5, '000000', 'opacity=".25"') + oval(135, y, rx, ry, 'fbfaf4') + f'<ellipse cx="135" cy="{y}" rx="{rx * .90:.0f}" ry="{ry * .88:.0f}" fill="none" stroke="#{rim}" stroke-width="4"/>' + oval(135, y, rx * .74, ry * .72, 'f0eee4')
def dish(back, food, size, rim, font, ink, edge, y=390, over='', dy=-84, w=180, h=262):
    def draw(name): return done(paper(put(on(flat('ffffff'), back + plate(y, rim=rim) + emoji(food, 135, y - 4, size) + over), name, font, w, h, ink, 0, dy, edge, 8, .25), .03))
    return draw


zigzag = lambda y, q, w=7, s=18: line('M-10 %d ' % y + ''.join(f'l{s} {-s if k % 2 == 0 else s} ' for k in range(18)), q, w)
asanoha = ''.join(line(f'M{x} {y} L{x + 30 * math.cos(a):.0f} {y + 30 * math.sin(a):.0f}', 'fbf4e4', 1.6, 'opacity=".5"') for j, y in enumerate(range(0, 500, 52)) for x in range(-30 + (j % 2) * 30, 300, 60) for a in np.arange(0, 6.2, math.pi / 3))
italy = dish(gingham('fbf4ec', 'e04840'), 'Pizza', 132, '3c8c48', 'lobster', 'fffaf0', 'a82420', over=''.join(emoji(n, x, y, z) for n, x, y, z in (('Tomato', 28, 448, 52), ('Olive', 244, 446, 44))))
japan = dish(cloth('24487c', asanoha), 'Sushi', 124, 'c83c38', 'chango', 'fffaf0', '14284c', over=line('M16 300 L64 470 M34 296 L78 466', 'c88c4c', 6) + emoji('Teacup without handle', 238, 442, 54))
mexico = dish(cloth('f08030', *(zigzag(y, q) for y, q in ((30, 'e02c60'), (54, 'f8d030'), (78, '20a0a0'), (300, 'e02c60'), (324, 'f8d030'), (348, '20a0a0'), (466, 'e02c60'), (486, 'f8d030')))), 'Taco', 140, 'e06820', 'bevan', 'fffaf0', '7c2050', over=emoji('Hot pepper', 34, 440, 54) + emoji('Avocado', 238, 440, 52))
france = dish(cloth('f4ecdc', ''.join(box(x, 0, 11, H, '7898c0', 0, 'opacity=".45"') for x in range(6, 280, 33))), 'Croissant', 130, '2c4c8c', 'yesevaone', '2c4c8c', 'fffdf6', over=emoji('Hot beverage', 236, 440, 62) + emoji('Baguette bread', 34, 436, 74))
america = dish(cloth('c83038', ''.join(''.join(area(' '.join((('M' if k == 0 else 'L') + f'{x + (9 if k % 2 == 0 else 3.8) * math.sin(math.pi * k / 5):.1f} {y - (9 if k % 2 == 0 else 3.8) * math.cos(math.pi * k / 5):.1f}') for k in range(10)) + 'Z', 'fbf4ec', 'opacity=".5"') for x in range(18 + (y // 40 % 2) * 20, 280, 40)) for y in range(18, 480, 40))), 'Hamburger', 126, '2c4c8c', 'AlfaSlabOne', 'fffaf0', '24386c', over=emoji('French fries', 238, 436, 62))
vietnam = dish(cloth('3c8c78', ''.join(f'<path d="M{x} {y} a22 22 0 0 1 44 0" fill="none" stroke="#a8dcc8" stroke-width="2.4" opacity=".5"/>' + f'<path d="M{x + 9} {y} a13 13 0 0 1 26 0" fill="none" stroke="#a8dcc8" stroke-width="2.4" opacity=".5"/>' for j, y in enumerate(range(10, 500, 22)) for x in range(-22 * (j % 2) - 22, 280, 44))), 'Steaming bowl', 136, 'e8a030', 'chango', 'fffaf0', '1c4c40', over=line('M210 300 L250 470 M228 296 L264 460', '7c4824', 6) + emoji('Lemon', 32, 446, 46))
india = dish(cloth('a82868', ''.join(at(x, y, 1, ''.join(f'<ellipse cx="0" cy="-10" rx="4" ry="9" transform="rotate({k * 45})" fill="#f8c040" opacity=".6"/>' for k in range(8)) + oval(0, 0, 4, 4, 'f8e0a0')) for j, y in enumerate(range(24, 480, 48)) for x in range(20 + (j % 2) * 29, 290, 58))), 'Curry rice', 132, 'f0a828', 'shrikhand', 'fce8a0', '5c1040', over=emoji('Hot pepper', 34, 444, 48) + emoji('Flatbread', 236, 440, 62), h=250)
spain = dish(cloth('f0b030', ''.join(box((i + j) % 2 * 38 + i * 76, j * 38, 38, 38, 'e88828', 0, 'opacity=".6"') for i in range(5) for j in range(13))), 'Shallow pan of food', 150, 'c83c30', 'bangers', 'fffaf0', '8c2418', over=emoji('Lemon', 236, 446, 48) + emoji('Fried shrimp', 34, 442, 54))
bavaria = dish(cloth('f8f8fc', ''.join(area(f'M{x} {y} l22 34 l-22 34 l-22 -34z', '5898d8') for y in range(-34, 500, 68) for x in range(0, 300, 44))), 'Pretzel', 128, '3c70b0', 'sniglet', 'fffaf0', '24508c', over=at(238, 420, 1.0, box(-22, -34, 40, 62, 'f0a828', 5) + ''.join(line(f'M{x} -26 V22', 'fcd878', 5) for x in (-13, -2, 9)) + '<path d="M18 -22 h9 q9 0 9 11 v14 q0 11 -9 11 h-9" fill="none" stroke="#f0a828" stroke-width="7"/>' + ''.join(oval(x, -36, 11, 9, 'ffffff') for x in (-16, -2, 12))))
sweet = dish(cloth('f8c8d8', ''.join(at(r.uniform(0, W), r.uniform(0, H), 1, box(-7, -2, 14, 4, r.choice(('f05878', '58b8d8', 'f8d040', '78c868', 'ffffff')), 2), r.uniform(0, 180)) for r in [random.Random(4)] for _ in range(110))), 'Soft ice cream', 140, 'f078a0', 'chango', 'fffaf4', 'c83c70', over=emoji('Doughnut', 34, 442, 60) + emoji('Waffle', 236, 442, 60))
def eggs(name):
    s = box(0, 0, W, H, '3c4048') + ''.join(line(f'M0 {y} H270', '343840', 2) for y in range(20, 480, 40)) + line('M135 392 V500', '1c1c20', 30) + line('M135 420 V500', '8c4c2c', 24) + oval(135, 246, 128, 178, '14141a') + oval(135, 240, 126, 176, '2c2e36') + oval(135, 240, 112, 160, '1c1e24') + ''.join(area(smooth([(135 + (62 + 9 * math.sin(3 * t + k * 2)) * math.cos(t), y + (60 + 8 * math.sin(4 * t + k)) * math.sin(t)) for t in np.linspace(0, math.tau, 26, endpoint=False)]), 'fffdf6') for k, y in ((0, 174), (1, 306))); A = put(on(flat('3c4048'), s), name, 'archivoblack', 126, 184, 'f8b020', 0, 0, None, 6, .15); return done(paper(on(A, ''.join(oval(122, y, 9, 6, 'fff0b0') for y in (160, 292)) + ''.join(oval(135 + 100 * math.cos(a), 240 + 146 * math.sin(a), 3, 3, 'f8d880', 'opacity=".6"') for a in np.linspace(0.3, 6, 13))) if name == 'colon' else A, .03))


# ---- Inventions ----

def washer(name):
    s = box(0, 0, W, H, '88c0c0') + ''.join(box(x, y, 42, 42, '98cccc', 3) for x in range(-20, 280, 46) for y in range(-10, 400, 46)) + box(0, 440, W, 40, 'c8a078') + oval(135, 452, 130, 9, '000000', 'opacity=".25"') + box(12, 40, 246, 408, 'f8f8f4', 12) + box(12, 40, 246, 62, 'e4e6e6', 12) + box(28, 56, 76, 28, 'c8ccd0', 5) + oval(222, 71, 19, 19, 'b0b4b8') + line('M222 71 V56', '3c4048', 4) + box(128, 58, 58, 26, '20302c', 4) + ''.join(oval(140 + k * 17, 71, 4.6, 4.6, q) for k, q in enumerate(('58e080', 'f8c838', '3c4c48'))) + oval(135, 262, 112, 138, 'b0b6bc') + oval(135, 262, 102, 127, 'e8ecee') + oval(135, 262, 90, 113, '4c98c8') + '<path d="M46 268 Q72 244 100 268 T160 268 T224 262 V480 H40Z" fill="#8cd0f0" clip-path="url(#k)"/>' + ''.join(oval(x, y, z, z, 'ffffff', 'opacity=".55"') for x, y, z in ((74, 306, 11), (96, 338, 14), (188, 320, 12), (164, 350, 9), (62, 262, 7), (206, 276, 8), (128, 364, 10))); return done(paper(put(on(flat('88c0c0'), s, '<clipPath id="k"><ellipse cx="135" cy="262" rx="90" ry="113"/></clipPath>'), name, 'chango', 118, 172, 'fffaf0', 0, 22, 'e05848', 6, .25), .02))


def rocket(name):
    r = R(name, 'pad'); s = stars(r, 80, 380) + oval(222, 66, 30, 30, 'f4ecd0') + area('M83 330 L34 420 L52 430 L88 392Z M187 330 L236 420 L218 430 L182 392Z', 'd83830') + area('M135 6 Q196 80 196 210 V382 H74 V210 Q74 80 135 6Z', 'f4f4ee') + area('M150 24 Q196 90 196 210 V382 H160 Q176 190 150 24Z', 'd0d4d8') + area('M135 6 Q166 44 180 92 H90 Q104 44 135 6Z', 'd83830') + box(74, 372, 122, 14, '3c4458') + area('M92 386 H178 L188 410 H82Z', '5c6478') + ''.join(area(f'M{135 - w} 410 Q{135 - w * 1.1} {410 + h * .5} 135 {410 + h} Q{135 + w * 1.1} {410 + h * .5} {135 + w} 410Z', q) for w, h, q in ((44, 82, 'f07020'), (30, 62, 'f8b030'), (16, 40, 'fff4c0'))) + ''.join(oval(x, y, z, z * .8, 'e8e8ee', 'opacity=".85"') for x, y, z in ((20, 470, 34), (70, 480, 30), (200, 480, 32), (250, 468, 36))); return done(paper(put(scene(s, (0, '0c1444'), (1, '6c4c8c')), name, 'archivoblack', 92, 226, 'd83830', 0, -4, None, 6, 0), .03))


def wireless(name):
    s = box(0, 0, W, H, 'd8b880') + ''.join(area(f'M{x} {y} q12 -20 24 0 q-12 20 -24 0z', 'c8a468') for j, y in enumerate(range(20, 420, 34)) for x in range(-12 + (j % 2) * 22, 280, 44)) + box(0, 420, W, 60, '6c3c20') + box(0, 420, W, 6, '8c5430') + area('M18 424 V190 Q22 30 135 24 Q248 30 252 190 V424Z', '7c4020') + area('M30 416 V192 Q34 42 135 38 Q236 42 240 192 V416Z', 'a85c2c') + area('M46 300 V194 Q50 58 135 54 Q220 58 224 194 V300Z', 'e8cc98') + ''.join(line(f'M{x} 62 V298', 'd4b47c', 3) for x in range(54, 224, 10)) + line('M46 300 V194 Q50 58 135 54 Q220 58 224 194 V300Z', '5c2c14', 6) + area('M70 372 A65 52 0 0 1 200 372Z', 'fce8a8') + line('M70 372 A65 52 0 0 1 200 372Z', '5c2c14', 5) + ''.join(line(f'M{135 + 52 * math.cos(a):.0f} {370 + 40 * math.sin(a):.0f} L{135 + 60 * math.cos(a):.0f} {370 + 47 * math.sin(a):.0f}', '5c2c14', 2) for a in np.linspace(math.pi * 1.06, math.pi * 1.94, 13)) + line('M135 370 L164 332', 'c82c24', 3.4) + ''.join(oval(x, 384, 16, 16, '3c1c0c') + oval(x - 3, 380, 6, 6, '7c4c30') for x in (52, 218)); return done(paper(put(on(flat('d8b880'), s), name, 'limelight' if name not in '8' else 'AbrilFatface', 134, 196, '7c2818', 0, -58, 'fff4d8', 5, .15), .05))


def television(name):
    s = box(0, 0, W, H, '58a0a0') + ''.join(at(x, y, 1, ''.join(line(f'M0 0 L{14 * math.cos(a):.0f} {14 * math.sin(a):.0f}', 'a8d4cc', 2) for a in np.arange(0, 6.2, math.pi / 4))) for j, y in enumerate(range(24, 420, 62)) for x in range(20 + (j % 2) * 36, 280, 72)) + line('M124 60 L70 -10 M146 60 L204 -10', 'c8ccd0', 4) + line('M58 380 L36 470 M212 380 L234 470', '6c3c20', 11) + box(8, 54, 254, 336, 'a86030', 18) + box(18, 64, 234, 316, 'c87840', 12) + box(26, 74, 178, 296, '3c2820', 34) + box(34, 84, 162, 276, 'c8dce0', 44) + ''.join(box(34, y, 162, 3, 'a8c4cc', 0, 'opacity=".5"') for y in range(92, 356, 9)) + ''.join(oval(228, y, 15, 15, '3c2820') + oval(228, y, 11, 11, 'e8d8b8') + line(f'M228 {y} l6 -8', '3c2820', 3) for y in (110, 152)) + ''.join(line(f'M216 {y} H240', '7c4420', 3) for y in range(200, 360, 11)); A = put(on(flat('58a0a0'), s), name, 'archivoblack', 126, 206, '24303c', -20, -18, None, 6, 0); return done(paper(on(A, '<path d="M52 150 Q56 104 96 98" fill="none" stroke="#ffffff" stroke-width="9" stroke-linecap="round" opacity=".6"/>'), .03))


def motorcar(name):
    s = clouds((50, 60, .9), (222, 90, .7)) + ''.join(round_tree(x, 300, z, '58984c', '78b464') for x, z in ((14, 44), (256, 50))) + area('M0 330 H270 V480 H0Z', '6c6c74') + ''.join(box(x, 402, 40, 7, 'f4e8c0') for x in range(-10, 280, 70)) + at(135, 356, 1.0, oval(0, 74, 122, 12, '000000', 'opacity=".3"') + oval(-82, 58, 24, 28, '1c1c20') + oval(82, 58, 24, 28, '1c1c20') + area('M-112 44 Q-118 -10 -84 -22 Q-70 -98 0 -102 Q70 -98 84 -22 Q118 -10 112 44Z', '48a8a0') + area('M-66 -30 Q-56 -86 0 -88 Q56 -86 66 -30Z', 'd0ecec') + line('M0 -88 V-30', '48a8a0', 4) + area('M-54 -20 Q0 -36 54 -20 L64 50 H-64Z', '3c948c') + ''.join(oval(e * 84, 8, 19, 22, 'e4e8e8') + oval(e * 84, 8, 14, 17, 'fff8d0') for e in (-1, 1)) + box(-122, 40, 244, 15, 'e4e8e8', 7) + box(-34, 52, 68, 20, 'f8f8f4', 3)); return done(paper(put(scene(s, (0, '78c0e0'), (1, 'f4f0d8')), name, 'fredoka', 170, 226, 'e85c40', 0, -112, 'fffaf0', 7, .2), .03))


def robot(name):
    s = box(0, 0, W, H, 'f8c040') + ''.join(area(f'M135 200 L{135 + 500 * math.cos(a):.0f} {200 + 500 * math.sin(a):.0f} L{135 + 500 * math.cos(a + .16):.0f} {200 + 500 * math.sin(a + .16):.0f}Z', 'f8d470') for a in np.linspace(0, math.tau, 20, endpoint=False)) + line('M135 44 V14', '8c94a4', 6) + oval(135, 12, 9, 9, 'e84038') + box(66, 42, 138, 92, 'a8b4c4', 14) + box(66, 42, 138, 20, 'c4ced8', 10) + ''.join(oval(x, 84, 19, 19, '2c3444') + oval(x, 84, 12, 12, '58e0f0') + oval(x - 4, 80, 4, 4, 'ffffff') for x in (102, 168)) + box(104, 112, 62, 13, '2c3444', 4) + ''.join(line(f'M{x} 112 V125', 'a8b4c4', 3) for x in range(114, 166, 10)) + ''.join(oval(x, 88, 9, 15, 'e84038') for x in (62, 208)) + box(112, 134, 46, 18, '6c7888') + box(30, 150, 210, 232, '8c9cb0', 16) + box(46, 166, 178, 200, '2c3444', 8) + ''.join(oval(x, y, 5, 5, 'd8e0e8') for x in (40, 230) for y in (162, 370)) + ''.join(''.join(oval(x + e * k * 3, 190 + k * 22, 15, 12, ('6c7888', '94a4b4')[k % 2]) for k in range(7)) + at(x + e * 20, 350, 1, '<path d="M-15 -12 Q-18 22 -4 24 M15 -12 Q18 22 4 24" fill="none" stroke="#e84038" stroke-width="8" stroke-linecap="round"/>') for x, e in ((16, -1), (254, 1))) + ''.join(box(x, 382, 44, 56, '6c7888', 4) + area(f'M{x - 9} 462 Q{x - 9} 434 {x + 22} 434 Q{x + 53} 434 {x + 53} 462Z', 'e84038') for x in (62, 164)); return done(paper(put(on(flat('f8c040'), s), name, 'RussoOne', 126, 172, '58f0d0', 0, 26, None, 6, 0), .02))


def cassette(name):
    r = R(name, 'mix'); s = ''.join(area(f'M{x} {y} l30 0 l-15 26z', q) for x, y, q in ((r.uniform(-10, 260), r.uniform(0, 470), r.choice(('f8d030', '30c8c8', 'f05890', 'ffffff'))) for _ in range(24))) + at(135, 236, 1, box(-122, -166, 244, 340, '000000', 14, 'opacity=".25" transform="translate(6 9)"') + box(-122, -166, 244, 340, '2c2c3c', 14) + box(-106, -150, 212, 246, 'fbf4e4', 8) + box(-106, -150, 212, 30, 'f05870', 8) + box(-106, -128, 212, 8, 'f8a840') + box(-106, -120, 212, 8, 'f8d848') + ''.join(line(f'M-92 {y} H92', 'c8c0b0', 1.6) for y in (62, 78)) + area('M-78 174 L-64 116 H64 L78 174Z', '3c3c50') + ''.join(oval(x, 150, 7, 7, '14141c') for x in (-42, 42)) + ''.join(oval(x, y, 5, 5, '14141c') for x in (-110, 110) for y in (-154, 162)) + ''.join(oval(e * 60, 106 - 16, 24, 24, '14141c') + oval(e * 60, 106 - 16, 18, 18, 'f4f0e8') + ''.join(line(f'M{e * 60 + 9 * math.cos(a):.0f} {90 + 9 * math.sin(a):.0f} L{e * 60 + 16 * math.cos(a):.0f} {90 + 16 * math.sin(a):.0f}', '14141c', 4) for a in np.arange(0, 6.2, math.pi / 3)) for e in (-1, 1)) + box(-34, 78, 68, 24, '5c3820', 3)); return done(paper(put(scene(s, (0, '7c48c8'), (1, 'e85898')), name, 'chango', 140, 158, 'f05870', 0, -32, None, 6, 0), .03))


def dialphone(name):
    s = ''.join(oval(x, y, 16, 16, 'e8a838', 'opacity=".5"') for j, y in enumerate(range(16, 480, 46)) for x in range(16 + (j % 2) * 26, 290, 52)) + at(135, 262, 1.0, oval(0, 178, 118, 14, '000000', 'opacity=".25"') + area('M-116 172 Q-122 10 -66 -86 H66 Q122 10 116 172Z', 'd83c30') + area('M66 -86 Q122 10 116 172 H70 Q92 20 40 -86Z', 'a82820') + box(-74, -112, 148, 34, 'a82820', 9) + area('M-128 -122 Q-130 -182 -84 -186 H84 Q130 -182 128 -122 Q126 -96 100 -98 H72 Q66 -138 44 -142 H-44 Q-66 -138 -72 -98 H-100 Q-126 -96 -128 -122Z', 'e85040') + oval(0, 44, 92, 106, 'f4ece0') + ''.join(oval(78 * math.sin(a) * .92, 44 - 88 * math.cos(a), 12, 12, 'd83c30') for a in np.linspace(.6, 5.4, 10)) + oval(0, 44, 58, 68, 'fffaf0')); return done(paper(put(on(flat('f8c050'), s), name, 'archivoblack', 78, 112, '3c2820', 0, 66, None, 6, 0), .03))


def handheld(name):
    s = ''.join(line(f'M{x} -10 L{x - 160} 490', '4c50a0', 12) for x in range(0, 460, 38)) + box(24, 22, 222, 440, '000000', 18, 'opacity=".3" transform="translate(7 9)"') + area('M24 40 Q24 22 42 22 H228 Q246 22 246 40 V414 Q246 462 198 462 H42 Q24 462 24 444Z', 'd8d8d4') + area('M38 44 H232 V262 Q232 278 216 278 H38Z', '5c5c74') + box(58, 60, 154, 200, '98b058') + ''.join(line(f'M58 {y} H212', '8ca450', 1) for y in range(64, 260, 6)) + oval(48, 122, 4, 4, 'f04030') + area('M50 328 h20 v-20 h22 v20 h20 v22 h-20 v20 h-22 v-20 h-20z', '2c2c34') + oval(212, 328, 17, 17, 'b03070') + oval(174, 350, 17, 17, 'b03070') + ''.join(at(x, 412, 1, box(-15, -4, 30, 8, '8c8c94', 4), -26) for x in (100, 138)) + ''.join(line(f'M{x} 446 l9 -30', 'a8a8a4', 5) for x in (184, 198, 212, 226)); A = on(flat('3c4090'), s); from cinema import ROWS; g = ''.join(box(74 + i * 24.4, 74 + j * 24.6, 23.4, 23.6, '24401c') for j, row in enumerate(ROWS[name].split()) for i, c in enumerate(row) if c == '1'); return done(paper(on(A, g), .02))


def smartphone(name):
    s = oval(60, 80, 130, 130, 'f8a0c0', 'opacity=".6"') + oval(230, 400, 150, 150, '80c8f8', 'opacity=".6"') + box(38, 14, 194, 456, '000000', 34, 'opacity=".25" transform="translate(7 9)"') + box(38, 14, 194, 456, '1c1c24', 34) + box(47, 23, 176, 438, 'url(#p)', 26) + box(104, 31, 62, 15, '101018', 8) + ''.join(box(62 + i * 38, 374, 30, 30, q, 8) for i, q in enumerate(('f8c030', '58d078', 'f05868', '58a0f8'))) + box(100, 446, 70, 4.6, 'ffffff', 2, 'opacity=".8"') + ''.join(at(x, 389, 1, g) for x, g in ((77, oval(0, 0, 7, 7, 'ffffff')), (115, area('M-6 -7 L7 0 L-6 7Z', 'ffffff')), (153, area('M0 8 Q-12 -2 -7 -7 Q-3 -10 0 -4 Q3 -10 7 -7 Q12 -2 0 8Z', 'ffffff')), (191, line('M-6 -4 H6 M-6 1 H6 M-6 6 H2', 'ffffff', 2.4)))); return done(paper(put(on(flat('f4ecf8'), box(0, 0, W, H, 'f0e4f8') + s, fade('p', (0, '5c48d8'), (.5, 'c050c8'), (1, 'f88868'))), name, 'fredoka', 136, 232, 'ffffff', 0, -34, None, 6, .25), .01))


def lights(name):
    s = clouds((50, 60, .8), (226, 100, .7)) + ''.join(box(x, y, w, 480 - y, q) + ''.join(box(x + 7 + i * 14, y + 12 + j * 24, 7, 12, 'fce8a0') for i in range(int(w / 15)) for j in range(int((470 - y) / 24))) for x, w, y, q in ((-6, 60, 300, '8ca4b8'), (218, 60, 270, '8ca4b8'))) + box(120, 420, 30, 70, '3c4048') + box(56, 60, 158, 370, '24282c', 26) + box(56, 60, 158, 370, 'none', 26, 'stroke="#f0c030" stroke-width="7"').replace('fill="#none"', 'fill="none"'); A = scene(s, (0, '68b0d8'), (1, 'e8f0e0'))
    if name == 'colon':
        for y, q in ((174, 'ff3828'), (306, '38e068')): M = (X - 135) ** 2 + (Y - y) ** 2 < 53 ** 2; A = np.clip(A + gaussian_filter(M.astype(float), 11 * K)[..., None] * rgb(q) * .8, 0, 1); lay(A, M, q)
        return done(paper(on(A, ''.join(area(f'M76 {y - 20} Q80 {y - 66} 135 {y - 66} Q190 {y - 66} 194 {y - 20} Q180 {y - 50} 135 {y - 52} Q90 {y - 50} 76 {y - 20}Z', '101418') + oval(118, y - 22, 11, 8, 'ffffff', 'opacity=".6"') for y in (174, 306))), .02))
    return done(paper(put(A, name, 'archivoblack', 126, 270, '38e068', 0, 4, None, 6, 0), .02))


# ---- At work ----

def trade(who, size, things, back, *stops, font='chango', ink='fffaf0', edge='24386c', dy=-88, w=178, h=258, y=402):
    def draw(name): return done(paper(put(scene(back(name) + emoji(who, 135, y, size) + ''.join(emoji(*t) for t in things), *stops), name, font, w, h, ink, 0, dy // 3 if name == 'colon' else dy, edge, 8, .3), .03))
    return draw


def tiles(a, b, y0=0, s=30): return ''.join(box(x, y, s - 2, s - 2, a if (x // s + y // s) % 2 else b, 2) for x in range(0, W, s) for y in range(y0, H, s))
space = trade('Astronaut', 134, (('Satellite', 232, 300, 62, False, -10), ('Rocket', 36, 330, 58)), lambda n: stars(R(n, 'orbit'), 90) + oval(135, 560, 250, 150, '3c88d0') + oval(80, 470, 60, 22, '58b068') + oval(200, 462, 50, 16, '58b068'), (0, '080c2c'), (1, '3c3878'), font='RussoOne')
bakery = trade('Cook', 132, (('Bread', 36, 440, 66), ('Croissant', 236, 442, 62)), lambda n: tiles('f4e8d4', 'e8d8bc') + box(0, 420, W, 60, 'b87c48') + box(0, 420, W, 7, 'd8a068'), (0, 'f0dcc0'), (1, 'e8c898'), font='sniglet', ink='c86428', edge='fffaf0')
fire = trade('Firefighter', 130, (('Fire engine', 218, 430, 90, True), ('Fire extinguisher', 34, 430, 66)), lambda n: ''.join(area(f'M{x} 400 Q{x - 20} {330 - h} {x + 6} {260 - h} Q{x + 40} {320 - h} {x + 34} 400Z', q) for x, h, q in ((-6, 60, 'f07020'), (30, 30, 'f8a828'), (190, 40, 'f8a828'), (226, 70, 'f07020'), (90, 0, 'f8c840'), (150, 10, 'f8c840'))) + box(0, 396, W, 90, '4c4c58'), (0, '5c1c1c'), (1, 'f08838'), ink='f8d838', edge='7c1c18')
doctor = trade('Health worker', 132, (('Stethoscope', 36, 432, 66), ('Pill', 238, 438, 52)), lambda n: tiles('d8f0ec', 'c4e4e0') + at(222, 60, 1, box(-26, -26, 52, 52, 'ffffff', 8) + area('M-7 -18 h14 v11 h11 v14 h-11 v11 h-14 v-11 h-11 v-14 h11z', 'e04048')) + box(0, 424, W, 60, 'a8d0cc') + line('M0 300 H70 l12 -34 l16 70 l16 -92 l14 74 l10 -18 H270', '38a898', 4, 'opacity=".55"'), (0, 'd0ecec'), (1, 'a8d8d4'), font='fredoka', ink='2c8c84', edge='ffffff')
flyer = trade('Pilot', 132, (('Airplane', 226, 300, 74, False, 0), ('Helicopter', 42, 322, 62)), lambda n: clouds((40, 70, .9), (230, 120, .8), (50, 250, .7), (210, 230, .6)) + box(0, 400, W, 90, '6c7888') + ''.join(box(x, 440, 34, 8, 'f4f0e0') for x in range(-8, 280, 60)), (0, '3c98d8'), (1, 'e4f4f8'), font='racingsansone', edge='1c4c8c')
painter = trade('Artist', 132, (('Artist palette', 38, 434, 72), ('Paintbrush', 238, 432, 58)), lambda n: ''.join(area(smooth([(x + z * r.uniform(.6, 1.2) * math.cos(t), y + z * r.uniform(.6, 1.2) * math.sin(t)) for t in np.linspace(0, math.tau, 11, endpoint=False)]), q) for r in [R(n, 'splash')] for x, y, z, q in ((40, 60, 46, 'f05870'), (228, 90, 52, '38b0e0'), (30, 260, 40, 'f8c838'), (246, 280, 42, '58c078'), (140, 40, 30, 'a060d0'), (200, 420, 40, 'f88838'))) + box(0, 440, W, 40, 'c89868'), (0, 'fbf6ea'), (1, 'f4ead4'), font='shrikhand', ink='2c2c40', edge='ffffff')
farmer = trade('Farmer', 132, (('Tractor', 224, 420, 88), ('Pig', 38, 440, 58)), lambda n: clouds((50, 60, .8), (226, 70, .7)) + at(56, 330, 1, box(-40, -40, 80, 74, 'c03c30') + area('M-48 -38 L-30 -70 H30 L48 -38Z', '8c2820') + box(-16, -10, 32, 44, 'f4e8d8') + line('M-16 -10 L16 34 M16 -10 L-16 34', 'c03c30', 4)) + area('M0 360 Q135 340 270 360 V480 H0Z', '88b848') + ''.join(line(f'M{135 + k * 12} 366 L{135 + k * 46} 480', '6c9c38', 5) for k in range(-7, 8)), (0, '68b8e8'), (1, 'f4f0c8'), font='bevan', edge='3c6c28')
teacher = trade('Teacher', 134, (('Red apple', 34, 446, 46),), lambda n: box(0, 0, W, H, 'e8d8b8') + box(10, 14, 250, 330, '8c5c34', 5) + box(20, 24, 230, 310, '2c5c48') + ''.join(line(d, 'd8ecdc', 2.6, 'opacity=".5"') for d in ('M34 50 h40 M54 40 v20', 'M200 46 l24 30 h-48z', 'M34 300 q20 -30 40 0 t40 0', 'M204 300 h30 M204 312 h30')) + box(0, 420, W, 60, 'b07c48') + box(0, 420, W, 7, 'd0a068'), (0, 'e8d8b8'), (1, 'e8d8b8'), font='fredoka', ink='fbfbf0', edge=None, dy=-72)
science = trade('Scientist', 132, (('Microscope', 38, 430, 72), ('Alembic', 236, 434, 64)), lambda n: box(0, 0, W, H, '2c3c6c') + ''.join(line(f'M{x} 0 V480', '3c5088', 1.6) for x in range(0, 280, 27)) + ''.join(line(f'M0 {y} H270', '3c5088', 1.6) for y in range(0, 490, 27)) + ''.join(area(' '.join((('M' if k == 0 else 'L') + f'{x + 24 * math.cos(math.pi * k / 3):.0f} {y + 24 * math.sin(math.pi * k / 3):.0f}') for k in range(6)) + 'Z', '2c3c6c', 'stroke="#78a8e8" stroke-width="3"') for x, y in ((36, 60), (72, 81), (236, 262), (236, 304), (200, 283))) + box(0, 430, W, 50, 'd8dce4'), (0, '2c3c6c'), (1, '2c3c6c'), font='orbitron', ink='78f0c8', edge='182448', h=230)
builder = trade('Construction worker', 132, (('Hammer', 36, 436, 58), ('Wrench', 238, 436, 58)), lambda n: ''.join(box(i * 46 - 23 * (j % 2), j * 22, 43, 19, ('d88858', 'c87848', 'e09868')[(i * 3 + j * 5) % 3], 2) for i in range(8) for j in range(20)) + ''.join(area(f'M{x} 424 l28 0 l-22 24 h-28z', 'f8c830') for x in range(-20, 290, 56)) + box(0, 448, W, 40, '6c6c74'), (0, 'd88858'), (1, 'd88858'), font='SairaStencilOne', edge='5c3420')
music = trade('Singer', 132, (('Microphone', 36, 436, 62), ('Guitar', 236, 426, 72)), lambda n: ''.join(area(f'M135 -40 L{x} 420 h64z', q, 'opacity=".25"') for x, q in ((-30, 'f850a0'), (50, 'f8d040'), (130, '40d0f8'), (220, 'a060f8'))) + ''.join(oval(x, 20, 10, 10, 'fff4c0') for x in range(20, 270, 46)) + box(0, 420, W, 60, '2c1c3c') + oval(135, 432, 110, 14, '5c3c7c'), (0, '1c1030'), (1, '6c2c78'), font='chango', edge='3c1450', ink='f8d848')

FACES = {
    'world_kitchen': (italy, japan, mexico, france, america, vietnam, india, spain, bavaria, sweet, eggs, italy, france, eggs),
    'inventions': (washer, rocket, wireless, television, motorcar, robot, cassette, dialphone, handheld, smartphone, lights, washer, robot, lights),
    'at_work': (space, bakery, fire, doctor, flyer, painter, farmer, teacher, science, builder, music, bakery, painter, music),
}

if __name__ == '__main__':
    to, only = sys.argv[1], sys.argv[2:]
    for face, scenes in FACES.items():
        if only and face not in only: continue
        os.makedirs(os.path.join(to, face), exist_ok=True)
        for name, how in zip(NAMES, scenes): Image.fromarray((np.clip(how(name), 0, 1) * 255).round().astype('uint8')).convert('RGBA').save(os.path.join(to, face, name + '.png'))
        print(face, flush=True)
