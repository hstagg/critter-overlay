"""The turtle's moves on the sprout: the same clips, its own shape (turtle_clips.py)."""
from functools import partial

from turtle_clips import ALL, CLIPS, POSES, V, model as _model

SPECIES = 'turtle-sprout'
USES = ('turtle_model', 'duckling_forms')      # the scripts a picture depends on besides its pose
model = partial(_model, kind='sprout')
LOOKS = {'sprout': ALL['sprout']}
