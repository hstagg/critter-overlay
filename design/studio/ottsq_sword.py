"""The toy sword held in both paws, point up: how each critter's arms go round it, and what it does when the paws are wanted for something else.

held(p, at, up) puts the paws of a pose one above the other on the handle; model(mod, p) draws the critter with the sword in its scene, at its true
depth: before the chest and the cheek, behind the paws. at is the handle's middle and up the way the blade points, in the critter's own frame.

A proposal: nothing in the game draws it yet. Standing and walking it goes up on its hind legs, since its fore paws are holding the sword. Washing or
eating, the sword lies on the ground in front of it; in the belly roll the otter hugs it.

    python design/studio/ottsq_sword.py otter|squirrel OUTDIR [pose ...]     A PNG a pose, three times real size
"""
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


def model(mod, p, m=1.0):
    s = mod.model(p)
    if p.get('sword'):
        B, (at, up) = rot(p['yaw']), p['sword']
        face = p.get('flat', K.camera().T @ v3(0, 0, 1))                    # its flat to you
        blade(s, v3(p['x'], p['y'] * 0, p['z']) + B @ v3(at), B @ v3(up), face, m)
    return s


def look(mod, name='common'):
    import copy
    l = copy.copy(mod.LOOKS[name])
    l.parts = {**SWORD.parts, 'blade': SWORD.coat, **l.parts}
    l.marks = list(l.marks) + [q for q in SWORD.marks]
    return l


def poses(sp):
    """How big the sword is, and the poses it is shown in."""
    mod = importlib.import_module(sp + '_clips')
    front = lambda a: (math.sin(math.radians(a)), math.cos(math.radians(a)), 0.12)          # leant to one side, for sitting facing you
    ahead = lambda a: (-0.1, math.cos(math.radians(a)), math.sin(math.radians(a)))          # leant forward, for side on
    if sp == 'otter':
        stand = but(mod.SIT, yaw=58.0, hyaw=30.0, hip=(0, 56, -8), hip_p=76.0, chest=(0, 97, 2), chest_p=84.0, belly=1.0, fat=0.93, head=(0, 157, 8),
                    bl=(24, 0, 14), br=(-24, 0, 10), bl_w=12.0, br_w=12.0, tail=(-34, -14, 2, 40), tail_w=(0, 4, 8, 10))
        walk = but(stand, bl=(20, 0, 40), br=(-20, 15, -30), br_p=-46.0, hip=(0, 58, -4), chest=(0, 99, 5), head=(0, 159, 12), lean=2.0)
        laid = ((8, 8, 76), (1, 0.06, 0.1))                                                 # on the ground in front of it
        return 1.12, dict(sit=held(mod.SIT, (4, 58, 60), front(38)), stand=held(stand, (0, 80, 52), ahead(38)), walk=held(walk, (0, 82, 53), ahead(44)),
                          wash=but(mod.RUB, sword=laid),
                          roll=but(mod.FLOAT, sword=((-10, 80, 30), (0, 0.16, -1)), fl=(2, 80, 36), fr=(-20, 78, 24)))
    stand = but(mod.SIT, yaw=58.0, hyaw=30.0, hip=(0, 48, -6), hip_p=74.0, chest=(0, 82, 2), chest_p=84.0, fat=0.92, head=(0, 144, 8),
                bl=(17, 0, 12), br=(-17, 0, 8), bl_w=18.0, br_w=18.0, tail=(8, 48, 86, 164), tail_w=(6, 10, 12, 14))
    walk = but(stand, bl=(15, 0, 32), br=(-15, 14, -24), br_p=-48.0, hip=(0, 50, -3), chest=(0, 84, 4), head=(0, 146, 11))
    laid = ((6, 7, 62), (1, 0.06, 0.1))
    return 1.0, dict(sit=held(mod.SIT, (4, 43, 46), front(38)), stand=held(stand, (0, 63, 46), ahead(42)), walk=held(walk, (0, 64, 47), ahead(48)),
                     wash=but(mod.SCRUB, sword=laid), eat=but(mod.CLIPS['acorn'].pose(0.05), sword=laid))


if __name__ == '__main__':
    sp, out, *want = sys.argv[1:]
    mod = importlib.import_module(sp + '_clips')
    big, P = poses(sp)
    os.makedirs(out, exist_ok=True)
    K.size(dict(otter=0.66, squirrel=0.43)[sp])
    with O.gate():
        for n in want or P:
            K.colour(K.solve(model(mod, P[n], big)), look(mod), zoom=3).save(os.path.join(out, f'{sp}-{n}.png'))
