"""The kitten's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file)."""
import kitten_wear
from kit_wear import Wardrobe

SPECIES = SHAPE = 'kitten'
CLIPS = ['kitten_clips', 'kitten_scenes', 'kitten_dragon']
LOOKS = ['common', 'calico', 'calico-other', 'snow']
SKIP = ['walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter']          # studies: the game walks side on
WEAR = {'beanie': ['hat'], 'scarf': ['scarf'], 'glasses': ['glasses']}


def wardrobe():
    return Wardrobe(kitten_wear.ITEMS)
