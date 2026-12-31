"""Two moves of the otter's own, from what river otters do (otter_moves.md, 6.6 and 6.7): it dives, and it makes a nest and sleeps in it.

`dive`   from standing to standing the other way round: a pool opens at its paws, it wriggles, goes in head first, comes up, shakes its head, and is out
         again in one leap.
`nest`   from standing to sitting: a bundle of sticks and straw drops a little way off, it fetches it in its mouth, scrapes a ring together round itself
         and sits down in it. `settle` and `nap` then go on inside it.

The critter's place on the screen does not change: it goes to the pool and back within its own window. The pool with its splash, and the sticks, are pieces
the game lays under and over it, as it does the duckling's puddle: `props()` and `hung()`, for otter_game.py.

    python design/studio/otter_river.py dive|nest OUT_DIR [every]      the move with its pieces, as the game puts them together
"""
import json
import math
import os
import sys

import numpy as np

import kit as K
import otter_clips as _own
from kit import ease, v3
from kit_act import bump
from kit_out import Clip, keyed
from ottsq_tools import TAU, but

SPECIES, USES = 'otter', ('otter_model', 'otter_clips')
LOOKS, SKULL, STAND, SIT, mirror = _own.LOOKS, _own.SKULL, _own.STAND, _own.SIT, _own.mirror
UNDER, ON, HAT, TOP = range(4)                                              # kit_export.py's layers
WATER, DEEP, SHINE = '#9ED4EE', '#79BBDD', '#E4F5FC'
BARK, STRAW = '#A97851', '#EBD08F'
FREE = 5000.0                                                              # `off` when no floor is to hold its feet and tail up

# --- the dive ----------------------------------------------------------------------------------------------------------------------------------
POOL, WIDE, LONG = 240.0, 160.0, 150.0                                     # its middle, and half its width and depth
IN, UP, LEAP, DOWN, DRY, DIVE_T = 1.70, 3.0, 5.35, 6.05, 6.75, 7.2          # it is in; it comes up; it leaps out; its paws are down; the pool begins to go


def arrow(th, **k):
    """Off the ground, drawn out along one line: th degrees nose up, its legs trailing."""
    a = math.radians(th)
    u, n = v3(0, math.sin(a), math.cos(a)), v3(0, math.cos(a), -math.sin(a))
    at = lambda f, up, x=0.0: tuple(u * f + n * up + v3(x, 0, 0))
    return but(STAND, off=FREE, hip=at(-44, 0), hip_p=th, chest=at(38, 0), chest_p=th, belly=2.0, fat=0.97, head=at(78, 16), hyaw=40.0, hpitch=0.75 * th if th > -50 else 1.1 * th + 17,
               fl=at(26, -30, 15), fr=at(18, -32, -15), bl=at(-92, -14, 16), br=at(-98, -12, -14), fl_p=70.0 - th, fr_p=70.0 - th, bl_p=100.0 - th, br_p=100.0 - th, bl_w=0.0, br_w=0.0,
               tail=(-th, -th, -th + 4, -th + 10), tail_w=(0, 0, 0, 0), ear_l=-20.0, ear_r=-20.0, **k)


def landing(th):
    """Coming down: paws first and its head up."""
    a = math.radians(th)
    at = lambda f, up, x: tuple(v3(0, math.sin(a), math.cos(a)) * f + v3(0, math.cos(a), -math.sin(a)) * up + v3(x, 0, 0))
    return but(arrow(th), head=at(72, 34, 0), hpitch=6.0, fl=at(56, -40, 15), fr=at(46, -40, -15), fl_p=-10.0, fr_p=-10.0)


_crouch = but(STAND, off=FREE, hip=(0, 41, -34), chest=(0, 32, 34), head=(0, 68, 66), hpitch=-6.0, hyaw=40.0, belly=4.0, tail=(-10, 14, 40, 74), look=(3.0, -1.5), wide=1.08)
_in = keyed([(0.0, STAND), (0.30, but(STAND, head=(0, 90, 65), hpitch=-2.0, look=(3.0, -2.0), wide=1.06)), (0.40, but(STAND, off=FREE, head=(0, 88, 66), hpitch=-4.0, look=(3.0, -2.0))), (0.68, _crouch),
             (0.80, but(_crouch, hip=(5, 42, -34), tail_w=(8, 16, 24, 30))), (0.92, but(_crouch, hip=(-5, 42, -34), tail_w=(-8, -16, -24, -30))), (1.04, but(_crouch, chest=(0, 38, 36), hip=(0, 38, -34))),
             (1.20, but(arrow(36), tail=(-22, -6, 4, 12))), (1.29, but(arrow(24), tail=(-20, -14, -8, -2))), (1.38, arrow(6)), (1.56, arrow(-38)), (1.72, arrow(-66)), (1.96, arrow(-78)), (2.2, arrow(-80))])
_way_in = ((1.04, 0, 0), (1.20, 42, 84), (1.38, 102, 134), (1.56, 164, 108), (1.72, 205, 14), (1.96, 230, -170), (2.2, 237, -380))
_low = but(SIT, off=FREE, tail=(-60, -60, -50, -40), tail_w=(10, 10, 10, 10))
_shut = dict(lid_l=1.0, lid_r=1.0)
_up = keyed([(3.0, but(_low, **_shut)), (3.40, but(_low, **_shut, hpitch=14.0)), (3.62, but(_low, **_shut, hroll=-13.0)), (3.77, but(_low, **_shut, hroll=13.0)), (3.92, but(_low, **_shut, hroll=-10.0)), (4.02, but(_low, hroll=-4.0)),
             (4.24, but(_low, mouth=0.75, wide=1.08)), (4.70, but(_low, mouth=0.6, hroll=5.0)), (5.02, but(_low, look=(-2.0, 0.0), hyaw=-10.0)), (5.17, but(_low, hyaw=-16.0))])
_turn = keyed([(2.2, arrow(-80, **_shut)), (UP, _up(UP))])                          # out of sight, so it need only not jump
_rise = ((3.0, -300), (3.20, -92), (3.38, -60), (3.56, -92), (3.94, -82), (4.32, -92), (4.70, -82), (4.98, -92), (5.17, -300), (5.35, -300))
RISES = 176.0                                                              # where it comes up: a little nearer than where it went in
_out = keyed([(5.35, but(arrow(66), hpitch=18.0)), (5.53, but(arrow(56), hpitch=20.0)), (5.69, but(arrow(30), hpitch=16.0)), (5.87, landing(2)), (6.03, landing(-14)), (6.19, but(STAND, off=FREE, chest=(0, 36, 34), hip=(0, 56, -40), head=(0, 80, 60), hpitch=8.0)),
              (6.36, but(STAND, off=0.0, hip=(0, 43, -42), head=(0, 90, 60))), (6.56, but(STAND, head=(0, 97, 60))), (6.78, STAND), (DIVE_T, STAND)])
_coil = keyed([(5.15, _up(5.15)), (LEAP, mirror(_out(LEAP)))])                # out of sight again
_way_out = ((5.35, 212, -262), (5.53, 182, -30), (5.69, 126, 92), (5.87, 62, 118), (6.03, 20, 56), (6.19, 0, 0), (DIVE_T, 0, 0))


def over(rows, t, soft=0.05):
    """Along and up by now, from rows of (time, along, up), its corners rounded."""
    ts, *cols = zip(*rows)
    return tuple(float(np.mean([np.interp(t + e, ts, c) for e in (-soft, -soft / 2, 0, soft / 2, soft)])) for c in cols)


def dive(t):
    if t < 2.2:
        p, (x, y) = _in(t), over(_way_in, t, 0.05 * float(ease((t - 1.06) / 0.1)))
    elif t < UP:
        p, (x, y) = _turn(t), over(((2.2, 237, -380), (2.5, RISES, -380), (UP, RISES, -300)), t)
    elif 5.15 < t < LEAP:
        p, (x, y) = _coil(t), over(((5.15, RISES, -300), (LEAP, 212, -262)), t, 0.0)
    elif t < LEAP:
        p, x, y = _up(t), RISES, over([(a, 0, b) for a, b in _rise], t)[1]
    else:
        p, (x, y) = mirror(_out(t)), over(_way_out, t, 0.05 * float(ease((6.12 - t) / 0.1)))
    wet = 1.40 < t < 5.72                                                  # over the pool: what is under the water does not show
    p = dict(p, x=x, y=y, wet=float(wet))
    if 5.72 <= t:
        p.update(lid_l=max(p['lid_l'], bump(t, 6.42, 6.62)), lid_r=max(p['lid_r'], bump(t, 6.42, 6.62)))
    return p


HITS = ((1.66, 220, 3, 15, 640, 260, 0), (1.80, 234, 4, 18, 800, 170, 0), (3.06, RISES, 5, 9, 400, 200, 46), (3.60, RISES, 6, 9, 440, 420, 52), (5.37, 236, 8, 12, 500, 260, 30))
# (when, where, its dice, how many drops, up, across, how far to each side they start)


def drops(t):
    """What is in the air now: (place, speed, size) of each."""
    out = []
    for at, x, seed, n, up, wide, clear in HITS:
        r, q = np.random.default_rng(seed), t - at
        for _ in range(n):
            vx, vy, s, dx, z = r.uniform(-wide, wide), r.uniform(0.45, 1.0) * up, r.uniform(4.2, 8.4), r.uniform(-22, 22), r.uniform(-14, 26)
            if clear:                                                       # round it, and not over its face
                side = 1 if vx > 0 else -1
                dx, vx = side * (clear + abs(dx)), side * (abs(vx) * 0.7 + 60)
            y = vy * q - 980 * q * q
            if q > 0 and y > -2:
                out.append(((x + dx + vx * q, max(y, 0.0), z), (vx, vy - 1960 * q), s))
    return out


def size(t):
    """How much of the pool there is: it opens, and soaks away."""
    return float(ease(t / 0.34)) * (1 - float(ease((t - DRY) / 0.40)))


def pool(t):
    """The pool: one flat picture. What is on the water is painted there (pool_look), so nothing on it has a pen round it."""
    open_ = size(t)
    if open_ < 0.06:
        return None
    s, r = K.Scene(), (WIDE * open_, 3.0, LONG * open_)
    s.group('water', k=3, plain=True)
    s.egg('water', (POOL, 0, 0), r, rest=((POOL, 0, 0), r))
    s.look = pool_look(t)
    return s


def rings(t):
    """The rings that spread from whatever broke the water, and its breath on the way to where it comes up: (where, how far across, how thick)."""
    rows = [(224, 34 + 260 * (t - 1.70), 1.70, 0.75), (232, 12 + 220 * (t - 1.94), 1.94, 0.8), (RISES + 14, 50 + 260 * (t - 5.42), 5.42, 0.7)]
    rows += [(RISES, 70 + 160 * (t - a), a, 0.62) for a in (3.04, 3.62, 4.32)]
    rows += [(234 - 58 * float(ease((t - 2.15) / 0.8)) + dx, 7 + 22 * ((t * 2.3 + dx * 0.05) % 1), 2.2, 0.82) for dx in (-14, 12)]
    return [(x, r, 5.0 * (1 - (t - a) / life) ** 0.7 + 1.0) for x, r, a, life in rows if 0 < t - a < life]


def pool_look(t):
    w, now = size(t), rings(t)

    def out(q, x, r):
        return np.hypot(q[:, 0] - x, q[:, 2] * WIDE / LONG) < r

    def shine(q):
        on = np.zeros(len(q), bool)
        for x, r, thin in now:
            on |= out(q, x, r) & ~out(q, x, r - thin)
        return on & out(q, POOL, WIDE * w * 0.93)

    return K.Look(WATER, {}, [(DEEP, ('water',), lambda q: out(q, POOL, WIDE * w * 0.80)), (SHINE, ('water',), shine)])


def splash(t):
    """The drops, in front of everything."""
    rows = drops(t)
    if not rows:
        return None
    s = K.Scene()
    for i, (q, (vx, vy), r) in enumerate(rows):                              # round in front, drawn out to a point behind
        g = f'd{i}'
        s.group(g, k=2)
        back = v3(vx, vy, 0) * -min(2.4 * r / max(1.0, math.hypot(vx, vy)), 0.05)
        s.limb(g, q, v3(q) + back, r, r * 0.35, part='water')
    return s


# --- the nest ----------------------------------------------------------------------------------------------------------------------------------
def stick(s, name, a, b, r=5.0, twig=0.45, part='stick'):
    a, b = v3(a), v3(b)
    s.group(name, k=3)
    s.limb(name, a, b, r, r * 0.8, part=part)
    m, d = a + (b - a) * twig, K.unit(b - a)
    s.limb(name, m, m + d * 13 + v3(0, 12, 3), r * 0.62, r * 0.45, part=part)


NEST_AT = 16.0                                                              # the ring's middle, from where it stands


def _bowl(front):
    """A shallow ring of sticks and straw, high at its ends and low in the middle: its far half, or its near one."""
    r, rows, sd = np.random.default_rng(4), [], 1 if front else -1
    for lay in range(3):
        for k in range(5):
            a = math.pi * (k + 0.5 + 0.28 * (lay - 1)) / 5
            m = v3(NEST_AT - 128 * math.cos(a), 6 + 8.5 * lay * ((0.16 if front else 0.38) + 0.65 * abs(math.cos(a))) + 13 * abs(math.cos(a)) ** 3, (48 if front else -34) * math.sin(a))
            d = v3(math.sin(a) * 30, 7 * -math.cos(a) * (1 if lay else 0.4), sd * math.cos(a) * 9) * r.uniform(0.85, 1.2)
            rows.append((m, d + v3(0, r.uniform(-2, 2), 0), 'straw' if (k + lay) % 2 == 1 else 'stick', lay, k))
    return rows


BACK, FRONT = _bowl(False), _bowl(True)
WALK_T = _own.WALK_T
_go = [('walk-start', _own.CLIPS['walk-start'].T), ('walk', WALK_T), ('walk-stop', _own.CLIPS['walk-stop'].T)]
FAR = sum(_own.CLIPS[c].path(T)[0] for c, T in _go)                          # how far it goes for them
TRIP = sum(T for _, T in _go)
HEAP = FAR + 128.0                                                          # where they drop, and where it lays them down
FALL, SET = 0.62, 0.85                                                       # they have dropped; it sets off
GRAB, GRAB_T = SET + TRIP, 0.80
TURN = GRAB + GRAB_T
TURN_T = _own.CLIPS['turn'].T
HOME = TURN + TURN_T
LAY = HOME + TRIP
LAY_T, DIG_T = 0.55, 1.05                                                    # down with them; and it scrapes them round itself
OTHER = LAY + LAY_T + DIG_T                                                  # it turns to the other side
DIG2 = OTHER + TURN_T
REST = DIG2 + DIG_T
SIT_T = _own.CLIPS['sit-down'].T
NEST_T = REST + SIT_T
TAKEN, LAID = GRAB + 0.42, LAY + 0.36


def _trip(t):
    """There, along the floor: the pose and how far."""
    x = 0.0
    for c, T in _go:
        clip = _own.CLIPS[c]
        if t < T - 1e-9 or c == 'walk-stop':
            q = min(max(t, 0.0), T)
            return clip.pose(q), x + clip.path(q)[0]
        t, x = t - T, x + clip.path(T)[0]


_reach = but(STAND, chest=(0, 38, 38), head=(0, 54, 74), hpitch=-14.0, look=(2.0, -1.5))
_grab = keyed([(0, STAND), (0.32, _reach), (0.46, but(_reach, head=(0, 52, 75))), (0.80, STAND)])
_lay = keyed([(0, STAND), (0.32, _reach), (0.42, _reach), (0.55, but(_reach, chest=(0, 41, 36), head=(0, 68, 70), hpitch=-8.0))])
_dug = but(_reach, chest=(0, 41, 36), head=(0, 68, 70), hpitch=-8.0)


def _dig(t, end=STAND):
    """Its forepaws scrape at them by turns, its rump up."""
    p = keyed([(0, _dug), (0.16, but(_dug, chest=(0, 39, 34), hip=(0, 51, -42))), (DIG_T - 0.28, but(_dug, chest=(0, 39, 34), hip=(0, 51, -42))), (DIG_T, end)])(t)
    k = float(ease(t / 0.12)) * float(ease((DIG_T - 0.20 - t) / 0.12))
    for n, ph in (('fr', 0.0), ('fl', 0.5)):
        u = t / 0.30 + ph
        x, _, z = STAND[n]
        p[n] = (x, 1.2 * k + 15 * k * max(0.0, math.sin(TAU * u)), z + k * (24 + 20 * math.cos(TAU * u) - 14))
        p[n + '_p'] = -18 * k * max(0.0, math.sin(TAU * u))
    w = 4 * k * math.sin(TAU * t / 0.30)
    p['hip'] = tuple(v3(p['hip']) + v3(w * 0.5, 0, 0))
    p['tail_w'] = tuple(a + b * k * math.sin(TAU * t / 0.60 - c) for a, b, c in zip(p['tail_w'], (4, 8, 12, 16), (0, 0.5, 1.0, 1.5)))
    return p


def nest(t):
    if t < SET:                                                             # what was that?
        w = float(ease((t - 0.22) / 0.16)) * float(ease((SET - t) / 0.18))
        q = float(ease((t - 0.10) / 0.10)) * float(ease((SET - t) / 0.18))
        p, x = but(STAND, hyaw=STAND['hyaw'] + 5 * w, head=tuple(v3(STAND['head']) + v3(0, 5 * w, 2 * w)), wide=1 + 0.09 * q, look=(3.0 * w, 1.5 * q - 3.0 * w), ear_l=-6.0 * q, ear_r=-6.0 * q), 0.0
    elif t < GRAB:
        p, x = _trip(t - SET)
    elif t < TURN:
        p, x = _grab(t - GRAB), FAR
    elif t < HOME:
        p, x = _own.CLIPS['turn'].pose(t - TURN), FAR
    elif t < LAY:
        p, x = _trip(t - HOME)
        p, x = mirror(p), FAR - x
    elif t < LAY + LAY_T:
        p, x = mirror(_lay(t - LAY)), 0.0
    elif t < OTHER:
        p, x = mirror(_dig(t - LAY - LAY_T)), 0.0
    elif t < DIG2:
        p, x = mirror(_own.CLIPS['turn'].pose(t - OTHER)), 0.0
    elif t < REST:
        w = min(1.0, (t - DIG2) / 0.16)
        p, x = _dig(t - DIG2), 0.0
        p = {n: _mixed(STAND[n], v, float(ease(w))) for n, v in p.items()}
    else:
        p, x = _own.CLIPS['sit-down'].pose(min(t - REST, SIT_T)), 0.0
    return dict(p, x=p['x'] + x, carry=float(TAKEN <= t < LAID))


def _mixed(a, b, w):
    return tuple(p + (q - p) * w for p, q in zip(a, b)) if isinstance(b, tuple) else a + (b - a) * w


_dice = np.random.default_rng(11)
LOOSE = [(v3(_dice.uniform(-34, 34), 5 + 4.5 * (i // 3), _dice.uniform(-16, 18)), v3(_dice.uniform(24, 32), _dice.uniform(-2, 3), _dice.uniform(-13, 13)), 'straw' if i % 3 == 1 else 'stick') for i in range(10)]


def heap(t):
    """The sticks that are not in its mouth: [(middle, half their length, what, in front of it?)]."""
    rows = []
    if t < TAKEN:                                                           # they drop out of the air, one after another, and hop once
        for i, (m, d, what) in enumerate(LOOSE):
            q = t - 0.035 * i
            if q <= 0:
                continue
            land = 0.26
            y = 260 * (1 - (q / land) ** 2) if q < land else 26 * max(0.0, 4 * ((q - land) / 0.2) * (1 - (q - land) / 0.2)) if q < land + 0.2 else 0.0
            tip = 0.5 * (1 - min(1.0, q / (land + 0.2)))
            rows.append((m + v3(HEAP, y, 0), v3(d[0], d[1] + d[0] * tip * (-1) ** i, d[2]), what, False))
        return rows
    if t < LAID:
        return rows
    for ring, front in ((BACK, False), (FRONT, True)):
        for i, (m, d, what, lay, k) in enumerate(ring):
            left = m[0] < NEST_AT
            begin = (LAY + LAY_T + 0.10 if left else DIG2 + 0.12) + 0.62 * ((lay * 5 + k + 9 * front) % 15) / 15
            m0, d0, _ = LOOSE[(lay * 5 + k + 3 * front) % len(LOOSE)]
            w = float(ease((t - begin) / 0.24))
            if w <= 0 and (lay * 5 + k + 3 * front) % 15 >= 10:      # more of them than were in the heap: they come out from under it
                continue
            start = m0 + v3(-(HEAP - FAR), 0, 0)
            rows.append((start * (1 - w) + m * w + v3(0, 34 * 4 * w * (1 - w) * 0.5, 0), d0 * (1 - w) + d * w, what, front and w > 0.5))
    return rows


def sticks(rows):
    if not rows:
        return None
    s = K.Scene()
    for i, (m, d, what, *_) in enumerate(rows):
        stick(s, f's{i}', m - d, m + d, (4.6 if what == 'straw' else 6.0) - 0.25 * (i % 3), 0.3 + 0.12 * (i % 4), what)
    return s


# --- drawn -------------------------------------------------------------------------------------------------------------------------------------
def model(p):
    s = _own.model(p)
    if p.get('carry', 0) > 0.5:                                             # a mouthful, across its mouth
        h, _, R = s.record['head']
        at = h + R @ v3(0, -31, 60)
        for i, (a, b, dy, dz, what) in enumerate(((-58, 48, 0, 0, 'stick'), (-46, 60, 6, -6, 'straw'), (-52, 52, -7, -4, 'stick'), (-38, 56, 3, 7, 'stick'), (-60, 36, -3, 6, 'straw'))):
            tip = (3, -4, 6, -7, 9)[i]
            stick(s, f'carried{i}', at + R @ v3(a, dy - tip, dz), at + R @ v3(b, dy + tip, dz), 3.4 if what == 'straw' else 4.8, 0.35 + 0.1 * i, what)
        s.over = [*s.over, *(f'carried{i}' for i in range(5))]
    if p.get('wet', 0) > 0.5:
        sink(s)
        s.record['feet'] = {f: (q[0], False, *q[2:]) for f, q in s.record['feet'].items()}      # nor does a foot stand on anything
    return s


def sink(s, at=1.5):
    """Nothing under the water: what would be is left out, and what crosses it is sliced flat, the cut the colour of the water."""
    C = K.camera()
    for g in list(s.groups.values()):
        g.forms = [f for f in g.forms if top_of(f) > at]
    s.groups = {n: g for n, g in s.groups.items() if g.forms}
    s.marks = [m for m in s.marks if min(float(q[1]) for q in m[0]) > at]
    s.over = [n for n in s.over if n in s.groups]
    if s.face is not None and (float(s.face.c[1]) < at - 6 or s.face.group not in s.groups):
        s.face = None
    if not s.groups:                                                        # all of it is under: one speck, which is no picture
        s.group('under', k=1, ink=False)
        s.egg('under', (RISES, -4, 0), (1, 1, 1), part='under')
    s.hollow(list(s.groups), (POOL, at - 600, 0), (900, 640, 900), part='surface', cut=[((0, 1, 0), 600.0, 0.0)])
    s.least = float((C @ v3(0, at, 0))[1]) - 7.0
    return s


def top_of(f):
    if f.kind == 'egg':
        return float(f.c[1] + np.sqrt(((f.R[1] * f.r) ** 2).sum()))
    return float(max(f.c[1] + f.ra, f.c[1] + f.R[1, 1] * f.L + f.rb))


for _look in LOOKS.values():
    _look.parts.update(stick=BARK, straw=STRAW, surface=WATER)
PROPS = K.Look(WATER, dict(water=WATER, deep=DEEP, shine=SHINE, stick=BARK, straw=STRAW))

CLIPS = {'dive': Clip(dive, DIVE_T, 'stand', 'back', fps=15, fast=[(0.66, 2.0), (3.0, 4.1), (5.12, 6.6)]),
         'nest': Clip(nest, NEST_T, 'stand', 'sit', fps=15, fast=[(0.0, 0.7), (SET, GRAB), (TURN, LAY), (LAY + LAY_T, OTHER + TURN_T), (DIG2, REST), (REST + 0.05, NEST_T)])}
POSES = dict(stand=STAND, sit=SIT, back=_own.BACK)


# --- for the game sheet ------------------------------------------------------------------------------------------------------------------------
def _front(t):
    return [r for r in heap(t) if r[3]]


def _behind(t):
    return [r for r in heap(t) if not r[3]]


PIECES = {'pool': ('dive', pool, UNDER), 'splash': ('dive', splash, TOP), 'nest': ('nest', lambda t: sticks(_behind(t)), UNDER), 'nest+': ('nest', lambda t: sticks(_front(t)), TOP)}
WEAR = {'pool': ['pool', 'splash'], 'nest': ['nest', 'nest+']}
INSIDE = ('settle', 'nap', 'wake')                                          # it is still in the nest in these


def props():
    """The pieces, one for each picture they are different in, as kit_wear.py has things worn."""
    out = {}
    for n, (clip, scene, _) in PIECES.items():
        for k, t in enumerate(CLIPS[clip].times()):
            if scene(t) is not None:
                def made(R, scene=scene, t=t):
                    s = scene(t)
                    return s, list(s.groups)
                out[f'{n}{k}'] = dict(kind='neck', scene=made, look=getattr(scene(t), 'look', PROPS), anchor=(0, 0, 0), tall=0)
        out[n] = out[max((q for q in out if q.startswith(n) and q[len(n):].isdigit()), key=lambda q: int(q[len(n):]))]
    return out


def hung(n, clip, k):
    """A piece on picture k of a clip, as kit_export.py asks for it: (its picture, a record to hang it by, its layer, no floor), or None."""
    own, scene, layer = PIECES[n]
    at = dict(head=[0, 0, 0, 1, 0, 0, 0], neck=[0, 0, 9999, 1, 0, 0, 0])
    if clip == own and scene(CLIPS[clip].times()[k]) is not None:
        return f'{n}{k}', at, layer, None
    if own == 'nest' and clip in INSIDE:
        return f'{n}{CLIPS["nest"].n - 1}', at, layer, None
    return None


def under(clip, k):
    """Is it in the pool on this picture?  What it wears is then cut at the water."""
    return clip == 'dive' and dive(CLIPS['dive'].times()[k])['wet'] > 0.5


if __name__ == '__main__':
    import kit_out as KO
    from PIL import Image
    what, out, every = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1
    os.makedirs(out, exist_ok=True)
    U, W, H, X, Y = K.PX * 2, 700, 300, 210, 236

    still = {}

    def put(im, s, look):
        key = repr([(n, [(f.kind, f.c.round(2).tolist(), np.round(f.R, 3).tolist(), np.round(f.r, 2).tolist() if f.kind == 'egg' else (round(f.L, 2), round(f.ra, 2))) for f in q.forms]) for n, q in s.groups.items()]) if look is PROPS else None
        if key is None or key not in still:                                 # the sticks lie still most of the time
            g = K.solve(s)
            made = K.colour(g, look, zoom=2), g.x0, g.y1
            if key:
                still[key] = made
        q, x0, y1 = made if key is None else still[key]
        big = Image.new('RGBA', im.size)
        big.paste(q, (int(round(X + x0 * U)), int(round(Y - y1 * U))))
        im.alpha_composite(big)
    then = dict(dive=[('sit-down', True), ('shake_off', True)], nest=[('settle', False), ('nap', False)])[what]
    shots = [(what, k, model(CLIPS[what].pose(t)), n) for k, (t, n) in enumerate(zip(CLIPS[what].times(), CLIPS[what].ticks))]
    for c, back in then:                                                    # and what follows it in the game
        q = _own.CLIPS[c]
        shots += [(c, k, _own.model(mirror(q.pose(t)) if back else q.pose(t)), n) for k, (t, n) in enumerate(zip(q.times(), q.ticks))]
    json.dump([n for *_, n in shots], open(f'{out}/ticks.json', 'w'))
    with KO.gate():
        for i, (c, k, s, _) in enumerate(shots):
            if i % every:
                continue
            im = Image.new('RGBA', (W, H), (47, 41, 57, 255))
            im.paste((62, 54, 74, 255), (0, Y, W, H))
            rows = [(PIECES[n][2], PIECES[n][1](CLIPS[PIECES[n][0]].times()[int(h[0][len(n):])])) for n in PIECES if (h := hung(n, c, k))]
            for layer in (UNDER, ON, TOP):
                if layer == ON:
                    put(im, s, LOOKS['common'])
                for where, scene in rows:
                    if where == layer:
                        put(im, scene, getattr(scene, 'look', PROPS))
            im.convert('RGB').save(f'{out}/{i:03d}.png')
