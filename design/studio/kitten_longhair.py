"""The fluffy longhair: the kitten's own clips on a shape of its own (a ruff round the face, a plume of a tail)."""
from kitten_clips import CLIPS, POSES  # noqa: F401  (kit_out reads them here)
from kitten_model import model as _model
from kitten_model import tabby

SPECIES, USES = 'kitten-longhair', ('kitten_model', 'kitten_poses', 'kitten_clips', 'kit_act', 'kitten_longhair')
LOOKS = {'common': tabby('#F8D9B0', '#E6A66B')}


def model(p):
    return _model(p, 'longhair')
