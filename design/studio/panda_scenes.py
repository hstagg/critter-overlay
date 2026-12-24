"""The panda's halves of its scenes with others, and its own: panda_snuggle, in which it plays the one that comes (`-a`).

The shared beats are in the notes (shared-scene-beats.md); the times are theirs. What is the panda's own: it does not bow, it
rocks back and shows its feet; it takes a bump sitting down; and leaning on a friend it lets its whole weight go.
`<scene>-a` walked over, `-b` waited. Both are drawn facing right, so the friend is always on the right. `reach` is how far
its origin stands from the line half way between the two.
"""
import math

import kit as K
from kit_act import act, add, blink, both, bump, hold, wave
from kit_out import Clip
from panda_clips import EARS, POSES as P0, SPECIES, TAU, W0, breathe, but, pair, seat, shaking
from panda_model import LOOKS, SIT, STAND, model
from scene_parts import all_feet, bounce, dozing, faced, knock, putter, rooted, RUN

USES = ('panda_model', 'panda_poses', 'panda_clips', 'panda_scenes', 'scene_parts', 'kit_act')
POSES, CLIPS, REACH = dict(P0), {}, {}
put = putter(model, 95.0)
root = lambda p: rooted(p, SIT, ('bl', 'br'))
JOY = dict(lid_l=1.0, lid_r=1.0, happy=1.0)


def scene(name, reach, pose, T, a=None, b=None, **k):
    CLIPS[name], REACH[name] = Clip(faced(name, pose), T, a, b, note=f'reach {reach:g}', **k), reach


# --- sniff ------------------------------------------------------------------------------------------------------------------------------
RA, RB = 146.0, 112.0
FACE = dict(hyaw=62.0, hpitch=2.0)
A_IN = but(STAND, chest=(0, 63, 38), hip=(0, 61, -25), head=(0, 112, 74), **FACE)
B_IN = root(but(SIT, yaw=26.0, hip_p=62.0, chest=(2, 90, 12), chest_p=74.0, head=(6, 134, 36), look=(2.0, 0.0), **FACE))
near = put(A_IN, RA - 1, 80)                                              # nose to nose, not nose to brow: its nose is well above its mouth
SNIFFS = lambda *ts: lambda t: dict(hpitch=4 * sum(bump(t, q, q + 0.2) for q in ts), head=(0, 1.6 * sum(bump(t, q, q + 0.2) for q in ts), 0), breath=sum(bump(t, q, q + 0.2) for q in ts))
scene('sniff-a', RA, act(2.4, [(0, STAND), (0.16, dict(hyaw=42.0, look=(3.0, 0.0), ear_l=8.0, ear_r=8.0)), (0.5, but(near, ear_l=8.0, ear_r=8.0)), (1.72, {}),
                               (1.98, but(STAND, head=(0, 116, 60), hyaw=34.0, hpitch=8.0)), (2.10, dict(JOY, head=(0, 119, 58), hpitch=12.0)), (2.26, dict(head=(0, 114, 61), hpitch=6.0)), (2.5, STAND)], lag=EARS, over=SNIFFS(0.6, 0.9, 1.2, 1.5)), 2.5, 'stand', 'stand', fps=30)
scene('sniff-b', RB, seat([(0, SIT), (0.12, dict(look=(5.0, 0.0))), (0.42, root(but(SIT, yaw=12.0, hyaw=36.0, look=(3.0, 0.0), ear_l=8.0, ear_r=8.0))),
                           (0.74, root(but(SIT, yaw=8.0, hip_p=70.0, chest=(-4, 95, -6), chest_p=92.0, head=(-10, 141, 8), hyaw=38.0, hpitch=9.0, hroll=-6.0, wide=1.08, ear_l=-10.0, ear_r=-10.0, look=(2.0, 0.0)))), (1.08, {}),
                           (1.48, but(put(B_IN, RB - 1, 80), ear_l=5.0, ear_r=5.0)), (1.80, {}), (2.06, root(but(SIT, yaw=8.0, hyaw=22.0, hroll=4.0))), (2.16, root(but(SIT, yaw=5.0, hyaw=14.0, hroll=7.0, **JOY))), (2.5, SIT)], over=both(blink(0.96), SNIFFS(1.52, 1.68))), 2.5, 'sit', 'sit', fps=30)

# --- stare: who blinks first -------------------------------------------------------------------------------------------------------------
SA = put(but(STAND, hyaw=38.0, hpitch=-2.0, chest=(0, 55, 34), hip=(0, 62, -27), head=(0, 95, 70), lid_l=0.22, lid_r=0.22, ear_l=10.0, ear_r=10.0, look=(3.0, 1.0)), RA - 38, 84)
SB = put(but(B_IN, hyaw=38.0, hpitch=-4.0, lid_l=0.22, lid_r=0.22, ear_l=10.0, ear_r=10.0, look=(3.0, 1.0)), RB - 36, 92)
POSES.update({'stare-a': SA, 'stare-b': SB})


def creeping(d):
    return lambda t: (lambda v: dict(head=(0, 0, 5 * v), chest=(0, 0, 2 * v), ear_r=-16 * bump(t, d, d + 0.2)))(0.5 - 0.5 * math.cos(TAU * t))


scene('stare_contest-a-in', RA, act(0.6, [(0, STAND), (0.14, dict(hyaw=38.0, wide=1.06)), (0.6, SA)], lag=EARS), 0.6, 'stand', 'stare-a', fps=30)
scene('stare_contest-a-loop', RA, lambda t: add(dict(SA), creeping(0.4)(t)), 1.0, 'stare-a', 'stare-a', loop=True, fps=10)
scene('stare_contest-a-out', RA, act(1.4, [(0, SA), (0.5, {}), (0.82, but(STAND, chest=(0, 67, 28), chest_p=8.0, head=(0, 123, 56), hyaw=30.0, hpitch=14.0, **JOY)), (1.12, dict(lid_l=0.0, lid_r=0.0, happy=0.0, head=(0, 116, 60), hyaw=36.0, hpitch=4.0)), (1.52, {}), (1.62, dict(JOY, hpitch=9.0)), (1.78, {}), (2.0, STAND)], lag=EARS), 2.0, 'stare-a', 'stand', fps=30)
scene('stare_contest-b-in', RB, seat([(0, SIT), (0.14, dict(look=(4.0, 0.0), hyaw=20.0)), (0.6, SB)]), 0.6, 'sit', 'stare-b', fps=30)
scene('stare_contest-b-loop', RB, lambda t: add(dict(SB), creeping(0.7)(t)), 1.0, 'stare-b', 'stare-b', loop=True, fps=10)
scene('stare_contest-b-out', RB, seat([(0, SB), (0.10, dict(wide=1.1, lid_l=0.0, lid_r=0.0)), (0.24, dict(lid_l=1.0, lid_r=1.0, head=(4, 132, 27))),
                                       (0.56, root(but(SIT, yaw=6.0, hyaw=-26.0, hpitch=0.0, look=(-3.0, -2.0), lid_l=1.0, lid_r=1.0))), (0.68, dict(lid_l=0.0, lid_r=0.0)), (0.76, {}), (1.24, but(SIT, hyaw=6.0)), (1.44, but(SIT, hyaw=26.0, look=(3.0, 0.0), hroll=-4.0)), (1.56, dict(JOY)), (1.74, {}), (2.0, SIT)], over=shaking(2.0, 0.8, 1.25, 0.6)), 2.0, 'stare-b', 'sit', fps=30)

# --- play: it rocks on to its back, soles in the air, and up again -----------------------------------------------------------------------------
RP = 160.0
SQ = dict(hip=(0, 52, -30), chest=(0, 52, 28), head=(0, 92, 62), broad=1.12, mouth=0.3)
BOW = but(STAND, hip=(0, 78, -35), hip_p=-24.0, chest=(0, 39, 21), chest_p=-17.0, belly=-4.0, head=(0, 78, 58), hyaw=36.0, hpitch=12.0, mouth=0.5, ear_l=8.0, ear_r=8.0, fl=(26, 0, 62), fr=(-26, 0, 58))
steps = all_feet(STAND, 1.5, 0.24, 4.0)
steps['fr'] = [(0.10, 0.36, 6), (0.92, 1.14, 6)] + steps['fr']
steps['fl'] = [(0.18, 0.44, 6), (0.98, 1.20, 6)] + steps['fl']
wig = lambda a, b, n, s=1.0: lambda t: (lambda k: dict(hip=(5 * k, 0, 0), hip_w=11 * k, lean=3 * k))(s * wave(t, a, b, n, 0.15))
scene('play_bow-a', RP, act(2.2, [(0, STAND), (0.12, dict(hip=(0, 63, -33), chest=(0, 62, 27), head=(0, 114, 58))), (0.5, BOW), (0.88, {}), (1.14, but(STAND, mouth=0.4)),
                                  (1.36, SQ), (1.5, but(STAND, chest=(0, 66, 30), chest_p=6.0, head=(0, 118, 62), mouth=0.6, ear_l=-10.0, ear_r=-10.0)), (1.70, dict(SQ, ear_l=0.0, ear_r=0.0)), (1.95, but(STAND, head=(0, 113, 62))), (2.2, STAND)],
                            steps, path=bounce(1.5, 0.24, 13), lag=EARS, over=wig(0.46, 0.98, 2, 1.3)), 2.2, 'stand', 'stand', fps=30, path=bounce(1.5, 0.24, 13))
FEET_UP = but(SIT, yaw=20.0, hyaw=26.0, hip=(0, 43, 4), hip_p=106.0, chest=(0, 82, -20), chest_p=128.0, head=(0, 120, -32), hpitch=16.0, mouth=0.5, broad=1.36, elbow=(1.0, -0.2, 0.4), **pair('f', (40, 84, 42), p=-20.0), **pair('b', (44, 62, 62), p=102.0, w=12.0))
hop_b = bounce(1.7, 0.22, 11)
scene('play_bow-b', RP, seat([(0, SIT), (0.16, dict(look=(4.0, 0.0), hyaw=22.0, wide=1.08)), (0.44, root(but(SIT, yaw=12.0, hyaw=30.0, hip_p=61.0, chest=(0, 90, 6), chest_p=74.0, head=(2, 131, 26), mouth=0.2))), (0.86, FEET_UP), (1.28, {}),
                              (1.55, but(SIT, yaw=8.0, hyaw=24.0, hip=(0, 41, -14), hip_p=58.0, chest=(0, 83, 6), chest_p=70.0, head=(0, 122, 28), hpitch=0.0, broad=1.52, mouth=0.4)),
                              (1.7, but(SIT, yaw=6.0, hyaw=22.0, chest=(0, 99, -2), head=(0, 143, 14), broad=1.34, mouth=0.6, elbow=(1.0, -0.5, 0.1), **pair('f', (68, 100, 26), p=0.0), **pair('b', (46, 22, 46), p=88.0, w=12.0))),
                              (1.84, but(SIT, yaw=4.0, hyaw=14.0, hip=(0, 41, -14), chest=(0, 85, 4), head=(0, 124, 22), hpitch=0.0, broad=1.54, mouth=0.3)), (2.2, SIT)],
                             over=lambda t: (lambda k: dict(bl=(0, 7 * k, 0), br=(0, -7 * k, 0), hroll=4 * k))(wave(t, 0.8, 1.34, 2, 0.15))), 2.2, 'sit', 'sit', fps=30, path=hop_b)

# --- one washes the other --------------------------------------------------------------------------------------------------------------------
RGA, RGB = 118.0, 94.0
GA = put(but(A_IN, hyaw=58.0, hpitch=2.0, lid_l=1.0, lid_r=1.0), RGA + 6, 75)
GB = root(but(SIT, yaw=12.0, chest=(4, 95, 4), head=(9, 138, 20), hyaw=8.0, hroll=-13.0, ear_l=-6.0, ear_r=-10.0, **JOY))
POSES.update({'groom-a': GA, 'groom-b': GB})


def washing(t):
    v = bump(t, 0.1, 0.7) + bump(t, 0.9, 1.5)
    c = sum(math.sin(TAU * (t - a) / 0.6) * bump(t, a, a + 0.6) for a in (0.1, 0.9))
    peep = -hold(t, 0.70, 0.92, 0.07)                                    # a look at how it is taken, between the two licks
    return dict(tongue=min(1.0, 1.3 * v), head=(0, -8 * c, 0), hpitch=-9 * c, lid_l=peep, lid_r=peep)


def leaning(t):
    v = bump(t, 0.16, 0.76) + bump(t, 0.96, 1.56)
    return dict(head=(5 * v, 1.5 * v, 0), hroll=-4 * v, chest=(2 * v, 0, 0), lean=1.5 * v)


scene('mutual_groom-a-in', RGA, act(0.6, [(0, STAND), (0.2, dict(hyaw=40.0)), (0.36, dict(hyaw=57.0)), (0.6, GA)], lag=EARS), 0.6, 'stand', 'groom-a', fps=30)
scene('mutual_groom-a-loop', RGA, lambda t: add(dict(GA), washing(t)), 1.6, 'groom-a', 'groom-a', loop=True, fps=15)
scene('mutual_groom-a-out', RGA, act(0.6, [(0, GA), (0.2, dict(lid_l=0.2, lid_r=0.2)), (0.6, STAND)], lag=EARS), 0.6, 'groom-a', 'stand', fps=30)
scene('mutual_groom-b-in', RGB, seat([(0, SIT), (0.16, dict(look=(4.0, 0.0))), (0.6, GB)]), 0.6, 'sit', 'groom-b', fps=30)
scene('mutual_groom-b-loop', RGB, lambda t: add(dict(GB), leaning(t)), 1.6, 'groom-b', 'groom-b', loop=True, fps=15)
scene('mutual_groom-b-out', RGB, seat([(0, GB), (0.25, dict(hroll=-4.0)), (0.6, SIT)]), 0.6, 'groom-b', 'sit', fps=30)

# --- side by side, leaning -------------------------------------------------------------------------------------------------------------------------
CLOSER = 78.0
TA = but(SIT, lean=7.0, chest=(5, 93, 1), head=(14, 134, 17), hroll=12.0, hpitch=2.0, lid_l=1.0, lid_r=1.0, cheek=0.25)
SAT = 86.0                                                               # from its middle to the edge of its head, leaning
POSES['together'] = TA
OVER = dict(lean=10.0, chest=(8, 91, 1), head=(18, 130, 17), hroll=15.0, broad=1.48, cheek=0.45)
come = lambda t: (CLOSER * float(K.ease(t / 0.95)), 0.0)

DOWN_FEET = dict(fl=(27, 0, 34), fr=(-27, 0, 34))
scene('sit_together-a-in', SAT + CLOSER, act(1.2, [
    (0, STAND), (0.30, dict(hyaw=26.0, hip=(0, 58, -32), chest=(0, 60, 28), head=(0, 107, 62))),
    (0.62, dict(yaw=46.0, hyaw=14.0, hip=(0, 50, -35), hip_p=34.0, chest=(0, 74, 12), chest_p=32.0, head=(0, 119, 40), broad=1.16, elbow=SIT['elbow'], bl=(30, 0, -20), br=(-30, 0, -18), **DOWN_FEET)),
    (0.78, dict(yaw=26.0, hyaw=7.0, hip=(0, 41, -30), hip_p=52.0, chest=(0, 80, 6), chest_p=54.0, head=(0, 118, 28), hpitch=0.0, broad=1.34, lid_l=0.8, lid_r=0.8)),
    (0.98, but(SIT, chest=(0, 95, -4), head=(0, 139, 13), lid_l=0.4, lid_r=0.4)), (1.24, but(TA, **OVER)), (1.6, TA)],
    dict(br=[(0.06, 0.24, 7), (0.34, 0.52, 6), (0.74, 0.96, 6)], fr=[(0.12, 0.30, 7), (0.42, 0.60, 6), (0.70, 0.96, 15)], bl=[(0.24, 0.42, 7), (0.52, 0.68, 5), (0.76, 0.98, 6)], fl=[(0.28, 0.46, 7), (0.56, 0.70, 5), (0.74, 0.98, 15)]),
    path=come, lag=EARS), 1.6, 'stand', 'together', fps=30, path=come)
scene('sit_together-a-loop', SAT, dozing(TA, 0.0, lambda t: (lambda n: dict(fl_p=16 * wave(t, 1.9, 2.5, 2, 0.3), head=(4 * n, -2 * n, 0), hroll=6 * n, chest=(2 * n, 0, 0), ear_r=-14 * bump(t, 2.5, 2.8)))(bump(t, 1.2, 2.1)), up=2.2), 3.0, 'together', 'together', loop=True, fps=10)
back = lambda t: (-CLOSER * float(K.ease((t - 0.3) / 0.62)), 0.0)
scene('sit_together-a-out', SAT, act(1.0, [
    (0, TA), (0.24, dict(lid_l=0.2, lid_r=0.2, lean=2.0, hroll=4.0)), (0.46, dict(yaw=32.0, hyaw=18.0, lean=0.0, hroll=0.0, hip=(0, 45, -24), hip_p=40.0, chest=(0, 72, 16), chest_p=30.0, head=(0, 112, 46), broad=1.26, cheek=0.0, fl=(27, 0, 42), fr=(-27, 0, 44), bl=(38, 6, 10), br=(-38, 6, 10), bl_p=20.0, br_p=20.0)),
    (0.70, dict(yaw=66.0, hyaw=32.0, hip=(0, 65, -30), hip_p=-9.0, chest=(0, 58, 27), chest_p=-6.0, head=(0, 100, 64), hpitch=-2.0, broad=1.04, lid_l=0.0, lid_r=0.0, knee=STAND['knee'], fl=(24, 0, 34), fr=(-24, 0, 30), bl=(27, 0, -28), br=(-27, 0, -26))), (1.0, STAND)],
    dict(fr=[(0.22, 0.42, 6), (0.66, 0.82, 7)], fl=[(0.26, 0.46, 6), (0.74, 0.92, 7)], bl=[(0.34, 0.56, 5), (0.70, 0.86, 6)], br=[(0.38, 0.60, 5), (0.80, 0.96, 6)]), path=back, lag=EARS), 1.0, 'together', 'stand', fps=30, path=back)
nearer = lambda t: (6 * float(K.ease((t - 0.78) / 0.24)), 0.0)
SHUFFLE = dict(lean=-5.0, hip=(0, 50, -14), chest=(-3, 98, 0), head=(-3, 142, 16), hroll=-4.0)
scene('sit_together-b-in', SAT + 6, seat([(0, SIT), (0.2, dict(hyaw=28.0, look=(4.0, 0.0))), (0.66, dict(hyaw=18.0)), (0.88, but(SIT, hyaw=8.0, **SHUFFLE)), (1.28, but(TA, **OVER)), (1.6, TA)]), 1.6, 'sit', 'together', fps=30, path=nearer)
scene('sit_together-b-loop', SAT, dozing(TA, 0.85, lambda t: dict(br_w=11 * wave(t, 0.2, 0.9, 1, 0.3), head=(3 * bump(t, 1.4, 2.3), 0, 0), hroll=5 * bump(t, 1.4, 2.3)), up=2.2), 3.0, 'together', 'together', loop=True, fps=10)
away = lambda t: (-6 * float(K.ease((t - 0.5) / 0.24)), 0.0)
scene('sit_together-b-out', SAT, seat([(0, TA), (0.36, dict(lid_l=0.2, lid_r=0.2, hroll=4.0, lean=3.0)), (0.6, but(SIT, lean=4.0, hip=(0, 50, -14), chest=(3, 98, 0), head=(3, 142, 16))), (1.0, SIT)]), 1.0, 'together', 'sit', fps=30, path=away)


# --- bump! it goes back on its bottom, thinks about it, and gets up -----------------------------------------------------------------------------------
OFF = 0.24                                                              # their heads part


def bumped(late, side):
    a, b = OFF, OFF + 0.36 + late
    go = lambda t: (knock(t) if t < OFF else RUN + 15.0 - 53 * float(K.ease((t - OFF) / (0.36 + late))) + 31 * float(K.ease((t - 1.58 - late) / 0.28)) - 21 * float(K.ease((t - 2.14 - late) / 0.26)), (9 - 60 * late) * max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0)
    feet = {f: [(a, b, [((a + b) / 2, (STAND[f][0] * 1.1, 10 if f[0] == 'f' else 5, STAND[f][2] + (16 if f[0] == 'f' else 10)), 16)])] for f in ('fl', 'fr', 'bl', 'br')}
    feet['fr'] += [(1.22 + late, 1.38 + late, 5), (1.58 + late, 1.74 + late, 6), (2.12 + late, 2.26 + late, 5)]
    feet['fl'] += [(1.30 + late, 1.46 + late, 5), (1.68 + late, 1.86 + late, 6), (2.22 + late, 2.36 + late, 5)]
    feet['bl'] += [(1.62 + late, 1.80 + late, 5), (2.16 + late, 2.30 + late, 4)]
    feet['br'] += [(1.72 + late, 1.90 + late, 5), (2.26 + late, 2.40 + late, 4)]
    f = act(2.5, [(0, W0), (0.10, but(STAND, hyaw=40.0, head=(0, 109, 58))), (0.12, dict(lid_l=1.0, lid_r=1.0, tight=1.0, cheek=0.5)),      # it does not see it coming
                  (OFF - 0.01, but(STAND, hyaw=39.0, head=(0, 105, 49), cheek=0.8, chest=(0, 60, 14), hip=(0, 65, -30), broad=1.14, lid_l=1.0, lid_r=1.0, tight=1.0, ear_l=-22.0, ear_r=-22.0)),
                  (0.33 + late, dict(lid_l=0.0, lid_r=0.0, tight=0.0, wide=1.14)), (0.44 + late, but(STAND, hyaw=34.0, hip=(0, 54, -32), hip_p=24.0, chest=(0, 74, 16), chest_p=30.0, head=(0, 122, 34), hpitch=14.0, wide=1.14, ear_l=-14.0, ear_r=-14.0)),
                  (0.66 + late, but(STAND, hyaw=32.0, yaw=80.0, hip=(0, 41, -34), hip_p=36.0, chest=(0, 72, 10), chest_p=38.0, head=(0, 114, 34), hpitch=4.0, broad=1.30, wide=1.16, fl=(26, 0, 34), fr=(-26, 0, 30))),
                  (0.82 + late, dict(hip=(0, 46, -34), chest=(0, 77, 10), head=(0, 121, 32), broad=1.18)), (1.08 + late, dict(wide=1.0)), (1.30 + late, but(STAND, hip=(0, 63, -30), hip_p=-8.0, chest=(0, 58, 28), head=(0, 104, 62), hyaw=36.0)), (1.52 + late, but(STAND, look=(3.0, 0.0))),
                  (1.84 + late, but(STAND, chest=(0, 62, 34), hip=(0, 61, -26), head=(0, 104, 70), hyaw=38.0, hpitch=1.0, look=(2.0, 0.0), ear_l=6.0, ear_r=6.0)), (1.94 + late, dict(JOY, head=(0, 100, 71), hpitch=-5.0)), (2.10 + late, dict(head=(0, 106, 69), hpitch=4.0)),      # sorry; no, my fault
                  (2.3, but(STAND, happy=1.0, lid_l=1.0, lid_r=1.0)), (2.5, STAND)],
            feet, path=go, lag=EARS, over=both(shaking(2.5, 0.82 + late, 1.18 + late, 0.5 * side), blink(1.42)))
    return f, go


for h, late, side in (('a', 0.0, 1), ('b', 0.06, -1)):
    f, g = bumped(late, side)
    scene('bump-' + h, 130.0 + RUN, f, 2.5, None, 'stand', fps=30, path=g)

# --- panda_snuggle: a big slow friend shuffles up, leans on you, and falls asleep on you ---------------------------------------------------------------------
# It starts sat, 28 units short. Two shuffles close the gap; then the whole weight comes over. The friend (`-b`) sits still, takes the
# weight, and leans back into it. `-fire` is the same with both faces turned to a campfire beyond the friend, on the panda's right.
SHUF = 14.0
SNUG = but(SIT, lean=11.0, hip=(-3, 44, -14), hip_p=70.0, chest=(8, 89, -1), chest_p=86.0, broad=1.46, head=(21, 126, 18), hroll=21.0, hpitch=-1.0, cheek=0.5, ear_l=-4.0, ear_r=-10.0,
           fr=(-24, 54, 44), fr_p=-70.0, fl=(30, 47, 44), fl_p=-74.0, bl=(46, 13, 42), br=(-46, 15, 44), br_w=16.0, bl_w=16.0, **JOY)
FIRE = but(SNUG, hyaw=30.0, hroll=15.0, head=(19, 128, 20), happy=0.0, lid_l=0.22, lid_r=0.22, look=(2.0, -1.0))
B_SNUG = but(SIT, lean=6.0, chest=(4, 93, 0), head=(11, 134, 17), hroll=12.0, hpitch=1.0, cheek=0.3, **JOY)
B_FIRE = but(B_SNUG, hyaw=-26.0, hroll=6.0, happy=0.0, lid_l=0.22, lid_r=0.22, look=(-2.0, -1.0))
POSES.update({'snug': SNUG, 'snug-fire': FIRE, 'snug-b': B_SNUG, 'snug-b-fire': B_FIRE})
SNUG_REACH = 92.0


def shuffles(t):
    return (SHUF * (float(K.ease((t - 0.62) / 0.22)) + float(K.ease((t - 1.12) / 0.22))), 5 * (bump(t, 0.62, 0.84) + bump(t, 1.12, 1.34)))


LIFT = dict(lean=-6.0, hip=(-2, 49, -14), chest=(-5, 98, 0), head=(-6, 142, 17), hroll=-6.0, broad=1.36, **pair('f', (47, 34, 34), p=-40.0))
PLOP = dict(lean=2.0, hip=(0, 41, -14), chest=(1, 87, 2), head=(1, 128, 20), hroll=3.0, broad=1.52, **pair('f', (45, 40, 36), p=-50.0))
scene('panda_snuggle-a-in', SNUG_REACH + 2 * SHUF, seat([
    (0, SIT), (0.12, dict(look=(5.0, 0.0))), (0.34, dict(hyaw=34.0, hpitch=3.0, wide=1.05)), (0.52, dict(hyaw=22.0, look=(0.0, 1.0), hpitch=9.0, lean=-2.0)), (0.70, dict(hyaw=16.0, **LIFT)), (0.86, PLOP), (1.02, dict(lean=0.0, hip=(0, 46, -14), chest=(0, 94, 0), head=(0, 137, 17), hroll=0.0, broad=1.42)),
    (1.20, dict(hyaw=20.0, **LIFT)), (1.36, PLOP), (1.50, dict(lean=0.0, hip=(0, 46, -14), chest=(0, 95, 0), head=(0, 138, 17), hroll=0.0, broad=1.42, hyaw=30.0, look=(4.0, 0.0), wide=1.1)), (1.72, {}),
    (2.05, but(SIT, lean=8.0, hip=(-2, 45, -14), chest=(6, 92, 0), head=(14, 134, 17), hroll=7.0, hyaw=8.0, fr=(-26, 56, 44), fr_p=-68.0, ear_l=0.0, ear_r=0.0)), (2.40, but(SNUG, lid_l=0.5, lid_r=0.5, happy=0.0, chest=(7, 90, -1), head=(20, 129, 18), hroll=18.0)),
    (2.95, dict(SNUG, hip=(-3, 46, -14), chest=(8, 91.5, -1), head=(21, 129, 18), breath=1.0)), (3.4, SNUG)], over=lambda t: dict(fl=(6 * wave(t, 2.45, 2.95, 2, 0.1), 0, 5 * abs(wave(t, 2.45, 2.95, 2, 0.1))))), 3.4, 'sit', 'snug', fps=15, fast=[(0.6, 1.4)], path=shuffles)


def asleep(P, amt=1.0, nuzzle=True):
    """Its head rides on the friend's breath; at two seconds it nuzzles in."""
    def f(t):
        v = float(K.ease(t / 1.7)) if t < 1.7 else 1 - float(K.ease((t - 1.7) / 2.3))
        n = (bump(t, 1.7, 2.7) if nuzzle is True else bump(t, 1.95, 2.95)) if nuzzle else 0.0      # the friend answers a fifth of a second behind
        late = lambda q: float(K.ease(q / 1.7)) if 0 <= q < 1.7 else 1 - float(K.ease((q - 1.7) / 2.3)) if q >= 1.7 else 1 - float(K.ease((q + 4 - 1.7) / 2.3))
        w = late(t - 0.2)
        return add(dict(P), dict(breath=1.8 * v * amt, chest=(1.5 * n, 3.0 * v * amt, 0), hip=(0, 1.0 * v * amt, 0), head=(3.0 * n, 5.0 * w * amt - 4.0 * n, 0), hroll=6.0 * n - 1.5 * w, br_w=9 * wave(t, 3.1, 3.5, 1, 0.3), ear_l=-14 * bump(t, 3.2, 3.5)))
    return f


scene('panda_snuggle-a-loop', SNUG_REACH, asleep(SNUG), 4.0, 'snug', 'snug', loop=True, fps=10)
scene('panda_snuggle-a-fire-in', SNUG_REACH, seat([(0, SNUG), (0.3, dict(happy=0.0, lid_l=0.5, lid_r=1.0, hroll=16.0)), (0.8, FIRE)]), 0.8, 'snug', 'snug-fire', fps=15)
scene('panda_snuggle-a-fire', SNUG_REACH, lambda t: add(asleep(FIRE, 1.0, False)(t), both(blink(2.9), lambda t: dict(fl=(5 * hold(t, 1.3, 2.7, 0.4), 14 * hold(t, 1.3, 2.7, 0.4), 12 * hold(t, 1.3, 2.7, 0.4)), fl_p=30 * hold(t, 1.3, 2.7, 0.4)))(t)), 4.0, 'snug-fire', 'snug-fire', loop=True, fps=10)
scene('panda_snuggle-a-fire-out', SNUG_REACH, seat([(0, FIRE), (0.4, dict(lid_l=0.8, lid_r=0.8, hyaw=10.0)), (0.8, SNUG)]), 0.8, 'snug-fire', 'snug', fps=15)
scene('panda_snuggle-a-out', SNUG_REACH, seat([(0, SNUG), (0.25, dict(happy=0.0, lid_l=1.0, lid_r=0.4)), (0.52, dict(hroll=7.0, lean=4.0, head=(10, 135, 17), chest=(4, 93, 0), hpitch=4.0, lid_l=0.2)), (0.82, but(SIT, hyaw=34.0, look=(3.0, 0.0), fr=(-26, 56, 44), fr_p=-68.0)),
                                            (1.02, dict(hpitch=-5.0, head=(3, 134, 22))), (1.22, dict(hpitch=9.0, head=(0, 139, 16), lid_l=1.0, lid_r=1.0, happy=1.0)), (1.6, SIT)]), 1.6, 'snug', 'sit', fps=15)


def between(a, b, k):
    """Part of the way from one pose to another."""
    return {n: tuple(p + (q - p) * k for p, q in zip(v, b[n])) if isinstance(v, tuple) else v + (b[n] - v) * k if isinstance(v, float) else v for n, v in a.items()}


# the same for a friend not much higher than its elbow (a hedgehog, a duckling): it folds right over
LOW = but(SNUG, lean=21.0, hip=(-3, 43, -13), chest=(15, 78, 2), chest_p=80.0, head=(37, 101, 22), hroll=33.0, hpitch=-3.0, broad=1.50, fr=(-14, 48, 46), fl=(44, 26, 48), fl_p=-60.0)
POSES['snug-low'] = LOW
_near = CLIPS['panda_snuggle-a-in'].pose
scene('panda_snuggle-a-low-in', SNUG_REACH + 2 * SHUF, lambda t, late=seat([(1.72, _near(1.72)), (2.08, but(between(SIT, LOW, 0.62), lid_l=0.0, lid_r=0.0, happy=0.0, hyaw=10.0, cheek=0.0)), (2.44, but(LOW, lid_l=0.2, lid_r=0.2, happy=0.0, chest=(14, 77, 2), head=(35, 98, 22), cheek=0.7)),
                                                                                    (2.95, but(LOW, head=(37, 104, 22), chest=(15, 80, 2), breath=1.0)), (3.4, LOW)]): _near(t) if t < 1.72 else late(t), 3.4, 'sit', 'snug-low', fps=15, fast=[(0.6, 1.4)], path=shuffles)
scene('panda_snuggle-a-low-loop', SNUG_REACH, asleep(LOW), 4.0, 'snug-low', 'snug-low', loop=True, fps=10)
scene('panda_snuggle-a-low-out', SNUG_REACH, seat([(0, LOW), (0.25, dict(happy=0.0, lid_l=1.0, lid_r=0.2)), (0.58, but(between(SIT, LOW, 0.45), happy=0.0, lid_l=0.2, lid_r=0.0, hpitch=4.0)), (0.88, but(SIT, hyaw=34.0, hpitch=-3.0, look=(3.0, 0.0))),
                                                  (1.08, dict(hpitch=-7.0, head=(3, 133, 23))), (1.26, dict(hpitch=9.0, head=(0, 139, 16), lid_l=1.0, lid_r=1.0, happy=1.0)), (1.6, SIT)]), 1.6, 'snug-low', 'sit', fps=15)
scene('panda_snuggle-b-in', SNUG_REACH, seat([
    (0, SIT), (0.3, dict(hyaw=30.0, look=(4.0, 0.0))), (0.8, dict(wide=1.06)), (1.2, dict(hyaw=6.0, look=(1.0, 0.0), wide=1.0)), (1.85, dict(hyaw=2.0, look=(3.0, 0.0))), (2.05, dict(lean=-4.0, hip=(0, 45, -14), chest=(-3, 92, 0), head=(-5, 134, 17), hroll=-4.0, wide=1.08)),
    (2.6, dict(B_SNUG, lid_l=0.3, lid_r=0.3, happy=0.0)), (3.0, dict(lid_l=0.5, lid_r=0.5)), (3.4, B_SNUG)], over=breathe(1.7, 1.4, 1.2)), 3.4, 'sit', 'snug-b', fps=15)
scene('panda_snuggle-b-loop', SNUG_REACH, asleep(B_SNUG, 0.8, 'back'), 4.0, 'snug-b', 'snug-b', loop=True, fps=10)
scene('panda_snuggle-b-fire-in', SNUG_REACH, seat([(0, B_SNUG), (0.25, dict(happy=0.0, lid_l=0.4, lid_r=0.4)), (0.8, B_FIRE)]), 0.8, 'snug-b', 'snug-b-fire', fps=15)
scene('panda_snuggle-b-fire', SNUG_REACH, lambda t: add(asleep(B_FIRE, 0.8, False)(t), blink(1.2)(t)), 4.0, 'snug-b-fire', 'snug-b-fire', loop=True, fps=10)
scene('panda_snuggle-b-fire-out', SNUG_REACH, seat([(0, B_FIRE), (0.4, dict(lid_l=0.8, lid_r=0.8, hyaw=-8.0)), (0.8, B_SNUG)]), 0.8, 'snug-b-fire', 'snug-b', fps=15)
scene('panda_snuggle-b-out', SNUG_REACH, seat([(0, B_SNUG), (0.4, dict(happy=0.0, lid_l=0.2, lid_r=0.2)), (0.8, but(SIT, hyaw=30.0, look=(3.0, 0.0))), (1.2, {}), (1.6, SIT)], over=blink(1.0)), 1.6, 'snug-b', 'sit', fps=15)
