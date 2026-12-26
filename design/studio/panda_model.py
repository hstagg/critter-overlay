"""The panda as soft solids: a pose (a flat dict of numbers) in, a kit.Scene out.

It is today's panda (studio round 3, option 1): the same face, ears, patches, blush, pink pads, black legs and shoulder
band, in the same sizes, given a back, a side and a weight. The names in a pose are the kitten's, so kit_act works on it:
places are in its own frame (X its left, Y up from the ground, Z ahead), turned by `yaw`; the head's turn is as the
viewer sees it. What is its own: `broad` (it spreads when it sits), `cheek` (its face pressed flatter), `dizzy`
and `sprig`.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
from kit import v3, unit, rot

K.size(0.66)                                                             # critter_scale in godot/critters/panda.gd
SKULL = v3(70.5, 58.5, 58.5)
EYES = (28.8, 4.0, 10.5, 10.5)
NOSE = [(-8.6, -11.6), (0, -8.8), (8.6, -11.6), (5.2, -18.4), (0, -21.6), (-5.2, -18.4)]
MOUTH = [[(-8, -28), (-4, -31.8), (0, -28)], [(0, -28), (4, -31.8), (8, -28)]]

STAND = dict(
    yaw=90.0, x=0.0, y=0.0, z=0.0,                                       # facing right
    hip=(0, 61, -29), hip_p=1.0, hip_w=0.0, chest=(0, 62, 29), chest_p=1.0, chest_w=0.0, belly=-1.0, broad=1.0, fat=1.0, lean=0.0,
    head=(0, 111, 63), hyaw=36.0, hpitch=5.0, hroll=0.0,
    fl=(24, 0, 35), fr=(-24, 0, 25), bl=(26, 0, -36), br=(-26, 0, -27),   # own left, own right: facing right, l is the far side
    fl_p=0.0, fr_p=0.0, bl_p=0.0, br_p=0.0, fl_w=-16.0, fr_w=-16.0, bl_w=5.0, br_w=5.0,
    elbow=(0.5, -0.4, -1.0), knee=(0.75, 0.3, 1.0),                       # which way they bend
    ear_l=0.0, ear_r=0.0,                                                # + pricked forward, - folded back and out
    lid_l=0.0, lid_r=0.0, wide=1.0, look=(0.0, 0.0), mouth=0.0, grin=1.0, light=1, tongue=0.0, happy=0.0, tight=0.0, brow=0.0, dizzy=0.0, spin=0.0, breath=0.0, cheek=0.0, sprig=1.0,
)
SIT = dict(
    STAND, yaw=0.0, hip=(0, 46, -14), hip_p=66.0, chest=(0, 95, 0), chest_p=84.0, belly=0.0, broad=1.42, fat=1.04, head=(0, 138, 17), hyaw=0.0, hpitch=7.0,
    fl=(39, 52, 36), fr=(-39, 52, 36), fl_p=-62.0, fr_p=-62.0, fl_w=-12.0, fr_w=-12.0, elbow=(0.7, -0.2, 0.1),
    bl=(45, 14, 42), br=(-45, 14, 42), bl_p=82.0, br_p=82.0, bl_w=10.0, br_w=10.0, knee=(1.0, 0.6, 0.2),
)


def _apart(p):
    """A forepaw going down past a hind foot, or up past it, goes round the inside of it: neither passes through the other."""
    w = float(K.ease((p['hip_p'] - 6) / 12))
    if w <= 0:
        return p
    p = dict(p)
    for f, b, sd in (('fl', 'bl', 1), ('fr', 'br', -1)):
        a = v3(p[f]) + rot(sd * p[f + '_w'], p[f + '_p']) @ v3(0, 10, 3)
        c = v3(p[b]) + rot(sd * p[b + '_w'], p[b + '_p']) @ v3(0, 11, 2)
        d, g = (a - c) / v3(30, 19, 31), sd * (c[0] - a[0])
        q = 1 - d[1] ** 2 - d[2] ** 2
        r = 30 * math.sqrt(q) if q > 0 else 0.0
        need = (r - g) * float(K.ease((g + r) / r)) * float(K.ease((28 - p[b][1]) / 8)) if r > abs(g) else 0.0      # nought if it is well outside already, or the foot is up in the air
        if need > 0:
            k = 0.6 * float(K.ease(p[f][1] / 10))                        # a planted one stays where it is
            p[f] = (p[f][0] - sd * k * need * w, *p[f][1:])
            p[b] = (p[b][0] + sd * (1 - k) * need * w, *p[b][1:])
    return p


def _leg(top, ank, la, lb, pole):
    """The joint and ankle of a leg; a leg asked to reach too far stretches a little, as a cartoon's may."""
    k = min(1.4, max(1.0, np.linalg.norm(ank - top) / (la + lb - 0.5)))
    return K.reach_joint(top, ank, la * k, lb * k, pole)


def _through(c, R, bones):
    """How far the leg stands out through a sole that faces us."""
    C, most = K.camera(), 0.0
    for u, v in ((0, -3), (0, 5), (0, -11), (8, -3), (-8, -3), (0, 12), (8, 11), (-8, 11)):
        p = C @ (c + R @ v3(u, -9, v))
        for a, b, r0, r1 in bones:
            for t in np.linspace(0, 1, 9):
                q, r = C @ (a + (b - a) * t), r0 + (r1 - r0) * t
                d = r * r - (p[0] - q[0]) ** 2 - (p[1] - q[1]) ** 2
                if d > 0:
                    most = max(most, float(q[2] + d ** 0.5 - p[2]))
    return min(9.0, most + 3.0) if most > 0 else 0.0


def model(p, version=''):
    s = K.Scene()
    B = rot(p['yaw'])
    o = v3(p['x'], p['y'], p['z'])
    W = lambda q: o + B @ v3(q)
    hip, chest = v3(p['hip']), v3(p['chest'])
    lean = rot(0, 0, p['lean'])
    fat, wd, br = p['fat'], p['broad'], 1 + 0.022 * p['breath']
    # --- the body: bottom, tummy, shoulders, one soft surface
    s.group('torso', k=17)
    Lh, Lc = lean @ rot(p['hip_w'], p['hip_p']), lean @ rot(p['chest_w'], p['chest_p'])
    s.egg('torso', W(hip), v3(46 * wd, 43, 41) * fat, B @ Lh, rest=((0, 0, -29), (46, 43, 41)), part='hip')
    d = chest - hip
    n = np.linalg.norm(d)
    u, up = unit(d), unit(Lh[:, 1] + Lc[:, 1])
    side = unit(np.cross(up, u))
    Rm = np.stack([side, unit(np.cross(u, side)), u], 1)
    mid = (hip + chest) / 2 + Rm @ v3(0, p['belly'], 0)
    s.egg('torso', W(mid), v3(47 * wd * br, 44 * br, max(34, n * 0.70)) * fat, B @ Rm, rest=((0, 0, 0), (47, 44, 40)), part='belly')
    s.egg('torso', W(chest), v3(41 * (1 + (wd - 1) * 0.55) * br, 41 * br, 36) * fat, B @ Lc, rest=((0, 0, 29), (41, 41, 36)), part='chest')
    H = W(p['head'])
    R = rot(p['hyaw'], p['hpitch'], p['hroll'])
    s.limb('torso', W(chest + Lc @ v3(0, 2, 6)), H - R @ v3(0, 6, 12), 33, 30, part='neck')
    # --- legs
    p, feet, soles = _apart(p), {}, {}
    for n, front in (('fl', True), ('fr', True), ('bl', False), ('br', False)):
        sd = 1 if n[1] == 'l' else -1
        L = Lc if front else Lh
        Rp, foot = rot(sd * p[n + '_w'], p[n + '_p']), v3(p[n])
        if front:                                                        # a paw brought to its face rests on it, never in it
            q = R.T @ (W(foot + Rp @ v3(0, 10, 3)) - H)
            k = float(np.linalg.norm(q / SKULL))
            if k < 1.10:
                foot = foot + B.T @ (R @ (q * (1.10 / max(k, 0.05) - 1)))
        pole = v3(p['elbow'] if front else p['knee']) * v3(sd, 1, 1)
        if front:
            top = chest + Lc @ v3(sd * (26 + 18 * (wd - 1)), -4, 6)
            j, ank = _leg(top, foot + Rp @ v3(0, 12, -4), 27, 26, pole)
            ra, rb, rc, part, r = 18.5, 15, 10.5, 'paw-front', (15.8, 10, 17)
        else:
            top = hip + Lh @ v3(sd * (25 + 26 * (wd - 1)), -9, 4)
            j, ank = _leg(top, foot + Rp @ v3(0, 14.5, -7), 25, 24, pole)
            ra, rb, rc, part, r = 21, 16.5, 10.5, 'paw-back', (20, 11, 20)
        s.group(n, k=9, into='torso', kin=12, root=W(top), reach=34)
        if not front:
            s.egg(n, W(hip + Lh @ v3(sd * (29 + 26 * (wd - 1)), -10, 4)), v3(19, 27, 25), B @ Lh, part='leg')
        s.limb(n, W(top), W(j), ra, rb, part='leg')
        s.limb(n, W(j), W(ank), rb, rc, part='leg')
        foot = ank - Rp @ (v3(0, 12, -4) if front else v3(0, 14.5, -7))
        c = foot + Rp @ v3(0, 10 if front else 11, 3 if front else 2)
        if not front:                                                    # its own bent knee never comes through its sole: the foot stands clear of it
            face = float(np.clip((-(K.camera() @ B @ Rp)[2, 1] - 0.55) / 0.25, 0, 1))
            if face > 0:
                bones = [(W(top), W(j), ra, rb), (W(j), W(ank), rb, rc), (W(hip + Lh @ v3(sd * (29 + 26 * (wd - 1)), -10, 4)),) * 2 + (24, 24)]
                c = c - Rp @ v3(0, face * _through(W(c), B @ Rp, bones), 0)
        s.egg(n, W(c), r, B @ Rp, part=part, rest=((0, 0, 0), r))
        soles[n] = (W(c), B @ Rp, max(r))
        feet[n] = (W(foot), W(foot)[1] < 0.4 and abs(p[n + '_p']) < 12)
    y = abs((p['yaw'] + 180) % 360 - 180)                                # seen from the side as it stands, or from behind; at a slant its curl breaks into a hook and a tick, so it grows and shrinks with the turn
    beside = K.ease((y - 56) / 14) * (1 - K.ease((y - 108) / 14)) * K.ease((p['hip'][1] - 48) / 8) * (1 - K.ease((math.sin(math.radians(p['hip_p'])) - 0.45) / 0.3))
    g = float(max(beside, K.ease((y - 146) / 12)))
    if g > 0.02:
        s.group('tail', k=6, into='torso', kin=9, root=W(hip + Lh @ v3(0, 24, -32)), reach=15)          # a flat tuft that hangs, joined along its top
        up = lambda q: v3(q[0], max(q[1], 14.0 + max(0.0, p['y'])), q[2])      # sat on, it is squashed up behind, never under the floor; lifted, it stays as high on its body
        deep = 16 * (1 - g)
        s.limb('tail', up(W(hip + Lh @ v3(0, 22, -31 + deep))), up(W(hip + Lh @ v3(0, 8 + deep * 0.6, -41 + deep * 1.3))), 9, 11.5, flat=0.7, near=B @ Lh @ v3(0, 0, -1), part='tail')
    # --- head
    q = 1 + 0.10 * p['cheek']
    sk = SKULL * v3(q ** 0.5, 1 / q, q ** 0.5)
    s.group('head', k=11, inner=24)                                         # its muzzle is part of its face: no line where it stands out from the cheek
    Hs, sk = K.skull(H, R, sk)                                              # it keeps its size as it turns
    s.egg('head', Hs, sk, R, part='skull', rest=((0, 0, 0), SKULL))
    s.egg('head', H + R @ v3(0, -21, 41), (22.5, 15.5 + 2 * p['mouth'], 22), R, part='skull', rest=((0, -21, 41), (22.5, 15.5, 22)))
    for sd, k in ((1, 'ear_l'), (-1, 'ear_r')):
        g = 'ear' + ('l' if sd > 0 else 'r')
        s.group(g, k=4)
        e = -p[k]                                                        # folded back: out and down as well
        flat = min(1.0, max(0.0, (e - 30) / 60))                         # in a roll they lie flat against the back of its head
        E = R @ rot(sd * (14 + 62 * flat), 0, sd * (38 + max(0, min(e, 30)) * 0.9)) @ rot(0, min(e, 30) if e > 0 else e)
        s.egg(g, H + R @ (v3(sd * (57.5 + max(0, e) * 0.10), 47 - max(0, e) * 0.16, -6) * (1 - flat) + v3(sd * 0.80, 0.30, -0.52) * SKULL * 1.03 * flat), (17.5, 17.5, 11.5), E, part='ear')
    if version == 'bamboo':
        t = p['sprig']                                                  # which way it sticks out: it slides through as the panda turns round
        a, b = H + R @ v3(-36 * t, -20 - 6 * (1 - abs(t)), 83), H + R @ v3(28 * t, -42 + 6 * (1 - abs(t)), 85)
        s.group('stem', k=1, ink=False)
        s.limb('stem', a, b, 4.2, 4.2, part='stem', rest=((0, 0, 0), 68))
        s.group('leaf', k=1, ink=False)
        s.egg('leaf', b - R @ v3(3.0 * t, 11.5, -1), (4.6, 11.5, 2.6), R @ rot(0, 0, 22 * t), part='leaf')                # it hangs from the free end, clear of its nose
    # --- the record
    C = K.camera()
    hc = C @ H
    for n, (c, Rw, r) in soles.items():                                  # a paw in front of its face goes over a hat or glasses
        a = C @ c
        low = r * 0.4 if n[0] == 'f' else -SKULL[1] * 0.5                # a back paw only up at its face, in the roll: just under its chin it blinked on and off over a scarf
        if a[2] > hc[2] and abs(a[0] - hc[0]) < SKULL[0] + r and -SKULL[1] - low < a[1] - hc[1] < SKULL[1] + r * 0.4:
            s.over = (*s.over, n)
    up2 = unit(v3(p['head']) - chest)
    grip = 'fr'
    throat = W(chest * 0.38 + v3(p['head']) * 0.62) - v3(0, 22, 0)
    throat[1] = max(throat[1], 50.0)                                     # lying down, a scarf rests on the paws and not under the floor
    s.record = dict(head=(H, SKULL, R), body=W(mid), feet=feet,
                    anchors=dict(paw=soles[grip][0] + soles[grip][1] @ v3(0, -8, 8), mouth=H + R @ v3(0, -30, 64), scruff=W(chest + up2 * 34) - R @ v3(0, 0, 30),
                                 tail=W(hip + Lh @ v3(0, 13, -46))),
                    neck=(throat, B @ K.aim(up2), 42),
                    chest=(W(chest) + B @ Lc @ v3(0, -28, 26), B @ Lc, 34), grip=(soles[grip][0], soles[grip][1], 16))
    ahead = C @ R @ unit([0, -0.35, 1.0])
    gone = (R[1, 1] < 0.75 and ahead[2] < 0.34) or ahead[2] < -0.05      # head over heels, a nose at the very edge is a scrap of line
    C = K.camera()

    def under(v):
        """Is that place on its face behind a paw? Its lines would show through, as a paw lies right on them."""
        m = C @ (H + R @ v3(0, v, 60))
        return any(np.hypot(*(m - C @ c)[:2]) < 15 and (C @ c)[2] > m[2] - 14 for n, (c, _, _) in soles.items() if n[0] == 'f')
    s.face = K.Face(Hs, R, sk, EYES, nose=() if gone or under(-12.0) else NOSE, mouth=() if gone or under(-25.0) or (version == 'bamboo' and p['mouth'] < 0.04) else MOUTH, mouth_at=(0.0, -25.0), muzzle=5.0,
                    lid=(p['lid_r'], p['lid_l']), shut='tight' if p['tight'] > 0.5 else 'up' if p['happy'] > 0.5 else 'down', wide=p['wide'], look=p['look'], mouth_open=p['mouth'], grin=p['grin'], light=p['light'], tongue=p['tongue'],
                    brow=p['brow'], eye=lambda *a: (_pads(a[0], soles), _eye(*a, dizzy=p['dizzy'], spin=p['spin'])), gone=lambda sd: _turned(R, sd))
    return s


PADS = {'b': (9.8, 9.6, 8.3, 3.4, 12.4, 10.0), 'f': (7.6, 6.8, 6.3, 2.7, 8.8, 9.0)}


def _pads(cv, soles):
    """The pink pads, each one whole shape laid on its sole, on any foot turned to face us. As markings on the round foot they came out in splinters."""
    C, names = K.camera(), list(cv.g.scene.groups)
    for n, (c, R, _) in soles.items():
        M = C @ R
        s = float(K.ease((-M[2, 1] - 0.30) / 0.36))                     # they close up as the sole turns away; none is there one frame and gone the next
        if s < 0.25:
            continue
        w, h, cx, toe, z0, deep = PADS[n[0]]
        q = C @ (c - R @ v3(0, deep, 0))
        win = cv.window(q[0] - 24, q[1] - 24, q[0] + 24, q[1] + 24)
        if win is None:
            continue
        at, X, Y = win
        x, y, (a, b, d, e) = X - q[0], Y - q[1], (M[0, 0], M[0, 2], M[1, 0], M[1, 2])
        k = a * e - b * d
        u, v = (e * x - b * y) / k / s, (a * y - d * x) / k / s                  # where on the sole that dot of the picture is
        m = (u / w) ** 2 + ((v + 3) / h) ** 2 < 1
        for i in (-1, 0, 1):
            m |= (u - i * cx) ** 2 + (v - z0 + abs(i) * 1.5) ** 2 < toe * toe
        cv.put(at, m, '#F4A9A8', only=names.index(n))


def _turned(R, sd):
    """Head over heels, has that eye turned away? It goes before it is edge on, and a lens before it goes too."""
    return R[1, 1] < 0.93 and (K.camera() @ R @ unit([sd * 0.40, 0.08, 0.92]))[2] < (0.55 if R[1, 1] < 0.6 else 0.44)


def _eye(cv, f, look, sd, q, ac, up, wd, lid, head, dizzy=0.0, spin=0.0):
    """A tilted black patch and in it a round eye ringed with white. The patch slides with the eye as the head turns, so
    the face keeps its spacing, and only the eye inside follows a look."""
    if wd < 0.24 or _turned(f.R, sd):                                    # nearly edge on: gone, not a row of dashes
        return
    lx, ly = f.look
    w = cv.window(q[0] - 46, q[1] - 46, q[0] + 46, q[1] + 46)
    if w is None:
        return
    at, X, Y = w
    x = ((X - q[0]) * ac[0] + (Y - q[1]) * ac[1]) / wd
    y = (X - q[0]) * up[0] + (Y - q[1]) * up[1]
    px, py = x + lx, y + ly - 1.4                                        # the patch does not follow a look
    a, b = math.sin(math.radians(35)), math.cos(math.radians(35))
    patch = ((px * sd * a - py * b) / 23.2) ** 2 + ((px * sd * b + py * a) / 17.8) ** 2 < 1
    cheek = ((px * sd - 17.5) / 13.2) ** 2 + ((py + 20.5) / 6.4) ** 2 < 1
    cv.put(at, cheek, look.blush, 0.55, only=head)
    cv.put(at, patch, look.black, only=head)
    cv.put(at, patch & cheek, look.blush, 0.30, only=head)
    r = 10.5 * f.wide
    d = np.hypot(x, y)
    if dizzy > 0.5 and lid <= 0.84:
        cv.put(at, d < r + 2.2, look.ring, only=head)
        t = (d / 4.2 - (np.degrees(np.arctan2(y, x)) * sd + spin) / 360.0) % 1.0
        cv.put(at, (d < r + 0.6) & (t < 0.42), look.eye, only=head)
        return
    if lid > 0.84 and f.shut == 'tight':                                 # screwed up at a knock: > <
        P = [(q[0] + a * wd * ac[0] + b * up[0], q[1] + a * wd * ac[1] + b * up[1]) for a, b in ((sd * 6.5, 6.5), (-sd * 6.0, 0.0), (sd * 6.5, -6.5))]
        cv.stroke(P, 3.8, look.ring, only=head)
        return
    if lid > 0.84:
        s = 1 if f.shut == 'up' else -1
        arc = s * (3.4 - 5.4 * (x / 10.5) ** 2)
        cv.put(at, (np.abs(x) < 11) & (np.abs(y - arc) < 1.9 * np.sqrt(1 + (1.03 * x / 10.5) ** 2)), look.ring, only=head)
        return
    top = 99.0 if lid < 0.02 else (r + 2.2) * (1 - 2 * lid) - 0.10 * x * x / r + f.brow * x * sd * 0.3      # the lid comes down over a round eye
    low = -99.0
    if f.shut == 'up' and lid > 0.02:                                    # a smile pushes up from below instead
        top, low = 99.0, -(r + 2.2) * (1 - 2 * lid) + 0.10 * x * x / r
    ball = (y < top) & (y > low)
    cv.put(at, ball & (d < r + 2.2), look.ring, only=head)
    cv.put(at, ball & (d < r), look.eye, only=head)
    k = max(0.62, wd)
    sx = (X - q[0]) * f.light
    cv.put(at, ball & ((sx / k + r * 0.35) ** 2 + (y - r * 0.38) ** 2 < (r * 0.42) ** 2), '#FFFFFF', only=head)
    cv.put(at, ball & ((sx / k - r * 0.40) ** 2 + (y + r * 0.36) ** 2 < (r * 0.20) ** 2), '#FFFFFF', only=head)


# --- markings: tests on places on the resting panda --------------------------------------------------------------------------
def band(q):
    """The black over its shoulders, down round the root of each arm. Its front edge draws back as it comes down, or from the front it was a dark tooth on the chest,
    and it ends round, not cut off flat, or its corner shows as a thorn inside the elbow when it leans;
    and it leaves out the middle of the chest's front, which shows as a dark tick between the arm and the chin when the head is up."""
    z, a = q[:, 2] - 29, np.degrees(np.arctan2(np.abs(q[:, 0]), q[:, 1]))
    over = ((z < 8) | (np.hypot(q[:, 0], q[:, 1]) > 35)) & (z > -20 + 5 * np.cos(np.radians(a))) & (z < 20 - 14 * np.clip((a - 40) / 58, 0, 1) ** 2) & (a < 98)
    return over | (a >= 98) & (((a - 98) / 34) ** 2 + ((z + 7.5) / 13.5) ** 2 < 1)


def muzzle(q):
    return (q[:, 2] > 0) & ((q[:, 0] / 21) ** 2 + ((q[:, 1] + 20.0) / 14) ** 2 < 1)


def mix(a, b, t):
    v = K.rgb(a) * (1 - t) + K.rgb(b) * t
    return '#%02X%02X%02X' % tuple(int(round(float(c))) for c in v)


def look(white, black, muz, nose):
    b = dict.fromkeys(('leg', 'paw-front', 'paw-back', 'ear'), black)
    L = K.Look(white, {**b, 'stem': '#9CCB6B', 'leaf': '#A9D873'}, [
        (black, ('hip', 'belly', 'chest'), band), (muz, ('skull',), muzzle),
        ('#6E9F45', ('stem',), lambda q: np.abs(q[:, 1] - 30) < 1.6)], nose=nose)
    L.black, L.ring = black, '#FBF7F2'
    return L


LOOKS = {'common': look('#FFFDF8', '#3B3437', '#F5EFE6', '#3B3437'), 'brown': look('#FBF4E8', '#7A5A45', '#F3E6D2', '#5E4334')}
