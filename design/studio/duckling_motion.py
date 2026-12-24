"""Moving the duckling and the turtle: clips made of keys, with everything that trails worked out by springs.

A clip starts on one resting pose and ends on one (they may be the same), so any two clips that share a rest join with no
cut. Between them it is keys: K(time, channel=value, ...). Each channel runs through its own keys on a smooth curve that
never overshoots them, flat at every turning point; two equal keys in a row are a hold. A channel with no key at the start
or end takes the rest's value there. On top of the keys a clip may add a function of time (a shiver, a waddle).

What trails is not keyed: the duckling's tuft and the turtle's seedling hang on springs from the head or shell, stepped
finely, so they lag, overshoot and settle by themselves (after()).
"""
import math

import numpy as np

import duckling_model
import turtle_model
from duckling_solids import rx, ry, rz

FPS = 24
TAU = 2 * math.pi


def K(t, **v):
    return (float(t), v)


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def env(t, a, b, up=0.2, down=0.2):
    """0 before a, 1 between, 0 after b, eased in over `up` and out over `down`."""
    return smooth((t - a) / max(up, 1e-6)) * smooth((b - t) / max(down, 1e-6))


def curve(ts, vs, t):
    """A monotone cubic through (ts, vs): no overshoot, flat at peaks and holds, flat at both ends."""
    n = len(ts)
    if t <= ts[0]:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    h = np.diff(ts)
    d = np.diff(vs) / h
    m = np.zeros(n)
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = int(np.searchsorted(ts, t, side='right')) - 1
    u = (t - ts[i]) / h[i]
    return ((1 + 2 * u) * (1 - u) ** 2 * vs[i] + u * (1 - u) ** 2 * h[i] * m[i]
            + u * u * (3 - 2 * u) * vs[i + 1] + u * u * (u - 1) * h[i] * m[i + 1])


class Clip:
    def __init__(self, species, name, T, start, end=None, keys=(), add=None, loop=False, story='', fx=None, path=None, still=0):
        self.species, self.name, self.T, self.loop = species, name, float(T), loop
        self.model = {'duckling': duckling_model, 'turtle': turtle_model}[species]
        self.start = dict(self.model.REST, **start)
        self.end = dict(self.model.REST, **(end if end is not None else start))
        self.add, self.story, self.fx, self.path = add, story, fx, path
        self.still = still                      # a rest: this many drawings, played there and back, nothing trailing
        self.ch = {}
        used = {c for _, v in keys for c in v} | {c for c in self.start if self.start[c] != self.end[c]}
        for c in used:
            ks = sorted((t, float(v[c])) for t, v in keys if c in v)
            if not ks or ks[0][0] > 0:
                ks = [(0.0, self.start[c])] + ks
            if ks[-1][0] < self.T:
                ks = ks + [(self.T, self.end[c])]
            ks = [k for i, k in enumerate(ks) if i + 1 == len(ks) or ks[i + 1][0] - k[0] > 1e-4]     # two keys at once: the later one
            self.ch[c] = (np.array([k[0] for k in ks]), np.array([k[1] for k in ks]))
        self._lag = None

    def raw(self, t):
        if self.loop:
            t = t % self.T
        p = dict(self.start)
        for c, (ts, vs) in self.ch.items():
            p[c] = float(curve(ts, vs, t))
        if self.add:
            self.add(t, p)
        return p

    def n(self):
        return max(1, int(round(self.T * FPS))) + (0 if self.loop else 1)

    def times(self):
        n = self.n()
        return [k * self.T / (n if self.loop else n - 1) for k in range(n)]

    def after(self):
        """The springs, run once over the whole clip."""
        if self._lag is not None:
            return self._lag
        H = 1 / 240
        turns = 3 if self.loop else 1
        k = max(1, int(round(self.T / H)))
        h = self.T / k
        pos = vel = None
        out = np.zeros((k + 1, 2))
        w, z = (23.0, 0.26) if self.species == 'duckling' else (17.0, 0.22)
        for r in range(turns):
            for i in range(k + 1):
                if self.loop and i == k:
                    out[k] = out[0]
                    break
                p = self.raw(i * h)
                a, R = anchor(self.species, p)
                if pos is None:
                    pos, vel = a.copy(), np.zeros(3)
                acc = -w * w * (pos - a) - 2 * z * w * vel
                vel = vel + acc * h
                pos = pos + vel * h
                out[i] = (R.T @ (pos - a))[[0, 2]]
        self._lag = out
        return out

    def pose(self, t):
        if self.still:
            u = 1 - abs((t % self.T) / self.T * 2 - 1)
            return self.raw(round(u * (self.still - 1)) / (self.still - 1) * self.T / 2)
        p = self.raw(t)
        L = self.after()
        x, y = L[min(len(L) - 1, int(round((t % self.T if self.loop else min(t, self.T)) / self.T * (len(L) - 1))))]
        k = 1.0
        if not self.loop:                                            # let go of by the time the next clip takes over
            k = smooth((self.T - t) / 0.12)
        lim = lambda v: 42 * math.tanh(v * k / 42)
        if self.species == 'duckling':
            p['ts'] += lim(x * 3.4)
            p['tf'] += lim(-y * 3.4)
        else:
            p['spr'] = p.get('spr', 0.0) + lim(-x * 4.0)
        return p


def anchor(species, p):
    """The top of what the springs hang from, in space, and its axes."""
    if species == 'duckling':
        R = ry(p['hyaw']) @ rx(p['hpitch']) @ rz(-p['hroll'])
        return np.array([p['x'], p['hu'], p['z']]) + ry(p['yaw']) @ np.array([p['bl'] + p['hl'], 0, p['bf'] + p['hf']]) + R @ np.array([0, 100.0, 0]), R
    c = np.array([p['x'], p['y'], p['z']])
    R = ry(p['yaw']) @ rx(p['pitch']) @ rz(-p['roll'])
    return c + R @ np.array([0, 135.0, 0]), R
