"""The dragon's own big moves, worked out in space (dragon_track.py has the tools,
dragon3d.py draws them).

The developer's notes on the first film (2026-12-23), and what each became:

- stretch: "the full length should extend in a natural fashion instead of
  staying curled down". The coil unrolls from the middle out until the whole
  dragon lies long over its cloud, trembles, yawns, and rolls up again.
- tailchase: "it cannot be sat on the cloud, it is a flying action: it starts
  flying in circles and slowly gets close enough to bite its own tail". It
  sees its tail, takes off after it, circles faster and tighter, catches it and
  goes round as a ring, notices, lets go and comes back round its cloud.
- coil and wake: "slow down the curling up". It rises, circles above the cloud
  as a cat does, lays its coils down one outside the other and puts its head
  down last. Waking, it draws itself out of the pile, head first.
- thrown, dizzy, drop: "make the head the shaky, dizzy part rather than the
  whole body, then add an animation where the cloud spawns in and he crawls in
  to resting position while dizzy". Just so.
"""
import math

import numpy as np

import dragon_acts as A
from common import OL
from dragon3d import norm, width
from dragon_track import (BONE, CLOUD, J_IN, LEG_S, LEG_SIDE, LEGNAMES, LEN, LR, N, REST_FACE, REST_LEGS, REST_P, REST_PITCH,
                          REST_U, SI, SIR, UPV, V3, Flight, Track, anchored, bend_leg, body_up, cloud, face, flail, flying_leg,
                          ground_leg, hip_of, home, kept, look_of, mixface, mixlegs, mouth_at, near_turn, pchip, pitched, pop,
                          pose_of, pulse, reach_tail, rest_track, ring_up, ringpt, settle_tail, sm, stars, tail_wag, to_local,
                          tucked_leg, turn_to, walkbones, win)

def D_width(s):
    """How thick the body is, s units from the head."""
    return float(width(s / LEN, 92 / LEN + 0.02)[0])


# --- 1. stretch --------------------------------------------------------------------------------------
STRETCH_T = 6.4
ANCHOR = 13                                     # the point of the spine that stays on the cloud's top


def _long():
    """The whole dragon laid out: low in front, over the cloud, the tail far out behind with its tip turned up."""
    s = (np.arange(N) + 0.5) * BONE
    a = np.radians(np.interp(s, [0, 60, 120, 190, 270, 350, 420], [12, 8, -17, 0, 17, -4, -50]))
    z = np.interp(s, [0, 120, 260, 420], [-0.24, -0.10, -0.20, -0.30])          # turned a little: the head towards us
    return norm(np.stack([-np.cos(a), np.sin(a), z], 1))


LONG = _long()


def _unroll(a, b, g):
    """A tail bone swinging out from under the cloud: down and round behind, never up through it."""
    h0, h1 = math.atan2(a[1], a[0]), math.atan2(b[1], b[0])
    h1 += 2 * math.pi if h1 < h0 else 0.0
    h1 -= 2 * math.pi if h1 - h0 > 1.5 * math.pi else 0.0
    h, z = h0 + (h1 - h0) * g, a[2] + (b[2] - a[2]) * g
    c = math.sqrt(max(0.02, 1 - z * z))
    return norm(V3(math.cos(h) * c, math.sin(h) * c, z))


def stretch(t):
    d0 = norm(np.diff(REST_P, axis=0))
    idx = np.arange(N) + 0.5
    aft = idx > ANCHOR
    away = np.abs(idx - ANCHOR) / np.where(aft, N - ANCHOR, ANCHOR)
    gather = win(t, 0.1, 1.0, 0.4)
    # it unrolls from the middle out, the tail's tip last, and rolls up tip first
    out = sm((t - 0.75 - np.where(aft, 0.95, 0.25) * away) / 1.25)
    back = sm((t - 4.35 - 0.55 * (1 - away) * aft) / 1.35)
    g = np.clip(out - back, 0, 1)
    full = win(t, 2.3, 4.3, 0.6)
    d = np.stack([(turn_to if i <= 16 else _unroll)(d0[i], LONG[i], g[i]) for i in range(N)])
    # held at full length it trembles, and the tail's tip curls up with the yawn
    curl = np.interp(idx * BONE, [300, 420], [0, 1])
    turn = (-curl * curl * win(t, 2.5, 4.5, 0.7) + 0.035 * math.sin(2 * math.pi * 9 * t) * full * np.sin(idx * 0.9)
            + 0.16 * np.sin(idx * 0.42 - 2.1 * t) * g * (1 - 0.7 * full))             # never a rod
    d = np.stack([pitched(d[i], turn[i]) for i in range(N)])
    P = anchored(REST_P, d, ANCHOR) + V3(-7, 5, 0) * gather + V3(16, 0, 0) * float(np.clip(sm((t - 0.9) / 1.2) - sm((t - 4.3) / 1.4), 0, 1))
    gu = np.concatenate([[g[0]], g])[:, None]
    U = norm(REST_U * (1 - gu) + UPV * gu)
    yawn = win(t, 2.55, 4.0, 0.45)
    m = mixface(REST_FACE, face(jaw=1 + 36 * yawn, blink=win(t, 1.5, 4.25, 0.25), smile=0.8 * win(t, 4.3, 6.0, 0.4)), win(t, 0.3, 6.1, 0.4))
    m['sway'] = 0.8 * math.sin(2.2 * t) * win(t, 0.2, 6.2, 0.4)
    pitch = REST_PITCH + (4 - REST_PITCH) * g[0] + 9 * gather - 20 * yawn + 5 * math.sin(2 * math.pi * 7 * t) * win(t, 4.15, 4.75, 0.15)
    yaw = 14 * win(t, 1.6, 4.6, 0.7) + 9 * math.sin(2 * math.pi * 3.4 * t) * win(t, 4.1, 4.9, 0.2)
    # the front legs reach out ahead, the hind ones push out behind
    reach = float(np.clip(sm((t - 1.0) / 1.1) - sm((t - 4.4) / 1.1), 0, 1))
    far = {}
    for leg in LEGNAMES:
        side, front = LEG_SIDE[leg], leg.startswith('front')
        foot = hip_of(leg) + (V3(40, -14 + 4 * side, side * 5) if front else V3(-40, -12 + 5 * side, side * 7))
        far[leg] = bend_leg(hip_of(leg), foot, V3(0.2 if front else -0.2, 1.0, side * 0.2))
    return pose_of(P, U, yaw, pitch, m, mixlegs(REST_LEGS, far, reach), [cloud(g=0.08 + 0.05 * gather + 0.03 * full)],
                   smoke=(0.8 * win(t, 3.9, 5.0, 0.35), t * 0.9))


# --- 2. chasing its tail -----------------------------------------------------------------------------------
CHASE_T = 10.4
CH = dict(cx=6.0, cy=-205.0, tau=math.radians(38), r0=104.0, r1=76.0, turns=3.15)
CATCH, LET_GO = 6.3, 7.45


def _chase_flight():
    tr = rest_track()
    th0 = math.radians(118)
    th = np.linspace(th0, th0 + 2 * math.pi * CH['turns'], 1500)
    u = (th - th0) / (th[-1] - th0)
    R = CH['r0'] + (CH['r1'] - CH['r0']) * sm(u / 0.62)
    P = ringpt(th, R, CH['cx'], 0, CH['tau'])
    P[:, 1] += CH['cy'] + 8 * np.sin(2 * th + 0.6) * (1 - sm((u - 0.5) / 0.2))
    U = ring_up(th, CH['tau'], math.radians(24))
    tr.to(P[0], norm(P[3] - P[0]), U[0], 0.45, 0.6)
    tr.add(P[1:], U[1:])
    b = tr.length()
    home(tr, 158, -62).soften(LR + 4, tr.L - 330, 12)
    per = 2 * math.pi * CH['r1']
    a, catch = LR + 190, b - per * 1.05                 # where the head is when it closes on the tail
    return Flight(tr, [0, 1.35, 2.3, 3.6, 4.9, CATCH, CATCH + 0.3, 7.35, 8.1, 9.35, CHASE_T],
                  [LR, LR, a, a + 0.32 * (catch - a), a + 0.70 * (catch - a), catch, catch + 9, catch + per * 0.62, b + 60, tr.L - 120, tr.L], CHASE_T, si=SIR)


def leg_air(t, t0, t1, r=0.45):
    """How much each leg is in the air: it leaves as the body takes it off, and lands as its part gets home."""
    return {leg: float(sm((t - t0 - 0.35 * LEG_S[leg]) / r) * sm((t1 + 0.55 * LEG_S[leg] - t) / r)) for leg in LEGNAMES}


def tailchase(t):
    fl = kept('chase', _chase_flight)
    P, U = fl.body(t)
    air = win(t, 1.4, 9.2, 0.6)
    bite = win(t, CATCH - 0.12, LET_GO, 0.1)
    P, U = settle_tail(P, U, float(sm((t - 8.55) / 1.5)), J_IN - 1, REST_P, REST_U)
    # before it goes: it catches sight of the tip, which gives a wiggle
    P = tail_wag(P, win(t, 0.15, 1.45, 0.3) * 0.85 * math.sin(2 * math.pi * 2.1 * t))
    yaw, pitch = fl.look(t)
    pit = REST_PITCH + (pitch * 0.85 - REST_PITCH) * air
    ya = yaw * float(sm((t - 1.3) / 0.6)) if t < 5 else yaw
    ya = ya + (near_turn(0, ya) - ya) * float(sm((t - 8.7) / 1.0))
    want = win(t, 2.3, CATCH, 0.4)
    see = win(t, 0.25, 1.25, 0.32)
    ya += 12 * want + 116 * see                           # leaning in after it; first, looking round behind it
    pit += 26 * see
    if bite > 0:
        P = reach_tail(P, mouth_at(P, ya, pit), bite)
    oops = win(t, LET_GO - 0.45, LET_GO + 0.75, 0.15)
    ow = win(t, LET_GO - 0.05, LET_GO + 0.5, 0.1)
    jaw = 4 + 9 * want * (0.6 + 0.4 * math.sin(9 * t)) + 24 * win(t, CATCH - 0.5, CATCH, 0.2) + 20 * ow
    m = mixface(REST_FACE, face(jaw=jaw, look=-1.0 * want, bite=bite, wide=max(win(t, 0.45, 1.3, 0.2) * 0.7, oops, win(t, CATCH - 0.05, CATCH + 0.32, 0.05)),
                                happy=1.0 if CATCH + 0.3 <= t < LET_GO - 0.5 else 0.0, smile=win(t, 9.0, 10.2, 0.3)), win(t, 0.2, 10.2, 0.2))
    m['sway'] = 1.4 * math.sin(6 * t) * air
    ph = 2 * math.pi * 1.5 * t
    legs = mixlegs(REST_LEGS, {q: flying_leg(q, ph) for q in LEGNAMES}, leg_air(t, 1.5, 9.4))
    fx = []
    for a0, k in ((CATCH, 1.0), (LET_GO, 0.8)):
        if 0 < (t - a0) / 0.5 < 1:
            fx.append((P[-1][0], P[-1][1] - 8, 60, burst((t - a0) / 0.5, k), 70))
    return pose_of(P, U, ya, pit, m, legs, [cloud(g=0.08 + 0.10 * pulse(t, 1.55, 0.3) + 0.12 * pulse(t, 9.75, 0.35))], fx)


def burst(u, k=1.0):
    """The little star where teeth meet tail."""
    r = (12 + 22 * float(A.ease_out(u))) * k
    op = 1 - float(sm((u - 0.4) / 0.6))
    o = ''
    for col, w in ((OL, 5.4), ('#FFE27A', 2.8)):
        for a in range(0, 360, 60):
            c, s = math.cos(math.radians(a + 15)), math.sin(math.radians(a + 15))
            o += (f'<path d="M{r * 0.75 * c:.1f} {r * 0.75 * s:.1f} L{r * 1.35 * c:.1f} {r * 1.35 * s:.1f}" stroke="{col}" '
                  f'stroke-width="{w}" stroke-linecap="round" opacity="{op:.2f}"/>')
    return o


# --- 3. curling up to sleep, and waking ----------------------------------------------------------------------
COIL_T, WAKE_T, NAP_T = 6.8, 5.2, 3.6
PILE = dict(cx=-14.0, tau=math.radians(27), top=-92.0, base=-40.0, r0=27.0, r1=56.0, turns=1.86)
PILE_END = math.radians(2)                                  # it leaves the pile at the front, going right
NAP_YAW, NAP_PITCH = 12.0, 17.0


def _pile_curve():
    """The sleeping coils, tail first: small and high in the middle, winding out and down; then the neck comes
    off the front of the pile and the head lies on the cloud."""
    th = np.linspace(PILE_END - 2 * math.pi * PILE['turns'], PILE_END, 700)
    u = (th - th[0]) / (th[-1] - th[0])
    P = ringpt(th, PILE['r0'] + (PILE['r1'] - PILE['r0']) * u ** 0.8, PILE['cx'], 0, PILE['tau'])
    P[:, 1] += PILE['top'] + (PILE['base'] - PILE['top']) * u ** 0.75
    return P, ring_up(th, PILE['tau'], math.radians(-10))


def _lay_head(tr):
    return tr.to(V3(66, -31, 44), V3(1, 0.32, 0.05), UPV, 0.4)


def _nap_track():
    return _lay_head(Track(*_pile_curve())).done()


def _nap_body():
    tr = _nap_track()
    return tr.body(tr.L, SIR)


def _coil_flight():
    tr = rest_track()
    P, U = _pile_curve()
    # up off the cloud, back over it, and once round to find its place before the pile begins
    t1 = PILE_END - 2 * math.pi * PILE['turns']
    th = np.linspace(t1 - math.radians(290), t1, 400)
    v = (th - th[0]) / (th[-1] - th[0])
    Q = ringpt(th, 84 + (PILE['r0'] - 84) * sm(v), PILE['cx'], 0, PILE['tau'])
    Q[:, 1] += -172 + (PILE['top'] + 172) * v
    tr.to(Q[0], norm(Q[3] - Q[0]), ring_up(th[0], PILE['tau']), 0.5, 0.55)
    tr.add(Q[1:], ring_up(th[1:], PILE['tau']))
    tr.add(P[1:], U[1:])
    _lay_head(tr).done()
    tr.soften(LR + 4, tr.L - 400, 12)
    d = tr.L - LR
    return Flight(tr, [0, 0.6, 2.1, 3.6, 4.9, 6.0, COIL_T], [LR, LR, LR + 0.17 * d, LR + 0.50 * d, LR + 0.82 * d, tr.L, tr.L], COIL_T, si=SIR)


NAP_FACE = face(blink=1.0, sleep=1.0, shut=1.0, jaw=0.0)
NAP_LEGS = {q: tucked_leg(q) for q in LEGNAMES}


def head_z(P):
    """The head stands a little in front of its neck, except where it goes behind the cloud."""
    return 14.0 * float(sm((P[0][2] + 26) / 14))


def nap(t):
    P, U = kept('napbody', _nap_body)
    br = math.sin(2 * math.pi * t / NAP_T)
    P = P.copy()
    P[:, 1] -= 2.6 * br * np.clip((-20 - P[:, 1]) / 60, 0, 1.4)                 # the pile swells with each breath
    P[:, 0] = PILE['cx'] + (P[:, 0] - PILE['cx']) * (1 + 0.012 * br)
    return pose_of(P, U, NAP_YAW, NAP_PITCH - 1.6 * br, dict(NAP_FACE, sway=0.3 * br), NAP_LEGS, [cloud(g=0.14 + 0.05 * br)],
                   sleep=True, dz=26.0)


def coil(t):
    fl = kept('coil', _coil_flight)
    P, U = fl.body(t)
    yaw, pitch = fl.look(t)
    a, lay = float(sm((t - 0.45) / 0.6)), float(sm((t - 4.9) / 1.35))
    pit, ya = REST_PITCH + (pitch * 0.85 + 6 - REST_PITCH) * a, yaw * a
    ya, pit = ya + (near_turn(NAP_YAW, ya) - ya) * lay, pit + (NAP_PITCH - pit) * lay
    yawn, shut = win(t, 0.15, 1.05, 0.3), float(sm((t - 5.3) / 0.9))
    drowsy = (0.45 + 0.13 * math.sin(2.6 * t)) * float(sm((t - 1.2) / 0.8))
    m = mixface(REST_FACE, face(jaw=2 + 26 * yawn * (1 - shut), blink=max(0.9 * yawn, drowsy, shut), shut=shut), float(sm(t / 0.3)))
    end = t >= COIL_T - 1e-6
    ph = 2 * math.pi * 1.1 * t
    legs = mixlegs(REST_LEGS, {q: flying_leg(q, ph) for q in LEGNAMES}, {q: float(sm((t - 0.7 - 0.5 * LEG_S[q]) / 0.5)) for q in LEGNAMES})
    legs = mixlegs(legs, NAP_LEGS, {q: float(sm((t - 4.9 - 0.4 * (1 - LEG_S[q])) / 0.9)) for q in LEGNAMES})
    g = 0.08 + 0.09 * pulse(t, 0.9, 0.35) + 0.06 * float(sm((t - 4.4) / 1.2)) + 0.05 * math.sin(3 * t) * win(t, 4.0, 6.4, 0.5)
    return pose_of(P, U, ya, pit, NAP_FACE if end else m, legs, [cloud(g=g)], dz=head_z(P) * (1 - lay) + 26.0 * lay, sleep=end)


def _wake_flight():
    tr0 = _nap_track()
    tr = Track(tr0.p, tr0.u)
    a = tr.length()
    # out to the right in a wide lazy curve, back behind its cloud, round the end and up over the top
    tr.to(V3(152, 2, -2), V3(-0.05, 0.42, -1), V3(0.5, -0.8, 0.3), 0.6, 0.5)
    tr.to(REST_P[J_IN], norm(REST_P[J_IN - 1] - REST_P[J_IN]), REST_U[J_IN], 0.5, 0.5)
    tr.add(REST_P[J_IN - 1::-1], REST_U[J_IN - 1::-1]).done()
    tr.soften(a + 4, tr.L - 330, 12)
    d = tr.L - a
    return Flight(tr, [0, 1.0, 2.1, 3.3, 4.5, WAKE_T], [a, a, a + 0.30 * d, a + 0.70 * d, tr.L - 10, tr.L], WAKE_T, y0=NAP_YAW, si=SIR)


def wake(t):
    fl = kept('wake', _wake_flight)
    P, U = fl.body(t)
    P, U = settle_tail(P, U, float(sm((t - 3.7) / 1.45)), J_IN - 1, REST_P, REST_U)
    yaw, pitch = fl.look(t)
    a, end = float(sm((t - 0.9) / 0.6)), float(sm((t - 4.2) / 0.9))
    ya, pit = NAP_YAW + (yaw - NAP_YAW) * a, NAP_PITCH + (pitch * 0.85 - NAP_PITCH) * a
    ya, pit = ya + (near_turn(0, ya) - ya) * end, pit + (REST_PITCH - pit) * end - 25 * win(t, 0.2, 1.35, 0.35)
    up = float(sm((t - 0.25) / 0.45))
    m = face(jaw=2 * up + 26 * win(t, 0.4, 1.4, 0.3), shut=1 - up,
             blink=(1 - up) + 0.45 * up * (1 - float(sm((t - 1.4) / 0.8))) + pulse(t, 2.6, 0.12))
    m = mixface(m, REST_FACE, end)
    ph = 2 * math.pi * 1.2 * t
    legs = mixlegs(NAP_LEGS, {q: flying_leg(q, ph) for q in LEGNAMES}, {q: float(sm((t - 0.9 - LEG_S[q]) / 0.5)) for q in LEGNAMES})
    legs = mixlegs(legs, REST_LEGS, {q: float(sm((t - 4.1 - 0.35 * LEG_S[q]) / 0.55)) for q in LEGNAMES})
    g = 0.14 - 0.06 * float(sm((t - 0.8) / 1.0)) + 0.10 * pulse(t, 4.6, 0.35)
    return pose_of(P, U, ya, pit, m, legs, [cloud(g=g)], dz=26.0 + (head_z(P) - 26.0) * a, sleep=t <= 1e-6)


# --- 4. picked up, thrown, dizzy -------------------------------------------------------------------------------
HELD_T, THROWN_T, DIZZY_T, DROP_T = 1.4, 0.8, 7.2, 5.0
GRAB = 13                                        # held by the scruff behind its front legs: this point of the spine
HELD_AT = V3(0.0, -85.0, 0.0)
THROWN_HEAD = V3(120.0, -70.0, 0.0)
CLOUD_AHEAD = 150.0                              # how far ahead of it the cloud comes up, after a throw


def held(t):
    """Hanging from the middle of its back, both ends dangling, swinging a little and paddling."""
    f = 2 * math.pi * t / HELD_T
    sw = math.sin(f)
    d = np.zeros((N, 3))
    for i in range(N):
        s = (i + 0.5 - GRAB) * BONE
        side = 1 if s > 0 else -1
        u = min(1.0, abs(s) / 62)
        a = math.pi / 2 * float(sm(u)) - 0.17 * math.sin(f - abs(s) / 75) * u * side   # from level at the hand to hanging down
        if i < 6:                                                # the head lifts itself up to look
            a -= (6 - i) / 6 * 0.95
        if s > 90:                                               # the tail swishes
            a += 0.42 * math.sin(2 * f - s / 24) * min(1, (s - 90) / 80)
        d[i] = V3(-math.cos(a), side * math.sin(a), side * 0.30 * math.sin(f + 0.8 - abs(s) / 120) * u)
    P = walkbones(V3(0, 0, 0), norm(d))
    P = P - P[GRAB] + HELD_AT
    T = norm(np.gradient(P, axis=0))
    U = norm(np.stack([-T[:, 1], T[:, 0], np.full(N + 1, 0.28)], 1))            # its back is on the outside of the hang
    m = face(jaw=9 + 4 * sw, look=-2.0, wide=0.55 + 0.25 * sw, sway=0.6 * sw)
    return pose_of(P, U, 16 * math.sin(f + 0.6), -6 + 6 * sw, m, {q: flying_leg(q, 2 * f) for q in LEGNAMES}, [])


PICKUP_T, FLING_T = 0.4, 0.28


def _hauled(P0, U0, legs0, m0, yaw0, pitch0, t, items):
    """Picked up from a pose: the back goes first, the ends drag after it, swing past and settle into the hang."""
    h = held(0.0)
    P1, U1 = np.asarray(h['p3']), np.asarray(h['up'])
    d0, d1 = norm(np.diff(P0, axis=0)), norm(np.diff(P1, axis=0))
    u = t / PICKUP_T
    late = np.abs(np.arange(N) + 0.5 - GRAB) / (N - GRAB)
    g = sm(u * 1.45 - 0.45 * late)
    past = 0.26 * np.sin(math.pi * np.clip(u * 1.5 - 0.5 * late, 0, 1)) * (1 - u)          # a swing past the hang
    d = np.stack([pitched(turn_to(a, b, k), q * (1 if i > GRAB else -1)) for i, (a, b, k, q) in enumerate(zip(d0, d1, g, past))])
    at = P0[GRAB] + (P1[GRAB] - P0[GRAB]) * float(sm(u * 1.5))
    e = float(sm(u))
    P = anchored(P0, d, GRAB) * (1 - e) + anchored(P1, d, GRAB) * e           # (each pose's own bone lengths)
    P = P - P[GRAB] + at
    k = np.concatenate([[g[0]], g])[:, None]
    legs1 = {q: flying_leg(q, 0.0) for q in LEGNAMES}
    m = mixface(m0, h['head']['mouth'], float(sm(u * 2.5)))
    return pose_of(P, norm(U0 * (1 - k) + U1 * k), yaw0 + (near_turn(h['head']['yaw'], yaw0) - yaw0) * e, pitch0 + (h['head']['pitch'] - pitch0) * e, m,
                   mixlegs(legs0, legs1, e), items)


def pickup(t):
    """Up off its cloud, which puffs away under it."""
    u = min(1.0, t / 0.3)
    items = [cloud(op=(1 - u) ** 1.4, spread=u, scale=1 + 0.25 * u, g=0.08 - 0.12 * u)] if u < 1 else []
    return _hauled(REST_P, REST_U, REST_LEGS, REST_FACE, 0.0, REST_PITCH, t, items)


def pickup_walk(t, at):
    """The same out of the walk (its frame 18), brought into the rest's space by at."""
    import dragon_wall as W
    u = min(1.0, t / 0.3)
    items = [(k, x + at[0], y + at[1], r, round(op * (1 - u) ** 1.4, 3), z, dict(sp or {'g': 0.08, 'scale': 1.0, 'presses': []}, spread=max((sp or {}).get('spread', 0.0), u)))
             for k, x, y, r, op, z, sp in W.WALK['items']] if u < 1 else []
    return _hauled(W.WALK_P + V3(at[0], at[1], 0), W.WALK_U, W.WALK_LEGS, W.WALK_FACE, W.WALK_YAW, W.WALK_PITCH, t, items)


def fling(t):
    """Out of the hand and away: the hang whips out straight behind its head."""
    h, f = held(0.0), thrown(0.0)
    P0, P1 = np.asarray(h['p3']), np.asarray(f['p3'])
    u = t / FLING_T
    g = sm(u * 1.4 - 0.4 * np.arange(N) / N)
    d = np.stack([turn_to(a, b, k) for a, b, k in zip(norm(np.diff(P0, axis=0)), norm(np.diff(P1, axis=0)), g)])
    e = float(sm(u))
    P = walkbones(P0[0] + (P1[0] - P0[0]) * e, d)
    k = np.concatenate([[g[0]], g])[:, None]
    a, b = h['head'], f['head']
    return pose_of(P, norm(np.asarray(h['up']) * (1 - k) + np.asarray(f['up']) * k), a['yaw'] + (near_turn(b['yaw'], a['yaw']) - a['yaw']) * e,
                   a['pitch'] + (b['pitch'] - a['pitch']) * e, mixface(a['mouth'], b['mouth'], e),
                   mixlegs({q: flying_leg(q, 0.0) for q in LEGNAMES}, {q: flail(q, 0.0) for q in LEGNAMES}, e), [])


def _tumble(ph):
    """Flung: a corkscrew running down the body from the head. Bones, head to tail."""
    s = (np.arange(N) + 0.5) * BONE
    k = np.minimum(1.0, 0.35 + s / 120)
    a, b = 0.92 * k * np.sin(2 * math.pi * (s / 175) - ph), 0.75 * k * np.cos(2 * math.pi * (s / 175) - ph)
    return norm(np.stack([-np.cos(a) * np.cos(b), np.sin(a), np.sin(b)], 1))


def _limp():
    """Hanging in the air, worn out: the back arched up at the shoulders, the tail trailing low."""
    s = (np.arange(N) + 0.5) * BONE
    a = np.radians(np.interp(s, [0, 45, 110, 200, 290, 420], [-38, -14, 16, 26, 8, -14]))
    return norm(np.stack([-np.cos(a), np.sin(a), 0.16 * np.sin(s / 60)], 1))


def thrown(t):
    ph = 2 * math.pi * t / THROWN_T
    P = walkbones(THROWN_HEAD, _tumble(ph))
    m = face(jaw=24 + 4 * math.sin(2 * ph), wide=1.0, look=-3.0, sway=1.2 * math.sin(ph))
    return pose_of(P, body_up(P), 6 * math.sin(ph), 6 * math.cos(ph), m, {q: flail(q, 2 * ph) for q in LEGNAMES}, [])


DIZZY = 8.2                                       # the move as it is worked out; played a little quicker (HASTE)
HASTE = ([0, 1.3, 2.35, 5.4, DIZZY_T], [0, 1.55, 2.95, 6.3, DIZZY])


def _dizzy_flight():
    """From the limp body on up over the near end of the cloud and along its top to the rest pose. In the rest's
    own space, the dragon starting CLOUD_AHEAD to the left of where it will lie."""
    P = walkbones(THROWN_HEAD - V3(CLOUD_AHEAD, 0, 0), _limp())
    tr = Track(P[::-1], body_up(P)[::-1])
    j = 11                                              # joins the rest's curve over the cloud's left shoulder
    tr.to(REST_P[j], norm(REST_P[j - 1] - REST_P[j]), REST_U[j], 0.35, 0.35)
    tr.add(REST_P[j - 1::-1], REST_U[j - 1::-1]).done()
    tr.soften(LEN + 4, tr.L - 120, 10)
    d = tr.L - LEN
    # it hauls itself on in three pulls, slipping back a little after the first two
    return Flight(tr, [0, 3.0, 3.6, 4.0, 4.6, 4.95, 5.55, 6.4, DIZZY],
                  [LEN + a * d for a in (0, 0, 0.30, 0.265, 0.63, 0.60, 0.90, 1.0, 1.0)], DIZZY)


def _from_throw(t):
    ps = thrown(t % THROWN_T)
    return _tumble(2 * math.pi * t / THROWN_T), THROWN_HEAD - V3(CLOUD_AHEAD, 0, 0), ps['head'], None


def _from_hand(t):
    ps = held(0.0)
    P = np.asarray(ps['p3'])
    return norm(np.diff(P, axis=0)), P[0] - V3(CLOUD_AHEAD, 0, 0), ps['head'], np.asarray(ps['up'])


CLOUD_FROM = 165.0                              # it comes from this far ahead


def dizzy(t, giddy=1.0, start=_from_throw, came=None):
    """The wriggle dies away and the body hangs limp; only the head goes round and round. A cloud drifts in from
    ahead and stops under its chin, and it hauls itself on, still seeing stars, and flops down to rest. came: how far the
    cloud has come, 0..1 (worked out from t if not given)."""
    came = (t - 0.85) / 1.3 if came is None else came
    t = pchip(*HASTE)(t, 1.0, 1.0)
    fl = kept('dizzy', _dizzy_flight)
    P, U = fl.tr.body(fl.at(t), SI + (SIR - SI) * float(sm((t - 5.0) / 2.5)))
    calm = float(sm(t / 1.5))
    if calm < 1:                                              # out of the tumble (thrown's first frame), the head end first
        d0, h0, _, u0 = start(t)
        g = sm(1.3 * calm - 0.3 * np.arange(N) / N)
        d1 = norm(np.diff(P, axis=0))
        P = walkbones(h0 + (P[0] - h0) * calm, np.stack([turn_to(a, b, k) for a, b, k in zip(d0, d1, g)]))
        U = body_up(P)
        if u0 is not None:
            U = norm(u0 * (1 - calm) + U * calm)
    loose = win(t, 0.7, 5.2, 0.8)                             # worn out: it sags, its tail droops, it breathes
    if loose > 0:
        v = (np.arange(N) + 0.5) / N
        lean = loose * (0.20 * np.sin(2 * math.pi * v + 0.3) + 0.42 * np.clip((v - 0.55) / 0.45, 0, 1) ** 2 - 0.055 * math.sin(2 * math.pi * t / 1.7) * np.sin(math.pi * v))
        hold = 1 - sm((fl.at(t) - LEN) / 60 - v * 5)               # what is on the cloud already follows the cloud
        dl = norm(np.diff(P, axis=0))
        P = anchored(P, np.stack([pitched(dl[i], -lean[i] * hold[i]) for i in range(N)]), 4)
    P = P + V3(0, 4.5 * math.sin(2 * math.pi * 0.55 * t) * win(t, 0.4, 3.4, 0.8), 0)
    P, U = settle_tail(P, U, float(sm((t - 5.7) / 2.1)), 10, REST_P, REST_U, lag=0.6)   # the tail comes round under the cloud
    P = tail_wag(P, 0.25 * math.sin(3.0 * t) * win(t, 1.2, 7.6, 0.8))
    # the head: round and round, the neck with it
    wz = giddy * float(sm((t - 0.35) / 0.7)) * float(1 - sm((t - 6.6) / 1.2))
    a = 2 * math.pi * 0.95 * t
    dn = norm(np.diff(P, axis=0))
    for i in range(9):
        dn[i] = norm(dn[i] + V3(0, 0.30 * math.sin(a - 0.25 * i), 0.36 * math.cos(a - 0.25 * i)) * wz * (1 - i / 9))
    P = anchored(P, dn, 9)
    yaw, pitch = look_of(P)
    end = float(sm((t - 6.4) / 1.6))
    lvl = 0.4 * pitch + 4
    pit = lvl + (REST_PITCH - lvl) * end + 13 * wz * math.sin(a + 0.5)
    ya = near_turn(yaw, 0) * 0.4 * (1 - end) + 34 * wz * math.cos(a)
    if 6.9 < t < 7.35 and giddy:                              # shakes it off
        ya += 16 * math.sin(2 * math.pi * 6 * t) * win(t, 6.9, 7.35, 0.12)
    seeing = giddy * float(sm((t - 0.3) / 0.2)) * float(1 - sm((t - 6.9) / 0.4))
    s0 = 1 - float(sm(t / 0.5))
    m = mixface(face(jaw=8 + 6 * math.sin(a),
                     sway=1.2 * math.sin(a) * wz, blink=0.35 * (1 - giddy) * win(t, 1.0, 2.0, 0.3)), REST_FACE, end)
    if s0 > 0:                                                  # its head as it was when it was thrown, or held
        h = start(t)[2]
        m = mixface(m, h['mouth'], s0)
        ya, pit = ya + (near_turn(h['yaw'], ya) - ya) * s0, pit + (h['pitch'] - pit) * s0
    m.update(tongue=0.0, dizzy=1.0 if seeing > 0.5 else 0.0, spin=0.8 * t)
    # legs: out of the flail, hanging, then pulling itself along the cloud
    legs = mixlegs({q: flail(q, 4 * math.pi * t / THROWN_T) if giddy else flying_leg(q, 0.0) for q in LEGNAMES},
                   {q: flying_leg(q, math.pi * t) for q in LEGNAMES}, calm)
    if t > 2.9:
        crawl = {q: to_local(P, U, q, ground_leg(q, fl.tr, fl.at(t), 60.0, 27.0, 15.0)) for q in LEGNAMES}
        legs = mixlegs(legs, crawl, {q: win(t, 3.0, 6.6, 0.4) if q.startswith('front') else win(t, 4.7, 5.9, 0.4) for q in LEGNAMES})
    legs = mixlegs(legs, REST_LEGS, {q: float(sm((t - 5.7 - 0.6 * LEG_S[q]) / 0.8)) for q in LEGNAMES})
    items = []
    if came > 0:                                              # (never out of nothing: developer's note, and the judge's)
        b = min(1.0, came)
        far = CLOUD_FROM * (1 - b) ** 1.9
        items = [cloud(x=CLOUD[1] + far, y=CLOUD[2] - 9 * math.sin(math.pi * b) - 0.06 * far, scale=0.72 + 0.28 * float(sm(b / 0.8)), op=float(sm(b / 0.45)), g=0.08 + 0.13 * pulse(t, 3.7, 0.4) + 0.12 * pulse(t, 4.8, 0.4) + 0.12 * pulse(t, 6.5, 0.5))]
    fx = stars(t, P[0] + V3(4 * math.cos(math.radians(ya)), -58, 4 * math.sin(math.radians(ya))), seeing) if seeing > 0.02 else []
    return pose_of(P, U, ya, pit, m, legs, items, fx, roll=13 * wz * math.sin(a - 0.6))


def drop(t):
    """Let go without a throw: the same, but it isn't dizzy, so it gets on with it."""
    return dizzy(pchip([0, 1.1, 1.6, DROP_T], [0, 1.4, 2.4, DIZZY_T])(t, 1.3, 1.0), giddy=0.0, start=_from_hand, came=(t - 0.45) / 1.1)
