"""Dragon movement, study 4: the things it does by itself while it rests.

The developer (2026-12-21): build all the things it does, and come up with a
few. Fire is in dragon_clips.py; these are the rest. Each act starts on the
rest pose's first frame and ends exactly on it (the coil round its cloud,
dragon_clips.sit_pose), so the game can go rest -> act -> rest with no cut
(2026-12-21: never cut between poses). The body breathes once over each act,
as in fire, so it ends where it began.

- smokerings: it settles, draws a breath, puckers and puffs three smoke rings
  one after another. They drift up, widen and fade; the last one comes out a
  little lopsided. Its head follows them up, and it blinks, pleased.
- stretch: a big stretch and yawn. It dips first (the coil tightens), then
  reaches its neck long and up, front paws pushing out, eyes squeezed and
  jaw wide; a tiny puff of smoke ends the yawn, a little head shake, and it
  settles.
- tailchase: the hanging end of its tail curls up and wiggles at it. It
  swings its head round and down after it; the tip flicks away twice, and on
  the third try it nips it (eyes squeezed, a little star). It lets go, looks
  away a bit sheepishly, and settles. The tail end leaves the rest pose's
  hang and comes back to it smoothly.
- sneeze: two sniffs, then "ah... ah..." (head back and up, jaw half open,
  eyes closing), then the sneeze: the head snaps forward and down with a
  burst of sparks, a small puff of flame and smoke from the nose. A startled
  blink with its brows up, a small shake, and it settles.
- pearl: its treasure, a glowing pearl, appears in front of its chest. It
  nudges it with its nose; the pearl floats up and bobs; it watches it, and
  catches it on its snout as it comes down, balancing it there until it
  fades, and it settles.

Every frame keeps the clips' checks: no bone bends more than 30 degrees, the
body is never stretched. The first and last frames are checked against the
rest pose's first frame.

    python design/studio/dragon_acts.py [smokerings|stretch|tailchase|sneeze|pearl ...]
        ->  design/studio/out/dragon-motion/act-<name>-NN.png, _act-<name>.gif
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_args = sys.argv[1:]
sys.argv = sys.argv[:1]
import dragon_clips as C               # the rest pose and its helpers (imports dragon_motion: the face, the cloud)
import dragon_motion as M
import dragon_r5
from common import HERE, OL
from dragon_r5 import OPTIONS, dragon, render, write, Body, f1, ell, line, path

LEN, NECK, BODY = C.LEN, C.NECK, C.BODY
SMOKE = dragon_r5.SMOKE
FLAME = dragon_r5.FLAME
smooth, window, keyed = C.smooth, C.window, C.keyed
REST_CAM = (0.78, 0, -30)


def ease_out(v):
    v = min(1.0, max(0.0, v))
    return 1 - (1 - v) ** 2


def pulse(T, at, width):
    """A quick bump, 0 -> 1 -> 0, centred on at."""
    return max(0.0, 1 - abs(T - at) / width) ** 2 * (3 - 2 * max(0.0, 1 - abs(T - at) / width))


# --- the rest body, with a few knobs the acts turn --------------------------------------------
def coil_path(tau, length, ck=(1.0, 1.0), tip=C.TIP, tail_end=90.0, wig=None, front=0.0, slide=0.0, swing=0.0,
              step=1.0, every=6.0):
    """dragon_clips.coil_path, with: ck scales the oval round the cloud (the coil
    tightens or loosens), tip is how much of the tail leaves the coil, tail_end is
    the heading the tail ends on (90: straight down, as at rest), wig(v) adds to
    the heading along the tail's end (v 0..1), front (0..1) brings the tail's end
    in front of the cloud, slide moves the chest along the coil (degrees round
    the oval: less is forward, down the cloud's front; more is back over its
    top) so the whole body slides round the cloud with it, and swing turns the
    hanging tail's end (degrees at its tip, more towards the tip: + swings it
    back, away from the way it faces). With the defaults it is the rest's."""
    a, b = C.COIL[0] * ck[0], C.COIL[1] * ck[1]
    br = math.sin(2 * math.pi * tau)

    def at(ph):
        r = 1 + (4.0 * math.sin(math.radians(3 * ph) - 2 * math.pi * tau) + 1.2 * br) / b
        return a * r * math.cos(math.radians(ph)), -b * r * math.sin(math.radians(ph))

    def z(ph):
        return -24 * smooth((ph - 165) / 55) + 30 * smooth((ph - 262) / 45)
    out, ph, s, nxt = [], C.PHI0 + slide, 0.0, every
    x, y = at(ph)
    out.append((x, y, z(ph)))
    turn = length - tip
    h0 = None
    while s < length - 1e-9:
        if s < turn:
            ph += 0.05
            nx, ny = at(ph)
        else:
            if h0 is None:
                h0 = math.degrees(math.atan2(y - out[-2][1], x - out[-2][0]))
            sway = 4 * math.sin(2 * math.pi * tau) * smooth((s - turn) / tip)
            v = (s - turn) / tip
            hd = h0 + (tail_end - h0) * (0.5 * v + 0.5 * smooth(v)) + sway + (wig(v) if wig else 0.0) + swing * v ** 1.4
            hd = math.radians(hd)
            nx, ny = x + 0.5 * math.cos(hd), y + 0.5 * math.sin(hd)
        d = math.hypot(nx - x, ny - y)
        if s + d > length:
            k = (length - s) / d
            nx, ny, d = x + (nx - x) * k, y + (ny - y) * k, length - s
        x, y, s = nx, ny, s + d
        if s >= nxt - 1e-9 or s >= length - 1e-9:
            zz = z(ph)
            if front and s > turn:
                f = front * smooth((s - turn) / 24)
                zz = zz * (1 - f) + 12 * f
            out.append((x, y, zz))
            nxt += every
    return out


def act(T, neck, face, nod, extra=None, ck=(1.0, 1.0), tip=C.TIP, tail_end=90.0, wig=None, front=0.0, paws=0.0,
        slide=0.0, swing=0.0, queue=True):
    """dragon_clips.act_pose with the knobs above; paws pushes the front feet
    out from the cloud (0 at rest, 1 a full stretch)."""
    body = coil_path(T, BODY, ck, tip, tail_end, wig, front, slide, swing)
    keys = [(x, y, 0.0) for x, y in C.walk_out(body[0][:2], neck, NECK)[::-1][:-1]] + body
    B, last = C.build_body(keys)
    a, b = C.COIL[0] * ck[0], C.COIL[1] * ck[1]
    ik = []
    for leg, (u, side) in M.LEGS.items():
        front = leg.startswith('front')
        hx, hy = C.hip_world(B, last, leg)
        d = math.hypot(hx, hy * a / b) or 1.0
        reach = 13 if front else 15
        fx, fy = hx - hx / d * reach, hy - hy * a / b / d * reach
        if front and paws:                     # out ahead of it and a little up, claws spread
            fx, fy = fx + 22 * paws, fy - 15 * paws
        a1, a2, _ = M.reach((hx, hy), (fx, fy), front)
        ik.append(((NECK + u) / LEN, a1, a2, side, 1, C.HIPF[side]))
    br = math.sin(2 * math.pi * T)
    if queue:
        M.QUEUE.append(dict(g=0.08 + 0.04 * br, scale=1.0, spread=0.0, presses=[]))
    pose = dict(keys=keys, chest=NECK / LEN + 0.02, tilt=0.35, nod=nod, ik=ik,
                items=[('cloud', 0.0, 4 * C.CS, C.CS, 1.0, -9)], mouth=face, camera=REST_CAM)
    pose.update(extra or {})
    return pose


def neck(T, mid, end, shake=0.0):
    """dragon_clips.rest_neck, its bend from the chest spread over a longer
    stretch while the act is under way (so a neck raised high stays smooth),
    back to the rest's at both ends."""
    knee = 40 + 16 * window(T, 0.02, 0.98, 0.08)

    def h(s):
        wave = 7 * math.sin(4 * math.pi * T - s / 24) * (s / NECK)
        return -C.ramp(s, [(0, -4), (knee, mid), (NECK, end)]) + wave + shake * (s / NECK)
    return h


def lagged(fn, T, frames, n):
    """fn(T) a few frames late (follow-through: the body and tail answer the head's big moves after it)."""
    return fn(max(0.0, min(1.0, T - frames / n)))


def whip(T, at, n, amp, frames=3, cycles=1.5, decay=0.22):
    """A tail's answer to a jolt at `at`: it swings out `frames` late by amp, back
    past rest and settles, over about decay of the act. 0 before and well after."""
    u = T - at - frames / n
    if u <= 0:
        return 0.0
    g = smooth(u / 0.03) * max(0.0, 1 - u / decay) ** 2
    return amp * g * math.cos(2 * math.pi * cycles * u / decay - 0.3)


def head_tf(pose):
    """Where a point of the head's own drawing is, in the keys' space (as dragon() draws the head)."""
    dragon_r5.CHEST = pose.get('chest')
    B = Body(dragon_r5.spine(pose['keys']))
    x0, y0, kk = dragon_r5.spine.last
    t0 = B.t[0]
    flip = -t0[0] < 0
    ha = max(-45, min(45, math.degrees(math.atan2(-t0[1], abs(t0[0]))) * pose.get('tilt', 0.2))) + pose.get('nod', 6)
    a = math.radians(-ha if flip else ha)
    sx = -1.15 if flip else 1.15
    hx, hy = B.p[0]

    def to_keys(lx, ly):
        px, py = lx * sx, ly * 1.15
        return ((hx + px * math.cos(a) - py * math.sin(a)) / kk + x0,
                (hy + px * math.sin(a) + py * math.cos(a)) / kk + y0)
    return to_keys


def rest0():
    mid0, end0, face0, nod0 = C._rest0()
    return mid0, end0, dict(face0), nod0


# --- small drawings -------------------------------------------------------------------------
def ring(r, op, lop=0.0, ph=0.0, fade=0.0):
    """A smoke ring seen a little from below: a soft grey band with a faint warm rim;
    lop > 0 makes it lopsided. fade (0..1) as it goes: it thins, its outline goes
    first and it pales towards white, so it melts away rather than going dark and
    lumpy over a dark desktop (the critique, 2026-12-22)."""
    if op <= 0.02:
        return ''
    lop *= 1 - 0.7 * fade
    pts = []
    for i in range(49):
        a = 2 * math.pi * i / 48
        k = 1 + lop * (0.22 * math.sin(2 * a + ph) + 0.12 * math.sin(3 * a - 2 * ph))
        pts.append((r * k * math.cos(a), 0.48 * r * k * math.sin(a) - lop * 2.5 * math.cos(a)))
    d = 'M' + ' L'.join(f'{f1(x)} {f1(y)}' for x, y in pts) + ' Z'
    w = max(2.2, 0.52 * r * (1 - 0.65 * fade))
    col = SMOKE if fade <= 0 else '#%02X%02X%02X' % tuple(round(c + (255 - c) * 0.7 * fade) for c in (0xDD, 0xD5, 0xCE))
    seg = 2 * math.pi * r / 7                         # fading, it thins and breaks into wisps (a dimmer ring would only look darker)
    dash = f' stroke-dasharray="{seg * (1 - 0.65 * fade):.1f} {seg * 0.65 * fade:.1f}" stroke-linecap="round"' if fade > 0.02 else ''
    return (f'<g opacity="{op:.2f}">'
            f'<path d="{d}" fill="none" stroke="{OL}" stroke-width="{w + 3.0:.1f}" opacity="{0.32 * (1 - fade) ** 2:.2f}" stroke-linejoin="round"{dash}/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w:.1f}" stroke-linejoin="round"{dash}/>'
            f'<path d="M{f1(-0.75 * r)} {f1(-0.26 * r)} Q{f1(-0.2 * r)} {f1(-0.52 * r)} {f1(0.35 * r)} {f1(-0.45 * r)}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="{max(1.2, w * 0.3):.1f}" opacity="0.7" stroke-linecap="round"/></g>')


def pearl(r=9.0, op=1.0, glow=1.0):
    """The dragon's pearl: cream, a soft gold glow, a highlight and a curl."""
    if op <= 0.02:
        return ''
    return (f'<g opacity="{op:.2f}">'
            f'<circle r="{r * 2.3:.1f}" fill="#FFF3CF" opacity="{0.2 * glow:.2f}"/>'      # a pale, bright glow: gold
            f'<circle r="{r * 1.6:.1f}" fill="#FFF7E0" opacity="{0.4 * glow:.2f}"/>'      # at low opacity went brown on dark
            f'<circle r="{r:.1f}" fill="#FFF8E8" stroke="{OL}" stroke-width="2.6"/>'
            f'<path d="M{f1(-r * 0.55)} {f1(-r * 0.1)} A{f1(r * 0.6)} {f1(r * 0.6)} 0 0 1 {f1(r * 0.15)} {f1(-r * 0.62)}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="{r * 0.28:.1f}" stroke-linecap="round"/>'
            + dragon_r5.swirl(r * 0.1, r * 0.15, r * 0.36, '#E8C766', 1.6, 0.9) + '</g>')


def star(r, op, rot=0.0, fill='#FFF1A8'):
    """A four-point sparkle."""
    if op <= 0.02 or r <= 0.3:
        return ''
    q = r * 0.32
    d = f'M0 {f1(-r)} Q{f1(q)} {f1(-q)} {f1(r)} 0 Q{f1(q)} {f1(q)} 0 {f1(r)} Q{f1(-q)} {f1(q)} {f1(-r)} 0 Q{f1(-q)} {f1(-q)} 0 {f1(-r)} Z'
    return f'<g transform="rotate({rot:.1f})" opacity="{op:.2f}">' + path(d, fill, 1.6) + '</g>'


def spark(r, op, fill):
    if op <= 0.02:
        return ''
    return f'<circle r="{r:.1f}" fill="{fill}" stroke="{OL}" stroke-width="1.2" opacity="{op:.2f}"/>'


# --- 1. smoke rings -----------------------------------------------------------------------------
RINGS_N = 60
PUFFS = (0.30, 0.45, 0.60)              # when each ring leaves the mouth
RING_LIFE = 0.42


def _rings_core(T, queue=True):
    mid0, end0, face0, nod0 = rest0()
    follow = smooth((T - 0.34) / 0.3) * (1 - smooth((T - 0.82) / 0.16))     # its head follows the rings up
    breath_in = window(T, 0.1, 0.26, 0.06)
    mid = keyed(T, [(0, mid0), (0.1, mid0 - 6), (0.24, mid0 + 8), (1.0, mid0)]) + 10 * follow
    end = keyed(T, [(0, end0), (0.1, end0 - 4), (0.24, end0 + 6), (1.0, end0)]) + 32 * follow
    puff = sum(pulse(T, p + 0.01, 0.035) for p in PUFFS)
    pucker = window(T, 0.26, 0.66, 0.04)
    nod = keyed(T, [(0, nod0), (0.1, nod0 + 4), (0.24, nod0 - 4), (1.0, nod0)]) + 6 * puff - 18 * follow
    blink = max(0.55 * breath_in, pulse(T, 0.87, 0.045))                    # half shut breathing in; a pleased blink
    face = dict(face0, jaw=face0['jaw'] * (1 - pucker) + 5 * pucker + 4 * puff + 3 * breath_in, tongue=0.0,
                blink=blink, look=-2.2 * follow)
    # the body: it gathers itself as it breathes in, gives a little forward push
    # with each ring (the tail answering a few frames late), then leans back to
    # watch them rise
    slide = 6 * breath_in - 3 * puff + 5 * follow
    sq = -breath_in + 0.4 * puff + 0.6 * follow
    swing = sum(whip(T, p, RINGS_N, 12, 3, 1.0, 0.16) for p in PUFFS) - 6 * breath_in
    return act(T, neck(T, mid, end), face, nod, queue=queue, slide=slide, ck=(1 + 0.03 * sq, 1 + 0.05 * sq), swing=swing)


_MOUTHS = {}


def _mouth_at(T):
    if T not in _MOUTHS:
        _MOUTHS[T] = head_tf(_rings_core(T, queue=False))(64, 13)
    return _MOUTHS[T]


def rings_pose(f):
    T = f / RINGS_N
    pose = _rings_core(T)
    fx = []
    for i, t0 in enumerate(PUFFS):
        a = (T - t0) / RING_LIFE
        if not 0.0 < a < 1.0:
            continue
        mx, my = _mouth_at(t0)
        e = ease_out(a)
        x = mx + 18 + 52 * e + 5 * math.sin(2 * math.pi * a * 1.3 + i)
        y = my - 10 - 118 * e
        r = 11 + 37 * e
        op = smooth(a / 0.08) * (1 - smooth((a - 0.72) / 0.28))
        fx.append((x, y, 2.0, ring(r, op, lop=1.0 if i == 2 else 0.0, ph=2 * math.pi * a, fade=smooth((a - 0.35) / 0.55))))
    pose['fx'] = fx
    pose['camera'] = (0.66, 50, -80)
    return pose, 0.0


# --- 2. stretch and yawn --------------------------------------------------------------------
STRETCH_N = 60


def stretch_pose(f):
    """A real stretch (the critique, 2026-12-22: it was only a yawn): it gathers
    itself, then pours forward round its cloud, neck long and low, front paws
    reaching out, back arched up, tail drawn out straight behind, eyes squeezed;
    then it lifts its head into a big yawn, lets go (the tail swings back), a
    puff of smoke, a little shake, and settles."""
    T = f / STRETCH_N
    mid0, end0, face0, nod0 = rest0()
    gather = window(T, 0.03, 0.17, 0.07)
    reach = window(T, 0.17, 0.44, 0.09)
    yawn = window(T, 0.44, 0.62, 0.06)
    shake = 6 * math.sin(2 * math.pi * T * 10) * window(T, 0.64, 0.78, 0.04)
    mid = keyed(T, [(0, mid0), (0.12, mid0 - 12), (0.3, 14), (0.42, 12), (0.52, 80), (0.6, 80), (0.74, mid0 + 4), (1.0, mid0)])
    end = keyed(T, [(0, end0), (0.12, end0 - 12), (0.3, -4), (0.42, -6), (0.52, 70), (0.6, 68), (0.74, end0 + 2), (1.0, end0)])
    nod = keyed(T, [(0, nod0), (0.12, nod0 + 10), (0.3, 6), (0.42, 8), (0.52, -24), (0.6, -20), (0.74, nod0 - 2), (1.0, nod0)])
    face = dict(face0, jaw=face0['jaw'] * (1 - reach) + 34 * yawn + 2 * gather, tongue=0.0,
                blink=max(0.5 * gather, 1.0 * window(T, 0.2, 0.6, 0.05), pulse(T, 0.86, 0.04)),
                look=-1.2 * yawn)
    slide = 6 * gather - 11 * reach + 2 * yawn
    ck = (1 - 0.04 * gather - 0.04 * reach, 1 - 0.07 * gather + 0.13 * reach + 0.03 * yawn)    # the back arches up
    tip = C.TIP + 22 * reach
    tail_end = 90 + 42 * reach
    swing = whip(T, 0.44, STRETCH_N, -26, 3, 1.2, 0.3)                    # let go: the tail swings back under
    smoke = (window(T, 0.58, 0.72, 0.05) * 0.8, T * STRETCH_N / 9)
    pose = act(T, neck(T, mid, end, shake), face, nod + 0.4 * shake,
               dict(smoke=smoke, camera=(0.72, 10, -50)), ck=ck, paws=1.3 * reach, slide=slide, tip=tip,
               tail_end=tail_end, swing=swing)
    return pose, 0.0


# --- 3. tail chase -----------------------------------------------------------------------------
CHASE_N = 64
TRIES = (0.30, 0.47, 0.66)              # its three lunges; the last one catches it


def _chase_parts(T):
    """The tail's curl (how far up, 0 rest .. 1 curled up at its head), the flick away, the head's reach."""
    curl = smooth((T - 0.04) / 0.18) * (1 - smooth((T - 0.72) / 0.16))
    flick = pulse(T, TRIES[0] + 0.04, 0.06) + pulse(T, TRIES[1] + 0.04, 0.06)
    lunge = 0.7 * sum(pulse(T, t, 0.07) for t in TRIES[:2]) + window(T, TRIES[2] - 0.05, 0.72, 0.04)   # the misses fall short
    hunt = smooth((T - 0.14) / 0.12) * (1 - smooth((T - 0.74) / 0.12))
    return curl, flick, lunge, hunt


def chase_pose(f):
    T = f / CHASE_N
    mid0, end0, face0, nod0 = rest0()
    curl, flick, lunge, hunt = _chase_parts(T)
    tease = math.sin(2 * math.pi * T * 6)

    def wig(v):                         # the end wiggles at it, and flicks away from its mouth
        return v * v * (20 * tease * curl * (1 - flick) * (1 - nip) - 64 * flick)
    nip = window(T, 0.66, 0.73, 0.02)
    tip = C.TIP + 40 * curl             # more of the tail leaves the coil, curling up in front of the cloud
    tail_end = 90 + (10 - 90) * curl    # from hanging straight down to pointing its tuft back at the head
    # the head: watching it, then down the cloud's near side after it; its mouth meets the tuft
    p = min(1.0, 0.4 * hunt + 0.6 * lunge)
    sheep = window(T, 0.74, 0.9, 0.05)                 # looks away, a bit sheepish
    mid = mid0 + (-60 - mid0) * p + 8 * sheep
    end = end0 + (-88 - end0) * p + 14 * sheep
    nod = nod0 + (40 - nod0) * p - 10 * sheep
    face = dict(face0, jaw=face0['jaw'] + 20 * lunge * (1 - nip), tongue=0.0,
                blink=max(1.0 * nip, 0.5 * sheep, pulse(T, 0.92, 0.035)), look=1.5 * hunt - 2.2 * sheep)
    # the body: it winds round after its tail (the chest slides back over the
    # cloud), jolts with each lunge, and at the catch the whole coil snaps
    # tight and springs back, the caught tail jerking
    snapb = pulse(T, TRIES[2] + 0.015, 0.05)
    slide = 9 * hunt + 4 * lunge - 7 * snapb + 3 * sheep
    sq = -0.8 * snapb + 0.3 * lunge
    swing = whip(T, TRIES[2], CHASE_N, 22, 2, 1.5, 0.14) * (1 - curl * 0.5)
    pose = act(T, neck(T, mid, end), face, nod,
               dict(camera=(0.74, 10, -20)), tip=tip, tail_end=tail_end, wig=wig, front=curl,
               slide=slide, ck=(1 + 0.04 * sq, 1 + 0.06 * sq), swing=swing)
    if nip > 0.05:                                     # a little star where it nips
        mx, my = head_tf(pose)(62, 13)
        pose['fx'] = [(mx + 10, my - 12, 30, star(9 * nip, nip, 20 * T * CHASE_N))]
    return pose, 0.0


# --- 4. sneeze -------------------------------------------------------------------------------
SNEEZE_N = 52
ACHOO = 0.5


def _sneeze_core(T, queue=True):
    mid0, end0, face0, nod0 = rest0()
    sniff = pulse(T, 0.12, 0.04) + pulse(T, 0.2, 0.04)
    ah = smooth((T - 0.26) / 0.22) * (1 - smooth((T - ACHOO) / 0.04))             # rears back, slowly
    snap = smooth((T - ACHOO) / 0.04) * (1 - smooth((T - 0.6) / 0.2))             # forward and down, fast
    startle = window(T, 0.6, 0.8, 0.04)
    shake = 5 * math.sin(2 * math.pi * T * 11) * window(T, 0.66, 0.8, 0.03)
    mid = mid0 + 18 * ah - 30 * snap - 4 * sniff
    end = end0 + 40 * ah - 36 * snap
    nod = nod0 - 8 * sniff - 20 * ah + 22 * snap + 0.4 * shake
    face = dict(face0, jaw=face0['jaw'] + 14 * ah + 16 * pulse(T, ACHOO + 0.02, 0.05) - 1 * startle, tongue=0.0,
                blink=max(0.9 * ah, 0.3 * sniff, 1.0 * pulse(T, 0.7, 0.025)),
                look=-3.0 * startle)
    # the burst: a little flame grows out of the nose in two or three frames,
    # then lets go and breaks into puffs that rise and fade (dragon_r5.breath)
    front = smooth((T - ACHOO) / 0.05)
    gone = (T - ACHOO - 0.07) / 0.12
    fire = (0.34 if T >= ACHOO else 0.0, T * SNEEZE_N / 5, front, min(1.0, max(0.0, gone)))
    smoke = (0.9 * window(T, ACHOO + 0.08, 0.86, 0.06), T * SNEEZE_N / 9)
    # the whole body: it draws up and back on the "ah...", the sneeze jolts it
    # forward round the cloud, the coil jumps, and the tail whips a few frames later
    jolt = pulse(T, ACHOO + 0.02, 0.05)
    slide = 7 * ah - 11 * snap - 4 * jolt + 0.6 * shake
    sq = -ah + 0.5 * snap + 0.9 * jolt
    swing = whip(T, ACHOO, SNEEZE_N, 44, 3, 2.0, 0.3) - 8 * ah
    return act(T, neck(T, mid, end, shake), face, nod, dict(fire=fire, smoke=smoke, camera=(0.7, 70, -40)),
               queue=queue, slide=slide, ck=(1 + 0.03 * sq, 1 + 0.07 * sq), swing=swing)


SPARKS = [(-30, 1.0, '#FFF1A8'), (-14, 1.25, '#F6D776'), (0, 1.4, '#F59A3B'), (12, 1.15, '#FFF1A8'),
          (26, 0.95, '#F6D776'), (-22, 0.8, '#E8604C'), (6, 0.7, '#F59A3B'), (34, 0.75, '#FFF1A8')]


def sneeze_pose(f):
    T = f / SNEEZE_N
    pose = _sneeze_core(T)
    a = (T - ACHOO - 0.01) / 0.2
    if 0 < a < 1:
        tf = head_tf(_sneeze_core(ACHOO + 0.045, queue=False))
        nx, ny = tf(80, -6)                         # the nose, as it sneezes
        dx, dy = (lambda p, q: (q[0] - p[0], q[1] - p[1]))(tf(0, 0), tf(1, 0))
        m = math.hypot(dx, dy)
        dx, dy = dx / m, dy / m
        fx = []
        for i, (ang, spd, col) in enumerate(SPARKS):
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            ux, uy = dx * c - dy * s, dx * s + dy * c
            d = 84 * spd * ease_out(a)
            op = 1 - smooth((a - 0.4) / 0.6)
            if i % 2:
                fx.append((nx + ux * d, ny + uy * d + 18 * a * a, 3, star(12 * (1 - 0.5 * a), op, 40 * a + i * 30, col)))
            else:
                fx.append((nx + ux * d, ny + uy * d + 18 * a * a, 3, spark(5.5 * (1 - 0.4 * a), op, col)))
        pose['fx'] = fx
    return pose, 0.0


# --- 5. the pearl ------------------------------------------------------------------------------
PEARL_N = 64
NUDGE = 0.26                            # its nose touches the pearl
CATCH = 0.7                             # the pearl lands on its snout
SNOUT = (54, -31)                       # where the pearl sits on the snout, in the head's drawing
PEARL_R = 17.0
NOSE = (84, -4)                         # the tip of its nose, in the head's drawing


def _pearl_core(T, queue=True):
    mid0, end0, face0, nod0 = rest0()
    lean = window(T, 0.1, NUDGE + 0.03, 0.08)                    # down to the pearl
    watch = smooth((T - 0.3) / 0.14) * (1 - smooth((T - 0.56) / 0.12))     # looks up at it
    under = smooth((T - 0.56) / 0.12) * (1 - smooth((T - 0.86) / 0.12))     # gets under it, snout up, and balances it
    bal = math.sin(2 * math.pi * (T - CATCH) * 6) * window(T, CATCH, 0.86, 0.03)
    mid = mid0 - 34 * lean + 14 * watch + 6 * under
    end = end0 - 60 * lean + 34 * watch + 4 * under + 3 * bal
    nod = nod0 + 22 * lean - 14 * watch - 10 * under - 3 * bal
    face = dict(face0, jaw=face0['jaw'] * (1 - 0.5 * lean), tongue=0.0,
                blink=max(pulse(T, 0.4, 0.03), 0.4 * window(T, 0.88, 0.97, 0.03)),
                look=-2.4 * watch - 1.2 * under + 1.2 * lean)
    # the body leans in to nudge it, rises a little and draws back to watch it,
    # and balances under it, the tail swaying against the head's sway
    slide = -6 * lean + 5 * watch + 1.5 * under + 2.5 * bal
    sq = -0.3 * lean + 0.7 * watch + 0.3 * under
    swing = whip(T, NUDGE, PEARL_N, 12, 3, 1.0, 0.16) - 9 * bal + whip(T, CATCH, PEARL_N, 14, 2, 1.5, 0.14)
    return act(T, neck(T, mid, end), face, nod, dict(camera=(0.74, 20, -50)), queue=queue,
               slide=slide, ck=(1 + 0.02 * sq, 1 + 0.05 * sq), swing=swing)


_PEARL_AT = {}


def _snout_at(T, where=SNOUT):
    if (T, where) not in _PEARL_AT:
        _PEARL_AT[T, where] = head_tf(_pearl_core(T, queue=False))(*where)
    return _PEARL_AT[T, where]


def pearl_pose(f):
    T = f / PEARL_N
    pose = _pearl_core(T)
    n0, n1 = _snout_at(NUDGE, NOSE), _snout_at(NUDGE, (NOSE[0] + 10, NOSE[1]))
    fwd = ((n1[0] - n0[0]) / 10, (n1[1] - n0[1]) / 10)   # where it appears: just ahead of where its nose will touch it
    start = (n0[0] + fwd[0] * (PEARL_R + 3), n0[1] + fwd[1] * (PEARL_R + 3))
    top = (start[0] + 10, start[1] - 118)
    land = _snout_at(CATCH)
    shine = 0.6 + 0.4 * math.sin(2 * math.pi * T * 5)
    if T < CATCH:
        appear = smooth(T / 0.1)
        if T < NUDGE:
            x, y = start[0], start[1] + 3 * math.sin(2 * math.pi * T * 4)
        elif T < 0.5:                                  # nudged: floats up, slowing
            e = ease_out((T - NUDGE) / (0.5 - NUDGE))
            x, y = start[0] + (top[0] - start[0]) * e, start[1] + (top[1] - start[1]) * e
        else:                                          # bobs, then drifts down onto its snout
            e = smooth((T - 0.56) / (CATCH - 0.56))
            bob = 5 * math.sin(2 * math.pi * (T - 0.5) * 4) * (1 - e)
            x, y = top[0] + (land[0] - top[0]) * e, top[1] + bob + (land[1] - top[1]) * e
        pose['fx'] = [(x, y, 3, pearl(PEARL_R * (0.4 + 0.6 * appear), appear, shine))]
        if T < 0.12:
            pose['fx'].append((x + 15, y - 15, 4, star(8 * window(T, 0.0, 0.12, 0.05), 1.0, 30 * T * PEARL_N)))
        if abs(T - NUDGE) < 0.05:
            pose['fx'].append((x - fwd[0] * PEARL_R, y - fwd[1] * PEARL_R - 6, 4, star(7 * pulse(T, NUDGE, 0.05), 1.0, 15)))
    else:                                              # balanced on the snout, then fades as it settles
        fade = 1 - smooth((T - 0.86) / 0.1)
        if fade > 0.02:
            # in the head's drawing, which the head scales by 1.15: undo it so the pearl keeps its size
            pose['head_fx'] = (f'<g transform="translate({SNOUT[0]} {SNOUT[1]}) scale({1 / 1.15:.3f})">'
                               + pearl(PEARL_R, fade, shine) + '</g>')
            if T > 0.86:
                pose['fx'] = [(land[0] + 4, land[1] - 16, 4, star(6 * (1 - fade) * fade * 4, 1.0, 60 * T))]
    return pose, 0.0


ACTS = {'smokerings': (rings_pose, RINGS_N), 'stretch': (stretch_pose, STRETCH_N), 'tailchase': (chase_pose, CHASE_N),
        'sneeze': (sneeze_pose, SNEEZE_N), 'pearl': (pearl_pose, PEARL_N)}


# --- checks and building ------------------------------------------------------------------------
def joins(name):
    """How far the act's first and last frames are from the rest pose's first frame:
    (keys px, nod degrees, face) for frame 0 and for the frame after the last."""
    fn, n = ACTS[name]
    M.QUEUE.clear()
    rest, _ = C.sit_pose(0)
    out = []
    for f in (0, n):
        ps, _ = fn(f)
        dk = max(math.dist(a[:2], b[:2]) for a, b in zip(ps['keys'], rest['keys'])) if len(ps['keys']) == len(rest['keys']) else 999
        dn = abs(ps['nod'] - rest['nod'])
        df = max(abs(ps['mouth'][k] - rest['mouth'][k]) for k in ('jaw', 'tongue', 'blink', 'look'))
        out.append((dk, dn, df))
    M.QUEUE.clear()
    return out


def frames(name):
    fn, n = ACTS[name]
    M.QUEUE.clear()
    out, wb = [], 0.0
    for f in range(n):
        ps, _ = fn(f)
        b, k = M.bends(ps)
        wb = max(wb, max(b))
        if max(b) > M.MAX_BEND:
            raise SystemExit(f'{name} frame {f}: bone {b.index(max(b)) + 1} bends {max(b):.0f} degrees')
        if abs(k - 1) > 0.01:
            raise SystemExit(f'{name} frame {f}: the body is stretched by {k:.3f}')
        out.append(ps)
    j = joins(name)
    for (dk, dn, df), which in zip(j, ('first', 'last')):
        if dk > 1.0 or dn > 1.0 or df > 0.05:
            raise SystemExit(f'{name}: its {which} frame is off the rest pose by {dk:.1f} px, nod {dn:.1f}, face {df:.2f}')
    print(f'{name}: {n} frames, sharpest bend {wb:.0f} degrees, joins the rest within {max(x[0] for x in j):.2f} px')
    return out, wb


def build(out_dir, names, sheet_dir=None):
    os.makedirs(out_dir, exist_ok=True)
    from PIL import Image
    for name in names:
        for old in os.listdir(out_dir):
            if old.startswith(f'act-{name}-'):
                os.remove(os.path.join(out_dir, old))
        frames(name)
        fn, n = ACTS[name]
        M.QUEUE.clear()
        svgs = [dragon(OPTIONS['A'], fn(f)[0]) for f in range(n)]
        assert not M.QUEUE
        pairs = [write(out_dir, f'act-{name}-{f:02d}', s) for f, s in enumerate(svgs)]
        render(pairs, 1.0)
        ims = [Image.open(b).convert('RGBA') for _, b in pairs]
        bg = Image.new('RGBA', ims[0].size, (243, 230, 214, 255))
        gif = [Image.alpha_composite(bg, im).convert('P', palette=Image.ADAPTIVE) for im in ims]
        gif[0].save(out_dir + f'/_act-{name}.gif', save_all=True, append_images=gif[1:], duration=75, loop=0, disposal=2)
        if sheet_dir:
            step = max(1, n // 12)
            pick = list(range(0, n, step))[:12]
            w, h = ims[0].size
            sheet = Image.new('RGBA', (w * 4, h * 3), (243, 230, 214, 255))
            for k, f in enumerate(pick):
                sheet.alpha_composite(ims[f], ((k % 4) * w, (k // 4) * h))
            sheet.convert('RGB').save(os.path.join(sheet_dir, f'act-{name}.png'))


if __name__ == '__main__':
    build(HERE + '/out/dragon-motion', _args or list(ACTS),
          os.environ.get('ACT_SHEETS', r'C:\Users\harry\AppData\Local\Temp\claude\s\303274013202\scratchpad'))
