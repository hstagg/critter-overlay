"""The toy sword held in both paws, for the rabbit, the lop and the hedgehog: the otter's way of holding it, on arms that are shorter still.

    python design/studio/rabhog_sword.py rabbit|lop|hedgehog OUTDIR [pose ...]     a PNG a pose, three times real size

A proposal: nothing in the game draws it yet. Sitting, the blade leans over one shoulder, clear of the face. The rabbit stands and goes along bolt
upright on its haunches, in small hops; the hedgehog on its hind feet, waddling. Washing or eating, the sword lies on the ground in front.
"""
import copy
import importlib
import math
import os
import sys

import numpy as np

import kit as K
import kit_out as O
from kit import rot, unit, v3
from ottsq_tools import but
from ottsq_wardrobe2 import SWORD

front = lambda a: (math.sin(math.radians(a)), math.cos(math.radians(a)), 0.10)          # leant to one side, for sitting facing you
ahead = lambda a: (-0.1, math.cos(math.radians(a)), math.sin(math.radians(a)))          # leant forward, for side on


APART = 7.5                                                              # each paw this far along the handle from its middle


def held(p, at, up, **k):
    """The pose with both paws on the handle: its left paw below, its right above."""
    at, up = v3(at), unit(v3(up))
    return but(p, sword=(tuple(at), tuple(up)), fl=tuple(at - up * APART), fr=tuple(at + up * APART), fl_p=0.0, fr_p=0.0, **k)


def blade(s, at, u, face, m):
    """at the middle of the handle, u the way it points, face the way its flat looks."""
    side = unit(v3(face) - u * (v3(face) @ u))
    n = unit(np.cross(u, side))
    s.group('blade', k=1)
    s.limb('blade', at + u * 19 * m, at + u * 66 * m, 10 * m, 10 * m, flat=0.6, near=side, part='blade', rest=((0, 0, 0), 80))
    s.limb('blade', at + u * 66 * m, at + u * 83 * m, 10 * m, 2, flat=0.6, near=side, part='blade', rest=((0, 0, 0), 80))
    s.group('grip', k=1)
    s.limb('grip', at - u * 14 * m, at + u * 14 * m, 5.4 * m, 5.4 * m, part='grip', rest=((0, 0, 0), 28))
    s.group('pommel', k=1)
    s.egg('pommel', at - u * 19 * m, v3(7, 7, 7) * m, part='pommel')
    s.group('guard', k=2)
    s.limb('guard', at + u * 17 * m - n * 19 * m, at + u * 17 * m + n * 19 * m, 5.8 * m, 5.8 * m, part='guard')


def poses(sp):
    """How big the sword is, and the poses it is shown in."""
    M = importlib.import_module('hedgehog_model' if sp == 'hedgehog' else 'rabbit_poses')
    if sp == 'hedgehog':
        sit = but(M.SIT, elbow=0.5)
        up = but(M.SIT, yaw=56.0, hyaw=26.0, hip=(0, 33, -6), trunk=84.0, round=18.0, head=(0, 77, 8), bl=(12, 0, 12), br=(-12, 0, 4), bl_w=8.0, br_w=8.0, elbow=0.5)
        go = but(up, bl=(12, 0, 22), br=(-12, 7, -10), br_p=-40.0, hip=(0, 34, -4), head=(0, 78, 10), lean=3.0)
        laid = ((4, 5, 44), (1, 0.05, 0.1))
        return 0.74, dict(sit=held(sit, (3, 30, 37), front(48)), stand=held(up, (0, 38, 36), ahead(46)), walk=held(go, (0, 39, 38), ahead(52)), laid=but(M.SIT, sword=laid, fl=(9, 47, 40), fr=(-9, 47, 40), elbow=1.0, happy=1.0, lid_l=1.0, lid_r=1.0))
    up = but(M.LOOKOUT, yaw=62.0, hyaw=24.0, ear_l=-8.0, ear_r=-12.0, elbow=0.6)
    go = but(up, y=9.0, hip=(0, 37, -2), chest=(0, 80, 6), head=(0, 142, 14), bl=(23, 0, 6), br=(-23, 0, 2), bl_p=-38.0, br_p=-38.0, ear_l=-26.0, ear_r=-30.0, ear_bl=-14.0, ear_br=-14.0)
    sit = but(M.SIT, chest=(0, 54, 8), head=(-2, 114, 14), hroll=-5.0, elbow=0.2)      # its head leans away from the blade
    laid = ((6, 7, 66), (1, 0.05, 0.1))
    return 0.88, dict(sit=held(sit, (8, 34, 48), front(48)), stand=held(up, (4, 57, 47), ahead(40)), walk=held(go, (4, 59, 49), ahead(46)), laid=but(M.SIT, sword=laid, fl=(12, 74, 66), fr=(-12, 74, 66), elbow=1.0, happy=1.0, lid_l=1.0, lid_r=1.0))


def scene(sp, p, m):
    if sp == 'hedgehog':
        from hedgehog_model import model
        s = model(p)
    else:
        from rabbit_model import model
        s = model(p, sp == 'lop')
        for g in ('fl', 'fr'):                                           # white on white: an arm in front of the chest needs its own edge
            s.groups[g].reach, s.groups[g].kin = 12, 6
    if p.get('sword'):
        B, (at, up) = rot(p['yaw']), p['sword']
        blade(s, v3(p['x'], p['y'], p['z']) + B @ v3(at), B @ v3(up), K.camera().T @ v3(0, 0, 1), m)
    return s


def look(sp, name='common'):
    mod = importlib.import_module('hedgehog_model' if sp == 'hedgehog' else 'rabbit_model')
    l = copy.copy(mod.LOOKS[name])
    l.parts = {**SWORD.parts, 'blade': SWORD.coat, **l.parts}
    l.marks = list(l.marks) + list(SWORD.marks)
    return l


def main():
    sp, out, *want = sys.argv[1:]
    m, P = poses(sp)
    os.makedirs(out, exist_ok=True)
    K.size(0.6)
    with O.gate():
        for n in want or P:
            g = K.solve(scene(sp, P[n], m))
            for z in (1, 3):
                K.colour(g, look(sp), zoom=z).save(os.path.join(out, f'{sp}-{n}-x{z}.png'))


if __name__ == '__main__':
    main()
