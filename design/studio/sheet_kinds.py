"""The versions that have a shape of their own, on one sheet: python design/studio/sheet_kinds.py OUT.png"""
import importlib
import sys

import turnaround as T

rows = []
for m in sys.argv[2:] or ('kitten_longhair', 'golden_glitter', 'golden_lynx', 'golden_royal'):
    mod = importlib.import_module(m)
    poses = [mod.POSES[n] for n in ('sit', 'stand', 'nap')] + [dict(mod.POSES['stand'], yaw=135.0, hyaw=170.0)]
    d = T.draw(mod, poses, ['common'], 3)
    rows.append(T.row([d[i, 'common'] for i in range(len(poses))], 3, 290, 262, 26))
T.stack(rows).save(sys.argv[1])
