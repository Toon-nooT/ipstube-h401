"""The points of the live face delaunay: python live-mesh.py RussoOne.ttf ../../firmware/src/LiveMeshPoints.h [preview.png]

For each digit, ':', AM, PM and nothing: OUTLINE points along the outline of the letter, corners first, and AROUND points spread evenly over the
rest of the display. A point has the same number in all of them, and is as near to where it was as can be, so on the way from one digit to the
next they don't all cross. Needs numpy, scipy, Pillow and fontTools.
"""
import math
import sys
import numpy as np
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from scipy.optimize import linear_sum_assignment
from scipy.spatial import Delaunay, cKDTree
from PIL import Image, ImageDraw

W, H, OUTLINE, AROUND, LEFT, UP = 135, 240, 30, 20, 24, 8        # LEFT and UP: how far they may be outside of the display
font = TTFont(sys.argv[1]); glyphs, cmap = font.getGlyphSet(), font.getBestCmap()


def contours(c):
    pen = DecomposingRecordingPen(glyphs); glyphs[cmap[ord(c)]].draw(pen); out, L = [], []
    for how, p in pen.value:
        if how == 'moveTo': L = [p[0]]
        elif how == 'lineTo': L.append(p[0])
        elif how == 'qCurveTo':
            q = [L[-1], *p]
            for i in range(1, len(q) - 1):
                a, b = L[-1], q[i]; e = q[i + 1] if i == len(q) - 2 else ((q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2); L += [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * e[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * e[1]) for t in np.linspace(.125, 1, 8)]
        elif how == 'curveTo': a, (b, d, e) = L[-1], p; L += [tuple((1 - t) ** 3 * a[k] + 3 * t * (1 - t) ** 2 * b[k] + 3 * t * t * (1 - t) * d[k] + t ** 3 * e[k] for k in (0, 1)) for t in np.linspace(.125, 1, 8)]
        elif how in ('closePath', 'endPath'):
            q = [p for i, p in enumerate(L) if math.dist(p, L[i - 1]) > 1e-6]; out.append(np.array(q, float))
    return out


def fitted(C, cx, cy, wide, high, up=None):
    P = np.concatenate(C); lo, hi = P.min(0), P.max(0); sy = high / (hi[1] - lo[1]); sx = min(wide / (hi[0] - lo[0]), sy * 1.15 if up is None else up); return [np.stack([cx + (c[:, 0] - (lo[0] + hi[0]) / 2) * sx, cy - (c[:, 1] - (lo[1] + hi[1]) / 2) * sy], 1) for c in C], sx


SIDE = fitted(contours('0'), 0, 0, 100, 186)[1]


def shape(t):
    if t == ':': return [np.stack([67.5 + 17 * np.cos(a), y + 17 * np.sin(a)], 1) for y in (86, 154) for a in [np.linspace(0, math.tau, 40, endpoint=False)]]
    if t in 'ap': return fitted(contours(t.upper()), 67.5, 74, 84, 78)[0] + fitted(contours('M'), 67.5, 166, 96, 78)[0]
    return [] if t == ' ' else fitted(contours(t), 67.5, 120, 104, 186, SIDE * (1.15 if t == '1' else 1.12))[0]


def along(C, OUTLINE=OUTLINE, heavy={}):
    """That many points on it: the corners, and the rest where the gaps are widest"""
    parts = []
    for k, c in enumerate(C):
        a, b = c - np.roll(c, 1, 0), np.roll(c, -1, 0) - c; turn = np.abs((np.degrees(np.arctan2(b[:, 1], b[:, 0]) - np.arctan2(a[:, 1], a[:, 0])) + 180) % 360 - 180); near = np.minimum(np.hypot(*a.T), np.hypot(*b.T)); at = [i for i in np.nonzero(turn > 34)[0]] or [0]
        for i, j in zip(at, at[1:] + [at[0] + len(c)]): parts.append((k, np.array([c[m % len(c)] for m in range(i, j + 1)])))
    long_ = [np.hypot(*np.diff(p, axis=0).T).sum() * heavy.get(i, 1) for i, (_, p) in enumerate(parts)]; n = [1] * len(parts); assert len(n) <= OUTLINE, len(n)
    while sum(n) < OUTLINE: i = max(range(len(n)), key=lambda i: long_[i] / n[i]); n[i] += 1
    P, after, part = [], [], []
    for k in range(len(C)):
        first = len(P)
        for z, ((q, p), m) in enumerate(zip(parts, n)):
            if q == k: part += [z] * m; d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); P += [(np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1])) for u in d[-1] * np.arange(m) / m]
        after += [i + 1 for i in range(first, len(P) - 1)] + [first]
    return np.array(P), np.array(after), part


def filled(C):
    I = Image.new('1', (W + 2 * LEFT, H + 2 * UP)); M = np.zeros((H + 2 * UP, W + 2 * LEFT), bool)
    for c in C: J = I.copy(); ImageDraw.Draw(J).polygon([(x + LEFT, y + UP) for x, y in c], 1); M ^= np.array(J)
    return M


def spread(P, still, C, rounds):
    """Every free point to the middle of what's nearest to it, some times over"""
    M = filled(C); y, x = np.nonzero(~M); S = np.stack([x + .5 - LEFT, y + .5 - UP], 1); S = S[(x + y) % 2 == 0]
    if len(still): S = S[cKDTree(still).query(S)[0] > 11]
    for _ in range(rounds):
        near = cKDTree(np.concatenate([P, still]) if len(still) else P).query(S)[1]
        for i in range(len(P)):
            if (near == i).any(): P[i] += (S[near == i].mean(0) - P[i]) * .8
    return P


r = np.random.default_rng(4); start = spread(np.stack([r.uniform(-LEFT, W + LEFT, AROUND), r.uniform(-UP, H + UP, AROUND)], 1), np.zeros((0, 2)), [], 30)


def sound(t):
    """Points for which every piece of the outline is an edge of the triangulation, also when they wobble. Where one isn't there's more of them."""
    C, many, heavy, best = shape(t), 14 if t == ':' else OUTLINE, {}, None
    for tries in range(90):
        Q, after, part = along(C, many, heavy); A = spread(np.concatenate([Q[:0], start]), Q, C, 26); P = np.concatenate([Q, A]); lost = {}
        for z in range(7):
            E = {frozenset((int(s[i]), int(s[i - 1]))) for s in Delaunay(P + (np.random.default_rng(z).normal(0, 1.1, P.shape) if z else 0)).simplices for i in range(3)}
            for i in range(len(Q)):
                if frozenset((i, int(after[i]))) not in E: lost[part[i]] = lost.get(part[i], 0) + 1
        if best is None or sum(lost.values()) < best[0]: best = sum(lost.values()), Q, after
        if not lost: break
        for z in lost: heavy[z] = heavy.get(z, 1) * 1.22
    print(repr(t), 'pieces lost in 7 tries:', best[0]); return best[1:]


L = {t: sound(t) for t in '0123456789:ap'}
home = np.concatenate([L[t][0] for t in '0235689']); home = home[r.permutation(len(home))[:OUTLINE]]; out = []
for t in [*'0123456789', ':', 'a', 'p', ' ']:
    if t == ' ': P = spread(np.concatenate([home + r.normal(0, 2, home.shape), start]), np.zeros((0, 2)), [], 30); out.append((P, np.arange(OUTLINE))); continue
    Q, after = L[t]
    if len(Q) < OUTLINE:          # The others go where there's room, and have none that comes after them
        A = spread(np.concatenate([home[len(Q):] + r.normal(0, 2, (OUTLINE - len(Q), 2)), start]), Q, shape(t), 30); after = np.concatenate([after, np.arange(len(Q), OUTLINE)]); Q, A = np.concatenate([Q, A[:OUTLINE - len(Q)]]), A[OUTLINE - len(Q):]
        _, slot = linear_sum_assignment(((home[:, None] - Q[None]) ** 2).sum(2)); out.append((np.concatenate([Q[slot], A]), np.argsort(slot)[after[slot]])); continue
    _, slot = linear_sum_assignment(((home[:, None] - Q[None]) ** 2).sum(2)); back = np.argsort(slot); A = spread(start.copy(), Q, shape(t), 26); out.append((np.concatenate([Q[slot], A]), back[after[slot]]))
rows = lambda v, n=34: ',\n\t\t'.join(', '.join(map(str, v[i:i + n])) for i in range(0, len(v), n)); u8 = lambda P: [int(v) for p in np.round(P + [LEFT, UP]).clip(0, 255) for v in p]
open(sys.argv[2], 'w', newline='\n').write(f'''#ifndef _LIVE_MESH_POINTS_H
#define _LIVE_MESH_POINTS_H

#include <stdint.h>

// Generated by tools/facekit/live-mesh.py from the font Russo One, which has the SIL Open Font License. For 0 to 9, ':', AM, PM and nothing: first the
// points along the outline, x and y, then those around it, and for each on the outline which one comes after it:
// itself if it's not on the outline after all.
static const uint8_t MESH_OUTLINE = {OUTLINE}, MESH_AROUND = {AROUND}, MESH_POINTS = MESH_OUTLINE + MESH_AROUND, MESH_LEFT = {LEFT}, MESH_UP = {UP};
static const uint8_t meshPoints[14][MESH_POINTS][2] = {{
''' + '\n'.join('\t{ ' + rows(['{ %d, %d }' % tuple(q) for q in np.array(u8(P)).reshape(-1, 2)], 17) + ' },' for P, _ in out) + f'''
}};
static const uint8_t meshAfter[14][MESH_OUTLINE] = {{
''' + '\n'.join('\t{ ' + rows([int(v) for v in a], 64) + ' },' for _, a in out) + '\n};\n\n#endif\n')
if len(sys.argv) > 3:
    I = Image.new('RGB', (14 * 280, 490), (10, 14, 30)); d = ImageDraw.Draw(I)
    for k, (P, a) in enumerate(out):
        for tri in Delaunay(P).simplices: d.polygon([(k * 280 + 5 + P[i][0] * 2, 5 + P[i][1] * 2) for i in tri], outline=(60, 90, 140))
        for i in range(OUTLINE if k < 13 else 0): d.line([(k * 280 + 5 + P[j][0] * 2, 5 + P[j][1] * 2) for j in (i, a[i])], (250, 220, 80), 3)
    I.save(sys.argv[3])
