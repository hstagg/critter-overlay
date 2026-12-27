"""The turtle's moves on the hatchling: the same clips, its own shape (turtle_clips.py). Its legs are 16% shorter, so it covers
that much less ground, and it stands nearer in a scene (where its nose or its shell's side is, measured from the drawings)."""
import copy
import math
from functools import partial

import numpy as np

from duckling_forms import ramp
from kit_out import Clip
from turtle_clips import ALL, CLIPS as _CLIPS, POSES, V, model as _model
from turtle_dragon import LIGHT, ride
from turtle_model import KINDS

SPECIES = 'turtle-hatchling'
USES = ('turtle_model', 'duckling_forms')      # the scripts a picture depends on besides its pose
model = partial(_model, kind='hatchling')
LOOKS = {'hatchling': ALL['hatchling']}
SIZE = KINDS['hatchling'][0]
REACH = {'sniff-a': 190, 'sniff-b': 163, 'stare_contest-a': 197, 'stare_contest-b': 171, 'play_bow': 193, 'mutual_groom-a': 197, 'mutual_groom-b': 135,
         'sit_together': 94, 'bump': 168, 'panda_snuggle': 84}


OUT = {'peek_slow': (2.46, 2.86), 'peek_eye': (3.58, 3.98), 'peek_false': (4.58, 4.98)}         # the second push, when its head comes out and grows


def _longer(c, a, b, by=0.35):
    """The same clip with more time for what happens between a and b."""
    was, k = c.pose, (b - a) / (b - a + by)
    return Clip(lambda t: was(t if t < a else a + (t - a) * k if t < b + by else t - by), c.T + by, c.a, c.b, fps=c.fps, note=c.note)


def _own(name, c):
    c = copy.copy(c)
    if name == 'dragon_ride-a':                                      # there the dragon has the say: the same way, with more steps
        own = ride(SIZE)
        c.pose = lambda t, k=own.T / c.T: dict(own.pose(t * k), light=LIGHT(t))
        return c
    if c.path and name not in ('take_off', 'fly_down'):             # it flies as high as any other
        c.path = lambda t, f=c.path: tuple(v * SIZE for v in f(t))
    if name in OUT:
        c = _longer(c, *OUT[name])
    if c.note.startswith('reach'):
        scene = name.split('-')
        far = REACH.get(f'{scene[0]}-{scene[-1]}', REACH.get(scene[0]))
        if c.path and scene[0] == 'sit_together':                    # it starts further off and comes nearer itself
            far += round(c.path(c.T)[0])
        c.note = f'reach {far}. ' + c.note.split('. ', 1)[1]
    return c


def _chin(c):
    """Its head is bigger, so where the turtle's chin comes down to the floor this one's would go through it: the head is held that much higher."""
    was = c.pose

    def pose(t):
        p = was(t)
        if not p.get('wall'):
            h, r, R = model(p).record['head']
            under = float(h[1] - np.sqrt(((R[1] * r) ** 2).sum()))
            p = dict(p, ny=p.get('ny', 0.0) + max(0.0, (math.sqrt(under * under + 9) - under) / 2 - 0.3) / SIZE * float(ramp(p['neck'], 0.45, 0.65)))
        return p
    c.pose = pose
    return c


CLIPS = {n: _chin(_own(n, c)) for n, c in _CLIPS.items()}
