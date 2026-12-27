"""The themed series:  blender -b --python series.py -- specs.json out_dir [--only face,...] [--names 2,8] [--again]
Each spec is a face: how the digit is built (build.py), of what (mats.py), on what, in which light, and what lies
around it (things.py). Pictures that are there already are kept, so it can be stopped and started."""
import json, math, os, random, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fk3d import *
from mats import mat, M, h as hexcolor
from things import things, put
from build import BUILD

NAMES = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'colon', 'space', 'am', 'pm']


def L(at, power, color, size, y=None, fill=False):
    o = light('AREA', at, (0, 0, 0.1), power, hexcolor(color), size, y)
    if fill: o.visible_glossy = SHINES       # From the front: a shiny flat digit would only show the lamp
    return o


SHINES = False


LIGHT = {
    'studio': lambda: (L((-2.4, 2.8, 3.2), 95, 'fff4e6', 1.2, 2.4), L((3, 0.4, 2.0), 34, 'a8c8ff', .5, 2.6), L((-0.8, 1.6, 7), 130, 'ffffff', 3.4, None, True)),
    'soft': lambda: (L((-2.5, 3, 4), 130, 'fff6ec', 3), L((3, -1, 3), 45, 'e0ecff', 2.5), L((0, 1.2, 7), 110, 'ffffff', 4, None, True)),
    'moody': lambda: (L((-3, 2.4, 1.6), 150, 'ffe0c0', .4, 2.6), L((3, 1.0, 1.3), 90, '5a90ff', .4, 2.8), L((-0.5, 1.8, 6.5), 120, 'ffffff', 2, None, True)),
    'candle': lambda: (L((-1.8, 1.4, 2.8), 150, 'ffd8b0', .6), L((2.6, 2.2, 1.6), 90, 'ff9a58', .5, 2), L((0.5, 1.4, 7), 180, 'fff4e8', 3, None, True)),
    'moon': lambda: (L((-2.6, 3, 3), 200, 'c0d8ff', .7, 2), L((3, -1, 1.4), 60, 'ffc090', .5, 2), L((0, 1.6, 7), 190, 'e4ecff', 3, None, True)),
    'horror': lambda: (L((-2.6, -2.4, 1.8), 130, 'ff3a18', .5, 2), L((2.4, 2.6, 2.6), 170, 'd0ffe4', .7, 2), L((-0.8, 2.2, 6), 210, 'e8f4ec', 2.4, None, True)),
    'toxic': lambda: (L((-2.8, 2.2, 1.8), 140, '80ff40', .5, 2.4), L((2.8, -1.4, 1.7), 120, 'a040ff', .5, 2.4), L((0, 1.4, 7), 130, 'ffffff', 2.4, None, True)),
    'party': lambda: (L((-2.8, 1.6, 1.8), 95, 'ff30a0', .6, 2.4), L((2.8, 1.2, 1.8), 95, '20b0ff', .6, 2.4), L((0, 1.6, 7), 120, 'fff0e0', 3, None, True)),
    'sun': lambda: (light('SUN', (-2.2, 2.6, 3.2), (0, 0, 0), 4.2, hexcolor('fff0d8'), 0.03), L((3, 0, 4), 30, '9ac4ff', 3)),
    'dawn': lambda: (L((-3.2, 0.6, 1.5), 130, 'ff8a50', .8, 2.6), L((2.8, 2.4, 2.4), 60, '7a80ff', 1, 2), L((0, 1.4, 7), 110, 'ffe8dc', 3, None, True)),
    'glow': lambda: (L((-2.4, 2.8, 2.4), 16, 'a0b8ff', 1), L((0, 1.4, 7), 9, 'ffffff', 3)),
}


def surroundings(colors, much, scale=1.4):
    """Light from all around that only shows in what reflects or refracts it"""
    import faces3d
    c = [hexcolor(q) for q in colors.split()]; k = len(c)
    stops = [(0.28, (0, 0, 0))] + [p for i, q in enumerate(c) for p in ((0.36 + 0.28 * i / max(1, k - 1), q), (0.40 + 0.28 * i / max(1, k - 1), tuple(v * 0.04 for v in q)))] + [(0.76, (0, 0, 0))]
    faces3d.studio(sorted(stops), scale, much)


ENV = {'studio': 'dfe8ff ffffff ffe8d0', 'soft': 'ffffff eef4ff fff4e8', 'moody': 'ffd0a0 4070ff ffffff', 'candle': 'ff9a40 ffd090 ff5a18', 'moon': '80b0ff ffffff 4060d0', 'horror': '60ffb0 ffffff ff3018', 'toxic': '80ff30 ffffff a040ff',
       'party': 'ff30a0 ffe060 20b0ff', 'sun': 'fff0d0 a0d0ff ffffff', 'dawn': 'ff8a50 ffd0c0 8080ff', 'glow': '506090 8090c0 303858'}
GLASSY = {'amber', 'ruby', 'emerald', 'sapphire', 'amethyst', 'ice', 'clearglass', 'slime', 'poison', 'ectoplasm', 'honey', 'jellyred', 'jellygreen', 'jellyblue', 'caramel', 'water'}


def around(s, t, r):
    """One thing beside the digit, if any: small, and where there's most room. The digit is what it's about."""
    if not s.get('props'): return
    items = things(s['props'], r); taken = []; big, small = s.get('propsize', (0.30, 0.12)); X, Y = 0.64, 1.16
    pts = [(-X + 2 * X * i / 24, -Y + 2 * Y * j / 44) for i in range(25) for j in range(45)]
    here = {p: t(*p) for p in pts}; dig = [p for p in pts if here[p]]
    room = {p: min([math.dist(p, q) for q in dig] or [0.5]) for p in pts if not here[p]}
    first = r.randrange(len(items))
    for k in range(s.get('count', 1)):
        fits = lambda p: min([room[p] * 1.42] + [(math.dist(p, q) - e * 0.5) * 1.9 for q, e in taken])
        best = max(room, key=lambda p: fits(p) + r.uniform(0, 0.05)); w = min(fits(best), big)
        if w < small: break
        e = w * 0.42; x, y = max(-0.675 + e, min(0.675 - e, best[0])), max(-1.2 + e, min(1.2 - e, best[1]))
        put(items[(k + first) % len(items)], (x, y, s.get('propz', 0.02) + w * 0.16), w, (r.uniform(-.12, .12), r.uniform(-.12, .12), r.uniform(-.32, .32)))
        taken.append((best, w))


def light_of(f):
    """How light the lighter parts of the middle of a picture are, from 0 to 1"""
    import numpy as np
    i = bpy.data.images.load(f); w, h_ = i.size
    p = np.empty(w * h_ * 4, np.float32); i.pixels.foreach_get(p); bpy.data.images.remove(i)
    return float(np.percentile(p.reshape(h_, w, 4)[h_ // 10:-h_ // 10, w // 8:-w // 8, :3].max(-1), 88))


_more = {}


def longer(spec, out):
    """What brighten() found when this face was made before"""
    f = os.path.join(out, 'exposure.txt')
    if os.path.exists(f): _more[spec['face']] = float(open(f).read())


def brighten(spec, f, name):
    """A face that comes out too dark is made again with a longer exposure. The first digit settles that for all."""
    if spec['face'] in _more or name in ('space', 'colon'): return
    _more[spec['face']] = 0
    top = light_of(f)
    if top < 0.42:
        _more[spec['face']] = min(2.2, math.log2(0.55 / max(top, 0.05)) * 1.3)
        make(spec, name); render(f)
    open(os.path.join(os.path.dirname(f), 'exposure.txt'), 'w').write(str(_more[spec['face']]))


DEFAULT = dict(w=1.08, h=1.92, at=(0, 0, 0), bg='black', light='studio', exposure=0.15, font='anton')


def make(spec, name, scale=2, samples=28):
    s = {**DEFAULT, **spec}
    reset(samples=samples, scale=scale, exposure=s['exposure'] + _more.get(s['face'], 0), look='vivid', bounces=7)
    r = random.Random(s['face'] + name)
    if s['build'] == 'stand': s['h'] = 1.8; s['at'] = (0, -0.1, 0)
    global SHINES
    first = s.get('mat', '').split('|')[0]; metal = first in M and M[first][1].get('metal', 0) > 0.5
    SHINES = bool(s.get('shine', 0))
    t = BUILD[s['build']](s, name, r)
    if s['build'] == 'stand':       # A floor and a wall
        y, big = -1.0, 5
        mesh('floor', [(-5, y, -4), (5, y, -4), (5, y, 5), (-5, y, 5)], [(3, 2, 1, 0)], mat(s['bg'], 2)); mesh('wall', [(-5, -5, -1.4), (5, -5, -1.4), (5, 6, -1.4), (-5, 6, -1.4)], [(0, 1, 2, 3)], mat(s.get('wall', s['bg']), 4))
    elif s['build'] not in ('cutout', 'relief'):
        mesh('table', [(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)], [(0, 1, 2, 3)], mat(s['bg'], 2))
    around({'propz': 0.1 if s['build'] == 'cutout' else 0.02, **s}, t, r)
    LIGHT[s['light']]()
    surroundings(ENV[s['light']], s.get('env', 1.5 if first in GLASSY else 1.5 if metal else 0.35), 5 if metal and s['build'] in ('solid', 'layers', 'cutout', 'stand') else 1.4)      # A flat mirror needs something to show
    if s['build'] == 'stand': camera(at=(0, 0.02, 0), frm=(0.5, 0.75, 7.5), height=2.42)
    else: camera(at=(0, 0, 0.05), frm=s.get('cam', (0.0, -1.35, 7)), height=2.42)


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    only, names = opt('--only'), (opt('--names') or ','.join(NAMES)).split(',')
    for spec in json.load(open(a[0], encoding='utf-8')):
        if only and spec['face'] not in only.split(','): continue
        out = os.path.join(os.path.abspath(a[1]), spec['face']); os.makedirs(out, exist_ok=True); t0, bad, n = time.time(), False, 0
        longer(spec, out)
        for name in names:
            f = os.path.join(out, name + '.png')
            if os.path.exists(f) and '--again' not in a: continue
            try:
                make(spec, name); render(f); n += 1; brighten(spec, f, name)
            except Exception as e:
                bad = True; print('FAILED', spec['face'], name, repr(e)[:400], traceback.format_exc()[-420:].replace('\n', ' | '), flush=True); break
        if n or bad: print(f"FACE {spec['face']}: {n} in {time.time() - t0:.0f} s{' FAILED' if bad else ''}", flush=True)
