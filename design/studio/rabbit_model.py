"""The rabbit as soft solids: a pose (a flat dict of numbers) in, a kit.Scene out.

It is today's rabbit (godot/art/rabbit/*.svg): a wide round head on a small body, tall pink-lined ears, dot eyes, a tiny W
of a mouth, a white scut. What is new is that it is one animal from anywhere: a back that rounds and stretches, big thighs
folded over long flat hind feet, forelegs that reach. The game draws the rabbit larger than the kitten's units (0.49
against 0.45), so the SVGs' measurements are times S here, less the line.

A pose reads like the kitten's (kitten_model.py): places in its own frame, X its own left, Y up, Z ahead, turned by yaw. A
hind foot's place is the ball of the foot, which it pivots on: _p lifts the heel (negative) or the toes. ear_ is + forward.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
from kit import v3, unit, rot

S = 0.49 / 0.45
S = S * 0.75                                                             # an SVG unit of the rabbit's, in the kit's units
HW = 130.0                                                               # a head's width: what rabbit_study.md counts in
SKULL = v3(61.5, 48.5, 50)
EYES = (23, 0, 10.6, 13.1)
NOSE = [(-4.6, -12.6), (0, -10.6), (4.6, -12.6), (2.8, -15.8), (0, -17.6), (-2.8, -15.8)]
MOUTH = [[(-6.8, -21.4), (-3.4, -24.6), (0, -21.4)], [(0, -21.4), (3.4, -24.6), (6.8, -21.4)]]
FUR, PINK, DARK = '#FBF4EC', '#F7B8C0', '#4E4650'
EAR = [(0.0, 6.8), (0.16, 9.4), (0.36, 11.7), (0.56, 12.2), (0.76, 10.8), (0.90, 8.2), (1.0, 5.6)]      # half its width, up its length
EAR_L = 63.0
LOP = [(13, 41, 12), (30, 47, 17), (46, 40, 22), (57, 24, 26), (61, 6, 27), (60, -11, 26), (55, -26, 25)]     # where a hanging ear lies, from the crown to its tip

SIT = dict(                                                              # facing the player: today's sitting drawing
    yaw=0.0, x=0.0, y=0.0, z=0.0,
    hip=(0, 33, -15), hip_w=0.0, chest=(0, 50, 9), chest_w=0.0, hunch=50.0, fat=1.0, broad=1.0, lean=0.0, breath=0.0,
    head=(0, 107, 19), hyaw=0.0, hpitch=5.0, hroll=0.0,
    fl=(12, 0, 29), fr=(-12, 0, 29), bl=(31, 0, 18), br=(-31, 0, 18),
    fl_p=0.0, fr_p=0.0, bl_p=0.0, br_p=0.0, fl_w=0.0, fr_w=0.0, bl_w=9.0, br_w=9.0, knee=1.0,
    tail=34.0, tail_w=0.0,
    ear_l=-7.0, ear_r=-9.0, ear_wl=6.0, ear_wr=6.0, ear_tl=0.0, ear_tr=0.0, ear_bl=-6.0, ear_br=-6.0,     # tipped forward, spread, turned to open outwards, and the tip's own bend
    lid_l=0.0, lid_r=0.0, wide=1.0, look=(0.0, 0.0), mouth=0.0, tongue=0.0, happy=0.0, brow=0.0, nose=0.0, puff=0.0,
)
def mirror(p):
    """The same pose facing the other way."""
    q = dict(p)
    for k in ('yaw', 'hyaw', 'hroll', 'lean', 'x', 'hip_w', 'chest_w', 'tail_w'):
        q[k] = -p[k]
    for k in ('hip', 'chest', 'head'):
        q[k] = (-p[k][0], *p[k][1:])
    q['look'] = (-p['look'][0], p['look'][1])
    for a, b in (('fl', 'fr'), ('fr', 'fl'), ('bl', 'br'), ('br', 'bl')):
        q[a] = (-p[b][0], *p[b][1:])
        q[a + '_p'], q[a + '_w'] = p[b + '_p'], p[b + '_w']
    for a in ('ear_%s', 'ear_w%s', 'ear_t%s', 'ear_b%s', 'lid_%s'):
        q[a % 'l'], q[a % 'r'] = p[a % 'r'], p[a % 'l']
    return q


def _leg(top, ank, la, lb, pole):                                          # asked to reach too far it stretches, as a cartoon's may
    k = min(2.0, max(1.0, np.linalg.norm(ank - top) / (la + lb - 0.5)))
    return K.reach_joint(top, ank, la * k, lb * k, pole)


def _ear(s, p, H, R, sd, lop):
    n = 'l' if sd > 0 else 'r'
    g, lean, wide, turn, bend = 'ear' + n, p['ear_' + n], p['ear_w' + n], p['ear_t' + n], p['ear_b' + n]
    N = 14 if lop else 7
    ts = np.linspace(0, 1, N + 1)
    rad = np.interp(ts, *zip(*EAR))
    s.group(g, k=1.2)
    a = H + R @ v3(sd * 20.5, 40, -3)
    if lop:                                                              # up out of the crown, over its edge and down past the cheek; the same ear moves lift and swing it
        a = H + R @ v3(sd * LOP[0][0], LOP[0][1], LOP[0][2])
        lift, swing = max(-6.0, min(38.0, 0.42 * (wide - 6))), -(lean + 7) * 0.30 - bend * 0.5
        steps = np.diff(np.stack([np.polyval(np.polyfit(np.linspace(0, 1, len(LOP)), c, 4), ts) for c in np.array(LOP, float).T], 1), axis=0) * (sd, 1, 1)
    bones = [a]
    for i in range(N):
        t = (i + 0.5) / N
        if lop:
            F = R @ rot(0, 0, -sd * lift * min(1, t * 2)) @ rot(0, -swing * min(1, t * 1.6))
            step = F @ steps[i]
            near = F @ unit(v3(sd * 0.45, 0.25 + 0.5 * (1 - t), 0.85))
            E, seg = np.stack([near, step / np.linalg.norm(step), near], 1), np.linalg.norm(step)
            near = near - (near @ E[:, 1]) * E[:, 1]
        else:
            E = R @ rot(0, 0, sd * wide) @ rot(sd * (8 + turn), 0) @ rot(0, -(lean + bend * 1.6 * t))
            near, seg = E[:, 2], EAR_L / N
        b = a + E[:, 1] * seg
        s.limb(g, a, b, rad[i] * (1.18 if lop else 1), rad[i + 1] * (1.18 if lop else 1), flat=0.42, near=near, part='ear', rest=((0, i * EAR_L / N, 0), EAR_L / N))
        a = b
        bones.append(a)
    return bones


def model(p, lop=False):
    s = K.Scene()
    B = rot(p['yaw'])
    o = v3(p['x'], p['y'], p['z'])
    W = lambda q: o + B @ v3(q)
    hip, chest = v3(p['hip']), v3(p['chest'])
    fat, br = p['fat'], 1 + 0.03 * p['breath']
    d = chest - hip
    n = max(np.linalg.norm(d), 1e-3)
    up_way = math.degrees(math.atan2(d[1], d[2]))                        # how steeply the back climbs
    lean = rot(0, 0, p['lean'])
    Lh = lean @ rot(p['hip_w'], up_way + p['hunch'] / 2)
    Lc = lean @ rot(p['chest_w'], up_way - p['hunch'] / 2)
    u = unit(d)
    up = unit(Lh[:, 1] + Lc[:, 1])
    Rm = np.stack([unit(np.cross(up, u)), unit(np.cross(u, np.cross(up, u))), u], 1)
    thin = min(1.08, (30.0 / max(n, 14.0)) ** 0.16)                      # a long back is a thinner one
    # --- body
    wd = v3(p['broad'], 1, 1)
    s.group('torso', k=17)
    s.egg('torso', W(hip), v3(33.5, 31, 33) * fat * thin * wd, B @ Lh, rest=((0, 0, -22), (33.5, 31, 33)), part='hip')
    mid = (hip + chest) / 2 + Rm[:, 1] * (p['hunch'] * 0.16 - 6)
    s.egg('torso', W(mid), v3(31 * br, 28.5 * br, max(25, n * 0.62)) * fat * thin * wd, B @ Rm, rest=((0, 0, 0), (31, 28.5, 25)), part='belly')
    s.egg('torso', W(chest), v3(26.5 * br, 25.5 * br, 25) * fat * thin * wd, B @ Lc, rest=((0, 0, 22), (26.5, 25.5, 25)), part='chest')
    feet = {}
    # --- hind legs: a big thigh on the flank, a long flat foot under it
    for n_, sd in (('bl', 1), ('br', -1)):
        foot, pitch = v3(p[n_]), p[n_ + '_p']
        Rp = rot(sd * p[n_ + '_w'], pitch)
        Rt = rot(sd * p[n_ + '_w'], pitch if pitch > 0 else max(-24.0, pitch * 0.3) if foot[1] < 0.5 else pitch * 0.75)      # the toes stay down as the heel lifts
        ball = foot + v3(0, 5.6, 0)
        heel = ball + Rp @ v3(0, 1.8, -31)
        top = hip + Lh @ v3(sd * 19, -3, 3)
        tucked = float(K.ease((foot[1] - 4) / 18))                         # off the ground the knee comes under the belly, not up over the back
        j, heel = _leg(top, heel, 25, 27, (sd * 0.35, 0.45 - 1.25 * tucked, p['knee']))
        s.group(n_, k=8, into='torso', kin=12, root=W(top + Lh @ v3(-sd * 2, 15, -9)), reach=27)
        th = unit(j - top)
        lost = 3.0 * tucked                    # carried high behind it, the thigh sinks into the flank
        s.egg(n_, W(top * 0.5 + j * 0.5 + Lh @ v3(sd * (5.5 - lost - 15 * (p['broad'] - 1)), 3.0, 1.0)), v3(11.5, 20, 17.5) * fat, B @ K.aim(th, Lh[:, 2]), part='thigh', rest=((sd * 22, 0, -22), (11.5, 20, 17.5)))
        s.limb(n_, W(j), W(heel), 10.5, 6.0, part='shin', rest=((0, 0, 0), 27))
        f = 'foot' + n_
        s.group(f, k=4)
        s.limb(f, W(heel), W(ball), 6.0, 6.6, flat=1.0, part='foot', rest=((0, 0, 0), 31))
        c, Rw = W(ball + Rt @ v3(0, 0.4, 3.5)), B @ Rt
        s.egg(f, c, (9.5, 6.0, 11.5), Rw, part='foot', rest=((0, 0, 0), (9.5, 6.0, 11.5)))
        s.egg(f, W((heel + ball) / 2 + Rp @ v3(0, 0, 2)), (8.4, 6.0, 17), B @ Rp, part='foot', rest=((0, 0, 0), (8.4, 6.0, 17)))
        _toes(s, c, Rw, (9.5, 6.0, 11.5), 3.0)
        feet[n_] = (W(foot), foot[1] + p['y'] < 0.4)
    # --- forelegs
    for n_, sd in (('fl', 1), ('fr', -1)):
        foot = v3(p[n_])
        Rp = rot(sd * p[n_ + '_w'], p[n_ + '_p'])
        top = chest + Lc @ v3(sd * 13, -7, 3)
        j, ank = _leg(top, foot + Rp @ v3(0, 9.5, -2), 18, 18, (sd * 0.25, 0.0, -1))
        s.group(n_, k=6, into='torso', kin=11, root=W(top), reach=26)
        s.limb(n_, W(top), W(j), 10.5, 7.6, part='arm', rest=((0, 0, 0), 18))
        s.limb(n_, W(j), W(ank), 7.6, 6.8, part='arm', rest=((0, 18, 0), 18))
        c, Rw = W(foot + Rp @ v3(0, 6.6, 3)), B @ Rp
        s.egg(n_, c, (8.6, 6.6, 10.5), Rw, part='paw', rest=((0, 0, 0), (8.6, 6.6, 10.5)))
        _toes(s, c, Rw, (8.6, 6.6, 10.5), 2.7)
        feet[n_] = (W(foot), foot[1] + p['y'] < 0.4)
    # --- the scut
    a = math.radians(p['tail'])
    Lt = lean @ rot(p['hip_w'], min(up_way + p['hunch'] / 2, 48.0))        # sat upright, it is still behind and not underneath
    way = Lt @ rot(p['tail_w'], 0) @ v3(0, math.sin(a), -math.cos(a))
    t0 = hip + Lt @ v3(0, 9, -27) * (0.5 + 0.5 * fat)
    s.group('tail', k=5)
    tail = W(t0 + way * 7)
    s.egg('tail', tail, (11, 11, 11.5), B @ K.aim(way), part='tail', rest=((0, 0, 0), (11, 11, 11.5)))
    s.egg('tail', W(t0 + way * 12), (7.5, 7.5, 8), B @ K.aim(way), part='tail', rest=((0, 0, 0), (7.5, 7.5, 8)))
    # --- head
    H, R = W(p['head']), rot(p['hyaw'], p['hpitch'], p['hroll'])
    s.group('head', k=10)
    pf = p['puff']
    s.egg('head', H, SKULL, R, part='skull', rest=((0, 0, 0), SKULL))
    s.egg('head', H + R @ v3(0, -17, 34 + pf), (21, 14, 19.5), R, part='skull', rest=((0, -17, 34), (21, 14, 19.5)))
    ears = {k: _ear(s, p, H, R, sd, lop) for k, sd in (('ear left', 1), ('ear right', -1))}
    neck = unit(v3(p['head']) - chest)
    s.record = dict(head=(H, SKULL, R), body=W(mid), feet=feet, bones={k: v[1:] for k, v in ears.items()},
                    anchors=dict(paw=W(v3(p['fr']) + v3(0, 7, 6)), mouth=H + R @ v3(0, -22, 54), scruff=W(chest + neck * 26) - R @ v3(0, 0, 24), tail=tail),
                    neck=(W(chest * 0.42 + v3(p['head']) * 0.58) - v3(0, 20, 0), B @ K.aim(neck), 28), chest=(W(chest) + B @ Lc @ v3(0, -18, 20), B @ Lc, 22))
    nz = p['nose']
    f = 1 + 0.18 * nz
    nose = [(x * f, (y + 14) * (1 - 0.22 * nz) - 14 + 2.4 * nz) for x, y in NOSE]
    s.face = K.Face(H, R, SKULL, EYES, nose=nose, mouth=[[(x * (1 + 0.1 * nz), y + 1.9 * nz) for x, y in m] for m in MOUTH], blush=(39, -19.6 + 1.2 * nz, 10.6, 5.7),
                    lid=(p['lid_r'], p['lid_l']), shut='up' if p['happy'] > 0.5 else 'down', wide=p['wide'], look=p['look'],
                    mouth_open=p['mouth'], tongue=p['tongue'], brow=p['brow'], muzzle=7.0, mouth_at=(0.0, -22.0), shine=0.72)
    return s


def _toes(s, c, Rw, r, gap):
    if (K.camera() @ (Rw @ v3(0, 0.1, 1)))[2] > 0.25:
        for t in (-gap, gap):
            s.marks.append(([c + Rw @ v3(t, y, math.sqrt(max(0, 1 - (t / r[0]) ** 2 - (y / r[1]) ** 2)) * r[2]) for y in (-0.72 * r[1], -0.4 * r[1], -0.08 * r[1])], 2.1, None, 1.0))


# --- markings: tests on places on the resting rabbit -------------------------------------------------------------------------
def ear_in(q):
    t = q[:, 1] / EAR_L
    return (q[:, 2] > 0) & (t > 0.10) & (np.abs(q[:, 0]) < np.interp(t, *zip(*EAR)) - 4.8 - 4.0 * np.clip((t - 0.8) * 5, 0, 2))


def eye_patches(q):
    return (((np.abs(q[:, 0]) - 41) / 26) ** 2 + ((q[:, 1] - 5) / 31) ** 2 < 1) & (q[:, 2] > -26)


def saddle(q):
    return (q[:, 2] < -3) & (q[:, 1] > -9 + 0.20 * (-3 - q[:, 2]))


PINKS = [(PINK, ('ear',), ear_in)]
LOOKS = dict(
    common=K.Look(FUR, dict(tail='#FFFFFF'), PINKS),
    dutch=K.Look(FUR, dict(tail='#FFFFFF'), PINKS + [(DARK, ('skull',), eye_patches), (DARK, ('hip', 'belly'), saddle)]),
)
