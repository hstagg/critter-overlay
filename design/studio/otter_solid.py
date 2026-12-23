"""Soft solids drawn as flat, outlined cartoon stills: the otter's and squirrel's own model code, for the
study and the turnarounds, until the cast's shared drawing kit lands.

A critter is a handful of groups (head, body, each leg, the tail). A group is a few soft shapes melted
together, described by how far any point in space is from its skin. Every pixel sends a ray in; where it
meets a group is that group's fill, and where it only just misses is that group's ink. So the outline is as
thick as the house style wants on every side of every form, it stops where one form sinks into another, and
the near form covers the far one, from any direction.

The face is painted on the head's skin in the head's own axes, so it goes round the head as it turns.

Space: x right on the screen, y up, z towards the player; the ground is y = 0. Units are the rig's (the
otter's head is 120 wide). Heading 0 looks at the player, 90 looks to the left of the screen.
"""
import math
import os

for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ.setdefault(_v, '1')

import numpy as np
from PIL import Image

F = np.float32


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=F)


def v3(*a):
    return np.array(a, dtype=F)


def norm(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


def ry(a):
    """Turn about the upright: a body that looks at the player (+z) comes to look left (-x) at 90."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]], dtype=F)


def rx(a):
    """Nod: positive looks up."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[1, 0, 0], [0, c, s], [0, -s, c]], dtype=F)


def rz(a):
    """Tilt in the picture: positive leans the top to the left of the screen."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=F)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def curve(pts, n):
    """n points along a smooth curve through pts."""
    P = np.asarray(pts, F)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for u in np.linspace(0, len(P) - 1, n):
        i = min(int(u), len(P) - 2)
        t = u - i
        a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out, F)


class Body:
    """Critter space -> the world: (forward, up, to its left)."""

    def __init__(self, heading, at=(0, 0, 0)):
        self.R, self.at = ry(heading), np.asarray(at, F)

    def __call__(self, p):
        p = np.asarray(p, F)
        return self.at + np.stack([p[..., 2], p[..., 1], p[..., 0]], -1) @ self.R.T

    def way(self, p):
        return self(p) - self.at


# --- the fast core -----------------------------------------------------------------------------------
def _library():
    """otter_trace.c, built once for this source into the temp folder, or None (numpy then does the work)."""
    import ctypes
    import glob
    import hashlib
    import subprocess
    import tempfile
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'otter_trace.c')
    with open(src, 'rb') as fh:
        tag = hashlib.md5(fh.read()).hexdigest()[:10]
    where = os.path.join(tempfile.gettempdir(), 'critter-trace')
    out = os.path.join(where, tag + ('.dll' if os.name == 'nt' else '.so'))
    if not os.path.exists(out):
        os.makedirs(where, exist_ok=True)
        tmp = out[:-4] + '-%d' % os.getpid()
        try:
            if os.name == 'nt':
                vs = glob.glob(r'C:\Program Files*\Microsoft Visual Studio\*\*\VC\Auxiliary\Build\vcvars64.bat')
                bat = tmp + '.bat'
                with open(bat, 'w') as fh:
                    fh.write('@call "%s" >nul\n@cl /nologo /O2 /fp:fast /arch:AVX2 /LD "%s" /Fo"%s.obj" /Fe"%s.dll"\n' % (vs[-1], src, tmp, tmp))
                subprocess.run(['cmd', '/c', bat], check=True, capture_output=True, cwd=where)
                os.replace(tmp + '.dll', out)
            else:
                subprocess.run(['cc', '-O3', '-ffast-math', '-march=native', '-shared', '-fPIC', src, '-o', tmp + '.so', '-lm'], check=True, capture_output=True)
                os.replace(tmp + '.so', out)
        except (IndexError, OSError, subprocess.CalledProcessError) as e:
            if not os.path.exists(out):
                print('no compiler, drawing slowly:', type(e).__name__)
                return None
    return ctypes.CDLL(out)


LIB = _library()


def _p(a):
    import ctypes
    return a.ctypes.data_as(ctypes.c_void_p)


def _f(x):
    import ctypes
    return ctypes.c_float(float(x))


def pack(shapes):
    kind, at, data, n = [], [], [], 0
    for s in shapes:
        d = s.packed()
        kind.append(1 if isinstance(s, Tube) else 0)
        at.append(n)
        data.append(d)
        n += len(d)
    return np.array(kind, np.int32), np.array(at, np.int32), np.concatenate(data).astype(F)


# --- shapes: each a function of points (n, 3) -> how far they are from the skin -----------------------
class Ell:
    """An ellipsoid: centre, half sizes, and its axes (3x3, columns) in the world."""

    def __init__(self, c, r, R=None):
        self.c, self.r = np.asarray(c, F), np.asarray(r, F)
        self.R = np.eye(3, dtype=F) if R is None else np.asarray(R, F)
        self.ball = (self.c, float(self.r.max()))

    def packed(self):
        return np.concatenate([self.c, self.r, self.R.ravel()])

    def __call__(self, P):
        q = (P - self.c) @ self.R
        a = np.linalg.norm(q / self.r, axis=1)
        b = np.linalg.norm(q / (self.r * self.r), axis=1)
        return a * (a - 1.0) / np.maximum(b, 1e-6)


class Tube:
    """A tapering tube along a line of points, a radius at each; `fluff` scallops its skin like fur."""

    def __init__(self, pts, radii, fluff=0.0, period=15.0, flat=None):
        self.P, self.rad = np.asarray(pts, F), np.asarray(radii, F)
        self.fluff, self.period = fluff, period
        self.flat = flat                                  # (direction, how much): squashed along a direction
        lo, hi = (self.P - self.rad[:, None]).min(0), (self.P + self.rad[:, None]).max(0)
        self.ball = ((lo + hi) / 2, float(np.linalg.norm(hi - lo) / 2 + fluff))
        seg = np.linalg.norm(np.diff(self.P, axis=0), axis=1)
        self.s = np.concatenate([[0], np.cumsum(seg)]).astype(F)

    def packed(self):
        return np.concatenate([[len(self.P), self.fluff, self.period], np.column_stack([self.P, self.rad]).ravel()]).astype(F)

    def near(self, P):
        """The nearest place on the line, for each point: (how far to the skin, arc length, the way out)."""
        if LIB:
            P = np.ascontiguousarray(P, F)
            d, arc, out = np.empty(len(P), F), np.empty(len(P), F), np.empty((len(P), 3), F)
            q = self.packed()
            LIB.near_tube(_p(q), len(P), _p(P), _p(d), _p(arc), _p(out))
            return d, arc, out
        best = np.full(len(P), 1e9, F)
        arc, out = np.zeros(len(P), F), np.zeros_like(P)
        for i in range(len(self.P) - 1):
            a, b = self.P[i], self.P[i + 1]
            ab = b - a
            L2 = float(ab @ ab) + 1e-9
            L = math.sqrt(L2)
            q = P - a
            # a round cone: slide the foot of the perpendicular by the taper
            k = float(self.rad[i] - self.rad[i + 1]) / L
            k = max(-0.95, min(0.95, k))
            t = q @ ab / L2
            h = np.sqrt(np.maximum((q * q).sum(1) - t * t * L2, 0.0))
            t = np.clip(t - h * k / (math.sqrt(1 - k * k) * L), 0.0, 1.0)
            d3 = q - t[:, None] * ab
            r = self.rad[i] + (self.rad[i + 1] - self.rad[i]) * t
            d = np.linalg.norm(d3, axis=1) - r
            m = d < best
            best[m], arc[m], out[m] = d[m], self.s[i] + t[m] * L, d3[m]
        return best, arc, out

    def __call__(self, P):
        if not self.fluff:
            return self.near(P)[0]
        d, s, o = self.near(P)
        o = norm(o)
        # little lobes, stepped round the tail so no ring of them ever lines up
        ph = s / self.period + 0.5 * np.sin(2.0 * np.arctan2(o[:, 1], o[:, 2] + 0.35 * o[:, 0]))
        end = np.maximum(s - self.s[-1] + 1.0, 0)
        ph = ph + end * 0
        return d - self.fluff * (np.abs(np.sin(math.pi * ph)) ** 0.7 - 0.6)


class Group:
    """Shapes melted into one form with one ink line. paint(P, N, view) -> colours for points on it."""

    def __init__(self, name, shapes, paint, k=14.0, ink=1.0, cut=(), normals=False):
        self.normals = normals
        self.name, self.shapes, self.paint, self.k, self.ink = name, shapes, paint, k, ink
        self.cut = cut                                    # shapes scooped out of it (an open mouth)

    def d(self, P):
        if LIB and not self.cut:
            P = np.ascontiguousarray(P, F)
            kind, at, data = pack(self.shapes)
            out = np.empty(len(P), F)
            LIB.group_dist(len(kind), _p(kind), _p(at), _p(data), _f(self.k), len(P), _p(P), _p(out))
            return out
        out = self.shapes[0](P)
        for s in self.shapes[1:]:
            out = smin(out, s(P), self.k)
        for s in self.cut:
            out = np.maximum(out, -s(P))
        return out


# --- drawing ------------------------------------------------------------------------------------------
class Shot:
    def __init__(self, box, px, pitch=8.0, turn=0.0):
        """box: (left, bottom, right, top) in units; px: pixels a unit; pitch: the camera looks down this
        much; turn: the camera walks round the critter (for turnarounds)."""
        self.box, self.px = box, px
        self.w, self.h = int(round((box[2] - box[0]) * px)), int(round((box[3] - box[1]) * px))
        self.V = (rx(-pitch) @ ry(turn)).astype(F)        # world -> camera; rows are right, up, towards us

    def cam(self, P):
        return np.asarray(P, F) @ self.V.T

    def xy(self, P):
        c = self.cam(P)
        return np.stack([(c[..., 0] - self.box[0]) * self.px, (self.box[3] - c[..., 1]) * self.px], -1)


def trace(g, shot, half, steps=48, block=8):
    """Where the group is and where its ink is: window, hit, depth of each, and how near a miss it was.
    One fat ray goes in for each block of pixels and stops where anything in its block could first meet
    the group; the fine rays start there, and a block whose ray meets nothing is empty."""
    ball = [s.ball for s in g.shapes]
    c = np.stack([shot.cam(b[0]) for b in ball])
    r = np.array([b[1] for b in ball]) + 6
    x0, x1 = (c[:, 0] - r).min(), (c[:, 0] + r).max()
    y0, y1 = (c[:, 1] - r).min(), (c[:, 1] + r).max()
    z1, z0 = float((c[:, 2] + r).max()), float((c[:, 2] - r).min())
    i0 = max(0, int((x0 - shot.box[0]) * shot.px)); i1 = min(shot.w, int((x1 - shot.box[0]) * shot.px) + 1)
    j0 = max(0, int((shot.box[3] - y1) * shot.px)); j1 = min(shot.h, int((shot.box[3] - y0) * shot.px) + 1)
    if i1 <= i0 or j1 <= j0:
        return None
    if LIB and not g.cut:
        sh = (j1 - j0, i1 - i0)
        kind, at, data = pack(g.shapes)
        V = np.ascontiguousarray(shot.V, F)
        H_, Z, N_, P = np.empty(sh, np.uint8), np.empty(sh, F), np.empty(sh, F), np.zeros(sh + (3,), F)
        LIB.trace(len(kind), _p(kind), _p(at), _p(data), _f(g.k), _p(V), _f(shot.box[0]), _f(shot.box[3]), _f(shot.px),
                  i0, j0, sh[1], sh[0], _f(z1), _f(z1 - z0), _f(half), block, _p(H_), _p(Z), _p(N_), _p(P))
        return dict(at=(j0, j1, i0, i1), hit=H_.astype(bool), z=Z, near=N_, P=P)
    D, far = -shot.V[2], z1 - z0
    bw, bh = -(-(i1 - i0) // block), -(-(j1 - j0) // block)
    X, Y = np.meshgrid(shot.box[0] + (i0 + (np.arange(bw) + 0.5) * block) / shot.px,
                       shot.box[3] - (j0 + (np.arange(bh) + 0.5) * block) / shot.px)
    n = X.size
    O = np.stack([X.ravel(), Y.ravel(), np.full(n, z1)], 1).astype(F) @ shot.V
    cone = block / shot.px * 0.7072 + half * 2 + 0.3
    t, live, full = np.zeros(n, F), np.arange(n), np.zeros(n, bool)
    for _ in range(40):
        d = g.d(O[live] + t[live, None] * D) + half
        got = d < cone + 0.2
        full[live[got]] = True
        t[live] += np.where(got, 0, np.maximum((d - cone) * 0.95, 0.4))
        live = live[~got & (t[live] < far)]
        if not len(live):
            break
    sh = (j1 - j0, i1 - i0)
    start = np.repeat(np.repeat(t.reshape(bh, bw), block, 0), block, 1)[:sh[0], :sh[1]]
    on = np.repeat(np.repeat(full.reshape(bh, bw), block, 0), block, 1)[:sh[0], :sh[1]]
    jj, ii = np.nonzero(on)
    n = len(jj)
    if not n:
        return None
    O = np.stack([shot.box[0] + (i0 + ii + 0.5) / shot.px, shot.box[3] - (j0 + jj + 0.5) / shot.px, np.full(n, z1)], 1).astype(F) @ shot.V
    t = start[jj, ii].astype(F)
    t0 = t.copy()
    near, at, hit, live = np.full(n, 1e9, F), t.copy(), np.zeros(n, bool), np.arange(n)
    for _ in range(steps):
        d = g.d(O[live] + t[live, None] * D) + half
        m = d < near[live]
        near[live[m]], at[live[m]] = d[m], t[live[m]]
        got = d < 0.1
        hit[live[got]] = True
        t[live] += np.where(got, 0, np.maximum(d * 0.9, 0.12))
        # past its nearest and well clear again: a miss (the forms are smooth, so it does not come back near)
        live = live[~got & (t[live] < far) & (d < near[live] + 14)]
        if not len(live):
            break
    H_, N_ = np.zeros(sh, bool), np.full(sh, 1e9, F)
    Z, P = np.full(sh, -1e9, F), np.zeros(sh + (3,), F)
    H_[jj, ii], N_[jj, ii] = hit, near
    Z[jj, ii] = z1 - np.where(hit, t, at)
    P[jj, ii] = O + t[:, None] * D
    return dict(at=(j0, j1, i0, i1), hit=H_, z=Z, near=N_, P=P)


def draw(groups, shot, ink, width=4.0, after=None, shade=0.0, light=(-0.45, 0.8, 0.4)):
    """The picture (h, w, 4), 0..1 floats, plus depth and which group each pixel shows."""
    H, W = shot.h, shot.w
    col, z = np.zeros((H, W, 3), F), np.full((H, W), -1e9, F)
    who = np.full((H, W), -1, np.int16)
    inks = []
    for gi, g in enumerate(groups):
        half = width * g.ink / 2
        r = trace(g, shot, half)
        if r is None:
            continue
        j0, j1, i0, i1 = r['at']
        win = (slice(j0, j1), slice(i0, i1))
        m = r['hit'] & (r['z'] > z[win])
        if m.any():
            P = r['P'][m]
            N = None
            if shade or g.normals:
                e, k = 0.4, np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], F)
                N = norm(sum(k[i] * g.d(P + e * k[i])[:, None] for i in range(4)))
            c = g.paint(P, N, shot)
            if shade:
                lam = N @ norm(v3(*light))
                c = c * (1 - shade * smooth(-0.12, -0.42, lam))[:, None]
            cw, zw, ww = col[win], z[win], who[win]
            cw[m], zw[m], ww[m] = c, r['z'][m], gi
        inks.append((gi, win, r, half * 2))
    # ink: over anything it is nearer than
    a_ink = np.zeros((H, W), F)
    for gi, win, r, w in inks:
        a = np.clip((w - r['near']) * shot.px + 0.5, 0, 1) * ~r['hit']
        a = a * (r['z'] > z[win] - 0.5)
        a_ink[win] = np.maximum(a_ink[win], a)
    alpha = np.where(who >= 0, 1.0, a_ink)
    out = np.dstack([np.where((who >= 0)[..., None], col * (1 - a_ink[..., None]) + ink * a_ink[..., None], ink), alpha])
    if after:
        out = after(out, z, who, a_ink)
    return out, z, who


def shrink(im, k):
    """Down k times, properly weighted by how solid each pixel is -> an RGBA image."""
    h, w = im.shape[0] // k * k, im.shape[1] // k * k
    a = im[:h, :w, 3:4]
    pre = np.concatenate([im[:h, :w, :3] * a, a], 2).reshape(h // k, k, w // k, k, 4).mean((1, 3))
    c = pre[..., :3] / np.maximum(pre[..., 3:4], 1e-6)
    return Image.fromarray(np.dstack([np.clip(c, 0, 255), pre[..., 3:4] * 255]).round().astype(np.uint8), 'RGBA')


def strokes(im, z, shot, lines):
    """Fine lines standing off the face (whiskers): each (points in space, colour, width, opacity), hidden
    where something solid is nearer."""
    H, W = z.shape
    for P, colour, w, op in lines:
        P = np.asarray(P, F)
        n = max(2, int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() * shot.px * 0.7))
        u = np.linspace(0, len(P) - 1, n)
        Q = np.stack([np.interp(u, np.arange(len(P)), P[:, j]) for j in range(3)], 1)
        r, xy, zz = w * shot.px / 2, shot.xy(Q), shot.cam(Q)[:, 2]
        R = int(r + 2)
        i, j = xy[:, 0].astype(int), xy[:, 1].astype(int)
        ok = (i >= R) & (i < W - R) & (j >= R) & (j < H - R)
        ok[ok] = z[j[ok], i[ok]] <= zz[ok] + 2.0
        if not ok.any():
            continue
        xy = xy[ok]
        x0, y0 = xy.min(0).astype(int) - R
        x1, y1 = xy.max(0).astype(int) + R + 1
        k = (slice(max(0, y0), y1), slice(max(0, x0), x1))
        yy, xx = np.mgrid[k]
        d = np.sqrt(((xx + 0.5)[..., None] - xy[:, 0]) ** 2 + ((yy + 0.5)[..., None] - xy[:, 1]) ** 2).min(-1)
        a = (np.clip(r - d + 0.5, 0, 1) * op)[..., None].astype(F)
        q = im[k]
        al = q[..., 3:4].copy()
        na = a + al * (1 - a)
        q[..., :3] = (colour * a + q[..., :3] * al * (1 - a)) / np.maximum(na, 1e-6)
        q[..., 3:4] = na
    return im


# --- the face, painted on the skin -------------------------------------------------------------------
class Head:
    """The head's place in space and the marks on it. Marks are placed as on the face-on drawing: x to the
    right of the picture, y up, both from the middle of the head; the skin gives the depth."""

    def __init__(self, at, yaw, pitch, roll, shot_turn=0.0):
        self.c = np.asarray(at, F)
        self.R = (rz(roll) @ ry(yaw) @ rx(pitch)).astype(F)     # head -> world
        self.yaw = yaw

    def out(self, p):
        """A point in head space -> the world."""
        return self.c + np.asarray(p, F) @ self.R.T

    def loc(self, P):
        return (P - self.c) @ self.R

    def skin(self, d, x, y, z0=130.0):
        """The skin's place over (x, y) on the face-on drawing, and which way it looks, in head space."""
        p = np.array([[x, y, z0]], F)
        for _ in range(60):
            k = float(d(self.out(p))[0])
            if k < 0.05:
                break
            p[0, 2] -= k * 0.8
            if p[0, 2] < -60:
                break
        e = 0.6
        g = np.array([float(d(self.out(p + e * np.eye(3, dtype=F)[i]))[0] - d(self.out(p - e * np.eye(3, dtype=F)[i]))[0]) for i in range(3)], F)
        return p[0].copy(), norm(g)


def facing(head, shot):
    """How far the head is turned from the camera, in degrees: + when it looks to the left of the picture."""
    f = shot.V @ (head.R @ v3(0, 0, 1))
    return math.degrees(math.atan2(-f[0], f[2]))


class Eye:
    """One eye: a dark oval lying on the skin. As the head turns side-on the near eye slides round towards
    us, as any cartoonist would draw it, so a profile has a whole eye and not a slit."""

    def __init__(self, head, d, x, y, a, b, turn, slide=(28.0, 32.0, 13.0), rx_=60.0):
        side = 1.0 if x > 0 else -1.0
        # + turn looks left, so the eye on the picture's right (x > 0) is the near one
        t = turn * side
        az = math.asin(max(-0.98, min(0.98, abs(x) / rx_)))
        if t > 0:                                           # the near eye: back round the skull, and home by 125
            k = float(smooth(slide[0], 85.0, t) * (1 - smooth(92.0, 128.0, t)))
            az += math.radians(slide[1]) * k
        else:                                               # the far one: towards the nose
            k = float(smooth(15.0, 50.0, -t) * (1 - smooth(75.0, 110.0, -t)))
            az -= math.radians(slide[2]) * k
        self.k = k
        if k > 0:                                           # beyond the front view: go round the skull instead
            p = np.array([[side * math.sin(az) * 130, 0, math.cos(az) * 130]], F)
            dirn = -norm(np.array([side * math.sin(az), 0, math.cos(az)], F))
            p[0, 1] = y
            for _ in range(60):
                q = float(d(head.out(p))[0])
                if q < 0.05:
                    break
                p[0] += dirn * q * 0.8
            e = 0.6
            n = norm(np.array([float(d(head.out(p + e * np.eye(3, dtype=F)[i]))[0] - d(head.out(p - e * np.eye(3, dtype=F)[i]))[0]) for i in range(3)], F))
            self.p, self.n = p[0].copy(), n
        else:
            self.p, self.n = head.skin(d, x, y)
        # flatten the way it looks: less down, less sideways, so it stays a clean oval
        self.n = norm(self.n * v3(1, 0.12, 1))
        self.u = norm(np.cross(v3(0, 1, 0), self.n))         # to the picture's right, face-on
        self.v = np.cross(self.n, self.u)
        self.a, self.b, self.side, self.head = a, b, side, head

    def uv(self, L):
        q = L - self.p
        return q @ self.u, q @ self.v, q @ self.n


def off_line(P, line, radii, shot):
    """How far each point is from a line, as seen on the screen, as a share of the line's radius there: the
    nearest run in depth counts, so a curl passing in front of itself keeps its own stripe."""
    c, L = P @ shot.V.T, shot.cam(line)
    best = np.full(len(P), 1e9, F)
    for i in range(len(L) - 1):
        a, b = L[i], L[i + 1]
        ab = b[:2] - a[:2]
        t = np.clip(((c[:, :2] - a[:2]) @ ab) / (float(ab @ ab) + 1e-6), 0, 1)
        r = radii[i] + (radii[i + 1] - radii[i]) * t
        d = np.linalg.norm(c[:, :2] - a[:2] - t[:, None] * ab, axis=1) / r
        deep = c[:, 2] - (a[2] + (b[2] - a[2]) * t) > r * 1.35     # this run is well behind the skin seen here
        best = np.minimum(best, np.where(deep, 1e9, d))
    return best


# --- running many at once, inside the shared PC's rules ----------------------------------------------
def free_gb():
    import ctypes

    class M(ctypes.Structure):
        _fields_ = [('n', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in 'abcdefg']
    m = M()
    m.n = ctypes.sizeof(M)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.b / 2 ** 30


def run(fn, jobs, most=2):
    """fn over jobs in at most two processes: none under 1.5 GB free (it waits), one under 2.5."""
    import time
    from concurrent.futures import ProcessPoolExecutor
    if os.name == 'nt':
        while free_gb() < 1.5:
            print('waiting for memory', round(free_gb(), 2), flush=True)
            time.sleep(30)
        most = most if free_gb() >= 2.5 else 1
    if most == 1:
        return [fn(j) for j in jobs]
    with ProcessPoolExecutor(most) as ex:
        return list(ex.map(fn, jobs))
