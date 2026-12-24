"""The turtle's half of its scene with the dragon (dragon_ride): the dragon lays its head on the ground, the turtle climbs up its
snout, is flown about on top of its head, and climbs down again. The dragon's side is its own (dragon_carry.py, dragon_set.py) and
only read here: where the turtle is and when, and how far the head under it is tipped, come from its script.

    python design/studio/kit_out.py turtle_clips dragon_ride-a --draw --zoom 1,3
    python design/studio/duckling_with_dragon.py ride          the two together

It starts facing the dragon and ends facing away from it, as `turn` does. On the head its way (path) is the dragon's, its feet on that
point. On the ground it is its own: the dragon's script has it wait nearer than a turtle with a neck can stand without its own head
hiding the dragon's, so it waits STAND_OFF further away, sets off while the head is coming down, and walks as far clear again."""
import functools
import math

import numpy as np

import turtle_moves as V
from duckling_forms import ramp
from duckling_motion import Clip, K, TAU, curve, env, smooth
from duckling_dragon_way import TABLE, way
from turtle_moves import DOWN, PERCH, STAND, STANDR, adds, blink, free, look, place, wag

GO = way('ride')
NOSE = TABLE['ride']['nose']                                           # how far down the dragon's points, twenty a second
UP, ON, OFF, DOWN_AGAIN = 1.38, 2.52, 6.62, 7.95                       # sets off; on the crown; leaves it; stops
T = 9.45
STAND_OFF = 145.0
IN = ((0.0, 1.38, 1.60, 1.84, 2.08, 2.30), (-STAND_OFF, -STAND_OFF, -112.0, -56.0, 0.0, 39.0))        # along the ground, 0 where the dragon has it wait
OUT = ((6.90, 7.05, 7.27, 7.52, 7.95, T), (42.0, 14.0, -32.0, -72.0, -96.0, -96.0))           # briskly at first: until it is past, it hides the dragon's face


def WAY(t):
    """(along, up, size)"""
    x, y, z = GO(t)
    far = GO((ON + OFF) / 2)[2]                                          # its size on the dragon: it gets there over the whole walk in, and back over the whole walk out,
    z = 1 - (1 - far) * smooth((t - UP) / (ON + 0.10 - UP)) if t < 4 else far + (1 - far) * smooth((t - OFF) / (DOWN_AGAIN - OFF))        # not while it holds still
    if t < 2.40:
        k = smooth((t - 2.20) / 0.2)
        x = x * k + float(curve(*map(np.array, IN), min(t, 2.30))) * (1 - k)
    elif t > 6.90:
        k = smooth((t - 6.90) / 0.12)
        x = x * (1 - k) + float(curve(*map(np.array, OUT), t)) * k
    return x, y, z


SNOUT = 46.0                                                           # how steep the climb up it is


def tip(t):
    """How far the top of the dragon's head slopes under it, + up towards the dragon's back."""
    f = min(max(t * 20, 0), len(NOSE) - 1.001)
    i = int(f)
    return 0.85 * (NOSE[i] + (NOSE[i + 1] - NOSE[i]) * (f - i))


def ground(t):
    """The slope of what it stands on: the floor, the snout, the crown, the snout, the floor. On the snout, as steep as it can be with
    its back edge (going up) or its chin (coming down) clear of the floor."""
    x, y, z = WAY(t)
    if t < ON:
        k = smooth((t - 1.94) / 0.2)
        fits = math.degrees(math.asin(min(0.72, max(0.0, y / z / 96))))
        u = smooth((t - 2.34) / 0.2)
        return min(SNOUT, fits) * k * (1 - u) + tip(t) * u
    if t < OFF:
        return tip(t)
    fits = math.degrees(math.asin(min(0.72, max(0.0, y / z / 150))))
    u = smooth((t - OFF) / 0.14)
    return tip(t) * (1 - u) + min(SNOUT, fits) * u


@functools.lru_cache(maxsize=None)
def _gone():
    """How far its legs have carried it, in its own units, by each 240th of a second."""
    ts = np.arange(int(T * 240) + 1) / 240
    q = np.array([WAY(t) for t in ts])
    d = np.hypot(np.diff(q[:, 0]), np.diff(q[:, 1])) / q[1:, 2]
    d[(ts[1:] > ON) & (ts[1:] < OFF)] = 0
    return np.concatenate([[0], np.cumsum(d)])


def stands(p, sets):
    """Its feet under it, however it is turned: a mix of (how much, how far out front and back, forward, out)."""
    for k in ('fl', 'fr', 'bl', 'br'):
        x = z = e = 0.0
        for w, (ef, eb, f, of, ob) in sets:
            a, b = place(k, p['yaw'], f if k[0] == 'f' else 0, of if k[0] == 'f' else ob)
            x, z, e = x + w * a, z + w * b, e + w * (ef if k[0] == 'f' else eb)
        p.update({k + 'x': x, k + 'z': z, k + 'e': e, k + 'y': 0.0, k + 'p': 0.0})


UPRIGHT, GRIP = (1.0, 1.0, 0, 0, 0), (0.72, 0.42, 22, 4, 8)
BEAT, SWING = 0.30, 0.17                                               # as fast as it can go
ORDER = dict(fr=0.0, bl=0.08, fl=0.5, br=0.58)


def far(t):
    return float(_gone()[min(max(int(t * 240), 0), len(_gone()) - 1)])


def stepping(t, k, a, b):
    """(how far ahead of its place under it a foot is, how high, toes) between a and b: a foot that is down stays where it is, and
    each step lands where the body will be half way through its stand."""
    at, i = far(a), 0
    while True:
        up = a + 0.02 + (ORDER[k] + i) * BEAT
        if up + SWING > b + 1e-6 or t < up:
            return at - far(t), 0.0, 0.0
        last = up + BEAT + SWING > b + 1e-6
        to = far(b) if last else far(up + SWING + (BEAT - SWING) / 2)
        if t < up + SWING:
            u = (t - up) / SWING
            return at + (to - at) * smooth(u) - far(t), 15 * math.sin(math.pi * u), 20 * math.sin(math.pi * u)
        at, i = to, i + 1


def rear(t):
    """Up on its hind legs with its front paws on the dragon's brow, before the rest of it follows."""
    return 27.0 * smooth((t - 1.76) / 0.30) * (1 - smooth((t - 2.14) / 0.24))


def legs(size):
    """size: the hatchling's legs are shorter, so the same ground is more of them."""
    return lambda t, p: _legs(t, p, size)


def _legs(t, p, size):
    on = smooth((t - ON + 0.12) / 0.2) * (1 - smooth((t - OFF + 0.22) / 0.2))          # down on its belly, holding on
    was = p['yaw']
    p['yaw'] = 90.0 * (1 - smooth((t - ON) / 0.2)) + was * smooth((t - ON) / 0.2) if t < 4 else -90.0 * smooth((t - OFF + 0.2) / 0.2) + was * (1 - smooth((t - OFF + 0.2) / 0.2))
    stands(p, ((1 - on, UPRIGHT), (on, GRIP)))
    for a, b, way_ in ((UP, ON, -1.0), (OFF, DOWN_AGAIN, 1.0)):
        if a < t < b:
            for c in ORDER:
                r, lift, toe = stepping(t, c, a, b)
                p[c + 'x'] += way_ * r / size
                p[c + 'y'] += lift
                p[c + 'p'] += toe
            k, d = env(t, a, b, 0.15, 0.15), TAU * (t - a) / BEAT
            p['roll'] += 2.4 * math.cos(d) * k
            p['tw'] += 24 * math.sin(d - 1) * k
            p['y'] += 1.6 * math.cos(2 * d) * k
    up = rear(t)
    p['pitch'] -= up
    p['y'] += 0.30 * up
    for c in ('fl', 'fr'):
        p[c + 'y'] += 1.25 * up
        p[c + 'x'] -= 0.5 * up
        p[c + 'p'] -= 0.8 * up
    p['yaw'] = was
    for c, o in (('fl', 0.0), ('br', 0.12), ('fr', 0.5), ('bl', 0.62)):                 # shuffling round on the crown, a paw at a time
        q = ((t - 2.66) / 0.46 + o) % 1.0
        p[c + 'y'] += 9 * max(0.0, math.sin(TAU * q)) * env(t, 2.66, 3.62, 0.1, 0.12)


def floor(t, p):
    """The house tips with what is under it, the head stays level."""
    w = ground(t)
    p['wall'] = w
    h = math.radians(p['hyaw'])
    k = 0.85 if ON < t < OFF else 0.45
    p['hroll'] -= k * w * math.cos(h)
    p['hpitch'] += k * w * math.sin(h)


def swaying(t, p):
    """Flown about: the head goes where they are going a little before the house does."""
    v = lambda q: (GO(q + 0.05)[0] - GO(q - 0.05)[0]) / 0.1
    k = env(t, 3.3, 6.5, 0.4, 0.2)
    p['roll'] += 0.055 * v(t - 0.08) * k
    p['hroll'] += 0.045 * v(t + 0.05) * k
    p['ny'] += 4 * math.sin(TAU * 1.5 * t) * env(t, 4.4, 5.8, 0.2, 0.2)


def paws(size):
    """A paw up in the wind on the way round. The hatchling's head is bigger, so its paw has further to go to clear it."""
    out, high = (50, 40) if size == 1.0 else (84, 62)

    def add(t, p):
        k, c = env(t, 4.55, 5.75, 0.2, 0.2), 'fl'
        if k:
            was = {q: p[c + q] for q in 'exzyp'}
            s = math.sin(TAU * 2.2 * (t - 4.71)) * env(t, 4.71, 5.63, 0.08, 0.1)
            p[c + 'e'] = 1.0
            free(p, c, 12, out + 13 * s, p['y'] + high - 6 * abs(s), -34)
            for q in 'exzyp':
                p[c + q] = was[q] * (1 - k) + p[c + q] * k
    return add


def thanks(t, p):
    """Three big nods up at the dragon's friend out there, a front paw patting the floor with each."""
    k = env(t, 8.22, 9.15, 0.10, 0.12)
    s = 0.5 - 0.5 * math.cos(TAU * (t - 8.22) / 0.31)
    p['ny'] += 11 * s * k
    p['hpitch'] -= 9 * s * k
    p['y'] += 3 * s * k
    c = 'fr' if int((t - 8.22) / 0.31) % 2 == 0 else 'fl'
    p[c + 'y'] += 15 * s * k
    p[c + 'p'] += 14 * s * k


H = lambda v: DOWN + (22 + v) * V.UNIT                                # how high the shell is, in the study's figures
ks = [
    # a big head comes down in front of it, all the way to the floor
    K(0.35, neck=1.05, hyaw=56, hpitch=-16, eyel=1.1, eyer=1.1), K(0.62, neck=1.1, hyaw=62, hpitch=-16, eyel=1.25, eyer=1.25),
    K(0.95, neck=0.72, hyaw=68, hpitch=2, pitch=2, y=H(-3), eyel=1.3, eyer=1.3), K(1.14, neck=0.70, hyaw=70, hpitch=6, y=H(-3), eyel=1.3, eyer=1.3),
    # it is only the dragon, and it wants something. Up we go
    K(1.44, neck=1.15, hyaw=74, hpitch=8, pitch=0, y=H(0), eyel=1.0, eyer=1.0), K(1.80, neck=1.25, hyaw=84, hpitch=-8, pitch=-4),
    K(1.98, neck=1.2, hyaw=86, hpitch=-16, pitch=-9, y=H(0), mouth=0), K(2.26, neck=1.28, hyaw=84, hpitch=-10, pitch=-4, y=H(-3), eyel=1.1, eyer=1.1, mouth=0.12),
    K(2.50, neck=1.0, hyaw=78, hpitch=2, pitch=4, yaw=86, y=H(-6), eyel=1, eyer=1, mouth=0.1),
    # flops down on the crown, and it is moving
    K(2.64, y=12.5, pitch=2, neck=0.86, hyaw=66, hpitch=6, yaw=80, eyel=0.4, eyer=0.4, mouth=0.0, tl=0.6),
    K(2.80, y=12.5, pitch=-1, neck=0.78, hyaw=30, hpitch=2, yaw=66, eyel=1.3, eyer=1.3),
    K(3.10, yaw=26, hyaw=-14, neck=0.78, hpitch=6, eyel=1.35, eyer=1.35), K(3.35, yaw=-4, hyaw=-36, neck=0.80, hpitch=10, eyel=1.3, eyer=1.3),
    K(3.62, yaw=-26, hyaw=-44, neck=0.9, hpitch=8, y=12.5, eyel=1.2, eyer=1.2),
    # so high up! it looks one way and the other
    K(3.95, neck=1.22, hyaw=-46, hpitch=10, eyel=1.2, eyer=1.2, mouth=0.25), K(4.30, neck=1.25, hyaw=14, hpitch=4, eyel=1.15, eyer=1.15, mouth=0.25),
    # and it loves it
    K(4.62, neck=1.4, hyaw=-28, hpitch=-12, yaw=-24, mouth=0.5), K(5.70, neck=1.4, hyaw=-22, hpitch=-12, yaw=-24, mouth=0.5),
    K(4.46, happy=0), K(4.461, happy=1), K(5.74, happy=1), K(5.741, happy=0),
    # down they go
    K(5.95, neck=1.0, hyaw=-34, hpitch=2, yaw=-30, eyel=1.35, eyer=1.35, mouth=0.4, tl=0.6), K(6.18, neck=0.80, hyaw=-36, hpitch=6, mouth=0.1, eyel=1.35, eyer=1.35),
    K(6.36, neck=0.80, yaw=-44, hpitch=12, eyel=1.3, eyer=1.3, y=12.5, mouth=0.0), K(6.50, neck=0.92, yaw=-62, hyaw=-50, hpitch=16, y=22, eyel=1.2, eyer=1.2),
    # and off, down the snout, on its own feet
    K(6.68, neck=1.05, yaw=-88, hyaw=-70, hpitch=14, pitch=0, y=H(-3), eyel=1.0, eyer=1.0, tl=1), K(6.95, neck=1.15, yaw=-90, hyaw=-72, hpitch=12, pitch=4, y=H(-3)),
    K(7.24, neck=1.1, hyaw=-64, hpitch=4, pitch=2, y=H(-3)), K(7.62, neck=1.05, hyaw=-52, hpitch=0, pitch=0, y=H(0)),
    # round comes the head: that was the best thing that has ever happened
    K(7.82, yaw=-90), K(8.12, neck=1.18, hyaw=26, hpitch=-16, yaw=-74, pitch=-2, y=H(1)), K(8.95, neck=1.2, hyaw=30, hpitch=-18, yaw=-74, pitch=-2, y=H(1)),
    K(8.24, happy=0), K(8.241, happy=1), K(9.02, happy=1), K(9.021, happy=0), K(8.2, mouth=0), K(8.32, mouth=0.35), K(8.85, mouth=0.3), K(9.0, mouth=0),
]
LIGHT = lambda t: 1 - 2 * V.smooth((t - 3.0) / 0.5)                       # it comes round on the crown, and the light with it


def ride(size=1.0):
    return Clip('turtle', 'dragon_ride-a', T, STAND, STANDR, ks, way=lambda t: (WAY(t)[0] + STAND_OFF, WAY(t)[1]),
                add=adds(legs(size), floor, swaying, wag(4.5, 5.8, 26), wag(7.9, 9.2, 30), blink(1.24, 7.06, 8.02, slow=1.2), paws(size), thanks, look((3.7, 4.2, -5, 0), (4.2, 4.5, 5, 0))),
                story='reach %d. the head lies down in front of it; up the snout, holds on tight, then neck out into the wind; down again, and thank you' % round(245 + STAND_OFF))


V.C['dragon_ride-a'] = ride()
