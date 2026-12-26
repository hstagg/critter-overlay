"""The rabbit's clips (kit_out.py draws them): every move of its own and the shared ones, and the ways between.
What the real animal does, and why each is timed as it is: rabbit_study.md."""
import math

import kit as K
from kit_act import act, add, blink, both, bump, hold
from kit_out import Clip, keyed
from rabhog_eyes import falling, settle
from rabbit_model import HW, LOOKS, SIT, mirror, model
from rabbit_poses import (AIR, BACK, BOW, CROUCH, FLOPPED, HELD, HOP_T, LOAF, LOOKOUT, NAP, STAND, WALL, POSES as _P, gone, hop)

SPECIES, USES = 'rabbit', ('rabbit_model',)        # a frame is drawn again if its pose or its model changes
POSES = dict(_P)
TAU, SIN9 = 2 * math.pi, math.sin(math.radians(K.CAM_PITCH))
CLIPS = {}
EARS = dict(ear_l=0.10, ear_r=0.07, ear_bl=0.14, ear_br=0.11, ear_wl=0.08, ear_wr=0.06, tail=0.05)     # what arrives late


CALM = ('sit-down', 'stand-up', 'yawn', 'listen', 'nose_twitch', 'freeze')


QUICK = {'hello': (0.2, 0.8), 'celebrate': (0.2, 1.1), 'sneeze': (0.5, 0.9), 'eep': (0.0, 0.7), 'scratch': (0.3, 1.75), 'groom-ear': (1.7, 2.1), 'tail_swish': (0.1, 0.8), 'shake_off': (0.08, 1.35), 'land-hard': (0.0, 0.8),
         'bound-stop': (0.0, 0.5), 'freeze': (0.4, 0.62), 'nose_twitch': (0.1, 0.9), 'groom': (0.0, 0.0)}      # the part of a calm move that is not


for _n, _s in {'stand-up': (0.0, 0.6), 'sit-down': (0.0, 0.7), 'stretch': ((0.2, 0.7), (1.1, 1.8)), 'wake_up': (0.8, 1.3), 'held-kick': (0.0, 0.8)}.items():
    QUICK[_n] = _s
QUICK['groom'] = ((0.76, 1.74), (2.06, 2.96))
QUICK['freeze'] = ((0.4, 0.62), (1.0, 2.0))
for _n in ('hello', 'celebrate', 'stretch', 'wake_up', 'groom', 'groom-ear', 'tail_swish', 'scratch'):      # a head or a body that swings is seen to stutter at 15
    del QUICK[_n]


def clip(name, pose, T, a=None, b=None, fps=None, **k):
    """The game's clock is 30 a second: whole ticks only. 30 for what travels or is quick, 15 for what is calm, less for rests."""
    CLIPS[name] = Clip(pose, T, a, b, fps=15 if name in QUICK else fps or (15 if name in CALM else 30), fast=[QUICK[name]] if name in QUICK and not isinstance(QUICK[name][0], tuple) else QUICK.get(name, ()), **k)


def but(p, **k):
    return {**p, **k}


def nosing(*spans, rate=3.2, amt=1.0):
    """The nose, going in bursts: [(from, to)]."""
    def f(t):
        v = sum((0.5 - 0.5 * math.cos(TAU * rate * (t - a))) * hold(t, a, b, 0.1) for a, b in spans)
        return dict(nose=v * amt)
    return f


def breathe(T, n, amt=1.0, head=1.6):
    def f(t):
        v = 0.5 - 0.5 * math.cos(TAU * n * t / T)
        w = 0.5 - 0.5 * math.cos(TAU * n * (t / T) - 0.35) - (0.5 - 0.5 * math.cos(0.35))
        return dict(breath=v * amt, chest=(0, 1.0 * v * amt, 0), head=(0, head * w * amt, 0), ear_wl=1.2 * w, ear_wr=1.2 * w)
    return f


def rest(pose, T, *more):
    return lambda t: add(dict(pose), both(*more)(t))


def turned(ear, a, b, by=42.0, back=8.0):
    """One ear swivels to listen, by itself. Never edge-on: with no pink in it, it looks like another animal's ear."""
    return lambda t: {'ear_t' + ear: by * hold(t, a, b, 0.10, 0.22), 'ear_' + ear: -back * hold(t, a, b, 0.10, 0.22)}


# --- resting ---------------------------------------------------------------------------------------------------------------
clip('sit-rest', rest(SIT, 4.0, breathe(4.0, 2), nosing((0.2, 1.2), (1.8, 3.2)), blink(2.6), turned('r', 3.3, 3.9)), 4.0, 'sit', 'sit', loop=True, fps=15)
clip('stand-rest', rest(STAND, 2.0, breathe(2.0, 1, 1.0, 1.2), nosing((0.2, 1.0), (1.3, 1.9)), blink(1.15)), 2.0, 'stand', 'stand', loop=True, fps=15)
clip('loaf-rest', rest(LOAF, 3.0, breathe(3.0, 1, 1.5), nosing((0.5, 0.85), (1.7, 2.05)),
                       lambda t: dict(lid_l=0.42 * hold(t, 0.2, 2.8, 0.4), lid_r=0.42 * hold(t, 0.2, 2.8, 0.4))), 3.0, 'loaf', 'loaf', loop=True, fps=10)
clip('nap', rest(NAP, 3.0, breathe(3.0, 1, 2.6, 2.4), lambda t: dict(ear_wr=-9 * bump(t, 1.9, 2.2), nose=0.8 * bump(t, 1.9, 2.2))), 3.0, 'nap', 'nap', loop=True, fps=10)

# --- hopping: one table, seen from where it is needed. It carries its own uneven way along -----------------------------------------


def going(yaw):
    a = math.radians(yaw)
    return lambda t: (gone(t) * math.sin(a), -gone(t) * math.cos(a) * SIN9)


for nm, yw, hy in (('walk', 90, 34), ('walk-threequarter', 52, 22), ('walk-towards', 0, 0), ('walk-away', 180, 180), ('walk-away-threequarter', 128, 118)):
    clip(nm, lambda t, yw=yw, hy=hy: hop(t, float(yw), float(hy)), HOP_T, *(('stand', 'stand') if nm == 'walk' else ()), loop=True, path=going(yw))

# --- turning round: it looks where it is going, the front half follows, then the back half hops round --------------------------------
SPIN = lambda t: (0.0, 15 * 4 * (u := (t - 0.25) / 0.32) * (1 - u) if 0.25 < t < 0.57 else 0.0)              # one small hop on the spot, and it is round in the air
clip('turn', act(0.8, [
    (0, STAND), (0.10, dict(hyaw=14.0, hpitch=2.0, look=(-4.0, 0.0))), (0.22, dict(yaw=82.0, hyaw=-4.0, hip=(0, 30, -17), chest=(0, 31, 20), head=(0, 95, 31), look=(-3.0, 0.0), fat=1.03)),
    (0.31, dict(yaw=52.0, hyaw=-16.0, hip=(0, 39, -15), chest=(0, 50, 12), hunch=34.0, head=(0, 111, 25), fat=0.98)), (0.41, dict(yaw=0.0, hyaw=-26.0, hip=(0, 38, -14), chest=(0, 51, 10), hunch=46.0, head=(0, 111, 20))),
    (0.51, dict(yaw=-52.0, hyaw=-32.0, hip=(0, 38, -15), chest=(0, 44, 16), head=(0, 106, 28), look=(0.0, 0.0))), (0.62, but(BACK, yaw=-86.0, hip=(0, 30, -16), chest=(0, 31, 22), head=(0, 95, 33), fat=1.04)), (0.80, BACK)],
    {f: [(0.235 + (0.02 if f[0] == 'b' else 0), 0.555 + (0.03 if f[0] == 'b' else 0), [(0.41, (s * 12, 2, 27) if f[0] == 'f' else (s * 29, 0, 14), -14)])] for f, s in (('fl', 1), ('fr', -1), ('bl', 1), ('br', -1))},
    path=SPIN, lag=EARS, over=blink(0.30)), 0.8, 'stand', 'back', path=SPIN)

# --- sitting down, getting up -------------------------------------------------------------------------------------------------------
clip('sit-down', act(0.7, [
    (0, STAND), (0.10, dict(hyaw=22.0, chest=(0, 35, 24), head=(0, 99, 38), hpitch=0.0)),
    (0.26, dict(yaw=56.0, hyaw=10.0, chest=(0, 50, 14), chest_w=-8.0, hip=(0, 34, -18), head=(0, 109, 24), hpitch=8.0, hunch=48.0)),
    (0.46, but(SIT, yaw=14.0, hyaw=0.0, hip=(0, 31, -17), chest=(0, 48, 8), head=(0, 103, 20), fat=1.03, hpitch=3.0)), (0.58, but(SIT, head=(0, 109, 18), chest=(0, 51, 8))), (0.7, SIT)],
    dict(fr=[(0.12, 0.28, 14), (0.38, 0.52, 8)], fl=[(0.18, 0.34, 14), (0.46, 0.60, 8)], bl=[(0.20, 0.36, 10), (0.40, 0.50, 5)], br=[(0.23, 0.39, 10), (0.43, 0.53, 5)]), lag=EARS),
    0.7, 'stand', 'sit')
clip('stand-up', act(0.6, [
    (0, SIT), (0.12, dict(hyaw=14.0, hpitch=2.0, head=(0, 104, 22), look=(3.0, 0.0))),
    (0.30, dict(yaw=52.0, hyaw=30.0, chest=(0, 52, 16), chest_w=14.0, hip_w=-10.0, hip=(0, 34, -18), head=(0, 109, 28), look=(0.0, 0.0))),
    (0.46, but(STAND, yaw=86.0, chest=(0, 34, 24), hip=(0, 34, -16), head=(0, 98, 38), fat=1.03)), (0.6, STAND)],
    dict(fr=[(0.10, 0.28, 14), (0.34, 0.48, 9)], fl=[(0.15, 0.33, 14), (0.39, 0.52, 9)], bl=[(0.24, 0.40, 11), (0.42, 0.50, 4)], br=[(0.22, 0.38, 11), (0.40, 0.48, 4)]), lag=EARS),
    0.6, 'sit', 'stand')

# --- lying down, falling asleep, waking ------------------------------------------------------------------------------------------------
clip('lie-down', act(1.0, [
    (0, SIT), (0.16, dict(hip=(3, 30, -16), head=(1, 104, 20))), (0.30, dict(hip=(-2, 29, -17), yaw=10.0, chest=(0, 46, 11), head=(1, 101, 22), hpitch=2.0)),
    (0.50, dict(yaw=18.0, chest=(1, 38, 14), hip=(0, 28, -18), hunch=40.0, head=(2, 94, 25), fat=1.05)),
    (0.76, but(LOAF, head=(3, 78, 28), chest=(0, 27, 17), fat=1.13)), (1.0, LOAF)],
    dict(fl=[(0.20, 0.38, 6), (0.62, 0.74, 2)], fr=[(0.34, 0.54, 6), (0.68, 0.80, 2)], bl=[(0.44, 0.60, 2), (0.7, 0.8, 1)], br=[(0.48, 0.64, 2), (0.72, 0.82, 1)]), lag=EARS, over=blink(0.66, d=0.3)),
    1.0, 'sit', 'loaf')
clip('loaf-up', act(0.8, [
    (0, LOAF), (0.14, dict(ear_l=-8.0, ear_r=-10.0, ear_wl=8.0, ear_wr=8.0, head=(3, 86, 28), hpitch=7.0)),
    (0.44, dict(yaw=12.0, chest=(0, 44, 13), hip=(0, 31, -16), hunch=46.0, head=(1, 104, 23), fat=1.03)), (0.62, but(SIT, head=(0, 110, 18), chest=(0, 52, 8))), (0.8, SIT)],
    dict(fr=[(0.10, 0.28, 6), (0.44, 0.58, 4)], fl=[(0.20, 0.38, 6), (0.50, 0.64, 4)], bl=[(0.30, 0.46, 3), (0.52, 0.62, 2)], br=[(0.34, 0.50, 3), (0.54, 0.66, 2)]), lag=EARS), 0.8, 'loaf', 'sit')
clip('fall-asleep', act(2.8, [
    (0, LOAF), (0.35, dict(lid_l=0.5, lid_r=0.5)), (0.95, dict(head=(4, 74, 29), hpitch=-2.0, lid_l=0.75, lid_r=0.75)),
    (1.07, dict(head=(4, 84, 27), hpitch=6.0, lid_l=0.15, lid_r=0.2, ear_r=-6.0, ear_wr=8.0)), (1.30, dict(lid_l=0.4, lid_r=0.45, head=(4, 82, 28))),
    (1.75, dict(ear_l=-24.0, ear_wl=75.0, head=(4, 76, 29), lid_l=0.8, lid_r=0.8)), (2.0, dict(ear_l=-22.0, ear_wl=78.0, ear_r=-10.0, ear_wr=14.0)),
    (2.5, but(NAP, head=(5, 61, 31), hpitch=-5.0)), (2.8, NAP)],
    {f: [(1.4 + 0.1 * i, 1.7 + 0.1 * i, 0.5)] for i, f in enumerate(('fl', 'fr', 'bl', 'br'))}), 2.8, 'loaf', 'nap')
clip('wake', act(1.3, [
    (0, NAP), (0.12, dict(ear_l=-10.0, ear_wl=10.0)), (0.30, dict(ear_r=-8.0, ear_wr=10.0, lid_l=0.5, lid_r=0.55, head=(5, 66, 31))), (0.46, dict(lid_l=1.0, lid_r=1.0)),
    (0.66, dict(lid_l=0.25, lid_r=0.25, head=(4, 84, 27), hpitch=7.0, hroll=0.0, hyaw=5.0, chest=(0, 30, 16))), (1.3, LOAF)],
    {f: [(0.5 + 0.08 * i, 0.8 + 0.08 * i, 0.5)] for i, f in enumerate(('fl', 'fr', 'bl', 'br'))}, over=both(blink(0.95), nosing((0.75, 1.25)))), 1.3, 'nap', 'loaf')

# --- the flop: now and then it does not lie down to sleep, it throws itself on its side (rabbit_study.md, "Side flop") ------------------
clip('flop', keyed([
    (0, LOAF), (0.20, but(LOAF, head=(-3, 80, 26), hroll=-7.0, fat=1.04, lid_l=0.5, lid_r=0.5)), (0.40, but(LOAF, head=(9, 87, 25), hroll=15.0, lid_l=0.35, lid_r=0.35)),
    (0.52, but(FLOPPED, roll=34.0, x=-6.0, y=17.0, yaw=10.0, hip=(0, 32, -8), chest=(0, 58, 10), hunch=30.0, head=(-2, 104, 22), hroll=30.0, happy=0.0, lid_l=0.2, lid_r=0.2, bl=(24, -2, 6), br=(-24, -2, 8), bl_p=-10.0, br_p=-10.0, fl=(8, 34, 44), fr=(-12, 30, 44), ear_l=8.0, ear_r=6.0, ear_wl=10.0, ear_wr=10.0)),
    (0.64, but(FLOPPED, y=30.0, fat=1.10, broad=0.88, bl_p=-46.0, br_p=-46.0, bl=(18, -10, 28), br=(-12, -16, 26), ear_wl=20.0, ear_wr=6.0)), (0.75, but(FLOPPED, y=39.0, fat=1.0, broad=1.05, head=(-12, 114, 18), ear_wl=52.0, ear_wr=6.0, bl=(17, -44, 20), br=(-18, -44, 20))),
    (0.88, but(FLOPPED, fat=1.08, broad=0.97)), (1.02, but(FLOPPED, fat=1.09, head=(-6, 115, 18), mouth=0.25)), (1.5, FLOPPED)], EARS), 1.5, 'loaf', 'flopped')


def _dreaming(t):
    """Deep breaths (a rabbit on its side that lies quite still looks dead); its feet run a little, an ear flicks, and flicks again."""
    v, run = 0.5 - 0.5 * math.cos(TAU * 2 * t / 4.0), hold(t, 0.9, 1.6, 0.12) * math.sin(TAU * 2.5 * (t - 0.9))
    flick = bump(t, 2.5, 2.8) + 0.7 * bump(t, 2.9, 3.2)
    return dict(fat=0.02 * v, breath=4.0 * v, head=(-4.5 * v, 2.5 * v, 0), hroll=2.5 * v, bl=(0, 17 * run, 0), br=(0, -15 * run, 0), fr=(0, 8 * run, 0), ear_wl=26 * flick, ear_l=12 * flick,
                nose=0.8 * bump(t, 1.0, 1.5))


clip('flop-rest', rest(FLOPPED, 4.0, _dreaming), 4.0, 'flopped', 'flopped', loop=True, fps=10)
clip('flop-up', keyed([
    (0, FLOPPED), (0.24, but(FLOPPED, lid_l=0.7, lid_r=0.7)), (0.42, but(FLOPPED, roll=66.0, y=33.0, happy=0.0, lid_l=0.1, lid_r=0.2, head=(-12, 111, 22), hroll=34.0, ear_l=0.0, ear_r=-4.0, ear_wl=10.0, ear_wr=10.0, fl=(27, 62, 42), bl=(16, -26, 22), br=(-16, -22, 22), bl_p=-50.0, br_p=-50.0)),
    (0.64, but(FLOPPED, roll=30.0, x=-8.0, y=16.0, yaw=10.0, hip=(0, 32, -8), chest=(0, 52, 12), hunch=30.0, head=(-2, 98, 24), hroll=12.0, happy=0.0, lid_l=0.0, lid_r=0.0, bl=(24, 0, 4), br=(-24, 0, 6), bl_p=-8.0, br_p=-8.0, fl=(18, 0, 42), fr=(-12, 8, 40), ear_wl=8.0, ear_wr=8.0)),
    (0.84, but(LOAF, head=(3, 92, 25), chest=(0, 36, 14), fat=1.05, ear_l=-6.0, ear_r=-8.0, ear_wl=8.0, ear_wr=8.0)), (0.96, but(LOAF, fat=1.14, head=(3, 82, 26))), (1.3, LOAF)], EARS), 1.3, 'flopped', 'loaf')

# --- at rest, busy ------------------------------------------------------------------------------------------------------------------------
clip('stretch', act(2.2, [
    (0, STAND), (0.2, dict(hip=(0, 38, -20), chest=(0, 33, 22), head=(0, 98, 36), ear_l=-20.0, ear_r=-23.0)),
    (0.60, but(BOW, lid_l=0.5, lid_r=0.5, mouth=0.1)), (0.85, dict(mouth=0.95, lid_l=1.0, lid_r=1.0, hpitch=20.0, head=(0, 68, 46), hip=(0, 57, -18), tail=70.0, ear_l=-42.0, ear_r=-46.0)),
    (1.08, dict(mouth=0.8)), (1.24, dict(mouth=0.0, hpitch=8.0)),
    (1.50, but(STAND, hip=(0, 46, -4), chest=(0, 48, 40), hunch=-6.0, head=(0, 114, 54), hpitch=14.0, lid_l=1.0, lid_r=1.0, fl=(10, 0, 54), fr=(-10, 0, 64), ear_l=-24.0, ear_r=-28.0, tail=50.0)),
    (1.74, dict(head=(0, 116, 55), hpitch=16.0)), (2.2, STAND)],
    dict(fr=[(0.14, 0.32, 6), (0.40, 0.56, 5), (1.90, 2.06, 5)], fl=[(0.28, 0.46, 6), (1.96, 2.12, 5)],
         br=[(1.30, 2.02, [(1.40, (-23, 8, -34), -70), (1.54, (-22, 13, -84), -146), (1.76, (-22, 16, -88), -152), (1.90, (-23, 8, -34), -50)])]), lag=dict(EARS)), 2.2, 'stand', 'stand')
clip('yawn', act(1.5, [
    (0, SIT), (0.20, dict(head=(0, 103, 18), hpitch=0.0, lid_l=0.4, lid_r=0.4)), (0.50, dict(head=(0, 112, 14), hpitch=20.0, mouth=1.0, lid_l=1.0, lid_r=1.0, chest=(0, 53, 9), ear_l=-34.0,
                                                                                             ear_r=-38.0, ear_wl=20.0, ear_wr=23.0, puff=2.0)),
    (0.86, dict(hpitch=22.0, hroll=3.0)), (1.02, dict(head=(0, 105, 19), hpitch=1.0, hroll=0.0, mouth=0.0, chest=(0, 50, 9), ear_l=2.0, ear_r=0.0, ear_wl=8.0, ear_wr=8.0, puff=0.0)),
    (1.5, SIT)], lag=EARS, over=both(blink(1.28), nosing((1.0, 1.35)))), 1.5, 'sit', 'sit')
clip('sit_and_look', act(2.8, [
    (0, SIT), (0.10, dict(look=(-4.0, 0.0), ear_tr=40.0)), (0.32, dict(hyaw=-34.0, head=(-3, 107, 18), look=(-2.0, 0.0), chest_w=-7.0, ear_tr=0.0)), (0.98, {}), (1.08, dict(look=(4.0, 0.0), ear_tl=40.0)),
    (1.36, dict(hyaw=34.0, hpitch=8.0, head=(3, 108, 18), look=(2.0, 0.0), chest_w=7.0, ear_tl=0.0)), (1.7, dict(hroll=6.0)), (2.2, {}), (2.3, dict(look=(0.0, 0.0))), (2.55, but(SIT, head=(0, 106, 19))),
    (2.8, SIT)], lag=EARS, over=both(blink(1.22, 2.42), nosing((0.45, 0.95), (1.5, 2.1)))), 2.8, 'sit', 'sit')

WASH = but(SIT, chest=(0, 61, 13), hip=(0, 32, -14), hunch=34.0, head=(0, 107, 3), hpitch=-8.0, fl=(8, 76, 64), fr=(-8, 76, 64), fl_p=50.0, fr_p=50.0, elbow=1.0, ear_l=-14.0, ear_r=-17.0, ear_wl=12.0, ear_wr=12.0)


def scrub(side, at, n, T=0.30, top=26.0, out=13.0):
    """Strokes down the face: [(time, place, pitch)] for a paw of that side, n of them."""
    rows = []
    for i in range(n):
        rows += [(at + T * i, (side * (27 + out), 72 + top, 50), 40), (at + T * i + 0.6 * T, (side * 12, 76, 68), 62)]
    return rows


def washing(t):
    v = sum(bump(t, a, a + 0.16) for a in (0.34, 0.54, 1.72, 1.90))
    d = sum(bump(t, 0.80 + 0.30 * i, 1.10 + 0.30 * i) for i in range(3))
    return dict(tongue=0.9 * v, hpitch=-9 * d + 4 * v, head=(0, -3 * d, 2 * d), ear_l=-10 * d, ear_r=-10 * d, chest=(0, -1.5 * d, 0), lid_l=0.0, lid_r=0.0)


clip('groom', act(3.4, [
    (0, SIT), (0.12, dict(look=(0.0, -3.0), hpitch=1.0)), (0.30, but(WASH, look=(0.0, -2.0))), (0.72, {}), (0.80, dict(lid_l=1.0, lid_r=1.0)), (1.64, {}), (1.72, dict(lid_l=0.0, lid_r=0.0)), (2.02, {}),
    (2.14, dict(hroll=12.0, lid_l=1.0, lid_r=1.0, head=(3, 106, 3), ear_wl=44.0, ear_l=-6.0, lean=3.0)), (2.40, {}), (2.58, dict(hroll=-12.0, head=(-3, 106, 3), ear_wl=12.0, ear_wr=44.0, ear_r=-8.0, lean=-3.0)), (2.88, {}),
    (3.14, but(SIT, head=(0, 104, 20), hip=(0, 31, -15))), (3.4, SIT)],
    dict(fl=[(0.08, 3.10, [(0.30, (7, 76, 64), 55), (0.72, (7, 76, 64), 55)] + scrub(1, 0.84, 3) + [(1.74, (7, 76, 64), 55), (2.02, (7, 76, 64), 55)] + scrub(1, 2.12, 1) + [(2.42, (40, 98, 50), 40), (2.50, (12, 76, 68), 60),
                                                                                                                                                                   (2.84, (10, 66, 52), 20)])],
         fr=[(0.08, 3.14, [(0.30, (-7, 78, 64), 55), (0.72, (-7, 78, 64), 55)] + scrub(-1, 0.84, 3) + [(1.74, (-7, 78, 64), 55), (2.10, (-9, 70, 56), 30), (2.46, (-9, 72, 58), 40), (2.56, (-40, 98, 50), 40),
                                                                                                        (2.72, (-12, 76, 68), 62), (2.82, (-40, 98, 50), 40), (2.94, (-12, 76, 68), 50)])]),
    lag=dict(ear_wl=0.08, ear_wr=0.08), over=washing), 3.4, 'sit', 'sit')

COMB = but(WASH, chest=(8, 61, 14), chest_w=18.0, head=(4, 104, 6), hroll=17.0, hpitch=-3.0, hyaw=-6.0, ear_dl=1.0, ear_l=10.0, ear_wl=60.0, ear_r=-6.0, ear_wr=2.0, lean=4.0, lid_l=0.0, lid_r=0.0)
_long = lambda s, z: [q for i in range(3) for q in ((0.62 + 0.46 * i, (s, 100, z), 62), (0.62 + 0.46 * i + 0.32, (s - 7, 66, z + 2), 50))]       # down the length of the ear, slowly, and quickly back up: three times
clip('groom-ear', act(2.6, [
    (0, SIT), (0.12, dict(look=(3.0, 2.0), hroll=5.0)), (0.30, but(WASH, hroll=9.0, ear_wl=52.0, ear_l=4.0, look=(3.0, 1.0))), (0.52, but(COMB, look=(3.0, -1.0))), (0.72, {}), (0.94, dict(hroll=20.0, tongue=0.6, lid_l=1.0, lid_r=1.0)), (1.08, dict(hroll=16.0, tongue=0.0)),
    (1.40, dict(hroll=20.0, tongue=0.6)), (1.54, dict(hroll=16.0, tongue=0.0)), (1.84, dict(hroll=20.0, tongue=0.0)), (1.92, dict(hroll=17.0, lid_l=0.0, lid_r=0.0)), (2.03, dict(hroll=9.0, ear_dl=0.42, ear_wl=30.0, ear_l=6.0)), (2.14, but(WASH, ear_dl=0.0, ear_wl=-12.0, ear_l=4.0, ear_bl=14.0, wide=1.08, head=(0, 109, 9), hpitch=4.0)),
    (2.24, dict(ear_wl=16.0, ear_l=-10.0, ear_bl=-12.0)), (2.34, dict(ear_wl=2.0, ear_l=-6.0, ear_bl=-4.0)), (2.46, but(SIT, head=(0, 105, 20))), (2.6, SIT)],
    dict(fl=[(0.10, 2.42, [(0.22, (58, 42, 46), 30), (0.36, (80, 88, 38), 62), (0.52, (74, 92, 34), 62)] + _long(74, 34) + [(2.02, (66, 98, 34), 58), (2.10, (60, 92, 38), 50), (2.24, (18, 66, 50), 20)])],
         fr=[(0.14, 2.46, [(0.30, (20, 56, 58), 40), (0.41, (45, 74, 62), 60), (0.52, (47, 92, 56), 62)] + _long(47, 56) + [(2.00, (40, 80, 58), 46), (2.20, (0, 64, 52), 20)])]), lag=dict(ear_bl=0.05)),
    2.6, 'sit', 'sit', fps=30)

ITCH = but(SIT, yaw=48.0, hyaw=30.0, lean=-8.0, hip=(4, 32, -14), chest=(6, 48, 12), head=(2, 97, 20), hroll=-20.0, hpitch=0.0, br=(-62, 82, 18), br_p=62.0, br_w=-6.0, knee=1.0, lid_l=1.0, lid_r=1.0,
           ear_r=-30.0, ear_wr=30.0, ear_l=-14.0, ear_wl=10.0, tail=10.0)


def scratching(t):
    k = hold(t, 0.34, 1.06, 0.08) + hold(t, 1.26, 1.72, 0.08)              # a burst, a beat, and a shorter one
    w = math.cos(TAU * 5.0 * (t - 0.34))
    return dict(br=(1.0 * w * k, 11 * w * k, 2 * w * k), br_p=8 * w * k, hroll=3.0 * w * k, ear_r=-14 * w * k, ear_wr=10 * w * k, ear_br=18 * w * k, hip=(0, 0.8 * w * k, 0))


clip('scratch', act(2.2, [(0, SIT), (0.12, dict(hroll=-6.0, look=(-3.0, 0.0), lean=-3.0)), (0.34, ITCH), (1.72, ITCH), (1.94, but(SIT, yaw=14.0, hyaw=6.0, hroll=2.0, head=(0, 103, 20), lid_l=0.6, lid_r=0.6)), (2.2, SIT)],
                          dict(br=[(0.10, 2.02, [(0.22, (-40, 34, 10), 10), (0.34, ITCH['br'], 62), (1.72, ITCH['br'], 62), (1.86, (-38, 30, 10), 10)])], fr=[(0.12, 0.28, 8), (1.80, 1.96, 8)], fl=[(0.16, 0.32, 8), (1.84, 2.02, 8)], bl=[(0.14, 0.30, 5), (1.82, 1.98, 5)]),
                          over=scratching, lag=dict(ear_l=0.08)), 2.2, 'sit', 'sit')

FLICK = keyed([(i * 0.05, dict(l=v, w=w)) for i, (v, w) in enumerate([(0, 0), (-24, 15), (0, 2), (22, -8), (4, -4), (-14, 6), (-4, 2), (4, -2), (0, 0)])])


def flick(ear, at, amt=1.0):
    def f(t):
        if not at < t < at + 0.4:
            return {}
        v, u = FLICK(t - at), FLICK(max(0.0, t - at - 0.04))
        return {'ear_' + ear: v['l'] * amt * 1.3, 'ear_w' + ear: v['w'] * amt * 1.5, 'ear_b' + ear: (u['l'] - v['l']) * 0.8 * amt}
    return f


clip('ear_flick', act(0.9, [(0, SIT), (0.12, dict(look=(3.0, 3.0))), (0.5, dict(look=(3.0, 3.0))), (0.9, SIT)], over=both(flick('l', 0.15), turned('r', 0.18, 0.50, 55, 0), lambda t: dict(lid_l=0.6 * bump(t, 0.15, 0.4),
                      hroll=-2.5 * bump(t, 0.12, 0.6)))), 0.9, 'sit', 'sit', fps=30)


def bobs(t, at=0.12, k=16):
    v = sum(a * bump(t, at + 0.2 * i, at + 0.2 * i + 0.2) for i, a in enumerate((1.0, 0.85, 0.6)))
    w = math.sin(TAU * (t - at) / 0.4) * hold(t, at, at + 0.62, 0.05)
    return dict(tail=48 * v, tail_w=k * w, hip=(0, 3.5 * v, 0))


def wagging(t):
    """Five wags, the rump going with them."""
    k = hold(t, 0.18, 1.12, 0.10)
    s = math.sin(TAU * 5.0 * (t - 0.18)) * k
    return dict(tail_w=62 * s, hip_w=15 * s, hip=(8 * s, 0, 0), tail=30 * math.sin(TAU * 5.0 * (t - 0.18) + 1.2) * k)          # up and down as well: from the side a wag goes in and out of the picture


clip('tail_swish', act(1.4, [(0, STAND), (0.2, dict(chest=(0, 29, 25), hip=(0, 45, -15), head=(0, 94, 39), hpitch=1.0, happy=0.0)), (1.10, dict(hyaw=36.0)), (1.4, STAND)], over=both(wagging, blink(1.22)), lag=EARS), 1.4, 'stand', 'stand')
clip('sneeze', act(1.3, [
    (0, SIT), (0.16, dict(hpitch=11.0, head=(0, 110, 17), lid_l=0.55, lid_r=0.2, ear_l=2.0, ear_r=0.0)), (0.24, {}), (0.40, dict(hpitch=22.0, head=(0, 115, 12), lid_l=1.0, lid_r=0.8, mouth=0.35, chest=(0, 54, 7), breath=1.0, ear_l=5.0, ear_r=4.0)),
    (0.54, dict(hpitch=23.0, lid_r=1.0, tight=1.0)), (0.64, dict(hpitch=-20.0, head=(0, 90, 32), chest=(0, 45, 14), hip=(0, 39, -14), mouth=0.3, breath=0.0, ear_l=30.0, ear_r=26.0, ear_bl=20.0, ear_br=20.0)),
    (0.74, dict(hpitch=-15.0, head=(0, 94, 29), mouth=0.0, hip=(0, 33, -15))), (0.94, dict(tight=0.0, hpitch=8.0, head=(0, 109, 18), chest=(0, 51, 9), lid_l=0.0, lid_r=0.9, wide=1.06, ear_l=-22.0, ear_r=-24.0, ear_bl=-14.0, ear_br=-14.0)),
    (1.04, dict(lid_r=0.0)), (1.3, SIT)], dict(bl=[(0.58, 0.70, 6)], br=[(0.58, 0.70, 6)]), lag=dict(ear_l=0.05, ear_r=0.06, ear_bl=0.09, ear_br=0.09)), 1.3, 'sit', 'sit')


def shaking(a, b, k=1.0, rate=4.6):
    def f(t):
        if not a < t < b:
            return {}
        u = (t - a) / (b - a)
        e = float(K.ease(u / 0.15)) * (1 - u) ** 0.7 * k
        w = lambda d: math.sin(TAU * rate * (t - a) - d) * e
        return dict(hroll=24 * w(0), hyaw=9 * w(0.2), ear_wl=34 * w(1.0), ear_wr=-34 * w(1.0), ear_bl=-18 * abs(w(1.5)), ear_br=-18 * abs(w(1.5)), lean=5 * w(0.9), chest=(2.5 * w(0.9), 0, 0), hip=(-1.5 * w(1.7), 0, 0),
                    tail_w=26 * w(2.4))
    return f


clip('shake_off', act(1.5, [(0, SIT), (0.12, dict(head=(0, 102, 21), hpitch=-2.0, lid_l=1.0, lid_r=1.0)), (0.86, {}), (1.0, dict(head=(0, 110, 18), hpitch=8.0, lid_l=0.0, lid_r=0.0, ear_wr=74.0, ear_r=10.0)),
                            (1.14, dict(ear_wr=70.0, look=(-3.0, 4.0))), (1.30, dict(ear_wr=-4.0, ear_r=-12.0, look=(0.0, 0.0))), (1.5, SIT)], over=shaking(0.10, 0.90)), 1.5, 'sit', 'sit', fps=30)
clip('listen', act(1.7, [
    (0, SIT), (0.10, dict(ear_l=4.0, ear_tl=30.0, ear_bl=0.0)), (0.30, {}), (0.40, dict(ear_r=4.0, ear_tr=-34.0, ear_br=0.0)), (0.55, dict(hroll=10.0, hyaw=16.0, head=(2, 112, 18), chest=(0, 53, 9), look=(3.0, 2.0), wide=1.07,
                                                                                                            fr=(-12, 9, 31), fr_p=-24.0)),
    (0.72, dict(ear_tl=22.0)), (1.20, {}), (1.36, dict(ear_tr=0.0, ear_r=-9.0, ear_br=-6.0, fr=(-12, 0, 29), fr_p=0.0)), (1.7, SIT)], dict(fr=[(0.40, 1.38, [(0.58, (-12, 9, 32), -24), (1.18, (-12, 9, 32), -24)])]),
    over=both(nosing((1.34, 1.66)), blink(1.44))), 1.7, 'sit', 'sit')
clip('nose_twitch', act(1.1, [(0, SIT), (0.14, dict(head=(0, 109, 25), hpitch=12.0, ear_l=3.0, ear_r=1.0, look=(0.0, 2.0))), (0.84, {}), (1.1, SIT)],
                        over=lambda t: (lambda v: dict(nose=2.0 * v, puff=3.4 * v, hpitch=5.0 * v, head=(0, 3.4 * v, 0), ear_l=9 * v, ear_r=9 * v, lid_l=0.25 * v, lid_r=0.25 * v))(sum(bump(t, a, a + 0.18) for a in (0.16, 0.36, 0.62)))), 1.1, 'sit', 'sit')


def scanning(t):
    s = math.sin(TAU * t / 1.6)
    return dict(lean=1.0 * s, fl=(0.8 * s, 0.6 * s, 0), fr=(0.8 * s, -0.6 * s, 0))


UP = LOOKOUT
clip('stand_lookout', act(3.4, [
    (0, SIT), (0.12, dict(hip=(0, 29, -13), chest=(0, 43, 12), head=(0, 98, 22), hpitch=0.0, ear_l=-26.0, ear_r=-29.0)),
    (0.28, dict(hip=(0, 34, -5), chest=(0, 68, 5), hunch=20.0, head=(0, 128, 12), hpitch=8.0)), (0.42, but(UP, chest=(0, 83, 4), head=(0, 147, 7), ear_l=-14.0, ear_r=-16.0)), (0.56, UP), (0.80, {}),
    (0.88, dict(ear_tr=40.0, look=(-4.0, 0.0))), (1.06, dict(hyaw=-34.0, chest_w=-8.0, look=(-2.0, 0.0), head=(-3, 140, 8), ear_tr=0.0)), (1.62, {}), (1.72, dict(ear_tl=40.0, look=(4.0, 0.0))),
    (1.96, dict(hyaw=34.0, chest_w=8.0, look=(2.0, 0.0), head=(3, 141, 8), ear_tl=0.0)), (2.62, {}), (2.80, but(UP, look=(0.0, 0.0), ear_tl=0.0)), (2.94, dict(hip=(0, 30, -13), chest=(0, 70, 2), head=(0, 131, 8), hunch=24.0)),
    (3.14, but(SIT, chest=(0, 47, 11), head=(0, 101, 22), ear_l=8.0, ear_r=6.0)), (3.4, SIT)],
    dict(fl=[(0.16, 3.14, [(0.30, (10, 34, 34), -40), (0.44, UP['fl'], -14), (2.86, UP['fl'], -14), (3.02, (12, 26, 36), -20)])], fr=[(0.13, 3.10, [(0.28, (-10, 36, 34), -40), (0.42, UP['fr'], -14), (2.84, UP['fr'], -14),
                                                                                                                                                       (2.98, (-12, 26, 36), -20)])]),
    lag=dict(ear_l=0.07, ear_r=0.05), over=both(lambda t: {k: tuple(q * hold(t, 0.6, 2.8, 0.3) for q in v) if isinstance(v, tuple) else v * hold(t, 0.6, 2.8, 0.3) for k, v in scanning(t).items()}, nosing((0.6, 0.9), (1.15, 1.6), (2.05, 2.6)),
                                                blink(1.82))), 3.4, 'sit', 'sit')
UPS = lambda t: (0.0, 13 * 4 * (u := (t - 0.86) / 0.20) * (1 - u) if 0.86 < t < 1.06 else 0.0)
clip('wake_up', act(1.9, [(0, SIT), (0.30, dict(lid_l=0.7, lid_r=0.75, head=(0, 100, 21), hpitch=-4.0, ear_r=-20.0, ear_wr=30.0)), (0.40, dict(lid_l=0.5, lid_r=0.55, head=(0, 102, 21))), (0.80, dict(lid_l=1.0, lid_r=1.0, head=(2, 88, 26), hpitch=-14.0, hroll=6.0, chest=(0, 46, 11), ear_r=-14.0, ear_wr=64.0, ear_l=-26.0)),
                          (0.86, dict(hip=(0, 29, -15))), (0.94, but(SIT, lid_l=0.0, lid_r=0.0, wide=1.14, worry=0.8, chest=(0, 58, 7), head=(0, 119, 16), hpitch=9.0, ear_l=8.0, ear_r=8.0, ear_wl=0.0, ear_wr=0.0)), (1.08, dict(hip=(0, 30, -15), chest=(0, 45, 11), head=(0, 103, 20), ear_l=-14.0, ear_r=-16.0)),
                          (1.18, but(SIT, wide=1.10, worry=0.5, hyaw=-22.0, look=(-3.0, 0.0))), (1.34, {}), (1.48, dict(hyaw=20.0, look=(3.0, 0.0), worry=0.0, wide=1.03)), (1.62, {}), (1.9, SIT)],
                         {f: [(0.88, 1.05 + 0.01 * (f[0] == 'b'), 0.5)] for f in ('fl', 'fr', 'bl', 'br')}, over=both(blink(1.66), nosing((1.3, 1.85))), lag=dict(ear_bl=0.05, ear_br=0.05), path=UPS), 1.9, 'sit', 'sit', path=UPS)


def look_at(yaw, pitch):
    k = yaw / 36
    return but(SIT, hyaw=float(yaw), hpitch=5.0 + pitch, look=(3.0 * k, pitch / 7), head=(3 * k, 107 + pitch / 7, 19 - abs(pitch) / 8), chest_w=6 * k, hroll=-2 * k, ear_l=-7.0 + 5 * (k > 0) - pitch / 4, ear_r=-9.0 + 5 * (k < 0) - pitch / 4)


LOOKS_AT = [(y, p) for p in (18, 0, -18) for y in (-36, -24, -12, 0, 12, 24, 36)]
clip('look_at_cursor', lambda t: look_at(*LOOKS_AT[min(20, round(t * 10))]), 2.0, fps=10, note='a grid, 7 across and 3 up, not a move')

# --- startled, glad, dancing ------------------------------------------------------------------------------------------------------------------
ALL4 = ('fl', 'fr', 'bl', 'br')


def leap(a, b, h):
    """The height of a jump off the ground between two times."""
    return lambda t: (0.0, h * 4 * (u := (t - a) / (b - a)) * (1 - u) if a < t < b else 0.0)


def tucked(base, a, b, legs, late=0.03):
    """Feet off at a, down at b (forepaws first), by way of a place under the body: {foot: (place, pitch)}."""
    return {f: [(a, b + (0.025 if f[0] == 'f' else late + 0.02), [((a + b) / 2, legs[f[0]][0] if f[1] == 'l' else (-legs[f[0]][0][0], *legs[f[0]][0][1:]), legs[f[0]][1])])] for f in ALL4}


HOP1, HOP2 = leap(0.10, 0.52, 74), leap(0.30, 0.62, 44)
clip('eep', act(0.95, [
    (0, SIT), (0.08, dict(hip=(0, 28, -14), chest=(0, 42, 11), head=(0, 95, 21), wide=1.18, fat=1.05, worry=1.0)), (0.20, dict(hip=(0, 35, -14), chest=(0, 58, 6), head=(0, 119, 16), fat=0.97, ear_l=-40.0, ear_r=-44.0, mouth=0.25)),
    (0.34, dict(ear_l=6.0, ear_r=4.0, ear_wl=16.0, ear_wr=18.0, head=(0, 114, 18))), (0.52, dict(hip=(0, 36, -15), chest=(0, 50, 9), head=(0, 108, 20), mouth=0.0)),
    (0.64, but(SIT, hip=(0, 28, -15), chest=(0, 41, 12), head=(0, 94, 23), wide=1.1, worry=1.0, fat=1.05, ear_l=20.0, ear_r=16.0)), (0.80, but(SIT, head=(0, 110, 18), wide=1.06, worry=0.6)), (0.95, SIT)],
    tucked(SIT, 0.10, 0.52, dict(f=((11, 30, 30), -30), b=((26, 6, 16), -40))), path=HOP1, lag=dict(ear_bl=0.05, ear_br=0.05)), 0.95, 'sit', 'sit', path=HOP1)
clip('hello', act(1.5, [
    (0, SIT), (0.12, dict(wide=1.12, head=(0, 112, 18), ear_l=3.0, ear_r=1.0)), (0.27, dict(hip=(0, 29, -14), chest=(0, 42, 11), head=(0, 96, 21), fat=1.05, ear_l=-26.0, ear_r=-29.0)),
    (0.38, dict(hip=(0, 35, -14), chest=(0, 57, 7), head=(0, 118, 17), fat=0.97, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.45, wide=1.0)), (0.50, dict(ear_l=10.0, ear_r=8.0, ear_wl=16.0, ear_wr=16.0)),
    (0.62, dict(chest=(0, 51, 9), head=(0, 109, 19))), (0.74, dict(hip=(0, 28, -15), chest=(0, 42, 11), head=(0, 95, 22), fat=1.05, ear_l=22.0, ear_r=18.0)),
    (0.90, but(SIT, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.40, hroll=9.0, head=(3, 110, 18), lean=3.0)), (1.30, {}), (1.40, dict(hroll=3.0, mouth=0.0)), (1.499, but(SIT, happy=1.0, lid_l=0.0, lid_r=0.0)), (1.5, SIT)],
    dict((q := tucked(SIT, 0.30, 0.62, dict(f=((10, 26, 32), -30), b=((28, 5, 16), -30)))), fr=q['fr'] + [(0.72, 1.46, [(0.88, (-50, 92, 40), 62)] + [(0.98 + 0.10 * i, (-50 - 14 * (i % 2 == 0), 94 - 4 * (i % 2 == 0), 40), 62) for i in range(4)])]), path=HOP2, over=lambda t: bobs(t, 0.86), lag=dict(ear_bl=0.05, ear_br=0.05)), 1.5, 'sit', 'sit', path=HOP2)

BIG = leap(0.30, 0.88, 118)
clip('celebrate', act(1.75, [
    (0, but(SIT, yaw=0.0)), (0.10, dict(wide=1.12, head=(0, 111, 18), look=(0.0, 4.0))), (0.22, dict(yaw=24.0, hyaw=10.0, hip=(0, 27, -14), chest=(0, 37, 13), hunch=70.0, head=(0, 90, 22), hpitch=14.0, fat=1.06, ear_l=-34.0, ear_r=-38.0)),
    (0.32, dict(yaw=40.0, hip=(0, 38, -14), chest=(0, 66, 8), hunch=14.0, head=(0, 126, 18), hpitch=20.0, fat=0.96, ear_l=-34.0, ear_r=-38.0, ear_wl=30.0, ear_wr=30.0, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.4)),
    (0.46, dict(yaw=62.0, hip_w=22.0, chest_w=-20.0, lean=-14.0, hip=(-4, 44, -18), chest=(4, 58, 14), hyaw=4.0, hroll=16.0, hpitch=10.0, head=(6, 118, 22), tail=14.0)),
    (0.56, dict(yaw=68.0, hip_w=32.0, chest_w=-32.0, lean=-20.0, hroll=22.0, mouth=0.9, ear_l=8.0, ear_r=4.0, ear_wl=26.0, ear_wr=30.0, head=(8, 118, 22))),
    (0.74, dict(yaw=46.0, hip_w=16.0, chest_w=-14.0, lean=-10.0, hroll=10.0, mouth=0.5, hip=(0, 46, -17), chest=(0, 46, 16), head=(2, 108, 26), ear_l=6.0, ear_r=4.0, ear_wl=12.0, ear_wr=14.0)),
    (0.89, dict(yaw=24.0, hip_w=0.0, chest_w=0.0, lean=0.0, hroll=0.0, hyaw=8.0, hpitch=-4.0, hip=(0, 46, -18), chest=(0, 38, 16), hunch=52.0, head=(0, 98, 26), mouth=0.2)),
    (1.02, dict(yaw=16.0, hip=(0, 27, -15), chest=(0, 38, 13), head=(0, 90, 24), fat=1.07, tail=34.0, ear_l=26.0, ear_r=22.0)),
    (1.16, but(SIT, chest=(0, 57, 7), head=(5, 115, 17), hyaw=26.0, hroll=16.0, lid_l=1.0, lid_r=1.0, mouth=0.4, ear_l=-20.0, ear_r=-22.0, happy=1.0)), (1.34, dict(chest=(0, 49, 9), head=(-3, 107, 19), hyaw=-14.0, hroll=-10.0, mouth=0.0)),
    (1.749, but(SIT, happy=1.0)), (1.75, SIT)],
    dict(fl=[(0.24, 0.91, [(0.34, (10, 50, 34), -30), (0.58, (13, 46, 40), -20), (0.76, (11, 14, 44), 6)]), (1.08, 1.32, 9)], fr=[(0.26, 0.90, [(0.36, (-10, 52, 34), -30), (0.58, (-13, 52, 38), -20), (0.80, (-11, 12, 42), 6)]), (1.06, 1.30, 11)],
         bl=[(0.285, 0.94, [(0.46, (30, 6, -44), -90), (0.58, (32, 4, -70), -104), (0.74, (30, 8, -26), -50)])], br=[(0.285, 0.96, [(0.46, (-20, -1, -26), -70), (0.58, (-20, -3, -32), -78), (0.76, (-26, 8, -18), -42)])]),
    path=BIG, over=both(lambda t: bobs(t, 1.10), breathe(1.75, 0, 0.0)), lag=dict(ear_bl=0.06, ear_br=0.06)), 1.75, 'sit', 'sit', path=BIG, fps=30)

HALF = but(SIT, hip=(0, 34, -8), chest=(0, 62, 6), hunch=24.0, head=(0, 121, 13), hpitch=6.0, fl=(27, 62, 34), fr=(-27, 62, 34), fl_p=30.0, fr_p=30.0)


def bopping(t):
    a = TAU * t
    s, c2 = math.sin(a), math.cos(2 * a)
    up = lambda d: max(0.0, math.sin(a - d))
    return dict(hip=(8 * s, -1.5 * c2, 0), chest=(-3 * s, -3 * c2 + 1, 0), head=(-1 * s, -4 * c2 + 1, 0), hroll=-10 * math.sin(a - 0.3), lean=-3 * s, bl=(0, 8 * up(math.pi), 0), br=(0, 8 * up(0), 0), bl_p=14 * up(math.pi), br_p=14 * up(0),
                fl=(0, 11 * s, 0), fr=(0, -11 * s, 0), ear_l=18 * up(0.6), ear_r=18 * up(0.6 + math.pi), ear_bl=20 * up(1.0), ear_br=20 * up(1.0 + math.pi), tail=20 * (0.5 - 0.5 * c2), tail_w=14 * s)


D0 = add(dict(HALF, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.35), bopping(0.0))
POSES['dancing'] = D0
clip('dance-in', act(0.5, [(0, SIT), (0.12, dict(hip=(0, 30, -13), chest=(0, 44, 11), head=(0, 98, 21), fat=1.03)), (0.34, but(D0, lid_l=0.6, lid_r=0.6, happy=0.0, head=(0, 124, 12))), (0.499, but(D0, happy=0.0)), (0.5, D0)],
                     dict(fl=[(0.10, 0.5, [(0.32, (24, 54, 36), 20)])], fr=[(0.13, 0.5, [(0.34, (-24, 54, 36), 20)])]), lag=dict(ear_l=0.06, ear_r=0.06)), 0.5, 'sit', 'dancing')
clip('dance', lambda t: add(dict(HALF, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.35), bopping(t)), 1.0, 'dancing', 'dancing', loop=True)
clip('dance-out', act(0.5, [(0, D0), (0.12, dict(head=(0, 124, 12))), (0.36, but(SIT, chest=(0, 47, 10), head=(0, 102, 21), happy=1.0, lid_l=0.4, lid_r=0.4)), (0.499, but(SIT, happy=1.0)), (0.5, SIT)],
                      dict(fl=[(0.06, 0.34, [(0.2, (16, 34, 36), 0)])], fr=[(0.10, 0.38, [(0.24, (-16, 34, 36), 0)])]), lag=dict(ear_l=0.06, ear_r=0.06)), 0.5, 'dancing', 'sit')


def giggling(t):
    k = float(K.ease(t / 0.18) * K.ease((1.8 - t) / 0.3))
    w = lambda d, n=3.2: math.sin(TAU * n * t - d) * k
    return dict(hroll=10 * w(0), lean=-7 * w(0.3) + 5 * k, chest=(6 * w(0.3), 2 * abs(w(0)), 0), hip=(-5 * w(0.3), 0, 0), head=(6 * w(0), 4 * abs(w(0.4)) - 7 * k, 3 * k), hpitch=-10 * k, ear_wl=(14 + 14 * w(1)) * k, ear_wr=(14 - 14 * w(1)) * k,
                br=(0, 12 * max(0, w(0.5, 2.2)), 6 * max(0, w(0.5, 2.2))), br_p=26 * max(0, w(0.5, 2.2)), mouth=(0.5 + 0.35 * abs(w(0.2))) * min(1, k * 1.2), lid_l=k, lid_r=k, tail_w=20 * w(1.4))


GIG = but(SIT, happy=1.0)
clip('tickle', act(1.8, [(0, GIG), (0.2, dict(fl=(9, 46, 38), fr=(-9, 42, 40), fl_p=-10.0, fr_p=-10.0)), (1.5, {}), (1.8, GIG)],
                   dict(fr=[(0.04, 1.75, [(0.25, (-8, 44, 41), -10), (0.6, (-12, 50, 38), 0), (1.0, (-7, 42, 42), -10), (1.45, (-11, 48, 39), 0)])], fl=[(0.08, 1.78, [(0.3, (12, 50, 38), 0), (0.7, (8, 43, 42), -10), (1.1, (12, 50, 38), 0), (1.5, (8, 44, 41), -10)])]),
                   over=giggling), 1.8, 'sit', 'sit')
_tk = CLIPS['tickle'].pose
CLIPS['tickle'].pose = lambda t: _tk(t) if 1e-6 < t < 1.8 - 1e-6 else dict(SIT)

# --- picked up, thrown, landing ---------------------------------------------------------------------------------------------------------------------
LOOSE = {f: [(0.02 + 0.03 * i, 0.4, 0.1)] for i, f in enumerate(ALL4)}
clip('pickup', act(0.4, [(0, SIT), (0.10, dict(chest=(0, 60, 6), head=(0, 116, 17), hip=(0, 34, -10), wide=1.16, ear_l=6.0, ear_r=4.0)), (0.28, but(HELD, y=10.0, ear_l=-6.0, ear_r=-10.0, wide=1.14)), (0.4, HELD)], LOOSE), 0.4, 'sit', 'held')


def dangling(t):
    s = lambda d, n=1: math.sin(TAU * n * t / 1.6 - d) + math.sin(d)
    return dict(hip=(6 * s(0), 0, 0), lean=5.0 * s(0), bl=(9 * s(0.4), 2 * s(0.2, 2), 5 * s(0.9)), br=(9 * s(0.6), -2 * s(0.2, 2), -5 * s(0.9)), fl=(1.2 * s(0.2), 1.2 * s(0.5, 2), 0), fr=(1.2 * s(0.2), -1.2 * s(0.5, 2), 0), hroll=-4.0 * s(0.3), look=(3.0 * s(0.5), -2.0),
                ear_wl=6 * s(0.9), ear_wr=-6 * s(0.9), tail_w=6 * s(0.5))


clip('held', rest(HELD, 1.6, dangling, blink(1.1)), 1.6, 'held', 'held', loop=True)
_out = lambda s: but(HELD, lean=-9.0 * s, hip=(7.0 * s, 53, 2), hroll=6.0 * s, lid_l=1.0, lid_r=1.0, worry=0.9, ear_l=-36.0, ear_r=-40.0)
clip('held-kick', act(0.8, [(0, HELD), (0.10, dict(hip=(0, 56, 2), lid_l=1.0, lid_r=1.0)), (0.20, _out(1)), (0.32, but(HELD, hip=(0, 55, 2), lid_l=1.0, lid_r=1.0, worry=0.9)), (0.44, _out(-1)), (0.58, but(HELD, wide=1.12, worry=0.9)), (0.8, HELD)],
                      dict(bl=[(0, 0.8, [(0.10, (22, 24, 36), -20), (0.20, (56, 34, 32), -10), (0.32, (20, 12, 34), -30), (0.44, (18, 2, 28), -44), (0.60, (17, 5, 36), -36)])],
                           br=[(0, 0.8, [(0.20, (-18, 0, 28), -44), (0.34, (-22, 24, 36), -20), (0.44, (-56, 34, 32), -10), (0.58, (-18, 8, 34), -32)])]), lag=dict(ear_l=0.05, ear_r=0.05, ear_bl=0.08, ear_br=0.08)), 0.8, 'held', 'held')
TUCK = but(SIT, yaw=60.0, hyaw=22.0, y=0.0, hip=(0, 40, -14), chest=(0, 54, 12), hunch=92.0, head=(0, 82, 24), hpitch=-8.0, fl=(12, 40, 40), fr=(-12, 36, 40), fl_p=-30.0, fr_p=-30.0, bl=(24, 14, 14), br=(-24, 12, 14), bl_p=-14.0, br_p=-14.0,
           wide=1.18, worry=1.0, ear_l=-46.0, ear_r=-52.0, ear_wl=24.0, ear_wr=28.0, tail=50.0)
POSES['tuck'] = TUCK


def flailing(t):
    s = lambda d: math.sin(TAU * t / 0.4 - d) + math.sin(d)
    return dict(ear_l=9 * s(0), ear_r=-9 * s(0), ear_bl=12 * s(0.6), ear_br=-12 * s(0.6), fl=(3 * s(0), 5 * s(0.4), 0), fr=(-3 * s(0), -5 * s(0.4), 0), bl=(3 * s(0.5), 4 * s(0), 4 * s(0)), br=(-3 * s(0.5), -4 * s(0), -4 * s(0)))


clip('tuck', rest(TUCK, 0.4, flailing), 0.4, 'tuck', 'tuck', loop=True)
FREE = lambda T, a=0.0: {f: [(a, T, 0.1)] for f in ALL4}
clip('let-go', act(0.3, [(0, HELD), (0.3, AIR)], FREE(0.3)), 0.3, 'held', 'air')
clip('tuck-in', act(0.2, [(0, HELD), (0.2, TUCK)], FREE(0.2)), 0.2, 'held', 'tuck')
clip('tuck-out', act(0.35, [(0, TUCK), (0.12, dict(hunch=50.0, head=(0, 94, 28))), (0.35, AIR)], FREE(0.35)), 0.35, 'tuck', 'air')


def fluttering(t):
    s = lambda d, n=1: math.sin(TAU * n * t / 0.6 - d) + math.sin(d)
    return dict(fl=(0, 8 * s(0), 6 * s(1.2)), fr=(0, -8 * s(0), -6 * s(1.2)), bl=(0, -7 * s(0.3), -8 * s(1.5)), br=(0, 7 * s(0.3), 8 * s(1.5)), ear_bl=14 * s(0.6, 2), ear_br=14 * s(1.2, 2), ear_wl=8 * s(0.5), ear_wr=-8 * s(0.5), lean=2 * s(0), tail_w=6 * s(0.9))


clip('air', rest(AIR, 0.6, fluttering), 0.6, 'air', 'air', loop=True)
clip('land', falling(20.0, 0.06, act(0.6, [
    (0, AIR), (0.05, but(STAND, y=0.0, hip=(0, 56, -18), chest=(0, 38, 26), hunch=30.0, head=(0, 102, 40), wide=1.1, ear_l=2.0, ear_r=0.0)), (0.15, dict(hip=(0, 42, -18), chest=(0, 29, 26), hunch=68.0, head=(0, 88, 42), hpitch=-2.0)),
    (0.22, dict(hip=(0, 28, -17), chest=(0, 28, 24), hunch=60.0, head=(0, 86, 40), fat=1.05, lid_l=0.8, lid_r=0.8, ear_l=24.0, ear_r=20.0, tail=20.0)), (0.40, but(STAND, head=(0, 107, 36), hip=(0, 37, -15), wide=1.05, ear_l=-22.0, ear_r=-24.0)), (0.6, STAND)],
    dict(fr=[(0, 0.05, 0.1)], fl=[(0, 0.08, 0.1)], bl=[(0, 0.18, [(0.10, (26, 16, -10), -40)])], br=[(0, 0.18, [(0.10, (-26, 16, -10), -40)])]), lag=dict(ear_bl=0.05, ear_br=0.05))), 0.6, 'air', 'stand')
FLAT = but(STAND, hip=(0, 30, -20), chest=(0, 28, 20), hunch=22.0, head=(0, 72, 34), hpitch=-2.0, fat=1.10, broad=1.16, fl=(22, 0, 52), fr=(-22, 0, 60), bl=(30, 0, 2), br=(-30, 0, 2), bl_w=14.0, br_w=14.0, lid_l=1.0, lid_r=1.0, tight=1.0, worry=1.0, ear_l=30.0, ear_r=26.0, ear_wl=42.0, ear_wr=46.0,
           ear_bl=12.0, ear_br=12.0, tail=10.0)
POSES['flat'] = FLAT
clip('land-hard', falling(20.0, 0.05, act(1.2, [
    (0, AIR), (0.06, but(STAND, hip=(0, 50, -18), chest=(0, 34, 26), head=(0, 96, 38), wide=1.16, worry=1.0)), (0.14, but(FLAT, ear_l=10.0, ear_r=6.0, ear_bl=0.0, ear_br=0.0)), (0.24, FLAT), (0.34, dict(hip=(0, 32, -20), chest=(0, 30, 21), head=(0, 76, 34), fat=1.07)), (0.44, but(FLAT, head=(0, 73, 34))), (0.56, but(STAND, hip=(0, 34, -17), chest=(0, 32, 22), head=(0, 92, 37), lid_l=1.0, lid_r=1.0, tight=1.0, worry=1.0)),
    (0.68, but(STAND, head=(0, 109, 36), hip=(0, 38, -15), lid_l=1.0, lid_r=1.0, tight=1.0, worry=0.8, ear_l=-20.0, ear_r=-24.0)), (0.94, dict(lid_l=0.0, lid_r=0.0, tight=0.0, worry=0.5)),
    (1.2, STAND)], dict(fr=[(0, 0.06, 0.1), (0.44, 0.58, 5)], fl=[(0, 0.06, 0.1), (0.48, 0.62, 5)], bl=[(0, 0.12, 0.1), (0.46, 0.60, 4)], br=[(0, 0.12, 0.1), (0.48, 0.62, 4)]), over=shaking(0.62, 1.05, 0.6, 5.0))), 1.2, 'air', 'stand')


def reeling(t):
    k = float(K.ease(t / 0.3) * K.ease((1.95 - t) / 0.7))
    a = TAU * 1.15 * t
    return dict(hroll=17 * math.sin(a) * k, head=(15 * math.sin(a) * k, -4 * k + 3 * math.cos(a) * k, 5 * math.cos(a) * k), hyaw=10 * math.sin(a + 0.8) * k, lean=13 * math.sin(a - 0.9) * k, chest=(11 * math.sin(a - 0.9) * k, 0, 0), hip=(5 * math.sin(a - 1.3) * k, 0, 0),
                mouth=(0.30 + 0.10 * math.sin(2 * a + 1.0)) * k, grin=0.0, hpitch=5 * math.cos(a) * k,
                ear_l=20 * math.sin(a - 1.3) * k, ear_r=-20 * math.sin(a - 1.3) * k, ear_wl=(10 + 12 * math.sin(a - 1.3)) * k, ear_wr=(10 - 12 * math.sin(a - 1.3)) * k, lid_l=(0.42 + 0.24 * math.sin(2 * a)) * k, lid_r=(0.42 - 0.24 * math.sin(2 * a)) * k,       # half shut and out of step: wide open it looked puzzled, or singing
                look=(4.5 * math.sin(2 * a) * k, 4 * math.cos(2 * a) * k - 4 * k * (1 - k)))              # and the eyes go round, twice as fast


clip('dizzy', act(2.6, [(0, SIT), (0.25, dict(hip=(0, 27, -18), bl_w=30.0, br_w=30.0, bl_p=22.0, br_p=22.0)), (1.95, {}), (2.05, dict(lid_l=1.0, lid_r=1.0)), (2.36, but(SIT)), (2.6, SIT)], dict(fl=[(0.36, 0.52, 8), (1.18, 1.34, 8)], fr=[(0.78, 0.94, 8), (1.60, 1.76, 7)]), over=both(reeling, shaking(1.95, 2.42, 0.6))), 2.6, 'sit', 'sit')

# --- on the wall: grab, grab, bunch, shove ----------------------------------------------------------------------------------------------------------------
CLIMB_T, UP_BY = 0.6, 0.52                                              # a stride up the wall, in head-widths
REACH = UP_BY * HW
RISE = keyed([(u * CLIMB_T, dict(q=(v * UP_BY,))) for u, v in ((0, 0.0), (0.475, 0.12), (0.575, 0.19), (0.775, 0.74), (0.925, 0.95), (1.0, 1.0))])


def risen(t):
    n, r = divmod(t, CLIMB_T)
    return HW * (UP_BY * n + (RISE(r)['q'][0] if r > 1e-9 else 0.0))


def climb(t):
    r = t % CLIMB_T
    u, up = r / CLIMB_T, risen(r)
    p = dict(WALL)

    def paw(n, a, b, off, lead=0.0):
        x, y, z = WALL[n]
        v = (u - a) / (b - a)
        w = float(K.ease(v))
        p[n] = (x, y + REACH * w - up, z - off * max(0.0, math.sin(math.pi * v)) if 0 < v < 1 else z)
        return w
    paw('fr', 0.10, 0.28, 13)
    paw('fl', 0.30, 0.48, 13)
    paw('bl', 0.54, 0.76, 12)
    paw('br', 0.55, 0.77, 12)
    reach = hold(u, 0.12, 0.70, 0.30, 0.22)                              # long while the paws are ahead, bunched after
    hy, cy = WALL['hip'], WALL['chest']
    p['hip'] = (0, hy[1] - 4 * reach, hy[2] - 3 * reach)
    p['chest'] = (0, cy[1] + 20 * reach, cy[2] + 5 * reach)
    p['hunch'] = WALL['hunch'] - 26 * reach + 26 * bump(u, 0.62, 0.98)
    p['head'] = (0, 138 + 19 * reach, 4 + 4 * reach)
    p['hpitch'] = WALL['hpitch'] + 4 * reach
    sw = math.sin(TAU * u - 2.4)
    p['ear_l'], p['ear_r'] = -20 - 9 * (sw + math.sin(2.4)), -24 - 9 * (sw + math.sin(2.4))
    p['ear_bl'] = p['ear_br'] = -10 - 8 * (math.sin(TAU * u - 3.0) + math.sin(3.0))
    p['tail'] = -30 + 26 * bump(u, 0.55, 0.9)
    return p


clip('climb', climb, CLIMB_T, 'wall', 'wall', loop=True, path=lambda t: (0, risen(t)))
clip('wall-on', act(0.6, [(0, STAND), (0.14, dict(hip=(0, 30, -18), chest=(0, 40, 20), head=(0, 98, 32), hpitch=12.0)), (0.34, dict(hip=(0, 42, 4), chest=(0, 78, 24), hunch=12.0, head=(0, 136, 12), hpitch=15.0, tail=0.0)), (0.6, WALL)],
                    dict(fr=[(0.14, 0.42, [(0.30, (-14, 84, 74), 50)])], fl=[(0.17, 0.46, [(0.33, (12, 90, 74), 50)])], br=[(0.30, 0.56, [(0.42, (-22, 22, 48), 40)])], bl=[(0.32, 0.6, [(0.45, (22, 24, 48), 40)])]), lag=EARS), 0.6, 'stand', 'wall')
clip('wall-off', act(0.5, [(0, WALL), (0.12, dict(hip=(0, 42, 36), chest=(0, 74, 40), head=(0, 132, 6), hunch=60.0, worry=0.6)), (0.24, dict(yaw=86.0, y=6.0, hip=(0, 46, 24), chest=(0, 76, 12), hunch=16.0, head=(0, 132, 4), tail=0.0)),
    (0.36, dict(yaw=80.0, y=14.0, hip=(0, 46, 2), chest=(0, 62, 22), hunch=10.0, head=(0, 119, 22), tail=30.0)), (0.5, AIR)],
    {'fr': [(0.08, 0.48, [(0.22, (-16, 92, 52), 40), (0.36, (-17, 40, 56), 20)])], 'fl': [(0.10, 0.48, [(0.24, (16, 96, 50), 40), (0.38, (17, 40, 54), 20)])],
     'bl': [(0.17, 0.5, [(0.26, (24, 14, 66), 20), (0.34, (24, 0, 30), -30), (0.42, (23, 4, -22), -84)])], 'br': [(0.15, 0.5, [(0.24, (-24, 12, 64), 20), (0.32, (-24, 0, 28), -30), (0.40, (-23, 2, -20), -80)])]}, lag=dict(ear_l=0.06, ear_r=0.06)), 0.5, 'wall', 'air')

# --- the bolt: notice, turn to stone, thump, gone -----------------------------------------------------------------------------------------------------------
_up, _hit = dict(hip=(0, 47, -20), chest=(0, 28, 25), hunch=8.0, head=(0, 72, 44), ear_l=-62.0, ear_r=-66.0, tail=52.0), but(CROUCH, look=(3.0, 0.0), hip=(0, 25, -21), chest=(0, 24, 22), head=(0, 60, 41), fat=1.04, ear_l=-60.0, ear_r=-62.0)
STONE = but(CROUCH, look=(3.0, 0.0))
clip('freeze', act(2.3, [
    (0, STAND), (0.10, dict(ear_r=5.0, ear_tr=30.0, ear_br=0.0)), (0.25, dict(ear_l=5.0, ear_bl=0.0, head=(0, 107, 36), look=(3.0, 0.0), wide=1.06, worry=0.4)), (0.40, {}), (0.56, STONE), (1.00, {}),
    (1.20, _up), (1.27, _hit), (1.36, STONE), (1.42, {}), (1.60, _up), (1.67, _hit), (1.78, STONE), (2.3, CROUCH)],
    dict(bl=[(1.02, 1.265, [(1.20, (26, 36, -46), -52)]), (1.44, 1.665, [(1.60, (26, 36, -46), -52)])], br=[(1.02, 1.265, [(1.20, (-28, 36, -46), -52)]), (1.44, 1.665, [(1.60, (-28, 36, -46), -52)])]),
    over=nosing((0.05, 0.40)), lag=dict(ear_l=0.04, ear_r=0.05)), 2.3, 'stand', 'crouch', note='thumps at 1.27 and 1.67')
B = [  # rabbit_study.md 3.35: hips, chest, roundness, pitch of feet ... at 30 a second
    (-.10, .29, .18, .38, 75, 12, .00, .00, .52, .24, .44, .24),
    (-.04, .30, .28, .42, 58, 15, .00, .00, .60, .27, .52, .26),
    (.01, .33, .38, .47, 35, 38, .00, .00, .74, .30, .68, .28),
    (.05, .41, .49, .50, 12, 64, .00, .02, .86, .31, .82, .24),
    (.09, .47, .61, .50, -8, 106, -.13, .12, .98, .28, .92, .14),
    (.15, .49, .71, .46, -15, 138, -.17, .23, 1.02, .18, .94, .05),
    (.23, .50, .78, .41, -10, 132, -.07, .30, 1.05, .10, .93, .00),
    (.34, .52, .84, .37, 12, 100, .18, .32, 1.06, .04, .93, .00),
    (.46, .53, .89, .34, 35, 62, .48, .28, 1.06, .00, .98, .04),
    (.57, .51, .94, .33, 55, 26, .71, .21, 1.06, .00, 1.08, .12),
    (.65, .46, 1.01, .35, 72, 6, .85, .12, 1.13, .10, 1.18, .19),
    (.74, .37, 1.06, .37, 82, 6, .92, .04, 1.32, .19, 1.27, .23)]
BOUND = 0.93
_b = keyed([(i / 30, dict(q=tuple(r))) for i, r in enumerate(B + [tuple(v + (BOUND if j in (0, 2, 6, 8, 10) else 0) for j, v in enumerate(B[0]))])])
RUN = BOUND * HW / 0.4


def bound(t, hyaw=44.0):
    r = t % 0.4 if abs(t - 0.4) > 1e-9 else 0.0
    q, s = _b(r)['q'], RUN * r
    z = lambda x: x * HW - s + 2
    whip = math.sin(TAU * r / 0.4 - 1.2)
    return but(STAND, hip=(0, q[1] * HW, z(q[0])), chest=(0, q[3] * HW, z(q[2])), hunch=q[4], head=(0, 101 + 2.0 * math.sin(TAU * r / 0.4), 40), hpitch=3.0, hyaw=hyaw, bl=(25, q[7] * HW, z(q[6]) - 12), br=(-25, q[7] * HW, z(q[6]) - 12),
               bl_p=-q[5], br_p=-q[5], fr=(-10, q[9] * HW, z(q[8])), fl=(10, q[11] * HW, z(q[10])), fr_p=-130 * q[9], fl_p=-130 * q[11], tail=70.0, ear_l=-58 + 7 * whip, ear_r=-62 + 7 * whip, ear_bl=-14 * whip, ear_br=-14 * whip, ear_wl=8.0, ear_wr=9.0,
               wide=1.12, worry=0.8)


POSES['bound'] = bound(0)
clip('bound', bound, 0.4, 'bound', 'bound', loop=True, fps=30, path=lambda t: (RUN * t, 0))
_back = mirror(POSES['bound'])
_goes = keyed([(0, dict(q=(0.0, 0.0))), (0.13, dict(q=(0.0, 0.0))), (0.25, dict(q=(-22.0, 38.0))), (0.40, dict(q=(-92.0, 0.0)))])
clip('bolt', act(0.40, [
    (0, CROUCH), (0.06, dict(hip=(0, 26, -22), chest=(0, 26, 18), head=(0, 64, 36), fat=1.06)), (0.13, dict(yaw=40.0, chest_w=-20.0, hip=(0, 42, -16), chest=(0, 64, 14), hunch=10.0, head=(0, 112, 24), hyaw=4.0, fat=0.97, worry=1.0)),
    (0.24, dict(yaw=-34.0, chest_w=-12.0, hip_w=4.0, hip=(0, 56, -18), chest=(0, 58, 24), hyaw=-22.0, head=(0, 112, 34), tail=70.0, ear_l=-30.0, ear_r=-34.0)), (0.33, dict(yaw=-80.0, chest_w=-4.0, hip_w=2.0, hyaw=-40.0, head=(0, 104, 40))), (0.40, _back)],
    {**{f: [(0.05, 0.40, [(0.14, (s * 10, 40, 40), -30), (0.26, (s * 10, 34, 58), -20)])] for f, s in (('fl', 1), ('fr', -1))}, **{f: [(0.13, 0.40, [(0.24, (s * 22, 14, -40), -96), (0.33, (s * 24, 20, -10), -40)])] for f, s in (('bl', 1), ('br', -1))}},
    path=lambda t: _goes(t)['q']), 0.40, 'crouch', None, fps=30, path=lambda t: _goes(t)['q'], note='ends as bound 0 in a mirror')
SKID = lambda t: (0.30 * HW * (1 - (1 - min(1.0, t / 0.4)) ** 2), 0)
clip('bound-stop', act(0.9, [
    (0, bound(0)), (0.13, dict(hip=(0, 38, -14), chest=(0, 46, 6), hunch=66.0, head=(0, 104, 14), hpitch=6.0, ear_l=-6.0, ear_r=-10.0, worry=0.6, fl=(10, 0, 50), fr=(-10, 0, 54), fl_p=0.0, fr_p=0.0)), (0.26, dict(hip=(0, 30, -20), chest=(0, 48, 2), hunch=60.0, head=(0, 102, 12), ear_l=20.0, ear_r=16.0, fat=1.03)),
    (0.42, but(STAND, hip=(0, 33, -20), chest=(0, 40, 14), head=(0, 104, 28), ear_l=6.0, ear_r=4.0, wide=1.08, worry=0.4)), (0.56, dict(ear_l=-4.0, ear_r=-4.0, hyaw=4.0, look=(-3.0, 0.0), head=(0, 107, 34), worry=0.0)), (0.72, {}), (0.9, STAND)],
    dict(fl=[(0, 0.16, [(0.08, (10, 12, 52), 14)]), (0.40, 0.54, 6)], fr=[(0, 0.14, [(0.07, (-10, 12, 54), 14)]), (0.36, 0.50, 6)], bl=[(0, 0.12, [(0.06, (25, 9, 8), -10)]), (0.44, 0.58, 5)], br=[(0, 0.13, [(0.06, (-25, 9, 10), -10)]), (0.47, 0.61, 5)]),
    path=SKID, over=nosing((0.5, 0.85))), 0.9, 'bound', 'stand', path=SKID)
# --- flying, for the aviator cap: by its ears. Two tries, a jump, and it hangs from them, paddling; down again under them, held out like a parachute ----------
HIGH, BEAT = 102.0, 1 / 3                                                # the game's 46 px; three beats a second
ALOFT = but(SIT, yaw=8.0, hyaw=2.0, hip=(0, 44, -6), chest=(0, 83, 3), hunch=16.0, head=(0, 131, 14), hpitch=6.0, fl=(24, 66, 32), fr=(-24, 66, 32), fl_p=-6.0, fr_p=-6.0, bl=(23, 18, 30), br=(-23, 18, 30), bl_p=38.0, br_p=38.0,      # sitting on the air, its soles to us
            tail=6.0, ear_l=0.0, ear_r=0.0, ear_bl=0.0, ear_br=0.0, wing=1.0, sunk=1.0, wide=1.05, mouth=0.4, grin=1.0)
WINGS = keyed([(0, dict(q=(34.0,))), (0.13, dict(q=(116.0,))), (BEAT, dict(q=(34.0,)))])      # quick down, slower up


def _ear(t):
    """The fourth beat of the six is a poor one, and it sinks; the next makes up for it."""
    n = int(t % 2.0 / BEAT + 1e-9)
    return 34.0 + (WINGS(t % BEAT)['q'][0] - 34.0) * (0.5 if n == 3 else 1.0)


def beating(t):
    """How far down the ears are, how far their tips are left behind, and the body's rise on each beat."""
    a, r = _ear(t), t % BEAT
    sag = -9.0 * bump(t % 2.0, 1.0, 1.62)
    return a, 1.2 * (_ear(t - 0.045) - a), -7.0 * math.cos(TAU * (r / BEAT - 0.12)) + sag


def wings(t, k=1.0):
    """over() for ears that beat; they are written as 0 in the keys while this is at full strength."""
    a, c, y = beating(t)
    return dict(ear_wl=a * k, ear_wr=a * k, ear_cl=c * k, ear_cr=c * k, y=(y + 7.0) * k, head=(0, -0.2 * y * k, 0))


def oops(t):
    """It feels the poor beat: eyes wide, a look down, a small o; then the grin again."""
    k = hold(t, 1.06, 1.50, 0.10, 0.16)
    return dict(wide=0.16 * k, look=(0.0, -3.5 * k), mouth=-0.15 * k, grin=-1.0 * k)


def paddling(t, k=1.0):
    s, c = math.sin(TAU * 1.5 * t), math.cos(TAU * 1.5 * t)
    w = math.sin(TAU * t / 2.0)
    return dict(bl=(0, 7 * s * k, 3 * c * k), br=(0, -7 * s * k, -3 * c * k), bl_p=14 * s * k, br_p=-14 * s * k, fl=(0, -4 * s * k, 0), fr=(0, 4 * s * k, 0), lean=6 * w * k, hip=(-5 * w * k, 0, 0), hroll=-3 * w * k, hyaw=12 * w * k, look=(2.0 * w * k, -1.5 * k))


FLOAT = but(ALOFT, ear_wl=0.0, ear_wr=0.0)
clip('fly', lambda t: add(dict(FLOAT), both(wings, paddling, oops, blink(0.45))(t)), 2.0, None, None, loop=True, path=lambda t: (0.0, 0.0))
A0 = POSES['aloft'] = CLIPS['fly'].pose(0.0)
CLIPS['fly'].a = CLIPS['fly'].b = 'aloft'
OFFS, IN_T = 0.97, 28 / 15                                               # it leaves the ground here; a beat ends at 1.0 and every third of a second after


def _rise(t):
    if 0.60 < t < 0.83:
        return 0.0, 15 * 4 * (u := (t - 0.60) / 0.23) * (1 - u)
    u = min(1.0, max(0.0, (t - OFFS) / (IN_T - OFFS)))
    return 0.0, HIGH * (1 - (1 - u) ** 2.1)


UPE, LOW = dict(ear_wl=36.0, ear_wr=36.0, ear_l=0.0, ear_r=0.0, ear_bl=0.0, ear_br=0.0), dict(hip=(0, 28, -15), chest=(0, 42, 11), head=(0, 96, 21), fat=1.05)
DOWNE = dict(ear_wl=108.0, ear_wr=108.0)
_live = lambda t: float(K.ease((t - 1.0) / 0.12)) if t < 1.12 else 1.0
clip('fly-in', act(IN_T, [
    (0, SIT), (0.12, dict(look=(0.0, 4.0), hpitch=11.0, head=(0, 110, 17), wide=1.10, wing=0.5)), (0.30, but(SIT, **LOW, **UPE, wing=1.0, hpitch=8.0, look=(0.0, 3.0))),
    (0.41, dict(DOWNE, hip=(0, 36, -13), chest=(0, 57, 7), head=(0, 116, 17), fat=0.98, bl_p=-14.0, br_p=-14.0)), (0.55, but(SIT, **LOW, **UPE, wing=1.0, lid_l=0.2, lid_r=0.2)),
    (0.66, dict(DOWNE, hip=(0, 35, -14), chest=(0, 56, 7), head=(0, 114, 17), fat=0.98)), (0.80, but(SIT, **LOW, **UPE, wing=1.0)), (0.88, dict(hip=(0, 25, -15), chest=(0, 35, 13), head=(0, 86, 23), fat=1.08, ear_wl=26.0, ear_wr=26.0, lid_l=1.0, lid_r=1.0, tight=1.0)),
    (1.00, but(ALOFT, **DOWNE, tight=1.0, lid_l=1.0, lid_r=1.0, mouth=0.0, grin=0.0, yaw=6.0, hip=(0, 40, -8), chest=(0, 76, 3), head=(0, 131, 14), bl=(20, 2, 20), br=(-20, 2, 20), bl_p=-24.0, br_p=-24.0, fat=0.95)),
    (1.13, but(FLOAT, tight=1.0, lid_l=1.0, lid_r=1.0, mouth=0.0, grin=0.0, yaw=9.0, bl=(20, 2, 22), br=(-20, 2, 22), bl_p=-20.0, br_p=-20.0, fat=0.95)), (1.34, {}), (1.44, dict(lid_l=0.0, lid_r=0.0, tight=0.0, wide=1.18, look=(0.0, -4.0), hpitch=4.4)),
    (1.62, but(FLOAT, wide=1.12, look=(0.0, -3.0), hpitch=4.6, mouth=0.2, grin=0.5)), (IN_T, FLOAT)],
    {**{f: [(0.595, 0.835, 0.1), (OFFS, IN_T, [(1.03, (s * 17, 20, 30), -24), (1.12, (s * 24, 52, 32), -12), (1.30, (s * 26, 65, 31), -6)])] for f, s in (('fl', 1), ('fr', -1))},
     **{f: [(0.605, 0.83, 0.1), (OFFS, IN_T, [(1.04, (s * 20, 2, 20), -26), (1.30, (s * 21, 5, 25), 0)])] for f, s in (('bl', 1), ('br', -1))}}, path=_rise,
    over=lambda t: both(lambda t: wings(t - 1.0 + 2 / 15, _live(t)), lambda t: paddling(t - IN_T, float(K.ease((t - 1.35) / 0.5))))(t) if t > 1.0 else {}), IN_T, 'sit', 'aloft', path=_rise)
OUT_T, DOWN_AT = 29 / 15, 1.16
_FALL = [(0.0, 0, 0), (0.12, 0, 0), (0.34, 22, 185), (0.52, 40, 25), (0.74, 61, 185), (0.92, 78, 25), (DOWN_AT, HIGH, 250)]      # seconds, units down, units a second


def _sink(t):
    """Two tired beats: it drops as the ears come up and all but stops as they go down; the last of it is a plain drop."""
    for (a, y0, v0), (b, y1, v1) in zip(_FALL, _FALL[1:]):
        if t <= b:
            h = b - a
            u = max(0.0, (t - a) / h)
            return 0.0, -(y0 * (1 + 2 * u) * (1 - u) ** 2 + h * v0 * u * (1 - u) ** 2 + y1 * u * u * (3 - 2 * u) - h * v1 * u * u * (1 - u))
    return 0.0, -HIGH


_DROP = keyed([(0, dict(q=(34.0,))), (0.13, dict(q=(108.0,))), (0.34, dict(q=(40.0,))), (0.50, dict(q=(104.0,))), (0.74, dict(q=(40.0,))), (0.90, dict(q=(102.0,))), (1.14, dict(q=(30.0,))),
               (1.34, dict(q=(88.0,))), (1.54, dict(q=(10.0,))), (1.64, dict(q=(0.0,))), (OUT_T, dict(q=(0.0,)))])


def _braking(t):
    """Both ears on the way down; once it is down they flop after it, the right one later and further, and it has to be shaken up."""
    late = lambda t: _DROP(min(OUT_T, t))['q'][0] if t >= 0 else _ear(t)
    d = 0.10 * float(K.ease((t - 1.16) / 0.12))
    l, r = late(t), late(t - d)
    return dict(ear_wl=l, ear_wr=r, ear_cl=1.2 * (late(t - 0.045) - l), ear_cr=1.2 * (late(t - d - 0.045) - r), lean=5 * math.sin(TAU * (t - 0.12) / 0.8) * hold(t, 0.14, 1.0, 0.2, 0.2),
                y=(beating(t)[2] - beating(0.0)[2]) * (1.0 - float(K.ease((t - 0.16) / 0.22))))      # the last beat still lifts it


_E0 = dict(ear_wl=0.0, ear_wr=0.0, ear_cl=0.0, ear_cr=0.0, ear_l=0.0, ear_r=0.0, ear_bl=0.0, ear_br=0.0)
_down = act(OUT_T, [
    (0, but(A0, **_E0)), (0.30, but(ALOFT, **_E0, look=(0.0, -4.0), hpitch=4.6, mouth=0.2, grin=0.6, wide=1.10, y=0.0)), (0.80, but(ALOFT, **_E0, yaw=4.0, mouth=0.0, grin=0.0, look=(0.0, -3.0), hpitch=4.6, hip=(0, 41, -9), chest=(0, 74, 4), head=(0, 124, 16), y=0.0)),
    (1.14, but(SIT, **_E0, y=0.0, wing=1.0, hip=(0, 37, -13), chest=(0, 60, 7), head=(0, 115, 18), wide=1.10, look=(0.0, -3.0), hpitch=5.0)),
    (1.25, but(SIT, **_E0, wing=1.0, hip=(0, 25, -15), chest=(0, 35, 13), head=(0, 86, 23), fat=1.08, hpitch=5.0, lid_l=1.0, lid_r=1.0)), (1.31, dict(head=(0, 87, 23))),
    (1.48, but(SIT, **_E0, wing=0.4, chest=(0, 54, 8), head=(0, 113, 17), fat=0.98, happy=1.0, lid_l=1.0, lid_r=1.0, hroll=4.0)), (1.66, but(SIT, happy=1.0, lid_l=1.0, lid_r=1.0, ear_wl=0.0, ear_wr=0.0)), (OUT_T - 0.001, but(SIT, happy=1.0, ear_wl=0.0, ear_wr=0.0)), (OUT_T, but(SIT, ear_wl=0.0, ear_wr=0.0))],
    {**{f: [(0.0, 1.18, [(0.30, (s * 24, 66, 32), -6), (0.80, (s * 16, 46, 34), -10)])] for f, s in (('fl', 1), ('fr', -1))}, **{f: [(0.0, DOWN_AT, [(0.30, (s * 24, 15, 28), 26), (0.80, (s * 28, 8, 22), 14), (1.08, (s * 30, 4, 18), 5)])] for f, s in (('bl', 1), ('br', -1))}},
    path=_sink, over=_braking)


def _landing(t):
    """The ears' own resting spread comes back as the beat lets go of them."""
    q, k = _down(t), float(K.ease((t - 1.50) / 0.34))
    return but(q, ear_wl=q['ear_wl'] + SIT['ear_wl'] * k, ear_wr=q['ear_wr'] + SIT['ear_wr'] * k)


clip('fly-out', _landing, OUT_T, 'aloft', 'sit', path=_sink)
_turn = CLIPS['turn'].pose
CLIPS['turn'].pose = lambda t: but(_turn(t), light=1 if t < 0.30 else -1)                 # the light changes sides while its eyes are shut

settle(CLIPS)
