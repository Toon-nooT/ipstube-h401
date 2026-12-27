"""One large picture with every face on it: python overview.py. It writes clock-faces/overview.jpg, and overview-small.jpg for the README.

The live faces are drawn by the simulator, some seconds after a change, and of each picture face it shows three digits, by category. Needs Node and Pillow. Run it after
faces were added or taken out.
"""
import io
import json
import os
import subprocess
import tarfile
import tempfile
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'clock-faces')); WIDE, EDGE = 2420, 30; BACK, INK, DIM = (18, 19, 23), (240, 240, 244), (150, 153, 163)
def font(size, bold=False):
    for f in (('segoeuib.ttf', 'arialbd.ttf', 'DejaVuSans-Bold.ttf') if bold else ('segoeui.ttf', 'arial.ttf', 'DejaVuSans.ttf')):
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    return ImageFont.load_default(size)
def short(d, text, f, wide):
    while d.textlength(text, font=f) > wide: text = text[:-2] + '…'
    return text


def picture(face, digits, w, h):
    """Some digits of it next to each other"""
    path = next(p for p in (os.path.join(ROOT, face['files'][k]) for k in ('8bit', '4bit') if k in face['files']) if os.path.exists(p)); I = Image.new('RGB', (len(digits) * (w + 3) - 3, h))
    with tarfile.open(path) as t:
        names = {os.path.basename(m.name): m for m in t.getmembers()}
        for i, c in enumerate(digits):
            p = Image.open(io.BytesIO(t.extractfile(names[c + '.bmp']).read())).convert('RGB'); s = min(135 / p.width, 240 / p.height, 1); q = Image.new('RGB', (135, 240)); p = p.resize((round(p.width * s), round(p.height * s))) if s < 1 else p; q.paste(p, ((135 - p.width) // 2, (240 - p.height) // 2)); I.paste(q.resize((w, h), Image.LANCZOS), (i * (w + 3), 0))
    return I
def moving(faces):
    """All of them with the same time"""
    with tempfile.TemporaryDirectory() as t:
        to = os.path.join(t, 'live.png'); subprocess.run(['node', os.path.join(ROOT, '..', 'tools', 'facekit', 'live-sheet.mjs'), to, ','.join(f['name'] for f in faces), '--text', '123456', '--was', '098745', '--frames', '110'], check=True, stdout=subprocess.DEVNULL)
        with Image.open(to) as S: return {f['name']: S.crop((4, 4 + k * 244, 4 + 6 * 139 - 4, 244 + k * 244)).convert('RGB') for k, f in enumerate(faces)}


def main():
    faces = json.load(open(os.path.join(ROOT, 'faces.json'), encoding='utf8'))['faces']; live = [f for f in faces if 'live' in f['files']]; still = [f for f in faces if 'live' not in f['files']]; parts = {}
    for f in still: parts.setdefault(f['category'], []).append(f)
    small, S = font(15), Image.new('RGB', (WIDE, 40000), BACK); d = ImageDraw.Draw(S); y = EDGE
    def head(text, more, size):
        nonlocal y; f = font(size, True); d.text((EDGE, y), text, INK, f); d.text((EDGE + d.textlength(text, font=f) + 16, y + size * .36), more, DIM, font(round(size * .62))); y += round(size * 1.65)
    def tiles(items, make, across, w, h):
        nonlocal y; step = (WIDE - 2 * EDGE - w) / (across - 1)
        for k, f in enumerate(items): x = round(EDGE + k % across * step); I = make(f); S.paste(I if I.size == (w, h) else I.resize((w, h), Image.LANCZOS), (x, y + k // across * (h + 32))); d.text((x + 1, y + k // across * (h + 32) + h + 4), short(d, f['name'].removesuffix('_live'), small, w), DIM, small)
        y += -(-len(items) // across) * (h + 32) + 14
    head('Clock faces for the IPSTube H401', 'by Toon Beerten', 58); y += 10
    head(f'{len(live)} live faces', 'drawn by the clock itself: these all move', 40); M = moving(live); tiles(live, lambda f: M[f['name']], 6, 380, 110); y += 14
    head(f'{len(still)} picture faces', 'three of the fourteen pictures of each', 40); start = y
    for name in sorted(parts, key=lambda n: (n == 'By others', -len(parts[n]))): head(name, str(len(parts[name])), 26); tiles(parts[name], lambda f: picture(f, '123', 58, 103), 12, 180, 103)
    S = S.crop((0, 0, WIDE, y + 10)); S.save(os.path.join(ROOT, 'overview.jpg'), quality=84, optimize=True, progressive=True)
    # A window on it, that says there's more
    T = S.crop((0, 0, WIDE, 1130)).resize((1210, 565), Image.LANCZOS); fade = Image.new('L', T.size, 0); m = ImageDraw.Draw(fade)
    for k in range(150): m.line((0, 565 - 150 + k, 1210, 565 - 150 + k), round(235 * min(k / 90, 1)))
    T.paste(BACK, (0, 0), fade); t = ImageDraw.Draw(T); t.text((605, 535), f'Click to see all {len(faces)} faces', INK, font(28, True), anchor='mm'); T.save(os.path.join(ROOT, 'overview-small.jpg'), quality=86, optimize=True); print(S.size, os.path.getsize(os.path.join(ROOT, 'overview.jpg')) // 1024, 'KB', os.path.getsize(os.path.join(ROOT, 'overview-small.jpg')) // 1024, 'KB', len(live), len(still))


main()
