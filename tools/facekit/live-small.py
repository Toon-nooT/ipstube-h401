"""Small moving previews of the live faces, for a table of all of them: python live-small.py [face ...]. It writes clock-faces/live/small/<face>.webp.

They're made of the large animations by live-gif.mjs, so run that first for a face that changed. Needs Pillow.
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageSequence

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'clock-faces', 'live'); WIDE, EVERY = 360, 2


def small(name):
    with Image.open(os.path.join(ROOT, name + '_live.gif')) as g: F = [(f.convert('RGB'), f.info.get('duration', 80)) for f in ImageSequence.Iterator(g)]
    high = round(F[0][0].height * WIDE / F[0][0].width); ims = [f.resize((WIDE, high), Image.LANCZOS) for f, _ in F[::EVERY]]; to = os.path.join(ROOT, 'small', name + '_live.webp')
    ims[0].save(to, save_all=True, append_images=ims[1:], duration=F[0][1] * EVERY, loop=0, quality=52, method=5); return name, os.path.getsize(to), F[0][0].size, len(ims)


os.makedirs(os.path.join(ROOT, 'small'), exist_ok=True); names = sys.argv[1:] or sorted(f[:-9] for f in os.listdir(ROOT) if f.endswith('_live.gif'))
with ThreadPoolExecutor(8) as pool: made = list(pool.map(small, names))
print(len(made), 'previews,', sum(m[1] for m in made) // 1024, 'KB; the largest', *sorted(((m[1] // 1024, m[0]) for m in made), reverse=True)[:5]); print({m[2] for m in made}, {m[3] for m in made})
