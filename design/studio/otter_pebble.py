"""The otter's favourite pebble: afloat on its back it takes it from the pocket under its arm, tosses it from paw to paw, throws it high,
gets it on the head, claps both paws on it and puts it away again. Real otters keep a pebble there and juggle it on their backs (otter_moves.md, 6.1).

One clip, `pebble`, from the belly roll's floating pose and back to it, so it goes between `belly_roll-in` and `belly_roll`.
"""
import math

import numpy as np

import kit as K
import otter_clips as _own
from kit import ease, rot, v3
from kit_act import bump, hold
from kit_out import Clip, keyed
from ottsq_tools import TAU, but

SPECIES, USES = 'otter', ('otter_model', 'otter_clips')
LOOKS, SKULL, FLOAT = _own.LOOKS, _own.SKULL, _own.FLOAT
STONE = v3(15.5, 11.5, 14)
T = 4.3
POCKET = (-33, 44, 20)                                                     # where the paw goes for it: its near side, under the arm
LEFT, RIGHT, MID = (-2, 74, -12), (-14, 74, 36), (-8, 74, 14)                 # the paws, tossing. Along the body is z; x is away from you
UP = (0, 12, 0)                                                            # the pebble sits this far over a paw
CAUGHT = (-10, 84, 20)
# thrown: (from, till, start, end, how high over the straight line)
TOP = (-2, 114, 95)
FLY = [(0.92, 1.20, (-14, 86, 36), (-2, 86, -12), 24), (1.27, 1.55, (-2, 86, -12), (-14, 86, 36), 30), (1.62, 1.92, (-14, 86, 36), (-2, 86, -12), 38),
       (2.34, 2.98, (-8, 88, 14), TOP, 92), (2.98, 3.32, TOP, CAUGHT, 26)]
hy = lambda p, d: tuple(a + b for a, b in zip(p, d))
AWAKE = dict(lid_l=0.0, lid_r=0.0, happy=0.0)
_keys = keyed([
    (0, FLOAT),
    (0.14, but(FLOAT, lid_l=0.0, lid_r=0.0, hpitch=8.0)),
    (0.30, but(FLOAT, **AWAKE, fr=POCKET, fl=(4, 76, 26), hyaw=-4.0, hpitch=2.0, hroll=22.0)),                          # into the pocket
    (0.44, but(FLOAT, **AWAKE, fr=hy(POCKET, (1, -2, 2)), fl=(4, 76, 24), hyaw=-4.0, hpitch=2.0, hroll=22.0)),
    (0.70, but(FLOAT, **AWAKE, fr=RIGHT, fl=(-2, 78, 4), hyaw=2.0, hpitch=16.0, hroll=18.0)),
    (0.84, but(FLOAT, **AWAKE, fr=hy(RIGHT, (0, -8, 0)), fl=LEFT, hyaw=0.0, hpitch=20.0, hroll=16.0)),
    (0.92, but(FLOAT, **AWAKE, fr=hy(RIGHT, (0, 5, 0)), fl=LEFT, hpitch=22.0, hyaw=0.0, hroll=16.0)),
    (1.20, but(FLOAT, **AWAKE, fr=RIGHT, fl=LEFT, hpitch=20.0, hyaw=-4.0, hroll=14.0)),
    (1.235, but(FLOAT, **AWAKE, fr=RIGHT, fl=hy(LEFT, (0, -7, 0)), hpitch=20.0, hyaw=-4.0, hroll=14.0)),
    (1.27, but(FLOAT, **AWAKE, fr=RIGHT, fl=hy(LEFT, (0, 5, 0)), hpitch=22.0, hyaw=-4.0, hroll=14.0)),
    (1.55, but(FLOAT, **AWAKE, fr=RIGHT, fl=LEFT, hpitch=20.0, hyaw=4.0, hroll=18.0)),
    (1.585, but(FLOAT, **AWAKE, fr=hy(RIGHT, (0, -7, 0)), fl=LEFT, hpitch=20.0, hyaw=4.0, hroll=18.0)),
    (1.62, but(FLOAT, **AWAKE, fr=hy(RIGHT, (0, 6, 0)), fl=LEFT, hpitch=24.0, hyaw=4.0, hroll=18.0)),
    (1.92, but(FLOAT, **AWAKE, fr=hy(RIGHT, (0, 0, -4)), fl=LEFT, hpitch=20.0, hyaw=-2.0, hroll=14.0)),
    (2.08, but(FLOAT, **AWAKE, fr=hy(MID, (-7, -2, 5)), fl=hy(MID, (7, -2, -5)), hpitch=18.0, hyaw=0.0, hroll=14.0)),
    (2.22, but(FLOAT, **AWAKE, fr=hy(MID, (-7, -14, 5)), fl=hy(MID, (7, -14, -5)), hpitch=12.0, hyaw=0.0, hroll=16.0, chest=(0, 33, 51), head=(-6, 58, 94))),    # down, for the big one
    (2.34, but(FLOAT, **AWAKE, fr=hy(MID, (-7, 7, 7)), fl=hy(MID, (7, 7, -7)), hpitch=28.0, hyaw=0.0, hroll=12.0, chest=(0, 38, 53), head=(-6, 66, 92), mouth=0.25)),
    (2.56, but(FLOAT, **AWAKE, fr=(-22, 82, 36), fl=(4, 82, -4), hpitch=33.0, hyaw=0.0, hroll=8.0, mouth=0.35, wide=1.06)),
    (2.95, but(FLOAT, **AWAKE, fr=(-22, 88, 40), fl=(4, 88, 0), hpitch=35.0, hyaw=0.0, hroll=6.0, mouth=0.25, wide=1.08)),
    (3.03, but(FLOAT, lid_l=1.0, lid_r=1.0, happy=0.0, tight=1.0, fr=(-22, 78, 38), fl=(4, 78, 0), hpitch=28.0, hyaw=0.0, hroll=12.0, head=(-6, 53, 95), mouth=0.0)),      # bonk
    (3.17, but(FLOAT, lid_l=1.0, lid_r=1.0, happy=0.0, tight=1.0, fr=(-22, 88, 36), fl=(4, 88, 0), hpitch=24.0, hyaw=2.0, hroll=16.0, head=(-6, 63, 93))),
    (3.24, but(FLOAT, **AWAKE, tight=0.0, fr=(-20, 90, 33), fl=(6, 90, 6), hpitch=20.0, hyaw=2.0, hroll=18.0, wide=1.06)),
    (3.34, but(FLOAT, **AWAKE, fr=hy(CAUGHT, (-9, 3, 9)), fl=hy(CAUGHT, (9, 1, -9)), hpitch=12.0, hyaw=4.0, hroll=20.0, chest=(0, 33, 52))),                              # clapped
    (3.50, but(FLOAT, lid_l=1.0, lid_r=1.0, happy=1.0, fr=hy(CAUGHT, (-9, 1, 9)), fl=hy(CAUGHT, (9, 0, -9)), hpitch=13.0, hyaw=8.0, hroll=22.0, mouth=0.35)),
    (3.82, but(FLOAT, fr=hy(CAUGHT, (-9, 1, 9)), fl=hy(CAUGHT, (9, 0, -9)), hyaw=9.0, hroll=23.0, mouth=0.35)),
    (4.04, but(FLOAT, fr=POCKET, fl=(4, 75, 28), hyaw=8.0, hpitch=11.0, hroll=24.0)),                                        # and away
    (4.12, but(FLOAT, fr=POCKET, fl=(4, 74, 30))),
    (T, FLOAT)], hard=('happy', 'tight'))


def stone(t, p):
    """Where the pebble is, and how far it has turned over; None while it is in its pocket."""
    if not 0.38 < t < 4.06:
        return None
    for a, b, q0, q1, up in FLY:
        if a <= t < b:
            u = (t - a) / (b - a)
            return (*(v3(q0) * (1 - u) + v3(q1) * u + v3(0, 4 * up * u * (1 - u), 0)), 360.0 * u * (2 if up > 60 else 1))
    if t < 0.92 or 1.55 <= t < 1.62 or t > 3.82:                             # in the near paw, on the way out of the pocket behind it
        q = v3(p['fr'])
        w = float(ease((t - 0.44) / 0.26)) if t < 0.92 else 1.0 if t < 3 else float(ease((4.0 - t) / 0.18))
        return (*(q + v3(9, 1, 0) * (1 - w) + (v3(UP) if t < 3 else v3(CAUGHT) - v3(hy(CAUGHT, (-9, 1, 9)))) * w), 0.0)
    if 1.20 <= t < 1.27:
        return (*(v3(p['fl']) + v3(UP)), 0.0)
    if t < 2.34:                                                             # from one paw to between the two
        w = float(ease((t - 1.92) / 0.16))
        return (*((v3(p['fl']) + v3(UP)) * (1 - w) + ((v3(p['fl']) + v3(p['fr'])) / 2 + v3(0, 7 + 0, 0)) * w), 0.0)
    return (*((v3(p['fl']) + v3(p['fr'])) / 2 + v3(0, -1, 0)), 0.0)


def pebble(t):
    p = _keys(t)
    k = hold(t, 0.1, 4.2, 0.4)
    kick = lambda d: math.sin(TAU * t / 0.86 + d) * k                          # it paddles at the air, idly
    p['bl'], p['br'] = hy(p['bl'], (0, 5 * kick(0), 0)), hy(p['br'], (0, 5 * kick(math.pi), 0))
    p['bl_p'] += 9 * kick(-0.8)
    p['br_p'] += 9 * kick(math.pi - 0.8)
    p['tail_w'] = tuple(a * math.sin(TAU * t / 1.72 - d) * k for a, d in ((2, 0), (5, 0.5), (10, 1.0), (16, 1.6)))
    p['breath'] += 0.4 * bump(t, 0.5, 1.9)
    q = stone(t, p)
    if q:
        p['stone'] = tuple(float(v) for v in q)
        if p['lid_l'] < 0.5:                                               # it never takes its eyes off it
            r = math.radians(p['hroll'])
            dx, dy = q[2] - p['head'][2], q[1] - p['head'][1]
            n, w = max(1.0, math.hypot(dx, dy)), hold(t, 0.40, 3.45, 0.15)
            x, y = dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r)
            p['look'] = (3.2 * w * x / n, 3.0 * w * y / n)
    return p


def model(p):
    s = _own.model(p)
    if p.get('stone'):
        x, y, z, turn = p['stone']
        B = rot(p['yaw'])
        c, R = v3(p['x'], p['y'], p['z']) + B @ v3(x, y, z), B @ rot(0, turn, 0)
        s.group('stone', k=1)
        s.egg('stone', c, STONE, R @ rot(0, 0, 8), part='stone', rest=((0, 0, 0), STONE))
        s.over = ['stone'] + [n for n in s.over if n not in ('fl', 'fr')] + ['fl', 'fr']      # over a scarf, and the paws over it
    return s


for _look in LOOKS.values():
    _look.parts['stone'] = '#93A9BD'
    _look.marks = [*_look.marks, ('#DCE6EE', ('stone',), lambda q: np.abs(q[:, 1] - 0.25 * q[:, 0] - 1) < 2.4)]
CLIPS = {'pebble': Clip(pebble, T, 'float', 'float', fps=15, fast=[(0.14, 0.80), (0.84, 3.50), (3.82, 4.1)])}
POSES = {'float': FLOAT}
