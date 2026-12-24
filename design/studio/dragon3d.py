"""The dragon drawn as a solid thing: one renderer for every one of its clips.

The developer (2026-12-23): do a better job of making it 3D and not janky, for
all its movements. Until now only the climb was worked out in 3D, and even that
was drawn as a flat ribbon with the pattern slid across it; everything else was
a flat curve. Here the body is a round tube in space with its scales and belly
plates wrapped round it, so what is seen of it is whatever faces us:

- Body, fin, tail flame and legs are solids, drawn point by point with a depth
  for every pixel. Where one coil passes in front of another it hides it, and
  the outline runs round the near one. Foreshortening, the crowding of scales on
  a bend and a coil seen end-on come by themselves.
- One light, up and to the left. The underside of every part is in a crisp
  cartoon shade, wherever the body turns, and the near run throws its shadow on
  the run (or the cloud) behind it. That shadow is most of what makes it read as
  round.
- The head is still the approved drawing. It is drawn as parts standing in
  space (the skull and snout with a width, two eyes, two antlers, whiskers and
  mane on both sides), so side on it is exactly that drawing, and turning, it
  shows its face, its other side or the back of its mane instead of being
  squeezed flat.

The camera looks down a little (PITCH), so the fin and the far legs show.

A pose. The studies' poses (dragon_motion.py and the rest) are taken as they
are, by from_study(). New moves (dragon_moves.py) give the spine in space
directly. Space here: x right, y down (as the page), z towards us, in the
studies' units (the body is 420 long).

    frame(pose, camera, colours) -> {colour: RGBA image}, at the game's size
"""
import hashlib
import math
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_motion as M
import dragon_r5
from common import HERE, GODOT, OL, EYE, ell, line, path
from dragon_r5 import OPTIONS, f1

LEN = M.LEN
SS = 3                                  # drawn this many times the size, then shrunk: smooth edges
PITCH = math.radians(16)                # the camera looks down this much on the flat studies
LIGHT = np.array([-0.38, -0.78, 0.50])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
CAST = (4.0, 9.0)                       # how far the near run's shadow falls on the far one (units, right and down)
CAST_GAP = 9.0                          # and how much nearer it has to be to throw one
OUT = 1.9                               # the outline: this far outside the shape
INN = 1.5                               # and this far inside
CACHE = os.path.join(HERE, 'out', 'dragon3d')
FOG_DEPTH = 170.0                       # units back at which the far side is at its dimmest
FOG = 0.20


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)


OLC = rgb(OL)


def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def smooth(v):
    v = np.clip(v, 0.0, 1.0)
    return v * v * (3 - 2 * v)


# --- solids: points on their surfaces ------------------------------------------------------------
class Splats:
    """Everything solid in a frame: points with a place, a normal and a colour name (an index into
    a frame's palette, the same for every colour, so a pose is worked out once for all four)."""

    def __init__(self, px):
        self.px = px                    # pixels a unit
        self.p, self.n, self.c, self.lit, self.id = [], [], [], [], []
        self.part = 0                   # which part is being added: an ink line is drawn where one crosses another

    def add(self, p, n, c, lit=True):
        p = p.reshape(-1, 3).astype(np.float32)
        self.p.append(p)
        self.n.append(np.broadcast_to(n, p.shape).reshape(-1, 3).astype(np.float32) if n is not None
                      else np.zeros_like(p))
        self.c.append(np.broadcast_to(np.asarray(c, dtype=np.int16), (len(p),)).astype(np.int16))
        self.lit.append(np.full(len(p), lit))
        self.id.append(np.full(len(p), self.part, dtype=np.int16))


# colour names -> palette index
EXTRA = {'floss': '#F9A9D2', 'floss_dk': '#EE86BC'}     # things that are not the dragon
NAMES = list(EXTRA) + ['ol', 'coat', 'coat_dk', 'scale', 'belly', 'belly_ln', 'mane', 'mane_dk', 'claw', 'horn', 'horn_dk']
IX = {n: i for i, n in enumerate(NAMES)}


def palette(p):
    return np.stack([OLC if n == 'ol' else rgb(EXTRA[n] if n in EXTRA else p[n]) for n in NAMES])


def shaded(p):
    """The same colours in the shade: each goes to its own darker, richer one, not to grey."""
    k = np.array([0.80, 0.84, 0.94], dtype=np.float32)
    dk = {'coat': rgb(p['coat_dk']) * 0.90 * k / k.max(), 'coat_dk': rgb(p['coat_dk']) * 0.74, 'scale': rgb(p['coat_dk']) * 1.0,
          'belly': rgb(p['belly_ln']) * np.array([1.0, 0.94, 0.94]), 'belly_ln': rgb(p['belly_ln']) * 0.76,
          'mane': rgb(p['mane_dk']) * 0.95, 'mane_dk': rgb(p['mane_dk']) * 0.76, 'claw': rgb(p['claw']) * 0.84, 'horn': rgb(p['horn_dk']),
          'horn_dk': rgb(p['horn_dk']) * 0.85, 'ol': OLC * 0.86}
    dk.update({n: rgb(EXTRA[n]) * np.array([0.92, 0.80, 0.86]) for n in EXTRA})
    return np.stack([dk[n] for n in NAMES]).astype(np.float32)


def resample(pts, step):
    """A polyline in space (n, 3) as points every `step`, through a smooth curve, and their arc lengths.
    Catmull-Rom, so the tube has no corners at the bones."""
    P = np.asarray(pts, dtype=np.float64)
    if len(P) < 3:
        d = np.linalg.norm(P[1] - P[0])
        k = max(2, int(d / step) + 1)
        u = np.linspace(0, 1, k)[:, None]
        return P[0] + (P[1] - P[0]) * u, u[:, 0] * d, u[:, 0] * (len(P) - 1)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    m = 12
    t = (np.arange(m) / m)[None, :, None]
    a, b, c, d = (Q[i:len(Q) - 3 + i][:, None, :] for i in range(4))
    C = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
    C = np.vstack([C.reshape(-1, 3), P[-1:]])
    f = np.append((np.arange(len(P) - 1)[:, None] + np.arange(m)[None] / m).ravel(), len(P) - 1)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    k = max(2, int(s[-1] / step) + 1)
    want = np.linspace(0, s[-1], k)
    return np.stack([np.interp(want, s, C[:, j]) for j in range(3)], 1), want, np.interp(want, s, f)


def frames_along(P, up):
    """Tangent (first to last), up made square to it, and side, for each point."""
    T = norm(np.gradient(P, axis=0))
    U = up - (up * T).sum(1, keepdims=True) * T
    U = norm(U)
    V = np.cross(T, U)
    return T, U, V


def tube(S, pts, radii, colour, up=(0, -1, 0), outline=True, sw=1.0, flat=1.0):
    """A tapering round limb (or a horn, a lock of mane): pts (n, 3), radii at each. flat < 1 squashes
    it across `up`'s side, so a lock is a blade and not a carrot."""
    step = 0.62 / S.px
    P, s, f = resample(pts, step * 1.3)
    R = np.interp(f, np.arange(len(radii)), radii)
    U0 = np.broadcast_to(np.asarray(up, dtype=np.float64), P.shape)
    T, U, V = frames_along(P, U0)
    # cap the ends: half a ball at each
    for rad, c, shell in ((R - INN * 0.5 * sw, IX[colour], False), (R + OUT * sw, IX['ol'], True)):
        if shell and not outline:
            continue
        rad = np.maximum(rad, 0.35)
        na = max(10, int(2 * math.pi * rad.max() / step))
        a = np.arange(na) * 2 * math.pi / na
        ca, sa = np.cos(a)[None, :, None], np.sin(a)[None, :, None] * flat
        N = U[:, None, :] * ca + V[:, None, :] * sa
        X = P[:, None, :] + N * rad[:, None, None]
        Nn = norm(U[:, None, :] * ca + V[:, None, :] * np.sin(a)[None, :, None])
        for end, sg in ((0, -1), (-1, 1)):
            r = rad[end]
            nl = max(2, int(r * 1.6 / step))
            la = (np.arange(1, nl + 1) / nl) * math.pi / 2
            cN = (N[end][None] * np.cos(la)[:, None, None] + sg * T[end] * np.sin(la)[:, None, None])
            _put(S, P[end] + cN * r, norm(cN), c, shell)
        _put(S, X, Nn, c, shell)


def _put(S, X, N, c, shell):
    if shell:                            # the outline: only the far half of a slightly fatter shape, so it
        keep = N[..., 2] < 0.12          # shows round the edge and never over the front
        S.add(X[keep], None, c, False)
    else:
        keep = N[..., 2] > -0.15
        cc = np.broadcast_to(np.asarray(c), X.shape[:-1])
        S.add(X[keep], N[keep], cc[keep], True)


# --- the body ------------------------------------------------------------------------------------
BONE = LEN / dragon_r5.BONES
SCALE_ROWS = np.radians([83, 65, 44, 22, 0, -22, -44, -65, -83])
SCALE_AT = [0, 1, 0, 1, 0, 1, 0, 1, 0]


def width(u, chest):
    dragon_r5.CHEST = chest
    return np.array([dragon_r5.width(float(v)) for v in np.atleast_1d(u)])


def skin(s, a, R):
    """Which colour the skin is at arc length s (from the head) and angle a round it (0 the back, +-90
    the flanks, 180 the belly): plates along the belly, rows of scales elsewhere."""
    c = np.full(s.shape, IX['coat'], dtype=np.int16)
    aa = np.abs(a)
    bel = aa > math.radians(99)
    # belly plates: a line across at every bone, bowed towards the tail
    bow = 1.6 * (1 - ((aa - math.radians(140)) / math.radians(41)) ** 2)
    d = (s - bow) % BONE
    c[bel] = IX['belly']
    c[bel & (np.minimum(d, BONE - d) < 0.85) & (s > BONE * 0.6)] = IX['belly_ln']
    # scales: little bows in rows, every other bone, staggered
    for row, st in zip(SCALE_ROWS, SCALE_AT):
        v = (a - row) * R                                 # across, in units
        m = (np.abs(v) < 4.4) & (R > 7) & ~bel
        if not m.any():
            continue
        u = (s[m] - st * BONE - 3.0) % (2 * BONE)
        w = v[m] / 3.7
        edge = 3.6 * (1 - w * w)
        inside = (np.abs(w) < 1) & (u < edge) & (u > 0.0)
        ln = (np.abs(w) < 1.12) & (np.abs(u - edge) < 0.85)
        cm = c[m]
        cm[inside] = IX['scale']
        cm[ln] = IX['coat_dk']
        c[m] = cm
    return c


def body(S, pose):
    P0 = np.asarray(pose['p3'], dtype=np.float64)
    n = len(P0) - 1
    U0 = np.asarray(pose['up'], dtype=np.float64)
    k0 = np.asarray(pose['k'] if pose.get('k') is not None else np.ones(n + 1))
    chest = pose.get('chest', M.NECK / LEN + 0.02)
    step = 0.62 / S.px
    P, s, f = resample(P0, step * 0.58)                              # closer along it: the outside of a bend spreads them
    U = np.stack([np.interp(f, np.arange(n + 1), U0[:, j]) for j in range(3)], 1)
    K = np.interp(f, np.arange(n + 1), k0)
    u = f / n
    T, U, V = frames_along(P, U)
    W = np.interp(u, np.linspace(0, 1, 200), width(np.linspace(0, 1, 200), chest)) * K
    arc = u * LEN                                                    # the pattern sits on the body, however it is drawn
    na = int(2 * math.pi * W.max() / step) + 1
    a = np.arange(na) * 2 * math.pi / na - math.pi
    ca, sa = np.cos(a)[None, :, None], np.sin(a)[None, :, None]
    N = (U[:, None, :] * ca + V[:, None, :] * sa).astype(np.float32)
    R = W - INN
    front = N[..., 2] > -0.15
    X = P[:, None, :].astype(np.float32) + N * R[:, None, None].astype(np.float32)
    ss = np.broadcast_to(arc[:, None], front.shape)[front]
    aa = np.broadcast_to(a[None, :], front.shape)[front]
    rr = np.broadcast_to((W / K)[:, None], front.shape)[front]
    S.add(X[front], N[front], skin(ss, aa, rr))
    back = N[..., 2] < 0.12
    Xo = P[:, None, :].astype(np.float32) + N * (W + OUT)[:, None, None].astype(np.float32)
    S.add(Xo[back], None, IX['ol'], False)
    # the fin down the back: a little flame at every other bone, leaning towards the tail
    for i in range(1, dragon_r5.BONES - 1, 2):
        j = int(np.searchsorted(u, i / dragon_r5.BONES))
        w, kk = W[j], K[j]
        h, b = (10 + w / kk * 0.8) * kk, (10 + w / kk * 0.4) * kk
        t, up = T[j], U[j]
        base = P[j] + up * (w * 0.72)
        d = norm(up + 0.9 * t)
        q = norm(t - (t @ d) * d)
        tip = base + d * h + q * h * 0.12
        mid = base + d * h * 0.5 - q * h * 0.05
        blade(S, base, mid, tip, b / 2, q, np.cross(d, q), 'mane' if i % 4 == 1 else 'mane_dk', kk)
    # the tail's flame
    if not pose.get('no_flame'):
        t, up, v, kk = T[-1], U[-1], V[-1], K[-1]
        fan = pose.get('tuft_dir')
        if fan is not None:                                          # a sprite before; fans across the page still
            v = np.asarray(fan)
        page = norm(np.array([-t[1], t[0], 0.0]) + 1e-6)             # so the flame is seen spread, not on edge
        for ang, side, h, c in ((-50, -4, 30, 'mane_dk'), (50, 4, 28, 'mane_dk'), (-25, -1, 38, 'mane'),
                                (25, 1, 36, 'mane'), (0, 3, 44, 'mane')):
            r = math.radians(ang)
            d = norm(t * math.cos(r) + page * math.sin(r))
            q = norm(np.cross(np.array([0, 0, 1.0]), d) + 1e-6)
            b0 = P[-1] - t * 3 + np.array([0, 0, -side * 0.8 if c == 'mane_dk' else side * 0.6])
            tip = b0 + d * h * kk + q * h * 0.18
            tube(S, [b0, b0 + d * h * 0.3 * kk - q * 1.0, b0 + d * h * 0.68 * kk + q * h * 0.04, tip], [6.5 * kk, 7.2 * kk, 4.2 * kk, 0.4],
                 c, up=q, sw=0.8, flat=0.6)
    return dict(P=P, T=T, U=U, V=V, W=W, K=K, u=u)


def blade(S, base, mid, tip, half, q, side, colour, k):
    """A fin: a curved triangle standing in the body's middle plane, with a little thickness."""
    step = 0.6 / S.px
    h = np.linalg.norm(tip - base)
    nu = max(4, int(h / step))
    u = np.linspace(-0.12, 1.12, nu)[:, None]
    C = (1 - u) ** 2 * base + 2 * u * (1 - u) * (2 * mid - 0.5 * (base + tip)) + u * u * tip
    hw = half * np.clip(1 - u, 0, 1) ** 0.8
    nv = max(5, int(2 * (half + 2) / step))
    v = np.linspace(-1, 1, nv)[None, :] * (half + 2)
    X0 = C[:, None, :] + q * v[..., None]
    inside = (np.abs(v) < hw - 0.5 * k) & (u < 1.0 - 1.6 / h) & (u > -0.1)
    rim = (np.abs(v) < hw + 1.2 * k) & (u < 1.0 + 1.2 / h)
    th = 2.2 * k * np.clip(1 - u, 0.15, 1) * np.sqrt(np.clip(1 - (v / (hw + 1.2)) ** 2, 0.05, 1))
    sg = 1.0 if side[2] >= 0 else -1.0
    for m in (0.0, 0.5, 1.0):                                         # its thickness, so on edge it is a ridge and not nothing
        X = X0 + side * (sg * th * m)[..., None]
        if m == 1.0:
            nn = norm(side * sg + q * (v / half)[..., None] * 0.35 * np.ones_like(u)[..., None])
            S.add(X[inside], nn[inside], IX[colour])
        S.add(X[rim & ~inside], None, IX['ol'], False)
        X = X0 - side * (sg * th * m)[..., None]
        S.add(X[rim], None, IX['ol'], False)


# --- the legs --------------------------------------------------------------------------------------
G = dragon_r5.LEGS


def limb(S, hip, knee, ank, k, far, coat, mane, fwd):
    """An upper leg, a shin, a tuft at the knee and a foot of four clawed toes, all in space."""
    hip, knee, ank = (np.asarray(v, dtype=np.float64) for v in (hip, knee, ank))
    tube(S, [knee, (hip + knee) / 2, hip], [G['knee'] * k, (G['knee'] + G['hip']) / 2 * k * 1.04, G['hip'] * k], coat)
    tube(S, [ank, (ank + knee) / 2, knee], [G['ankle'] * k, (G['ankle'] + G['knee2']) / 2 * k, G['knee2'] * k], coat, sw=0.9)
    u1, u2 = norm(knee - hip), norm(knee - ank)
    out = norm(u1 + u2 + 1e-6)
    for d, h in ((out - 0.4 * u2, 15), (out + 0.3 * u1, 12)):
        d = norm(d)
        q = norm(np.cross(d, [0, 0, 1.0]) + 1e-6)
        tube(S, [knee + d * 3 * k, knee + d * h * 0.55 * k, knee + d * h * k + q * h * 0.2 * k], [4.6 * k, 3.4 * k, 0.4], mane, sw=0.7, flat=0.6)
    d = norm(ank - knee)
    fwd = np.asarray(fwd, dtype=np.float64)
    toe = norm(fwd * 0.75 + d * 0.65)                                 # the toes point the way it is going, and down
    across = norm(np.cross(toe, [0, -1.0, 0.0]) + np.array([1e-6, 0, 0]))
    page = norm(np.array([-toe[1], toe[0], 0.0]) + 1e-6)
    across = norm(across * 0.6 + page * 0.8)                          # fanned part across the page, so all four are seen
    for a in (-1.5, -0.5, 0.5, 1.5):
        tip = ank + (toe * (9.5 - abs(a) * 1.4) + across * a * 3.9) * k
        claw = tip + (toe * 6.5 + d * 2.5 + across * a * 0.8) * k
        tube(S, [tip - toe * 1.0, (tip + claw) / 2 + d * -0.8 * k, claw], [2.7 * k, 1.8 * k, 0.3], 'claw', sw=0.65)
        tube(S, [ank, tip], [3.6 * k, 2.8 * k], coat, sw=0.75)


def legs(S, pose, B):
    """Legs from the pose: ('angles', where, a1, a2, side, hip_off, k): two angles on the page, as the flat
    studies have them, the hip on its own flank; or ('foot', where, side, foot, bend): the foot's place in
    space, the leg bent to reach it."""
    for n_, L in enumerate(pose.get('legs3', [])):
        S.part = 10 * (n_ + 1)
        s = L[1]
        j = min(len(B['u']) - 1, int(np.searchsorted(B['u'], s)))
        P, T, U, V, W, K = (B[q][j] for q in 'PTUVWK')
        fwd = -T
        if L[0] == 'angles':
            _, _, a1, a2, side, hf, kl = L
            sd = V if (V[2] >= 0) == (side > 0) else -V               # +1: the flank towards us
            hip = P + U * (W * hf) + sd * W * 0.62
            r1, r2 = math.radians(a1), math.radians(a2)
            knee = hip + np.array([math.sin(r1), math.cos(r1), 0]) * G['thigh'] * kl + sd * 3 * kl
            ank = knee + np.array([math.sin(r2), math.cos(r2), 0]) * G['shin'] * kl - sd * 2 * kl
            far = side < 0
        elif L[0] == 'local':                                         # (hip, knee, ankle) in the body's own axes
            q = L[3]
            hip, knee, ank = (P + (fwd * v[0] + U * v[1] + V * v[2]) * K for v in q)
            kl, far = K, (V * L[2])[2] < -0.12
        else:
            _, _, side, foot, bend = L[:5]
            kl = L[5] if len(L) > 5 else K
            sd = V * side
            hip = P - U * (W * 0.22) + sd * W * 0.62
            foot = np.asarray(foot, dtype=np.float64)
            L1, L2 = G['thigh'] * kl, G['shin'] * kl
            v = foot - hip
            d = np.linalg.norm(v)
            if d > L1 + L2 - 0.4:
                foot = hip + v / d * (L1 + L2 - 0.4)
                v, d = foot - hip, L1 + L2 - 0.4
            d = max(d, abs(L1 - L2) + 1.0)
            v = norm(v)
            pole = fwd * bend + sd * 0.35
            pole = norm(pole - (pole @ v) * v)
            ca = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
            knee = hip + v * L1 * ca + pole * L1 * math.sqrt(max(0.0, 1 - ca * ca))
            ank = foot
            far = sd[2] < 0
        limb(S, hip, knee, ank, kl, far, 'coat_dk' if far else 'coat', 'mane_dk' if far else 'mane', fwd)


# --- drawing the solids -------------------------------------------------------------------------------
def raster(S, cam, w, h):
    """The nearest point at each pixel: (depth, colour index, how it is lit, normals), w x h pixels, the
    camera's place at the middle."""
    P, N = np.concatenate(S.p), np.concatenate(S.n)
    c, lit, ids = np.concatenate(S.c), np.concatenate(S.lit), np.concatenate(S.id)
    x = np.floor((P[:, 0] - cam[0]) * S.px + w / 2).astype(np.int32)
    y = np.floor((P[:, 1] - cam[1]) * S.px + h / 2).astype(np.int32)
    ok = (x >= 0) & (x < w) & (y >= 0) & (y < h)
    idx, z = (y * w + x)[ok], P[ok, 2]
    order = np.argsort(z, kind='stable')
    who = np.full(w * h, -1, dtype=np.int32)
    who[idx[order]] = np.nonzero(ok)[0][order].astype(np.int32)
    hit = who >= 0
    depth = np.full(w * h, -1e9, dtype=np.float32)
    depth[hit] = P[who[hit], 2]
    col = np.zeros(w * h, dtype=np.int16)
    col[hit] = c[who[hit]]
    lam = np.zeros(w * h, dtype=np.float32)
    lam[hit] = N[who[hit]] @ LIGHT.astype(np.float32)
    lt = np.zeros(w * h, dtype=bool)
    lt[hit] = lit[who[hit]]
    part = np.zeros(w * h, dtype=np.int16)
    part[hit] = ids[who[hit]]
    part, dd, ink = part.reshape(h, w), depth.reshape(h, w), np.zeros((h, w), dtype=bool)
    r = max(1, round(1.5 * S.px))
    for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r), (r * 7 // 10, r * 7 // 10), (-r * 7 // 10, r * 7 // 10),
                   (r * 7 // 10, -r * 7 // 10), (-r * 7 // 10, -r * 7 // 10)):
        q, e = shifted(part, dx, dy, -1), shifted(dd, dx, dy, -1e9)
        ink |= (q >= 0) & (e > -1e8) & (q != part) & (q // 10 != part // 10) & (e > dd - 1.0) & (dd > -1e8)   # on the one behind
    ink = (ink & hit.reshape(h, w)).ravel()
    col[ink] = IX['ol']
    lt[ink] = False
    return tuple(a.reshape(h, w) for a in (depth, col, lam, lt, hit))


def shifted(a, dx, dy, fill):
    out = np.full_like(a, fill)
    h, w = a.shape
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = a[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return out


def cast(depth, px):
    """The depth that would throw a shadow on each pixel: the nearest thing up and to the left of it."""
    best = depth
    for k in (0.35, 0.7, 1.0):
        best = np.maximum(best, shifted(depth, round(CAST[0] * k * px), round(CAST[1] * k * px), -1e9))
    return best


# --- the pictures: head, clouds and effects, drawn as SVG -------------------------------------------------
def render_svgs(jobs):
    """[(svg text, w, h)] -> images. Drawn once each: kept by what is in them (clouds, props and faces repeat)."""
    os.makedirs(CACHE, exist_ok=True)
    out, todo = [], {}
    for s in jobs:
        f = os.path.join(CACHE, hashlib.sha1(s.encode()).hexdigest()[:20] + '.png').replace('\\', '/')
        out.append(f)
        if not os.path.exists(f):
            todo[f] = s
    if todo:
        tmp = tempfile.mkdtemp(prefix='d3d-')
        lst = []
        for i, (f, s) in enumerate(todo.items()):
            sp = f'{tmp}/{i}.svg'.replace('\\', '/')
            with open(sp, 'w') as fh:
                fh.write(s)
            lst.append((sp, f'{tmp}/{i}.png'.replace('\\', '/'), f))
        with open(tmp + '/list.txt', 'w') as fh:
            fh.write('\n'.join(f'{a}|{b}' for a, b, _ in lst) + '\n')
        subprocess.run([GODOT, '--headless', '--log-file', tmp + '/log.txt', '-s', HERE + '/render.gd', '--', tmp + '/list.txt', '1.0'],
                       check=True, capture_output=True)
        for a, b, f in lst:
            try:
                os.replace(b, f)
            except OSError:                                    # another run has just put the same picture there
                if not os.path.exists(f):
                    raise
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    return out


class Sprite:
    """A picture standing at a depth: its SVG (in units about its own middle), where it is, half its size."""

    def __init__(self, z, x, y, body, hw, hh, shade=0.0, order=0, cast=False):
        self.z, self.x, self.y, self.body, self.hw, self.hh = z, x, y, body, hw, hh
        self.shade, self.order, self.cast = shade, order, cast      # shade: takes the dragon's shadow; cast: throws one

    def svg(self, px):
        w, h = 2 * math.ceil(self.hw * px), 2 * math.ceil(self.hh * px)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
                f'<g transform="translate({w / 2:.1f} {h / 2:.1f}) scale({px:.5f})">{self.body}</g></svg>')


# --- the head, standing in space ------------------------------------------------------------------------
import dragon_head as H                                                    # noqa: E402  (it uses the helpers above)


# --- a frame ---------------------------------------------------------------------------------------------
def sprites_of(pose, colour):
    p = OPTIONS[colour]
    out = []
    out.append(H.head_sprite(pose, p))
    for it in pose.get('items', []):
        kind, x, y, k, op, z = it[:6]
        spec = it[6] if len(it) > 6 else None
        if op <= 0.02:
            continue
        if kind == 'cloud':
            M.QUEUE.insert(0, dict(spec or dict(g=0.08, scale=1.0, spread=0.0, presses=[])))
            body_ = dragon_r5.cloud(0, 0, k, op, p)
        else:
            body_ = dragon_r5.wisp(0, 0, k, p, op)
        kk = k * 1.45
        out.append(Sprite(z, x, y, body_, 62 * kk, 44 * kk, shade=1.0, order=-5))
    for i, (x, y, z, s, *r) in enumerate(pose.get('fx', [])):
        rr = r[0] if r else 110
        out.append(Sprite(z, x, y, s, rr, rr, order=3 + i * 0.01))
    return out


class Frame:
    """A pose worked out once; then coloured for each colour."""

    def __init__(self, pose, cam, px, w, h):
        self.pose, self.cam, self.px, self.w, self.h = pose, cam, px * SS, w * SS, h * SS
        S = Splats(self.px)
        B = body(S, pose)
        legs(S, pose, B)
        for n_, (pts, radii, c) in enumerate(pose.get('tubes', [])):      # other solid things: a rope of smoke
            S.part = 100 + 10 * n_
            tube(S, pts, radii, c)
        self.depth, self.col, self.lam, self.lit, self.hit = raster(S, cam, self.w, self.h)

    def svgs(self, colour):
        sp = sprites_of(self.pose, colour)
        return sp, [s.svg(self.px) for s in sp]

    def paint(self, colour, sprites, files, layer=None):
        """RGBA at the game's size. layer 'far' or 'near': only what is behind or in front of z = 0."""
        pal = palette(OPTIONS[colour])
        w, h, px = self.w, self.h, self.px
        rows = []
        for s, f in zip(sprites, files):
            im = np.asarray(Image.open(f).convert('RGBA'), dtype=np.float32)
            x0 = round((s.x - self.cam[0]) * px + w / 2 - im.shape[1] / 2)
            y0 = round((s.y - self.cam[1]) * px + h / 2 - im.shape[0] / 2)
            a, b = max(0, x0), max(0, y0)
            c, d = min(w, x0 + im.shape[1]), min(h, y0 + im.shape[0])
            if a >= c or b >= d:
                continue
            rows.append((s, (slice(b, d), slice(a, c)), im[b - y0:d - y0, a - x0:c - x0]))
        depth = self.depth
        # what throws shadows: the solids, and the head
        block = depth.copy()
        for s, at, im in rows:
            if s.cast:
                m = im[..., 3] > 128
                block[at][m] = np.maximum(block[at][m], s.z)
        shade_d = cast(block, px)
        rgbc = pal[self.col]
        dk = shaded(OPTIONS[colour])[self.col]
        dark = np.clip((0.02 - self.lam) * 7 + 0.5, 0, 1)
        inn = np.clip((shade_d - depth - CAST_GAP) / 3.0, 0, 1)
        dark = np.maximum(dark, inn) * (self.lit | (inn > 0.5))
        fade = np.clip(-(depth - self.pose.get('z0', 0.0)) / FOG_DEPTH, 0, 1) * FOG
        gl = np.clip((self.lam - 0.93) * 22, 0, 1) * self.lit * (1 - dark) * 0.30
        rgbc = rgbc + (dk - rgbc) * dark[..., None]
        rgbc = rgbc * (1 - fade[..., None] * np.array([1.0, 0.92, 0.7], np.float32)) + gl[..., None] * (255 - rgbc)
        out = np.zeros((h, w, 4), dtype=np.float32)                    # premultiplied
        rows.sort(key=lambda r: (r[0].z, r[0].order))
        want = (lambda z: True) if layer is None else (lambda z: z >= 0) if layer == 'near' else (lambda z: z < 0)
        hit = self.hit if layer is None else self.hit & ((depth >= 0) if layer == 'near' else (depth < 0))
        solid = np.where(hit, depth, -1e9)
        done = np.zeros((h, w), dtype=bool)

        def over(at, col, a):
            o = out[at]
            o[..., :3] = o[..., :3] * (1 - a[..., None]) + col * a[..., None]
            o[..., 3] = o[..., 3] * (1 - a) + a
        for s, at, im in rows + [(None, None, None)]:                  # back to front, the solids slipped in between
            z = 1e8 if s is None else s.z
            full = at if at is not None else (slice(0, h), slice(0, w))
            m = (solid[full] > -1e8) & (solid[full] < z) & ~done[full]
            if m.any():
                o = out[full]
                o[m] = np.concatenate([rgbc[full][m], np.ones((int(m.sum()), 1), np.float32)], 1)
                done[full] |= m
            if s is None or not want(s.z):
                continue
            a = im[..., 3] / 255.0
            col = im[..., :3]
            if s.shade:
                sh = np.clip((shade_d[at] - s.z - CAST_GAP * 0.5) / 4.0, 0, 1)[..., None] * s.shade
                col = col * (1 - sh * np.array([0.24, 0.23, 0.13], np.float32))
            over(at, col, a)
        # shrink: average each SS x SS block of the premultiplied picture
        q = out.reshape(h // SS, SS, w // SS, SS, 4).mean((1, 3))
        al = q[..., 3:4]
        rgb_ = np.where(al > 0, q[..., :3] / np.maximum(al, 1e-6), 0)
        return Image.fromarray(np.concatenate([np.clip(rgb_, 0, 255), al * 255], 2).round().astype(np.uint8), 'RGBA')


def pictures(shots, colours=('A',), layers=(None,)):
    """[(pose, camera, px, w, h)] -> [{(colour, layer): image}]: all their SVGs drawn in one go, then the solids a
    frame at a time (a frame's working takes a lot of memory)."""
    todo = [[(c, sprites_of(ps, c)) for c in colours] for ps, *_ in shots]
    files = iter(render_svgs([q.svg(px * SS) for (_, _, px, _, _), cs in zip(shots, todo) for _, sp in cs for q in sp]))
    out = []
    for shot, cs in zip(shots, todo):
        fr, got = Frame(*shot), {}
        for c, sp in cs:
            mine = [next(files) for _ in sp]
            for ly in layers:
                got[c, ly] = fr.paint(c, sp, mine, ly)
        out.append(got)
    return out


# --- the flat studies' poses, taken into space ---------------------------------------------------------------
def from_study(pose, z_scale=1.0, pitch=PITCH):
    """A pose as the studies make them (keys, or points already projected from 3D, with a roll at each) as a
    pose here. A flat one is seen from a little above: its back turns towards us where it lies level."""
    z_scale = pose.get('z_scale', z_scale)
    dragon_r5.CHEST = pose.get('chest')
    flat = not pose.get('pts')
    if flat:
        pts = dragon_r5.spine(pose['keys'])
        x0, y0, kk = dragon_r5.spine.last
        P = np.array([(x / kk + x0, y / kk + y0, z * z_scale) for x, y, z in pts])
        K = np.full(len(P), 1.0 / kk)
        if abs(kk - 1) < 0.02:
            K[:] = 1.0
    else:
        kk = pose.get('pts_k', 1.0)
        x0, y0 = pose['pts'][0][0], pose['pts'][0][1]
        P = np.array([(x, y, z * z_scale) for x, y, z in pose['pts']])
        K = np.asarray(pose['wk'], dtype=np.float64)
    T = norm(np.gradient(P, axis=0))
    pg = norm(np.stack([T[:, 0], T[:, 1], np.zeros(len(P))], 1) + 1e-9)
    nb = np.stack([-pg[:, 1], pg[:, 0], np.zeros(len(P))], 1)            # the back's side, on the page
    r = np.asarray(pose.get('roll') if pose.get('roll') is not None else np.zeros(len(P)), dtype=np.float64)
    U = nb * np.cos(r)[:, None] + np.array([0, 0, 1.0]) * np.sin(r)[:, None]
    if flat or pose.get('flat_view'):                                    # tipped towards us at the top
        c, q = math.cos(pitch), math.sin(pitch)
        U = np.stack([U[:, 0], U[:, 1] * c + U[:, 2] * q, U[:, 2] * c - U[:, 1] * q], 1)
    out = dict(p3=P, up=U, k=K, chest=pose.get('chest', M.NECK / LEN + 0.02), legs3=[])
    n = len(P) - 1
    if pose.get('ik') is not None:
        for L in pose['ik']:
            kl = L[6] if len(L) > 6 else 1.0
            out['legs3'].append(('angles', L[0], L[1], L[2], L[3], (-0.4 if L[3] > 0 else -0.15) * (1 if L[5] <= 0 else -1), kl))
    # the head: which way it faces (yaw) and how it is tipped, as the study drew it
    t0 = (P[0][:2] - P[1][:2])
    t0 = t0 / max(1e-9, np.linalg.norm(t0))
    left = t0[0] < 0
    ha = max(-45, min(45, math.degrees(math.atan2(t0[1], abs(t0[0]))) * pose.get('tilt', 0.2))) + pose.get('nod', 6)
    f = norm((P[0] - P[min(3, n)])[None])[0]
    yaw = 0.0
    if not flat:
        yaw = math.degrees(math.asin(max(-1, min(1, f[2])))) if abs(f[2]) > 0.15 else 0.0
        yaw *= pose.get('yaw_k', 1.0)
    out['head'] = dict(at=P[0], yaw=pose['head_yaw'] if 'head_yaw' in pose else (180 - yaw) if left else yaw, pitch=ha, k=pose.get('head_k', 1.0),
                       z=P[0][2] + pose.get('head_dz', 14.0) + pose.get('head_z', 0.0), mouth=pose.get('mouth'),
                       sleep=pose.get('sleep', False), pose=pose)
    items = []
    for it in pose.get('items', []):
        spec = M.QUEUE.pop(0) if it[0] == 'cloud' and M.QUEUE else None
        items.append(it[:5] + (it[5] * z_scale if abs(z_scale - 1) > 1e-6 else it[5], spec))
    out['items'] = items
    out['fx'] = [(x, y, z * z_scale + (20 if z >= 2 else 0), s) for x, y, z, s in pose.get('fx', [])]
    out['no_flame'] = pose.get('no_flame')
    return out
