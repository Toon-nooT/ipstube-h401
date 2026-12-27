"""Digits that were cut through: what's inside follows their shape, from the rind to the middle"""
from personas43 import *
import numpy as np

PW, PH, UNIT = 324, 576, 240.0      # The picture on the front: pixels, and how many go in 1


def around(x, y): return (x + .675) * UNIT, (1.2 - y) * UNIT


def raster(o):
    """Which pixels a flat digit covers"""
    m = o.data; m.calc_loop_triangles(); M = np.zeros((PH, PW), bool); V = np.array([(v.co.x + o.location.x, v.co.y + o.location.y) for v in m.vertices]); Q = np.stack(around(V[:, 0], V[:, 1]), 1)
    for t in m.loop_triangles:
        a, b, c_ = Q[list(t.vertices)]; x0, y0 = np.maximum(np.floor(np.min((a, b, c_), 0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(np.max((a, b, c_), 0)).astype(int) + 1, (PW, PH))
        if x1 <= x0 or y1 <= y0: continue
        Y, X = np.mgrid[y0:y1, x0:x1] + .5; e = lambda p, q: (q[0] - p[0]) * (Y - p[1]) - (q[1] - p[1]) * (X - p[0]); A, B, C = e(a, b), e(b, c_), e(c_, a); M[y0:y1, x0:x1] |= ((A >= -1e-6) & (B >= -1e-6) & (C >= -1e-6)) | ((A <= 1e-6) & (B <= 1e-6) & (C <= 1e-6))
    return M


def depths(M):
    """How far each pixel in it is from the edge, and which pixel of the edge that is"""
    N = np.full((PH, PW, 2), -9999, float); P = np.pad(M, 1); rim = ~M & (P[:-2, 1:-1] | P[2:, 1:-1] | P[1:-1, :-2] | P[1:-1, 2:]); I = np.argwhere(rim); N[rim] = I; Y, X = np.mgrid[0:PH, 0:PW]; D = np.hypot(N[..., 0] - Y, N[..., 1] - X)
    for s in (128, 64, 32, 16, 8, 4, 2, 1, 1):
        for dy in (-s, 0, s):
            for dx in (-s, 0, s):
                S = np.full_like(N, -9999); a, b = slice(max(dy, 0), PH + min(dy, 0)), slice(max(-dy, 0), PH + min(-dy, 0)); c_, d = slice(max(dx, 0), PW + min(dx, 0)), slice(max(-dx, 0), PW + min(-dx, 0)); S[a, c_] = N[b, d]
                E = np.hypot(S[..., 0] - Y, S[..., 1] - X); w = E < D; D[w] = E[w]; N[w] = S[w]
    return np.where(M, D / UNIT, 0), N


def smooth(r, cells):
    """Soft noise, 0 to 1"""
    g = r.random((int(PH / cells) + 3, int(PW / cells) + 3)); Y, X = np.mgrid[0:PH, 0:PW] / cells; y, x = Y.astype(int), X.astype(int); u, v = Y - y, X - x; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (g[y, x] * (1 - v) + g[y, x + 1] * v) * (1 - u) + (g[y + 1, x] * (1 - v) + g[y + 1, x + 1] * v) * u


def hexa(q): return np.array([int(q[k:k + 2], 16) for k in (0, 2, 4)]) / 255.


def layers(d, stops):
    """Colours by how deep it is: (from, colour)..."""
    at = [s[0] for s in stops]; C = np.array([hexa(s[1]) for s in stops]); return np.stack([np.interp(d, at, C[:, k]) for k in range(3)], 2)


def over(I, q, a): return I * (1 - a[..., None]) + hexa(q) * a[..., None]


def spread(r, D, low, high, gap, most=400):
    """Points between two depths, not too close to each other"""
    P = np.argwhere((D > low) & (D < high)); r.shuffle(P); out = []
    for p in P[:6000]:
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > (gap * UNIT) ** 2 for q in out): out.append(p)
        if len(out) >= most: break
    return out


def drops(I, H, r, N, P, long_, wide, q, up=.6, shine=None):
    """Seeds, that point to the nearest edge"""
    Y, X = np.mgrid[0:PH, 0:PW]
    for p in P:
        t = math.atan2(p[0] - N[p[0], p[1], 0], p[1] - N[p[0], p[1], 1]) + r.normal(0, .25); dy, dx = Y - p[0], X - p[1]; u, v = (dx * math.cos(t) + dy * math.sin(t)) / (long_ * UNIT), (-dx * math.sin(t) + dy * math.cos(t)) / (wide * UNIT); e = np.hypot(u, v * (1.25 + .55 * np.clip(u, -1, 1))); a = np.clip((1 - e) * long_ * UNIT * .8, 0, 1); I = over(I, q, a); H = np.maximum(H, up * np.clip(1 - e ** 2, 0, 1))
        if shine: I = over(I, shine, np.clip(1 - np.hypot(dx + wide * UNIT * .3, dy + wide * UNIT * .4) / (wide * UNIT * .35), 0, 1) * .7)
    return I, H


def cells(r, N, D, gap):
    """Walls that go straight in from the edge, about this far apart: how close each pixel is to one, in pixels"""
    E = np.argwhere((D > 0) & (D < 1.6 / UNIT)); r.shuffle(E); S = []
    for p in E:
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > (gap * UNIT) ** 2 for q in S): S.append(p)
    A = np.sort(np.stack([np.hypot(N[..., 0] - q[0], N[..., 1] - q[1]) for q in S[:140]]), 0)[:2]; return A[1] - A[0]


def lay_cut(name, o):
    start(.05, samples=56); ground(o); y = 0; h = o.get('h', 1.72); font = o.get('font', 'chango'); a = num(name, font, bump(c(o['rind'], rough=o.get('rough', .6), coat=.3), o.get('grain', 60), .3, 4, .006), depth=.26, bevel=.03, at=(0, y, -.28), w=1.04, h=h)
    q = num(name, font, None or c('ffffff'), depth=0, bevel=0, at=(0, y, 0), w=1.04, h=h)
    if q:
        r = np.random.default_rng(nr(name) * 77 + len(font)); D, N = depths(raster(q)); I, H = o['inside'](D, N, r, float(D.max())); rgb = np.clip(I, 0, 1)
        def picture(A, plain):
            p = bpy.data.images.new('cut', PW, PH, float_buffer=plain); p.colorspace_settings.name = 'Non-Color' if plain else 'sRGB'; B = np.ones((PH, PW, 4), np.float32); B[..., :3] = A[::-1]; p.pixels.foreach_set(B.ravel()); p.update(); return p
        m = bpy.data.materials.new('cut'); m.use_nodes = True; t = m.node_tree; b = next(k for k in t.nodes if k.type == 'BSDF_PRINCIPLED'); uv = t.nodes.new('ShaderNodeUVMap'); i, j = t.nodes.new('ShaderNodeTexImage'), t.nodes.new('ShaderNodeTexImage'); i.image, j.image = picture(rgb, False), picture(np.repeat(H[..., None], 3, 2), True); u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value, u.inputs['Distance'].default_value = o.get('relief', .6), .02
        for s in (i, j): t.links.new(uv.outputs[0], s.inputs[0])
        t.links.new(i.outputs[0], b.inputs['Base Color']); t.links.new(j.outputs[0], u.inputs['Height']); t.links.new(u.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = o.get('wet', .28); b.inputs['Coat Weight'].default_value = o.get('coat', .5); t.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = o.get('glow', .10)
        while q.data.uv_layers: q.data.uv_layers.remove(q.data.uv_layers[0])      # The font's own
        L_ = q.data.uv_layers.new(name='UVMap'); q.location.z = -.018
        for l in q.data.loops: v = q.data.vertices[l.vertex_index].co; X, Y = around(v.x, v.y + y); L_.data[l.index].uv = (X / PW, 1 - Y / PH)
        q.data.materials.clear(); q.data.materials.append(m)
        s = o.get('shrink', 0)
    daylight(much=o.get('light', 235))


def melon(D, N, r, m):
    n = smooth(r, 9); I = layers(D + (n - .5) * .006, ((0, '14481a'), (.018, '2c7c2c'), (.026, 'a8d880'), (.040, 'f4f4dc'), (.052, 'ff9c90'), (.075, 'f43c48'), (.2, 'd82038'))); H = smooth(r, 3) * .16; return drops(I, H, r, N, spread(r, D, .078, m * .94, .125), .030, .018, '1a0c0c', .7, 'ffffff')
def kiwi(D, N, r, m):
    k = D / m; w = np.arctan2(N[..., 0] - np.mgrid[0:PH, 0:PW][0], N[..., 1] - np.mgrid[0:PH, 0:PW][1]); s = .5 + .5 * np.sin(w * 60 + smooth(r, 7) * 5); I = layers(k, ((0, '5c4020'), (.05, '7c5a2c'), (.09, '78b828'), (.5, '9cd838'), (.72, 'c8ec80'), (.82, 'f4f8d0'), (1, 'fffff0'))); I = I * (1 - .16 * (s * np.clip(1 - np.abs(k - .5) / .4, 0, 1))[..., None]); return drops(I, smooth(r, 3) * .15, r, N, spread(r, k, .52, .66, .030), .013, .0068, '14100c', .6)
def orange(D, N, r, m):
    W = cells(r, N, D, .15); n = smooth(r, 4); I = layers(D, ((0, 'e86008'), (.012, 'ff8c18'), (.019, 'fff0d0'), (.030, 'fff4dc'), (.033, 'ffa020'), (.2, 'ff8408'))); I = I * (.88 + .24 * n)[..., None]; a = np.clip(2.2 - W * .75, 0, 1) * (D > .03); a = np.maximum(a, np.clip((D - m * .90) * 90, 0, 1)); return over(I, 'fff0d0', a), n * .5 * (1 - a) + .3 * a
def avocado(D, N, r, m):
    k = D / m; I = layers(k + (smooth(r, 14) - .5) * .06, ((0, '20301a'), (.05, '34501c'), (.10, '88b030'), (.35, 'c4d860'), (.7, 'f0eca0'), (1, 'f8f0b0'))); H = smooth(r, 8) * .1; Y, X = np.mgrid[0:PH, 0:PW]
    for p in spread(r, k, .90, 2, .44, 3): R = m * .62 * UNIT; e = np.hypot(Y - p[0], X - p[1]) / R; I = over(I, 'c8b060', np.clip((1.12 - e) * R * .5, 0, 1)); I = over(I, '6c3414', np.clip((1 - e) * R, 0, 1)); I = over(I, 'd89058', np.clip(1 - np.hypot(Y - p[0] + R * .36, X - p[1] + R * .34) / (R * .42), 0, 1) * .8); H = np.maximum(H, np.sqrt(np.clip(1 - e * e, 0, 1)) * 2.2)
    return I, H
def log_(D, N, r, m):
    n = smooth(r, 22); w = D + (n - .5) * .022; s = .5 + .5 * np.sin(w * 190); I = layers(D, ((0, '3a2412'), (.016, '5c3a1e'), (.021, 'e8c48c'), (.09, 'd8a868'), (.2, 'b47c40'))); a = np.where(D > .021, s ** 2, 0) * .80; I = over(I, '64380f', a); W = cells(r, N, D, .42); b = np.clip(1.5 - W * .55, 0, 1) * (D > .05) * np.clip((D - .05) * 30, 0, 1); return over(I, '3c2010', b * .85), a * .3 + smooth(r, 3) * .25 - b
def geode(D, N, r, m):
    k = D + (smooth(r, 16) - .5) * .026; I = layers(k, ((0, '4c4844'), (.016, '6c645c'), (.022, 'e8e4dc'), (.030, '8c7cb0'), (.037, 'f0ecff'), (.044, '6c3cb0'), (.055, '9858e0'), (.2, 'c890ff'))); P = np.array(spread(r, D, .045, 9, .026, 700) or [(0, 0)]); Y, X = np.mgrid[0:PH, 0:PW]; best = np.full((PH, PW), 1e9); own = np.zeros((PH, PW), int)
    for i, p in enumerate(P): e = (Y - p[0]) ** 2 + (X - p[1]) ** 2; w = e < best; best[w] = e[w]; own[w] = i
    v = r.random(len(P))[own]; f = r.random(len(P))[own] * 6.28; slope = ((X - P[own, 1]) * np.cos(f) + (Y - P[own, 0]) * np.sin(f)) / 5; in_ = D > .046; I = np.where(in_[..., None], I * (.45 + .95 * v)[..., None] + np.clip(slope * .10, -.12, .30)[..., None], I); return I, np.where(in_, v * 1.6 + slope * .22, smooth(r, 3) * .5)
def agate(*q): 
    def f(D, N, r, m):
        k = (D + (smooth(r, 26) - .5) * .030 + (smooth(r, 9) - .5) * .006) / m; stops = [(0, q[0])] + [((i + 1) / 13, q[1 + (i * 5 + i // 3) % (len(q) - 1)]) for i in range(13)]; I = layers(np.repeat(1, 1) * k, tuple((min(a, 9), b) for a, b in stops)); s = .5 + .5 * np.sin(k * 90); return I * (.86 + .20 * s)[..., None], smooth(r, 30) * .1
    return f
def jaw(D, N, r, m):
    C = ('ff4060', 'ffffff', 'ffb020', 'fff050', 'ffffff', '50d860', '40b8ff', 'ffffff', 'a060f0', 'ff70c0'); i = (D / .021).astype(int) % 10 ; return np.array([hexa(q) for q in C])[i], smooth(r, 40) * .1
def pizza(D, N, r, m):
    n = smooth(r, 10); I = layers(D + (n - .5) * .012, ((0, 'b06820'), (.018, 'e8a850'), (.034, 'd08838'), (.040, 'c83018'), (.050, 'e85820'), (.058, 'ffd458'), (.2, 'ffc838'))); I = np.where((D > .058)[..., None], I * (.86 + .24 * smooth(r, 6))[..., None], I); H = np.where(D < .036, 1.2 * np.sin(np.clip(D / .036, 0, 1) * 3.1), n * .3); Y, X = np.mgrid[0:PH, 0:PW]
    for p in spread(r, D, m * .70, 9, .20, 9): R = .066 * UNIT; e = np.hypot(Y - p[0], X - p[1]) / R; a = np.clip((1 - e) * R, 0, 1); I = over(I, 'c02c20', a); I = over(I, '801810', a * np.clip((e - .8) * 5, 0, 1)); I = over(I, 'f08068', a * (smooth(r, 3) > .72)); H = np.where(a > 0, .9, H)
    for p in spread(r, D, .06, 9, .085, 26): e = np.hypot((Y - p[0]) / 5, (X - p[1]) / 3); I = over(I, '3c8828', np.clip((1 - e) * 3, 0, 1))
    return I, H
def sushi(D, N, r, m):
    I = layers(D, ((0, '101c14'), (.020, '1c3020'), (.024, 'f8f8f0'), (.2, 'f8f8f0'))); H = np.zeros((PH, PW)); Y, X = np.mgrid[0:PH, 0:PW]
    for p in spread(r, D, .026, m * .66, .017, 900): t = r.random() * 3.14; dy, dx = Y - p[0], X - p[1]; e = np.hypot((dx * math.cos(t) + dy * math.sin(t)) / 4.2, (-dx * math.sin(t) + dy * math.cos(t)) / 2.2); w = e < 1; H[w] = np.maximum(H[w], (1 - e[w] ** 2) * .9); I[w] = I[w] * (.90 + .1 * (1 - e[w]))[:, None]
    f = smooth(r, 34); a = np.clip((D - m * .60) * 220, 0, 1); q = np.where((f < .45)[..., None], hexa('ff7848'), np.where((f < .60)[..., None], hexa('fff0a0'), hexa('70b840'))); s = .5 + .5 * np.sin((X + Y) * .5); q = q * (.92 + .10 * s)[..., None]; return I * (1 - a[..., None]) + q * a[..., None], H * (1 - a) + a * .8
def onion(D, N, r, m):
    k = D + (smooth(r, 24) - .5) * .008; s = np.abs(((k / .040) % 1) - .5) * 2; I = layers(D, ((0, '6c1848'), (.010, '9c2868'), (.018, 'f8e8f4'), (.2, 'fff8fc'))); return over(I, '8c1c68', np.where(D > .014, np.clip((s - .50) * 3.4, 0, 1), 0) * .95), s * .5
def egg(D, N, r, m):
    n = (smooth(r, 14) - .5); k = D + n * .02; I = layers(k, ((0, 'a86828'), (.012, 'f0d8a8'), (.024, 'fffcf4'), (.2, 'ffffff'))); a = np.clip((D - m * .52) * 260, 0, 1); q = layers(D / m, ((.5, 'ff9808'), (.75, 'ffb818'), (1, 'ffd848'))); return I * (1 - a[..., None]) + q * a[..., None], a * np.sqrt(np.clip((D / m - .52) / .48, 0, 1)) * 2.4 + n * .5


# ---- Ottoline Fairfax, cuts everything open to see how it was made, Kew ----
big('Food', lay_cut,
    cut_melon=dict(inside=melon, rind='2c7028', bg='060c08'), cut_kiwi=dict(inside=kiwi, rind='6c4c24', rough=.9, bg='080c06', font='sigmarone'), cut_orange=dict(inside=orange, rind='f07810', bg='0e0804', font='rammettoone'), cut_avocado=dict(inside=avocado, rind='24381c', bg='080c06', font='sigmarone'),
    cut_onion=dict(inside=onion, rind='7c2050', bg='0c060c', font='rammettoone'), cut_pizza=dict(inside=pizza, rind='c88038', rough=.9, wet=.4, bg='0e0806', font='sigmarone'), cut_sushi=dict(inside=sushi, rind='14241a', rough=.8, wet=.4, bg='080a0c', font='chango'), fried_egg=dict(inside=egg, rind='f4e4c0', bg='0a0a10', font='chango', relief=.9))
big('Nature', lay_cut,
    cut_log=dict(inside=log_, rind='4c3018', rough=1, wet=.8, coat=0, bg='0a0806', font='sigmarone'), cut_geode=dict(inside=geode, rind='58524c', rough=1, wet=.12, coat=1, relief=1, bg='08060e', font='chango'),
    cut_agate=dict(inside=agate('283848', '1c5c90', '70b8e0', 'e8f4ff', '3888c0', '103c68', 'b0d8f0'), rind='404850', rough=.9, wet=.08, coat=1, bg='04080e', font='rammettoone'), cut_ember_agate=dict(inside=agate('40302c', 'a83818', 'f08c30', 'ffe8c8', 'd05020', '6c1c10', 'ffb860'), rind='4c3c34', rough=.9, wet=.08, coat=1, bg='0c0604', font='sigmarone'))
big('Children', lay_cut,
    cut_jawbreaker=dict(inside=jaw, rind='ff4060', wet=.1, coat=1, bg='0a0812', font='chango'))
