"""The toy sword held: by the duckling in both wings, by the turtle in both front paws when it sits and in its mouth when it walks.

A proposal, as ottsq_sword.py is for the otter and the squirrel (that file is the pattern): nothing in the game draws it yet. The sword stands in
the critter's scene at its true depth, before the chest and behind the hands. The duckling walks on two legs, so it never has to put it down.

    python design/studio/duckling_sword.py OUTDIR [name ...]        a PNG of each pose, three times real size
"""
import copy
import math
import os
import sys

import numpy as np

import duckling_clips as D
import duckling_model as DM
import kit as K
import kit_out as O
import turtle_clips as T
import turtle_hatchling as H
from duckling_forms import Build, rx, ry, rz
from kit import unit, v3
from ottsq_wardrobe2 import SWORD

US = K.camera().T @ v3(0, 0, 1)                                          # towards the viewer


def blade(s, at, u, m, face=US):
    """at: the middle of the handle; u: the way it points; its flat to the viewer."""
    side = unit(face - u * (face @ u))
    n = unit(np.cross(u, side))
    s.group('blade', k=1)
    s.limb('blade', at + u * 19 * m, at + u * 62 * m, 10.5 * m, 10.5 * m, flat=0.6, near=side, part='blade', rest=((0, 0, 0), 80))
    s.limb('blade', at + u * 62 * m, at + u * 80 * m, 10.5 * m, 2, flat=0.6, near=side, part='blade', rest=((0, 0, 0), 80))
    s.group('grip', k=1)
    s.limb('grip', at - u * 15 * m, at + u * 15 * m, 5.6 * m, 5.6 * m, part='grip', rest=((0, 0, 0), 28))
    s.group('pommel', k=1)
    s.egg('pommel', at - u * 20 * m, v3(7.4, 7.4, 7.4) * m, part='pommel')
    s.group('guard', k=2)
    s.limb('guard', at + u * 17 * m - n * 19 * m, at + u * 17 * m + n * 19 * m, 6 * m, 6 * m, part='guard')


def laid(mod, p, at, m, along=(1, 0.06, 0.16)):
    """On the ground in front of it, while its hands or its head are wanted."""
    s = mod.model(p)
    blade(s, v3(at), unit(v3(along)), m)
    return s


def look(mod, name):
    l = copy.copy(mod.LOOKS[name])
    l.parts = {**SWORD.parts, 'blade': SWORD.coat, **l.parts}
    l.marks = list(l.marks) + list(SWORD.marks)
    return l


# --- the duckling: at and up are in its body's own frame (its left is +x) ---------------------------------------------------------------------
def holding(hand):
    """Its wings, brought round the front: from the shoulder out over the breast to the handle, the tip closed over it like a mitten."""
    was = DM._wing

    def wing(b, name, side, c, shoulder, Rb, *_):
        b.group(name, k=5)
        to = hand[side] + v3(0, 0, hand['over'] * (side < 0))                       # the near one closes over the handle, the other is behind it
        out = np.array([side * 1.10 * abs(shoulder[0]), (shoulder[1] + to[1]) / 2 + 1, 0.72 * to[2]])
        pts = [shoulder + np.array([-side * 4, 2, -4]), shoulder * np.array([1.08, 0.86, 1.0]) + np.array([0, 0, 13]), out, to]
        b.curve(name, [c + Rb @ q for q in pts], [12, 15.0, 12.0, 7.5], n=3, part='wing', flat=0.62, near=Rb @ unit([side * 0.6, 0.5, 0.7]))
        return c + Rb @ to
    DM._wing = wing
    return was


def duckling(p):
    p = dict(D.POSES['stand'], **p)
    if not p.get('sword'):
        return D.model(p)
    at, up, m = p['sword']
    at, up = v3(at), unit(v3(up))
    was = holding({1: at - up * 9 * m + v3(6, -1, -6), -1: at + up * 5 * m + v3(-6, -1, -6), 'over': 9})
    try:
        s = D.model(p)
    finally:
        DM._wing = was
    b = Build(p['wall'])
    c = np.array([p['x'], p['y'], p['z']], float) + ry(p['yaw']) @ np.array([p['bl'], 0, p['bf']])
    Rb = ry(p['yaw']) @ rx(p['pitch'] - 6) @ rz(-p['roll'])
    blade(s, b.at(c + Rb @ at), b.A @ Rb @ up, m)
    return s


# --- the turtle: at and up are in its shell's own frame -----------------------------------------------------------------------------------------
def turtle(p, kind='common'):
    mod = H if kind == 'hatchling' else T
    Z = H.SIZE if kind == 'hatchling' else 1.0
    if not p.get('sword'):
        return mod.model(p)
    where, at, up, m = p['sword']
    b = Build(p['wall'])
    Rb = ry(p['yaw']) @ rx(p['pitch']) @ rz(-p['roll'])
    o = np.array([p['x'], p['y'] - 11.0 * (1 - Z), p['z']], float)
    W = lambda v: o + Rb @ (v3(v) * Z)
    if where == 'paws':
        at, up = v3(at), unit(v3(up))
        q = dict(p)
        for k, d in (('fl', 8), ('fr', -9)):
            f = W(at + up * d * m + (v3(6, -11, 9) if k == 'fr' else v3(17, -20, 5)))        # one closed over the handle, one behind it
            q.update({k + 'x': f[0] / Z, k + 'y': f[1], k + 'z': f[2] / Z, k + 'e': 1.0, k + 'p': p['pitch'] - 62.0})
        s = mod.model(q)
        blade(s, b.at(W(at)), b.A @ Rb @ up, m)
        return s
    s = mod.model(dict(p, mouth=0.8))                                   # across its open mouth, as a dog has a stick
    c, r, R = s.record['head']
    mouth = c + R @ (v3(at) * (r[0] / 52.0))
    blade(s, mouth, R @ unit(v3(up)), m)
    return s


def poses():
    lean = lambda a, z=0.10: (math.sin(math.radians(a)), math.cos(math.radians(a)), z)
    ahead = lambda a: (0.05, math.cos(math.radians(a)), math.sin(math.radians(a)))
    d = lambda c, t, s: dict(D.CLIPS[c].pose(t), sword=s)
    t = lambda c, q, s, mod=T: dict(mod.CLIPS[c].pose(q), sword=s)
    return {'duckling-sit': (duckling, 'common', d('sit', 0, ((-4, -8, 86), lean(-58, 0.30), 0.86))),
            'duckling-stand': (duckling, 'common', d('stand', 0, ((0, -6, 88), ahead(40), 0.86))),
            'duckling-walk': (duckling, 'common', d('walk', 0.1, ((0, -6, 88), ahead(40), 0.86))),
            'turtle-sit': (turtle, 'common', t('sit', 0, ('paws', (0, -4, 150), lean(-62, 0.2), 0.84))),
            'duckling-nap': (lambda p: laid(D, p, (-4, 7, 120), 0.86), 'common', dict(D.POSES['nap'])),
            'turtle-hide': (lambda p: laid(T, p, (4, 8, 150), 0.84), 'common', dict(T.POSES['tuck'])),
            'turtle-walk': (turtle, 'common', t('walk', 0.3, ('mouth', (2, -26, 60), (1, -0.06, -0.05), 0.80))),
            'baby-sit': (lambda p: turtle(p, 'hatchling'), 'hatchling', t('sit', 0, ('paws', (0, -10, 176), lean(-62, 0.2), 0.80), H)),
            'baby-walk': (lambda p: turtle(p, 'hatchling'), 'hatchling', t('walk', 0.3, ('mouth', (2, -26, 60), (1, -0.06, -0.05), 0.76), H))}


def picture(name, zoom=3):
    f, lk, p = poses()[name]
    mod = D if name.startswith('duckling') else H if name.startswith('baby') else T
    K.size(0.45 if mod is D else SIZE)
    g = K.solve(f(p))
    return K.colour(g, look(mod, lk), zoom=zoom), g


SIZE = K.PX / 0.75                                                       # the turtles', which were loaded last


if __name__ == '__main__':
    out, *want = sys.argv[1:]
    os.makedirs(out, exist_ok=True)
    with O.gate():
        for n in want or poses():
            picture(n)[0].save(f'{out}/{n}.png')
