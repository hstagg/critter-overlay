"""The unicorn as a solid thing: one model for every view and pose, in its seven colours.

Today's curly foal (studio round 2, option 1; round 3's colours), given a back, a real neck and legs with joints. The
same face, horn, ringlets, striped mane and tail, fluffy ankles and little hooves. Its old front head and side head were
two sizes; this is one, between them. It stands a little taller so that a gait can be read.

Units, ground and directions are the panda's (panda_model.py). z = 0 is the middle of the barrel.
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import panda_solid as S
from panda_solid import Group, Names, heading, local, oval, reach, rgb, rx, ry, rz, stroke, curve, mix, unit
from unicorn_r3 import OPTIONS

RX, RY, RZ = 58.0, 51.0, 52.0
SLOTS = 12                                            # three, four or six colours of mane all go into twelve
N = Names(['coat', 'coat2', 'muzzle', 'hoof', 'fluff', 'horn', 'band', 'ring', 'ear', 'blush', 'eye', 'iris', 'shine', 'line', 'dot',
           'mouth', 'tongue'] + [f'm{i}' for i in range(SLOTS)] + [f's{i}' for i in range(SLOTS)] + [f'h{i}' for i in range(SLOTS)])
VARIANTS = {'lavender': '1', 'cotton_candy': '3', 'sky': '5', 'rainbow': '2', 'golden_sun': '7', 'starry_night': '8', 'twilight_neon': '9'}
OL = '#6B4A3A'


def palette(variant='lavender'):
    p = OPTIONS[VARIANTS[variant]]
    m = p['mane']
    dim = lambda a, k=0.90: a * np.array([k, k * 0.98, k * 1.01], np.float32)
    lit = dict(coat=rgb(p['coat']), coat2=rgb(p['coat_dk']), muzzle=rgb(p['muzzle']), hoof=rgb(p['hoof']), fluff=rgb('#FFFFFF'), horn=rgb(p['horn']),
               band=rgb(p['horn_band']), ring=rgb(p['ring']), ear=rgb('#F4B3AA'), blush=mix(p['coat'], '#F59C9C', 0.55), eye=rgb('#2B2330'),
               iris=rgb(p['iris']), shine=rgb('#FFFFFF'), line=rgb(OL), dot=mix(p['muzzle'], OL, 0.55), mouth=rgb('#A8504E'), tongue=rgb('#F08C8C'))
    dk = {k: dim(v) for k, v in lit.items()}
    dk['coat'] = rgb(p['coat_dk']) * 0.97
    dk['fluff'] = rgb('#EDE8F2')
    for i in range(SLOTS):
        c = m[i % len(m)]
        lit[f'm{i}'], lit[f's{i}'], lit[f'h{i}'] = rgb(c), mix(c, OL, 0.5), mix(c, '#FFFFFF', 0.55)
        for q in 'msh':
            dk[f'{q}{i}'] = dim(lit[f'{q}{i}'], 0.89)
    for k in ('eye', 'iris', 'shine', 'line'):
        dk[k] = lit[k]
    return np.stack([lit[n] for n in N.names]).astype(np.float32), np.stack([dk[n] for n in N.names]).astype(np.float32), rgb(OL)


BASE = dict(
    yaw=90.0, at=(0.0, 61.0, 0.0), spine=0.0, arch=0.0, bend=0.0, roll=0.0,      # the barrel's middle; its pitch (+ rearing); its back's hump; sideways bend
    neck=(0.0, 72.0, 38.0),                                                       # from the shoulders to the head's middle
    head=(0.0, 0.0, 0.0),                                                         # turn (to its left), nod (down), tilt (to its left)
    fl=(14.0, 0.0, 33.0), fr=(-14.0, 0.0, 33.0), hl=(15.0, 0.0, -35.0), hr=(-15.0, 0.0, -35.0),
    flp=0.0, frp=0.0, hlp=0.0, hrp=0.0,                                           # each hoof's pitch, + toe up
    body=0.0,                                                                     # 1: hooves are placed from the barrel, not the ground
    ears=(0.0, 0.0), eyes=1.0, happy=0.0, look=(0.0, 0.0), mouth=0.0, dizzy=None,
    tail=(38.0, 0.0), tcurl=1.0,                                                  # the tail's lift at its root and its swing; how tight its end is curled
    tlag=(0.0,) * 9, tside=(0.0,) * 9,                                            # what its springs add at each joint
    mane=(0.0, 0.0), lock=(0.0, 0.0),                                             # the mane's swing (back, sideways) and the forelock's
    twinkle=0.0,
)


def pose(**k):
    p = dict(BASE)
    p.update(k)
    return p


def skull(az, el, k=1.0):
    a, e = math.radians(az), math.radians(el)
    return np.array([RX * math.sin(a) * math.cos(e), RY * math.sin(e), RZ * math.cos(a) * math.cos(e)]) * k


def lock(name, pts, radii, shift=0, k=5.0, band=9.0, slant=0.9, gap=2.0, shine=-0.5, line=1):
    """A lock of hair: a tapering rope striped round and along, with one light strand down it."""
    P, radii = finer([np.asarray(q, float) for q in pts], radii)
    ln = [np.linalg.norm(b - a) for a, b in zip(P, P[1:])]
    cum = np.concatenate([[0], np.cumsum(ln)])
    A, D = np.array(P[:-1], np.float32), np.array([unit(b - a) for a, b in zip(P, P[1:])], np.float32)
    ref = np.zeros_like(D)                            # the same side of the rope all the way down
    r = unit(np.cross(D[0], [0.3, 0.2, 1.0]))
    for i, d in enumerate(D):
        r = unit(r - (r @ d) * d)
        ref[i] = r
    bi = np.cross(D, ref)
    total = cum[-1]

    at, fr = np.array(P, np.float32), np.vstack([ref, ref[-1:]])
    fb = np.vstack([bi, bi[-1:]])

    def paint(Q, lab, al, nrm):
        # where it is along the rope, and round it: a soft average over the joints near it, so nothing steps
        d2 = ((Q[:, None, :] - at[None]) ** 2).sum(2)
        w = np.exp(-(d2 - d2.min(1, keepdims=True)) / 60.0)
        w /= w.sum(1, keepdims=True)
        s, rad = w @ cum.astype(np.float32), w @ np.asarray(radii, np.float32)
        u, v = (nrm * (w @ fr.astype(np.float32))).sum(1), (nrm * (w @ fb.astype(np.float32))).sum(1)
        ang = np.arctan2(v, u)
        n = np.floor((s + slant * rad * np.cos(ang - 0.6) * 1.4) / band).astype(int) + shift
        hi = (np.abs(ang - shine) < 1.6 / np.maximum(rad, 2)) & (s > total * 0.08) & (s < total * 0.72)
        return np.where(hi, N['h0'], N['m0']).astype(np.int16) + (n % SLOTS).astype(np.int16)
    g = Group(name, paint, gap=gap, line=line)
    for i in range(len(P) - 1):
        g.rod(P[i], P[i + 1], radii[i], radii[i + 1], k if i else 0, i)
    return g


def finer(P, radii, step=5.0):
    """The same rope through a smooth curve, in short lengths, so that its stripes don't break at the joints."""
    P = np.asarray(P)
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


def ringlet(c, r, slot, spin=0.0):
    """A round curl. Its spiral always faces us, as it does in both of today's drawings."""
    c = np.asarray(c, float)
    C = S.rx(S.PITCH)
    cc = (C @ c).astype(np.float32)

    def paint(P, lab, al, nrm):
        q = P @ C.T.astype(np.float32) - cc
        d, a = np.hypot(q[:, 0], q[:, 1]) / r, np.degrees(np.arctan2(q[:, 1], q[:, 0])) + spin
        t = (d / 0.42 + a / 360.0) % 1.0
        on = (np.abs(t - 0.5) * 0.42 * r < 1.15) & (d < 0.72)
        return np.where(on, N[f's{slot % SLOTS}'], N[f'm{slot % SLOTS}']).astype(np.int16)
    return Group('curl', paint, gap=1.5, line=1).ball(c, r)


def build(p, variant='lavender', wear=None):
    H = heading(p['yaw'])
    HR = H @ rz(p['roll'])
    mid = H @ np.asarray(p['at'], float)
    B0 = HR @ ry(-p['bend'] / 2) @ rx(-(p['spine'] + p['arch']))
    B1 = HR @ ry(p['bend'] / 2) @ rx(-(p['spine'] - p['arch']))
    Bm = HR @ rx(-p['spine'])
    hips, chest = mid + B0 @ [0, 1, -27], mid + B1 @ [0, 2, 26]
    hc = chest + HR @ (np.asarray(p['neck'], float))
    ht, hn, hl = p['head']
    HD = HR @ ry(ht) @ rx(hn - 5.0) @ rz(-hl)
    withers = chest + B1 @ [0, 20, 2]

    body = Group('body', lambda P, lab, al, n: np.where(lab == 9, N['coat2'], N['coat']).astype(np.int16), gap=2.2)
    body.ball(hips, (29, 29.5, 28), B0, 0, 0).ball(mid + Bm @ [0, -2.5, 0], (30, 30, 34), Bm, 12, 0).ball(chest, (27.5, 29, 26), B1, 12, 0)
    at = hc + HD @ [0, -10, -20]
    body.rod(chest + B1 @ [0, 6, 6], chest * 0.45 + at * 0.55 + HR @ [0, 0, 1.5], 22, 18.5, 14, 0)
    body.rod(chest * 0.45 + at * 0.55 + HR @ [0, 0, 1.5], at, 18.5, 20, 10, 0)

    groups, feet = [body], {}
    for i, nm, sd, hind in ((1, 'hl', 1, True), (2, 'hr', -1, True), (3, 'fl', 1, False), (4, 'fr', -1, False)):
        J = B0 if hind else B1
        joint = (hips + B0 @ [sd * 15, -4, -3]) if hind else (chest + B1 @ [sd * 14.5, -7, 5])
        w = H @ np.asarray(p[nm], float)
        b = mid + Bm @ np.asarray(p[nm], float)
        f = w * (1 - p['body']) + b * p['body']
        fr = (H if p['body'] < 0.5 else Bm) @ rx(-p[nm + 'p'])
        past = f + fr @ [0, 15, -3.5]                                     # the fetlock, over the hoof
        if hind:
            stifle = joint + J @ [sd * 1.5, -11, 11]
            kn, past = reach(stifle, past, 21, 22, HR @ [sd * 0.1, 0.1, -1.0])
            body.ball(joint, (13, 17, 16), J, 9, i).rod(joint, stifle, 14, 11.5, 8, i)
            body.rod(stifle, kn, 11.5, 8.0, 7, i).rod(kn, past, 8.2, 7.4, 5, i)
        else:
            kn, past = reach(joint, past, 25, 22, HR @ [sd * 0.05, 0.0, 1.0])
            body.rod(joint, kn, 11.5, 8.4, 9, i).rod(kn, past, 8.6, 7.4, 5, i)
        f = past - fr @ [0, 15, -3.5]
        hoof = Group('hoof', lambda P, *a: np.full(len(P), N['hoof'], np.int16), gap=1.5, line=1)
        hoof.rod(f + fr @ [0, 9, -0.5], f + fr @ [0, 7, 1.5], 7.4, 8.6).ball(f + fr @ [0, 5.2, 2], (10.2, 5.2, 11), fr, 5)
        fluff = Group('fluff', lambda P, *a: np.full(len(P), N['fluff'], np.int16), gap=1.0, line=1)
        for j in range(6):
            a = math.radians(j * 60 + 30)
            fluff.ball(f + fr @ [math.sin(a) * 7.6, 13.0 + (1.6 if j % 2 else 0), math.cos(a) * 7.6 - 2.0], 6.0 + (0.8 if j % 2 else 0), None, 1.0, j)
        groups += [hoof, fluff]
        feet[nm] = f

    # --- tail: a rope of nine joints, up and out and down, rolled at the end
    root = hips + B0 @ [0, 15, -23]
    back = B0 @ [0, 0, -1.0]
    lift, swing = p['tail']
    step, pts, q = 11.8, [root], root
    side, up = B0 @ [1.0, 0, 0], np.array([0, 1.0, 0])
    base = math.degrees(math.asin(max(-1, min(1, back[1])))) * 0.6
    fwd = unit(np.array([back[0], 0, back[2]]) + 1e-6)
    turn = [0, -14, -26, -30, -26, -16, -6, 4, 14]                           # how each joint bends down, and the end back up
    a, sw = base + lift, swing
    for i, t in enumerate(turn):
        lag = p['tlag'][min(i, 8)]
        a += t + lag
        sw += p['tside'][min(i, 8)] + (swing * 0.35 if 0 < i < 5 else 0)
        d = (fwd * math.cos(math.radians(sw)) + side * math.sin(math.radians(sw))) * math.cos(math.radians(a)) + up * math.sin(math.radians(a))
        q = q + d * step
        if p['body'] < 0.5 and q[1] < 13.0:                                  # it lies along the ground, not through it
            q = np.array([q[0], 13.0, q[2]])
        pts.append(q)
    groups.append(lock('tail', pts, [7, 11, 14, 15, 14.5, 13, 11, 9, 7, 6], 0, 6, band=12.5))
    groups.append(ringlet(pts[-1] + (pts[-1] - pts[-2]) * 0.35 - fwd * 6 + np.array([0, 3.0, 0]) + side * 1.5, 10.5, 3, 30))

    # --- mane: a crest down the neck, a curtain each side of it, three ringlets at the end of each
    mb, ms = p['mane']
    W = lambda v: hc + HD @ np.asarray(v, float)
    crest = [W(skull(180, 84, 0.99)), W(skull(180, 55, 1.03)), W(skull(180, 22, 1.05)), W(skull(180, -12, 1.02)),
             (W(skull(180, -30, 0.95)) + withers) / 2 + HR @ [0, 4, -9], withers + B1 @ [0, 2, -4]]
    groups.append(lock('crest', crest, [11, 16, 17, 16, 13, 8], 2, 7, band=12.5))
    for sd in (1, -1):
        r0 = W([sd * RX * 0.70, RY * 0.58, -RZ * 0.36])
        pts, q, ang = [r0], r0, 0.0
        for i in range(5):
            o = (i + 1) / 5
            v = unit(HD @ np.array([sd * (0.80 - 0.62 * o), 0.0, -0.22 + 0.22 * o]) + np.array([0, -1.0, 0])
                     + HR @ np.array([math.tan(math.radians(ms)) * o, 0, -math.tan(math.radians(mb)) * o]))
            q = q + v * 17.0
            pts.append(q)
        groups.append(lock('curtain', pts, [11, 15, 15, 13, 11, 8], 5 if sd > 0 else 1, 6, band=12.5))
        out = HD @ np.array([sd * 9.5, 0, 6.0])
        for j, (i, r) in enumerate(((3, 12.5), (4, 11.5), (5, 10.5))):
            groups.append(ringlet(pts[i] + out * (1 - 0.15 * j) + np.array([0, -3.0, 0]), r, j + (1 if sd > 0 else 3), 40 * j))

    # --- the head
    view = math.degrees(math.atan2(*(HD.T @ (S.rx(S.PITCH).T @ [0, 0, 1.0]))[[0, 2]]))
    head = Group('head', lambda P, lab, al, n: paint_head(local(P, hc, HD), lab, p, view), gap=99, line=1)
    head.ball(hc, (RX, RY, RZ), HD, 0, 0)
    head.ball(hc + HD @ [0, -RY * 0.46, RZ * 0.80], (24, 16 + 2.5 * p['mouth'], 23), HD, 9, 1)
    groups.append(head)
    for sd, e in ((1, p['ears'][0]), (-1, p['ears'][1])):
        E = HD @ rz(-sd * (16 + 0.35 * abs(e))) @ rx(-e)
        b0 = hc + HD @ skull(sd * 78, 50, 0.96)
        def paint(P, lab, al, n, c=b0, R=E):
            q = local(P, c, R)
            w = np.interp(q[:, 1], [0, 8, 34], [6.5, 6.5, 0.0])
            return np.where((q[:, 2] > 0.5) & (np.abs(q[:, 0]) < w) & (q[:, 1] < 30), N['ear'], N['coat']).astype(np.int16)
        ear = Group('ear', paint, gap=1.5, line=1)
        ear.ball(b0 + E @ [0, 6, 0], (11, 13, 7), E).ball(b0 + E @ [0, 17, 0], (7.6, 14, 5), E, 6).ball(b0 + E @ [0, 26, 0], (3.6, 13, 3.2), E, 5)
        groups.append(ear)
    # horn, its ring
    hb, hd = hc + HD @ skull(0, 62, 0.97), HD @ unit([0, 1.0, 0.42])
    tip = hb + hd * 47

    def paint_horn(P, lab, al, n):
        x = local(P, hb, HD)
        a = np.degrees(np.arctan2(x[:, 0], x[:, 2]))
        return np.where(((al * 5.2 - a / 360.0) % 1.0) < 0.42, N['band'], N['horn']).astype(np.int16)
    groups.append(Group('horn', paint_horn, gap=1.5, line=1).rod(hb, tip, 8.6, 1.2))
    RG = np.stack([HD @ [1.0, 0, 0], hd, np.cross(HD @ [1.0, 0, 0], hd)], 1)
    groups.append(Group('ring', lambda P, *a: np.full(len(P), N['ring'], np.int16), gap=1.5, line=1).ball(hb + hd * 4.5, (11.2, 3.4, 11.2), RG))
    # forelock: a big swoop to one side, a small one to the other, lying on the brow
    lx, ly = p['lock']
    for sh, way, r in ((1, [(10, 72), (-14, 66), (-36, 52), (-50, 36), (-55, 21)], [8, 13, 13, 10, 7]),
                       (2, [(14, 70), (36, 61), (54, 47), (62, 30)], [9, 12.5, 11, 7.5])):
        k = len(way) - 1
        pts = [W(skull(az + lx * i / k, el + ly * i / k, 1.0 + 0.02 * i / k)) for i, (az, el) in enumerate(way)]
        groups.append(lock('forelock', pts, r, sh, 5, band=9))
        az, el = way[-1]
        s_ = 1 if az > 0 else -1
        groups.append(ringlet(W(skull(az + lx - s_ * 5, el + ly - 5, 1.05)), 7.6 if s_ < 0 else 6.6, sh + 1, 90 if s_ > 0 else 0))
    rec = dict(head=hc, HD=HD, view=view, chest=chest, B1=B1, hips=hips, feet=feet, tip=tip, tail=pts)
    return groups, rec


def feature(q, az, el):
    a, e = math.radians(az), math.radians(el)
    n0 = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    ea, eu = np.array([math.cos(a), 0, -math.sin(a)]), np.array([-math.sin(a) * math.sin(e), math.cos(e), -math.cos(a) * math.sin(e)])
    return (q @ ea) * RX, (q @ eu) * RY, q @ n0 > 0.15


def paint_head(P, lab, p, view):
    q = P / np.array([RX, RY, RZ])
    q = q / np.linalg.norm(q, axis=1, keepdims=True)
    c = np.where(lab == 1, N['muzzle'], N['coat']).astype(np.int16)
    x, y, front = P[:, 0], P[:, 1], P[:, 2] > 0
    a = abs(view)
    near = 34.0 * float(S.sm(25, 88, a) * (1 - S.sm(95, 140, a)))
    far = -11.0 * float(S.sm(20, 55, a) * (1 - S.sm(95, 140, a)))
    for sd in (1, -1):
        slip = near if sd * view > 0 else far
        az = sd * (26.0 + slip)
        u, v, on = feature(q, sd * (49 + slip * 0.75), -21)
        c[on & oval(u, v, 11.5, 5.4) & (lab == 0)] = N['blush']
        u, v, on = feature(q, az, -1.5)
        eye(c, u, v, on & (lab == 0), p, sd)
    for sd in (1, -1):
        c[front & ((x - sd * 7.5) ** 2 + (y + RY * 0.42) ** 2 < 2.3 ** 2)] = N['dot']
    y0, o = -RY * 0.60, p['mouth']
    if o > 0.04:
        rw, rh = 6.5 + 4.5 * o, 2 + 9 * o
        c[front & oval(x, y - (y0 - rh * 0.6), rw + 1.8, rh + 1.8)] = N['line']
        m = front & oval(x, y - (y0 - rh * 0.6), rw, rh)
        c[m] = N['mouth']
        c[m & oval(x, y - (y0 - rh * 1.2), rw * 0.7, rh * 0.55)] = N['tongue']
    else:
        c[front & stroke(x, y, curve((-8, y0), (0, y0 - 7), (8, y0)), 2.7)] = N['line']
    return c


def eye(c, x, v, on, p, sd):
    ex, ey, o = 12.0, 14.0, p['eyes']
    lx, ly = p['look']
    lash = ((-0.8, -0.62, -7, -4), (-0.3, -0.98, -4, -8), (0.3, -1.0, 1, -9))
    if p['dizzy'] is not None:
        r, a = np.hypot(x, v * 0.86), np.degrees(np.arctan2(v, x))
        c[on & (r < ex)] = N['shine']
        c[on & (((r / 4.4 - (a * sd + p['dizzy']) / 360.0) % 1.0) < 0.42) & (r < ex)] = N['eye']
        return
    if p['happy'] > 0.5 or o < 0.16:
        s = 1 if p['happy'] > 0.5 else -1
        c[on & stroke(x, v, curve((-11, -3 * s), (0, 11 * s), (11, -3 * s)), 3.2)] = N['line']
        for a, l in ((9, 5), (3.5, 5.5)):                                    # lashes at the outer end
            y0 = s * (4.0 - 7.0 * (a / 11.0) ** 2)
            c[on & stroke(x, v, [(sd * a, y0), (sd * (a + l * 0.8), y0 + (l * 0.7 if s > 0 else -l * 0.7))], 2.4)] = N['line']
        return
    for ax, ay, dx, dy in lash:
        px, py = -ax * ex * sd, -ay * ey * o
        c[on & stroke(x, v, [(px, py), (px - dx * 0.4 * sd, py - dy * 0.65), (px - dx * sd, py - dy)], 2.7)] = N['line']
    c[on & oval(x, v, ex, ey * o)] = N['eye']
    inside = on & oval(x, v, ex, ey * o)
    x, v = x - lx, v / o - ly
    c[inside & oval(x, v + ey * 0.3, ex * 0.74, ey * 0.52)] = N['iris']
    if o > 0.4:
        c[inside & ((x + ex * 0.35) ** 2 + (v - ey * 0.42) ** 2 < (ex * 0.42) ** 2)] = N['shine']
        c[inside & ((x - ex * 0.42) ** 2 + (v + ey * 0.36) ** 2 < (ex * 0.19) ** 2)] = N['shine']
        u, w = np.abs(x - ex * 0.32), np.abs(v - ey * 0.02)
        c[inside & (np.sqrt(u) + np.sqrt(w) < math.sqrt(ex * 0.27))] = N['shine']


def dress(im, frame, p, rec, variant):
    """The glint by the horn, and the two darkest ones' glow behind it: light, not solid, so laid on the finished picture."""
    x, y, z = frame.page(rec['tip'])
    px = frame.px / S.SS
    k = 4
    w, h = im.size
    if OPTIONS[VARIANTS[variant]].get('glow'):
        yy, xx = np.mgrid[0:h, 0:w]
        gx, gy = x, y + 13 * px
        d = np.hypot(xx - gx, yy - gy) / (25 * px)
        a = (np.clip(1 - d, 0, 1) ** 0.6 * 0.42 * 255).astype(np.uint8)
        g = np.zeros((h, w, 4), np.uint8)
        g[..., :3], g[..., 3] = (255, 243, 184), a
        g = Image.fromarray(g, 'RGBA')
        g.alpha_composite(im)
        im = g
    r = 6.6 * (0.75 + 0.25 * math.cos(p['twinkle'] * 2 * math.pi)) * px
    cx, cy = (x + 9 * px) * k, (y + 10 * px) * k
    big = Image.new('RGBA', (w * k, h * k), (0, 0, 0, 0))
    pts = []
    for i in range(48):
        t = i / 48 * 2 * math.pi
        c_, s_ = math.cos(t), math.sin(t)
        pts.append((cx + r * k * abs(c_) ** 2.6 * math.copysign(1, c_), cy + r * k * abs(s_) ** 2.6 * math.copysign(1, s_)))
    d = ImageDraw.Draw(big)
    d.line(pts + pts[:2], fill=(107, 74, 58, 255), width=max(2, round(2.6 * px * k)), joint='curve')
    d.polygon(pts, fill=(255, 255, 255, 255))
    im.alpha_composite(big.resize((w, h), Image.LANCZOS))
    return im


STAND = pose()
SIT = pose(yaw=0.0, at=(0, 52, -4), spine=38.0, neck=(0, 64, 20), fl=(12, 0, 34), fr=(-12, 0, 34), hl=(33, 0, 6), hr=(-33, 0, 6),
           tail=(-4.0, 48.0))
