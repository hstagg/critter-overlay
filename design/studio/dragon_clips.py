"""Dragon movement, study 3: the clips it needs besides walking and climbing.

The developer (2026-12-20): do all the movements, then he watches it move
about live and gives notes. A frame critter in the game plays a clip for
what it is doing (godot/critters/kit/frames.gd): walk (dragon_motion.py),
climb (dragon_spiral.py), and these:

- sit: coiled round one cloud, over its top and behind it, the neck rising
  in front; it breathes, looks about, yawns and blinks once a loop (so no
  separate blink clip).
- nap: round 7's still 14, curled three times round on a cloud, breathing.
- held: picked up by the middle of the back, hanging both ways like a rope,
  swinging a little, legs paddling, tail swishing.
- thrown: flung through the air, the whole body wriggling, legs splayed.

Bodies here are drawn from how the spine turns along its length (a heading
for each point), which keeps every bend smooth; each frame is checked as in
the walk (no bone bends more than 30 degrees, the body is never stretched,
planted feet stay on their clouds).

    python design/studio/dragon_clips.py [sit|nap|held|thrown ...]  ->  design/studio/out/dragon-motion/
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_args = sys.argv[1:]
sys.argv = sys.argv[:1]
import dragon_motion as M               # the face, the cloud, the leg reach
import dragon_r5
import dragon_r6
import dragon_r7
from common import HERE
from dragon_r5 import OPTIONS, dragon, render, write, Body, off

LEN, NECK = M.LEN, M.NECK
BODY = LEN - NECK
HIPF = M.HIPF
CK = 1.2


def smooth(v):
    v = min(1.0, max(0.0, v))
    return v * v * (3 - 2 * v)


def ramp(s, marks):
    """A value along the body: marks are (s, value), eased between."""
    if s <= marks[0][0]:
        return marks[0][1]
    for (s0, v0), (s1, v1) in zip(marks, marks[1:]):
        if s <= s1:
            return v0 + (v1 - v0) * smooth((s - s0) / (s1 - s0))
    return marks[-1][1]


def walk_out(start, heading, length, step=1.0, every=6.0):
    """Points from start along heading(s) (degrees, screen: 0 right, 90 down) for length."""
    x, y = start
    out, s, nxt = [(x, y)], 0.0, every
    while s < length - 1e-9:
        d = min(step, length - s)
        a = math.radians(heading(s + d / 2))
        x += d * math.cos(a)
        y += d * math.sin(a)
        s += d
        if s >= nxt - 1e-9 or s >= length - 1e-9:
            out.append((x, y))
            nxt += every
    return out


def spine_keys(chest, neck_heading, body_heading, z=0.0):
    """Keys from the head to the tail tip: the neck walked out from the chest
    to the head, then the body from the chest to the tail; the tail's length
    is trimmed so the whole spine is LEN."""
    neck = walk_out(chest, neck_heading, NECK)[::-1][:-1]
    body = BODY
    for _ in range(3):
        keys = [(x, y, z) for x, y in neck] + [(x, y, z) for x, y in walk_out(chest, body_heading, body)]
        body += LEN - dragon_r6.plen(keys)
    return keys


def build_body(keys, chest=None):
    dragon_r5.CHEST = chest if chest is not None else NECK / LEN + 0.02
    B = Body(dragon_r5.spine(keys))
    return B, dragon_r5.spine.last


def hip_world(B, last, leg):
    u, side = M.LEGS[leg]
    q, _, nb, w, _, _ = B.at((NECK + u) / LEN)
    h = off(q, nb, w * HIPF[side])
    x0, y0, k = last
    return h[0] / k + x0, h[1] / k + y0


# --- sit: coiled round one cloud -------------------------------------------------------------
# The developer (2026-12-21): stood on two clouds with its back arched it
# looked like a dog about to pounce; lounging along the top was better, but
# it should hug the cloud: follow its curve, coil round it, with some depth.
# So the body runs over the cloud's top, down its far end, then behind it
# (the cloud covers it) along the bottom and out in front again, belly to the
# cloud. A slow wave runs round the coil; the neck rises from the front of the
# cloud and moves with the head: it breathes, looks about, yawns and blinks.
SIT_N = 64
CS = 2.2                                   # the cloud's size
COIL = (100.0, 58.0)                       # the oval the spine follows round the cloud (half width, half height)
TIP = 56.0                                 # the tail's last stretch, which curves down to hang straight
PHI0 = 78.0                                # where the chest sits on it (degrees, 90 the top)


def coil_path(tau, length, step=1.0, every=6.0):
    """Points (x, y, z) round the cloud from the chest, length long, the
    cloud's centre at (0, 0). z: in front of the cloud over the top, behind
    it along the bottom, coming forward again at the end."""
    a, b = COIL
    br = math.sin(2 * math.pi * tau)
    def at(ph):
        r = 1 + (4.0 * math.sin(math.radians(3 * ph) - 2 * math.pi * tau) + 1.2 * br) / b
        return a * r * math.cos(math.radians(ph)), -b * r * math.sin(math.radians(ph))
    def z(ph):
        return -24 * smooth((ph - 165) / 55) + 30 * smooth((ph - 262) / 45)
    out, ph, s, nxt = [], PHI0, 0.0, every
    x, y = at(ph)
    out.append((x, y, z(ph)))
    turn = length - TIP                    # the tail's end leaves the coil here and hangs
    h0 = None
    while s < length - 1e-9:
        if s < turn:
            ph += 0.05
            nx, ny = at(ph)
        else:
            if h0 is None:
                h0 = math.degrees(math.atan2(y - out[-2][1], x - out[-2][0]))
            sway = 4 * math.sin(2 * math.pi * tau) * smooth((s - turn) / TIP)
            v = (s - turn) / TIP
            hd = math.radians(h0 + (90 - h0) * (0.5 * v + 0.5 * smooth(v)) + sway)   # nearly an even curve
            nx, ny = x + 0.5 * math.cos(hd), y + 0.5 * math.sin(hd)
        d = math.hypot(nx - x, ny - y)
        if s + d > length:
            k = (length - s) / d
            nx, ny, d = x + (nx - x) * k, y + (ny - y) * k, length - s
        x, y, s = nx, ny, s + d
        if s >= nxt - 1e-9 or s >= length - 1e-9:
            out.append((x, y, z(ph)))
            nxt += every
    return out


def sit_look(tau):
    f = 2 * math.pi * tau
    return 11 * math.sin(f) + 6 * math.sin(2 * f + 1.1) + 3 * math.sin(3 * f + 2.3)


def sit_neck(tau):
    """From the chest to the head: on from the body's line, rising, then
    reaching forward; it looks about, and a wave runs up it so the head
    follows the neck."""
    look = sit_look(tau)

    def h(s):
        wave = 7 * math.sin(4 * math.pi * tau - s / 24) * (s / NECK)
        return -ramp(s, [(0, -4), (40, 58 + 0.5 * look), (NECK, 16 + look)]) + wave
    return h


def sit_face(tau):
    f = 2 * math.pi * tau
    blink = max(0.0, 1 - abs(tau - 0.62) * SIT_N / 1.5)
    ext = max(0.0, math.sin(2 * math.pi * (tau - 0.15) / 0.12)) if 0.15 < tau < 0.21 else 0.0
    yawn = max(0.0, math.sin(2 * math.pi * (tau - 0.8) / 0.3)) if 0.8 < tau < 0.95 else 0.0
    return dict(jaw=2 + 2 * math.sin(f) + 14 * ext + 22 * yawn, tongue=ext, flick=9 * math.sin(f * 24),
                blink=max(blink, 0.6 * yawn), look=-1.5 * max(0.0, math.sin(f)))


def sit_pose(f):
    tau = f / SIT_N
    br = math.sin(2 * math.pi * tau)
    body = coil_path(tau, BODY)
    cx0, cy0, _ = body[0]
    neck = walk_out((cx0, cy0), sit_neck(tau), NECK)[::-1][:-1]
    keys = [(x, y, 0.0) for x, y in neck] + body
    B, last = build_body(keys)
    ik, worst = [], 0.0
    for leg, (u, side) in M.LEGS.items():
        hx, hy = hip_world(B, last, leg)
        d = math.hypot(hx, hy * COIL[0] / COIL[1]) or 1.0
        reach = 13 if leg.startswith('front') else 15            # toward the cloud, gripping it
        fx, fy = hx - hx / d * reach, hy - hy * COIL[0] / COIL[1] / d * reach
        a1, a2, miss = M.reach((hx, hy), (fx, fy), leg.startswith('front'))
        worst = max(worst, miss)
        ik.append(((NECK + u) / LEN, a1, a2, side, 1, HIPF[side]))
    items = [('cloud', 0.0, 4 * CS, CS, 1.0, -9)]
    M.QUEUE.append(dict(g=0.08 + 0.04 * br, scale=1.0, spread=0.0, presses=[]))
    nod = 4 + 0.35 * sit_look(tau) + 3 * math.sin(4 * math.pi * tau - NECK / 24)
    pose = dict(keys=keys, chest=NECK / LEN + 0.02, tilt=0.35, nod=nod, ik=ik, items=items,
                mouth=sit_face(tau), camera=(0.78, 0, -30))
    return pose, worst


# --- nap: curled on a cloud -------------------------------------------------------------------
NAP_N = 32


def nap_pose(f):
    tau = f / NAP_N
    br = math.sin(2 * math.pi * tau)
    name, still = dragon_r7.NEW[14]
    keys = []
    for x, y, z in dragon_r7.pile():                        # mirrored: the head rests on the right, as the
        keys.append((12 - x, 64 + (y - 64) * (1 + 0.035 * br), z))   # rest pose's does (coil_pose blends between them)
    items = [('cloud', 6, 84 + 1.2 * br, 2.0, 1.0, -9)]
    M.QUEUE.append(dict(g=0.1 - 0.06 * br, scale=1.0, spread=0.0, presses=[]))
    pose = dict(still, keys=keys, items=items, nod=24 + 2 * br, camera=(0.78, 20, 40),
                roll=[math.pi] * 37)               # mirrored, rolled over so the back and fin show again
    return pose, 0.0


# --- coil: from the resting coil round the cloud into the nap's pile ------------------------
# The developer (2026-12-21): it jumped straight to the curled-up still; it
# should coil itself up. The body's bend at each point is blended from the
# rest pose's to the nap's, the tail first and the head last, so it winds
# round and settles with no point ever stretched; the eyes close as it goes.
# Played backwards, it wakes and unwinds.
COIL_N = 36
NPTS = 140


def _resample(keys, n=NPTS):
    """n + 1 points (x, y, z) evenly along the keys' polyline, and its length."""
    seg = [math.dist(a[:2], b[:2]) for a, b in zip(keys, keys[1:])]
    total = sum(seg)
    out, i, acc = [], 0, 0.0
    for k in range(n + 1):
        want = total * k / n
        while i < len(seg) - 1 and acc + seg[i] < want:
            acc += seg[i]
            i += 1
        v = 0.0 if seg[i] == 0 else min(1.0, (want - acc) / seg[i])
        a, b = keys[i], keys[i + 1]
        out.append(tuple(a[j] + (b[j] - a[j]) * v for j in range(3)))
    return out, total


def _headings(pts):
    hs, prev = [], None
    for a, b in zip(pts, pts[1:]):
        h = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        if prev is not None:
            h = prev + (h - prev + 180) % 360 - 180          # unwrapped: turning counts on
        hs.append(h)
        prev = h
    return hs


def coil_pose(f):
    T = f / (COIL_N - 1)
    q = len(M.QUEUE)
    sit, _ = sit_pose(0)
    nap, _ = nap_pose(0)
    del M.QUEUE[q:]                        # only this frame's own cloud is drawn
    nap_items = nap['items']
    dx, dy = sit['items'][0][1] - nap_items[0][1], sit['items'][0][2] - nap_items[0][2]
    A, la = _resample(sit['keys'])
    B, lb = _resample([(x + dx, y + dy, z) for x, y, z in nap['keys']])
    ha, hb = _headings(A), _headings(B)
    hb = [h + round((ha[0] - hb[0]) / 360) * 360 for h in hb]   # the same way round at the head
    seg = LEN / NPTS
    w = [smooth(min(1.0, max(0.0, 1.3 * T - 0.3 * (1 - k / NPTS)))) for k in range(NPTS + 1)]
    hs = [ha[k] + (hb[k] - ha[k]) * (w[k] + w[k + 1]) / 2 for k in range(NPTS)]
    zs = [A[k][2] + (B[k][2] - A[k][2]) * w[k] for k in range(NPTS + 1)]
    m = round(NPTS * (NECK + 150) / LEN)                   # the hips stay where the blend puts them
    g = smooth(T)
    pts = [None] * (NPTS + 1)
    pts[m] = (A[m][0] + (B[m][0] - A[m][0]) * g, A[m][1] + (B[m][1] - A[m][1]) * g)
    for k in range(m, NPTS):
        a = math.radians(hs[k])
        pts[k + 1] = (pts[k][0] + seg * math.cos(a), pts[k][1] + seg * math.sin(a))
    for k in range(m, 0, -1):
        a = math.radians(hs[k - 1])
        pts[k - 1] = (pts[k][0] - seg * math.cos(a), pts[k][1] - seg * math.sin(a))
    keys = [(pts[k][0], pts[k][1], zs[k]) for k in range(0, NPTS + 1, 2)]
    ck = sit['items'][0][3] + (nap_items[0][3] - sit['items'][0][3]) * g
    items = [('cloud', sit['items'][0][1], sit['items'][0][2] + 2 * g, ck, 1.0, -9)]
    M.QUEUE.append(dict(g=0.08, scale=1.0, spread=0.0, presses=[]))
    face = sit['mouth']
    shut = smooth(min(1.0, T * 1.3))
    pose = dict(keys=keys, chest=NECK / LEN + 0.02, tilt=0.35 * (1 - g), nod=sit['nod'] + (nap['nod'] - sit['nod']) * g,
                items=items, camera=sit['camera'], head_z=nap.get('head_z', 0) * g,
                roll=[math.pi * w[round(i * NPTS / 36)] for i in range(37)],   # rolling over as it winds
                mouth=dict(face, jaw=face['jaw'] * (1 - g), tongue=0.0, blink=shut))
    if T < 0.55:                           # legs: holding the cloud, then tucked under the coils
        B2, last = build_body(keys)
        ik = []
        for leg, (u, side) in M.LEGS.items():
            hx, hy = hip_world(B2, last, leg)
            d = math.hypot(hx, hy * COIL[0] / COIL[1]) or 1.0
            fx, fy = hx - hx / d * 13, hy - hy * COIL[0] / COIL[1] / d * 13
            a1, a2, _ = M.reach((hx, hy), (fx, fy), leg.startswith('front'))
            ik.append(((NECK + u) / LEN, a1, a2, side, 1, HIPF[side]))
        pose['ik'] = ik
    else:
        pose.update(legs=nap['legs'], tuck=True, leg_k=nap.get('leg_k', 1.0))
    if T > 0.97:
        pose.update(sleep=True, caps=nap.get('caps', False))
    return pose, 0.0


# --- held: hanging from the middle of the back ----------------------------------------------------
HELD_N = 24
GRAB = 150                                 # how far along the spine (from the head) it is held


def held_pose(f):
    tau = f / HELD_N
    sw = math.sin(2 * math.pi * tau)
    swing = 9 * sw                         # the whole thing swings a little, like a pendulum

    def h(s):                              # from the head to the tail
        a = ramp(s, [(0, -30), (64, -95), (GRAB - 60, -95), (GRAB + 60, 85), (LEN, 85)]) + swing
        if s > GRAB + 60:                  # the tail swishes, a wave running down it
            a += 22 * math.sin(2 * math.pi * tau * 2 - (s - GRAB - 60) / 30) * min(1, (s - GRAB - 60) / 60)
        if s < 64:
            a += 10 * math.sin(2 * math.pi * tau + 1)
        return a
    pts = walk_out((0, 0), h, LEN)
    gx, gy = pts[int(GRAB / 6)]
    keys = [(x - gx, y - gy, 0.0) for x, y in pts]
    B, last = build_body(keys)
    ik = []
    for j, (leg, (u, side)) in enumerate(M.LEGS.items()):
        ph = 2 * math.pi * tau * 2 + j * 1.6               # paddling
        if leg.startswith('front'):
            a1, a2 = -30 + 35 * math.sin(ph), 10 + 40 * math.sin(ph - 0.8)
        else:
            a1, a2 = 30 + 30 * math.sin(ph), -10 + 35 * math.sin(ph - 0.8)
        ik.append(((NECK + u) / LEN, a1, a2, side, 1, HIPF[side]))
    mouth = dict(jaw=10 + 4 * sw, tongue=0.0, flick=0.0, blink=0.0, look=-2.0)
    pose = dict(keys=keys, chest=NECK / LEN + 0.02, tilt=0.3, nod=-20 + 6 * sw, ik=ik, items=[], mouth=mouth,
                camera=(0.78, -10, 105))
    return pose, 0.0


# --- thrown: wriggling through the air ----------------------------------------------------------
THROWN_N = 16


def thrown_pose(f):
    tau = f / THROWN_N

    def h(s):                              # from the head to the tail: a wave running down the body
        return 180 + 34 * math.sin(2 * math.pi * (s / 210 - tau)) * min(1.0, 0.4 + s / 150)
    pts = walk_out((0, 0), h, LEN)
    keys = [(x, y, 0.0) for x, y in pts]
    B, last = build_body(keys)
    ik = []
    for j, (leg, (u, side)) in enumerate(M.LEGS.items()):
        ph = 2 * math.pi * tau + j * 1.3
        if leg.startswith('front'):
            a1, a2 = 70 + 15 * math.sin(ph), 100 + 20 * math.sin(ph - 0.6)   # reaching out in front
        else:
            a1, a2 = -70 + 15 * math.sin(ph), -100 + 20 * math.sin(ph - 0.6)  # kicking out behind
        ik.append(((NECK + u) / LEN, a1, a2, side, 1, HIPF[side]))
    mouth = dict(jaw=16, tongue=0.0, flick=0.0, blink=0.0, look=-1.0)
    pose = dict(keys=keys, chest=NECK / LEN + 0.02, tilt=0.35, nod=-6 * math.sin(2 * math.pi * tau), ik=ik,
                items=[], mouth=mouth, camera=(0.78, -200, -10))
    return pose, 0.0


CLIPS = {'sit': (sit_pose, SIT_N), 'nap': (nap_pose, NAP_N), 'coil': (coil_pose, COIL_N), 'held': (held_pose, HELD_N), 'thrown': (thrown_pose, THROWN_N)}


def frames(name):
    """Every frame's pose, checked."""
    fn, n = CLIPS[name]
    M.QUEUE.clear()
    out, wb = [], 0.0
    for f in range(n):
        ps, miss = fn(f)
        if name not in ('nap', 'coil'):      # the nap's coils face us end-on, so they look sharply bent; blends into it too
            b, k = M.bends(ps)
            wb = max(wb, max(b))
            if max(b) > M.MAX_BEND:
                raise SystemExit(f'{name} frame {f}: bone {b.index(max(b)) + 1} bends {max(b):.0f} degrees')
            if abs(k - 1) > 0.01:
                raise SystemExit(f'{name} frame {f}: the body is stretched by {k:.3f}')
        if miss > 1.0:
            raise SystemExit(f'{name} frame {f}: a planted foot is {miss:.1f} px off its cloud')
        out.append(ps)
    print(f'{name}: {n} frames, sharpest bend {wb:.0f} degrees')
    return out


def build(out_dir, names):
    os.makedirs(out_dir, exist_ok=True)
    from PIL import Image
    for name in names:
        for old in os.listdir(out_dir):
            if old.startswith(name + '-'):
                os.remove(os.path.join(out_dir, old))
        frames(name)                         # the checks first
        svgs = []
        fn, n = CLIPS[name]
        M.QUEUE.clear()                      # then again, the clouds' specs queued in drawing order
        for f in range(n):
            ps, _ = fn(f)
            svgs.append(dragon(OPTIONS['A'], ps))
        assert not M.QUEUE
        pairs = [write(out_dir, f'{name}-{f:02d}', s) for f, s in enumerate(svgs)]
        render(pairs, 1.0)
        ims = [Image.open(b).convert('RGBA') for _, b in pairs]
        bg = Image.new('RGBA', ims[0].size, (243, 230, 214, 255))
        gif = [Image.alpha_composite(bg, im).convert('P', palette=Image.ADAPTIVE) for im in ims]
        gif[0].save(out_dir + f'/_{name}.gif', save_all=True, append_images=gif[1:], duration=70, loop=0, disposal=2)


if __name__ == '__main__':
    build(HERE + '/out/dragon-motion', _args or list(CLIPS))
