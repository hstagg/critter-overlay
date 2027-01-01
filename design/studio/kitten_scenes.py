"""The kitten's halves of its scenes with others (the shared beats: shared-scene-beats.md in the notes; times are its).

`<scene>-a` is the one that walked over and `-b` the one that waited; both are drawn facing right. A clip's `reach` is how
far its origin stands from the line half way between the two, so the game puts two critters reach + reach apart.
"""
import math

import kit as K
from kit_act import brisk, act, add, blink, both, bump, hold
from kit_out import Clip, mix
from kitten_clips import ALMOST_UP, COIL, HALF_ROUND, RUMP_UP, TAIL, W0, but, planted, shaking, slit, springing, wiggling
from kitten_model import LOOKS, SIT, STAND, model  # noqa: F401  (kit_out reads LOOKS here)
from kitten_poses import BOW, CROUCH, LAUNCH
from transition import steady

SPECIES, USES = 'kitten', ('kitten_model',)
POSES, CLIPS, REACH = dict(stand=STAND, sit=SIT, walk=W0), {}, {}
TAU = 2 * math.pi
LINE_Y = 95.0


def scene(name, reach, pose, T, a=None, b=None, **k):
    CLIPS[name], REACH[name] = Clip(slit(brisk(pose), T), T, a, b, note=f'reach {reach}', **k), reach


def nose(p):
    return K.camera() @ model(p).record['anchors']['mouth']


def put(p, x, y=LINE_Y):
    """The same pose with its nose at (x, y): the head goes most of the way and the chest and hips lean after it."""
    p = dict(p)
    for _ in range(4):
        n = nose(p)
        d = K.rot(p['yaw']).T @ K.v3(x - n[0], (y - n[1]) / math.cos(math.radians(K.CAM_PITCH)), 0)
        for k, f in (('head', 1.0), ('chest', 0.30), ('hip', 0.10)):
            p[k] = tuple(v + f * e for v, e in zip(p[k], d))
    return p


def rooted(p, base=SIT):
    """The same pose with its feet left where `base` has them, though the body has turned."""
    p, d = dict(p), p['yaw'] - base['yaw']
    for f, sd in (('fl', 1), ('fr', -1), ('bl', 1), ('br', -1)):
        p[f], p[f + '_w'] = tuple(float(v) for v in K.rot(d).T @ K.v3(base[f])), base[f + '_w'] - sd * d
    return p


FACE = dict(hyaw=64.0, hpitch=2.0)                                       # nose to nose: nearly side-on, for a moment
A_IN = but(STAND, chest=(0, 60, 40), hip=(0, 61, -26), head=(0, 124, 66), tail=(30, 44, 56, 50), **FACE)
B_IN = rooted(but(SIT, yaw=26.0, chest=(0, 72, 12), head=(6, 136, 34), chest_w=8.0, look=(2.0, 0.0), **FACE))

# --- sniff: a hello by nose -------------------------------------------------------------------------------------------------
RA, RB = 142.0, 112.0
SNIFFS = lambda *ts: lambda t: dict(hpitch=4 * sum(bump(t, q, q + 0.18) for q in ts), head=(0, 1.6 * sum(bump(t, q, q + 0.18) for q in ts), 0),
                                    breath=sum(bump(t, q, q + 0.18) for q in ts))
DIPS = lambda *ts: lambda t: (lambda v: dict(hpitch=-5 * v, head=(0, -4 * v, 7 * v), chest=(0, -1 * v, 2 * v), ear_l=4 * v, ear_r=4 * v, breath=v))(sum(bump(t, q, q + 0.20) for q in ts))
near, short = put(A_IN, RA - 1), put(A_IN, RA - 12)                       # three sniffs just short of the line, then the touch
scene('sniff-a', RA, act(2.4, [(0, STAND), (0.14, dict(hyaw=40.0, look=(3.0, 0.0), ear_l=8.0, ear_r=8.0)), (0.44, but(short, ear_l=8.0, ear_r=8.0)), (1.16, {}), (1.36, but(near, ear_l=8.0, ear_r=8.0)), (1.56, {}),
                               (1.8, but(STAND, head=(0, 138, 50), hyaw=30.0, hpitch=8.0, tail=(48, 72, 86, 50), lid_l=1.0, lid_r=1.0, happy=1.0)), (2.05, {}), (2.4, STAND)],
                         lag=TAIL, over=DIPS(0.46, 0.70, 0.94)), 2.4, 'stand', 'stand', fast=[(0.1, 2.05)])
scene('sniff-b', RB, act(2.6, [(0, SIT), (0.12, dict(look=(5.0, 0.0))), (0.4, dict(yaw=14.0, hyaw=38.0, look=(3.0, 0.0), ear_l=8.0, ear_r=8.0)),
                               (0.7, dict(yaw=10.0, hyaw=40.0, head=(-7, 142, 18), chest=(-3, 73, 4), hroll=-5.0, wide=1.08, ear_l=-10.0, ear_r=-10.0)), (1.05, {}),
                               (1.5, but(put(B_IN, RB - 1), ear_l=4.0, ear_r=4.0)), (1.8, {}), (2.02, but(SIT, yaw=6.0, hyaw=14.0, hroll=4.0, lid_l=1.0, lid_r=1.0, happy=1.0)), (2.3, dict(hroll=3.0)), (2.6, SIT)],
                         lag=TAIL, over=both(blink(0.95), SNIFFS(1.55))), 2.6, 'sit', 'sit', fast=[(0.1, 0.72), (0.9, 2.05)])

# --- stare: who blinks first -------------------------------------------------------------------------------------------------
SA = put(but(STAND, hyaw=60.0, hpitch=-6.0, lid_l=0.17, lid_r=0.17, chest=(0, 50, 36), hip=(0, 62, -28), head=(0, 108, 62), wide=1.14, ear_l=10.0, ear_r=10.0, look=(3.0, 0.0), tail=(10, 14, 20, 40)), RA - 22, 82)
SB = put(rooted(but(SIT, yaw=26.0, chest=(0, 68, 14), head=(4, 128, 34), hyaw=60.0, hpitch=-5.0, lid_l=0.17, lid_r=0.17, wide=1.14, ear_l=10.0, ear_r=10.0, look=(3.0, 0.0))), RB - 20, 86)
POSES.update({'stare-a': SA, 'stare-b': SB})


def creeping(d):
    def f(t):
        v = 0.5 - 0.5 * math.cos(TAU * t)
        q = 0.8 * math.sin(TAU * 9 * t) * bump(t, 0.35, 0.85)              # straining
        return dict(head=(0, q, 7 * v), chest=(0, 0, 3 * v), hpitch=-2 * v, tail=(0, 0, 6 * bump(t, d, d + 0.3), 26 * bump(t, d, d + 0.3)), ear_r=-14 * bump(t, d + 0.35, d + 0.52))
    return f


scene('stare_contest-a-in', RA, act(0.6, [(0, STAND), (0.12, dict(hyaw=40.0, wide=1.06)), (0.6, SA)], lag=TAIL), 0.6, 'stand', 'stare-a', fps=30)
scene('stare_contest-a-loop', RA, lambda t: add(dict(SA), creeping(0.10)(t)), 1.0, 'stare-a', 'stare-a', loop=True)
scene('stare_contest-a-out', RA, act(1.4, [(0, SA), (0.5, {}), (0.8, but(STAND, chest=(0, 69, 30), chest_p=12.0, head=(0, 144, 46), hyaw=30.0, hpitch=12.0, lid_l=1.0, lid_r=1.0, happy=1.0,
                                                                         tail=(56, 80, 88, 40))), (1.12, {}), (1.4, STAND)], lag=TAIL), 1.4, 'stare-a', 'stand', fast=[(0.48, 0.82), (1.1, 1.36)])
scene('stare_contest-b-in', RB, act(0.6, [(0, SIT), (0.12, dict(look=(4.0, 0.0), hyaw=20.0)), (0.6, SB)], lag=TAIL), 0.6, 'sit', 'stare-b', fps=30)
scene('stare_contest-b-loop', RB, lambda t: add(dict(SB), {**creeping(0.30)(t), 'lid_l': 0.09 * bump(t, 0.55, 0.70), 'lid_r': 0.09 * bump(t, 0.72, 0.87)}), 1.0, 'stare-b', 'stare-b', loop=True)
scene('stare_contest-b-out', RB, act(1.4, [(0, SB), (0.14, dict(wide=1.0, lid_l=1.0, lid_r=1.0, head=(3, 128, 28))), (0.24, dict(hyaw=52.0)), (0.38, dict(yaw=16.0, hyaw=12.0, hpitch=-3.0, head=(1, 131, 26))),
                                           (0.52, but(SIT, yaw=8.0, hyaw=-26.0, hpitch=2.0, look=(-4.0, -3.0), lid_l=1.0, lid_r=1.0)), (0.62, dict(lid_l=0.1, lid_r=0.1)), (0.78, dict(lid_l=0.0, lid_r=0.0)), (1.4, SIT)], lag=TAIL,
                                     over=shaking(1.4, 0.84, 1.24, 0.6)), 1.4, 'stare-b', 'sit', fast=[(0.0, 1.24)])

# --- play bow ----------------------------------------------------------------------------------------------------------------
RP = 166.0
HAPPY = dict(lid_l=0.16, lid_r=0.16, happy=1.0, mouth=0.5, hpitch=8.0, hyaw=38.0, ear_l=8.0, ear_r=8.0)


def wagging(a, b):
    return lambda t: dict(tail_w=tuple(k * hold(t, a, b, 0.1) * math.sin(TAU * 3.4 * (t - a) - d) for k, d in ((8, 0), (18, 0.6), (28, 1.2), (36, 1.8))),
                          hip_w=7 * hold(t, a, b, 0.1) * math.sin(TAU * 3.4 * (t - a) + 0.5))


def bounce(m, w=0.30, h=26.0):
    return lambda t: (0.0, h * max(0.0, math.sin(math.pi * (t - m + w / 2) / w)) if abs(t - m) < w / 2 else 0.0)


def all_feet(P, m, w=0.30, tuck=5.0):
    return {f: [(m - w / 2, m + w / 2, [(m, (P[f][0], tuck, P[f][2]), -18)])] for f in ('fl', 'fr', 'bl', 'br')}


PB = but(BOW, **HAPPY)
SQ = dict(hip=(0, 52, -33), chest=(0, 52, 30), head=(0, 114, 52), fat=1.05, mouth=0.3)
bow_a = all_feet(STAND, 1.5)
bow_a['fr'] = [(0.10, 0.34, 6), (0.92, 1.12, 6)] + bow_a['fr']
bow_a['fl'] = [(0.18, 0.42, 6), (0.98, 1.18, 6)] + bow_a['fl']
scene('play_bow-a', RP, act(2.2, [(0, STAND), (0.12, dict(hip=(0, 64, -34), chest=(0, 64, 28), head=(0, 136, 46), hyaw=38.0)), (0.5, PB), (0.88, {}), (1.12, but(STAND, mouth=0.4, hyaw=38.0, happy=1.0, lid_l=0.12, lid_r=0.12)),
                                  (1.32, SQ), (1.5, but(STAND, hip=(0, 64, -30), chest=(0, 68, 32), head=(0, 142, 52), hyaw=38.0, mouth=0.7, happy=1.0, lid_l=0.12, lid_r=0.12, tail=(60, 78, 86, 60), ear_l=-8.0, ear_r=-8.0)),
                                  (1.72, dict(SQ, ear_l=0.0, ear_r=0.0)), (1.95, but(STAND, head=(0, 137, 51), mouth=0.0)), (2.2, STAND)],
                            bow_a, path=bounce(1.5), lag=TAIL, over=wagging(0.42, 0.95)), 2.2, 'stand', 'stand', fast=[(0.1, 1.75)], path=bounce(1.5))
UP = but(STAND, yaw=74.0)
bow_b = all_feet(STAND, 1.7)
bow_b['fr'] = [(0.26, 0.40, 9), (0.56, 0.76, 6), (1.22, 1.38, 6)] + bow_b['fr'] + [(1.84, 2.02, 5)]
bow_b['fl'] = [(0.42, 0.56, 7), (0.64, 0.84, 6), (1.28, 1.44, 6)] + bow_b['fl'] + [(1.92, 2.10, 5)]
bow_b['br'] = [(0.34, 0.52, 7)] + bow_b['br'] + [(1.88, 2.06, 5)]
bow_b['bl'] = [(0.42, 0.60, 7)] + bow_b['bl'] + [(1.84, 2.04, 5)]
scene('play_bow-b', RP, act(2.2, [(0, SIT), (0.16, dict(look=(4.0, 0.0), hyaw=20.0, wide=1.08)), (0.56, but(UP, hyaw=34.0)), (0.9, but(PB, yaw=78.0)), (1.24, {}), (1.44, but(UP, mouth=0.4, hyaw=36.0, happy=1.0, lid_l=0.12, lid_r=0.12)),
                                  (1.55, dict(SQ, hyaw=36.0)), (1.7, but(UP, hip=(0, 64, -30), chest=(0, 68, 32), head=(0, 142, 52), hyaw=36.0, mouth=0.7, happy=1.0, lid_l=0.12, lid_r=0.12, tail=(60, 78, 86, 60))),
                                  (1.90, but(UP, hip=(0, 54, -28), hip_p=10.0, chest=(0, 60, 22), chest_p=20.0, head=(0, 124, 40), hyaw=22.0, mouth=0.2, yaw=50.0)), (2.2, SIT)],
                            bow_b, path=bounce(1.7, 0.26, 22), lag=TAIL, over=wagging(0.86, 1.3)), 2.2, 'sit', 'sit', fast=[(0.2, 2.1)], path=bounce(1.7, 0.26, 22))

# --- one washes the other -----------------------------------------------------------------------------------------------------
RG, RGB = 104.0, 122.0
GA = put(but(A_IN, hyaw=60.0, hpitch=-3.0, lid_l=1.0, lid_r=1.0), RG + 23, 96)
GB = rooted(but(SIT, yaw=12.0, chest=(3, 72, 8), head=(4, 137, 26), hyaw=6.0, hroll=-13.0, lid_l=1.0, lid_r=1.0, happy=1.0, ear_l=-6.0, ear_r=-10.0))
POSES.update({'groom-a': GA, 'groom-b': GB})


def lick(t):
    """0 up to 1, slowly, and quickly back: the drag of a tongue."""
    return sum(float(K.ease((t - a) / 0.26) - K.ease((t - a - 0.26) / 0.14)) for a in (0.08, 0.52))


def washing(t):
    v = lick(t)
    out = sum(hold(t, a - 0.04, a + 0.32, 0.07) for a in (0.08, 0.52))
    look = hold(t, 1.06, 1.40, 0.10)                                       # two licks, then a look at how it is going
    return dict(tongue=min(1.0, out), head=(0, 24 * v, -4 * v - 5 * look), chest=(0, 4 * v, 0), hpitch=11 * v, lid_l=-0.95 * look, lid_r=-0.95 * look, ear_l=6 * look, ear_r=6 * look)


def leaning(t):
    v = lick(max(0.0, t - 0.07))
    return dict(head=(-4 * v, 2.5 * v, 0), hroll=-6 * v, chest=(-2 * v, 0, 0), lean=1.5 * v, ear_l=-26 * v)


scene('mutual_groom-a-in', RG, act(0.6, [(0, STAND), (0.12, dict(hyaw=40.0)), (0.6, GA)], lag=TAIL), 0.6, 'stand', 'groom-a')
scene('mutual_groom-a-loop', RG, lambda t: add(dict(GA), washing(t)), 1.6, 'groom-a', 'groom-a', loop=True, fast=[(0.0, 1.0)])
scene('mutual_groom-a-out', RG, act(0.6, [(0, GA), (0.2, dict(lid_l=0.2, lid_r=0.2)), (0.6, STAND)], lag=TAIL), 0.6, 'groom-a', 'stand')
scene('mutual_groom-b-in', RGB, act(0.6, [(0, SIT), (0.16, dict(look=(4.0, 0.0))), (0.6, GB)], lag=TAIL), 0.6, 'sit', 'groom-b')
scene('mutual_groom-b-loop', RGB, lambda t: add(dict(GB), leaning(t)), 1.6, 'groom-b', 'groom-b', loop=True, fast=[(0.0, 1.07)])
scene('mutual_groom-b-out', RGB, act(0.6, [(0, GB), (0.25, dict(hroll=-4.0)), (0.6, SIT)], lag=TAIL), 0.6, 'groom-b', 'sit')

# --- side by side, leaning ------------------------------------------------------------------------------------------------------
RT, CLOSER = 180.0, 78.0                                                 # A comes this much nearer as it sits; B shuffles 6
DOZE = dict(lid_l=1.0, lid_r=1.0, hpitch=1.0)
TA = but(SIT, lean=-7.0, chest=(6, 72, 7), head=(17, 135, 25), hroll=13.0, tail_w=(62, 78, 82, 70), **DOZE)       # leaning to its right on the screen
TB = but(TA, tail_w=tuple(-v for v in TA['tail_w']), lid_l=0.0, lid_r=0.0)
POSES.update({'together-a': TA, 'together-b': but(TA, tail_w=TB['tail_w'])})
come = lambda t: (CLOSER * float(K.ease(t / 0.95)), 0.0)


def dozing(P, first, more):
    """One slow breath, starting at `first`, and one small thing: two that lean together do not breathe as one."""
    def f(t):
        v = float(K.ease((t - first) / 1.0)) * (1 - float(K.ease((t - first - 1.0) / 1.1)))
        return add(dict(P), both(lambda t: dict(breath=v, chest=(0, 2.5 * v, 0), head=(0, 5.5 * v, 0), hroll=-1.2 * v), more)(t))
    return f


scene('sit_together-a-in', RT, act(1.6, [(0, STAND), (0.35, dict(hyaw=22.0, hip=(0, 61, -32), chest=(0, 63, 31), head=(0, 133, 51))),
                                         (0.75, dict(yaw=36.0, hyaw=8.0, hip=(0, 52, -24), hip_p=24.0, chest=(0, 70, 16), chest_p=36.0, head=(0, 137, 36), tail=(10, 34, 50, 50), tail_w=(20, 30, 36, 40),
                                                     fl=(18, 0, 34), fr=(-18, 0, 36), bl=(36, 0, -12), br=(-38, 0, -6), bl_w=18.0, br_w=18.0)),
                                         (1.0, but(SIT, hip=(0, 44, -16), head=(2, 136, 25))), (1.28, but(TA, lid_l=0.2, lid_r=0.2, hroll=15.0, press=0.03, head=(19, 133, 25), ear_l=-8.0)), (1.6, TA)],
                                   dict(br=[(0.0, 0.18, 8), (0.36, 0.56, 8), (0.80, 0.96, 5)], fr=[(0.12, 0.30, 9), (0.48, 0.68, 8), (0.86, 1.02, 5)], bl=[(0.2, 0.38, 8), (0.56, 0.76, 8), (0.92, 1.08, 5)],
                                        fl=[(0.30, 0.48, 9), (0.66, 0.84, 8), (0.96, 1.10, 5)]), path=come, lag=TAIL), 1.6, 'stand', 'together-a', fps=30, path=come)
scene('sit_together-a-loop', RT - CLOSER, dozing(TA, 0.0, lambda t: dict(ear_r=-26 * bump(t, 2.35, 2.6))), 3.0, 'together-a', 'together-a', loop=True, fps=10)
back = lambda t: (-CLOSER * float(K.ease((t - 0.3) / 0.6)), 0.0)
scene('sit_together-a-out', RT - CLOSER, act(1.1, [(0, TA), (0.24, but(SIT, lid_l=0.2, lid_r=0.2)), (0.45, dict(RUMP_UP, lid_l=0.0, lid_r=0.0)), (0.69, HALF_ROUND), (0.91, ALMOST_UP), (1.1, STAND)],
                                             dict(bl=[(0.22, 0.36, 6), (0.48, 0.63, 5)], br=[(0.30, 0.44, 6), (0.69, 0.85, 7)], fl=[(0.41, 0.57, 8), (0.79, 0.93, 6)],
                                                  fr=[(0.51, 0.67, 8), (0.87, 1.03, 7)]), path=back, lag=TAIL), 1.1, 'together-a', 'stand', fps=30, path=back)
nearer = lambda t: (6 * float(K.ease((t - 0.78) / 0.24)), 0.0)
TB2 = POSES['together-b']
scene('sit_together-b-in', RT - CLOSER + 6, act(1.6, [(0, SIT), (0.2, dict(hyaw=26.0, look=(4.0, 0.0))), (0.7, dict(hyaw=18.0)), (0.9, but(SIT, tail_w=(20, 20, 10, 0), hip=(0, 50, -16), chest=(2, 75, 6), hyaw=6.0)), (1.10, dict(lid_l=0.0, lid_r=0.0)), (1.30, but(TB2, hroll=15.5, press=0.03, head=(19, 133, 25), lid_l=0.3, lid_r=0.3, ear_l=-8.0)), (1.6, TB2)],
                                                {f: [(0.76 + i * 0.05, 0.92 + i * 0.05, 4)] for i, f in enumerate(('fl', 'bl', 'fr', 'br'))}, path=nearer, lag=TAIL), 1.6, 'sit', 'together-b', path=nearer, fast=[(0.9, 1.4)])
scene('sit_together-b-loop', RT - CLOSER, dozing(TB2, 0.85, lambda t: dict(hroll=3.5 * bump(t, 2.6, 2.98) + 0 * t, tail_w=(0, 0, -8 * bump(t, 0.1, 0.8), -22 * bump(t, 0.1, 0.8)))), 3.0, 'together-b', 'together-b', loop=True, fps=10)
away = lambda t: (-6 * float(K.ease((t - 0.5) / 0.24)), 0.0)
scene('sit_together-b-out', RT - CLOSER, act(1.0, [(0, TB2), (0.36, dict(lid_l=0.2, lid_r=0.2, hroll=4.0)), (0.6, but(SIT, tail_w=(20, 20, 10, 0))), (1.0, SIT)],
                                             {f: [(0.46 + i * 0.05, 0.62 + i * 0.05, 4)] for i, f in enumerate(('fr', 'br', 'fl', 'bl'))}, path=away), 1.0, 'together-b', 'sit', path=away)


# --- the panda's snuggle: it shuffles up, leans, and falls asleep on you ---------------------------------------------------------------
# panda_snuggle-a (panda_scenes.py) shuffles at 0.62 and 1.12 and its weight comes over from 2.05 to 2.40. The kitten is the small one:
# it watches it come, is tipped over by it, thinks about that, and leans back in.
RS = 104.0
SNUG = but(TB2, lean=-6.0, head=(15, 131, 25), hroll=11.0, hpitch=2.0, chest=(5, 70, 7), happy=1.0, lid_l=1.0, lid_r=1.0, ear_l=-6.0, ear_r=-4.0, tail_w=(34, 40, 30, 12))
POSES['snug'] = SNUG
SQUASHED = but(SIT, lean=6.0, head=(-13, 129, 24), hroll=-9.0, press=0.05, chest=(-6, 70, 6), hyaw=8.0, ear_l=12.0, ear_r=6.0, lid_l=0.0, lid_r=0.0, wide=1.12, look=(3.0, 2.0), tail_w=(-10, -6, 6, 16))
scene('panda_snuggle-b-in', RS, act(3.4, [(0, SIT), (0.30, dict(look=(4.0, 0.0), ear_l=6.0)), (0.52, dict(hyaw=30.0, look=(2.0, 1.0), ear_l=8.0, ear_r=8.0)), (0.90, dict(head=(-2, 139, 23), hpitch=-4.0, look=(2.0, 3.0))), (1.30, dict(head=(-4, 140, 21), wide=1.08)),
                                          (1.62, dict(hyaw=24.0, hpitch=-7.0, look=(1.0, 4.0))), (2.12, {}), (2.42, SQUASHED), (2.62, but(SQUASHED, head=(-9, 132, 24), hroll=-5.0, press=0.02)), (2.84, dict(hyaw=0.0, look=(0.0, 0.0), wide=1.0)),
                                          (3.16, but(SNUG, head=(17, 129, 25), hroll=13.0, press=0.03, lid_l=0.6, lid_r=0.6)), (3.4, SNUG)], lag=TAIL, over=blink(1.46)), 3.4, 'sit', 'snug', fast=[(2.0, 2.7)])
scene('panda_snuggle-b-loop', RS, dozing(SNUG, 0.5, lambda t: dict(head=(3 * bump(t, 1.95, 2.95), -2 * bump(t, 1.95, 2.95), 0), hroll=4 * bump(t, 1.95, 2.95), tail_w=(0, 4 * bump(t, 3.0, 3.8), 14 * bump(t, 3.0, 3.8), 26 * bump(t, 3.0, 3.8)))),
      4.0, 'snug', 'snug', loop=True, fps=10)
scene('panda_snuggle-b-out', RS, act(1.6, [(0, SNUG), (0.40, dict(happy=0.0, lid_l=0.3, lid_r=0.3, hroll=7.0)), (0.80, but(SIT, hyaw=28.0, look=(3.0, 1.0), head=(3, 137, 25))), (1.15, dict(happy=0.0, look=(1.0, 0.0))), (1.6, SIT)], lag=TAIL, over=blink(1.0)), 1.6, 'snug', 'sit')


# --- bump! ------------------------------------------------------------------------------------------------------------------------
HIT, OFF_ = 0.10, 0.24                                                   # heads touch; heads part


def dazed(a, b, side):
    """Two slow swings of the head, dying away."""
    def f(t):
        u = min(1.0, max(0.0, (t - a) / (b - a)))
        w = lambda d: math.sin(TAU * 2 * max(0.0, u - d)) * (1 - u) ** 0.6 * side if u > d else 0.0
        return dict(hyaw=-13 * w(0), hroll=5 * w(0.05), ear_l=9 * w(0.12), ear_r=-9 * w(0.12))
    return f


def bumped(up, high, late, side):
    """up, high: how long the hop back takes, and how high."""
    land = OFF_ + up

    def back_(t):
        if t < OFF_:
            return (-16 + 22 * min(1.0, t / HIT) + 11 * float(K.ease((t - HIT) / (OFF_ - HIT))), 0.0)
        return (17 - 51 * float(K.ease((t - OFF_ + 0.06) / (up + 0.10))), high * math.sin(math.pi * (t - OFF_) / up) if t < land else 0.0)
    mid = OFF_ + up / 2
    feet = {f: [(OFF_, land, [(mid, (STAND[f][0] * 1.2, 11, STAND[f][2] + (34 if f[0] == 'f' else 20)), 30 if f[0] == 'f' else 14)])] for f in ('fl', 'fr', 'bl', 'br')}
    if late:                                                               # this one staggers a step
        feet['br'].append((land + 0.10, land + 0.28, 8))
        feet['fr'].append((land + 0.20, land + 0.38, 9))
    A0 = but(W0, hyaw=46.0, wide=1.0)
    return act(1.6, [(0, A0), (HIT - 0.04, {}), (HIT, dict(lid_l=1.0, lid_r=1.0, tight=1.0)), (OFF_ - 0.04, but(STAND, hyaw=46.0, head=(0, 131, 50), chest=(0, 62, 32), hip=(0, 63, -28), lid_l=1.0, lid_r=1.0, press=0.13, tight=1.0, fat=1.05, ear_l=-22.0,
                                                                                         ear_r=-22.0, tail=(60, 80, 90, 90))),
                     (mid, but(STAND, hip=(0, 62, -28), chest=(0, 72, 24), chest_p=24.0, head=(0, 146, 32), hyaw=42.0, hpitch=16.0, wide=1.15, ear_l=-14.0, ear_r=-14.0, tail=(20, 60, 90, 90))),
                     (land + 0.07, but(STAND, hip=(0, 45, -34), chest=(0, 53, 24), chest_p=16.0, head=(0, 116, 38), hyaw=40.0, wide=1.2, fat=1.04, ear_l=-10.0, ear_r=-10.0)),
                     (0.92 + late, but(STAND, wide=1.12, hyaw=36.0, hroll=4.0 * side)), (1.6, STAND)], feet, path=back_, lag=dict(tail=0.05, ear_l=0.03, ear_r=0.03),
               over=both(dazed(0.76 + late, 1.24 + late, side), blink(1.32 + late))), back_


for h, a in (('a', (0.40, 24, 0.0, 1)), ('b', (0.32, 15, 0.14, -1))):
    f, g = bumped(*a)
    scene('bump-' + h, 140.0, f, 1.6, None, 'stand', fps=30, path=g)

# --- the tussle: two kittens crouch, wiggle, spring together and box, up on their hind legs ----------------------------------------------
RK = 168.0
CROUCHED = planted(but(CROUCH, look=(3.0, 0.0)), STAND)
BOX = but(STAND, yaw=78.0, hip=(0, 56, -4), hip_p=52.0, chest=(0, 98, 22), chest_p=64.0, belly=2.0, head=(-4, 163, 12), hyaw=42.0, hpitch=9.0, fl=(18, 100, 88), fr=(-30, 90, 90),
          fl_p=10.0, fr_p=10.0, bl=(30, 0, 32), br=(-28, 0, -28), bl_w=14.0, br_w=14.0, tail=(-10, 6, 30, 60), tail_w=(0, 0, 0, 0), mouth=0.7, happy=1.0, lid_l=0.14, lid_r=0.14, ear_l=-16.0,
          ear_r=-16.0)


def boxing(up, mine, theirs):
    """Two quick pats and a big one, then the other's turn: hit, it sits down with a bump, and gets up again. mine, theirs: when each turn starts."""
    def tap(t, m, d=0.12):
        return bump(t, m - d / 2, m + d / 2)

    def f(t):
        u = t - up
        a, b, wind, big = tap(u, mine + 0.08), tap(u, mine + 0.23), bump(u, mine + 0.30, mine + 0.52), bump(u, mine + 0.44, mine + 0.70)
        hit, small = hold(u, theirs + 0.56, theirs + 1.06, 0.13, 0.26), tap(u, theirs + 0.11) + tap(u, theirs + 0.27)
        guard = hold(u, theirs + 0.34, theirs + 0.72, 0.12, 0.12)               # its paw drops as the big one comes, so that the blow is seen
        happy = 0.86 * max(hold(u, theirs + 0.52, theirs + 0.92, 0.06), hold(u, mine + 0.50, mine + 0.70, 0.06))
        lean, give = max(tap(u, mine + 0.10, 0.26), tap(u, mine + 0.25, 0.26)), max(tap(u, theirs + 0.15, 0.26), tap(u, theirs + 0.31, 0.26))
        return dict(fr=(-20 * wind - 6 * hit, 14 * a - 24 * wind + 22 * big - 14 * hit - 30 * guard, 20 * a - 68 * wind + 36 * big - 46 * hit - 30 * guard), fl=(12 * hit, 14 * b - 8 * wind - 16 * hit + 8 * small - 14 * big, 20 * b - 14 * wind - 26 * big - 48 * hit + 8 * small),
                    head=(0, -2 * lean - 5 * big - 27 * hit, 11 * lean - 20 * wind + 18 * big - 34 * hit - 8 * give), chest=(0, -24 * hit, 6 * lean - 15 * wind + 14 * big - 34 * hit - 5 * give),
                    hip=(0, -24 * hit, 2 * lean - 5 * wind + 5 * big - 22 * hit - give), hip_p=-14 * hit, chest_p=6 * hit, hpitch=5 * hit - 4 * big,
                    hroll=4 * wind - 5 * big + 5 * hit, chest_w=-10 * wind + 12 * big, lid_l=happy, lid_r=happy, ear_l=-12 * hit, ear_r=-12 * hit,
                    tail_w=(8 * (big - hit), 14 * (big - hit), 20 * (wind - hit), 30 * (wind - hit)), tail=(0, 0, 12 * hit, 20 * hit))
    return f


def tussle(first, start, T=4.86):
    """first: how long after the start this one crouches."""
    d = first
    crouch, spring, up, down = 0.50 + d, 1.40 + d / 2, 1.66 + d / 3, 3.86 + d / 3
    P0 = SIT if start == 'sit' else STAND
    wag, over_, tread = wiggling(crouch + 0.06, (0.22, 0.18, 0.14, 0.12), 0.9)
    knock = 1.70 + (1.05 if P0 is STAND else 0.02) + 0.57                   # when the other's big one lands on this one: half a step back
    way = lambda t: (62 * float(K.ease((t - spring) / (up - spring))) - 62 * float(K.ease((t - down) / 0.34)) - 12 * hold(t, knock, knock + 0.52, 0.12, 0.3), 0.0)
    keys = [(0, P0), (0.14 + d, dict(look=(4.0, 0.0), wide=1.12, hyaw=40.0 if P0 is STAND else 26.0)), (crouch, CROUCHED), (spring - 0.16, {}),
            (spring, but(CROUCHED, hip=(0, 48, -52), chest=(0, 38, -4), head=(0, 87, 58), fat=1.03, ear_l=-6.0, ear_r=-6.0, lid_l=0.0, lid_r=0.0)), (up, BOX), (down, {}),
            (down + 0.30, but(STAND, hip=(0, 54, -34), chest=(0, 52, 28), head=(0, 114, 48), mouth=0.4, happy=1.0, lid_l=0.2, lid_r=0.2, fat=1.04)), (T - 0.36, dict(lid_l=1.0, lid_r=1.0)), (T - 0.14, but(P0, mouth=0.3, lid_l=1.0, lid_r=1.0, happy=1.0)), (T, P0)]
    turning = [(0.06 + d, 0.26 + d, 7), (0.30 + d, crouch, 6)] if P0 is SIT else [(0.14 + d, crouch - 0.06, 6)]
    settle_ = [(down + 0.34, down + 0.48, 7)] if P0 is SIT else []
    late = lambda rows, k: [(a + k, b + k, h) for a, b, h in rows]
    back = [(knock, knock + 0.12, 7), (knock + 0.30, knock + 0.46, 7)]
    shuffle = [(up + (1.30 if P0 is SIT else 0.36), up + (1.44 if P0 is SIT else 0.50), 6)]                   # a small step for balance while it bats
    steps = dict(fr=turning + [(spring, down + 0.26, [(up, BOX['fr'], 30), (down, BOX['fr'], 30)])] + settle_,
                 fl=late(turning, 0.05) + [(spring + 0.02, down + 0.29, [(up, BOX['fl'], 30), (down, BOX['fl'], 30)])] + late(settle_, 0.14),
                 br=[(0.20 + d, crouch + 0.02, 6)] + tread['br'] + [(spring + 0.06, up, 9)] + sorted(back + shuffle) + [(down + 0.05, down + 0.26, 7)] + late(settle_, 0.05),
                 bl=[(0.24 + d, crouch + 0.05, 6)] + tread['bl'] + [(spring + 0.09, up + 0.03, 9)] + late(back, 0.06) + [(down + 0.09, down + 0.29, 7)] + late(settle_, 0.10))
    f = act(T, keys, steps, path=way, lag=dict(tail=0.06, ear_l=0.04, ear_r=0.04), over=both(wag, boxing(1.70, *((0.02, 1.05) if P0 is STAND else (1.05, 0.02)))))
    return f, way, [(crouch, down + 0.90)]


for h, first, start in (('a', 0.0, 'stand'), ('b', 0.14, 'sit')):
    f, g, quick = tussle(first, start)
    scene('kitten_tussle-' + h, RK, f, 4.86, start, start, fast=quick, path=g)

# --- the near miss: it stalks a rabbit, which is gone before it lands ---------------------------------------------------------------------
STALK = but(CROUCH, yaw=80.0, hip=(0, 62, -40), hip_p=-8.0, chest=(0, 44, 24), head=(0, 92, 70), tail=(6, 0, 6, 30), hyaw=40.0, wide=1.15, look=(3.0, 0.0), fr=(-30, 0, 64), fl=(28, 0, 46), bl=(24, 0, -58), br=(-24, 0, -34))
CR, LEAP0, LEAP1, NEARLY, DOWN = 62.0, 2.52, 2.66, 3.04, 3.20
END_X = CR + 190.0


def stalking(t):
    if t < LEAP0:
        return (CR * min(1.0, max(0.0, (t - 0.55) / 0.95)), 0.0)
    if t < LEAP1:
        return (CR + 27 * ((t - LEAP0) / (LEAP1 - LEAP0)) ** 2, 0.0)
    if t < NEARLY:
        u = (t - LEAP1) / (NEARLY - LEAP1)
        return (CR + 27 + 129 * u, 58 * 4 * u * (1 - u))
    return (END_X - 34 * (1 - min(1.0, (t - NEARLY) / 0.24)) ** 2, 0.0)


gone = lambda f, t: (STAND[f][0], 0, STAND[f][2] + END_X - stalking(t)[0])
LOOKING = but(STAND, hip=(0, 63, -34), chest=(0, 56, 28), chest_p=-6.0, head=(0, 112, 60), hyaw=36.0, hpitch=-20.0, look=(2.0, -5.0), tail=(40, 60, 76, 60), ear_l=10.0, ear_r=10.0)
stalk_steps = dict(
    fr=[(0.20, 0.44, 6), (0.86, 1.10, 8), (1.34, 1.52, 7), (LEAP0, NEARLY, [(LEAP1, (-18, 62, 84), 20), (2.84, (-20, 72, 98), 16), (2.96, (-18, 26, 84), -8)]), (3.50, 4.00, [(3.64, (-30, 34, 92), 26), (3.86, (-30, 37, 92), 32)]), (4.04, 4.20, 5)],
    fl=[(0.30, 0.54, 6), (0.62, 0.86, 8), (1.10, 1.34, 8), (LEAP0, NEARLY, [(LEAP1, (18, 66, 70), 20), (2.84, (20, 76, 84), 16), (2.96, (18, 30, 70), -8)]), (4.10, 4.28, 5)],
    br=[(0.50, 0.74, 6), (0.98, 1.22, 6), (1.50, 1.64, 5), (LEAP1, DOWN, [(2.78, (-20, 20, -98), -66), (2.95, (-20, 42, -54), -50), (3.10, (-20, 30, -22), -12)])],
    bl=[(0.40, 0.62, 6), (0.74, 0.98, 6), (1.22, 1.46, 6), (LEAP1, DOWN, [(2.78, (20, 14, -108), -66), (2.95, (20, 36, -66), -50), (3.10, (20, 26, -34), -12)])])
NM_WAG, _, NM_TREAD = wiggling(1.68, (0.18, 0.16, 0.14, 0.13), 0.85)
scene('near_miss-a', 122.0, act(4.9, [
    (0, STAND), (0.16, dict(wide=1.12, hyaw=40.0, look=(3.0, 0.0), ear_l=12.0, ear_r=12.0, tail=(20, 24, 28, 40))), (0.55, STALK), (1.5, dict(tail=(0, -6, 0, 22))),
    (1.66, but(CROUCHED, tail=(0, -8, -4, 14))), (2.33, {}), (LEAP0 - 0.04, but(CROUCHED, **COIL)), (LEAP0, {}),
    (LEAP1, dict(LAUNCH, hip=(0, 60, -40), chest=(0, 92, 24), look=(3.0, 0.0), bl=(24, 0, -78), br=(-24, 0, -60))), (2.80, dict(LAUNCH, chest=(0, 84, 22), hip=(0, 64, -50), hip_p=14.0, chest_p=18.0, look=(3.0, 0.0))),
    (2.92, dict(hip=(0, 82, -36), hip_p=-16.0, chest=(0, 70, 26), chest_p=-12.0, belly=6.0, head=(0, 128, 52), hpitch=-2.0, tail=(30, 46, 50, 30))),
    (NEARLY, dict(hip=(0, 86, -26), hip_p=-26.0, chest=(0, 58, 32), chest_p=-16.0, belly=5.0, head=(0, 118, 58), hpitch=-6.0, fl=gone('fl', NEARLY), fr=gone('fr', NEARLY), tail=(50, 70, 70, 30))),
    (DOWN, dict(hip=(0, 62, -34), hip_p=-6.0, chest=(0, 42, 30), chest_p=0.0, belly=-3.0, head=(0, 90, 62), hpitch=-10.0, fat=1.05, bl=gone('bl', DOWN), br=gone('br', DOWN), tail=(30, 50, 70, 70), ear_l=4.0, ear_r=4.0)),
    (3.30, dict(chest=(0, 50, 30), head=(0, 112, 58), hyaw=47.0, hpitch=13.0, look=(4.0, 5.0), wide=1.16)), (3.42, {}),       # there it goes
    (3.60, LOOKING), (3.66, dict(head=(-2, 118, 34), hroll=12.0, hpitch=-17.0, look=(4.0, -7.0), chest=(3, 57, 20))), (3.90, {}), (4.04, but(STAND, wide=1.12, head=(0, 138, 50), hyaw=30.0, hpitch=6.0, look=(5.0, 1.0))),
    (4.24, dict(hyaw=6.0, look=(-5.0, 1.0), hroll=0.0)), (4.50, dict(hroll=9.0, look=(0.0, 0.0), wide=1.0)), (4.9, STAND)],
    stalk_steps, path=stalking, lag=dict(tail=0.05, ear_l=0.04, ear_r=0.04), over=both(NM_WAG, blink(4.38))), 4.9, 'stand', 'stand', fast=[(0.1, 4.1)], path=stalking)
CLIPS['near_miss-a'].pose = springing(springing(CLIPS['near_miss-a'].pose, LEAP0, LEAP1), NEARLY, DOWN, lambda u: 1 - (1 - u) ** 2)

# --- the hedgehog: a nose where it should not be, a leap, and a paw that thinks better of it -----------------------------------------------
RH = 142.0
SNIFF = put(but(A_IN, ear_l=8.0, ear_r=8.0), RH - 24, 84)
ARCH = but(STAND, yaw=88.0, hip=(0, 94, -34), hip_p=30.0, chest=(0, 74, 28), chest_p=-30.0, belly=48.0, head=(0, 104, 84), hyaw=34.0, hpitch=-2.0, grin=0.0, mouth=0.5, wide=1.36, puff=1.75, tail=(62, 82, 88, 84),
           fl=(16, 0, 18), fr=(-16, 0, 28), bl=(18, 0, -30), br=(-18, 0, -18), ear_l=-60.0, ear_r=-60.0)
off = lambda t: (-58 * float(K.ease((t - 0.80) / 0.30)) + 70 * float(K.ease((t - 1.62) / 0.5)) - 12 * float(K.ease((t - 2.95) / 0.4)), 34 * max(0.0, math.sin(math.pi * (t - 0.80) / 0.30)) if 0.80 < t < 1.10 else 0.0)
PAT = but(STAND, hip=(0, 53, -40), hip_p=10.0, chest=(0, 66, 26), chest_p=10.0, head=(-6, 137, 4), hyaw=30.0, hpitch=-2.0, hroll=-6.0, look=(4.0, -4.0), puff=1.2, ear_l=-10.0, ear_r=-10.0, wide=1.12, tail=(20, 34, 48, 60))
jump = {f: [(0.80, 1.10, [(0.95, (ARCH[f][0] * 1.2, 9, ARCH[f][2]), 14)])] for f in ('fl', 'fr', 'bl', 'br')}
jump['fr'] += [(1.60, 1.82, 7), (2.02, 2.86, [(2.16, (-24, 38, 84), 20), (2.26, (-24, 44, 100), 14), (2.42, (-24, 46, 102), 14), (2.48, (-24, 30, 112), -8), (2.54, (-24, 32, 112), -6), (2.62, (-30, 66, 74), 40), (2.74, (-32, 48, 66), 30)]), (3.02, 3.2, 5)]
jump['fl'] += [(1.72, 1.96, 7), (3.10, 3.28, 5)]
jump['bl'] += [(1.66, 1.90, 6), (2.98, 3.14, 5)]
jump['br'] += [(1.80, 2.04, 6), (3.06, 3.24, 5)]
scene('hedgehog_defence-b', RH, act(3.6, [
    (0, STAND), (0.14, dict(hyaw=40.0, look=(3.0, 0.0), ear_l=8.0, ear_r=8.0)), (0.50, SNIFF), (0.76, {}),
    (0.82, dict(lid_l=1.0, lid_r=1.0, ear_l=-20.0, ear_r=-20.0)), (0.88, mix(SNIFF, ARCH, 0.30)), (0.94, mix(SNIFF, ARCH, 0.72)), (1.01, ARCH), (1.12, dict(hip=(0, 84, -34), chest=(0, 64, 28), head=(0, 94, 82), belly=40.0)), (1.24, ARCH), (1.55, {}),
    (1.95, PAT), (2.26, dict(chest=(0, 64, 32))), (2.50, dict(head=(-6, 135, 2), wide=1.2, ear_l=-20.0, ear_r=-20.0)), (2.64, dict(head=(-4, 140, 14), chest=(0, 68, 24), hroll=0.0, lid_l=0.0, lid_r=0.0, ear_l=-26.0, ear_r=-26.0, wide=1.2)),
    (2.88, but(STAND, hyaw=34.0, look=(2.0, -2.0))),
    (3.0, dict(hroll=12.0, look=(0.0, 0.0), head=(0, 137, 50))), (3.28, {}), (3.6, STAND)],
    jump, path=off, lag=dict(tail=0.04, puff=0.03), over=both(SNIFFS(0.52), blink(3.12))), 3.6, 'stand', 'stand', fast=[(0.74, 1.26), (2.02, 2.9)], path=off)

for n in ('play_bow-b', 'sit_together-a-in', 'sit_together-a-out', 'kitten_tussle-a', 'kitten_tussle-b', 'near_miss-a', 'hedgehog_defence-b'):
    CLIPS[n].pose = steady(model, CLIPS[n].pose, CLIPS[n].T)                 # as much kitten all the way through as at the ends

for n, q in {'sit_together-b-out': [(0.3, 0.9)], 'kitten_tussle-a': [(0.0, 0.7)], 'kitten_tussle-b': [(0.0, 0.7)], 'play_bow-b': [(0.0, 0.2), (2.0, 2.2)], 'near_miss-a': [(0.0, 0.2), (4.0, 4.3)],
             'sit_together-b-in': [(0.0, 0.2), (0.8, 1.0)], 'hedgehog_defence-b': [(0.6, 0.9), (1.5, 2.05), (2.8, 3.1)], 'panda_snuggle-b-in': [(0.25, 0.55), (2.8, 3.3)], 'stare_contest-a-out': [(0.75, 0.95)]}.items():
    CLIPS[n].quicker(*q)                                                     # smooth.py: each of these went in steps there
