"""Every move the duckling makes, as clips (duckling_motion.py), from the tables in duckling_study.md.

P() reads a row of those tables: body and head as (yaw, pitch, roll), h the body's height in per cent of standing, n the
neck 0..1, f/u/l the head's move off its STAND place, wings as (spread, raise, sweep). It gives the model's channels.
"""
import math

from duckling_model import REST
from duckling_motion import Clip, K, TAU, env, smooth

STAND = dict(REST)
UNIT = 2.46                                  # units of height in one per cent


def P(body=None, h=None, head=None, n=None, f=0, u=0, l=0, w=None, wl=None, wr=None, tail=None, eyes=None, beak=None, fluff=None, feet=None,
      bf=None, bl=None, happy=None, twist=False, **more):
    v = {}
    if body is not None:
        v.update(yaw=body[0], pitch=body[1], roll=body[2])
        if not twist:
            v['fyaw'] = body[0]
    if h is not None:
        v['y'] = 62 + UNIT * h
    if head is not None:
        v.update(hyaw=head[0], hpitch=head[1], hroll=head[2])
    if n is not None:
        k = 26 * (n - 0.4)
        v.update(hu=142 + u + 0.93 * k, hf=28 + f + 0.36 * k, hl=l)
    for a, s in (('wl', wl or w), ('wr', wr or w)):
        if s is not None:
            v.update({a + 's': s[0], a + 'r': s[1], a + 'w': s[2]})
    if tail is not None:
        v.update(tp=tail[0], tw=tail[1])
    if feet is not None:                     # half the gap, along
        v.update(lo=feet[0], ro=feet[0], la=feet[1], ra=feet[1])
    for a, s in (('eyes', eyes), ('beak', beak), ('fluff', fluff), ('bf', bf), ('bl', bl), ('happy', happy)):
        if s is not None:
            v[a] = s
    v.update(more)
    return {k: float(x) for k, x in v.items()}


def R(t, lag=0.0, **row):
    """Keys for one row. With lag the head follows the body by that much, and the tail by twice it."""
    v = P(**row)
    late = {k: x for k, x in v.items() if k[0] == 'h' and k != 'happy'}
    tail = {k: x for k, x in v.items() if k in ('tp', 'tw')}
    body = {k: x for k, x in v.items() if k not in late and k not in tail}
    return [K(t, **body), K(t + lag, **late), K(t + 2 * lag, **tail)]


def keys(*rows):
    return [k for r in rows for k in (r if isinstance(r, list) else [r])]


FOLD = (0, 0, 0)
SIT = dict(REST, **P(body=(30, -14, 0), h=-6.6, head=(14, 0, 0), n=0.4, f=-14, u=-7, tail=(8, 0), feet=(18, 34)))
LOAF = dict(REST, **P(body=(30, -6, 0), h=-7.6, head=(16, 8, 0), n=0.0, f=-10, u=-24, tail=(0, 0), eyes=0.5, feet=(18, 14), fluff=0.25, w=(0.14, 10, 0)))
NAP = dict(REST, **P(body=(66, 0, 0), h=-7.6, head=(-42, 30, -14), n=0.0, f=-18, u=-26, l=8, wl=(0.15, 14, 0), wr=FOLD, tail=(-5, 0), eyes=0.0, feet=(18, 14), fluff=0.5))
C = {}


def clip(name, T, start, end=None, *rows, **kw):
    C[name] = Clip('duckling', name, T, start, end, keys(*rows), **kw)
    return C[name]


# --- rests ---------------------------------------------------------------------------------------------------------
def breathing(period, amount, lift):
    def add(t, p):
        b = 0.5 - 0.5 * math.cos(TAU * t / period)
        late = 0.5 - 0.5 * math.cos(TAU * (t - 0.12) / period)
        p['sq'] += amount * b
        p['y'] += 40 * amount * b
        p['hu'] += lift * late
    return add


clip('stand', 3.0, STAND, loop=True, add=breathing(3.0, 0.022, 3.0), story='stands, breathing')
clip('sit', 3.0, SIT, loop=True, add=breathing(3.0, 0.03, 4.0), story='sits, breathing')
clip('loaf', 4.0, LOAF, loop=True, add=breathing(4.0, 0.04, 4.0), story='settled on its breast, drowsy')
clip('nap', 4.5, NAP, loop=True, add=breathing(4.5, 0.055, 5.0), story='asleep, beak in its back')

# --- joins ---------------------------------------------------------------------------------------------------------
clip('stand_to_sit', 0.67, STAND, SIT,
     R(0.12, body=(42, 8, 0), h=1, head=(20, 14, 0), n=0.5, f=6, tail=(22, 0), ly=-3),
     R(0.29, 0.06, body=(36, -4, 0), h=-8.0, head=(16, -4, 0), n=0.1, f=-10, u=-22, w=(0.25, 25, 0), tail=(0, 0), eyes=0.4, sq=0.93, ly=0),
     R(0.40, 0.04, body=(32, -12, 7), h=-6.2, head=(15, 0, -3), n=0.4, f=-14, u=-5, w=(0.1, 8, 0), tail=(8, 14), eyes=1, sq=1.02),
     R(0.52, 0.03, body=(31, -14, -5), h=-6.7, head=(14, 0, 2), n=0.4, f=-14, u=-7, w=FOLD, tail=(8, -12), sq=1),
     story='plumps down and wriggles into place')
clip('sit_to_stand', 0.54, SIT, STAND,
     R(0.12, body=(33, 6, 0), h=-7.2, head=(16, 14, 0), n=0.2, f=8, u=-18, w=(0.1, 10, 0), tail=(0, 0), feet=(20, 20)),
     R(0.26, 0.03, body=(40, 22, 0), h=-2, head=(20, 14, 0), n=0.4, f=22, u=-14, w=(0.3, 35, -10), tail=(35, 0), feet=(20, 12)),
     R(0.40, 0.03, body=(45, -6, 0), h=1.5, head=(22, -6, 0), n=0.6, f=-4, u=2, w=(0.1, 10, 0), tail=(10, 0)),
     story='rump up first, then the head swings up')
clip('sit_to_loaf', 0.8, SIT, LOAF,
     R(0.25, body=(30, -12, 0), h=-7, n=0.2, f=-12, u=-14, eyes=0.5, w=(0.05, 4, 0)), R(0.42, n=0.2, f=-12, u=-15),
     story='sinks down in two steps')
clip('loaf_to_nap', 1.4, LOAF, NAP,
     R(0.30, body=(36, -6, 0), h=-7.5, head=(10, -8, 0), n=0.5, f=-8, u=-2, wl=FOLD, eyes=0.7),
     R(0.66, 0.02, body=(54, -2, -4), h=-7.7, head=(-34, 4, -4), n=0.4, f=-14, u=-2, l=4, wl=(0.2, 22, 0), tail=(0, 10), eyes=0.5),
     R(0.92, 0.02, body=(64, 0, 3), head=(-45, 36, -16), n=0.1, f=-18, u=-22, l=10, wl=(0.27, 26, 0), tail=(0, -8), eyes=0.35),
     R(1.12, 0.02, body=(66, 0, -2), head=(-40, 24, -10), n=0.05, f=-18, u=-20, l=8, wl=(0.2, 18, 0), eyes=0.0),
     story='turns its head round and buries its beak in its back')


def shake_head(a, b, yaw=20, roll=12, hz=6.0):
    def add(t, p):
        k = env(t, a, b, 0.08, 0.14)
        s = math.sin(TAU * hz * (t - a))
        p['hyaw'] += yaw * s * k
        p['hroll'] += roll * math.sin(TAU * hz * (t - a) - 0.9) * k
    return add


def adds(*fs):
    def add(t, p):
        for f in fs:
            f(t, p)
    return add


def wag(a, b, amp=20, hz=5.0):
    def add(t, p):
        p['tw'] += amp * math.sin(TAU * hz * (t - a)) * env(t, a, b, 0.08, 0.25)
    return add


clip('nap_to_sit', 1.75, NAP, SIT,
     R(0.30, eyes=0.35), R(0.42, eyes=0.35, head=(-42, 30, -14), n=0.0, f=-18, u=-26, l=8),
     R(0.68, body=(58, 0, 0), h=-7.4, head=(-36, -4, -4), n=0.6, u=0, wl=(0.2, 18, 0), eyes=0.55, fluff=0.6),
     R(0.95, body=(38, -8, 0), h=-6.8, head=(14, -6, 0), n=0.7, f=-8, u=0, wl=FOLD, eyes=0.0, beak=0.1), R(1.25, eyes=0.0, fluff=0.1),
     R(1.38, body=(30, -16, 0), h=-5.8, head=(14, -6, 0), n=0.75, f=-12, u=0, w=(0.1, 10, 0), eyes=1.2, beak=0, fluff=0),
     R(1.52, eyes=1.15, w=FOLD), add=adds(shake_head(0.98, 1.36), wag(1.35, 1.75, 16)), story='up comes the head, all fluff, and it wakes')


# --- the walk --------------------------------------------------------------------------------------------------------
STRIDE = 66.0                                # units a cycle of 12 frames
CYCLE = 0.5
WALK = [  # the study's half cycle: yaw off its course, pitch, roll, shift, h, head pitch, head roll, thrust, wag, wing
    (0, 2, -2, -2, -1.2, 3, 0, 2, 4, 0.00), (-1, 2, 3, 3, -0.8, 2, 0, 7, -2, 0.02), (-3, 1, 7, 6, 0.4, 0, 1, 9, -8, 0.05),
    (-5, 0, 9, 8, 1.2, -1, 2, 5, -13, 0.08), (-6, 0, 9, 8, 1.2, 0, 2, 0, -15, 0.08), (-3, 1, 5, 4, 0.2, 2, 1, -3, -10, 0.04)]


def walk_pose(phase, yaw, head, wide=1.0, wagk=1.0):
    """phase 0..1: the left foot lands at 0, the right at half way."""
    def col(j, odd):
        v = [r[j] for r in WALK]
        v = v + [(-x if odd else x) for x in v]
        a = (phase % 1.0) * 12
        i = int(a)
        u = a - i
        q = [v[(i + d) % 12] for d in (-1, 0, 1, 2)]
        return 0.5 * (2 * q[1] + (q[2] - q[0]) * u + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * u * u + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * u ** 3)
    dy, pi, ro, sh, h, hp, hr, th, wg = (col(j, o) for j, o in enumerate((1, 0, 1, 1, 0, 0, 1, 0, 1)))
    wn, wf = max(0, ro / 9) * 0.10, max(0, -ro / 9) * 0.10
    v = P(body=(yaw + dy, pi, ro), h=h, head=(head, hp, hr), n=0.4, f=th, u=1.1 * h, l=-sh * 0.10, bl=sh * wide,
          wl=(wn, 60 * wn, 0), wr=(wf, 60 * wf, 0), tail=(18, wg * wagk))
    v['fyaw'] = yaw
    for k, off in (('l', 0.0), ('r', 0.5)):
        a = (phase + off) % 1.0
        down = 8 / 12
        if a < down:
            v[k + 'a'] = STRIDE * (down / 2 - a) + 4
            v[k + 'u'] = 0.0
            v[k + 'p'] = -15 * smooth(1 - a / 0.07) + 16 * smooth((a - down + 0.09) / 0.09)
        else:
            u = (a - down) / (1 - down)
            v[k + 'a'] = STRIDE * down * (-0.5 + (u - math.sin(TAU * u) / TAU * 0.6)) + 4
            v[k + 'u'] = 15 * math.sin(math.pi * u) ** 0.9
            v[k + 'p'] = 16 * (1 - u) ** 2 + 22 * math.sin(math.pi * u) * (1 - u) - 15 * u ** 3
        v[k + 'o'] = 18.0
    return v


def walker(yaw, head, wide=1.0, wagk=1.0):
    def add(t, p):
        p.update(walk_pose(t / CYCLE, yaw, head, wide, wagk))
    return add


VIEWS = {'walk': (78, 48, 1.0, 1.0), 'walk_towards': (0, 0, 1.4, 1.0), 'walk_away': (180, 180, 1.4, 1.5), 'walk_34': (40, 25, 1.2, 1.0), 'walk_34_away': (140, 110, 1.2, 1.3)}
for _n, _v in VIEWS.items():
    clip(_n, CYCLE, STAND, loop=True, add=walker(*_v), story='waddles along', path=STRIDE / CYCLE)
WALK0, WALK6 = dict(STAND, **walk_pose(0, 78, 48)), dict(STAND, **walk_pose(0.5, 78, 48))
clip('stand_to_walk', 0.29, STAND, WALK0,
     R(0.10, body=(58, 5, -7), bl=-7, h=-0.8, head=(34, 4, 0), n=0.4, f=6, tail=(22, 8)),
     K(0.10, lu=0, la=12), K(0.20, lu=14, la=16, lp=10, yaw=70, fyaw=66, roll=-6), story='tips onto one foot and sets off')
clip('walk_to_stand', 0.42, WALK0, STAND,
     R(0.12, body=(68, 0, 4), h=-1.0, head=(40, 6, 0), n=0.4, f=14, bl=3, tail=(27, -8)),
     K(0.0, ru=0, rp=0), K(0.10, ru=10, ra=-4), K(0.20, ru=0, ra=12, rp=0, la=14, lp=0),
     R(0.27, body=(48, -3, -2), h=0.4, head=(24, -3, 0), n=0.45, f=-3, bl=-1, tail=(10, 14)), story='pulls up; the head carries on a moment')
STANDR = dict(STAND, yaw=-45.0, fyaw=-45.0, hyaw=-22.0)
clip('turn', 0.5, STAND, STANDR,
     R(0.10, body=(40, 3, 0), h=-1.6, head=(6, 6, 0), n=0.3, u=-4, eyes=0.5),
     R(0.25, body=(0, 0, 0), h=0.6, head=(-12, 0, 0), n=0.45, eyes=0.0, tail=(15, 0)), R(0.36, body=(-34, 0, 0), head=(-25, 2, 0), eyes=1.0),
     K(0.06, lu=0), K(0.13, lu=9), K(0.20, lu=0, ru=0), K(0.27, ru=9), K(0.34, ru=0, lu=0), K(0.40, lu=7), K(0.46, lu=0),
     add=lambda t, p: p.update(roll=p['roll'] + 6 * math.sin(TAU * t / 0.28) * env(t, 0.05, 0.46, 0.08, 0.1)), story='the head looks first and the body patters after it')
CLIPS = C
