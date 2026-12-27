"""The rabbit's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file)."""
import flat_wardrobe as F
import kit as K
import ottsq_sword
import ottsq_wardrobe as W
import rabhog_sword
import rabhog_wardrobe

SPECIES = SHAPE = KIND = 'rabbit'
HOLDS = bool(rabhog_sword.HELD)                                         # the toy sword in its paws; or, with HELD empty, on its strap and none of these moves
CLIPS = ['rabbit_clips', 'rabbit_scenes'] + ['rabbit_sword'] * HOLDS
LOOKS = ['common', 'dutch']
SKIP = ['walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter',          # studies: the game walks side on
        'freeze', 'bolt', 'held-kick', 'tuck', 'tuck-in', 'tuck-out', 'land-hard']           # drawn, and nothing in the game asks for them yet
ENDS = {'bump-a': ('stand', 'stand'), 'bump-b': ('stand', 'stand'), 'near_miss-b': ('sit', 'back:bound')}      # it bolts the other way, and goes on bounding
RESTS = {'flopped': 'flop-rest', **(ottsq_sword.RESTS if HOLDS else {})}                    # asleep on its side; and holding the toy sword
JOINS = ['bound-stop', 'flop', 'flop-up', *(ottsq_sword.JOINS if HOLDS else [])]
WALL = 84
SIDED, WEAR_USES = rabhog_wardrobe.SIDED + F.sided(KIND), ['ottsq_wardrobe', 'rabhog_sword', *W.USES]
hung = rabhog_wardrobe.hung


def wardrobe():
    return rabhog_wardrobe.wardrobe(KIND)


WEAR = rabhog_wardrobe.names(wardrobe(), KIND)
K.size(0.6)                                                              # the clothes' files may have loaded another critter, and the kit keeps the last one's size
