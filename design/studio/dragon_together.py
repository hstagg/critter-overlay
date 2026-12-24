"""The dragon with the others: its side of each pair, and the script of what the partner does (played by
godot/dragon_pairs.gd, whose top says what a script may hold).

The developer's notes on the first film (2026-12-23), and what each became:

- the rabbit: "have the dragon breathe a coil of smoke that wraps up into candyfloss on the stick the rabbit has, then
  the rabbit eats it": floss.
- the hedgehog: "they both roll up together and roll away in a loop together, then bump into each other and get dizzy":
  roll. The dragon takes its tail in its mouth and rolls as a hoop (hoop snakes are an old tale); they go round
  opposite ways and meet in the middle.
- the kitten, "more creative": mouse. The dragon puffs a mouse made of smoke; it runs about, the kitten stalks it and
  pounces, and it goes up in a puff.
- the duckling, the same: surf. The dragon is a river: waves run along it, and the duckling rides one from its tail to
  its head and is tossed off the end.
- the golden kitten, the same: hoard. Dragons hoard gold, and this one has found a golden cat. It winds round it, coins
  rain down as the kitten waves its lucky paw, and it lays its chin on its treasure.
- the unicorn: "two legendaries, it's very very rare": aurora (dragon_sky.py).

Sizes. The others are big next to the dragon (a kitten is as tall as its whole coil), so for riding and winding round
it comes towards us: it grows by GROW as it goes, and the partner, a little further off, is drawn a little smaller.

Space is the rest pose's (dragon_track.py); the floor is FLOOR_Y. One px at zoom 1 is PX units.
"""
import math

import numpy as np

import dragon_acts as A
import dragon_moves as V
import dragon_r5
from common import OL, ell, line
from dragon3d import norm
from dragon_r5 import f1
from dragon_track import (BONE, J_IN, LEG_S, LEGNAMES, LEN, LR, N, REST_FACE, REST_LEGS, REST_P, REST_PITCH, REST_U, SI, SIR,
                          UPV, V3, Flight, anchored, cloud, face, flying_leg, home, kept, keyed, look_of, mixface, mixlegs,
                          mouth_at, near_turn, pchip, pose_of, pulse, rest_track, ring_up, ringpt, settle_tail, sm, study,
                          tail_wag, tucked_leg, turn_to, win)

SCALE = 0.53 * 1.15                               # frame units a unit (dragon_set.SCALE)
PX = 1 / (SCALE * 0.75 * 0.62)                    # units a px at zoom 1
FLOOR_Y = 144.0
GROW = 1.45
TUCK = {q: tucked_leg(q) for q in LEGNAMES}


def grown(ps, g, about):
    """The whole dragon nearer by g, about a point that stays where it is."""
    if abs(g - 1) < 1e-4:
        return ps
    q = np.asarray(about, float)
    P = q + (np.asarray(ps['p3']) - q) * g
    h = dict(ps['head'], at=q + (np.asarray(ps['head']['at']) - q) * g, k=ps['head'].get('k', 1.0) * g,
             z=q[2] + (ps['head']['z'] - q[2]) * g)
    return dict(ps, p3=P, k=np.full(len(P), g), head=h)


def moved(ps, v):
    return dict(ps, p3=np.asarray(ps['p3']) + v, head=dict(ps['head'], at=np.asarray(ps['head']['at']) + v))


def lounge(T, up=0.0, lean=0.0, nod=0.0, yaw=0.0, m=None, slide=0.0, sq=0.0, swing=0.0, shake=0.0):
    """The rest pose with its neck, head and body moved a little, T (0..1) one breath: for what it does lying down."""
    mid0, end0, face0, nod0 = A.rest0()
    f = dict(face0)
    f.update(m or {})
    ps = study(lambda: A.act(T, A.neck(T, mid0 + up, end0 + lean, shake), f, nod0 + nod + 0.4 * shake, slide=slide,
                             ck=(1 + 0.03 * sq, 1 + 0.06 * sq), swing=swing))
    ps['head']['yaw'] += yaw
    return ps


# --- the rabbit: candyfloss ----------------------------------------------------------------------------------
FLOSS_T = 9.0
PAW = V3(338.0, 62.0, 0.0)                        # where the rabbit's paw holds the stick
BLOW = (1.35, 4.7)                                # the rope of smoke comes, and stops
FLOSS_GROW, FLOSS_EAT = 14, 12


def floss(t):
    a = 2 * math.pi * 0.9 * (t - BLOW[0])
    breath, blow, after = win(t, 0.25, 1.35, 0.4), win(t, *BLOW, 0.25), win(t, 5.0, 8.7, 0.4)
    m = dict(jaw=2 + 3 * breath + 9 * blow, blink=max(0.8 * breath, 0.35 * blow), look=-1.0 * after, happy=1.0 if 5.6 < t < 7.6 else 0.0,
             smile=after, tongue=0.9 * win(t, 5.0, 5.55, 0.12), flick=8 * math.sin(20 * t))
    ps = lounge(t / FLOSS_T, up=14 * breath - 24 * blow + 5 * math.sin(a) * blow, lean=22 * breath - 32 * blow + 7 * math.cos(a) * blow,
                nod=-10 * breath + 12 * blow + 5 * math.sin(a + 1) * blow, m=m, slide=6 * breath - 6 * blow, sq=-0.8 * breath + 0.5 * blow,
                swing=10 * math.sin(a) * blow)
    # a rope of pink smoke, coiling as it comes, winding itself onto the stick
    on, off = (t - BLOW[0]) / 0.55, (t - BLOW[1]) / 0.5
    if on > 0.03 and off < 0.97:
        h = ps['head']
        mouth = mouth_at(np.asarray(ps['p3']), h['yaw'], h['pitch'], 70.0, 12.0)
        u = np.linspace(max(0.0, off), min(1.0, on), 70)
        r = 3 + 15 * np.sin(math.pi * u) ** 0.8 + 16 * sm((u - 0.8) / 0.2)
        w = 2 * math.pi * (3.4 * u - 1.9 * t)
        P = mouth + (PAW + V3(0, -100, 0) - mouth) * u[:, None]
        P = P + np.stack([r * 0.55 * np.cos(w), r * np.sin(w) - 16 * np.sin(math.pi * u), r * np.cos(w)], 1)
        ps['tubes'] = [(P, 2.0 + 4.6 * sm(u / 0.25) * (0.75 + 0.25 * np.sin(9 * u)), 'floss')]
    return ps


def floss_prop(k):
    """A stick with candyfloss on it, held at (0, 0). 0: bare; 1..14 it grows, turning; 15..26 it is eaten."""
    stick = line('M2 20 L-3 -104', OL, 10.5) + line('M2 20 L-3 -104', '#F3DDB8', 5.6)
    if k == 0 or k >= FLOSS_GROW + FLOSS_EAT:
        return stick
    e = max(0.0, (k - FLOSS_GROW) / FLOSS_EAT)
    cx, cy, r = -2, -100, 16 + 34 * min(1.0, k / FLOSS_GROW) ** 0.7
    spin = 0.5 * min(k, FLOSS_GROW)
    blobs = [(cx + r * 0.62 * math.cos(q), cy + r * 0.56 * math.sin(q), r * 0.46) for q in (2 * math.pi * i / 9 + spin for i in range(9))]
    blobs.append((cx, cy, r * 0.74))
    if e:                                                            # bites, from the rabbit's side, down to nothing
        blobs = [(x, y, q * (1 - 0.35 * e)) for x, y, q in blobs if (x - cx) / r * 0.8 - (y - cy) / r * 0.5 < 0.95 - 1.75 * e]
    o = ''.join(ell(x, y, q, q * 0.95, '#F9A9D2', 3.4) for x, y, q in blobs)
    o += ''.join(ell(x, y, q - 1.7, q * 0.95 - 1.7, '#F9A9D2', 0) for x, y, q in blobs)
    o += ''.join(ell(x - q * 0.2, y - q * 0.28, q * 0.55, q * 0.42, '#FFCBE5', 0, 'opacity="0.75"') for x, y, q in blobs)
    o += ''.join(dragon_r5.swirl(x, y, q * 0.42, '#E77FB5', 2.4) for x, y, q in blobs[-1:] + blobs[1:7:3])
    return stick + o


def floss_way(fu, past, eat_at):
    """The stick in the rabbit's paw; as it eats, up to its mouth with a tug at each bite. By frames, from 0.2 s."""
    out = []
    for i in range(int((FLOSS_T - 0.2) * 20) + 1):
        t = 0.2 + i / 20
        e = win(t, eat_at - 0.4, eat_at + 3.1, 0.35)
        x, y = fu(PAW[0], PAW[1])
        out.append([round(x + 7 * past * e, 1), round(y + (4 + 2.5 * math.sin(2 * math.pi * 2.2 * t)) * past * e, 1),
                    round((13 + 5 * math.sin(2 * math.pi * 2.2 * t)) * e + 2.5 * math.sin(1.7 * t), 1), 1.0])
    return out


# --- the kitten: a mouse made of smoke -------------------------------------------------------------------------
MOUSE_T = 8.4
POOF = 5.75                                       # the pounce lands
M_END = 318.0                                     # where the mouse is then
_MX = pchip([1.15, 1.75, 2.35, 2.9, 3.5, 4.1, 4.55, 5.1, POOF, 7.0], [215, 258, 356, 356, 240, 240, 352, M_END, M_END, M_END])
SMK, SMK_D = '#E4E1EC', '#B9B4C8'


def mouse_x(t):
    return _MX(max(1.15, t))


def mouse_way(fu):
    """Where the mouse is, by frames from 1.15 s: out of the dragon's mouth as a puff, down to the floor, then about."""
    out = []
    for i in range(int((POOF + 0.7 - 1.15) * 20)):
        t = 1.15 + i / 20
        u = min(1.0, i / 9)
        x, y = 188 + (mouse_x(t) - 188) * u, -62 + (FLOOR_Y + 62) * u * u - 40 * math.sin(math.pi * u)
        back = -1 if mouse_x(t + 0.05) < mouse_x(t) - 0.5 else 1
        out.append(fu(x, y) + [0.0, round(0.55 + 0.45 * u, 2)] + ([back] if back < 0 else []))
    return out


def mouse(t):
    breath, puff = win(t, 0.15, 1.0, 0.35), pulse(t, 1.15, 0.28)
    see, wow = win(t, 1.6, POOF + 0.1, 0.4), win(t, POOF - 0.02, POOF + 0.55, 0.1)
    ha = win(t, POOF + 0.55, 8.1, 0.25)
    giggle = math.sin(2 * math.pi * 4.6 * t) * ha
    to = (mouse_x(t) - 300) / 80 * see
    m = dict(jaw=2 + 3 * breath + 12 * puff + 14 * wow + ha * (13 + 7 * giggle), blink=0.7 * breath, look=1.4 * see - 1.0 * wow, wide=0.8 * wow,
             happy=1.0 if ha > 0.5 else 0.0, smile=max(ha, 0.6 * see))
    return lounge(t / MOUSE_T, up=10 * breath - 18 * see + 12 * wow + 6 * to + 8 * ha, lean=18 * breath - 30 * puff - 34 * see + 24 * wow + 12 * to + 14 * ha,
                  nod=-8 * breath + 14 * see - 8 * wow - 14 * ha + 4 * giggle, yaw=22 * see * (1 - 0.6 * to), m=m,
                  slide=5 * breath - 6 * puff - 3 * see + 2.0 * giggle, sq=-0.5 * breath + 0.5 * giggle, swing=16 * math.sin(5 * t) * see + 10 * giggle)


def mouse_prop(k):
    """A mouse of smoke, running to the right, its feet at (0, 0). 0..7 it forms from a puff; 8..15 it runs (a loop);
    16..23 it sits up and sniffs (a loop); 24..35 it goes up in a puff."""
    if k >= 24:
        u = (k - 23) / 12
        e = 1 - (1 - u) ** 2
        puffs = [(78 * e * math.cos(2 * math.pi * i / 9 + 0.3), -34 + 52 * e * math.sin(2 * math.pi * i / 9 + 0.3) - 22 * e,
                  (24 + 5 * (i % 3)) * (1 - 0.55 * u)) for i in range(9)]
        o = ''.join(ell(x, y, r * 1.1, r, SMK, 3.0) for x, y, r in puffs) + ''.join(ell(x, y, r * 1.1 - 1.5, r - 1.5, SMK, 0) for x, y, r in puffs)
        return f'<g opacity="{max(0.0, 1 - u) ** 0.7:.2f}">{o}</g>'
    form, sit = min(1.0, (k + 1) / 8), 16 <= k < 24
    ph = 2 * math.pi * (k % 8) / 8
    hop = -7 * abs(math.sin(ph)) if not sit else 0
    tail = f'M-38 {f1(-20 + hop)} C-62 {f1(-26 + 9 * math.sin(ph))} -70 {f1(-52 + 7 * math.cos(ph))} -92 {f1(-44 - 10 * math.sin(ph))}'
    o = line(tail, OL, 10) + line(tail, SMK, 5)
    if sit:
        n = 2.2 * math.sin(2 * ph)
        parts = [(-16, -26, 27, 26), (4, -52, 21, 23), (20 + n, -70, 21, 17), (38 + n, -66, 11, 9)]
        ears, eye = [(4, -92, 13), (22, -94, 12)], (27 + n, -74)
        feet = [(-26, -4), (2, -4), (22, -42 + n), (28, -38 - n)]
    else:
        s = 5 * math.sin(ph)
        parts = [(-20, -26 + hop, 28 + 0.6 * s, 21), (8, -27 + hop, 24, 19), (34 + 0.4 * s, -32 + hop, 19, 16), (52 + 0.4 * s, -28 + hop, 10, 8)]
        ears, eye = [(20, -50 + hop, 13), (34, -53 + hop, 12)], (41, -36 + hop)
        feet = [(-26 + 15 * math.cos(ph), -4 + 5 * math.sin(ph)), (-14 - 15 * math.cos(ph), -4), (18 + 15 * math.cos(ph + 2), -4),
                (26 - 15 * math.cos(ph + 2), -4 - 4 * math.sin(ph))]
    o += ''.join(ell(x, y, 8, 5, SMK_D, 2.6) for x, y in feet)
    o += ''.join(ell(x, y, r, r * 1.05, SMK, 3.0) + ell(x + 1, y + 1, r * 0.55, r * 0.6, '#F3B8C6', 0) for x, y, r in ears)
    o += ''.join(ell(x, y, rx, ry, SMK, 3.2) for x, y, rx, ry in parts) + ''.join(ell(x, y, rx - 1.6, ry - 1.6, SMK, 0) for x, y, rx, ry in parts)
    o += dragon_r5.swirl(parts[0][0], parts[0][1], 12, SMK_D, 2.6)
    hx, hy = parts[-1][0], parts[-1][1]
    o += ell(hx + 9, hy - 1, 4, 3.4, '#E58CA0', 1.6) + ell(eye[0], eye[1], 4.2, 5.2, '#2B2330', 0) + ell(eye[0] - 1.2, eye[1] - 2, 1.5, 1.5, '#FFFFFF', 0)
    o += line(f'M{f1(hx)} {f1(hy + 2)} L{f1(hx + 14)} {f1(hy - 5)} M{f1(hx)} {f1(hy + 4)} L{f1(hx + 15)} {f1(hy + 5)}', OL, 1.4, 0.6)
    if form < 1:                                                    # still a puff
        o = f'<g transform="scale({0.45 + 0.55 * form:.2f})" opacity="{0.3 + 0.7 * form:.2f}">{o}</g>'
        for i in range(5):
            a, r = 2 * math.pi * i / 5 + k * 0.4, 20 * (1 - form) + 3
            o += ell(36 * form * math.cos(a), -28 + 20 * math.sin(a), r * 1.2, r, SMK, 2.6, f'opacity="{1 - form * 0.8:.2f}"')
    return o


# --- the hedgehog: rolling about --------------------------------------------------------------------------------
HOOP_R = 75.0                                     # the hoop: its tail in its mouth
HR = HOOP_R + 21                                  # and how high its middle rolls
ROLL_T = 11.8
FORM, OFFGO, BUMP = 2.3, 2.6, 6.0                # it is a hoop; they set off; they meet
BALL_R = 24.0 * PX                                # the hedgehog, curled up
STAND_ROLL = 300.0
ROOM = (205.0, 170.0)                             # the loop they run: half its width, and how far back it goes
EYE_D = 760.0                                     # how strongly things shrink as they go back
PH0 = math.radians(20)                            # where its head is on the hoop when it sets off (0: the top)
HOOP_FACE = face(bite=1.0, happy=1.0, smile=0.6)
_HA = pchip([OFFGO, OFFGO + 0.6, 5.35, 5.6, BUMP], [0.0, 0.55, 2 * math.pi - 1.25, 2 * math.pi - 1.21, 2 * math.pi - 0.42])      # it hangs back, then rushes


def _oval(a):
    """Round the loop: angle a (0 at the front, going right) -> (x, how far back)."""
    return ROOM[0] * math.sin(a), ROOM[1] * (1 - math.cos(a))


def _far(z):
    """Size at a distance back, and where the floor is there."""
    k = EYE_D / (EYE_D + z)
    return k, FLOOR_Y - (1 - k) * 150.0


def _hoop_place(t):
    """Where the hoop is on its loop: (x, size, the floor there, how far round it has rolled)."""
    a = _HA(min(max(t, OFFGO), BUMP), 0.0, 4.5)
    x, z = _oval(a)
    start = HOOP_AT * (1 - float(sm((t - OFFGO) / 1.2)))              # from where it came down, onto the loop
    return (x + start, *_far(z), _rolled(a, HR))


def _rolled(a, r):
    """How far a wheel of radius r has turned, a of the way round the loop: as far as it has gone, the way it goes across
    the page (as it swings round either end it turns over from one to the other)."""
    v = np.linspace(0, a, 240)
    p = np.stack([ROOM[0] * np.sin(v), ROOM[1] * (1 - np.cos(v))], 1)
    d = np.linalg.norm(np.diff(p, axis=0), axis=1)
    return float((d * np.tanh(4 * np.cos((v[1:] + v[:-1]) / 2))).sum()) / r


HOOP_AT = 96.0                                    # where it comes down as a hoop: ahead of its cloud, so it need not fold back


def _hoop(ph):
    """The hoop about its middle, its head at angle ph (clockwise from the top): (points, ups)."""
    a = ph - SI / HOOP_R * 0.965
    end = np.clip((SI - 330) / 90, 0, 1)
    P = np.stack([(HOOP_R + 7 * end) * np.sin(a), -(HOOP_R + 7 * end) * np.cos(a), 10 * end], 1)
    return P, norm(np.stack([np.sin(a), -np.cos(a), np.full(len(a), 0.30)], 1))


def _hoop_si():
    """How far each point is behind the head, on the hoop."""
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_hoop(PH0)[0], axis=0), axis=1))])


def _roll_flight():
    """Off its cloud, up, and over into the hoop."""
    tr = rest_track()
    Q, W = _hoop(PH0)
    Q = Q + V3(HOOP_AT, FLOOR_Y - HR, 0)
    tr.to(Q[-1], norm(Q[-2] - Q[-1]), W[-1], 0.55, 0.45)
    a = tr.length()
    tr.add(Q[-2::-1], W[-2::-1]).done()
    tr.soften(LR + 4, a + 2, 12)
    return Flight(tr, [0, 0.35, 1.2, FORM], [LR, LR, LR + 0.42 * (tr.L - LR), tr.L], FORM)


def _hoop_pose(t):
    x, k, fy, turn = _hoop_place(t)
    P, U = _hoop(PH0 + turn)
    P[:, 1] *= 1 + 0.05 * math.sin(2 * math.pi * 2.2 * t) * win(t, OFFGO, BUMP, 0.3)
    ps = pose_of(P, U, 0.0, 0.0, dict(HOOP_FACE, happy=1.0 if math.sin(3 * t) > -0.7 else 0.0), TUCK, [], roll=math.degrees(PH0 + turn) + 6)
    return moved(grown(ps, k, (0, 0, 0)), V3(x, fy - HR * k, 0))


def roll(t):
    if t < FORM:
        fl = kept('roll', _roll_flight)
        P, U = fl.tr.body(fl.at(t), SIR + (kept('hoop_si', _hoop_si) - SIR) * float(sm(t / FORM)))
        yaw, pitch = fl.look(t)
        a, bite = float(sm((t - 0.35) / 0.4)), float(sm((t - 1.7) / 0.55))
        go = max(0.0, (t - 1.2) / 0.5)
        items = [cloud(g=0.08 + 0.12 * pulse(t, 0.7, 0.3), spread=go, scale=1 + 0.25 * go, op=(1 - go) ** 1.5)] if go < 1 else []
        air = {q: flying_leg(q, 8.2 * t) for q in LEGNAMES}
        legs = mixlegs(REST_LEGS, mixlegs(air, TUCK, bite), {q: float(sm((t - 0.5 - 0.5 * LEG_S[q]) / 0.45)) for q in LEGNAMES})
        m = mixface(REST_FACE, face(jaw=2 + 4 * (1 - bite) + 18 * win(t, 1.3, 2.1, 0.25), look=-(1 - bite), bite=bite), a)
        # going over into the hoop its head turns with it, on the page
        page = math.degrees(math.atan2(P[0][1] - P[2][1], P[0][0] - P[2][0]))
        end = math.degrees(PH0) + 6
        return pose_of(P, U, near_turn(yaw, 0) * a * (1 - bite), REST_PITCH * (1 - a) + pitch * 0.85 * a * (1 - bite), m, legs, items,
                       roll=(near_turn(page, end) * 0.0 + end) * bite)
    if t < BUMP:
        return _hoop_pose(t)
    # the bump: the hoop springs open, and then it is only dizzy
    ps = V.dizzy(pchip([BUMP, BUMP + 0.1, BUMP + 1.2, ROLL_T], [0.0, 0.01, 1.2, V.DIZZY_T])(t, 0.0, 1.0), start=_from_hoop)
    u = (t - BUMP) / 0.5
    if u < 1:
        ps['fx'] = list(ps['fx']) + [(12, FLOOR_Y - 95, 60, V.burst(u, 1.9), 110)]
    return ps


def _from_hoop(t):
    ps = _hoop_pose(BUMP)
    P, e = np.asarray(ps['p3']), float(sm(t / 0.9))
    k = ps['k'][0]
    P = P[13] + (P - P[13]) / k
    limp = V._limp()
    d = np.stack([turn_to(a, b, 0.6 * float(sm(1.5 * e - 0.5 * i / N))) for i, (a, b) in enumerate(zip(norm(np.diff(P, axis=0)), limp))])
    r = ps['head']['roll']
    return d, P[0] + V3(-60, -40, 0) * e, dict(yaw=0.0, pitch=near_turn(r, 0), mouth=face(jaw=20, wide=1.0)), None


def ball_path():
    """The hedgehog, rolling the other way round the loop: [[x, y, turn, size], ..] a frame, from OFFGO - 0.5 s, its
    feet under it."""
    out, turn, last, hit = [], 0.0, STAND_ROLL, None
    for i in range(int((ROLL_T - OFFGO + 0.5) * 20) + 1):
        t = OFFGO - 0.5 + i / 20
        if t < OFFGO:                                              # it rocks, to get going
            out.append([STAND_ROLL, FLOOR_Y, 9 * math.sin((t - OFFGO + 0.5) * 4 * math.pi), 1.0])
            continue
        if t < BUMP:
            u = (t - OFFGO) / (BUMP - OFFGO)
            xx, z = _oval(-_HA(t, 0.0, 4.5))
            k, fy = _far(z)
            g = float(sm(u / 0.22))
            x = STAND_ROLL + (xx - STAND_ROLL) * g + 12 * float(sm((u - 0.8) / 0.2))
            k, fy = 1 + (k - 1) * g, FLOOR_Y + (fy - FLOOR_Y) * g
            turn = -math.degrees(_rolled(_HA(t, 0.0, 4.5), BALL_R * 0.8))
            last, hit = x, (x, fy, turn, k)
            out.append([x, fy, turn, k])
        else:                                                      # knocked back, rolling to a stop the right way up
            u = min(1.0, (t - BUMP) / 1.1)
            e = 1 - (1 - u) ** 2
            up = 360 * math.ceil((hit[2] + 60) / 360)
            out.append([hit[0] + 150 * e, hit[1] + (FLOOR_Y - hit[1]) * e - 46 * max(0.0, math.sin(math.pi * u * 1.5)) * (u < 0.667),
                        hit[2] + (up - hit[2]) * e, hit[3] + (1 - hit[3]) * e])
    return out


# --- the duckling: surfing ---------------------------------------------------------------------------------------
SURF_T = 10.2
S_ON, S_OFF = 2.7, 7.0                            # it hops on at the tail; it is tossed off the head
WAVE_L, RIVER_Y = 178.0, 26.0
STAND_SURF, DUCK_K = -330.0, 0.72


def _river(t):
    """The dragon as a river: waves running along it from tail to head. Bones, head to tail."""
    s = (np.arange(N) + 0.5) * BONE
    amp = 0.82 * float(sm((t - 1.2) / 1.3)) * (0.35 + 0.65 * sm(s / 90))
    a = amp * np.cos(2 * math.pi * (s / WAVE_L + 0.55 * max(0.0, t - 1.0)))
    a = a - 0.55 * np.clip(1 - s / 95, 0, 1) * (1 + 0.5 * win(t, S_OFF - 0.45, S_OFF + 0.35, 0.2))      # its neck up out of it, higher as it tosses
    return norm(np.stack([-np.cos(a), np.sin(a), np.full(N, -0.10)], 1))


def surf(t):
    d0, idx, an = norm(np.diff(REST_P, axis=0)), np.arange(N) + 0.5, V.ANCHOR
    aft = idx > an
    away = np.abs(idx - an) / np.where(aft, N - an, an)
    g = np.clip(sm((t - 0.35 - 0.8 * away * aft) / 1.3) - sm((t - 7.75 - 0.5 * (1 - away) * aft) / 1.45), 0, 1)
    river = _river(t)
    P = anchored(REST_P, np.stack([(turn_to if i <= 16 else V._unroll)(d0[i], river[i], g[i]) for i in range(N)]), an)
    e = float(np.clip(sm((t - 0.6) / 1.5) - sm((t - 7.7) / 1.6), 0, 1))
    P = P + (V3(60, 0, 0) + V3(-P[:, 0].mean(), RIVER_Y - P[:, 1].mean(), 0) * 0.75) * e
    gu = np.concatenate([[g[0]], g])[:, None]
    toss, ride, see = win(t, S_OFF - 0.3, S_OFF + 0.3, 0.18), win(t, S_ON - 0.3, S_OFF, 0.4), win(t, 0.1, 1.2, 0.35)
    m = mixface(REST_FACE, face(jaw=6 + 6 * math.sin(4 * t) + 16 * toss, look=-1.8 * win(t, S_OFF - 1.0, S_OFF + 1.4, 0.3), smile=1.0,
                                happy=1.0 if S_OFF + 0.4 < t < S_OFF + 1.6 else 0.0), win(t, 0.4, 9.8, 0.4))
    pitch = REST_PITCH + (look_of(P)[1] * 0.5 - 8 - REST_PITCH) * e - 26 * toss
    legs = mixlegs(REST_LEGS, {q: flying_leg(q, 4.2 * t) for q in LEGNAMES},
                   {q: float(np.clip(sm((t - 0.6 - 0.6 * LEG_S[q]) / 0.6) - sm((t - 8.3 - 0.4 * LEG_S[q]) / 0.8), 0, 1)) for q in LEGNAMES})
    c = float(np.clip(sm((t - 0.8) / 0.6) - sm((t - 7.9) / 0.7), 0, 1))              # its cloud is gone while it is a river
    ps = pose_of(P, norm(REST_U * (1 - gu) + UPV * gu), 38 * ride * (0.5 + 0.5 * math.sin(1.7 * t)) + 112 * see, pitch, m, legs,
                 [cloud(g=0.08 + 0.1 * pulse(t, 0.6, 0.3) + 0.1 * pulse(t, 9.3, 0.4), op=1 - c, spread=c * 0.6, scale=1 - 0.3 * c)])
    return grown(ps, 1 + (GROW - 1) * e, (0, FLOOR_Y - 40, 0))


def duck_path():
    """The duckling: a hop on at the tail, along on the wave to the head, and a somersault off the end."""
    out, last = [], None
    for i in range(int((SURF_T - S_ON + 0.55) * 20) + 1):
        t = S_ON - 0.55 + i / 20
        at = min(max(t, S_ON), S_OFF)
        ps = surf(at)
        P = np.asarray(ps['p3'])
        j = keyed(at, (S_ON, 372.0), (S_OFF - 0.55, 96.0), (S_OFF, 14.0)) / BONE
        n = int(j)
        p = P[n] + (P[min(N, n + 1)] - P[n]) * (j - n)
        lo, hi = P[max(0, n - 1)], P[min(N, n + 2)]
        top = (p[0], p[1] - V.D_width(j * BONE) * ps['k'][0] * 0.75)
        if t < S_ON:
            u = (t - S_ON + 0.55) / 0.55
            out.append([STAND_SURF + (top[0] - STAND_SURF) * u, FLOOR_Y + (top[1] - FLOOR_Y) * u - 288 * u * (1 - u), 0.0, 1 + (DUCK_K - 1) * u])
        elif t <= S_OFF:
            last = [top[0], top[1], 0.55 * math.degrees(math.atan2(lo[1] - hi[1], lo[0] - hi[0])), DUCK_K]
            out.append(last)
        else:
            u = min(1.0, (t - S_OFF) / 1.15)
            out.append([last[0] + 62 * u, last[1] + (FLOOR_Y - last[1]) * u - 940 * u * (1 - u), last[2] + (360 - last[2]) * float(sm(u)),
                        DUCK_K + (1 - DUCK_K) * u])
    return out


# --- the golden kitten: a hoard ----------------------------------------------------------------------------------
HOARD_T = 12.4
HOARD_AT = V3(205.0, 92.0, 0.0)                   # the middle of the ring, on the floor
H_G, KIT_K = 1.38, 0.74                           # it comes this much nearer; the kitten's size inside
KIT_OFF = 80.0                                    # it stands this much further off before and after, clear of the dragon's snout
H_IN, H_OUT = 3.4, 9.3                            # it is round the kitten, till here


def _hoard_flight():
    tr = rest_track()
    c = (HOARD_AT - V3(0, FLOOR_Y, 0)) / H_G + V3(0, FLOOR_Y, 0)                    # where that is before it is grown
    # a turn and a bit round the kitten, the tail end first; then the head out to the right, clear of it
    tau = math.radians(24)
    end = math.radians(22)
    th = np.linspace(end - (LEN - 88) / 72.0 - 0.15, end, 500)
    u = (th - th[0]) / (th[-1] - th[0])
    P, U = ringpt(th, 72 + 6 * (1 - u), 0, 0, tau) + c, ring_up(th, tau, math.radians(6))
    P[:, 1] += 8 - 12 * u
    top = c[1] - 245
    tr.to(V3(c[0] - 20, top, -30), V3(1, -0.05, 0), UPV, 0.5)
    tr.to(V3(c[0] + 150, c[1] - 95, -22), V3(0.05, 1, -0.05), V3(0.9, -0.3, 0.3), 0.55)
    tr.to(P[0], norm(P[3] - P[0]), U[0], 0.55, 0.4)
    tr.add(P[1:], U[1:])
    tr.to(P[-1] + V3(48, -20, 6), V3(0.75, -0.62, 0.25), UPV, 0.45)
    b = tr.length()
    # home again: up beyond the kitten, over, and down behind it to the end of its cloud and round it. All of it
    # behind (z well back): it came down in front of the kitten's face, and through it
    tr.to(V3(c[0] + 128, -50, -30), V3(-0.05, -1, -0.15), V3(-0.85, -0.4, 0.35), 0.5)
    tr.to(V3(206, -215, -72), V3(-1, -0.02, 0), UPV, 0.55)
    tr.to(V3(132, -62, -70), V3(0.10, 1, 0.02), V3(0.75, -0.55, 0.4), 0.55)
    tr.to(REST_P[J_IN], norm(REST_P[J_IN - 1] - REST_P[J_IN]), REST_U[J_IN], 0.62, 0.55)
    tr.add(REST_P[J_IN - 1::-1], REST_U[J_IN - 1::-1]).done().soften(LR + 4, tr.L - 330, 13)
    n = tr.L - b
    return Flight(tr, [0, 0.45, 1.6, H_IN, H_OUT, 10.5, HOARD_T], [LR, LR, LR + 0.38 * (b - LR), b, b, b + 0.52 * n, tr.L], HOARD_T, si=SIR)


GOLD, GOLD_D = '#FFD257', '#E3A72E'


def coin(spin, k=1.0):
    """A gold coin, turning."""
    w = abs(math.cos(spin))
    rx = 11 * max(0.16, w) * k
    o = ell(0, 0, rx, 11 * k, GOLD, 2.6)
    if w > 0.35:
        o += f'<ellipse cx="0" cy="0" rx="{rx * 0.66:.1f}" ry="{7.2 * k:.1f}" fill="none" stroke="{GOLD_D}" stroke-width="1.8"/>'
        o += ell(-rx * 0.3, -4 * k, rx * 0.22, 2 * k, '#FFF4C4', 0)
    return o


def _coins(t):
    """The rain of coins, and the pile they make round the kitten's feet."""
    out, gone = [], float(sm((t - H_OUT + 0.1) / 0.7))
    cx, cy = HOARD_AT[0], HOARD_AT[1] + 30
    if gone >= 1:
        return out
    flat = ('<g transform="scale(1 0.5)">' + ell(0, 6, 16, 13, GOLD_D, 3.0) + ell(0, 0, 16, 13, GOLD, 3.0)
            + f'<ellipse cx="0" cy="0" rx="10" ry="8" fill="none" stroke="{GOLD_D}" stroke-width="2"/></g>')
    for i in range(54):
        t0 = H_IN - 0.5 + 0.082 * i
        a, r = 2.39996 * i, 84 * math.sqrt((i % 18 + 0.5) / 18)
        x, z = cx + r * math.cos(a), r * 0.75 * math.sin(a)
        y1 = cy + z * 0.42 - 9 * (i // 18) * (1.5 - r / 84) + 6             # heaped in the middle
        depth = z + 34 if z > 0 else z - 20
        u = (t - t0) / 0.62
        if u <= 0:
            continue
        b = min(1.0, max(0.0, (u - 1) / 0.45))                      # one bounce, then flat on the pile
        if b >= 1:
            out.append((x, y1, depth, f'<g opacity="{1 - gone:.2f}">{flat}</g>', 20))
            continue
        y = y1 - 330 * (1 - u * u) if u < 1 else y1 - 120 * b * (1 - b)
        spin = 9 * min(t, t0 + 0.62) + i + 5 * b
        out.append((x, y, depth, f'<g opacity="{(1 - gone) * min(1, u * 4):.2f}">{coin(spin, 1.35)}</g>', 24))
    if H_IN + 0.6 < t < H_OUT - 0.2:                                 # glints
        for i in range(7):
            n = t * 0.9 + i * 0.37
            a = 2.4 * i + math.floor(n)
            out.append((cx + 100 * math.cos(a), cy - 20 + 34 * math.sin(a), 70 if math.sin(a) > 0 else -40,
                        A.star(13 * math.sin(math.pi * (n % 1.0)), 1.0, 30 * (n % 1.0)), 24))
    return out


def hoard(t):
    fl = kept('hoard', _hoard_flight)
    P, U = fl.body(t)
    P, U = settle_tail(P, U, float(sm((t - 10.9) / 1.4)), J_IN - 1, REST_P, REST_U)
    hold = win(t, H_IN, H_OUT, 0.5)
    P = tail_wag(P + V3(0, -1.6 * math.sin(2 * math.pi * t / 2.6) * hold, 0), 0.35 * math.sin(3.2 * t) * hold)
    yaw, pitch = fl.look(t)
    a, z = float(sm((t - 0.45) / 0.5)), float(sm((t - 11.2) / 0.9))
    cuddle, up = win(t, 6.3, 8.9, 0.6), win(t, 4.0, 6.0, 0.5)
    ya = yaw * a
    ya += (near_turn(66, ya) + 52 * up + 20 * cuddle - ya) * hold        # out to one side, looking round at its treasure
    ya += (near_turn(0, ya) - ya) * z
    pit = REST_PITCH + (pitch * 0.8 - REST_PITCH) * a
    pit += (4 - 16 * up + 12 * cuddle - pit) * hold
    pit += (REST_PITCH - pit) * z
    m = mixface(REST_FACE, face(jaw=4 + 14 * win(t, 0.3, 1.0, 0.2) + 10 * up * (0.6 + 0.4 * math.sin(8 * t)), wide=win(t, 0.2, 1.2, 0.2),
                                gold=1.0 if 3.7 < t < 6.1 else 0.0, look=-1.5 * up, happy=1.0 if cuddle > 0.55 else 0.0, smile=hold), win(t, 0.1, 12.0, 0.3))
    legs = mixlegs(REST_LEGS, {q: flying_leg(q, 7.0 * t) for q in LEGNAMES}, {q: float(sm((t - 0.5 - 0.5 * LEG_S[q]) / 0.45)) for q in LEGNAMES})
    legs = mixlegs(mixlegs(legs, TUCK, hold), REST_LEGS, {q: float(sm((t - 11.2 - 0.35 * LEG_S[q]) / 0.6)) for q in LEGNAMES})
    g = 1 + (H_G - 1) * float(np.clip(sm((t - 1.0) / 2.2) - sm((t - H_OUT - 0.1) / 1.9), 0, 1))
    back = -60.0 * win(t, 1.3, 11.0, 0.6)
    ps = grown(pose_of(P, U, ya, pit, m, legs, [cloud(g=0.08 + 0.1 * pulse(t, 0.7, 0.3) + 0.12 * pulse(t, 11.9, 0.4), z=back - 9.0)]), g, (0, FLOOR_Y, 0))
    ps['fx'] = _coins(t)
    return ps


def kitten_path():
    """The golden kitten: a little smaller while the dragon is round it."""
    out = []
    for i in range(int((HOARD_T - 0.8) * 20) + 1):
        u = i / 20
        g = float(np.clip(sm(u / 1.8) - sm((u + 0.4 - H_OUT) / 1.8), 0, 1))
        out.append([HOARD_AT[0] + KIT_OFF * (1 - g), HOARD_AT[1] + 22 - 16 * g, 0.0, 1 + (KIT_K - 1) * g])      # and up on the heap
    return out


# --- the scripts ----------------------------------------------------------------------------------------------------
def scripts(feet):
    """{clip: (its function, seconds, in layers, {pair: script})}, places in frame units from the feet."""
    def fu(x, y):
        return [round((x - feet[0]) * SCALE, 1), round((y - feet[1]) * SCALE, 1)]

    def way(pts):
        return [fu(q[0], q[1]) + [round(q[2], 1), round(q[3], 3)] for q in pts]
    past = PX * SCALE                                               # a px at zoom 1, in frame units
    grow_at, eat_at, floor = BLOW[0] + 0.55, 5.6, fu(0, FLOOR_Y)[1]
    return {
        'floss': (floss, FLOSS_T, False, {'dragon_floss': {
            'partner': 'rabbit', 'side': 1, 'stand': [fu(PAW[0], 0)[0] + 21 * past, floor], 'after': 0.8,
            'do': [[0.0, ['nose_twitch', 'look_at_cursor'], 1.6], [1.7, ['look_at_cursor', 'sit_and_look'], 3.0], [4.9, ['hello'], 0.6],
                   [eat_at, ['groom'], 3.2], [9.0, ['hello'], 0.7]],
            'props': [{'name': 'floss', 'from': 0.2, 'to': 8.75, 'path': floss_way(fu, past, eat_at), 'by': 'partner',
                       'show': [[0.0, 0, 0, 1, False], [grow_at - 0.2, 1, FLOSS_GROW, FLOSS_GROW / (BLOW[1] + 0.3 - grow_at), False],
                                [eat_at - 0.2, FLOSS_GROW + 1, FLOSS_GROW + FLOSS_EAT, FLOSS_EAT / 3.0, False]]}]}}),
        'mouse': (mouse, MOUSE_T, False, {'dragon_mouse': {
            'partner': 'kitten', 'side': 1, 'stand': [fu(M_END, 0)[0] + 122 * past, floor], 'after': 0.8,
            'do': [[1.6, ['ear_flick', 'look_at_cursor'], 1.0], [POOF - 3.05, ['hunt', 'hello'], 3.05], [POOF + 0.5, ['sneeze', 'scratch'], 1.2],
                   [POOF + 1.8, ['groom'], 1.4]],
            'props': [{'name': 'smokemouse', 'from': 1.15, 'to': POOF + 0.62,
                       'path': mouse_way(fu),
                       'show': [[0.0, 0, 1, 5, False], [0.4, 2, 7, 16, False], [0.78, 8, 15, 16, True], [1.25, 16, 23, 10, True], [1.8, 8, 15, 16, True],
                                [2.4, 16, 23, 10, True], [2.95, 8, 15, 18, True], [3.95, 16, 23, 14, True], [POOF - 1.15, 24, 35, 20, False]]}]}}),
        'roll': (roll, ROLL_T, False, {'dragon_roll': {
            'partner': 'hedgehog', 'side': 1, 'stand': fu(STAND_ROLL, FLOOR_Y), 'after': 0.3, 'lent': True,
            'guest': {'from': OFFGO - 0.5, 'at': way(ball_path())},
            'do': [[1.0, ['ball_up'], BUMP - 0.3], [BUMP + 0.75, ['dizzy'], 3.4], [BUMP + 4.3, ['shake_off', 'hello'], 0.9]]}}),
        'surf': (surf, SURF_T, False, {'dragon_surf': {
            'partner': 'duckling', 'side': -1, 'stand': fu(STAND_SURF, FLOOR_Y), 'after': 0.4, 'lent': True,
            'guest': {'from': S_ON - 0.55, 'to': S_OFF + 1.95, 'at': way(duck_path())},
            'do': [[0.6, ['hello'], 0.5], [S_ON - 0.5, ['face'], 1], [S_ON, ['sit_and_look'], S_OFF - S_ON], [S_OFF, ['hello'], 0.6],
                   [S_OFF + 2.0, ['shake_off', 'preen', 'hello'], 1.0]]}}),
        'hoard': (hoard, HOARD_T, True, {'dragon_hoard': {
            'partner': 'golden_kitten', 'side': 1, 'stand': fu(HOARD_AT[0] + KIT_OFF, HOARD_AT[1] + 22), 'after': 0.5, 'lent': True,
            'guest': {'from': 0.8, 'at': way(kitten_path())},
            'do': [[0.2, ['sit_and_look'], 3.0], [3.5, ['lucky_wave', 'hello'], 2.6], [6.4, ['nap', 'doze'], 2.7], [H_OUT + 0.2, ['stretch', 'hello'], 1.4]]}}),
    }
