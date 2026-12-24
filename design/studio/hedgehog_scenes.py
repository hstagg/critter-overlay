"""The hedgehog's halves of its scenes with others (the beats are shared with every critter; the times are theirs).

`<scene>-a` walked over, `<scene>-b` waited; both are drawn facing right. A clip's `reach` is how far its origin stands from
the line half way between the two, so the game puts two critters reach + reach apart.
"""
import math

import kit as K
import rabhog_meet as M
from kit_act import act, blink, both, bump, hold
from kit_out import Clip
from hedgehog_clips import ALL4, CREEP, LOOKS, NOSE, PEEK, ROUND, but, go, model, shaking, sniff  # noqa: F401  (kit_out reads LOOKS and model here)
from hedgehog_model import BALL, SIT, STAND

SPECIES, USES = 'hedgehog', ('hedgehog_model',)
POSES, CLIPS, REACH = dict(stand=STAND, sit=SIT, ball=BALL, peek=PEEK), {}, {}


def scene(name, reach, pose, T, a=None, b=None, pose_=None, **k):
    if pose_:
        POSES[b] = pose_
    CLIPS[name], REACH[name] = Clip(pose, T, a, b, note=f'reach {reach}', **k), reach


# --- the kitten comes to say hello; the hedgehog is no longer in ------------------------------------------------------------------
def patted(t, a):
    """Rolled back by a paw, and back again."""
    s = t - a
    return 13 * float(K.ease(s / 0.10)) * (1 - float(K.ease((s - 0.10) / 0.34))) - 4 * bump(t, a + 0.40, a + 0.66) if s > 0 else 0.0


WARY = go(STAND, hip=(0, 35, -30), round=26.0, brow=0.30, Q=0.62, hpitch=0.0, hyaw=46.0, wide=1.12, look=(3.0, 1.5), ear_l=-20.0, ear_r=-20.0, nod=(0, -2, -5))
CROSS = but(CREEP, hyaw=46.0, hip=(0, 30, -28), Q=0.8)
JAB = lambda t: (26 * float(K.ease((t - 0.70) / 0.16)), 5 * bump(t, 0.72, 0.86))                                          # at the kitten, and it stays there: the ball ends up within reach of a paw
scene('hedgehog_defence-a', 62.0, act(3.6, [
    (0, STAND), (0.14, dict(hyaw=46.0, hpitch=7.0, look=(3.0, 1.5), ear_l=12.0, ear_r=12.0)), (0.34, WARY), (0.46, CROSS), (0.70, but(CROSS, hpitch=-20.0)),
    (0.78, but(CROSS, hpitch=-24.0, Q=1.0, brow=1.0, hip=(0, 31, -22), fat=1.05)),                                  # the prick: every quill up, and a jab forward
    (0.90, but(CREEP, yaw=80.0, hyaw=44.0, trunk=20.0, round=84.0, hood=0.8, brow=1.0, ball=0.28, hpitch=-50.0, head=(0, 34, 20), Q=0.95)), (1.00, but(ROUND, yaw=66.0, hyaw=56.0, trunk=44.0)),
    (1.09, but(BALL, ball=0.93, fat=0.96, yaw=58.0, hyaw=56.0, trunk=56.0)), (1.16, but(BALL, fat=0.93, yaw=52.0, hyaw=52.0, trunk=66.0)), (1.28, but(BALL, fat=1.04, yaw=47.0, hyaw=47.0)), (1.44, BALL),
    (2.86, {}), (2.92, but(NOSE, ball=0.94, brow=1.0, head=(0, 27, 6))), (3.10, NOSE), (3.28, {}), (3.44, PEEK), (3.6, PEEK)],
    {**{f: [(0.70, 0.86, 4), (0.88, 1.02, 2), (1.05, 3.6, 0.1)] for f in ('fl', 'fr')}, **{f: [(0.72, 0.87, 4), (0.90, 1.02, 2), (1.05, 3.6, 0.1)] for f in ('bl', 'br')}},
    over=both(lambda t: dict(trunk=patted(t, 2.24) + patted(t, 2.46), hip=(0, 0, -0.5 * (patted(t, 2.24) + patted(t, 2.46))), Q=0.12 * bump(t, 2.48, 2.8) - 0.10 * bump(t, 1.6, 2.1), fat=0.03 * bump(t, 1.5, 2.1)),
              sniff((0.12, 0.40)), sniff((3.10, 3.36), up=3.0)), path=JAB), 3.6, 'stand', 'peek', path=JAB)


# --- the scenes any two share: rabhog_meet.py has the times. It is low: standing, its nose comes up to meet the other's, never to the line --------
put = M.putter(model)
TAU, LINE_A, LINE_B = 2 * math.pi, 38.0, 45.0
SIDE = dict(hyaw=62.0, hpitch=4.0)
CARRY = (('head', 1.0), ('hip', 0.75))
A_IN = go(STAND, hip=(0, 41, -20), trunk=16.0, Q=0.25, **SIDE)
B_IN = M.rooted(go(SIT, fl=(17, 28, 36), fr=(-15, 28, 38), yaw=28.0, trunk=70.0, round=30.0, look=(2.0, 0.0), Q=0.25, **SIDE), SIT)
STARE = dict(lid_l=0.17, lid_r=0.17, wide=1.12, look=(3.0, 0.0), hpitch=-4.0, Q=0.50, frown=0.5)
R_SNIFF, R_BOW, R_GROOM, R_SIT, R_BUMP = (76.0, 58.0), 92.0, (62.0, 68.0), (105.0, 46.0), 80.0
UPB = go(STAND, yaw=74.0)
LEAN = go(SIT, lean=-7.0, hroll=11.0, Q=0.04, lid_l=1.0, lid_r=1.0, nod=(6, -1, 0), ear_l=-14.0)                       # spines flat: it means it
LOW = go(STAND, hip=(0, 46, -27), trunk=-24.0, round=-6.0, hyaw=42.0, hpitch=12.0, Q=0.12, happy=1.0, lid_l=0.12, lid_r=0.12, mouth=0.5, fl=(15, 0, 24), fr=(-15, 0, 29), nod=(0, 2, 3))


def coming(closer):
    """A patter round to face us, and down on its bottom beside the other one."""
    path = lambda t: (closer * float(K.ease(t / 0.92)), 0.0)
    keys = [(0.30, go(STAND, yaw=80.0, hyaw=22.0)), (0.58, go(STAND, yaw=62.0, hip=(0, 29, -20), trunk=22.0, round=34.0, hyaw=10.0, hood=0.65)), (0.80, go(SIT, yaw=28.0, hip=(0, 24, -11), trunk=62.0, round=34.0, Q=0.40, hood=0.9))]
    swing = lambda s: [(0.68, (s * 18, 14, 34), -20), (0.84, (s * 20, 30, 32), 0)]
    return keys, dict(br=[(0.02, 0.18, 5), (0.32, 0.48, 5), (0.66, 0.82, 4)], bl=[(0.14, 0.30, 5), (0.44, 0.60, 5), (0.78, 0.94, 4)], fr=[(0.08, 0.24, 5), (0.38, 0.52, 5), (0.58, 1.0, swing(-1))], fl=[(0.20, 0.36, 5), (0.60, 1.02, swing(1))]), path


def leaving(closer):
    path = lambda t: (-closer * float(K.ease((t - 0.36) / 0.58)), 0.0)
    keys = [(0.46, go(SIT, yaw=34.0, hip=(0, 27, -12), trunk=56.0, round=34.0, hyaw=20.0, hood=0.85)), (0.64, go(STAND, yaw=66.0, hip=(0, 33, -22), trunk=12.0, round=28.0, hyaw=30.0, hood=0.6)), (0.80, go(STAND, yaw=86.0))]
    swing = lambda s: [(0.42, (s * 17, 16, 38), -20)]
    return keys, dict(fr=[(0.28, 0.54, swing(-1)), (0.70, 0.86, 5)], fl=[(0.30, 0.58, swing(1)), (0.76, 0.92, 5)], br=[(0.38, 0.54, 5), (0.64, 0.80, 5), (0.86, 0.99, 4)], bl=[(0.46, 0.62, 5), (0.72, 0.88, 5)]), path


def wag(a, b):
    """No tail to speak of: the whole rump does it."""
    return lambda t: dict(hip=(5 * hold(t, a, b, 0.08) * math.sin(TAU * 3.4 * (t - a)), 0, 0), lean=5 * hold(t, a, b, 0.08) * math.sin(TAU * 3.4 * (t - a)), Q=0.10 * hold(t, a, b, 0.08) * abs(math.sin(TAU * 3.4 * (t - a))))


swing = lambda s, a, b, q: [(a + (b - a) * u, (s * x, y, z), p) for u, x, y, z, p in q]
UPQ, DOWNQ = [(0.45, 16, 16, 40, -20)], [(0.35, 18, 16, 34, -20), (0.7, 20, 32, 30, 0)]
M.pairs(scene, dict(
    stand=STAND, sit=SIT, walking=go(STAND, hyaw=48.0), lag=dict(Q=0.05), look=dict(hyaw=46.0, look=(3.0, 1.0)), perk=dict(ear_l=14.0, ear_r=14.0), ears_back=dict(ear_l=-26.0, ear_r=-26.0),
    sniffs=lambda *q: sniff(*q, rate=6.2, up=3.0), creep=dict(fr=[(0.20, 0.34, 4), (1.62, 1.78, 4)], fl=[(0.30, 0.44, 4), (1.74, 1.90, 4)]),
    near=put(A_IN, R_SNIFF[0] - 1, LINE_A, CARRY), pleased=go(STAND, trunk=4.0, hpitch=11.0, Q=0.15), meet=put(B_IN, R_SNIFF[1] - 1, LINE_B, CARRY),
    unsure=M.rooted(go(SIT, yaw=6.0, hyaw=34.0, trunk=88.0, hroll=-5.0, wide=1.12, Q=0.55, nod=(-4, 0, -4)), SIT),
    stare=(put(but(A_IN, **{**STARE, 'trunk': 6.0}), R_SNIFF[0] - 13, 32, CARRY), put(but(B_IN, **STARE), R_SNIFF[1] - 11, 41, CARRY)),
    twitch=lambda t, d: dict(ear_r=-24 * bump(t, d, d + 0.16), Q=0.08 * bump(t, d + 0.3, d + 0.5)), proud=go(STAND, trunk=12.0, hpitch=14.0, Q=0.60, hip=(0, 42, -22)), shake=lambda a, b, k: shaking(a, b, k),
    bow=LOW, up=UPB, gather=go(STAND, hip=(0, 33, -26), fat=1.05, hem=0.4), spring=go(STAND, trunk=10.0, hip=(0, 43, -24), hpitch=11.0, hroll=-8.0, Q=0.55), bounce=20.0, step=5,
    turn_up=dict(fr=[(0.14, 0.46, swing(-1, 0.14, 0.46, UPQ))], fl=[(0.16, 0.50, swing(1, 0.16, 0.50, UPQ))], br=[(0.22, 0.36, 5), (0.44, 0.56, 4)], bl=[(0.30, 0.44, 5), (0.50, 0.62, 4)]), turn_hop=lambda t: (0.0, 0.0),
    turn_down=dict(fr=[(1.94, 2.36, swing(-1, 1.94, 2.36, DOWNQ))], fl=[(1.96, 2.38, swing(1, 1.96, 2.38, DOWNQ))], br=[(1.98, 2.12, 4), (2.16, 2.30, 4)], bl=[(2.06, 2.20, 4), (2.24, 2.38, 4)]),
    down=go(SIT, yaw=30.0, hyaw=8.0, trunk=62.0, round=34.0, hip=(0, 25, -11), happy=1.0, lid_l=0.1, lid_r=0.1), wag=wag,
    groom=(put(but(A_IN, hyaw=60.0, hpitch=1.0, lid_l=1.0, lid_r=1.0), R_GROOM[0] + 9, 44, CARRY), M.rooted(go(SIT, yaw=10.0, hyaw=6.0, hroll=7.0, lid_l=1.0, lid_r=1.0, happy=1.0, Q=0.06, nod=(3, -1, 2)), SIT)), lick=9.0, tongue=1.9,
    lean=LEAN, small=(lambda t: dict(ear_r=-30 * bump(t, 2.35, 2.55)), lambda t: dict(nose=bump(t, 2.4, 2.6) + bump(t, 2.6, 2.8))), come=coming, go=leaving, knock=20.0,
    squash=go(STAND, hip=(0, 41, -21), round=26.0, hyaw=48.0, Q=0.9), flung=go(STAND, trunk=12.0, hip=(0, 42, -27), hyaw=44.0, hpitch=14.0, Q=1.0),
    reach=dict(sniff=R_SNIFF, play_bow=R_BOW, groom=R_GROOM, together=R_SIT, bump=R_BUMP)))

from rabhog_eyes import settle  # noqa: E402
settle(CLIPS)
