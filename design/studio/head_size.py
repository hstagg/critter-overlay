"""Does a head seem to swell or shrink as it turns? Both heads are eggs, so their outline is exact, in every drawing of every move:
    python design/studio/head_size.py duckling|turtle|turtle_sprout|turtle_hatchling
The size is the square root of the outline's area, 100 facing us. A step is how much it changes from one drawing to the next. Changes nothing."""
import importlib
import sys

import numpy as np

import kit as K


def main(sp):
    sp, _, kind = sp.partition('_')                                 # turtle_sprout, turtle_hatchling
    M = importlib.import_module(f'{sp}_model')
    C = importlib.import_module(f'{sp}_clips').CLIPS
    model = (lambda p: M.model(p, kind)) if kind else M.model
    cam = K.camera()
    egg = lambda s: next(f for f in s.groups['head'].forms if f.kind == 'egg')
    r0, rows, turns = np.ones(3) * M.HEAD * (M.KINDS[kind][1] if kind else 1), [], {}
    print(sp, kind, 'head, half sizes: wide %.1f high %.1f deep %.1f' % tuple(r0))
    for n, c in C.items():
        sizes, yaws = [], []
        for i in range(int(round(c.T * 30)) + (0 if c.loop else 1)):
            f = egg(model(c.pose(min(i / 30, c.T))))
            F = cam @ np.asarray(f.R) @ np.diag(f.r)
            Q = (F @ F.T)[:2, :2]
            G = cam @ np.diag(r0)
            sizes.append(100 * (np.linalg.det(Q) / np.linalg.det((G @ G.T)[:2, :2])) ** 0.25)
            q = cam @ np.asarray(f.R)
            yaws.append(abs(np.degrees(np.arctan2(q[0, 2], q[2, 2]))))
            turns.setdefault(int(round(yaws[-1] / 10) * 10), []).append(sizes[-1])
        d = np.diff(sizes) if len(sizes) > 1 else np.zeros(1)
        k = int(np.argmax(abs(d)))
        rows.append((max(sizes) - min(sizes), n, min(sizes), max(sizes), k + 1, d[k], len(d), int((abs(d) >= 0.75).sum())))
    print('by how far it is turned:', '  '.join(f'{a}: {np.median(v):.1f}' for a, v in sorted(turns.items())))
    print(sum(r[6] for r in rows), 'steps,', sum(r[7] for r in rows), 'of 0.75 or more')
    for r in sorted(rows, reverse=True)[:16]:
        print(f'  {r[1]:26s} {r[2]:6.1f} to {r[3]:6.1f}   largest step {r[5]:+.1f} at drawing {r[4]}   {r[7]} of 0.75 or more')


if __name__ == '__main__':
    main(*sys.argv[1:])
