"""The panda's halves of a greeting and a stare with somebody very small (a hedgehog), named as the ordinary ones with `-low`.
The beats and their times are the same (panda_scenes.py). On all fours its elbows go down; sitting, it folds over its own stomach. Its reach is longer for it."""
from kit_act import act, add, blink, both
from kit_out import Clip
from panda_clips import EARS, POSES as P0, SPECIES, but, seat, shaking  # noqa: F401
from panda_model import LOOKS, SIT, STAND, model  # noqa: F401  (kit_out reads LOOKS and model here)
from panda_scenes import JOY, SNIFFS, creeping, faced, put, root

USES = ('panda_model', 'panda_poses', 'panda_clips', 'panda_scenes', 'panda_low', 'scene_parts', 'kit_act')
POSES, CLIPS, REACH = dict(P0), {}, {}


def scene(name, reach, pose, T, a=None, b=None, **k):
    CLIPS[name], REACH[name] = Clip(faced(name, pose), T, a, b, note=f'reach {reach:g}', **k), reach


RA, RB = 150.0, 124.0
DOWN = but(STAND, hip=(0, 63, -29), hip_p=-10.0, chest=(0, 48, 30), chest_p=-6.0, head=(0, 70, 78), hyaw=62.0, hpitch=2.0, fl=(26, 0, 40), fr=(-26, 0, 50))
OVER = root(but(SIT, yaw=26.0, hip=(0, 44, -12), hip_p=50.0, chest=(2, 68, 22), chest_p=46.0, head=(6, 90, 62), hyaw=62.0, hpitch=0.0))
PERK = dict(ear_l=8.0, ear_r=8.0)
FORWARD = lambda a: dict(fl=[(a, a + 0.18, 6)], fr=[(a + 0.10, a + 0.28, 6)])                      # a paw at a time: out as it goes down, and home as it comes up


def there(a, b):
    return {f: FORWARD(a)[f] + FORWARD(b)[f] for f in ('fl', 'fr')}


# --- a greeting -------------------------------------------------------------------------------------------------------------------
scene('sniff-a-low', RA, act(2.5, [(0, STAND), (0.16, dict(hyaw=42.0, look=(3.0, -2.0), **PERK)), (0.5, but(put(DOWN, RA - 1, 40), **PERK)), (1.70, {}),
                                   (2.00, but(STAND, head=(0, 115, 61), hyaw=36.0, hpitch=3.0, look=(3.0, -2.0))), (2.12, dict(JOY, head=(0, 119, 58), hpitch=9.0)), (2.28, dict(head=(0, 114, 61), hpitch=5.0)), (2.5, STAND)],
                             there(0.16, 1.68), lag=EARS, over=SNIFFS(0.6, 0.9, 1.2, 1.5)), 2.5, 'stand', 'stand', fps=30)
scene('sniff-b-low', RB, seat([(0, SIT), (0.12, dict(look=(5.0, -1.0))), (0.42, root(but(SIT, yaw=12.0, hyaw=36.0, hpitch=3.0, look=(3.0, -2.0), **PERK))),
                               (0.74, root(but(SIT, yaw=8.0, hip_p=70.0, chest=(-4, 95, -6), chest_p=92.0, head=(-10, 138, 10), hyaw=38.0, hpitch=2.0, hroll=-6.0, wide=1.08, ear_l=-10.0, ear_r=-10.0, look=(2.0, -2.0)))), (1.02, {}),
                               (1.48, but(put(OVER, RB - 1, 38), ear_l=5.0, ear_r=5.0)), (1.78, {}), (2.10, root(but(SIT, yaw=8.0, hyaw=22.0, hroll=4.0))), (2.20, root(but(SIT, yaw=5.0, hyaw=14.0, hroll=7.0, **JOY))), (2.5, SIT)],
                              over=both(blink(0.92), SNIFFS(1.52, 1.66))), 2.5, 'sit', 'sit', fps=30)

# --- a stare, eye to eye ------------------------------------------------------------------------------------------------------------
GLARE = dict(hyaw=38.0, hpitch=-4.0, lid_l=0.22, lid_r=0.22, ear_l=10.0, ear_r=10.0, look=(3.0, 0.0))
SA, SB = put(but(DOWN, **GLARE), RA - 34, 40), put(but(OVER, **GLARE), RB - 32, 38)
POSES.update({'stare-a-low': SA, 'stare-b-low': SB})
scene('stare_contest-a-low-in', RA, act(0.6, [(0, STAND), (0.14, dict(hyaw=38.0, wide=1.06, look=(2.0, -2.0))), (0.6, SA)], FORWARD(0.14), lag=EARS), 0.6, 'stand', 'stare-a-low', fps=30)
scene('stare_contest-a-low-loop', RA, lambda t: add(dict(SA), creeping(0.4)(t)), 1.0, 'stare-a-low', 'stare-a-low', loop=True, fps=10)
scene('stare_contest-a-low-out', RA, act(2.0, [(0, SA), (0.5, {}), (0.86, but(STAND, chest=(0, 67, 28), chest_p=8.0, head=(0, 123, 56), hyaw=30.0, hpitch=14.0, **JOY)), (1.12, dict(lid_l=0.0, lid_r=0.0, happy=0.0, head=(0, 115, 61), hyaw=36.0, hpitch=1.0, look=(2.0, -2.0))), (1.52, {}), (1.62, dict(JOY, hpitch=6.0)), (1.78, {}), (2.0, STAND)],
                                         FORWARD(0.50), lag=EARS), 2.0, 'stare-a-low', 'stand', fps=30)
scene('stare_contest-b-low-in', RB, seat([(0, SIT), (0.14, dict(look=(4.0, -1.0), hyaw=20.0)), (0.6, SB)]), 0.6, 'sit', 'stare-b-low', fps=30)
scene('stare_contest-b-low-loop', RB, lambda t: add(dict(SB), creeping(0.7)(t)), 1.0, 'stare-b-low', 'stare-b-low', loop=True, fps=10)
scene('stare_contest-b-low-out', RB, seat([(0, SB), (0.10, dict(wide=1.1, lid_l=0.0, lid_r=0.0)), (0.24, dict(lid_l=1.0, lid_r=1.0, head=(4, SB['head'][1] + 6, SB['head'][2] - 6))),
                                           (0.60, root(but(SIT, yaw=6.0, hyaw=-26.0, hpitch=0.0, look=(-3.0, -2.0), lid_l=1.0, lid_r=1.0))), (0.70, dict(lid_l=0.0, lid_r=0.0)), (0.78, {}), (1.24, but(SIT, hyaw=6.0)), (1.44, but(SIT, hyaw=26.0, look=(3.0, -1.0), hroll=-4.0)), (1.56, dict(JOY)), (1.74, {}), (2.0, SIT)],
                                          over=shaking(2.0, 0.82, 1.25, 0.6)), 2.0, 'stare-b-low', 'sit', fps=30)
