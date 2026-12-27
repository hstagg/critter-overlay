"""Is each '-over' picture (what goes in front of clothes) the same drawing as the frame it lies on? Where it is solid it must match.

    python design/studio/overs.py turtle [turtle-sprout ...]
"""
import glob
import sys

import numpy as np
from PIL import Image

for sp in sys.argv[1:]:
    n, bad = 0, {}
    for f in sorted(glob.glob(f'out/{sp}/frames/*/*/x*/*-over.png')):
        a, b = (np.asarray(Image.open(p).convert('RGBA')).astype(int) for p in (f[:-9] + '.png', f))
        n += 1
        if a.shape != b.shape:
            bad[f] = -1
            continue
        on = (b[..., 3] > 250)
        # an edge of the front picture is softened on its own: only a patch that differs all through counts
        d = on & (np.abs(a - b)[..., :3].max(-1) > 40)
        d = d[1:-1, 1:-1] & d[:-2, 1:-1] & d[2:, 1:-1] & d[1:-1, :-2] & d[1:-1, 2:]
        if d.sum() > (3 if '/x1' in f.replace('\\', '/') else 12):
            bad[f] = int(d.sum())
    print(sp, n, 'looked at,', len(bad), 'do not match')
    for f, v in sorted(bad.items(), key=lambda q: -q[1])[:400]:
        print('  ', v, f.replace('\\', '/'))
