"""The rabbit's halves of its scenes with others (the beats are shared with every critter; the times are theirs).

`<scene>-a` walked over, `<scene>-b` waited; both are drawn facing right. A clip's `reach` is how far its origin stands from
the line half way between the two, so the game puts two critters reach + reach apart.
"""
import math

import kit as K
from kit_act import act, blink, both, bump, hold
from kit_out import Clip
from rabbit_clips import CLIPS as OWN, EARS, LOOKS, STONE, _back, _hit, _up, but, model, nosing, shaking, turned  # noqa: F401  (kit_out reads LOOKS and model here)
from rabbit_poses import BOW, CROUCH, SIT, STAND
import rabhog_meet as M

SPECIES, USES = 'rabbit', ('rabbit_model',)
POSES, CLIPS, REACH = dict(stand=STAND, sit=SIT, crouch=CROUCH, gone=_back), {}, {}
TAU = 2 * math.pi


def scene(name, reach, pose, T, a=None, b=None, pose_=None, **k):
    if pose_:
        POSES[b] = pose_
    CLIPS[name], REACH[name] = Clip(pose, T, a, b, note=f'reach {reach}', **k), reach


# --- the kitten stalks it; it hears, turns to stone, warns the world, and is gone before the kitten lands ---------------------------
# Two critters are laid out in pixels, reach x each one's own (kitten 122 x 0.3375, this 253 x 0.45): 155 apart, the kitten's leap ends where the rabbit was.
OFF = 74 / 30                                                            # the kitten leaves the ground at 2.52: this one is in the air by 2.6
_wait = act(OFF, [
    (0, SIT), (0.62, {}), (0.72, dict(ear_r=4.0, ear_tr=62.0, ear_wr=20.0)), (0.86, dict(look=(4.0, 0.0), hyaw=20.0, wide=1.10, head=(0, 114, 16), ear_l=4.0, ear_tl=0.0)), (1.04, {}),
    (1.22, but(CROUCH, yaw=56.0, look=(3.0, 0.0), hip=(0, 34, -19), chest=(0, 38, 17), head=(0, 88, 32), ear_l=-40.0, ear_r=-44.0)), (1.40, STONE), (1.54, {}), (1.71, _up), (1.78, _hit), (1.90, STONE), (2.30, {}), (OFF, CROUCH)],
    dict(fr=[(1.06, 1.24, 7), (1.28, 1.38, 3)], fl=[(1.10, 1.30, 7)], br=[(1.12, 1.30, 5), (1.55, 1.775, [(1.71, (-26, 30, -16), -46)])], bl=[(1.16, 1.36, 5), (1.55, 1.775, [(1.71, (26, 30, -16), -46)])]), lag=EARS, over=both(nosing((0.05, 0.66)), blink(0.36)))
_go = OWN['bolt']
_away = lambda t: _go.path(max(0.0, t - OFF)) if t > OFF else (0.0, 0.0)
scene('near_miss-b', 253.0, lambda t: _wait(t) if t <= OFF else _go.pose(t - OFF), OFF + 0.40, 'sit', None, fps=15, fast=[(1.54, 1.90), (OFF - 0.06, OFF + 0.4)], path=_away)
CLIPS['near_miss-b'].note += '; thump at 1.78; then `bound`, the other way'


# --- the scenes any two share: rabhog_meet.py has the times ------------------------------------------------------------------------------
put, LINE_Y = M.putter(model), 71.0                                      # as high off the desktop as the kitten's nose
SIDE = dict(hyaw=62.0, hpitch=1.0)
A_IN = but(STAND, chest=(0, 42, 32), hip=(0, 37, -13), hunch=20.0, head=(0, 98, 50), **SIDE)
B_IN = M.rooted(but(SIT, yaw=26.0, chest=(0, 50, 13), head=(4, 105, 27), look=(2.0, 0.0), **SIDE), SIT)
STARE = dict(lid_l=0.17, lid_r=0.17, wide=1.12, look=(3.0, 0.0), hpitch=-5.0, ear_l=6.0, ear_r=4.0)
R_SNIFF, R_BOW, R_GROOM, R_SIT, R_BUMP = (105.0, 89.0), 122.0, (80.0, 88.0), (118.0, 44.0), 110.0
near = put(A_IN, R_SNIFF[0] - 4, LINE_Y)
UPB = but(STAND, yaw=74.0)
LEAN = but(SIT, lean=-7.0, chest=(4, 49, 9), head=(12, 105, 20), hroll=12.0, lid_l=1.0, lid_r=1.0, ear_l=-30.0, ear_wl=-6.0, ear_r=-14.0, ear_wr=12.0)


def coming(closer):
    """One hop round to face us, landing beside the other one."""
    path = lambda t: (closer * float(K.ease((t - 0.30) / 0.34)), 17 * 4 * (u := (t - 0.30) / 0.34) * (1 - u) if 0.30 < t < 0.64 else 0.0)
    keys = [(0.12, dict(hyaw=24.0)), (0.27, but(STAND, yaw=78.0, hyaw=14.0, hip=(0, 28, -17), chest=(0, 32, 20), head=(0, 92, 34), fat=1.04)), (0.47, but(SIT, yaw=38.0, hyaw=6.0, hip=(0, 38, -14), chest=(0, 50, 14), head=(0, 110, 24), hunch=40.0, ear_l=-22.0, ear_r=-24.0)),
            (0.70, but(SIT, hip=(0, 27, -16), chest=(0, 44, 10), head=(0, 98, 21), fat=1.05, ear_l=4.0, ear_r=2.0))]
    return keys, {f: [(a, b, [(0.47, (SIT[f][0], 7, SIT[f][2]), -16)])] for f, a, b in (('fr', 0.28, 0.62), ('fl', 0.28, 0.63), ('bl', 0.31, 0.65), ('br', 0.31, 0.66))}, path


def going_(closer):
    path = lambda t: (-closer * float(K.ease((t - 0.46) / 0.32)), 17 * 4 * (u := (t - 0.46) / 0.32) * (1 - u) if 0.46 < t < 0.78 else 0.0)
    keys = [(0.43, but(SIT, hip=(0, 27, -16), chest=(0, 44, 10), head=(0, 98, 21), hyaw=10.0, fat=1.04)), (0.62, but(SIT, yaw=48.0, hyaw=26.0, hip=(0, 38, -14), chest=(0, 48, 16), head=(0, 109, 28), hunch=40.0)),
            (0.84, but(STAND, hip=(0, 29, -16), chest=(0, 32, 24), head=(0, 95, 37), fat=1.04))]
    return keys, {f: [(a, b, [(0.62, (SIT[f][0], 7, SIT[f][2]), -16)])] for f, a, b in (('fr', 0.44, 0.76), ('fl', 0.44, 0.77), ('bl', 0.47, 0.79), ('br', 0.47, 0.80))}, path


def wag(a, b):
    """The rump goes from side to side, and the scut with it."""
    return lambda t: dict(hip=(5 * hold(t, a, b, 0.08) * math.sin(TAU * 3.2 * (t - a)), 0, 0), hip_w=9 * hold(t, a, b, 0.08) * math.sin(TAU * 3.2 * (t - a)), tail_w=30 * hold(t, a, b, 0.08) * math.sin(TAU * 3.2 * (t - a) - 0.6))


TURN = {f: [(0.24, 0.52, [(0.38, (SIT[f][0], 7, SIT[f][2]), -16)])] for f in M.ALL4}
M.pairs(scene, dict(
    stand=STAND, sit=SIT, walking=but(STAND, chest=(0, 38, 30), head=(0, 104, 44), hyaw=48.0), lag=EARS, look=dict(hyaw=46.0, look=(3.0, 0.0)), perk=dict(ear_l=8.0, ear_r=5.0), ears_back=dict(ear_l=-46.0, ear_r=-52.0),
    sniffs=lambda *q: nosing(*q, rate=6.2), creep=dict(fr=[(0.22, 0.38, 4), (1.62, 1.80, 4)], fl=[(0.32, 0.48, 4), (1.74, 1.92, 4)]),
    near=near, pleased=but(STAND, chest=(0, 42, 24), head=(0, 111, 36), hpitch=10.0), meet=put(B_IN, R_SNIFF[1] - 4, LINE_Y + 1),
    unsure=M.rooted(but(SIT, yaw=6.0, hyaw=34.0, head=(-6, 108, 12), chest=(-2, 51, 5), hroll=-5.0, wide=1.08), SIT),
    stare=(put(but(A_IN, **{**STARE, 'chest': (0, 34, 30), 'hip': (0, 38, -16)}), R_SNIFF[0] - 16, 56), put(but(B_IN, **STARE), R_SNIFF[1] - 14, 60)),
    twitch=lambda t, d: dict(ear_tr=46 * bump(t, d, d + 0.34), ear_r=-7 * bump(t, d, d + 0.34)), proud=but(STAND, chest=(0, 46, 22), hunch=30.0, head=(0, 116, 33), hpitch=13.0), shake=lambda a, b, k: shaking(a, b, k),
    bow=but(BOW, happy=1.0, lid_l=0.14, lid_r=0.14, mouth=0.5, hyaw=40.0, ear_l=2.0, ear_r=-2.0), up=UPB, gather=but(STAND, hip=(0, 27, -18), chest=(0, 32, 22), head=(0, 93, 36), fat=1.05),
    spring=but(STAND, hip=(0, 40, -15), chest=(0, 46, 26), head=(0, 113, 36), hpitch=10.0, hroll=-9.0, tail=66.0, ear_l=-30.0, ear_r=-34.0), bounce=34.0, step=7,
    turn_up=TURN, turn_hop=M.hop(0.24, 0.52, 13), turn_down={f: [(2.00, 2.26, [(2.13, (SIT[f][0], 6, SIT[f][2]), -12)])] for f in M.ALL4}, down=but(SIT, yaw=34.0, hyaw=10.0, chest=(0, 50, 13), head=(0, 109, 22), happy=1.0, lid_l=0.1, lid_r=0.1), wag=wag,
    groom=(put(but(A_IN, hyaw=60.0, hpitch=-3.0, lid_l=1.0, lid_r=1.0), R_GROOM[0] + 16, 74), M.rooted(but(SIT, yaw=10.0, chest=(2, 49, 10), head=(3, 104, 22), hyaw=6.0, hroll=-12.0, lid_l=1.0, lid_r=1.0, happy=1.0, ear_l=-26.0, ear_r=-20.0, ear_wl=26.0), SIT)), lick=16.0,
    lean=LEAN, small=(lambda t: dict(ear_r=-22 * bump(t, 2.35, 2.6)), lambda t: dict(nose=0.9 * bump(t, 2.4, 2.7) + 0.7 * bump(t, 2.7, 2.95))), come=coming, go=going_, knock=30.0,
    squash=but(STAND, chest=(0, 34, 32), hip=(0, 40, -10), hunch=44.0, head=(0, 98, 44), hyaw=48.0), flung=but(STAND, chest=(0, 50, 16), hip=(0, 34, -17), hunch=46.0, head=(0, 116, 24), hyaw=44.0, hpitch=16.0),
    reach=dict(sniff=R_SNIFF, play_bow=R_BOW, groom=R_GROOM, together=R_SIT, bump=R_BUMP)))

from rabhog_eyes import settle  # noqa: E402
settle(CLIPS)
