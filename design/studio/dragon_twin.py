"""Dragon movement, study 5: two dragons meet, and circle each other.

The developer (2026-12-21): when two dragons meet they spiral round each
other, yin-yang style, and sometimes one bites the other's tail, which gives a
bunch of berries; it is super rare.

What it is: the two lift off their clouds and fly round a ring about a glowing
pearl, nose to tail, each chasing the other's tail. The ring is drawn in 3D as
the climb is (dragon_spiral.py): seen from a little above (its far side over the pearl, backs in view; from below it showed mostly belly, and hid the far head behind the pearl), in perspective, the
near side of the ring over the far side, the far side shaded, the body banking
into the turn, the belly, flank and back showing as they come round. A slow
wave runs round the ring, the same for both, so they ride it together.

How the game draws it with one sheet per colour: dragon B is always half a
turn behind dragon A, so B's frame is A's frame half a loop on, and each frame
is drawn in two layers: the parts nearer than the ring's middle and the parts
behind it. The game draws, in one window, A's far layer, B's far layer, the
pearl, A's near layer, B's near layer: the two bodies then cross each other
the right way round with no window order to manage. (`frames_of` writes the
layers; `preview` composes them exactly so.)

Clips:
  ring       the loop, RING_N frames a turn. B plays it RING_N / 2 on.
  bite       one turn in which B's tail tip flicks out of the ring, teasing;
             A draws its head back, darts out after it (out of the ring by a
             head's length, surging on round the ring to reach), nips it
             (BITE_AT) and holds on a moment, then lets go and settles back,
             smug, eyes half shut. B plays `bitten`, in step (not offset): a
             jolt runs up its whole body from the nip, a spark where it was
             bitten, and it looks back, eyes wide and mouth open.
  liftA/B    from each one's rest on its cloud (A on the left facing right,
             B on the right facing left) up into the ring; played backwards,
             back down onto the clouds. The clouds fade as they lift off.

Checks: no bone bends more than 30 degrees in 3D, bodies never stretched.

    python design/studio/dragon_twin.py   ->  design/studio/out/dragon-motion/_twin-*.gif
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]
import dragon_spiral as S                # the 3D machinery: projection, rolls, blends, turned()
import dragon_clips as C
import dragon_motion as M
import dragon_r5
from common import HERE
from dragon_r5 import OPTIONS, dragon, render, write, Body, catmull

LEN, NECK = M.LEN, M.NECK
BODY = LEN - NECK
GAP = 34.0                               # between one's nose and the other's tail tip, round the ring
RR = (2 * LEN + 2 * GAP) / (2 * math.pi) # the ring's radius
H0 = 110.0                              # the ring's height: its middle well above the clouds, so they rise into it (was -60, level with their bodies)
TILT = math.radians(34)                  # the camera looks down on the ring, so it opens into an oval with its far side above the pearl
DIST = 520
BANK = math.radians(22)                  # each leans into the turn
WAVE = 14.0                              # the wave round the ring (up and down), the same for both
RING_N = 48
BITE_N = RING_N
BITE_AT = 0.78                           # when in the bite turn the nip lands: A's head on the near side, going right
LIFT_N = 30
CAM = (0.6, 0.0, -50.0)
CAM_UP = (0.0, math.cos(TILT), -math.sin(TILT))
TO_CAM = (0.0, math.sin(TILT), math.cos(TILT))
unit, cross, dot, smooth = S.unit, S.cross, S.dot, S.smooth
window = C.window


def project(p):
    d = p[2] * math.cos(TILT) + (p[1] - H0) * math.sin(TILT)
    k = DIST / (DIST - d)
    yv = dot(p, CAM_UP)
    yc = H0 * math.cos(TILT)
    return p[0] * k, -(yc + (yv - yc) * k), d, k


def ring_at(th, t):
    """A point on the ring at angle th (0 at the front, going right), at time t (turns)."""
    y = H0 + WAVE * math.sin(3 * th - 2 * math.pi * t * 2)
    return (RR * math.sin(th), y, RR * math.cos(th))


def neck_pts(c, tan, t, th, lunge=0.0, look_back=0.0, target=None, cock=0.0):
    """The neck from the chest along the ring, a little up; `lunge` stretches the reach
    on ahead and down to the tail in front, `look_back` turns it up and round."""
    hx = 1.0 if math.cos(th) >= 0 else -1.0
    up = 20 + 6 * math.sin(2 * math.pi * t * 2 - 1.0) - 18 * lunge + 80 * look_back + 34 * cock   # chasing: looking on at the tail ahead
    s = max(-1.0, min(1.0, 1.6 * math.cos(th)))
    a1 = math.radians(90 + (up - 90) * s) if look_back < 0.5 else math.radians(90 + 70 * hx * look_back)
    end = unit((math.cos(a1), math.sin(a1), 0.0))
    if target is not None and lunge:                     # the lunge: the head turns on to the tail tip ahead
        aim = unit(tuple(a - b for a, b in zip(target, c)))
        end = unit(tuple(e * (1 - lunge) + q * lunge for e, q in zip(end, aim)))
    om = math.acos(max(-1.0, min(1.0, dot(tan, end))))
    pts, p, n = [c], c, 40
    reach = NECK
    for k in range(n):
        u = (k + 0.5) / n
        e = 0.5 * u + 0.5 * u * u * (3 - 2 * u)
        if om < 1e-4:
            v = end
        else:
            a, b = math.sin((1 - e) * om) / math.sin(om), math.sin(e * om) / math.sin(om)
            v = tuple(a * x + b * y for x, y in zip(tan, end))
        w = M.neck_wave(u, t * 2) * 0.7
        v = unit((v[0] * math.cos(w) - v[1] * math.sin(w), v[0] * math.sin(w) + v[1] * math.cos(w), v[2]))
        p = tuple(p[j] + v[j] * reach / n for j in range(3))
        pts.append(p)
    return pts


def chain(t, phase, lunge=0.0, look_back=0.0, jerk=0.0, target=None, flick=0.0, jolt=None, cock=0.0):
    """One dragon's 3D points, head first: its chest at ring angle 2 pi (t + phase). `flick` swings the
    tail's end out of the ring (and up), `jolt` (0..1) runs a bump up the body from the tail to the chest,
    `cock` draws the head back and up before a lunge."""
    thc = 2 * math.pi * (t + phase) + (NECK + GAP / 2) / RR
    c = ring_at(thc, t)
    tan = unit(tuple(a - b for a, b in zip(ring_at(thc + 0.004, t), ring_at(thc - 0.004, t))))
    neck = neck_pts(c, tan, t, thc, lunge, look_back, target, cock)
    body, base, th, acc, prev = [], [], thc, 0.0, c           # along the ring by its true length (the wave adds some)
    for j in range(61):
        s = BODY * j / 60
        while acc < s - 1e-9:
            th -= 0.002
            q = ring_at(th, t)
            acc += math.dist(prev, q)
            prev = q
        p = prev
        tail = max(0.0, (s - (BODY - 70)) / 70)                     # the tail's last stretch: a jerk up, and a sway
        lift = jerk * 26 * tail * tail + 5 * tail * math.sin(2 * math.pi * t * 3 - s / 20)
        base.append((p[0], p[1] + lift, p[2]))
        if jolt is not None and 0.0 < jolt < 1.0:                   # the jolt: a bump running up from the tail
            sw = BODY * (1.15 - 1.3 * jolt)
            lift += 22 * (1 - jolt) * math.exp(-((s - sw) / 55) ** 2)
        out_ = (0.0, 0.0, 0.0)
        if flick:                                                   # the tail's end swung out of the ring
            fl = max(0.0, (s - (BODY - 150)) / 150)
            fl = fl * fl * (3 - 2 * fl)
            r = math.hypot(p[0], p[2]) or 1.0
            out_ = (p[0] / r * FLICK_OUT * fl * flick, FLICK_UP * fl * flick, p[2] / r * FLICK_OUT * fl * flick)
        body.append((p[0] + out_[0], p[1] + lift + out_[1], p[2] + out_[2]))
    if flick or jolt is not None:                                   # moved, but never stretched: each bone keeps its length
        kept = [body[0]]
        for i in range(1, len(body)):
            d = unit(tuple(a - b for a, b in zip(body[i], body[i - 1])))
            kept.append(tuple(q + e * math.dist(base[i], base[i - 1]) for q, e in zip(kept[-1], d)))
        body = kept
    keys = neck[::-5][:-1] + body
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
    return out, cum[-1], thc


def flying_pose(t, phase, lunge=0.0, look_back=0.0, jerk=0.0, face=None, target=None, flick=0.0, jolt=None, cock=0.0,
                fx=None, head_fx=''):
    p3, length, thc = chain(t, phase, lunge, look_back, jerk, target, flick, jolt, cock)
    pr = [project(p) for p in p3]
    n = len(p3) - 1
    rolls, fs = [], []
    for i in range(n + 1):
        a, b = max(0, i - 1), min(n, i + 1)
        T = unit(tuple(x - y for x, y in zip(p3[a], p3[b])))
        centre = unit((-p3[i][0], 0.0, -p3[i][2]))                  # towards the ring's middle: it banks into the turn
        up = unit(tuple(math.cos(BANK) * u + math.sin(BANK) * c for u, c in zip((0, 1, 0), centre)))
        U = unit(tuple(y - dot(up, T) * x for x, y in zip(T, up)))
        V = cross(T, U)
        tx, ty = pr[b][0] - pr[a][0], pr[b][1] - pr[a][1]
        m = math.hypot(tx, ty) or 1.0
        nb = (-ty / m, tx / m)
        N2 = tuple(nb[0] * x - nb[1] * y for x, y in zip((1, 0, 0), CAM_UP))
        rolls.append(math.atan2(-dot(V, N2), dot(U, N2)))
        seg3 = math.dist(p3[a], p3[b]) * (pr[a][3] + pr[b][3]) / 2
        fs.append(max(0.3, min(1.0, m / (seg3 or 1.0))))
    k = dragon_r5.LENGTH / LEN
    dragon_r5.CHEST = NECK / LEN + 0.02
    pts = [(x, y, d / RR) for x, y, d, _ in pr]
    B = Body(dragon_r5.placed(pts, k), [q[3] for q in pr])
    # legs: tucked back along the body and paddling a little, as it flies
    ik = []
    for leg, (u, side) in M.LEGS.items():
        sf = (NECK + u) / LEN
        i = min(n, round(sf * n))
        hx = -(pr[min(n, i + 1)][0] - pr[max(0, i - 1)][0])        # towards the head, on the page
        dk = max(-1.0, min(1.0, hx / 4.0))
        pad = 10 * math.sin(2 * math.pi * t * 4 + (0 if leg.startswith('front') else 1.6) + (0 if side > 0 else 0.8))
        a1 = -dk * (55 + pad)
        a2 = a1 - dk * 40
        cr = math.cos(rolls[i])
        vis = side * dot(cross(T, U), TO_CAM) > 0
        ik.append((sf, a1, a2, 1 if vis else -1, dk, (-0.4 if vis else -0.15) * cr, B.k_at(sf)))
    fog = [0.3 * smooth((-z - 0.15) / 0.85) for _, _, z in pts]
    mouth = face or dict(jaw=3 + 2 * math.sin(2 * math.pi * t * 2), tongue=0.0, flick=0.0, blink=0.0, look=0.0)
    pose = dict(pts=pts, pts_k=k, wk=[q[3] for q in pr], fs=fs, fog=fog, roll=rolls, keys=[(x, y) for x, y, _ in pts],
                chest=NECK / LEN + 0.02, tilt=1.0, nod=S.nod(B, t) * 0.5 - 8 * lunge + 14 * cock, ik=ik, items=[],
                fx=[(pr[-1][0], pr[-1][1], pr[-1][2] / RR + 0.3, f) for f in (fx or [])], head_fx=head_fx,
                head_k=max(0.9, min(1.1, pr[0][3])), head_sx=0.55 + 0.45 * smooth(abs(B.t[0][0]) / 0.12),
                mouth=mouth, camera=CAM, no_shadow=True)
    bends = S.bends3(p3)
    return pose, max(bends), length


def blink_face(t, k=0.0):
    f = dict(jaw=3 + 2 * math.sin(2 * math.pi * t * 2), tongue=0.0, flick=0.0, look=0.0,
             blink=max(0.0, 1 - abs((t % 1.0) - 0.7) * RING_N / 1.5))
    f.update(k or {})
    return f


# --- the clips -------------------------------------------------------------------------------
def ring_pose(f, phase=0.0):
    t = f / RING_N
    return flying_pose(t, phase, face=blink_face(t + phase))


# The bite's beats, in turns (BITE_AT the nip): B's tail flicks out; A cocks its head back, darts out after
# it, surging on round the ring to reach; holds on; lets go and drops back, smug; all back to the ring by 0.98.
FLICK_OUT, FLICK_UP = 62.0, -30.0          # how far the tail's end swings out of the ring (about a head's length), and down: at the front, below it
SURGE = 0.035                              # turns A surges on round the ring to reach it
HOLD = 0.08                                # turns it holds on: 4 frames of the study, 2 to 3 in the game


def _beats(t):
    a = BITE_AT
    flick = window(t, a - 0.2, a + HOLD + 0.03, 0.08)
    cock = window(t, a - 0.16, a - 0.07, 0.04)
    lunge = window(t, a - 0.07, a + HOLD + 0.035, 0.04)
    surge = SURGE * window(t, a - 0.08, a + HOLD + 0.04, 0.07)
    snap = window(t, a - 0.01, a + HOLD + 0.005, 0.012)
    jolt = (t - a) / 0.11 if a <= t <= a + 0.11 else None
    return flick, cock, lunge, surge, snap, jolt


def _b_turn(t):
    """B's look back and tail jerk, as `bitten` plays them (A aims at where its tail really is)."""
    j = window(t, BITE_AT - 0.005, BITE_AT + 0.12, 0.03)
    lb = window(t, BITE_AT + 0.02, BITE_AT + 0.17, 0.05)
    return j, lb


def bite_pose(f):
    """A's turn with the nip: it cocks its head, darts out after B's flicked tail tip, snaps, holds, lets go,
    and settles back on round the ring, smug."""
    t = f / BITE_N
    flick, cock, l, surge, snap, _ = _beats(t)
    j, lb = _b_turn(t)
    smug = window(t, BITE_AT + HOLD + 0.01, 0.97, 0.04)
    face = dict(jaw=(3 + 2 * math.sin(2 * math.pi * t * 2)) * (1 - max(l, smug)) + 24 * l * (1 - snap) + 1 * smug,
                tongue=0.0, flick=0.0, look=0.0,
                blink=0.42 * smug + 0.5 * window(t, BITE_AT - 0.012, BITE_AT + 0.02, 0.01))   # a squeeze shut at the snap, then half shut, pleased
    tip = chain(t, 0.5, look_back=lb * 0.6, jerk=j * 0.35, flick=flick)[0][-1]       # B's tail tip, where it really is
    return flying_pose(t, surge, lunge=l, face=face, target=tip, cock=cock)


def _spark(k):
    """A little star where the nip lands: it bursts and fades over k 0..1."""
    if not 0.0 < k < 1.0:
        return ''
    r = 18 + 20 * k
    op = (1 - k) ** 0.8
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        q = r if i % 2 == 0 else r * 0.38
        pts.append(f'{q * math.cos(a):.1f} {q * math.sin(a):.1f}')
    rays = ''.join(f'M{(r + 4) * math.cos(a):.1f} {(r + 4) * math.sin(a):.1f} L{(r + 12) * math.cos(a):.1f} {(r + 12) * math.sin(a):.1f} '
                   for a in (math.radians(d) for d in (-20, 70, 160, 250)))
    return (f'<g opacity="{op:.2f}"><path d="M{" L".join(pts)} Z" fill="#FFE266" stroke="{dragon_r5.OL}" stroke-width="2.6" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="0" r="{r * 0.22:.1f}" fill="#FFFFFF"/>'
            f'<path d="{rays}" stroke="#FFE27A" stroke-width="3" stroke-linecap="round"/></g>')


def _wide_eyes(k):
    """Surprised: the eye wide and round with a small pupil, the brow up (in the head's own drawing)."""
    if k <= 0.02:
        return ''
    o = (f'<g opacity="{min(1.0, k * 2):.2f}">'
         f'<ellipse cx="20" cy="-12" rx="{9 + 2.4 * k:.1f}" ry="{11 + 3 * k:.1f}" fill="#FFFFFF" stroke="{dragon_r5.OL}" stroke-width="3"/>'
         f'<circle cx="21" cy="-11" r="{4.6 - 1.2 * k:.1f}" fill="#2B1E1A"/><circle cx="19.5" cy="-13" r="1.5" fill="#FFFFFF"/>'
         f'<path d="M8 -{28 + 5 * k:.1f} Q18 -{33 + 6 * k:.1f} 30 -{29 + 5 * k:.1f}" stroke="{dragon_r5.OL}" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
    return o + '</g>'


def bitten_pose(f):
    """B's turn while it is bitten (half a turn on, in step with `bite`): its tail flicks out, teasing; at the
    nip a spark, a jolt runs up its whole body, and its head swings up and back to look, eyes wide, mouth open;
    then it settles on."""
    t = f / BITE_N
    flick, _, _, _, _, jolt = _beats(t)
    j, lb = _b_turn(t)
    wide = window(t, BITE_AT + 0.01, BITE_AT + 0.17, 0.03)
    face = dict(jaw=3 + 2 * math.sin(2 * math.pi * t * 2) + 18 * window(t, BITE_AT + 0.005, BITE_AT + 0.13, 0.02),
                tongue=0.0, flick=0.0, look=-1.5 * wide, blink=0.0)
    k = (t - BITE_AT) / 0.09
    return flying_pose(t, 0.5, look_back=lb * 0.6, jerk=j * 0.35, face=face, flick=flick, jolt=jolt,
                       fx=[_spark(k)] if 0 < k < 1 else [], head_fx=_wide_eyes(wide))


def _rest(side):
    """The rest pose on its cloud, A on the left facing right, B on the right facing left."""
    q = len(M.QUEUE)
    rest, _ = C.sit_pose(0)
    del M.QUEUE[q:]
    cx = -RR - 40
    rest = S.shift_pose(rest, cx - rest['items'][0][1], 0)
    if side == 'B':
        rest = S.turned(rest)
    rest['camera'] = CAM
    return rest


def lift_pose(f, side):
    T = f / (LIFT_N - 1)
    a = _rest(side)
    b, _, _ = flying_pose(0.0, 0.0 if side == 'A' else 0.5)
    pose = S.blend_pts(a, b, T, 'head', anchor=NECK + 100)
    g = smooth(T)
    pose['items'] = [it[:4] + (round(it[4] * (1 - g) ** 1.5, 2), it[5]) for it in a['items'] if it[4] * (1 - g) > 0.02]
    pose['_q'] = [dict(g=0.1 * (1 - g), scale=1.0 + 0.3 * g, spread=g, presses=[]) for _ in pose['items']]
    pose['no_shadow'] = True
    return pose, 0.0, LEN


CLIPS = {
    'ring': (lambda f: ring_pose(f), RING_N),
    'bite': (bite_pose, BITE_N),
    'bitten': (bitten_pose, BITE_N),
    'liftA': (lambda f: lift_pose(f, 'A'), LIFT_N),
    'liftB': (lambda f: lift_pose(f, 'B'), LIFT_N),
}


def pearl_svg(t):
    """The pearl they circle: cream, in a soft glow that pulses, a highlight (the game draws it between the
    layers). The glow is a gradient to nothing, pale at its heart: flat pale discs read grey on a dark desktop.
    Smaller than at first (r 28), so the far side of the ring and its head are not hidden behind it."""
    g = 0.5 + 0.5 * math.sin(2 * math.pi * t * 2)
    r = 50 + 6 * g
    return (f'<defs><radialGradient id="pearlglow"><stop offset="0" stop-color="#FFFBEA" stop-opacity="{0.85 + 0.1 * g:.2f}"/>'
            f'<stop offset="0.38" stop-color="#FFF1C2" stop-opacity="{0.5 + 0.12 * g:.2f}"/>'
            f'<stop offset="1" stop-color="#FFE3A0" stop-opacity="0"/></radialGradient></defs>'
            f'<circle cx="0" cy="0" r="{r:.1f}" fill="url(#pearlglow)"/>'
            f'<circle cx="0" cy="0" r="21" fill="#FFFAEE" stroke="{dragon_r5.OL}" stroke-width="2.8"/>'
            f'<circle cx="4" cy="6" r="13" fill="#FCEFCF" opacity="0.75"/>'
            f'<path d="M-11 -7 A13 13 0 0 1 3 -16" stroke="#FFFFFF" stroke-width="4.4" fill="none" stroke-linecap="round"/>'
            f'<path d="M-13 6 A15 15 0 0 0 7 14" stroke="#F6D776" stroke-width="2.6" fill="none" stroke-linecap="round" opacity="0.8"/>')


def layers(pose):
    return dict(pose, layer='far'), dict(pose, layer='near')


def preview(out_dir, name, poses_a, poses_b, pearl=True):
    """Compose A and B as the game will: A far, B far, the pearl, A near, B near."""
    from PIL import Image
    svgs = []
    for f, (pa, pb) in enumerate(zip(poses_a, poses_b)):
        fa, na = layers(pa)
        fb, nb = layers(pb)
        svgs.append((draw(OPTIONS['A'], fa), draw(OPTIONS['C'], fb), pearl_only(pa['camera'], f / RING_N) if pearl else None,
                     draw(OPTIONS['A'], na), draw(OPTIONS['C'], nb)))
    flat = []
    for f, group in enumerate(svgs):
        for j, s in enumerate(group):
            if s is not None:
                flat.append((f, j, write(out_dir, f'{name}-{f:02d}-{j}', s)))
    render([p for _, _, p in flat], 1.0)
    frames = {}
    for f, j, (_, png) in flat:
        frames.setdefault(f, []).append((j, png))
    ims = []
    for f in sorted(frames):
        base = None
        for j, png in sorted(frames[f]):
            im = Image.open(png).convert('RGBA')
            base = im if base is None else Image.alpha_composite(base, im)
        ims.append(base)
    bg = Image.new('RGBA', ims[0].size, (243, 230, 214, 255))
    gif = [Image.alpha_composite(bg, im).convert('P', palette=Image.ADAPTIVE) for im in ims]
    gif[0].save(out_dir + f'/_twin-{name}.gif', save_all=True, append_images=gif[1:], duration=80, loop=0, disposal=2)
    return ims


def draw(p, pose):
    M.QUEUE.extend(dict(q) for q in pose.get('_q', []))
    return dragon(p, pose)


def pearl_only(cam, t):
    """Just the pearl, at the ring's middle, in the same camera."""
    cs, camx, camy = cam
    W, H = dragon_r5.W, dragon_r5.H
    py = -(H0 * math.cos(TILT))
    return dragon_r5.svg(f'<g transform="translate({W / 2 + cs * (0 - camx):.1f} {H / 2 + cs * (py - camy):.1f}) scale({cs:.3f})">'
                         f'{pearl_svg(t)}</g>', W, H)


def build(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    print(f'ring radius {RR:.0f}')
    worst = 0.0
    seqs = {}
    for name, (fn, n) in CLIPS.items():
        poses = []
        for f in range(n):
            ps, bend, length = fn(f)
            if name.startswith('lift'):
                pass
            else:
                worst = max(worst, bend)
                if bend > M.MAX_BEND:
                    raise SystemExit(f'{name} frame {f}: a bone bends {bend:.0f} degrees')
                if abs(length / LEN - 1) > 0.02:
                    raise SystemExit(f'{name} frame {f}: stretched {length / LEN:.3f}')
            poses.append(ps)
        seqs[name] = poses
    M.QUEUE.clear()
    print(f'sharpest bend {worst:.0f} degrees (3D)')
    ring_b = [ring_pose(f, 0.5)[0] for f in range(RING_N)]
    preview(out_dir, 'ring', seqs['ring'], ring_b)
    preview(out_dir, 'bite', seqs['bite'], seqs['bitten'])
    M.QUEUE.clear()
    la = [lift_pose(f, 'A')[0] for f in range(LIFT_N)]
    lb = [lift_pose(f, 'B')[0] for f in range(LIFT_N)]
    lift_imgs = preview(out_dir, 'lift', la, lb, pearl=False)
    M.QUEUE.clear()


if __name__ == '__main__':
    build(HERE + '/out/dragon-motion')
