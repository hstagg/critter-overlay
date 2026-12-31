"""Does a critter move in steps the eye catches?   python design/studio/smooth.py kitten_clips [fall-asleep wake ...]

Stills in order cannot show it: a paw that is at the nose in one picture and at the eye in the next looks right in both. So this follows the
paws, the nose, the ears and the tip of the tail from each picture to the next, as the viewer sees them, and measures how far each goes in one
step. Nothing is drawn, so it takes seconds, for any critter drawn with kit.py. How far the game carries the whole critter
does not count: that goes on between pictures.

A step is a fault where it is more than STEP and the picture was held for longer than one tick (1/30 s): there a picture in between can be drawn.
Name the time in the clip's `fast` and it is. At 30 pictures a second nothing more can be done but to slow the move itself, so those are only
told, under `quick`, for whoever looks at it.

It does not know what is out of sight, under water or behind the body: look at the pictures before mending. A tail in several parts is followed
roughly.

    --list   every clip's worst step, not only the faults
    --fast   for each fault, the times to name in the clip's `fast`
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import numpy as np
from transition import is_leg

STEP = 5.4                        # pixels at real size. Tried 31 December: at 4.5 to 5.5 nobody noticed (the otter's sneeze); from 10 a judge saw a jump (its wash)


def points(s):
    """{name: (x, y)} of what the eye follows, as the viewer sees it; a paw is the last form of its leg."""
    see = lambda p: (K.camera() @ np.asarray(p, float))[:2]
    out = {}
    for n, g in s.groups.items():
        if not g.forms:
            continue
        f = g.forms[-1]
        if is_leg(n):
            out[n] = see(f.c + (f.R[:, 1] * f.L if f.kind == 'limb' else 0))
        elif n.startswith('ear') or n == 'tail' or n.startswith('curl-t'):
            out[n] = see(f.c + (f.R[:, 1] * f.L if f.kind == 'limb' else 0))
    if s.face:
        c, r = np.asarray(s.face.c, float), s.face.r
        out['nose'] = see(c + s.face.R[:, 2] * r[2])
        out['crown'] = see(c + s.face.R[:, 1] * r[1])
    return out


def steps(m, name):
    """[(how far, what, from picture, at, ticks held)] for every picture of a clip: its worst step."""
    c = m.CLIPS[name]
    ts = c.times()
    ps = [points(m.model(c.pose(t))) for t in ts]
    out = []
    for i in range(len(ps) - (not c.loop)):
        a, b = ps[i], ps[(i + 1) % len(ps)]
        d, n = max(((float(np.linalg.norm(b[n] - a[n])) * K.PX, n) for n in a if n in b), default=(0.0, 'a ball'))
        out.append((d, n, i, ts[i], c.ticks[i]))
    return out


def _one(job):
    return job[1], steps(importlib.import_module(job[0]), job[1])


def main(args):
    mod, *names = [a for a in args if not a.startswith('--')]
    m = importlib.import_module(mod)
    rows, bad = [], []
    for n in names or [n for n in m.CLIPS if n != 'look_at_cursor']:            # that one is a grid of looks, not a move
        st = _one((mod, n))[1]
        slow, fast = [s for s in st if s[4] > 1], [s for s in st if s[4] == 1]
        over = [s for s in slow if s[0] > STEP]
        rows.append((n, over, max(slow, default=None), max(fast, default=None)))
    rows.sort(key=lambda r: -(r[1] and max(r[1])[0] or 0))
    for n, over, slow, fast in rows:
        if over or '--list' in args:
            w = max(over) if over else slow
            say = f'{w[0]:5.1f} {w[1]:8} at {w[3]:.2f} s, held {w[4]}' if w else '    -'
            print(f'{n:26} {say:38} {len(over):3} over, {over[0][3]:.2f} to {over[-1][3]:.2f} s' if over else f'{n:26} {say:38}   0 over', f'  quick {fast[0]:.0f} {fast[1]}' if fast else '')
            bad += [n] * bool(over)
            if over and '--fast' in args:
                runs = []
                for d, _, i, t, held in over:
                    t1 = t + (held + 0.5) / 30
                    if runs and t - runs[-1][1] < 0.2:
                        runs[-1][1] = t1
                    else:
                        runs.append([max(0.0, t - 0.01), t1])
                print('    fast', [(round(p, 2), round(q, 2)) for p, q in runs])
    print(f'{mod}: {len(rows)} clips, {len(bad)} with a step over {STEP} pixels on a picture held longer than a tick')


if __name__ == '__main__':
    main(sys.argv[1:])
