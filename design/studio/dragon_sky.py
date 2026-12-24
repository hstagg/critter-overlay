"""The dragon's two rarest sights: a unicorn's ride, and two dragons together.

aurora. "Unicorn interaction needs a lot more thought, this is two legendaries, it's very very rare" (the developer,
2026-12-23). The dragon bows; the unicorn's horn lights; it takes off, swoops round and comes in low; the unicorn leaps
on its back, and they fly a great loop right round the sky with the northern lights streaming off the dragon's back.
It sets the unicorn down where it stood, in a burst of stars, and goes home to its cloud. The clip has a path: the
game's window flies the loop with them.

twin. "Dragon on dragon also needs a brainstorm for something cooler and less janky". Two dragons bow and take off;
they wind up round each other in a double spiral, a pearl rising in the middle; at the top they circle it nose to tail
(and, rarely, one nips the other's tail, for berries); then they draw back either side, breathe on it together, and it
bursts into fireworks in their two colours (drawn by the game: godot/dragon_pairs.gd). They go home to their clouds.
Four clips each, all along one track a dragon, so nothing jumps:

    twin-up / twin-upb     from rest to the ring at the top
    twin-ring              once round it (the other is half a turn on: the same frames)
    twin-bite / twin-bitten   once round with the nip
    twin-end / twin-endb   drawing back, the breath, and home

Both dragons are drawn in one window, in a far and a near layer each, so they pass behind and in front of each other
and of the pearl. The space is the ring's: x 0 its middle, y the rest's (dragon_track.py).
"""
import math

import numpy as np

import dragon_acts as A
import dragon_moves as V
import dragon_r5
import dragon_together as G
import dragon_turn                                   # noqa: F401  its clouds can be drawn mirrored
from dragon3d import norm
from dragon_track import (BONE, CLOUD, J_IN, LEG_S, LEGNAMES, LEN, LR, N, REST_FACE, REST_LEGS, REST_P, REST_PITCH, REST_U, SI,
                          SIR, UPV, V3, Flight, Track, body_up, cloud, face, flying_leg, home, kept, lift_neck, mixface,
                          mixlegs, near_turn, pchip, pose_of, pulse, reach_tail, mouth_at, rest_track, ring_up, ringpt,
                          settle_tail, sm, tail_wag, win)

FLOOR_Y = G.FLOOR_Y

# --- the unicorn's ride --------------------------------------------------------------------------------------
AURORA_T, AUR_FPS = 14.6, 15                      # fewer frames than the rest: it is long, and each is big
STAND_U = 330.0                                   # where the unicorn stands
LOOP = (455.0, -365.0, 400.0)                     # the great loop: its middle and size
MOUNT, OFF = 3.75, 10.3                           # it is on the dragon's back; it leaps off
SEAT = 172.0                                      # how far behind the dragon's head it rides
UNI_K, AUR_G = 0.80, 1.45
LIGHTS = ('#7CF5C0', '#58D6F2', '#8E8CF5', '#E58BF0')


def _aurora_flight():
    tr = rest_track()
    low = 58.0
    tr.to(V3(150, -250, -30), V3(-0.1, -1, -0.2), V3(-0.9, -0.2, 0.4), 0.5)
    tr.to(V3(-30, -350, -30), V3(-1, 0.05, 0), UPV * V3(1, 1, 1), 0.55)
    tr.to(V3(-215, -140, 0), V3(-0.05, 1, 0.1), V3(-0.95, -0.1, 0.3), 0.5)
    tr.to(V3(20, low, 0), V3(1, 0.02, 0), UPV, 0.55)
    tr.to(V3(LOOP[0], low - 8, 0), V3(1, 0, 0), UPV, 0.35)
    a = tr.length()                                               # the bottom of the loop
    th = np.linspace(0, 2 * math.pi, 1400)[1:]
    cx, cy, r = LOOP
    wave = 15 * np.sin(7 * th) * np.sin(th / 2) ** 0.5            # it ripples as it goes
    P = np.stack([cx + (r + wave) * np.sin(th), low - 8 - r + (r + wave) * np.cos(th), 24 * np.sin(th)], 1)
    U = norm(np.stack([-np.sin(th), -np.cos(th), np.full(len(th), 0.32)], 1))
    tr.add(P, U)
    b = tr.length()
    tr.to(V3(705, -130, -10), V3(0, -1, -0.1), V3(-0.9, -0.2, 0.35), 0.55)
    tr.to(V3(470, -330, -20), V3(-1, 0.02, 0), UPV, 0.55)
    home(tr, 165, -70).soften(LR + 4, tr.L - 330, 14)
    n = tr.L
    return Flight(tr, [0, 1.15, 2.3, MOUNT, 4.7, 9.4, OFF, 11.6, 13.0, AURORA_T],
                  [LR, LR, LR + 0.40 * (a - LR), a - 90, a + 230, b - 330, b + 40, b + 0.40 * (n - b), b + 0.80 * (n - b), n], AURORA_T, si=SIR), a, b


def _aur_g(t):
    return 1 + (AUR_G - 1) * float(np.clip(sm((t - 1.4) / 1.8) - sm((t - 10.6) / 2.0), 0, 1))


def aurora_feet(t):
    """The feet point follows the dragon: under the middle of its body in the air."""
    fl, _, _ = kept('aurora', _aurora_flight)
    n = kept('aurora_way', _aurora_way)
    x = np.arange(len(n)) / 30
    return V3(float(np.interp(t, x, n[:, 0])), float(np.interp(t, x, n[:, 1])), 0)


def _aurora_way():
    fl, _, _ = kept('aurora', _aurora_flight)
    from dragon_set import REST_FEET
    out = []
    for i in range(int(AURORA_T * 30) + 2):
        t = i / 30
        P, _ = fl.body(t)
        w = float(np.clip(sm((t - 1.3) / 1.6) - sm((t - 11.8) / 2.0), 0, 1))
        lo, hi = P.min(0), P.max(0)
        m = (lo + hi) / 2
        out.append([REST_FEET[0] + (m[0] - REST_FEET[0]) * w, REST_FEET[1] + (m[1] + 170 - REST_FEET[1]) * w])
    out = np.array(out)
    k = np.exp(-0.5 * (np.arange(-18, 19) / 8.0) ** 2)
    k /= k.sum()
    smooth_ = np.stack([np.convolve(np.pad(out[:, j], 18, mode='edge'), k, 'valid') for j in range(2)], 1)
    ends = np.minimum(np.arange(len(out)), np.arange(len(out))[::-1])[:, None] / 20.0
    return out + (smooth_ - out) * sm(ends)


def _lights(P, U, k, t, on):
    """The northern lights: curtains of light standing off its back, rippling, brightest low down."""
    if on <= 0.01:
        return []
    o, x0, y0 = '', P[13][0], P[13][1]
    s = SI / LEN
    w = np.array([V.D_width(v) for v in SI]) * k
    env = np.sin(math.pi * np.clip((s - 0.10) / 0.86, 0, 1)) ** 0.6
    for c, col in enumerate(LIGHTS):
        ph = 2.1 * t + 1.7 * c
        h = (58 + 26 * np.sin(9 * s - 1.7 * ph) + 15 * np.sin(17 * s + 2.3 * ph + c)) * env * k * (0.72 + 0.16 * c)
        lean = 20 * np.sin(6 * s - ph) * env
        T = norm(np.gradient(P, axis=0))
        for j in range(5):                                         # each a stack of thinner, taller sheets
            g = (j + 1) / 5
            top = P + U * (w * 0.6 + h * g)[:, None] + T * (lean * g)[:, None]
            low = P + U * (w * 0.5)[:, None]
            d = 'M' + ' L'.join(f'{x - x0:.1f} {y - y0:.1f}' for x, y, _ in top) + ' L' + ' L'.join(f'{x - x0:.1f} {y - y0:.1f}' for x, y, _ in low[::-1]) + ' Z'
            o += f'<path d="{d}" fill="{col}" opacity="{0.17 * on:.3f}"/>'
    return [(x0, y0, -70.0, o, 460)]


def _sparkles(t, at, u, n=12, r=150.0, cols=('#FFF1A8', '#BFF7E0', '#F3C6FF')):
    """A burst of stars, u 0..1."""
    if not 0 < u < 1:
        return []
    out, e = [], 1 - (1 - u) ** 2.4
    for i in range(n):
        a = 2 * math.pi * i / n + 0.4 * (i % 3)
        q = r * (0.55 + 0.45 * ((i * 7) % 5) / 4) * e
        out.append((at[0] + q * math.cos(a), at[1] + q * math.sin(a) * 0.8 + 50 * u * u, 80, A.star((15 if i % 2 else 10) * (1 - u) ** 0.5, 1 - u, 200 * u + 40 * i, cols[i % 3]), 20))
    return out


def aurora(t):
    fl, a_, b_ = kept('aurora', _aurora_flight)
    P, U = fl.body(t)
    fly = win(t, 1.3, 12.6, 0.6)
    # it swims through the air: a wave running down it from the neck
    swim = 21 * win(t, 1.6, 12.2, 0.8) * sm((SI - 40) / 120) * (1 + 0.25 * np.clip((SI - 300) / 120, 0, 1))
    T_ = norm(np.gradient(P, axis=0))
    across = norm(np.cross(T_, np.cross(U, T_)))
    P = P + across * (swim * np.sin(2 * math.pi * (SI / 185 - 0.95 * t)))[:, None]
    P = V.anchored(P, norm(np.diff(P, axis=0)), 13)
    P, U = settle_tail(P, U, float(sm((t - 13.0) / 1.5)), J_IN - 1, REST_P, REST_U)
    ride = win(t, MOUNT - 0.2, OFF, 0.3)
    bow = win(t, 0.12, 1.1, 0.35)
    yaw, pitch = fl.look(t)
    a, z = float(sm((t - 1.15) / 0.5)), float(sm((t - 13.3) / 0.9))
    ya, pit = yaw * a, REST_PITCH + (pitch * 0.92 - REST_PITCH) * a
    # going over the top of the loop its head goes over with it: past upright the turn is made on the page
    S = fl.at(t)
    roll = 0.0
    if a_ - 40 < S < b_ + 40:
        h = norm(P[0] - P[3])
        roll = near_turn(math.degrees(math.atan2(h[1], h[0])), kept('roll_at', dict).get('last', 0.0))
        prog = np.clip((S - a_) / (b_ - a_), 0, 1)
        roll = near_turn(roll, -360 * prog)
        ya, pit = 0.0 + 10 * math.sin(2.2 * t), 0.0
        g = float(sm((S - a_ + 40) / 40) * sm((b_ + 40 - S) / 40))
        ya, pit, roll = ya * g, (pitch * 0.92) * (1 - g), roll * g if abs(roll) < 60 else roll
    ya += (near_turn(0, ya) - ya) * z
    pit += (REST_PITCH - pit) * z + 24 * bow
    m = mixface(REST_FACE, face(jaw=5 + 9 * ride * (0.5 + 0.5 * math.sin(3 * t)), look=-1.6 * ride, blink=bow, smile=1.0, sway=1.6 * math.sin(5 * t) * fly,
                                happy=1.0 if 5.6 < t < 6.6 or 10.9 < t < 11.8 else 0.0), win(t, 0.1, 14.3, 0.3))
    legs = mixlegs(REST_LEGS, {q: flying_leg(q, 6.0 * t) for q in LEGNAMES}, {q: float(sm((t - 1.3 - 0.5 * LEG_S[q]) / 0.45)) for q in LEGNAMES})
    legs = mixlegs(legs, REST_LEGS, {q: float(sm((t - 13.3 - 0.35 * LEG_S[q]) / 0.6)) for q in LEGNAMES})
    c = float(np.clip(sm((t - 2.0) / 0.6) - sm((t - 12.0) / 0.6), 0, 1))              # its cloud waits out of the picture
    items = [cloud(g=0.08 + 0.12 * pulse(t, 1.5, 0.3) + 0.12 * pulse(t, 14.0, 0.4), op=1 - c, spread=0.7 * c, scale=1 + 0.2 * c)] if c < 0.98 else []
    ps = pose_of(P, U, ya, pit, m, legs, items, roll=roll)
    g = _aur_g(t)
    ps = G.grown(ps, g, P[13])
    Q = np.asarray(ps['p3'])
    ps['fx'] = _lights(Q, U, g, t, win(t, 2.6, 11.2, 0.9))
    if ride > 0.1:                                                 # stardust shaken off as they go
        for i in range(9):
            u = (t * 0.8 + i / 9) % 1.0
            q = Q[-1] if i % 3 == 0 else Q[int(8 + (i * 5) % 24)]
            ps['fx'].append((q[0] + 26 * math.sin(i * 2.1 + 3 * u), q[1] - 20 + 70 * u, 60 if i % 2 else -60, A.star(9 * math.sin(math.pi * u), ride, 60 * u + 30 * i, '#FFF6C8'), 16))
    ps['fx'] += _sparkles(t, (STAND_U, 0), (t - 10.95) / 0.95)
    ps['fx'] += _sparkles(t, (STAND_U + 40, -75), (t - 0.75) / 0.8, 8, 80.0)
    ps['fx'] += _sparkles(t, (Q[13][0], Q[13][1] - 80), (t - MOUNT + 0.05) / 0.8, 10, 120.0)
    return ps


RIDER_FROM = round((MOUNT - 0.6) * AUR_FPS) / AUR_FPS   # on a frame of the clip: the two are placed by the same frames


def rider_path():
    """The unicorn: it leaps on as the dragon comes under it, rides, and leaps off where it stood."""
    out = []
    t0 = RIDER_FROM
    for i in range(round((AURORA_T - t0) * AUR_FPS) + 1):
        t = t0 + i / AUR_FPS
        q = min(max(t, MOUNT), OFF)
        ps = aurora(q)
        P, U = np.asarray(ps['p3']), np.asarray(ps['up'])
        j = SEAT / BONE
        n = int(j)
        p = P[n] + (P[n + 1] - P[n]) * (j - n)
        u = norm(U[n] * V3(1, 1, 0))
        top = p + u * (V.D_width(SEAT) * ps['k'][0] * 0.80 if ps.get('k') is not None else 16.0)
        h = norm(P[n - 3] - P[n + 3])
        turn = near_turn(math.degrees(math.atan2(h[1], h[0])), out[-1][2] if out else 0.0)
        if t < MOUNT:
            v = (t - t0) / (MOUNT - t0)
            out.append([STAND_U + (top[0] - STAND_U) * v, FLOOR_Y + (top[1] - FLOOR_Y) * v - 620 * v * (1 - v), turn * v, 1 + (UNI_K - 1) * v])
        elif t <= OFF:
            last = [top[0], top[1], turn, UNI_K]
            out.append(last)
        else:
            v = min(1.0, (t - OFF) / 0.75)
            whole = near_turn(0, last[2])
            out.append([last[0] + (STAND_U - last[0]) * v, last[1] + (FLOOR_Y - last[1]) * v - 640 * v * (1 - v), last[2] + (whole - last[2]) * v, UNI_K + (1 - UNI_K) * v])
    return out


# --- two dragons ------------------------------------------------------------------------------------------------
UP_T, END_T = 7.2, 9.0
RR = (2 * LEN + 2 * 40.0) / (2 * math.pi)           # the ring at the top: both of them, nose to tail
RTAU = math.radians(33)
RY = -372.0                                         # how high it is
APART = 192.0                                       # each one's rest, either side of the middle
SR, SRISE = 146.0, 232.0                            # the double spiral: wide enough to see that there are two of them
STAU = math.radians(20)
RING_T = 3.4
NIP = 0.60                                          # of the ring clip: the nip lands
BANK = math.radians(24)
RINGPOS = 2 * math.pi * RR                          # once round
M = V3(-1, 1, 1)
SWAP = {'front near': 'front far', 'front far': 'front near', 'hind near': 'hind far', 'hind far': 'hind near'}
REST_LEGS_M = {q: REST_LEGS[SWAP[q]] * V3(1, 1, -1) + V3((LEG_S[q] - LEG_S[SWAP[q]]) * LEN, 0, 0) for q in LEGNAMES}


class Twin:
    """One of the two: side -1 rests on the left facing right, 1 on the right facing left. In the air they are half a
    turn apart round the same middle."""

    def __init__(self, side):
        self.side = side
        f = V3(1, 1, 1) if side < 0 else M
        at = V3(side * APART, 0, 0)
        self.P0, self.U0 = REST_P * f + at, REST_U * f
        half = 0.0 if side < 0 else math.pi
        tr = Track(self.P0[::-1], self.U0[::-1])
        # up and in, onto the spiral
        th0 = half + math.radians(12)
        self.turns = 1.30
        th = np.linspace(th0, th0 + 2 * math.pi * self.turns, 1800)
        H = ringpt(th, SR, 0, 0, STAU)
        H[:, 1] += -76 - SRISE * (th - th0) / (2 * math.pi)
        U = ring_up(th, STAU, BANK * 0.6)
        tr.to(H[0], norm(H[3] - H[0]), U[0], 0.5, 0.5)
        tr.add(H[1:], U[1:])
        # out onto the ring at the top
        thr = half + math.radians(-40) + 2 * math.pi * math.ceil((th[-1] + math.radians(160) - half) / (2 * math.pi))
        r = lambda q: ringpt(q, RR, 0, RY, RTAU)
        tr.to(r(thr), norm(r(thr + 0.01) - r(thr)), ring_up(thr, RTAU, BANK), 0.45, 0.45)
        on = tr.length()
        # on it till the whole body is, its head at `half`; three times round is room for all; then off
        self.s_ring = on + LEN + 60
        th_ring = thr + (self.s_ring - on) / RR
        self.s_ring += ((half - th_ring) % (2 * math.pi)) * RR
        self.th_ring = thr + (self.s_ring - on) / RR
        th = np.linspace(thr, self.th_ring + math.radians(262), 3000)[1:]
        self.s_off = on + RR * (th[-1] - thr)
        tr.add(r(th), ring_up(th, RTAU, BANK))
        # in from its own side to face the pearl
        s = -side                                                    # the way it faces
        self.face_at = V3(side * 178, RY + 6, 0)
        tr.to(self.face_at, V3(s, -0.06, 0), UPV, 0.45, 0.6)
        self.s_face = tr.length()
        # home: over and back, down past the far end of its cloud and round it
        tr.to(V3(side * 70, RY - 118, -34), V3(-0.4 * s, -1, -0.2), V3(-0.8 * s, -0.4, 0.4), 0.55)
        tr.to(V3(side * 230, RY - 150, -20), V3(-s, 0.25, 0), UPV, 0.5)
        tr.to(at + V3(136 * s, -70, 6), V3(0.12 * s, 1, -0.3), V3(0.75 * s, -0.55, 0.4), 0.55)
        e = self.P0[J_IN]
        tr.to(e, norm(self.P0[J_IN - 1] - e), self.U0[J_IN], 0.62, 0.55)
        tr.add(self.P0[J_IN - 1::-1], self.U0[J_IN - 1::-1]).done()
        tr.soften(LR + 4, on - 20, 12)
        tr.soften(self.s_off - 40, tr.L - 330, 13)
        self.tr = tr
        v = RINGPOS / RING_T
        self.up = Flight(tr, [0, 0.7, 2.0, 5.2, UP_T], [LR, LR, LR + 260, self.s_ring - 2.0 * v * 0.99, self.s_ring], UP_T, v1=v, y0=0 if side < 0 else 180, si=SIR)
        n = tr.L - self.s_face
        q = 0.12 if side > 0 else -0.12
        self.end = Flight(tr, [0, 2.35, 4.5, 6.2 + q, 7.7 + q, END_T], [self.s_ring, self.s_face, self.s_face + 6, self.s_face + 0.42 * n, self.s_face + 0.82 * n, tr.L], END_T,
                          v0=v, y0=self.up.ya[-1], si=SIR)


def twin(side):
    return kept(f'twin{side}', lambda: Twin(side))


def _ring_look(side, u):
    """The head's turn on the ring, u of the way round: worked out from the ring itself."""
    w = twin(side)
    P = ringpt(w.th_ring + 2 * math.pi * u - SI[:4] / RR, RR, 0, RY, RTAU)
    f = norm(P[0] - P[2])
    return math.degrees(math.atan2(f[2], f[0])), math.degrees(math.atan2(f[1], math.hypot(f[0], f[2])))


def _on_ring(side, u, surge=0.0):
    w = twin(side)
    th = w.th_ring + 2 * math.pi * u + surge / RR - SIR / RR
    P = ringpt(th, RR, 0, RY, RTAU)
    return P, ring_up(th, RTAU, BANK)


def _twin_pose(w, P, U, yaw, pit, m, legs, items, fx=(), fire=None):
    return pose_of(P, U, yaw, pit, m, legs, items, fx, z0=0.0, fire=fire)


def _my_cloud(side, op=1.0, g=0.08, spread=0.0, scale=1.0):
    kind, x, y, k, o, z, spec = cloud(op=op, g=g, spread=spread, scale=scale)
    if side > 0:
        spec['mirror'] = 1.0
    return (kind, x * -side + side * APART, y, k, o, z, spec)


def twin_up(t, side=-1):
    w = twin(side)
    P, U = w.up.body(t)
    bow = win(t, 0.05, 0.75, 0.28)
    yaw, pitch = w.up.look(t)
    rest_yaw = 0.0 if side < 0 else 180.0
    a = float(sm((t - 0.65) / 0.5))
    e = float(sm((t - UP_T + 0.7) / 0.65))
    ry, rp = _ring_look(side, (t - UP_T) / RING_T)
    ya, pit = near_turn(rest_yaw, yaw) + (yaw - near_turn(rest_yaw, yaw)) * a, REST_PITCH + (pitch * 0.85 - REST_PITCH) * a + 26 * bow
    ya, pit = ya + (near_turn(ry, ya) - ya) * e, pit + (rp * 0.85 - pit) * e
    m = mixface(REST_FACE, _ring_face(t - UP_T), float(sm((t - 0.1) / 0.5)))
    m['blink'] = max(m['blink'], 0.95 * bow)
    legs = mixlegs(REST_LEGS if side < 0 else REST_LEGS_M, _air(t - UP_T), {q: float(sm((t - 0.8 - 0.5 * LEG_S[q]) / 0.45)) for q in LEGNAMES})
    g = float(sm((t - 2.0) / 0.6))
    items = [_my_cloud(side, 1 - g, 0.08 + 0.12 * pulse(t, 1.0, 0.3), g, 1 + 0.25 * g)] if g < 0.98 else []
    return _twin_pose(w, P, U, ya, pit, m, legs, items)


def _air(t):
    return {q: flying_leg(q, 2 * math.pi * 4 * t / RING_T) for q in LEGNAMES}


def _ring_face(t):
    return face(jaw=5 + 3 * math.sin(2 * math.pi * 2 * t / RING_T), sway=1.3 * math.sin(2 * math.pi * 2 * t / RING_T), smile=0.6)


def twin_ring(t):
    """Once round the ring: the first one's; the other plays it half a turn on."""
    u = t / RING_T
    P, U = _on_ring(-1, u)
    y, p = _ring_look(-1, u)
    return _twin_pose(None, P, U, y, p * 0.85, _ring_face(t), _air(t), [])


def twin_bite(t, side=-1):
    """Once round, with the nip: the first darts on after the other's tail tip, snaps, and drops back, smug. (side 1:
    the other, whose tail flicks out, teasing; bitten, it jerks and looks round, eyes wide.)"""
    u = t / RING_T
    at = NIP * RING_T
    lunge = win(t, at - 0.55, at + 0.30, 0.28)
    snap = win(t, at - 0.02, at + 0.28, 0.05)
    tease = win(t, at - 1.0, at + 0.1, 0.4)
    yelp = win(t, at, at + 0.75, 0.12)
    if side < 0:
        P, U = _on_ring(-1, u, 52 * lunge)
        y, p = _ring_look(-1, u + 52 * lunge / RINGPOS)
        smug = win(t, at + 0.35, RING_T - 0.05, 0.25)
        m = _ring_face(t)
        m.update(jaw=m['jaw'] * (1 - snap) + 24 * lunge * (1 - snap), bite=snap, happy=1.0 if smug > 0.5 else 0.0, wide=0.0, smile=max(0.6, smug))
        return _twin_pose(None, P, U, y, p * 0.85 - 6 * lunge, m, _air(t), [])
    P, U = _on_ring(1, u)
    P = tail_wag(P, 0.5 * tease * math.sin(9 * t) - 0.9 * yelp * math.exp(-3 * max(0.0, t - at)) * math.cos(22 * (t - at)), 11)
    if snap > 0.01:                                                # its tail, in the other's jaws
        o = twin_bite(t, -1)
        P = reach_tail(P, mouth_at(np.asarray(o['p3']), o['head']['yaw'], o['head']['pitch']), snap)
    y, p = _ring_look(1, u)
    side_ = 95 if math.sin(math.radians(_ring_look(1, NIP)[0] + 60)) > 0 else -95      # over one shoulder, whichever it was when it was bitten
    m = _ring_face(t)
    m.update(jaw=m['jaw'] + 20 * yelp, wide=yelp, look=-1.5 * yelp)
    fx = []
    if 0 < (t - at) / 0.5 < 1:
        fx.append((P[-1][0], P[-1][1], P[-1][2] + 40, V.burst((t - at) / 0.5, 1.3), 80))
    return _twin_pose(None, P, U, y + side_ * win(t, at, at + 1.0, 0.3), p * 0.85 - 12 * yelp, m, _air(t), [], fx)


BLOW_AT, BURST_AT = 3.35, 4.35                     # the breath meets the pearl; it bursts


def twin_end(t, side=-1):
    w = twin(side)
    P, U = w.end.body(t)
    faced = win(t, 1.9, 4.9, 0.5)
    P = P + V3(0, 7 * math.sin(2.6 * t + (0.6 if side > 0 else 0)) * faced, 0) * np.linspace(1, 0.4, len(P))[:, None]
    swim = 17 * win(t, 4.7, 8.0, 0.7) * sm((SI - 30) / 110)            # swimming down, never a pole
    if swim.max() > 0.05:
        T_ = norm(np.gradient(P, axis=0))
        P = P + norm(np.cross(T_, np.cross(U, T_))) * (swim * np.sin(2 * math.pi * (SI / 190 - 0.9 * t + (0.3 if side > 0 else 0))))[:, None]
        P = V.anchored(P, norm(np.diff(P, axis=0)), 13)
    # its own tail end settles as the rest's
    P, U = settle_tail(P, U, float(sm((t - 7.4) / 1.5)), J_IN - 1, w.P0, w.U0)
    to = 0.0 if side < 0 else 180.0
    yaw, pitch = w.end.look(t)
    ry, rp = _ring_look(side, t / RING_T)
    s = float(sm(t / 0.6))
    ya, pit = near_turn(ry, yaw) + (yaw - near_turn(ry, yaw)) * s, rp * 0.85 + (pitch - rp) * 0.85 * s
    breath, blow = win(t, 2.55, BLOW_AT, 0.35), win(t, BLOW_AT - 0.05, BURST_AT + 0.05, 0.12)
    wow = win(t, BURST_AT, 5.7, 0.2)
    ya = ya + (near_turn(to, ya) - ya) * faced
    pit = pit + (-2 - 16 * breath + 4 * blow - 14 * wow - pit) * faced
    z = float(sm((t - 7.8) / 0.9))
    ya, pit = ya + (near_turn(to, ya) - ya) * z, pit + (REST_PITCH - pit) * z
    m = mixface(_ring_face(t), face(jaw=4 + 4 * breath + 26 * blow + 14 * wow, blink=0.8 * breath, look=-2.0 * wow, wide=wow * (t < 5.0), happy=1.0 if 5.0 < t < 5.8 else 0.0,
                                    smile=1.0), float(sm(t / 0.5)))
    m = mixface(m, REST_FACE, float(sm((t - 8.2) / 0.7)))
    legs = mixlegs(_air(t), REST_LEGS if side < 0 else REST_LEGS_M, {q: float(sm((t - 7.8 - 0.35 * LEG_S[q]) / 0.6)) for q in LEGNAMES})
    c = (t - 5.6) / 0.55
    items = [_my_cloud(side, min(1, 2.5 * c), 0.08 + 0.12 * pulse(t, 8.3, 0.4), 0.0, V.pop(c))] if c > 0 else []
    fire = None
    if t > BLOW_AT - 0.12:
        gone = (t - BURST_AT) / 0.45
        fire = (0.40, t * 2.0, float(sm((t - BLOW_AT + 0.12) / 0.3)), min(1.0, max(0.0, gone))) if gone < 1 else None
    return _twin_pose(w, P, U, ya, pit, m, legs, items, fire=fire)


def pearl_way(clip):
    """Where the pearl is at each frame of a clip, and how big and bright: [[x, y, size, glow], ..]."""
    out = []
    n = {'up': UP_T, 'end': END_T}[clip]
    for i in range(int(n * 20) + 1):
        t = i / 20
        if clip == 'up':
            g = float(sm((t - 1.1) / 0.7))                              # it leads them up, just out of reach
            head = np.mean([np.asarray(twin(s).up.body(t)[0])[0][1] for s in (-1, 1)])
            y = min(-60.0, head - 74) if t < 6.0 else RY
            out.append([0.0, y, g, g])
        else:
            hot = float(sm((t - BLOW_AT) / (BURST_AT - BLOW_AT)))
            out.append([0.0, RY, (1 + 0.55 * hot + 0.06 * hot * math.sin(40 * t)) if t < BURST_AT else 0.0, 1 + hot])
    if clip == 'up':                                               # no corners in its way up
        y = np.array([q[1] for q in out])
        k = np.exp(-0.5 * (np.arange(-14, 15) / 6.0) ** 2)
        y = np.convolve(np.pad(np.minimum.accumulate(np.maximum(y, RY)), 14, mode='edge'), k / k.sum(), 'valid')
        out = [[q[0], float(v), q[2], q[3]] for q, v in zip(out, y)]
    return out


def pearl_svg(k):
    """The pearl they wind round, a glow that pulses: k 0..1 round its loop."""
    g = 0.75 + 0.25 * math.sin(2 * math.pi * k)
    halo = ('<defs><radialGradient id="pg"><stop offset="0.2" stop-color="#FFF6D8" stop-opacity="%.2f"/><stop offset="0.55" stop-color="#FFE7A6" stop-opacity="%.2f"/>'
            '<stop offset="1" stop-color="#FFE7A6" stop-opacity="0"/></radialGradient></defs><circle r="%.1f" fill="url(#pg)"/>') % (0.75 * g, 0.28 * g, 74 + 8 * g)
    return halo + A.pearl(24.0, 1.0, 0.0)


def scripts(feet):
    def fu(x, y):
        return [round((x - feet[0]) * G.SCALE, 1), round((y - feet[1]) * G.SCALE, 1)]
    return {'aurora': {'partner': 'unicorn', 'side': 1, 'stand': fu(STAND_U, FLOOR_Y), 'after': 0.8, 'lent': True, 'hinge': 'feet',
                       'guest_from': RIDER_FROM,
                       'do': [[0.3, ['prance', 'hello'], 1.6], [2.0, ['look_at_cursor', 'sit_and_look'], 0.8], [MOUNT - 0.65, ['trot'], 1],
                              [OFF + 0.95, ['prance', 'hello'], 2.0]]}}
