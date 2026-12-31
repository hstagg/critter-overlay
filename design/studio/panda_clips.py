"""The panda's clips (kit_out.py draws them): every move of its own and the shared ones, and the ways between.

What the real animal does is in out/panda37/study.md. What these keep of it, most important first:
  - The walk rolls. Both legs of one side go nearly together, so the whole barrel tips over the side that is down.
  - Heavy is a long wind-up, a low jump and a long settle; every move has one hold and one fast part.
  - It sits like a person: the rump drops, hits, spreads, and it rocks back before it is still. It gets up by tipping
    forward on to its front paws, and its bottom goes up first.
  - The somersault goes over the crown, the nape and the back along the floor. How far it travels is worked out from the
    point that touches, so nothing slides (`rolling`).
Sitting, its paws rest on nothing, so those moves are plain poses (`seat`); act() is for paws on the floor.
"""
import functools
import math

import numpy as np

import kit as K
from kit_act import act, add, blink, both, bump, hold, wave
from scene_parts import faced
from kit_out import Clip, keyed
from panda_model import LOOKS, SIT, STAND, model
from panda_poses import AIR, HELD, LOAF, NAP, WALL
from pu_flow import flow
from transition import steady

SPECIES, USES = 'panda', ('panda_model', 'panda_poses', 'panda_clips', 'kit_act', 'scene_parts', 'pu_flow', 'transition')
POSES = dict(stand=STAND, sit=SIT, loaf=LOAF, nap=NAP, held=HELD, air=AIR, wall=WALL)
TAU, SIN9 = 2 * math.pi, math.sin(math.radians(K.CAM_PITCH))
G = 3636.0                                                               # the game's 1800 px/s2, in units at this size
CLIPS = {}
EARS = dict(ear_l=0.07, ear_r=0.07)


def clip(name, pose, T, a=None, b=None, **k):
    CLIPS[name] = Clip(faced(name, pose), T, a, b, **k)


def but(p, **k):
    return {**p, **k}


def rest(pose, *more):
    return lambda t: add(dict(pose), both(*more)(t))


def seat(keys, over=None, lag=None):
    """Poses at times, each laid over the one before, its paws wherever the pose puts them."""
    full, cur = [], {}
    for t, d in keys:
        cur = {**cur, **d}
        full.append((t, cur))
    body = keyed(full, EARS if lag is None else lag)
    return (lambda t: add(body(t), over(t))) if over else body


def mirror(p):
    """The same pose facing the other way."""
    q = dict(p)
    for k in ('yaw', 'hyaw', 'hroll', 'lean', 'x', 'hip_w', 'chest_w', 'sprig', 'light'):
        q[k] = -p[k]
    for k in ('hip', 'chest', 'head'):
        q[k] = (-p[k][0], *p[k][1:])
    q['look'] = (-p['look'][0], p['look'][1])
    for a, b in (('fl', 'fr'), ('bl', 'br')):
        for m, n in ((a, b), (b, a)):
            q[m] = (-p[n][0], *p[n][1:])
            q[m + '_p'], q[m + '_w'] = p[n + '_p'], p[n + '_w']
    for a in ('ear_%s', 'lid_%s'):
        q[a % 'l'], q[a % 'r'] = p[a % 'r'], p[a % 'l']
    return q


def pair(n, a, **k):
    """Both paws of a pair, mirrored: pair('f', (x, y, z), p=.., w=..)."""
    out = {n + 'l': tuple(a), n + 'r': (-a[0], *a[1:])}
    for q, v in k.items():
        out[f'{n}l_{q}'] = out[f'{n}r_{q}'] = v
    return out


# --- resting --------------------------------------------------------------------------------------------------------------------
def breathe(T, amt=1.5, head=2.6, up=0.42):
    """One breath in over `up` of the time, then out; the head rides a little behind."""
    def curve(u):
        u %= 1.0
        return 0.5 - 0.5 * math.cos(math.pi * (u / up if u < up else 1 + (u - up) / (1 - up)))
    z = curve(-0.05)

    def f(t):
        v, w = curve(t / T), curve(t / T - 0.05) - z
        return dict(breath=v * amt, chest=(0, 0.8 * v * amt, 0), head=(0, head * w * amt, 0))
    return f


clip('stand-rest', rest(STAND, breathe(3.4), blink(2.0)), 3.4, 'stand', 'stand', loop=True, fps=7.5, fast=[(1.9, 2.1, 15)])
clip('sit-rest', rest(SIT, breathe(3.4, 1.6, 3.2), blink(2.4), lambda t: dict(bl_w=5 * bump(t, 0.5, 0.95) - 3 * bump(t, 0.8, 1.2))), 3.4, 'sit', 'sit', loop=True, fps=7.5, fast=[(2.3, 2.5, 15)])
clip('loaf-rest', rest(LOAF, breathe(4.0, 1.0, 1.4), lambda t: dict(lid_l=0.22 * hold(t, 0.4, 3.6, 0.5), lid_r=0.22 * hold(t, 0.4, 3.6, 0.5))), 4.0, 'loaf', 'loaf', loop=True, fps=7.5)
clip('nap', rest(NAP, breathe(4.0, 5.6, 0.7), lambda t: dict(ear_r=-16 * bump(t, 3.1, 3.4), hip=(0, 5.5 * bump(t, 0.0, 3.6), 0))), 4.0, 'nap', 'nap', loop=True, fps=7.5, fast=[(3.07, 3.4, 15)])

# --- the walk ------------------------------------------------------------------------------------------------------------------
STRIDE, DUTY, WALK_T = 56.0, 0.66, 1.2
SPEED = STRIDE / WALK_T                                                  # 23 px/s; the game's speed_range is 20 to 30


def _foot(f, land, home, lift, inward):
    """A paw at phase f: down for DUTY of the stride, dead still on ground that slides back; then lifted, swung in and
    forward, and set down flat."""
    u, x, z, half = (f - land) % 1.0, home[0], home[1], STRIDE * DUTY / 2
    if u < DUTY:
        off = 1.0 if u < DUTY * 0.86 else 0.0                            # the heel comes up before it leaves
        return (x, 0.0 if off else 2.2 * ((u / DUTY - 0.86) / 0.14) ** 2, z + half - STRIDE * u), -18 * max(0.0, (u / DUTY - 0.86) / 0.14) ** 2
    s = (u - DUTY) / (1 - DUTY)
    e = s * s * (3 - 2 * s)
    return (x - math.copysign(inward, x) * math.sin(math.pi * s), 2.2 * (1 - s) ** 3 + lift * math.sin(math.pi * s ** 0.8) ** 1.1, z - half + 2 * half * e), -18 * (1 - s) ** 1.5 + 14 * math.sin(math.pi * s) * s


def walk(t, yaw=90.0, hyaw=36.0, tip=5.0):
    f = t / WALK_T % 1.0
    p = but(STAND, yaw=yaw, hyaw=hyaw)
    c = lambda n, ph: math.cos(TAU * n * (f - ph))
    for n, land, x, lift, inward in (('br', 0.00, -24, 9, 3), ('fr', 0.16, -20, 15, 8), ('bl', 0.50, 24, 9, 3), ('fl', 0.66, 20, 15, 8)):
        p[n], p[n + '_p'] = _foot(f, land, (x, 34 if n[0] == 'f' else -35), lift, inward)
        if n[0] == 'f':
            p[n + '_w'] = -22.0                                          # toes in
            p[n + '_p'] -= 26 * bump(f, land - 0.30, land - 0.02) + 26 * bump(f - 1, land - 0.30, land - 0.02)      # the lifted paw hangs from its wrist
    r, lag, dip = tip * c(1, 0.40), tip * c(1, 0.50), c(2, 0.27)         # over the right side at .40, the left at .90
    y, ych = 4.2 * c(2, 0.42), 5.4 * c(2, 0.60)                          # its bottom rises first, its shoulders after; each sinks on to the paw that has just landed
    p['lean'], p['hip'], p['chest'] = -r, (-1.5 * r, 61 + y, -29 + 1.6 * c(2, 0.1)), (-1.2 * lag, 61.5 + ych, 29)
    p['hip_w'], p['chest_w'], p['belly'] = 7.0 * c(1, 0.0), 6.0 * c(1, 0.18), -1.0 - 2.0 * c(2, 0.05)
    p['hip_p'], p['chest_p'] = 1 - 2.5 * c(2, 0.42), 1 + 2.5 * c(2, 0.60)
    p['head'] = (-0.7 * lag, 110.5 + 0.5 * ych - 1.6 * dip, 63.5 + 1.2 * dip)
    p['hyaw'], p['hpitch'], p['hroll'] = hyaw - 3.0 * c(1, 0.24), 4 - 2.6 * dip, 0.8 * lag
    p['ear_l'], p['ear_r'] = 4 * c(2, 0.40), 4 * c(2, 0.44)
    return p


def going(yaw):
    a = math.radians(yaw)
    return lambda t: (SPEED * t * math.sin(a), -SPEED * t * math.cos(a) * SIN9)


for nm, yw, hy, tp in (('walk', 90, 36, 7.5), ('walk-threequarter', 45, 22, 8), ('walk-towards', 0, 0, 9), ('walk-away', 180, 180, 9), ('walk-away-threequarter', 135, 150, 8)):
    clip(nm, lambda t, yw=yw, hy=hy, tp=tp: walk(t, float(yw), float(hy), float(tp)), WALK_T, loop=True, fps=30, path=going(yw))
W0 = walk(0)
POSES['walk'] = W0
_go = lambda t: (SPEED * t * t / 1.4 if t < 0.7 else SPEED * (t - 0.35), 0)
clip('walk-start', act(0.8, [(0, STAND), (0.24, dict(hip=(3, 57, -37), chest=(3, 60, 18), chest_p=5.0, head=(1, 108, 49), hpitch=5.0, lean=3.0)),
                             (0.5, dict(hip=(-2, 61, -28), chest=(-2, 62, 31), head=(-1, 110, 66), lean=-2.0)), (0.8, W0)],
                       dict(fr=[(0.20, 0.46, 11)], bl=[(0.30, 0.52, 7)], br=[(0.48, 0.80, 8)], fl=[(0.44, 0.68, 11)]), path=_go), 0.8, 'stand', 'walk', fps=30, path=_go)
_halt = lambda t: (SPEED * (min(t, 0.6) - min(t, 0.6) ** 2 / 1.2), 0)
clip('walk-stop', act(1.0, [(0, W0), (0.36, dict(hip=(0, 61, -25), hip_p=-4.0, chest=(0, 58, 32), chest_p=-5.0, head=(0, 102, 73), hpitch=-2.0, lean=0.0, ear_l=9.0, ear_r=9.0)),
                            (0.66, dict(hip=(0, 60, -31), hip_p=2.0, chest=(0, 63, 27), chest_p=3.0, head=(0, 113, 59), hpitch=7.0, ear_l=-5.0, ear_r=-5.0)), (1.0, STAND)],
                      dict(bl=[(0.02, 0.26, 7)], fl=[(0.08, 0.34, 10)], br=[(0.30, 0.52, 7)], fr=[(0.40, 0.62, 8)]), path=_halt, lag=EARS), 1.0, 'walk', 'stand', fps=30, path=_halt)

# --- turning round: through facing us, eyes first, then the head, front paws, hips --------------------------------------------------
BACK = mirror(STAND)
POSES['back'] = BACK
clip('turn', act(1.4, [(0, STAND), (0.18, dict(hyaw=22.0, look=(-3.5, 0.0), head=(2, 108, 60), hip=(0, 60, -30))),
                       (0.42, dict(yaw=64.0, hyaw=6.0, chest_w=-14.0, hip_w=8.0, lean=3.0, hip=(3, 61, -28), chest=(4, 61, 28), head=(6, 110, 56),
                                   fl=(24, 0, 30), fr=(-33, 0, 24), bl=(26, 0, -30), br=(-26, 0, -32))),
                       (0.70, dict(fl=(36, 0, 35), fr=(-30, 0, 32), yaw=12.0, hyaw=-14.0, chest_w=-18.0, hip_w=16.0, lean=-3.0, hip=(-2, 62, -27), chest=(-1, 62, 28), head=(1, 111, 48), sprig=0.0)),
                       (1.02, dict(yaw=-52.0, hyaw=-34.0, chest_w=-14.0, hip_w=14.0, lean=3.0, look=(-1.0, 0.0), hip=(2, 61, -28), chest=(0, 61, 28), head=(-1, 110, 57), sprig=-0.8)),
                       (1.22, dict(yaw=-84.0, hyaw=-37.0, chest_w=-4.0, hip_w=6.0, lean=-1.5, look=(0.0, 0.0), hip=(0, 60, -29), chest=(0, 60.5, 29), head=(0, 109, 63), sprig=-1.0)), (1.4, BACK)],
                 dict(fr=[(0.20, 0.42, 11), (0.62, 0.86, 17), (1.06, 1.22, 7)], fl=[(0.40, 0.62, 15), (0.88, 1.06, 11), (1.24, 1.38, 5)],
                      br=[(0.28, 0.50, 7), (0.74, 0.96, 7), (1.10, 1.30, 5)], bl=[(0.48, 0.70, 7), (0.92, 1.14, 7), (1.22, 1.40, 4)]), lag=EARS, over=blink(0.62, d=0.24)), 1.4, 'stand', 'back', fps=30)
CLIPS['turn'].pose = (lambda f: lambda t: but(f(t), light=1 if t < 0.62 else -1))(CLIPS['turn'].pose)      # the light changes sides while the eyes are shut

# --- down on to its bottom, and up again -------------------------------------------------------------------------------------------
_LAP = {k: SIT[k] for k in ('fl', 'fr', 'fl_p', 'fr_p', 'fl_w', 'fr_w')}
clip('sit-down', act(1.7, [
    (0, STAND), (0.20, dict(hip=(0, 60, -31), chest=(0, 59, 30), head=(0, 105, 67), hpitch=1.0)),
    (0.46, dict(yaw=72.0, hyaw=26.0, hip=(0, 58, -37), hip_p=14.0, chest=(0, 65, 22), chest_p=15.0, head=(0, 114, 52), hpitch=6.0, broad=1.05, fl=(25, 0, 32), fr=(-25, 0, 30), bl=(28, 0, -22), br=(-28, 0, -20))),
    (0.66, dict(yaw=50.0, hyaw=17.0, hip=(0, 53, -38), hip_p=30.0, chest=(0, 73, 12), chest_p=32.0, head=(0, 121, 40), hpitch=9.0, broad=1.16, fl=(27, 0, 33), fr=(-27, 0, 33), knee=(1.0, 0.6, 0.4), elbow=(0.7, -0.2, 0.3))),
    (0.78, dict(yaw=34.0, hyaw=11.0, hip=(0, 38, -33), hip_p=46.0, chest=(0, 75, 5), chest_p=48.0, head=(0, 118, 33), hpitch=6.0, broad=1.30, fat=1.04, lid_l=0.2, lid_r=0.2, ear_l=10.0, ear_r=10.0)),      # bump
    (0.86, dict(yaw=26.0, hyaw=8.0, hip=(0, 40, -29), hip_p=52.0, chest=(0, 74, 6), chest_p=56.0, head=(0, 113, 31), hpitch=-1.0, broad=1.37, lid_l=1.0, lid_r=1.0, ear_l=-14.0, ear_r=-14.0)),              # and the rest of it arrives
    (1.10, dict(_LAP, yaw=8.0, hyaw=2.0, hip=(0, 46, -19), hip_p=64.0, chest=(0, 93, 0), chest_p=80.0, head=(0, 136, 18), hpitch=7.0, broad=1.42, fat=1.04, lid_l=0.2, lid_r=0.2, bl=(44, 13, 40), br=(-44, 13, 40), bl_p=78.0, br_p=78.0, elbow=SIT['elbow'], ear_l=2.0, ear_r=2.0)),
    (1.34, but(SIT, hip=(0, 45, -15), hip_p=70.0, chest=(0, 95, -6), chest_p=91.0, head=(0, 141, 10), hpitch=11.0, bl=(45, 17, 43), br=(-45, 17, 43), bl_p=88.0, br_p=88.0, ear_l=6.0, ear_r=6.0)),
    (1.7, SIT)],
    dict(br=[(0.16, 0.36, 6), (0.42, 0.58, 4), (0.80, 1.16, [(0.95, (-58, 9, 12), 40)])], bl=[(0.26, 0.46, 6), (0.54, 0.66, 4), (0.80, 1.18, [(0.86, (36, 7, -20), 14), (0.96, (62, 9, 10), 38)])],
         fr=[(0.34, 0.52, 7), (0.70, 1.02, 16)], fl=[(0.24, 0.42, 7), (0.66, 0.96, 16)]), lag=EARS), 1.7, 'stand', 'sit', fps=30)
clip('stand-up', act(1.5, [
    (0, SIT), (0.20, dict(hip=(0, 45, -15), hip_p=71.0, chest=(0, 94, -8), chest_p=93.0, head=(0, 139, 8), hpitch=12.0, hyaw=12.0, look=(3.0, 0.0), ear_l=7.0, ear_r=7.0)),
    (0.48, dict(yaw=25.0, hyaw=16.0, hip=(0, 43, -23), hip_p=46.0, chest=(0, 80, 8), chest_p=52.0, head=(0, 120, 36), hpitch=-1.0, look=(0.0, 0.0), broad=1.42, fl=(28, 0, 36), fr=(-28, 0, 36), bl=(43, 10, 24), br=(-43, 10, 24), bl_p=50.0, br_p=50.0)),
    (0.74, dict(yaw=52.0, hyaw=27.0, hip=(0, 47, -28), hip_p=16.0, chest=(0, 62, 22), chest_p=12.0, head=(0, 102, 58), hpitch=-6.0, broad=1.14, lid_l=0.8, lid_r=0.8, ear_l=-10.0, ear_r=-10.0, fl=(26, 0, 42), fr=(-26, 0, 44), bl=(38, 1, -10), br=(-38, 1, -10), bl_p=0.0, br_p=0.0, knee=(0.9, 0.4, 0.9))),
    (0.98, dict(yaw=76.0, hyaw=35.0, hip=(0, 67, -30), hip_p=-12.0, chest=(0, 57, 27), chest_p=-9.0, head=(0, 99, 65), hpitch=-3.0, broad=1.02, lid_l=0.0, lid_r=0.0, knee=STAND['knee'], fl=(24, 0, 34), fr=(-24, 0, 30), bl=(27, 0, -26), br=(-27, 0, -26))),
    (1.24, but(STAND, hip=(0, 62, -29), chest=(0, 65, 28), chest_p=4.0, head=(0, 116, 61), hpitch=8.0, ear_l=5.0, ear_r=5.0)), (1.5, STAND)],
    dict(fr=[(0.18, 0.44, 5), (0.58, 0.72, 4), (0.98, 1.18, 7)], fl=[(0.14, 0.40, 5), (0.52, 0.66, 4), (1.12, 1.32, 7)], bl=[(0.24, 0.42, 1), (0.48, 0.74, 5), (1.02, 1.24, 6)], br=[(0.24, 0.42, 1), (0.50, 0.73, 5), (1.20, 1.40, 6)]), lag=EARS), 1.5, 'sit', 'stand', fps=30)

# --- down on its tummy, asleep, awake -------------------------------------------------------------------------------------------------
clip('lie-down', act(1.6, [
    (0, SIT), (0.30, dict(hip_p=62.0, chest=(0, 92, 8), chest_p=74.0, head=(0, 130, 30), hpitch=-3.0, look=(0.0, -3.0))),
    (0.62, dict(yaw=30.0, hyaw=10.0, hip=(0, 45, -22), hip_p=36.0, chest=(0, 74, 14), chest_p=26.0, head=(0, 112, 46), hpitch=-2.0, look=(0.0, 0.0), broad=1.30, fl=(27, 0, 44), fr=(-27, 0, 42), bl=(41, 6, 14), br=(-41, 6, 14), bl_p=30.0, br_p=30.0)),
    (0.98, dict(yaw=56.0, hyaw=20.0, hip=(0, 50, -28), hip_p=8.0, chest=(0, 56, 24), chest_p=2.0, head=(0, 98, 62), hpitch=0.0, broad=1.14, fl=(25, 0, 66), fr=(-25, 0, 66), bl=(38, 0, -20), br=(-38, 0, -20), knee=STAND['knee'], elbow=STAND['elbow'])),
    (1.24, but(LOAF, hip=(0, 41, -30), chest=(0, 38, 25), head=(0, 74, 70), hpitch=-1.0, broad=1.20, fat=1.04, lid_l=0.7, lid_r=0.7, ear_l=-8.0, ear_r=-8.0)),
    (1.42, but(LOAF, hip=(0, 46, -30), chest=(0, 44.5, 25), head=(0, 86, 68))), (1.6, LOAF)],
    dict(fr=[(0.30, 0.56, 6), (0.62, 0.80, 5)], fl=[(0.36, 0.62, 6), (0.74, 0.92, 5)], br=[(0.44, 0.86, 5), (0.94, 1.16, 3)], bl=[(0.54, 0.92, 5), (1.0, 1.22, 3)]), lag=EARS), 1.6, 'sit', 'loaf', fps=30)
clip('loaf-up', act(1.5, [
    (0, LOAF), (0.24, dict(chest=(0, 47, 26), head=(0, 95, 68), hpitch=11.0)),
    (0.60, dict(yaw=52.0, hyaw=18.0, hip=(0, 46, -28), hip_p=12.0, chest=(0, 66, 18), chest_p=22.0, head=(0, 113, 48), hpitch=4.0, fl=(26, 0, 42), fr=(-26, 0, 44), bl=(40, 2, -8), br=(-40, 2, -8))),
    (0.86, dict(yaw=24.0, hyaw=8.0, hip=(0, 43, -24), hip_p=44.0, chest=(0, 80, 6), chest_p=54.0, head=(0, 121, 32), hpitch=2.0, broad=1.46, fl=(28, 0, 36), fr=(-28, 0, 36), bl=(43, 10, 24), br=(-43, 10, 24), bl_p=50.0, br_p=50.0, knee=SIT['knee'], ear_l=-8.0, ear_r=-8.0)),
    (1.18, but(SIT, hip=(0, 45, -15), hip_p=71.0, chest=(0, 95, -7), chest_p=92.0, head=(0, 139, 8), hpitch=11.0, bl=(45, 18, 44), br=(-45, 18, 44), bl_p=88.0, br_p=88.0, ear_l=5.0, ear_r=5.0)), (1.5, SIT)],
    dict(fr=[(0.14, 0.40, 6), (0.62, 0.80, 5), (0.92, 1.22, 4)], fl=[(0.26, 0.52, 6), (0.68, 0.86, 5), (0.98, 1.28, 4)], br=[(0.34, 0.54, 4), (0.56, 1.00, 5), (1.02, 1.2, 1)], bl=[(0.38, 0.57, 4), (0.62, 1.04, 5), (1.06, 1.2, 1)]), lag=EARS), 1.5, 'loaf', 'sit', fps=30)
clip('fall-asleep', act(2.4, [
    (0, LOAF), (0.55, dict(head=(0, 78, 69), hpitch=-3.0, lid_l=0.55, lid_r=0.55, ear_l=-5.0, ear_r=-5.0)), (0.85, dict(head=(0, 72, 70), hpitch=-9.0, lid_l=0.85, lid_r=0.85)),
    (1.0, dict(head=(0, 85, 68), hpitch=8.0, lid_l=0.15, lid_r=0.15, ear_l=6.0, ear_r=6.0)), (1.35, dict(head=(0, 82, 68), hpitch=4.0, lid_l=0.5, lid_r=0.5, ear_l=0.0, ear_r=0.0)),
    (2.0, but(NAP, head=(0, 66, 70), hpitch=-1.0, cheek=0.6)), (2.4, NAP)], lag=EARS), 2.4, 'loaf', 'nap', fps=30)
clip('wake', act(1.6, [
    (0, NAP), (0.30, dict(ear_l=4.0, ear_r=-6.0, lid_l=0.75, lid_r=1.0)), (0.62, dict(head=(0, 75, 70), hpitch=2.0, hroll=3.0, cheek=0.0, lid_l=0.5, lid_r=0.6)), (0.82, dict(lid_l=1.0, lid_r=1.0)),
    (1.14, dict(head=(0, 87, 67), hpitch=11.0, hroll=0.0, lid_l=0.3, lid_r=0.3, ear_l=6.0, ear_r=6.0)), (1.6, LOAF)], lag=EARS, over=blink(1.36, d=0.2)), 1.6, 'nap', 'loaf', fps=30)
def rubbing(t):
    """One fist goes round on its eye, two and a half times; its head leans into it."""
    e = hold(t, 0.44, 1.34, 0.1)
    a = TAU * (t - 0.44) / 0.36
    return dict(fr=(4.5 * e * math.cos(a), 4.0 * e * math.sin(a), 0), hroll=-2.5 * e * math.sin(a), head=(-1.2 * e * math.cos(a), 0, 0))


clip('wake_up', seat([
    (0, SIT), (0.20, dict(head=(0, 133, 21), hpitch=0.0, hroll=4.0, lid_l=1.0, lid_r=1.0, ear_l=-9.0, ear_r=-9.0)),
    (0.42, dict(chest=(0, 92, 6), chest_p=77.0, head=(-3, 128, 27), hpitch=-3.0, hroll=-7.0, fr=(-41, 112, 72), fr_p=62.0, fr_w=-48.0, elbow=(0.9, -0.6, 0.1))), (1.34, {}),      # rubs the sleep out of one eye
    (1.58, dict(chest=(0, 97, -1), chest_p=84.0, head=(0, 142, 13), hpitch=11.0, hroll=0.0, lid_l=0.0, lid_r=0.0, ear_l=9.0, ear_r=9.0, wide=1.08, fr=(-48, 66, 46), fr_p=-40.0, fr_w=-12.0)), (2.0, SIT)],
    over=rubbing), 2.0, 'sit', 'sit', fps=15, fast=[(0.2, 0.42), (1.34, 1.6)])

# --- small moves, sitting ----------------------------------------------------------------------------------------------------------------
clip('ear_flick', seat([(0, SIT), (0.14, dict(hroll=5.0, hyaw=-9.0, look=(-3.0, 2.5))), (0.72, {}), (0.95, SIT)],      # something at its ear: it twitches it twice, and looks up that way
    over=lambda t: dict(ear_r=-44 * bump(t, 0.04, 0.24) + 14 * bump(t, 0.18, 0.34) - 40 * bump(t, 0.34, 0.54) + 12 * bump(t, 0.48, 0.66))), 0.95, 'sit', 'sit', fps=30)
clip('sit_and_look', seat([
    (0, SIT), (0.12, dict(look=(-3.5, 0.0))), (0.48, dict(hyaw=-32.0, hpitch=9.0, chest_w=-9.0, chest=(-3, 93, 0), lean=-2.0, head=(-5, 138, 17), look=(-1.0, 0.0), ear_l=6.0, ear_r=6.0)), (0.80, dict(ear_l=-8.0)), (0.95, dict(ear_l=6.0)), (1.20, {}), (1.30, dict(look=(3.5, -1.0))),
    (1.56, dict(hyaw=0.0, hpitch=1.0, head=(0, 135, 19))), (1.92, dict(hyaw=32.0, hpitch=9.0, hroll=0.0, chest_w=9.0, chest=(3, 93, 0), lean=2.0, head=(5, 138, 17), look=(1.0, 0.0))), (2.2, dict(hroll=7.0)), (2.75, {}), (3.4, SIT)],
    over=both(blink(1.5, 3.0), breathe(1.7, 1.4, 1.2))), 3.4, 'sit', 'sit', fps=15)
clip('listen', seat([
    (0, SIT), (0.10, dict(ear_l=2.0)), (0.22, dict(ear_l=22.0, ear_r=8.0, wide=1.06)), (0.50, dict(hyaw=-18.0, hroll=-12.0, hpitch=9.0, head=(-4, 139, 16), look=(3.5, 1.5))), (1.18, {}),
    (1.44, dict(hyaw=0.0, hroll=4.0, look=(0.0, 0.0), ear_l=0.0, ear_r=0.0, wide=1.0)), (1.8, SIT)],
    over=both(blink(1.38), lambda t: dict(ear_l=-12 * bump(t, 0.75, 1.0)))), 1.8, 'sit', 'sit', fps=15)
clip('yawn', seat([
    (0, SIT), (0.35, dict(hip_p=63.0, chest=(0, 93, 4), chest_p=79.0, head=(0, 131, 25), hpitch=1.0, lid_l=0.4, lid_r=0.4, mouth=0.10)),
    (0.95, dict(hip_p=70.0, chest=(0, 98, -3), chest_p=92.0, head=(4, 142, 6), hpitch=24.0, hroll=5.0, lid_l=1.0, lid_r=1.0, mouth=1.0, ear_l=-16.0, ear_r=-16.0, fr=(-27, 108, 72), fr_p=44.0, fr_w=-34.0, elbow=(0.9, -0.6, 0.1))),
    (1.38, dict(hroll=-3.0, hpitch=26.0, head=(-2, 143, 5), mouth=0.95)), (1.66, dict(hip_p=63.0, chest=(0, 92, 5), chest_p=79.0, head=(0, 131, 26), hpitch=0.0, hroll=0.0, mouth=0.0, ear_l=0.0, ear_r=0.0, lid_l=0.75, lid_r=0.75)),
    (1.80, dict(fr=SIT['fr'], fr_p=SIT['fr_p'], fr_w=SIT['fr_w'])), (2.3, SIT)],
    over=lambda t: dict(mouth=0.16 * bump(t, 1.72, 1.88) + 0.12 * bump(t, 1.92, 2.08))), 2.3, 'sit', 'sit', fps=15)
clip('sneeze', seat([
    (0, SIT), (0.25, dict(wide=1.08, hpitch=9.0)), (0.58, dict(chest=(0, 97, -3), chest_p=89.0, head=(0, 141, 11), hpitch=17.0, lid_l=0.45, lid_r=0.45, mouth=0.15, wide=1.0)),
    (0.74, dict(hpitch=14.0, lid_l=0.1, lid_r=0.1, mouth=0.0)),                                          # a false stop
    (1.00, dict(hip_p=73.0, chest=(0, 99, -9), chest_p=99.0, head=(0, 143, -1), hpitch=30.0, lid_l=1.0, lid_r=1.0, mouth=0.5, ear_l=-18.0, ear_r=-18.0, **pair('f', (44, 64, 40), p=-40.0))),
    (1.10, dict(hip=(0, 43, -14), hip_p=52.0, chest=(0, 80, 14), chest_p=52.0, head=(0, 110, 47), hpitch=-26.0, mouth=0.8, broad=1.52, ear_l=22.0, ear_r=22.0, **pair('f', (46, 54, 60), p=-20.0), **pair('b', (45, 24, 46), p=96.0))),
    (1.28, dict(hip=(0, 47, -14), hip_p=63.0, chest=(0, 91, 4), chest_p=80.0, head=(0, 134, 22), hpitch=2.0, mouth=0.0, broad=1.40, ear_l=-10.0, ear_r=-10.0, lid_l=0.0, lid_r=0.0, wide=1.14, **pair('b', (45, 13, 42), p=80.0))),
    (1.40, dict(fr=(-34, 70, 62), fr_p=0.0)), (1.56, dict(chest=(0, 91, 7), chest_p=76.0, head=(-3, 129, 27), hpitch=-4.0, hroll=-7.0, wide=1.0, lid_l=1.0, lid_r=1.0, fr=(-8, 96, 76), fr_p=58.0, fr_w=-24.0, elbow=(0.9, -0.6, 0.1))), (1.92, {}),      # and wipes its nose
    (2.08, dict(chest=(0, 95, 0), chest_p=84.0, head=(0, 138, 17), hpitch=7.0, hroll=0.0, lid_l=0.0, lid_r=0.0, fr=(-36, 66, 54), fr_p=-20.0)), (2.4, SIT)],
    over=lambda t: (lambda w: dict(fr=(7 * w, 0, 0), hroll=-3 * w, head=(1.5 * w + 0.0, 0.8 * wave(t, 0.1, 0.32, 2, 0.3), 0)))(wave(t, 1.56, 1.92, 1.5, 0.15))), 2.4, 'sit', 'sit', fps=15, fast=[(1.0, 1.6), (1.9, 2.1)])


def shaking(a, b, hz, size=20.0):
    """It starts at the nose and runs down the body; each part a little later and smaller."""
    def at(t, late, k):
        u = t - late
        if not a < u < b:
            return 0.0
        v = (u - a) / (b - a)
        return k * math.sin(TAU * hz * (u - a)) * float(K.ease(v / 0.18)) * (1 - v) ** 0.7
    return lambda t: dict(hroll=at(t, 0, size), hyaw=at(t, 0, size * 0.5), chest_w=at(t, 0.05, size * 0.5), lean=at(t, 0.05, size * 0.35), hip_w=at(t, 0.10, size * 0.2), ear_l=at(t, 0.06, -size), ear_r=at(t, 0.06, size),
                          head=(at(t, 0, size * 0.25), 0, 0), chest=(at(t, 0.05, size * 0.12), 0, 0), hip=(at(t, 0.1, size * 0.05), 0, 0), fl=(at(t, 0.08, 2.5), 0, 0), fr=(at(t, 0.08, 2.5), 0, 0))


clip('shake_off', seat([(0, SIT), (0.24, dict(chest=(0, 92, 7), chest_p=77.0, head=(0, 129, 28), hpitch=-4.0, lid_l=1.0, lid_r=1.0, **pair('f', (40, 40, 42)))), (1.04, {}), (1.26, dict(chest=(0, 96, 0), head=(0, 140, 15), hpitch=9.0, ear_l=6.0, ear_r=6.0)), (1.5, SIT)],
                       over=shaking(0.20, 1.10, 4.4)), 1.5, 'sit', 'sit', fps=15, fast=[(0.2, 1.2)])


def look_at(hy, hp):
    return but(SIT, hyaw=hy, hpitch=7 + hp, look=(hy * 0.06, hp * 0.10), head=(hy * 0.10, 138 + hp * 0.10, 17 + abs(hy) * 0.03), chest_w=hy * 0.14, lean=hy * 0.05, ear_l=6.0, ear_r=6.0)


LOOKS_AT = [(x, y) for y in (14, 0, -14) for x in (-42, -28, -14, 0, 14, 28, 42)]
clip('look_at_cursor', lambda t: look_at(*LOOKS_AT[min(20, round(t * 10))]), 2.0, fps=10, note='a grid, 7 across and 3 up, not a move')

# washing: both paws, one cheek and then the other
_W = dict(chest=(0, 91, 8), chest_p=75.0, head=(0, 127, 30), hpitch=-4.0, lid_l=1.0, lid_r=1.0, **pair('f', (47, 104, 70), p=62.0, w=-48.0), elbow=(0.9, -0.6, 0.1))


def washing(t0, T):
    def f(t):
        if not t0 < t < t0 + T:
            return {}
        s, e = math.sin(TAU * (t - t0) / 1.0), float(K.ease((t - t0) / 0.2) * K.ease((t0 + T - t) / 0.2))
        c = math.sin(TAU * (t - t0) / 1.0 + 1.2)
        return dict(hroll=7 * s * e, lean=1.5 * s * e, fl=(2 * c * e, -11 * s * e, 0), fr=(2 * c * e, 11 * s * e, 0), ear_l=min(0, -14 * s * e), ear_r=min(0, 14 * s * e), head=(2.5 * s * e, 0, 0))
    return f


clip('groom', seat([
    (0, SIT), (0.22, dict(chest=(0, 93, 5), head=(0, 133, 24), hpitch=1.0, fr=(-40, 84, 62), fr_p=20.0, fr_w=-30.0, elbow=(0.9, -0.6, 0.1))), (0.34, dict(fl=(40, 80, 60), fl_p=16.0, fl_w=-30.0, lid_l=0.6, lid_r=0.6)), (0.58, _W), (2.6, _W),
    (2.92, dict(head=(-4, 131, 26), hpitch=-6.0, hroll=-6.0, lid_l=0.2, lid_r=0.2, fl=SIT['fl'], fl_p=-62.0, fl_w=-12.0, fr=(-10, 84, 74), fr_p=66.0, fr_w=-10.0, look=(0.0, -3.0))),   # looks at its paw
    (3.16, dict(tongue=0.9, fr=(2, 88, 76))), (3.38, dict(tongue=0.0, hroll=0.0)), (3.52, dict(lid_l=0.0, lid_r=0.0, head=(0, 137, 19), look=(0.0, 0.0))), (3.9, SIT)],
    over=washing(0.58, 2.0)), 3.9, 'sit', 'sit', fps=15)

# --- the long bow, and the rest of the big ones that need the floor ----------------------------------------------------------------------------
clip('stretch', act(3.4, [
    (0, SIT), (0.42, dict(yaw=34.0, hyaw=12.0, hip=(0, 45, -22), hip_p=40.0, chest=(0, 74, 15), chest_p=26.0, head=(0, 112, 46), hpitch=0.0, broad=1.28, lid_l=0.2, lid_r=0.2, fl=(27, 0, 46), fr=(-27, 0, 48), bl=(38, 6, 6), br=(-38, 6, 6), bl_p=16.0, br_p=16.0)),
    (0.82, dict(yaw=72.0, hyaw=26.0, hip=(0, 62, -32), hip_p=-6.0, chest=(0, 56, 24), chest_p=-8.0, head=(0, 100, 60), hpitch=2.0, broad=1.04, bl=(27, 0, -30), br=(-27, 0, -26), knee=STAND['knee'], elbow=STAND['elbow'])),
    (1.30, dict(hip=(0, 80, -34), hip_p=-26.0, chest=(0, 40, 22), chest_p=-14.0, belly=-5.0, head=(0, 88, 58), hpitch=20.0, hyaw=30.0, lid_l=1.0, lid_r=1.0, fl=(27, 0, 80), fr=(-27, 0, 88), ear_l=-14.0, ear_r=-14.0)),
    (1.58, dict(mouth=0.9, head=(0, 90, 56), hpitch=25.0)), (1.90, dict(hip=(0, 82, -34), mouth=0.4)), (2.06, dict(mouth=0.0)),
    (2.44, dict(yaw=52.0, hyaw=18.0, hip=(0, 50, -30), hip_p=14.0, chest=(0, 66, 18), chest_p=20.0, belly=0.0, head=(0, 110, 48), hpitch=-1.0, broad=1.14, ear_l=0.0, ear_r=0.0, fl=(26, 0, 42), fr=(-26, 0, 44), bl=(40, 2, -8), br=(-40, 2, -8), bl_p=0.0, br_p=0.0)),      # and home the way it sits up from a nap
    (2.76, dict(yaw=24.0, hyaw=8.0, hip=(0, 43, -24), hip_p=44.0, chest=(0, 80, 6), chest_p=54.0, head=(0, 120, 32), hpitch=0.0, broad=1.46, fl=(28, 0, 36), fr=(-28, 0, 36), bl=(43, 10, 24), br=(-43, 10, 24), bl_p=50.0, br_p=50.0, knee=SIT['knee'], elbow=SIT['elbow'])),
    (3.08, but(SIT, hip=(0, 45, -15), hip_p=71.0, chest=(0, 95, -7), chest_p=92.0, head=(0, 140, 9), hpitch=11.0, lid_l=0.2, lid_r=0.2, bl=(45, 18, 44), br=(-45, 18, 44), bl_p=88.0, br_p=88.0)), (3.4, SIT)],
    dict(fr=[(0.12, 0.38, 6), (0.92, 1.16, 8), (2.10, 2.34, 7), (2.52, 2.70, 5), (2.82, 3.12, 4)], fl=[(0.20, 0.46, 6), (1.02, 1.26, 8), (2.20, 2.44, 7), (2.58, 2.76, 5), (2.88, 3.18, 4)],
         br=[(0.36, 0.60, 5), (0.62, 0.80, 4), (2.18, 2.38, 4), (2.52, 2.82, 5), (2.84, 3.10, 1)], bl=[(0.46, 0.68, 5), (0.70, 0.88, 4), (2.24, 2.43, 4), (2.58, 2.88, 5), (2.88, 3.10, 1)]),
    lag=EARS, over=lambda t: dict(hip=(3.0 * wave(t, 1.3, 2.0, 1.5), 0.7 * wave(t, 1.35, 1.7, 3), 0), hip_w=4 * wave(t, 1.3, 2.0, 1.5))), 3.4, 'sit', 'sit', fps=30)

# Every change of pose goes at one gentle speed, from a soft start to a soft stop, and its body stays as big as it is.
for nm, k in (('sit-down', 0.7), ('stand-up', 0.7), ('lie-down', 0.8), ('loaf-up', 0.8), ('stretch', 0.0)):          # the stretch has its own time: in, a long hold with a yawn in it, and out
    CLIPS[nm].pose = steady(model, flow(CLIPS[nm].pose, CLIPS[nm].T, k) if k else CLIPS[nm].pose, CLIPS[nm].T)
CLIPS['turn'].pose = flow(CLIPS['turn'].pose, CLIPS['turn'].T, 0.5)

# --- the somersault ----------------------------------------------------------------------------------------------------------------------------------
# A body along a line pitched P (74 sitting, 0 on all fours, -90 on its crown, -286 sitting again), its middle at the origin and
# then set down so that its lowest point is on the floor. Everything else is measured from that line.
SIT_P, SIT_D = math.degrees(math.atan2(49, 14)), math.hypot(49, 14)


def _tumble(q):
    a = math.radians(q['P'])
    e, n = np.array([0, math.sin(a), math.cos(a)]), np.array([0, math.cos(a), -math.sin(a)])
    P = lambda x, along, up: np.array([x, 0, 0]) + e * along + n * up
    R = K.rot(q['hyaw'], q['hp'], q['hroll']) @ K.rot(-q['face'])        # the head turns to us about its own neck, whichever way up it is
    ry, rp, rr = (math.degrees(v) for v in (math.atan2(R[0, 2], R[2, 2]), math.asin(max(-1, min(1, R[1, 2]))), math.atan2(R[1, 0] * -1, R[1, 1])))
    out = dict(SIT, yaw=q['yaw'], hyaw=ry, hpitch=rp, hroll=rr, broad=q['broad'], fat=q['fat'], lid_l=q['lid'], lid_r=q['lid'], happy=q['happy'], mouth=q['mouth'], look=q['look'], ear_l=q['ear'], ear_r=q['ear'] + q['near'],
               cheek=q['cheek'], lean=q['lean'], wide=q['wide'])
    d = q['d'] / 2
    hip, chest = P(0, -d, 0), P(0, d, 0)
    out['hip'], out['chest'], out['hip_p'], out['chest_p'] = hip, chest, q['P'] - q['curl'] * 0.35 + 0.0, q['P'] + q['curl'] * 0.35
    out['head'] = chest + P(q['tip'], q['ha'], q['hu'])
    for f, k in (('fl', 'arm'), ('fr', 'arm'), ('bl', 'leg'), ('br', 'leg')):
        x, along, up = q[k]
        sd = 1 if f[1] == 'l' else -1
        off = q['odd'] if f in ('fr', 'bl') else 0.0
        out[f] = P(sd * x, along + off, up)
        out[f + '_p'], out[f + '_w'] = q['P'] + q[k + '_p'], q[k + '_w']
    turn = lambda v: tuple(float(z) for z in np.array([v[0], 0, 0]) + n * v[1] + e * v[2])
    out['elbow'], out['knee'] = turn(q['el']), turn(q['kn'])
    return out


def _lowest(p):
    """The lowest point of the body and head (and hind paws while they are what it stands on), and which bit of it that is."""
    s = model(p)
    best = None
    for g in ('torso', 'head', 'fl', 'fr', 'bl', 'br'):
        for f in s.groups[g].forms:
            if f.kind != 'egg':
                continue
            u = f.R.T @ np.array([0, 1.0, 0])
            k = -(f.r ** 2 * u) / np.linalg.norm(f.r * u)
            y = f.c + f.R @ k
            if g[0] == 'f' and p['yaw'] > 50:                            # its palms are set down by hand (rolling)
                continue
            if best is None or y[1] < best[0]:
                best = (y[1], f, k)
    return best


def _mix_sit():
    """SIT, in _tumble's own numbers, so that the clip starts and ends on it."""
    a = math.radians(SIT_P)
    e, n = np.array([0, math.sin(a), math.cos(a)]), np.array([0, math.cos(a), -math.sin(a)])
    mid, ch = np.array([0, 70.5, -7.0]), np.array([0, 95.0, 0])
    loc = lambda v, o: (float(v[0]), float((np.array(v) - o) @ e), float((np.array(v) - o) @ n))
    _, ha, hu = loc((0, 138, 17), ch)
    inv = lambda v: (float(v[0]), float(np.array([0, v[1], v[2]]) @ n), float(np.array([0, v[1], v[2]]) @ e))
    return dict(P=SIT_P, d=SIT_D, curl=18.0, yaw=0.0, hyaw=0.0, hp=7.0, hroll=0.0, tip=0.0, ha=ha, hu=hu, broad=1.42, fat=1.04, lid=0.0, happy=0.0, mouth=0.0, look=(0.0, 0.0), ear=0.0, cheek=0.0, lean=0.0, wide=1.0, odd=0.0, face=0.0,
                arm=loc(SIT['fl'], mid), arm_p=-62.0 - SIT_P, arm_w=-12.0, leg=loc(SIT['bl'], mid), leg_p=82.0 - SIT_P, leg_w=10.0, el=inv(SIT['elbow']), kn=inv(SIT['knee']), up=0.0)


ROLL_T, PALMS = 4.0, (0.70, 1.00, 1.26, 1.50)                             # when its forepaws reach for the floor, land, let go, and are back round its shins
TURNS, SPIN = (0.64, 1.04, 2.12, 2.36), 270.0                             # it tips forward, turns at one speed, SPIN degrees a second, and comes to rest sitting


def _spun(t):
    """How far it has gone over by then, in degrees: speeding up evenly, one speed, slowing down evenly."""
    a, b, c, d = TURNS
    u, v, w = min(max(t - a, 0), b - a), min(max(t - b, 0), c - b), min(max(t - c, 0), d - c)
    return SPIN * (u * u / (2 * (b - a)) + v + w - w * w / (2 * (d - c)))


@functools.lru_cache(None)
def rolling():
    """pose(t) and path(t) of the roll. In the air of it nothing changes but the angle: it is one shape, a ball with its chin on its chest and its
    arms round its shins, that turns at one speed. The path is where the touching point stays still, worked out in small steps."""
    S = _mix_sit()
    S = but(S, tuck=S['hp'] - S['P'], near=0.0)                           # near: how much further back the ear on our side lies
    knees, back = (1.0, 0.4, 0.7), 88.0
    ball = dict(yaw=90.0, hyaw=90.0, face=54.0, broad=1.32, fat=1.13, d=42.0, curl=50.0, ha=6.0, hu=-30.0, arm=(61, -22, -40), arm_p=30.0, arm_w=20.0, leg=(34, -27, -50), leg_p=34.0, leg_w=8.0,
                kn=knees, el=(0.9, 0.2, -0.6), lid=1.0, happy=1.0, ear=-60.0, tuck=-48.0, look=(0.0, 0.0))
    keys = [(0, S), (0.24, dict(hyaw=30.0, look=(3.0, 0.0), ear=8.0)),                             # over there?
            (0.60, dict(hyaw=32.0, tuck=-70.0, curl=10.0, ear=-8.0, look=(2.0, 0.0), arm=(47, 6, -34), arm_p=-70.0, broad=1.46, lid=0.2)),      # rocks back
            (1.00, dict(yaw=64.0, hyaw=70.0, face=36.0, d=48.0, curl=30.0, tuck=-36.0, ha=28.0, hu=-6.0, broad=1.36, fat=1.09, arm=(54, 34, -50), arm_p=-30.0, look=(0.0, 0.0), lid=0.2, ear=8.0,
                        leg=(38, -18, -46), leg_p=-20.0, kn=knees, el=(0.6, -0.2, -0.8))),                         # both paws down ahead, and its head goes in between them
            (1.26, ball), (1.54, {}), (1.82, dict(ear=6.0, near=-66.0)), (2.02, {}),                    # the near ear stays down till its head is up: on the end of the black band it was a paw                                                                             # over
            (2.24, dict(yaw=62.0, hyaw=58.0, face=30.0, d=48.0, curl=26.0, ha=30.0, hu=-14.0, broad=1.40, fat=1.09, lid=0.6, ear=8.0, near=-44.0, arm=(58, 0, -38), arm_p=-60.0, leg=(44, -36, -46), leg_p=16.0, leg_w=14.0)),      # it opens as it comes up
            (2.48, dict(yaw=18.0, hyaw=14.0, face=6.0, d=SIT_D, curl=16.0, ha=S['ha'], hu=S['hu'], broad=1.44, fat=1.04, lid=0.0, happy=0.0, wide=1.05, ear=-10.0, near=0.0, arm=(60, 18, -31), arm_p=-52.0, arm_w=0.0,
                        leg=S['leg'], leg_p=S['leg_p'], leg_w=10.0, kn=S['kn'], el=S['el'])),
            (2.74, dict(yaw=0.0, hyaw=0.0, face=0.0, tuck=S['tuck'], curl=S['curl'], broad=1.42, wide=1.0, ear=0.0)),
            (3.16, dict(happy=1.0, lid=1.0, arm=(86, 58, -4), arm_p=30.0, arm_w=-20.0)), (3.32, dict(arm=(84, 53, -6))), (3.48, dict(arm=(86, 58, -4))), (3.60, {}), (ROLL_T, S)]      # ta-da
    full, cur = [], {}
    for t, d in keys:
        cur = {**cur, **d}
        full.append((t, cur))
    f = keyed(full)

    def at(t):
        q = f(t)
        over = S['P'] - 360 - (back - _spun(9.0))                        # it comes up a little too far, and sinks back
        q['P'] = S['P'] + (back - S['P']) * float(K.ease((t - 0.22) / 0.40)) - _spun(t) + over * float(K.ease((t - TURNS[3] + 0.05) / 0.45))
        q['hp'] = q['P'] + q['tuck']                                     # its head goes round with its body
        return _tumble(q)
    n = round(ROLL_T * 60)
    low = np.array([_lowest(at(i / 60))[0] for i in range(-12, n + 13)])     # how high it has to be to touch the floor, evened out over a tenth of a second: one swing up and down, no bump
    soft = np.exp(-0.5 * (np.arange(-12, 13) / 4.0) ** 2)
    low = np.convolve(low, soft / soft.sum(), 'valid')

    def raw(t):
        p = at(t)
        y0 = float(np.interp(t * 60, np.arange(n + 1), low))
        free = float(K.ease(t / 0.10) * K.ease((ROLL_T - t) / 0.10))     # sitting still it keeps SIT's own height
        lift = -y0 * free + 70.5 * (1 - free) if free < 1 else -y0
        for k in ('hip', 'chest', 'head', 'fl', 'fr', 'bl', 'br'):
            p[k] = p[k] + np.array([0, lift, -7.0 * (1 - free) if free < 1 else 0.0])
        return p
    go, x = [0.0], 0.0
    prev = raw(0.0)
    for i in range(1, n + 1):
        t = i / 60
        now = raw(t)
        if TURNS[0] < t < 2.60:                                               # while it rolls, the point on the floor stays where it is
            _, form, k = _lowest(prev)
            gname, j = next((g, j) for g, G_ in model(prev).groups.items() for j, q in enumerate(G_.forms) if np.allclose(q.c, form.c) and np.allclose(q.r, form.r))
            a, b = model(prev).groups[gname].forms[j], model(now).groups[gname].forms[j]
            x -= float(((b.c + b.R @ k) - (a.c + a.R @ k))[0]) * float(K.ease((2.60 - t) / 0.25))
        go.append(x)
        prev = now

    def path(t):
        u = min(max(t * 60, 0), n)
        i = min(int(u), n - 1)
        return (go[i] + (go[i + 1] - go[i]) * (u - i), 0.0)

    on = raw(1.16)
    mid = path(1.16)[0] + float((K.rot(on['yaw']) @ np.array(on['head'], float))[0]) - 14.0         # by its collar: further on, the arm would lie across its face

    def pose(t):
        if t <= 0:
            return dict(SIT)
        if t >= ROLL_T - 1e-6:
            return dict(SIT)
        p = raw(t)
        k = float(K.ease((t - PALMS[0]) / (PALMS[1] - PALMS[0])) * K.ease((PALMS[3] - t) / (PALMS[3] - PALMS[2])))
        if k > 0:                                                        # the palms stay flat where they were put, a head's width apart
            B = K.rot(p['yaw'])
            for f, sd in (('fl', 1), ('fr', -1)):
                there = B.T @ np.array([mid - path(t)[0], 16 * 4 * k * (1 - k), -sd * 58.0])
                p[f] = p[f] + (there - p[f]) * k
                p[f + '_p'], p[f + '_w'] = p[f + '_p'] * (1 - k), p[f + '_w'] * (1 - k)
        return {k: tuple(float(v) for v in q) if isinstance(q, np.ndarray) else q for k, q in p.items()}
    return pose, path


clip('panda_roll', lambda t: rolling()[0](t), ROLL_T, 'sit', 'sit', fps=30, fast=[(3.1, 3.55, 15)], path=lambda t: rolling()[1](t))
