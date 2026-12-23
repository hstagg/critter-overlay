"""Timelines for the panda and the unicorn: keys to a pose at any moment, and the soft parts that follow behind.

A clip is a dict: T seconds, fps, loop, pose(t) -> a model's pose. keyed() makes pose(t) from a list of (seconds, changes):
each number runs through its own keys on a curve that never overshoots and rests where two keys agree, so a held paw is
held exactly, and what is not mentioned does not move."""
import math

import numpy as np


def _flat(v):
    return np.atleast_1d(np.asarray(v, dtype=float))


def tracks(start, keys):
    """name -> (times, values). A key gives only what changes; the value before a name's first key is start's."""
    out = {}
    for t, ch in keys:
        for k, v in ch.items():
            if k not in out:
                out[k] = ([0.0], [_flat(start[k])]) if t > 0 else ([], [])
            ts, vs = out[k]
            if ts and abs(ts[-1] - t) < 1e-6:
                vs[-1] = _flat(v)
            else:
                ts.append(t), vs.append(_flat(v))
    return {k: (np.array(ts), np.stack(vs)) for k, (ts, vs) in out.items()}


def at(track, t):
    ts, vs = track
    n = len(ts)
    if n == 1 or t <= ts[0]:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    i = int(np.searchsorted(ts, t, side='right')) - 1
    h = np.diff(ts)
    d = np.diff(vs, axis=0) / h[:, None]

    def slope(j):
        if j == 0 or j == n - 1:
            return np.zeros(vs.shape[1])                    # it starts and ends still
        a, b = d[j - 1], d[j]
        w1, w2 = 2 * h[j] + h[j - 1], h[j] + 2 * h[j - 1]
        with np.errstate(divide='ignore', invalid='ignore'):
            m = (w1 + w2) / (w1 / a + w2 / b)
        return np.where(a * b > 0, np.nan_to_num(m), 0.0)
    u = (t - ts[i]) / h[i]
    m0, m1 = slope(i) * h[i], slope(i + 1) * h[i]
    return ((2 * u ** 3 - 3 * u ** 2 + 1) * vs[i] + (u ** 3 - 2 * u ** 2 + u) * m0
            + (-2 * u ** 3 + 3 * u ** 2) * vs[i + 1] + (u ** 3 - u ** 2) * m1)


def keyed(start, keys):
    tr = tracks(start, keys)

    def pose(t):
        p = dict(start)
        for k, q in tr.items():
            v = at(q, t)
            p[k] = float(v[0]) if np.ndim(start[k]) == 0 else tuple(float(x) for x in v)
        return p
    return pose


def times(c):
    n = max(2, round(c['T'] * c['fps']) + (0 if c['loop'] else 1))
    return [k * c['T'] / (n if c['loop'] else n - 1) for k in range(n)]


def spring(drive, T, loop, hz, damp, dt=1 / 240):
    """What a soft part does, hung from something that moves by drive(t) (any number of values): how far it trails, as a
    function of time. A loop is run round until it repeats; a one-shot is eased back to rest for its last frame."""
    n = max(2, int(round(T / dt)))
    dt = T / n
    x = np.stack([_flat(drive(k * dt)) for k in range(n + (0 if loop else 1))])
    w = 2 * math.pi * hz
    y, v = x[0].copy(), np.zeros(x.shape[1])
    laps = 5 if loop else 1
    for lap in range(laps):
        out = []
        for k in range(len(x)):
            out.append(y - x[k])
            v += (w * w * (x[k] - y) - 2 * damp * w * v) * dt
            y = y + v * dt
    out = np.stack(out)
    if not loop:
        t = np.arange(len(out)) * dt
        out *= np.clip((T - t) / min(0.3, T * 0.4), 0, 1)[:, None] ** 0.8

    def f(t):
        q = (t / dt) % len(out) if loop else min(t / dt, len(out) - 1)
        i = int(q)
        j = (i + 1) % len(out) if loop else min(i + 1, len(out) - 1)
        return out[i] + (out[j] - out[i]) * (q - i)
    return f
