"""The turtle's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file). The sprout's and the
hatchling's are the same, on their own shapes (turtle_sprout_game.py, turtle_hatchling_game.py)."""
import duckling_wardrobe as W
import ottsq_sword
from duckling_game import SCENES, together

SPECIES = SHAPE = 'turtle'
CLIPS = ['turtle_clips', 'turtle_sword']
LOOKS = ['common']
# Studies, moves on something, and things the game does not ask for yet.
SKIP = ['walk_towards', 'walk_away', 'walk_34', 'walk_34_away', 'sit_to_nap', 'nap_to_sit', 'look_ahead', 'look_behind', 'look_up', 'look_down', 'perch', 'perch_duck', 'perch_grip', 'perch_grip_in',
        'perch_grip_out', 'perch_enjoy', 'settle_beside', 'beside', 'leave_beside', 'climb_slip', 'thrown', 'slide_stop', 'flung', 'set_down']
NAMES = {'stand': 'stand-rest', 'sit': 'sit-rest', 'stand_to_sit': 'sit-down', 'sit_to_stand': 'stand-up', 'stand_to_walk': 'walk-start', 'walk_to_stand': 'walk-stop',
         'pick_up': 'pickup', 'falling': 'air', 'landing': 'land', 'let_go': 'let-go', 'wall_on': 'wall-on', 'wall_off': 'wall-off', 'dance_in': 'dance-in', 'dance_out': 'dance-out',
         'take_off': 'fly-in', 'fly_down': 'fly-out', 'tickle_in': 'tickle-in', 'tickle_out': 'tickle-out', 'dizzy_out': 'dizzy-out',
         'tuck_in': 'head_tuck-in', 'tucked': 'head_tuck', 'peek_eye': 'head_tuck-out', 'peek_slow': 'head_tuck-slow', 'peek_false': 'head_tuck-false',      # three ways out: turtle_drawn.gd picks
         **{f'{s}-{q}-{h}': f'{s}-{h}-{q}' for s, hs in SCENES.items() for h in hs for q in ('in', 'loop', 'out')}}
ENDS = {'walk': ('walk', 'walk'), 'walk-start': ('stand', 'walk'), 'walk-stop': ('walk', 'stand'), 'dance-in': ('sit', 'dancing'), 'dance': ('dancing', 'dancing'), 'dance-out': ('dancing', 'sit'),
        'fly-in': ('stand', 'flying'), 'fly': ('flying', 'flying'), 'fly-out': ('flying', 'stand'), 'tickle-in': ('sit', 'tickled'), 'tickle': ('tickled', 'tickled'), 'tickle-out': ('tickled', 'sit'),
        'dizzy-in': ('sit', 'dizzy'), 'dizzy': ('dizzy', 'dizzy'), 'dizzy-out': ('dizzy', 'sit'),
        **together('stare_contest', 'a', 'stand', 'stand'), **together('stare_contest', 'b', 'sit', 'sit'), **together('mutual_groom', 'a', 'stand', 'stand'),
        **together('mutual_groom', 'b', 'sit', 'sit'), **together('sit_together', 'a', 'stand', 'sit'), **together('sit_together', 'b', 'sit', 'sit'), **together('panda_snuggle', 'b', 'sit', 'sit')}
JOINS = [*ottsq_sword.JOINS, 'head_tuck-slow', 'head_tuck-false']
RESTS = ottsq_sword.RESTS
WALL = 180
WEAR = W.worn_by('turtle')
WEAR_USES = W.WEAR_USES
SIDED = W.sided('turtle')
LENS = (17.5 / 52, 0.0)


def wardrobe():
    return W.wardrobe('turtle', W.NAMES)


hung = W.hung
REACH = {'sit_together-a-in': 216, 'dragon_ride-a': 390}                                               # where it STARTS: it hops nearer by itself
