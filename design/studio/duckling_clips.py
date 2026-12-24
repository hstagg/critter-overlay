"""The duckling's clips, ready for the kit: python design/studio/kit_out.py duckling_clips walk preen --far --quick
(The moves themselves are in duckling_moves.py.)"""
import duckling_moves as V
from duckling_model import LOOKS, REST, model
from duckling_motion import for_kit

SPECIES = 'duckling'
USES = ('duckling_model', 'duckling_forms')      # the scripts a picture depends on besides its pose
POSES = dict(stand=V.STAND, sit=V.SIT, loaf=V.LOAF, nap=V.NAP, held=V.HELD, air=V.FALLING, wall=V.CLIMB, back=dict(V.STANDR, light=-1.0))
FAST = ('stand_to_walk', 'walk_to_stand', 'stand_to_sit', 'sit_to_stand', 'turn', 'tuft_flick', 'sneeze', 'scratch', 'shake_off', 'peck_ground', 'hop', 'hello',
        'celebrate', 'pick_up', 'held', 'thrown', 'falling', 'landing', 'tickle', 'fly', 'take_off', 'bump*', 'play_bow*', 'dance_in', 'dance_out', 'sniff*', 'stare_contest-out*', 'splash_play*', 'set_down', 'preen', 'groom', 'dance', 'fly_down', 'flung', 'tumble', 'let_go', 'tail_wag', 'crash', 'nap_to_sit', 'loaf_to_nap')
# How far each stands from the line in a scene, so that what touches, touches (splash_play: agreed with the otter's chat).
REACH = {'sniff-a': 141, 'sniff-b': 131, 'stare_contest-a': 135, 'stare_contest-b': 121, 'play_bow': 150, 'mutual_groom-a': 144, 'mutual_groom-b': 112,
         'sit_together': 64, 'bump': 133, 'splash_play': 125, 'panda_snuggle': 74}
CLIPS = for_kit(V.CLIPS, POSES, FAST, V.CLIPS['sit'].model, REACH)
POSES = {k: REST | v for k, v in POSES.items()} | {k: CLIPS[c].pose(0.0) for k, c in (('held', 'held'), ('wall', 'climb'), ('air', 'falling')) if k in POSES}   # met as they are drawn, trailing parts and all
_light = lambda t: 1 if t < 0.3 else -1      # it ends as its own mirror image, so the light changes sides on the way round
CLIPS['turn'].pose = (lambda f: lambda t: dict(f(t), light=_light(t)))(CLIPS['turn'].pose)
CLIPS['turn'].b = 'back'
