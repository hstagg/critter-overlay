"""Every move the duckling makes, as clips (duckling_motion.py), from the tables in duckling_study.md.

P() reads a row of those tables: body and head as (yaw, pitch, roll), h the body's height in per cent of standing, n the
neck 0..1, f/u/l the head's move off its STAND place, wings as (spread, raise, sweep). It gives the model's channels.
"""
import math

from duckling_model import REST
from duckling_motion import Clip, K, TAU, env, go_from, smooth, stop_in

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
NAP = dict(REST, **P(body=(66, 0, 0), h=-7.6, head=(-38, 13, -15), n=0.0, f=-16, u=-33, l=12, wl=(0.15, 14, 0), wr=FOLD, tail=(-5, 0), eyes=0.0, feet=(18, 14), fluff=0.5))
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


clip('stand', 3.0, STAND, loop=True, still=9, add=breathing(3.0, 0.022, 3.0), story='stands, breathing')
clip('sit', 3.0, SIT, loop=True, still=9, add=breathing(3.0, 0.03, 4.0), story='sits, breathing')
clip('loaf', 4.0, LOAF, loop=True, still=9, add=breathing(4.0, 0.04, 4.0), story='settled on its breast, drowsy')
clip('nap', 4.5, NAP, loop=True, still=9, add=breathing(4.5, 0.055, 5.0), story='asleep, beak in its back')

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
     R(0.40, 0.03, body=(74, -6, 0), h=1.5, head=(35, -6, 0), n=0.6, f=-4, u=2, w=(0.1, 10, 0), tail=(10, 0)),
     story='rump up first, then the head swings up')
clip('sit_to_loaf', 0.8, SIT, LOAF,
     R(0.25, body=(30, -12, 0), h=-7, n=0.2, f=-12, u=-14, eyes=0.5, w=(0.05, 4, 0)), R(0.42, n=0.2, f=-12, u=-15),
     story='sinks down in two steps')
clip('loaf_to_nap', 1.4, LOAF, NAP,
     R(0.30, body=(36, -6, 0), h=-7.5, head=(10, -8, 0), n=0.5, f=-8, u=-2, wl=FOLD, eyes=0.7),
     R(0.66, 0.02, body=(54, -2, -4), h=-7.7, head=(-34, 4, -4), n=0.4, f=-14, u=-2, l=4, wl=(0.2, 22, 0), tail=(0, 10), eyes=0.5),
     R(0.92, 0.02, body=(64, 0, 3), head=(-41, 19, -17), n=0.1, f=-16, u=-31, l=13, wl=(0.27, 26, 0), tail=(0, -8), eyes=0.35),
     R(1.12, 0.02, body=(66, 0, -2), head=(-36, 8, -11), n=0.05, f=-16, u=-28, l=11, wl=(0.2, 18, 0), eyes=0.0),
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
     R(0.30, eyes=0.35), R(0.42, eyes=0.35, head=(-38, 13, -15), n=0.0, f=-16, u=-33, l=12),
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


VIEWS = {'walk': (78, 35, 1.0, 1.0), 'walk_towards': (0, 0, 1.4, 1.0), 'walk_away': (180, 180, 1.4, 1.5), 'walk_34': (40, 25, 1.2, 1.0), 'walk_34_away': (140, 110, 1.2, 1.3)}
for _n, _v in VIEWS.items():
    clip(_n, CYCLE, STAND, loop=True, add=walker(*_v), course=_v[0], story='waddles along', path=STRIDE / CYCLE)
WALK0, WALK6 = dict(STAND, **walk_pose(0, 78, 48)), dict(STAND, **walk_pose(0.5, 78, 48))
clip('stand_to_walk', 0.29, STAND, WALK0,
     R(0.10, body=(76, 5, -7), bl=-7, h=-0.8, head=(36, 4, 0), n=0.4, f=6, tail=(22, 8)),
     K(0.10, lu=0, la=12), K(0.20, lu=14, la=16, lp=10, yaw=77, fyaw=77, roll=-6), path=go_from(0.29, STRIDE / CYCLE), story='tips onto one foot and sets off')
clip('walk_to_stand', 0.42, WALK0, STAND,
     R(0.12, body=(77, 0, 4), h=-1.0, head=(37, 6, 0), n=0.4, f=14, bl=3, tail=(27, -8)),
     K(0.0, ru=0, rp=0), K(0.10, ru=10, ra=-4), K(0.20, ru=0, ra=12, rp=0, la=14, lp=0),
     R(0.27, body=(75, -3, -2), h=0.4, head=(36, -3, 0), n=0.45, f=-3, bl=-1, tail=(10, 14)), path=stop_in(0.42, STRIDE / CYCLE), story='pulls up; the head carries on a moment')
STANDR = dict(STAND, yaw=-74.0, fyaw=-74.0, hyaw=-35.0)
clip('turn', 0.5, STAND, STANDR,
     R(0.10, body=(62, 3, 0), h=-1.6, head=(12, 6, 0), n=0.3, u=-4, eyes=0.5),
     R(0.25, body=(0, 0, 0), h=0.6, head=(-12, 0, 0), n=0.45, eyes=0.0, tail=(15, 0)), R(0.36, body=(-56, 0, 0), head=(-34, 2, 0), eyes=1.0),
     K(0.06, lu=0), K(0.13, lu=9), K(0.20, lu=0, ru=0), K(0.27, ru=9), K(0.34, ru=0, lu=0), K(0.40, lu=7), K(0.46, lu=0),
     add=lambda t, p: p.update(roll=p['roll'] + 6 * math.sin(TAU * t / 0.28) * env(t, 0.05, 0.46, 0.08, 0.1)), story='the head looks first and the body patters after it')


# --- looking and small moves, from SIT -------------------------------------------------------------------------------
def blink(*at):
    def add(t, p):
        for a in at:
            k = abs(t - a)
            if k < 0.085:
                p['eyes'] = min(p['eyes'], 0.0 if k < 0.045 else 0.45)
    return add


clip('sit_and_look', 2.9, SIT, None,
     R(0.09, head=(16, 6, 0), n=0.3, f=-12, u=-8),
     R(0.27, body=(34, -14, 0), twist=True, head=(62, -4, 0), n=0.7, f=-12, u=-6, lx=-3), R(0.66, head=(62, -4, 0), n=0.7, f=-12, u=-6),
     R(0.78, head=(62, -4, 13), n=0.7, f=-12, u=-7, l=6), R(1.05, body=(34, -14, 0), twist=True, head=(62, -4, 13), n=0.7, f=-12, u=-7, l=6, lx=-3),
     R(1.19, head=(20, 9, 0), n=0.35, f=-12, u=-8, lx=0),
     R(1.36, body=(26, -14, 0), twist=True, head=(-31, -4, 0), n=0.75, f=-12, u=-6, lx=3), R(2.35, body=(26, -14, 0), twist=True, head=(-31, -4, 0), n=0.75, f=-12, u=-6, lx=3),
     add=adds(blink(0.12, 1.2, 2.5), wag(1.75, 2.3, 18)), story='something over there? no. over here?')
clip('listen', 1.5, SIT, None,
     R(0.12, head=(14, -4, 0), n=0.75, f=-14, u=-6, eyes=1.22), R(0.26, head=(14, -4, 0), n=0.75, f=-14, u=-6),
     R(0.40, body=(30, -14, -5), twist=True, head=(8, 0, 32), n=0.6, f=-14, u=-8, l=14), R(0.78, body=(30, -14, -5), twist=True, head=(8, 0, 32), n=0.6, f=-14, u=-8, l=14),
     R(0.94, body=(30, -14, 5), twist=True, head=(20, 0, -28), n=0.6, f=-14, u=-8, l=-12), R(1.24, body=(30, -14, 5), twist=True, head=(20, 0, -28), n=0.6, f=-14, u=-8, l=-12, eyes=1.22),
     add=blink(1.36), story='what was that?')
LOOKS = {'look_ahead': dict(head=(58, 0, 0), n=0.65, f=-12, u=-6), 'look_behind': dict(body=(24, -14, 0), twist=True, head=(-42, 0, 0), n=0.65, f=-12, u=-6),
         'look_down': dict(head=(14, 26, 0), n=0.2, f=0, u=-14), 'look_up': dict(head=(-8, -8, 34), n=0.7, f=-14, u=-7, l=14),
         'look_cross': dict(body=(30, -20, 0), twist=True, head=(6, 14, 0), n=0.1, f=-20, u=-4, eyes=1.2, ly=3)}
for _n, _r in LOOKS.items():
    clip(_n, 1.5, SIT, None, R(0.05, lx=-3 if 'ahead' in _n else 3 if 'behind' in _n else 0), R(0.20, **_r), R(1.25, **_r), add=blink(1.36), story='follows the pointer with its head')
clip('tuft_flick', 0.75, SIT, None,
     R(0.08, head=(14, 0, 17), n=0.35, f=-14, u=-8, l=5, eyes=0.0), R(0.18, head=(14, 0, -13), n=0.35, f=-14, u=-8, l=-4), R(0.27, head=(14, 0, 8), n=0.4, f=-14, u=-7, l=2, eyes=0.0),
     R(0.36, head=(14, 0, -3), n=0.4, f=-14, u=-7), R(0.42, eyes=1), add=lambda t, p: p.update(ts=p['ts'] + 34 * math.sin(TAU * t / 0.17) * env(t, 0.02, 0.6, 0.05, 0.35)), story='a fly on its head')
clip('yawn', 1.9, SIT, None,
     R(0.24, body=(30, -10, 0), h=-7, head=(20, 12, 0), n=0.05, f=-10, u=-12, eyes=0.45),
     R(0.62, body=(30, -20, 0), h=-5.8, head=(26, -22, 3), n=0.85, f=-18, u=-4, w=(0.2, 20, -15), eyes=0.0, beak=0.7, fluff=0.15),
     R(0.80, body=(30, -22, 0), h=-5.4, head=(26, -27, 6), n=0.95, f=-20, u=-2, w=(0.3, 28, -25), beak=1.15, fluff=0.3), R(1.12, body=(30, -22, 0), h=-5.4, head=(26, -26, 6), n=0.95, f=-20, u=-2, w=(0.3, 28, -25), beak=1.1, fluff=0.3),
     R(1.38, body=(30, -12, 0), h=-7, head=(16, 13, 0), n=0.1, f=-10, u=-11, w=FOLD, eyes=0.0, beak=0.1, fluff=0.0), R(1.47, beak=0.3, eyes=0.45), R(1.55, beak=0.02), R(1.63, beak=0.22), R(1.71, beak=0.0),
     add=lambda t, p: p.update(hu=p['hu'] + 1.2 * math.sin(TAU * 11 * t) * env(t, 0.78, 1.14, 0.1, 0.1)), story='a sleepy yawn far too big for it')


def puff(t0, x=78, y=-10):
    """A sneeze's little cloud, off the beak and away to the left of the page."""
    def fx(t, p):
        a = (t - t0) / 0.42
        if a <= 0 or a >= 1:
            return ()
        k, out = 1 - (1 - a) ** 2, []
        h = math.radians(p['yaw'])
        cx, cz = p['x'] - math.sin(h) * p['hf'], p['z'] + math.cos(h) * p['hf']
        for dx, dy, r in ((-26, 4, 9), (-40, -8, 7), (-18, -12, 6), (-50, 6, 5)):
            out.append((cx - x + dx * k, p['hu'] + y - 14 + dy * k + 5 * a, cz + 30.0, max(0.8, r * math.sin(math.pi * min(1, a * 0.85 + 0.12)))))
        return tuple(out)
    return fx


clip('sneeze', 1.2, SIT, None,
     R(0.17, body=(30, -16, 0), h=-6.2, head=(28, -10, 0), n=0.5, f=-14, u=-7, eyes=0.45, beak=0.25), R(0.26, body=(30, -14, 0), head=(28, -5, 0), n=0.45, f=-13, u=-8, beak=0.1),
     R(0.48, body=(30, -24, 0), h=-5, head=(30, -23, 0), n=0.9, f=-32, u=-6, w=(0.2, 20, -20), eyes=0.0, beak=0.55), R(0.59, body=(30, -25, 0), h=-5, head=(30, -25, 0), n=0.9, f=-34, u=-6, eyes=0.0, beak=0.6),
     R(0.68, body=(30, 14, 0), h=-5.6, head=(34, 34, 0), n=0.3, f=22, u=-30, w=(0.6, 50, -35), tail=(42, 0), eyes=0.0, beak=1.0, fluff=0.5), R(0.73, body=(30, 14, 0), h=-5.6, head=(34, 34, 0), n=0.3, f=23, u=-31, beak=0.9),
     R(0.88, body=(30, -9, 0), h=-6.2, head=(26, -4, 0), n=0.45, f=-14, u=-6, w=(0.1, 10, 0), tail=(6, 14), eyes=1.25, beak=0.0, fluff=0.1), R(1.06, eyes=1.25, w=FOLD, fluff=0),
     add=blink(1.08), fx=puff(0.66), story='ah... ah... CHOO, and it surprises itself')


# --- care moves, from STAND ----------------------------------------------------------------------------------------
def nibble(a, b, hz=6.0):
    def add(t, p):
        k = env(t, a, b, 0.06, 0.08)
        s = 0.5 - 0.5 * math.cos(TAU * hz * (t - a))
        p['beak'] += 0.42 * s * k
        p['hpitch'] += 5 * s * k
    return add


def step(t0, foot, high=8.0, dur=0.13):
    return [K(t0, **{foot + 'u': 0}), K(t0 + dur / 2, **{foot + 'u': high}), K(t0 + dur, **{foot + 'u': 0})]


NIB = dict(body=(47, 0, 6), h=0, n=0.35, l=16)
clip('preen', 3.7, STAND, None,
     R(0.18, body=(74, -4, 0), h=1, head=(35, -8, 0), n=0.8),
     step(0.28, 'r'), step(0.42, 'l'),
     R(0.50, 0.02, body=(75, 6, -5), h=0, head=(-30, 0, 0), n=0.8, f=-20, u=-2, tail=(30, 0), eyes=0.5, fluff=0.3),
     R(0.78, 0.02, body=(100, 14, -6), h=1, head=(-42, 15, -8), n=0.5, f=-38, u=-12, tail=(45, -25), eyes=0.0, fluff=0.4),
     R(0.95, head=(-42, 18, 10), n=0.5, f=-41, u=-15, l=3, tail=(45, -10)), R(1.10, head=(-42, 15, -8), n=0.5, f=-38, u=-12, tail=(45, -25)), R(1.25, body=(100, 14, -6), h=1, head=(-42, 17, 8), n=0.5, f=-40, u=-14, tail=(45, -10), eyes=0),
     step(1.33, 'l'), step(1.47, 'r'),
     R(1.52, 0.02, body=(70, 4, 0), h=0, head=(-40, 3, 0), n=0.8, f=-18, wl=(0.2, 18, 0), tail=(20, 0), eyes=0.5, fluff=0.3),
     R(1.80, 0.02, head=(-40, 11, -6), f=-8, u=-19, wl=(0.55, 52, 10), eyes=0.0, tail=(15, 0), fluff=0.4, **NIB),
     R(2.02, head=(-40, 15, -9), f=-12, u=-26, wl=(0.55, 52, 10), **NIB), R(2.16, head=(-34, 3, 2), f=-14, u=-8, wl=(0.6, 60, 5), **NIB),
     R(2.30, head=(-41, 15, -9), f=-14, u=-27, wl=(0.55, 52, 10), **NIB), R(2.48, head=(-42, 17, -11), f=-18, u=-31, wl=(0.55, 52, 6), **NIB), R(2.62, head=(-34, 2, 2), f=-18, u=-8, wl=(0.62, 62, 0), eyes=0.0, **NIB),
     R(2.90, 0.02, body=(60, -6, -3), h=1, head=(14, -6, 0), n=0.7, wl=(0.7, 62, 0), eyes=1.0, fluff=0.1), R(3.04, wl=(0.3, 25, 0)), R(3.10, wl=(0.42, 35, 0)), R(3.20, wl=FOLD, fluff=0),
     R(3.12, happy=0), R(3.121, happy=1), R(3.52, happy=1), R(3.521, happy=0), R(3.2, body=(74, 0, 0), h=0, head=(35, 0, 0), n=0.4),
     add=adds(nibble(1.84, 2.10), nibble(2.24, 2.56), wag(3.15, 3.7, 22)), story='oils its beak at its tail, then combs its wing')


def flaps(a, b, hz=6.0, top=(1, 118, -10), bottom=(0.95, 38, 8), up=5.0):
    def add(t, p):
        k = env(t, a, b, 0.10, 0.14)
        c = 0.5 + 0.5 * math.cos(TAU * hz * (t - a) + 0.5 * math.sin(TAU * hz * (t - a)))        # down quicker than up
        for w in ('wl', 'wr'):
            for j, q in enumerate('srw'):
                v = top[j] * c + bottom[j] * (1 - c)
                p[w + q] = p[w + q] * (1 - k) + v * k
        d = up * (1 - c) * k
        p['y'] += d
        p['hu'] += 0.6 * d
    return add


def shiver(a, b, amp=1.4, hz=11.0):
    def add(t, p):
        s = amp * math.sin(TAU * hz * t) * env(t, a, b, 0.08, 0.08)
        p['bl'] += s
        p['hl'] -= 0.4 * s
        p['roll'] += 0.8 * s
    return add


clip('groom', 3.1, STAND, None,
     R(0.14, body=(38, -3, 0), h=1, head=(18, -4, 0), n=0.6), step(0.16, 'l', 5), step(0.30, 'r', 5),
     R(0.52, 0.03, body=(18, 4, 0), h=-3, head=(12, 8, 0), n=0.0, u=-10, w=(0.15, 12, 0), feet=(24, 12), tail=(10, 0), eyes=0.0, fluff=1.0),
     R(0.88, body=(18, 5, 0), h=-3, head=(12, 8, 0), n=0.0, u=-10, w=(0.15, 12, 0), fluff=1.1),
     R(1.04, 0.02, body=(18, 10, 0), h=-5, head=(10, 9, 0), n=0.0, u=-16, w=(0.4, 25, -20), tail=(30, 0), eyes=0.0, fluff=0.7),
     R(1.24, 0.02, body=(18, -22, 0), h=5, head=(10, -10, 0), n=1.0, f=-8, u=6, w=(1, 100, -10), tail=(-15, 0), lp=14, rp=14, fluff=0.35, eyes=1.1),
     R(2.05, body=(18, -20, 0), h=5, head=(10, -8, 0), n=1.0, f=-8, u=5, w=(1, 80, 0), lp=12, rp=12, fluff=0.3),
     R(2.24, 0.02, body=(18, 6, 0), h=-4, head=(12, 8, 0), n=0.2, u=-12, w=(0.5, 40, 0), tail=(20, 0), lp=0, rp=0, eyes=0.0, fluff=0.15),
     R(2.38, body=(22, 0, 8), h=-2, head=(16, 0, -2), n=0.4, wl=(0.3, 25, 0), wr=(0.1, 8, 0), eyes=0.3, fluff=0), R(2.50, body=(28, 0, -6), h=-1, head=(18, 0, 2), wl=(0.1, 8, 0), wr=(0.3, 25, 0), eyes=1),
     R(2.62, body=(36, 0, 3), h=0, w=FOLD, feet=(20, 12)), step(2.52, 'l', 5), step(2.64, 'r', 5),
     K(1.30, happy=0), K(1.301, happy=1), K(2.10, happy=1), K(2.101, happy=0), K(2.68, happy=0), K(2.681, happy=1), K(3.0, happy=1), K(3.001, happy=0),
     add=adds(shiver(0.5, 0.95), flaps(1.24, 2.12), wag(2.6, 3.1, 24, 6)), story='puffs up like a dandelion, stands tall, flaps and settles')
clip('stretch', 3.5, STAND, None,
     R(0.25, 0.02, body=(56, 0, -8), h=-1, head=(30, 4, 0), n=0.3, bl=-8, eyes=0.5, lp=8), step(0.10, 'r', 5),
     R(0.62, 0.03, body=(72, 6, -10), h=0, head=(44, -4, -4), n=0.6, f=8, u=0, bl=-9, wl=(0.65, 62, -50), tail=(10, -20), la=-26, lu=3, lp=30, eyes=0.4),
     R(1.00, 0.03, body=(72, 10, -12), h=1, head=(48, -8, -6), n=0.8, f=16, u=0, bl=-10, wl=(1, 74, -78), tail=(0, -30), la=-48, lu=9, lp=52, eyes=0.0, beak=0.25),
     R(1.42, 0.0, body=(72, 11, -12), h=1.2, head=(48, -9, -6), n=0.85, f=17, u=0, bl=-10, wl=(1, 78, -84), tail=(-2, -32), la=-51, lu=10, lp=55, eyes=0.0, beak=0.25),
     R(1.68, 0.02, body=(62, 0, 0), h=-1, head=(34, 0, 0), n=0.4, bl=0, wl=(0.3, 20, -20), wr=FOLD, tail=(15, 0), la=12, lu=0, lp=0, eyes=1, beak=0.0),
     R(1.92, 0.02, body=(58, 12, 0), h=-5, head=(34, 8, 0), n=0.2, f=4, u=-14, w=(0.3, 25, -30), tail=(25, 0), eyes=0.5),
     R(2.28, 0.03, body=(58, 26, 0), h=2, head=(38, 14, 0), n=1.0, f=38, u=-32, bf=-8, w=(0.8, 132, -45), tail=(42, 0), lp=10, rp=10, eyes=0.0, beak=0.35),
     R(2.68, 0.0, body=(58, 27, 0), h=2.4, head=(38, 15, 0), n=1.0, f=40, u=-33, bf=-8, w=(0.85, 142, -48), tail=(45, 0), lp=12, rp=12, eyes=0.0, beak=0.6),
     R(2.95, 0.02, body=(46, -4, 0), h=-1, head=(22, -5, 0), n=0.4, bf=0, w=(0.3, 40, 0), tail=(10, 0), lp=0, rp=0, eyes=1, beak=0.0), R(3.10, w=(0.12, 10, 0)), R(3.16, w=(0.2, 18, 0)), R(3.24, w=FOLD),
     K(3.08, happy=0), K(3.081, happy=1), K(3.4, happy=1), K(3.401, happy=0),
     add=adds(shiver(1.05, 1.5, 0.9), shiver(2.32, 2.76, 0.9), wag(3.0, 3.5, 20)), story="oh that's good. and the other bit")


def rub(a, b, hz=6.0):
    def add(t, p):
        s = math.sin(TAU * hz * (t - a)) * env(t, a, b, 0.08, 0.1)
        p['lu'] += 9 * s
        p['la'] += 3 * s
        p['hroll'] += -4 * s
        p['ts'] += 14 * math.sin(TAU * hz * (t - a) - 1.2) * env(t, a, b, 0.08, 0.1)
        p['wrr'] += 6 * s
    return add


SCR = dict(lo=54, la=26, lu=80, lp=-38)
clip('scratch', 2.1, STAND, None,
     R(0.18, 0.02, body=(40, 0, -10), h=0, head=(18, 2, -4), n=0.4, bl=-9, wr=(0.1, 10, 0), lp=10, ro=14),
     R(0.44, 0.02, body=(38, -6, -14), h=-1, head=(14, 8, 22), n=0.15, f=-4, u=-14, l=12, bl=-13, wl=(0.05, 0, -15), wr=(0.5, 48, 0), tail=(0, -20), eyes=0.45, **SCR),
     R(0.56, 0.02, body=(38, -8, -14), h=-1, head=(12, 10, 33), n=0.05, f=-4, u=-20, l=17, bl=-13, eyes=0.0, beak=0.2, **SCR), R(0.98, body=(38, -8, -14), h=-1, head=(12, 10, 33), n=0.05, f=-4, u=-20, l=17, bl=-13, wr=(0.5, 48, 0), eyes=0.0, beak=0.2, **SCR),
     R(1.08, body=(38, -6, -3), h=-1.5, head=(14, 4, 20), n=0.2, f=-4, u=-14, l=10, bl=-6, wr=(0.85, 86, 0), eyes=1.25, beak=0.35, lo=52, la=28, lu=66, lp=-30), R(1.24, body=(38, -8, -15), h=-1, head=(12, 10, 33), n=0.05, f=-4, u=-20, l=17, bl=-13, wr=(0.5, 48, 0), eyes=0.0, beak=0.2, **SCR),
     R(1.44, head=(12, 10, 33), n=0.05, f=-4, u=-20, l=17, bl=-13, **SCR),
     R(1.66, 0.02, body=(40, 0, -3), h=0, head=(18, 0, 0), n=0.4, bl=-2, wl=FOLD, wr=(0.2, 15, 0), tail=(15, 0), eyes=0.0, beak=0, lo=20, la=12, lu=0, lp=0), R(1.86, wr=FOLD, ro=20, eyes=0.0), R(1.93, eyes=1),
     add=adds(rub(0.54, 1.02), rub(1.22, 1.48), shake_head(1.62, 1.92, 16, 9), wag(1.75, 2.1, 18)), story='an itch behind the cheek; one-legged and slightly unsafe')


def shaking(t, p):
    a, w = 0.27, TAU * 6.0
    f = w * (t - a)
    hk, bk = env(t, 0.27, 0.92, 0.12, 0.2), env(t, 0.42, 1.0, 0.12, 0.2)
    wk, tk = env(t, 0.46, 1.04, 0.12, 0.2), env(t, 0.5, 1.45, 0.12, 0.35)
    p['hyaw'] += 36 * math.sin(f) * hk
    p['hroll'] -= 22 * math.sin(f + 0.3) * hk
    p['yaw'] += 14 * math.sin(f - 1.5) * bk
    p['roll'] += 13 * math.sin(f - 1.5) * bk
    s = math.sin(f - 3.0)
    p['wls'] += 0.45 * wk
    p['wrs'] += 0.45 * wk
    p['wlr'] += (35 + 28 * s) * wk
    p['wrr'] += (35 - 28 * s) * wk
    p['tw'] += 26 * math.sin(f - 4.5) * tk


clip('shake_off', 1.6, STAND, None,
     R(0.22, 0.02, body=(20, 10, 0), h=-4, head=(10, 16, 0), n=0.0, u=-14, w=(0.2, 18, 0), feet=(25, 12), tail=(10, 0), eyes=0.0, fluff=0.6), step(0.06, 'l', 5),
     R(0.46, body=(20, 6, 0), twist=True, h=-3, head=(12, 6, 0), n=0.3, u=-4, w=(0.25, 20, 0), eyes=0.0, fluff=0.9), R(0.82, body=(20, 6, 0), twist=True, h=-2, head=(12, 4, 0), n=0.3, u=-3, w=(0.25, 20, 0), eyes=0.0, fluff=0.9),
     R(1.06, body=(24, -6, 0), h=1, head=(14, -4, 0), n=0.6, w=(0.12, 10, 0), eyes=0.0, fluff=0.15), R(1.14, eyes=1.0, w=(0.2, 16, 0)), R(1.24, w=FOLD, fluff=0), step(1.24, 'l', 5), step(1.36, 'r', 5), R(1.40, feet=(20, 12)),
     add=shaking, story='shakes from head to tail, then a wag to finish')
PK = dict(feet=(23, 12))
clip('peck_ground', 1.9, STAND, None,
     R(0.17, body=(52, -2, 0), h=0, head=(44, 9, 21), n=0.6, l=5, ly=-3), R(0.34, body=(52, -2, 0), h=0, head=(44, 9, 21), n=0.6, l=5, ly=-3),
     R(0.50, 0.01, body=(58, 20, 0), h=-1, head=(56, 24, 0), n=0.8, f=34, u=-52, bf=-10, w=(0.1, 10, -20), tail=(38, 0), beak=0.4, ly=0, **PK),
     R(0.58, 0.0, body=(58, 29, 0), h=-2, head=(60, 33, 0), n=1.0, f=36, u=-86, bf=-14, tail=(48, 0), eyes=0.0, beak=0.0), R(0.62, head=(60, 33, 0), n=1.0, f=36, u=-86),
     R(0.71, 0.0, body=(58, 25, 0), h=-1.6, head=(59, 26, 0), n=1.0, f=38, u=-68, bf=-13, tail=(42, 9), eyes=1.0, beak=0.4), R(0.79, 0.0, body=(58, 29, 0), h=-2, head=(56, 33, 0), n=1.0, f=39, u=-86, l=6, bf=-14, tail=(48, -8), eyes=0.0, beak=0.0),
     R(0.88, 0.0, body=(58, 25, 0), h=-1.6, head=(60, 26, 0), n=1.0, f=36, u=-68, bf=-13, tail=(42, 9), eyes=1.0, beak=0.4), R(0.96, 0.0, body=(58, 29, 0), h=-2, head=(61, 33, 6), n=1.0, f=34, u=-86, bf=-14, tail=(48, 0), eyes=0.45, beak=0.15), R(1.10, body=(58, 29, 0), h=-2, head=(61, 33, 6), n=1.0, f=34, u=-86, bf=-14, tail=(48, 0), beak=0.15),
     R(1.34, 0.03, body=(50, -8, 0), h=1, head=(36, -24, 0), n=0.9, f=-4, u=2, bf=0, w=FOLD, tail=(5, 0), eyes=0.0, beak=0.5), R(1.43, beak=0.08), R(1.50, beak=0.35), R(1.57, beak=0.0, head=(30, -14, 0), n=0.5, sq=1.0), R(1.63, sq=1.05), R(1.75, sq=1.0, feet=(20, 12)),
     K(1.36, happy=0), K(1.361, happy=1), K(1.78, happy=1), K(1.781, happy=0), add=wag(1.45, 1.9, 20), story='spots a crumb, tips over, dab dab dab, swallows')


# --- a hop, and what is built on it --------------------------------------------------------------------------------
AIR = {'ground': 0.0}


def hop(t0, air, high, yaw=20, head=10, happy=None, wide=26, hold=0.05, eyes=1.15, star=False):
    """Crouch, push, air, land, rebound: rows from t0 (the crouch's start) and when it leaves and lands. `high` is how far up
    it goes; the drawing rises with it, and the record says so (the game may move the window instead)."""
    a = t0 + 0.17 + hold                                             # leaves the floor
    b = a + air
    up = lambda u: high * 4 * u * (1 - u)
    H = lambda u: 100 / UNIT / 100 * up(u)
    r = [R(t0 + 0.13, 0.02, body=(yaw, 10, 0), h=-5, head=(head, 6, 0), n=0.0, u=-14, w=(0.2, 8, -25), feet=(wide, 12), tail=(30, 0), eyes=eyes, sq=0.94),
         R(t0 + 0.13 + hold, body=(yaw, 11, 0), h=-5.4, head=(head, 7, 0), n=0.0, u=-16, w=(0.2, 8, -30), feet=(wide, 12), tail=(32, 0), sq=0.92),
         R(a, body=(yaw, -14, 0), h=3.5, head=(head, -10, 0), n=0.9, u=8, w=(0.8, 70, -10), tail=(-10, 0), lp=30, rp=30, feet=(20, 8), sq=1.07)]
    for u, bd, hd, n, w, fo, fd, tl, tp in ((0.22, -10, -8, 0.6, (1, 98, -15), 20, 2, 42, -18), (0.5, 0, 2, 0.35, (1, 75 if star else 42, 0), 34 if star else 18, 14, 8, 10), (0.8, -6, 11, 0.5, (1, 104, -10), 29, 16, -12, 25)):
        z = up(u)
        r.append(R(a + air * u, body=(yaw, bd, 0), h=z / UNIT + 1, head=(head, hd, 0), n=n, u=z, w=w, tail=(tp, 0), feet=(fo, fd), sq=1.0))
        r.append(K(a + air * u, lu=max(0, z - (14 if u < 0.4 else -4 if u < 0.6 else 6)), ru=max(0, z - (14 if u < 0.4 else -4 if u < 0.6 else 6)), lp=tl, rp=tl))
    r += [K(a, lu=0, ru=0), K(b, lu=0, ru=0, lp=0, rp=0, lo=30, ro=30, la=12, ra=12),
          R(b, body=(yaw, 0, 0), h=0, head=(head, 10, 0), n=0.4, u=0, w=(0.9, 80, 0), tail=(10, 0), sq=1.0),
          R(b + 0.07, 0.02, body=(yaw, 8, 0), h=-7, head=(head, 12, 0), n=0.0, u=-22, w=(0.7, 52, 0), tail=(-10, 0), eyes=0.0, sq=0.9),
          R(b + 0.20, 0.02, body=(yaw, -4, 0), h=1.5, head=(head, -4, 0), n=0.5, u=2, w=(0.2, 20, 0), tail=(20, 14), eyes=1.0, sq=1.03),
          R(b + 0.32, body=(yaw, 0, 0), h=0, head=(head, 0, 0), n=0.4, w=FOLD, sq=1.0)]
    if happy:
        r += [K(happy[0], happy=0), K(happy[0] + 0.001, happy=1), K(happy[1], happy=1), K(happy[1] + 0.001, happy=0)]
    return keys(*r), a, b


def home(t):
    return keys(step(t - 0.26, 'l', 5), step(t - 0.13, 'r', 5), R(t - 0.10, feet=(20, 12)))


_r, _a, _b = hop(0.0, 0.42, 56)
clip('hop', _b + 0.62, STAND, None, _r, home(_b + 0.62), story='a hop on the spot, wings going')
_r, _a, _b = hop(0.22, 0.36, 44, yaw=12, head=4, happy=(0.36, 2.15))
clip('hello', 2.3, STAND, None, R(0.10, body=(30, -5, 0), h=1.5, head=(8, -5, 0), n=1.0, eyes=1.3), R(0.20, body=(24, -5, 0), h=1.5, head=(6, -5, 0), n=1.0, eyes=1.3), _r,
     R(1.34, body=(14, 14, 0), h=-2, head=(6, 20, 0), n=0.2, f=8, u=-14, w=(0.3, 25, 0), beak=0), R(1.46, body=(14, -8, 0), h=1, head=(6, -10, 0), n=0.7, u=2, beak=0.65),
     R(1.60, body=(14, 14, 0), h=-2, head=(6, 20, 0), n=0.2, f=8, u=-14, w=(0.3, 25, 0), beak=0), R(1.74, body=(16, -8, 0), h=1, head=(8, -10, 0), n=0.7, u=2, beak=0.65), R(1.95, w=FOLD, beak=0), home(2.25),
     add=wag(1.05, 2.3, 22), story="it's you!")
_r, _a, _b = hop(0.08, 0.58, 74, yaw=6, head=2, happy=(0.30, 1.95), wide=28, hold=0.14, star=True, eyes=0.0)
clip('celebrate', 2.1, STAND, None, _r, R((_a + _b) / 2, beak=1.0), R(_a, beak=0.1), R(_b, beak=0.3), R(_b + 0.2, beak=0.0),
     R(_b + 0.36, body=(10, 0, 8), head=(6, 0, -3), n=0.4, bl=6), K(_b + 0.30, ru=0), K(_b + 0.36, ru=14), K(_b + 0.42, ru=0), R(_b + 0.52, body=(12, 0, -8), head=(8, 0, 3), n=0.4, bl=-6), K(_b + 0.46, lu=0), K(_b + 0.52, lu=14), K(_b + 0.58, lu=0),
     home(2.08), add=adds(shiver(0.16, 0.34, 1.2), wag(_b + 0.3, 2.1, 22)), story='hooray!')


# --- handled by the player -------------------------------------------------------------------------------------------
def paddle(period, reach=18, base=46):
    def add(t, p):
        for k, o in (('l', 0), ('r', math.pi)):
            a = TAU * t / period + o
            p[k + 'a'] += reach * math.sin(a)
            p[k + 'u'] += 7 * max(0, math.cos(a))
            p[k + 'p'] += 16 - 24 * math.cos(a)
        s = math.sin(TAU * t / period)
        p['roll'] += 5 * s
        p['hroll'] -= 3 * s
        p['wlr'] += 9 * s
        p['wrr'] -= 9 * s
        p['tw'] += 12 * math.sin(TAU * t / period - 1.0)
    return add


HELD = dict(REST, **P(body=(15, -5, 0), h=19, head=(8, 5, 0), n=0.6, u=44, w=(0.5, 42, 0), tail=(-20, 0), feet=(19, 2), lu=26, ru=26, lp=22, rp=22, fyaw=15, sq=1.05))
clip('pick_up', 0.34, STAND, HELD, R(0.10, 0.0, body=(20, -10, 0), h=10, head=(10, -10, 0), n=0.95, u=26, w=(1, 86, 0), tail=(-30, 0), eyes=1.35, beak=0.7, lu=6, ru=6, lp=40, rp=40, sq=1.10),
     R(0.22, w=(0.8, 60, 0), eyes=1.3, beak=0.3), story='oh!')
clip('held', 0.67, HELD, loop=True, add=paddle(0.67), story='dangles, paddling the air')
THROWN = dict(REST, **P(body=(10, 0, 0), h=0, head=(4, -4, 0), n=0.2, u=-8, f=-8, w=(1, 90, 0), tail=(20, 0), feet=(31, 14), lp=-28, rp=-28, eyes=1.3, beak=0.75, fluff=0.4, y=66))
clip('thrown', 0.25, THROWN, loop=True, add=lambda t, p: p.update(wlr=90 + 24 * math.sin(TAU * t / 0.125), wrr=90 - 24 * math.sin(TAU * t / 0.125), lu=6 * math.sin(TAU * t / 0.25), ru=-6 * math.sin(TAU * t / 0.25), ts=9 * math.sin(TAU * t / 0.125), tf=26),
     story='a fluffy cannonball that has regretted this')
FALL = dict(REST, **P(body=(20, -8, 0), h=20, head=(10, 8, 0), n=0.5, u=49, w=(1, 100, -10), tail=(25, 0), feet=(31, 20), lu=30, ru=30, lp=-14, rp=-14, eyes=1.3, beak=0.35))
clip('falling', 0.25, FALL, loop=True, add=lambda t, p: (flaps(-9, 99, 8.0, (1, 128, -8), (1, 70, 5), 3.0)(t, p), p.update(lu=p['lu'] + 5 * math.sin(TAU * t / 0.25), ru=p['ru'] - 5 * math.sin(TAU * t / 0.25))),
     story='coming down on stubby wings that nearly work')
clip('landing', 1.0, FALL, STAND,
     R(0.08, 0.0, body=(20, -4, 0), h=4, head=(10, 8, 0), n=0.5, u=8, w=(1, 118, 0), lu=0, ru=0, lp=-8, rp=-8, eyes=1.3),
     R(0.16, 0.02, body=(24, 14, 0), h=-8.5, head=(14, 15, 0), n=0.0, u=-24, w=(0.9, 62, 0), feet=(33, 34), tail=(-5, 0), eyes=0.0, beak=0.5, sq=0.84, lp=0, rp=0),
     R(0.30, 0.02, body=(30, 0, 0), h=4, head=(18, -6, 0), n=0.6, u=8, w=(0.8, 82, 0), tail=(15, 0), eyes=1.25, beak=0.2, sq=1.07, lu=6, ru=6, lp=18, rp=18, feet=(28, 16)),
     R(0.43, 0.02, body=(36, 7, 5), h=-6.4, head=(20, 8, -3), n=0.1, u=-16, w=(0.4, 30, 0), feet=(27, 12), lu=0, ru=0, lp=0, rp=0, tail=(0, 0), eyes=0.0, beak=0.0, sq=0.94),
     R(0.62, 0.02, body=(42, -3, -4), h=0.8, head=(22, -4, 2), n=0.5, w=(0.1, 8, 0), tail=(20, 18), eyes=0.3, sq=1.02), R(0.74, eyes=1, w=FOLD, sq=1), home(0.98), story='bounces on its tummy, sits up, blinks')


def swimming(t, p):
    a, b = 0.12, 2.45
    k = env(t, a, b, 0.3, 0.8)
    w = TAU * (t - a) / 1.05
    p['hl'] += 10 * math.sin(w) * k
    p['hf'] += 6 * math.cos(w) * k
    p['hroll'] += 16 * math.sin(w) * k
    p['hpitch'] += 7 * math.cos(w) * k
    p['roll'] += 10 * math.sin(w - 1.5) * k
    p['bl'] += 6 * math.sin(w - 1.5) * k
    p['lx'] += 4.5 * math.cos(-w) * k
    p['ly'] += 4.5 * math.sin(-w) * k


clip('dizzy', 3.0, STAND, None,
     R(0.25, body=(18, 0, 0), h=-2, head=(10, 0, 0), n=0.5, w=(0.5, 38, 0), feet=(30, 12), eyes=0.62, beak=0.2),
     *[step(0.32 + 0.52 * i, 'lr'[i % 2], 11, 0.2) for i in range(4)],
     R(2.30, body=(18, 0, 0), h=-2, head=(10, 2, 0), n=0.4, w=(0.45, 34, 0), eyes=0.55, beak=0.2), R(2.40, eyes=0.0, beak=0.0), R(2.72, eyes=0.0), R(2.78, eyes=1.25, w=FOLD), home(2.98),
     add=adds(swimming, shake_head(2.42, 2.74, 24, 12), wag(2.75, 3.0, 14)), story='the room is going round')


def giggling(t, p):
    k = env(t, 0.08, 1.75, 0.12, 0.25)
    s, c = math.sin(TAU * 3.0 * t), math.cos(TAU * 6.0 * t)
    p['roll'] += 11 * s * k
    p['bl'] += 5 * s * k
    p['hroll'] += -14 * s * k
    p['hl'] += 7 * s * k
    p['hu'] += (-3 + 4 * c) * k
    p['y'] += 2.4 * c * k
    p['wls'] += 0.7 * max(0, -s) * k
    p['wlr'] += 66 * max(0, -s) * k
    p['wrs'] += 0.7 * max(0, s) * k
    p['wrr'] += 66 * max(0, s) * k
    p['lu'] += 15 * max(0, -s) * k
    p['ru'] += 15 * max(0, s) * k
    p['lp'] -= 18 * max(0, -s) * k
    p['rp'] -= 18 * max(0, s) * k
    p['tw'] += 28 * math.sin(TAU * 6 * t) * k
    p['beak'] += (0.65 + 0.35 * c) * k


clip('tickle', 2.5, STAND, SIT,
     R(0.10, body=(20, 4, 0), h=-3.5, head=(8, 4, 0), n=0.1, u=-12, w=FOLD, eyes=0.0, feet=(16, 14), beak=0.5), R(0.22, beak=0.0),
     R(1.74, body=(12, -6, 0), h=-5.0, head=(6, 2, 0), n=0.25, u=-10, feet=(18, 20)), R(1.92, body=(18, -16, 0), h=-7.2, head=(10, 6, 0), n=0.2, f=-14, u=-14, feet=(19, 34), sq=0.93, tail=(8, 0)),
     R(2.08, sq=1.04), R(2.22, sq=0.98), R(2.34, sq=1.0), K(0.16, happy=0), K(0.161, happy=1), K(2.2, happy=1), K(2.201, happy=0), R(2.2, eyes=1.1),
     add=adds(giggling, wag(1.9, 2.5, 18)), story='helpless giggling')


def climbing(t, p):
    """Up a wall at the left of the page: its back to us, belly to the wall. Two hauls a cycle."""
    f = t / 0.75
    for k, o in (('l', 0.0), ('r', 0.5)):
        a = (f + o) % 1.0
        if a < 0.58:
            p[k + 'u'] = 40 - 34 * smooth(a / 0.58)
            p[k + 'p'] = -62
        else:
            q = (a - 0.58) / 0.42
            p[k + 'u'] = 6 + 34 * smooth(q)
            p[k + 'p'] = -62 + 50 * math.sin(math.pi * q)
        p[k + 'a'] = 40 - (10 * math.sin(math.pi * (a - 0.58) / 0.42) if a >= 0.58 else 0)
    s = math.sin(TAU * f)
    haul = math.sin(TAU * 2 * f)
    p['roll'] += 8 * s
    p['y'] += 5 * haul
    p['bf'] += 3 * haul
    p['hu'] += 5 * math.sin(TAU * 2 * f - 0.7)
    p['hpitch'] += 6 * math.sin(TAU * 2 * f - 0.5)
    p['wlr'] += 26 * s
    p['wrr'] -= 26 * s
    p['tw'] += 12 * math.sin(TAU * f - 1)


CLIMB = dict(REST, **P(body=(118, -58, 0), h=14, head=(96, -24, 0), n=0.7, f=-6, u=40, w=(0.75, 62, 40), tail=(-32, 0), feet=(22, 40), eyes=1.05))
clip('climb', 0.75, CLIMB, loop=True, add=climbing, story='scrambles up a wall by its toenails')

# --- perks ------------------------------------------------------------------------------------------------------------
def bop(t, p):
    beat = t / 0.5
    k = env(t, 0.0, 99, 0.001, 0.001)
    side = 1.0 if int(beat) % 2 == 0 else -1.0
    s = math.sin(math.pi * beat + math.pi / 2 * 0.0)
    sw = math.cos(math.pi * beat)                                    # + over L on even beats
    turnk = env(beat, 5.6, 8.0, 0.7, 0.7) if beat < 8 else 0
    quiet = 1 - turnk
    p['roll'] += 12 * sw * quiet
    p['bl'] += 13 * sw * quiet
    p['hl'] += -4 * sw * quiet
    p['hroll'] += -10 * math.cos(math.pi * beat - 0.5) * quiet
    dip = abs(math.cos(math.pi * beat)) ** 2.2
    p['y'] += (3.0 - 9.5 * dip) * quiet
    p['hu'] += (3.0 - 12 * dip) * quiet
    p['hf'] += 11 * dip * quiet
    p['wls'], p['wrs'] = 0.45 + 0.2 * sw, 0.45 - 0.2 * sw
    p['wlr'], p['wrr'] = 42 + 30 * sw, 42 - 30 * sw
    p['ru'] += 12 * max(0, sw) * quiet
    p['rp'] -= 10 * max(0, sw) * quiet
    p['lu'] += 12 * max(0, -sw) * quiet
    p['lp'] -= 10 * max(0, -sw) * quiet
    p['tw'] += -20 * sw * quiet + 34 * math.sin(TAU * 2 * t * 2) * turnk
    p['yaw'] += -128 * turnk
    p['fyaw'] += -128 * turnk
    p['hyaw'] += -26 * turnk
    if turnk > 0.02:
        for f_, o in (('l', 0), ('r', 0.5)):
            q = (beat * 2 + o) % 1.0
            p[f_ + 'u'] += 8 * math.sin(math.pi * q) * (1 if 0.06 < turnk < 0.94 else 0)
    p['tp'] += 14 * turnk
    p['happy'] = 0.0 if turnk > 0.35 else 1.0


GROOVE = dict(REST, **P(body=(14, 0, 0), h=0, head=(8, 3, 0), n=0.4, feet=(25, 12)))
clip('dance', 4.0, GROOVE, loop=True, add=bop, story='a proper little duck bop')
clip('dance_in', 0.4, STAND, GROOVE, step(0.06, 'l', 6), step(0.2, 'r', 6), R(0.14, body=(30, 0, 5), h=-2, head=(14, 4, 0), n=0.3, u=-4), story='finds the beat')
clip('dance_out', 0.45, GROOVE, STAND, home(0.42), R(0.14, h=-2, head=(12, 4, 0), n=0.3, u=-4), add=wag(0.1, 0.45, 18), story='and stops')
HOVER = dict(REST, **P(body=(40, -20, 0), h=20, head=(20, -2, 0), n=0.6, f=4, u=52, w=(1, 80, 0), tail=(6, 0), feet=(17, 0), lu=34, ru=34, lp=34, rp=34, eyes=1.2, beak=0.2))


def hover(t, p):
    flaps(-9, 99, 6.0, (1, 138, -14), (1, 34, 14), 7.0)(t, p)
    s = math.sin(TAU * t / 1.0)
    p['roll'] += 6 * s
    p['hroll'] -= 3 * s
    p['la'] += 9 * s
    p['ra'] -= 9 * s


clip('fly', 1.0, HOVER, loop=True, add=hover, story="a bumblebee: it shouldn't work, but it does")
clip('take_off', 0.95, STAND, HOVER,
     R(0.14, body=(44, -6, 0), h=0.6, head=(22, -18, 0), n=0.8, eyes=1.1), R(0.30, body=(40, 10, 0), h=-5, head=(20, 4, 0), n=0.05, u=-14, feet=(25, 12), tail=(30, 0)), R(0.56, body=(40, 10, 0), h=-5, head=(20, 0, 0), n=0.05, u=-14, feet=(25, 12)),
     R(0.66, body=(40, -14, 0), h=4, head=(20, -10, 0), n=0.8, u=8, lu=0, ru=0, lp=34, rp=34), add=adds(flaps(0.26, 1.15, 6.0, (1, 138, -14), (1, 34, 14), 5.0)), story='three practice flaps, and up')

# --- its half of the scenes with others -------------------------------------------------------------------------------
LEAN = dict(body=(62, 14, 0), n=0.6)
clip('sniff', 1.7, STAND, None,
     R(0.22, 0.02, head=(66, 10, 0), h=-1, f=16, u=-14, tail=(26, 0), **LEAN), R(0.40, head=(66, 10, 0), h=-1, f=16, u=-14, **LEAN), R(0.62, 0.02, body=(62, 18, 0), h=-1.5, head=(68, 12, 0), n=0.8, f=30, u=-22, tail=(32, 0), lp=14, bf=-4), R(1.02, body=(62, 18, 0), h=-1.5, head=(68, 12, 0), n=0.8, f=30, u=-22, tail=(32, 0), lp=14, bf=-4),
     R(1.12, 0.0, body=(58, -14, 0), h=1, head=(54, -6, 0), n=0.9, f=-14, u=2, bf=-10, w=(0.4, 40, 0), eyes=1.35, tail=(0, 0), lp=0), R(1.36, body=(54, -4, 0), h=0, head=(46, 0, 24), n=0.6, l=8, bf=-4, w=FOLD, eyes=1.1),
     add=nibble(0.60, 1.02, 7), story='creeps up, sniffs, and jumps back')
clip('sniffed', 1.5, STAND, None, R(0.22, body=(50, -14, 0), h=-1, head=(66, 8, 0), n=0.1, f=-14, u=-8, bf=-6, eyes=1.3, lx=-3), R(1.15, body=(50, -15, 0), h=-1, head=(66, 9, 0), n=0.1, f=-15, u=-9, bf=-6, eyes=1.3, lx=-3), add=blink(0.7, 1.2), story='leans away from a nose')
ST = dict(body=(64, 12, 0), h=-1, head=(60, 6, 0), n=0.8, f=20, u=-10, w=(0.18, 16, 0), eyes=0.55)
clip('stare', 3.2, STAND, None, R(0.6, 0.03, **ST), R(2.75, fluff=0.0 + 0.5, **ST), R(1.5, fluff=0.0), add=adds(shiver(1.7, 2.8, 1.1)), story='a staring match')
BOW = dict(body=(62, 30, 0), h=-1, bf=-10, head=(66, -8, 0), n=0.9, f=22, u=-60, w=(0.5, 45, -20), tail=(45, 0), feet=(24, 14))
_r, _a, _b = hop(1.45, 0.42, 50, yaw=55, head=45, happy=(1.0, 2.3))
clip('play_bow', 2.65, STAND, None, R(0.30, 0.02, **BOW), R(0.62, **BOW), R(0.76, 0.02, body=(62, 8, 0), h=0, head=(60, -4, 0), n=0.7, f=12, u=-14, w=(0.3, 30, 0), tail=(30, 0)), R(0.92, 0.02, **BOW), R(1.36, **BOW), _r, home(2.6),
     add=adds(wag(0.3, 1.5, 26, 6)), story='chase me')
clip('nuzzle', 3.4, STAND, None, R(0.35, 0.02, body=(62, 8, 0), h=-0.5, head=(66, 12, 0), n=0.7, f=22, u=-10, eyes=0.0), *[R(0.35 + 0.42 * i, head=(66, 12 - 9 * (i % 2), -4 + 8 * (i % 2)), n=0.7, f=22 - 5 * (i % 2), u=-10 + 6 * (i % 2), eyes=0.0) for i in range(1, 7)],
     R(2.95, body=(50, 0, 0), h=0, head=(40, 0, 10), n=0.4, eyes=0.0), add=adds(nibble(0.4, 1.1, 6), nibble(1.3, 1.95, 6), nibble(2.1, 2.75, 6)), story='nibbles a friend tidy')
SNUG = dict(LOAF, **P(body=(30, -4, 9), h=-7.6, head=(26, 6, 14), n=0.0, f=-10, u=-24, l=11, bl=7, eyes=0.0))
clip('snuggle_in', 1.6, SIT, SNUG, R(0.25, body=(30, -12, 8), h=-6.6, bl=6, head=(16, 0, 4), n=0.4, f=-14, u=-7), step(0.12, 'l', 5), R(0.45, body=(30, -12, -3), bl=3), step(0.52, 'l', 5), R(0.70, body=(30, -12, 9), bl=9, head=(22, 2, 16), n=0.3, f=-12, u=-10, l=8, eyes=0.5),
     R(1.05, bl=4, body=(30, -10, 5)), R(1.25, bl=8, body=(30, -6, 10)), add=wag(0.6, 1.3, 14), story='shuffles up and leans on a friend')
clip('snuggled', 4.0, SNUG, loop=True, still=9, add=breathing(4.0, 0.045, 4.0), story='dozing against a friend')
clip('bump', 1.5, dict(STAND, **walk_pose(0, 78, 48)), STAND,
     R(0.05, body=(76, -10, 0), h=0, head=(60, 6, 0), n=0.6, f=16, bf=4, hsq=0.93, eyes=0.0, w=(0.5, 50, 0), lp=0, rp=0, lu=0, ru=0),
     R(0.17, 0.02, body=(70, -26, 0), h=-7, head=(50, -8, 0), n=0.3, f=-14, u=-10, bf=-16, hsq=1.0, eyes=1.35, beak=0.4, w=(0.8, 72, 0), feet=(22, 30), lp=-18, rp=-18), R(0.55, body=(70, -24, 0), h=-7.2, head=(50, -4, 0), n=0.3, f=-14, u=-10, bf=-16, eyes=1.35, beak=0.1, w=(0.4, 36, 0), feet=(22, 30), lp=0, rp=0),
     R(0.62, eyes=0.0), R(0.92, eyes=0.0, w=FOLD, beak=0), R(1.02, eyes=1), R(1.18, body=(52, 18, 0), h=-2, head=(30, 10, 0), n=0.4, f=16, u=-10, bf=0, feet=(20, 14)), add=shake_head(0.6, 0.95, 18, 10), story='walks into someone and sits down')
CLIPS = C
