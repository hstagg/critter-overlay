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
    hip=(0, 62, -32), hip_p=0.0, hip_w=0.0, chest=(0, 64, 30), chest_p=4.0, chest_w=0.0, belly=1.0, fat=1.0, broad=1.0, lean=0.0,
    head=(0, 134, 50), hyaw=32.0, hpitch=4.0, hroll=0.0,
    fl=(18, 0, 28), fr=(-18, 0, 44), bl=(20, 0, -50), br=(-20, 0, -33),    # own left, own right: facing right, l is the far side
    fl_p=0.0, fr_p=0.0, bl_p=0.0, br_p=0.0, fl_w=0.0, fr_w=0.0, bl_w=6.0, br_w=6.0, knee=1.0,
    heel=0.0,                                                             # 1: sitting on its heels: the hind feet flat from toe to heel, the knees folded up into the haunch
    fit=36.0,                                                             # how far down a front leg the chest's fur runs into it
    tail=(40, 62, 78, 40), tail_w=(0, 0, 0, 0), puff=1.0, tail_k=1.0,                  # its rise at root, a third, two thirds, tip; and turn
    ear_l=0.0, ear_r=0.0, ear_wl=0.0, ear_wr=0.0,                         # tipped forward (-: back), and turned outwards
    lid_l=0.0, lid_r=0.0, wide=1.0, look=(0.0, 0.0), mouth=0.0, grin=1.0, tongue=0.0, happy=0.0, tight=0.0, press=0.0, light=1, sun=1.0,
    brow=0.0, breath=0.0,
    fl_e=0.0, fr_e=0.0,                                                   # 1: a front leg up before the face, its elbow out and forward
)
SIT = dict(
    STAND, yaw=0.0, hip=(0, 44, -17), hip_p=42.0, chest=(0, 73, 6), chest_p=64.0, belly=0.0, fat=1.03, head=(0, 140, 24), hyaw=0.0, hpitch=6.0,
    fl=(12.5, 0, 40), fr=(-12.5, 0, 40), fit=60.0, bl=(42, 0, -10), br=(-42, 0, -10), bl_w=30.0, br_w=30.0, heel=1.0,    # two straight forelegs before two round haunches
    tail=(-14, 0, 34, 88), tail_w=(62, 78, 82, 70),
)


def _along(ctrl, n):
    """n smooth values through a tail's four numbers."""
    return K.curve(np.stack([np.linspace(0, 1, len(ctrl)), np.asarray(ctrl, float)], 1), 24)[:, 1][np.linspace(0, 24 * (len(ctrl) - 1), n).round().astype(int)]


def _leg(top, foot, Rp, la, lb, pole, most=1.4, least=1.0):
    """The joint and ankle of a leg; a leg asked to reach too far stretches a little, as a cartoon's may."""
    ank = foot + Rp @ v3(0, 14, -3)
    k = min(most, max(least, np.linalg.norm(ank - top) / (la + lb - 0.5)))
    return (*K.reach_joint(top, ank, la * k, lb * k, pole), k)


CHEEK = 16.0
ROOTS = ((72, -11, 107, 1), (72, -21, 111, -22), (68, -31, 104, -51))          # today's three points: where each grows from, and its tip
NEAR, MELT = 24.0, (16, 40)                                              # the lynx's ruff: how far it stands before the shoulder, how it melts into the cheek


def locks(s, group, H, R, rows, part):
    """Pointed locks of fur on the head: rows of (root, tip, thickness[, tip thickness]), in the head's own frame."""
    for a, b, r, *end in rows:
        s.limb(group, H + R @ v3(a), H + R @ v3(b), r, *(end or [1.6]), part=part, rest=((0, 0, 0), 25))


def ring(n=22):
    """The longhair's ruff, as today's: soft tufts all the way round behind the face, each combed downwards a little."""
    out = []
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        x, y = math.cos(a), math.sin(a)
        lie = 0.16 * (1 if x > 0 else -1) * min(1.0, abs(x) * 3)
        far = 1.0 + (0.035 if i % 2 else 0.0) + 0.05 * max(0.0, -y) - 0.13 * max(0.0, y) ** 2      # lower on top, or it is a crown
        far *= 0.84 if y < -0.9 else 1.0                                # and short under the chin, where they would come out through the chest
        out.append(((x * 84, y * 66 - 3, -16), (math.cos(a - lie) * 107 * far, math.sin(a - lie) * 90 * far - 2, -20), 17, 6.5))
    return out


def model(p, kind=None):
    """kind: None, 'longhair', 'lynx' or 'royal': the shapes that differ. Colours alone are a Look."""
    s = K.Scene()
    s.sun = p['sun']                                                    # which way a coat that shines finds the light: its sheen slides over in a turn
    B = rot(p['yaw'])
    o = v3(p['x'], p['y'], p['z'])
    W = lambda q: o + B @ v3(q)
    hip, chest = v3(p['hip']), v3(p['chest'])
    lean = rot(0, 0, p['lean'])
    fat = p['fat'] * v3(p['broad'], 1, 1)                               # broad: across only, a loaf's bread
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
    low = min(1.0, max(0.0, (58 - chest[1]) / 16))                      # chest down between the forelegs: the shoulder blades stand up
    if low > 0.02:
        for sd in (1, -1):
            s.egg('torso', W(chest + Lc @ v3(sd * 15, 20 + 15 * low, -20)), v3(12, 13, 17) * (0.5 + 0.5 * low), B @ Lc, rest=((sd * 15, 30, -4), (12, 13, 17)), part='chest')
    # --- legs
    feet = {}
    for n, front in (('fl', True), ('fr', True), ('bl', False), ('br', False)):
        sd = 1 if n[1] == 'l' else -1
        foot = v3(p[n])
        Rp = rot(sd * p[n + '_w'], p[n + '_p'])
        if front:
            top = chest + Lc @ v3(sd * 19, -8, 4)
            low = min(1.0, max(0.0, (62 - chest[1]) / 22))             # chest down: the elbows stand up beside it
            e = p[n + '_e']
            e1 = min(1.0, e)
            pole = v3(sd * (0.2 + 0.5 * low), 1.1 * low, -1) * (1 - e1) + v3(sd * 0.5, -1.0, 0.2) * e1
            j, ank, k = _leg(top, foot, Rp, 25, 23, tuple(pole), 1.7 + 0.7 * e, 1 + 0.95 * e)
            s.group(n, k=8, into='torso', kin=15 + 12 * e1, root=W(top), reach=p['fit'] + 70 * e1)      # a raised arm folds back over its shoulder, and is part of the chest there
            s.limb(n, W(top), W(j), 15, 11.5, part='leg-front', rest=((0, 0, 0), 25))
            s.limb(n, W(j), W(ank), 11.5, 10.5, part='leg-front', rest=((0, 25, 0), 23))
        else:
            top = hip + Lh @ v3(sd * (24 + 22 * (p['broad'] - 1)), -8, 4)         # lying down, the haunches spread with the belly
            h = float(ease(p['heel'])) * min(1.0, max(0.0, 1.4 - foot[1] / 20))         # a foot in the air has let go of the ground
            heel = foot + Rp @ (v3(0, 14, -3) * (1 - h) + v3(0, 10, -27) * h)
            j, ank, k = _leg(top, heel - Rp @ v3(0, 14, -3), Rp, 27, 25, (sd * 0.45, 0.15 + 0.9 * h, p['knee']))
            s.group(n, k=10, into='torso', kin=15 + 3 * h, root=W(top + Lh @ v3(0, 6, 0)), reach=36 + 12 * h)
            m = top * 0.5 + j * 0.5 + Lh @ v3(sd * 3, 2, 0) + h * v3(sd * 3, -5, 0)
            th = unit(j - top)
            s.egg(n, W(m), (v3(17, 25, 23) + h * v3(5, 4, 6)) * p['fat'], B @ K.aim(th, Lh[:, 2]), part='thigh', rest=((sd * 26, -8, -34), (17, 25, 23)))
            s.limb(n, W(j), W(ank), 12.5, 10.5, part='leg-back', rest=((0, 25, 0), 25))
            if h > 0.02:                                                # the long flat foot, under the haunch and a part of its own there
                s.group(n + '-foot', k=8, into=n, kin=max(2.0, 14 * (1 - h)), root=W(ank), reach=60)
                s.limb(n + '-foot', W(ank), W(foot + Rp @ v3(0, 9.5 - 1.5 * h, 0)), 10.5 - 1.5 * h, 9.5 - 1.5 * h, part='leg-back', rest=((0, 25, 0), 25))
        flat = 0.0 if front else 1.5 * h
        c, Rw = W(foot + Rp @ v3(0, 9.5 - flat, 5)), B @ Rp
        s.egg(n + '-foot' if not front and h > 0.02 else n, c, (13.5, 9.5 - flat, 16.5), Rw, part='paw-front' if front else 'paw-back', rest=((0, 0, 0), (13.5, 9.5, 16.5)))
        feet[n] = (W(foot), W(foot)[1] < 0.4 and abs(p[n + '_p']) < 12)
        tucked = chest[1] < 46 and foot[2] - chest[2] < 14 if front else p['heel'] > 0.5      # under the chest or the haunch: no toes to see
        for t in () if tucked else (-4, 4):
            a = [c + Rw @ v3(t, y, math.sqrt(max(0, 1 - (t / 13.5) ** 2 - (y / 9.5) ** 2)) * 16.5) for y in (-7, -4.5, -1.5)]
            if (K.camera() @ (Rw @ v3(t * 0.06, 0.1, 1)))[2] > 0.45:
                s.marks.append((a, 2.3, None, 1.0))
    # --- tail
    N, seg = 11, 10.4 * p['tail_k']
    puff = p['puff'] * (1.65 if kind == 'longhair' else 1.0)
    q = hip + Lh @ v3(0, 13, -35)
    s.group('tail', k=6, into='torso', kin=9, root=W(q), reach=16)
    bones = [W(q)]
    for i, (e, a) in enumerate(zip(_along(p['tail'], N), _along(p['tail_w'], N))):
        e, a = math.radians(e), math.radians(a + p['hip_w'])
        q2 = q + v3(-math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)) * seg
        r = lambda t: (9.6 + 1.6 * math.sin(math.pi * min(1, t * 1.15))) * (1 + (puff - 1) * min(1, 3 * t))
        s.limb('tail', W(q), W(q2), r(i / N), r((i + 1) / N), part='tail', rest=((0, i * 10.4, 0), 10.4), fluff=(5.5, 19) if kind == 'longhair' and i else (7.0 * min(1.0, (puff - 1) / 0.75), 17) if puff > 1.1 and i else None)      # a fright: a bottle brush
        q = q2
        bones.append(W(q))
    # --- head
    H = W(p['head'])
    R = rot(p['hyaw'], p['hpitch'], p['hroll'])
    s.group('head', k=12, inner=3 if K.OLD_HEADS else 60)                     # where the muzzle folds on the cheek: no second line inside the edge
    sk = SKULL * v3(1 - p['press'], 1 + 0.5 * p['press'], 1 - p['press'])                  # pressed against something, it gives
    Hs, sk = K.skull(H, R, sk)
    s.egg('head', Hs, sk, R, part='skull', rest=((0, 0, 0), SKULL))
    s.egg('head', H + R @ v3(0, -30, 55), (27, 17, 23), R, part='skull', rest=((0, -30, 55), (27, 17, 23)))
    for sd, k, tw in ((1, 'ear_l', 'ear_wl'), (-1, 'ear_r', 'ear_wr')):
        g = 'ear' + ('l' if sd > 0 else 'r')
        s.group(g, k=5)
        E = R @ rot(0, 0, sd * 15) @ rot(sd * (16 + p[tw]), p[k] * -1.0)
        a = H + R @ v3(sd * 52, 41, -6)
        near = E @ v3(0, 0, 1)
        s.limb(g, a, a + E @ v3(0, 25, 0), 28.5, 19.5, flat=0.55, near=near, part='ear', rest=((0, 0, 0), 25))
        s.limb(g, a + E @ v3(0, 25, 0), a + E @ v3(sd * -1, 45.5, 0), 19.5, 8.8, flat=0.55, near=near, part='ear', rest=((0, 25, 0), 21))
        if kind == 'lynx':
            s.group('tuft' + g, k=1.0)
            s.limb('tuft' + g, a + E @ v3(-6, 46, 1), a + E @ v3(6, 46, 1), 5.6, 5.6, part='tuft', near=near, rest=((0, 0, 0), 25))
            for dx, up, r in ((sd * -11, 66, 5.2), (sd * 1, 80, 6.0), (sd * 13, 65, 5.2)):
                s.limb('tuft' + g, a + E @ v3(dx * 0.5, 45, 1), a + E @ v3(dx, up, -1), r, 1.4, part='tuft', near=near, rest=((0, 0, 0), 25))
    if kind == 'longhair':
        s.group('ruff', k=4)
        s.egg('ruff', H + R @ v3(0, -4, -16), (95, 74, 24), R, part='ruff')
        locks(s, 'ruff', H, R, ring(), 'ruff')
    if kind in ('lynx', 'royal'):
        eye = K.camera().T @ v3(0, 0, 1)                                    # towards us: a shift along it changes what a lock covers, not where it is drawn
        side = (R.T @ eye)[0]
        for sd, g in ((-1, 'cheekr'), (1, 'cheekl')):
            near = min(1.0, max(0.0, (sd * side - 0.12) / 0.3)) * NEAR              # so the near side of the ruff lies over the shoulder, however low the head is
            near = max(near, NEAR * min(1.2, max(0.0, (sd * side - 0.02) / 0.2)) * min(1.0, max(0.0, (96 - H[1]) / 12)) * min(1.0, max(0.0, (0.5 - sd * side) / 0.15)))      # chin on its paws, a small turn is enough: half over the cheek, its lowest point came loose
            f = min(1.0, max(0.0, (sd * side + 0.34) / 0.28)) * (1 - 0.30 * near / max(NEAR, 1e-6))                       # and the far side goes in behind the face before only its outline shows
            on = float(ease((abs(side) - 0.70) / 0.25))                           # quite side on it lies flat against the cheek, a little fur and no more
            near, f = near * (1 - 0.75 * on) * min(1.0, max(0.0, ((R.T @ eye)[2] + 0.15) / 0.3)), f * (1 - 0.8 * on)      # and from behind it is not brought forward
            s.group(g, k=1.5, into='head', kin=CHEEK * on + 0.01, root=H + R @ v3(sd * 66, -22, -8) + eye * near, reach=MELT[1])
            for x, y, X, Y in ROOTS:
                s.limb(g, H + R @ v3(sd * x * min(1.0, 0.78 + 0.5 * f), y, -24) + eye * near, H + R @ v3(sd * (x + (X - x) * f), y + (Y - y) * f, -27) + eye * near, 2 + 13 * f, 1.6, part='cheeks', rest=((0, 0, 0), 25))
    if kind == 'royal':
        s.group('gem', k=0.8)
        up = R @ rot(0, 40)
        G = H + up @ v3(0, 3, 75)
        for dx in (-4.2, 4.2):
            s.egg('gem', G + up @ v3(dx, 2.4, 0), (4.6, 4.8, 4.2), up, part='gem', rest=((dx, 3, 0), (4.6, 4.8, 4.2)))
        s.limb('gem', G + up @ v3(0, -1.6, 0), G + up @ v3(0, -11.5, 0), 5.6, 1.0, part='gem', rest=((0, -5, 0), 6))
    near = lambda q: (K.camera() @ (q - H))[2]                          # what crosses the face is saved again, to lay over a hat
    s.over = [n for n in ('fl', 'fr', 'bl', 'br') if near(feet[n][0]) > 20 and np.hypot(*(K.camera() @ (feet[n][0] - H))[:2]) < 92 and p[n][1] > 24]
    if any(near(q) > 60 and np.hypot(*(K.camera() @ (q - H))[:2]) < 88 for q in bones[4:]):
        s.over.append('tail')
    nose_way = unit(v3(p['head']) - chest)
    s.record = dict(head=(H, SKULL, R), body=W(mid), feet=feet, bones={'tail': bones},
                    anchors=dict(paw=W(v3(p['fr']) + v3(0, 8, 10)), mouth=H + R @ v3(0, -34, 80),
                                 scruff=W(chest + nose_way * 30) - R @ v3(0, 0, 30), tail=bones[-1]),
                    neck=(W(chest * 0.45 + v3(p['head']) * 0.55) - v3(0, 26, 0), B @ K.aim(nose_way), 38),
                    chest=(W(chest) + B @ Lc @ v3(0, -30, 26), B @ Lc, 30))
    s.face = K.Face(Hs, R, sk, EYES, nose=NOSE, mouth=MOUTH, blush=(62, -28, 15, 8), whiskers=WHISKERS,
                    lid=(p['lid_r'], p['lid_l']), shut='tight' if p['tight'] > 0.2 else 'up' if p['happy'] > 0.5 else 'down', wide=p['wide'], look=p['look'],
                    mouth_open=p['mouth'], tongue=p['tongue'], brow=p['brow'], muzzle=6.0, light=p['light'], grin=p['grin'])
    return s


# --- markings: tests on places on the resting kitten ----------------------------------------------------------------------
def muzzle(q):
    return (q[:, 2] > 0) & ((q[:, 0] / 34) ** 2 + ((q[:, 1] + 31) / 22) ** 2 < 1)


def bib(q):
    return ((q[:, 0] / 31) ** 2 + ((q[:, 2] - 8) / 50) ** 2 < 1) & (q[:, 1] < -10)


def ear_in(q):
    t = (q[:, 1] + 16) / 57
    return (q[:, 2] > 0) & (t > 0) & (np.abs(q[:, 0]) < 17.5 * np.maximum(1 - t, 0) ** 0.6)


def bars(q):
    """The three stripes on the brow and two on each cheek."""
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    m = np.zeros(len(q), bool)
    for cx, a, b in ((-12, 40, 61), (0, 40, 65), (12, 40, 61)):
        bend = np.sign(cx) * 2.4 * (1 - ((2 * y - a - b) / (b - a)) ** 2)                          # a little bowed, round at the ends; the same either way round, for the turn
        m |= ((x - cx - np.where(np.abs(2 * y - a - b) < b - a, bend, 0)) ** 2 + np.maximum(np.maximum(a - y, y - b), 0) ** 2 < 2.6 ** 2) & (z > 0)
    for cx, a in ((-13, 23), (0, 17), (13, 23)):                                          # down the nape
        m |= ((x - cx) ** 2 + np.maximum(np.maximum(a - y, y - 45), 0) ** 2 < 2.7 ** 2) & (z < 0)
    for v, sl, u in ((3, -0.18, 72), (-6, 0, 74)):
        m |= ((y - v - sl * (np.abs(x) - 80)) ** 2 + np.maximum(u - np.abs(x), 0) ** 2 < 2.3 ** 2) & (z > -14)
    return m


def saddle(q):
    """Three stripes over the haunches, longest in the middle: all on the part that swings as one, or they smear in the wiggle."""
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    m = np.zeros(len(q), bool)
    for cz, dn in ((-14, 14), (-27, 12), (-40, 16)):
        m |= (np.abs(z - cz - 0.12 * (40 - y)) < 2.7) & (y > dn)
    return m


def tabby(coat, dark, **k):
    return K.Look(coat, {'paw-front': CREAM},
                  [(dark, ('tail',), lambda q: q[:, 1] > 88), (CREAM, ('skull',), muzzle), (dark, ('skull',), bars), (dark, ('hip', 'belly'), saddle),
                   (CREAM, ('hip', 'belly', 'chest'), bib), (PINK, ('ear',), ear_in)], **k)


def blot(at, r, across=None):
    """A soft-edged patch: an egg on the resting animal. across: only that side of it, -1 its right (screen left, facing us)."""
    c, r = np.array(at, np.float32), np.array(r, np.float32)
    return lambda q: ((((q - c) / r) ** 2).sum(-1) < 1) & (True if across is None else q[:, 0] * across > 0)


def calico():
    """White, with today's two patches on the head, and on the body one over the shoulders and one on a haunch."""
    orange, dark = '#F2A65E', '#4A4048'
    return K.Look('#FFF8F0', {'paw-front': CREAM}, [
        (orange, ('skull',), blot((-51, 33, 20), (41, 31, 70))), (dark, ('skull',), blot((57, 15, 20), (34, 33, 72))),
        (CREAM, ('skull',), muzzle), (orange, ('hip', 'belly', 'chest'), blot((0, 27, 4), (60, 24, 24))),
        (dark, ('hip', 'belly'), blot((-22, 16, -50), (46, 24, 22))), (dark, ('tail',), lambda q: q[:, 1] > 92),
        (CREAM, ('hip', 'belly', 'chest'), bib), (PINK, ('ear',), ear_in)], handed=True)


LOOKS = {
    'common': tabby('#F6C28F', '#E89A5B'),
    'calico': calico(),
    'grey_tabby': tabby('#BDB8BE', '#8E8992'),
    'tuxedo': tabby('#4A4048', '#4A4048', lash='#C9ADA0'),
    'snow': tabby('#FBF8F6', '#E4DDE2', iris='#6FB7E8', glow=True),
}
