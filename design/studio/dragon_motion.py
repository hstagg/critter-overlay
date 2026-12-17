"""Dragon movement, study 1: flying along between clouds.

The developer approved the still shapes in round 7 (2026-12-17) and asked
for the movement next, with one rule: the tail and body change shape
smoothly in every frame, no kinks.

How it moves: the body follows its head. The head rides a river-like path,
two waves added together, and every part of the body passes through the
same places the head did, so the S shapes stay put in the sky while the
dragon pours through them (the way the approved river and meander shapes
look). The head and chest are held proud as in round 6, the legs paddle in a
bound (front pair, then back pair), and clouds come up under the front feet
and fade out behind the tail.

Every frame is checked: no bone may bend more than MAX_BEND degrees from the
one before it. The run stops with the frame and bone if one does.

    python design/studio/dragon_motion.py   ->  design/studio/out/dragon-motion/
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE
import dragon_r5
import dragon_r6                       # round 6's body, legs and frame
from dragon_r5 import OPTIONS, dragon, render, write
from dragon_r6 import proud, plen

MAX_BEND = 30.0
FRAMES = 16                            # one cycle: the head travels one wavelength
WAVE = 290.0                           # the body wave's length
SWING = 62.0                           # how far the heading wanders, at the tail
TILT = -6.0                            # the body slopes gently down to the tail
GAP = 190.0                            # between clouds
CAM = 0.74                             # the camera's scale


def body_keys(t, length, step=7.0):
    """The body behind the chest, neck end first, as a wave running down it.
    The heading wanders by up to SWING degrees, most at the tail, least at the
    chest, so the chest stays steady for the raised neck; built from headings,
    so every step is the same length and the bend between bones is bounded."""
    keys, x, y = [(0.0, 0.0)], 0.0, 0.0
    n = int(length / step)
    for j in range(n):
        s_ = (j + 0.5) * step
        env = min(1.0, s_ / 130.0)
        env = env * env * (3 - 2 * env)
        th = math.radians(SWING) * env * math.sin(2 * math.pi * (s_ / WAVE - t)) + math.radians(TILT) * env
        x -= step * math.cos(th)
        y += step * math.sin(th)
        keys.append((x, y))
    return keys


def frame_pose(f):
    t = f / FRAMES
    # the body's length is set so the whole dragon, raised neck included,
    # comes out at the rig's length with no stretch (the spine's scale stays 1)
    length = dragon_r5.LENGTH - 95
    for _ in range(4):
        name, pose = proud('fly', dict(keys=body_keys(t, length), tilt=0.2, nod=6))
        length += dragon_r5.LENGTH - plen(pose['keys'])
    ph = 2 * math.pi * t
    front, hind = math.sin(ph), math.sin(ph + math.pi * 0.85)
    pose['leg_swing'] = [(22 * front, 30 * front), (22 * math.sin(ph - 0.5), 30 * math.sin(ph - 0.5)),
                         (20 * hind, 26 * hind), (20 * math.sin(ph + math.pi * 0.85 - 0.5), 26 * math.sin(ph + math.pi * 0.85 - 0.5))]
    # the sky slides back one cloud gap a cycle; clouds fade in ahead and out behind
    clouds = []
    for n in range(-4, 3):
        cx = n * GAP - t * GAP + 30
        op = max(0.0, min(1.0, (cx + 380) / 110.0, (110 - cx) / 70.0))
        if op > 0.02:
            clouds.append(('cloud', cx, 74 - 8 * math.sin(ph), 1.15, round(op, 2), -9))
    pose['items'] = clouds
    pose['camera'] = (CAM, -118, -14 + 12 * math.cos(ph))      # it bounds: up and down once a cycle
    return pose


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
    poses = [frame_pose(f) for f in range(FRAMES)]
    worst = 0.0
    for f, ps in enumerate(poses):
        b, k = bends(ps)
        worst = max(worst, max(b))
        if max(b) > MAX_BEND:
            raise SystemExit(f'frame {f}: bone {b.index(max(b)) + 1} bends {max(b):.0f} degrees')
        if abs(k - 1) > 0.01:
            raise SystemExit(f'frame {f}: the body is stretched by {k:.3f}')
    print(f'{FRAMES} frames, sharpest bend {worst:.0f} degrees')
    pairs = [write(out_dir, f'fly-{f:02d}', dragon(OPTIONS['A'], ps)) for f, ps in enumerate(poses)]
    render(pairs, 1.0)
    from PIL import Image
    ims = [Image.open(b).convert('RGBA') for _, b in pairs]
    bg = Image.new('RGBA', ims[0].size, (243, 230, 214, 255))
    gif = [Image.alpha_composite(bg, im).convert('P', palette=Image.ADAPTIVE) for im in ims]
    gif[0].save(out_dir + '/_fly.gif', save_all=True, append_images=gif[1:], duration=70, loop=0, disposal=2)


if __name__ == '__main__':
    build(HERE + '/out/dragon-motion')
