"""All fourteen pictures of some faces, a row for each:  python strip.py pictures_dir out.png face ..."""
import os, sys
from PIL import Image, ImageDraw
N = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'colon', 'space', 'am', 'pm']
src, out, *faces = sys.argv[1:]
S = Image.new('RGB', (14 * 104 + 4, len(faces) * 200), (60, 60, 60)); d = ImageDraw.Draw(S)
for j, f in enumerate(faces):
    d.text((4, j * 200 + 1), f, fill=(255, 255, 255))
    for i, n in enumerate(N):
        p = os.path.join(src, f, n + '.png')
        if os.path.exists(p): S.paste(Image.open(p).convert('RGB').resize((100, 178), Image.LANCZOS), (4 + i * 104, 14 + j * 200))
S.save(out)
