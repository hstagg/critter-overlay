"""The hedgehog with its coat as one shape: a trial of three ways, beside today's (31 December 2026).

    python design/studio/hedgehog_flat.py sheet OUT.png    the ways in eleven poses
    python design/studio/hedgehog_flat.py film WAY FOLDER  one of them moving, a picture a file; `today FOLDER` the same with the released game's pictures
    python design/studio/hedgehog_flat.py join FOLDER OUT.mp4 today cut side round      side by side

What makes today's quills read as one thing: one brown, one outline with points on it, a few pale strokes lying inside, and nothing else. The
drawing of 24 December was some two hundred leaves, each with a pale tip and an edge of its own, on a body with a neck in it. So here the solid
body gives only the places (face, paws, where the back is) and the coat is a cloak:
  cut     the outline of the whole back, drawn round it on the paper, with a fixed number of points on it. The points stay where they are as it
          turns; the pale strokes lie on the body and slide round with it, and that is what is seen to turn
  round   the points are on the animal and turn with it, but all in one brown with no line or tone between them
  side    as cut, and on all fours it is side on, nose out in front, as in today's drawing
Ideas from: the fins of shell-and-fin fur (Lengyel and others 2001: only the edge has hairs), "graftals" (Kowalski and others 1999), and cut-out
animation, where a turning head is one flat shape and what lies on it slides. No code of anyone's."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hedgehog_clips as H
import hedgehog_model as M
import kit as K
import kit_out as O
from kit import v3, unit, rot, ease

WAYS = ('cut', 'side')                                                  # 'round' too: both judges put it last
N = 28                                                                   # points round the whole of it; the ones underneath lie flat
lerp = lambda a, b, t: a + (b - a) * t
WANT = 74.0                                                              # how far its head is turned, side on
DOME = (47, 38, 47)                                                     # across, out of its back, along it
_JIT = np.random.RandomState(4).uniform(-1, 1, (N, 3))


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


def cloak(s, p, C, face, grow=5.0):
    """The coat's outline on the paper, from the eggs of its back and hood: (points round it, the pale strokes at its edge)."""
    ball, Q = p['ball'], p['Q']
    P = []
    a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    ring = np.stack([np.cos(a), np.sin(a)], 1)
    for f in s.groups['coat'].forms:
        A = (C @ f.R)[:2] * f.r                                            # an egg's outline is an ellipse: what its half axes throw on the paper
        w, V = np.linalg.eigh(A @ A.T)
        P.append((C @ f.c)[:2] + ring * np.sqrt(np.maximum(w, 0)) @ V.T)
    B = rot(p['yaw']) @ rot(0, 0, p['lean'])                              # and a dome over the back, or it is a big head with a thin tail end
    ang, pts = M.back(p)
    R, c = B @ rot(p['twist'] / 2, ang[2]), v3(p['x'], p['y'], p['z']) + B @ (sum(pts) / 5)
    A = (C @ R)[:2] * (np.array(DOME) * (1 - ball) * (0.96 + 0.04 * p['fat']) + 20 * ball)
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
    fc, fr = face
    out, strokes = [], []
    k = np.arange(N * 2 + 1) / (N * 2)
    base = at(u0 + k + spin)
    for i in range(N):
        a0, m, b0 = base[2 * i], base[2 * i + 1], base[2 * i + 2]
        t = unit(b0 - a0)
        n = np.array([t[1], -t[0]])                                        # anticlockwise, so out is to the right of the way we go
        low = float(ease((-n[1] - 0.45) / 0.35)) * (1 - 0.6 * float(ease((ball - 0.5) / 0.4)))
        ground = float(ease((m[1] - foot - 2) / 9))
        q = (m + n * 10 - fc) / fr                                         # none out in front of a face seen from the side
        ahead = float(ease((q[0] * front - 0.1) / 0.5) * ease((1.35 - np.hypot(*q)) / 0.3) * ease((abs(front) - 0.4) / 0.4))
        k_ = (1 - low) * ground * (1 - ahead * (1 - ball))
        long = max(step * 0.92, 11.0) * np.interp(Q, (0, 0.35, 1.0), (0.80, 1.0, 1.35)) * (1 + 0.13 * _JIT[i, 0])
        back = np.array([-front * (0.12 + 0.45 * max(0.0, n[1])) * (1 - ball), -0.22 * abs(n[0]) * (1 - ball)])                 # they lie back, away from the nose, and a little down
        g0 = grow * lerp(0.4, 1, k_)
        A, B = a0 + unit(a0 - mid) * g0, b0 + unit(b0 - mid) * g0
        tip = m + n * (g0 + long * k_) + back * long * 0.75 * k_ + t * step * 0.12 * _JIT[i, 1]
        c0, c1 = (A + (m + n * g0)) / 2 + (tip - m) * 0.27, (B + (m + n * g0)) / 2 + (tip - m) * 0.27
        for c, X, Y in ((c0, A, tip), (c1, tip, B)):
            for v in np.linspace(0, 1, 6)[:-1]:
                out.append((1 - v) ** 2 * X + 2 * v * (1 - v) * c + v * v * Y)
        if True:                                                           # a row at the roots of the points, and one behind it
            w = unit(tip - m)
            r = m + n * g0 - w * ((3.0 if i % 2 == 0 else 15.0) + 2.5 * _JIT[i, 2])
            strokes.append((r, w, k_ * float(ease((np.hypot(*((r - fc) / fr)) - 1.12) / 0.22) if ball < 0.9 else 1.0)))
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


def model(p, way):
    q, k = dict(p), 0.0
    if way == 'side' and p['ball'] < 0.5:                                    # side on, the nose goes out in front
        off = p['hyaw']
        k = float(ease((abs(math.degrees(math.asin(math.sin(math.radians(p['yaw']))))) - 18) / 66)) * float(ease((74 - p['trunk']) / 66)) * (1 - p['ball'] * 2)
        want = WANT * (1 if math.sin(math.radians(p['yaw'])) > 0 else -1)
        q['hyaw'] = lerp(off, want + (off - math.copysign(34, want)) * 0.4, k)
    if way != 'round':                                                      # its coat comes down over its legs: small feet under a dome
        low = float(ease((60 - p['trunk']) / 40)) * (1 - p['ball']) * (1 - float(ease((p['trunk'] - 87) / 8)))
        q['hem'] = max(q['hem'], 0.22 * low)
    s = M.model(q)
    C = K.camera()
    H_, Rh = s.record['head'][0], s.face.R if s.face else s.record['head'][2]
    if way != 'round':
        away = {'earl': float(ease((p['ball'] - 0.02) / 0.12)), 'earr': float(ease((p['ball'] - 0.02) / 0.12))} if p.get('unroll') is None else {}
        n = 'earl' if p['yaw'] > 0 else 'earr'
        away[n] = max(away.get(n, 0.0), float(ease(k / 0.7)))               # side on its other ear goes in behind; rolling up both do, whole
        s.behind = [n for n, a in away.items() if a > 0.35]
        for n, a in away.items():
            for f in s.groups[n].forms if n in s.groups else ():
                f.c = lerp(f.c, H_ + (f.c - H_) * 0.55 - Rh[:, 2] * 16, a)
                if p.get('unroll') is None:
                    f.r = v3(8.9, 8.9, 4.0)
        if p['ball'] < 0.3 and s.groups['head'].forms:                      # the dip in its brow is a shallow one
            small = 1 - 0.32 * p['ball']
            s.egg('head', H_ + Rh @ v3(0, 1, 0) * small, v3(15, 19.5, 24) * small * (1 - 0.35 * k), Rh, part='face')
        if k > 0.5 and s.marks:                                             # side on, half a smile: the near half
            pts, *rest = s.marks[-1]
            s.marks[-1] = ([q for q in (pts[:3] if p['yaw'] > 0 else pts[2:])], *rest)
    if k > 0 and len(s.groups['head'].forms) > 1:                           # nor is there a strip of its other cheek past the dip in its brow
        f, m = s.groups['head'].forms[1 if p['yaw'] > 0 else 0], s.record['head'][0]
        f.c, f.r = lerp(f.c, m, 0.6 * k), f.r * (1 - 0.35 * k)
    if way != 'round':                                                      # and of its hind legs there is a foot, not a thigh
        up = float(ease((p['trunk'] - 50) / 28)) * (1 - float(ease(p['ball'] / 0.3)))
        for f in s.groups['belly'].forms:                                   # sitting, its tummy is an egg, as wide as its cheeks
            f.r = f.r * np.array([1 + 0.24 * up, 1 + 0.04 * up, 1])
        for n in ('bl', 'br'):
            for f in s.groups[n].forms if n in s.groups else ():
                if f.kind == 'limb':
                    thin = 0.8 * (1 - 0.9 * float(ease((p['trunk'] - 45) / 30)) * (1 - float(ease((p[n][1] - 1) / 8))))
                    f.ra, f.rb = f.ra * thin, f.rb * thin
                else:
                    f.r = f.r * np.array([0.92, 0.95, 0.85])
    if way == 'round':
        s.spikes = [(*k[:3], k[3] * 1.12, *k[4:]) for k in s.spikes]
    else:
        s.spikes = []
    g = s.groups['coat']
    if way != 'round':
        Hd = s.groups['head'].forms
        fc = (C @ (s.record['head'][0]))[:2]
        out, rim, (mid, edge) = cloak(s, q, C, (fc, np.array([40.0, 30.0])))
        z = min((C @ f.c)[2] for f in g.forms[:5]) - 6
        s.sheet = dict(group='coat', part='coat', poly=out, z=z, strokes=rim)
        for x, y in ((out[:, 0].min(), 0), (out[:, 0].max(), 0), (0, out[:, 1].min()), (0, out[:, 1].max())):
            e = C.T @ v3(x or out[:, 0].mean(), y or out[:, 1].mean(), 0)
            s.spike('coat', e, e, 0.0, (0, 0, 1), part='fleck')             # nothing to see: it makes room on the paper
    turn = lambda v: np.arctan2(v[..., 1], v[..., 0])
    if way != 'round':
        ang, far = turn(edge - mid), np.linalg.norm(edge - mid, axis=1)
        order = np.argsort(ang)
    for at, d, w, k in strokes_on(s, q, C):
        e = (C @ at - C @ s.record['head'][0]) / np.array([40.0, 30.0, 40.0])      # none on the edge of its face, half hidden
        k *= float(ease((math.hypot(e[0], e[1]) - 1.12) / 0.2)) if p['ball'] < 0.9 else 1.0
        if way != 'round':                                                  # those at the edge are the outline's own: these keep inside it
            v = (C @ at)[:2] - mid
            k *= float(ease((0.80 - (np.linalg.norm(v) + 17) / np.interp(turn(v), ang[order], far[order], period=2 * math.pi)) / 0.14))
            if k > 0.05:
                w2 = (C @ w)[:2]
                rim.append(((C @ at)[:2], w2 / max(np.linalg.norm(w2), 1e-6), k, max(0.45, np.linalg.norm(w2))))
        elif k > 0.15:
            s.fleck('coat', at - w * 8 * k + d * 0.4, at + w * 8 * k + d * 0.4, 4.4 * k, d)
    return s


_spikes = K._spikes


def spikes(s, C, px, py, depth, gid, pid, rest, nor):
    sh = getattr(s, 'sheet', None)
    if sh:
        i = list(s.groups).index(sh['group'])
        q = lambda P: [(float((x - px[0]) * K.MASTER), float((py[0] - y) * K.MASTER)) for x, y in P]
        im = Image.new('L', (len(px), len(py)))
        ImageDraw.Draw(im).polygon(q(sh['poly']), fill=1)
        m = np.asarray(im, bool) & (depth < sh['z'])
        m &= ~np.isin(gid, [list(s.groups).index(n) for n in ('earl', 'earr') if n in s.groups and n not in s.behind])      # an ear is never under the spikes
        depth[m], gid[m], pid[m], nor[m], rest[m] = sh['z'], i, s.parts.index(sh['part']), (0, 0, 1), 0
    _spikes(s, C, px, py, depth, gid, pid, rest, nor)
    if sh:
        for r, w, k, *short in sh['strokes']:
            if k < 0.12:
                continue
            im = Image.new('L', (len(px), len(py)))
            n, a = np.array([-w[1], w[0]]), np.linspace(0, 2 * math.pi, 24, endpoint=False)
            ImageDraw.Draw(im).polygon(q([r + w * 6.6 * k * (short[0] if short else 1.0) * math.cos(x) + n * 1.9 * k ** 0.5 * math.sin(x) for x in a]), fill=1)
            m = np.asarray(im, bool) & (gid == i)
            pid[m] = s.parts.index('fleck')


K._spikes = spikes


def look(coat=M.COAT, fleck=M.FLECK, skin=M.CREAM, foot=M.FOOT, **k):
    flat = {f't{i}': coat for i in range(5)}
    def finish(col, q, parts, n):                                         # the coat is one brown: no light on it, no shadow
        m = np.isin(parts, ('coat', 'quill', 'quill2', *flat))
        col[m] = K.rgb(coat)
        col[parts == 'fleck'] = K.rgb(fleck)
        return col
    return K.Look(coat, dict(quill=coat, quill2=coat, **flat, fleck=fleck, belly=skin, face=skin, ear=skin, arm=skin, foot=foot, sole=skin, nose='#3B2A2C', glint='#FFFFFF'),
                  [(M.PINK, ('ear',), M.ear_in), (foot, ('arm',), M.dark)], shade=0.35, finish=finish, **k)


LOOK = look()
TODAY = os.environ.get('HOG_TODAY', '')                                    # the recordings of the released game, f0.png and on, in a folder a move
BG = (42, 32, 70)


def picture(p, way, zoom=3):
    g = K.solve(M.model(p) if way == 'now' else model(p, way))
    return K.colour(g, M.LOOKS['common'] if way == 'now' else LOOK, zoom), g.x0, g.y1


def today(move, i, zoom=3):
    im = Image.open(f'{TODAY}/{move}/f{i}.png').convert('RGBA')
    im = im.resize((240 * zoom, round(im.height * 240 * zoom / im.width)), Image.LANCZOS)
    return im.crop(im.getbbox())


def sheet(to):
    T = H.CLIPS['turn'].pose
    poses = [('sit', M.SIT), ('stand', M.STAND), ('walk', H.walk(0.2)), ('turn .28', T(0.28)), ('turn .42', T(0.42)), ('nap', H.NAP), ('doze', H.DOZE), ('ball', M.BALL), ('out .5', H.unfurl(0.5)), ('out .7', H.unfurl(0.7)), ('sit-down', H.CLIPS['sit-down'].pose(0.35))]
    W, Hh, z = 230, 210, 3
    S = Image.new('RGB', (W * len(poses), Hh * (len(WAYS) + 1)), BG)
    d = ImageDraw.Draw(S)
    if TODAY:
        for c, (m, i) in {0: ('sit', 3), 1: ('walk', 4), 2: ('walk', 9), 5: ('nap', 23), 6: ('ball_up', 2), 7: ('ball_up', 14), 8: ('ball_up', 4)}.items():
            im = today(m, i)
            S.paste(im, (round(c * W + W / 2 - im.width / 2), Hh - 18 - im.height), im)
    for r, way in enumerate(('today', *WAYS) if TODAY else ('now', *WAYS)):
        for c, (nm, p) in enumerate(poses):
            if way == 'today':
                continue
            im, x0, y1 = picture(p, way, z)
            u = K.PX * z
            S.paste(im, (round(c * W + W / 2 + x0 * u), round(r * Hh + Hh - 18 - y1 * u)), im)
            d.text((c * W + 4, r * Hh + 3), f'{way}: {nm}', fill=(230, 220, 250))
    S.save(to)


PLAN = ['sit-rest', 'stand-up', 'walk-start', 'walk', 'walk', 'walk', 'walk-stop', 'turn', 'walk-start', 'walk', 'walk', 'walk', 'walk-stop', 'sit-down', 'ball_up-in', 'ball_up', 'ball_up-out', 'sit-rest']
HOLD = {'sit-rest': 1.0, 'ball_up': 1.6}


def film(way, to):
    """Every picture of the plan, 30 a second, three times real size, into to/<way>/NNNN.png: each pose drawn once."""
    os.makedirs(f'{to}/{way}', exist_ok=True)
    W, Hh, u, n, x, face, seen = 720, 250, K.PX * 3, 0, 210.0, 1, {}
    for c in PLAN:
        k = H.CLIPS[c]
        T = HOLD.get(c, k.T)
        for i in range(round(T * 30)):
            t = i / 30
            if (c, i) not in seen:
                seen[c, i] = picture(k.pose(t), way)
            im, x0, y1 = seen[c, i]
            dx = (k.path(t)[0] if k.path else 0.0) * u
            F = Image.new('RGB', (W, Hh), BG)
            im = im if face > 0 else im.transpose(Image.FLIP_LEFT_RIGHT)
            F.paste(im, (round(x + face * dx + (x0 * u if face > 0 else -x0 * u - im.width)), round(Hh - 24 - y1 * u)), im)
            F.save(f'{to}/{way}/{n:04d}.png')
            n += 1
        x += face * (k.path(T)[0] if k.path else 0.0) * u
        face = -face if c == 'turn' else face
    print(way, n, {c: sum(k[0] == c for k in seen) for c in PLAN})



NAMES = dict(today='TODAY (recorded in the game)', cut='A: new, looking at you as it walks', side='B: new, side on as it walks', round='C  one brown, spikes in the round', now='the one he turned down')


def film_today(to):
    """The released game in the same plan: its own pictures, in the order the game shows them (it changes from one to the next at a stroke)."""
    os.makedirs(f'{to}/today', exist_ok=True)
    W, Hh, u, n, x, face = 720, 250, K.PX * 3, 0, 210.0, 1
    sit, walk, ball = [today('sit', i) for i in range(8)], [today('walk', i) for i in range(16)], [today('ball_up', i) for i in range(12, 20)]
    for c in PLAN:
        k = H.CLIPS[c]
        T = HOLD.get(c, k.T)
        for i in range(round(T * 30)):
            t = i / 30
            if c == 'turn' and i == 12:
                face = -face
            up = c == 'sit-rest' or c == 'stand-up' and t < 0.25 or c == 'sit-down' and t > 0.35 or c == 'ball_up-in' and t < 1.1 or c == 'ball_up-out' and t > 0.8
            im = sit[n // 4 % 8] if up else ball[n // 6 % 8] if c.startswith('ball_up') else walk[n // 2 % 16 if c.startswith('walk') else 4]
            im = im if up and face > 0 or not up and (face < 0) == c.startswith('ball_up') else im.transpose(Image.FLIP_LEFT_RIGHT)
            F = Image.new('RGB', (W, Hh), BG)
            F.paste(im, (round(x + face * (k.path(t)[0] if k.path else 0.0) * u - im.width / 2), Hh - 22 - im.height), im)
            F.save(f'{to}/today/{n:04d}.png')
            n += 1
        x += face * (k.path(T)[0] if k.path else 0.0) * u
    print('today', n)


def join(to, ways, out, across=1):
    """The ways beside each other, named, each also at real size in its corner."""
    import subprocess
    n = min(len(os.listdir(f'{to}/{w}')) for w in ways)
    W, Hh, top = 720, 250, 34
    down = (len(ways) + across - 1) // across
    size = (W * across, (Hh + top) * down)
    font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 21)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{size[0]}x{size[1]}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(n):
        S = Image.new('RGB', size, BG)
        d = ImageDraw.Draw(S)
        for j, w in enumerate(ways):
            x, y = j % across * W, j // across * (Hh + top)
            im = Image.open(f'{to}/{w}/{i:04d}.png')
            S.paste(im, (x, y + top))
            S.paste(im.resize((W // 3, Hh // 3), Image.LANCZOS), (x + W - W // 3 - 6, y + 4))
            d.text((x + 12, y + 6), NAMES[w], font=font, fill=(235, 225, 255))
            d.rectangle((x, y, x + W - 1, y + Hh + top - 1), outline=(70, 56, 108))
        ff.stdin.write(S.tobytes())
    ff.stdin.close()
    ff.wait()


if __name__ == '__main__':
    if sys.argv[1] == 'today':
        film_today(sys.argv[2])
    elif sys.argv[1] == 'join':                                             # join FOLDER OUT.mp4 WAY ...
        join(sys.argv[2], sys.argv[4:], sys.argv[3])
    with O.gate() if sys.argv[1] in ('film', 'sheet') else open(os.devnull):
        if sys.argv[1] == 'film':
            film(sys.argv[2], sys.argv[3])
        if sys.argv[1] == 'sheet':
            sheet(sys.argv[2])
