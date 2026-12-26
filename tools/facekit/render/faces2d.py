"""The faces that are grown or calculated:  python faces2d.py face out_dir [name ...]   (numpy, scipy, pillow)
Writes out_dir/<name>.png at three times the size of a display. `silk` writes heights for faces3d.py instead."""
import math, os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

S = 3
W, H = 135 * S, 240 * S
FONTS = os.environ.get('FACEKIT_FONTS', os.path.join(os.environ.get('LOCALAPPDATA', '.'), 'facekit', 'fonts'))
TEXT = {'colon': ':', 'space': '', 'am': 'A\nM', 'pm': 'P\nM'}


def mask(name, font, w=100, h=185, k=S, dy=0, stretch=1.35):
    """The digit, 0 to 1, in a box of w x h display pixels in the middle, on a grid of k per display pixel"""
    text, out = TEXT.get(name, name), Image.new('L', (135 * k, 240 * k), 0)
    if not text:
        return np.zeros((240 * k, 135 * k), np.float32)
    f = ImageFont.truetype(os.path.join(FONTS, font + '.ttf'), 600)
    parts = []
    for ch in text.split('\n'):
        b = f.getbbox(ch)
        g = Image.new('L', (b[2] - b[0], b[3] - b[1]), 0)
        ImageDraw.Draw(g).text((-b[0], -b[1]), ch, font=f, fill=255)
        parts.append(g)
    if text == ':':
        h, w = h * 0.5, w * 0.4
    each = (h * k - 8 * k * (len(parts) - 1)) / len(parts)
    y = 120 * k + dy * k - h * k / 2
    for g in parts:
        sy = each / g.height
        sx = min(w * k / g.width, sy * (1.0 if text in ':1' else stretch))
        g = g.resize((max(1, round(g.width * sx)), round(each)), Image.LANCZOS)
        out.paste(g, (round(67.5 * k - g.width / 2), round(y)))
        y += each + 8 * k
    return np.asarray(out, np.float32) / 255


def noise(shape, size, rng, octaves=4):
    out, amp, total = np.zeros(shape, np.float32), 1.0, 0
    for _ in range(octaves):
        g = rng.random((int(shape[0] / size) + 4, int(shape[1] / size) + 4)).astype(np.float32)
        yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32) / size + 1
        out += amp * nd.map_coordinates(g, [yy, xx], order=3, mode='nearest')
        total += amp; amp /= 2; size = max(size / 2, 1.5)
    return out / total


def ramp(v, stops):
    p, c = zip(*stops)
    return np.stack([np.interp(v, p, [q[i] for q in c]) for i in range(3)], -1)


def lit(height, normal_z=1.0):
    gy, gx = np.gradient(height)
    n = np.stack([-gx, -gy, np.full_like(gx, normal_z)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def shine(n, d, power):
    d = np.array(d, np.float32); h = d / np.linalg.norm(d) + np.array([0, 0, 1]); h /= np.linalg.norm(h)
    return np.clip((n * h).sum(-1), 0, 1) ** power


def save(rgb, path, gamma=True):
    v = np.clip(rgb, 0, None)
    if gamma:
        v = np.where(v <= 1, v, 1 + (v - 1) * 0)       # Clipped highlights
        v = np.clip(v, 0, 1) ** (1 / 2.2)
    Image.fromarray((np.clip(v, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((W, H), Image.LANCZOS).save(path)


def bloom(rgb, r, much):
    return rgb + much * np.stack([nd.gaussian_filter(np.clip(rgb[..., i] - 0.35, 0, None), r) for i in range(3)], -1)


def copper_crystal(name, path):
    """Copper that grew into ferns, thick and bright in the digit and thin and tarnished around it"""
    rng = np.random.default_rng(3)
    k, q = 3, 2
    m = mask(name, 'RussoOne', 92, 178, k, stretch=1.6) > 0.5
    ny, nx = m.shape
    hi = Image.fromarray((m * 255).astype(np.uint8)).resize((nx * q, ny * q), Image.LANCZOS)
    within = np.asarray(hi) > 127
    out = nd.distance_transform_edt(~within)
    gy, gx = np.gradient(nd.gaussian_filter(out - nd.distance_transform_edt(within), 5))
    height = np.zeros((ny * q, nx * q), np.float32)

    def fern(x, y, a, length, top, where, level=0, side=0.5):
        step, n = 3.0 * q, max(int(length / (3.0 * q)), 1)
        tile = Image.new('F', (nx * q, ny * q), 0) if level == 0 else fern.tile
        fern.tile = tile
        dr = ImageDraw.Draw(tile)
        bend = rng.normal(0, 0.006)
        for i in range(n):
            left = 1 - i / n
            x1, y1 = x + math.cos(a) * step, y + math.sin(a) * step
            w = max(1, round((3.4 - 1.15 * level) * q * (0.35 + 0.65 * left)))
            if level < 2 and i > 0 and (level or i % 2):
                for t in (-1, 1):
                    L = length * side * min(1, left * 1.15) * (0.8 + 0.3 * rng.random())
                    if L > 3 * q:
                        fern(x, y, a + t * 1.02, L, top - 3 - level, where, level + 1, 0.4)
            dr.line((x, y, x1, y1), fill=top - 0.12 * i, width=w)
            dr.ellipse((x1 - w / 2, y1 - w / 2, x1 + w / 2, y1 + w / 2), fill=top - 0.12 * i)
            x, y, a = x1, y1, a + bend
        if level == 0:
            r = int(length * 1.1 + 20)
            v = np.asarray(tile, np.float32) * where
            np.maximum(height, v, out=height)

    # Around it: from the edge outwards
    rim = np.argwhere(within & (nd.distance_transform_edt(within) < 1.5))
    if not len(rim):
        rim = np.array([[ny * q - 1, x] for x in range(0, nx * q, 7)]); gy, gx = np.full_like(gy, -1.0), np.zeros_like(gx)
    pick = rim[rng.permutation(len(rim))]
    chosen = []
    for y, x in pick:
        if all((y - v) ** 2 + (x - u) ** 2 > (24 * q) ** 2 for v, u in chosen):
            chosen.append((y, x))
    for y, x in chosen:
        fern(x, y, math.atan2(gy[y, x], gx[y, x]) + rng.normal(0, 0.12), rng.uniform(48, 105) * q, 16, ~within)
    # The digit: crystals over and over each other
    if within.any():
        cells = np.argwhere(within)
        for y, x in cells[rng.permutation(len(cells))[:170]]:
            fern(x, y, rng.uniform(0, 6.283), rng.uniform(46, 95) * q, 22 + rng.uniform(0, 16), within)
    h = np.asarray(Image.fromarray(height).resize((nx, ny), Image.BOX))
    solid = np.asarray(Image.fromarray((height > 0).astype(np.float32)).resize((nx, ny), Image.BOX))
    n = lit(nd.gaussian_filter(h, 0.55) * 0.55, 1.0)
    dig = m.astype(np.float32)
    dist = nd.distance_transform_edt(~m) / 150
    copper = ramp(np.clip(h / 38, 0, 1), [(0, (0.22, 0.045, 0.02)), (0.5, (0.85, 0.24, 0.08)), (1, (1.0, 0.46, 0.2))])
    old = ramp(np.clip(dist, 0, 1), [(0, (0.34, 0.11, 0.05)), (0.35, (0.10, 0.09, 0.07)), (1, (0.02, 0.13, 0.12))])
    base = copper * dig[..., None] + old * (1 - dig[..., None])
    diff = np.clip((n * np.array([-0.5, -0.65, 0.58])).sum(-1), 0, 1)[..., None]
    rgb = base * (0.08 + 0.95 * diff) + base ** 0.45 * (shine(n, (-0.6, -0.8, 0.6), 24)[..., None] * (0.25 + 1.3 * dig[..., None])) + np.array([0.3, 0.5, 0.9]) * shine(n, (0.9, 0.55, 0.4), 16)[..., None] * 0.22
    under = np.array([0.07, 0.014, 0.008]) * dig[..., None] + np.array([0.004, 0.006, 0.009]) * (1 - dig[..., None])
    save(bloom(under * (1 - solid[..., None]) + rgb * solid[..., None], 5, 0.3), path)


def river_delta(name, path):
    """A river network that drains into the digit, or out of it, coloured by how much water there is"""
    rng = np.random.default_rng(11)
    k = 3
    m = mask(name, 'Anton', 88, 176, k) > 0.5
    ny, nx = m.shape
    land = noise(m.shape, 40, rng, 5)
    cost = np.exp(rng.normal(0, 0.75, m.shape)) * (0.35 + land * 1.6)
    cost[m] = 0.0005
    idx = np.arange(ny * nx).reshape(ny, nx)
    rows, cols, vals = [], [], []
    for dy, dx, L in ((0, 1, 1), (1, 0, 1), (1, 1, 1.414), (1, -1, 1.414)):
        a = idx[:ny - dy, max(0, -dx):nx - max(0, dx)]; b = idx[dy:, max(0, dx):nx + min(0, dx)] if dx >= 0 else idx[dy:, :nx + dx]
        c = (cost.ravel()[a] + cost.ravel()[b]) / 2 * L
        rows += [a.ravel(), b.ravel()]; cols += [b.ravel(), a.ravel()]; vals += [c.ravel(), c.ravel()]
    G = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(ny * nx, ny * nx))
    if m.any():
        src = int(idx[m][len(idx[m]) // 2])
        roots = idx[m]
    else:
        src = int(idx[ny - 1, nx // 2]); roots = np.array([src])
    dist, prev = dijkstra(G, indices=src if name not in ('colon', 'am', 'pm') else src, return_predecessors=True)
    flow = np.ones(ny * nx, np.float64)
    for c in np.argsort(-dist):
        q = prev[c]
        if q >= 0:
            flow[q] += flow[c]
    flow = flow.reshape(ny, nx)
    flow[m] = 1
    q = np.log(flow)
    wide = np.zeros(m.shape, np.float32)
    for lo, r in ((3.4, 0), (4.8, 0.7), (6.0, 1.3), (7.2, 2.1), (8.2, 3.2), (9.2, 4.4)):
        w = np.where(q > lo, np.clip((q - 2.6) / 5.5, 0, 1), 0).astype(np.float32)
        wide = np.maximum(wide, w if r == 0 else nd.grey_dilation(w, footprint=disk(r)))
    wide = nd.gaussian_filter(wide, 0.7)
    near = nd.distance_transform_edt(~m) / (60 * k / 3)
    water = ramp(np.clip(near, 0, 1.6), [(0, (0.35, 1.0, 0.92)), (0.35, (0.05, 0.62, 0.78)), (0.9, (0.10, 0.22, 0.62)), (1.6, (0.22, 0.08, 0.36))])
    hills = lit(nd.gaussian_filter(land, 1.2) * 60 - nd.gaussian_filter(wide, 2) * 5, 1.0)
    shade = np.clip((hills * np.array([-0.6, -0.6, 0.53])).sum(-1), 0, 1)
    ground = ramp(land, [(0.25, (0.012, 0.011, 0.012)), (0.5, (0.035, 0.024, 0.018)), (0.8, (0.085, 0.05, 0.028))]) * (0.12 + 0.75 * shade[..., None])
    d = nd.distance_transform_edt(m)
    ripple = noise(m.shape, 26, rng, 5)
    body = ramp(np.clip(d / 26 + (ripple - 0.5) * 1.5 * np.clip(d / 10, 0, 1), 0, 1), [(0, (0.75, 1.0, 0.9)), (0.10, (0.10, 0.80, 0.80)), (0.32, (0.01, 0.30, 0.50)), (0.7, (0.004, 0.09, 0.25)), (1, (0.002, 0.03, 0.13))])
    a = nd.gaussian_filter(m.astype(np.float32), 0.8)[..., None]
    rgb = ground * (1 - np.clip(wide * 1.5, 0, 1)[..., None]) + water * (np.clip(wide * 1.5, 0, 1) ** 1.1)[..., None]
    save(bloom(rgb * (1 - a) + body * a, 7, 0.35), path)


def disk(r):
    n = int(math.ceil(r)); y, x = np.mgrid[-n:n + 1, -n:n + 1]
    return x * x + y * y <= (r + 0.3) ** 2


def iron_filings(name, path):
    """Iron filings around a magnet in the shape of the digit"""
    rng = np.random.default_rng(5)
    k = 3
    m = mask(name, 'AlfaSlabOne', 92, 172, k)
    b = m > 0.5
    ny, nx = b.shape
    pad = 240
    yy, xx = np.mgrid[0:ny + 2 * pad, 0:nx + 2 * pad]
    big = np.pad(b, pad).astype(np.float32)
    pole = np.where((yy - pad) < ny / 2, 1.0, -1.0) * big       # North above, south below
    if not b.any():
        pole[pad + ny // 2 - 6:pad + ny // 2 + 6, pad - 60] = 40; pole[pad + ny // 2 - 6:pad + ny // 2 + 6, pad + nx + 60] = -40
    r = np.hypot(yy - yy.shape[0] // 2, xx - xx.shape[1] // 2) + 3
    pot = np.real(np.fft.ifft2(np.fft.fft2(pole) * np.fft.fft2(np.fft.ifftshift(1 / r))))
    gy, gx = np.gradient(nd.gaussian_filter(pot, 2.0))
    gy, gx = gy[pad:-pad, pad:-pad], gx[pad:-pad, pad:-pad]
    much = np.hypot(gx, gy); much = much / np.percentile(much, 97)
    q = 2
    base = Image.new('RGB', (nx * q, ny * q), (9, 10, 13))
    dr = ImageDraw.Draw(base)
    out = nd.distance_transform_edt(~b)
    pts = np.stack([rng.uniform(0, ny, 70000), rng.uniform(0, nx, 70000)], 1)
    order = []
    clump = noise(b.shape, 9, rng, 2)
    for y, x in pts:
        i, j = int(y), int(x)
        if b[i, j]: continue
        s = min(much[i, j], 1.6)
        # They bunch up into lines, and there are most near the magnet
        if rng.random() > 0.10 + 0.8 * min(s, 1) or clump[i, j] < 0.40 - 0.25 * s: continue
        order.append((s + rng.random() * 0.3, y, x))
    light = np.array([-0.5, -0.86])
    for s, y, x in sorted(order):
        i, j = int(y), int(x)
        a = math.atan2(gy[i, j], gx[i, j]) + rng.normal(0, 0.10)
        L = (5 + 13 * min(s, 1.2)) * (0.6 + 0.7 * rng.random()) * q / 2
        ca, sa = math.cos(a), math.sin(a)
        x0, y0, x1, y1 = (x * q - ca * L), (y * q - sa * L), (x * q + ca * L), (y * q + sa * L)
        dr.line((x0 + 2, y0 + 3, x1 + 2, y1 + 3), fill=(1, 1, 2), width=4)
        g = abs(-sa * light[0] + ca * light[1])
        v = 34 + 215 * g ** 2 * (0.6 + 0.4 * rng.random())
        dr.line((x0, y0, x1, y1), fill=(int(v * 0.95), int(v * 0.98), min(255, int(v * 1.06))), width=3)
    rgb = (np.asarray(base.resize((nx, ny), Image.LANCZOS), np.float32) / 255) ** 2.2
    d = nd.distance_transform_edt(b)
    h = np.minimum(d, 15.0); h = nd.gaussian_filter(15 - (15 - h) ** 2 / 15, 1.0) * 0.8 + 0.5 * noise(b.shape, 5, rng, 2)
    n = lit(h, 1.2)
    split = np.clip((np.mgrid[0:ny, 0:nx][0] - ny / 2) / 1.5 + 0.5, 0, 1)[..., None]
    paint = np.array([0.62, 0.006, 0.012]) * (1 - split) + np.array([0.30, 0.32, 0.36]) * split
    diff = np.clip((n * np.array([-0.42, -0.62, 0.66])).sum(-1), 0, 1)[..., None]
    glare = np.clip(1 - np.abs((np.mgrid[0:ny, 0:nx][1] * 0.8 + np.mgrid[0:ny, 0:nx][0] - ny * 0.52) / 90), 0, 1)[..., None] ** 2
    mag = paint * (0.03 + 0.62 * diff ** 1.6 + 0.5 * glare) + (0.75 * shine(n, (-0.5, -0.8, 0.4), 40) + 0.12 * shine(n, (0.6, 0.6, 0.5), 12))[..., None]
    a = nd.gaussian_filter(b.astype(np.float32), 0.7)[..., None]
    sh = nd.gaussian_filter(np.roll(b, (5, 4), (0, 1)).astype(np.float32), 5)[..., None]
    save(rgb * (1 - 0.65 * sh) * (1 - a) + mag * a, path)


def relief_lines(name, path):
    """Straight lines of light that bend over a digit that isn't drawn"""
    rng = np.random.default_rng(2)
    k, q = 3, 2
    m = mask(name, 'TitanOne', 104, 186, k, stretch=1.6) > 0.5
    ny, nx = m.shape
    d = nd.distance_transform_edt(m)
    h = np.sqrt(np.clip(1 - (1 - np.clip(d / 36, 0, 1)) ** 2, 0, 1))
    h = nd.gaussian_filter(h, 2.2)
    img = np.zeros((ny * q, nx * q, 3), np.float32)
    n, X = 62, np.arange(nx * q)
    hue = ramp(np.linspace(0, 1, n), [(0, (0.10, 0.75, 1.0)), (0.38, (0.45, 0.35, 1.0)), (0.68, (1.0, 0.22, 0.55)), (1, (1.0, 0.62, 0.15))])
    top = np.full(nx * q, 1e9)
    layers = []
    for i in reversed(range(n)):        # From the front to the back: what's in front hides
        y = (i + 0.7) / n * ny
        line = nd.map_coordinates(h, [np.full(nx * q, y), X / q], order=1, mode='nearest')
        s = (y - line * 27 + 9) * q
        show = s < top
        layers.append((i, s, show, line))
        top = np.minimum(top, s)
    for i, s, show, line in layers:
        for w, much in ((1.9, 1.0),):
            lo = np.floor(s).astype(int)
            for o in range(-3, 4):
                yy = lo + o
                ok = (yy >= 0) & (yy < ny * q) & show
                # A steep line is as thick as a flat one
                g = np.sqrt(1 + np.gradient(s) ** 2)
                v = np.clip(w + 0.5 - np.abs(yy - s) / np.minimum(g, 3.2), 0, 1) * (0.07 + 1.1 * line ** 0.6)
                img[yy[ok], X[ok]] = np.maximum(img[yy[ok], X[ok]], v[ok, None] * hue[i])
    inside_ = np.repeat(np.repeat(h, q, 0), q, 1); rows = np.clip((np.arange(ny * q) + 27 * q * 0.7) / (ny * q) * n, 0, n - 1).astype(int)
    lifted = np.stack([np.roll(inside_, -int(18 * q), 0)] * 3, -1)      # A little light on the shape itself
    save(bloom(img, 6, 0.8) + lifted ** 2 * hue[rows][:, None, :] * 0.13 + np.array([0.002, 0.002, 0.005]), path)


def silk(name, path):
    """Heights of cloth that is sucked down over the digit, for draped_silk in faces3d.py"""
    rng = np.random.default_rng(8)
    k, pad = 3, 40
    m = np.pad(mask(name, 'TitanOne', 100, 180, k, stretch=1.7) > 0.5, pad)
    d = nd.distance_transform_edt(m)
    top = np.where(m, 20 + 24 * np.sqrt(1 - (1 - np.clip(d / 34, 0, 1)) ** 2), 0).astype(np.float32)
    h = nd.gaussian_filter(top, 14) * 1.2
    h = np.maximum(h, top)
    for i in range(1400):        # As tight as it goes, but never below what's under it
        avg = (np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1)) / 4
        h = np.maximum(avg - 0.03, top)
    out, (iy, ix) = nd.distance_transform_edt(~m, return_indices=True) if m.any() else (np.full(m.shape, 60.0), np.mgrid[0:m.shape[0], 0:m.shape[1]])
    f1, f2, f3 = noise(m.shape, 17, rng, 1), noise(m.shape, 8, rng, 1), noise(m.shape, 70, rng, 2)
    # Folds run away from the edge: they depend on where the nearest edge is
    warp = (f3 - 0.5) * 40
    yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    a = nd.map_coordinates(f1, [iy + warp * np.clip(out / 60, 0, 1), ix - warp * np.clip(out / 60, 0, 1)], order=1, mode='reflect')
    b = nd.map_coordinates(f2, [iy, ix], order=1, mode='reflect')
    rise = np.clip(out / 16, 0, 1) * np.exp(-out / 95)
    ridge = lambda v: 1 - np.abs(v - 0.5) * 2.6
    h = h + nd.gaussian_filter(rise * (np.clip(ridge(a), -0.4, 1) * 11 + np.clip(ridge(b), -0.4, 1) * 2.6 * np.exp(-out / 40)), 1.1) + (f3 - 0.5) * 9 * np.clip(out / 60, 0, 1) + 0.5 * noise(m.shape, 24, rng, 2) * m
    np.save(path[:-4] + '.npy', h.astype(np.float32))


def one_bit(name, path):
    """A picture from Blender (one_bit in faces3d.py) in nothing but black and white dots"""
    src = os.path.join(os.path.dirname(path), '..', 'one_bit_grey', name + '.png')
    g = np.asarray(Image.open(src).convert('L').resize((135, 240), Image.LANCZOS), np.float32) / 255
    g = np.clip((g - 0.05) * 1.3, 0, 1)
    g = np.clip(g + 0.7 * (g - nd.gaussian_filter(g, 1.6)), 0, 1)
    b = np.array([[0]])
    for _ in range(3):
        b = np.block([[4 * b, 4 * b + 2], [4 * b + 3, 4 * b + 1]])
    t = np.tile((b + 0.5) / 64, (31, 18))[:240, :135]
    Image.fromarray((g > t * 0.94 + 0.03).astype(np.uint8) * 255).convert('RGB').resize((W, H), Image.NEAREST).save(path)


FACES = {f.__name__: f for f in (copper_crystal, river_delta, iron_filings, relief_lines, silk, one_bit)}
NAMES = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'colon', 'space', 'am', 'pm']
if __name__ == '__main__':
    face, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for name in sys.argv[3:] or NAMES:
        t = time.time()
        FACES[face](name, os.path.join(out, name + '.png'))
        print(f'FACE {face} {name}: {time.time() - t:.1f} s', flush=True)
