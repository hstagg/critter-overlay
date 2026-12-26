"""The duckling's clips, ready for the kit: python design/studio/kit_out.py duckling_clips walk preen --far --quick
(The moves themselves are in duckling_moves.py.)"""
import duckling_desk                          # what the game asks for besides
import duckling_dream
import duckling_moves as V
from duckling_dragon import model             # duckling_model's, and it can turn head over heels; and its half with the dragon goes in among the moves
from duckling_model import LOOKS, REST
from duckling_motion import flying, for_kit, level, lofted
from kit_out import Clip

SPECIES = 'duckling'
V.CLIPS.update(duckling_desk.C)
V.CLIPS['nap_dream'] = duckling_dream.DREAM
USES = ('duckling_model', 'duckling_forms')      # the scripts a picture depends on besides its pose
POSES = dict(stand=V.STAND, sit=V.SIT, loaf=V.LOAF, nap=V.NAP, held=V.HELD, air=V.FALLING, wall=V.CLIMB, back=dict(V.STANDR, light=-1.0))
# How far each stands from the line in a scene, so that what touches, touches (splash_play: agreed with the otter's chat).
REACH = {'sniff-a': 141, 'sniff-b': 131, 'stare_contest-a': 147, 'stare_contest-b': 133, 'play_bow': 150, 'mutual_groom-a': 140, 'mutual_groom-b': 100,
         'sit_together': 84, 'bump': 149, 'splash_play': 100, 'panda_snuggle': 86}
SLOW = ('sit_together-loop-a', 'sit_together-loop-b', 'panda_snuggle-b-loop')                 # fifteen a second is enough for breathing; everything else runs at 30
CLIPS = for_kit(V.CLIPS, POSES, [n for n in V.CLIPS if n not in SLOW], V.CLIPS['sit'].model, REACH)
POSES = {k: REST | v for k, v in POSES.items()} | {k: CLIPS[c].pose(0.0) for k, c in (('held', 'held'), ('wall', 'climb'), ('air', 'falling')) if k in POSES}   # met as they are drawn, trailing parts and all
_light = lambda t: 1 if t < 0.3 else -1      # it ends as its own mirror image, so the light changes sides on the way round
CLIPS['turn'].pose = (lambda f: lambda t: dict(f(t), light=_light(t)))(CLIPS['turn'].pose)
CLIPS['turn'].b = 'back'
CLIPS['look_at_cursor'] = Clip(lambda t: duckling_desk.look_at(*duckling_desk.AT[min(20, round(t * 10))]), 2.0, fps=10, note='a grid, 7 across and 3 down, not a move')
flying(CLIPS, (0.55, 0.9), 0.38)
lofted(CLIPS['celebrate'], ('lu', 'ru'), ('y', 'hu'), 1.42)
level(CLIPS['stand_to_walk'])
CLIPS['wake'].pose = (lambda f: lambda t: dict(f(t), fluff=min(f(t)['fluff'], 0.55)))(CLIPS['wake'].pose)                # its down is half up: on the head that made corners, not down
_off = CLIPS['wall_off']                                                        # over 0.6 s: then no step off the wall is longer than the game allows
CLIPS['wall_off'] = Clip(lambda t: _off.pose(t * _off.T / 0.6), 0.6, _off.a, _off.b, fps=30, path=lambda t: _off.path(t * _off.T / 0.6), note=_off.note)
for _n in ('dizzy',):                                                     # the game hangs its own stars on anyone who is dizzy
    CLIPS[_n].pose = (lambda f: lambda t: dict(f(t), stars=0.0, starp=0.0))(CLIPS[_n].pose)
