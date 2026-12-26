"""Faces in the manner of kinds of films, pop art and other waves in art: python cinema.py out-folder [face ...]

All drawn here. No titles, names, logos or stills: each only has what everybody knows such a film or picture by. Needs what lettering.py needs,
and resvg_py.
"""
import io
import math
import os
import random
import sys
import numpy as np
import resvg_py
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
from paintings import digit, rgb, W, H, NAMES
from lettering import K, done, flat, lay, mask, nr, paper, shift

Y, X = np.mgrid[0:H * K, 0:W * K] / K


# ---- Drawing ----

def layer(body, defs=''):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{defs}</defs>{body}</svg>'; return np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=s, width=W * K, height=H * K)))).convert('RGBA'), float) / 255
def on(A, body, defs=''): L = layer(body, defs); return A * (1 - L[..., 3:]) + L[..., :3] * L[..., 3:]
def line(d, q, w, extra=''): return f'<path d="{d}" fill="none" stroke="#{q}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def area(d, q, extra=''): return f'<path d="{d}" fill="{q if q.startswith("url") else "#" + q}" {extra}/>'
def oval(x, y, rx, ry, q, extra=''): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{q if q.startswith("url") else "#" + q}" {extra}/>'
def box(x, y, w, h, q, r=0, extra=''): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{q if q.startswith("url") else "#" + q}" {extra}/>'
def fade(name, *stops, across=False, extra=''): return f'<linearGradient id="{name}" x1="0" y1="0" x2="{1 if across else 0}" y2="{0 if across else 1}" {extra}>' + ''.join(f'<stop offset="{a}" stop-color="#{q[:6]}" stop-opacity="{int(q[6:] or "ff", 16) / 255:.2f}"/>' for a, q in stops) + '</linearGradient>'
def glow(name, *stops): return f'<radialGradient id="{name}">' + ''.join(f'<stop offset="{a}" stop-color="#{q[:6]}" stop-opacity="{int(q[6:] or "ff", 16) / 255:.2f}"/>' for a, q in stops) + '</radialGradient>'
def cast(A, M, dx, dy, blur, much): return A * (1 - much * gaussian_filter(shift(M, dx, dy).astype(float), blur * K))[..., None]
def smooth(P): return 'M' + f'{(P[0][0] + P[-1][0]) / 2:.1f} {(P[0][1] + P[-1][1]) / 2:.1f}' + ''.join(f' Q{a[0]:.1f} {a[1]:.1f} {(a[0] + b[0]) / 2:.1f} {(a[1] + b[1]) / 2:.1f}' for a, b in zip(P, P[1:] + P[:1])) + 'Z'


def splash(r, x, y, R, q, drips=2, way=None, drops=16):
    """Something red that landed: a blot, what flew off it, and what runs down"""
    s = area(smooth([(x + R * r.uniform(.62, 1.28) * math.cos(t), y + R * r.uniform(.62, 1.28) * math.sin(t)) for t in (math.tau * k / 15 for k in range(15))]), q)
    for _ in range(drops):
        t = r.uniform(0, math.tau) if way is None else way + r.gauss(0, .5); d = R * r.uniform(1.2, 3.1); c = R * r.uniform(.05, .20) * (1.5 - d / R / 3.4); px, py = x + d * math.cos(t), y + d * math.sin(t); s += f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{c * 1.7:.1f}" ry="{c:.1f}" transform="rotate({math.degrees(t):.0f} {px:.1f} {py:.1f})" fill="#{q}"/>'
    for _ in range(drips): a, l, w = x + r.uniform(-.6, .6) * R, R * r.uniform(1.4, 3.4), R * r.uniform(.10, .17); s += area(f'M{a - w * 1.8:.1f} {y} Q{a - w:.1f} {y + l * .4:.1f} {a - w:.1f} {y + l:.1f} A{w:.1f} {w * 1.5:.1f} 0 0 0 {a + w:.1f} {y + l:.1f} Q{a + w:.1f} {y + l * .4:.1f} {a + w * 1.8:.1f} {y}Z', q)
    return s


# ---- Films ----

def katana(name, o):
    """Yellow, a black stripe down the side, and a sword that goes right through"""
    r = random.Random(name + 'sword'); A = paper(flat('f8d010'), .05); A = on(A, box(236, 0, 9, H, '141210') + box(251, 0, 4, H, '141210')); M = mask(name, 'Anton', 196, 350); M = shift(M, -8, 0); up = nr(name) % 2 == 0; a, b = ((-30, 350), (300, 176)) if up else ((-30, 176), (300, 350)); t = math.atan2(b[1] - a[1], b[0] - a[0]); side = (X - a[0]) * -math.sin(t) + (Y - a[1]) * math.cos(t)
    high, low = np.roll(M & (side < 0), (int(-7 * K), int((7 if up else -7) * K)), (0, 1)), np.roll(M & (side >= 0), (int(7 * K), int((-7 if up else 7) * K)), (0, 1)); lay(A, high | low, '161214')
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); red = splash(r, mid[0] + r.uniform(-30, 30), mid[1] + r.uniform(-14, 14), 21, 'c01018', 3) + splash(r, 60 + r.uniform(-10, 20), 398, 13, 'c01018', 1) + splash(r, 196, 86 + r.uniform(-10, 20), 10, 'c01018', 1, drops=10)
    for _ in range(26): u = r.uniform(.1, .95); d = r.gauss(0, 30); c = r.uniform(1, 4.4); red += oval(a[0] + (b[0] - a[0]) * u - d * math.sin(t), a[1] + (b[1] - a[1]) * u + d * math.cos(t), c, c * r.uniform(.7, 1), 'c01018')
    blade = f'<g transform="translate({mid[0]:.1f} {mid[1]:.1f}) rotate({math.degrees(t):.2f})">' + area('M-92 -6.5 Q40 -13 158 -4 Q150 6 134 8 Q30 1.5 -92 6.5Z', '4c5058') + area('M-92 -5 Q40 -11.5 155 -3.4 Q146 4 132 6.6 Q30 0 -92 5Z', 'url(#s)') + line('M-90 2.2 Q30 -3 138 3.6', 'ffffff', 1.6, 'opacity=".9"') + area('M20 -9 Q70 -10 112 -6 L104 4 Q60 0 26 0Z', 'c01018', 'opacity=".85"') + box(-101, -15, 9, 30, '241c18', 3) + box(-99, -13, 3, 26, 'c89838', 1.5) + box(-176, -7.5, 76, 15, '241c18', 5) + ''.join(area(f'M{-166 + k * 13} -7.5 l6 7.5 l-6 7.5 l-6 -7.5z', 'e8dcc0') for k in range(5)) + '</g>'
    return done(on(A, red + blade, fade('s', (0, '8c949c'), (.45, 'f4f8fa'), (1, 'b4bcc4'))))


def monolith(name, o):
    """The sun comes up behind something black, and nobody knows what it is"""
    r = random.Random(name + 'stars'); A = flat('020308'); s = ''.join(oval(r.uniform(0, W), r.uniform(0, H), c, c, 'ffffff', f'opacity="{r.uniform(.3, 1):.2f}"') for c in (r.uniform(.5, 1.5) for _ in range(130)))
    A = on(A, s + oval(W / 2, 212, 250, 250, 'url(#g)') + oval(W / 2, 212, 132, 132, 'url(#h)'), glow('g', (0, 'ffb040'), (.35, 'c0501ca0'), (.7, '50183050'), (1, '00000000')) + glow('h', (0, 'fffbe8'), (.62, 'ffe48c'), (.9, 'ffb040'), (1, 'ff902000')))
    A = on(A, f'<circle cx="{W / 2}" cy="900" r="500" fill="#0a1830"/><circle cx="{W / 2}" cy="900" r="500" fill="url(#p)"/>' + f'<circle cx="{W / 2}" cy="900" r="500" fill="none" stroke="#dff2ff" stroke-width="3"/><circle cx="{W / 2}" cy="900" r="505" fill="none" stroke="#58a8f0" stroke-width="7" opacity=".45"/>', glow('p', (0, '081020'), (.94, '0c2244'), (.985, '3c84c8'), (1, 'a8dcff')))
    M = mask(name, 'archivoblack', 176, 300); M = shift(M, 0, -26); D = edt(M) / K; lay(A, M, '050508'); lit = M & (D < 2.6) & (Y < 260); A[lit] = rgb('ffdc90'); return done(A)


def carpet(name, o):
    """A corridor where you'd rather not ride your tricycle"""
    a, b, c, d, e, f = o['prints'][nr(name) % len(o['prints'])]; M = digit(name, 'Anton', 246, 430); s = 40.0; h = s * math.sqrt(3) / 2; A = flat(a); q = X * 1.0; j = np.round(Y / h).astype(int); best = np.full(X.shape, 1e9); cx, cy = np.zeros_like(X), np.zeros_like(X)
    for dj in (-1, 0, 1):
        jj = j + dj; off = (jj % 2) * s / 2; i = np.round((X - off - 15) / s); px, py = i * s + off + 15, jj * h; dist = (X - px) ** 2 + (Y - py) ** 2; m = dist < best; best = np.where(m, dist, best); cx, cy = np.where(m, px, cx), np.where(m, py, cy)
    u, v = np.abs(X - cx), np.abs(Y - cy); hexa = np.maximum(u, u / 2 + v * math.sqrt(3) / 2) / (s / 2); inside = M[np.clip(cy, 0, H - 1).astype(int), np.clip(cx, 0, W - 1).astype(int)] > .5
    for lim, out_, in_ in ((1.1, a, d), (.86, b, e), (.62, c, f), (.34, a, d)): m = hexa < lim; lay(A, m & ~inside, out_); lay(A, m & inside, in_)
    door = (u < 3.4) & (Y < cy) & (hexa < .9) & (hexa > .34); lay(A, door & ~inside, c); lay(A, door & inside, f); return done(paper(A, .10))


def moon(name, o):
    """Somebody has to go home, and it's a long way by bicycle"""
    r = random.Random(name + 'moon'); A = on(flat('0c1840'), box(0, 0, W, H, 'url(#n)') + ''.join(oval(r.uniform(0, W), r.uniform(0, 360), c, c, 'ffffff', f'opacity="{r.uniform(.4, 1):.2f}"') for c in (r.uniform(.6, 1.7) for _ in range(70))) + oval(W / 2, 200, 200, 200, 'url(#g)') + oval(W / 2, 200, 132, 132, 'f8efcc') + ''.join(oval(W / 2 + x, 196 + y, c, c * .92, 'ead9a6') for x, y, c in ((-84, -30, 17), (-60, -78, 10), (88, -34, 13), (70, 62, 18), (-78, 52, 12), (20, -104, 11), (98, 20, 8))), fade('n', (0, '081030'), (.7, '24408c'), (1, '4868a8')) + glow('g', (0, 'f8efcc'), (.66, 'f8efccb0'), (1, 'f8efcc00')))
    M = mask(name, 'chango', 146, 190); M = shift(M, 0, -64); lay(A, M, '243c80'); s = ''
    for z, q in ((0, '182858'), (1, '080e24')):
        x = -20
        while x < W + 20: h = r.uniform(50, 110) - z * 16; w = r.uniform(26, 44); y = H - 30 + z * 26; s += area(f'M{x} {y - h:.0f}' + ''.join(f' L{x + w * (k + 1) / 8:.1f} {y - h + h * (k + 1) / 4.4:.1f} l{-w * .10:.1f} 0' for k in range(4)) + f' V{H} H{x - w / 2:.1f} V{y}' + ''.join(f' L{x - w * (4 - k) / 8:.1f} {y - h + h * (4 - k) / 4.4:.1f} l{w * .10:.1f} 0' for k in range(4)) + 'Z', q); x += w * .8
    e = -1 if nr(name) % 2 else 1; q = '060a1c'; g = f'<g transform="translate({W / 2 + e * 34} 346) scale({e * 1.15} 1.15) rotate(-9)">' + ''.join(f'<circle cx="{x}" cy="14" r="13" fill="none" stroke="#{q}" stroke-width="3"/>' for x in (-20, 24)) + line('M-20 14 L-8 -8 L16 -8 L4 14 L-20 14 M4 14 L-10 -14 M24 14 L15 -13 L21 -17', q, 3.2) + area('M-14 -16 h11 v4 h-11z', q) + area('M-12 -16 Q-14 -34 -2 -40 L6 -36 Q2 -26 12 -20 L20 -17 L18 -13 Q4 -16 -2 -26 Q-4 -20 2 -13 L6 6 L10 13 L4 14 L-3 -8Z', q) + oval(5, -46, 6.8, 7.4, q) + area('M-3 -46 q0 -10 9 -9 l6 5 h-6z', q) + box(21, -30, 17, 14, q, 2) + oval(30, -32, 6.4, 6, q) + '</g>'; return done(on(A, s + g, ''))


def drain(name, o):
    """A wet street, a paper boat, and a balloon that nobody holds"""
    r = random.Random(name + 'rain'); A = on(flat('5c6c74'), box(0, 0, W, H, 'url(#f)') + ''.join(box(x, y, w, 340 - y, q) for x, w, y, q in ((-10, 70, 120, '56666e'), (200, 80, 90, '56666e'), (56, 40, 190, '606f76'), (160, 50, 170, '606f76'))) + box(0, 330, W, 36, '7c888c') + box(0, 330, W, 4, '98a4a6') + box(0, 366, W, 26, '48545a') + box(0, 392, W, 90, 'url(#r)') + area('M64 372 q0 -12 12 -12 h118 q12 0 12 12 v34 q0 6 -6 6 h-130 q-6 0 -6 -6z', '3a444a') + area('M72 376 q0 -8 8 -8 h110 q8 0 8 8 v28 h-126z', '05070a') + ''.join(oval(135 + e * 11, 388, 3.6, 4.2, 'ffc820') + oval(135 + e * 11, 388, 1.4, 3.0, '301000') for e in (-1, 1)), fade('f', (0, '94a4a8'), (.7, 'b8c4c4')) + fade('r', (0, '2c363c'), (1, '66767c')))
    A = on(A, line('M135 296 q-10 30 3 56 t-3 36', 'f0e8e0', 1.8) + area('M135 292 C62 250 26 190 26 134 A109 112 0 0 1 244 134 C244 190 208 250 135 292Z', 'url(#b)') + area('M122 302 h26 l-13 -14z', 'a00c14') + f'<ellipse cx="74" cy="84" rx="15" ry="32" transform="rotate(34 74 84)" fill="#ffffff" opacity=".55"/>', '<radialGradient id="b" cx=".36" cy=".28" r=".85"><stop offset="0" stop-color="#ff5a50"/><stop offset=".45" stop-color="#d8141c"/><stop offset="1" stop-color="#7c0810"/></radialGradient>')
    M = mask(name, 'AlfaSlabOne', 124, 158); M = shift(M, 0, -101); lay(A, M, 'fff2e8'); boat = '<g transform="translate(212 440) rotate(-7)">' + area('M-34 -8 L34 -8 L22 14 H-22Z', 'f4f0e4') + area('M0 -34 L18 -8 H-18Z', 'ffffff') + area('M0 -34 L18 -8 H0Z', 'd4d0c4') + area('M-34 -8 L0 -8 L-22 14Z', 'dcd8cc') + '</g>'
    return done(on(A, boat + ''.join(line(f'M{x:.0f} {y:.0f} l-4 {l:.0f}', 'eaf4f6', 1.3, f'opacity="{r.uniform(.25, .7):.2f}"') for x, y, l in ((r.uniform(0, W), r.uniform(-20, H), r.uniform(16, 38)) for _ in range(100)))))


def noir(name, o):
    """A town in black and white, where only one thing has a colour"""
    r = random.Random(name + 'town'); s = box(0, 0, W, H, '08080a') + oval(200 if nr(name) % 2 else 64, 74, 46, 46, 'f4f4f4')
    for x, w, y, lit in ((-6, 62, 118, 0), (50, 40, 176, 1), (84, 34, 220, 0), (156, 36, 206, 1), (186, 44, 150, 0), (224, 60, 96, 1)):
        q, p = ('f4f4f4', '0a0a0c') if lit else ('0a0a0c', 'f4f4f4'); s += box(x, y, w, H, q) + (line(f'M{x} {y} v{H}', 'f4f4f4', 2.2) if not lit else '')
        for j in range(int((H - y) / 24)):
            for i in range(int(w / 15)): s += box(x + 6 + i * 15, y + 12 + j * 24, 7.5, 13, p) if r.random() < .52 else ''
    A = on(flat('08080a'), s); M = mask(name, 'bowlbyone', 196, 300); A = lay(A, edt(~M) / K < 6, '050506'); lay(A, M, 'e01020'); return done(on(A, ''.join(line(f'M{x:.0f} {y:.0f} l-9 {l:.0f}', 'ffffff', w, 'opacity=".85"') for x, y, l, w in ((r.uniform(-10, W + 20), r.uniform(-30, H), r.uniform(24, 60), r.uniform(1.0, 2.2)) for _ in range(70)))))


def hotel(name, o):
    """All of it pink, and all of it exactly in the middle"""
    wall, light, dark, sky, ink = o['prints'][nr(name) % len(o['prints'])]; s = box(0, 0, W, H, 'url(#k)') + area('M-10 170 L50 84 L96 150 L150 60 L210 146 L240 104 L290 170 V260 H-10Z', 'ffffff', 'opacity=".5"')
    s += box(20, 128, 230, 352, wall) + area('M10 130 L34 84 H236 L260 130Z', dark) + box(8, 126, 254, 9, light) + box(96, 52, 78, 34, wall) + area('M88 54 L104 26 H166 L182 54Z', dark) + line('M135 26 V6', dark, 3) + area('M135 6 l20 6 l-20 7z', ink) + box(88, 50, 94, 6, light)
    for x in (52, 86, 184, 218): s += box(x - 9, 94, 18, 24, light, 9) + box(x - 6, 98, 12, 20, 'fff0c0', 6)
    s += ''.join(box(135 + e * 18 - 7, 62, 14, 20, 'fff0c0', 7) for e in (-1, 0, 1))
    for y in range(150, 440, 44):
        for e in (-1, 1): x = 135 + e * 98; s += box(x - 11, y, 22, 30, light, 2) + box(x - 8, y + 3, 16, 24, 'fff0c0' if (y // 44 + e) % 3 else '9cb4c4', 1) + box(x - .8, y + 3, 1.6, 24, light) + box(x - 13, y + 29, 26, 4, dark, 1)
    s += box(58, 146, 154, 268, light, 8) + box(63, 151, 144, 258, ink, 6) + box(67, 155, 136, 250, 'fff6e6', 4) + box(20, 430, 230, 5, light) + box(112, 436, 46, 50, dark, 0) + area('M112 446 a23 20 0 0 1 46 0z', light) + box(134, 440, 2, 44, light) + ''.join(box(135 + e * 66 - 22, 444, 44, 36, 'fff0c0', 3) + box(135 + e * 66 - 1, 444, 2, 36, light) for e in (-1, 1))
    A = on(flat(sky), s, fade('k', (0, sky), (1, 'fdf0e0'))); M = mask(name, 'bevan', 116, 196); M = shift(M, 0, 40); return done(paper(lay(A, M, ink), .03))


def trails(name, o):
    """Red lights that went by, faster than they should"""
    r = random.Random(name + 'ride'); s = box(0, 0, W, H, 'url(#n)')
    for _ in range(46): x, w, y = r.uniform(-20, W), r.uniform(14, 34), r.uniform(20, 260); s += box(x, y, w, 330 - y, '10162c') + ''.join(box(x + 3 + i * 6, y + 6 + j * 10, 3, 4, r.choice(('48c8e8', 'f8c860', '48c8e8', 'e84c90')), 0, f'opacity="{r.uniform(.3, .9):.2f}"') for j in range(int((330 - y) / 10)) for i in range(int(w / 7)) if r.random() < .28)
    A = on(flat('04060e'), s + box(0, 326, W, 160, 'url(#g)'), fade('n', (0, '0a0818'), (.7, '3c1440')) + fade('g', (0, '1c1028'), (1, '050408'))); A = A * .62; M = mask(name, 'racingsansone', 200, 300).astype(float); streak = np.zeros_like(M); e = 1 if nr(name) % 2 else -1; band = np.random.default_rng(nr(name)).random(H * K // 9 + 1).repeat(9)[:H * K, None] * .75 + .25
    for k in range(1, 60): streak = np.maximum(streak, np.roll(M, e * k * 2 * K, 1) * (1 - k / 60) ** 1.3)
    streak *= band; out = gaussian_filter(M, 9 * K); near = gaussian_filter(M, 2.2 * K); core = np.clip(edt(M > .5) / K / 7, 0, 1)
    A = A + streak[..., None] * rgb('f01828') * .85 + out[..., None] * rgb('ff1030') * .9 + near[..., None] * rgb('ff2838') * .5; A = np.where((M > .5)[..., None], rgb('ff2030') + (rgb('fff0e0') - rgb('ff2030')) * core[..., None] ** 1.5, A); return done(A)


def dunes(name, o):
    """Sand as far as you see, two moons, and something that stands there since long before us"""
    a, b, c, d, ink = o['prints'][nr(name) % len(o['prints'])]; r = random.Random(name + 'sand'); A = on(flat(a), box(0, 0, W, H, 'url(#s)') + oval(196, 84, 58, 58, 'fff0cc', 'opacity=".9"') + oval(84, 54, 19, 19, 'fff0cc', 'opacity=".6"') + area('M-10 300 Q60 262 130 290 T290 270 V480 H-10Z', b), fade('s', (0, a), (.66, 'f8d8a0')))
    M = mask(name, 'Anton', 186, 330); M = shift(M, 0, -22); G = 1 - .30 * (Y / H); A = cast(A, M, 10, 6, 7, .25); A = np.where(M[..., None], rgb(ink) * (1.25 - .5 * X / W)[..., None], A); lit = M & (np.roll(~M, 3 * K, 1) | np.roll(~M, 3 * K, 0)); A = np.where((lit & (X < 250))[..., None], A * .5 + rgb('f8b868') * .5, A)
    k = r.uniform(-16, 16); s = area(f'M-10 {388 + k:.0f} Q70 {350 + k:.0f} 150 {382 + k:.0f} Q210 {404 + k:.0f} 290 {360 + k:.0f} V490 H-10Z', c) + area(f'M-10 {388 + k:.0f} Q70 {350 + k:.0f} 150 {382 + k:.0f} Q96 {410 + k:.0f} 120 490 H-10Z', d) + area('M-10 452 Q90 410 190 446 Q236 460 290 440 V490 H-10Z', b) + area('M-10 452 Q90 410 190 446 Q130 466 150 490 H-10Z', d)
    for q in range(3): x = 206 + q * 15; y = 424 - q * 3 + (4 if q == 1 else 0) + 14; s += area(f'M{x - 5} {y} Q{x - 6} {y - 17} {x} {y - 21} Q{x + 6} {y - 17} {x + 5} {y}Z', '281410') + oval(x, y - 21, 3.2, 3.6, '281410')
    return done(paper(on(A, s), .05))


# ---- Waves in art ----

def halftone(grey, cell=7.0, a=.4):
    """A photo as dots of black"""
    u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); d = np.hypot((u % cell) - cell / 2, (v % cell) - cell / 2); return d < np.sqrt(np.clip(1 - grey, 0, 1)) * cell * .70


def cafe(name, o):
    """Paris, 1960: a street from the hand, in black and white, and letters as large as they go"""
    ink, bg = o['prints'][nr(name) % len(o['prints'])]; e = 1 if nr(name) % 2 else -1; s = box(0, 0, W, H, 'e4e4e4') + area('M0 40 L96 150 V400 L0 470Z', '8c8c8c') + area('M270 0 L176 140 V400 L270 460Z', '6c6c6c') + box(96, 190, 80, 200, 'd0d0d0')
    for k in range(5): f = .5 + k * .14; s += area(f'M{8 + k * 18} {76 + k * 22} l11 {12} v{44 - k * 4} l-11 -8z', '282828') + area(f'M{8 + k * 18} {190 + k * 14} l11 {8} v{50 - k * 5} l-11 -3z', '282828') + area(f'M{262 - k * 17} {58 + k * 24} l-11 {14} v{46 - k * 4} l11 -10z', '1c1c1c') + area(f'M{262 - k * 17} {180 + k * 16} l-11 {9} v{52 - k * 5} l11 -4z', '1c1c1c')
    s += line('M135 330 V120', '3c3c3c', 2) + area('M118 330 L131 196 L133 120 h4 L139 196 L152 330 h-8 q-9 -30 -18 0z', '585858') + area('M0 400 L96 384 H176 L270 400 V480 H0Z', 'a4a4a4') + ''.join(line(f'M{x} 480 L{135 + (x - 135) * .3:.0f} 392', '7c7c7c', 1.6) for x in range(-90, 380, 34))
    s += area('M-6 318 L92 300 V332 L-6 356Z', '181818') + ''.join(area(f'M{-6 + k * 20} {318 - k * 3.7:.0f} l10 -1.8 v{34 - k:.0f} l-10 2.4z', 'f4f4f4') for k in range(5)) + oval(214, 420, 34, 8, '141414') + line('M214 420 V462 M196 466 h36', '141414', 4) + oval(206, 414, 8, 3, 'f4f4f4') + box(200, 404, 12, 10, 'f4f4f4', 2)
    g = layer(s)[..., 0]; g = np.clip((gaussian_filter(g, 1.2 * K) - .48) * 1.5 + .52, .04, .97); A = flat(bg); lay(A, halftone(g, 7), '16161a'); M = mask(name, 'Anton', 190, 312); M = shift(M, e * 14, 8); far = edt(~M) / K; lay(A, far < 5, bg); return done(paper(lay(A, M, ink), .05))


def four(name, o):
    """One print, four times over, and the colours never where they should be"""
    A = flat('ffffff'); M = mask(name, 'bowlbyone', 232, 400); D = edt(M) / K; Q = o['prints'][nr(name) % len(o['prints'])]; r = np.random.default_rng(nr(name)); worn = gaussian_filter(r.random(M.shape), 1.4 * K); worn = (worn - worn.mean()) / worn.std()
    for z, (bg, a, b) in enumerate(Q): m = ((X >= W / 2) == bool(z & 1)) & ((Y >= H / 2) == bool(z & 2)); lay(A, m, bg); lay(A, m & shift(M, 7, 6), b); lay(A, m & M, a)
    edge = (np.abs(shift(M, 3, -3).astype(float) - gaussian_filter(shift(M, 3, -3).astype(float), 2.4 * K)) > .24); lay(A, edge & (worn > -1.1), '181418'); lay(A, (np.abs(X - W / 2) < 2.5) | (np.abs(Y - H / 2) < 2.5), 'f8f4ea'); return done(paper(A, .06))


def brush(name, o):
    """A stroke of paint as a comic draws it: with an outline, on dots"""
    bg, dot, ink, dark = o['prints'][nr(name) % len(o['prints'])]; A = flat(bg); u, v = (X + Y) * .7071, (Y - X) * .7071; lay(A, np.hypot(u % 13 - 6.5, v % 13 - 6.5) < 4.3, dot); M = mask(name, 'knewave', 226, 340); r = np.random.default_rng(nr(name) + 2); D = edt(M) / K; far = edt(~M) / K; rough = gaussian_filter(r.random(M.shape), (2 * K, 10 * K)); rough = (rough - rough.mean()) / rough.std(); body = far < 4 + 1.2 * rough
    lay(A, edt(~shift(body, 9, 10)) / K < 1, '181418'); lay(A, edt(~body) / K < 5.5, '181418'); lay(A, body, ink); grain = gaussian_filter(r.random(M.shape), (1.0 * K, 26 * K)); grain = (grain - grain.mean()) / grain.std(); lay(A, body & (D > 3) & (grain > 1.25), '181418'); lay(A, body & (grain < -1.35) & (D > 4), dark); s = random.Random(name + 'drops'); blobs = ''.join(oval(x, y, c + 4, c + 4, '181418') + oval(x, y, c, c, ink) for x, y, c in ((s.uniform(18, W - 18), s.choice((s.uniform(16, 56), s.uniform(424, 464))), s.uniform(4, 9)) for _ in range(9))); return done(on(A, blobs))


ROWS = {'0': '01110 11011 11011 11011 11011 11011 01110', '1': '00110 01110 00110 00110 00110 00110 01111', '2': '01110 11011 00011 00110 01100 11000 11111', '3': '11110 00011 00011 01110 00011 00011 11110', '4': '00011 00111 01111 11011 11111 00011 00011', '5': '11111 11000 11110 00011 00011 11011 01110', '6': '01110 11000 11000 11110 11011 11011 01110', '7': '11111 00011 00011 00110 00110 01100 01100', '8': '01110 11011 11011 01110 11011 11011 01110', '9': '01110 11011 11011 01111 00011 00011 01110', 'colon': '00000 00100 00100 00000 00100 00100 00000', 'am': '01110 11011 11111 11011 10001 11011 10101', 'pm': '11110 11011 11110 11000 10001 11011 10101', 'space': '00000 ' * 7}


def shelf(name, o):
    """Tins, and more tins, as in a shop: some of them are tomato"""
    a, b = o['prints'][nr(name) % len(o['prints'])]; G = ROWS[name].split(); n, m = 7, 9; w, h = W / n, H / m; s = box(0, 0, W, H, '5c5048')
    for j in range(m):
        s += box(0, (j + 1) * h - 3, W, 3, '8c7a68')
        for i in range(n):
            x, y = i * w + 2, j * h + 2; c, g = w - 3, h - 5; q = a if 0 < i < 6 and 0 < j < 8 and G[j - 1][i - 1] == '1' else b; s += box(x, y + 3, c, g - 3, 'fff8ec' if q == a else 'dcd4c4', 3) + box(x, y + 6, c, g - 8, q) + box(x, y + g * .60, c, g * .15, 'fff8ec' if q == a else 'dcd4c4') + oval(x + c / 2, y + 4, c / 2, 4, 'a8acb4') + oval(x + c / 2, y + 4, c / 2 - 3, 2.5, 'e0e4e8') + oval(x + c / 2, y + 6 + g * .30, 6.4, 6.4, 'e8b848' if q == a else 'c4bca8') + box(x, y + g - 3, c, 3, 'a8acb4') + box(x + c * .72, y + 6, c * .28, g - 9, '000000', 0, 'opacity=".14"')
    return done(paper(on(flat('5c5048'), s), .03))


def flowers(name, o):
    """Flowers that all smile at you, and they won't stop"""
    r = random.Random(name + 'smile'); M = digit(name, 'Anton', 206, 372); D = edt(M > .5); warm, bg, pale = o['prints'][nr(name) % len(o['prints'])]; P = []
    for _ in range(9000):
        x, y = r.uniform(0, W), r.uniform(0, H); R = r.uniform(17, 23)
        if D[min(int(y), H - 1), min(int(x), W - 1)] > 9 and all(math.hypot(x - a, y - b) > 24 for a, b, _ in P): P.append((x, y, R))
    s = ''.join(''.join(oval(x + c * .62 * math.cos(math.tau * k / 6), y + c * .62 * math.sin(math.tau * k / 6), c * .42, c * .42, pale) for k in range(6)) + oval(x, y, c * .34, c * .34, bg) for x, y, c in ((r.uniform(0, W), r.uniform(0, H), r.uniform(9, 16)) for _ in range(40)))
    for x, y, R in sorted(P, key=lambda p: r.random()):
        q = r.sample(warm, 2); s += f'<g transform="translate({x:.1f} {y:.1f}) rotate({r.uniform(-24, 24):.0f})">'
        for k in range(10): a = math.tau * k / 10; s += oval(R * .68 * math.cos(a), R * .68 * math.sin(a), R * .36, R * .36, q[k % 2], 'stroke="#2c2030" stroke-width="1.6"')
        s += oval(0, 0, R * .56, R * .56, 'fff8e8', 'stroke="#2c2030" stroke-width="1.6"') + ''.join(oval(e * R * .20, -R * .12, R * .085, R * .13, '2c2030') for e in (-1, 1)) + area(f'M{-R * .30:.1f} {R * .10:.1f} Q0 {R * .62:.1f} {R * .30:.1f} {R * .10:.1f}Z', 'e83048', 'stroke="#2c2030" stroke-width="1.2"') + '</g>'
    return done(on(flat(bg), s))


def dancers(name, o):
    """New York, in the underground: thick lines, and nobody stands still"""
    bg, ink, *Q = o['prints'][nr(name) % len(o['prints'])]; r = random.Random(name + 'dance'); s = ''; k_ = '141414'
    def man(x, y, z, q, e):
        J = [((0, -4), (-13, 8), (-20, -8)), ((0, -4), (14, 4), (24, -10)), ((0, 18), (-12, 30), (-7, 46)), ((0, 18), (13, 26), (22, 42))] if e else [((0, -4), (-14, -12), (-8, -26)), ((0, -4), (14, -12), (9, -27)), ((0, 18), (-15, 24), (-14, 42)), ((0, 18), (10, 32), (4, 46))]; d = ' '.join(f'M{a[0]} {a[1]} L{b[0]} {b[1]} L{c[0]} {c[1]}' for a, b, c in J) + ' M0 -6 V20'; g = f'<g transform="translate({x} {y}) scale({z})">' + line(d, k_, 14.5) + oval(0, -21, 11, 11, k_) + line(d, q, 8.5) + oval(0, -21, 8, 8, q)
        for t in ((-34, -20), (-37, -2), (-33, 16), (34, -24), (38, -6), (34, 14)): g += line(f'M{t[0]} {t[1]} l{5 if t[0] > 0 else -5} {t[1] / 9:.1f}', k_, 3.4)
        return g + '</g>'
    for x, y, z in ((44, 58, .92), (135, 38, .62), (226, 58, .92), (44, 420, .92), (135, 446, .62), (226, 420, .92)): s += man(x, y, z, r.choice(Q), r.random() < .5)
    A = on(flat(bg), s); M = mask(name, 'fredoka', 180, 262); D = edt(~M) / K; lay(A, D < 26, bg); T = np.degrees(np.arctan2(Y - H / 2, X - W / 2)); lay(A, (D > 14) & (D < 23) & (T % 12 < 3.6), k_); lay(A, D < 8, k_); return done(paper(lay(A, M, ink), .03))


def dada(name, o):
    """Zurich, 1916: whatever the printer had lying about"""
    from PIL import ImageDraw, ImageFont
    from paintings import FONTS
    r = random.Random(name + 'dada'); I = Image.new('RGB', (W * K, H * K), (232, 220, 192)); F = ['Anton', 'AbrilFatface', 'bevan', 'archivoblack', 'rozhaone', 'lobster', 'playfairdisplay', 'AlfaSlabOne']
    for _ in range(26):
        t = r.choice(('A', 'B', 'da', 'R', 'Z', '&', '!', '?', 'e', 'K', 'ur', 'oh', 'M', 'x', 'No')); f = ImageFont.truetype(os.path.join(FONTS, r.choice(F) + '.ttf'), int(r.uniform(22, 84) * K)); b = f.getbbox(t); G = Image.new('L', (b[2] - b[0] + 8, b[3] - b[1] + 8)); ImageDraw.Draw(G).text((4 - b[0], 4 - b[1]), t, r.choice((90, 120, 150)), f); G = G.rotate(r.choice((0, 0, 90, -90, 18, -24, 40, 180)), expand=True); I.paste(Image.new('RGB', G.size, r.choice(((40, 34, 32), (40, 34, 32), (184, 40, 28)))), (int(r.uniform(-20, W - 20) * K), int(r.uniform(-20, H - 30) * K)), G)
    e = nr(name) % 2; s = area('M-10 60 L280 24 L280 46 L-10 84Z' if e else 'M-10 396 L280 440 L280 462 L-10 420Z', 'b8281c') + line('M20 0 L70 480' if e else 'M250 0 L206 480', '241e1c', 5); x, y = (218, 404) if e else (52, 84); s += area('M' + ' L'.join(f'{x + (34 if k % 4 < 2 else 26) * math.cos(math.tau * k / 40):.1f} {y + (34 if k % 4 < 2 else 26) * math.sin(math.tau * k / 40):.1f}' for k in range(40)) + 'Z', '241e1c') + oval(x, y, 11, 11, 'e8dcc0')
    A = on(np.asarray(I, float) / 255, s); M = mask(name, ('rozhaone', 'archivoblack', 'AlfaSlabOne', 'Anton', 'bevan')[nr(name) % 5], 200, 320); far = edt(~M) / K; A = cast(A, far < 12, 5, 6, 3, .4); lay(A, far < 12, 'f4ecd6'); return done(paper(lay(A, M, '1c1816' if nr(name) % 3 else 'b8281c'), .09))


def sky(name, o):
    """This is not a digit. It's a hole in the wall, and there's weather behind it."""
    r = np.random.default_rng(nr(name) + 31); wall, hat = o['prints'][nr(name) % len(o['prints'])]; A = flat(wall) * (1.12 - .34 * np.hypot((X - W * .3) / W, (Y - H * .25) / H))[..., None]; A = on(A, box(0, 396, W, 90, '000000', 0, 'opacity=".22"') + line('M0 396 H270', '000000', 2, 'opacity=".4"')); M = mask(name, 'archivoblack', 206, 310); M = shift(M, 0, -42); n = sum(gaussian_filter(r.random((H * K, W * K)), (s * K * .6, s * K)) / a for s, a in ((26, .0125), (12, .040), (5, .18))); n = (n - n.mean()) / n.std(); t = (Y / H)[..., None]; S = rgb('3c88d0') * (1 - t) + rgb('a8d8f0') * t; c = np.clip((n - .15) * 1.5, 0, 1)[..., None]; shade = np.clip((np.roll(n, 5 * K, 0) - n) * 1.1 + .90, .78, 1)[..., None]; S = S * (1 - c) + rgb('ffffff') * shade * c
    D = edt(M); fall = gaussian_filter((~shift(M, 9, 11)).astype(float), 3 * K); A[M] = (S * (1 - .30 * fall)[..., None])[M]; rim = (edt(~M) / K < 3); lay(A, rim & ~M & (shift(M, -3, -3)), '000000'); A = np.where((rim & ~M & shift(M, 3, 3))[..., None], np.clip(A * 1.45, 0, 1), A)
    h_ = oval(92, 452, 62, 9, '000000', 'opacity=".35"') + oval(84, 446, 60, 9, hat) + area('M46 444 Q40 392 84 390 Q128 392 122 444 Q84 454 46 444Z', 'url(#h)') + area('M46 434 Q84 444 122 434 V443 Q84 453 46 443Z', '0c0a0c') + oval(214, 456, 32, 6, '000000', 'opacity=".35"') + area('M206 414 Q176 406 176 432 Q178 456 198 458 Q206 454 214 458 Q236 456 236 430 Q234 408 206 414Z', 'url(#a)') + line('M206 416 q0 -12 6 -17', '5c3c1c', 3) + area('M209 406 q10 -14 24 -9 q-8 13 -24 9z', '3c7c28')
    return done(paper(on(A, h_, fade('h', (0, '3c3438'), (1, hat)) + '<radialGradient id="a" cx=".34" cy=".3" r=".8"><stop offset="0" stop-color="#d0ec70"/><stop offset=".5" stop-color="#78b030"/><stop offset="1" stop-color="#3c6c18"/></radialGradient>'), .05))


FACES = {
    'film_katana': (katana, {}), 'film_monolith': (monolith, {}),
    'film_corridor': (carpet, dict(prints=(('5c1c10', 'e8701c', 'b82c14', '10343c', 'f4e4c0', '2c9c94'), ('4c2410', 'e0901c', 'a03c14', '1c2454', 'f8ecd0', 'd83c60')))),
    'film_moon_ride': (moon, {}), 'film_red_balloon': (drain, {}), 'film_red_and_rain': (noir, {}),
    'film_pink_hotel': (hotel, dict(prints=(('f0a8b8', 'fce4e4', 'a83c5c', 'c8b8dc', '7c1c3c'), ('f4c878', 'fcf0d8', 'b85c2c', 'b8d8dc', '8c2c1c'), ('a8ccc4', 'f0f8ec', '3c706c', 'f4ccb4', '8c2c3c')))),
    'film_red_lights': (trails, {}),
    'film_dunes': (dunes, dict(prints=(('e88c50', 'd87830', 'f0a850', '9c4420', '2c1c24'), ('c86848', 'b85834', 'e89058', '7c3024', '241c30'), ('e8a868', 'd08c40', 'f4c070', '9c5c28', '1c2430')))),
    'wave_paris': (cafe, dict(prints=(('d81c24', 'f4f0e6'), ('1c50b4', 'f4f0e6'), ('f0b81c', 'f4f0e6')))),
    'pop_four': (four, dict(prints=((('f8d820', 'e8206c', '28a8d8'), ('28b8c8', 'f87828', '7c2890'), ('e83c8c', '38c058', 'f8e030'), ('7c3ca8', 'f8e030', 'f04838')), (('f07828', '3050c0', 'f8e858'), ('f8a8c8', 'd01c30', '30a878'), ('48b868', 'f8f060', 'c02c80'), ('3858c8', 'f880a8', 'f8c820'))))),
    'pop_brush': (brush, dict(prints=(('f8f4ea', '4c9cd8', 'f8d020', 'e08818'), ('f8f4ea', 'f0707c', '3868c8', '183c88'), ('f8e468', 'f0a020', 'e02c30', '981820')))),
    'pop_tins': (shelf, dict(prints=(('d8141c', 'a8b4b0'), ('1c7c50', 'c4b498'), ('f07c18', 'a4b0bc'), ('2c3cb0', 'c8b4a4')))),
    'pop_flowers': (flowers, dict(prints=((('f83c5c', 'ff9c20', 'ffd428', 'ff74a8'), '58c8d8', '7cd8e4'), (('ffd020', 'ff7828', 'fff090', 'f84860'), '4c8ce0', '6ca4ec'), (('f8f4ff', 'ff74a8', 'ffd428', 'a878e8'), '48b890', '68c8a4')))),
    'pop_dancers': (dancers, dict(prints=(('f8d818', 'e82c30', '38a0e0', '48b850', 'f880b0'), ('e83c34', 'f8e030', '48b8e0', 'f8f4e8', '58c050'), ('38a8d8', 'f8e030', 'f04840', 'f89cc0', 'f8f4e8')))),
    'wave_dada': (dada, {}), 'wave_surreal': (sky, dict(prints=(('8c7c70', '1c181c'), ('74847c', '1c181c'), ('9c6c58', '1c181c')))),
}

if __name__ == '__main__':
    to, only = sys.argv[1], sys.argv[2:]
    for face, (how, o) in FACES.items():
        if only and face not in only: continue
        os.makedirs(os.path.join(to, face), exist_ok=True)
        for name in NAMES: Image.fromarray((np.clip(how(name, o), 0, 1) * 255).round().astype('uint8')).convert('RGBA').save(os.path.join(to, face, name + '.png'))
        print(face, flush=True)
