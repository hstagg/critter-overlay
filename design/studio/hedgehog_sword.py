"""The hedgehog with the toy sword in both paws: the twelve clips ottsq_sword.py names, in the hedgehog's own way. It stands up on its hind feet
with it and waddles. Its arms are far too short to reach behind it, so on all fours the sword is stuck on its quills: to draw it, it gives a
heave, the sword flips over its head, and it catches it. To put it away it tosses it back.
"""
import math

import hedgehog_clips as H
from kit import ease, unit, v3
from kit_act import blink, bump, hold
from kit_out import Clip
from hedgehog_clips import LOOKS, breathe, go, rest, sniff
from hedgehog_model import SIT, STAND, mirror
from ottsq_tools import HANDS, but, move, speeds
from rabhog_sword import S0, ahead, flipped, glued, hands, holding, hy, mix, on_back

SPECIES, USES = 'hedgehog', ('hedgehog_model', 'rabhog_sword', 'ottsq_sword')
model, CLIPS, TAU = hands(H.model), {}, 2 * math.pi


def clip(name, pose, T, a=None, b=None, **k):
    CLIPS[name] = Clip(pose, T, a, b, **k)


UP = but(SIT, yaw=58.0, hyaw=26.0, hip=(0, 33, -6), trunk=84.0, round=18.0, head=(0, 77, 8), bl=(12, 0, 13), br=(-12, 0, 6), bl_w=8.0, br_w=8.0, elbow=0.5, pale=1.0)      # pale: a paw stays cream however low it goes
G = holding(UP, (0, 34, 39), ahead(52))
_a = math.radians(60)
S = holding(but(SIT, elbow=0.5, pale=1.0), (4, 26, 38), (math.sin(_a), math.cos(_a), 0.10))
D = but(STAND, pale=0.0, **on_back('hedgehog', STAND), hl=0.0, hr=0.0, sw_s=1.0)
_at, _up = S0.ON_GROUND['hedgehog']
L = but(SIT, pale=1.0, sw_at=_at, sw_up=tuple(unit(v3(_up))), hl=0.0, hr=0.0, sw_s=1.0)


def with_(p, nod=(0, 0, 0), d=(0, 0, 0), **k):
    """The pose with its back moved, its head and the sword carried along."""
    q = go(p, nod, **k)
    a, b = H.neck(p)[0], H.neck(q)[0]
    return but(q, sw_at=k['sw_at'] if 'sw_at' in k else tuple(float(v) for v in v3(p['sw_at']) + b - a + v3(d)))


def breath(h, T=3.2):
    return lambda t: dict(sw_at=(0, h * breathe(T, 1)(t)['breath'], 0))


clip('guard-rest', rest(G, 3.2, breathe(3.2, 1, 1.0, 1.2), breath(0.8), sniff((0.3, 0.9), (2.1, 2.6)), blink(1.7),
                        lambda t: dict(look=(1.2 * hold(t, 1.0, 2.0, 0.1), 1.2 * hold(t, 1.0, 2.0, 0.1)))), 3.2, 'guard', 'guard', loop=True, fps=15)
clip('guard-sit-rest', rest(S, 3.2, breathe(3.2, 1, 1.0, 1.4), breath(0.8), sniff((1.9, 2.5)), blink(0.6, 2.8),
                            lambda t: dict(hroll=-4.0 * hold(t, 0.8, 1.8, 0.25), look=(1.6 * hold(t, 0.8, 1.8, 0.1), 0.8 * hold(t, 0.8, 1.8, 0.1)))), 3.2, 'guard-sit', 'guard-sit', loop=True, fps=15)

# --- the march: a waddle on two short legs, rolling from foot to foot ---------------------------------------------------------------
STRIDE, T, DUTY = 27.0, 16 / 30, 0.60
SPEED = STRIDE / T
_cs, _sn = math.cos(math.radians(G['yaw'])), math.sin(math.radians(G['yaw']))


def march(t):
    u = (t / T) % 1.0
    down, over, late = math.cos(2 * TAU * (u - 0.04)), math.cos(TAU * (u - 0.30)), math.cos(2 * TAU * (u - 0.15))      # lowest as a foot lands; over the foot that is down
    p = with_(G, nod=(-1.0 * over, -0.5 * late, 1.5), d=(0.8 * over, -0.6 * late, 1), hip=hy(G['hip'], (2.2 * over, -1.4 * down, 1)), trunk=82.0, twist=6.0 * math.cos(TAU * u))
    for f, ph in (('bl', 0.0), ('br', 0.5)):
        q, sd = (u + ph) % 1.0, 1 if f == 'bl' else -1
        if q < DUTY:
            s, y, a = STRIDE * DUTY * (0.5 - q / DUTY), 0.0, 0.0
        else:
            v = (q - DUTY) / (1 - DUTY)
            s, y = STRIDE * DUTY * (float(ease(v)) - 0.5), 8.0 * math.sin(math.pi * v) ** 0.9
            a = -26 * math.sin(math.pi * min(1, v * 1.6)) + 16 * math.sin(math.pi * max(0, v - 0.45) / 0.55)
        p[f], p[f + '_p'] = (sd * 11 + s * _cs, y, 9 + s * _sn), a
    p['lean'], p['hroll'], p['hpitch'] = 5.0 * over, -3.0 * over, G['hpitch'] + 1.5 * late
    p['Q'], p['sw_up'] = 0.33 + 0.05 * late, ahead(54 + 3.0 * late)
    p['ear_l'] = p['ear_r'] = -4.0 + 5.0 * math.cos(2 * TAU * (u - 0.22))
    return p


M = march(0)
clip('march', march, T, 'march', 'march', loop=True, fps=30, path=lambda t: (SPEED * t, 0.0))
_go, _stop = speeds((0, 0), (0.10, 0), (0.40, SPEED)), speeds((0, SPEED), (0.26, 0), (0.5, 0))
clip('march-start', move(0.40, [(0, G), (0.12, with_(G, hip=hy(G['hip'], (-1.5, -2, 0)), trunk=80.0, lean=-3.0, sw_up=ahead(57))), (0.40, M)],
                         dict(bl=[(0.12, 0.38, 8)], br=[(0.03, 0.12, 3)]), path=_go, own=HANDS), 0.40, 'guard', 'march', fps=30, path=_go)
clip('march-stop', move(0.5, [(0, M), (0.18, with_(G, nod=(0, -1, 2), hip=hy(G['hip'], (0, -3, 0)), trunk=78.0, Q=0.45, hpitch=-1.0, sw_up=ahead(60))), (0.34, with_(G, hip=hy(G['hip'], (0, 1, 0)), trunk=87.0, sw_up=ahead(49))), (0.5, G)],
                        dict(br=[(0.04, 0.22, 7)], bl=[(0.24, 0.40, 4)]), path=_stop, own=HANDS, lag=dict(Q=0.05)), 0.5, 'march', 'guard', fps=30, path=_stop)

# --- round to the other way on little steps, nose first; the point goes down and round under its chin ------------------------------------
_low = lambda x, y: tuple(unit(v3(x, y, 0.62)))
_B = flipped(mirror, G)
_F = but(G, yaw=0.0, hyaw=-10.0, twist=-14.0, bl=(14, 0, 14), br=(-14, 0, 14), sw_at=(0, 43, 40), sw_up=tuple(unit(v3(0.12, -0.48, 0.87))), sw_s=0.0, Q=0.45)
clip('guard-turn', move(0.9, [
    (0, G), (0.13, with_(G, hyaw=8.0, twist=-10.0, look=(-2.5, 0.0), hip=hy(G['hip'], (0, -2, 0)), sw_up=ahead(68))),
    (0.29, but(G, yaw=30.0, hyaw=0.0, twist=-16.0, sw_at=(2, 40, 40), sw_up=_low(0.55, -0.26), look=(-2.5, 0.0), Q=0.42, lean=2.0)), (0.43, _F),
    (0.57, but(_B, yaw=-28.0, hyaw=-20.0, twist=-12.0, sw_at=(-2, 40, 40), sw_up=_low(-0.55, -0.26), Q=0.42, lean=-2.0)), (0.72, with_(_B, yaw=-52.0, hip=hy(_B['hip'], (0, -2, 0)), sw_up=(0.1, *ahead(66)[1:]))), (0.9, _B)],
    dict(br=[(0.08, 0.28, 6), (0.46, 0.64, 6)], bl=[(0.24, 0.43, 6), (0.62, 0.80, 5)]), own=HANDS, lag=dict(Q=0.05), over=blink(0.42, d=0.24)), 0.9, 'guard', 'back:guard', fps=30)
CLIPS['guard-turn'].pose = (lambda f: lambda t: but(f(t), light=1 if t < 0.42 else -1))(CLIPS['guard-turn'].pose)      # the light changes sides while the eyes are shut

# --- down on to its bottom with it, and up --------------------------------------------------------------------------------------------
_half = go(G, yaw=28.0, hyaw=12.0, hip=(0, 28, -9), trunk=76.0, round=26.0, sw_at=(1, 30, 40), sw_up=tuple(unit(v3(S['sw_up']) + v3(G['sw_up']))))
_dip = with_(S, nod=(0, -1, 1), hip=(0, 23, -7), trunk=78.0, Q=0.46)
clip('guard-down', move(0.6, [(0, G), (0.10, dict(hyaw=16.0)), (0.30, _half), (0.42, _dip), (0.6, S)], dict(bl=[(0.08, 0.26, 5)], br=[(0.20, 0.38, 5)]), own=HANDS, lag=dict(Q=0.05)), 0.6, 'guard', 'guard-sit', fps=30)
clip('guard-up', move(0.6, [(0, S), (0.12, but(_dip, hyaw=10.0, Q=0.35)), (0.32, _half), (0.46, with_(G, hip=hy(G['hip'], (0, 2, 0)), trunk=87.0, sw_up=ahead(48))), (0.6, G)],
                      dict(br=[(0.12, 0.32, 5)], bl=[(0.28, 0.46, 5)]), own=HANDS), 0.6, 'guard-sit', 'guard', fps=30)

# --- sitting: it bends and lays it down in front, lets go, sits up. And the other way about -----------------------------------------------
_bow = but(go(L, hip=(0, 25, -10), trunk=54.0, round=46.0, nod=(0, 1, 6), hpitch=-8.0), look=(0.5, -3.0), sw_at=hy(_at, (0, 2, -1)), sw_up=L['sw_up'], hl=1.0, hr=1.0, sw_s=1.0, elbow=0.4, Q=0.45)
_over = but(go(L, trunk=68.0, round=34.0, hpitch=-3.0), look=(0.5, -2.0), sw_at=mix(S['sw_at'], _at, 0.42), sw_up=tuple(unit(v3(0.88, 0.48, 0.14))), hl=1.0, hr=1.0, sw_s=1.0, elbow=0.5)
_free = but(_bow, hl=0.0, hr=0.0, sw_at=_at, fl=(16, 27, 40), fr=(-16, 25, 41))
clip('sword-down', move(0.85, [(0, S), (0.08, dict(look=(0.5, -2.0))), (0.22, _over), (0.40, _bow), (0.48, but(_bow, hl=0.0, fl=(13, 20, 42), sw_at=_at)), (0.57, _free), (0.73, but(L, trunk=83.0, head=hy(SIT['head'], (0, 1, -2)))), (0.85, L)], own=HANDS),
     0.85, 'guard-sit', 'sit', fps=30)
clip('sword-up', move(0.80, [(0, L), (0.10, dict(look=(0.5, -3.0), hpitch=-1.0)), (0.30, but(_free, hr=0.35, fr=(-13, 19, 44), fl=(13, 21, 42))), (0.38, but(_bow, sw_at=_at)), (0.45, _bow), (0.60, _over),
                             (0.70, with_(S, d=(0, 4, 1), trunk=83.0, look=(1.0, 0.5))), (0.80, S)], own=HANDS), 0.80, 'sit', 'guard-sit', fps=30)
for _n, _on in (('sword-down', lambda t: t < 0.58), ('sword-up', lambda t: t > 0.18)):      # its paws are this side of the sword while they are at it, and behind it once they are back under it
    CLIPS[_n].pose = lambda t, f=CLIPS[_n].pose, on=_on: but(f(t), sw_low=float(on(t)))

# --- off its quills and into its paws, and back ------------------------------------------------------------------------------------------
_rise = go(but(D, elbow=0.3), yaw=74.0, hyaw=30.0, hip=(0, 33, -12), trunk=46.0, round=26.0, fl=(17, 30, 38), fr=(-17, 28, 38), hpitch=4.0)
_heave = but(UP, trunk=94.0, round=6.0, hip=(0, 36, -8), head=(0, 82, 4), hpitch=12.0, look=(0.5, 3.0), Q=0.70, fl=(15, 50, 34), fr=(-15, 50, 34), mouth=0.2, grin=1.0, hl=0.0, hr=0.0, sw_s=1.0)      # all its quills go up at once
_bent = but(UP, trunk=60.0, round=34.0, hip=(0, 29, -9), head=(0, 65, 20), hpitch=-4.0, Q=0.25, fl=(17, 26, 38), fr=(-17, 25, 38), hl=0.0, hr=0.0, sw_s=1.0)
_wait = but(_heave, trunk=88.0, round=14.0, hip=(0, 34, -7), head=(0, 79, 6), hpitch=15.0, Q=0.50, fl=(14, 47, 44), fr=(-14, 47, 44), look=(1.5, 3.0), mouth=0.35)      # both paws out for it, clear of its mouth
_there = lambda p: but(p, **on_back('hedgehog', p))
_to = lambda a: (0.0, math.cos(math.radians(a)), math.sin(math.radians(a)))
OVER = [(0.0, None), (0.16, ((0, 104, -46), _to(-138))), (0.34, ((0, 144, -36), _to(-86))), (0.52, ((0, 168, -8), _to(-34))), (0.70, ((0, 156, 26), _to(6))), (0.87, ((0, 104, 50), _to(32))), (1.0, ((0, 38, 47), ahead(46)))]      # its way over the top, part by part, clear of its head


def _fly(back, w):
    """Where it is on its way over, 0 on the back to 1 in the paws."""
    ks = [(a, q or (back['sw_at'], back['sw_up'])) for a, q in OVER]
    i = max(j for j, (a, _) in enumerate(ks) if a <= w or j == 0)
    if i == len(ks) - 1:
        return ks[-1][1]
    P = [v3(q[0]) for _, q in ks]
    T_ = [a for a, _ in ks]
    slope = lambda j: (P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]) / (T_[min(j + 1, len(P) - 1)] - T_[max(j - 1, 0)])
    h = T_[i + 1] - T_[i]
    s = (w - T_[i]) / h
    at = (2 * s ** 3 - 3 * s ** 2 + 1) * P[i] + (s ** 3 - 2 * s ** 2 + s) * h * slope(i) + (3 * s ** 2 - 2 * s ** 3) * P[i + 1] + (s ** 3 - s ** 2) * h * slope(i + 1)
    ang = [math.atan2(q[1][2], q[1][1]) for _, q in ks]                    # the way it points, turning over the top
    ang[0] -= 2 * math.pi * (ang[0] > 0)
    up = ang[i] + (ang[i + 1] - ang[i]) * s
    return tuple(float(v) for v in at), (0.0, math.cos(up), math.sin(up))


def flight(name, a, z, home):
    """Between a and z the sword is in the air, up slowly and down fast at both ends of its way: it is thrown."""
    f = CLIPS[name].pose

    def pose(t):
        p = f(t)
        if a < t < z:
            w = (t - a) / (z - a)
            w = w if home else 1 - w
            q = f(a if home else z)
            at, up = _fly(on_back('hedgehog', q), w)
            p = but(p, sw_at=at, sw_up=up)
        return p
    CLIPS[name].pose = pose


_catch = with_(G, d=(0, 4, 8), trunk=88.0, hpitch=9.0, look=(1.0, 1.5), mouth=0.3, grin=1.0, sw_up=ahead(44))
_caught = with_(G, nod=(0, -1, 1), d=(0, -1, 1), hip=(0, 29, -7), trunk=78.0, Q=0.55, mouth=0.25, grin=1.0, sw_up=ahead(60))
clip('sword-out', move(1.15, [
    (0, D), (0.12, _there(but(go(D, hip=(0, 38, -26), trunk=-6.0, hpitch=-3.0, Q=0.28), hl=0.0))), (0.28, _there(but(_rise, hl=0.0, hr=0.0, sw_s=1.0))), (0.38, _there(_bent)), (0.48, _there(_heave)), (0.62, _wait), (0.76, but(_wait, trunk=87.0, fl=(13, 50, 46), fr=(-13, 50, 46), look=(1.0, 2.5))), (0.86, _catch), (0.98, _caught),
    (1.10, with_(G, d=(0, 2, 1), trunk=87.0, mouth=0.1, grin=1.0, sw_up=ahead(48))), (1.25, G)],
    dict(fl=[(0.10, 0.28, 8)], fr=[(0.13, 0.28, 8)], bl=[(0.14, 0.32, 6)], br=[(0.24, 0.40, 6)]), own=dict(fl=[(0.12, 99, 0.12)], fr=[(0.14, 99, 0.12)]), lag=dict(Q=0.03)), 1.25, 'stand', 'guard', fps=30)
clip('sword-away', move(1.15, [
    (0, G), (0.13, _caught), (0.25, _catch), (0.33, but(_wait, fl=(13, 50, 46), fr=(-13, 50, 46), look=(1.0, 2.5))), (0.46, _wait), (0.65, _there(but(_bent, look=(0.0, 2.0)))), (0.74, _there(but(_bent, trunk=54.0, head=(0, 60, 24), Q=0.62, lid_l=0.9, lid_r=0.9))), (0.90, _there(but(_rise, hl=0.0, hr=0.0, sw_s=1.0, Q=0.42))),
    (1.08, _there(but(go(D, hip=(0, 38, -26), trunk=-5.0, hpitch=-4.0), hl=0.0))), (1.25, D)],
    dict(fl=[(-0.5, 1.08, [(0.0, G['fl'], 0.0), (0.92, (15, 14, STAND['fl'][2] + 8), -20.0)])], fr=[(-0.5, 1.1, [(0.0, G['fr'], 0.0), (0.94, (-15, 15, STAND['fr'][2] + 8), -20.0)])], bl=[(0.80, 0.98, 5)], br=[(0.90, 1.08, 5)]),
    own=dict(fl=[(-1, 0.96, 0.10)], fr=[(-1, 0.98, 0.10)]), lag=dict(Q=0.03)), 1.25, 'guard', 'stand', fps=30)
glued(CLIPS, 'hedgehog', ('sword-out', 0.0, 0.42), ('sword-away', 0.70, 1.25))
flight('sword-out', 0.44, 0.86, True)
flight('sword-away', 0.25, 0.67, False)

POSES = {'guard': G, 'guard-sit': S, 'march': M, 'stand': STAND, 'sit': SIT}
