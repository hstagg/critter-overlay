"""Everything the panda does, as clips. The numbers come from out/panda37/study.md; its lengths are in sitting heights,
these are in the rig's units (208 a height).

    python panda_clips.py strip CLIP OUT.png [every]      a strip on the dark board
"""
import math
import sys

import numpy as np

import panda_model as M
import panda_time as Q

STAND = dict(M.STAND, head=M.WALKHEAD)
SIT = M.SIT
NAP = dict(STAND, at=(0, 46, -27), sag=0.0, wide=1.10, neck=(0, 33, 48), head=(52, 3, 0), eyes=0.0,
           fl=(24, 0, 72), fr=(-20, 0, 70), flp=(0, -10), frp=(0, -10),
           hl=(36, 4, -70), hr=(-36, 4, -70), hlp=(-68, 18), hrp=(-68, 18))
cos, sin, pi = math.cos, math.sin, math.pi

# --- the walk ---------------------------------------------------------------------------------------------------
STRIDE, DUTY, WALK_T = 60.0, 0.68, 1.2


def foot(f, land, x, z, lift, inward, turn):
    """A foot at phase f of the walk: down for DUTY of it, dead still on ground that slides back; then lifted, swung in
    and forward, and set down flat."""
    u = (f - land) % 1.0
    half = STRIDE * DUTY / 2
    if u < DUTY:
        roll = 16 * float(np.clip((u - DUTY * 0.80) / (DUTY * 0.20), 0, 1)) ** 2       # the heel comes up before it leaves
        return (x, 0.0, z + half - STRIDE * u), (-roll, turn)
    s = (u - DUTY) / (1 - DUTY)
    e = s * s * (3 - 2 * s)
    y = lift * sin(pi * s ** 0.8) ** 1.1
    return (x - math.copysign(inward, x) * sin(pi * s), y, z - half + 2 * half * e), (-16 * (1 - s) ** 1.5 + 14 * sin(pi * s) * s, turn)


def walk(t, yaw=90.0, tip=5.0, k=1.0):
    f = t / WALK_T % 1.0
    p = dict(STAND, yaw=yaw)
    c = lambda n, ph: cos(2 * pi * n * (f - ph))
    R = tip * c(1, 0.43) * k
    p['hl'], p['hlp'] = foot(f, 0.00, 25, -33, 8.5, 3, 4)
    p['fl'], p['flp'] = foot(f, 0.18, 23, 30, 12, 6, -18)
    p['hr'], p['hrp'] = foot(f, 0.50, -25, -33, 8.5, 3, 4)
    p['fr'], p['frp'] = foot(f, 0.68, -23, 30, 12, 6, -18)
    p['roll'] = -R
    p['at'] = (R * 1.05, 61.5 + 2.4 * c(2, 0.43), -29.0)
    p['bend'] = 5.0 * c(1, 0.18)
    p['spine'] = (1.0 - 1.5 * c(2, 0.36), 1.0 + 1.8 * c(2, 0.60))
    p['sag'] = 2.0 + 2.0 * c(2, 0.05)
    lag = tip * c(1, 0.53) * k
    dip = c(2, 0.28)
    p['neck'] = (lag * 0.35, 49.5 - 2.4 * dip, 34.5 + 1.2 * dip)
    p['head'] = (52 + 3.5 * c(1, 0.24), 2 + 2.6 * dip, -0.75 * lag)
    p['ears'] = (4 * c(2, 0.40), 4 * c(2, 0.44))
    p['look'] = (-2.0, 0.0)
    return p


W0 = walk(0.0)
MIRROR = {'fl': 'fr', 'fr': 'fl', 'hl': 'hr', 'hr': 'hl', 'flp': 'frp', 'frp': 'flp', 'hlp': 'hrp', 'hrp': 'hlp'}


def mirror(p):
    """The same pose the other way round (it is drawn facing right by turning, never by flipping the picture)."""
    q = dict(p, yaw=-p['yaw'], bend=-p['bend'], roll=-p['roll'], twist=-p['twist'])
    for a, b in MIRROR.items():
        v = p[b]
        q[a] = v if a.endswith('p') else (-v[0], v[1], v[2])
    q['at'], q['neck'] = (-p['at'][0],) + tuple(p['at'][1:]), (-p['neck'][0],) + tuple(p['neck'][1:])
    q['head'] = (-p['head'][0], p['head'][1], -p['head'][2])
    q['ears'], q['look'] = tuple(p['ears'][::-1]), (-p['look'][0], p['look'][1])
    return q


# --- down onto its bottom, and up again ------------------------------------------------------------------------------
S_ = lambda *names: {n: SIT[n] for n in names}
SITTING = S_('at', 'spine', 'neck', 'head', 'fl', 'fr', 'flp', 'frp', 'elbow', 'hl', 'hr', 'hlp', 'hrp', 'knee', 'wide', 'stretch', 'yaw', 'roll', 'bend', 'sag', 'look')

stop_sit = Q.keyed(W0, [
    (0.25, dict(at=(0, 60, -25), spine=(-3, -4), neck=(0, 45, 40), head=(50, 9, 0), hr=(-25, 0, -30), roll=0.0, bend=0.0)),
    (0.30, dict(fr=(-24, 0, 38), frp=(0, -16), fl=(24, 0, 34), flp=(0, -16))),
    (0.45, dict(at=(0, 60, -30), spine=(2, 0), neck=(0, 50, 35), head=(50, 2, 0), ears=(8, 8), hl=(26, 0, -24), hlp=(0, 6), hr=(-26, 0, -20), look=(0, 0))),
    (0.72, dict(yaw=62.0, at=(0, 54, -40), spine=(30, 24), neck=(0, 49, 28), head=(38, 0, 0), wide=1.12)),
    (0.90, dict(yaw=36.0, at=(0, 41, -36), spine=(52, 46), neck=(0, 41, 28), head=(24, 6, 0), wide=1.50, stretch=0.88, ears=(-12, -12), eyes=0.1,
                hl=(38, 6, 14), hr=(-38, 6, 14), hlp=(30, 8), hrp=(30, 8), knee=(1.0, 0.6, 0.4))),
    (0.92, dict(fl=(26, 0, 32), fr=(-26, 0, 34), flp=(0, -16), frp=(0, -16), elbow=(0.5, -0.4, -1.0))),
    (1.05, dict(yaw=17.0, at=(0, 48.5, -24), spine=(66, 70), neck=(0, 45, 20), head=(10, 8, 0), wide=1.38, stretch=0.93, hl=(45, 14, 38), hr=(-45, 14, 38), hlp=(80, 10), hrp=(80, 10), eyes=0.5)),
    (1.14, dict(fl=(38, 22, 46), fr=(-38, 26, 46), flp=(-30, -12), frp=(-30, -12), elbow=(0.7, -0.2, 0.1))),
    (1.25, dict(yaw=2.0, at=(0, 45.5, -16), spine=(72, 91), neck=(0, 43, 13), head=(0, -4, 0), wide=1.44, stretch=0.9, hl=(45, 15, 44), hr=(-45, 15, 44), hlp=(86, 10), hrp=(86, 10), eyes=1.0, ears=(5, 5))),
    (1.32, dict(fl=(38, 40, 42), fr=(-38, 40, 42), flp=(-70, -12), frp=(-70, -12))),
    (1.50, dict(SITTING, ears=(0, 0), eyes=1.0)),
])

get_up = Q.keyed(SIT, [
    (0.20, dict(at=(0, 45.5, -18), spine=(71, 92), neck=(0, 44, 12), head=(26, -5, 0), fl=(38, 44, 42), fr=(-38, 44, 42), hl=(45, 16, 42), hr=(-45, 16, 42), ears=(7, 7), eyes=1.0)),
    (0.48, dict(yaw=38.0, at=(0, 45, -22), spine=(42, 30), neck=(0, 42, 30), head=(36, 8, 0), eyes=0.75, wide=1.34, stretch=0.96, hl=(38, 6, 16), hr=(-38, 6, 16), hlp=(28, 8), hrp=(28, 8), fl=(30, 20, 46), flp=(-10, -14))),
    (0.52, dict(fr=(-25, 0, 40), frp=(0, -16), elbow=(0.5, -0.4, -1.0))),
    (0.64, dict(yaw=56.0, at=(0, 46, -30), spine=(16, 6), neck=(0, 41, 37), head=(42, 12, 0), fl=(25, 0, 36), flp=(0, -16), wide=1.22, eyes=0.1, ears=(-10, -10))),
    (0.82, dict(hl=(27, 0, -18), hlp=(0, 4), knee=M.BASE['knee'], eyes=1.0)),
    (0.92, dict(hr=(-27, 0, -24), hrp=(0, 4))),
    (0.95, dict(yaw=76.0, at=(0, 62, -30), spine=(-13, -9), neck=(0, 44, 36), head=(44, 8, 0), wide=1.03, stretch=1.0, ears=(6, 6))),
    (1.18, dict(yaw=90.0, at=(0, 65, -29), spine=(-2, 2), neck=(0, 52, 33), head=(50, 0, 0), wide=1.0)),
    (1.40, {k: v for k, v in W0.items() if k not in ('body', 'dizzy')}),
])

# --- turning round: through facing us, six short steps, eyes and head first -------------------------------------------------
W1 = mirror(W0)


def turn_pose():
    # feet are places on the floor: they stay put in the world while the body turns over them
    base = {k: v for k, v in W0.items() if k not in ('body', 'dizzy')}
    T = 1.5
    body = Q.keyed(W0, [
        (0.20, dict(yaw=89.0, at=(0, 60, -29), spine=(3, 1), roll=0.0, bend=0.0, neck=(3, 48, 34), head=(66, 6, 0), look=(4, 0), sag=2.0)),
        (0.45, dict(yaw=70.0, at=(3.5, 61, -28), roll=-4.0, bend=11.0, neck=(6, 49, 32), head=(56, 4, 3), eyes=1.0)),
        (0.62, dict(eyes=0.05)),
        (0.70, dict(yaw=36.0, at=(-2.5, 62, -26), roll=3.0, bend=16.0, neck=(5, 50, 31), head=(26, 3, -2))),
        (0.80, dict(eyes=1.0)),
        (0.95, dict(yaw=-10.0, at=(3.0, 61, -26), roll=-4.0, bend=13.0, neck=(1, 50, 31), head=(-6, 2, 2))),
        (1.20, dict(yaw=-56.0, at=(-3.0, 62, -28), roll=3.0, bend=8.0, neck=(-4, 50, 33), head=(-36, 1, 0), look=(2, 0))),
        (1.50, {k: v for k, v in W1.items() if k in base}),
    ])
    steps = {'fl': (0.24, 0.44, 0.76, 0.98), 'fr': (0.48, 0.70, 1.02, 1.24), 'hr': (0.34, 0.60, 0.96, 1.20), 'hl': (0.60, 0.86, 1.22, 1.44)}

    def pose(t):
        p = body(t)
        for n, (a, b, c, d) in steps.items():
            H = lambda y: M.heading(y)
            home = np.array(W0[n if t < 0.75 else n], float)
            place = lambda q, tt: H(q['yaw']) @ np.asarray(home if tt < T else W1[n], float)
            w0 = M.heading(W0['yaw']) @ np.asarray(W0[n], float)
            mid = body((b + c) / 2)
            wm = M.heading(mid['yaw'] + (0.4 if n[0] == 'f' else -0.4) * mid['bend']) @ np.array([24.0 * (1 if n[1] == 'l' else -1), 0, 30 if n[0] == 'f' else -31])
            w1 = M.heading(W1['yaw']) @ np.asarray(W1[n], float)
            if t <= a:
                w, y = w0, W0[n][1] * (1 - t / a)
            elif t < b:
                s = (t - a) / (b - a)
                w, y = w0 + (wm - w0) * s * s * (3 - 2 * s), 11 * sin(pi * s)
            elif t <= c:
                w, y = wm, 0.0
            elif t < d:
                s = (t - c) / (d - c)
                w, y = wm + (w1 - wm) * s * s * (3 - 2 * s), 11 * sin(pi * s)
            else:
                w, y = w1, W1[n][1] * (t - d) / max(1e-6, T - d)
            q = M.heading(p['yaw']).T @ w
            p[n] = (float(q[0]), float(max(y, 0)), float(q[2]))
            p[n + 'p'] = (0.0, -14.0 if n[0] == 'f' else 4.0)
            for e, v in ((0.0, W0[n + 'p']), (T, W1[n + 'p'])):
                g = max(0.0, 1 - abs(t - e) / 0.15)
                p[n + 'p'] = tuple(x + (z - x) * g for x, z in zip(p[n + 'p'], v))
        return p
    return pose


# --- the nap ----------------------------------------------------------------------------------------------------------
NAPS = {k: v for k, v in NAP.items() if k not in ('body', 'dizzy')}
nap_in = Q.keyed(SIT, [
    (0.42, dict(at=(0, 44.5, -13), spine=(63, 72), neck=(0, 40, 22), head=(0, 17, 3), eyes=0.35, ears=(-6, -6))),
    (0.58, dict(spine=(68, 86), neck=(0, 45, 16), head=(0, -5, 0), eyes=0.95, ears=(8, 8), at=(0, 46, -14))),
    (0.84, dict(fr=(-26, 0, 42), frp=(0, -14), elbow=(0.5, -0.4, -1.0))),
    (0.94, dict(fl=(26, 0, 42), flp=(0, -14))),
    (1.00, dict(yaw=46.0, at=(0, 45, -22), spine=(34, 20), neck=(0, 40, 34), head=(24, 8, 0), eyes=0.45, ears=(-4, -4), wide=1.36, hl=(42, 8, 20), hr=(-42, 8, 20), hlp=(40, 14), hrp=(40, 14))),
    (1.18, dict(fr=(-24, 0, 62))),
    (1.32, dict(fl=(25, 0, 66), yaw=80.0, at=(0, 53, -30), spine=(2, -2), neck=(0, 42, 42), head=(46, 8, 0), wide=1.16, stretch=1.0, hl=(34, 2, -30), hr=(-34, 2, -26), hlp=(-20, 12), hrp=(-20, 12), eyes=0.3)),
    (1.58, dict(yaw=90.0, at=(0, 43, -27), spine=(-1, 0), neck=(0, 40, 46), head=(52, 0, 0), wide=1.18, eyes=0.05, hl=NAP['hl'], hr=NAP['hr'], hlp=NAP['hlp'], hrp=NAP['hrp'], fr=NAP['fr'])),
    (1.74, dict(at=(0, 46.5, -27), neck=(0, 31, 48), head=(52, 5, 0), squash=0.965, wide=1.09)),
    (1.90, dict(NAPS, squash=1.0)),
])


def nap(t):
    u = t / 4.6
    b = 0.5 - 0.5 * cos(2 * pi * (u / 0.46 * 0.5 if u < 0.46 else 0.5 + (u - 0.46) / 0.54 * 0.5))
    late = 0.5 - 0.5 * cos(2 * pi * ((u - 0.05) % 1.0))
    tw = sin(pi * min(1, max(0, (t - 3.1) / 0.22))) if 3.1 < t < 3.32 else 0.0
    n0 = (0.5 - 0.5 * cos(2 * pi * (-0.05 % 1.0)))
    return dict(NAP, fat=1 + 0.022 * b, at=(0, 46 + 1.6 * b, -27), neck=(0, 33 + 1.3 * (late - n0), 48), ears=(-13 * tw, 0))


nap_out = Q.keyed(NAP, [
    (0.18, dict(ears=(4, 4), eyes=0.0)),
    (0.50, dict(neck=(0, 45, 42), head=(50, -6, 0), eyes=0.45, at=(0, 46, -27))),
    (0.72, dict(fr=(-25, 0, 44), eyes=0.1)),
    (0.84, dict(fl=(25, 0, 42), at=(0, 50, -30), spine=(14, 16), yaw=72.0, head=(40, 2, 0), neck=(0, 46, 34), hl=(38, 3, -20), hr=(-38, 3, -20), hlp=(0, 10), hrp=(0, 10), eyes=0.5)),
    (1.08, dict(yaw=36.0, at=(0, 45, -28), spine=(44, 44), neck=(0, 44, 26), head=(22, 4, 0), wide=1.34, hl=(42, 7, 18), hr=(-42, 7, 18), hlp=(44, 10), hrp=(44, 10))),
    (1.10, dict(fl=(28, 0, 40), fr=(-28, 0, 40), elbow=(0.5, -0.4, -1.0), knee=(1.0, 0.6, 0.3))),
    (1.30, dict(yaw=8.0, at=(0, 44, -17), spine=(69, 84), neck=(0, 41, 18), head=(2, 7, 0), wide=1.48, stretch=0.88, hl=(45, 13, 42), hr=(-45, 13, 42), hlp=(84, 10), hrp=(84, 10), fl=(38, 24, 44), fr=(-38, 24, 44), flp=(-45, -12), frp=(-45, -12), elbow=(0.7, -0.2, 0.1))),
    (1.60, dict(SITTING, eyes=0.7, ears=(-10, 0))),
])


def sit(t):
    b = 0.5 - 0.5 * cos(2 * pi * t / 3.4)
    late = 0.5 - 0.5 * cos(2 * pi * (t / 3.4 - 0.045)) - (0.5 - 0.5 * cos(2 * pi * 0.045))
    return dict(SIT, fat=1 + 0.02 * b, spine=(66 + 0.6 * b, 84 + 1.2 * b), neck=(0, 43 + 1.6 * late, 18), head=(0, 0.8 * late, 0),
                fl=(37 + 0.8 * b, 36 + 0.8 * b, 38), fr=(-37 - 0.8 * b, 36 + 0.8 * b, 38))


def clip(pose, T, fps=20, loop=False, **k):
    return dict(pose=pose, T=T, fps=fps, loop=loop, **k)


CLIPS = {
    'sit': clip(sit, 3.4, 10, True), 'walk': clip(walk, WALK_T, 20, True), 'getup': clip(get_up, 1.4), 'stopsit': clip(stop_sit, 1.5),
    'turn': clip(turn_pose(), 1.5), 'nap-in': clip(nap_in, 1.9), 'nap': clip(nap, 4.6, 10, True), 'nap-out': clip(nap_out, 1.6),
    'walk-towards': clip(lambda t: dict(walk(t, 12.0, 7.0), head=(-4, 0, walk(t, 12, 7)['head'][2])), WALK_T, 20, True),
    'walk-34': clip(lambda t: dict(walk(t, 45.0, 6.0), head=(20 + walk(t)['head'][0] - 52,) + tuple(walk(t, 45, 6)['head'][1:])), WALK_T, 20, True),
    'walk-away': clip(lambda t: dict(walk(t, 168.0, 7.0), head=(0, 0, walk(t, 168, 7)['head'][2])), WALK_T, 20, True),
}

if __name__ == '__main__':
    from PIL import Image
    import panda_look as L
    _, _, name, out = sys.argv[:4]
    ev = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    c = CLIPS[name]
    ims = [L.draw(c['pose'](t), 0.62, (-140, -18, 140, 212)) for t in Q.times(c)[::ev]]
    L.grid(ims, 8, out, (38, 34, 48, 255))
