"""Clothes for the dragon: candidates to pick from, not decisions (the developer, 2026-12-21: "some clothes" fit a dragon).

Drawn by the dragon's own 3D renderer (dragon3d.py), on the dragon as it is: nothing of it is redrawn, and a pose with no
clothes goes through untouched. Two ways to wear a thing:

- On the body (a scarf, a collar, socks): solids, placed on the body's own frame at that point, so they go round with it,
  are hidden by what is in front, and take and throw the shadow.
- On the head (glasses, hats, a garland): parts of the head (dragon_head.py), each with a place in space and a depth,
  sorted in with the skull, the antlers and the mane.

What hangs has a life of its own: Sim moves the scarf's ends, the bell and the lantern through a whole run of clips, a
little behind the dragon, against the air.

    python design/studio/dragon_clothes.py look ITEM[+ITEM] CLIP FRAMES [px] [colour]   -> out/dragon3d/clothes/look-*.png
"""
import math
import os
import sys

for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]
import dragon3d as D
import dragon_head as H
import dragon_r5
from common import HERE, OL, ell, line, path
from dragon3d import IX, norm
from dragon_r5 import f1

OUT = os.path.join(HERE, 'out', 'dragon3d', 'clothes')     # with the renderer's own output, which git ignores
HK = H.HK
ITEMS = {                                       # the first five are the pack; the bell is a spare; socks and the bow did not work
    'lantern': 'Night lantern',
    'glasses': 'Reading glasses',
    'beanies': 'Antler beanies',
    'scarf': 'Striped scarf',
    'garland': 'Blossom garland',
    'bell': 'Bell collar',
    'socks': 'Odd socks',
    'bow': 'Tail bow',
}
DYES = {'wool_r': '#F0609E', 'cord': '#3E78C4', 'wool_c': '#FFF1DC', 'gold': '#FFD152', 'gold_dk': '#D99A2B',
        's_pink': '#FF9DB8', 's_sky': '#7FC8F2', 's_lemon': '#FFE07A', 's_mint': '#A7E3B4', 's_white': '#FFF7EC', 's_plum': '#A05CA8', 's_rose': '#E0668C'}
for _k, _v in DYES.items():
    if _k not in D.IX:
        D.EXTRA[_k] = _v
        D.NAMES.append(_k)
        D.IX[_k] = len(D.NAMES) - 1


# --- solids with a pattern -----------------------------------------------------------------------------
def rope(S, pts, radii, colour, up, flat=1.0, sw=1.0, caps=1.0):
    """dragon3d.tube, with a colour that may change along it: colour(s, a) -> palette numbers. caps: how round its ends are."""
    step = 0.62 / S.px
    P, s, f = D.resample(pts, step * 1.3)
    R = np.interp(f, np.arange(len(radii)), radii)
    up = np.asarray(up, dtype=np.float64)
    U0 = np.stack([np.interp(f, np.arange(len(up)), up[:, j]) for j in range(3)], 1) if up.ndim == 2 else np.broadcast_to(up, P.shape)
    T, U, V = D.frames_along(P, U0)
    for rad, shell in ((R - D.INN * 0.5 * sw, False), (R + D.OUT * sw, True)):
        rad = np.maximum(rad, 0.35)
        na = max(10, int(2 * math.pi * rad.max() / step))
        a = np.arange(na) * 2 * math.pi / na
        ca, sa = np.cos(a)[None, :, None], np.sin(a)[None, :, None]
        N = U[:, None, :] * ca + V[:, None, :] * sa * flat
        X = P[:, None, :] + N * rad[:, None, None]
        Nn = norm(U[:, None, :] * ca * flat + V[:, None, :] * sa)
        c = IX['ol'] if shell else colour(s[:, None] * np.ones_like(a)[None], a[None] * np.ones_like(s)[:, None])
        D._put(S, X, Nn, c, shell)
        if not caps:
            continue
        for end, sg in ((0, -1), (-1, 1)):
            r = rad[end]
            nl = max(2, int(r * 1.6 / step))
            la = (np.arange(1, nl + 1) / nl) * math.pi / 2
            cN = N[end][None] * np.cos(la)[:, None, None] + sg * T[end] * np.sin(la)[:, None, None] * caps
            D._put(S, P[end] + cN * r, norm(cN), IX['ol'] if shell else np.broadcast_to(c[end], cN.shape[:-1]), shell)


def ball(S, at, r, colour, sw=1.0):
    e = np.array([0.0, 0.05, 0.0])
    D.tube(S, [at - e, at, at + e], [r, r, r], colour, up=(1, 0, 0), sw=sw)


def bands(names, wide):
    ix = np.array([IX[n] for n in names])
    return lambda s, a: ix[np.floor(s / wide).astype(int) % len(ix)]


def neck_at(pose, s):
    """The body's frame at s from the head: place, along (to the tail), back, side, width, how much nearer it is drawn."""
    P0, U0 = np.asarray(pose['p3'], dtype=np.float64), np.asarray(pose['up'], dtype=np.float64)
    n = len(P0) - 1
    k0 = np.asarray(pose['k'] if pose.get('k') is not None else np.ones(n + 1), dtype=np.float64)
    T0 = norm(np.gradient(P0, axis=0))
    f = s / D.LEN * n
    q = lambda A: np.array([np.interp(f, np.arange(n + 1), A[:, j]) for j in range(3)])
    P, T, U = q(P0), norm(q(T0)), q(U0)
    U = norm(U - (U @ T) * T)
    k = float(np.interp(f, np.arange(n + 1), k0))
    w = float(D.width(s / D.LEN, pose.get('chest', D.M.NECK / D.LEN + 0.02))[0]) * k
    return P, T, U, np.cross(T, U), w, k


def ring(pose, s, off, sag=0.0, n=48, lap=2):
    """Points round the body at s, off outside it (in its own size), hanging sag further back under the throat."""
    out, ups = [], []
    for i in range(n + lap):
        a = 2 * math.pi * i / n
        c = math.cos(a)
        P, T, U, V, w, k = neck_at(pose, s + sag * (1 - c) / 2)
        d = U * c + V * math.sin(a)
        out.append(P + d * (w + off * k))
        ups.append(d)
    return np.array(out), np.array(ups), k


# --- what hangs ------------------------------------------------------------------------------------------
SCARF_S, BELL_S = 56.0, 52.0
TAILS = ((8.0, 11.0), (5.2, -11.0))              # the scarf's two tails: how long a link of each is, and its lean from the middle
LINKS = 8


def head_pt(pose, x, y, z=0.0):
    """A point of the head's own drawing, in space (z: only the head's own depth)."""
    hd = pose['head']
    h = H.Head(hd['yaw'], hd['pitch'], None)
    X, Y = h.pt(x, y, z)
    r, k = math.radians(hd.get('roll', 0.0)), HK * hd.get('k', 1.0)
    return np.array([hd['at'][0] + (X * math.cos(r) - Y * math.sin(r)) * k, hd['at'][1] + (X * math.sin(r) + Y * math.cos(r)) * k, 0.0])


# the lantern's bamboo, in the head's own space: in its middle, so it comes up between the antlers whichever way it turns,
# and high enough to pass over the brow, not across the face, when it looks at us
ROD = ((2, -34, 0), (22, -100, 0), (60, -124, 0), (84, -111, 0))
SWING_W, SWING_Z, SWING_G, SWING_A = 2 * math.pi / 0.9, 0.24, 2200.0, 22.0   # its beat, how soon it settles, how hard it is pushed


def anchors(pose):
    """Where each hanging thing is tied."""
    out = {}
    P, T, U, V, w, k = neck_at(pose, SCARF_S + 4)
    # the ends come out of whatever side is towards us, and a little above: it slides round the neck as the dragon turns
    # (tied to one flank, it was hidden half the time; changing flank, it jumped)
    d = np.array([0.0, 0.12, 0.99])
    d = norm(d - (d @ T) * T)
    out['scarf'] = (P + d * (w + 13 * k), T, k)
    r, _, k = ring(pose, BELL_S, 3.0, 12.0, 24, 0)
    low = r[12]
    out['bell'] = (low + norm(low - neck_at(pose, BELL_S + 12)[0]) * 3 * k, None, k)
    out['lantern'] = (head_pt(pose, *ROD[-1]), None, pose['head'].get('k', 1.0))
    return out


def eased(x, most=18.0):
    """A scarf's end with no kink in it: no link turns more than `most` degrees from the one before."""
    e = np.diff(x, axis=0)
    l = np.linalg.norm(e, axis=1)
    d = e / np.maximum(l, 1e-6)[:, None]
    lim = math.radians(most)
    for i in range(1, len(d)):
        a = math.acos(max(-1.0, min(1.0, float(d[i] @ d[i - 1]))))
        if a > lim:
            side = norm(d[i] - (d[i] @ d[i - 1]) * d[i - 1])
            d[i] = d[i - 1] * math.cos(lim) + side * math.sin(lim)
    return np.vstack([x[:1], x[0] + np.cumsum(d * l[:, None], 0)])


class Sim:
    """The hanging things, moved along with the poses given one after another (step), dt seconds apart.

    The scarf's tails stream along the flank: which way they go is the way of the body, of what pulls them down and of
    the air, the root turns to it on a spring and each link follows the one before it a moment later. So they can not
    fold over the knot. The lantern is a pendulum pushed by the speeding up and slowing down of the rod's tip."""

    def __init__(self, pose, items=None):
        self.cloth = items is None or 'scarf' in items
        a = anchors(pose)
        self.t, self.turned = 0.0, 1
        self.phi = [np.full(LINKS, math.pi / 2) for _ in TAILS]
        self.spin, self.go, self.pace = [0.0, 0.0], np.zeros(2), 0.0
        self.a, self.w, self.v, self.push = 0.0, 0.0, 0.0, 0.0       # the lantern: angle, speed; its tip's speed, smoothed push
        self.pend = [a['bell'][0] + np.array([0, 9.0, 0.0])] * 2
        self.was = a, pose
        for _ in range(30):                        # let it settle before anything moves
            self.step(pose, 0.05)

    def shift(self, by, mirror=None):
        """The next clip has its own space: move everything into it; mirror: the x it is turned round about."""
        def f(v):
            v = np.array(v)
            if mirror is not None:
                v[..., 0] = 2 * mirror - v[..., 0]
            return v + np.array([by[0], by[1], 0.0])
        self.pend = [f(q) for q in self.pend]
        a = dict(self.was[0])
        for n in a:
            a[n] = (f(a[n][0]),) + tuple(a[n][1:])
        self.was = a, self.was[1]
        if mirror is not None:
            self.turned *= -1
            self.phi = [math.pi - p for p in self.phi]
            self.spin = [-w for w in self.spin]
            self.go[0] *= -1
            self.a, self.w, self.v, self.push = -self.a, -self.w, -self.v, -self.push

    def step(self, pose, dt):
        now, was, n = anchors(pose), self.was[0], 5
        h = dt / n
        v2 = (now['scarf'][0] - was['scarf'][0])[:2] / dt
        tip = (now['lantern'][0] - was['lantern'][0])[0] / dt
        for m in range(1, n + 1):
            self.t += h
            # the scarf
            self.go += (v2 - self.go) * min(1.0, h / 0.08)
            T, k = now['scarf'][1], now['scarf'][2]
            air = -self.go / 520.0
            air *= 0.8 / max(0.8, float(np.hypot(*air)))
            self.pace += (min(1.0, float(np.hypot(*self.go)) / 160.0) - self.pace) * min(1.0, h / 0.3)
            to = T[:2] * (1.15 * self.pace - 0.15) + np.array([0.0, 0.7]) + air     # along the flank as it goes; at rest straight down, clear of the paw
            to[1] = 0.25 + 0.5 * (to[1] - 0.25 + math.hypot(to[1] - 0.25, 0.3))   # never up over the knot
            aim = math.atan2(to[1], to[0])
            for j, (_, lean) in enumerate(TAILS):
                p = self.phi[j]
                self.spin[j] += (110.0 * (aim - p[0]) - 15.0 * self.spin[j]) * h
                self.spin[j] = max(-4.6, min(4.6, self.spin[j]))
                p[0] += self.spin[j] * h
                for i in range(1, LINKS):
                    p[i] += (p[i - 1] - p[i]) * min(1.0, h / 0.04)
            # the lantern
            v = self.v + (tip - self.v) * min(1.0, h / 0.09)
            self.push += ((v - self.v) / h - self.push) * min(1.0, h / 0.07)
            self.v = v
            lim = math.radians(30)
            pull = math.radians(SWING_A) * math.tanh(self.push / SWING_G)
            self.w += (-SWING_W ** 2 * (self.a * (1 + (self.a / lim) ** 4) + pull) - 2 * SWING_Z * SWING_W * self.w * (1 + (self.w / 2.5) ** 4)) * h
            self.a += self.w * h
            # the bell
            g = m / n
            at = was['bell'][0] + (now['bell'][0] - was['bell'][0]) * g
            q, o = self.pend
            x = q + (q - o) * (1 - 2.2 * h) + np.array([0, 2100.0 * h * h, 0.0])
            ang = math.atan2(*(x - at)[:2])
            held = max(-0.9, min(0.9, ang))
            x = at + np.array([math.sin(held), math.cos(held), 0.0]) * 9.0 * now['bell'][2]
            self.pend = [x, q if held == ang else x]
        self.was = now, pose
        return self

    def ends(self):
        """The two tails, lying on the body."""
        (at, _, k), pose = self.was[0]['scarf'], self.was[1]
        P = np.asarray(pose['p3'], dtype=np.float64)[:26]
        U = np.linspace(0, 1, len(pose['p3']))[:26]
        W = D.width(U, pose.get('chest', D.M.NECK / D.LEN + 0.02)) * (np.asarray(pose['k'])[:26] if pose.get('k') is not None else 1.0)
        out = []
        for j, (L, lean) in enumerate(TAILS):
            i = np.arange(LINKS)
            f = self.phi[j] + math.radians(lean) * self.turned + np.radians(3.2) * i / LINKS * np.sin(2 * math.pi * self.t / 1.3 - 0.7 * i - j)
            xy = at[:2] + np.vstack([[0, 0], np.cumsum(np.stack([np.cos(f), np.sin(f)], 1) * L * k, 0)])
            d2 = ((xy[:, None] - P[None, :, :2]) ** 2).sum(2)
            top = np.where(d2 < W[None] ** 2, P[None, :, 2] + np.sqrt(np.maximum(0, W[None] ** 2 - d2)), -1e9).max(1) + 5.0
            z = np.full(LINKS + 1, at[2])
            for q in range(1, LINKS + 1):                            # over the body where there is body, and in no hurry to it
                want = top[q] + (8.0 * k if q < 4 else 0.0) if top[q] > -1e8 else z[q - 1]
                z[q] = z[q - 1] + max(-0.22 * L * k, min(0.22 * L * k, want - z[q - 1]))
            out.append(eased(np.column_stack([xy, z])))
        return out

    def state(self):
        a = self.was[0]
        swing = dict(lantern=math.degrees(self.a), bell=math.degrees(math.atan2(*(self.pend[0] - a['bell'][0])[:2])))
        return dict(ends=self.ends() if self.cloth else None, swing=swing, at=a)

    def sharpest(self):
        w = 0.0
        for e in self.ends() if self.cloth else ():
            d = norm(np.diff(e, axis=0))
            w = max(w, float(np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))).max()))
        return w


# --- on the body -------------------------------------------------------------------------------------------
WOOL = ('wool_r', 'wool_c')


def scarf(S, pose, st):
    stripe = bands(WOOL, 13.0)
    S.part = 300                                                     # one broad loop: two strands side by side cut through each other
    pts, ups, k = ring(pose, SCARF_S + 4, 3.0, 9.0)
    rope(S, pts, [13.0 * k] * len(pts), stripe, neck_at(pose, SCARF_S + 4)[1], flat=0.5, caps=0.0)
    k = st['at']['scarf'][2]
    for j in (1, 0):
        x = st['ends'][j]
        side = norm(np.cross(np.gradient(x, axis=0), np.array([0, 0, 1.0])) + 1e-9)
        long = float(np.linalg.norm(np.diff(x, axis=0), axis=1).sum())
        on = norm(x[-1] - x[-2])
        for i, q in enumerate((-0.72, -0.24, 0.24, 0.72)):           # its fringe, flat along the end
            S.part = 330 + 20 * j + i
            a = x[-1] + side[-1] * q * 7.6 * k - on * 3 * k
            rope(S, [a, a + (on + side[-1] * q * 0.14) * 8 * k, a + (on + side[-1] * q * 0.2) * 14.5 * k], [2.3 * k, 2.3 * k, 2.0 * k],
                 bands((WOOL[0],), 99.0), side[-1], sw=0.62)
        S.part = 340 + 20 * j
        rope(S, x, [(6.4 + 1.8 * i / LINKS) * k for i in range(LINKS + 1)], lambda s, a, L=long: stripe(L - s + 13.0, a), side, flat=0.5, caps=0.25)
    S.part = 380
    at, _, k = st['at']['scarf']
    ball(S, at + np.array([0, 0, 3.0]) * k, 9.0 * k, WOOL[0])


def bow(S, pose, st):
    """A big ribbon bow where the tail's flame starts."""
    P, T, U, V, w, k = neck_at(pose, D.LEN * 0.945)
    if V[2] < 0:
        V = -V
    k = max(k, 0.8) * 1.0
    face = norm(V + U * 0.45 + np.array([0, 0, 0.8]))                # which way the bow looks: out of the side we see
    face = norm(face - (face @ T) * T)
    side = np.cross(T, face)
    at = P + face * (w + 2.5 * k)
    pink = lambda s, a: np.full(s.shape, IX['s_pink'], dtype=np.int16)
    dark = lambda s, a: np.full(s.shape, IX['s_rose'], dtype=np.int16)
    S.part = 400
    hoop = [P + (face * math.cos(2 * math.pi * i / 24) + side * math.sin(2 * math.pi * i / 24)) * (w + 2.0 * k) for i in range(26)]
    rope(S, hoop, [5.0 * k] * 26, pink, np.array([norm(q - P) for q in hoop]), caps=False)
    for i, sg in enumerate((1, -1)):
        d = side * sg
        S.part = 410 + 10 * i                                         # the ends, hanging down over the flame
        rope(S, [at - face * 2 * k, at + d * 8 * k + T * 13 * k, at + d * 12 * k + T * 25 * k], [3.4 * k, 6.0 * k, 7.6 * k], dark, side, flat=0.45)
    for i, sg in enumerate((1, -1)):
        d = side * sg
        S.part = 430 + 10 * i                                         # the loops: fat, and open at the front
        def fill(s, a, far=31.0 * k, d=d):
            c = np.full(s.shape, IX['s_pink'], dtype=np.int16)
            c[(((s / far - 0.66) / 0.24) ** 2 + (np.abs(a) / 0.62) ** 2) < 1] = IX['s_rose']
            c[(s < 0.40 * far) & (np.abs(np.abs(a) - 0.35) < 0.10)] = IX['s_rose']
            return c
        rope(S, [at, at + d * 10 * k - T * 2.5 * k, at + d * 21 * k - T * 5 * k, at + d * 31 * k - T * 5.5 * k],
             [4.0 * k, 10.0 * k, 13.5 * k, 9.5 * k], fill, face, flat=1.0)
    S.part = 450
    ball(S, at + face * 7.0 * k, 7.6 * k, 's_white')


def bell(S, pose, st):
    S.part = 300
    pts, ups, k = ring(pose, BELL_S, 2.2, 12.0)
    twist = lambda s, a: np.where(((s / 17.0 + a / (2 * math.pi)) % 1.0) < 0.62, IX['cord'], IX['wool_c'])
    rope(S, pts, [6.4 * k] * len(pts), twist, ups, caps=False)


def bell_sprite(st):
    at, _, k = st['at']['bell']
    o = path('M-4 -4 Q0 -9 4 -4 L3 1 L-3 1 Z', '#FFD152', 2.6)
    o += ell(0, 10, 13.5, 12.5, '#FFD152', 3.2)
    o += path('M-13 12 A13.5 12.5 0 0 0 13 12 Q0 17 -13 12 Z', '#E5A733', 0)
    o += line('M-13.2 10.4 Q0 15.5 13.2 10.4', OL, 2.4)
    o += ell(0, 16.2, 2.6, 2.4, OL, 0) + line('M0 17 L0 21.6', OL, 2.4)
    o += ell(-5.4, 4.6, 3.6, 2.4, '#FFF6D6', 0)
    a = st['swing']['bell']
    return D.Sprite(at[2] + 10, at[0], at[1], f'<g transform="rotate({-a:.2f}) scale({1.32 * k:.3f})">{o}</g>', 52 * k, 52 * k, shade=1.0, order=2, cast=True)


SOCKS = {}                                       # leg number -> its two stripes
_SOCKS = [('s_pink', 's_white'), ('s_sky', 's_lemon'), ('s_lemon', 's_plum'), ('s_mint', 's_white')]


def sock(S, knee, ank, k, fwd, n):
    a, b = _SOCKS[n % 4]
    d = norm(ank - knee)
    toe = norm(np.asarray(fwd, dtype=np.float64) * 0.75 + d * 0.65)
    top = ank + (knee - ank) * 0.62
    rope(S, [top, (top + ank) / 2, ank, ank + toe * 6 * k], [7.6 * k, 7.2 * k, 7.4 * k, 8.4 * k], bands((a, b), 5.2 * k), (0.3, 0.1, 1.0))
    rope(S, [ank + toe * 3 * k, ank + toe * 9 * k, ank + toe * 14 * k], [7.6 * k, 9.4 * k, 8.2 * k], bands((a,), 99.0), (0.3, 0.1, 1.0), sw=1.0)
    rope(S, [top + (knee - ank) * 0.05, top - (knee - ank) * 0.10], [9.4 * k, 9.4 * k], bands((a,), 99.0), (0.3, 0.1, 1.0))


# --- on the head -------------------------------------------------------------------------------------------
def poly(q):
    return 'M' + ' L'.join(f'{f1(x)} {f1(y)}' for x, y in q) + ' Z'


def thread(q):
    return 'M' + ' L'.join(f'{f1(x)} {f1(y)}' for x, y in q)


def glasses(h, st):
    k = h.on(5)
    for sd in (1, -1):
        r = h.patch(sd, 34, 20, -11, 15.5, lift=5 * max(0.0, h.s))
        if r is None:
            continue
        see, fn = r
        q = [fn(20.5 + 15.5 * math.cos(2 * math.pi * i / 32), -10.5 + 15.5 * math.sin(2 * math.pi * i / 32)) for i in range(32)]
        d = poly(q)
        if abs(h.s) < 0.35:                                          # clean skin under the glass: the line where the snout joins ran through a closed eye
            h.add(h.on(0.9), path(poly([fn(20.5 + 14 * math.cos(2 * math.pi * i / 32), -10.5 + 14 * math.sin(2 * math.pi * i / 32)) for i in range(32)]), h.p['coat'], 0))
        # the arm, back to the ear; behind the rim
        arm = [h.pt(x - 9 * abs(h.s), y, sd * z) for x, y, z in ((6, -14, 21), (-4, -13, 24), (-15, -9, 23))]
        if see > 0.2 and abs(h.c) > 0.35 and h.s > -0.5:
            h.add(k - 0.6, line(thread(arm), OL, 7.0) + line(thread(arm), '#FFD152', 3.4))
        o = f'<path d="{d}" fill="#FFFFFF" fill-opacity="0.08" stroke="{OL}" stroke-width="7.4"/><path d="{d}" fill="none" stroke="#FFD152" stroke-width="3.6"/>'
        o += line(thread([fn(20.5 + 12.4 * math.cos(math.radians(a)), -10.5 + 12.4 * math.sin(math.radians(a))) for a in (36, 48, 60)]), '#FFFFFF', 2.4, 0.9)
        h.add(k, o)
    # the bridge, over the nose
    a, b = h.pt(35, -15, 5), h.pt(35, -15, -5)
    m = h.pt(38, -20, 0)
    if h.s > -0.3:
        d = f'M{f1(a[0])} {f1(a[1])} Q{f1(m[0])} {f1(m[1] - 3)} {f1(b[0])} {f1(b[1])}'
        h.add(h.on(4.6) if h.s > 0.12 else 0.45, line(d, OL, 7.0) + line(d, '#FFD152', 3.4))


FRONT_UP = 6.0                                    # the front two, up and back from the ring: clear of imperial's pearl
BLOOMS = ((30, 0.94, 'pink'), (90, 1.12, 'white'), (150, 1.12, 'pink'))      # a side: how far round from the front, size, colour


def garland(h, st):
    """Six big blossoms in a ring round the antlers, high enough at the front to leave the brow clear; the same on both sides."""
    cx, cy, rx, rz, tilt = 1, -37, 28, 25, -0.36
    def at(deg, up=0.0):
        a = math.radians(deg)
        x, z = rx * math.cos(a), rz * math.sin(a)
        X, Y = h.pt(cx + x - up, cy + x * tilt - up, z)
        return X, Y, x * h.s + z * h.c
    over = lambda near: 24 * max(0.0, h.s) if near > -3 else 0.0
    ringed = [at(9 * i) for i in range(41)]
    for w, c, up in ((6.6, OL, 0.0), (3.2, '#6FB05A', 0.1)):
        for a, b in zip(ringed, ringed[1:]):
            h.add((6.5 if a[2] > -3 else -9.5) + up + over(a[2]), line(thread([a[:2], b[:2]]), c, w))
    for sd in (1, -1):
        for deg in (60, 120):                                         # a leaf between one and the next
            x, y, near = at(sd * deg)
            h.add((8.6 if near > -3 else -9.2) + over(near), f'<g transform="translate({f1(x)} {f1(y)}) rotate({f1((deg - 90) * -0.5 * h.c)})">'
                  + path('M0 4 C-7 -2 -6 -11 0 -16 C6 -11 7 -2 0 4 Z', '#6FB05A', 2.6) + '</g>')
        for deg, size, c in BLOOMS:
            x, y, near = at(sd * deg, FRONT_UP if deg == 30 else 0.0)
            pet, mid = ('#FFA9C6', '#FFD152') if c == 'pink' else ('#FFF7EC', '#F59C9C')
            o = ''
            for col, r in ((OL, 6.9), (pet, 4.9)):
                for j in range(5):
                    a = math.radians(72 * j - 90)
                    o += ell(6.4 * math.cos(a), 6.4 * math.sin(a), r, r, col, 0)
            o += ell(0, 0, 4.2, 4.2, mid, 1.4)
            f = size * (0.8 + 0.2 * min(1.0, max(0.0, (near + 24) / 40)))
            h.add((9.2 + near * 0.05 if near > -3 else -9.0 + near * 0.01) + over(near), f'<g transform="translate({f1(x)} {f1(y)}) scale({f:.2f})">{o}</g>')


def beanies(h, st):
    """Knitted bobble hats: a big one at the back of each antler, a little one on its front point, and the tine between them bare."""
    one, two = ('#F2B53C', '#FFF1DC', '#E0668C'), ('#5FB6E8', '#FFF1DC', '#F2B53C')
    for sd in (1, -1):                                               # the same on both, so its mirror image is itself
        g = (1 + sd * h.c) / 2
        x0, y0, k = 8 - 4 * g, -26 - 2 * g, 1.0 + 0.08 * g
        def at(x, y, out=0.0):
            return h.pt(x0 + x * k, y0 + y * k, sd * (9 + out + 0.22 * -y - 0.75 * x) * k)
        for n, (low, high, size, (wool, stripe, bob)) in enumerate((((-16, -36), (-24, -55), 0.78, one), ((7.0, -23.5), (15, -43), 0.53, two))):
            (ax, ay), (bx, by) = at(*low, 2 * n), at(*high, 7 * n)     # down its stem to up over its tip; the little pair lean apart
            a = math.degrees(math.atan2(bx - ax, -(by - ay)))
            o = path('M-14 -2 C-16 -22 -8 -31 0 -31 C9 -31 16 -22 14 -2 Z', wool, 3.2)
            o += line('M-13.6 -12 Q0 -8.6 13.6 -12', stripe, 4.6)
            o += path('M-15.5 -5 Q0 -1 15.5 -5 L15.5 3.5 Q0 7.5 -15.5 3.5 Z', stripe, 3.0)
            o += line('M-8 -2.6 L-8 4.4 M0 -1.6 L0 5.4 M8 -2.6 L8 4.4', '#E2C7A6', 1.6)
            o += ell(0, -35, 8.6, 8.2, bob, 3.0) + ell(-2.8 * h.c, -37.8, 2.6, 2.0, '#FFFFFF', 0)
            h.add(h.key(-3, 8, -8, sd) + 0.35 + 0.01 * n, f'<g transform="translate({f1(ax)} {f1(ay)}) rotate({a:.1f}) scale({size + 0.08 * g:.3f})">{o}</g>')


def lantern(h, st):
    """A paper lantern on a bamboo rod tied to the antlers, out ahead of its nose."""
    q = [h.pt(*v) for v in ROD]
    d = f'M{f1(q[0][0])} {f1(q[0][1])} C{f1(q[1][0])} {f1(q[1][1])} {f1(q[2][0])} {f1(q[2][1])} {f1(q[3][0])} {f1(q[3][1])}'
    k = 0.3 - 3 * h.s                                                # between the antlers, always
    o = line(d, OL, 8.0) + line(d, '#C9A24B', 4.0)
    x, y = h.pt(5, -38, 3)
    o += ell(x, y, 6.0, 5.0, '#D8433F', 2.8)
    h.add(k, o)
    X, Y = q[3]
    a = st['swing']['lantern'] * -1 - st['roll']
    glow = ''.join(ell(0, 27, q, q, '#FFB03A', 0, 'opacity="0.034"') for q in np.linspace(17, 38, 15))   # one soft fade to nothing
    h.add(k - 0.05, f'<g transform="translate({f1(X)} {f1(Y)}) rotate({a:.2f})">{glow}</g>')
    L = line('M0 0 L0 12', OL, 3.0)
    L += ell(0, 28, 17.5, 15, '#E8483F', 3.4)
    L += path('M-7 14.4 C-13 20 -13 36 -7 41.6 L7 41.6 C13 36 13 20 7 14.4 Z', '#FF8A4C', 0)
    L += path('M-2.6 13.6 C-5 20 -5 36 -2.6 42.4 L2.6 42.4 C5 36 5 20 2.6 13.6 Z', '#FFD98A', 0)
    L += ell(0, 28, 17.5, 15, 'none', 3.4)
    L += path('M-8 10.5 L8 10.5 L8 15 L-8 15 Z M-8 41 L8 41 L8 45.5 L-8 45.5 Z', '#FFD152', 2.6)
    L += line('M0 46 L0 58 M-3.4 46 L-4.4 55 M3.4 46 L4.4 55', OL, 5.0) + line('M0 46 L0 57 M-3.4 46 L-4.4 54 M3.4 46 L4.4 54', '#FFD152', 2.4)
    h.add(k + 33.0 * h.s, f'<g transform="translate({f1(X)} {f1(Y)}) rotate({a:.2f})">{L}</g>')


HEADWEAR = {'glasses': glasses, 'garland': garland, 'beanies': beanies, 'lantern': lantern}
BODYWEAR = {'scarf': scarf, 'bell': bell, 'bow': bow}


# --- into the renderer: only for a pose with 'clothes' ----------------------------------------------------------
class WearHead(H.Head):
    now = None                                   # (items, state) while a dressed head is drawn
    lift = False

    def __init__(self, yaw, pitch, p):
        super().__init__(yaw, pitch, p)
        if WearHead.now and p is not None:
            for it in WearHead.now[0]:
                if it in HEADWEAR:
                    HEADWEAR[it](self, WearHead.now[1])
            self.lift = 'garland' in WearHead.now[0]

    def add(self, key, svg):
        if self.lift and abs(key - self.key(26, 5) - 0.1) < 1e-9:
            key += 9.0                                                # imperial's brow pearl stays in front of the flowers
        super().add(key, svg)


_head, _legs, _limb, _sprites = H.head_sprite, D.legs, D.limb, D.sprites_of


def head_sprite(pose, p):
    cl = pose.get('clothes')
    if not cl:
        return _head(pose, p)
    WearHead.now = cl[0], dict(cl[1], roll=pose['head'].get('roll', 0.0))
    try:
        s = _head(pose, p)
    finally:
        WearHead.now = None
    if 'lantern' in cl[0]:
        s.hw, s.hh = s.hw * 1.35, s.hh * 1.35
    return s


_leg = [None, 0]


def limb(S, hip, knee, ank, k, far, coat, mane, fwd):
    _limb(S, hip, knee, ank, k, far, coat, mane, fwd)
    if _leg[0]:
        sock(S, np.asarray(knee, dtype=np.float64), np.asarray(ank, dtype=np.float64), k, fwd, _leg[1])
        _leg[1] += 1


def legs(S, pose, B):
    cl = pose.get('clothes')
    _leg[:] = [bool(cl and 'socks' in cl[0]), 0]
    _legs(S, pose, B)
    _leg[0] = None
    for it in (cl[0] if cl else ()):
        if it in BODYWEAR:
            BODYWEAR[it](S, pose, cl[1])


def sprites_of(pose, colour):
    out = _sprites(pose, colour)
    cl = pose.get('clothes')
    if cl and 'bell' in cl[0]:
        out.append(bell_sprite(cl[1]))
    return out


H.Head, H.head_sprite, D.legs, D.limb, D.sprites_of = WearHead, head_sprite, legs, limb, sprites_of


# --- a run of clips ------------------------------------------------------------------------------------------------
def run(parts, fps=20, items=None):
    """[(clip, from, to)] -> per frame dict(pose, state, feet, flip, clip, t): the hanging things carried from clip to clip."""
    import dragon_set
    CL = dragon_set.CLIPS
    out, sim, flip, worst = [], None, False, 0.0
    for n, (name, a, b) in enumerate(parts):
        c = CL[name]
        k = max(1, round((b - a) * fps))
        if sim is None:
            sim = Sim(c['pose'](a), items)
        else:
            old = parts[n - 1]
            f0 = np.array(CL[old[0]]['feet'](old[2])[:2], dtype=float)
            turned = CL[old[0]]['extra'].get('ends') == 'turned'
            flip ^= turned
            f1_ = np.array(c['feet'](a)[:2], dtype=float)
            sim.shift(f1_ - f0, f0[0] if turned else None)
        for i in range(k):
            t = a + (b - a) * i / k
            if c['loop'] and t >= c['T']:
                t -= c['T']
                if i and out and out[-1]['t'] > t:                       # round the loop: its space may have moved on
                    f0, f1_ = (np.array(c['feet'](q)[:2], dtype=float) for q in (c['T'], 0.0))
                    sim.shift(f1_ - f0)
            pose = c['pose'](t)
            sim.step(pose, 1.0 / fps)
            worst = max(worst, sim.sharpest())
            out.append(dict(pose=pose, state=sim.state(), feet=c['feet'](t)[:2], flip=flip, clip=name, t=t))
    run.worst = worst
    return out


def dressed(fr, items):
    return dict(fr['pose'], clothes=(tuple(items), fr['state']))


def look(items, clip, n, px=0.55, colour='A', bg=(58, 52, 80, 255), w=None, h=None, cols=5, name=None, off=(10, -80)):
    import dragon_set
    D.SS = 2
    from PIL import Image
    T = dragon_set.CLIPS[clip]['T']
    frs = run([(clip, 0.0, T)], items=items)
    if 'scarf' in items:
        print(clip, 'cloth: sharpest bend %.0f' % run.worst)
    pick = [frs[round(i * (len(frs) - 1) / max(1, n - 1))] for i in range(n)]
    w, h = w or int(520 * px), h or int(430 * px)
    shots = [(dressed(f, items), (f['feet'][0] + off[0], f['feet'][1] + off[1]), px, w, h) for f in pick]
    ims = [im[colour, None] for im in D.pictures(shots, (colour,))]
    sheet = Image.new('RGBA', (w * cols, h * -(-n // cols)), bg)
    for i, im in enumerate(ims):
        sheet.alpha_composite(im, ((i % cols) * w, (i // cols) * h))
    os.makedirs(OUT, exist_ok=True)
    f = os.path.join(OUT, f'look-{name or "+".join(items) + "-" + clip}.png')
    sheet.convert('RGB').save(f)
    print(f)


if __name__ == '__main__':
    if _ARGS and _ARGS[0] == 'look':
        a = _ARGS[1:]
        look(a[0].split('+'), a[1], int(a[2]), float(a[3]) if len(a) > 3 else 0.62, a[4] if len(a) > 4 else 'A')
