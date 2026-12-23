"""Solids to outlined pictures: the interim renderer the rabbit and the hedgehog are drawn with until the shared kit
lands (docs/release-3.7-plan.md, section 5). A critter's model file knows nothing of pixels: it makes Groups of forms
in space and hands them here.

Space: x right, y up, z towards us, in the parts' units (the old rabbit's head is 156 wide). The ground is y = 0.
Heading: 0 faces us, 90 faces left (as the old art), 180 faces away, 270 right.

A Group is one soft shape: ellipsoids that melt into each other by `k`. Groups are put together by depth. An ink line
is drawn where one meets another; a soft group's line fades where it only just stands out, so a haunch is a part-line
on the flank and not a sticker.
"""
import ctypes
import hashlib
import math
import os
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

OL = (0x6B, 0x4A, 0x3A)
LIGHT = np.array([-0.42, 0.74, 0.52], dtype=np.float32)
LIGHT /= np.linalg.norm(LIGHT)
PITCH = 9.0                      # degrees the camera looks down


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)


def rx(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def frame_of(d, up):
    """Axes with the first along d and the second as near `up` as it can be: a (3, 3) with them as columns."""
    d = np.asarray(d, float)
    d = d / max(np.linalg.norm(d), 1e-9)
    up = np.asarray(up, float)
    u = up - (up @ d) * d
    if np.linalg.norm(u) < 1e-5:
        u = np.array([1.0, 0, 0]) - d[0] * d
    u /= np.linalg.norm(u)
    return np.stack([d, u, np.cross(d, u)], 1)


class Group:
    """forms: [(centre, axes (columns), radii)]. paint(p, n, who, col, sh, lam) recolours: the points
    and normals in space, which form each is on, and their colour, shade and light to change in place."""

    def __init__(self, name, colour, k=6.0, shade=None, ink=1.0, paint=None, cls=None, soft=False):
        self.name, self.colour, self.k, self.ink, self.paint = name, colour, k, ink, paint
        self.shade = shade
        self.cls = cls or name       # groups of one class have no line between them
        self.c, self.r, self.ax, self.e = [], [], [], []
        self.blades = []             # spikes, 18 numbers each: root, tip, half width, bend, body, tip and edge colour, edge width
        self.bias = 0.0
        self.soft = soft             # between two soft ones the line fades out where they only just part

    def add(self, c, r, ax=None, e=(0.0, 0.0)):
        self.c.append(np.asarray(c, float))
        self.r.append(np.broadcast_to(np.asarray(r, float), (3,)).copy())
        self.ax.append(np.eye(3) if ax is None else np.asarray(ax, float))
        self.e.append(e)
        return self

    def limb(self, a, b, ra, rb, up=(0, 0, 1), wide=(1.0, 1.0)):
        # A tapering round-ended limb from a to b; its section squashed along `up` and across it by `wide`.
        a, b = np.asarray(a, float), np.asarray(b, float)
        L = float(np.linalg.norm(b - a))
        if L < abs(ra - rb) + 0.05:              # one end swallows the other
            r = max(ra, rb)
            return self.add((a + b) / 2, (r, r * wide[0], r * wide[1]), frame_of(b - a if L > 1e-6 else (0, 1, 0), up))
        return self.add((a + b) / 2, (L / 2, ra, rb), frame_of(b - a, up), wide)


def view(pitch=PITCH):
    """World to camera: rows."""
    p = math.radians(pitch)
    return np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])


def _build():
    """The compiled helper (rabhog_fast.c), made on first use with the native layer's compiler."""
    src = os.path.join(HERE, 'rabhog_fast.c')
    tag = hashlib.md5(open(src, 'rb').read()).hexdigest()[:10]
    out = os.path.join(HERE, 'out', 'rabhog', 'frames')
    dll = os.path.join(out, f'fast-{tag}.dll')
    if not os.path.exists(dll):
        os.makedirs(out, exist_ok=True)
        root = r'C:\Program Files (x86)\Microsoft Visual Studio\2022'
        bat = [os.path.join(root, e, r'VC\Auxiliary\Build\vcvars64.bat') for e in ('BuildTools', 'Community', 'Professional')]
        bat = next(b for b in bat if os.path.exists(b))
        cmd = f'call "{bat}" >nul && cl /nologo /O2 /fp:fast /arch:AVX2 /LD "{src}" /Fe:"{dll}" /Fo:"{out}\\\\"'
        subprocess.run(cmd, shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    lib = ctypes.CDLL(dll)
    lib.trace.restype = ctypes.c_int
    return lib


_LIB = None


def _lib():
    global _LIB
    if _LIB is None:
        _LIB = _build()
    return _LIB


def _p(a):
    return a.ctypes.data_as(ctypes.c_void_p)


F = ctypes.c_float


def picture(groups, box, px=0.75, ss=3, pitch=PITCH, line=4.0, cast=True, ids=False):
    """box: (left, top, right, bottom) in units, y up. An RGBA uint8 array."""
    lib = _lib()
    V = view(pitch)
    V32 = V.astype(np.float32)
    s = px * ss
    ox, oy = box[0], box[1]
    w0, h0 = int(round((box[2] - box[0]) * px)), int(round((box[1] - box[3]) * px))
    w, h = w0 * ss, h0 * ss
    n = w * h
    Z = np.full(n, -1e4, np.float32)
    RGB, SH = np.zeros((n, 3), np.float32), np.zeros((n, 3), np.float32)
    ID = np.full(n, -1, np.int16)
    LAM = np.ones(n, np.float32)
    SP = np.zeros(n, np.uint8)
    at, P, N, who = np.empty(n, np.int32), np.empty((n, 3), np.float32), np.empty((n, 3), np.float32), np.empty(n, np.int32)
    names = {}
    cls = np.array([-1] + [names.setdefault(g.cls, len(names)) for g in groups], np.int16)
    inkof = np.array([1.0] + [g.ink for g in groups], np.float32)
    soft = np.array([0] + [g.soft for g in groups], np.int16)
    for i, g in enumerate(groups):
        if g.c:
            C = np.array([V @ c for c in g.c], np.float32)
            A = np.array([V @ a for a in g.ax], np.float32)
            R = np.array(g.r, np.float32)
            E = np.array(g.e, np.float32)
            m = lib.trace(len(C), _p(C), _p(A), _p(R), _p(E), F(g.k), F(s), F(ox), F(oy), w, h, F(g.bias), _p(Z), _p(at), _p(P), _p(N), _p(who))
            if m:
                a, p, nn = at[:m], P[:m], N[:m]
                col = np.broadcast_to(rgb(g.colour), (m, 3)).copy()
                sh = np.broadcast_to(rgb(g.shade or g.colour), (m, 3)).copy()
                lam = nn @ LIGHT
                if g.paint:              # back to space: V is a turn, so its transpose undoes it
                    g.paint(p @ V32, nn @ V32, who[:m], col, sh, lam)
                Z[a], RGB[a], SH[a], LAM[a], ID[a], SP[a] = p[:, 2] + g.bias, col, sh, lam, i, 0
        if g.blades:
            B = np.asarray(g.blades, np.float32).copy()
            B[:, 0:3], B[:, 3:6] = B[:, 0:3] @ V32.T, B[:, 3:6] @ V32.T
            B = np.ascontiguousarray(B)
            lib.blades(len(B), _p(B), F(s), F(ox), F(oy), w, h, F(g.bias), i, _p(Z), _p(RGB), _p(ID), _p(LAM), _p(SP))
            SH[SP > 0] = RGB[SP > 0] * np.array([0.80, 0.78, 0.80], np.float32)
    k = np.clip((0.10 - LAM) / 0.10 + 0.5, 0, 1)            # the light: a crisp edge, softened by a hair
    if cast:                                                 # what is in front shades what is just behind and below it
        off = int(2.0 * s) + w * int(6.0 * s)
        zq, iq = Z[:-off], ID[:-off]
        k[off:] = np.maximum(k[off:], (zq > Z[off:] + 10) & (cls[iq + 1] != cls[ID[off:] + 1]) & (Z[off:] > -5e3))
    RGB += (SH - RGB) * k[:, None]
    INK = np.zeros(n, np.float32)
    lib.lines(w, h, _p(Z), _p(ID), _p(cls), _p(inkof), _p(soft), F(line / 2 * s), F(3.0), F(17.0), F(26.0), F(0.86), _p(INK))
    hit = Z > -5e3
    al = np.maximum(hit, INK).astype(np.float32)
    ol = np.array(OL, np.float32)
    col = np.where(hit[:, None], RGB + (ol - RGB) * INK[:, None], ol)
    pm = (col * al[:, None]).reshape(h0, ss, w0, ss, 3).mean((1, 3))
    al = al.reshape(h0, ss, w0, ss).mean((1, 3))
    out = np.zeros((h0, w0, 4), np.uint8)
    out[..., :3] = np.clip(pm / np.maximum(al, 1e-3)[..., None], 0, 255)
    out[..., 3] = np.clip(al * 255, 0, 255)
    return (out, ID.reshape(h, w)) if ids else out


# --- painting on a form ----------------------------------------------------------------------------
def local(P, c, ax):
    """Points in space as places in a form's own axes."""
    return (P - np.asarray(c, np.float32)) @ np.asarray(ax, np.float32)


def stroke(u, v, pts, width):
    """How much of a round-ended line through pts (in u, v) covers each place, 0 or 1."""
    d = np.full(u.shape, 1e9, np.float32)
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((u - x0) * dx + (v - y0) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        d = np.minimum(d, (u - x0 - t * dx) ** 2 + (v - y0 - t * dy) ** 2)
    return d < (width / 2) ** 2


def put(col, sh, m, c, k=1.0, shade=None):
    """Lay a colour over what is there where m."""
    c = rgb(c) if isinstance(c, str) else c
    col[m] += (c - col[m]) * k
    s2 = rgb(shade) if isinstance(shade, str) else (c * 0.86 if shade is None else shade)
    sh[m] += (s2 - sh[m]) * k
