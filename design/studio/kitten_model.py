"""The kitten as soft solids: a pose (a flat dict of numbers) in, a kit.Scene out.

Its measurements are today's drawing's (godot/art/kitten/*.svg): the head 184 x 148, eyes 38 either side of the middle,
the body 128 wide sitting and 84 deep walking. What is new is the third dimension, and joints inside the short legs.

A pose's places are in the kitten's own frame (X screen right when it faces us, Y up from the ground, Z forward), turned
by `yaw` and moved by x, y. The head's turn is as the viewer sees it, not relative to the body.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
from kit import v3, unit, rot, ease

SKULL = v3(90, 72, 76)
EYES = (38, -2, 15, 18)
NOSE = [(-6, -23), (0, -20.5), (6, -23), (3.4, -28), (0, -30), (-3.4, -28)]
MOUTH = [[(-10, -35), (-5, -38.6), (0, -35)], [(0, -35), (5, -38.6), (10, -35)]]
WHISKERS = [[(s * 78, v), (s * 111, w)] for s in (-1, 1) for v, w in ((-23, -20), (-32, -36))]
CREAM = '#FFF1E2'
PINK = '#F7A9A2'

STAND = dict(
    yaw=0.0, x=0.0, y=0.0, z=0.0,
    hip=(0, 62, -30), hip_p=0.0, chest=(0, 62, 30), chest_p=0.0, belly=0.0, fat=1.0, lean=0.0,
    head=(0, 134, 50), hyaw=0.0, hpitch=0.0, hroll=0.0,
    fl=(20, 0, 34), fr=(-20, 0, 34), bl=(22, 0, -36), br=(-22, 0, -36),
    fl_p=0.0, fr_p=0.0, bl_p=0.0, br_p=0.0, haunch=1.0,
    tail=(35, 45, 60, 75, 88, 70, 30, -10), tail_y=(0, 0, 0, 0, 0, 0, 0, 0),
    ear_l=0.0, ear_r=0.0, ear_tl=0.0, ear_tr=0.0,                       # back(-)/forward tilt, and turn outwards
    lid_l=0.0, lid_r=0.0, wide=1.0, look=(0.0, 0.0), mouth=0.0, tongue=0.0, happy=0.0, brow=0.0,
    puff=1.0,
)
SIT = dict(
    STAND, hip=(0, 47, -18), hip_p=40.0, chest=(0, 72, 8), chest_p=62.0, head=(0, 140, 22),
    fl=(19, 0, 34), fr=(-19, 0, 34), bl=(44, 0, 14), br=(-44, 0, 14), haunch=1.0,
    tail=(-8, -4, 2, 14, 40, 75, 95, 80), tail_y=(65, 72, 80, 82, 80, 75, 70, 70),
)


def model(p):
    s = K.Scene()
    B = rot(p['yaw'])
    o = v3(p['x'], p['y'], p['z'])
    W = lambda q: o + B @ v3(q)
    hip, chest = v3(p['hip']), v3(p['chest'])
    lean = rot(0, 0, p['lean'])
    fat = p['fat']
    # --- torso: haunches, belly, chest, one soft surface
    s.group('torso', k=20)
    Rh, Rc = B @ lean @ rot(0, p['hip_p']), B @ lean @ rot(0, p['chest_p'])
    s.egg('torso', W(hip), v3(46, 41, 42) * fat, Rh, rest=((0, 0, -34), (46, 41, 42)), part='hip')
    mid = (hip + chest) / 2 + v3(0, p['belly'], 0)
    d = chest - hip
    Rm = B @ lean @ rot(0, math.degrees(math.atan2(d[1], max(d[2], 1e-3) if d[2] > 0 else abs(d[2]) + 1e-3)))
    s.egg('torso', W(mid), v3(43, 38, max(26, np.linalg.norm(d) * 0.55)) * fat, Rm, rest=((0, 0, 0), (43, 38, 34)), part='belly')
    s.egg('torso', W(chest), v3(40, 40, 38) * fat, Rc, rest=((0, 0, 34), (40, 40, 38)), part='chest')
    # --- legs
    for n, front in (('fl', True), ('fr', True), ('bl', False), ('br', False)):
        sd = 1 if n[1] == 'l' else -1
        foot = v3(p[n])
        lift = p[n + '_p']
        ank = foot + v3(0, 15, -2)
        if front:
            top = chest + rot(0, p['chest_p']) @ v3(sd * 20, -12, 4)
            j, ank = K.reach_joint(top, ank, 28, 26, (sd * 0.15, 0.1, -1))
            s.group(n, k=9, into='torso', kin=15, root=W(top), reach=34)
            s.limb(n, W(top), W(j), 15, 12, part='leg-front', rest=((0, 0, 0), 28))
            s.limb(n, W(j), W(ank), 12, 11.5, part='leg-front', rest=((0, 28, 0), 26))
        else:
            top = hip + rot(0, p['hip_p']) @ v3(sd * 25, -10, 6)
            j, ank = K.reach_joint(top, ank, 30, 27, (sd * 0.35, 0.25, 1))
            s.group(n, k=11, into='torso', kin=18, root=W(top), reach=44)
            h = p['haunch']
            if h > 0:
                m = top * 0.45 + j * 0.55
                s.egg(n, W(m), v3(19, 25, 27) * h, B @ rot(sd * 12, 20), part='thigh', rest=((sd * 26, -8, -30), (19, 25, 27)))
            s.limb(n, W(j), W(ank), 14, 11.5, part='leg-back', rest=((0, 28, 0), 26))
        Rp = B @ rot(sd * 6, -lift)
        c = W(foot + rot(0, -lift) @ v3(0, 10.5, 5))
        s.egg(n, c, (15, 10.5, 18), Rp, part='paw-front' if front else 'paw-back', rest=((0, 0, 0), (15, 10.5, 18)))
        for t in (-4.2, 4.2):
            a = [c + Rp @ v3(t, y, math.sqrt(max(0, 1 - (t / 15) ** 2 - (y / 10.5) ** 2)) * 18) for y in (-7.5, -4.5, -1.5)]
            if (K.camera() @ (Rp @ v3(t * 0.3, 0, 1)))[2] > 0.12:
                s.marks.append((a, 2.4, None, 1.0))
    # --- tail
    seg = 12.5
    q = hip + rot(0, p['hip_p']) @ v3(0, 12, -34)
    s.group('tail', k=7, into='torso', kin=9, root=W(q), reach=16)
    n, bones = len(p['tail']), [W(q)]
    for i, (e, a) in enumerate(zip(p['tail'], p['tail_y'])):
        e, a = math.radians(e), math.radians(a)
        q2 = q + v3(math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)) * seg
        r = lambda t: (11.0 + 1.0 * math.sin(math.pi * min(1, t * 1.1))) * p['puff']
        s.limb('tail', W(q), W(q2), r(i / n), r((i + 1) / n), part='tail', rest=((0, i * seg, 0), seg))
        q = q2
        bones.append(W(q))
    # --- head
    H = W(p['head'])
    R = rot(p['hyaw'], p['hpitch'], p['hroll'])
    s.group('head', k=12)
    s.egg('head', H, SKULL, R, part='skull', rest=((0, 0, 0), SKULL))
    s.egg('head', H + R @ v3(0, -30, 56), (27, 17, 22), R, part='skull', rest=((0, -30, 56), (27, 17, 22)))
    for sd, k, tw in ((1, 'ear_l', 'ear_tl'), (-1, 'ear_r', 'ear_tr')):
        g = 'ear' + ('l' if sd > 0 else 'r')
        s.group(g, k=4)
        up = rot(0, 0, sd * 14) @ rot(sd * p[tw], p[k] * 1.0)
        a = v3(sd * 49, 44, -4)
        b = a + up @ v3(sd * 4, 42, 0)
        near = R @ up @ rot(sd * (18 + p[tw])) @ v3(0, 0, 1)
        s.limb(g, H + R @ a, H + R @ b, 26, 7, flat=0.62, near=near, part='ear', rest=((0, 0, 0), 42))
    feet = {n: (W(p[n]), p[n][1] < 0.5) for n in ('fl', 'fr', 'bl', 'br')}
    up = unit(v3(p['head']) - chest)
    s.record = dict(head=(H, SKULL, R), body=W(mid), feet=feet, bones={'tail': bones},
                    anchors=dict(paw=W(v3(p['fr']) + v3(0, 8, 10)), mouth=H + R @ v3(0, -34, 80), scruff=W(chest + up * 34 - v3(0, 0, 14)),
                                 tail=bones[-1]),
                    neck=(W(chest * 0.45 + v3(p['head']) * 0.55 - v3(0, 26, 6)), B @ K.aim(up), 38), chest=(W(chest) + Rc @ v3(0, -30, 26), Rc, 30))
    s.face = K.Face(H, R, SKULL, EYES, nose=NOSE, mouth=MOUTH, blush=(62, -28, 15, 8), whiskers=WHISKERS,
                    lid=(p['lid_l'], p['lid_r']), shut='up' if p['happy'] > 0.5 else 'down', wide=p['wide'], look=p['look'],
                    mouth_open=p['mouth'], tongue=p['tongue'], brow=p['brow'], muzzle=2.0)
    return s


# --- markings: tests on places on the resting kitten ----------------------------------------------------------------------
def muzzle(q):
    return (q[:, 2] > 0) & ((q[:, 0] / 34) ** 2 + ((q[:, 1] + 31) / 22) ** 2 < 1)


def bib(q):
    return ((q[:, 0] / 30) ** 2 + ((q[:, 2] - 14) / 52) ** 2 < 1) & (q[:, 1] < -4)


def ear_in(q):
    t = (q[:, 1] + 12) / 48
    return (q[:, 2] > 0) & (t > 0) & (np.abs(q[:, 0]) < 16.5 * (1 - t))


def bars(q):
    """The three stripes on the brow and two on each cheek."""
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    m = np.zeros(len(q), bool)
    for cx, a, b, bow in ((-12, 40, 62, -4), (0, 40, 66, 0), (12, 40, 62, 4)):
        m |= (np.abs(x - cx) < 2.7) & (y > a) & (y < b) & (z > 0)
    for v, sl, u in ((3, -0.18, 72), (-6, 0, 74)):
        m |= (np.abs(y - v - sl * (np.abs(x) - 80)) < 2.2) & (np.abs(x) > u) & (z > -14)
    return m


def saddle(q):
    """Three stripes over the back, longest in the middle."""
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    m = np.zeros(len(q), bool)
    for cz, dn in ((-2, 14), (-19, 12), (-36, 16)):
        m |= (np.abs(z - cz - 0.12 * (40 - y)) < 2.7) & (y > dn)
    return m


def tabby(coat, dark, **k):
    return K.Look(coat, {'paw-front': CREAM},
                  [(dark, ('tail',), lambda q: q[:, 1] > 76), (CREAM, ('skull',), muzzle), (dark, ('skull',), bars), (dark, ('hip', 'belly', 'chest'), saddle),
                   (CREAM, ('hip', 'belly', 'chest'), bib), (PINK, ('ear',), ear_in)], **k)


LOOKS = {'common': tabby('#F6C28F', '#E89A5B')}
