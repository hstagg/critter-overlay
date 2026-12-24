"""Daylight through a critter: background the outside cannot reach. python holes.py turtle [clip@seconds ...]   (all clips, three times each, if none)"""
import importlib
import os
import sys

os.environ.setdefault('KIT_QUICK', '1')
import numpy as np

import kit as K
import kit_out as O


def holes(a):
    bg = a < 40
    out = np.zeros_like(bg)
    out[0], out[-1], out[:, 0], out[:, -1] = bg[0], bg[-1], bg[:, 0], bg[:, -1]
    while True:
        n = out.copy()
        n[1:] |= out[:-1]; n[:-1] |= out[1:]; n[:, 1:] |= out[:, :-1]; n[:, :-1] |= out[:, 1:]
        n &= bg
        if (n == out).all():
            return int((bg & ~out).sum())
        out = n


if __name__ == '__main__':
    m = importlib.import_module(sys.argv[1] + ('' if '_' in sys.argv[1] else '_clips'))
    rows = [(a.split('@')[0], float(a.split('@')[1])) for a in sys.argv[2:]] or [(n, c.T * u) for n, c in m.CLIPS.items() for u in (0.2, 0.5, 0.8)]
    with O.gate(quiet=True):
        for c, t in rows:
            h = holes(np.array(K.colour(K.solve(m.model(m.CLIPS[c].pose(t))), next(iter(m.LOOKS.values())), 3))[..., 3])
            if h:
                print(f'{c}@{t:.2f}: {h} pixels of daylight')
