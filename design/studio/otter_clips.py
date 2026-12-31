"""The otter's clips (kit_out.py draws them). Long, loose and playful: the study and the timings are in otter_moves.md.

  - The hips and the middle of the back ride higher than the shoulders; hind paw, fore paw on one side, then the other.
  - It bends through the whole spine. In a turn the head goes first, then the chest, the hips, and the tail's tip last.
  - Its hands are never idle: off the ground they rest together on the chest.
"""
import math

import numpy as np

import kit as K
from kit_act import blink, both, bump, hold, mirror, wave
import ottsq_floor
import ottsq_idles
import ottsq_scenes
import ottsq_tools
import ottsq_treats
from kit import rot, v3
from kit_out import keyed
from ottsq_tools import footed, HANDS, SIN9, TAU, Book, bound_feet, breathe, but, feet_at, going, move, rest, round_keys, sway, speeds
from ottsq_treats import between
from otter_model import LOOKS, SIT, SKULL
from otter_model import model as _model
from otter_model import STAND as _STAND

SPECIES, USES = 'otter', ('otter_model',)      # the scripts a picture depends on besides its pose
CLIPS = Book()
DROWSY = ottsq_tools.DROWSY
clip = CLIPS.clip
sin, cos = (lambda a: math.sin(TAU * a)), (lambda a: math.cos(TAU * a))


def model(p):
    """With `plain` in the pose (walking away from us) its belly is as brown as its back: the cream under it only showed as a chip between the legs."""
    s = _model(p)
    if p.get('plain'):
        for f in s.groups['torso'].forms:
            f.part = s.parts.index('leg')
    return s


# --- the walk: a rolling, low-headed amble. Its first picture is also how it stands ---------------------------------------
WALK_T, DUTY, TRAVEL = 0.8, 0.65, 53.0
SPEED = TRAVEL / DUTY / WALK_T
ORDER = dict(br=0.0, fr=0.65, bl=0.5, fl=0.15)                            # lands: near hind 0, near fore .35, far hind .5, far fore .85


def walk(t, yaw=90.0, hyaw=34.0):
    u = t / WALK_T
    p = but(_STAND, yaw=yaw, hyaw=hyaw + 1.5 * sin(u - 0.3), **feet_at(u, ORDER, DUTY, TRAVEL, dict(f=41, b=-48), dict(f=12, b=11), dict(f=16.5, b=18.5)))
    hy, cy = cos(2 * (u - 0.325)), cos(2 * (u - 0.175))                 # each end is highest over its own planted leg
    p['hip'] = (-5.0 * cos(u - 0.325), 48 + 6.0 * hy, -42)
    p['chest'] = (-3.6 * cos(u - 0.675), 46 + 5.2 * cy, 34 + 0.8 * cy)
    p['belly'] = 6.5 + 2.4 * cos(2 * (u - 0.40))
    p['hip_w'], p['chest_w'], p['lean'] = 13.0 * cos(u), 12.0 * cos(u - 0.35), 3.0 * cos(u - 0.325)
    p['head'] = (-2.4 * cos(u - 0.74), 93 + 3.6 * cos(2 * (u - 0.26)), 60 + 1.4 * cos(2 * (u - 0.40)))
    p['hpitch'], p['hroll'] = 6 + 2.6 * cos(2 * (u - 0.33)), 2.8 * sin(u - 0.2)
    p['tail'] = tuple(v + a * cos(2 * (u - d)) for v, a, d in zip(_STAND['tail'], (2, 3, 4, 7), (0.33, 0.42, 0.52, 0.64)))
    p['tail_w'] = tuple(a * cos(u - d) for a, d in ((4, 0.0), (12, 0.12), (21, 0.25), (31, 0.38)))
    return p


STAND = walk(0)
BACK = mirror(STAND)
POSES = dict(stand=STAND, sit=SIT, back=BACK)
WAYS = (('walk', 90, 34), ('walk-threequarter', 45, 28), ('walk-towards', 0, 0), ('walk-away', 180, 180), ('walk-away-threequarter', 135, 148))


def going_away(t, yaw, hyaw):
    """From straight behind, a tail in line with the body is a hook drawn on its back: it hangs out to one side instead."""
    p = walk(t, yaw, hyaw)
    return dict(p, tail=tuple(a + b for a, b in zip(p['tail'], (0, 0, 0, -30))), tail_w=tuple(a + b for a, b in zip(p['tail_w'], (30, 55, 75, 85))))


for nm, yw, hy in WAYS:
    clip(nm, lambda t, yw=yw, hy=hy: {**(going_away if yw == 180 else walk)(t, float(yw), float(hy)), **(dict(plain=1) if yw > 90 else {})}, WALK_T, loop=True, path=going(SPEED, yw))

SHUFFLE = dict(bl=[(0.04, 0.20, 8)], fl=[(0.12, 0.27, 9)], br=[(0.20, 0.35, 8)], fr=[(0.27, 0.40, 9)])
for nm, way, dip in (('walk-start', speeds((0, 0), (0.4, SPEED)), dict(hip=(0, 50, -39), chest=(0, 41, 37), head=(0, 85, 65), hpitch=2.0)),
                     ('walk-stop', speeds((0, SPEED), (0.4, 0)), dict(hip=(0, 55, -40), chest=(0, 44, 32), head=(0, 95, 57), hpitch=9.0))):
    clip(nm, footed(0.4, [(0, STAND), (0.18, dip), (0.4, STAND)], SHUFFLE if nm == 'walk-stop' else {**SHUFFLE, 'fl': [(0.10, 0.27, 14)]}, path=way), 0.4, *(('stand', 'walk') if nm == 'walk-start' else ('walk', 'stand')), fps=30, path=way)      # at the walk's pace at one end

# --- resting ----------------------------------------------------------------------------------------------------------------
clip('stand-rest', rest(STAND, breathe(3.0, head=1.4, hands=0), sway(3.0, 7, lift=3), blink(1.7)), 3.0, 'stand', 'stand', loop=True, fps=10)


def patting(t):                                                         # one paw pats the other, twice
    v = bump(t, 1.35, 1.62) + bump(t, 1.62, 1.89)
    return dict(fr=(1.5 * v, 6.5 * v, 1.5 * v), hroll=2.5 * hold(t, 1.2, 2.3, 0.35))


clip('sit-rest', rest(SIT, breathe(4.0), sway(4.0, 5, lift=5), blink(2.7), patting), 4.0, 'sit', 'sit', loop=True, fps=10)

# --- from walking to sitting up, facing you: the face comes first, then it swings up over its near hind paw ----------------
LAG = dict(tail=0.06, tail_w=0.10)
clip('tail_swish', move(1.4, [(0, SIT), (0.28, dict(tail=(-16, 6, 24, 74), tail_w=(40, 58, 60, 52), look=(-3.0, 0.0), hyaw=-9.0)), (0.62, dict(tail=(-16, -4, 2, 30), tail_w=(50, 94, 118, 128), hyaw=-12.0)), (0.94, dict(tail=(-15, 2, 16, 66), tail_w=(44, 66, 76, 72), look=(0.0, 0.0), hyaw=-3.0)),
                             (1.4, SIT)], lag=dict(tail=0.04, tail_w=0.05), own=HANDS, over=blink(1.05)), 1.4, 'sit', 'sit')
for nm, way in (('sit-down-moving', speeds((0, SPEED), (0.30, 0), (0.8, 0))), ('sit-down', None)):      # out of a walk, and from standing
    clip(nm, move(0.8, [
        (0, STAND),
        (0.10, dict(yaw=87.0, hyaw=20.0, hip=(-2, 44, -39), chest=(0, 42, 34), head=(0, 88, 61), hpitch=2.0, belly=8.0)),
        (0.25, dict(yaw=68.0, hyaw=8.0, hip=(-2, 41, -36), hip_p=10.0, chest=(0, 51, 29), chest_p=22.0, head=(-2, 104, 48), chest_w=-12.0, hip_w=8.0, tail_w=(6, 14, 20, 20))),
        (0.40, dict(yaw=36.0, hyaw=1.0, hip=(0, 43, -23), hip_p=34.0, chest=(0, 68, 14), chest_p=50.0, head=(0, 124, 27), hpitch=3.0, belly=5.0, chest_w=-10.0, hip_w=8.0, tail_w=(14, 38, 50, 54), fl=(14, 56, 44), fr=(-14, 56, 44))),
        (0.54, dict(yaw=9.0, hyaw=0.0, hip=(0, 46, -9), hip_p=58.0, chest=(0, 80, 1), chest_p=76.0, head=(0, 143, 7), belly=1.0, chest_w=-3.0, hip_w=3.0, tail_w=(42, 64, 84, 90), tail=(-18, -6, 10, 62))),
        (0.64, but(SIT, chest=(0, 81, -1), head=(0, 147, 4), hpitch=8.0, fat=0.985, tail=(-14, 0, 14, 74))),
        (0.80, SIT)],
        dict(bl=[(0.06, 0.24, 9), (0.33, 0.61, [(0.47, (42, 15, 10), -8)])], br=[(0.28, 0.50, 13)], fr=[(0.18, 0.46, 10)], fl=[(0.28, 0.54, 10)]),
        lag=LAG, own=dict(fr=[(0.18, 9, 0.24)], fl=[(0.28, 9, 0.24)]), path=way), 0.8, 'stand', 'sit', path=way)

# --- up again: a glance at where it is going, then it pours down on to its paws ------------------------------------------------
for nm, way in (('stand-up-moving', speeds((0, 0), (0.45, 0), (0.75, SPEED))), ('stand-up', None)):      # into a walk, and to stand there
    clip(nm, move(0.75, [
        (0, SIT),
        (0.12, dict(hyaw=22.0, chest=(0, 75, -4), head=(2, 139, 2), hpitch=3.0, look=(3.0, 0.0))),
        (0.26, dict(yaw=26.0, hyaw=32.0, hip=(0, 46, -15), hip_p=44.0, chest=(0, 68, 18), chest_p=52.0, head=(2, 124, 30), look=(1.0, 0.0), belly=2.0, chest_w=9.0, hip_w=-6.0, tail_w=(30, 66, 78, 80))),
        (0.42, dict(yaw=58.0, hyaw=35.0, hip=(0, 45, -33), hip_p=12.0, chest=(0, 45, 33), chest_p=10.0, head=(0, 92, 56), hpitch=1.0, look=(0.0, 0.0), belly=6.0, chest_w=9.0, hip_w=-8.0, tail=(-26, -4, 14, 60),
                    tail_w=(16, 34, 44, 48))),
        (0.56, dict(yaw=82.0, hip=(0, 52, -41), hip_p=-4.0, chest=(0, 42, 35), chest_p=2.0, head=(0, 87, 62), hpitch=3.0, belly=8.0, chest_w=2.0, hip_w=-4.0, tail=(-32, -12, 18, 62), tail_w=(6, 12, 18, 22))),
        (0.75, STAND)],
        dict(fr=[(0.16, 0.40, 8)], fl=[(0.22, 0.46, [(0.32, (27, 34, 66), -14)])], bl=[(0.14, 0.32, 13), (0.42, 0.64, 9)], br=[(0.33, 0.52, 13)]),
        lag=LAG, own=dict(fr=[(-1, 0.30, 0.14)], fl=[(-1, 0.24, 0.10)]), path=way), 0.75, 'sit', 'stand', path=way)

# --- turning round: the head goes first, it comes up after it and pours down again the other way. (Turned flat on the floor, legs out to the sides, it was a walrus) ----
PAWS = dict(fl=(13, 58, 46), fr=(-13, 58, 46))                            # together on its chest
for nm, way in (('turn-moving', speeds((0, SPEED), (0.24, 0), (0.82, 0), (1.1, -SPEED))), ('turn', None)):
    clip(nm, move(1.1, [
        (0, STAND),
        (0.13, dict(yaw=87.0, hyaw=10.0, chest_w=-12.0, hip_w=6.0, hip=(-2, 44, -39), chest=(-1, 46, 31), head=(-5, 93, 56), look=(-3.0, 0.0), hpitch=3.0, belly=7.0)),
        (0.30, dict(yaw=62.0, hyaw=-10.0, hip=(0, 44, -30), hip_p=18.0, hip_w=12.0, chest=(-3, 64, 23), chest_p=34.0, chest_w=-20.0, head=(-9, 116, 41), hpitch=2.0, belly=5.0, fat=0.97, tail=(-24, -8, 14, 52), tail_w=(8, 20, 32, 40), **PAWS)),
        (0.48, dict(yaw=16.0, hyaw=-26.0, hip=(0, 46, -16), hip_p=44.0, hip_w=13.0, chest=(-3, 80, 12), chest_p=62.0, chest_w=-20.0, head=(-8, 140, 22), hpitch=4.0, look=(-2.0, 0.0), belly=2.0, fat=0.95, tail=(-20, -6, 10, 50), tail_w=(18, 44, 66, 80), **PAWS)),
        (0.66, dict(yaw=-36.0, hyaw=-34.0, hip=(0, 44, -25), hip_p=26.0, hip_w=9.0, chest=(-2, 67, 22), chest_p=42.0, chest_w=-13.0, head=(-5, 119, 39), hpitch=2.0, look=(0.0, 0.0), belly=4.0, fat=0.97, tail=(-24, -8, 12, 48), tail_w=(14, 38, 60, 76), **PAWS)),
        (0.83, but(BACK, yaw=-74.0, hyaw=-36.0, chest_w=-6.0, hip_w=5.0, hip=(0, 50, -41), chest=(0, 41, 35), head=(0, 86, 62), hpitch=3.0, belly=8.0, tail_w=(8, 20, 34, 46))),
        (0.98, but(BACK, tail_w=(-3, -9, -18, -28))),
        (1.1, BACK)],
        dict(fr=[(0.07, 0.80, 10)], fl=[(0.13, 0.88, 10)], bl=[(0.14, 0.32, 11), (0.46, 0.64, 11)], br=[(0.30, 0.48, 11), (0.64, 0.82, 11)]),
        lag=dict(tail_w=0.05), over=blink(0.44, d=0.15), own=dict(fr=[(0.07, 0.62, 0.14)], fl=[(0.13, 0.68, 0.14)]), path=way), 1.1, 'stand', 'back', path=way)

# --- down to sleep and up again ---------------------------------------------------------------------------------------------------
NAP = but(SIT, yaw=62.0, hip=(-3, 33, -36), hip_p=-6.0, hip_w=-14.0, chest=(-8, 30, 30), chest_p=-6.0, chest_w=-16.0, belly=5.0, fat=1.0, head=(-13, 52, 60), hyaw=26.0, hpitch=-8.0, hroll=9.0,
          fl=(2, 0, 66), fr=(-17, 0, 60), bl=(27, 0, -16), br=(-29, 0, -14), bl_w=10.0, br_w=16.0, tail=(-20, -8, 0, 22), tail_w=(34, 48, 60, 78), lid_l=1.0, lid_r=1.0, ear_l=8.0, ear_r=8.0)
POSES['nap'] = NAP


def dreaming(t):                                                        # its nose and the near paw twitch, once
    v = bump(t, 2.0, 2.2) + bump(t, 2.25, 2.45)
    return dict(hpitch=2.0 * v, fr_p=-9.0 * v, ear_r=-7.0 * v)


def asleep(t):
    b = breathe(3.4, head=3.4, hands=0)(t)
    v = b['breath']
    return dict(breath=2.4 * v, chest=(0, 3.0 * v, 0), hip=(0, 3.8 * v, 0), belly=3.4 * v, head=b['head'], tail_w=(0, 0, 0, 16 * bump(t, 2.5, 2.9)))


clip('nap', rest(NAP, asleep, dreaming, sway(3.4, 1.5, lift=2)), 3.4, 'nap', 'nap', loop=True, fps=10)
clip('settle', move(1.6, [
    (0, SIT),
    (0.24, dict(chest=(0, 71, 3), chest_p=68.0, head=(0, 131, 12), hpitch=-5.0, lid_l=0.5, lid_r=0.5, brow=0.0)),
    (0.56, dict(yaw=32.0, hyaw=16.0, hip=(0, 43, -18), hip_p=36.0, chest=(0, 56, 24), chest_p=34.0, head=(0, 105, 40), hpitch=0.0, lid_l=0.25, lid_r=0.25, belly=3.0, tail_w=(34, 78, 100, 110),
                fl=(14, 0, 60), fr=(-18, 0, 56), bl=(27, 0, 6), br=(-27, 0, 6))),
    (0.82, dict(yaw=46.0, hyaw=22.0, hip=(-1, 40, -28), hip_p=8.0, chest=(-3, 38, 30), chest_p=4.0, head=(-5, 78, 56), hpitch=0.0, lid_l=0.45, lid_r=0.45, hip_w=-6.0, chest_w=-8.0, tail=(-26, -2, 4, 24),
                tail_w=(34, 64, 84, 98))),
    (1.05, but(NAP, yaw=56.0, hip=(-2, 32, -34), chest=(-6, 29, 31), head=(-10, 59, 60), hpitch=-3.0, hroll=2.0, fat=1.09, lid_l=0.6, lid_r=0.6, brow=0.0, tail_w=(34, 54, 70, 88), ear_l=0.0, ear_r=0.0)),
    (1.22, but(NAP, head=(-13, 50, 60), hroll=4.0, lid_l=0.75, lid_r=0.75, brow=0.0, fat=1.06, ear_l=2.0, ear_r=2.0)),
    (1.42, but(NAP, ear_l=6.0, ear_r=6.0)),
    (1.6, NAP)],
    dict(fr=[(0.22, 0.50, 5), (0.80, 1.0, 4)], fl=[(0.30, 0.58, 5), (0.88, 1.08, 4)], br=[(0.44, 0.66, 11), (0.90, 1.12, 8)], bl=[(0.52, 0.74, 11), (0.98, 1.20, 8)]),
    lag=dict(tail=0.08, tail_w=0.14), own=dict(fr=[(-1, 0.36, 0.14)], fl=[(-1, 0.44, 0.14)])), 1.6, 'sit', 'nap')
clip('wake', move(1.3, [
    (0, NAP),
    (0.18, dict(lid_l=1.0, lid_r=0.45, brow=0.0, ear_l=-3.0, ear_r=-3.0, head=(-12, 58, 61), hpitch=-2.0)),
    (0.42, dict(lid_l=0.2, lid_r=0.15, brow=0.0, head=(-8, 70, 59), hyaw=8.0, hroll=2.0, hpitch=4.0, ear_l=0.0, ear_r=0.0, fr=(-17, 7, 60))),
    (0.68, dict(yaw=42.0, hyaw=2.0, hip=(-1, 38, -26), hip_p=20.0, hip_w=-4.0, chest=(-2, 58, 24), chest_p=36.0, chest_w=-6.0, belly=3.0, fat=1.02, head=(-3, 107, 40), hroll=0.0, lid_l=0.0, lid_r=0.0,
                tail_w=(42, 64, 80, 94), tail=(-22, -4, 5, 30), fl=(15, 0, 58), fr=(-18, 0, 54), bl=(27, 0, 6), br=(-27, 0, 6))),
    (0.94, dict(yaw=8.0, hyaw=0.0, hip=(0, 43, -9), hip_p=56.0, hip_w=0.0, chest=(0, 76, 2), chest_p=74.0, chest_w=0.0, belly=1.0, fat=1.0, head=(0, 141, 8), hpitch=5.0, tail_w=(48, 76, 96, 102), tail=(-17, -3, 7, 50))),
    (1.08, but(SIT, chest=(0, 81, -1), head=(0, 147, 4), hpitch=9.0)),
    (1.3, SIT)],
    dict(fr=[(0.34, 0.52, 4), (0.62, 0.94, 6)], fl=[(0.44, 0.62, 4), (0.70, 1.02, 6)], br=[(0.46, 0.68, 11), (0.80, 1.0, 9)], bl=[(0.52, 0.74, 11), (0.86, 1.08, 9)]),
    lag=dict(tail_w=0.12), over=blink(0.30, 1.16, d=0.18), own=dict(fr=[(0.62, 9, 0.32)], fl=[(0.70, 9, 0.32)])), 1.3, 'nap', 'sit')

# --- lying down to rest, awake: its chin comes up to see who is there ---------------------------------------------------------------
LOAF = but(NAP, hip=(-3, 35, -36), chest=(-6, 38, 31), chest_p=8.0, chest_w=-12.0, fat=1.0, head=(-9, 81, 58), hyaw=6.0, hpitch=6.0, hroll=0.0, lid_l=0.0, lid_r=0.0, ear_l=0.0, ear_r=0.0, tail=(-20, -6, 4, 30))
POSES['loaf'] = LOAF


def idly(t):                                                            # a look to one side, and the tip of its tail
    v = hold(t, 1.9, 3.3, 0.3)
    return dict(hyaw=-13.0 * v, look=(-2.5 * v, 0.0), hroll=-2.0 * v, tail_w=(0, 0, 4 * wave(t, 2.0, 3.0, 1), 14 * wave(t, 2.0, 3.0, 1)))


clip('loaf-rest', rest(LOAF, breathe(4.0, head=1.6, hands=0), idly, blink(0.9, 1.86, 3.3)), 4.0, 'loaf', 'loaf', loop=True, fps=10)
clip('lie-down', move(1.35, [
    (0, SIT),
    (0.20, dict(chest=(0, 73, 3), chest_p=68.0, head=(0, 133, 12), hpitch=-3.0, look=(3.0, -2.0))),
    (0.52, dict(yaw=32.0, hyaw=14.0, hip=(0, 43, -18), hip_p=36.0, chest=(0, 58, 24), chest_p=34.0, head=(0, 109, 40), hpitch=2.0, look=(0.0, 0.0), belly=3.0, tail_w=(34, 78, 100, 110), fl=(14, 0, 60), fr=(-18, 0, 56),
                bl=(27, 0, 6), br=(-27, 0, 6))),
    (0.78, dict(yaw=46.0, hyaw=14.0, hip=(-1, 40, -28), hip_p=8.0, chest=(-3, 42, 30), chest_p=12.0, head=(-4, 86, 55), hpitch=5.0, hip_w=-6.0, chest_w=-8.0, tail=(-26, -2, 4, 24), tail_w=(34, 64, 84, 98))),
    (1.00, but(LOAF, yaw=58.0, hip=(-2, 32, -35), chest=(-5, 33, 32), head=(-8, 74, 59), hyaw=9.0, hpitch=3.0, fat=1.07, tail_w=(34, 54, 70, 88))),
    (1.18, but(LOAF, head=(-9, 83, 58), chest=(-6, 39, 31))), (1.35, LOAF)],
    dict(fr=[(0.22, 0.50, 5), (0.76, 0.96, 4)], fl=[(0.30, 0.58, 5), (0.84, 1.04, 4)], br=[(0.42, 0.64, 11), (0.84, 1.04, 8)], bl=[(0.50, 0.72, 11), (0.90, 1.12, 8)]),
    lag=dict(tail=0.08, tail_w=0.14), over=blink(0.62, d=0.16), own=dict(fr=[(-1, 0.36, 0.14)], fl=[(-1, 0.44, 0.14)])), 1.35, 'sit', 'loaf')
clip('fall-asleep', move(2.2, [
    (0, LOAF), (0.35, dict(lid_l=0.45, lid_r=0.45)), (0.85, dict(head=(-11, 62, 60), hpitch=-4.0, hroll=4.0, hyaw=14.0, chest=(-7, 33, 31), lid_l=0.85, lid_r=0.85)),
    (1.00, dict(head=(-9, 70, 59), hpitch=1.0, hroll=1.0, hyaw=10.0, lid_l=0.3, lid_r=0.3, ear_l=-4.0, ear_r=-4.0)), (1.25, dict(lid_l=0.5, lid_r=0.5, ear_l=0.0, ear_r=0.0)),
    (1.78, but(NAP, head=(-13, 50, 60), hroll=8.0, fat=1.07)), (2.2, NAP)], lag=dict(tail=0.10, tail_w=0.14)), 2.2, 'loaf', 'nap')
clip('loaf-up', move(1.0, [
    (0, LOAF),
    (0.12, dict(hip=(-3, 33, -35), chest=(-6, 34, 30), head=(-8, 76, 56), hpitch=2.0, look=(2.0, 1.0))),
    (0.38, dict(yaw=42.0, hyaw=2.0, hip=(-1, 38, -26), hip_p=20.0, hip_w=-4.0, chest=(-2, 58, 24), chest_p=36.0, chest_w=-6.0, belly=3.0, head=(-3, 107, 40), look=(0.0, 0.0), tail_w=(44, 62, 79, 94), tail=(-20, -8, 3, 28),
                fl=(15, 0, 58), fr=(-18, 0, 54), bl=(27, 0, 6), br=(-27, 0, 6))),
    (0.64, dict(yaw=8.0, hyaw=0.0, hip=(0, 43, -9), hip_p=56.0, hip_w=0.0, chest=(0, 76, 2), chest_p=74.0, chest_w=0.0, belly=1.0, fat=1.0, head=(0, 141, 8), hpitch=5.0, tail_w=(48, 76, 96, 102), tail=(-17, -3, 7, 50))),
    (0.78, but(SIT, chest=(0, 81, -1), head=(0, 147, 4), hpitch=9.0)), (1.0, SIT)],
    dict(fr=[(0.06, 0.24, 4), (0.34, 0.66, 6)], fl=[(0.14, 0.32, 4), (0.40, 0.72, 6)], br=[(0.16, 0.38, 11), (0.50, 0.70, 9)], bl=[(0.22, 0.44, 11), (0.56, 0.78, 9)]),
    lag=dict(tail_w=0.12), over=blink(0.30, d=0.15), own=dict(fr=[(0.34, 9, 0.32)], fl=[(0.40, 9, 0.32)])), 1.0, 'loaf', 'sit')

# From all fours it lies down where it is, and gets up again, without sitting up on the way.
clip('flop', move(1.05, [
    (0, STAND), (0.12, dict(head=(0, 92, 58), hpitch=6.0, chest=(1, 45, 33), look=(2.0, -2.0))),
    (0.40, dict(yaw=80.0, hyaw=24.0, hpitch=1.0, chest=(-2, 35, 34), chest_p=2.0, chest_w=-8.0, head=(-4, 76, 61), look=(0.0, 0.0), hip=(1, 44, -41), hip_w=0.0, tail=(-32, -12, 17, 50), tail_w=(12, 20, 18, 8),
                fl=(8, 0, 66), fr=(-17, 0, 58))),
    (0.68, but(LOAF, yaw=67.0, hyaw=10.0, hpitch=2.0, hip=(-2, 31, -36), chest=(-5, 33, 32), head=(-8, 73, 60), fat=1.07, tail=(-25, -8, 8, 36), tail_w=(28, 40, 46, 54))),
    (0.86, but(LOAF, head=(-9, 83, 58), chest=(-6, 39, 31), hpitch=8.0)), (1.05, LOAF)],
    dict(fr=[(0.10, 0.30, 6)], fl=[(0.24, 0.42, 5)], br=[(0.38, 0.56, 7)], bl=[(0.48, 0.68, 8)]),
    lag=dict(tail=0.06, tail_w=0.10), over=blink(0.52, d=0.16)), 1.05, 'stand', 'loaf')
clip('get-up', move(0.9, [
    (0, LOAF), (0.12, dict(hip=(-3, 33, -36), chest=(-6, 34, 32), head=(-9, 75, 60), hpitch=3.0, look=(2.0, 1.0))),
    (0.36, dict(yaw=74.0, hyaw=16.0, hpitch=8.0, chest=(-2, 45, 32), chest_p=9.0, head=(-4, 94, 58), look=(0.0, 0.0), hip=(0, 37, -38), hip_w=-2.0, tail=(-25, -8, 10, 40), tail_w=(22, 32, 36, 40))),
    (0.62, but(STAND, yaw=87.0, chest=(1, 45, 33), head=(0, 93, 59), hip=(2, 47, -42), tail_w=(8, 14, 10, -4))), (0.9, STAND)],
    dict(fr=[(0.12, 0.30, 7)], fl=[(0.24, 0.42, 6)], bl=[(0.30, 0.50, 9)], br=[(0.42, 0.62, 9)]),
    lag=dict(tail=0.05, tail_w=0.09), over=blink(0.22, d=0.15)), 0.9, 'loaf', 'stand')

# --- the lope: a wave from chest to rump. Some paw is always down, and it would read with the legs rubbed out --------------------
LOPE_T, LOPE = 0.6, 144.0
LOPE_SPEED = LOPE / LOPE_T
LOPE_DOWN = dict(br=(0.96, 1.50, -14), bl=(0.04, 0.56, -6), fl=(0.48, 0.98, 84), fr=(0.56, 1.06, 88))
_lope = round_keys({
    0.00: dict(hip=(0, 60, -33), hip_p=-20.0, chest=(0, 42, 33), chest_p=2.0, belly=36.0, fat=0.916, head=(0, 85, 62), hpitch=2.0, tail=(-34, -20, 8, 50)),
    0.17: dict(hip=(0, 43, -40), hip_p=0.0, chest=(0, 54, 35), chest_p=12.0, belly=23.0, fat=0.972, head=(0, 97, 66), hpitch=9.0, tail=(-24, -24, -4, 30)),
    0.33: dict(hip=(0, 48, -48), hip_p=8.0, chest=(0, 60, 44), chest_p=14.0, belly=2.0, fat=0.967, head=(0, 107, 75), hpitch=13.0, tail=(-10, -14, -10, 14)),
    0.50: dict(hip=(0, 54, -52), hip_p=4.0, chest=(0, 49, 48), chest_p=2.0, belly=-7.0, fat=0.946, head=(0, 97, 81), hpitch=6.0, tail=(-8, -4, 0, 12)),
    0.67: dict(hip=(0, 60, -47), hip_p=-10.0, chest=(0, 38, 44), chest_p=-8.0, belly=6.0, fat=0.964, head=(0, 81, 74), hpitch=-4.0, tail=(-22, -4, 14, 34)),
    0.83: dict(hip=(0, 67, -40), hip_p=-24.0, chest=(0, 37, 38), chest_p=-6.0, belly=27.0, fat=0.957, head=(0, 81, 69), hpitch=-3.0, tail=(-38, -10, 20, 56))})


def lope(t, yaw=90.0, hyaw=34.0):
    u = t / LOPE_T
    p = but(_STAND, yaw=yaw, hyaw=hyaw, **_lope(u), **bound_feet(u % 1.0, LOPE_DOWN, LOPE, dict(f=14, b=20), dict(f=15, b=20)))
    p['tail_w'] = tuple(a * sin(u - d) for a, d in ((2, 0.1), (5, 0.2), (8, 0.32), (11, 0.45)))
    p['ear_l'] = p['ear_r'] = 6 + 6 * cos(u - 0.6)
    return p


for nm, yw, hy in (('lope', 90, 34), ('lope-threequarter', 45, 26)):
    clip(nm, lambda t, yw=yw, hy=hy: lope(t, float(yw), float(hy)), LOPE_T, loop=True, path=going(LOPE_SPEED, yw))

# --- the belly roll: over it goes, and floats there as if the desk were water ----------------------------------------------------------
def held(p, out=0.0, **k):
    """The hands on the chest, wherever the chest has got to. out: 1 with the upper arm flung wide, as it is while it
    goes over."""
    q, L = {**p, **k}, rot(0, 0, k.get('lean', p['lean']))
    for n, sd in (('fl', 1), ('fr', -1)):
        q[n] = tuple(float(v) for v in v3(q['chest']) + L @ (v3(-62, 16, 14) * out + v3(-13, -14, 42) * (1 - out) if sd < 0 else v3(13, -14, 42)))
    return q


def aside(p):
    """The same lying-down pose, written with its length along Z in place of X: from here it can roll about its own length."""
    q = {**p, 'yaw': 90.0, 'hip_p': p['hip_p'] - 90, 'chest_p': p['chest_p'] - 90, 'tail_w': tuple(v - 90 for v in p['tail_w'])}
    for n in ('hip', 'chest', 'head', 'fl', 'fr', 'bl', 'br'):
        x, y, z = p[n]
        q[n] = (-z, y, x)
    for n, sd in (('bl', 1), ('br', -1), ('fl', 1), ('fr', -1)):
        q[n + '_w'] = p[n + '_w'] - sd * 90
    return q


def then(cut, f, g):
    return lambda t: f(t) if t < cut - 1e-9 else g(t - cut)


TIPPED = held(SIT, 1.0, lean=46.0, hip=(-8, 46, -2), hip_p=76.0, chest=(24, 68, 0), chest_p=84.0, head=(70, 112, 8), hroll=38.0, hpitch=8.0, br=(-38, 24, 34), br_p=30.0, tail=(-10, 0, 10, 40), tail_w=(60, 82, 92, 96), happy=1.0,
              lid_l=1.0, lid_r=1.0)
LEVEL = held(SIT, 1.0, lean=90.0, hip=(-40, 36, 0), hip_p=90.0, chest=(52, 34, 0), chest_p=90.0, head=(98, 50, 10), hroll=58.0, hpitch=8.0, fat=1.03, bl=(-46, 14, 44), br=(-56, 58, 40), bl_p=20.0, br_p=40.0,
             tail=(-8, -2, 6, 24), tail_w=(84, 88, 90, 90), happy=1.0, lid_l=1.0, lid_r=1.0)
FLOAT = but(aside(LEVEL), lean=162.0, hip=(0, 35, -40), chest=(0, 36, 52), head=(-6, 62, 93), hyaw=12.0, hpitch=14.0, hroll=26.0, fat=1.0, belly=0.0, fl=(4, 74, 30), fr=(-21, 70, 44),
            bl=(18, 86, -68), br=(-24, 70, -46), bl_p=74.0, br_p=74.0, bl_w=10.0, br_w=10.0, tail=(-24, -4, 32, 70), tail_w=(0, 0, 0, 0))
FLOAT['fl_w'] = FLOAT['fr_w'] = 0.0
POSES['float'] = FLOAT
_in1 = keyed([(0, SIT), (0.13, held(SIT, lean=-8.0, hip=(1, 45, -6), chest=(-7, 75, 0), head=(-12, 137, 6), hroll=-9.0, happy=1.0, tail=(-15, 0, 14, 72))), (0.30, TIPPED), (0.43, LEVEL)], hard=('happy',))
_in2 = keyed([(0, aside(LEVEL)), (0.10, but(aside(LEVEL), lean=124.0, fat=1.05, head=(-10, 47, 96), hroll=50.0, fl=(-31, 49, 46), fr=(-45, 72, 46), bl=(-38, 48, -68), br=(-40, 80, -62), bl_w=-30.0, br_w=60.0, bl_p=50.0, br_p=60.0)),
              (0.24, but(FLOAT, lean=172.0, head=(-7, 60, 94), hroll=32.0, fl=(6, 75, 30), fr=(-19, 71, 44))), (0.37, FLOAT)], hard=('happy',))
clip('belly_roll-in', then(0.43, _in1, _in2), 0.8, 'sit', 'float')


def wriggle(t):
    """Three good rocks on its back, the middle one biggest, its feet kicking and its paws patting its chest; then it just floats."""
    big = lambda t: math.sin(TAU * t / 0.75) * math.sin(math.pi * t / 2.25) ** 0.7 if 0 < t < 2.25 else 0.0
    r, r1, r2 = big(t), big(t - 0.08), big(t - 0.16)
    k = hold(t, 0.1, 2.2, 0.25)
    kick = lambda d: math.sin(TAU * t / 0.375 + d) * k
    pat = bump(t, 0.95, 1.13) + bump(t, 1.13, 1.31)
    d = dict(lean=25.0 * r, hip=(-8 * r, 1.5 * k + 2.0 * abs(r), 0), chest=(-6 * r1, 1.0 * k + 2.0 * abs(r1), 0), head=(6 * r1, 1.5 * k + 3.0 * abs(r1), 0), hroll=-15.0 * r1, hip_w=5.0 * r, chest_w=-5.0 * r1,
             tail_w=(8 * r, 17 * r1, 28 * r2, 40 * big(t - 0.24)), tail=(0, 3 * k, 6 * k + 5 * r1, 12 * k + 8 * r2), breath=0.6 * bump(t, 2.2, 2.6))
    c, s = math.cos(math.radians(25.0 * r)), math.sin(math.radians(25.0 * r))
    for n in ('fl', 'fr', 'bl', 'br'):                                   # its paws go over with it
        x, y = FLOAT[n][0], FLOAT[n][1] - 35
        d[n] = (x * c - y * s - x - 4 * r, x * s + y * c - y + (6 * pat if n == 'fl' else -3 * pat if n == 'fr' else 6 * 1.4 * kick(0 if n == 'bl' else math.pi)), 0)
    d['bl_p'], d['br_p'] = 20 * kick(-0.8), 20 * kick(math.pi - 0.8)
    return d


clip('belly_roll', rest(FLOAT, wriggle), 2.6, 'float', 'float', loop=True)
_out1 = keyed([(0, FLOAT), (0.12, but(FLOAT, lean=174.0, bl=(20, 88, -40), br=(-24, 86, -20), hip=(0, 38, -36), head=(-6, 57, 94), hroll=34.0, bl_p=95.0, br_p=95.0, tail=(-8, 10, 50, 84), happy=1.0, lid_l=0.3, lid_r=0.3)),
               (0.24, but(aside(LEVEL), lean=128.0, bl=(-35, 53, -70), br=(-42, 80, -66), fl=(-30, 52, 46), fr=(-45, 73, 46), bl_w=-30.0, br_w=60.0, happy=1.0, lid_l=0.0, lid_r=0.0)),
               (0.34, but(aside(LEVEL), happy=0.0, lid_l=0.0, lid_r=0.0))], hard=('happy',))
_out2 = keyed([(0, but(LEVEL, happy=0.0, lid_l=0.0, lid_r=0.0)), (0.13, but(TIPPED, bl=(28, 0, 30), br=(-42, 14, 34), happy=0.0, lid_l=0.0, lid_r=0.0, hroll=26.0, tail_w=(64, 84, 92, 96))),
               (0.27, held(SIT, lean=-5.0, chest=(-4, 81, 0), head=(-8, 147, 5), hroll=-7.0)), (0.36, held(SIT, lean=2.0, chest=(1, 75, 0), head=(2, 139, 7), hroll=2.0)), (0.46, SIT)])
clip('belly_roll-out', then(0.34, _out1, _out2), 0.8, 'float', 'sit')

# --- "what was that?": up like a periscope on its hind legs and its tail; one way, the other, then you ---------------------------------
TALL = held(SIT, hip=(0, 62, -8), hip_p=82.0, chest=(0, 122, 3), chest_p=88.0, belly=1.0, fat=0.90, head=(0, 180, 9), hpitch=6.0, wide=1.06, bl=(24, 0, 12), br=(-24, 0, 12), tail=(-34, -10, 0, 20), tail_w=(30, 48, 60, 66))
LIMP = dict(fl=(12, 100, 36), fr=(-12, 100, 36))
TALL.update(LIMP)
POSES['tall'] = TALL


def turned(yaw, y=180, **k):
    v = yaw / 34
    return dict(hyaw=float(yaw), look=(2.5 * v, 0.0), head=(5.0 * v, y, 9), chest_w=15.0 * v, chest=(4.0 * v, 122, 3), hip=(3.0 * v, 62, -8), hroll=2.0 * v, tail_w=(30 - 6 * v, 48 - 9 * v, 60 - 12 * v, 66 - 14 * v), **k)


clip('stand_tall', move(3.66, [
    (0, SIT), (0.07, dict(look=(4.0, 0.0), wide=1.08)), (0.16, dict(hyaw=22.0, head=(1, 142, 6))),
    (0.28, dict(chest=(0, 70, 2), hip=(0, 43, -8), head=(1, 131, 9), hpitch=2.0, tail=(-24, -8, 0, 30), tail_w=(36, 60, 74, 80), fat=1.03)),
    (0.42, dict(chest=(0, 104, 3), hip=(0, 55, -8), head=(1, 163, 7), fl=(13, 74, 42), fr=(-13, 74, 42), fat=0.95)),
    (0.54, but(TALL, chest=(0, 127, 2), hip=(0, 64, -8), hyaw=28.0, head=(3, 187, 7), fat=0.88, look=(2.0, 0.0))), (0.70, but(TALL, **turned(33))), (1.20, {}),
    (1.27, dict(look=(-5.0, 0.0))), (1.41, dict(hyaw=0.0, head=(0, 174, 11), hpitch=0.0)), (1.58, dict(turned(-34), hpitch=6.0)), (1.72, {}), (2.00, dict(hip=(-3, 65, -8), chest=(-4, 126, 3), head=(-5, 186, 8), hpitch=13.0)), (2.18, {}), (2.44, dict(turned(-34), hpitch=6.0)),
    (2.51, dict(look=(2.0, 0.0))), (2.72, but(TALL, **turned(0))), (2.82, {}), (2.96, dict(hroll=8.0, head=(3, 179, 9))), (3.12, {}),
    (3.32, but(SIT, chest=(0, 70, 2), hip=(0, 43, -7), head=(0, 130, 10), hpitch=0.0, fat=1.05, fl=(15, 68, 44), fr=(-15, 68, 44))), (3.48, but(SIT, chest=(0, 79, 0), head=(0, 144, 5))), (3.66, SIT)],
    None, lag=dict(tail=0.08, tail_w=0.10), own=HANDS,
    over=both(lambda t: dict(hpitch=2.2 * (bump(t, 0.86, 0.94) + bump(t, 0.98, 1.06))), blink(2.80, 3.36, d=0.16))), 3.66, 'sit', 'sit')

# --- washing its face: the head pushes into the paws, and they go round together ---------------------------------------------------------------
RUB = but(SIT, chest=(0, 73, 5), head=(0, 133, 16), hpitch=-7.0, lid_l=1.0, lid_r=1.0, happy=1.0, fl=(15, 103, 70), fr=(-15, 103, 70))


def rubbing(t):
    k = hold(t, 0.36, 1.36, 0.12)
    a = TAU * 3.33 * (t - 0.36)
    x, y = 6.5 * k * math.cos(a), 6.5 * k * math.sin(a)
    q = hold(t, 2.86, 3.42, 0.10)
    b = math.sin(TAU * 3.33 * (t - 2.86)) * q
    return dict(fl=(x, y + 7 * b, 0), fr=(x, y - 7 * b, 0), head=(-0.35 * x, -0.35 * y, 0), hroll=-0.5 * x)


def cheek(s, up):
    """One paw behind the ear, or drawn down to the nose; the head leans into it."""
    a, b = ((43, 146, 62), (32, 122, 62)) if up else ((22, 104, 72), (15, 78, 48))
    b = (13, 74, 46)
    n, m = ('fl', 'fr') if s > 0 else ('fr', 'fl')
    return dict(RUB, hroll=(17.0 if up else 11.0) * s, head=((3 if up else 1) * s, 136 if up else 132, 14), hpitch=-3.0 if up else -9.0, **{n: (s * a[0], *a[1:]), m: (-s * b[0], *b[1:])},
                **{'ear_l' if s > 0 else 'ear_r': 22.0 if up else 4.0})


clip('groom', move(4.3, [
    (0, SIT), (0.12, dict(look=(0.0, -4.0), happy=1.0)), (0.36, RUB), (1.36, {}),
    (1.56, cheek(1, True)), (1.76, cheek(1, False)), (1.94, cheek(1, True)), (2.14, cheek(1, False)),
    (2.34, cheek(-1, True)), (2.52, cheek(-1, False)), (2.68, cheek(-1, True)), (2.82, cheek(-1, False)),
    (2.98, but(SIT, chest=(0, 78, -1), head=(0, 145, 2), hpitch=15.0, lid_l=1.0, lid_r=1.0, happy=1.0, fl=(13, 66, 45), fr=(-13, 66, 45))), (3.38, {}), (3.98, but(SIT, hpitch=3.0, happy=1.0, lid_l=1.0, lid_r=1.0)), (4.3, SIT)],
    lag=dict(tail=0.08), own=HANDS, over=both(rubbing, lambda t: dict(hyaw=12 * wave(t, 3.32, 4.06, 2)))), 4.3, 'sit', 'sit')      # a shake at the end, slow enough to read as one

# --- the belly slide: a run at it, flop, a long glide with its eyes shut, and up ----------------------------------------------------------------
GATHER = but(lope(0), hip=(0, 56, -33), belly=14.0)                        # its back not so high as in the run: scraps of its bib showed over its legs
POSES['gather'] = GATHER
SLIDE = but(_STAND, hip=(0, 32, -62), hip_p=-2.0, chest=(0, 32, 52), chest_p=6.0, belly=0.0, fat=1.03, head=(0, 60, 86), hyaw=32.0, hpitch=8.0, fl=(31, 13, 8), fr=(-31, 13, 8), fl_p=-78.0, fr_p=-78.0, fl_w=20.0, fr_w=20.0,
            bl=(20, 15, -112), br=(-20, 15, -112), bl_p=-160.0, br_p=-160.0, tail=(4, 10, 16, 34), tail_w=(0, 0, 0, 0), happy=1.0, lid_l=1.0, lid_r=1.0, ear_l=14.0, ear_r=14.0)
POSES['slide'] = SLIDE


def paddling(t):
    a = t / 0.8
    wave = lambda d, h: h * (cos(d) - cos(2 * a - d)) / 2                  # up and down, along it from the chest to the tail's tip, nothing at both ends
    return dict(tail_w=(4 * sin(a), 9 * sin(a - 0.12) + 9 * sin(0.12), 15 * sin(a - 0.24) + 15 * sin(0.24), 20 * sin(a - 0.35) + 20 * sin(0.35)), hroll=4.0 * sin(a), lean=4.5 * sin(a), hip_w=5.0 * sin(a), chest_w=-4.0 * sin(a), hpitch=3.0 * sin(a) ** 2, belly=wave(0.12, 9.0),
                hip=(0, wave(0.26, 8.0), 0), chest=(0, wave(0.0, 5.0), 0), tail=(wave(0.34, 10.0), wave(0.46, 16.0), wave(0.60, 24.0), wave(0.74, 34.0)),
                bl=(0, 8 * max(0.0, sin(a)), 0), br=(0, 8 * max(0.0, -sin(a)), 0), head=(0, 1.2 * sin(2 * a), 0))


FAST = speeds((0, LOPE_SPEED), (0.10, 330), (0.20, 330), (0.45, 270))      # a push, and off it glides, slower and slower


def pushing(p, t):
    """The last hind foot down stays where it is on the desk until it has pushed off."""
    return {**p, 'br': (GATHER['br'][0], 0.0, GATHER['br'][2] - FAST(t)[0]), 'br_p': 0.0} if t < 0.075 else p


_dive = keyed([(0, GATHER), (0.08, but(GATHER, happy=1.0, hip=(0, 50, -48), hip_p=14.0, chest=(0, 66, 46), chest_p=18.0, belly=4.0, head=(0, 108, 76), hpitch=12.0, fl=(18, 22, 62), fr=(-18, 20, 72), fl_p=10.0, fr_p=10.0,
                                                     bl=(24, 0, -16), br=(-20, 0, -30.2), bl_p=-20.0, br_p=-12.5, tail=(-20, -10, 0, 20), fat=0.96)),
                        (0.18, but(SLIDE, hip=(0, 46, -62), hip_p=4.0, chest=(0, 46, 54), chest_p=2.0, head=(0, 78, 88), hpitch=6.0, fl=(25, 27, 90), fr=(-25, 27, 90), fl_p=-10.0, fr_p=-20.0, bl=(22, 14, -96), bl_p=-90.0, br_p=-90.0,
                                   br=(-22, 14, -98), fat=0.97, lid_l=0.2, lid_r=0.2, tail=(-6, 6, 20, 40))),
                        (0.27, but(SLIDE, hip=(0, 38, -62), hip_p=-6.0, chest=(0, 29, 53), head=(0, 53, 88), hpitch=0.0, fat=1.08, fl=(33, 16, 34), fr=(-33, 16, 34), fl_p=-60.0, fr_p=-60.0, bl=(20, 34, -114), br=(-20, 30, -114),
                                   tail=(12, 26, 40, 60))),
                        (0.36, but(SLIDE, head=(0, 63, 86), hip=(0, 31, -62), chest=(0, 33, 52), hpitch=10.0, tail=(9, 19, 29, 48))), (0.45, SLIDE)], hard=('happy',))
def swum(p, much=1.0):
    """Down on its belly, a front paw goes round the chest, not under it: wide at the shoulder, and lying flat until it is past it."""
    low = much * float(np.clip((56 - p['chest'][1]) / 14, 0, 1))
    q = dict(p)
    for f, sd in (('fl', 1), ('fr', -1)):
        x, y, z = p[f]
        k = low * float(np.clip((z - 8) / 22, 0, 1) * np.clip((92 - z) / 22, 0, 1))
        q[f] = (x + sd * 15 * k, y * (1 - 0.35 * k), z)
        q[f + '_p'] = p[f + '_p'] * (1 - 0.6 * k)
    return q


clip('slide-in', lambda t: swum(pushing(_dive(t), t), float(K.ease((t - 0.09) / 0.07))), 0.45, 'gather', 'slide', path=FAST)
clip('slide', rest(SLIDE, paddling), 0.8, 'slide', 'slide', path=speeds((0, 270), (0.8, 200)))
clip('slide-slow', rest(SLIDE, paddling), 0.8, 'slide', 'slide', path=speeds((0, 200), (0.8, 130)))
EASE = speeds((0, 130), (0.40, 70), (0.55, 70), (0.75, SPEED))             # it is walking as soon as it is up
_rise = move(0.75, [
    (0, SLIDE), (0.12, dict(lid_l=0.0, lid_r=0.0, head=(0, 74, 82), hpitch=10.0, ear_l=0.0, ear_r=0.0, chest=(0, 36, 51), fl=(24, 22, 44), fr=(-24, 14, 60), fl_p=-10.0, fr_p=0.0, fl_w=0.0, fr_w=0.0)),
    (0.30, but(_STAND, hip=(0, 38, -50), hip_p=-10.0, chest=(0, 47, 36), chest_p=8.0, belly=10.0, head=(0, 92, 64), hpitch=8.0, fl=(19, 0, 62), fr=(-19, 0, 46), bl=(22, 0, -54), br=(-22, 0, -46), tail=(-6, 4, 14, 40))),
    (0.44, but(_STAND, hip=(0, 52, -40), hip_p=-8.0, chest=(0, 42, 36), chest_p=0.0, belly=14.0, head=(0, 88, 65), hpitch=4.0, tail=(-34, -10, 16, 50))),
    (0.58, but(STAND, head=(0, 97, 60))), (0.75, STAND)],
    dict(fr=[(0.0, 0.20, [(0.09, (-43, 16, 48), -24)])], fl=[(0.02, 0.26, [(0.13, (43, 16, 42), -24)]), (0.52, 0.68, 6)], bl=[(0.14, 0.40, [(0.27, (40, 13, -76), -40)])], br=[(0.08, 0.34, [(0.20, (-40, 13, -76), -40)]), (0.44, 0.60, 6)]),
    path=EASE, over=lambda t: dict(hyaw=7 * wave(t, 0.46, 0.74, 1.5)))
clip('slide-out', lambda t: swum(_rise(t), 1 - float(K.ease((t - 0.12) / 0.08))), 0.75, 'slide', 'walk', path=EASE)
INTO, OUTOF = speeds((0, SPEED), (0.35, LOPE_SPEED)), speeds((0, LOPE_SPEED), (0.35, SPEED))
clip('lope-in', footed(0.35, [(0, STAND), (0.14, dict(hip=(0, 45, -44), chest=(0, 38, 32), chest_p=0.0, head=(0, 85, 60), belly=8.0, hpitch=3.0)), (0.35, GATHER)],
                      dict(br=[(0.08, 0.26, 12)], bl=[(0.12, 0.35, 14)], fl=[(0.06, 0.20, 12)], fr=[(0.0, 0.16, 18)]), path=INTO), 0.35, 'walk', 'gather', path=INTO)

# --- the moves it shares with the rest of the cast ----------------------------------------------------------------------------------------------
HELD = but(SIT, y=34.0, hip=(0, 24, -4), hip_p=80.0, chest=(0, 82, 2), chest_p=88.0, belly=1.0, fat=0.90, head=(0, 142, 7), hpitch=4.0, fl=(21, 66, 44), fr=(-21, 66, 44), bl=(17, -28, 20), br=(-17, -28, 20), bl_p=-46.0, br_p=-46.0,
           tail=(-62, -48, -30, 6), tail_w=(70, 84, 92, 96), wide=1.08)
BALL = but(SIT, y=34.0, yaw=24.0, hip=(0, 34, -10), hip_p=66.0, chest=(0, 66, 4), chest_p=52.0, head=(0, 98, 34), hyaw=16.0, hpitch=-8.0, belly=0.0, fat=1.04, fl=(20, 44, 50), fr=(-20, 44, 50), bl=(20, 18, 48), br=(-20, 18, 48),
           bl_p=58.0, br_p=58.0, tail=(-28, -21, -10, 4), tail_w=(76, 90, 100, 105), wide=1.1, mouth=0.4)
ottsq_idles.add(CLIPS, POSES, SIT, HELD, BALL, q=1.1, ear=0.7, face=SKULL[0])
HALFWAY = but(SIT, yaw=40.0, hyaw=30.0, hip=(0, 48, -18), hip_p=40.0, chest=(0, 74, 14), chest_p=52.0, head=(2, 134, 24))
ottsq_scenes.add(CLIPS, POSES, model, STAND, SIT, HALFWAY, ear=0.7, low=6.0, tail=dict(tail=(22, 30, 26, 14)), line=(74.0, 84.0), cheek=(90.0, -20.0), small=dict(sniff=(43.0, 47.0)))
clip('lope-out', move(0.35, [(0, GATHER), (0.16, dict(hip=(0, 44, -44), hip_p=0.0, chest=(0, 50, 34), chest_p=8.0, head=(0, 97, 62), belly=11.0, fat=1.02)), (0.35, STAND)],
                      dict(fl=[(0.0, 0.18, 6)], fr=[(0.06, 0.27, 6)], bl=[(0.0, 0.20, 7)], br=[(0.12, 0.33, 6)]), lag=dict(tail=0.05), path=OUTOF), 0.35, 'gather', 'walk', path=OUTOF)
BOW = but(STAND, hip=(2, 55, -43), hip_p=-14.0, hip_w=0.0, chest=(0, 30, 42), chest_p=-8.0, chest_w=0.0, head=(0, 62, 74), hpitch=10.0, fl=(17, 0, 84), fr=(-17, 0, 76), tail=(16, 26, 26, 14), tail_w=(0, 0, 0, 0))
TRAIL = but(STAND, hip=(0, 44, -28), hip_p=8.0, hip_w=0.0, chest=(0, 58, 48), chest_p=18.0, chest_w=0.0, head=(0, 106, 78), hpitch=17.0, fl=(17, 0, 46), fr=(-17, 0, 62), tail=(-22, -10, 6, 30), tail_w=(0, 0, 0, 0))
WALL = but(STAND, off=200.0, hip=(0, 48, 12), hip_p=84.0, hip_w=0.0, chest=(0, 114, 8), chest_p=80.0, chest_w=0.0, belly=0.0, fat=0.97, lean=0.0, head=(0, 168, 2), hyaw=36.0, hpitch=10.0, hroll=0.0,
           fl=(17, 146, 58), fr=(-17, 128, 58), fl_p=90.0, fr_p=90.0, bl=(19, 16, 56), br=(-19, 32, 56), bl_p=90.0, br_p=90.0, tail=(-72, -80, -64, -16), tail_w=(0, 0, 0, 0))
ottsq_floor.add(CLIPS, POSES, STAND, SIT, BALL, BOW, TRAIL, WALL, stretch=2.5, hop=0.95, wall_in=49.0)


def lifted(f, on=STAND['br'][2]):
    """The hind leg it trails in a stretch is off the desk before it moves back, and until it is under it again."""
    def pose(t):
        p = f(t); x, y, z = p['br']
        return dict(p, br=(x, y + 2.2 * min(1.0, max(0.0, (on - z) / 1.5)), z))
    return pose


CLIPS['stretch'].pose = lifted(CLIPS['stretch'].pose)


# --- bought moves: it rolls its paws and points, it swims through the air, it jumps for joy ------------------------------------------------
def disco(t, p):
    """Two beats of paws rolling round each other, then one arm out to one side, then the other: what headphones like these are for."""
    left, right = between(t, 1.0, 1.5, 0.17, 2.0), between(t, 1.5, 2.0, 0.17, 2.0)
    r, a = 1 - left - right, TAU * 2 * t
    x, y = p['chest'][0], p['chest'][1]
    roll = lambda s: (x + s * 12, y - 15 + 9 * s * math.sin(a), 66 + 6 * s * math.cos(a))         # well out in front, or its arms sink into its belly
    out, near = (lambda s: (x + s * 72, y + 16, 34)), (lambda s: (x + s * 10, y - 16, 48))
    mix = lambda *q: tuple(sum(w * v[i] for w, v in q) for i in range(3))
    return dict(fl=mix((r, roll(1)), (left, out(1)), (right, near(1))), fr=mix((r, roll(-1)), (right, out(-1)), (left, near(-1))),
                lid_l=r, lid_r=r, look=(4.0 * (left - right), 1.0 * (left + right)), hyaw=15.0 * (left - right), mouth=0.3 + 0.3 * (left + right))


def swimming(t):
    """A wave that starts at the chest and runs out through the tail; the hind feet kick with it."""
    w = lambda d: sin(t / 0.8 - d / TAU)
    return dict(chest=(0, 3.5 * w(0), 0), head=(0, 1.5 * w(0.3), 0), hip=(0, 6 * w(0.9), 0), hip_p=-6 * w(0.4), chest_p=5 * w(-0.6), hpitch=2 * w(0.2), bl=(0, 12 * w(1.5), 0), br=(0, 12 * w(1.7), 0), bl_p=-14 * w(1.0), br_p=-14 * w(1.2),
                fl=(0, 4 * w(-0.2), 2 * w(0.8)), fr=(0, 4 * w(0.2), 2 * w(1.2)), tail=(5 * w(1.3), 11 * w(1.8), 19 * w(2.4), 28 * w(3.1)))


AFLOAT = but(SIT, yaw=60.0, hip=(0, 46, -44), hip_p=20.0, chest=(0, 80, 24), chest_p=30.0, belly=4.0, fat=0.96, head=(0, 138, 52), hyaw=34.0, hpitch=12.0, fl=(19, 84, 100), fr=(-19, 72, 94), bl=(20, 16, -92), br=(-20, 14, -84), bl_p=-70.0, br_p=-70.0,
             tail=(4, 10, 16, 30), tail_w=(0, 0, 0, 0), ear_l=8.0, ear_r=8.0, mouth=0.4)
ottsq_treats.add(CLIPS, POSES, SIT, AFLOAT, swimming, dict(up=9.0, sway=9.0, dip=5.0, lean=-5.0, roll=6.0, tail_w=(-4, -8, -13, -19), tail=(0, 4, 12, 26), swing=(0, 0, 0, 0)), disco,
                 up=dict(fl=(68, 112, 30), fr=(-68, 112, 30)), clap=dict(fl=(9, 68, 54), fr=(-9, 68, 54)), wide=25.0)


# --- the water fight with the duckling (splash-play beats agreed with its chat): starts it, answers it, gets a faceful ---------------------
def thrown(shots):
    """Drops in the air at time t. shots: (when, from, [(speed sideways, speed up, size), ...]); they fall, and are gone at the ground."""
    def drops(t):
        out = []
        for at, (x, y), many in shots:
            u = t - at
            dry = min(1.0, max(0.0, (2.68 - t - 0.012 * len(out)) / 0.22))       # gone one by one before it stands still
            if dry <= 0.45:                                             # smaller than that it is all outline
                continue
            if u <= 0:
                continue
            for i, (vx, vy, r) in enumerate(many):
                q = (x + 1.15 * vx * u, y + vy * u - 520 * u * u, 30 + 7 * (i % 3))
                near = min(1.0, (232 - q[0]) / 45)                          # the game's window ends just past the duckling
                if q[1] > 2 and u > 0.012 * i and near > 0.3:
                    out.append((q, 0.8 * r * (1 - 0.35 * min(1, u)) * dry * near * (1.0 if i % 2 else 0.75), (1.15 * vx, vy - 1040 * u)))
        return out
    return drops


_pat = [(150, 165, 10), (225, 205, 8), (105, 245, 9.5)]                  # few and big: small ones are all outline, and read as pebbles
_slap = [(150, 240, 9), (270, 205, 8), (95, 300, 8.5), (310, 270, 7), (200, 335, 8)]
_shed = [[(s * v * (0.55 + 0.9 * (i * 7 % 5) / 4), u * (0.7 + 0.6 * (i * 3 % 4) / 3), r * (0.6 + 0.6 * ((i * 5 + n) % 3) / 2)) for n, (s, v, u, r) in enumerate(((1, 170, 190, 4.5), (-1, 150, 210, 4.5), (1, 100, 270, 4), (-1, 110, 260, 5), (1, 60, 230, 4), (-1, 210, 150, 4)))] for i in range(4)]
SHOTS = thrown([(0.37, (82, 14), _pat), (1.31, (80, 12), _slap), (1.61, (82, 12), _slap)] + [(2.02 + 0.11 * i, (56 + sd * 46, 100 + 6 * i), [q for q in s if q[0] * sd > 0]) for i, s in enumerate(_shed) for sd in (1, -1)])
WATER = STAND['fr'][2]
DUCK = but(STAND, hip=(0, 41, -44), hip_p=2.0, chest=(0, 36, 26), chest_p=0.0, head=(0, 74, 46), hpitch=-8.0, hyaw=30.0, ear_l=16.0, ear_r=16.0, happy=1.0, lid_l=1.0, lid_r=1.0, fat=1.04, mouth=0.3)
REAR = but(STAND, hip=(0, 44, -40), hip_p=16.0, chest=(0, 64, 24), chest_p=26.0, head=(0, 116, 44), hyaw=36.0, hpitch=6.0, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.7)
SMACK = but(STAND, hip=(0, 49, -40), hip_p=-6.0, chest=(0, 38, 36), chest_p=-6.0, head=(0, 80, 62), hyaw=38.0, hpitch=4.0, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.6, fat=1.03, fl=(17, 0, 74), fr=(-17, 0, 70))
FACEFUL = but(STAND, hip=(0, 42, -46), hip_p=6.0, chest=(0, 50, 20), chest_p=14.0, head=(0, 100, 34), hyaw=26.0, hpitch=12.0, hroll=-8.0, lid_l=1.0, lid_r=1.0, happy=0.0, mouth=0.0, ear_l=18.0, ear_r=18.0, brow=0.0)


def wringing(t):
    if not 1.95 < t < 2.52:
        return {}
    u = (t - 1.95) / 0.57
    e = float(K.ease(u / 0.15)) * (1 - u) ** 0.6
    w = lambda d: sin(TAU * 5.2 * (t - 1.95) - d) * e
    return dict(hyaw=22 * w(0), hroll=11 * w(0.5), lean=7 * w(1.1), chest=(4 * w(0.9), 0, 0), hip=(-3 * w(1.8), 0, 0), tail_w=(5 * w(2.0), 12 * w(2.5), 19 * w(3.0), 26 * w(3.5)), ear_l=9 * w(1.2), ear_r=-9 * w(1.2))


_splash = move(2.8, [
    (0, STAND), (0.12, dict(chest=(0, 46, 38), head=(0, 86, 70), hpitch=-6.0, hyaw=38.0, look=(2.0, -3.0))), (0.42, dict(chest=(0, 45, 38), head=(0, 88, 70), look=(3.0, 0.0), mouth=0.25)),
    (0.66, but(STAND, head=(0, 101, 56), hyaw=38.0, wide=1.14, look=(3.0, 1.0))), (0.84, DUCK), (1.04, {}), (1.20, REAR), (1.31, SMACK), (1.38, {}), (1.50, but(REAR, happy=1.0)), (1.61, but(SMACK, happy=0.0, lid_l=0.0, lid_r=0.0, wide=1.08)),
    (1.72, but(SMACK, happy=0.0, lid_l=0.0, lid_r=0.0, wide=1.15, mouth=0.3)), (1.82, FACEFUL), (1.94, {}), (2.10, but(STAND, hip=(0, 43, -42), chest=(0, 40, 32), head=(0, 88, 58), lid_l=1.0, lid_r=1.0)), (2.44, {}),
    (2.60, but(STAND, head=(0, 97, 59), happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.4)), (2.70, dict(lid_l=0.0, lid_r=0.0, happy=0.0, mouth=0.12)), (2.8, STAND)],
    dict(fr=[(0.02, 0.17, [(0.10, (-17, 15, 66), 20)]), (0.24, 0.37, [(0.30, (-17, 17, 68), 20)]), (0.70, 0.84, 5), (1.08, 1.31, [(1.20, (-17, 56, 62), 25), (1.26, (-17, 40, 76), 0)]),
             (1.40, 1.61, [(1.50, (-17, 54, 62), 25), (1.56, (-17, 38, 76), 0)]), (1.72, 1.86, 7), (2.52, 2.70, 6)],
         fl=[(1.09, 1.31, [(1.20, (17, 60, 62), 25), (1.26, (17, 42, 78), 0)]), (1.41, 1.61, [(1.50, (17, 58, 62), 25), (1.56, (17, 40, 78), 0)]), (1.74, 1.90, 7), (2.58, 2.76, 6)]),
    lag=dict(tail=0.06, tail_w=0.09, ear_l=0.04, ear_r=0.04), over=wringing)
clip('splash_play-a', lambda t: {**_splash(t), 'drops': SHOTS(t)}, 2.8, 'stand', 'stand', fps=30, note='reach 150')
ottsq_tools.evened(CLIPS, model)
ottsq_tools.faces(CLIPS, POSES)
REACH = ottsq_tools.reaches(CLIPS)
