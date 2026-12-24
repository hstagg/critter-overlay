"""Do two clips that follow each other meet, drawing for drawing? python design/studio/joins.py duckling|turtle"""
import importlib
import sys

import duckling_pack as P

sp = sys.argv[1]
m = importlib.import_module(sp + '_clips')
import duckling_moves as D, turtle_moves as T
V = dict(duckling=D, turtle=T)[sp]
print('handed over:', ', '.join(f'{n} ({c.prev.name if c.prev else ""}>{c.next.name if c.next else ""})' for n, c in V.CLIPS.items() if c.prev or c.next))
pairs = {(a, b) for rows in P.FILM[sp].values() for a, b in zip([r if isinstance(r, str) else r[0] for r in rows], [r if isinstance(r, str) else r[0] for r in rows][1:])}
pairs |= {(f'{s}-in-{h}', l) for s in ('stare_contest', 'mutual_groom', 'sit_together') for h in 'ab' for l in (f'{s}-loop-{h}', f'{s}-loop') if l in m.CLIPS}
pairs |= {(l, f'{s}-out-{h}') for s in ('stare_contest', 'mutual_groom', 'sit_together') for h in 'ab' for l in (f'{s}-loop-{h}', f'{s}-loop') if l in m.CLIPS}
for n, c in m.CLIPS.items():
    if c.loop:
        pairs.add((n, n))
for a, b in sorted(pairs - P.JUMPS):
    if 'walk_' in a and a not in ('walk_to_stand',) and a != b or (a, b)[0] == 'turn':
        continue
    p, q = m.CLIPS[a].pose(m.CLIPS[a].T), m.CLIPS[b].pose(0.0)
    d = {k: round(p[k] - q[k], 1) for k in p if isinstance(p[k], (int, float)) and k in q and k not in ('x', 'z') and abs(p[k] - q[k]) > 1.0}
    if d:
        print(a, '>', b, d)
