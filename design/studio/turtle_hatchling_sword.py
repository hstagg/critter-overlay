"""The toy sword on the hatchling: the turtle's clips on its own shape and at its own pace (turtle_sword.py, turtle_hatchling.py)."""
import turtle_hatchling as H
from turtle_sword import CLIPS as _CLIPS, POSES, USES, model_of  # noqa: F401

SPECIES, LOOKS = 'turtle-hatchling', H.LOOKS
CLIPS = {n: H._chin(H._own(n, c)) for n, c in _CLIPS.items()}
model = model_of('hatchling', H.model)
