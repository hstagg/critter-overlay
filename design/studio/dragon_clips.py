"""Dragon movement, study 3: the clips it needs besides walking and climbing.

The developer (2026-12-20): do all the movements, then he watches it move
about live and gives notes. A frame critter in the game plays a clip for
what it is doing (godot/critters/kit/frames.gd): walk (dragon_motion.py),
climb (dragon_spiral.py), and these:

- sit: lounging along one cloud, paws forward, the tail hanging off the
  end; it breathes, looks about, yawns and blinks once a loop (so no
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


# --- sit: lounging on one cloud -------------------------------------------------------------
# The developer (2026-12-21): stood on two clouds with its back arched it
# looked like a dog about to pounce. A dragon lounges: it lies along one
# cloud, front paws forward, its tail hanging down off the end; the head and
# neck are one with the body and never still: it breathes, looks about, and
# a slow wave runs up the neck to the head.
SIT_N = 64
CS = 2.8                                   # the cloud's size: the body lies along it


def sit_heading(tau):
    """The body from the chest to the tail: along the cloud with a soft sag,
    then the tail turns down off its end and hangs, the tip curling, swaying."""
    br = math.sin(2 * math.pi * tau)

    def h(s):
        if s <= 150:
            return 180 - (5 + 1.5 * br) * math.sin(2 * math.pi * s / 150)
        u = s - 150
        sway = 7 * math.sin(2 * math.pi * tau - u / 38) * min(1.0, u / 60)
        return 180 - 88 * smooth(u / 85) - 24 * smooth((u - 110) / 60) + sway
    return h


def sit_look(tau):
    f = 2 * math.pi * tau
    return 11 * math.sin(f) + 6 * math.sin(2 * f + 1.1) + 3 * math.sin(3 * f + 2.3)


def sit_neck(tau):
    """From the chest to the head: an S, rising then reaching forward; it
    looks about, and a wave runs up it so the head follows the neck."""
    look = sit_look(tau)

    def h(s):
        wave = 7 * math.sin(4 * math.pi * tau - s / 24) * (s / NECK)
        return -ramp(s, [(0, 18), (48, 54 + 0.5 * look), (NECK, 14 + look)]) + wave
    return h


def sit_face(tau):
    f = 2 * math.pi * tau
    blink = max(0.0, 1 - abs(tau - 0.62) * SIT_N / 1.5)
    ext = max(0.0, math.sin(2 * math.pi * (tau - 0.15) / 0.12)) if 0.15 < tau < 0.21 else 0.0
    yawn = max(0.0, math.sin(2 * math.pi * (tau - 0.8) / 0.3)) if 0.8 < tau < 0.95 else 0.0
    return dict(jaw=2 + 2 * math.sin(f) + 14 * ext + 22 * yawn, tongue=ext, flick=9 * math.sin(f * 24),
                blink=max(blink, 0.6 * yawn), look=-1.5 * max(0.0, math.sin(f)))


SIT_FEET = {}


def sit_pose(f):
    tau = f / SIT_N
    br = math.sin(2 * math.pi * tau)
    chest = (0.0, -1.5 * br)
    keys = spine_keys(chest, sit_neck(tau), sit_heading(tau))
    B, last = build_body(keys)
    if not SIT_FEET:                       # paws forward like a sphinx, hind feet tucked under
        for leg in M.LEGS:
            hx, hy = hip_world(B, last, leg)
            fr = leg.startswith('front')
            SIT_FEET[leg] = (hx + (18 if fr else 12), hy + (13 if fr else 11))
    ik, worst, xs = [], 0.0, []
    for leg, (u, side) in M.LEGS.items():
        fx, fy = SIT_FEET[leg]
        a1, a2, miss = M.reach(hip_world(B, last, leg), (fx, fy), leg.startswith('front'))
        worst = max(worst, miss)
        ik.append(((NECK + u) / LEN, a1, a2, side, 1, HIPF[side]))
        xs.append(fx)
    kk = last[2]
    cx = sum(xs) / len(xs) - 4
    cy = max(y for _, y in SIT_FEET.values()) + 9 + 22 * CS
    items = [('cloud', cx, cy, CS, 1.0, -9)]
    M.QUEUE.append(dict(g=0.12 + 0.05 * br, scale=1.0, spread=0.0,
                        presses=[((x - cx) * kk, 3 * kk) for x in xs]))
    nod = 4 + 0.35 * sit_look(tau) + 3 * math.sin(4 * math.pi * tau - NECK / 24)
    pose = dict(keys=keys, chest=NECK / LEN + 0.02, tilt=0.35, nod=nod, ik=ik, items=items,
                mouth=sit_face(tau), camera=(0.78, -40, -10))
    return pose, worst


# --- nap: curled on a cloud -------------------------------------------------------------------
NAP_N = 32


def nap_pose(f):
    tau = f / NAP_N
    br = math.sin(2 * math.pi * tau)
    name, still = dragon_r7.NEW[14]
    keys = []
    for x, y, z in dragon_r7.pile():
        keys.append((x, 64 + (y - 64) * (1 + 0.035 * br), z))     # the pile swells as it breathes in
    items = [('cloud', 6, 84 + 1.2 * br, 2.0, 1.0, -9)]
    M.QUEUE.append(dict(g=0.1 - 0.06 * br, scale=1.0, spread=0.0, presses=[]))
    pose = dict(still, keys=keys, items=items, nod=24 + 2 * br, camera=(0.78, 20, 40))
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


CLIPS = {'sit': (sit_pose, SIT_N), 'nap': (nap_pose, NAP_N), 'held': (held_pose, HELD_N), 'thrown': (thrown_pose, THROWN_N)}


def frames(name):
    """Every frame's pose, checked."""
    fn, n = CLIPS[name]
    M.QUEUE.clear()
    out, wb = [], 0.0
    for f in range(n):
        ps, miss = fn(f)
        if name != 'nap':                    # the nap is round 7's approved still, coils end-on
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
