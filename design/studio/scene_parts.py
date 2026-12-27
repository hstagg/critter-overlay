"""Small parts for scenes between two critters, for a species' own model: used by panda_scenes.py and unicorn_scenes.py.
(The beats and their times are the kitten's, for the whole cast; kitten_scenes.py is their first drawing.)"""
import math

import kit as K
from kit_act import add


ROUND = ('yawn', 'sneeze', 'wake_up', 'stretch', 'fall-asleep', 'wake', 'pickup', 'held', 'let-go', 'air', 'land', 'dizzy', 'wall-off')      # a mouth open here is a yawn or a fright; anywhere else it is a smile


def faced(name, f):
    """The rules every face keeps: an eye is open, narrowed or shut, never left between; a mouth is round only for a yawn, a sneeze or a fright."""
    snap = lambda v: v if v <= 0.24 else 0.88 + (v - 0.24) * 0.158      # no frame of it between narrowed and shut

    def g(t):
        p = f(t)
        return {**p, 'lid_l': snap(p['lid_l']), 'lid_r': snap(p['lid_r']), 'happy': 1.0 if p['happy'] > 0.03 else 0.0, 'tight': 1.0 if p.get('tight', 0.0) > 0.5 else 0.0, 'mouth': p['mouth'] if p['mouth'] > 0.07 else 0.0}      # a smile stays one till the eyes open
    return (lambda t: (lambda p: {**p, 'grin': 0.0} if p['mouth'] > 0.0 else p)(g(t))) if name in ROUND else g


def putter(model, line):
    """put(pose, x, y): the same pose with its nose at (x, y). The head goes most of the way; the chest and hips lean after it."""
    def put(p, x, y=line):
        p = dict(p)
        for _ in range(4):
            n = K.camera() @ model(p).record['anchors']['mouth']
            d = K.rot(p['yaw']).T @ K.v3(x - n[0], (y - n[1]) / math.cos(math.radians(K.CAM_PITCH)), 0)
            for k, f in (('head', 1.0), ('chest', 0.30), ('hip', 0.10)):
                p[k] = tuple(float(v + f * e) for v, e in zip(p[k], d))
        return p
    return put


def rooted(p, base, feet=('fl', 'fr', 'bl', 'br')):
    """The same pose with those feet left where `base` has them, though the body has turned."""
    p, d = dict(p), p['yaw'] - base['yaw']
    for f in feet:
        sd = 1 if f[1] == 'l' else -1
        p[f], p[f + '_w'] = tuple(float(v) for v in K.rot(d).T @ K.v3(base[f])), base[f + '_w'] - sd * d
    return p


def bounce(m, w, h):
    """A hop on the spot, in the middle of it at m, w seconds long, h high."""
    return lambda t: (0.0, h * max(0.0, math.sin(math.pi * (t - m + w / 2) / w)) if abs(t - m) < w / 2 else 0.0)


def all_feet(P, m, w, tuck):
    return {f: [(m - w / 2, m + w / 2, [(m, (P[f][0], tuck, P[f][2]), -18)])] for f in ('fl', 'fr', 'bl', 'br')}


RUN = 22.0


def knock(t, off=0.24, press=15.0):
    """How far along it is up to the moment two heads part: coming in at a walk, touching at 0.10, pressing till `off`.
    It starts from where the walk left it, RUN short of the touch."""
    return (RUN + press * 0.4) * min(1.0, t / 0.10) + press * 0.6 * float(K.ease((t - 0.10) / (off - 0.10)))


def dozing(P, first, more, up=1.0):
    """One slow breath that starts at `first`, and one small thing of its own: two that lean together do not breathe as one."""
    def f(t):
        v = float(K.ease((t - first) / 1.0)) * (1 - float(K.ease((t - first - 1.0) / 1.1)))
        return add(add(dict(P), dict(breath=v, chest=(0, 1.0 * up * v, 0), head=(0, 2.4 * up * v, 0))), more(t))
    return f


def pair(S, mod, base, parts=('',), look='common', other=None, looks=None):
    """Two in a scene for kit_stage: A from the left, B facing it, reach + reach apart. other: B's module, if it is another species."""
    o = other or mod
    name = lambda s, p: f'{base}-{s}{p}' if isinstance(p, str) else (f'{base}-{s}{p[0]}', p[1])
    first = lambda q: q if isinstance(q, str) else q[0]
    a, b = ([name(s, p) for p in parts] for s in 'ab')
    return [S.Actor(mod, a, x=-mod.REACH[first(a[0])], look=look), S.Actor(o, b, x=o.REACH[first(b[0])], face=-1, look=looks or look)]
