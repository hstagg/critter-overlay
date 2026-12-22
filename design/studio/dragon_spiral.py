"""Dragon movement, study 2: spiralling up clouds, as a coil in 3D.

The developer's notes: as well as stairs, it can go straight up in a spiral, a
cloud on the right, then one on the left a little higher, then the right
again, and the head looks well up (2026-12-19). The first try was drawn flat,
a coil seen exactly side-on, and read as an S-bend, not a spiral: it has to
look like a 3D spiral, with the pattern on the body moving as it would
(2026-12-22).

So the coil is made in 3D and drawn through a camera, with the cues that make
a flat drawing read as round:

- The camera looks up at the coil a little (TILT), so the runs in front sit
  higher than the runs behind and the coil crosses in front of itself, the near
  run drawn over the far one; looking up also shows the gold belly as the body
  comes round towards us, and reads as climbing. (Looking down was tried: the
  head came at the camera and hid the coil.)
- Perspective (DIST): the near run is drawn bigger than the far one, body,
  legs, head (a little) and clouds alike.
- Foreshortening: the body is cut into equal bones in 3D, not on the page, so
  where it turns towards or away from us its bones, and the belly plates and
  scales on them, crowd together and shorten.
- The body keeps its back up, and what we see of it follows from where it is:
  its flank on the near run, its back as it goes away up the right, its other
  flank on the far run, its belly as it comes round the left towards us. The
  belly band, the rows of scales and the fin move round the body with it.
- The far run is in the shade of the near one: drawn a little darker.
- The head, drawn in profile, turns from one side to the other by narrowing
  through the front, not by flipping in one frame.

The path: a coil round an upright axis, running right across the front,
away up the right-hand side, left across the back and round the left to the
front again. A cloud sits on each run, right of the middle in front and left
of it behind; most of the climb comes between clouds, so each landing is
nearly level. Each hop is half a turn (the walk's hop), so the back feet land
on the cloud the front feet used.

Checks: no bone bends more than 30 degrees (in 3D, where a bend is real: a bone
pointing at the camera looks sharp on the page and is not), the body is never
stretched, every planted foot stays on its spot.

    python design/studio/dragon_spiral.py   ->  design/studio/out/dragon-motion/
"""
import bisect
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]                  # dragon_motion's mode: the walk's (its face, head and cloud are used here)
import dragon_motion as M
import dragon_r5
from common import HERE
from dragon_r5 import OPTIONS, dragon, render, write, Body, off, catmull

PER_HOP = 24
HOPS = 4                                 # even: a loop of whole turns
FRAMES = PER_HOP * HOPS
M.HOPS = HOPS                            # the face's loop (tongue, look, blink) runs over these hops
LEN, NECK = M.LEN, M.NECK
BODY = LEN - NECK
HOP = M.HOP                              # 242: half a turn, so the back feet land on the cloud the front feet used
TH_C = 0.35                              # where on the turn the front cloud sits: right of the middle
K = 0.8                                  # how much of the climb waits for between clouds (1: flat on each cloud)
RATIO = 0.44                             # the climb per radian against the coil's radius
TILT = math.radians(-26)                 # the camera's tilt: below 0 it looks up at the coil
DIST = 480                               # the camera's distance: perspective
FOG = 0.3                               # the far run's shade at its darkest
STANCE = 19.0
SURF = 42.0                              # below the path: the top of a cloud, where the feet press
LAT = 5.0                                # each foot out from the middle of the cloud, on its own side
CK = M.CK
CAM = 0.8
dragon_r5.W, dragon_r5.H = 440, 460
LEGS = M.LEGS                            # name: (behind the chest, side: 1 the flank seen on the near run)
SPOT = M.SPOT
TUCK = M.TUCK
CAM_Y = 4.0                              # where the camera looks, against the cloud the chest is on


def smooth(v):
    v = min(1.0, max(0.0, v))
    return v * v * (3 - 2 * v)


# --- the coil in 3D: x right, y up, z towards the camera --------------------------------------
def height(th, c):
    return c * (th - TH_C - K * math.sin(2 * (th - TH_C)) / 2)


def raw(th, r, c):
    return r * math.sin(th), height(th, c), r * math.cos(th)


def _arc(r, c, a, b, n=4000):
    s, p = 0.0, raw(a, r, c)
    for k in range(1, n + 1):
        q = raw(a + (b - a) * k / n, r, c)
        s += math.dist(p, q)
        p = q
    return s


R = HOP / _arc(1.0, RATIO, TH_C, TH_C + math.pi)
C = RATIO * R
RISE_W = C * math.pi                     # how much higher each cloud is than the last, in the world
RISE = RISE_W * math.cos(TILT)           # and on the page (the camera rides up by this each hop)

_TH = [TH_C + k * 0.002 for k in range(int(-4 * math.pi / 0.002), int(7 * math.pi / 0.002))]
_S = [0.0]
for _a, _b in zip(_TH, _TH[1:]):
    _S.append(_S[-1] + math.dist(raw(_a, R, C), raw(_b, R, C)))
_S0 = _S[_TH.index(TH_C)]
_S = [s - _S0 for s in _S]


def th_at(s):
    i = min(max(1, bisect.bisect_left(_S, s)), len(_S) - 1)
    f = (s - _S[i - 1]) / (_S[i] - _S[i - 1])
    return _TH[i - 1] + (_TH[i] - _TH[i - 1]) * f


def at_s(s):
    """The point at arc length s along the coil (0 at the first cloud), and its turn angle."""
    th = th_at(s)
    return raw(th, R, C), th


def unit(v):
    m = math.sqrt(sum(x * x for x in v)) or 1.0
    return tuple(x / m for x in v)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def chest_s(t):
    return LEGS['front near'][0] + HOP * (t - M.SLOW / (4 * math.pi) * math.sin(4 * math.pi * t))


# --- the camera ---------------------------------------------------------------------------------
CAM_UP = (0.0, math.cos(TILT), -math.sin(TILT))       # the page's up, in the world
TO_CAM = (0.0, math.sin(TILT), math.cos(TILT))        # towards the camera


def cam_h(t):
    return RISE_W * t                    # the camera rises with the climb, a hop at a time


def project(p, t):
    """(x, y on the page, depth towards the camera, size for the distance)."""
    hc = cam_h(t)
    yv = dot(p, CAM_UP)
    d = p[2] * math.cos(TILT) + (p[1] - hc) * math.sin(TILT)
    k = DIST / (DIST - d)
    yc = hc * math.cos(TILT)
    return p[0] * k, -(yc + (yv - yc) * k), d, k


# --- the neck and head --------------------------------------------------------------------
# The critique (22 Dec): the head pointed straight up, narrow, for about 6 frames a loop, and read as a
# red tuft. At the back of the coil the neck's rise, its bob and the wave at its tip added up to straight
# up. The neck now leans further forward and bobs less, so it never quite gets there, and the head stays
# turned up-and-forward, in three-quarter view. It turns up, and narrower, only for the two frames in
# which it swings from facing one way to the other, which hides that turn (frame_pose: head_sx).
NECK_UP = 62.0                            # the neck's rise from the run, in degrees (was 72, bobbing 8: now 6)
TURN_K = 1.6                              # how sharply the neck swings round at each side of the coil (as before)
HEAD_V = 0.25                             # how far round the neck must be before the head points up to turn (was 0.55)


def neck_pts(c, tan, t, th):
    """The neck in 3D, from the chest: it starts along the body and ends up-and-forward
    on the page whichever way it heads, straight up as it turns, so the head (drawn in
    profile) is always looking up the coil. The walk's wave runs up it."""
    ph = 2 * math.pi * t
    s = max(-1.0, min(1.0, TURN_K * math.cos(th)))
    up = NECK_UP - 6 * math.sin(ph - 0.3) + 10 * M.look(t)
    a1 = math.radians(90 + (up - 90) * s)
    end = (math.cos(a1), math.sin(a1), 0.0)
    om = math.acos(max(-1.0, min(1.0, dot(tan, end))))
    pts, p, n = [c], c, 40
    for k in range(n):
        u = (k + 0.5) / n
        e = 0.5 * u + 0.5 * u * u * (3 - 2 * u)
        if om < 1e-4:
            v = end
        else:
            a, b = math.sin((1 - e) * om) / math.sin(om), math.sin(e * om) / math.sin(om)
            v = tuple(a * x + b * y for x, y in zip(tan, end))
        w = M.neck_wave(u, t) * s          # the wave, turned in the page's plane
        v = unit((v[0] * math.cos(w) - v[1] * math.sin(w), v[0] * math.sin(w) + v[1] * math.cos(w), v[2]))
        p = tuple(p[j] + v[j] * NECK / n for j in range(3))
        pts.append(p)
    return pts


def nod(B, t):
    """The head's own turn: well up on the runs (more when it looks up), straight up as it turns round."""
    t0 = B.t[0]
    base = max(-45.0, min(45.0, math.degrees(math.atan2(-t0[1], abs(t0[0])))))
    up = 40 + 6 * math.sin(2 * math.pi * t - 2.6) + 5 * math.sin(2 * math.pi * t - 3.6) + 16 * M.look(t)
    v = smooth(abs(t0[0]) / HEAD_V)
    return -(90 - (90 - up) * v) - base


# --- the body -----------------------------------------------------------------------------
def chain(t):
    """BONES + 1 points in 3D, head first, equal bones, and the chest's place on the coil."""
    S = chest_s(t)
    c, th = at_s(S)
    tan = unit(tuple(a - b for a, b in zip(at_s(S + 0.5)[0], at_s(S - 0.5)[0])))
    neck = neck_pts(c, tan, t, th)
    keys = neck[::-5][:-1] + [at_s(S - BODY * j / 60)[0] for j in range(61)]
    d = catmull(keys)
    cum = [0.0]
    for a, b in zip(d, d[1:]):
        cum.append(cum[-1] + math.dist(a, b))
    n, out, j = dragon_r5.BONES, [], 0
    for i in range(n + 1):
        s = cum[-1] * i / n
        while j < len(cum) - 2 and cum[j + 1] < s:
            j += 1
        f = (s - cum[j]) / ((cum[j + 1] - cum[j]) or 1)
        out.append(tuple(d[j][m] + (d[j + 1][m] - d[j][m]) * f for m in range(3)))
    return out, S, cum[-1]


_CACHE = {}


def body_at(t):
    """(3D points, their projection, the Body on the page, rolls, chest's arc, length in 3D)."""
    t = round(t, 7)
    if t not in _CACHE:
        p3, S, length = chain(t)
        pr = [project(p, t) for p in p3]
        n = len(p3) - 1
        rolls, fs = [], []
        for i in range(n + 1):
            a, b = max(0, i - 1), min(n, i + 1)
            T = unit(tuple(x - y for x, y in zip(p3[a], p3[b])))          # towards the head
            U = unit(tuple(y - dot((0, 1, 0), T) * x for x, y in zip(T, (0, 1, 0))))   # the back: up, square to the body
            V = cross(T, U)                                                # the flank seen on the near run
            tx, ty = pr[b][0] - pr[a][0], pr[b][1] - pr[a][1]
            m = math.hypot(tx, ty) or 1.0
            nb = (-ty / m, tx / m)                                         # the page's "back side" of the outline
            N2 = tuple(nb[0] * x - nb[1] * y for x, y in zip((1, 0, 0), CAM_UP))
            rolls.append(math.atan2(-dot(V, N2), dot(U, N2)))
            seg3 = math.dist(p3[a], p3[b]) * (pr[a][3] + pr[b][3]) / 2
            fs.append(max(0.3, min(1.0, m / (seg3 or 1.0))))
        k = dragon_r5.LENGTH / LEN
        dragon_r5.CHEST = NECK / LEN + 0.02
        pts = [(x, y, d / R) for x, y, d, _ in pr]
        B = Body(dragon_r5.placed(pts, k), [q[3] for q in pr])
        _CACHE[t] = dict(p3=p3, pr=pr, pts=pts, B=B, last=dragon_r5.spine.last, rolls=rolls, fs=fs, S=S, length=length)
    return _CACHE[t]


def hip_info(leg, t):
    """(where on the page, where along the body 0..1, hip offset, in view, cos of the roll, size) for a leg."""
    b = body_at(t)
    B, rolls = b['B'], b['rolls']
    u = LEGS[leg][0]
    s = (NECK + u) / LEN
    i = min(B.n, round(s * B.n))
    cr = math.cos(rolls[i])
    T = unit(tuple(x - y for x, y in zip(b['p3'][max(0, i - 1)], b['p3'][min(B.n, i + 1)])))
    U = unit(tuple(y - T[1] * x for x, y in zip(T, (0, 1, 0))))
    vis = LEGS[leg][1] * dot(cross(T, U), TO_CAM) > 0
    hf = (-0.4 if vis else -0.15) * cr
    q, _, nb, w, _, _ = B.at(s)
    h = off(q, nb, w * hf)
    x0, y0, k = b['last']
    return (h[0] / k + x0, h[1] / k + y0), s, hf, vis, cr, B.k_at(s)


def hip_at(leg, t):
    return hip_info(leg, t)[0]


# --- the clouds and the feet ----------------------------------------------------------------
def s_foot(leg, n):
    return n * HOP + SPOT[leg]


def _when(leg, s):
    """When the leg's hip passes arc s."""
    a, b = -3.0, HOPS + 3.0
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if chest_s(m) - LEGS[leg][0] < s else (a, m)
    return (a + b) / 2


def times(leg, n):
    return _when(leg, s_foot(leg, n) - STANCE), _when(leg, s_foot(leg, n) + STANCE)


def load(leg, t, n):
    d, u = times(leg, n)
    if not d < t < u:
        return 0.0
    return math.sin(math.pi * (t - d) / (u - d)) ** 2 * (1.0 if leg.startswith('front') else 0.85)


def _spring():
    w, z = 2 * math.pi / 0.3, 0.32
    g, v, out, dt, t = 0.0, 0.0, {}, 0.0005, -1.0
    while t < 2.0:
        f = sum(load(leg, t, 0) for leg in LEGS) / 2
        a = w * w * (f - g) - 2 * z * w * v
        v += a * dt
        g += v * dt
        t += dt
        out[round(t * 2000)] = g
    return out


SPRING = _spring()


def squash(t, n):
    return SPRING.get(round((t - n) * 2000), 0.0)


def dent(leg, t, n):
    return 9.0 * load(leg, t, n) + 3.0 * max(0.0, squash(t, n))


def life(t, n):
    born = min(times(l, n)[0] for l in LEGS if l.startswith('front')) - 0.42
    gone = max(times(l, n)[1] for l in LEGS if l.startswith('hind')) + 0.06
    if t < born:
        return None
    a = (t - born) / 0.16
    if a < 1:
        c1, c3 = 1.70158, 2.70158
        return max(0.05, 1 + c3 * (a - 1) ** 3 + c1 * (a - 1) ** 2), min(1.0, a * 2.5), 0.0
    b = (t - gone) / 0.22
    if b <= 0:
        return 1.0, 1.0, 0.0
    if b >= 1:
        return None
    return 1 + 0.25 * b, (1 - b) ** 1.5, b


def cloud_at(n):
    """The middle of cloud n in 3D: under the path where the front feet land."""
    p, th = at_s(n * HOP)
    return (p[0], p[1] - SURF - 22 * CK, p[2]), th


def spot(leg, n, t):
    """Where the foot is pressed into cloud n, on the page, and its size there."""
    p, th = at_s(s_foot(leg, n))
    side = LEGS[leg][1]
    q = (p[0] + side * LAT * math.sin(th), p[1] - SURF + 9, p[2] + side * LAT * math.cos(th))
    x, y, _, k = project(q, t)
    return (x, y + dent(leg, t, n) * k), k


def foot(leg, t):
    for n in range(math.floor(t) - 2, math.floor(t) + 2):
        d, u = times(leg, n)
        if d <= t <= u:
            return spot(leg, n, t)[0], n
        d1, _ = times(leg, n + 1)
        if u < t < d1:
            h0, h1 = hip_at(leg, u), hip_at(leg, d1)
            f0, f1 = spot(leg, n, u)[0], spot(leg, n + 1, d1)[0]
            r0 = (f0[0] - h0[0], f0[1] - h0[1])
            r1 = (f1[0] - h1[0], f1[1] - h1[1])
            _, _, _, _, cr, kl = hip_info(leg, t)
            dk = max(-1.0, min(1.0, 2.5 * cr))
            tk = TUCK['front' if leg.startswith('front') else 'hind']
            tk = (tk[0] * dk * kl, tk[1] * kl)
            s = smooth((t - u) / (d1 - u))
            v = 1 - s
            rel = tuple(v * v * r0[j] + 2 * v * s * tk[j] + s * s * r1[j] for j in range(2))
            h = hip_at(leg, t)
            return (h[0] + rel[0], h[1] + rel[1]), None
    raise SystemExit(f'{leg}: no cloud at t {t:.3f}')


def reach(h, a, front, dk, kl):
    """dragon_motion's two-bone reach, its bones sized for their distance, knees mirrored
    when it heads left (dk -1), straight as it turns."""
    L1, L2 = dragon_r5.LEGS['thigh'] * kl, dragon_r5.LEGS['shin'] * kl
    dx, dy = a[0] - h[0], a[1] - h[1]
    d = min(max(math.hypot(dx, dy), abs(L1 - L2) + 1), L1 + L2 - 0.3)
    th = math.atan2(dx, dy)
    al = math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))
    a1 = th + al * (1 if front else -1) * dk
    kx, ky = h[0] + math.sin(a1) * L1, h[1] + math.cos(a1) * L1
    a2 = math.atan2(a[0] - kx, a[1] - ky)
    end = (kx + math.sin(a2) * L2, ky + math.cos(a2) * L2)
    return math.degrees(a1), math.degrees(a2), math.hypot(end[0] - a[0], end[1] - a[1])


def bends3(p3):
    out = []
    for a, b, c in zip(p3, p3[1:], p3[2:]):
        u, v = unit(tuple(y - x for x, y in zip(a, b))), unit(tuple(y - x for x, y in zip(b, c)))
        out.append(math.degrees(math.acos(max(-1.0, min(1.0, dot(u, v))))))
    return out


# --- a frame --------------------------------------------------------------------------------
def frame_pose(f):
    t = f / PER_HOP
    b = body_at(t)
    B, kk = b['B'], b['last'][2]
    ik, worst, down = [], 0.0, {}
    for leg in LEGS:
        h, s, hf, vis, cr, kl = hip_info(leg, t)
        a, n = foot(leg, t)
        dk = max(-1.0, min(1.0, 2.5 * cr))
        a1, a2, miss = reach(h, a, leg.startswith('front'), dk if n is None else (1 if cr > 0 else -1), kl)
        if n is not None:
            worst = max(worst, miss)
            down.setdefault(n, []).append((a[0], dent(leg, t, n) * kl))
        ik.append((s, a1, a2, 1 if vis else -1, dk, hf, kl))
    clouds = []
    for n in range(math.floor(t) - 3, math.floor(t) + 4):
        lf = life(t, n)
        if lf is None:
            continue
        sc, op, spread = lf
        c3, _ = cloud_at(n)
        cx, cy, d, k = project(c3, t)
        clouds.append(('cloud', cx, cy, CK * k, round(op, 2), d / R - 0.7))
        M.QUEUE.append(dict(g=squash(t, n), scale=sc, spread=spread,
                            presses=[((fx - cx) * kk, dd * kk) for fx, dd in down.get(n, [])]))
    fog = [FOG * smooth((-z - 0.15) / 0.85) for _, _, z in b['pts']]
    pose = dict(pts=b['pts'], pts_k=kk, wk=[q[3] for q in b['pr']], fs=b['fs'], fog=fog,
                keys=[(x, y) for x, y, _ in b['pts']], chest=NECK / LEN + 0.02, tilt=1.0, nod=nod(B, t),
                head_k=max(0.9, min(1.1, b['pr'][0][3])), head_sx=0.6 + 0.4 * smooth(abs(B.t[0][0]) / 0.3), ik=ik, items=clouds, mouth=M.face(t), roll=b['rolls'],
                camera=(CAM, 0.0, CAM_Y - cam_h(t) * math.cos(TILT)))
    return pose, worst


# --- on and off the coil: from the walk into the climb, and from the climb onto the walk ----------
# The developer (2026-12-21): never cut between poses. In the game the dragon
# walks the bottom of the screen to the right, climbs the right-hand side,
# walks the top to the left and climbs down the left-hand side. So there are
# two joins, each played forwards and backwards:
#
#   climbin: the walk (heading right) winds into the coil's first frame. At the
#     bottom right; backwards, it is the bottom left, coming down onto the walk.
#   climbout: the coil, a hop in (its chest on the cloud behind, heading left),
#     straightens out onto the walk heading left: the walk drawn turned round,
#     exactly as the game draws the walk along the top. At the top right;
#     backwards, the top left, stepping off the top onto the coil.
#
# Each bone's direction and length goes from one pose's to the other's, the
# head first, so the body is never stretched; sizes, rolls, shade, legs, face
# and camera are blended too, and the clouds hand over.
TRANS_N = 24


def as_pts(pose):
    """A pose's points in the keys' space, with sizes, rolls, shade and foreshortening, whichever way it was drawn."""
    if pose.get('pts'):
        n = len(pose['pts'])
        return (list(pose['pts']), list(pose['wk']), list(pose['roll']), list(pose.get('fog') or [0.0] * n),
                list(pose.get('fs') or [1.0] * n))
    placed = dragon_r5.spine(pose['keys'])
    x0, y0, k = dragon_r5.spine.last
    pts = [(x / k + x0, y / k + y0, z) for x, y, z in placed]
    n = len(pts)
    return pts, [1.0] * n, list(pose.get('roll') or [0.0] * n), [0.0] * n, [1.0] * n


def shift_pose(pose, dx, dy):
    out = dict(pose)
    if pose.get('pts'):
        out['pts'] = [(x + dx, y + dy, z) for x, y, z in pose['pts']]
    out['keys'] = [(k[0] + dx, k[1] + dy) + tuple(k[2:]) for k in pose['keys']]
    out['items'] = [(it[0], it[1] + dx, it[2] + dy) + tuple(it[3:]) for it in pose['items']]
    c = pose['camera']
    out['camera'] = (c[0], c[1] + dx, c[2] + dy)
    return out


def turned(pose):
    """The walk turned round to head left, drawn as the game draws it along the
    top (the walk's picture mirrored): the far flank, back still up, the same
    legs in front."""
    pts, wk, roll, fog, fs = as_pts(pose)
    out = dict(pose, pts=[(-x, y, z) for x, y, z in pts], pts_k=dragon_r5.LENGTH / LEN, wk=wk,
               roll=[math.pi - r for r in roll], fog=fog, fs=fs)
    out['keys'] = [(-x, y) for x, y, _ in pts]
    out['ik'] = [(L[0], -L[1], -L[2], L[3], -L[4], -L[5]) + tuple(L[6:]) for L in pose['ik']]
    out['items'] = [(it[0], -it[1]) + tuple(it[2:]) for it in pose['items']]
    c = pose['camera']
    out['camera'] = (c[0], -c[1], c[2])
    return out


def _unwrap_to(a, b):
    return b + round((a - b) / (2 * math.pi)) * 2 * math.pi


def blend_pts(a, b, T, lead='head', anchor=NECK + 60, wave=0.0):
    """Pose a to pose b at T (0..1), staggered from the lead end; a pose in the 3D studies' way (pts).
    `wave` (radians) runs a wave down the body behind the chest as it goes, trailing the move, so a
    stretch that swings round is never a straight rod; nothing at either end, so the joins hold."""
    pa, wa, ra, fa, sa = as_pts(a)
    pb, wb, rb, fb, sb = as_pts(b)
    n = len(pa) - 1
    w = [smooth(1.3 * T - 0.3 * (k / n if lead == 'head' else 1 - k / n)) for k in range(n + 1)]
    hs, ls, prev = [], [], None
    for k in range(n):
        ha = math.atan2(pa[k + 1][1] - pa[k][1], pa[k + 1][0] - pa[k][0])
        hb = math.atan2(pb[k + 1][1] - pb[k][1], pb[k + 1][0] - pb[k][0])
        if prev is not None:
            ha = prev[0] + (ha - prev[0] + math.pi) % (2 * math.pi) - math.pi
            hb = prev[1] + (hb - prev[1] + math.pi) % (2 * math.pi) - math.pi
        elif abs(hb - ha) > math.pi:
            hb += 2 * math.pi if ha > hb else -2 * math.pi
        prev = (ha, hb)
        g = (w[k] + w[k + 1]) / 2
        u = (k + 0.5) / n
        hs.append(ha + (hb - ha) * g + wave * math.sin(math.pi * T) ** 2 * smooth((u - 0.22) / 0.3)
                  * math.sin(2 * math.pi * (1.1 * u - 1.6 * T)))
        ls.append(math.dist(pa[k][:2], pa[k + 1][:2]) * (1 - g) + math.dist(pb[k][:2], pb[k + 1][:2]) * g)
    m = min(n, round(n * anchor / LEN))
    g = w[m]
    pts = [None] * (n + 1)
    pts[m] = (pa[m][0] + (pb[m][0] - pa[m][0]) * g, pa[m][1] + (pb[m][1] - pa[m][1]) * g)
    for k in range(m, n):
        pts[k + 1] = (pts[k][0] + ls[k] * math.cos(hs[k]), pts[k][1] + ls[k] * math.sin(hs[k]))
    for k in range(m, 0, -1):
        pts[k - 1] = (pts[k][0] - ls[k - 1] * math.cos(hs[k - 1]), pts[k][1] - ls[k - 1] * math.sin(hs[k - 1]))
    mx = lambda x, y, k: x + (y - x) * w[k]
    pts = [(pts[k][0], pts[k][1], mx(pa[k][2], pb[k][2], k)) for k in range(n + 1)]
    roll = [mx(ra[k], _unwrap_to(ra[k], rb[k]), k) for k in range(n + 1)]
    gg = smooth(T)
    ik = []
    for la, lb in zip(a['ik'], b['ik']):
        gi = w[min(n, round(la[0] * n))]
        ka, kb = (la[6] if len(la) > 6 else 1.0), (lb[6] if len(lb) > 6 else 1.0)
        ik.append((la[0] + (lb[0] - la[0]) * gi, la[1] + (lb[1] - la[1]) * gi, la[2] + (lb[2] - la[2]) * gi,
                   la[3] if gi < 0.5 else lb[3], la[4] + (lb[4] - la[4]) * gi, la[5] + (lb[5] - la[5]) * gi,
                   ka + (kb - ka) * gi))
    ca, cb = a['camera'], b['camera']
    fa_, fb_ = a['mouth'], b['mouth']
    return dict(pts=pts, pts_k=dragon_r5.LENGTH / LEN, keys=[(x, y) for x, y, _ in pts],
                wk=[mx(wa[k], wb[k], k) for k in range(n + 1)], roll=roll,
                fog=[mx(fa[k], fb[k], k) for k in range(n + 1)], fs=[mx(sa[k], sb[k], k) for k in range(n + 1)],
                chest=NECK / LEN + 0.02, tilt=a.get('tilt', 0.2) + (b.get('tilt', 0.2) - a.get('tilt', 0.2)) * gg,
                nod=a['nod'] + (b['nod'] - a['nod']) * w[0], ik=ik,
                head_k=a.get('head_k', 1.0) + (b.get('head_k', 1.0) - a.get('head_k', 1.0)) * w[0],
                head_sx=a.get('head_sx', 1.0) + (b.get('head_sx', 1.0) - a.get('head_sx', 1.0)) * w[0],
                mouth={k: fa_.get(k, 0.0) + (fb_.get(k, 0.0) - fa_.get(k, 0.0)) * gg for k in set(fa_) | set(fb_)},
                camera=(ca[0] + (cb[0] - ca[0]) * gg, ca[1] + (cb[1] - ca[1]) * gg, ca[2] + (cb[2] - ca[2]) * gg))


def _quiet(fn, *args):
    q = len(M.QUEUE)
    out = fn(*args)
    del M.QUEUE[q:]
    return out


F_IN = 18                                 # the walk's frame it winds in from: front feet on the cloud ahead
WAVE_IN = 0.6                             # the wave down the body as it winds on or off the coil (blend_pts)


def _cloud_swap(ca, cb, g):
    """A cloud of pose a becoming a cloud of pose b: it moves and resizes."""
    return ('cloud', ca[1] + (cb[1] - ca[1]) * g, ca[2] + (cb[2] - ca[2]) * g, ca[3] + (cb[3] - ca[3]) * g,
            1.0, ca[5] + (cb[5] - ca[5]) * g)


def climbin_pose(f):
    T = f / (TRANS_N - 1)
    a = _quiet(M.frame_pose, F_IN)[0]
    b = _quiet(frame_pose, 0)[0]
    ahead = max(a['items'], key=lambda it: it[1])
    c0 = min(b['items'], key=lambda it: abs(it[1]) + abs(it[2]))       # the coil's first cloud
    b = shift_pose(b, ahead[1] - c0[1], ahead[2] - c0[2])
    c0 = min(b['items'], key=lambda it: math.hypot(it[1] - ahead[1], it[2] - ahead[2]))
    pose = blend_pts(a, b, T, 'head', wave=WAVE_IN)
    g = smooth(T)
    clouds = [_cloud_swap(ahead, c0, g)]
    for it in a['items']:
        if it is not ahead:
            clouds.append(it[:4] + (round(it[4] * (1 - g), 2), it[5]))
    pose['items'] = [c for c in clouds if c[4] > 0.02]
    for _ in pose['items']:
        M.QUEUE.append(dict(g=0.1, scale=1.0, spread=0.0, presses=[]))
    return pose, 0.0


F_OUT = PER_HOP                            # the coil's frame it steps off from: a hop in, heading left


def climbout_pose(f):
    T = f / (TRANS_N - 1)
    a = _quiet(frame_pose, F_OUT)[0]
    b = turned(_quiet(M.frame_pose, F_IN)[0])
    cb = min(b['items'], key=lambda it: it[1])                          # the walk's cloud ahead (on the left now)
    ca = min(a['items'], key=lambda it: math.hypot(it[1] - a['pts'][20][0], it[2] - a['pts'][20][1]) if it[4] > 0.5 else 1e9)
    b = shift_pose(b, ca[1] - cb[1], ca[2] - cb[2])
    cb = min(b['items'], key=lambda it: math.hypot(it[1] - ca[1], it[2] - ca[2]))
    pose = blend_pts(a, b, T, 'head', wave=WAVE_IN)
    g = smooth(T)
    clouds = [_cloud_swap(ca, cb, g)]
    for it in a['items']:
        if it is not ca:
            clouds.append(it[:4] + (round(it[4] * (1 - g), 2), it[5]))
    for it in b['items']:
        if it is not cb:
            clouds.append(it[:4] + (round(it[4] * g, 2), it[5]))
    pose['items'] = [c for c in clouds if c[4] > 0.02]
    for _ in pose['items']:
        M.QUEUE.append(dict(g=0.1, scale=1.0, spread=0.0, presses=[]))
    return pose, 0.0


TRANS = {'climbin': (climbin_pose, TRANS_N), 'climbout': (climbout_pose, TRANS_N)}


def build_trans(out_dir, names=None):
    from PIL import Image
    os.makedirs(out_dir, exist_ok=True)
    for name, (fn, n) in TRANS.items():
        if names and name not in names:
            continue
        M.QUEUE.clear()
        svgs = []
        for f in range(n):
            ps, _ = fn(f)
            svgs.append(dragon(OPTIONS['A'], ps))
        assert not M.QUEUE
        pairs = [write(out_dir, f'{name}-{f:02d}', s) for f, s in enumerate(svgs)]
        render(pairs, 1.0)
        ims = [Image.open(b).convert('RGBA') for _, b in pairs]
        bg = Image.new('RGBA', ims[0].size, (243, 230, 214, 255))
        gif = [Image.alpha_composite(bg, im).convert('P', palette=Image.ADAPTIVE) for im in ims]
        gif = gif + [gif[-1]] * 8 + gif[::-1] + [gif[0]] * 8                     # there and back, as the game plays it
        gif[0].save(out_dir + f'/_{name}.gif', save_all=True, append_images=gif[1:], duration=70, loop=0, disposal=2)
        print(f'{name}: {n} frames')


def build(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for old in os.listdir(out_dir):
        if old.startswith('spiral-'):
            os.remove(os.path.join(out_dir, old))
    print(f'coil {2 * R:.0f} wide, each cloud {RISE_W:.0f} higher, camera {math.degrees(TILT):.0f} degrees down')
    for leg in LEGS:
        d, u = times(leg, 0)
        print(f'  {leg}: down {d:+.2f} to {u:+.2f} of a hop')
    M.QUEUE.clear()
    svgs, worst, worst_foot = [], 0.0, 0.0
    for f in range(FRAMES):
        ps, miss = frame_pose(f)
        b = body_at(f / PER_HOP)
        bend = bends3(b['p3'])
        worst, worst_foot = max(worst, max(bend)), max(worst_foot, miss)
        if max(bend) > M.MAX_BEND:
            raise SystemExit(f'frame {f}: bone {bend.index(max(bend)) + 1} bends {max(bend):.0f} degrees')
        if abs(b['length'] / LEN - 1) > 0.01:
            raise SystemExit(f'frame {f}: the body is stretched by {b["length"] / LEN:.3f}')
        if miss > 1.0:
            raise SystemExit(f'frame {f}: a planted foot is {miss:.1f} px off its cloud')
        svgs.append(dragon(OPTIONS['A'], ps))
    assert not M.QUEUE
    print(f'{FRAMES} frames, sharpest bend {worst:.0f} degrees (3D), planted feet within {worst_foot:.2f} px')
    pairs = [write(out_dir, f'spiral-{f:02d}', s) for f, s in enumerate(svgs)]
    render(pairs, 1.0)
    from PIL import Image
    ims = [Image.open(b).convert('RGBA') for _, b in pairs]
    bg = Image.new('RGBA', ims[0].size, (243, 230, 214, 255))
    gif = [Image.alpha_composite(bg, im).convert('P', palette=Image.ADAPTIVE) for im in ims]
    gif[0].save(out_dir + '/_spiral.gif', save_all=True, append_images=gif[1:], duration=55, loop=0, disposal=2)


if __name__ == '__main__':
    if _ARGS and _ARGS[0] == 'trans':
        build_trans(HERE + '/out/dragon-motion', _ARGS[1:])
    else:
        build(HERE + '/out/dragon-motion')
