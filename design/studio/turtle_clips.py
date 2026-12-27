"""The turtle's clips, ready for the kit: python design/studio/kit_out.py turtle_clips walk tuck_in --far --quick
(The moves themselves are in turtle_moves.py; turtle_sprout.py and turtle_hatchling.py are the same moves on the other two shapes.)"""
import turtle_desk                            # what the game asks for besides
import turtle_dragon                          # its half with the dragon, in among the moves
import turtle_moves as V
from duckling_motion import flying, for_kit, lofted
from kit_out import Clip
from turtle_model import LOOKS as ALL, REST, model

SPECIES = 'turtle'
V.CLIPS.update(turtle_desk.C)
USES = ('turtle_model', 'duckling_forms')      # the scripts a picture depends on besides its pose
POSES = dict(stand=V.STAND, sit=V.SIT, nap=V.NAP, loaf=turtle_desk.LOAF, held=V.HELD, air=V.FALLING, tuck=V.TUCK, wall=V.CLIMB, perch=V.PERCH, back=dict(V.STANDR, light=-1.0))
LOOKS = dict(common=ALL['common'])
# How far each stands from the line in a scene, so that what touches, touches.
REACH = {'sniff-a': 205, 'sniff-b': 172, 'stare_contest-a': 211, 'stare_contest-b': 179, 'play_bow': 205, 'mutual_groom-a': 213, 'mutual_groom-b': 140,
         'sit_together': 112, 'bump': 176, 'panda_snuggle': 100}
SLOW = ('sit_together-loop-a', 'sit_together-loop-b', 'panda_snuggle-b-loop')                 # fifteen a second is enough for breathing; everything else runs at 30
CLIPS = for_kit(V.CLIPS, POSES, [n for n in V.CLIPS if n not in SLOW], V.CLIPS['sit'].model, REACH)
POSES = {k: REST | v for k, v in POSES.items()} | {k: CLIPS[c].pose(0.0) for k, c in (('held', 'held'), ('wall', 'climb'), ('air', 'falling')) if k in POSES}   # met as they are drawn, trailing parts and all
_light = lambda t: 1 - 2 * V.smooth((t - 0.6) / 0.8)      # it ends as its own mirror image, so the light changes sides on the way round
CLIPS['turn'].pose = (lambda f: lambda t: dict(f(t), light=_light(t)))(CLIPS['turn'].pose)
CLIPS['turn'].b = 'back'
CLIPS['dragon_ride-a'].pose = (lambda f: lambda t: dict(f(t), light=turtle_dragon.LIGHT(t)))(CLIPS['dragon_ride-a'].pose)
CLIPS['dragon_ride-a'].b = 'back'
CLIPS['look_at_cursor'] = Clip(lambda t: turtle_desk.look_at(*turtle_desk.AT[min(20, round(t * 10))]), 2.0, fps=10, note='a grid, 7 across and 3 down, not a move')
flying(CLIPS, (0.40, 1.0), 0.60)
lofted(CLIPS['celebrate'], ('fly', 'fry', 'bly', 'bry'), ('y',), 1.72)
for _n in ('dizzy-in', 'dizzy', 'dizzy_out'):                                                     # the game hangs its own stars on anyone who is dizzy
    CLIPS[_n].pose = (lambda f: lambda t: dict(f(t), stars=0.0, starp=0.0))(CLIPS[_n].pose)
