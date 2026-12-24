"""Poses of one critter side by side, for a look: python look_pose.py turtle OUT.png pose[:key=value,...] ..."""
import os, sys, importlib, time
os.environ.setdefault('KIT_MASTER', '1.35')
import kit as K
from PIL import Image
sp, out, kind = sys.argv[1], sys.argv[2], 'common'
M, V = importlib.import_module(sp + '_model'), importlib.import_module(sp + '_moves')
ims = []
for a in sys.argv[3:]:
    if a.startswith('kind='):
        kind = a[5:]; continue
    n, _, kv = a.partition(':')
    if '@' in n:
        n, t = n.split('@'); p = V.CLIPS[n].pose(float(t))
    else:
        p = dict(getattr(V, n))
    for q in filter(None, kv.split(',')):
        k, v = q.split('='); p[k] = float(v)
    t0 = time.time()
    g = K.solve((M.model(p, kind) if sp == 'turtle' else M.model(p))); im = K.colour(g, M.LOOKS[kind], 3)
    ims.append(im); print(a, im.size, '%.1fs' % (time.time() - t0))
w = sum(i.width for i in ims); h = max(i.height for i in ims)
S = Image.new('RGB', (w, h), '#7f8794'); x = 0
for i in ims: S.paste(i, (x, h - i.height), i); x += i.width
S.save(out); print(S.size)
