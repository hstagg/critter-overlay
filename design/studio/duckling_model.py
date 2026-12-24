"""The duckling on the shared kit, measured off today's drawing (godot/art/duckling): a ball of a head 144 across on an egg
of a body, a three-feather tuft, a tiny beak, stubby wings, two short orange legs with webbed feet.

    model(pose) -> kit.Scene

A pose is a flat dictionary (REST has every key and says what it is), so two poses blend key by key. Lengths are the
rig's units, angles degrees. The critter's own frame: z forwards, x to its side that is on the right of the page when it
faces us, y up. `yaw` turns all of it; the head's angles are the world's, so a head can stay level over a rolling body.
Poses face the left of the page and are put in a mirror as they are built (duckling_forms.py).
"""
import math

import numpy as np

import kit as K
from duckling_forms import Build, shut, ramp, rx, ry, rz
from kit import unit

HEAD = 72.0
BODY = np.array([54.0, 42.0, 60.0])          # half its width, height and length

# STAND, the pose everything is measured from. Signs are the study's (duckling_study.md, 3.1): L is its own left (page right
# as it faces us), roll and side shifts are + towards L, pitch + is nose down, yaw + turns it to the left of the page.
REST = dict(
    light=1.0,                                # 1 the shine is at the upper left of the page, -1 the upper right
    x=0.0, z=0.0,                             # where the feet stand
    yaw=74.0, fyaw=74.0,                      # the body's turn, and the feet's (a small twist leaves the feet planted)
    y=62.0, bf=0.0, bl=0.0,                   # the body's middle: up, and its shift off the feet, forward and to L
    pitch=0.0, roll=0.0, sq=1.0,              # sq: height against width; its volume stays
    hu=142.0, hf=28.0, hl=0.0,                # the head's middle: up from the ground, forward and to L of the body
    hyaw=35.0, hpitch=0.0, hroll=0.0, hsq=1.0,
    eyes=1.0, lx=0.0, ly=0.0, happy=0.0,      # 1 open, 0 shut, over 1 wide; where they look; happy above 0.5 arches them
    beak=0.0,
    wls=0.0, wlr=0.0, wlw=0.0,                # a wing: spread 0..1, raise (0 down, 90 level, 180 up), sweep (+ forward)
    wrs=0.0, wrr=0.0, wrw=0.0, wfront=0.0,
    tp=15.0, tw=0.0,                          # tail: up, wag
    tf=0.0, ts=0.0,                           # tuft: blown back, blown to L
    fluff=0.0, wall=0.0,                      # wall: 90 is climbing one at the left of the page
    lo=20.0, la=12.0, lu=0.0, lp=0.0,         # a foot: out, along, up; toes down
    ro=20.0, ra=12.0, ru=0.0, rp=0.0, lt=0.0,   # lt: its left foot turned about, toes and all (the scratch)
    stars=0.0, starp=0.0,                    # seeing stars: how big, how far round
    puff=(), drops=(),                        # clouds of breath; drops of water
)
FIB = [(math.asin(1 - 2 * (i + 0.5) / 72), (i * 2.399963) % (2 * math.pi)) for i in range(72)]


def _down(b, g, c, R, r, part, fluff, seed=0, skip=None):
    """Points of down standing off a form: with none it is smooth, as today."""
    for i, (e, a) in enumerate(FIB):
        u = np.array([math.cos(e) * math.sin(a), math.sin(e), math.cos(e) * math.cos(a)])
        if skip(u):
            continue
        p, n = u * r, unit(u / r)
        k = min(1.0, fluff * 2.5)                                    # it grows out of the coat: to begin with it is all under it
        h = 9.5 * fluff * (0.8 + 0.4 * (((i * 7 + seed) % 10) / 10)) - 4.5 * (1 - k)
        t = unit(n + np.array([0, -0.45, -0.1]) * k)
        b.chain(g, [c + R @ (p - n * 16), c + R @ (p + t * h)], [13.5, 3.2], part=part)


def _wing(b, name, side, c, shoulder, Rb, spread, raise_, sweep, front):
    """A stubby wing: folded it lies along the side, spread it stands out from the shoulder like a little hand."""
    b.group(name, k=5)
    fold = unit([0.20 * side, -0.52, -0.84])
    a = math.radians(raise_ - 90)
    out = unit([side * math.cos(a), math.sin(a), -0.22 + 1.1 * math.sin(math.radians(sweep))])
    k = float(np.clip(spread, 0, 1))
    d = unit(fold * (1 - k) + out * k)
    nf, no = unit([side, 0.30, 0.0]), unit([-side * math.sin(a), math.cos(a), 0.25])
    n = nf * (1 - k) + no * k
    n = unit(n - (n @ d) * d)
    e = np.cross(n, d) * side                                      # towards the trailing edge
    if e @ np.array([0, -0.4, -1.0]) < 0:
        e = -e
    L = 52 + 6 * k
    W = lambda v: c + Rb @ (v + np.array([0, 0, 1.0]) * front)
    near = Rb @ n
    b.curve(name, [W(q) for q in (shoulder - d * 2, shoulder + d * L * 0.35 + n * 3, shoulder + d * L * 0.75 + n * 3 + e * 2, shoulder + d * L + e * 5)], [12, 17.5, 14, 6],
            n=2, part='wing', flat=0.46, near=near)
    for f, q in ((0.52, 13), (0.74, 12)):                          # two short feathers along the trailing edge
        v = shoulder + d * L * f + n * 2 + e * 8
        b.chain(name, [W(v), W(v + e * q * 0.72 + d * q)], [9, 4], part='wing', flat=0.4, near=near)
    return W(shoulder + d * L * 0.9 + e * 3)


def _foot(b, name, p, yaw, pitch, hip):
    """A webbed foot, its ankle over p (the middle of its sole), and the short leg up to the hip."""
    b.group(name, k=4)
    R = ry(yaw) @ rx(pitch)
    heel = p + R @ np.array([0, 5.5, -10])
    b.curve(name, [heel, (heel + hip) / 2 + R @ np.array([0, 0, -3.0]), hip], [5.0, 4.8, 6.0], n=2, part='foot')
    for a, l in ((-27, 14.5), (27, 14.5), (0, 16.5)):
        Rt = R @ ry(a)
        b.egg(name, p + R @ np.array([0, 5.0, -7]) + Rt @ np.array([0, 0, l * 0.62]), (6.2, 5.4, l), Rt, part='foot', cut=[((0, -1, 0), 5.0, 2.0)])
    b.egg(name, p + R @ np.array([0, 4.2, 1]), (13.5, 4.0, 11), R, part='foot', cut=[((0, -1, 0), 4.0, 2.0)])
    if (K.camera() @ b.at(R @ np.array([0, 0.75, 0.66])))[2] > 0.22:   # the two lines of the web
        for x in (-5.4, 5.4):
            b.mark([p + R @ np.array([x * f, y, z]) for f, y, z in ((0.72, 10.4, -1), (0.95, 10.0, 4), (1.15, 8.2, 9))], 2.2, None, 0.75)

K.size(0.45)                                  # critter_scale in godot/critters/duckling.gd


def model(pose):
    p = dict(REST, **pose)
    b = Build(p['wall'])
    s = b.s
    Y = ry(p['yaw'])
    c = np.array([p['x'], p['y'], p['z']], float) + Y @ np.array([p['bl'], 0, p['bf']])
    Rb = Y @ rx(p['pitch'] - 6) @ rz(-p['roll'])
    fl, q = p['fluff'], p['sq']
    r = BODY * np.array([q ** -0.5, q, q ** -0.5]) * (1 + (0.26, 0.10, 0.10) * np.full(3, max(0.0, fl - 0.2)) + 0.05 * fl)
    head = np.array([c[0], p['hu'], c[2]]) + Y @ np.array([p['hl'], 0, p['hf']])
    Rh = ry(p['hyaw']) @ rx(p['hpitch'] - 6) @ rz(-p['hroll'])
    hq = p['hsq']
    rh = HEAD * np.array([hq ** -0.5, hq, hq ** -0.5]) * (1 + 0.045 * fl)

    # --- body, neck and tail
    b.group('body', k=16)
    b.egg('body', c, r, Rb, part='body')
    chest = c + Rb @ np.array([0, 9 * q, 19])
    nk = head - chest
    b.chain('body', [chest, chest + nk * 0.45, head - unit(nk) * 34], [38, 33, 34], part='neck')
    ta = Rb @ rx(-(p['tp'] - 15)) @ ry(p['tw'])
    t0 = c + Rb @ (np.array([0, 0.36, -0.84]) * r)
    tail = [t0 + ta @ np.array(v, float) for v in ((0, -4, 14), (0, 6, -10), (0, 18, -23), (0, 33, -29))]
    if math.cos(math.radians(p['yaw'])) < -0.5:                       # from behind it points at us: a nub with a line all round it, and its paler underside
        b.group('tail', k=3)
        for a in (-30, 30, 0):                                        # three short feathers, fanned
            fan = [t0 + ta @ ry(a) @ np.array(v, float) for v in ((0, -4, 8), (0, 6, -12), (0, 21 - abs(a) * 0.10, -26 + abs(a) * 0.1), (0, 40 - abs(a) * 0.40, -34 + abs(a) * 0.2))]
            b.curve('tail', fan, [9, 9.5, 8.5, 2.5], n=2, part='tail', flat=0.75, near=ta @ ry(a) @ np.array([0, 1, 0]))
    else:
        b.group('tail', k=5, into='body', kin=12, root=tail[0], reach=40)
        b.curve('tail', tail, [15, 13, 8, 1.8], n=2, part='tail', flat=0.68, near=ta @ np.array([0, 1, 0]))
    if fl > 0.3:                              # under this it is only rounder
        b.group('down', k=5, into='body', kin=8, root=c, reach=400)
        _down(b, 'down', c, Rb, r, 'down', (fl - 0.3) * 1.43, 3, skip=lambda u: u[2] > 0.6 and u[1] < 0.35 or abs(u[0]) > 0.8 and u[1] > -0.2 or u[1] < -0.7)

    # --- wings and legs
    tips = {}
    for side, k in ((1, 'l'), (-1, 'r')):
        sh = np.array([side * 45.0 / q ** 0.5, 14.0 * q, 16.0])
        tips[k] = _wing(b, 'wing-' + k, side, c, sh, Rb, p['w%ss' % k], p['w%sr' % k], p['w%sw' % k], 26.0 * p['wfront'])
    feet = {}
    F = ry(p['fyaw'])
    for side, k in ((1, 'l'), (-1, 'r')):
        f = np.array([p['x'], 0, p['z']]) + F @ np.array([side * p[k + 'o'], p[k + 'u'], p[k + 'a']])
        up = min(1.0, max(0.0, (p[k + 'u'] - 30) / 30))              # brought up to scratch, the leg comes round the outside of the body
        hip = np.array([side * 0.36, -0.62, 0.05]) * (1 - up) + np.array([side * 0.86, -0.72, 0.02]) * up
        _foot(b, 'foot-' + k, f, p['fyaw'] - side * 12 + (p['lt'] if k == 'l' else 0), p[k + 'p'], c + Rb @ (hip * r))
        feet[k] = f

    # --- head, tuft and beak
    b.group('head', k=6)
    b.egg('head', head, rh, Rh, part='skull')
    if fl > 0.55:                             # the head only puffs when all of it does
        b.group('down-head', k=5, into='head', kin=8, root=head, reach=400)
        _down(b, 'down-head', head, Rh, rh, 'down', (fl - 0.55) * 1.5, 1, skip=lambda u: u[2] > 0.5)
    top = head + Rh @ np.array([0, 0.965 * rh[1], 0])               # three feathers, blown by whatever the head has just done
    e1, e2 = Rh @ rz(-p['ts'] * 0.5) @ rx(-p['tf'] * 0.5), Rh @ rz(-p['ts']) @ rx(-p['tf'])
    for i, (mid, tip) in enumerate((((-16, 9, 7), (-17, 27, 13)), ((16, 9, -7), (17, 27, -13)), ((-5, 15, -1), (3, 37, -2)))):    # as they are drawn today, and one behind another so that they are three from the side too
        mid, tip = np.array(mid, float) * (1, 1, p['light']), np.array(tip, float) * (1, 1, p['light'])      # turned about, it is its own mirror image
        q1 = top + e1 @ mid
        g = 'tuft%d' % i
        b.group(g, k=2)
        b.curve(g, [top + Rh @ np.array([mid[0] * 0.25, -7, 0]), q1, q1 + e2 @ (tip - mid)], [2.2, 3.9, 0.7], n=3, part='tuft', flat=0.75, near=Rh @ np.array([0, 0, 1]))
    o = p['beak']
    hy0, zf = -22.0, 65.0 * hq ** -0.5
    bk = lambda v: head + Rh @ np.asarray(v, float)
    wide = max(0.0, o - 1)                                            # a yawn: the jaw itself comes down
    low, up = rx(26 * o - 14 * wide), rx(-9 * o)
    b.group('beak', k=2)
    if o > 0.03:
        b.group('mouth', k=2)
        b.chain('mouth', [bk((0, hy0 - 3, zf - 6)), bk((0, hy0 - 4 - 4 * o - 3 * wide, zf + 8 - 2 * wide))], [10.5, 8.0 + wide], part='mouth', flat=0.25 + 0.5 * o, near=Rh @ np.array([0, 1, 0]))
    b.chain('beak', [bk(np.array([0, hy0 - 6 - 13 * wide, zf - 4 + 4 * wide]) + low @ np.array(v, float)) for v in ((0, -1, 0), (0, -2, 9), (0, -1.5, 17))], [9.5, 7.5, 4.0],
            part='beak-low', flat=0.62, near=Rh @ low @ np.array([0, 1, 0]))
    b.group('beak-top', k=2)
    b.chain('beak-top', [bk(np.array([0, hy0, zf - 4]) + up @ np.array(v, float)) for v in ((0, 1, 0), (0, 0, 11), (0, -1.5, 20))], [12.5, 9.5, 5.0],
            part='beak', flat=0.64, near=Rh @ up @ np.array([0, 1, 0]))
    b.puffs(p['puff'])
    b.stars(head + np.array([0, rh[1] + 13, 0]), 52, p['stars'], p['starp'])
    b.puffs(p['drops'], 'drop')

    H, R, at = b.at(head), b.turn(Rh), b.at
    hap = p['happy'] > 0.5
    lid = 1.0 if hap else shut(p['eyes'])
    s.face = K.Face(H, R, rh, (30.4, -1.3, 14.0, 17.0), blush=(48.0, -28.0, 14.0, 8.2), lid=(lid, lid), shut='up' if hap else 'down',
                    wide=1 + 0.35 * max(0.0, p['eyes'] - 1), look=(-p['lx'], p['ly']), light=1 if p['light'] > 0 else -1)
    s.record = dict(head=(H, rh, R), body=at(c), feet={k: (at(v), p['wall'] % 90 == 0 and p[k + 'u'] < 0.5 and abs(p[k + 'p']) < 12) for k, v in feet.items()}, bones=dict(tail=[at(v) for v in tail]),
                    anchors=dict(mouth=at(bk((0, hy0 - 2, zf + 18))), paw=at(tips['l']), scruff=at(c + Rb @ np.array([0, r[1] * 0.8, -20])), tail=at(tail[-1]),
                                 seat=at(head + Rh @ np.array([0, rh[1], 0]))),
                    neck=(at(head + (c - head) / np.linalg.norm(c - head) * (rh[1] - 5)), b.turn(ry(p['yaw']) @ rx(0.35 * p['pitch'])), 36.0), chest=(at(c + Rb @ np.array([0, 6, r[2] * 0.94])), b.turn(Rb), 30.0))
    return s


def belly(q):
    """The pale front of it, on the resting body."""
    u = q / BODY
    return (u[:, 2] > 0) & ((u[:, 0] / 0.60) ** 2 + ((u[:, 1] + 0.62) / 0.62) ** 2 < 1)


def _look(coat, wing, pale, beak, low, mouth='#D9776F'):
    return K.Look(coat, {'wing': wing, 'foot': beak, 'beak': beak, 'beak-low': low, 'mouth': mouth, 'puff': '#F6F2EC', 'star': '#FFF2B8', 'drop': '#9ED4EE'}, [(pale, ('body',), belly)])


LOOKS = dict(common=_look('#FFE07A', '#F9C94E', '#FFF4CC', '#F7A04A', '#EE9140'), brown=_look('#C49A63', '#A87E4C', '#F3E2B8', '#F7A04A', '#EE9140'),
             cygnet=_look('#CFCBD2', '#B7B2BA', '#ECE9EE', '#5E5A62', '#524E56'))
