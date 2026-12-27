"""The kitten's films: `python kitten_films.py [name ...]`, into out/kitten/film/ (not committed). Frames must be drawn first."""
import importlib
import os
import subprocess
import sys

import kit as K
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
CLIMBED = 4 * C.CLIPS['climb'].path(C.CLIPS['climb'].T)[1] + C.CLIPS['wall-off'].path(C.CLIPS['wall-off'].T)[1]     # how high it is when it lets go


def dropping(top, v0):
    """It falls the last `top` units, already going down at v0 units a second."""
    f = lambda t: -v0 * t - C.G / 2 * t * t
    f.T = round(((v0 * v0 + 2 * C.G * top) ** 0.5 - v0) / C.G * 30) / 30
    return f


def slipping(t):
    """The hand opens a tenth of a second into `let-go`."""
    return -C.G / 2 * max(0.0, t - 0.1) ** 2


NAMES = {'stand-rest': 'Standing', 'sit-rest': 'Sitting', 'walk-start': 'Setting off', 'walk': 'Walking', 'walk-stop': 'Stopping', 'turn': 'Turning round', 'hunt': 'The hunt',
         'ear_flick': 'An ear flick', 'loaf-rest': 'A loaf', 'fall-asleep': 'Falling asleep', 'nap': 'Asleep', 'wake': 'Waking', 'look_at_cursor': 'Watching the pointer', 'pickup': 'Picked up',
         'air': 'Falling', 'land': 'Landing', 'wall-on': 'Onto a wall', 'climb': 'Climbing', 'wall-off': 'Letting go', 'hello': 'Hello', 'tickle': 'A tickle', 'let-go': 'Let go', 'held': 'Held', 'dance': 'Dancing', 'celebrate': 'Celebrating', 'fly': 'Flying', 'lucky_wave': 'The lucky wave'}
ALL = {
    'moves-1-walk': ['stand-rest', 'walk-start', ('walk', 4), 'walk-stop', 'turn', 'walk-start', ('walk', 2), 'walk-stop', 'turn', 'sit-down', 'sit-rest', 'stand-up'],
    'moves-3-sitting': ['sit-rest', 'sit_and_look', 'ear_flick', 'tail_swish', 'listen', 'yawn', 'sneeze', 'shake_off', 'wake_up', 'sit-rest'],
    'moves-4-washing': ['sit-rest', 'groom', 'sit-rest', 'scratch', 'sit-rest'],
    'moves-5-sleep': ['sit-rest', 'lie-down', 'loaf-rest', 'fall-asleep', ('nap', 2), 'wake', 'loaf-up', 'stand-up', 'stretch', 'stand-rest'],
    'moves-6-play': ['stand-rest', 'chase_tail', 'stand-rest', 'sit-down', 'hello', 'tickle', 'sit-rest'],
    'moves-7-hand': ['sit-rest', ('pickup', 1, lambda t: 150 * float(K.ease(t / 0.5))), ('held', 2), ('let-go', 1, slipping), ('air', 1, dropping(150 + slipping(C.CLIPS['let-go'].T), C.G * (C.CLIPS['let-go'].T - 0.1))), 'land', 'sit-down', 'dizzy'],
    'moves-9-hats': ['sit-rest', 'dance-in', ('dance', 2), 'dance-out', 'sit-rest', 'celebrate', 'sit-rest', 'stand-up', 'fly-in', ('fly', 2), 'fly-out', 'stand-rest'],
    'moves-8-wall': ['stand-rest', 'wall-on', ('climb', 4), 'wall-off', ('air', 1, dropping(CLIMBED, 420.0)), 'land'],
}
FILMS = {
    'hunt': lambda: [S.Actor(C, ['stand-rest', 'hunt', 'walk-start', ('walk', 3), 'walk-stop', 'turn', 'hunt'])],
    'sniff': lambda: pair('sniff'), 'stare': lambda: pair('stare_contest', LOOP3), 'play_bow': lambda: pair('play_bow'),
    'groom_each_other': lambda: pair('mutual_groom', ('-in', ('-loop', 2), '-out')), 'sit_together': lambda: pair('sit_together', ('-in', ('-loop', 2), '-out')),
    'bump': lambda: pair('bump'), 'tussle': lambda: pair('kitten_tussle'),
    'near_miss': lambda: [S.Actor(N, ['near_miss-a'], x=-122)], 'hedgehog': lambda: [S.Actor(N, ['hedgehog_defence-b'], x=-142)],
}

FILMS.update({n: (lambda n=n, rows=rows: [S.Actor(C, rows, x=-C.IN if n == 'moves-8-wall' else 0.0)]) for n, rows in ALL.items()})


for v in ('glitter', 'lynx', 'royal'):                                       # the golden kitten: the same clips, in gold
    mod = importlib.import_module('golden_' + v)
    FILMS[f'golden-{v}'] = lambda mod=mod: [S.Actor(mod, ['stand-rest', 'hunt', 'walk-start', ('walk', 3), 'walk-stop', 'turn', 'sit-down', 'sit-rest', 'groom', 'yawn', 'lucky_wave-in', ('lucky_wave', 3),
                                                       'lucky_wave-out', 'sit-rest'])]


def views(out=OUT):
    """The four walks that are not side-on, all at once, each kept in the middle of its own quarter."""
    names = ['walk-threequarter', 'walk-towards', 'walk-away-threequarter', 'walk-away']
    parts = [S.film('part-' + n, [S.Actor(C, [(n, 7)])], out, {n: 'Walking'}, size=(620, 330), tail=0, keep=True) for n in names]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *[a for p in parts for a in ('-i', p)], '-filter_complex', '[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack', '-c:v', 'libx264',
                    '-threads', '2', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/moves-2-views.mp4'], check=True)
    for p in parts:
        os.remove(p)
    return f'{out}/moves-2-views.mp4'


if __name__ == '__main__':
    for n in sys.argv[1:] or [*[f for f in FILMS if 'golden' not in f], 'moves-2-views']:
        print(views() if n == 'moves-2-views' else S.film(n, FILMS[n](), OUT, NAMES, wall=WALL if n == 'moves-8-wall' else None), flush=True)
