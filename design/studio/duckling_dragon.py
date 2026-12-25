"""The duckling's half of its scene with the dragon (dragon_surf): the dragon is a river, and it surfs from the tail to the head,
where it is tossed off and turns head over heels. The dragon's side is its own (dragon_together.py, godot/dragon_pairs.gd) and is
only read here: where the duckling is and when, and how steep the back under it is, come from its script.

    python design/studio/kit_out.py duckling_clips dragon_surf-a --draw --zoom 1,3
    python design/studio/duckling_with_dragon.py surf          the two together

Its way (path) is the dragon's; its feet are on that point, and every tilt is drawn, the somersault too, so the game should
not turn the picture again."""
import math

import numpy as np

import duckling_model as DM
import duckling_moves as V
from duckling_forms import Build, rx, ry
from duckling_motion import Clip, K, TAU, env, smooth
from duckling_moves import FOLD, P, R, STAND, adds, blink, home, keys, step, wag
from duckling_dragon_way import TABLE, way

GO = way('surf')
SCRIPT = TABLE['surf']
ON, OFF, DOWN = 2.70, 7.00, 8.15                                       # on the tail; tossed off the head; both feet on the floor
T = 10.65
STAND_OFF = 42.0                                                       # further back than the script has it, or the tail comes up through its face


def WAY(t):
    """(along, up, size): the dragon's, but for where it waits."""
    x, y, z = GO(t)
    return x - STAND_OFF * (1 - smooth((t - 2.12) / 0.50)), y, z


class _Flip(Build):
    """Turned head over heels about its middle, the way it faces."""
    how = (0.0, 0.0, np.zeros(3))

    def __init__(self, wall=0.0):
        super().__init__(wall)
        deg, yaw, c = self.how
        F = ry(yaw) @ rx(deg) @ ry(-yaw)
        self.off = self.A @ (c - F @ c)
        self.A = self.A @ F

    def at(self, p):
        return self.A @ np.asarray(p, float) + self.off


def model(pose):
    p = dict(STAND, flip=0.0) | dict(pose)
    if abs(p['flip']) < 1e-6:
        return DM.model(p)
    _Flip.how = (p['flip'], p['yaw'], np.array([p['x'], p['y'] + 12, p['z']]))
    DM.Build = _Flip
    try:
        return DM.model(p)
    finally:
        DM.Build = Build


def slope(t):
    """How steep the wave is under it, in degrees, + up ahead: the dragon's own figure with its jitter taken out."""
    ts = SCRIPT['start'] + np.arange(len(SCRIPT['at'])) / 20
    v = np.array([-q[2] for q in SCRIPT['at']])
    on = (ts >= ON) & (ts <= OFF)
    w = np.exp(-0.5 * ((ts[on] - t) / 0.13) ** 2)
    return float((w * v[on]).sum() / w.sum())


def riding(t, p):
    """The wave tips its feet; the rest of it leans back the other way, a moment late, and its wings do the balancing."""
    k = smooth((t - ON + 0.10) / 0.16) * (1 - smooth((t - OFF - 0.02) / 0.10))
    if k <= 0:
        return
    s, late = slope(t), slope(t - 0.10)
    wob = env(t, ON + 0.02, 3.75, 0.05, 0.6)                          # it nearly comes off, then has it
    r = 15 * math.sin(TAU * 1.7 * (t - ON)) * wob + 4 * math.sin(TAU * 0.8 * t)
    p['wall'] += s * k
    p['roll'] += (0.62 * late + r) * k
    p['hroll'] += (0.85 * late - 0.35 * r) * k
    p['bl'] -= 0.8 * r * k
    for side, w in ((1, 'wl'), (-1, 'wr')):
        p[w + 'r'] += (side * (0.5 * late + 1.5 * r) + 38 * wob * math.sin(TAU * 3.4 * t + (0 if side > 0 else 2.4))) * k


def flying(a, b, hz=6.0):
    return V.flaps(a, b, hz, (1, 122, -8), (0.95, 36, 10), 4.0, 30)


def tossed(t, p):
    """Head over heels, once, quickest while it is tucked."""
    u = min(1.0, max(0.0, (t - OFF - 0.08) / 0.92))
    p['flip'] = 360.0 * (u - math.sin(TAU * u) / TAU * 0.55) if u < 1 else 0.0


def air(t, p):
    """Nothing under it: its feet hang."""
    for a, b, lift in ((2.15, ON, 10.0), (OFF, DOWN, 16.0)):
        k = env(t, a - 0.02, b + 0.01, 0.10, 0.07) if a < t < b else 0.0
        for f, late in (('l', 0.0), ('r', 0.03)):
            p[f + 'u'] = max(p[f + 'u'], lift * k)
            p[f + 'p'] = max(p[f + 'p'], 34 * env(t, a + late, b, 0.10, 0.14))


BOARD = dict(feet=(36, 4))
_h, _a, _b = V.hop(0.30, 0.26, 26, yaw=62, head=42, happy=(0.62, 1.12))
rows = keys(
    # a dragon looks round at it: come on then
    R(0.18, body=(66, -8, 0), h=1.5, head=(52, -18, 0), n=1.0, eyes=1.2),
    [k for k in _h if k[0] < _b + 0.3], K(1.12, happy=1), K(1.121, happy=0),
    # the wave comes down the river to it
    R(1.30, body=(70, -4, 0), h=0.5, head=(60, -14, 0), n=0.8, w=FOLD, sq=1.0, eyes=1.15, tail=(20, 0), feet=(22, 12)),
    R(1.58, body=(66, -13, 0), h=1, head=(56, 12, 0), n=0.9, u=2, w=(0.3, 30, 0), tail=(10, 0), sq=1.02, eyes=1.25, feet=(22, 12)),
    R(1.78, body=(66, -12, 0), h=1, head=(54, 2, 0), n=0.8, u=2, w=(0.3, 30, 0), tail=(12, 0), sq=1.02, eyes=1.25, feet=(22, 12)),
    R(2.04, body=(72, 17, 0), h=-7, head=(68, 4, 0), n=0.3, u=-18, f=8, w=(0.3, 14, -35), tail=(40, 0), sq=0.91, eyes=1.1, feet=(24, 12)),
    # and it is off after it
    R(2.17, 0.0, body=(70, -18, 0), h=4, head=(64, -14, 0), n=1.0, u=8, w=(1, 110, -10), tail=(-6, 0), sq=1.08, eyes=1.2, feet=(20, 4)),
    R(2.42, body=(48, -4, 0), h=2, head=(60, 6, 0), n=0.6, w=(1, 90, 0), tail=(10, 0), sq=1.0, feet=(24, 8)),
    R(2.66, body=(20, 0, 0), h=2, head=(56, 14, 0), n=0.5, w=(1, 96, 0), sq=1.02, **BOARD),
    # on. Whoa. Whoa. Got it.
    R(ON + 0.08, 0.02, body=(16, 4, 0), h=-7, head=(42, 10, 0), n=0.1, u=-16, w=(1, 84, 0), tail=(16, 0), sq=0.90, eyes=1.35, beak=0.45, **BOARD),
    R(ON + 0.28, body=(14, 2, 0), h=-3, head=(42, 2, 0), n=0.5, u=-4, w=(1, 88, 0), sq=1.0, eyes=1.35, beak=0.5, **BOARD),
    R(3.55, body=(14, 2, 0), h=-4, head=(58, 0, 0), n=0.4, u=-6, w=(1, 86, 0), eyes=1.2, beak=0.15, **BOARD),
    R(3.95, body=(16, 3, 0), h=-3, head=(60, -6, 0), n=0.6, u=-3, w=(1, 88, 0), eyes=1.0, beak=0.7, **BOARD),
    # down low, a wing in the water
    R(4.35, 0.03, body=(18, 10, 0), h=-6, head=(62, 6, 0), n=0.1, u=-13, w=(1, 74, 6), wl=(1, 96, 16), wr=(1, 40, -14), tail=(26, 0), sq=0.93, beak=0.35, feet=(42, 6)),
    R(5.05, 0.03, body=(18, 9, 0), h=-5.6, head=(60, 0, 0), n=0.2, u=-12, wl=(1, 104, 16), wr=(1, 36, -14), tail=(26, 0), sq=0.94, beak=0.5, feet=(42, 6)),
    # and up tall on one leg: look at me
    R(5.40, 0.03, body=(6, -6, 0), h=2.5, head=(16, -8, 0), n=0.9, u=2, w=(1, 118, 0), tail=(20, 0), sq=1.05, beak=0.85, feet=(14, 4), ru=0),
    R(5.52, ru=24, rp=10), R(6.15, ru=24, rp=10),
    R(6.18, body=(6, -5, 0), h=2.2, head=(14, -8, 0), n=0.9, u=2, w=(1, 112, 0), tail=(20, 0), sq=1.04, beak=0.75, feet=(14, 4)),
    # the head dips under it: here it comes
    R(6.42, 0.02, body=(30, 6, 0), h=-3, head=(62, 6, 0), n=0.4, u=-6, w=(1, 80, 0), tail=(18, 0), sq=0.98, eyes=1.3, beak=0.1, ru=0, rp=0, feet=(32, 6)),
    R(6.64, body=(46, 4, 0), h=0, head=(58, -2, 0), n=0.6, u=0, w=(1, 84, 0), tail=(16, 0), sq=1.0, eyes=1.3, beak=0.0, feet=(30, 10)),
    R(6.86, body=(56, 8, 0), h=-6, head=(56, 2, 0), n=0.3, u=-13, w=(0.8, 50, -30), tail=(30, 0), sq=0.92, eyes=1.35, feet=(28, 10)),
    R(OFF + 0.09, 0.0, body=(62, -12, 0), h=3, head=(52, -10, 0), n=0.9, u=6, w=(1, 126, -4), tail=(-4, 0), sq=1.06, eyes=1.35, beak=0.5, feet=(20, 6)),
    # tucked right up, over it goes
    R(OFF + 0.30, 0.0, body=(88, 20, 0), h=-6, head=(38, 8, 0), n=0.0, u=-26, f=16, w=(0.15, 12, 10), tail=(44, 0), sq=0.90, eyes=0.0, beak=0.0, feet=(20, 26)),
    R(OFF + 0.70, 0.0, body=(88, 18, 0), h=-6, head=(38, 6, 0), n=0.0, u=-26, f=10, w=(0.25, 16, 10), tail=(44, 0), sq=0.90, eyes=0.0, feet=(20, 26)),
    # opens out to land
    R(OFF + 0.92, 0.0, body=(58, -10, 0), h=2, head=(42, 6, 0), n=0.7, u=2, f=0, w=(1, 116, -6), tail=(0, 0), sq=1.04, eyes=1.25, feet=(28, 14)),
    R(DOWN, 0.0, body=(50, 0, 0), h=0, head=(42, 10, 0), n=0.4, w=(1, 92, 0), tail=(10, 0), sq=1.0, eyes=1.1, feet=(30, 12)),
    R(DOWN + 0.08, 0.02, body=(48, 12, 0), h=-9, head=(42, 14, 0), n=0.0, u=-26, w=(0.9, 58, 0), tail=(-10, 0), sq=0.86, eyes=0.0, feet=(30, 12)),
    R(DOWN + 0.26, 0.02, body=(44, -6, 0), h=2, head=(36, -6, 0), n=0.6, u=2, w=(0.8, 70, 0), tail=(20, 0), sq=1.05, eyes=1.1, feet=(30, 12)),
    # ta-da
    R(DOWN + 0.44, 0.02, body=(12, -8, 0), h=2.6, head=(8, -12, 0), n=1.0, w=(1, 132, 0), tail=(24, 0), sq=1.05, beak=0.9, feet=(28, 12), twist=False),
    R(9.22, 0.02, body=(12, -7, 0), h=2.2, head=(6, -10, 0), n=1.0, w=(1, 126, 0), tail=(24, 0), sq=1.04, beak=0.7, feet=(28, 12)),
    # and round to the dragon: again?
    R(9.55, 0.03, body=(24, -2, 0), h=0.5, head=(-46, -14, 6), n=0.8, w=(0.12, 10, 0), tail=(20, 0), sq=1.0, beak=0.0, eyes=1.1, feet=(24, 12)),
    R(10.15, 0.03, body=(26, -3, 0), h=0.5, head=(-46, -15, 9), n=0.8, w=FOLD, tail=(20, 0), sq=1.0, eyes=1.1, feet=(24, 12)),
    R(10.40, body=(60, 0, 0), h=0, head=(20, -4, 0), n=0.5, w=FOLD, eyes=1.0),
    step(6.46, 'l', 7), step(6.60, 'r', 7), step(6.74, 'l', 6), step(DOWN + 0.34, 'l', 6), step(DOWN + 0.40, 'r', 6), step(9.36, 'l', 5), step(9.48, 'r', 5), step(10.28, 'l', 5), step(10.40, 'r', 5),
    K(3.80, happy=0), K(3.801, happy=1), K(4.30, happy=1), K(4.301, happy=0), K(5.34, happy=0), K(5.341, happy=1), K(6.24, happy=1), K(6.241, happy=0),
    K(DOWN + 0.40, happy=0), K(DOWN + 0.401, happy=1), K(9.40, happy=1), K(9.401, happy=0))


def pumping(t, p):
    """Its wings go twice as it stands there being looked at."""
    k = env(t, DOWN + 0.50, 9.2, 0.1, 0.2)
    for w in ('wlr', 'wrr'):
        p[w] -= 26 * (0.5 - 0.5 * math.cos(TAU * 2.9 * (t - DOWN - 0.50))) * k
    k = env(t, 5.45, 6.2, 0.1, 0.15)
    p['roll'] += 5 * math.sin(TAU * 1.6 * (t - 5.45)) * k


def wiggle(t, p):
    k = env(t, 1.90, 2.12, 0.05, 0.05)
    s = math.sin(TAU * 6.5 * (t - 1.90)) * k
    p['tw'] += 26 * s
    p['yaw'] += 5 * s
    p['bl'] -= 4 * s


class _Planted(Clip):
    """Carried along by the dragon, but a foot that is down, on the floor or on its back, still stays put till it steps."""
    def stand(self, p, t):
        way_, self.way = self.way, None
        try:
            return super().stand(p, t)
        finally:
            self.way = way_


START = dict(STAND, flip=0.0)
V.C['dragon_surf-a'] = _Planted('duckling', 'dragon_surf-a', T, START, START, rows, way=lambda t: (WAY(t)[0] + STAND_OFF, WAY(t)[1]),
          add=adds(wiggle, flying(2.14, 2.74), riding, pumping, wag(9.45, 10.5, 24), blink(1.40, 5.25, 6.32, 9.98), flying(OFF - 0.02, OFF + 0.22, 7.0), flying(OFF + 0.86, DOWN + 0.05, 7.0), air, tossed),
          story='reach %d. hops on at the tail, nearly comes off, has it; one wing in the water; up on one leg; and head over heels off the end. Ta-da' % round(229 + STAND_OFF))
