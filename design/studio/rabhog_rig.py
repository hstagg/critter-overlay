"""What the rabbit and the hedgehog share: axes, faces that wrap a head, legs that reach a foot, keys and springs.

A critter's own axes are (f, u, r): forward, up, its right. World axes are the renderer's (rabhog_draw.py).
"""
import math

import numpy as np

import rabhog_draw as D
from rabhog_draw import rgb, put, stroke

EYE, BLUSH, NOSE = '#2B2330', '#F59C9C', '#3B2A2C'
EYE_C, WHITE = rgb(EYE), rgb('#FFFFFF')


def cd(a):
    return math.cos(math.radians(a))


def sd(a):
    return math.sin(math.radians(a))


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t


def turn(yaw=0.0, pitch=0.0, roll=0.0):
    """Axes turned from the parent's: yaw to its left, pitch nose up, roll its top to its right. Columns f, u, r."""
    cy, sy, cp, sp, cr, sr = cd(yaw), sd(yaw), cd(pitch), sd(pitch), cd(roll), sd(roll)
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    P = np.array([[cp, -sp, 0], [sp, cp, 0], [0, 0, 1]])
    R = np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]])
    return Y @ P @ R


def heading(h):
    """The critter's axes in the world: 0 faces us, 90 left, 180 away, 270 right."""
    c, s = cd(h), sd(h)
    return np.array([[-s, 0, -c], [0, 1, 0], [c, 0, -s]])


def knee(hip, foot, l1, l2, pole):
    """The middle joint of a leg from hip to foot, bent towards pole; the foot is pulled in if it is out of reach."""
    hip, foot, pole = (np.asarray(v, float) for v in (hip, foot, pole))
    v = foot - hip
    d = np.linalg.norm(v)
    if d > l1 + l2 - 0.5:
        foot = hip + v / d * (l1 + l2 - 0.5)
        v, d = foot - hip, l1 + l2 - 0.5
    d = max(d, abs(l1 - l2) + 0.5, 1e-3)
    v = v / d
    p = pole - (pole @ v) * v
    p /= max(np.linalg.norm(p), 1e-6)
    ca = min(1.0, max(-1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
    return hip + v * l1 * ca + p * l1 * math.sqrt(1 - ca * ca), foot


class Face:
    """Things painted on a head's front. Each sits at a longitude on the head and is laid on the plane that touches it
    there, so it narrows and goes round the edge as the head turns."""

    def __init__(self, centre, axes, radii):
        self.c, self.ax, self.rad = np.asarray(centre, float), np.asarray(axes, float), np.asarray(radii, float)
        self.N = None

    def plane(self, P, lon, lat):
        """(across, up, in front) of the point of the head at longitude lon (+ its right) and latitude lat, degrees."""
        d = np.array([cd(lat) * cd(lon), sd(lat), cd(lat) * sd(lon)])
        at = self.c + self.ax @ (self.rad * d)
        n = d / self.rad
        n /= np.linalg.norm(n)
        nw = self.ax @ n
        up = self.ax[:, 1] - (self.ax[:, 1] @ nw) * nw
        up /= np.linalg.norm(up)
        ac = np.cross(nw, up)
        q = (P - at.astype(np.float32))
        c = q @ nw.astype(np.float32)
        if self.N is not None:                   # only where the skin faces the way this thing does
            c = np.where(self.N @ nw.astype(np.float32) > 0.35, c, 99.0)
        return q @ ac.astype(np.float32), q @ up.astype(np.float32), c


def eye(P, col, sh, face, lon, lat, rx, ry, open_=1.0, happy=0.0, squeeze=0.0, look=(0, 0), ink='#6B4A3A', side=1, iris=None,
        lid=None, scale=1.0):
    """One eye. open_ 1 to 0 brings the lid down to a sleeping curve; happy 0 to 1 brings the cheek up to a smiling
    one; squeeze shuts it tight (> <). look moves the shine and the eye a little, in units (across, up)."""
    a, b, c = face.plane(P, lon, lat)
    a = a - look[0]
    b = b - look[1]
    rx, ry = rx * scale, ry * scale
    front = np.abs(c) < 10
    ink_c = rgb(ink)
    if squeeze > 0.5:
        s = side
        m = stroke(a, b, [(s * rx * 0.9, ry * 0.55), (-s * rx * 0.75, 0), (s * rx * 0.9, -ry * 0.55)], 4.4) & front
        put(col, sh, m, EYE_C, shade=EYE_C)
        return
    e = (a / rx) ** 2 + (b / ry) ** 2 < 1
    xx = np.clip(a / rx, -1.15, 1.15)
    top = ry * (2 * open_ - 1) - (0.42 * ry * (1 - xx * xx)) * (1 - open_) * (1 if open_ < 1 else 0)
    if open_ < 0.999:                                    # the lid: it ends as a curve sagging below the middle
        top = lerp(-0.05, 1.0, open_) * ry * np.sqrt(np.clip(1 - np.minimum(xx * xx, 1), 0, 1)) * (1 if open_ > 0.5 else open_ * 2) \
            - (1 - open_) * 0.42 * ry * (1 - xx * xx) + (1 - open_) * 0.1 * ry
    low = np.full_like(a, -9e9)
    if happy > 0.001:
        low = lerp(-1.0, 0.18, happy) * ry + happy * 0.5 * ry * (1 - xx * xx) - (1 - happy) * 0.3 * ry * (1 - xx * xx)
    m = e & front & (b < top) & (b > low)
    shut = open_ < 0.12 or happy > 0.88
    if not shut:
        put(col, sh, m, EYE_C, shade=EYE_C)
        if iris is not None:
            mi = m & ((a / (rx * 0.72)) ** 2 + ((b + ry * 0.3) / (ry * 0.5)) ** 2 < 1)
            put(col, sh, mi, iris, shade=iris)
        k = scale
        for cx, cy, r in ((rx * 0.38, ry * 0.42, rx * 0.40), (-rx * 0.38, -ry * 0.38, rx * 0.19)):
            mm = m & ((a - cx) ** 2 + (b - cy) ** 2 < r * r)
            put(col, sh, mm, WHITE, shade=WHITE)
    w = 4.2
    if open_ < 0.97:
        m = (np.abs(b - top) < w / 2) & (np.abs(a) < rx * 1.05) & front
        put(col, sh, m, EYE_C if open_ < 0.3 else ink_c, shade=EYE_C if open_ < 0.3 else ink_c)
    if happy > 0.05:
        m = (np.abs(b - low) < w / 2) & (np.abs(a) < rx * 1.05) & front & (happy > 0.4)
        put(col, sh, m, EYE_C if happy > 0.7 else ink_c, shade=EYE_C if happy > 0.7 else ink_c)


def blush(P, col, sh, face, lon, lat, rx=13, ry=7, k=0.5):
    a, b, c = face.plane(P, lon, lat)
    d = (a / rx) ** 2 + (b / ry) ** 2
    m = (d < 1) & (np.abs(c) < 24)
    put(col, sh, m, BLUSH, k, shade='#E08A88')


def mark(P, col, sh, face, lon, lat, pts, width, colour):
    a, b, c = face.plane(P, lon, lat)
    put(col, sh, stroke(a, b, pts, width) & (np.abs(c) < 8), colour, shade=colour)


def shape(P, col, sh, face, lon, lat, inside, colour, shade=None):
    a, b, c = face.plane(P, lon, lat)
    put(col, sh, inside(a, b) & (np.abs(c) < 24), colour, shade=shade)


# --- poses, keys and springs -----------------------------------------------------------------------
def mix(a, b, t):
    """Between two poses: every number in them, numbers in lists too. Words come from whichever is nearer."""
    if isinstance(a, dict):
        return {k: mix(a[k], b.get(k, a[k]), t) if k in a else b[k] for k in {**b, **a}}
    if isinstance(a, (list, tuple)):
        return [mix(x, y, t) for x, y in zip(a, b)]
    if isinstance(a, np.ndarray):
        return a + (np.asarray(b) - a) * t
    if isinstance(a, str) or isinstance(a, bool) or a is None or b is None:
        return a if t < 0.5 else b
    return a + (b - a) * t


def flat(p, pre=''):
    out = {}
    for k, v in p.items():
        if isinstance(v, dict):
            out.update(flat(v, pre + k + '.'))
        elif isinstance(v, (list, tuple)):
            for i, x in enumerate(v):
                out[f'{pre}{k}.{i}'] = x
        else:
            out[pre + k] = v
    return out


def keys(t, ks):
    """Eased through [(time, value)]: each stretch leaves and arrives with no jerk, passing keys keep their speed."""
    if t <= ks[0][0]:
        return ks[0][1]
    if t >= ks[-1][0]:
        return ks[-1][1]
    i = next(j for j in range(1, len(ks)) if t <= ks[j][0])
    (t0, a), (t1, b) = ks[i - 1], ks[i]
    h = t1 - t0

    def slope(j):
        if j <= 0 or j >= len(ks) - 1:
            return 0.0
        (ta, va), (tb, vb), (tc, vc) = ks[j - 1], ks[j], ks[j + 1]
        l, r = (vb - va) / (tb - ta), (vc - vb) / (tc - tb)
        return 0.0 if l * r <= 0 else 2 * l * r / (l + r)       # no overshoot: a key is as far as it goes
    m0, m1, x = slope(i - 1), slope(i), (t - t0) / h
    return (a * (1 + 2 * x) * (1 - x) ** 2 + m0 * h * x * (1 - x) ** 2 + b * x * x * (3 - 2 * x) + m1 * h * x * x * (x - 1))


def poses(t, ks):
    """keys() over whole poses."""
    F = [(q, p) for q, p in ks]
    if t <= F[0][0]:
        return F[0][1]
    if t >= F[-1][0]:
        return F[-1][1]

    def walk(vals):
        a = vals[0]
        if isinstance(a, dict):
            return {k: walk([v[k] for v in vals]) for k in a}
        if isinstance(a, (list, tuple, np.ndarray)):
            return [walk([v[i] for v in vals]) for i in range(len(a))]
        if isinstance(a, (str, bool)) or a is None:
            j = max(i for i in range(len(F)) if F[i][0] <= t)
            return vals[j]
        return keys(t, [(F[i][0], float(vals[i])) for i in range(len(F))])
    return walk([p for _, p in F])


def follow(xs, dt, freq=3.0, damp=0.45, loop=False):
    """A value dragged behind xs on a spring: what ears, tails and cheeks do. Loops go round until they repeat."""
    w = 2 * math.pi * freq
    xs = np.asarray(xs, float)
    n, x, v = len(xs), xs[0].copy() if xs.ndim > 1 else float(xs[0]), 0.0 * xs[0]
    out = np.zeros_like(xs)
    sub = max(1, int(math.ceil(dt * freq * 12)))
    h = dt / sub
    for rnd in range(6 if loop else 1):
        for i in range(n):
            q0, q1 = xs[i - 1] if (i or loop) else xs[0], xs[i]
            for s in range(sub):
                tgt = q0 + (q1 - q0) * (s + 1) / sub
                v = v + (w * w * (tgt - x) - 2 * damp * w * v) * h
                x = x + v * h
            out[i] = x
    return out
