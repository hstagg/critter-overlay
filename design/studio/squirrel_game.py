"""The squirrel's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file)."""
import ottsq_wardrobe as W

SPECIES = SHAPE = 'squirrel'
CLIPS = ['squirrel_clips']
LOOKS = ['common', 'cinnamon', 'snowy']
# studies of the run from other sides, and clips that only the films use
SKIP = ['walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter', 'settle', 'hop', 'stand_lookout', 'acorn-take']
JOINS = ['acorn-in', 'acorn-out']
SIDED, WEAR_USES = W.SIDED, W.USES
hung = W.hung


def wardrobe():
    return W.wardrobe('squirrel')


WEAR = W.names(wardrobe())
