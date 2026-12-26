"""The toy sword as a thing the kitten wears: one drawing of it, hung on every picture of every clip by its record. In its paws in the clips of
kitten_sword.py, on the ground in front of it when it sits or lies, along its back in every other, as the otter and the squirrel have it
(ottsq_swordworn.py).
"""
import math

import numpy as np

import kit as K
import ottsq_sword as S0
from kit import ease, rot, unit, v3
from ottsq_swordworn import ITEM, ON, TOP, UNDER, _hang, _nearer, item  # noqa: F401

GROUND = ('sit', 'loaf', 'nap', 'dancing', 'snug', 'stare-b', 'groom-b', 'together-a', 'together-b')      # the poses it is on the ground for


def _back(r):
    """Along its back, from the record's chest; reared up, nearer its shoulder, or the point trailed far below its feet."""
    *at, _, yaw, pitch, tilt = r['chest']
    R = rot(yaw, pitch, tilt)
    a, u = S0.slung('kitten', R)
    up = float(np.clip((R[1, 2] - 0.5) / 0.45, 0, 1))                       # how far its chest points at the sky
    p, w = v3(at) + R @ (a + v3(0, 0, 36 * up) - v3(0, -30, 26)), R @ u
    lean = rot(0, 0, 48 * float(np.clip(-R[2, 1], 0, 1)))                    # facing us it is slung across: the handle over one shoulder, the point under the other arm
    c = p + w * 42 * S0.BIG['kitten']
    return c + lean @ (p - c), lean @ w


def _ground(r):
    C, (a, u) = K.camera(), S0.ON_GROUND['kitten']
    return C @ v3(a) - v3(*r['path'], 0), C @ unit(v3(u))                # it stays where it was put, whatever the kitten does


def hung(mod, clip, k, rs):
    import kitten_sword  # noqa: F401                                     (its size and places)
    r, c = rs[k], mod.CLIPS[clip]
    if clip in kitten_sword.CLIPS:
        *at, _, yaw, pitch, tilt = r['grip']
        return _hang(r, at, rot(yaw, pitch, tilt)[:, 1], ON)              # it is this side of it all through
    a, b = (q in GROUND or clip == 'look_at_cursor' for q in (c.a, c.b))
    if a and b:
        return _hang(r, *_ground(r), TOP)
    at, up = _back(r)
    layer = ON if _nearer(r, at) or abs(rot(*r['chest'][4:7])[2, 0]) > 0.5 else UNDER      # side on it hangs at the side we see
    if a or b:                                                             # it slips off its back on to the ground, or goes up on to it, over a few pictures
        u = c.times()[k] / c.T
        w = float(ease((u - 0.25) / 0.35)) if b else float(ease((0.35 - u) / 0.35))
        g, gu = _ground(r)
        at, up = at * (1 - w) + g * w + v3(0, 10 * math.sin(math.pi * w), 0), unit(up) * (1 - w) + unit(gu) * w
        layer = TOP if w > 0.5 else layer
    return _hang(r, at, up, layer)
