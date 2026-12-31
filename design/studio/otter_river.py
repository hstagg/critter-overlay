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
WATER, DEEP, SHINE, DROP = '#9ED4EE', '#79BBDD', '#E4F5FC', '#CDECFA'
BARK, STRAW = '#8E6040', '#EDD596'
FREE = 5000.0                                                              # `off` when no floor is to hold its feet and tail up

# --- the dive ----------------------------------------------------------------------------------------------------------------------------------
POOL, WIDE, LONG = 240.0, 160.0, 150.0                                     # its middle, and half its width and depth
IN, UP, LEAP, DOWN, DRY, DIVE_T = 1.70, 3.0, 5.70, 6.40, 7.10, 7.55         # it is in; it comes up; it leaps out; its paws are down; the pool begins to go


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
_way_in = ((1.04, 0, 0), (1.20, 42, 84), (1.38, 106, 134), (1.56, 174, 108), (1.72, 234, 14), (1.96, 230, -170), (2.2, 237, -380))
_low = but(SIT, off=FREE, tail=(-60, -60, -50, -40), tail_w=(10, 10, 10, 10))
_shut = dict(lid_l=1.0, lid_r=1.0)
_up = keyed([(3.0, but(_low, **_shut)), (3.40, but(_low, **_shut, hpitch=14.0)), (3.62, but(_low, **_shut, hroll=-13.0)), (3.77, but(_low, **_shut, hroll=13.0)), (3.92, but(_low, **_shut, hroll=-10.0)), (4.02, but(_low, hroll=-4.0)),
             (4.24, but(_low, mouth=0.75, wide=1.08)), (4.70, but(_low, mouth=0.6, hroll=5.0)), (5.02, but(_low, look=(-2.0, 0.0), hyaw=-10.0)), (5.40, but(_low, hyaw=-16.0))])
_turn = keyed([(2.2, arrow(-80, **_shut)), (UP, _up(UP))])                          # out of sight, so it need only not jump
_rise = ((3.0, -300), (3.20, -92), (3.38, -60), (3.56, -92), (3.94, -82), (4.32, -92), (4.70, -82), (4.96, -90), (5.12, -112), (5.36, -178), (5.50, -300), (LEAP, -300))
RISES = 176.0                                                              # where it comes up: a little nearer than where it went in
_L = lambda dt: LEAP + dt
_out = keyed([(LEAP, but(arrow(66), hpitch=18.0)), (_L(0.18), but(arrow(58), hpitch=20.0)), (_L(0.34), but(arrow(46), hpitch=18.0)), (_L(0.52), landing(4)), (_L(0.68), landing(-14)),
              (_L(0.84), but(STAND, off=FREE, chest=(0, 36, 34), hip=(0, 56, -40), head=(0, 80, 60), hpitch=8.0)),
              (_L(1.01), but(STAND, off=0.0, hip=(0, 43, -42), head=(0, 90, 60))), (_L(1.21), but(STAND, head=(0, 97, 60))), (_L(1.43), STAND), (DIVE_T, STAND)])
_way_out = ((LEAP, 312, -262), (_L(0.18), 208, -30), (_L(0.34), 116, 100), (_L(0.52), 50, 120), (_L(0.68), 2, 56), (_L(0.84), 0, 0), (DIVE_T, 0, 0))      # and through one place on its way out
_coil = keyed([(5.46, _up(5.46)), (LEAP, mirror(_out(LEAP)))])                # out of sight again


def over(rows, t, soft=0.05):
    """Along and up by now, from rows of (time, along, up), its corners rounded."""
    ts, *cols = zip(*rows)
    return tuple(float(np.mean([np.interp(t + e, ts, c) for e in (-soft, -soft / 2, 0, soft / 2, soft)])) for c in cols)


ENTRY = 246.0                                                               # it goes in here, nose to tail: the hole it makes does not move


def _through(p, x, y, t):
    """Its middle, so that the line of its body crosses the water at ENTRY."""
    (_, hy, hz), (_, cy, cz) = p['hip'], p['chest']
    w = float(ease((t - 1.60) / 0.14))
    return x + (ENTRY + y * (cz - hz) / min(-1.0, cy - hy) - x) * w


def dive(t):
    if t < 2.2:
        p, (x, y) = _in(t), over(_way_in, t, 0.05 * float(ease((t - 1.06) / 0.1)))
        if t > 1.60:
            x = _through(p, x, y, t)
    elif t < UP:
        p, (x, y) = _turn(t), over(((2.2, _through(_in(2.2), 0, -380, 2.2), -380), (2.5, RISES, -380), (UP, RISES, -300)), t)
    elif 5.46 < t < LEAP:
        p, (x, y) = _coil(t), over(((5.46, RISES, -286), (LEAP, 312, -262)), t, 0.0)
    elif t < LEAP:
        p, x, y = _up(t), RISES, over([(a, 0, b) for a, b in _rise], t)[1]
    else:
        p, (x, y) = mirror(_out(t)), over(_way_out, t, 0.05 * float(ease((_L(0.70) - t) / 0.1)) * float(ease((t - LEAP) / 0.1)))
        w = float(ease((t - _L(0.54)) / 0.13))
        for n in ('fl', 'fr') if t < _L(0.84) else ():                       # its forepaws come down where they will stand, and its body follows
            down = mirror(STAND)
            p[n] = _mixed(p[n], (down[n][0], down[n][1] - y, down[n][2] + x), w)
            p[n + '_p'] += (down[n + '_p'] - p[n + '_p']) * w
    dry = _L(0.43)                                                          # the tip of its tail is out
    p = dict(p, x=x, y=y, wet=float(1.40 < t < dry), going=float(t < 2.2))    # over the pool: what is under the water does not show
    if dry <= t:
        p.update(lid_l=max(p['lid_l'], bump(t, _L(1.07), _L(1.27))), lid_r=max(p['lid_r'], bump(t, _L(1.07), _L(1.27))))
    return p


# (when, where, its dice, how many drops, up, across, how far to each side they start)
HITS = ((1.575, ENTRY, 3, 10, 640, 300, 40), (1.74, ENTRY, 4, 9, 800, 200, 0), (3.10, RISES, 5, 4, 420, 200, 62), (3.62, RISES, 6, 5, 420, 420, 66), (_L(0.10), 212, 8, 6, 520, 260, 66), (_L(0.36), 214, 9, 5, 360, 160, 10))


def drops(t):
    """What is in the air now: (place, speed, size) of each. They set off side by side, not in a heap."""
    out = []
    for at, x, seed, n, up, wide, clear in HITS:
        r = np.random.default_rng(seed)
        for i in range(n):
            u, q = 2 * (i + 0.5) / n - 1, t - at - r.uniform(0, 0.09)
            vx, vy, s, z = wide * (u + r.uniform(-0.12, 0.12)), r.uniform(0.5, 1.0) * up, r.uniform(5.0, 8.6), r.uniform(-14, 26)
            dx = (u * 46 if not clear else math.copysign(clear, u) + u * 40) + r.uniform(-9, 9)
            y = vy * q - 980 * q * q
            if x == 212 and -0.3 < u < 0:                                   # this one would hang before its belly as it leaps out
                continue
            if q > 0 and y > -2:
                out.append(((x + dx + vx * q, max(y, 0.0), z), (vx, vy - 1960 * q), s))
    return out


SWINGS = ((0.27, 6, 1.0), (0.38, 6, 1.0), (0.50, 4, 0.8), (0.61, 3, 0.7), (0.72, 2, 0.6), (0.83, 2, 0.5))      # when its head is furthest to a side, in shake_off


def shaken(t):
    """What its shake throws off, after a dive (shake_off is every otter's; these are only for a wet one): most on the first swings."""
    out, r = [], np.random.default_rng(21)
    for at, n, big in SWINGS:
        for i in range(n):
            sd, q = (1 if (i + SWINGS.index((at, n, big))) % 2 else -1), t - at - 0.012 * i
            low = r.uniform(0, 1)
            x, y0, vx, vy, s = sd * (66 - 16 * low), 128 - 74 * low, sd * r.uniform(150, 330) * big, r.uniform(120, 330) * big, r.uniform(4.6, 7.6) * (0.8 + 0.2 * big)
            y = y0 + vy * q - 980 * q * q
            if q > 0 and y > 0:
                out.append(((x + vx * q, y, r.uniform(-10, 30)), (vx, vy - 1960 * q), s))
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
    rows = [(ENTRY, 40 + 260 * (t - 1.58), 1.58, 0.75), (ENTRY, 12 + 220 * (t - 1.94), 1.94, 0.8), (212, 50 + 260 * (t - _L(0.08)), _L(0.08), 0.8), (214, 14 + 200 * (t - _L(0.36)), _L(0.36), 0.8)]
    rows += [(RISES, 20 + 420 * (t - 3.02), 3.02, 0.36)] + [(RISES, 70 + 160 * (t - a), a, 0.62) for a in (3.62, 4.32, 5.10)] + [(RISES, 60 - 110 * (t - 5.26), 5.26, 0.40)]
    rows += [(a - b * float(ease((t - t0) / 0.8)) + dx, 7 + 22 * ((t * 2.3 + dx * 0.05) % 1), t0, life) for a, b, t0, life in ((236, 60, 2.2, 0.82), (RISES, -36, 5.52, 0.30)) for dx in (-14, 12)]
    lap = float(ease((t - 3.14) / 0.12)) * (1 - float(ease((t - 5.10) / 0.16)))   # the water laps at it while it stands there
    return [(x, r, (5.0 * (1 - (t - a) / life) ** 0.7 + 1.0) * min(1.0, (t - a) / 0.06)) for x, r, a, life in rows if 0 < t - a < life and r > 2] + [(RISES, 78 + 3 * math.sin(TAU * 1.6 * t), 5.0 * lap)] * (lap > 0.1)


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


def splash(t, thrown=drops):
    """The drops, in front of everything."""
    rows = thrown(t)
    if not rows:
        return None
    s = K.Scene()
    for i, (q, (vx, vy), r) in enumerate(rows):                              # round in front, drawn out to a point behind
        g = f'd{i}'
        s.group(g, k=2)
        back = v3(vx, vy, 0) * -min(2.4 * r / max(1.0, math.hypot(vx, vy)), 0.05)
        s.limb(g, q, v3(q) + back, r, r * 0.35, part='drop')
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
    for lay in range(2):
        for k in range(5):
            a = math.pi * (k + 0.5 + 0.34 * (lay - 0.5)) / 5
            c = math.cos(a)
            m = v3(NEST_AT - 126 * c, 6 + 9.5 * lay * ((0.1 if front else 0.7) + (0.6 if front else 0.9) * abs(c)) + 15 * abs(c) ** 3, (46 if front else -34) * math.sin(a))
            d = v3(math.sin(a) * 31 + 4, 9 * -c * (1 if lay else 0.5), sd * c * 9) * r.uniform(0.92, 1.18)
            rows.append((m, d + v3(0, r.uniform(-2, 2), 0), 'stick' if (2 * k + lay) % 5 in (0, 3) else 'straw', front))
    return rows


RING = _bowl(False) + _bowl(True)                                            # twenty: the same twenty that fall, that it carries and that it lays
WALK_T = _own.WALK_T
_go = [('walk-start', _own.CLIPS['walk-start'].T), ('walk', WALK_T), ('walk-stop', _own.CLIPS['walk-stop'].T)]
FAR = sum(_own.CLIPS[c].path(T)[0] for c, T in _go)                          # how far it goes for them
TRIP = sum(T for _, T in _go)
HEAP = FAR + 128.0                                                          # where they drop, and where it lays them down
DROP0, SET = 0.24, 1.25                                                      # they have dropped; it sets off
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


_reach = but(STAND, chest=(0, 39, 38), head=(0, 62, 74), hpitch=-12.0, look=(2.0, -1.5))
_grab = keyed([(0, STAND), (0.32, _reach), (0.46, but(_reach, head=(0, 69, 75))), (0.80, STAND)])
_set = but(_reach, head=(0, 80, 74))                                          # not so far as for the picking up: what it holds is under its chin
_dug = but(_reach, chest=(0, 41, 36), head=(0, 76, 70), hpitch=-8.0)
_lay = keyed([(0, STAND), (0.32, _set), (0.42, _set), (0.55, _dug)])


def _dig(t, end=STAND):
    """Its forepaws scrape at them by turns, its rump up."""
    p = keyed([(0, _dug), (0.16, but(_dug, chest=(0, 39, 34), hip=(0, 51, -42))), (DIG_T - 0.28, but(_dug, chest=(0, 39, 34), hip=(0, 51, -42))), (DIG_T, end)])(t)
    k = float(ease(t / 0.12)) * float(ease((DIG_T - 0.20 - t) / 0.12))
    for n, ph in (('fr', 0.0), ('fl', 0.5)):
        u = t / 0.30 + ph
        x, _, z = STAND[n]
        p[n] = (x, 3.0 * k ** 0.5 + 24 * k * max(0.0, math.sin(TAU * u)), z + k * (12 + 20 * math.cos(TAU * u)))
        p[n + '_p'] = -18 * k * max(0.0, math.sin(TAU * u))
    w = 4 * k * math.sin(TAU * t / 0.30)
    p['hip'] = tuple(v3(p['hip']) + v3(w * 0.5, 0, 0))
    p['tail_w'] = tuple(a + b * k * math.sin(TAU * t / 0.60 - c) for a, b, c in zip(p['tail_w'], (4, 8, 12, 16), (0, 0.5, 1.0, 1.5)))
    return p


def nest(t):
    if t < SET:                                                             # what was that?  It looks up, and its eyes follow them down
        up = float(ease((t - 0.06) / 0.16)) * float(ease((0.74 - t) / 0.30))
        w = float(ease((t - 0.10) / 0.18)) * float(ease((SET - t) / 0.22))
        q = float(ease((t - 0.08) / 0.10)) * float(ease((SET - t) / 0.18))
        shut = bump(t, 0.80, 0.98)
        p = but(STAND, hyaw=STAND['hyaw'] + 8 * w, head=tuple(v3(STAND['head']) + v3(0, 3 * w + 5 * up, 2 * w - 5 * up)), hpitch=STAND['hpitch'] + 17 * up - 4 * w * (1 - up), wide=1 + 0.10 * q,
                look=(3.0 * w, 4.0 * up - 2.0 * w * (1 - up)), ear_l=-8.0 * q, ear_r=-8.0 * q, lid_l=shut, lid_r=shut)
        x = 0.0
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
    return dict(p, x=p['x'] + x, carry=t if TAKEN <= t < LAID + PUT else 0.0, sweep=float(any(a + 0.02 < t < a + DIG_T - 0.22 for a in (LAY + LAY_T, DIG2))))


def _mixed(a, b, w):
    return tuple(p + (q - p) * w for p, q in zip(a, b)) if isinstance(b, tuple) else a + (b - a) * w


_dice = np.random.default_rng(11)
LOOSE = [(v3(_dice.uniform(-32, 32), 5 + 4.5 * (i // 6), _dice.uniform(-14, 20)), v3(_dice.uniform(26, 33), _dice.uniform(-2, 2), _dice.uniform(-12, 12))) for i in range(20)]
KIND = [q[2] for q in RING]
LIFT, PUT = 0.14, 0.16                                                       # up into its mouth, and down out of it


def mouthful(h, R):
    """The same twenty in its mouth, squeezed together across it: [(middle, half their length)]."""
    at, rows = h + R @ v3(0, -41, 58), []
    for i, (m, d) in enumerate(LOOSE):                                       # five in front, side by side, and the rest behind those: a bundle and not a tangle
        c, e = at + R @ v3(m[0] * 0.62, 7.0 * (i % 5 - 2) - 5.5, -6.0 * (i // 5)), R @ v3(d[0], d[1] * 0.8 + (i % 5 - 2) * 1.1, 0)
        rows.append((c, e))
    up = max(0.0, *(5 + abs(float(e[1])) - float(c[1]) for c, e in rows))    # the floor holds the bundle up as one
    return [(c + v3(0, up, 0), e) for c, e in rows]


def dropped(i):
    """Where a stick lies once it has let go: the heap it found, seen from the other side."""
    m, d = LOOSE[i]
    return v3(FAR - HEAP - m[0], m[1], m[2]), v3(-d[0], d[1], d[2])


def carried(t, h, R):
    """All twenty while it has them: up off the floor, in its mouth, and down again. The model draws them, for they go with its head."""
    u, v = float(ease((t - TAKEN) / LIFT)), float(ease((t - LAID) / PUT))
    near = K.camera()[2] * 90 * max(1 - u, v)                                # on the floor they lie in front of its nose, and they come into its mouth from there
    rows = []
    for i, (m, d) in enumerate(mouthful(h, R)):
        if u < 1:
            m, d = (LOOSE[i][0] + v3(HEAP, 0, 0)) * (1 - u) + m * u, LOOSE[i][1] * (1 - u) + d * u
        elif v > 0:
            m1, d1 = dropped(i)
            d1 = d1 if float(d1 @ d) > 0 else -d1
            m, d = m * (1 - v) + m1 * v, d * (1 - v) + d1 * v
        rows.append((m + near, d, KIND[i]))
    return rows


STROKE = 0.15                                                               # a paw comes down this often, and what it sweeps goes with it


def heap(t):
    """The sticks that are not in its mouth: [(middle, half their length, what, in front of it?, which)]."""
    rows = []
    if t < TAKEN:                                                           # they drop out of the air, one after another, and hop once, a little
        for i, (m, d) in enumerate(LOOSE):
            q, land = t - DROP0 - 0.020 * i, 0.30
            if q <= 0:
                continue
            y = 270 * (1 - 0.4 * q / land - 0.6 * (q / land) ** 2) if q < land else 5.0 * max(0.0, 4 * ((q - land) / 0.13) * (1 - (q - land) / 0.13)) if q < land + 0.13 else 0.0
            tip = 0.5 * (1 - min(1.0, q / land))
            grown = min(1.0, 0.25 + q / 0.10)                                # out of nothing, and not all at once
            rows.append((m + v3(HEAP, y, 0), v3(d[0], d[1] + d[0] * tip * (-1) ** i, d[2]) * grown, KIND[i], True, i))
        return rows
    if t < LAID + PUT:
        return rows
    for i, (m, d, what, front) in enumerate(RING):
        a, da = dropped(i)
        da = da if float(da @ d) > 0 else -da
        rank = sorted(range(20), key=lambda j: -dropped(j)[0][0]).index(i)    # the nearest to its paws first
        first = LAY + LAY_T + 0.06 + STROKE * (rank // 5)
        w = float(ease((t - first) / 0.20))
        if m[0] < NEST_AT:                                                  # this side of the nest is made at once
            at, dd = a * (1 - w) + m * w, da * (1 - w) + d * w
        else:                                                               # the rest goes back under it, and is pushed out to the other side when it has turned
            mid = v3(NEST_AT + 0.36 * (m[0] - NEST_AT), 5 + 0.3 * (m[1] - 5), m[2])
            order = sorted((j for j in range(20) if RING[j][0][0] >= NEST_AT), key=lambda j: RING[j][0][0]).index(i)
            v = float(ease((t - (DIG2 + 0.12 + STROKE * (order // 3))) / 0.22))
            at = (a * (1 - w) + mid * w) * (1 - v) + m * v
            dd = (da * (1 - w) + v3(d[0], d[1] * 0.2, d[2]) * w) * (1 - v) + d * v
            w = max(4 * w * (1 - w), 4 * v * (1 - v)) if 0 < v or w < 1 else 0.0
            at = at + v3(0, 3.0 * w, 0)
        rows.append((at, dd, what, front, i))
    return rows


def sticks(rows):
    if not rows:
        return None
    s = K.Scene()
    for m, d, what, _, i in rows:
        one(s, f's{i}', m, d, what, i)
    return s


def one(s, name, m, d, what, i):
    stick(s, name, m - d, m + d, (4.8 if what == 'straw' else 6.0) - 0.25 * (i % 3), 0.3 + 0.12 * (i % 4), what)


# --- drawn -------------------------------------------------------------------------------------------------------------------------------------
def _over(m, d):
    """Is a stick (its middle from a point, half its length; on the screen, z to the viewer) in front of that point?"""
    u = float(np.clip(-(m[:2] @ d[:2]) / max(1e-6, d[:2] @ d[:2]), -1, 1))
    q = m + d * u
    return math.hypot(q[0], q[1]) < 7.0 and q[2] > -8


def model(p):
    s = _own.model(p)
    if p.get('carry', 0) > 0:                                               # a mouthful, across its mouth
        h, _, R = s.record['head']
        rows, C, nose = carried(p['carry'], h, R), K.camera(), h + R @ v3(0, -18, 60)
        for i, (m, d, what) in enumerate(rows):
            one(s, f'carried{i}', m, d, what, i)
        if any(_over(C @ (m - nose), C @ d) for m, d, _ in rows):            # wood before its nose: a nose is painted on last, and would sit on the wood
            s.face.nose = ()
        s.over = [*s.over, *(f'carried{i}' for i in range(20))]
    if p.get('sweep', 0) > 0.5:                                             # its paws are seen over what they sweep
        s.over = [*s.over, *(n for n in ('fl', 'fr') if n not in s.over)]
    if p.get('wet', 0) > 0.5:
        sink(s, going=p['going'] > 0.5)
        s.record['feet'] = {f: (q[0], False, *q[2:]) for f, q in s.record['feet'].items()}      # nor does a foot stand on anything
    return s


def sink(s, at=1.5, going=False):
    """Nothing under the water: what would be is left out, and what crosses it is sliced flat, the cut the colour of the water."""
    C = K.camera()
    if going and float(s.record['head'][0][1]) < at - 12:                   # its head has gone in: no slab of it beside its body
        for n in ('head', 'earl', 'earr'):
            s.groups.pop(n, None)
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
PROPS = K.Look(WATER, dict(drop=DROP, stick=BARK, straw=STRAW))

CLIPS = {'dive': Clip(dive, DIVE_T, 'stand', 'back', fps=15, fast=[(0.44, 2.0), (3.0, 4.1), (4.95, 5.45), (5.68, 6.95)]),
         'nest': Clip(nest, NEST_T, 'stand', 'sit', fps=30)}
POSES = dict(stand=STAND, sit=SIT, back=_own.BACK)


# --- for the game sheet ------------------------------------------------------------------------------------------------------------------------
def _front(t):
    return [r for r in heap(t) if r[3]]


def _behind(t):
    return [r for r in heap(t) if not r[3]]


PIECES = {'pool': ('dive', pool, UNDER), 'splash': ('dive', splash, TOP), 'spray': ('shake_off', lambda t: splash(t, shaken), TOP), 'nest': ('nest', lambda t: sticks(_behind(t)), UNDER), 'nest+': ('nest', lambda t: sticks(_front(t)), ON)}
WEAR = {'pool': ['pool', 'splash'], 'spray': ['spray'], 'nest': ['nest', 'nest+']}
_times = lambda clip: (CLIPS.get(clip) or _own.CLIPS[clip]).times()
_tick = lambda t: round(t * 30)                                            # a piece's pictures go by when they are, not by their number: that shifts when the clip gets more pictures
INSIDE = ('settle', 'nap', 'wake')                                          # it is still in the nest in these


def props():
    """The pieces, one for each picture they are different in, as kit_wear.py has things worn."""
    out = {}
    for n, (clip, scene, _) in PIECES.items():
        for t in _times(clip):
            if scene(t) is not None:
                def made(R, scene=scene, t=t):
                    s = scene(t)
                    return s, list(s.groups)
                out[f'{n}{_tick(t)}'] = dict(kind='neck', scene=made, look=getattr(scene(t), 'look', PROPS), anchor=(0, 0, 0), tall=0)
        out[n] = out[max((q for q in out if q.startswith(n) and q[len(n):].isdigit()), key=lambda q: int(q[len(n):]))]
    return out


def hung(n, clip, k):
    """A piece on picture k of a clip, as kit_export.py asks for it: (its picture, a record to hang it by, its layer, no floor), or None."""
    own, scene, layer = PIECES[n]
    at = dict(head=[0, 0, 0, 1, 0, 0, 0], neck=[0, 0, 9999, 1, 0, 0, 0])
    if clip == own and scene(_times(clip)[k]) is not None:
        return f'{n}{_tick(_times(clip)[k])}', at, layer, None
    if own == 'nest' and clip in INSIDE:
        return f'{n}{_tick(_times("nest")[-1])}', at, layer, None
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

    def put(im, s, look, keep=None):
        key = repr([(n, [(f.kind, f.c.round(2).tolist(), np.round(f.R, 3).tolist(), np.round(f.r, 2).tolist() if f.kind == 'egg' else (round(f.L, 2), round(f.ra, 2))) for f in q.forms]) for n, q in s.groups.items()]) if look is PROPS else None
        if key is None or key not in still:                                 # the sticks lie still most of the time
            g = K.solve(s)
            made = K.colour(g, look, zoom=2, keep=keep), g.x0, g.y1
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
            rows = [(PIECES[n][2], PIECES[n][1](int(h[0][len(n):]) / 30)) for n in PIECES if (h := hung(n, c, k))]
            for layer in (UNDER, ON, TOP):
                if layer == ON:
                    put(im, s, LOOKS['common'])
                for where, scene in rows:
                    if where == layer:
                        put(im, scene, getattr(scene, 'look', PROPS))
                if layer == ON and s.over and any(where == ON for where, _ in rows):
                    put(im, s, LOOKS['common'], s.over)
            im.convert('RGB').save(f'{out}/{i:03d}.png')
