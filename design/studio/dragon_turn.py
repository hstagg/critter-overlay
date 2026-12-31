"""Dragon movement, study 6: turning round on the spot.

The developer's rule (2026-12-21): never cut between poses. Walking along the
bottom of the screen the dragon has to turn round when it reaches an edge,
and until now it flipped to face the other way in one frame. This clip is the
turn: it starts on the walk's frame 18 heading right (dragon_motion.py, the
frame the land and climb joins start from) and ends on that same frame
mirrored about the walk's feet point (TURN_XC), which is exactly what the
game shows next: the walk sprite flipped, walking left.

How it turns. The walk's pose is taken into 3D as it stands (flat, side on)
and every bone of it is swung round the upright axis, half a turn, the head's
bones first and the tail's last, as a train goes round a U in its track: each
bone is turned as far as the track has turned where that bone is, and the
track runs on to the right, round a U towards the camera and back to the
left. A bone keeps its own length and (mostly) its own rise and fall, so the
walk's waves go round with it and the body is never stretched. The head swings
out towards the camera and round to the left, the body follows it round, and
the tail comes round last, sweeping in from behind. Where the body sits is
half the train's place on its track and half the place that best fits every
point turning round the feet point on its own (pure train, it ran off to the
right before coming back; pure turntable, the head overshot to the left): so
it turns about on the spot. Meanwhile the U settles back onto the walk's line,
to where the mirrored walk is.

It is drawn with dragon_spiral.py's machinery: the near run of the U bigger
than the far one, the far run in shade, the belly showing as the body comes
round towards us, the back plates crowding together where the body heads
towards or away from us, and the head narrowing as it turns through facing us.

On top of the turn: the head lifts first and looks up, the dragon rises off
its clouds and lets its waves out a little, the camera looks up at it while it
is in the air (seen side on, the U's two runs would lie over each other; from
below it opens into a loop), the legs paddle, each swinging round with the
body where it hangs, and it looks down at the new cloud as it settles. All of
these are nothing at both ends.

The clouds. Walk frame 18 has two: the one behind, already puffing away, and
the one ahead. Mirrored, they are not where they were, so: the one behind
finishes puffing away; the one ahead slides under the turning dragon to
where the mirrored one behind is, fading and puffing to its state, its lobes
billowing round into their mirror image (the game's flipped sprite has the
clouds mirrored too); and a new cloud pops up ahead on the left, mirrored, as
the head comes round to it.

Checks: no bone bends more than 30 degrees (in 3D), the body's length never
changes by 1%, and the first and last frames are the walk's and the mirrored
walk's (spine, legs, clouds, face).

    python design/studio/dragon_turn.py   ->  design/studio/out/dragon-motion/_turn.gif
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]                  # dragon_motion's mode: the walk's
import dragon_spiral as S                # the 3D machinery (and the walk, through it)
import dragon_motion as M
import dragon_clips as C
import dragon_r5
from common import HERE, OL, line
from dragon_r5 import OPTIONS, dragon, render, write, Body, swirl

TURN_N = 40                              # study frames (exported at about half, 12 fps)
TURN_XC = M.D * (C.F_LAND / M.PER_HOP) - 10   # the walk's feet point at frame 18: the mirror line
XC = TURN_XC
F_WALK = C.F_LAND                        # 18: front feet reaching for the cloud ahead
LEN, NECK = M.LEN, M.NECK
T0, T1 = 0.05, 0.93                      # the head starts round at T0, the tail is round by T1
BEND = 280.0                             # the U's length along the floor: about 90 across
FLAT = 0.25                              # how much of the walk's rise and fall it lets out while turning
SPOT = 0.5                               # how much it turns on the spot rather than along the track
DRIFT = (0.2, 1.0)                       # when the U settles back onto the walk's line
LIFT = 16.0                              # how far it rises off its clouds as it turns
HEAD_UP = 10.0                           # how far the neck lifts first (degrees, at the head)
TILT = math.radians(-38)                 # the camera looks up this much while it is in the air
DIST = 600.0                             # perspective
YC = 36.0                                # the height the camera turns about (the body's middle)
RZ = 60.0                                # depth for drawing order and shade
FOG = 0.3
smooth, unit, cross, dot = S.smooth, S.unit, S.cross, S.dot
window = C.window


def bump(T, a=0.0, b=1.0):
    """0 at a and b, 1 in the middle, still at both ends."""
    if not a < T < b:
        return 0.0
    return math.sin(math.pi * (T - a) / (b - a)) ** 2


# --- the two ends -----------------------------------------------------------------------------
def _walk():
    q = len(M.QUEUE)
    pose = M.frame_pose(F_WALK)[0]
    specs = [dict(s) for s in M.QUEUE[q:]]
    del M.QUEUE[q:]
    return pose, specs


WALK, WALK_Q = _walk()
_P2, _, _, _, _ = S.as_pts(WALK)                 # the walk's spine, in its keys' space (page: y down)
K_WALK = dragon_r5.spine.last[2]                 # the walk's own scale, so frame 0 draws exactly as it does
N = len(_P2) - 1
P0 = [(x, -y, 0.0) for x, y, _ in _P2]           # in 3D: x right, y up, z towards the camera
V0 = [tuple(b[j] - a[j] for j in range(3)) for a, b in zip(P0, P0[1:])]   # bones, head to tail
KN = round(N * NECK / LEN)                       # the neck's bones
KC = min(N, round(N * (NECK + 30) / LEN))        # the chest: where the body's height is held


def mirrored(pose):
    """A walk pose turned to head left, mirrored about the feet point: what the game shows next."""
    out = S.shift_pose(S.turned(pose), 2 * XC, 0)
    out['pts_k'] = K_WALK
    return out


END = mirrored(WALK)


# --- the body in 3D -----------------------------------------------------------------------------
# A track across the floor: straight on to the right from where the head is,
# round a U towards the camera, and back to the left. The body runs along it
# like a train (each bone turned as far round as the track is where it is), the
# head first; meanwhile the whole U settles back onto the walk's line and across
# to the mirrored walk's place.
SIG = [0.0]                                      # each point's distance from the head along the floor, walking
for _v in V0:
    SIG.append(SIG[-1] + abs(_v[0]))
Q_END = SIG[-1] + BEND                           # how far the head goes along the track


def trap(u, r=0.3):
    """0 to 1, speeding up over the first r, steady, slowing over the last r."""
    u = min(1.0, max(0.0, u))
    v = 1 / (1 - r)                              # the steady speed
    if u < r:
        return v * u * u / (2 * r)
    if u > 1 - r:
        return 1 - v * (1 - u) ** 2 / (2 * r)
    return v * (u - r / 2)


def q_at(T):
    return Q_END * trap((T - T0) / (T1 - T0), 0.22)


def turned_by(sig):
    """How far round the track has turned at sig along it (0 heading right, pi heading left)."""
    return math.pi * smooth(sig / BEND)


def sig_at(k):
    i = min(N - 1, int(k))
    return SIG[i] + (SIG[i + 1] - SIG[i]) * (k - i)


def phi(k, T):
    """How far round point k (a fraction: between points) has turned at T."""
    return turned_by(q_at(T) - sig_at(k))


_TRACK = [(0.0, 0.0)]                            # where the head is on the floor, every unit along the track
for _j in range(int(Q_END) + 2):
    _a = turned_by(_j + 0.5)
    _TRACK.append((_TRACK[-1][0] + math.cos(_a), _TRACK[-1][1] + math.sin(_a)))


def track(q):
    i = min(len(_TRACK) - 2, int(q))
    f = q - i
    return tuple(a + (b - a) * f for a, b in zip(_TRACK[i], _TRACK[i + 1]))


_TE = track(Q_END)
DRIFT_END = (2 * XC - P0[0][0] - P0[0][0] - _TE[0], -_TE[1])   # so the head ends where the mirrored head is


def lift(T):
    return HEAD_UP * window(T, 0.0, 0.62, 0.2)


def air(T):
    return window(T, 0.06, 0.94, 0.2)


def chain(T):
    """N + 1 points in 3D, head first: each bone of the walk's spine turned round the
    upright axis as far as the track has turned where it is, its rise and fall let out
    a little and the neck lifted; the head on the track, the body's height held at the
    chest."""
    up, fl = lift(T), FLAT * air(T)
    vs = []
    for k, v in enumerate(V0):
        l = math.hypot(v[0], v[1])
        dev = math.atan2(v[1], -v[0]) * (1 - fl)                       # its rise or fall from heading straight back
        dev -= math.radians(up * max(0.0, 1 - (k + 0.5) / KN))         # the neck rears up, most at the head
        x, y = -l * math.cos(dev), l * math.sin(dev)
        f = phi(k + 0.5, T)
        vs.append((x * math.cos(f), y, x * math.sin(f)))
    rel = [(0.0, 0.0, 0.0)]
    for v in vs:
        rel.append(tuple(rel[-1][j] + v[j] for j in range(3)))
    hx, hz = track(q_at(T))
    d = smooth((T - DRIFT[0]) / (DRIFT[1] - DRIFT[0]))
    ax, az = P0[0][0] + hx + DRIFT_END[0] * d, hz + DRIFT_END[1] * d
    if SPOT:                                     # pulled towards every point turning round the feet point on its own
        tx = tz = 0.0
        for k, (p, r) in enumerate(zip(P0, rel)):
            f = phi(k, T)
            tx += XC + (p[0] - XC) * math.cos(f) - r[0]
            tz += (p[0] - XC) * math.sin(f) - r[2]
        ax += (tx / (N + 1) - ax) * SPOT
        az += (tz / (N + 1) - az) * SPOT
    ay = P0[KC][1] + LIFT * bump(T, 0.06, 0.97) - rel[KC][1]
    return [(ax + r[0], ay + r[1], az + r[2]) for r in rel]


def tilt(T):
    return TILT * bump(T, 0.04, 0.98)


def project(p, tau):
    """(x, y on the page in the walk's keys' space, depth towards the camera, size for the distance)."""
    x, y, z = p[0] - XC, p[1] - YC, p[2]
    yv = y * math.cos(tau) - z * math.sin(tau)
    d = y * math.sin(tau) + z * math.cos(tau)
    k = DIST / (DIST - d)
    return XC + x * k, -(YC + yv * k), d, k


def body_at(T):
    p3 = chain(T)
    tau = tilt(T)
    cam_up = (0.0, math.cos(tau), -math.sin(tau))
    pr = [project(p, tau) for p in p3]
    rolls, fs = [], []
    for i in range(N + 1):
        a, b = max(0, i - 1), min(N, i + 1)
        Tn = unit(tuple(x - y for x, y in zip(p3[a], p3[b])))              # towards the head
        U = unit(tuple(y - Tn[1] * x for x, y in zip(Tn, (0, 1, 0))))      # the back: up, square to the body
        V = cross(Tn, U)                                                    # the flank seen at the start
        tx, ty = pr[b][0] - pr[a][0], pr[b][1] - pr[a][1]
        m = math.hypot(tx, ty) or 1.0
        nb = (-ty / m, tx / m)
        N2 = tuple(nb[0] * x - nb[1] * y for x, y in zip((1, 0, 0), cam_up))
        rolls.append(math.atan2(-dot(V, N2), dot(U, N2)))
        if i == 0:                                                      # how side on the head is to the camera
            side_on = abs(dot(V, (0.0, math.sin(tau), math.cos(tau))))
        seg3 = math.dist(p3[a], p3[b]) * (pr[a][3] + pr[b][3]) / 2
        fs.append(max(0.3, min(1.0, m / (seg3 or 1.0))))
    pts = [(x, y, d / RZ) for x, y, d, _ in pr]
    dragon_r5.CHEST = NECK / LEN + 0.02
    B = Body(dragon_r5.placed(pts, K_WALK), [q[3] for q in pr])
    return dict(p3=p3, pr=pr, pts=pts, B=B, last=dragon_r5.spine.last, rolls=rolls, fs=fs, side_on=side_on)


# --- legs: each swings round with the body where it hangs, and paddles in the air --------------
PADDLE = {'front far': (18, 0.0), 'front near': (22, 1.4), 'hind far': (-16, 0.7), 'hind near': (-20, 2.1)}


def legs(T, b):
    B, rolls = b['B'], b['rolls']
    air = window(T, 0.1, 0.86, 0.12)
    out = []
    for (leg, (u, side)), L in zip(M.LEGS.items(), WALK['ik']):
        s = L[0]
        i = min(N, round(s * N))
        f = phi(s * N, T)
        reach, ph = PADDLE[leg]
        pad = 14 * math.sin(2 * math.pi * 2.2 * T + ph)
        own1 = L[1] + air * (reach + pad)                              # in the dragon's own side view
        own2 = L[2] + air * (reach * 1.6 + 1.3 * pad)
        a1 = math.degrees(math.atan2(math.sin(math.radians(own1)) * math.cos(f), math.cos(math.radians(own1))))
        a2 = math.degrees(math.atan2(math.sin(math.radians(own2)) * math.cos(f), math.cos(math.radians(own2))))
        dk = max(-1.0, min(1.0, 2.5 * math.cos(f)))
        out.append((s, a1, a2, side, dk, L[5] * math.cos(rolls[i]), B.k_at(s)))
    return out


# --- the clouds -------------------------------------------------------------------------------
# A cloud spec may carry 'mirror' (0..1): the cloud is drawn with its lobes moved
# round towards their mirror image (1: the walk's cloud as the flipped sprite draws it).
_LOBES_M = sorted((-x, y, r) for x, y, r in M.LOBES)
_LOBES = [(lb, _LOBES_M[sorted(M.LOBES).index(lb)]) for lb in M.LOBES]   # each lobe, and the mirror's lobe it moves to
_SWIRLS = ((-14, -4, 15), (6, -9, 17), (24, -2, 13))
_SWIRLS_M = tuple(sorted((-x, y, r) for x, y, r in _SWIRLS))
_plain_cloud = dragon_r5.cloud


def _cloud(cx, cy, k, op, p):
    if not M.QUEUE or 'mirror' not in M.QUEUE[0]:
        return _plain_cloud(cx, cy, k, op, p)
    spec = M.QUEUE.pop(0)
    mm = spec['mirror']
    g, presses, sc, spread = spec['g'], spec['presses'], spec['scale'], spec['spread']
    k = k * sc
    base = 14

    def mix(a, b):
        return tuple(x + (y - x) * mm for x, y in zip(a, b))

    def at(lx, ly):                      # as dragon_motion's cloud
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

    def curve(x0, x1, yb, ym, c):
        pts = []
        for j in range(17):
            u = j / 16
            pts.append(at((1 - u) ** 2 * x0 + 2 * u * (1 - u) * ((x0 + x1) / 2 + c) + u * u * x1,
                          (1 - u) ** 2 * yb + 2 * u * (1 - u) * ym + u * u * yb))
        return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)

    lobes = [mix(a, b) for a, b in _LOBES]
    shade = p['cloud_ln']
    bx0, bx1 = mix((-52, 48), (-48, 52))
    o = line(curve(bx0, bx1, 12, 20, -2 + 4 * mm), OL, 5.4 * k)
    o += line(curve(bx0, bx1, 12, 20, -2 + 4 * mm), '#FFFFFF', 2.2 * k)
    for x, y, r in lobes:
        o += f'<path d="{blob(x, y, r * 1.15, r * 0.9)}" fill="#FFFFFF" stroke="{OL}" stroke-width="3.2" stroke-linejoin="round"/>'
    for x, y, r in lobes:
        o += f'<path d="{blob(x, y, r * 1.15 - 1.8 / k, r * 0.9 - 1.8 / k)}" fill="#FFFFFF"/>'
    for (x, y, r), q in zip(sorted(_SWIRLS), _SWIRLS_M):   # each swirl's curl turns over by fading into its mirror
        x, y, r = mix((x, y, r), q)
        sx, sy = at(x, y)
        if mm < 0.99:
            o += swirl(sx, sy, r * k * 0.45, shade, 2.2, round(1 - mm, 2))
        if mm > 0.01:
            o += (f'<g transform="translate({sx:.1f} {sy:.1f}) scale(-1 1) translate({-sx:.1f} {-sy:.1f})">'
                  + swirl(sx, sy, r * k * 0.45, shade, 2.2, round(mm, 2)) + '</g>')
    ix0, ix1 = mix((-34, 36), (-36, 34))
    o += line(curve(ix0, ix1, 10, 16, -2 + 4 * mm), shade, 2.0)
    return f'<g opacity="{op:.2f}">{o}</g>'


dragon_r5.cloud = _cloud


def clouds(T, f):
    """(items, specs) at frame f: the cloud behind puffs away, the one ahead slides
    to where the mirrored one behind is, and the new one ahead pops up."""
    behind, ahead = WALK['items']
    qb, qa = WALK_Q
    end_b = min(END['items'], key=lambda it: -it[1])         # the mirrored cloud behind (on the right)
    end_a = min(END['items'], key=lambda it: it[1])          # and ahead (on the left)
    items, specs = [], []
    b = qb['spread'] + f / (M.PER_HOP * 0.22)                 # the walk's own puffing, carried on
    if b < 1:
        items.append(behind[:4] + (round((1 - b) ** 1.5, 2), behind[5]))
        specs.append(dict(qb, scale=1 + 0.25 * b, spread=b, presses=[]))
    g = smooth((T - 0.3) / 0.62)
    items.append(('cloud', ahead[1] + (end_b[1] - ahead[1]) * g, ahead[2], ahead[3],
                  round(ahead[4] + (end_b[4] - ahead[4]) * g, 2), ahead[5]))
    specs.append(dict(g=qa['g'] + (qb['g'] - qa['g']) * g, scale=qa['scale'] + (qb['scale'] - qa['scale']) * g,
                      spread=qa['spread'] + (qb['spread'] - qa['spread']) * g, presses=[], mirror=g))
    a = (f - BORN) / 4.0                                       # the new one pops up, as the walk's do
    if a > 0:
        c1, c3 = 1.70158, 2.70158
        sc = max(0.05, 1 + c3 * (min(a, 1) - 1) ** 3 + c1 * (min(a, 1) - 1) ** 2)
        items.append(end_a[:4] + (round(min(1.0, a * 2.5) * end_a[4], 2), end_a[5]))
        specs.append(dict(qa, scale=sc, mirror=1.0))
    return items, specs


BORN = round(0.52 * (TURN_N - 1))                              # when the new cloud ahead pops up


# --- a frame --------------------------------------------------------------------------------
def face(T):
    f0 = WALK['mouth']
    up = window(T, 0.04, 0.5, 0.14)
    down = window(T, 0.66, 0.97, 0.1)
    blink = max(0.0, 1 - abs(T - 0.45) * (TURN_N - 1) / 1.5)
    return dict(f0, jaw=f0['jaw'] + 7 * window(T, 0.12, 0.8, 0.15), blink=max(f0['blink'], blink),
                look=f0['look'] - 2.0 * up + 1.6 * down)


def turn_pose(f):
    """The pose at study frame f (0..TURN_N - 1), and 0.0 (no planted feet to check), as dragon_clips' clips."""
    T = f / (TURN_N - 1)
    b = body_at(T)
    B = b['B']
    items, specs = clouds(T, f)
    M.QUEUE.extend(specs)
    fog = [FOG * smooth((-z - 0.15) / 0.85) for _, _, z in b['pts']]
    nod = WALK['nod'] - 0.45 * lift(T) - 10 * window(T, 0.1, 0.55, 0.15) + 8 * window(T, 0.66, 0.97, 0.1)
    pose = dict(pts=b['pts'], pts_k=K_WALK, z_scale=RZ, keys=[(x, y) for x, y, _ in b['pts']], wk=[q[3] for q in b['pr']],
                fs=b['fs'], fog=fog, roll=b['rolls'], chest=WALK['chest'], tilt=WALK['tilt'], nod=nod,
                head_k=max(0.9, min(1.1, b['pr'][0][3])),
                head_sx=0.55 + 0.45 * smooth(b['side_on'] / 0.8),           # narrower as it turns through facing us
                ik=legs(T, b), items=items, mouth=face(T), camera=WALK['camera'],
                head_yaw=math.degrees(phi(0, T)))                               # round with its neck, through facing us
    return pose, 0.0


# --- checks ---------------------------------------------------------------------------------------
def _drawn(pose):
    """The spine as dragon() places it (page units, the head at 0)."""
    pts = S.as_pts(pose)[0] if not pose.get('pts') else pose['pts']
    x0, y0 = pts[0][0], pts[0][1]
    k = pose.get('pts_k', K_WALK)
    return [((x - x0) * k + x0, (y - y0) * k + y0) for x, y, *_ in pts]


def mismatch(a, b):
    """(spine, legs, clouds, face): the largest difference between two poses."""
    pa, pb = _drawn(a), _drawn(b)
    sp = max(math.dist(p, q) for p, q in zip(pa, pb))
    lg = 0.0
    for la, lb in zip(a['ik'], b['ik']):
        la, lb = tuple(la) + (1.0,) * (7 - len(la)), tuple(lb) + (1.0,) * (7 - len(lb))
        lg = max(lg, max(abs(x - y) for x, y in zip(la, lb)))
    ia = [it for it in a['items'] if it[4] > 0.02]
    ib = [it for it in b['items'] if it[4] > 0.02]
    cl = 1e9 if len(ia) != len(ib) else max([0.0] + [abs(x - y) for p, q in zip(ia, ib) for x, y in zip(p[1:], q[1:])])
    fa, fb = a['mouth'], b['mouth']
    fc = max(abs(fa.get(k, 0.0) - fb.get(k, 0.0)) for k in set(fa) | set(fb))
    return sp, lg, cl, fc


def check():
    """Every frame's 3D bends and length, and the two ends against the walk; returns the poses."""
    length0 = sum(math.dist(a, b) for a, b in zip(P0, P0[1:]))
    worst, worst_len, poses = 0.0, 0.0, []
    for f in range(TURN_N):
        q = len(M.QUEUE)
        ps, _ = turn_pose(f)
        del M.QUEUE[q:]
        p3 = chain(f / (TURN_N - 1))
        bend = S.bends3(p3)
        worst = max(worst, max(bend))
        if max(bend) > M.MAX_BEND:
            raise SystemExit(f'turn frame {f}: bone {bend.index(max(bend)) + 1} bends {max(bend):.1f} degrees')
        dl = abs(sum(math.dist(a, b) for a, b in zip(p3, p3[1:])) / length0 - 1)
        worst_len = max(worst_len, dl)
        if dl > 0.01:
            raise SystemExit(f'turn frame {f}: the body is stretched by {dl:.3f}')
        poses.append(ps)
    a = mismatch(poses[0], WALK)
    b = mismatch(poses[-1], END)
    print(f'turn: {TURN_N} frames, sharpest bend {worst:.1f} degrees (3D), length within {100 * worst_len:.4f}%')
    print('  start against walk 18:   spine {:.4f}, legs {:.2e}, clouds {:.2e}, face {:.2e}'.format(*a))
    print('  end against it mirrored: spine {:.4f}, legs {:.2e}, clouds {:.2e}, face {:.2e}'.format(*b))
    for name, m in (('start', a), ('end', b)):
        if m[0] > 0.5 or max(m[1:]) > 1e-6:
            raise SystemExit(f'turn: the {name} does not match the walk')
    return poses


# --- build ----------------------------------------------------------------------------------------
GAME = 0.6                                                 # about the game's size: the dragon 150 to 200 px long


def build(out_dir, frames=None):
    from PIL import Image, ImageDraw
    os.makedirs(out_dir, exist_ok=True)
    dragon_r5.W, dragon_r5.H = 520, 320                    # the walk's canvas
    check()
    frames = frames if frames is not None else list(range(TURN_N))
    M.QUEUE.clear()
    svgs = []
    for f in frames:
        ps, _ = turn_pose(f)
        svgs.append(dragon(OPTIONS['A'], ps))
    assert not M.QUEUE
    M.QUEUE.extend(dict(q) for q in WALK_Q)
    walk_svg = dragon(OPTIONS['A'], dict(WALK))             # the walk's own frame 18, and mirrored, to compare the ends
    M.QUEUE.clear()
    pairs = [write(out_dir, f'turn-{f:02d}', s) for f, s in zip(frames, svgs)]
    pairs.append(write(out_dir, 'turn-walk18', walk_svg))
    render(pairs, 1.0)
    bg = Image.new('RGBA', (dragon_r5.W, dragon_r5.H), (243, 230, 214, 255))
    ims = [Image.alpha_composite(bg, Image.open(p).convert('RGBA')) for _, p in pairs[:-1]]
    walk = Image.alpha_composite(bg, Image.open(pairs[-1][1]).convert('RGBA'))
    flip = walk.transpose(Image.FLIP_LEFT_RIGHT)            # the game's flipped sprite, about the canvas middle = TURN_XC
    if len(frames) == TURN_N:
        gif = [im.convert('P', palette=Image.ADAPTIVE) for im in [walk] * 6 + ims + [flip] * 8]
        gif[0].save(out_dir + '/_turn.gif', save_all=True, append_images=gif[1:], duration=45, loop=0, disposal=2)
    pick = [frames.index(f) for f in frames if f in set(round(j * (TURN_N - 1) / 11) for j in range(12))] or list(range(len(frames)))
    tiles = [(f'walk 18', walk)] + [(f'frame {frames[i]}', ims[i]) for i in pick] + [('walk 18 flipped', flip)]
    cols = 3
    sw, sh = dragon_r5.W * 3 // 4 + 8, dragon_r5.H * 3 // 4 + 22
    rows = math.ceil(len(tiles) / cols)
    crop = (40, 20, dragon_r5.W - 40, dragon_r5.H - 20)
    gw, gh = round((crop[2] - crop[0]) * GAME), round((crop[3] - crop[1]) * GAME)
    small = [im for _, im in tiles[1:-1]]                    # along the bottom, at about the game's size
    per = max(1, cols * sw // gw)
    sheet = Image.new('RGBA', (cols * sw, rows * sh + math.ceil(len(small) / per) * gh + 8), (243, 230, 214, 255))
    d = ImageDraw.Draw(sheet)
    for j, (name, im) in enumerate(tiles):
        x, y = (j % cols) * sw, (j // cols) * sh
        sheet.alpha_composite(im.resize((dragon_r5.W * 3 // 4, dragon_r5.H * 3 // 4), Image.LANCZOS), (x + 4, y + 18))
        d.text((x + 6, y + 4), name, fill=(90, 70, 60, 255))
    for j, im in enumerate(small):
        sheet.alpha_composite(im.crop(crop).resize((gw, gh), Image.LANCZOS), ((j % per) * gw, rows * sh + 4 + (j // per) * gh))
    path = os.environ.get('TURN_SHEET') or out_dir + '/_turn-sheet.png'
    sheet.convert('RGB').save(path)
    print(f'sheet: {path}')
    return ims


if __name__ == '__main__':
    if _ARGS and _ARGS[0] == 'check':
        check()
    elif _ARGS:
        build(HERE + '/out/dragon-motion', [int(a) for a in _ARGS])
    else:
        build(HERE + '/out/dragon-motion')
