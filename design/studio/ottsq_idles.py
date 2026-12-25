"""The moves both critters make sitting up or in your hand, each at its own tempo and with its own tail.

add(book, poses, SIT, q, ...) writes them into a clips module. q: how long this animal takes over things (1 is middling). face: half the width of its head.
"""
import math

import kit as K
from kit_act import blink, both, bump, hold, wave
from ottsq_tools import HANDS, TAU, but, move, rest


def add(book, poses, SIT, HELD, BALL, q=1.0, ear=1.0, whip=None, tail_in=0.08, face=58.0):
    H, C, P = SIT['head'], SIT['chest'], SIT['hip']
    FL, FR = SIT['fl'], SIT['fr']
    head = lambda x=0, y=0, z=0: dict(head=(H[0] + x, H[1] + y, H[2] + z))
    chest = lambda y=0, z=0: dict(chest=(C[0], C[1] + y, C[2] + z))
    hip = lambda y=0, z=0: dict(hip=(P[0], P[1] + y, P[2] + z))
    paws = lambda y=0, z=0, x=0: dict(fl=(FL[0] + x, FL[1] + y, FL[2] + z), fr=(FR[0] - x, FR[1] + y, FR[2] + z))
    tail = lambda *d: dict(tail=tuple(a + b for a, b in zip(SIT['tail'], d)))
    lids = lambda v: dict(lid_l=v, lid_r=v)
    ears = lambda v: dict(ear_l=v * ear, ear_r=v * ear)
    poses.update(held=HELD, air=BALL)
    late = dict(tail=tail_in, tail_w=tail_in + 0.02, ear_l=0.05, ear_r=0.05)
    whip_, whip = whip is not None, whip or (lambda t, at, k=1.0: {})

    def one(name, T, keys, steps=None, over=None, own=HANDS, lag=None, a='sit', b='sit', path=None):
        """Times here are for a middling animal; q stretches them all."""
        ks = [(t * q, d) for t, d in keys]
        st = {f: [(x * q, y * q, h if isinstance(h, (int, float)) else [(tt * q, p, r) for tt, p, r in h]) for x, y, h in v] for f, v in (steps or {}).items()}
        book.clip(name, move(T * q, ks, st, path, lag or late, (lambda t: over(t / q)) if over else None, own), T * q, a, b, path=path)

    one('yawn', 1.9, [
        (0, SIT), (0.26, {**head(0, -4, 2), **chest(-3), 'hpitch': 0.0, **lids(0.4), 'brow': 0.0}),
        (0.72, {**head(0, 7, -6), **chest(4), **paws(5, 4, 5), 'hpitch': 22.0, 'mouth': 1.0, **lids(1.0), **ears(-16), 'breath': 1.0, 'brow': 0.0, **(tail(0, -4, -12, -40) if whip_ else tail(4, 6, 8, 14))}),
        (1.08, dict(mouth=0.95, hpitch=24.0, hroll=4.0)), (1.34, {**head(0, -2, 1), **chest(-2), **paws(), 'hpitch': 2.0, 'hroll': 0.0, 'mouth': 0.0, **ears(0), 'breath': 0.0, **tail(0, 0, 0, 0)}),
        (1.9, SIT)], over=blink(1.74))
    one('sneeze', 1.35, [
        (0, SIT), (0.16, {'hpitch': 13.0, **lids(0.5), **head(0, 5, -3), 'mouth': 0.25}), (0.27, {'hpitch': 8.0, **head(0, 2, -1), 'mouth': 0.15}),
        (0.5, {'hpitch': 26.0, **head(0, 12, -10), **lids(1.0), 'mouth': 0.6, **ears(-14), **chest(5, -2), **paws(12, 4), 'breath': 1.0, **tail(-4, -4, -4, -4)}),
        (0.60, {'hpitch': -25.0, **head(0, -25, 20), 'mouth': 0.4, **chest(-14, 10), **hip(-4, -3), **ears(18), **paws(-12, 9, 6), 'breath': 0.0, 'fat': 1.08, **(tail(9, 11, 10, 8) if whip_ else tail(20, 24, 22, 16))}),
        (0.68, {'mouth': 0.0, 'hpitch': -21.0, **head(0, -22, 18)}),
        (0.82, {'hpitch': 14.0, **head(0, 8, -5), **chest(5, -2), **hip(1, 0), 'fat': 0.97, **ears(-8), **(tail(2, 2, 0, 0) if whip_ else tail(-4, -4, 0, 4))}),       # and it throws the head back up; a squirrel's tail must not swing over its ear
        (0.96, {'hpitch': 5.0, **head(0, -1, 0), **chest(-1), **hip(), **paws(), 'fat': 1.0, **lids(0.0), **ears(-4), 'wide': 1.08, **tail(-2, -2, 0, 4)}), (1.35, SIT)], over=blink(1.08))

    def shaking(a, b, k=1.0):
        def f(t):
            if not a < t < b:
                return {}
            u = (t - a) / (b - a)
            e = float(K.ease(u / 0.15)) * (1 - u) ** 0.7 * k
            w = lambda d: math.sin(TAU * 4.6 * q * (t - a) - d) * e
            return dict(hyaw=24 * w(0), hroll=14 * w(0.5), ear_l=18 * ear * w(1.3), ear_r=-18 * ear * w(1.3), ear_wl=14 * w(1.3), ear_wr=-14 * w(1.3), lean=13 * w(1.2), chest=(11 * w(1.0), 0, 0), fl=(7 * w(1.1), 0, 0),
                        fr=(7 * w(1.1), 0, 0), hip=(-8 * w(1.8), 0, 0), tail_w=(5 * w(2.0), 15 * w(2.4), 25 * w(2.8), 36 * w(3.3)))
        return f

    one('shake_off', 1.35, [(0, SIT), (0.16, {**head(0, -8, 5), **chest(-3, 2), 'hpitch': -3.0, **lids(1.0), **paws(4, 0)}), (0.98, {}), (1.14, {**head(0, 3, -1), **chest(), **paws(), 'hpitch': 9.0, **lids(0.0)}), (1.35, SIT)],
        over=shaking(0.12, 1.1))
    one('listen', 1.8, [
        (0, SIT), (0.08, dict(ear_r=10.0 * ear, ear_wr=24.0, ear_l=8.0 * ear, look=(-4.0, 1.0))), (0.24, {'hroll': -12.0, 'hyaw': -16.0, **head(-4, 3, -1), **paws(4, 0), 'wide': 1.07}), (0.86, {}),
        (0.94, dict(ear_l=10.0 * ear, ear_wl=24.0, ear_wr=-4.0, look=(4.0, 1.0))), (1.10, {'hroll': 11.0, 'hyaw': 15.0, **head(4, 3, -1)}), (1.46, {}), (1.8, SIT)],
        over=both(blink(1.02), lambda t: dict(ear_wr=14 * bump(t, 0.45, 0.62)), lambda t: whip(t, 0.42, 0.5)))
    one('wake_up', 1.5, [(0, SIT), (0.2, {**lids(1.0), **head(0, -5, 2), 'hpitch': 0.0}), (0.42, dict(brow=0.0, **lids(0.45))), (0.64, lids(1.0)), (0.9, {**lids(0.1), 'brow': 0.0, **head(0, 3, -1), 'hpitch': 9.0}), (1.5, SIT)],
        over=both(shaking(0.86, 1.32, 0.5), lambda t: dict(hyaw=0.0)))
    one('ear_flick', 0.6, [(0, SIT), (0.6, SIT)], over=lambda t: dict(ear_r=-30 * ear * bump(t, 0.05, 0.25) - 20 * ear * bump(t, 0.27, 0.45), ear_wr=30 * bump(t, 0.05, 0.25) + 20 * bump(t, 0.27, 0.45),
                                                                      hroll=5 * wave(t, 0.03, 0.5, 2), hyaw=4 * wave(t, 0.05, 0.5, 2), lid_r=0.5 * bump(t, 0.06, 0.3)))
    one('sit_and_look', 3.0, [
        (0, SIT), (0.10, dict(look=(-5.0, 0.0))), (0.34, {'hyaw': -33.0, **head(-5, 1, -1), 'look': (-3.0, 0.0), 'chest_w': -9.0}), (1.05, {}), (1.14, dict(look=(5.0, 1.0))),
        (1.46, {'hyaw': 33.0, 'hpitch': 11.0, **head(5, 2, -1), 'look': (3.0, 1.0), 'chest_w': 9.0}), (2.25, dict(hroll=7.0)), (2.34, dict(look=(0.0, 0.0))), (2.66, but(SIT, **head(0, -1, 0))), (3.0, SIT)],
        over=both(blink(1.26, 2.48), lambda t: dict(ear_l=-14 * ear * bump(t, 1.9, 2.15)), lambda t: whip(t, 0.6, 0.7)))

    def look_at(yaw, pitch):
        k = yaw / 34
        return but(SIT, hyaw=float(yaw), hpitch=SIT['hpitch'] + pitch, look=(4.0 * k, pitch / 6), chest_w=8 * k, hroll=2 * k, **head(5 * k, pitch / 6, -abs(pitch) / 8))
    grid = [(y, p) for p in (18, 0, -18) for y in (-36, -24, -12, 0, 12, 24, 36)]           # the game shows the nearest, stepping through neighbours
    book.clip('look_at_cursor', lambda t: look_at(*grid[min(20, round(t * 10))]), 2.0, fps=10, note='a grid, 7 across and 3 up, not a move')

    def giggling(t):
        k = hold(t, 0.0, 1.8, 0.2, 0.3)
        w = lambda d, n=2.7: math.sin(TAU * n * q * t - d) * k
        return dict(hroll=10 * w(0), lean=-7 * w(0.3), chest=(5 * w(0.3), 2 * abs(w(0)), 0), head=(8 * w(0), 4 * abs(w(0.4)) - 6 * k, 0), fl=(5 * w(0.3) + 3 * k, 3 * w(0.8), 0), fr=(5 * w(0.3) - 3 * k, -3 * w(0.8), 0),
                    ear_l=10 * ear * w(1), ear_r=-10 * ear * w(1), tail_w=(2 * w(0.6), 10 * w(1), 17 * w(1.6), 25 * w(2.2)), mouth=(0.55 + 0.4 * abs(w(0.2))) * min(1, k * 1.2), lid_l=k, lid_r=k,
                    bl=(0, 9 * max(0.0, w(0.5, 1.35)), 4 * max(0.0, w(0.5, 1.35))), br=(0, 9 * max(0.0, -w(0.5, 1.35)), 4 * max(0.0, -w(0.5, 1.35))))
    one('tickle', 1.8, [(0, SIT), (0.2, dict(happy=1.0, **paws(-6, 0, -1))), (1.5, {}), (1.8, SIT)], over=giggling)

    def reeling(t):
        k = float(K.ease(t / 0.3) * K.ease((2.0 - t) / 0.7))
        a = TAU * 1.15 * t
        return dict(hroll=13 * math.sin(a) * k, head=(10 * math.sin(a) * k, -4 * k + 3 * math.cos(a) * k, 6 * math.cos(a) * k), hyaw=10 * math.sin(a + 0.8) * k, lean=6 * math.sin(a - 0.6) * k,
                    chest=(5 * math.sin(a - 0.6) * k, 0, 0), fl=(14 * k + 5 * math.sin(a - 0.6) * k, 5 * k, 0), fr=(-14 * k + 5 * math.sin(a - 0.6) * k, 5 * k, 0), ear_l=12 * ear * math.sin(a - 1) * k, ear_r=-12 * ear * math.sin(a - 1) * k,
                    lid_l=0.24 * k, lid_r=0.12 * k, brow=0.0 * k, look=(4 * math.sin(a + 1.5) * k, 3 * math.cos(a + 1.5) * k), tail_w=tuple(v * math.sin(a - d) * k for v, d in ((2, 0.5), (8, 1.0), (14, 1.5), (20, 2.1))))
    one('dizzy', 2.6, [(0, SIT), (2.05, {}), (2.14, lids(1.0)), (2.42, {}), (2.6, SIT)], over=both(reeling, shaking(2.05, 2.5, 0.8)))

    # --- glad to see you: a jump on the spot, then a wave
    hop = lambda t: (0, 34 * max(0.0, math.sin(math.pi * (t / q - 0.29) / 0.24)) if 0.29 * q < t < 0.53 * q else 0.0)
    air = {f: [(0.26, 0.56, [(0.41, (SIT[f][0], 5, SIT[f][2]), -24)])] for f in ('bl', 'br')}
    arm, out = ('fl', 1) if face > 65 else ('fr', -1)                    # the squirrel waves on the side away from its tail, where it shows
    waving = lambda t: dict(**{arm: (out * 14 * math.sin(TAU * 3.2 * (t - 0.80)) * hold(t, 0.80, 1.45, 0.08), -5 * abs(math.sin(TAU * 3.2 * (t - 0.80))) * hold(t, 0.80, 1.45, 0.08), 0)}, hroll=out * 3 * math.sin(TAU * 1.6 * (t - 0.80)) * hold(t, 0.80, 1.45, 0.1),
                            tail_w=tuple(v * wave(t, 0.7, 1.55, 3) for v in (2, 6, 11, 17)))
    up = (out * 70, H[1] - 14, 34) if face < 65 else (out * 69, C[1] + 18, 34)                                   # beside its face, clear of it
    if face > 65:                                                         # too wide a face for its arm to clear: it leans away, and the whole arm swings from the shoulder
        def waving(t):
            k, a = hold(t, 0.80, 1.45, 0.08), 0.42 + 0.42 * math.sin(TAU * 3.0 * (t - 0.80))
            return dict(**{arm: (out * 60 * (math.cos(a) - math.cos(0.42)) * k, 60 * (math.sin(a) - math.sin(0.42)) * k, 0)}, hroll=out * 3 * math.sin(TAU * 1.5 * (t - 0.80)) * k,
                        tail_w=tuple(v * wave(t, 0.7, 1.55, 3) for v in (2, 6, 11, 17)))
    one('hello', 1.8, [
        (0, SIT), (0.18, {**chest(-9, 3), **head(0, -15, 5), **hip(-3, 0), 'fat': 1.05, **ears(6), **tail(6, 6, 4, 4)}),
        (0.34, {**chest(7, 0), **head(0, 11, -1), **hip(3, 1), **paws(16, 0, 14), 'fat': 0.96, 'happy': 1.0, **lids(1.0), 'mouth': 0.5, **ears(-14), **tail(-10, -8, -6, -6)}),
        (0.56, {**chest(1, 0), **head(0, 1, 0), **hip(1, 0), **tail(10, 10, 6, 0)}), (0.66, {**chest(-9, 3), **head(0, -13, 4), **hip(-3, 0), **paws(-2, 0, 4), 'fat': 1.05, **ears(8)}),
        (0.82, but(SIT, happy=1.0, mouth=0.4, hroll=(-8.0 if face < 65 else 11.0) * out, **{**lids(1.0), **head((-8 if face < 65 else -13) * out, 3, -1), arm: up})), (1.36, {}), (1.62, {'mouth': 0.0, 'hroll': -3.0 * out, arm: SIT[arm]}), (1.66, lids(0.0)), (1.8, SIT)], air, over=waving, path=hop)

    # --- in your hand, and let go
    free = {f: [(0.06, 0.4, 0.1)] for f in ('bl', 'br')}
    lifted = {**HANDS, 'bl': [(0.06, 99, 0.1)], 'br': [(0.06, 99, 0.1)]}
    everything = {f: [(-1, 99, 0.1)] for f in ('fl', 'fr', 'bl', 'br')}
    one('pickup', 0.4, [(0, SIT), (0.10, {**chest(-4), **head(0, -7, 3), 'wide': 1.14, 'fat': 1.04, **ears(-10)}), (0.28, but(HELD, y=HELD['y'] + 7, fat=0.93, wide=1.14)), (0.4, HELD)], free, own=lifted, b='held')

    def dangling(t):
        s = lambda d, n=1: math.sin(TAU * n * t / 1.8 - d) + math.sin(d)
        return dict(hip=(6 * s(0), 0, 0), lean=4 * s(0), bl=(10 * s(0.4), 0, 4 * s(0.9, 2)), br=(10 * s(0.6), 0, -4 * s(0.9, 2)), fl=(1.5 * s(0.2), 2 * s(0.5, 2), 0), fr=(1.5 * s(0.2), -2 * s(0.5, 2), 0),
                    tail_w=(5 * s(0.3), 10 * s(0.7), 16 * s(1.1), 24 * s(1.5)), hroll=-2 * s(0.2))
    book.clip('held', rest(HELD, dangling, blink(1.2)), 1.8, 'held', 'held', loop=True, fps=15)
    one('let-go', 0.25, [(0, HELD), (0.10, {'tail': tuple(a + 0.45 * (b - a) for a, b in zip(HELD['tail'], BALL['tail']))}), (0.25, BALL)], own=everything, a='held', b='air')

    def tumbling(t):
        s = lambda d: math.sin(TAU * t / 0.6 - d) + math.sin(d)
        return dict(bl=(0, 4 * s(0), 3 * s(1)), br=(0, -4 * s(0), -3 * s(1)), fl=(0, 2 * s(0.5), 0), fr=(0, -2 * s(0.5), 0), tail=(0, 2 * s(0.4), 5 * s(0.9), 10 * s(1.4)), tail_w=(0, 3 * s(0.3), 6 * s(0.8), 9 * s(1.2)), hroll=3 * s(0.3))
    book.clip('air', rest(BALL, tumbling), 0.6, 'air', 'air', loop=True)
    half = lambda k: {n: tuple(a + (b - a) * k for a, b in zip(v, SIT[n])) if isinstance(v, tuple) else v + (SIT[n] - v) * k if isinstance(v, (int, float)) else v for n, v in BALL.items()}
    feet = {**{f: SIT[f] for f in ('bl', 'br')}, 'y': 0.0}                                                     # it opens out onto them, and is round to the front as it gives
    low = lambda k, up, back: {n: (BALL[n][0] + (SIT[n][0] - BALL[n][0]) * k, BALL[n][1] + (SIT[n][1] - BALL[n][1]) * up, BALL[n][2] + (SIT[n][2] - BALL[n][2]) * k + back) for n in ('head', 'chest')}      # still going down: up a little and down again is a wobble
    STILL_UP = 0.28 if BALL['y'] > 32 else 0.06                                                                              # of the ball's height off the floor, a picture later
    one('land', 0.85, [
        (0, BALL), (1 / 30, but(half(0.35), **{**feet, **low(0.35, 0.05, 0), 'y': BALL['y'] * STILL_UP}, bl_p=16.0, br_p=16.0, wide=1.02, mouth=0.4, **ears(-14))),      # as fast as it fell, to the floor
        (0.07, but(half(0.4), **{**feet, **low(0.4, 0.06, 0)}, bl_p=16.0, br_p=16.0, wide=1.1, mouth=0.4, **ears(-12))),
        (0.12, but(half(0.8), **{**feet, **low(0.7, 0.10, 6), **paws(4, 5, 9), **tail(9, 8, 6, 2)}, bl_p=0.0, br_p=0.0, wide=1.08, mouth=0.15)),
        (0.19, but(SIT, fat=1.07, **{**low(1.0, 0.22, 12), **lids(1.0), **tail(18, 18, 14, 6), **ears(12), 'hpitch': -6.0, **paws(-3, 6, 7)})),
        (0.30, low(1.0, 0.30, 11)), (0.51, but(SIT, wide=1.06, **{**head(0, 6, -2), **chest(3), **paws(3), **tail(-6, -6, 0, 6), **ears(-4)})), (0.85, SIT)],
        {'bl': [(0, 0.15, 0.1)], 'br': [(0, 0.15, 0.1)]}, over=blink(0.68), own={**HANDS, 'bl': [(-1, 0.15, 0.06)], 'br': [(-1, 0.15, 0.06)]}, a='air')
