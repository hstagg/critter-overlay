"""The unicorn's clips (kit_out.py draws them): its gaits, sitting, lying, sleeping, and the small moves it makes sitting.

What the real animal does is in out/unicorn37/study.md. What these keep of it, most important first:
  - Trot is its everyday gait: diagonal pairs, a real float between them, the body bouncing, the head carried still. Walk is
    four even beats, hind then fore on a side, never off the ground, and the head nods. A nodding trot would look lame.
  - Every start begins at the back: the croup sinks, the hind feet come under. It gets up as a horse does, forelegs first,
    then the head is thrown down to swing the rump up; it goes down knees first, a pause, then the rump.
  - The body stops first and the hair last. Mane, forelock and tail are on springs (`hair`), driven by how the pose moves.
"""
import functools
import math

import numpy as np

import kit as K
from kit import rot, v3
from kit_act import act, add, blink, both, bump, hold, wave
from scene_parts import faced
from kit_out import Clip, keyed
from unicorn_model import LOOKS, SIT, STAND, model
from unicorn_poses import AIR, HELD, LOAF, NAP, REAR, STRETCH, WALL

SPECIES, USES = 'unicorn', ('unicorn_model', 'unicorn_poses', 'unicorn_clips', 'kit_act', 'scene_parts', 'unicorn_r3')
POSES = dict(stand=STAND, sit=SIT, loaf=LOAF, nap=NAP, held=HELD, air=AIR, wall=WALL)
TAU, SIN9 = 2 * math.pi, math.sin(math.radians(K.CAM_PITCH))
G = 5454.0                                                               # the game's 1800 px/s2, in units at this size
CLIPS = {}
EARS = dict(ear_l=0.06, ear_r=0.06, ear_wl=0.06, ear_wr=0.06)


# --- hair on springs ------------------------------------------------------------------------------------------------------------
#          hertz, damping, how far it swings for a push, the most it may turn
SPRINGS = dict(t0=(3.6, 0.60, 0.7, 10), t1=(3.0, 0.55, 0.8, 13), t2=(2.4, 0.50, 0.9, 16), t3=(2.0, 0.45, 1.0, 18), mane=(3.2, 0.40, 1.5, 38), lock=(4.0, 0.50, 0.8, 16))


def hair(pose, T, loop=False, path=None):
    """pose(t) with its mane, forelock and tail following what the body and head do. A loop is run round four times first, so
    that it meets itself; anything else starts from rest and has settled by its last frame."""
    @functools.lru_cache(None)
    def run():
        n = max(4, round(T * 120))
        ts = [i * T / n for i in range(n + (0 if loop else 1))]
        dt = T / n
        Q = []
        for t in ts:
            p = pose(t)
            go = path(t) if path else (0.0, 0.0)
            B = rot(p['yaw'])
            root = B @ (v3(p['hip']) + rot(p['hip_w'], p['hip_p']) @ v3(0, 13, -46)) + v3(p['x'] + go[0], p['y'] + go[1], p['z'])
            head = B @ v3(p['head']) + v3(p['x'] + go[0], p['y'] + go[1], p['z']) + rot(p['hyaw'], p['hpitch'], p['hroll']) @ v3(0, 24, -14)
            Q.append(np.concatenate([root, head, [p['yaw']]]))
        Q = np.array(Q)
        end = np.concatenate([path(T) if path else (0.0, 0.0), [0]])
        step = np.array([*end, *end, 0.0])

        def acc():
            a = np.vstack([Q[-1:] - step, Q, Q[:1] + step]) if loop else np.vstack([Q[:1], Q, Q[-1:]])
            v = (a[2:] - 2 * a[1:-1] + a[:-2]) / dt ** 2
            w = np.vstack([v[-2:], v, v[:2]]) if loop else np.vstack([v[:1], v[:1], v, v[-1:], v[-1:]])
            return (w[:-4] + 2 * w[1:-3] + 3 * w[2:-2] + 2 * w[3:-1] + w[4:]) / 9
        A = np.clip(acc(), -9000, 9000)
        keys = [('t%d' % i, 0) for i in range(4)] + [('t%d' % i, 1) for i in range(4)] + [('mane', 0), ('mane', 1), ('lock', 0), ('lock', 1)]
        x, v, out = np.zeros(12), np.zeros(12), []
        w = np.array([TAU * SPRINGS[k][0] for k, _ in keys])
        z, gain, most = (np.array([SPRINGS[k][i] for k, _ in keys]) for i in (1, 2, 3))
        for r in range(4 if loop else 1):
            for a, q in zip(A, Q):
                B = rot(q[6])
                tail, head = B.T @ a[:3], B.T @ a[3:6]
                push = np.array([-tail[1]] * 4 + [-tail[0]] * 4 + [head[2], -a[3], -a[3], -head[1]]) / 60 * 57.3 * gain
                if r == (3 if loop else 0):
                    out.append(most * np.tanh(x / most))
                v = v + (push - w * w * x - 2 * z * w * v) * dt
                x = x + v * dt
        return np.array(out), dt

    def f(t):
        p = dict(pose(t))
        X, dt = run()
        n = len(X)
        u = t / dt
        i = int(u)
        a, b = (X[i % n], X[(i + 1) % n]) if loop else (X[min(i, n - 1)], X[min(i + 1, n - 1)])
        h = a + (b - a) * (u - i)
        if not loop:
            h = h * float(K.ease((T - t) / 0.22))
        v, s = h[:4], h[4:8]
        j = lambda q: (0.0, 0.5 * q[0], 0.5 * q[0], 0.5 * q[1], 0.5 * q[1], 0.5 * q[2], 0.5 * q[2], 0.5 * q[3], 0.5 * q[3])
        p['tlag'], p['tside'] = (tuple(float(m + k) for m, k in zip(p[nm], j(q))) for nm, q in (('tlag', v), ('tside', s)))
        p['mane'] = (p['mane'][0] + float(h[8]), p['mane'][1] + float(h[9]))
        p['mane'] = (p['mane'][0] - 1.1 * float(h[11]), p['mane'][1])     # a bounce swings the curls as well as stretching them
        p['bounce'] = (p['bounce'][0] - 0.16 * math.tanh(0.30 * float(h[11])),)
        p['lock'] = (p['lock'][0] + 0.5 * float(h[10]), p['lock'][1] + 0.6 * float(h[11]))
        return p
    return f


def clip(name, pose, T, a=None, b=None, still=False, to=None, **k):
    (CLIPS if to is None else to)[name] = Clip(faced(name, pose) if still else hair(faced(name, pose), T, k.get('loop', False), k.get('path')), T, a, b, **k)


def but(p, **k):
    return {**p, **k}


def rest(pose, *more):
    return lambda t: add(dict(pose), both(*more)(t))


def seat(keys, over=None, lag=None):
    """Poses at times, each laid over the one before, its hooves wherever the pose puts them."""
    full, cur = [], {}
    for t, d in keys:
        cur = {**cur, **d}
        full.append((t, cur))
    body = keyed(full, EARS if lag is None else lag)
    return (lambda t: add(body(t), over(t))) if over else body


def mirror(p):
    """The same pose facing the other way."""
    q = dict(p)
    for k in ('yaw', 'hyaw', 'hroll', 'lean', 'x', 'hip_w', 'chest_w', 'part', 'light'):
        q[k] = -p[k]
    for k in ('hip', 'chest', 'head'):
        q[k] = (-p[k][0], *p[k][1:])
    q['tail'], q['tside'], q['mane'], q['lock'] = (p['tail'][0], -p['tail'][1]), tuple(-v for v in p['tside']), (p['mane'][0], -p['mane'][1]), (-p['lock'][0], p['lock'][1])
    q['look'] = (-p['look'][0], p['look'][1])
    for a, b in (('fl', 'fr'), ('bl', 'br')):
        for m, n in ((a, b), (b, a)):
            q[m] = (-p[n][0], *p[n][1:])
            q[m + '_p'], q[m + '_w'] = p[n + '_p'], p[n + '_w']
    for a in ('ear_%s', 'ear_w%s', 'lid_%s'):
        q[a % 'l'], q[a % 'r'] = p[a % 'r'], p[a % 'l']
    return q


# --- resting ------------------------------------------------------------------------------------------------------------------------
def breathe(T, amt=1.6, head=2.8, up=0.42):
    def curve(u):
        u %= 1.0
        return 0.5 - 0.5 * math.cos(math.pi * (u / up if u < up else 1 + (u - up) / (1 - up)))
    z = curve(-0.05)

    def f(t):
        v, w = curve(t / T), curve(t / T - 0.05) - z
        return dict(breath=v * amt, chest=(0, 0.8 * v * amt, 0), head=(0, head * w * amt, 0))
    return f


def sway(T, a=4.5, n=1):
    """The tail's tip drifting, and the glint."""
    s0 = [math.sin(-0.35 * i) for i in range(9)]
    return lambda t: dict(tside=tuple(a * (i / 4) * (math.sin(TAU * n * t / T - 0.35 * i) - s0[i]) for i in range(9)), mane=(3.0 * math.sin(TAU * t / T), 1.5 * math.sin(TAU * t / T)), twinkle=t / T % 1.0)


def flick(t, a=0.5, b=1.7, amt=15.0):
    """One lazy flick of the tail, its tip a beat late."""
    return dict(tside=tuple(amt * i / 8 * wave(t, a + 0.03 * i, b, 1.5, 0.3) for i in range(9)))


clip('stand-rest', rest(STAND, breathe(3.4), sway(3.4), blink(2.0), flick, lambda t: dict(ear_r=-22 * bump(t, 2.7, 2.95), ear_l=-14 * bump(t, 0.45, 0.7), hip=(0, -2.0 * hold(t, 0.4, 3.1, 0.5), 0), hip_p=-1.5 * hold(t, 0.4, 3.1, 0.5))),
     3.4, 'stand', 'stand', still=True, loop=True, fps=7.5, fast=[(0.45, 1.75, 15), (1.9, 2.1, 15), (2.7, 2.95, 15)])
clip('sit-rest', rest(SIT, breathe(3.4, 1.6, 3.2), sway(3.4, 2.5), blink(2.4), lambda t: dict(ear_l=-22 * bump(t, 0.9, 1.15))), 3.4, 'sit', 'sit', still=True, loop=True, fps=7.5, fast=[(0.9, 1.15, 15), (2.3, 2.5, 15)])
clip('loaf-rest', rest(LOAF, breathe(4.0, 1.0, 1.4), sway(4.0, 1.5), lambda t: dict(lid_l=0.22 * hold(t, 0.4, 3.6, 0.5), lid_r=0.22 * hold(t, 0.4, 3.6, 0.5), ear_wl=10 * hold(t, 0.4, 3.6, 0.5), ear_wr=10 * hold(t, 0.4, 3.6, 0.5))), 4.0, 'loaf', 'loaf', still=True, loop=True, fps=7.5)
clip('nap', rest(NAP, breathe(3.8, 5.5, 0.6), lambda t: dict(ear_r=-22 * bump(t, 3.07, 3.33), hip=(0, 5.0 * bump(t, 0.0, 3.5), 0), lock=(0, 2.5 * bump(t, 1.6, 3.6)), twinkle=t / 3.8 % 1.0)), 3.8, 'nap', 'nap', still=True, loop=True, fps=7.5, fast=[(3.07, 3.4, 15)])

# --- gaits ------------------------------------------------------------------------------------------------------------------------------
# One hoof over a stride: (phase, ahead of home, up at the front, up at the back, toe). On the ground it goes back at the ground's speed.
TROT = dict(T=0.6, stride=90.0, duty=0.36, land=dict(br=0.0, fl=0.0, bl=0.5, fr=0.5), reach=16.2, wide=9.5,
            swing=[(0.36, -16.2, 0, 0, 0), (0.42, -18.5, 9, 8, -46), (0.50, -17, 18, 13, -72), (0.58, -9, 25, 17, -84), (0.67, 1, 28, 18, -76), (0.75, 11, 23, 14, -44), (0.83, 18.5, 16, 11, -8), (0.92, 21, 10, 9, 10), (1.0, 16.2, 0, 0, 0)])
STEP = dict(T=1.0, stride=0.0, duty=0.52, land=dict(br=0.0, fl=0.0, bl=0.5, fr=0.5), reach=0.0, wide=10.5,                   # on the spot, knees high
            swing=[(0.52, 0, 0, 0, 0), (0.58, -3, 5, 3, -40), (0.66, -1, 17, 9, -78), (0.75, 4, 26, 14, -84), (0.84, 6, 21, 11, -48), (0.93, 3, 8, 4, -8), (1.0, 0, 0, 0, 0)])
WALK = dict(T=0.9, stride=58.0, duty=0.62, land=dict(br=0.0, fr=0.25, bl=0.5, fl=0.75), reach=18.0, wide=9.5,
            swing=[(0.62, -18.0, 0, 0, 0), (0.67, -20.5, 3, 2.5, -30), (0.75, -13, 10, 8, -48), (0.83, 5, 10, 7, -26), (0.92, 20, 4, 3, 10), (1.0, 18.0, 0, 0, 0)])


@functools.lru_cache(None)
def _swing(name):
    g = dict(trot=TROT, walk=WALK, step=STEP)[name]
    T, V = np.array([k[0] for k in g['swing']]), np.array([k[1:] for k in g['swing']], float)
    m = np.zeros_like(V)
    m[1:-1] = (V[2:] - V[:-2]) / (T[2:] - T[:-2])[:, None]
    m[0, 0] = m[-1, 0] = -g['stride']                                    # it leaves and meets the ground at the ground's own speed
    m[1:-1, 1:3] = np.where((V[2:, 1:3] - V[1:-1, 1:3]) * (V[1:-1, 1:3] - V[:-2, 1:3]) > 0, m[1:-1, 1:3], 0)
    m[0, 1:3], m[-1, 1:3] = V[1, 1:3] / (T[1] - T[0]) * 0.5, -V[-2, 1:3] / (T[-1] - T[-2])
    return T, V, m


def hoof(name, g, n, f):
    q = (f - g['land'][n]) % 1.0
    front, sd = n[0] == 'f', 1 if n[1] == 'l' else -1
    home = 34.0 if front else -32.0
    if q < g['duty']:
        return (sd * g['wide'], 0.0, home + g['reach'] - g['stride'] * q), 0.0
    T, V, m = _swing(name)
    i = min(int(np.searchsorted(T, q, 'right')) - 1, len(T) - 2)
    h = T[i + 1] - T[i]
    x = (q - T[i]) / h
    z, yf, yb, toe = (1 + 2 * x) * (1 - x) ** 2 * V[i] + x * (1 - x) ** 2 * h * m[i] + x * x * (3 - 2 * x) * V[i + 1] + x * x * (x - 1) * h * m[i + 1]
    return (sd * g['wide'], max(0.0, float(yf if front else yb)), home + float(z)), float(toe)


def trot(t, yaw=90.0, hyaw=34.0):
    f = t / TROT['T'] % 1.0
    p = but(STAND, yaw=yaw, hyaw=hyaw)
    for n in ('fl', 'fr', 'bl', 'br'):
        p[n], p[n + '_p'] = hoof('trot', TROT, n, f)
    c = lambda n, ph: math.cos(TAU * n * (f - ph))
    y = 6.0 * c(2, 0.43) - 1.0 * c(4, 0.43) + 0.5                                                  # highest in the float, lowest over the working pair
    r = c(1, 0.18)
    p['hip'], p['chest'] = (0.8 * r, 61 + y, -27), (-0.8 * r, 63 + y, 26)
    p['hip_p'] = p['chest_p'] = 1.0
    p['hip_w'], p['chest_w'], p['lean'] = 2.5 * r, -2.5 * r, 1.0 * r
    p['head'], p['hpitch'] = (0, 140.5 + 0.85 * y + 0.8 * c(2, 0.52), 58), 8 + 1.6 * c(2, 0.52)
    p['ear_l'] = p['ear_r'] = 7 + 3 * c(2, 0.52)
    p['tail'], p['mane'], p['happy'], p['twinkle'] = (56.0, 2.0 * r), (9.0, 0.0), 0.0, f
    return p


def walk(t, yaw=90.0, hyaw=34.0):
    f = t / WALK['T'] % 1.0
    p = but(STAND, yaw=yaw, hyaw=hyaw)
    for n in ('fl', 'fr', 'bl', 'br'):
        p[n], p[n + '_p'] = hoof('walk', WALK, n, f)
    c = lambda n, ph: math.cos(TAU * n * (f - ph))
    up, r = c(2, 0.06), c(1, 0.31)                                       # the withers rise over a single foreleg; the croup a quarter later
    p['hip'], p['chest'] = (1.2 * r, 61 - 1.5 * up, -27), (1.0 * c(1, 0.56), 62 + 1.5 * up, 26)
    p['hip_p'] = p['chest_p'] = 1.6 * up
    p['hip_w'], p['chest_w'], p['lean'] = 3.0 * c(1, 0.0), 2.0 * c(1, 0.25), -1.4 * r
    p['head'], p['hpitch'] = (0, 131.5 - 1.1 * c(2, 0.08), 62.5 + 1.2 * c(2, 0.02)), 1 - 2.2 * c(2, 0.10)
    p['ear_l'], p['ear_r'] = 3 * c(2, 0.2), 3 * c(2, 0.24)
    p['tail'], p['twinkle'] = (46.0, 5.0 * c(1, 0.4)), f
    return p


def going(yaw, speed):
    a = math.radians(yaw)
    return lambda t: (speed * t * math.sin(a), -speed * t * math.cos(a) * SIN9)


VT, VW = TROT['stride'] / TROT['T'], WALK['stride'] / WALK['T']          # 50 px/s, the middle of the game's range, and 21
for nm, yw, hy in (('', 90, 34), ('-threequarter', 45, 22), ('-towards', 0, 0), ('-away', 180, 180), ('-away-threequarter', 135, 150)):
    clip('trot' + nm, lambda t, yw=yw, hy=hy: trot(t, float(yw), float(hy)), TROT['T'], loop=True, fps=30, path=going(yw, VT))
    clip('walk' + nm, lambda t, yw=yw, hy=hy: walk(t, float(yw), float(hy)), WALK['T'], loop=True, fps=30, path=going(yw, VW))
POSES['trot'], POSES['walk'] = CLIPS['trot'].pose(0), CLIPS['walk'].pose(0)
T0, W0 = trot(0), walk(0)


def into(f, to, T, r=0.25):
    """The hair of a clip that ends in a gait comes round to that gait's own by the end."""
    def g(t):
        p, k = dict(f(t)), float(K.ease((t - T + r) / r))
        for n in ('tlag', 'tside', 'mane', 'lock', 'bounce'):
            p[n] = tuple(a + (b - a) * k for a, b in zip(p[n], to[n]))
        return p
    return g


def out_of(f, start, r=0.35):
    """And one that begins in a gait begins with that gait's hair."""
    def g(t):
        p, k = dict(f(t)), float(1 - K.ease(t / r))
        for n in ('tlag', 'tside', 'mane', 'lock', 'bounce'):
            p[n] = tuple(a + (b - z) * k for a, b, z in zip(p[n], start[n], STAND[n] if n != 'mane' else (9.0 if start is POSES['trot'] else 0.0, 0.0)))
        return p
    return g


def joined(name, pose, T, a, b, path, **k):
    f = hair(pose, T, False, path)
    f = into(f, POSES[b], T) if b in ('trot', 'walk') else f
    f = out_of(f, POSES[a]) if a in ('trot', 'walk') else f
    CLIPS[name] = Clip(f, T, a, b, path=path, **k)


_up = lambda V, T: (lambda t: (V * t * t / (2 * T), 0))
_down = lambda V, T: (lambda t: (V * (min(t, T) - min(t, T) ** 2 / (2 * T)), 0))
joined('trot-start', act(0.6, [(0, STAND), (0.16, dict(hip=(0, 55, -26), hip_p=5.0, chest=(0, 63, 24), chest_p=5.0, head=(0, 139, 55), hpitch=9.0, ear_l=10.0, ear_r=10.0, tail=(50.0, 0.0))),
                               (0.38, dict(hip=(0, 62, -28), hip_p=3.0, chest=(0, 66, 27), chest_p=4.0, head=(0, 141, 61), hpitch=6.0)), (0.6, T0)],
                         dict(fl=[(0.20, 0.60, 15)], br=[(0.20, 0.60, 10)], fr=[(0.40, 0.60, 3)], bl=[(0.42, 0.60, 3)]), path=_up(VT, 0.6)), 0.6, 'stand', 'trot', _up(VT, 0.6), fps=30)
joined('trot-stop', act(0.9, [(0, T0), (0.16, dict(hip=(0, 55, -23), hip_p=6.0, chest=(0, 62, 24), chest_p=6.0, head=(0, 139, 53), hpitch=9.0, tail=(50.0, 0.0), mane=(0.0, 0.0))),
                              (0.42, dict(hip=(0, 61, -27), hip_p=-2.5, chest=(0, 59, 28), chest_p=-3.0, head=(0, 129, 65), hpitch=0.0, ear_l=8.0, ear_r=8.0)), (0.64, dict(hip=(0, 61.5, -27), hip_p=0.5, chest=(0, 63, 26), chest_p=1.0, head=(0, 137, 59), hpitch=5.0, tail=(36.0, 0.0))), (0.9, STAND)],
                        dict(bl=[(0.02, 0.20, 8)], fr=[(0.02, 0.24, 11)], br=[(0.24, 0.42, 6)], fl=[(0.24, 0.46, 9)]), path=_down(VT, 0.5)), 0.9, 'trot', 'stand', _down(VT, 0.5), fps=30)
joined('walk-start', act(0.7, [(0, STAND), (0.22, dict(head=(0, 129, 63), hpitch=0.0, hip=(0, 59.5, -27))), (0.7, W0)],
                         dict(br=[(0.18, 0.70, 8)], fr=[(0.36, 0.70, 6)], bl=[(0.55, 0.70, 2)], fl=[(0.52, 0.70, 3)]), path=_up(VW, 0.7)), 0.7, 'stand', 'walk', _up(VW, 0.7), fps=30)
joined('walk-stop', act(0.95, [(0, W0), (0.40, dict(head=(0, 129, 64), hpitch=0.0, hip=(0, 61, -27), hip_p=-1.0, chest=(0, 61, 27), chest_p=-1.0)), (0.68, dict(head=(0, 136, 60), hpitch=5.0)), (0.95, STAND)],
                        dict(fl=[(0.0, 0.27, 7)], bl=[(0.13, 0.40, 6)], fr=[(0.29, 0.54, 6)], br=[(0.43, 0.65, 5)]), path=_down(VW, 0.60)), 0.95, 'walk', 'stand', _down(VW, 0.60), fps=30)

# --- turning: about its front hooves, the face swinging past us while the hindquarters walk round behind ---------------------------------------------
BACK = mirror(STAND)
POSES['back'] = BACK
def after(t, t0, T, f=2.3, d=4.5):
    """What swings on when the body has stopped."""
    return math.sin(TAU * f * (t - t0)) * math.exp(-d * (t - t0)) * float(K.ease((T - t) / 0.2)) if t > t0 else 0.0


clip('turn', act(1.45, [(0, STAND), (0.14, dict(hyaw=18.0, look=(-3.0, 0.0), head=(3, 131, 58), hip=(0, 59, -27), ear_l=9.0, ear_r=9.0)),
                        (0.34, dict(yaw=62.0, hyaw=4.0, chest_w=-12.0, hip_w=5.0, lean=2.5, hip=(3, 60, -27), chest=(3, 62, 26), head=(9, 134, 54), fl=(12, 0, 34), fr=(-14, 0, 31), bl=(13, 0, -36), br=(-13, 0, -34))),
                        (0.51, dict(yaw=8.0, hyaw=-14.0, chest_w=-14.0, hip_w=8.0, lean=0.0, hip=(1, 62, -27), chest=(0, 63, 26), head=(7, 138, 52), fl=(18, 0, 35), fr=(-18, 0, 32), bl=(25, 0, -34), br=(-25, 0, -32))),
                        (0.70, dict(yaw=-50.0, hyaw=-31.0, chest_w=-10.0, hip_w=8.0, lean=-2.5, look=(0.0, 0.0), hip=(-2, 60, -27), chest=(0, 61.5, 26), head=(2, 134, 57))),
                        (0.92, dict(yaw=-85.0, hyaw=-37.0, chest_w=1.0, hip_w=-2.0, lean=1.0, hip=(0, 60, -27), chest=(0, 60.5, 26), head=(-1, 132, 61))), (1.2, BACK), (1.45, BACK)],
                 dict(br=[(0.10, 0.27, 8), (0.50, 0.64, 8), (0.87, 1.02, 5)], bl=[(0.28, 0.42, 8), (0.64, 0.84, 8)], fr=[(0.16, 0.30, 8), (0.39, 0.53, 9), (0.63, 0.78, 7)], fl=[(0.32, 0.46, 9), (0.70, 0.88, 8)]), lag=EARS,
                 over=both(blink(0.46, d=0.2), lambda t: dict(mane=(0.0, 15 * after(t, 0.80, 1.45)), tlag=tuple(4.5 * after(t, 0.84 + 0.015 * i, 1.45) for i in range(9)), tside=tuple(5.0 * after(t, 0.84 + 0.015 * i, 1.45) for i in range(9))))),
     1.45, 'stand', 'back', fps=30)
CLIPS['turn'].pose = (lambda f: lambda t: but(f(t), light=1 if t < 0.46 else -1, part=1 - 2 * float(K.ease((t - 0.39) / 0.13))))(CLIPS['turn'].pose)      # the light and the forelock change sides while the eyes are shut

# --- sitting, and getting up: the head goes down to throw the rump up --------------------------------------------------------------------------------
clip('sit-down', act(1.4, [
    (0, STAND), (0.18, dict(hyaw=24.0, head=(0, 123, 63), hpitch=-4.0, hip=(0, 59, -31), chest=(0, 60, 24), tail=(30.0, 12.0))),
    (0.42, dict(yaw=62.0, hyaw=18.0, hip=(0, 50, -33), hip_p=20.0, chest=(0, 65, 21), chest_p=16.0, head=(0, 129, 53), hpitch=2.0, bl=(17, 0, -16), br=(-17, 0, -12), tail=(18.0, 26.0), ear_wl=8.0, ear_wr=8.0)),
    (0.62, dict(yaw=46.0, hyaw=13.0, hip=(0, 31, -31), hip_p=34.0, chest=(0, 65, 16), chest_p=35.0, head=(0, 128, 42), hpitch=3.0, fat=1.06, fl=(12, 0, 34), fr=(-12, 0, 33), bl=(26, 0, -3), br=(-26, 0, 0), bl_w=10.0, br_w=10.0, tail=(12.0, 36.0))),      # its rump first
    (0.72, dict(yaw=38.0, hyaw=10.0, hip=(0, 33, -29), chest=(0, 61, 17), head=(0, 116, 45), hpitch=-6.0, fat=1.05, lid_l=1.0, lid_r=1.0, ear_l=-10.0, ear_r=-10.0, tail=(16.0, 42.0))),      # and its head after it
    (0.98, dict(yaw=10.0, hyaw=3.0, hip=(0, 37, -26), hip_p=36.0, chest=(0, 70, 14), chest_p=40.0, head=(0, 135, 33), hpitch=7.0, fat=1.0, lid_l=0.0, lid_r=0.0, bl=(32, 0, 4), br=(-32, 0, 5), ear_l=6.0, ear_r=6.0, tail=(4.0, 50.0))),
    (1.14, but(SIT, chest=(0, 71, 13), head=(0, 137, 32), hpitch=8.0, tail=(-8.0, 52.0))), (1.4, SIT)],
    dict(br=[(0.12, 0.32, 7), (0.40, 0.58, 5), (0.78, 0.94, 3)], bl=[(0.24, 0.42, 7), (0.46, 0.62, 5), (0.84, 1.0, 3)], fr=[(0.66, 0.82, 7), (0.96, 1.08, 4)], fl=[(0.78, 0.94, 7), (1.04, 1.16, 4)]), lag=EARS, over=blink(0.45, d=0.2)), 1.4, 'stand', 'sit', fps=30)
clip('stand-up', act(1.1, [
    (0, SIT), (0.18, dict(chest=(0, 71, 12), head=(0, 139, 28), hpitch=11.0, hyaw=10.0, ear_l=8.0, ear_r=8.0)),
    (0.42, dict(yaw=36.0, hyaw=16.0, hip=(0, 44, -20), hip_p=16.0, chest=(0, 58, 22), chest_p=10.0, head=(0, 100, 60), hpitch=-14.0, tail=(20.0, 30.0), fl=(12, 0, 34), fr=(-12, 0, 36), bl=(22, 0, -8), br=(-22, 0, -4))),
    (0.60, dict(yaw=62.0, hyaw=26.0, hip=(0, 66, -27), hip_p=-7.0, chest=(0, 57, 25), chest_p=-7.0, head=(0, 112, 64), hpitch=-6.0, tail=(54.0, 10.0), bl=(14, 0, -32), br=(-14, 0, -28), bl_w=4.0, br_w=4.0)),
    (0.82, but(STAND, hip=(0, 60, -27), chest=(0, 64, 25), head=(0, 139, 57), hpitch=8.0)), (1.1, STAND)],
    dict(br=[(0.24, 0.40, 5), (0.44, 0.60, 6), (0.70, 0.86, 5)], bl=[(0.30, 0.46, 5), (0.50, 0.66, 6), (0.78, 0.94, 5)], fr=[(0.34, 0.50, 6), (0.62, 0.78, 6)], fl=[(0.46, 0.62, 6), (0.72, 0.88, 6)]), lag=EARS), 1.1, 'sit', 'stand', fps=30)

# --- down, asleep, awake, up ------------------------------------------------------------------------------------------------------------------------------
clip('lie-down', act(1.5, [
    (0, SIT), (0.22, dict(head=(0, 118, 46), hpitch=-8.0, look=(0.0, -2.0), chest=(0, 66, 16))),
    (0.52, dict(yaw=26.0, hyaw=8.0, hip=(0, 34, -26), hip_p=18.0, chest=(0, 50, 20), chest_p=12.0, head=(0, 110, 50), hpitch=-4.0, look=(0.0, 0.0), fr=(-15, 3, 26), fr_p=-70.0, fl=(12, 0, 38), bl=(28, 0, 2), br=(-28, 0, -2), tail=(0.0, 26.0))),
    (0.86, dict(yaw=50.0, hyaw=18.0, hip=(0, 29, -28), hip_p=6.0, chest=(0, 33, 24), chest_p=4.0, head=(0, 100, 57), hpitch=0.0, fl=(15, 3, 30), fl_p=-70.0, bl=(25, 1, -4), br=(-25, 1, -8), tail=(4.0, 6.0))),
    (1.06, but(LOAF, hip=(0, 26, -28), chest=(0, 25.5, 25), head=(0, 93, 60), hpitch=-1.0, fat=1.07, lid_l=0.7, lid_r=0.7, ear_l=-8.0, ear_r=-8.0, tail=(6.0, -8.0))), (1.26, but(LOAF, tail=(6.0, -16.0), chest=(0, 30.5, 25), head=(0, 105, 57), hpitch=6.0)), (1.5, LOAF)],
    dict(fr=[(0.24, 0.52, 9), (0.86, 1.06, 1)], fl=[(0.50, 0.82, 9), (0.90, 1.06, 1)], br=[(0.30, 0.52, 3), (0.62, 0.86, 3)], bl=[(0.36, 0.52, 3), (0.70, 0.90, 3)]), lag=EARS), 1.5, 'sit', 'loaf', fps=30)
clip('loaf-up', act(1.4, [
    (0, LOAF), (0.20, dict(head=(0, 110, 54), hpitch=11.0, ear_l=10.0, ear_r=10.0)),
    (0.48, dict(yaw=52.0, hyaw=18.0, chest=(0, 42, 22), chest_p=16.0, hip=(0, 29, -27), hip_p=8.0, head=(0, 114, 48), fr=(-13, 0, 46), fr_p=0.0, tail=(0.0, 0.0))),
    (0.78, dict(yaw=28.0, hyaw=9.0, chest=(0, 58, 18), chest_p=30.0, hip=(0, 33, -26), hip_p=24.0, head=(0, 124, 42), hpitch=6.0, fl=(13, 0, 42), fl_p=0.0, bl=(29, 0, 0), br=(-29, 0, 2), bl_p=0.0, br_p=0.0, tail=(-2.0, 30.0))),
    (1.08, but(SIT, chest=(0, 72, 13), head=(0, 139, 30), hpitch=11.0)), (1.4, SIT)],
    dict(fr=[(0.14, 0.44, 12), (0.82, 1.0, 5)], fl=[(0.46, 0.74, 12), (0.94, 1.12, 5)], br=[(0.52, 0.76, 4), (0.86, 1.04, 4)], bl=[(0.60, 0.78, 4), (0.98, 1.14, 4)]), lag=EARS), 1.4, 'loaf', 'sit', fps=30)
clip('fall-asleep', seat([
    (0, LOAF), (0.5, dict(head=(0, 84, 65), hpitch=-4.0, lid_l=0.5, lid_r=0.5, ear_wl=14.0, ear_wr=14.0)), (0.78, dict(head=(0, 72, 70), hpitch=-9.0, lid_l=0.85, lid_r=0.85)),
    (0.96, dict(head=(0, 90, 62), hpitch=5.0, lid_l=0.1, lid_r=0.1, ear_l=8.0, ear_r=8.0)), (1.25, dict(head=(0, 87, 63), hpitch=2.0, lid_l=0.5, lid_r=0.5, ear_l=0.0, ear_r=0.0)), (1.40, dict(fl=(22, 8, 64), fl_p=-34.0)), (1.56, dict(fl=NAP['fl'], fl_p=0.0, fl_w=8.0, fr=(-22, 8, 62), fr_p=-34.0, head=(0, 83, 68))), (1.74, dict(fr=NAP['fr'], fr_p=0.0, fr_w=8.0)),
    (2.06, but(NAP, head=(0, 61.5, 76))), (2.5, NAP)]), 2.5, 'loaf', 'nap', fps=30)      # it puts its front legs out, one and then the other, and its chin down on them
clip('wake', seat([
    (0, NAP), (0.28, dict(ear_r=8.0, ear_wr=4.0)), (0.55, dict(head=(0, 74, 72), hpitch=3.0, hroll=3.0)), (0.75, dict(ear_l=6.0, ear_wl=4.0)),
    (0.86, dict(fr=(-22, 9, 62), fr_p=-36.0, head=(0, 90, 64))), (1.02, dict(fr=LOAF['fr'], fr_p=LOAF['fr_p'], fr_w=LOAF['fr_w'], fl=(22, 9, 64), fl_p=-36.0)), (1.18, dict(fl=LOAF['fl'], fl_p=LOAF['fl_p'], fl_w=LOAF['fl_w'], head=(0, 106, 55), hpitch=12.0, hroll=0.0, ear_l=10.0, ear_r=10.0, ear_wl=0.0, ear_wr=0.0)), (1.26, {}), (1.40, dict(lid_l=0.2, lid_r=0.2)), (1.56, {}), (1.8, LOAF)]), 1.8, 'nap', 'loaf', fps=30)      # shut until its head is up

# --- small moves, sitting ------------------------------------------------------------------------------------------------------------------------------------
clip('wake_up', seat([
    (0, SIT), (0.22, dict(head=(0, 125, 39), hpitch=-6.0, chest=(0, 66, 15), lid_l=1.0, lid_r=1.0, ear_wl=18.0, ear_wr=18.0)),
    (0.60, dict(chest=(0, 76, 9), chest_p=52.0, hip=(0, 38, -24), head=(0, 147, 18), hpitch=30.0, ear_l=-18.0, ear_r=-18.0, ear_wl=4.0, ear_wr=4.0, breath=2.0, fl=(12, 0, 38), fr=(-12, 0, 38))), (0.98, dict(head=(0, 148, 17), hpitch=32.0)),      # its nose to the sky, its chest out
    (1.22, dict(chest=(0, 66, 16), chest_p=37.0, hip=(0, 36, -25), head=(0, 126, 38), hpitch=-3.0, breath=0.0, ear_l=0.0, ear_r=0.0)), (1.36, {}),
    (1.52, dict(chest=(0, 70, 13), chest_p=41.0, head=(0, 136, 32), hpitch=8.0, lid_l=0.0, lid_r=0.0, ear_l=9.0, ear_r=9.0, ear_wl=0.0, ear_wr=0.0, wide=1.06)), (1.9, SIT)],
    over=lambda t: dict(hroll=7 * wave(t, 1.10, 1.50, 2, 0.3), chest=(0, 0.7 * wave(t, 0.62, 1.0, 4), 0))), 1.9, 'sit', 'sit', fps=30)
clip('yawn', seat([
    (0, SIT), (0.28, dict(head=(0, 129, 37), hpitch=-2.0, lid_l=0.5, lid_r=0.5, ear_wl=10.0, ear_wr=10.0, chest=(0, 66, 15), chest_p=38.0)),
    (0.66, dict(chest=(0, 75, 10), chest_p=48.0, breath=2.4, hip_p=38.0, head=(2, 145, 21), hpitch=22.0, mouth=0.6, lid_l=1.0, lid_r=1.0, ear_l=-22.0, ear_r=-22.0, fr=(-12, 0, 41), tail=(0.0, 44.0))),
    (0.88, dict(hpitch=27.0, hroll=5.0, mouth=1.0)), (1.14, dict(hpitch=25.0, hroll=-6.0, mouth=0.9)),
    (1.42, dict(hpitch=2.0, hroll=0.0, mouth=0.1, head=(0, 127, 37), chest=(0, 65, 16), chest_p=36.0, breath=0.0, hip=(0, 35.5, -25), ear_l=0.0, ear_r=0.0, ear_wl=6.0, ear_wr=6.0, tail=(-6.0, 50.0))), (1.56, dict(mouth=0.0, lid_l=0.6, lid_r=0.6)), (2.0, SIT)],
    over=lambda t: dict(mouth=0.18 * bump(t, 1.56, 1.74), fr=(0, 4 * bump(t, 0.40, 0.62) + 4 * bump(t, 1.62, 1.84), 0))), 2.0, 'sit', 'sit', fps=30)
clip('sit_and_look', seat([
    (0, SIT), (0.12, dict(ear_l=14.0, ear_r=14.0, ear_wr=12.0, look=(-3.0, 0.0))), (0.44, dict(hyaw=-34.0, hpitch=7.0, head=(-6, 134, 33), look=(-1.0, 0.0))), (0.62, dict(chest_w=-16.0, chest=(-5, 69.5, 14), hip_w=-5.0, lean=-4.0)), (0.95, dict(ear_l=0.0, ear_wl=14.0)), (1.10, dict(ear_l=14.0, ear_wl=0.0)), (1.25, {}), (1.36, dict(look=(3.0, 0.0), ear_wr=0.0, ear_wl=12.0)),
    (1.58, dict(hyaw=0.0, hpitch=-1.0, head=(0, 129, 36))), (1.92, dict(hyaw=34.0, hpitch=7.0, head=(6, 134, 33), look=(1.0, 0.0))), (2.10, dict(chest_w=16.0, chest=(5, 69.5, 14), hip_w=5.0, lean=4.0)), (2.35, dict(ear_r=0.0, ear_wr=14.0)), (2.5, dict(ear_r=14.0, ear_wr=0.0)), (2.7, {}), (3.3, SIT)], over=both(blink(1.56, 2.96), breathe(1.65, 1.8, 1.0))), 3.3, 'sit', 'sit', fps=30)


def look_at(hy, hp):
    return but(SIT, hyaw=hy, hpitch=5 + hp, look=(hy * 0.05, hp * 0.10), head=(hy * 0.14, 133 + hp * 0.2, 34), chest_w=hy * 0.10, ear_l=10.0, ear_r=10.0)


LOOKS_AT = [(x, y) for y in (16, 0, -16) for x in (-42, -28, -14, 0, 14, 28, 42)]
clip('look_at_cursor', lambda t: look_at(*LOOKS_AT[min(20, round(t * 10))]), 2.0, still=True, fps=10, note='a grid, 7 across and 3 up, not a move')
clip('listen', seat([
    (0, SIT), (0.08, dict(ear_l=2.0)), (0.18, dict(ear_l=24.0, ear_wl=10.0)), (0.34, dict(head=(0, 139, 30), hpitch=9.0, hyaw=12.0, wide=1.07, look=(3.0, 1.0))), (0.46, dict(ear_r=20.0)), (0.62, dict(hroll=9.0)), (1.08, {}),
    (1.24, dict(ear_r=-10.0, ear_wr=14.0, look=(0.0, 0.0))), (1.6, SIT)], over=both(blink(1.26), lambda t: dict(ear_l=9 * wave(t, 0.62, 1.06, 2, 0.2)))), 1.6, 'sit', 'sit', fps=30)


def swish(t):
    """Up off the floor and over, and down with a slap; then a smaller one. The tip comes a tenth of a second behind the root."""
    def at(u):
        ks = ((0.0, 0), (0.10, -5), (0.34, 39), (0.48, 40), (0.64, -4), (0.72, 5), (0.78, 0), (0.98, 36), (1.06, 37), (1.20, -3), (1.27, 2), (1.34, 0))
        if u <= 0 or u >= 1.34:
            return 0.0
        i = next(j for j in range(len(ks) - 1) if ks[j + 1][0] >= u)
        (a, x), (b, y) = ks[i], ks[i + 1]
        return x + (y - x) * float(K.ease((u - a) / (b - a)))
    v = at(t)
    s = [at(t - 0.018 * i) for i in range(9)]
    up = [s[i] - (s[i - 1] if i else v) for i in range(9)]
    plume = tuple(b * max(0.0, s[i]) / 60.0 for i, b in enumerate((0, 14, 24, 26, 26, 20, 8, 0, 0)))      # its own droop undone: it stands up like a plume, not folded behind it
    return dict(tail=(v, 0.25 * v), tlag=tuple(0.9 * q + b for q, b in zip(up, plume)), tside=tuple(0.5 * q for q in up), hip=(-0.06 * v, 0, 0), hip_w=-0.10 * v, lean=-0.05 * v, hyaw=16 * hold(t, 0.10, 1.2, 0.2, 0.3), look=(2.5 * hold(t, 0.04, 1.2, 0.1), 0.0))


clip('tail_swish', lambda t: add(dict(SIT), swish(t)), 1.5, 'sit', 'sit', still=True, fps=30)
clip('sneeze', seat([
    (0, SIT), (0.24, dict(head=(0, 137, 31), hpitch=12.0, lid_l=0.5, lid_r=0.5)), (0.48, dict(head=(0, 145, 21), hpitch=26.0, lid_l=1.0, lid_r=1.0, mouth=0.35, ear_l=-20.0, ear_r=-20.0, chest=(0, 75, 9), chest_p=49.0, breath=2.2, hip_p=39.0)), (0.62, dict(head=(0, 146, 20))),
    (0.70, dict(head=(0, 104, 60), hpitch=-28.0, mouth=0.6, chest=(0, 58, 21), chest_p=26.0, breath=0.0, hip=(0, 43, -26), hip_p=26.0, ear_l=18.0, ear_r=18.0, mane=(-26.0, 0.0), tail=(26.0, 40.0), fl=(13, 0, 36), fr=(-13, 0, 36))),      # its rump leaves the floor
    (0.80, dict(head=(0, 103, 60), hpitch=-22.0, hip=(0, 34, -25), hip_p=32.0, fat=1.05, mane=(-6.0, 0.0), tail=(-6.0, 48.0))),
    (1.02, dict(but(SIT), mane=(0.0, 0.0), fat=1.0, chest=(0, 72, 13), head=(0, 140, 30), hpitch=10.0, wide=1.16, ear_l=16.0, ear_r=16.0)), (1.30, {}), (1.44, dict(lid_l=1.0, lid_r=1.0, head=(0, 132, 35), hpitch=2.0, wide=1.0)), (1.72, {}), (2.0, SIT)],
    over=lambda t: (lambda w: dict(hyaw=8 * w, hroll=3 * w))(wave(t, 1.42, 1.80, 2, 0.25))), 2.0, 'sit', 'sit', fps=30)

# --- the bow of a stretch ---------------------------------------------------------------------------------------------------------------------------------------
clip('stretch', act(2.3, [
    (0, STAND), (0.20, dict(hip=(0, 62, -27), chest=(0, 65, 25), head=(0, 140, 57), hpitch=9.0, ear_l=8.0, ear_r=8.0)), (0.52, dict(hip=(0, 63, -34), hip_p=-9.0, chest=(0, 54, 19), chest_p=-11.0, head=(0, 108, 60), hpitch=6.0, fl=(13, 0, 62), fr=(-13, 0, 58), lid_l=0.5, lid_r=0.5)),
    (0.84, STRETCH), (1.12, dict(mouth=0.40, hpitch=20.0, chest=(0, 43, 14))), (1.36, dict(mouth=0.0)), (1.56, dict(hip=(0, 62, -30), hip_p=-5.0, chest=(0, 57, 24), chest_p=-6.0, head=(0, 122, 62), hpitch=4.0, belly=-2.0, lid_l=0.4, lid_r=0.4, happy=0.0, ear_l=0.0, ear_r=0.0, fl=STAND['fl'], fr=STAND['fr'])),
    (1.84, dict(hip=(0, 63, -25), chest=(0, 63, 27), hip_p=-1.0, chest_p=-1.0, head=(0, 138, 61), hpitch=8.0, lid_l=0.0, lid_r=0.0, tail=(46.0, 0.0))), (2.3, STAND)],
    dict(fr=[(0.18, 0.42, 9), (1.34, 1.54, 8)], fl=[(0.30, 0.52, 9), (1.46, 1.66, 8)], br=[(1.60, 2.16, [(1.72, (-13, 9, -52), -58), (1.92, (-13, 12, -62), -76), (2.04, (-13, 8, -44), -36)])], bl=[(2.02, 2.18, 4)]),
    lag=EARS, over=lambda t: dict(tail=(0.0, 9 * wave(t, 0.8, 1.4, 2)), hip=(0, 0.6 * wave(t, 1.05, 1.3, 2), 0))), 2.3, 'stand', 'stand', fps=30)

