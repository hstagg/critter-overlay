"""The turtle's moves on the hatchling: the same clips, its own shape (turtle_clips.py)."""
from functools import partial

from turtle_clips import ALL, CLIPS, POSES, model as _model

SPECIES = 'turtle-hatchling'
USES = ('turtle_model', 'duckling_forms')      # the scripts a picture depends on besides its pose
model = partial(_model, kind='hatchling')
LOOKS = {'hatchling': ALL['hatchling']}
