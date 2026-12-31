"""The kitten's own part in the dragon's scene with it: the mouse made of smoke.

`dragon_mouse-a` is drawn to the mouse's way (dragon_together.py, mouse_x: read, not changed). The times are the dragon's: the
puff leaves its mouth at 1.15 s, the mouse runs about on the floor from 1.75, sits up at 2.35 and at 3.5, stops for good at 5.1,
and goes up in smoke at 5.75, which is when the front paws come down on it. MOUSE says how far ahead it is, in the kitten's units.
"""
import math

import kit as K
from kit_act import act, blink, both, brisk, bump, hold
from kit_out import Clip
from kitten_clips import COIL, but, planted, shaking, slit, springing, wiggling
from kitten_model import LOOKS, STAND, model  # noqa: F401  (kit_out reads LOOKS here)
from kitten_poses import CROUCH, LAUNCH
from transition import steady

SPECIES, USES = 'kitten', ('kitten_model',)
POSES, CLIPS, REACH = dict(stand=STAND), {}, {}
MOUSE = ((1.15, 470), (1.75, 411), (2.35, 329), (2.9, 329), (3.5, 427), (4.1, 427), (4.55, 333), (5.1, 361), (5.75, 361))

LOW = planted(but(CROUCH, look=(3.0, 0.0)), STAND)
STALK = but(CROUCH, yaw=80.0, hip=(0, 62, -40), hip_p=-8.0, chest=(0, 44, 24), head=(0, 92, 70), tail=(6, 0, 6, 30), hyaw=40.0, wide=1.15, look=(3.0, 0.0),
            fr=(-30, 0, 64), fl=(28, 0, 46), bl=(24, 0, -58), br=(-24, 0, -34))
POOF, CREPT = 5.75, 46.0
OFF, UP, DOWN = POOF - 0.60, POOF - 0.46, POOF + 0.16                      # it leaves the floor; full stretch; and the back feet are down
HIGH, PUSH = 66.0, 27.0
LANDS = 361.0 - 68.0                                                      # where it stands then: its front paws, 68 ahead, on the mouse


def way(t):
    ease = lambda a, b: float(K.ease((t - a) / (b - a)))
    crept = CREPT * (0.74 * ease(3.0, 3.52) + 0.26 * ease(4.10, 4.42))
    if t < OFF:
        return crept, 0.0
    if t < UP:
        return CREPT + PUSH * ((t - OFF) / (UP - OFF)) ** 2, 0.0
    if t < POOF:
        u = (t - UP) / (POOF - UP)
        return CREPT + PUSH + (LANDS - 34 - CREPT - PUSH) * u, HIGH * 4 * u * (1 - u)
    return LANDS - 34 * (1 - min(1.0, (t - POOF) / 0.24)) ** 2, 0.0


down = lambda f, t: (STAND[f][0], 0, STAND[f][2] + LANDS - way(t)[0])
WAG, WAG_END, TREAD = wiggling(4.40, (0.16, 0.14, 0.12, 0.10), 0.85)
UNDER = but(STAND, hip=(0, 63, -34), chest=(3, 57, 20), chest_p=-6.0, head=(-2, 116, 34), hyaw=36.0, hpitch=-17.0, hroll=12.0, look=(4.0, -7.0), tail=(40, 60, 76, 60), ear_l=10.0, ear_r=10.0)
LICK = but(STAND, chest=(0, 66, 26), head=(-6, 134, 40), hyaw=24.0, hpitch=-8.0, hroll=-7.0, lid_l=1.0, lid_r=1.0, fr_e=1.0)
AT = 8.32                                                                 # two licks of a paw, as if nothing had happened
licks = lambda t: dict(tongue=0.8 * hold(t, AT, AT + 0.44, 0.05), hpitch=5 * (bump(t, AT, AT + 0.24) + bump(t, AT + 0.22, AT + 0.46)), fr=(0, 4 * bump(t, AT, AT + 0.24) + 4 * bump(t, AT + 0.22, AT + 0.46), 0))
T = 9.1

clip = act(T, [
    (0, STAND),
    (0.24, dict(hyaw=34.0, hpitch=15.0, head=(0, 141, 45), look=(3.0, 4.0), ear_l=8.0, ear_r=8.0)),              # what is the dragon up to?
    (0.62, dict(hroll=8.0)), (1.10, {}),
    (1.28, dict(hroll=0.0, hyaw=40.0, hpitch=2.0, head=(0, 138, 53), look=(3.0, -2.0), wide=1.14, ear_l=14.0, ear_r=14.0, tail=(30, 44, 56, 60))),       # a mouse!
    (1.80, {}),
    (2.10, dict(hip=(0, 58, -40), chest=(0, 62, 18), head=(0, 133, 34), hpitch=-6.0, wide=1.24, ear_l=-14.0, ear_r=-14.0, tail=(52, 66, 70, 44))),        # and it comes this way: it leans back
    (2.42, {}),
    (2.74, but(STALK, tail=(10, 6, 10, 34))), (3.0, STALK),                                                     # down, and after it
    (3.24, dict(chest=(0, 42, 25), hip=(0, 64, -39))), (3.44, dict(chest=(0, 45, 24), hip=(0, 62, -40))),
    (3.62, dict(chest=(0, 54, 22), chest_p=6.0, head=(0, 110, 58), hpitch=4.0, ear_l=2.0, ear_r=2.0, wide=1.2)), (4.02, {}),     # it looks round: not a whisker moves, one paw still up
    (4.38, LOW), (WAG_END, {}), (WAG_END + 0.14, but(LOW, **COIL)), (OFF, dict(ear_l=-24.0, ear_r=-24.0)),
    (UP, dict(LAUNCH, hip=(0, 60, -40), chest=(0, 90, 24), look=(3.0, 0.0), bl=(24, 0, -78), br=(-24, 0, -60))),
    (UP + 0.14, dict(LAUNCH, chest=(0, 84, 22), hip=(0, 64, -50), hip_p=14.0, chest_p=18.0, look=(3.0, 0.0))),
    (UP + 0.29, dict(hip=(0, 82, -36), hip_p=-16.0, chest=(0, 70, 26), chest_p=-12.0, belly=6.0, head=(0, 128, 52), hpitch=-2.0, tail=(30, 46, 50, 30))),
    (POOF, dict(hip=(0, 86, -26), hip_p=-26.0, chest=(0, 58, 32), chest_p=-16.0, belly=5.0, head=(0, 118, 58), hpitch=-6.0, fl=down('fl', POOF), fr=down('fr', POOF), tail=(50, 70, 70, 30))),
    (DOWN, but(STAND, hip=(0, 62, -34), hip_p=-6.0, chest=(0, 42, 30), belly=-3.0, head=(0, 90, 62), hyaw=36.0, hpitch=-10.0, fat=1.05, bl=down('bl', DOWN), br=down('br', DOWN), lid_l=1.0, lid_r=1.0,
               tail=(56, 78, 84, 70), ear_l=-18.0, ear_r=-18.0, puff=1.3)),                                      # a face full of smoke
    (6.08, dict(head=(0, 122, 46), chest=(0, 58, 28), hip=(0, 62, -32), hip_p=0.0, belly=0.0, hpitch=2.0, lid_l=0.0, lid_r=0.0, wide=1.24, look=(2.0, -3.0), fat=1.0)), (6.22, {}),
    (6.36, dict(head=(0, 136, 44), hpitch=14.0, lid_l=0.5, lid_r=0.5, wide=1.0, puff=1.1)), (6.44, dict(hpitch=16.0)),
    (6.60, dict(head=(0, 143, 38), hpitch=24.0, lid_l=1.0, lid_r=1.0, mouth=0.35, chest=(0, 68, 26), breath=1.0)),
    (6.70, dict(head=(0, 98, 62), hpitch=-13.0, mouth=0.0, chest=(0, 48, 32), breath=0.0, ear_l=16.0, ear_r=16.0, fat=1.04)), (6.80, dict(head=(0, 102, 61))),     # atishoo
    (7.0, but(STAND, wide=1.1)), (7.20, UNDER), (7.62, {}),                                                      # nothing under this paw
    (7.80, but(STAND, hyaw=34.0, hpitch=13.0, head=(0, 139, 46), look=(3.0, 4.0), wide=1.1)), (8.02, {}),          # who laughed?
    (AT - 0.06, LICK), (AT + 0.46, {}), (AT + 0.60, but(STAND, lid_l=0.4, lid_r=0.4, fr_e=0.0)), (T, STAND)],
    dict(fr=[(2.46, 2.68, 7), (3.02, 3.24, 8), (3.40, 4.30, [(3.60, (-30, 34, 108), 30), (4.06, (-30, 35, 108), 30)]), (OFF, POOF, [(UP, (-18, 62, 84), 20), (UP + 0.18, (-20, 72, 98), 16), (UP + 0.32, (-18, 26, 84), -8)]),
             (7.06, 7.66, [(7.20, (-30, 34, 92), 26), (7.52, (-30, 38, 92), 32)]), (8.08, AT + 0.66, [(AT - 0.04, (-46, 74, 92), 62), (AT + 0.46, (-46, 74, 92), 62)])],
         fl=[(2.56, 2.78, 7), (3.22, 3.46, 8), (4.12, 4.34, 6), (OFF, POOF, [(UP, (18, 66, 70), 20), (UP + 0.18, (20, 76, 84), 16), (UP + 0.32, (18, 30, 70), -8)])],
         br=[(2.52, 2.72, 5), (3.10, 3.34, 6), (4.16, 4.36, 5)] + TREAD['br'] + [(UP, DOWN, [(UP + 0.14, (-20, 20, -98), -66), (UP + 0.31, (-20, 42, -54), -50), (UP + 0.46, (-20, 30, -22), -12)])],
         bl=[(2.62, 2.82, 5), (3.32, 3.54, 6), (4.04, 4.26, 5)] + TREAD['bl'] + [(UP, DOWN, [(UP + 0.14, (20, 14, -108), -66), (UP + 0.31, (20, 36, -66), -50), (UP + 0.46, (20, 26, -34), -12)])]),
    path=way, lag=dict(tail=0.05, ear_l=0.04, ear_r=0.04), over=both(WAG, blink(0.92, 7.90), shaking(T, 6.80, 7.10, 0.6), licks))
clip = springing(springing(clip, OFF, UP), POOF, DOWN, lambda u: 1 - (1 - u) ** 2)
CLIPS['dragon_mouse-a'] = Clip(steady(model, slit(brisk(clip), T), T), T, 'stand', 'stand', fast=[(1.1, 1.4), (1.8, 2.2), (2.4, 3.6), (4.0, 6.9)], path=way, note='the dragon keeps the time')
REACH['dragon_mouse-a'] = 0.0
