"""The panda's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file).
The bamboo panda is the common one with a sprig in its mouth, a thing it is never without (panda_sprig.py)."""
import pu_wardrobe

SPECIES = SHAPE = 'panda'
CLIPS = ['panda_clips', 'panda_play', 'panda_scenes']                         # panda_dragon.py is for when the dragon's scenes know the drawn critters
LOOKS = ['common', 'brown']
SKIP = ['walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter', 'climb-down']          # studies, and what the game has no use for
SKIP += ['panda_snuggle-a-fire-in', 'panda_snuggle-a-fire', 'panda_snuggle-a-fire-out', 'panda_snuggle-b-fire-in', 'panda_snuggle-b-fire', 'panda_snuggle-b-fire-out']      # by the dragon's fire: later, with its scene
WALL = 66
WEAR = {'beanie': ['beanie'], 'scarf': ['scarf'], 'glasses': ['face0'], 'cowboy_hat': ['cowboy_hat'], 'necktie': ['necktie'], 'sprig': ['sprig']}
WEAR_USES = ['pu_wear', 'ottsq_wardrobe', 'ottsq_wardrobe2', 'panda_sprig']
SIDED = ['scarf']
LENS = (25.5 / 76, 0.0)


def wardrobe():
    return pu_wardrobe.Game('panda')


def hung(wd, name, mod, clip, k, rs, left):
    return wd.hung(name, mod, clip, k, rs, left)
