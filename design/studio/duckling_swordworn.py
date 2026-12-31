"""The toy sword of the duckling and the turtles as a thing worn: one drawing of it, laid on every picture of every clip by its record. In its
wings, its paws or its mouth in the clips of duckling_sword.py and turtle_sword.py; on the ground in front of one that sits or lies; at the
duckling's side, or flat on the turtle's shell, in every other. Apart from those files so that a change here draws no clip again.
"""
import math

import numpy as np

import kit as K
from kit import ease, rot, unit, v3
from ottsq_sword import blade
from ottsq_swordworn import _hang
from ottsq_wardrobe2 import SWORD
from turtle_model import DOME, RIM_TOP

UNDER, ON, TOP = 0, 1, 3                                                   # kit_export's layers
SIZE = dict(duckling=1.0, turtle=1.0, turtle_sprout=1.0, turtle_hatchling=0.84)         # the shell's
BIG = dict(duckling=0.86, turtle=0.84, turtle_sprout=0.84, turtle_hatchling=0.78)       # how big the sword is
GROUND = dict(duckling=((-26, 7, 96), (1, 0.06, 0.12)), turtle=((-22, 8, 138), (1, 0.06, 0.12)), turtle_hatchling=((-22, 8, 138), (1, 0.06, 0.12)))       # in the room, as we see it: the handle's middle, and the way the point goes
GROUND['turtle_sprout'] = GROUND['turtle']
WALLS = ('climb', 'climb_slip', 'wall_on', 'wall_off')


def item(sp, tall):
    """The sword by itself: hung by the middle of its handle, its flat to us."""
    def scene(R):
        s = K.Scene()
        blade(s, v3(0, 0, 0), R[:, 1], R[:, 2], BIG[sp])
        return s, ['blade', 'grip', 'pommel', 'guard']
    return dict(kind='neck', scene=scene, look=K.Look(SWORD.coat, dict(SWORD.parts), list(SWORD.marks)), anchor=(0, 0, 0), tall=tall)


def put_away(sp, o, R):
    """Where it is when nobody holds it and it is not on the ground, from the record's chest (its place, its turn): always on the side we see.
    Facing us, all one would see of a blade that points back is its end: then it hangs down at the duckling's side, and lies more across the turtle's shell."""
    s, m = float(R[2, 0]), BIG[sp]
    if sp == 'duckling':
        w = 1 - float(ease((abs(s) - 0.3) / 0.5))
        return v3(o) + R @ v3(50 * float(np.clip(5 * s, -1, 1)), -8 + 8 * w, -30 + 18 * w), unit(R @ (v3(0.0, -0.30, -1) * (1 - w) + v3(0.0, -1, -0.15) * w))
    z = SIZE[sp]
    way = unit(v3(0.68 * float(np.clip(1.5 * s, -1, 1)), 0.76, -0.10))
    on = way / np.linalg.norm(way / DOME)
    n = unit(on / DOME ** 2)
    u = rot(35 * math.sin(2 * math.atan2(R[0, 2], R[2, 2]))) @ v3(0, -0.22, -0.97)
    u = unit(u - n * (n @ u))
    return v3(o) + R @ ((on + n * 8 - u * 30 * m / z + v3(0, RIM_TOP - 30, -100)) * z), R @ u


def grounded(sp):
    a, u = GROUND[sp]
    return v3(a), unit(v3(u))


def low(mod, clip, t):
    """Does it sit or lie, with a floor to put a sword on?"""
    p = mod.CLIPS[clip].pose(t)
    if 'hu' not in p and clip.startswith(DOWN):
        return True
    return not p.get('wall') and p['y'] < (52 if 'hu' in p else 36)


DOWN = ('tickle', 'stare_contest-in-b', 'stare_contest-loop-b', 'stare_contest-out-b', 'mutual_groom-in-b', 'mutual_groom-loop-b', 'mutual_groom-out-b')      # the turtle gets up a little in these, from sitting and back to it
ALOFT = ('held', 'pick_up', 'falling', 'flung', 'let_go', 'landing', 'thrown', 'tumble', 'crash', 'fly', 'take_off', 'fly_down', 'dragon_surf-a', 'dragon_ride-a', *WALLS)


def hung(sp, mod, clip, k, rs):
    """Where it is on picture k of a clip: the piece, the record to hang it by, how deep."""
    r, c = rs[k], mod.CLIPS[clip]
    if 'grip' in r:
        *at, _, yaw, pitch, tilt = r['grip']
        q = c.pose(c.times()[k])
        return _hang(r, at, rot(yaw, pitch, tilt)[:, 1], TOP if q.get('ss', 0) > 0.02 and sp != 'duckling' else ON)
    *o, _, yaw, pitch, tilt = r['chest']
    R = rot(yaw, pitch, tilt)
    at, up = put_away(sp, o, R)
    near = (v3(at) - v3(r['body']))[2] > 6
    layer = (ON if sp == 'duckling' else TOP) if near else UNDER
    a, b = (clip not in ALOFT and low(mod, clip, t) for t in (0.0, c.T - 1e-6))
    if not (a or b):
        return _hang(r, at, up, layer)
    C, (g, gu) = K.camera(), grounded(sp)
    g, gu = C @ g - v3(*r['path'], 0), C @ gu                              # it stays where it was put, whatever the critter does
    if a and b:
        return _hang(r, g, gu, TOP)
    if b:
        g = g + v3(*rs[-1]['path'], 0)                                     # put where it will be when it gets there
    u = c.times()[k] / c.T                                                 # off its back on to the ground, or up on to it, over a few pictures
    w = float(ease((u - 0.25) / 0.35)) if b else float(ease((0.35 - u) / 0.35))
    at, up = at * (1 - w) + g * w + v3(0, 10 * math.sin(math.pi * w), 0), unit(up) * (1 - w) + unit(gu) * w
    return _hang(r, at, up, TOP if w > 0.5 else layer)
