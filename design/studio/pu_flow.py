"""A change of pose that flows: nothing for a while, everything at once and nothing again is what makes one look sudden.

    flow(pose, T, k)     the same move on an evener clock. How far its body, head and paws go in each moment is added up, and the time between is
                         shared out so that it sets off softly, goes at about one speed and settles softly. k: 0 as it was, 1 wholly even; between
                         the two its own quick and slow parts are still there, only gentler. Only the clock changes: a paw that is down stays down.
                         Not for a clip that travels (its path would have to go with it).
Its body's size is another matter: transition.steady.
"""
import numpy as np

import kit as K

PARTS = (('head', 1.4), ('hip', 1.2), ('chest', 1.0), ('fl', 0.5), ('fr', 0.5), ('bl', 0.5), ('br', 0.5))     # what the eye follows, by how much
TURNS = (('yaw', 0.9), ('hyaw', 0.7), ('hpitch', 0.6), ('hroll', 0.6), ('hip_p', 0.4), ('chest_p', 0.4), ('mouth', 130.0))      # a degree of these, in units; a yawn is as much to look at as a step


def went(pose, T, fps=60):
    """(times, how far it has gone by each)"""
    n = round(T * fps)
    ts, far, was = np.linspace(0, T, n + 1), [0.0], None
    for t in ts:
        p = pose(float(t))
        B = K.rot(p['yaw'])
        now = np.concatenate([w * (B @ np.array(p[q], float)) for q, w in PARTS] + [[w * p[q] for q, w in TURNS]])
        if was is not None:
            far.append(far[-1] + float(np.linalg.norm(now - was)))
        was = now
    return ts, np.array(far)


def flow(pose, T, k=0.6, up=0.30, down=0.42):
    """up, down: the shares of the time it takes to get going and to settle."""
    table = []

    def f(t):
        if not table:
            ts, far = went(pose, T)
            far = far / far[-1] + np.linspace(0, 1e-3, len(ts))          # always a little on, so that it can be read backwards
            far /= far[-1]
            u = ts / T
            v = K.ease(u / up) * K.ease((1 - u) / down)
            even = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)])
            table.extend((ts, np.interp((1 - k) * far + k * even / even[-1], far, ts)))
        return pose(0.0 if t <= 0 else T if t >= T else float(np.interp(t, *table)))
    return f

