"""The lop: the rabbit's own clips, with ears that hang. Its ears need a solve of their own; everything else is borrowed, but for
what a hanging ear does otherwise: it has to swing out from the cheek to be seen to flick, lies down beside it asleep, floats up when it
drops, is shaken by the foot that scratches behind it, and is held further out to be washed."""
import copy
import math

from kit_act import add, bump, hold
from rabbit_clips import CLIPS as _C
from rabbit_clips import POSES as _P
from rabbit_model import LOOKS as _L
from rabbit_model import model as _model

SPECIES, USES = 'rabbit-lop', ('rabbit_model',)
LOOKS = {'common': _L['common']}
CLIPS = {n: copy.copy(c) for n, c in _C.items()}


def _too(name, extra):
    pose = _C[name].pose
    CLIPS[name].pose = lambda t: add(dict(pose(t)), extra(t))


def _asleep(name):
    """An upright ear falls out to the side; a hanging one has only to lie down on the floor."""
    pose = _C[name].pose

    def f(t):
        p = dict(pose(t))
        for n in ('ear_wl', 'ear_wr'):
            p[n] = min(p[n], 20.0) + 0.32 * max(0.0, p[n] - 20.0)
        return p
    CLIPS[name].pose = f


def _under(name):
    """The ear it lies on is tucked in under its cheek; hanging out, it would go down through the floor."""
    pose = _C[name].pose

    def f(t):
        p = dict(pose(t))
        k = min(1.0, max(0.0, abs(p['roll']) - 25.0) / 35.0)
        p['ear_wl'] += (-14.0 - p['ear_wl']) * k
        p['ear_bl'] -= 20.0 * k
        return p
    CLIPS[name].pose = f


def floating(name):
    """Out from the cheeks as the head drops, in against them as it is thrown up, a little after it."""
    c = _C[name]
    high = lambda t: (lambda p: p['y'] + p['head'][1] + (c.path(t % c.T)[1] if c.path else 0.0))(c.pose(t % c.T))

    def f(t):
        v = (high(t - 0.03) - high(t - 0.11)) / 0.08                      # units a second
        w = 60.0 * math.tanh(max(0.0, -v) / 110.0)
        return dict(ear_wl=w, ear_wr=w)
    _too(name, f)


_too('ear_flick', lambda t: dict(ear_wl=64 * bump(t, 0.13, 0.36) + 34 * bump(t, 0.36, 0.56)))
_too('groom-ear', lambda t: (lambda k: dict(fl=(-3 * k, 0, 24 * k), fr=(12 * k, 0, 18 * k), ear_wl=-30 * k))(hold(t, 0.18, 2.36, 0.14, 0.14)))
_too('hello', lambda t: (lambda k: dict(fr=(-14 * k, -10 * k, 30 * k)))(hold(t, 0.76, 1.42, 0.10, 0.10)))      # the paw waves in front of the ear, not behind it
_too('scratch', lambda t: dict(br=(-6 * (k := hold(t, 0.24, 1.80, 0.12, 0.10)), -20 * k, 40 * k), ear_wr=60 * k + 12 * math.cos(math.tau * 5.0 * (t - 0.34)) * (hold(t, 0.34, 1.06, 0.08) + hold(t, 1.26, 1.72, 0.08))))
for _n in ('nap', 'fall-asleep', 'wake'):
    _asleep(_n)
for _n in ('flop', 'flop-rest', 'flop-up'):
    _under(_n)
POSES = {**_P, 'flopped': CLIPS['flop-rest'].pose(0.0), 'nap': CLIPS['nap'].pose(0.0)}
for _n in ('walk', 'walk-threequarter', 'walk-towards', 'walk-away', 'walk-away-threequarter', 'bound'):
    floating(_n)


def model(p):
    return _model(p, lop=True)
