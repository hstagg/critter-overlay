"""Where one clip hands over to the next, the two frames must be the same picture. This measures every hand-over of the
moves made in space: the spine, the head's turn, the legs and the face. Run it after changing any of them.

    python design/studio/dragon_joins.py
"""
import sys

import numpy as np

import dragon_moves as V
import dragon_sky as K
import dragon_together as G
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
    ('rest -> pickup', V.pickup(0), REST), ('pickup -> held', V.pickup(V.PICKUP_T), V.held(0)), ('held -> fling', V.fling(0), V.held(0)),
    ('fling -> thrown', V.fling(V.FLING_T), V.thrown(0)), ('held -> drop', V.held(0), V.drop(0), ahead), ('drop -> rest', V.drop(V.DROP_T), REST)]
for sg, up in ((-1, 'climb'), (1, 'dive')):
    w = W.way(sg)
    JOINS += [(f'walk -> {up} in', W.way_in(0, sg), WALK), (f'{up} in -> spiral', W.way_in(W.IN_T, sg), W.spiral(0, sg)),
              (f'{up} spiral loops', W.spiral(W.TURN_T - E, sg), W.spiral(0, sg), (0, sg * W.RISE, 0)),
              (f'spiral -> {up} out', W.way_out(0, sg), W.spiral(0, sg))]

for n in ('floss', 'mouse', 'roll', 'surf', 'hoard'):
    fn, end = getattr(G, n), getattr(G, n.upper() + '_T')
    JOINS += [(f'rest -> {n}', fn(0), REST), (f'{n} -> rest', fn(end), REST)]
JOINS += [('rest -> aurora', K.aurora(0), REST), ('aurora -> rest', K.aurora(K.AURORA_T), REST),
          ('roll: hoop rolls off', G.roll(G.FORM - E), G.roll(G.FORM))]         # (the bump itself is a bump)
# two dragons: each from its own rest (the second's is the first's in a mirror), and the second half a ring behind
A0 = dict(REST, p3=T.REST_P - [K.APART, 0, 0])
B0 = dict(REST, p3=T.REST_P * K.M + [K.APART, 0, 0], head=dict(REST['head'], yaw=180.0), legs3=[('local', 0, 0, K.REST_LEGS_M[q]) for q in T.LEGNAMES])
for sd, r0, on in ((-1, A0, K.twin_ring(0)), (1, B0, K.twin_ring(K.RING_T / 2))):
    q = 'first' if sd < 0 else 'second'
    JOINS += [(f'{q}: rest -> up', K.twin_up(0, sd), r0), (f'{q}: up -> ring', K.twin_up(K.UP_T, sd), on), (f'{q}: ring -> nip', K.twin_bite(0, sd), on),
              (f'{q}: nip -> ring', K.twin_bite(K.RING_T, sd), on), (f'{q}: ring -> end', K.twin_end(0, sd), on), (f'{q}: end -> rest', K.twin_end(K.END_T, sd), r0)]
JOINS.append(('ring loops', K.twin_ring(K.RING_T), K.twin_ring(0)))

if __name__ == '__main__':
    bad = 0
    for name, a, b, *m in JOINS:
        s, h, l, f = gap(a, b, *m)
        ok = s < 1.5 and h < 2.0 and l < 1.5 and f < 2.0
        bad += not ok
        print(f'{"ok  " if ok else "GAP "} {name:22} spine {s:5.2f}  head {h:5.1f} deg  legs {l:5.2f}  face {f:4.2f}')
    # On the wall it is all on the screen: its snout and its back never cross the edge.
    for sg, name in ((-1, 'climbing'), (1, 'coming down')):
        far = max(max(T.mouth_at(p['p3'], p['head']['yaw'], p['head']['pitch'], 84, 0)[0], np.asarray(p['p3'])[:, 0].max() + 20) - W.X
                  for fn, T_ in ((W.way_in, W.IN_T), (W.spiral, W.TURN_T), (W.way_out, W.OUT_T)) for p in (fn(t, sg) for t in np.arange(0, T_, 0.05)))
        ok = far <= 2
        bad += not ok
        print(f'{"ok  " if ok else "OFF "} {name}: {-far:.0f} units inside the edge of the screen')
    sys.exit(1 if bad else 0)
