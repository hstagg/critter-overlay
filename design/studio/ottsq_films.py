"""The otter's and squirrel's films for the review pack: `python ottsq_films.py [name ...]`, into out/<species>/film/ and, for the
two together, out/otter/film/pair-*.mp4 (not committed). Frames must be drawn first, and ottsq_small.py run."""
import os
import subprocess
import sys

import kit as K
import kit_out as KO
import kit_stage as S
import otter_clips as O
import squirrel_clips as Q

NAMES = {
    'panda_snuggle-b-in': 'Leaning in for a cuddle', 'panda_snuggle-b-loop': 'Being cuddled', 'panda_snuggle-b-out': 'All done',
    'walk': 'Walking', 'walk-start': 'Setting off', 'walk-stop': 'Stopping', 'sit-down': 'Sitting down', 'sit-down-moving': 'Sitting down', 'sit-rest': 'Sitting', 'stand-up': 'Up again', 'stand-up-moving': 'Up again',
    'stand-rest': 'Standing', 'turn': 'Turning round', 'stand_tall': 'Standing up to look', 'groom': 'Washing its face', 'belly_roll-in': 'The belly roll', 'belly_roll': 'The belly roll', 'belly_roll-out': 'The belly roll',
    'settle': 'Lying down', 'nap': 'Asleep', 'wake': 'Waking', 'lope-in': 'The rolling run', 'lope': 'The rolling run', 'lope-out': 'The rolling run', 'slide-in': 'The belly slide', 'slide': 'The belly slide', 'slide-out': 'The belly slide',
    'yawn': 'A yawn', 'sneeze': 'A sneeze', 'shake_off': 'A shake', 'listen': 'Listening', 'wake_up': 'A stretch on waking', 'ear_flick': 'An ear flick', 'tail_swish': 'A swish of the tail', 'sit_and_look': 'Watching the pointer',
    'tickle': 'A tickle', 'dizzy': 'Dizzy (the game adds its stars)', 'hello': 'Hello', 'hop': 'A hop', 'stretch': 'A stretch', 'pickup': 'Picked up', 'held': 'Held', 'let-go': 'Let go', 'air': 'Falling', 'land': 'Landing', 'wall-on': 'Onto a wall',
    'climb': 'Climbing', 'wall-off': 'Letting go', 'stand_lookout': 'The lookout', 'turn-moving': 'Turning round', 'lie-down': 'Lying down', 'loaf-rest': 'Resting', 'loaf-up': 'Up again', 'flop': 'Lying down', 'get-up': 'Up again', 'fall-asleep': 'Falling asleep', 'chitter': 'Telling you off', 'freeze': 'Freezing',
    'acorn-take': 'An acorn from you', 'acorn-in': 'Finding its acorn', 'acorn-turn': 'An acorn', 'acorn': 'An acorn', 'acorn-out': 'Hiding it again',
    'dance-in': 'Dancing', 'dance': 'Dancing', 'dance-out': 'Dancing', 'fly-in': 'Flying', 'fly': 'Flying', 'fly-out': 'Flying', 'celebrate': 'Hooray (the game adds the confetti)',
    'sniff-a': 'Nose to nose', 'play_bow-a': 'Come and play', 'bump-a': 'Bump', 'splash_play-a': 'Splashing',
    **{f'stare_contest-a-{p}': 'Who blinks first' for p in ('in', 'loop', 'out')}, **{f'mutual_groom-a-{p}': 'A wash for a friend' for p in ('in', 'loop', 'out')},
    **{f'sit_together-a-{p}': 'Side by side' for p in ('in', 'loop', 'out')},
}
MOVES = {
    O: {'1-walk-to-sit': [('walk', 4), 'sit-down-moving', 'sit-rest'],
        '2-walk-and-turn': ['stand-rest', 'walk-start', ('walk', 3), 'turn-moving', ('walk', 3), 'walk-stop', 'stand-rest'],
        '3-belly-roll': ['sit-rest', 'belly_roll-in', ('belly_roll', 2), 'belly_roll-out', 'sit-rest'],
        '4-wash-and-look': ['sit-rest', 'groom', 'sit-rest', 'stand_tall', 'sit-rest'],
        '5-run-and-slide': [('walk', 2), 'lope-in', ('lope', 4), 'slide-in', 'slide', 'slide-slow', 'slide-out', ('walk', 2)],
        '6-nap': ['sit-rest', 'lie-down', 'loaf-rest', 'fall-asleep', ('nap', 2), 'wake', 'sit-rest'],
        '7-little-things': ['sit-rest', 'yawn', 'sneeze', 'shake_off', 'listen', 'ear_flick', 'tail_swish', 'sit_and_look', 'wake_up', 'sit-rest'],
        '8-with-you': ['sit-rest', 'hello', 'tickle', 'sit-rest', 'pickup', ('held', 2), 'let-go', 'air', 'land', 'dizzy', 'sit-rest'],
        '18-down-and-up': ['walk-start', ('walk', 2), 'walk-stop', 'flop', 'loaf-rest', 'get-up', 'sit-down', 'sneeze', 'shake_off', 'sit-rest'],
        '17-snuggle': ['sit-rest', 'panda_snuggle-b-in', 'panda_snuggle-b-loop', 'panda_snuggle-b-out', 'sit-rest'],
        '9-wall': [('walk', 2), 'walk-stop', 'wall-on', ('climb', 2), 'wall-off', 'air', 'land', 'sit-rest'],
        '10-other-moves': ['stretch', 'sit-down', 'hop', 'stand-up-moving', 'lope-in', ('lope', 2), 'lope-out', 'turn', 'sit-down-moving', 'stand-up', 'stand-rest'],
        '12-bought': ['sit-rest', 'dance-in', ('dance', 2), 'dance-out', 'fly-in', ('fly', 2), 'fly-out', 'celebrate', 'sit-rest']},
    Q: {'1-dash-to-sit': ['walk-start', ('walk', 5), 'walk-stop', 'sit-down', 'sit-rest'],
        '2-stop-start-turn': ['stand-rest', 'walk-start', ('walk', 3), 'walk-stop', 'freeze', 'walk-start', ('walk', 2), 'walk-stop', 'turn', 'walk-start', ('walk', 4), 'walk-stop', 'stand-rest'],
        '3-chitter-and-lookout': ['sit-rest', 'chitter', 'sit-rest', 'stand_lookout', 'sit-rest'],
        '4-wash': ['sit-rest', 'groom', 'sit-rest'],
        '5-acorn': ['sit-rest', 'acorn-in', 'acorn-turn', ('acorn', 2), 'acorn-out', 'sit-rest'],
        '6-nap': ['sit-rest', 'lie-down', 'loaf-rest', 'fall-asleep', ('nap', 2), 'wake', 'sit-rest'],
        '7-little-things': ['sit-rest', 'yawn', 'sneeze', 'shake_off', 'listen', 'ear_flick', 'tail_swish', 'sit_and_look', 'wake_up', 'sit-rest'],
        '8-with-you': ['sit-rest', 'hello', 'tickle', 'sit-rest', 'pickup', ('held', 2), 'let-go', 'air', 'land', 'dizzy', 'sit-rest'],
        '18-down-and-up': ['walk-start', ('walk', 2), 'walk-stop', 'flop', 'loaf-rest', 'get-up', 'sit-down', 'sneeze', 'shake_off', 'sit-rest'],
        '17-snuggle': ['sit-rest', 'panda_snuggle-b-in', 'panda_snuggle-b-loop', 'panda_snuggle-b-out', 'sit-rest'],
        '9-wall': ['walk-start', 'walk', 'walk-stop', 'wall-on', ('climb', 2), 'wall-off', 'air', 'land', 'sit-rest'],
        '10-other-moves': ['stretch', 'sit-down', 'hop', 'acorn-take', 'acorn', 'acorn-out', 'stand-up', 'stand-rest'],
        '12-bought': ['sit-rest', 'dance-in', ('dance', 4), 'dance-out', 'fly-in', ('fly', 2), 'fly-out', 'celebrate', 'sit-rest']},
}
PARTS = dict(sniff=('',), stare_contest=('-in', ('-loop', 3), '-out'), play_bow=('',), mutual_groom=('-in', ('-loop', 2), '-out'), sit_together=('-in', ('-loop', 2), '-out'), bump=('',))


def pair(base, a, b):
    """The two in a scene, a from the left and b waiting on the right."""
    rows = lambda s: [f'{base}-{s}{p}' if isinstance(p, str) else (f'{base}-{s}{p[0]}', p[1]) for p in PARTS[base]]
    reach = lambda m, r: float((m.CLIPS[r[0] if isinstance(r[0], str) else r[0][0]].note).split('reach ')[1])
    ra, rb = rows('a'), rows('b')
    xa, xb = reach(a, ra), reach(b, rb)
    if base == 'bump':                                                      # they walk into it: for the same time each
        step = {O: ('walk', 1), Q: ('walk', 2)}
        far = lambda m: step[m][1] * m.CLIPS[step[m][0]].path(m.CLIPS[step[m][0]].T)[0]
        xa, xb, ra, rb = xa + far(a), xb + far(b), [step[a]] + ra, [step[b]] + rb
    return [S.Actor(a, ra, x=-xa), S.Actor(b, rb, x=xb, face=-1)]



def lifted(m, rows):
    """The same clips with the hand and the fall put in: the game moves the window, so the clips do not."""
    hand = 75.0 if m is O else 130.0                                       # as high as leaves its head in the picture
    top = 2 * m.CLIPS['climb'].path(m.CLIPS['climb'].T)[1] + m.CLIPS['wall-on'].path(m.CLIPS['wall-on'].T)[1] if 'climb' in dict(r if isinstance(r, tuple) else (r, 1) for r in rows) else hand
    T, fast = m.CLIPS['let-go'].T, 1400.0
    v, gone = fast * T, 0.5 * fast * T * T
    if 'climb' in str(rows):                                               # it is falling already as it lets go of the wall
        off = m.CLIPS['wall-off']
        (_, a), (_, b) = off.path(off.T - 0.01), off.path(off.T)
        v, gone = (a - b) / 0.01, -b

    def fall(t):
        return -(v * t + 0.5 * fast * t * t)
    left = top - gone
    fall.T = (-v + (v * v + 2 * fast * left) ** 0.5) / fast
    fall.T = max(1, round(fall.T * 30)) / 30                               # whole pictures, or the last bit of it is a slow one
    fast = 2 * (left - v * fall.T) / fall.T ** 2
    ups = {'pickup': lambda t: hand * float(K.ease(t / m.CLIPS['pickup'].T)), 'let-go': lambda t: -0.5 * fast * t * t, 'air': fall}
    return [(r, 1, ups[r]) if r in ups else r for r in rows]


def to_wall(m, rows):
    """Where it sets off from, to be at the wall when it leaps."""
    way = 0.0
    for r in rows:
        c, n = r if isinstance(r, tuple) else (r, 1)
        way += n * m.CLIPS[c].path(m.CLIPS[c].T)[0] if m.CLIPS[c].path else 0.0
        if c == 'wall-on':
            return 0.0 - way


def wall(m, n, rows):
    """Up a wall: the real-size one has a corner of its own with its own wall, or it would climb out of the top."""
    out, who = f'out/{m.SPECIES}/film', lambda: [S.Actor(m, lifted(m, rows), x=to_wall(m, rows))]
    big = S.film('part-big', who(), out, NAMES, wall=68.0, size=(960, 760))
    one = S.film('part-small', who(), out, NAMES, zoom=1, wall=68.0, size=(960, 330))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', big, '-i', one, '-filter_complex', '[1]crop=230:330:365:0,drawbox=color=0x60566f:t=2[s];[0][s]overlay=730:0', '-c:v', 'libx264', '-threads', '2', '-crf', '17',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/{n}.mp4'], check=True)
    os.remove(big)
    os.remove(one)
    return f'{out}/{n}.mp4'


def views(m):
    """The walks that are not side-on, all at once, each kept in the middle of its own quarter. The small one is cut off, or it would sit on the large."""
    w, out = 'walk', f'out/{m.SPECIES}/film'
    parts = [S.film('part-' + d, [S.Actor(m, [(f'{w}-{d}', 6 if m is O else 12)])], out, {f'{w}-{d}': d.replace('-', ', ').replace('threequarter', 'three-quarter').capitalize()}, size=(960, 390), tail=0, keep=True)
             for d in ('threequarter', 'towards', 'away-threequarter', 'away')]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *[a for p in parts for a in ('-i', p)], '-filter_complex', ';'.join(f'[{i}]split[a{i}][b{i}];[a{i}]crop=480:390:240:0[c{i}];[b{i}]crop=230:36:10:8[t{i}];[c{i}][t{i}]overlay=10:8[q{i}]' for i in range(4)) + ';[q0][q1]hstack[a];[q2][q3]hstack[b];[a][b]vstack', '-c:v', 'libx264',
                    '-threads', '2', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/11-other-ways.mp4'], check=True)
    for p in parts:
        os.remove(p)
    return f'{out}/11-other-ways.mp4'


FILMS = {}
for m, sets in MOVES.items():
    for n, rows in sets.items():
        FILMS[f'{m.SPECIES}-{n}'] = (lambda m=m, n=n, rows=rows: wall(m, n, rows) if 'wall' in n else S.film(n, [S.Actor(m, lifted(m, rows))], f'out/{m.SPECIES}/film', NAMES, size=(960, 720 if 'bought' in n else 540)))
    FILMS[f'{m.SPECIES}-11-other-ways'] = lambda m=m: views(m)
for base in PARTS:
    for w, a, b in (('otter-first', O, Q), ('squirrel-first', Q, O)):
        FILMS[f'pair-{base}-{w}'] = lambda base=base, w=w, a=a, b=b: S.film(f'pair-{base}-{w}', pair(base, a, b), 'out/otter/film', NAMES, follow=False)

if __name__ == '__main__':
    for n in [f for f in FILMS if not sys.argv[1:] or any(f.startswith(a) for a in sys.argv[1:])]:
        print(FILMS[n](), flush=True)
