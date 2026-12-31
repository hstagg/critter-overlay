"""Dragon movement, study 5: its side of the pairs with the other critters.

The developer (2026-12-21): a pair with each of the other critters, witty
ones (it gives the baby turtle a ride, lights a fire for the panda). In the
game each critter of a pair has its own window: the game stands the partner
beside the dragon and runs a move on each, and draws anything they share (a
campfire, an acorn, a rain cloud and its rain, stepping-stone clouds, the end
of a rainbow). So these clips show only the dragon, resting on its cloud,
aiming its breath, its head or its tail at a spot beside it. Each starts and
ends exactly on the rest pose's first frame (dragon_clips.sit_pose(0)), so it
joins the rest with no cut; build() checks that, and the bends and length,
on every frame.

The clips:

- kindle (the panda's campfire, the squirrel's acorn): it peers down over
  the edge of its cloud at a spot on the floor, a careful small steady flame
  lights it, it holds it a moment, puffs one smoke ring and smiles.
- puff (the otter's rain cloud): breathes in, rears back and puffs a little
  round cloud that sails up and forward and stops above the partner; it
  watches it go and blinks, pleased. The game's rain cloud takes over there.
- puff3 (the rabbit's stepping stones): three puffs in a row, each a little
  further forward and lower, a staircase down to the floor for the rabbit to
  hop up.
- warm (the hedgehog curled up cold): a soft golden glow of warm breath, not
  fire, with heat shimmering in it, eyes half shut, kindly.
- rainbow (with the unicorn): a crouch, then it rears up tall and proud and
  breathes an arc of rainbow up and over towards the partner, laughing.
- tease (the kitten): it spots the kitten, gives a sly look and lets the end
  of its tail dangle lower, twitching and curling side to side, slow and then
  quick; at the pounce it is caught: a jolt, the tail snaps up, and it laughs.
- lookback (the duckling following it): it turns its head right round over
  its back to look behind at the little one, a fond slow blink, a nod of
  encouragement, and back. The head, drawn side-on, narrows through the
  front as it turns rather than flipping.

What the game needs is in PAIRCLIPS[name] = (pose_fn, frames, info), info:

- 'aim': (x, y), the spot the act is for, in the study's own units (the keys'
  space: the rest cloud's middle is at (0, 8.8), x to the right, the way the
  dragon faces, y down). kindle and warm: the floor spot the breath lands on;
  puff: the middle of the cloud it leaves; tease: where its tail tip is when
  the kitten catches it; lookback: the spot it looks at, behind it; rainbow:
  where the arc comes down.
- 'aims': puff3's three cloud middles, first to last.
- 'floor': the floor in the same units: the lowest point the rest clip draws
  (its tail's flame tip), which the export sets on the game's ground line.
  'aim_floor' is the aim measured from the floor and the rest cloud's
  middle: (dx, dy up from the floor).
- 'beats': times as fractions of the clip (0 at its first frame, 1 at its
  last) for the partner and the props: e.g. 'flame_on'/'flame_off' when the
  fire is lit, 'release' when a puff leaves the mouth, 'arrive' when it stops
  at its spot, 'pounce' when the kitten should land on the tail.
- 'prop': what the game draws after the clip, and its size: puff's cloud is
  drawn here as a cloud of size 'size' (dragon_r5.cloud's k) from 'arrive'
  on; the game puts its own prop there on the clip's last frame.
- 'camera': only the study's GIF camera. The export draws in the keys' own
  space, so the rest cloud does not move between clips; the breath and puffs
  reach outside the rest clip's box, which the export must allow for.

The face gains two things here, both drawn only when asked for: 'happy'
(eyes shut in a smile, curved up, for laughing and delight) and 'smile' (a
crease turned up at the corner of the mouth), by wrapping dragon_motion's
head as it wraps round 7's.

    python design/studio/dragon_pairclips.py [names]   ->  design/studio/out/dragon-motion/
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_args = sys.argv[1:]
sys.argv = sys.argv[:1]
import dragon_clips as C               # the rest pose and its acts
import dragon_motion as M              # the face, the cloud, the checks
import dragon_r5
from common import HERE, OL
from dragon_r5 import OPTIONS, dragon, render, write, f1, ell, path, line, FLAME, SMOKE, MOUTH

LEN, NECK, BODY = C.LEN, C.NECK, C.BODY
smooth, window, keyed = C.smooth, C.window, C.keyed
CS, COIL, TIP = C.CS, C.COIL, C.TIP
SCRATCH = HERE + '/out/dragon-motion'
FLOOR = 144.0          # the rest clip's lowest point (python dragon_pairclips.py floor measures it)
CLOUD_MID = (0.0, 4 * CS)


def mix(a, b, g):
    return a + (b - a) * g


# --- the face: happy eyes and a smile ---------------------------------------------------------
_head = dragon_r5.head                 # dragon_motion's moving face
SHUT = 'd="M10 -12 Q20 -4 30 -12"'


def head(p, pearl=False, sleep=False, mouth=None):
    if not isinstance(mouth, dict):
        return _head(p, pearl, sleep, mouth)
    happy, smile = mouth.get('happy', 0.0), mouth.get('smile', 0.0)
    if happy <= 0.5 and smile <= 0.02:
        return _head(p, pearl, sleep, mouth)
    m = dict(mouth, blink=1.0) if happy > 0.5 else mouth
    o = _head(p, pearl, sleep, m)
    if happy > 0.5:                                   # shut in a smile: curved up
        o = o.replace(SHUT, 'd="M10 -10 Q20 -21 30 -10"')
        o += line('M12 -4 Q14 -2 16 -3', OL, 1.6, 0.6)
    if smile > 0.02:                                  # the corner of the mouth turns up
        o += line('M15 6 Q19 12 25 10', OL, 2.2, round(min(1.0, smile), 2))
        o += ell(32, 1, 8.5, 5, '#F27C8E', 0, f'opacity="{0.35 * min(1.0, smile):.2f}"')
    return o


dragon_r5.head = head


# --- where the head is: the renderer's own sums ----------------------------------------------
def head_frame(pose):
    """(x0, y0, k, head angle, flipped, the angle before the nod) for a pose, as dragon_r5.dragon draws its head."""
    pl = dragon_r5.spine(pose['keys'])
    x0, y0, k = dragon_r5.spine.last
    B = dragon_r5.Body(pl)
    t0 = B.t[0]
    flip = -t0[0] < 0
    base = max(-45.0, min(45.0, math.degrees(math.atan2(-t0[1], abs(t0[0]))) * pose.get('tilt', 0.2)))
    return x0, y0, k, base + pose.get('nod', 6), flip, base


def to_world(hf, lx, ly):
    """A point in the head's own drawing, in the keys' space."""
    x0, y0, k, ha, flip, _ = hf
    r = math.radians(-ha if flip else ha)
    lx, ly = lx * (-1.15 if flip else 1.15), ly * 1.15
    return x0 + (lx * math.cos(r) - ly * math.sin(r)) / k, y0 + (lx * math.sin(r) + ly * math.cos(r)) / k


def aim_nod(pose, target):
    """The nod that points the mouth's line (the head's own x axis through the mouth) at target."""
    hf = head_frame(pose)
    ha = hf[3]
    for _ in range(6):
        mx, my = to_world(hf[:3] + (ha,) + hf[4:], *MOUTH)
        ha = math.degrees(math.atan2(target[1] - my, target[0] - mx))
    return ha - hf[5]


def aimed(pose, target, w):
    """The pose with its head turned towards target by w (0..1)."""
    if w <= 0.0:
        return pose
    out = dict(pose)
    out['nod'] = mix(pose['nod'], aim_nod(pose, target), w)
    return out


def mouth_at(pose):
    return to_world(head_frame(pose), *MOUTH)


def reach_to(pose, target):
    """How far from the mouth to target, in the head's own units (its drawing is 1.15 to the keys' 1)."""
    mx, my = mouth_at(pose)
    return math.hypot(target[0] - mx, target[1] - my) * head_frame(pose)[2] / 1.15


# --- things the breath makes, in the head's own drawing (palette-free colours only) -----------
def _tongue_of_flame(length, ph, half, wob):
    """A flame-shaped outline along the head's x axis from the mouth: thin at the
    mouth, fullest a third of the way, to a flickering point."""
    mx, my = MOUTH
    up, dn = [], []
    for i in range(23):
        u = i / 22
        x = mx + u * length
        yc = my + wob * u * math.sin(2 * math.pi * (ph + 1.6 * u))
        w = half * 2.3 * math.sqrt(u) * (1 - u) ** 0.85 + 0.8
        w *= 1 + 0.12 * math.sin(2 * math.pi * (ph * 1.7 + 3 * u))
        up.append((x, yc - w))
        dn.append((x, yc + w))
    pts = up + dn[::-1]
    return 'M' + ' L'.join(f'{f1(x)} {f1(y)}' for x, y in pts) + ' Z'


def jet(length, ph, strength, width=1.0, colours=FLAME, n=0):
    """A small careful flame from the mouth: nested tongues of flame, red outside to
    pale inside, flickering, with a few embers drifting off the tip."""
    if strength <= 0.02 or length < 4:
        return ''
    o = ''
    layers = ((1.0, 1.0, colours[-1]), (0.9, 0.74, colours[-2]), (0.76, 0.5, colours[min(1, len(colours) - 1)]),
              (0.55, 0.28, colours[0]))
    for j, (lk, wk, c) in enumerate(layers):
        d = _tongue_of_flame(length * lk * (0.85 + 0.15 * strength), ph + j * 0.13, 11 * width * wk * strength, 3 * width)
        o += path(d, c, 2.0 if j == 0 else 0)
    mx, my = MOUTH
    for e in range(3):                                   # embers off the tip
        u = (ph * 1.3 + e / 3) % 1.0
        x = mx + length * (0.85 + 0.35 * u)
        y = my + 10 * math.sin(e * 2.4 + ph * 3) * u - 8 * u
        o += ell(x, y, 2.2 * (1 - u) + 0.6, 2.2 * (1 - u) + 0.6, colours[1], 0, f'opacity="{0.9 * (1 - u) * strength:.2f}"')
    return o


def glow(length, ph, strength):
    """Warm breath: soft golden light flowing from the mouth, with heat shimmering in it."""
    if strength <= 0.02:
        return ''
    mx, my = MOUTH
    o = ''
    for i in range(9):
        u = (ph + i / 9) % 1.0
        d = 4 + u * length
        r = (5 + 16 * u) * strength
        y = my + math.sin(2 * math.pi * ph + i * 2.2) * 3 * u
        op = 0.55 * strength * (1 - 0.6 * u) * min(1.0, u * 6)
        o += ell(mx + d, y, r * 1.35, r, '#FFE9A8', 0, f'opacity="{op:.2f}"')
    for j in range(3):                                   # heat shimmer: wavy lines riding the stream
        u = (ph * 1.3 + j / 3) % 1.0
        x0 = mx + 8 + u * (length - 16)
        yy = my - 7 + 7 * j
        d = f'M{f1(x0)} {f1(yy)}'
        for q in range(4):
            d += f' q{f1(4)} {f1(-3 if q % 2 == 0 else 3)} {f1(8)} 0'
        o += line(d, '#F59A3B', 1.6, round(0.5 * strength * math.sin(math.pi * u), 2))
    o += ell(mx + 4, my, 7 * strength, 5 * strength, '#FFF6C8', 0, f'opacity="{0.6 * strength:.2f}"')
    beam = _tongue_of_flame(length, ph, 16 * strength, 2)
    return (path(beam, '#FFE9A8', 0, f'opacity="{0.4 * strength:.2f}"')
            + path(_tongue_of_flame(length * 0.8, ph + 0.2, 8 * strength, 2), '#FFF6C8', 0, f'opacity="{0.45 * strength:.2f}"') + o)


def ring(x, y, r, op, lop=0.0):
    """A smoke ring (dragon_r5.smoke), a little lopsided by lop."""
    if op <= 0.02:
        return ''
    return f'<g transform="translate({f1(x)} {f1(y)}) rotate({f1(-12 + 20 * lop)}) translate({f1(-x)} {f1(-y)})">' + dragon_r5.smoke(x, y, r, round(op, 2)) + '</g>'


WARM = ('#FFD6A5', '#FFB38A', '#F7876F')               # the warm breath: peach, apricot, rose (palette-free)


def warm_spot(x, y, strength):
    """Where the warm breath arrives: a soft rosy glow round the hedgehog's middle
    (it was a puddle of light on the floor, which read as drool)."""
    if strength <= 0.02:
        return ''
    o = ''
    for r, op, c in ((62, 0.2, WARM[2]), (46, 0.26, WARM[1]), (30, 0.32, WARM[0])):
        o += ell(x, y, r * (0.8 + 0.2 * strength), r * 0.72 * (0.8 + 0.2 * strength), c, 0, f'opacity="{op * strength:.2f}"')
    return o


def heart(x, y, r, op):
    if op <= 0.02 or r <= 0.5:
        return ''
    d = (f'M{f1(x)} {f1(y + r * 0.9)} C{f1(x - r * 1.5)} {f1(y - r * 0.1)} {f1(x - r * 0.9)} {f1(y - r * 1.25)} {f1(x)} {f1(y - r * 0.45)} '
         f'C{f1(x + r * 0.9)} {f1(y - r * 1.25)} {f1(x + r * 1.5)} {f1(y - r * 0.1)} {f1(x)} {f1(y + r * 0.9)} Z')
    return path(d, '#F27C8E', 1.6, f'opacity="{op:.2f}"')


def _cubic(p0, p1, p2, p3, u):
    a, b, c, d = (1 - u) ** 3, 3 * (1 - u) ** 2 * u, 3 * (1 - u) * u * u, u ** 3
    return (a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1])


def warm_breath(m, h, ph, strength, reach=1.0, dip=30.0):
    """The warm breath in the keys' space: a soft shimmering band that leaves the
    mouth m heading dip degrees down, swoops and flows level into the hedgehog's
    middle h, with wavy heat lines riding along it. reach (0..1): how far it has
    come yet."""
    if strength <= 0.02 or reach <= 0.02:
        return ''
    dx = h[0] - m[0]
    p1 = (m[0] + 0.42 * dx, m[1] + 0.42 * dx * math.tan(math.radians(dip)))
    p2 = (h[0] - 0.42 * dx, h[1])
    n = 30
    pts = [_cubic(m, p1, p2, h, reach * i / n) for i in range(n + 1)]
    def band(width, col, op):
        up, dn = [], []
        for i, (x, y) in enumerate(pts):
            u = i / n
            j = max(1, min(n - 1, i))
            tx, ty = pts[j + 1][0] - pts[j - 1][0], pts[j + 1][1] - pts[j - 1][1]
            tl = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / tl, tx / tl
            w = width * (0.25 + 0.75 * math.sqrt(u)) * (1 + 0.32 * math.sin(2 * math.pi * (ph * 1.5 - 3.5 * u)))   # it swells and thins as it flows: a shimmer, not a hose
            wob = 3 * math.sin(2 * math.pi * (ph - 1.8 * u)) * u
            up.append((x + nx * (w + wob), y + ny * (w + wob)))
            dn.append((x - nx * (w - wob), y - ny * (w - wob)))
        d = 'M' + ' L'.join(f'{f1(x)} {f1(y)}' for x, y in up + dn[::-1]) + ' Z'
        return path(d, col, 0, f'opacity="{op * strength:.2f}"')
    o = band(17, WARM[2], 0.38) + band(12, WARM[1], 0.6) + band(7, WARM[0], 0.75) + band(2.5, '#FFF4E4', 0.8)   # bright enough on a dark desktop
    for j in range(4):                                  # heat lines: little waves riding the stream
        u0 = (ph * 0.9 + j / 4) % 1.0
        if u0 > reach:
            continue
        x0, y0 = _cubic(m, p1, p2, h, u0)
        side = (-1, 1, -0.4, 0.5)[j] * 8
        d = f'M{f1(x0 - 9)} {f1(y0 + side)}'
        for q in range(3):
            d += f' q3 {-3 if q % 2 == 0 else 3} 6 0'
        o += line(d, '#FFF4E4', 2.0, round(0.9 * strength * math.sin(math.pi * u0), 2))
    return o


RAINBOW = ('#E8604C', '#F59A3B', '#F6D776', '#7CCB7A', '#5B9FE4', '#9C7BD0')


def _bez(p0, p1, p2, u):
    a = (1 - u) * (1 - u)
    b = 2 * (1 - u) * u
    c = u * u
    return a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]


def rainbow_arc(p0, p1, p2, u0, u1, k=1.0, op=1.0):
    """The bands of a rainbow along a curve, from u0 to u1 of the way along it; the
    widest (red) underneath, so the bands sit inside each other."""
    if u1 - u0 < 0.01 or op <= 0.02:
        return ''
    pts = [_bez(p0, p1, p2, u0 + (u1 - u0) * i / 24) for i in range(25)]
    d = 'M' + ' L'.join(f'{f1(x)} {f1(y)}' for x, y in pts)
    o = line(d, OL, 30 * k + 4, op)
    for j, c in enumerate(RAINBOW):
        o += line(d, c, (30 - 5 * j) * k, op)
    return o


def sparkle(x, y, r, op):
    if op <= 0.02:
        return ''
    return path(f'M{f1(x)} {f1(y - r)} Q{f1(x + r * 0.18)} {f1(y - r * 0.18)} {f1(x + r)} {f1(y)} '
                f'Q{f1(x + r * 0.18)} {f1(y + r * 0.18)} {f1(x)} {f1(y + r)} Q{f1(x - r * 0.18)} {f1(y + r * 0.18)} {f1(x - r)} {f1(y)} '
                f'Q{f1(x - r * 0.18)} {f1(y - r * 0.18)} {f1(x)} {f1(y - r)} Z', '#FFF6C8', 1.6, f'opacity="{op:.2f}"')


def puff_cloud(items, x, y, k, op=1.0, g=0.0):
    """A little cloud puff, drawn as the walk's clouds are (so each colour's own cloud
    shading), queued for dragon_motion's squashing cloud."""
    items.append(('cloud', x, y, k, round(op, 2), 2))
    return dict(g=g, scale=1.0, spread=0.0, presses=[])


# --- the rest pose with the act's neck, face and head ------------------------------------------
REST = C._rest0()                     # mid, end, face, nod at the rest's first frame


def neck(T, mid, end, shake=0.0):
    """dragon_clips.rest_neck, but when the neck rises above the rest's (rearing up,
    breathing in) its bend from the chest is spread over more of the neck, so no
    bone bends sharply. At the rest's own angles it is rest_neck exactly."""
    m = 40 + 20 * min(1.0, max(0.0, (mid - REST[0]) / 25))

    def h(s):
        wave = 7 * math.sin(4 * math.pi * T - s / 24) * (s / NECK)
        return -C.ramp(s, [(0, -4), (m, mid), (NECK, end)]) + wave + shake * (s / NECK)
    return h


def base_pose(T, mid, end, face, nod, extra=None, shake=0.0, **body):
    """dragon_clips.act_pose: the rest pose's body breathing once over the act;
    body moves it too (slide, ck, swing: dragon_acts.act), so the whole dragon
    takes part, a little, not just its neck (the critique, 2026-12-22)."""
    return C.act_pose(T, neck(T, mid, end, shake), face, nod, extra or {}, **body)


def _whip(T, at, n, amp, frames=3, cycles=1.5, decay=0.2):
    import dragon_acts
    return dragon_acts.whip(T, at, n, amp, frames, cycles, decay)


def _squash(sq):
    return (1 + 0.03 * sq, 1 + 0.05 * sq)


def face_at(T, **marks):
    """The rest face with any of jaw, blink, tongue, look, happy, smile keyed over T."""
    f = dict(REST[2])
    for k, v in marks.items():
        f[k] = keyed(T, v) if isinstance(v, list) else v
    return f


# --- kindle: a careful little flame for a campfire, or an acorn --------------------------------
KINDLE_N = 56
K_AIM = (205.0, FLOOR - 8)


def kindle_pose(f):
    T = f / (KINDLE_N - 1)
    mid0, end0, face0, nod0 = REST
    mid = keyed(T, [(0, mid0), (0.08, mid0 + 4), (0.26, 24), (0.7, 24), (0.88, mid0 + 3), (1, mid0)])
    end = keyed(T, [(0, end0), (0.08, end0 + 9), (0.26, -50), (0.7, -50), (0.88, end0 + 2), (1, end0)])
    nod = keyed(T, [(0, nod0), (0.08, nod0 - 7), (0.2, nod0), (1, nod0)])
    flame = window(T, 0.33, 0.63, 0.05)
    blow = window(T, 0.72, 0.8, 0.04)
    face = face_at(T, jaw=[(0, face0['jaw']), (0.26, 1), (0.31, 0), (0.34, 11), (0.62, 11), (0.67, 2), (0.71, 2),
                           (0.74, 8), (0.79, 8), (0.83, 2), (1, face0['jaw'])],
                   blink=[(0, 0), (0.1, 0), (0.14, 0.3), (0.62, 0.3), (0.66, 0), (1, 0)],
                   smile=[(0, 0), (0.8, 0), (0.86, 1), (0.95, 1), (1, 0)],
                   happy=[(0, 0), (0.84, 0), (0.85, 1), (0.93, 1), (0.94, 0), (1, 0)])
    face['tongue'] = 0.0
    lean = window(T, 0.14, 0.7, 0.1)                 # leans in over its little flame, careful
    slide = -5 * lean + 2 * window(T, 0.84, 0.96, 0.04)
    swing = _whip(T, 0.33, KINDLE_N, 10, 3, 1.0, 0.16) + 6 * math.sin(2 * math.pi * (T - 0.84) / 0.12) * window(T, 0.84, 0.96, 0.02)
    pose = base_pose(T, mid, end, face, nod, slide=slide, ck=_squash(0.4 * lean), swing=swing)
    pose = aimed(pose, K_AIM, window(T, 0.14, 0.76, 0.1))
    L = reach_to(pose, K_AIM) * smooth((T - 0.33) / 0.07)
    pose['head_fx'] = jet(L, T * KINDLE_N / 6, flame, 0.9)
    pose['smoke'] = (0.45 * window(T, 0.62, 0.74, 0.04), T * KINDLE_N / 9)
    fx = []
    if T > 0.74:                                   # the smoke ring of satisfaction, lazily up and away
        u = (T - 0.74) / 0.26
        mx, my = mouth_at(pose)
        x, y = mx + 30 * u, my - 70 * smooth(u) - 6
        fx.append((0.0, 0.0, 3, ring(x, y, 8 + 10 * u, (1 - u) ** 1.2 * smooth(u * 5), 0.6)))
    pose['fx'] = fx
    return pose, 0.0


# --- puff: a little cloud for the otter's rain ----------------------------------------------------
PUFF_N = 48
P_AIM = (250.0, -222.0)        # over the otter's head, where the rain cloud grows out of it (dragon_props.RAIN_DROP over the floor)
PUFF_K = 1.0


def _puff_path(m, aim, u, lift=40.0):
    """From the mouth m to aim, along a curve that rises a little first; eased with a small settle."""
    e = smooth(u)
    e = e + 0.06 * math.sin(math.pi * min(1.0, u * 1.25)) * (1 - e)
    c = ((m[0] + aim[0]) / 2, min(m[1], aim[1]) - lift)
    return _bez(m, c, aim, min(1.0, e))


def _puff_body(T):
    """The body, neck and face for the puff, before the head is aimed."""
    mid0, end0, face0, nod0 = REST
    mid = keyed(T, [(0, mid0), (0.22, mid0 + 18), (0.32, mid0 - 4), (0.5, mid0 + 4), (0.8, mid0 + 6), (1, mid0)])
    end = keyed(T, [(0, end0), (0.22, end0 + 22), (0.32, end0 + 2), (0.5, end0 + 14), (0.8, end0 + 10), (1, end0)])
    nod = keyed(T, [(0, nod0), (0.22, nod0 - 12), (0.32, nod0 + 4), (1, nod0)])
    face = face_at(T, jaw=[(0, face0['jaw']), (0.22, 0), (0.29, 0), (0.33, 14), (0.4, 14), (0.46, 3), (1, face0['jaw'])],
                   blink=[(0, 0), (0.2, 0), (0.24, 0.35), (0.3, 0.35), (0.33, 0), (1, 0)],
                   smile=[(0, 0), (0.62, 0), (0.7, 1), (0.92, 1), (1, 0)],
                   happy=[(0, 0), (0.7, 0), (0.71, 1), (0.8, 1), (0.81, 0), (1, 0)])
    face['tongue'] = 0.0
    inh = window(T, 0.08, 0.3, 0.06)                 # swells up breathing in; the puff pushes it forward
    push = pulse_(T, 0.33, 0.07)
    slide = 4 * inh - 6 * push + 2 * window(T, 0.66, 0.94, 0.06)
    swing = _whip(T, 0.32, PUFF_N, 14, 3, 1.5, 0.2) - 5 * inh
    return base_pose(T, mid, end, face, nod, slide=slide, ck=_squash(-0.6 * inh + 0.6 * push), swing=swing)


def pulse_(T, at, width):
    v = max(0.0, 1 - abs(T - at) / width)
    return v * v * (3 - 2 * v)


P_REL, P_ARR = 0.32, 0.88


def _puff_at(T):
    """Where the puff is at T (None before it leaves the mouth), and its size."""
    if T < P_REL:
        return None
    u = min(1.0, (T - P_REL) / (P_ARR - P_REL))
    x, y = _puff_path(PUFF_FROM, P_AIM, u) if u < 1.0 else P_AIM
    return (x, y), PUFF_K * (0.2 + 0.8 * smooth(u * 1.4)), u


def puff_pose(f):
    T = f / (PUFF_N - 1)
    pose = _puff_body(T)
    items = list(pose['items'])
    spec = None
    target = P_AIM
    pz = _puff_at(T)
    if pz is not None:
        (x, y), k, u = pz
        bob = 0.08 * math.sin(math.pi * min(1.0, (T - P_ARR) / (1 - P_ARR))) if T > P_ARR else 0.0
        spec = puff_cloud(items, x, y, k, 1.0, bob)
        if u < 1.0:                               # it watches the puff go, looking a little ahead of it
            target = _puff_path(PUFF_FROM, P_AIM, min(1.0, u + 0.35))
    pose = aimed(pose, target, window(T, 0.26, 0.86, 0.08))
    if spec:
        M.QUEUE.append(spec)
    pose['items'] = items
    return pose, 0.0


def _quiet(fn, *a):
    q = len(M.QUEUE)
    out = fn(*a)
    del M.QUEUE[q:]
    return out


PUFF_FROM = mouth_at(aimed(_quiet(_puff_body, P_REL), P_AIM, window(P_REL, 0.26, 0.86, 0.08)))


# --- puff3: stepping stones for the rabbit ---------------------------------------------------------
PUFF3_N = 72
P3_AIMS = [(245.0, FLOOR - 200), (340.0, FLOOR - 130), (435.0, FLOOR - 60)]
P3_K = 0.85
P3_REL = (0.16, 0.42, 0.68)                          # each puff leaves the mouth
P3_FLY = 0.16                                        # and takes this long to reach its spot


def _puff3_body(T):
    mid0, end0, face0, nod0 = REST
    mm, ee, jj, nn = [(0, mid0)], [(0, end0)], [(0, face0['jaw'])], [(0, nod0)]
    for i, r in enumerate(P3_REL):                   # a breath in, then a puff, for each
        mm += [(r - 0.1, mid0 + 14 - 4 * i), (r, mid0 - 6 - 8 * i), (r + 0.08, mid0 - 2 - 8 * i)]
        ee += [(r - 0.1, end0 + 18 - 6 * i), (r, end0 - 6 - 14 * i), (r + 0.08, end0 - 2 - 14 * i)]
        jj += [(r - 0.1, 0), (r - 0.02, 0), (r + 0.01, 13), (r + 0.06, 13), (r + 0.1, 2)]
        nn += [(r - 0.1, nod0 - 10), (r, nod0 + 4)]
    mm += [(0.9, mid0 + 4), (1, mid0)]
    ee += [(0.9, end0 + 4), (1, end0)]
    jj += [(1, face0['jaw'])]
    nn += [(1, nod0)]
    face = face_at(T, jaw=jj, smile=[(0, 0), (0.84, 0), (0.9, 1), (0.96, 1), (1, 0)],
                   happy=[(0, 0), (0.86, 0), (0.87, 1), (0.94, 1), (0.95, 0), (1, 0)])
    face['tongue'] = 0.0
    inh = sum(window(T, r - 0.1, r - 0.01, 0.03) for r in P3_REL)
    push = sum(pulse_(T, r + 0.01, 0.05) for r in P3_REL)
    swing = sum(_whip(T, r, PUFF3_N, 10, 3, 1.0, 0.12) for r in P3_REL)
    return base_pose(T, keyed(T, mm), keyed(T, ee), face, keyed(T, nn), slide=3 * inh - 4 * push,
                     ck=_squash(-0.5 * inh + 0.5 * push), swing=swing)


def _puff3_target(T, froms):
    """What the head looks at: the next spot before each puff, then the puff in flight."""
    target = P3_AIMS[0]
    for i, (r, aim) in enumerate(zip(P3_REL, P3_AIMS)):
        if T < r:
            return aim if (i == 0 or T > r - 0.12) else target
        u = min(1.0, (T - r) / P3_FLY)
        if u < 1.0:
            return _puff_path(froms[i], aim, min(1.0, u + 0.35), 24.0)
        target = P3_AIMS[i + 1] if i + 1 < 3 else aim
    return target


def puff3_pose(f):
    T = f / (PUFF3_N - 1)
    pose = _puff3_body(T)
    items = list(pose['items'])
    specs = []
    for i, (r, aim) in enumerate(zip(P3_REL, P3_AIMS)):
        if T < r:
            break
        u = min(1.0, (T - r) / P3_FLY)
        x, y = _puff_path(P3_FROM[i], aim, u, 24.0)
        k = P3_K * (0.2 + 0.8 * smooth(u * 1.4))
        bob = 0.08 * math.sin(math.pi * min(1.0, (T - r - P3_FLY) / 0.2)) if T > r + P3_FLY else 0.0
        specs.append(puff_cloud(items, x, y, k, 1.0, max(0.0, bob)))
    pose = aimed(pose, _puff3_target(T, P3_FROM), window(T, 0.05, 0.86, 0.08))
    for sp in specs:
        M.QUEUE.append(sp)
    pose['items'] = items
    return pose, 0.0


P3_FROM = [mouth_at(aimed(_quiet(_puff3_body, r), aim, window(r, 0.05, 0.86, 0.08))) for r, aim in zip(P3_REL, P3_AIMS)]


# --- warm: a soft warm breath for a cold hedgehog --------------------------------------------------
# The critique (2026-12-22): a tan column to a glowing puddle read as drool. Now
# it lowers its head gently, turns it a little towards the hedgehog, closes its
# eyes contentedly and breathes a soft rosy shimmer that flows level into the
# hedgehog's middle (a baby critter about 60 frame units wide, standing on the
# floor at the aim), which glows warm; two tiny hearts rise from it. Its body
# curls a little towards the hedgehog.
WARM_N = 56
W_AIM = (350.0, FLOOR - 34)                          # the hedgehog's middle: out in front, so the breath flows level into it
W_DIP = 30.0                                         # the head points this far down, and the breath leaves the mouth so


def warm_pose(f):
    T = f / (WARM_N - 1)
    mid0, end0, face0, nod0 = REST
    mid = keyed(T, [(0, mid0), (0.24, 26), (0.74, 26), (1, mid0)])
    end = keyed(T, [(0, end0), (0.24, -20), (0.74, -20), (1, end0)])
    nod = keyed(T, [(0, nod0), (1, nod0)])
    sway = 3 * math.sin(2 * math.pi * T * 2) * window(T, 0.3, 0.74, 0.1)
    on = window(T, 0.3, 0.74, 0.07)
    face = face_at(T, jaw=[(0, face0['jaw']), (0.26, 2), (0.32, 6), (0.72, 6), (0.78, 2), (1, face0['jaw'])],
                   blink=[(0, 0), (0.2, 0), (0.28, 0.4), (1, 0)],
                   smile=[(0, 0), (0.22, 0), (0.32, 1), (0.9, 1), (1, 0)],
                   happy=[(0, 0), (0.29, 0), (0.3, 1), (0.9, 1), (0.91, 0), (1, 0)])
    face['tongue'] = 0.0
    curl = window(T, 0.16, 0.84, 0.1)                # curls a little towards it
    wag = 6 * math.sin(2 * math.pi * (T - 0.45) / 0.22) * window(T, 0.45, 0.8, 0.06)
    pose = base_pose(T, mid, end, face, nod, shake=sway, slide=-6 * curl, ck=_squash(-0.5 * curl), swing=-6 * curl + wag)
    m0 = mouth_at(pose)
    pose = aimed(pose, (m0[0] + 100, m0[1] + 100 * math.tan(math.radians(W_DIP))), window(T, 0.18, 0.8, 0.1))
    pose['head_sx'] = 1 - 0.14 * curl                # turned a little towards it
    reach = smooth((T - 0.3) / 0.1)
    m = mouth_at(pose)
    fx = [(0.0, 0.0, 3, warm_spot(W_AIM[0], W_AIM[1], window(T, 0.38, 0.8, 0.1))),
          (0.0, 0.0, 3.1, warm_breath(m, W_AIM, T * WARM_N / 12, on, reach, W_DIP))]
    for i, t0 in enumerate((0.45, 0.58)):            # two tiny hearts rise from it, drifting and fading
        u = (T - t0) / 0.3
        if 0 < u < 1:
            x = W_AIM[0] + (-14 + 26 * i) + 6 * math.sin(2 * math.pi * u * 1.5 + i)
            y = W_AIM[1] - 40 - 60 * u
            fx.append((0.0, 0.0, 3.2, heart(x, y, 11 * smooth(u / 0.2) * (1 - 0.3 * u), 1 - smooth((u - 0.6) / 0.4))))
    pose['fx'] = fx
    pose['head_fx'] = ell(MOUTH[0] + 4, MOUTH[1], 6, 4.5, WARM[0], 0, f'opacity="{0.6 * on:.2f}"') if on > 0.02 else ''
    return pose, 0.0


# --- rainbow: with the unicorn, an arc of rainbow fire up and over ----------------------------------
RAIN_N = 60
R_AIM = (360.0, FLOOR - 150)                         # where the arc comes down: by the unicorn's horn


def _rainbow_body(T):
    mid0, end0, face0, nod0 = REST
    mid = keyed(T, [(0, mid0), (0.13, mid0 - 16), (0.27, 84), (0.7, 80), (0.86, mid0 + 4), (1, mid0)])
    end = keyed(T, [(0, end0), (0.13, end0 - 10), (0.27, 58), (0.7, 54), (0.86, end0 + 3), (1, end0)])
    nod = keyed(T, [(0, nod0), (0.13, nod0 + 10), (0.27, nod0 - 4), (0.31, nod0 - 2), (0.66, nod0 + 6), (0.8, nod0 + 4), (1, nod0)])
    laugh = window(T, 0.7, 0.86, 0.03)
    bob = 3 * math.sin(2 * math.pi * T * 8) * laugh
    face = face_at(T, jaw=[(0, face0['jaw']), (0.13, 0), (0.29, 24), (0.66, 24), (0.72, 14), (0.84, 14), (0.9, 3), (1, face0['jaw'])],
                   happy=[(0, 0), (0.28, 0), (0.29, 1), (0.88, 1), (0.89, 0), (1, 0)],
                   smile=[(0, 0), (0.86, 0), (0.9, 1), (0.97, 1), (1, 0)])
    face['tongue'] = 0.0
    rear = window(T, 0.2, 0.7, 0.08)                 # rears up and back as the arc goes over, the back arched proudly
    gather = window(T, 0.04, 0.2, 0.06)
    slide = -3 * gather + 7 * rear + 1.5 * bob
    swing = _whip(T, 0.29, RAIN_N, 16, 3, 1.5, 0.2) + 8 * math.sin(2 * math.pi * T * 8 - 1.2) * laugh
    return base_pose(T, mid, end, face, nod + bob, slide=slide, ck=_squash(-0.5 * gather + 0.8 * rear), swing=swing)


def rainbow_pose(f):
    T = f / (RAIN_N - 1)
    pose = _rainbow_body(T)
    reveal = smooth((T - 0.3) / 0.34)                # the arc grows out from the mouth
    fade = 1 - smooth((T - 0.7) / 0.22)
    start = ARC0
    c = ((start[0] + R_AIM[0]) / 2 - 20, min(start[1], R_AIM[1]) - 150)
    fx = []
    if T > 0.29 and fade > 0.02:
        fx.append((0.0, 0.0, 4, rainbow_arc(start, c, R_AIM, 0.0, reveal, 1.2, round(fade, 2))))
        tip = _bez(start, c, R_AIM, reveal)
        for j in range(4):                            # flame-bright puffs at the growing end, rainbow-coloured
            if reveal < 0.98:
                a = 2 * math.pi * (T * 9 + j / 4)
                fx.append((0.0, 0.0, 4.1, ell(tip[0] + 7 * math.cos(a), tip[1] + 7 * math.sin(a), 9 - j, 7 - j * 0.8,
                                              RAINBOW[(j + int(T * 40)) % 6], 1.8)))
        for j in range(5):                            # sparkles along it, twinkling
            u = (j + 0.5) / 5
            if u < reveal:
                x, y = _bez(start, c, R_AIM, u)
                tw = 0.5 + 0.5 * math.sin(2 * math.pi * (T * 6 + j * 0.37))
                fx.append((0.0, 0.0, 4.2, sparkle(x + 6 * math.sin(j * 2.1), y - 22, 5 + 4 * tw, round(fade * tw, 2))))
    pose['fx'] = fx
    on = window(T, 0.29, 0.66, 0.03)
    pose['head_fx'] = jet(26, T * RAIN_N / 5, on, 1.1, RAINBOW[2::-1] + ('#FFFFFF',), 7) if on > 0.02 else ''
    return pose, 0.0


ARC0 = to_world(head_frame(_quiet(_rainbow_body, 0.3)), MOUTH[0] + 22, MOUTH[1])


# --- tease: the tail tip dangled for the kitten ----------------------------------------------------
TEASE_N = 64


def tease_path(tau, length, drop, wag, curl, slide=0.0, step=1.0, every=6.0):
    """dragon_clips.coil_path, but the free end of the tail is `drop` longer
    (it lets more of the tail hang), wags by `wag` degrees and curls by `curl`
    degrees at the tip, growing evenly along the free end so no bone bends sharply."""
    a, b = COIL
    br = math.sin(2 * math.pi * tau)

    def at(ph):
        r = 1 + (4.0 * math.sin(math.radians(3 * ph) - 2 * math.pi * tau) + 1.2 * br) / b
        return a * r * math.cos(math.radians(ph)), -b * r * math.sin(math.radians(ph))

    def z(ph):
        return -24 * smooth((ph - 165) / 55) + 30 * smooth((ph - 262) / 45)
    tip = TIP + drop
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
            v = (s - turn) / tip
            sway = 4 * math.sin(2 * math.pi * tau) * smooth(v)
            hd = math.radians(h0 + (90 - h0) * (0.5 * v + 0.5 * smooth(v)) + sway + wag * v + curl * v * v * 0.6 + curl * v * 0.4)
            nx, ny = x + 0.5 * math.cos(hd), y + 0.5 * math.sin(hd)
        d = math.hypot(nx - x, ny - y)
        if s + d > length:
            kk = (length - s) / d
            nx, ny, d = x + (nx - x) * kk, y + (ny - y) * kk, length - s
        x, y, s = nx, ny, s + d
        if s >= nxt - 1e-9 or s >= length - 1e-9:
            out.append((x, y, z(ph)))
            nxt += every
    return out


T_POUNCE = 0.6


def tease_pose(f):
    T = f / (TEASE_N - 1)
    mid0, end0, face0, nod0 = REST
    tease = window(T, 0.12, 0.62, 0.1)
    drop = 46 * tease * (1 - smooth((T - T_POUNCE) / 0.05) * 0.0)
    # the wag: slow, then quicker, then the snap at the pounce
    ph = 2 * math.pi * (1.6 * T + 3.2 * max(0.0, T - 0.32) ** 1.5 * 4)
    wag = 32 * math.sin(ph) * window(T, 0.16, T_POUNCE, 0.06)
    snap = window(T, T_POUNCE, 0.86, 0.03)
    curl = -70 * snap + 30 * math.sin(ph * 0.5 + 1) * window(T, 0.2, T_POUNCE - 0.02, 0.08)
    drop = 64 * tease - 20 * snap * (1 - tease)
    # the neck: looks down at the kitten under the cloud, sly; caught: a jolt up, then it laughs
    jolt = window(T, T_POUNCE, T_POUNCE + 0.06, 0.02)
    laugh = window(T, 0.66, 0.86, 0.03)
    # the body leans down the cloud's front to watch, jumps back when caught, and shakes as it laughs
    lean = -4 * window(T, 0.12, 0.58, 0.08) + 6 * jolt + 2 * math.sin(2 * math.pi * T * 9) * laugh
    body = tease_path(T, BODY, max(0.0, drop), wag, curl, lean)
    mid = keyed(T, [(0, mid0), (0.12, mid0 - 12), (0.58, mid0 - 14), (0.63, mid0 + 10), (0.86, mid0 + 2), (1, mid0)])
    end = keyed(T, [(0, end0), (0.12, -26), (0.58, -28), (0.63, end0 + 12), (0.86, end0 + 4), (1, end0)])
    bob = 4 * math.sin(2 * math.pi * T * 9) * laugh
    nod = keyed(T, [(0, nod0), (0.12, nod0 + 30), (0.58, nod0 + 32), (0.63, nod0 - 14), (0.7, nod0 - 6), (0.86, nod0), (1, nod0)]) + bob
    face = face_at(T, jaw=[(0, face0['jaw']), (0.12, 1), (0.58, 1), (0.61, 12), (0.66, 18), (0.84, 18), (0.9, 3), (1, face0['jaw'])],
                   blink=[(0, 0), (0.1, 0), (0.16, 0.42), (0.56, 0.42), (0.6, 0), (1, 0)],
                   smile=[(0, 0), (0.12, 0), (0.18, 1), (0.56, 1), (0.6, 0), (1, 0)],
                   happy=[(0, 0), (0.65, 0), (0.66, 1), (0.86, 1), (0.87, 0), (1, 0)],
                   look=[(0, 0), (0.6, 0), (0.62, 2.5), (0.66, 0), (1, 0)])
    face['tongue'] = 0.0
    nk = neck(T, mid, end, 3 * jolt)
    keys = [(x, y, 0.0) for x, y in C.walk_out(body[0][:2], nk, NECK)[::-1][:-1]] + body
    B, last = C.build_body(keys)
    ik = []
    for leg, (u, side) in M.LEGS.items():
        hx, hy = C.hip_world(B, last, leg)
        dd = math.hypot(hx, hy * COIL[0] / COIL[1]) or 1.0
        reach = 13 if leg.startswith('front') else 15
        a1, a2, _ = M.reach((hx, hy), (hx - hx / dd * reach, hy - hy * COIL[0] / COIL[1] / dd * reach), leg.startswith('front'))
        ik.append(((NECK + u) / LEN, a1, a2, side, 1, C.HIPF[side]))
    br = math.sin(2 * math.pi * T)
    M.QUEUE.append(dict(g=0.08 + 0.04 * br + 0.25 * jolt, scale=1.0, spread=0.0, presses=[]))
    pose = dict(keys=keys, chest=NECK / LEN + 0.02, tilt=0.35, nod=nod, ik=ik,
                items=[('cloud', 0.0, 4 * CS, CS, 1.0, -9)], mouth=face, camera=(0.78, 0, -30))
    return pose, 0.0


def _tail_tip(T):
    q = len(M.QUEUE)
    ps, _ = tease_pose(round(T * (TEASE_N - 1)))
    del M.QUEUE[q:]
    return ps['keys'][-1][:2]


# --- lookback: a fond look behind at the duckling ------------------------------------------------
LOOK_N = 56
LB_END = 152.0                                      # the neck's end, turned right round (degrees up from facing forward)
L_AIM = (-260.0, FLOOR - 40)


def lookback_pose(f):
    T = f / (LOOK_N - 1)
    mid0, end0, face0, nod0 = REST
    turn = smooth((T - 0.06) / 0.3) * (1 - smooth((T - 0.74) / 0.24))
    nudge = 7 * math.sin(2 * math.pi * (T - 0.56) / 0.14) * window(T, 0.54, 0.7, 0.02)
    face = face_at(T, jaw=[(0, face0['jaw']), (0.4, 3), (0.7, 3), (1, face0['jaw'])],
                   blink=[(0, 0), (0.44, 0), (0.48, 1), (0.53, 1), (0.57, 0), (1, 0)],
                   smile=[(0, 0), (0.32, 0), (0.4, 1), (0.72, 1), (0.8, 0), (1, 0)])
    face['tongue'] = 0.0
    nod = mix(nod0, 14, turn) + nudge
    rest_h = neck(T, mid0, end0)

    def h(s):                                       # turned round: an even arc over the back, all along the neck
        wave = 7 * math.sin(4 * math.pi * T - s / 24) * (s / NECK)
        arc = -(-4 + (LB_END + 4) * (0.55 * s / NECK + 0.45 * smooth(s / NECK)))
        return mix(rest_h(s), arc + wave, turn)
    # the body turns with the look a little (the chest slides back round the
    # cloud) and the tail gives a slow, fond wag towards the duckling behind it
    wag = 9 * math.sin(2 * math.pi * (T - 0.36) / 0.2) * window(T, 0.36, 0.76, 0.06)
    pose = C.act_pose(T, h, face, nod, {}, slide=6 * turn, ck=_squash(0.3 * turn), swing=10 * turn + wag)
    pl = dragon_r5.spine(pose['keys'])
    B = dragon_r5.Body(pl)
    pose['head_sx'] = 0.55 + 0.45 * smooth(abs(B.t[0][0]) / 0.14)
    return pose, 0.0


# --- the register, and building --------------------------------------------------------------------
def _info():
    def floor_rel(p):
        return (round(p[0] - CLOUD_MID[0], 1), round(FLOOR - p[1], 1))
    tip = _tail_tip(T_POUNCE)
    return {
        'kindle': {'aim': K_AIM, 'aim_floor': floor_rel(K_AIM), 'beats': {'lean': 0.14, 'flame_on': 0.33, 'flame_off': 0.63, 'ring': 0.74, 'smile': 0.84},
                   'prop': None},
        'puff': {'aim': P_AIM, 'aim_floor': floor_rel(P_AIM), 'beats': {'breathe_in': 0.1, 'release': 0.32, 'arrive': 0.68},
                 'prop': {'kind': 'cloud', 'size': PUFF_K, 'at': P_AIM, 'from_frame': PUFF_N - 1}},
        'puff3': {'aims': P3_AIMS, 'aims_floor': [floor_rel(a) for a in P3_AIMS],
                  'beats': {'release': list(P3_REL), 'arrive': [round(r + P3_FLY, 3) for r in P3_REL]},
                  'prop': {'kind': 'cloud', 'size': P3_K, 'at': P3_AIMS, 'from_frame': PUFF3_N - 1}},
        'warm': {'aim': W_AIM, 'aim_floor': floor_rel(W_AIM), 'beats': {'glow_on': 0.3, 'glow_off': 0.74, 'warm': 0.45}, 'prop': None},
        'rainbow': {'aim': R_AIM, 'aim_floor': floor_rel(R_AIM), 'beats': {'rear': 0.13, 'arc_start': 0.3, 'arc_down': 0.64, 'fade': 0.7, 'laugh': 0.7},
                    'prop': None, 'arc_from': tuple(round(v, 1) for v in ARC0)},
        'tease': {'aim': tuple(round(v, 1) for v in tip), 'aim_floor': floor_rel(tip),
                  'beats': {'notice': 0.12, 'dangle': 0.18, 'quick': 0.4, 'pounce': T_POUNCE, 'laugh': 0.66}, 'prop': None},
        'lookback': {'aim': L_AIM, 'aim_floor': floor_rel(L_AIM), 'beats': {'turned': 0.36, 'blink': 0.48, 'nod': 0.56, 'back': 0.98}, 'prop': None},
    }


PAIRCLIPS = {}


def _register():
    info = _info()
    for name, fn, n in (('kindle', kindle_pose, KINDLE_N), ('puff', puff_pose, PUFF_N), ('puff3', puff3_pose, PUFF3_N),
                        ('warm', warm_pose, WARM_N), ('rainbow', rainbow_pose, RAIN_N), ('tease', tease_pose, TEASE_N),
                        ('lookback', lookback_pose, LOOK_N)):
        PAIRCLIPS[name] = (fn, n, dict(info[name], camera=CAMS[name]))


# The study GIF's camera for each (scale, x, y): wide enough for the breath and the partner's spot.
CAMS = {'kindle': (0.95, 40, 5), 'puff': (0.92, 70, -20), 'puff3': (0.72, 160, 0), 'warm': (0.8, 110, 5),
        'rainbow': (0.82, 105, -70), 'tease': (1.05, 25, 15), 'lookback': (0.9, -30, -5)}


def _end_check(name, fn, n):
    """The first and last frames are the rest's first frame: keys, face and nod."""
    q = len(M.QUEUE)
    rest, _ = C.sit_pose(0)
    del M.QUEUE[q:]
    for f in (0, n - 1):
        q = len(M.QUEUE)
        ps, _ = fn(f)
        del M.QUEUE[q:]
        dk = max(math.dist(a[:2], b[:2]) for a, b in zip(ps['keys'], rest['keys'])) if len(ps['keys']) == len(rest['keys']) else 1e9
        dn = abs(ps['nod'] - rest['nod'])
        df = max(abs(ps['mouth'].get(k, 0.0) - rest['mouth'].get(k, 0.0)) for k in set(ps['mouth']) | set(rest['mouth']))
        if dk > 1.0 or dn > 1.0 or df > 0.05:
            raise SystemExit(f'{name} frame {f}: not the rest pose (keys {dk:.2f}, nod {dn:.2f}, face {df:.2f})')


def check(name):
    fn, n, _ = PAIRCLIPS[name]
    _end_check(name, fn, n)
    M.QUEUE.clear()
    wb = 0.0
    for f in range(n):
        ps, _ = fn(f)
        b, k = M.bends(ps)
        wb = max(wb, max(b))
        if max(b) > M.MAX_BEND:
            raise SystemExit(f'{name} frame {f}: bone {b.index(max(b)) + 1} bends {max(b):.0f} degrees')
        if abs(k - 1) > 0.01:
            raise SystemExit(f'{name} frame {f}: the body is stretched by {k:.3f}')
    M.QUEUE.clear()
    return wb


def guides(name, info):
    """For the study GIF only: the floor and the partner's spot, faintly."""
    o = []
    o.append((0, FLOOR, -20, line('M-700 0 L700 0', '#B9A48F', 2.0, 0.5)))
    pts = info.get('aims') or [info['aim']]
    for x, y in pts:
        o.append((x, y, -19, f'<circle cx="0" cy="0" r="6" fill="none" stroke="#C98A6E" stroke-width="1.6" stroke-dasharray="3 3" opacity="0.7"/>'))
    return o


def build(out_dir, names):
    from PIL import Image
    os.makedirs(out_dir, exist_ok=True)
    W0, H0 = dragon_r5.W, dragon_r5.H
    dragon_r5.W, dragon_r5.H = 560, 460
    report = {}
    try:
        for name in names:
            fn, n, info = PAIRCLIPS[name]
            wb = check(name)
            for old in os.listdir(out_dir):
                if old.startswith(f'pair-{name}-'):
                    os.remove(os.path.join(out_dir, old))
            svgs = []
            M.QUEUE.clear()
            for f in range(n):
                ps, _ = fn(f)
                ps = dict(ps, camera=info['camera'], fx=list(ps.get('fx', [])) + guides(name, info))
                svgs.append(dragon(OPTIONS['A'], ps))
            assert not M.QUEUE, M.QUEUE
            pairs = [write(out_dir, f'pair-{name}-{f:02d}', s) for f, s in enumerate(svgs)]
            render(pairs, 1.0)
            ims = [Image.open(b).convert('RGBA') for _, b in pairs]
            bg = Image.new('RGBA', ims[0].size, (243, 230, 214, 255))
            frames = [Image.alpha_composite(bg, im) for im in ims]
            gif = [im.convert('P', palette=Image.ADAPTIVE) for im in frames]
            gif[0].save(out_dir + f'/_pair-{name}.gif', save_all=True, append_images=gif[1:], duration=70, loop=0, disposal=2)
            pick = [round(i * (n - 1) / 11) for i in range(12)]
            w, h = frames[0].size
            sheet = Image.new('RGB', (w * 4, h * 3), (243, 230, 214))
            for j, i in enumerate(pick):
                sheet.paste(frames[i].convert('RGB'), ((j % 4) * w, (j // 4) * h))
            sheet.resize((w * 2, h * 3 // 2)).save(os.path.join(SCRATCH, f'pair-{name}.png'))
            report[name] = (n, round(wb, 1))
            print(f'{name}: {n} frames, sharpest bend {wb:.0f} degrees')
    finally:
        dragon_r5.W, dragon_r5.H = W0, H0
    return report


def measure_floor():
    """The rest clip's lowest drawn point, in the keys' space."""
    from PIL import Image
    W0, H0 = dragon_r5.W, dragon_r5.H
    dragon_r5.W, dragon_r5.H = 600, 600
    cam = (1.0, 0.0, 0.0)
    M.QUEUE.clear()
    svgs = [dragon(OPTIONS['A'], dict(C.sit_pose(f)[0], camera=cam, no_shadow=True)) for f in range(0, C.SIT_N, 4)]
    pairs = [write(os.path.join(HERE, 'out', 'dragon-motion'), f'pair-floor-{i:02d}', s) for i, s in enumerate(svgs)]
    render(pairs, 1.0)
    low = max(Image.open(b).getbbox()[3] for _, b in pairs)
    for a, b in pairs:
        os.remove(a)
        os.remove(b)
    dragon_r5.W, dragon_r5.H = W0, H0
    return low - 300                                   # the camera puts the keys' (0, 0) at the middle


_register()

if __name__ == '__main__':
    if _args == ['floor']:
        print('floor', measure_floor())
    else:
        build(os.path.join(HERE, 'out', 'dragon-motion'), _args or list(PAIRCLIPS))
