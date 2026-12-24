"""The panda's and the unicorn's films: `python pu_films.py [name ...]`, into out/panda/film/ and out/unicorn/film/ (not committed).

Frames must be drawn first. A scene between two species is laid out in pixels, as each has its own size.
"""
import importlib
import sys

from PIL import Image

import kit_out as O
import kit_stage as S

_png = O.frame_png


def _frame(m, clip, k, look, z):
    """At real size, the big picture made small when only that one was drawn."""
    try:
        return _png(m, clip, k, look, z)
    except FileNotFoundError:
        if z != 1:
            raise
        im = _png(m, clip, k, look, 3)
        return im.resize((round(im.width / 3), round(im.height / 3)), Image.BOX)


O.frame_png = _frame

NAMES = {'stand-rest': 'Standing', 'sit-rest': 'Sitting', 'walk-start': 'Setting off', 'walk': 'Walking', 'walk-stop': 'Stopping', 'trot-start': 'Setting off', 'trot': 'Trotting', 'trot-stop': 'Stopping',
         'turn': 'Turning round', 'sit-down': 'Sitting down', 'stand-up': 'Getting up', 'panda_roll': 'The roll', 'prance': 'The prance', 'loaf-rest': 'Lying down', 'fall-asleep': 'Falling asleep', 'nap': 'Asleep',
         'wake': 'Waking', 'look_at_cursor': 'Watching the pointer', 'pickup': 'Picked up', 'held': 'Held', 'let-go': 'Let go', 'air': 'Falling', 'land': 'Landing', 'wall-on': 'Onto a wall', 'climb': 'Climbing',
         'climb-down': 'Climbing down', 'wall-off': 'Letting go', 'put-down': 'Put down', 'hello': 'Hello', 'tickle': 'A tickle'}

GAITS = {
    'panda': {'gaits': ('panda_clips', ['stand-rest', 'walk-start', ('walk', 4), 'walk-stop', 'turn', 'walk-start', ('walk', 2), 'walk-stop', 'turn', 'sit-down', 'sit-rest', 'panda_roll', 'sit-rest'])},
    'unicorn': {'gaits': ('unicorn_clips', ['stand-rest', 'trot-start', ('trot', 6), 'trot-stop', 'turn', 'trot-start', ('trot', 6), 'trot-stop', 'turn', 'walk-start', ('walk', 4), 'walk-stop', ('unicorn_play', 'prance'), 'stand-rest'])},
}


def rows(rs):
    """A row may name its module first."""
    return [(importlib.import_module(r[0]), *r[1:]) if isinstance(r, tuple) and r[0].split('_')[0] in ('panda', 'unicorn') and r[0].endswith(('_clips', '_play', '_scenes')) else r for r in rs]


def one(species, name):
    mod, rs = GAITS[species][name]
    m = importlib.import_module(mod)
    return S.film(name, [S.Actor(m, rows(rs))], f'out/{species}/film', NAMES)


if __name__ == '__main__':
    sp = sys.argv[1]
    for n in sys.argv[2:] or GAITS[sp]:
        print(one(sp, n), flush=True)
