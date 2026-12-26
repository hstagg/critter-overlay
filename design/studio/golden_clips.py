"""The golden kitten's clips: every one of the kitten's, the toy sword's too, its half of the scenes any critter may join, and one of its own. It waves
for the dragon's hoard, one paw up by its ear and beckoning, as a lucky cat's does."""
import math

import kitten_scenes
import kitten_sword
from kit_act import act, brisk
from kit_out import Clip
from kitten_clips import CLIPS as KITTENS, POSES, TAIL, TAU, but, rest, slit
from kitten_model import SIT

WITH_ANY = ('sniff', 'stare_contest', 'play_bow', 'mutual_groom', 'sit_together', 'bump', 'panda_snuggle')      # the rest are for two kittens, or name one (pairs.gd)
REACH = {n: r for n, r in kitten_scenes.REACH.items() if n.startswith(WITH_ANY)}
CLIPS = {**KITTENS, **kitten_sword.CLIPS, **{n: kitten_scenes.CLIPS[n] for n in REACH}}
UP_PAW = (-76, 122, 84)
LUCKY = but(SIT, head=(3, 140, 23), hroll=-6.0, happy=1.0, lid_l=1.0, lid_r=1.0, chest=(3, 74, 6), fr=UP_PAW, fr_p=84.0, fr_e=2.0, lean=-2.0)


def beckoning(t):
    v = 0.5 - 0.5 * math.cos(TAU * t / 0.7)                                # the paw folds over at the wrist, and up again
    w = math.sin(TAU * t / 1.4)
    return dict(fr=(3 * v, -16 * v, 13 * v), fr_p=-92 * v, head=(0, -1.5 * v, 0), hroll=-2.5 * w, ear_r=5 * v, tail=(0, 0, 5 * w, 10 * w), breath=0.5 * v)


BECKON = rest(LUCKY, 1.4, beckoning)
L0 = POSES['lucky'] = BECKON(0.0)
CLIPS['lucky_wave-in'] = Clip(act(0.6, [(0, SIT), (0.14, dict(look=(-3.0, 1.0), chest=(3, 72, 7), head=(2, 137, 25))), (0.6, L0)], dict(fr=[(0.08, 0.6, [(0.32, (-54, 82, 84), 30)])]), lag=TAIL), 0.6, 'sit', 'lucky', fps=30)
CLIPS['lucky_wave'] = Clip(BECKON, 1.4, 'lucky', 'lucky', loop=True, fps=30)
CLIPS['lucky_wave-out'] = Clip(act(0.6, [(0, L0), (0.3, dict(chest=(2, 71, 8), head=(1, 136, 26), hroll=0.0, fr_e=1.0)), (0.6, SIT)], dict(fr=[(0.02, 0.42, [(0.2, (-46, 66, 74), 10)])]), lag=TAIL), 0.6, 'lucky', 'sit', fps=30)
for n in ('lucky_wave-in', 'lucky_wave', 'lucky_wave-out'):
    CLIPS[n].pose = slit(brisk(CLIPS[n].pose), CLIPS[n].T)
