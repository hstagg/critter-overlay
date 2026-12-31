"""The kitten's clips (kit_out.py draws them): every move of its own and the shared ones, and the ways between.

What the real animal does, and so what these do (the study: out/kitten/moves.md):
  - A walk is one side then the other, hind before fore, each hind paw landing where the fore paw was; the head stays level.
  - Before a pounce the chest goes down first and the rump stays up; the hind feet tread for a grip and the hips swing while
    the HEAD KEEPS STILL; a last squeeze, then the back legs throw it and the front paws reach. It lands front paws first.
  - The eyes go first, then the head, then the body. Ears and tail arrive last.
"""
import math

import kit as K
from kit_out import _mix as O_mix
from kit_act import brisk, act, add, blink, both, bump, hold, mirror, wave
from kit_out import Clip
from kitten_model import LOOKS, SIT, STAND, model
from kitten_poses import ALL, AIR, BOW, CROUCH, GROOM, HELD, LAUNCH, LOAF, NAP, SCRATCH, WALL
from transition import steady

SPECIES, USES = 'kitten', ('kitten_model',)                          # what a picture depends on besides its pose
POSES = dict(stand=STAND, sit=SIT, loaf=LOAF, nap=NAP, held=HELD, air=AIR, wall=WALL)
TAU, SIN9 = 2 * math.pi, math.sin(math.radians(K.CAM_PITCH))
CLIPS = {}
TAIL = dict(tail=0.10, tail_w=0.12, ear_l=0.05, ear_r=0.05)


def slit(pose, T):
    """Shut eyes that change their curve (asleep to happy, or back) go through a slit, not over in one frame."""
    def f(t):
        p = pose(t)
        if max(p['lid_l'], p['lid_r']) > 0.78 and (pose(max(0.0, t - 0.04))['happy'] > 0.5) != (pose(min(T, t + 0.04))['happy'] > 0.5):
            p = {**p, 'lid_l': min(p['lid_l'], 0.78), 'lid_r': min(p['lid_r'], 0.78)}
        return p
    return f


def clip(name, pose, T, a=None, b=None, **k):
    CLIPS[name] = Clip(pose, T, a, b, **k)


def but(p, **k):
    return {**p, **k}


def line(*pts):
    """A way along: [(time, x, y)], eased between, as a path."""
    from kit_out import keyed
    f = keyed([(t, dict(q=(x, y))) for t, x, y in pts])
    return lambda t: f(t)['q']


def along(f, T, chest=0.24, late=0.09):
    """A sitting body that goes a little way with its head, late: it turns, leans and shifts, and the tail answers."""
    def g(t):
        p, q = f(t), f(max(0.0, t - late))
        k = float(K.ease(t / 0.15) * K.ease((T - t) / 0.15))
        dx, dy = q['head'][0] - SIT['head'][0], q['head'][1] - SIT['head'][1]
        return add(p, dict(chest_w=chest * q['hyaw'] * k, chest=((0.09 * q['hyaw'] + 0.35 * dx) * k, 0.22 * dy * k, 0), lean=-0.05 * q['hyaw'] * k,
                           tail_w=tuple(-v * q['hyaw'] * k for v in (0.05, 0.12, 0.2, 0.3))))
    return g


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
clip('loaf-rest', rest(LOAF, 4.0, breathe(4.0, 1, 1.3), lambda t: dict(lid_l=0.24 * hold(t, 0.4, 3.6, 0.5), lid_r=0.24 * hold(t, 0.4, 3.6, 0.5))), 4.0,
     'loaf', 'loaf', loop=True, fps=7.5)
clip('nap', rest(NAP, 3.6, breathe(3.6, 1, 2.6, 2.2), lambda t: dict(ear_r=-14 * bump(t, 2.2, 2.45))), 3.6, 'nap', 'nap', loop=True, fps=5, fast=[(2.2, 2.5, 15)])


# --- walking ----------------------------------------------------------------------------------------------------------------
WALK_T, STRIDE, DUTY = 0.6, 52.0, 0.6                              # 49 px a second at real size; the game asks for 38 to 62
SPEED = STRIDE / DUTY / WALK_T
ROLL, TOE = 0.2, 14.0                                              # how much of the swing the hind toes stay down for, and how far ahead of the foot's place they are
ORDER = dict(bl=0.0, fl=0.73, br=0.5, fr=0.23)                     # how far on each is: near hind, near fore, far hind, far fore, as a cat goes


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
            if n[0] == 'b':                                               # it pushes off over its toes: they stay where they are till the paw is up, and then it swings
                th, go = math.radians(max(0.0, -p[n + '_p'])), SPEED * WALK_T * (1 - DUTY)
                off = lambda v, th: mid - STRIDE / 2 - go * v + TOE * (1 - math.cos(th))
                y, z = TOE * math.sin(th), off(v, th)
                if v > ROLL:
                    w = (v - ROLL) / (1 - ROLL)
                    z0 = off(ROLL, math.radians(34 * math.sin(math.pi * 1.6 * ROLL)))
                    z = z0 + (mid + STRIDE / 2 - z0) * w * w * (3 - 2 * w) - go * (1 - ROLL) * w * (1 - w) ** 2
                    y += 7 * math.sin(math.pi * w) ** 0.9
                p[n] = (x, y, z)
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
                       dict(br=[(0.03, 0.15, 5)], fr=[(0.09, 0.23, 8)], bl=[(0.17, 0.36, 7)], fl=[(0.25, 0.36, 5)]),
                       path=lambda t: (SPEED * t * t / 0.72, 0)), 0.36, 'stand', 'walk', fps=30, path=lambda t: (SPEED * t * t / 0.72, 0))
STOP = lambda t: (SPEED * (t - t * t / 0.88), 0)
clip('walk-stop', act(0.5, [(0, W0), (0.22, dict(hip=(0, 64, -30), chest=(0, 61, 33), head=(0, 130, 57), hpitch=1.0)), (0.5, STAND)],
                      dict(fl=[(0.0, 0.16, 8)], br=[(0.08, 0.25, 7)], fr=[(0.18, 0.35, 8)], bl=[(0.30, 0.44, 5)]), path=lambda t: STOP(min(t, 0.44)), lag=TAIL),
     0.5, 'walk', 'stand', fps=30, path=lambda t: STOP(min(t, 0.44)))

# --- turning round: drawn right through, and it ends as its own mirror image -------------------------------------------------
BACK = mirror(STAND)
clip('turn', act(0.8, [(0, STAND), (0.14, dict(hyaw=10.0, look=(-4.0, 0.0), head=(0, 132, 48))),
                       (0.40, dict(yaw=0.0, hyaw=-20.0, look=(-3.0, 0.0), hip=(-3, 60, -28), chest=(4, 61, 26), head=(4, 131, 40), chest_w=-22.0, hip_w=14.0,
                                   fl=(19, 0, 34), fr=(-19, 0, 36), bl=(21, 0, -38), br=(-21, 0, -36))),
                       (0.62, dict(yaw=-68.0, hyaw=-32.0, look=(0.0, 0.0), chest_w=-8.0, hip_w=8.0)), (0.8, BACK)],
                 dict(fr=[(0.08, 0.24, 9), (0.38, 0.54, 10)], bl=[(0.16, 0.32, 8), (0.52, 0.70, 7)], fl=[(0.22, 0.38, 9), (0.55, 0.75, 9)],     # both front paws down as it faces you
                      br=[(0.34, 0.52, 8), (0.62, 0.79, 6)]), lag=TAIL, over=blink(0.40, d=0.26)), 0.8, 'stand', 'back', fps=30)
CLIPS['turn'].pose = (lambda f: lambda t: but(f(t), light=1 if t < 0.39 else -1, sun=1 - 2 * float(K.ease((t - 0.14) / 0.52))))(CLIPS['turn'].pose)      # the eyes are shut when the light changes sides
POSES['back'] = BACK

# --- sitting down, getting up, lying down, falling asleep, waking ---------------------------------------------------------------
clip('sit-down', act(1.03, [(0, STAND), (0.12, dict(hyaw=18.0, hpitch=2.0)),                                                      # it turns to face you on its feet; only then does the rump go down
                           (0.36, dict(yaw=46.0, hyaw=14.0, hip=(0, 64, -28), hip_p=0.0, chest=(0, 65, 25), chest_p=10.0, head=(0, 133, 46), hpitch=5.0, tail=(24, 46, 64, 50),
                                       tail_w=(16, 22, 24, 24), fl=(17, 0, 30), fr=(-19, 0, 36), bl=(20, 0, -34), br=(-20, 0, -30), fit=42.0)),
                           (0.56, dict(yaw=4.0, hyaw=2.0, hip=(0, 60, -24), hip_p=6.0, chest=(0, 65, 14), chest_p=34.0, head=(0, 131, 34), hpitch=4.0, tail=(4, 24, 46, 64),
                                       tail_w=(40, 52, 58, 52), fl=(13, 0, 40), fr=(-13, 0, 40), bl=(24, 0, -20), br=(-24, 0, -20), bl_w=14.0, br_w=14.0, heel=0.2, fit=50.0, fat=1.0)),
                           (0.86, but(SIT, hip=(0, 41, -18), chest=(0, 69, 7), head=(0, 133, 26), hpitch=2.0)), (1.03, SIT)],
                     dict(fr=[(0.06, 0.22, 8), (0.36, 0.50, 6)], fl=[(0.20, 0.35, 7), (0.44, 0.56, 6)], br=[(0.12, 0.28, 7), (0.40, 0.54, 6), (0.57, 0.76, 5)],
                          bl=[(0.24, 0.36, 6), (0.44, 0.56, 6), (0.64, 0.83, 5)]), lag=TAIL), 1.03, 'stand', 'sit', fps=30)
# getting up: the rump rises and the hind feet come in under it, and only then does it turn; a haunch still down as it turns is a sliver behind the foreleg
RUMP_UP = dict(yaw=8.0, hyaw=12.0, hip=(0, 66, -24), hip_p=-2.0, chest=(0, 63, 16), chest_p=26.0, head=(2, 130, 40), tail=(10, 34, 56, 60),
               tail_w=(34, 44, 50, 46), fl=(14, 0, 40), fr=(-14, 0, 40), bl=(15, 0, -28), br=(-22, 0, -22), bl_w=10.0, br_w=10.0, heel=0.0, fit=46.0, fat=1.0)
HALF_ROUND = dict(yaw=56.0, hyaw=26.0, hip=(0, 65, -30), hip_p=2.0, chest=(0, 66, 27), chest_p=8.0, head=(0, 135, 48), tail=(28, 50, 68, 48),
                  tail_w=(14, 18, 20, 20), fl=(19, 0, 40), fr=(-19, 0, 26), bl=(20, 0, -42), br=(-20, 0, -30), fit=40.0)
ALMOST_UP = but(STAND, hip=(0, 64, -32), chest=(0, 65, 31), head=(0, 137, 51))
clip('stand-up', act(0.93, [(0, SIT), (0.1, dict(chest=(0, 70, 12), head=(0, 134, 32), hpitch=2.0)), (0.28, RUMP_UP), (0.52, HALF_ROUND), (0.74, ALMOST_UP), (0.93, STAND)],
                     dict(bl=[(0.05, 0.19, 6), (0.31, 0.46, 5)], br=[(0.13, 0.27, 6), (0.52, 0.68, 7)], fl=[(0.24, 0.40, 8), (0.62, 0.76, 6)],
                          fr=[(0.34, 0.50, 8), (0.70, 0.86, 7)]), lag=TAIL), 0.93, 'sit', 'stand', fps=30)
clip('lie-down', act(1.3, [(0, SIT), (0.22, dict(chest=(2, 71, 9), head=(3, 135, 29), hpitch=0.0, look=(0.0, -3.0))),                 # it looks where it will lie, walks its paws out,
                           (0.55, dict(yaw=0.0, broad=1.07, fat=1.02, hip=(1, 42, -20), hip_p=28.0, chest=(-1, 62, 13), chest_p=54.0, head=(-1, 128, 33), hpitch=-1.0,
                                       tail=(-26, -8, 20, 60), tail_w=(60, 79, 90, 94), look=(0.0, 0.0), fl=(16, 0, 47), fr=(-16, 0, 47))),
                           (0.90, but(LOAF, broad=1.5, fat=0.95, hip=(0, 39, -22), hip_p=9.0, chest=(0, 41, 14), chest_p=42.0, head=(1, 113, 30), hpitch=1.0, fl=(15, 0, 46), fr=(-15, 0, 46))),
                           (1.06, dict(chest=(0, 38, 14), head=(1, 112, 26))), (1.3, LOAF)],                                       # lets its chest down between its elbows, and draws them in
                     dict(fr=[(0.14, 0.34, 7), (0.92, 1.08, 3)], fl=[(0.32, 0.52, 7), (1.02, 1.18, 3)], br=[(0.56, 0.74, 3)], bl=[(0.68, 0.86, 3)]),
                     lag=TAIL, over=blink(0.98, d=0.2)), 1.3, 'sit', 'loaf', fps=30)
clip('loaf-up', act(1.1, [(0, LOAF), (0.16, dict(chest=(0, 38, 16), head=(1, 113, 28), hpitch=2.0)),                                 # a little down first, then the elbows straighten
                          (0.55, dict(yaw=0.0, broad=1.14, fat=1.01, hip=(0, 41, -21), hip_p=22.0, chest=(0, 58, 14), chest_p=52.0, head=(1, 128, 32), hpitch=6.0, fl=(15, 0, 42), fr=(-15, 0, 42),
                                      bl=(45, 0, -11), br=(-45, 0, -11), bl_w=27.0, br_w=27.0, tail=(-34, -14, 10, 36), tail_w=(60, 80, 96, 108))),
                          (0.88, but(SIT, chest=(0, 75, 6), head=(0, 143, 24))), (1.1, SIT)],
                    dict(fr=[(0.14, 0.32, 5), (0.62, 0.78, 5)], fl=[(0.30, 0.48, 5), (0.74, 0.90, 5)], br=[(0.46, 0.62, 3)], bl=[(0.56, 0.72, 3)]), lag=TAIL), 1.1, 'loaf', 'sit', fps=30)
# down on its side and up again: the feet go one after another, lifted, and only while the chest is up off them; a paw that scuffs along under a turning body has
# no leg. The hind feet move when the haunches hide it: tucked in before the body rolls over them, out again behind it
clip('fall-asleep', act(2.3, [(0, LOAF), (0.5, dict(head=(2, 110, 26), hpitch=-4.0, lid_l=0.24, lid_r=0.24)), (0.62, dict(lid_l=1.0, lid_r=1.0)), (0.78, dict(head=(3, 102, 28), hpitch=-11.0)),
                              (0.92, dict(head=(2, 113, 25), hpitch=4.0, lid_l=0.1, lid_r=0.1)), (1.24, dict(lid_l=0.24, lid_r=0.24, head=(3, 110, 27))), (1.38, dict(lid_l=1.0, lid_r=1.0)),
                              (1.56, dict(yaw=22.0, broad=1.3, chest=(0, 48, 16), chest_p=22.0, head=(8, 106, 32), hpitch=0.0, hyaw=4.0)),
                              (2.02, but(NAP, head=(18, 78, 40))), (2.3, NAP)],
                       dict(fl=[(1.26, 1.50, 7)], fr=[(1.46, 1.72, 8)], br=[(1.42, 1.64, 3)], bl=[(1.40, 1.66, 3)]), lag=dict(tail_w=0.15)), 2.3, 'loaf', 'nap', fast=[(1.2, 2.1)])
clip('wake', act(1.6, [(0, NAP), (0.35, dict(ear_l=0.0, ear_r=0.0)), (0.48, dict(lid_l=0.24)), (0.70, dict(head=(14, 88, 40), hpitch=0.0, hroll=4.0)),
                       (0.78, dict(lid_l=1.0, lid_r=1.0)), (0.90, dict(lid_l=0.22, lid_r=0.22, yaw=50.0, chest=(0, 47, 21), chest_p=8.0, head=(12, 102, 38))),
                       (1.12, dict(yaw=26.0, broad=1.25, hip=(-2, 41, -25), hip_w=0.0, chest=(0, 50, 16), chest_p=24.0, chest_w=0.0, head=(6, 118, 32), hpitch=6.0, hroll=0.0, hyaw=6.0, tail_w=(62, 88, 122, 160), tail_k=1.2)),
                       (1.6, LOAF)],
                 dict(fr=[(0.80, 1.02, 8)], fl=[(0.98, 1.20, 7)], br=[(0.96, 1.20, 3)], bl=[(1.14, 1.38, 3)]), lag=dict(tail_w=0.12),
                 over=both(blink(1.30, d=0.2), lambda t: dict(ear_l=-18 * bump(t, 0.9, 1.15), ear_r=-18 * bump(t, 1.0, 1.25)))), 1.6, 'nap', 'loaf', fast=[(0.7, 1.6)])

# --- the hunt: notice, sink, tread, wiggle, squeeze, spring, pin it, peek -----------------------------------------------------------
def planted(p, base, feet=('bl', 'br')):
    """The pose with these feet left where `base` has them in the world, though the body has turned."""
    p, d = dict(p), p['yaw'] - base['yaw']
    for f in feet:
        p[f], p[f + '_w'] = tuple(float(v) for v in K.rot(d).T @ K.v3(base[f])), base[f + '_w'] - (1 if f[1] == 'l' else -1) * d
    return p


LOW = planted(but(CROUCH, look=(3.0, 0.0)), STAND)
BEATS = (0.28, 0.26, 0.20, 0.16, 0.14, 0.14)                              # each swing of the hips, to one side and then the other, quicker and quicker


def wiggling(t0, beats=BEATS, amt=1.0):
    """over() for the wiggle, when it ends, and the treads of the hind feet: the one the hips swing away from comes up."""
    at = [t0]
    for b in beats:
        at.append(at[-1] + b)

    def swing(t):
        for i, (a, b) in enumerate(zip(at, at[1:])):
            if a < t < b:
                return (1 if i % 2 else -1) * math.sin(math.pi * (t - a) / (b - a)) * (0.75 + 0.25 * min(1.0, i / 2)) * amt
        return 0.0

    def f(t):
        w, w1, w2 = swing(t), swing(t - 0.05), swing(t - 0.10)
        return dict(hip=(23 * w, 9 * w, 0), hip_w=14 * w, lean=4 * w, chest=(-2 * w, 0, 0), tail_w=(-14 * w, -19 * w1, -24 * w2, -30 * w2), tail=(0, 2 * w1, 10 * w1, 20 * w2))
    feet = dict(bl=[], br=[])
    for i, (a, b) in enumerate(zip(at, at[1:])):
        feet['bl' if i % 2 == 0 else 'br'].append((a + 0.15 * (b - a), b - 0.15 * (b - a), 7))
    return f, at[-1], feet


STALK = but(CROUCH, yaw=80.0, hip=(0, 60, -40), hip_p=-8.0, chest=(0, 45, 24), head=(0, 93, 70), tail=(4, -2, 2, 22), hyaw=40.0, wide=1.12, look=(3.0, 0.0), fr=(-28, 0, 70), fl=(26, 0, 54), bl=(24, 0, -54), br=(-24, 0, -34))
CREEP, SETS, STOPS = 58.0, 0.62, 1.74                                      # how far it creeps before it settles, and when
WIG, WIG_END, TREADS = wiggling(1.98)
T0 = WIG_END + 0.60                                                      # it goes dead still, coils down and back, holds, and the front feet leave
AIRTIME, HIGH = 0.50, 84.0
T1, T2 = T0 + 0.14, T0 + 0.14 + AIRTIME
T3 = T2 + 0.16                             # the back feet leave, the front land, the back land
END = T3 + 1.72
FAR = 290.0
FLY = (FAR - 40) / (AIRTIME + 0.07)                                       # units a second, along the ground


def leap(t):
    x, y = _leap(t)
    return x + CREEP * float(K.ease((t - SETS) / (STOPS - SETS)) * 0.4 + 0.6 * min(max((t - SETS) / (STOPS - SETS), 0), 1)), y


def _leap(t):
    if t < T1:
        return (FLY * 0.07 * max(0.0, (t - T0) / 0.14) ** 2, 0.0)           # one push, quicker and quicker, with no stop where the feet leave
    u = (t - T1) / AIRTIME
    return (FLY * (0.07 + t - T1) if t < T2 else FAR - 40 * (1 - min(1, (t - T2) / 0.26)) ** 2, HIGH * 4 * u * (1 - u) if u < 1 else 0.0)


def springing(f, a, b, how=lambda u: u ** 1.8):
    """The body, from the coil at a to full stretch at b, gathers speed all the way, so that it leaves the ground at its fastest."""
    A, B = f(a), f(b)

    def g(t):
        p = f(t)
        if a < t < b:
            for k in ('hip', 'chest', 'head', 'hip_p', 'chest_p', 'hpitch'):
                p[k] = O_mix(A[k], B[k], how((t - a) / (b - a)))
        return p
    return g


COIL = dict(hip=(0, 65, -53), hip_p=-14.0, chest=(0, 35, 0), chest_p=-10.0, head=(0, 78, 58), hpitch=5.0, wide=1.22, lid_l=0.0, lid_r=0.0, ear_l=-8.0, ear_r=-8.0, tail=(4, -12, -14, -4), fat=1.04)
TIGHT = dict(hip=(0, 62, -56), chest=(0, 33, -2), head=(0, 75, 56), ear_l=-24.0, ear_r=-24.0, tail=(2, -14, -16, -10))      # and through the hold it still winds down, a hair
PIN = but(STAND, hip=(0, 71, -36), hip_p=-14.0, chest=(0, 47, 30), chest_p=-4.0, belly=-1.0, head=(-12, 95, 52), hyaw=34.0, hpitch=-14.0, look=(2.0, -5.0), fl=(17, 0, 74), fr=(-17, 0, 90),
          tail=(40, 58, 66, 40), ear_l=14.0, ear_r=14.0, wide=1.08)


def _down(foot, t):                                                      # where a landing foot must be to end up in its place on the ground
    x, y, z = (PIN if foot[0] == 'f' else STAND)[foot]
    return (x, 0, z + FAR - _leap(t)[0])


clip('hunt', act(END, [
    (0, STAND),
    (0.20, dict(head=(0, 142, 53), hyaw=41.0, hpitch=9.0, wide=1.12, ear_l=16.0, ear_r=16.0, look=(3.0, 0.0), tail=(30, 40, 50, 60))),
    (0.42, dict(tail=(12, 10, 14, 30))),                                              # it has seen something: a beat, quite still
    (0.80, STALK), (1.24, dict(chest=(0, 43, 25), hip=(0, 62, -39))), (1.62, STALK),                # two slow steps, belly to the floor, its head never leaving its line
    (1.90, LOW), (WIG_END, {}), (WIG_END + 0.12, dict(wide=1.12)), (WIG_END + 0.32, but(LOW, **COIL)), (T0, TIGHT),
    (T1, dict(LAUNCH, hip=(0, 60, -40), chest=(0, 88, 26), head=(-10, 142, 52), look=(3.0, 0.0), bl=(24, 0, -78), br=(-24, 0, -60))),
    (T1 + 0.12, dict(LAUNCH, look=(3.0, 0.0))),
    (T1 + 0.22, dict(hip=(0, 78, -46), hip_p=2.0, chest=(0, 80, 28), chest_p=2.0, belly=5.0, head=(-14, 134, 42), hpitch=0.0, tail=(24, 32, 34, 26))),
    (T2, dict(hip=(0, 86, -40), hip_p=-22.0, chest=(0, 60, 34), chest_p=-14.0, belly=5.0, head=(-16, 122, 54), hpitch=-8.0, fl=_down('fl', T2), fr=_down('fr', T2), tail=(50, 70, 70, 30),
              ear_l=-22.0, ear_r=-22.0)),
    (T3, but(PIN, hip=(0, 62, -36), hip_p=-6.0, chest=(0, 41, 30), head=(-14, 86, 58), fat=1.05, bl=_down('bl', T3), br=_down('br', T3), lid_l=0.3, lid_r=0.3)),
    (T3 + 0.14, PIN), (T3 + 0.26, {}),                                                    # got you
    (T3 + 0.42, dict(head=(-4, 116, 22), hroll=13.0, hpitch=-17.0, look=(4.0, -7.0), chest=(3, 54, 18))), (T3 + 1.08, {}),      # and it lifts a paw to look, and pats about under it
    (T3 + 1.22, but(PIN, wide=1.14, look=(0.0, -2.0), hroll=0.0)), (T3 + 1.44, but(STAND, hip=(0, 63, -32), head=(0, 139, 51), hpitch=7.0, wide=1.04, tail=(48, 72, 86, 52))),
    (END, STAND)],
    dict(fr=[(0.44, 0.64, 9), (1.02, 1.28, 9), (1.70, 1.86, 6), (T0, T2, [(T1, (-18, 66, 98), 20), (T1 + 0.12, LAUNCH['fr'], 16), (T1 + 0.24, (-19, 44, 112), 0)]),
             (T3 + 0.32, T3 + 1.20, [(T3 + 0.46, (-30, 34, 104), 26), (T3 + 0.66, (-30, 37, 104), 32), (T3 + 0.74, (-28, 9, 114), -6), (T3 + 0.83, (-28, 28, 104), 20), (T3 + 0.91, (-24, 9, 98), -6), (T3 + 1.02, (-26, 30, 98), 22)]), (T3 + 1.26, T3 + 1.42, 9)],
         fl=[(0.66, 0.86, 7), (1.30, 1.56, 9), (1.80, 1.96, 5), (T0, T2, [(T1, (18, 72, 84), 20), (T1 + 0.12, LAUNCH['fl'], 16), (T1 + 0.24, (19, 48, 98), 0)]), (T3 + 1.36, T3 + 1.52, 9)],
         bl=[(0.56, 0.76, 6), (1.16, 1.40, 7), (1.76, 1.92, 5)] + TREADS['bl'] + [(T1, T3, [(T1 + 0.09, LAUNCH['bl'], -118), (T1 + 0.20, (18, 50, -110), -116), (T1 + 0.38, (20, 50, -94), -84), (T2 + 0.05, (20, 30, -46), -20)])],
         br=[(0.86, 1.10, 7), (1.46, 1.70, 7)] + TREADS['br'] + [(T1, T3, [(T1 + 0.09, LAUNCH['br'], -118), (T1 + 0.20, (-18, 42, -116), -116), (T1 + 0.38, (-20, 48, -88), -80), (T2 + 0.05, (-20, 33, -34), -20)])]),
    path=leap, lag=dict(tail=0.05, ear_l=0.03, ear_r=0.03), over=both(WIG, blink(T3 + 1.26))), END, 'stand', 'stand', fast=[(0.0, T3 + 0.2), (T3 + 0.26, T3 + 1.54)], path=leap)

CLIPS['hunt'].pose = springing(springing(CLIPS['hunt'].pose, T0, T1), T2, T3, lambda u: 1 - (1 - u) ** 2)      # and the landing only ever slows down


# --- after its own tail ---------------------------------------------------------------------------------------------------------------
def round_and_round():
    """Twice round towards us, looking back over its shoulder at a tail held up and out behind it; a snap at it each lap."""
    T, a, b = 2.6, 0.45, 2.05
    turn = lambda t: -720 * float(K.ease((t - a) / (b - a)) * 0.35 + 0.65 * min(max((t - a) / (b - a), 0), 1))
    curl = dict(chest_w=-22.0, hip_w=24.0, hip=(-4, 58, -34), chest=(-6, 58, 24), head=(-10, 122, 46), hpitch=-2.0, tail=(12, 20, 28, 34), tail_w=(0, 20, 45, 75), belly=0.0, wide=1.1,
                look=(-6.0, -1.0), ear_l=8.0, ear_r=8.0)
    keys = [(0, STAND), (0.22, dict(hyaw=2.0, head=(-12, 126, 38), tail=(30, 34, 40, 40), tail_w=(12, 24, 42, 66), hip_w=14.0, chest_w=-12.0, look=(-4.0, -1.0), wide=1.08))]
    for i in range(9):
        t = a + (b - a) * i / 8
        keys.append((t, dict(curl, yaw=90 + turn(t), hyaw=90 + turn(t) - 78)))
    keys += [(2.24, but(STAND, yaw=-630.0, hyaw=-706.0, tail=(26, 40, 50, 40), tail_w=(16, 30, 42, 52), hip=(0, 58, -30), chest=(0, 58, 28), head=(0, 126, 48), hroll=-8.0, lid_l=0.4, lid_r=0.4)),
             (2.42, dict(tail=(36, 54, 68, 42), tail_w=(4, 8, 12, 16), hyaw=-690.0, hroll=6.0, head=(0, 130, 50))), (T, but(STAND, yaw=-630.0, hyaw=-688.0))]
    steps = {}
    for j, f in enumerate(('fr', 'bl', 'fl', 'br')):
        rows, t = [], a - 0.02 + 0.045 * j
        while t + 0.13 < b + 0.12:
            rows.append((t, t + 0.12, 7))
            t += 0.19
        rows.append((2.22 + 0.03 * j, 2.36 + 0.03 * j, 5))
        steps[f] = rows

    def snap(t):
        v = bump(t, 1.03, 1.27) + bump(t, 1.75, 1.99)
        return dict(mouth=0.8 * v, head=(-17 * v, -3 * v, 2 * v), chest=(-6 * v, 0, 0), tail=(0, 0, 3 * v, 6 * v))
    f = act(T, keys, steps, lag=dict(tail=0.04, ear_l=0.05, ear_r=0.05), over=both(blink(2.45), snap))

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
    (0.62, but(BOW, mouth=0.0, grin=0.0, lid_l=0.6, lid_r=0.6)), (0.9, dict(mouth=1.0, lid_l=1.0, lid_r=1.0, hpitch=18.0, hip=(0, 79, -34), tail=(76, 86, 88, 40))),
    (1.2, dict(mouth=0.85)), (1.42, dict(mouth=0.0, hpitch=6.0)),
    (1.72, but(STAND, grin=0.0, hip=(0, 62, -14), hip_p=8.0, chest=(0, 72, 46), chest_p=16.0, head=(0, 146, 68), hpitch=16.0, lid_l=1.0, lid_r=1.0, fl=(18, 0, 40), fr=(-18, 0, 56),
               tail=(20, 34, 50, 70), br=(-20, 0, -33))),
    (2.0, dict(head=(0, 147, 69))), (2.5, STAND)],
    dict(fr=[(0.16, 0.38, 6), (1.30, 1.52, 7), (2.16, 2.34, 5)], fl=[(0.28, 0.52, 6), (1.40, 1.62, 7), (2.24, 2.42, 5)],
         br=[(1.60, 2.25, [(1.80, (-20, 15, -84), -58), (2.0, (-20, 18, -90), -66)])]), lag=dict(ear_l=0.06, ear_r=0.06, tail=0.08)), 2.5, 'stand', 'stand')

# --- sitting, busy ---------------------------------------------------------------------------------------------------------------------------
LICKS = [0.52 + 0.36 * i for i in range(4)]
EAR, CHEEK, CHIN = (-62, 119, 96), (-60, 104, 102), (-32, 80, 104)
wipe = [(2.20, EAR, 30), (2.34, CHEEK, 50), (2.48, CHIN, 64), (2.60, (-68, 104, 100), 44), (2.72, EAR, 30), (2.86, CHEEK, 50), (3.00, CHIN, 64)]


def licking(t):
    v = sum(bump(t, q, q + 0.30) for q in LICKS) + bump(t, 3.12, 3.38)
    return dict(tongue=v, head=(0, 6 * v, 2 * v), hpitch=9 * v)


PAW = GROOM['fr']
clip('groom', act(4.0, [
    (0, SIT), (0.2, dict(look=(-2.0, -4.0), hpitch=0.0)), (0.46, but(GROOM, tongue=0.0)), (1.96, {}),
    (2.20, dict(fr_e=2.0, head=(-3, 121, 26), hroll=-20.0, hyaw=6.0, hpitch=-8.0, ear_r=-30.0, lean=-3.0)), (2.48, dict(head=(4, 123, 25), hroll=-9.0, hpitch=-14.0, ear_r=0.0)),
    (2.72, dict(head=(-3, 121, 26), hroll=-21.0, hpitch=-8.0, ear_r=-32.0)), (3.00, dict(head=(4, 124, 25), hroll=-8.0, hpitch=-13.0, ear_r=0.0, lean=0.0)),
    (3.16, but(GROOM, tongue=0.0)), (3.42, {}), (3.74, but(SIT, head=(0, 137, 25))), (4.0, SIT)],
    dict(fr=[(0.14, 3.72, [(0.44, PAW, 62), (1.96, PAW, 62)] + wipe + [(3.16, PAW, 62), (3.42, PAW, 62)])]),
    over=licking, lag=dict(tail=0.1)), 4.0, 'sit', 'sit', fast=[(1.96, 3.16)])


def scratching(t):
    k = hold(t, 0.38, 1.62, 0.10)
    w = [0.0, 1.4, 0.9, -0.9, -1.4][int(round(t * 30)) % 5]
    return dict(br=(-5 * w * k, 11 * w * k, 0), hroll=2.6 * w * k, ear_r=-9 * w * k, head=(0.8 * w * k, 0, 0), hip=(0, 0.7 * w * k, 0))


clip('scratch', act(2.3, [
    (0, SIT), (0.16, dict(hroll=6.0, look=(-3.0, -2.0))), (0.38, SCRATCH), (1.62, SCRATCH), (1.92, but(SIT, hroll=-3.0, head=(0, 137, 24), happy=1.0, lid_l=1.0, lid_r=1.0)),
    (2.12, dict(hroll=0.0)), (2.3, SIT)],
    dict(br=[(0.10, 1.92, [(0.36, SCRATCH['br'], 66), (1.62, SCRATCH['br'], 66)])]), over=scratching, lag=dict(tail=0.08)), 2.3, 'sit', 'sit', fast=[(0.0, 2.1)])
clip('ear_flick', act(0.6, [(0, SIT), (0.6, SIT)], over=lambda t: dict(ear_r=-46 * bump(t, 0.05, 0.25) - 34 * bump(t, 0.27, 0.45), ear_wr=74 * bump(t, 0.05, 0.25) + 52 * bump(t, 0.27, 0.45),
                                                                       hroll=1.5 * bump(t, 0.05, 0.5))), 0.6, 'sit', 'sit', fps=30)
clip('tail_swish', act(1.4, [(0, SIT), (0.3, dict(tail=(-6, 8, 26, 40), tail_w=(50, 54, 50, 40), look=(3.0, 0.0))), (0.62, dict(tail=(-8, 4, 14, 24), tail_w=(68, 80, 90, 96))),
                             (0.92, dict(tail=(-6, 8, 28, 42), tail_w=(50, 52, 48, 38), look=(0.0, 0.0))), (1.4, SIT)], lag=dict(tail=0.05), over=blink(1.05)), 1.4, 'sit', 'sit')
clip('yawn', act(2.2, [
    (0, SIT), (0.28, dict(grin=0.0, head=(0, 136, 26), hpitch=0.0, lid_l=0.35, lid_r=0.35)), (0.72, dict(head=(0, 146, 18), hpitch=22.0, mouth=1.0, lid_l=1.0, lid_r=1.0, ear_l=-20.0, ear_r=-20.0,
                                                                                              chest=(0, 76, 6), breath=1.0)),
    (1.08, dict(mouth=0.95, hpitch=24.0, hroll=3.0)), (1.34, dict(head=(0, 138, 25), hpitch=2.0, hroll=0.0, mouth=0.0, ear_l=0.0, ear_r=0.0, chest=(0, 73, 6), breath=0.0)),
    (1.5, dict(tongue=0.8, lid_l=0.62, lid_r=0.62)), (1.64, dict(tongue=0.0)), (1.74, dict(lid_l=1.0, lid_r=1.0)), (1.90, dict(lid_l=0.62, lid_r=0.62)), (2.02, dict(lid_l=0.3, lid_r=0.3)), (2.2, SIT)]), 2.2, 'sit', 'sit')
clip('sneeze', act(1.35, [
    (0, SIT), (0.18, dict(grin=0.0, hpitch=10.0, lid_l=0.5, lid_r=0.5, head=(0, 143, 22))), (0.30, dict(hpitch=13.0)), (0.5, dict(hpitch=24.0, head=(0, 149, 15), lid_l=1.0, lid_r=1.0, mouth=0.35, ear_l=-14.0,
                                                                                                    ear_r=-14.0, chest=(0, 77, 4), breath=1.0)),
    (0.60, dict(hpitch=-13.0, head=(0, 121, 38), mouth=0.0, chest=(0, 66, 11), hip=(0, 45, -16), ear_l=16.0, ear_r=16.0, breath=0.0, fat=1.04)),
    (0.70, dict(hpitch=-11.0, head=(0, 124, 36))), (0.92, dict(hpitch=9.0, head=(0, 143, 23), chest=(0, 74, 6), hip=(0, 47, -16), fat=1.0, lid_l=0.0, lid_r=0.0, ear_l=-4.0, ear_r=-4.0, wide=1.08)),
    (1.35, SIT)], lag=dict(ear_l=0.05, ear_r=0.05), over=blink(1.08)), 1.35, 'sit', 'sit', fast=[(0.48, 0.72)])


def shaking(T, a, b, k=1.0):
    def f(t):
        if not a < t < b:
            return {}
        u = (t - a) / (b - a)
        e = float(K.ease(u / 0.15)) * (1 - u) ** 0.7 * k
        w = lambda d: math.sin(TAU * 4.6 * (t - a) - d) * e
        return dict(hyaw=19 * w(0), hroll=14 * w(0.4), ear_l=20 * w(1.3), ear_r=-20 * w(1.3), ear_wl=16 * w(1.3), ear_wr=-16 * w(1.3), lean=6 * w(1.7), chest=(4 * w(1.7), 0, 0), chest_w=7 * w(1.7),
                    hip=(-1.5 * w(1.8), 0, 0), tail_w=(6 * w(3.2), 14 * w(3.5), 22 * w(3.8), 30 * w(4.2)))
    return f


clip('shake_off', act(1.3, [(0, SIT), (0.16, dict(head=(0, 133, 27), hpitch=-3.0, lid_l=1.0, lid_r=1.0)), (0.95, {}), (1.12, dict(head=(0, 143, 23), hpitch=9.0, lid_l=0.0, lid_r=0.0)), (1.3, SIT)],
                       over=shaking(1.3, 0.12, 1.05)), 1.3, 'sit', 'sit', fast=[(0.12, 1.05)])
clip('listen', act(1.7, [
    (0, SIT), (0.10, dict(ear_r=10.0, ear_wr=26.0, ear_l=8.0)), (0.28, dict(hroll=11.0, hyaw=-14.0, head=(-2, 143, 24), look=(-4.0, 2.0), wide=1.06, ear_wl=-10.0)), (0.85, {}),
    (0.94, dict(ear_l=10.0, ear_wl=26.0, ear_wr=-6.0)), (1.10, dict(hroll=-9.0, hyaw=13.0, look=(4.0, 2.0), head=(2, 143, 24))), (1.42, {}), (1.7, SIT)], over=blink(0.62)), 1.7, 'sit', 'sit')
clip('wake_up', act(1.5, [(0, SIT), (0.2, dict(lid_l=1.0, lid_r=1.0, head=(0, 136, 25), hpitch=2.0)), (0.42, dict(lid_l=0.45, lid_r=0.45)), (0.64, dict(lid_l=1.0, lid_r=1.0)),
                          (0.9, dict(lid_l=0.2, lid_r=0.2, head=(0, 143, 23), hpitch=9.0)), (1.5, SIT)], over=shaking(1.5, 0.9, 1.35, 0.45)), 1.5, 'sit', 'sit', fast=[(0.9, 1.35)])
clip('sit_and_look', act(3.0, [
    (0, SIT), (0.10, dict(look=(-5.0, 0.0))), (0.38, dict(hyaw=-33.0, head=(-5, 140, 23), look=(-3.0, 0.0))), (1.05, {}), (1.14, dict(look=(5.0, 1.0))),
    (1.56, dict(hyaw=33.0, hpitch=11.0, head=(5, 142, 23), look=(3.0, 1.0))), (2.25, dict(hroll=5.0)), (2.34, dict(look=(0.0, 0.0))), (2.7, but(SIT, head=(0, 139, 24))), (3.0, SIT)],
    over=both(blink(1.30, 2.5, d=0.18), lambda t: dict(ear_l=-16 * bump(t, 1.9, 2.15)))), 3.0, 'sit', 'sit')


def look_at(yaw, pitch):
    k = yaw / 36
    return but(SIT, hyaw=float(yaw), hpitch=6.0 + pitch, look=(4.0 * k, pitch / 6), head=(5 * k, 140 + pitch / 6, 24 - abs(pitch) / 8), chest_w=6 * k, hroll=-2 * k)


LOOKS_AT = [(y, p) for p in (18, 0, -18) for y in (-36, -24, -12, 0, 12, 24, 36)]    # the game shows the nearest, stepping through neighbours
clip('look_at_cursor', lambda t: look_at(*LOOKS_AT[min(20, round(t * 10))]), 2.0, fps=10, note='a grid, 7 across and 3 up, not a move')

# --- picked up, thrown, landing -----------------------------------------------------------------------------------------------------------------
def swinging(t):                                                         # a swing that dies away, everything below late
    k = float(K.ease((t - 0.18) / 0.2)) * math.exp(-1.7 * max(0.0, t - 0.3)) * float(K.ease((1.3 - t) / 0.3))
    w = lambda d: math.sin(TAU * 1.35 * (t - 0.18) - d) * k
    return dict(lean=9 * w(0), hip=(11 * w(0.3), 0, 0), bl=(15 * w(0.7), 0, 0), br=(15 * w(0.8), 0, 0), fl=(5 * w(0.4), 0, 0), fr=(5 * w(0.5), 0, 0), hroll=-6 * w(0.4),
                tail_w=(8 * w(0.7), 16 * w(1.1), 24 * w(1.5), 32 * w(1.9)))


clip('pickup', act(1.3, [(0, SIT), (0.12, dict(chest=(0, 84, 4), head=(0, 155, 18), hip=(0, 47, -10), wide=1.10, ear_l=-14.0, ear_r=-14.0)),
                         (0.24, but(HELD, y=34.0, chest=(0, 88, 0), head=(0, 153, 14), hip=(0, 30, 0), wide=1.18, ear_l=-18.0, ear_r=-18.0)), (0.40, but(HELD, y=22.0, wide=1.16)), (0.62, but(HELD, wide=1.12)),
                         (1.3, HELD)],
                   {f: [(0.10 + 0.02 * i, 0.44, [(0.24, q, pp)])] for i, (f, q, pp) in enumerate((('fl', (18, 14, 32), -34), ('fr', (-18, 12, 32), -34), ('bl', (36, -26, 16), -30), ('br', (-36, -28, 16), -30)))},
                   lag=dict(tail=0.06), over=both(swinging, blink(0.86))), 1.3, 'sit', 'held', fps=30)


def dangling(t):
    s = lambda d, n=1: math.sin(TAU * n * t / 1.8 - d) + math.sin(d)
    return dict(hip=(5 * s(0), 0, 0), lean=3.5 * s(0), bl=(8 * s(0.4), 0, 3 * s(0.9, 2)), br=(8 * s(0.6), 0, -3 * s(0.9, 2)), fl=(1.5 * s(0.2), 1.5 * s(0.5, 2), 0),
                fr=(1.5 * s(0.2), -1.5 * s(0.5, 2), 0), tail_w=(5 * s(0.3), 10 * s(0.7), 16 * s(1.1), 24 * s(1.5)), hroll=-2 * s(0.2))


clip('held', rest(HELD, 1.8, dangling, blink(1.2)), 1.8, 'held', 'held', loop=True, fps=15)
clip('let-go', act(0.3, [(0, HELD), (0.3, AIR)], {f: [(0, 0.3, 0.1)] for f in ('fl', 'fr', 'bl', 'br')}), 0.3, 'held', 'air', fps=30)


def paddling(t):
    s = lambda d: math.sin(TAU * t / 0.6 - d) + math.sin(d)
    return dict(fl=(0, 4 * s(0), 5 * s(1.2)), fr=(0, -4 * s(0), -5 * s(1.2)), bl=(0, -4 * s(0.3), -5 * s(1.5)), br=(0, 4 * s(0.3), 5 * s(1.5)), lean=2.5 * s(0), hroll=-2 * s(0.4),
                tail=(2 * s(0.4), 4 * s(0.8), 6 * s(1.2), 8 * s(1.6)), ear_l=5 * s(0.6), ear_r=-5 * s(0.6))


clip('air', rest(AIR, 0.6, paddling), 0.6, 'air', 'air', loop=True, fps=30)
DOWN_IN, SQUASHED = 0.17, but(STAND, hip=(0, 48, -33), hip_p=-4.0, chest=(0, 40, 30), chest_p=0.0, belly=-3.0, head=(0, 88, 58), hpitch=-6.0, fat=1.07, lid_l=1.0, lid_r=1.0, tail=(44, 68, 86, 84),
                                ear_l=-14.0, ear_r=-14.0)


def landing(t):
    """From falling to the bottom of the squash the body only ever slows down: it comes in at full speed and the legs take it."""
    p = land_(t)
    if t < DOWN_IN:
        u = t / DOWN_IN
        was = p['y']
        for k in ('y', 'hip', 'chest', 'head'):
            p[k] = O_mix(AIR[k], SQUASHED[k], 1 - (1 - u) ** 2)
        for f in ('fl', 'fr', 'bl', 'br'):
            p[f] = (p[f][0], p[f][1] + was - p['y'], p[f][2])
    return p


land_ = act(0.85, [(0, AIR), (0.05, dict(lid_l=0.0, lid_r=0.0)), (DOWN_IN, SQUASHED), (0.30, dict(head=(0, 90, 58))), (0.58, but(STAND, hip=(0, 65, -32), chest=(0, 66, 30), head=(0, 138, 50), wide=1.06)), (0.85, STAND)],
            dict(fl=[(0, 0.06, 0.1)], fr=[(0, 0.06, 0.1)], bl=[(0, 0.12, 0.1)], br=[(0, 0.12, 0.1)]), lag=dict(ear_l=0.05, ear_r=0.05, tail=0.03))
clip('land', landing, 0.85, 'air', 'stand', fast=[(0, 0.6)])


def reeling(t):
    k = float(K.ease(t / 0.3) * K.ease((2.0 - t) / 0.7))
    a = TAU * 1.15 * t
    return dict(hroll=13 * math.sin(a) * k, head=(9 * math.sin(a) * k, -4 * k + 3 * math.cos(a) * k, 6 * math.cos(a) * k), hyaw=10 * math.sin(a + 0.8) * k, lean=-6 * math.sin(a - 0.9) * k,
                chest=(-6 * math.sin(a - 0.9) * k, 0, 0), hip=(2 * math.sin(a - 0.9) * k, 0, 0), ear_l=12 * math.sin(a - 1) * k, ear_r=-12 * math.sin(a - 1) * k, lid_l=0.22 * k, lid_r=0.10 * k, look=(6 * math.sin(a + 1.5) * k, 5 * math.cos(a + 1.5) * k), wide=0.06 * k)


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
G, FREE = 1500.0, 0.12                                                   # units a second a second; it falls from the moment the paws let go
OFF = lambda t: (-56 * float(K.ease((t - 0.04) / 0.30)), -G / 2 * max(0.0, t - FREE) ** 2)
clip('wall-off', act(0.4, [(0, C0), (0.10, dict(hip=(0, 46, 38), head=(0, 160, -6), wide=1.12)), (0.4, but(AIR))], {f: [(0.08 + 0.02 * i, 0.38, 0.1)] for i, f in enumerate(('fl', 'fr', 'bl', 'br'))},
                       path=OFF, lag=dict(tail=0.05)), 0.4, 'wall', 'air', fps=30, path=OFF)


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
    (0, SIT), (0.22, dict(chest=(0, 62, 10), head=(0, 122, 28), hip=(0, 43, -14), fat=1.05, ear_l=6.0, ear_r=6.0)), (0.36, dict(chest=(0, 82, 8), head=(0, 154, 24), hip=(0, 49, -12), hip_p=50.0, fat=0.97, happy=1.0, lid_l=1.0,
                                                                                                                 lid_r=1.0, mouth=0.5, ear_l=-16.0, ear_r=-16.0, tail=(-40, -30, -6, 30))),
    (0.48, dict(ear_l=6.0, ear_r=6.0)), (0.60, dict(chest=(0, 72, 6), head=(0, 140, 24), ear_l=16.0, ear_r=16.0, tail=(4, 30, 66, 100))), (0.70, dict(chest=(0, 63, 10), head=(0, 124, 28), hip=(0, 43, -15), fat=1.05)), (0.9, but(SIT, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.35, hroll=8.0)),
    (1.14, dict(mouth=0.0, hroll=6.0)), (1.4, SIT)],
    dict(fl=[(0.29, 0.60, [(0.40, (19, 30, 50), -28), (0.48, (18, 26, 50), -20)])], fr=[(0.29, 0.60, [(0.40, (-19, 36, 50), -28), (0.48, (-18, 28, 50), -20)])],
         bl=[(0.30, 0.60, [(0.45, (36, -5, 12), 26)])], br=[(0.30, 0.60, [(0.45, (-36, -5, 12), 26)])]), path=HOP, lag=dict(tail=0.05)), 1.4, 'sit', 'sit', fast=[(0.2, 0.8)], path=HOP)

# --- what a hat brings: the disco headphones, the aviator cap, the confetti crown ------------------------------------------------------------------------
# It dances as a kitten kneads: one paw and then the other, treading the beat, and its head and hips go along with it.
GROOVE = but(SIT, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.3, chest=(0, 74, 6), tail=(-10, 4, 34, 74), tail_w=(62, 80, 88, 84))


def treading(t):
    """Four beats: a paw on each, its head towards one side for two of them and then the other."""
    a, late = TAU * t, lambda d: math.sin(TAU * t - d) + math.sin(d) * 0
    s, down, side = math.sin(a), math.cos(2 * a), math.sin(TAU * t / 2)
    up = lambda v: max(0.0, v) ** 0.8
    return dict(fl=(2 * up(s), 38 * up(s), 12 * up(s)), fr=(-2 * up(-s), 38 * up(-s), 12 * up(-s)), fl_p=-34 * up(s), fr_p=-34 * up(-s),
                chest=(-7 * s, -2.5 * down, 0), lean=-5 * s, hip=(7 * late(0.25), -1.2 * down, 0), hip_w=-5 * s,
                head=(-7 * late(0.15) + 5 * side, -4.5 * math.cos(2 * a - 0.5), 0), hroll=11 * late(0.35), hyaw=15 * side, hpitch=-3 * math.cos(2 * a - 0.7),
                ear_l=8 * math.cos(2 * a - 1.4), ear_r=8 * math.cos(2 * a - 1.4), mouth=0.12 * down,
                tail=(0, 4 * late(0.6), 12 * late(1.0), 22 * late(1.4)), tail_w=(0, 5 * late(0.6), 9 * late(1.0), 14 * late(1.4)))


DANCING = rest(GROOVE, 2.0, treading)
D0 = POSES['dancing'] = DANCING(0.0)
clip('dance-in', act(0.6, [(0, SIT), (0.12, dict(ear_l=10.0, ear_r=10.0, wide=1.08)), (0.30, dict(chest=(4, 71, 8), head=(3, 134, 26), hroll=-7.0, hpitch=0.0, lid_l=1.0, lid_r=1.0, happy=1.0, wide=1.0)), (0.6, D0)],
                     dict(fl=[(0.06, 0.28, 10)], fr=[(0.30, 0.54, 14)]), lag=TAIL), 0.6, 'sit', 'dancing', fps=30)
clip('dance', DANCING, 2.0, 'dancing', 'dancing', loop=True, fps=30)
clip('dance-out', act(0.7, [(0, D0), (0.18, dict(chest=(-3, 71, 8), head=(-2, 133, 26), hroll=7.0, mouth=0.35)), (0.42, but(SIT, happy=1.0, lid_l=1.0, lid_r=1.0, head=(0, 142, 24), hroll=-3.0)), (0.7, SIT)],
                      dict(fl=[(0.02, 0.18, 10)], fr=[(0.20, 0.38, 8)]), lag=TAIL), 0.7, 'dancing', 'sit', fps=30)

# It flies as it pounces, at full stretch, and its tail is the propeller.
SPIN = 0.4                                                               # seconds a turn
SOAR = but(LAUNCH, fat=0.95, bl=(18, 44, -104), br=(-18, 34, -110), fl=(20, 82, 108), fr=(-20, 72, 124), hip=(0, 68, -46), hip_p=8.0, chest=(0, 84, 32), chest_p=14.0, head=(-12, 142, 38), hyaw=40.0,
           tail=(26, 16, 10, 6), wide=1.08, ear_l=-22.0, ear_r=-22.0, mouth=0.2)


def whirl(t, k=1.0):
    """The tail goes round and round behind it, each joint a little after the one before, as a rope is swung."""
    w = lambda f, d, r: r * k * f(TAU * t / SPIN - d)
    return dict(tail=tuple(w(math.sin, d, r) for d, r in ((0, 26), (0.45, 38), (0.9, 46), (1.35, 50))), tail_w=tuple(w(math.cos, d, r) for d, r in ((0, 26), (0.45, 38), (0.9, 46), (1.35, 50))))


def soaring(t):
    s, c = math.sin(TAU * t / 2.0), math.cos(TAU * t / 2.0)
    n = lambda d: math.sin(TAU * t / 2.0 - d) + math.sin(d)
    return dict(lean=7 * s, hroll=-4 * s, hpitch=2.5 * s, chest=(0, 3 * n(0.3), 0), hip=(0, -3 * n(0.3), 0), head=(0, 3 * n(0.1), 0), fl=(0, 6 * n(0.4), 0), fr=(0, -4 * n(0.4), 0),
                bl=(0, -5 * n(0.9), 0), br=(0, 5 * n(1.2), 0), ear_l=5 * math.sin(2 * TAU * t / 2.0), ear_r=5 * math.sin(2 * TAU * t / 2.0))


ALOFT = 137.0                                                            # 46 px
FLYING = rest(SOAR, 2.0, soaring, whirl, blink(1.3))
F0 = POSES['flying'] = FLYING(0.0)
OFF_AT, UP_AT = 0.62, 1.5
RISE = lambda t: (0, ALOFT * float(K.ease((t - OFF_AT) / (UP_AT - OFF_AT))) if t > OFF_AT else 0.0)
FALL = lambda t: (0, -ALOFT * min(1.0, t / 0.60) ** 1.7)


def spinning_up(t):
    """The turns get quicker, and it is in step with the loop where the loop begins."""
    T, a = 1.7, 0.16
    if t < a:
        return {}
    u = (t - a) / (T - a)
    turns = 3.0 * (0.45 * u + 0.55 * u * u) - 3.0
    return whirl(turns * SPIN, float(K.ease(u / 0.35)))


clip('fly-in', act(1.7, [
    (0, STAND), (0.14, dict(look=(-3.0, 2.0), wide=1.10, ear_l=8.0, ear_r=8.0, tail=(40, 50, 50, 30))), (0.44, but(STAND, hip=(0, 50, -36), chest=(0, 46, 24), head=(0, 104, 48), hpitch=10.0, hyaw=36.0, wide=1.12, tail=SOAR['tail'], look=(2.0, 3.0))),
    (0.56, dict(hip=(0, 48, -37), chest=(0, 44, 23), head=(0, 101, 47))), (0.80, dict(hip=(0, 68, -34), chest=(0, 78, 26), chest_p=20.0, head=(-6, 148, 44), hpitch=12.0, mouth=0.3, ear_l=-16.0, ear_r=-16.0)),
    (1.25, but(SOAR, hpitch=8.0)), (1.7, SOAR)],
    dict(fl=[(0.62, 1.7, [(0.86, (20, 34, 60), -30), (1.25, SOAR['fl'], 12)])], fr=[(0.62, 1.7, [(0.86, (-20, 26, 72), -30), (1.25, SOAR['fr'], 12)])],
         bl=[(0.66, 1.7, [(0.92, (19, -6, -62), -70), (1.30, SOAR['bl'], -118)])], br=[(0.66, 1.7, [(0.92, (-19, -8, -52), -70), (1.30, SOAR['br'], -118)])]), path=RISE, over=spinning_up), 1.7, 'stand', 'flying', fps=30, path=RISE)
clip('fly', FLYING, 2.0, 'flying', 'flying', loop=True, fps=30, path=lambda t: (0, 0))
clip('fly-out', act(1.35, [
    (0, SOAR), (0.24, dict(hip=(0, 72, -40), hip_p=-6.0, chest=(0, 74, 30), chest_p=0.0, head=(-8, 132, 44), hpitch=-6.0, look=(2.0, -5.0), wide=1.12, mouth=0.0)),
    (0.56, but(STAND, hip=(0, 70, -32), chest=(0, 68, 30), head=(-4, 136, 50), wide=1.12, ear_l=-14.0, ear_r=-14.0, tail=(60, 74, 84, 60))),
    (0.72, but(SQUASHED, hip=(0, 53, -32), chest=(0, 48, 30), head=(0, 104, 54))), (0.98, but(STAND, hip=(0, 65, -32), chest=(0, 66, 30), head=(0, 138, 50), hpitch=8.0)), (1.35, STAND)],
    dict(fl=[(0.0, 0.62, [(0.26, (18, 26, 58), -20), (0.55, (18, 3, 29), 0)])], fr=[(0.0, 0.62, [(0.26, (-18, 20, 68), -20), (0.55, (-18, 3, 45), 0)])],
         bl=[(0.0, 0.63, [(0.26, (20, 22, -72), -60), (0.56, (20, 3, -51), -6)])], br=[(0.0, 0.65, [(0.26, (-20, 16, -62), -60), (0.57, (-20, 3, -34), -6)])]),
    path=FALL, lag=dict(ear_l=0.05, ear_r=0.05), over=both(lambda t: whirl(t, float(K.ease((0.5 - t) / 0.5))), shaking(1.35, 0.86, 1.25, 0.5))), 1.35, 'flying', 'stand', fps=30, path=FALL)

# A star jump into the shower, and then there is a piece of it to swat.
UPON, DOWNED = 0.32, 1.00
STAR = lambda t: (0, 160 * 4 * (t - UPON) * (DOWNED - t) / (DOWNED - UPON) ** 2 if UPON < t < DOWNED else 0.0)
clip('celebrate', act(2.2, [
    (0, SIT), (0.10, dict(wide=1.12, look=(0.0, 4.0), head=(0, 143, 23))), (0.25, dict(chest=(0, 58, 12), head=(0, 114, 30), hip=(0, 42, -14), fat=1.06, hpitch=12.0, ear_l=8.0, ear_r=8.0, look=(0.0, 3.0))),
    (0.36, dict(chest=(0, 90, 4), chest_p=78.0, head=(0, 162, 18), hip=(0, 50, -8), hip_p=66.0, fat=0.96, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.7, ear_l=-16.0, ear_r=-16.0, tail=(-50, -34, -4, 40))),
    (0.62, dict(chest=(0, 86, 2), head=(0, 158, 16), hroll=9.0, lean=-6.0, mouth=1.0, tail=(-40, -10, 30, 70))), (0.90, dict(hroll=0.0, lean=0.0, chest=(0, 78, 4), chest_p=66.0, hip_p=46.0, hip=(0, 48, -14), head=(0, 148, 20), mouth=0.6)),
    (1.00, dict(chest=(0, 72, 6), head=(0, 140, 24), ear_l=14.0, ear_r=14.0)), (1.12, but(SIT, chest=(0, 60, 11), head=(0, 119, 29), hip=(0, 42, -15), fat=1.07, happy=1.0, lid_l=1.0, lid_r=1.0, mouth=0.3)),
    (1.32, but(SIT, head=(3, 142, 22), hyaw=-14.0, hpitch=14.0, look=(-3.0, 4.0), wide=1.14, chest=(3, 74, 6), ear_l=8.0, ear_r=8.0)), (1.54, dict(head=(0, 139, 27), hyaw=-10.0, hpitch=8.0, look=(-4.0, 1.0))),
    (1.70, dict(head=(-2, 133, 29), hpitch=-2.0, look=(-3.0, -4.0), chest=(0, 72, 8))), (1.90, but(SIT, happy=1.0, lid_l=1.0, lid_r=1.0, hroll=6.0)), (2.2, SIT)],
    dict(fl=[(0.28, 1.02, [(0.36, (34, 62, 44), -10), (0.48, (80, 112, 36), 40), (0.70, (86, 104, 36), 30), (0.92, (22, 20, 40), -20)])], fr=[(0.28, 1.02, [(0.36, (-34, 62, 44), -10), (0.48, (-80, 112, 36), 40), (0.70, (-86, 104, 36), 30), (0.92, (-22, 16, 40), -20)]),
                                                                                                            (1.30, 1.82, [(1.46, (-66, 104, 70), 40), (1.55, (-68, 110, 72), 50), (1.67, (-24, 46, 84), -20)])],
         bl=[(0.31, 1.02, [(0.46, (56, 2, 26), -34), (0.70, (60, 0, 28), -40), (0.92, (46, -2, 16), 0)])], br=[(0.31, 1.02, [(0.46, (-56, 2, 26), -34), (0.70, (-60, 0, 28), -40), (0.92, (-46, -2, 16), 0)])]),
    path=STAR, lag=dict(tail=0.05)), 2.2, 'sit', 'sit', fps=30, path=STAR)

for n in ('sit_and_look', 'sneeze', 'shake_off', 'listen', 'wake_up'):              # after them all: the body goes with the head
    CLIPS[n].pose = along(CLIPS[n].pose, CLIPS[n].T)
for c in CLIPS.values():
    c.pose = slit(brisk(c.pose), c.T)

for nm in ('turn', 'lie-down', 'hunt', 'chase_tail', 'stand-up', 'sit-down', 'fall-asleep', 'wake', 'stretch', 'let-go', 'land', 'wall-off', 'hello', 'fly-in', 'fly-out', 'celebrate'):
    CLIPS[nm].pose = steady(model, CLIPS[nm].pose, CLIPS[nm].T)              # as much kitten all the way through as at the ends

for nm, q in dict(sneeze=[(0.4, 0.95)], stretch=[(0.15, 0.55), (1.3, 2.25)], listen=[(0.1, 0.3), (0.85, 1.1)], sit_and_look=[(0.1, 0.4), (1.15, 1.5), (2.4, 2.7)], groom=[(0.15, 0.45), (3.4, 3.75)],
                  hello=[(0.75, 1.0)], dizzy=[(0.0, 2.2)], yawn=[(1.05, 1.35)], tail_swish=[(0.3, 0.9)]).items():
    CLIPS[nm].quicker(*q)                                                    # smooth.py: each of these went in steps there
CLIPS['fall-asleep'].quicker((0.62, 1.0))
