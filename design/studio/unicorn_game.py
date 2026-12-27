"""The unicorn's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file).
It goes about at a trot, so that is what the game calls its walk; the slow walk is not used.
One set of pictures serves its seven colours. common is the lavender one."""
import importlib

import pu_wardrobe

SPECIES = SHAPE = 'unicorn'
CLIPS = ['unicorn_clips', 'unicorn_play', 'unicorn_scenes', 'unicorn_low', 'unicorn_dragon', 'unicorn_gallop']
LOOKS = ['common', 'cotton_candy', 'sky', 'rainbow', 'golden_sun', 'starry_night', 'twilight_neon']
SKIP = ['walk', 'walk-start', 'walk-stop', 'walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter',
        'trot-threequarter', 'trot-towards', 'trot-away', 'trot-away-threequarter', 'climb-down']          # studies, and what the game has no use for
NAMES = {'trot': 'walk', 'trot-start': 'walk-start', 'trot-stop': 'walk-stop'}
ENDS = {'walk-start': ('stand', 'walk'), 'walk-stop': ('walk', 'stand')}
SKIP += ['aurora-' + n for n in 'greet turn up whee over off thanks'.split()]           # the parts of `dragon_aurora-a`, which is what the game plays
SKIP += [f'panda_snuggle-{h}-fire{e}' for h in 'ab' for e in ('-in', '', '-out')]                       # a studio film of the two by the dragon's fire: the game has no scene for three
WALL = 62
_WD = pu_wardrobe.wardrobe('unicorn')
WEAR = {**pu_wardrobe.names('unicorn', _WD.items)}                      # everything the game sells it
WEAR_USES = pu_wardrobe.USES
SIDED = pu_wardrobe.sided('unicorn')
LENS = (20 / 56.5, 0.0)


def wardrobe():
    for n in WEAR_USES:                                                  # now, not later: the kit keeps the size of the model loaded last, and the exporter sets ours after this
        importlib.import_module(n)
    return pu_wardrobe.Game('unicorn')


def hung(wd, name, mod, clip, k, rs, left):
    return wd.hung(name, mod, clip, k, rs, left)
