"""The duckling's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file)."""
import duckling_wardrobe as W
import ottsq_sword

SPECIES = SHAPE = 'duckling'
CLIPS = ['duckling_clips', 'duckling_sword']
LOOKS = ['common', 'brown', 'cygnet']
SCENES = {'stare_contest': 'ab', 'mutual_groom': 'ab', 'sit_together': 'ab'}          # drawn as <scene>-in-a, called <scene>-a-in
# Studies, and things the game does not ask for yet.
SKIP = ['walk_towards', 'walk_away', 'walk_34', 'walk_34_away', 'nap_to_sit', 'look_ahead', 'look_behind', 'look_down', 'look_up', 'look_cross', 'hop', 'tail_wag', 'thrown', 'crash',
        'snuggle_in', 'snuggled', 'flung', 'tumble', 'set_down']
NAMES = {'stand': 'stand-rest', 'sit': 'sit-rest', 'loaf': 'loaf-rest', 'stand_to_sit': 'sit-down', 'sit_to_stand': 'stand-up', 'sit_to_loaf': 'lie-down', 'loaf_to_nap': 'fall-asleep',
         'stand_to_walk': 'walk-start', 'walk_to_stand': 'walk-stop', 'tuft_flick': 'ear_flick', 'pick_up': 'pickup', 'falling': 'air', 'landing': 'land', 'let_go': 'let-go', 'wall_on': 'wall-on',
         'wall_off': 'wall-off', 'dance_in': 'dance-in', 'dance_out': 'dance-out', 'take_off': 'fly-in', 'fly_down': 'fly-out',
         **{f'{s}-{q}-{h}': f'{s}-{h}-{q}' for s, hs in SCENES.items() for h in hs for q in ('in', 'loop', 'out')}}


def together(scene, h, starts, ends):
    """The poses of a scene in three clips: its own while the two are at it."""
    own = f'{scene}-{h}'
    return {own + '-in': (starts, own), own + '-loop': (own, own), own + '-out': (own, ends)}


ENDS = {'stand-rest': ('stand', 'stand'), 'sit-rest': ('sit', 'sit'), 'loaf-rest': ('loaf', 'loaf'), 'nap': ('nap', 'nap'), 'walk': ('walk', 'walk'), 'walk-start': ('stand', 'walk'),
        'walk-stop': ('walk', 'stand'), 'dance-in': ('stand', 'dancing'), 'dance': ('dancing', 'dancing'), 'dance-out': ('dancing', 'stand'), 'fly-in': ('stand', 'flying'), 'fly': ('flying', 'flying'),
        'fly-out': ('flying', 'stand'), **together('stare_contest', 'a', 'stand', 'stand'), **together('stare_contest', 'b', 'sit', 'sit'), **together('mutual_groom', 'a', 'stand', 'stand'),
        **together('mutual_groom', 'b', 'sit', 'sit'), **together('sit_together', 'a', 'stand', 'sit'), **together('sit_together', 'b', 'sit', 'sit'), **together('panda_snuggle', 'b', 'sit', 'sit')}
WALL = 110
JOINS, RESTS = ottsq_sword.JOINS, ottsq_sword.RESTS
WEAR = {**W.worn_by('duckling'), 'puddle': ['puddle']}
WEAR_USES = W.WEAR_USES + ['duckling_puddle']
SIDED = W.sided('duckling')
LENS = (24.5 / 72, 0.0)


def wardrobe():
    return W.wardrobe('duckling', W.NAMES)


hung = W.hung
REACH = {'sit_together-a-in': 168, 'dragon_surf-a': 271}                                               # where it STARTS: it hops nearer by itself
