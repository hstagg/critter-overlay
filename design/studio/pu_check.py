"""Faults a judge caught once, looked for in every clip: `python pu_check.py MODULE ...` (a module at a time: each critter sets its own size).

- a front paw's middle inside the head (the panda's roll: it came out through its cheek);
- one of the unicorn's curls sunk into its back (its turn: three curls became two);
- a forepaw's middle inside a hind foot (the panda, sitting up and getting up: the paw came out through the pink sole);
- one eye open and one shut (its flight: a wink nobody meant);
- a landing that floats: more than two frames between the end of the fall and the floor.
Numbers only, nothing drawn.
"""
import importlib
import sys

import numpy as np

import kit as K


def inside(q, c, r, R):
    """How far a point is inside an egg, in units (under 0: outside)."""
    d = R.T @ (q - c)
    k = float(np.linalg.norm(d / r))
    return (1 - k) * float(np.linalg.norm(d)) / max(k, 1e-6)


def faults(s):
    H, S, R = s.record['head']
    for n in ('fl', 'fr'):
        deep = inside(s.groups[n].forms[-1].c, H, S, R)
        if deep > 3:
            yield f'{n} is {deep:.0f} inside the head'
    for a, b in (('fl', 'bl'), ('fr', 'br')):
        f = s.groups[b].forms[-1]
        if f.kind == 'egg' and (deep := inside(s.groups[a].forms[-1].c, f.c, f.r, f.R)) > 2:
            yield f'{a} is {deep:.0f} inside {b}'
    for n, g in s.groups.items():
        if n.startswith(('curl-l', 'curl-r')):
            deep = max((inside(g.forms[0].c, f.c, f.r, f.R) for f in s.groups['torso'].forms if f.kind == 'egg'), default=-9)
            if deep > -2:
                yield f'{n} is in its back'


def main(modules):
    bad = 0
    for name in modules:
        m = importlib.import_module(name)
        for clip, c in m.CLIPS.items():
            seen = {}
            if clip == 'land':
                low = [g.y1 - g.h / K.MASTER for g in (K.solve(m.model(c.pose(t))) for t in (0.067, c.T))]
                if low[0] > low[1] + 6:
                    seen['floats'] = [(0.067, f'still {low[0] - low[1]:.0f} above the floor two frames in')]
            for t in c.times():
                p = c.pose(t)
                wink = ['an eye is shut, the other open'] if (p['lid_l'] > 0.84) != (p['lid_r'] > 0.84) else []
                for f in [*faults(m.model(p)), *wink]:
                    seen.setdefault(f.split(' is')[0], []).append((round(t, 2), f))
            for k, v in seen.items():
                bad += 1
                print(f'{name} {clip}: {v[0][0]}-{v[-1][0]} s ({len(v)}): {v[len(v) // 2][1]}')
    print(' '.join(modules), 'clean' if not bad else f'{bad} to look at')


if __name__ == '__main__':
    main(sys.argv[1:])
