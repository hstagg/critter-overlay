"""The toy sword as a thing worn: one drawing of it, laid on every picture of every clip by its record. In its paws in the clips of
ottsq_sword.py; on the ground in front of a critter that sits or lies; along its back in every other. Apart from that file so that a change
here draws no clip again.
"""
import math

import numpy as np

import kit as K
from kit import ease, rot, unit, v3
from ottsq_sword import BIG, ON_GROUND, blade, slung
from ottsq_wardrobe2 import SWORD

ITEM = 'toy_sword'
UNDER, ON, TOP = 0, 1, 3                                                   # kit_export's layers
HERE = ('sit', 'nap', 'loaf', 'nut', 'lean', 'float', 'dancing', 'fly', 'stare-b', 'wash-b', 'snug-b')      # poses it is on the ground for
LYING = ('sit_together-b-in', 'sit_together-b-loop', 'sit_together-b-out')     # and scenes that say no pose of their own


def item(sp, tall):
    """The sword by itself, for a kit_wear.Wardrobe: hung by the middle of its handle, always with its flat to us."""
    def scene(R):
        s = K.Scene()
        blade(s, v3(0, 0, 0), R[:, 1], R[:, 2], BIG[sp])
        return s, ['blade', 'grip', 'pommel', 'guard']
    look = K.Look(SWORD.coat, dict(SWORD.parts), list(SWORD.marks), **{k: getattr(SWORD, k) for k in ('ink',) if hasattr(SWORD, k)})
    return dict(kind='neck', scene=scene, look=look, anchor=(0, 0, 0), tall=tall)


def _hang(r, at, up, layer):
    """The record to hang it by, for a place and a way to point as the viewer has them."""
    up = unit(v3(up))
    lean, pitch = math.degrees(math.atan2(up[0], up[1])), math.degrees(math.asin(np.clip(up[2], -1, 1)))
    return ITEM, dict(r, neck=[*(round(float(v), 2) for v in at), 13, 0.0, pitch, lean], leans=True), layer


def _nearer(r, at):
    """Is it this side of the body? In the room, not as the camera has it: looking down a little, whatever is higher is nearer."""
    return ((v3(at) - v3(r['body'])) @ K.camera())[2] > 8


def _back(sp, r):
    """Where it is on its back: from the record's chest, which the models put a little below and in front of the chest's middle."""
    *at, _, yaw, pitch, tilt = r['chest']
    R = rot(yaw, pitch, tilt)
    a, u = slung(sp, R)
    off = dict(otter=(0, -26, 16), squirrel=(0, -20, 14))[sp]
    p, w = v3(at) + R @ (a - v3(off)), R @ u
    lean = -math.radians(48) * float(np.clip(-R[2, 1], 0, 1))            # facing us with it on its back, it is slung across: the handle shows over one shoulder and the point under the other arm
    M, c = np.array([[math.cos(lean), -math.sin(lean), 0], [math.sin(lean), math.cos(lean), 0], [0, 0, 1]]), p + w * 42 * BIG[sp]
    return c + M @ (p - c), M @ w


def _ground(sp, r):
    C, (a, u) = K.camera(), ON_GROUND[sp]
    return C @ v3(a) - v3(*r['path'], 0), C @ unit(v3(u))                # it stays where it was put, whatever the critter does


def hung(sp, mod, clip, k, rs):
    r = rs[k]
    if 'sword' in mod.__name__:
        *at, _, yaw, pitch, tilt = r['grip']
        return _hang(r, at, rot(yaw, pitch, tilt)[:, 1], ON)                  # it is this side of it all through
    c = mod.CLIPS[clip]
    a, b = (q in HERE or clip in LYING or clip == 'look_at_cursor' for q in (c.a, c.b))
    if a and b:
        return _hang(r, *_ground(sp, r), TOP)
    at, up = _back(sp, r)
    layer = ON if _nearer(r, at) or abs(rot(*r['chest'][4:7])[2, 0]) > 0.5 else UNDER      # side on it hangs at the side we see
    if a or b:                                                             # it slips off its back on to the ground, or goes up on to it, over a few pictures
        u = 1 - (c.T - c.times()[k]) / (1.2 if clip == 'nest' else c.T)          # the nest is long, and it sits only at the end of it
        w = float(ease((u - 0.25) / 0.35)) if b else float(ease((0.35 - u) / 0.35))
        g, gu = _ground(sp, r)
        at, up = at * (1 - w) + g * w + v3(0, 10 * math.sin(math.pi * w), 0), unit(up) * (1 - w) + unit(gu) * w
        layer = TOP if w > 0.5 else layer
    return _hang(r, at, up, layer)
