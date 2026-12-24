"""The kitten's clips (kit_out.py draws them): every move of its own and the shared ones, and the ways between.

What the real animal does, and so what these do (the study: out/kitten/moves.md):
  - A walk is one side then the other, hind before fore, each hind paw landing where the fore paw was; the head stays level.
  - Before a pounce the chest goes down first and the rump stays up; the hind feet tread for a grip and the hips swing while
    the HEAD KEEPS STILL; a last squeeze, then the back legs throw it and the front paws reach. It lands front paws first.
  - The eyes go first, then the head, then the body. Ears and tail arrive last.
"""
import math

import kit as K
from kit_act import act, add, blink, both, bump, hold, mirror, wave
from kit_out import Clip
from kitten_model import LOOKS, SIT, STAND, model
from kitten_poses import ALL, AIR, BOW, CROUCH, GROOM, HELD, LAUNCH, LOAF, NAP, SCRATCH, WALL

SPECIES, USES = 'kitten', ('kitten_model', 'kitten_poses', 'kitten_clips', 'kit_act')
POSES = dict(stand=STAND, sit=SIT, loaf=LOAF, nap=NAP, held=HELD, air=AIR, wall=WALL)
TAU, SIN9 = 2 * math.pi, math.sin(math.radians(K.CAM_PITCH))
CLIPS = {}
TAIL = dict(tail=0.10, tail_w=0.12, ear_l=0.05, ear_r=0.05)


def clip(name, pose, T, a=None, b=None, **k):
    CLIPS[name] = Clip(pose, T, a, b, **k)


def but(p, **k):
    return {**p, **k}


def line(*pts):
    """A way along: [(time, x, y)], eased between, as a path."""
    from kit_out import keyed
    f = keyed([(t, dict(q=(x, y))) for t, x, y in pts])
    return lambda t: f(t)['q']


# --- resting ---------------------------------------------------------------------------------------------------------------
def breathe(T, n, amt=1.0, head=1.6):
    def f(t):
        v = 0.5 - 0.5 * math.cos(TAU * n * t / T)
        w = 0.5 - 0.5 * math.cos(TAU * n * max(0.0, t - 0.0) / T)
        return dict(breath=v * amt, chest=(0, 0.8 * v * amt, 0), head=(0, head * w * amt, 0))
    return f


def sway(T, a=6.0, n=1):
    return lambda t: dict(tail_w=tuple(a * k * math.sin(TAU * n * t / T - 0.0) for k in (0.2, 0.5, 0.9, 1.3)))


def rest(pose, T, *more):
    return lambda t: add(dict(pose), both(*more)(t))


clip('stand-rest', rest(STAND, 3.0, breathe(3.0, 1), sway(3.0, 9), blink(1.9)), 3.0, 'stand', 'stand', loop=True, fps=7.5, fast=[(1.8, 2.0)])
clip('sit-rest', rest(SIT, 4.0, breathe(4.0, 1, head=2.0), sway(4.0, 5), blink(2.6),
                      lambda t: dict(ear_r=-16 * bump(t, 3.1, 3.4))), 4.0, 'sit', 'sit', loop=True, fps=7.5, fast=[(2.5, 2.7), (3.1, 3.4)])
clip('loaf-rest', rest(LOAF, 4.0, breathe(4.0, 1, 1.3), lambda t: dict(lid_l=0.42 * hold(t, 0.4, 3.6, 0.5), lid_r=0.42 * hold(t, 0.4, 3.6, 0.5))), 4.0,
     'loaf', 'loaf', loop=True, fps=7.5)
clip('nap', rest(NAP, 3.6, breathe(3.6, 1, 2.6, 2.2), lambda t: dict(ear_r=-14 * bump(t, 2.2, 2.45))), 3.6, 'nap', 'nap', loop=True, fps=5, fast=[(2.2, 2.5, 15)])


# --- walking ----------------------------------------------------------------------------------------------------------------
WALK_T, STRIDE, DUTY = 0.6, 52.0, 0.6                              # 49 px a second at real size; the game asks for 38 to 62
SPEED = STRIDE / DUTY / WALK_T
ORDER = dict(bl=0.0, fl=0.27, br=0.5, fr=0.77)


def walk(t, yaw=90.0, hyaw=32.0):
    u, p = t / WALK_T, but(STAND, yaw=yaw, hyaw=hyaw)
    for n, ph in ORDER.items():
        q, x = (u + ph) % 1.0, STAND[n][0] * 0.82                    # a cat's feet fall nearly in one line
        mid = 38 if n[0] == 'f' else -40
        if q < DUTY:
            p[n], p[n + '_p'] = (x, 0.0, mid + STRIDE * (0.5 - q / DUTY)), 0.0
        else:
            v = (q - DUTY) / (1 - DUTY)
            e = v * v * (3 - 2 * v)
            p[n] = (x, (13 if n[0] == 'f' else 10) * math.sin(math.pi * v) ** 0.9, mid + STRIDE * (e - 0.5))
            p[n + '_p'] = -34 * math.sin(math.pi * min(1, v * 1.6)) + 16 * math.sin(math.pi * max(0, v - 0.45) / 0.55)
    s, c, two = math.sin(TAU * u), math.cos(TAU * u), math.sin(2 * TAU * u + 0.7)
    p['hip'] = (1.8 * s, 62 + 1.5 * two, -32)
    p['chest'] = (-1.6 * s, 64 - 1.5 * two, 30)
    p['hip_w'], p['chest_w'], p['lean'] = 4.0 * c, -3.5 * c, 1.5 * s
    p['head'] = (-0.8 * s, 134 + 1.3 * math.sin(2 * TAU * u - 0.6), 50 + 1.0 * two)
    p['hpitch'], p['hroll'] = 4 + 1.2 * math.sin(2 * TAU * u - 1.2), 1.4 * math.sin(TAU * u - 0.5)
    p['tail'] = tuple(v + a * math.sin(2 * TAU * u - d) for v, a, d in zip(STAND['tail'], (2, 3, 5, 9), (0.3, 0.9, 1.6, 2.4)))
    p['tail_w'] = tuple(a * math.sin(TAU * u - d) for a, d in ((3, 0.2), (7, 0.8), (11, 1.5), (16, 2.2)))
    p['ear_l'] = p['ear_r'] = 2.5 * math.sin(2 * TAU * u - 1.8)
    end_on = abs(math.cos(math.radians(yaw))) ** 2                      # from the front or behind, a tail straight up is a post: let it swing
    p['tail_w'] = tuple(v * (1 + 1.3 * end_on) for v in p['tail_w'])
    return p


def going(yaw):
    a = math.radians(yaw)
    return lambda t: (SPEED * t * math.sin(a), -SPEED * t * math.cos(a) * SIN9)


for nm, yw, hy in (('walk', 90, 32), ('walk-threequarter', 45, 24), ('walk-towards', 0, 0), ('walk-away', 180, 180), ('walk-away-threequarter', 135, 146)):
    clip(nm, lambda t, yw=yw, hy=hy: walk(t, float(yw), float(hy)), WALK_T, loop=True, fps=30, path=going(yw))
W0 = walk(0)
POSES['walk'] = W0
clip('walk-start', act(0.36, [(0, STAND), (0.12, dict(hip=(0, 59, -33), chest=(0, 62, 27), head=(0, 131, 47))), (0.36, W0)],
                       dict(bl=[(0.06, 0.24, 7)], fl=[(0.12, 0.32, 9)], br=[(0.2, 0.36, 3)], fr=[(0.2, 0.36, 9)]),
                       path=lambda t: (SPEED * t * t / 0.72, 0)), 0.36, 'stand', 'walk', fps=30, path=lambda t: (SPEED * t * t / 0.72, 0))
STOP = lambda t: (SPEED * (t - t * t / 0.88), 0)
clip('walk-stop', act(0.5, [(0, W0), (0.22, dict(hip=(0, 64, -30), chest=(0, 61, 33), head=(0, 130, 57), hpitch=1.0)), (0.5, STAND)],
                      dict(fr=[(0.0, 0.20, 8)], bl=[(0.04, 0.22, 6)], fl=[(0.18, 0.36, 8)], br=[(0.28, 0.44, 7)]), path=lambda t: STOP(min(t, 0.44)), lag=TAIL),
     0.5, 'walk', 'stand', fps=30, path=lambda t: STOP(min(t, 0.44)))

# --- turning round: drawn right through, and it ends as its own mirror image -------------------------------------------------
BACK = mirror(STAND)
clip('turn', act(0.8, [(0, STAND), (0.14, dict(hyaw=10.0, look=(-4.0, 0.0), head=(0, 132, 48))),
                       (0.40, dict(yaw=0.0, hyaw=-20.0, look=(-3.0, 0.0), hip=(-3, 60, -28), chest=(4, 61, 26), head=(4, 131, 40), chest_w=-22.0, hip_w=14.0,
                                   fl=(19, 0, 34), fr=(-19, 0, 36), bl=(21, 0, -38), br=(-21, 0, -36))),
                       (0.62, dict(yaw=-68.0, hyaw=-32.0, look=(0.0, 0.0), chest_w=-8.0, hip_w=8.0)), (0.8, BACK)],
                 dict(fr=[(0.10, 0.28, 9), (0.40, 0.58, 9)], bl=[(0.18, 0.36, 8), (0.52, 0.70, 7)], fl=[(0.26, 0.44, 9), (0.56, 0.76, 8)],
                      br=[(0.34, 0.52, 8), (0.62, 0.79, 6)]), lag=TAIL, over=blink(0.40, d=0.26)), 0.8, 'stand', 'back', fps=30)
POSES['back'] = BACK

# --- sitting down, getting up, lying down, falling asleep, waking ---------------------------------------------------------------
clip('sit-down', act(0.75, [(0, STAND), (0.12, dict(hyaw=22.0, hpitch=0.0)),
                            (0.38, dict(yaw=42.0, hyaw=8.0, hip=(0, 52, -26), hip_p=22.0, chest=(0, 70, 18), chest_p=34.0, head=(0, 136, 38), tail=(10, 34, 50, 50),
                                        tail_w=(20, 30, 36, 40), fl=(18, 0, 34), fr=(-18, 0, 36), bl=(34, 0, -16), br=(-36, 0, -8), bl_w=16.0, br_w=16.0)),
                            (0.58, but(SIT, hip=(0, 43, -16), chest=(0, 70, 6), head=(0, 135, 25), fat=1.03)), (0.75, SIT)],
                     dict(fr=[(0.06, 0.22, 7), (0.40, 0.56, 6)], fl=[(0.18, 0.34, 7), (0.48, 0.64, 6)], br=[(0.12, 0.30, 7), (0.38, 0.54, 5)],
                          bl=[(0.24, 0.42, 7), (0.46, 0.62, 5)]), lag=TAIL), 0.75, 'stand', 'sit')
clip('stand-up', act(0.7, [(0, SIT), (0.12, dict(chest=(0, 70, 12), head=(0, 135, 32), hpitch=2.0, hyaw=8.0)),
                           (0.36, dict(yaw=46.0, hyaw=24.0, hip=(0, 58, -26), hip_p=12.0, chest=(0, 66, 24), chest_p=22.0, head=(0, 133, 46), tail=(20, 40, 56, 50),
                                       tail_w=(26, 34, 40, 40), fl=(18, 0, 32), fr=(-18, 0, 38), bl=(28, 0, -32), br=(-30, 0, -26), bl_w=12.0, br_w=12.0)),
                           (0.54, but(STAND, hip=(0, 65, -32), chest=(0, 66, 31), head=(0, 137, 51))), (0.7, STAND)],
                     dict(fr=[(0.04, 0.2, 7), (0.36, 0.52, 7)], bl=[(0.12, 0.28, 7), (0.40, 0.56, 7)], fl=[(0.2, 0.36, 7), (0.46, 0.62, 7)],
                          br=[(0.28, 0.42, 7), (0.52, 0.68, 6)]), lag=TAIL), 0.7, 'sit', 'stand')
clip('lie-down', act(1.0, [(0, SIT), (0.22, dict(head=(1, 134, 28), hpitch=0.0, look=(0.0, -3.0))),
                           (0.55, dict(yaw=18.0, hip=(2, 45, -20), hip_p=18.0, chest=(1, 56, 16), chest_p=26.0, head=(3, 118, 34), hpitch=-2.0, fat=1.08, tail=(-20, -4, 10, 24),
                                       tail_w=(56, 80, 96, 104), look=(0.0, 0.0), fl=(15, 0, 38), fr=(-15, 0, 40), bl=(40, 0, -6), br=(-40, 0, -8))),
                           (0.80, but(LOAF, hip=(0, 40, -24), chest=(0, 39, 18), head=(3, 103, 34), fat=1.17)), (1.0, LOAF)],
                     dict(fr=[(0.16, 0.36, 7), (0.60, 0.76, 4)], fl=[(0.30, 0.50, 7), (0.70, 0.86, 4)], br=[(0.40, 0.56, 4), (0.72, 0.84, 3)],
                          bl=[(0.5, 0.66, 4), (0.78, 0.9, 3)]), lag=TAIL, over=blink(0.62, d=0.3)), 1.0, 'sit', 'loaf')
clip('loaf-up', act(0.85, [(0, LOAF), (0.2, dict(chest=(0, 46, 22), head=(3, 114, 38), hpitch=8.0)),
                           (0.5, dict(yaw=12.0, hip=(0, 45, -20), hip_p=26.0, chest=(0, 64, 12), chest_p=46.0, head=(1, 134, 30), fat=1.04, fl=(17, 0, 36), fr=(-17, 0, 36),
                                      bl=(43, 0, 2), br=(-43, 0, 2), bl_w=20.0, br_w=20.0, tail=(-20, -4, 10, 30), tail_w=(56, 80, 96, 100))),
                           (0.68, but(SIT, chest=(0, 75, 6), head=(0, 143, 24))), (0.85, SIT)],
                     dict(fr=[(0.12, 0.3, 6), (0.52, 0.66, 4)], fl=[(0.24, 0.42, 6), (0.6, 0.74, 4)], br=[(0.34, 0.5, 4), (0.6, 0.74, 3)],
                          bl=[(0.42, 0.58, 4), (0.66, 0.8, 3)]), lag=TAIL), 0.85, 'loaf', 'sit')
clip('fall-asleep', act(2.2, [(0, LOAF), (0.5, dict(head=(4, 102, 36), hpitch=-4.0, lid_l=0.5, lid_r=0.5)), (0.75, dict(head=(5, 96, 38), hpitch=-10.0, lid_l=0.8, lid_r=0.8)),
                              (0.9, dict(head=(4, 104, 35), hpitch=3.0, lid_l=0.25, lid_r=0.25)), (1.2, dict(lid_l=0.45, lid_r=0.45, head=(5, 100, 36))),
                              (1.9, but(NAP, head=(18, 78, 40), fat=1.16)), (2.2, NAP)],
                       dict(fr=[(1.3, 1.6, 3)], fl=[(1.4, 1.7, 3)], br=[(1.35, 1.7, 2)], bl=[(1.45, 1.75, 2)]), lag=dict(tail_w=0.15)), 2.2, 'loaf', 'nap')
clip('wake', act(1.5, [(0, NAP), (0.35, dict(lid_l=0.75, lid_r=0.75, ear_l=0.0, ear_r=0.0)), (0.6, dict(head=(14, 88, 40), hpitch=0.0, hroll=4.0, lid_l=0.5, lid_r=0.55)),
                       (0.78, dict(lid_l=1.0, lid_r=1.0)), (1.0, dict(lid_l=0.35, lid_r=0.35, head=(6, 104, 36), hpitch=8.0, hroll=0.0, hyaw=8.0)), (1.5, LOAF)],
                 dict(fr=[(0.7, 1.0, 3)], fl=[(0.8, 1.1, 3)], br=[(0.75, 1.1, 2)], bl=[(0.85, 1.15, 2)]), lag=dict(tail_w=0.12),
                 over=both(blink(1.24, d=0.2), lambda t: dict(ear_l=-18 * bump(t, 0.9, 1.15), ear_r=-18 * bump(t, 1.0, 1.25)))), 1.5, 'nap', 'loaf')

# --- the hunt: spot, sink, tread, wiggle, squeeze, spring, land -------------------------------------------------------------------
T0, T1, T2, T3 = 2.35, 2.50, 2.90, 3.06                                 # front feet leave, back feet leave, front land, back land
FAR = 215.0


def leap(t):
    x = 34 * float(K.ease((t - T0) / (T1 - T0))) if t < T1 else 34 + (FAR - 74) * (t - T1) / (T2 - T1) if t < T2 else FAR - 40 * (1 - min(1, (t - T2) / 0.26)) ** 2
    u = (t - T1) / (T2 - T1)
    return (x, 66 * 4 * u * (1 - u) if 0 < u < 1 else 0.0)


def _down(foot, t):                                                      # where a landing foot must be to end up in its standing place
    x, y, z = STAND[foot]
    return (x, 0, z + FAR - leap(t)[0])


def wiggle(t):
    """The rump swings from hip to hip, a little wider each time, with the weight going down into the leg it swings over."""
    a, b, n = 1.28, 2.16, 3
    if not a < t < b:
        return {}
    u = (t - a) / (b - a)
    amt = lambda r: (0.6 + 0.4 * u) * float(K.ease(u / r) * K.ease((1 - u) / 0.1))
    w, w2, w3 = math.sin(TAU * n * u) * amt(0.12), math.sin(TAU * n * u - 0.9) * amt(0.2), math.sin(TAU * n * u - 1.8) * amt(0.24)
    return dict(hip=(15.0 * w, 8.0 * w, 0), hip_w=18.0 * w, lean=4.0 * w, chest=(-2.0 * w, 0, 0), tail_w=(-10 * w, -22 * w2, -34 * w2, -44 * w3), tail=(0, 4 * w2, 10 * w2, 16 * w3))


clip('hunt', act(3.7, [
    (0, STAND),
    (0.22, dict(head=(0, 139, 54), hyaw=41.0, hpitch=6.0, wide=1.10, ear_l=12.0, ear_r=12.0, look=(3.0, 0.0), tail=(30, 40, 50, 60))),
    (0.42, dict(tail=(10, 10, 14, 30))),                                              # it has seen something: a beat, quite still
    (0.80, dict(yaw=80.0, chest=(0, 45, 22), chest_p=0.0, hip=(0, 68, -44), hip_p=-14.0, belly=0.0, head=(0, 94, 70), hpitch=3.0, fl=(22, 0, 70), fr=(-22, 0, 84),
                tail=(0, -8, 0, 20), look=(3.0, 0.0))),
    (1.20, but(CROUCH, look=(3.0, 0.0))),
    (2.12, dict(wide=1.20)),
    (2.32, dict(yaw=76.0, hip=(0, 50, -58), hip_p=-6.0, chest=(0, 38, -2), head=(0, 78, 54), hpitch=7.0, wide=1.22, ear_l=-6.0, ear_r=-6.0, tail=(-24, -18, -10, 0), fat=1.03)),
    (T1, dict(LAUNCH, hip=(0, 60, -40), chest=(0, 92, 24), look=(3.0, 0.0), bl=(24, 0, -78), br=(-24, 0, -60))),
    (2.64, dict(LAUNCH, chest=(0, 84, 22), hip=(0, 64, -50), hip_p=14.0, chest_p=18.0, look=(3.0, 0.0), belly=3.0)),
    (2.78, dict(hip=(0, 82, -36), hip_p=-16.0, chest=(0, 70, 26), chest_p=-12.0, belly=6.0, head=(0, 128, 52), hpitch=-2.0, tail=(30, 46, 50, 30), ear_l=-10.0, ear_r=-10.0)),
    (T2, dict(hip=(0, 86, -26), hip_p=-26.0, chest=(0, 58, 32), chest_p=-16.0, belly=5.0, head=(0, 114, 58), hpitch=-6.0, fl=_down('fl', T2), fr=_down('fr', T2), tail=(50, 70, 70, 30))),
    (T3, dict(hip=(0, 62, -34), hip_p=-6.0, chest=(0, 42, 30), chest_p=0.0, belly=-3.0, head=(0, 90, 62), hpitch=-8.0, fat=1.05, bl=_down('bl', T3), br=_down('br', T3),
              tail=(30, 50, 70, 70), lid_l=0.3, lid_r=0.3, ear_l=4.0, ear_r=4.0)),
    (3.36, but(STAND, head=(0, 128, 52), hyaw=36.0, hpitch=-3.0, tail=(48, 72, 84, 50), wide=1.06, hip=(0, 64, -32))),
    (3.7, STAND)],
    dict(fr=[(0.45, 0.72, 6), (T0, T2, [(T1, (-18, 62, 84), 20), (2.66, (-20, 74, 100), 16), (2.80, (-18, 26, 84), -8)])],
         fl=[(0.56, 0.84, 6), (T0, T2, [(T1, (18, 66, 70), 20), (2.66, (20, 78, 84), 16), (2.80, (18, 30, 70), -8)])],
         bl=[(0.86, 1.02, 4), (1.06, 1.20, 4), (T1, T3, [(2.62, (20, 14, -108), -66), (2.80, (20, 36, -66), -50), (2.95, (20, 26, -34), -12)])],
         br=[(0.96, 1.12, 4), (T1, T3, [(2.62, (-20, 20, -98), -66), (2.80, (-20, 42, -54), -50), (2.95, (-20, 30, -22), -12)])]),
    path=leap, lag=dict(tail=0.05, ear_l=0.04, ear_r=0.04), over=both(wiggle, blink(3.42))), 3.7, 'stand', 'stand', fast=[(1.26, 3.16)], path=leap)


# --- after its own tail ---------------------------------------------------------------------------------------------------------------
def round_and_round():
    T, a, b = 2.6, 0.45, 2.05
    turn = lambda t: 720 * float(K.ease((t - a) / (b - a)) * 0.35 + 0.65 * min(max((t - a) / (b - a), 0), 1))
    curl = dict(chest_w=30.0, hip_w=-30.0, hip=(9, 59, -26), chest=(9, 60, 24), head=(26, 122, 36), tail=(20, 6, 16, 62), tail_w=(-34, -62, -92, -116), belly=0.0, wide=1.1,
                look=(4.0, -2.0), ear_l=-8.0, ear_r=-8.0)
    keys = [(0, STAND), (0.22, dict(hyaw=100.0, head=(10, 130, 42), tail_w=(-14, -26, -40, -50), chest_w=12.0, look=(4.0, 0.0), wide=1.08))]
    for i in range(9):
        t = a + (b - a) * i / 8
        keys.append((t, dict(curl, yaw=90 + turn(t), hyaw=90 + turn(t) + 62)))
    keys += [(2.24, but(STAND, yaw=810.0, hyaw=770.0, tail=(26, 40, 50, 40), tail_w=(-16, -30, -42, -52),  hip=(0, 58, -30), chest=(0, 58, 28), head=(0, 126, 48), hroll=8.0, lid_l=0.4, lid_r=0.4)),
             (2.42, dict(tail=(36, 54, 68, 42), tail_w=(-4, -8, -12, -16), hyaw=748.0, hroll=-6.0, head=(0, 130, 50))), (T, but(STAND, yaw=810.0, hyaw=752.0))]
    steps, n = {}, 11
    for j, f in enumerate(('fr', 'bl', 'fl', 'br')):
        rows, t = [], a - 0.02 + 0.045 * j
        while t + 0.13 < b + 0.12:
            rows.append((t, t + 0.12, 7))
            t += 0.19
        rows.append((2.22 + 0.03 * j, 2.36 + 0.03 * j, 5))
        steps[f] = rows
    f = act(T, keys, steps, lag=dict(tail=0.04, ear_l=0.05, ear_r=0.05), over=blink(2.45))

    def pose(t):
        p = f(t)
        for k in ('yaw', 'hyaw'):
            p[k] = (p[k] + 180) % 360 - 180 if t > 0 else p[k]
        return p
    return pose, T


clip('chase_tail', *round_and_round(), 'stand', 'stand', fps=30)

# --- stretch: front, with a yawn, then each back leg --------------------------------------------------------------------------------------
clip('stretch', act(2.5, [
    (0, STAND), (0.2, dict(hip=(0, 63, -36), chest=(0, 60, 24), head=(0, 130, 44))),
    (0.62, but(BOW, mouth=0.0, lid_l=0.6, lid_r=0.6)), (0.9, dict(mouth=1.0, lid_l=1.0, lid_r=1.0, hpitch=18.0, hip=(0, 79, -34), tail=(76, 86, 88, 40))),
    (1.2, dict(mouth=0.85)), (1.42, dict(mouth=0.0, hpitch=6.0)),
    (1.72, but(STAND, hip=(0, 62, -14), hip_p=8.0, chest=(0, 72, 46), chest_p=16.0, head=(0, 146, 68), hpitch=16.0, lid_l=1.0, lid_r=1.0, fl=(18, 0, 40), fr=(-18, 0, 56),
               tail=(20, 34, 50, 70), br=(-20, 0, -33))),
    (2.0, dict(head=(0, 147, 69))), (2.5, STAND)],
    dict(fr=[(0.16, 0.38, 6), (1.30, 1.52, 7), (2.16, 2.34, 5)], fl=[(0.28, 0.52, 6), (1.40, 1.62, 7), (2.24, 2.42, 5)],
         br=[(1.60, 2.25, [(1.80, (-20, 15, -84), -58), (2.0, (-20, 18, -90), -66)])]), lag=dict(ear_l=0.06, ear_r=0.06, tail=0.08)), 2.5, 'stand', 'stand')

# --- sitting, busy ---------------------------------------------------------------------------------------------------------------------------
LICKS = [0.52 + 0.36 * i for i in range(4)]
wipe = [(2.22, (-54, 112, 92), 40), (2.46, (-34, 78, 98), 60), (2.68, (-56, 114, 92), 40), (2.92, (-32, 76, 98), 60)]


def licking(t):
    v = sum(bump(t, q, q + 0.30) for q in LICKS) + bump(t, 3.04, 3.3)
    return dict(tongue=v, head=(0, 3 * v, 2 * v), hpitch=7 * v)


clip('groom', act(3.9, [
    (0, SIT), (0.2, dict(look=(-2.0, -4.0), hpitch=0.0)), (0.46, but(GROOM, tongue=0.0)), (2.0, {}),
    (2.24, dict(head=(1, 124, 26), hroll=-17.0, hyaw=4.0, hpitch=-6.0, ear_r=-26.0)), (2.46, dict(head=(3, 122, 25), hroll=-12.0, hpitch=-13.0, ear_r=-4.0)),
    (2.68, dict(head=(1, 124, 26), hroll=-18.0, hpitch=-6.0, ear_r=-28.0)), (2.94, dict(head=(4, 125, 24), hroll=-9.0, hpitch=-12.0, ear_r=0.0)),
    (3.04, but(GROOM, tongue=0.0)), (3.34, {}), (3.66, but(SIT, head=(0, 137, 25))), (3.9, SIT)],
    dict(fr=[(0.14, 3.62, [(0.44, (-14, 66, 88), 62), (2.0, (-14, 66, 88), 62)] + wipe + [(3.08, (-14, 66, 88), 62), (3.32, (-14, 66, 88), 62)])]),
    over=licking, lag=dict(tail=0.1)), 3.9, 'sit', 'sit')


def scratching(t):
    k = hold(t, 0.38, 1.62, 0.10)
    w = [0.0, 0.95, 0.6, -0.6, -0.95][int(round(t * 30)) % 5]
    return dict(br=(-5 * w * k, 11 * w * k, 0), hroll=2.6 * w * k, ear_r=-9 * w * k, head=(0.8 * w * k, 0, 0), hip=(0, 0.7 * w * k, 0))


clip('scratch', act(2.3, [
    (0, SIT), (0.16, dict(hroll=6.0, look=(-3.0, -2.0))), (0.38, SCRATCH), (1.62, SCRATCH), (1.92, but(SIT, hroll=-3.0, head=(0, 137, 24), happy=1.0, lid_l=1.0, lid_r=1.0)),
    (2.12, dict(hroll=0.0)), (2.3, SIT)],
    dict(br=[(0.10, 1.92, [(0.36, SCRATCH['br'], 66), (1.62, SCRATCH['br'], 66)])]), over=scratching, lag=dict(tail=0.08)), 2.3, 'sit', 'sit', fast=[(0.36, 1.7)])
clip('ear_flick', act(0.6, [(0, SIT), (0.6, SIT)], over=lambda t: dict(ear_r=-46 * bump(t, 0.05, 0.25) - 34 * bump(t, 0.27, 0.45), ear_wr=74 * bump(t, 0.05, 0.25) + 52 * bump(t, 0.27, 0.45),
                                                                       hroll=1.5 * bump(t, 0.05, 0.5))), 0.6, 'sit', 'sit', fps=30)
clip('tail_swish', act(1.4, [(0, SIT), (0.3, dict(tail=(4, 26, 50, 66), tail_w=(56, 62, 60, 50), look=(3.0, 0.0))), (0.62, dict(tail=(0, 10, 22, 30), tail_w=(78, 96, 110, 120))),
                             (0.92, dict(tail=(6, 30, 54, 70), tail_w=(54, 56, 52, 44), look=(0.0, 0.0))), (1.4, SIT)], lag=dict(tail=0.05), over=blink(1.05)), 1.4, 'sit', 'sit')
clip('yawn', act(1.9, [
    (0, SIT), (0.28, dict(head=(0, 136, 26), hpitch=0.0, lid_l=0.35, lid_r=0.35)), (0.72, dict(head=(0, 146, 18), hpitch=22.0, mouth=1.0, lid_l=1.0, lid_r=1.0, ear_l=-20.0, ear_r=-20.0,
                                                                                              chest=(0, 76, 6), breath=1.0)),
    (1.08, dict(mouth=0.95, hpitch=24.0, hroll=3.0)), (1.34, dict(head=(0, 138, 25), hpitch=2.0, hroll=0.0, mouth=0.0, ear_l=0.0, ear_r=0.0, chest=(0, 73, 6), breath=0.0)),
    (1.5, dict(tongue=0.8, lid_l=0.6, lid_r=0.6)), (1.64, dict(tongue=0.0)), (1.9, SIT)], over=blink(1.76)), 1.9, 'sit', 'sit')
clip('sneeze', act(1.35, [
    (0, SIT), (0.18, dict(hpitch=10.0, lid_l=0.5, lid_r=0.5, head=(0, 143, 22))), (0.30, dict(hpitch=13.0)), (0.5, dict(hpitch=24.0, head=(0, 149, 15), lid_l=1.0, lid_r=1.0, mouth=0.35, ear_l=-14.0,
                                                                                                    ear_r=-14.0, chest=(0, 77, 4), breath=1.0)),
    (0.60, dict(hpitch=-20.0, head=(0, 121, 38), mouth=0.25, chest=(0, 66, 11), hip=(0, 45, -16), ear_l=16.0, ear_r=16.0, breath=0.0, fat=1.04)),
    (0.70, dict(mouth=0.0, hpitch=-16.0, head=(0, 124, 36))), (0.92, dict(hpitch=9.0, head=(0, 143, 23), chest=(0, 74, 6), hip=(0, 47, -16), fat=1.0, lid_l=0.0, lid_r=0.0, ear_l=-4.0, ear_r=-4.0, wide=1.08)),
    (1.35, SIT)], lag=dict(ear_l=0.05, ear_r=0.05), over=blink(1.08)), 1.35, 'sit', 'sit', fast=[(0.48, 0.72)])


def shaking(T, a, b, k=1.0):
    def f(t):
        if not a < t < b:
            return {}
        u = (t - a) / (b - a)
        e = float(K.ease(u / 0.15)) * (1 - u) ** 0.7 * k
        w = lambda d: math.sin(TAU * 4.6 * (t - a) - d) * e
        return dict(hyaw=25 * w(0), hroll=9 * w(0.5), ear_l=20 * w(1.3), ear_r=-20 * w(1.3), ear_wl=16 * w(1.3), ear_wr=-16 * w(1.3), lean=3.5 * w(1.2), chest=(2.5 * w(1.0), 0, 0),
                    hip=(-1.5 * w(1.8), 0, 0), tail_w=(0, 8 * w(2.0), 14 * w(2.4), 20 * w(2.8)))
    return f


clip('shake_off', act(1.3, [(0, SIT), (0.16, dict(head=(0, 133, 27), hpitch=-3.0, lid_l=1.0, lid_r=1.0)), (0.95, {}), (1.12, dict(head=(0, 143, 23), hpitch=9.0, lid_l=0.0, lid_r=0.0)), (1.3, SIT)],
                       over=shaking(1.3, 0.12, 1.05)), 1.3, 'sit', 'sit', fast=[(0.12, 1.05)])
clip('listen', act(1.7, [
    (0, SIT), (0.10, dict(ear_r=10.0, ear_wr=26.0, ear_l=8.0)), (0.28, dict(hroll=11.0, hyaw=-14.0, head=(-2, 143, 24), look=(-4.0, 2.0), wide=1.06, ear_wl=-10.0)), (0.85, {}),
    (0.94, dict(ear_l=10.0, ear_wl=26.0, ear_wr=-6.0)), (1.10, dict(hroll=-9.0, hyaw=13.0, look=(4.0, 2.0), head=(2, 143, 24))), (1.42, {}), (1.7, SIT)], over=blink(0.62)), 1.7, 'sit', 'sit')
clip('wake_up', act(1.5, [(0, SIT), (0.2, dict(lid_l=1.0, lid_r=1.0, head=(0, 136, 25), hpitch=2.0)), (0.42, dict(lid_l=0.45, lid_r=0.45)), (0.64, dict(lid_l=1.0, lid_r=1.0)),
                          (0.9, dict(lid_l=0.2, lid_r=0.2, head=(0, 143, 23), hpitch=9.0)), (1.5, SIT)], over=shaking(1.5, 0.9, 1.35, 0.45)), 1.5, 'sit', 'sit', fast=[(0.9, 1.35)])
clip('sit_and_look', act(3.0, [
    (0, SIT), (0.10, dict(look=(-5.0, 0.0))), (0.38, dict(hyaw=-33.0, head=(-5, 140, 23), look=(-3.0, 0.0), chest_w=-7.0)), (1.05, {}), (1.14, dict(look=(5.0, 1.0))),
    (1.56, dict(hyaw=33.0, hpitch=11.0, head=(5, 142, 23), look=(3.0, 1.0), chest_w=7.0)), (2.25, dict(hroll=5.0)), (2.34, dict(look=(0.0, 0.0))), (2.7, but(SIT, head=(0, 139, 24))), (3.0, SIT)],
    over=both(blink(1.30, 2.5, d=0.18), lambda t: dict(ear_l=-16 * bump(t, 1.9, 2.15)))), 3.0, 'sit', 'sit')


def look_at(yaw, pitch):
    k = yaw / 36
    return but(SIT, hyaw=float(yaw), hpitch=6.0 + pitch, look=(4.0 * k, pitch / 6), head=(5 * k, 140 + pitch / 6, 24 - abs(pitch) / 8), chest_w=6 * k, hroll=-2 * k)


LOOKS_AT = [(y, p) for p in (18, 0, -18) for y in (-36, -24, -12, 0, 12, 24, 36)]    # the game shows the nearest, stepping through neighbours
clip('look_at_cursor', lambda t: look_at(*LOOKS_AT[min(20, round(t * 10))]), 2.0, fps=10, note='a grid, 7 across and 3 up, not a move')

# --- picked up, thrown, landing -----------------------------------------------------------------------------------------------------------------
clip('pickup', act(0.4, [(0, SIT), (0.12, dict(chest=(0, 80, 4), head=(0, 150, 20), hip=(0, 46, -12), wide=1.14, ear_l=-10.0, ear_r=-10.0)), (0.3, but(HELD, y=32.0)), (0.4, HELD)],
                   {f: [(0.08 + 0.02 * i, 0.4, 0.1)] for i, f in enumerate(('fl', 'fr', 'bl', 'br'))}, lag=dict(tail=0.05)), 0.4, 'sit', 'held', fps=30)


def dangling(t):
    s = lambda d, n=1: math.sin(TAU * n * t / 1.8 - d) + math.sin(d)
    return dict(hip=(5 * s(0), 0, 0), lean=3.5 * s(0), bl=(8 * s(0.4), 0, 3 * s(0.9, 2)), br=(8 * s(0.6), 0, -3 * s(0.9, 2)), fl=(1.5 * s(0.2), 1.5 * s(0.5, 2), 0),
                fr=(1.5 * s(0.2), -1.5 * s(0.5, 2), 0), tail_w=(5 * s(0.3), 10 * s(0.7), 16 * s(1.1), 24 * s(1.5)), hroll=-2 * s(0.2))


clip('held', rest(HELD, 1.8, dangling, blink(1.2)), 1.8, 'held', 'held', loop=True, fps=15)
clip('let-go', act(0.3, [(0, HELD), (0.3, AIR)], {f: [(0, 0.3, 0.1)] for f in ('fl', 'fr', 'bl', 'br')}), 0.3, 'held', 'air', fps=30)


def paddling(t):
    s = lambda d: math.sin(TAU * t / 0.6 - d) + math.sin(d)
    return dict(fl=(0, 7 * s(0), 9 * s(1.2)), fr=(0, -7 * s(0), -9 * s(1.2)), bl=(0, -7 * s(0.3), -9 * s(1.5)), br=(0, 7 * s(0.3), 9 * s(1.5)), lean=4 * s(0), hroll=-3 * s(0.4),
                tail=(5 * s(0.4), 9 * s(0.8), 14 * s(1.2), 18 * s(1.6)), ear_l=5 * s(0.6), ear_r=-5 * s(0.6))


clip('air', rest(AIR, 0.6, paddling), 0.6, 'air', 'air', loop=True, fps=30)
clip('land', act(0.85, [(0, AIR), (0.08, but(STAND, y=0.0, hip=(0, 62, -30), chest=(0, 58, 28), head=(0, 122, 50), wide=1.1, tail=(60, 76, 84, 60), ear_l=-14.0, ear_r=-14.0)),
                        (0.2, dict(hip=(0, 48, -33), hip_p=-4.0, chest=(0, 40, 30), chest_p=0.0, belly=-3.0, head=(0, 88, 58), hpitch=-6.0, fat=1.07, lid_l=1.0, lid_r=1.0, tail=(40, 66, 86, 90))),
                        (0.32, dict(head=(0, 90, 58))), (0.58, but(STAND, hip=(0, 65, -32), chest=(0, 66, 30), head=(0, 138, 50), wide=1.06)), (0.85, STAND)],
                 {f: [(0, 0.08, 0.1)] for f in ('fl', 'fr', 'bl', 'br')}, lag=dict(ear_l=0.05, ear_r=0.05, tail=0.05)), 0.85, 'air', 'stand', fast=[(0, 0.6)])


def reeling(t):
    k = float(K.ease(t / 0.3) * K.ease((2.0 - t) / 0.7))
    a = TAU * 1.15 * t
    return dict(hroll=13 * math.sin(a) * k, head=(9 * math.sin(a) * k, -4 * k + 3 * math.cos(a) * k, 6 * math.cos(a) * k), hyaw=10 * math.sin(a + 0.8) * k, lean=5 * math.sin(a - 0.6) * k,
                chest=(4 * math.sin(a - 0.6) * k, 0, 0), ear_l=12 * math.sin(a - 1) * k, ear_r=-12 * math.sin(a - 1) * k, lid_l=0.50 * k, lid_r=0.38 * k, look=(4 * math.sin(a + 1.5) * k, 3 * math.cos(a + 1.5) * k))


clip('dizzy', act(2.6, [(0, SIT), (2.05, {}), (2.14, dict(lid_l=1.0, lid_r=1.0)), (2.42, {}), (2.6, SIT)], over=both(reeling, shaking(2.6, 2.05, 2.5, 0.8))), 2.6, 'sit', 'sit', fast=[(2.05, 2.5)])

# --- on the wall ------------------------------------------------------------------------------------------------------------------------------------
CLIMB_T, REACH = 0.8, 40.0


def climb(t):
    u, p = t / CLIMB_T, dict(WALL)
    for n, ph in (('fl', 0.0), ('br', 0.08), ('fr', 0.5), ('bl', 0.58)):
        g = lambda v: (REACH * (0.5 - v / 0.7) if v < 0.7 else REACH * (float(K.ease((v - 0.7) / 0.3)) - 0.5), 0 if v < 0.7 else 10 * math.sin(math.pi * (v - 0.7) / 0.3))
        q, q0 = g((u + ph) % 1.0), 0
        x, y, z = WALL[n]
        mid = 136 if n[0] == 'f' else 24
        p[n] = (x, mid + q[0], z - q[1])
    s, two = math.sin(TAU * u), math.sin(2 * TAU * u)
    p['hip'], p['chest'] = (0, 48 + 3 * two, 38), (0, 104 + 3 * math.sin(2 * TAU * u + 0.8), 30)
    p['lean'], p['hip_w'], p['head'] = 0.0, 5 * s, (1.5 * s, 162 + 2.5 * math.sin(2 * TAU * u + 0.2), -6)
    p['tail_w'] = tuple(a * math.sin(TAU * u - d) for a, d in ((4, 0.3), (10, 0.9), (16, 1.6), (24, 2.3)))
    return p


C0 = climb(0)
POSES['wall'] = C0
clip('climb', climb, CLIMB_T, 'wall', 'wall', loop=True, fps=30, path=lambda t: (0, REACH / 0.7 * t / CLIMB_T))
# it stands with its nose to the wall, so it steps in as it rears, and pushes off again
IN = 48.0
UP_TO = lambda t: (IN * float(K.ease((t - 0.14) / 0.40)), 0)
clip('wall-on', act(0.6, [(0, STAND), (0.16, dict(hip=(0, 52, -36), chest=(0, 52, 24), head=(0, 114, 46), hpitch=12.0)),
                          (0.38, dict(hip=(0, 54, -2), hip_p=46.0, chest=(0, 98, 26), chest_p=60.0, head=(0, 160, 18), hyaw=34.0, tail=(-20, -20, 0, 20))), (0.6, C0)],
                    dict(fr=[(0.18, 0.46, [(0.34, (-18, 100, 84), 50)])], fl=[(0.2, 0.5, [(0.36, (18, 116, 82), 50)])],
                         br=[(0.26, 0.54, 8)], bl=[(0.32, 0.6, 8)]), path=UP_TO, lag=TAIL), 0.6, 'stand', 'wall', fps=30, path=UP_TO)
OFF = lambda t: (-56 * float(K.ease((t - 0.08) / 0.38)), 0)
clip('wall-off', act(0.55, [(0, C0), (0.14, dict(hip=(0, 46, 40), head=(0, 158, -4))), (0.55, but(AIR))], {f: [(0.10, 0.5, 0.1)] for f in ('fl', 'fr', 'bl', 'br')}, path=OFF, lag=dict(tail=0.05)),
     0.55, 'wall', 'air', fps=30, path=OFF)


# --- glad to see you ----------------------------------------------------------------------------------------------------------------------------------
def giggling(t):
    k = float(K.ease(t / 0.2) * K.ease((1.8 - t) / 0.3))
    w = lambda d, n=2.6: math.sin(TAU * n * t - d) * k
    return dict(hroll=9 * w(0), lean=-6 * w(0.3), chest=(4 * w(0.3), 2 * abs(w(0)), 0), head=(6 * w(0), 4 * abs(w(0.4)) - 5 * k, 0), fl=(-6 * k, 0, 0) and (0, 0, 0), ear_l=12 * w(1), ear_r=-12 * w(1),
                tail_w=(0, 14 * w(1), 24 * w(1.6), 34 * w(2.2)), mouth=(0.55 + 0.4 * abs(w(0.2))) * min(1, k * 1.2), lid_l=k, lid_r=k)


clip('tickle', act(1.8, [(0, SIT), (0.2, dict(happy=1.0, fr=(-14, 40, 46), fl=(14, 44, 46), fr_p=-30.0, fl_p=-30.0)), (1.5, {}), (1.8, SIT)],
                   dict(fr=[(0.04, 1.75, [(0.25, (-16, 46, 52), -30), (0.6, (-13, 52, 54), -20), (1.0, (-17, 44, 52), -30), (1.45, (-14, 50, 54), -20)])],
                        fl=[(0.08, 1.78, [(0.3, (16, 52, 54), -20), (0.7, (13, 44, 52), -30), (1.1, (17, 52, 54), -20), (1.5, (14, 45, 52), -30)])]), over=giggling), 1.8, 'sit', 'sit', fps=30)
HOP = lambda t: (0, 30 * max(0.0, math.sin(math.pi * (t - 0.30) / 0.30)) if 0.30 < t < 0.60 else 0.0)
clip('hello', act(1.4, [
    (0, SIT), (0.22, dict(chest=(0, 62, 10), head=(0, 122, 28), hip=(0, 43, -14), fat=1.05, ear_l=6.0, ear_r=6.0)), (0.36, dict(chest=(0, 80, 6), head=(0, 152, 22), hip=(0, 50, -14), fat=0.97, happy=1.0, lid_l=1.0,
                                                                                                                 lid_r=1.0, mouth=0.4, ear_l=-14.0, ear_r=-14.0)),
    (0.60, dict(chest=(0, 72, 6), head=(0, 140, 24))), (0.70, dict(chest=(0, 63, 10), head=(0, 124, 28), hip=(0, 43, -15), fat=1.05)), (0.9, but(SIT, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.35, hroll=8.0)),
    (1.14, dict(mouth=0.0, hroll=6.0)), (1.4, SIT)],
    {f: [(0.30, 0.60, [(0.45, (x, 4, z), -20)])] for f, (x, _, z) in ((f, SIT[f]) for f in ('fl', 'fr', 'bl', 'br'))}, path=HOP, lag=dict(tail=0.06)), 1.4, 'sit', 'sit', fast=[(0.2, 0.8)], path=HOP)
