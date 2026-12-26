"""Draws the snow crystals of the firmware's snow effect: py make.py ../facekit/art/Snowflakes.h [preview.png]

Each is drawn 16 times as large with one arm that's repeated six times, turned over 60 degrees in 8 steps, and made small.
Needs Pillow.
"""
import math, sys
from PIL import Image, ImageDraw

BIG, STEPS = 16, 8
# An arm of length 1: lines (from, to, width in pixels) along x with y to one side, mirrored to the other. `plate` is a
# hexagon in the middle, `ring` an open one, both by size.
SHAPES = {
    'fern': dict(arm=1, side=((.30, .24), (.48, .30), (.66, .24), (.82, .14))),
    'star': dict(arm=1, side=((.52, .34),), plate=.16),
    'plate': dict(arm=1, side=((.62, .26), (.82, .16)), ring=.40),
    'arrow': dict(arm=1, side=((.38, .20), (.70, .32)), tip=.10),
    'lace': dict(arm=1, side=((.26, .20), (.50, .34), (.74, .22)), ring=.26),
    'needle': dict(arm=1, side=((.80, .20),), plate=.10),
}
SIZES = {4: ('star', 'needle', 'arrow'), 6: ('star', 'arrow', 'plate', 'needle'), 8: ('plate', 'star', 'arrow'), 11: ('fern', 'lace', 'plate')}


def draw(shape, r, turn):
    n = (2 * r + 1) * BIG; im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); o = SHAPES[shape]; L = (r + .35) * BIG; thick = .9 if r == 4 else 1.0
    def at(x, y, a): return n / 2 + (x * math.cos(a) - y * math.sin(a)) * L, n / 2 + (x * math.sin(a) + y * math.cos(a)) * L
    def line(p, q, w):
        w *= BIG; d.line((*p, *q), fill=255, width=max(1, round(w)))
        for x, y in (p, q): d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)
    for k in range(6):
        a = turn + k * math.pi / 3; line(at(0, 0, a), at(1, 0, a), thick * 1.1)
        for x, l in o['side']:
            for s in (1, -1): line(at(x, 0, a), at(x + l * .5, s * l * .866, a), thick * .8)
        if 'tip' in o: x, y = at(1 - o['tip'], 0, a); w = o['tip'] * L; d.ellipse((x - w, y - w, x + w, y + w), fill=255)
        if 'ring' in o: line(at(o['ring'], 0, a), at(o['ring'] * .5, o['ring'] * .866, a), thick * .8)
    if 'plate' in o: d.polygon([at(o['plate'], 0, turn + k * math.pi / 3) for k in range(6)], fill=255)
    im = im.resize((2 * r + 1, 2 * r + 1), Image.BOX); return [min(15, round((v / 255) ** .75 * 15.5)) for v in im.getdata()]


if __name__ == '__main__':
    out = ['// Made by tools/snowflakes/make.py: how white each pixel of a snow crystal is, 0-15, two to a byte, the first one low.', '// Of each size several shapes, and of each shape 60 degrees in 8 steps.', '#pragma once', '#include <stdint.h>', '']
    pics = {}
    for r, names in SIZES.items():
        n = 2 * r + 1; room = (n * n + 1) // 2; out.append(f'static const uint8_t SNOW_{n}[{len(names)}][{STEPS}][{room}] = {{')
        for s in names:
            out.append(f'\t{{\t// {s}')
            for k in range(STEPS):
                v = draw(s, r, k * math.pi / 3 / STEPS); pics.setdefault((r, s), []).append(v); v = v + [0]; out.append('\t\t{ ' + ', '.join(str(v[i] | v[i + 1] << 4) for i in range(0, n * n, 2)) + ' },')
            out.append('\t},')
        out += ['};', '']
    open(sys.argv[1], 'w', newline='\n').write('\n'.join(out))
    if len(sys.argv) > 2:
        S = Image.new('RGB', (8 * 150 + 10, len(pics) * 150 + 10), (10, 14, 34))
        for j, ((r, s), P) in enumerate(pics.items()):
            for k, v in enumerate(P):
                n = 2 * r + 1; im = Image.new('L', (n, n)); im.putdata([q * 17 for q in v]); im = im.resize((n * 8, n * 8), Image.NEAREST); S.paste((225, 240, 255), (10 + k * 150, 10 + j * 150), im)
        S.save(sys.argv[2])
