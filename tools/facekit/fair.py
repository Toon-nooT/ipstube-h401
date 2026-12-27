"""The drawings of the live fair: python fair.py bevan.ttf folder-of-fluent-emoji ../../firmware/web/src/fair.bin.gz ../../firmware/src/LiveFairArt.h [preview.png]

Drawn here as SVG, one picture for each display, with what's far away going on from one to the next. In each stands something round, the
body, whose paint the clock turns: a texture of half a turn wide, and for each pixel of the body how far around it is, how high, and how much
of the pixel it covers. The digits are drawn once and are put in the paint. The horse and the bear are after Fluent Emoji (MIT). Needs numpy,
scipy, Pillow and resvg_py. What's in the file is in LiveFairArt.h.
"""
import gzip
import io
import math
import os
import random
import re
import struct
import sys
import numpy as np
import resvg_py
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt

W, H, K, D, PITCH = 135, 240, 6, 6, 250
FONT, FLUENT, OUT, HEADER = sys.argv[1:5]
C = dict(night='#171b47', far1='#54306e', far2='#6d3a74', red='#d8383f', deep='#a3213a', cream='#fff1d6', sand='#f0d3a4', gold='#f2b134', amber='#cf7f22', glow='#f6a96b', teal='#1f8f93', sea='#14646f', navy='#263a7a', ink='#22173f', pink='#f78fb3', rose='#e0608f', white='#ffffff', steel='#c9d2e0', iron='#8592ab', wood='#8c4f33', bark='#673526')


def raster(svg, w=W, h=H, k=K):
    return np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=w * k, height=h * k)))).convert('RGBA'), float) / 255


def small(a, k=K):
    """Down to size, with its alpha"""
    h, w = a.shape[0] // k, a.shape[1] // k; p = a.copy(); p[..., :3] *= p[..., 3:]; p = p.reshape(h, k, w, k, 4).mean((1, 3)); p[..., :3] = np.where(p[..., 3:] > 0, p[..., :3] / np.maximum(p[..., 3:], 1e-6), 0); return p


def drawn(body, w=W, h=H, k=K): return small(raster(svg(body, w, h), w, h, k), k)
def svg(body, w=W, h=H, defs=''): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{defs}</defs>{body}</svg>'
def path(d, fill='none', stroke=None, w=1, extra=''): return f'<path d="{d}" fill="{C.get(fill, fill)}"' + (f' stroke="{C.get(stroke, stroke)}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if stroke else '') + f' {extra}/>'
def oval(x, y, rx, ry, fill, extra=''): return f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{C.get(fill, fill)}" {extra}/>'
def rect(x, y, w, h, fill, r=0, extra=''): return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{C.get(fill, fill)}" {extra}/>'
def rgb(q): q = C.get(q, q); return np.array([int(q[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def emoji(name, x, y, size, colors={}, flip=False):
    """One of the emoji with other colours, by its middle"""
    s = open(os.path.join(FLUENT, name, 'Flat', name.lower().replace(' ', '_') + '_flat.svg'), encoding='utf8').read(); s = s[s.index('>') + 1:s.rindex('</svg>')]
    for a, b in colors.items(): s = s.replace(a, C.get(b, b))
    k = size / 32; return f'<g transform="translate({x - (-1 if flip else 1) * size / 2:.2f} {y - size / 2:.2f}) scale({-k if flip else k:.4f} {k:.4f})">{s}</g>'


# ---- Far away, as wide as all displays with the gaps between them ----

LAMPS = []          # Lights the clock switches: x, y, how large, and which of the colours
HERE = []           # Those of one display


def far():
    s = ''
    for x, y, r in ((120, 40, .9), (40, 70, .7), (290, 24, .8), (520, 52, .9), (610, 26, .7), (770, 38, .9), (860, 70, .7), (1010, 30, .8), (1260, 44, .9), (1350, 66, .7), (1300, 22, .7), (70, 24, .7), (560, 90, .7), (800, 80, .6), (1370, 24, .8)): s += oval(x, y, r, r, '#e8d8f0')
    s += path('M-10 176 Q90 150 200 172 T430 168 T700 172 T960 166 T1200 172 T1400 164 V240 H-10Z', '#a4557a')
    for cx, cy, R, n in ((317, 88, 74, 12), (1318, 96, 56, 10)):         # Wheels
        for e in (-1, 1): s += path(f'M{cx} {cy} L{cx + e * R * .52:.1f} 212', 'none', 'far1', 5)
        s += ''.join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{C["far1"]}" stroke-width="{w}"/>' for r, w in ((R, 2.6), (R - 8, 1.4), (R * .34, 1.4)))
        for k in range(n * 2): t = math.tau * k / n / 2; s += path(f'M{cx + 7 * math.cos(t):.1f} {cy + 7 * math.sin(t):.1f} L{cx + R * math.cos(t):.1f} {cy + R * math.sin(t):.1f}', 'none', 'far1', 1); LAMPS.append((cx + (R - 4) * math.cos(t), cy + (R - 4) * math.sin(t), 0, k % 3))
        for k in range(n):
            t = math.tau * (k + .5) / n; x, y = cx + R * math.cos(t), cy + R * math.sin(t); q, dark = (('#e2605f', '#a83c56'), ('#f0b04c', '#b87240'), ('#4fa3a5', '#2f6d80'))[k % 3]
            s += path(f'M{x:.1f} {y:.1f} v4', 'none', 'far1', 1.4) + path(f'M{x - 7:.1f} {y + 8:.1f} q7 -8 14 0z', dark) + path(f'M{x - 6.5:.1f} {y + 13:.1f} h13 q-.5 7 -6.5 7 t-6.5 -7z', q) + rect(x - 5.5, y + 8, 1, 6, dark) + rect(x + 4.5, y + 8, 1, 6, dark)
        s += oval(cx, cy, 8, 8, 'far1') + oval(cx, cy, 4, 4, 'glow')
    # A roller coaster
    Y = lambda x: 118 - 34 * math.sin((x - 440) / 62) - 16 * math.sin((x - 440) / 27 + 1); P = [(x, Y(x)) for x in range(452, 1000, 4)]
    for x, y in P[::4]: s += path(f'M{x} {y:.1f} V212', 'none', 'far2', 1.6)
    for (x, y), (u, v) in zip(P[::4], P[4::4]): s += path(f'M{x} {y + 34:.1f} L{u} {v + 6:.1f} M{x} {y + 6:.1f} L{u} {v + 34:.1f}', 'none', 'far2', .7)
    for o, w in ((0, 2.8), (5, 1.4)): s += path('M' + ' L'.join(f'{x} {y + o:.1f}' for x, y in P), 'none', 'far1', w)
    for k in range(4): x = 772 + k * 13; a = math.degrees(math.atan2(Y(x + 3) - Y(x - 3), 6)); s += f'<g transform="translate({x} {Y(x):.1f}) rotate({a:.1f})">' + rect(-5.5, -8, 11, 7, '#e2605f' if k else '#f0b04c', 2) + oval(-1, -10, 2.4, 2.4, '#f3c9a0') + '</g>'
    R, B, O = ('#c65a68', '#efb98a'), ('#4a7f92', '#e6b596'), ('#d98a4a', '#f3cfa0')
    for x, r, h, top, q in ((-8, 44, 34, 36, R), (92, 38, 30, 32, B), (178, 46, 36, 40, O), (262, 34, 28, 30, R), (392, 44, 34, 38, B), (470, 40, 32, 34, O), (528, 34, 30, 34, R), (606, 34, 32, 36, B), (690, 46, 34, 40, O), (756, 32, 28, 30, B), (876, 38, 32, 34, R), (960, 46, 36, 40, O), (1160, 48, 36, 40, B), (1246, 40, 34, 36, R), (1392, 40, 34, 36, O)): s += tent(x, 210, r, h, top, *q)
    return s + rect(-5, 207, 1400, 40, '#43265f') + path('M-5 207 H1400', 'none', '#7d4276', 1.4)


def tent(x, y, r, h, top, a, b):
    s, n = '', 7; e = [(-1 + 2 * k / n) for k in range(n + 1)]; X = lambda t, q: x + math.sin(t * math.pi / 2) * q
    for k in range(n):
        q, o = (a, b) if k % 2 == 0 else (b, a); s += path(f'M{X(e[k], r * .92):.1f} {y} L{X(e[k], r):.1f} {y - h} H{X(e[k + 1], r):.1f} L{X(e[k + 1], r * .92):.1f} {y}Z', q); s += path(f'M{X(e[k], r):.1f} {y - h} Q{X(e[k], r * .36):.1f} {y - h - top * .34:.1f} {x} {y - h - top} Q{X(e[k + 1], r * .36):.1f} {y - h - top * .34:.1f} {X(e[k + 1], r):.1f} {y - h}Z', o)
        s += path(f'M{X(e[k], r):.1f} {y - h - .5} H{X(e[k + 1], r):.1f} Q{(X(e[k], r) + X(e[k + 1], r)) / 2:.1f} {y - h + 11} {X(e[k], r):.1f} {y - h - .5}Z', o)
    s += path(f'M{X(.35, r):.1f} {y} L{X(.35, r):.1f} {y - h} Q{X(.3, r * .4):.1f} {y - h - top * .34:.1f} {x} {y - h - top} Q{x + r * .36:.1f} {y - h - top * .34:.1f} {x + r} {y - h} L{x + r * .92:.1f} {y}Z', '#7a3560', extra='opacity=".28"'); s += path(f'M{x - r * .17:.1f} {y} Q{x - r * .1:.1f} {y - h * .4:.1f} {x} {y - h * .78:.1f} Q{x + r * .1:.1f} {y - h * .4:.1f} {x + r * .17:.1f} {y}Z', '#4a2560')
    return s + path(f'M{x} {y - h - top} v-9', 'none', '#5a3068', 1.3) + path(f'M{x} {y - h - top - 9} l9 3 l-9 3z', '#f0b04c')


# ---- What stands before it. Each is what's under the body, and what's over it. ----

def lamp(x, y, thin=1.0): HERE.append((x, y, 1, 0)); return oval(x, y, 2.7 * max(thin, .45), 2.7, 'amber') + oval(x - .3, y - .5, 1.5 * max(thin, .45), 1.5, 'gold')


def platform(x, y, r, side, edge='gold', deep=15, lamps=9):
    """A round step with lamps in it, seen from just above"""
    b = r * .16; s = oval(x, y + deep + 2, r + 6, b + 3, '#1c1238', 'opacity=".45"') + path(f'M{x - r} {y} V{y + deep} A{r} {b} 0 0 0 {x + r} {y + deep} V{y} Z', side); s += path(f'M{x + r * .42:.1f} {y} V{y + deep + b * .9:.1f} A{r} {b} 0 0 0 {x + r} {y + deep} V{y}Z', 'ink', extra='opacity=".22"')
    s += path(f'M{x - r} {y + deep - 1} A{r} {b} 0 0 0 {x + r} {y + deep - 1}', 'none', edge, 2.2)
    for k in range(lamps): t = (k + .5) / lamps * math.pi - math.pi / 2; s += lamp(x + r * .975 * math.sin(t), y + deep * .5 + b * math.cos(t), math.cos(t))
    return s + oval(x, y, r, b, edge) + oval(x, y - .2, r - 2.2, b - 1.4, side) + oval(x, y - .2, r - 2.2, b - 1.4, 'ink', 'opacity=".16"')


def band(x, y, r, w, q, light=None):
    """The front half of a ring around something"""
    b = r * .16; s = path(f'M{x - r} {y} A{r} {b} 0 0 0 {x + r} {y}', 'none', q, w); return s + (path(f'M{x - r * .86:.1f} {y + b * .51 - w * .16:.1f} A{r} {b} 0 0 0 {x - r * .3:.1f} {y + b * .954 - w * .16:.1f}', 'none', light, w * .38) if light else '')


def middle(): return rect(57, 172, 21, 42, 'amber') + rect(60, 172, 4, 42, 'gold') + rect(72, 172, 6, 42, 'bark', 0, 'opacity=".35"')


def carousel():
    under = platform(67.5, 215, 62, 'red') + middle(); over = band(67.5, 170, 60, 6, 'gold', 'cream') + band(67.5, 63, 58, 3.6, 'gold', 'cream') + band(67.5, 53, 65, 5.5, 'gold', 'cream') + path('M67.5 12 V3', 'none', 'amber', 1.6) + oval(67.5, 12.5, 3.4, 3.4, 'gold') + path('M68 1.5 q7 -1.5 13 2.5 q-6 3 -13 3z', 'red')
    for k in range(9): t = (k + .5) / 9 * math.pi - math.pi / 2; over += lamp(67.5 + 64.5 * math.sin(t), 53 + 65 * .16 * math.cos(t), math.cos(t))
    return under, over


def cup():
    x = 60; under = platform(67.5, 216, 62, 'teal') + oval(x + 4, 212, 55, 10, 'ink', 'opacity=".25"') + path(f'M{x - 57} 206 Q{x - 30} 220 {x} 220 T{x + 57} 206 A57 9 0 0 0 {x - 57} 206Z', 'sand') + oval(x, 205.5, 57, 8.6, 'gold') + oval(x, 205, 55.4, 7.6, 'cream') + oval(x, 206, 34, 4.4, 'sand') + oval(x, 204, 19, 4.6, 'amber')
    under += oval(x, 95, 51, 8.2, 'gold') + oval(x, 95.4, 48.4, 6.8, 'sand') + path(f'M{x - 47} 97 A48.4 6.8 0 0 1 {x + 47} 97 A47 5 0 0 0 {x - 47} 97Z', '#c79a6b')
    return under, path(f'M{x - 49.7} 95.6 A49.7 7.5 0 0 0 {x + 49.7} 95.6', 'none', 'gold', 2.8) + path(f'M{x - 40} 100 A49.7 7.5 0 0 0 {x - 14} 102.7', 'none', 'cream', 1)


def ship():
    x = 67.5; under = oval(x, 222, 34, 4, 'ink', 'opacity=".4"') + ''.join(path(f'M{x + a} 152 L{x + b} 178', 'none', 'bark', 1.1) for a, b in ((-13, -14), (-5, -6), (5, 6), (13, 14)))
    under += path(f'M{x - 3} 170 q-3 -7 3 -13 q6 6 3 13z', 'gold') + path(f'M{x - 1.4} 170 q-1.6 -4 1.4 -7 q3 3 1.4 7z', 'cream') + path(f'M{x - 17} 178 H{x + 17} L{x + 14} 201 Q{x} 206 {x - 14} 201Z', 'wood')
    for k in range(4): under += path(f'M{x - 16 + k * .8:.1f} {183 + k * 5} Q{x} {186.5 + k * 5} {x + 16 - k * .8:.1f} {183 + k * 5}', 'none', 'bark', 1)
    for k in (-9, -3, 3, 9): under += path(f'M{x + k} 180 L{x + k * .85:.1f} 203', 'none', 'bark', .8)
    under += path(f'M{x + 6} 179 H{x + 17} L{x + 14} 201 Q{x + 9} 203.5 {x + 5} 204Z', 'ink', extra='opacity=".22"') + rect(x - 19, 175, 38, 5, 'amber', 2.5) + rect(x - 17, 176, 14, 1.4, 'gold', .7)
    for e, q in ((-1, 'red'), (1, 'teal')): under += path(f'M{x + e * 15} 181 q{e * 7} 1 {e * 6} 11 q{-e * 5} 2 {-e * 7} -2z', q)
    return under, path(f'M{x - 14} 150 Q{x} 155.5 {x + 14} 150', 'none', 'gold', 3)


def popped(x, y, r, k=1.0):
    """One of popped corn"""
    s, t = '', r.uniform(0, 6); q = [(x + 4.3 * k * math.cos(t + i * math.tau / 4), y + 3.7 * k * math.sin(t + i * math.tau / 4), r.uniform(3.7, 4.7) * k) for i in range(4)] + [(x, y, 4.2 * k)]
    for dx, dy, f, w in ((.5, 1.3, 1, '#d99a48'), (0, 0, 1, '#f8dc9c'), (-.6, -.8, .73, 'cream')):
        for a, b, c in q: s += oval(a + dx * k, b + dy * k, c * f, c * f, w)
    return s + path(f'M{x - 2 * k:.1f} {y + 1 * k:.1f} q{2 * k} {2 * k} {4 * k} {-.4 * k}', 'none', '#e0aa5c', 1.0 * k)


def bucket():
    r = random.Random(12); under = platform(67.5, 217, 60, 'navy') + oval(67.5, 215, 47, 7, 'ink', 'opacity=".3"'); P = []
    for _ in range(900):
        x, y = r.uniform(11, 124), r.uniform(38, 107); u = (x - 67.5) / 57
        if abs(u) < 1 and y > 98 - 56 * (1 - abs(u) ** 2.3) and y < 99 + 7 * math.sqrt(1 - u * u) and all((x - a) ** 2 + (y - b) ** 2 > 74 for a, b in P): P.append((x, y))
    return under, path('M12 98 Q16 62 40 52 Q67 32 96 52 Q120 62 123 98 A56 9 0 0 1 12 98Z', '#e6b65e') + ''.join(popped(x, y, r) for x, y in sorted(P, key=lambda p: p[1]))


def star(x, y, r, q, kx=1.0, inner=.42): return path('M' + ' L'.join(f'{x + kx * (r if i % 2 == 0 else r * inner) * math.sin(math.pi * i / 5):.2f} {y - (r if i % 2 == 0 else r * inner) * math.cos(math.pi * i / 5):.2f}' for i in range(10)) + 'Z', q)


def tin():
    under = rect(0, 0, W, H, '#30245e') + ''.join(rect(k * 15, 40, 7.5, 150, '#372a69') for k in range(9)) + rect(0, 84, W, 5, 'wood') + rect(0, 89, W, 3, '#1f1642')
    for x, (a, b, c) in zip((22, 67.5, 113), (('#f7a6b8', '#e57e9c', '#ffd3da'), ('#7cc4d4', '#4f9fb8', '#c4e8ee'), ('#f4c05a', '#d99534', '#ffe5a8'))): under += emoji('Teddy bear', x, 67, 39, {'#E39D4E': a, '#E19747': a, '#E3984A': a, '#E39848': a, '#D3883E': b, '#FFDEA7': c})
    w = 135 / 8; aw = ''
    for k in range(-1, 9): x = k * w; q = ('red', 'cream')[k % 2]; aw += path(f'M{67.5 + (x - 67.5) * .92:.1f} 0 H{67.5 + (x + w - 67.5) * .92:.1f} L{x + w:.1f} 32 V37 A{w / 2:.2f} 8 0 0 1 {x:.1f} 37 V32Z', q) + path(f'M{x:.1f} 32 H{x + w:.1f} V37 A{w / 2:.2f} 8 0 0 1 {x:.1f} 37Z', 'ink', extra='opacity=".16"')
    under += rect(0, 32, W, 18, 'ink', 0, 'opacity=".3"') + aw + rect(0, 192, W, 48, 'deep') + rect(0, 189, W, 9, 'wood') + rect(0, 189, W, 2, '#b8754a') + rect(0, 198, W, 4, 'ink', 0, 'opacity=".3"') + rect(0, 203, W, 2, 'gold') + rect(0, 234, W, 2, 'gold') + oval(67.5, 194, 62, 6, 'ink', 'opacity=".35"') + ''.join(star(67.5 + (k - 3) * 21, 219.5, 7, 'gold') for k in range(7))
    under += oval(67.5, 76, 53, 8.6, 'iron') + oval(67.5, 75.4, 52, 7.8, 'steel') + oval(67.5, 76.4, 46.5, 6.4, 'iron') + oval(67.5, 77.2, 46, 5.9, '#dfe6f0') + path('M40 76.6 A46 6 0 0 1 74 73', 'none', 'white', 1.2)
    return under, band(67.5, 77, 52.5, 3.6, 'steel', 'white') + band(67.5, 81.5, 52.5, 1.4, 'iron') + band(67.5, 185, 52.5, 1.4, 'iron') + band(67.5, 188.5, 52.5, 4, 'steel', 'white')


def floss():
    x = 67.5; under = platform(x, 218, 58, 'teal', deep=13) + path(f'M{x - 40} 199 Q{x - 38} 219 {x - 24} 221 H{x + 24} Q{x + 38} 219 {x + 40} 199Z', 'navy') + path(f'M{x + 12} 200 H{x + 40} Q{x + 38} 219 {x + 24} 221 H{x + 8}Z', 'ink', extra='opacity=".28"')
    for k in range(34): t = math.tau * k / 34; a, b = x + 53 * math.sin(t) * (1 - .10 * math.cos(t)), 92 - 58 * math.cos(t); under += oval(a, b, 9.5 + 2 * math.sin(k * 2.4), 8.5 + 2 * math.cos(k * 1.7), ('#ef7fa8', '#fbb0ca', 'pink')[k % 3] if a < x + 26 else ('#cf6791', '#d97a9f', '#c95f8b')[k % 3])          # Fluff around it
    under += path(f'M{x - 62} 186 Q{x - 58} 208 {x - 30} 209 H{x + 30} Q{x + 58} 208 {x + 62} 186Z', 'steel') + path(f'M{x + 22} 188 L{x + 62} 186 Q{x + 58} 208 {x + 30} 209 H{x + 14}Z', 'iron', extra='opacity=".55"') + path(f'M{x - 54} 194 Q{x - 48} 204 {x - 30} 205', 'none', 'white', 2) + oval(x, 186, 62, 9.4, '#e6ecf4') + oval(x, 186.6, 58.5, 7.6, 'iron') + oval(x, 188.4, 54, 5.6, 'pink')
    for k, (a, b, w) in enumerate(((-46, 187, 24), (-26, 190, 30), (4, 190.5, 34), (26, 187, 22), (-14, 186, 26))): under += path(f'M{x + a} {b} q{w / 2} {4 if k % 2 else -3} {w} 0', 'none', ('cream', 'rose', 'cream', 'rose', '#ffc4d8')[k], 1.3)
    return under + path(f'M{x - 2.2} 150 L{x - 1.4} 190 H{x + 1.4} L{x + 2.2} 150Z', 'cream') + path(f'M{x + .4} 150 L{x + .3} 190 H{x + 1.4} L{x + 2.2} 150Z', 'sand'), ''


# ---- The bodies: how wide at which height, and the paint of half a turn: 256 wide, its middle is where the digit is ----

def stripes(n, qs, y, h, x0=0): w = 256 / n; return ''.join(rect(x0 + k * w - .3, y, w + .6, h, qs[k % len(qs)]) for k in range(-1, n + 1))
def twice(f): return f(0) + f(256)         # Around the edge, where the other half begins
def wide_star(x, y, r, q): return star(x, y, r, q, 1.45)


def paint_carousel():
    s = stripes(8, ('red', 'cream'), 0, 46) + rect(0, 46, 256, 120, 'teal') + rect(0, 50, 256, 2, 'gold') + rect(0, 157, 256, 2, 'gold') + rect(14, 55, 228, 99, 'gold', 22) + rect(17, 57, 222, 95, 'cream', 20)
    return s + twice(lambda x: path(f'M{x} 66 L{x + 9} 104 L{x} 142 L{x - 9} 104Z', 'gold') + path(f'M{x} 74 L{x + 6} 104 L{x} 134 L{x - 6} 104Z', 'red'))


def paint_cup():
    s = rect(0, 0, 256, 130, 'cream') + rect(0, 0, 256, 7, 'teal') + rect(0, 9, 256, 1.6, 'gold') + rect(0, 103, 256, 30, 'teal') + rect(0, 100.4, 256, 1.6, 'gold') + ''.join(oval(k * 16, 103, 8.4, 5, 'teal') for k in range(17))
    return s + twice(lambda x: ''.join(oval(x + a, y, 5.4, 3.8, q) for a, y, q in ((0, 24, 'red'), (0, 56, 'red'), (0, 86, 'red'), (-13, 40, 'gold'), (13, 40, 'gold'), (-13, 71, 'gold'), (13, 71, 'gold'))))


def paint_ship():
    s = stripes(8, ('red', 'gold'), 0, 150, 16) + rect(34, 0, 188, 150, 'cream') + rect(34, 0, 3, 150, 'amber') + rect(219, 0, 3, 150, 'amber') + rect(0, 0, 256, 17, 'navy') + rect(0, 122, 256, 40, 'navy')
    for k in range(9): s += path(f'M{k * 32 - 16} 17 h32 q-16 13 -32 0z', 'navy') + path(f'M{k * 32 - 16} 17 q16 13 32 0', 'none', 'gold', 1.6) + path(f'M{k * 32 - 16} 122 h32 q-16 -13 -32 0z', 'navy') + path(f'M{k * 32 - 16} 122 q16 -13 32 0', 'none', 'gold', 1.6)
    return s + ''.join(wide_star(k * 32 + 16, 131, 5, 'gold') for k in range(8))


def paint_bucket(): return stripes(10, ('red', 'cream'), 0, 130, -12.8) + oval(128, 61, 104, 58, 'gold') + oval(128, 61, 100.5, 55.8, 'cream') + ''.join(wide_star(x, y, 5.5, 'gold') for x, y in ((0, 30), (256, 30), (0, 92), (256, 92)))


def paint_tin():
    s = rect(0, 0, 256, 130, 'navy')
    for k in range(20): t = math.tau * k / 20; u = t + math.tau / 40; s += path(f'M128 58 L{128 + 260 * math.cos(t):.1f} {58 + 180 * math.sin(t):.1f} L{128 + 260 * math.cos(u):.1f} {58 + 180 * math.sin(u):.1f}Z', '#34509a')
    return s + rect(0, 0, 256, 6, 'red') + rect(0, 6, 256, 1.6, 'gold') + rect(0, 105, 256, 12, 'red') + rect(0, 103.4, 256, 1.6, 'gold') + twice(lambda x: ''.join(wide_star(x, y, r, 'gold') for y, r in ((30, 8), (56, 11), (82, 8))))


def paint_floss():
    r = random.Random(3); s = rect(0, 0, 256, 150, 'pink')
    for k in range(150):
        x, y, w, h, t = r.uniform(0, 256), r.uniform(-4, 150), r.uniform(30, 80), r.uniform(5, 13), r.uniform(1.2, 2.6)
        for e in (-256, 0, 256): s += path(f'M{x + e:.1f} {y:.1f} q{w / 2:.1f} {h:.1f} {w:.1f} {-h * .3:.1f}', 'none', ('#fbb0ca', '#ef7fa8', '#ffcadb', '#e9719c', '#fda0c0')[k % 5], t)
    return s


# x of its middle, then of each part (y, half its width) from top to foot, and from where to where in the paint; how high the paint is, where in
# it the middle of a digit is, and the digit's colours: its edge, itself, its light and its shadow
BODIES = [
    dict(x=67.5, seg=[((14, 1.5), (24, 17), (38, 41), (52, 64), 0, 46), ((60, 56), (170, 56), 48, 160)], paint=paint_carousel, high=166, digit=104.5, ink=('gold', 'red', '#ff8d74', 'deep')),
    dict(x=60, seg=[((93, 49.5), (120, 49), (150, 48), (172, 45), (186, 39), (195, 30), (201, 19), 0, 116)], paint=paint_cup, high=118, digit=54, ink=('gold', 'teal', '#6fd0c8', 'sea')),
    dict(x=67.5, seg=[((13, 2), (15, 16), (20, 30), (29, 43.5), (42, 54), (58, 60), (76, 61.5), (94, 58), (112, 49), (128, 36), (140, 23), (149, 14), 0, 140)], paint=paint_ship, high=142, digit=68, ink=('gold', 'navy', '#7d9be6', 'ink')),
    dict(x=67.5, seg=[((95, 57), (213, 45), 0, 122)], paint=paint_bucket, high=124, digit=61, ink=('gold', 'red', '#ff8d74', 'deep')),
    dict(x=67.5, seg=[((76, 51.5), (188, 51.5), 0, 113)], paint=paint_tin, high=115, digit=56, ink=('red', 'gold', 'cream', 'ink')),
    dict(x=67.5, seg=[((25, 2), (27, 15), (32, 28), (41, 41), (54, 51), (71, 57), (90, 58.5), (110, 55), (128, 46), (142, 32), (150, 19), (154, 6), 0, 134)], paint=paint_floss, high=136, digit=65, ink=('cream', '#c2185b', '#ff7fae', '#8e1148')),
]
BOW, WIDE, TALL = .16, 122, 94        # A digit is that many of the paint's columns wide


def line_of(P):
    """Through points without corners: y and half the width"""
    y, w = np.array([p[0] for p in P], float), np.array([p[1] for p in P], float); t = np.linspace(y[0], y[-1], 900)
    if len(P) < 4: return t, np.interp(t, y, w)
    s = np.gradient(w, y); i = np.clip(np.searchsorted(y, t) - 1, 0, len(y) - 2); h = y[i + 1] - y[i]; u = (t - y[i]) / h; return t, (2 * u ** 3 - 3 * u ** 2 + 1) * w[i] + (u ** 3 - 2 * u ** 2 + u) * h * s[i] + (-2 * u ** 3 + 3 * u ** 2) * w[i + 1] + (u ** 3 - u ** 2) * h * s[i + 1]


def where(b, k):
    """For each pixel, k times as fine: how far around, 0 to 256, and how high in the paint, or -1"""
    U, V = np.full((H * k, W * k), -1.0), np.full((H * k, W * k), -1.0); Y = (np.arange(H * k) + .5) / k
    for *P, v0, v1 in b['seg']:
        y, w = line_of(P); v = v0 + (y - y[0]) / (y[-1] - y[0]) * (v1 - v0)
        for c in range(W * k):
            x = (c + .5) / k - b['x']; on = w > abs(x)
            if on.sum() < 2: continue
            yy = y[on] + BOW * np.sqrt(w[on] ** 2 - x * x); a = np.arcsin(np.clip(x / w[on], -1, 1)); o = np.argsort(yy, kind='stable'); at = (Y >= yy.min()) & (Y <= yy.max()); U[at, c] = 128 + np.interp(Y[at], yy[o], a[o]) / math.pi * 256; V[at, c] = np.interp(Y[at], yy[o], v[on][o])
    return U, V


def shade_of(u, d):
    """How light it is on each side: 0 to 7 is as much in the shadow, 8 as painted, 9 to 15 in the light"""
    a = (u - 128) / 128 * 90; s = np.select([a > 58, a > 34, a < -72], [4.6, 6.4, 7.0], 8.0); return np.where((a > -60) & (a < -40), 9.6, s) if d in (2, 5) else np.where((a > -62) & (a < -53), 11.5, s)


CODES = [(0, 0), (0, 1), (1, 1), (1, 2), (2, 2), (2, 3), (3, 3), (3, 4), (4, 4), (0, 2), (1, 3)]        # Of nothing, shadow, edge, itself and light: half of each


def letters():
    """The digits as a sign painter does them: an edge around it, light at the top left, and a block of shadow at the lower right"""
    k, out, f, PW, PH = 8, [], ImageFont.truetype(FONT, 1000), 84, TALL
    for t in [*'0123456789', ':', 'a', 'p', ' ']:
        I = Image.new('L', (PW * k, PH * k)); d = ImageDraw.Draw(I); cx, cy = (PW / 2 - 1.5) * k, (PH / 2 - 1.5) * k
        def put(s, y, high, wide): b = f.getbbox(s); G = Image.new('L', (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(G).text((-b[0], -b[1]), s, 255, f); up = high * k / G.height; side = min(up * 1.12, wide * k / G.width); G = G.resize((int(G.width * side), int(G.height * up)), Image.LANCZOS); I.paste(G, (int(cx - G.width / 2), int(y * k - G.height / 2)), G)
        if t == ':':
            for y in (-21, 21): d.ellipse((cx - 14 * k, cy + (y - 14) * k, cx + 14 * k, cy + (y + 14) * k), 255)
        elif t == ' ': d.polygon([(cx + (36 if i % 2 == 0 else 15.5) * k * math.sin(math.pi * i / 5), cy + 2 * k - (36 if i % 2 == 0 else 15.5) * k * math.cos(math.pi * i / 5)) for i in range(10)], 255)
        elif t in 'ap': put(t.upper(), PH * .25, 36, 46); put('M', PH * .72, 36, 60)
        else: put(t, PH / 2 - 1.5, 82, 68)
        M = np.asarray(I) > 127; deep = distance_transform_edt(M) / k; edge = distance_transform_edt(~M) / k < 2.2; block = edge.copy()
        for s in range(1, int(3.4 * k)): block |= np.pad(edge, ((s, 0), (s, 0)))[:M.shape[0], :M.shape[1]]
        gy, gx = np.gradient(deep); lit = M & (deep > 1.6) & (deep < 3.0) & (gx + gy > .5 / k); L = np.stack([~block, block & ~edge, edge & ~M, M & ~lit, lit], 2).astype(float).reshape(PH, k, PW * k, 5).mean(1); L = np.stack([np.asarray(Image.fromarray(L[..., i].astype('f4')).resize((WIDE, PH), Image.BOX)) for i in range(5)], 2)
        ref = np.zeros((len(CODES), 5))
        for i, (a, b) in enumerate(CODES): ref[i, a] += .5; ref[i, b] += .5
        out.append(((L[:, :, None] - ref[None, None]) ** 2).sum(3).argmin(2).astype('u1'))
    return np.array(out)


# ---- The horses go around: a sixth of a turn in STEPS pictures ----

HORSES, STEPS, TOP, FOOT = 6, 15, 173, 222


def horses(n):
    s = []
    for k in range(HORSES):
        a = math.tau * (k + n / STEPS) / HORSES; x, z = 67.5 + 47 * math.sin(a), math.cos(a); turn = max(abs(z), .30); y = 195 + 6 * z + 2.6 * math.sin(3 * a + 1); size = 31 + 5 * z; front = z > 0
        q = {'#F3AD61': 'cream', '#D3883E': 'sand', '#FFCE7C': 'white', '#6D4534': 'amber', '#F8312F': 'red', '#FCD53F': 'none'} if front else {'#F3AD61': '#b88a8c', '#D3883E': '#956a7c', '#FFCE7C': '#c79a96', '#6D4534': '#7d4a62', '#F8312F': '#8f2f50', '#FCD53F': 'none'}
        s.append((z, rect(x - (1.1 if front else .8), 172, 2.2 if front else 1.6, 38 + 8 * z, 'gold' if front else '#a8764e') + f'<g transform="translate({x:.2f} 0) scale({turn:.3f} 1)">' + emoji('Carousel horse', 0, y, size, q, front) + '</g>'))
    s.sort(key=lambda p: p[0]); return ''.join(g for z, g in s if z <= 0), ''.join(g for z, g in s if z > 0)


def balloon(q, dark, light): return path('M13 33 q-3 7 1 11 t0 9', 'none', 'cream', .9) + path('M10 33.5 h6 l-3 -4z', dark) + path('M13 31 C5 27 2 19 2 13 A11 11.5 0 0 1 24 13 C24 19 21 27 13 31Z', q) + path('M19 4.2 A11 11.5 0 0 1 24 13 C24 19 21 27 13 31 C19 24 22 14 19 4.2Z', dark, extra='opacity=".55"') + f'<ellipse cx="7.6" cy="9.6" rx="2.1" ry="4" transform="rotate(28 7.6 9.6)" fill="{light}"/>'


# ---- Together ----

def over(a, b): return a * (1 - b[..., 3:]) + b[..., :3] * b[..., 3:]


def runs(row):
    """A byte n and then n + 1 colours, or from 128 on n - 126 times the one that follows"""
    out, i = bytearray(), 0
    while i < len(row):
        j = i
        while j < len(row) and row[j] == row[i] and j - i < 129: j += 1
        if j - i >= 3: out += bytes((j - i + 126, row[i])); i = j; continue
        k = i
        while k < len(row) and k - i < 128 and not (k + 2 < len(row) and row[k] == row[k + 1] == row[k + 2]): k += 1
        out += bytes((k - i - 1,)) + bytes(row[i:k]); i = k
    return bytes(out)


def main():
    global HERE
    sky = raster(svg('<rect width="135" height="240" fill="url(#g)"/>', defs=f'<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["night"]}"/><stop offset=".34" stop-color="#40286b"/><stop offset=".60" stop-color="#a04a78"/><stop offset=".78" stop-color="#ee8a68"/><stop offset=".87" stop-color="#fbbf78"/></linearGradient>'), k=1)[..., :3]
    F, scenes, lamps, fars = far(), [], [], []
    for d, shape in enumerate((carousel, cup, ship, bucket, tin, floss)):
        HERE = []; fars.append(over(sky, drawn(f'<g transform="translate({-d * PITCH} 0)">{F}</g>'))); u, o = map(drawn, shape()); scenes.append((u, o)); seen = lambda x, y: -6 < x < W + 6 and max(u[int(min(max(y, 0), H - 1)), int(min(max(x, 0), W - 1)), 3], 0) < .5
        lamps.append([(x - d * PITCH, y, s, q) for x, y, s, q in LAMPS if seen(x - d * PITCH, y)] + HERE)
    paints = [drawn(b['paint'](), 256, b['high'], 4)[..., :3] for b in BODIES]; G = letters(); r = random.Random(2)
    sprites = [drawn(balloon(*q), 26, 54) for q in (('#e8484c', '#a3213a', '#ffb0a0'), ('#35a7ad', '#14646f', '#b4ece4'), ('#f5bb3f', '#c47a1e', '#fff0b8'))] + [drawn(popped(9, 9, r, .95), 18, 18) for _ in range(2)] + [drawn(oval(11, 11, 10, 10, 'cream') + path('M17.5 3.5 A10 10 0 0 1 5 19 A13 13 0 0 0 17.5 3.5Z', 'sand') + path('M5 3.4 q6 7.4 0 15.2 M17 3.4 q-6 7.4 0 15.2', 'none', 'red', 1.3) + oval(8, 6, 2, 1.4, 'white'), 22, 22)]
    maps, fronts, grounds = [], [], []
    def without(behind, on, o):
        """What's in the picture where the body isn't: at its edge the clock adds the part that is"""
        a = on * (1 - o[..., 3]); mix = behind * ((1 - on) * (1 - o[..., 3]))[..., None] + o[..., :3] * o[..., 3:]; return a, np.clip(np.where(a[..., None] < .98, mix / np.maximum(1 - a, 1e-3)[..., None], behind), 0, 1)
    for d, b in enumerate(BODIES):
        U, V = where(b, 4); m = (V >= 0).reshape(H, 4, W, 4); n = np.maximum(m.sum((1, 3)), 1); mean = lambda A: np.where(m, A.reshape(H, 4, W, 4), 0).sum((1, 3)) / n; under, front = scenes[d]; on = m.mean((1, 3)); a, still = without(over(fars[d], under), on, front); maps.append((a, mean(U), mean(V), mean(shade_of(U, d)), on)); grounds.append(still); fronts.append((under[..., 3] > .02) | (front[..., 3] > .02)); lamps[d] = [(x, y, s, q) for x, y, s, q in lamps[d] if s or on[int(min(max(y, 0), H - 1)), int(min(max(x, 0), W - 1))] < .01]
    strips = []
    for n in range(STEPS): back, front = horses(n); strips.append(without(over(over(over(over(fars[0], scenes[0][0]), drawn(back)), drawn(middle())), drawn(front)), maps[0][4], scenes[0][1])[1][TOP:FOOT])
    # One set of colours for all of it. The first are only for what's far away, so balloons know what they're behind.
    FAR = 84
    def pick(I, n): return np.array(Image.fromarray((np.concatenate([i.reshape(-1, 3) for i in I]) * 255).round().astype('u1')[None]).quantize(n, Image.Quantize.MEDIANCUT, kmeans=3).getpalette()[:n * 3], float).reshape(-1, 3) / 255
    def near(I, pal, base=0): f = I.reshape(-1, 3); return (np.concatenate([((f[i:i + 20000, None] - pal[None]) ** 2 @ np.array([.35, .5, .15])).argmin(1) for i in range(0, len(f), 20000)]) + base).astype('u1').reshape(I.shape[:-1])
    solid = np.array([rgb(q) for q in list(C) + [q for b in BODIES for q in b['ink']]]); far_, rest = pick(fars, FAR), pick([g[f] for g, f in zip(grounds, fronts)] + paints + [s[s[..., 3] > .5][..., :3] for s in sprites] + strips[:5] + [np.repeat(solid, 700, 0)], 256 - FAR); pal = np.concatenate([far_, rest]); own = lambda I: near(I, rest, FAR); one = lambda q: int(own(rgb(q)[None])[0])
    grounds = [np.where(f, own(g), near(g, far_)) for g, f in zip(grounds, fronts)]; strips, paints = [own(s) for s in strips], [own(p) for p in paints]; blob, at, body, things, starts, all_lamps = bytearray(), {}, [], [], [], []
    def add(name, b):
        while len(blob) % 4: blob.append(0)
        at[name] = len(blob); blob.extend(b)
    add('COLORS', struct.pack('<256H', *[(r >> 3) << 11 | (g >> 2) << 5 | b >> 3 for r, g, b in (pal * 255).round().astype(int).tolist()])); R = [runs(bytes(r)) for p in grounds + strips for r in p]; add('ROWS', struct.pack(f'<{len(R)}I', *np.cumsum([0] + [len(r) for r in R[:-1]]).tolist())); add('RUNS', b''.join(R))
    for d, (a, u, v, sh, _) in enumerate(maps):
        b = BODIES[d]; ys, xs = np.nonzero(a > .03); box = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; A = np.clip((a * 15).round(), 0, 15).astype('u1')[box]; s = np.clip(sh.round(), 0, 15).astype('u1')[box]
        add('M', np.stack([np.clip(u, 0, 255).astype('u1')[box], np.clip(v, 0, b['high'] - 1).astype('u1')[box], A << 4 | s], 2).tobytes()); add('P', paints[d].tobytes()); edge, fill, light, shadow = map(one, b['ink']); body.append((xs.min(), ys.min(), A.shape[1], A.shape[0], at['M'], at['P'], round(b['digit'] - TALL / 2), shadow, edge, fill, light))
    g = G.reshape(14, -1); add('LETTERS', (g[:, ::2] | g[:, 1::2] << 4).astype('u1').tobytes())
    for s in sprites: add('S', np.stack([own(s[..., :3]), (s[..., 3] * 15).round().astype('u1')], 2).tobytes()); things.append((at['S'], s.shape[1], s.shape[0]))
    yy, xx = np.mgrid[-8:9, -8:9]; q = np.hypot(xx, yy); add('GLOW', (np.clip(np.where(q < 2.6, 1, .62 * np.exp(-(q - 2.6) / 2.4)) - .03, 0, 1) * 15).round().astype('u1').tobytes())
    for L in lamps: starts.append(len(all_lamps)); all_lamps += [(int(round(x)) + 20, int(round(y)), s, q) for x, y, s, q in L]
    starts.append(len(all_lamps)); add('LAMPS', b''.join(struct.pack('<4B', *l) for l in all_lamps)); packed = gzip.compress(bytes(blob), 9, mtime=0); open(OUT, 'wb').write(packed); rows = lambda L: '\n'.join('\t{ ' + ', '.join(map(str, x)) + ' },' for x in L)
    open(HEADER, 'w', newline='\n').write(f'''#ifndef _LIVE_FAIR_ART_H
#define _LIVE_FAIR_ART_H

#include <stdint.h>

// Generated by tools/facekit/fair.py. What's where in /fair.bin.gz of the file system, once it's unpacked: the colours, the pictures as runs of
// colours, and of each body where its pixels are and what's painted on it. See LiveFairScene.cpp.
static const uint32_t FAIR_SIZE = {len(blob)}, FAIR_FILE = {len(packed)}, FAIR_ROWS = {at['ROWS']}, FAIR_RUNS = {at['RUNS']}, FAIR_LETTERS = {at['LETTERS']}, FAIR_GLOW = {at['GLOW']}, FAIR_LAMPS = {at['LAMPS']};
static const uint8_t FAIR_FAR = {FAR}, FAIR_STEPS = {STEPS}, FAIR_TOP = {TOP}, FAIR_FOOT = {FOOT}, FAIR_DIGIT_WIDE = {WIDE}, FAIR_DIGIT_HIGH = {TALL};
static const uint8_t FAIR_LIT[3] = {{ {one('cream')}, {one('#ffb0a0')}, {one('gold')} }}, FAIR_SHADOW = {one('ink')}, FAIR_WHITE = {one('white')}, FAIR_GOLD = {one('gold')}, FAIR_AMBER = {one('amber')};
struct FairBody {{
	uint8_t x, y, wide, high;
	uint32_t map, paint;
	uint8_t digit;			// Its first row in the paint
	uint8_t ink[4];			// Shadow, edge, itself and light
}};
static const FairBody fairBodies[{D}] = {{
{rows([(*b[:7], '{ ' + ', '.join(map(str, b[7:])) + ' }') for b in body])}
}};
struct FairThing {{
	uint32_t at;
	uint8_t wide, high;
}};
static const FairThing fairThings[{len(things)}] = {{
{rows(things)}
}};
static const uint16_t fairLampStarts[{D + 1}] = {{ {', '.join(map(str, starts))} }};

#endif
''')
    print('raw', len(blob) // 1024, 'KB, file', len(packed) // 1024, 'KB, pictures', sum(map(len, R)) // 1024, 'KB,', len(all_lamps), 'lamps')
    if len(sys.argv) > 5:          # As it comes on the clock, at rest
        S = Image.new('RGB', (D * 139 * 3 + 4, 244 * 3), (40, 40, 40)); text = os.environ.get('SHOW', '14:372')
        for d in range(D):
            a, u, v, sh, _ = maps[d]; I = pal[grounds[d]].copy(); I[TOP:FOOT] = pal[strips[0]] if d == 0 else I[TOP:FOOT]; ui, vi = np.clip(u, 0, 255).astype(int), np.clip(v, 0, BODIES[d]['high'] - 1).astype(int); P = pal[paints[d]][vi, ui]; dx, dy = ui - (128 - WIDE // 2), vi - body[d][6]; ok = (dx >= 0) & (dx < WIDE) & (dy >= 0) & (dy < TALL); code = np.where(ok, G['0123456789:ap '.index(text[d])][np.clip(dy, 0, TALL - 1), np.clip(dx, 0, WIDE - 1)], 0); ink = [None] + [pal[i] for i in body[d][7:]]
            for c, (m, n) in enumerate(CODES):
                if c: P = np.where((code == c)[..., None], (P if m == 0 else ink[m]) * .5 + ink[n] * .5, P)
            k = sh[..., None]; P = np.where(k < 8, P + (pal[one('ink')] - P) * (8 - k) / 14, P + (1 - P) * (k - 8) / 12); I = I * (1 - a[..., None]) + P * a[..., None]; S.paste(Image.fromarray((np.clip(I, 0, 1) * 255).astype('u1')).resize((W * 3, H * 3), Image.NEAREST), (4 + d * 139 * 3, 6))
        S.save(sys.argv[5])


main()
