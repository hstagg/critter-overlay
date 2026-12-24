"""The golden kitten, royal: the kitten's own clips in gold (golden_model.py)."""
from golden_model import look
from kitten_clips import CLIPS, POSES  # noqa: F401  (kit_out reads them here)
from kitten_model import model as _model

SPECIES, USES = 'golden-royal', ('kitten_model', 'kitten_poses', 'kitten_clips', 'kit_act', 'golden_model', 'golden_royal')
LOOKS = {'common': look(gem=True, star=True)}


def model(p):
    return _model(p, 'royal')
