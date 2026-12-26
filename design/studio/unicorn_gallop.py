"""The unicorn's gallop, for its arrival down the rainbow (unicorn_arrival.py, godot/arrival.gd): the loop, and the stop at the end of it.

A stride is 0.4 s and one of its own lengths. A hoof that is down goes back at exactly the ground's speed, so whoever moves it along has to go
SPEED units a second, times the size it is shown at: then its hooves stay where they are put. Hind hooves, then the front ones, then all four
gathered under it in the air. `gallop-stop` brakes to a stand, and moves itself (path).
"""
import math

import numpy as np

import kit as K
from kit_act import act
from kit_out import Clip
from scene_parts import faced
from unicorn_clips import EARS, POSES, SPECIES, TAU, but, going, hair  # noqa: F401  (kit_out reads SPECIES here)
from unicorn_model import LOOKS, STAND, model  # noqa: F401  (kit_out reads LOOKS and model here)

CLIPS = {}
T, STRIDE, DUTY, REACH = 0.4, 286.0, 0.21, 31.0
SPEED = STRIDE / T                                                       # units a second at full size: 236 px
LAND = dict(br=0.0, bl=0.10, fr=0.36, fl=0.47)
# one hoof after it leaves the ground: (phase since it landed, ahead of home, up at the front, up behind, toe)
SWING = np.array([(DUTY, REACH - STRIDE * DUTY, 0, 0, 0), (0.29, -41, 9, 8, -58), (0.40, -33, 24, 18, -84), (0.54, -8, 34, 24, -88), (0.68, 16, 34, 22, -62), (0.81, 35, 25, 16, -22), (0.92, 42, 10, 8, 8), (1.0, REACH, 0, 0, 0)])


def hoof(n, f):
    q = (f - LAND[n]) % 1.0
    front, sd = n[0] == 'f', 1 if n[1] == 'l' else -1
    home, x = (36.0 if front else -30.0), sd * 10.0
    if q < DUTY:
        return (x, 0.0, home + REACH - STRIDE * q), 0.0
    t, v = SWING[:, 0], SWING[:, 1:]
    m = np.gradient(v, t, axis=0)
    m[0], m[-1] = (-STRIDE, 90, 80, -500), (-STRIDE, -70, -60, -60)      # it leaves the ground and meets it at the ground's own speed
    i = min(int(np.searchsorted(t, q, 'right')) - 1, len(t) - 2)
    h = t[i + 1] - t[i]
    u = (q - t[i]) / h
    z, a, b, toe = (1 + 2 * u) * (1 - u) ** 2 * v[i] + u * (1 - u) ** 2 * h * m[i] + u * u * (3 - 2 * u) * v[i + 1] + u * u * (u - 1) * h * m[i + 1]
    return (x, max(0.0, float(a if front else b)), home + float(z)), float(toe)


def gallop(t):
    f = t / T % 1.0
    c = lambda ph, n=1: math.cos(TAU * n * (f - ph))
    rock, long_ = c(0.16), c(0.33)                                       # its front end is up as the hind legs push, and its back end as it comes down in front; longest between the two
    p = but(STAND, yaw=86.0, hyaw=34.0, floor=0.5)
    for n in LAND:
        p[n], p[n + '_p'] = hoof(n, f)
    p['hip'], p['chest'], p['belly'] = (0, 62.5 - 5.0 * rock + 2.0 * c(0.86), -25 - 5 * long_), (0, 64.5 + 6.0 * rock + 2.0 * c(0.86), 24 + 5 * long_), 2.0 - 5 * long_
    p['hip_p'], p['chest_p'] = 2 + 9 * c(0.20), 1 + 10 * c(0.18)
    p['head'], p['hpitch'] = (0, 136.5 + 5.0 * c(0.22), 59 + 5 * c(0.36)), 6 + 6 * c(0.24)      # its neck gives, so its head rides more level than its shoulders
    wave = [math.sin(TAU * (f - 0.10 * i)) for i in range(9)]
    p['tail'], p['tlag'] = (14.0 + 5 * c(0.55), 0.0), tuple(r + (1.0 + 1.2 * i) * w for i, (r, w) in enumerate(zip((0, 13, 21, 22, 21, 14, 3, -7, -16), wave)))
    p['mane'], p['bounce'] = (46.0 + 7 * c(0.62), 4 * wave[2]), (0.05 * c(0.75),)
    p['ear_l'] = p['ear_r'] = -10.0 + 4 * c(0.3)
    p['twinkle'] = f
    return p


CLIPS['gallop'] = Clip(faced('gallop', gallop), T, 'run', 'run', loop=True, fps=30, path=going(90.0, SPEED))
R0 = POSES['run'] = gallop(0)

STOP = 0.50                                                              # s: it brakes for this long, over half that at full speed
braked = lambda t: (SPEED * (min(t, STOP) - min(t, STOP) ** 2 / (2 * STOP)), 0)
_stop = act(0.95, [(0, R0),
                   (0.12, dict(yaw=87.0, hip=(0, 55, -24), hip_p=4.0, chest=(0, 63, 21), chest_p=9.0, head=(0, 139, 48), hpitch=10.0, mane=(40.0, 0.0), tail=(17.0, 0.0), belly=2.0)),
                   (0.26, but(STAND, hip=(0, 50, -23), hip_p=9.0, chest=(0, 60, 19), chest_p=11.0, head=(0, 137, 44), hpitch=9.0, tail=(26.0, 0.0), tlag=tuple(0.6 * v for v in R0['tlag']), mane=(16.0, 0.0), ear_l=8.0, ear_r=8.0)),      # sat back on its hocks, its front legs out before it
                   (0.46, but(STAND, hip=(0, 57, -25), hip_p=0.0, chest=(0, 54, 27), chest_p=-5.0, head=(0, 120, 65), hpitch=-4.0, tail=(44.0, 0.0), mane=(-6.0, 0.0), ear_l=10.0, ear_r=10.0)),
                   (0.68, but(STAND, hip=(0, 63, -27), chest=(0, 65, 26), chest_p=1.0, head=(0, 139, 58), hpitch=8.0, tail=(42.0, 0.0))), (0.95, STAND)],
            dict(br=[(0.05, 0.20, 9), (0.32, 0.48, 7)], bl=[(0.02, 0.17, 9), (0.38, 0.54, 7)], fr=[(0.0, 0.15, 6), (0.24, 0.40, 9)], fl=[(0.0, 0.21, 9), (0.42, 0.58, 8)]), path=braked, lag=EARS)
CLIPS['gallop-stop'] = Clip(faced('gallop-stop', hair(_stop, 0.95, False, braked)), 0.95, 'run', 'stand', fps=30, path=braked)
