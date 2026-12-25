"""The hedgehog's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file)."""
import kit_export as E
import rabhog_wardrobe

SPECIES = SHAPE = 'hedgehog'
CLIPS = ['hedgehog_clips', 'hedgehog_scenes']
LOOKS = ['common', 'blonde', 'albino']
SKIP = ['ball-out-b',          # another way out of the ball, being chosen
        'walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter',          # studies: the game walks side on
        'held-ball', 'land-ball', 'ball-in', 'ball-in-walk']                                 # thrown, it lands on its feet until the game can roll it
ENDS = {'turn': ('stand', 'back'), 'bump-a': ('walking', 'stand'), 'bump-b': ('walking', 'stand')}
RESTS = {'ball': 'ball-rest', 'walk': 'walk'}
JOINS = ['ball-peek', 'ball-out']                                        # the way out of the fright that hedgehog_defence leaves it in
WALL = 57
WEAR = {'beanie': ['hat'], 'glasses': ['glasses'], **{n: [n] for n in rabhog_wardrobe.FOR['hedgehog']}}
SIDED = ['scarf', 'quill_apple', 'autumn_leaves', 'flower_bonnet']
WEAR_USES = ['kitten_wear', 'ottsq_wardrobe']
LENS = (25 / 90, 0.52)


def wardrobe():
    return rabhog_wardrobe.wardrobe('hedgehog')


def hung(wd, name, mod, clip, k, rs, left):
    r = rs[k]
    if wd.items[name]['kind'] != 'neck':
        return name, r
    if 'neck' not in r or abs(r['head'][4]) > wd.back:                    # a shut ball, or the quills hide it
        return None
    return name, r, E.ON, -5 if any(f[3] for f in r['feet'].values()) else None
