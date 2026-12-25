"""The panda's and the unicorn's films: `python pu_films.py [name ...]`, into out/panda/film/ and out/unicorn/film/ (not committed).

Frames must be drawn first. A scene between two species is laid out in pixels, as each has its own size.
"""
import importlib
import os
import subprocess
import sys

from PIL import Image

import kit as K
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
         'climb-down': 'Climbing down', 'wall-off': 'Letting go', 'put-down': 'Put down', 'hello': 'Hello', 'tickle-in': 'A tickle', 'tickle': 'A tickle', 'tickle-out': 'A tickle',
         'lie-down': 'Lying down', 'loaf-up': 'Sitting up', 'wake_up': 'Just woken', 'ear_flick': 'An ear flick', 'sit_and_look': 'Looking about', 'listen': 'Listening', 'yawn': 'A yawn', 'sneeze': 'A sneeze',
         'shake_off': 'A shake', 'groom': 'Washing', 'stretch': 'A stretch', 'tail_swish': 'A swish of the tail', 'dizzy': 'Dizzy', 'hop': 'A hop', 'celebrate': 'Hooray', 'dance-in': 'Dancing', 'dance': 'Dancing',
         'dance-out': 'Dancing', 'fly-in': 'Flying', 'fly': 'Flying', 'fly-out': 'Flying', 'sniff-a': 'Nose to nose', 'play_bow-a': 'Come and play', 'bump-a': 'Bump',
         **{f'stare_contest-a-{p}': 'Who blinks first' for p in ('in', 'loop', 'out')}, **{f'mutual_groom-a-{p}': 'A wash for a friend' for p in ('in', 'loop', 'out')},
         **{f'sit_together-a-{p}': 'Side by side' for p in ('in', 'loop', 'out')}, **{f'panda_snuggle-a-{p}': 'A snuggle' for p in ('in', 'loop', 'out', 'low-in', 'low-loop', 'low-out')}}

MOVES = {
    'panda': {
        'gaits': ['stand-rest', 'walk-start', ('walk', 4), 'walk-stop', 'turn', 'walk-start', ('walk', 2), 'walk-stop', 'turn', 'sit-down', 'sit-rest', 'panda_roll', 'sit-rest'],
        'nap': ['sit-rest', 'lie-down', 'loaf-rest', 'fall-asleep', ('nap', 2), 'wake', 'loaf-up', 'sit-rest'],
        'little-things': ['sit-rest', 'yawn', 'sneeze', 'shake_off', 'listen', 'ear_flick', 'sit_and_look', 'groom', 'wake_up', 'stretch', 'sit-rest'],
        'with-you': ['sit-rest', 'hello', 'tickle-in', ('tickle', 2), 'tickle-out', 'pickup', ('held', 2), 'put-down', 'pickup', 'held', 'let-go', 'air', 'land', 'dizzy', 'sit-rest'],
        'wall': ['wall-on', ('climb', 5), 'wall-off', 'air', 'land', 'sit-rest'],
        'other-moves': ['hop', 'celebrate', 'dance-in', ('dance', 2), 'dance-out', 'fly-in', ('fly', 2), 'fly-out', 'stand-up', 'stand-rest']},
    'unicorn': {
        'gaits': ['stand-rest', 'trot-start', ('trot', 6), 'trot-stop', 'turn', 'trot-start', ('trot', 6), 'trot-stop', 'turn', 'walk-start', ('walk', 4), 'walk-stop', 'prance', 'stand-rest'],
        'nap': ['stand-rest', 'sit-down', 'sit-rest', 'lie-down', 'loaf-rest', 'fall-asleep', ('nap', 2), 'wake', 'loaf-up', 'sit-rest'],
        'little-things': ['sit-rest', 'yawn', 'sneeze', 'listen', 'tail_swish', 'sit_and_look', 'wake_up', 'stand-up', 'shake_off', 'stretch', 'stand-rest'],
        'with-you': ['stand-rest', 'hello', 'sit-down', 'tickle-in', ('tickle', 3), 'tickle-out', 'pickup', ('held', 2), 'put-down', 'pickup', 'held', 'let-go', 'air', 'land', 'dizzy', 'stand-rest'],
        'wall': ['wall-on', ('climb', 4), 'wall-off', 'air', 'land', 'stand-rest'],
        'other-moves': ['hop', 'celebrate', 'dance-in', ('dance', 3), 'dance-out', 'fly-in', ('fly', 3), 'fly-out', 'stand-rest']},
}
GAIT = {'panda': ['walk'], 'unicorn': ['trot', 'walk']}
PARTS = dict(sniff=('',), stare_contest=('-in', ('-loop', 3), '-out'), play_bow=('',), mutual_groom=('-in', ('-loop', 2), '-out'), sit_together=('-in', ('-loop', 2), '-out'), bump=('',), panda_snuggle=('-in', ('-loop', 2), '-out'))


def book(species):
    """Every clip it has, each with its module."""
    return {c: m for m in (importlib.import_module(f'{species}_{k}') for k in ('scenes', 'play', 'clips')) for c in m.CLIPS}


FALLS = {'let-go': 0.10, 'wall-off': 0.28}                                # when the fall starts: the hand opens, the last hooves leave the wall. The clip plays on as it drops


def lifted(species, rs):
    """The same clips with the hand and the fall put in: the game moves the window, so the clips do not."""
    at, rs = book(species), [r if isinstance(r, tuple) else (r, 1) for r in rs]
    T = lambda c: at[c].CLIPS[c].T
    out, high, v = [], 0.0, 0.0
    for i, (c, n) in enumerate(rs):
        up = 0.0
        if c == 'pickup':
            h = 150.0 if any(r[0] == 'put-down' for r in rs[i:i + 3]) else 210.0
            high, up = h, (lambda h: lambda t: h * float(K.ease(t / T('pickup'))))(h)
        elif c in ('climb', 'wall-on'):
            high += n * at[c].CLIPS[c].path(T(c))[1]
        elif c == 'held' and rs[i + 1][0] == 'put-down':                    # the hand brings it down; it is put down when it gets there
            high, up = 0.0, (lambda end: lambda t: -150.0 * float(K.ease((t - end + 0.8) / 0.8)))(n * T('held'))
        elif c in FALLS:
            s = FALLS[c]
            high, v, up = high - 1100.0 * (T(c) - s) ** 2, 2200.0 * (T(c) - s), (lambda s: lambda t: -1100.0 * max(0.0, t - s) ** 2)(s)
        elif c == 'air':
            up = (lambda v: lambda t: -(v * t + 1100.0 * t * t))(v)
            up.T = (-v + (v * v + 4400.0 * high) ** 0.5) / 2200.0
            whole = max(1, round(up.T * 30)) / 30                             # whole pictures, or the last step of the fall is a short one and it seems to catch
            up = (lambda f, k: lambda t: k * f(t))(up, high / -up(whole))
            up.T = whole
            high = v = 0.0
        out.append((at[c], c, n, up))
    return out


def views(species, gait):
    """A gait from the four sides that are not the side, all at once, each kept in its own quarter."""
    m, out = importlib.import_module(f'{species}_clips'), f'out/{species}/film'
    parts = [S.film('part-' + d, [S.Actor(m, [(f'{gait}-{d}', 6 if gait == 'walk' else 9)])], out, {f'{gait}-{d}': d.replace('-', ', ').replace('threequarter', 'three-quarter').capitalize()}, size=(960, 480), tail=0, keep=True)
             for d in ('threequarter', 'towards', 'away-threequarter', 'away')]
    cut = ''.join(f'[{i}]split[c{i}][d{i}];[c{i}]crop=480:44:0:0[e{i}];[d{i}]crop=480:410:240:60[f{i}];[e{i}][f{i}]vstack[v{i}];' for i in range(4))      # its name, and the middle: the small one in the corner would lie over it
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *[a for p in parts for a in ('-i', p)], '-filter_complex', cut + '[v0][v1]hstack[a];[v2][v3]hstack[b];[a][b]vstack', '-c:v', 'libx264',
                    '-threads', '2', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/{gait}-other-ways.mp4'], check=True)
    for p in parts:
        os.remove(p)
    return f'{out}/{gait}-other-ways.mp4'


def pair(scene, a, b, low=False):
    """The two in a scene, `a` from the left and `b` waiting on the right: any two species with a <species>_scenes.py."""
    mods = [importlib.import_module(x + '_scenes') for x in (a, b)]
    mark = lambda s: scene + '-' + s + ('-low' if low and s == 'a' else '')
    rs = [[(m, mark(s) + (p if isinstance(p, str) else p[0]), 1 if isinstance(p, str) else p[1]) for p in PARTS[scene]] for m, s in zip(mods, 'ab')]
    far = [float(m.CLIPS[r[0][1]].note.split('reach ')[1].split()[0]) for m, r in zip(mods, rs)]
    if scene == 'bump':                                                     # they walk into it
        for i, x in enumerate((a, b)):
            m = importlib.import_module(x + '_clips')
            g = 'trot' if x == 'unicorn' else 'walk'
            if g in m.CLIPS:
                n = max(1, round(1.2 / m.CLIPS[g].T))
                rs[i].insert(0, (m, g, n))
                far[i] += n * m.CLIPS[g].path(m.CLIPS[g].T)[0]
    return [S.Actor(mods[0], rs[0], x=-far[0]), S.Actor(mods[1], rs[1], x=far[1], face=-1)]


def _along(species, clip):
    c = book(species)[clip].CLIPS[clip]
    return c.path(c.T)[0] if c.path else 0.0


def one(species, name):
    out = f'out/{species}/film'
    if name.endswith('-other-ways'):
        return views(species, name.split('-')[0])
    if name.startswith('pair:'):                                            # pair:SCENE:A:B[:low]
        _, scene, a, b, *low = name.split(':')
        return S.film(f'{scene}-{a}-{b}', pair(scene, a, b, bool(low)), out, NAMES, follow=False)
    rs = MOVES[species][name]
    wall = name == 'wall'
    return S.film(name, [S.Actor(importlib.import_module(species + '_clips'), lifted(species, rs), x=68.0 - WALL[species] - _along(species, 'wall-on') if wall else 0.0)], out, NAMES, size=(960, 720 if name in ('with-you', 'wall') else 540), **(dict(wall=68.0) if wall else {}))      # taller for a lift


WALL = {'panda': 66.0, 'unicorn': 62.0}                                 # how far ahead of itself the wall is once it is on it

if __name__ == '__main__':
    sp = sys.argv[1]
    for n in sys.argv[2:] or [*MOVES[sp], *(g + '-other-ways' for g in GAIT[sp])]:
        print(one(sp, n), flush=True)
