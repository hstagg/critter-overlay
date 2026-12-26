"""The kitten's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file)."""
import kit as K
import kitten_wardrobe
import ottsq_sword
import ottsq_wardrobe as W

SPECIES = SHAPE = 'kitten'
CLIPS = ['kitten_clips', 'kitten_scenes', 'kitten_dragon', 'kitten_sword']
LOOKS = ['common', 'calico', 'calico-other', 'snow']
SKIP = ['walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter']          # studies: the game walks side on
SIDED, WEAR_USES = kitten_wardrobe.SIDED, [*W.USES, 'kitten_wardrobe', 'kitten_swordworn']
JOINS, RESTS = ottsq_sword.JOINS, ottsq_sword.RESTS
hung, wardrobe = kitten_wardrobe.hung, kitten_wardrobe.wardrobe
WEAR = kitten_wardrobe.names(wardrobe())
KITTENS_OWN = ('fish_bowtie', 'fish_clip', 'lion_mane', 'paw_beret')              # the golden kittens are not sold these
K.size(0.45)                                                              # the clothes' files load other critters, and the kit keeps the last one's size
