"""The bamboo panda: the panda's own clips, chewing a sprig that slides through its mouth as it turns (panda_model.py, version 'bamboo')."""
from panda_clips import CLIPS, POSES  # noqa: F401  (kit_out reads them here)
from panda_model import LOOKS as _L
from panda_model import model as _model

SPECIES, USES = 'panda-bamboo', ('panda_model', 'panda_poses', 'panda_clips', 'kit_act', 'scene_parts', 'panda_bamboo')
LOOKS = {'common': _L['common']}


def model(p):
    return _model(p, 'bamboo')
