"""The hedgehog's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file)."""
import kit_export as E
import rabhog_wardrobe

SPECIES = SHAPE = 'hedgehog'
CLIPS = ['hedgehog_clips', 'hedgehog_scenes']
LOOKS = ['common', 'blonde', 'albino']
SKIP = ['walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter']
NAMES = {'ball-in': 'ball_up-in', 'ball-rest': 'ball_up', 'ball-out': 'ball_up-out'}      # its ball is a move that goes round: in, shut, a peek, out
RESTS = {'ball': 'ball_up'}
JOINS = ['ball-peek', 'ball-in-walk']
WALL = 57
WEAR = {'beanie': ['hat'], 'scarf': ['scarf'], 'glasses': ['glasses']}
WEAR_USES = ['kitten_wear']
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
