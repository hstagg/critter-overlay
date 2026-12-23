"""Solid forms to outlined cartoon frames: the panda's and the unicorn's renderer until the shared kit takes over.

A critter is a list of groups. A group is a handful of simple solids (balls and tapering rods) that melt into each other
where they meet, so a thigh runs into a hip instead of being stuck on it. Groups pass in front of one another without
melting. Each pixel looks straight into the scene and finds the first surface (its depth), so every view and pose comes
from the one model and nothing changes size as it turns.

- Colour is painted by where a point sits on its form (paint functions in the critter's own file), by name; a palette
  turns names into colours, so a version or a unicorn's colour is the same frame coloured again.
- The ink line is found from the depths: round the whole, and wherever one form stands clear in front of another. It
  thins out as the two run together.
- One soft light from up and to the left, in two tones, as the dragon has.

Space: x right on the page, y up, z towards us, in the rig's units (the 300 x 280 frame the parts are drawn in), with
the ground at y = 0. The camera looks down by PITCH.
"""
import ctypes
import hashlib
import math
import os
import subprocess
import sys
import tempfile

for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np
from PIL import Image

SS = 3                                   # drawn this many times the size, then shrunk
PITCH = 9.0                              # degrees the camera looks down
INK = 1.95                               # half the ink line's width, units
LIGHT = np.array([-0.42, 0.74, 0.53])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
F = np.float32


# --- the compiled helper (panda_solid.c), where there is a compiler ------------------------------------------
def _native():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'panda_solid.c')
    key = hashlib.sha1(open(src, 'rb').read()).hexdigest()[:12]
    lib = os.path.join(tempfile.gettempdir(), f'critter-solid-{key}' + ('.dll' if os.name == 'nt' else '.so'))
    if not os.path.exists(lib):
        d = tempfile.mkdtemp(prefix='critter-solid-')
        made = os.path.join(d, 'made' + os.path.splitext(lib)[1])
        try:
            if os.name == 'nt':
                vc = r'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat'
                if not os.path.exists(vc):
                    return None
                bat = os.path.join(d, 'b.bat')
                with open(bat, 'w') as fh:
                    fh.write(f'@call "{vc}" >nul\n@cl /nologo /O2 /fp:fast /arch:AVX2 /LD "{src}" /Fe:"{made}"\n')
                subprocess.run(['cmd', '/c', bat], cwd=d, check=True, capture_output=True)
            else:
                subprocess.run(['gcc', '-O3', '-ffast-math', '-march=native', '-shared', '-fPIC', src, '-o', made, '-lm'], check=True, capture_output=True)
            os.replace(made, lib)
        except (OSError, subprocess.CalledProcessError) as e:
            if not os.path.exists(lib):
                print('panda_solid: no compiled helper, using numpy:', e, file=sys.stderr)
                return None
    return ctypes.CDLL(lib)


NATIVE = None if os.environ.get('SOLID_NUMPY') else _native()
fp = lambda a: a.ctypes.data_as(ctypes.c_void_p)


# --- small maths ---------------------------------------------------------------------------------------
def rx(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def heading(yaw):
    """Facing us at 0, facing left (as the art is drawn) at 90, away at 180. Columns: its left, up, forward."""
    return ry(-yaw)


def unit(v):
    v = np.asarray(v, dtype=float)
    return v / max(1e-9, np.linalg.norm(v))


def sm(a, b, x):
    x = np.clip((x - a) / (b - a), 0.0, 1.0)
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


# --- forms --------------------------------------------------------------------------------------------
class Group:
    """Solids that melt together. paint(p, lab, extra) -> colour names' indices for the points p (world space), given
    which solid each lies on; extra is (nearest rod's fraction along it)."""

    def __init__(self, name, paint, gap=2.2, line=0):
        self.name, self.paint, self.gap, self.line = name, paint, gap, line    # line 1: outlined against any other form, however close; -1: never is one drawn on it
        self.items = []

    def ball(self, c, r, R=None, k=6.0, lab=0):
        r = np.broadcast_to(np.asarray(r, dtype=float), (3,)).copy()
        self.items.append(('b', np.asarray(c, dtype=float), r, np.eye(3) if R is None else np.asarray(R), k, lab))
        return self

    def rod(self, a, b, ra, rb, k=6.0, lab=0):
        self.items.append(('r', np.asarray(a, dtype=float), np.asarray(b, dtype=float), (float(ra), float(rb)), k, lab))
        return self

    def lowest(self):
        lo = 1e9
        for it in self.items:
            if it[0] == 'b':
                lo = min(lo, it[1][1] - math.sqrt(float(((it[2] * it[3][1]) ** 2).sum())))
            else:
                lo = min(lo, it[1][1] - it[3][0], it[2][1] - it[3][1])
        return lo

    def bounds(self, C):
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for it in self.items:
            if it[0] == 'b':
                c = C @ it[1]
                e = np.sqrt((((C @ it[3]) * it[2]) ** 2).sum(1))
                lo, hi = np.minimum(lo, c - e), np.maximum(hi, c + e)
            else:
                for q, r in ((it[1], it[3][0]), (it[2], it[3][1])):
                    c = C @ q
                    lo, hi = np.minimum(lo, c - r), np.maximum(hi, c + r)
        return lo - 3.0, hi + 3.0

    def compile(self, C):
        out = []
        for it in self.items:
            if it[0] == 'b':
                out.append(('b', (C @ it[1]).astype(F), (1 / it[2]).astype(F), (C @ it[3]).astype(F), F(it[4]), it[5]))
            else:
                a, b = (C @ it[1]).astype(F), (C @ it[2]).astype(F)
                ba = b - a
                out.append(('r', a, ba, F(1 / max(1e-6, float(ba @ ba))), it[3], F(it[4]), it[5]))
        self.c = out


def field(prims, X, Y, Z, want=False):
    """The distance from each point to the melted solids; with want, also which solid it is on and how far along."""
    d = lab = al = best = None
    for q in prims:
        if q[0] == 'b':
            dx, dy, dz = X - q[1][0], Y - q[1][1], Z - q[1][2]
            R, ir = q[3], q[2]
            u = (dx * R[0, 0] + dy * R[1, 0] + dz * R[2, 0]) * ir[0]
            v = (dx * R[0, 1] + dy * R[1, 1] + dz * R[2, 1]) * ir[1]
            w = (dx * R[0, 2] + dy * R[1, 2] + dz * R[2, 2]) * ir[2]
            k0 = np.sqrt(u * u + v * v + w * w) + F(1e-6)
            u, v, w = u * ir[0], v * ir[1], w * ir[2]
            e = k0 * (k0 - 1) / (np.sqrt(u * u + v * v + w * w) + F(1e-9))
            t, k, lb = None, q[4], q[5]
        else:
            a, ba, ib, (ra, rb), k, lb = q[1:]
            dx, dy, dz = X - a[0], Y - a[1], Z - a[2]
            t = np.clip((dx * ba[0] + dy * ba[1] + dz * ba[2]) * ib, 0, 1)
            dx, dy, dz = dx - t * ba[0], dy - t * ba[1], dz - t * ba[2]
            e = np.sqrt(dx * dx + dy * dy + dz * dz) - (F(ra) + t * F(rb - ra))
        if d is None:
            d = e
            if want:
                best, lab = e.copy(), np.full(e.shape, lb, np.int16)
                al = np.zeros_like(e) if t is None else t.copy()
        else:
            if want:
                m = e < best
                best = np.where(m, e, best)
                lab[m] = lb
                al = np.where(m, 0 if t is None else t, al)
            h = np.maximum(k - np.abs(d - e), 0) / k if k > 0 else 0.0
            d = np.minimum(d, e) - h * h * k * F(0.25)
    return (d, lab, al) if want else d


def _march(prims, X, Y, Z, zlo, steps, eps):
    """Down each ray from Z to the surface: (z, hit)."""
    n = len(X)
    out, hit = Z.copy(), np.zeros(n, bool)
    ix = np.arange(n)
    for _ in range(steps):
        d = field(prims, X[ix], Y[ix], out[ix])
        h = d < eps
        hit[ix[h]] = True
        out[ix] -= np.where(h, d, d * F(0.92))
        ix = ix[~h & (out[ix] > zlo)]
        if not len(ix):
            break
    return out, hit


class Frame:
    """A pose worked out once (depth, colour names, light), coloured as many times as there are palettes.
    px: pixels a unit in the finished picture; box: (left, bottom, right, top) in units about the ground point."""

    def __init__(self, groups, px, box, pitch=PITCH, centre=(0.0, 0.0)):
        self.px = px * SS
        C = rx(pitch)
        self.C = C
        x0, y0, x1, y1 = box
        self.w, self.h = int(math.ceil((x1 - x0) * px)) * SS, int(math.ceil((y1 - y0) * px)) * SS
        self.x0, self.y1 = x0 + centre[0], y1 + centre[1]
        w, h = self.w, self.h
        self.z = np.full((h, w), -1e9, F)
        self.col = np.zeros((h, w), np.int16)
        self.gid = np.full((h, w), -1, np.int16)
        self.lam = np.zeros((h, w), F)
        self.slope = np.zeros((h, w), F)
        self.gap = np.array([g.gap for g in groups], F)
        self.cross = np.array([g.line for g in groups], F)
        for i, g in enumerate(groups):
            self._add(i, g)
        self._ink()

    def _add(self, i, g):
        C, px, w, h = self.C, self.px, self.w, self.h
        lo, hi = g.bounds(C)
        a, b = max(0, int((lo[0] - self.x0) * px)), min(w, int((hi[0] - self.x0) * px) + 1)
        c, d = max(0, int((self.y1 - hi[1]) * px)), min(h, int((self.y1 - lo[1]) * px) + 1)
        if a >= b or c >= d:
            return
        g.compile(C)
        if NATIVE:
            return self._trace(i, g, lo, a, b, c, d)
        q = 4                                              # a coarse look first, one ray for every q x q
        gx, gy = np.arange(a, b + q, q), np.arange(c, d + q, q)
        X, Y = np.meshgrid((gx / px + self.x0).astype(F), (self.y1 - gy / px).astype(F))
        shp = X.shape
        z, hit = _march(g.c, X.ravel(), Y.ravel(), np.full(X.size, hi[2], F), F(lo[2]), 26, F(q / px * 0.75))
        z, hit = z.reshape(shp), hit.reshape(shp)
        zz = np.where(hit, z, -1e9)
        pad = np.pad(zz, 1, constant_values=-1e9)
        near = zz
        for sy in (0, 1, 2):
            for sx in (0, 1, 2):
                near = np.maximum(near, pad[sy:sy + shp[0], sx:sx + shp[1]])
        ys, xs = np.mgrid[c:d, a:b]
        st = near[(ys - c + q // 2) // q, (xs - a + q // 2) // q]
        m = st > -1e8
        ys, xs, st = ys[m], xs[m], st[m]
        if not len(xs):
            return
        X, Y = ((xs + 0.5) / px + self.x0).astype(F), (self.y1 - (ys + 0.5) / px).astype(F)
        z, hit = _march(g.c, X, Y, (st + F(q / px * 1.2)).astype(F), F(lo[2]), 22, F(0.06))
        keep = hit & (z > self.z[ys, xs])
        ys, xs, X, Y, z = ys[keep], xs[keep], X[keep], Y[keep], z[keep]
        if not len(xs):
            return
        e = F(0.35)
        ds = [field(g.c, X + sx * e, Y + sy * e, z + sz * e) for sx, sy, sz in ((1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1))]
        N = np.stack([ds[0] - ds[1] - ds[2] + ds[3], -ds[0] - ds[1] + ds[2] + ds[3], -ds[0] + ds[1] - ds[2] + ds[3]], 1)
        N /= np.linalg.norm(N, axis=1, keepdims=True) + F(1e-9)
        _, lab, al = field(g.c, X, Y, z, True)
        self._keep(i, g, ys, xs, z, np.stack([X, Y, z], 1), N, lab, al)

    def _trace(self, i, g, lo, a, b, c, d):
        C, W, H = self.C, b - a, d - c
        q = np.zeros((len(g.c), 24), F)
        for r, it in zip(q, g.c):
            if it[0] == 'b':
                r[0], r[1:4], r[4:7], r[10], r[11], r[12:21] = 0, it[1], it[2], it[4], it[5], it[3].ravel()
                e = np.sqrt(((it[3] / it[2]) ** 2).sum(1))
                r[21], r[22], r[23] = e[0] + 6, e[1] + 6, it[1][2] + e[2] + 5
            else:
                r[0], r[1:4], r[4:7], r[7], r[8], r[9], r[10], r[11] = 1, it[1], it[2], it[4][0], it[4][1] - it[4][0], it[3], it[5], it[6]
                m = max(it[4])
                r[21], r[22] = abs(it[2][0]) / 2 + m + 6, abs(it[2][1]) / 2 + m + 6
                r[23] = max(it[1][2], it[1][2] + it[2][2]) + m + 5
        z = np.ascontiguousarray(self.z[c:d, a:b])
        lab, al, nrm = np.empty((H, W), np.int16), np.empty((H, W), F), np.empty((H, W, 3), F)
        f = ctypes.c_float
        NATIVE.trace(fp(q), len(q), f(self.px), f(self.x0), f(self.y1), a, b, c, d, f(lo[2]), fp(z), fp(lab), fp(al), fp(nrm))
        ys, xs = np.nonzero(lab >= 0)
        if not len(ys):
            return
        zz, N = z[ys, xs], nrm[ys, xs]
        lab, al = lab[ys, xs], al[ys, xs]
        ys, xs = ys + c, xs + a
        P = np.stack([(xs + 0.5) / self.px + self.x0, self.y1 - (ys + 0.5) / self.px, zz], 1).astype(F)
        self._keep(i, g, ys, xs, zz, P, N, lab, al)

    def _keep(self, i, g, ys, xs, z, P, N, lab, al):
        C = self.C.astype(F)
        self.col[ys, xs] = g.paint(P @ C, lab, al, N @ C)
        self.z[ys, xs], self.gid[ys, xs] = z, i
        self.lam[ys, xs] = N @ LIGHT.astype(F)
        nz = np.maximum(N[:, 2], 0.08)
        self.slope[ys, xs] = np.sqrt(np.maximum(0, 1 - nz * nz)) / nz

    def _ink(self):
        z, h, w = self.z, self.h, self.w
        if NATIVE:
            self.ink, self.cast = np.zeros((h, w), np.uint8), np.empty((h, w), F)
            off = np.array([v for k in (0.35, 0.7, 1.0) for v in (round(3.5 * k * self.px), round(9.0 * k * self.px))], np.int32)
            NATIVE.ink(fp(z), fp(self.gid), fp(self.slope), fp(self.gap), fp(self.cross), w, h, ctypes.c_float(self.px), ctypes.c_float(INK * self.px),
                       fp(off), fp(self.ink), fp(self.cast), fp(np.empty(2 * w * h, np.uint8)))
            return
        hit = z > -1e8
        step = 1 / self.px
        allow = self.slope * step * 1.6
        gap = np.where(self.gid >= 0, self.gap[self.gid], 0)
        far = np.zeros((h, w), F)                          # how far in front the thing next door stands
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            q, g2 = shift(z, dx, dy, -1e9), shift(gap, dx, dy, 0)
            j = q - z - allow
            far = np.where(hit & (q > -1e8) & (j > g2), np.maximum(far, j / np.maximum(g2, 0.1)), far)
            i2 = shift(self.gid, dx, dy, -1)
            far = np.where(hit & (i2 >= 0) & (i2 != self.gid) & (self.cross[i2] > 0) & (self.cross[self.gid] >= 0) & (q > z), np.maximum(far, 3), far)
        rim = np.zeros((h, w), bool)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            rim |= hit & ~shift(hit, dx, dy, False)
        r = INK * self.px
        ink = disc(rim, r)
        ink |= disc(far > 1.0, r * 0.55) | disc(far > 1.7, r * 0.8) | disc(far > 2.6, r)
        self.ink = ink
        self.hit = hit
        # what stands well in front throws a soft shadow down and to the right
        cast = z
        for k in (0.35, 0.7, 1.0):
            cast = np.maximum(cast, shift(z, round(3.5 * k * self.px), round(9.0 * k * self.px), -1e9))
        self.cast = np.where(hit, np.clip((cast - z - 9.0) / 5.0, 0, 1), 0)

    def paint(self, pal, dark, ol):
        """pal, dark: (n, 3) colours lit and in the shade; ol: the ink. RGBA at the finished size."""
        if NATIVE:
            out = np.empty((self.h // SS, self.w // SS, 4), np.uint8)
            pal, dark, ol = (np.ascontiguousarray(v, F) for v in (pal, dark, ol))
            NATIVE.colour(fp(self.col), fp(self.gid), fp(self.lam), fp(self.cast), fp(self.ink), fp(pal), fp(dark), fp(ol), self.w, self.h, SS, fp(out))
            return Image.fromarray(out, 'RGBA')
        shade = np.clip((0.02 - self.lam) * 5 + 0.5, 0, 1)
        shade = np.maximum(shade, self.cast * 0.9)[..., None]
        c = pal[self.col]
        c = c + (dark[self.col] - c) * shade
        c = np.where(self.ink[..., None], np.asarray(ol, F), c)
        a = (self.hit | self.ink).astype(F)
        out = np.concatenate([c * a[..., None], a[..., None] * 255], 2)
        q = out.reshape(self.h // SS, SS, self.w // SS, SS, 4).mean((1, 3))
        al = q[..., 3:4] / 255
        rgb = np.where(al > 0, q[..., :3] / np.maximum(al, 1e-6), 0)
        return Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), al * 255], 2).round().astype(np.uint8), 'RGBA')

    def page(self, p):
        """A world point on the finished picture: (x, y, depth)."""
        q = self.C @ np.asarray(p, dtype=float)
        return (q[0] - self.x0) * self.px / SS, (self.y1 - q[1]) * self.px / SS, q[2]


def shift(a, dx, dy, fill):
    out = np.full_like(a, fill)
    h, w = a.shape
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = a[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return out


def disc(m, r):
    """Everything within r pixels of the marked ones."""
    if NATIVE:
        m, out = np.ascontiguousarray(m, np.uint8), np.zeros(m.shape, np.uint8)
        NATIVE.grow(fp(m), fp(out), m.shape[1], m.shape[0], ctypes.c_float(r))
        return out > 0
    ys, xs = np.nonzero(m)
    out = np.zeros(m.shape, bool)
    if not len(ys):
        return out
    n = int(r)
    h, w = m.shape
    for dy in range(-n, n + 1):
        half = int(math.sqrt(max(0, r * r - dy * dy)))
        # runs: mark each start and end and add up along the row
        y = ys + dy
        ok = (y >= 0) & (y < h)
        d = np.zeros((h, w + 1), np.int32)
        np.add.at(d, (y[ok], np.maximum(0, xs[ok] - half)), 1)
        np.add.at(d, (y[ok], np.minimum(w, xs[ok] + half + 1)), -1)
        out |= np.cumsum(d, 1)[:, :w] > 0
    return out


# --- painting helpers -------------------------------------------------------------------------------------
class Names:
    def __init__(self, names):
        self.names = list(names)
        self.ix = {n: i for i, n in enumerate(self.names)}

    def __getitem__(self, n):
        return self.ix[n]


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], F)


def mix(a, b, k):
    return rgb(a) * (1 - k) + rgb(b) * k


def local(P, c, R):
    """World points in a form's own axes."""
    return (P - np.asarray(c, F)) @ np.asarray(R, F)


def oval(u, v, ru, rv, rot=0.0):
    """Inside an oval (True), rot degrees anticlockwise."""
    if rot:
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        u, v = u * c + v * s, v * c - u * s
    return (u / ru) ** 2 + (v / rv) ** 2 < 1


def stroke(u, v, pts, w):
    """Within w/2 of a line through pts."""
    m = np.zeros(u.shape, bool)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((u - ax) * dx + (v - ay) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
        m |= (u - ax - t * dx) ** 2 + (v - ay - t * dy) ** 2 < w * w / 4
    return m


def curve(p0, p1, p2, n=8):
    return [tuple((1 - t) ** 2 * np.array(p0) + 2 * t * (1 - t) * np.array(p1) + t * t * np.array(p2)) for t in np.linspace(0, 1, n)]


def reach(hip, foot, l1, l2, pole):
    """The knee of a two-bone limb from hip to foot, bent towards pole; the foot comes back in reach."""
    hip, foot = np.asarray(hip, float), np.asarray(foot, float)
    v = foot - hip
    d = np.linalg.norm(v)
    top = (l1 + l2) * 0.995
    if d > top:
        foot = hip + v / d * top
        v, d = foot - hip, top
    d = max(d, abs(l1 - l2) + 0.5, 1e-3)
    v = unit(v)
    pole = np.asarray(pole, float)
    pole = unit(pole - (pole @ v) * v + 1e-6)
    ca = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
    return hip + v * l1 * ca + pole * l1 * math.sqrt(1 - ca * ca), foot
