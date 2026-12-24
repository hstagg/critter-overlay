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
LOAF = but(STAND, hip=(0, 28, -24), round=16.0, trunk=0.0, head=(0, 33, 34), hpitch=2.0, fl=(12, 0, 24), fr=(-12, 0, 27), bl=(17, 0, -20), br=(-17, 0, -17), fat=1.05, Q=0.25)
NAP = but(LOAF, hip=(0, 26, -20), round=34.0, trunk=-2.0, head=(0, 26, 28), hyaw=40.0, hpitch=-9.0, hroll=5.0, brow=0.16, Q=0.06, ear_l=-20.0, ear_r=-20.0, lid_l=1.0, lid_r=1.0, fat=1.10)
HELD = go(SIT, y=0.0, yaw=16.0, hyaw=6.0, hip=(0, 48, -4), trunk=84.0, round=8.0, nod=(0, 4, 0), fl=(17, 58, 26), fr=(-17, 56, 26), bl=(12, 4, 12), br=(-12, 1, 12), bl_p=-58.0, br_p=-58.0, Q=0.45, ear_l=-10.0, ear_r=-10.0, wide=1.10)
AIR = but(STAND, y=16.0, yaw=70.0, hyaw=26.0, hip=(0, 44, -24), trunk=6.0, head=(0, 54, 32), hpitch=4.0, Q=0.15, ear_l=12.0, ear_r=12.0, wide=1.14, fl=(19, 8, 34), fr=(-19, 5, 38), bl=(18, 8, -44), br=(-18, 5, -40), fl_p=10.0, fr_p=10.0, bl_p=-60.0, br_p=-60.0)
WALL = but(STAND, yaw=90.0, hyaw=38.0, hip=(0, 34, 6), trunk=88.0, round=10.0, head=(0, 82, 14), hpitch=14.0, hood=0.9, Q=0.25, fl=(17, 66, 40), fr=(-17, 60, 40), bl=(14, 24, 40), br=(-14, 18, 40), fl_p=90.0, fr_p=90.0, bl_p=90.0, br_p=90.0,
           ear_l=-10.0, ear_r=-10.0)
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


def walk(t, yaw=90.0, hyaw=34.0, sway=1.0, base=STAND):
    u = (t / CYCLE) % 1.0 if abs(t - CYCLE) > 1e-9 else 0.0
    p = dict(base, yaw=yaw, hyaw=hyaw)
    for f, at in FALL.items():
        v = (u - at) % 1.0
        x, z = HOME[f]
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
    p.update(head=(1.5 * sway * math.sin(a - 0.9), y - 3 + 1.2 * math.cos(2 * a - TAU * 6 / 12 - 0.7), z + 2), hpitch=base['hpitch'] - 5 + 1.6 * math.cos(2 * a - 0.6), hroll=2.2 * sway * math.sin(a - 0.9),
             Q=0.27 + 0.06 * math.cos(2 * a - 1.2), ear_l=-6 + 6 * math.cos(2 * a - 1.4), ear_r=-6 + 6 * math.cos(2 * a - 1.4), nose=0.5 - 0.5 * math.cos(3 * a))
    return p


def going(yaw, v=STRIDE / CYCLE):
    a = math.radians(yaw)
    return lambda t: (v * t * math.sin(a), -v * t * math.cos(a) * SIN9)


for nm, yw, hy, sw in (('walk', 90, 34, 1.0), ('walk-threequarter', 50, 22, 1.2), ('walk-towards', 0, 0, 1.7), ('walk-away', 180, 180, 1.8), ('walk-away-threequarter', 130, 122, 1.2)):
    clip(nm, lambda t, yw=yw, hy=hy, sw=sw: walk(t, float(yw), float(hy), sw), CYCLE, *(('walking', 'walking') if nm == 'walk' else ()), loop=True, path=going(yw))
STEP0 = POSES['walking'] = walk(0.0)
GOT = STRIDE / CYCLE * 0.2
_up = lambda t: (GOT * (min(t, 0.4) / 0.4) ** 2, 0.0)
_off = lambda t: (GOT * (1 - (1 - min(t, 0.4) / 0.4) ** 2), 0.0)
clip('walk-start', act(0.4, [(0, STAND), (0.12, dict(head=(0, 39, 37), hpitch=-4.0)), (0.4, STEP0)], dict(bl=[(0.0, 0.16, 6)], fl=[(0.13, 0.30, 6)], br=[(0.22, 0.40, 6)], fr=[(0.29, 0.40, 0.1)]), path=_up), 0.4, 'stand', 'walking', path=_up)
clip('walk-stop', act(0.4, [(0, STEP0), (0.22, but(STAND, head=(0, 39, 37), hpitch=-5.0)), (0.4, STAND)], dict(fr=[(0.0, 0.08, 0.1)], bl=[(0.06, 0.20, 5)], fl=[(0.15, 0.29, 5)], br=[(0.25, 0.39, 5)]), path=_off), 0.4, 'walking', 'stand', path=_off)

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
    (0.44, go(STAND, yaw=86.0, hip=(0, 38, -26), trunk=-8.0, round=22.0, hpitch=-7.0, Q=0.46)), (0.6, STAND)],
    dict(fr=[(0.08, 0.33, [(0.22, (-16, 14, 42), -20)])], fl=[(0.09, 0.38, [(0.23, (16, 16, 40), -20)])], br=[(0.16, 0.30, 5), (0.40, 0.52, 4)], bl=[(0.24, 0.38, 5), (0.46, 0.58, 4)]), lag=dict(Q=0.05)), 0.6, 'sit', 'stand')
TREAD = dict(fr=[(0.10, 0.24, 5), (0.62, 0.78, 3)], fl=[(0.28, 0.42, 5), (0.66, 0.82, 3)], br=[(0.45, 0.60, 4)], bl=[(0.52, 0.68, 4)])
clip('lie-down', act(1.0, [(0, STAND), (0.25, go(STAND, hpitch=-7.0, Q=0.42)), (0.55, go(STAND, hip=(0, 28, -26), trunk=6.0, round=22.0)), (0.8, but(LOAF, hip=(0, 26, -24), fat=1.09)), (1.0, LOAF)], TREAD), 1.0, 'stand', 'loaf')
clip('loaf-up', act(0.7, [(0, LOAF), (0.18, dict(hpitch=6.0, Q=0.35)), (0.36, go(STAND, hip=(0, 38, -26), trunk=-12.0, round=18.0)), (0.54, go(STAND, hip=(0, 40, -26), hpitch=4.0, Q=0.42)), (0.7, STAND)],
                       dict(br=[(0.10, 0.24, 4)], bl=[(0.16, 0.30, 4)], fr=[(0.28, 0.42, 5)], fl=[(0.36, 0.50, 5)])), 0.7, 'loaf', 'stand')
clip('fall-asleep', act(2.2, [
    (0, LOAF), (0.45, dict(lid_l=0.55, lid_r=0.6, hpitch=-3.0)), (0.75, dict(lid_l=0.85, lid_r=0.9, head=(0, 30, 32), hpitch=-7.0, Q=0.15)), (0.98, dict(lid_l=0.2, lid_r=0.25, head=(0, 34, 34), hpitch=1.0, Q=0.25)), (1.15, {}), (1.5, but(NAP, brow=0.02, lid_l=0.9, lid_r=0.95, hroll=2.0)), (1.7, dict(lid_l=1.0, lid_r=1.0)),
    (1.95, but(NAP, fat=1.13)), (2.2, NAP)], {f: [(1.10 + 0.08 * i, 1.30 + 0.08 * i, 2)] for i, f in enumerate(ALL4)}), 2.2, 'loaf', 'nap')
clip('wake', act(1.5, [
    (0, NAP), (0.40, {}), (0.52, dict(lid_r=0.45, brow=0.08)), (0.62, dict(lid_r=0.9)), (0.78, but(LOAF, head=(0, 30, 33), Q=0.55, ear_l=8.0, ear_r=8.0)), (0.92, but(LOAF, head=(0, 34, 34), Q=0.45)), (1.12, go(STAND, hip=(0, 38, -26), trunk=-14.0, round=18.0)), (1.32, go(STAND, hip=(0, 40, -26), hpitch=4.0, Q=0.5)), (1.5, STAND)],
    dict(br=[(0.86, 1.00, 4)], bl=[(0.92, 1.06, 4)], fr=[(1.08, 1.22, 5)], fl=[(1.16, 1.30, 5)]), over=sniff((0.05, 0.40))), 1.5, 'nap', 'stand')

# --- the ball: brow, nose, back, shut (hedgehog_study.md 3.20). No two of them start together ------------------------------------------
IN = lambda a, b: {**{f: [(a + 0.08, b, 2)] for f in ('fl', 'fr')}, **{f: [(a + 0.17, b, 2)] for f in ('bl', 'br')}}


def rocking(a, amt=1.0):
    """It rolls a little on its own round back and comes to rest."""
    def f(t):
        s = max(0.0, t - a)
        v = 11 * amt * math.exp(-s / 0.26) * math.sin(TAU * s / 0.46) * float(K.ease(s / 0.06))
        return dict(trunk=-v, hip=(0, 0, -0.55 * v))
    return f


_shut = [(0.60, but(BALL, ball=0.93, fat=0.96, yaw=32.0, hyaw=32.0, trunk=76.0)), (0.67, but(BALL, fat=0.93, yaw=38.0, hyaw=38.0, trunk=66.0)), (0.79, but(BALL, fat=1.04, yaw=43.0, hyaw=43.0)), (0.94, BALL)]
clip('ball-in', act(1.4, [(0, SIT), (0.09, go(SIT, hip=(0, 24, -8), brow=0.25, Q=0.60, ear_l=-25.0, ear_r=-25.0, wide=1.12, round=28.0, nod=(0, -2, 0))), (0.21, FROWN), (0.31, but(FROWN, hpitch=-17.0)), (0.41, TUCKED), (0.51, ROUND), *_shut, (1.4, {})],
                      IN(0.24, 0.52), over=rocking(0.80)), 1.4, 'sit', 'ball')
CREEP = go(STAND, hip=(0, 30, -25), round=30.0, brow=0.85, Q=0.75, hpitch=-16.0, nod=(0, -4, 0), ear_l=-24.0, ear_r=-24.0)
clip('ball-in-walk', act(1.3, [(0, STAND), (0.09, go(STAND, brow=0.30, Q=0.58, hip=(0, 38, -24), wide=1.12, ear_l=-20.0, ear_r=-20.0)), (0.21, CREEP), (0.30, but(CREEP, hpitch=-20.0)),
                               (0.41, but(CREEP, yaw=80.0, hyaw=44.0, trunk=20.0, round=84.0, hood=0.8, brow=1.0, ball=0.28, hpitch=-50.0, head=(0, 34, 20), Q=0.9)), (0.51, but(ROUND, yaw=66.0, hyaw=56.0, trunk=44.0)),
                               (0.60, but(BALL, ball=0.93, fat=0.96, yaw=58.0, hyaw=56.0, trunk=56.0)), (0.67, but(BALL, fat=0.93, yaw=52.0, hyaw=52.0, trunk=66.0)), (0.79, but(BALL, fat=1.04, yaw=47.0, hyaw=47.0)), (0.94, BALL), (1.3, {})],
                           IN(0.24, 0.52), over=rocking(0.72)), 1.3, 'stand', 'ball')


def huff(t):
    return dict(fat=0.028 * (0.5 - 0.5 * math.cos(TAU * t / 1.6)) + 0.03 * bump(t, 1.62, 1.95), Q=-0.05 * (0.5 - 0.5 * math.cos(TAU * t / 1.6)) - 0.14 * bump(t, 1.66, 2.1))


clip('ball-rest', rest(BALL, 3.2, huff), 3.2, 'ball', 'ball', loop=True, fps=10)
NOSE = but(PEEK, ball=0.86, brow=0.86, head=(0, 27, 16), hpitch=-8.0)
clip('ball-peek', act(1.6, [(0, BALL), (0.06, but(NOSE, ball=0.94, brow=1.0, head=(0, 27, 6))), (0.26, NOSE), (0.62, {}), (0.80, PEEK), (0.96, dict(look=(-3.0, 0.0))), (1.20, dict(look=(3.0, 0.5))), (1.6, but(PEEK, look=(0.0, 0.0)))],
                       {f: [(0.0, 1.6, 0.1)] for f in ALL4}, over=both(sniff((0.24, 0.66), up=3.0), blink(1.40), lambda t: dict(hpitch=0.0))), 1.6, 'ball', 'peek')


def rattle(a, b=0.5):
    """A shiver, and the quills lie down."""
    return lambda t: dict(lean=3.0 * wave(t, a, a + 0.26, 2.0), hroll=-3.0 * wave(t, a, a + 0.26, 2.0), Q=-0.10 * bump(t, a + 0.24, a + b))


OPEN4 = go(SIT, yaw=30.0, hyaw=22.0, hip=(0, 25, -14), trunk=34.0, round=70.0, brow=0.15, Q=0.68, hpitch=-4.0, fl=(14, 0, 34), fr=(-14, 0, 38), nod=(0, 2, 2), ear_l=-6.0, ear_r=-6.0, fat=1.02)
clip('ball-out', act(1.8, [(0, PEEK), (0.20, but(PEEK, ball=0.62, brow=0.42, head=(0, 34, 26), yaw=40.0, hyaw=36.0, round=150.0, Q=0.9, fl=(13, 6, 36), fr=(-13, 6, 38))),
                           (0.42, but(OPEN4, ball=0.25, round=100.0, trunk=44.0, brow=0.30, head=(0, 40, 30), Q=0.78, yaw=36.0, hyaw=30.0)), (0.62, OPEN4), (0.84, go(SIT, yaw=14.0, hyaw=8.0, trunk=66.0, round=42.0, hip=(0, 25, -9), Q=0.64, hpitch=5.0, fl=(19, 20, 32), fr=(-19, 20, 32))), (1.02, go(SIT, trunk=84.0, Q=0.60, hpitch=5.0)),
                           (1.20, but(SIT, Q=0.60)), (1.46, but(SIT, Q=0.55)), (1.8, SIT)],
                       dict(fl=[(0.0, 0.40, [(0.2, (13, 5, 38), -10)]), (0.64, 1.10, [(0.84, (19, 20, 33), -20)])], fr=[(0.0, 0.34, [(0.18, (-13, 5, 40), -10)]), (0.66, 1.12, [(0.86, (-19, 20, 33), -20)])], bl=[(0.0, 0.46, 0.1), (0.80, 0.94, 3)], br=[(0.0, 0.50, 0.1), (0.86, 1.00, 3)]),
                       over=both(rattle(1.18), blink(1.62))), 1.8, 'peek', 'sit')
