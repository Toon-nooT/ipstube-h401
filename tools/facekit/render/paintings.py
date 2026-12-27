"""Faces from famous paintings, another detail of them for each digit: python paintings.py folder-with-paintings out-folder [face ...]

The pictures aren't in the repository: PAINTINGS.md says where they come from. All are of works in the public domain. Five ways:
detail   a detail that fills the display, and the digit in one colour on it
window   the painting behind a sheet of heavy paper, that has the digit cut out of it
focus    the painting out of focus and pale, and in the digit as it is
plate    a print of its own for each digit, or a pattern, and the digit in one colour with a rim
strokes  no picture at all: paint is put on in the manner of the painter, in the colours of one of theirs
Needs numpy and Pillow.
"""
import math
import os
import random
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

Image.MAX_IMAGE_PIXELS = None
W, H, S = 270, 480, 4
NAMES = [*'0123456789', 'colon', 'am', 'pm', 'space']
FONTS = os.environ.get('FACEKIT_FONTS', 'fonts')


def digit(name, font, wide=226, high=360):
    """How much of each pixel is in the digit. All digits are stretched alike, so the stem of a 1 is no thicker than the others."""
    I = Image.new('L', (W * S, H * S))
    if name == 'space': return np.zeros((H, W))
    f = ImageFont.truetype(os.path.join(FONTS, font + '.ttf'), 900); box = lambda t: f.getbbox(t); up = high * S / (box('0')[3] - box('0')[1]); side = min(up * 1.30, wide * S / max(box(d)[2] - box(d)[0] for d in '0234568'))
    def put(t, x, y, k=1):
        b = box(t); G = Image.new('L', (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(G).text((-b[0], -b[1]), t, 255, f); G = G.resize((max(int(G.width * side * k), 1), max(int(G.height * up * k), 1)), Image.LANCZOS); I.paste(G, (int(x * S - G.width / 2), int(y * S - G.height / 2)), G)
    if name == 'colon':
        d = ImageDraw.Draw(I); r = 33 * S
        for y in (H / 2 - 66, H / 2 + 66): d.ellipse((W * S / 2 - r, y * S - r, W * S / 2 + r, y * S + r), 255)
    elif name in ('am', 'pm'):
        for t, y in ((name[0].upper(), H * .30), ('M', H * .70)): k = min(.44, 200 * S / ((box(t)[2] - box(t)[0]) * side)); put(t, W / 2, y, k)
    else: put(name, W / 2, H / 2)
    return np.asarray(I.resize((W, H), Image.LANCZOS), float) / 255


def soft(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)), float) / 255
def moved(a, dx, dy): return np.roll(np.roll(a, dy, 0), dx, 1)
def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def details(file, part, keep=(0, 0, 1, 1), never=()):
    """14 places in a painting where there's a lot to see, as far from each other as they can be. part is how high each is."""
    P = Image.open(file).convert('RGB'); w, h = P.size; P = P.crop((int(keep[0] * w), int(keep[1] * h), int(keep[2] * w), int(keep[3] * h))); w, h = P.size; ph = int(h * part); pw = ph * W // H; q = 8; G = np.asarray(P.convert('L').resize((w // q, h // q), Image.BOX), float) / 255
    e = np.hypot(*np.gradient(G)); e = np.minimum(e, np.percentile(e, 97)); C = np.pad(e.cumsum(0).cumsum(1), ((1, 0), (1, 0))); a, b = ph // q, pw // q; full = C[a:, b:] - C[:-a, b:] - C[a:, :-b] + C[:-a, :-b]; full = full / full.max(); out = []
    yy, xx = np.mgrid[0:full.shape[0], 0:full.shape[1]]
    for x0, y0, x1, y1 in never: full = np.where((xx * q + pw > x0 * w) & (xx * q < x1 * w) & (yy * q + ph > y0 * h) & (yy * q < y1 * h), -9, full)
    for _ in NAMES:
        s = full.copy()
        for x, y in out: d = np.hypot((xx * q - x) / pw, (yy * q - y) / ph); s -= .9 * np.clip(1 - d, 0, 1)
        y, x = np.unravel_index(np.argmax(s), s.shape); out.append((x * q, y * q))
    out.sort(key=lambda p: (p[0] // (pw // 2 + 1), p[1])); return [np.asarray(P.crop((x, y, x + pw, y + ph)).resize((W, H), Image.LANCZOS), float) / 255 for x, y in out]


def lay_detail(I, M, o):
    grey = (I @ np.array([.3, .59, .11])).mean(); I = np.clip(I, 0, 1) ** np.clip(math.log(o.get('light', .46)) / math.log(min(max(grey, .05), .95)), .45, 1.15); l = I.mean(2, keepdims=True); I = np.clip(l + (I - l) * 1.18, 0, 1)
    ink, dark = rgb(o['ink']), rgb(o.get('shade', '140c08')); far, near = soft(moved(M, 3, 5), 13), soft(moved(M, 2, 3), 3); I = I * (1 - .55 * np.clip(far * 1.25, 0, 1))[..., None] + dark * (.55 * np.clip(far * 1.25, 0, 1))[..., None]; I = I * (1 - .55 * near)[..., None] + dark * (.55 * near)[..., None]
    grain = soft(np.random.default_rng(5).random((H, W)), .8) - .5; lit = np.clip(M - moved(M, 1, 2), 0, 1); face = np.clip(ink * (1 + .10 * grain)[..., None] + .25 * lit[..., None], 0, 1); return I * (1 - M[..., None]) + face * M[..., None]


def lay_window(I, M, o):
    grey = (I @ np.array([.3, .59, .11])).mean(); I = np.clip(I, 0, 1) ** np.clip(math.log(o.get('light', .48)) / math.log(min(max(grey, .1), .9)), .55, 1.2); r = np.random.default_rng(7); grain = soft(r.random((H, W)), .7) - .5; far = soft(r.random((H, W)), 6) - .5; paper = rgb(o['paper']) * (1 + .22 * grain + .5 * far)[..., None]
    fall = np.clip(1 - soft(moved(M, 9, 11), 6), 0, 1); near = np.clip(1 - soft(moved(M, 3, 4), 2), 0, 1); inside = I * (1 - .62 * fall - .22 * near)[..., None]
    lit = np.clip(M - moved(M, 2, 3), 0, 1); rim = np.clip(moved(M, -2, -3) - M, 0, 1); paper = paper * (1 - .30 * rim)[..., None]; paper = np.clip(paper + .5 * np.clip(moved(M, 2, 3) - M, 0, 1)[..., None], 0, 1); return paper * (1 - M[..., None]) + inside * M[..., None]


def lay_focus(I, M, o):
    back = Image.fromarray((np.clip(I, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(5)); B = np.asarray(back, float) / 255; l = B.mean(2, keepdims=True); B = l + (B - l) * o.get('hue', .35); far = rgb(o.get('fog', 'f4ecdc')); B = B * (1 - o.get('pale', .45)) + far * o.get('pale', .45); fall, near = soft(moved(M, 7, 9), 9), soft(moved(M, 2, 3), 2.5); B = B * (1 - .55 * fall - .20 * near)[..., None]
    grey = (I @ np.array([.3, .59, .11])).mean(); I = np.clip(I, 0, 1) ** np.clip(math.log(o.get('light', .42)) / math.log(min(max(grey, .1), .9)), .5, 1.25); l = I.mean(2, keepdims=True); I = np.clip(l + (I - l) * 1.25, 0, 1); lit = np.clip(M - moved(M, 2, 3), 0, 1); dark = np.clip(M - moved(M, -2, -3), 0, 1); I = np.clip(I + .45 * lit[..., None], 0, 1) * (1 - .35 * dark)[..., None]; return B * (1 - M[..., None]) + I * M[..., None]


def lay_plate(I, M, o):
    grey = (I @ np.array([.3, .59, .11])).mean(); I = np.clip(I, 0, 1) ** np.clip(math.log(o.get('light', .55)) / math.log(min(max(grey, .1), .9)), .5, 1.3); r = o.get('rim', 7); rim = np.clip(soft(M, r * .55) * 6 - .35, 0, 1); rim = np.maximum(rim, M); fall = soft(moved(rim, 4, 6), 6); I = I * (1 - .5 * fall)[..., None]
    grain = soft(np.random.default_rng(5).random((H, W)), .8) - .5; ink = rgb(o['ink']) * (1 + .12 * grain)[..., None]; edge = rgb(o['edge']) * (1 + .08 * grain)[..., None]; I = I * (1 - rim[..., None]) + edge * rim[..., None]; return I * (1 - M[..., None]) + np.clip(ink, 0, 1) * M[..., None]


def each(folder, keep, zoom=1.0):
    """Another picture for each digit, from its middle"""
    out = []
    for f in sorted(f for f in os.listdir(folder) if f.endswith('.jpg'))[:len(NAMES)]:
        P = Image.open(os.path.join(folder, f)).convert('RGB'); w, h = P.size; P = P.crop((int(keep[0] * w), int(keep[1] * h), int(keep[2] * w), int(keep[3] * h))); w, h = P.size; k = min(w / W, h / H) / zoom; cw, ch = W * k, H * k; x, y = (w - cw) / 2, (h - ch) / 2; out.append(np.asarray(P.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((W, H), Image.LANCZOS), float) / 255)
    return out


def lay_strokes(name, M, o):
    r = random.Random(name + o['how']); n = np.random.default_rng(sum(map(ord, name))); K = 3; I = Image.new('RGB', (W * K, H * K), tuple(int(v * 255) for v in rgb(o['ground'][0]))); d = ImageDraw.Draw(I); D = soft(M, 14); gy, gx = np.gradient(D); Y, X = np.mgrid[0:H, 0:W]
    swirl = np.zeros((H, W, 2)); eyes = [(r.uniform(0, W), r.uniform(0, H), r.uniform(40, 80), r.choice((-1, 1))) for _ in range(7)]
    for ex, ey, s, w in eyes: a = np.exp(-((X - ex) ** 2 + (Y - ey) ** 2) / (2 * s * s)); swirl[..., 0] += -(Y - ey) / s * a * w; swirl[..., 1] += (X - ex) / s * a * w
    swirl[..., 0] += .35; near = np.clip(np.hypot(gx, gy) * 60, 0, 1)[..., None]; along = np.stack([-gy, gx], 2) / (np.hypot(gx, gy)[..., None] + 1e-6); F = swirl / (np.hypot(*swirl.transpose(2, 0, 1))[..., None] + 1e-6) * (1 - near) + along * near
    for size, many in o['passes']:
        P = np.stack([n.uniform(-6, W + 6, many), n.uniform(-6, H + 6, many)], 1)
        for x, y in P:
            ix, iy = int(min(max(x, 0), W - 1)), int(min(max(y, 0), H - 1)); on = M[iy, ix] > .5; q = rgb(r.choice(o['hot'] if on else o['ground'])) * r.uniform(.86, 1.12); c = tuple(int(min(max(v, 0), 1) * 255) for v in q)
            if o['how'] == 'points': s = size * r.uniform(.8, 1.15) * K; d.ellipse((x * K - s, y * K - s, x * K + s, y * K + s), c); continue
            L = [(x, y)]
            for _ in range(int(r.uniform(4, 8))):
                fx, fy = F[int(min(max(L[-1][1], 0), H - 1)), int(min(max(L[-1][0], 0), W - 1))]; l = math.hypot(fx, fy) + 1e-6; p = (L[-1][0] + fx / l * size * 1.1, L[-1][1] + fy / l * size * 1.1)
                if (M[int(min(max(p[1], 0), H - 1)), int(min(max(p[0], 0), W - 1))] > .5) != on: break
                L.append(p)
            w = max(int(size * K * .85), 2); d.line([(a * K, b * K) for a, b in L], c, w, joint='curve'); lit = tuple(min(int(v * 1.16) + 8, 255) for v in c); d.line([(a * K - w * .22, b * K - w * .22) for a, b in L], lit, max(w // 4, 1))
            for a, b in (L[0], L[-1]): d.ellipse((a * K - w / 2, b * K - w / 2, a * K + w / 2, b * K + w / 2), c)
    return np.asarray(I.resize((W, H), Image.LANCZOS), float) / 255


FACES = {
    'detail_proverbs': dict(way='detail', file='proverbs', part=.36, keep=(.02, .03, .98, .97), font='chonburi', ink='fcf4dc'),
    'detail_harvesters': dict(way='detail', file='harvesters', part=.40, keep=(.03, .30, .97, .96), font='chonburi', ink='fcf4dc', shade='3c1c08'),
    'detail_sunday': dict(way='detail', file='jatte', part=.46, keep=(.03, .04, .97, .95), font='chonburi', ink='fffaf0', shade='1c1840', light=.50),
    'detail_unicorn': dict(way='detail', file='unicorn', part=.30, keep=(.09, .06, .91, .95), font='chonburi', ink='f8ecd0', light=.40),
    'detail_jungle': dict(way='detail', file='dream', part=.46, keep=(.02, .03, .98, .97), never=((.0, .30, .46, .88),), font='chonburi', ink='fcf4dc', shade='081c1c', light=.42),
    'detail_nightwatch': dict(way='detail', file='nightwatch', part=.36, keep=(.05, .33, .95, .93), font='chonburi', ink='f8ecd0', light=.33),
    'window_kiss': dict(way='window', file='kiss', part=.30, keep=(.20, .06, .86, .97), font='Anton', paper='1c4c48', light=.60),
    'window_wave': dict(way='window', file='wave', part=.46, keep=(.02, .06, .98, .95), never=((.44, .0, 1, .44), (.0, .0, .16, .4)), font='Anton', paper='e4502c', light=.55),
    'window_starry_night': dict(way='window', file='starry', part=.42, keep=(.02, .02, .98, .97), font='Anton', paper='f0b838', light=.46),
    'window_almond': dict(way='window', file='almond', part=.46, keep=(.02, .02, .98, .97), font='Anton', paper='f4e8dc', light=.54),
    'window_lilies': dict(way='window', file='lilies', part=.30, keep=(.02, .10, .95, .97), font='Anton', paper='f0dcc8', light=.52),
    'window_cypresses': dict(way='window', file='cypresses', part=.42, keep=(.05, .06, .95, .94), font='Anton', paper='3c4c8c', light=.60),
    'stroke_night': dict(way='strokes', how='swirl', font='LilitaOne', passes=((7, 1500), (5, 2600), (3.6, 3000)), hot=('f8d848', 'fce890', 'f0b020', 'f8c030', 'fff4c0'), ground=('1c3c8c', '2c58b0', '183070', '5080c8', '88b0d8', '204898', '102458')),
    'stroke_sunflowers': dict(way='strokes', how='swirl', font='LilitaOne', passes=((7, 1500), (5, 2600), (3.6, 3000)), hot=('b85418', 'd87420', '8c3c14', 'c86418', 'a04818'), ground=('f4d460', 'f8e080', 'ecc040', 'f4d870', 'fcec9c', 'e8c858')),
    'detail_childrens': dict(way='detail', file='childrens', part=.30, keep=(.02, .10, .97, .97), font='yesevaone', ink='fdf6e4', shade='2c1408', light=.46),
    'detail_babel': dict(way='detail', file='babel', part=.34, keep=(.03, .16, .97, .96), font='holtwoodonesc', ink='fdf6e4', shade='1c1408', light=.44),
    'detail_hunters': dict(way='plate', file='hunters', part=.44, keep=(.02, .03, .98, .97), font='AlfaSlabOne', ink='b02418', edge='f6f0e2', light=.52),
    'detail_ruysch': dict(way='detail', file='ruysch', part=.32, keep=(.14, .08, .90, .80), font='AbrilFatface', ink='fff6e8', shade='100808', light=.36),
    'detail_lady': dict(way='plate', file='lady', part=.26, keep=(.06, .06, .94, .94), font='ribeye', ink='fbeecb', edge='4c1420', light=.46, rim=8),
    'detail_athens': dict(way='detail', file='athens', part=.40, keep=(.05, .38, .95, .96), font='rozhaone', ink='fff8ea', shade='201820', light=.46),
    'window_summer': dict(way='window', file='summer', part=.30, keep=(.12, .06, .92, .80), font='LilitaOne', paper='2c5038', light=.54),
    'window_kandinsky': dict(way='window', file='kandinsky', part=.46, keep=(.03, .03, .97, .97), font='bowlbyone', paper='f4ecdc', light=.52),
    'window_delaunay': dict(way='window', file='delaunay', part=.40, keep=(.04, .04, .96, .96), font='blackhansans', paper='28324c', light=.56),
    'window_macke': dict(way='window', file='macke', part=.36, keep=(.05, .04, .95, .96), font='passionone', paper='e8e0f0', light=.52),
    'focus_murnau': dict(way='focus', file='murnau', part=.62, keep=(.03, .03, .97, .97), font='sigmarone', light=.46),
    'focus_troika': dict(way='focus', file='troika', part=.56, keep=(.05, .06, .95, .94), font='chango', light=.46),
    'prints_edo': dict(way='plate', folder='edo', keep=(.05, .04, .95, .97), font='chonburi', ink='f8f0dc', edge='1c2c4c', light=.55, rim=8),
    'papers_morris': dict(way='plate', folder='morris', keep=(.06, .06, .94, .94), zoom=1.5, font='yesevaone', ink='fbf2dc', edge='2c2018', light=.42, rim=8),
    'detail_rainy': dict(way='detail', file='rainy', part=.62, keep=(.02, .10, .98, .98), font='rozhaone', ink='fdf8ee', shade='181c24', light=.44),
    'detail_bedroom': dict(way='plate', file='bedroom', part=.52, keep=(.02, .03, .98, .98), font='TitanOne', ink='fff6dc', edge='1c4c5c', light=.52, rim=8),
    'window_sisters': dict(way='window', file='sisters', part=.36, keep=(.06, .10, .96, .96), font='bevan', paper='f0e4d0', light=.48),
    'prints_fuji': dict(way='plate', folder='fuji', keep=(.05, .06, .95, .94), font='AbrilFatface', ink='c02c20', edge='f8f0dc', light=.58, rim=8),
    'pattern_thief': dict(way='focus', file='thief', part=.50, keep=(.02, .02, .98, .98), font='AlfaSlabOne', light=.42, fog='182850', pale=.60, hue=.5),
    'stroke_scream': dict(way='strokes', how='swirl', font='paytoneone', passes=((8, 1400), (5.5, 2400), (4, 2600)), hot=('1c2c4c', '28446c', '183858', '345c80', '14243c'), ground=('e86c24', 'f09830', 'd84c20', 'f8b848', 'e85428', 'f4a838', 'c83c24')),
    'stroke_pond': dict(way='strokes', how='points', font='sniglet', passes=((5.0, 5200), (3.8, 8000), (2.8, 8000)), hot=('f4b0c8', 'f8d0dc', 'e888b0', 'fce8ec', 'f0c860'), ground=('2c5c60', '3c7c70', '285048', '5890a0', '4c7850', '304878', '78a898')),
    'point_river': dict(way='strokes', how='points', font='LilitaOne', passes=((3.6, 7000), (2.7, 11000), (2.1, 9000)), hot=('f07838', 'f8a050', 'e85048', 'f8c070', 'd83c50', 'f0e098'), ground=('4888b8', '68a8c8', '3868a0', '88c0b8', '60a070', 'a8d0c0', '7078b8')),
}

if __name__ == '__main__':
    pictures, to, only = sys.argv[1], sys.argv[2], sys.argv[3:]
    for face, o in FACES.items():
        if only and face not in only: continue
        os.makedirs(os.path.join(to, face), exist_ok=True); D = details(os.path.join(pictures, o['file'] + '.jpg'), o['part'], o['keep'], o.get('never', ())) if 'file' in o else each(os.path.join(pictures, o['folder']), o['keep'], o.get('zoom', 1)) if 'folder' in o else [None] * len(NAMES)
        for name, I in zip(NAMES, D): M = digit(name, o['font'], 190, 296) if o['way'] in ('detail', 'plate') else digit(name, o['font']); A = lay_strokes(name, M, o) if I is None else globals()['lay_' + o['way']](I, M, o); Image.fromarray((np.clip(A, 0, 1) * 255).round().astype('uint8')).convert('RGBA').save(os.path.join(to, face, name + '.png'))
        print(face, flush=True)
