"""The strokes of real fonts, for the live faces: 96 points along the middle of what a pen would do, and how thick it is there.

    python live-strokes.py folder-with-fonts out.bin [sheet.png]
    python live-strokes.py - out.bin [sheet.png]      # only those that are drawn here, the fonts stay as they are in out.bin

A glyph is thinned until only its skeleton is left, the skeleton is followed from end to end, and points are put on it evenly. Each
gets the radius of the largest circle that fits there, so circles on all points are the glyph again, nearly. The order of the sets
is that of FONTS, which LiveClock.cpp knows by number. Needs numpy and Pillow.
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

POINTS, S = 96, 3
# Name, and the box for a digit: how wide and high, at most. Some are too fat for what's drawn with them, and get that part of their thickness.
FONTS = [dict(name='heap', box=(38, 60, 97, 210), pen=13, corner=1, cut=False), ('michroma', 104, 164), ('creepster', 92, 176), ('spicyrice', 96, 176), ('tradewinds', 102, 176), dict(name='bread', box=(38, 60, 97, 210), pen=12, corner=.75, cut=False), dict(name='blocks', box=(33, 30, 102, 212), pen=16.5, corner=.26, cut=False, square=True), dict(name='bold', box=(38, 60, 97, 210), pen=15, corner=1, cut=False),
         dict(name='ice', box=(35, 55, 100, 215), pen=10.5, corner=.95, cut=True), ('modak', 108, 180, .92), ('metalmania', 88, 184), ('kaushanscript', 102, 178, 1.3), dict(name='balloon', box=(41, 64, 94, 206), pen=18, corner=1, cut=False, bulge=.10), dict(name='sweet', box=(38, 62, 97, 208), pen=15.5, corner=1, cut=False), ('chonburi', 100, 172),
         dict(name='neon', box=(35, 56, 100, 214), pen=10.5, corner=1, cut=False), ('sniglet', 90, 170), ('caveatbrush', 90, 176), dict(name='lantern', box=(38, 60, 97, 210), pen=13.5, corner=1, cut=False, bulge=.10), dict(name='soft', box=(37, 58, 98, 212), pen=13.5, corner=.85, cut=False), ('electrolize', 90, 168), ('bubblegumsans', 92, 172), ('ribeye', 96, 174), ('archivoblack', 98, 170), dict(name='open', box=(31, 32, 104, 216), pen=9, corner=1, cut=False, own={'4': [[(.16, 0, 0), (0, 1.28, .05), (1, 1.28, 0)], [(.72, .62, 0), (.72, 2, 0)]]})]
TEXTS = [*'0123456789', ':', 'A\nM', 'P\nM']


def bitmap(path, text, wide, high):
    f, out = ImageFont.truetype(path, 500), Image.new('L', (135 * S, 270 * S)); lines = text.split('\n')
    # The others are as much squeezed or stretched to the side as a 0 is, or the stem of a 1 is thicker than the rest
    full = f.getbbox('0'); own = min(wide, max(wide * .86, 0)) / ((full[2] - full[0]) * high / (full[3] - full[1])); own = min(max(own, .55), 1.3)
    for k, t in enumerate(lines):
        b = f.getbbox(t); I = Image.new('L', (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(I).text((-b[0], -b[1]), t, 255, f)
        h = high if len(lines) == 1 else high * .42
        if t == ':': h = high * .52
        s = h / I.height; w = min(I.width * s * (own if text == '1' else 1.12), wide if len(lines) == 1 else wide * .92)
        if text in '023456789': w = max(w, min(wide * .86, I.width * s * 1.5))
        if text == ':': w = min(I.width * s, wide * .4)
        I = I.resize((max(int(w * S), 1), max(int(h * S), 1)), Image.LANCZOS); y = 135 if len(lines) == 1 else 135 + (k * 2 - 1) * high * .26
        out.paste(I, (int((67.5 - w / 2) * S), int((y - h / 2) * S)))
    return np.array(out) > 127


def thin(M):
    """Zhang and Suen, 1984"""
    P = np.pad(M, 1).astype(np.uint8)
    while True:
        gone = 0
        for step in (0, 1):
            n = [np.roll(P, s, (0, 1)) for s in ((1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1))]; B = sum(n); A = sum((n[i] == 0) & (n[(i + 1) % 8] == 1) for i in range(8)); a, b = (n[0] * n[2] * n[4], n[2] * n[4] * n[6]) if step == 0 else (n[0] * n[2] * n[6], n[0] * n[4] * n[6])
            out = (P == 1) & (B >= 2) & (B <= 6) & (A == 1) & (a == 0) & (b == 0); gone += out.sum(); P[out] = 0
        if not gone: return P[1:-1, 1:-1].astype(bool)


def paths(K, radius, cut):
    """The skeleton as lines from end or crossing to end or crossing, without the stubs that only point into a corner"""
    while True:
        pix = set(zip(*np.nonzero(K))); near = lambda p: [q for q in ((p[0] + a, p[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b) if q in pix]
        # A step around a corner isn't a crossing: count how often neighbours come and go
        ring = ((-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1))
        def ways(p): r = [(p[0] + a, p[1] + b) in pix for a, b in ring]; return sum(not r[i] and r[(i + 1) % 8] for i in range(8))
        W = {p: ways(p) for p in pix}; nodes = {p for p in pix if W[p] != 2}; lines, used = [], set()
        for s in sorted(nodes):
            for q in near(s):
                if (s, q) in used: continue
                line, at, last = [s, q], q, s
                while at not in nodes:
                    go = [r for r in near(at) if r != last and r not in line[-3:]]
                    if not go: break
                    go.sort(key=lambda r: (r not in nodes, abs(r[0] - at[0]) + abs(r[1] - at[1]))); last, at = at, go[0]; line.append(at)
                used |= {(line[0], line[1]), (line[-1], line[-2])}; lines.append(line)
        seen = {p for l in lines for p in l}; rest = pix - seen
        while rest:         # Rings without a crossing
            s = min(rest); line, at, last = [s], s, None
            while True:
                go = [r for r in near(at) if r not in line[-3:] and (r not in line or (r == s and len(line) > 8))]
                if not go: break
                go.sort(key=lambda r: abs(r[0] - at[0]) + abs(r[1] - at[1])); at = go[0]; line.append(at)
                if at == s: break
            lines.append(line); rest -= set(line); rest = {p for p in rest if not any(abs(p[0] - q[0]) + abs(p[1] - q[1]) <= 2 for q in line)}
        stubs = [l for l in lines if (W.get(l[0]) == 1) != (W.get(l[-1]) == 1) and len(l) < cut * radius(l[-1] if W.get(l[0]) == 1 else l[0]) + 3]
        if not stubs:
            lines = [l for l in lines if len(l) > 2]; seen = {p for l in lines for p in l}; left = {p for p in pix if not any(abs(p[0] - q[0]) + abs(p[1] - q[1]) < 12 for q in seen)}
            while left:         # A dot has no more than a point for a skeleton: go around that
                p = left.pop(); left = {q for q in left if abs(p[0] - q[0]) + abs(p[1] - q[1]) > 40}; r = radius(p) * .42; ring_ = [(p[0] - r * np.cos(a), p[1] + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 60)]; ring_[-1] = ring_[0]; lines.append(ring_)
            return lines
        stub = min(stubs, key=len); end = stub[-1] if W.get(stub[0]) == 1 else stub[0]
        for p in stub:
            if p != end: K[p] = False
        K[:] = thin(K)


def join(lines):
    """Lines that go on straight through a crossing are one stroke, begun at the top"""
    L = [list(l) for l in lines]
    def way(l, end): a = np.array(l[-1] if end else l[0], float); b = np.array(l[-min(18, len(l))] if end else l[min(17, len(l) - 1)], float); d = a - b; return d / max(np.hypot(*d), 1e-6)
    while True:
        best = None
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                for e in (0, 1):
                    for f in (0, 1):
                        a, b = L[i][-1 if e else 0], L[j][-1 if f else 0]
                        if abs(a[0] - b[0]) + abs(a[1] - b[1]) > 3 or L[i][0] == L[i][-1] or L[j][0] == L[j][-1]: continue
                        s = -float(way(L[i], e) @ way(L[j], f))
                        if s > .30 and (best is None or s > best[0]): best = (s, i, j, e, f)
        if not best: break
        _, i, j, e, f = best; a = L[i] if e else L[i][::-1]; b = L[j][::-1] if f else L[j]; L[i] = a + b; del L[j]
    out = []
    for l in L:
        if l[0] == l[-1]: k = min(range(len(l) - 1), key=lambda n: l[n][0] * 2 - l[n][1]); l = l[k:-1] + l[:k + 1]
        elif (l[-1][0], l[-1][1]) < (l[0][0] - 6, 999): l = l[::-1]
        out.append(l)
    return sorted(out, key=lambda l: (min(p[0] for p in l) // 40, -len(l)))


def strokes(path, text, wide, high):
    """As it comes out best: some sizes leave a skeleton with a gap in it"""
    best = None
    for much, cut in ((1, 1.15), (1, .8), (.97, 1.15), (.97, .8), (1.03, 1), (.94, 1), (.90, .9)):
        try: M, s = once(path, text, wide * much, high * much, cut)
        except (ValueError, IndexError): continue
        I = Image.new('1', (135 * S, 270 * S)); d = ImageDraw.Draw(I)
        for (x, y, q), (x2, y2, q2) in zip(s, s[1:] + s[-1:]):
            for k in (0, .5):
                if k and abs(x - x2) + abs(y - y2) > 14: continue
                X, Y, Q = (x + (x2 - x) * k) * S, (y + (y2 - y) * k) * S, (q + (q2 - q) * k) * S; d.ellipse((X - Q, Y - Q, X + Q, Y + Q), 1)
        D = np.array(I); good = (D & M).sum() / max((D | M).sum(), 1)
        if best is None or good > best[0] + .025: best = (good, M, s)
        if good > .90: break
    return best


def once(path, text, wide, high, cut):
    M = bitmap(path, text, wide, high); off = np.argwhere(~np.pad(M, 1)) - 1; E = np.pad(M, 1); edge = off[[E[max(y, 0):y + 3, max(x, 0):x + 3].any() for y, x in off]]
    radius = lambda p: max(float(np.sqrt(((edge - np.array(p)) ** 2).sum(1).min())) - .5, 1.); L = join(paths(thin(M), radius, cut)); out = []
    smooth = []
    for l in L:
        a = np.array(l, float); n = len(a); ring = n > 8 and np.hypot(*(a[0] - a[-1])) < 3; k = 7
        if n > 2 * k: b = np.concatenate([a[-k - 1:-1], a, a[1:k + 1]]) if ring else np.concatenate([np.repeat(a[:1], k, 0), a, np.repeat(a[-1:], k, 0)]); c = np.stack([np.convolve(b[:, i], np.ones(2 * k + 1) / (2 * k + 1), 'valid') for i in (0, 1)], 1); m = np.minimum(np.minimum(np.arange(n), np.arange(n)[::-1]) / k, 1)[:, None] if not ring else 1; a = a * (1 - m) + c * m
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(a, axis=0).T))]); smooth.append((a, d))
    total = sum(d[-1] for _, d in smooth); left = POINTS
    many = [max(3, round(POINTS * d[-1] / total)) for _, d in smooth]
    while sum(many) != POINTS: i = int(np.argmax(many)); many[i] += 1 if sum(many) < POINTS else -1
    for (a, d), n in zip(smooth, many):
        for v in np.linspace(0, d[-1], n): y, x = np.interp(v, d, a[:, 0]), np.interp(v, d, a[:, 1]); out.append((x / S, y / S, radius((y, x)) / S))
    return M, out


# Digits that are made for these displays, on a box of 1 x 2: the corners of each stroke, and how round each may be. A stroke that ends where it begins is closed.
DRAWN = {'0': [[(0, 1, 1), (0, 0, 1), (1, 0, 1), (1, 2, 1), (0, 2, 1), (0, 1, 1)]], '1': [[(.12, .42, 0), (.62, 0, .12), (.62, 2, 0)]], '2': [[(0, .52, 0), (0, 0, 1), (1, 0, 1), (1, .86, .8), (0, 2, 0), (1, 2, 0)]],
         '3': [[(0, .34, 0), (0, 0, 1), (.96, 0, 1), (.96, .94, 1), (.42, .94, 0)], [(.42, .94, 0), (1, .94, 1), (1, 2, 1), (0, 2, 1), (0, 1.64, 0)]], '4': [[(.74, 2, 0), (.74, 0, .05), (0, 1.40, .05), (1, 1.40, 0)]],
         '5': [[(.94, 0, 0), (.10, 0, .05), (.04, .86, .1), (.35, .76, .3), (1, .76, 1), (1, 2, 1), (0, 2, 1), (0, 1.62, 0)]], '6': [[(.92, .30, 0), (.92, 0, 1), (0, 0, 1), (0, 2, 1), (1, 2, 1), (1, .86, 1), (0, .86, 1), (0, 1.3, 0)]],
         '7': [[(0, 0, 0), (1, 0, .1), (.36, 2, 0)]], '8': [[(.5, .94, 1), (.04, .94, 1), (.04, 0, 1), (.96, 0, 1), (.96, .94, 1), (.5, .94, 1)], [(.5, .94, 1), (1, .94, 1), (1, 2, 1), (0, 2, 1), (0, .94, 1), (.5, .94, 1)]],
         '9': [[(.08, 1.70, 0), (.08, 2, 1), (1, 2, 1), (1, 0, 1), (0, 0, 1), (0, 1.14, 1), (1, 1.14, 1), (1, .7, 0)]], 'A': [[(0, 2, 0), (0, 0, 1), (1, 0, 1), (1, 2, 0)], [(0, 1.25, 0), (1, 1.25, 0)]],
         'M': [[(0, 2, 0), (0, 0, .1), (.5, 1.1, .1), (1, 0, .1), (1, 2, 0)]], 'P': [[(0, 2, 0), (0, 0, .1), (1, 0, 1), (1, 1.15, 1), (0, 1.15, 0)]]}
# The same without slanting strokes, for blocks
SQUARE = {**DRAWN, '1': [[(.10, 0, 0), (.62, 0, .3), (.62, 2, 0)]], '2': [[(0, .32, 0), (0, 0, 1), (1, 0, 1), (1, .94, 1), (0, .94, 1), (0, 2, 1), (1, 2, 0)]], '4': [[(0, 0, 0), (0, 1.12, 1), (1, 1.12, 0)], [(1, 0, 0), (1, 2, 0)]],
          '5': [[(1, 0, 0), (0, 0, .5), (0, .86, .5), (1, .86, 1), (1, 2, 1), (0, 2, 1), (0, 1.68, 0)]], '7': [[(0, 0, 0), (1, 0, 1), (1, 2, 0)]]}


def drawn(text, o):
    x0, y0, x1, y1 = o['box']; lines = []; parts = text.split('\n'); D = {**(SQUARE if o.get('square') else DRAWN), **o.get('own', {})}
    if text == ':':
        out = []
        for y in (106, 164): q = o['pen'] * 1.05; out += [(67.5 + q * .4 * np.sin(a), y - q * .4 * np.cos(a), q * .75) for a in np.linspace(0, 2 * np.pi, POINTS // 2)]
        return out
    pen = o['pen'] * (1 if len(parts) == 1 else .58)
    for k, t in enumerate(parts):
        a, b = (y0, y1) if len(parts) == 1 else ((y0, y0 + (y1 - y0) * .43) if k == 0 else (y1 - (y1 - y0) * .43, y1))
        for s in D[t]:
            P = [np.array((x0 + x * (x1 - x0), a + y / 2 * (b - a))) for x, y, _ in s]; closed = s[0][:2] == s[-1][:2]; n = len(s); line = []
            for i, (p, (_, _, r)) in enumerate(zip(P, s)):
                if i in (0, n - 1): line.append(p); continue
                u, v = P[i - 1] - p, P[i + 1] - p; lu, lv = np.hypot(*u), np.hypot(*v); most = min(lu * (1 if i == 1 else .5), lv * (1 if i == n - 2 else .5), (x1 - x0) / 2) * r * o['corner']; f, g = p + u / lu * most, p + v / lv * most
                if o['cut'] or most < .5: line += [f, g]
                else: line += [p + (f - p) * (1 - np.sin(w * np.pi / 2)) + (g - p) * (1 - np.cos(w * np.pi / 2)) for w in np.linspace(0, 1, 14)]
            a_ = np.array(line); keep = [0] + [i for i in range(1, len(a_)) if np.hypot(*(a_[i] - a_[i - 1])) > .01]; a_ = a_[keep]; lines.append((a_, np.concatenate([[0], np.cumsum(np.hypot(*np.diff(a_, axis=0).T))]), closed))
    total = sum(d[-1] for _, d, _ in lines); many = [max(4, round(POINTS * d[-1] / total)) for _, d, _ in lines]
    while sum(many) != POINTS: i = int(np.argmax(many)); many[i] += 1 if sum(many) < POINTS else -1
    out = []
    for (a, d, closed), n in zip(lines, many):
        for v in np.linspace(0, d[-1], n): out.append((np.interp(v, d, a[:, 0]), np.interp(v, d, a[:, 1]), pen * (1 + o.get('bulge', 0) * (.5 if closed else np.sin(np.pi * min(v, d[-1] - v) / min(d[-1], 70)) * 2 - 1))))
    return out


def font_of(job):
    folder, font = job
    if isinstance(font, dict): return [(1, None, drawn(t, font)) for t in TEXTS]
    if folder == '-': return None
    font, w, h, *_ = font; out = [strokes(os.path.join(folder, font + '.ttf'), t, w, h) for t in TEXTS]
    return out


if __name__ == '__main__':
    from multiprocessing import Pool
    folder, to = sys.argv[1:3]; data = b''; sheet = Image.new('RGB', (13 * 70, len(FONTS) * 138), (16, 20, 28)) if len(sys.argv) > 3 else None
    with Pool(8) as pool: made = pool.map(font_of, [(folder, f) for f in FONTS], 1)
    size = len(TEXTS) * POINTS * 3; before = open(to, 'rb').read() if folder == '-' else b''
    for r, (glyphs, f) in enumerate(zip(made, FONTS)):
        if glyphs is None:          # As it was
            own = before[r * size:(r + 1) * size]; at = lambda k, i: (own[(k * POINTS + i) * 2], own[(k * POINTS + i) * 2 + 1], own[len(TEXTS) * POINTS * 2 + k * POINTS + i] / 4); glyphs = [(0, None, [at(k, i) for i in range(POINTS)]) for k in range(len(TEXTS))]; font = f[0]
        else: font, part = (f['name'], 1) if isinstance(f, dict) else (f[0], f[3] if len(f) > 3 else 1); glyphs = [(g, M, [(x, y, q * part) for x, y, q in s]) for g, M, s in glyphs]
        P = b''.join(bytes(min(max(round(v), 0), 255) for x, y, _ in s for v in (x, y)) for _, _, s in glyphs); R = b''.join(bytes(min(max(round(q * 4), 1), 255) for _, _, q in s) for _, _, s in glyphs); data += P + R
        print(font.ljust(16), ' '.join(f'{g * 100:.0f}' for g, _, _ in glyphs))
        if not sheet: continue
        d = ImageDraw.Draw(sheet)
        for k, (_, _, s) in enumerate(glyphs):
            for x, y, q in s: X, Y = k * 70 + x / 2, r * 138 + y / 2; d.ellipse((X - q / 2, Y - q / 2, X + q / 2, Y + q / 2), (110, 150, 200))
            for i, (x, y, q) in enumerate(s): X, Y = k * 70 + x / 2, r * 138 + y / 2; d.ellipse((X - 1, Y - 1, X + 1, Y + 1), (255, 60 + i * 2, 40))
    open(to, 'wb').write(data); print(len(FONTS), 'fonts,', len(data), 'bytes')
    if sheet: sheet.save(sys.argv[3])
