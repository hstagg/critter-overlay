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
SIT = dict(REST, **P(body=(30, -14, 0), h=-8.4, head=(14, 0, 0), n=0.4, f=-14, u=-14, tail=(8, 0), feet=(18, 38)))
LOAF = dict(REST, **P(body=(30, -6, 0), h=-7.6, head=(16, 8, 0), n=0.0, f=-10, u=-24, tail=(0, 0), eyes=0.78, feet=(18, 14), fluff=0.25, w=(0.14, 10, 0)))
NAP = dict(REST, **P(body=(66, 0, 0), h=-7.6, head=(-38, 24, -15), n=0.0, f=-16, u=-41, l=12, wl=(0.6, 68, 0), wr=FOLD, tail=(-5, 0), eyes=0.0, feet=(18, 14), fluff=0.5))
C = {}


def clip(name, T, start, end=None, *rows, **kw):
    C[name] = Clip('duckling', name, T, start, end, keys(*rows), **kw)
    return C[name]


# --- rests ---------------------------------------------------------------------------------------------------------
def blink(*at):
    def add(t, p):
        for a in at:
            k = abs(t - a)
            if k < 0.069:                                        # one drawing half shut on the way down and one on the way up
                p['eyes'] = min(p['eyes'], 0.0 if k < 0.034 else 0.62)
    return add


def adds(*fs):
    def add(t, p):
        for f in fs:
            f(t, p)
    return add


def breathing(period, amount, lift):
    def add(t, p):
        b = 0.5 - 0.5 * math.cos(TAU * t / period)
        late = 0.5 - 0.5 * math.cos(TAU * (t - 0.12) / period)
        p['sq'] += amount * b
        p['y'] += 40 * amount * b
        p['hu'] += lift * late
    return add


clip('stand', 3.0, STAND, loop=True, still=9, add=breathing(3.0, 0.035, 4.5), story='stands, breathing')
clip('sit', 3.0, SIT, loop=True, still=9, add=breathing(3.0, 0.035, 4.5), story='sits, breathing')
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


def wag(a, b, amp=20, hz=5.0):
    def add(t, p):
        p['tw'] += amp * math.sin(TAU * hz * (t - a)) * env(t, a, b, 0.08, 0.25)
    return add


clip('nap_to_sit', 1.75, NAP, SIT,
     R(0.30, eyes=0.35), R(0.42, eyes=0.35, head=(-38, 13, -15), n=0.0, f=-16, u=-33, l=12),
     R(0.68, body=(58, 0, 0), h=-7.4, head=(-36, -4, -4), n=0.6, u=0, wl=(0.2, 18, 0), eyes=0.55, fluff=0.7),
     R(0.95, body=(38, -8, 0), h=-6.8, head=(14, -6, 0), n=0.7, f=-8, u=0, wl=FOLD, eyes=0.0, beak=0.1, fluff=0.9), R(1.25, eyes=0.0, fluff=0.6),
     R(1.38, body=(30, -16, 0), h=-5.8, head=(14, -6, 0), n=0.75, f=-12, u=0, w=(0.1, 10, 0), eyes=1.2, beak=0, fluff=0.3),
     R(1.52, eyes=1.15, w=FOLD, fluff=0), add=adds(shake_head(0.98, 1.36), wag(1.35, 1.75, 16)), story='up comes the head, all fluff, and it wakes')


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
    ro, sh = ro * (1.15 + 0.5 * abs(math.cos(math.radians(yaw)))), sh * (1.1 + 0.5 * abs(math.cos(math.radians(yaw))))   # the roll is what a waddle is, and it is seen end on:
    hr += 0.5 * ro * abs(math.cos(math.radians(yaw)))                                                                      # there the head goes with it a little
    side = abs(math.sin(math.radians(yaw)))                            # side on, it is the dip on each foot and the rump that tell
    h, wg = h * (1 + 0.7 * side), wg * (1 + 0.7 * side)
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


VIEWS = {'walk': (78, 35, 1.0, 1.0), 'walk_towards': (0, 0, 1.4, 1.0), 'walk_away': (180, 180, 1.4, 1.5), 'walk_34': (40, 25, 1.2, 1.0), 'walk_34_away': (140, 94, 1.2, 1.3)}
for _n, _v in VIEWS.items():
    clip(_n, CYCLE, STAND, loop=True, add=walker(*_v), course=_v[0], story='waddles along', path=STRIDE / CYCLE)
WALK0, WALK6 = dict(STAND, **walk_pose(0, 78, 35)), dict(STAND, **walk_pose(0.5, 78, 48))
clip('stand_to_walk', 0.29, STAND, WALK0,
     R(0.10, body=(76, 5, -7), bl=-7, h=-0.8, head=(36, 4, 0), n=0.4, f=6, tail=(22, 8)),
     K(0.10, lu=0, la=12), K(0.20, lu=14, la=16, lp=10, yaw=77, fyaw=77, roll=-6), path=go_from(0.29, STRIDE / CYCLE), story='tips onto one foot and sets off')
clip('walk_to_stand', 0.42, WALK0, STAND,
     R(0.12, body=(77, 0, 4), h=-1.0, head=(37, 6, 0), n=0.4, f=14, bl=3, tail=(27, -8)),
     K(0.0, ru=0, rp=0), K(0.10, ru=10, ra=-4), K(0.20, ru=0, ra=12, rp=0, la=14, lp=0),
     R(0.27, body=(75, -3, -2), h=0.4, head=(36, -3, 0), n=0.45, f=-3, bl=-1, tail=(10, 14)), path=stop_in(0.42, STRIDE / CYCLE), story='pulls up; the head carries on a moment')
STANDR = dict(STAND, yaw=-74.0, fyaw=-74.0, hyaw=-35.0)
def dragged(t, p):
    """The tuft and the tail come round after the rest, go past, and settle."""
    late = 24 * math.sin(math.pi * min(1.0, max(0.0, t - 0.12) / 0.32)) - 9 * math.sin(math.pi * min(1.0, max(0.0, t - 0.44) / 0.18))
    p['roll'] += 7 * math.sin(TAU * (t - 0.06) / 0.34) * env(t, 0.05, 0.58, 0.08, 0.1)
    p['ts'] += late
    p['tw'] += late


clip('turn', 0.6, STAND, STANDR,
     R(0.10, body=(70, 3, 0), h=-2.2, head=(-6, 6, 0), n=0.3, u=-5, eyes=1.0), K(0.08, fyaw=76), K(0.21, fyaw=44), K(0.25, fyaw=40),
     R(0.30, body=(4, 0, 0), h=-1.6, head=(-20, 0, 0), n=0.45, eyes=0.0, tail=(15, 0)), K(0.23, eyes=1), K(0.267, eyes=0), K(0.333, eyes=0), K(0.37, eyes=1), K(0.38, fyaw=-28), K(0.42, fyaw=-32), R(0.45, body=(-54, 0, 0), head=(-34, 2, 0), eyes=1.0), K(0.54, fyaw=-74),
     K(0.08, lu=0), K(0.15, lu=15, lp=14), K(0.23, lu=0, lp=0, ru=0), K(0.31, ru=15, rp=14), K(0.40, ru=0, rp=0, lu=0), K(0.47, lu=12, lp=12), K(0.55, lu=0, lp=0),
     add=dragged, story='the head looks first and the body patters after it')


# --- looking and small moves, from SIT -------------------------------------------------------------------------------
clip('sit_and_look', 2.9, SIT, None,
     R(0.09, head=(16, 6, 0), n=0.3, f=-12, u=-8),
     R(0.27, body=(34, -14, 0), twist=True, head=(62, -4, 0), n=0.7, f=-12, u=-6, lx=-3), R(0.66, head=(62, -4, 0), n=0.7, f=-12, u=-6),
     R(0.78, head=(62, -4, 13), n=0.7, f=-12, u=-7, l=6), R(1.05, body=(34, -14, 0), twist=True, head=(62, -4, 13), n=0.7, f=-12, u=-7, l=6, lx=-3),
     R(1.19, head=(20, 9, 0), n=0.35, f=-12, u=-8, lx=0),
     R(1.36, body=(26, -14, 0), twist=True, head=(-31, -4, 0), n=0.75, f=-12, u=-6, lx=3), R(2.35, body=(26, -14, 0), twist=True, head=(-31, -4, 0), n=0.75, f=-12, u=-6, lx=3),
     add=adds(blink(0.12, 1.2, 2.5), wag(1.75, 2.3, 18)), story='something over there? no. over here?')
clip('listen', 1.5, SIT, None,
     R(0.12, head=(14, -4, 0), n=0.75, f=-14, u=-6, eyes=1.22), R(0.26, head=(14, -4, 0), n=0.75, f=-14, u=-6),
     R(0.40, body=(30, -14, -5), twist=True, head=(8, 0, 32), n=0.6, f=-14, u=-8, l=14), R(0.74, body=(30, -14, -5), twist=True, head=(8, 0, 32), n=0.6, f=-14, u=-8, l=14),
     R(0.96, body=(30, -14, 5), twist=True, head=(20, 0, -28), n=0.6, f=-14, u=-8, l=-12), R(1.24, body=(30, -14, 5), twist=True, head=(20, 0, -28), n=0.6, f=-14, u=-8, l=-12, eyes=1.22),
     add=blink(1.36), story='what was that?')
LOOKS = {'look_ahead': dict(head=(58, 0, 0), n=0.65, f=-12, u=-6), 'look_behind': dict(body=(24, -14, 0), twist=True, head=(-42, 0, 0), n=0.65, f=-12, u=-6),
         'look_down': dict(head=(14, 26, 0), n=0.2, f=0, u=-14), 'look_up': dict(head=(-8, -8, 34), n=0.7, f=-14, u=-7, l=14),
         'look_cross': dict(body=(30, -20, 0), twist=True, head=(6, 14, 0), n=0.1, f=-20, u=-4, eyes=1.2, ly=3)}
for _n, _r in LOOKS.items():
    clip(_n, 1.5, SIT, None, R(0.05, lx=-3 if 'ahead' in _n else 3 if 'behind' in _n else 0), R(0.20, **_r), R(1.25, **_r), add=blink(1.36), story='follows the pointer with its head')
clip('tuft_flick', 0.75, SIT, None,
     R(0.08, head=(14, 0, 17), n=0.35, f=-14, u=-8, l=5, eyes=0.0), R(0.18, head=(14, 0, -13), n=0.35, f=-14, u=-8, l=-4), R(0.27, head=(14, 0, 8), n=0.4, f=-14, u=-7, l=2, eyes=0.0),
     R(0.36, head=(14, 0, -3), n=0.4, f=-14, u=-7), R(0.42, eyes=1), add=lambda t, p: p.update(ts=p['ts'] + 24 * math.sin(TAU * t / 0.27) * env(t, 0.02, 0.7, 0.05, 0.35)), story='a fly on its head')
clip('yawn', 1.9, SIT, None,
     R(0.24, body=(30, -10, 0), h=-7, head=(20, 12, 0), n=0.05, f=-10, u=-12, eyes=0.45),
     R(0.62, body=(30, -20, 0), h=-5.8, head=(26, -22, 3), n=0.85, f=-18, u=-4, w=(0.2, 20, -15), eyes=0.0, beak=0.7, fluff=0.15),
     R(0.80, body=(30, -22, 0), h=-5.4, head=(26, -27, 6), n=0.95, f=-20, u=-2, w=(0.3, 28, -25), beak=2.1, fluff=0.3), R(1.12, body=(30, -22, 0), h=-5.4, head=(26, -26, 6), n=0.95, f=-20, u=-2, w=(0.3, 28, -25), beak=2.0, fluff=0.3),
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


def choo(t0):
    """One small cloud off the end of its beak, down and away along the way the beak points."""
    def fx(t, p):
        a = (t - t0) / 0.30
        if not 0 < a < 1:
            return ()
        k = 1 - (1 - a) ** 2
        return tuple((p['x'] - 62 - (40 * k) * f, 52 - 34 * k + d, p['z'] + 112.0, max(0.8, q * math.sin(math.pi * min(1, a * 0.85 + 0.15)))) for f, d, q in ((1.0, 0, 9), (0.7, 8, 6), (0.45, -4, 5)))
    return fx


clip('sneeze', 1.2, SIT, None,
     R(0.17, body=(30, -16, 0), h=-6.2, head=(28, -10, 0), n=0.5, f=-14, u=-7, eyes=0.45, beak=0.25), R(0.26, body=(30, -14, 0), head=(28, -5, 0), n=0.45, f=-13, u=-8, beak=0.1),
     R(0.48, body=(30, -24, 0), h=-5, head=(30, -23, 0), n=0.9, f=-32, u=-6, w=(0.2, 20, -20), eyes=0.0, beak=0.55), R(0.59, body=(30, -25, 0), h=-5, head=(30, -25, 0), n=0.9, f=-34, u=-6, eyes=0.0, beak=0.6),
     R(0.68, body=(30, 14, 0), h=-5.6, head=(34, 34, 0), n=0.3, f=22, u=-30, w=(0.6, 50, -35), tail=(42, 0), eyes=0.0, beak=1.5, fluff=0.5), R(0.76, body=(30, 14, 0), h=-5.6, head=(34, 32, 0), n=0.3, f=23, u=-31, eyes=0.0, beak=1.2),
     R(0.88, body=(30, -9, 0), h=-6.2, head=(26, -4, 0), n=0.45, f=-14, u=-6, w=(0.1, 10, 0), tail=(6, 14), eyes=1.25, beak=0.0, fluff=0.1), R(1.06, eyes=1.25, w=FOLD, fluff=0),
     add=blink(1.08), fx=choo(0.67), story='ah... ah... CHOO, and it surprises itself')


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


def flaps(a, b, hz=6.0, top=(1, 118, -10), bottom=(0.95, 38, 8), up=5.0, far=0.0):
    """far: how much lower the far wing stops, so that the head never hides it."""
    def add(t, p):
        k = env(t, a, b, 0.10, 0.14)
        c = 0.5 + 0.5 * math.cos(TAU * hz * (t - a) + 0.5 * math.sin(TAU * hz * (t - a)))        # down quicker than up
        for w in ('wl', 'wr'):
            for j, q in enumerate('srw'):
                v = (top[j] - (far if w + q == 'wrr' else 0)) * c + bottom[j] * (1 - c)
                p[w + q] = p[w + q] * (1 - k) + v * k
        d = up * (1 - c) * k
        p['y'] += d
        p['hu'] += (0.6 if up < 8 else 0.85) * d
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
     R(0.52, 0.03, body=(18, 4, 0), h=-3, head=(12, 8, 0), n=0.0, u=-10, w=(0.15, 12, 0), feet=(24, 12), tail=(10, 0), eyes=0.0), K(0.22, fluff=0.0), K(0.46, fluff=1.0),
     R(0.88, body=(18, 5, 0), h=-3, head=(12, 8, 0), n=0.0, u=-10, w=(0.15, 12, 0), fluff=1.1),
     R(1.04, 0.02, body=(18, 10, 0), h=-5, head=(10, 9, 0), n=0.0, u=-16, w=(0.4, 25, -20), tail=(30, 0), eyes=0.0, fluff=0.8),
     R(1.24, 0.02, body=(18, -22, 0), h=5, head=(10, -10, 0), n=1.0, f=-8, u=6, w=(1, 100, -10), tail=(-15, 0), lp=14, rp=14, fluff=0.45, eyes=1.1), K(1.36, fluff=0.2),
     R(2.05, body=(18, -20, 0), h=5, head=(10, -8, 0), n=1.0, f=-8, u=5, w=(1, 80, 0), lp=12, rp=12, fluff=0.1),
     R(2.24, 0.02, body=(18, 6, 0), h=-4, head=(12, 8, 0), n=0.2, u=-12, w=(0.5, 40, 0), tail=(20, 0), lp=0, rp=0, eyes=0.0, fluff=0.1),
     R(2.38, body=(22, 0, 8), h=-2, head=(16, 0, -2), n=0.4, wl=(0.3, 25, 0), wr=(0.1, 8, 0), eyes=0.3, fluff=0), R(2.50, body=(28, 0, -6), h=-1, head=(18, 0, 2), wl=(0.1, 8, 0), wr=(0.3, 25, 0), eyes=1),
     R(2.62, body=(36, 0, 3), h=0, w=FOLD, feet=(20, 12)), step(2.52, 'l', 5), step(2.64, 'r', 5),
     K(1.30, happy=0), K(1.301, happy=1), K(2.10, happy=1), K(2.101, happy=0), K(2.68, happy=0), K(2.681, happy=1), K(3.0, happy=1), K(3.001, happy=0),
     add=adds(shiver(0.42, 1.0, 2.0), flaps(1.24, 2.12), wag(2.6, 3.1, 24, 6)), story='puffs up like a dandelion, stands tall, flaps and settles')
clip('stretch', 3.5, STAND, None,
     R(0.25, 0.02, body=(56, 0, -8), h=-1, head=(30, 4, 0), n=0.3, bl=-8, eyes=0.5, lp=8), step(0.10, 'r', 5),
     R(0.62, 0.03, body=(50, 6, -10), h=0, head=(34, -4, -4), n=0.6, f=8, u=0, bl=-9, wl=(0.65, 74, -30), tail=(10, -20), la=-28, lo=30, lu=3, lp=30, eyes=0.4),
     R(1.00, 0.03, body=(46, 10, -12), h=1, head=(34, -8, -6), n=0.8, f=16, u=0, bl=-10, wl=(1, 88, -20), tail=(0, -30), la=-54, lo=40, lu=9, lp=52, eyes=0.0, beak=0.25),
     R(1.42, 0.0, body=(46, 11, -12), h=1.2, head=(34, -9, -6), n=0.85, f=19, u=0, bl=-10, wl=(1, 94, -20), tail=(-2, -32), la=-58, lo=42, lu=10, lp=55, eyes=0.0, beak=0.25),
     R(1.68, 0.02, body=(50, 0, 0), h=-1, head=(32, 0, 0), n=0.4, bl=0, wl=(0.3, 20, -20), wr=FOLD, tail=(15, 0), la=12, lo=20, lu=0, lp=0, eyes=1, beak=0.0),
     R(1.92, 0.02, body=(44, 12, 0), h=-5, head=(34, 8, 0), n=0.2, f=4, u=-14, w=(0.3, 25, -30), tail=(25, 0), eyes=0.5),
     R(2.28, 0.03, body=(36, 26, 0), h=2, head=(38, 14, 0), n=1.0, f=38, u=-32, bf=-8, w=(0.8, 132, -12), tail=(42, 0), lp=10, rp=10, eyes=0.0, beak=0.35),
     R(2.68, 0.0, body=(36, 27, 0), h=2.4, head=(38, 15, 0), n=1.0, f=40, u=-33, bf=-8, w=(0.9, 142, -10), tail=(45, 0), lp=12, rp=12, eyes=0.0, beak=0.6),
     R(2.95, 0.02, body=(46, -4, 0), h=-1, head=(22, -5, 0), n=0.4, bf=0, w=(0.3, 40, 0), tail=(10, 0), lp=0, rp=0, eyes=1, beak=0.0), R(3.10, w=(0.12, 10, 0)), R(3.16, w=(0.2, 18, 0)), R(3.24, w=FOLD),
     K(3.08, happy=0), K(3.081, happy=1), K(3.4, happy=1), K(3.401, happy=0),
     add=adds(shiver(1.05, 1.5, 0.9), shiver(2.32, 2.76, 0.9), wag(3.0, 3.5, 20)), story="oh that's good. and the other bit")


def rub(a, b, hz=6.0):
    def add(t, p):
        s = math.sin(TAU * hz * (t - a)) * env(t, a, b, 0.08, 0.1)
        p['lu'] += 15 * s
        p['la'] += 5 * s
        p['hroll'] += -4 * s
        p['hu'] += 2.5 * s
        p['ts'] += 6 * math.sin(TAU * hz * (t - a) - 1.2) * env(t, a, b, 0.08, 0.1)
        p['wrr'] += 6 * s
    return add


SCR = dict(lo=66, la=34, lu=82, lp=-80, lt=-90)
clip('scratch', 2.1, STAND, None,
     R(0.18, 0.02, body=(68, 0, -10), h=0, head=(28, 2, -4), n=0.4, bl=-9, wr=(0.1, 10, 0), lp=10, ro=14, lt=0),
     K(0.23, lo=50, la=42, lu=20, lp=-20, lt=-40), K(0.29, lo=56, la=54, lu=48, lp=-60, lt=-65), K(0.35, lo=64, la=50, lu=72, lp=-78, lt=-88), R(0.44, 0.02, body=(66, -6, -14), h=-1, head=(24, 8, 22), n=0.15, f=14, u=-14, l=6, bl=-13, wl=(0.05, 0, -15), wr=(0.5, 48, 0), tail=(0, -20), eyes=0.45, **SCR), K(1.61, lo=50, la=42, lu=20, lp=-20, lt=-40), K(1.55, lo=56, la=54, lu=48, lp=-60, lt=-65), K(1.49, lo=64, la=50, lu=72, lp=-78, lt=-88),
     R(0.56, 0.02, body=(66, -8, -14), h=-1, head=(24, 10, 33), n=0.05, f=16, u=-20, l=8, bl=-13, eyes=0.0, beak=0.2, **SCR), R(0.98, body=(66, -8, -14), h=-1, head=(24, 10, 33), n=0.05, f=16, u=-20, l=8, bl=-13, wr=(0.5, 48, 0), eyes=0.0, beak=0.2, **SCR),
     R(1.08, body=(66, -6, -3), h=-1.5, head=(22, 4, 20), n=0.2, f=14, u=-14, l=5, bl=-6, wr=(0.85, 86, 0), eyes=1.25, beak=0.35, lo=60, la=24, lu=56, lp=-60, lt=-70), R(1.24, body=(66, -8, -15), h=-1, head=(24, 10, 33), n=0.05, f=16, u=-20, l=8, bl=-13, wr=(0.5, 48, 0), eyes=0.0, beak=0.2, **SCR),
     R(1.44, head=(24, 10, 33), n=0.05, f=16, u=-20, l=8, bl=-13, **SCR),
     R(1.66, 0.02, body=(68, 0, -3), h=0, head=(28, 0, 0), n=0.4, bl=-2, wl=FOLD, wr=(0.2, 15, 0), tail=(15, 0), eyes=0.0, beak=0, lo=20, la=12, lu=0, lp=0, lt=0), R(1.86, wr=FOLD, ro=20, eyes=0.0), R(1.93, eyes=1),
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
     R(0.22, 0.02, body=(20, 10, 0), h=-4, head=(10, 16, 0), n=0.0, u=-14, w=(0.2, 18, 0), feet=(25, 12), tail=(10, 0), eyes=0.0, fluff=0.7), step(0.06, 'l', 5),
     R(0.46, body=(20, 6, 0), twist=True, h=-3, head=(12, 6, 0), n=0.3, u=-4, w=(0.25, 20, 0), eyes=0.0, fluff=0.9), R(0.82, body=(20, 6, 0), twist=True, h=-2, head=(12, 4, 0), n=0.3, u=-3, w=(0.25, 20, 0), eyes=0.0, fluff=0.9),
     R(1.06, body=(24, -6, 0), h=1, head=(14, -4, 0), n=0.6, w=(0.12, 10, 0), eyes=0.0, fluff=0.45), R(1.14, eyes=1.0, w=(0.2, 16, 0)), R(1.24, w=FOLD), K(1.32, fluff=0), step(1.24, 'l', 5), step(1.36, 'r', 5), R(1.40, feet=(20, 12)),
     add=shaking, story='shakes from head to tail, then a wag to finish')
PK = dict(feet=(23, 12))
clip('peck_ground', 1.9, STAND, None,
     R(0.17, body=(52, -2, 0), h=0, head=(44, 9, 21), n=0.6, l=5, ly=-3), R(0.34, body=(52, -2, 0), h=0, head=(44, 9, 21), n=0.6, l=5, ly=-3),
     R(0.50, 0.01, body=(58, 20, 0), h=-1, head=(56, 24, 0), n=0.8, f=34, u=-52, bf=-10, w=(0.1, 10, -20), tail=(38, 0), beak=0.4, ly=0, **PK),
     R(0.58, 0.0, body=(58, 29, 0), h=-2, head=(60, 54, 0), n=1.0, f=36, u=-73, bf=-14, tail=(48, 0), eyes=1.0, beak=0.0), R(0.61, head=(60, 54, 0), n=1.0, f=36, u=-73, eyes=0.0),
     R(0.71, 0.0, body=(58, 26, 0), h=-1.6, head=(59, 30, 0), n=1.0, f=38, u=-46, bf=-13, tail=(42, 9), eyes=1.0, beak=0.4), R(0.79, 0.0, body=(58, 29, 0), h=-2, head=(56, 54, 0), n=1.0, f=39, u=-73, l=6, bf=-14, tail=(48, -8), eyes=0.0, beak=0.0),
     R(0.88, 0.0, body=(58, 26, 0), h=-1.6, head=(60, 30, 0), n=1.0, f=36, u=-46, bf=-13, tail=(42, 9), eyes=1.0, beak=0.4), R(0.96, 0.0, body=(58, 29, 0), h=-2, head=(61, 54, 6), n=1.0, f=34, u=-73, bf=-14, tail=(48, 0), eyes=0.45, beak=0.15), R(1.10, body=(58, 29, 0), h=-2, head=(61, 54, 6), n=1.0, f=34, u=-73, bf=-14, tail=(48, 0), beak=0.15),
     R(1.34, 0.03, body=(50, -8, 0), h=1, head=(36, -24, 0), n=0.9, f=-4, u=2, bf=0, w=FOLD, tail=(5, 0), eyes=0.0, beak=0.5), R(1.43, beak=0.08), R(1.50, beak=0.35), R(1.57, beak=0.0, head=(30, -14, 0), n=0.5, sq=1.0), R(1.63, sq=1.05), R(1.75, sq=1.0, feet=(20, 12)),
     K(1.36, happy=0), K(1.361, happy=1), K(1.78, happy=1), K(1.781, happy=0), add=wag(1.45, 1.9, 20), story='spots a crumb, tips over, dab dab dab, swallows')


# --- a hop, and what is built on it --------------------------------------------------------------------------------
AIR = {'ground': 0.0}


def hop(t0, air, high, yaw=20, head=10, happy=None, wide=26, hold=0.05, eyes=1.15, star=False):
    """Crouch, push, air, land, rebound: rows from t0 (the crouch's start) and when it leaves and lands. `high` is how far up
    it goes; the drawing rises with it, and the record says so (the game may move the window instead)."""
    a = t0 + 0.21 + hold                                             # leaves the floor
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
def waving(t, p):
    """Its left wing up and waving, through both cheeps."""
    k = env(t, 1.06, 2.0, 0.16, 0.2)
    for c, v in (('wls', 1.0), ('wlr', 104 + 24 * math.sin(TAU * 3.2 * (t - 1.06))), ('wlw', 6.0)):
        p[c] = p[c] * (1 - k) + v * k


_r, _a, _b = hop(0.22, 0.36, 44, yaw=12, head=4, happy=(0.36, 2.15))
clip('hello', 2.3, STAND, None, R(0.10, body=(30, -5, 0), h=1.5, head=(8, -5, 0), n=1.0, eyes=1.3), R(0.20, body=(24, -5, 0), h=1.5, head=(6, -5, 0), n=1.0, eyes=1.3), _r,
     R(1.34, body=(14, 14, 0), h=-2, head=(6, 20, 0), n=0.2, f=8, u=-14, w=(0.3, 25, 0), beak=0), R(1.46, body=(14, -8, 0), h=1, head=(6, -10, 0), n=0.7, u=2, beak=0.65),
     R(1.60, body=(14, 14, 0), h=-2, head=(6, 20, 0), n=0.2, f=8, u=-14, w=(0.3, 25, 0), beak=0), R(1.74, body=(16, -8, 0), h=1, head=(8, -10, 0), n=0.7, u=2, beak=0.65), R(1.95, w=FOLD, beak=0), home(2.25),
     add=adds(wag(1.05, 2.3, 22), waving), story="it's you!")
_q, _, _c = hop(0.02, 0.30, 34, yaw=6, head=2, wide=28, hold=0.02, eyes=1.0)                 # one to warm up,
_q = [k for k in _q if k[0] <= _c]
_r, _a, _b = hop(_c - 0.04, 0.64, 108, yaw=6, head=2, happy=(_c + 0.24, _c + 2.0), wide=28, hold=0.10, star=True, eyes=0.0)      # and the big one, right round


def spun(t, p):
    for c in ('yaw', 'fyaw', 'hyaw'):
        p[c] += 360 * smooth((t - _a - 0.05) / 0.44) if t < _a + 0.49 else 0


clip('celebrate', _b + 1.04, STAND, None, _q, [k for k in _r if k[0] > _c], R((_a + _b) / 2, beak=1.0), R(_a, beak=0.1), R(_b, beak=0.3), R(_b + 0.2, beak=0.0),
     R(_b + 0.36, body=(10, 0, 8), head=(6, 0, -3), n=0.4, bl=6), K(_b + 0.30, ru=0), K(_b + 0.36, ru=14), K(_b + 0.42, ru=0), R(_b + 0.52, body=(12, 0, -8), head=(8, 0, 3), n=0.4, bl=-6), K(_b + 0.46, lu=0), K(_b + 0.52, lu=14), K(_b + 0.58, lu=0),
     home(_b + 1.02), add=adds(spun, wag(_b + 0.24, _b + 1.04, 30)), story='a hop, a great big one right round, and a wag')
# On its own: the tail is the star, so it is turned to show it
RUMP = dict(body=(100, 9, 0), h=-1, head=(58, -8, 0), n=0.6, f=6, u=-2, tail=(20, 0))          # side on: from behind, its tail is a small fist


def wagging(t, p):
    s = math.sin(TAU * 3.3 * (t - 0.24)) * env(t, 0.24, 1.30, 0.08, 0.2)
    p['tw'] += 30 * s
    p['tp'] += 34 * s
    p['bl'] += 6 * s                                                     # the rump goes the other way
    p['roll'] += 5 * s


clip('tail_wag', 1.7, STAND, None, step(0.06, 'l', 6), step(0.17, 'r', 6), K(0.04, fyaw=74), K(0.28, fyaw=92), R(0.24, 0.03, **RUMP), R(1.26, **RUMP),
     K(0.34, happy=0), K(0.341, happy=1), K(1.30, happy=1), K(1.301, happy=0), step(1.30, 'l', 6), step(1.42, 'r', 6), K(1.28, fyaw=92), K(1.54, fyaw=74),
     add=wagging, story='sticks its rump out and wags the whole back half')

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
clip('held', 0.67, HELD, loop=True, add=paddle(0.67), story='dangles, paddling the air')
HELD = C['held'].raw(0.0)                     # a loop is met on its first drawing, paddles and all, not on the pose it is built from
clip('pick_up', 0.34, STAND, HELD, R(0.10, 0.0, body=(20, -10, 0), h=10, head=(10, -10, 0), n=0.95, u=26, w=(1, 86, 0), tail=(-30, 0), eyes=1.35, beak=0.7, lu=6, ru=6, lp=40, rp=40, sq=1.10),
     R(0.22, w=(0.8, 60, 0), eyes=1.3, beak=0.3), story='oh!')
THROWN = dict(REST, **P(body=(10, 0, 0), head=(4, -4, 0), n=0.2, u=34, f=-8, lu=42, ru=42, w=(1, 90, 0), tail=(20, 0), feet=(31, 14), lp=-28, rp=-28, eyes=1.3, beak=0.75, y=108, tf=26.0))
clip('thrown', 0.25, THROWN, loop=True, add=lambda t, p: p.update(wlr=90 + 24 * math.sin(TAU * t / 0.125), wrr=90 - 24 * math.sin(TAU * t / 0.125), lu=42 + 6 * math.sin(TAU * t / 0.25), ru=42 - 6 * math.sin(TAU * t / 0.25), ts=9 * math.sin(TAU * t / 0.125)),
     story='a fluffy cannonball that has regretted this')
FALL = dict(REST, **P(body=(20, -8, 0), h=20, head=(10, 8, 0), n=0.5, u=49, w=(1, 100, -10), tail=(25, 0), feet=(31, 20), lu=54, ru=54, lp=-10, rp=-10, eyes=1.3, beak=0.35))
clip('falling', 0.25, FALL, loop=True, add=lambda t, p: (flaps(-9, 99, 8.0, (1, 106, 6), (1, 52, 10), 3.0)(t, p), p.update(la=p['la'] + 16 * math.sin(TAU * t / 0.25), ra=p['ra'] - 16 * math.sin(TAU * t / 0.25), lu=p['lu'] + 12 * math.sin(TAU * t / 0.25), ru=p['ru'] - 12 * math.sin(TAU * t / 0.25),
                                                                              lp=p['lp'] + 26 * math.sin(TAU * t / 0.25), rp=p['rp'] - 26 * math.sin(TAU * t / 0.25))),
     story='coming down on stubby wings that nearly work')
FALLING = C['falling'].raw(0.0)
clip('landing', 1.0, FALLING, STAND, K(1 / 30, y=FALLING['y'] - 25, hu=FALLING['hu'] - 24, lu=FALLING['lu'] - 25, ru=FALLING['ru'] - 25),      # it is still falling when it gets there
     K(2 / 30, y=66, hu=147, lu=5, ru=5, lp=-8, rp=-8, wls=1, wrs=1, wlr=118, wrr=118), K(3 / 30, y=53, hu=130, lu=0, ru=0), K(4 / 30, y=45, hu=117),
     R(0.16, 0.02, body=(24, 14, 0), h=-8.5, head=(14, 15, 0), n=0.0, u=-24, w=(0.9, 62, 0), feet=(33, 34), tail=(-5, 0), eyes=0.0, beak=0.5, sq=0.84, lp=0, rp=0),
     R(0.30, 0.02, body=(30, 0, 0), h=4, head=(18, -6, 0), n=0.6, u=8, w=(0.8, 82, 0), tail=(15, 0), eyes=1.25, beak=0.2, sq=1.07, lu=6, ru=6, lp=18, rp=18, feet=(28, 16)),
     R(0.43, 0.02, body=(36, 5, 3), h=-2.4, head=(20, 5, -2), n=0.3, u=-6, w=(0.4, 30, 0), feet=(27, 12), lu=0, ru=0, lp=0, rp=0, tail=(4, 0), eyes=1.0, beak=0.0, sq=0.98),
     K(0.47, fyaw=30), step(0.47, 'r', 14), R(0.60, 0.02, body=(56, -1, 5), h=0.5, head=(28, -3, 2), n=0.5, w=(0.1, 8, 0), tail=(20, 18), sq=1.0), K(0.61, fyaw=54), step(0.63, 'l', 14), K(0.78, fyaw=STAND['fyaw']), R(0.80, w=FOLD), home(0.96), story='bounces on its tummy, and two steps to sort its feet out')


def seeing_stars(a, b, turn=240):
    """Stars round its head from a to b."""
    return lambda t, p: p.update(stars=env(t, a, b, 0.2, 0.15), starp=turn * t)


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
     add=adds(swimming, seeing_stars(0.25, 2.5), shake_head(2.42, 2.74, 24, 12), wag(2.75, 3.0, 14)), story='the room is going round')

# thrown, it does not get up first: down, flat, and round goes the room
clip('crash', 3.0, FALLING, STAND, K(1 / 30, y=FALLING['y'] - 25, hu=FALLING['hu'] - 24, lu=FALLING['lu'] - 25, ru=FALLING['ru'] - 25),
     K(2 / 30, y=66, hu=147, lu=5, ru=5, lp=-8, rp=-8, wls=1, wrs=1, wlr=118, wrr=118), K(3 / 30, y=53, hu=130, lu=0, ru=0), K(4 / 30, y=45, hu=117),
     R(0.17, 0.0, body=(22, 12, 0), h=-9, head=(12, 15, 0), n=0.0, u=-25, w=(0.9, 58, 0), feet=(34, 26), tail=(-5, 0), eyes=0.0, beak=0.5, sq=0.80, lp=0, rp=0), R(0.24, body=(22, 12, 0), h=-9, head=(12, 15, 0), n=0.0, u=-25, eyes=0.0, sq=0.80),
     R(0.40, 0.02, body=(18, 0, 0), h=-1, head=(10, 0, 0), n=0.6, w=(0.5, 42, 0), feet=(30, 12), eyes=0.62, beak=0.2, sq=1.03), K(0.50, sq=1.0),
     *[step(0.50 + 0.48 * i, 'lr'[i % 2], 11, 0.2) for i in range(4)],
     R(2.30, body=(18, 0, 0), h=-2, head=(10, 2, 0), n=0.4, w=(0.45, 34, 0), eyes=0.55, beak=0.2), R(2.40, eyes=0.0, beak=0.0), R(2.72, eyes=0.0), R(2.78, eyes=1.25, w=FOLD), home(2.98),
     add=adds(lambda t, p: swimming(max(0.0, t - 0.06), p), seeing_stars(0.22, 2.5), shake_head(2.42, 2.74, 24, 12), wag(2.75, 3.0, 14)), story='thump. the room is going round')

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


CLIMB_T, REACH = 0.4, 50.0                    # a stride of 46 up the wall


def climbing(t, p):
    """Real ducklings do this: they run up a slope too steep for them by flapping. The wall is its floor (`wall`), its feet
    patter up it, both wings beat once a step, and the head keeps itself nearly upright."""
    f = t / CLIMB_T
    for k, o in (('l', 0.0), ('r', 0.5)):
        a = (f + o) % 1.0
        if a < 0.6:
            p[k + 'a'], p[k + 'u'] = -4 + REACH * (0.3 - a), 0.0
            p[k + 'p'] = 14 * smooth((a - 0.48) / 0.12)
        else:
            q = (a - 0.6) / 0.4
            p[k + 'a'] = -4 + REACH * 0.6 * (smooth(q) - 0.5)
            p[k + 'u'] = 15 * math.sin(math.pi * q)
            p[k + 'o'] += (44 if k == 'l' else 12) * math.sin(math.pi * q) ** 0.6      # out round the belly on its way up: the near one shows
            p[k + 'p'] = 14 * (1 - q) ** 2 + 16 * math.sin(math.pi * q)
    s, beat = math.sin(TAU * f), math.cos(TAU * 2 * f)
    for w in ('wl', 'wr'):
        p[w + 'r'] = 104 + 52 * beat
    p['roll'] += 6 * s
    p['y'] += 3 * math.sin(TAU * 2 * f)
    p['bf'] += 3.5 * math.sin(TAU * 2 * f + 0.6)
    p['hf'] += 2 * math.sin(TAU * 2 * f)
    p['hroll'] += 5 * math.sin(TAU * f - 0.8)
    p['tp'] += 8 * math.sin(TAU * 2 * f - 1)


CLIMB = dict(REST, wall=90.0, yaw=60.0, fyaw=80.0, y=54.0, hu=74.0, hf=102.0, hyaw=38.0, hpitch=22.0, hroll=-80.0, pitch=26.0, tp=90.0, wls=1.0, wrs=1.0, wlr=74.0, wrr=74.0,
             wlw=14.0, wrw=14.0, eyes=1.1, beak=0.15, lo=15.0, ro=15.0)
CLIMB0 = dict(CLIMB)
climbing(0.0, CLIMB)
clip('climb', CLIMB_T, CLIMB, loop=True, add=lambda t, p: (p.update({c: CLIMB0[c] for c in CLIMB0}), climbing(t, p)), path=REACH / CLIMB_T, story='runs up the wall, flapping for all it is worth')

# --- perks ------------------------------------------------------------------------------------------------------------
def bop(t, p):
    beat = t / 0.5
    k = env(t, 0.0, 99, 0.001, 0.001)
    side = 1.0 if int(beat) % 2 == 0 else -1.0
    s = math.sin(math.pi * beat + math.pi / 2 * 0.0)
    sw = math.cos(math.pi * beat)                                    # + over L on even beats
    turnk = env(beat, 5.4, 8.0, 0.8, 0.8) if beat < 8 else 0
    quiet = 1 - turnk
    p['roll'] += 13 * sw * quiet
    p['bl'] += 17 * sw * quiet
    p['hl'] += -4 * sw * quiet
    p['hroll'] += -10 * math.cos(math.pi * beat - 0.5) * quiet
    dip = abs(math.cos(math.pi * beat)) ** 2.2
    p['y'] += (3.0 - 9.5 * dip) * quiet
    p['hu'] += (3.0 - 12 * dip) * quiet
    p['hf'] += 11 * dip * quiet
    p['wls'], p['wrs'] = 0.45 + 0.2 * sw, 0.45 - 0.2 * sw
    p['wlr'], p['wrr'] = 42 + 30 * sw, 42 - 30 * sw
    up = env(beat, 2.55, 3.45, 0.3, 0.3)                            # both wings up on the fourth beat
    for q in ('wl', 'wr'):
        p[q + 's'] += (1 - p[q + 's']) * up
        p[q + 'r'] += (98 - p[q + 'r']) * up                       # and no higher, or the head hides them
    p['ru'] += 17 * max(0, sw) * quiet
    p['rp'] -= 10 * max(0, sw) * quiet
    p['lu'] += 17 * max(0, -sw) * quiet
    p['lp'] -= 10 * max(0, -sw) * quiet
    p['tw'] += -20 * sw * quiet + 38 * math.sin(TAU * 4 * t) * turnk
    p['bl'] -= 5 * math.sin(TAU * 4 * t) * turnk
    p['yaw'] += -128 * turnk
    p['fyaw'] += -128 * turnk
    p['hyaw'] += -26 * turnk
    if turnk > 0.02:
        for f_, o in (('l', 0), ('r', 0.5)):
            q = (beat * 2 + o) % 1.0
            p[f_ + 'u'] += 8 * math.sin(math.pi * q) * (1 if 0.06 < turnk < 0.94 else 0)
    p['tp'] += 14 * turnk
    p['happy'] = 1.0


GROOVE = dict(REST, **P(body=(14, 0, 0), h=0, head=(8, 3, 0), n=0.4, feet=(25, 12)))
clip('dance', 4.0, GROOVE, loop=True, add=bop, story='a proper little duck bop')
GROOVE = C['dance'].raw(0.0)
clip('dance_in', 0.4, STAND, GROOVE, step(0.06, 'l', 6), step(0.2, 'r', 6), R(0.14, body=(30, 0, 5), h=-2, head=(14, 4, 0), n=0.3, u=-4), story='finds the beat')
clip('dance_out', 0.6, GROOVE, STAND, home(0.56), R(0.16, h=-2, head=(12, 4, 0), n=0.3, u=-4), add=wag(0.1, 0.6, 20), story='and stops')
HOVER = dict(REST, **P(body=(40, -20, 0), h=20, head=(20, -2, 0), n=0.6, f=4, u=52, w=(1, 80, 0), tail=(6, 0), feet=(17, 0), lu=34, ru=34, lp=34, rp=34, eyes=1.2, beak=0.2))


FAR = 46.0                                                            # so much lower the far wing stops than the near one, clear of the head


def hover(t, p):
    flaps(-9, 99, 5.0, (1, 108, 4), (1, 20, 14), 11.0, FAR)(t, p)       # every stroke throws the whole of it up
    late = 0.5 - 0.5 * math.cos(TAU * 5 * (t - 0.06))
    p['lu'], p['ru'] = p['lu'] + 7 * late, p['ru'] + 7 * late         # the legs trail it
    s = math.sin(TAU * t / 1.0)
    p['roll'] += 6 * s
    for q in ('y', 'hu'):
        p[q] += 7 * math.sin(TAU * t / 1.0 - 1.2)                    # and it drifts up and down, slower than it beats
    for q in ('lu', 'ru'):
        p[q] += 6 * math.sin(TAU * t / 1.0 - 1.6)
    p['la'], p['ra'] = p['la'] - 13, p['ra'] - 13
    p['hroll'] -= 3 * s
    p['la'] += 9 * s
    p['ra'] -= 9 * s


clip('fly', 1.0, HOVER, loop=True, add=hover, story="a bumblebee: it shouldn't work, but it does")
HOVER = C['fly'].raw(0.0)
clip('take_off', 0.95, STAND, HOVER,
     R(0.10, body=(44, -6, 0), h=0.6, head=(22, -18, 0), n=0.8, eyes=1.1), R(0.28, body=(40, 12, 0), h=-7.5, head=(20, 6, 0), n=0.0, u=-24, feet=(25, 12), tail=(30, 0), sq=0.90), R(0.52, body=(40, 12, 0), h=-7.5, head=(20, -4, 0), n=0.0, u=-24, feet=(25, 12), sq=0.90),
     K(0.52, lu=0, ru=0, lp=0, rp=0), R(0.60, body=(40, -14, 0), h=5, head=(20, -10, 0), n=0.9, u=10, sq=1.08, lu=0, ru=0, lp=32, rp=32), R(0.72, body=(40, -18, 0), h=17, head=(20, -8, 0), n=0.8, u=44, sq=1.02, lu=22, ru=22, lp=44, rp=44), R(0.82, h=22, u=56, lu=36, ru=36),
     add=flaps(0.20, 1.15, 5.0, (1, 124, -4), (1, 34, 14), 5.0, 42), story='squats, two practice flaps, and shoves off on the third')

# --- its half of the scenes with others (shared-scene-beats: -a walked over and starts and ends standing, -b waited and sits) ---------
# Drawn facing the left of the page, as all its side views are; the game mirrors one of the two.
TOA = dict(body=(84, 14, 0), h=-1)                                     # leaning in, back end up; and the same from sitting
TOB = dict(body=(52, 10, 0), h=-3)


def posed(base, **row):
    return dict(base, **P(**row))


clip('sniff-a', 2.4, STAND, None,
     R(0.22, 0.02, body=(80, 6, 0), h=0, head=(74, 4, 0), n=0.6, f=10, u=-6), R(0.5, 0.02, head=(80, 10, 0), n=0.8, f=30, u=-19, tail=(30, 0), bf=-4, **TOA), R(1.76, 0.02, head=(80, 10, 0), n=0.8, f=31, u=-19, tail=(30, 0), bf=-4, **TOA),
     R(1.92, 0.02, body=(82, -4, 0), h=0.6, head=(76, -8, 4), n=0.8, f=16, u=0, bf=0, tail=(24, 0), happy=0), K(1.93, happy=1), K(2.14, happy=1), K(2.141, happy=0), R(2.12, 0.02, body=(80, -6, 0), h=0.6, head=(74, -8, 4), n=0.7, f=0, u=2),
     add=adds(nibble(0.56, 0.68, 8), nibble(0.86, 0.98, 8), nibble(1.16, 1.28, 8), nibble(1.50, 1.62, 8), lambda t, p: p.update(hf=p['hf'] + 4 * sum(env(t, a, a + 0.14, 0.06, 0.08) for a in (0.55, 0.85, 1.15))), wag(1.6, 2.3, 24)), story='three little sniffs with the end of its bill, and a wag')
clip('sniff-b', 2.4, SIT, None,
     R(0.30, 0.02, body=(34, -14, 0), head=(70, -4, 0), n=0.6, f=-12, u=0, eyes=1.2), R(0.7, 0.02, body=(38, -20, 0), h=-6.4, head=(74, 6, 0), n=0.2, f=-26, u=-10, bf=-5, eyes=1.3), R(1.02, body=(38, -20, 0), h=-6.4, head=(74, 6, 0), n=0.2, f=-26, u=-10, bf=-5, eyes=1.3),
     R(1.36, 0.02, head=(78, 6, 0), n=0.7, f=30, u=-21, bf=2, eyes=1.0, **TOB), K(1.6, happy=0), K(1.601, happy=1), R(1.84, head=(78, 4, 0), n=0.7, f=30, u=-20, bf=2, **TOB), K(1.86, happy=1), K(1.861, happy=0),
     add=adds(blink(0.9), wag(1.6, 2.2, 18)), story='leans away from a nose, thinks, and gives it a touch back')
SA = dict(body=(82, 10, 0), h=-1, head=(78, 6, 0), n=0.7, f=16, u=-25, w=(0.18, 16, 0), eyes=1.25)
SB = dict(body=(50, 6, 0), h=-5, head=(76, 6, 0), n=0.7, f=14, u=-21, w=(0.18, 16, 0), eyes=1.25)
PSA, PSB = posed(STAND, **SA), posed(SIT, **SB)


def creep(t, p):
    k = 0.5 - 0.5 * math.cos(TAU * t)
    p['hf'] += 7 * k
    p['hu'] -= 1.5 * k
    p['ts'] += 16 * math.sin(TAU * 3 * t) * env(t, 0.5, 0.85, 0.08, 0.12)


clip('stare_contest-in-a', 0.6, STAND, PSA, R(0.26, body=(80, 4, 0), h=0, head=(72, 10, 0), n=0.4, f=4, u=-14, eyes=0.6), story='a staring match')
clip('stare_contest-in-b', 0.6, SIT, PSB, R(0.26, body=(38, -8, 0), h=-6, head=(68, 10, 0), n=0.4, f=-4, u=-14, eyes=0.6), story='all right then')
clip('stare_contest-loop-a', 1.0, PSA, loop=True, add=creep, story='dead still, but for creeping nearer')
clip('stare_contest-loop-b', 1.0, PSB, loop=True, add=adds(lambda t, p: p.update(hf=p['hf'] + 2.5 * (0.5 - 0.5 * math.cos(TAU * t))), shiver(0.45, 0.97, 3.0, 13.0)), story='holds; it is getting hard')
clip('stare_contest-out-a', 1.4, PSA, STAND, R(0.5, **SA), R(0.66, 0.02, body=(76, -20, 0), h=2, head=(70, -20, 0), n=1.0, f=-6, u=8, w=(0.35, 40, -10), eyes=0.0, tail=(30, 0)), R(1.0, body=(76, -20, 0), h=2, head=(68, -20, 0), n=1.0, f=-6, u=8, w=(0.35, 40, -10), eyes=0.0, tail=(30, 0)),
     R(1.18, w=FOLD, eyes=1), add=wag(0.6, 1.25, 24), story='won: chest out, bill in the air')
clip('stare_contest-out-b', 1.4, PSB, SIT, R(0.14, eyes=0.0), R(0.24, eyes=0.0), R(0.32, eyes=1), R(0.42, 0.02, body=(40, -10, 0), h=-6.6, head=(4, 14, 0), n=0.1, f=-10, u=-18, w=FOLD, eyes=1), R(0.78, head=(0, 14, 0), n=0.1, f=-10, u=-18, eyes=1), R(1.16, eyes=1),
     add=adds(shiver(0.0, 0.2, 3.0, 13.0), shake_head(0.76, 1.2, 16, 9)), story='trembles; blinks. looks at anything else')
BOWA = dict(body=(80, 28, 0), h=-1, bf=-10, head=(76, -8, 0), n=0.9, f=22, u=-60, w=(0.5, 45, -20), tail=(45, 0), feet=(24, 14))
BOWB = dict(BOWA, body=(62, 28, 0))
_r, _a, _b = hop(1.12, 0.32, 40, yaw=76, head=66, happy=(1.12, 1.85), hold=0.02)      # eyes open in the bow: it is an invitation, and it looks to see if it is taken
clip('play_bow-a', 2.2, STAND, None, R(0.14, 0.02, body=(78, -8, 0), h=1, head=(60, -8, 0), n=0.8), R(0.42, 0.02, **BOWA), R(0.9, **BOWA), R(1.08, 0.02, body=(78, 0, 0), h=0, head=(68, -4, 0), n=0.6, f=4, u=-4, w=(0.2, 20, 0), tail=(26, 0), bf=0), _r, home(2.16),
     add=wag(0.42, 1.0, 26, 5), story='chase me')
_r, _a, _b = hop(1.29, 0.32, 40, yaw=60, head=60, happy=(1.29, 1.94), hold=0.02)
_r = [k for k in _r if k[0] < _b + 0.25]                                # then it sits down, instead of the hop's own last step
clip('play_bow-b', 2.2, SIT, None, R(0.30, 0.02, body=(34, -12, 0), h=-6, head=(62, -4, 0), n=0.6, eyes=1.2), R(0.5, 0.02, body=(56, 0, 0), h=-1, head=(68, 0, 0), n=0.6, f=4, u=-6, eyes=1.0), R(0.74, 0.02, **BOWB), R(1.23, **BOWB), _r,
     R(2.06, body=(34, -12, 0), h=-6.4, head=(18, 2, 0), n=0.3, f=-12, u=-10), add=wag(0.7, 1.27, 26, 5), story='copies it, half a second late')
GA = dict(body=(82, 10, 0), h=0, head=(78, 8, 0), n=0.8, f=30, u=-26, eyes=1.0, tail=(26, 0))
GB = dict(body=(52, 4, 0), h=-5.4, head=(-8, -2, 12), n=0.7, f=14, u=-20, bf=2, eyes=0.0, tail=(16, 0))
PGA, PGB = posed(STAND, **GA), dict(posed(SIT, **GB), happy=1.0)


def billing(t, p):
    k = max(env(t, 0.06, 0.74, 0.1, 0.1), env(t, 0.86, 1.54, 0.1, 0.1))
    s = (t % 0.8) / 0.8
    p['hu'] += (-7 + 16 * smooth((s - 0.2) / 0.45)) * k
    p['hpitch'] += (8 - 20 * smooth((s - 0.2) / 0.45)) * k
    p['beak'] += 0.34 * (0.5 - 0.5 * math.cos(TAU * 7 * t)) * k
    p['hf'] += 7 * smooth((s - 0.2) / 0.3) * (1 - smooth((s - 0.6) / 0.3)) * k      # and it leans into it
    p['eyes'] = 1 - smooth(1.6 * k)                                  # shut while it nibbles; a look between


def billed(t, p):
    k = max(env(t, 0.16, 0.7, 0.1, 0.12), env(t, 0.96, 1.5, 0.1, 0.12))
    s = (t % 0.8) / 0.8
    p['hf'] += 4 * k - 12 * smooth((s - 0.2) / 0.3) * (1 - smooth((s - 0.6) / 0.3))      # pushed a little by each stroke
    p['hu'] += 3 * k
    p['hroll'] += 5 * k
    p['tw'] += 12 * math.sin(TAU * t / 0.8)


clip('mutual_groom-in-a', 0.6, STAND, PGA, R(0.3, 0.02, body=(80, 4, 0), h=0, head=(66, 0, 0), n=0.7, f=10, u=-8), story='leans over')
clip('mutual_groom-in-b', 0.6, SIT, PGB, R(0.3, 0.02, body=(42, -4, 0), h=-6, head=(10, 0, 6), n=0.5, f=0, u=-12, eyes=1), R(0.42, eyes=0.0), K(0.5, happy=0), K(0.501, happy=1), story='tips its cheek up')
clip('mutual_groom-loop-a', 1.6, PGA, loop=True, add=billing, story='nibbles a friend tidy')
clip('mutual_groom-loop-b', 1.6, PGB, loop=True, add=billed, story='eyes shut, pushing into it')
clip('mutual_groom-out-a', 0.6, PGA, STAND, R(0.28, 0.02, body=(78, -4, 0), h=0.6, head=(56, -6, 0), n=0.7, f=2, u=0, eyes=1), story='there')
clip('mutual_groom-out-b', 0.6, PGB, SIT, K(0.1, happy=1), K(0.101, happy=0), R(0.1, eyes=0.0), R(0.2, eyes=0.5), R(0.4, eyes=1), story='opens its eyes')
LN = dict(body=(28, -10, -8), h=-7.0, head=(26, 5, -15), n=0.1, f=-10, u=-18, l=-11, bl=-7, eyes=0.0)
PLN = posed(SIT, **LN)
SHUFFLE = 84.0                                                          # how much nearer it comes on its way to sitting down
HOPS = ((0.07, 0.27), (0.35, 0.55))


def hopped(t):
    return (SHUFFLE / 2 * sum(min(1.0, max(0.0, (t - a) / (b - a))) for a, b in HOPS), 0.0)


def nods_off(at):
    """Its eyes go at about this moment, and not when its friend's do: heavy, up again, and gone."""
    return lambda t, p: p.update(eyes=min(1 - 0.65 * env(t, at - 0.30, at, 0.12, 0.12), 1 - smooth((t - at) / 0.2)), hpitch=p['hpitch'] + 5 * env(t, at - 0.30, at, 0.12, 0.12))


def hopping(t, p):
    for a, b in HOPS:
        u = (t - a) / (b - a)
        if 0 < u < 1:
            up = 15 * 4 * u * (1 - u)
            p['y'] += up
            p['hu'] += up
            for k in 'lr':
                p[k + 'u'] += up


clip('sit_together-in-a', 1.6, STAND, PLN, R(0.3, 0.02, body=(50, 0, 0), h=0, head=(20, 0, 0), n=0.5), R(0.66, 0.02, body=(32, 8, 0), h=-2.5, head=(16, 4, 0), n=0.4, f=0, u=-6), R(0.92, body=(29, -14, 4), h=-7.3, head=(16, 4, 3), n=0.1, f=-14, u=-16, bl=0, eyes=1), R(1.22, 0.02, body=(28, -10, -12), bl=-9, h=-7.1, head=(26, 7, -20), n=0.1, f=-10, u=-19, l=-13, eyes=1), R(1.42, 0.02, body=(28, -10, -7), bl=-6, h=-6.9, head=(26, 5, -13), n=0.12, f=-10, u=-17.5, l=-10), add=adds(hopping, wag(0.86, 1.15, 16), nods_off(1.36)), way=hopped, story='two hops nearer, turns round, sits, leans too far, settles')
clip('sit_together-in-b', 1.6, SIT, PLN, R(0.25, head=(40, -2, 0), n=0.5), R(0.62, body=(30, -12, 4), bl=0, h=-6.2, head=(28, 0, 0), n=0.4), R(0.9, body=(30, -12, -4), bl=-5, h=-6.8, eyes=1), R(1.24, 0.02, body=(28, -10, -11), bl=-9, h=-7.1, head=(26, 7, -20), n=0.1, f=-10, u=-19, l=-13, eyes=1), R(1.44, 0.02, body=(28, -10, -7), bl=-6, h=-6.9, head=(26, 5, -13), n=0.12, f=-10, u=-17.5, l=-10), add=adds(wag(0.5, 0.95, 16), nods_off(0.88)), story='shuffles up, settles')


def dozing(late, more):
    """Each breathes in its own time, and does one small thing of its own."""
    def f(t, p):
        q = (t - late) % 3.0
        b = 0.5 - 0.5 * math.cos(math.pi * (q / 1.4 if q < 1.4 else 1 + (q - 1.4) / 1.6)) if late == 0 else math.sin(math.pi * min(1.0, max(0.0, t - late) / (3.0 - late))) ** 2
        p['sq'] += 0.05 * b
        p['y'] += 2.4 * b
        p['hu'] += 5 * b
        more(t, p)
    return f


clip('sit_together-loop-a', 3.0, PLN, loop=True, add=dozing(0.0, lambda t, p: p.update(beak=p['beak'] + 0.2 * (env(t, 2.1, 2.3, 0.08, 0.08) + env(t, 2.36, 2.56, 0.08, 0.08)))), story='dozing against a friend; smacks its bill')
clip('sit_together-loop-b', 3.0, PLN, loop=True, add=dozing(0.7, wag(1.0, 1.5, 14)), story='dozing against a friend; a wag, in its sleep')
clip('sit_together-out-a', 1.0, PLN, SIT, K(0.14, eyes=0), K(0.24, eyes=1), R(0.3, body=(28, -12, -3), bl=-3, head=(20, 0, -4), n=0.4, f=-12, u=-8), R(0.62, eyes=1.1, head=(6, -4, 0), n=0.7), add=adds(blink(0.78), wag(0.45, 0.9, 16)), story='wakes, sits up')
clip('sit_together-out-b', 1.0, PLN, SIT, K(0.44, eyes=0), K(0.54, eyes=1), R(0.36, body=(28, -12, -5), bl=-4, head=(24, 4, -10), n=0.2, f=-11, u=-14), R(0.62, body=(28, -12, 0), bl=0, head=(18, 0, 0), n=0.4, f=-12, u=-8), add=shake_head(0.55, 0.92, 12, 7), story='wakes, sits up')


def drop(p, x, y, vx, vy, z, r):
    """One drop, `x` ahead of the duckling, drawn out along the way it is going."""
    n = 1.5 * r / max(60.0, math.hypot(vx, vy))
    return (p['x'] - x, y, p['z'] + z, r, vx * n, -vy * n)


def crown(t0, many=6, high=150.0, wide=80.0):
    """What two feet knock out of a puddle behind it; what goes the other way goes to the friend (thrown_at)."""
    def fx(t, p):
        out = []
        for i in range(many):
            k = ((i * 5) % many) / (many - 1)                            # 0 goes up, 1 goes out
            T = 0.52 - 0.16 * k
            a = (t - t0 - 0.03 * i) / T
            if 0 < a < 1:
                vx, up = wide * (0.35 + 1.0 * k), high * (1 - 0.55 * k)
                out.append(drop(p, -(56 + 16 * k + vx * a), 6 + up * 4 * a * (1 - a), -vx / T, up * 4 * (1 - 2 * a) / T, 20 - 8 * (i % 3), 8.5 if i % 2 else 6.0))
        return tuple(out)
    return fx


def thrown_at(shots, far=186.0, face=84.0):
    """Water sent at a friend's face, each shot (when, how many drops, how high over): one arc, close together, that ends there."""
    def fx(t, p):
        out = []
        for t0, many, over in shots:
            for i in range(many):
                k, side = i / (many - 1), (i * 2) % 3 - 1
                T = 0.32
                a = (t - t0 - 0.17 * k) / T
                if 0 < a < 1:
                    x0 = 84 + 8 * side
                    go, end, high = far - x0 - 8 * abs(side), face + 20 * side, over - 14 * k
                    out.append(drop(p, x0 + go * a, 4 + (end - 4) * a + high * 4 * a * (1 - a) + 14 * side * math.sin(math.pi * a), go / T, (end - 4 + high * 4 * (1 - 2 * a)) / T, 26, (9.0, 6.5, 8.0)[i % 3]))
        return tuple(out)
    return fx


def shed(times):
    """Shaken off: from its sides, outwards, and down."""
    def fx(t, p):
        out = []
        for n, t0 in enumerate(times):
            for i in range(3):
                s, a = (1 if (n + i) % 2 else -1), (t - t0 - 0.02 * i) / 0.42
                if 0 < a < 1:
                    y0, vx = 58 + 38 * i, 46 + 14 * ((n + i) % 3)
                    y = y0 + 26 * a - (y0 + 20) * a * a
                    out.append(drop(p, s * (62 + (14 if i else 0) + vx * a), y, s * vx / 0.42, (26 - 2 * (y0 + 20) * a) / 0.42, 10, 5.5 if i % 2 else 4.5))
        return tuple(out)
    return fx


# With the otter: it waits by the puddle, jumps in with both feet and wets its friend with it, scoops up two more
# with its wings, and shakes it all off.
_r, _a, _b = hop(0.22, 0.30, 46, yaw=56, head=44, happy=(0.42, 1.98), hold=0.04)
clip('splash_play-b', 2.8, SIT, None, R(0.14, 0.02, body=(40, -6, 0), h=-5, head=(42, -6, 0), n=0.8, eyes=1.2), _r,
     R(1.14, 0.02, body=(60, -8, 0), h=-1, head=(58, -8, 0), n=0.7, f=0, u=0, feet=(26, 12), eyes=1, w=(1, 86, -30)), R(1.27, 0.0, body=(62, 20, 0), h=-5.5, head=(60, -2, 0), n=0.5, f=20, u=-16, w=(1, 14, 42)), R(1.40, 0.0, body=(60, -8, 0), h=-1, head=(58, -8, 0), n=0.7, f=0, u=0, w=(1, 92, -26)),
     R(1.53, 0.0, body=(62, 20, 0), h=-5.5, head=(60, -2, 0), n=0.5, f=20, u=-16, w=(1, 14, 42)), R(1.68, 0.02, body=(60, -8, 0), h=-1, head=(58, -8, 0), n=0.7, f=0, u=0, w=(0.7, 60, 0)),
     R(1.86, w=FOLD), R(2.0, 0.02, body=(46, -8, 0), h=-3, head=(24, 2, 0), n=0.3, f=-4, u=-8, fluff=0.5, eyes=0.0), R(2.36, body=(38, -10, 0), h=-5, head=(18, 2, 0), n=0.3, f=-8, u=-10, fluff=0.5, eyes=0.0), R(2.6, fluff=0.0, eyes=1),
     add=adds(shake_head(1.98, 2.45, 22, 13), wag(1.95, 2.7, 26)),
fx=lambda t, p, fs=(crown(_b), thrown_at(((_b, 9, 46), (1.25, 7, 26), (1.51, 7, 26))), shed((1.98, 2.07, 2.16, 2.25))): tuple(d for f in fs for d in f(t, p)), story='SPLASH')
SNUG = dict(LOAF, **P(body=(30, -4, -9), h=-7.6, head=(26, 6, -14), n=0.0, f=-10, u=-24, l=-11, bl=-7, eyes=0.0))
clip('snuggle_in', 1.6, SIT, SNUG, R(0.25, body=(30, -12, -8), h=-6.6, bl=-6, head=(16, 0, -4), n=0.4, f=-14, u=-7), step(0.12, 'l', 5), R(0.45, body=(30, -12, 3), bl=-3), step(0.52, 'l', 5), R(0.70, body=(30, -12, -9), bl=-9, head=(22, 2, -16), n=0.3, f=-12, u=-10, l=-8, eyes=0.5),
     R(1.05, bl=-4, body=(30, -10, -5)), R(1.25, bl=-8, body=(30, -6, -10)), add=wag(0.6, 1.3, 14), story='shuffles up and leans on a friend')
clip('snuggled', 4.0, SNUG, loop=True, still=9, add=breathing(4.0, 0.045, 4.0), story='dozing against a friend')
# With the panda: a big slow friend shuffles up, leans its whole weight on you at 2.05, and falls asleep there.
UNDER = dict(body=(28, -9, 7), bl=5, h=-7.6, head=(24, 7, 13), n=0.0, f=-10, u=-22, l=8, eyes=0.0)
PUND = posed(SIT, **UNDER)
clip('panda_snuggle-b-in', 3.4, SIT, PUND, R(0.32, 0.02, body=(32, -12, 0), h=-6, head=(43, -8, 0), n=0.5, f=-10, u=-6, eyes=1.15), R(0.8, head=(43, -8, 0), n=0.5, f=-10, u=-6, eyes=1.15), R(1.15, 0.02, body=(28, -12, 0), h=-6.2, head=(-8, 0, -3), n=0.4, f=-12, u=-8, eyes=1.0), R(2.10, head=(-8, 0, -3), n=0.4, f=-12, u=-8, eyes=1.0),
     R(2.32, 0.02, body=(26, -10, 13), bl=8, h=-9.4, head=(4, 8, 14), n=0.0, f=-12, u=-26, l=13, sq=0.93, eyes=1.35, w=(0.4, 46, 0)), R(2.52, body=(26, -10, 11), bl=7, h=-9.0, head=(8, 6, 11), n=0.0, f=-12, u=-25, l=11, sq=0.95, eyes=1.3, w=(0.3, 36, 0)),
     R(2.86, 0.02, body=(28, -9, 4), bl=3, h=-7.2, head=(24, 6, 8), n=0.05, f=-10, u=-21, l=5, sq=1.0, eyes=0.78, w=FOLD), R(3.14, 0.02, eyes=0.0, **{k: v for k, v in UNDER.items() if k != 'eyes'}), add=wag(2.7, 3.2, 14), story='nothing to do with me. oof. oh, all right, then')
clip('panda_snuggle-b-loop', 4.0, PUND, loop=True, add=lambda t, p: (lambda b: p.update(sq=p['sq'] + 0.05 * b, y=p['y'] + 2.4 * b, hu=p['hu'] + 5 * b))(0.5 - 0.5 * math.cos(math.pi * (t / 1.7 if t < 1.7 else 1 + (t - 1.7) / 2.3))), story='asleep under a friend, breathing with it')
clip('panda_snuggle-b-out', 1.6, PUND, SIT, R(0.36, eyes=0.0), R(0.42, eyes=1.0), R(0.8, 0.02, body=(32, -12, 0), bl=0, h=-6, head=(43, -10, 6), n=0.5, f=-10, u=-6, l=0), R(1.15, head=(43, -10, 6), n=0.5, f=-10, u=-6), add=wag(0.85, 1.4, 18), story='looks up at it')
HIT = dict(STAND, **walk_pose(0, 78, 35))


def bumped(name, late):
    """The last half step; heads meet at 0.10 and press until 0.24; a hop back of 40, a sit-down, a shake. The second is later, and goes higher."""
    q, up = 0.14 + late, 5 + 60 * late
    rows = [R(0.10, body=(78, 6, 0), h=-1, head=(74, 4, 0), n=0.5, f=18, u=-12, bf=4, hsq=0.96, eyes=1.2, lp=0, rp=0, lu=0, ru=0), K(0.14, eyes=0), R(0.17, hsq=0.90, f=16), R(0.24 + late, hsq=0.92, f=17, eyes=0.0),
            R(0.30 + q, 0.02, body=(74, -22, 0), h=up, head=(66, -10, 0), n=0.5, f=-10, u=8, bf=-6, hsq=1.03, eyes=1.35, beak=0.4, w=(0.9, 84, 0), lp=-18, rp=-18), K(0.12 + q, lu=0, ru=0), K(0.30 + q, lu=13, ru=13), K(0.48 + q, lu=0, ru=0, lp=-14, rp=-14),
            R(0.56 + q, 0.02, body=(70, -24, 0), h=-7.4, head=(40, 2, 0), n=0.2, f=-14, u=-12, bf=-14, hsq=1.0, eyes=1.35, beak=0.2, w=(0.5, 40, 0), feet=(22, 30)), K(0.68 + q, eyes=1.35), K(0.74 + q, eyes=0.0), K(0.80 + q, eyes=0.0), K(0.86 + q, eyes=1.25), R(0.92 + q, body=(68, -20, 0), h=-7.0, head=(34, 0, 0), n=0.3, f=-14, u=-10, bf=-14, beak=0, w=FOLD, lp=0, rp=0), R(1.0 + q, eyes=1),
            R(1.16 + q, 0.02, body=(72, 14, 0), h=-2, head=(36, 8, 0), n=0.4, f=14, u=-10, bf=0, feet=(20, 14))]
    back, far = shake_head(0.62 + q, 0.96 + q, 18, 10), 40.0 - 100 * late
    clip(name, 1.6, HIT, STAND, *rows, add=back, path=lambda t: 16 * min(1.0, t / 0.10) - far * smooth((t - 0.10 - q) / 0.40), story='bonk. sits down with the surprise of it')


bumped('bump-a', 0.0)
bumped('bump-b', 0.07)

# --- between one thing and the next: nothing is cut to ----------------------------------------------------------------
wings = lambda s, r: dict(wls=s, wrs=s, wlr=r, wrr=r)
clip('wall_on', 0.54, STAND, C['climb'].raw(0.0),                                   # a run-up's last hop: the wall comes up to meet its feet
     K(0.12, y=50, pitch=12, hu=112, hf=36, sq=0.92, **wings(0.2, 20)), K(0.20, y=72, pitch=-16, hu=144, hf=30, sq=1.06, eyes=1.25, wall=0, hroll=0, lu=0, ru=0, lp=30, rp=30, **wings(1, 100)),
     K(0.32, y=72, hu=126, hf=56, wall=50, hroll=-34, lu=16, ru=16, lp=-20, rp=-20, **wings(1, 40)), K(0.41, eyes=1.25), K(0.43, y=55, hu=90, hf=84, sq=0.88, wall=90, hroll=-72, lu=0, ru=0, lp=0, rp=0, **wings(1, 120)), K(0.45, eyes=1.0),
     K(0.49, y=60, sq=1.02, eyes=1.2), way=lambda t: (110 * smooth((t - 0.17) / 0.26), 128 * math.sin(math.pi / 2 * min(1.0, max(0.0, t - 0.15) / 0.28)) ** 1.3), story='one hop, and the wall is the floor')


def shoved(t):
    """Off the wall in one arc, about the middle of it: the feet are where the body's turning leaves them."""
    mid = lambda q: (lambda p: (-p['y'] * math.sin(math.radians(p['wall'])), p['y'] * math.cos(math.radians(p['wall']))))(_off.raw(q))
    if t <= 0.13:
        return 0.0, 0.0
    (x0, y0), (x1, y1), q = mid(0.13), mid(t), t - 0.13
    return x0 - x1 - 90 * (1 - (1 - min(1.0, q / 0.31)) ** 2), y0 - y1 + 270 * q - 750 * q * q


_off = clip('wall_off', 0.44, C['climb'].raw(0.0), FALLING, K(0.08, y=46, sq=0.9, eyes=1.35, **wings(0.9, 60)), K(0.13, y=66, sq=1.05, wall=90, hroll=-74, lu=0, ru=0, lp=26, rp=26, **wings(1, 130)), K(0.40, wall=0),
     way=shoved, story='pushes off, and there is nothing there')
clip('fly_down', 0.8, HOVER, STAND, K(0.14, hpitch=12, lu=26, ru=26), R(0.34, 0.0, body=(46, -26, 0), h=6, head=(24, 14, 0), n=0.6, u=16, lu=3, ru=3, lp=-22, rp=-22, la=22, ra=22, lo=25, ro=25, eyes=1.1), K(0.40, lu=0, ru=0, lp=0, rp=0, y=66, hu=146),
     R(0.49, 0.0, body=(54, 10, 0), h=-9, head=(28, 12, 0), n=0.0, u=-22, sq=0.86, eyes=0.0, **wings(0.8, 56)), R(0.64, 0.02, body=(72, -5, 0), h=2, head=(35, -5, 0), n=0.5, u=4, sq=1.04, eyes=1.0, w=(0.15, 12, 0)), K(0.66, la=12, ra=12, lo=20, ro=20), R(0.72, w=FOLD),
     add=flaps(-9, 0.42, 5.0, (1, 112, 4), (1, 24, 14), 9.0, FAR), story='legs out in front, two brakes, and a thump')
clip('let_go', 0.2, HELD, FALLING, K(0.07, eyes=1.4, **wings(1, 120)), story='oh no')
clip('flung', 0.14, HELD, THROWN, K(0.06, eyes=1.4), story='and it is off')
clip('tumble', 0.2, THROWN, FALLING, K(0.08, roll=14, hroll=-8), story='runs out of go')
clip('set_down', 0.6, HELD, STAND, R(0.12, 0.0, body=(30, 2, 0), h=11, head=(20, 20, 0), n=0.4, u=24, w=(0.6, 60, 0), lu=9, ru=9, lp=12, rp=12, la=12, ra=12, eyes=1.0), K(0.20, lu=0, ru=0, lp=6, rp=6), R(0.20, 0.0, body=(44, 2, 0), h=3, head=(24, 16, 0), n=0.4, u=6),
     R(0.30, 0.0, body=(58, 8, 0), h=-7, head=(29, 9, 0), n=0.0, u=-19, w=(0.4, 34, 0), sq=0.90, lp=0, rp=0), R(0.44, 0.02, body=(74, -4, 0), h=1.4, head=(35, -4, 0), n=0.5, u=3, w=FOLD, sq=1.03), story='looks for the floor, finds it with its toes, sinks and stands')
# When its feet leave the floor and when they find it again: whatever carries it up or down does so between these times
AIR = dict(pick_up=(0.05, C['pick_up'].T), take_off=(0.58, 0.95), fly_down=(0.0, 0.40), set_down=(0.0, 0.20))
CLIPS = C
