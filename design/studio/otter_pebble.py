"""The otter's favourite pebble: afloat on its back it takes it from the pocket under its arm, tosses it from paw to paw, throws it high,
gets it on the head, claps both paws on it and puts it away again. Real otters keep a pebble there and juggle it on their backs (otter_moves.md, 6.1).

One clip, `pebble`, from the belly roll's floating pose and back to it, so it goes between `belly_roll-in` and `belly_roll`.
"""
import math

import numpy as np

import kit as K
import otter_clips as _own
from kit import ease, rot, v3
from kit_act import brisk, bump, hold
from kit_out import Clip, keyed
from ottsq_tools import TAU, but

SPECIES, USES = 'otter', ('otter_model', 'otter_clips')
LOOKS, SKULL, FLOAT = _own.LOOKS, _own.SKULL, _own.FLOAT
STONE = v3(15, 12, 13.5)
T = 4.9
G = 2200.0                                                                  # units a second a second: everything thrown here falls alike
POCKET = (-31, 53, 18)                                                     # where the paw goes for it: its near side, under the arm, at the edge of its cream belly
LEFT, RIGHT, MID = (-2, 74, -18), (-14, 74, 26), (-8, 74, 6)               # the paws, tossing. Along the body is z; x is away from you
UP = 12                                                                    # the pebble sits this far over a paw
CAUGHT = (-10, 85, 10)
BONK, SUNK = (-17, 111, 95), (-17, 98, 96)                                  # on the near side of the top of its head, so that all of it shows; and as far as the head gives


def thrown(t, q0, q1, h):
    """(from, till, start, end, how high over the straight line): how long is what the height makes it."""
    return t, t + math.sqrt(8 * h / G), q0, q1, h


_r, _l = (-14, 92, 26), (-2, 92, -18)                                       # leaves a paw as it comes up
FLY = [thrown(0.92, _r, (-2, 86, -18), 24)]
FLY.append(thrown(FLY[-1][1] + 0.07, _l, (-14, 86, 26), 30))
FLY.append(thrown(FLY[-1][1] + 0.07, _r, (-2, 86, -18), 38))
BIG = FLY[-1][1] + 0.38
FLY.append(thrown(BIG, (-8, 89, 6), BONK, 108))
HIT = FLY[-1][1]
FLY.append(thrown(HIT + 0.07, SUNK, CAUGHT, 54))
CLAP = FLY[-1][1]
hy = lambda p, d: tuple(a + b for a, b in zip(p, d))
AWAKE = dict(lid_l=0.0, lid_r=0.0, happy=0.0)
SHUT = dict(lid_l=1.0, lid_r=1.0)


def _tosses():
    """Each throw: the paw dips and comes up as it lets go; the other is where it comes down. The head goes with it, a little ahead."""
    out, grin = [], (0.0, 0.12, 0.26)
    for i, (a, z, *_) in enumerate(FLY[:3]):
        me, to, side = ('fr', 'fl', -1) if i % 2 == 0 else ('fl', 'fr', 1)
        at = dict(fr=RIGHT, fl=LEFT)
        base = but(FLOAT, **AWAKE, **at, mouth=grin[i], hroll=16.0)
        out += [(a, but(base, **{me: hy(at[me], (0, 6, 0))}, hyaw=-2.0 * side, hpitch=20.0)),
                ((a + z) / 2, but(base, hyaw=6.0 * side, hpitch=26.0, **{me: hy(at[me], (0, 2, 0)), to: hy(at[to], (0, 3, 0))})),
                (z, but(base, hyaw=9.0 * side, hpitch=19.0)),
                (z + 0.045, but(base, hyaw=8.0 * side, hpitch=17.0, **{to: hy(at[to], (0, -11, 0))}))]
    return out


_w = lambda d, **k: but(FLOAT, **AWAKE, fr=hy(MID, (-7, d, 9)), fl=hy(MID, (7, d, -9)), **k)
_c = lambda dz, dy, **k: but(FLOAT, fr=hy(CAUGHT, (-9, dy + 1, dz + 10)), fl=hy(CAUGHT, (9, dy, dz - 10)), **k)
_keys = keyed([
    (0, FLOAT),
    (0.14, but(FLOAT, lid_l=0.0, lid_r=0.0, hpitch=8.0)),
    (0.27, but(FLOAT, **AWAKE, fr=POCKET, fl=(4, 76, 22), hyaw=-8.0, hpitch=2.0, hroll=24.0)),                          # into the pocket, and rummages
    (0.34, but(FLOAT, **AWAKE, fr=hy(POCKET, (0, -4, 5)), fl=(4, 76, 21), hyaw=-9.0, hpitch=1.0, hroll=25.0)),
    (0.41, but(FLOAT, **AWAKE, fr=hy(POCKET, (0, 1, -4)), fl=(4, 76, 20), hyaw=-9.0, hpitch=1.0, hroll=25.0)),
    (0.48, but(FLOAT, **AWAKE, fr=hy(POCKET, (0, -5, 2)), fl=(4, 76, 18), hyaw=-9.0, hpitch=2.0, hroll=24.0)),
    (0.64, but(FLOAT, **AWAKE, fr=hy(RIGHT, (0, 9, 0)), fl=(-2, 76, -8), hyaw=-1.0, hpitch=20.0, hroll=17.0, mouth=0.15)),                                                     # there it is
    (0.74, but(FLOAT, **AWAKE, fr=RIGHT, fl=LEFT, hyaw=0.0, hpitch=18.0, hroll=16.0, mouth=0.08)),
    (0.85, but(FLOAT, **AWAKE, fr=hy(RIGHT, (0, -8, 0)), fl=LEFT, hyaw=1.0, hpitch=17.0, hroll=16.0)),
    *_tosses(),
    (BIG - 0.22, _w(-2, hyaw=-2.0, hpitch=17.0, hroll=15.0, mouth=0.1)),
    (BIG - 0.10, _w(-14, hyaw=0.0, hpitch=11.0, hroll=17.0, chest=(0, 33, 51), head=(-6, 57, 94))),                       # down, for the big one
    (BIG, _w(8, hyaw=0.0, hpitch=28.0, hroll=12.0, chest=(0, 38, 53), head=(-6, 66, 92), mouth=0.25)),
    (BIG + 0.20, but(FLOAT, **AWAKE, fr=(-22, 84, 30), fl=(4, 84, -16), hpitch=33.0, hyaw=0.0, hroll=8.0, mouth=0.35, wide=1.06)),
    (HIT - 0.02, but(FLOAT, **AWAKE, fr=(-22, 90, 36), fl=(4, 90, -14), hpitch=35.0, hyaw=0.0, hroll=6.0, mouth=0.28, wide=1.08)),
    (HIT + 0.05, but(FLOAT, **SHUT, tight=1.0, fr=(-22, 78, 38), fl=(4, 78, -14), hpitch=23.0, hyaw=0.0, hroll=17.0, head=(-6, 47, 97), chest=(0, 31, 53), mouth=0.30, grin=0.0)),      # bonk
    (HIT + 0.22, but(FLOAT, **SHUT, tight=1.0, fr=(-22, 90, 40), fl=(4, 90, -18), hpitch=22.0, hyaw=1.0, hroll=17.0, head=(-6, 64, 93), mouth=0.18, grin=0.0)),
    (HIT + 0.32, but(FLOAT, **AWAKE, tight=0.0, fr=(-21, 92, 40), fl=(5, 92, -18), hpitch=22.0, hyaw=-4.0, hroll=17.0, wide=1.08, mouth=0.10, grin=0.0)),
    (CLAP - 0.06, but(FLOAT, **AWAKE, fr=(-20, 92, 40), fl=(6, 92, -20), hpitch=17.0, hyaw=-8.0, hroll=19.0, wide=1.06, mouth=0.0)),
    (CLAP + 0.01, _c(0, 0, **AWAKE, hpitch=13.0, hyaw=-8.0, hroll=21.0)),                                                    # clap
    (CLAP + 0.07, _c(0, -13, **AWAKE, hpitch=9.0, hyaw=-7.0, hroll=22.0, chest=(0, 30, 52), head=(-6, 60, 93))),
    (CLAP + 0.18, _c(3, 2, lid_l=0.0, lid_r=0.0, happy=1.0, hpitch=13.0, hyaw=-2.0, hroll=22.0, mouth=0.25)),
    (CLAP + 0.32, _c(13, 1, **SHUT, happy=1.0, hpitch=10.0, hyaw=-6.0, hroll=14.0, mouth=0.32, head=(-6, 62, 89))),       # and hugs it to its cheek
    (CLAP + 0.50, _c(11, -2, **SHUT, happy=1.0, hpitch=12.0, hyaw=-3.0, hroll=20.0, mouth=0.32, head=(-6, 62, 91))),
    (CLAP + 0.68, _c(13, 1, **SHUT, happy=1.0, hpitch=10.0, hyaw=-6.0, hroll=14.0, mouth=0.30, head=(-6, 62, 89))),
    (CLAP + 0.90, but(FLOAT, fr=POCKET, fl=(4, 76, 22), hyaw=4.0, hpitch=11.0, hroll=24.0)),                                 # and away
    (CLAP + 0.97, but(FLOAT, fr=hy(POCKET, (0, -4, 3)), fl=(4, 75, 25), hyaw=7.0, hpitch=12.0, hroll=25.0)),
    (T - 0.08, but(FLOAT, fr=hy(FLOAT['fr'], (0, 1, 0)))),
    (T, FLOAT)], hard=('happy', 'tight'))


def stone(t, p):
    """Where the pebble is, and how far it has turned over; None while it is in its pocket."""
    if not 0.40 < t < CLAP + 0.96:
        return None
    for a, b, q0, q1, up in FLY:
        if a <= t < b:
            u = (t - a) / (b - a)
            return (*(v3(q0) * (1 - u) + v3(q1) * u + v3(0, 4 * up * u * (1 - u), 0)), 360.0 * u * (2 if up > 60 else 1))
    r, l = v3(p['fr']), v3(p['fl'])
    if t < FLY[0][0]:                                                       # out of the pocket: from deep inside it, behind the paw, to on top
        w = float(ease((t - 0.46) / 0.14))
        return (*(r + v3(22, -4, 0) * (1 - w) + v3(0, UP, 0) * w), 0.0)
    if t < FLY[1][0]:
        return (*(l + v3(0, UP, 0)), 0.0)
    if t < FLY[2][0]:
        return (*(r + v3(0, UP, 0)), 0.0)
    if HIT <= t < HIT + 0.07:                                                # it stays on the head as long as the head goes down
        w = float(ease((t - HIT) / 0.05))
        return (*(v3(BONK) * (1 - w) + v3(SUNK) * w), 0.0)
    if t < BIG:                                                              # from one paw to between the two
        w = float(ease((t - FLY[2][1]) / 0.14))
        return (*((l + v3(0, UP, 0)) * (1 - w) + ((l + r) / 2 + v3(0, 7, 0)) * w), 0.0)
    w = float(ease((t - CLAP - 0.72) / 0.16))                                  # between them, a little towards you; then into the pocket behind the near one
    return (*(((l + r) / 2 + v3(-3, 1, 0)) * (1 - w) + (r + v3(22, -4, 0)) * w), 0.0)


def pebble(t):
    p = _keys(t)
    k = hold(t, 0.1, T - 0.1, 0.4)
    if HIT - 0.002 <= t < HIT + 0.26:                                         # never seen half shut
        p.update(lid_l=1.0, lid_r=1.0, tight=1.0)
    elif HIT - 0.1 < t < HIT + 0.4:
        p.update(lid_l=0.0, lid_r=0.0, tight=0.0)
    # what the hits do to the rest of it: it rocks, and its tail and feet bob after
    rock = lambda d: sum(a * math.exp(-5.0 * (t - at - d)) * math.sin(TAU * 2.4 * (t - at - d)) for at, a in ((FLY[0][1], 0.25), (FLY[1][1], 0.25), (FLY[2][1], 0.35), (BIG - 0.05, 0.8), (HIT, 1.3), (CLAP, 0.8)) if t > at + d) * hold(t, 0.1, T, 0.1, 0.3)
    p['lean'] += 3.2 * rock(0.0)
    p['hip'] = hy(p['hip'], (0, 3.0 * rock(0.03), 0))
    kick = lambda d: math.sin(TAU * t / 0.86 + d) * k                          # it paddles at the air, idly
    p['bl'], p['br'] = hy(p['bl'], (0, 5 * kick(0) + 9 * rock(0.05), 0)), hy(p['br'], (0, 5 * kick(math.pi) + 9 * rock(0.07), 0))
    p['bl_p'] += 9 * kick(-0.8)
    p['br_p'] += 9 * kick(math.pi - 0.8)
    p['tail_w'] = tuple(a * math.sin(TAU * t / 1.72 - d) * k + b * rock(0.03 + 0.04 * i) for i, (a, d, b) in enumerate(((2, 0, 4), (5, 0.5, 8), (10, 1.0, 13), (16, 1.6, 18))))
    p['breath'] += 0.4 * bump(t, 0.5, 1.9)
    q = stone(t, p)
    if q:
        p['stone'] = tuple(float(v) for v in q)
        if p['lid_l'] < 0.5:                                               # it never takes its eyes off it
            r = math.radians(p['hroll'])
            dx, dy = q[2] - p['head'][2], q[1] - p['head'][1]
            w = hold(t, 0.30, CLAP + 0.15, 0.15)
            x, y = dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r)
            p['look'] = tuple(w * float(np.clip(v / 34, -3.2, 3.2)) for v in (x, y))
    return p


def model(p):
    s = _own.model(p)
    if p.get('stone'):
        x, y, z, turn = p['stone']
        B = rot(p['yaw'])
        c, R = v3(p['x'], p['y'], p['z']) + B @ v3(x, y, z), B @ rot(0, turn, 0)
        s.group('stone', k=6)
        s.egg('stone', c, STONE, R @ rot(0, 0, 8), part='stone', rest=((0, 0, 0), STONE))
        s.egg('stone', c + R @ v3(0, 4, 6), (11, 9.5, 9.5), R, part='stone', rest=((0, 4, 6), (11, 9.5, 9.5)))      # a pebble is not a ball
        s.over = ['stone'] + [n for n in s.over if n not in ('fl', 'fr')] + ['fl', 'fr']      # over a scarf, and the paws over it
    return s


for _look in LOOKS.values():
    _look.parts['stone'] = '#A3ABB3'
    _look.marks = [*_look.marks, ('#DCE6EE', ('stone',), lambda q: np.abs(q[:, 1] - 0.5 * q[:, 2] - 0.03 * q[:, 0] ** 2 + 3) < 1.7)]
CLIPS = {'pebble': Clip(brisk(pebble), T, 'float', 'float', fps=15, fast=[(0.14, CLAP + 0.34), (CLAP + 0.68, T)])}
POSES = {'float': FLOAT}
