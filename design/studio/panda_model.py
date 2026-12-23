"""The panda as a solid thing: one model for every view and pose.

It is today's panda (studio round 3, option 1): the same face, ears, patches, blush, pink pads, black legs and shoulder
band, in the same sizes, given a back, a side and a weight. pose() fills in what a pose leaves out; build() turns one
into solids and paint. Angles in degrees, lengths in the rig's units, ground at y = 0.

Directions in a pose are the panda's own: x to its left, y up, z the way it faces. `yaw` is how it is turned to us:
0 facing us, 90 facing left (the way the art is drawn), 180 facing away.
"""
import math

import numpy as np

import panda_solid as S
from panda_solid import Group, Names, heading, local, oval, reach, rgb, rx, ry, rz, stroke, curve, mix, unit

RX, RY, RZ = 72.0, 60.0, 60.0                         # the head
EAR = 19.0
ER = 10.54                                            # the eye
N = Names(['white', 'black', 'muzzle', 'pad', 'blush', 'blush_b', 'eye', 'shine', 'ring', 'nose', 'line', 'mouth', 'tongue',
           'lid', 'claw', 'leaf', 'leaf2', 'stem', 'stem2'])
COMMON = dict(white='#FFFDF8', black='#3B3437', muzzle='#F5EFE6')
VERSIONS = {'': COMMON, 'bamboo': COMMON, 'brown': dict(white='#FBF4E8', black='#7A5A45', muzzle='#F3E6D2')}
OL = '#6B4A3A'
EYE = '#2B2330'


def palette(version=''):
    c = VERSIONS[version]
    w, b, m = c['white'], c['black'], c['muzzle']
    lit = dict(white=rgb(w), black=rgb(b), muzzle=rgb(m), pad=rgb('#F4A9A8'), blush=mix(w, '#F59C9C', 0.55), blush_b=mix(b, '#F59C9C', 0.5),
               eye=rgb(EYE), shine=rgb('#FFFFFF'), ring=mix(b, '#FFFFFF', 0.92), nose=rgb('#3B3437' if version != 'brown' else '#5E4334'), line=rgb(OL),
               mouth=rgb('#A8504E'), tongue=rgb('#F08C8C'), lid=rgb('#FFFFFF'), claw=mix(b, '#FFFFFF', 0.45),
               leaf=rgb('#A9D873'), leaf2=rgb('#8CC45C'), stem=rgb('#9CCB6B'), stem2=rgb('#6E9F45'))
    dk = {k: v * np.array([0.90, 0.88, 0.90], np.float32) for k, v in lit.items()}
    dk['white'] = rgb(w) * np.array([0.94, 0.91, 0.895], np.float32)
    dk['black'] = rgb(b) * np.array([0.88, 0.86, 0.90], np.float32)
    for k in ('eye', 'shine', 'ring', 'lid', 'line'):
        dk[k] = lit[k]
    return np.stack([lit[n] for n in N.names]).astype(np.float32), np.stack([dk[n] for n in N.names]).astype(np.float32), rgb(OL)


BASE = dict(
    yaw=90.0,
    at=(0.0, 62.0, -29.0),                            # the hips' middle
    spine=(0.0, 0.0), bend=0.0, twist=0.0, roll=0.0,  # pitch at the hips and at the chest (0 level, 90 upright); bend sideways; chest turned about the spine; the whole rolled
    stretch=1.0, fat=1.0, wide=1.0, sag=0.0,                    # the spine's length, its girth, and how far the belly hangs
    neck=(0.0, 50.0, 34.0),                           # chest to the head's middle
    head=(0.0, 0.0, 0.0),                             # turn (to its left), nod (down), tilt (to its left)
    fl=(25.0, 0.0, 30.0), fr=(-25.0, 0.0, 30.0),      # front paws: places on the ground under it
    hl=(27.0, 0.0, -32.0), hr=(-27.0, 0.0, -32.0),    # hind feet
    flp=(0.0, -14.0), frp=(0.0, -14.0),               # each paw's pitch (toes up) and turn (+ outwards)
    hlp=(0.0, 4.0), hrp=(0.0, 4.0),
    body=0.0,                                         # 1: feet are placed from the body, not the ground (rolling, held)
    elbow=(0.5, -0.4, -1.0), knee=(0.75, 0.3, 1.0),   # which way they bend
    ears=(0.0, 0.0), eyes=1.0, happy=0.0, look=(0.0, 0.0), mouth=0.0, dizzy=None, lids=0.0,
    squash=1.0, puff=1.0,
)


def pose(**k):
    p = dict(BASE)
    p.update(k)
    return p


def seg(yaw, pitch, bend=0.0, twist=0.0):
    """Axes of a length of the back: left, the back's own up, along it (forwards)."""
    return heading(yaw) @ ry(bend) @ rx(-pitch) @ rz(twist)


def build(p, version='', wear=None):
    H = heading(p['yaw'])
    roll = rz(p['roll'])
    HR = H @ roll
    hips = H @ np.asarray(p['at'], float)
    a0, a1 = p['spine']
    B0 = HR @ rx(-a0)
    Bm = HR @ ry(p['bend'] * 0.5) @ rx(-(a0 + a1) / 2) @ rz(p['twist'] * 0.5)
    B1 = HR @ ry(p['bend']) @ rx(-a1) @ rz(p['twist'])
    L = 29.0 * p['stretch']
    g_ = p['fat'] / math.sqrt(p['stretch'])
    wd = p['wide']
    d0, d1 = (B0 @ [0, 0, 1.0]) * 0.5 + (Bm @ [0, 0, 1.0]) * 0.5, (Bm @ [0, 0, 1.0]) * 0.5 + (B1 @ [0, 0, 1.0]) * 0.5
    belly = hips + d0 * L + Bm @ [0, -p['sag'], 0]
    chest = hips + d0 * L + d1 * L
    neck = H @ roll @ np.asarray(p['neck'], float)
    hc = chest + neck
    ht, hn, hl = p['head']
    HD = HR @ ry(ht) @ rx(hn - 7.0) @ rz(-hl)        # it looks up at us a little: the camera is above it

    # --- the body and all four legs, one skin
    rec = {}

    def paint_body(P, lab, al, nrm):
        q = local(P, chest, B1)
        c = np.full(len(P), N['white'], np.int16)
        ang = np.degrees(np.arctan2(np.abs(q[:, 0]), q[:, 1]))        # 0 along the back, 180 under
        back = -22 + 5 * np.cos(np.radians(ang))
        c[(q[:, 2] > back) & (q[:, 2] < 21) & (ang < 128) & (lab == 0)] = N['black']
        c[(lab >= 1) & (lab <= 4)] = N['black']
        for i, (fc, fR, hind) in feet.items():
            m = lab == i + 4
            if m.any():
                c[m] = foot_paint(local(P[m], fc, fR), hind)
        return c

    body = Group('body', paint_body, gap=2.4)
    body.ball(hips, (48 * g_ * wd, 45 * g_, 43), B0, 0, 0)
    body.ball(belly, (49 * g_ * wd, 46 * g_, 42), Bm, 14, 0)
    body.ball(chest, (43 * g_ * (1 + (wd - 1) * 0.55), 43 * g_, 38), B1, 14, 0)
    body.rod(chest + B1 @ [0, 2, 8], hc - HD @ [0, 6, 12], 35, 32, 12, 0)
    feet = {}

    def limb(i, joint, foot, fp, l1, l2, r, pole, hind, side):
        fp0 = fp[0]
        world = H @ np.asarray(foot, float)
        held = joint + (B0 if hind else B1) @ (np.asarray(foot, float))
        f = world * (1 - p['body']) + held * p['body']
        frame = (H if p['body'] < 0.5 else (B0 if hind else B1)) @ ry(fp[1] * side) @ rx(-fp0)
        ankle = f + frame @ ([0, 15, -8] if hind else [0, 10, -4])
        kn, ankle = reach(joint, ankle, l1, l2, HR @ (np.asarray(pole) * [side, 1, 1]))
        f = ankle - frame @ ([0, 15, -8] if hind else [0, 10, -4])
        ctr = f + frame @ ([0, 11, 2] if hind else [0, 10.5, 3])
        body.rod(joint, kn, r[0], r[1], 9, i)
        body.rod(kn, ankle, r[1], r[2], 8, i)
        body.ball(ctr, (22, 12, 21.5) if hind else (17.5, 11, 18.5), frame, 4, i + 4)
        feet[i] = (ctr, frame, hind)
        return kn

    for i, nm, sd in ((1, 'hl', 1), (2, 'hr', -1)):
        hip = hips + B0 @ [sd * (25 + 48 * (wd - 1) * 0.55) * g_, -9, 4]
        body.ball(hips + B0 @ [sd * (29 + 48 * (wd - 1) * 0.55) * g_, -10, 4], (21, 29, 27), B0, 8, i)
        limb(i, hip, p[nm], p[nm + 'p'], 25, 24, (23, 18, 14), p['knee'], True, sd)
    for i, nm, sd in ((3, 'fl', 1), (4, 'fr', -1)):
        sh = chest + B1 @ [sd * (27 + 18 * (wd - 1)) * g_, -4, 6]
        limb(i, sh, p[nm], p[nm + 'p'], 27, 26, (20, 16.5, 15), p['elbow'], False, sd)

    tail = Group('tail', lambda P, *a: np.full(len(P), N['white'], np.int16), gap=2.0, line=1)
    tail.ball(hips + B0 @ [0, 13, -43], (10, 11, 10), B0)

    # --- the head
    view = math.degrees(math.atan2(*(HD.T @ (S.rx(S.PITCH).T @ [0, 0, 1.0]))[[0, 2]]))    # where we are, seen from it: 0 in front, + on its left
    head = Group('head', lambda P, lab, al, nrm: paint_head(local(P, hc, HD), lab, p, view, version), gap=2.0, line=1)
    j = p['squash']
    head.ball(hc, (RX / math.sqrt(j), RY * j, RZ / math.sqrt(j)), HD, 0, 0)
    head.ball(hc + HD @ [0, -RY * 0.40, RZ * 0.74], (24, 17 + 2 * p['mouth'], 24), HD, 12, 1)
    nose = Group('nose', lambda P, lab, al, nrm: np.where(((local(P, hc + HD @ [-2.5, -RY * 0.29, RZ * 1.16], HD) / [2.6, 1.5, 6]) ** 2).sum(1) < 1, N['ring'], N['nose']).astype(np.int16), gap=9, line=-1)
    nose.ball(hc + HD @ [0, -RY * 0.29, RZ * 1.10], (8.8, 4.9, 5.2), HD)
    nose.ball(hc + HD @ [0, -RY * 0.36, RZ * 1.10], (5.2, 5.2, 4.8), HD, 6)
    ears = []
    for sd, e in ((1, p['ears'][0]), (-1, p['ears'][1])):
        base = np.array([sd * RX * 0.62, RY * 0.55, -4.0])
        tip = base + rz(-sd * e) @ np.array([sd * RX * 0.18, RY * 0.23, -2.0])
        g = Group('ear', lambda P, *a: np.full(len(P), N['black'], np.int16), gap=2.0, line=1)
        g.ball(hc + HD @ tip, (EAR, EAR, 12.5), HD @ rz(-sd * (38 + e)) @ ry(sd * 14))
        ears.append(g)
    rec.update(head=hc, HD=HD, view=view, chest=chest, B1=B1, hips=hips, feet={k: v[0] for k, v in feet.items()})
    groups = [body, tail, head, nose] + ears
    if version == 'bamboo':
        groups += sprig(hc, HD)
    return groups, rec


def foot_paint(q, hind):
    c = np.full(len(q), N['black'], np.int16)
    sole = q[:, 1] < -2.5
    u, v = q[:, 0], q[:, 2]
    if hind:
        m = oval(u, v + 3, 10.5, 10.5)
        for i in (-1, 0, 1):
            m |= (u - i * 9) ** 2 + (v - 13.5 + abs(i) * 1.6) ** 2 < 3.7 ** 2
    else:
        m = oval(u, v + 3, 8.5, 7.5)
        for i in (-1, 0, 1):
            m |= (u - i * 7) ** 2 + (v - 9.5 + abs(i) * 1.4) ** 2 < 2.9 ** 2
    c[sole & m] = N['pad']
    top = (q[:, 1] > -6) & (v > (13 if hind else 10))
    c[top & (np.minimum(np.abs(u - 5.5), np.abs(u + 5.5)) < 0.95) & (q[:, 1] < 4)] = N['claw']
    return c


def feature(q, az, el):
    """Places on the face measured from a point on it: (across, up, whether it is on this side)."""
    a, e = math.radians(az), math.radians(el)
    n0 = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    ea, eu = np.array([math.cos(a), 0, -math.sin(a)]), np.array([-math.sin(a) * math.sin(e), math.cos(e), -math.cos(a) * math.sin(e)])
    return (q @ ea) * RX, (q @ eu) * RY, q @ n0 > 0.15


def paint_head(P, lab, p, view, version):
    q = P / np.array([RX, RY, RZ])
    q = q / np.linalg.norm(q, axis=1, keepdims=True)
    c = np.full(len(P), N['white'], np.int16)
    # the muzzle, a warmer white
    mx, my = P[:, 0], P[:, 1]
    front = P[:, 2] > 0
    c[front & oval(mx, my + RY * 0.4, RX * 0.3, RY * 0.24)] = N['muzzle']
    # the eyes slide a little as the head turns from us: the near one back to the cheek, so a profile has an eye and not
    # a slit, and home again before the back of the head comes round; the far one towards the nose
    a = abs(view)
    near = 19.0 * float(S.sm(25, 90, a) * (1 - S.sm(95, 135, a)))
    far = -11.0 * float(S.sm(20, 55, a) * (1 - S.sm(95, 135, a)))
    for sd in (1, -1):
        slip = near if sd * view > 0 else far
        az = sd * (23.6 + slip)
        u, v, on = feature(q, az, -1.2)
        w = 1.09
        rot = 35 * sd
        m = on & oval(u, v, 17 * w, 24, rot)
        c[m] = N['black']
        ub, vb, onb = feature(q, sd * (42.8 + slip * 0.6), -21.1)
        b = onb & oval(ub, vb, RX * 0.15 * 1.25, RY * 0.105)
        c[b & ~m] = N['blush']
        c[b & m] = N['blush_b']
        eye(c, u * sd, v - 1.9, on, p, sd, -1 if view >= 0 else -1)
    # nose shadow line and mouth
    y0 = -RY * 0.52
    o = p['mouth']
    if o > 0.04:
        rw, rh = 7.0 + 5.5 * o, 2.0 + 11.5 * o
        m = front & oval(mx, my - (y0 - rh * 0.72), rw, rh)
        c[front & oval(mx, my - (y0 - rh * 0.72), rw + 1.7, rh + 1.7)] = N['line']
        c[m] = N['mouth']
        c[m & oval(mx, my - (y0 - rh * 1.35), rw * 0.72, rh * 0.55)] = N['tongue']
    else:
        pts = curve((-8, y0), (-4, y0 - 7.5), (0, y0)) + curve((0, y0), (4, y0 - 7.5), (8, y0))
        c[front & stroke(mx, my, pts, 2.7)] = N['line']
    return c


def eye(c, u, v, on, p, sd, _):
    """u is out from the nose; the shines stay up and to the viewer's left in both eyes."""
    lx, ly = p['look']
    x = u * sd                                       # its left is our right when it faces us
    if p['dizzy'] is not None:
        r, a = np.hypot(x, v), np.degrees(np.arctan2(v, x))
        c[on & (r < ER + 2.2)] = N['ring']
        t = (r / 4.2 - (a * sd + p['dizzy']) / 360.0) % 1.0
        c[on & (r < ER + 0.6) & (t < 0.42)] = N['eye']
        return
    o = p['eyes']
    if p['happy'] > 0.5 or o < 0.16:
        s = 1 if p['happy'] > 0.5 else -1
        c[on & stroke(x, v, curve((-9, -2.5 * s), (0, 9.5 * s), (9, -2.5 * s)), 3.1)] = N['lid']
        return
    # half shut, the lid comes down over a round eye: it is not squeezed flat
    lid = (ER + 2.2) * (2 * o - 1) if o < 0.98 else 99.0
    lid = lid - 0.10 * x * x / ER * (1 if o < 0.98 else 0)
    ball = on & (v < lid)
    edge = on & oval(x, v, ER + 2.2, ER + 2.2) & (np.abs(v - lid) < 1.3)
    x, v = x - lx, v - ly
    c[ball & oval(x + lx, v + ly, ER + 2.2, ER + 2.2)] = N['ring']
    c[ball & oval(x, v, ER, ER)] = N['eye']
    c[ball & ((x + ER * 0.35) ** 2 + (v - ER * 0.38) ** 2 < (ER * 0.42) ** 2)] = N['shine']
    c[ball & ((x - ER * 0.4) ** 2 + (v + ER * 0.36) ** 2 < (ER * 0.2) ** 2)] = N['shine']
    c[edge] = N['ring']


def sprig(hc, HD):
    """The Rare panda's sprig of bamboo, held in its mouth."""
    at = lambda x, y, z: hc + HD @ np.array([x, y, z], float)
    a, b = at(-36, -20, 74), at(28, -43, 78)

    def paint(P, lab, al, nrm):
        c = np.full(len(P), N['stem'], np.int16)
        c[np.abs(al - 0.45) < 0.035] = N['stem2']
        return c
    st = Group('stem', paint, gap=1.5).rod(a, b, 5, 5)
    lf = Group('leaf', lambda P, *k: np.full(len(P), N['leaf'], np.int16), gap=1.5)
    lf.ball(at(-20, -8, 76), (5.2, 15, 3), HD @ rz(-6))
    return [lf, st]


# --- the four ways it is at rest -----------------------------------------------------------------------------
STAND = pose()
SIT = pose(yaw=0.0, at=(0, 46, -14), spine=(66.0, 84.0), neck=(0, 43, 18), fat=1.0, wide=1.42, stretch=0.9,
           fl=(37, 36, 38), fr=(-37, 36, 38), flp=(-62, -12), frp=(-62, -12), elbow=(0.7, -0.2, 0.1),
           hl=(45, 11, 42), hr=(-45, 11, 42), hlp=(82, 10), hrp=(82, 10), knee=(1.0, 0.6, 0.2))
WALKHEAD = (52.0, 2.0, 0.0)                            # how it carries its head on all fours: its face turned to us
