"""A look at a move: its frames side by side on a dark desktop, and its sharpest bend.

    python design/studio/dragon_look.py MODULE.move SECONDS FRAMES CX CY [px w h t0 cols colour]
    python design/studio/dragon_look.py set.CLIP    0       FRAMES CX CY ...   (a clip of dragon_set.py, about its feet)
    ->  design/studio/out/dragon3d/look-<move>.png
"""
import importlib
import os
import sys

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]
import dragon3d as D
from concurrent.futures import ProcessPoolExecutor
from PIL import Image

OUT = os.environ.get('LOOK_OUT') or os.path.join(D.HERE, 'out', 'dragon3d')


def pose_at(mod, name):
    if mod == 'set':
        return importlib.import_module('dragon_set').CLIPS[name]['pose']
    return getattr(importlib.import_module(mod), name)


def some(jobs):
    shots = []
    for mod, name, t, cam, px, w, h, colour, ss in jobs:
        D.SS = ss
        if mod == 'set':
            x, y = importlib.import_module('dragon_set').CLIPS[name]['feet'](t)[:2]
            cam = (cam[0] + x, cam[1] + y)
        shots.append((pose_at(mod, name)(t), cam, px, w, h))
    return [im[colour, None] for im in D.pictures(shots, (colour,))]


def sharpest(fn, T):
    worst, where, jump, last = 0.0, None, 0.0, None
    for t in np.arange(0, T + 1e-6, 0.05):
        P = np.asarray(fn(t)['p3'])
        d = D.norm(np.diff(P, axis=0))
        b = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1)))
        if b.max() > worst:
            worst, where = float(b.max()), (round(float(t), 2), int(b.argmax()))
        if last is not None:
            jump = max(jump, float(np.linalg.norm(P - last, axis=1).max()))
        last = P
    return f'sharpest bend {worst:.0f} at (time, bone) {where}; fastest point {jump:.0f} units in 0.05 s'


if __name__ == '__main__':
    a = _ARGS
    mod, name = a[0].split('.')
    T, n, cam = float(a[1]), int(a[2]), (float(a[3]), float(a[4]))
    px = float(a[5]) if len(a) > 5 else 0.5
    w, h = (int(a[6]), int(a[7])) if len(a) > 7 else (240, 200)
    t0 = float(a[8]) if len(a) > 8 else 0.0
    cols = int(a[9]) if len(a) > 9 else 6
    colour = a[10] if len(a) > 10 else 'A'
    if mod == 'set':
        T = importlib.import_module('dragon_set').CLIPS[name]['T']
    print(name, sharpest(pose_at(mod, name), T))
    jobs = [(mod, name, t0 + (T - t0) * i / max(1, n - 1), cam, px, w, h, colour, 3) for i in range(n)]
    k = max(1, -(-n // 6))
    with ProcessPoolExecutor(6) as ex:
        ims = [im for part in ex.map(some, [jobs[i:i + k] for i in range(0, n, k)]) for im in part]
    sheet = Image.new('RGBA', (w * cols, h * -(-n // cols)), (70, 62, 96, 255))
    for i, im in enumerate(ims):
        sheet.alpha_composite(im, ((i % cols) * w, (i // cols) * h))
    os.makedirs(OUT, exist_ok=True)
    sheet.convert('RGB').save(os.path.join(OUT, f'look-{name}.png'))
