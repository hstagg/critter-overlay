"""The moves both critters make on all fours or on the edge of the screen: the stretch, the jump when you click, the climb.

add(book, poses, STAND, SIT, BALL, BOW, REACH, WALL, ...): BOW is the front half stretched out, REACH the back half, WALL the climb's
first picture (upright against a wall on the right). Everything else is worked out from those.
"""
import math

import kit as K
from kit_act import blink, bump
from ottsq_tools import HANDS, TAU, but, move

ALL4 = ('fl', 'fr', 'bl', 'br')


def add(book, poses, STAND, SIT, BALL, BOW, REACH, WALL, stretch=2.3, hop=0.85, climb_t=0.8, grab=40.0, lag=None, tall=30.0, wall_in=45.0, wall_up=92.0, px=0.495):
    lids = lambda v: dict(lid_l=v, lid_r=v)
    late = lag or dict(tail=0.07, tail_w=0.09, ear_l=0.05, ear_r=0.05)
    q = stretch / 2.3
    at = lambda p, n, dy=0, dz=0: (p[n][0], p[n][1] + dy, p[n][2] + dz)

    # --- the stretch: hands out and bottom up with a yawn, then walk forward out of it and let one hind leg trail ---------------------------------
    keys = [(0, STAND), (0.18, dict(hip=at(STAND, 'hip', -3, 2), chest=at(STAND, 'chest', -3, -3), head=at(STAND, 'head', -3, -4))),
            (0.62, but(BOW, **lids(0.6))), (0.86, but(BOW, mouth=1.0, hpitch=BOW['hpitch'] + 10, breath=1.0, **lids(1.0))), (1.10, dict(mouth=0.85)), (1.28, dict(mouth=0.0, hpitch=BOW['hpitch'], breath=0.0)),
            (1.62, but(REACH, **lids(1.0))), (1.84, dict(head=at(REACH, 'head', 1, 1))), (2.3, STAND)]
    foot = lambda n, y, z: (STAND[n][0], y, STAND[n][2] + z)
    steps = dict(fr=[(0.14, 0.34, 6), (1.24, 1.44, 6), (1.98, 2.16, 5)], fl=[(0.24, 0.46, 6), (1.32, 1.54, 6), (2.06, 2.24, 5)],
                 br=[(1.48, 2.08, [(1.66, foot('br', 7, -46), -58), (1.86, foot('br', 9, -52), -66)])])
    steps = {n: [(a * q, b * q, h if isinstance(h, (int, float)) else [(t * q, p, r) for t, p, r in h]) for a, b, h in v] for n, v in steps.items()}
    book.clip('stretch', move(stretch, [(t * q, d) for t, d in keys], steps, None, late, blink(2.02 * q)), stretch, 'stand', 'stand')

    # --- the jump when you click it: squash, up with everything off the ground, down, settle --------------------------------------------------------------
    r = hop / 0.85
    up = lambda t: (0.0, tall * max(0.0, math.sin(math.pi * (t / r - 0.16) / 0.30)) if 0.16 < t / r < 0.46 else 0.0)
    s = lambda **k: but(SIT, **k)
    air = {n: [(0.15 * r, 0.465 * r, [(0.19 * r, (SIT[n][0], 5, SIT[n][2]), -16), (0.31 * r, (SIT[n][0], 6, SIT[n][2]), -26), (0.42 * r, (SIT[n][0], 5, SIT[n][2]), -10)])] for n in ('bl', 'br')}
    tl = lambda *d: tuple(a + b for a, b in zip(SIT['tail'], d))
    book.clip('hop', move(hop, [(t * r, d) for t, d in [
        (0, SIT), (0.10, s(chest=at(SIT, 'chest', -9, 3), head=at(SIT, 'head', -15, 5), hip=at(SIT, 'hip', -4), fat=1.06, wide=1.12, tail=tl(8, 8, 6, 4))),
        (0.26, s(chest=at(SIT, 'chest', 7), head=at(SIT, 'head', 11, -1), hip=at(SIT, 'hip', 3, 1), fat=0.95, happy=1.0, mouth=0.5, fl=(SIT['fl'][0] + 15, SIT['fl'][1] + 14, SIT['fl'][2]),
                 fr=(SIT['fr'][0] - 15, SIT['fr'][1] + 14, SIT['fr'][2]), tail=tl(-12, -10, -8, -6), **lids(1.0))),
        (0.46, s(chest=at(SIT, 'chest', 1), head=at(SIT, 'head', 1), happy=1.0, mouth=0.4, tail=tl(10, 10, 8, 2), **lids(1.0))),
        (0.55, s(chest=at(SIT, 'chest', -9, 3), head=at(SIT, 'head', -14, 5), hip=at(SIT, 'hip', -4), fat=1.06, happy=1.0, mouth=0.25, tail=tl(14, 14, 10, 6), **lids(1.0))),
        (0.70, s(chest=at(SIT, 'chest', 2), head=at(SIT, 'head', 3), hroll=4.0)), (0.85, SIT)]], air, up, late, None, HANDS), hop, 'sit', 'sit', path=up)

    # --- the climb: up a wall on the right, one paw after another, the body snaking with it ---------------------------------------------------------------
    hold = 0.7

    def climb(t):
        u, p = t / climb_t, dict(WALL)
        for n, ph in (('fl', 0.0), ('br', 0.08), ('fr', 0.5), ('bl', 0.58)):
            v = (u + ph) % 1.0
            e = 0.0 if v < hold else float(K.ease((v - hold) / (1 - hold)))
            y = grab * ((0.5 - v / hold) if v < hold else e - 0.5)
            p[n] = (WALL[n][0], WALL[n][1] + y, WALL[n][2] - (10 * math.sin(math.pi * (v - hold) / (1 - hold)) if v > hold else 0))
        s1, w2 = math.sin(TAU * u), 2 * TAU * u
        p['hip'] = (WALL['hip'][0], WALL['hip'][1] + 3 * math.sin(w2), WALL['hip'][2])
        p['chest'] = (WALL['chest'][0], WALL['chest'][1] + 3 * math.sin(w2 + 0.8), WALL['chest'][2])
        p['head'] = (1.5 * s1, WALL['head'][1] + 2.5 * math.sin(w2 + 0.2), WALL['head'][2])
        p['hip_w'], p['chest_w'] = WALL['hip_w'] + 6 * s1, WALL['chest_w'] - 5 * s1
        p['tail_w'] = tuple(b + a * math.sin(TAU * u - d) for b, a, d in zip(WALL['tail_w'], (4, 9, 14, 20), (0.3, 0.9, 1.6, 2.3)))
        return p
    C0 = climb(0)
    poses['wall'] = C0
    book.clip('climb', climb, climb_t, 'wall', 'wall', loop=True, path=lambda t: (0.0, grab / hold * t / climb_t))

    mid = lambda n, k: tuple(a + (b - a) * k for a, b in zip(STAND[n], C0[n]))
    out = lambda n, dy: (C0[n][0], C0[n][1] + dy, C0[n][2] - 8)
    # it stands with its nose to the wall, so it steps in as it rears, and springs up as it grabs it: its tail needs the room to hang.
    # It pushes off again as it lets go
    rise = lambda t: wall_up * float(K.ease((t - 0.24) / 0.34))
    up_to = lambda t: (wall_in * float(K.ease((t - 0.14) / 0.40)), rise(t))
    G, FREE = 510.0 / px, 0.14                                             # it falls from the moment its paws let go, and lands in the clip after
    off = lambda t: (-24.0 * float(K.ease((t - 0.06) / 0.40)), -G / 2 * max(0.0, t - FREE) ** 2)
    book.clip('wall-on', move(0.6, [
        (0, STAND), (0.15, dict(hip=at(STAND, 'hip', -7, 3), chest=at(STAND, 'chest', -8, -4), head=at(STAND, 'head', -9, -6), hpitch=12.0, tail=mid('tail', 0.12))),
        (0.38, but(C0, off=0.0, tail=mid('tail', 0.20), hip=mid('hip', 0.55), hip_p=44.0, chest=mid('chest', 0.80), chest_p=60.0, head=mid('head', 0.86))), (0.6, but(C0, off=0.0))],
        dict(fr=[(0.17, 0.46, [(0.25, (1.6 * STAND['fr'][0], 0.42 * C0['fr'][1], STAND['fr'][2] + 30), 0), (0.34, out('fr', -14), 50)])], fl=[(0.19, 0.50, [(0.36, out('fl', -14), 50)])], br=[(0.29, 0.56, [(0.43, out('br', -12), 40)])], bl=[(0.345 - (wall_in - 45) / 200, 0.6, [(0.41, (STAND['bl'][0], 9, STAND['bl'][2] * 0.5), -30), (0.50, out('bl', -4), 40)])]), up_to, late, lambda t: dict(off=rise(t) + (C0['off'] - wall_up) * float(K.ease((t - 0.46) / 0.12)))), 0.6, 'stand', 'wall', path=up_to)
    book.clip('wall-off', move(0.55, [(0, C0), (0.14, dict(hip=at(C0, 'hip', -2, -5), head=at(C0, 'head', -5, -3), **lids(0.0), wide=1.1)), (0.55, BALL)],
                               {n: [(0.10, 0.5, 0.1)] for n in ALL4}, off, dict(tail=0.05), None, {n: [(0.10, 99, 0.2)] for n in ALL4}), 0.55, 'wall', 'air', path=off)
