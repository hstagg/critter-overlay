"""The lop's game sheet: the rabbit's clips with ears that hang, in a folder of their own (rabbit_game.py)."""
from rabbit_game import ENDS, JOINS, RESTS, SIDED, SKIP, WALL, WEAR, WEAR_USES, hung      # noqa: the exporter reads them here
from rabbit_game import HOLDS
from rabbit_scenes import REACH                                                         # noqa: how far apart a pair stands
import rabhog_wardrobe

SPECIES, SHAPE = 'rabbit', 'rabbit_lop'
CLIPS = ['rabbit_lop', 'rabbit_lop_scenes'] + ['rabbit_lop_sword'] * HOLDS
LOOKS = ['common']


def wardrobe():
    return rabhog_wardrobe.wardrobe('lop')
