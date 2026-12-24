"""The tools the dragon's moves are made with (dragon_moves.py, dragon_wall.py,
dragon_together.py).

A move is a track: a line through space that starts as one pose's curve (tail
to head), carries on from the head through the move, and ends as another
pose's curve. The body slides along it, so every part passes where the head
went: nothing can jump, stretch or cut a corner, and a move's first and last
frames are exactly the poses the clips either side of it use.

Space and units are dragon3d.py's: x right, y down, z towards us; the body is
420 long. Each move is a function of time in seconds, drawn at any frame rate.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon3d as D
import dragon_acts as A
import dragon_clips as C
import dragon_motion as M
import dragon_r5
from dragon3d import norm

LEN, NECK = M.LEN, M.NECK
N = dragon_r5.BONES
BONE = LEN / N
SI = np.arange(N + 1) * BONE                     # each point's distance from the head
UPV = np.array([0.0, -math.cos(D.PITCH), math.sin(D.PITCH)])   # up, seen from a little above


def V3(*a):
    return np.array(a, dtype=np.float64)


# --- time ------------------------------------------------------------------------------------------
def sm(v):
    v = np.clip(v, 0.0, 1.0)
    return v * v * (3 - 2 * v)


def win(t, a, b, r=0.2):
    """0 outside a..b, 1 inside, easing in and out over r."""
    return float(sm((t - a) / r) * sm((b - t) / r))


def pulse(t, at, w):
    return float(sm(1 - abs(t - at) / w))


def pchip(ts, vs):
    """A smooth curve through (time, value) that never overshoots; still at both ends unless told a speed."""
    ts, vs = np.asarray(ts, float), np.asarray(vs, float)
    h, d = np.diff(ts), np.diff(vs) / np.diff(ts)
    m = np.zeros(len(ts))
    for i in range(1, len(ts) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(t, v0=None, v1=None):
        mm = m.copy()
        if v0 is not None:
            mm[0] = v0
        if v1 is not None:
            mm[-1] = v1
        t = min(max(t, ts[0]), ts[-1])
        i = max(0, min(len(h) - 1, int(np.searchsorted(ts, t, 'right')) - 1))
        u = (t - ts[i]) / h[i]
        return float((1 + 2 * u) * (1 - u) ** 2 * vs[i] + u * (1 - u) ** 2 * h[i] * mm[i]
                     + u * u * (3 - 2 * u) * vs[i + 1] + u * u * (u - 1) * h[i] * mm[i + 1])
    return f


def keyed(t, *marks):
    return pchip([m[0] for m in marks], [m[1] for m in marks])(t)


def pop(t):
    """A cloud's size as it pops up over t 0..1: past its size and back."""
    t = min(1.0, max(0.0, t))
    return max(0.04, 1 + 2.9 * (t - 1) ** 3 + 1.9 * (t - 1) ** 2)


# --- tracks -------------------------------------------------------------------------------------
class Track:
    """A line through space with an up along it. Built tail first; then sampled by distance."""

    def __init__(self, p, up):
        self.P, self.U = [np.asarray(p, float)], [np.asarray(up, float)]

    def end(self):
        P = self.P[-1] if len(self.P[-1]) >= 3 else np.concatenate(self.P[-2:])
        return P[-1], norm(P[-1] - P[-3]), self.U[-1][-1]

    def length(self):
        P = np.concatenate(self.P)
        return float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())

    def add(self, p, up):
        self.P.append(np.asarray(p, float))
        self.U.append(np.asarray(up, float))
        return self

    def to(self, p1, d1, up1, k=0.42, k1=None):
        """A smooth curve on to p1, arriving in direction d1."""
        p0, d0, u0 = self.end()
        p1, d1 = np.asarray(p1, float), norm(np.asarray(d1, float))
        L = np.linalg.norm(p1 - p0)
        n = max(8, int(L))
        t = np.linspace(0, 1, n + 1)[1:, None]
        b1, b2 = p0 + d0 * L * k, p1 - d1 * L * (k1 or k)
        q = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * b1 + 3 * (1 - t) * t * t * b2 + t ** 3 * p1
        g = sm(t)
        return self.add(q, norm(u0 * (1 - g) + np.asarray(up1, float) * g))

    def done(self):
        P, U = np.concatenate(self.P), np.concatenate(self.U)
        keep = np.concatenate([[True], np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6])
        P, U = P[keep], U[keep]
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        self.L = float(s[-1])
        self.x = np.linspace(0, self.L, int(self.L) + 2)
        self.p = np.stack([np.interp(self.x, s, P[:, j]) for j in range(3)], 1)
        self.u = np.stack([np.interp(self.x, s, U[:, j]) for j in range(3)], 1)
        return self

    def soften(self, a, b, k=14.0):
        """Round off the joins between arcs a and b, leaving the rest as it is."""
        w = np.clip(np.minimum((self.x - a) / (3 * k), (b - self.x) / (3 * k)), 0, 1)[:, None]
        r = np.arange(-int(3 * k), int(3 * k) + 1)
        g = np.exp(-0.5 * (r / k) ** 2)
        g /= g.sum()
        for name in ('p', 'u'):
            v = getattr(self, name)
            q = np.stack([np.convolve(np.pad(v[:, j], len(r) // 2, mode='edge'), g, 'valid') for j in range(3)], 1)
            setattr(self, name, v + (q - v) * sm(w))
        return self

    def at(self, s):
        s = np.atleast_1d(np.asarray(s, float))
        p = np.stack([np.interp(s, self.x, self.p[:, j]) for j in range(3)], 1)
        u = np.stack([np.interp(s, self.x, self.u[:, j]) for j in range(3)], 1)
        return p, norm(u)

    def body(self, S, si=None):
        """The spine (head first) and its ups with the head at arc S. si: how far each point is behind the head."""
        return self.at(S - (SI if si is None else si))


def tr_len(P):
    return float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())


# --- bending a body ----------------------------------------------------------------------------------
def anchored(P, d2, a):
    """Bones with new directions, every length kept, walked out both ways from point a, which stays put."""
    out = np.zeros_like(P)
    L = np.linalg.norm(np.diff(P, axis=0), axis=1)
    out[a] = P[a]
    for i in range(a, len(P) - 1):
        out[i + 1] = out[i] + d2[i] * L[i]
    for i in range(a - 1, -1, -1):
        out[i] = out[i + 1] - d2[i] * L[i]
    return out


def walkbones(p0, dirs):
    return np.concatenate([[p0], p0 + np.cumsum(dirs * BONE, axis=0)])


def turn_to(a, b, g):
    """Direction a turned g of the way to b, round the shorter way."""
    c = float(np.clip(a @ b, -1, 1))
    om = math.acos(c)
    if om < 1e-4:
        return norm(a + (b - a) * g)
    if om > math.pi - 0.05:
        k = norm(np.cross(a, V3(0, 0, 1)) + 1e-6)
        return a * math.cos(om * g) + np.cross(k, a) * math.sin(om * g)
    return (a * math.sin((1 - g) * om) + b * math.sin(g * om)) / math.sin(om)


def pitched(d, a):
    """A bone turned by a on the page."""
    c, s = math.cos(a), math.sin(a)
    return V3(d[0] * c - d[1] * s, d[0] * s + d[1] * c, d[2])


def rotate(v, k, a):
    c, s = math.cos(a), math.sin(a)
    return v * c + np.cross(k, v) * s + np.outer(v @ k, k) * (1 - c)


def settle_tail(P, U, w, frm, to_p, to_u, lag=0.35):
    """The end of the body going from where the track left it to another pose's shape, from point frm on,
    the tip last. w 0..1; at 1 it is that pose's exactly."""
    if w <= 0:
        return P, U
    d, e = norm(np.diff(P, axis=0)), norm(np.diff(to_p, axis=0))
    n = len(d)
    dd = d.copy()
    for i in range(frm, n):
        u = (i - frm) / max(1, n - 1 - frm)
        dd[i] = turn_to(d[i], e[i], float(sm((1 + lag) * w - lag * u)))
    ix = np.arange(n + 1)
    g = (sm((1 + lag) * w - lag * np.clip((ix - frm) / max(1, n - frm), 0, 1)) * (ix >= frm))[:, None]
    return anchored(P, dd, frm), norm(U * (1 - g) + to_u * g)


def tail_wag(P, a, n=9):
    """The last n bones swung by a (radians at the tip) on the page."""
    if abs(a) < 1e-4:
        return P
    d = norm(np.diff(P, axis=0))
    for j in range(n):
        i = len(d) - n + j
        d[i] = pitched(d[i], a * ((j + 1) / n) ** 1.5)
    return anchored(P, d, 0)


def reach_tail(P, goal, w, n=13):
    """The tail's last n bones bent so its tip gets to goal."""
    Q = P.copy()
    for _ in range(14):                                    # a few passes, each bone taking its share
        for j in range(n):
            i = len(Q) - 2 - j
            a, b = norm(Q[-1] - Q[i] + 1e-9), norm(goal - Q[i] + 1e-9)
            ax = np.cross(a, b)
            ln = np.linalg.norm(ax)
            if ln < 1e-6:
                continue
            Q[i + 1:] = Q[i] + rotate(Q[i + 1:] - Q[i], ax / ln, math.atan2(ln, float(a @ b)) * (0.16 * (1 - j / n) + 0.05))
    d, e = norm(np.diff(P, axis=0)), norm(np.diff(Q, axis=0))
    return anchored(P, np.stack([turn_to(a, b, w) for a, b in zip(d, e)]), 0)


def lift_neck(P, aim, w, n=8):
    """The first n bones turned towards the direction aim, the head end most: it looks where it is going."""
    if w <= 1e-4:
        return P
    d = norm(np.diff(P, axis=0))
    for i in range(n):
        d[i] = turn_to(d[i], -norm(aim), w * (1 - i / n) ** 1.2)
    return anchored(P, d, n)


def body_up(P, base=UPV):
    T = norm(np.gradient(P, axis=0))
    return norm(base - (T @ base)[:, None] * T)


# --- poses to start from and end on -----------------------------------------------------------------
def study(fn, *a):
    """A study's pose, in space, its clouds with it."""
    M.QUEUE.clear()
    ps = fn(*a)
    out = D.from_study(ps[0] if isinstance(ps, tuple) else ps)
    M.QUEUE.clear()
    return out


def frame_at(pose, s):
    """The body's place and axes (towards the head, back, flank) at s (0 the head .. 1 the tail)."""
    P, U = np.asarray(pose['p3'], float), np.asarray(pose['up'], float)
    f = s * (len(P) - 1)
    i = min(int(f), len(P) - 2)
    g = f - i
    T = norm(P[min(i + 2, len(P) - 1)] * g + P[i + 1] * (1 - g) - (P[max(0, i - 1)] * (1 - g) + P[i] * g))
    p, u = P[i] + (P[i + 1] - P[i]) * g, U[i] + (U[i + 1] - U[i]) * g
    u = norm(u - (u @ T) * T)
    return p, -T, u, np.cross(T, u)


def w_at(s):
    return float(D.width(s, NECK / LEN + 0.02)[0])


LEG_S = {leg: (NECK + u) / LEN for leg, (u, side) in M.LEGS.items()}
LEG_SIDE = {leg: side for leg, (u, side) in M.LEGS.items()}
LEGNAMES = list(M.LEGS)
TH, SH = dragon_r5.LEGS['thigh'], dragon_r5.LEGS['shin']


def legs_local(pose):
    """A study pose's legs in the body's own axes: {leg: (hip, knee, ankle)}, so moves can start from them."""
    out = {}
    for leg, L in zip(LEGNAMES, pose['legs3']):
        _, s, a1, a2, side, hf, kl = L
        p, F, U, V = frame_at(pose, s)
        w = w_at(s)
        sd = V if (V[2] >= 0) == (side > 0) else -V
        hip = p + U * w * hf + sd * w * 0.62
        r1, r2 = math.radians(a1), math.radians(a2)
        knee = hip + V3(math.sin(r1), math.cos(r1), 0) * TH * kl + sd * 3 * kl
        ank = knee + V3(math.sin(r2), math.cos(r2), 0) * SH * kl - sd * 2 * kl
        q = np.stack([hip, knee, ank]) - p
        out[leg] = np.stack([q @ F, q @ U, q @ V], 1)
    return out


def hip_of(leg, spread=0.62):
    w = w_at(LEG_S[leg])
    return V3(0, -0.22 * w, LEG_SIDE[leg] * spread * w)


def bend_leg(hip, foot, pole):
    v = foot - hip
    d = np.linalg.norm(v)
    top = TH + SH - 0.5
    if d > top:
        foot, d = hip + v / d * top, top
        v = foot - hip
    d = max(d, 6.0)
    v = norm(v)
    pole = norm(pole - (pole @ v) * v + 1e-9)
    ca = (TH * TH + d * d - SH * SH) / (2 * TH * d)
    return np.stack([hip, hip + v * TH * ca + pole * TH * math.sqrt(max(0.0, 1 - ca * ca)), foot])


def flying_leg(leg, ph):
    """A leg in the air, in the body's own axes: trailing back and paddling slowly."""
    side, front = LEG_SIDE[leg], leg.startswith('front')
    q = ph + {'front near': 0.0, 'front far': 2.4, 'hind near': 3.6, 'hind far': 0.9}[leg]
    hip = hip_of(leg)
    foot = hip + V3((-13 if front else -26) + 11 * math.sin(q), -25 + 5 * math.cos(q), side * (8 + 3 * math.sin(q)))
    return bend_leg(hip, foot, V3(1.0 if front else -0.6, 0.0, side * 0.35))


def flail(leg, ph):
    side, front = LEG_SIDE[leg], leg.startswith('front')
    q = ph + LEGNAMES.index(leg) * 1.7
    hip = hip_of(leg)
    foot = hip + V3((20 if front else -20) + 18 * math.sin(q), -28 + 8 * math.cos(q), side * (16 + 5 * math.sin(q)))
    return bend_leg(hip, foot, V3(1.0 if front else -0.8, 0.0, side * 0.6))


def tucked_leg(leg):
    side, front = LEG_SIDE[leg], leg.startswith('front')
    hip = hip_of(leg, 0.55)
    return bend_leg(hip, hip + (V3(20, -13, side * 7) if front else V3(12, -10, side * 8)), V3(0.6 if front else -0.8, 0.2, side * 0.5))


def ground_leg(leg, tr, S, lam=46.0, surf=25.0, lift=13.0):
    """A leg walking on whatever the track runs along (a cloud, a wall), its foot planted on one spot while it
    bears weight: (hip, knee, ankle) in space, the ankle surf below the middle of the body."""
    side, front = LEG_SIDE[leg], leg.startswith('front')
    s = LEG_S[leg]
    w = w_at(s)
    h = S - s * LEN
    ph0 = {'front near': 0.0, 'front far': 0.5, 'hind near': 0.55, 'hind far': 0.05}[leg]
    k = math.floor(h / lam + ph0)
    f = h / lam + ph0 - k                                         # 0..0.62 on the ground, then it swings
    down = 0.62

    def plant(n):
        return (n + down / 2 - ph0) * lam + (6 if front else -4)
    a = plant(k) if f < down else plant(k) + (plant(k + 1) - plant(k)) * float(sm((f - down) / (1 - down)))
    up = 0.0 if f < down else math.sin(math.pi * (f - down) / (1 - down)) * lift
    p, u = tr.at([a, a + 1])
    t = norm(p[1] - p[0])
    u = norm(u[0] - (u[0] @ t) * t)
    foot = p[0] - u * (surf - up) + np.cross(-t, u) * side * (w * 0.62 + 5)
    hp, hu = tr.at([h, h + 1])
    ht = norm(hp[1] - hp[0])
    hu = norm(hu[0] - (hu[0] @ ht) * ht)
    hv = np.cross(-ht, hu)
    hip = hp[0] - hu * 0.22 * w + hv * side * 0.62 * w
    return bend_leg(hip, foot, ht * (1.0 if front else -0.7) + hv * side * 0.3)


def to_local(P, U, leg, pts):
    p, F, u, V = frame_at(dict(p3=P, up=U), LEG_S[leg])
    q = pts - p
    out = np.stack([q @ F, q @ u, q @ V], 1)
    out[1, 1], out[2, 1] = min(out[1, 1], 2.0), min(out[2, 1], -9.0)      # never folded up over its own back
    return out


def mixlegs(a, b, w):
    """Between two sets of legs; w one number, or one per leg."""
    return {leg: a[leg] + (b[leg] - a[leg]) * (w[leg] if isinstance(w, dict) else w) for leg in LEGNAMES}


# --- faces, heads, clouds, poses ----------------------------------------------------------------------
def look_of(P):
    """The head's (yaw, pitch) from the way the front of the neck points."""
    f = norm(P[0] - P[2])
    return math.degrees(math.atan2(f[2], f[0])) % 360, math.degrees(math.atan2(f[1], math.hypot(f[0], f[2])))


def near_turn(a, b):
    """a plus whole turns, as near b as it can be."""
    return a + round((b - a) / 360) * 360


def face(**k):
    out = dict(jaw=2.0, tongue=0.0, flick=0.0, blink=0.0, look=0.0)
    out.update(k)
    return out


def mixface(a, b, g):
    return {k: a.get(k, 0.0) + (b.get(k, 0.0) - a.get(k, 0.0)) * g for k in set(a) | set(b)}


def mouth_at(P, yaw, pitch, fwd=66.0, down=11.0):
    """Where its jaws meet, in space."""
    p, y = math.radians(pitch), math.radians(yaw)
    xr, yr = (fwd * math.cos(p) - down * math.sin(p)) * 1.15, (fwd * math.sin(p) + down * math.cos(p)) * 1.15
    return P[0] + V3(xr * math.cos(y), yr + 0.30 * xr * max(0, math.sin(y)), xr * math.sin(y))


REST = study(C.sit_pose, 0)
REST_LEGS = legs_local(REST)
REST_P, REST_U = np.asarray(REST['p3']), np.asarray(REST['up'])
SIR = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(REST_P, axis=0), axis=1))])   # the rest's points along its curve
LR = float(SIR[-1])                              # (a touch over LEN: it goes back round the cloud as well)
REST_FACE = dict(REST['head']['mouth'])
REST_PITCH = REST['head']['pitch']
CLOUD = REST['items'][0]


def cloud(x=None, y=None, k=None, op=1.0, g=0.08, spread=0.0, scale=1.0, z=-9.0):
    return ('cloud', CLOUD[1] if x is None else x, CLOUD[2] if y is None else y, CLOUD[3] if k is None else k,
            round(float(op), 3), z, dict(g=g, scale=scale, spread=spread, presses=[]))


def unkink(P, most=30.0):
    """No joint may bend more than this: any that does shares its bend with its neighbours until none is over."""
    d = norm(np.diff(P, axis=0))
    lim = math.cos(math.radians(most))
    for _ in range(60):
        c = (d[1:] * d[:-1]).sum(1)
        over = np.nonzero(c < lim)[0]
        if not len(over):
            break
        e = d.copy()
        for i in over:
            m = norm(d[i] + d[i + 1] + 1e-9)
            e[i], e[i + 1] = norm(e[i] * 0.72 + m * 0.28), norm(e[i + 1] * 0.72 + m * 0.28)
        d = e
    else:
        pass
    return anchored(P, d, 13)


def pose_of(P, U, yaw, pitch, mouth, legs, items, fx=(), roll=0.0, dz=None, **kw):
    """A pose for the renderer. legs: {leg: (hip, knee, ankle) in the body's own axes}."""
    P = unkink(P)
    z = P[0][2] + (14.0 * float(sm((P[0][2] + 26) / 14)) if dz is None else dz)
    out = dict(p3=P, up=U, k=None, chest=NECK / LEN + 0.02, items=list(items), fx=list(fx),
               head=dict(at=P[0], yaw=yaw, pitch=pitch, roll=roll, k=1.0, z=z, mouth=mouth, sleep=kw.pop('sleep', False),
                         zzz=kw.pop('zzz', 0.0), pose=dict(smoke=kw.pop('smoke', None), fire=kw.pop('fire', None),
                                                           head_fx=kw.pop('head_fx', ''))),
               legs3=[('local', LEG_S[leg], LEG_SIDE[leg], legs[leg]) for leg in LEGNAMES])
    out.update(kw)
    return out


def rest_track():
    """The rest pose's curve, tail first."""
    return Track(REST_P[::-1], REST_U[::-1])


J_IN = 26                                       # the rest's spine from here on is its tail, which hangs


def home(tr, right=150.0, high=-40.0):
    """From wherever the track has got to, on to the cloud: down past its right-hand end, back behind it, round
    its left end and over the top to the rest pose. (Its tail then settles: settle_tail from J_IN - 1.)"""
    end, d = REST_P[J_IN], norm(REST_P[J_IN - 1] - REST_P[J_IN])
    tr.to(V3(right, high, 8), V3(0.12, 1, -0.35), V3(0.75, -0.55, 0.4), 0.5)
    tr.to(end, d, REST_U[J_IN], 0.62, 0.55)
    tr.add(REST_P[J_IN - 1::-1], REST_U[J_IN - 1::-1])
    return tr.done()


class Flight:
    """A move along a track: where the head is at each time, and the head's own turn, smooth through every frame."""

    def __init__(self, tr, times, arcs, T, v0=None, v1=None, y0=0.0, si=None):
        self.si = si
        self.tr, self.T, self.S, self.v0, self.v1 = tr, T, pchip(times, arcs), v0, v1
        self.dt = 1 / 60
        ya, pi_ = [], []
        for i in range(int(T / self.dt) + 2):
            y, p = look_of(self.body(i * self.dt)[0])
            ya.append(near_turn(y, ya[-1] if ya else y0))
            pi_.append(p)
        k = np.exp(-0.5 * (np.arange(-12, 13) / 5.0) ** 2)
        k /= k.sum()
        self.ya = np.convolve(np.pad(ya, 12, mode='edge'), k, 'valid')
        self.pi = np.convolve(np.pad(pi_, 12, mode='edge'), k, 'valid')

    def at(self, t):
        return self.S(t, self.v0, self.v1)

    def body(self, t):
        return self.tr.body(self.at(t), self.si)

    def look(self, t):
        x = np.arange(len(self.ya)) * self.dt
        return float(np.interp(t, x, self.ya)), float(np.interp(t, x, self.pi))


_KEPT = {}


def kept(name, make):
    """Worked out once."""
    if name not in _KEPT:
        _KEPT[name] = make()
    return _KEPT[name]


# --- rings ---------------------------------------------------------------------------------------------
def ringpt(th, R, cx, cy, tau, cz=0.0):
    """A level circle seen from above by tau (radians): th 0 nearest us, going right."""
    th, R = np.asarray(th, float), np.asarray(R, float)
    x, z = R * np.sin(th), R * np.cos(th)
    return np.stack([cx + x, cy + z * math.sin(tau), cz + z * math.cos(tau)], -1)


def ring_up(th, tau, bank=0.0):
    """Up on such a circle, leaning in by bank."""
    up = np.array([0.0, -math.cos(tau), math.sin(tau)])
    th = np.asarray(th, float)
    inw = -np.stack([np.sin(th), np.cos(th) * math.sin(tau), np.cos(th) * math.cos(tau)], -1)
    return norm(up * math.cos(bank) + inw * math.sin(bank))


def stars(t, centre, op, n=3, r=46.0):
    """Little stars going round over its head, behind it and in front."""
    out = []
    for i in range(n):
        a = 2 * math.pi * (t * 0.85 + i / n)
        x, z = r * math.cos(a), r * math.sin(a)
        out.append((centre[0] + x, centre[1] + 0.30 * z + 3 * math.sin(2 * a), centre[2] + 14 + z * 0.8,
                    A.star(11 * (1 + 0.22 * math.sin(a)), op, 40 * t + 60 * i), 20))
    return out
