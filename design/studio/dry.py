"""kit_out's pose-only checks over two processes: python dry.py duckling|turtle|turtle_sprout|turtle_hatchling [clips]"""
import sys, importlib, contextlib, io, os
from concurrent.futures import ProcessPoolExecutor
def one(a):
    import kit_out
    m = importlib.import_module(a[0]); c = m.CLIPS[a[1]]; rs = []
    for t in c.times():
        r = kit_out.record(m.model(c.pose(t))); r['path'] = list(c.path(t)) if c.path else [0, 0]; rs.append(r)
    bad = kit_out.check(m, a[1], rs)
    lo, hi = m.V.AIR.get(a[1], (0, -1))                              # carried while its feet are still on the floor, or not yet down
    legs = [k + 'u' for k in 'lr'] if m.SPECIES == 'duckling' else [k + 'y' for k in ('fl', 'fr', 'bl', 'br')]
    for i, t in enumerate(c.times()):
        up = [k for k in legs if c.pose(t)[k] > 6]
        if hi > lo and (t < lo - 0.001 or t > hi + 0.001) and len(up) == len(legs):
            bad.append(f'{i}: {up} off the floor at {t:.2f}, when nothing carries it ({lo:.2f} to {hi:.2f})')
    if m.SPECIES == 'duckling':                                      # its tuft swings, it does not snap
        P = [c.pose(t) for t in c.times()]
        bad += [f'{i}>{i + 1}: the tuft snaps {d:.0f} degrees' for i, (p, q) in enumerate(zip(P, P[1:])) if (d := max(abs(q[k] - p[k]) for k in ('ts', 'tf'))) > 18.5]
    return a[1], c.n, c.fps, bad
if __name__ == '__main__':
    mod = sys.argv[1] + ('' if '_' in sys.argv[1] else '_clips'); m = importlib.import_module(mod)
    with ProcessPoolExecutor(2) as ex:
        R = list(ex.map(one, [(mod, c) for c in (sys.argv[2:] or m.CLIPS)]))
    for n, k, f, b in R:
        if b: print(f'{n:22s}{k:4d} @{f:g}  {len(b)}: ' + ' | '.join(b[:4]))
    print(sum(not b for *_, b in R), 'clean of', len(R), 'clips;', sum(k for _, k, *_ in R), 'frames')
