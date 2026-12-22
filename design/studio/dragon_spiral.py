"""Dragon movement, study 2: spiralling up clouds.

The developer's note (2026-12-19): as well as stairs, it can go straight up
in a spiral, a cloud on the right, then one on the left a little higher, then
the right again, and the head looks well up.

How it is made: the path is a coil seen from the side, like a dragon wound
round a pillar with no pillar. It runs right across the front, turns away up
the right-hand side, runs left across the back, and comes round the left side
to the front again. A cloud sits on each run, right of the middle in front
and left of it behind, so the clouds go right, left, right, each higher. Most
of the climb comes between clouds, so each landing is nearly level.

The body rolls as it goes round (dragon_r5's roll): heading right we see its
left flank, going away up the right side its back, heading left its right
flank, and coming round the left side its belly. The runs in front are drawn
over the runs behind, so the coil crosses itself.

Each hop is the last one mirrored and raised, so the loop is a whole number of
turns. The same checks as the walk: no bone bends more than 30 degrees, the
body is never stretched, every planted foot stays on its spot.

    python design/studio/dragon_spiral.py   ->  design/studio/out/dragon-motion/
"""
import bisect
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = sys.argv[:1]                  # dragon_motion's mode: the walk's (its face, head and cloud are used here)
import dragon_motion as M
import dragon_r5
import dragon_r6
from common import HERE
from dragon_r5 import OPTIONS, dragon, render, write, Body, off

PER_HOP = 24
HOPS = 4                                 # even: a loop of whole turns
FRAMES = PER_HOP * HOPS
M.HOPS = HOPS                            # the face's loop (tongue, look, blink) runs over these hops
LEN, NECK = M.LEN, M.NECK
BODY = LEN - NECK
HOP = M.HOP                              # 242: half a turn, so the back feet land on the cloud the front feet used
TH_C = 0.35                              # where on the turn the front cloud sits: right of the middle
K = 0.8                                  # how much of the climb waits for between clouds (1: flat on each cloud)
RATIO = 0.44                             # the climb per turn against the coil's width
STANCE = 19.0
SURF = 42.0
CK = M.CK
CAM = 0.8
dragon_r5.W, dragon_r5.H = 440, 460
LEGS = M.LEGS
SPOT = M.SPOT
TUCK = M.TUCK
OTHER = {'front near': 'front far', 'front far': 'front near', 'hind near': 'hind far', 'hind far': 'hind near'}


# --- the coil ---------------------------------------------------------------------------
def raw(th, r, c):
    return r * math.sin(th), -c * (th - TH_C - K * math.sin(2 * (th - TH_C)) / 2)


def _arc(r, c, a, b, n=4000):
    s, p = 0.0, raw(a, r, c)
    for k in range(1, n + 1):
        q = raw(a + (b - a) * k / n, r, c)
        s += math.hypot(q[0] - p[0], q[1] - p[1])
        p = q
    return s


R = HOP / _arc(1.0, RATIO, TH_C, TH_C + math.pi)
C = RATIO * R
RISE = C * math.pi                       # how much higher each cloud is than the last
XC = R * math.sin(TH_C)                  # the front cloud's place on the path

_TH = [TH_C + k * 0.002 for k in range(int(-4 * math.pi / 0.002), int(7 * math.pi / 0.002))]
_S = [0.0]
for _a, _b in zip(_TH, _TH[1:]):
    _p, _q = raw(_a, R, C), raw(_b, R, C)
    _S.append(_S[-1] + math.hypot(_q[0] - _p[0], _q[1] - _p[1]))
_S0 = _S[_TH.index(TH_C)]
_S = [s - _S0 for s in _S]


def at_s(s):
    """(x, y, turn angle) at arc length s along the coil, 0 at the first cloud."""
    i = min(max(1, bisect.bisect_left(_S, s)), len(_S) - 1)
    f = (s - _S[i - 1]) / (_S[i] - _S[i - 1])
    th = _TH[i - 1] + (_TH[i] - _TH[i - 1]) * f
    x, y = raw(th, R, C)
    return x, y, th


def chest_s(t):
    return LEGS['front near'][0] + HOP * (t - M.SLOW / (4 * math.pi) * math.sin(4 * math.pi * t))


def smooth(v):
    v = min(1.0, max(0.0, v))
    return v * v * (3 - 2 * v)


# --- the neck and head --------------------------------------------------------------------
def neck_keys(c, tan, t, th):
    """As the walk's, but the neck ends up-and-forward whichever way it heads,
    straight up as it turns, so the head is always looking up the coil."""
    ph = 2 * math.pi * t
    a0 = math.atan2(-tan[1], tan[0])
    s = max(-1.0, min(1.0, 1.6 * math.cos(th)))
    up = 72 - 8 * math.sin(ph - 0.3) + 10 * M.look(t)
    a1 = math.radians(90 + (up - 90) * s)
    d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    pts, x, y, n = [c], c[0], c[1], 40
    for k in range(n):
        u = (k + 0.5) / n
        e = u * u * (3 - 2 * u)
        h = a0 + d * (0.5 * u + 0.5 * e) + M.neck_wave(u, t) * s   # the walk's wave up the neck, mirrored with the heading
        x += NECK / n * math.cos(h)
        y -= NECK / n * math.sin(h)
        pts.append((x, y))
    z = math.cos(th)
    return [(x, y, z) for x, y in pts[::-5][:-1]]


def nod(B, t):
    """The head's own turn: well up on the runs (more when it looks up), straight up as it turns round."""
    t0 = B.t[0]
    base = max(-45.0, min(45.0, math.degrees(math.atan2(-t0[1], abs(t0[0])))))
    up = 40 + 6 * math.sin(2 * math.pi * t - 2.6) + 5 * math.sin(2 * math.pi * t - 3.6) + 16 * M.look(t)
    v = smooth(abs(t0[0]) / 0.55)
    return -(90 - (90 - up) * v) - base


# --- the body -----------------------------------------------------------------------------
def keys_at(t):
    S = chest_s(t)
    x, y, th = at_s(S)
    x2, y2, _ = at_s(S + 1)
    m = math.hypot(x2 - x, y2 - y)
    neck = neck_keys((x, y), ((x2 - x) / m, (y2 - y) / m), t, th)
    body = BODY
    for _ in range(3):
        keys = list(neck)
        n = int(body / 6.0)
        for j in range(n + 1):
            px, py, pth = at_s(S - body * j / n)
            keys.append((px, py, math.cos(pth)))
        body += LEN - dragon_r6.plen(keys)
    return keys, S


_CACHE = {}


def body_at(t):
    t = round(t, 7)
    if t not in _CACHE:
        keys, S = keys_at(t)
        dragon_r5.CHEST = NECK / LEN + 0.02
        B = Body(dragon_r5.spine(keys))
        rolls = [at_s(S - max(0.0, i * LEN / B.n - NECK))[2] for i in range(B.n + 1)]
        _CACHE[t] = (keys, B, dragon_r5.spine.last, S, rolls)
    return _CACHE[t]


def hip_info(leg, t):
    """(where in the world, distance behind the chest, hip offset, in view, cos of the roll) for a leg at time t.
    A leg in view hangs from low on the flank (-0.4), one behind from nearer the back (-0.15), as in the
    stills; rolled round, the same rule mirrors, and both meet in the middle as it turns."""
    _, B, last, S, _ = body_at(t)
    front, near = leg.startswith('front'), leg.endswith('near')
    base = 28 if front else 149
    cr = math.cos(at_s(S - base)[2])
    u = base + 5 * cr * (1 if near else -1)
    vis = (cr > 0) == near
    hf = (-0.4 if vis else -0.15) * cr
    q, _, nb, w, _, _ = B.at((NECK + u) / LEN)
    h = off(q, nb, w * hf)
    x0, y0, k = last
    return (h[0] / k + x0, h[1] / k + y0), u, hf, vis, cr


def hip_at(leg, t):
    return hip_info(leg, t)[0]


# --- the clouds and the feet: cloud n is cloud 0 mirrored n times and raised -----------------
def role(leg, n):
    """Which of the stills' legs this one plays on cloud n: the other side's on the back runs."""
    return leg if n % 2 == 0 else OTHER[leg]


def _when(leg, x):
    lo = -0.6
    f = lambda t: hip_at(leg, t)[0] - x
    t = lo
    while f(t + 0.01) < 0:
        t += 0.01
    a, b = t, t + 0.01
    for _ in range(30):
        m = (a + b) / 2
        a, b = (m, b) if f(m) < 0 else (a, m)
    return (a + b) / 2


TIMES = {leg: (_when(leg, XC + SPOT[leg] - STANCE), _when(leg, XC + SPOT[leg] + STANCE)) for leg in LEGS}


def times(leg, n):
    d, u = TIMES[role(leg, n)]
    return d + n, u + n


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


def spot(leg, n, t):
    sx = XC + SPOT[role(leg, n)]
    return ((-1) ** n * sx, SURF - n * RISE - 9 + dent(leg, t, n))


def foot(leg, t):
    for n in range(math.floor(t) - 2, math.floor(t) + 2):
        d, u = times(leg, n)
        if d <= t <= u:
            return spot(leg, n, t), n
        d1, _ = times(leg, n + 1)
        if u < t < d1:
            h0, h1 = hip_at(leg, u), hip_at(leg, d1)
            f0, f1 = spot(leg, n, u), spot(leg, n + 1, d1)
            r0 = (f0[0] - h0[0], f0[1] - h0[1])
            r1 = (f1[0] - h1[0], f1[1] - h1[1])
            dk = max(-1.0, min(1.0, 2.5 * hip_info(leg, t)[4]))
            tk = TUCK['front' if leg.startswith('front') else 'hind']
            tk = (tk[0] * dk, tk[1])
            s = smooth((t - u) / (d1 - u))
            v = 1 - s
            rel = tuple(v * v * r0[j] + 2 * v * s * tk[j] + s * s * r1[j] for j in range(2))
            h = hip_at(leg, t)
            return (h[0] + rel[0], h[1] + rel[1]), None
    raise SystemExit(f'{leg}: no cloud at t {t:.3f}')


def reach(h, a, front, dk):
    """dragon_motion's two-bone reach, knees mirrored when it heads left (dk -1), straight as it turns."""
    L1, L2 = dragon_r5.LEGS['thigh'], dragon_r5.LEGS['shin']
    dx, dy = a[0] - h[0], a[1] - h[1]
    d = min(max(math.hypot(dx, dy), abs(L1 - L2) + 1), L1 + L2 - 0.3)
    th = math.atan2(dx, dy)
    al = math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))
    a1 = th + al * (1 if front else -1) * dk
    kx, ky = h[0] + math.sin(a1) * L1, h[1] + math.cos(a1) * L1
    a2 = math.atan2(a[0] - kx, a[1] - ky)
    end = (kx + math.sin(a2) * L2, ky + math.cos(a2) * L2)
    return math.degrees(a1), math.degrees(a2), math.hypot(end[0] - a[0], end[1] - a[1])


# --- a frame --------------------------------------------------------------------------------
def frame_pose(f):
    t = f / PER_HOP
    keys, B, last, S, rolls = body_at(t)
    kk = last[2]
    ik, worst, down = [], 0.0, {}
    for leg in LEGS:
        h, u, hf, vis, cr = hip_info(leg, t)
        a, n = foot(leg, t)
        dk = max(-1.0, min(1.0, 2.5 * cr))
        a1, a2, miss = reach(h, a, leg.startswith('front'), dk if n is None else (1 if cr > 0 else -1))
        if n is not None:
            worst = max(worst, miss)
            down.setdefault(n, []).append((a[0], dent(leg, t, n)))
        ik.append(((NECK + u) / LEN, a1, a2, 1 if vis else -1, dk, hf))
    clouds = []
    for n in range(math.floor(t) - 3, math.floor(t) + 4):
        lf = life(t, n)
        if lf is None:
            continue
        sc, op, spread = lf
        cx = (-1) ** n * (XC + 1)
        clouds.append(('cloud', cx, SURF + 22 * CK - n * RISE, CK, round(op, 2), math.cos(TH_C + n * math.pi) - 0.7))
        M.QUEUE.append(dict(g=squash(t, n), scale=sc, spread=spread,
                            presses=[((fx - cx) * kk, dd * kk) for fx, dd in down.get(n, [])]))
    pose = dict(keys=keys, chest=NECK / LEN + 0.02, tilt=1.0, nod=nod(B, t), ik=ik, items=clouds, mouth=M.face(t),
                roll=rolls, camera=(CAM, 0.0, 10 - RISE * t))
    return pose, worst


def build(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for old in os.listdir(out_dir):
        if old.startswith('spiral-'):
            os.remove(os.path.join(out_dir, old))
    print(f'coil {2 * R:.0f} wide, each cloud {RISE:.0f} higher')
    for leg, (d, u) in TIMES.items():
        print(f'  {leg}: down {d:+.2f} to {u:+.2f} of a hop')
    M.QUEUE.clear()
    svgs, worst, worst_foot = [], 0.0, 0.0
    for f in range(FRAMES):
        ps, miss = frame_pose(f)
        b, k = M.bends(ps)
        worst, worst_foot = max(worst, max(b)), max(worst_foot, miss)
        if max(b) > M.MAX_BEND:
            raise SystemExit(f'frame {f}: bone {b.index(max(b)) + 1} bends {max(b):.0f} degrees')
        if abs(k - 1) > 0.01:
            raise SystemExit(f'frame {f}: the body is stretched by {k:.3f}')
        if miss > 1.0:
            raise SystemExit(f'frame {f}: a planted foot is {miss:.1f} px off its cloud')
        svgs.append(dragon(OPTIONS['A'], ps))
    assert not M.QUEUE
    print(f'{FRAMES} frames, sharpest bend {worst:.0f} degrees, planted feet within {worst_foot:.2f} px')
    pairs = [write(out_dir, f'spiral-{f:02d}', s) for f, s in enumerate(svgs)]
    render(pairs, 1.0)
    from PIL import Image
    ims = [Image.open(b).convert('RGBA') for _, b in pairs]
    bg = Image.new('RGBA', ims[0].size, (243, 230, 214, 255))
    gif = [Image.alpha_composite(bg, im).convert('P', palette=Image.ADAPTIVE) for im in ims]
    gif[0].save(out_dir + '/_spiral.gif', save_all=True, append_images=gif[1:], duration=55, loop=0, disposal=2)


if __name__ == '__main__':
    build(HERE + '/out/dragon-motion')
