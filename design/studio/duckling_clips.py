"""The duckling's clips, ready for the kit: python design/studio/kit_out.py duckling_clips walk preen --far --quick
(The moves themselves are in duckling_moves.py.)"""
import duckling_moves as V
from duckling_model import LOOKS, REST, model
from duckling_motion import for_kit

SPECIES = 'duckling'
USES = ('duckling_clips', 'duckling_model', 'duckling_moves', 'duckling_motion', 'duckling_forms')
POSES = dict(stand=V.STAND, sit=V.SIT, loaf=V.LOAF, nap=V.NAP, held=V.HELD, wall=V.CLIMB)
FAST = ('stand_to_walk', 'walk_to_stand', 'stand_to_sit', 'sit_to_stand', 'turn', 'tuft_flick', 'sneeze', 'scratch', 'shake_off', 'peck_ground', 'hop', 'hello',
        'celebrate', 'pick_up', 'held', 'thrown', 'falling', 'landing', 'tickle', 'fly', 'take_off', 'bump*', 'play_bow*', 'dance_in', 'dance_out', 'sniff*', 'stare_contest-out*', 'splash_play*', 'set_down', 'preen', 'groom')
CLIPS = for_kit(V.CLIPS, POSES, FAST, V.CLIPS['sit'].model)
POSES = {k: REST | v for k, v in POSES.items()}
