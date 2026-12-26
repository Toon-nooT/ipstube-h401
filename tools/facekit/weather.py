"""The weather icons: python weather.py folder [sheet.png]

Three sets, drawn here: weather_paper hangs from threads, weather_tubes glows as the digits of a nixie tube do, and weather_line has one colour, which the clock
fills in. Each is 19 pictures as large as a display, with the weather in the upper half: below that the clock writes the temperatures and the date.
The names are those of OpenWeatherMap: https://openweathermap.org/weather-conditions. Needs what render/movies.py needs.
"""
import io
import math
import os
import struct
import sys
import tarfile
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'render'))
from paintings import W, H          # 270 x 480: twice as large as a display
from lettering import K, flat
from cinema import area, box, gaussian_filter, layer, line, on, oval

# What each has: sun or moon, how many clouds, and what comes out of them
KINDS = {'01': (True, 0, ''), '02': (True, 1, ''), '03': (False, 1, ''), '04': (False, 2, ''), '09': (False, 2, 'rain'), '10': (True, 1, 'rain'), '11': (False, 2, 'storm'), '13': (False, 1, 'snow'), '50': (False, 0, 'mist')}
NAMES = [k + t for k in KINDS for t in 'dn'] + ['unknown']


def star(x, y, r, q, inner=.42, n=5): return area(' '.join(('M' if k == 0 else 'L') + f'{x + (r if k % 2 == 0 else r * inner) * math.sin(math.pi * k / n):.1f} {y - (r if k % 2 == 0 else r * inner) * math.cos(math.pi * k / n):.1f}' for k in range(2 * n)) + 'Z', q)
def flake(x, y, r, q, w): return ''.join(line(f'M{x} {y} L{x + r * math.cos(a):.1f} {y + r * math.sin(a):.1f} ' + ' '.join(f'M{x + r * .6 * math.cos(a):.1f} {y + r * .6 * math.sin(a):.1f} L{x + r * .6 * math.cos(a) + r * .36 * math.cos(a + s):.1f} {y + r * .6 * math.sin(a) + r * .36 * math.sin(a + s):.1f}' for s in (-.9, .9)), q, w) for a in (math.pi * k / 3 + math.pi / 6 for k in range(6)))
def cloud(x, y, z): return f'M{x - 62 * z:.1f} {y + 26 * z:.1f} a{27 * z:.1f} {27 * z:.1f} 0 0 1 {5 * z:.1f} {-53 * z:.1f} a{38 * z:.1f} {38 * z:.1f} 0 0 1 {70 * z:.1f} {-13 * z:.1f} a{31 * z:.1f} {31 * z:.1f} 0 0 1 {47 * z:.1f} {27 * z:.1f} a{20 * z:.1f} {20 * z:.1f} 0 0 1 {-4 * z:.1f} {39 * z:.1f} Z'
def drop(x, y, r): return f'M{x} {y - r * 1.7} Q{x + r * 1.5} {y + r * .2} {x + r * .8} {y + r * .9} A{r * 1.13} {r * 1.13} 0 0 1 {x - r * .8} {y + r * .9} Q{x - r * 1.5} {y + r * .2} {x} {y - r * 1.7}Z'
def bolt(x, y, z): return f'M{x + 14 * z} {y - 34 * z} L{x - 18 * z} {y + 8 * z} H{x - 1 * z} L{x - 12 * z} {y + 42 * z} L{x + 22 * z} {y - 6 * z} H{x + 4 * z} Z'
def crescent(x, y, r): return f'M{x + r * .34:.1f} {y - r * .94:.1f} A{r} {r} 0 1 0 {x + r * .94:.1f} {y + r * .34:.1f} A{r * .78:.1f} {r * .78:.1f} 0 0 1 {x + r * .34:.1f} {y - r * .94:.1f}Z'
FALLS = ((84, 0), (120, 26), (156, 2), (190, 24))


def paper(name):
    """Cut from paper, each on a thread: a shadow, a light edge"""
    s = ''; night = name.endswith('n'); code = name[:2]
    def hang(xs, y): return ''.join(line(f'M{x} -4 V{y}', '9098b0', 1.6) for x in xs)
    def cut(d, q, edge, low=5): return area(d, '000000', f'opacity=".5" transform="translate({low} {low + 2})"') + area(d, edge) + f'<g transform="translate(135 130) scale(.955) translate(-135 -130)">{area(d, q)}</g>' if False else area(d, '05060c', f'opacity=".6" transform="translate({low} {low + 2})"') + area(d, q) + line(d, edge, 2.4)
    def sun(x, y, r): return hang((x,), y) + ''.join(area(f'M{x + r * 1.18 * math.cos(a - .13):.1f} {y + r * 1.18 * math.sin(a - .13):.1f} L{x + r * 1.66 * math.cos(a):.1f} {y + r * 1.66 * math.sin(a):.1f} L{x + r * 1.18 * math.cos(a + .13):.1f} {y + r * 1.18 * math.sin(a + .13):.1f}Z', q) for k in range(16) for a, q in ((math.tau * k / 16, ('f89030', 'f8b838')[k % 2]),)) + oval(x, y, r, r, 'f8c840') + oval(x - r * .16, y - r * .16, r * .78, r * .78, 'fcdc70')
    def moon(x, y, r): return hang((x,), y - r * .7) + cut(crescent(x, y, r), 'f4e8c0', 'fff8e0') + ''.join(hang((a,), b - 8) + star(a, b, c, 'f8d868') for a, b, c in ((x + r * .75, y - r * .3, 11), (x + r * .28, y + r * .1, 7)))
    if name == 'unknown': return hang((135,), 60) + cut(cloud(135, 128, 1.25), '8c94a8', 'b4bccc') + line('M118 112 q0 -20 18 -20 q18 0 18 18 q0 12 -18 18 v8', 'fbf8ee', 8) + oval(136, 152, 5, 5, 'fbf8ee')
    shines, clouds, falls = KINDS[code]; body = moon if night else sun; storm = falls == 'storm'; light, edge = ('8890a8', 'b0b8cc') if storm else ('f0f2f6', 'ffffff'); dark, dark_edge = ('5c6480', '7c86a4') if storm else ('b4c0d4', 'd0d8e6')
    if shines: s += body(135, 132, 58) if not clouds else body(184, 84 - 18 * bool(falls), 42)
    if falls == 'mist':
        s += body(135, 84, 36) if name else ''; return s + ''.join(cut(f'M{x} {y} q18 -13 36 0 t36 0 t36 0 t36 0 v13 q-18 13 -36 0 t-36 0 t-36 0 t-36 0Z', q, 'ffffff') + '' for x, y, q in ((52, 118, 'd4dae4'), (76, 152, 'b8c2d2'), (44, 186, 'dce0e8')))
    if clouds == 2: s += hang((186,), 60) + cut(cloud(180, 92, .82), dark, dark_edge)
    top = 112 if falls else 140
    if clouds: s += hang((98, 150), top - 30) + cut(cloud(122, top, 1.12), light, edge)
    for k, (x, y) in enumerate(FALLS):
        y += 172
        if falls == 'rain': s += line(f'M{x} {top + 28} V{y - 16}', '9098b0', 1.4) + cut(drop(x, y + 4, 10), '4aa0e0', '90ccf4', 3)
        if falls == 'snow': s += line(f'M{x} {top + 28} V{y - 14}', '9098b0', 1.4) + flake(x, y + 6, 17, 'e8f4ff', 3.4)
    if storm: s += line(f'M136 {top + 28} V166', '9098b0', 1.4) + cut(bolt(136, 196, 1.02), 'f8c830', 'fff0a0') + ''.join(line(f'M{x} {top + 28} V{y - 14}', '9098b0', 1.4) + cut(drop(x, y, 9), '4aa0e0', '90ccf4', 3) for x, y in ((84, 176), (190, 190)))
    return s


def strokes(name, c):
    """As lines: c has the colours for sun, moon, cloud, cloud behind, rain, snow, lightning, mist. What's in front hides what's behind."""
    night = name.endswith('n'); code = name[:2]; w = 7; L = []
    def put(d, q, hides=None): L.append((d, c[q], hides))
    if name == 'unknown': put(cloud(135, 128, 1.25), 'cloud'); put('M118 112 q0 -20 18 -20 q18 0 18 18 q0 12 -18 18 v6 M136 148 v1', 'sun'); return L
    shines, clouds, falls = KINDS[code]
    def sun(x, y, r): put(f'M{x - r} {y} a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0', 'sun'); put(' '.join(f'M{x + r * 1.38 * math.cos(a):.1f} {y + r * 1.38 * math.sin(a):.1f} L{x + r * 1.74 * math.cos(a):.1f} {y + r * 1.74 * math.sin(a):.1f}' for a in (math.tau * k / 8 for k in range(8))), 'sun')
    def moon(x, y, r): put(crescent(x, y, r), 'moon')
    body = moon if night else sun
    if shines: body(135, 130, 46 if not night else 62) if not clouds else body(188, 84 - 18 * bool(falls), 30 if not night else 42)
    if falls == 'mist': body(135, 78, 27 if not night else 36); [put(f'M{x} {y} q17 -14 34 0 t34 0 t34 0 t34 0', 'mist') for x, y in ((66, 138), (46, 166), (78, 194))]; return L
    if clouds == 2: put(cloud(182, 88, .78), 'back')
    top = 110 if falls else 136
    if clouds: put(cloud(120, top, 1.1), 'cloud', cloud(120, top, 1.24))
    for k, (x, y) in enumerate(FALLS):
        y += 164
        if falls == 'rain': put(f'M{x + 5} {y - 8} L{x - 7} {y + 22}', 'rain')
        if falls == 'snow': put(' '.join(f'M{x + 14 * math.cos(a):.1f} {y + 8 + 14 * math.sin(a):.1f} L{x - 14 * math.cos(a):.1f} {y + 8 - 14 * math.sin(a):.1f}' for a in (math.pi / 6, math.pi / 2, math.pi * 5 / 6)), 'snow')
    if falls == 'storm': put('M146 156 L118 188 H142 L126 222', 'bolt'); [put(f'M{x + 5} {y - 8} L{x - 7} {y + 22}', 'rain') for x, y in ((84, 166), (190, 170))]
    return L


def tubes(name):
    """Bent glass with a glow in it"""
    A = flat('000000'); q = dict(sun='ff9a30', moon='ffd9a0', cloud='ff6a20', back='b04818', rain='40a8ff', snow='bfe6ff', bolt='ffe860', mist='ff8a48')
    for d, colour, hides in strokes(name, q):
        if hides: A = on(A, area(hides, '000000'))
        G = layer(line(d, colour, 8))[..., :4]; a = G[..., 3:]; rgb_ = G[..., :3] * a
        for r, much in ((11, .75), (4.5, .7)): A = 1 - (1 - A) * (1 - np.clip(np.stack([gaussian_filter(rgb_[..., k], r * K) for k in range(3)], -1) * much * 2, 0, 1))
        A = on(A, line(d, colour, 7) + line(d, 'fff4e0', 2.6, 'opacity=".85"'))
    return A


def lines(name):
    A = flat('000000')
    for d, colour, hides in strokes(name, dict.fromkeys(('sun', 'moon', 'cloud', 'back', 'rain', 'snow', 'bolt', 'mist'), 'ffffff')):
        A = on(A, (area(hides, '000000') if hides else '') + line(d, colour, 6.4))
    return A


SETS = {'weather_paper': (lambda n: on(flat('000000'), paper(n)), 4), 'weather_tubes': (tubes, 4), 'weather_line': (lines, 1)}


def four(I, soft=False):
    """16 colours, as 4 bits a pixel: all icons are in memory at once, and the live faces need room there too. """
    a = np.asarray(I).reshape(-1, 3); c, n = np.unique(a // 6 * 6 + 3, axis=0, return_counts=True); k = c.max(1) > 24; c = np.repeat(c[k], np.ceil(n[k] ** .6).astype(int), 0)        # Of what there's little, such as a flash of lightning, more counts
    pal = np.asarray(Image.fromarray(c[None].astype('u1')).quantize(15, Image.Quantize.MEDIANCUT, kmeans=6).getpalette()[:45]).tolist(); P = Image.new('P', (1, 1)); P.putpalette([0, 0, 0] + pal + [0] * (768 - 3 - len(pal))); return I.quantize(palette=P, dither=Image.Dither.FLOYDSTEINBERG if soft else Image.Dither.NONE)


def bmp4(q):
    """Pillow writes 16 colours with 8 bits"""
    w, h = q.size; row = (w + 1) // 2; pad = -row % 4; pal = (q.getpalette() + [0] * 48)[:48]; a = np.asarray(q); a = np.pad(a, ((0, 0), (0, w % 2)))[::-1]; body = b''.join(bytes(r[0::2] << 4 | r[1::2]) + bytes(pad) for r in a.astype('u1'))
    head = struct.pack('<2sIHHI', b'BM', 118 + len(body), 0, 0, 118) + struct.pack('<IiiHHIIiiII', 40, w, h, 1, 4, 0, len(body), 2835, 2835, 16, 16); return head + b''.join(bytes((pal[i * 3 + 2], pal[i * 3 + 1], pal[i * 3], 0)) for i in range(16)) + body


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); rows = []
    for name, (how, bits) in SETS.items():
        ims = [Image.fromarray((np.clip(how(n).reshape(H, K, W, K, 3).mean((1, 3)), 0, 1) * 255).round().astype('u1')).resize((135, 240), Image.LANCZOS) for n in NAMES]; rows.append(ims)
        with tarfile.open(os.path.join(out, name + '.tar.gz'), 'w:gz', format=tarfile.USTAR_FORMAT, compresslevel=9) as t:
            for n, I in zip(NAMES, ims):
                b = io.BytesIO(); I.convert('L').point(lambda v: 255 * (v > 110)).convert('1').save(b, 'BMP') if bits == 1 else b.write(bmp4(four(I, name == 'weather_tubes'))); i = tarfile.TarInfo(n + '.bmp'); i.size = len(b.getvalue()); t.addfile(i, io.BytesIO(b.getvalue()))
        print(name, os.path.getsize(os.path.join(out, name + '.tar.gz')) // 1024, 'KB', flush=True)
    if len(sys.argv) > 2:
        S = Image.new('RGB', (10 * 139 + 4, len(rows) * 2 * 134 + 4), (40, 40, 44))
        for r, ims in enumerate(rows):
            for k, I in enumerate(ims): S.paste(I.crop((0, 0, 135, 130)), (4 + k % 10 * 139, 4 + (r * 2 + k // 10) * 134))
        S.save(sys.argv[2])


if __name__ == '__main__': main()
