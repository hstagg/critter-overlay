"""The squirrel's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file)."""
import flat_wardrobe as F
import kit as K
import ottsq_sword
import ottsq_wardrobe as W

SPECIES = SHAPE = 'squirrel'
CLIPS = ['squirrel_clips', 'squirrel_sword']
LOOKS = ['common', 'cinnamon', 'snowy']
# studies of the run from other sides, and clips that only the films use
SKIP = ['walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter', 'settle', 'hop', 'stand_lookout', 'acorn-take']
JOINS = [*ottsq_sword.JOINS, 'flop', 'get-up', 'acorn-in', 'acorn-out']
RESTS = ottsq_sword.RESTS
SIDED, WEAR_USES = W.SIDED + F.sided('squirrel'), W.USES
hung = W.hung


def wardrobe():
    return W.wardrobe('squirrel')


WEAR = W.names(wardrobe(), 'squirrel')
K.size(0.43)                                                              # the clothes' files may have loaded another critter, and the kit keeps the last one's size
