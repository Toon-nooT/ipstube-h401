"""Makes the faces of the studio (personas*.py):
    blender -b --python studio.py -- out_dir [face,...|all] [names] [--again]
    blender -b --python studio.py -- list out.json        (which there are, with their categories)
Pictures that are there already are kept, so it can be stopped and started."""
import glob, importlib, json, os, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fk3d import render
from personas import FACES
from series import NAMES
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'personas[0-9]*.py'))): importlib.import_module(os.path.basename(f)[:-3])

a = sys.argv[sys.argv.index('--') + 1:]
again = '--again' in a
a = [q for q in a if q != '--again']
if a[0] == 'list':
    json.dump([{'face': k, 'category': v[1], 'by': v[0].__name__} for k, v in FACES.items()], open(a[1], 'w'))
    print(len(FACES), 'faces by', len({v[0] for v in FACES.values()}), 'makers')
    sys.exit()
want = list(FACES) if len(a) < 2 or a[1] == 'all' else a[1].split(',')
names = a[2].split(',') if len(a) > 2 else NAMES
for f in want:
    t0, n, out = time.time(), 0, os.path.join(os.path.abspath(a[0]), f)
    os.makedirs(out, exist_ok=True)
    for name in names:
        p = os.path.join(out, name + '.png')
        if os.path.exists(p) and not again: continue
        try:
            FACES[f][0](name, FACES[f][2]); render(p); n += 1
        except Exception as e:
            print('FAILED', f, name, repr(e)[:300], traceback.format_exc()[-400:].replace('\n', ' | '), flush=True); break
    if n: print(f'FACE {f}: {n} in {time.time() - t0:.0f} s', flush=True)
