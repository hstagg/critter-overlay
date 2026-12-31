"""The hedgehog as soft solids under one flat coat: a pose (a flat dict of numbers) in, a kit.Scene out.

It is the approved hedgehog (studio round 1, option G; godot/art/hedgehog/*.svg): a heart-shaped cream face with a widow's
peak, round ears at its edge, a halo of quills, paws on its tummy. The same body goes down on four legs, its nose out in
front as in that drawing, and rolls up: a back that bends, a brow that comes down over the face. Nothing is swapped for
another drawing. The game draws it smaller than the kitten's units (0.32 against 0.45), so its pen is finer.

THE COAT is one shape (the developer, 31 December: "the spikes should be one shape"). The solid says where the face, the paws and
the back are, and is not seen as a coat itself. Over it lies a cut-out (kit's sheet) in one brown: a string round the whole back as
it looks on the paper, with N points on it. The points stay where they are on the outline as it turns; the pale strokes lie
on the body and slide round with it, and that is what is seen to turn. The two hundred quills that were here before, each with
an edge and a pale tip of its own, are in the history (28 December).

A pose's places are in its own frame: X its own left, Y up, Z ahead, turned by yaw. The back runs from hip, climbing at
`trunk` degrees and bent forward by `round` in all. brow 0..1 draws the coat down over the face; Q 0..1 raises the quills
(0.35 at rest); ball 0..1 closes it up.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
from kit import v3, unit, rot, ease

HW = 84.0                                                                # a head's width: what hedgehog_study.md counts in
K.size(0.6)                                                              # these units are head-widths: 0.45 px each on the desktop, today's size exactly
FACE_R = v3(40, 28, 27)
EYES = (15, 0.4, 5.3, 6.4)
NOSE_Y = -9.6
CREAM, COAT, FLECK, PINK, FOOT = '#F9DDBF', '#7B5640', '#A98468', '#F4B3AA', '#7A5440'
SPINE = 36.0
HOOD = 0.62                                                              # how far the coat stands out round the face, 0 to 1: the same sitting and on all fours, or the head swells as it sits
CORE = 31.0                                                              # the shut ball, under its spines
N = 28                                                                   # points round the whole coat; the ones underneath lie flat
DOME = (47, 38, 47)                                                     # a dome over its back: across, out of it, along it
ASIDE = 74.0                                                            # how far its head is turned, side on
_JIT = np.random.RandomState(4).uniform(-1, 1, (N, 3))
FAT = (23.0, 28.0, 30.0, 28.5, 26.0)                                      # the coat's half-width at five places up the back

SIT = dict(                                                              # facing the player, paws on its tummy: today's sitting drawing
    yaw=0.0, x=0.0, y=0.0, z=0.0, hip=(0, 26, -7), trunk=80.0, round=22.0, lean=0.0, twist=0.0, fat=1.0, breath=0.0,
    head=(0, 70, 9), hyaw=0.0, hpitch=3.0, hroll=0.0, brow=0.0, Q=0.35, ball=0.0, hem=0.0,
    fl=(17, 27, 25), fr=(-17, 27, 25), bl=(15, 0, 17), br=(-15, 0, 17), fl_p=0.0, fr_p=0.0, bl_p=0.0, br_p=0.0, fl_w=0.0, fr_w=0.0, bl_w=20.0, br_w=20.0,
    ear_l=0.0, ear_r=0.0, lid_l=0.0, lid_r=0.0, wide=1.0, look=(0.0, 0.0), mouth=0.0, tongue=0.0, happy=0.0, frown=0.0, nose=0.0,
    grin=0.0, light=1, tight=0.0, elbow=0.0, spin=0.0, squash=1.0, pale=0.0,                                      # an arm busy at the face; a shut ball rolling, and landing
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


def _solid(p):
    """The soft body under the coat, its face and its feet."""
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
    rad = [lerp(r * fat, core, ball) for r in FAT]
    # a shut ball may roll (spin, degrees) and be squashed: every place on it goes through T
    S, sq = rot(0, p['spin']), p['squash']
    rolls = ball > 0.9 and (abs(p['spin']) > 0.01 or abs(sq - 1) > 1e-3)
    flat = v3(sq ** -0.5, sq, sq ** -0.5)
    T = (lambda q: o + B @ (flat * (mid + S @ (B.T @ (v3(q) - o) - mid)))) if rolls else (lambda q: v3(q))
    cen = [lerp(q + R[:, 1] * 3.0, mid + (q - mid) * 0.18, ball) for q, R in zip(pts, Rs)]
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
    # --- ears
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
        held = max(float(K.ease((foot[1] - 2) / 13)), p['pale']) if un is None else 1.0                          # a paw held up is cream, a foot on the ground dark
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
    near = max(-0.45, min(0.45, R[0, 2]))                                # side on, it stays by the cheek
    s.over = [n for n in ('fl', 'fr', 'bl', 'br') if ball < 0.05 for q in [C @ (feet[n][0] - H)] if q[2] > 8 and math.hypot(q[0], q[1]) < 50 and p[n][1] > 34]      # it crosses the face: over glasses
    if un is not None and ball < 0.1 and un < 0.98:                      # opening, both paws reach out in front of whatever it has round its neck
        s.over = ['fl', 'fr']
    # shut, a hat stays the right way up on top; no `neck` in the record means what is round the neck and on the face is tucked in with them
    s.record = dict(head=(lerp(H, W(mid) + v3(0, core - 38, 0), ball), FACE_R, between(R, rot(p['hyaw']), away) if ball > 0 else R), body=W(mid), feet=feet, bones=dict(back=[W(q) for q in back({**p, 'round': p['round'] * (1 - ball)})[1]]),
                    anchors=dict(paw=W(v3(p['fr']) + v3(0, 4, 5)), mouth=H + R @ v3(0, -16, 38), scruff=W(pts[3]) + B @ Rs[3] @ v3(0, 34, 0), tail=W(pts[0] - Rs[0][:, 2] * 22)),
                    neck=(lerp(H + R @ v3(0, -24, -4), floor(H + v3(-31 * near, -23, 30), 12.0), low), between(B @ K.aim(neck), rot(20 * near, 0, 8 * near), low), 27) if ball < 0.1 else None, chest=(W(pts[2] - Rs[2][:, 1] * 24), B @ Rs[2], 18))
    if ball < 0.925 and not covered and up < 0.876:                      # under the brow there are no eyes, so no glasses either
        s.face = K.Face(H, R, FACE_R, EYES, nose=(), mouth=(), blush=(26.5 - 8.0 * ball, -12.2 + 3.0 * ball, 6.9 - 1.5 * ball, 3.7), lid=(p['lid_r'], p['lid_l']), shut='tight' if p['tight'] > 0.5 else 'up' if p['happy'] > 0.5 else 'down', wide=p['wide'],
                        look=p['look'], mouth_open=p['mouth'], tongue=p['tongue'], brow=p['frown'], muzzle=12.0, mouth_at=(0.0, -16.0), shine=0.38, fine=0.60, grin=min(1.0, max(p['grin'], p['happy'])), light=p['light'])
        if p['mouth'] < 0.3 and ball < 0.3:
            s.marks.append(([H + R @ v3(x, y, z) for x, y, z in ((-6.2, -15.6, 27.5), (-3.4, -17.6, 30.0), (0, -18.3, 31.0), (3.4, -17.6, 30.0), (6.2, -15.6, 27.5))], 1.6, None, 1.0))
    return s


def hull(P):
    """The points of P (n, 2) that a string round them all would touch, anticlockwise."""
    P = sorted(map(tuple, P))
    def half(Q):
        out = []
        for q in Q:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (q[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (q[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(q)
        return out[:-1]
    return np.array(half(P) + half(P[::-1]))


def bare(s, p, C, H, R):
    """Where no pale stroke may lie, on its face or half hidden by the edge of it: a function of a place on the paper, 0 there and 1 outside."""
    at, up = (C @ H)[:2], (C @ R[:, 1])[:2]
    shut = float(ease((p['ball'] - 0.90) / 0.08) * ease((p['brow'] - 0.90) / 0.08))
    seen = (1 - shut) * float(ease(((C @ R[:, 2])[2] + 0.25) / 0.3))      # nor is there a face from behind
    edge, rolled = lerp(30, -17, p['brow']) + 4, float(ease((p['ball'] - 0.05) / 0.15))      # above the brow it is coat again, as it comes down

    def f(q):
        d = q - at
        k = float(ease((math.hypot(d[0] / 40.0, d[1] / 30.0) - 1.12) / 0.2))
        k = max(k, rolled * float(ease((d @ up - edge) / 8)))
        return 1 - seen * (1 - k)
    return f


def cloak(s, p, C, at_, clear, grow=5.0):
    """The coat's outline on the paper, from the eggs of its back and hood: (points round it, the pale strokes at its edge). at_: the middle of its face."""
    ball, Q = p['ball'], p['Q']
    P = []
    a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    ring = np.stack([np.cos(a), np.sin(a)], 1)
    for f in s.groups['coat'].forms:
        A = (C @ f.R)[:2] * f.r                                            # an egg's outline is an ellipse: what its half axes throw on the paper
        w, V = np.linalg.eigh(A @ A.T)
        P.append((C @ f.c)[:2] + ring * np.sqrt(np.maximum(w, 0)) @ V.T)
    B = rot(p['yaw']) @ rot(0, 0, p['lean'])                              # and a dome over the back, or it is a big head with a thin tail end
    ang, pts = back(p)
    R, c = B @ rot(p['twist'] / 2, ang[2]), v3(p['x'], p['y'], p['z']) + B @ (sum(pts) / 5)
    A = (C @ R)[:2] * (np.array(DOME) * (1 - ball) * (0.96 + 0.04 * p['fat'] + 0.45 * max(0.0, p['fat'] - 1.1)) + 20 * ball)
    w, V = np.linalg.eigh(A @ A.T)
    P.append((C @ (c + R @ v3(0, 6, -1)))[:2] + ring * np.sqrt(np.maximum(w, 0)) @ V.T)
    h = hull(np.concatenate(P))
    h[:, 1] = np.maximum(h[:, 1], (C @ v3(p['x'], p['y'], p['z']))[1] + 3)      # flat where it meets the ground
    d = np.linalg.norm(np.diff(np.vstack([h, h[:1]]), axis=0), axis=1)
    L = np.concatenate([[0], d.cumsum()])
    full = np.vstack([h, h[:1]])
    mid = (full[:-1] * d[:, None]).sum(0) / d.sum()
    at = lambda u: np.stack([np.interp(u % 1 * L[-1], L, full[:, i]) for i in (0, 1)], -1)
    U = np.linspace(0, 1, 721)[:-1]                                        # begun straight under its middle, wherever the string's own first point is
    pts = at(U)
    g = pts - mid
    u0 = U[np.argmin(np.where(g[:, 1] < 0, np.abs(g[:, 0]), 1e9))]
    spin = -p['spin'] / 360 if ball > 0.9 else 0.0
    front = (C @ (rot(p['yaw']) @ v3(0, 0, 1)))[0]                          # +1 when it goes to the right of the paper
    foot = min(q[1] for q in h)
    step = L[-1] / N
    fr = np.array([40.0, 30.0])
    wall = float(ease((p['trunk'] - 30) / 25) * ease((abs(front) - 0.7) / 0.2)) * (1 - ball)      # upright and side on: a wall, or its own paws, in front of it
    out, strokes = [], []
    k = np.arange(N * 2 + 1) / (N * 2)
    base = at(u0 + k + spin)
    for i in range(N):
        a0, m, b0 = base[2 * i], base[2 * i + 1], base[2 * i + 2]
        t = unit(b0 - a0)
        n = np.array([t[1], -t[0]])                                        # anticlockwise, so out is to the right of the way we go
        low = float(ease((-n[1] - 0.45) / 0.35)) * (1 - 0.6 * float(ease((ball - 0.5) / 0.4)))
        ground = float(ease((m[1] - foot - 2) / 9))
        q = (m + n * 10 - at_) / fr                                         # none out in front of a face seen from the side
        ahead = float(ease((q[0] * front + 0.1) / 0.5) * ease((1.5 + 0.5 * p['brow'] - np.hypot(*q)) / 0.3) * ease((abs(front) - 0.4) / 0.4))
        ahead = max(ahead, wall * float(ease((n[0] * front - 0.1) / 0.3) * ease((0.2 - q[1]) / 0.5)))
        k_ = (1 - low) * ground * (1 - ahead * (1 - ball))
        long = max(step * 0.92, 11.0) * np.interp(Q, (0, 0.35, 1.0), (0.80, 1.0, 1.35)) * (1 + 0.13 * _JIT[i, 0])
        lie = np.array([-front * (0.12 + 0.45 * max(0.0, n[1])) * (1 - ball), -0.22 * abs(n[0]) * (1 - ball)])                 # they lie back, away from the nose, and a little down
        g0 = grow * lerp(0.4, 1, k_)
        A, B = a0 + unit(a0 - mid) * g0, b0 + unit(b0 - mid) * g0
        tip = m + n * (g0 + long * k_) + lie * long * 0.75 * k_ + t * step * 0.12 * _JIT[i, 1]
        c0, c1 = (A + (m + n * g0)) / 2 + (tip - m) * 0.27, (B + (m + n * g0)) / 2 + (tip - m) * 0.27
        for c, X, Y in ((c0, A, tip), (c1, tip, B)):
            for v in np.linspace(0, 1, 6)[:-1]:
                out.append((1 - v) ** 2 * X + 2 * v * (1 - v) * c + v * v * Y)
        w = unit(tip - m)                                                  # a row of strokes at the roots of the points, and one behind it
        r = m + n * g0 - w * ((3.0 if i % 2 == 0 else 15.0) + 2.5 * _JIT[i, 2])
        strokes.append((r, w, k_ * clear(r), 1.0))
    return np.array(out), strokes, (mid, np.vstack([h, h[:1]]))


def strokes_on(s, p, C):
    """Pale strokes lying on the back itself: fixed places, so they go round with it."""
    B = rot(p['yaw']) @ rot(0, 0, p['lean'])
    S = rot(0, p['spin']) if p['ball'] > 0.9 else np.eye(3)
    A = B @ S @ rot(0, p['trunk'])                                         # Z up its back to the neck, Y out of it
    forms = s.groups['coat'].forms
    mid = sum(f.c for f in forms[:5]) / 5
    out = []
    for j, (th, n) in enumerate(((12, 4), (34, 9), (56, 13), (78, 16), (100, 16), (122, 13), (144, 9), (166, 4))):      # rings round the top of its back
        for i in range(n):
            u = _JIT[(i * 5 + j * 11) % N]
            f, t = (i + 0.5 * (j % 2) + 0.22 * u[0]) / n * 2 * math.pi, math.radians(th + 7 * u[1])
            e = v3(math.sin(t) * math.cos(f), math.cos(t), math.sin(t) * math.sin(f))
            d = A @ e
            far = 0.0
            for q in forms:
                a, b = q.R.T @ (mid - q.c) / q.r, q.R.T @ d / q.r
                x, y, z = b @ b, a @ b, a @ a - 1
                if y * y > x * z:
                    far = max(far, (-y + math.sqrt(y * y - x * z)) / x)
            at = mid + d * far
            way = A @ (v3(0, 0, -1) * (1 - p['ball']) + p['ball'] * v3(math.cos(t) * math.cos(f), -math.sin(t), math.cos(t) * math.sin(f)))
            way = unit(way - d * (way @ d))
            out.append((at, d, way, float(ease(((C @ d)[2] - 0.22) / 0.3)) * (float(ease((p['ball'] - 0.4) / 0.4)) if th > 100 else 1.0)))
    return out


def model(p):
    p, ball = dict(p), p['ball']
    side = 0.0
    if ball < 0.5:                                                       # side on, its nose goes out in front
        a = abs((p['yaw'] + 180) % 360 - 180)
        side = float(ease((a - 18) / 66) * (1 - ease((a - 128) / 40))) * float(ease((74 - p['trunk']) / 66)) * (1 - ball * 2)
        want = math.copysign(ASIDE, math.sin(math.radians(p['yaw'])))
        p['hyaw'] = lerp(p['hyaw'], want + min(20.0, max(-75.0, abs(p['hyaw']) - 34)) * math.copysign(0.4, want), side)
    d = p['hyaw']                                                        # sitting facing us, it looks to the side and no further: past that its nose lies on its own spines
    if 26 < abs(d) < 100:
        d = math.copysign(26 + 12 * (1 - math.exp((26 - abs(d)) / 12)), d)
        p['hyaw'] = lerp(p['hyaw'], d, float(ease((p['trunk'] - 50) / 28) * (1 - ease((abs(p['yaw']) - 45) / 30))) * (1 - min(1.0, ball * 3)))
    low = float(ease((60 - p['trunk']) / 40)) * (1 - ball) * (1 - float(ease((p['trunk'] - 87) / 8)))
    p['hem'] = max(p['hem'], 0.22 * low)                                 # its coat comes down over its legs: small feet under a dome
    s = _solid(p)
    C, H, opening = K.camera(), s.record['head'][0], p.get('unroll') is not None
    R = s.face.R if s.face else s.record['head'][2]
    # --- ears: rolling up, both go in behind the coat, whole; side on, the far one does
    tucked = 0.0 if opening else float(ease((ball - 0.01) / 0.36))
    away = dict(earl=tucked, earr=tucked)
    far = 'earl' if p['yaw'] > 0 else 'earr'
    away[far] = max(away[far], float(ease(side / 0.7)))
    hind = float(ease(-(C @ R[:, 2])[2] / 0.6)) * (1 - tucked)
    for n, a in away.items():
        for f in s.groups[n].forms if n in s.groups else ():
            f.c = lerp(f.c, H + (f.c - H) * 0.55 - R[:, 2] * 16, a)
            f.c = f.c + (0.08 * (f.c - H) * (1, 0.6, 1) + v3(0, 2, 0)) * hind      # seen from behind they stand clear of the coat, or its edge cuts them ragged
            if not opening:
                f.r = v3(8.9, 8.9, 4.0)
    # --- the face
    head = s.groups['head'].forms
    if ball < 0.3 and head:                                              # the dip in its brow is a shallow one
        small = 1 - 0.32 * ball
        s.egg('head', H + R @ v3(0, 1, 0) * small, v3(15, 19.5, 24) * small * (1 - 0.35 * side), R, part='face')
    if side > 0.5 and s.face and p['mouth'] < 0.7 and p['tongue'] < 0.05:      # side on, half a smile, along the near side of its snout, also when it is a little open: from there that is a scribble
        s.face.mouth_open = 0.0
        x = -1 if p['yaw'] > 0 else 1
        s.marks = [m for m in s.marks[:-1]]
        s.marks.append(([H + R @ v3(x * a, b, c) for a, b, c in ((1.5, -15.6, 33.0), (5.5, -15.8, 30.0), (8.6, -14.0, 26.0), (10.4, -11.0, 22.5))], 1.6, None, 1.0))
    s.groups['head'].plain = side > 0.4
    if side > 0 and len(head) > 1:                                       # nor is there a strip of its other cheek past the dip in its brow
        f = head[1 if p['yaw'] > 0 else 0]
        f.c, f.r = lerp(f.c, H, 0.9 * side), f.r * (1 - 0.45 * side)
    wall = float(ease((p['trunk'] - 30) / 25) * ease((abs(math.sin(math.radians(p['yaw']))) - 0.7) / 0.2)) * (1 - ball)
    # --- of its hind legs there is a foot, not a thigh, but when they hang; sitting, its tummy is an egg, as wide as its cheeks
    up, full = float(ease((p['trunk'] - 50) / 28)) * (1 - float(ease(ball / 0.3))), float(ease((p['fat'] - 1.1) / 0.4))
    ahead = rot(p['yaw'])[:, 2]
    for f, by in zip(s.groups['belly'].forms, (0, 0, 7, 11)):            # full of air it stays that narrow, or there is no coat left; and its chin comes in front of it
        f.r = f.r * np.array([1 + 0.24 * up * (1 - full), 1 + 0.04 * up, 1]) * (1 - 0.08 * full)
        f.c = f.c - ahead * by * up * (1 - 0.7 * full)
        f.r = f.r * np.array([1 - 0.45 * wall, 1, 1])                  # up a wall it sways, and its tummy came through its side
    for n in ('bl', 'br'):
        for f in s.groups[n].forms if n in s.groups else ():
            if f.kind == 'limb':
                thin = 0.8 * (1 - 0.9 * float(ease((p['trunk'] - 45) / 30)) * (1 - float(ease((abs(p[n][1]) - 1) / 8))) * (1 - float(ease((p['hip'][1] - p[n][1] - 30) / 8))))
                f.ra, f.rb = f.ra * thin, f.rb * thin
            else:
                f.r = f.r * np.array([0.92, 0.95, 0.85])
    # --- the coat
    clear = bare(s, p, C, H, R)
    out, strokes, (mid, edge) = cloak(s, p, C, (C @ H)[:2], clear)
    turn = lambda v: np.arctan2(v[..., 1], v[..., 0])
    ang, wide = turn(edge - mid), np.linalg.norm(edge - mid, axis=1)
    order = np.argsort(ang)
    for at, d, w, k in strokes_on(s, p, C):
        q, v, w = (C @ at)[:2], (C @ at)[:2] - mid, (C @ w)[:2]
        k *= clear(q) * float(ease((0.80 - (np.linalg.norm(v) + 17) / np.interp(turn(v), ang[order], wide[order], period=2 * math.pi)) / 0.14))      # those at the edge are the outline's own: these keep inside it
        if k > 0.05:
            strokes.append((q, w / max(np.linalg.norm(w), 1e-6), k, max(0.45, np.linalg.norm(w))))
    s.sheet('coat', out, min((C @ f.c)[2] for f in s.groups['coat'].forms[:5]) - 6 - 20 * wall, strokes, above=[n for n, a in away.items() if a <= 0.62 and n in s.groups])
    return s


def ear_in(q):
    return (q[:, 2] > 0) & (q[:, 0] ** 2 + (q[:, 1] + 0.4) ** 2 < 5.5 ** 2)


def dark(q):
    return q[:, 1] > 31


def _look(coat, fleck, skin, foot, **k):
    def finish(col, q, parts, n):                                        # the coat is one brown: no light on it and no shadow
        col[parts == 'coat'], col[parts == 'fleck'] = K.rgb(coat), K.rgb(fleck)
        return col
    return K.Look(coat, dict(fleck=fleck, belly=skin, face=skin, ear=skin, arm=skin, foot=foot, sole=skin, nose='#3B2A2C', glint='#FFFFFF'),
                  [(PINK, ('ear',), ear_in), (foot, ('arm',), dark)], shade=0.35, finish=finish, **k)


LOOKS = dict(common=_look(COAT, FLECK, CREAM, FOOT), blonde=_look('#C9A27A', '#E6CBA8', CREAM, '#B08A64'),
             albino=_look('#ECE5E0', '#FFFFFF', '#FBEEE6', '#E2D8D0', iris='#E06F8B', glow=True))
POSES = dict(stand=STAND, sit=SIT, ball=BALL)
