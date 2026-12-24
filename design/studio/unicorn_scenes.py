"""The unicorn's halves of the scenes with others. The beats and their times are the kitten's, for the whole cast
(shared-scene-beats.md in the notes); the manner is a well brought up foal's. It greets nose first with its weight held back;
it stares like marble and, beaten, shakes its forelock as if it had not been playing; it bows; it grooms along the crest.

`<scene>-a` walked over, `-b` waited. Both are drawn facing right, so the friend is always on the right. `reach` is how far
its origin stands from the line half way between the two. Near a friend the horn is always tipped away from their face.
"""
import math

import kit as K
from kit_act import act, add, blink, both, bump, hold, wave
from scene_parts import all_feet, bounce, dozing, knock, putter, rooted, RUN
from unicorn_clips import EARS, POSES as P0, SPECIES, TAU, W0, but, clip as _clip, seat
from unicorn_model import LOOKS, SIT, STAND, model  # noqa: F401  (kit_out reads LOOKS and model here)

USES = ('unicorn_model', 'unicorn_poses', 'unicorn_clips', 'unicorn_scenes', 'scene_parts', 'kit_act', 'unicorn_r3')
POSES, CLIPS, REACH = dict(P0), {}, {}
LINE = 132.0                                                             # its nose, when two noses meet: as near the shared 142 as it can
put = putter(model, LINE)
root = lambda p: rooted(p, SIT)
JOY = dict(lid_l=1.0, lid_r=1.0, happy=1.0)
SAD = dict(lid_l=0.0, lid_r=0.0, happy=0.0)
PRICK = dict(ear_l=16.0, ear_r=16.0)


def scene(name, reach, pose, T, a=None, b=None, **k):
    _clip(name, pose, T, a, b, to=CLIPS, note=f'reach {reach:g}', **k)
    REACH[name] = reach


def puffs(*ts):
    """Quick breaths in at the nose."""
    return lambda t: (lambda v: dict(hpitch=2.5 * v, head=(0, 1.2 * v, 1.0 * v), breath=0.7 * v))(sum(bump(t, q, q + 0.16) for q in ts))


# --- sniff: nose first, the weight kept back; a start; and then it is sure ------------------------------------------------------------------
RA, RB = 134.0, 104.0
FACE = dict(hyaw=62.0, hpitch=3.0)
A_IN = but(STAND, hip=(0, 60, -31), chest=(0, 60, 24), chest_p=-2.0, head=(0, 126, 72), **FACE, **PRICK)
B_IN = root(but(SIT, yaw=24.0, chest=(1, 69, 17), head=(3, 130, 46), **FACE, **PRICK))
near = put(A_IN, RA - 8, LINE + 10)
scene('sniff-a', RA, act(2.4, [(0, STAND), (0.16, dict(hyaw=42.0, look=(3.0, 0.0), **PRICK)), (0.52, near), (0.98, {}),
                               (1.10, dict(near, head=(near['head'][0], near['head'][1] + 5, near['head'][2] - 11), hyaw=60.0, wide=1.16, ear_l=-8.0, ear_r=4.0)), (1.42, dict(near, wide=1.0)), (1.76, {}),
                               (2.00, but(STAND, head=(0, 141, 56), hyaw=36.0, hpitch=9.0)), (2.12, dict(JOY, head=(0, 144, 54), hpitch=14.0)), (2.28, {}), (2.5, STAND)], lag=EARS, over=puffs(0.56, 0.72, 0.88, 1.46, 1.62)), 2.5, 'stand', 'stand', fps=30)
scene('sniff-b', RB, seat([(0, SIT), (0.12, dict(look=(5.0, 0.0), **PRICK)), (0.42, root(but(SIT, yaw=12.0, hyaw=36.0, look=(3.0, 0.0), **PRICK))),
                           (0.74, root(but(SIT, yaw=8.0, chest=(-2, 71, 8), chest_p=46.0, head=(-7, 137, 22), hyaw=38.0, hpitch=10.0, wide=1.12, ear_l=-10.0, ear_r=-10.0, look=(2.0, 0.0)))), (1.08, {}),
                           (1.48, put(B_IN, RB - 1, LINE + 10)), (1.80, {}), (2.06, root(but(SIT, yaw=8.0, hyaw=22.0, hroll=-4.0))), (2.16, root(but(SIT, yaw=5.0, hyaw=14.0, hroll=-7.0, **JOY))), (2.5, SIT)], over=both(blink(0.96), puffs(1.54, 1.70))), 2.5, 'sit', 'sit', fps=30)

# --- stare: marble. Beaten, it shakes its forelock and admires something else ----------------------------------------------------------------------
SA = put(but(STAND, chest=(0, 60, 27), head=(0, 124, 66), hyaw=38.0, hpitch=-3.0, lid_l=0.22, lid_r=0.22, look=(3.0, 0.0), **PRICK), RA - 30, 120)
SB = put(but(B_IN, hyaw=38.0, hpitch=-3.0, lid_l=0.22, lid_r=0.22, look=(3.0, 0.0)), RB - 30, 120)
POSES.update({'stare-a': SA, 'stare-b': SB})


def creeping(d):
    return lambda t: (lambda v: dict(head=(0, 0, 4 * v), chest=(0, 0, 1.6 * v), ear_r=-14 * bump(t, d, d + 0.2)))(0.5 - 0.5 * math.cos(TAU * t))


def fling(a, b, s=1.0):
    """The head shaken out, and the forelock after it."""
    return lambda t: dict(hroll=12 * s * wave(t, a, b, 2.5, 0.1), hyaw=5 * s * wave(t - 0.03, a, b, 2.5, 0.1), lock=(15 * s * wave(t - 0.07, a, b, 2.5, 0.1), 0), ear_wl=12 * hold(t, a, b, 0.08), ear_wr=12 * hold(t, a, b, 0.08))


scene('stare_contest-a-in', RA, act(0.6, [(0, STAND), (0.14, dict(hyaw=38.0, wide=1.06)), (0.6, SA)], lag=EARS), 0.6, 'stand', 'stare-a', fps=30)
scene('stare_contest-a-loop', RA, lambda t: add(dict(SA), creeping(0.4)(t)), 1.0, 'stare-a', 'stare-a', loop=True, fps=10)
scene('stare_contest-a-out', RA, act(1.4, [(0, SA), (0.5, {}), (0.80, but(STAND, head=(0, 148, 49), hyaw=30.0, hpitch=18.0, **JOY)), (1.12, dict(SAD, head=(0, 138, 58), hyaw=38.0, hpitch=7.0)), (1.52, {}), (1.62, dict(JOY, hpitch=11.0)), (1.78, {}), (2.0, STAND)], lag=EARS), 2.0, 'stare-a', 'stand', fps=30)
scene('stare_contest-b-in', RB, seat([(0, SIT), (0.14, dict(look=(4.0, 0.0), hyaw=20.0)), (0.6, SB)]), 0.6, 'sit', 'stare-b', fps=30)
scene('stare_contest-b-loop', RB, lambda t: add(dict(SB), creeping(0.7)(t)), 1.0, 'stare-b', 'stare-b', loop=True, fps=10)
scene('stare_contest-b-out', RB, seat([(0, SB), (0.10, dict(wide=1.1, lid_l=0.0, lid_r=0.0)), (0.2, dict(lid_l=1.0, lid_r=1.0, head=(4, 128, 38))),
                                       (0.5, root(but(SIT, yaw=4.0, hyaw=0.0, lid_l=1.0, lid_r=1.0))), (0.80, {}), (0.98, but(SIT, hyaw=-28.0, hpitch=12.0, look=(-3.0, 2.0), ear_r=-14.0)), (1.18, {}), (1.44, but(SIT, hyaw=24.0, look=(3.0, 0.0), hroll=-4.0)), (1.58, dict(JOY)), (1.76, {}), (2.0, SIT)], over=fling(0.42, 0.90)), 2.0, 'stare-b', 'sit', fps=30)

# --- play: the court bow, and up into a bounce; the one that waits bows its head and rears a little where it sits -------------------------------------
RP = 146.0
BOW = but(STAND, hip=(0, 64, -33), hip_p=-14.0, chest=(0, 46, 12), chest_p=-18.0, belly=-2.0, head=(0, 98, 56), hyaw=36.0, hpitch=-2.0, fl=(12, 0, 62), fr=(-12, 6, 6), fr_p=-46.0, tail=(56.0, 0.0), ear_l=-8.0, ear_r=-8.0)
steps = all_feet(STAND, 1.5, 0.24, 6.0)
steps['fl'] = [(0.12, 0.36, 9), (0.94, 1.16, 7)] + steps['fl']
steps['fr'] = [(0.18, 0.44, 9), (0.90, 1.12, 7)] + steps['fr']
hop_a, hop_b = bounce(1.5, 0.24, 17), bounce(1.7, 0.22, 0.0)
SQ = dict(hip=(0, 50, -29), chest=(0, 51, 26), head=(0, 116, 58), fat=1.04, mouth=0.2)
scene('play_bow-a', RP, act(2.2, [(0, STAND), (0.12, dict(head=(0, 142, 55), hpitch=9.0, ear_l=12.0, ear_r=12.0)), (0.52, dict(BOW, look=(3.0, 1.5), mouth=0.2)), (0.88, {}), (1.14, but(STAND, mouth=0.2, **PRICK)),
                                  (1.36, SQ), (1.5, but(STAND, chest=(0, 66, 26), chest_p=6.0, head=(0, 143, 58), hpitch=9.0, mouth=0.5, ear_l=-12.0, ear_r=-12.0)), (1.70, dict(SQ, ear_l=0.0, ear_r=0.0)), (1.95, but(STAND, head=(0, 139, 58), hpitch=8.0)), (2.2, STAND)],
                            steps, path=hop_a, lag=EARS), 2.2, 'stand', 'stand', fps=30, path=hop_a)
NOD = but(SIT, hyaw=24.0, chest=(0, 65, 20), chest_p=30.0, head=(2, 114, 50), hpitch=-8.0, look=(3.0, 1.5), mouth=0.2, **PRICK)
UP = but(SIT, hyaw=22.0, hip=(0, 38, -25), hip_p=50.0, chest=(0, 81, 4), chest_p=58.0, head=(0, 151, 18), hpitch=12.0, mouth=0.5, fl=(13, 40, 34), fr=(-13, 46, 36), fl_p=-52.0, fr_p=-60.0, **PRICK)
scene('play_bow-b', RP, seat([(0, SIT), (0.16, dict(look=(4.0, 0.0), hyaw=22.0, wide=1.08, **PRICK)), (0.48, {}), (0.92, NOD), (1.06, dict(JOY)), (1.24, {}), (1.48, but(SIT, hyaw=22.0, chest=(0, 64, 17), head=(0, 124, 38), **SAD)), (1.7, UP), (1.80, {}),
                              (1.96, but(SIT, hyaw=14.0, chest=(0, 66, 16), head=(0, 127, 38), mouth=0.2)), (2.2, SIT)]), 2.2, 'sit', 'sit', fps=30)

# --- one grooms the other: small nibbles with the lips, working along ------------------------------------------------------------------------------
RGA, RGB = 116.0, 96.0
GA = put(but(A_IN, hyaw=58.0, hpitch=13.0, lid_l=1.0, lid_r=1.0, ear_l=-6.0, ear_r=-10.0), RGA + 20, LINE + 14)      # its chin up, so its lips get there before its brow
GB = root(but(SIT, yaw=12.0, chest=(3, 69, 15), head=(7, 131, 37), hyaw=10.0, hroll=-14.0, hpitch=2.0, ear_l=-12.0, ear_r=-14.0, **JOY))
POSES.update({'groom-a': GA, 'groom-b': GB})


def nibbling(t):
    """Two slow licks up the cheek, like a mare's; a look at how it is taken between them."""
    v = bump(t, 0.08, 0.68) + bump(t, 0.88, 1.48)
    c = sum(math.sin(TAU * (t - a) / 0.6) * bump(t, a, a + 0.6) for a in (0.08, 0.88))
    peep = -hold(t, 0.68, 0.90, 0.07)
    return dict(lid_l=peep, lid_r=peep, tongue=min(1.0, 1.3 * v), mouth=0.12 * v, head=(0, -8 * c, 0), hpitch=-7 * c)


def leaning(t):
    v = bump(t, 0.10, 0.76) + bump(t, 0.90, 1.56)
    return dict(head=(4 * v, 1.0 * v, 0), hroll=-3 * v, chest=(1.5 * v, 0, 0), lean=1.5 * v)


scene('mutual_groom-a-in', RGA, act(0.6, [(0, STAND), (0.2, dict(hyaw=42.0)), (0.34, dict(hyaw=57.0)), (0.6, GA)], lag=EARS), 0.6, 'stand', 'groom-a', fps=30)
scene('mutual_groom-a-loop', RGA, lambda t: add(dict(GA), nibbling(t)), 1.6, 'groom-a', 'groom-a', loop=True, fps=15)
scene('mutual_groom-a-out', RGA, act(0.6, [(0, GA), (0.2, dict(lid_l=0.2, lid_r=0.2)), (0.6, STAND)], lag=EARS), 0.6, 'groom-a', 'stand', fps=30)
scene('mutual_groom-b-in', RGB, seat([(0, SIT), (0.16, dict(look=(4.0, 0.0))), (0.6, GB)]), 0.6, 'sit', 'groom-b', fps=30)
scene('mutual_groom-b-loop', RGB, lambda t: add(dict(GB), leaning(t)), 1.6, 'groom-b', 'groom-b', loop=True, fps=15)
scene('mutual_groom-b-out', RGB, seat([(0, GB), (0.25, dict(hroll=-5.0)), (0.6, SIT)]), 0.6, 'groom-b', 'sit', fps=30)

# --- side by side, cheek to cheek, the horn tipped the other way ----------------------------------------------------------------------------------
CLOSER, SAT = 74.0, 74.0
TA = but(SIT, lean=4.0, chest=(5, 68, 14), head=(16, 129, 34), hroll=-6.0, hpitch=3.0, ear_l=-10.0, ear_r=-10.0, **JOY)
POSES['together'] = TA
OVER = dict(lean=6.5, chest=(7, 67, 14), head=(20, 126, 34), hroll=-3.0)
come = lambda t: (CLOSER * float(K.ease(t / 0.95)), 0.0)

scene('sit_together-a-in', SAT + CLOSER, act(1.2, [
    (0, STAND), (0.30, dict(hyaw=26.0, hip=(0, 58, -29), chest=(0, 61, 25), head=(0, 132, 58))),
    (0.62, dict(yaw=46.0, hyaw=14.0, hip=(0, 48, -28), hip_p=16.0, chest=(0, 65, 20), chest_p=18.0, head=(0, 131, 46), tail=(20.0, 24.0), bl=(20, 0, -14), br=(-20, 0, -12), fl=(12, 0, 36), fr=(-12, 0, 36))),
    (0.80, dict(yaw=22.0, hyaw=6.0, hip=(0, 38, -26), hip_p=32.0, chest=(0, 67, 15), chest_p=34.0, head=(0, 127, 38), lid_l=0.6, lid_r=0.6, tail=(4.0, 40.0))),
    (0.98, but(SIT, head=(3, 134, 34), lid_l=0.4, lid_r=0.4)), (1.24, but(TA, **OVER)), (1.6, TA)],
    dict(br=[(0.04, 0.22, 10), (0.32, 0.50, 9), (0.72, 0.94, 7)], fl=[(0.06, 0.24, 11), (0.36, 0.54, 10), (0.86, 1.06, 6)], bl=[(0.20, 0.38, 10), (0.50, 0.66, 8), (0.76, 0.98, 7)], fr=[(0.22, 0.40, 11), (0.54, 0.70, 9), (0.92, 1.12, 6)]),
    path=come, lag=EARS), 1.6, 'stand', 'together', fps=30, path=come)
scene('sit_together-a-loop', SAT, dozing(TA, 0.0, lambda t: dict(ear_r=-22 * bump(t, 2.1, 2.4), head=(3 * bump(t, 1.2, 2.1), 0, 0), hroll=5 * bump(t, 1.2, 2.1), chest=(1.5 * bump(t, 1.2, 2.1), 0, 0)), up=2.2), 3.0, 'together', 'together', loop=True, fps=10)
back = lambda t: (-CLOSER * float(K.ease((t - 0.3) / 0.62)), 0.0)
scene('sit_together-a-out', SAT, act(1.0, [
    (0, TA), (0.22, dict(SAD, lean=0.0, hroll=0.0, head=(3, 135, 33))), (0.46, dict(yaw=34.0, hyaw=18.0, hip=(0, 40, -26), hip_p=26.0, chest=(0, 66, 18), chest_p=26.0, head=(0, 130, 44), ear_l=0.0, ear_r=0.0, tail=(16.0, 24.0), fl=(12, 0, 38), fr=(-12, 0, 38), bl=(24, 0, -8), br=(-24, 0, -8))),
    (0.70, dict(yaw=68.0, hyaw=30.0, hip=(0, 60, -29), hip_p=-6.0, chest=(0, 58, 24), chest_p=-3.0, head=(0, 122, 60), hpitch=-1.0, tail=(40.0, 4.0), fl=(12, 0, 38), fr=(-12, 0, 31), bl=(14, 0, -36), br=(-14, 0, -29))), (1.0, STAND)],
    dict(fr=[(0.22, 0.40, 9), (0.62, 0.78, 9)], bl=[(0.28, 0.48, 8), (0.64, 0.80, 9)], fl=[(0.36, 0.56, 9), (0.76, 0.92, 9)], br=[(0.40, 0.58, 8), (0.78, 0.94, 9)]), path=back, lag=EARS), 1.0, 'together', 'stand', fps=30, path=back)
nearer = lambda t: (6 * float(K.ease((t - 0.78) / 0.24)), 0.0)
away = lambda t: (-6 * float(K.ease((t - 0.5) / 0.24)), 0.0)
scene('sit_together-b-in', SAT + 6, seat([(0, SIT), (0.2, dict(hyaw=28.0, look=(4.0, 0.0), **PRICK)), (0.66, dict(hyaw=18.0)), (0.88, but(SIT, hyaw=8.0, lean=-3.0, hip=(0, 40, -25), chest=(-2, 71, 14), head=(-3, 137, 33))), (1.28, but(TA, **OVER)), (1.6, TA)]), 1.6, 'sit', 'together', fps=30, path=nearer)
scene('sit_together-b-loop', SAT, dozing(TA, 0.85, lambda t: dict(tail=(0, 14 * wave(t, 0.1, 1.0, 1, 0.3)), ear_l=-12 * bump(t, 2.4, 2.7), head=(3 * bump(t, 1.4, 2.3), 0, 0), hroll=5 * bump(t, 1.4, 2.3)), up=2.2), 3.0, 'together', 'together', loop=True, fps=10)
scene('sit_together-b-out', SAT, seat([(0, TA), (0.36, dict(lid_l=0.2, lid_r=0.2, happy=0.0, hroll=0.0, lean=2.0)), (0.6, but(SIT, lean=3.0, hip=(0, 40, -25), chest=(2, 71, 14), head=(3, 137, 33))), (1.0, SIT)]), 1.0, 'together', 'sit', fps=30, path=away)


# --- bump: a start, one skip back on all four, a snort, and its dignity again -------------------------------------------------------------------------
OFF = 0.24                                                              # their heads part


def bumped(late, side):
    a, b = OFF, OFF + 0.34 + late
    go = lambda t: (knock(t) if t < OFF else RUN + 15.0 - 57 * float(K.ease((t - OFF) / (0.32 + late))) + 36 * float(K.ease((t - 1.52 - late) / 0.32)) - 26 * float(K.ease((t - 2.14 - late) / 0.28)), (18 - 100 * late) * max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0)
    feet = {f: [(a, b, [((a + b) / 2, (STAND[f][0], 14 if f[0] == 'f' else 9, STAND[f][2] + (6 if f[0] == 'f' else 14)), -20)])] for f in ('fl', 'fr', 'bl', 'br')}
    for f, (p, q) in dict(fr=(1.52, 2.08), bl=(1.56, 2.12), fl=(1.66, 2.22), br=(1.70, 2.26)).items():      # a step up to its friend, and back
        feet[f] += [(p + late, p + 0.16 + late, 8), (q + late, q + 0.15 + late, 7)]
    f = act(2.5, [(0, W0), (0.10, but(STAND, hyaw=46.0, head=(0, 134, 58))), (0.12, dict(lid_l=1.0, lid_r=1.0, tight=1.0)),      # it does not see it coming
                  (OFF - 0.01, but(STAND, hyaw=44.0, head=(0, 130, 49), chest=(0, 60, 15), hip=(0, 60, -31), fat=1.05, lid_l=1.0, lid_r=1.0, tight=1.0, ear_l=-22.0, ear_r=-22.0)),
                  (0.32 + late, dict(lid_l=0.0, lid_r=0.0, tight=0.0, wide=1.16)), (0.41 + late, but(STAND, hyaw=34.0, hip=(0, 57, -26), hip_p=10.0, chest=(0, 67, 23), chest_p=12.0, head=(0, 146, 48), hpitch=11.0, wide=1.16, ear_l=-14.0, ear_r=-14.0)),
                  (0.65 + late, but(STAND, hyaw=32.0, hip=(0, 50, -30), chest=(0, 51, 24), head=(0, 119, 56), hpitch=-1.0, fat=1.05, wide=1.14)), (0.83 + late, but(STAND, hyaw=32.0, head=(0, 139, 57), hpitch=8.0)),
                  (1.13 + late, but(STAND, hyaw=30.0, head=(0, 134, 58), lid_l=1.0, lid_r=1.0)), (1.30 + late, but(STAND, hyaw=32.0, head=(0, 139, 57), hpitch=8.0, look=(3.0, 0.0))),
                  (1.78 + late, but(STAND, chest=(0, 60, 30), hip=(0, 60, -28), head=(0, 133, 68), hyaw=42.0, hpitch=3.0, look=(2.0, 0.0), **PRICK)), (1.90 + late, dict(JOY, head=(0, 126, 69), hpitch=-6.0)), (2.08 + late, dict(head=(0, 136, 67), hpitch=5.0)),      # its best curtsy
                  (2.3, but(STAND, **JOY)), (2.5, STAND)],
            feet, path=go, lag=EARS, over=fling(0.85 + late, 1.21 + late, 0.8 * side))
    return f, go


for h, late, side in (('a', 0.0, 1), ('b', 0.06, -1)):
    f, g = bumped(late, side)
    scene('bump-' + h, 121.0 + RUN, f, 2.5, None, 'stand', fps=30, path=g)

# --- panda_snuggle: the panda (`-a` in panda_scenes.py) lets its whole weight over; it props it up, and is pleased about it --------------------------------
SNUG_REACH = 78.0
B_SNUG = but(SIT, lean=0.0, chest=(4, 67, 15), head=(8, 124, 37), hroll=-9.0, hpitch=-1.0, ear_l=-16.0, ear_r=-10.0, tail=(-2.0, 52.0), **JOY)
B_FIRE = dict(B_SNUG, hyaw=-26.0, hroll=-10.0, happy=0.0, lid_l=0.22, lid_r=0.22, look=(-2.0, -1.0))
POSES.update({'snug-b': B_SNUG, 'snug-b-fire': B_FIRE})


def under(P, amt=0.8):
    def f(t):
        v = float(K.ease(t / 1.7)) if t < 1.7 else 1 - float(K.ease((t - 1.7) / 2.3))
        n = bump(t, 1.95, 2.95) if P['happy'] > 0.5 else 0.0             # it answers the nuzzle, a fifth of a second behind
        return add(dict(P), dict(breath=1.6 * v * amt, chest=(1.5 * n, 2.4 * v, 0), hip=(0, 0.8 * v, 0), head=(4.0 * n, 4.5 * v - 1.5 * n, 0), hroll=7.0 * n, ear_l=12 * bump(t, 3.3, 3.6)))
    return f


scene('panda_snuggle-b-in', SNUG_REACH, seat([
    (0, SIT), (0.3, dict(hyaw=30.0, look=(4.0, 0.0), **PRICK)), (0.8, dict(wide=1.08)), (1.2, dict(hyaw=8.0, look=(1.0, 0.0), wide=1.0)), (1.85, dict(hyaw=4.0, look=(3.0, 1.0))),
    (2.05, dict(lean=-6.0, hip=(0, 36, -25), chest=(-3, 66, 14), head=(-6, 126, 35), hroll=-9.0, wide=1.12, ear_l=-8.0, ear_r=-8.0)), (2.6, dict(B_SNUG, lid_l=0.3, lid_r=0.3, happy=0.0)), (3.0, dict(lid_l=0.5, lid_r=0.5)), (3.4, B_SNUG)]), 3.4, 'sit', 'snug-b', fps=15)
scene('panda_snuggle-b-loop', SNUG_REACH, under(B_SNUG), 4.0, 'snug-b', 'snug-b', loop=True, fps=10)
scene('panda_snuggle-b-fire-in', SNUG_REACH, seat([(0, B_SNUG), (0.25, dict(happy=0.0, lid_l=0.4, lid_r=0.4)), (0.8, B_FIRE)]), 0.8, 'snug-b', 'snug-b-fire', fps=15)
scene('panda_snuggle-b-fire', SNUG_REACH, lambda t: add(under(B_FIRE)(t), blink(1.2)(t)), 4.0, 'snug-b-fire', 'snug-b-fire', loop=True, fps=10)
scene('panda_snuggle-b-fire-out', SNUG_REACH, seat([(0, B_FIRE), (0.4, dict(lid_l=0.8, lid_r=0.8, hyaw=-8.0)), (0.8, B_SNUG)]), 0.8, 'snug-b-fire', 'snug-b', fps=15)
scene('panda_snuggle-b-out', SNUG_REACH, seat([(0, B_SNUG), (0.4, dict(happy=0.0, lid_l=0.2, lid_r=0.2)), (0.8, but(SIT, hyaw=30.0, look=(3.0, 0.0), **PRICK)), (1.2, {}), (1.6, SIT)], over=blink(1.0)), 1.6, 'snug-b', 'sit', fps=15)
