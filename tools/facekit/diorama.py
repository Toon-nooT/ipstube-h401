"""The drawings of the live face diorama: python diorama.py ../../firmware/web/src/diorama.bin.gz ../../firmware/src/LiveDioramaArt.h [preview.png]

A town of a model railway, where people change the numbers. From left to right: a block of flats, whose lit windows are the digit, as that one only goes
from 0 to 2; a café with a chalkboard; an advertising column, that has the colon if there is one; a billboard; a crane; a station.
Of each there's a picture without a digit, colours for the day and for the night, and everything that moves, in the place where it is when it doesn't.
LiveDioramaScene.cpp has what they do. FACEKIT_FONTS is the folder with fonts. Needs what films.py needs.
"""
import gzip
import math
import random
import struct
import sys
import numpy as np
from PIL import Image

from films import GLYPHS, half, runs, small, W, H, K
from paintings import rgb
from lettering import flat, mask, shift
from cinema import ROWS, area, box, edt, fade, glow, layer, line, on, oval
from worlds import at

NIGHT = rgb('101c44')
def dusk(q, much=.42): return q * (1 - much) + NIGHT * much


# ---- What it's all built with ----

def person(x, y, z, coat, legs='2c3448', hair='4c3020', arm='M0 -26 L12 -14', skin='f0c098', hat=None, e=1, step=0):
    """One of the people of a model railway, 46 high"""
    g = line(f'M-4 {min(step, 0)} V-17 M4 {-max(step, 0)} V-17', legs, 6.4) + area('M-8.5 -15 Q-10 -33 0 -34 Q10 -33 8.5 -15Z', coat) + line(arm, coat, 5.4) + oval(0, -40, 6, 6.8, skin) + area('M-6.6 -41 Q-7 -48.5 0 -48.6 Q7 -48.5 6.6 -41 Q3 -45 -6.6 -41Z', hair) + (area('M-9 -43 H9 V-45 H6 Q6 -52 0 -52 Q-6 -52 -6 -45 H-9Z', hat) if hat else '')
    return at(x, y, z, oval(0, 1, 12, 3, '000000', 'opacity=".25"') + g, 0, e)
def tuft(x, y, z=1, q='58a048'): return ''.join(oval(x + a * z, y + b * z, c * z, c * z, q) for a, b, c in ((-9, 0, 9), (0, -7, 11), (9, 0, 9)))
def tree(x, y, z=1): return box(x - 3 * z, y - 34 * z, 6 * z, 34 * z, '6c4428') + ''.join(oval(x + a * z, y + b * z, c * z, c * z, q) for a, b, c, q in ((-12, -44, 17, '3c8040'), (12, -46, 17, '3c8040'), (0, -60, 19, '48944c'), (-5, -64, 9, '68b060')))
def lamp(x, night): return (oval(x, 292, 50, 50, 'url(#g)') if night else '') + box(x - 2.4, 300, 4.8, 116, '2c3440') + box(x - 7, 408, 14, 7, '2c3440', 2) + area(f'M{x - 9} 300 L{x - 6} 280 H{x + 6} L{x + 9} 300Z', 'fff0b0' if night else 'dce4e4') + area(f'M{x - 10} 280 L{x} 270 L{x + 10} 280Z', '2c3440')
G = glow('g', (0, 'ffe090c0'), (1, 'ffd06000'))


class Place:
    """By day and by night: what hangs behind, and what stands in front of that. Then what moves, and colours it needs besides"""
    def __init__(s, d): s.d, s.front, s.things, s.tones, s.letters, s.rails = d, [None, None], [], [], None, None
    def back(s, night):
        sky = (('58b0e0', 'e8f4e8'), ('101c44', '4c5c90'))[night]; d = s.d
        hills = area(f'M0 {330 + 10 * math.sin(d)} Q80 {290 + 12 * math.cos(d * 2)} 150 322 T270 {330 + 10 * math.sin(d + 1)} V430 H0Z', ('a8cc88', '2c4058')[night])
        return on(flat(sky[0]), box(0, 0, W, H, 'url(#s)') + hills + (s.rails(night) if s.rails else ''), fade('s', (0, sky[0]), (.75, sky[1])))
    def stand(s, how, defs=''):
        """how(night) is what stands there, on the pavement and the wooden base that all of it is on"""
        for night in (0, 1):
            ground = box(0, 412, W, 24, ('b8b4ac', '5c5c70')[night]) + ''.join(line(f'M{x} 412 l-8 24', ('9c988c', '4c4c60')[night], 1.6) for x in range(6, 290, 24)) + box(0, 434, W, 5, ('8c887c', '404054')[night])
            base = box(0, 438, W, 42, ('7c4c2c', '4c3028')[night]) + box(0, 438, W, 6, ('a86c40', '6c4838')[night]) + line('M0 456 Q70 452 140 457 T270 455 M0 468 Q90 464 180 469 T270 466', ('64391e', '3c241c')[night], 2) + box(0, 476, W, 4, ('4c2c18', '28181c')[night])
            s.front[night] = layer(ground + base + how(night), defs + G)
        return s
    def thing(s, name, frames, defs='', lit=False):
        """Drawn where it is on the picture. What's lit stays as light at night."""
        s.things.append((name, [layer(f, defs) for f in (frames if isinstance(frames, list) else [frames])], lit)); return s
    def tone(s, *q):
        """Colours that the program knows, as the first ones: by day, and by night if that isn't just a darker one"""
        s.tones = [np.concatenate([rgb(v[0]), rgb(v[1])] if isinstance(v, tuple) else [rgb(v), dusk(rgb(v), .3)]) for v in q]; return s
    def hang(s):
        """Clouds and stars, on threads"""
        r = random.Random(s.d + 3); puff = ((-24, 5, 20), (0, -4, 26), (25, 5, 20))
        for k, (x, y, z) in enumerate(((r.uniform(40, 110), r.uniform(30, 60), .9), (r.uniform(170, 232), r.uniform(40, 86), .7))): s.thing(f'CLOUD_{k}', ''.join(oval(x + a * z, y + b * z + 3, c * z, c * .62 * z, 'b8ccd8') for a, b, c in puff) + ''.join(oval(x + a * z, y + b * z, c * z, c * .62 * z, 'ffffff') for a, b, c in puff), lit=True)
        for k in range(3): x, y = r.uniform(16 + k * 80, 84 + k * 80), r.uniform(16, 110); s.thing(f'STAR_{k}', area(' '.join((('M' if n == 0 else 'L') + f'{x + (8 if n % 2 == 0 else 3.4) * math.sin(math.pi * n / 5):.1f} {y - (8 if n % 2 == 0 else 3.4) * math.cos(math.pi * n / 5):.1f}') for n in range(10)) + 'Z', 'f8e8a0'), lit=True)
        return s
    def mouse(s):
        """It lives under the table, and runs along the edge"""
        def m(a, b): return at(135, 474, 1.25, line(f'M-20 -5 Q-34 {-14 + a} -44 {-6 - a}', 'd89890', 2.2) + line(f'M-10 -3 l{-4 + b} 5 M8 -3 l{4 - b} 5', 'b88078', 2.6) + area('M-22 -2 Q-22 -17 -4 -17 Q10 -17 22 -5 Q23 -1 18 -1 H-20Z', 'a8a098') + oval(6, -17, 5.6, 6, '8c847c') + oval(6, -16.4, 3.4, 3.8, 'd8a098') + oval(14, -9, 1.7, 1.9, '141418') + oval(22, -4.4, 1.8, 1.6, 'd87c78'))
        return s.thing('MOUSE', [m(0, 0), m(5, 6)])


# ---- The places ----

PANE = 28, 42, 30, 38          # The windows of the flats: where the first is, and how far apart they are
def flats():
    x0, y0, w, h = PANE; p = Place(0)
    def house(night):
        s = box(18, 30, 234, 384, ('8c98ac', '4c5878')[night]) + ''.join(box(18, y, 234, 1.4, '000000', 0, 'opacity=".08"') for y in range(38, 410, 10)) + box(10, 24, 250, 9, ('dce0e4', '78849c')[night]) + box(196, 2, 20, 24, '6c7888') + line('M60 24 V-4 M50 4 H70 M53 12 H67', '3c4450', 2.4)
        for j in range(9):
            for i in range(7):
                x, y = x0 + i * w, y0 + j * h; s += box(x, y, 24, 28, ('f0f0ec', '8490a8')[night], 1) + box(x + 2, y + 2, 20, 24, ('50687c', '1c2844')[night]) + area(f'M{x + 3} {y + 25} L{x + 14} {y + 3} h6 L{x + 9} {y + 25}Z', 'ffffff', f'opacity="{(.10, .05)[night]}"') + line(f'M{x + 12} {y + 2} V{y + 26}', ('f0f0ec', '8490a8')[night], 1.6) + box(x - 1, y + 27, 26, 3, ('c8ccd0', '6c7890')[night])
        return s + box(112, 384, 46, 30, '3c4450') + box(117, 388, 17, 26, 'f8d888') + box(136, 388, 17, 26, 'f8d888') + area('M104 384 H166 L158 374 H112Z', ('c84038', '8c3040')[night]) + tuft(30, 412, q=('58a048', '305848')[night]) + tuft(236, 412, q=('58a048', '305848')[night])
    p.stand(house); x, y = x0, y0; cross = line(f'M{x + 12} {y + 2} V{y + 26}', 'f0e4c0', 1.6); room = box(x + 2, y + 2, 20, 24, 'ffd860') + box(x + 2, y + 19, 20, 7, 'f0bc48')
    def who(q, dx, arm='M0 -26 L12 -14', e=1): return at(x + 8 + dx, y + 29, .46, person(0, 0, 1, q, '2c3448', arm=arm, e=e))
    inside = ('', box(x + 3, y + 15, 9, 11, '48985c', 3) + box(x + 5, y + 22, 5, 4, 'c86c38'), area(f'M{x + 2} {y + 2} h7 q-1 14 -6 24 h-1z M{x + 22} {y + 2} h-7 q1 14 6 24 h1z', 'e07858'), line(f'M{x + 17} {y + 2} v6', '5c4030', 1.4) + oval(x + 17, y + 10, 3.8, 3, 'e84c38'))
    # From here on in pairs: somebody does something
    inside += (who('d84848', 0), who('d84848', 6, e=-1), who('3c78b8', 1, 'M0 -26 L12 -42'), who('3c78b8', 5), box(x + 13, y + 14, 8, 7, '2c3448', 1) + box(x + 14, y + 15, 6, 5, '68b8e8') + who('48a068', -1), box(x + 13, y + 14, 8, 7, '2c3448', 1) + box(x + 14, y + 15, 6, 5, 'e8f0f8') + who('48a068', -1))
    clip = lambda s: f'<svg x="{x + 2}" y="{y + 2}" width="20" height="24" viewBox="{x + 2} {y + 2} 20 24">{s}</svg>'
    p.thing('PANES', [clip(room + s + cross) for s in inside], lit=True)
    p.thing('WALKER', [person(82, 424, 1.1, '48a068', '3c3c5c', '2c2020', f'M0 -26 L{10 + k} -14', step=k * 2) + at(95 + k, 416, 1, box(-7, -14, 14, 12, 'a86c34', 2) + line('M-5 -14 q5 -8 10 0', 'a86c34', 2)) for k in (0, 1.6, 0, -1.6)]); return p


def cafe():
    p = Place(1).tone(('f4f4ec', 'dcdcdc'), ('243c34', '1c2c2c'))
    def house(night):
        glass = ('a8d0dc', 'ffd878')[night]; s = box(12, 84, 246, 330, ('d87c50', '8c4c40')[night]) + ''.join(box(12, y, 246, 1.6, '000000', 0, 'opacity=".10"') for y in range(96, 410, 12)) + area('M4 86 H266 L250 62 H20Z', '5c4854') + box(4, 82, 262, 7, ('f4e8d0', 'a89c98')[night])
        s += box(40, 98, 190, 212, ('6c3c20', '4c2c20')[night], 5) + box(48, 106, 174, 196, ('243c34', '1c2c2c')[night], 2) + box(40, 306, 190, 8, ('8c5430', '5c3c30')[night], 2) + box(22, 330, 96, 84, ('f4e8d0', 'b8a898')[night]) + box(28, 336, 84, 72, glass) + line('M70 336 V408', ('f4e8d0', 'b8a898')[night], 4) + box(154, 326, 52, 88, ('3c6c5c', '284c48')[night], 2) + box(160, 332, 40, 46, glass) + oval(196, 384, 3, 3, 'f8d058')
        return s + ''.join(area(f'M{8 + k * 23} 314 h23 v14 q-11.5 12 -23 0z', (('d83c40', 'fbf4e4'), ('942c40', 'b4a8a4'))[night][k % 2]) for k in range(11))
    p.stand(house); p.thing('CAFE_LADDER', line('M46 416 V150 M66 416 V150', 'c8a060', 4.6) + ''.join(line(f'M46 {402 - k * 22} H66', 'c8a060', 3.8) for k in range(12)))
    # His hand, with the chalk or the sponge, is at 88, 204
    p.thing('WAITER', [person(58, 262, 1.25, 'fbfbf4', '1c1c28', '2c1c18', 'M2 -28 L' + d) + s for d, s in (('20 -42', line('M83 206 L91 200', 'ffffff', 4)), ('20 -46', line('M83 202 L91 196', 'ffffff', 4)), ('20 -42', area('M80 212 l14 -5 l5 10 l-14 6z', 'f0c850')))])
    def table(x): return oval(x, 392, 21, 4.4, 'fbf4e4') + line(f'M{x} 394 V416 M{x - 9} 418 H{x + 9}', '3c4450', 3.4) + box(x - 5, 382, 9, 8, 'ffffff', 2)
    def guests(k): return table(142) + table(222) + person(118, 420, 1, '3868a8', hair='8c5c28', arm=('M0 -24 L14 -20', 'M0 -24 L12 -36')[k == 1]) + person(246, 420, 1, 'c84878', '5c3048', 'e0b050', ('M0 -24 L14 -20', 'M0 -24 L12 -38')[k == 2], e=-1) + person(190, 420, 1.05, 'f0b038', '3c4c78', '2c2020', ('M0 -26 L-10 -12', 'M0 -26 L-13 -34')[k == 1])
    p.thing('GUESTS', [guests(k) for k in (0, 1, 2)]); return p


def column():
    p = Place(2).tone('e04c38', '2c74b0', '3c9058', 'fff6e0', 'f0e4c0', '14100c')
    def tower(night): return tree(246, 414) + lamp(24, night) + oval(135, 414, 92, 11, '000000', 'opacity=".25"') + area('M52 118 V404 Q135 424 218 404 V118Z', ('fbf4dc', 'a8a098')[night]) + area('M44 106 Q135 126 226 106 V124 Q135 146 44 124Z', ('2c6c54', '1c4848')[night]) + area('M52 106 Q60 60 135 48 Q210 60 218 106 Q135 124 52 106Z', ('3c8468', '285c58')[night]) + oval(135, 42, 8, 9, ('f0c050', 'b89048')[night]) + area('M48 386 Q135 406 222 386 V408 Q135 430 48 408Z', ('2c6c54', '1c4848')[night])
    p.stand(tower)
    # Two more posters are on it, that only pass by: a circus and coffee. Flat, and as wide as those with a digit.
    ray = ''.join(area(f'M135 250 L{135 + 200 * math.cos(a):.0f} {250 + 200 * math.sin(a):.0f} L{135 + 200 * math.cos(a + .2):.0f} {250 + 200 * math.sin(a + .2):.0f}Z', 'f8d050') for a in np.arange(0, 6.2, .4)); clip = lambda s: f'<svg x="78" y="146" width="114" height="232" viewBox="78 146 114 232">{s}</svg>'
    circus = box(78, 146, 114, 232, 'e88828') + ray + area('M89 322 L135 222 L181 322Z', 'd83838') + ''.join(area(f'M135 222 L{89 + k * 9.2:.0f} 322 h9.2z', 'fff6e0') for k in range(0, 10, 2)) + box(95, 318, 80, 36, 'fff6e0') + area('M121 354 q0 -28 14 -28 q14 0 14 28z', '5c2030') + line('M135 222 V196', '5c4030', 3) + area('M135 196 l24 8 l-24 8z', '2c74b0')
    coffee = box(78, 146, 114, 232, '3c2820') + oval(135, 330, 46, 8, 'f0e4c0') + area('M103 262 H163 Q162 324 133 324 Q104 324 103 262Z', 'fbf4e4') + line('M162 274 q20 -2 16 18 q-4 14 -20 14', 'fbf4e4', 6) + oval(133, 262, 30, 6, '6c3c20') + ''.join(line(f'M{x} 246 q-12 -16 0 -30 t0 -30', 'd8c0a8', 5) for x in (118, 135, 152))
    p.thing('POSTERS', [clip(circus), clip(coffee)])
    p.thing('READER', [person(40, 424, 1.3, 'c84038', '3c4468', '5c4030', f'M2 -28 L{20 + k} {-32 - k * 3}', hat='2c3440') + line(f'M{66 + k} {380 - k * 4} H{80 + k}', '5c3820', 6) for k in (0, 2)])
    p.thing('FAMILY', [person(212, 424, 1.1, '4888b0', '2c3448', 'c89048', 'M0 -26 L-12 -20') + at(238, 424, .7, person(0, 0, 1, 'f0a030', '4c5c8c', '4c3020', d)) for d in ('M0 -26 L-12 -36', 'M0 -26 L-14 -44')])
    p.letters = plain('archivoblack', 98, 168, 0, 24); return p


def billboard():
    # Four posters, each with its paper and its ink, then the light and the dark side of paper that isn't up yet
    p = Place(3).tone(('f8c838', 'e0b030'), ('d83038', 'b82838'), ('3478b8', '2c6498'), ('fff4dc', 'e8dcc0'), ('f4ecd8', 'd8d0c0'), ('242c48', '1c2440'), ('3c8c6c', '307058'), ('fbe060', 'e0c850'), ('fff8e4', 'f0e4c8'), ('c8b888', 'a89870'))
    def board(night): return tree(20, 414, 1.1) + line('M62 414 V280 M208 414 V280', ('5c5c64', '383c4c')[night], 9) + line('M62 340 L100 290 M208 340 L170 290', ('5c5c64', '383c4c')[night], 5) + box(20, 66, 230, 226, '3c4450', 4) + box(14, 290, 242, 8, ('6c7078', '484c5c')[night], 2) + ''.join(box(x - 4, 52, 8, 16, '3c4450') + area(f'M{x - 12} 52 h24 l-5 -10 h-14z', ('6c7078', '9c9484')[night]) + (area(f'M{x - 10} 53 h20 l5 9 h-30z', 'fff0b0') if night else '') for x in (66, 135, 204))
    p.stand(board)
    p.thing('CAR', at(74, 412, 1, oval(0, 12, 58, 5, '000000', 'opacity=".25"') + area('M-54 4 V-10 Q-52 -18 -36 -20 L-20 -38 H20 L36 -20 Q52 -18 54 -6 V4Z', 'e05848') + area('M-30 -21 L-17 -34 H-2 V-21Z M3 -34 H18 L30 -21 H3Z', 'c8e4ec') + ''.join(oval(x, 5, 10, 10, '20242c') + oval(x, 5, 4.4, 4.4, 'c8ccd4') for x in (-30, 30))))
    p.thing('LADDER', line('M212 416 V90 M232 416 V90', 'd8b070', 4.6) + ''.join(line(f'M212 {402 - k * 22} H232', 'd8b070', 3.8) for k in range(14)))
    def paster(up): return person(222, 262, 1.3, '3c70b8', '3c70b8', '4c3020', ('M-2 -28 L-22 -20', 'M-2 -28 L-22 -44')[up], hat='f4f4f0') + (line('M196 206 L188 184', '8c5c30', 4) + box(176, 174, 22, 11, 'f4e4c0', 2) if up else line('M196 236 L184 224', '8c5c30', 4) + box(172, 216, 20, 11, 'f4e4c0', 2))
    p.thing('PASTER', [paster(0), paster(1)]); p.thing('DOG', [person(150, 424, 1, 'a85cb0', '3c3c5c', 'e8c060', 'M0 -26 L12 -30') + at(172, 422, 1, line('M-6 0 V-8 M6 0 V-8', '8c5c34', 3) + oval(0, -10, 10, 5, 'a87040') + oval(10, -15, 5, 4.4, 'a87040') + line(f'M-10 -12 l{-6 + k} -7', 'a87040', 2.6)) for k in (0, 5)])
    p.letters = plain('chango', 158, 176, 0, -61); return p


def crane():
    p = Place(4).tone(('f4c060', 'c89850'), ('dca048', 'b48440'), ('b87434', '906034'), ('a4642c', '7c5030'), ('fcdc94', 'dcb470'))
    def yard(night):
        q = ('f0b020', 'b48428')[night]; s = box(6, 334, 110, 80, ('c8a888', '7c6c70')[night]) + ''.join(box(x, y, 22, 24, ('6c5c50', '3c3440')[night]) for x in (14, 47, 80) for y in (346, 380)) + line('M4 414 V300 M118 414 V300 M4 330 H118 M4 366 H118', ('8c94a0', '5c6478')[night], 3) + ''.join(line(f'M{x} 330 V312', ('c86c38', '844838')[night], 4) for x in range(14, 112, 14))
        return s + line('M232 414 V22 M254 414 V22', q, 5) + ''.join(line(f'M232 {y} L254 {y - 22} M232 {y - 22} L254 {y}', q, 2.4) for y in range(414, 30, -22)) + line('M-5 34 H275 M-5 18 L243 6 L275 16', q, 5) + ''.join(line(f'M{x} 34 L{x + 11} 20 L{x + 22} 34', q, 2.2) for x in range(-8, 232, 22)) + box(222, 36, 40, 30, ('e04c30', 'a03838')[night], 4) + box(227, 41, 18, 16, ('c8e4ec', 'ffe090')[night], 2)
    p.stand(yard); p.thing('HOOK', line('M122 36 V66', '2c3440', 3) + box(110, 30, 24, 9, '3c4450', 2) + line('M122 66 L74 112 M122 66 L170 112', '2c3440', 2.4) + oval(122, 66, 5, 6, '3c4450'))
    def workers(k): return person(150, 424, 1.3, 'f08020', '2c4878', '4c3020', ('M0 -28 L-8 -48', 'M0 -28 L-16 -42')[k], hat='f8d020') + person(202, 424, 1.3, 'f08020', '2c4878', '4c3020', ('M0 -28 L-14 -44', 'M0 -28 L-6 -50')[k], hat='f8d020') + area('M170 424 l8 -20 l8 20z', 'f07028') + line('M173.4 415 H182.6', 'ffffff', 3)
    p.thing('WORKERS', [workers(0), workers(1)]); p.thing('FOREMAN', [person(60, 330, 1, 'f8f0d8', '5c4c3c', '2c2020', d, hat='f8d020') for d in ('M0 -26 L14 -18', 'M0 -26 L16 -34')])
    def wood(name):
        """Sawn from a thick board: which of its colours each pixel has"""
        M = shift(half(name, 'AlfaSlabOne', 150, 186) if len(name) == 2 else mask(name, 'AlfaSlabOne', 150, 186), -13, -40); S = np.zeros_like(M)
        for k in range(1, 9 * K, 2): S |= np.roll(np.roll(M, k, 0), k, 1)
        many = lambda a: a.reshape(240, 2 * K, 135, 2 * K).mean((1, 3)); m, a = many(M.astype(float)), many((S | M).astype(float)); D = many(edt(M) / K); x, y = np.meshgrid(np.arange(135), np.arange(240)); lit = many(np.roll(M, (3 * K, 3 * K), (0, 1)).astype(float))
        c = np.where(a > .06, 7 + np.clip((a * 8).round(), 1, 8), 0).astype(int); c = np.where(a > .94, 26, c); c = np.where(m > .5, np.where(np.sin(y * 1.8 + 3 * np.sin(x * .1)) > .9, 25, 24), c); c = np.where((m > .5) & (D < 1.6), 25, c); return np.where((m > .5) & (lit < .6), 28, c)
    p.letters = wood; return p


def station():
    p = Place(5).tone(('343a44', '282c38'), ('2c323c', '20242e'), ('fbf4e0', 'f4e8c0'), ('14181e', '0c1014'), ('444c58', '343a48'))
    def hall(night):
        q = ('4c7464', '304c4c')[night]; bulb = ''.join(oval(x, 128, 60, 60, 'url(#g)') for x in (26, 244)) if night else ''
        return area('M-10 84 L135 30 L280 84 V100 H-10Z', q) + ''.join(line(f'M{x} 100 l0 9 q9 9 18 0 v-9', ('f4e8d0', '9c948c')[night], 3) for x in range(-4, 270, 18)) + box(20, 100, 12, 314, q) + box(238, 100, 12, 314, q) + line('M32 150 Q52 104 84 100 M238 150 Q218 104 186 100', q, 6) + line('M70 100 V120 M200 100 V120', '2c3038', 5) + box(44, 118, 182, 188, '20242c', 7) + box(54, 128, 162, 168, '2c3038', 4) + box(0, 404, W, 34, ('c8c0b0', '6c6870')[night]) + box(0, 404, W, 5, ('f0c838', 'b09838')[night]) + bulb + ''.join(oval(x, 128, 8, 8, ('e8e8e0', 'fff4c0')[night]) for x in (26, 244))
    p.stand(hall); p.rails = lambda night: line('M0 402 H270', ('6c6460', '383848')[night], 5)
    wheels = lambda xs: ''.join(oval(x, 392, 11, 11, '2c3038') + oval(x, 392, 4.4, 4.4, 'a8acb4') for x in xs)
    # Both are as long as a carriage and what's between it and the next
    p.thing('CARRIAGE', box(2, 306, 252, 80, 'c83c30', 6) + box(2, 306, 252, 8, 'f4e8d0', 3) + ''.join(box(x, 322, 32, 32, 'ffe098', 4) for x in range(12, 240, 44)) + box(2, 364, 252, 5, 'f4e8d0') + wheels((30, 62, 194, 226)) + box(254, 372, 12, 6, '2c3038'), lit=True)
    p.thing('ENGINE', area('M20 386 V340 Q22 306 76 304 H250 V386Z', 'c83c30') + area('M40 340 Q46 318 78 316 H92 V340Z', 'ffe098') + area('M20 352 H250 V360 H20Z', 'f4e8d0') + ''.join(box(x, 318, 26, 20, 'ffe098', 3) for x in (112, 150, 188)) + oval(25, 372, 6, 6, 'fff8d0') + wheels((52, 88, 190, 226)) + box(250, 372, 16, 6, '2c3038'), lit=True)
    p.thing('GUARD', [person(214, 432, 1.25, '2c3c5c', '1c2434', 'c8c4bc', a, hat='c83c30') + oval(x, y, 5.4, 5.4, '48c060') for a, x, y in (('M0 -28 L12 -12', 230, 414), ('M0 -28 L12 -46', 230, 372))])
    p.thing('TRAVELLERS', [person(54, 432, 1.25, '5c4c8c', '2c2c44', '8c5c34', 'M0 -26 L-13 -8') + box(26, 412, 18, 18, 'a8703c', 3) + person(150, 432, 1.1, 'e8a0b0', 'a84868', 'e0b050', d) for d in ('M0 -26 L12 -14', 'M0 -26 L12 -40')])
    p.letters = plain('archivoblack', 104, 142, 0, -28); return p


def plain(font, w, h, dx, dy):
    """One colour on whatever there is"""
    def codes(name): M = shift(half(name, font, w, h) if len(name) == 2 else mask(name, font, w, h), dx, dy); m = (M.reshape(240, 2 * K, 135, 2 * K).mean((1, 3)) * 8).round().astype(int); return np.where(m > 0, 15 + m, 0)
    return codes


PLACES = [flats, cafe, column, billboard, crane, station]


# ---- Together ----

def spread(V, n, rounds=14):
    """n colours for what's in V, each of them for the day and the night at once: k-means"""
    r = np.random.default_rng(1); V = V[r.choice(len(V), min(len(V), 24000), False)]; C = [V[0]]; d = ((V - C[0]) ** 2).sum(1)
    for _ in range(n - 1): q = d ** .6; C.append(V[r.choice(len(V), p=q / q.sum())]); d = np.minimum(d, ((V - C[-1]) ** 2).sum(1))
    C = np.array(C)
    for _ in range(rounds): k = ((V[:, None] - C[None]) ** 2).sum(-1).argmin(1); s = np.zeros_like(C); np.add.at(s, k, V); m = np.bincount(k, minlength=n); C = np.where(m[:, None] > 0, s / np.maximum(m, 1)[:, None], C)
    return C
def nearest(V, C): f = V.reshape(-1, 6); return np.concatenate([((f[i:i + 8000, None] - C[None]) ** 2).sum(-1).argmin(1) for i in range(0, len(f), 8000)]).astype('u1').reshape(V.shape[:-1])


def main():
    out, header = sys.argv[1:3]; blob, names, things, places, letters, pals, see = bytearray(), [], [], [], [], [], []
    def add(b):
        while len(blob) % 4: blob.append(0)
        blob.extend(b); return len(blob) - len(b)
    for d, how in enumerate(PLACES):
        p = how(); p.hang(); p.mouse(); B = [small(np.concatenate([p.back(n), np.ones((H * K, W * K, 1))], 2))[..., :3] for n in (0, 1)]; F = [small(f) for f in p.front]; S = []
        I = np.concatenate([B[n] * (1 - F[n][..., 3:]) + F[n][..., :3] * F[n][..., 3:] for n in (0, 1)], 2)
        for name, frames, lit in p.things:
            f = [small(g) for g in frames]; a = np.max([g[..., 3] for g in f], 0) > .04; y, x = np.nonzero(a.any(1))[0], np.nonzero(a.any(0))[0]; f = [g[y[0]:y[-1] + 1, x[0]:x[-1] + 1] for g in f]
            S.append((name, x[0], y[0], [np.concatenate([g[..., :3], g[..., :3] if lit else dusk(g[..., :3]), g[..., 3:]], 2) for g in f]))
        t = np.array(p.tones).reshape(-1, 6); V = np.concatenate([I.reshape(-1, 6)] + [g[g[..., 6] > .4][:, :6] for *_, f in S for g in f[:4]] * 3); pal = np.concatenate([t, spread(V, 128 - len(t))]); pals.append(pal)
        J, P = I.copy(), np.zeros((240, 135), 'u1')
        for y in range(240):
            for x in range(135):
                v = J[y, x]; k = int(((pal - v) ** 2).sum(1).argmin()); P[y, x] = k; e = (v - pal[k]).clip(-.05, .05) * .8
                if x < 134: J[y, x + 1] += e * 7 / 16
                if y < 239:
                    J[y + 1, x] += e * 5 / 16
                    if x: J[y + 1, x - 1] += e * 3 / 16
                    if x < 134: J[y + 1, x + 1] += e / 16
        places.append(add((P | (F[0][..., 3] > .5) * np.uint8(128)).tobytes())); letters.append([add(runs(p.letters(g))) for g in GLYPHS] if p.letters else [0] * len(GLYPHS)); look = [pal[P][..., :3].copy(), pal[P][..., 3:].copy()]
        for name, x, y, f in S:
            h, w = f[0].shape[:2]; hangs = name.startswith(('CLOUD', 'STAR')); names.append('ABCDEF'[d] + '_' + name if hangs or name == 'MOUSE' else name); things.append((add(b''.join(np.stack([nearest(g[..., :6], pal), (g[..., 6] * 15).round().astype('u1')], 2).tobytes() for g in f)), w, h, len(f), x, y))
            for n in (0, 1):
                if name in ('PANES', 'POSTERS', 'CARRIAGE', 'ENGINE', 'MOUSE') or name.startswith(('CLOUD', 'STAR')[1 - n]): continue
                b = f[0][..., 6:] * (F[0][y:y + h, x:x + w, 3:] < .5 if hangs else 1); m = look[n][y:y + h, x:x + w]; m[:] = m * (1 - b) + f[0][..., n * 3:n * 3 + 3] * b
        see.append(np.concatenate(look)); print(how.__name__, len(S), 'things', flush=True)
    colors = add(struct.pack(f'<{6 * 256}H', *[(r >> 3) << 11 | (g >> 2) << 5 | b >> 3 for p in pals for n in (0, 1) for r, g, b in (p[:, n * 3:n * 3 + 3].clip(0, 1) * 255).round().astype(int).tolist()])); packed = gzip.compress(bytes(blob), 9, mtime=0); open(out, 'wb').write(packed); rows = lambda L: '\n'.join('\t{ ' + ', '.join(map(str, x)) + ' },' for x in L)
    dots = [[int(r[::-1], 2) for r in ROWS[g].split()] if g in ROWS else [0] * 7 for g in GLYPHS]; x0, y0, w, h = PANE
    open(header, 'w', newline='\n').write(f'''#ifndef _LIVE_DIORAMA_ART_H
#define _LIVE_DIORAMA_ART_H

#include <stdint.h>

// Generated by tools/facekit/diorama.py. What's where in /diorama.bin.gz of the file system, once it's unpacked: of each display a picture, 7 bits of
// colour and one for what stands in front of the sky, its digits, and things that move, as pairs of a colour and how much of it.
static const uint32_t DIORAMA_SIZE = {len(blob)}, DIORAMA_FILE = {len(packed)}, DIORAMA_COLORS = {colors};		// 128 for the day and then 128 for the night, of each display
static const uint32_t dioramaPlaces[6] = {{ {', '.join(map(str, places))} }};
struct DioramaThing {{
	uint32_t at;
	uint8_t wide, high, frames;
	uint8_t x, y;		// Where it is as long as it doesn't move
}};
static const DioramaThing dioramaThings[{len(things)}] = {{
{rows(things)}
}};
namespace Diorama {{ enum : uint8_t {{ {', '.join(names)} }}; }}
// As in LiveFilmsArt.h, but from 24 on it's another of the colours for digits, all of it
static const uint32_t dioramaDigits[6][{len(GLYPHS)}] = {{
{rows(letters)}
}};
// Which windows are lit, a byte for each row, and where they are
static const uint8_t dioramaWindows[{len(GLYPHS)}][7] = {{
{rows(dots)}
}};
static const uint8_t PANE_X = {x0 // 2 + 1}, PANE_Y = {y0 // 2 + 1}, PANE_ACROSS = {w // 2}, PANE_DOWN = {h // 2};
// How far the column has turned away at so many pixels from its middle: 768 is all around
static const uint8_t columnTurns[42] = {{ {', '.join(str(round(math.asin(k / 41.4) * 384 / math.pi)) for k in range(42))} }};

#endif
'''); print('raw', len(blob) // 1024, 'KB, file', len(packed) // 1024, 'KB,', len(things), 'things')
    if len(sys.argv) > 3: Image.fromarray((np.concatenate(see, 1).clip(0, 1) * 255).astype('u1')).resize((135 * 6 * 2, 960), Image.NEAREST).save(sys.argv[3])


if __name__ == '__main__': main()
