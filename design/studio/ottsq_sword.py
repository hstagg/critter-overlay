"""The toy sword, held in both paws in front, point up; and the clips a critter with short arms needs for it.

Holding it is a way of being, so it has poses of its own and ways in and out of them (godot/critters/sword_drawn.gd chooses):

  guard      up on its hind legs, the sword in front         guard-rest, guard-turn, and guard-down / guard-up to and from
  guard-sit  sitting facing you, holding it                  guard-sit-rest
  march      the upright walk                                march-start, march, march-stop
  sword-out, sword-away    from all fours (`stand`): the near paw takes it off its back and swings it round that side, or puts it back
  sword-down, sword-up     sitting (`sit`): laid on the ground in front, and picked up again

So in every other clip the sword is on the ground in front of a critter that sits or lies there, and along its back in one that is on all
fours, climbs, is carried or flies through the air. ottsq_swordworn.py says which, picture by picture.

A pose with the sword has sw_at (the middle of the handle) and sw_up (the way the blade points), in the critter's own frame, and hl, hr: how
far each paw is on the handle, 0 to 1. The record's `grip` carries the sword: its place, turned so that Y is the blade.

    python design/studio/ottsq_sword.py otter|squirrel OUTDIR [pose ...]     A PNG a pose with the sword drawn in, three times real size (the decision sheet)
"""
import importlib
import math
import os
import sys

import numpy as np

import kit as K
import kit_out as O
from kit import ease, rot, unit, v3
from kit_act import blink, both, bump, hold, mirror
from ottsq_tools import HANDS, TAU, Book, breathe, but, move, rest, speeds, sway
from ottsq_wardrobe2 import SWORD

JOINS = ['guard-down', 'guard-up', 'sword-down', 'sword-up', 'sword-away', 'sword-out', 'march-start', 'march-stop']      # for the game sheets: of two ways as short, the first
RESTS = {'guard': 'guard-rest', 'guard-sit': 'guard-sit-rest'}
APART = 7.5                                                              # each paw this far along the handle from its middle


def held(p, at, up, **k):
    """The pose with both paws on the handle: its left paw below, its right above."""
    at, up = v3(at), unit(v3(up))
    return but(p, sword=(tuple(at), tuple(up)), fl=tuple(at - up * APART), fr=tuple(at + up * APART), fl_p=0.0, fr_p=0.0, **k)


def blade(s, at, u, face, m):
    """at the middle of the handle, u the way it points, face the way its flat looks."""
    side = unit(v3(face) - u * (v3(face) @ u))
    n = unit(np.cross(u, side))
    s.group('blade', k=1)
    s.limb('blade', at + u * 19 * m, at + u * 66 * m, 10 * m, 10 * m, flat=0.6, near=side, part='blade', rest=((0, 0, 0), 80))
    s.limb('blade', at + u * 66 * m, at + u * 83 * m, 10 * m, 2, flat=0.6, near=side, part='blade', rest=((0, 0, 0), 80))
    s.group('grip', k=1)
    s.limb('grip', at - u * 14 * m, at + u * 14 * m, 5.4 * m, 5.4 * m, part='grip', rest=((0, 0, 0), 28))
    s.group('pommel', k=1)
    s.egg('pommel', at - u * 19 * m, v3(7, 7, 7) * m, part='pommel')
    s.group('guard', k=2)
    s.limb('guard', at + u * 17 * m - n * 19 * m, at + u * 17 * m + n * 19 * m, 5.8 * m, 5.8 * m, part='guard')


def model(mod, p, m=1.0):
    s = mod.model(p)
    if p.get('sword'):
        B, (at, up) = rot(p['yaw']), p['sword']
        face = p.get('flat', K.camera().T @ v3(0, 0, 1))                    # its flat to you
        blade(s, v3(p['x'], p['y'] * 0, p['z']) + B @ v3(at), B @ v3(up), face, m)
    return s


def look(mod, name='common'):
    import copy
    l = copy.copy(mod.LOOKS[name])
    l.parts = {**SWORD.parts, 'blade': SWORD.coat, **l.parts}
    l.marks = list(l.marks) + [q for q in SWORD.marks]
    return l


def poses(sp):
    """How big the sword is, and the poses it is shown in."""
    mod = importlib.import_module(sp + '_clips')
    front = lambda a: (math.sin(math.radians(a)), math.cos(math.radians(a)), 0.12)          # leant to one side, for sitting facing you
    ahead = lambda a: (-0.1, math.cos(math.radians(a)), math.sin(math.radians(a)))          # leant forward, for side on
    if sp == 'otter':
        stand = but(mod.SIT, yaw=58.0, hyaw=30.0, hip=(0, 56, -8), hip_p=76.0, chest=(0, 97, 2), chest_p=84.0, belly=1.0, fat=0.93, head=(0, 157, 8),
                    bl=(24, 0, 14), br=(-24, 0, 10), bl_w=12.0, br_w=12.0, tail=(-34, -14, 2, 40), tail_w=(0, 4, 8, 10))
        walk = but(stand, bl=(20, 0, 40), br=(-20, 15, -30), br_p=-46.0, hip=(0, 58, -4), chest=(0, 99, 5), head=(0, 159, 12), lean=2.0)
        laid = ((8, 8, 76), (1, 0.06, 0.1))                                                 # on the ground in front of it
        return 1.12, dict(sit=held(mod.SIT, (4, 58, 60), front(38)), stand=held(stand, (0, 80, 52), ahead(38)), walk=held(walk, (0, 82, 53), ahead(44)),
                          wash=but(mod.RUB, sword=laid),
                          roll=but(mod.FLOAT, sword=((-10, 80, 30), (0, 0.16, -1)), fl=(2, 80, 36), fr=(-20, 78, 24)))
    stand = but(mod.SIT, yaw=58.0, hyaw=30.0, hip=(0, 48, -6), hip_p=74.0, chest=(0, 82, 2), chest_p=84.0, fat=0.92, head=(0, 144, 8),
                bl=(17, 0, 12), br=(-17, 0, 8), bl_w=18.0, br_w=18.0, tail=(8, 48, 86, 164), tail_w=(6, 10, 12, 14))
    walk = but(stand, bl=(15, 0, 32), br=(-15, 14, -24), br_p=-48.0, hip=(0, 50, -3), chest=(0, 84, 4), head=(0, 146, 11))
    laid = ((6, 7, 62), (1, 0.06, 0.1))
    return 1.0, dict(sit=held(mod.SIT, (4, 43, 46), front(38)), stand=held(stand, (0, 63, 46), ahead(42)), walk=held(walk, (0, 64, 47), ahead(48)),
                     wash=but(mod.SCRUB, sword=laid), eat=but(mod.CLIPS['acorn'].pose(0.05), sword=laid))


# --- the poses the game uses ------------------------------------------------------------------------------------------
BIG = dict(otter=1.12, squirrel=1.0)                                       # how big the sword is
ON_BACK = dict(otter=((22, 26, -25), (0.10, 0.10, -1)), squirrel=((20, 21, -19), (0.10, 0.16, -1)))         # from the chest, turned with it: the handle's middle, and the way the blade points. The first of each three is to the side we see
ON_GROUND = dict(otter=((-26, 18, 76), (1, 0.05, 0.1)), squirrel=((-22, 16, 62), (1, 0.05, 0.1)))         # sitting facing you


def slung(sp, R):
    """Where it is on a chest turned R: along the side of the back that we see, and in the middle behind it when it faces us."""
    s, ((x, y, z), (u, v, w)) = float(R[2, 0]), ON_BACK[sp]
    return v3(x * s, y, z), unit(v3(u * s, v, w))


def on_back(sp, p):
    L = rot(0, 0, p['lean']) @ rot(p['chest_w'], p['chest_p'])
    at, up = slung(sp, rot(p['yaw']) @ L)
    return dict(sw_at=tuple(v3(p['chest']) + L @ at), sw_up=tuple(L @ up))


def hands(base):
    """The species' model, its paws brought to the handle, and the sword's place in the record."""
    def model(p):
        if 'sw_at' not in p:
            return base(p)
        at, up = v3(p['sw_at']), unit(v3(p['sw_up']))
        q = dict(p)
        for n, h, d in (('fl', 'hl', -1), ('fr', 'hr', 1)):
            q[n] = tuple(v3(p[n]) * (1 - p[h]) + (at + up * APART * d * p['sw_s']) * p[h])
            q[n + '_p'] = p[n + '_p'] * (1 - p[h])
        if p.get('out'):
            q['fr'] = tuple(v3(q['fr']) + v3(-p['out'], 0, 0))
        s = base(q)
        B = rot(p['yaw'])
        s.over = [n for n in s.over if n not in ('fl', 'fr')] + [n for n, h in (('fl', 'hl'), ('fr', 'hr')) if p[h] > 0.3 or n in s.over or p.get('sw_low')]
        s.record['grip'] = (v3(p['x'], p['y'], p['z']) + B @ at, K.aim(B @ up), 13)
        return s
    return model


def flipped(p):
    """mirror(), the sword with it. The paws change places on the handle, which nobody sees: each goes behind the other."""
    return dict(mirror(p), sw_at=(-p['sw_at'][0], *p['sw_at'][1:]), sw_up=(-p['sw_up'][0], *p['sw_up'][1:]), hl=p['hr'], hr=p['hl'], sw_s=-p['sw_s'])


def ahead(a, x=-0.1):
    return tuple(unit(v3(x, math.cos(math.radians(a)), math.sin(math.radians(a)))))


def holding(p, at, up):
    return but(p, sw_at=tuple(float(v) for v in at), sw_up=tuple(float(v) for v in unit(v3(up))), hl=1.0, hr=1.0, sw_s=1.0)


def clips(sp, mod):
    """The twelve clips for otter_clips or squirrel_clips: (CLIPS, POSES)."""
    C, STAND, SIT, otter = Book(), mod.POSES['stand'], mod.SIT, sp == 'otter'
    a = math.radians(46 if otter else 52)                                 # sitting, the blade leans clear of its cheek
    leant = (math.sin(a), math.cos(a), 0.12)
    if otter:
        G = holding(but(SIT, yaw=66.0, hyaw=32.0, hip=(0, 56, -8), hip_p=76.0, chest=(0, 97, 2), chest_p=84.0, belly=1.0, fat=0.93, head=(0, 157, 8), bl=(23, 0, 14), br=(-23, 0, 8), bl_w=12.0, br_w=12.0,
                        tail=(-34, -14, 2, 40), tail_w=(0, 4, 8, 10)), (0, 80, 52), ahead(38))
        S = holding(SIT, (4, 58, 60), leant)
        stride, T, lift, wide, mid, rise = 84.0, 0.80, 22.0, 19.0, 4.0, 4.5
    else:
        G = holding(but(SIT, yaw=66.0, hyaw=32.0, hip=(0, 48, -6), hip_p=74.0, chest=(0, 82, 2), chest_p=84.0, fat=0.92, head=(0, 144, 8), bl=(17, 0, 12), br=(-17, 0, 6), bl_w=14.0, br_w=14.0,
                        tail=(8, 48, 86, 164), tail_w=(6, 10, 12, 14)), (0, 63, 46), ahead(42))
        S = holding(SIT, (4, 43, 46), leant)
        stride, T, lift, wide, mid, rise = 84.0, 0.56, 20.0, 15.0, 5.0, 4.5
    back = dict(on_back(sp, STAND), hl=0.0, hr=0.0, sw_s=1.0)
    D = but(STAND, **back)
    at, up = ON_GROUND[sp]
    L = but(SIT, sw_at=at, sw_up=tuple(unit(v3(up))), hl=0.0, hr=0.0, sw_s=1.0)
    k = 1.0 if otter else 0.83                                            # the squirrel's body is that much lower
    hy = lambda p, d: tuple(a + b for a, b in zip(p, d))
    # it breathes, the blade with it; looks up at the point once
    breath = lambda n, h: lambda t: (lambda w: dict(sw_at=(0, h * w, 0)))(breathe(3.0, n)(t)['breath'] - breathe(3.0, n)(0)['breath'])
    alive = lambda t: dict(hpitch=5.0 * hold(t, 1.0, 2.1, 0.25), look=(1.6 * hold(t, 1.0, 2.1, 0.12), 1.2 * hold(t, 1.0, 2.1, 0.12)))
    n = 1 if otter else 2
    C.clip('guard-rest', rest(G, breathe(3.0, n, head=1.4, hands=0), breath(n, 1.6), sway(3.0, 6, lift=3), blink(0.8), alive), 3.0, 'guard', 'guard', loop=True, fps=10)
    C.clip('guard-sit-rest', rest(S, breathe(3.0, n, head=1.8, hands=0), breath(n, 1.6), sway(3.0, 5, lift=3), blink(2.4),
                                  lambda t: dict(hroll=5.0 * hold(t, 0.9, 2.0, 0.25), look=(-1.8 * hold(t, 0.9, 2.0, 0.1), 0.0))), 3.0, 'guard-sit', 'guard-sit', loop=True, fps=10)

    # the march: upright, knees up, the sword kept level in front, a small bob on each step
    speed, duty = stride / T, 0.58

    def march(t, u0=0.0):
        u = (t / T + u0) % 1.0
        cs, sn = math.cos(math.radians(G['yaw'])), math.sin(math.radians(G['yaw']))
        p = dict(G)
        for f, ph in (('bl', 0.0), ('br', 0.5)):
            q, sd = (u + ph) % 1.0, 1 if f == 'bl' else -1
            if q < duty:
                s, y, a = stride * duty * (0.5 - q / duty), 0.0, 0.0
            else:
                v = (q - duty) / (1 - duty)
                s, y = stride * duty * (float(ease(v)) - 0.5), lift * max(0.0, math.sin(math.pi * v)) ** 0.9
                a = -34 * math.sin(math.pi * min(1, v * 1.6)) + 16 * math.sin(math.pi * max(0, v - 0.45) / 0.55)
            p[f] = (sd * wide * 0.8 + s * cs, y, mid + s * sn)                 # along the way it goes, which is not quite the way it faces
            p[f + '_p'], p[f + '_w'] = a, sd * 4.0
        w, side = math.cos(2 * TAU * (u - 0.04)), math.cos(TAU * (u - 0.29))      # lowest as a foot lands, highest over it; and over the foot that is down
        bob = rise * w
        p['hip'], p['chest'], p['head'] = hy(G['hip'], (5.0 * side, -bob, 3)), hy(G['chest'], (4.6 * side, -bob * 1.1, 6)), hy(G['head'], (4.0 * side, -bob * 0.9, 9))
        p['hip_w'], p['chest_w'] = 7.0 * math.cos(TAU * u), -5.0 * math.cos(TAU * u)
        p['lean'], p['hroll'] = 4.5 * side, 3.0 * math.cos(TAU * (u - 0.36))        # it rolls from foot to foot, the head a little after
        late = math.cos(2 * TAU * (u - 0.16))
        p['sw_at'] = hy(G['sw_at'], (3.2 * side, -rise * late, 5))
        p['sw_up'] = ahead(38 + 5.0 * late if otter else 42 + 5.0 * late)
        p['tail'] = tuple(v + a * math.cos(2 * TAU * (u - d)) for v, a, d in zip(G['tail'], (2, 3, 4, 6), (0.1, 0.18, 0.28, 0.4)))
        p['tail_w'] = tuple(v + a * math.cos(TAU * (u - d)) for v, a, d in zip(G['tail_w'], (3, 6, 9, 12), (0.1, 0.2, 0.32, 0.45)))
        return p
    M = march(0)
    C.clip('march', march, T, 'march', 'march', loop=True, fps=30, path=lambda t: (speed * t, 0.0))
    go, stop = speeds((0, 0), (0.10, 0), (0.42, speed)), speeds((0, speed), (0.30, 0), (0.45, 0))
    C.clip('march-start', move(0.42, [(0, G), (0.12, dict(hip=hy(G['hip'], (-2, -3, 1)), chest=hy(G['chest'], (-2, -4, 4)), head=hy(G['head'], (-2, -4, 6)), sw_up=ahead(46))), (0.42, M)],
                               dict(bl=[(0.12, 0.40, lift)], br=[(0.03, 0.14, 4)]), path=go, own=HANDS), 0.42, 'guard', 'march', fps=30, path=go)
    C.clip('march-stop', move(0.45, [(0, M), (0.16, dict(hip=hy(G['hip'], (0, -4, 2)), chest=hy(G['chest'], (0, -5, 5)), head=hy(G['head'], (0, -6, 9)), hpitch=9.0, sw_up=ahead(50))), (0.45, G)],
                              dict(br=[(0.04, 0.24, lift * 0.8)], bl=[(0.24, 0.40, 5)]), path=stop, own=HANDS), 0.45, 'march', 'guard', fps=30, path=stop)

    # round to the other way, through facing you: the face first, little steps on the spot. The blade goes down and round under its chin, never up
    # past its face, and never straight at us, where nothing would be left of it
    F = but(G, yaw=0.0, hyaw=-8.0, chest_w=-8.0, hip_w=6.0, bl=(24 if otter else 18, 0, 10), br=(-24 if otter else -18, 0, 10), sw_at=(0, G['sw_at'][1] + 4, G['sw_at'][2] + 2), sw_up=tuple(unit(v3(0.0, -0.72, 0.69))), sw_s=0.0,
            tail_w=(20, 34, 44, 50))
    low = lambda x, y: tuple(unit(v3(x, y, 0.62)))
    mid_ = lambda p, q, **k: but({n: (tuple((a + b) / 2 for a, b in zip(p[n], q[n])) if isinstance(p[n], tuple) else (p[n] + q[n]) / 2) for n in p}, **k)
    far_ = but(flipped(G), yaw=-54.0, hyaw=-34.0, hip=hy(G['hip'], (0, -2, 0)), chest=hy(G['chest'], (0, -2, 0)), chest_w=-4.0, sw_up=(0.1, *ahead(70)[1:]))
    C.clip('guard-turn', move(0.95, [
        (0, G), (0.14, dict(hyaw=8.0, chest_w=-8.0, look=(-3.0, 0.0), sw_up=ahead(62), hip=hy(G['hip'], (0, -3, 0)), chest=hy(G['chest'], (0, -3, 0)), head=hy(G['head'], (-2, -4, 0)))),
        (0.31, mid_(G, F, sw_up=low(0.45, -0.35))), (0.45, F), (0.59, mid_(far_, F, sw_up=low(-0.45, -0.35))), (0.75, far_), (0.95, flipped(G))],
        dict(br=[(0.08, 0.30, 8), (0.48, 0.66, 8)], bl=[(0.26, 0.45, 8), (0.64, 0.84, 6)]), own=HANDS, lag=dict(tail=0.05, tail_w=0.09)), 0.95, 'guard', 'back:guard', fps=30)

    # up and down between standing guard and sitting with it
    half = but(G, yaw=34.0, hyaw=14.0, hip=hy(SIT['hip'], (0, 2, 0)), hip_p=66.0, chest=tuple(a * 0.55 + b * 0.45 for a, b in zip(SIT['chest'], G['chest'])), head=tuple(a * 0.6 + b * 0.4 for a, b in zip(SIT['head'], G['head'])),
               sw_at=tuple((a + b) / 2 for a, b in zip(S['sw_at'], G['sw_at'])), sw_up=tuple(unit(v3(S['sw_up']) + v3(G['sw_up']))), fat=1.0,
               tail=tuple((a + b) / 2 for a, b in zip(SIT['tail'], G['tail'])), tail_w=tuple((a + b) / 2 for a, b in zip(SIT['tail_w'], G['tail_w'])))
    down = move(0.7, [(0, G), (0.10, dict(hyaw=16.0)), (0.34, half), (0.50, but(S, hip=hy(S['hip'], (0, -3, 0)), chest=hy(S['chest'], (0, -6, 2)), head=hy(S['head'], (0, -9, 3)), sw_at=hy(S['sw_at'], (0, -5, 0)), fat=1.04)), (0.7, S)],
                dict(bl=[(0.08, 0.30, 7)], br=[(0.24, 0.46, 7)]), own=HANDS, lag=dict(tail=0.05, tail_w=0.08))
    C.clip('guard-down', down, 0.7, 'guard', 'guard-sit', fps=30)
    rise_ = move(0.65, [(0, S), (0.12, but(S, hyaw=14.0, hip=hy(S['hip'], (0, -3, 0)), chest=hy(S['chest'], (0, -6, 4)), head=hy(S['head'], (0, -8, 6)), sw_at=hy(S['sw_at'], (0, -4, 2)))), (0.32, half), (0.48, but(G, chest=hy(G['chest'], (0, 3, 0)), head=hy(G['head'], (0, 4, -1)))), (0.65, G)],
                 dict(br=[(0.14, 0.34, 7)], bl=[(0.30, 0.50, 7)]), own=HANDS, lag=dict(tail=0.05, tail_w=0.08))
    C.clip('guard-up', rise_, 0.65, 'guard-sit', 'guard', fps=30)

    # sitting: bows and lays it down in front, lets go, sits up. And the other way about. Its chin stays clear of the guard, or that looks like a tongue
    at2 = hy(at, (0, 3, -2))
    bow = but(S, hip=hy(SIT['hip'], (0, 0, -4)), hip_p=SIT['hip_p'] - 14, chest=(0, SIT['chest'][1] - 20 * k, 25 * k), chest_p=42.0, head=(0, SIT['head'][1] - (38 if otter else 26) * k, 38 * k), hpitch=-8.0, look=(1.0, -2.5), sw_at=at2, sw_up=tuple(unit(v3(up))),
              lid_l=0.12, lid_r=0.12)
    over = but(S, chest=hy(SIT['chest'], (0, -7 * k, 9 * k)), chest_p=62.0, head=hy(SIT['head'], (0, -14 * k, 14 * k)), hpitch=-4.0, look=(1.0, -1.5), sw_at=tuple(a * 0.62 + b * 0.38 for a, b in zip(S['sw_at'], at)),
               sw_up=tuple(unit(v3(0.86, 0.52, 0.14))))
    C.clip('sword-down', move(0.95, [(0, S), (0.08, dict(look=(1.0, -2.0))), (0.24, over), (0.44, bow), (0.54, but(bow, hl=0.0, hr=1.0, fl=(18, 26 * k, 56 * k), sw_at=at, head=hy(bow['head'], (0, -2, 0)))),
                                     (0.64, but(bow, hl=0.0, hr=0.0, sw_at=at, fl=(17, 44 * k, 52 * k), fr=(-17, 40 * k, 56 * k), chest=hy(bow['chest'], (0, 8 * k, -8 * k)), head=hy(bow['head'], (0, 10 * k, -8 * k)), chest_p=50.0, hpitch=-4.0)),
                                     (0.82, but(L, chest=hy(SIT['chest'], (0, 2, -1)), head=hy(SIT['head'], (0, 4, -2)), look=(0.0, 0.0))), (0.95, L)], own=HANDS), 0.95, 'guard-sit', 'sit', fps=30)
    C.clip('sword-up', move(0.90, [(0, L), (0.10, dict(look=(1.0, -2.5), hpitch=-3.0)), (0.32, but(bow, hl=0.0, hr=0.35, sw_at=at, fl=(16, 32 * k, 56 * k), fr=(-14, 24 * k, 60 * k))), (0.42, but(bow, sw_at=at)), (0.50, bow),
                                   (0.68, over), (0.80, but(S, chest=hy(S['chest'], (0, 3, -2)), head=hy(S['head'], (0, 5, -3)), sw_at=hy(S['sw_at'], (0, 6, 1)), look=(1.0, 0.5))), (0.90, S)], own=HANDS),
           0.90, 'sit', 'guard-sit', fps=30)
    for n in ('sword-down', 'sword-up'):                                   # both paws are this side of the sword from first to last: at the floor a paw came and went over the blade
        C[n].pose = lambda t, f=C[n].pose: but(f(t), sw_low=1.0)

    # from all fours: rises, its near paw goes back to the handle, draws it and swings it round its near side, under its chin, to in front. And
    # the same way back. The sword is this side of it all the way, so that you see where it comes from
    mix = lambda a, b, w: tuple(p * (1 - w) + q * w for p, q in zip(a, b))
    up1 = but(D, yaw=82.0, hyaw=30.0, hip=mix(STAND['hip'], G['hip'], 0.45), hip_p=34.0, chest=mix(STAND['chest'], G['chest'], 0.52), chest_p=42.0, head=mix(STAND['head'], G['head'], 0.55), hpitch=7.0, belly=3.0,
              fr=(-30, 70 * k, 24 * k), fl=(20, 62 * k, 40 * k), tail=mix(STAND['tail'], G['tail'], 0.5), tail_w=mix(STAND['tail_w'], G['tail_w'], 0.5))
    up1 = but(up1, **on_back(sp, up1))
    up2 = but(G, yaw=76.0, hyaw=14.0, hip=hy(G['hip'], (0, -3, -2)), hip_p=66.0, chest=hy(G['chest'], (0, -4, 2)), chest_p=70.0, chest_w=-16.0, head=hy(G['head'], (0, -5, 4)), hpitch=4.0, look=(-2.5, -1.0), hr=1.0, hl=0.0, fl=(17, 72 * k, 46 * k))
    up2 = but(up2, **on_back(sp, up2))
    at_ = up2['sw_at']
    pull = but(up2, chest_w=-20.0, sw_at=hy(at_, (-8, 7 * k, -5)))                                                          # it comes free
    low1 = but(up2, chest_w=-4.0, hyaw=20.0, sw_at=(-40 * k, 99 * k, 8 * k), sw_up=ahead(131, -0.25), look=(-1.0, -2.0))
    low2 = but(G, chest_w=4.0, hyaw=26.0, hr=1.0, hl=0.35, sw_at=(-26 * k, 84 * k, 38 * k), sw_up=ahead(92, -0.2), look=(1.0, -2.0))
    steps = dict(fl=[(0.02, 0.30, 12)], fr=[(0.06, 0.30, 12)], bl=[(0.10, 0.32, 8)], br=[(0.28, 0.46, 8)])
    free = dict(fl=[(0.02, 99, 0.12)], fr=[(0.06, 99, 0.12)])
    C.clip('sword-out', move(1.10, [(0, D), (0.10, but(D, hip=hy(STAND['hip'], (0, -4, 2)), chest=hy(STAND['chest'], (0, -5, -2)), head=hy(STAND['head'], (0, -6, -2)))), (0.27, up1), (0.40, up2), (0.49, pull), (0.60, low1), (0.69, low2),
                                    (0.80, but(G, chest_w=-6.0, hpitch=10.0, mouth=0.30, chest=hy(G['chest'], (0, 5, 3)), head=hy(G['head'], (0, 7, 2)), sw_at=hy(G['sw_at'], (0, 7 * k, 8)), sw_up=ahead(33))),      # en garde!
                                    (0.93, but(G, chest_w=-3.0, mouth=0.22, hip=hy(G['hip'], (0, -3, 0)), chest=hy(G['chest'], (0, -4, 1)), head=hy(G['head'], (0, -5, 1)), sw_at=hy(G['sw_at'], (0, -4, 2)), sw_up=ahead(50))), (1.10, G)], steps, own=free, lag=dict(tail=0.05, tail_w=0.05)), 1.10, 'stand', 'guard', fps=30)
    C.clip('sword-away', move(1.10, [(0, G), (0.10, but(G, sw_at=hy(G['sw_at'], (0, 3, 3)), sw_up=ahead(34))), (0.24, low2), (0.34, low1), (0.45, pull), (0.54, but(up2, chest_w=-20.0)), (0.62, but(up2, hr=0.0, fr=(-34, 84 * k, 4), look=(0.0, 0.0), hyaw=20.0)),
                                     (0.80, up1), (0.96, but(D, hip=hy(STAND['hip'], (0, -4, 2)), chest=hy(STAND['chest'], (0, -6, 0)), head=hy(STAND['head'], (0, -7, 2)))), (1.10, D)],
                              dict(fl=[(-0.5, 0.92, [(0.0, G['fl'], 0.0), (0.72, (14, 24 * k, STAND['fl'][2]), -20.0)])], fr=[(-0.5, 0.97, [(0.0, G['fr'], 0.0), (0.74, (-14, 26 * k, STAND['fr'][2]), -20.0)])], bl=[(0.62, 0.84, 8)], br=[(0.74, 0.92, 8)]),
                              own=dict(fl=[(-1, 0.78, 0.10)], fr=[(-1, 0.82, 0.10)]), lag=dict(tail=0.05, tail_w=0.05)), 1.10, 'guard', 'stand', fps=30)
    glued(C, sp, ('sword-out', 0.0, 0.40), ('sword-away', 0.55, 1.10))
    if otter:                                                             # its near paw goes round the outside of its body to the handle: straight there was through it, and the arm was gone for four pictures
        f = C['sword-out'].pose
        C['sword-out'].pose = lambda t: dict(f(t), out=22.0 * float(ease((t - 0.24) / 0.09)) * float(ease((0.60 - t) / 0.12)))
    return C, {'guard': G, 'guard-sit': S, 'march': M, 'stand': STAND, 'sit': SIT}


def glued(C, sp, *spans):
    """On its back the sword goes exactly with the back, whatever the keys between say; into the paw over a few pictures."""
    for n, a, z in spans:
        f = C[n].pose

        def pose(t, f=f, a=a, z=z):
            p, r = f(t), 0.08
            w = float(ease((t - a + r) / r)) if a > 0 else 1.0
            w *= float(ease((z + r - t) / r)) if t > z else 1.0
            if w <= 0:
                return p
            b = on_back(sp, p)
            return but(p, sw_at=tuple(v3(p['sw_at']) * (1 - w) + v3(b['sw_at']) * w), sw_up=tuple(unit(v3(p['sw_up']) * (1 - w) + v3(b['sw_up']) * w)))
        C[n].pose = pose


if __name__ == '__main__':
    sp, out, *want = sys.argv[1:]
    mod = importlib.import_module(sp + '_clips')
    big, P = poses(sp)
    os.makedirs(out, exist_ok=True)
    K.size(dict(otter=0.66, squirrel=0.43)[sp])
    with O.gate():
        for n in want or P:
            K.colour(K.solve(model(mod, P[n], big)), look(mod), zoom=3).save(os.path.join(out, f'{sp}-{n}.png'))
