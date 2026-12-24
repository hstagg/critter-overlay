"""How big the head is drawn, frame by frame: its area, and its width and height along its own tilt, with the ears, paws and
quills left out. A head that turns may change its shape; it must not seem to swell or shrink.

    python design/studio/rabhog_heads.py MODULE OUT.json [CLIP ...]        every clip in which the head turns by 8 degrees or more
    python design/studio/rabhog_heads.py MODULE --turn                     the resting head turned round by hand, 0 to 90 degrees

For the hedgehog the head is the face and the hood of the coat round it, `face` the cream part alone; in the ball neither is a head."""
import importlib
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['KIT_MASTER'] = '2.7'
import kit as K
import kit_out as O
import numpy as np


def alone(mod, p):
    """The head by itself, as scenes to solve: the whole of it, then the face alone where that is another thing."""
    full = mod.model(p)
    hedgehog = 'coat' in full.groups
    out = []
    for hood in ((True, False) if hedgehog else (False,)):
        s = K.Scene()
        s.parts, s.line = full.parts, full.line
        s.group('head', k=full.groups['head'].k)
        s.groups['head'].forms = list(full.groups['head'].forms)
        if hood:
            s.group('hood', k=9)
            s.groups['hood'].forms = list(full.groups['coat'].forms[5:])          # after the five of its back: the hood, and the brow if it is down
        out.append(s)
    return full, out


def size(s, tilt):
    """Area, width and height in units, the last two along the head's own tilt."""
    g = K.solve(s)
    y, x = np.nonzero(g.depth > -1e8)
    a, b = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    u, v = (x * a + y * b) / K.MASTER, (-x * b + y * a) / K.MASTER
    return [round(len(x) / K.MASTER ** 2, 1), round(float(np.ptp(u)) + 1 / K.MASTER, 2), round(float(np.ptp(v)) + 1 / K.MASTER, 2)]


def measure(mod, p):
    full, parts = alone(mod, p)
    r = O.record(full)['head']
    got = [size(s, r[6]) for s in parts]
    return dict(yaw=r[4], pitch=r[5], tilt=r[6], head=got[0], **({'face': got[1]} if len(got) > 1 else {}))


def turns(clip):
    ps = [clip.pose(t) for t in clip.times()]
    if any(p.get('ball', 0) > 0.05 for p in ps):
        return False
    return any(max(p[k] for p in ps) - min(p[k] for p in ps) >= 8 for k in ('hyaw', 'hpitch'))


def main():
    mod = importlib.import_module(sys.argv[1])
    if sys.argv[2] == '--turn':
        p = dict(mod.POSES['sit'])
        with O.gate():
            for w in range(0, 91, 10):
                print(w, {k: v for k, v in measure(mod, {**p, 'hyaw': float(w), 'hroll': 0.0}).items() if k in ('head', 'face')})
        return
    out = {}
    with O.gate():
        for n, c in mod.CLIPS.items():
            if (n in sys.argv[3:]) if sys.argv[3:] else turns(c):
                out[n] = dict(t=[round(float(t), 4) for t in c.times()], loop=bool(c.loop), frames=[measure(mod, c.pose(t)) for t in c.times()])
    json.dump(out, open(sys.argv[2], 'w'))
    print(len(out), 'clips', sum(len(v['frames']) for v in out.values()), 'frames')


if __name__ == '__main__':
    main()
