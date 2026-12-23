"""The dragon on the sides of the screen: it springs at the edge, lands on it as
if it were a wall, runs up it and pushes off into a spiral; at the top it
swings out onto the ledge. Coming down it does the same the other way up, head
first. (The developer, 2026-12-23: "this should be a smooth transfer, almost
jumping off the edge of the screen like it's a wall".)

One flight each way, along one track (dragon_track.py): the walk's curve, the
leap, the wall, the spiral, and the walk again turned round. It is cut into a
way in, a turn of the spiral that repeats for as long as the wall is high, and
a way out; the cuts are the same picture on both sides.

Drawn for the right-hand edge, the dragon arriving from the left; the game
mirrors it for the left. The feet point rides along: along the floor to the
wall as it leaps, up the wall while it climbs, and out along the ledge. Each
clip gives it for every frame (feet(t)), and the game moves the window by it.
"""
import math

import numpy as np

import dragon_clips as C
import dragon_motion as M
import dragon_r5
from dragon3d import norm
from dragon_track import (BONE, LEG_S, LEG_SIDE, LEGNAMES, LEN, SI, UPV, V3, Flight, Track, cloud, face, flying_leg, ground_leg,
                          kept, legs_local, lift_neck, look_of, mixface, mixlegs, near_turn, pop, pose_of, pulse, ring_up, sm, study,
                          tail_wag, to_local, w_at, win, bend_leg)

FLOOR = M.CLOUD_Y + 18 * M.CK                    # the walk's floor, in its space
CAM0 = (M.D * C.F_LAND / M.PER_HOP - 10, FLOOR)  # the walk's feet point at the frame it leaps from
REACH = 318.0                                    # how far from the edge its feet are when it leaps
X = CAM0[0] + REACH                              # the edge of the screen
BEND = 138.0                                     # how wide it curves onto the wall
OFF = 45.0                                       # the middle of its body from the wall, running up it
R, RISE = 47.0, 128.0                            # the spiral: its radius, and how far it climbs each turn
TAU = math.radians(20)                           # seen from this much above
AX = X - 146.0                                   # the spiral's middle
TURN_T = 1.25                                    # s a turn
IN_T, OUT_T = 3.1, 2.7

WALK = study(M.frame_pose, C.F_LAND)
WALK_P, WALK_U = np.asarray(WALK['p3']), np.asarray(WALK['up'])
WALK_LEGS = legs_local(WALK)
WALK_FACE, WALK_PITCH, WALK_YAW = dict(WALK['head']['mouth']), WALK['head']['pitch'], WALK['head']['yaw']
MIRROR = V3(-1, 1, 1)
OTHER = {'front near': 'front far', 'front far': 'front near', 'hind near': 'hind far', 'hind far': 'hind near'}
# the walk turned round: what was its near side is now the other side, so each leg takes the other's place
TURNED_LEGS = {q: WALK_LEGS[OTHER[q]] * V3(1, 1, -1) + V3((LEG_S[q] - LEG_S[OTHER[q]]) * LEN, 0, 0) for q in LEGNAMES}


def helix(th, y0, sg):
    """A turn for every 2 pi of th; sg -1 climbs, 1 goes down."""
    th = np.asarray(th, float)
    return np.stack([AX + R * np.sin(th), y0 + sg * RISE * th / (2 * math.pi) + R * np.cos(th) * math.sin(TAU),
                     R * np.cos(th) * math.cos(TAU)], -1)


ARC = float(np.linalg.norm(np.diff(helix(np.linspace(0, 2 * math.pi, 2000), 0, 1), axis=0), axis=1).sum())   # a turn's length


class Way:
    """One way along the wall: up (sg -1) or down (1)."""

    def __init__(self, sg):
        self.sg = sg
        tr = Track(WALK_P[::-1], WALK_U[::-1])
        h = WALK_P[0]
        side = V3(-1, 0, 0.22)                                       # its back, on the wall: towards the screen
        # round onto the wall on a curve wide enough that its snout never leaves the screen
        q = np.linspace(0, math.pi / 2, 120)
        if sg < 0:
            c = V3(X - OFF - BEND, h[1] - 14 - BEND, 0)
            arc = np.stack([c[0] + BEND * np.sin(q), c[1] + BEND * np.cos(q), 6 * np.sin(q)], 1)
            tr.to(arc[0], V3(1, 0, 0), UPV, 0.4)
        else:                                                        # over the edge of the ledge: up a little, then down
            c = V3(X - OFF - BEND, h[1] - 26 + BEND, 0)
            arc = np.stack([c[0] + BEND * np.sin(q), c[1] - BEND * np.cos(q), 6 * np.sin(q)], 1)
            tr.to(arc[0], V3(1, 0, 0), UPV, 0.4)
        g = sm(q / (math.pi / 2))[:, None]
        tr.add(arc[1:], norm(UPV * (1 - g) + side * g)[1:])
        self.s_wall = tr.length()
        a = arc[-1]
        tr.to(a + V3(0, sg * 78, -2), V3(0, sg, -0.05), side, 0.34)
        self.s_push = tr.length()
        th0 = math.radians(158)
        e = tr.end()[0]
        self.y0 = e[1] + sg * 62 - (helix(th0, 0, sg)[1])
        d = norm(helix(th0 + 0.01, self.y0, sg) - helix(th0, self.y0, sg))
        up = lambda th: norm(ring_up(th, TAU, math.radians(16)))
        tr.to(helix(th0, self.y0, sg), d, up(th0), 0.45, 0.45)
        self.s_spiral = tr.length()
        # in: until the whole body is on the spiral; then the turn that repeats; then out
        turns_in = (LEN + 90) / ARC
        self.th_loop = th0 + 2 * math.pi * turns_in
        q = helix(np.linspace(th0, self.th_loop, 6000), 0, sg)      # (its length isn't even round a turn, seen from above)
        self.s_loop = self.s_spiral + float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())
        # out: it leaves as it goes left across the back
        lead = (math.radians(182) - self.th_loop) % (2 * math.pi)
        self.th_out = self.th_loop + lead + (2 * math.pi if lead < math.radians(70) else 0)
        th = np.linspace(th0, self.th_out, 1600)[1:]
        tr.add(helix(th, self.y0, sg), up(th))
        self.s_leave = tr.length()
        # the walk turned round, its tail end where the spiral lets go
        e, d, _ = tr.end()
        Q = WALK_P * MIRROR
        tail = Q[-1]
        self.shift = V3(e[0] - 92 - tail[0], e[1] + (-34 if sg < 0 else 40) - tail[1], 0)
        Q = Q + self.shift
        q1 = norm(Q[-2] - Q[-1])
        tr.to(Q[-1], q1, WALK_U[-1] * MIRROR, 0.45, 0.45)
        tr.add(Q[-2::-1], (WALK_U * MIRROR)[-2::-1]).done()
        self.tr = tr.soften(LEN + 3, self.s_spiral + 40, 9)
        self.tr.soften(self.s_leave - 40, self.tr.L - LEN - 3, 12)
        # the spiral going on for ever both ways, for the turn that repeats: the same arcs, on the same coil
        k = math.ceil((LEN + 400) / ARC)
        th = np.linspace(self.th_loop - 2 * math.pi * k, self.th_loop + 4 * math.pi, 5000)
        self.long = Track(helix(th, self.y0, sg), up(th)).done()
        self.long.x = self.long.x + (self.s_loop - self.long.L * k / (k + 2))
        # the feet point
        self.f0 = V3(CAM0[0], CAM0[1], 0)
        self.f_out = V3(-CAM0[0] + self.shift[0], CAM0[1] + self.shift[1], 0)
        hy = helix(self.th_loop, self.y0, sg)[1]
        self.f1 = V3(X, hy + 150, 0)                                  # at the start of the turn that repeats: under its middle
        ts, ar = self._times_in()
        self.fl_in = Flight(tr, ts, ar, IN_T, v0=185.0, v1=ARC / TURN_T)
        s1 = self.s_loop
        n = tr.L - s1
        self.fl_out = Flight(tr, [0, 0.9, 1.9, OUT_T], [s1, s1 + 0.36 * n, s1 + 0.78 * n, tr.L], OUT_T, v0=ARC / TURN_T, v1=185.0,
                             y0=self.fl_in.ya[-1])

    def _times_in(self):
        a, w, p, s = LEN, self.s_wall, self.s_push, self.s_loop
        # it gathers itself, springs, checks as it lands, runs up, pushes off
        return [0, 0.42, 0.98, 1.22, 1.62, IN_T], [a, a + 46, w - 6, w + 34, p + 26, s]


def way(sg):
    return kept(f'way{sg}', lambda: Way(sg))


def steps(w, S, tr):
    """The clouds up the spiral: one at the front of each turn and one at the back, popping up as the head comes
    and puffing away behind the hind feet. Returns [(arc, cloud)]."""
    out = []
    per = ARC / 2
    n0 = math.floor((S - LEN - w.s_spiral) / per) - 1
    for n in range(max(0, n0), n0 + 6):
        s = w.s_spiral + per * (n + 0.42)
        if tr is w.tr and s > w.s_leave - 10:
            break
        b = (S + 70 - s) / 95
        g = (S - LEG_S['hind near'] * LEN - 34 - s) / 90
        if b <= 0 or g >= 1:
            continue
        (p,), _ = tr.at(s)
        z = p[2]
        g = max(0.0, g)
        kk = 0.70 * (1 + 0.12 * z / R)
        c = p + V3(0, 47 + 20 * kk, 0)
        press = sum(math.exp(-((S - LEG_S[q] * LEN - s) / 26) ** 2) for q in LEGNAMES) / 2
        out.append((s, cloud(c[0], c[1], kk, op=min(1, 2.5 * b) * (1 - g) ** 1.5, g=0.05 + 0.75 * min(1.0, press), spread=g,
                             scale=pop(b) * (1 + 0.25 * g), z=z - 26)))
    return out


def step_leg(leg, tr, S, s):
    """The leg standing on the step at arc s."""
    side, front = LEG_SIDE[leg], leg.startswith('front')
    (p, p2), (u, _) = tr.at([s + (6 if front else -4), s + 7])
    t = norm(p2 - p)
    foot = p + V3(0, 44, 0) + np.cross(-t, u) * side * 9
    h = S - LEG_S[leg] * LEN
    (hp, hq), (hu, _) = tr.at([h, h + 1])
    ht = norm(hq - hp)
    hu = norm(hu - (hu @ ht) * ht)
    hv = np.cross(-ht, hu)
    r = w_at(LEG_S[leg])
    return bend_leg(hp - hu * 0.22 * r + hv * side * 0.62 * r, foot, ht * (1.0 if front else -0.7) + hv * side * 0.3)


def pose(w, S, t, fl, ft, ends, tr=None):
    """The dragon with its head at arc S. ends: (how much it is the walk at the start, at the end)."""
    P, U = (tr or w.tr).body(S)
    a, z = ends
    on_spiral = 1.0 if tr else float(sm((S - w.s_spiral + 30) / 120) * sm((w.s_leave + 40 - S) / 120))
    tr = tr or w.tr
    aim = norm(P[0] - P[3]) * 0.75 + (V3(0, -1, 0.1) if w.sg < 0 else V3(0, 0.35, 0.25))
    P = lift_neck(P, norm(aim), 0.55 * on_spiral, 7)
    P = tail_wag(P, 0.22 * math.sin(2 * math.pi * t / TURN_T) * on_spiral)
    yaw, pitch = fl.look(ft)
    if tr is w.tr and abs(t) < 0.45 and on_spiral > 0:                  # near the cuts, the head turns as the repeating turn's does
        y, p = kept(f'loop{w.sg}', lambda: _Loop(w)).look(t)
        k = 1 - float(sm(abs(t) / 0.45))
        yaw, pitch = yaw + (near_turn(y, yaw) - yaw) * k, pitch + (p - pitch) * k
    pit = pitch * (0.72 + 0.34 * win(S, LEN + 20, w.s_push + 80, 50)) + (-14 if w.sg < 0 else 4) * on_spiral
    pit = pit + (WALK_PITCH - pit) * max(a, z)
    yaw = yaw + (near_turn(WALK_YAW, yaw) - yaw) * a
    yaw = yaw + (near_turn(180 - WALK_YAW, yaw) - yaw) * z
    leap = win(S, LEN + 30, w.s_wall + 10, 40)
    m = face(jaw=5 + 16 * leap + 3 * math.sin(2 * math.pi * t / TURN_T), look=-1.6 if w.sg < 0 else 0.0,
             blink=pulse((t / TURN_T) % 1.0, 0.7, 0.07) * on_spiral, sway=1.1 * math.sin(2 * math.pi * t / TURN_T))
    m = mixface(m, WALK_FACE, max(a, z))
    # legs: springing and flying, running on the wall, stepping on each cloud
    ph = 2 * math.pi * t / TURN_T
    legs = {q: flying_leg(q, ph) for q in LEGNAMES}
    st = steps(w, S, tr)
    for q in LEGNAMES:
        h = S - LEG_S[q] * LEN
        wall = float(sm((h - w.s_wall + 26) / 26) * sm((w.s_push + 26 - h) / 26))
        if wall > 0.001:
            g = to_local(P, U, q, ground_leg(q, tr, S, 40.0, 38.0, 14.0))
            legs[q] = legs[q] + (g - legs[q]) * wall
        for s, _ in st:
            k = float(sm(1.6 - abs(h - s) / 24))
            if k > 0.001:
                g = to_local(P, U, q, step_leg(q, tr, S, s))
                legs[q] = legs[q] + (g - legs[q]) * k
        r = 26 if q.startswith('front') else -24                     # reaching out as it leaps, trailing behind
        lp = float(sm((h - LEN * (1 - LEG_S[q]) - 8) / 50) * sm((w.s_wall - 20 - h) / 30))
        far = legs[q].copy()
        far[2] = far[0] + V3(r * 1.35, -20, LEG_SIDE[q] * 8)
        legs[q] = legs[q] + (bend_leg(far[0], far[2], V3(1 if r > 0 else -0.6, 0, LEG_SIDE[q] * 0.3)) - legs[q]) * lp
    legs = mixlegs(legs, WALK_LEGS, a)
    legs = mixlegs(legs, TURNED_LEGS, z)
    return P, U, yaw, pit, m, legs, [c for _, c in st]


def _puffs(w, S, t, times):
    """Puffs of cloud knocked off the wall where its feet land and push."""
    from dragon_r5 import OPTIONS, wisp
    fx = []
    for t0, s, k in times:
        u = (t - t0) / 0.5
        if 0 < u < 1:
            (p,), _ = w.tr.at(s)
            for j, (dy, r) in enumerate(((-15, 1.0), (13, 0.8))):
                e = 1 - (1 - u) ** 2
                fx.append((X - 13 - 15 * e, p[1] + dy * (1 + 0.8 * e), 30, wisp(0, 0, k * r * (0.5 + 0.6 * e), OPTIONS['A'], round(0.95 * (1 - u) ** 1.2, 2)), 50))
    return fx


def _walk_clouds(t, shift=None):
    """The walk's own clouds as it leaves (they squash as it springs off, and puff away), or as it arrives."""
    out = []
    for it in WALK['items']:
        kind, x, y, k, op, z, spec = it
        spec = dict(spec or dict(g=0.08, scale=1.0, spread=0.0, presses=[]))
        if shift is None:
            g = float(sm((t - (0.12 if op < 0.9 else 0.62)) / 0.4))
            spec['g'] = spec['g'] + 0.75 * pulse(t, 0.44, 0.24)
            spec['spread'], spec['scale'], op = max(spec['spread'], g), spec['scale'] * (1 + 0.25 * g), op * (1 - g) ** 1.5
        else:
            b = (t - (OUT_T - 1.25 if x == max(i[1] for i in WALK['items']) else OUT_T - 1.75)) / 0.5
            x, y = -x + shift[0], y + shift[1]
            f = 1.0 if t < OUT_T - 0.35 else 1 - float(sm((t - OUT_T + 0.35) / 0.35))
            op, spec['scale'] = (op + (min(1.0, max(0.0, b) * 2.5) - op) * f), spec['scale'] * (pop(b) if b > 0 else 0.04)
            spec['spread'] *= (1 - f)
            spec['mirror'] = 1.0
        if op > 0.02:
            out.append(('cloud', x, y, k, round(float(op), 3), z, spec))
    return out


def way_in(t, sg):
    w = way(sg)
    S = w.fl_in.at(t)
    a = 1 - float(sm(t / 0.42))
    P, U, yaw, pit, m, legs, items = pose(w, S, t - IN_T, w.fl_in, t, (a, 0.0))
    if t < 0.62:                                                      # it gathers itself before it springs
        k = pulse(t, 0.3, 0.3)
        P = P + V3(-6, 9, 0) * k * np.linspace(1, 0.3, len(P))[:, None]
    return pose_of(P, U, yaw, pit, m, legs, _walk_clouds(t) + items, _puffs(w, S, t, ((1.02, w.s_wall + 6, 1.0), (1.36, w.s_wall + 18, 0.9), (1.68, w.s_push, 0.8))))


class _Loop:
    """The head's turn on the spiral: the same each time round."""

    def __init__(self, w):
        self.w = w
        ts = np.arange(0, 1, 1 / 64)
        ya, pi_ = [], []
        for u in np.concatenate([ts - 1, ts, ts + 1]):
            y, p = look_of(w.long.body(w.s_loop + ARC * u)[0])
            ya.append(near_turn(y, ya[-1] if ya else w.fl_in.ya[-1] - 360))
            pi_.append(p)
        k = np.exp(-0.5 * (np.arange(-12, 13) / 4.0) ** 2)
        k /= k.sum()
        self.x = np.concatenate([ts - 1, ts, ts + 1]) * TURN_T
        self.ya, self.pi = np.convolve(ya, k, 'same'), np.convolve(pi_, k, 'same')

    def look(self, t):
        return float(np.interp(t, self.x, self.ya)), float(np.interp(t, self.x, self.pi))


def spiral(t, sg):
    w = way(sg)
    u = t % TURN_T
    P, U, yaw, pit, m, legs, items = pose(w, w.s_loop + ARC * u / TURN_T, u, kept(f'loop{sg}', lambda: _Loop(w)), u, (0.0, 0.0), w.long)
    return pose_of(P, U, yaw, pit, m, legs, items)


def way_out(t, sg):
    w = way(sg)
    S = w.fl_out.at(t)
    z = float(sm((t - OUT_T + 0.75) / 0.7))
    P, U, yaw, pit, m, legs, items = pose(w, S, t, w.fl_out, t, (0.0, z))
    return pose_of(P, U, yaw, pit, m, legs, items + _walk_clouds(t, w.shift))


# the feet point at time t of each clip, in this space
def feet_in(t, sg):
    w = way(sg)
    g = float(sm((t - 0.5) / (IN_T - 0.5)))
    # by the end it is climbing at the spiral's own speed
    v = sg * RISE / TURN_T
    u = max(0.0, t - (IN_T - 0.8))
    x = CAM0[0] + (X - CAM0[0]) * float(sm((t - 0.35) / 1.1))
    f = w.f1[1] - v * 0.4
    y = CAM0[1] + (f - CAM0[1]) * float(sm((t - 0.7) / (IN_T - 0.7)))
    y += v * (u * u / 1.6)
    return V3(x, y, 0)


def feet_loop(t, sg):
    return way(sg).f1 + V3(0, sg * RISE * t / TURN_T, 0)


def feet_out(t, sg):
    w = way(sg)
    v = sg * RISE / TURN_T
    u = min(t, 0.8)
    p = w.f1 + V3(0, v * (u - u * u / 1.6), 0)
    q = w.f1 + V3(0, v * 0.4, 0)
    g = float(sm((t - 0.3) / (OUT_T - 0.3)))
    return p + (w.f_out - q) * g


def climbin(t):
    return way_in(t, -1)


def climb(t):
    return spiral(t, -1)


def climbout(t):
    return way_out(t, -1)


def divein(t):
    return way_in(t, 1)


def descend(t):
    return spiral(t, 1)


def diveout(t):
    return way_out(t, 1)
