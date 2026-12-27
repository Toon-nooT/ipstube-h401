"""The slides that come with the firmware: python slides.py paintings_folder out_folder [sheet.png]

Nine famous works of art and a portrait of a painter, of each a detail that's clear on a display of 135 x 240. All are in the public domain: which ones, and where the pictures are from, is in render/PAINTINGS.md.
"""
import io
import os
import sys
import tarfile
from PIL import Image, ImageEnhance

# The file, the middle of the detail and how high it is, in parts of the painting
DETAILS = [('wave', .475, .5, 1), ('starry', .60, .5, 1), ('pearl', .515, .42, .74), ('monalisa', .485, .345, .62), ('vitruvian', .5, .5, .93), ('milkmaid', .5, .44, .62), ('scream', .535, .56, .86), ('kiss', .545, .25, .5), ('kahlo', .515, .34, .68), ('almond', .56, .40, .56)]


def detail(folder, name, x, y, high):
    with Image.open(os.path.join(folder, name + '.jpg')) as P: P = P.convert('RGB')
    h = P.height * high; w = h * 135 / 240; left, top = min(max(P.width * x - w / 2, 0), P.width - w), min(max(P.height * y - h / 2, 0), P.height - h)
    return ImageEnhance.Sharpness(P.crop((round(left), round(top), round(left + w), round(top + h))).resize((135, 240), Image.LANCZOS)).enhance(1.25)


def main():
    folder, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); ims = [detail(folder, *d) for d in DETAILS]
    with tarfile.open(os.path.join(out, 'paintings.tar.gz'), 'w:gz', format=tarfile.USTAR_FORMAT, compresslevel=9) as t:
        for n, I in enumerate(ims): b = io.BytesIO(); I.quantize(256, Image.Quantize.MEDIANCUT, kmeans=3).save(b, 'BMP'); i = tarfile.TarInfo(f'{n}.bmp'); i.size = len(b.getvalue()); t.addfile(i, io.BytesIO(b.getvalue()))
    print('paintings', os.path.getsize(os.path.join(out, 'paintings.tar.gz')) // 1024, 'KB')
    if len(sys.argv) > 3: S = Image.new('RGB', (10 * 139 + 4, 248), (40, 40, 44)); [S.paste(I, (4 + k * 139, 4)) for k, I in enumerate(ims)]; S.save(sys.argv[3])


main()
