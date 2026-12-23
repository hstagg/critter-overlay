"""The hedgehog as a solid thing: a pose in, soft forms and quills out (rabhog_draw.py draws them).

It is the approved hedgehog (studio round 1, option G): a heart-shaped cream face with a widow's peak, round ears at its
edge, a halo of quills, paws on its tummy. The same body goes down on four legs, and rolls up: a spine that bends, a
coat of quills fixed to places on it, a hem that draws shut. Nothing is swapped for another drawing.

Pose terms are hedgehog_study.md's (3.0): trunk is the slope of the spine, round how far it is bent forward, B the brow
drawn down over the face, Q the quills from flat to raised, S the hem of the coat from loose to shut.

    python design/studio/hedgehog_model.py        -> out/hedgehog-3d/turnaround.png
"""
import copy
import math
import os
import random
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rabhog_draw as D
from rabhog_draw import Group, put, rgb
from rabhog_rig import Face, blush, cd, eye, heading, knee, lerp, mark, sd, shape, smooth, turn

HW = 156.0
OL = '#6B4A3A'
LOOKS = {
    'common': dict(coat='#7B5640', dark='#5E4030', light='#A98468', skin='#F9DDBF', skin_sh='#E8BF9C', feet='#7A5440', feet_sh='#5E4030', inner='#F4B3AA', nose='#3B2A2C'),
    'blonde': dict(coat='#C9A27A', dark='#A98060', light='#E6CBA8', skin='#F9DDBF', skin_sh='#E8BF9C', feet='#B08A64', feet_sh='#94704E', inner='#F4B3AA', nose='#3B2A2C'),
    'albino': dict(coat='#ECE5E0', dark='#CFC4BC', light='#FFFFFF', skin='#FBEEE6', skin_sh='#EBD3C8', feet='#E2D8D0', feet_sh='#C8BBB2', inner='#F4B3AA', nose='#3B2A2C', iris='#E06F8B'),
}
FACE = dict(open=1.0, happy=0.0, squeeze=0.0, look=[0.0, 0.0], jaw=0.0, nose=0.0)
POSE = dict(
    x=0.0, y=0.0, z=0.0, heading=0.0, tip=0.0, roll=0.0, spin_at=[0.0, 75.0],
    pelvis=[-8.0, 48.0, 0.0], trunk=78.0, round=25.0, sway=0.0,
    head=[30.0, 14.0, 0.0], yaw=0.0, pitch=0.0, tilt=0.0,              # the head's middle from the chest, level with the world
    B=0.0, Q=0.35, S=0.0, hood=1.0,
    hl=[34.0, 0.0, -29.0, 0.0], hr=[34.0, 0.0, 29.0, 0.0],
    fl=[50.0, 56.0, -31.0, 0.0], fr=[50.0, 56.0, 31.0, 0.0],
    ears=[0.0, 0.0], tuck=0.0, ball=0.0, face=dict(FACE))


def change(p, **kw):
    p = copy.deepcopy(p)
    for k, v in kw.items():
        if isinstance(v, dict):
            p[k].update(v)
        else:
            p[k] = v
    return p


SIT = change(POSE)
STAND = change(POSE, heading=90.0, pelvis=[-52.0, 76.0, 0.0], trunk=0.0, round=15.0, head=[44.0, -4.0, 0.0], pitch=-8.0, Q=0.30, hood=0.0,
               hl=[-52.0, 0.0, -30.0, 0.0], hr=[-52.0, 0.0, 30.0, 0.0], fl=[22.0, 0.0, -27.0, 0.0], fr=[22.0, 0.0, 27.0, 0.0])

BALL = change(POSE, heading=45.0, pelvis=[-6.0, 72.0, 0.0], trunk=60.0, round=200.0, head=[0.0, 0.0, 0.0], B=1.0, Q=1.0, S=1.0, hood=0.0, ball=1.0, tuck=1.0)

SPINE_L = 66.0
RADII = [46.0, 56.0, 60.0, 58.0, 54.0]
HEAD = np.array([50.0, 52.0, 77.0])


def spine(p):
    """Five places along the back, from pelvis to neck, and the way it runs at each, in its own axes."""
    a0 = p['trunk'] + p['round'] / 2
    pts, ang = [np.asarray(p['pelvis'], float)], []
    for i in range(5):
        ang.append(a0 - p['round'] * i / 4)
    for i in range(4):
        a = (ang[i] + ang[i + 1]) / 2
        pts.append(pts[-1] + SPINE_L / 4 * np.array([cd(a) * cd(p['sway']), sd(a), -sd(p['sway']) * cd(a)]))
    return np.array(pts), ang


def heart(x, y, B):
    """Inside the cream of the face, seen from the front: x across in half-widths, y up in half-heights."""
    x = np.abs(x)
    top = 0.60 + 0.36 * np.sin(np.clip(x / 0.92, 0, 1) * math.pi) ** 0.75 - 0.5 * np.clip((x - 0.55) / 0.45, 0, 1) ** 2
    brow = 0.72 - 0.30 * x * x                           # what the edge flattens to as it frowns
    k = min(1.0, B / 0.3)
    top = top + (brow - top) * k - 1.45 * max(0.0, B - 0.1)
    return (y < top) & (x < 0.97)


def _quills(n_rows, seed):
    """Fixed places on the coat of the body: (along the spine 0 rump to 1 neck, round it -1 to 1, a few random numbers)."""
    rnd = random.Random(seed)
    out = []
    for i in range(n_rows):
        t = -0.42 + 1.42 * i / (n_rows - 1)
        n = 11 if t > -0.2 else 8
        for j in range(n):
            v = (j + 0.5 * (i % 2) + 0.25) / n * 2 - 1
            out.append((t + rnd.uniform(-0.02, 0.02), v, rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.random()))
    return out


BODY_Q = _quills(10, 5)


def _head_quills(seed=8):
    """Places on the head's hood: angle round the face (0 the crown, + its right) and how far back from the face's edge."""
    rnd = random.Random(seed)
    out = []
    for i, (back, n) in enumerate([(-0.42, 11), (-0.18, 14), (0.06, 16), (0.3, 17), (0.55, 16), (0.82, 12)]):
        for j in range(n):
            a = ((j + 0.5 * (i % 2)) / (n - 1 + 0.5 * (i % 2)) * 2 - 1) * (128 if back > 0 else 92)
            out.append((a, back, rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.random()))
    return out


HEAD_Q = _head_quills()


def turn_between(A, B, t):
    """Part way from one set of axes to another, by the shortest turn."""
    M = A.T @ B
    a = math.acos(max(-1.0, min(1.0, (np.trace(M) - 1) / 2)))
    if a < 1e-4:
        return A
    v = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]) / (2 * math.sin(a) + 1e-9)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    a *= t
    return A @ (np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K)


def build(p, look='common'):
    look = LOOKS[look]
    B_ = heading(p['heading'])
    T = B_ @ turn(0, p['tip'], p['roll'])
    root = np.array([p['x'], p['y'], p['z']])
    piv = np.array([p['spin_at'][0], p['spin_at'][1], 0.0])

    def W(v):
        return root + B_ @ piv + T @ (np.asarray(v, float) - piv)
    pts, ang = spine(p)
    coat_c, dark, light = rgb(look['coat']), rgb(look['dark']), rgb(look['light'])
    skin_c, skin_s = rgb(look['skin']), rgb(look['skin_sh'])
    S_, Q, B = p['S'], p['Q'], p['B']
    vmax = lerp(lerp(112.0, 104.0, p['hood']), 172.0, S_)          # how far round the body the coat comes, degrees from the back

    radii = [lerp(r, 50.0, p['ball']) for r in RADII]
    body = Group('coat', look['coat'], 10.0, look['dark'])
    for q, a, r in zip(pts, ang, radii):
        body.add(W(q), (r, r * 0.97, r * 1.04), T @ turn(0, a, 0))
    P5 = np.array([W(q) for q in pts], np.float32)
    along = np.array([T @ np.array([cd(a), sd(a), 0]) for a in ang], np.float32)
    backs = np.array([T @ np.array([-sd(a), cd(a), 0]) for a in ang], np.float32)
    side = (T @ np.array([0, 0, 1.0])).astype(np.float32)

    # the head
    H = T @ turn(p['yaw'], p['pitch'], p['tilt'])
    hw = W(pts[-1] + np.asarray(p['head'], float))
    hood_r = np.array([lerp(50, 60, p['hood']), lerp(58, 82, p['hood']), lerp(80, 90, p['hood'])])
    hood_c = hw + H @ np.array([lerp(-20, -26, p['hood']), lerp(4, 0, p['hood']), 0])
    HA = H
    if p['ball'] > 0:                                    # rolled up, the hood is only the front end of the skin
        k = p['ball']
        hood_c = lerp(hood_c, W(pts[-1]), k)
        hood_r = lerp(hood_r, np.array([50.0, 50, 54]) , k)
        HA = turn_between(H, T @ turn(0, ang[-1], 0), k)
    body.add(hood_c, hood_r, HA)

    def paint_body(P, N, who, col, sh, lam):
        w = np.minimum(who, 4)
        d = P - P5[w]
        a = np.degrees(np.arctan2(np.abs(d @ side), (d * backs[w]).sum(1)))
        bare = (a > vmax) & (who < 5)
        put(col, sh, bare, skin_c, shade=skin_s)
    body.paint = paint_body

    # quills: root, the way it lies, how far it stands off the skin
    stand = np.interp(Q, [0, 0.35, 0.6, 1.0], [18, 36, 56, 78])
    cross = np.interp(Q, [0, 0.35, 0.6, 1.0], [3, 7, 13, 24])
    blades = []

    def quill(root, n, sweep, u1, u2, u3, L=43.0, half=9.5):
        s2 = sweep - (sweep @ n) * n
        s2 /= max(np.linalg.norm(s2), 1e-6)
        o = np.cross(n, s2)
        a = stand + u1 * cross * 0.6
        d = s2 * cd(a) + n * sd(a) + o * sd(cross * (u2 if Q < 0.8 else math.copysign(1, u2)))
        d /= np.linalg.norm(d)
        if d[2] > 0.72:                                  # pointing at us: it leans over a little, or it is only a dot
            d = d + (s2 - s2[2] * np.array([0, 0, 1.0])) * 1.1 * (d[2] - 0.72) / 0.28
            d /= np.linalg.norm(d)
        base = root - n * 5.0
        tip = base + d * L * (1 + 0.12 * u1)
        lit = float(n @ D.LIGHT)
        c = coat_c if lit > -0.15 else lerp(coat_c, dark, 0.55)
        tipc = light if u3 < 0.34 else c
        blades.append(np.concatenate([base, tip, [half, 1.5 * u2], c, tipc, lerp(c, dark, 0.8), [1.5]]))
    for t, v, u1, u2, u3 in BODY_Q:
        f = min(4.0, max(0.0, t * 4))
        i = min(3, int(f))
        k = f - i
        q = pts[i] * (1 - k) + pts[i + 1] * k
        a = ang[i] * (1 - k) + ang[i + 1] * k
        r = radii[i] * (1 - k) + radii[i + 1] * k
        A = turn(0, a, 0)
        th = v * (vmax - 4)
        if t < 0:                                        # over the rump: round the end of the body
            e = -t / 0.42 * 84
            n = -A[:, 0] * sd(e) + (A[:, 1] * cd(th) + A[:, 2] * sd(th)) * cd(e)
        else:
            n = A[:, 1] * cd(th) + A[:, 2] * sd(th)
        n = n / np.linalg.norm(n)
        sweep = -A[:, 0] + 0.25 * n + 0.35 * A[:, 2] * sd(th) - 0.25 * A[:, 1] * (1 - cd(th))
        quill(W(q + n * r), T @ n, T @ sweep, u1, u2, u3)
    for a, bk, u1, u2, u3 in HEAD_Q:
        # round the hood, from the face's edge to the nape
        lat = lerp(8, 88, bk) - 62 * B * min(1.0, 1 - bk) * max(0.0, cd(a)) ** 0.5
        n = np.array([sd(90 - lat) * 0 + -sd(lat), cd(lat) * cd(a), cd(lat) * sd(a)])
        at = hood_c + HA @ (hood_r * n)
        nn = n / hood_r
        nn = HA @ (nn / np.linalg.norm(nn))
        out = np.array([-0.75 - bk, cd(a), sd(a)])
        quill(at, nn, HA @ out, u1, u2, u3, L=45.0, half=10.5)
    body.blades = blades
    groups = [body]

    # the face
    fc = p['face']
    if p['tuck'] < 0.98:
        hd = Group('head', look['skin'], 7.0, look['skin_sh'])
        hd.add(hw, HEAD, H)
        hd.limb(hw + H @ np.array([26.0, -14.0, 0]), hw + H @ np.array([62.0, -12.0, 0]), 27, 11, up=H[:, 1], wide=(0.95, 1.1))   # the snout, a little turned up
        for sg in (-1, 1):
            hd.add(hw + H @ np.array([18.0, -20.0, sg * 34.0]), (32, 27, 36), H)
        F = Face(hw, H, HEAD + np.array([1.0, 0, 0]))
        away = math.degrees(math.atan2(math.hypot(H[0, 0], H[1, 0]), H[2, 0]))
        slide = smooth((away - 25) / 60)
        snout = Face(hw + H @ np.array([62.0, -12.0, 0]), H, (12, 11, 12))

        def paint(P, N, who, col, sh, lam):
            F.N = snout.N = N
            for sg in (-1, 1):
                far = (H @ np.array([0, 0, sg]))[2] < 0
                lon = 22.0 + (-4.0 if far else 20.0) * slide
                blush(P, col, sh, F, sg * 42, -20, 13, 7.5)
                eye(P, col, sh, F, sg * lon, 7.0, 10.5, 12.5, fc['open'], fc['happy'], fc['squeeze'], fc['look'], side=sg,
                    iris=rgb(look['iris']) if 'iris' in look else None)
            q = D.local(P, hw, H)
            mark(P, col, sh, snout, 0, -42, [(-9, 2.5), (-5, -1.5), (0, -3), (5, -1.5), (9, 2.5)], 2.8, OL)
            out = ~heart(q[:, 2] / HEAD[2], q[:, 1] / HEAD[1], B) & (q[:, 1] > -30) | (q[:, 0] < -24)
            put(col, sh, out, coat_c, shade=dark)
        hd.paint = paint
        groups.append(hd)
        ns = Group('nose', look['nose'], 1.0, look['nose'], ink=0.7)
        nz = hw + H @ np.array([71.0, -8.0 + 1.2 * fc['nose'], 0])
        ns.add(nz, (7.0, 6.2, 8.2 - 1.2 * fc['nose']), H)
        shine = (nz + np.array([-2.6, 3.4, 5.0])).astype(np.float32)
        ns.paint = lambda P, N, who, col, sh, lam: put(col, sh, ((P - shine) ** 2).sum(1) < 7.5, '#FFFFFF', 0.85, shade='#FFFFFF')
        groups.append(ns)
        for k, sg in ((0, -1), (1, 1)):
            e = Group('ear%d' % k, look['skin'], 1.0, look['skin_sh'])
            c = hw + H @ np.array([lerp(2, 0, p['hood']), 42.0, sg * lerp(60, 76, p['hood'])])
            A = H @ turn(-sg * 24, p['ears'][k] * 0.5, 0)
            e.add(c, (7, 19, 19), A)
            in_c, in_s = rgb(look['inner']), rgb(look['inner']) * 0.86

            def ep(P, N, who, col, sh, lam, c=c.astype(np.float32), A=A):
                q = D.local(P, c, A)
                put(col, sh, (q[:, 1] ** 2 + q[:, 2] ** 2 < 11.5 ** 2) & (N @ A[:, 0].astype(np.float32) > 0.2), in_c, shade=in_s)
            e.paint = ep
            groups.append(e)

    # legs: long ones, mostly up inside the coat
    if p['tuck'] < 0.6:
        for k, sg in (('hl', -1), ('hr', 1)):
            f = np.asarray(p[k][:3], float)
            g = Group('foot' + k, look['feet'], 2.0, look['feet_sh'])
            hip = pts[0] + np.array([4.0, -18.0, sg * 28.0])
            an = f + np.array([-8.0, 9.0, 0])
            kn, an2 = knee(hip, an, 34, 34, np.array([1.0, 0.2, sg * 0.4]))
            f = f + an2 - an
            FA = T @ turn(-sg * 14 * p['hood'], p[k][3], 0)
            g.limb(W(kn), W(an2), 11, 9)
            g.add(W(f + np.array([3.0, 8.0, 0])), (17, 8.0, 13), FA)
            groups.append(g)
        for k, sg in (('fl', -1), ('fr', 1)):
            f = np.asarray(p[k][:3], float)
            up = smooth((f[1] - 20) / 25)                 # a paw held up is cream, a foot on the ground dark
            c = np.array([int(v) for v in lerp(rgb(look['feet']), skin_c, up)])
            cs = np.array([int(v) for v in lerp(rgb(look['feet_sh']), skin_s, up)])
            g = Group('paw' + k, '#%02X%02X%02X' % tuple(c), 2.0, '#%02X%02X%02X' % tuple(cs))
            sh_ = pts[3] + np.array([10.0, -16.0, sg * 34.0])
            an = f + np.array([-5.0, 8.0, 0])
            el, an2 = knee(sh_, an, 32, 32, np.array([-0.4, -1.0, sg * 0.5]))
            f = f + an2 - an
            g.limb(W(lerp(el, an2, 0.45)), W(an2), 9.5, 9)
            g.add(W(f + np.array([2.0, 8.0, 0])), (12, 9.5, 12.5), T @ turn(0, p[k][3], 0))
            groups.append(g)
    return groups, dict(head=hw, axes=H, body=W(pts[2]))


BOX = (-150.0, 262.0, 150.0, -30.0)


def still(p, look='common', px=1.0, ss=2, box=BOX):
    return Image.fromarray(D.picture(build(p, look)[0], box, px, ss))


def row(ps, path, cols=4, **kw):
    ims = [still(q, **kw) for q in ps]
    w, h = ims[0].size
    s = Image.new('RGB', (cols * w, math.ceil(len(ims) / cols) * h), (243, 230, 214))
    for i, im in enumerate(ims):
        s.paste(im, (i % cols * w, i // cols * h), im)
    s.save(path)


if __name__ == '__main__':
    out = os.path.join(D.HERE, 'out', 'hedgehog-3d')
    row([change(SIT, heading=h) for h in (0, 45, 90, 180)] + [change(STAND, heading=h) for h in (0, 45, 90, 180)] + [change(BALL, heading=h) for h in (0, 45, 90, 180)], os.path.join(out, 'turnaround.png'))
