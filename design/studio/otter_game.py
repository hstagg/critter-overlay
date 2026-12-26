"""The otter's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file)."""
import flat_wardrobe as F
import kit as K
import ottsq_sword
import ottsq_wardrobe as W

SPECIES = SHAPE = 'otter'
CLIPS = ['otter_clips', 'otter_sword', 'otter_pebble']
LOOKS = ['common', 'sea', 'snow']
# studies of the walk and the run from other sides, and clips that only the films use
SKIP = ['walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter', 'lope', 'lope-out', 'lope-threequarter', 'settle', 'hop', 'stand_tall', 'sit-down-moving',
        'stand-up-moving', 'turn-moving']
JOINS = [*ottsq_sword.JOINS, 'flop', 'get-up', 'lope-in', 'slide-in', 'slide-out']
RESTS = ottsq_sword.RESTS
SIDED, WEAR_USES = W.SIDED + F.sided('otter'), W.USES
hung = W.hung


def wardrobe():
    return W.wardrobe('otter')


WEAR = W.names(wardrobe(), 'otter')
K.size(0.66)                                                              # the clothes' files may have loaded another critter, and the kit keeps the last one's size
