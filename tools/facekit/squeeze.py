"""Packs the 4-bit faces smaller: py squeeze.py

- Those in clock-faces/4bit, with zopfli. The same .tar.gz, some 7% smaller: any clock reads it as before.
- And as .tar.xz in clock-faces/4bit-xz, another 14% smaller. Only this firmware reads those.

What comes out is compared with what went in, and what was done before is skipped. Afterwards the catalogue and the
checksums are up to date again. Needs: pip install zopfli
"""
import gzip, hashlib, lzma, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
FACES = os.path.normpath(os.path.join(HERE, '..', '..', 'clock-faces'))
GZ, XZ = os.path.join(FACES, '4bit'), os.path.join(FACES, '4bit-xz')
GZ_END, XZ_END = '.tar.gz', '.tar.xz'


def smallest_xz(data):
    """One block, a CRC32 and lc + lp of at most 3: what firmware/src/Unxz.h takes"""
    ways = ((3, 0, 0), (2, 0, 0), (1, 0, 0), (0, 0, 0), (3, 0, 2), (2, 1, 0))
    return min((lzma.compress(data, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC32, filters=[{
        'id': lzma.FILTER_LZMA2, 'dict_size': 1 << 20, 'lc': lc, 'lp': lp, 'pb': pb,
        'mode': lzma.MODE_NORMAL, 'nice_len': 273, 'mf': lzma.MF_BT4, 'depth': 1000}]) for lc, lp, pb in ways), key=len)


def squeeze(name):
    import zopfli.gzip
    path, other = os.path.join(GZ, name + GZ_END), os.path.join(XZ, name + XZ_END)
    old = open(path, 'rb').read()
    data, new, changed = gzip.decompress(old), old, False
    if old[9] != 3 or old[4:8] != bytes(4):     # As zopfli leaves it. Node says 10 there on Windows.
        packed = zopfli.gzip.compress(data, numiterations=10)
        if len(packed) < len(old):
            if gzip.decompress(packed) != data:
                raise ValueError(path + ' came out different')
            new, changed = packed, True
            open(path, 'wb').write(new)
    if os.path.exists(other) and lzma.decompress(open(other, 'rb').read()) == data:
        return changed, len(old), len(new), os.path.getsize(other)
    packed = smallest_xz(data)
    if lzma.decompress(packed) != data:
        raise ValueError(other + ' came out different')
    open(other, 'wb').write(packed)
    return True, len(old), len(new), len(packed)


if __name__ == '__main__':
    os.makedirs(XZ, exist_ok=True)
    names = sorted(f[:-len(GZ_END)] for f in os.listdir(GZ) if f.endswith(GZ_END))
    for f in os.listdir(XZ):
        if f.endswith(XZ_END) and f[:-len(XZ_END)] not in names:
            os.remove(os.path.join(XZ, f))
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 4)) as pool:
        done = list(pool.map(squeeze, names, chunksize=4))
    mb = lambda k: sum(d[k] for d in done) / 1048576
    print(f'{sum(d[0] for d in done)} of {len(names)} packed again. All together: {mb(1):.1f} MB before, now {mb(2):.1f} as .tar.gz and {mb(3):.1f} as .tar.xz')

    sums = os.path.join(FACES, 'SHA256SUMS.txt')
    lines = {l.split(' *')[1]: l for l in open(sums, encoding='utf-8').read().split('\n') if l and ' *4bit' not in l}
    for folder in ('4bit', '4bit-xz'):
        for f in os.listdir(os.path.join(FACES, folder)):
            lines[f'{folder}/{f}'] = hashlib.sha256(open(os.path.join(FACES, folder, f), 'rb').read()).hexdigest() + f' *{folder}/{f}'
    open(sums, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines[k] for k in sorted(lines)) + '\n')
    print(subprocess.run(['node', os.path.join(HERE, 'catalog.mjs')], capture_output=True, text=True).stdout.strip().split('\n')[-1])
