"""The otter's and squirrel's films for the review pack: `python ottsq_films.py [name ...]`, into out/<species>/film/ and, for the
two together, out/otter/film/pair-*.mp4 (not committed). Frames must be drawn first, and ottsq_small.py run."""
import sys

import kit_out as KO
import kit_stage as S
import otter_clips as O
import squirrel_clips as Q

NAMES = {
    'walk': 'Walking', 'walk-start': 'Setting off', 'walk-stop': 'Stopping', 'sit-down': 'Sitting down', 'sit-down-still': 'Sitting down', 'sit-rest': 'Sitting', 'stand-up': 'Up again', 'stand-up-still': 'Up again',
    'stand-rest': 'Standing', 'turn': 'Turning round', 'stand_tall': 'Standing up to look', 'groom': 'Washing its face', 'belly-roll-in': 'The belly roll', 'belly-roll': 'The belly roll', 'belly-roll-out': 'The belly roll',
    'settle': 'Lying down', 'nap': 'Asleep', 'wake': 'Waking', 'lope-in': 'The rolling run', 'lope': 'The rolling run', 'lope-out': 'The rolling run', 'slide-in': 'The belly slide', 'slide': 'The belly slide', 'slide-out': 'The belly slide',
    'yawn': 'A yawn', 'sneeze': 'A sneeze', 'shake_off': 'A shake', 'listen': 'Listening', 'wake_up': 'A stretch on waking', 'ear_flick': 'An ear flick', 'tail_swish': 'A swish of the tail', 'sit_and_look': 'Watching the pointer',
    'tickle': 'A tickle', 'dizzy': 'Dizzy', 'hello': 'Hello', 'hop': 'A hop', 'stretch': 'A stretch', 'pickup': 'Picked up', 'held': 'Held', 'let-go': 'Let go', 'air': 'Falling', 'land': 'Landing', 'wall-on': 'Onto a wall',
    'climb': 'Climbing', 'wall-off': 'Letting go', 'stand_lookout': 'The lookout', 'launch': 'The dash', 'dash': 'The dash', 'stop': 'A dead stop', 'chitter': 'Telling you off', 'freeze': 'Freezing',
    'nut-take': 'An acorn from you', 'nut-fetch': 'Finding its acorn', 'nut-turn': 'An acorn', 'nut-nibble': 'An acorn', 'nut-tuck': 'Hiding it again',
    'sniff-a': 'Nose to nose', 'play_bow-a': 'Come and play', 'bump-a': 'Bump', 'splash_play-a': 'Splashing',
    **{f'stare_contest-a-{p}': 'Who blinks first' for p in ('in', 'loop', 'out')}, **{f'mutual_groom-a-{p}': 'A wash for a friend' for p in ('in', 'loop', 'out')},
    **{f'sit_together-a-{p}': 'Side by side' for p in ('in', 'loop', 'out')},
}
MOVES = {
    O: {'1-walk-to-sit': [('walk', 4), 'sit-down', 'sit-rest'],
        '2-walk-and-turn': ['stand-rest', 'walk-start', ('walk', 3), 'turn', ('walk', 3), 'walk-stop', 'stand-rest'],
        '3-belly-roll': ['sit-rest', 'belly-roll-in', ('belly-roll', 2), 'belly-roll-out', 'sit-rest'],
        '4-wash-and-look': ['sit-rest', 'groom', 'sit-rest', 'stand_tall', 'sit-rest'],
        '5-run-and-slide': [('walk', 2), 'lope-in', ('lope', 4), 'slide-in', ('slide', 2), 'slide-out', ('walk', 2)],
        '6-nap': ['sit-rest', 'settle', ('nap', 3), 'wake', 'sit-rest'],
        '7-little-things': ['sit-rest', 'yawn', 'sneeze', 'shake_off', 'listen', 'ear_flick', 'tail_swish', 'sit_and_look', 'wake_up', 'sit-rest'],
        '8-with-you': ['sit-rest', 'hello', 'tickle', 'sit-rest', 'pickup', ('held', 2), 'let-go', ('air', 1), 'land', 'dizzy', 'sit-rest'],
        '9-splash': ['stand-rest', 'splash_play-a', 'stand-rest']},
    Q: {'1-dash-to-sit': ['launch', ('dash', 5), 'stop', 'sit-down', 'sit-rest'],
        '2-stop-start-turn': ['stand-rest', 'launch', ('dash', 3), 'stop', 'freeze', 'launch', ('dash', 2), 'stop', 'turn', 'launch', ('dash', 4), 'stop', 'stand-rest'],
        '3-chitter-and-lookout': ['sit-rest', 'chitter', 'sit-rest', 'stand_lookout', 'sit-rest'],
        '4-wash': ['sit-rest', 'groom', 'sit-rest'],
        '5-acorn': ['sit-rest', 'nut-fetch', 'nut-turn', ('nut-nibble', 2), 'nut-tuck', 'sit-rest'],
        '6-nap': ['sit-rest', 'settle', ('nap', 3), 'wake', 'sit-rest'],
        '7-little-things': ['sit-rest', 'yawn', 'sneeze', 'shake_off', 'listen', 'ear_flick', 'tail_swish', 'sit_and_look', 'wake_up', 'sit-rest'],
        '8-with-you': ['sit-rest', 'hello', 'tickle', 'sit-rest', 'pickup', ('held', 2), 'let-go', ('air', 1), 'land', 'dizzy', 'sit-rest']},
}
PARTS = dict(sniff=('',), stare_contest=('-in', ('-loop', 3), '-out'), play_bow=('',), mutual_groom=('-in', ('-loop', 2), '-out'), sit_together=('-in', ('-loop', 2), '-out'), bump=('',))


def pair(base, a, b):
    """The two in a scene, a from the left and b waiting on the right."""
    rows = lambda s: [f'{base}-{s}{p}' if isinstance(p, str) else (f'{base}-{s}{p[0]}', p[1]) for p in PARTS[base]]
    reach = lambda m, r: float((m.CLIPS[r[0] if isinstance(r[0], str) else r[0][0]].note).split('reach ')[1])
    ra, rb = rows('a'), rows('b')
    xa, xb = reach(a, ra), reach(b, rb)
    if base == 'bump':                                                      # they walk into it: for the same time each
        step = {O: ('walk', 1), Q: ('dash', 2)}
        far = lambda m: step[m][1] * m.CLIPS[step[m][0]].path(m.CLIPS[step[m][0]].T)[0]
        xa, xb, ra, rb = xa + far(a), xb + far(b), [step[a]] + ra, [step[b]] + rb
    return [S.Actor(a, ra, x=-xa), S.Actor(b, rb, x=xb, face=-1)]


FILMS = {}
for m, sets in MOVES.items():
    for n, rows in sets.items():
        FILMS[f'{m.SPECIES}-{n}'] = (lambda m=m, n=n, rows=rows: S.film(n, [S.Actor(m, rows)], f'out/{m.SPECIES}/film', NAMES))
for base in PARTS:
    for w, a, b in (('otter-first', O, Q), ('squirrel-first', Q, O)):
        FILMS[f'pair-{base}-{w}'] = lambda base=base, w=w, a=a, b=b: S.film(f'pair-{base}-{w}', pair(base, a, b), 'out/otter/film', NAMES, follow=False)

if __name__ == '__main__':
    for n in [f for f in FILMS if not sys.argv[1:] or any(f.startswith(a) for a in sys.argv[1:])]:
        print(FILMS[n](), flush=True)
