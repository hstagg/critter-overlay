"""Dragon movement, study 1: walking on clouds.

The developer approved the still shapes in round 7 (2026-12-17) and asked
for the movement next, with one rule: the tail and body change shape
smoothly in every frame, no kinks.

Notes on the first try (2026-12-19): the head was rigid and the whole thing
should move; the feet must touch the clouds; and the clouds are its path. It
pounces forward, a cloud comes up where it will land, the front feet land on
it, then the body snakes after them, a mix of slithering and jumping, the way
a Chinese dragon moves. The cloud is a spring: it squashes where each foot
lands, right under the foot, and bounces back. When the back feet have used
it, it puffs away.

How it is made:
- The path. The chest rides a line of hops, low at each cloud and high
  between, and every part of the body passes through the same places the
  chest did (as a dragon dance's body follows its head). So the back feet
  come down on the very cloud the front feet used.
- The hop. The front and back legs are half a hop apart, so while the front
  pair is in the air the back pair is on a cloud, and the other way round.
  It slows as it lands on each cloud and speeds up as it springs off.
- The feet. Each foot is put on its cloud and the leg is bent to reach it
  (two-bone reach), so a planted foot stays where it landed while the body
  passes over it. Between clouds the foot tucks up and reaches for the next.
- The head. The neck lunges forward as it springs off, and the head looks up,
  then looks down at the next cloud before it lands and dips as it lands.
- The cloud. It pops up ahead, squashes under each foot with a dent at the
  foot and a little bulge either side, bounces back, and puffs away.

Every frame is checked: no bone may bend more than MAX_BEND degrees from the
one before it, the body is never stretched, and every planted foot is on its
spot on the cloud. The run stops if one is not.

    python design/studio/dragon_motion.py [walk|climb]  ->  design/studio/out/dragon-motion/
"""
import bisect
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, OL, ell, line
import dragon_r5
import dragon_r6                       # round 6's body, legs and frame
from dragon_r5 import OPTIONS, dragon, render, write, swirl, Body, off

MODE = sys.argv[1] if len(sys.argv) > 1 else 'walk'
MAX_BEND = 30.0
PER_HOP = 24                           # frames a hop
HOPS = 3                               # the loop: three hops, so the head can do something different in each
FRAMES = PER_HOP * HOPS
RISE = {'walk': 0.0, 'climb': 64.0}[MODE]   # how much higher each cloud is than the last: stairs
LEN = dragon_r5.LENGTH                 # 420, the approved length
NECK = 92                              # the neck's length, chest to head
BODY = LEN - NECK
A = 72.0                               # how high it hops
SLOW = 0.32                            # how much it slows on each cloud
CK = 1.3                              # the clouds' size
CAM = 0.78
dragon_r5.W, dragon_r5.H = 520, 320

# The legs, where the approved stills have them: distance behind the chest,
# and near (1) or far (-1). Far legs hang from nearer the back.
LEGS = {'front far': (23, -1), 'front near': (33, 1), 'hind far': (144, -1), 'hind near': (154, 1)}
HIPF = {1: -0.4, -1: -0.15}
REACH = dragon_r5.LEGS['thigh'] + dragon_r5.LEGS['shin']
SPOT = {'front far': -7, 'front near': 5, 'hind far': -7, 'hind near': 5}   # where on the cloud each foot lands
STANCE = 19.0 if MODE == "walk" else 16.0                          # the hip passes this far either side of its foot while it is down
TUCK = {'front': (10, 12), 'hind': (-14, 14)}

HOP = 2 * (LEGS['hind near'][0] - LEGS['front near'][0])      # path length of one hop: back legs half a hop behind


# --- the path: hops, low at each cloud ----------------------------------------------
def solve_d():
    lo, hi = 80.0, HOP
    for _ in range(50):
        d = (lo + hi) / 2
        n = 2000
        s = sum(math.hypot(d / n, A / 2 * (math.cos(2 * math.pi * (k + 1) / n) - math.cos(2 * math.pi * k / n)) - RISE / n)
                for k in range(n))
        lo, hi = (d, hi) if s < HOP else (lo, d)
    return (lo + hi) / 2


D = solve_d()                          # the gap between clouds
_XS = [k * 0.25 for k in range(-int(3 * D / 0.25), int(3 * D / 0.25))]
_SS = [0.0]
for _a, _b in zip(_XS, _XS[1:]):
    _SS.append(_SS[-1] + math.hypot(_b - _a, A / 2 * (math.cos(2 * math.pi * _b / D) - math.cos(2 * math.pi * _a / D))
                                    - RISE * (_b - _a) / D))
_S0 = _SS[_XS.index(0.0)]
_SS = [s - _S0 for s in _SS]


def path_y(x):
    return -A * (1 - math.cos(2 * math.pi * x / D)) / 2 - RISE * x / D


def x_at(s):
    """The path's x at arc length s (0 at the first cloud), any s: the path repeats every hop."""
    n = math.floor(s / HOP)
    s -= n * HOP
    i = bisect.bisect_left(_SS, s)
    a, b = _SS[i - 1], _SS[i]
    return _XS[i - 1] + (_XS[i] - _XS[i - 1]) * (s - a) / (b - a) + n * D


def chest_s(t):
    """Where the chest is along the path at time t (in hops). It slows on each
    cloud (front feet at t = 0, back feet at t = 1/2) and speeds up off it."""
    return LEGS['front near'][0] + HOP * (t - SLOW / (4 * math.pi) * math.sin(4 * math.pi * t))


# --- the head and neck -------------------------------------------------------------------
def neck_keys(c, tan, t):
    """The neck from the chest c to the head, as keys from the head down. It
    leaves the chest the way the body is going and turns up evenly along its
    length to its end angle, so however the chest dips the turn is spread over
    the whole neck (no kink). The end angle drops as it lunges off a cloud."""
    ph = 2 * math.pi * t
    a0 = math.atan2(-tan[1], tan[0])
    a1 = math.radians(66 - 10 * math.sin(ph - 0.3) + 4 * math.cos(2 * ph) + 14 * look(t) + (8 if RISE else 0))
    pts, x, y, n = [c], c[0], c[1], 40
    for k in range(n):
        u = (k + 0.5) / n
        e = u * u * (3 - 2 * u)
        h = a0 + (a1 - a0) * (0.5 * u + 0.5 * e) + neck_wave(u, t)
        x += NECK / n * math.cos(h)
        y -= NECK / n * math.sin(h)
        pts.append((x, y))
    return [(x, y, 0.0) for x, y in pts[::-5][:-1]]


def neck_wave(u, t):
    """The body's wave carried on up the neck (the developer, 2026-12-21: the
    head and neck are one with the body, never parked): a slow S that runs
    from the chest to the head, growing toward the head, so the head sways
    and follows through behind the body's rise and fall."""
    return math.radians(13) * u * math.sin(2 * math.pi * t - 2.6 * u - 0.4)


def window(t, a, b, r=0.12):
    """0 outside a..b, 1 inside, easing in and out over r."""
    def ss(v):
        v = min(1.0, max(0.0, v))
        return v * v * (3 - 2 * v)
    return ss((t - a) / r) * ss((b - t) / r)


def look(t):
    """Now and then it looks up for a moment: in the second hop of the loop."""
    return window(t % HOPS, 1.05, 1.75, 0.18)


def nod(t):
    """Head angle on top of the neck's: up as it springs off, down at the next cloud before landing."""
    ph = 2 * math.pi * t
    return (12 + 13 * math.sin(ph - 2.6) + 3 * math.sin(2 * ph + 0.5) + 7 * math.sin(ph - 3.6)   # follow-through
            - 26 * look(t) - (10 if RISE else 0))


def tongue(t):
    """(how far out 0..1, flick angle): the forked tongue darts in and out, in the first and third hops."""
    T = t % HOPS
    w = max(window(T, 0.22, 0.6, 0.06), window(T, 2.5, 2.88, 0.06))
    if w <= 0:
        return 0.0, 0.0
    ext = w * (0.35 + 0.65 * (0.5 - 0.5 * math.cos(2 * math.pi * T / 0.125)))
    return ext, 9 * math.sin(2 * math.pi * T / 0.0625)


def face(t):
    """The mouth and eyes at time t: the jaw drops a little each time it springs off,
    more when the tongue is out or it looks up; it blinks once a loop."""
    T = t % HOPS
    ext, flick = tongue(t)
    hop = window(T % 1, 0.06, 0.34, 0.1)
    jaw = 6 * hop + 18 * min(1.0, ext * 2) + 10 * look(t)
    blink = max(0.0, 1 - abs(T - 2.15) * PER_HOP / 1.5)
    return dict(jaw=jaw, tongue=ext, flick=flick, blink=blink, look=-2.5 * look(t))


def keys_at(t):
    S = chest_s(t)
    cx = x_at(S)
    c = (cx, path_y(cx))
    x2 = x_at(S + 1)
    tan = (x2 - cx, path_y(x2) - c[1])
    m = math.hypot(*tan)
    tan = (tan[0] / m, tan[1] / m)
    neck = neck_keys(c, tan, t)
    body = BODY
    for _ in range(3):                    # the tail's end is trimmed so the whole spine is LEN: no stretch
        keys = list(neck)
        n = int(body / 6.0)
        for j in range(n + 1):
            x = x_at(S - body * j / n)
            keys.append((x, path_y(x), 0.0))
        body += LEN - dragon_r6.plen(keys)
    return keys


# --- legs ---------------------------------------------------------------------------------
def body_at(t):
    keys = keys_at(t)
    dragon_r5.CHEST = NECK / LEN + 0.02
    B = Body(dragon_r5.spine(keys))
    return keys, B, dragon_r5.spine.last


def hip(B, last, leg):
    u, side = LEGS[leg]
    q, _, nb, w, _, _ = B.at((NECK + u) / LEN)
    h = off(q, nb, w * HIPF[side])
    x0, y0, k = last
    return (h[0] / k + x0, h[1] / k + y0)


# hips over a fine grid of time, so stance times can be found and swing ends known
_TT = [k / 400 - 1 for k in range(1201)]


def _hips():
    out = {}
    for t in _TT:
        _, B, last = body_at(t)
        for leg in LEGS:
            out.setdefault(leg, []).append(hip(B, last, leg))
    return out


def _saved(name, make):
    """Worked out once and kept (out/kept/), until this file or the body's shape changes: it takes many seconds."""
    import hashlib
    import json
    src = b''.join(open(os.path.join(HERE, f), 'rb').read() for f in ('dragon_motion.py', 'dragon_r5.py', 'dragon_r6.py'))
    f = os.path.join(HERE, 'out', 'kept', f'{name}-{MODE}-{hashlib.sha1(src).hexdigest()[:12]}.json')
    if os.path.exists(f):
        return json.load(open(f))
    v = make()
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f'{f}.{os.getpid()}', 'w') as fh:
        json.dump(v, fh)
    try:
        os.replace(f'{f}.{os.getpid()}', f)
    except OSError:
        os.remove(f'{f}.{os.getpid()}')
    return v


_HIPS = _saved('hips', _hips)


def hip_at(leg, t):
    n = math.floor(t)
    f = (t - n + 1) * 400                 # the table runs from t = -1
    i = min(int(f), 798)
    a, b = _HIPS[leg][i], _HIPS[leg][i + 1]
    g = f - i
    return (a[0] + (b[0] - a[0]) * g + n * D, a[1] + (b[1] - a[1]) * g - n * RISE)


def when(leg, x):
    """The time (between -1 and 2) when this leg's hip is at x."""
    xs = [h[0] for h in _HIPS[leg]]
    i = bisect.bisect_left(xs, x)
    return _TT[i - 1] + (x - xs[i - 1]) / (xs[i] - xs[i - 1]) / 400


TIMES = {}                              # leg -> (down, up) on cloud 0
for _leg in LEGS:
    _x = SPOT[_leg]
    TIMES[_leg] = (when(_leg, _x - STANCE), when(_leg, _x + STANCE))

# --- the clouds: where they sit, and the spring ---------------------------------------------
SURF = 42.0 if MODE == "walk" else 38.0                             # the top of a cloud, where the feet press
CLOUD_Y = SURF + 22 * CK


def load(leg, t, n):
    """How hard this leg presses on cloud n at time t: 0 to 1, a smooth bump while it is down."""
    d, u = TIMES[leg][0] + n, TIMES[leg][1] + n
    if not d < t < u:
        return 0.0
    return math.sin(math.pi * (t - d) / (u - d)) ** 2 * (1.0 if leg.startswith('front') else 0.85)


def _spring():
    """The whole cloud's squash over its life (cloud 0): a damped spring pushed by the feet."""
    w, z = 2 * math.pi / 0.3, 0.32
    g, v, out, dt = 0.0, 0.0, {}, 0.0005
    t = -1.0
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
    """How far the foot sinks in: under the foot the cloud gives a little more than the whole."""
    return 9.0 * load(leg, t, n) + 3.0 * max(0.0, squash(t, n))


def life(t, n):
    """(scale, opacity, spread) of cloud n: pops up before the front feet land, puffs away after the back feet go."""
    born = TIMES['front far'][0] + n - 0.42
    gone = max(TIMES[l][1] for l in LEGS if l.startswith('hind')) + n + 0.06
    if t < born:
        return None
    a = (t - born) / 0.16
    if a < 1:
        c1, c3 = 1.70158, 2.70158               # ease out with a little overshoot: it pops
        e = 1 + c3 * (a - 1) ** 3 + c1 * (a - 1) ** 2
        return max(0.05, e), min(1.0, a * 2.5), 0.0
    b = (t - gone) / 0.22
    if b <= 0:
        return 1.0, 1.0, 0.0
    if b >= 1:
        return None
    return 1 + 0.25 * b, (1 - b) ** 1.5, b


def foot(leg, t):
    """Where this foot's ankle goes at time t (the world), and whether it is down."""
    d, u = TIMES[leg]
    n = math.floor(t - d)                 # the cloud it last came down on
    if t <= u + n:                          # down on cloud n
        return (n * D + SPOT[leg], SURF - n * RISE - 9 + dent(leg, t, n)), n
    t0, t1 = u + n, d + n + 1             # in the air from cloud n to cloud n + 1
    h0, h1 = hip_at(leg, t0), hip_at(leg, t1)
    r0 = (n * D + SPOT[leg] - h0[0], SURF - n * RISE - 9 + dent(leg, t0, n) - h0[1])
    r1 = ((n + 1) * D + SPOT[leg] - h1[0], SURF - (n + 1) * RISE - 9 + dent(leg, t1, n + 1) - h1[1])
    tk = TUCK['front' if leg.startswith('front') else 'hind']
    s = (t - t0) / (t1 - t0)
    s = s * s * (3 - 2 * s)
    v = 1 - s
    rel = tuple(v * v * r0[j] + 2 * v * s * tk[j] + s * s * r1[j] for j in range(2))
    h = hip_at(leg, t)
    return (h[0] + rel[0], h[1] + rel[1]), None


def reach(h, a, front):
    """Angles (from straight down, + forward) for a two-bone leg from hip h to ankle a."""
    L1, L2 = dragon_r5.LEGS['thigh'], dragon_r5.LEGS['shin']
    dx, dy = a[0] - h[0], a[1] - h[1]
    d = min(max(math.hypot(dx, dy), abs(L1 - L2) + 1), L1 + L2 - 0.3)
    th = math.atan2(dx, dy)
    al = math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))
    a1 = th + (al if front else -al)        # front knees forward, back knees back, as in the stills
    kx, ky = h[0] + math.sin(a1) * L1, h[1] + math.cos(a1) * L1
    a2 = math.atan2(a[0] - kx, a[1] - ky)
    end = (kx + math.sin(a2) * L2, ky + math.cos(a2) * L2)
    return math.degrees(a1), math.degrees(a2), math.hypot(end[0] - a[0], end[1] - a[1])


_legs_for = dragon_r5.legs_for


def legs_for(B, pose):
    return pose['ik'] if 'ik' in pose else _legs_for(B, pose)


dragon_r5.legs_for = legs_for


# --- the face: a jaw that opens, a forked tongue that flicks, a blink ---------------------
_head = dragon_r5.head


def _rot(x, y, a, cx, cy):
    r = math.radians(a)
    return cx + (x - cx) * math.cos(r) - (y - cy) * math.sin(r), cy + (x - cx) * math.sin(r) + (y - cy) * math.cos(r)


def head(p, pearl=False, sleep=False, mouth=None):
    """Round 7's head, with the mouth and eyes moving: mouth is a dict from face()."""
    if not isinstance(mouth, dict):
        return _head(p, pearl, sleep, mouth)
    from dragon_r5 import antler, lock, path
    from common import eye
    j, ext, flick, blink, lk = mouth['jaw'], mouth['tongue'], mouth['flick'], mouth['blink'], mouth['look']
    o = antler(8, -26, p['horn_dk'], 1.0)
    for x, y, dx, dy, h, w in ((-4, -26, -0.5, -1, 40, 17), (-10, -16, -1, -0.6, 46, 19),
                               (-12, -2, -1, -0.15, 48, 19), (-10, 12, -1, 0.35, 42, 17),
                               (-2, 22, -0.7, 0.8, 34, 15)):
        o += lock(x, y, dx, dy, h, w, p['mane_dk'], 2.6)
    o += line('M58 6 C46 26 28 30 14 36 C2 42 -2 56 10 62 C18 66 22 56 14 54', OL, 2.4)
    o += path('M-4 -10 L-26 -30 Q-22 -16 -18 -6 Z', p['fin'], 2.4)
    o += line('M-6 -10 L-20 -24', p['coat_dk'], 1.6, 0.8)
    for x, y, dx, dy, h in ((-6, -18, -1, -0.8, 30), (-8, -4, -1, -0.2, 32), (-6, 10, -1, 0.4, 28)):
        o += lock(x, y, dx, dy, h, 14, p['mane'], 2.4)
    for x, y, dx, h in ((26, 20, -0.25, 22), (34, 22, -0.05, 20), (42, 21, 0.15, 16), (18, 18, -0.6, 18)):
        bx, by = _rot(x, y, j * 0.8, 24, 12)                                     # the beard rides the jaw
        o += lock(bx, by, dx, 1, h, 10, p['mane'], 2.2, 0.3)
    # inside the mouth, opening with the jaw
    lo1, lo2 = _rot(66, 17, j, 24, 12), _rot(30, 16, j, 24, 12)
    o += path(f'M24 8 L70 9 L{lo1[0]:.1f} {lo1[1]:.1f} L{lo2[0]:.1f} {lo2[1]:.1f} Z', '#8E3B46', 2.4)
    t1, t2, t3 = _rot(40, 15, j * 0.7, 24, 12), _rot(52, 10, j * 0.7, 24, 12), _rot(62, 14, j * 0.7, 24, 12)
    o += path(f'M{t1[0]:.1f} {t1[1]:.1f} Q{t2[0]:.1f} {t2[1]:.1f} {t3[0]:.1f} {t3[1]:.1f} L{t3[0] - 4:.1f} {t3[1] + 3:.1f} L{t1[0] + 2:.1f} {t1[1] + 2:.1f} Z',
              '#E8828E', 0)
    o += (f'<g transform="rotate({j:.1f} 24 12)">'
          + path('M24 10 C40 13 56 14 66 14 C68 20 62 24 56 24 C42 24 30 22 22 17 Z', p['coat'], 3.2)
          + ell(44, 20, 15, 3.4, p['belly'], 0)
          + path('M60 14 l2.5 -5 l2.5 5 Z', '#FFFFFF', 1.4) + '</g>')
    o += path('M-14 8 C-20 -10 -6 -30 12 -30 C26 -30 32 -22 36 -16 C46 -15 60 -16 68 -15 '
              'C78 -14 82 -6 80 1 C78 8 72 9 66 9 L28 10 C20 18 -4 22 -14 8 Z', p['coat'], 3.6)
    o += path('M30 6 C44 5 58 5 68 5 C66 9 62 9.5 58 9.5 L32 10.5 Z', p['belly'], 0)
    o += path('M40 9.5 l2.4 4 l2.4 -4 Z M48 9.5 l2.4 4 l2.4 -4 Z M56 9.5 l2.4 4 l2.4 -4 Z', '#FFFFFF', 1.3)
    o += path('M64 9 l3 7 l3 -7 Z', '#FFFFFF', 1.6)
    if ext > 0.12:                                                                 # the forked tongue, darting
        a = j * 0.55 + flick
        o += (f'<g transform="translate(60 14) rotate({a:.1f}) scale({1.35 * ext:.2f} 1.15) translate(-58 -15)">'
              + path('M58 13 C68 13 78 15 86 19 L94 16 L90 22 L95 27 L86 24 C76 22 66 19 58 17 Z', '#E8828E', 2.2)
              + line('M64 15 C72 16 80 18 87 21', '#C9606E', 1.4, 0.8) + '</g>')
    o += ell(72, -8, 10.5, 9, p['coat'], 3.4)
    o += swirl(69, -9, 3.4, OL, 2.0) + swirl(77, -6, 2.4, OL, 1.6, 0.7)
    o += swirl(6, 4, 6.5, p['belly'], 2.6)
    o += line('M38 -10 L42 -12 M48 -12 L52 -13 M56 -12 L60 -13', p['coat_dk'], 1.8, 0.7)
    o += ell(34, 0, 7.5, 4.5, '#F27C8E', 0, 'opacity="0.8"')
    if blink > 0.6:                                                                # shut
        o += line('M10 -12 Q20 -4 30 -12', OL, 3.2)
    else:
        o += eye(20, -11, 9, 11, lk)
        if blink > 0.2:                                                            # half shut
            o += path('M9.5 -11 C10 -26 30 -26 30.5 -11 Z', p['coat'], 0)
            o += line('M9.5 -11 Q20 -7 30.5 -11', OL, 2.8)
        o += line('M10 -22 Q16 -25 26 -23', OL, 2.2)
    lift = 3 * (-lk / 2.5)                                                         # brows lift when it looks up
    o += lock(14, -24 - lift, -1, -0.45, 22, 11, p['brow'], 2.2, 0.35)
    o += lock(24, -24 - lift, -1, -0.7, 16, 9, p['brow'], 2.0, 0.3)
    o += antler(4, -28, p['horn'], 1.08)
    o += line('M70 6 C90 12 92 32 76 40 C62 48 64 64 80 68 C90 70 92 60 84 58', OL, 2.6)
    return o


dragon_r5.head = head


# --- a cloud that squashes ----------------------------------------------------------------
QUEUE = []
LOBES = [(-30, 4, 11), (-14, -4, 15), (6, -9, 17), (24, -2, 13), (38, 5, 9), (2, 6, 20)]


def _cloud(cx, cy, k, op, p):
    spec = QUEUE.pop(0)
    g, presses, sc, spread = spec['g'], spec['presses'], spec['scale'], spec['spread']
    k = k * sc
    base = 14

    def at(lx, ly):
        """A point of the cloud (its own units) on the page, squashed and dented."""
        h = min(1.0, max(0.0, (base - ly) / 34.0))
        x = lx * k * (1 + 0.06 * g) * (1 + 0.5 * spread)
        y = (base + (ly - base) * (1 - 0.16 * g)) * k - 10 * spread * k
        for fx, dd in presses:
            u = (x - fx) / 13.0
            y += dd * (1 - 1.25 * u * u) * math.exp(-u * u) * h
            x += dd * 0.35 * u * math.exp(-u * u) * h
        return cx + x, cy + y

    def blob(lx, ly, rx, ry):
        pts = [at(lx + rx * math.cos(2 * math.pi * j / 36), ly + ry * math.sin(2 * math.pi * j / 36)) for j in range(36)]
        return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z'

    def curve(x0, x1, yb, ym):
        pts = []
        for j in range(17):
            u = j / 16
            pts.append(at((1 - u) ** 2 * x0 + 2 * u * (1 - u) * ((x0 + x1) / 2 - 2) + u * u * x1,
                          (1 - u) ** 2 * yb + 2 * u * (1 - u) * ym + u * u * yb))
        return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)

    shade = p['cloud_ln']
    o = line(curve(-52, 48, 12, 20), OL, 5.4 * k)
    o += line(curve(-52, 48, 12, 20), '#FFFFFF', 2.2 * k)
    for x, y, r in LOBES:
        o += f'<path d="{blob(x, y, r * 1.15, r * 0.9)}" fill="#FFFFFF" stroke="{OL}" stroke-width="3.2" stroke-linejoin="round"/>'
    for x, y, r in LOBES:
        o += f'<path d="{blob(x, y, r * 1.15 - 1.8 / k, r * 0.9 - 1.8 / k)}" fill="#FFFFFF"/>'
    for x, y, r in ((-14, -4, 15), (6, -9, 17), (24, -2, 13)):
        sx, sy = at(x, y)
        o += swirl(sx, sy, r * k * 0.45, shade, 2.2)
    o += line(curve(-34, 36, 10, 16), shade, 2.0)
    return f'<g opacity="{op:.2f}">{o}</g>'


dragon_r5.cloud = _cloud


# --- a frame --------------------------------------------------------------------------------
def frame_pose(f):
    t = f / PER_HOP
    keys, B, last = body_at(t)
    x0, y0, kk = last
    ik, worst = [], 0.0
    down = {}
    for leg, (u, side) in LEGS.items():
        h = hip(B, last, leg)
        a, n = foot(leg, t)
        a1, a2, miss = reach(h, a, leg.startswith('front'))
        if n is not None:
            worst = max(worst, miss)
            down.setdefault(n, []).append((a[0], dent(leg, t, n)))
        ik.append(((NECK + u) / LEN, a1, a2, side, 1, HIPF[side]))
    clouds = []
    for n in range(math.floor(t) - 3, math.floor(t) + 4):
        lf = life(t, n)
        if lf is None:
            continue
        sc, op, spread = lf
        cx = n * D + 1
        clouds.append(('cloud', cx, CLOUD_Y - n * RISE, CK, round(op, 2), -9))
        QUEUE.append(dict(g=squash(t, n), scale=sc, spread=spread,
                          presses=[((fx - cx) * kk, dd * kk) for fx, dd in down.get(n, [])]))
    pose = dict(keys=keys, chest=NECK / LEN + 0.02, tilt=0.35, nod=nod(t), ik=ik, items=clouds, mouth=face(t),
                camera=(CAM, D * t - 10, -30 - RISE * t))
    return pose, worst


def bends(pose):
    pts = dragon_r5.spine(pose['keys'])
    out = []
    for i in range(1, len(pts) - 1):
        a = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
        b = math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0])
        out.append(abs((math.degrees(b - a) + 180) % 360 - 180))
    return out, dragon_r5.spine.last[2]


def build(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for old in os.listdir(out_dir):
        if old.startswith(('fly-', MODE + '-')) or old == '_fly.gif':
            os.remove(os.path.join(out_dir, old))
    print(f'cloud gap {D:.0f}, hop {HOP:.0f}')
    for leg, (d, u) in TIMES.items():
        print(f'  {leg}: down {d:+.2f} to {u:+.2f} of a hop')
    QUEUE.clear()
    poses, svgs, worst, worst_foot = [], [], 0.0, 0.0
    for f in range(FRAMES):
        ps, miss = frame_pose(f)
        b, k = bends(ps)
        worst = max(worst, max(b))
        worst_foot = max(worst_foot, miss)
        if max(b) > MAX_BEND:
            raise SystemExit(f'frame {f}: bone {b.index(max(b)) + 1} bends {max(b):.0f} degrees')
        if abs(k - 1) > 0.01:
            raise SystemExit(f'frame {f}: the body is stretched by {k:.3f}')
        if miss > 1.0:
            raise SystemExit(f'frame {f}: a planted foot is {miss:.1f} px off its cloud')
        svgs.append(dragon(OPTIONS['A'], ps))
    assert not QUEUE
    print(f'{FRAMES} frames, sharpest bend {worst:.0f} degrees, planted feet within {worst_foot:.2f} px')
    pairs = [write(out_dir, f'{MODE}-{f:02d}', s) for f, s in enumerate(svgs)]
    render(pairs, 1.0)
    from PIL import Image
    ims = [Image.open(b).convert('RGBA') for _, b in pairs]
    bg = Image.new('RGBA', ims[0].size, (243, 230, 214, 255))
    gif = [Image.alpha_composite(bg, im).convert('P', palette=Image.ADAPTIVE) for im in ims]
    gif[0].save(out_dir + f'/_{MODE}.gif', save_all=True, append_images=gif[1:], duration=55, loop=0, disposal=2)


if __name__ == '__main__':
    build(HERE + '/out/dragon-motion')
