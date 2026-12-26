"""The hedgehog as soft solids and quills: a pose (a flat dict of numbers) in, a kit.Scene out.

It is the approved hedgehog (studio round 1, option G; godot/art/hedgehog/*.svg): a heart-shaped cream face with a widow's
peak, round ears at its edge, a halo of quills, paws on its tummy. The same body goes down on four legs with the same face,
and rolls up: a back that bends, a coat of quills fixed to places on it, a brow that comes down over the face. Nothing is
swapped for another drawing. The game draws it smaller than the kitten's units (0.32 against 0.45), so its pen is finer.

A pose's places are in its own frame: X its own left, Y up, Z ahead, turned by yaw. The back runs from hip, climbing at
`trunk` degrees and bent forward by `round` in all. brow 0..1 draws the coat down over the face; Q 0..1 raises the quills
(0.35 at rest); ball 0..1 closes it up.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
from kit import v3, unit, rot

HW = 84.0                                                                # a head's width: what hedgehog_study.md counts in
K.size(0.6)                                                              # these units are head-widths: 0.45 px each on the desktop, today's size exactly
FACE_R = v3(40, 28, 27)
EYES = (15, 0.4, 5.3, 6.4)
NOSE_Y = -9.6
CREAM, COAT, FLECK, PINK, FOOT = '#F9DDBF', '#7B5640', '#A98468', '#F4B3AA', '#7A5440'
SPINE = 36.0
OLD = os.environ.get('HOG') == 'old'                                     # the quills of the first drawing, thin and all over it, to compare with
STYLE = None if OLD else dict(tips=True, calm=0.25)
HOOD = 0.62                                                              # how far the coat stands out round the face, 0 to 1: the same sitting and on all fours, or the head swells as it sits
RINGS = [(math.radians(th), 2 * math.pi * (j + 0.5 * (i % 2)) / n, i) for i, (th, n) in enumerate(((14, 4), (38, 8), (66, 10), (94, 11), (122, 9), (148, 6), (168, 3))) for j in range(n)]
CORE = 31.0 if STYLE else 29.0                                                              # the shut ball, under its spines
WALLS = (0.06, 0.12, 0.20, 0.26, 0.26)                                     # how much more of it there is up a wall, all of it behind
FAT = (23.0, 28.0, 30.0, 28.5, 26.0)                                      # the coat's half-width at five places up the back

SIT = dict(                                                              # facing the player, paws on its tummy: today's sitting drawing
    yaw=0.0, x=0.0, y=0.0, z=0.0, hip=(0, 26, -7), trunk=80.0, round=22.0, lean=0.0, twist=0.0, fat=1.0, breath=0.0,
    head=(0, 70, 9), hyaw=0.0, hpitch=3.0, hroll=0.0, brow=0.0, Q=0.35, ball=0.0, hem=0.0,
    fl=(17, 27, 25), fr=(-17, 27, 25), bl=(15, 0, 17), br=(-15, 0, 17), fl_p=0.0, fr_p=0.0, bl_p=0.0, br_p=0.0, fl_w=0.0, fr_w=0.0, bl_w=20.0, br_w=20.0,
    ear_l=0.0, ear_r=0.0, lid_l=0.0, lid_r=0.0, wide=1.0, look=(0.0, 0.0), mouth=0.0, tongue=0.0, happy=0.0, frown=0.0, nose=0.0,
    grin=0.0, light=1, tight=0.0, elbow=0.0, spin=0.0, squash=1.0,                                      # an arm busy at the face; a shut ball rolling, and landing
)
STAND = dict(                                                            # on four short legs, facing right, the same face to the player
    SIT, yaw=90.0, hip=(0, 42, -26), trunk=-2.0, round=14.0, head=(0, 45, 34), hyaw=34.0, hpitch=1.0,
    fl=(13, 0, 13), fr=(-13, 0, 17), bl=(14, 0, -30), br=(-14, 0, -26), bl_w=4.0, br_w=4.0,
)
BALL = dict(SIT, yaw=45.0, hyaw=45.0, hip=(0, 36, -8), trunk=60.0, round=190.0, head=(0, 38, 6), brow=1.0, Q=1.0, ball=1.0,
            fl=(9, 24, 12), fr=(-9, 24, 12), bl=(9, 14, 8), br=(-9, 14, 8))


def mirror(p):
    """The same pose facing the other way."""
    q = dict(p)
    for k in ('yaw', 'hyaw', 'hroll', 'lean', 'twist', 'x'):
        q[k] = -p[k]
    for k in ('hip', 'head'):
        q[k] = (-p[k][0], *p[k][1:])
    q['look'] = (-p['look'][0], p['look'][1])
    q['light'] = -p['light']
    for a, b in (('fl', 'fr'), ('fr', 'fl'), ('bl', 'br'), ('br', 'bl')):
        q[a] = (-p[b][0], *p[b][1:])
        q[a + '_p'], q[a + '_w'] = p[b + '_p'], p[b + '_w']
    for a in ('ear_%s', 'lid_%s'):
        q[a % 'l'], q[a % 'r'] = p[a % 'r'], p[a % 'l']
    return q


def _places(seed=5):
    """Fixed places for the quills. On the back: (how far up it, how far round it -1..1). On the hood: (angle round the face
    from the crown, how far back from the face's edge 0..1). Each with a few numbers of its own."""
    rnd = random.Random(seed)
    back, hood = [], []
    for i in range(8):
        for j in range(9):
            back.append((-0.30 + 1.25 * i / 7, (j + 0.5 * (i % 2) + 0.25) / 9 * 2 - 1, rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.random()))
    for i, (bk, n) in enumerate(((0.0, 21), (0.24, 20), (0.5, 17), (0.78, 11))):
        for j in range(n):
            hood.append((((j + 0.5 * (i % 2)) / n * 2 - 1) * 180, bk, rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.random()))
    brow = [(((j + 0.5 * (i % 2)) / 6 * 2 - 0.92) * 1.35, y, rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.random()) for i, y in enumerate((-0.62, -0.12, 0.38, 0.9)) for j in range(6)]
    return back, hood, brow


BACK_Q, HOOD_Q, BROW_Q = _places()


def lerp(a, b, t):
    return a + (b - a) * t


def floor(q, y):
    """No lower than y off the ground, coming to rest there softly."""
    return v3(q[0], y + 2.0 * math.log1p(math.exp((q[1] - y) / 2.0)), q[2])


def between(A, B, t):
    """Part way from one rotation to another, the short way round."""
    M = A.T @ B
    a = math.acos(max(-1.0, min(1.0, (np.trace(M) - 1) / 2)))
    if a < 1e-4 or t <= 0:
        return A
    v = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]) / (2 * math.sin(a) + 1e-9)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return A @ (np.eye(3) + math.sin(a * t) * k + (1 - math.cos(a * t)) * k @ k)


def back(p):
    """The slope at five places up its back, and the places, in its own frame."""
    ang, pts = [p['trunk'] + p['round'] * (0.5 - i / 4) for i in range(5)], [v3(p['hip'])]
    for i in range(4):
        a, tw = math.radians((ang[i] + ang[i + 1]) / 2), math.radians(p['twist'] * i / 3)
        pts.append(pts[-1] + SPINE / 4 * v3(math.sin(tw) * math.cos(a), math.sin(a), math.cos(tw) * math.cos(a)))
    return ang, pts


def neck(p):
    """Where the middle of its back and its neck are, in its own frame: what paws and head are carried by."""
    pts = back(p)[1]
    return pts[2], pts[4]


def model(p):
    s = K.Scene()
    s.line = 2.0                                                         # today's pen, in these units
    B = rot(p['yaw']) @ rot(0, 0, p['lean'])
    o = v3(p['x'], p['y'], p['z'])
    W = lambda q: o + B @ v3(q)
    ball, fat = p['ball'], p['fat'] * (1 + 0.02 * p['breath'])
    # --- the back: five places from the hips to the neck
    ang, pts = back(p)
    Rs = [rot(p['twist'] * i / 4, a) for i, a in enumerate(ang)]          # Z up the back, Y out of it
    mid = sum(pts) / 5
    core = CORE * fat
    if ball > 0:                                                         # a ball rests on its own underside
        mid = mid + v3(0, (core + 2.0 - mid[1]) * ball, 0)
    wall = float(K.ease((p['trunk'] - 87) / 8)) if STYLE and ball <= 0 and p.get('unroll') is None else 0.0      # up a wall its shoulders come up to the hood, or it is a big head on a stump
    rad = [lerp(r * fat * (1 + wall * w), core, ball) for r, w in zip(FAT, WALLS)]
    # a shut ball may roll (spin, degrees) and be squashed: every place on it goes through T
    S, sq = rot(0, p['spin']), p['squash']
    rolls = ball > 0.9 and (abs(p['spin']) > 0.01 or abs(sq - 1) > 1e-3)
    flat = v3(sq ** -0.5, sq, sq ** -0.5)
    T = (lambda q: o + B @ (flat * (mid + S @ (B.T @ (v3(q) - o) - mid)))) if rolls else (lambda q: v3(q))
    Sw = B @ S @ B.T if rolls else np.eye(3)
    cen = [lerp(q + R[:, 1] * (3.0 + r * fat * wall * w), mid + (q - mid) * 0.18, ball) for q, R, r, w in zip(pts, Rs, FAT, WALLS)]
    if rolls:                                                            # turning, it is not quite round: whatever is lowest stays on the ground
        low = lambda f: min(f(W(c))[1] - r * (flat[1] if f is T else 1) for c, r in zip(cen, rad))
        o = o + v3(0, low(lambda q: q) - low(T), 0)
    # --- the coat, and under it the tummy
    s.group('coat', k=9, plain=True)
    for i, (c, r, R) in enumerate(zip(cen, rad, Rs)):
        s.egg('coat', T(W(c)), (r, r * lerp(0.95, 1.0, ball), r * lerp(1.02, 1.0, ball)) if not rolls else tuple(flat * r), B @ R if not rolls else B, part='coat')
    un = p.get('unroll')                                                 # opening (unfurl): how far the ball's own spines have spread to their places on the coat
    s.group('belly', k=9)
    if ball < 0.7:
        for i, (q, r, R) in enumerate(zip(pts, rad, Rs)):
            if i < 4:
                rr = (r - 2.5) * (1 - 0.6 * ball)
                rr *= 1 - 0.10 * p['hem'] - (0.12 if i == 0 else 0)
                s.egg('belly', W(q - R[:, 1] * 6.5 * (1 - 0.95 * p['hem']) + R[:, 2] * (7 if i == 0 else 0)), (rr * 0.92, rr, rr), B @ R, part='belly')
    # --- the head: two lobes and a chin make the heart, a snout, and the hood of the coat round it
    H, R = W(p['head']), rot(p['hyaw'], p['hpitch'], p['hroll'])
    up = p['brow']
    small = 1 - 0.32 * ball
    drawn = float(K.ease((ball - 0.12) / 0.26) * K.ease((up - 0.62) / 0.34))            # the cheeks are pulled in under the brow, all but the nose
    s.group('head', k=5)
    covered = ball > 0.30 and up > 0.9                                    # once the brow has come right down nothing of the face shows again, not even the nose
    if ball < 0.925 and not covered:
        for sd in (-1, 1):
            s.egg('head', H + R @ v3(sd * (19 - 11 * drawn), 3, 0) * small, v3(21 - 8 * drawn, 24.8 - 5 * drawn, 24) * small, R, part='face')
        s.egg('head', H + R @ v3(0, -5, 1) * small, v3(37 - 17 * drawn, 23 - 5 * drawn, 25) * small, R, part='face')
        s.limb('head', H + R @ v3(0, -7, 12) * small, H + R @ v3(0, -9.0, 32) * small, 15 * small, 6.5 * small, part='face')
        s.group('nose', k=1)
        nz = H + R @ v3(0, NOSE_Y + 1.2 * p['nose'], 38.5) * small
        s.egg('nose', nz, (4.4 - 0.5 * p['nose'], 3.6, 3.6), R, part='nose')
        s.egg('nose', nz + v3(-1.5, 1.4, 2.6), (1.4, 1.0, 1.2), part='glint')
    hood = HOOD
    h_r = v3(lerp(39, 47, hood), lerp(36, 42.5, hood), lerp(33, 34, hood))
    h_c = H + R @ v3(0, lerp(2, 1, hood) , lerp(-17, -15, hood))
    Rh = R
    h_c, h_r = K.skull(h_c, R, h_r)                                       # the head keeps its size as it turns
    if ball > 0:
        h_c, h_r, Rh = lerp(h_c, W(cen[4]), ball), lerp(h_r, v3(core, core, core), ball), between(R, B @ Rs[4], ball)
    if not rolls:
        s.egg('coat', h_c, h_r, Rh, part='coat')
    if up > 0:                                                           # the brow: the hood's front edge comes down over the face, all across
        edge = lerp(30, -17, up)
        c, Rb = H + R @ v3(0, (34 + edge) / 2, -1) * small, R
        wide = min(1.0, up / 0.42)                                       # the heart's dip fills in first, and only then does the edge come down as one
        rb = v3(lerp(12, 45, wide), (34 - edge) / 2 + 3, lerp(27, 33.5, wide)) * small
        if ball > 0:
            c, rb = lerp(c, h_c, ball), lerp(rb, v3(core, core, core), ball)
        if not rolls:
            s.egg('coat', c, rb, Rb, part='coat')
    # --- quills
    Q = p['Q']
    off = np.interp(Q, (0, 0.35, 0.6, 1.0), (22, 44, 62, 80))
    long, slim = 1 + 0.30 * max(0.0, Q - 0.5), 1 - 0.45 * max(0.0, Q - 0.4)
    wild = lerp(np.interp(Q, (0, 0.35, 0.6, 1.0), (4, 8, 13, 22)), 9.0, ball) * (0.5 if STYLE else 1.0)
    shut = float(K.ease((ball - 0.45) / 0.35))                           # half the quills are drawn in, so that the rest are points and not a fringe
    off = lerp(off, off - 8, shut)
    grown = float(K.ease((ball - 0.28) / 0.24) * K.ease((up - 0.88) / 0.12))      # the coat closes over where the face was: its quills come up with it, a few frames long
    if STYLE:
        grown = float(K.ease((ball - 0.10) / 0.16) * K.ease((up - 0.88) / 0.12))
    open_ = min(1 - grown, 1 - float(K.ease((ball - 0.60) / 0.25)))                       # while there is a face to see, no quill crosses it: the brow comes down as one clean edge
    C = K.camera()
    face_at, face_to = C @ H, (C @ R[:, 2])[2]

    ears = {n_: H + R @ v3(sd * lerp(40, 44, hood), lerp(26, 21.5, hood) + 0.05 * p['ear_' + n_], lerp(9, -5, hood)) * small for n_, sd in (('l', 1), ('r', -1))}
    for n_, e in ears.items():                                           # when the head goes down the back comes up round the ears: they ride up out of it
        if un is not None:                                               # opening: the coat slides back off them, whole and folded, and they come up
            out = float(K.ease((un - 0.10) / 0.45))
            ears[n_] = lerp(H + (e - H) * 0.62 - R[:, 2] * 12, e, out)
            continue
        for _ in range(2):
            for q, r_ in zip(cen, rad):
                d = e - W(q)
                e = e + unit(d) * min(16.0, 3.0 * math.log1p(math.exp((r_ * 1.02 + 2.5 - np.linalg.norm(d)) / 3.0))) * (1 - ball)
        ears[n_] = e

    seam = None
    if ball > 0.97 and not STYLE:                                                      # where it closed: a short dark curve, low at the front. It shows which way a ball is turned
        F = B @ rot(0, 60.0 - p['trunk'])
        seam = np.array([T(W(mid) + F @ (v3(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)) * rad[2] * 1.02)) for a in np.radians(np.linspace(-24, 24, 11)) for e in [math.radians(-16 - 9 * (a / 0.7) ** 2)]])
        s.marks.append((list(seam), 2.6, None, 0.8))

    came = float(K.ease((ball - 0.04) / 0.36))                           # a shut ball has quills of its own, in rings round the place where it closed: these come as the body's go

    bare_ = 1 - float(K.ease((ball - 0.16) / 0.22))                      # one set's pale tips give way to the other's: never all of both, or they are crumbs, and never none, or the coat blinks

    kept, qid = {}, [None]                                                # opening: every quill's place and point, by its own name

    def quill(at, n, sweep, u1, u2, u3, L, w, bare=False, over=False, odd=False, ring=None):
        at, n, sweep = T(at), Sw @ n, Sw @ sweep
        if un is not None:
            kept[qid[0]] = (at, unit(n), unit(n), 0.0, w * 0.4, 0.0, 0.0)
        if ring is not None:
            L = L * (came if ring > 1 else float(K.ease((ball - 0.30) / 0.40)))      # over the brow last, and there they go first
            beside = float(K.ease((np.linalg.norm(at - (H + R @ v3(0, NOSE_Y, 38.5) * small)) - 20) / 10))
            L = L * lerp(beside, 1.0, float(K.ease((up - 0.945) / 0.05)))      # and none beside a nose that is out, sniffing: it would come and go with it
        elif STYLE:
            L, w = L * (1 - float(K.ease((ball - 0.22) / 0.50))), w * 1.22
            if p['trunk'] > 40 and ball < 0.3:                           # sitting up, none beside the feet: they look like claws
                L = L * float(K.ease((at[1] - 7) / 7))
        else:
            L = L * (1 - shut) + (17.5 if not odd else 0.0) * shut
        if ball > 0.5:
            L = L * lerp(1.0, float(K.ease((at[1] - 3) / 13)), shut)         # it sits on its underside, not on a skirt of spines
        if at[1] < 2.5 or L < 2.0:
            return
        above = lambda q: ring is not None and (R.T @ (q - H))[1] / small > lerp(30, -17, up) + 5       # on the brow, not on the face
        if ball > 0.05 and not above(at) and np.sum(((R.T @ (at - H)) / (FACE_R * small)) ** 2) < 1.15:
            L = L * lerp(1.0, grown, float(K.ease((1.0 - ball) / 0.08)))     # nor up through the face: as it opens they lie down first, over a few frames
        if seam is not None and np.linalg.norm(seam - at, axis=1).min() < 6.0:
            return
        n = unit(n)
        t = unit(sweep - n * (sweep @ n))
        side = np.cross(n, t)
        a, b = math.radians(off + u1 * wild * 0.5), math.radians(u2 * wild)
        if ring is not None:
            a, b = math.radians(12 + 26 * Q + 4 * u1), math.radians(5 * u2)
        way = unit((t * math.cos(b) + side * math.sin(b)) * math.cos(a) + n * math.sin(a))
        out = way * L * (long if ring is None else 1.0) * (1 + (lerp(0.10, 0.18, shut) if ring is None else 0.06) * u1)
        keep = 1.0
        for q in (at, at + out * 0.5, at + out):
            if ball < 0.3:                                                # none in front of an ear, nor over it
                keep = min(keep, *(float(K.ease((np.linalg.norm(q - e) - 9.5) / 6.0)) for e in ears.values()))
            if open_ > 0 and face_to > 0.2 and not over and not above(q):
                f = C @ q - face_at
                if f[2] > -4:
                    keep = min(keep, 1 - open_ * (1 - float(K.ease((math.hypot(f[0] / (FACE_R[0] * small), f[1] / (FACE_R[1] * small)) - 0.92) / 0.16))))
        if over and down_row:
            keep *= 1 - open_
        if over:
            keep *= float(K.ease((up - 0.36) / 0.16))                    # not before there is a whole brow for them to stand on
        if keep * L < 3.0:
            return
        out, w = out * keep, w * (0.5 + 0.5 * keep)
        tip = at + out
        if tip[1] < 0 < at[1]:                                           # it lies along the floor, not through it
            tip = tip * (1, 0, 1)
        if over and ball < 0.7:                                          # the fringe hangs in front of the face, never in and out of it
            for _ in range(2):
                e = (R.T @ (tip - H)) / (FACE_R * small)
                k = np.linalg.norm(e)
                if k < 1.16:
                    tip = H + R @ (e * (1.16 / k) * FACE_R * small)
        if un is not None:
            kept[qid[0]] = (at, n, unit(tip - at), float(np.linalg.norm(tip - at)), w * (slim if ring is None else keep), 1.2 * u2, pale(way, n, ring))
            return
        s.spike('coat', at - n * (3.0 if not over else 1.0), tip, w * (slim if ring is None else keep), n, 1.2 * u2, part='quill' if not STYLE else 't%d' % round(4 * pale(way, n, ring)) if STYLE['tips'] else 'quill' if ring is None or ring % 2 else 'quill2')
        if STYLE:
            return
        if shut > 0.5 and u3 < 0.75:
            t2 = unit(t * math.cos(b) + side * math.sin(b))
            s.fleck('coat', at + n * 0.3 - t2 * 3, at + n * 0.3 + t2 * 9.0, 4.4, n)
        elif u3 < 0.55 and not bare and keep > 0.9:
            f = at + side * w * 0.6 + n * 0.3
            t2 = unit(t * math.cos(b) + side * math.sin(b))
            s.fleck('coat', f, f + t2 * 10.0, 4.0, n)
    def pale(way, n, ring):
        """How pale its tip is, 0 to 1: less when it points at us, and on a back that faces us."""
        k = float(K.ease((1.02 - abs((C @ way)[2])) / 0.30))
        return k * (float(K.ease((ball - 0.14) / 0.22)) if ring is not None else bare_ * lerp(1.0, 0.55, float(K.ease(((C @ n)[2] - 0.35) / 0.35))))
    down_row = False
    real = ball
    if un is not None:                                                   # the ball's own set, as the peek leaves it, wherever the skin is now
        ball, came, shut, grown, bare_, open_ = 0.80, 1.0, 1.0, 0.0, 0.0, min(open_, 0.11)
    if STYLE and came > 0:
        def surface(d):
            """How far the coat goes from the middle of it that way, whatever shape it has just now."""
            far = 0.0
            for q, e in [((W(mid) - W(c)) / r, d / r) for c, r in zip(cen, rad)] if rolls else [(f.R.T @ (W(mid) - f.c) / f.r, f.R.T @ d / f.r) for f in s.groups['coat'].forms]:
                a, b, c_ = e @ e, q @ e, q @ q - 1
                if b * b > a * c_:
                    far = max(far, (-b + math.sqrt(b * b - a * c_)) / a)
            return max(far, core * 0.8)
        F_ = B @ rot(0, 60.0 - p['trunk']) @ rot(0, -16)
        for num, (th, ph, i) in enumerate(RINGS):
            n = v3(math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))
            away = v3(math.cos(th) * math.cos(ph), math.cos(th) * math.sin(ph), -math.sin(th))
            qid[0] = ('ring', num)
            u, L_ = BACK_Q[num], (28.0 if i > 4 else 26.0) if i > 0 else 22.0 * float(K.ease((ball - 0.40) / 0.25) * K.ease(((p['brow'] - 0.90) / 0.09) if un is None else (0.70 - real) / 0.4))      # the first few cross over the place itself, once it is shut
            quill(W(mid) + F_ @ n * (surface(F_ @ n) - 1), F_ @ n, F_ @ away, u[2], u[3], u[4], L_ * (0.8 + 0.2 * min(1, math.sin(th) * 1.4)), 23.0 * (0.66 + 0.34 * min(1, math.sin(th) * 1.5)), ring=i)
    if un is not None:                                                   # and the coat's, as it is sitting
        ball, came, shut, grown, bare_, open_ = 0.0, 0.0, 0.0, 0.0, 1.0, 1.0
    full = float(K.ease((p['fat'] - 1.15) / 0.45)) if STYLE and ball <= 0 and un is None else 0.0
    thick = max(full, 0.85 * float(K.ease((p['hem'] - 0.35) / 0.40))) if STYLE and ball <= 0 else 0.0      # low on the ground, or up a wall, its whole side shows
    for num, (t, v, u1, u2, u3) in enumerate(BACK_Q):
        f = min(3.999, max(0.0, t * 4))
        i = int(f)
        q, r, A = lerp(cen[i], cen[i + 1], f - i), lerp(rad[i], rad[i + 1], f - i), Rs[i] if f - i < 0.5 else Rs[i + 1]
        th = math.radians(v * lerp(100, 176, ball))
        n = A[:, 1] * math.cos(th) + A[:, 0] * math.sin(th)
        if t < 0:
            e = -t / 0.30 * math.radians(74)
            n = n * math.cos(e) - A[:, 2] * math.sin(e)
        sweep = -A[:, 2] + 0.35 * A[:, 0] * math.sin(th) - 0.3 * A[:, 1] * (1 - math.cos(th))
        big = 1.0 if not STYLE else 1.18
        if STYLE and num % 9 % 2 and ball < 1:                           # half as many, and bigger: rows that can be counted
            if thick <= 0:
                continue
            big *= thick                                                 # full of air there is room for them all
        if full > 0:                                                     # but none under it, a tuft between its feet
            big *= lerp(1.0, float(K.ease(((B @ n)[1] + 0.92) / 0.30)), full)
            if big < 0.25:
                continue
        qid[0] = ('back', num)
        quill(W(q + n * r), B @ n, B @ sweep, u1, u2, u3, (18.0 if t > -0.05 else 14.0) * big, 12.0 * big ** 2, t < -0.05, odd=num % 2 > 0)
    if full > 0:                                                         # and the shoulders of the balloon come up behind the hood, where there was no back before
        for num, (e, v) in enumerate((e, (j + 0.5 * (i % 2) + 0.25) / n * 2 - 1) for i, (e, n) in enumerate(((26, 9), (52, 7), (76, 4))) for j in range(n)):
            th, e, u = math.radians(v * 112), math.radians(e), BACK_Q[num + 9]
            n = (Rs[4][:, 1] * math.cos(th) + Rs[4][:, 0] * math.sin(th)) * math.cos(e) + Rs[4][:, 2] * math.sin(e)
            quill(W(cen[4] + n * rad[4]), B @ n, B @ (Rs[4][:, 1] * 0.8 + 0.5 * Rs[4][:, 0] * math.sin(th) - Rs[4][:, 2] * 0.5), u[2], u[3], u[4], 17.5 * full, 14.5 * full)
    for num, (a, bk, u1, u2, u3) in enumerate(HOOD_Q):
        a, la = math.radians(a), math.radians(lerp(4, 80, bk))
        n = v3(math.cos(la) * math.sin(a), math.cos(la) * math.cos(a), -math.sin(la))
        if n[1] < -0.45 and bk < 0.3 and ball < 0.5:
            continue                                                    # none under the chin
        qid[0] = ('hood', num)
        quill(h_c + Rh @ (h_r * n), Rh @ unit(n / h_r), Rh @ v3(math.sin(a) * 0.5, math.cos(a) * 0.5, -1.0 - bk), u1, u2, u3, 18.5, 12.0, odd=num % 2 > 0)
    if up > 0 and un is None:
        for num, (x, y, u1, u2, u3) in enumerate(BROW_Q):
            n = v3(math.sin(x) * math.cos(y), math.sin(y), math.cos(x) * math.cos(y))
            down_row = y < 0.2 or abs(x) > 0.8                           # nor, at the sides, a tuft down the cheek
            down = 1 if y < -0.3 else -1                                 # the lowest row hangs over the edge, a fringe
            quill(c + Rb @ (rb * n), Rb @ unit(n / rb), R @ v3(x * 0.6, -1.0 * down, 0.0), u1, u2, u3 + (0.35 if up < 0.7 else 0), lerp(3, 17 if down < 0 else 11, min(1.0, up * 1.6)), lerp(5, 11.5, wide), over=True, odd=num % 2 > 0)
    if up < 0.2 and ball < 0.1 and not STYLE:                                          # the pale flecks round its face, as today's drawing has them
        small_ = 1 - float(K.ease(max(up / 0.2, ball / 0.1)))
        for i, a in enumerate(range(-126, 127, 14)):
            if 14 > abs(abs(a) - 64):
                continue                                                 # an ear is there
            f, s_ = math.radians(a), 0.885 + 0.04 * (i % 2)
            q, way = v3(math.sin(f) * s_, math.cos(f) * s_, math.sqrt(1 - s_ * s_)), v3(math.sin(f), math.cos(f), 0)
            at, n = h_c + Rh @ (h_r * q), Rh @ unit(q / h_r)
            t_ = Rh @ way
            t_ = unit(t_ - n * (t_ @ n))
            if small_ > 0.3:
                s.fleck('coat', at - t_ * 8.5 * small_, at + t_ * 8.5 * small_, 4.2 * small_, n)
    if STYLE and (up < 0.45 and ball < 0.55 or un is not None):                               # and some on its crown, small, or it is a bear with a spiky collar; till the ball's own have come
        small_ = 1 - float(K.ease(max((up - 0.15) / 0.3, (ball - 0.25) / 0.30)))
        for a, s_ in ((-38, 0.80), (-13, 0.78), (13, 0.78), (38, 0.80), (-26, 0.93), (0, 0.93), (26, 0.93)):
            f = math.radians(a)
            q, way = v3(math.sin(f) * s_, math.cos(f) * s_, math.sqrt(1 - s_ * s_)), v3(math.sin(f), math.cos(f), 0)
            at, n = h_c + Rh @ (h_r * q), Rh @ unit(q / h_r)
            t_ = Rh @ way
            t_ = unit(t_ - n * (t_ @ n))
            if un is not None:
                kept['crown', a] = (at, n, unit(t_ * 0.93 + n * 0.36), 14.0, 12.0, 0.0, 0.75)
            elif small_ > 0.3:
                s.spike('coat', at - n * 2, at + (t_ * 0.93 + n * 0.36) * 14.0 * small_, 12.0 * small_, n, 0.0, part='t3' if STYLE['tips'] else 'quill')
    if un is not None:
        ball = real
        if p.get('pairs'):
            return kept
        cm, hold = W(mid), lerp(30, -17, up) + 4
        homes, stood = {}, []
        for a, b, first in _pairs():                                     # one takes over the whole clump; the rest lie under it till the skin has stretched and they are uncovered
            if a not in kept or b not in kept:
                continue
            A, Z = kept[a], kept[b]
            high = float(K.ease((A[0][1] - 10) / 60))                     # from the top down, as the rim goes
            k = float(K.ease(un * 1.4 - 0.4 * (1 - high)))
            if b[0] == 'crown':                                          # these lie on its forehead all the while: as the brow draws back they are there, or it is bald
                g = float(K.ease((un - 0.02) / 0.22))
                stood.append((0, *Z[:3], Z[3] * g, Z[4] * g, Z[5], Z[6] * g, k))
            at, n, way, L, w, bend, tone = [lerp(x, y, k) for x, y in zip(A, Z)]
            n, way = unit(n), unit(way)
            d = at - cm
            far, is_ = surface(unit(d)), np.linalg.norm(d)
            if is_ < far - 1.5:                                          # on the skin, not through the middle of it
                at = lerp(cm + unit(d) * (far - 1.0), at, k)
            f = C @ at - face_at                                         # the coat slides back off the face, and takes with it what stands on its edge
            far = math.hypot(f[0] / (FACE_R[0] * small), f[1] / (FACE_R[1] * small))
            on = (1 - float(K.ease((real - 0.45) / 0.30))) * (1 - k)
            if f[1] > 0 and on > 0:                                      # and it stands up from that edge, not down over the eyes
                way = unit(lerp(way, C.T @ unit(v3(f[0] * 0.6, f[1], 0)), on * 0.8 * float(K.ease((1.45 - far) / 0.35) * K.ease((f[2] + 24) / 20))))
            if f[2] > -4 and f[1] > 0 and far < 1.12:
                m = (1.12 / max(far, 0.3) - 1) * on
                at = at + C.T @ v3(f[0] * m, f[1] * m, 0)
                d = at - cm
                at = cm + unit(d) * (surface(unit(d)) - 1.0)
            if first:
                homes[a] = at
            elif a in homes:                                             # its pale tip comes when it stands clear: before that it is a crumb on the tip in front
                gap = np.linalg.norm(at - homes[a])
                L = L * lerp(float(K.ease((gap - 9) / 11)), 1.0, float(K.ease((k - 0.75) / 0.25)))
                tone = tone * lerp(float(K.ease((gap - 14) / 8)), 1.0, float(K.ease((k - 0.75) / 0.25)))
            if at[1] < 2.5:
                continue
            L = L * lerp(float(K.ease((at[1] - 3) / (6 + 28 * max(0.0, (C @ n)[2])))), 1.0, max(k, float(K.ease((real - 0.60) / 0.20))))      # it sits on its underside
            L = L * (1 - float(K.ease((-way[1] - 0.55) / 0.3) * K.ease((-n[1] - 0.3) / 0.25) * K.ease((0.80 - real) / 0.2)) * (1 - k))      # nor does one stand on the floor
            if b[0] == 'crown':
                L = L * (1 - float(K.ease((k - 0.22) / 0.28)))            # the one that has been lying there takes over
            clear = 1.0
            for q in (at, at + way * L * 0.5, at + way * L):              # none in front of the face
                f = C @ q - face_at
                e = R.T @ (q - H) / small
                if f[2] > -4 and (e[1] < hold or abs(e[0]) > 24):
                    clear = min(clear, float(K.ease((math.hypot(f[0] / (FACE_R[0] * small), f[1] / (FACE_R[1] * small)) - 0.90) / 0.18)))
                if real < 0.60:                                          # and room for an ear, before there is one
                    clear = min(clear, *(1 - (1 - float(K.ease((np.linalg.norm(q - e) - 9.5) / 6.0))) * min(1.0, (0.60 - real) / 0.35) for e in ears.values()))
            clear = 1 - (1 - clear) * (1 - float(K.ease((real - 0.60) / 0.25))) * (1 - k)      # as the peek has it; and one that is home has seen to it already
            L, w = L * clear, w * (0.5 + 0.5 * clear)
            if L < 3.0:
                continue
            if b[0] == 'back' and Z[0][1] < 16 and not first:            # low on its side there is no room for them till the skin is home
                L = L * float(K.ease((k - 0.55) / 0.45))
            stood.append((1 if first else 2, at, n, way, L, w, bend, tone, k))
        tips = []
        for later, at, n, way, L, w, bend, tone, k in sorted(stood, key=lambda q: q[0]):      # and one whose point is all but on another's waits under it, or the two are crumbs
            t = (C @ (at + way * L))[:2]
            if later:
                near = min((np.linalg.norm(t - q) for q in tips), default=99)
                L, tone = [x * lerp(float(K.ease((near - g) / 7)), 1.0, max(float(K.ease((k - 0.78) / 0.22)), 1 - float(K.ease((k - 0.15) / 0.25)) if later == 1 else 0.0)) for x, g in ((L, 3.5), (tone, 5.5))]
            if L < 3.0:
                continue
            tips.append(t)
            tip = at + way * L
            if tip[1] < 0:
                tip = tip * (1, 0, 1)
            s.spike('coat', at - n * 3.0, tip, w, n, bend, part='t%d' % round(4 * tone))
    # --- ears: folded away as it rolls up
    if ball < (0.16 if un is None else 0.40):
        for n_, sd in (('l', 1), ('r', -1)):
            g = 'ear' + n_
            s.group(g, k=1)
            Re = R @ rot(sd * 26, -p['ear_' + n_])
            e = 1 - 0.85 * float(K.ease((ball - 0.02) / 0.20)) if un is None else 1.0
            s.egg(g, ears[n_], (8.9 * e, 8.9 * e, 4.0), Re, part='ear', rest=((0, 0, 0), (8.9, 8.9, 4.0)))
    # --- legs
    feet = {}

    def down(foot, Rp):
        g = 1 - float(K.ease(foot[1] / 10))
        L = rot(0, 0, -p['lean'] * g)
        return L @ foot, L @ Rp
    for n_, sd in (('bl', 1), ('br', -1)):
        foot = v3(p[n_])
        foot, Rp = down(foot, rot(sd * p[n_ + '_w'], p[n_ + '_p']))
        if ball < 0.6:
            s.group(n_, k=4)
            top = pts[0] + Rs[0] @ v3(sd * 13, -8, 2)
            far = max(15.0, min(25.0, np.linalg.norm(foot + Rp @ v3(0, 6, -4) - top) * 0.53))       # longer than anyone thought
            j, ank = K.reach_joint(top, foot + Rp @ v3(0, 6, -4), far, far, (sd * 0.3, 0.2, 1))
            s.limb(n_, W(j), W(foot + Rp @ v3(0, 5.4, -4)), 6.0, 4.6, part='foot')
            s.egg(n_, W(foot + Rp @ v3(0, 3.9, 2)), (6.8, 3.9, 9.0), B @ Rp, part='foot')
            if p[n_][1] > 2:
                s.egg(n_, W(foot + Rp @ v3(0, 1.6, 2)), (4.6, 2.4, 6.4), B @ Rp, part='sole')
        feet[n_] = (W(foot), p[n_][1] + p['y'] < 0.4)
    for n_, sd in (('fl', 1), ('fr', -1)):
        foot = v3(p[n_])
        foot, Rp = down(foot, rot(sd * p[n_ + '_w'], p[n_ + '_p']))
        held = max(float(K.ease((foot[1] - 3) / 24)), p.get('pale', 0.0)) if un is None else 1.0                          # a paw held up is cream, a foot on the ground dark
        if ball < 0.6:
            s.group(n_, k=3)
            top = pts[3] + Rs[3] @ v3(sd * 17, -11, 2)
            far = max(14.0, min(19.0 + 12 * p['elbow'], np.linalg.norm(foot + Rp @ v3(0, 5, -3) - top) * (0.53 + 0.20 * p['elbow'])))
            j, ank = K.reach_joint(top, foot + Rp @ v3(0, 5, -3), far, far, (sd * (0.5 + 0.5 * p['elbow']), -0.4 - 1.1 * p['elbow'], -0.6 + 1.2 * p['elbow']))
            slide = 60 * (1 - held)                                       # the dark of a walking foot runs up the arm and down it again, and never changes at a stroke
            s.limb(n_, W(lerp(j, ank, 0.35 * (1 - p['elbow']))), W(ank), 4.6 + 0.8 * p['elbow'], 4.6 + 0.6 * p['elbow'], part='arm', rest=((0, slide, 0), 14))
            sh = p['elbow'] * (1 - float(K.ease((abs(p['yaw']) - 40) / 30)))      # side on, up a wall, it would lie across the mouth
            if sh > 0.05:                                                 # a busy arm is seen whole, from its shoulder at the edge of the tummy
                s.limb(n_, W(top), W(j), 3.0 + 3.4 * sh, 4.6 + 0.8 * sh, part='arm', rest=((0, slide, 0), 14))
            s.egg(n_, W(foot + Rp @ v3(0, 4.2, 1.5)), (6.2, 4.2 + 0.8 * held, 7.6 - 2.0 * held), B @ Rp, part='arm', rest=((0, 20 + slide, 0), (6, 4, 6)))
        feet[n_] = (W(foot), p[n_][1] + p['y'] < 0.4)
    # --- what clothes and scenes hang off
    neck = unit(v3(p['head']) - pts[2])
    low = 1 - float(K.ease((p['trunk'] - 20) / 40))                      # on all fours there is no room under its chin: a bow sits at the near side of it, and faces us
    C, away = K.camera(), float(K.ease(ball / 0.28))
    s.over = [n for n in ('fl', 'fr', 'bl', 'br') if ball < 0.05 for q in [C @ (feet[n][0] - H)] if q[2] > 8 and math.hypot(q[0], q[1]) < 50 and p[n][1] > 34]      # it crosses the face: over glasses
    if un is not None and ball < 0.1 and un < 0.98:                      # opening, both paws reach out in front of whatever it has round its neck
        s.over = ['fl', 'fr']
    # shut, a hat stays the right way up on top; no `neck` in the record means what is round the neck and on the face is tucked in with them
    s.record = dict(head=(lerp(H, W(mid) + v3(0, core - 38, 0), ball), FACE_R, between(R, rot(p['hyaw']), away) if ball > 0 else R), body=W(mid), feet=feet, bones=dict(back=[W(q) for q in back({**p, 'round': p['round'] * (1 - ball)})[1]]),
                    anchors=dict(paw=W(v3(p['fr']) + v3(0, 4, 5)), mouth=H + R @ v3(0, -16, 38), scruff=W(pts[3]) + B @ Rs[3] @ v3(0, 34, 0), tail=W(pts[0] - Rs[0][:, 2] * 22)),
                    neck=(lerp(H + R @ v3(0, -24, -4), floor(H + v3(-31 * R[0, 2], -23, 30), 12.0), low), between(B @ K.aim(neck), rot(20 * R[0, 2], 0, 8 * R[0, 2]), low), 27) if ball < 0.1 else None, chest=(W(pts[2] - Rs[2][:, 1] * 24), B @ Rs[2], 18))
    if ball < 0.925 and not covered and up < 0.876:                      # under the brow there are no eyes, so no glasses either
        s.face = K.Face(H, R, FACE_R, EYES, nose=(), mouth=(), blush=(26.5 - 8.0 * ball, -12.2 + 3.0 * ball, 6.9 - 1.5 * ball, 3.7), lid=(p['lid_r'], p['lid_l']), shut='tight' if p['tight'] > 0.5 else 'up' if p['happy'] > 0.5 else 'down', wide=p['wide'],
                        look=p['look'], mouth_open=p['mouth'], tongue=p['tongue'], brow=p['frown'], muzzle=12.0, mouth_at=(0.0, -16.0), shine=0.38, fine=0.60, grin=min(1.0, max(p['grin'], p['happy'])), light=p['light'])
        if p['mouth'] < 0.3 and ball < 0.3:
            s.marks.append(([H + R @ v3(x, y, z) for x, y, z in ((-6.2, -15.6, 27.5), (-3.4, -17.6, 30.0), (0, -18.3, 31.0), (3.4, -17.6, 30.0), (6.2, -15.6, 27.5))], 1.6, None, 1.0))
    return s


HALF = dict(SIT, yaw=20.0, hyaw=20.0, trunk=74.0, round=110.0, head=(0, 48, 16), Q=0.7, ball=0.25, unroll=0.5, pairs=True)      # half open: where the two sets of quills are told apart
_PAIRS = []


def _pairs():
    """Which clump of the ball each quill of the coat comes out of, and none left over on either side: as the skin stretches they fan out, and nothing grows."""
    if not _PAIRS:
        kept = model(HALF)
        ring, coat = [k for k in kept if k[0] == 'ring'], [k for k in kept if k[0] != 'ring']
        far = lambda a, b: np.linalg.norm(kept[a][0] - kept[b][0]) + 14 * (1 - kept[a][1] @ kept[b][1])
        got = {(min(ring, key=lambda a: far(a, b)), b) for b in coat}
        got |= {(a, min(coat, key=lambda b: far(a, b))) for a in ring if a not in {g[0] for g in got}}
        heir = {a: min((b for r, b in got if r == a), key=lambda b: far(a, b)) for a in ring}
        _PAIRS.extend(sorted(((a, b, heir[a] == b) for a, b in got), key=lambda g: (g[0], not g[2])))
    return _PAIRS


def ear_in(q):
    return (q[:, 2] > 0) & (q[:, 0] ** 2 + (q[:, 1] + 0.4) ** 2 < 5.5 ** 2)


def dark(q):
    return q[:, 1] > 31


def _mix(a, b, t):
    return '#%02X%02X%02X' % tuple(int(round(x + (y - x) * t)) for x, y in zip(K.rgb(a), K.rgb(b)))


def _tried(coat, fleck, skin, foot, **k):
    """Two tones, lit as one ball in flat steps by a light that stays where it is; pale tips that sink into the coat where it faces us."""
    under, quill = _mix(coat, '#4A3024', 0.30 if STYLE['tips'] else 0.34), _mix(coat, fleck, 0.10 if STYLE['tips'] else 0.30)
    second = quill if STYLE['tips'] else _mix(quill, under, 0.35)
    tip = _mix(fleck, '#FFE9CC', 0.25)

    def sun(col, q, parts, n):
        t, coat_, on = n @ np.array([-0.38, 0.80, 0.46]), parts == 'coat', np.isin(parts, SPIKES)
        z = np.clip((n[:, 2] - 0.40) / 0.45, 0, 1) * STYLE['calm'] * (on | coat_)
        col = col + (np.array(K.rgb(quill), float) - col) * z[:, None]
        f = np.where(t > 0.62, 1.09, np.where(t < -0.05, 0.88, 1.0))
        return np.minimum(col * np.where(on, f, np.where(coat_, 1 + 0.10 * np.clip(t, -0.6, 0.9), 1.0))[:, None], 255)      # the coat itself without steps: they would edge it like a cap
    SPIKES = ('quill', 'quill2', 't0', 't1', 't2', 't3', 't4')
    marks = [(PINK, ('ear',), ear_in), (foot, ('arm',), dark)] + [(_mix(quill, tip, i / 4), ('t%d' % i,), lambda q: q[:, 1] > 0.62) for i in range(1, 5)]
    return K.Look(under, dict(quill=quill, quill2=second, **{'t%d' % i: quill for i in range(5)}, fleck=fleck, belly=skin, face=skin, ear=skin, arm=skin, foot=foot, sole=skin, nose='#3B2A2C', glint='#FFFFFF'), marks, shade=0.5, finish=sun, **k)


def _look(coat, fleck, skin, foot, **k):
    if STYLE:
        return _tried(coat, fleck, skin, foot, **k)
    return K.Look(coat, dict(quill=coat, fleck=fleck, belly=skin, face=skin, ear=skin, arm=skin, foot=foot, sole=skin, nose='#3B2A2C', glint='#FFFFFF'), [(PINK, ('ear',), ear_in), (foot, ('arm',), dark)], **k)


LOOKS = dict(common=_look(COAT, FLECK, CREAM, FOOT), blonde=_look('#C9A27A', '#E6CBA8', CREAM, '#B08A64'),
             albino=_look('#ECE5E0', '#FFFFFF', '#FBEEE6', '#E2D8D0', iris='#E06F8B', glow=True))
POSES = dict(stand=STAND, sit=SIT, ball=BALL)
