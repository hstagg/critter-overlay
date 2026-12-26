"""The unicorn's halves of a greeting, a stare and a wash with somebody very small (a hedgehog), named as the ordinary ones with `-low`.
The beats and their times are the same (unicorn_scenes.py). It bends to its friend's height: its forehand goes down with one hoof well forward, as a
foal grazes, and its own reach is longer for it."""
from kit_act import act, add, blink, both
from unicorn_clips import EARS, POSES as P0, SPECIES, clip as _clip, seat  # noqa: F401
from unicorn_model import LOOKS, SIT, STAND, model  # noqa: F401  (kit_out reads LOOKS and model here)
from unicorn_scenes import JOY, PRICK, SAD, but, creeping, fling, leaning, nibbling, puffs, put, root  # noqa: F401

USES = ('unicorn_model', 'unicorn_poses', 'unicorn_clips', 'unicorn_scenes', 'unicorn_low', 'scene_parts', 'kit_act', 'unicorn_r3')
POSES, CLIPS, REACH = dict(P0), {}, {}


def scene(name, reach, pose, T, a=None, b=None, **k):
    _clip(name, pose, T, a, b, to=CLIPS, note=f'reach {reach:g}', **k)
    REACH[name] = reach


# its nose is this high from the ground when it meets the hedgehog's, sitting up and on all fours
SAT_UP, ON_FOURS = 68.0, 62.0
RA, RB, RG = 142.0, 114.0, 128.0
DOWN = but(STAND, hip=(0, 62, -33), hip_p=-12.0, chest=(0, 46, 20), chest_p=-16.0, head=(0, 74, 74), fl=(12, 0, 62), fr=(-12, 0, 48), hyaw=62.0, hpitch=0.0, **PRICK)
OVER = root(but(SIT, yaw=24.0, chest=(1, 50, 26), chest_p=22.0, head=(3, 78, 66), hyaw=62.0, hpitch=0.0, **PRICK))
FORWARD = lambda a: dict(fl=[(a, a + 0.18, 8)], fr=[(a + 0.10, a + 0.28, 8)])                      # a hoof at a time: out as it goes down, and home as it comes up


def there(a, b):
    return {f: FORWARD(a)[f] + FORWARD(b)[f] for f in ('fl', 'fr')}


# --- a greeting -------------------------------------------------------------------------------------------------------------------
near = put(DOWN, RA - 2, SAT_UP)
scene('sniff-a-low', RA, act(2.5, [(0, STAND), (0.16, dict(hyaw=42.0, hpitch=-3.0, look=(3.0, -2.0), **PRICK)), (0.52, near), (0.98, {}),
                                   (1.10, dict(near, chest=(0, 50, 17), head=(near['head'][0], near['head'][1] + 11, near['head'][2] - 12), wide=1.16, ear_l=-8.0, ear_r=4.0)), (1.42, dict(near, wide=1.0)), (1.72, {}),
                                   (2.02, but(STAND, head=(0, 139, 57), hyaw=38.0, hpitch=4.0, look=(3.0, -2.0))), (2.14, dict(JOY, head=(0, 143, 55), hpitch=10.0)), (2.30, {}), (2.5, STAND)],
                             there(0.16, 1.70), lag=EARS, over=puffs(0.56, 0.72, 0.88, 1.46, 1.60)), 2.5, 'stand', 'stand', fps=30)
scene('sniff-b-low', RB, seat([(0, SIT), (0.12, dict(look=(5.0, -1.0), **PRICK)), (0.42, root(but(SIT, yaw=12.0, hyaw=33.0, hpitch=1.0, look=(3.0, -2.0), **PRICK))),
                               (0.74, root(but(SIT, yaw=8.0, chest=(-2, 71, 8), chest_p=46.0, head=(-7, 134, 24), hyaw=33.0, hpitch=2.0, wide=1.12, ear_l=-10.0, ear_r=-10.0, look=(2.0, -2.0)))), (1.02, {}),
                               (1.48, put(OVER, RB - 1, ON_FOURS)), (1.78, {}), (2.10, root(but(SIT, yaw=8.0, hyaw=22.0, hroll=-4.0))), (2.20, root(but(SIT, yaw=5.0, hyaw=14.0, hroll=-7.0, **JOY))), (2.5, SIT)],
                              over=both(blink(0.92), puffs(1.54, 1.68))), 2.5, 'sit', 'sit', fps=30)

# --- a stare, eye to eye ------------------------------------------------------------------------------------------------------------
GLARE = dict(hyaw=38.0, hpitch=-3.0, lid_l=0.22, lid_r=0.22, look=(3.0, 0.0))
SA = put(but(DOWN, **GLARE), RA - 24, 62)
SB = put(but(OVER, **{**GLARE, 'hyaw': 64.0}), RB - 22, 56)
POSES.update({'stare-a-low': SA, 'stare-b-low': SB})
scene('stare_contest-a-low-in', RA, act(0.6, [(0, STAND), (0.14, dict(hyaw=38.0, wide=1.06, look=(2.0, -2.0))), (0.6, SA)], FORWARD(0.14), lag=EARS), 0.6, 'stand', 'stare-a-low', fps=30)
scene('stare_contest-a-low-loop', RA, lambda t: add(dict(SA), creeping(0.4)(t)), 1.0, 'stare-a-low', 'stare-a-low', loop=True, fps=10)
scene('stare_contest-a-low-out', RA, act(2.0, [(0, SA), (0.5, {}), (0.84, but(STAND, head=(0, 148, 49), hyaw=30.0, hpitch=18.0, **JOY)), (1.12, dict(SAD, head=(0, 136, 59), hyaw=38.0, hpitch=1.0, look=(2.0, -2.0))), (1.52, {}), (1.62, dict(JOY, hpitch=6.0)), (1.78, {}), (2.0, STAND)],
                                         FORWARD(0.50), lag=EARS), 2.0, 'stare-a-low', 'stand', fps=30)
scene('stare_contest-b-low-in', RB, seat([(0, SIT), (0.14, dict(look=(4.0, -1.0), hyaw=20.0)), (0.6, SB)]), 0.6, 'sit', 'stare-b-low', fps=30)
scene('stare_contest-b-low-loop', RB, lambda t: add(dict(SB), creeping(0.7)(t)), 1.0, 'stare-b-low', 'stare-b-low', loop=True, fps=10)
scene('stare_contest-b-low-out', RB, seat([(0, SB), (0.10, dict(wide=1.1, lid_l=0.0, lid_r=0.0)), (0.2, dict(lid_l=1.0, lid_r=1.0, head=(4, SB['head'][1] + 5, SB['head'][2] - 6))),
                                           (0.54, root(but(SIT, yaw=4.0, hyaw=0.0, lid_l=1.0, lid_r=1.0))), (0.80, {}), (0.98, but(SIT, hyaw=-28.0, hpitch=12.0, look=(-3.0, 2.0), ear_r=-14.0)), (1.18, {}), (1.44, but(SIT, hyaw=24.0, look=(3.0, -1.0), hroll=-4.0)), (1.58, dict(JOY)), (1.76, {}), (2.0, SIT)],
                                          over=fling(0.48, 0.92)), 2.0, 'stare-b-low', 'sit', fps=30)

# --- it washes the hedgehog's cheek ----------------------------------------------------------------------------------------------------
GA = put(but(DOWN, hyaw=58.0, hpitch=6.0, lid_l=1.0, lid_r=1.0, ear_l=-6.0, ear_r=-10.0), RG + 26, 78)
POSES['groom-a-low'] = GA
scene('mutual_groom-a-low-in', RG, act(0.6, [(0, STAND), (0.2, dict(hyaw=42.0, look=(2.0, -2.0))), (0.34, dict(hyaw=57.0)), (0.6, GA)], FORWARD(0.12), lag=EARS), 0.6, 'stand', 'groom-a-low', fps=30)
scene('mutual_groom-a-low-loop', RG, lambda t: add(dict(GA), nibbling(t)), 1.6, 'groom-a-low', 'groom-a-low', loop=True, fps=15)
scene('mutual_groom-a-low-out', RG, act(0.6, [(0, GA), (0.2, dict(lid_l=0.2, lid_r=0.2)), (0.6, STAND)], FORWARD(0.16), lag=EARS), 0.6, 'groom-a-low', 'stand', fps=30)
