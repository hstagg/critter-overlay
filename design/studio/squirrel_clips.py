"""The squirrel's clips (kit_out.py draws them). Quick and twitchy: the study and the timings are in squirrel_moves.md.

  - It is made of holds: two speeds, going and stopped, and stillness between quick moves.
  - It bounds: hind feet together, landing outside and ahead of where the fore paws were; the back bends and stretches.
  - The tail repeats what the root does, each joint later than the last. It whips by opening its curl, never by tightening.
"""
import math

import ottsq_floor
import ottsq_idles
import ottsq_scenes
from kit_act import blink, both, bump, hold, mirror
from ottsq_tools import HANDS, SIN9, TAU, Book, bound_feet, breathe, but, move, rest, sway
from squirrel_model import LOOKS, SIT, STAND, model

SPECIES, USES = 'squirrel', ('squirrel_model', 'otter_model')      # the scripts a picture depends on besides its pose
CLIPS = Book()
clip = CLIPS.clip
BACK = mirror(STAND)
POSES = dict(stand=STAND, sit=SIT, back=BACK)
LAG = dict(tail=0.10, tail_w=0.12, ear_l=0.05, ear_r=0.05)


def flick(t, at, k=1.0):
    """A flick of the tail: the root jumps, and the wave runs out to the tip, opening the curl as it goes."""
    f = lambda d, a, b: a * bump(t, at + d, at + d + 0.20) - b * bump(t, at + d + 0.14, at + d + 0.36)
    return dict(tail=(k * f(0, 13, 4), k * f(0.05, 6, 6), k * f(0.10, -14, 8), k * f(0.15, -40, 16)))


# --- resting: a statue, but for the tail --------------------------------------------------------------------------------------
clip('stand-rest', rest(STAND, breathe(3.0, 2, head=0.8, hands=0), lambda t: flick(t, 0.5), lambda t: flick(t, 0.95, 0.7), blink(1.9),
                        lambda t: dict(ear_r=16 * bump(t, 2.2, 2.4), ear_wr=14 * bump(t, 2.2, 2.4))), 3.0, 'stand', 'stand', loop=True, fps=15)
clip('sit-rest', rest(SIT, breathe(3.5, 2, head=1.2), sway(3.5, 4, lift=3), blink(1.35), lambda t: dict(ear_l=-20 * bump(t, 2.5, 2.7) - 12 * bump(t, 2.7, 2.85))),
     3.5, 'sit', 'sit', loop=True, fps=10)

# --- the dash: a half-bound. Its fastest pictures are its longest and its shortest ------------------------------------------------
DASH_T, STRIDE = 0.40, 118.0
SPEED = STRIDE / DASH_T
# where each paw is, by phase: (lands, lifts, first z, last z) in its own frame while down; it goes back at the body's speed
DOWN = dict(bl=(0.94, 1.30, 14), br=(0.98, 1.34, 18), fr=(0.44, 0.74, 58), fl=(0.52, 0.82, 62))


def dash(t, yaw=90.0, hyaw=34.0):
    u = (t / DASH_T) % 1.0
    c = lambda d, n=1: math.cos(TAU * n * (u - d))
    p = but(STAND, yaw=yaw, hyaw=hyaw)
    long = c(0.42)                                                      # 1 stretched out, -1 gathered
    air = 5.0 * c(0.40, 2)
    p['hip'] = (0, 48 + 5.5 * c(0.62) + air * 0.5, -24 - 9 * long)
    p['chest'] = (0, 50 + 7.0 * c(0.22) + air * 0.5, 25 + 8 * long)
    p['hip_p'], p['chest_p'] = -4 - 20 * c(0.95) * 0.9 - 10 * c(0.62), 6 + 15 * c(0.22)
    p['belly'] = 4.0 - 9.0 * long
    p['head'] = (0, 104 + 2.2 * c(0.30) + air * 0.3, 58 + 5 * long)
    p['hpitch'] = 5 + 3 * c(0.62)
    p.update(bound_feet(u, DOWN, STRIDE, dict(f=9, b=20), dict(f=20, b=24)))
    p['tail'] = tuple(b + a * c(d) for b, a, d in ((18, 8, 0.70), (50, 9, 0.80), (98, 9, 0.92), (166, 9, 1.04)))
    p['tail_w'] = tuple(a * math.sin(TAU * (u - 0.2)) for a in (0, 1, 2, 3))
    p['ear_l'] = p['ear_r'] = -16 + 9 * c(0.66)
    return p


for nm, yw, hy in (('dash', 90, 34), ('dash-threequarter', 45, 26), ('dash-towards', 0, 0), ('dash-away', 180, 180), ('dash-away-threequarter', 135, 148)):
    a_ = math.radians(yw)
    clip(nm, lambda t, yw=yw, hy=hy: dash(t, float(yw), float(hy)), DASH_T, loop=True,
         path=lambda t, a_=a_: (SPEED * t * math.sin(a_), -SPEED * t * math.cos(a_) * SIN9))
RUN = dash(0)
POSES['run'] = RUN
SPRING = dash(0.1)                                                       # its third picture: both hind feet pushing, the rest of it already gone
POSES['spring'] = SPRING

# --- off and stopped: the hind feet stay where they are, and the body goes over them ----------------------------------------------
OFF = lambda t: (8.0 * max(0.0, (t - 0.10) / 0.15) ** 3, 0.0)
clip('launch', move(0.25, [
    (0, STAND), (0.10, dict(hip=(0, 36, -27), chest=(0, 39, 18), head=(0, 92, 48), hpitch=8.0, belly=-2.0, fat=1.03, ear_l=-12.0, ear_r=-12.0, lid_l=0.2, lid_r=0.2, tail=(44, 80, 124, 192))),
    (0.17, dict(chest=(0, 52, 24), chest_p=16.0, hip=(0, 42, -25), head=(0, 101, 57), lid_l=0.0, lid_r=0.0)), (0.25, SPRING)],
    dict(fl=[(0.11, 0.25, 4)], fr=[(0.12, 0.25, 4)]), path=OFF, own=dict(fl=[(0.11, 9, 0.1)], fr=[(0.12, 9, 0.1)])), 0.25, 'stand', 'spring', path=OFF)
HALT = 21.5
ON = lambda t: (HALT * (1 - max(0.0, 1 - t / 0.16) ** 2.2), 0.0)
clip('stop', move(0.5, [
    (0, RUN), (0.06, dict(chest=(0, 44, 28), chest_p=0.0, head=(0, 100, 62), hpitch=6.0, fl=(12, 0, 52), fr=(-12, 0, 60))),
    (0.12, dict(hip=(0, 54, -14), hip_p=-14.0, chest=(0, 38, 30), chest_p=-10.0, head=(0, 93, 65), hpitch=9.0, belly=4.0, tail=(30, 60, 100, 166), ear_l=14.0, ear_r=14.0, lid_l=0.25, lid_r=0.25)),
    (0.25, dict(hip=(0, 41, -28), hip_p=6.0, chest=(0, 51, 20), chest_p=10.0, head=(0, 108, 52), hpitch=2.0, belly=2.0, tail=(64, 98, 134, 190), ear_l=-8.0, ear_r=-8.0, lid_l=0.0, lid_r=0.0)),
    (0.36, but(STAND, hip=(0, 43, -24), chest=(0, 46.5, 27), head=(0, 102, 59), wide=1.08, tail=(28, 66, 116, 184), ear_l=6.0, ear_r=6.0)), (0.5, but(STAND))],
    dict(fl=[(0.0, 0.06, 1), (0.24, 0.34, 6)], fr=[(0.0, 0.06, 1), (0.32, 0.42, 6)]), path=ON, lag=dict(tail=0.05)), 0.5, 'run', 'stand', path=ON)

# --- from running to sitting up, facing you: it spins on its near hind foot --------------------------------------------------------
UP = dict(fl=(11, 44, 34), fr=(-11, 44, 34))
clip('sit-down', move(0.65, [
    (0, STAND),
    (0.06, dict(yaw=89.0, hyaw=20.0, hip=(0, 40, -26), chest=(0, 45, 21), head=(0, 99, 51), hpitch=2.0, tail=(40, 78, 126, 194))),
    (0.16, dict(yaw=74.0, hyaw=7.0, hip=(0, 38, -21), hip_p=14.0, hip_w=9.0, chest=(0, 56, 12), chest_p=28.0, chest_w=-12.0, head=(0, 114, 36), belly=1.0, tail_w=(4, 10, 14, 16))),
    (0.27, dict(yaw=46.0, hyaw=0.0, hip=(0, 35, -13), hip_p=36.0, hip_w=11.0, chest=(0, 63, 6), chest_p=58.0, chest_w=-13.0, head=(0, 127, 20), hpitch=4.0, tail=(24, 64, 112, 182), tail_w=(18, 34, 44, 46), **UP)),
    (0.38, dict(yaw=15.0, hip=(0, 34, -8), hip_p=52.0, hip_w=6.0, chest=(0, 65, 1), chest_p=74.0, chest_w=-5.0, head=(0, 133, 9), belly=0.0, tail=(13, 57, 108, 178), tail_w=(42, 64, 74, 78))),
    (0.50, but(SIT, hip=(0, 31, -6), chest=(0, 58, 2), head=(0, 124, 10), hpitch=2.0, fat=1.04, tail=(12, 58, 112, 184), tail_w=(50, 76, 90, 96), fl=(10, 44, 34), fr=(-10, 44, 34))),
    (0.65, SIT)],
    dict(bl=[(0.18, 0.35, 9)], br=[(0.38, 0.46, 4)], fr=[(0.08, 0.27, 6)], fl=[(0.13, 0.32, 6)]),
    lag=LAG, own=dict(fr=[(0.08, 9, 0.18)], fl=[(0.13, 9, 0.18)])), 0.65, 'stand', 'sit')
clip('stand-up', move(0.55, [
    (0, SIT),
    (0.06, dict(hyaw=22.0, chest=(0, 60, 0), head=(2, 128, 6), look=(3.0, 0.0), ear_l=8.0, ear_r=8.0)),
    (0.17, dict(yaw=24.0, hyaw=33.0, hip=(0, 39, -13), hip_p=38.0, hip_w=-11.0, chest=(0, 63, 17), chest_p=54.0, chest_w=13.0, head=(1, 124, 32), look=(1.0, 0.0), tail=(14, 60, 112, 182), tail_w=(36, 56, 66, 70))),
    (0.28, dict(yaw=58.0, hyaw=35.0, hip=(0, 45, -21), hip_p=10.0, hip_w=-9.0, chest=(0, 47, 28), chest_p=12.0, chest_w=9.0, head=(0, 102, 55), hpitch=2.0, belly=3.0, look=(0.0, 0.0), ear_l=0.0, ear_r=0.0,
                tail=(28, 70, 120, 190), tail_w=(14, 28, 38, 44), fl=(12, 0, 34), fr=(-12, 0, 44))),
    (0.37, dict(yaw=78.0, hip=(0, 50, -23), hip_p=-6.0, hip_w=-4.0, chest=(0, 41, 28), chest_p=0.0, chest_w=3.0, head=(0, 96, 61), tail=(38, 78, 126, 194), tail_w=(6, 12, 18, 22))),
    (0.55, STAND)],
    dict(fr=[(0.10, 0.26, 5)], fl=[(0.14, 0.31, 5)], bl=[(0.24, 0.40, 8)], br=[(0.38, 0.47, 4)]),
    lag=LAG, own=dict(fr=[(-1, 0.18, 0.08)], fl=[(-1, 0.22, 0.08)])), 0.55, 'sit', 'stand')

# --- turning round: a quick spin on its heels, up through facing you ------------------------------------------------------------------
HIGH = dict(fl=(11, 40, 40), fr=(-11, 40, 40))
clip('turn', move(0.6, [
    (0, STAND),
    (0.06, dict(yaw=88.0, hyaw=16.0, hip=(0, 41, -25), chest=(0, 45, 22), head=(0, 100, 52), look=(-3.0, 0.0))),
    (0.15, dict(yaw=70.0, hyaw=-4.0, hip=(0, 41, -18), hip_p=14.0, hip_w=9.0, chest=(0, 58, 14), chest_p=28.0, chest_w=-11.0, head=(-3, 114, 38), tail_w=(4, 10, 16, 18), **HIGH)),
    (0.26, dict(yaw=26.0, hyaw=-20.0, hip=(0, 42, -14), hip_p=26.0, hip_w=12.0, chest=(0, 65, 12), chest_p=44.0, chest_w=-12.0, head=(-4, 122, 32), look=(-2.0, 0.0), tail=(30, 72, 122, 190), tail_w=(8, 22, 34, 40), **HIGH)),
    (0.38, dict(yaw=-32.0, hyaw=-31.0, hip=(0, 42, -17), hip_p=16.0, hip_w=11.0, chest=(0, 58, 18), chest_p=28.0, chest_w=-10.0, head=(-2, 114, 42), look=(0.0, 0.0), tail_w=(8, 22, 36, 44), **HIGH)),
    (0.48, but(BACK, yaw=-76.0, hyaw=-36.0, hip=(0, 48, -24), hip_w=6.0, chest=(0, 42, 27), chest_w=-4.0, head=(0, 97, 59), tail_w=(4, 14, 24, 30))),
    (0.6, BACK)],
    dict(bl=[(0.14, 0.28, 9)], br=[(0.29, 0.43, 9)], fr=[(0.08, 0.47, 9)], fl=[(0.10, 0.51, 9)]),
    lag=dict(tail_w=0.07, ear_l=0.04, ear_r=0.04), over=blink(0.30, d=0.15), own=dict(fr=[(0.08, 0.40, 0.08)], fl=[(0.10, 0.44, 0.08)])), 0.6, 'stand', 'back')

# --- the nap: its tail is the blanket ---------------------------------------------------------------------------------------------------
NAP = but(SIT, yaw=58.0, hip=(0, 31, -22), hip_p=-4.0, hip_w=-10.0, chest=(-5, 28, 18), chest_p=-8.0, chest_w=-12.0, belly=6.0, fat=1.05, head=(-10, 73, 40), hyaw=26.0, hpitch=-8.0, hroll=9.0,
          fl=(9, 0, 46), fr=(-16, 0, 42), bl=(20, 0, -6), br=(-22, 0, -4), bl_w=6.0, br_w=12.0, tail=(-4, 4, 0, 8), tail_w=(62, 122, 190, 236), puff=0.76, lid_l=1.0, lid_r=1.0, ear_l=-10.0, ear_r=-10.0)
POSES['nap'] = NAP


def asleep(t):
    v = breathe(4.0, head=1.4, hands=0)(t)
    return dict(breath=1.6 * v['breath'], hip=(0, 1.2 * v['breath'], 0), chest=(0, 1.2 * v['breath'], 0), belly=1.6 * v['breath'], head=v['head'], tail=(0, 0, 1.5 * v['breath'], 5 * v['breath']),
                ear_l=-12 * bump(t, 2.6, 2.8), hpitch=1.5 * bump(t, 2.7, 2.95))


clip('nap', rest(NAP, asleep), 4.0, 'nap', 'nap', loop=True, fps=10)
clip('settle', move(1.6, [
    (0, SIT), (0.2, dict(chest=(0, 57, 5), chest_p=66.0, head=(0, 119, 15), hpitch=-4.0, lid_l=0.5, lid_r=0.5, brow=0.0)),
    (0.5, dict(yaw=32.0, hyaw=14.0, hip=(0, 34, -14), hip_p=26.0, chest=(0, 42, 18), chest_p=22.0, head=(-2, 90, 38), hpitch=0.0, lid_l=0.25, lid_r=0.25, tail=(16, 58, 104, 160), tail_w=(44, 74, 92, 100),
               fl=(11, 0, 42), fr=(-14, 0, 40), bl=(21, 0, 4), br=(-22, 0, 4), bl_w=18.0, br_w=18.0)),
    (0.8, but(NAP, yaw=52.0, chest=(-4, 28, 17), head=(-9, 66, 43), hpitch=-4.0, hroll=3.0, fat=1.09, lid_l=0.5, lid_r=0.5, brow=0.0, tail=(14, 40, 62, 90), tail_w=(48, 88, 126, 150), puff=0.95, ear_l=0.0, ear_r=0.0)),
    (1.22, but(NAP, hroll=8.0, lid_l=0.8, lid_r=0.8, brow=0.0, tail=(0, 8, 14, 30), tail_w=(60, 116, 176, 216), puff=0.80, ear_l=-4.0, ear_r=-4.0)), (1.6, NAP)],
    dict(fr=[(0.2, 0.44, 4), (0.62, 0.78, 3)], fl=[(0.26, 0.5, 4), (0.68, 0.84, 3)], bl=[(0.52, 0.68, 4)], br=[(0.60, 0.76, 4)]),
    lag=dict(tail=0.10, tail_w=0.12), own=dict(fr=[(-1, 0.32, 0.12)], fl=[(-1, 0.38, 0.12)])), 1.6, 'sit', 'nap')
clip('wake', move(1.3, [
    (0, NAP), (0.08, dict(ear_l=14.0)), (0.2, dict(ear_l=6.0, ear_r=8.0, lid_r=0.4, head=(-9, 76, 41), hpitch=-4.0)),
    (0.34, dict(lid_l=0.0, lid_r=0.0, wide=1.12, head=(-7, 82, 41), hpitch=6.0, hroll=0.0, hyaw=10.0, tail=(2, 14, 18, 34), tail_w=(60, 114, 172, 210), puff=0.82)),
    (0.60, dict(yaw=36.0, hyaw=2.0, hip=(0, 34, -14), hip_p=24.0, hip_w=0.0, chest=(0, 47, 16), chest_p=30.0, chest_w=0.0, belly=2.0, fat=1.0, head=(-2, 97, 34), tail=(9, 32, 56, 88), tail_w=(54, 94, 128, 148), puff=0.94,
                fl=(11, 0, 38), fr=(-13, 0, 36), bl=(21, 0, 4), br=(-22, 0, 4))),
    (0.86, dict(yaw=6.0, hyaw=0.0, hip=(0, 35, -6), hip_p=54.0, chest=(0, 65, 1), chest_p=76.0, head=(0, 133, 7), tail=(14, 54, 98, 156), tail_w=(46, 70, 86, 94), belly=0.0)),
    (1.02, but(SIT, chest=(0, 59, 1), head=(0, 125, 9), wide=1.05, tail=(12, 59, 113, 186), tail_w=(48, 68, 78, 82))), (1.3, SIT)],
    dict(fr=[(0.38, 0.54, 4), (0.68, 0.88, 6)], fl=[(0.42, 0.58, 4), (0.72, 0.92, 6)], bl=[(0.48, 0.64, 4), (0.78, 0.90, 4)], br=[(0.52, 0.68, 4), (0.82, 0.94, 4)]),
    lag=dict(tail=0.05, tail_w=0.06), over=blink(0.74, 1.12, d=0.16), own=dict(fr=[(0.68, 9, 0.18)], fl=[(0.72, 9, 0.18)])), 1.3, 'nap', 'sit')

# --- the lookout: up it shoots, and stands like a sentry. The stillness between the snaps is the move -----------------------------------
LOOKOUT = but(SIT, hip=(0, 55, -4), hip_p=80.0, chest=(0, 97, 2), chest_p=86.0, belly=0.0, fat=0.90, head=(0, 157, 7), hpitch=6.0, fl=(9, 82, 30), fr=(-9, 82, 30), bl=(18, 0, 14), br=(-18, 0, 14), bl_w=24.0, br_w=24.0,
              tail=(-6, 26, 84, 160), tail_w=(50, 72, 82, 84), wide=1.08, ear_l=4.0, ear_r=4.0, ear_wl=-6.0, ear_wr=-6.0)
POSES['lookout'] = LOOKOUT


def look(yaw, **k):
    return dict(hyaw=float(yaw), look=(3.0 * yaw / 34, 0.0), head=(4.0 * yaw / 34, 157, 7), chest_w=5.0 * yaw / 34, hroll=2.0 * yaw / 34, ear_wl=-6.0 + yaw / 8, ear_wr=-6.0 - yaw / 8, **k)


clip('stand_lookout', move(3.0, [
    (0, SIT), (0.06, dict(hyaw=18.0, look=(4.0, 0.0), wide=1.10, ear_l=8.0, ear_r=8.0)),
    (0.14, dict(hip=(0, 31, -7), chest=(0, 55, 2), head=(1, 119, 9), hpitch=2.0, tail=(14, 58, 110, 182))),
    (0.28, but(LOOKOUT, hip=(0, 59, -4), chest=(0, 103, 2), head=(1, 164, 6), hyaw=22.0, hpitch=8.0, fat=0.88, tail=(8, 50, 104, 176), tail_w=(48, 70, 80, 84), ear_l=-10.0, ear_r=-10.0)),
    (0.42, but(LOOKOUT, **look(26))), (0.80, {}),
    (0.86, dict(look=(-5.0, 0.0))), (0.98, look(-33)), (1.62, {}),
    (1.68, dict(look=(5.0, 0.0))), (1.82, look(33)), (2.16, {}),
    (2.21, dict(look=(-2.0, 0.0))), (2.32, look(0)), (2.52, {}),
    (2.66, but(SIT, hip=(0, 31, -6), chest=(0, 56, 2), head=(0, 120, 10), hpitch=1.0, fat=1.05, tail=(24, 66, 118, 188))), (2.80, but(SIT, chest=(0, 63, 1), head=(0, 131, 7))), (3.0, SIT)],
    dict(bl=[(0.18, 0.28, 2), (2.55, 2.65, 2)], br=[(0.18, 0.28, 2), (2.55, 2.65, 2)]),
    lag=dict(tail=0.10, tail_w=0.10), own=HANDS, over=both(lambda t: dict(tail=(0, 0, -5 * bump(t, 1.1, 1.5), -26 * bump(t, 1.15, 1.6))), lambda t: dict(hpitch=2.0 * (bump(t, 2.34, 2.42) + bump(t, 2.44, 2.52))),
                                                               blink(2.68, d=0.16))), 3.0, 'sit', 'sit')

# --- telling you off: every bark is one jerk of the body, and the tail cracks from it ---------------------------------------------------------
BARKS = [0.22, 0.62, 1.02]


def barking(t):
    out = []
    for i, a in enumerate(BARKS):
        k = 1.0 - 0.15 * (i == 1)
        j, j2 = bump(t, a, a + 0.15), bump(t, a + 0.19, a + 0.32)
        out.append(lambda t, j=j, j2=j2, k=k, a=a: dict(
            chest=(0, 7 * j * k + 3 * j2, 2 * j), head=(0, 10 * j * k + 4 * j2, 4 * j), hpitch=11 * j * k + 4 * j2, mouth=0.75 * j * k + 0.4 * j2, hip=(0, 2 * j, 0), ear_l=-10 * j, ear_r=-10 * j, fl=(0, 5 * j, 2 * j), fr=(0, 5 * j, 2 * j)))
        out.append(lambda t, a=a: dict(tail=(24 * bump(t, a, a + 0.18), 18 * bump(t, a + 0.05, a + 0.24), -12 * bump(t, a + 0.10, a + 0.30), -46 * bump(t, a + 0.15, a + 0.36))))
    return both(*out)(t)


CROSS = but(SIT, chest=(0, 56, 9), chest_p=64.0, head=(0, 119, 24), hpitch=-3.0, brow=-2.5, lid_l=0.22, lid_r=0.22, ear_l=-10.0, ear_r=-10.0, tail=(2, 50, 104, 178), fl=(12, 42, 40), fr=(-12, 42, 40))
clip('chitter', move(1.8, [(0, SIT), (0.18, CROSS), (1.40, {}), (1.54, but(SIT, hpitch=13.0, head=(0, 132, 5), lid_l=1.0, lid_r=1.0, chest=(0, 62, 0))), (1.66, {}), (1.8, SIT)], over=barking, own=HANDS), 1.8, 'sit', 'sit')

# --- caught: one paw up, and only the tail speaks ------------------------------------------------------------------------------------------------
clip('freeze', move(1.0, [(0, STAND), (0.10, dict(hyaw=20.0, look=(-4.0, 0.0), wide=1.10, ear_l=12.0, ear_r=12.0)), (0.80, {}), (0.90, dict(hyaw=34.0, look=(2.0, 0.0), wide=1.0)), (1.0, STAND)],
                       dict(fr=[(0.02, 0.98, [(0.14, (-12, 17, 46), -38), (0.82, (-12, 17, 46), -38)])]), over=both(lambda t: flick(t, 0.06), lambda t: flick(t, 0.44, 0.8))), 1.0, 'stand', 'stand')

# --- a clean face: nose, both cheeks, then down over each ear ---------------------------------------------------------------------------------------


def washing(t):
    w = [0.0, 1.0, 0.0, -1.0][int(round(t * 20)) % 4] * hold(t, 0.34, 1.10, 0.08)
    return dict(fl=(0, 7 * w, 0), fr=(0, 7 * w, 0), hpitch=-3.0 * w, head=(0, -1.6 * w, 0))


SCRUB = but(SIT, chest=(0, 58, 6), head=(0, 119, 18), hpitch=-8.0, lid_l=1.0, lid_r=1.0, fl=(13, 88, 74), fr=(-13, 88, 74))
OVER = lambda s, **k: dict(hroll=-15.0 * s, head=(3 * s, 118, 18), **k)
clip('groom', move(3.0, [
    (0, SIT), (0.12, dict(look=(0.0, -4.0))), (0.34, SCRUB), (1.12, {}),
    (1.28, OVER(1, hpitch=-6.0, fl=(43, 119, 76), fr=(34, 96, 76), ear_l=24.0)), (1.44, OVER(1, hpitch=-13.0, fl=(30, 96, 76), fr=(12, 84, 78), ear_l=0.0)),
    (1.58, OVER(1, hpitch=-6.0, fl=(43, 119, 76), fr=(34, 96, 76), ear_l=24.0)), (1.74, OVER(1, hpitch=-13.0, fl=(30, 96, 76), fr=(12, 84, 78), ear_l=0.0)),
    (1.92, OVER(-1, hpitch=-6.0, fr=(-43, 119, 76), fl=(-34, 96, 76), ear_r=24.0)), (2.08, OVER(-1, hpitch=-13.0, fr=(-30, 96, 76), fl=(-12, 84, 78), ear_r=0.0)),
    (2.22, OVER(-1, hpitch=-6.0, fr=(-43, 119, 76), fl=(-34, 96, 76), ear_r=24.0)), (2.38, OVER(-1, hpitch=-13.0, fr=(-30, 96, 76), fl=(-12, 84, 78), ear_r=0.0)),
    (2.62, but(SIT, chest=(0, 63, 1), head=(0, 131, 7), hpitch=8.0)), (3.0, SIT)],
    lag=dict(tail=0.06), own=HANDS, over=both(washing, blink(2.8))), 3.0, 'sit', 'sit')

# --- the moves it shares with the rest of the cast ----------------------------------------------------------------------------------------------
clip('tail_swish', move(1.1, [(0, SIT), (0.20, dict(tail=(16, 66, 120, 194), tail_w=(56, 90, 106, 112))), (0.52, dict(tail=(4, 46, 98, 168), tail_w=(38, 52, 54, 54))), (0.78, dict(tail=(10, 57, 112, 186), tail_w=(52, 76, 90, 96))), (1.1, SIT)],
                          lag=dict(tail=0.05, tail_w=0.06), own=HANDS, over=lambda t: dict(hyaw=-7 * hold(t, 0.1, 0.9, 0.12), look=(-3 * hold(t, 0.05, 0.85, 0.1), 0.0))), 1.1, 'sit', 'sit')
HELD = but(SIT, y=26.0, hip=(0, 30, -4), hip_p=82.0, chest=(0, 72, 2), chest_p=88.0, fat=0.92, head=(0, 133, 8), hpitch=4.0, fl=(17, 56, 36), fr=(-17, 56, 36), bl=(14, -18, 14), br=(-14, -18, 14), bl_p=-52.0, br_p=-52.0, bl_w=8.0,
           br_w=8.0, tail=(-34, 6, 66, 128), tail_w=(48, 68, 78, 82), wide=1.12, ear_l=-8.0, ear_r=-8.0)
BALL = but(SIT, y=30.0, yaw=20.0, hip=(0, 30, -8), hip_p=66.0, chest=(0, 52, 2), chest_p=56.0, head=(0, 100, 24), hyaw=14.0, hpitch=-6.0, fat=1.04, fl=(17, 34, 40), fr=(-17, 34, 40), bl=(18, 10, 36), br=(-18, 10, 36), bl_p=60.0, br_p=60.0,
           tail=(4, 40, 84, 140), tail_w=(48, 70, 80, 84), wide=1.14, mouth=0.3, ear_l=-14.0, ear_r=-14.0)
ottsq_idles.add(CLIPS, POSES, SIT, HELD, BALL, q=0.88, ear=1.0, whip=flick, tail_in=0.09)
HALFWAY = but(SIT, yaw=40.0, hyaw=30.0, hip=(0, 42, -14), hip_p=36.0, chest=(0, 64, 14), chest_p=50.0, head=(2, 124, 28))
ottsq_scenes.add(CLIPS, POSES, model, STAND, SIT, HALFWAY, low=0.0)
BOW = but(STAND, hip=(0, 53, -26), hip_p=-14.0, chest=(0, 30, 28), chest_p=-8.0, head=(0, 66, 62), hpitch=8.0, fl=(13, 0, 62), fr=(-13, 0, 54), tail=(66, 84, 104, 140))
REACH = but(STAND, hip=(0, 43, -14), hip_p=8.0, chest=(0, 58, 36), chest_p=18.0, head=(0, 116, 68), hpitch=16.0, fl=(13, 0, 30), fr=(-13, 0, 44), tail=(16, 44, 88, 150))
WALL = but(STAND, off=200.0, hip=(0, 42, 20), hip_p=84.0, chest=(0, 92, 18), chest_p=80.0, belly=0.0, fat=0.97, head=(0, 150, 0), hyaw=36.0, hpitch=10.0, fl=(15, 116, 58), fr=(-15, 100, 58), fl_p=90.0, fr_p=90.0,
           bl=(20, 20, 58), br=(-20, 34, 58), bl_p=90.0, br_p=90.0, bl_w=16.0, br_w=16.0, tail=(-66, -40, 10, 84), tail_w=(0, 0, 0, 0))
ottsq_floor.add(CLIPS, POSES, STAND, SIT, BALL, BOW, REACH, WALL, stretch=2.0, hop=0.8, climb_t=0.55, grab=44.0, lag=dict(tail=0.10, tail_w=0.12, ear_l=0.05, ear_r=0.05), tall=38.0)
