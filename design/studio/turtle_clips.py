"""The turtle's clips, ready for the kit: python design/studio/kit_out.py turtle_clips walk tuck_in --far --quick
(The moves themselves are in turtle_moves.py; turtle_sprout.py and turtle_hatchling.py are the same moves on the other two shapes.)"""
import turtle_moves as V
from duckling_motion import for_kit
from turtle_model import LOOKS as ALL, REST, model

SPECIES = 'turtle'
USES = ('turtle_model', 'duckling_forms')      # the scripts a picture depends on besides its pose
POSES = dict(stand=V.STAND, sit=V.SIT, nap=V.NAP, held=V.HELD, air=V.FALLING, tuck=V.TUCK, wall=V.CLIMB, perch=V.PERCH, back=dict(V.STANDR, light=-1.0))
FAST = ('turn', 'peek_slow', 'stand_to_walk', 'walk_to_stand', 'tuck_in', 'sneeze', 'hello', 'shake_off', 'tickle', 'tickle_in', 'thrown', 'celebrate', 'falling', 'landing', 'pick_up',
        'take_off', 'fly_down', 'set_down', 'climb_slip', 'peek_false', 'peek_eye', 'sit_together-in*', 'dance', 'slide_stop', 'sniff*', 'mutual_groom-loop*', 'bump*', 'perch_duck', 'perch_grip*', 'play_bow*', 'stare_contest-out*')
LOOKS = dict(common=ALL['common'])
# How far each stands from the line in a scene, so that what touches, touches.
REACH = {'sniff-a': 205, 'sniff-b': 172, 'stare_contest-a': 199, 'stare_contest-b': 167, 'play_bow': 205, 'mutual_groom-a': 217, 'mutual_groom-b': 163,
         'sit_together': 112, 'bump': 160, 'panda_snuggle': 100}
CLIPS = for_kit(V.CLIPS, POSES, FAST, V.CLIPS['sit'].model, REACH)
POSES = {k: REST | v for k, v in POSES.items()} | {k: CLIPS[c].pose(0.0) for k, c in (('held', 'held'), ('wall', 'climb'), ('air', 'falling')) if k in POSES}   # met as they are drawn, trailing parts and all
_light = lambda t: 1 - 2 * V.smooth((t - 0.6) / 0.8)      # it ends as its own mirror image, so the light changes sides on the way round
CLIPS['turn'].pose = (lambda f: lambda t: dict(f(t), light=_light(t)))(CLIPS['turn'].pose)
CLIPS['turn'].b = 'back'
