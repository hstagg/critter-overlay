"""The lop with the toy sword: the rabbit's clips (rabbit_sword.py), its hanging ears floating out as it comes down from a hop."""
import copy
import math

import rabbit_lop
import rabbit_sword as _own
from kit_act import add
from rabhog_sword import hands

SPECIES, USES = 'rabbit-lop', ('rabbit_model', 'rabhog_sword', 'ottsq_sword')
LOOKS, POSES = rabbit_lop.LOOKS, _own.POSES
model = hands(rabbit_lop.model)
CLIPS = {n: copy.copy(c) for n, c in _own.CLIPS.items()}


def _floating(c):
    def f(t, pose=c.pose):
        high = lambda t: pose(t % c.T)['head'][1]
        w = 45.0 * math.tanh(max(0.0, (high(t - 0.11) - high(t - 0.03)) / 0.08) / 110.0)
        return add(dict(pose(t)), dict(ear_wl=w, ear_wr=w))
    return f


CLIPS['march'].pose = _floating(CLIPS['march'])
