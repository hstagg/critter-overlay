"""The unicorn's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file).
It goes about at a trot, so that is what the game calls its walk; the slow walk is not used.
One set of pictures serves its seven colours. common is the lavender one."""
import pu_wardrobe

SPECIES = SHAPE = 'unicorn'
CLIPS = ['unicorn_clips', 'unicorn_play', 'unicorn_scenes']                         # unicorn_dragon.py is for when the dragon's scenes know the drawn critters
LOOKS = ['common', 'cotton_candy', 'sky', 'rainbow', 'golden_sun', 'starry_night', 'twilight_neon']
SKIP = ['walk', 'walk-start', 'walk-stop', 'walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter',
        'trot-threequarter', 'trot-towards', 'trot-away', 'trot-away-threequarter', 'climb-down']          # studies, and what the game has no use for
NAMES = {'trot': 'walk', 'trot-start': 'walk-start', 'trot-stop': 'walk-stop'}
ENDS = {'walk-start': ('stand', 'walk'), 'walk-stop': ('walk', 'stand')}
SKIP += ['panda_snuggle-b-fire-in', 'panda_snuggle-b-fire', 'panda_snuggle-b-fire-out']      # by the dragon's fire: later, with its scene
WALL = 62
WEAR = {'beanie': ['beanie'], 'scarf': ['scarf'], 'glasses': ['face0'], 'cowboy_hat': ['cowboy_hat'], 'flower_crown': ['head0'], 'pearl_necklace': ['neck0']}
WEAR_USES = ['pu_wear', 'ottsq_wardrobe', 'ottsq_wardrobe2']
SIDED = ['scarf', 'flower_crown']
LENS = (20 / 56.5, 0.0)


def wardrobe():
    return pu_wardrobe.Game('unicorn')


def hung(wd, name, mod, clip, k, rs, left):
    return wd.hung(name, mod, clip, k, rs, left)
