"""The golden kitten, royal: the kitten's own clips in gold (golden_model.py)."""
from golden_clips import CLIPS, POSES, REACH  # noqa: F401  (kit_out reads them here)
from golden_model import look
from kitten_model import model as _model
from kitten_sword import S0

SPECIES, USES = 'golden-royal', ('kitten_model', 'ottsq_sword', 'golden_model', 'golden_royal')
LOOKS = {'common': look(gem=True, star=True)}
model = S0.hands(lambda p: _model(p, 'royal'))
