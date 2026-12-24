"""How far two critters stop short of touching, and how much nearer to stand them: each half is placed by its own reach, but the
edge of one's head may be higher than the other's.

    python design/studio/rabhog_touch.py [module_a module_b]      e.g. rabbit_scenes kitten_scenes; with nothing, all of ours

Says, for every scene where they touch, the real-size pixels to take off the distance between them. The frames must be drawn."""
import importlib
import sys

import numpy as np

import kit_out as O

TOUCH = dict(sniff=('', 1.40, 1.62), mutual_groom=('-loop', 0.0, 1.6), sit_together=('-loop', 0.0, 3.0), bump=('', 0.10, 0.23))      # the clip, and the part of it when they are touching
OVERLAP = dict(mutual_groom=4.0)                                         # real pixels; else 1, so that the pens cross. A tongue is shorter than the brow and ear over it, and the washer is in front


def edge(mod, clip, t):
    """For every row of pixels at three times size, by height off the ground: how far ahead of its line it comes (minus: short of it)."""
    c, rs, now = mod.CLIPS[clip], O.recs(mod, clip), 0.0
    for k, n in enumerate(c.ticks):
        now += n / O.TICK
        if t < now - 1e-6:
            break
    r, a = rs[k], np.asarray(O.frame_png(mod, clip, k))[..., 3] > 128
    q = r.get('px', 0.45) * 3
    out = {}
    for i, row in enumerate(a):
        if row.any():
            out[round((r['box'][3] + r['path'][1]) * q) - i] = (r['box'][0] + r['path'][0] - mod.REACH[clip]) * q + row.nonzero()[0][-1] + 1
    return out


def short(a, b, scene):
    """The least they are apart while they should touch, in real pixels."""
    part, t0, t1 = TOUCH[scene]
    best = 1e9
    for t in np.arange(t0, t1, 1 / 15):
        ea, eb = (edge(m, scene + h + part, min(t, m.CLIPS[scene + h + part].T - 0.02)) for m, h in ((a, '-a'), (b, '-b')))
        best = min([best] + [-(ea[y] + eb[y]) / 3 for y in ea if y in eb])
    return best


def nearer(a, b, scene):
    """Real-size pixels to stand them nearer (or, under nought, further) than their reaches say."""
    return round(float(short(a, b, scene)) + OVERLAP.get(scene, 1.0), 1) if scene in TOUCH else 0.0


if __name__ == '__main__':
    names = sys.argv[1:3]
    for x, y in [names] if names else [(p, q) for p in ('rabbit_scenes', 'hedgehog_scenes') for q in ('rabbit_scenes', 'hedgehog_scenes')]:
        a, b = importlib.import_module(x), importlib.import_module(y)
        print(x, y, {s: nearer(a, b, s) for s in TOUCH})
