"""The turtle's moves on the sprout: the same clips, its own shape (turtle_clips.py)."""
from functools import partial

from turtle_clips import ALL, CLIPS, POSES, model as _model

SPECIES = 'turtle-sprout'
USES = ('turtle_sprout', 'turtle_clips', 'turtle_model', 'turtle_moves', 'turtle_tables', 'duckling_motion', 'duckling_forms')
model = partial(_model, kind='sprout')
LOOKS = {'sprout': ALL['sprout']}
