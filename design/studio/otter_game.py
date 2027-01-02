"""The otter's game sheet: what kit_export.py puts into the game, and what the game calls it (the format is at the top of that file)."""
import flat_wardrobe as F
import kit as K
import otter_river
import ottsq_sword
import ottsq_wardrobe as W

SPECIES = SHAPE = 'otter'
CLIPS = ['otter_clips', 'otter_sword', 'otter_pebble', 'otter_river']
LOOKS = ['common', 'sea', 'snow']
# studies of the walk and the run from other sides, and clips that only the films use
SKIP = ['walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter', 'lope', 'lope-out', 'lope-threequarter', 'hop', 'stand_tall', 'sit-down-moving',
        'stand-up-moving', 'turn-moving']
JOINS = [*ottsq_sword.JOINS, 'flop', 'get-up', 'lope-in', 'slide-in', 'slide-out', 'settle']
RESTS = ottsq_sword.RESTS
SIDED, WEAR_USES = W.SIDED + F.sided('otter'), [*W.USES, 'otter_river']


def hung(wd, n, mod, clip, k, rs, left=False):
    """As its wardrobe has it; and the pool and the nest, which are not worn, but the game lays them under and over it the same way."""
    if n in otter_river.PIECES:
        return otter_river.hung(n, clip, k)
    got = W.hung(wd, n, mod, clip, k, rs, left)
    if got and mod is otter_river and otter_river.under(clip, k):            # what it wears is cut at the water, as it is
        if wd.items[n]['kind'] == 'face':
            return got if max((e[1] for e in rs[k].get('eyes', {}).values()), default=-1) > 6 else None
        return (*got[:2], got[2] if len(got) > 2 else None, 1.5)
    return got


def wardrobe():
    w = W.wardrobe('otter')
    w.items.update(otter_river.props())
    return w


WEAR = {**W.names(W.wardrobe('otter'), 'otter'), **otter_river.WEAR}
K.size(0.66)                                                              # the clothes' files may have loaded another critter, and the kit keeps the last one's size
