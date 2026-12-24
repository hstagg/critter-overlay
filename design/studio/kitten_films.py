"""The kitten's films: `python kitten_films.py [name ...]`, into out/kitten/film/ (not committed). Frames must be drawn first."""
import sys

import kit_stage as S
import kitten_clips as C
import kitten_scenes as N

OUT, WALL = 'out/kitten/film', 94.0


def pair(base, parts=('',), b=None):
    """Two kittens in a scene, A from the left and B facing it, standing reach + reach apart."""
    b = b or base
    a = [f'{base}-a{p}' if isinstance(p, str) else (f'{base}-a{p[0]}', p[1]) for p in parts]
    c = [f'{b}-b{p}' if isinstance(p, str) else (f'{b}-b{p[0]}', p[1]) for p in parts]
    first = lambda q: q if isinstance(q, str) else q[0]
    x = N.REACH[first(a[0])]
    y = N.REACH[first(c[0])]
    return [S.Actor(N, a, x=-x), S.Actor(N, c, x=y, face=-1, look='grey_tabby')]


LOOP3 = ('-in', ('-loop', 3), '-out')
FALL = 3 * C.CLIPS['climb'].path(C.CLIPS['climb'].T)[1] + sum(C.CLIPS[c].path(C.CLIPS[c].T)[1] if C.CLIPS[c].path else 0 for c in ('wall-on', 'wall-off'))
NAMES = {'stand-rest': 'Standing', 'sit-rest': 'Sitting', 'walk-start': 'Setting off', 'walk': 'Walking', 'walk-stop': 'Stopping', 'turn': 'Turning round', 'hunt': 'The hunt',
         'ear_flick': 'An ear flick', 'loaf-rest': 'A loaf', 'fall-asleep': 'Falling asleep', 'nap': 'Asleep', 'wake': 'Waking', 'look_at_cursor': 'Watching the pointer', 'pickup': 'Picked up',
         'air': 'Falling', 'land': 'Landing', 'wall-on': 'Onto a wall', 'climb': 'Climbing', 'wall-off': 'Letting go', 'hello': 'Hello', 'tickle': 'A tickle', 'let-go': 'Let go', 'held': 'Held'}
ALL = {
    'moves-1-walk': ['stand-rest', 'walk-start', ('walk', 4), 'walk-stop', 'turn', 'walk-start', ('walk', 2), 'walk-stop', 'turn', 'sit-down', 'sit-rest', 'stand-up'],
    'moves-2-views': [('walk-threequarter', 4), ('walk-towards', 4), ('walk-away-threequarter', 4), ('walk-away', 4)],
    'moves-3-sitting': ['sit-rest', 'sit_and_look', 'ear_flick', 'tail_swish', 'listen', 'yawn', 'sneeze', 'shake_off', 'wake_up', 'sit-rest'],
    'moves-4-washing': ['sit-rest', 'groom', 'sit-rest', 'scratch', 'sit-rest'],
    'moves-5-sleep': ['sit-rest', 'lie-down', 'loaf-rest', 'fall-asleep', ('nap', 2), 'wake', 'loaf-up', 'stand-up', 'stretch', 'stand-rest'],
    'moves-6-play': ['stand-rest', 'chase_tail', 'stand-rest', 'sit-down', 'hello', 'tickle', 'sit-rest'],
    'moves-7-hand': ['sit-rest', ('pickup', 1, 90), ('held', 2), ('let-go', 1, -14), ('air', 1, -76), 'land', 'sit-down', 'dizzy'],
    'moves-8-wall': ['stand-rest', 'wall-on', ('climb', 3), 'wall-off', ('air', 1, -FALL), 'land'],
}
FILMS = {
    'hunt': lambda: [S.Actor(C, ['stand-rest', 'hunt', 'walk-start', ('walk', 3), 'walk-stop', 'turn', 'hunt'])],
    'sniff': lambda: pair('sniff'), 'stare': lambda: pair('stare_contest', LOOP3), 'play_bow': lambda: pair('play_bow'),
    'groom_each_other': lambda: pair('mutual_groom', ('-in', ('-loop', 2), '-out')), 'sit_together': lambda: pair('sit_together', ('-in', ('-loop', 2), '-out')),
    'bump': lambda: pair('bump'), 'tussle': lambda: pair('kitten_tussle'),
    'near_miss': lambda: [S.Actor(N, ['near_miss-a'], x=-122)], 'hedgehog': lambda: [S.Actor(N, ['hedgehog_defence-b'], x=-142)],
}

FILMS.update({n: (lambda n=n, rows=rows: [S.Actor(C, rows, x=-C.IN if n == 'moves-8-wall' else 0.0)]) for n, rows in ALL.items()})

if __name__ == '__main__':
    for n in sys.argv[1:] or FILMS:
        print(S.film(n, FILMS[n](), OUT, NAMES, wall=WALL if n == 'moves-8-wall' else None), flush=True)
