"""Solid forms to outlined pictures, for the duckling and the turtle.

A critter here is a handful of solids standing in space: ellipsoids (which can be cut by planes) and chains of them
along a curve. Each is solved exactly for every pixel, so there is a true depth everywhere: a head slides in and out
of a shell, a wing passes behind a body, and a pattern painted on a form turns with it.

Space: x to the right of the page, y up, z towards us, in the rig's units (the game's 300 x 280 part frame, ground at
y = 0). A critter's own frame has z forwards, x to its left-hand side as we face it, y up, so at yaw 0 it looks at us
and at yaw 90 it looks to the left of the page, as the game's art does.

Outlines. Forms are gathered in groups. A group has one line round it: every form is also drawn a little fatter in the
line's colour, at the depth of its own edge, and shows only where the group itself does not cover it. So a neck joins a
head with no line between them, and a head over a body has one.

This is the stand-in until the cast's shared kit lands on release-3.7; the models (duckling_model.py,
turtle_model.py) ask for nothing else of it, so that they can move.
"""
import math

import numpy as np

OL = '#6B4A3A'
SS = 3                       # drawn this many times the size, then shrunk
LINE = 4.0                   # width of the outline, units
FAR = -1e9
LIGHT = np.array([-0.42, 0.78, 0.46])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def rgb(h):
    if not isinstance(h, str):
        return np.asarray(h, np.float32)
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def rx(d):
    """Nose down for positive degrees (y towards z)."""
    a = math.radians(d)
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(d):
    """Turn: 0 looks at us, 90 to the left of the page."""
    a = math.radians(-d)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(d):
    """Roll: positive leans the top to the left of the page when it faces us."""
    a = math.radians(d)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def euler(yaw=0, pitch=0, roll=0):
    return ry(yaw) @ rx(pitch) @ rz(roll)


def norm(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def spline(pts, n):
    """n points along a smooth curve through pts (Catmull-Rom), and where each is, in point numbers."""
    P = np.asarray(pts, float)
    if len(P) == 2:
        f = np.linspace(0, 1, n)
        return P[0] + (P[1] - P[0]) * f[:, None], f
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    f = np.linspace(0, len(P) - 1, n)
    i = np.minimum(f.astype(int), len(P) - 2)
    t = (f - i)[:, None]
    a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3), f


class Group:
    def __init__(self, scene, name, bias, lw, line, line_dz):
        n = scene.shape
        self.s, self.name, self.bias, self.lw, self.line_dz = scene, name, bias, lw, line_dz
        self.line = rgb(line)
        self.z = np.full(n, FAR, np.float32)
        self.lz = np.full(n, FAR, np.float32)
        self.col = np.zeros(n + (3,), np.float32)
        self.shade = np.zeros(n, np.float32)
        self.bb = [n[0], 0, n[1], 0]            # rows and columns it touches

    def ell(self, c, R, r, paint, cuts=(), dz=0.0, lit=True, tone=None, hole=None, lw=None):
        """An ellipsoid at c with axes R (columns) and radii r. cuts: [(normal, k)] in its own unscaled frame, keeping
        n . p <= k. paint: a colour, or f(p, n) -> (m, 3) colours, p in its own frame. hole: f(p) -> how far back the
        surface is there (0: not a hole)."""
        s = self.s
        lw = self.lw if lw is None else lw
        c, R, r = np.asarray(c, float), np.asarray(R, float), np.asarray(r, float)
        for grow, line in ((lw / 2, True), (-lw / 2, False)):
            rr = np.maximum(r + grow, 0.5)
            # its box on the page
            A = s.cam @ R * rr
            cc = s.cam @ c
            hx, hy = np.linalg.norm(A[0]), np.linalg.norm(A[1])
            j0, i0 = s.to_px(cc[0] - hx, cc[1] + hy)
            j1, i1 = s.to_px(cc[0] + hx, cc[1] - hy)
            j0, j1, i0, i1 = max(0, int(j0)), min(s.shape[1], int(j1) + 2), max(0, int(i0)), min(s.shape[0], int(i1) + 2)
            if j0 >= j1 or i0 >= i1:
                continue
            X = s.X[j0:j1] - np.float32(cc[0])
            Y = (s.Y[i0:i1] - np.float32(cc[1]))[:, None]
            Q = (s.cam @ R).T                                  # page -> its own frame: o = Q0 X + Q1 Y, along d = Q2
            d = Q[:, 2]
            q0, q1, q2 = Q[:, 0] / rr, Q[:, 1] / rr, d / rr
            a = float(q2 @ q2)
            f = np.float32
            b = f(q0 @ q2) * X + f(q1 @ q2) * Y
            # b^2 - a k, multiplied out: a sum of X^2, X Y and Y^2, so no array in three dimensions is needed
            D = (f((q0 @ q2) ** 2 - a * (q0 @ q0)) * X * X + f((q1 @ q2) ** 2 - a * (q1 @ q1)) * Y * Y
                 + (f(2 * ((q0 @ q2) * (q1 @ q2) - a * (q0 @ q1))) * X) * Y + f(a))
            ok = D > 0
            q = np.sqrt(np.maximum(D, 0, out=D), out=D)
            t1, t0 = (q - b) / f(a), (-b - q) / f(a)
            face = np.full(t1.shape, -1, np.int8) if cuts and not line else None
            for m, (n, kk) in enumerate(cuts):
                n = norm(n)
                kk = kk + grow
                nd = float(n @ d)
                no = f(n @ Q[:, 0]) * X + f(n @ Q[:, 1]) * Y
                if abs(nd) < 1e-6:
                    ok &= no <= kk
                    continue
                t = (f(kk) - no) / f(nd)
                if nd > 0:
                    m1 = t < t1
                    t1 = np.where(m1, t, t1)
                    if face is not None:
                        face[m1] = m
                else:
                    t0 = np.maximum(t0, t)
            if cuts:
                ok &= t1 > t0
            w = (slice(i0, i1), slice(j0, j1))
            if line:
                bb = self.bb
                self.bb = [min(bb[0], i0), max(bb[1], i1), min(bb[2], j0), max(bb[3], j1)]
            if line:
                z = cc[2] + (t0 + t1) / 2 + self.bias + self.line_dz + dz
                m = ok & (z > self.lz[w])
                self.lz[w][m] = z[m]
                continue
            z = cc[2] + t1 + self.bias + dz
            m = ok & (z > self.z[w])
            if not m.any():
                continue
            t = t1[m]
            ii = np.nonzero(m)
            xm, ym = X[ii[1]], Y[ii[0], 0]
            p = np.stack([f(Q[i, 0]) * xm + f(Q[i, 1]) * ym + f(d[i]) * t for i in range(3)], 1)
            nl = p * (1 / (rr * rr)).astype(np.float32)
            for i, (n, _) in enumerate(cuts):
                on = face[m] == i
                if on.any():
                    nl[on] = norm(n)
            nl /= np.maximum(np.linalg.norm(nl, axis=1, keepdims=True), 1e-9)
            col = paint(p, nl) if callable(paint) else np.broadcast_to(rgb(paint), p.shape)
            zz = z[m]
            if hole is not None:
                zz = zz - hole(p)
            nw = nl @ R.T.astype(np.float32)
            sh = shade_of(nw, s.light) if lit else np.zeros(len(p), np.float32)
            # a deep hole may now lie behind what the group already has
            keep = zz > self.z[w][m]
            ii = (ii[0][keep], ii[1][keep])
            self.z[w][ii] = zz[keep]
            self.col[w][ii] = col[keep]
            self.shade[w][ii] = sh[keep]

    def ball(self, c, r, paint, dz=0.0, lit=True, lw=None):
        """A plain round one, all of one colour: the same as ell(), much quicker."""
        s = self.s
        lw = self.lw if lw is None else lw
        cc = s.cam @ np.asarray(c, float)
        g = r + lw / 2
        j0, i0 = s.to_px(cc[0] - g, cc[1] + g)
        j1, i1 = s.to_px(cc[0] + g, cc[1] - g)
        j0, j1, i0, i1 = max(0, int(j0)), min(s.shape[1], int(j1) + 2), max(0, int(i0)), min(s.shape[0], int(i1) + 2)
        if j0 >= j1 or i0 >= i1:
            return
        bb = self.bb
        self.bb = [min(bb[0], i0), max(bb[1], i1), min(bb[2], j0), max(bb[3], j1)]
        w = (slice(i0, i1), slice(j0, j1))
        X = s.X[j0:j1] - np.float32(cc[0])
        Y = (s.Y[i0:i1] - np.float32(cc[1]))[:, None]
        d2 = X * X + Y * Y
        z = np.float32(cc[2] + self.bias + dz)
        lz = self.lz[w]
        lz[(d2 < g * g) & (lz < z + self.line_dz)] = z + self.line_dz
        q = max(r - lw / 2, 0.5)
        h = np.float32(q * q) - d2
        m = h > 0
        h = np.sqrt(np.maximum(h, 0, out=h), out=h)
        zz = z + h
        m &= zz > self.z[w]
        self.z[w][m] = zz[m]
        self.col[w][m] = rgb(paint)
        if lit:
            L = s.cam @ s.light / q
            k = np.float32(L[0]) * X + np.float32(L[1]) * Y + np.float32(L[2]) * h
            self.shade[w][m] = np.clip((-0.30 - k[m]) / 0.06, 0, 1)
        else:
            self.shade[w][m] = 0

    def chain(self, pts, radii, paint, n=None, flat=None, up=(0, 1, 0), **kw):
        """A tapering round limb along a curve; flat (one number or one a point) squashes it along `up`, so it is a blade."""
        L = np.linalg.norm(np.diff(np.asarray(pts, float), axis=0), axis=1).sum()
        rr = np.asarray(radii, float)
        n = n or int(np.clip(L / max(1.2, rr.mean() * 0.17), 5, 34))
        P, f = spline(pts, n)
        rad = np.interp(f, np.arange(len(rr)), rr)
        if flat is None:
            for p, q in zip(P, rad):
                self.ball(p, q, paint, **kw)
            return P, rad
        fl = np.interp(f, np.arange(len(rr)), np.broadcast_to(np.asarray(flat, float), rr.shape))
        ups = np.asarray(up, float)
        T = np.gradient(P, axis=0)
        for i, (p, q) in enumerate(zip(P, rad)):
            t = norm(T[i])
            u = ups if ups.ndim == 1 else np.array([np.interp(f[i], np.arange(len(ups)), ups[:, j]) for j in range(3)])
            u = norm(u - (u @ t) * t)
            v = np.cross(u, t)
            self.ell(p, np.stack([v, u, t], 1), (q, max(q * fl[i], 1.6), q), paint, **kw)
        return P, rad


def shade_of(n, light=LIGHT):
    """0 lit, 1 in the shade: a crisp cartoon edge, low on the form and away from the light."""
    k = n @ light
    return np.clip((-0.30 - k) / 0.06, 0, 1).astype(np.float32)


class Scene:
    def __init__(self, box, px, pitch=10.0, ss=SS, wall=0.0):
        """box: (left, bottom, right, top) in units on the page; px: finished pixels a unit.
        wall: how far the floor has turned into a wall at the left of the page (90: straight up it). Light and camera stay."""
        self.box, self.px, self.ss = box, px, ss
        self.w, self.h = int(round((box[2] - box[0]) * px)), int(round((box[3] - box[1]) * px))
        self.shape = (self.h * ss, self.w * ss)
        self.k = px * ss
        self.X = ((np.arange(self.shape[1]) + 0.5) / self.k + box[0]).astype(np.float32)
        self.Y = (box[3] - (np.arange(self.shape[0]) + 0.5) / self.k).astype(np.float32)
        a = math.radians(pitch)                       # the camera looks down this much: near things sit lower
        self.cam = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
        self.cam = self.cam @ rz(-wall)
        self.light = rz(wall) @ LIGHT
        self.wall = wall
        self.groups = []

    def to_px(self, x, y):
        return (x - self.box[0]) * self.k, (self.box[3] - y) * self.k

    def project(self, p):
        """A point in space as (x, y) on the page, units, y up, and its depth."""
        return self.cam @ np.asarray(p, float)

    def group(self, name, bias=0.0, lw=LINE, line=OL, line_dz=0.0):
        """bias lifts all of it towards us; line_dz its line only (so a line is not lost in what it sinks into)."""
        g = Group(self, name, bias, lw, line, line_dz)
        self.groups.append(g)
        return g

    def picture(self, cast=(3.5, 8.0), gap=10.0, shade=(0.90, 0.83, 0.80), show=None):
        """(h, w, 4) uint8, straight alpha."""
        Z = np.full(self.shape, FAR, np.float32)
        C = np.zeros(self.shape + (3,), np.float32)
        S = np.zeros(self.shape, np.float32)
        I = np.full(self.shape, -1, np.int16)
        for i, g in enumerate(self.groups):
            if show and g.name not in show:
                continue
            w = (slice(g.bb[0], g.bb[1]), slice(g.bb[2], g.bb[3]))
            z, lz, Zw, Cw, Sw, Iw = g.z[w], g.lz[w], Z[w], C[w], S[w], I[w]
            line = (z <= FAR / 2) & (lz > Zw)
            Zw[line], Cw[line], Sw[line], Iw[line] = lz[line], g.line, 0, i
            m = z > Zw
            Zw[m], Cw[m], Sw[m], Iw[m] = z[m], g.col[w][m], g.shade[w][m], i
        if cast:
            dx, dy = int(cast[0] * self.k), int(cast[1] * self.k)
            zz = np.full_like(Z, FAR)
            zz[dy:, dx:] = Z[:-dy, :-dx]
            ii = np.full_like(I, -1)
            ii[dy:, dx:] = I[:-dy, :-dx]
            S = np.maximum(S, ((zz - Z > gap) & (ii != I) & (I >= 0) & (ii >= 0)).astype(np.float32))
        sh = S > 0
        C[sh] *= 1 - S[sh][:, None] * (1 - np.asarray(shade, np.float32))
        C = C.astype(np.float32)
        A = (Z > FAR / 2).astype(np.float32)
        s = self.ss
        A2 = A.reshape(self.h, s, self.w, s).mean((1, 3))
        C2 = (C * A[..., None]).reshape(self.h, s, self.w, s, 3).mean((1, 3))
        C2 = C2 / np.maximum(A2, 1e-6)[..., None]
        self.depth, self.ids = Z, I
        return np.dstack([np.clip(C2, 0, 255), A2 * 255]).round().astype(np.uint8)


# --- painting on forms -------------------------------------------------------------------------------------------
def on_ball(p, r, az, el):
    """Where points p (own frame of an ellipsoid with radii r) are, seen from straight above the spot at azimuth az
    (towards x) and elevation el: (across, up) in units along the surface, and which are on that side."""
    u = p / np.asarray(r)
    u = u / np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-9)
    a, e = math.radians(az), math.radians(el)
    f = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    rt = np.array([math.cos(a), 0, -math.sin(a)])
    up = np.cross(f, rt)
    c = u @ f
    ang = np.arccos(np.clip(c, -1, 1))
    x, y = u @ rt, u @ up
    q = np.maximum(np.hypot(x, y), 1e-9)
    m = float(np.mean(r))
    return x / q * ang * m, y / q * ang * m, c > 0


def mix(col, m, c, op=1.0):
    col[m] = col[m] * (1 - op) + rgb(c) * op


EYE = '#2B2330'
BLUSH = '#F59C9C'


def turned(yaw):
    return (yaw + 180.0) % 360.0 - 180.0


def ramp(v, a, b):
    k = min(1.0, max(0.0, (v - a) / (b - a)))
    return k * k * (3 - 2 * k)


def eye_az(az, side, yaw, back=30.0, nose=11.0):
    """Where an eye is painted as the head turns (yaw, the page's). A real one would be a slit in profile: the near eye slides
    back round the skull, the far one towards the nose, smoothly, and both are home again before the back of the head."""
    y = turned(yaw) * side                                          # above 0: this eye is the near one
    if y > 0:
        return side * (az + back * ramp(y, 28, 85) * (1 - ramp(y, 95, 125)))
    return side * (az - nose * ramp(-y, 18, 48) * (1 - ramp(-y, 95, 125)))


def eye(col, p, r, az, el, w, h, state, look=(0, 0), coat='#FFFFFF', line=OL, roll=0.0, lw=2.0, side=0):
    """One eye painted on a ball. state: open 1 (above it: wide) .. 0 shut (an arc hanging down); 'happy' an arc arching up.
    look: how far it has slid, units. roll: the head's, taken back off the shines, which stay up and to the left."""
    x, y, on = on_ball(p, r, az, el)
    x, y = x - look[0], y - look[1]
    if state == 'happy':
        yy = h * 0.40 * (1 - (x / (w * 1.08)) ** 2) - h * 0.12
        mix(col, on & (np.abs(x) < w * 1.08) & (np.abs(y - yy) < lw), line)
        return
    o = float(state)
    if o < 0.12:
        yy = -h * 0.30 * (1 - (x / (w * 1.05)) ** 2) + 1.0
        mix(col, on & (np.abs(x) < w * 1.05) & (np.abs(y - yy) < lw), line)
        return
    big = max(1.0, o)
    ww, hh = w * (1 + 0.5 * (big - 1)), h * (1 + 0.6 * (big - 1))
    q = on & ((x / ww) ** 2 + (y / hh) ** 2 < 1)
    lid = hh * (2 * min(o, 1.0) - 1) if o < 1 else 1e9
    lidy = lid + hh * (0.30 * (1 - (x / ww) ** 2) - 0.16 - 0.34 * side * x / ww * (1 - abs(2 * o - 1))) * (1 if o < 1 else 0)     # bowed, low at the outer corner: sleepy, never cross
    mix(col, q, EYE)
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    for gx, gy, gr in ((-0.38 * ww, 0.45 * hh, 0.40 * ww), (0.36 * ww, -0.42 * hh, 0.18 * ww)):
        gx, gy = gx * c + gy * s, -gx * s + gy * c
        if o < 1:
            gy -= hh * 0.75 * (1 - o)                               # the shine slides down under the lid
        mix(col, q & ((x - gx - look[0] * 0.12) ** 2 + (y - gy - look[1] * 0.12) ** 2 < gr ** 2), '#FFFFFF')
    if o < 1:
        mix(col, q & (y > lidy), coat)
        mix(col, on & ((x / (ww + 1)) ** 2 + (y / (hh + 1)) ** 2 < 1) & (np.abs(y - lidy) < lw * 0.9), line)


def blob(col, p, r, az, el, w, h, c, op=1.0):
    x, y, on = on_ball(p, r, az, el)
    mix(col, on & ((x / w) ** 2 + (y / h) ** 2 < 1), c, op)
