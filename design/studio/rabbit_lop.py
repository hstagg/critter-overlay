"""The lop: the rabbit's own clips, with ears that hang. Its ears need a solve of their own; everything else is borrowed, but for the
ear flick, which on a hanging ear has to swing it out from the cheek to be seen at all."""
import copy

from kit_act import add, bump
from rabbit_clips import CLIPS as _C
from rabbit_clips import POSES  # noqa: F401  (kit_out reads it here)
from rabbit_model import LOOKS as _L
from rabbit_model import model as _model

SPECIES, USES = 'rabbit-lop', ('rabbit_model',)
LOOKS = {'common': _L['common']}
CLIPS = {**_C, 'ear_flick': copy.copy(_C['ear_flick'])}
CLIPS['ear_flick'].pose = lambda t: add(dict(_C['ear_flick'].pose(t)), dict(ear_wl=64 * bump(t, 0.13, 0.36) + 34 * bump(t, 0.36, 0.56)))


def model(p):
    return _model(p, lop=True)
