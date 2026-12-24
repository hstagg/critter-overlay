"""kit_out's pose-only checks over two processes: python dry.py duckling|turtle [clips]"""
import sys, importlib, contextlib, io, os
from concurrent.futures import ProcessPoolExecutor
def one(a):
    import kit_out
    m = importlib.import_module(a[0]); c = m.CLIPS[a[1]]; rs = []
    for t in c.times():
        r = kit_out.record(m.model(c.pose(t))); r['path'] = list(c.path(t)) if c.path else [0, 0]; rs.append(r)
    return a[1], c.n, c.fps, kit_out.check(m, a[1], rs)
if __name__ == '__main__':
    mod = sys.argv[1] + '_clips'; m = importlib.import_module(mod)
    with ProcessPoolExecutor(2) as ex:
        R = list(ex.map(one, [(mod, c) for c in (sys.argv[2:] or m.CLIPS)]))
    for n, k, f, b in R:
        if b: print(f'{n:22s}{k:4d} @{f:g}  {len(b)}: ' + ' | '.join(b[:4]))
    print(sum(not b for *_, b in R), 'clean of', len(R), 'clips;', sum(k for _, k, *_ in R), 'frames')
