"""The otter as a solid thing, and its turnaround: today's drawing (studio round 2, option 4) given depth.

    python design/studio/otter_model.py [out.png]     the turnaround sheet, eight directions, sitting and walking
"""
import math
import os
import sys

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from otter_solid import (Ell, Eye, Group, Head, Shot, Tube, draw, facing, norm, rgb, rx, ry, rz, shrink, smooth,
                         strokes, v3, F)

COLOURS = {
    'common': dict(fur='#A8744E', fur_dk='#8F6141', face='#F3E1C8', ol='#6B4A3A', iris=None),
    'sea': dict(fur='#6F5243', fur_dk='#5C4337', face='#EFE4D6', ol='#4A342B', iris=None),
    'snow': dict(fur='#ECE8E4', fur_dk='#D6D0CC', face='#FFFFFF', ol='#6B4A3A', iris='#6FB7E8'),
}
EYE, BLUSH, NOSE, EAR_IN = '#2B2330', '#F59C9C', '#4A3632', '#F4B3AA'
HR = (60.0, 50.0, 52.0)              # the head's half sizes


def curve(pts, n):
    """n points along a smooth curve through pts."""
    P = np.asarray(pts, F)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for u in np.linspace(0, len(P) - 1, n):
        i = min(int(u), len(P) - 2)
        t = u - i
        a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out, F)


class Body:
    """Critter space -> the world: (forward, up, to its left)."""

    def __init__(self, heading, at=(0, 0, 0)):
        self.R, self.at = ry(heading), np.asarray(at, F)

    def __call__(self, p):
        p = np.asarray(p, F)
        return self.at + np.stack([p[..., 2], p[..., 1], p[..., 0]], -1) @ self.R.T

    def way(self, p):
        return self(p) - self.at


# --- poses: everything in critter space (forward, up, left), rig units ----------------------------------
SIT = dict(
    spine=[(-6, 44, 0), (-3, 62, 0), (0, 80, 0), (2, 94, 0)], rad=[49, 51, 46, 38],
    head=(6, 142, 0), yaw=0, pitch=0, roll=0,
    fore=[((10, 82, 30), (47, 67, 13)), ((10, 82, -30), (47, 67, -13))], fore_r=(11, 9),
    hind=[((14, 30, 32), (40, 6, 27)), ((14, 30, -32), (40, 6, -27))], hind_r=(20, 10),
    tail=[(-38, 24, 0), (-60, 13, -34), (-52, 9, -84), (-34, 12, -118), (-26, 30, -130)], tail_r=[20, 15, 10, 6, 3],
    belly=(0.44, 0.62, 0.66))
WALK = dict(
    spine=[(-62, 40, 0), (-26, 46, 0), (14, 42, 0), (50, 44, 0)], rad=[33, 38, 35, 33],
    head=(62, 90, 0), yaw=None, pitch=0, roll=0,
    fore=[((40, 30, 18), (42, 6, 17)), ((40, 30, -18), (56, 6, -17))], fore_r=(12, 9),
    hind=[((-42, 30, 18), (-44, 6, 19)), ((-42, 30, -18), (-30, 6, -19))], hind_r=(14, 9),
    tail=[(-84, 38, 0), (-110, 27, 0), (-134, 24, 0), (-152, 33, 0), (-160, 48, 0)], tail_r=[24, 17, 11, 6.5, 3],
    belly=(0.5, 0.56, 0.62))


def build(pose, shot, version='common', heading=0.0, head_turn=None, eyes=1.0):
    """The groups for a pose, and what is drawn after them (whiskers)."""
    C = {k: rgb(v) if v and k != 'iris' else v for k, v in COLOURS[version].items()}
    body = Body(heading)
    left = body.way((0, 0, 1))
    groups = []

    def fur(P, N, _):
        return np.repeat(C['fur'][None], len(P), 0)

    # --- the body: a tube along its spine, cream down the front
    S = curve([body(p) for p in pose['spine']], 6)
    R = np.interp(np.linspace(0, len(pose['rad']) - 1, 6), np.arange(len(pose['rad'])), pose['rad'])
    torso = Tube(S, R)
    mid, half, wide = pose['belly']

    def paint_body(P, N, _):
        c = fur(P, N, _)
        d, s, o = torso.near(P)
        s0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
        total = s0[-1] + R[0] + R[-1]
        T = norm(np.gradient(S, axis=0))
        t = np.stack([np.interp(s, s0, T[:, j]) for j in range(3)], 1)
        c0 = np.stack([np.interp(s, s0, S[:, j]) for j in range(3)], 1)
        q = P - c0
        along = (s + R[0] + (q * t).sum(1)) / total
        r = np.interp(s, s0, R)
        belly = np.cross(left, t)
        front = (q * belly).sum(1) > 0
        side = (q @ left) / r
        c[front & (((along - mid) / half) ** 2 + (side / wide) ** 2 < 1)] = C['face']
        return c

    groups.append(Group('body', [torso], paint_body))

    # --- limbs
    def limb(hip, foot, r, name, big):
        hip, foot = body(hip), body(foot)
        far = float(shot.V[2] @ (hip - S.mean(0)))
        k = float(smooth(4, -14, far)) if abs(shot.V[2] @ left) > 0.5 else 0.0
        colour = C['fur'] * (1 - k) + C['fur_dk'] * k
        fw = body.way((1, 0, 0))
        if big:                                              # a webbed foot, flat on the ground, toes forward
            Rf = np.stack([left, v3(0, 1, 0), fw], 1)
            toe = foot + fw * 5
            shapes = [Tube([hip, foot + v3(0, 4, 0)], [r[0], r[1]]), Ell(toe, big, Rf)]
        else:
            shapes = [Tube([hip, foot], [r[0], r[1]])]

        def paint(P, N, _):
            c = np.repeat(colour[None], len(P), 0)
            if big:                                          # two lines part the toes
                q = P - toe
                a, b = q @ left, q @ fw
                line = (np.minimum(np.abs(a - 5), np.abs(a + 5)) < 1.0) & (b > big[2] * 0.35)
                c[line] = c[line] * 0.45 + C['ol'] * 0.55
            return c
        return Group(name, shapes, paint, k=8)

    sit = pose['spine'][-1][1] - pose['spine'][0][1] > 30
    for i in (0, 1):
        groups.append(limb(*pose['hind'][i], pose['hind_r'], 'hind%d' % i, (16, 8, 17) if sit else (12, 6.5, 15)))
        groups.append(limb(*pose['fore'][i], pose['fore_r'], 'fore%d' % i, None if sit else (11, 6.5, 13)))

    # --- the tail
    groups.append(Group('tail', [Tube(curve([body(p) for p in pose['tail']], 10),
                                      np.interp(np.linspace(0, 4, 10), range(5), pose['tail_r']))], fur))

    # --- the head
    hy = heading if head_turn is None else head_turn
    H = Head(body(pose['head']), hy, pose['pitch'], pose['roll'])
    w = H.out
    skull = [Ell(w((0, 0, 0)), HR, H.R), Ell(w((0, -23, 37)), (31, 20, 21), H.R)]
    head = Group('head', skull, None, k=16)
    turn = facing(H, shot)
    E = [Eye(H, head.d, s * 25.2, 4.0, 14.6, 16.4, turn, rx_=HR[0]) for s in (-1, 1)]

    def paint_head(P, N, shot):
        c = fur(P, N, shot)
        L = H.loc(P)
        x, y, z = L[:, 0], L[:, 1], L[:, 2]
        front = z > 0
        c[front & ((x / 37.2) ** 2 + ((y + 27.5) / 21.0) ** 2 < 1)] = C['face']
        for s in (-1, 1):
            b = front & (((x - s * 40) / 9.5) ** 2 + ((y + 14.5) / 5.4) ** 2 < 1)
            c[b] = c[b] * 0.45 + rgb(BLUSH) * 0.55
            ring = np.abs(np.sqrt(((x - s * 10) / 12) ** 2 + ((y + 25) / 9.5) ** 2) - 1) * 10 < 1.0
            c[front & ring] = c[front & ring] * 0.55 + C['ol'] * 0.45
            for i in range(3):
                dot = (x - s * (7 + i * 5)) ** 2 + (y + 24 + (i % 2) * 4) ** 2 < 1.96
                c[front & dot] = c[front & dot] * 0.5 + C['ol'] * 0.5
        # the smile
        m = front & (np.abs(x) < 6.6) & (np.abs(y + 41.5 - (x / 6) ** 2 * 4.5) < 1.5)
        c[m] = C['ol']
        # the eyes
        cam = P @ shot.V.T
        for e in E:
            u, v, n = e.uv(L)
            up = 1 - eyes
            inside = ((u / e.a) ** 2 + (v / e.b) ** 2 < 1) & (n > -14)
            if eyes > 0.15:
                lid = v < e.b * (1 - 2 * up)
                m = inside & lid
                c[m] = rgb(EYE)
                if C['iris']:
                    ir = m & ((u / (e.a * 0.86)) ** 2 + ((v + e.b * 0.1) / (e.b * 0.8)) ** 2 < 1) & (v < e.b * 0.25)
                    c[ir] = rgb(C['iris'])
                    c[m & ((u / (e.a * 0.5)) ** 2 + (v / (e.b * 0.55)) ** 2 < 1)] = rgb(EYE)
                o = shot.cam(H.out(e.p))
                fs = max(0.45, abs(float(shot.V[2] @ (H.R @ e.n))))
                du, dv = cam[:, 0] - o[0], cam[:, 1] - o[1]
                for hx, hy_, r in ((-0.36, 0.42, 0.42), (0.4, -0.38, 0.19)):
                    c[m & (((du - hx * e.a * fs) / (0.5 + fs * 0.5)) ** 2 + (dv - hy_ * e.b) ** 2 < (r * e.a) ** 2)] = 255.0
            else:
                m = (np.abs(u) < 12) & (np.abs(v + 6 - (u / 12) ** 2 * 7) < 1.6) & (n > -14)
                c[m] = C['ol']
        return c

    head.paint = paint_head
    for s in (-1, 1):
        ear = Ell(w((s * 47, 31, -6)), (13, 12, 7), H.R)

        def paint_ear(P, N, _, s=s):
            c = fur(P, N, _)
            L = H.loc(P)
            c[(((L[:, 0] - s * 48) / 6.8) ** 2 + ((L[:, 1] - 31) / 6.2) ** 2 < 1) & (L[:, 2] > -6)] = rgb(EAR_IN)
            return c
        groups.append(Group('ear%d' % s, [ear], paint_ear, ink=0.9))
    groups.append(head)
    np_, _ = H.skin(head.d, 0, -18.5)
    groups.append(Group('nose', [Ell(w(np_ + v3(0, 0, -1)), (9.5, 6.6, 5), H.R)], lambda P, N, _: np.repeat(rgb(NOSE)[None], len(P), 0), ink=0.5))

    lines = []
    for s in (-1, 1):
        for k in (-1, 0, 1):
            a, n = H.skin(head.d, s * 22, -25 - k * 4)
            if s * turn < -55:
                pass
            tip = a + v3(s * 19, -k * 5 + 1, 1.0)
            lines.append(([w(a + n * 1.5), w((a + tip) / 2 + n * 2), w(tip)], C['ol'], 1.8, 0.55))
    return groups, lines, C, H


def picture(pose, version='common', heading=0.0, head_turn=None, turn=0.0, box=(-150, -14, 150, 215), px=1.0, ss=3, eyes=1.0, pitch=8.0):
    shot = Shot(box, px * ss, pitch, turn)
    groups, lines, C, _ = build(pose, shot, version, heading, head_turn, eyes)
    im, z, _ = draw(groups, shot, C['ol'])
    return shrink(strokes(im, z, shot, lines), ss)


def _one(job):
    pose, kw = job
    return picture(pose, **kw)


if __name__ == '__main__':
    import time
    from PIL import Image
    from otter_solid import run
    out = sys.argv[1] if len(sys.argv) > 1 else 'otter_turn.png'
    t = time.time()
    W, H = 300, 229
    sheet = Image.new('RGBA', (W * 8, H * 2), (243, 230, 214, 255))
    for i, im in enumerate(run(_one, [(p, dict(turn=k * 45, ss=2)) for p in (SIT, WALK) for k in range(8)])):
        sheet.alpha_composite(im, (i % 8 * W, i // 8 * H))
    sheet.convert('RGB').save(out)
    print(round(time.time() - t, 1), 's')
