"""The panda with the toy sword in both paws: the same twelve clips as the otter's and the squirrel's (ottsq_sword.py says what each is, and
godot/critters/sword_drawn.gd chooses among them), in the panda's own poses. It is heavy and takes its time: it sways over each foot as it
marches, and sits down with a bump, the sword held clear.
"""
import math

import ottsq_sword as S0
import panda_clips as P
from kit import ease, rot, unit, v3
from kit_act import add, blink, hold
from kit_out import Clip
from ottsq_tools import HANDS, move, rest, speeds
from panda_clips import EARS, LOOKS, SPECIES, breathe, but  # noqa: F401
from panda_model import SIT, STAND
from panda_model import model as _model
from scene_parts import faced

USES = ('panda_model', 'panda_poses', 'panda_clips', 'panda_sword', 'ottsq_sword', 'ottsq_tools', 'scene_parts', 'kit_act')
BIG, TAU = 1.25, 2 * math.pi                                             # how big the sword is for it
S0.BIG['panda'] = BIG
S0.ON_BACK['panda'] = ((0, 45, -26), (0.10, -0.10, -1))
S0.ON_GROUND['panda'] = ((-14, 27, 92), (1, 0.06, 0.1))                    # clear of the floor's line, guard and all
model = S0.hands(_model)
CLIPS = {}
hy = lambda p, d: tuple(a + b for a, b in zip(p, d))
mix = lambda a, b, w: tuple(p * (1 - w) + q * w for p, q in zip(a, b))
ahead = S0.ahead


def clip(name, pose, T, a=None, b=None, **k):
    CLIPS[name] = Clip(faced(name, pose), T, a, b, **k)


def holding(p, at, up):
    return dict(S0.holding(p, at, up), sw_s=BIG)


UPRIGHT = but(SIT, yaw=60.0, hyaw=30.0, hip=(0, 62, -10), hip_p=74.0, chest=(0, 108, 2), chest_p=82.0, broad=1.24, fat=1.0, head=(0, 154, 16), hpitch=5.0,
              bl=(28, 0, 14), br=(-28, 0, 8), bl_p=0.0, br_p=0.0, bl_w=8.0, br_w=8.0, knee=(0.75, 0.3, 1.0))
G = holding(UPRIGHT, (0, 78, 68), ahead(48))
S = holding(SIT, (6, 54, 74), (math.sin(math.radians(56)), math.cos(math.radians(56)), 0.12))
D = but(STAND, **S0.on_back('panda', STAND), hl=0.0, hr=0.0, sw_s=BIG)
_at, _up = S0.ON_GROUND['panda']
L = but(SIT, sw_at=_at, sw_up=tuple(unit(v3(_up))), hl=0.0, hr=0.0, sw_s=BIG)


# --- standing with it, and sitting --------------------------------------------------------------------------------------------------
def living(h, t0, tilt, look):
    """A breath, the blade with it; and once it looks up at the point and is pleased with it."""
    b = breathe(3.0)

    def f(t):
        q, k = b(t), hold(t, t0, t0 + 1.2, 0.25)
        w = q.get('breath', 0.0) - b(0.0).get('breath', 0.0)
        return add(dict(q, sw_at=(0, 0, 0), hpitch=q.get('hpitch', 0.0), hroll=q.get('hroll', 0.0), look=(0.0, 0.0)), dict(sw_at=(0, h * w, 0), hpitch=4.0 * k, hroll=tilt * k, look=(look[0] * hold(t, t0, t0 + 1.2, 0.1), look[1] * hold(t, t0, t0 + 1.2, 0.1))))
    return f


clip('guard-rest', rest(G, living(0.9, 0.9, -3.0, (1.6, 1.4)), blink(2.5)), 3.0, 'guard', 'guard', loop=True, fps=10)
clip('guard-sit-rest', rest(S, living(0.9, 1.0, 4.0, (-1.8, 1.4)), blink(0.5)), 3.0, 'guard-sit', 'guard-sit', loop=True, fps=10)

# --- the march: a waddle, from foot to foot ------------------------------------------------------------------------------------------
STRIDE, T, DUTY = 66.0, 1.0, 0.60
SPEED = STRIDE / T
_cs, _sn = math.cos(math.radians(G['yaw'])), math.sin(math.radians(G['yaw']))


def march(t):
    u, p = (t / T) % 1.0, dict(G)
    for f, ph in (('bl', 0.0), ('br', 0.5)):
        q, sd = (u + ph) % 1.0, 1 if f == 'bl' else -1
        if q < DUTY:
            s, y, a = STRIDE * DUTY * (0.5 - q / DUTY), 0.0, 0.0
        else:
            v = (q - DUTY) / (1 - DUTY)
            s, y = STRIDE * DUTY * (float(ease(v)) - 0.5), 15.0 * math.sin(math.pi * v) ** 0.9
            a = -24 * math.sin(math.pi * min(1, v * 1.6)) + 18 * math.sin(math.pi * max(0, v - 0.45) / 0.55)
        p[f] = (sd * 23 + s * _cs, y, 6 + s * _sn)                        # along the way it goes, which is not quite the way it faces
        p[f + '_p'], p[f + '_w'] = a, 6.0
    down, over = math.cos(2 * TAU * (u - 0.04)), math.cos(TAU * (u - 0.30))      # lowest as a foot lands; over the foot that is down
    late = math.cos(2 * TAU * (u - 0.15))
    p['hip'], p['chest'], p['head'] = hy(G['hip'], (5.0 * over, -3.0 * down, 4)), hy(G['chest'], (3.6 * over, -3.4 * down, 7)), hy(G['head'], (2.2 * over, -3.0 * late, 10))
    p['hip_w'], p['chest_w'] = 7.0 * math.cos(TAU * u), -5.0 * math.cos(TAU * u)
    p['lean'], p['hroll'], p['hpitch'] = 4.0 * over, -3.0 * over, G['hpitch'] + 1.6 * late
    p['ear_l'] = p['ear_r'] = 4.0 * math.cos(2 * TAU * (u - 0.22))
    p['sw_at'], p['sw_up'] = hy(G['sw_at'], (2.6 * over, -3.2 * late, 7)), ahead(50 + 3.0 * late)
    return p


M = march(0)
clip('march', march, T, 'march', 'march', loop=True, fps=30, path=lambda t: (SPEED * t, 0.0))
_go, _stop = speeds((0, 0), (0.12, 0), (0.52, SPEED)), speeds((0, SPEED), (0.34, 0), (0.6, 0))
clip('march-start', move(0.52, [(0, G), (0.15, dict(hip=hy(G['hip'], (-4, -4, 1)), chest=hy(G['chest'], (-3, -5, 4)), head=hy(G['head'], (-3, -6, 6)), lean=-2.0, sw_up=ahead(55))), (0.52, M)],
                         dict(bl=[(0.14, 0.48, 15)], br=[(0.03, 0.14, 4)]), path=_go, own=HANDS, lag=EARS), 0.52, 'guard', 'march', fps=30, path=_go)
clip('march-stop', move(0.6, [(0, M), (0.20, dict(hip=hy(G['hip'], (0, -5, 2)), chest=hy(G['chest'], (0, -7, 5)), head=hy(G['head'], (0, -9, 9)), hpitch=1.0, lean=0.0, hroll=0.0, sw_up=ahead(59), ear_l=8.0, ear_r=8.0)),
                              (0.42, but(G, chest=hy(G['chest'], (0, 2, -1)), head=hy(G['head'], (0, 3, -2)), sw_up=ahead(45), ear_l=-4.0, ear_r=-4.0)), (0.6, G)],
                        dict(br=[(0.05, 0.28, 12)], bl=[(0.30, 0.50, 5)]), path=_stop, own=HANDS, lag=EARS), 0.6, 'march', 'guard', fps=30, path=_stop)

# --- round to the other way, through facing us: the face first, little steps on the spot ----------------------------------------------
_F = but(G, yaw=0.0, hyaw=-8.0, chest_w=-8.0, hip_w=6.0, bl=(28, 0, 12), br=(-28, 0, 12), sw_at=(0, 80, 70), sw_up=tuple(unit(v3(0.10, -0.58, 0.80))), sw_s=0.0)      # the point goes down and round: up, it crossed the face; at us, it was a stub
_B = dict(P.mirror(G), sw_at=(-G['sw_at'][0], *G['sw_at'][1:]), sw_up=(-G['sw_up'][0], *G['sw_up'][1:]), hl=G['hr'], hr=G['hl'], sw_s=-G['sw_s'])
clip('guard-turn', move(1.0, [
    (0, G), (0.16, dict(hyaw=6.0, chest_w=-8.0, look=(-3.0, 0.0), hip=hy(G['hip'], (0, -3, 0)), chest=hy(G['chest'], (0, -4, 0)), head=hy(G['head'], (-2, -5, 0)), lean=2.0)),
    (0.34, dict(yaw=30.0, hyaw=0.0, sw_at=(6, 80, 69), sw_up=tuple(unit(v3(0.75, -0.34, 0.50))))), (0.50, _F), (0.63, dict(yaw=-26.0, hyaw=-20.0, sw_at=(-6, 80, 69), sw_up=tuple(unit(v3(-0.75, -0.34, 0.50))))), (0.78, but(_B, yaw=-50.0, hyaw=-34.0, hip=hy(_B['hip'], (0, -3, 0)), chest=hy(_B['chest'], (0, -3, 0)), chest_w=-4.0, lean=-2.0)), (1.0, _B)],
    dict(br=[(0.10, 0.34, 9), (0.52, 0.74, 9)], bl=[(0.30, 0.50, 9), (0.72, 0.92, 7)]), own=HANDS, lag=EARS, over=blink(0.44, d=0.24)), 1.0, 'guard', 'back:guard', fps=30)
CLIPS['guard-turn'].pose = (lambda f: lambda t: but(f(t), light=1 if t < 0.44 else -1))(CLIPS['guard-turn'].pose)      # the light changes sides while the eyes are shut

# --- down on to its bottom with it, and up -------------------------------------------------------------------------------------------
_half = but(G, yaw=30.0, hyaw=14.0, hip=(0, 48, -18), hip_p=64.0, chest=(0, 95, 6), chest_p=76.0, head=(0, 138, 24), broad=1.34, fat=1.03, bl=(38, 2, 34), br=(-38, 2, 34), bl_p=24.0, br_p=24.0, sw_at=(3, 65, 74), sw_up=tuple(unit(v3(S['sw_up']) + v3(G['sw_up']))))
clip('guard-down', move(0.95, [
    (0, G), (0.14, dict(hyaw=18.0, chest=hy(G['chest'], (0, 2, 0)), head=hy(G['head'], (0, 3, 0)))), (0.42, _half),
    (0.52, but(S, hip=(0, 40, -14), chest=(0, 84, 3), chest_p=78.0, head=(0, 123, 24), hpitch=2.0, sw_at=(5, 48, 74), fat=1.07, broad=1.52, lid_l=1.0, lid_r=1.0, ear_l=-12.0, ear_r=-12.0, bl=(45, 10, 42), br=(-45, 10, 42), bl_p=70.0, br_p=70.0)),      # bump
    (0.74, but(S, hip=(0, 47, -14), chest=(0, 97, -1), head=(0, 141, 15), sw_at=(6, 56, 73), hpitch=9.0, ear_l=5.0, ear_r=5.0)), (0.95, S)],
    dict(bl=[(0.10, 0.34, 9), (0.40, 0.66, 9)], br=[(0.24, 0.42, 9), (0.42, 0.68, 9)]), own=HANDS, lag=EARS), 0.95, 'guard', 'guard-sit', fps=30)
clip('guard-up', move(0.95, [
    (0, S), (0.18, but(S, hyaw=14.0, hip=(0, 44, -14), chest=(0, 89, 6), chest_p=74.0, head=(0, 128, 28), hpitch=0.0, sw_at=(6, 51, 76), ear_l=-6.0, ear_r=-6.0)), (0.46, _half),
    (0.70, but(G, chest=hy(G['chest'], (0, 4, -1)), head=hy(G['head'], (0, 6, -2)), sw_at=hy(G['sw_at'], (0, 4, 0)), sw_up=ahead(44), ear_l=5.0, ear_r=5.0)), (0.95, G)],
    dict(br=[(0.16, 0.40, 6), (0.50, 0.70, 9)], bl=[(0.20, 0.42, 6), (0.38, 0.56, 9)]), own=HANDS, lag=EARS), 0.95, 'guard-sit', 'guard', fps=30)

# --- sitting: it bows and lays it down in front, lets go, sits up. And the other way about --------------------------------------------
_bow = but(S, hip=(0, 45, -18), hip_p=50.0, chest=(0, 76, 24), chest_p=42.0, head=(0, 102, 52), hpitch=-14.0, look=(0.0, -4.0), sw_at=hy(_at, (0, 3, -2)), sw_up=L['sw_up'], elbow=(0.8, -0.1, 0.3))
_over = but(S, hip_p=60.0, chest=(0, 89, 10), chest_p=66.0, head=(0, 126, 32), hpitch=-4.0, look=(0.0, -2.0), sw_at=mix(S['sw_at'], _at, 0.42), sw_up=tuple(unit(v3(0.86, 0.50, 0.14))))
clip('sword-down', move(1.15, [
    (0, S), (0.10, dict(look=(1.0, -2.0))), (0.30, _over), (0.54, _bow), (0.64, but(_bow, hl=0.0, sw_at=_at, fl=(24, 28, 70), head=hy(_bow['head'], (0, -2, 0)))),
    (0.76, but(_bow, hl=0.0, hr=0.0, sw_at=_at, fl=(32, 42, 58), fr=(-30, 38, 62), chest=(0, 84, 14), head=(0, 118, 38), chest_p=58.0, hpitch=-5.0)),
    (0.98, but(L, chest=(0, 96, -2), head=(0, 141, 14), hpitch=9.0, look=(0.0, 0.0), ear_l=4.0, ear_r=4.0)), (1.15, L)], own=HANDS, lag=EARS), 1.15, 'guard-sit', 'sit', fps=30)
clip('sword-up', move(1.1, [
    (0, L), (0.12, dict(look=(0.0, -3.0), hpitch=2.0)), (0.40, but(_bow, hl=0.0, hr=0.35, sw_at=_at, fl=(24, 32, 66), fr=(-24, 24, 74))), (0.50, but(_bow, sw_at=_at)), (0.58, _bow), (0.80, _over),
    (0.95, but(S, chest=(0, 98, -2), head=(0, 142, 14), sw_at=hy(S['sw_at'], (0, 7, 1)), hpitch=9.0, look=(1.0, 0.5), ear_l=4.0, ear_r=4.0)), (1.1, S)], own=HANDS, lag=EARS), 1.1, 'sit', 'guard-sit', fps=30)

# --- from all fours: up on its hind legs, a paw over its shoulder, off its back and round in front. And back again ------------------------
_up1 = but(D, yaw=80.0, hyaw=32.0, hip=(0, 61, -20), hip_p=34.0, chest=(0, 84, 16), chest_p=40.0, head=(0, 132, 42), broad=1.12, fr=(-24, 52, 52), fl=(26, 66, 44))
_up2 = but(G, yaw=62.0, hyaw=22.0, hip=hy(G['hip'], (0, -4, -2)), hip_p=66.0, chest=hy(G['chest'], (0, -6, 3)), chest_p=74.0, head=hy(G['head'], (10, -6, 10)), hroll=6.0, hl=0.0, hr=1.0, fl=(26, 78, 50), elbow=(1.0, 0.5, -0.3))      # the near paw, back over its shoulder; the head leans out of its way
_up2 = but(_up2, **S0.on_back('panda', _up2))
_reach = but({k: mix(_up1[k], _up2[k], 0.5) if isinstance(_up1[k], tuple) else (_up1[k] + _up2[k]) / 2 for k in _up2 if k in _up1 and isinstance(_up2[k], (int, float, tuple))}, hr=0.0, fr=(-58, 84, 22), elbow=(1.0, 0.2, 0.0))      # the paw goes round its side, not through it
_reach = but(_reach, **S0.on_back('panda', _reach))
_pull = but(_up2, chest_p=80.0, sw_at=(-54, 128, -22), sw_up=tuple(unit(v3(-0.10, -0.35, -0.90))), ear_l=5.0, ear_r=5.0)      # up out of its strap
_top = but(_up2, hip_p=72.0, chest_p=82.0, sw_at=(-60, 128, 6), sw_up=tuple(unit(v3(-0.25, 0.80, -0.55))))      # over the shoulder, the point up behind its ear
_fore = but(_up2, hip_p=74.0, chest_p=80.0, head=hy(G['head'], (6, -5, 6)), sw_at=(-46, 96, 52), sw_up=tuple(unit(v3(-0.10, 0.62, 0.78))), elbow=(1.0, 0.2, 0.0))      # and forward, beside its cheek
_free = lambda *s: {n: [(a, z, r)] for n, a, z, r in s}
clip('sword-out', move(1.15, [
    (0, D), (0.14, but(D, hip=(0, 58, -34), chest=(0, 58, 24), head=(0, 104, 60), ear_l=-6.0, ear_r=-6.0)), (0.32, but(_up1, **S0.on_back('panda', _up1))), (0.42, _reach), (0.52, _up2), (0.56, but(_up2)), (0.69, _pull), (0.78, _top), (0.87, _fore),
    (0.98, but(G, hl=0.7, sw_at=hy(G['sw_at'], (0, 5, 3)), sw_up=ahead(54), chest=hy(G['chest'], (0, -3, 2)), head=hy(G['head'], (0, -4, 3)))), (1.15, G)],
    dict(fl=[(0.04, 0.36, 12)], fr=[(0.08, 0.36, 12)], bl=[(0.14, 0.42, 8)], br=[(0.36, 0.58, 8)]), own=_free(('fl', 0.04, 99, 0.12), ('fr', 0.08, 99, 0.12)), lag=EARS), 1.15, 'stand', 'guard', fps=30)
clip('sword-away', move(1.2, [
    (0, G), (0.14, but(G, hl=0.3, sw_at=hy(G['sw_at'], (0, 5, 2)))), (0.27, _fore), (0.38, _top), (0.48, _pull), (0.59, _up2), (0.67, but(_up2)), (0.77, _reach), (0.90, but(_up1, **S0.on_back('panda', _up1))),
    (1.04, but(D, hip=(0, 57, -30), chest=(0, 55, 29), head=(0, 98, 64), hpitch=-1.0, ear_l=-8.0, ear_r=-8.0)), (1.2, D)],
    dict(fl=[(-0.5, 1.0, [(0.0, G['fl'], 0.0), (0.72, (26, 26, STAND['fl'][2]), -20.0)])], fr=[(-0.5, 1.04, [(0.0, G['fr'], 0.0), (0.74, (-26, 28, STAND['fr'][2]), -20.0)])], bl=[(0.66, 0.90, 8)], br=[(0.78, 1.0, 8)]),
    own=dict(fl=[(-1, 0.84, 0.10)], fr=[(-1, 0.88, 0.10)]), lag=EARS), 1.2, 'guard', 'stand', fps=30)
S0.glued(CLIPS, 'panda', ('sword-out', 0.0, 0.56), ('sword-away', 0.59, 1.2))

POSES = {'guard': G, 'guard-sit': S, 'march': M, 'stand': STAND, 'sit': SIT}
