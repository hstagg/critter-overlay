"""The hedgehog's clips (kit_out.py draws them): the snuffling patter, the ball, the rest of its moves and the ways between.
What the real animal does, and why each is timed as it is: hedgehog_study.md."""
import math

import kit as K
from kit_act import act, add, blink, both, bump, hold, wave
from kit_out import Clip, keyed
from hedgehog_model import BALL, HW, LOOKS, SIT, STAND, mirror, model, neck

SPECIES, USES = 'hedgehog', ('hedgehog_model',)
TAU, SIN9 = 2 * math.pi, math.sin(math.radians(K.CAM_PITCH))
CLIPS = {}
CALM = ('sit-down', 'lie-down', 'loaf-up', 'fall-asleep', 'wake', 'stretch', 'yawn', 'sit_and_look', 'groom', 'listen', 'nose_twitch', 'stand_lookout', 'wake_up', 'dizzy')
ALL4 = ('fl', 'fr', 'bl', 'br')


def clip(name, pose, T, a=None, b=None, fps=None, **k):
    """The game's clock is 30 a second: whole ticks only. 30 for what travels or is quick, 15 for what is calm, less for rests."""
    CLIPS[name] = Clip(pose, T, a, b, fps=fps or (15 if name in CALM else 30), **k)


def but(p, **k):
    return {**p, **k}


def go(base, nod=(0, 0, 0), **k):
    """The pose changed, the head and the held-up paws carried along by the back they hang on."""
    q = {**base, **k}
    a, b = neck(base), neck(q)
    if 'head' not in k:
        q['head'] = tuple(float(v) for v in K.v3(base['head']) + b[1] - a[1] + K.v3(nod))
    for f in ('fl', 'fr'):
        if f not in k and base[f][1] > 6:
            q[f] = tuple(float(v) for v in K.v3(base[f]) + b[0] - a[0])
    return q


# --- the poses its moves start and end on ------------------------------------------------------------------------------------------
LOAF = but(STAND, hem=1.0, hip=(0, 31, -24), round=16.0, trunk=0.0, head=(0, 36, 34), hpitch=2.0, fl=(12, 0, 24), fr=(-12, 0, 27), bl=(17, 0, -20), br=(-17, 0, -17), fat=1.05, Q=0.25)
NAP = but(LOAF, hip=(0, 30, -20), round=28.0, trunk=-2.0, head=(0, 31, 35), hyaw=24.0, hpitch=-9.0, hroll=5.0, Q=0.06, ear_l=-20.0, ear_r=-20.0, lid_l=1.0, lid_r=1.0, fat=1.05)
HELD = go(SIT, y=0.0, yaw=16.0, hyaw=6.0, hip=(0, 48, -4), trunk=84.0, round=8.0, nod=(0, 4, 0), fl=(17, 58, 26), fr=(-17, 56, 26), bl=(12, 4, 12), br=(-12, 3, 12), bl_p=-58.0, br_p=-58.0, Q=0.45, ear_l=-10.0, ear_r=-10.0, wide=1.10)
AIR = but(STAND, y=16.0, yaw=70.0, hyaw=26.0, hip=(0, 44, -24), trunk=6.0, head=(0, 54, 32), hpitch=4.0, Q=0.15, ear_l=12.0, ear_r=12.0, wide=1.14, fl=(19, 8, 34), fr=(-19, 5, 38), bl=(18, 8, -44), br=(-18, 5, -40), fl_p=10.0, fr_p=10.0, bl_p=-60.0, br_p=-60.0)
WALL = but(STAND, yaw=90.0, hyaw=32.0, hip=(0, 34, 22), trunk=97.0, round=8.0, head=(0, 84, 5), hpitch=14.0, hood=0.9, Q=0.25, fl=(17, 72, 57), fr=(-17, 64, 57), bl=(14, 34, 56), br=(-14, 18, 56), fl_p=90.0, fr_p=90.0, bl_p=90.0, br_p=90.0,
           ear_l=-10.0, ear_r=-10.0)                                       # the wall is at Z 57
FROWN = go(SIT, brow=0.85, Q=0.75, hpitch=-14.0, round=34.0, trunk=74.0, nod=(0, -5, 4), ear_l=-24.0, ear_r=-24.0)
TUCKED = but(FROWN, brow=1.0, Q=0.85, hip=(0, 28, -8), trunk=62.0, round=80.0, head=(0, 46, 20), hpitch=-50.0, ball=0.25, fl=(12, 18, 24), fr=(-12, 18, 24), bl=(13, 5, 18), br=(-13, 5, 18))
ROUND = but(BALL, ball=0.60, round=130.0, trunk=66.0, hpitch=-80.0, Q=0.95, hip=(0, 30, -8), yaw=22.0, hyaw=22.0)
PEEK = but(BALL, ball=0.80, brow=0.55, hpitch=-4.0, head=(0, 28, 21))
POSES = dict(stand=STAND, sit=SIT, loaf=LOAF, nap=NAP, held=HELD, air=AIR, wall=WALL, ball=BALL, peek=PEEK, frown=FROWN)


# --- what goes on over a pose ------------------------------------------------------------------------------------------------------
def breathe(T, n, amt=1.0, up=1.0):
    def f(t):
        v = 0.5 - 0.5 * math.cos(TAU * n * t / T)
        late = 0.5 - 0.5 * math.cos(TAU * n * t / T - 0.3) - (0.5 - 0.5 * math.cos(0.3))
        return dict(breath=v * amt, head=(0, up * v, 0), Q=0.05 * late * amt)
    return f


def sniff(*spans, rate=5.0, up=4.0):
    """The nose, going in bursts, and the head lifting to it a little."""
    def f(t):
        v = sum((0.5 - 0.5 * math.cos(TAU * rate * (t - a))) * hold(t, a, b, 0.08) for a, b in spans)
        w = sum(hold(t, a, b, (b - a) * 0.45) for a, b in spans)
        return dict(nose=v, hpitch=up * w)
    return f


def bristle(a, b, by=0.25):
    """The quills lift and settle."""
    return lambda t: dict(Q=by * float(K.ease((t - a) / 0.08) * (1 - K.ease((t - a - 0.08) / (b - a - 0.08)))) if a < t < b else 0.0)


def rest(pose, T, *more):
    return lambda t: add(dict(pose), both(*more)(t))


clip('sit-rest', rest(SIT, 4.8, breathe(4.8, 2, 1.0, 1.4), sniff((0.6, 1.2), (3.3, 3.9)), blink(2.2, 4.3), bristle(2.6, 3.2, 0.16)), 4.8, 'sit', 'sit', loop=True, fps=15)
clip('stand-rest', rest(STAND, 2.4, breathe(2.4, 1), sniff((0.3, 0.9), (1.2, 1.6)), blink(2.0)), 2.4, 'stand', 'stand', loop=True, fps=15)
clip('loaf-rest', rest(LOAF, 3.0, breathe(3.0, 1), sniff((0.5, 1.1)), blink(1.9)), 3.0, 'loaf', 'loaf', loop=True, fps=15)
clip('nap', rest(NAP, 4.0, breathe(4.0, 1, 2.6, 1.6), lambda t: dict(nose=0.8 * bump(t, 2.6, 3.0))), 4.0, 'nap', 'nap', loop=True, fps=7.5)

# --- the patter: near hind, near fore, far hind, far fore (hedgehog_study.md 3.2). The near side is its own right -----------------
CYCLE, STRIDE = 16 / 30, 44.8
FALL = dict(br=0.0, fr=4 / 12, bl=6 / 12, fl=10 / 12)
_swing = keyed([(u / 12, dict(q=v)) for u, v in ((7, (-13.0, 0.0, -10.0)), (8, (-8.5, 5.0, -34.0)), (9, (1.0, 7.0, -12.0)), (10, (9.6, 5.0, 12.0)), (11, (14.2, 1.8, 10.0)), (12, (13.0, 0.0, 0.0)))])
HOME = dict(fl=(13, 14), fr=(-13, 14), bl=(14, -28), br=(-14, -28))


def walk(t, yaw=90.0, hyaw=34.0, sway=1.0, ahead=0.0, base=STAND):
    u = (t / CYCLE) % 1.0 if abs(t - CYCLE) > 1e-9 else 0.0
    p = dict(base, yaw=yaw, hyaw=hyaw)
    for f, at in FALL.items():
        v = (u - at) % 1.0
        x, z = HOME[f]
        if f[0] == 'f':
            x, z = x * (1 + 0.02 * ahead), z + ahead
        if v < 7 / 12:
            p[f], p[f + '_p'] = (x, 0.0, z + 13.0 - 26.1333 * v * 12 / 7), 0.0
        else:
            q = _swing(v)['q']
            p[f], p[f + '_p'] = (x, q[1], z + q[0]), q[2]
    a = TAU * u
    side, up = math.sin(a - TAU * 1.0 / 12), math.cos(2 * a - TAU * 6 / 12)      # over the feet that hold it; up between footfalls
    hx, hy, hz = base['hip']
    p.update(hip=(-1.6 * sway * side, hy + 1.4 * up, hz), lean=-3.6 * sway * side, twist=-6 * math.cos(a), round=base['round'] + 3 * math.cos(2 * a))
    x, y, z = base['head']
    p.update(head=(1.5 * sway * math.sin(a - 0.9), y - 3 + 0.35 * ahead + 1.2 * math.cos(2 * a - TAU * 6 / 12 - 0.7), z + 2), hpitch=base['hpitch'] - 5 + 1.6 * math.cos(2 * a - 0.6), hroll=2.2 * sway * math.sin(a - 0.9),
             Q=0.27 + 0.06 * math.cos(2 * a - 1.2), ear_l=-6 + 6 * math.cos(2 * a - 1.4), ear_r=-6 + 6 * math.cos(2 * a - 1.4), nose=0.5 - 0.5 * math.cos(3 * a))
    return p


def going(yaw, v=STRIDE / CYCLE):
    a = math.radians(yaw)
    return lambda t: (v * t * math.sin(a), -v * t * math.cos(a) * SIN9)


for nm, yw, hy, sw, ah in (('walk', 90, 34, 1.0, 0), ('walk-threequarter', 50, 22, 1.2, 8), ('walk-towards', 0, 0, 1.7, 18), ('walk-away', 180, 180, 1.8, 0), ('walk-away-threequarter', 130, 122, 1.2, 0)):
    clip(nm, lambda t, yw=yw, hy=hy, sw=sw, ah=ah: walk(t, float(yw), float(hy), sw, ah), CYCLE, *(('walking', 'walking') if nm == 'walk' else ()), loop=True, path=going(yw))
STEP0 = POSES['walking'] = walk(0.0)
GOT = STRIDE / CYCLE * 0.2
_up = lambda t: (GOT * (min(t, 0.4) / 0.4) ** 2, 0.0)
_off = lambda t: (GOT * (1 - (1 - min(t, 0.4) / 0.4) ** 2), 0.0)
clip('walk-start', act(0.4, [(0, STAND), (0.12, dict(head=(0, 42, 37), hpitch=-4.0)), (0.4, STEP0)], dict(bl=[(0.0, 0.16, 6)], fl=[(0.13, 0.30, 6)], br=[(0.22, 0.40, 6)], fr=[(0.29, 0.40, 0.1)]), path=_up), 0.4, 'stand', 'walking', path=_up)
clip('walk-stop', act(0.4, [(0, STEP0), (0.22, but(STAND, head=(0, 42, 37), hpitch=-5.0)), (0.4, STAND)], dict(fr=[(0.0, 0.08, 0.1)], bl=[(0.06, 0.20, 5)], fl=[(0.15, 0.29, 5)], br=[(0.25, 0.39, 5)]), path=_off), 0.4, 'walking', 'stand', path=_off)

# --- turning round on its feet, nose first, rump last -----------------------------------------------------------------------------
BACK = mirror(STAND)
clip('turn', act(0.8, [
    (0, STAND), (0.12, go(STAND, yaw=84.0, twist=-20.0, hyaw=16.0, hpitch=-4.0)), (0.28, go(STAND, yaw=54.0, twist=-24.0, hyaw=0.0, hpitch=-3.0, hip=(0, 36, -24), Q=0.4, lean=2.0)), (0.42, go(STAND, yaw=12.0, twist=-18.0, hyaw=-10.0, hpitch=-3.0, hip=(0, 36, -22), Q=0.45)),
    (0.56, go(STAND, yaw=-34.0, twist=-18.0, hyaw=-24.0, hip=(0, 37, -24), Q=0.42, lean=-2.0)), (0.70, go(BACK, yaw=-74.0, twist=-8.0, Q=0.34)), (0.8, BACK)],
    dict(fr=[(0.03, 0.17, 6), (0.33, 0.47, 6), (0.62, 0.74, 5)], fl=[(0.15, 0.29, 6), (0.45, 0.59, 6), (0.68, 0.79, 4)], br=[(0.10, 0.24, 6), (0.40, 0.54, 6)], bl=[(0.24, 0.38, 6), (0.54, 0.68, 6)]),
    lag=dict(Q=0.05), over=blink(0.40)), 0.8, 'stand', None, note='ends as stand in a mirror')

# --- up onto its bottom, and down again ---------------------------------------------------------------------------------------------
clip('sit-down', act(0.7, [
    (0, STAND), (0.12, go(STAND, yaw=86.0, hip=(0, 33, -26), trunk=-4.0, round=24.0, hyaw=24.0, hpitch=-6.0, Q=0.25)), (0.27, go(STAND, yaw=64.0, hip=(0, 27, -20), trunk=24.0, round=34.0, hyaw=10.0, hpitch=0.0, hood=0.65, fl=(14, 0, 20), fr=(-14, 0, 24))),
    (0.41, go(SIT, yaw=36.0, hip=(0, 24, -12), trunk=58.0, round=36.0, hyaw=2.0, hpitch=4.0, Q=0.42, fl=(19, 22, 34), fr=(-19, 20, 34), hood=0.9)), (0.54, go(SIT, yaw=8.0, hip=(0, 24, -7), trunk=84.0, round=26.0, Q=0.46, fl=(21, 34, 28), fr=(-21, 34, 28))),
    (0.7, SIT)],
    dict(br=[(0.10, 0.24, 5), (0.34, 0.50, 4)], bl=[(0.20, 0.34, 5), (0.44, 0.58, 4)], fr=[(0.27, 0.68, [(0.41, (-19, 22, 34), -20), (0.54, (-21, 34, 29), 0)])], fl=[(0.29, 0.68, [(0.42, (19, 20, 34), -20), (0.55, (21, 34, 29), 0)])]), lag=dict(Q=0.05)), 0.7, 'stand', 'sit')
clip('stand-up', act(0.6, [
    (0, SIT), (0.10, go(SIT, trunk=84.0, hyaw=18.0, hpitch=5.0)), (0.22, go(SIT, yaw=34.0, hip=(0, 27, -12), trunk=56.0, round=34.0, hyaw=26.0, fl=(16, 16, 40), fr=(-16, 14, 42), hood=0.85)), (0.34, go(STAND, yaw=66.0, hip=(0, 33, -22), trunk=16.0, round=30.0, hyaw=32.0, hood=0.6)),
    (0.44, go(STAND, yaw=86.0, hip=(0, 41, -26), trunk=-8.0, round=22.0, hpitch=-7.0, Q=0.46)), (0.6, STAND)],
    dict(fr=[(0.08, 0.33, [(0.22, (-16, 14, 42), -20)])], fl=[(0.09, 0.38, [(0.23, (16, 16, 40), -20)])], br=[(0.16, 0.30, 5), (0.40, 0.52, 4)], bl=[(0.24, 0.38, 5), (0.46, 0.58, 4)]), lag=dict(Q=0.05)), 0.6, 'sit', 'stand')
TREAD = dict(fr=[(0.10, 0.24, 5), (0.62, 0.78, 3)], fl=[(0.28, 0.42, 5), (0.66, 0.82, 3)], br=[(0.45, 0.60, 4)], bl=[(0.52, 0.68, 4)])
clip('lie-down', act(1.0, [(0, STAND), (0.25, go(STAND, hpitch=-7.0, Q=0.42)), (0.55, go(STAND, hip=(0, 31, -26), trunk=6.0, round=22.0, hem=0.7)), (0.8, but(LOAF, hip=(0, 29, -24), fat=1.08)), (1.0, LOAF)], TREAD), 1.0, 'stand', 'loaf')
clip('loaf-up', act(0.7, [(0, LOAF), (0.18, dict(hpitch=6.0, Q=0.35)), (0.36, go(STAND, hip=(0, 41, -26), trunk=-12.0, round=18.0)), (0.54, go(STAND, hip=(0, 43, -26), hpitch=4.0, Q=0.42)), (0.7, STAND)],
                       dict(br=[(0.10, 0.24, 4)], bl=[(0.16, 0.30, 4)], fr=[(0.28, 0.42, 5)], fl=[(0.36, 0.50, 5)])), 0.7, 'loaf', 'stand')
clip('fall-asleep', act(2.2, [
    (0, LOAF), (0.45, dict(lid_l=0.55, lid_r=0.6, hpitch=-3.0)), (0.75, dict(lid_l=0.85, lid_r=0.9, head=(0, 33, 32), hpitch=-7.0, Q=0.15)), (0.98, dict(lid_l=0.2, lid_r=0.25, head=(0, 37, 34), hpitch=1.0, Q=0.25)), (1.15, {}), (1.5, but(NAP, lid_l=0.9, lid_r=0.95, hroll=2.0)), (1.7, dict(lid_l=1.0, lid_r=1.0)),
    (1.95, but(NAP, fat=1.08)), (2.2, NAP)], {f: [(1.10 + 0.08 * i, 1.30 + 0.08 * i, 2)] for i, f in enumerate(ALL4)}), 2.2, 'loaf', 'nap')
clip('wake', act(1.5, [
    (0, NAP), (0.40, {}), (0.52, dict(lid_r=0.45)), (0.62, dict(lid_r=0.9)), (0.78, but(LOAF, head=(0, 33, 33), Q=0.55, ear_l=8.0, ear_r=8.0)), (0.92, but(LOAF, head=(0, 37, 34), Q=0.45)), (1.12, go(STAND, hip=(0, 41, -26), trunk=-14.0, round=18.0)), (1.32, go(STAND, hip=(0, 43, -26), hpitch=4.0, Q=0.5)), (1.5, STAND)],
    dict(br=[(0.86, 1.00, 4)], bl=[(0.92, 1.06, 4)], fr=[(1.08, 1.22, 5)], fl=[(1.16, 1.30, 5)]), over=sniff((0.05, 0.40))), 1.5, 'nap', 'stand')

# --- the ball: brow, nose, back, shut (hedgehog_study.md 3.20). No two of them start together ------------------------------------------
IN = lambda a, b: {**{f: [(a + 0.08, b, 2)] for f in ('fl', 'fr')}, **{f: [(a + 0.17, b, 2)] for f in ('bl', 'br')}}


def rocking(a, end, amt=1.0):
    """It rolls a little on its own round back and comes to rest."""
    def f(t):
        s = max(0.0, t - a)
        v = 17 * amt * math.exp(-s / 0.24) * math.sin(TAU * s / 0.46) * float(K.ease(s / 0.06) * K.ease((end - t) / 0.15))
        return dict(trunk=-v, hip=(0, 0, -0.55 * v))
    return f


_shut = [(0.60, but(BALL, ball=0.93, fat=0.96, yaw=32.0, hyaw=32.0, trunk=76.0)), (0.67, but(BALL, fat=0.93, yaw=38.0, hyaw=38.0, trunk=66.0)), (0.79, but(BALL, fat=1.04, yaw=43.0, hyaw=43.0)), (0.94, BALL)]
clip('ball-in', act(1.4, [(0, SIT), (0.09, go(SIT, hip=(0, 24, -8), brow=0.25, Q=0.60, ear_l=-25.0, ear_r=-25.0, wide=1.12, round=28.0, nod=(0, -2, 0))), (0.21, FROWN), (0.31, but(FROWN, hpitch=-17.0)), (0.41, TUCKED), (0.51, ROUND), *_shut, (1.4, {})],
                      IN(0.24, 0.52), over=rocking(0.80, 1.4)), 1.4, 'sit', 'ball')
CREEP = go(STAND, hip=(0, 30, -25), round=30.0, brow=0.85, Q=0.75, hpitch=-16.0, nod=(0, -4, 0), ear_l=-24.0, ear_r=-24.0)
clip('ball-in-walk', act(1.3, [(0, STAND), (0.09, go(STAND, brow=0.30, Q=0.58, hip=(0, 38, -24), wide=1.12, ear_l=-20.0, ear_r=-20.0)), (0.21, CREEP), (0.30, but(CREEP, hpitch=-20.0)),
                               (0.41, but(CREEP, yaw=80.0, hyaw=44.0, trunk=20.0, round=84.0, hood=0.8, brow=1.0, ball=0.28, hpitch=-50.0, head=(0, 34, 20), Q=0.9)), (0.51, but(ROUND, yaw=66.0, hyaw=56.0, trunk=44.0)),
                               (0.60, but(BALL, ball=0.93, fat=0.96, yaw=58.0, hyaw=56.0, trunk=56.0)), (0.67, but(BALL, fat=0.93, yaw=52.0, hyaw=52.0, trunk=66.0)), (0.79, but(BALL, fat=1.04, yaw=47.0, hyaw=47.0)), (0.94, BALL), (1.3, {})],
                           IN(0.24, 0.52), over=rocking(0.72, 1.3)), 1.3, 'stand', 'ball')


def huff(t):
    return dict(fat=0.028 * (0.5 - 0.5 * math.cos(TAU * t / 1.6)) + 0.03 * bump(t, 1.62, 1.95), Q=-0.05 * (0.5 - 0.5 * math.cos(TAU * t / 1.6)) - 0.14 * bump(t, 1.66, 2.1))


clip('ball-rest', rest(BALL, 3.2, huff), 3.2, 'ball', 'ball', loop=True, fps=10)
NOSE = but(PEEK, ball=0.86, brow=0.86, head=(0, 27, 16), hpitch=-8.0)
clip('ball-peek', act(1.6, [(0, BALL), (0.06, but(NOSE, ball=0.92, brow=1.0, head=(0, 27, 6))), (0.26, NOSE), (0.62, {}), (0.80, PEEK), (0.96, dict(look=(-3.0, 0.0))), (1.20, dict(look=(3.0, 0.5))), (1.6, but(PEEK, look=(0.0, 0.0)))],
                       {f: [(0.0, 1.6, 0.1)] for f in ALL4}, over=both(sniff((0.24, 0.66), up=3.0), blink(1.40), lambda t: dict(hpitch=0.0))), 1.6, 'ball', 'peek')


def rattle(a, b=0.5):
    """A shiver, and the quills lie down."""
    return lambda t: dict(lean=2.2 * wave(t, a, a + 0.34, 2), hroll=-3.0 * wave(t, a, a + 0.34, 2), Q=-0.10 * bump(t, a + 0.24, a + b))


OPEN4 = go(SIT, yaw=30.0, hyaw=22.0, hip=(0, 25, -14), trunk=34.0, round=70.0, brow=0.15, Q=0.68, hpitch=-4.0, fl=(14, 0, 34), fr=(-14, 0, 38), nod=(0, 2, 2), ear_l=-6.0, ear_r=-6.0, fat=1.02)
clip('ball-out', act(1.8, [(0, PEEK), (0.20, but(PEEK, ball=0.62, brow=0.42, head=(0, 34, 26), yaw=40.0, hyaw=36.0, round=150.0, Q=0.9, fl=(13, 6, 36), fr=(-13, 6, 38))),
                           (0.42, but(OPEN4, ball=0.25, round=100.0, trunk=44.0, brow=0.30, head=(0, 40, 30), Q=0.78, yaw=36.0, hyaw=30.0)), (0.62, OPEN4), (0.84, go(SIT, yaw=14.0, hyaw=8.0, trunk=66.0, round=42.0, hip=(0, 25, -9), Q=0.64, hpitch=5.0, fl=(19, 20, 32), fr=(-19, 20, 32))), (1.02, go(SIT, trunk=84.0, Q=0.60, hpitch=5.0)),
                           (1.20, but(SIT, Q=0.60)), (1.46, but(SIT, Q=0.55)), (1.8, SIT)],
                       dict(fl=[(0.0, 0.40, [(0.2, (13, 5, 38), -10)]), (0.64, 1.10, [(0.84, (19, 20, 33), -20)])], fr=[(0.0, 0.34, [(0.18, (-13, 5, 40), -10)]), (0.66, 1.12, [(0.86, (-19, 20, 33), -20)])], bl=[(0.0, 0.46, 0.1), (0.80, 0.94, 3)], br=[(0.0, 0.50, 0.1), (0.86, 1.00, 3)]),
                       over=both(rattle(1.18), blink(1.62))), 1.8, 'peek', 'sit')

# --- everyday moves -----------------------------------------------------------------------------------------------------------------
clip('stretch', act(1.9, [
    (0, STAND), (0.27, go(STAND, hip=(0, 43, -26), trunk=-18.0, round=4.0, hpitch=4.0, Q=0.15, ear_l=-10.0, ear_r=-10.0, fl=(13, 0, 32), fr=(-13, 0, 36))), (0.56, go(STAND, hip=(0, 45, -27), trunk=-24.0, round=-12.0, hpitch=12.0, Q=0.05, hyaw=24.0, lid_l=1.0, lid_r=1.0, mouth=0.0, ear_l=-18.0, ear_r=-18.0, fl=(14, 0, 36), fr=(-14, 0, 40), nod=(0, 2, 3))),
    (0.80, go(STAND, hip=(0, 38, -18), trunk=-8.0, round=-4.0, hpitch=9.0, Q=0.05, hyaw=24.0, lid_l=1.0, lid_r=1.0, hem=0.5)), (1.06, go(STAND, hip=(0, 30, -18), trunk=0.0, round=0.0, hpitch=9.0, Q=0.0, fat=1.02, hyaw=24.0, lid_l=1.0, lid_r=1.0, hem=0.9, bl=(17, 0, -64), br=(-17, 0, -60), bl_p=-20.0, br_p=-20.0)), (1.36, {}),
    (1.60, go(STAND, hip=(0, 35, -24), trunk=-6.0, round=24.0, hpitch=-5.0, Q=0.45, lid_l=0.0, lid_r=0.0)), (1.9, STAND)],
    dict(fr=[(0.03, 0.18, 4), (1.40, 1.56, 4)], fl=[(0.08, 0.23, 4), (1.46, 1.62, 4)], br=[(0.82, 0.98, 4), (1.44, 1.60, 5)], bl=[(0.90, 1.06, 4), (1.54, 1.70, 5)]), over=lambda t: dict(br=(0, 1.2 * hold(t, 1.04, 1.40, 0.06), 1.8 * wave(t, 1.06, 1.38, 2.5)), lean=0.8 * wave(t, 1.06, 1.38, 2.5))),
     1.9, 'stand', 'stand')
clip('yawn', act(1.4, [
    (0, SIT), (0.20, go(SIT, hpitch=-3.0, lid_l=0.5, lid_r=0.5)), (0.52, go(SIT, trunk=84.0, hpitch=17.0, lid_l=1.0, lid_r=1.0, mouth=1.0, tongue=0.0, Q=0.15, ear_l=-20.0, ear_r=-20.0, nod=(0, 2, -2), fl=(19, 24, 25), fr=(-19, 24, 25))), (0.80, dict(mouth=1.1, hpitch=19.0)),
    (0.93, go(SIT, hpitch=-2.0, lid_l=1.0, lid_r=1.0, mouth=0.0)), (1.10, dict(lid_l=0.5, lid_r=0.5, hpitch=1.0)), (1.4, SIT)], over=lambda t: dict(tongue=0.0)), 1.4, 'sit', 'sit')
clip('sit_and_look', act(2.6, [
    (0, SIT), (0.12, dict(look=(-3.0, 0.0))), (0.40, go(SIT, twist=-7.0, hyaw=-28.0, hroll=-3.0, look=(-2.0, 0.0), Q=0.42)), (0.98, {}), (1.08, dict(look=(3.0, 0.0))), (1.24, go(SIT, hpitch=0.0, hyaw=0.0, look=(2.0, 0.0), nod=(0, -3, 0))), (1.44, go(SIT, twist=7.0, hyaw=28.0, hroll=3.0, hpitch=5.0, look=(2.0, 0.0), Q=0.42)),
    (2.05, {}), (2.36, go(SIT, hyaw=0.0)), (2.6, SIT)], over=both(sniff((0.45, 0.85), (1.52, 1.92)), blink(1.02, 2.2))), 2.6, 'sit', 'sit')
GROOM = go(SIT, trunk=77.0, hpitch=-8.0, ear_l=-8.0, ear_r=-8.0, lid_l=1.0, lid_r=1.0, happy=0.0, fl=(12, 48, 49), fr=(-12, 48, 49), fl_p=30.0, fr_p=30.0)


def scrubbing(t):
    if not 0.30 < t < 1.80:
        return {}
    k = hold(t, 0.30, 1.80, 0.10)
    a = TAU * (t - 0.30) / 0.5
    v, w = 0.5 - 0.5 * math.cos(a), math.sin(a)
    return dict(fl=((9 * v - 3) * k, (13 * v - 2) * k, -3 * v * k), fr=((-9 * v + 3) * k, (13 * v - 2) * k, -3 * v * k), hpitch=5 * (v - 0.5) * k, head=(0, 1.4 * (v - 0.5) * k, 0), hroll=2.0 * w * k)


clip('groom', act(2.4, [(0, SIT), (0.14, go(SIT, hpitch=-5.0)), (0.32, GROOM), (1.80, {}), (1.96, go(SIT, hpitch=2.0, lid_l=0.6, lid_r=0.6)), (2.14, SIT), (2.4, SIT)],
                  dict(fl=[(0.05, 2.02, [(0.32, GROOM['fl'], 30), (1.80, GROOM['fl'], 30)])], fr=[(0.05, 2.02, [(0.32, GROOM['fr'], 30), (1.80, GROOM['fr'], 30)])]), over=both(scrubbing, sniff((2.06, 2.36)))), 2.4, 'sit', 'sit', fast=[(0.3, 1.85)])
ITCH = go(SIT, yaw=-22.0, hyaw=-14.0, lean=13.0, hip=(5, 26, -8), round=34.0, hroll=-16.0, hpitch=0.0, lid_l=1.0, lid_r=1.0, happy=1.0, Q=0.42, ear_r=-26.0, br=(-46, 47, 46), br_p=62.0, br_w=0.0, nod=(6, -2, 0), fl=(22, 24, 27), fr=(-14, 20, 28))


def scratching(t):
    k = hold(t, 0.34, 0.86, 0.07) + hold(t, 0.94, 1.30, 0.07)
    w = [1.0, 0.1, -1.0, 0.1][int(round(t * 30)) % 4]
    return dict(br=(2.0 * w * k, 7 * w * k, 3 * w * k), br_p=9 * w * k, hroll=2.6 * w * k, lean=1.2 * w * k, ear_r=-12 * w * k, Q=0.08 * abs(w) * k)


clip('scratch', act(1.9, [(0, SIT), (0.16, go(SIT, lean=6.0, hroll=-6.0, look=(-3.0, 0.0))), (0.34, ITCH), (1.30, ITCH), (1.40, but(ITCH, lean=21.0, hroll=-6.0, lid_l=0.0, lid_r=0.0, happy=0.0, wide=1.15, Q=0.6)), (1.58, go(SIT, lean=-6.0, hroll=3.0, hpitch=4.0, Q=0.55)), (1.9, SIT)],
                    dict(br=[(0.10, 1.58, [(0.32, ITCH['br'], 62), (1.32, ITCH['br'], 62), (1.42, (-40, 26, 32), 20)])], fr=[(0.1, 1.6, 0.1)], fl=[(0.1, 1.6, 0.1)]), over=scratching), 1.9, 'sit', 'sit', fps=15, fast=[(0.3, 1.6)])
_ear = keyed([(t, dict(v=v)) for t, v in ((0, 0.0), (0.05, -40.0), (0.13, 24.0), (0.22, -17.0), (0.30, 7.0), (0.42, 0.0))])
clip('ear_flick', rest(SIT, 0.7, lambda t: dict(ear_l=_ear(min(max(t - 0.1, 0), 0.42))['v'], ear_r=0.33 * _ear(min(max(t - 0.14, 0), 0.42))['v'], hroll=-4 * bump(t, 0.08, 0.6), lid_l=0.7 * bump(t, 0.08, 0.34), look=(2.5 * hold(t, 0.12, 0.62), 1.5 * hold(t, 0.12, 0.62)), Q=0.08 * bump(t, 0.1, 0.4))), 0.7, 'sit', 'sit')
clip('sneeze', act(1.2, [
    (0, SIT), (0.20, go(SIT, hpitch=9.0, lid_l=0.5, lid_r=0.5)), (0.40, go(SIT, trunk=86.0, hpitch=16.0, mouth=0.4, lid_l=0.9, lid_r=0.9, Q=0.5, ear_l=-10.0, ear_r=-10.0, nod=(0, 3, -2))), (0.52, dict(hpitch=18.0, lid_l=1.0, lid_r=1.0)),
    (0.60, go(SIT, trunk=58.0, round=52.0, hpitch=-24.0, mouth=0.3, Q=0.98, lid_l=1.0, lid_r=1.0, ear_l=16.0, ear_r=16.0, nod=(0, -3, 2), fl=(26, 26, 30), fr=(-26, 26, 30))), (0.66, {}), (0.78, go(SIT, trunk=76.0, hpitch=-3.0, Q=0.75, mouth=0.0, lid_l=0.3, lid_r=0.3)), (0.92, go(SIT, wide=1.12, Q=0.6)), (1.2, SIT)],
    dict(fl=[(0.55, 0.92, 0.1)], fr=[(0.55, 0.92, 0.1)], bl=[(0.55, 0.68, 4)], br=[(0.55, 0.68, 4)]), over=lambda t: dict(nose=sum(bump(t, a, a + 0.12) for a in (0.06, 0.20, 0.32)))), 1.2, 'sit', 'sit', fps=15, fast=[(0.5, 0.82)])


def shaking(a, b, k=1.0, rate=6.0):
    def f(t):
        if not a < t < b:
            return {}
        u = (t - a) / (b - a)
        e = float(K.ease(u / 0.12)) * (1 - u) ** 0.7 * k
        w = lambda d: math.sin(TAU * rate * (t - a) - d) * e
        return dict(hroll=20 * w(0), hyaw=8 * w(0.2), lean=7 * w(1.1), hip=(-2.2 * w(2.0), 0, 0), ear_l=-24 * w(0.9), ear_r=24 * w(0.9), Q=0.42 * abs(e))
    return f


clip('shake_off', act(1.2, [(0, SIT), (0.13, go(SIT, hpitch=-5.0, Q=0.2, lid_l=1.0, lid_r=1.0, bl=(18, 0, 17), br=(-18, 0, 17))), (0.80, {}), (0.92, go(SIT, Q=0.5, hpitch=6.0)), (1.2, SIT)],
                      dict(bl=[(0.02, 0.12, 2), (0.94, 1.08, 2)], br=[(0.03, 0.13, 2), (1.0, 1.14, 2)]), over=both(shaking(0.12, 0.84), blink(1.04))), 1.2, 'sit', 'sit')
clip('listen', act(1.5, [(0, SIT), (0.10, dict(wide=1.06)), (0.27, go(SIT, wide=1.06, hroll=12.0, hyaw=15.0, look=(2.5, 1.0), ear_l=22.0, Q=0.45, fr=(-17, 31, 27))), (0.68, {}), (0.82, dict(ear_l=6.0, ear_r=20.0, hroll=8.0)), (1.15, {}), (1.5, SIT)], over=sniff((1.18, 1.45))), 1.5, 'sit', 'sit')
clip('nose_twitch', rest(SIT, 1.2, sniff((0.12, 1.0), up=9.0), lambda t: dict(head=(0, 2.5 * hold(t, 0.1, 1.1, 0.25), 0), look=(0, 2.0 * hold(t, 0.1, 1.05)))), 1.2, 'sit', 'sit')
DIG = go(STAND, hip=(0, 42, -26), trunk=-13.0, round=20.0, hpitch=-15.0, hyaw=38.0, Q=0.25, nod=(0, -7, 5), ear_l=-8.0, ear_r=-8.0)
clip('snuffle', act(2.4, [(0, STAND), (0.30, DIG), (0.50, but(DIG, hyaw=20.0)), (0.86, but(DIG, hyaw=54.0, hpitch=-13.0)), (1.22, but(DIG, hyaw=20.0)), (1.58, but(DIG, hyaw=46.0)), (1.80, go(STAND, hpitch=10.0, Q=0.42, ear_l=10.0, ear_r=10.0)), (2.12, {}), (2.4, STAND)],
                    dict(fr=[(0.90, 1.04, 5), (1.70, 1.84, 4)], fl=[(1.26, 1.40, 5), (1.78, 1.92, 4)]), over=both(sniff((0.30, 1.62), rate=5.0, up=1.5), sniff((1.82, 2.22), up=1.0), lambda t: dict(hip=(2.4 * math.sin(TAU * (t - 0.6) / 0.72) * hold(t, 0.3, 1.7), 0, 0)))), 2.4, 'stand', 'stand', fps=15)
CLIPS['snuffle'].note = 'its own idle'
clip('wake_up', act(1.4, [(0, SIT), (0.20, dict(lid_l=0.6, lid_r=0.6)), (0.42, go(SIT, lid_l=0.55, lid_r=0.6, hpitch=-8.0, Q=0.12, ear_l=-15.0, ear_r=-15.0, nod=(0, -3, 0))), (0.60, dict(lid_l=1.0, lid_r=1.0)), (0.74, dict(lid_l=0.5, lid_r=0.5)), (0.86, go(SIT, hpitch=7.0, Q=0.5, ear_l=8.0, ear_r=8.0)), (1.14, go(SIT, Q=0.42)), (1.4, SIT)],
                    over=lambda t: dict(hroll=7 * wave(t, 0.84, 1.16, 2))), 1.4, 'sit', 'sit')

# --- when it is played with ---------------------------------------------------------------------------------------------------------------------------------
GIG = go(SIT, trunk=97.0, hip=(0, 25, -3), round=30.0, lid_l=1.0, lid_r=1.0, happy=1.0, mouth=0.55, Q=0.30, hpitch=6.0, fl=(11, 32, 30), fr=(-11, 30, 31), bl=(18, 13, 30), br=(-18, 13, 30), bl_p=62.0, br_p=62.0)


def giggling(t):
    k = float(K.ease((t - 0.14) / 0.12) * K.ease((1.62 - t) / 0.2))
    w = lambda d, n=3.2: math.sin(TAU * n * t - d) * k
    return dict(lean=7 * w(0), hroll=-9 * w(0.4), head=(-3 * w(0.4), -3 * abs(w(0.2)), 0), mouth=0.22 * abs(w(0.2)), ear_l=12 * w(1.0), ear_r=-12 * w(1.0), Q=0.12 * abs(w(0.8)), bl=(0, 7 * max(0, w(0)), 4 * w(0)), br=(0, 7 * max(0, w(math.pi)), -4 * w(0)),
                bl_p=14 * w(0), br_p=-14 * w(0), fl=(2 * w(0.6), 2 * w(0.2), 0), fr=(2 * w(0.6), -2 * w(0.2), 0))


FOOTLOOSE = {f: [(0.03 + 0.02 * i, 1.84, [(0.22, GIG[f], GIG[f + '_p']), (1.60, GIG[f], GIG[f + '_p'])])] for i, f in enumerate(ALL4)}
clip('tickle', act(1.95, [(0, SIT), (0.22, GIG), (1.60, {}), (1.78, go(SIT, trunk=74.0, hpitch=-2.0, happy=1.0, lid_l=1.0, lid_r=1.0, Q=0.45)), (1.90, but(SIT, happy=1.0)), (1.95, SIT)], FOOTLOOSE, over=giggling), 1.95, 'sit', 'sit')


def leap(a, b, h):
    return lambda t: (0.0, h * 4 * (u := (t - a) / (b - a)) * (1 - u) if a < t < b else 0.0)


def tucked(a, b, f, bk, fp=0.0, bp=-40.0):
    out = {}
    for n, s in (('fl', 1), ('fr', -1)):
        out[n] = [(a - 0.02, b + 0.08, [((a + b) / 2, (s * f[0], *f[1:]), fp)])]
    for n, s in (('bl', 1), ('br', -1)):
        out[n] = [(a - 0.02, b + 0.04, [((a + b) / 2, (s * bk[0], *bk[1:]), bp)])]
    return out


JUMP, HI, BIG = leap(0.05, 0.50, 72), leap(0.24, 0.58, 46), leap(0.27, 0.84, 112)
clip('eep', act(1.1, [
    (0, SIT), (0.05, go(SIT, fat=1.05, hip=(0, 24, -7), wide=1.2, Q=0.6)), (0.14, go(SIT, brow=0.45, Q=1.0, wide=1.25, ear_l=-28.0, ear_r=-28.0, fl=(29, 44, 24), fr=(-29, 44, 24))), (0.28, go(SIT, round=52.0, trunk=74.0, brow=0.30, Q=0.95, wide=1.2, fl=(16, 34, 30), fr=(-16, 34, 30))),
    (0.44, go(SIT, brow=0.10, Q=0.5, wide=1.2)), (0.58, go(SIT, hip=(0, 23, -7), fat=1.06, Q=0.75, hpitch=-3.0, wide=1.1)), (0.72, go(SIT, fat=1.03, Q=0.7, hyaw=-12.0, look=(-3.0, 0.0))), (0.90, go(SIT, Q=0.5, hyaw=8.0, look=(3.0, 0.0))), (1.1, SIT)],
    tucked(0.05, 0.50, (20, 36, 28), (19, 8, 20)), path=JUMP), 1.1, 'sit', 'sit', path=JUMP, fps=15, fast=[(0.0, 0.7)])
WAVE1 = go(SIT, hroll=-6.0, happy=1.0, lid_l=1.0, lid_r=1.0, Q=0.4, ear_l=8.0, ear_r=8.0, fl=(52, 62, 17), fl_p=60.0)
clip('hello', act(1.7, [
    (0, SIT), (0.10, dict(wide=1.12)), (0.21, go(SIT, hip=(0, 22, -7), trunk=74.0, fat=1.05, Q=0.30, wide=1.12, ear_l=-10.0, ear_r=-10.0)), (0.30, go(SIT, trunk=86.0, Q=0.2, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.4, hpitch=8.0, fl=(46, 58, 16), fr=(-46, 58, 16), nod=(0, 2, 0))), (0.42, dict(Q=0.35, mouth=0.5)),
    (0.60, go(SIT, hip=(0, 22, -7), fat=1.06, Q=0.6, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.3)), (0.78, WAVE1), (1.36, {}), (1.60, but(SIT, happy=1.0, lid_l=0.0, lid_r=0.0)), (1.7, SIT)],
    {**tucked(0.24, 0.58, (46, 58, 16), (20, 8, 20)), 'fl': [(0.22, 1.60, [(0.32, (46, 58, 16), 20), (0.60, (24, 40, 28), 0), (0.78, (52, 63, 17), 60), (1.36, (52, 63, 17), 60)])]}, path=HI, over=lambda t: dict(fl=(7 * wave(t, 0.76, 1.38, 2.5), 0, 0), fl_w=22 * wave(t, 0.76, 1.38, 2.5), hroll=2 * wave(t, 0.80, 1.40, 2.5))),
     1.7, 'sit', 'sit', path=HI, fps=15, fast=[(0.18, 0.66)])
CHEER = go(SIT, trunk=86.0, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.5, hpitch=9.0, Q=0.5, fl=(52, 68, 14), fr=(-52, 68, 14), fl_p=60.0, fr_p=60.0, ear_l=10.0, ear_r=10.0)
clip('celebrate', act(1.8, [
    (0, SIT), (0.10, dict(wide=1.12, look=(0.0, 3.0))), (0.22, go(SIT, hip=(0, 21, -7), trunk=70.0, fat=1.07, Q=0.25, ear_l=-14.0, ear_r=-14.0, fl=(22, 20, 14), fr=(-22, 20, 14))), (0.34, but(CHEER, Q=0.2, y=0.0)), (0.56, but(CHEER, Q=0.7, mouth=0.7, yaw=0.0)), (0.76, but(CHEER, Q=0.45)),
    (0.90, go(CHEER, hip=(0, 21, -7), fat=1.07, Q=0.95)), (1.02, but(CHEER, Q=0.8)), (1.36, but(CHEER, Q=0.6)), (1.60, but(SIT, happy=1.0, lid_l=0.6, lid_r=0.6)), (1.72, but(SIT, happy=1.0)), (1.8, SIT)],
    {**{n: [(0.12, 1.62, [(0.22, (s * 22, 20, 14), -20), (0.36, CHEER[n], 60), (1.36, CHEER[n], 60)])] for n, s in (('fl', 1), ('fr', -1))}, **{n: [(0.25, 0.87, [(0.38, (s * 20, 9, 14), -50), (0.62, (s * 25, 12, 24), 20)])] for n, s in (('bl', 1), ('br', -1))}},
    path=BIG, over=lambda t: dict(yaw=-360 * float(K.ease((t - 0.32) / 0.48)) if t < 0.86 else 0.0, hyaw=-360 * float(K.ease((t - 0.30) / 0.46)) if t < 0.86 else 0.0, lean=2.0 * wave(t, 0.98, 1.36, 3))), 1.8, 'sit', 'sit', path=BIG, fps=15, fast=[(0.18, 1.0)], note='one whole turn in the air')
BOP = go(SIT, trunk=84.0, lid_l=1.0, lid_r=1.0, happy=1.0, mouth=0.0, Q=0.40, fl=(25, 44, 27), fr=(-25, 44, 27), fl_p=30.0, fr_p=30.0)


def bopping(t):
    a = TAU * t
    s, c2 = math.sin(a), math.cos(2 * a)
    up = lambda d: max(0.0, math.sin(a - d))
    return dict(hip=(5.5 * s, -2.2 * c2, 0), lean=8 * s, head=(-5 * s, -2.4 * c2, 0), hroll=-9 * math.sin(a - 0.3), bl=(0, 6 * up(math.pi), 0), br=(0, 6 * up(0), 0), bl_p=16 * up(math.pi), br_p=16 * up(0), fl=(-2 * s, 12 * s, 0), fr=(-2 * s, -12 * s, 0), Q=0.09 * math.cos(2 * a - 1.0) - 0.09 * math.cos(1.0), ear_l=9 * c2 - 9, ear_r=9 * c2 - 9)


D0 = POSES['dancing'] = add(dict(BOP), bopping(0.0))
FREE = lambda T, a=0.0: {f: [(a, T, 0.1)] for f in ALL4}
clip('dance-in', act(0.5, [(0, SIT), (0.13, go(SIT, hip=(0, 22, -7), fat=1.04)), (0.34, but(D0, lid_l=0.7, lid_r=0.7)), (0.5, D0)], dict(fl=[(0.06, 0.5, 0.1)], fr=[(0.08, 0.5, 0.1)])), 0.5, 'sit', 'dancing')
clip('dance', lambda t: add(dict(BOP), bopping(t)), 1.0, 'dancing', 'dancing', loop=True)
clip('dance-out', act(0.5, [(0, D0), (0.16, go(D0, nod=(0, 2, 0))), (0.34, go(SIT, hip=(0, 24, -7), happy=1.0, lid_l=0.5, lid_r=0.5)), (0.44, but(SIT, happy=1.0)), (0.5, SIT)], dict(fl=[(0.04, 0.42, 0.1)], fr=[(0.07, 0.44, 0.1)])), 0.5, 'dancing', 'sit')


def reeling(t):
    k = float(K.ease(t / 0.3) * K.ease((1.95 - t) / 0.7))
    a = TAU * 1.2 * t
    return dict(hroll=13 * math.sin(a) * k, head=(6 * math.sin(a) * k, -3 * k + 2 * math.cos(a) * k, 4 * math.cos(a) * k), hyaw=11 * math.sin(a + 0.9) * k, lean=6 * math.sin(a - 0.6) * k, ear_l=15 * math.sin(a - 1.2) * k, ear_r=-15 * math.sin(a - 1.2) * k, lid_l=0.5 * k, lid_r=0.36 * k,
                look=(2 * math.sin(a + 1.5) * k, 1.6 * math.cos(a + 1.5) * k), Q=0.12 * k)


clip('dizzy', act(2.5, [(0, SIT), (0.25, but(SIT, bl_p=20.0, br_p=20.0, bl_w=30.0, br_w=30.0)), (1.90, {}), (2.2, SIT), (2.5, SIT)], over=both(reeling, shaking(1.95, 2.3, 0.7), blink(2.34))), 2.5, 'sit', 'sit')

# --- picked up, thrown, landing, the wall -------------------------------------------------------------------------------------------------------------------
clip('pickup', act(0.4, [(0, SIT), (0.10, go(SIT, trunk=84.0, wide=1.16, Q=0.6, nod=(0, 2, 0))), (0.27, but(HELD, y=8.0, Q=0.7, ear_l=-16.0, ear_r=-16.0)), (0.4, HELD)], {f: [(0.03 + 0.02 * i, 0.4, 0.1)] for i, f in enumerate(ALL4)}), 0.4, 'sit', 'held')


def dangling(t):
    s = lambda d, n=1: math.sin(TAU * n * t / 1.6 - d) + math.sin(d)
    paddle = hold(t, 0.5, 1.2, 0.15) * math.sin(TAU * 3 * t)
    return dict(hip=(3.5 * s(0), 0, 0), lean=3.0 * s(0), hroll=-1.5 * s(0.2), bl=(5 * s(0.5), 3 * paddle, 6 * paddle), br=(5 * s(0.7), -3 * paddle, -6 * paddle), fl=(1.5 * s(0.2), 1.0 * s(0.5, 2), 0), fr=(1.5 * s(0.2), -1.0 * s(0.5, 2), 0), ear_l=3 * s(0.6), ear_r=-3 * s(0.6))


clip('held', rest(HELD, 1.6, dangling, blink(0.3)), 1.6, 'held', 'held', loop=True, fps=15)
clip('let-go', act(0.3, [(0, HELD), (0.3, AIR)], FREE(0.3)), 0.3, 'held', 'air')
clip('held-ball', act(0.4, [(0, HELD), (0.08, but(HELD, brow=0.7, Q=0.8)), (0.20, but(ROUND, y=22.0)), (0.30, but(BALL, y=20.0, fat=0.96)), (0.4, but(BALL, y=20.0))], FREE(0.4)), 0.4, 'held', None, note='thrown: the game spins the ball from here')


def fluttering(t):
    s = lambda d, n=1: math.sin(TAU * n * t / 0.6 - d) + math.sin(d)
    return dict(fl=(0, 3.5 * s(0), 4 * s(1.2)), fr=(0, -3.5 * s(0), -4 * s(1.2)), bl=(0, -3 * s(0.3), -4 * s(1.5)), br=(0, 3 * s(0.3), 4 * s(1.5)), ear_l=5 * s(0.6), ear_r=-5 * s(0.6), lean=2 * s(0), Q=0.03 * s(0.9, 2))


clip('air', rest(AIR, 0.6, fluttering), 0.6, 'air', 'air', loop=True)
clip('land', act(0.6, [
    (0, AIR), (0.07, go(STAND, hip=(0, 42, -25), yaw=78.0, hyaw=30.0, wide=1.1, Q=0.2)), (0.17, go(STAND, hip=(0, 32, -25), fat=1.05, hem=0.7, Q=0.45, hpitch=-3.0, lid_l=0.7, lid_r=0.7, nod=(0, -3, 0))), (0.25, dict(Q=0.62)), (0.38, go(STAND, hip=(0, 41, -26), Q=0.45)), (0.6, STAND)],
    dict(br=[(0, 0.06, 0.1)], bl=[(0, 0.08, 0.1)], fr=[(0, 0.09, 0.1)], fl=[(0, 0.11, 0.1)])), 0.6, 'air', 'stand')
_hops = keyed([(t, dict(q=(v,))) for t, v in ((0, 20.0), (0.06, 0.0), (0.10, 0.0), (0.25, 30.0), (0.40, 0.0), (0.44, 0.0), (0.53, 11.0), (0.62, 0.0), (0.66, 0.0))])
BOUNCE = lambda t: (0.0, 0.0)
clip('land-ball', act(1.5, [(0, but(BALL, y=20.0)), (0.06, but(BALL, y=0.0, fat=1.0)), (0.08, but(BALL, fat=1.09, Q=0.8)), (0.14, but(BALL, y=8.0, fat=0.98)), (0.25, but(BALL, y=30.0)), (0.40, but(BALL, y=0.0)), (0.42, but(BALL, fat=1.06, Q=0.85)), (0.53, but(BALL, y=11.0)), (0.63, BALL), (1.5, {})],
                      {f: [(0.0, 1.5, 0.1)] for f in ALL4}, over=rocking(0.63, 1.5, 1.3)), 1.5, None, 'ball', fps=15, fast=[(0.0, 0.9)], note='then ball-peek and ball-out')
CLIMB_T, REACH = 16 / 30, 46.0
RISE = REACH / CLIMB_T


def climb(t):
    u = (t / CLIMB_T) % 1.0 if abs(t - CLIMB_T) > 1e-9 else 0.0
    p = dict(WALL)
    for f, at in dict(br=0.10, fr=0.35, bl=0.60, fl=0.85).items():
        x, y, z = WALL[f]
        n = 0.0
        w0 = 0.0
        v = (u - at) % 1.0
        start = (0.0 - at) % 1.0
        g = lambda q: float(K.ease(q / 0.25)) if q < 0.25 else 1.0
        # where it stands: carried down with the wall, and in the first quarter after `at` reaching up a whole stride
        n = g(v) - v - (g(start) - start)
        p[f] = (x, y + REACH * n, z - 9 * math.sin(math.pi * min(1, v / 0.25)) if v < 0.25 else z)
    a = TAU * u
    hx, hy, hz = WALL['hip']
    p.update(hip=(1.8 * math.sin(a), hy + 1.6 * math.cos(2 * a) - 1.6, hz), lean=-3.5 * math.sin(a), twist=4 * math.sin(a), round=WALL['round'] + 7 * math.cos(2 * a) - 7)
    x, y, z = WALL['head']
    p.update(head=(x - 1.2 * math.sin(a - 0.5) - 1.2 * math.sin(0.5), y + 1.2 * math.cos(2 * a - 0.5) - 1.2 * math.cos(0.5), z), Q=0.25 + 0.05 * math.cos(2 * a - 1) - 0.05 * math.cos(1))
    return p


clip('climb', climb, CLIMB_T, 'wall', 'wall', loop=True, path=lambda t: (0.0, RISE * t))
clip('wall-on', act(0.6, [(0, STAND), (0.14, go(STAND, hip=(0, 36, -24), trunk=10.0, hpitch=8.0)), (0.36, go(WALL, hip=(0, 34, 4), trunk=72.0)), (0.6, WALL)],
                    dict(fr=[(0.12, 0.40, [(0.28, (-17, 50, 48), 50)])], fl=[(0.15, 0.44, [(0.31, (17, 56, 48), 50)])], br=[(0.32, 0.54, [(0.44, (-14, 14, 34), 40)])], bl=[(0.36, 0.60, [(0.48, (14, 20, 34), 40)])])), 0.6, 'stand', 'wall')
clip('wall-off', act(0.4, [(0, WALL), (0.10, go(WALL, hip=(0, 32, 26), round=24.0)), (0.4, AIR)], FREE(0.38, 0.08)), 0.4, 'wall', 'air')
