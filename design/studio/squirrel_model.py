"""The squirrel as a solid thing, and its turnaround: today's drawing (studio round 2, option 2) given depth.

    python design/studio/squirrel_model.py [out.png]     the turnaround sheet, eight directions, sitting and walking
"""
import math
import os
import sys

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from otter_solid import (Body, curve, Ell, Eye, Group, Head, Shot, Tube, draw, facing, norm, rgb, ry, shrink, smooth,
                         strokes, v3, F)

COLOURS = {
    'common': dict(fur='#E0823F', fur_dk='#C66E33', cream='#FFF0DD', lt='#EB9A60', tuft='#D8743A', nose='#E7837F', ol='#6B4A3A', iris=None),
    'cinnamon': dict(fur='#E9A06A', fur_dk='#D38B58', cream='#FFF0DD', lt='#F1BA8B', tuft='#E39560', nose='#E7837F', ol='#6B4A3A', iris=None),
    'snowy': dict(fur='#F4F0EC', fur_dk='#DCD6D2', cream='#FFF0DD', lt='#FBF9F7', tuft='#E8E2DE', nose='#E7837F', ol='#6B4A3A', iris='#7A9FD6'),
}
EYE, BLUSH, EAR_IN = '#2B2330', '#F59C9C', '#F4B3AA'


def plume(root, swing, pts, r):
    """The tail as a flat S of (back, up), stood in an upright plane swung round from straight behind."""
    a = math.radians(swing)
    return [(root[0] - b * math.cos(a), root[1] + h, root[2] - b * math.sin(a)) for b, h in pts], r


CURL = [(0, 0), (30, 16), (58, 58), (62, 112), (40, 156), (6, 166), (-14, 146)]
CURL_R = [17, 27, 37, 40, 35, 28, 20]

SIT = dict(
    spine=[(-4, 33, 0), (0, 46, 0), (3, 62, 0)], rad=[35, 36, 27],
    head=(6, 130, 0), pitch=0, roll=0,
    fore=[((12, 60, 22), (35, 48, 13)), ((12, 60, -22), (35, 48, -13))], fore_r=(8, 8),
    hind=[((2, 24, 26), (26, 6, 24)), ((2, 24, -26), (26, 6, -24))], hind_r=(17, 8), splay=38,
    tail=plume((-26, 22, 0), 62, CURL, CURL_R), belly=(0.44, 0.52, 0.72))
WALK = dict(
    spine=[(-22, 42, 0), (2, 47, 0), (28, 47, 0)], rad=[30, 30, 25],
    head=(66, 98, 0), pitch=0, roll=0,
    fore=[((30, 36, 13), (34, 5, 12)), ((30, 36, -13), (46, 5, -12))], fore_r=(9, 7),
    hind=[((-20, 32, 17), (-16, 5, 19)), ((-20, 32, -17), (-6, 5, -19))], hind_r=(21, 9), splay=0,
    tail=plume((-46, 40, 0), 0, CURL, CURL_R), belly=(0.5, 0.52, 0.72))


def build(pose, shot, version='common', heading=0.0, head_turn=None, eyes=1.0):
    C = {k: rgb(v) if v and k != 'iris' else v for k, v in COLOURS[version].items()}
    body = Body(heading)
    left, fw = body.way((0, 0, 1)), body.way((1, 0, 0))
    groups = []

    def fur(P, N, _):
        return np.repeat(C['fur'][None], len(P), 0)

    # --- the body
    S = curve([body(p) for p in pose['spine']], 6)
    R = np.interp(np.linspace(0, len(pose['rad']) - 1, 6), np.arange(len(pose['rad'])), pose['rad'])
    s0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    T = norm(np.gradient(S, axis=0))
    torso = Tube(S, R)
    mid, half, wide = pose['belly']

    def paint_body(P, N, _):
        c = fur(P, N, _)
        d, s, o = torso.near(P)
        t = norm(np.stack([np.interp(s, s0, T[:, j]) for j in range(3)], 1))
        c0 = np.stack([np.interp(s, s0, S[:, j]) for j in range(3)], 1)
        q = P - c0
        along = (s + R[0] + (q * t).sum(1)) / (s0[-1] + R[0] + R[-1])
        belly = np.cross(left, t)
        side = (q @ left) / np.interp(s, s0, R)
        c[((q * belly).sum(1) > 0) & (((along - mid) / half) ** 2 + (side / wide) ** 2 < 1)] = C['cream']
        return c

    groups.append(Group('body', [torso], paint_body))

    # --- limbs: slim arms, a big haunch on a long flat foot
    for i in (0, 1):
        for kind in ('hind', 'fore'):
            hip, foot = (body(p) for p in pose[kind][i])
            r = pose[kind + '_r']
            far = float(shot.V[2] @ (hip - S.mean(0)))
            k = float(smooth(4, -14, far)) if abs(shot.V[2] @ left) > 0.5 else 0.0
            colour = C['fur'] * (1 - k) + C['fur_dk'] * k
            sg = 1 if pose[kind][i][0][2] > 0 else -1
            shapes = [Tube([hip, foot + v3(0, 3, 0)], r)]
            toe, Rf, big = None, None, None
            if kind == 'hind' or pose['splay'] == 0:
                a = heading - sg * (pose['splay'] if kind == 'hind' else 0)
                f2, l2 = Body(a).way((1, 0, 0)), Body(a).way((0, 0, 1))
                Rf = np.stack([l2, v3(0, 1, 0), f2], 1)
                big = (10.5, 7, 23) if kind == 'hind' else (7.5, 5.5, 11)
                toe = foot + f2 * (13 if kind == 'hind' else 4)
                shapes.append(Ell(toe, big, Rf))

            def paint(P, N, _, colour=colour, toe=toe, Rf=Rf, big=big, kind=kind):
                c = np.repeat(colour[None], len(P), 0)
                if kind == 'hind' and pose['splay']:         # sitting, the pale sole shows round the toe
                    q = (P - toe) @ Rf
                    c[((q[:, 0] / 6.8) ** 2 + ((q[:, 1] + 0.5) / 4.4) ** 2 < 1) & (q[:, 2] > 5)] = C['cream']
                return c
            groups.append(Group(kind + str(i), shapes, paint, k=8))

    # --- the tail: a scalloped tube, its pale heart always towards us
    TP, TR = pose['tail']
    TP = curve([body(p) for p in TP], 15)
    TR = np.interp(np.linspace(0, len(TR) - 1, 15), np.arange(len(TR)), TR)
    plush = Tube(TP, TR, fluff=2.6, period=13.0)
    ts = plush.s

    def paint_tail(P, N, shot):
        c = fur(P, N, shot)
        d, s, o = plush.near(P)
        c0 = np.stack([np.interp(s, ts, TP[:, j]) for j in range(3)], 1)
        q = (P - c0) @ shot.V.T
        off = np.hypot(q[:, 0], q[:, 1])
        r = np.interp(s, ts, TR)
        c[(off < r * 0.30) & (s > ts[-1] * 0.08) & (s < ts[-1] - 1)] = C['lt']
        return c
    groups.append(Group('tail', [plush], paint_tail))

    # --- the head: a wide low dome on stuffed cheeks, a small snout
    H = Head(body(pose['head']), heading if head_turn is None else head_turn, pose['pitch'], pose['roll'])
    w = H.out
    skull = [Ell(w((0, 4, -4)), (66, 54, 50), H.R), Ell(w((38, -17, 4)), (39, 36, 38), H.R), Ell(w((-38, -17, 4)), (39, 36, 38), H.R),
             Ell(w((0, -25, 40)), (25, 18, 27), H.R)]
    head = Group('head', skull, None, k=26)
    turn = facing(H, shot)
    E = [Eye(H, head.d, s * 28, 1.0, 14.3, 15.8, turn, slide=(28.0, 30.0, 11.0), rx_=70.0) for s in (-1, 1)]

    def paint_head(P, N, shot):
        c = fur(P, N, shot)
        L = H.loc(P)
        x, y, z = L[:, 0], L[:, 1], L[:, 2]
        front = z > 0
        c[front & ((x / 35) ** 2 + ((y + 25.2) / 25.2) ** 2 < 1)] = C['cream']
        for s in (-1, 1):
            b = front & (((x - s * 47) / 12.5) ** 2 + ((y + 19.5) / 6.6) ** 2 < 1)
            c[b] = c[b] * 0.45 + rgb(BLUSH) * 0.55
        ax = np.abs(x)                                       # a little w of a mouth
        c[front & (ax < 8.6) & (np.abs(y + 33.2 - ((ax - 4) / 4) ** 2 * 4.4) < 1.45)] = C['ol']
        cam = P @ shot.V.T
        for e in E:
            u, v, n = e.uv(L)
            inside = ((u / e.a) ** 2 + (v / e.b) ** 2 < 1) & (n > -14)
            if eyes > 0.15:
                m = inside & (v < e.b * (2 * eyes - 1))
                c[m] = rgb(EYE)
                if C['iris']:
                    c[m & ((u / (e.a * 0.86)) ** 2 + ((v + e.b * 0.1) / (e.b * 0.8)) ** 2 < 1) & (v < e.b * 0.25)] = rgb(C['iris'])
                    c[m & ((u / (e.a * 0.5)) ** 2 + (v / (e.b * 0.55)) ** 2 < 1)] = rgb(EYE)
                o = shot.cam(H.out(e.p))
                fs = max(0.45, abs(float(shot.V[2] @ (H.R @ e.n))))
                du, dv = cam[:, 0] - o[0], cam[:, 1] - o[1]
                for hx, hy, r in ((-0.36, 0.42, 0.42), (0.4, -0.38, 0.19)):
                    c[m & (((du - hx * e.a * fs) / (0.5 + fs * 0.5)) ** 2 + (dv - hy * e.b) ** 2 < (r * e.a) ** 2)] = 255.0
            else:
                c[(np.abs(u) < 12) & (np.abs(v + 6 - (u / 12) ** 2 * 7) < 1.6) & (n > -14)] = C['ol']
        return c

    head.paint = paint_head
    for s in (-1, 1):
        base, tip = v3(s * 37, 40, -6), v3(s * 42, 73, -9)
        up = norm(tip - base)
        Re = H.R @ np.stack([norm(np.cross(up, v3(0, 0, 1))), up, v3(0, 0, 1)], 1)
        cup = Ell(w(base + up * 6), (14.5, 29, 9), Re)

        def paint_ear(P, N, _, base=base, up=up, Re=Re):
            c = fur(P, N, _)
            q = (P - w(base + up * 4)) @ Re
            c[((q[:, 0] / 7.2) ** 2 + (q[:, 1] / 20) ** 2 < 1) & (q[:, 2] > 0)] = rgb(EAR_IN)
            return c
        groups.append(Group('ear%d' % s, [cup], paint_ear))
        tb = tip - up * 6
        wisps = [Tube([w(tb), w(tb + up * 15 + v3(o * 3.6, abs(o) * -3, o * 1.5))], [5.2, 1.2]) for o in (-1, 1)]
        groups.append(Group('tuft%d' % s, wisps, lambda P, N, _: np.repeat(C['tuft'][None], len(P), 0), k=3, ink=0.75))
    groups.append(head)
    np_, _ = H.skin(head.d, 0, -17.5)
    groups.append(Group('nose', [Ell(w(np_ + v3(0, 0, -1)), (6.2, 4.6, 4.5), H.R)], lambda P, N, _: np.repeat(C['nose'][None], len(P), 0), ink=0.5))
    return groups, [], C, H


def picture(pose, version='common', heading=0.0, head_turn=None, turn=0.0, box=(-160, -14, 160, 235), px=1.0, ss=3, eyes=1.0, pitch=8.0):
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
    out = sys.argv[1] if len(sys.argv) > 1 else 'squirrel_turn.png'
    t = time.time()
    W, H = 320, 249
    sheet = Image.new('RGBA', (W * 8, H * 2), (243, 230, 214, 255))
    for i, im in enumerate(run(_one, [(p, dict(turn=k * 45, ss=2)) for p in (SIT, WALK) for k in range(8)], 1)):
        sheet.alpha_composite(im, (i % 8 * W, i // 8 * H))
    sheet.convert('RGB').save(out)
    print(round(time.time() - t, 1), 's')
