"""The hedgehog's halves of its scenes with others (the beats are shared with every critter; the times are theirs).

`<scene>-a` walked over, `<scene>-b` waited; both are drawn facing right. A clip's `reach` is how far its origin stands from
the line half way between the two, so the game puts two critters reach + reach apart.
"""
import kit as K
from kit_act import act, blink, both, bump
from kit_out import Clip
from hedgehog_clips import ALL4, CREEP, LOOKS, NOSE, PEEK, ROUND, but, go, model, sniff  # noqa: F401  (kit_out reads LOOKS and model here)
from hedgehog_model import BALL, SIT, STAND

SPECIES, USES = 'hedgehog', ('hedgehog_model',)
POSES, CLIPS, REACH = dict(stand=STAND, sit=SIT, ball=BALL, peek=PEEK), {}, {}


def scene(name, reach, pose, T, a=None, b=None, **k):
    CLIPS[name], REACH[name] = Clip(pose, T, a, b, note=f'reach {reach}', **k), reach


# --- the kitten comes to say hello; the hedgehog is no longer in ------------------------------------------------------------------
def patted(t, a):
    """Rolled back by a paw, and back again."""
    s = t - a
    return 13 * float(K.ease(s / 0.10)) * (1 - float(K.ease((s - 0.10) / 0.34))) - 4 * bump(t, a + 0.40, a + 0.66) if s > 0 else 0.0


WARY = go(STAND, hip=(0, 35, -30), round=26.0, brow=0.30, Q=0.62, hpitch=0.0, hyaw=46.0, wide=1.12, look=(3.0, 1.5), ear_l=-20.0, ear_r=-20.0, nod=(0, -2, -5))
CROSS = but(CREEP, hyaw=46.0, hip=(0, 30, -28), Q=0.8)
JAB = lambda t: (26 * float(K.ease((t - 0.70) / 0.16)), 5 * bump(t, 0.72, 0.86))                                          # at the kitten, and it stays there: the ball ends up within reach of a paw
scene('hedgehog_defence-a', 62.0, act(3.6, [
    (0, STAND), (0.14, dict(hyaw=46.0, hpitch=7.0, look=(3.0, 1.5), ear_l=12.0, ear_r=12.0)), (0.34, WARY), (0.46, CROSS), (0.70, but(CROSS, hpitch=-20.0)),
    (0.78, but(CROSS, hpitch=-24.0, Q=1.0, brow=1.0, hip=(0, 31, -22), fat=1.05)),                                  # the prick: every quill up, and a jab forward
    (0.90, but(CREEP, yaw=80.0, hyaw=44.0, trunk=20.0, round=84.0, hood=0.8, brow=1.0, ball=0.28, hpitch=-50.0, head=(0, 34, 20), Q=0.95)), (1.00, but(ROUND, yaw=66.0, hyaw=56.0, trunk=44.0)),
    (1.09, but(BALL, ball=0.93, fat=0.96, yaw=58.0, hyaw=56.0, trunk=56.0)), (1.16, but(BALL, fat=0.93, yaw=52.0, hyaw=52.0, trunk=66.0)), (1.28, but(BALL, fat=1.04, yaw=47.0, hyaw=47.0)), (1.44, BALL),
    (2.86, {}), (2.92, but(NOSE, ball=0.94, brow=1.0, head=(0, 27, 6))), (3.10, NOSE), (3.28, {}), (3.44, PEEK), (3.6, PEEK)],
    {**{f: [(0.70, 0.86, 4), (0.88, 1.02, 2), (1.05, 3.6, 0.1)] for f in ('fl', 'fr')}, **{f: [(0.72, 0.87, 4), (0.90, 1.02, 2), (1.05, 3.6, 0.1)] for f in ('bl', 'br')}},
    over=both(lambda t: dict(trunk=patted(t, 2.24) + patted(t, 2.46), hip=(0, 0, -0.5 * (patted(t, 2.24) + patted(t, 2.46))), Q=0.12 * bump(t, 2.48, 2.8) - 0.10 * bump(t, 1.6, 2.1), fat=0.03 * bump(t, 1.5, 2.1)),
              sniff((0.12, 0.40)), sniff((3.10, 3.36), up=3.0)), path=JAB), 3.6, 'stand', 'peek', path=JAB)
