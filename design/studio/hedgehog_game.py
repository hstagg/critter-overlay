"""The hedgehog's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file)."""
import flat_wardrobe as F
import kit as K
import ottsq_sword
import ottsq_wardrobe as W
import rabhog_sword
import rabhog_wardrobe

SPECIES = SHAPE = 'hedgehog'
HOLDS = bool(rabhog_sword.HELD)                                         # the toy sword in its paws; or, with HELD empty, on its strap and none of these moves
CLIPS = ['hedgehog_clips', 'hedgehog_scenes'] + ['hedgehog_sword'] * HOLDS
LOOKS = ['common', 'blonde', 'albino']
SKIP = ['walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter',          # studies: the game walks side on
        'held-ball', 'land-ball', 'ball-in', 'ball-in-walk']                                 # thrown, it lands on its feet until the game can roll it
ENDS = {'turn': ('stand', 'back'), 'bump-a': ('walking', 'stand'), 'bump-b': ('walking', 'stand')}
RESTS = {'ball': 'ball-rest', 'walk': 'walk', **(ottsq_sword.RESTS if HOLDS else {})}
JOINS = ['ball-peek', 'ball-out', *(ottsq_sword.JOINS if HOLDS else [])]                                        # the way out of the fright that hedgehog_defence leaves it in
WALL = 57
SIDED, WEAR_USES = rabhog_wardrobe.SIDED + F.sided(SPECIES), ['ottsq_wardrobe', 'rabhog_sword', *W.USES]
LENS = (25 / 90, 0.52)
hung = rabhog_wardrobe.hung


def wardrobe():
    return rabhog_wardrobe.wardrobe(SPECIES)


WEAR = rabhog_wardrobe.names(wardrobe(), SPECIES)
K.size(0.6)                                                              # the clothes' files may have loaded another critter, and the kit keeps the last one's size
