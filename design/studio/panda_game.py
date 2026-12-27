"""The panda's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file).
The bamboo panda is the common one with a sprig in its mouth, a thing it is never without (panda_sprig.py)."""
import importlib

import ottsq_sword
import pu_wardrobe

SPECIES = SHAPE = 'panda'
CLIPS = ['panda_clips', 'panda_play', 'panda_scenes', 'panda_low', 'panda_dragon', 'panda_sword']
LOOKS = ['common', 'brown']
SKIP = ['walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter', 'climb-down']          # studies, and what the game has no use for
SKIP += [f'panda_snuggle-{h}-fire{e}' for h in 'ab' for e in ('-in', '', '-out')]                       # a studio film of the two by the dragon's fire: the game has no scene for three
SKIP += ['campfire-in', 'campfire', 'campfire-nod', 'campfire-doze', 'campfire-out']         # the parts of `dragon_campfire-a`, which is what the game plays
JOINS, RESTS = ottsq_sword.JOINS, ottsq_sword.RESTS
WALL = 66
_WD = pu_wardrobe.wardrobe('panda')
WEAR = {**pu_wardrobe.names('panda', _WD.items), 'sprig': ['sprig']}                      # everything the game sells it, and the bamboo version's sprig
WEAR_USES = pu_wardrobe.USES
SIDED = pu_wardrobe.sided('panda')
LENS = (25.5 / 76, 0.0)


def wardrobe():
    for n in WEAR_USES:                                                  # now, not later: the kit keeps the size of the model loaded last, and the exporter sets ours after this
        importlib.import_module(n)
    return pu_wardrobe.Game('panda')


def hung(wd, name, mod, clip, k, rs, left):
    return wd.hung(name, mod, clip, k, rs, left)
