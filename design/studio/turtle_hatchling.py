"""The turtle's moves on the hatchling: the same clips, its own shape (turtle_clips.py). Its legs are 16% shorter, so it covers
that much less ground, and it stands nearer in a scene (where its nose or its shell's side is, measured from the drawings)."""
import copy
from functools import partial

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


def _own(name, c):
    c = copy.copy(c)
    if name == 'dragon_ride-a':                                      # there the dragon has the say: the same way, with more steps
        own = ride(SIZE)
        c.pose = lambda t, k=own.T / c.T: dict(own.pose(t * k), light=LIGHT(t))
        return c
    if c.path:
        c.path = lambda t, f=c.path: tuple(v * SIZE for v in f(t))
    if c.note.startswith('reach'):
        scene = name.split('-')
        far = REACH.get(f'{scene[0]}-{scene[-1]}', REACH.get(scene[0]))
        if c.path and scene[0] == 'sit_together':                    # it starts further off and comes nearer itself
            far += round(c.path(c.T)[0])
        c.note = f'reach {far}. ' + c.note.split('. ', 1)[1]
    return c


CLIPS = {n: _own(n, c) for n, c in _CLIPS.items()}
