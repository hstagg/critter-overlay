"""The rabbit as a solid thing: a pose in, soft forms out (rabhog_draw.py draws them).

It is today's rabbit: the same wide round head on a small body, tall pink-lined ears, dot eyes, a tiny W of a mouth and
a white scut. What is new is that it is one body seen from anywhere: a spine from rump to chest, thighs that fold over
long flat hind feet, forelegs that reach for the ground, a head that carries its own face.

A pose is a dict (POSE holds every key, at rest sitting). Places are the critter's own axes (f, u, r), from the
point on the ground between its feet. Angles are degrees.

    python design/studio/rabbit_model.py          -> out/rabbit-3d/turnaround.png (eight directions)
"""
import copy
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rabhog_draw as D
from rabhog_draw import Group, rgb, put
from rabhog_rig import (BLUSH, NOSE, Face, blush, cd, eye, heading, keys, knee, lerp, mark, sd, shape, smooth, turn)

HEAD = np.array([62.0, 62.0, 78.0])          # half its length, height and width
OL = '#6B4A3A'
LOOKS = {
    'common': dict(fur='#FBF4EC', shade='#E8D8CC', inner='#F7B8C0', inner_sh='#E89CA8', tail='#FFFFFF', tail_sh='#E9DFD8', nose='#E7837F'),
    'dutch': dict(fur='#FBF4EC', shade='#E8D8CC', inner='#F7B8C0', inner_sh='#E89CA8', tail='#FFFFFF', tail_sh='#E9DFD8', nose='#E7837F',
                  patch='#4E4650', patch_sh='#3B3440'),
    'lop': dict(fur='#FBF4EC', shade='#E8D8CC', inner='#F7B8C0', inner_sh='#E89CA8', tail='#FFFFFF', tail_sh='#E9DFD8', nose='#E7837F', lop=1),
}

EAR_W = [(0, 11), (0.2, 15.2), (0.4, 18.0), (0.58, 19.0), (0.76, 17.6), (0.9, 14.2), (1.0, 10.5)]     # half its width, up its length
EAR = dict(back=6.0, out=9.0, bend=8.0, twist=0.0, curl=0.0)       # lean back, lean out, curve back along it, open outwards
FACE = dict(open=1.0, happy=0.0, squeeze=0.0, look=[0.0, 0.0], jaw=0.0, nose=0.0, tongue=0.0, puff=0.0)
POSE = dict(
    x=0.0, y=0.0, z=0.0, heading=90.0, tip=0.0, roll=0.0, spin_at=[0.0, 50.0],   # the whole of it: place, turn, and tumbling about spin_at
    pelvis=[-16.0, 42.0, 0.0], spine=38.0, len=36.0, sway=0.0, fat=1.0, hunch=50.0,
    head=[14.0, 58.0, 0.0], yaw=0.0, pitch=0.0, tilt=0.0,           # the head from the chest; its turn is its own, not the body's
    hl=[14.0, 0.0, -37.0, 0.0], hr=[14.0, 0.0, 37.0, 0.0],            # hind feet: the middle of the sole, and its tilt (+ toes up)
    fl=[34.0, 0.0, -15.0, 0.0], fr=[34.0, 0.0, 15.0, 0.0],          # fore paws
    ear_l=dict(EAR), ear_r=dict(EAR), face=dict(FACE),
    tail=[0.0, 0.0],                                                # lift, wag
)


def pose(**kw):
    p = copy.deepcopy(POSE)
    return change(p, **kw)


def change(p, **kw):
    p = copy.deepcopy(p)
    for k, v in kw.items():
        if k == 'ears':
            for e in ('ear_l', 'ear_r'):
                p[e].update(v)
        elif isinstance(v, dict):
            p[k].update(v)
        else:
            p[k] = v
    return p


# --- the poses everything starts from and comes back to ----------------------------------------------
SIT = pose()


def body_axes(p):
    B = heading(p['heading'])
    return B @ turn(0, p['tip'], p['roll'])


def skeleton(p):
    """Every joint in the world."""
    B = heading(p['heading'])
    T = B @ turn(0, p['tip'], p['roll'])
    root = np.array([p['x'], p['y'], p['z']])
    piv = np.array([p['spin_at'][0], p['spin_at'][1], 0.0])

    def W(v):
        return root + B @ piv + T @ (np.asarray(v, float) - piv)
    sp, L = p['spine'], p['len']
    along = np.array([cd(sp) * cd(p['sway']), sd(sp), -sd(p['sway']) * cd(sp)])
    pel = np.asarray(p['pelvis'], float)
    chest = pel + along * L
    head = chest + np.asarray(p['head'], float)
    return dict(W=W, T=T, B=B, pel=pel, chest=chest, head=head, along=along)


def ear(g, look, S, H, e, side, lop):
    """One ear, a leaf curved along its length: forms down it, pink on the face that opens forward."""
    root = np.array([-4.0, 50.0, side * 27.0])
    n, L = 15, 80.0
    P = S['W'](S['head'] + 0) * 0 + S['hw'] + H @ root
    back, out = e['back'], e['out']
    tw = e['twist'] * side
    pts, w = [P], []
    axes = []
    for i in range(n):
        t = i / (n - 1)
        a = back + e['bend'] * t * 1.6 + e['curl'] * t * t * 2
        o = (out + (e.get('flop', 0.0)) * smooth(t * 2.2)) * side
        # up the ear, in the head's axes: leaning back by a, out by o
        d = np.array([-sd(a) * cd(o), cd(a) * cd(o), sd(o)])
        fwd = np.array([cd(a), sd(a), 0.0])
        fwd = fwd * cd(tw) + np.cross(d, fwd) * -sd(tw) * -1
        fwd = fwd - (fwd @ d) * d
        fwd /= np.linalg.norm(fwd)
        ax = H @ np.stack([d, fwd, np.cross(d, fwd)], 1)
        axes.append(ax)
        if i:
            pts.append(pts[-1] + H @ d * (L / (n - 1)))
        w.append(keys(t, EAR_W))
    for i in range(n - 1):                         # a chain of flat tapering pieces: each axis 2 is across the ear
        g.limb(pts[i], pts[i + 1], w[i], w[i + 1], up=axes[i][:, 1], wide=(0.32, 1.0))
    pts, axes = np.array(pts, np.float32), np.array(axes, np.float32)
    in_c, in_s = rgb(look['inner']), rgb(look['inner_sh'])
    pt = look.get('patch')

    def paint(P, N, who, col, sh, lam):
        if pt:
            put(col, sh, np.ones(len(P), bool), pt, shade=look['patch_sh'])
        d = P - pts[who]
        A = axes[who]
        up = (d * A[:, :, 0]).sum(1) / (L / (n - 1)) + who
        across = (d * A[:, :, 2]).sum(1)
        front = (N * A[:, :, 1]).sum(1)
        half = np.interp(up, np.arange(n), np.array(w)) - 6.6
        m = (front > 0.1) & (np.abs(across) < half * np.clip((n - 1.6 - up) / 4.5, 0, 1) ** 0.5) & (up > 1.2)
        put(col, sh, m, in_c, shade=in_s)
    g.paint = paint
    return pts


def build(p, look='common', wear=None):
    """(groups, record): the forms, and where the head, body and feet are."""
    look = LOOKS[look]
    S = skeleton(p)
    W, T = S['W'], S['T']
    fur, shd = look['fur'], look['shade']
    pel, chest = W(S['pel']), W(S['chest'])
    st = math.sqrt(36.0 / max(p['len'], 12.0)) ** 0.6 * p['fat']
    al = T @ S['along']
    ax = D.frame_of(al, T @ np.array([0, 1.0, 0]) if abs(S['along'][1]) < 0.95 else T @ np.array([-1.0, 0, 0]))
    body = Group('body', fur, 9.0, shd, soft=True)
    body.add(pel, np.array([43, 41, 46]) * st, ax)
    body.add((pel + chest) / 2 + al * 2 + ax[:, 1] * (p['hunch'] * 0.2 - 8), np.array([38, 37, 41]) * st, ax)
    body.add(chest, np.array([33, 34, 37]) * st, ax)
    groups = [body]
    pt = look.get('patch')
    if pt:                                         # the Dutch saddle: from the waist back, but not the feet
        mid = (pel * 0.75 + chest * 0.25).astype(np.float32)

        def paint(P, N, who, col, sh, lam):
            put(col, sh, (P - mid) @ al.astype(np.float32) < 0, pt, shade=look['patch_sh'])
        body.paint = paint
    feet = {}
    # hind legs: a big thigh lying on the flank, and a long flat foot under it
    for k, sg in (('hl', -1), ('hr', 1)):
        f = np.asarray(p[k][:3], float)
        tilt = p[k][3]
        hip = S['pel'] + S['along'] * 2 + np.array([0, -1.0, sg * 26.0])
        fa = turn(0, tilt, 0)                       # the foot's own axes
        heel = f + fa @ np.array([-17.0, 9.0, 0])
        kn, heel2 = knee(hip, heel, 30, 34, np.array([1.0, 0.45, sg * 0.35]))
        shift = heel2 - heel
        f = f + shift
        th = Group('thigh' + k, fur, 8.0, shd, soft=True)
        c = hip * 0.55 + kn * 0.45
        d = kn - hip
        th.add(W(c + np.array([0, 0, sg * 3.0])), np.array([28, 24, 12.5]) * p['fat'], T @ D.frame_of(d + np.array([0.01, 0, 0]), (0, 1, 0)))
        th.limb(W(kn + np.array([0, 0, -sg * 2.0])), W(heel2 + np.array([0, 1.0, -sg * 5.0])), 12.5, 7.5, up=T @ np.array([0, 0, 1.0]))
        if pt:
            q = W(kn * 0.4 + heel2 * 0.6).astype(np.float32)
            up = (T @ (kn - heel2)).astype(np.float32)
            th.paint = lambda P, N, who, col, sh, lam, q=q, up=up: put(col, sh, (P - q) @ up > 0, pt, shade=look['patch_sh'])
        groups.append(th)
        ft = Group('foot' + k, fur, 3.0, shd, cls='foot' + k)
        FA = T @ fa
        ft.add(W(f + fa @ np.array([-10.0, 8.0, 0])), (15, 7.0, 9), FA)
        ft.add(W(f + fa @ np.array([9.0, 7.6, 0])), (19, 7.0, 11.5), FA)
        toe = W(f + fa @ np.array([28.0, 8, 0]))
        ft.paint = _toes(toe, FA, 12)
        groups.append(ft)
        feet[k] = W(f)
    # fore legs
    for k, sg in (('fl', -1), ('fr', 1)):
        f = np.asarray(p[k][:3], float)
        sh_ = S['chest'] + S['along'] * 4 + np.array([-2.0, -12.0, sg * 17.0])
        wr = f + turn(0, p[k][3], 0) @ np.array([-3.0, 10.0, 0])
        el, wr2 = knee(sh_, wr, 24, 24, np.array([-1.0, -0.2, sg * 0.3]))
        f = f + wr2 - wr
        g = Group('arm' + k, fur, 3.0, shd, soft=True, cls='arm' + k)
        g.limb(W(sh_), W(el), 11, 9.5)
        g.limb(W(el), W(wr2), 9.5, 8.0)
        FA = T @ turn(0, p[k][3], 0)
        g.add(W(f + turn(0, p[k][3], 0) @ np.array([3.0, 7.8, 0])), (13, 7.8, 11), FA)
        g.paint = _toes(W(f + turn(0, p[k][3], 0) @ np.array([15.0, 8, 0])), FA, 11)
        groups.append(g)
        feet[k] = W(f)
    # the scut
    lift, wag = p['tail']
    rear = -S['along'] * 34 + np.array([0, 9.0 + 0.35 * lift, 0.5 * wag])
    tl = Group('tail', look['tail'], 5.0, look['tail_sh'])
    TA = T @ turn(wag, lift, 0)
    tl.add(W(S['pel'] + rear), (15, 15, 15), TA).add(W(S['pel'] + rear + np.array([-3.0, 6, 0])), (11, 11, 11), TA)
    groups.append(tl)
    # the head
    H = T @ turn(p['yaw'], p['pitch'], p['tilt'])
    hw = W(S['head'])
    S['hw'] = hw
    fc = p['face']
    hd = Group('head', fur, 7.0, shd)
    hd.add(hw, HEAD, H)
    hd.add(hw + H @ np.array([49.0, -20.0, 0]), (22, 17 + 1.5 * fc['jaw'], 27), H)                  # the muzzle
    for sg in (-1, 1):
        hd.add(hw + H @ np.array([24.0, -24.0, sg * 34.0]), (32, 27, 34 + 4 * fc['puff']), H)        # cheeks
    F = Face(hw, H, HEAD + np.array([1.0, 0, 0]))
    away = math.degrees(math.atan2(math.hypot(H[0, 0], H[1, 0]), H[2, 0]))                          # how far the face is turned from us
    slide = smooth((away - 25) / 60)
    n = (1.0 + 0.16 * fc['nose'], 1.0 - 0.22 * fc['nose'])

    F2 = Face(hw + H @ np.array([49.0, -20.0, 0]), H, (22.5, 17.5, 27.5))

    def paint(P, N, who, col, sh, lam):
        F.N = F2.N = N
        if pt:                                     # the two dark patches, one over each eye, a white blaze between
            for sg in (-1, 1):
                q = D.local(P, hw, H)
                m = (((q[:, 1] - 8) / 56) ** 2 + ((q[:, 2] * sg - 52) / 35) ** 2 < 1)
                back = (q[:, 0] < 6) & (q[:, 2] * sg > 4) & (q[:, 1] > -34)
                put(col, sh, m | back, pt, shade=look['patch_sh'])
        for sg in (-1, 1):
            far = (H @ np.array([0, 0, sg]))[2] < 0
            lon = 21.5 + (-3.0 if far else 25.0) * slide
            shape(P, col, sh, F, sg * 44, -23, lambda a, b: (a / 14) ** 2 + (b / 7.5) ** 2 < 1, tint(col, look), shade='#EBB0AA')
            eye(P, col, sh, F, sg * lon, 1.0, 13.0, 16.0, fc['open'], fc['happy'], fc['squeeze'], fc['look'], side=sg)
        j = fc['jaw']
        if j > 0.03:
            shape(P, col, sh, F2, 0, -18, lambda a, b: (a / (6 + 2.5 * j)) ** 2 + ((b + 3 + 5 * j) / (1 + 9.5 * j)) ** 2 < 1, '#8E4A4C', shade='#7A3E42')
            shape(P, col, sh, F2, 0, -18, lambda a, b: (a / (4.5 + 1.5 * j)) ** 2 + ((b + 5 + 10 * j) / (0.5 + 4.5 * j)) ** 2 < 1, '#F08F93', shade='#E07C82')
        mark(P, col, sh, F2, 0, -18, [(-8, -1.5), (-6, -4), (-3.5, -4.4), (0, -0.5), (3.5, -4.4), (6, -4), (8, -1.5)], 3.0, OL)
    hd.paint = paint
    ns = Group('nose', look['nose'], 1.2, look['nose'], ink=0.5)
    nz = hw + H @ np.array([69.0, -11.5 + 0.9 * fc['nose'], 0])
    for sg in (-1, 1):
        ns.add(nz + H @ np.array([-1.0, 1.0, sg * 3.6 * n[0]]), np.array([4.0, 3.4 * n[1], 4.4 * n[0]]), H)
    ns.add(nz + H @ np.array([-0.5, -2.2 * n[1], 0]), (3.8, 3.8 * n[1], 3.6), H)
    groups.append(ns)
    ears = []
    for k, sg in (('ear_l', -1), ('ear_r', 1)):
        g = Group(k, fur, 0.35, shd)
        ears.append(ear(g, look, S, H, p[k], sg, look.get('lop')))
        groups.append(g)
    groups.append(hd)
    rec = dict(head=hw, axes=H, radii=HEAD, body=(pel + chest) / 2, feet=feet, ears=ears)
    return groups, rec


def tint(col, look):
    return '#F8C8C4' if not look.get('patch') else '#C98E90'


def _toes(at, ax, wide):
    at, ax = np.asarray(at, np.float32), np.asarray(ax, np.float32)
    dark = rgb(OL)

    def paint(P, N, who, col, sh, lam):
        q = (P - at) @ ax
        for r in (-0.3, 0.3):
            m = (np.abs(q[:, 2] - r * wide) < 1.2) & (q[:, 0] > -9) & (q[:, 1] < 1.0) & (N @ ax[:, 0] > 0.2)
            put(col, sh, m, dark, 0.8, shade=dark)
    return paint


BOX = (-130.0, 280.0, 130.0, -20.0)


def still(p, look='common', px=1.2, ss=2, box=BOX):
    return Image.fromarray(D.picture(build(p, look)[0], box, px, ss))


if __name__ == '__main__':
    out = os.path.join(D.HERE, 'out', 'rabbit-3d')
    ims = [still(change(SIT, heading=h)) for h in (0, 45, 90, 135, 180, 225, 270, 315)]
    w, h = ims[0].size
    s = Image.new('RGB', (4 * w, 2 * h), (243, 230, 214))
    for i, im in enumerate(ims):
        s.paste(im, (i % 4 * w, i // 4 * h), im)
    s.save(os.path.join(out, 'turnaround.png'))
