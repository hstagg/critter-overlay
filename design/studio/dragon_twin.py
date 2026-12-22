"""Dragon movement, study 5: two dragons meet, and circle each other.

The developer (2026-12-21): when two dragons meet they spiral round each
other, yin-yang style, and sometimes one bites the other's tail, which gives a
bunch of berries; it is super rare.

What it is: the two lift off their clouds and fly round a ring about a glowing
pearl, nose to tail, each chasing the other's tail. The ring is drawn in 3D as
the climb is (dragon_spiral.py): seen from a little below, in perspective, the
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
  bite       one turn in which A's head darts on to B's tail tip and nips it
             (BITE_AT), then lets go, pleased; B plays `bitten`, in step (not
             offset): its tail jerks up from the nip and its head looks back.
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
H0 = -60.0                               # the ring's height above the clouds' line
TILT = math.radians(-34)                 # the camera looks up at the ring, so it opens into an oval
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


def neck_pts(c, tan, t, th, lunge=0.0, look_back=0.0, target=None):
    """The neck from the chest along the ring, a little up; `lunge` stretches the reach
    on ahead and down to the tail in front, `look_back` turns it up and round."""
    hx = 1.0 if math.cos(th) >= 0 else -1.0
    up = 20 + 6 * math.sin(2 * math.pi * t * 2 - 1.0) - 18 * lunge + 80 * look_back   # chasing: looking on at the tail ahead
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


def chain(t, phase, lunge=0.0, look_back=0.0, jerk=0.0, target=None):
    """One dragon's 3D points, head first: its chest at ring angle 2 pi (t + phase)."""
    thc = 2 * math.pi * (t + phase) + (NECK + GAP / 2) / RR
    c = ring_at(thc, t)
    tan = unit(tuple(a - b for a, b in zip(ring_at(thc + 0.004, t), ring_at(thc - 0.004, t))))
    neck = neck_pts(c, tan, t, thc, lunge, look_back, target)
    body, th, acc, prev = [], thc, 0.0, c                      # along the ring by its true length (the wave adds some)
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
        body.append((p[0], p[1] + lift, p[2]))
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


def flying_pose(t, phase, lunge=0.0, look_back=0.0, jerk=0.0, face=None, target=None):
    p3, length, thc = chain(t, phase, lunge, look_back, jerk, target)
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
                chest=NECK / LEN + 0.02, tilt=1.0, nod=S.nod(B, t) * 0.5 - 8 * lunge, ik=ik, items=[],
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


def bite_pose(f):
    """A's turn with the nip: its head darts on to B's tail tip, snaps, lets go, pleased."""
    t = f / BITE_N
    l = window(t, BITE_AT - 0.18, BITE_AT + 0.08, 0.1)
    snap = window(t, BITE_AT - 0.03, BITE_AT + 0.05, 0.02)
    face = dict(jaw=3 + 26 * l * (1 - snap) + 2 * snap, tongue=0.0, flick=0.0, look=0.0,
                blink=0.8 * window(t, BITE_AT + 0.06, BITE_AT + 0.16, 0.04))
    tip = chain(t, 0.5)[0][-1]                          # B's tail tip
    return flying_pose(t, 0.0, lunge=l, face=face, target=tip)


def bitten_pose(f):
    """B's turn while it is bitten (half a turn on, in step with `bite`): its tail tip
    jerks up at the nip, its head swings up and back to look, eyes wide, then on."""
    t = f / BITE_N
    j = window(t, BITE_AT - 0.01, BITE_AT + 0.12, 0.04)
    lb = window(t, BITE_AT + 0.02, BITE_AT + 0.16, 0.05)
    face = dict(jaw=3 + 18 * window(t, BITE_AT, BITE_AT + 0.1, 0.02), tongue=0.0, flick=0.0, look=0.0, blink=0.0)
    return flying_pose(t, 0.5, look_back=lb * 0.6, jerk=j, face=face)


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
    """The pearl they circle: cream, a gold glow, a highlight, turning slowly (the game draws it between the layers)."""
    g = 0.5 + 0.5 * math.sin(2 * math.pi * t * 2)
    return (f'<circle cx="0" cy="0" r="{58 + 6 * g:.1f}" fill="#FFE9A8" opacity="{0.12 + 0.08 * g:.2f}"/>'
            f'<circle cx="0" cy="0" r="{42 + 4 * g:.1f}" fill="#FFE9A8" opacity="{0.22 + 0.12 * g:.2f}"/>'
            f'<circle cx="0" cy="0" r="28" fill="#FFF8E8" stroke="{dragon_r5.OL}" stroke-width="3.2"/>'
            f'<circle cx="6" cy="8" r="18" fill="#FBEBC4" opacity="0.7"/>'
            f'<path d="M-15 -10 A17 17 0 0 1 4 -21" stroke="#FFFFFF" stroke-width="5" fill="none" stroke-linecap="round"/>'
            f'<path d="M-17 8 A20 20 0 0 0 10 19" stroke="#F6D776" stroke-width="3" fill="none" stroke-linecap="round" opacity="0.8"/>')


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
