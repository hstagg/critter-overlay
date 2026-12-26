"""The panda's half of the dragon's campfire (dragon_set.py `kindle`), to the dragon's own times. It is cold; the dragon bends down and
the logs go up in flames (1.64 s); it starts, cheers, shuffles up close, holds its paws out to the warmth, and nods off sitting there.

Drawn facing right, so the fire is on its right. `campfire-in` ends as the dragon's clip does; the rest is the 7 seconds after.
"""
import math

import kit as K
from kit import rot, v3
from kit_act import add, blink, both, bump, hold, wave
from kit_out import Clip
from panda_clips import POSES as P0, SPECIES, breathe, but, pair, seat  # noqa: F401
from panda_model import LOOKS, SIT, model  # noqa: F401
from scene_parts import faced, rooted

USES = ('panda_model', 'panda_poses', 'panda_clips', 'panda_dragon', 'scene_parts', 'kit_act')
POSES, CLIPS = dict(P0), {}
JOY = dict(lid_l=1.0, lid_r=1.0, happy=1.0)
root = lambda p: rooted(p, SIT, ('bl', 'br'))


def clip(name, pose, T, a=None, b=None, **k):
    CLIPS[name] = Clip(faced(name, pose), T, a, b, **k)


NEAR = 26.0                                                              # each of its two shuffles
SHUF = (2.86, 3.30)
go = lambda t: (NEAR * sum(float(K.ease((t - s) / 0.22)) for s in SHUF), 13 * sum(math.sin(math.pi * min(1.0, max(0.0, (t - s) / 0.22))) for s in SHUF))
def _to(yaw, *ps):
    """Paws given for its body at 58 degrees, for its body at this many."""
    R = rot(58.0 - yaw)
    return [tuple(float(v) for v in R @ v3(p)) for p in ps]


COLD = root(but(SIT, yaw=12.0, hyaw=20.0, chest=(0, 88, 2), head=(0, 126, 22), hpitch=-5.0, broad=1.40, elbow=(1.0, -0.6, 0.2), look=(1.0, -2.5), ear_l=-14.0, ear_r=-14.0, **pair('f', (16, 57, 50), p=-60.0)))
BODY = 40.0                                                              # any further and the near thigh came out of its belly as a spike
WARM = root(but(SIT, yaw=BODY, hyaw=30.0, hpitch=2.0, chest=(0, 95, 9), chest_p=78.0, head=(2, 136, 23), look=(2.0, -1.0), elbow=(1.0, -0.9, 0.2), **dict(zip(('fl', 'fr'), _to(BODY, (20, 74, 92), (-24, 66, 92)))), fl_p=70.0, fr_p=70.0))
UP = dict(lean=0.0, hip=(0, 49, -13), chest=(1, 97, 6), head=(2, 141, 24), broad=1.36)
DOWN = dict(hip=(0, 41, -14), chest=(1, 87, 7), head=(3, 128, 28), broad=1.52)
POSES['warm'] = WARM


def shiver(t):
    """In three bursts, all of it, till the logs catch; its paws rub each other."""
    k = sum(wave(t, a, b, n, 0.08) for a, b, n in ((0.26, 0.66, 5), (0.76, 1.12, 4.5), (1.22, 1.62, 5)))
    r = wave(t, 0.26, 1.62, 5, 0.1)
    return dict(hip=(1.2 * k, 0, 0), chest=(3.0 * k, 0, 0), head=(3.2 * k, 0, 0), hroll=2.2 * k, ear_l=9 * k, ear_r=-9 * k, fl=(1.5 * k, 7 * r, 3 * r), fr=(1.5 * k, -7 * r, -3 * r))


CHEER = root(but(SIT, yaw=18.0, hyaw=26.0, chest=(0, 100, 0), head=(0, 146, 14), hpitch=9.0, mouth=0.6, elbow=(1.0, -0.2, 0.1), **pair('f', (80, 142, 30), p=60.0), **JOY))
clip('campfire-in', seat([
    (0, SIT), (0.24, COLD), (1.02, {}), (1.20, root(but(COLD, yaw=16.0, hyaw=34.0, hpitch=3.0, look=(3.0, 0.5), lid_l=0.0, lid_r=0.0, head=(1, 129, 23)))), (1.62, {}),
    (1.74, root(but(SIT, yaw=12.0, hyaw=34.0, hip_p=70.0, chest=(-4, 96, -6), chest_p=92.0, head=(-9, 142, 6), hpitch=8.0, hroll=-5.0, wide=1.16, ear_l=-14.0, ear_r=-14.0, look=(3.0, -1.0), **pair('f', (50, 88, 34), p=-20.0)))), (2.02, {}),
    (2.16, root(but(SIT, yaw=18.0, hyaw=30.0, chest=(0, 86, 5), head=(2, 126, 26), broad=1.46, mouth=0.4, look=(3.0, -1.0), **pair('f', (46, 66, 44), p=-40.0)))),
    (2.34, CHEER), (2.50, dict(chest=(0, 95, 1), head=(0, 139, 16), **pair('f', (78, 130, 32), p=50.0))), (2.64, dict(CHEER)),
    (2.80, root(but(WARM, **DOWN, yaw=26.0, hyaw=28.0, mouth=0.4, lean=4.0, fl=(48, 26, 26), fr=(-48, 26, 26), fl_p=-30.0, fr_p=-30.0))), (2.97, dict(UP, lean=-7.0, hroll=-4.0, fl=(56, 50, 30), fr=(-52, 40, 30))), (3.10, dict(DOWN, lean=4.0, hroll=4.0)),
    (3.24, dict(DOWN, fl=(48, 26, 26), fr=(-48, 26, 26))), (3.41, dict(UP, lean=7.0, hroll=4.0, fl=(52, 40, 30), fr=(-56, 50, 30))), (3.54, dict(DOWN, lean=0.0, hroll=0.0)),
    (3.74, but(WARM, chest=(0, 94, 7), head=(2, 141, 21), mouth=0.3)), (4.0, WARM)],
    over=both(shiver, blink(1.36), lambda t: dict(fl_p=20 * wave(t, 2.3, 2.7, 2, 0.1), bl=(0, 7 * bump(t, 2.88, 3.06), 0), br=(0, 7 * bump(t, 3.32, 3.50), 0)))), 4.0, 'sit', 'warm', fps=30, path=go)


def basking(t):
    """One slow breath; its paws turn over in the warmth, its toes stretch, and it shuts its eyes over it."""
    v = 0.5 - 0.5 * math.cos(math.tau * t / 3.0)
    k = wave(t, 0.2, 2.8, 2, 0.5)
    e = hold(t, 0.9, 2.5, 0.12)
    return dict(breath=1.5 * v, chest=(0, 2.4 * v, 0), head=(0, 2.4 * v, 0), hroll=5 * bump(t, 0.7, 2.7), fl=(0, 5 * k, 2 * k), fr=(0, -5 * k, -2 * k), fl_p=14 * k, fr_p=-14 * k, bl_w=6 * bump(t, 0.5, 1.4), br_w=6 * bump(t, 1.5, 2.4), lid_l=e, lid_r=e, happy=e)


clip('campfire', lambda t: add(dict(WARM), basking(t)), 3.0, 'warm', 'warm', loop=True, fps=15)
DOZE = root(but(WARM, chest=(2, 87, 6), head=(8, 119, 32), hpitch=-15.0, hroll=12.0, broad=1.50, lid_l=1.0, lid_r=1.0, look=(0.0, 0.0), cheek=0.3, ear_l=-8.0, ear_r=-12.0, **dict(zip(('fl', 'fr'), _to(BODY, (24, 50, 54), (-20, 50, 54)))), fl_p=-56.0, fr_p=-56.0))
POSES['doze'] = DOZE
clip('campfire-nod', seat([
    (0, WARM), (0.34, dict(lid_l=0.22, lid_r=0.22, **dict(zip(('fl', 'fr'), _to(BODY, (21, 60, 78), (-23, 54, 78)))), fl_p=-10.0, fr_p=-10.0, head=(5, 131, 28))), (0.80, dict(lid_l=1.0, lid_r=1.0, head=(7, 119, 34), hpitch=-14.0, chest=(2, 88, 7), ear_l=-8.0, ear_r=-8.0)),
    (0.96, dict(root(but(WARM, chest=(1, 94, 5), head=(2, 139, 24), hpitch=5.0, wide=1.08, ear_l=8.0, ear_r=8.0)), **dict(zip(('fl', 'fr'), _to(BODY, (24, 60, 58), (-20, 57, 58)))), fl_p=-40.0, fr_p=-40.0)), (1.24, {}), (1.44, dict(lid_l=0.22, lid_r=0.22, wide=1.0, head=(4, 132, 28), hpitch=-2.0)), (2.0, DOZE)]), 2.0, 'warm', 'doze', fps=15, fast=[(0.8, 1.0)])


def dozing(t):
    v = float(K.ease(t / 1.6)) if t < 1.6 else 1 - float(K.ease((t - 1.6) / 2.0))
    return dict(breath=3.2 * v, chest=(0, 6.0 * v, 0), hip=(0, 2.0 * v, 0), head=(0, 6.0 * v, -2.0 * v), hroll=-4.0 * v, ear_r=-20 * bump(t, 1.7, 2.0))


clip('campfire-doze', lambda t: add(dict(DOZE), dozing(t)), 3.6, 'doze', 'doze', loop=True, fps=10)
clip('campfire-out', seat([(0, DOZE), (0.26, dict(lid_l=1.0, lid_r=1.0, ear_l=6.0, ear_r=6.0)), (0.42, dict(lid_l=0.0, lid_r=0.0)), (0.62, dict( head=(7, 121, 31), hpitch=-11.0)),      # a peep, both at once: half a lid on this eye is a flat cut
                           (1.04, root(but(SIT, yaw=12.0, hyaw=30.0, look=(3.0, 0.0)))), (1.22, dict(lid_l=0.0, lid_r=0.0)), (1.6, SIT)]), 1.6, 'doze', 'sit', fps=15)

ROWS = [('campfire-in', 1), ('campfire', 1), ('campfire-nod', 1), ('campfire-doze', 1), ('campfire-out', 1), ('sit-rest', 1)]
FLIPS = [(0.0, -1)]


# --- the same as one clip, as the game plays it: on the dragon's clock, to the moment its fire goes out ------------------------------------------
T = 10.95                                                                # the dragon's 3.95 and the script's 7 after it
PARTS = [('campfire-in', 1.0), ('campfire', 0.80), ('campfire-nod', 1.0), ('campfire-doze', 0.0), ('campfire-out', 1.0)]      # how much of its time each takes; the doze gets what is left


def whole(t):
    left = T - sum(CLIPS[n].T * k for n, k in PARTS)
    for n, k in PARTS:
        long = CLIPS[n].T * k or left
        if t < long or n == PARTS[-1][0]:
            if not k:                                                    # one small breath, the lids down
                v = math.sin(math.pi * t / long) ** 2
                return add(dict(DOZE), dict(breath=1.2 * v, chest=(0, 2.0 * v, 0), hip=(0, 0.6 * v, 0), head=(0, 2.0 * v, -0.6 * v)))
            return CLIPS[n].pose(min(t / k, CLIPS[n].T))
        t -= long


CLIPS['dragon_campfire-a'] = Clip(whole, T, 'sit', 'sit', fps=15, fast=[(0.0, 4.0), (7.2, 7.4)], path=lambda t: go(min(t, 4.0)))
