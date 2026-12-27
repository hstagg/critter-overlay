"""The rabbit with the toy sword in both paws: the twelve clips ottsq_sword.py names, in the rabbit's own way (rabbit_study.md). It stands bolt
upright on its haunches with it, as it does to look out, and goes along so in small hops with both feet, its ears a beat behind.
"""
import math

import rabbit_clips as R
from kit import ease, unit, v3
from kit_act import blink, bump, hold
from kit_out import Clip
from ottsq_tools import HANDS, but, move, speeds
from rabbit_clips import EARS, LOOKS, breathe, nosing, rest
from rabbit_model import SIT, mirror
from rabbit_poses import LOOKOUT, STAND
from rabhog_sword import S0, ahead, flipped, glued, hands, holding, hy, mix, on_back

SPECIES, USES = 'rabbit', ('rabbit_model', 'rabhog_sword', 'ottsq_sword')
model, CLIPS, TAU = hands(R.model), {}, 2 * math.pi


def clip(name, pose, T, a=None, b=None, **k):
    CLIPS[name] = Clip(pose, T, a, b, **k)


G = holding(but(LOOKOUT, yaw=64.0, hyaw=25.0, ear_l=-8.0, ear_r=-12.0, elbow=0.6, bl=(25, 0, 16), br=(-25, 0, 14)), (4, 57, 47), ahead(42))
_a = math.radians(50)
S = holding(but(SIT, chest=(0, 54, 8), head=(-2, 114, 14), hroll=-5.0, elbow=0.2), (8, 34, 48), (math.sin(_a), math.cos(_a), 0.10))      # its head leans away from the blade
D = but(STAND, **on_back('rabbit', STAND), hl=0.0, hr=0.0, sw_s=1.0)
_at, _up = S0.ON_GROUND['rabbit']
L = but(SIT, sw_at=_at, sw_up=tuple(unit(v3(_up))), hl=0.0, hr=0.0, sw_s=1.0)


def breath(n, h, T=3.0):
    return lambda t: dict(sw_at=(0, h * breathe(T, n)(t)['breath'], 0))


clip('guard-rest', rest(G, 3.0, breathe(3.0, 1), breath(1, 1.2), nosing((0.2, 1.0), (1.7, 2.6)), blink(1.3),
                        lambda t: dict(hpitch=4.0 * hold(t, 1.4, 2.4, 0.22), look=(1.4 * hold(t, 1.4, 2.4, 0.1), 1.4 * hold(t, 1.4, 2.4, 0.1)), ear_r=-7 * bump(t, 2.5, 2.9))), 3.0, 'guard', 'guard', loop=True, fps=15)
clip('guard-sit-rest', rest(S, 3.0, breathe(3.0, 1), breath(1, 1.2), nosing((0.3, 1.1), (1.9, 2.7)), blink(2.5),
                            lambda t: dict(hroll=-4.0 * hold(t, 0.8, 1.9, 0.25), look=(1.8 * hold(t, 0.8, 1.9, 0.1), -0.6 * hold(t, 0.8, 1.9, 0.1)), ear_l=8 * bump(t, 1.2, 1.6))), 3.0, 'guard-sit', 'guard-sit', loop=True, fps=15)

# --- the march: small hops, both feet together. Phase 0 is the middle of a landing, when it is lowest ------------------------------------
STRIDE, T, DUTY = 46.0, 0.5, 0.44
SPEED = STRIDE / T
_cs, _sn = math.cos(math.radians(G['yaw'])), math.sin(math.radians(G['yaw']))
BEHIND = -4.0                                                            # its feet, under it as it lands


def march(t):
    u = (t / T) % 1.0
    p = dict(G)
    for f, late in (('bl', 0.0), ('br', 0.03)):
        q = (u - late + DUTY / 2) % 1.0
        if q < DUTY:
            s, y, a = STRIDE * DUTY * (0.5 - q / DUTY), 0.0, 0.0
        else:
            v = (q - DUTY) / (1 - DUTY)
            s, y = STRIDE * DUTY * (float(ease(v)) - 0.5), 12.0 * max(0.0, math.sin(math.pi * v)) ** 0.9
            a = -40 * math.sin(math.pi * min(1, v * 1.5)) + 14 * math.sin(math.pi * max(0, v - 0.55) / 0.45)
        s += BEHIND
        p[f] = (G[f][0] + s * _cs, y, G[f][2] + s * _sn)
        p[f + '_p'] = a
    high = lambda d: -5.0 + 15.0 * (0.5 - 0.5 * math.cos(TAU * (u - d)))
    up, late = high(0.0), high(0.07)
    push = math.sin(TAU * u)                                             # going up; and coming down
    p['hip'], p['chest'], p['head'] = hy(G['hip'], (0, up, 1)), hy(G['chest'], (0, up * 1.05, 5 + 2 * push)), hy(G['head'], (0, high(0.04), 8 + 3 * push))
    p['hpitch'] = G['hpitch'] - 1.0 + 3.0 * math.sin(TAU * (u - 0.08))
    p['fat'] = G['fat'] + 0.025 * math.cos(TAU * u)
    lag = math.sin(TAU * (u - 0.12))
    for e, d in (('ear_l', 0.0), ('ear_r', 0.02)):
        w = math.sin(TAU * (u - 0.12 - d))
        p[e], p[e.replace('_', '_b')] = G[e] - 10.0 - 10.0 * w, -10.0 - 9.0 * math.sin(TAU * (u - 0.20 - d))
    p['ear_wl'], p['ear_wr'] = G['ear_wl'] + 3 - 3 * lag, G['ear_wr'] + 3 - 3 * lag
    p['tail'] = G['tail'] - 8.0 * lag
    p['sw_at'], p['sw_up'] = hy(G['sw_at'], (0, late, 6)), ahead(45 + 5.0 * math.cos(TAU * (u - 0.12)))
    return p


M = march(0)
clip('march', march, T, 'march', 'march', loop=True, fps=30, path=lambda t: (SPEED * t, 0.0))
_go, _stop = speeds((0, 0), (0.12, 0), (0.40, SPEED)), speeds((0, SPEED), (0.24, SPEED * 0.9), (0.36, 0), (0.6, 0))
clip('march-start', move(0.40, [(0, G), (0.12, but(G, hip=hy(G['hip'], (0, -4, 0)), chest=hy(G['chest'], (0, -7, 4)), head=hy(G['head'], (0, -9, 6)), sw_at=hy(G['sw_at'], (0, -5, 3)), sw_up=ahead(48))),
                                (0.25, but(G, hip=hy(G['hip'], (0, 4, 2)), chest=hy(G['chest'], (0, 5, 7)), head=hy(G['head'], (0, 5, 10)), ear_l=-20.0, ear_r=-24.0, sw_at=hy(G['sw_at'], (0, 3, 6)), sw_up=ahead(44))), (0.40, M)],
                         dict(bl=[(0.15, 0.34, 8)], br=[(0.16, 0.35, 8)]), path=_go, own=HANDS, lag=EARS), 0.40, 'guard', 'march', fps=30, path=_go)
clip('march-stop', move(0.6, [(0, M), (0.15, but(G, hip=hy(G['hip'], (0, 7, 0)), chest=hy(G['chest'], (0, 7, 3)), head=hy(G['head'], (0, 7, 5)), ear_l=-22.0, ear_r=-26.0, sw_at=hy(G['sw_at'], (0, 6, 5)), sw_up=ahead(46))),
                              (0.31, but(G, hip=hy(G['hip'], (0, -5, 1)), chest=hy(G['chest'], (0, -9, 5)), head=hy(G['head'], (0, -12, 9)), fat=1.03, hpitch=2.0, ear_l=4.0, ear_r=0.0, sw_at=hy(G['sw_at'], (0, -8, 4)), sw_up=ahead(54))),
                              (0.46, but(G, chest=hy(G['chest'], (0, 2, -1)), head=hy(G['head'], (0, 3, -2)), sw_up=ahead(39))), (0.6, G)],
                        dict(bl=[(0.05, 0.26, 10)], br=[(0.06, 0.27, 10)]), path=_stop, own=HANDS, lag=EARS), 0.6, 'march', 'guard', fps=30, path=_stop)

# --- round to the other way in one hop, as it turns on all fours. The point goes down and round under its chin ---------------------------
_hop = lambda t: (0.0, 15 * 4 * (u := (t - 0.30) / 0.34) * (1 - u) if 0.30 < t < 0.64 else 0.0)
_low = lambda x, y: tuple(unit(v3(x, y, 0.62)))
_B = flipped(mirror, G)
_F = but(G, yaw=0.0, hyaw=-12.0, bl=(27, 0, 16), br=(-27, 0, 16), hip=hy(G['hip'], (0, 2, 0)), sw_at=(0, 60, 50), sw_up=tuple(unit(v3(0.10, -0.62, 0.78))), sw_s=0.0, ear_l=-22.0, ear_r=-22.0)
clip('guard-turn', move(0.95, [
    (0, G), (0.13, but(G, hyaw=6.0, look=(-3.0, 0.0), sw_up=ahead(64))),
    (0.27, but(G, yaw=56.0, hyaw=-2.0, hip=hy(G['hip'], (0, -5, 0)), chest=hy(G['chest'], (0, -9, 2)), head=hy(G['head'], (0, -12, 4)), fat=1.03, look=(-3.0, 0.0), sw_at=(3, 50, 49), sw_up=_low(0.30, -0.15))),
    (0.37, but(G, yaw=32.0, hyaw=-8.0, sw_at=(2, 58, 50), sw_up=_low(0.45, -0.40))), (0.47, _F), (0.57, but(_B, yaw=-34.0, hyaw=-24.0, sw_at=(-2, 58, 50), sw_up=_low(-0.45, -0.40))),
    (0.68, but(_B, yaw=-60.0, hyaw=-28.0, hip=hy(_B['hip'], (0, -5, 0)), chest=hy(_B['chest'], (0, -9, 3)), head=hy(_B['head'], (0, -12, 5)), fat=1.04, sw_at=(-3, 50, 50), sw_up=(0.1, *ahead(74)[1:]))),
    (0.82, but(_B, chest=hy(_B['chest'], (0, 2, 0)), head=hy(_B['head'], (0, 3, -1)), sw_up=(0.1, *ahead(40)[1:]))), (0.95, _B)],
    {f: [(0.29 + d, 0.63 + d, [(0.47, (sd * 24, 2, 14), -16)])] for f, sd, d in (('bl', 1, 0.0), ('br', -1, 0.01))}, path=_hop, own=HANDS, lag=EARS, over=blink(0.45, d=0.24)), 0.95, 'guard', 'back:guard', fps=30, path=_hop)
CLIPS['guard-turn'].pose = (lambda f: lambda t: but(f(t), light=1 if t < 0.45 else -1))(CLIPS['guard-turn'].pose)      # the light changes sides while the eyes are shut

# --- down on to its bottom with it, and up --------------------------------------------------------------------------------------------
_half = but(G, yaw=32.0, hyaw=13.0, hip=(0, 32, -9), chest=(0, 62, 9), hunch=30.0, head=(-1, 122, 16), hroll=-2.0, sw_at=mix(S['sw_at'], G['sw_at'], 0.5), sw_up=tuple(unit(v3(S['sw_up']) + v3(G['sw_up']))), elbow=0.4)
clip('guard-down', move(0.7, [(0, G), (0.10, dict(hyaw=14.0)), (0.32, _half), (0.48, but(S, hip=hy(S['hip'], (0, -3, 0)), chest=hy(S['chest'], (0, -5, 2)), head=hy(S['head'], (0, -9, 3)), sw_at=hy(S['sw_at'], (0, -4, 0)), fat=1.04)), (0.7, S)],
                        dict(bl=[(0.08, 0.28, 6)], br=[(0.22, 0.42, 6)]), own=HANDS, lag=EARS), 0.7, 'guard', 'guard-sit', fps=30)
clip('guard-up', move(0.7, [(0, S), (0.12, but(S, hyaw=12.0, hip=hy(S['hip'], (0, -3, 0)), chest=hy(S['chest'], (0, -5, 4)), head=hy(S['head'], (0, -8, 5)), sw_at=hy(S['sw_at'], (0, -4, 2)))), (0.34, _half),
                            (0.50, but(G, chest=hy(G['chest'], (0, 3, -1)), head=hy(G['head'], (0, 5, -2)), sw_at=hy(G['sw_at'], (0, 4, 0)), sw_up=ahead(38))), (0.7, G)],
                      dict(br=[(0.13, 0.33, 6)], bl=[(0.29, 0.49, 6)]), own=HANDS, lag=EARS), 0.7, 'guard-sit', 'guard', fps=30)

# --- sitting: it bows and lays it down in front, lets go, sits up. And the other way about ------------------------------------------------
_bow = but(S, hip=(0, 34, -19), chest=(0, 43, 22), hunch=56.0, head=(0, 88, 45), hroll=0.0, hpitch=-9.0, look=(1.0, -3.0), sw_at=hy(_at, (0, 3, -2)), sw_up=L['sw_up'], elbow=0.3, ear_l=6.0, ear_r=4.0, lid_l=0.1, lid_r=0.1)
_over = but(S, chest=(0, 51, 14), head=(0, 104, 28), hroll=-2.0, hpitch=-4.0, look=(1.0, -2.0), sw_at=mix(S['sw_at'], _at, 0.42), sw_up=tuple(unit(v3(0.88, 0.48, 0.14))))
_free = but(_bow, hl=0.0, hr=0.0, sw_at=_at, fl=(15, 42, 42), fr=(-15, 39, 45), chest=(0, 48, 16), head=(0, 98, 34), hpitch=-4.0)
clip('sword-down', move(0.95, [(0, S), (0.08, dict(look=(1.0, -2.0))), (0.24, _over), (0.44, _bow), (0.54, but(_bow, hl=0.0, fl=(16, 24, 50), sw_at=_at, head=hy(_bow['head'], (0, -2, 0)))), (0.64, _free),
                               (0.82, but(L, chest=hy(SIT['chest'], (0, 2, -1)), head=hy(SIT['head'], (0, 4, -2)))), (0.95, L)], own=HANDS, lag=EARS), 0.95, 'guard-sit', 'sit', fps=30)
clip('sword-up', move(0.90, [(0, L), (0.08, dict(look=(1.0, -3.0), hpitch=0.0)), (0.19, _free), (0.32, but(_bow, hl=0.0, hr=0.35, sw_at=_at, fl=(15, 26, 50), fr=(-14, 22, 54))), (0.42, but(_bow, sw_at=_at)), (0.50, _bow),
                             (0.68, _over), (0.80, but(S, chest=hy(S['chest'], (0, 3, -2)), head=hy(S['head'], (0, 5, -3)), sw_at=hy(S['sw_at'], (0, 6, 1)), look=(1.0, 0.5))), (0.90, S)], own=HANDS, lag=EARS), 0.90, 'sit', 'guard-sit', fps=30)
for _n, _on in (('sword-down', lambda t: t < 0.65), ('sword-up', lambda t: t > 0.19)):      # its paws are this side of the sword while they are at it, and behind it once they are back under it
    CLIPS[_n].pose = lambda t, f=CLIPS[_n].pose, on=_on: but(f(t), sw_low=float(on(t)))

# --- from all fours: up on its haunches, the near paw draws it from its side, down and round under the chin to in front. And back again ------
_up1 = but(D, yaw=80.0, hyaw=30.0, hip=mix(STAND['hip'], G['hip'], 0.45), chest=mix(STAND['chest'], G['chest'], 0.55), hunch=26.0, head=mix(STAND['head'], G['head'], 0.55), hpitch=7.0, fr=(-22, 56, 30), fl=(16, 52, 40), elbow=0.3)
_up1 = but(_up1, **on_back('rabbit', _up1))
_up2 = but(G, yaw=76.0, hyaw=14.0, hip=hy(G['hip'], (0, -2, -2)), chest=hy(G['chest'], (0, -4, 2)), chest_w=-16.0, head=hy(G['head'], (0, -5, 4)), look=(-2.5, -1.5), hr=1.0, hl=0.0, fl=(15, 60, 42), elbow=0.0)
_up2 = but(_up2, **on_back('rabbit', _up2))
_pull = but(_up2, chest_w=-20.0, sw_at=hy(_up2['sw_at'], (-8, 5, -4)))
_low1 = but(_up2, chest_w=-4.0, hyaw=20.0, sw_at=(-36, 72, 10), sw_up=ahead(138, -0.25), look=(-1.0, -2.0))
_low2 = but(G, chest_w=4.0, hyaw=24.0, hr=1.0, hl=0.35, sw_at=(-22, 66, 36), sw_up=ahead(92, -0.2), look=(1.0, -2.0))
clip('sword-out', move(1.10, [
    (0, D), (0.10, but(D, hip=hy(STAND['hip'], (0, -4, 2)), chest=hy(STAND['chest'], (0, -4, -2)), head=hy(STAND['head'], (0, -6, -2)))), (0.27, _up1), (0.40, _up2), (0.49, _pull), (0.60, _low1), (0.69, _low2),
    (0.80, but(G, mouth=0.30, grin=1.0, chest=hy(G['chest'], (0, 4, 2)), head=hy(G['head'], (0, 6, 1)), hpitch=9.0, sw_at=hy(G['sw_at'], (0, 7, 5)), sw_up=ahead(33), ear_l=4.0, ear_r=2.0)),      # en garde!
    (0.93, but(G, mouth=0.2, grin=1.0, hip=hy(G['hip'], (0, -3, 0)), chest=hy(G['chest'], (0, -4, 1)), head=hy(G['head'], (0, -5, 1)), sw_at=hy(G['sw_at'], (0, -4, 1)), sw_up=ahead(50))), (1.10, G)],
    dict(fl=[(0.02, 0.30, 12)], fr=[(0.06, 0.30, 12)], bl=[(0.10, 0.32, 8)], br=[(0.28, 0.46, 8)]), own=dict(fl=[(0.02, 99, 0.12)], fr=[(0.06, 99, 0.12)]), lag=EARS), 1.10, 'stand', 'guard', fps=30)
clip('sword-away', move(1.10, [
    (0, G), (0.10, but(G, sw_at=hy(G['sw_at'], (0, 3, 2)), sw_up=ahead(36))), (0.24, _low2), (0.34, _low1), (0.45, _pull), (0.54, but(_up2, chest_w=-20.0)), (0.62, but(_up2, hr=0.0, fr=(-30, 70, 6), look=(0.0, 0.0), hyaw=20.0)),
    (0.80, _up1), (0.96, but(D, hip=hy(STAND['hip'], (0, -4, 2)), chest=hy(STAND['chest'], (0, -5, 0)), head=hy(STAND['head'], (0, -7, 2)))), (1.10, D)],
    dict(fl=[(-0.5, 0.92, [(0.0, G['fl'], 0.0), (0.72, (12, 22, STAND['fl'][2]), -20.0)])], fr=[(-0.5, 0.97, [(0.0, G['fr'], 0.0), (0.74, (-12, 24, STAND['fr'][2]), -20.0)])], bl=[(0.62, 0.84, 8)], br=[(0.74, 0.92, 8)]),
    own=dict(fl=[(-1, 0.78, 0.10)], fr=[(-1, 0.82, 0.10)]), lag=EARS), 1.10, 'guard', 'stand', fps=30)
glued(CLIPS, 'rabbit', ('sword-out', 0.0, 0.40), ('sword-away', 0.55, 1.10))

POSES = {'guard': G, 'guard-sit': S, 'march': M, 'stand': STAND, 'sit': SIT}
