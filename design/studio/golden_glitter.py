"""The golden kitten, glitter: the kitten's own clips in gold (golden_model.py)."""
from golden_clips import CLIPS, POSES, REACH  # noqa: F401  (kit_out reads them here)
from golden_model import look
from kitten_model import model as _model
from kitten_sword import S0

SPECIES, USES = 'golden-glitter', ('kitten_model', 'ottsq_sword', 'golden_model', 'golden_glitter')
LOOKS = {'common': look()}
model = S0.hands(lambda p: _model(p, None))
