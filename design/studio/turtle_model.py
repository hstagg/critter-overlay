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

DOWN = 11.0                                  # the shell's zero when it lies on its plastron
# Signs are the study's (turtle_study.md, 0): roll + is its own left side down, yaw + turns it to the left of the page.
# Feet are where they stand on the page's floor (x to the right, z towards us), not turned with the body: a planted foot stays.
REST = dict(
    yaw=0.0, x=0.0, z=0.0, y=45.0,            # the shell: turn, where, how high (11 is lying down)
    pitch=0.0, roll=0.0,
    neck=1.0, ny=0.0,                         # 0 out of sight in the shell, 1 as today, 1.5 a long stretch
    hyaw=0.0, hpitch=0.0, hroll=0.0,
    eyel=1.0, eyer=1.0, lx=0.0, ly=0.0, happy=0.0, mouth=0.0, smile=1.0,
    tl=1.0, tp=0.0, tw=0.0,                   # tail: out, up, wag
    spr=0.0, wall=0.0,                        # wall: 90 is climbing one at the left of the page
    **{k + c: v for k, sx, sz in (('fl', 1, 1), ('fr', -1, 1), ('bl', 1, -1), ('br', -1, -1))
       for c, v in (('e', 1.0), ('x', sx * 66.0), ('z', sz * 60.0), ('y', 0.0), ('p', 0.0), ('d', 0.0))},
)
LEGS = (('fl', 1, 1), ('fr', -1, 1), ('bl', 1, -1), ('br', -1, -1))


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
    top = 50.0
    w = 55.0
    yy = np.maximum(y - 8.0, 0) / (top - 8.0)
    d = 1 - np.sqrt((x / w) ** 2 + yy ** 2)
    return np.where(z > 0, d * 34.0, -99.0)


def draw(s, pose, colours='common', wear=None):
    p = dict(REST, **pose)
    col = COLOURS[colours] if isinstance(colours, str) else colours
    K = col['scale']
    Y = ry(p['yaw'])
    o = np.array([p['x'], p['y'] - DOWN * (1 - K), p['z']], float)
    Rb = Y @ rx(p['pitch']) @ rz(-p['roll'])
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
    for k, sx, sz in LEGS:
        out, door = p[k + 'e'], p[k + 'd']
        hip = W(sx * 50, 14, sz * 48)
        f = np.array([p['x'] * 0 + p[k + 'x'] * K, p[k + 'y'], p[k + 'z'] * K])
        f = hip + (f - hip) * (0.12 + 0.88 * out)
        if door > 0:                                                # the forearm folded across the doorway, just inside it
            f = f * (1 - door) + W(-sx * 6, 2 + (6 if sx > 0 else 0), 84 + (5 if sx > 0 else 0)) * door
        G = s.group('leg-' + k, lw=4.0)
        Rf = ry(p['yaw'] - sx * 10 + sx * 55 * door) @ rx(p[k + 'p'])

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
    tu = math.radians(p['tp'])
    td = np.array([math.sin(tw) * math.cos(tu), math.sin(tu) - 0.20, -math.cos(tw) * math.cos(tu)])
    T.chain([W(*(t0 * np.array([1, 1, 0.8]))), W(*(t0 + td * 16 * tl)), W(*(t0 + td * 34 * tl + np.array([0, -3 * tl, 0])))], [9, 7.5, 1.6], col['skin'], n=10)

    # --- neck and head
    nk = p['neck']
    HK = col['head'] * 1.0
    off = S.turned(p['hyaw'] - p['yaw'])
    z = 22 + 92.0 * nk - 10 * (1 - math.cos(math.radians(off))) * min(nk, 1)
    y = 29 + 25.0 * min(nk, 1.0) ** 2.0 + p['ny'] + 14 * max(nk - 1, 0) - 0.30 * p['hpitch'] * min(nk, 1)
    nx = -20 * math.sin(math.radians(off)) * min(nk, 1.2)
    head = W(nx, y, z)
    Rh = ry(p['hyaw']) @ rx(p['hpitch'] - 7) @ rz(-p['hroll'])
    gloom = 0.62 * (1 - S.ramp(nk, 0.12, 0.62))                      # dark in there; the eyes keep their shine
    rh = HEAD * HK
    H = s.group('head')
    base = W(0, 22, 6)
    mid = W(nx * 0.45, 22 + (y - 22) * 0.42, 6 + (z - 6) * 0.55)
    H.chain([base, mid, head + Rh @ np.array([0, -6, -8.0])], np.array([24, 24, 25]) * (0.5 + 0.5 * HK), rgb(col['skin']) * (1 - gloom) + rgb(col['dark']) * gloom, n=16)
    skin = rgb(col['skin'])
    mo = p['mouth']
    lip = 118.0 - 30.0 * S.ramp(nk, 0.56, 0.78) - 63.0 * S.ramp(nk, 0.78, 0.93)                      # as far forward as the shell's front edge hides what is not in the doorway

    def of_shell(v):
        q = ((head - o) + v @ Rh.T) @ Rb / K
        return q[:, 2], doorway(np.column_stack([q[:, 0], q[:, 1], np.full(len(q), 1.0)]), None)

    def behind(v):
        z, d = of_shell(v)
        return np.where((z < lip) & (d < 0), -S.FAR / 3, 0.0)

    def face(v, n):
        k = np.tile(skin, (len(v), 1))
        blob(k, v, rh, 0, -30, 30 * HK, 17 * HK, col['belly'], 0.9)
        for sd in (1, -1):
            blob(k, v, rh, S.eye_az(44, sd, p['hyaw'], 22, 6), -20, 10.6 * HK, 6.0 * HK, S.BLUSH, 0.58)
            blob(k, v, rh, sd * 4.6, -11.0, 2.2, 2.2, S.OL)
            eye(k, v, rh, S.eye_az(26.5, sd, p['hyaw']), 3.5, 10.8 * HK, 13.4 * HK, 'happy' if p['happy'] > 0.5 else p['eyel' if sd > 0 else 'eyer'],
                (p['lx'], p['ly']), coat=skin, roll=-p['hroll'] - s.wall, side=sd)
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
        z, d = of_shell(v)
        g = 0.62 * np.clip((min(lip, 100.0) + 4 - z) / 22.0, 0, 1) * (1 - S.ramp(nk, 0.62, 0.95))
        g[k.min(1) > 250] = 0                                        # the shines show first
        k += (rgb(col['dark']) - k) * g[:, None]
        if lip > 80:
            nz = np.clip(n @ (Rh.T @ Rb[:, 2]), 0.02, 0.98)
            mix(k, (d < 0) & ((z - lip) * nz < 3.2 * np.sqrt(1 - nz * nz)) & (z - lip < 9), S.OL)
        return k
    H.ell(head, Rh, rh, face, hole=behind)

    if col.get('sprout'):
        sprout(s, W, Rb, dome, col['sprout'], p.get('spr', 0.0))
    pr = s.project
    return dict(head=dict(at=pr(head), r=float(HEAD[0] * HK), yaw=p['hyaw'], pitch=p['hpitch'], roll=-p['hroll'], out=nk),
                body=dict(at=pr(W(0, 50, 0)), pitch=p['pitch'], roll=-p['roll']),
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
