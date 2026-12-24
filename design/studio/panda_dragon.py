"""The panda's half of the dragon's campfire (dragon_set.py `kindle`), to the dragon's own times. It is cold; the dragon bends down and
the logs go up in flames (1.64 s); it starts, cheers, shuffles up close, holds its paws out to the warmth, and nods off sitting there.

Drawn facing right, so the fire is on its right. `campfire-in` ends as the dragon's clip does; the rest is the 7 seconds after.
"""
import math

import kit as K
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
SHUF = (2.72, 3.16)
go = lambda t: (NEAR * sum(float(K.ease((t - s) / 0.22)) for s in SHUF), 5 * sum(bump(t, s, s + 0.22) for s in SHUF))
COLD = root(but(SIT, yaw=12.0, hyaw=20.0, chest=(0, 88, 2), head=(0, 126, 22), hpitch=-5.0, broad=1.40, elbow=(1.0, -0.6, 0.2), lid_l=0.22, lid_r=0.22, ear_l=-14.0, ear_r=-14.0, **pair('f', (17, 78, 44), p=-60.0)))
WARM = root(but(SIT, yaw=40.0, hyaw=26.0, hpitch=0.0, chest=(2, 92, 6), chest_p=80.0, head=(3, 136, 26), look=(2.0, -1.0), cheek=0.0, elbow=(1.0, -0.8, 0.2), fl=(26, 70, 80), fr=(-22, 64, 82), fl_p=40.0, fr_p=40.0))
UP = dict(lean=0.0, hip=(0, 49, -13), chest=(1, 97, 6), head=(2, 141, 24), broad=1.36)
DOWN = dict(hip=(0, 41, -14), chest=(1, 87, 7), head=(3, 128, 28), broad=1.52)
POSES['warm'] = WARM
shiver = lambda t: (lambda k: dict(chest=(1.5 * k, 0, 0), head=(2.4 * k, 0, 0), hroll=1.2 * k))(wave(t, 0.30, 1.02, 7, 0.1))
clip('campfire-in', seat([
    (0, SIT), (0.26, COLD), (1.02, {}), (1.22, root(but(COLD, yaw=16.0, hyaw=34.0, hpitch=3.0, look=(3.0, 0.5), lid_l=0.0, lid_r=0.0, ear_l=8.0, ear_r=8.0, head=(1, 131, 24)))), (1.62, {}),
    (1.76, root(but(SIT, yaw=12.0, hyaw=34.0, hip_p=70.0, chest=(-4, 96, -6), chest_p=92.0, head=(-9, 142, 6), hpitch=8.0, hroll=-5.0, wide=1.14, ear_l=-12.0, ear_r=-12.0, look=(3.0, -1.0), mouth=0.2, **pair('f', (46, 84, 34), p=-30.0)))), (1.98, {}),
    (2.20, root(but(SIT, yaw=18.0, hyaw=30.0, chest=(0, 92, 4), head=(2, 134, 24), mouth=0.0, look=(3.0, -1.0), **pair('f', (34, 76, 46), p=-50.0)))),
    (2.36, root(but(SIT, yaw=18.0, hyaw=26.0, chest=(0, 98, 0), head=(0, 144, 15), hpitch=8.0, mouth=0.6, elbow=(1.0, -0.4, 0.1), **pair('f', (66, 122, 26), p=30.0), **JOY))), (2.56, {}),
    (2.74, root(but(WARM, **UP, hyaw=28.0, mouth=0.3, fl=(38, 40, 40), fr=(-38, 40, 40), fl_p=-40.0, fr_p=-40.0))), (2.94, dict(DOWN)), (3.18, dict(UP)), (3.38, dict(DOWN, mouth=0.0)),
    (3.66, but(WARM, chest=(2, 92, 8), head=(4, 135, 29))), (4.0, WARM)],
    over=both(shiver, blink(1.36), lambda t: dict(fl=(0, 8 * wave(t, 2.26, 2.72, 1.5, 0.1), 0), fr=(0, 8 * wave(t, 2.26, 2.72, 1.5, 0.1), 0)))), 4.0, 'sit', 'warm', fps=30, path=go)


def basking(t):
    """One slow breath; its paws turn over in the warmth, its toes stretch, and it shuts its eyes over it."""
    v = 0.5 - 0.5 * math.cos(math.tau * t / 3.0)
    k = wave(t, 0.2, 2.8, 2, 0.5)
    e = hold(t, 0.9, 2.5, 0.12)
    return dict(breath=1.5 * v, chest=(0, 2 * v, 0), head=(0, 3.5 * v, 0), hroll=5 * bump(t, 0.7, 2.7), fl=(0, 4 * k, 2 * k), fr=(0, -4 * k, -2 * k), fl_p=12 * k, fr_p=-12 * k, bl_w=6 * bump(t, 0.5, 1.4), br_w=6 * bump(t, 1.5, 2.4), lid_l=e, lid_r=e, happy=e)


clip('campfire', lambda t: add(dict(WARM), basking(t)), 3.0, 'warm', 'warm', loop=True, fps=15)
DOZE = root(but(WARM, chest=(2, 87, 6), head=(8, 119, 32), hpitch=-15.0, hroll=12.0, broad=1.50, lid_l=1.0, lid_r=1.0, look=(0.0, 0.0), cheek=0.3, ear_l=-8.0, ear_r=-12.0, fl=(24, 50, 54), fr=(-20, 50, 54), fl_p=-56.0, fr_p=-56.0))
POSES['doze'] = DOZE
clip('campfire-nod', seat([
    (0, WARM), (0.34, dict(lid_l=0.22, lid_r=0.22, fl=(25, 62, 68), fr=(-21, 58, 70), fl_p=-10.0, fr_p=-10.0, head=(5, 131, 28))), (0.80, dict(lid_l=1.0, lid_r=1.0, head=(7, 119, 34), hpitch=-14.0, chest=(2, 88, 7), ear_l=-8.0, ear_r=-8.0)),
    (0.96, dict(root(but(WARM, chest=(1, 94, 5), head=(2, 139, 24), hpitch=5.0, wide=1.08, ear_l=8.0, ear_r=8.0)), fl=(24, 60, 58), fr=(-20, 57, 58), fl_p=-40.0, fr_p=-40.0)), (1.24, {}), (1.44, dict(lid_l=0.22, lid_r=0.22, wide=1.0, head=(4, 132, 28), hpitch=-2.0)), (2.0, DOZE)]), 2.0, 'warm', 'doze', fps=15, fast=[(0.8, 1.0)])


def dozing(t):
    v = float(K.ease(t / 1.6)) if t < 1.6 else 1 - float(K.ease((t - 1.6) / 2.0))
    return dict(breath=2.0 * v, chest=(0, 3.0 * v, 0), hip=(0, 1.0 * v, 0), head=(0, 4.5 * v, -1.0 * v), hroll=-2.0 * v, ear_r=-14 * bump(t, 2.7, 3.0))


clip('campfire-doze', lambda t: add(dict(DOZE), dozing(t)), 3.6, 'doze', 'doze', loop=True, fps=10)
back = lambda t: (0.0, 0.0)
clip('campfire-out', seat([(0, DOZE), (0.24, dict(lid_l=1.0, lid_r=0.2, ear_l=6.0, ear_r=6.0)), (0.60, root(but(SIT, yaw=12.0, hyaw=30.0, lid_l=0.2, lid_r=0.2, look=(3.0, 0.0)))), (0.8, dict(lid_l=0.0, lid_r=0.0)), (1.2, SIT)]), 1.2, 'doze', 'sit', fps=15)

ROWS = [('campfire-in', 1), ('campfire', 1), ('campfire-nod', 1), ('campfire-doze', 1), ('campfire-out', 1), ('sit-rest', 1)]
FLIPS = [(0.0, -1)]
