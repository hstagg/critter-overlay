"""The faults the critics found that kit_out's check does not look for. Each one here failed before its fix.

    python design/studio/ottsq_check.py otter|squirrel "walk*3 sit-down ..." ["another film's script"]

  - a clip must hand over to the very pose the next one starts on (what the film or the game plays next);
  - a foot may not swivel on the floor: turning over 14 degrees in a picture, it must be 4 or more off the ground;
  - a tail's tip may not jump: in a fifteenth of a second it may not go over 95, or 34 more than on both sides of it (the chitter cracks it at 91);
  - no paw may be inside the body: a leg goes round it, not through it.
"""
import importlib
import math
import sys

import numpy as np

import kit_out as KO

FEET = ('fl', 'fr', 'bl', 'br')


def hand_overs(mod, script):
    bad, last = [], None
    for w in script.split():
        c, back = mod.CLIPS[w.partition('*')[0].lstrip('<')], w[0] == '<'
        if last:
            a, b = last[1].pose(last[1].T), c.pose(0.0)
            if last[2] == back:                                             # turned about, the game mirrors it: `turn` ends on the mirror's own check
                far = max(float(np.max(np.abs(np.subtract(a[k], b[k])))) for k in a if k not in ('x', 'y', 'z', 'breath'))
                if far > 0.6:
                    bad.append(f'{last[0]} > {w}: {far:.0f} out')
        last = (w, c, back)
    return bad


def inside(mod, name):
    c, bad = mod.CLIPS[name], []
    ps = [c.pose(t) for t in c.times()]
    for i, (a, b) in enumerate(zip(ps, ps[1:])):
        for f in FEET:
            if min(a[f][1], b[f][1]) < 4 and max(a[f][1], b[f][1]) < 10:
                turn = abs((b['yaw'] + b[f + '_w'] * (1 if f[1] == 'l' else -1)) - (a['yaw'] + a[f + '_w'] * (1 if f[1] == 'l' else -1)))
                if turn > 14:
                    bad.append(f'{name} {i}>{i + 1}: {f} swivels {turn:.0f} at height {max(a[f][1], b[f][1]):.0f}')
    for i, p in enumerate(ps):
        s = mod.model(p)
        for f in FEET:
            q = s.record['feet'][f][0]
            deep = min(float(np.linalg.norm((g.R.T @ (q - g.c)) / g.r)) for g in s.groups['torso'].forms)
            if deep < 0.86:
                bad.append(f'{name} {i}: {f} is inside the body ({deep:.2f})')
    tip = [np.array(KO.record(mod.model(p))['anchors']['tail'][:2]) + np.array([(c.path(t)[0] if c.path else 0.0), 0]) for p, t in zip(ps, c.times())]
    d = [float(np.linalg.norm(b - a)) * 2 / k for a, b, k in zip(tip, tip[1:], c.ticks)]      # by the 15th of a second
    for i, v in enumerate(d):
        side = max(d[max(0, i - 1)] if i else 0, d[i + 1] if i + 1 < len(d) else 0)
        if v > 95 or v > side + 34:
            bad.append(f'{name} {i}>{i + 1}: the tail\'s tip jumps {v:.0f} (beside it {side:.0f})')
    return bad


if __name__ == '__main__':
    mod = importlib.import_module(sys.argv[1] + '_clips')
    bad = sum((hand_overs(mod, s) for s in sys.argv[2:]), [])
    for n in dict.fromkeys(w.partition('*')[0].lstrip('<') for s in sys.argv[2:] for w in s.split()):
        bad += inside(mod, n)
    print('\n'.join(bad) or 'clean')
    sys.exit(bool(bad))
