"""The lop: the rabbit's own clips, with ears that hang. Its ears need a solve of their own; everything else is borrowed."""
from rabbit_clips import CLIPS, POSES  # noqa: F401  (kit_out reads them here)
from rabbit_model import LOOKS as _L
from rabbit_model import model as _model

SPECIES, USES = 'rabbit-lop', ('rabbit_model',)
LOOKS = {'common': _L['common']}


def model(p):
    return _model(p, lop=True)
