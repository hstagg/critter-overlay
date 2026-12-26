"""The unicorn showing off, and off the floor: the prance, a hop, hello, a shake, tickled, held, thrown, landing, dizzy, on a wall,
celebrating, dancing, flying. Kept apart from unicorn_clips.py so that a change to one does not redraw the other.

Every jump has its crouch drawn in: the game must start its own lift at the time in the clip's `path`, not at its first frame.
"""
import math

import kit as K
from kit_act import act, add, blink, both, bump, hold, wave
from unicorn_clips import EARS, G, POSES, SPECIES, STEP, TAU, breathe, but, hoof, rest, seat
from unicorn_clips import clip as _clip
from unicorn_model import LOOKS, SIT, STAND, model  # noqa: F401  (kit_out reads LOOKS and model here)
from unicorn_poses import AIR, HELD, REAR, WALL

USES = ('unicorn_model', 'unicorn_poses', 'unicorn_clips', 'unicorn_play', 'kit_act', 'scene_parts', 'unicorn_r3')
POSES, CLIPS = dict(POSES), {}
JOY = dict(lid_l=1.0, lid_r=1.0, happy=1.0)
SAD = dict(lid_l=0.0, lid_r=0.0, happy=0.0)


def clip(name, pose, T, a=None, b=None, **k):
    _clip(name, pose, T, a, b, to=CLIPS, **k)


def feet(front, back, lag=4.0, fp=0.0, bp=0.0):
    """Front pair and back pair at (up, ahead), the near ones a little behind the far ones."""
    (fy, fz), (by, bz) = front, back
    return dict(fl=(12, fy, fz + lag), fr=(-12, fy * 0.9, fz - lag), bl=(13, by, bz - lag), br=(-13, by * 0.9, bz + lag), fl_p=fp, fr_p=fp * 0.94, bl_p=bp, br_p=bp * 0.94)


HOME = {k: STAND[k] for k in ('fl', 'fr', 'bl', 'br', 'fl_p', 'fr_p', 'bl_p', 'br_p')}
CROUCH = dict(hip=(0, 45, -29), hip_p=2.0, chest=(0, 50, 26), chest_p=2.0, head=(0, 116, 58), hpitch=-1.0, fat=1.04, ear_l=-12.0, ear_r=-12.0, tail=(22.0, 0.0))
LAUNCH = dict(hip=(0, 68, -22), hip_p=13.0, chest=(0, 78, 25), chest_p=15.0, head=(0, 151, 57), hpitch=9.0, fat=1.0, tail=(34.0, 0.0))
TUCK = dict(hip=(0, 62, -24), hip_p=4.0, chest=(0, 66, 23), chest_p=6.0, head=(0, 137, 54), hpitch=4.0, ear_l=-14.0, ear_r=-14.0)
REACH_ = dict(hip=(0, 66, -28), hip_p=-6.0, chest=(0, 61, 26), chest_p=-6.0, head=(0, 128, 62), hpitch=-3.0, tail=(50.0, 0.0))
HIT = dict(hip=(0, 47, -30), hip_p=-2.0, chest=(0, 47, 27), chest_p=-3.0, head=(0, 112, 60), hpitch=-4.0, fat=1.05, **HOME)
REBOUND = dict(hip=(0, 63, -27), hip_p=0.0, chest=(0, 65, 26), chest_p=1.0, head=(0, 139, 59), hpitch=8.0, fat=1.0, ear_l=8.0, ear_r=8.0, tail=(44.0, 0.0))


def leap(t0, high):
    """Off the floor at t0, `high` units up, under the game's own gravity: (path, the time in the air)."""
    v = math.sqrt(2 * G * high)
    air = 2 * v / G
    return (lambda t: (0.0, v * min(max(t - t0, 0.0), air) - G * min(max(t - t0, 0.0), air) ** 2 / 2)), air


def leaping(t0, A, up=TUCK, top=None):
    """The keys of a jump, from the crouch to the rebound."""
    top = top or dict(up, **feet((34, 34), (22, -12), fp=-62.0, bp=-44.0))
    return [(t0 - 0.09, dict(CROUCH)), (t0, dict(LAUNCH, **feet((4, 36), (0, -35.5), lag=4.5, fp=-24.0))), (t0 + 0.04, feet((12, 38), (4, -40), fp=-40.0, bp=-34.0)), (t0 + 0.42 * A, top),
            (t0 + 0.80 * A, dict(REACH_, **feet((12, 44), (18, -44), fp=-12.0, bp=-52.0))), (t0 + A, dict(REACH_, hip=(0, 60, -28), chest=(0, 57, 26), **HOME)), (t0 + A + 0.07, dict(HIT)), (t0 + A + 0.24, dict(REBOUND))]


p1, A1 = leap(0.28, 90)
clip('hop', seat([(0, STAND), (0.05, dict(ear_l=14.0, ear_r=14.0, wide=1.08))] + leaping(0.28, A1, top=dict(TUCK, mouth=0.5, **JOY, **feet((34, 34), (22, -12), fp=-62.0, bp=-44.0)))[:-1] + [
    (0.28 + A1 + 0.18, dict(mouth=0.4)), (0.28 + A1 + 0.28, dict(REBOUND, lid_l=0.0, lid_r=0.0, happy=0.0, mouth=0.0)), (1.12, STAND)]), 1.12, 'stand', 'stand', fps=30, path=p1)

p2, A2 = leap(0.36, 60)
TOSS = (1.04, 1.52)


def paws(t):
    """One foreleg reaches out, touches down and drags back; the head tosses once, up and round."""
    a, b = TOSS
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    k = hold(t, a, b, 0.12)
    return dict(head=(5 * k * math.sin(TAU * u), 0, 0), hroll=11 * k * math.sin(TAU * u), lock=(16 * k * math.sin(TAU * (u - 0.12)), 5 * k))


clip('hello', act(2.8, [(0, STAND), (0.10, dict(ear_l=18.0, ear_r=18.0, wide=1.1, hyaw=26.0, head=(0, 138, 59)))] + leaping(0.36, A2)[:-1] + [
    (0.36 + A2 + 0.24, dict(REBOUND, hyaw=24.0)), (TOSS[0], dict(head=(0, 126, 62), hpitch=-12.0, **JOY)), (1.28, dict(head=(0, 146, 52), hpitch=22.0, mouth=0.5)), (TOSS[1], but(STAND, hyaw=26.0, hip=(0, 60, -31), chest=(0, 64, 22), chest_p=4.0, head=(0, 139, 53), hpitch=7.0, mouth=0.2, **JOY)),
    (1.72, dict(hroll=8.0)), (2.24, dict(hyaw=26.0)), (2.42, dict(hroll=0.0, head=(0, 131, 61), hpitch=1.0, hip=(0, 60, -28), chest=(0, 61, 26), chest_p=0.0)), (2.54, {}), (2.8, STAND)],
    {**{f: [(0.36, 0.36 + A2, [(0.36 + 0.45 * A2, (q[0], 26 if f[0] == 'f' else 17, q[2] + (0 if f[0] == 'f' else 16)), -52), (0.36 + 0.8 * A2, (q[0], 9, q[2] + (6 if f[0] == 'f' else -5)), -16)])] for f, q in ((f, STAND[f]) for f in ('fl', 'bl', 'br'))},
     'fr': [(0.36, 0.36 + A2, [(0.36 + 0.45 * A2, (-12, 23, 29), -52), (0.36 + 0.8 * A2, (-12, 8, 35), -16)]),
            (1.50, 2.58, [(1.68, (-14, 36, 56), -62), (1.86, (-17, 54, 74), -26), (2.02, (-16, 42, 66), -50), (2.18, (-17, 54, 74), -26), (2.32, (-15, 38, 60), -56), (2.45, (-13, 16, 44), -44)])]},      # one foreleg up, and two waves of it
    path=p2, lag=EARS, over=both(paws, lambda t: dict(mouth=0.14 * hold(t, 1.16, 1.5, 0.08) * math.sin(TAU * 9 * t)))), 2.8, 'stand', 'stand', fps=30, path=p2)

# --- the prance: its own move. It gathers itself, rises, strikes the air, and comes down as if it were nothing ----------------------------------------
LEV = but(REAR, yaw=78.0)
strokes = [(0.66, (13, 62, 46), -66), (0.80, (13, 88, 57), -30), (0.96, (13, 74, 42), -78), (1.12, (13, 90, 59), -26), (1.28, (13, 72, 42), -74), (1.42, (13, 40, 50), -34)]
far = [(0.78, (13, 64, 42), -72), (0.93, (13, 86, 56), -34), (1.08, (13, 74, 42), -78), (1.23, (13, 84, 55), -34), (1.36, (13, 58, 38), -72), (1.46, (13, 34, 38), -56), (1.53, (13, 12, 40), -26)]      # under its chest on the way down, not out from its chin
clip('prance', act(2.8, [
    (0, STAND), (0.20, dict(hip=(0, 60, -27), chest=(0, 57, 27), chest_p=-3.0, head=(0, 119, 64), hpitch=-5.0, tail=(24.0, 0.0), ear_l=10.0, ear_r=10.0)),
    (0.42, dict(yaw=84.0, hip=(0, 46, -26), hip_p=10.0, chest=(0, 58, 21), chest_p=12.0, head=(0, 126, 52), hpitch=-2.0, tail=(30.0, 0.0), bl=(15, 0, -24), br=(-15, 0, -15))),
    (0.50, dict(yaw=83.0, hip=(0, 44, -26), hip_p=13.0, chest=(0, 58, 20), chest_p=16.0, head=(0, 130, 47), hpitch=3.0)),               # wound up, down on its hocks
    (0.64, dict(yaw=80.0, hip=(0, 50, -26), hip_p=33.0, chest=(0, 82, 13), chest_p=39.0, head=(0, 158, 20), hpitch=16.0, tail=(40.0, 0.0))), (0.84, dict(LEV, hip_p=44.0, chest_p=50.0, chest=(0, 88, 9), head=(0, 164, 8), hpitch=8.0, **JOY)),
    (1.00, dict(LEV, chest=(0, 87, 10), head=(0, 164, 4), hpitch=24.0, hyaw=30.0, **JOY)), (1.18, dict(LEV, hip_p=39.0, chest_p=44.0, chest=(0, 84, 13), head=(0, 157, 16), hpitch=4.0, **JOY)), (1.30, dict(LEV, head=(0, 159, 13), hpitch=8.0, **JOY)),      # the head tossed up, and down again
    (1.52, but(STAND, yaw=86.0, hip=(0, 53, -26), hip_p=14.0, chest=(0, 68, 22), chest_p=16.0, head=(0, 138, 48), hpitch=2.0, bl=LEV['bl'], br=LEV['br'])),
    (1.66, but(STAND, hip=(0, 57, -28), hip_p=-6.0, chest=(0, 50, 27), chest_p=-8.0, head=(0, 114, 64), hpitch=-7.0, tail=(58.0, 0.0), fat=1.03)),
    (1.80, but(STAND, hip=(0, 68, -28), hip_p=-7.0, chest=(0, 60, 27), chest_p=-5.0, head=(0, 131, 62), hpitch=2.0, tail=(52.0, 0.0))), (1.94, but(STAND, hip=(0, 59, -27), head=(0, 126, 64), hpitch=-6.0)),
    (2.10, but(STAND, hip=(0, 60, -27.5), chest=(0, 63, 25), head=(1, 143, 51), hpitch=17.0, hyaw=24.0, hroll=-7.0, mouth=0.22)), (2.20, dict(head=(1, 141, 52), hpitch=15.0)),      # a toss: back, over the top, down past where it stands
    (2.36, but(STAND, head=(0, 128, 62), hpitch=-4.0)), (2.50, but(STAND, head=(0, 134.5, 59), hpitch=5.5)), (2.8, STAND)],
    dict(br=[(0.16, 0.34, 7), (1.66, 1.86, 6)], bl=[(0.26, 0.42, 7), (1.66, 1.86, 6)],
         fr=[(0.48, 1.58, [(t - 0.0, (-13, y, z), p) for t, (x, y, z), p in strokes])], fl=[(0.51, 1.62, far)]),
    lag=EARS, over=both(blink(2.13, d=0.26), lambda t: dict(hip=(0, 1.2 * wave(t, 0.84, 1.36, 2), 0), mane=(9 * wave(t, 0.8, 1.5, 1.5), 0), lock=(0, 8 * bump(t, 1.98, 2.3))))), 2.8, 'stand', 'stand', fps=30)


def rattled(t, T=1.7):
    """Four times a second, from the nose back: head, then shoulders, then rump, then tail; and it dies away the same way."""
    s = lambda a, b, d: hold(t, a, b, 0.10, 0.34) * math.sin(TAU * 4 * t - d)
    h, c, r = s(0.18, 1.10, 0.0), s(0.26, 1.22, 1.6), s(0.36, 1.34, 3.0)
    return dict(hroll=24 * h, head=(6 * h + 3 * c, 0, 0), chest_w=8 * c, chest=(5 * c, -1.2 * abs(c), 0), hip_w=8 * r, hip=(5.5 * r, -1.2 * abs(r), 0), lean=3.5 * c,
                ear_wl=22 * abs(s(0.18, 1.10, 0.8)), ear_wr=22 * abs(s(0.18, 1.10, 0.8)), tside=tuple((3 + 2.2 * i) * s(0.44, 1.40, 4.4 + 0.3 * i) for i in range(9)))


_BRACED = dict(yaw=66.0, hyaw=11.0, fl=(17, 0, 38), fr=(-17, 0, 30), bl=(19, 0, -40), br=(-19, 0, -31))
clip('shake_off', act(1.9, [(0, STAND), (0.20, dict(_BRACED, head=(0, 118, 60), hpitch=-8.0, hip=(0, 56, -27), chest=(0, 55, 26), **JOY)), (1.24, {}), (1.46, dict(head=(0, 141, 57), hpitch=12.0, ear_l=14.0, ear_r=14.0, hip=(0, 62, -27), chest=(0, 63, 26))), (1.62, but(STAND, head=(0, 133, 60)))
                            , (1.9, STAND)], dict(fl=[(0.04, 0.18, 6), (1.42, 1.56, 6)], fr=[(0.10, 0.22, 6), (1.54, 1.68, 6)], br=[(0.02, 0.16, 5), (1.36, 1.50, 5)], bl=[(0.08, 0.22, 5), (1.48, 1.62, 5)]), over=rattled, lag=EARS), 1.9, 'stand', 'stand', fps=30)

# --- rubbed: it stretches its neck and wobbles its lip, the way a horse does when you find the spot --------------------------------------------------------
T0 = but(SIT, chest=(0, 66, 16), head=(0, 124, 40), hpitch=10.0, mouth=0.5, ear_wl=14.0, ear_wr=14.0, ear_l=-10.0, ear_r=-10.0, **JOY)


def giggle(t, T=0.64):
    a = TAU * t / T
    s, c = math.sin(a), math.cos(a)
    d = 0.5 - 0.5 * math.cos(2 * a)
    return dict(lean=9 * c - 9, hroll=-13 * c + 13, head=(4 * c - 4, -5 * d, 0), chest=(-7 * s, -6 * d, 0), chest_w=14 * s, hip=(6 * s, -2.5 * d, 0), hip_w=-11 * s, tside=tuple(0.9 * i * s for i in range(9)), mouth=0.42 * d, tongue=0.5 * d, fl=(0, 10 * max(0.0, s) ** 1.5, 5 * max(0.0, s)), fr=(0, 10 * max(0.0, -s) ** 1.5, 5 * max(0.0, -s)),
                fl_p=-38 * max(0.0, s), fr_p=-38 * max(0.0, -s), ear_wl=8 * c - 8, ear_wr=-8 * c + 8, tail=(0, 7 * d))


START = but(T0, lean=8.0, hroll=-13.0, head=(4, 124, 40))
POSES['tickled'] = START
clip('tickle-in', seat([(0, SIT), (0.10, dict(ear_l=-16.0, ear_r=-16.0, head=(0, 138, 29), wide=1.12)), (0.28, dict(START, chest=(0, 64, 16), head=(5, 119, 41)))
                        , (0.4, START)]), 0.4, 'sit', 'tickled', fps=30)
clip('tickle', lambda t: add(dict(START), giggle(t)), 0.64, 'tickled', 'tickled', loop=True, fps=30, still=True)
clip('tickle-out', seat([(0, START), (0.16, dict(lean=0.0, hroll=0.0, head=(0, 126, 38), mouth=0.2)), (0.30, dict(chest=(0, 64, 16), head=(0, 121, 40), mouth=0.6)), (0.46, dict(chest=(0, 69, 14), head=(0, 132, 35), mouth=0.1)),
                         (0.66, but(SIT, hpitch=12.0, ear_l=16.0, ear_r=16.0, look=(0.0, 3.0))), (0.95, SIT)]), 0.95, 'tickled', 'sit', fps=15, fast=[(0, 0.66)])

# --- picked up, held, let go ----------------------------------------------------------------------------------------------------------------------------------
clip('pickup', seat([(0, SIT), (0.12, dict(hip=(0, 39, -24), chest=(0, 79, 12), chest_p=50.0, head=(0, 151, 28), hpitch=0.0, wide=1.18, ear_l=-22.0, ear_r=-22.0)),      # its head goes first
                     (0.26, but(HELD, yaw=5.0, y=6.0, hip=(0, 47, -20), chest=(0, 91, 11), head=(0, 160, 31), wide=1.20, mouth=0.28, floor=0.8, tail=(-14.0, 16.0), ear_l=-26.0, ear_r=-26.0, fl=(13, 16, 32), fr=(-13, 12, 30), bl=(32, -5, 6), br=(-32, -5, 6), fl_p=-26.0, fr_p=-32.0, bl_p=-8.0, br_p=-8.0)),      # its forelegs leave the floor, and then its hind ones
                     (0.42, but(HELD, yaw=30.0, y=54.0, mouth=0.28, hip=(0, 46, -17), chest=(0, 89, 12), head=(0, 155, 33), wide=1.20, ear_l=-24.0, ear_r=-24.0, bl=(14, -30, -8), br=(-14, -34, -14), bl_p=-44.0, br_p=-48.0)), (0.60, but(HELD, yaw=47.0, y=47.0, wide=1.16, mouth=0.2, ear_l=-18.0, ear_r=-18.0)), (0.80, HELD)],
                    lag=dict(EARS, tail=0.05)), 0.80, 'sit', 'held', fps=30)


def dangling(t, T=1.6):
    """It hangs from the scruff and swings: its rump, then its legs, each in its own time, then its tail."""
    q = lambda late: math.sin(TAU * t / T - late) + math.sin(late)
    a, rump, legs, toes = q(0.0), q(0.4), q(0.8), q(1.2)
    k = q(2.4)
    return dict(lean=6.5 * a, hip=(8 * rump, 0, 0), hip_w=8 * rump, fl=(4 * rump, 2 * k, 4 * legs), fr=(4 * rump, -2 * k, -4 * legs), bl=(14 * legs, 2 * k, 6 * toes), br=(14 * legs, -2 * k, -6 * toes),
                fl_p=7 * toes, fr_p=-7 * toes, bl_p=8 * toes, br_p=-8 * toes, hroll=-2 * a, hyaw=4 * a, mane=(0.0, 5 * rump), tside=tuple(1.5 * i * q(1.0 + 0.2 * i) for i in range(9)))


clip('held', rest(HELD, dangling, blink(1.0)), 1.6, 'held', 'held', loop=True, fps=15, still=True)
mix = lambda a, b, w: {k: tuple(x + (y - x) * w for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * w for k in b if isinstance(b[k], (int, float, tuple)) and k in a}
clip('let-go', seat([(0, HELD), (0.10, dict(ear_l=-22.0, ear_r=-22.0, wide=1.18, mouth=0.2)), (0.20, dict(mix(HELD, AIR, 0.32), wide=1.14, tail=(8.0, 4.0), loft=0.2, floor=0.8)), (0.30, dict(mix(HELD, AIR, 0.66), tail=(36.0, 6.0), loft=0.5, floor=0.9)), (0.40, AIR)]), 0.40, 'held', 'air', fps=30)      # it gathers itself evenly: folded up at a stroke, it would seem to hang in the air
clip('put-down', seat([(0, HELD), (0.16, but(HELD, yaw=30.0, y=6.0, hip=(0, 48, -20), hip_p=40.0, chest=(0, 84, 13), chest_p=42.0, head=(0, 150, 34), look=(0.0, -2.5), floor=0.88, tail=(-14.0, 6.0), fl=(12, 5, 34), fr=(-12, 4, 33), bl=(32, -4, 4), br=(-32, -4, 4), fl_p=-12.0, fr_p=-16.0, bl_p=-6.0, br_p=-6.0)),      # its hooves find the floor
                       (0.28, but(SIT, tail=(2.0, 20.0), hip=(0, 32, -26), hip_p=31.0, chest=(0, 60, 16), chest_p=32.0, head=(0, 122, 39), hpitch=1.0, lid_l=1.0, lid_r=1.0, fat=1.06)), (0.36, dict(head=(0, 114, 41), hpitch=-6.0, ear_l=-10.0, ear_r=-10.0, tail=(6.0, 32.0))),
                       (0.54, but(SIT, chest=(0, 72, 13), head=(0, 139, 31), hpitch=11.0, ear_l=8.0, ear_r=8.0, tail=(-4.0, 50.0))), (0.86, SIT)]), 0.86, 'held', 'sit', fps=30)


def tumbling(t, T=0.8):
    a = TAU * t / T
    s, c = math.sin(a), 1 - math.cos(a)
    flut = lambda i: math.sin(2 * a - 0.5 * i) + math.sin(0.5 * i)
    return dict(fl=(0, 9 * s, 4 * c), fr=(0, -9 * s, 4 * c), bl=(0, -9 * s, -4 * c), br=(0, 9 * s, -4 * c), fl_p=16 * s, fr_p=-16 * s, bl_p=-14 * s, br_p=14 * s, tlag=tuple(1.1 * i * flut(i) for i in range(9)), loft=0.05 * math.sin(2 * a), head=(0, 0.8 * c, 0), ear_l=4 * c, ear_r=5 * c, tail=(5 * s, 0), tside=tuple(1.4 * i * math.sin(a) for i in range(9)))


clip('air', rest(AIR, tumbling), 0.8, 'air', 'air', loop=True, fps=30, still=True)
WIDE = dict(fl=(19, 0, 41), fr=(-19, 0, 32), bl=(20, 0, -43), br=(-20, 0, -34))
clip('land', act(1.15, [(0, AIR), (0.033, but(AIR, yaw=62.0, y=0.0, hip=(0, 58, -28), hip_p=-4.0, chest=(0, 60, 26), chest_p=0.0, head=(0, 127, 58), **WIDE)),      # its legs reach down and find it; its hair is still in the air
                        (0.067, dict(yaw=68.0, hip=(0, 49, -29), chest=(0, 50, 26), head=(0, 112, 59))), (0.10, dict(yaw=74.0, hip=(0, 42, -30), chest=(0, 42, 27), head=(0, 103, 60))),      # and it goes on down into them
                        (0.17, dict(yaw=80.0, hip=(0, 38, -30), hip_p=0.0, chest=(0, 38, 27), chest_p=-3.0, head=(0, 97, 60), hyaw=30.0, hpitch=-6.0, fat=1.07, mouth=0.0, lid_l=1.0, lid_r=1.0, loft=0.5, tail=(74.0, 6.0), tlag=tuple(0.7 * v for v in AIR['tlag']))), (0.25, dict(loft=0.05, head=(0, 97, 60), tail=(60.0, 3.0), tlag=tuple(0.35 * v for v in AIR['tlag']))),
                        (0.36, dict(loft=-0.12, bounce=(0.14,), tail=(36.0, 0.0), tlag=(0.0,) * 9, hip=(0, 50, -28), chest=(0, 51, 27), head=(0, 117, 59))), (0.48, but(STAND, hip=(0, 65, -27), chest=(0, 67, 26), head=(0, 143, 57), hpitch=11.0, tail=(46.0, 0.0), **WIDE)),
                        (0.70, but(STAND, hip=(0, 58.5, -27), chest=(0, 60, 26), head=(0, 130, 61))), (0.82, dict(hip=(0, 61, -27), hyaw=30.0)), (1.15, STAND)],
                 dict(fr=[(0.0, 0.033, 0), (0.54, 0.70, 6)], fl=[(0.0, 0.033, 0), (0.62, 0.78, 6)], br=[(0.0, 0.033, 0), (0.70, 0.86, 5)], bl=[(0.0, 0.033, 0), (0.78, 0.94, 5)]),
                 lag=EARS), 1.15, 'air', 'stand', fps=30)

# --- dizzy: the first steps of a foal ---------------------------------------------------------------------------------------------------------------------------
SPLAY = but(STAND, yaw=62.0, hyaw=12.0, hip=(0, 53, -26), chest=(0, 53, 24), head=(0, 120, 56), hpitch=0.0, fl=(27, 0, 44), fr=(-27, 0, 32), bl=(26, 0, -40), br=(-28, 0, -28), fl_w=12.0, fr_w=12.0, bl_w=12.0, br_w=12.0, dizzy=1.0, ear_wl=26.0, ear_wr=-6.0, ear_l=-10.0, tail=(20.0, 0.0), mouth=0.2)


def reeling(t):
    e, k = hold(t, 0.24, 2.3, 0.3), 1 - 0.3 * t / 2.3
    a = TAU * (t - 0.24) / 1.26
    return dict(hroll=12 * k * e * math.sin(a), head=(9 * k * e * math.sin(a), 6 * k * e * math.cos(a), 0), hpitch=5 * k * e * math.cos(a), lean=-5 * k * e * math.sin(a - 0.75), chest=(-4 * k * e * math.sin(a - 0.75), -3 * k * e * max(0.0, math.sin(a)), 0),
                hip=(3 * k * e * math.sin(a - 1.2), -3 * k * e * max(0.0, -math.sin(a)), 0), spin=360 * min(t, 2.34) / 0.8 if 0.04 < t < 2.36 else 0.0, ear_wl=12 * e * math.sin(a - 0.8), ear_wr=-12 * e * math.sin(a - 0.8))


clip('dizzy', act(3.3, [(0, STAND), (0.14, dict(head=(5, 131, 59), hroll=8.0, ear_l=-8.0, mouth=0.1)), (0.20, dict(lid_l=1.0, lid_r=1.0)), (0.23, dict(dizzy=1.0)), (0.27, {}), (0.36, SPLAY), (2.28, {}), (2.34, dict(lid_l=1.0, lid_r=1.0)), (2.38, dict(dizzy=0.0)), (2.44, dict(dizzy=0.0, lid_l=1.0, lid_r=1.0, ear_wl=0.0, ear_wr=0.0, ear_l=0.0, mouth=0.0, head=(0, 124, 58))), (2.78, but(STAND, head=(0, 128, 60), lid_l=0.9, lid_r=0.9)), (2.96, dict(wide=1.06, lid_l=0.0, lid_r=0.0, head=(0, 138, 58), hpitch=8.0, ear_l=12.0, ear_r=12.0)), (3.3, STAND)],
                  dict(fr=[(0.04, 0.18, 7), (2.34, 2.50, 6)], bl=[(0.10, 0.26, 6), (2.42, 2.58, 6)], fl=[(0.18, 0.34, 7), (2.50, 2.66, 6)], br=[(0.24, 0.38, 6), (2.58, 2.74, 6)]), lag=EARS,
                  over=both(reeling, lambda t: dict(hroll=12 * wave(t, 2.40, 2.88, 2.4, 0.2), head=(3 * wave(t, 2.40, 2.88, 2.4, 0.2), 0, 0)))), 3.3, 'stand', 'stand', fps=30)

# --- up the wall, by diagonals, as if it were level ground --------------------------------------------------------------------------------------------------------
CLIMB_T, GAIN = 1.0, 66.0
_bt = lambda f, a, b: float(K.ease((f - a) / (b - a)))
_out = lambda f, a, b: math.sin(math.pi * min(1.0, max(0.0, (f - a) / (b - a))))


def climb(t, down=False):
    f = (-t if down else t) / CLIMB_T % 1.0
    p = dict(WALL)
    Y = GAIN / 2 * (_bt(f, 0.14, 0.46) + _bt(f, 0.64, 0.96))
    for n, a in (('fr', 0.0), ('bl', 0.04), ('fl', 0.50), ('br', 0.54)):
        x, y, z = WALL[n]
        o = _out(f, a, a + 0.26)
        p[n] = (x, y + GAIN * _bt(f, a, a + 0.26) - Y, z - (10 if n[0] == 'f' else 13) * o)
        p[n + '_p'] = 90 - 44 * o
    pull = _out(f, 0.14, 0.46) + _out(f, 0.64, 0.96)
    r, sag = math.sin(TAU * (f - 0.08)), _out(f, 0.06, 0.18) + _out(f, 0.56, 0.68)      # it sinks a little on to its hocks before each pull
    look = _out(f, 0.0, 0.26) + _out(f, 0.50, 0.76)                       # and looks up at the hoof that is reaching
    p['chest'], p['hip'] = (1.5 * r, WALL['chest'][1] + 3.5 * pull - 4 * sag, WALL['chest'][2] + 2 * pull), (-1.5 * r, WALL['hip'][1] - 2 * pull - 4 * sag, WALL['hip'][2] + 1.5 * pull)
    p['chest_w'], p['hip_w'], p['lean'] = 4 * r, -4 * r, 0.0
    p['head'] = (2 * r, WALL['head'][1] + 2.5 * pull - 3 * sag, WALL['head'][2] - 4 * look)
    p['hyaw'], p['hpitch'], p['hroll'] = WALL['hyaw'] - (6 if down else 0), WALL['hpitch'] + 2 * pull + (10 * look if not down else -16), 3 * r
    p['look'], p['mane'] = (0.0, -2.5 * look if down else 1.5 + 2.5 * look), (26.0 + 6 * pull, 0.0)
    p['tail'], p['twinkle'] = (14.0, 9 * math.sin(TAU * (f - 0.2))), f
    return p


def rise(t):
    f = t / CLIMB_T
    n = math.floor(f + 1e-9)
    f -= n
    return GAIN * n + GAIN / 2 * (_bt(f, 0.14, 0.46) + _bt(f, 0.64, 0.96))


POSES['wall-up'], POSES['wall-down'] = climb(0), climb(0, True)
clip('climb', climb, CLIMB_T, 'wall-up', 'wall-up', loop=True, fps=30, still=True, path=lambda t: (0, rise(t)), note='hooves 62 units ahead of the origin: that is where the wall is')
clip('climb-down', lambda t: climb(t, True), CLIMB_T, 'wall-down', 'wall-down', loop=True, fps=30, still=True, path=lambda t: (0, rise(CLIMB_T - t) - GAIN))
TO_WALL, SPRING = 66.0, 60.0                                            # it starts with its nose at the wall, so it rears and steps in under itself; then it springs, or its tail would hang through the floor
_on = lambda t: (TO_WALL * float(K.ease(min(1.0, max(0.0, (t - 0.20) / 0.60)))), SPRING * float(K.ease(min(1.0, max(0.0, (t - 0.90) / 0.24)))))
clip('wall-on', act(1.40, [(0, STAND), (0.20, dict(hip=(0, 52, -26), hip_p=10.0, chest=(0, 63, 18), chest_p=12.0, head=(0, 133, 46), hpitch=8.0, tail=(30.0, 0.0))),
                           (0.52, dict(hip=(0, 50, -14), hip_p=48.0, chest=(0, 92, 8), chest_p=54.0, head=(0, 163, 8), hpitch=10.0, fl=(12, 84, 46), fr=(-12, 72, 46), fl_p=-10.0, fr_p=-20.0, bl=(13, 0, -18), br=(-13, 0, 2))),
                           (0.80, dict(hip=(0, 50, 0), hip_p=72.0, chest=(0, 102, 7), chest_p=74.0, head=(0, 169, -2), fl=(12, 118, 62), fr=(-12, 100, 62), fl_p=90.0, fr_p=90.0, br=(-13, 0, 12), bl=(13, 0, 8))),
                           (0.92, dict(hip=(0, 43, 0), chest=(0, 94, 8), head=(0, 160, -1), hpitch=14.0, tail=(10.0, 0.0))), (1.06, but(POSES['wall-up'], hip=(0, 55, 2), chest=(0, 106, 6), head=(0, 173, -7), tail=(-14.0, 0.0), floor=0.8)), (1.20, dict(tail=(-30.0, 0.0), floor=0.45)), (1.40, POSES['wall-up'])],
                     dict(fr=[(0.18, 0.50, [(0.34, (-12, 62, 44), -20)]), (0.62, 0.80, 4), (0.94, 1.10, 3)], fl=[(0.24, 0.52, [(0.40, (12, 72, 46), -10)]), (0.60, 0.78, 4), (0.92, 1.06, 3)],
                          br=[(0.28, 0.48, 9), (0.96, 1.14, [(1.06, (-13, 12, 42), 60)])], bl=[(0.44, 0.66, 9), (0.98, 1.20, [(1.08, (13, 2, 36), 50)])]), path=_on, lag=EARS), 1.40, 'stand', 'wall-up', fps=30, path=_on)
_off = lambda t: (-104.0 * float(K.ease(min(1.0, max(0.0, (t - 0.12) / 0.40)))), -750.0 * max(0.0, t - 0.28) ** 2)      # it falls from the moment its feet let go; it pushes off, so it falls clear of the wall and lands clear of it, flying curls and all
clip('wall-off', seat([(0, POSES['wall-up']), (0.14, dict(hip=(0, 47, 10), chest=(0, 98, 10), head=(0, 163, -4), hpitch=-4.0)), (0.30, dict(yaw=70.0, y=14.0, hip=(0, 50, -6), hip_p=50.0, chest=(0, 86, 8), chest_p=54.0, head=(0, 148, 10), wide=1.14, ear_l=-16.0, ear_r=-16.0, **feet((70, 44), (14, 24), fp=0.0, bp=20.0))), (0.56, AIR)]), 0.56, 'wall-up', 'air', fps=30, path=_off)

# --- celebrating: the capriole, a leap with the hind legs flung out behind at the top -------------------------------------------------------------------------------------
p3, A3 = leap(0.36, 170)
KICK = dict(TUCK, hip=(0, 72, -20), hip_p=-9.0, chest=(0, 66, 26), chest_p=3.0, head=(0, 137, 56), hpitch=6.0, fl=(12, 38, 38), fr=(-12, 34, 32), fl_p=-72.0, fr_p=-70.0, bl=(13, 58, -66), br=(-13, 54, -62), bl_p=-84.0, br_p=-84.0, tail=(58.0, 0.0), mouth=0.6, **JOY)
top = leaping(0.36, A3)
keys = [(0, STAND), (0.12, dict(hpitch=16.0, head=(0, 138, 57), wide=1.14, ear_l=18.0, ear_r=18.0))] + top[:3] + [(0.36 + 0.28 * A3, dict(TUCK, **feet((36, 34), (24, -14), fp=-64.0, bp=-46.0))), (0.36 + 0.46 * A3, KICK), (0.36 + 0.60 * A3, KICK),
        (0.36 + 0.80 * A3, dict(REACH_, mouth=0.3, **feet((14, 42), (16, -30), fp=-14.0, bp=-30.0)))] + top[5:7] + [(0.36 + A3 + 0.24, dict(REBOUND, **JOY))]
land3 = 0.36 + A3 + 0.30


def two_steps(t):
    """Two prance steps on the spot, blended in after the landing."""
    k = hold(t, land3, land3 + 0.86, 0.12)
    if k <= 0:
        return {}
    f = ((t - land3) / 0.86 + 0.02) % 1.0
    out = {}
    for n in ('fl', 'fr', 'bl', 'br'):
        q, toe = hoof('step', STEP, n, f)
        h = q[1]
        out[n], out[n + '_p'] = (0, h * k, (q[2] - (34 if n[0] == 'f' else -32)) * k), toe * k
    c = math.cos(TAU * 2 * (f - 0.25))
    return dict(out, hip=(0, 2 * c * k, 0), chest=(0, 2.4 * c * k, 0), head=(0, 1.2 * c * k, 0))


clip('celebrate', seat(keys + [(land3 + 0.2, but(STAND, head=(0, 141, 57), hpitch=11.0, tail=(56.0, 0.0), mouth=0.4, ear_l=8.0, ear_r=8.0, **JOY)), (land3 + 0.8, {}), (land3 + 1.16, STAND)], over=two_steps), round(land3 + 1.16, 2), 'stand', 'stand', fps=30, path=p3)

# --- dancing: the prance step on the spot, two beats a second, its weight on one diagonal and then the other ---------------------------------------------------------------------


def dance(t):
    f = (t + 0.0) % 1.0
    p = but(STAND, yaw=56.0, hyaw=12.0, twinkle=f, mouth=0.18, ear_l=8.0, ear_r=8.0, **JOY)
    for n in ('fl', 'fr', 'bl', 'br'):
        q, toe = hoof('step', STEP, n, f)
        p[n], p[n + '_p'] = (q[0], q[1] * (1.75 if n[0] == 'f' else 1.35), q[2] + (0.28 * q[1] if n[0] == 'f' else 0)), toe * 1.25
    s, late = math.cos(TAU * (f - 0.26)), math.cos(TAU * (f - 0.34))      # over the diagonal that is down; and a beat behind it
    b = (2 * (f - 0.01)) % 1.0                                            # two bounces: down fast, up slow
    up = lambda u: math.cos(TAU * (u if u < 0 else (0.5 * u / 0.38 if u < 0.38 else 0.5 + 0.5 * (u - 0.38) / 0.62)))
    v, w = up(b), up((b - 0.12) % 1.0)
    p['lean'], p['hip'], p['chest'] = 5 * s, (4 * s, 59 + 7.5 * v, -27), (-3 * s, 61 + 8.5 * v, 26)
    p['hip_w'], p['chest_w'] = 8 * s, -7 * s
    p['head'], p['hroll'], p['hpitch'] = (-4 * s, 135 + 9.0 * w, 58), -11 * late, 7 - 3 * w
    p['tail'], p['ear_wl'], p['ear_wr'] = (50.0 + 7 * w, 9 * math.sin(TAU * (f - 0.25))), 10 * late, -10 * late
    return p


clip('dance', dance, 1.0, None, None, loop=True, fps=30)
D0 = POSES['dance'] = CLIPS['dance'].pose(0)
HAIR0 = {k: D0[k] for k in ('tlag', 'tside', 'mane', 'lock')}
clip('dance-in', act(0.6, [(0, STAND), (0.16, dict(head=(0, 129, 61), hpitch=0.0, ear_l=8.0, ear_r=8.0)), (0.36, but(D0, **{k: STAND[k] for k in HAIR0}, yaw=70.0, hyaw=26.0, head=(0, 141, 57), fl=STAND['fl'], fr=STAND['fr'], bl=STAND['bl'], br=STAND['br'], **{f + '_p': 0.0 for f in ('fl', 'fr', 'bl', 'br')})), (0.6, D0)],
                     dict(fl=[(0.12, 0.30, 8), (0.34, 0.60, 14)], br=[(0.12, 0.30, 6), (0.34, 0.60, 9)], fr=[(0.24, 0.40, 9), (0.52, 0.60, 2)], bl=[(0.24, 0.40, 7), (0.52, 0.60, 2)]), lag=EARS), 0.6, 'stand', 'dance', fps=30, still=True)
clip('dance-out', act(1.3, [(0, D0), (0.20, dict(yaw=62.0, head=(0, 128, 61), hpitch=-8.0, hip=(0, 57, -27), chest=(0, 57, 26))), (0.44, dict(yaw=72.0, head=(0, 152, 48), hpitch=25.0, hroll=-8.0, mouth=0.5, chest=(0, 67, 24), chest_p=5.0, hip=(0, 60, -27))), (0.60, dict(head=(0, 151, 49), hroll=7.0)),      # it ends on a toss of the head
                              (0.84, but(STAND, head=(0, 126, 63), hpitch=-4.0, happy=1.0, lid_l=1.0, lid_r=1.0)), (1.02, dict(head=(0, 138, 58), hpitch=8.0)), (1.3, STAND)],
                      dict(fr=[(0.02, 0.24, 16)], bl=[(0.02, 0.24, 10)], fl=[(0.24, 0.50, 22)], br=[(0.52, 0.70, 8)]), lag=EARS), 1.3, 'dance', 'stand', fps=30)

# --- flying: a slow gallop on air ---------------------------------------------------------------------------------------------------------------------------------------------
HIGH = 139.0                                                             # the game's 46 px


def gallop(t, T=1.34):
    """Gathered; flung open; a long float, stretched; and the hind legs swinging under again. Its mane and tail stream behind."""
    f = t / T % 1.0
    open_ = lambda u: float(K.ease((u % 1.0 - 0.20) / 0.24) * (1 - K.ease((u % 1.0 - 0.72) / 0.28)))      # 0 gathered, 1 stretched
    s, d = open_(f), math.cos(TAU * (f - 0.46))                           # it rises as it opens, and sinks as it floats
    rows = (0, 13, 21, 22, 21, 14, 3, -7, -16)                            # takes the droop out of it
    wave_ = [math.sin(TAU * (2 * f - 0.11 * i)) for i in range(9)]
    p = but(STAND, yaw=84.0, hyaw=34.0, tail=(12.0 + 4 * d, 0.0), tlag=tuple(r + (1.5 + 1.3 * i) * w for i, (r, w) in enumerate(zip(rows, wave_))), mane=(44.0 + 8 * s, 5 * wave_[2]), twinkle=f, ear_l=-6.0 - 8 * s, ear_r=-6.0 - 8 * s, floor=0.5)
    p['hip'], p['chest'], p['belly'] = (0, 62 + 5 * d, -23 - 8 * s), (0, 65 + 6.5 * d, 21 + 8 * s), 3 - 7 * s
    p['hip_p'], p['chest_p'] = 9 - 15 * s + 3 * d, 2 + 8 * d
    p['head'], p['hpitch'] = (0, 138 - 5 * s + 5 * d, 54 + 11 * s), 7 + 5 * d
    for n, sd, dly in (('fl', 1, 0.0), ('fr', -1, 0.06)):
        k, lift = open_(f - dly), max(0.0, math.sin(TAU * ((f - dly) % 1.0) / 0.9)) if (f - dly) % 1.0 < 0.45 else 0.0
        p[n], p[n + '_p'] = (sd * 11, 20 + 14 * k + 16 * lift + 4 * d, 12 + 54 * k), -58 + 48 * k - 30 * lift
    for n, sd, dly in (('bl', 1, 0.04), ('br', -1, 0.10)):
        k, lift = open_(f - dly), max(0.0, math.sin(math.pi * (((f - dly) % 1.0) - 0.72) / 0.28)) if (f - dly) % 1.0 > 0.72 else 0.0
        p[n], p[n + '_p'] = (sd * 12, 14 + 12 * k + 12 * lift + 4 * d, -10 - 56 * k), -10 - 68 * k - 20 * lift
    return p


clip('fly', gallop, 1.34, None, None, loop=True, fps=30, path=lambda t: (0, 0))
F0 = POSES['gallop'] = CLIPS['fly'].pose(0)
CLIPS['fly'].a = CLIPS['fly'].b = 'gallop'
CLIPS['dance'].a = CLIPS['dance'].b = 'dance'
lift = lambda t: (0, HIGH * float(K.ease((t - 0.24) / 0.86)))
clip('fly-in', seat([(0, STAND), (0.08, dict(ear_l=14.0, ear_r=14.0)), (0.20, dict(CROUCH)), (0.30, dict(LAUNCH, **feet((6, 38), (0, -35.5), lag=4.5, fp=-30.0))), (0.46, dict(TUCK, mouth=0.3, **feet((40, 40), (12, -40), fp=-60.0, bp=-60.0))),
                     (0.76, dict(hip=(0, 64, -30), hip_p=-6.0, chest=(0, 66, 28), head=(0, 134, 62), mouth=0.0, tail=(46.0, 0.0), **feet((30, 58), (22, -58), fp=-16.0, bp=-74.0))), (1.1, F0)]), 1.1, 'stand', 'gallop', fps=30, still=True, path=lift)
clip('fly-out', seat([(0, F0), (0.30, dict(yaw=88.0, hip=(0, 63, -26), hip_p=4.0, head=(0, 138, 56), hpitch=2.0, mane=(8.0, 0.0), **feet((24, 40), (18, -30), fp=-40.0, bp=-40.0))), (0.72, but(STAND, **{**REACH_, **feet((10, 40), (10, -36), fp=-14.0, bp=-24.0)})), (0.86, but(STAND, hip=(0, 57, -28), chest=(0, 57, 26), head=(0, 127, 61))),
                      (0.94, but(STAND, **HIT)), (1.12, but(STAND, **REBOUND)), (1.4, STAND)]), 1.4, 'gallop', 'stand', fps=30, still=True, path=lambda t: (0, -HIGH * float(K.ease(t / 0.86))))
