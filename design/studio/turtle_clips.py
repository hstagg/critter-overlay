"""The turtle's clips, ready for the kit: python design/studio/kit_out.py turtle_clips walk tuck_in --far --quick
(The moves themselves are in turtle_moves.py; turtle_sprout.py and turtle_hatchling.py are the same moves on the other two shapes.)"""
import turtle_moves as V
from duckling_motion import for_kit
from turtle_model import LOOKS as ALL, REST, model

SPECIES = 'turtle'
USES = ('turtle_clips', 'turtle_model', 'turtle_moves', 'turtle_tables', 'duckling_motion', 'duckling_forms')
POSES = dict(stand=V.STAND, sit=V.SIT, nap=V.NAP, held=V.HELD, tuck=V.TUCK, wall=V.CLIMB, perch=V.PERCH)
FAST = ('stand_to_walk', 'walk_to_stand', 'tuck_in', 'sneeze', 'shake_off', 'tickle', 'tickle_in', 'thrown', 'celebrate', 'falling', 'landing', 'pick_up',
        'take_off', 'climb_slip', 'peek_false', 'dance', 'slide_stop', 'sniff*', 'mutual_groom-loop*', 'bump*', 'perch_duck', 'play_bow*', 'stare_contest-out*')
LOOKS = dict(common=ALL['common'])
CLIPS = for_kit(V.CLIPS, POSES, FAST, V.CLIPS['sit'].model)
POSES = {k: REST | v for k, v in POSES.items()}
