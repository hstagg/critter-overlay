"""Where one clip hands over to the next, the two frames must be the same picture. This measures every hand-over of the
moves made in space: the spine, the head's turn, the legs and the face. Run it after changing any of them.

    python design/studio/dragon_joins.py
"""
import sys

import numpy as np

import dragon_moves as V
import dragon_track as T
import dragon_wall as W


def parts(p):
    h = p['head']
    return (np.asarray(p['p3'], float), h['yaw'], h['pitch'], [np.asarray(L[3]) if L[0] == 'local' else None for L in p['legs3']], h['mouth'])


def gap(a, b, move=(0, 0, 0)):
    """(spine units, head degrees, leg units, face) between two poses, b first moved by `move`."""
    A, B = parts(a), parts(b)
    turn = max(abs((A[1] - B[1] + 180) % 360 - 180), abs(A[2] - B[2]))
    legs = max([0.0] + [float(np.abs(x - y).max()) for x, y in zip(A[3], B[3]) if x is not None and y is not None])
    fc = max(abs(A[4].get(k, 0.0) - B[4].get(k, 0.0)) for k in ('jaw', 'blink', 'look', 'tongue', 'dizzy', 'wide'))
    return float(np.abs(A[0] - B[0] - np.asarray(move, float)).max()), turn, legs, fc


E = 1e-6
REST = dict(T.REST, legs3=[('local', 0, 0, T.REST_LEGS[q]) for q in T.LEGNAMES])
WALK = dict(W.WALK, legs3=[('local', 0, 0, W.WALK_LEGS[q]) for q in T.LEGNAMES])
ahead = (V.CLOUD_AHEAD, 0, 0)
JOINS = [
    ('rest -> stretch', V.stretch(0), REST), ('stretch -> rest', V.stretch(V.STRETCH_T), REST),
    ('rest -> tailchase', V.tailchase(0), REST), ('tailchase -> rest', V.tailchase(V.CHASE_T), REST),
    ('rest -> coil', V.coil(0), REST), ('coil -> nap', V.coil(V.COIL_T), V.nap(0)), ('nap loops', V.nap(V.NAP_T), V.nap(0)),
    ('nap -> wake', V.wake(0), V.nap(0)), ('wake -> rest', V.wake(V.WAKE_T), REST),
    ('thrown loops', V.thrown(V.THROWN_T), V.thrown(0)), ('held loops', V.held(V.HELD_T), V.held(0)),
    ('thrown -> dizzy', V.thrown(0), V.dizzy(0), ahead), ('dizzy -> rest', V.dizzy(V.DIZZY_T), REST),
    ('held -> drop', V.held(0), V.drop(0), ahead), ('drop -> rest', V.drop(V.DROP_T), REST)]
for sg, up in ((-1, 'climb'), (1, 'dive')):
    w = W.way(sg)
    JOINS += [(f'walk -> {up} in', W.way_in(0, sg), WALK), (f'{up} in -> spiral', W.way_in(W.IN_T, sg), W.spiral(0, sg)),
              (f'{up} spiral loops', W.spiral(W.TURN_T - E, sg), W.spiral(0, sg), (0, sg * W.RISE, 0)),
              (f'spiral -> {up} out', W.way_out(0, sg), W.spiral(0, sg))]

if __name__ == '__main__':
    bad = 0
    for name, a, b, *m in JOINS:
        s, h, l, f = gap(a, b, *m)
        ok = s < 1.5 and h < 2.0 and l < 1.5 and f < 2.0
        bad += not ok
        print(f'{"ok  " if ok else "GAP "} {name:22} spine {s:5.2f}  head {h:5.1f} deg  legs {l:5.2f}  face {f:4.2f}')
    sys.exit(1 if bad else 0)
