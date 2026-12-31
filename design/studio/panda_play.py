"""The panda off the floor and showing off: held, thrown, landing, dizzy, climbing, hopping, hello, tickled, dancing, flying.

Kept apart from panda_clips.py so that a change to one does not redraw the other. Every jump here has its crouch drawn
in: the game must start its own lift at the time in the clip's `path`, not at the clip's first frame.
"""
import math

import kit as K
from kit_act import act, add, blink, both, bump, hold, wave
from kit_out import Clip
from scene_parts import faced
from panda_clips import BACK, EARS, G, POSES, SPECIES, TAU, breathe, but, mirror, pair, rest, seat, shaking
from panda_model import LOOKS, SIT, STAND, model
from panda_poses import AIR, HELD, WALL
from pu_flow import flow
from transition import steady

USES = ('panda_model', 'panda_poses', 'panda_clips', 'panda_play', 'kit_act', 'scene_parts', 'pu_flow', 'transition')
CLIPS = {}


def clip(name, pose, T, a=None, b=None, **k):
    CLIPS[name] = Clip(faced(name, pose), T, a, b, **k)


def jump(t0, high, x=0.0):
    """Off the floor at t0, `high` units up, under the game's own gravity: (path, when it lands)."""
    v = math.sqrt(2 * G * high)
    air = 2 * v / G

    def path(t):
        u = min(max(t - t0, 0.0), air)
        return (x * u / air, v * u - G * u * u / 2)
    return path, t0 + air


ARMS = lambda x, y, z, p=0.0, w=0.0: pair('f', (x, y, z), p=p, w=w)
SOLES = lambda x, y, z, p=82.0, w=10.0: pair('b', (x, y, z), p=p, w=w)
UP = dict(elbow=(1.0, -0.5, 0.1))

# --- picked up, held, let go -------------------------------------------------------------------------------------------------------------
clip('pickup', seat([
    (0, SIT), (0.13, dict(hip=(0, 47, -14), hip_p=76.0, chest=(0, 106, -1), chest_p=87.0, broad=1.28, head=(0, 146, 18), hpitch=-2.0, ear_l=-14.0, ear_r=-14.0, wide=1.14, **ARMS(56, 84, 26, -30, 20), **UP)), (0.26, dict(hip=(0, 48, -4), chest=(0, 105, 0), head=(0, 145, 20), y=14.0, mouth=0.2, **SOLES(33, 0, 27, 36, 8))),
    (0.38, but(HELD, y=31.0, hip_p=88.0, head=(0, 141, 20), hpitch=-7.0, mouth=0.35, wide=1.14, **ARMS(68, 90, 24, -30, 24), **pair('b', (24, -18, 8), p=-32.0, w=6.0))), (0.60, HELD)]), 0.60, 'sit', 'held', fps=30)


def dangling(t, T=1.6):
    """It hangs from the scruff: the body swings, its feet a beat behind that, its arms a beat behind the shoulders."""
    q = lambda late: math.sin(TAU * t / T - late) + math.sin(late)
    a, legs, toes, arms = q(0.0), q(0.6), q(1.0), q(0.5)
    k = math.sin(2 * TAU * t / T)
    return dict(lean=8.0 * a, chest=(2 * a, 0, 0), hip=(9 * a, 0, 0), hip_w=5 * legs, bl=(15 * legs, 1.5 * k, 4 * toes), br=(15 * legs, -1.5 * k, -4 * toes), bl_w=5 * toes, br_w=-5 * toes, bl_p=5 * toes, br_p=-5 * toes,
                fl=(5 * arms, 1.5 * arms, 0), fr=(5 * arms, -1.5 * arms, 0), hroll=-2.5 * a, hyaw=4 * a, ear_l=2 * k, ear_r=2 * k)


clip('held', rest(HELD, dangling, blink(1.1)), 1.6, 'held', 'held', loop=True, fps=15)
clip('let-go', seat([(0, HELD), (0.12, dict(ear_l=-20.0, ear_r=-20.0, lid_l=0.6, lid_r=0.6)), (0.26, AIR)]), 0.26, 'held', 'air', fps=30)
clip('put-down', seat([
    (0, HELD), (0.12, but(SIT, y=5.0, hip=(0, 48, -8), hip_p=74.0, chest=(0, 99, -1), chest_p=86.0, broad=1.26, head=(0, 141, 14), hpitch=3.0, look=(0.0, -3.0), **ARMS(60, 78, 26, -40, 10), **SOLES(38, 6, 34, 40))),      # it reaches for the floor
    (0.24, but(SIT, y=0.0, hip=(0, 38, -14), hip_p=56.0, chest=(0, 80, 3), chest_p=75.0, broad=1.58, fat=1.05, head=(0, 121, 24), hpitch=-1.0, lid_l=1.0, lid_r=1.0, **ARMS(58, 72, 32, -30, 10), **SOLES(47, 18, 45, 88))),
    (0.31, dict(head=(0, 114, 27), hpitch=-7.0, ear_l=10.0, ear_r=10.0, **ARMS(50, 48, 40, -50))),
    (0.54, but(SIT, hip=(0, 48, -14), chest=(0, 99, -2), broad=1.36, head=(0, 143, 13), hpitch=11.0, ear_l=-6.0, ear_r=-6.0)), (0.86, SIT)]), 0.86, 'held', 'sit', fps=30)


def wobbling(t, T=0.64):
    """A ball that wobbles: one paw at a time pokes out. The game turns the whole picture, so nothing here may turn."""
    q = lambda i: bump((t / T - i / 4) % 1.0, 0.0, 0.25)
    s = 1 - math.cos(2 * TAU * t / T)
    return dict(fr=(-9 * q(0), 3 * q(0), 6 * q(0)), bl=(9 * q(1), -3 * q(1), 7 * q(1)), fl=(9 * q(2), 3 * q(2), 6 * q(2)), br=(-9 * q(3), -3 * q(3), 7 * q(3)), broad=-0.02 * s, head=(0, 0.8 * s, 0), ear_l=5 * s, ear_r=5 * s)


clip('air', rest(AIR, wobbling), 0.64, 'air', 'air', loop=True, fps=15)
clip('land', seat([
    (0, AIR), (0.034, but(AIR, y=-2.0)),                                 # it meets the floor as fast as it fell, still a ball; then everything opens
    (0.10, but(SIT, yaw=12.0, hip=(0, 38, -14), hip_p=56.0, chest=(0, 74, 1), chest_p=80.0, head=(0, 107, 26), hpitch=-7.0, wide=1.1, broad=1.52, fat=1.05, mouth=0.2, grin=0.0, ear_l=-6.0, ear_r=-6.0, **ARMS(60, 82, 32, -20, 10), **SOLES(48, 18, 46, 74, 16))),
    (0.17, but(SIT, yaw=6.0, hip=(0, 36, -14), hip_p=53.0, chest=(0, 72, 4), chest_p=71.0, head=(0, 102, 30), hpitch=-9.0, broad=1.66, fat=1.07, cheek=0.5, lid_l=1.0, lid_r=1.0, ear_l=14.0, ear_r=14.0, **ARMS(58, 46, 40, -30), **SOLES(50, 20, 48, 92, 16))), (0.24, {}),
    (0.50, but(SIT, hip=(0, 50, -14), chest=(0, 104, -3), chest_p=88.0, head=(0, 149, 11), hpitch=13.0, broad=1.32, fat=1.02, wide=1.1, **ARMS(66, 108, 26, 10, 10), **UP)),
    (0.72, but(SIT, hip=(0, 45, -14), chest=(0, 93, -4), chest_p=88.0, lean=5.0, head=(4, 135, 12), hroll=7.0, fr=(-66, 48, 26), fr_p=-40.0, fr_w=10.0, wide=1.06)), (0.86, dict(fr=(-58, 46, 40), fr_p=-56.0)), (1.04, SIT)]), 1.04, 'air', 'sit', fps=30)


def reeling(t):
    """Its head goes round in a ring, never side to side; its shoulders follow a quarter turn behind."""
    e, k = hold(t, 0.0, 1.95, 0.3), 1 - 0.35 * t / 1.9
    a = TAU * t / 1.25
    return dict(hroll=13 * k * e * math.sin(a), head=(9 * k * e * math.sin(a), 4 * k * e * math.cos(a) - 3 * e, 5 * k * e * math.cos(a)), hpitch=9 * k * e * math.cos(a), chest=(4 * k * e * math.sin(a - 1.4), 0, 0), lean=6 * k * e * math.sin(a - 1.4),
                spin=360 * min(t, 1.9) / 0.8 * e if e > 0 else 0.0, ear_l=9 * e * math.sin(a - 0.8), ear_r=-9 * e * math.sin(a - 0.8))


clip('dizzy', seat([
    (0, SIT), (0.06, dict(lid_l=1.0, lid_r=1.0, mouth=0.1)), (0.10, dict(dizzy=1.0)), (0.13, {}), (0.20, dict(lid_l=0.0, lid_r=0.0)), (0.26, dict(mouth=0.2, **ARMS(66, 22, 24, -10, 20))), (1.86, {}), (1.92, dict(lid_l=1.0, lid_r=1.0)), (1.96, dict(dizzy=0.0)), (1.99, {}),
    (2.06, dict(lid_l=0.0, lid_r=0.0, lean=13.0, hip=(3, 46, -14), chest=(12, 91, 2), head=(24, 128, 18), hroll=20.0, dizzy=0.0, wide=1.16, mouth=0.35, ear_l=-14.0, ear_r=14.0, fl=(78, 14, 20), fr=(-52, 70, 34))),
    (2.34, dict(lean=-4.0, hip=(0, 46, -14), chest=(-3, 95, 0), head=(-6, 138, 16), hroll=-6.0, lid_l=1.0, lid_r=1.0, wide=1.0, mouth=0.0, ear_l=0.0, ear_r=0.0, fl=(48, 40, 34), fr=(-30, 112, 58), fr_p=60.0, fr_w=-30.0)),
    (2.58, dict(lean=0.0, chest=(0, 95, 0), head=(0, 138, 17), hroll=0.0)), (2.78, dict(lid_l=0.2, lid_r=0.2, fr=(-39, 70, 48), fr_p=0.0)), (3.1, SIT)],
    over=both(reeling, lambda t: dict(hyaw=8 * wave(t, 2.34, 2.66, 1.5, 0.3)))), 3.1, 'sit', 'sit', fps=15, fast=[(0, 0.3), (1.84, 2.1)])

# --- on the wall --------------------------------------------------------------------------------------------------------------------------------------
CLIMB_T, GAIN = 1.6, 38.0
_between = lambda f, a, b: float(K.ease((f - a) / (b - a)))


def climb(t, down=False):
    """A cub on a trunk: a paw reaches while the cheek holds the wall, both paws haul, the bottom hitches up. Its rise comes
    in two pulls, and between them it is still."""
    f = (-t if down else t) / CLIMB_T % 1.0
    p = dict(WALL)
    Y = GAIN / 2 * (_between(f, 0.28, 0.48) + _between(f, 0.78, 0.98))
    out = lambda a, b: math.sin(math.pi * min(1, max(0, (f - a) / (b - a))))
    for n, a, b in (('fr', 0.02, 0.24), ('fl', 0.52, 0.74)):
        x, y, z = WALL[n]
        p[n] = (x, y + GAIN * _between(f, a, b) - Y, z - 5 * out(a, b))
        p[n + '_p'] = WALL[n + '_p'] - 26 * out(a, b)
    for n, a in (('br', 0.30), ('bl', 0.39)):
        x, y, z = WALL[n]
        p[n] = (x, y + GAIN / 2 * (_between(f, a, a + 0.12) + _between(f, a + 0.5, a + 0.62)) - Y, z - 7 * (out(a, a + 0.12) + out(a + 0.5, a + 0.62)))
    pull = out(0.28, 0.48) + out(0.78, 0.98)
    sag = out(0.17, 0.30) + out(0.67, 0.80)                              # its weight drops on to its paws before each pull
    s, r = math.sin(TAU * f), out(0.0, 0.28) - out(0.5, 0.78)            # r: which paw is reaching
    p['lean'], p['chest_w'], p['hip_w'] = 0.0, 6 * r, -5 * r
    hx, hy, hz = WALL['head']
    p['chest'] = (WALL['chest'][0] + 3 * r, WALL['chest'][1] + 5 * pull - 4 * sag, WALL['chest'][2])
    p['hip'] = (WALL['hip'][0] - 2 * r, WALL['hip'][1] - 3.5 * pull - 3 * sag, WALL['hip'][2] - 2 * pull)
    p['head'] = (hx + 4 * r, hy + 4 * pull - 2 * abs(r) - 4 * sag, hz - 7 * max(0.0, r) - 6 * out(0.1, 0.5) + 3 * max(0.0, -r) - 2 * pull)
    p['hyaw'], p['hpitch'], p['hroll'] = WALL['hyaw'] - 8 * max(0.0, r) - 6 * min(0.0, r) + (0 if not down else -4), WALL['hpitch'] + 5 * pull - (16 if down else 0), 8 * abs(r) - 3 * pull
    p['lid_l'] = p['lid_r'] = 0.75 * out(0.28, 0.48) ** 2 * (0 if down else 1)      # screwed up for one pull of the two, or it is a tic
    return p


def _rise(t):
    f = t / CLIMB_T
    n, f = math.floor(f + 1e-9), f - math.floor(f + 1e-9)
    return GAIN * n + GAIN / 2 * (_between(f, 0.28, 0.48) + _between(f, 0.78, 0.98))


POSES['wall-down'] = climb(0, True)
clip('climb', climb, CLIMB_T, 'wall', 'wall', loop=True, fps=15, path=lambda t: (0, _rise(t)), note='both soles 66 units ahead of the origin: that is where the wall is')
clip('climb-down', lambda t: climb(t, True), CLIMB_T, 'wall-down', 'wall-down', loop=True, fps=15, path=lambda t: (0, _rise(CLIMB_T - t) - GAIN))
TO_WALL = 68.0                                                          # it starts with its nose at the wall, so it rears up and walks its hind feet in
_in = lambda t: (TO_WALL * float(K.ease(min(1.0, max(0.0, (t - 0.28) / 0.66)))), 0.0)
clip('wall-on', act(1.36, [
    (0, STAND), (0.28, dict(hip=(0, 49, -37), hip_p=10.0, chest=(0, 61, 18), chest_p=12.0, head=(0, 109, 46), hpitch=14.0, fat=1.03)),
    (0.62, dict(fat=1.0, hip=(0, 55, -14), hip_p=52.0, chest=(0, 96, 6), chest_p=60.0, head=(0, 146, 14), hpitch=8.0, fr=(-28, 100, 82), fr_p=70.0, fl=(28, 90, 78), fl_p=60.0, elbow=WALL['elbow'], bl=(28, 0, -20), br=(-28, 0, 2))),
    (0.94, dict(hip=(0, 52, 0), hip_p=70.0, chest=(0, 103, 6), chest_p=72.0, head=(0, 151, 0), hpitch=10.0, fr=(-26, 98, 66), fr_p=88.0, fl=(26, 122, 66), fl_p=88.0, br=(-28, 0, 14), br_p=0.0, bl=(28, 0, 10), knee=WALL['knee'])), (1.36, WALL)],
    dict(fr=[(0.28, 0.62, [(0.40, (-32, 34, 66), 10), (0.51, (-32, 74, 84), 40)]), (0.72, 0.92, 4), (1.14, 1.30, 3)], fl=[(0.36, 0.66, [(0.47, (30, 34, 66), 10), (0.58, (30, 70, 80), 36)]), (0.76, 0.94, 4), (1.18, 1.34, 3)], br=[(0.34, 0.56, 9), (0.90, 1.16, [(0.98, (-46, 14, 26), 14), (1.07, (-46, 28, 54), 56)])], bl=[(0.52, 0.76, 9), (1.10, 1.32, 5)]), path=_in, lag=EARS), 1.36, 'stand', 'wall', fps=30, path=_in)
_off = lambda t: (-TO_WALL * float(K.ease(min(1.0, max(0.0, (t - 0.12) / 0.40)))), -510.0 * max(0.0, t - 0.28) ** 2)      # it falls from the moment its feet let go; it pushes off, so it falls clear of the wall and lands clear of it
clip('wall-off', seat([
    (0, WALL), (0.16, dict(hip=(0, 46, 14), hip_p=70.0, chest=(0, 98, 8), head=(0, 148, -4), hyaw=20.0, hpitch=-6.0)), (0.27, dict(hip=(0, 50, 0), hip_p=78.0, chest=(0, 101, -4), head=(0, 150, -12), bl=(28, 16, 86), br=(-28, 34, 86))), (0.36, dict(hip=(0, 48, 0), chest=(0, 100, -6), chest_p=94.0, head=(0, 148, -14), hyaw=14.0, wide=1.14, ear_l=-14.0, ear_r=-14.0, **ARMS(50, 104, 50, 60))),
    (0.56, but(AIR, y=22.0))]), 0.56, 'wall', 'air', fps=30, path=_off)

# --- up in the air on its own account ------------------------------------------------------------------------------------------------------------------------
LOW = dict(hip=(0, 40, -14), hip_p=58.0, chest=(0, 78, 6), chest_p=68.0, broad=1.54, head=(0, 116, 30), hpitch=-4.0)
OFF = dict(hip=(0, 50, -14), hip_p=74.0, chest=(0, 105, -4), chest_p=88.0, broad=1.26, head=(0, 144, 16), hpitch=2.0)
HIT = dict(hip=(0, 38, -14), hip_p=56.0, chest=(0, 76, 4), chest_p=72.0, broad=1.60, fat=1.05, head=(0, 112, 26), hpitch=-8.0, **SOLES(49, 18, 46, 90, 14))
BOUNCE = dict(hip=(0, 48, -14), hip_p=68.0, chest=(0, 99, -1), chest_p=85.0, broad=1.36, fat=1.03, head=(0, 143, 14), hpitch=11.0)

_p, _l = jump(0.36, 38)
clip('hop', seat([
    (0, SIT), (0.08, dict(wide=1.14, ear_l=16.0, ear_r=16.0)), (0.23, dict(LOW, ear_l=-6.0, ear_r=-6.0, **ARMS(48, 44, 24, -60))), (0.30, dict(LOW, hip=(0, 37, -14), chest=(0, 73, 7), head=(0, 107, 32), hpitch=-7.0, broad=1.60)),
    (0.37, dict(OFF, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.4, **ARMS(62, 96, 28, -20, 10), **SOLES(44, 6, 38, 60))),
    (0.51, dict(head=(0, 146, 10), hpitch=8.0, ear_l=10.0, ear_r=10.0, **SOLES(46, 12, 46, 76))), (_l, dict(BOUNCE, hpitch=0.0, **ARMS(66, 104, 26))),
    (_l + 0.07, dict(HIT, wide=1.0, ear_l=-14.0, ear_r=-14.0, **ARMS(52, 46, 40, -40))), (_l + 0.14, dict(head=(0, 107, 28), hpitch=-10.0)), (_l + 0.26, dict(mouth=0.3)),
    (_l + 0.42, dict(BOUNCE, lid_l=0.0, lid_r=0.0, happy=0.0, mouth=0.0, ear_l=6.0, ear_r=6.0, **SOLES(45, 14, 42))), (_l + 0.72, SIT)]), _l + 0.72, 'sit', 'sit', fps=15, fast=[(0.06, _l + 0.42)], path=_p)

_p2, _l2 = jump(0.50, 36)


def waving(t):
    a = wave(t, 1.02, 2.02, 3, 0.15)
    return dict(fr=(-17 * a, -4 * a * a, 0), fr_w=46 * a, hroll=-3 * a)


clip('hello', seat([
    (0, SIT), (0.16, dict(hyaw=0.0, hpitch=13.0, wide=1.1, ear_l=14.0, ear_r=14.0)), (0.42, dict(LOW, wide=1.0, ear_l=-6.0, ear_r=-6.0, **ARMS(48, 44, 24, -60))), (0.52, dict(OFF, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.4, **ARMS(62, 98, 28, -10, 10), **SOLES(44, 6, 38, 60))),
    (_l2, dict(BOUNCE, hpitch=2.0)), (_l2 + 0.07, dict(HIT, ear_l=-12.0, ear_r=-12.0, fr=(-66, 92, 46), fr_p=30.0)),
    (1.02, dict(BOUNCE, lean=-4.0, hroll=9.0, head=(-4, 141, 15), mouth=0.35, ear_l=0.0, ear_r=0.0, fr=(-82, 134, 46), fr_p=80.0, fr_w=0.0, fl=SIT['fl'], fl_p=-62.0, fl_w=-12.0, **UP, **SOLES(45, 14, 42))), (2.04, {}), (2.2, dict(happy=0.0, lid_l=0.0, lid_r=0.0, mouth=0.0)), (2.4, SIT)],
    over=waving), 2.4, 'sit', 'sit', fps=15, fast=[(0.30, 0.95)], path=_p2)

_p3, _l3 = jump(0.42, 104)
clip('celebrate', seat([
    (0, SIT), (0.14, dict(wide=1.14, hpitch=14.0, ear_l=14.0, ear_r=14.0)), (0.36, dict(LOW, hip=(0, 37, -14), chest=(0, 72, 8), head=(0, 108, 32), lid_l=1.0, lid_r=1.0, happy=0.0, ear_l=-10.0, ear_r=-10.0, **ARMS(40, 72, 54, -30))),
    (0.45, dict(OFF, happy=1.0, mouth=0.7, **ARMS(74, 128, 40, 30, 10), **UP, **SOLES(44, 2, 34, 50))), (0.62, dict(head=(0, 145, 8), hpitch=14.0, **ARMS(84, 140, 40, 70, 10), **SOLES(56, 16, 48, 76, 24))), (_l3, dict(BOUNCE, hpitch=6.0, **ARMS(84, 136, 40, 70, 10))),
    (_l3 + 0.07, dict(HIT, ear_l=-14.0, ear_r=-14.0, **ARMS(82, 108, 42, 50, 10))), (_l3 + 0.26, dict(BOUNCE, hpitch=16.0, ear_l=4.0, ear_r=4.0, mouth=0.5, **ARMS(84, 134, 44, 74, 10), **SOLES(45, 14, 42))), (1.86, {}),
    (2.08, but(SIT, happy=1.0, lid_l=1.0, lid_r=1.0, hip_p=62.0, chest=(0, 91, 4), head=(0, 131, 23), hpitch=2.0)), (2.4, SIT)],
    over=lambda t: (lambda a, b: dict(lean=7 * a, chest=(3 * a, 0, 0), head=(7 * a, 0, 0), hroll=8 * b, fl=(3 * a, -8 * b, 0), fr=(3 * a, 8 * b, 0)))(wave(t, _l3 + 0.2, 1.9, 1.5, 0.2), wave(t - 0.06, _l3 + 0.2, 1.9, 1.5, 0.2))), 2.4, 'sit', 'sit', fps=15, fast=[(0.36, 0.95)], path=_p3)

# --- rubbed: over on to its back, kicking -------------------------------------------------------------------------------------------------------------------------
BACKED = dict(SIT, yaw=24.0, hyaw=12.0, hip=(0, 43, 8), hip_p=108.0, chest=(0, 80, -24), chest_p=132.0, broad=1.36, head=(0, 116, -40), hpitch=16.0, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.7, elbow=(1.0, -0.2, 0.4), **ARMS(50, 72, 34, -40), **SOLES(47, 52, 62, 100, 14))
POSES['tickled'] = BACKED


def giggle(t, T=1.2):
    a, b = math.sin(TAU * t / 0.6), math.sin(TAU * t / 0.3)
    c = 1 - math.cos(TAU * t / 0.3)
    return dict(chest_w=9 * a, hip_w=-8 * a, hroll=-11 * a, head=(5 * a, 0.8 * c, 0), bl=(0, 12 * a, 5 * a), br=(0, -12 * a, -5 * a), fl=(0, 5 * b, -3 * b), fr=(0, -5 * b, 3 * b), mouth=0.13 * c - 0.13, broad=0.01 * c, ear_l=5 * b, ear_r=-5 * b)


POSES['tickled'] = add(dict(BACKED), giggle(0))
clip('tickle-in', seat([
    (0, SIT), (0.10, dict(hip_p=62.0, chest=(0, 90, 4), chest_p=74.0, head=(0, 128, 24), hpitch=0.0, wide=1.12, ear_l=-12.0, ear_r=-12.0, **ARMS(34, 60, 38, -50))), (0.22, dict(lean=6.0, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.4, hroll=8.0)), (0.46, dict(POSES['tickled'], hip_p=112.0, chest=(0, 78, -26), chest_p=138.0)), (0.6, POSES['tickled'])]), 0.6, 'sit', 'tickled', fps=15, fast=[(0, 0.3)])
clip('tickle', rest(BACKED, giggle), 1.2, 'tickled', 'tickled', loop=True, fps=30)
clip('tickle-out', seat([
    (0, POSES['tickled']), (0.22, dict(mouth=0.2, lid_l=0.9, lid_r=0.9, **ARMS(52, 84, 20, -30), **SOLES(48, 52, 62, 100, 18))), (0.36, dict(hip_p=112.0, **SOLES(44, 72, 52, 110))), (0.62, but(SIT, yaw=6.0, hip_p=60.0, chest=(0, 90, 8), chest_p=72.0, head=(0, 129, 28), hpitch=0.0, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.35)),
    (0.80, but(SIT, chest=(0, 97, -2), head=(0, 141, 14), happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.1)), (0.94, dict(mouth=0.25, chest=(0, 94, 0), head=(0, 137, 17))), (1.15, SIT)]), 1.15, 'tickled', 'sit', fps=30)

# --- dancing (the disco headphones): a beat is half a second; its weight falls ON the beat ----------------------------------------------------------------------------------
GROOVE = dict(SIT, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.15, elbow=(1.0, -0.5, 0.2), **ARMS(48, 78, 44, 0))


def boogie(t):
    """Four beats: down on one cheek of its bottom, then the other; two punches, then the paws roll round each other."""
    b = t / 0.5
    side = math.cos(math.pi * b)                                          # +1 on beats 0 and 2, -1 on 1 and 3
    drop = (0.5 + 0.5 * math.cos(TAU * b)) ** 2                           # 1 on the beat
    p = add(dict(GROOVE), dict(lean=9 * side, hip=(5 * side, -3.5 * drop, 0), chest=(9 * side, -5 * drop, 0), head=(12 * side, -7 * drop, 2 * drop), hroll=-10 * math.cos(math.pi * (b - 0.16)), hpitch=-7 * drop, broad=0.06 * drop, ear_l=8 * drop, ear_r=8 * drop,
                               bl=(0, 9 * max(0, -side), 0), br=(0, 9 * max(0, side), 0), bl_w=14 * max(0, -side) * math.sin(TAU * b), br_w=-14 * max(0, side) * math.sin(TAU * b)))
    u = (b % 4.0)
    punch = lambda c: float(K.ease(1 - abs((u - c + 2) % 4 - 2) / 0.6))
    r, l = punch(0.0), punch(1.0)
    p['fr'], p['fr_p'] = tuple(p['fr'][i] + (d * r) for i, d in enumerate((-32, 56, 2))), 70 * r
    p['fl'], p['fl_p'] = tuple(p['fl'][i] + (d * l) for i, d in enumerate((32, 56, 2))), 70 * l
    e = float(K.ease((u - 1.7) / 0.4) * K.ease((3.7 - u) / 0.4))
    a = TAU * 1.0 * (u - 2.0)
    for n, s in (('fl', 1), ('fr', -1)):
        to = (s * 22 + p['chest'][0], 74 + 10 * s * math.sin(a), 66 + 9 * s * math.cos(a))
        p[n] = tuple(q + (w - q) * e for q, w in zip(p[n], to))
        p[n + '_p'], p[n + '_w'] = p[n + '_p'] * (1 - e) - 30 * e, -40 * e
    return p


POSES['groove'] = boogie(0)
clip('dance-in', seat([(0, SIT), (0.16, dict(head=(0, 133, 20), hpitch=0.0, hroll=5.0, ear_l=8.0, ear_r=8.0)), (0.34, dict(hroll=-6.0, head=(-3, 140, 16), hpitch=9.0, happy=1.0, lid_l=1.0, lid_r=1.0, lean=-4.0)), (0.6, POSES['groove'])]), 0.6, 'sit', 'groove', fps=15)
clip('dance', boogie, 2.0, 'groove', 'groove', loop=True, fps=15)
clip('dance-out', seat([(0, POSES['groove']), (0.2, dict(hroll=12.0, lean=6.0, fr=(-82, 138, 46), fr_p=76.0, fr_w=0.0)), (0.46, {}), (0.62, dict(lean=0.0, hroll=0.0, head=(0, 133, 20), chest=(0, 92, 3), hip=(0, 45, -14))), (0.9, SIT)]), 0.9, 'groove', 'sit', fps=15)

# --- flying (the aviator cap): something this round should not -----------------------------------------------------------------------------------------------------------------
SOAR = dict(
    STAND, yaw=34.0, hyaw=18.0, hip=(0, 56, -28), hip_p=6.0, chest=(0, 66, 27), chest_p=16.0, belly=-4.0, broad=1.08, head=(0, 114, 56), hpitch=13.0, ear_l=-18.0, ear_r=-18.0, mouth=0.3,
    fl=(94, 84, 50), fr=(-94, 84, 50), fl_p=20.0, fr_p=20.0, fl_w=50.0, fr_w=50.0, elbow=(0.2, -0.6, -1.0), bl=(27, 34, -86), br=(-27, 34, -86), bl_p=-74.0, br_p=-74.0, bl_w=6.0, br_w=6.0, knee=(0.4, -0.6, 0.3))


def soaring(t, T=2.0):
    s, c = math.sin(TAU * t / T), math.sin(TAU * t / T - 0.5) + math.sin(0.5)
    q = math.sin(2 * TAU * t / T)
    return dict(lean=11 * s, hroll=-4 * s, head=(3 * s, 1.2 * q, 0), fl=(0, -15 * s, 0), fr=(0, 15 * s, 0), bl=(0, 6 * q, 2 * s), br=(0, -6 * q, 2 * s), hip=(-2 * s, 0, 0), chest=(2 * s, 0, 0), ear_l=3 * c, ear_r=3 * c)


POSES['soar'] = SOAR
HIGH = 93.0                                                              # 46 px
_flap = lambda t: math.sin(TAU * t / 0.28)
clip('fly-in', seat([
    (0, SIT), (0.12, dict(hpitch=12.0, wide=1.12, look=(0.0, 3.0), ear_l=10.0, ear_r=10.0, **ARMS(70, 100, 20, 0, 60), **UP)), (0.34, dict(LOW, wide=1.0, look=(0.0, 0.0), lid_l=1.0, lid_r=1.0, cheek=0.3, ear_l=-8.0, ear_r=-8.0, **ARMS(76, 104, 18, 20, 60))),
    (0.43, dict(LOW, hip=(0, 37, -14), chest=(0, 73, 7), head=(0, 108, 32), broad=1.60)),                                                       # down, its arms up and back
    (0.54, dict(OFF, chest=(0, 108, -4), lid_l=0.0, lid_r=0.0, cheek=0.0, wide=1.16, mouth=0.3, broad=1.22, **ARMS(72, 62, 26, -30, 30), **SOLES(40, 2, 32, 52))),       # and one great beat of them
    (0.92, dict(hpitch=-4.0, yaw=16.0, **ARMS(76, 92, 24, 0, 60), **SOLES(34, 4, 20, 24))), (1.4, dict(SOAR, wide=1.06)), (1.56, SOAR)],
    over=lambda t: (lambda k: dict(fl=(-4 * k, 24 * k, 0), fr=(4 * k, 24 * k, 0), fl_p=-10 * k, fr_p=-10 * k, head=(0, -1.5 * k, 0)))(_flap(t - 0.58) * hold(t, 0.58, 1.30, 0.12, 0.35))),
     1.56, 'sit', 'soar', fps=30, path=lambda t: (0, HIGH * (1 - (1 - min(1.0, max(0.0, (t - 0.45) / 1.05))) ** 2.2) - 3.5 * _flap(t - 0.58) * hold(t, 0.58, 1.30, 0.12, 0.35)))
clip('fly', rest(SOAR, soaring, blink(1.4)), 2.0, 'soar', 'soar', loop=True, fps=15, path=lambda t: (0, 0))
clip('fly-out', seat([
    (0, SOAR), (0.30, dict(hpitch=-8.0, wide=1.16, mouth=0.4, hip_p=30.0, hip=(0, 50, -20), chest=(0, 82, 18), chest_p=44.0, head=(0, 126, 38), yaw=26.0, hyaw=14.0, **SOLES(32, 10, -10, -20))),
    (0.86, but(SIT, yaw=10.0, broad=1.30, chest=(0, 100, -2), head=(0, 142, 14), hpitch=0.0, wide=1.12, mouth=0.2, **ARMS(70, 92, 20, 0, 60), **UP)), (0.94, dict(but(SIT, yaw=6.0), **{**HIT, 'hip': (0, 41, -14), 'chest': (0, 82, 3), 'head': (0, 121, 24), 'broad': 1.52, 'hpitch': -4.0}, **ARMS(62, 60, 30, -20, 20), lid_l=1.0, lid_r=1.0)),
    (1.14, but(SIT, **BOUNCE)), (1.5, SIT)], over=lambda t: (lambda k: dict(fl=(-4 * k, 26 * k, 0), fr=(4 * k, 26 * k, 0), fl_p=-10 * k, fr_p=-10 * k))(_flap(t) * hold(t, 0.22, 0.9, 0.2, 0.1))),
     1.5, 'soar', 'sit', fps=30, path=lambda t: (0, -HIGH * min(1.0, t / 0.87) ** 1.8))

# The ways in and out: its body stays as big as it is, whatever lands on it (see the end of the pose changes in panda_clips.py).
CLIPS['put-down'].pose = flow(CLIPS['put-down'].pose, CLIPS['put-down'].T, 0.5)
for nm in ('pickup', 'put-down', 'land', 'tickle-in', 'tickle-out', 'fly-in', 'fly-out'):
    CLIPS[nm].pose = steady(model, CLIPS[nm].pose, CLIPS[nm].T)
