"""The rabbit's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file)."""
import kit_export as E
import rabhog_wardrobe

SPECIES = SHAPE = KIND = 'rabbit'
CLIPS = ['rabbit_clips', 'rabbit_scenes']
LOOKS = ['common', 'dutch']
SKIP = ['walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter',          # studies: the game walks side on
        'freeze', 'bolt', 'held-kick', 'tuck', 'tuck-in', 'tuck-out', 'land-hard']           # drawn, and nothing in the game asks for them yet
ENDS = {'bump-a': ('stand', 'stand'), 'bump-b': ('stand', 'stand'), 'near_miss-b': ('sit', 'back:bound')}      # it bolts the other way, and goes on bounding
JOINS = ['bound-stop']
WALL = 84
WEAR = {'beanie': ['hat'], 'glasses': ['glasses'], **{n: [n] for n in rabhog_wardrobe.FOR[KIND]}}
SIDED = ['garden_hat', 'scarf', 'carrot_scarf', 'flower_bonnet']
WEAR_USES = ['kitten_wear', 'ottsq_wardrobe']


def wardrobe():
    return rabhog_wardrobe.wardrobe(KIND)


def hung(wd, name, mod, clip, k, rs, left):
    """By its record; what hangs from the neck is cut level with the floor while it has a foot on it."""
    r = rs[k]
    if wd.items[name]['kind'] != 'neck':
        return name, r
    return name, r, E.ON, -5 if any(f[3] for f in r['feet'].values()) else None
