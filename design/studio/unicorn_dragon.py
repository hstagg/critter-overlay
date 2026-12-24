"""The unicorn's half of the dragon's rarest sight, the ride over the northern lights (dragon_sky.py `aurora`), to the dragon's own times.

It returns the dragon's bow; watches it take off; turns to run its way and leaps as the dragon comes in under it; rides standing, its
hair streaming, and rears for joy as they climb; leaps off where it stood, turns to follow the dragon home, and bows its thanks.
In the air the game carries it (the script's `guest`: place, turn and size a frame), so these clips do not move it: they are only what
its body does. `ROWS` is the order they play in, `FLIPS` when it faces which way (1: as the dragon does).
"""
import math

import kit as K
from kit_act import act, add, blink, both, bump, hold, wave
from unicorn_clips import CLIPS as BASE, EARS, POSES as P0, SPECIES, TAU, but, clip as _clip, seat  # noqa: F401
from unicorn_model import LOOKS, STAND, model  # noqa: F401  (kit_out reads LOOKS and model here)
from unicorn_play import CROUCH, HIT, HOME, LAUNCH, LEV, REACH_, REBOUND, feet

USES = ('unicorn_model', 'unicorn_poses', 'unicorn_clips', 'unicorn_play', 'unicorn_dragon', 'kit_act', 'scene_parts', 'unicorn_r3')
POSES, CLIPS = dict(P0), {}
JOY = dict(lid_l=1.0, lid_r=1.0, happy=1.0)
SAD = dict(lid_l=0.0, lid_r=0.0, happy=0.0)
PRICK = dict(ear_l=14.0, ear_r=14.0)
BOW = but(STAND, hip=(0, 64, -33), hip_p=-14.0, chest=(0, 46, 12), chest_p=-18.0, belly=-2.0, head=(0, 98, 56), hyaw=36.0, hpitch=-2.0, fl=(12, 0, 62), fr=(-12, 6, 6), fr_p=-46.0, tail=(56.0, 0.0), ear_l=-8.0, ear_r=-8.0)


def clip(name, pose, T, a=None, b=None, **k):
    _clip(name, pose, T, a, b, to=CLIPS, **k)


# --- 0 to 2.8: the bow returned, up goes the dragon, round it turns to run with it ----------------------------------------------------------
TURN_AT, QUICK = 1.70, 1.32                                              # the turn it always does, a third quicker
greet = act(1.70, [(0, STAND), (0.18, dict(PRICK, hyaw=30.0, head=(0, 141, 55), hpitch=11.0, wide=1.08)), (0.40, {}), (0.78, dict(BOW, wide=1.0)), (0.92, dict(JOY)), (1.02, {}),
                   (1.26, but(STAND, head=(0, 140, 56), hpitch=10.0, look=(1.5, 3.0), wide=1.1, **PRICK)), (1.42, but(STAND, head=(0, 146, 48), hpitch=22.0, look=(0.0, 3.5), wide=1.1, **PRICK)), (1.70, STAND)],
            dict(fl=[(0.44, 0.64, 9), (1.02, 1.20, 8)], fr=[(0.48, 0.72, 8), (0.98, 1.16, 8)]), lag=EARS)
clip('aurora-greet', greet, 1.70, 'stand', 'stand', fps=30)
_t = BASE['turn'].pose
clip('aurora-turn', lambda t: _t(min(1.45, t * QUICK)), 1.1, 'stand', 'back', still=True, fps=30)

# --- 4.4 to 10: the ride ----------------------------------------------------------------------------------------------------------------------
STREAM = (0, 13, 21, 22, 21, 14, 3, -7, -16)                              # takes the droop out of its tail


def blown(t, T, k=1.0):
    """Its tail and mane in the wind, two waves of it a loop."""
    w = [math.sin(TAU * (2 * t / T - 0.11 * i)) for i in range(9)]
    return dict(tlag=tuple(k * (r + (1.8 + 1.5 * i) * v) for i, (r, v) in enumerate(zip(STREAM, w))), mane=(k * (40.0 + 5 * w[4]), k * 5 * w[2]))


RIDE = but(STAND, yaw=84.0, hip=(0, 51, -30), hip_p=4.0, chest=(0, 58, 22), chest_p=8.0, head=(0, 133, 50), hpitch=9.0, hyaw=36.0, tail=(16.0, 0.0), ear_l=-12.0, ear_r=-12.0, floor=0.0, mouth=0.35,
           fl=(17, 0, 44), fr=(-17, 0, 36), bl=(19, 0, -38), br=(-19, 0, -29), **JOY)      # its feet wide, its knees soft
RIDE_T = 1.4


def riding(t):
    """Two soft dips a loop, its head riding a little behind them."""
    a, b = math.sin(TAU * 2 * t / RIDE_T), math.sin(TAU * (2 * t / RIDE_T - 0.14))
    return dict(hip=(0, 2.6 * a, 0), chest=(0, 2.6 * a, 0), head=(1.5 * math.sin(TAU * t / RIDE_T), 3.4 * b, 0), hpitch=2.5 * b, ear_l=5 * math.sin(TAU * (2 * t / RIDE_T - 0.3)), ear_r=5 * math.sin(TAU * (2 * t / RIDE_T - 0.36)), twinkle=t / RIDE_T % 1.0, **blown(t, RIDE_T))


clip('aurora-ride', lambda t: add(dict(RIDE), riding(t)), RIDE_T, 'ride', 'ride', loop=True, still=True, fps=15)
POSES['ride'] = _r = CLIPS['aurora-ride'].pose(0)
RIDE = dict(RIDE, **{q: _r[q] for q in ('head', 'hpitch', 'ear_l', 'ear_r')})      # where a loop of it starts

# --- 2.8 to 4.4: the leap (it leaves the ground at 3.13 and is on the dragon's back at 3.75), and finding its feet there -----------------------
AWAY = dict(dict(hip=(0, 62, -26), hip_p=2.0, chest=(0, 67, 25), chest_p=6.0, head=(0, 138, 57), hpitch=6.0, ear_l=-14.0, ear_r=-14.0, floor=0.0), **feet((36, 46), (16, -40), fp=-56.0, bp=-60.0))
clip('aurora-up', seat([(0, STAND), (0.10, dict(PRICK, look=(0.0, 0.0), wide=1.06)), (0.24, dict(CROUCH)), (0.33, dict(LAUNCH, floor=0.2, **feet((6, 38), (0, -35.5), lag=4.5, fp=-30.0))), (0.52, dict(AWAY, mouth=0.4, tail=(40.0, 0.0))),
                        (0.80, dict(REACH_, floor=0.0, mouth=0.0, **feet((10, 46), (12, -42), fp=-14.0, bp=-44.0))), (0.95, dict(RIDE, **SAD, mouth=0.0, wide=1.12)), (1.03, dict(hip=(0, 42, -30), chest=(0, 48, 23), head=(0, 116, 54), hpitch=0.0, fat=1.04)),
                        (1.18, dict(hip=(0, 56, -29), chest=(0, 62, 21), head=(-4, 139, 46), hpitch=11.0, hroll=7.0, lean=4.0, fat=1.0)), (1.34, dict(hip=(0, 50, -30), chest=(0, 57, 22), head=(4, 131, 50), hroll=-5.0, lean=-3.0, wide=1.0)), (1.6, dict(RIDE, hroll=0.0, lean=0.0))],
                       over=lambda t: (lambda k, b: {q: tuple(k * v for v in b[q]) for q in b})(float(K.ease((t - 0.85) / 0.75)), blown(t - 1.6, 1.4))), 1.6, 'stand', 'ride', still=True, fps=30)

# --- once, as they climb: up on its hind legs -----------------------------------------------------------------------------------------------
UP = but(LEV, yaw=82.0, hip=(0, 48, -27), chest=(0, 84, 9), head=(0, 158, 14), hpitch=16.0, hyaw=34.0, mouth=0.6, floor=0.0, tail=(16.0, 0.0), ear_l=-12.0, ear_r=-12.0, bl=RIDE['bl'], br=RIDE['br'], **JOY)
paw = lambda t: (lambda k: dict(fl=(0, 9 * k, 6 * k), fr=(0, -9 * k, -6 * k), fl_p=22 * k, fr_p=-22 * k))(wave(t, 0.30, 1.02, 2, 0.12))
clip('aurora-whee', seat([(0, RIDE), (0.14, dict(hip=(0, 45, -30), chest=(0, 50, 23), head=(0, 119, 54), hpitch=2.0)), (0.38, UP), (0.70, dict(head=(0, 160, 10), hpitch=22.0)), (0.96, dict(head=(0, 157, 15), hpitch=13.0)),
                          (1.18, dict(RIDE, hip=(0, 46, -30), chest=(0, 52, 23), head=(0, 122, 54), hpitch=1.0)), (1.4, RIDE)], over=both(paw, lambda t: dict(twinkle=t / RIDE_T % 1.0, **blown(t, RIDE_T)))), RIDE_T, 'ride', 'ride', still=True, fps=15)

# --- 10 to 11.7: off at 10.3, down where it stood at 11.05 -------------------------------------------------------------------------------------------
clip('aurora-off', seat([(0, RIDE), (0.20, dict(CROUCH, floor=0.0, mouth=0.0, **SAD)), (0.32, dict(LAUNCH)), (0.44, dict(AWAY, mouth=0.4, tail=(40.0, 0.0), **JOY)), (0.86, dict(REACH_, mouth=0.0, **SAD, **feet((12, 44), (18, -44), fp=-12.0, bp=-52.0))),
                         (1.05, dict(REACH_, hip=(0, 60, -28), chest=(0, 57, 26), floor=1.0, **HOME)), (1.13, dict(HIT)), (1.32, dict(REBOUND, look=(1.0, 3.0))), (1.7, STAND)],
                        over=lambda t: (lambda k, b: {q: tuple(k * v for v in b[q]) for q in b})(1 - float(K.ease((t - 0.70) / 0.5)), blown(t, 1.4))), 1.7, 'ride', 'stand', still=True, fps=30)

# --- 13.15 on, facing it again: up for joy, and its thanks as the dragon settles ---------------------------------------------------------------------
clip('aurora-thanks', act(2.3, [
    (0, STAND), (0.16, dict(hip=(0, 50, -28), chest=(0, 54, 25), head=(0, 118, 62), hpitch=-4.0, tail=(24.0, 0.0), **PRICK)),
    (0.42, dict(LEV, hip_p=36.0, chest_p=42.0, chest=(0, 83, 12), head=(0, 158, 14), hpitch=16.0, mouth=0.4, **JOY)), (0.72, dict(head=(0, 157, 16), hpitch=8.0)),
    (0.98, but(STAND, hip=(0, 57, -28), hip_p=-6.0, chest=(0, 50, 27), chest_p=-8.0, head=(0, 114, 64), hpitch=-7.0, tail=(58.0, 0.0), fat=1.03)), (1.16, but(STAND, head=(0, 138, 58), hpitch=9.0, look=(2.0, 1.0))),
    (1.58, but(BOW, **JOY)), (1.80, {}), (2.06, but(STAND, head=(0, 139, 57), hpitch=9.0)), (2.3, STAND)],
    dict(br=[(0.14, 0.32, 7), (0.98, 1.14, 6)], bl=[(0.20, 0.36, 7), (0.98, 1.14, 6)],
         fr=[(0.24, 0.94, [(0.40, (-13, 70, 50), -66), (0.54, (-13, 88, 57), -30), (0.68, (-13, 72, 44), -74), (0.82, (-13, 40, 48), -40)]), (1.26, 1.50, 8), (1.80, 1.98, 8)],
         fl=[(0.27, 0.97, [(0.44, (13, 66, 44), -72), (0.58, (13, 84, 55), -34), (0.72, (13, 60, 40), -72), (0.86, (13, 26, 40), -40)]), (1.22, 1.42, 9), (1.84, 2.02, 8)]),
    lag=EARS), 2.3, 'stand', 'stand', fps=30)

ROWS = [('aurora-greet', 1), ('aurora-turn', 1), ('aurora-up', 1), ('aurora-ride', 1), ('aurora-whee', 1), ('aurora-ride', 2), ('aurora-off', 1), ('turn', 1), ('aurora-thanks', 1), ('stand-rest', 1)]
FLIPS = [(0.0, -1), (2.8, 1), (13.15, -1)]                               # a turn is drawn from the side it starts on
