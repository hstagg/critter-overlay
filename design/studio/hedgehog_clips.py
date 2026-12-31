"""The hedgehog's clips (kit_out.py draws them): the snuffling patter, the ball, the rest of its moves and the ways between.
What the real animal does, and why each is timed as it is: hedgehog_study.md."""
import math

import kit as K
from kit_act import act, add, blink, both, bump, hold, wave
from kit_out import Clip, keyed
from rabhog_eyes import falling, settle
from hedgehog_model import BALL, CORE, HW, LOOKS, SIT, STAND, mirror, model, neck

SPECIES, USES = 'hedgehog', ('hedgehog_model',)
TAU, SIN9 = 2 * math.pi, math.sin(math.radians(K.CAM_PITCH))
CLIPS = {}
CALM = ('groom', 'stand_lookout')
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
NAP = but(LOAF, hip=(0, 30, -20), round=28.0, trunk=-2.0, head=(0, 32, 41), hyaw=28.0, hpitch=-8.0, hroll=5.0, Q=0.06, ear_l=-20.0, ear_r=-20.0, lid_l=1.0, lid_r=1.0, fat=1.05)
HELD = go(SIT, y=0.0, yaw=16.0, hyaw=6.0, hip=(0, 48, -4), trunk=84.0, round=8.0, nod=(0, 4, 0), fl=(28, 59, 28), fr=(-28, 57, 28), bl=(12, 16, 18), br=(-12, 13, 15), bl_p=-8.0, br_p=-16.0, elbow=0.55, Q=0.45, ear_l=-10.0, ear_r=-10.0, wide=1.10, pale=1.0)
AIR = but(STAND, y=16.0, yaw=70.0, hyaw=26.0, hip=(0, 44, -24), trunk=6.0, head=(0, 54, 32), hpitch=4.0, Q=0.15, ear_l=12.0, ear_r=12.0, wide=1.14, fl=(19, 8, 34), fr=(-19, 5, 38), bl=(18, 8, -44), br=(-18, 5, -40), fl_p=10.0, fr_p=10.0, bl_p=-60.0, br_p=-60.0, pale=1.0)      # in the air its paws stay cream; they go dark as they take its weight
WALL = but(STAND, yaw=90.0, hyaw=32.0, hip=(0, 34, 22), trunk=97.0, round=8.0, head=(-11, 91, 9), hpitch=16.0, hem=0.75, Q=0.25, elbow=0.7, fl=(19, 72, 57), fr=(-27, 64, 57), bl=(16, 34, 56), br=(-23, 18, 56), fl_p=90.0, fr_p=90.0, bl_p=90.0, br_p=90.0,
           ear_l=-10.0, ear_r=-10.0)                                       # the wall is at Z 57
FROWN = go(SIT, brow=0.54, frown=0.7, Q=0.75, hpitch=-10.0, round=34.0, trunk=74.0, nod=(0, -5, 4), ear_l=-62.0, ear_r=-62.0)
TUCKED = but(FROWN, lid_l=1.0, lid_r=1.0, frown=0.0, brow=1.0, Q=0.85, hip=(0, 28, -8), trunk=62.0, round=80.0, head=(0, 46, 20), hpitch=-58.0, ball=0.25, fl=(12, 18, 24), fr=(-12, 18, 24), bl=(13, 5, 18), br=(-13, 5, 18))
ROUND = but(BALL, lid_l=1.0, lid_r=1.0, ball=0.60, round=130.0, trunk=66.0, hpitch=-80.0, Q=0.95, hip=(0, 30, -8), yaw=22.0, hyaw=22.0)
PEEK = but(BALL, lid_l=0.0, lid_r=0.0, ball=0.80, brow=0.55, hpitch=-4.0, head=(0, 28, 21))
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
clip('nap', rest(NAP, 4.0, breathe(4.0, 1, 4.2, 2.6), lambda t: dict(nose=0.8 * bump(t, 2.6, 3.0))), 4.0, 'nap', 'nap', loop=True, fps=7.5)

# --- the patter: near hind, near fore, far hind, far fore (hedgehog_study.md 3.2). The near side is its own right -----------------
CYCLE, STRIDE = 16 / 30, 44.8
FALL = dict(br=0.0, fr=4 / 12, bl=6 / 12, fl=10 / 12)
_swing = keyed([(u / 12, dict(q=v)) for u, v in ((7, (-13.0, 0.0, -10.0)), (8, (-8.5, 6.0, -36.0)), (9, (1.0, 9.0, -14.0)), (10, (9.6, 6.4, 14.0)), (11, (14.2, 1.8, 10.0)), (12, (13.0, 0.0, 0.0)))])
_kick = keyed([(u / 12, dict(q=v)) for u, v in ((7, (-13.0, 0.0, -10.0)), (8, (-13.2, 5.6, -36.0)), (9, (-3.0, 9.4, -20.0)), (10, (9.0, 6.6, 12.0)), (11, (14.2, 1.8, 10.0)), (12, (13.0, 0.0, 0.0)))])      # a hind foot goes over its toes: they stay where they are until the paw is up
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
            q = (_swing if f[0] == 'f' else _kick)(v)['q']
            p[f], p[f + '_p'] = (x, q[1], z + q[0]), q[2]
    a = TAU * u
    side, up = math.sin(a - TAU * 1.0 / 12), math.cos(2 * a - TAU * 6 / 12)      # over the feet that hold it; up between footfalls
    hx, hy, hz = base['hip']
    p.update(hip=(-1.6 * sway * side, hy + 2.4 * up, hz), lean=-4.4 * sway * side, twist=-6 * math.cos(a), round=base['round'] + 3 * math.cos(2 * a))
    x, y, z = base['head']
    p.update(head=(1.5 * sway * math.sin(a - 0.9), y - 3 + 0.35 * ahead + 2.3 * math.cos(2 * a - TAU * 6 / 12 - 0.8), z + 2), hpitch=base['hpitch'] - 5 + 2.6 * math.cos(2 * a - 0.8), hroll=2.2 * sway * math.sin(a - 0.9),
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
clip('walk-stop', act(0.4, [(0, STEP0), (0.22, but(STAND, head=(0, 42, 37), hpitch=-5.0)), (0.4, STAND)], dict(fr=[(0.0, 0.10, 2)], bl=[(0.06, 0.20, 5)], fl=[(0.15, 0.29, 5)], br=[(0.25, 0.39, 5)]), path=_off), 0.4, 'walking', 'stand', path=_off)

# --- turning round on its feet, nose first, rump last -----------------------------------------------------------------------------
BACK = mirror(STAND)
clip('turn', act(0.8, [
    (0, STAND), (0.12, go(STAND, yaw=84.0, twist=-20.0, hyaw=16.0, hpitch=-4.0)), (0.28, go(STAND, yaw=54.0, twist=-24.0, hyaw=0.0, hpitch=-3.0, hip=(0, 38, -24), Q=0.4, lean=2.0, nod=(0, 4, 0))), (0.42, go(STAND, yaw=12.0, twist=-18.0, hyaw=-10.0, hpitch=-3.0, hip=(0, 39, -22), Q=0.45, nod=(0, 6, 0))),
    (0.56, go(STAND, yaw=-34.0, twist=-18.0, hyaw=-24.0, hip=(0, 39, -24), Q=0.42, lean=-2.0, nod=(0, 4, 0))), (0.70, go(BACK, yaw=-74.0, twist=-8.0, Q=0.34)), (0.8, BACK)],
    dict(fr=[(0.03, 0.17, 6), (0.33, 0.47, 6), (0.62, 0.74, 5)], fl=[(0.15, 0.29, 6), (0.45, 0.59, 6), (0.68, 0.79, 4)], bl=[(0.10, 0.24, 6), (0.40, 0.54, 6)], br=[(0.24, 0.38, 6), (0.54, 0.68, 6)]),
    lag=dict(Q=0.05), over=blink(0.40)), 0.8, 'stand', None, note='ends as stand in a mirror')

_turn = CLIPS['turn'].pose
CLIPS['turn'].pose = lambda t: but(_turn(t), light=1 if t < 0.40 else -1)                 # the light changes sides while its eyes are shut

# --- up onto its bottom, and down again ---------------------------------------------------------------------------------------------
clip('sit-down', act(0.7, [
    (0, STAND), (0.12, go(STAND, yaw=86.0, hip=(0, 33, -26), trunk=-4.0, round=24.0, hyaw=24.0, hpitch=-6.0, Q=0.25)), (0.27, go(STAND, yaw=64.0, hip=(0, 27, -20), trunk=24.0, round=34.0, hyaw=10.0, hpitch=0.0, fl=(14, 0, 20), fr=(-14, 0, 24))),
    (0.41, go(SIT, yaw=36.0, hip=(0, 24, -12), trunk=58.0, round=36.0, hyaw=2.0, hpitch=4.0, Q=0.42, fl=(19, 22, 34), fr=(-19, 20, 34))), (0.54, go(SIT, yaw=8.0, hip=(0, 24, -7), trunk=84.0, round=26.0, Q=0.46, fl=(21, 34, 28), fr=(-21, 34, 28))),
    (0.7, SIT)],
    dict(br=[(0.10, 0.24, 5), (0.34, 0.50, 4)], bl=[(0.20, 0.34, 5), (0.44, 0.58, 4)], fr=[(0.27, 0.68, [(0.41, (-19, 22, 34), -20), (0.54, (-21, 34, 29), 0)])], fl=[(0.29, 0.68, [(0.42, (19, 20, 34), -20), (0.55, (21, 34, 29), 0)])]), lag=dict(Q=0.05)), 0.7, 'stand', 'sit')
# It sinks and leans back first, looks where it is going, then comes over its own front paws: the drop is spread over half a second.
clip('stand-up', act(0.9, [
    (0, SIT), (0.14, go(SIT, hip=(0, 24, -8), trunk=83.0, round=27.0, hyaw=12.0, hpitch=5.0, look=(2.0, 0.0), Q=0.30)), (0.28, go(SIT, yaw=12.0, hip=(0, 25, -9), trunk=73.0, round=30.0, hyaw=22.0, hpitch=2.0, look=(1.0, 0.0), fl=(18, 22, 35), fr=(-18, 21, 36))),
    (0.44, go(SIT, yaw=38.0, hip=(0, 28, -14), trunk=48.0, round=34.0, hyaw=28.0, hpitch=0.0, fl=(15, 9, 38), fr=(-15, 7, 40))), (0.60, go(STAND, yaw=66.0, hip=(0, 33, -21), trunk=19.0, round=30.0, hyaw=32.0, hpitch=-3.0, Q=0.42)),
    (0.74, go(STAND, yaw=85.0, hip=(0, 39, -25), trunk=-4.0, round=19.0, hpitch=-5.0, Q=0.44)), (0.9, STAND)],
    dict(fr=[(0.16, 0.54, [(0.28, (-18, 21, 36), -8), (0.44, (-15, 7, 40), -18)])], fl=[(0.18, 0.60, [(0.30, (18, 21, 35), -8), (0.46, (15, 8, 39), -18)])], br=[(0.24, 0.38, 5), (0.58, 0.72, 4)], bl=[(0.34, 0.48, 5), (0.66, 0.80, 4)]), lag=dict(Q=0.05)), 0.9, 'sit', 'stand')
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


_shut = [(0.71, but(BALL, ball=0.93, fat=0.96, yaw=32.0, hyaw=32.0, trunk=76.0)), (0.78, but(BALL, fat=0.93, yaw=38.0, hyaw=38.0, trunk=66.0)), (0.90, but(BALL, fat=1.04, yaw=43.0, hyaw=43.0)), (1.05, BALL)]
clip('ball-in', act(1.4, [(0, SIT), (0.09, go(SIT, hip=(0, 24, -8), brow=0.25, Q=0.60, ear_l=-25.0, ear_r=-25.0, wide=1.12, round=28.0, nod=(0, -2, 0))), (0.19, FROWN), (0.29, but(FROWN, hpitch=-13.0)), (0.34, but(FROWN, hpitch=-26.0, brow=0.60, lid_l=1.0, lid_r=1.0, frown=0.3)), (0.47, TUCKED), (0.60, ROUND), *_shut, (1.5, {})],
                      IN(0.24, 0.60), over=rocking(0.90, 1.5)), 1.5, 'sit', 'ball')
CREEP = go(STAND, hip=(0, 30, -25), round=30.0, brow=0.54, frown=0.7, Q=0.75, hpitch=-11.0, nod=(0, -4, 0), ear_l=-62.0, ear_r=-62.0)
clip('ball-in-walk', act(1.3, [(0, STAND), (0.09, go(STAND, brow=0.30, Q=0.58, hip=(0, 38, -24), wide=1.12, ear_l=-20.0, ear_r=-20.0)), (0.19, CREEP), (0.29, but(CREEP, hpitch=-12.0)), (0.34, but(CREEP, hpitch=-20.0, head=tuple(float(a + b) for a, b in zip(CREEP['head'], (0, 6, -1))), brow=0.60, lid_l=1.0, lid_r=1.0, frown=0.3)),
                               (0.47, but(CREEP, lid_l=1.0, lid_r=1.0, frown=0.0, yaw=80.0, hyaw=44.0, trunk=20.0, round=84.0, brow=1.0, ball=0.28, hpitch=-50.0, head=(0, 42, 20), ear_l=-70.0, ear_r=-70.0, Q=0.9)), (0.60, but(ROUND, yaw=66.0, hyaw=56.0, trunk=44.0)),
                               (0.71, but(BALL, ball=0.93, fat=0.96, yaw=58.0, hyaw=56.0, trunk=56.0)), (0.78, but(BALL, fat=0.93, yaw=52.0, hyaw=52.0, trunk=66.0)), (0.90, but(BALL, fat=1.04, yaw=47.0, hyaw=47.0)), (1.05, BALL), (1.4, {})],
                           IN(0.24, 0.60), over=rocking(0.83, 1.4)), 1.4, 'stand', 'ball')


def huff(t):
    """Quick and shallow; one shiver through the spines, and a clench."""
    v = sum(bump(t, a, a + d) for a, d in ((0.0, 1.0), (1.0, 1.0), (2.0, 1.2)))
    return dict(squash=0.03 * v, fat=0.012 * v - 0.03 * bump(t, 2.62, 3.0), Q=-0.05 * v - 0.16 * abs(wave(t, 0.80, 1.06, 1.5)) + 0.0 * t, lean=1.6 * wave(t, 0.80, 1.06, 3))


clip('ball-rest', rest(BALL, 3.2, huff), 3.2, 'ball', 'ball', loop=True, fps=10, fast=[(0.8, 1.1)])
NOSE = but(PEEK, ball=0.90, brow=0.88, head=(0, 27, 3.5), hpitch=-8.0)
EYE = but(PEEK, ball=0.86, brow=0.86, head=(0, 27, 16), hpitch=-8.0)
clip('ball-peek', act(1.6, [(0, BALL), (0.10, but(NOSE, ball=0.95, brow=0.97, head=(0, 27, 1))), (0.32, NOSE), (0.56, {}), (0.70, EYE), (0.78, {}), (0.98, PEEK), (1.06, dict(look=(-3.0, 0.0))), (1.20, dict(look=(3.0, 0.5))), (1.6, but(PEEK, look=(0.0, 0.0)))],
                       {f: [(0.0, 1.6, 0.1)] for f in ALL4}, over=both(sniff((0.30, 0.58), up=3.0), blink(1.40), lambda t: dict(hpitch=0.0))), 1.6, 'ball', 'peek')


def rattle(a, b=0.5):
    """A shiver, and the quills lie down."""
    return lambda t: dict(lean=2.2 * wave(t, a, a + 0.34, 2), hroll=-3.0 * wave(t, a, a + 0.34, 2), Q=-0.10 * bump(t, a + 0.24, a + b))


OPEN4 = go(SIT, yaw=30.0, hyaw=22.0, hip=(0, 25, -14), trunk=34.0, round=70.0, brow=0.15, Q=0.68, hpitch=-4.0, fl=(14, 0, 34), fr=(-14, 0, 38), nod=(0, 2, 2), ear_l=-6.0, ear_r=-6.0, fat=1.02)
# It unfurls. Seen from the side, where a back that opens can be seen to open: the C straightens, the paws and feet unfold out of its mouth,
# the coat slides back off the ears, it lies there soles up, and only then turns to sit. The spines are the ball's own, spreading. From three real ones: hedgehog_study.md 3.20, H.
def curled(**k):
    """SIT with its back bent: the head hangs on the neck and swings with it, a good half as far as the back does."""
    q = {**SIT, 'unroll': 1.0, **k}
    if 'head' not in k:
        turn = 0.62 * ((q['trunk'] - q['round'] / 2) - (SIT['trunk'] - SIT['round'] / 2))
        q['head'] = tuple(float(v) for v in neck(q)[1] + K.rot(0, turn) @ (K.v3(SIT['head']) - neck(SIT)[1]))
    return q


_UNCURL = [
    (0.28, curled(unroll=0.14, ball=0.30, brow=0.22, yaw=50.0, hyaw=42.0, trunk=70.0, round=160.0, hip=(0, 31, -6), hpitch=-8.0, Q=0.85, fl=(14, 19, 31), fr=(-14, 19, 31), bl=(11, 9, 17), br=(-11, 9, 17), ear_l=-50.0, ear_r=-50.0, elbow=0.2)),
    (0.46, curled(unroll=0.38, ball=0.06, brow=0.08, yaw=52.0, hyaw=40.0, trunk=84.0, round=118.0, hip=(0, 28, -4), hpitch=-2.0, Q=0.76, fl=(16, 28, 36), fr=(-16, 28, 36), bl=(14, 13, 32), br=(-14, 13, 32), bl_p=45.0, br_p=45.0, ear_l=-35.0, ear_r=-35.0, elbow=0.4)),
    (0.64, curled(unroll=0.66, ball=0.0, yaw=42.0, hyaw=30.0, trunk=93.0, round=66.0, hip=(0, 26, -2), hpitch=6.0, Q=0.68, fl=(20, 36, 33), fr=(-20, 36, 33), bl=(15, 10, 36), br=(-15, 10, 36), bl_p=60.0, br_p=60.0, ear_l=-6.0, ear_r=-6.0, elbow=0.5)),
    (0.86, curled(unroll=0.95, yaw=14.0, hyaw=8.0, trunk=86.0, round=26.0, hpitch=6.0, Q=0.63, fl=(19, 32, 28), fr=(-19, 32, 28), bl=(15, 1, 22), br=(-15, 1, 22), bl_p=10.0, br_p=10.0, ear_l=6.0, ear_r=6.0, elbow=0.2))]
_OPEN = keyed([
    (0, but(PEEK, unroll=0.0)),
    (0.10, but(PEEK, unroll=0.0, ball=0.72, brow=0.50, fat=0.99, head=(0, 29, 22))),
    *[(round(0.30 + (t - 0.28) * 1.3, 2), k) for t, k in _UNCURL],
    (1.26, curled(Q=0.60)), (1.40, curled(Q=0.60)), (1.66, curled(Q=0.55)), (2.0, curled())])


def unfurl(t):
    b = add(_OPEN(t), both(rattle(1.38), blink(1.82))(t))
    if t > 1.30:
        b.pop('unroll')
    return b


clip('ball-out', unfurl, 2.0, 'peek', 'sit')

# --- a nap in a ball: `ball_up`, as the game calls it. Not shut: the nose tucked in on its tummy, and the face there to see ----------------
DOZE = but(PEEK, lid_l=1.0, lid_r=1.0, ball=0.62, brow=0.25, head=(0, 27, 25), hpitch=-10.0, hroll=8.0, Q=0.36, yaw=40.0, hyaw=20.0, fat=1.05)
POSES['doze'] = DOZE
_curl = but(OPEN4, ball=0.0, brow=0.0, Q=0.35, lid_l=0.6, lid_r=0.6, hpitch=-8.0, ear_l=-10.0, ear_r=-10.0)
_CLOSED = dict(lid_l=1.0, lid_r=1.0)
clip('ball_up-in', act(2.1, [
    (0, SIT), (0.16, go(SIT, hpitch=-3.0, lid_l=0.5, lid_r=0.5)), (0.42, go(SIT, trunk=77.0, round=30.0, hpitch=-14.0, **_CLOSED, Q=0.28, nod=(0, -3, 1))), (0.54, dict(lid_l=0.4, lid_r=0.4, hpitch=-2.0)), (0.66, go(SIT, yaw=8.0, hyaw=6.0, hpitch=1.0, lid_l=0.2, lid_r=0.2)),
    (0.92, but(_curl, yaw=22.0, hyaw=15.0, trunk=50.0, round=58.0, hip=(0, 25, -11))), (1.16, but(_curl, **_CLOSED, ball=0.22, brow=0.08, round=96.0, trunk=44.0, head=(0, 38, 30), Q=0.45)), (1.40, but(DOZE, ball=0.56, head=(0, 29, 26), hroll=3.0, fat=1.04, Q=0.50)),
    (1.62, but(DOZE, fat=1.07, hroll=9.0, head=(0, 26, 25))), (1.84, but(DOZE, hroll=5.0, Q=0.44)), (2.1, DOZE)],
    dict(fl=[(0.66, 1.0, [(0.82, (18, 14, 34), -20)]), (1.0, 1.48, 2)], fr=[(0.70, 1.04, [(0.86, (-18, 14, 36), -20)]), (1.04, 1.48, 2)], bl=[(0.80, 0.94, 3), (1.1, 1.48, 1)], br=[(0.88, 1.02, 3), (1.1, 1.48, 1)]),
    over=lambda t: dict(lean=3.0 * wave(t, 1.52, 1.96, 1.5))), 2.1, 'sit', 'doze', fps=30)


def dozing(t):
    """Long breaths, twice a round, and the nose goes at something in a dream."""
    v = 0.5 - 0.5 * math.cos(TAU * t / 2.4)
    return dict(fat=0.065 * v, head=(0, 1.6 * v, 1.2 * v), hpitch=2.2 * v, Q=0.11 * v, nose=0.9 * (bump(t, 3.0, 3.2) + bump(t, 3.22, 3.42)), hroll=-1.6 * bump(t, 2.9, 3.7))


clip('ball_up', rest(DOZE, 4.8, dozing), 4.8, 'doze', 'doze', loop=True, fps=10)
_WAKING = act(0.52, [(0, DOZE), (0.16, but(DOZE, lid_l=0.2)), (0.40, dict(look=(-2.0, 1.0))), (0.52, but(DOZE, lid_l=0.0, lid_r=0.0, hroll=2.0, hpitch=-2.0, ball=0.58, head=(0, 30, 26), look=(0.0, 1.0)))], {})
_WOKEN = keyed([
    (0.52, but(_WAKING(0.52), unroll=0.0)), *[(round(0.76 + (t - 0.28) * 1.3, 2), but(k, Q=k['Q'] - 0.12)) for t, k in _UNCURL],
    (1.76, curled(trunk=86.0, hpitch=15.0, mouth=0.8, **_CLOSED, Q=0.15, ear_l=-18.0, ear_r=-18.0)), (1.96, curled(trunk=86.0, hpitch=15.0, mouth=0.9, **_CLOSED, Q=0.15, ear_l=-18.0, ear_r=-18.0)),
    (2.12, curled(hpitch=-1.0, lid_l=0.5, lid_r=0.5, Q=0.5)), (2.4, curled())])


def waking(t):
    """One eye, the other, and it uncurls as it does from the fright; then a yawn, and its eyes come open slowly."""
    b = add(_WOKEN(t) if t > 0.52 else _WAKING(t), rattle(1.92)(t))
    if t > 1.80:
        b.pop('unroll')
    return b


clip('ball_up-out', waking, 2.4, 'doze', 'sit', fps=30)

# --- everyday moves -----------------------------------------------------------------------------------------------------------------
clip('stretch', act(1.9, [
    (0, STAND), (0.27, go(STAND, hip=(0, 43, -26), trunk=-18.0, round=4.0, hpitch=4.0, Q=0.15, ear_l=-10.0, ear_r=-10.0, fl=(13, 0, 32), fr=(-13, 0, 36))), (0.56, go(STAND, hip=(0, 45, -27), trunk=-24.0, round=-12.0, hpitch=12.0, Q=0.05, hyaw=24.0, lid_l=1.0, lid_r=1.0, mouth=0.0, ear_l=-18.0, ear_r=-18.0, fl=(14, 0, 36), fr=(-14, 0, 40), nod=(0, 2, 3))),
    (0.80, go(STAND, hip=(0, 38, -18), trunk=-8.0, round=-4.0, hpitch=9.0, Q=0.05, hyaw=24.0, lid_l=1.0, lid_r=1.0, hem=0.5)), (1.06, go(STAND, hip=(0, 30, -18), trunk=0.0, round=0.0, hpitch=9.0, Q=0.0, fat=1.02, hyaw=24.0, lid_l=1.0, lid_r=1.0, hem=0.9, fl=(14, 0, 46), fr=(-14, 0, 50), bl=(16, 6, -76), br=(-16, 6, -64), bl_p=-150.0, br_p=-150.0)), (1.36, {}),
    (1.60, go(STAND, hip=(0, 35, -24), trunk=-6.0, round=24.0, hpitch=-5.0, Q=0.45, lid_l=0.0, lid_r=0.0)), (1.9, STAND)],
    dict(fr=[(0.03, 0.18, 4), (0.86, 1.00, 3), (1.40, 1.56, 4)], fl=[(0.08, 0.23, 4), (0.92, 1.06, 3), (1.46, 1.62, 4)], br=[(0.80, 1.60, [(1.00, (-16, 6, -64), -150), (1.40, (-16, 7, -66), -154)])], bl=[(0.88, 1.70, [(1.08, (16, 6, -76), -150), (1.46, (16, 7, -78), -154)])]), over=lambda t: dict(br=(0, 0, 1.8 * wave(t, 1.06, 1.38, 2.5)), lean=0.8 * wave(t, 1.06, 1.38, 2.5))),
     1.9, 'stand', 'stand')
clip('yawn', act(1.4, [
    (0, SIT), (0.20, go(SIT, hpitch=-3.0, lid_l=0.5, lid_r=0.5)), (0.52, go(SIT, trunk=84.0, hpitch=17.0, lid_l=1.0, lid_r=1.0, mouth=1.0, tongue=0.0, Q=0.15, ear_l=-20.0, ear_r=-20.0, nod=(0, 2, -2), fl=(19, 24, 25), fr=(-19, 24, 25))), (0.80, dict(mouth=1.1, hpitch=19.0)),
    (0.93, go(SIT, hpitch=-2.0, lid_l=1.0, lid_r=1.0, mouth=0.0)), (1.10, dict(lid_l=0.5, lid_r=0.5, hpitch=1.0)), (1.4, SIT)], over=lambda t: dict(tongue=0.0)), 1.4, 'sit', 'sit')
clip('sit_and_look', act(2.6, [
    (0, SIT), (0.12, dict(look=(-3.0, 0.0))), (0.40, go(SIT, twist=-7.0, hyaw=-28.0, hroll=-3.0, look=(-2.0, 0.0), Q=0.42)), (0.98, {}), (1.08, dict(look=(3.0, 0.0))), (1.24, go(SIT, hpitch=0.0, hyaw=0.0, look=(2.0, 0.0), nod=(0, -3, 0))), (1.44, go(SIT, twist=7.0, hyaw=28.0, hroll=3.0, hpitch=5.0, look=(2.0, 0.0), Q=0.42)),
    (2.05, {}), (2.36, go(SIT, hyaw=0.0)), (2.6, SIT)], over=both(sniff((0.45, 0.85), (1.52, 1.92)), blink(1.02, 2.2))), 2.6, 'sit', 'sit')
GROOM = go(SIT, trunk=77.0, hpitch=-6.0, elbow=1.0, lid_l=0.6, lid_r=0.6, tongue=0.0, fl=(8, 50, 50), fr=(-8, 48, 50), fl_p=40.0, fr_p=40.0)


def wiping(s, a, n):
    """One paw, from behind the ear, past the eye, to the nose: n times from a."""
    return [q for i in range(n) for q in ((a + 0.36 * i, (s * 41, 80, 34), 20), (a + 0.36 * i + 0.12, (s * 37, 66, 47), 34), (a + 0.36 * i + 0.24, (s * 14, 52, 55), 52))]


def wiped(t):
    out = dict(ear_l=0.0, ear_r=0.0)
    for ear, a in (('ear_l', 0.62), ('ear_r', 1.44)):
        out[ear] = -34 * sum(bump(t, a + 0.36 * i - 0.04, a + 0.36 * i + 0.30) for i in range(2))
    return {**out, 'tongue': 0.9 * (bump(t, 0.34, 0.50) + bump(t, 1.20, 1.36))}


clip('groom', act(2.6, [(0, SIT), (0.14, go(SIT, hpitch=-4.0)), (0.32, GROOM), (0.52, {}), (0.66, but(GROOM, hroll=13.0, lid_l=1.0, lid_r=1.0, head=(3, 66, 11))), (1.12, {}), (1.26, but(GROOM, hroll=0.0)), (1.48, but(GROOM, hroll=-13.0, lid_l=1.0, lid_r=1.0, head=(-3, 66, 11))), (1.98, {}),
                          (2.14, go(SIT, hpitch=2.0, lid_l=0.5, lid_r=0.5)), (2.34, SIT), (2.6, SIT)],
                  dict(fl=[(0.05, 2.20, [(0.32, GROOM['fl'], 40), (0.50, GROOM['fl'], 40)] + wiping(1, 0.62, 2) + [(1.36, (13, 38, 40), 10), (1.96, (13, 38, 40), 10)])],
                       fr=[(0.08, 2.24, [(0.34, (-11, 38, 41), 10), (1.06, (-11, 38, 41), 10), (1.20, GROOM['fr'], 40), (1.34, GROOM['fr'], 40)] + wiping(-1, 1.44, 2) + [(2.10, (-13, 40, 40), 10)])]), over=both(wiped, sniff((2.26, 2.56)))), 2.6, 'sit', 'sit', fast=[(0.5, 2.1)])
ITCH = go(SIT, yaw=46.0, hyaw=30.0, lean=-7.0, hip=(4, 26, -8), round=34.0, hroll=-19.0, hpitch=0.0, lid_l=1.0, lid_r=1.0, Q=0.42, ear_r=-26.0, br=(-46, 60, 19), br_p=56.0, br_w=0.0, nod=(2, -4, 0), fl=(18, 26, 27), fr=(-14, 26, 28))


def scratching(t):
    k = hold(t, 0.34, 0.86, 0.07) + hold(t, 0.94, 1.30, 0.07)
    w = [1.0, 0.1, -1.0, 0.1][int(round(t * 30)) % 4]
    return dict(br=(3 * w * k, 10 * w * k, -3 * w * k), br_p=12 * w * k, hroll=2.6 * w * k, lean=1.2 * w * k, ear_r=-20 * w * k, Q=0.08 * abs(w) * k)


clip('scratch', act(1.9, [(0, SIT), (0.16, go(SIT, lean=6.0, hroll=-6.0, look=(-3.0, 0.0))), (0.34, ITCH), (1.30, ITCH), (1.42, but(ITCH, lean=-13.0, hroll=-6.0, lid_l=0.0, lid_r=0.0, wide=1.12, Q=0.6)), (1.60, go(SIT, yaw=12.0, hyaw=6.0, lean=4.0, hroll=3.0, hpitch=4.0, Q=0.55)), (1.9, SIT)],
                    dict(br=[(0.10, 1.66, [(0.22, (-34, 26, 14), 20), (0.34, ITCH['br'], 64), (1.32, ITCH['br'], 64), (1.46, (-47, 30, 8), 20), (1.56, (-38, 12, 14), 10)])], fr=[(0.1, 1.6, 0.1)], fl=[(0.1, 1.6, 0.1)], bl=[(0.12, 0.28, 4), (1.46, 1.62, 4)]), over=scratching), 1.9, 'sit', 'sit')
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
clip('snuffle', act(2.4, [(0, STAND), (0.30, DIG), (0.50, but(DIG, hyaw=20.0)), (0.86, but(DIG, hyaw=44.0, hpitch=-13.0)), (1.22, but(DIG, hyaw=20.0)), (1.58, but(DIG, hyaw=40.0)), (1.80, go(STAND, hpitch=10.0, Q=0.42, ear_l=10.0, ear_r=10.0)), (2.12, {}), (2.4, STAND)],
                    dict(fr=[(0.90, 1.04, 5), (1.70, 1.84, 4)], fl=[(1.26, 1.40, 5), (1.78, 1.92, 4)]), over=both(sniff((0.30, 1.62), rate=5.0, up=1.5), sniff((1.82, 2.22), up=1.0), lambda t: dict(hip=(2.4 * math.sin(TAU * (t - 0.6) / 0.72) * hold(t, 0.3, 1.7), 0, 0)))), 2.4, 'stand', 'stand')
CLIPS['snuffle'].note = 'its own idle'
UPS = lambda t: (0.0, 11 * 4 * (u := (t - 0.86) / 0.18) * (1 - u) if 0.86 < t < 1.04 else 0.0)
clip('wake_up', act(1.9, [(0, SIT), (0.28, go(SIT, lid_l=0.6, lid_r=0.65, hpitch=-6.0, Q=0.22, nod=(0, -2, 0))), (0.40, dict(lid_l=0.4, lid_r=0.5)), (0.80, go(SIT, trunk=74.0, round=34.0, lid_l=1.0, lid_r=1.0, hpitch=-20.0, hroll=6.0, Q=0.08, ear_l=-18.0, ear_r=-18.0, nod=(1, -5, 1))), (0.86, {}),
                          (0.93, go(SIT, trunk=86.0, wide=1.18, Q=0.95, ear_l=14.0, ear_r=14.0, hpitch=6.0)), (1.06, go(SIT, hip=(0, 23, -7), fat=1.05, wide=1.16, Q=0.8)), (1.22, go(SIT, wide=1.12, Q=0.7)), (1.32, go(SIT, wide=1.08, Q=0.62, hyaw=-20.0, look=(-2.5, 0.0))), (1.46, {}),
                          (1.58, go(SIT, Q=0.5, hyaw=20.0, look=(2.5, 0.0))), (1.68, {}), (1.9, SIT)],
                    {f: [(0.86, 1.03 + 0.01 * (f[0] == 'b'), [(0.95, (SIT[f][0] * 1.1, SIT[f][1] + 3, SIT[f][2]), -12 * (f[0] == 'b'))])] for f in ALL4}, path=UPS), 1.9, 'sit', 'sit', path=UPS)


def look_at(yaw, pitch):
    k = yaw / 36
    return go(SIT, hyaw=float(yaw), hpitch=3.0 + pitch, look=(2.6 * k, pitch / 8), nod=(2 * k, pitch / 10, -abs(pitch) / 10), twist=5 * k, hroll=-2 * k, ear_l=6.0 * (k > 0), ear_r=6.0 * (k < 0))


LOOKS_AT = [(y, q) for q in (18, 0, -14) for y in (-36, -24, -12, 0, 12, 24, 36)]
clip('look_at_cursor', lambda t: look_at(*LOOKS_AT[min(20, round(t * 10))]), 2.0, fps=10, note='a grid, 7 across and 3 up, not a move')

# --- when it is played with ---------------------------------------------------------------------------------------------------------------------------------
GIG = go(SIT, trunk=86.0, hip=(0, 25, -5), round=22.0, nod=(0, 5, 7), elbow=0.8, lid_l=1.0, lid_r=1.0, happy=1.0, mouth=0.55, Q=0.30, hpitch=4.0, fl=(17, 40, 37), fr=(-17, 38, 38), bl=(18, 13, 30), br=(-18, 13, 30), bl_p=62.0, br_p=62.0)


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


JUMP, HI, BIG = leap(0.14, 0.58, 72), leap(0.24, 0.58, 46), leap(0.27, 0.84, 112)
clip('eep', act(1.2, [
    (0, SIT), (0.08, go(SIT, fat=1.08, hip=(0, 18, -7), wide=1.24, mouth=0.35, Q=0.75, ear_l=10.0, ear_r=10.0)), (0.13, {}), (0.22, go(SIT, brow=0.10, Q=1.0, wide=1.28, mouth=0.70, ear_l=-28.0, ear_r=-28.0, fl=(33, 48, 24), fr=(-33, 48, 24))), (0.38, go(SIT, round=52.0, trunk=74.0, brow=0.08, Q=0.95, wide=1.26, mouth=0.65, fl=(16, 34, 30), fr=(-16, 34, 30))),
    (0.54, go(SIT, brow=0.05, Q=0.5, wide=1.22, mouth=0.45)), (0.64, go(SIT, hip=(0, 18, -7), fat=1.09, Q=0.85, hpitch=-4.0, wide=1.14, mouth=0.25)), (0.76, go(SIT, hip=(0, 28, -7), fat=0.98, Q=0.7, wide=1.12)), (0.88, go(SIT, fat=1.02, Q=0.65, hyaw=-12.0, look=(-3.0, 0.0))), (1.02, go(SIT, Q=0.5, hyaw=8.0, look=(3.0, 0.0))), (1.2, SIT)],
    tucked(0.14, 0.58, (20, 36, 28), (19, 8, 20)), path=JUMP), 1.2, 'sit', 'sit', path=JUMP)
WAVE1 = go(SIT, hroll=-6.0, happy=1.0, lid_l=1.0, lid_r=1.0, Q=0.4, ear_l=8.0, ear_r=8.0, fl=(52, 62, 17), fl_p=60.0)
clip('hello', act(1.7, [
    (0, SIT), (0.10, dict(wide=1.12)), (0.21, go(SIT, hip=(0, 22, -7), trunk=74.0, fat=1.05, Q=0.30, wide=1.12, ear_l=-10.0, ear_r=-10.0)), (0.30, go(SIT, trunk=86.0, Q=0.2, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.4, hpitch=8.0, fl=(46, 58, 16), fr=(-46, 58, 16), nod=(0, 2, 0))), (0.42, dict(Q=0.35, mouth=0.5)),
    (0.60, go(SIT, hip=(0, 22, -7), fat=1.06, Q=0.6, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.3)), (0.78, WAVE1), (1.36, {}), (1.60, but(SIT, happy=1.0, lid_l=0.0, lid_r=0.0)), (1.7, SIT)],
    {**tucked(0.24, 0.58, (46, 58, 16), (20, 8, 20)), 'fl': [(0.22, 1.60, [(0.32, (46, 58, 16), 20), (0.60, (24, 40, 28), 0), (0.78, (52, 63, 17), 60), (1.36, (52, 63, 17), 60)])]}, path=HI, over=lambda t: dict(fl=(7 * wave(t, 0.76, 1.38, 2.5), 0, 0), fl_w=22 * wave(t, 0.76, 1.38, 2.5), hroll=2 * wave(t, 0.80, 1.40, 2.5))),
     1.7, 'sit', 'sit', path=HI, fps=30)
CHEER = go(SIT, trunk=86.0, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.5, hpitch=9.0, Q=0.5, fl=(52, 68, 14), fr=(-52, 68, 14), fl_p=60.0, fr_p=60.0, ear_l=10.0, ear_r=10.0)
clip('celebrate', act(1.8, [
    (0, SIT), (0.10, dict(wide=1.12, look=(0.0, 3.0))), (0.22, go(SIT, hip=(0, 21, -7), trunk=70.0, fat=1.07, Q=0.25, ear_l=-14.0, ear_r=-14.0, fl=(22, 20, 14), fr=(-22, 20, 14))), (0.34, but(CHEER, Q=0.2, y=0.0)), (0.56, but(CHEER, Q=0.7, mouth=0.7, yaw=0.0)), (0.76, but(CHEER, Q=0.45)),
    (0.90, go(CHEER, hip=(0, 21, -7), fat=1.07, Q=0.95)), (1.02, but(CHEER, Q=0.8)), (1.36, but(CHEER, Q=0.6)), (1.60, but(SIT, happy=1.0, lid_l=0.6, lid_r=0.6)), (1.72, but(SIT, happy=1.0)), (1.8, SIT)],
    {**{n: [(0.12, 1.62, [(0.22, (s * 22, 20, 14), -20), (0.36, CHEER[n], 60), (1.36, CHEER[n], 60)])] for n, s in (('fl', 1), ('fr', -1))}, **{n: [(0.25, 0.87, [(0.38, (s * 20, 9, 14), -50), (0.62, (s * 25, 12, 24), 20)])] for n, s in (('bl', 1), ('br', -1))}},
    path=BIG, over=lambda t: dict(yaw=-360 * float(K.ease((t - 0.32) / 0.48)) if t < 0.86 else 0.0, hyaw=-360 * float(K.ease((t - 0.30) / 0.46)) if t < 0.86 else 0.0, lean=2.0 * wave(t, 0.98, 1.36, 3))), 1.8, 'sit', 'sit', path=BIG, note='one whole turn in the air')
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
    s, late = math.sin(a), math.sin(a - 0.6)
    return dict(hroll=17 * s * k, head=(9 * s * k, -3 * k + 2 * math.cos(a) * k, 4 * math.cos(a) * k), hyaw=11 * math.sin(a + 0.9) * k, lean=10 * late * k, hip=(3 * late * k, 0, 0), ear_l=15 * math.sin(a - 1.2) * k, ear_r=-15 * math.sin(a - 1.2) * k, lid_l=(0.42 + 0.22 * math.sin(2 * a)) * k, lid_r=(0.42 - 0.22 * math.sin(2 * a)) * k, mouth=(0.30 + 0.10 * math.sin(2 * a + 1.0)) * k, hpitch=5 * math.cos(a) * k,
                look=(3.4 * math.sin(2 * a) * k, 3 * math.cos(2 * a) * k), Q=0.14 * k, fl=(0, -9 * late * k, 0), fr=(0, 9 * late * k, 0))


# the arms go out to keep it upright, the eyes go round
_WIDE = go(SIT, bl_w=30.0, br_w=30.0, fl=(34, 38, 22), fr=(-34, 38, 22))
clip('dizzy', act(2.5, [(0, SIT), (0.25, _WIDE), (0.56, {}), (0.74, but(_WIDE, br=(-25, 0, 21))), (1.22, {}), (1.42, _WIDE), (1.70, {}), (2.05, SIT), (2.5, SIT)],
                  {**{f: [(0.03, 2.05, [(0.25, (s * 34, 38, 22), 0), (1.70, (s * 34, 38, 22), 0)])] for f, s in (('fl', 1), ('fr', -1))}, 'br': [(0.58, 0.72, 6), (1.24, 1.40, 6)]},
                  over=both(reeling, shaking(1.80, 2.36, 0.6, 3.6), blink(2.36))), 2.5, 'sit', 'sit')

# --- picked up, thrown, landing, the wall -------------------------------------------------------------------------------------------------------------------
STARTLED = dict(wide=1.24, mouth=0.5, Q=0.85, look=(0.0, -4.0), ear_l=-18.0, ear_r=-18.0, elbow=0.55, fl=(36, 63, 26), fr=(-36, 62, 26))      # paws out, quills up: taken by surprise
clip('pickup', act(0.4, [(0, SIT), (0.08, go(SIT, trunk=84.0, wide=1.22, Q=0.8, mouth=0.45, nod=(0, 2, 0))), (0.24, but(HELD, y=8.0, **STARTLED)), (0.5, but(HELD, **STARTLED)), (0.7, HELD)], {**{f: [(0.03, 0.7, [(0.24, (sg * 36, 63, 26), 20), (0.5, (sg * 36, 62, 26), 20)])] for f, sg in (('fl', 1), ('fr', -1))}, 'bl': [(0.07, 0.34, 0.1)], 'br': [(0.09, 0.36, 0.1)]}), 0.7, 'sit', 'held')


def dangling(t):
    s = lambda d, n=1: math.sin(TAU * n * t / 1.6 - d) + math.sin(d)
    paddle = hold(t, 0.5, 1.2, 0.15) * math.sin(TAU * 3 * t)
    return dict(hip=(5.0 * s(0), 0, 0), lean=7.0 * s(0), hroll=-5.0 * s(0.5), bl=(9 * s(0.7), 3 + 4 * paddle, 7 * paddle), br=(9 * s(0.9), -4 * paddle, -7 * paddle), fl=(1.5 * s(0.2), 1.0 * s(0.5, 2), 0), fr=(1.5 * s(0.2), -1.0 * s(0.5, 2), 0), ear_l=3 * s(0.6), ear_r=-3 * s(0.6))


clip('held', rest(HELD, 1.6, dangling, blink(0.3)), 1.6, 'held', 'held', loop=True)
clip('let-go', act(0.3, [(0, HELD), (0.3, AIR)], FREE(0.3)), 0.3, 'held', 'air')
clip('held-ball', act(0.4, [(0, HELD), (0.08, but(HELD, brow=0.54, frown=0.5, Q=0.8, ear_l=-60.0, ear_r=-60.0)), (0.15, but(TUCKED, y=14.0, ball=0.30, bl=(12, 14, 18), br=(-12, 12, 16))), (0.22, but(ROUND, y=22.0)), (0.30, but(BALL, y=20.0, fat=0.96)), (0.4, but(BALL, y=20.0))], FREE(0.4)), 0.4, 'held', None, note='thrown: the game spins the ball from here')


def fluttering(t):
    s = lambda d, n=1: math.sin(TAU * n * t / 0.6 - d) + math.sin(d)
    return dict(fl=(0, 3.5 * s(0), 4 * s(1.2)), fr=(0, -3.5 * s(0), -4 * s(1.2)), bl=(0, -3 * s(0.3), -4 * s(1.5)), br=(0, 3 * s(0.3), 4 * s(1.5)), ear_l=5 * s(0.6), ear_r=-5 * s(0.6), lean=2 * s(0), Q=0.03 * s(0.9, 2))


clip('air', rest(AIR, 0.6, fluttering), 0.6, 'air', 'air', loop=True)
clip('land', falling(16.0, 0.06, act(0.6, [
    (0, AIR), (0.07, go(STAND, pale=0.75, hip=(0, 42, -25), yaw=78.0, hyaw=30.0, wide=1.1, Q=0.2)), (0.17, go(STAND, pale=0.35, hip=(0, 32, -25), fat=1.05, hem=0.7, Q=0.45, hpitch=-3.0, lid_l=0.7, lid_r=0.7, nod=(0, -3, 0))), (0.25, dict(Q=0.62)), (0.38, go(STAND, hip=(0, 41, -26), Q=0.45)), (0.6, STAND)],
    dict(br=[(0, 0.06, 0.1)], bl=[(0, 0.08, 0.1)], fr=[(0, 0.09, 0.1)], fl=[(0, 0.11, 0.1)]))), 0.6, 'air', 'stand')
# over and over the way it is going. From the second time it touches down it turns by just as much as it travels (its radius
# is CORE): that kicks it on a little, and it rolls out, rocks back and is still
HIT, V, STILL = 0.40, 240.0, 134.0                                       # degrees a second, and degrees in all, once it rolls


def _rolled(t):
    s, bounce = max(0.0, t - HIT), 0.23
    if s < bounce:
        return V * s
    far = STILL + 4.0 - V * bounce                                       # a little past where it stops
    T = 2 * far / V
    u = min(1.0, (s - bounce) / T)
    return V * bounce + far * (2 * u - u * u) - 4.0 * float(K.ease((s - bounce - T) / 0.16))


_spun = lambda t: -((360 - STILL) * min(1.0, t / HIT) + _rolled(t))
_flat = keyed([(t, dict(q=(v,))) for t, v in ((0, 0.0), (0.05, 0.03), (0.075, -0.16), (0.11, -0.10), (0.15, 0.06), (0.25, 0.0), (0.39, 0.03), (0.42, -0.09), (0.47, 0.03), (0.53, 0.0), (0.62, 0.0), (0.645, -0.05), (0.70, 0.0), (1.5, 0.0))])
ROLL = lambda t: (32 * min(1.0, t / HIT) + math.radians(_rolled(t)) * CORE, 0.0)
clip('land-ball', falling(20.0, 0.05, act(1.5, [(0, but(BALL, y=20.0)), (0.06, but(BALL, y=0.0)), (0.09, {}), (0.25, but(BALL, y=30.0)), (0.40, but(BALL, y=0.0)), (0.43, {}), (0.53, but(BALL, y=11.0)), (0.63, BALL), (1.5, {})],
                      {f: [(0.0, 1.5, 0.1)] for f in ALL4}, path=ROLL, over=lambda t: dict(spin=_spun(t) % 360 if t < 1.499 else 0.0, squash=_flat(t)['q'][0]))), 1.5, None, 'ball', path=ROLL, note='then ball-peek and ball-out')
CLIMB_T, REACH = 16 / 30, 46.0
RISE, PULL = REACH / CLIMB_T, 2.6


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
    for f in ALL4:                                                       # it goes up in pulls, one for each reach of a paw
        p[f] = (p[f][0], p[f][1] - PULL * math.sin(2 * a), p[f][2])
    hx, hy, hz = WALL['hip']
    p.update(hip=(1.8 * math.sin(a), hy + 1.6 * math.cos(2 * a) - 1.6, hz), lean=-4.5 * math.sin(a), twist=4 * math.sin(a), round=WALL['round'] + 7 * math.cos(2 * a) - 7)
    x, y, z = WALL['head']
    p.update(head=(x - 1.2 * math.sin(a - 0.5) - 1.2 * math.sin(0.5), y + 1.2 * math.cos(2 * a - 0.5) - 1.2 * math.cos(0.5), z), Q=0.25 + 0.05 * math.cos(2 * a - 1) - 0.05 * math.cos(1))
    return p


clip('climb', climb, CLIMB_T, 'wall', 'wall', loop=True, path=lambda t: (0.0, RISE * t + PULL * math.sin(2 * TAU * t / CLIMB_T)))
clip('wall-on', act(0.6, [(0, STAND), (0.14, go(STAND, hip=(0, 36, -24), trunk=10.0, hpitch=8.0)), (0.36, go(WALL, hip=(0, 34, 4), trunk=72.0)), (0.6, WALL)],
                    dict(fr=[(0.12, 0.40, [(0.28, (-17, 50, 48), 50)])], fl=[(0.15, 0.44, [(0.31, (17, 56, 48), 50)])], br=[(0.32, 0.54, [(0.44, (-14, 14, 34), 40)])], bl=[(0.36, 0.60, [(0.48, (14, 20, 34), 40)])])), 0.6, 'stand', 'wall')
clip('wall-off', act(0.5, [(0, WALL), (0.10, go(WALL, hip=(0, 32, 26), round=24.0)), (0.24, go(WALL, yaw=88.0, y=6.0, hip=(0, 38, 8), trunk=64.0, round=4.0, hyaw=36.0, hpitch=8.0)), (0.36, go(AIR, yaw=78.0, y=13.0, hip=(0, 42, -14), trunk=28.0, hyaw=31.0)), (0.5, AIR)],
                    dict(fr=[(0.10, 0.48, [(0.24, (-19, 62, 40), 40), (0.36, (-19, 24, 42), 10)])], fl=[(0.12, 0.48, [(0.26, (19, 64, 38), 40), (0.38, (19, 24, 40), 10)])], br=[(0.14, 0.5, [(0.25, (-18, 10, 34), 10), (0.36, (-18, 4, -10), -40)])], bl=[(0.16, 0.5, [(0.27, (18, 14, 32), 10), (0.38, (18, 6, -12), -40)])])), 0.5, 'wall', 'air')

# --- flying, for the aviator cap. It has no ears to do it with, so it takes a great breath and goes up like a balloon -----------------------
HIGH = 102.0
FULL = go(SIT, hip=(0, 52, -12), trunk=86.0, round=20.0, fat=1.84, Q=0.60, elbow=0.5, wide=1.06, head=(0, 94, 43), fl=(55, 60, 30), fr=(-55, 60, 30), fl_p=20.0, fr_p=20.0, bl=(22, 12, 30), br=(-22, 12, 30), bl_p=46.0, br_p=46.0, ear_l=6.0, ear_r=6.0)
FLY_T = 2.4


def drifting(t, k=1.0):
    """It swims with its paws and hardly moves; it turns a little each way, bobbing, and is very pleased."""
    a, s = TAU * t / FLY_T, math.sin(TAU * 5 * t / FLY_T)
    c, w = math.cos(TAU * 5 * t / FLY_T), math.sin(a)
    return dict(y=(5.0 * math.sin(2 * a)) * k, yaw=24 * w * k, hyaw=13 * math.sin(a - 0.35) * k + 13 * math.sin(0.35) * k, lean=6 * w * k, hroll=-3 * w * k, fat=0.03 * math.sin(2 * a) * k,
                fl=(3 * c * k, 9 * s * k, 4 * c * k), fr=(-3 * c * k, 9 * s * k, 4 * c * k), fl_p=-18 * c * k, fr_p=-18 * c * k, bl=(0, 4 * c * k, 3 * s * k), br=(0, -4 * c * k, -3 * s * k), bl_p=12 * c * k, br_p=-12 * c * k,
                ear_l=5 * math.sin(2 * a) * k, ear_r=5 * math.sin(2 * a) * k)


def pleased(t):
    k = hold(t, 1.05, 2.05, 0.12, 0.16)
    return dict(happy=1.0 if k > 0.5 else 0.0, lid_l=k, lid_r=k, mouth=0.5 * k)


clip('fly', lambda t: add(dict(FULL), both(drifting, pleased, blink(0.4))(t)), FLY_T, None, None, loop=True, path=lambda t: (0.0, 0.0))
A0 = POSES['aloft'] = CLIPS['fly'].pose(0.0)
CLIPS['fly'].a = CLIPS['fly'].b = 'aloft'
UP_AT, IN_T = 1.0, 2.0


def _rise(t):
    u = min(1.0, max(0.0, (t - UP_AT) / (IN_T - UP_AT)))
    return 0.0, HIGH * (u * u * (3 - 2 * u) * 0.6 + 0.4 * (1 - (1 - u) ** 2) * u)


_gulp = lambda f, **k: go(SIT, fat=f, hip=(0, 26 + 14 * (f - 1), -7 - 5 * (f - 1)), head=(0, 70 + 22 * (f - 1), 9 + 38 * (f - 1)), fl=(17 + 40 * (f - 1), 27 + 22 * (f - 1), 25 + 26 * (f - 1)), fr=(-17 - 40 * (f - 1), 27 + 22 * (f - 1), 25 + 26 * (f - 1)), bl=(15 + 8 * (f - 1), 0, 17 + 6 * (f - 1)), br=(-15 - 8 * (f - 1), 0, 17 + 6 * (f - 1)), Q=0.35 + 0.4 * (f - 1), **k)
_paw = lambda s, f: (s * (17 + 40 * (f - 1)), 27 + 22 * (f - 1), 25 + 34 * (f - 1))      # in front of the tummy, and pushed out to its sides as it swells
clip('fly-in', act(IN_T, [
    (0, SIT), (0.13, dict(look=(0.0, 4.0), hpitch=10.0, wide=1.10)), (0.28, _gulp(0.95, trunk=74.0, hpitch=0.0, mouth=0.0, lid_l=0.2, lid_r=0.2)), (0.46, _gulp(1.28, hpitch=13.0, mouth=0.6, wide=1.10)), (0.54, _gulp(1.23, hpitch=4.0, mouth=0.0, wide=1.12)),
    (0.64, _gulp(1.18, trunk=78.0, hpitch=1.0, lid_l=0.2, lid_r=0.2)), (0.84, _gulp(1.62, hpitch=13.0, mouth=0.7, wide=1.12)), (0.92, _gulp(1.57, hpitch=3.0, mouth=0.0, **_CLOSED, tight=1.0)), (1.00, _gulp(1.66, hpitch=4.0, **_CLOSED, tight=1.0)),
    (1.20, but(FULL, fat=1.90, **_CLOSED, tight=1.0, bl=(21, 5, 24), br=(-21, 5, 24), bl_p=-20.0, br_p=-20.0)), (1.36, dict(fat=1.84)), (1.46, but(FULL, wide=1.20, look=(0.0, -4.0), hpitch=-2.0)), (1.74, but(FULL, wide=1.16, look=(0.0, -3.0), hpitch=-1.0)), (IN_T, FULL)],
    {**{f: [(0.02, IN_T, [(0.28, _paw(s, 0.95), 0), (0.46, _paw(s, 1.28), 0), (0.64, _paw(s, 1.18), 0), (0.84, _paw(s, 1.62), 5), (1.00, _paw(s, 1.66), 5), (1.24, (s * 53, 55, 36), 14)])] for f, s in (('fl', 1), ('fr', -1))}, **{f: [(0.36, 0.44, 0.1), (0.72, 0.82, 0.1), (UP_AT, IN_T, [(1.20, (s * 21, 5, 24), -24), (1.50, (s * 22, 11, 30), 30)])] for f, s in (('bl', 1), ('br', -1))}},
    path=_rise, over=lambda t: drifting(t - IN_T, float(K.ease((t - 1.40) / 0.55))) if t > 1.40 else {}), IN_T, 'sit', 'aloft', path=_rise)
OUT_T, DOWN_AT = 2.1, 1.30
_FALL = [(0.0, 0, 0), (0.22, 0, 10), (0.40, 34, 120), (0.58, 45, 25), (0.72, 48, 25), (0.90, 80, 120), (1.04, 88, 40), (DOWN_AT, HIGH, 230)]      # seconds, units down, units a second


def _sink(t):
    """Two breaths let go, and it drops at each; the last of it is a plain fall."""
    for (a, y0, v0), (b, y1, v1) in zip(_FALL, _FALL[1:]):
        if t <= b:
            h = b - a
            u = max(0.0, (t - a) / h)
            return 0.0, -(y0 * (1 + 2 * u) * (1 - u) ** 2 + h * v0 * u * (1 - u) ** 2 + y1 * u * u * (3 - 2 * u) - h * v1 * u * u * (1 - u))
    return 0.0, -HIGH


def _air(f, **k):
    """In the air, with that much breath left."""
    u = (1.84 - f) / 0.84
    m = lambda a, b: tuple(x + (y - x) * u for x, y in zip(a, b))
    return but(FULL, fat=f, hip=m(FULL['hip'], (0, 34, -7)), head=m(FULL['head'], (0, 80, 10)), fl=m(FULL['fl'], (28, 42, 26)), fr=m(FULL['fr'], (-28, 42, 26)), bl=m(FULL['bl'], (16, 5, 18)), br=m(FULL['br'], (-16, 5, 18)), bl_p=46.0 * (1 - u), br_p=46.0 * (1 - u), Q=0.60 - 0.2 * u, elbow=0.5 * (1 - u), **k)


_o = dict(mouth=0.75, frown=0.0)
_puffs = lambda t: hold(t, 0.22, 0.46, 0.05, 0.08) + hold(t, 0.72, 0.96, 0.05, 0.08)
clip('fly-out', act(OUT_T, [
    (0, A0), (0.14, but(FULL, wide=1.12, look=(0.0, -4.0), hpitch=-2.0)), (0.22, dict(hpitch=2.0, fat=1.90)), (0.42, _air(1.46, **_o, wide=1.10, hpitch=5.0)), (0.56, _air(1.50, wide=1.14, look=(0.0, -4.0), hpitch=-2.0)), (0.72, _air(1.52, wide=1.10, look=(0.0, -4.0), hpitch=0.0)),
    (0.92, _air(1.12, **_o, wide=1.10, hpitch=5.0)), (1.08, _air(1.04, wide=1.22, look=(0.0, -4.0), hpitch=-3.0)), (DOWN_AT - 0.02, go(SIT, wide=1.2, Q=0.5, hip=(0, 30, -7), fl=(30, 46, 24), fr=(-30, 46, 24))),
    (1.40, go(SIT, hip=(0, 20, -7), trunk=74.0, fat=1.10, Q=0.95, hpitch=-3.0, **_CLOSED, tight=1.0, ear_l=-16.0, ear_r=-16.0)), (1.46, {}), (1.60, go(SIT, trunk=86.0, Q=0.7, wide=1.10)), (1.76, but(SIT, happy=1.0, **_CLOSED, Q=0.5)), (1.98, but(SIT, happy=1.0, Q=0.36)), (OUT_T, SIT)],
    {**{f: [(0.0, 1.62, 0.1)] for f in ('fl', 'fr')}, **{f: [(0.0, DOWN_AT, [(0.42, (s * 21, 11, 26), 36), (0.92, (s * 18, 7, 21), 22), (1.15, (s * 16, 3, 18), 4), (1.27, (s * 15, 1.0, 17), 0)])] for f, s in (('bl', 1), ('br', -1))}}, path=_sink,
    over=both(rattle(1.52), lambda t: dict(lean=5.0 * math.sin(TAU * 3 * t) * _puffs(t), hroll=3.0 * math.sin(TAU * 3 * t + 0.6) * _puffs(t)))), OUT_T, 'aloft', 'sit', path=_sink)

settle(CLIPS)
