"""The unicorn as soft solids: a pose (a flat dict of numbers) in, a kit.Scene out, in its seven colours.

Today's curly foal (studio round 2, option 1; round 3's colours), given a back, a real neck and legs with joints. The
same face, horn, ringlets, streaked mane and tail, fluffy ankles and little hooves. Its old front head and side head were
two sizes; this is one, between them. It stands a little taller, so that a gait can be read.

The names in a pose are the kitten's, so kit_act works on it (panda_model.py says what they mean). Its own:
  tail (lift at the root, swing), tlag and tside (what the springs add at each of nine joints), mane (back, sideways), bounce (its curls longer or shorter), loft (its bunches blown up and out: it is falling),
  lock (the forelock, sideways and up), part (+1 or -1: which way the forelock falls; it swings across as it turns round),
  twinkle (the glint by the horn).
Hair is ropes: smooth curves of short lengths whose streaks are places round the straight rope, so they bend with it.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
from kit import v3, unit, rot
from unicorn_r3 import OPTIONS

K.size(0.44)                                                             # critter_scale in godot/critters/unicorn.gd
SKULL = v3(56.5, 49.5, 50.5)
EYES = (25.2, -1.3, 12.0, 14.0)
# Its nose, a soft pink triangle with a shine, close over a small smile: places in units from a point near the tip of its snout (_nose)
NOSE = [(-4.4, -0.1), (-5.2, 0.9), (-5.5, 1.7), (-5.2, 2.4), (-4.4, 2.8), (-3.1, 3.1), (-1.2, 3.2), (1.2, 3.2), (3.1, 3.1), (4.4, 2.8), (5.2, 2.4), (5.5, 1.7), (5.2, 0.9), (4.4, -0.1), (3.2, -1.3), (2.1, -2.2), (1.1, -2.8), (0.0, -3.0), (-1.1, -2.8), (-2.1, -2.2), (-3.2, -1.3)]
SMILE = [(x, -3.4 * math.cos(math.pi / 2 * x / 6.2)) for x in np.linspace(-6.2, 6.2, 13)]
LEGGY = 9.0                                                              # the poses are written for a foal this much shorter in the leg
BAND, TWIST = 12.5, 330.0                                                # how far apart two locks' streaks start; the length of hair in which a streak goes once round it
VARIANTS = {'common': '1', 'cotton_candy': '3', 'sky': '5', 'rainbow': '2', 'golden_sun': '7', 'starry_night': '8', 'twilight_neon': '9'}

STAND = dict(
    yaw=90.0, x=0.0, y=0.0, z=0.0,                                       # facing right
    hip=(0, 61, -27), hip_p=0.0, hip_w=0.0, chest=(0, 62, 26), chest_p=0.0, chest_w=0.0, belly=-2.0, fat=1.0, lean=0.0,
    head=(0, 135, 60), hyaw=34.0, hpitch=4.0, hroll=0.0,
    fl=(12, 0, 40), fr=(-12, 0, 27), bl=(13, 0, -42), br=(-13, 0, -29),    # own left, own right: facing right, l is the far side
    fl_p=0.0, fr_p=0.0, bl_p=0.0, br_p=0.0, fl_w=0.0, fr_w=0.0, bl_w=0.0, br_w=0.0,
    ear_l=0.0, ear_r=0.0, ear_wl=0.0, ear_wr=0.0,                         # + pricked forward, - laid back; and tipped outwards
    lid_l=0.0, lid_r=0.0, wide=1.0, look=(0.0, 0.0), mouth=0.0, grin=1.0, light=1, tongue=0.0, happy=0.0, tight=0.0, brow=0.0, dizzy=0.0, spin=0.0, breath=0.0,
    tail=(38.0, 0.0), tlag=(0.0,) * 9, tside=(0.0,) * 9, mane=(0.0, 0.0), bounce=(0.0,), lock=(0.0, 0.0), part=1.0, twinkle=0.0, floor=1.0, loft=0.0,
)
SIT = dict(
    STAND, yaw=0.0, hip=(0, 37, -25), hip_p=36.0, chest=(0, 69, 14), chest_p=40.0, belly=0.0, head=(0, 133, 34), hyaw=0.0, hpitch=5.0,
    fl=(12, 0, 34), fr=(-12, 0, 34), bl=(33, 0, 6), br=(-33, 0, 6), bl_w=14.0, br_w=14.0, tail=(-4.0, 48.0),
)


_march = K._march
K._march = lambda R, z, lo, most, eps: _march(R, z, lo, 200 if most > 16 else most, eps)      # a ray that skims the snout needs longer, or it leaves a dark scrap beside it


def aside(p):
    """Side-on, its face is side-on too, so that its snout and its fringe are seen: the poses' heads look towards us, by 34 degrees in its trot, which
    is 62 here. Only as far as its body is side-on, and never when it looks back past us. The part of the way between is gone through quickly:
    at 45 to 60 degrees the far curls look like lumps under its jaw."""
    y, h = p['yaw'], p['hyaw']
    sd = 1 if y > 0 else -1
    if abs(y) > 118 or h * sd <= 0:
        return h
    w = float(K.ease((abs(y) - 40) / 24))
    return sd * (abs(h) * (1 - w) + w * float(np.interp(abs(h), (0, 14, 22, 34, 62, 90), (0, 34, 58, 64, 76, 90))))


def skull(az, el, k=1.0):
    a, e = math.radians(az), math.radians(el)
    return v3(SKULL[0] * math.sin(a) * math.cos(e), SKULL[1] * math.sin(e), SKULL[2] * math.cos(a) * math.cos(e)) * k


def finer(P, radii, step=7.0):
    """The same rope through a smooth curve, in short lengths, so that its streaks don't break at the joints."""
    P = np.asarray(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out, rad = [], []
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]
        n = max(1, int(round(np.linalg.norm(c - b) / step)))
        for t in np.arange(n) / n:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            k = t * t * (3 - 2 * t)
            rad.append(radii[i] * (1 - k) + radii[i + 1] * k)
    return out + [P[-1]], rad + [radii[-1]]


def rope(s, name, pts, radii, shift=0, k=6.0, side=None, by=None):
    """side: the critter's own sideways, for a rope down its middle; by: a way that is mirrored for the other of a pair. The streaks are the same
    on both sides of the rope, so that a critter that has turned round is its own mirror image."""
    P, rad = finer(pts, [r - 1.4 for r in radii])
    s.group(name, k=k)
    ref, y = None, shift * BAND + (0 if name[:4] in ('tail', 'fore') else TWIST / 3.4)      # purple in front and pink bunches, as today's
    for i in range(len(P) - 1):
        d = P[i + 1] - P[i]
        n = float(np.linalg.norm(d))
        if n < 0.3:
            continue
        u = d / n
        ref = unit(np.cross(u, by) if side is None else side - u * (side @ u)) if ref is None else unit(ref - u * (ref @ u))      # the same side of it all the way down
        s.limb(name, P[i], P[i + 1], rad[i], rad[i + 1], near=ref, part='hair', rest=((0, y, 0), n))
        y += n


def ringlet(s, name, c, r, slot, spin=0.0):
    """A round curl. Its spiral always faces us, as it does in both of today's drawings."""
    s.group(name, k=1)
    s.egg(name, c, v3(r, r, r) - 1.2, K.camera().T @ rot(0, 0, spin), part='curl', rest=((100.0 * slot, 0, 0), (10, 10, 10)))


def ears_and_horn(s, at, R, p):
    """What stands on its head: ears, horn, forelock. A hat is drawn round them (pu_wear.py). Gives the horn's base, way and tip."""
    for sd, e, w in ((1, p['ear_l'], p['ear_wl']), (-1, p['ear_r'], p['ear_wr'])):
        E = R @ rot(0, 0, sd * (16 + 0.35 * abs(e) + w)) @ rot(sd * w * 0.7, -e)
        b = at(skull(sd * 78, 50, 0.96))
        g = 'ear' + ('l' if sd > 0 else 'r')
        s.group(g, k=6)
        for c, r in (((0, 6, 0), (10, 12.4, 6)), ((0, 17, 0), (6.8, 13.4, 4.2)), ((0, 26, 0), (3.0, 12.4, 2.6))):
            s.egg(g, b + E @ v3(c), r, E, part='ear', rest=(c, r))
    hb, hd = at(skull(0, 62, 0.97)), R @ unit([0, 1.0, 0.42])
    tip = hb + hd * 47
    s.group('horn', k=1)
    s.limb('horn', hb, tip, 7.4, 0.9, near=R[:, 2], part='horn')
    s.group('ring', k=1)
    s.egg('ring', hb + hd * 4.5, (10, 2.6, 10), K.aim(hd, R[:, 2]), part='ring')
    lx, ly = p['lock']
    long = [(-92, 60), (-60, 66), (-32, 60), (-8, 50), (9, 38), (10, 25), (0, 16.5), (-9, 20)]      # the big lock: from behind its right ear across its brow, and hooked up at the end
    short = [(-24, 75), (-38, 67), (-51, 57), (-60, 46), (-66, 37), (-70, 29), (-72, 23), (-73, 19)]
    for g, sd in (('fore1', -1), ('fore2', 1)):                          # which is the big one passes over as it turns round; they never slide
        u = 0.5 - 0.5 * sd * p['part']
        way = [(-sd * (a * u + c * (1 - u)), b * u + d * (1 - u)) for (a, b), (c, d) in zip(long, short)]
        rad = [a * u + c * (1 - u) for a, c in zip((8, 13, 15, 14, 10.5, 7, 4.5, 3), (9, 12, 12.5, 10.5, 8, 6, 4.5, 3))]
        k = len(way) - 1
        rope(s, g, [at(skull(az + lx * i / k, el + ly * i / k, 1.0 + 0.02 * i / k)) for i, (az, el) in enumerate(way)], rad, 3.5, 5, by=R @ v3(sd * 0.3, 0.2, 1.0))
    return hb, hd, tip


def tall(y, low, high):
    """How much of its extra length of leg shows, by how high that end of it is: none lying down, all of it standing."""
    return LEGGY * min(1.0, max(0.0, (y - low) / (high - low)))


def model(p, version=''):
    s = K.Scene()
    up = tall(p['chest'][1], 30, 60)
    p = dict(p, hyaw=aside(p), hip=(p['hip'][0], p['hip'][1] + tall(p['hip'][1], 38, 58), p['hip'][2]), chest=(p['chest'][0], p['chest'][1] + up, p['chest'][2]), head=(p['head'][0], p['head'][1] + up, p['head'][2]))
    B = rot(p['yaw'])
    o = v3(p['x'], p['y'], p['z'])
    W = lambda q: o + B @ v3(q)
    hip, chest = v3(p['hip']), v3(p['chest'])
    lean = rot(0, 0, p['lean'])
    fat, br = p['fat'], 1 + 0.030 * p['breath']
    Lh, Lc = lean @ rot(p['hip_w'], p['hip_p']), lean @ rot(p['chest_w'], p['chest_p'])
    s.group('torso', k=13)
    s.egg('torso', W(hip), v3(25.4, 26.5, 27) * fat, B @ Lh, part='body')
    d = chest - hip
    n = float(np.linalg.norm(d))
    u, up = unit(d), unit(Lh[:, 1] + Lc[:, 1])
    side = unit(np.cross(up, u))
    Rm = np.stack([side, unit(np.cross(u, side)), u], 1)
    mid = (hip + chest) / 2 + Rm @ v3(0, p['belly'], 0)
    s.egg('torso', W(mid), v3(25.6 * br, 25.4 * br, max(24, n * 0.61)) * fat, B @ Rm, part='body')
    s.egg('torso', W(chest), v3(24.4 * br, 25.6 * br, 24.5) * fat, B @ Lc, part='body')
    H, R = W(p['head']), rot(p['hyaw'], p['hpitch'], p['hroll'])
    nape = H + R @ v3(0, -10, -20)
    a = W(chest + Lc @ v3(0, 6, 6))
    half = W(chest) * 0.45 + nape * 0.55 + B @ v3(0, 0, 1.5)
    s.limb('torso', a, half, 20.5, 17, part='body')
    s.limb('torso', half, nape, 17, 18.5, part='body')
    # --- legs: the knee folds the hoof back; stifle and hock fold it forward, and fold together
    feet, hooves = {}, {}
    for n, front in (('fl', True), ('fr', True), ('bl', False), ('br', False)):
        sd = 1 if n[1] == 'l' else -1
        Rp = rot(sd * p[n + '_w'], p[n + '_p'])
        foot, off = v3(p[n]), v3(0, 15, -3.5)
        ank = foot + Rp @ off
        if front:
            top = chest + Lc @ v3(sd * 14, -7, 5)
            s.group(n, k=7, into='torso', kin=10, root=W(top), reach=26)
            j, past = _reach(top, ank, 28, 27, (sd * 0.05, 0.0, 1.0))
            s.limb(n, W(top), W(j), 10, 7.0, part='leg')
            s.limb(n, W(j), W(past), 7.2, 6.0, part='leg')
        else:
            top = hip + Lh @ v3(sd * 14.5, -4, -3)
            s.group(n, k=7, into='torso', kin=10, root=W(top), reach=28)
            fold = min(1.0, max(0.0, (53 - float(np.linalg.norm(ank - top))) / 32))        # the more it folds, the further the stifle comes forward
            q = math.radians(45 + 34 * fold)
            stifle = top + rot(0, p['hip_p'] * 0.5) @ v3(sd * 1.5, -math.cos(q) * 17, math.sin(q) * 17)
            j, past = _reach(stifle, ank, 24.5, 26, (sd * 0.1, 0.1, -1.0))
            s.egg(n, W(top), (10.5, 15.5, 14), B @ Lh, part='leg')
            s.limb(n, W(top), W(stifle), 12.4, 10, part='leg')
            s.limb(n, W(stifle), W(j), 10, 6.6, part='leg')
            s.limb(n, W(j), W(past), 6.8, 6.0, part='leg')
        foot = past - Rp @ off
        Rw, f = B @ Rp, W(foot)
        g = 'hoof-' + n
        s.group(g, k=4)
        s.limb(g, f + Rw @ v3(0, 9, -0.5), f + Rw @ v3(0, 6, 1.5), 6.2, 7.4, part='hoof')
        s.egg(g, f + Rw @ v3(0, 5.0, 2), (9.0, 5.0, 9.8), Rw, part='hoof')
        g = 'cuff-' + n
        s.group(g, k=1)
        for i in range(6):
            a = math.radians(i * 60 + 30)
            r = 5.0 + (0.8 if i % 2 else 0)
            s.egg(g, f + Rw @ v3(math.sin(a) * 7.4, 13.4 + (1.6 if i % 2 else 0), math.cos(a) * 7.4 - 2.0), (r, r, r), part='cuff')
        feet[n] = (f, f[1] < 0.4 and abs(p[n + '_p']) < 12)
        hooves[n] = (f, Rw)
    # --- tail: a rope of nine joints, up and out and down, rolled at the end
    root = hip + Lh @ v3(0, 14, -22)
    back = -Lh[:, 2]
    lift, swing = p['tail']
    fwd = unit(v3(back[0], 0, back[2] - 1e-6))
    across = unit(np.cross([0, 1.0, 0], -fwd))
    low, was = 14.0 - 110.0 * (1 - p['floor']), None                     # on a wall there is no floor for it to lie on
    a, sw, q, pts = math.degrees(math.asin(max(-1, min(1, back[1])))) * 0.6 + lift, swing, root, [root]
    for i, t in enumerate((0, -17, -25, -26, -25, -18, -6, 4, 14)):       # how each joint bends down, and the end back up
        a += t + p['tlag'][i]
        sw += p['tside'][i] + (swing * 0.24 if 0 < i < 7 else 0)
        a = max(a, -math.degrees(math.acos(1 - min(1.7, max(0.0, q[1] - low) / 46))) - 1.8 * max(0.0, p['y']))      # near the ground it curves on to it, not through it
        was = a = a if was is None else min(was + 27, max(was - 27, a))      # and never a kink
        e, w = math.radians(a), math.radians(sw)
        q = q + ((fwd * math.cos(w) + across * math.sin(w)) * math.cos(e) + v3(0, math.sin(e), 0)) * 11.8
        pts.append(q)
    bones = [W(q) for q in pts]
    rope(s, 'tail', bones, [7, 11, 14, 15, 14.5, 13, 11, 9, 7, 6], side=B @ across)
    end = bones[-1] - bones[-2]
    ringlet(s, 'curl-t', bones[-1] + end * 0.35 - B @ fwd * 6 + v3(0, 3, 0) + B @ across * 1.5, 10.5, 3, 30)
    # --- mane: a crest down the neck, a curtain each side of it, three ringlets at the end of each
    mb, ms = (math.tan(math.radians(max(-60, min(60, v)))) for v in p['mane'])
    at = lambda v: H + R @ v3(v)
    withers = W(chest + Lc @ v3(0, 19, 2))
    rope(s, 'crest', [at(skull(180, 84, 0.99)), at(skull(180, 55, 1.03)), at(skull(180, 22, 1.05)), at(skull(180, -12, 1.02)),
                      (at(skull(180, -30, 0.95)) + withers) / 2 + B @ v3(0, 4, -9), withers + B @ Lc @ v3(0, 2, -4)], [11, 16, 17, 16, 13, 8], 2, 7, side=R[:, 0])
    Fb = B @ v3(0, 0, 1)
    for sd in (1, -1):
        ours = v3(0, 0, 110) * max(0.0, -sd * math.sin(math.radians(p['yaw'])))      # the bunch on the tail's side stays on our side of its back as the head comes round
        rope(s, 'nape' + ('l' if sd > 0 else 'r'), [at(skull(180 - sd * a, e, f)) for a, e, f in ((40, 66, 0.97), (38, 40, 0.99), (34, 12, 1.0), (27, -16, 0.97), (16, -34, 0.92))], [9, 14, 15, 13, 8], 3, 7, by=R @ v3(sd * 0.3, 0.2, 1.0))
        q = at((sd * SKULL[0] * 0.70, SKULL[1] * 0.58, -SKULL[2] * 0.36))
        pts = [q]
        for i in range(5):
            w = (i + 1) / 5
            q = q + unit(R @ v3(sd * (0.80 - 0.62 * w), 0, -0.22 + 0.22 * w) + R @ v3(sd * 0.45 * p['loft'] * (1 - w), 0, 0) + v3(0, -1 + 3.0 * p['loft'] * (0.30 + 0.70 * w), 0) + (v3(1, 0, 0) * ms - Fb * mb) * w) * 17 * (1 + p['bounce'][0] * w)
            c = W(hip) + (W(chest) - W(hip)) * min(1.1, max(0.0, float((q - W(hip)) @ (W(chest) - W(hip))) / float(d @ d)))
            e = q - c                                                    # it lies over the shoulder, not through it
            gap, need = float(np.linalg.norm(e)), 37.0
            if gap < need and version != 'bare':
                e = e + (B @ v3(sd * 9, 0, 0) + ours) * (1 - gap / need)
                q = c + unit(e) * need
            q = v3(q[0], max(q[1], 10.0 - 60 * (p['y'] > 1)), q[2])
            pts.append(q)
        nm = 'l' if sd > 0 else 'r'
        out = R @ v3(sd * 9.5, 0, 6)
        curls = []
        for i, (k, r) in enumerate(((3, 12.5), (4, 11.5), (5, 10.5))):
            q = pts[k] + out * (1 - 0.15 * i) + v3(0, -3, 0)
            c = W(hip) + (W(chest) - W(hip)) * min(1.1, max(0.0, float((q - W(hip)) @ (W(chest) - W(hip))) / float(d @ d)))
            gap, need = float(np.linalg.norm(q - c)), 27.0 + r              # all three rest on its back, none sinks into it
            if gap < need and version != 'bare':
                q = c + unit(q - c + (B @ v3(sd * 9, 0, 0) + ours) * (1 - gap / need)) * need
            curls.append(q)
        hang = curls[2] - curls[0]
        curls[2] = curls[0] + hang * min(1.0, 37.0 / float(np.linalg.norm(hang)))      # evenly down the lock, however it stretches
        curls[1] = (curls[0] + curls[2]) / 2
        behind = K.camera().T @ v3(0, 0, 7)                               # the lock ends behind its last curl, and never cuts across it
        pts[2], pts[3], pts[4], pts[5] = pts[2] - behind * 0.5, pts[3] - behind, curls[1] - behind, curls[2] - behind
        rope(s, 'curtain-' + nm, pts, [11, 15, 15, 13, 9, 6], 1, 6, by=R @ v3(sd * 0.3, 0.2, 1.0))
        for i, r in enumerate((12.5, 11.5, 10.5)):
            ringlet(s, f'curl-{nm}{i}', curls[i], r, i + 3, 40 * i)
    # --- head, ears, horn, forelock
    s.group('head', k=20, inner=70)                                         # its snout is part of its face, softly: a sharper join draws a stray line at its edge
    s.egg('head', H, SKULL, R, part='skull', rest=((0, 0, 0), SKULL))
    low, out = -SKULL[1] * 0.53, SKULL[2] * 0.80
    m = ((0, low + 2, out), (15, 13, 24))
    s.egg('head', H + R @ v3(m[0]), m[1], R, part='skull', rest=m)
    tip_ = m = ((0, low + 1 - 0.8 * p['mouth'], out + 23), (14.5, 12 + 2.0 * p['mouth'], 12.5))
    s.egg('head', H + R @ v3(m[0]), m[1], R, part='muzzle', rest=m)
    hb, hd, tip = ears_and_horn(s, at, R, p)
    # a glint by the horn, facing us
    C = K.camera()
    g = tip + C.T @ v3(12 * p['part'], -3, 0)
    for a, wd, c in ((5.6, 4.8, None), (1.6, 7.4, None), (5.2, 1.7, '#FFFFFF'), (1.4, 4.4, '#FFFFFF')):
        a *= 0.80 + 0.20 * math.cos(2 * math.pi * p['twinkle'])
        for v in (v3(a, 0, 0), v3(0, a, 0)):
            s.marks.append(([g - C.T @ v, g + C.T @ v], wd, c, 1.0))
    # --- the record
    up2 = unit(v3(p['head']) - chest)
    s.record = dict(head=(H, SKULL, R), body=W(mid), feet=feet, bones={'tail': bones},
                    anchors=dict(paw=hooves['fr'][0] + v3(0, 6, 0), mouth=H + R @ v3(0, -26, 75), scruff=W(chest + up2 * 34) - R @ v3(0, 0, 20), tail=bones[-1], horn=hb + hd * 25, tip=tip),
                    neck=(W(chest * 0.5 + v3(p['head']) * 0.5), B @ K.aim(up2), 24), chest=(W(chest) + B @ Lc @ v3(0, -12, 24), B @ Lc, 24), grip=(*hooves['fr'], 9))
    s.face = K.Face(H, R, SKULL, EYES, mouth_at=(0.0, -28.0 - 5.0 * p['mouth']), muzzle=38.0, lid=(p['lid_r'], p['lid_l']), shut='tight' if p['tight'] > 0.5 else 'up' if p['happy'] > 0.5 else 'down', wide=p['wide'], look=p['look'],
                    mouth_open=p['mouth'], grin=p['grin'], light=p['light'], tongue=p['tongue'], brow=p['brow'], eye=lambda *a: _eye(*a, dizzy=p['dizzy'], spin=p['spin']), gone=lambda sd: _hidden(s.face, sd))
    s.face.snout, s.face.nosed, s.face.gape, s.face.lick, s.face.mouth_open, s.face.tongue = tip_, None, p['mouth'], p['tongue'], 0.0, 0.0      # _nose paints its mouth and tongue too
    return s


def _reach(top, ank, la, lb, pole):
    k = min(1.4, max(1.0, np.linalg.norm(ank - top) / (la + lb - 0.5)))
    return K.reach_joint(top, ank, la * k, lb * k, pole)


LASH = ((-0.8, -0.62, -7, -4), (-0.3, -0.98, -4, -8), (0.3, -1.0, 1, -9))


def _hidden(f, sd):
    """Its far eye goes from whole to hidden, behind the bridge of its nose: for a picture or two in a turn it was a sliver on the edge of its face."""
    return 46 < abs(f.yaw) < 118 and sd == (1 if f.yaw > 0 else -1)


def _nose(cv, f, look, head):
    """Its nose and smile, painted on the end of the snout itself, so that they stay on it however it turns. Side-on they slide round to our side."""
    C, near = K.camera(), -1 if f.yaw > 0 else 1
    t = float(K.ease(min(1.0, max(0.0, (abs(f.yaw) - 14) / 44))))
    c, r = v3(f.snout[0]), np.array(f.snout[1], float)
    def on(az, el):                                                      # a place on the snout, by its angles: where it is on the page, and how far it faces us
        a, e = math.radians(az), math.radians(el)
        d = v3(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
        return (C @ (f.c + f.R @ (c + r * d)))[:2], (C @ (f.R @ unit(d / r)))[2]
    az, el = near * 30 * t, 38 - 11 * t
    q, n = on(az, el)
    wide = float(np.hypot(*(on(az + 8, el)[0] - q))) / (r[0] * math.radians(8) * math.cos(math.radians(el)))
    up = (C @ f.R[:, 1])[:2]
    up = up / max(1e-6, np.hypot(*up))
    across = np.array([up[1], -up[0]]) * max(0.45, min(1.0, wide))
    def nose():
        if n > -0.35:
            cv.fill([q + across * x + up * y for x, y in NOSE], '#E5718F', only=head)
            cv.fill([q + across * (1.5 * math.cos(a) - 2.0) + up * (0.8 * math.sin(a) + 1.4) for a in np.linspace(0, 2 * math.pi, 15)[:-1]], '#FFFFFF', only=head)
    gape = f.gape
    if f.lick > 0.04 and gape < 0.3:                                     # licking: out past its lip, under its nose, with its mouth shut (a laugh has a tongue of its own)
        a, b = math.radians(-22), f.lick
        root = C @ (f.c + f.R @ (c + r * v3(0, math.sin(a), math.cos(a))))
        out = (C @ f.R[:, 2])[:2]
        shape = K.curve([root[:2] + out * x + up * y for x, y in ((-5, 4), (6 * b, 5), (14 * b, 3 + 3 * b), (16.5 * b, 0), (13 * b, -4.5), (5 * b, -6), (-5, -4))])
        cv.fill(shape, '#F08C8C', z=root[2] + 14)
        cv.stroke(shape, 2.4, look.ink, z=root[2] + 14)
        gape = 0.0
    if gape <= 0.04:
        line = [on(near * 44 * t + math.degrees(x / r[0]), -4 * t + math.degrees(y / r[1])) for x, y in K.curve(SMILE)]
        line = [p for p, n in line if n > -0.05]
        if len(line) > 1:
            cv.stroke(line, 3.0, look.ink, only=head)
        return nose()
    o, g = gape, f.grin                                                  # the kit's open mouth, but side-on it opens where the smile is, not on the edge of its lip
    m, ring, tongue = on(near * 44, -14)[0], [], []
    for a in np.linspace(0, 2 * math.pi, 25)[:-1]:
        x, y = math.cos(a), math.sin(a)
        low = -2.5 * y * y if y > 0 else (5 + 12 * o) * y
        ring.append((11 * (0.55 + 0.45 * o) * x * (1 - g) + (9 + 6 * o) * x * g, (-6 * o + (3 + 11 * o) * y) * (1 - g) + (4.5 + low) * g))
        tongue.append((7 * (0.5 + 0.5 * o) * x * (1 - g) + (4 + 6 * o) * x * g, (-6 * o - 4 - 5 * o + (1 + 4 * o) * y) * (1 - g) + (2.5 - 7.2 * o + (2 + 4.8 * o) * y) * g))
    def put(shape):
        front = [(C @ f.spot(f.mouth_at[0] + x, f.mouth_at[1] + y)[0])[:2] for x, y in shape]
        return np.array([p + (m + across * 0.62 * x + up * 0.62 * y - p) * t for p, (x, y) in zip(front, shape)])
    ring = put(ring)
    cv.fill(ring, '#8C3F45', only=head)
    cv.fill(put(tongue), '#F08C8C', only=head)
    cv.stroke(np.vstack([ring, ring[:1]]), 2.6, look.ink, only=head)
    nose()                                                               # last: its head right down in a sneeze, its open mouth was painted over it


def _eye(cv, f, look, sd, q, ac, up, wd, lid, head, dizzy=0.0, spin=0.0):
    """Tall and dark, a lit iris in its upper half, a small star among the shines, three lashes at the outer corner."""
    if f.nosed is not cv:                                                # once a picture, with the first eye. Each version is a picture of its own, of this same face
        f.nosed = cv
        _nose(cv, f, look, head)
    if wd < 0.24 or _hidden(f, sd):                                      # nearly edge on: gone, not a row of dashes
        return
    w = cv.window(q[0] - 40, q[1] - 40, q[0] + 40, q[1] + 40)
    if w is None:
        return
    at, X, Y = w
    x = ((X - q[0]) * ac[0] + (Y - q[1]) * ac[1]) / wd
    y = (X - q[0]) * up[0] + (Y - q[1]) * up[1]
    on = lambda *P: [(q[0] + a * wd * ac[0] + b * up[0], q[1] + a * wd * ac[1] + b * up[1]) for a, b in P]
    cv.put(at, ((x * sd + f.look[0] * sd - 15.5) / 11.0) ** 2 + ((y + f.look[1] + 17.0) / 5.4) ** 2 < 1, look.blush, 0.55, only=head)
    ex, ey = 12.0 * f.wide, 14.0 * f.wide
    if dizzy > 0.5 and lid <= 0.84:
        d = np.hypot(x, y * 0.86)
        cv.put(at, d < ex, '#FFFFFF', only=head)
        cv.put(at, (((d / 4.4 - (np.degrees(np.arctan2(y, x)) * sd + spin) / 360.0) % 1.0) < 0.42) & (d < ex), look.eye, only=head)
        cv.put(at, np.abs(d - ex) < 1.1, look.eye, only=head)
        return
    if lid > 0.84 and f.shut == 'tight':                                 # screwed up at a knock: > <
        cv.stroke(on((sd * 8, 7), (-sd * 7, 0), (sd * 8, -7)), 3.6, look.lash, only=head)
        return
    if lid > 0.84:
        s = 1 if f.shut == 'up' else -1
        curve = lambda a: s * (3.8 - 6.6 * (a / 11.0) ** 2)
        cv.stroke(on(*((a, curve(a)) for a in np.linspace(-11, 11, 13))), 3.2, look.lash, only=head)
        for a, l in ((9, 5), (3.5, 5.5)):                                # the lashes, at the outer end
            cv.stroke(on((sd * a, curve(a)), (sd * (a + l * 0.8), curve(a) + s * l * 0.7)), 2.4, look.lash, only=head)
        return
    h = 1 - 0.90 * lid                                                   # a soft squash, never a flat lid
    y = y + (0.30 if f.shut == 'down' else -0.30) * ey * (1 - h) + f.brow * x * sd * 0.25
    eh = ey * h
    yo = -(0.30 if f.shut == 'down' else -0.30) * ey * (1 - h)
    for ax, ay, dx, dy in LASH:
        px, py = -ax * ex * sd, -ay * eh + yo
        cv.stroke(on((px, py), (px - dx * 0.4 * sd, py - dy * 0.65), (px - dx * sd, py - dy)), 2.7, look.lash, only=head)
    ball = (x / ex) ** 2 + (y / eh) ** 2 < 1
    cv.put(at, ball, look.eye, only=head)
    cv.put(at, ball & ((x / (ex * 0.74)) ** 2 + ((y + eh * 0.30) / (eh * 0.52)) ** 2 < 1), look.iris, only=head)
    if h > 0.35:
        k, m = max(0.62, wd), min(1.0, (h - 0.25) / 0.6)
        sx = (X - q[0]) / k * f.light
        cv.put(at, ball & ((sx + ex * 0.35) ** 2 + (y - eh * 0.42) ** 2 < (ex * 0.42 * m) ** 2), '#FFFFFF', only=head)
        cv.put(at, ball & ((sx - ex * 0.42) ** 2 + (y + eh * 0.36) ** 2 < (ex * 0.19 * m) ** 2), '#FFFFFF', only=head)
        cv.put(at, ball & (np.sqrt(np.abs(sx - ex * 0.32)) + np.sqrt(np.abs(y - eh * 0.02)) < math.sqrt(ex * 0.27 * m)), '#FFFFFF', only=head)


# --- colours --------------------------------------------------------------------------------------------------------------------
def mix(a, b, t):
    v = K.rgb(a) * (1 - t) + K.rgb(b) * t
    return '#%02X%02X%02X' % tuple(int(round(float(c))) for c in v)


def stripe(i, n):
    """Streaks that run along the lock, as today's do, drifting slowly across it."""
    many = 3.4 if n < 5 else 5.4                                         # a rainbow needs narrower ones, or half of it never shows
    return lambda q: np.floor((np.arctan2(np.abs(q[:, 2]), q[:, 0]) / math.pi + q[:, 1] / TWIST) * many).astype(int) % n == i


def curl(i, n):
    return lambda q: np.round(q[:, 0] / 100).astype(int) % n == i


def spiral(i, n):
    def f(q):
        k = np.round(q[:, 0] / 100)
        x, y = q[:, 0] - 100 * k, q[:, 1]
        d, a = np.hypot(x, y) / 10, np.degrees(np.arctan2(y, x))
        t = (d / 0.42 + a / 360.0) % 1.0
        return (k.astype(int) % n == i) & (np.abs(t - 0.5) * 4.2 < 1.2) & (d < 0.76) & (q[:, 2] > 0)
    return f


def _strand(col, rest, parts, nrm):
    """One lighter strand down each lock."""
    m = (parts == 'hair') & (np.abs(np.arctan2(np.abs(rest[:, 2]), rest[:, 0]) - 1.1) * np.hypot(rest[:, 0], rest[:, 2]) < 1.3)
    col[m] += (255 - col[m]) * 0.5
    return col


def look(key):
    p = OPTIONS[key]
    m, n = p['mane'], len(p['mane'])
    marks = [(c, ('hair',), stripe(i, n)) for i, c in enumerate(m)] + [(c, ('curl',), curl(i, n)) for i, c in enumerate(m)]
    marks += [(mix(c, K.INK, 0.5), ('curl',), spiral(i, n)) for i, c in enumerate(m)]
    marks += [(p['horn_band'], ('horn',), lambda q: ((q[:, 1] / 47 * 5.2 - np.arctan2(q[:, 0], q[:, 2]) / (2 * math.pi)) % 1.0) < 0.42),
              ('#F4B3AA', ('ear',), lambda q: (q[:, 2] > 0.4) & (np.abs(q[:, 0]) < np.interp(q[:, 1], [0, 8, 33], [6, 6, 0])) & (q[:, 1] < 30))]
    L = K.Look(p['coat'], {'muzzle': p['muzzle'], 'hoof': p['hoof'], 'cuff': '#FFFFFF', 'horn': p['horn'], 'ring': p['ring'], 'hair': m[0], 'curl': m[0]}, marks,
               iris=p['iris'], finish=_strand, lash='#E9DDF2' if sum(K.rgb(p['coat'])) < 330 else K.INK)
    L.glow = bool(p.get('glow'))                                         # the game lays a soft light behind the horn, at the record's `horn`
    return L


LOOKS = {v: look(k) for v, k in VARIANTS.items()}
