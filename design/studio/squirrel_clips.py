"""The squirrel's clips (kit_out.py draws them). Quick and twitchy: the study and the timings are in squirrel_moves.md.

  - It is made of holds: two speeds, going and stopped, and stillness between quick moves.
  - It bounds: hind feet together, landing outside and ahead of where the fore paws were; the back bends and stretches.
  - The tail repeats what the root does, each joint later than the last. It whips by opening its curl, never by tightening.
"""
import math

import kit as K
import ottsq_floor
import ottsq_idles
import ottsq_scenes
import ottsq_tools
import ottsq_treats
from kit_act import blink, both, bump, hold, mirror, wave
from ottsq_tools import FORE, HIND, HANDS, SIN9, TAU, Book, breathe, but, move, rest, sway
from squirrel_model import LOOKS, SIT, SKULL, STAND
from squirrel_model import model as _model

SPECIES, USES = 'squirrel', ('squirrel_model', 'otter_model')      # the scripts a picture depends on besides its pose
CLIPS = Book()
DROWSY = ottsq_tools.DROWSY
clip = CLIPS.clip
BACK = mirror(STAND)


def model(p):
    """With `nut` in the pose (place in its own frame, pitch, roll), an acorn is there too: between its paws, or deep in its tail."""
    s = _model(p)
    if p.get('nut'):
        B, (x, y, z, pitch, roll) = K.rot(p['yaw']), p['nut']
        c, R = K.v3(p['x'], p['y'], p['z']) + B @ K.v3(x, y, z), B @ K.rot(0, pitch, roll)
        at = lambda *q: c + R @ K.v3(*q)
        s.group('nut', k=3)
        s.egg('nut', at(0, -4, 0), (15, 17, 15), R, part='nut', rest=((0, 0, 0), (15, 17, 15)))
        s.limb('nut', at(0, -18, 0), at(0, -24, 0), 4.5, 1.6, part='nut', rest=((0, 0, 0), 6))
        s.group('cap', k=3)
        s.egg('cap', at(0, 9, 0), (17.5, 9.5, 17.5), R, part='cap', rest=((0, 0, 0), (17, 9, 17)))
        s.limb('cap', at(0, 17, 0), at(2, 24, 0), 3.2, 2.8, part='cap', rest=((0, 0, 0), 7))
        if y > 50 and z > 20:                                               # held up in front: over a scarf too, and the paws over it
            s.over = ['nut', 'cap', 'fl', 'fr'] + [n for n in s.over if n not in ('fl', 'fr')]
    return s


for _look in LOOKS.values():
    _look.parts.update(nut='#C98A4B', cap='#8F5F3C')


POSES = dict(stand=STAND, sit=SIT, back=BACK)
LAG = dict(tail=0.10, tail_w=0.12, ear_l=0.05, ear_r=0.05)


def flick(t, at, k=1.0):
    """A flick of the tail: the root jumps, and the wave runs out to the tip, opening the curl as it goes."""
    f = lambda d, a, b: a * bump(t, at + d, at + d + 0.20) - b * bump(t, at + d + 0.14, at + d + 0.36)
    return dict(tail=(k * f(0, 13, 4), k * f(0.05, 6, 6), k * f(0.10, -14, 8), k * f(0.15, -40, 16)))


def tail_breath(T, n):
    """The tail rides on the breath too, a fifth of a second behind it."""
    w = lambda t: breathe(T, n)(t - 0.2)['breath']
    return lambda t: dict(tail=tuple(k * (w(t) - w(0)) for k in (0.0, 1.0, 2.0, 4.5)))


# --- resting: a statue, but for the tail --------------------------------------------------------------------------------------
clip('stand-rest', rest(STAND, breathe(3.0, 2, head=2.0, hands=0, up=1.6), lambda t: flick(t, 0.5), lambda t: flick(t, 0.95, 0.7), blink(1.9),
                        lambda t: dict(ear_r=16 * bump(t, 2.2, 2.4), ear_wr=14 * bump(t, 2.2, 2.4))), 3.0, 'stand', 'stand', loop=True, fps=15)
clip('sit-rest', rest(SIT, breathe(3.5, 2, head=5.0, up=3.4), tail_breath(3.5, 2), sway(3.5, 4, lift=3), blink(1.35), lambda t: dict(ear_l=-20 * bump(t, 2.5, 2.7) - 12 * bump(t, 2.7, 2.85))),
     3.5, 'sit', 'sit', loop=True, fps=10)

# --- the dash: a bound, from film of a red squirrel on snow stepped through a picture at a time (squirrel_moves.md, 6.1). It has to push itself along
#   (gait.py measures it): the body is slow while it sinks on to its hind feet, is driven forward off them, and floats at that speed until its paws land.
#   0.00 hind feet land together, past where the fore paws were; the back is curled    0.11 its weight comes down on them, lowest and slowest
#   0.24 the back uncurls, chest rising     0.36 the hind legs drive out straight behind it, heels up, toes where they landed     0.46 off
#   0.58 one long flight, stretched         0.75 both fore paws land together on straight legs, the rump higher than the shoulders
#   0.93 the body rolls over them, the back arched, the hind feet swinging through under it
DASH_T, STRIDE = 14 / 30, 172.0
SPEED = STRIDE / DASH_T                                                  # over a whole stride
OFF_AT, DOWN_AT = 0.46, 0.75                                             # it leaves the ground, and is back on it
# how fast its middle goes, a picture at a time, along and up: slow as its weight comes down, driven off, and then nothing to push on till its paws land
PACE = tuple((k / 14, v) for k, v in enumerate((0.66, 0.50, 0.58, 0.82, 1.12, 1.42, 1.48, 1.32, 1.29, 1.27, 1.24, 0.90, 0.72, 0.68, 0.66)))
CLIMB = tuple((k / 14, v) for k, v in enumerate((-120, -50, 80, 200, 275, 300, 280, 190, 50, -120, -270, -320, -220, -165, -120)))
# what the pose does to its middle by itself, along and up, by phase: taken out of the way it goes, and out of its trunk (ottsq_tools.balanced makes these)
CARRY = (-7.49, -8.94, -8.72, -6.44, -3.95, -0.88, 4.49, 8.11, 9.66, 9.03, 7.23, 4.07, -0.96, -5.21)
RAISE = (-3.97, -4.39, -4.19, -6.26, -6.66, -5.81, -1.06, -0.4, 0.79, 3.84, 9.0, 11.17, 6.28, 1.64)
WAY = ottsq_tools.surging(PACE, STRIDE, CARRY)                            # phase -> units along
# where each paw is, by phase: (lands, lifts, first z in its own frame, its way through the air); then (phase, y, z, pitch) in the air
DOWN = dict(bl=(0.98, 1.435, -4, HIND), br=(0.985, 1.435, 3, HIND), fr=(0.74, 0.94, 50, FORE), fl=(0.76, 0.96, 56, FORE))
HEEL = ((0.0, 0.0), (0.45, 0.0), (0.72, -22.0), (1.0, -58.0))            # a hind foot rolls up on to its toes as it pushes: by how far through its time on the ground
TRUNK = ottsq_tools.round_keys({
    0.00: dict(fat=0.987, hip=(0, 50, -26), hip_p=-28.0, chest=(0, 49, 15), chest_p=4.0, belly=14.0, head=(0, 100, 56), hpitch=7.0),
    0.11: dict(fat=1.007, hip=(0, 37, -25), hip_p=-4.0, chest=(0, 50, 16), chest_p=14.0, belly=8.0, head=(0, 98, 54), hpitch=6.0),
    0.24: dict(fat=1.0, hip=(0, 45, -22), hip_p=12.0, chest=(0, 62, 24), chest_p=30.0, belly=-2.0, head=(0, 109, 57), hpitch=7.0),
    0.36: dict(fat=0.977, hip=(0, 56, -17), hip_p=30.0, chest=(0, 77, 34), chest_p=36.0, belly=-8.0, head=(0, 124, 61), hpitch=9.0),
    0.46: dict(fat=0.966, hip=(0, 63, -14), hip_p=26.0, chest=(0, 82, 41), chest_p=28.0, belly=-7.0, head=(0, 129, 69), hpitch=8.0),
    0.58: dict(fat=0.942, hip=(0, 67, -21), hip_p=0.0, chest=(0, 70, 45), chest_p=4.0, belly=-3.0, head=(0, 121, 73), hpitch=3.0),
    0.75: dict(fat=0.932, hip=(0, 71, -27), hip_p=-22.0, chest=(0, 52, 39), chest_p=-15.0, belly=8.0, head=(0, 106, 69), hpitch=-1.0),
    0.84: dict(fat=0.944, hip=(0, 69, -30), hip_p=-34.0, chest=(0, 44, 29), chest_p=-16.0, belly=14.0, head=(0, 97, 63), hpitch=-1.0),
    0.93: dict(fat=0.974, hip=(0, 61, -28), hip_p=-38.0, chest=(0, 46, 18), chest_p=-4.0, belly=17.0, head=(0, 96, 58), hpitch=2.0),
})


def dash(t, yaw=90.0, hyaw=34.0):
    u = (t / DASH_T) % 1.0
    p = but(STAND, yaw=yaw, hyaw=hyaw, **TRUNK(u))
    up = ottsq_tools.ring(RAISE, u)
    p.update({n: (p[n][0], p[n][1] + up, p[n][2]) for n in ('hip', 'chest', 'head')})
    p.update(ottsq_tools.springing(u, DOWN, WAY, dict(f=10, b=20), HEEL))
    c = lambda d: math.cos(TAU * (u - d))                               # the tail is thrown up as the rump drops, and trails down after it as it rises
    p['tail'] = tuple(b + a * c(d) for b, a, d in ((8, 14, 0.10), (26, 15, 0.20), (54, 14, 0.32), (104, 13, 0.46)))
    p['tail_w'] = tuple(a * math.sin(TAU * (u - 0.2)) for a in (0, 1, 2, 3))
    p['ear_l'] = p['ear_r'] = -14 + 12 * c(0.72)
    v = (u - OFF_AT) / (DOWN_AT - OFF_AT)
    p['y'] = 14.0 * max(0.0, 4 * v * (1 - v))                              # one flight in a stride, thrown up by the hind feet: the rest of the rise is the body's own
    return p


for nm, yw, hy in (('walk', 90, 34), ('walk-threequarter', 45, 26), ('walk-towards', 0, 0), ('walk-away', 180, 180), ('walk-away-threequarter', 135, 148)):
    a_ = math.radians(yw)
    clip(nm, lambda t, yw=yw, hy=hy: dash(t, float(yw), float(hy)), DASH_T, loop=True,
         path=lambda t, a_=a_: (WAY(t / DASH_T) * math.sin(a_), -WAY(t / DASH_T) * math.cos(a_) * SIN9))
RUN = dash(0)
POSES['walk'] = RUN
SPRING = dash(4 / 30)                                                    # its fifth picture: both hind feet pushing, the rest of it already gone
POSES['spring'] = SPRING

# --- off and stopped: the hind feet stay where they are, and the body goes over them ----------------------------------------------
PUSH, START_T = 9 / 30, 9 / 30 + DASH_T - 4 / 30
GONE = STAND['bl'][2] - SPRING['bl'][2]                                   # how far the body has gone over them by then
LEFT = 4 / 30 / DASH_T                                                   # the phase it joins the stride at, and how fast that is
HARD = (WAY(LEFT + 0.005) - WAY(LEFT - 0.005)) / 0.01 / DASH_T * (PUSH - 0.13) / GONE
OFF = lambda t: (GONE * max(0.0, (min(t, PUSH) - 0.13) / (PUSH - 0.13)) ** HARD + (WAY(LEFT + (t - PUSH) / DASH_T) - WAY(LEFT) if t > PUSH else 0.0), 0.0)
_off = move(PUSH, [
    (0, STAND), (0.10, dict(hip=(0, 36, -27), chest=(0, 39, 18), head=(0, 92, 48), hpitch=8.0, belly=-2.0, fat=1.03, ear_l=-12.0, ear_r=-12.0, lid_l=0.2, lid_r=0.2, tail=(36, 72, 120, 190))),
    (0.17, dict(chest=(0, 43, 21), chest_p=10.0, hip=(0, 36, -26), head=(0, 94, 53), lid_l=0.0, lid_r=0.0, tail=(30, 62, 108, 176))),
    (0.23, dict(chest=(0, 52, 23), chest_p=20.0, hip=(0, 39, -24), head=(0, 101, 56), belly=-2.0, fat=1.01, tail=(24, 52, 96, 160))), (PUSH, SPRING)],
    dict(fl=[(0.13, PUSH, 6)], fr=[(0.14, PUSH, 6)]), path=OFF, own=dict(fl=[(0.13, 9, 0.1)], fr=[(0.14, 9, 0.1)]))
clip('walk-start', lambda t: _off(t) if t < PUSH - 1e-6 else dash(t - PUSH + 4 / 30), START_T, 'stand', 'walk', path=OFF)
HALT, STOP_T = 34.0, 0.26                                                 # its fore paws brake it: the body rides up over them, and the hind feet come up after it
ON = lambda t: (HALT * (1 - max(0.0, 1 - t / STOP_T) ** (WAY(0.005) / 0.005 / DASH_T * STOP_T / HALT)), 0.0)
REACH = HALT - ON(0.07)[0]
clip('walk-stop', move(0.5, [
    (0, RUN), (0.07, dict(chest=(0, 48, 24), chest_p=2.0, hip=(0, 47, -22), hip_p=-14.0, head=(0, 101, 61), hpitch=6.0, fl=(12, 0, STAND['fl'][2] + REACH), fr=(-12, 0, STAND['fr'][2] + REACH))),
    (0.17, dict(hip=(0, 62, -19), hip_p=-20.0, chest=(0, 42, 29), chest_p=-8.0, head=(0, 95, 63), hpitch=9.0, belly=6.0, tail=(30, 58, 88, 142), ear_l=12.0, ear_r=12.0, lid_l=0.2, lid_r=0.2)),
    (0.27, dict(hip=(0, 48, -23), hip_p=-4.0, chest=(0, 47, 26), chest_p=4.0, head=(0, 102, 59), hpitch=5.0, belly=4.0, tail=(48, 82, 120, 178), ear_l=-6.0, ear_r=-6.0, lid_l=0.0, lid_r=0.0)),
    (0.38, but(STAND, hip=(0, 42, -24), chest=(0, 47, 25), head=(0, 103, 57), wide=1.06, tail=(28, 66, 116, 184), ear_l=4.0, ear_r=4.0)), (0.5, but(STAND))],
    dict(fl=[(0.0, 0.0666, 1)], fr=[(0.0, 0.0666, 1)], bl=[(0.10, 0.25, 20)], br=[(0.115, 0.265, 20)]), path=ON, lag=dict(tail=0.05)), 0.5, 'walk', 'stand', path=ON)

# --- from running to sitting up, facing you: it spins on its near hind foot --------------------------------------------------------
UP = dict(fl=(11, 44, 34), fr=(-11, 44, 34))
clip('sit-down', move(0.90, [
    (0, STAND),
    (0.06, dict(yaw=89.0, hyaw=20.0, hip=(0, 40, -26), chest=(0, 45, 21), head=(0, 99, 51), hpitch=2.0, tail=(36, 68, 104, 158))),
    (0.16, dict(yaw=74.0, hyaw=7.0, hip=(0, 38, -21), hip_p=14.0, hip_w=9.0, chest=(0, 56, 12), chest_p=28.0, chest_w=-12.0, head=(0, 114, 36), belly=1.0, tail=(24, 50, 76, 112), tail_w=(4, 10, 14, 16))),
    (0.27, dict(yaw=46.0, hyaw=0.0, hip=(0, 35, -13), hip_p=36.0, hip_w=11.0, chest=(0, 63, 6), chest_p=58.0, chest_w=-13.0, head=(0, 127, 20), hpitch=4.0, tail=(16, 48, 82, 128), tail_w=(18, 34, 44, 46), **UP)),
    (0.38, dict(yaw=15.0, hip=(0, 34, -8), hip_p=52.0, hip_w=6.0, chest=(0, 65, 1), chest_p=74.0, chest_w=-5.0, head=(0, 133, 9), belly=0.0, tail=(8, 42, 70, 112), tail_w=(52, 70, 78, 80), puff=1.05)),
    (0.50, but(SIT, hip=(0, 31, -6), chest=(0, 58, 2), head=(0, 124, 10), hpitch=2.0, fat=1.04, tail=(8, 46, 78, 134), tail_w=(82, 94, 101, 104), fl=(10, 44, 34), fr=(-10, 44, 34))),
    (0.63, but(SIT, chest=(0, 63, 0), head=(0, 132, 5), hpitch=2.0, fat=0.99, tail=(10, 56, 96, 178), tail_w=(78, 87, 94, 96))),
    (0.75, but(SIT, chest=(0, 60, 1), head=(0, 128, 7), tail=(9, 53, 90, 168))), (0.90, SIT)],
    dict(bl=[(0.14, 0.32, 13)], br=[(0.30, 0.52, 17)], fr=[(0.08, 0.27, 6)], fl=[(0.13, 0.32, 6)]),
    lag=LAG, own=dict(fr=[(0.08, 9, 0.18)], fl=[(0.13, 9, 0.18)])), 0.90, 'stand', 'sit')
clip('stand-up', move(0.55, [
    (0, SIT),
    (0.06, dict(hyaw=22.0, chest=(0, 60, 0), head=(2, 128, 6), look=(3.0, 0.0), ear_l=8.0, ear_r=8.0)),
    (0.17, dict(yaw=24.0, hyaw=33.0, hip=(0, 39, -13), hip_p=38.0, hip_w=-11.0, chest=(0, 63, 17), chest_p=54.0, chest_w=13.0, head=(1, 124, 32), look=(1.0, 0.0), tail=(14, 60, 100, 178), tail_w=(48, 62, 70, 72), puff=1.05)),
    (0.28, dict(yaw=58.0, hyaw=35.0, hip=(0, 45, -21), hip_p=10.0, hip_w=-9.0, chest=(0, 47, 28), chest_p=12.0, chest_w=9.0, head=(0, 102, 55), hpitch=2.0, belly=3.0, look=(0.0, 0.0), ear_l=0.0, ear_r=0.0,
                tail=(28, 70, 114, 188), tail_w=(16, 30, 40, 46), puff=1.0, fl=(12, 0, 34), fr=(-12, 0, 44))),
    (0.37, dict(yaw=78.0, hip=(0, 50, -23), hip_p=-6.0, hip_w=-4.0, chest=(0, 41, 28), chest_p=0.0, chest_w=3.0, head=(0, 96, 61), tail=(38, 78, 126, 194), tail_w=(6, 12, 18, 22))),
    (0.55, STAND)],
    dict(fr=[(0.10, 0.26, 5)], fl=[(0.14, 0.31, 5)], bl=[(0.20, 0.37, 13)], br=[(0.32, 0.51, 19)]),
    lag=LAG, own=dict(fr=[(-1, 0.18, 0.08)], fl=[(-1, 0.22, 0.08)])), 0.55, 'sit', 'stand')

# --- turning round: a quick spin on its heels, up through facing you ------------------------------------------------------------------
HIGH = dict(fl=(12, 40, 38), fr=(-12, 40, 38))
clip('turn', move(0.7, [
    (0, STAND),
    (0.09, dict(yaw=86.0, hyaw=14.0, hip=(0, 37, -25), chest=(0, 42, 22), head=(0, 95, 51), look=(-3.0, 0.0), belly=0.0, tail=(38, 78, 126, 194))),
    (0.19, dict(yaw=64.0, hyaw=-6.0, hip=(0, 50, -19), hip_p=14.0, hip_w=9.0, chest=(0, 64, 15), chest_p=28.0, chest_w=-11.0, head=(-3, 120, 39), tail=(24, 58, 104, 176), tail_w=(6, 14, 20, 22), **HIGH)),
    (0.29, dict(yaw=14.0, hyaw=-22.0, hip=(0, 53, -15), hip_p=24.0, hip_w=10.0, chest=(0, 70, 14), chest_p=40.0, chest_w=-12.0, head=(-4, 127, 34), look=(-2.0, 0.0), tail=(20, 58, 108, 178), tail_w=(8, 24, 36, 42), **HIGH)),
    (0.39, dict(yaw=-44.0, hyaw=-32.0, hip=(0, 47, -18), hip_p=12.0, hip_w=8.0, chest=(0, 60, 19), chest_p=24.0, chest_w=-9.0, head=(-2, 115, 43), look=(0.0, 0.0), tail=(28, 66, 116, 186), tail_w=(8, 22, 34, 42), **HIGH)),
    (0.48, but(BACK, yaw=-80.0, hyaw=-36.0, hip=(0, 39, -25), hip_w=3.0, chest=(0, 42, 26), chest_w=-2.0, head=(0, 95, 57), fat=1.03, tail=(40, 78, 126, 194), tail_w=(0, 4, 10, 16))),
    (0.58, but(BACK, hip=(0, 46, -24), tail=(30, 66, 114, 186), tail_w=(-3, -8, -12, -14))),
    (0.7, BACK)],
    dict(bl=[(0.12, 0.41, 15)], br=[(0.14, 0.43, 15)], fr=[(0.08, 0.50, 9)], fl=[(0.10, 0.53, 9)]),
    lag=dict(tail_w=0.05, ear_l=0.04, ear_r=0.04), over=blink(0.29, d=0.15), own=dict(fr=[(0.08, 0.40, 0.08)], fl=[(0.10, 0.44, 0.08)])), 0.7, 'stand', 'back')

# --- the nap: its tail is the blanket ---------------------------------------------------------------------------------------------------
NAP = but(SIT, yaw=58.0, hip=(0, 31, -22), hip_p=-4.0, hip_w=-10.0, chest=(-5, 28, 18), chest_p=-8.0, chest_w=-12.0, belly=6.0, fat=1.03, head=(-10, 77, 40), hyaw=26.0, hpitch=-6.0, hroll=9.0,
          fl=(9, 0, 46), fr=(-16, 0, 42), bl=(20, 0, -6), br=(-22, 0, -4), bl_w=6.0, br_w=12.0, tail=(-8, -2, -4, 0), tail_w=(62, 122, 188, 226), puff=0.68, lid_l=1.0, lid_r=1.0, ear_l=-40.0, ear_r=-40.0, ear_wl=46.0, ear_wr=46.0)
POSES['nap'] = NAP


def asleep(t):
    b = breathe(3.0, head=3.6, hands=0)(t)
    v, w = b['breath'], breathe(3.0, head=1.0, hands=0)(t - 0.2)['breath'] - breathe(3.0, head=1.0, hands=0)(-0.2)['breath']
    return dict(breath=2.2 * v, hip=(0, 3.0 * v, 0), chest=(0, 3.0 * v, 0), belly=2.6 * v, head=b['head'], tail=(0, 1.5 * w, 3 * w, 4 * w), ear_l=16 * bump(t, 1.9, 2.1), hpitch=2.0 * bump(t, 2.0, 2.25))


clip('nap', rest(NAP, asleep), 3.0, 'nap', 'nap', loop=True, fps=10)
clip('settle', move(1.6, [
    (0, SIT), (0.2, dict(chest=(0, 57, 5), chest_p=66.0, head=(0, 119, 15), hpitch=-4.0, lid_l=0.5, lid_r=0.5, brow=0.0, tail=(8, 47, 78, 140), tail_w=(75, 91, 104, 112))),
    (0.5, dict(yaw=32.0, hyaw=14.0, hip=(0, 34, -14), hip_p=26.0, chest=(0, 42, 18), chest_p=22.0, head=(-2, 90, 38), hpitch=0.0, lid_l=0.25, lid_r=0.25, tail=(5, 32, 48, 84), tail_w=(72, 102, 130, 148), puff=0.98,
               fl=(11, 0, 42), fr=(-14, 0, 40), bl=(21, 0, 4), br=(-22, 0, 4), bl_w=18.0, br_w=18.0)),
    (0.8, but(NAP, yaw=52.0, chest=(-4, 28, 17), head=(-9, 66, 43), hpitch=-4.0, hroll=3.0, fat=1.09, lid_l=0.5, lid_r=0.5, brow=0.0, tail=(0, 15, 18, 34), tail_w=(67, 112, 158, 188), puff=0.86, ear_l=-6.0, ear_r=-6.0, ear_wl=0.0, ear_wr=0.0)),
    (1.22, but(NAP, hroll=8.0, lid_l=0.8, lid_r=0.8, brow=0.0, tail=(-6, 4, 2, 14), tail_w=(63, 118, 178, 212), puff=0.74, ear_l=-28.0, ear_r=-22.0, ear_wl=26.0, ear_wr=20.0)), (1.6, NAP)],
    dict(fr=[(0.2, 0.44, 4), (0.62, 0.78, 3)], fl=[(0.26, 0.5, 4), (0.68, 0.84, 3)], bl=[(0.48, 0.70, 11)], br=[(0.56, 0.80, 11)]),
    lag=dict(tail=0.10, tail_w=0.12), own=dict(fr=[(-1, 0.32, 0.12)], fl=[(-1, 0.38, 0.12)])), 1.6, 'sit', 'nap')
clip('wake', move(1.3, [
    (0, NAP), (0.12, dict(ear_l=8.0, ear_wl=0.0)), (0.22, dict(ear_l=2.0, ear_r=8.0, ear_wr=0.0, lid_r=0.4, head=(-9, 76, 41), hpitch=-4.0)),
    (0.34, dict(lid_l=0.0, lid_r=0.0, wide=1.12, head=(-7, 82, 41), hpitch=6.0, hroll=0.0, hyaw=10.0, tail=(-2, 10, 10, 26), tail_w=(64, 112, 160, 190), puff=0.76)),
    (0.60, dict(yaw=36.0, hyaw=2.0, hip=(0, 34, -14), hip_p=24.0, hip_w=0.0, chest=(0, 47, 16), chest_p=30.0, chest_w=0.0, belly=2.0, fat=1.0, head=(-2, 97, 34), tail=(2, 28, 46, 84), tail_w=(70, 98, 124, 140), puff=0.94,
                fl=(11, 0, 38), fr=(-13, 0, 36), bl=(21, 0, 4), br=(-22, 0, 4))),
    (0.86, dict(yaw=6.0, hyaw=0.0, hip=(0, 35, -6), hip_p=54.0, chest=(0, 65, 1), chest_p=76.0, head=(0, 133, 7), tail=(14, 52, 84, 150), tail_w=(62, 78, 92, 98), puff=1.04, belly=0.0)),
    (1.02, but(SIT, chest=(0, 59, 1), head=(0, 125, 9), wide=1.05, tail=(12, 58, 90, 178), tail_w=(72, 80, 86, 88))), (1.3, SIT)],
    dict(fr=[(0.38, 0.54, 4), (0.68, 0.88, 6)], fl=[(0.42, 0.58, 4), (0.72, 0.92, 6)], bl=[(0.40, 0.62, 11), (0.74, 0.92, 8)], br=[(0.46, 0.70, 11), (0.80, 0.98, 8)]),
    lag=dict(tail=0.05, tail_w=0.06), over=blink(0.74, 1.12, d=0.16), own=dict(fr=[(0.68, 9, 0.18)], fl=[(0.72, 9, 0.18)])), 1.3, 'nap', 'sit')

# --- lying down to rest, awake: its tail laid round it, its head up -------------------------------------------------------------------------
LOAF = but(NAP, hip=(0, 32, -22), chest=(-4, 36, 18), chest_p=8.0, chest_w=-8.0, belly=4.0, fat=1.02, head=(-6, 94, 38), hyaw=4.0, hpitch=5.0, hroll=0.0, lid_l=0.0, lid_r=0.0, tail=(4, 30, 42, 74), tail_w=(70, 104, 134, 154),
           puff=0.96, ear_l=0.0, ear_r=0.0, ear_wl=0.0, ear_wr=0.0)
POSES['loaf'] = LOAF


def idly(t):                                                            # a look to one side; an ear; the tail's tip
    v = hold(t, 1.5, 2.7, 0.2)
    return dict(hyaw=-15.0 * v, look=(-3.0 * v, 0.0), hroll=-2.0 * v, ear_r=-14.0 * bump(t, 0.6, 0.78), tail=(0, 0, 3 * wave(t, 1.7, 2.7, 1), 8 * wave(t, 1.75, 2.75, 1)))


clip('loaf-rest', rest(LOAF, breathe(3.5, head=1.6, hands=0), idly, blink(1.46, 2.7)), 3.5, 'loaf', 'loaf', loop=True, fps=10)
clip('lie-down', move(1.1, [
    (0, SIT), (0.16, dict(chest=(0, 59, 5), chest_p=66.0, head=(0, 122, 14), hpitch=-1.0, look=(3.0, -2.0), tail=(8, 47, 78, 140), tail_w=(75, 91, 104, 112))),
    (0.42, dict(yaw=32.0, hyaw=12.0, hip=(0, 34, -14), hip_p=26.0, chest=(0, 45, 18), chest_p=24.0, head=(-1, 98, 37), hpitch=3.0, look=(0.0, 0.0), tail=(5, 32, 50, 92), tail_w=(72, 100, 122, 136),
                fl=(11, 0, 42), fr=(-14, 0, 40), bl=(21, 0, 4), br=(-22, 0, 4), bl_w=18.0, br_w=18.0)),
    (0.70, but(LOAF, yaw=54.0, hip=(0, 30, -21), chest=(-3, 31, 18), head=(-5, 86, 40), hyaw=8.0, hpitch=2.0, fat=1.07, tail=(4, 27, 38, 62), tail_w=(70, 103, 132, 150))),
    (0.88, but(LOAF, chest=(-4, 37, 18), head=(-6, 97, 38), ear_l=5.0, ear_r=5.0)), (1.1, LOAF)],
    dict(fr=[(0.16, 0.38, 4), (0.52, 0.68, 3)], fl=[(0.22, 0.44, 4), (0.58, 0.74, 3)], bl=[(0.40, 0.62, 11)], br=[(0.48, 0.72, 11)]),
    lag=dict(tail=0.08, tail_w=0.10), over=blink(0.50, d=0.15), own=dict(fr=[(-1, 0.28, 0.12)], fl=[(-1, 0.34, 0.12)])), 1.1, 'sit', 'loaf')
clip('fall-asleep', move(2.1, [
    (0, LOAF), (0.35, dict(lid_l=0.45, lid_r=0.45)), (0.80, dict(head=(-9, 80, 40), hpitch=-4.0, hroll=4.0, hyaw=14.0, chest=(-5, 31, 18), lid_l=0.85, lid_r=0.85, ear_l=-10.0, ear_r=-10.0)),
    (0.93, dict(head=(-7, 87, 39), hpitch=2.0, hroll=1.0, hyaw=8.0, lid_l=0.25, lid_r=0.25, ear_l=6.0, ear_r=6.0)), (1.15, dict(lid_l=0.5, lid_r=0.5, ear_l=0.0, ear_r=0.0)),
    (1.45, dict(tail=(0, 15, 18, 34), tail_w=(67, 112, 158, 188), puff=0.86, hroll=4.0, lid_l=0.8, lid_r=0.8)), (1.75, but(NAP, head=(-10, 74, 40), fat=1.07, tail=(-6, 2, 0, 8), tail_w=(63, 119, 182, 217), ear_l=-28.0, ear_r=-22.0, ear_wl=26.0, ear_wr=20.0)), (2.1, NAP)],
    lag=dict(tail=0.10, tail_w=0.12)), 2.1, 'loaf', 'nap')
clip('loaf-up', move(0.85, [
    (0, LOAF), (0.10, dict(hip=(0, 30, -21), chest=(-4, 32, 17), head=(-5, 88, 37), look=(2.0, 1.0))),
    (0.34, dict(yaw=36.0, hyaw=2.0, hip=(0, 34, -14), hip_p=24.0, hip_w=0.0, chest=(0, 47, 16), chest_p=30.0, chest_w=0.0, belly=2.0, fat=1.0, head=(-2, 103, 33), look=(0.0, 0.0), tail=(2, 28, 46, 84), tail_w=(70, 98, 124, 140), puff=0.96,
                fl=(11, 0, 38), fr=(-13, 0, 36), bl=(21, 0, 4), br=(-22, 0, 4))),
    (0.54, dict(yaw=6.0, hyaw=0.0, hip=(0, 35, -6), hip_p=54.0, chest=(0, 65, 1), chest_p=76.0, head=(0, 133, 7), tail=(14, 52, 84, 150), tail_w=(62, 78, 92, 98), puff=1.03, belly=0.0)),
    (0.66, but(SIT, chest=(0, 59, 1), head=(0, 125, 9), tail=(12, 58, 90, 178), tail_w=(72, 80, 86, 88))), (0.85, SIT)],
    dict(fr=[(0.12, 0.28, 4), (0.38, 0.56, 6)], fl=[(0.16, 0.32, 4), (0.42, 0.60, 6)], bl=[(0.14, 0.36, 11), (0.44, 0.60, 8)], br=[(0.20, 0.44, 11), (0.48, 0.66, 8)]),
    lag=dict(tail=0.05, tail_w=0.06), over=blink(0.26, d=0.14), own=dict(fr=[(0.38, 9, 0.18)], fl=[(0.42, 9, 0.18)])), 0.85, 'loaf', 'sit')

# From all fours it lies down where it is, and gets up again, without sitting up on the way.
clip('flop', move(0.9, [
    (0, STAND), (0.10, dict(head=(0, 107, 56), hpitch=6.0, chest=(0, 50, 25), look=(2.0, -2.0))),
    (0.34, dict(yaw=78.0, hyaw=22.0, hpitch=1.0, chest=(-2, 38, 23), chest_p=5.0, chest_w=-4.0, head=(-3, 90, 48), look=(0.0, 0.0), hip=(0, 42, -23), hip_w=-3.0, tail=(24, 58, 92, 150), tail_w=(22, 34, 44, 52),
                fl=(10, 0, 44), fr=(-14, 0, 42))),
    (0.58, but(LOAF, yaw=63.0, hyaw=8.0, hpitch=2.0, hip=(0, 30, -22), chest=(-3, 31, 18), head=(-5, 86, 40), fat=1.07, tail=(8, 34, 50, 86), tail_w=(58, 88, 114, 132))),
    (0.72, but(LOAF, chest=(-4, 37, 18), head=(-6, 97, 38), hpitch=7.0, ear_l=5.0, ear_r=5.0)), (0.9, LOAF)],
    dict(fr=[(0.08, 0.24, 5)], fl=[(0.20, 0.36, 5)], br=[(0.32, 0.48, 7)], bl=[(0.40, 0.56, 7)]),
    lag=dict(tail=0.06, tail_w=0.08), over=blink(0.44, d=0.15)), 0.9, 'stand', 'loaf')
clip('get-up', move(0.75, [
    (0, LOAF), (0.10, dict(hip=(0, 30, -22), chest=(-4, 32, 18), head=(-6, 88, 39), hpitch=3.0, look=(2.0, 1.0))),
    (0.30, dict(yaw=72.0, hyaw=16.0, hpitch=7.0, chest=(-2, 46, 22), chest_p=8.0, chest_w=-3.0, head=(-3, 102, 48), look=(0.0, 0.0), hip=(0, 38, -23), hip_w=-4.0, tail=(16, 46, 74, 122), tail_w=(40, 62, 80, 92), puff=1.02)),
    (0.52, but(STAND, yaw=87.0, chest=(0, 50, 26), head=(0, 107, 57), hip=(0, 46, -24), tail=(36, 74, 120, 188), tail_w=(8, 14, 18, 22))), (0.75, STAND)],
    dict(fr=[(0.10, 0.26, 6)], fl=[(0.20, 0.36, 6)], bl=[(0.26, 0.42, 8)], br=[(0.34, 0.52, 8)]),
    lag=dict(tail=0.05, tail_w=0.07), over=blink(0.18, d=0.14)), 0.75, 'loaf', 'stand')

# --- the lookout: up it shoots, and stands like a sentry. The stillness between the snaps is the move -----------------------------------
LOOKOUT = but(SIT, hip=(0, 55, -4), hip_p=80.0, chest=(0, 97, 2), chest_p=86.0, belly=0.0, fat=0.90, head=(0, 157, 7), hpitch=6.0, fl=(9, 82, 30), fr=(-9, 82, 30), bl=(18, 0, 14), br=(-18, 0, 14), bl_w=24.0, br_w=24.0,
              tail=(-6, 30, 74, 156), tail_w=(68, 80, 86, 88), wide=1.08, ear_l=4.0, ear_r=4.0, ear_wl=-6.0, ear_wr=-6.0)
POSES['lookout'] = LOOKOUT


def look(yaw, **k):
    return dict(hyaw=float(yaw), look=(3.0 * yaw / 34, 0.0), head=(4.0 * yaw / 34, 157, 7), chest_w=5.0 * yaw / 34, hroll=2.0 * yaw / 34, ear_wl=-6.0 + yaw / 8, ear_wr=-6.0 - yaw / 8, **k)


clip('stand_lookout', move(3.0, [
    (0, SIT), (0.06, dict(hyaw=18.0, look=(4.0, 0.0), wide=1.10, ear_l=8.0, ear_r=8.0)),
    (0.14, dict(hip=(0, 31, -7), chest=(0, 55, 2), head=(1, 119, 9), hpitch=2.0, tail=(14, 58, 90, 176))),
    (0.28, but(LOOKOUT, hip=(0, 59, -4), chest=(0, 103, 2), head=(1, 164, 6), hyaw=22.0, hpitch=8.0, fat=0.88, tail=(8, 50, 88, 172), tail_w=(68, 78, 84, 86), ear_l=-10.0, ear_r=-10.0)),
    (0.42, but(LOOKOUT, **look(26))), (0.80, {}),
    (0.86, dict(look=(-5.0, 0.0))), (0.98, look(-33)), (1.62, {}),
    (1.68, dict(look=(5.0, 0.0))), (1.82, look(33)), (2.16, {}),
    (2.21, dict(look=(-2.0, 0.0))), (2.32, look(0)), (2.52, {}),
    (2.66, but(SIT, hip=(0, 31, -6), chest=(0, 56, 2), head=(0, 120, 10), hpitch=1.0, fat=1.05, tail=(24, 64, 96, 180))), (2.80, but(SIT, chest=(0, 63, 1), head=(0, 131, 7))), (3.0, SIT)],
    dict(bl=[(0.18, 0.28, 2), (2.55, 2.65, 2)], br=[(0.18, 0.28, 2), (2.55, 2.65, 2)]),
    lag=dict(tail=0.10, tail_w=0.10), own=HANDS, over=both(lambda t: dict(tail=(0, 0, -5 * bump(t, 1.1, 1.5), -26 * bump(t, 1.15, 1.6))), lambda t: dict(hpitch=2.0 * (bump(t, 2.34, 2.42) + bump(t, 2.44, 2.52))),
                                                               blink(2.68, d=0.16))), 3.0, 'sit', 'sit')

# --- telling you off: every bark is one jerk of the body, and the tail cracks from it ---------------------------------------------------------
BARKS = [(0.24, 0.9), (0.50, 0.8), (1.02, 1.25)]


def barking(t):
    out = {}
    for a, k in BARKS:
        j, j2 = k * bump(t, a, a + 0.16), (k > 1) * bump(t, a + 0.20, a + 0.34)
        q = lambda d, n=0.20: k * bump(t, a + d, a + d + n)
        out = both(lambda t, o=dict(out): o, lambda t: dict(
            chest=(0, 8 * j + 4 * j2, 5 * j), head=(0, 12 * j + 5 * j2, 9 * j), hpitch=12 * j + 5 * j2, mouth=0.75 * j + 0.4 * j2, hip=(0, 3 * j, 0), ear_l=-16 * j, ear_r=-16 * j, fl=(0, 6 * j, 4 * j), fr=(0, 6 * j, 4 * j),
            tail=(12 * q(0) , 14 * q(0.04) - 8 * q(0.16), 16 * q(0.08) - 14 * q(0.20), 34 * q(0.11, 0.17) - 40 * q(0.23, 0.22))))(t)
    return out


CROSS = but(SIT, chest=(0, 56, 9), chest_p=64.0, head=(0, 119, 24), hpitch=-3.0, brow=-2.5, lid_l=0.22, lid_r=0.22, ear_l=-20.0, ear_r=-20.0, tail=(-2, 34, 70, 108), tail_w=(76, 88, 94, 96), fl=(12, 42, 40), fr=(-12, 42, 40))
clip('chitter', move(1.8, [(0, SIT), (0.18, CROSS), (1.40, {}), (1.54, but(SIT, hpitch=13.0, head=(0, 132, 5), lid_l=1.0, lid_r=1.0, chest=(0, 62, 0))), (1.66, {}), (1.8, SIT)], over=barking, own=HANDS), 1.8, 'sit', 'sit')

# --- caught: one paw up, and only the tail speaks ------------------------------------------------------------------------------------------------
clip('freeze', move(1.0, [(0, STAND), (0.10, dict(hyaw=20.0, look=(-4.0, 0.0), wide=1.10, ear_l=12.0, ear_r=12.0)), (0.74, {}), (0.92, dict(hyaw=34.0, look=(2.0, 0.0), wide=1.0)), (1.0, STAND)],
                       dict(fr=[(0.02, 0.98, [(0.14, (-12, 17, 46), -38), (0.82, (-12, 17, 46), -38)])]), over=both(lambda t: flick(t, 0.06), lambda t: flick(t, 0.44, 0.8))), 1.0, 'stand', 'stand')

# --- a clean face: nose, both cheeks, then down over each ear ---------------------------------------------------------------------------------------


def washing(t):
    w = [0.0, 1.0, 0.0, -1.0][int(round(t * 20)) % 4] * hold(t, 0.34, 1.10, 0.08)
    return dict(fl=(0, 7 * w, 0), fr=(0, 7 * w, 0), hpitch=-3.0 * w, head=(0, -1.6 * w, 0))


SCRUB = but(SIT, chest=(0, 58, 6), head=(0, 119, 18), hpitch=-8.0, lid_l=1.0, lid_r=1.0, fl=(13, 88, 74), fr=(-13, 88, 74))
OVER = lambda s, **k: dict(hroll=-18.0 * s, head=(4 * s, 113, 18), **k)
clip('groom', move(3.3, [
    (0, SIT), (0.12, dict(look=(0.0, -4.0))), (0.34, SCRUB), (1.12, {}),
    (1.28, OVER(1, hpitch=-6.0, fl=(40, 106, 74), fr=(25, 89, 75), ear_l=24.0)), (1.44, OVER(1, hpitch=-13.0, fl=(30, 96, 76), fr=(12, 84, 78), ear_l=0.0)),
    (1.58, OVER(1, hpitch=-6.0, fl=(40, 106, 74), fr=(25, 89, 75), ear_l=24.0)), (1.74, OVER(1, hpitch=-13.0, fl=(30, 96, 76), fr=(12, 84, 78), ear_l=0.0)),
    (1.92, OVER(-1, hpitch=-6.0, fr=(-40, 106, 74), fl=(-25, 89, 75), ear_r=24.0)), (2.08, OVER(-1, hpitch=-13.0, fr=(-30, 96, 76), fl=(-12, 84, 78), ear_r=0.0)),
    (2.22, OVER(-1, hpitch=-6.0, fr=(-40, 106, 74), fl=(-25, 89, 75), ear_r=24.0)), (2.38, OVER(-1, hpitch=-13.0, fr=(-30, 96, 76), fl=(-12, 84, 78), ear_r=0.0)),
    (2.66, but(SIT, chest=(0, 60, 3), head=(0, 123, 13), hpitch=-1.0, lid_l=1.0, lid_r=1.0, fl=(13, 66, 58), fr=(-13, 66, 58))), (2.92, but(SIT, chest=(0, 63, 1), head=(0, 131, 7), hpitch=8.0)), (3.3, SIT)],
    lag=dict(tail=0.06), own=HANDS, over=washing), 3.3, 'sit', 'sit')

# --- the moves it shares with the rest of the cast ----------------------------------------------------------------------------------------------
clip('tail_swish', move(1.1, [(0, SIT), (0.20, dict(tail=(16, 66, 120, 194), tail_w=(56, 90, 106, 112))), (0.52, dict(tail=(4, 46, 98, 168), tail_w=(38, 52, 54, 54))), (0.78, dict(tail=(10, 57, 112, 186), tail_w=(52, 76, 90, 96))), (1.1, SIT)],
                          lag=dict(tail=0.05, tail_w=0.06), own=HANDS, over=lambda t: dict(hyaw=-7 * hold(t, 0.1, 0.9, 0.12), look=(-3 * hold(t, 0.05, 0.85, 0.1), 0.0))), 1.1, 'sit', 'sit')
HELD = but(SIT, y=26.0, hip=(0, 30, -4), hip_p=82.0, chest=(0, 72, 2), chest_p=88.0, fat=0.92, head=(0, 133, 8), hpitch=4.0, fl=(17, 56, 36), fr=(-17, 56, 36), bl=(14, -18, 14), br=(-14, -18, 14), bl_p=-52.0, br_p=-52.0, bl_w=8.0,
           br_w=8.0, tail=(-26, 10, 58, 124), tail_w=(66, 78, 84, 86), wide=1.12, ear_l=-8.0, ear_r=-8.0)
BALL = but(SIT, y=30.0, yaw=20.0, hip=(0, 30, -8), hip_p=66.0, chest=(0, 52, 2), chest_p=56.0, head=(0, 100, 24), hyaw=14.0, hpitch=-6.0, fat=1.04, fl=(17, 34, 40), fr=(-17, 34, 40), bl=(18, 10, 36), br=(-18, 10, 36), bl_p=60.0, br_p=60.0,
           tail=(2, 36, 74, 136), tail_w=(64, 78, 84, 86), wide=1.14, mouth=0.3, ear_l=-14.0, ear_r=-14.0)
ottsq_idles.add(CLIPS, POSES, SIT, HELD, BALL, q=0.88, ear=1.0, whip=flick, tail_in=0.09, face=SKULL[0])
HALFWAY = but(SIT, yaw=40.0, hyaw=30.0, hip=(0, 42, -14), hip_p=36.0, chest=(0, 64, 14), chest_p=50.0, head=(2, 124, 28))
ottsq_scenes.add(CLIPS, POSES, _model, STAND, SIT, HALFWAY, low=0.0, line=(114.0, 108.0), cheek=(124.0, -3.0), press=12.0, quick=True, small=dict(wash=91.0))
BOW = but(STAND, hip=(0, 53, -26), hip_p=-14.0, chest=(0, 30, 28), chest_p=-8.0, head=(0, 66, 62), hpitch=8.0, fl=(13, 0, 62), fr=(-13, 0, 54), tail=(66, 84, 104, 140))
TRAIL = but(STAND, hip=(0, 43, -14), hip_p=8.0, chest=(0, 58, 36), chest_p=18.0, head=(0, 116, 68), hpitch=16.0, fl=(13, 0, 30), fr=(-13, 0, 44), tail=(16, 44, 88, 150))
WALL = but(STAND, off=200.0, hip=(0, 42, 20), hip_p=84.0, chest=(0, 92, 18), chest_p=80.0, belly=0.0, fat=0.97, head=(0, 150, 0), hyaw=36.0, hpitch=10.0, fl=(15, 116, 58), fr=(-15, 100, 58), fl_p=90.0, fr_p=90.0,
           bl=(20, 20, 58), br=(-20, 34, 58), bl_p=90.0, br_p=90.0, bl_w=16.0, br_w=16.0, tail=(-66, -40, 10, 84), tail_w=(0, 0, 0, 0))
ottsq_floor.add(CLIPS, POSES, STAND, SIT, BALL, BOW, TRAIL, WALL, stretch=2.0, hop=0.8, climb_t=0.55, grab=44.0, lag=dict(tail=0.10, tail_w=0.12, ear_l=0.05, ear_r=0.05), tall=38.0, wall_in=56.0, wall_up=112.0, px=0.3225)


# --- bought moves: it dances with its tail, it glides like its flying cousins, it jumps for joy ---------------------------------------------
def pumping(t, p):
    """One arm flung out on each beat, the other down, and the eyes open on every other one."""
    s = ottsq_treats.snap(math.cos(TAU * (t - 0.01)))
    k = 0.5 + 0.5 * s
    x, y = p['chest'][0], p['chest'][1]
    arm = lambda sd, u: (x + sd * (14 + 51 * u), y - 13 + 33 * u, 38 - 6 * u + 10 * math.sin(math.pi * u))       # out past the cheek: on it, a paw is lost
    v = ottsq_treats.between(t, 0.5, 1.0, 0.13, 1.0)
    return dict(fl=arm(1, k), fr=arm(-1, 1 - k), lid_l=v, lid_r=v, hyaw=9 * s, look=(3.0 * s, 2.0))


def gliding(t):
    """Flat out on the air, tipping a little one way and the other as it steers; the tail follows, last."""
    w = lambda d, n=1: math.sin(TAU * n * t / 1.8 - d)
    return dict(lean=8 * w(0), hroll=-4 * w(0.2), hip=(0, 2 * w(0.6, 2), 0), chest=(0, 2 * w(0.2, 2), 0), head=(3 * w(0.1), 1.5 * w(0, 2), 0), fl=(0, 5 * w(0.3), 0), fr=(0, -5 * w(0.3), 0), bl=(0, 4 * w(0.7), 0), br=(0, -4 * w(0.7), 0),
                tail=(1 * w(0.9, 2), 3 * w(1.3, 2), 6 * w(1.8, 2), 10 * w(2.4, 2)), tail_w=(4 * w(0.9), 8 * w(1.3), 13 * w(1.8), 18 * w(2.3)), ear_l=3 * w(0.4, 2), ear_r=3 * w(0.7, 2))


SPREAD = but(SIT, yaw=60.0, hip=(0, 46, -26), hip_p=22.0, chest=(0, 72, 18), chest_p=30.0, fat=0.96, head=(0, 132, 46), hyaw=34.0, hpitch=12.0, fl=(21, 76, 74), fr=(-23, 64, 68), bl=(24, 18, -66), br=(-24, 14, -58), bl_p=-72.0, br_p=-72.0, bl_w=6.0, br_w=6.0,
             tail=(30, 28, 30, 48), tail_w=(0, 0, 0, 0), ear_l=-16.0, ear_r=-16.0, mouth=0.4)
ottsq_treats.add(CLIPS, POSES, SIT, SPREAD, gliding, dict(up=7.0, sway=7.0, dip=4.5, lean=-5.0, roll=6.0, tail_w=(-10, -16, -21, -26), tail=(3, 5, 0, -14), swing=(-14, -17, -16, -12)), pumping, bar=1.0, high=142.0, leap=163.0,
                 up=dict(fl=(67, 97, 30), fr=(-67, 97, 30)), clap=dict(fl=(8, 58, 44), fr=(-8, 58, 44)), wide=22.0, lag=LAG, fly_t=1.8, tail_up=(-10, -8, -6, -20), tail_down=(18, 12, 8, 0))


# --- something in its paws: the acorn is a picture of its own, laid at the record's `grip` with the paws (scene.over) on top ------------------------
PAWS = dict(fl=(17, 63, 47), fr=(-17, 63, 47))
NUT = but(SIT, chest=(0, 62, 2), head=(0, 129, 10), hpitch=-3.0, look=(0.0, -3.0), **PAWS)


def nutted(f, shown=lambda t: True, turn=lambda t: 0.0, tail=None):
    """The pose with an acorn between its paws while `shown`. tail(t) -> how far its right paw and the acorn are on the way into its tail:
    out past the hip, round it, and in; the acorn goes first and the paw after it."""
    round_ = lambda k, a, b, c: tuple((1 - k) ** 2 * u + 2 * k * (1 - k) * v + k * k * w for u, v, w in zip(a, b, c))

    def pose(t):
        p = f(t)
        a, b = p['fl'], p['fr']
        at = [(u + v) / 2 + w for u, v, w in zip(a, b, (0, 0, 7))]
        if tail:
            hand, nut = tail(t)
            at = round_(nut, at, (-72, 60, 40), (-66, 46, -52))
            p = dict(p, fr=round_(hand, b, (-32, 66, 36), (-54, 53 - 3 * wave(t, *(DIG if shown(9) else HIDE), 2), -3)))
        if not shown(t):
            return p
        return dict(p, nut=[round(float(v), 3) for v in at] + [float(turn(t)), -0.35 * (a[1] - b[1])])
    return pose


DIG, HIDE = (0.36, 0.58), (0.90, 1.10)                                   # rummaging about in there
POSES['nut'] = nutted(lambda t: NUT)(0)
ROOT = but(SIT, chest=(-7, 60, 0), chest_w=-28.0, head=(-10, 124, 7), hyaw=-30.0, hpitch=-7.0, look=(-3.0, -3.0), lean=-6.0, fl=(8, 60, 44), fr=(-14, 60, 44), tail=(7, 52, 88, 162), tail_w=(66, 72, 76, 76))
clip('acorn-take', nutted(move(0.9, [(0, SIT), (0.10, dict(look=(4.0, -1.0), wide=1.14, ear_l=10.0, ear_r=10.0)), (0.24, but(SIT, chest=(3, 60, 6), head=(8, 122, 16), hyaw=20.0, hpitch=-3.0, wide=1.16, look=(3.0, -2.0), fl=(32, 56, 50), fr=(0, 54, 54))),
                            (0.42, {}), (0.58, but(NUT, chest=(0, 66, -1), head=(0, 136, 6), hpitch=5.0, happy=1.0, lid_l=1.0, lid_r=1.0, fl=(17, 58, 42), fr=(-17, 58, 42), ear_l=-8.0, ear_r=-8.0, tail=(0, 46, 78, 162))),
                            (0.72, dict(lid_l=0.0, lid_r=0.0, happy=0.0)), (0.9, NUT)], lag=LAG, own=HANDS), lambda t: t > 0.41), 0.9, 'sit', 'nut', note='the giver lets go at 0.42')
_ease = lambda t, a, b: float(K.ease((t - a) / (b - a)))
clip('acorn-in', nutted(move(1.3, [(0, SIT), (0.12, dict(look=(-4.0, 0.0), wide=1.08, hyaw=-10.0)), (0.32, ROOT), (0.62, {}), (0.86, but(NUT, chest=(0, 66, -1), head=(0, 137, 6), hpitch=6.0, happy=1.0, lid_l=1.0, lid_r=1.0, fl=(17, 66, 44), fr=(-17, 66, 44), ear_l=-8.0, ear_r=-8.0, tail=(2, 46, 78, 150))),
                             (1.08, dict(lid_l=0.0, lid_r=0.0, happy=0.0)), (1.3, NUT)], lag=LAG, own=HANDS, over=lambda t: dict(tail=(0, 0, 4 * wave(t, 0.30, 0.60, 2), 9 * wave(t, 0.32, 0.64, 2)))),
                         lambda t: t > 0.40, tail=lambda t: (_ease(t, 0.14, 0.36) * (1 - _ease(t, 0.62, 0.88)), 1 - 0.42 * min(1, max(0, (t - 0.40) / 0.27)) - 0.58 * _ease(t, 0.63, 0.88))), 1.3, 'sit', 'nut')


def turning(t):
    """End over end in three pushes, one paw over the top and then the other, with a look at it between."""
    a, b, c = (hold(t, q, q + 0.24, 0.08) for q in (0.05, 0.42, 0.79))
    return dict(fl=(-3 * a - 3 * c, 11 * a + 11 * c, 4 * a + 4 * c), fr=(3 * b, 11 * b, 4 * b), hroll=5 * (a + c) - 5 * b, head=(0, 1.6 * (a + b + c), 0), ear_r=-14 * bump(t, 0.95, 1.13))


clip('acorn-turn', nutted(rest(NUT, turning), turn=lambda t: 120.0 * sum(float(K.ease((t - q) / 0.24)) for q in (0.05, 0.42, 0.79)) % 360), 1.2, 'nut', 'nut', loop=True)


def nibbling(t):
    """Five bites a second for most of it, the head bobbing down to it; then a stop, chewing, to see who is watching."""
    k, w = hold(t, 0.0, 1.0, 0.08, 0.10), math.sin(TAU * 5.0 * t)
    c = hold(t, 1.05, 1.62, 0.12)
    m = math.sin(TAU * 3.33 * (t - 1.05)) * c
    return dict(mouth=max(0.0, 0.40 * w * k, 0.22 * m), head=(0, -4.0 * k + 3.2 * w * k + 1.4 * m + 5 * c, 1.5 * k - 1.5 * c), hpitch=-4.0 * k + 3.0 * w * k + 8 * c + 1.4 * m, fl=(0, 4 * k - 0.8 * w * k, 0), fr=(0, 4 * k - 0.8 * w * k, 0),
                ear_l=5 * w * k, ear_r=5 * w * k, hyaw=17 * c, look=(2.0 * c, 3.0 * c), tail=(0, 0, 3 * c, 8 * c))


clip('acorn', nutted(rest(NUT, nibbling, blink(1.34))), 1.8, 'nut', 'nut', loop=True)
clip('acorn-out', nutted(move(1.6, [(0, NUT), (0.12, dict(look=(-5.0, 0.0), wide=1.08)), (0.26, dict(hyaw=-28.0, head=(-4, 131, 9))), (0.40, dict(look=(5.0, 0.0))), (0.54, dict(hyaw=28.0, head=(4, 131, 9))),
                            (0.80, ROOT), (1.10, {}), (1.30, but(SIT, chest=(0, 63, 0), head=(0, 131, 6), hpitch=11.0, look=(0.0, 5.0), tail=(4, 47, 78, 162))), (1.44, {}), (1.6, SIT)],
                      lag=LAG, own=HANDS, over=lambda t: dict(tail=(0, 0, 4 * wave(t, 0.86, 1.16, 2), 9 * wave(t, 0.88, 1.2, 2)))),
                        lambda t: t < 1.08, tail=lambda t: (_ease(t, 0.62, 0.88) * (1 - _ease(t, 1.12, 1.36)), 0.58 * _ease(t, 0.60, 0.84) + 0.42 * min(1, max(0, (t - 0.80) / 0.28)))), 1.6, 'nut', 'sit', note='the acorn is deep in its tail from 1.0')
ottsq_tools.evened(CLIPS, model)
ottsq_tools.faces(CLIPS, POSES)
REACH = ottsq_tools.reaches(CLIPS)
