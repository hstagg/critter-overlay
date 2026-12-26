"""The golden kitten's game sheet, glitter: what kit_export.py puts into the game (the format is at the top of that file)."""
import kitten_game
from kitten_game import JOINS, RESTS, SIDED, SKIP, WEAR_USES, hung, wardrobe  # noqa: F401

SPECIES, SHAPE = 'golden_kitten', 'golden_glitter'
CLIPS = ['golden_glitter']
LOOKS = ['common']
WEAR = {n: w for n, w in kitten_game.WEAR.items() if n not in kitten_game.KITTENS_OWN}
WEAR_FROM = 'kitten'
