"""The three moves that come with something bought: dance (headphones), fly (aviator cap), celebrate (confetti crown).

add(book, poses, SIT, FLY, stroke, ...) writes them into a clips module. FLY is the animal in the air and stroke(t) what it does there:
the otter swims, the squirrel spreads out and glides. The dance is one groove with each animal's own arms in it.
"""
import math

import kit as K
from kit_act import blink, bump, hold
from ottsq_tools import HANDS, TAU, but, move, rest

ALL4 = ('fl', 'fr', 'bl', 'br')


def snap(v, k=0.5):
    """A sway that gets there early and leaves late, so the beat shows."""
    return v * (1 + k - k * v * v)


def add(book, poses, SIT, FLY, stroke, groove, arms, bar=2.0, high=93.0, leap=100.0, up=None, clap=None, wide=22.0, lag=None, fly_t=1.6, tail_up=(-12, -10, -8, -4), tail_down=(16, 18, 14, 8)):
    H, C, P = SIT['head'], SIT['chest'], SIT['hip']
    head = lambda x=0, y=0, z=0: dict(head=(H[0] + x, H[1] + y, H[2] + z))
    chest = lambda y=0, z=0: dict(chest=(C[0], C[1] + y, C[2] + z))
    hip = lambda y=0, z=0: dict(hip=(P[0], P[1] + y, P[2] + z))
    tail = lambda *d: dict(tail=tuple(a + b for a, b in zip(SIT['tail'], d)))
    lids = lambda v: dict(lid_l=v, lid_r=v)
    late = lag or dict(tail=0.07, tail_w=0.09, ear_l=0.05, ear_r=0.05)
    ease = lambda t, a, b: float(K.ease((t - a) / (b - a)))

    # --- dance: two beats a second. It bends its knees on every beat, its hips go one way and its head the other -----------------------------
    UP = but(SIT, happy=1.0, mouth=0.35, **{**hip(groove['up'], 2), **chest(1.35 * groove['up'], 2), **head(0, 1.45 * groove['up'], 2)})

    def dance(t):
        p = dict(UP)
        s = lambda d=0.0: snap(math.cos(TAU * (t - d)))
        dip = lambda d=0.0: 0.5 + 0.5 * math.cos(TAU * 2 * (t - d))                     # 1 on the beat
        w, n = groove['sway'], groove['dip']
        p['hip'] = (w * s(), UP['hip'][1] - n * dip(), UP['hip'][2])
        p['chest'] = (0.35 * w * s(0.03), UP['chest'][1] - 1.3 * n * dip(0.02), UP['chest'][2])
        p['head'] = (-0.75 * w * s(0.05), UP['head'][1] - 1.5 * n * dip(0.05), UP['head'][2])
        p['lean'], p['hroll'] = groove['lean'] * s(0.02), groove['roll'] * s(0.06)
        for f, d in (('bl', -1), ('br', 1)):                                            # the foot with no weight on it lifts its heel
            q = max(0.0, d * s(0.02)) ** 1.5
            p[f] = (SIT[f][0], 7.0 * q, SIT[f][2])
            p[f + '_p'] = -20.0 * q
        p['tail_w'] = tuple(v + a * s(d) for v, a, d in zip(SIT['tail_w'], groove['tail_w'], (0.02, 0.07, 0.12, 0.18)))
        p['tail'] = tuple(v + a * (dip(d) - 0.5) + b * (0.5 + 0.5 * s(d + 0.04)) for v, a, b, d in zip(SIT['tail'], groove['tail'], groove['swing'], (0.0, 0.06, 0.12, 0.18)))
        p['ear_l'] = p['ear_r'] = 5.0 * dip(0.10)
        p.update(arms(t % bar, p))
        return p
    D0 = poses['dancing'] = dance(0.0)
    book.clip('dance-in', move(0.5, [(0, SIT), (0.16, {**hip(-3), **chest(-7, 3), **head(0, -10, 4), 'fat': 1.04, **lids(0.6), 'happy': 1.0}), (0.36, but(D0, **{**head(D0['head'][0] - H[0], D0['head'][1] - H[1] + 4, 1)})), (0.5, D0)],
                               {'br': [(0.26, 0.5, 5)] if D0['br'][1] > 1 else []}, lag=late, own=HANDS), 0.5, 'sit', 'dancing', fps=30)
    book.clip('dance', dance, bar, 'dancing', 'dancing', loop=True, fps=30)
    book.clip('dance-out', move(0.55, [(0, D0), (0.20, but(SIT, happy=1.0, mouth=0.2, **{**hip(-3), **chest(-6, 2), **head(0, -8, 3), **lids(1.0)})), (0.36, but(SIT, happy=1.0, **{**chest(2), **head(0, 3, -1), **lids(1.0)})), (0.55, SIT)],
                                {'br': [(0.0, 0.16, 0.1)]}, lag=late, own=HANDS), 0.55, 'dancing', 'sit', fps=30)

    # --- fly: a crouch, a jump that never comes down, and a while up there ----------------------------------------------------------------------
    F0 = rest(FLY, stroke)(0.0)
    poses['fly'] = F0 = but(F0, off=high)
    go, there, everything = 0.26, 1.0, {n: [(0.26, 99, 0.10)] for n in ('bl', 'br')}
    rise = lambda t: (0.0, high * (1 - (1 - min(1.0, max(0.0, (t - go) / (there - go)))) ** 2.4))
    level = but(F0, off=0.0)
    halfway = but(level, yaw=0.45 * F0['yaw'], **{n: tuple(a + 0.55 * (b - a) for a, b in zip(SIT[n], F0[n])) for n in ('hip', 'chest', 'head', 'tail', 'tail_w', 'bl', 'br')},
                  hip_p=0.5 * (SIT['hip_p'] + F0['hip_p']), chest_p=0.5 * (SIT['chest_p'] + F0['chest_p']), bl_p=0.8 * F0['bl_p'], br_p=0.8 * F0['br_p'])
    book.clip('fly-in', move(1.15, [
        (0, SIT), (0.20, {**hip(-3), **chest(-11, 5), **head(0, -18, 8), 'hpitch': 14.0, 'look': (0.0, 3.0), 'fat': 1.06, **tail(*tail_down)}),
        (0.32, but(SIT, wide=1.10, look=(0.0, 3.0), hpitch=14.0, fat=0.95, **{**hip(5, 2), **chest(9, 3), **head(0, 13, 1), **tail(*tail_up)})),
        (0.56, but(halfway, wide=1.12, mouth=0.4, hpitch=8.0)), (0.86, but(level, wide=1.05)), (1.15, level)],
        {n: [(go, 1.15, 0.1)] for n in ('bl', 'br')}, rise, late, lambda t: dict(off=rise(t)[1]), {**HANDS, **everything}), 1.15, 'sit', 'fly', fps=30, path=rise)
    book.clip('fly', rest(F0, lambda t: {k: tuple(a - b for a, b in zip(v, stroke(0.0)[k])) if isinstance(v, tuple) else v - stroke(0.0)[k] for k, v in stroke(t).items()}, blink(0.62 * fly_t)),
              fly_t, 'fly', 'fly', loop=True, fps=30, path=lambda t: (0.0, 4.0 * math.sin(TAU * t / fly_t) ** 2))
    low = {n: (SIT[n][0], 7, SIT[n][2]) for n in ('bl', 'br')}
    down = 0.62                                                                          # when its feet find the floor
    fall = lambda t: (0.0, -high * min(1.0, t / down) ** 1.9)
    book.clip('fly-out', move(1.3, [
        (0, level), (0.30, but(halfway, wide=1.12, look=(1.0, -4.0), hpitch=-2.0)), (0.54, but(SIT, wide=1.08, look=(0.0, -4.0), hpitch=0.0, bl=low['bl'], br=low['br'], bl_p=-16.0, br_p=-16.0, **{**hip(3), **chest(6), **head(0, 9), **tail(*tail_down)})),
        (down + 0.02, but(SIT, hpitch=2.0, **{**hip(1), **chest(1), **head(0, 2, 1), **lids(0.6), 'happy': 1.0, **tail(*tail_down)})),
        (down + 0.11, but(SIT, fat=1.06, happy=1.0, **{**hip(-3), **chest(-10, 4), **head(0, -15, 7), **lids(1.0), **tail(*tail_down)})), (0.94, but(SIT, happy=1.0, mouth=0.2, **{**chest(2), **head(0, 4, -1), **lids(1.0)})),
        (1.12, {}), (1.3, SIT)],
        {n: [(0.0, down, 0.1)] for n in ('bl', 'br')}, fall, late, lambda t: dict(off=max(0.0, high + fall(t)[1])), {**HANDS, 'bl': [(-1, down, 0.01)], 'br': [(-1, down, 0.01)]}), 1.3, 'fly', 'sit', fps=30, path=fall)

    # --- celebrate: the confetti goes off over its head in the first moment, and it jumps for joy with everything in the air ------------------
    a, z, b, y2 = 0.32, 0.80, 0.96, 1.20                                                   # off the ground, down; and a little one after it
    arc = lambda t, p, q, h: 4 * h * (t - p) * (q - t) / (q - p) ** 2 if p < t < q else 0.0
    jump = lambda t: (0.0, arc(t, a, z, leap) + arc(t, b, y2, 0.16 * leap))
    cheer = lambda k=1.0, **more: but(SIT, **{'happy': 1.0, 'mouth': 0.7, **lids(1.0), **{n: tuple(u + k * (v - u) for u, v in zip(SIT[n], up[n])) for n in up}, **more})
    small = {n: (SIT[n][0], 4, SIT[n][2]) for n in ('bl', 'br')}
    book.clip('celebrate', move(2.05, [
        (0, SIT), (0.07, {'wide': 1.14, 'look': (0.0, 5.0), **head(0, 2, -1), 'hpitch': 12.0}),
        (0.24, {**hip(-3), **chest(-12, 4), **head(0, -20, 6), 'hpitch': 6.0, 'fat': 1.07, 'wide': 1.0, 'look': (0.0, 2.0), **lids(1.0), 'happy': 1.0, **tail(*tail_down)}),
        (0.34, cheer(0.75, fat=0.94, **{**hip(5, 1), **chest(9), **head(0, 13, -1), **tail(*tail_up)})),
        (0.56, cheer(1.0, hroll=5.0, bl=(SIT['bl'][0] + 8, 8, SIT['bl'][2] + 4), br=(SIT['br'][0] - 8, 8, SIT['br'][2] + 4), bl_p=26.0, br_p=26.0, **{**hip(3), **chest(6), **head(0, 9, 1)})),
        (0.78, cheer(0.85, bl_p=0.0, br_p=0.0, bl=SIT['bl'], br=SIT['br'], **{**chest(2), **head(0, 3), **tail(*tail_down)})),
        (0.89, cheer(0.45, fat=1.06, mouth=0.4, **{**hip(-3), **chest(-11, 3), **head(0, -17, 5), **tail(*tail_down)})),
        (0.98, cheer(0.8, hroll=-6.0, **{**chest(4), **head(-3, 6)})), (1.10, cheer(0.9, hroll=-7.0, **{**chest(3), **head(-4, 5)})),
        (1.28, cheer(0.0, fat=1.04, mouth=0.5, hroll=0.0, **{**hip(-2), **chest(-6, 2), **head(0, -9, 3), **clap})), (1.40, cheer(0.0, mouth=0.5, **clap)), (1.76, {}), (1.92, but(SIT, happy=1.0, **lids(1.0))), (2.05, SIT)],
        {n: [(a - 0.02, z, 0.1), (b, y2, [(0.5 * (b + y2), small[n], -14)])] for n in ('bl', 'br')}, jump, late, lambda t: clapping(t, wide),
        {**HANDS, 'bl': [(a - 0.02, z, 0.06)], 'br': [(a - 0.02, z, 0.06)]}), 2.05, 'sit', 'sit', fps=30, path=jump)


def clapping(t, wide):
    """Three small claps, once it is back on its feet: apart, and together with a bump."""
    k = hold(t, 1.28, 1.84, 0.05)
    q = 0.5 - 0.5 * math.cos(TAU * (t - 1.26) / 0.19)
    return dict(fl=(wide * q * k, 5 * q * k, -6 * q * k), fr=(-wide * q * k, 5 * q * k, -6 * q * k), head=(0, 1.8 * q * k, 0))


def between(t, a, b, soft, bar):
    """1 from a to b in a bar that comes round again, and on its way for `soft` seconds before each."""
    f = lambda u: float(K.ease((u - a + soft) / soft) * (1 - K.ease((u - b + soft) / soft)))
    return f(t) + f(t + bar) + f(t - bar)
