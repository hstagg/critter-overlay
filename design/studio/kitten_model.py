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
    yaw=90.0, x=0.0, y=0.0, z=0.0,                                       # facing right
    hip=(0, 62, -32), hip_p=0.0, hip_w=0.0, chest=(0, 64, 30), chest_p=4.0, chest_w=0.0, belly=1.0, fat=1.0, lean=0.0,
    head=(0, 134, 50), hyaw=32.0, hpitch=4.0, hroll=0.0,
    fl=(18, 0, 28), fr=(-18, 0, 44), bl=(20, 0, -50), br=(-20, 0, -33),    # own left, own right: facing right, l is the far side
    fl_p=0.0, fr_p=0.0, bl_p=0.0, br_p=0.0, fl_w=0.0, fr_w=0.0, bl_w=6.0, br_w=6.0, knee=1.0,
    tail=(40, 62, 78, 40), tail_w=(0, 0, 0, 0), puff=1.0,                  # its rise at root, a third, two thirds, tip; and turn
    ear_l=0.0, ear_r=0.0, ear_wl=0.0, ear_wr=0.0,                         # tipped forward (-: back), and turned outwards
    lid_l=0.0, lid_r=0.0, wide=1.0, look=(0.0, 0.0), mouth=0.0, tongue=0.0, happy=0.0, brow=0.0, breath=0.0,
)
SIT = dict(
    STAND, yaw=0.0, hip=(0, 47, -16), hip_p=42.0, chest=(0, 73, 6), chest_p=64.0, belly=0.0, head=(0, 140, 24), hyaw=0.0, hpitch=6.0,
    fl=(17, 0, 33), fr=(-17, 0, 33), bl=(45, 0, 12), br=(-45, 0, 12), bl_w=26.0, br_w=26.0,
    tail=(-14, 0, 34, 88), tail_w=(62, 78, 82, 70),
)


def _along(ctrl, n):
    """n smooth values through a tail's four numbers."""
    return K.curve(np.stack([np.linspace(0, 1, len(ctrl)), np.asarray(ctrl, float)], 1), 24)[:, 1][np.linspace(0, 24 * (len(ctrl) - 1), n).round().astype(int)]


def _leg(top, foot, Rp, la, lb, pole):
    """The joint and ankle of a leg; a leg asked to reach too far stretches a little, as a cartoon's may."""
    ank = foot + Rp @ v3(0, 14, -3)
    k = min(1.4, max(1.0, np.linalg.norm(ank - top) / (la + lb - 0.5)))
    return (*K.reach_joint(top, ank, la * k, lb * k, pole), k)


def model(p):
    s = K.Scene()
    B = rot(p['yaw'])
    o = v3(p['x'], p['y'], p['z'])
    W = lambda q: o + B @ v3(q)
    hip, chest = v3(p['hip']), v3(p['chest'])
    lean = rot(0, 0, p['lean'])
    fat = p['fat']
    br = 1 + 0.030 * p['breath']
    # --- torso: haunches, belly, chest, one soft surface
    s.group('torso', k=20)
    Lh, Lc = lean @ rot(p['hip_w'], p['hip_p']), lean @ rot(p['chest_w'], p['chest_p'])
    s.egg('torso', W(hip), v3(42, 39, 42) * fat, B @ Lh, rest=((0, 0, -34), (42, 39, 42)), part='hip')
    d = chest - hip
    n = np.linalg.norm(d)
    mid = (hip + chest) / 2 + lean @ v3(0, p['belly'], 0)
    u, up = unit(d), unit(Lh[:, 1] + Lc[:, 1])
    Rm = np.stack([unit(np.cross(up, u)), unit(np.cross(u, np.cross(up, u))), u], 1)
    s.egg('torso', W(mid), v3(41 * br, 35 * br, max(27, n * 0.55)) * fat, B @ Rm, rest=((0, 0, 0), (41, 35, 34)), part='belly')
    s.egg('torso', W(chest), v3(38 * br, 37 * br, 36) * fat, B @ Lc, rest=((0, 0, 34), (38, 37, 36)), part='chest')
    # --- legs
    feet = {}
    for n, front in (('fl', True), ('fr', True), ('bl', False), ('br', False)):
        sd = 1 if n[1] == 'l' else -1
        foot = v3(p[n])
        Rp = rot(sd * p[n + '_w'], p[n + '_p'])
        if front:
            top = chest + Lc @ v3(sd * 19, -8, 4)
            low = min(1.0, max(0.0, (62 - chest[1]) / 22))             # chest down: the elbows stand up beside it
            j, ank, k = _leg(top, foot, Rp, 25, 23, (sd * (0.2 + 0.5 * low), 1.1 * low, -1))
            s.group(n, k=8, into='torso', kin=15, root=W(top), reach=36)
            s.limb(n, W(top), W(j), 15, 11.5, part='leg-front', rest=((0, 0, 0), 25))
            s.limb(n, W(j), W(ank), 11.5, 10.5, part='leg-front', rest=((0, 25, 0), 23))
        else:
            top = hip + Lh @ v3(sd * 24, -8, 4)
            j, ank, k = _leg(top, foot, Rp, 27, 25, (sd * 0.45, 0.15, p['knee']))
            s.group(n, k=10, into='torso', kin=15, root=W(top + Lh @ v3(0, 6, 0)), reach=36)
            m = top * 0.5 + j * 0.5 + Lh @ v3(sd * 3, 2, 0)
            th = unit(j - top)
            s.egg(n, W(m), v3(17, 25, 23) * fat, B @ K.aim(th, Lh[:, 2]), part='thigh', rest=((sd * 26, -8, -34), (17, 25, 23)))
            s.limb(n, W(j), W(ank), 12.5, 10.5, part='leg-back', rest=((0, 25, 0), 25))
        c, Rw = W(foot + Rp @ v3(0, 9.5, 5)), B @ Rp
        s.egg(n, c, (13.5, 9.5, 16.5), Rw, part='paw-front' if front else 'paw-back', rest=((0, 0, 0), (13.5, 9.5, 16.5)))
        feet[n] = (W(foot), W(foot)[1] < 0.4 and abs(p[n + '_p']) < 12)
        for t in (-4, 4):
            a = [c + Rw @ v3(t, y, math.sqrt(max(0, 1 - (t / 13.5) ** 2 - (y / 9.5) ** 2)) * 16.5) for y in (-7, -4.5, -1.5)]
            if (K.camera() @ (Rw @ v3(t * 0.06, 0.1, 1)))[2] > 0.30:
                s.marks.append((a, 2.3, None, 1.0))
    # --- tail
    N, seg = 11, 10.4
    q = hip + Lh @ v3(0, 13, -35)
    s.group('tail', k=6, into='torso', kin=9, root=W(q), reach=16)
    bones = [W(q)]
    for i, (e, a) in enumerate(zip(_along(p['tail'], N), _along(p['tail_w'], N))):
        e, a = math.radians(e), math.radians(a + p['hip_w'])
        q2 = q + v3(-math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)) * seg
        r = lambda t: (9.6 + 1.6 * math.sin(math.pi * min(1, t * 1.15))) * p['puff']
        s.limb('tail', W(q), W(q2), r(i / N), r((i + 1) / N), part='tail', rest=((0, i * seg, 0), seg))
        q = q2
        bones.append(W(q))
    # --- head
    H = W(p['head'])
    R = rot(p['hyaw'], p['hpitch'], p['hroll'])
    s.group('head', k=12)
    s.egg('head', H, SKULL, R, part='skull', rest=((0, 0, 0), SKULL))
    s.egg('head', H + R @ v3(0, -30, 55), (27, 17, 22), R, part='skull', rest=((0, -30, 55), (27, 17, 22)))
    for sd, k, tw in ((1, 'ear_l', 'ear_wl'), (-1, 'ear_r', 'ear_wr')):
        g = 'ear' + ('l' if sd > 0 else 'r')
        s.group(g, k=5)
        E = R @ rot(0, 0, sd * 15) @ rot(sd * (16 + p[tw]), p[k] * -1.0)
        a = H + R @ v3(sd * 50, 41, -6)
        near = E @ v3(0, 0, 1)
        s.limb(g, a, a + E @ v3(0, 25, 0), 28, 18.5, flat=0.55, near=near, part='ear', rest=((0, 0, 0), 25))
        s.limb(g, a + E @ v3(0, 25, 0), a + E @ v3(sd * -1, 46, 0), 18.5, 6.5, flat=0.55, near=near, part='ear', rest=((0, 25, 0), 21))
    nose_way = unit(v3(p['head']) - chest)
    s.record = dict(head=(H, SKULL, R), body=W(mid), feet=feet, bones={'tail': bones},
                    anchors=dict(paw=W(v3(p['fr']) + v3(0, 8, 10)), mouth=H + R @ v3(0, -34, 80),
                                 scruff=W(chest + nose_way * 30) - R @ v3(0, 0, 30), tail=bones[-1]),
                    neck=(W(chest * 0.45 + v3(p['head']) * 0.55) - v3(0, 26, 0), B @ K.aim(nose_way), 38),
                    chest=(W(chest) + B @ Lc @ v3(0, -30, 26), B @ Lc, 30))
    s.face = K.Face(H, R, SKULL, EYES, nose=NOSE, mouth=MOUTH, blush=(62, -28, 15, 8), whiskers=WHISKERS,
                    lid=(p['lid_r'], p['lid_l']), shut='up' if p['happy'] > 0.5 else 'down', wide=p['wide'], look=p['look'],
                    mouth_open=p['mouth'], tongue=p['tongue'], brow=p['brow'], muzzle=2.0)
    return s


# --- markings: tests on places on the resting kitten ----------------------------------------------------------------------
def muzzle(q):
    return (q[:, 2] > 0) & ((q[:, 0] / 34) ** 2 + ((q[:, 1] + 31) / 22) ** 2 < 1)


def bib(q):
    return ((q[:, 0] / 31) ** 2 + ((q[:, 2] - 8) / 50) ** 2 < 1) & (q[:, 1] < -10)


def ear_in(q):
    t = (q[:, 1] + 16) / 56
    return (q[:, 2] > 0) & (t > 0) & (np.abs(q[:, 0]) < 19 * np.maximum(1 - t, 0) ** 0.85)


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
                  [(dark, ('tail',), lambda q: q[:, 1] > 88), (CREAM, ('skull',), muzzle), (dark, ('skull',), bars), (dark, ('hip', 'belly', 'chest'), saddle),
                   (CREAM, ('hip', 'belly', 'chest'), bib), (PINK, ('ear',), ear_in)], **k)


LOOKS = {'common': tabby('#F6C28F', '#E89A5B')}
