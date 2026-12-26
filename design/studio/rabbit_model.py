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
K.size(0.6)                                                              # these units are head-widths: 0.45 px each on the desktop, today's size exactly
SKULL = v3(61.5, 48.5, 50)
EYES = (23, 0, 10.6, 13.1)
NOSE = [(-4.6, -12.6), (0, -10.6), (4.6, -12.6), (2.8, -15.8), (0, -17.6), (-2.8, -15.8)]
MOUTH = [[(-6.8, -21.4), (-3.4, -24.6), (0, -21.4)], [(0, -21.4), (3.4, -24.6), (6.8, -21.4)]]
FUR, PINK, DARK = '#FBF4EC', '#F7B8C0', '#4E4650'
EAR = [(0.0, 6.8), (0.16, 9.4), (0.36, 11.7), (0.56, 12.4), (0.72, 11.8), (0.86, 10.0), (1.0, 7.2)]      # half its width, up its length
EAR_L = 63.0
LOP = [(13, 41, 12), (30, 47, 17), (46, 40, 22), (57, 24, 26), (61, 6, 27), (60, -11, 26), (55, -26, 25)]     # where a hanging ear lies, from the crown to its tip
DRAPE = [(20.5, 40, -3), (38, 46, 14), (54, 35, 30), (63, 16, 37), (62, -8, 36)]      # an ear pulled down beside the cheek to be washed
SHORTEST = 0.74                                                          # an ear laid back while we see the face would vanish: it spreads instead, never drawn shorter than this

SIT = dict(                                                              # facing the player: today's sitting drawing
    yaw=0.0, x=0.0, y=0.0, z=0.0, roll=0.0,                              # roll: the whole of it over on to its side, but for its head
    hip=(0, 33, -15), hip_w=0.0, chest=(0, 50, 9), chest_w=0.0, hunch=50.0, fat=1.0, broad=1.0, lean=0.0, breath=0.0,
    head=(0, 107, 19), hyaw=0.0, hpitch=5.0, hroll=0.0,
    fl=(12, 0, 29), fr=(-12, 0, 29), bl=(31, 0, 18), br=(-31, 0, 18),
    fl_p=0.0, fr_p=0.0, bl_p=0.0, br_p=0.0, fl_w=0.0, fr_w=0.0, bl_w=9.0, br_w=9.0, knee=1.0,
    tail=34.0, tail_w=0.0,
    ear_l=-7.0, ear_r=-9.0, ear_wl=6.0, ear_wr=6.0, ear_tl=0.0, ear_tr=0.0, ear_bl=-6.0, ear_br=-6.0, ear_dl=0.0, ear_dr=0.0,     # tipped forward, spread, turned to open outwards, the tip's own bend, drawn down by a paw
    ear_cl=0.0, ear_cr=0.0, wing=0.0, sunk=0.0,                                    # flying: the tip left behind by the beat; and 1 makes a hanging ear beat where an upright one would; sunk: the thighs melt into the belly, with no line round them
    lid_l=0.0, lid_r=0.0, wide=1.0, look=(0.0, 0.0), mouth=0.0, tongue=0.0, happy=0.0, brow=0.0, nose=0.0, puff=0.0, worry=0.0, tight=0.0, elbow=0.0, grin=0.0, light=1,
)


def mirror(p):
    """The same pose facing the other way."""
    q = dict(p)
    for k in ('yaw', 'hyaw', 'hroll', 'lean', 'roll', 'x', 'hip_w', 'chest_w', 'tail_w'):
        q[k] = -p[k]
    for k in ('hip', 'chest', 'head'):
        q[k] = (-p[k][0], *p[k][1:])
    q['look'] = (-p['look'][0], p['look'][1])
    q['light'] = -p['light']
    for a, b in (('fl', 'fr'), ('fr', 'fl'), ('bl', 'br'), ('br', 'bl')):
        q[a] = (-p[b][0], *p[b][1:])
        q[a + '_p'], q[a + '_w'] = p[b + '_p'], p[b + '_w']
    for a in ('ear_%s', 'ear_w%s', 'ear_t%s', 'ear_b%s', 'ear_d%s', 'ear_c%s', 'lid_%s'):
        q[a % 'l'], q[a % 'r'] = p[a % 'r'], p[a % 'l']
    return q


def _leg(top, ank, la, lb, pole):                                          # asked to reach too far it stretches, as a cartoon's may
    k = min(2.0, max(1.0, np.linalg.norm(ank - top) / (la + lb - 0.5)))
    return K.reach_joint(top, ank, la * k, lb * k, pole)


def _swing(a, b):
    """The shortest turn from direction a to direction b."""
    v, c = np.cross(a, b), float(a @ b)
    if c < -0.999:
        return np.eye(3)
    X = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + X + X @ X / (1 + c)


def _ear(s, p, H, R, sd, lop):
    n = 'l' if sd > 0 else 'r'
    g, lean, wide, turn, bend = 'ear' + n, p['ear_' + n], p['ear_w' + n], p['ear_t' + n], p['ear_b' + n]
    curl, wing = p['ear_c' + n], p['wing']
    N = 14 if lop or p['ear_d' + n] > 0 else 7                          # a bent ear in seven pieces has a scalloped edge
    ts = np.linspace(0, 1, N + 1)
    rad = np.interp(ts, *zip(*EAR))
    s.group(g, k=1.2)
    a = H + R @ v3(sd * 20.5, 40, -3)
    if lop:                                                              # up out of the crown, over its edge and down past the cheek; the same ear moves lift and swing it
        a = H + R @ v3(sd * LOP[0][0], LOP[0][1], LOP[0][2])
        lift, swing = max(-6.0, min(38.0, 0.42 * (wide - 6))), -(lean + 7) * 0.30 - bend * 0.5
        lift += wing * (172 - wide - lift)
        steps = np.diff(np.stack([np.polyval(np.polyfit(np.linspace(0, 1, len(LOP)), c, 4), ts) for c in np.array(LOP, float).T], 1), axis=0) * (sd, 1, 1)
    spread, drape = np.eye(3), p['ear_d' + n]
    if not lop:
        C = K.camera()
        d = C @ (R @ rot(0, 0, sd * wide) @ rot(sd * (8 + turn), 0) @ rot(0, -(lean + bend * 0.8)))[:, 1]
        short = SHORTEST - math.hypot(d[0], d[1])
        if short > 0:
            side = C @ R @ v3(sd, 0, 0)
            side = unit(v3(side[0] if abs(side[0]) > 0.2 else sd * 0.2, side[1] + 0.35, 0))
            xy = d[:2] + side[:2] * short * 1.15
            e = unit(v3(xy[0], xy[1], math.copysign(math.sqrt(max(0.0, 1 - min(1.0, xy @ xy))), d[2])))
            spread = _swing(C.T @ d, C.T @ e)
        along = R @ np.stack([np.polyval(np.polyfit(range(5), c, 3), ts * 4) for c in np.array(DRAPE, float).T], 0) if drape > 0 else None
    root = a
    bones = [a]
    for i in range(N):
        t = (i + 0.5) / N
        if lop:
            F = R @ rot(0, 0, -sd * (lift * min(1, t * 2) - curl * t)) @ rot(0, -swing * min(1, t * 1.6))
            step = F @ steps[i]
            near = F @ unit(v3(sd * 0.45, 0.25 + 0.5 * (1 - t), 0.85))
            E, seg = np.stack([near, step / np.linalg.norm(step), near], 1), np.linalg.norm(step)
            near = near - (near @ E[:, 1]) * E[:, 1]
        else:
            E = spread @ R @ rot(0, 0, sd * (wide + curl * t)) @ rot(sd * (8 + turn), 0) @ rot(0, -(lean + bend * 1.6 * t))
            near, seg = E[:, 2], EAR_L / N
        root = root + E[:, 1] * seg
        b = root
        if drape > 0:
            b = root * (1 - drape) + (H + along[:, i + 1] * (1, 1, 1)) * drape if not lop else root
            near = unit(near * (1 - drape) + R @ v3(sd * 0.25, 0.1, 1) * drape)
        s.limb(g, a, b, rad[i] * (1.18 if lop else 1 - 0.15 * drape), rad[i + 1] * (1.18 if lop else 1 - 0.15 * drape), flat=0.42, near=near, part='ear', rest=((0, i * EAR_L / N, 0), EAR_L / N))
        a = b
        bones.append(a)
    return bones if lop else bones[::N // 7]


def model(p, lop=False):
    s = K.Scene()
    s.line = 2.8                                                         # today's pen, in these units
    B = rot(p['yaw']) @ rot(0, 0, p['roll']) if p['roll'] else rot(p['yaw'])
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
    over = ' up' if abs(p['roll']) > 55 else ''                              # on its side: no saddle, of which only a chip shows there
    s.group('torso', k=17)
    s.whole = 9
    tall = float(K.ease((u[1] - 0.62) / 0.14)) * float(K.ease((p['hip'][1] - 24) / 6)) * float(K.ease((44 - p['hip'][1]) / 6))      # sat bolt upright: the haunches stand proud of the belly, or their line comes and goes
    s.egg('torso', W(hip), v3(33.5, 31, 33) * fat * thin * wd, B @ Lh, rest=((0, 0, -22), (33.5, 31, 33)), part='hip' + over)
    mid = (hip + chest) / 2 + Rm[:, 1] * (p['hunch'] * 0.16 - 6)
    s.egg('torso', W(mid), v3(31 * br, 28.5 * br, max(25, n * 0.62)) * fat * thin * wd, B @ Rm, rest=((0, 0, 0), (31, 28.5, 25)), part='belly' + over)
    s.egg('torso', W(chest), v3(26.5 * br, 25.5 * br, 25) * fat * thin * wd, B @ Lc, rest=((0, 0, 22), (26.5, 25.5, 25)), part='chest')
    feet = {}
    # --- hind legs: a big thigh on the flank, a long flat foot under it
    for n_, sd in (('bl', 1), ('br', -1)):
        foot, pitch = v3(p[n_]), p[n_ + '_p']
        Rp = rot(sd * p[n_ + '_w'], pitch)
        Rt = rot(sd * p[n_ + '_w'], pitch if pitch > 0 else max(-24.0, pitch * 0.3) if foot[1] < 0.5 and not p['roll'] else pitch * 0.75)      # the toes stay down as the heel lifts
        ball = foot + v3(0, 5.6, 0)
        heel = ball + Rp @ v3(0, 1.8, -31)
        top = hip + Lh @ v3(sd * 19, -3, 3)
        tucked = float(K.ease((foot[1] - 4) / 18))                         # off the ground the knee comes under the belly, not up over the back
        out = float(K.ease((top[2] - heel[2] - 8) / 26)) * float(K.ease((heel[1] - 8) / 14))       # stretched out behind: haunch, hock and foot in one tapering line
        hang = float(K.ease((hip[1] - foot[1] - 38) / 10))
        j, heel = _leg(top, heel, 25, 27, (sd * 0.35, 0.45 - 1.25 * tucked, p['knee']))
        raised = float(K.ease((foot[1] - 50) / 25))                        # up at its ear: a round haunch must still be seen under it, or it is an arm
        s.group(n_, k=8, into='torso', kin=12 - 9 * max(tall, 0.6 * hang, raised) + 14 * p['sunk'], root=W(top + Lh @ v3(-sd * 2, 15, -9)), reach=27 + 22 * out + 60 * p['sunk'])
        th = unit(j - top)
        lost = 1.5 * tucked + 4.0 * out                     # carried high behind it, the thigh sinks into the flank
        s.egg(n_, W(top * 0.5 + j * 0.5 + Lh @ v3(sd * (5.5 - lost - 15 * (p['broad'] - 1) ), 3.0, 1.0) + v3(-sd * 0.5, -3, 11) * tall + v3(-sd * 4, -5, 13) * hang * (1 - out) + v3(sd * 9, -4, 7) * raised), v3(11.5 + 1.5 * tall, 20, 17.5) * fat, B @ K.aim(th, Lh[:, 2]), part='thigh', rest=((sd * 22, 0, -22), (11.5, 20, 17.5)))
        if out > 0.05:
            s.limb(n_, W(top + Lh @ v3(0, 2, -4)), W(j), 9 + 9 * out, 10.5 + 4.5 * out, part='thigh', rest=((sd * 22, 0, -22), 25))
        s.limb(n_, W(j), W(heel), 10.5 + 4.0 * max(out, hang), 6.0 * (1 + 0.35 * out), part='shin', rest=((0, 0, 0), 27))
        f = 'foot' + n_
        s.group(f, k=4, into=n_, kin=5 + 4 * out, root=W(heel), reach=13 + 9 * out)      # no seam at the hock then
        full = 1 + 0.22 * out
        s.limb(f, W(heel), W(ball), 6.0 * full, 6.6, flat=1.0, part='foot', rest=((0, 0, 0), 31))
        c, Rw = W(ball + Rt @ v3(0, 0.4, 3.5)), B @ Rt
        s.egg(f, c, (9.5, 6.0, 11.5), Rw, part='foot', rest=((0, 0, 0), (9.5, 6.0, 11.5)))
        s.egg(f, W((heel + ball) / 2 + Rp @ v3(0, 0, 2)), (8.4 * full, 6.0 * full, 17), B @ Rp, part='foot', rest=((0, 0, 0), (8.4, 6.0, 17)))
        _toes(s, c, Rw, (9.5, 6.0, 11.5), 3.0)
        feet[n_] = (W(foot), foot[1] + p['y'] < 0.4)
    # --- forelegs
    for n_, sd in (('fl', 1), ('fr', -1)):
        foot = v3(p[n_])
        Rp = rot(sd * p[n_ + '_w'], p[n_ + '_p'])
        top = chest + Lc @ v3(sd * 13, -7, 3)
        e = p['elbow']                                                     # busy at the face: elbows out and in front, or the arm goes through the chin
        j, ank = _leg(top, foot + Rp @ v3(0, 9.5, -2), 18, 18, (sd * (0.25 + 0.75 * e), -0.55 * e, -1 + 1.9 * e))
        s.group(n_, k=6, into='torso', kin=11, root=W(top), reach=26)
        s.limb(n_, W(top), W(j), 10.5, 7.6, part='arm', rest=((0, 0, 0), 18))
        s.limb(n_, W(j), W(ank), 7.6, 6.8, part='arm', rest=((0, 18, 0), 18))
        c, Rw = W(foot + Rp @ v3(0, 6.6, 3)), B @ Rp
        s.egg(n_, c, (8.6, 6.6, 10.5), Rw, part='paw', rest=((0, 0, 0), (8.6, 6.6, 10.5)))
        if p['broad'] < 1.2:                                               # tucked in for a rest: two plain ovals, as today's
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
    Hs, sk = K.skull(H, R, SKULL)                                        # it keeps its size as it turns
    s.egg('head', Hs, sk, R, part='skull', rest=((0, 0, 0), SKULL))
    s.egg('head', H + R @ v3(0, -17, 34 + pf), (21, 14, 19.5), R, part='skull', rest=((0, -17, 34), (21, 14, 19.5)))
    ears = {k: _ear(s, p, H, R, sd, lop) for k, sd in (('ear left', 1), ('ear right', -1))}
    neck = unit(v3(p['head']) - chest)
    C = K.camera()                                                       # a paw or a foot that crosses the face is saved again, to lay over glasses
    s.over = [g for n in ('fl', 'fr', 'bl', 'br') for q in [C @ (feet[n][0] - H)] if q[2] > 20 and math.hypot(q[0], q[1]) < 90 and p[n][1] > 40 for g in ((n,) if n[0] == 'f' else (n, 'foot' + n))]
    nk = W(chest * 0.42 + v3(p['head']) * 0.58) - v3(0, 20, 0)             # lying down it rides up, or a scarf's end is under the ground
    s.record = dict(head=(H, SKULL, R), body=W(mid), feet=feet, bones={k: v[1:] for k, v in ears.items()},
                    anchors=dict(paw=W(v3(p['fr']) + v3(0, 7, 6)), mouth=H + R @ v3(0, -22, 54), scruff=W(chest + neck * 26) - R @ v3(0, 0, 24), tail=tail),
                    neck=(nk + v3(0, 6 * math.log1p(math.exp((36 - nk[1]) / 6)), 0), B @ K.aim(neck), 28), chest=(W(chest) + B @ Lc @ v3(0, -18, 20), B @ Lc, 22))
    nz = p['nose']
    f = 1 + 0.18 * nz
    nose = [(x * f, (y + 14) * (1 - 0.22 * nz) - 14 + 2.4 * nz) for x, y in NOSE]
    s.face = K.Face(Hs, R, sk, EYES, nose=nose, mouth=[[(x * (1 + 0.1 * nz) * (1 - 0.35 * p['worry']), (y + 23) * (1 - 1.7 * p['worry']) - 23 + 1.9 * nz) for x, y in m] for m in MOUTH], blush=(39, -19.6 + 1.2 * nz, 10.6, 5.7),
                    lid=(p['lid_r'], p['lid_l']), shut='tight' if p['tight'] > 0.5 else 'up' if p['happy'] > 0.5 else 'down', wide=p['wide'], look=p['look'],
                    mouth_open=p['mouth'], tongue=p['tongue'], brow=p['brow'], muzzle=7.0, mouth_at=(0.0, -22.0), shine=0.72, grin=min(1.0, max(p['grin'], p['happy'])), light=p['light'])
    return s


def _toes(s, c, Rw, r, gap):
    if (K.camera() @ (Rw @ v3(0, 0.1, 1)))[2] > 0.25:
        for t in (-gap, gap):
            s.marks.append(([c + Rw @ v3(t, y, math.sqrt(max(0, 1 - (t / r[0]) ** 2 - (y / r[1]) ** 2)) * r[2]) for y in (-0.72 * r[1], -0.4 * r[1], -0.08 * r[1])], 2.1, None, 1.0))


# --- markings: tests on places on the resting rabbit -------------------------------------------------------------------------
def ear_in(q):
    t = q[:, 1] / EAR_L
    return (q[:, 2] > 0) & (t > 0.10) & (np.abs(q[:, 0]) < np.interp(t, *zip(*EAR)) - 4.8 - 7.0 * np.clip((t - 0.80) * 6, 0, 2) ** 2)


def eye_patches(q):
    return (((np.abs(q[:, 0]) - 41) / 26) ** 2 + ((q[:, 1] - 5) / 31) ** 2 < 1) & (q[:, 2] > -26)


def saddle(q):
    return (q[:, 2] < -3) & (q[:, 1] > -9 + 0.20 * (-3 - q[:, 2]))


PINKS = [(PINK, ('ear',), ear_in)]
LOOKS = dict(
    common=K.Look(FUR, dict(tail='#FFFFFF'), PINKS),
    dutch=K.Look(FUR, dict(tail='#FFFFFF'), PINKS + [(DARK, ('skull',), eye_patches), (DARK, ('hip', 'belly'), saddle)], lash='#E3C6B3'),
)
