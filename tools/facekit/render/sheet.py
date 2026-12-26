"""One digit of many faces on numbered sheets, to judge them:  python sheet.py pictures_dir out_prefix name [names.json]"""
import json, os, sys
from PIL import Image, ImageDraw
src, out, n = sys.argv[1:4]
faces = [f['face'] for f in json.load(open(sys.argv[4]))] if len(sys.argv) > 4 else sorted(os.listdir(src))
faces = [f for f in faces if os.path.exists(os.path.join(src, f, n + '.png'))]
PER, COLS, W, H = 40, 10, 150, 285
for s in range(0, len(faces), PER):
    S = Image.new('RGB', (COLS * W, 4 * H), (60, 60, 60)); d = ImageDraw.Draw(S)
    for i, f in enumerate(faces[s:s + PER]):
        x, y = i % COLS * W, i // COLS * H
        S.paste(Image.open(os.path.join(src, f, n + '.png')).convert('RGB').resize((146, 260), Image.LANCZOS), (x + 2, y + 2)); d.text((x + 4, y + 264), f, fill=(255, 255, 255))
    S.save(f'{out}{s // PER}.png')
print(len(faces))
