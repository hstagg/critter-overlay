"""The otter's clips (kit_out.py draws them). Long, loose and playful: the study and the timings are in otter_moves.md.

  - The hips and the middle of the back ride higher than the shoulders; hind paw, fore paw on one side, then the other.
  - It bends through the whole spine. In a turn the head goes first, then the chest, the hips, and the tail's tip last.
  - Its hands are never idle: off the ground they rest together on the chest.
"""
import math

from kit_act import blink, both, bump, hold, mirror, wave
from ottsq_tools import HANDS, SIN9, TAU, Book, breathe, but, feet_at, going, move, rest, sway
from otter_model import LOOKS, SIT, model
from otter_model import STAND as _STAND

SPECIES, USES = 'otter', ('otter_model', 'otter_clips', 'ottsq_tools', 'kit_act')
CLIPS = Book()
clip = CLIPS.clip
sin, cos = (lambda a: math.sin(TAU * a)), (lambda a: math.cos(TAU * a))

# --- the walk: a rolling, low-headed amble. Its first picture is also how it stands ---------------------------------------
WALK_T, DUTY, TRAVEL = 0.8, 0.65, 53.0
SPEED = TRAVEL / DUTY / WALK_T
ORDER = dict(br=0.0, fr=0.65, bl=0.5, fl=0.15)                            # lands: near hind 0, near fore .35, far hind .5, far fore .85


def walk(t, yaw=90.0, hyaw=34.0):
    u = t / WALK_T
    p = but(_STAND, yaw=yaw, hyaw=hyaw + 1.5 * sin(u - 0.3), **feet_at(u, ORDER, DUTY, TRAVEL, dict(f=40, b=-42), dict(f=12, b=11), dict(f=16.5, b=18.5)))
    hy, cy = cos(2 * (u - 0.325)), cos(2 * (u - 0.175))                 # each end is highest over its own planted leg
    p['hip'] = (-4.5 * cos(u - 0.325), 48 + 4.2 * hy, -42)
    p['chest'] = (-3.0 * cos(u - 0.675), 46 + 3.6 * cy, 34 + 0.8 * cy)
    p['belly'] = 6.5 + 2.4 * cos(2 * (u - 0.40))
    p['hip_w'], p['chest_w'], p['lean'] = 7.0 * cos(u), 5.5 * cos(u - 0.35), 2.2 * cos(u - 0.325)
    p['head'] = (-1.2 * cos(u - 0.74), 93 + 1.5 * cos(2 * (u - 0.29)), 60 + 1.4 * cos(2 * (u - 0.40)))
    p['hpitch'], p['hroll'] = 6 + 1.4 * cos(2 * (u - 0.36)), 1.6 * sin(u - 0.2)
    p['tail'] = tuple(v + a * cos(2 * (u - d)) for v, a, d in zip(_STAND['tail'], (2, 3, 4, 7), (0.33, 0.42, 0.52, 0.64)))
    p['tail_w'] = tuple(a * cos(u - d) for a, d in ((3, 0.0), (9, 0.12), (15, 0.25), (22, 0.38)))
    return p


STAND = walk(0)
BACK = mirror(STAND)
POSES = dict(stand=STAND, sit=SIT, back=BACK)
WAYS = (('walk', 90, 34), ('walk-threequarter', 45, 28), ('walk-towards', 0, 0), ('walk-away', 180, 180), ('walk-away-threequarter', 135, 148))
for nm, yw, hy in WAYS:
    clip(nm, lambda t, yw=yw, hy=hy: walk(t, float(yw), float(hy)), WALK_T, loop=True, path=going(SPEED, yw))

# --- resting ----------------------------------------------------------------------------------------------------------------
clip('stand-rest', rest(STAND, breathe(3.0, head=1.4, hands=0), sway(3.0, 7, lift=3), blink(1.7)), 3.0, 'stand', 'stand', loop=True, fps=12)


def patting(t):                                                         # one paw pats the other, twice
    v = bump(t, 1.35, 1.62) + bump(t, 1.62, 1.89)
    return dict(fr=(1.5 * v, 6.5 * v, 1.5 * v), hroll=2.5 * hold(t, 1.2, 2.3, 0.35))


clip('sit-rest', rest(SIT, breathe(4.0), sway(4.0, 5, lift=5), blink(2.7), patting), 4.0, 'sit', 'sit', loop=True, fps=12)

# --- from walking to sitting up, facing you: the face comes first, then it swings up over its near hind paw ----------------
LAG = dict(tail=0.06, tail_w=0.10)
clip('sit-down', move(0.8, [
    (0, STAND),
    (0.10, dict(yaw=87.0, hyaw=20.0, hip=(-2, 44, -39), chest=(0, 42, 34), head=(0, 88, 61), hpitch=2.0, belly=8.0)),
    (0.25, dict(yaw=68.0, hyaw=8.0, hip=(-2, 41, -36), hip_p=10.0, chest=(0, 51, 29), chest_p=22.0, head=(-2, 104, 48), chest_w=-12.0, hip_w=8.0, tail_w=(6, 14, 20, 20))),
    (0.40, dict(yaw=36.0, hyaw=1.0, hip=(0, 38, -23), hip_p=34.0, chest=(0, 66, 14), chest_p=50.0, head=(0, 124, 27), hpitch=3.0, belly=5.0, chest_w=-10.0, hip_w=8.0, tail_w=(14, 38, 50, 54), fl=(14, 56, 44), fr=(-14, 56, 44))),
    (0.54, dict(yaw=9.0, hyaw=0.0, hip=(0, 43, -9), hip_p=58.0, chest=(0, 79, 1), chest_p=76.0, head=(0, 143, 7), belly=1.0, chest_w=-3.0, hip_w=3.0, tail_w=(42, 64, 84, 90), tail=(-18, -6, 10, 62))),
    (0.64, but(SIT, chest=(0, 81, -1), head=(0, 147, 4), hpitch=8.0, fat=0.985, tail=(-14, 0, 14, 74))),
    (0.80, SIT)],
    dict(bl=[(0.06, 0.24, 9), (0.46, 0.62, 7)], br=[(0.34, 0.48, 6)], fr=[(0.18, 0.46, 10)], fl=[(0.28, 0.54, 10)]),
    lag=LAG, own=dict(fr=[(0.18, 9, 0.24)], fl=[(0.28, 9, 0.24)])), 0.8, 'stand', 'sit')

# --- up again: a glance at where it is going, then it pours down on to its paws ------------------------------------------------
clip('stand-up', move(0.75, [
    (0, SIT),
    (0.12, dict(hyaw=22.0, chest=(0, 75, -4), head=(2, 139, 2), hpitch=3.0, look=(3.0, 0.0))),
    (0.26, dict(yaw=26.0, hyaw=32.0, hip=(0, 46, -15), hip_p=44.0, chest=(0, 68, 18), chest_p=52.0, head=(2, 124, 30), look=(1.0, 0.0), belly=2.0, chest_w=9.0, hip_w=-6.0, tail_w=(30, 66, 78, 80))),
    (0.42, dict(yaw=58.0, hyaw=35.0, hip=(0, 45, -33), hip_p=12.0, chest=(0, 45, 33), chest_p=10.0, head=(0, 92, 56), hpitch=1.0, look=(0.0, 0.0), belly=6.0, chest_w=9.0, hip_w=-8.0, tail=(-26, -4, 14, 60),
                tail_w=(16, 34, 44, 48))),
    (0.56, dict(yaw=82.0, hip=(0, 52, -41), hip_p=-4.0, chest=(0, 42, 35), chest_p=2.0, head=(0, 87, 62), hpitch=3.0, belly=8.0, chest_w=2.0, hip_w=-4.0, tail=(-32, -12, 18, 62), tail_w=(6, 12, 18, 22))),
    (0.75, STAND)],
    dict(fr=[(0.16, 0.40, 8)], fl=[(0.22, 0.46, 8)], bl=[(0.18, 0.34, 7), (0.54, 0.68, 7)], br=[(0.42, 0.56, 7)]),
    lag=LAG, own=dict(fr=[(-1, 0.30, 0.14)], fl=[(-1, 0.36, 0.14)])), 0.75, 'sit', 'stand')

# --- turning round: it folds round on itself towards you, face first ------------------------------------------------------------
FLAT = but(STAND, fl=(19, 0, 34), fr=(-19, 0, 34), bl=(21, 0, -40), br=(-21, 0, -40))
clip('turn', move(0.95, [
    (0, STAND),
    (0.13, dict(yaw=86.0, hyaw=14.0, chest_w=-5.0, hip_w=4.0, head=(-2, 90, 59), look=(-3.0, 0.0), hpitch=4.0)),
    (0.30, but(FLAT, yaw=52.0, hyaw=-8.0, chest_w=-12.0, hip_w=12.0, hip=(2, 45, -39), chest=(-5, 44, 31), head=(-12, 88, 53), hpitch=4.0, look=(-3.0, 0.0), belly=7.0, tail_w=(4, 14, 24, 30))),
    (0.47, but(FLAT, yaw=8.0, hyaw=-24.0, chest_w=-13.0, hip_w=13.0, hip=(4, 47, -37), chest=(-6, 42, 30), head=(-14, 84, 52), hpitch=3.0, look=(-2.0, 0.0), belly=8.0, tail_w=(6, 22, 36, 42))),
    (0.65, but(FLAT, yaw=-40.0, hyaw=-34.0, chest_w=-12.0, hip_w=12.0, hip=(2, 47, -39), chest=(-4, 43, 31), head=(-8, 87, 55), hpitch=4.0, look=(0.0, 0.0), belly=7.0, tail_w=(6, 22, 34, 40))),
    (0.81, but(BACK, yaw=-76.0, hyaw=-36.0, chest_w=-6.0, hip_w=5.0, tail_w=(4, 14, 24, 30))),
    (0.95, BACK)],
    dict(fr=[(0.07, 0.25, 9), (0.47, 0.64, 9)], bl=[(0.15, 0.33, 8), (0.57, 0.74, 8)], fl=[(0.24, 0.42, 9), (0.64, 0.82, 8)], br=[(0.34, 0.51, 8), (0.73, 0.90, 7)]),
    lag=dict(tail_w=0.08), over=blink(0.46, d=0.2)), 0.95, 'stand', 'back')

# --- down to sleep and up again ---------------------------------------------------------------------------------------------------
NAP = but(SIT, yaw=62.0, hip=(-3, 33, -36), hip_p=-6.0, hip_w=-14.0, chest=(-8, 30, 30), chest_p=-6.0, chest_w=-16.0, belly=5.0, fat=1.05, head=(-13, 52, 60), hyaw=26.0, hpitch=-8.0, hroll=9.0,
          fl=(8, 0, 78), fr=(-24, 0, 72), bl=(27, 0, -16), br=(-29, 0, -14), bl_w=10.0, br_w=16.0, tail=(-30, -4, 2, 10), tail_w=(40, 96, 146, 172), lid_l=1.0, lid_r=1.0, ear_l=8.0, ear_r=8.0)
POSES['nap'] = NAP


def dreaming(t):                                                        # its nose and the near paw twitch, once
    v = bump(t, 2.9, 3.1) + bump(t, 3.15, 3.35)
    return dict(hpitch=2.0 * v, fr_p=-9.0 * v, ear_r=-7.0 * v)


def asleep(t):
    b = breathe(4.8, head=1.8, hands=0)(t)
    return dict(breath=1.5 * b['breath'], chest=(0, 1.6 * b['breath'], 0), hip=(0, 1.4 * b['breath'], 0), belly=1.8 * b['breath'], head=b['head'])


clip('nap', rest(NAP, asleep, dreaming, sway(4.8, 1.5, lift=3)), 4.8, 'nap', 'nap', loop=True, fps=10)
clip('settle', move(1.6, [
    (0, SIT),
    (0.24, dict(chest=(0, 71, 3), chest_p=68.0, head=(0, 131, 12), hpitch=-5.0, lid_l=0.5, lid_r=0.5, brow=-2.2)),
    (0.56, dict(yaw=32.0, hyaw=16.0, hip=(0, 43, -18), hip_p=36.0, chest=(0, 56, 24), chest_p=34.0, head=(0, 105, 40), hpitch=0.0, lid_l=0.25, lid_r=0.25, belly=3.0, tail_w=(34, 78, 100, 110),
                fl=(14, 0, 60), fr=(-18, 0, 56), bl=(27, 0, 6), br=(-27, 0, 6))),
    (0.82, dict(yaw=46.0, hyaw=22.0, hip=(-1, 40, -28), hip_p=8.0, chest=(-3, 38, 30), chest_p=4.0, head=(-5, 78, 56), hpitch=0.0, lid_l=0.45, lid_r=0.45, hip_w=-6.0, chest_w=-8.0, tail=(-26, -2, 4, 24),
                tail_w=(36, 84, 118, 134))),
    (1.05, but(NAP, yaw=56.0, hip=(-2, 32, -34), chest=(-6, 29, 31), head=(-10, 59, 60), hpitch=-3.0, hroll=2.0, fat=1.09, lid_l=0.6, lid_r=0.6, brow=-2.2, tail_w=(38, 90, 134, 156), ear_l=0.0, ear_r=0.0)),
    (1.22, but(NAP, head=(-13, 50, 60), hroll=4.0, lid_l=0.75, lid_r=0.75, brow=-2.2, fat=1.06, ear_l=2.0, ear_r=2.0)),
    (1.42, but(NAP, ear_l=6.0, ear_r=6.0)),
    (1.6, NAP)],
    dict(fr=[(0.22, 0.50, 5), (0.80, 1.0, 4)], fl=[(0.30, 0.58, 5), (0.88, 1.08, 4)], br=[(0.62, 0.78, 4), (0.98, 1.14, 3)], bl=[(0.70, 0.86, 4), (1.04, 1.20, 3)]),
    lag=dict(tail=0.08, tail_w=0.14), own=dict(fr=[(-1, 0.36, 0.14)], fl=[(-1, 0.44, 0.14)])), 1.6, 'sit', 'nap')
clip('wake', move(1.3, [
    (0, NAP),
    (0.18, dict(lid_l=1.0, lid_r=0.45, brow=-2.2, ear_l=-3.0, ear_r=-3.0, head=(-12, 58, 61), hpitch=-2.0)),
    (0.42, dict(lid_l=0.2, lid_r=0.15, brow=0.0, head=(-8, 70, 59), hyaw=8.0, hroll=2.0, hpitch=4.0, ear_l=0.0, ear_r=0.0)),
    (0.68, dict(yaw=42.0, hyaw=2.0, hip=(-1, 38, -26), hip_p=20.0, hip_w=-4.0, chest=(-2, 58, 24), chest_p=36.0, chest_w=-6.0, belly=3.0, fat=1.02, head=(-3, 107, 40), hroll=0.0, lid_l=0.0, lid_r=0.0,
                tail_w=(46, 78, 112, 128), tail=(-22, -4, 5, 30), fl=(15, 0, 58), fr=(-18, 0, 54), bl=(27, 0, 6), br=(-27, 0, 6))),
    (0.94, dict(yaw=8.0, hyaw=0.0, hip=(0, 43, -9), hip_p=56.0, hip_w=0.0, chest=(0, 76, 2), chest_p=74.0, chest_w=0.0, belly=1.0, fat=1.0, head=(0, 141, 8), hpitch=5.0, tail_w=(48, 76, 96, 102), tail=(-17, -3, 7, 50))),
    (1.08, but(SIT, chest=(0, 81, -1), head=(0, 147, 4), hpitch=9.0)),
    (1.3, SIT)],
    dict(fr=[(0.36, 0.54, 4), (0.74, 0.98, 6)], fl=[(0.44, 0.62, 4), (0.80, 1.04, 6)], br=[(0.56, 0.70, 4), (0.86, 1.0, 4)], bl=[(0.62, 0.78, 4), (0.92, 1.06, 4)]),
    lag=dict(tail_w=0.12), over=blink(0.30, 1.16, d=0.18), own=dict(fr=[(0.74, 9, 0.22)], fl=[(0.80, 9, 0.22)])), 1.3, 'nap', 'sit')
