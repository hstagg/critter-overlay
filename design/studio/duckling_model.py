"""The duckling as solid forms, measured off today's drawing (godot/art/duckling): a ball of a head 144 across on an egg
of a body, a three-feather tuft, a tiny beak, stubby wings, two short orange legs with webbed feet.

    draw(scene, pose, colours) -> the frame's record (head, body, feet, seat, beak on the page)

A pose is a flat dictionary (REST has every key and says what it is), so two poses blend key by key. Lengths are the
rig's units, angles degrees. The critter's own frame: z forwards, x to its side that is on the right of the page when it
faces us, y up. `yaw` turns all of it; the head's angles are the world's, so a head can stay level over a rolling body.
"""
import math

import numpy as np

import duckling_solids as S
from duckling_solids import rx, ry, rz, euler, norm, on_ball, mix, rgb, eye, blob

COLOURS = {
    'common': dict(coat='#FFE07A', wing='#F9C94E', belly='#FFF4CC', beak='#F7A04A', beak_low='#EE9140', foot='#F7A04A', line2='#D9A936',
                   mouth='#D9776F'),
    'brown': dict(coat='#C49A63', wing='#A87E4C', belly='#F3E2B8', beak='#F7A04A', beak_low='#EE9140', foot='#F7A04A', line2='#8A6238',
                  mouth='#D9776F'),
    'cygnet': dict(coat='#CFCBD2', wing='#B7B2BA', belly='#ECE9EE', beak='#5E5A62', beak_low='#524E56', foot='#5E5A62', line2='#9A95A0',
                   mouth='#D9776F'),
}
HEAD = 72.0
BODY = np.array([54.0, 42.0, 60.0])          # half its width, height and length

# STAND, the pose everything is measured from. Signs are the study's (duckling_study.md, 3.1): L is its own left (page right
# as it faces us), roll and side shifts are + towards L, pitch + is nose down, yaw + turns it to the left of the page.
REST = dict(
    x=0.0, z=0.0,                             # where the feet stand
    yaw=45.0, fyaw=45.0,                      # the body's turn, and the feet's (a small twist leaves the feet planted)
    y=62.0, bf=0.0, bl=0.0,                   # the body's middle: up, and its shift off the feet, forward and to L
    pitch=0.0, roll=0.0, sq=1.0,              # sq: height against width; its volume stays
    hu=142.0, hf=28.0, hl=0.0,                # the head's middle: up from the ground, forward and to L of the body
    hyaw=22.0, hpitch=0.0, hroll=0.0, hsq=1.0,
    eyes=1.0, lx=0.0, ly=0.0, happy=0.0,      # 1 open, 0 shut, over 1 wide; where they look; happy above 0.5 arches them
    beak=0.0,
    wls=0.0, wlr=0.0, wlw=0.0,                # a wing: spread 0..1, raise (0 down, 90 level, 180 up), sweep (+ forward)
    wrs=0.0, wrr=0.0, wrw=0.0, wfront=0.0,
    tp=15.0, tw=0.0,                          # tail: up, wag
    tf=0.0, ts=0.0,                           # tuft: blown back, blown to L
    fluff=0.0, wall=0.0,                      # wall: 90 is climbing one at the left of the page
    lo=20.0, la=12.0, lu=0.0, lp=0.0,         # a foot: out, along, up; toes down
    ro=20.0, ra=12.0, ru=0.0, rp=0.0,
)
FIB = [(math.asin(1 - 2 * (i + 0.5) / 74), (i * 2.399963) % (2 * math.pi)) for i in range(74)]


def _feathers(g, c, R, r, paint, fluff, seed=0, skip=None):
    """Points of down standing off a form: with none it is smooth, as today."""
    for i, (e, a) in enumerate(FIB):
        u = np.array([math.cos(e) * math.sin(a), math.sin(e), math.cos(e) * math.cos(a)])
        if skip is not None and skip(u):
            continue
        p = u * r
        n = norm(u / r)
        k = 0.75 + 0.5 * (((i * 7 + seed) % 10) / 10)
        t = norm(n + np.array([0, -0.55, -0.15]))
        h = 9.5 * fluff * k
        deep = 13 - 4 * min(fluff, 1)
        base = c + R @ (p - n * deep)
        g.chain([base, base + R @ (n * (deep - 2 + h * 0.5)), base + R @ (n * deep + t * h * 1.1)], [11.0, 7.5, 1.8], paint, n=7, lit=False)


def wing(s, name, side, p, shoulder, Rb, spread, raise_, sweep, col, bias=0.0, sq=1.0):
    """A stubby wing: folded it lies along the side, spread it stands out from the shoulder like a little hand."""
    g = s.group(name, bias=bias)
    fold = norm([0.20 * side, -0.52, -0.84])
    a = math.radians(raise_ - 90)
    out = norm([side * math.cos(a), math.sin(a), -0.22 + 1.1 * math.sin(math.radians(sweep))])
    k = float(np.clip(spread, 0, 1))
    d = norm(fold * (1 - k) + out * k)
    nf, no = norm([side, 0.30, 0.0]), norm([-side * math.sin(a), math.cos(a), 0.25])
    n = norm(nf * (1 - k) + no * k)
    n = norm(n - (n @ d) * d)
    e = np.cross(n, d) * side                                      # towards the trailing edge
    if (e @ np.array([0, -0.4, -1.0])) < 0:
        e = -e
    L = 52 + 6 * k
    pts = [shoulder - d * 2, shoulder + d * L * 0.35 + n * 3, shoulder + d * L * 0.75 + n * 3 + e * 2, shoulder + d * L + e * 5]
    W = lambda v: p + Rb @ v
    up = Rb @ n
    g.chain([W(q) for q in pts], [12, 17.5, 14, 6], col['wing'], n=15, flat=[0.55, 0.42, 0.38, 0.5], up=up)
    for j, (f, q) in enumerate(((0.52, 13), (0.74, 12))):          # two short feathers along the trailing edge
        b = shoulder + d * L * f + n * 2 + e * 8
        g.chain([W(b), W(b + e * q * 0.5 + d * q * 0.55), W(b + e * q * 0.72 + d * q * 1.0)], [9, 7.5, 3.5], col['wing'], n=6, flat=0.4, up=up)
    return g


def foot(s, name, p, yaw, pitch, col, hip, bias=0.0):
    """A webbed foot, its ankle over p (the middle of its sole), and the short leg up to the hip."""
    g = s.group(name, bias=bias, lw=3.8)
    R = ry(yaw) @ rx(pitch)
    heel = p + R @ np.array([0, 5.5, -10])
    knee = (heel + hip) / 2 + R @ np.array([0, 0, -3.0])
    g.chain([heel, knee, hip], [5.0, 4.8, 6.0], col['foot'], n=12)

    def toe(q, n):
        c = np.tile(rgb(col['foot']), (len(q), 1))
        mix(c, (np.abs(q[:, 0]) > 4.6) & (q[:, 1] > 0) & (q[:, 2] > 1), S.OL, 0.75)
        return c
    for a, l in ((-27, 14.5), (27, 14.5), (0, 16.5)):
        Rt = R @ ry(a)
        g.ell(p + R @ np.array([0, 5.0, -7]) + Rt @ np.array([0, 0, l * 0.62]), Rt, (6.2, 5.4, l), toe if a == 0 else col['foot'],
              cuts=[((0, -1, 0), 5.0)] if abs(pitch) < 12 else ())
    g.ell(p + R @ np.array([0, 4.2, 1]), R, (13.5, 4.0, 11), col['foot'], cuts=[((0, -1, 0), 4.0)] if abs(pitch) < 12 else ())
    return g


def draw(s, pose, colours='common', wear=None):
    p = dict(REST, **pose)
    col = COLOURS[colours] if isinstance(colours, str) else colours
    Y = ry(p['yaw'])
    c = np.array([p['x'], p['y'], p['z']], float) + Y @ np.array([p['bl'], 0, p['bf']])
    Rb = Y @ rx(p['pitch'] - 6) @ rz(-p['roll'])
    fl = p['fluff']
    q = p['sq']
    r = BODY * np.array([q ** -0.5, q, q ** -0.5]) * (1 + 0.07 * fl)
    head = np.array([c[0], p['hu'], c[2]]) + Y @ np.array([p['hl'], 0, p['hf']])
    Rh = ry(p['hyaw']) @ rx(p['hpitch'] - 6) @ rz(-p['hroll'])
    hq = p['hsq']
    rh = HEAD * np.array([hq ** -0.5, hq, hq ** -0.5]) * (1 + 0.035 * fl)

    # --- body, neck and tail
    B = s.group('body')

    def skin(v, n):
        k = np.tile(rgb(col['coat']), (len(v), 1))
        blob(k, v, r, 0, -42, 40, 34, col['belly'])
        return k
    B.ell(c, Rb, r, skin)
    chest = c + Rb @ np.array([0, 9 * q, 19])
    nk = head - chest
    B.chain([chest, chest + nk * 0.45, head - norm(nk) * 34], [38, 33, 34], col['coat'], n=14)
    ta = Rb @ rx(-(p['tp'] - 15)) @ ry(p['tw'])
    t0 = c + Rb @ (np.array([0, 0.36, -0.84]) * r)
    T = s.group('tail', line_dz=-7.0)
    T.chain([t0 + ta @ np.array([0, -4, 14]), t0 + ta @ np.array([0, 6, -10]), t0 + ta @ np.array([0, 18, -23]), t0 + ta @ np.array([0, 33, -29])],
            [15, 13, 8, 1.6], col['coat'], n=16, flat=[0.8, 0.7, 0.6, 0.6], up=ta @ np.array([0, 1, 0]))
    if fl > 0.2:                              # under this it is only rounder
        _feathers(B, c, Rb, r, col['coat'], (fl - 0.2) * 1.25, 3, skip=lambda u: u[2] > 0.45 and u[1] < 0.35)

    # --- wings
    for side, k in ((1, 'l'), (-1, 'r')):
        sh = np.array([side * 45.0 / q ** 0.5, 14.0 * q, 16.0])
        wing(s, 'wing-' + k, side, c, sh, Rb, p['w%ss' % k], p['w%sr' % k], p['w%sw' % k], col, bias=2.0 + 60 * p['wfront'], sq=q)

    # --- legs
    feet = {}
    F = ry(p['fyaw'])
    for side, k in ((1, 'l'), (-1, 'r')):
        f = np.array([p['x'], 0, p['z']]) + F @ np.array([side * p[k + 'o'], p[k + 'u'], p[k + 'a']])
        hip = c + Rb @ (np.array([side * 0.36, -0.62, 0.05]) * r)
        foot(s, 'foot-' + k, f, p['fyaw'] - side * 12, p[k + 'p'], col, hip, bias=30.0 if p[k + 'u'] > 40 else 0.0)
        feet[k] = f

    # --- head
    H = s.group('head', bias=16.0, line_dz=34.0)
    hap = p['happy'] > 0.5
    st = 'happy' if hap else p['eyes']

    def face(v, n):
        k = np.tile(rgb(col['coat']), (len(v), 1))
        for sd in (1, -1):
            blob(k, v, rh, S.eye_az(43, sd, p['hyaw'], 22, 6), -23, 14.5, 8.5, S.BLUSH, 0.6)
            eye(k, v, rh, S.eye_az(25.0, sd, p['hyaw']), -1.0, 14.0, 17.0, st, (p['lx'], p['ly']), coat=col['coat'], roll=-p['hroll'] - s.wall, side=sd)
        return k
    H.ell(head, Rh, rh, face)
    if fl > 0.55:                             # the head only puffs when all of it does
        _feathers(H, head, Rh, rh, col['coat'], (fl - 0.55) * 1.5, 1, skip=lambda u: u[2] > 0.35)
    # the tuft: three feathers, blown by whatever the head has just done
    U = s.group('tuft', bias=4.0, lw=3.4)
    top = head + Rh @ np.array([0, 0.965 * rh[1], 0])
    for lean, back, h in ((-26, 4, 28), (26, 4, 28), (0, -3, 38)):
        a = math.radians(lean * 1.0)
        e = Rh @ rz(-p['ts'] * 0.5) @ rx(-p['tf'] * 0.5)
        e2 = Rh @ rz(-p['ts']) @ rx(-p['tf'])
        d = np.array([math.sin(a), math.cos(a), back / 40])
        q1 = top + e @ (d * h * 0.45) - Rh @ np.array([0, 5, 0])
        bend = np.array([-math.copysign(3, lean) if lean else 4, 0, 0])
        q2 = q1 + e2 @ (d * h * 0.62 + bend)
        U.chain([top - Rh @ np.array([-math.sin(a) * 6, 10, 0]), q1, q2], [5.0, 6.6, 1.6], col['coat'], n=18, flat=0.75, up=Rh @ np.array([0, 0, 1]))
    # the beak: a flat bill, short, a smile to it
    o = p['beak']
    K = s.group('beak', bias=20.0, lw=3.4)
    bk = lambda x, y, z: head + Rh @ np.array([x, y, z])
    hy0 = -22.0
    zf = 65.0 * hq ** -0.5
    low = rx(26 * o)
    if o > 0.03:
        K.chain([bk(0, hy0 - 3, zf - 6), bk(0, hy0 - 4 - 4 * o, zf + 8)], [10.5, 8.0], col['mouth'], n=6, flat=0.25 + 0.5 * o, up=Rh @ np.array([0, 1, 0]))
    b0 = np.array([0, hy0 - 4, zf - 4])
    lw = [b0 + low @ np.array(v, float) for v in ((0, -1, 0), (0, -2, 9), (0, -1.5, 17))]
    K.chain([bk(*v) for v in lw], [10.0, 8.5, 5.5], col['beak_low'], n=8, flat=[0.55, 0.5, 0.45], up=Rh @ low @ np.array([0, 1, 0]))
    K2 = s.group('beak-top', bias=20.6, lw=3.4)
    up = rx(-9 * o)
    ub = [np.array([0, hy0, zf - 4]) + up @ np.array(v, float) for v in ((0, 1, 0), (0, 0, 11), (0, -1.5, 20))]
    K2.chain([bk(*v) for v in ub], [12.5, 10.5, 7.0], col['beak'], n=9, flat=[0.62, 0.5, 0.42], up=Rh @ up @ np.array([0, 1, 0]))

    pr = s.project
    return dict(head=dict(at=pr(head), r=float(HEAD), yaw=p['hyaw'], pitch=p['hpitch'], roll=p['hroll']), body=dict(at=pr(c)),
                feet={k: dict(at=pr(v), down=p[k + 'u'] < 0.5) for k, v in feet.items()},
                seat=pr(head + Rh @ np.array([0, rh[1], 0])), beak=pr(bk(0, hy0 - 2, zf + 18)), space=dict(head=head, Rh=Rh, rh=rh, body=c, Rb=Rb, r=r))
