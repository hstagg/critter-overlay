"""Building the duckling and the turtle on the shared kit (kit.py).

Their poses were written facing the LEFT of the page (yaw + turns to the left, their own left is on the right of the page as
they face us); the cast is drawn facing right. So a critter is modelled as its poses say and everything is put in a mirror
here, as it is handed to the kit: places, directions and turns. Both critters are the same on both sides, so nothing shows.
"""
import math

import numpy as np

import kit as K

M = np.diag([-1.0, 1.0, 1.0])


def rx(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])


def rz(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def shut(eye):
    """How far down the lids are for an eye this open: open, narrowed or shut, with hardly a frame between (a half-shut eye looks unwell)."""
    v = max(0.0, 1 - eye)
    return v if v <= 0.24 else 0.24 + (v - 0.24) * 3.6 if v <= 0.42 else 0.888 + (v - 0.42) * 0.112 / 0.58


def ramp(x, a, b):
    return float(K.ease((x - a) / (b - a)))


def turned(d):
    return (d + 180) % 360 - 180


class Build:
    """A kit.Scene, filled through the mirror. wall: how far the floor has turned into a wall (90: straight up one)."""

    def __init__(self, wall=0.0):
        self.s = K.Scene()
        self.A = M @ rz(-wall) if wall else M

    def at(self, p):
        return self.A @ np.asarray(p, float)

    def turn(self, R):
        return self.A @ R @ M

    def group(self, name, k=6.0, **o):
        if 'root' in o:
            o['root'] = self.at(o['root'])
        self.s.group(name, k=k, **o)

    @staticmethod
    def _cut(cut):
        return [((-c[0][0], c[0][1], c[0][2]), *c[1:]) for c in cut]

    def egg(self, g, c, r, R=np.eye(3), part=None, rest=None, cut=()):
        r = np.broadcast_to(np.asarray(r, float), 3)
        self.s.egg(g, self.at(c), r, self.turn(R), rest=(rest if rest is not None else (0, 0, 0), r), part=part, cut=self._cut(cut))

    def hollow(self, groups, c, r, R=np.eye(3), part='inside', cut=()):
        self.s.hollow(groups, self.at(c), r, self.turn(R), part=part, cut=self._cut(cut))

    def chain(self, g, pts, radii, part=None, flat=1.0, near=(0, 0, 1), rest=0.0):
        """Tapering limbs through the points. Markings read `rest` + the length along it as rest y."""
        near = self.A @ np.asarray(near, float)
        P = [self.at(p) for p in pts]
        for a, b, ra, rb in zip(P[:-1], P[1:], radii[:-1], radii[1:]):
            L = float(np.linalg.norm(b - a))
            if L > 0.05:
                self.s.limb(g, a, b, ra, rb, flat=flat, near=near, part=part, rest=((0, rest, 0), L))
            rest += L

    def curve(self, g, pts, radii, n=3, **o):
        """A smooth chain: n pieces between each two points."""
        q = K.curve(np.column_stack([np.asarray(pts, float), radii]), n)
        self.chain(g, q[:, :3], q[:, 3], **o)

    def mark(self, pts, width, colour=None, alpha=1.0):
        self.s.marks.append(([self.at(p) for p in pts], width, colour, alpha))

    def puffs(self, puffs, part='puff'):
        """Breath and dust: [(x, y, z, r)], each drawn where the pose says."""
        if puffs:
            self.group(part, k=5 if part == 'puff' else 1)
            for x, y, z, r, *tail in puffs:
                if tail:                                               # a drop on its way, its tail behind it: (x, y) of the tail's end from its middle
                    self.chain(part, [(x, y, z), (x + tail[0], y + tail[1], z)], [max(r, 0.8), max(r * 0.3, 0.5)], part=part)
                else:
                    self.egg(part, (x, y, z), max(r, 0.8), part=part)

    def stars(self, over, wide, size, phase):
        """Three stars going round over a head that has had enough, bigger as they come by in front."""
        for i in range(3 if size > 0.05 else 0):
            a = math.radians(phase + 120 * i)
            at, r = np.asarray(over, float) + [wide * math.sin(a), -9 * math.cos(a), 0.4 * wide * math.cos(a)], (13 + 2.5 * math.cos(a)) * size
            self.group('star%d' % i, k=1.5)
            for j in range(5):
                q = math.radians(72 * j + 14 * math.sin(a))
                self.chain('star%d' % i, [at, at + r * np.array([math.sin(q), math.cos(q), 0])], [r * 0.5, r * 0.16], part='star', flat=0.6, near=np.array([0, 0, 1.0]))


def pose_puffs(at, t, body):
    """Little clouds blown out to both sides: at = [(time, how high, how wide)]."""
    out = []
    for t0, y, wide in at:
        a = (t - t0) / 0.45
        if 0 < a < 1:
            k = 1 - (1 - a) ** 2
            r = 9 * math.sin(math.pi * min(1, a * 0.85 + 0.12))
            for sx in (-1, 1):                                               # three lobes that keep together as they grow and go: two of them, drifting apart, were a bone
                out += [(body[0] + sx * (wide + 34 * k + dx * r), y + 5 * k + dy * r, body[1] + 70.0, max(0.8, q * r)) for dx, dy, q in ((0, 0, 1.0), (0.95, 0.35, 0.72), (0.15, 0.80, 0.70))]
    return tuple(out)
