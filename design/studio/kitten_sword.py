"""The kitten with the toy sword in both paws: the same twelve clips as the otter's, the squirrel's and the panda's (ottsq_sword.py says what
each is, and godot/critters/sword_drawn.gd chooses among them), in the kitten's own poses. Up on its hind legs it is light and proud of itself:
quick little steps, tail out behind for balance.
"""
import math

import kitten_clips as P
import ottsq_sword as S0
from kit import ease, unit, v3
from kit_act import add, blink, hold
from kit_out import Clip
from kitten_clips import LOOKS, SPECIES, TAIL, but  # noqa: F401
from kitten_model import SIT, STAND
from kitten_model import model as _model
from ottsq_tools import HANDS, move, rest, speeds
from scene_parts import faced
from transition import steady

USES = ('kitten_model', 'kitten_poses', 'kitten_clips', 'kitten_sword', 'ottsq_sword', 'ottsq_tools', 'scene_parts', 'kit_act')
BIG, TAU = 1.15, 2 * math.pi                                                               # how big the sword is for it
S0.BIG['kitten'] = BIG
S0.ON_BACK['kitten'] = ((30, 13, -56), (0.06, -0.10, -1))
S0.ON_GROUND['kitten'] = ((-20, 24, 80), (1, 0.05, 0.1))
model = S0.hands(_model)
ahead = S0.ahead
CLIPS = {}
hy = lambda p, d: tuple(a + b for a, b in zip(p, d))
mix = lambda a, b, w: tuple(p * (1 - w) + q * w for p, q in zip(a, b))


def between(p, q, w, **k):
    """Part of the way from one pose to another."""
    return but({n: mix(p[n], q[n], w) if isinstance(p[n], tuple) else p[n] * (1 - w) + q[n] * w for n in p}, **k)


def clip(name, pose, T, a=None, b=None, **k):
    CLIPS[name] = Clip(faced(name, pose), T, a, b, **k)


def holding(p, at, up, **k):
    return but(S0.holding(p, at, up), sw_s=BIG, fl_e=0.55, fr_e=0.55, **k)


UPRIGHT = but(STAND, yaw=62.0, hyaw=30.0, hip=(0, 53, -8), hip_p=72.0, chest=(0, 91, 3), chest_p=82.0, fat=1.05, head=(0, 156, 14), hpitch=5.0,
              bl=(20, 0, 14), br=(-20, 0, 4), bl_w=12.0, br_w=12.0, tail=(-34, -8, 22, 56), tail_w=(4, 8, 12, 16))
G = holding(UPRIGHT, (0, 72, 56), ahead(44))
S = holding(but(SIT, chest=(0, 76, 4), chest_p=70.0, head=(0, 143, 20)), (5, 50, 62), (math.sin(math.radians(52)), math.cos(math.radians(52)), 0.12))
D = but(STAND, **S0.on_back('kitten', STAND), hl=0.0, hr=0.0, sw_s=BIG)
_at, _up = S0.ON_GROUND['kitten']
L = but(SIT, sw_at=_at, sw_up=tuple(unit(v3(_up))), hl=0.0, hr=0.0, sw_s=BIG)


# --- standing with it, and sitting --------------------------------------------------------------------------------------------------
def living(T, h, t0, tilt, look):
    """A breath, the blade with it; the tail's slow swing; and once it looks up at the point and is pleased with it."""
    b, tail = P.breathe(T, 1, 1.0, 1.6), P.sway(T, 6)

    def f(t):
        q, k = b(t), hold(t, t0, t0 + 1.2, 0.25)
        return dict(q, **tail(t), sw_at=(0, h * q['breath'], 0), hpitch=4.0 * k, hroll=tilt * k, look=(look[0] * hold(t, t0, t0 + 1.2, 0.1), look[1] * hold(t, t0, t0 + 1.2, 0.1)))
    return f


clip('guard-rest', rest(G, living(3.0, 1.0, 0.9, -3.0, (1.6, 1.2)), blink(2.5)), 3.0, 'guard', 'guard', loop=True, fps=10)
clip('guard-sit-rest', rest(S, living(3.0, 1.0, 1.0, 4.0, (1.8, 0.4)), blink(0.5)), 3.0, 'guard-sit', 'guard-sit', loop=True, fps=10)

# --- the march: quick and light, knees up, the tail swinging against the steps --------------------------------------------------------
STRIDE, T, DUTY = 72.0, 0.54, 0.58                                          # 45 px a second, as it walks
SPEED = STRIDE / T
_cs, _sn = math.cos(math.radians(G['yaw'])), math.sin(math.radians(G['yaw']))


def march(t):
    u, p = (t / T) % 1.0, dict(G)
    for f, ph in (('bl', 0.0), ('br', 0.5)):
        q, sd = (u + ph) % 1.0, 1 if f == 'bl' else -1
        if q < DUTY:
            s, y, a = STRIDE * DUTY * (0.5 - q / DUTY), 0.0, 0.0
        else:
            v = (q - DUTY) / (1 - DUTY)
            s, y = STRIDE * DUTY * (float(ease(v)) - 0.5), 19.0 * math.sin(math.pi * v) ** 0.9
            a = -32 * math.sin(math.pi * min(1, v * 1.6)) + 16 * math.sin(math.pi * max(0, v - 0.45) / 0.55)
        p[f] = (sd * 16 + s * _cs, y, 4 + s * _sn)                        # along the way it goes, which is not quite the way it faces
        p[f + '_p'], p[f + '_w'] = a, 6.0
    down, over = math.cos(2 * TAU * (u - 0.04)), math.cos(TAU * (u - 0.30))      # lowest as a foot lands; over the foot that is down
    late = math.cos(2 * TAU * (u - 0.15))
    p['hip'], p['chest'], p['head'] = hy(G['hip'], (3.6 * over, -3.4 * down, 3)), hy(G['chest'], (3.0 * over, -3.8 * down, 6)), hy(G['head'], (2.0 * over, -3.2 * late, 9))
    p['hip_w'], p['chest_w'] = 7.0 * math.cos(TAU * u), -5.0 * math.cos(TAU * u)
    p['lean'], p['hroll'], p['hpitch'] = 3.4 * over, -2.4 * over, G['hpitch'] + 1.6 * late
    p['ear_l'] = p['ear_r'] = 4.0 * math.cos(2 * TAU * (u - 0.22))
    p['tail'] = tuple(v + a * math.cos(2 * TAU * (u - d)) for v, a, d in zip(G['tail'], (2, 3, 4, 7), (0.1, 0.18, 0.28, 0.4)))
    p['tail_w'] = tuple(v + a * math.cos(TAU * (u - d)) for v, a, d in zip(G['tail_w'], (3, 7, 11, 16), (0.1, 0.2, 0.32, 0.45)))
    p['sw_at'], p['sw_up'] = hy(G['sw_at'], (2.2 * over, -3.4 * late, 6)), ahead(46 + 4.0 * late)
    return p


M = march(0)
clip('march', march, T, 'march', 'march', loop=True, fps=30, path=lambda t: (SPEED * t, 0.0))
_go, _stop = speeds((0, 0), (0.10, 0), (0.42, SPEED)), speeds((0, SPEED), (0.30, 0), (0.46, 0))
clip('march-start', move(0.42, [(0, G), (0.12, dict(hip=hy(G['hip'], (-3, -4, 1)), chest=hy(G['chest'], (-2, -5, 4)), head=hy(G['head'], (-2, -6, 6)), lean=-2.0, sw_up=ahead(52))), (0.42, M)],
                         dict(bl=[(0.11, 0.39, 18)], br=[(0.02, 0.12, 4)]), path=_go, own=HANDS, lag=TAIL), 0.42, 'guard', 'march', fps=30, path=_go)
clip('march-stop', move(0.46, [(0, M), (0.16, dict(hip=hy(G['hip'], (0, -4, 2)), chest=hy(G['chest'], (0, -6, 5)), head=hy(G['head'], (0, -8, 9)), hpitch=1.0, lean=0.0, hroll=0.0, sw_up=ahead(54), ear_l=8.0, ear_r=8.0)),
                               (0.32, but(G, chest=hy(G['chest'], (0, 2, -1)), head=hy(G['head'], (0, 3, -2)), sw_up=ahead(41), ear_l=-4.0, ear_r=-4.0)), (0.46, G)],
                        dict(br=[(0.04, 0.23, 14)], bl=[(0.24, 0.40, 5)]), path=_stop, own=HANDS, lag=TAIL), 0.46, 'march', 'guard', fps=30, path=_stop)

# --- round to the other way, through facing us: the face first, little steps on the spot. The point goes down and round under its chin ----
_F = but(G, yaw=0.0, hyaw=-8.0, chest_w=-8.0, hip_w=6.0, bl=(21, 0, 8), br=(-21, 0, 8), sw_at=(0, 73, 58), sw_up=tuple(unit(v3(0.10, -0.60, 0.78))), sw_s=0.0, tail_w=(20, 34, 46, 56))
_B = dict(P.mirror(G), sw_at=(-G['sw_at'][0], *G['sw_at'][1:]), sw_up=(-G['sw_up'][0], *G['sw_up'][1:]), hl=G['hr'], hr=G['hl'], sw_s=-G['sw_s'])
clip('guard-turn', move(0.85, [
    (0, G), (0.13, dict(hyaw=6.0, chest_w=-8.0, look=(-3.0, 0.0), hip=hy(G['hip'], (0, -3, 0)), chest=hy(G['chest'], (0, -4, 0)), head=hy(G['head'], (-2, -5, 0)), lean=2.0)),
    (0.28, dict(yaw=30.0, hyaw=0.0, sw_at=(5, 73, 57), sw_up=tuple(unit(v3(0.75, -0.36, 0.50))))), (0.42, _F), (0.54, dict(yaw=-26.0, hyaw=-20.0, sw_at=(-5, 73, 57), sw_up=tuple(unit(v3(-0.75, -0.36, 0.50))))),
    (0.67, but(_B, yaw=-52.0, hyaw=-34.0, hip=hy(_B['hip'], (0, -3, 0)), chest=hy(_B['chest'], (0, -3, 0)), chest_w=-4.0, lean=-2.0)), (0.85, _B)],
    dict(br=[(0.08, 0.28, 9), (0.44, 0.62, 9)], bl=[(0.25, 0.42, 9), (0.60, 0.78, 7)]), own=HANDS, lag=TAIL, over=blink(0.38, d=0.24)), 0.85, 'guard', 'back:guard', fps=30)
CLIPS['guard-turn'].pose = (lambda f: lambda t: but(f(t), light=1 if t < 0.37 else -1, sun=1 - 2 * float(ease((t - 0.14) / 0.52))))(CLIPS['guard-turn'].pose)      # the light changes sides while the eyes are shut

# --- down on to its bottom with it, and up -------------------------------------------------------------------------------------------
_half = between(S, G, 0.45, yaw=32.0, hyaw=14.0, hip=(0, 46, -14), hip_p=58.0, chest=(0, 80, 6), chest_p=74.0, head=(0, 143, 22), bl=(32, 0, 16), br=(-34, 0, 14), sw_up=tuple(unit(v3(S['sw_up']) + v3(G['sw_up']))))
clip('guard-down', move(0.75, [
    (0, G), (0.11, dict(hyaw=18.0, chest=hy(G['chest'], (0, 2, 0)), head=hy(G['head'], (0, 3, 0)))), (0.34, _half),
    (0.47, but(S, hip=(0, 43, -16), chest=(0, 68, 7), head=(0, 131, 25), hpitch=1.0, sw_at=(5, 44, 63), fat=1.05, ear_l=-10.0, ear_r=-10.0)), (0.60, but(S, chest=hy(S['chest'], (0, 2, 0)), head=hy(S['head'], (0, 3, -1)), ear_l=4.0, ear_r=4.0)), (0.75, S)],
    dict(bl=[(0.08, 0.30, 8)], br=[(0.24, 0.46, 8)]), own=HANDS, lag=TAIL), 0.75, 'guard', 'guard-sit', fps=30)
clip('guard-up', move(0.72, [
    (0, S), (0.13, but(S, hyaw=14.0, hip=(0, 44, -14), chest=(0, 69, 9), head=(0, 132, 27), hpitch=1.0, sw_at=(5, 46, 64), ear_l=-6.0, ear_r=-6.0)), (0.35, _half),
    (0.53, but(G, chest=hy(G['chest'], (0, 4, -1)), head=hy(G['head'], (0, 6, -2)), sw_at=hy(G['sw_at'], (0, 4, 0)), sw_up=ahead(40), ear_l=5.0, ear_r=5.0)), (0.72, G)],
    dict(br=[(0.15, 0.37, 8)], bl=[(0.32, 0.54, 8)]), own=HANDS, lag=TAIL), 0.72, 'guard-sit', 'guard', fps=30)

# --- sitting: it bows and lays it down in front, lets go, sits up. And the other way about --------------------------------------------
_bow = but(S, hip=(0, 46, -20), hip_p=26.0, chest=(0, 58, 20), chest_p=40.0, head=(0, 108, 50), hpitch=-8.0, look=(0.0, -3.0), sw_at=hy(_at, (0, 3, -2)), sw_up=L['sw_up'], lid_l=0.12, lid_r=0.12)
_over = but(S, chest=(0, 68, 12), chest_p=58.0, head=(0, 128, 34), hpitch=-3.0, look=(0.0, -2.0), sw_at=mix(S['sw_at'], _at, 0.42), sw_up=tuple(unit(v3(0.86, 0.50, 0.14))))
_open = but(_bow, hl=0.0, hr=0.0, sw_at=_at, fl=(24, 24, 60), fr=(-24, 22, 62), chest=(0, 63, 14), head=(0, 120, 38), chest_p=50.0, hpitch=-3.0, fl_e=0.2, fr_e=0.2)
clip('sword-down', move(1.0, [
    (0, S), (0.08, dict(look=(1.0, -2.0))), (0.26, _over), (0.46, _bow), (0.55, but(_bow, sw_at=_at, head=hy(_bow['head'], (0, -2, 0)))), (0.66, _open),
    (0.86, but(L, chest=(0, 74, 5), head=(0, 143, 22), hpitch=8.0, ear_l=4.0, ear_r=4.0)), (1.0, L)], own=HANDS, lag=TAIL), 1.0, 'guard-sit', 'sit', fps=30)
clip('sword-up', move(0.95, [
    (0, L), (0.10, dict(look=(0.0, -3.0), hpitch=2.0)), (0.34, but(_open, chest=_bow['chest'], head=_bow['head'], hpitch=-8.0)), (0.44, but(_bow, sw_at=_at)), (0.52, _bow), (0.70, _over),
    (0.83, but(S, chest=hy(S['chest'], (0, 3, -2)), head=hy(S['head'], (0, 5, -3)), sw_at=hy(S['sw_at'], (0, 7, 1)), hpitch=9.0, look=(1.0, 0.5), ear_l=4.0, ear_r=4.0)), (0.95, S)], own=HANDS, lag=TAIL), 0.95, 'sit', 'guard-sit', fps=30)
for _n in ('sword-down', 'sword-up'):                                   # both paws are this side of the sword from first to last
    CLIPS[_n].pose = lambda t, f=CLIPS[_n].pose: but(f(t), sw_low=1.0)

# --- from all fours: up on its hind legs, the near paw takes it from its side, and the blade goes down and round under its chin to in front ----
_up1 = between(D, G, 0.5, yaw=80.0, hyaw=30.0, hip_p=34.0, chest_p=42.0, hpitch=6.0, hl=0.0, hr=0.0, fr=(-32, 60, 18), fl=(18, 54, 44), fr_e=0.2, fl_e=0.3, sw_s=BIG, bl=(18, 0, -14), br=(-18, 0, -12))
_up1 = but(_up1, sw_at=(-30, 62, -22), sw_up=ahead(258))                                    # the blade stays level as its back does not, or the point went into the floor
_up2 = but(G, yaw=74.0, hyaw=16.0, hip=hy(G['hip'], (0, -3, -2)), hip_p=64.0, chest=hy(G['chest'], (0, -5, 2)), chest_p=70.0, chest_w=-16.0, head=hy(G['head'], (0, -5, 5)), hpitch=3.0, look=(-2.5, -1.0), hr=1.0, hl=0.0, fl=(18, 60, 50), fl_e=0.4, fr_e=0.1)
_up2 = but(_up2, sw_at=(-36, 76, -10), sw_up=ahead(248))
_pull = but(_up2, chest_w=-20.0, sw_at=(-42, 92, -4), sw_up=ahead(218))                       # it comes free
_low1 = but(_up2, chest_w=-4.0, hyaw=20.0, sw_at=(-42, 86, 14), sw_up=ahead(138, -0.25), look=(-1.0, -2.0))
_low2 = but(G, chest_w=4.0, hyaw=26.0, hl=0.35, sw_at=(-28, 76, 42), sw_up=ahead(96, -0.2), look=(1.0, -2.0))
clip('sword-out', move(1.10, [
    (0, D), (0.10, but(D, hip=hy(STAND['hip'], (0, -4, -2)), chest=hy(STAND['chest'], (0, -6, -2)), head=hy(STAND['head'], (0, -8, -2)), ear_l=-6.0, ear_r=-6.0)), (0.28, _up1), (0.42, _up2), (0.51, _pull), (0.62, _low1), (0.71, _low2),
    (0.82, but(G, chest_w=-6.0, hpitch=10.0, mouth=0.30, chest=hy(G['chest'], (0, 5, 3)), head=hy(G['head'], (0, 7, 2)), sw_at=hy(G['sw_at'], (0, 7, 6)), sw_up=ahead(35))),      # en garde!
    (0.95, but(G, chest_w=-3.0, mouth=0.22, hip=hy(G['hip'], (0, -3, 0)), chest=hy(G['chest'], (0, -4, 1)), head=hy(G['head'], (0, -5, 1)), sw_at=hy(G['sw_at'], (0, -4, 2)), sw_up=ahead(52))), (1.10, G)],
    dict(fl=[(0.02, 0.30, 12)], fr=[(0.06, 0.30, 12)], bl=[(0.10, 0.32, 8)], br=[(0.30, 0.48, 8)]), own=dict(fl=[(0.02, 99, 0.12)], fr=[(0.06, 99, 0.12)]), lag=TAIL), 1.10, 'stand', 'guard', fps=30)
clip('sword-away', move(1.10, [
    (0, G), (0.10, but(G, sw_at=hy(G['sw_at'], (0, 3, 3)), sw_up=ahead(36))), (0.24, _low2), (0.34, _low1), (0.45, _pull), (0.54, _up2), (0.62, but(_up2, hr=0.0, fr=(-36, 66, 4), look=(0.0, 0.0), hyaw=20.0)),
    (0.80, _up1), (0.96, but(D, hip=hy(STAND['hip'], (0, -4, 2)), chest=hy(STAND['chest'], (0, -6, 0)), head=hy(STAND['head'], (0, -8, 2)), ear_l=-6.0, ear_r=-6.0)), (1.10, D)],
    dict(fl=[(-0.5, 0.92, [(0.0, G['fl'], 0.0), (0.72, (18, 24, STAND['fl'][2]), -20.0)])], fr=[(-0.5, 0.97, [(0.0, G['fr'], 0.0), (0.74, (-18, 26, STAND['fr'][2]), -20.0)])], bl=[(0.62, 0.84, 8)], br=[(0.74, 0.92, 8)]),
    own=dict(fl=[(-1, 0.78, 0.10)], fr=[(-1, 0.82, 0.10)]), lag=TAIL), 1.10, 'guard', 'stand', fps=30)
S0.glued(CLIPS, 'kitten', ('sword-out', 0.0, 0.06), ('sword-away', 1.04, 1.10))

for _n in ('guard-down', 'guard-up', 'sword-out', 'sword-away'):
    CLIPS[_n].pose = steady(_model, CLIPS[_n].pose, CLIPS[_n].T)

POSES = {'guard': G, 'guard-sit': S, 'march': M, 'stand': STAND, 'sit': SIT}
