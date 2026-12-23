"""The turtle as solid forms, measured off today's drawing (godot/art/turtle): a green dome of hexagon plates with a cream
rim, a big round head on a neck that slides in and out, four stub legs, a tiny tail.

    draw(scene, pose, colours) -> the frame's record (head, body, feet, seat, mouth on the page)

The shell is rigid: nothing here can squash it. It is hollow, with a doorway at the front; the head, neck and front legs
stand in the same space as it and are hidden by it wherever they are inside, so pulling in and peeking out come by
themselves. Frame and pose as in duckling_model.py.
"""
import math

import numpy as np

import duckling_solids as S
from duckling_solids import rx, ry, rz, norm, on_ball, mix, rgb, eye, blob

COLOURS = {
    'common': dict(shell='#6FA65A', plate='#8CC46C', ln='#4F7F3E', rim='#E9DDA2', rim_dk='#C9B878', skin='#A9D99B', skin_dk='#93C586', belly='#CDEBC2',
                   mouth='#D9776F', dark='#3F3A33', scale=1.0, head=1.0),
}
COLOURS['sprout'] = dict(COLOURS['common'], sprout=1)
COLOURS['hatchling'] = dict(COLOURS['common'], sprout=2, scale=0.84, head=1.20)
DOME = np.array([102.0, 98.0, 100.0])        # half its width, its height over the rim, half its length
HEAD = np.array([52.0, 47.8, 51.0])
RIM_LOW, RIM_TOP = 0.0, 19.0                 # the rim band, up from the shell's own zero
PLASTRON = -11.0                             # the flat underneath

REST = dict(
    yaw=0.0,
    x=0.0, y=36.0, z=0.0,                     # the shell's zero (the bottom of its rim): 11 is lying on its belly
    pitch=0.0, roll=0.0, turn=0.0,            # the shell
    neck=1.0,                                 # 0 all the way in, 1 as today, 1.5 a long stretch
    nx=0.0, ny=0.0,                           # the head off the neck's line: across, up
    hyaw=0.0, hpitch=0.0, hroll=0.0,          # the head's angles, the page's
    eyes=1.0, lx=0.0, ly=0.0, happy=0.0, mouth=0.0, smile=1.0,
    tl=1.0, tw=0.0,                           # tail: out, wag
    # each leg: out of the shell 0..1, then its sole in the yaw frame: across, along, up; toes down
    fle=1.0, flx=60.0, flz=58.0, fly=0.0, flp=0.0,
    fre=1.0, frx=-60.0, frz=58.0, fry=0.0, frp=0.0,
    ble=1.0, blx=58.0, blz=-60.0, bly=0.0, blp=0.0,
    bre=1.0, brx=-58.0, brz=-60.0, bry=0.0, brp=0.0,
    gx=0.0, gz=0.0,
)
SIT = dict(REST, ny=12.0, flz=74.0, frz=74.0, flx=66.0, frx=-66.0)


def _hex(col, x, y, cx, cy, rx_, ry_, plate, ln):
    """A plate: a hexagon with a line round it, in the shell's flattened map."""
    u, v = np.abs(x - cx) / rx_, np.abs(y - cy) / ry_
    d = np.maximum(u + v * 0.5, v)                                  # 1 on the edge
    m = d < 1
    mix(col, m, plate)
    e = min(rx_, ry_)
    mix(col, np.abs(d - 1) * e < 1.9, ln)


def _plates():
    """(azimuth, out from the crown, half width, half height) of each plate: one on top, six round it, eleven low."""
    out = [(0.0, 0.0, 21, 21)]
    out += [(i * 60 + 30, 41.0, 22, 21) for i in range(6)]
    out += [(i * 360 / 11, 75.0, 21, 17.5) for i in range(11)]
    return out


PLATES = _plates()


def doorway(p, r):
    """How far inside the front opening a point of the shell is, units (below 0: outside it). An arch, higher at the middle."""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    top = 52.0
    w = 47.0
    yy = np.maximum(y - 8.0, 0) / (top - 8.0)
    d = 1 - np.sqrt((x / w) ** 2 + yy ** 2)
    return np.where(z > 0, d * 34.0, -99.0)


def draw(s, pose, colours='common', wear=None):
    p = dict(REST, **pose)
    col = COLOURS[colours] if isinstance(colours, str) else colours
    K = col['scale']
    Y = ry(p['yaw'])
    o = np.array([p['x'], p['y'], p['z']], float)
    Rb = ry(p['yaw'] + p['turn']) @ rx(p['pitch']) @ rz(p['roll'])
    W = lambda x, y, z: o + Rb @ (np.array([x, y, z], float) * K)
    dome = DOME * K
    rim = np.array([112.0, 60.0, 110.0]) * K

    # --- shell: the dome, then its rim, one line round both and one between them
    D = s.group('shell', lw=4.4)

    def hollow(v):
        d = doorway(v / K, None)
        return np.where(d > 0, 62.0 * K, 0.0)

    def door(k, v):
        d = doorway(v / K, None)
        mix(k, d > 0, col['dark'])
        mix(k, np.abs(d) < 2.0, S.OL)

    def dome_paint(v, n):
        k = np.tile(rgb(col['shell']), (len(v), 1))
        u = v / dome
        e = np.degrees(np.arccos(np.clip(u[:, 1], -1, 1)))          # from the crown
        a = np.arctan2(u[:, 0], u[:, 2])
        for az, el, w, h in PLATES:                                  # each plate in its own flat patch of the dome
            az = math.radians(az)
            e0 = math.radians(el)
            f = np.array([math.sin(az) * math.sin(e0), math.cos(e0), math.cos(az) * math.sin(e0)])
            rt = np.array([math.cos(az), 0, -math.sin(az)])
            up = np.cross(f, rt)
            m = u @ f > 0.55
            if m.any():
                km = k[m]
                _hex(km, (u[m] @ rt) * 100, (u[m] @ up) * 100, 0, 0, w, h, col['plate'], col['ln'])
                k[m] = km
        # a soft gleam, high on the side the light is
        L = norm(Rb.T @ np.array([-0.50, 0.80, 0.34]))
        g = u @ L
        b = norm(np.cross(L, Rb.T @ np.array([0.62, 0.5, -0.6])))
        mix(k, (g > 0.905) & (g < 0.935) & (np.abs(u @ b) < 0.26), '#FFFFFF', 0.30)
        door(k, v + np.array([0, RIM_TOP * K, 0]))
        return k
    D.ell(W(0, RIM_TOP, 0), Rb, dome, dome_paint, cuts=[((0, -1, 0), 0.0)], hole=lambda v: hollow(v + np.array([0, RIM_TOP * K, 0])))

    E = s.group('rim', bias=1.0, lw=4.0)

    def rim_paint(v, n):
        k = np.tile(rgb(col['rim']), (len(v), 1))
        a = np.degrees(np.arctan2(v[:, 0], v[:, 2]))
        d = np.abs((a + 180) % 20.0 - 10.0)
        side = np.abs(n[:, 1]) < 0.7
        mix(k, side & (d * math.pi / 180 * 110 * K < 1.3), col['ln'], 0.6)
        door(k, v + np.array([0, 9.5 * K, 0]))
        return k
    E.ell(W(0, 9.5, 0), Rb, rim, rim_paint, cuts=[((0, 1, 0), 9.5 * K), ((0, -1, 0), 9.5 * K)], hole=lambda v: hollow(v + np.array([0, 9.5 * K, 0])))
    P = s.group('plastron', lw=4.0)
    P.ell(W(0, 2, 0), Rb, np.array([92.0, 40.0, 92.0]) * K, col['rim_dk'], cuts=[((0, 1, 0), 0), ((0, -1, 0), 13.0 * K)])

    # --- legs: columns with a flat sole, sliding up into the shell
    feet = {}
    root = np.array([p['x'], 0, p['z']]) + Y @ np.array([p['gx'], 0, p['gz']])
    for k, sx, sz in (('fl', 1, 1), ('fr', -1, 1), ('bl', 1, -1), ('br', -1, -1)):
        out = p[k + 'e']
        hip = W(sx * 52, 14, sz * 48)
        f = root + Y @ (np.array([p[k + 'x'] * K, p[k + 'y'], p[k + 'z'] * K]))
        f = hip + (f - hip) * (0.18 + 0.82 * out)
        G = s.group('leg-' + k, lw=4.0)
        Rf = ry(p['yaw'] + sx * -10) @ rx(p[k + 'p'])

        def toes(v, n, Rf=Rf):
            c = np.tile(rgb(col['skin']), (len(v), 1))
            for x in (-8.5, 0, 8.5):
                mix(c, (np.abs(v[:, 0] - x) < 1.25) & (v[:, 1] < -2) & (v[:, 2] > 4), S.OL, 0.55)
            return c
        sole = f + Rf @ np.array([0, 9.0, 0])
        r0 = 16.0 * (0.8 + 0.2 * out)
        G.chain([hip, (hip + sole) / 2 + Rf @ np.array([sx * 2, 2, 2]), sole + Rf @ np.array([0, 5, 0])], [17, 15.5, 15], col['skin'], n=12)
        G.ell(sole, Rf, (r0 + 0.5, 11.5, r0 + 2.5), toes, cuts=[((0, -1, 0), 9.0)])
        feet[k] = f

    # --- tail
    T = s.group('tail', lw=3.6)
    tl, tw = p['tl'], math.radians(p['tw'])
    t0 = np.array([0, 4, -92.0])
    td = np.array([math.sin(tw), -0.20, -math.cos(tw)])
    T.chain([W(*(t0 * np.array([1, 1, 0.8]))), W(*(t0 + td * 16 * tl)), W(*(t0 + td * 34 * tl + np.array([0, -3 * tl, 0])))], [9, 7.5, 1.6], col['skin'], n=10)

    # --- neck and head
    nk = p['neck']
    HK = col['head'] * 1.0
    z = 22 + 90.0 * nk
    y = 30 + 24.0 * min(nk, 1.0) ** 1.2 + p['ny'] + 4 * max(nk - 1, 0)
    head = W(p['nx'], y, z)
    Rh = ry(p['hyaw']) @ rx(p['hpitch'] - 7) @ rz(p['hroll'])
    rh = HEAD * HK
    H = s.group('head')
    base = W(0, 22, 6)
    mid = W(p['nx'] * 0.45, 22 + (y - 22) * 0.42, 6 + (z - 6) * 0.55)
    H.chain([base, mid, head + Rh @ np.array([0, -6, -8.0])], np.array([24, 24, 25]) * (0.5 + 0.5 * HK), col['skin'], n=16)
    st = 'happy' if p['happy'] > 0.5 else p['eyes']
    mo = p['mouth']

    def face(v, n):
        k = np.tile(rgb(col['skin']), (len(v), 1))
        blob(k, v, rh, 0, -30, 30 * HK, 17 * HK, col['belly'], 0.9)
        for sd in (1, -1):
            blob(k, v, rh, S.eye_az(44, sd, p['hyaw'], 22, 6), -20, 10.6 * HK, 6.0 * HK, S.BLUSH, 0.58)
            blob(k, v, rh, sd * 4.6, -11.0, 2.2, 2.2, S.OL)
            eye(k, v, rh, S.eye_az(26.5, sd, p['hyaw']), 3.5, 10.8 * HK, 13.4 * HK, st, (p['lx'], p['ly']), coat=col['skin'], roll=p['hroll'], side=sd)
        x, y_, on = on_ball(v, rh, 0, -24)
        x, y_ = x / HK, y_ / HK
        if mo > 0.04:
            h = 4 + 11 * mo
            w = 9 + 3 * mo
            yy = y_ + h * 0.55 - 2
            m = on & ((x / w) ** 2 + (yy / h) ** 2 < 1) & (yy < h * 0.62)
            q = on & ((x / (w + 2.6)) ** 2 + (yy / (h + 2.6)) ** 2 < 1) & (yy < h * 0.62 + 2.6)
            mix(k, q, S.OL)
            mix(k, m, col['mouth'])
            mix(k, m & ((x / (w * 0.7)) ** 2 + ((yy + h * 0.75) / (h * 0.55)) ** 2 < 1), '#EFA09A')
        else:
            yy = -4.8 * p['smile'] * (1 - (x / 12.0) ** 2) + 1.5
            mix(k, on & (np.abs(x) < 12.4) & (np.abs(y_ - yy) < 1.55), S.OL)
        return k
    H.ell(head, Rh, rh, face)

    if col.get('sprout'):
        sprout(s, W, Rb, dome, col['sprout'], p.get('spr', 0.0))
    pr = s.project
    return dict(head=dict(at=pr(head), r=float(HEAD[0] * HK), yaw=p['hyaw'], pitch=p['hpitch'], roll=p['hroll'], out=nk),
                body=dict(at=pr(W(0, 50, 0)), pitch=p['pitch'], roll=p['roll']),
                feet={k: dict(at=pr(v), down=p[k + 'y'] < 0.5) for k, v in feet.items()},
                seat=pr(W(0, RIM_TOP + 98, 0)), crown=pr(head + Rh @ np.array([0, rh[1], 0])),
                space=dict(head=head, Rh=Rh, rh=rh, body=o, Rb=Rb))


def sprout(s, W, Rb, dome, kind, sway=0.0):
    """The Rare's seedling, and the Epic's with a daisy, growing from the crown of the shell."""
    g = s.group('stem', bias=4, lw=2.6, line='#5F8F3E')
    a = math.radians(sway)
    top = 19 + 98
    e = lambda x, y, z=0: W(-10 + x + math.sin(a) * y, top - 2 + y * math.cos(a), z)
    g.chain([e(0, -3), e(1, 10), e(-2, 20)], [2.6, 2.4, 2.4], '#5F8F3E', n=8)
    L = s.group('leaves', bias=5, lw=3.2)
    L.chain([e(-2, 19), e(-13, 26, 3), e(-27, 21, 6)], [2.5, 7, 2.0], '#9ED36A', n=10, flat=0.45, up=Rb @ np.array([0.2, 1, 0.35]))
    L.chain([e(-1, 20), e(12, 30, 2), e(26, 31, 4)], [2.5, 7, 2.0], '#B5E07E', n=10, flat=0.45, up=Rb @ np.array([-0.4, 1, 0.35]))
    if kind == 2:
        t = s.group('stem2', bias=4, lw=2.6, line='#5F8F3E')
        t.chain([e(-2, 18), e(-1, 33)], [2.2, 2.0], '#5F8F3E', n=6)
        F = s.group('petals', bias=6, lw=2.2)
        c = e(-1, 37, 3)
        Rf = Rb @ rx(-14)
        for i in range(6):
            t_ = math.radians(i * 60 + 30)
            d = Rf @ np.array([math.cos(t_), math.sin(t_), 0])
            F.chain([c + d * 3, c + d * 8.5], [3.6, 4.0], '#FFFFFF', n=5, flat=0.5, up=Rf @ np.array([0, 0, 1]))
        m = s.group('eye-of-daisy', bias=8, lw=2.0)
        m.ell(c + Rf @ np.array([0, 0, 2]), Rf, (4.4, 4.4, 3), '#F6C453')
