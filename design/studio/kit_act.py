"""Acting: a move written as body poses at times, with feet that stay where they are put down.

A pose's feet are in the critter's own frame, so a body that turns or travels would drag planted feet with it. act()
keeps them still in the world and moves each only in the steps it is given.

    act(T, keys, steps, path, lag, over) -> pose(t)
      keys   [(time, {values that change})], each laid over the one before; the first must be a whole pose
      steps  {foot: [(lift, land, height)]}: from where it is to where the first key at or after `land` puts it (the last step: the last key), on an
             arc `height` high; or (lift, land, [(time, place, pitch), ...]) to swing freely through places in its own frame
      path   path(t) -> (x, y), as the Clip's
      lag    {name: seconds late}, for ears and tails
      over   over(t) -> {name: amount to add}: breath, a wiggle, a blink. Make it nothing at both ends.

A species names its feet in FEET as {foot: +1 (its own left) or -1}; feet have <foot>, <foot>_p (pitch), <foot>_w (turn out).
"""
import math

import numpy as np

from kit import ease, rot, v3
from kit_out import keyed

FEET = {'fl': 1, 'fr': -1, 'bl': 1, 'br': -1}


def add(pose, more):
    for k, v in more.items():
        a = pose[k]
        pose[k] = tuple(p + q for p, q in zip(a, v)) if isinstance(a, (tuple, list)) else a + v
    return pose


def wave(t, a, b, n, fade=0.2):
    """n whole swings between times a and b, -1..1, faded in and out."""
    if t <= a or t >= b:
        return 0.0
    u = (t - a) / (b - a)
    return math.sin(2 * math.pi * n * u) * float(ease(u / fade) * ease((1 - u) / fade))


def bump(t, a, b):
    """0 up to 1 and back to 0 between a and b."""
    return math.sin(math.pi * (t - a) / (b - a)) ** 2 if a < t < b else 0.0


def hold(t, a, b, r=0.12, r2=None):
    """0, up to 1 by a + r, and back down over the last r2 before b."""
    return float(ease((t - a) / r) * ease((b - t) / (r2 or r)))


def blink(*times, d=0.16):
    """over() for blinks: both lids, shut for one frame in the middle."""
    def f(t):
        v = max(max(0.0, 1.0 - max(0.0, abs(t - m) - 0.02) / (d / 2)) for m in times)
        return dict(lid_l=v, lid_r=v)
    return f


def both(*fs):
    def f(t):
        out = {}
        for g in fs:
            for k, v in g(t).items():
                out[k] = v if k not in out else (tuple(p + q for p, q in zip(out[k], v)) if isinstance(v, tuple) else out[k] + v)
        return out
    return f


def mirror(p):
    """The same pose facing the other way."""
    q = dict(p)
    for k in ('yaw', 'hyaw', 'hroll', 'lean', 'x', 'hip_w', 'chest_w'):
        q[k] = -p[k]
    for k in ('hip', 'chest', 'head'):
        q[k] = (-p[k][0], *p[k][1:])
    q['tail_w'] = tuple(-v for v in p['tail_w'])
    q['look'] = (-p['look'][0], p['look'][1])
    if 'light' in p:
        q['light'] = -p['light']
    if 'sun' in p:
        q['sun'] = -p['sun']
    for a, b in (('fl', 'fr'), ('bl', 'br')):
        for m, n in ((a, b), (b, a)):
            q[m] = (-p[n][0], *p[n][1:])
            q[m + '_p'], q[m + '_w'] = p[n + '_p'], p[n + '_w']
    for a in ('ear_%s', 'ear_w%s', 'lid_%s'):
        q[a % 'l'], q[a % 'r'] = p[a % 'r'], p[a % 'l']
    return q


def brisk(f):
    """The same eyes, but never seen half shut: narrowed, then shut, with hardly a frame between. Not for falling asleep."""
    lid = lambda v: v if v <= 0.24 else 0.24 + (v - 0.24) * 3.6 if v <= 0.42 else 0.888 + (v - 0.42) * 0.112 / 0.58
    return lambda t: (lambda p: {**p, 'lid_l': lid(p['lid_l']), 'lid_r': lid(p['lid_r'])})(f(t))


def act(T, keys, steps=None, path=None, lag=None, over=None):
    full, cur = [], {}
    for t, d in keys:
        cur = {**cur, **d}
        full.append((t, cur))
    if full[-1][0] < T:
        full.append((T, full[-1][1]))
    body = keyed(full, lag)
    steps = steps or {}
    go = path or (lambda t: (0.0, 0.0))

    def place(t, foot, b=None):                                       # its own frame at time t -> the world
        b = b or body(t)
        g = go(t)
        return rot(b['yaw']) @ v3(foot) + v3(b['x'] + g[0], b['y'] + g[1], b['z'])

    def home(b, t, w):
        g = go(t)
        return rot(b['yaw']).T @ (v3(w) - v3(b['x'] + g[0], b['y'] + g[1], b['z']))
    tracks = {}
    for n, sd in FEET.items():
        if n not in full[0][1]:
            continue
        b0 = full[0][1]
        at, turn, pit = place(0, b0[n], b0), b0['yaw'] + sd * b0[n + '_w'], b0[n + '_p']
        tr = [(-1.0, 0.0, at, turn, pit, None, None)]
        mine = steps.get(n, [])
        for i, (lift, land, how) in enumerate(mine):                   # it lands where the next key needs it; the last, where it ends
            tk, bl = full[-1] if i == len(mine) - 1 else next((k for k in full if k[0] >= land - 1e-6), full[-1])
            goal, gturn = place(tk, bl[n], bl), bl['yaw'] + sd * bl[n + '_w']
            tr.append((lift, land, goal, gturn, bl[n + '_p'] if abs(bl[n][1]) > 1 else 0.0, how, tr[-1]))      # flat on the floor
        tracks[n] = tr

    def pose(t):
        b = body(t)
        for n, tr in tracks.items():
            sd = FEET[n]
            lift, land, goal, turn, pit, how, was = [q for q in tr if q[0] <= t + 1e-9][-1]
            if how is None or t >= land - 1e-9:                         # down, and staying there
                w, tn, p = goal, turn, pit
                b[n] = tuple(float(v) for v in home(b, t, w))
            elif isinstance(how, (int, float)):                        # a step
                u = (t - lift) / (land - lift)
                e = float(ease(u))
                w = was[2] + (goal - was[2]) * e + v3(0, how * max(0.0, math.sin(math.pi * u)) ** 0.9, 0)
                tn, p = was[3] + (turn - was[3]) * e, was[4] + (pit - was[4]) * e - 30 * math.sin(2 * math.pi * min(1, u * 1.05)) * (1 if u < 0.55 else 0.5) * min(1, how / 10)
                b[n] = tuple(float(v) for v in home(b, t, w))
            else:                                                      # swinging free, in its own frame
                bl0, bl1 = body(lift), body(land)
                ks = [(lift, dict(q=tuple(home(bl0, lift, was[2])), p=was[4]))]
                ks += [(tt, dict(q=tuple(q), p=pp)) for tt, q, pp in how] + [(land, dict(q=tuple(home(bl1, land, goal)), p=pit))]
                v = keyed(ks)(t)
                u = float(ease((t - lift) / (land - lift)))
                b[n], p, tn = v['q'], v['p'], was[3] + (turn - was[3]) * u
            b[n + '_p'], b[n + '_w'] = p, sd * (tn - b['yaw'])
        return add(b, over(t)) if over else b
    return pose
