"""The faults the critics found that kit_out's check does not look for. Each one here failed before its fix.

    python design/studio/ottsq_check.py otter|squirrel "walk*3 sit-down ..." ["another film's script"]

  - a clip must hand over to the very pose the next one starts on (what the film or the game plays next);
  - and at the same speed, give or take 45 units a second, or the whole picture jolts;
  - a foot may not swivel on the floor: turning over 14 degrees in a picture, it must be 4 or more off the ground;
  - a tail's tip may not jump: in a fifteenth of a second it may not go 34 further than on both sides of it;
  - no paw may be inside the body: a leg goes round it, not through it;
  - no forearm sunk in the body, leaving its paw adrift on the belly;
  - no ear inside the tail;
  - no paw off the end of its leg;
  - and a head stays on its body.
"""
import importlib
import math
import sys

import numpy as np

import kit_out as KO

FEET = ('fl', 'fr', 'bl', 'br')


ALOFT = ('pickup', 'held', 'let-go', 'climb', 'wall-off')                   # these are played well above the floor


def hand_overs(mod, script):
    bad, last = [], None
    for w in script.split():
        c, back = mod.CLIPS[w.partition('*')[0].lstrip('<')], w[0] == '<'
        if last:
            a, b = last[1].pose(last[1].T), c.pose(0.0)
            if last[2] == back:                                             # turned about, the game mirrors it: `turn` ends on the mirror's own check
                far = max(float(np.max(np.abs(np.subtract(a[k], b[k])))) for k in a if k not in ('x', 'y', 'z', 'breath', 'drops'))
                if far > 0.6:
                    bad.append(f'{last[0]} > {w}: {far:.0f} out')
            if last[2] == back:
                go = lambda q, t, u: (q.path(u)[0] - q.path(t)[0]) / (u - t) if q.path else 0.0
                v, u = go(last[1], last[1].T - 0.03, last[1].T), go(c, 0.0, 0.03)
                if abs(v - u) > 45 and not (last[1].loop and c.loop):
                    bad.append(f'{last[0]} > {w}: from {v:.0f} to {u:.0f} units a second')
        last = (w, c, back)
    return bad


def ears_in_tail(s):
    bad = []
    for g in (g for n, g in s.groups.items() if n.startswith('ear')):
        for f in g.forms:
            if f.kind != 'limb':
                continue
            q = f.c + f.R[:, 1] * f.L
            for t in s.groups['tail'].forms:
                u = float(np.clip((q - t.c) @ t.R[:, 1] / t.L, 0, 1))
                if np.linalg.norm(q - t.c - t.R[:, 1] * t.L * u) < 0.85 * (t.ra + (t.rb - t.ra) * u):
                    bad.append(g.name)
                    break
    return sorted(set(bad))


def inside(mod, name):
    c, bad = mod.CLIPS[name], []
    ps = [c.pose(t) for t in c.times()]
    for i, (a, b) in enumerate(zip(ps, ps[1:])):
        for f in FEET:
            if min(a[f][1], b[f][1]) < 4 and max(a[f][1], b[f][1]) < 10:
                turn = abs((b['yaw'] + b[f + '_w'] * (1 if f[1] == 'l' else -1)) - (a['yaw'] + a[f + '_w'] * (1 if f[1] == 'l' else -1)))
                if turn > 14 and name not in ALOFT:
                    bad.append(f'{name} {i}>{i + 1}: {f} swivels {turn:.0f} at height {max(a[f][1], b[f][1]):.0f}')
    for i, p in enumerate(ps):
        s = mod.model(p)
        if math.dist(p['head'], p['chest']) > 1.22 * max(math.dist(mod.POSES[k]['head'], mod.POSES[k]['chest']) for k in ('stand', 'sit')):
            bad.append(f'{name} {i}: its head has left its body')
        bad += [f'{name} {i}: {e} is inside the tail' for e in ears_in_tail(s)]
        low = min(float(q[1]) for q in s.record['bones']['tail']) + max(p['off'], c.path(c.times()[i])[1] if c.path else 0.0)
        if low < 0 and name not in ALOFT:
            bad.append(f'{name} {i}: the middle of its tail is {-low:.0f} under the floor')
        if name not in ALOFT + ('air', 'wake', 'belly_roll-in', 'belly_roll-out') and p['belly'] < 6 and p['hip_p'] > 45 and p['hip'][1] + p['y'] < mod.POSES['sit']['hip'][1] - 4:
            bad.append(f"{name} {i}: its bottom is {mod.POSES['sit']['hip'][1] - p['hip'][1] - p['y']:.0f} lower than it sits")
        for f in FEET:
            leg, paw = s.groups[f].forms[-2:]
            off = float(np.linalg.norm((paw.R.T @ (leg.c + leg.R[:, 1] * leg.L - paw.c)) / paw.r)) - leg.rb / float(np.mean(paw.r))
            if off > 0.3:
                bad.append(f'{name} {i}: {f} has come off its leg ({off:.2f})')
            if f[0] == 'f' and p[f][1] > 22 and not name.startswith('belly_roll'):
                deep = min(float(np.linalg.norm((g.R.T @ (leg.c + leg.R[:, 1] * leg.L * u - g.c)) / g.r)) for u in (0.35, 0.6, 0.85) for g in s.groups['torso'].forms)
                if deep < 0.85 and p['hip_p'] > 50:
                    bad.append(f'{name} {i}: the arm of {f} is sunk in the body ({deep:.2f})')
            q = s.record['feet'][f][0]
            deep = min(float(np.linalg.norm((g.R.T @ (q - g.c)) / g.r)) for g in s.groups['torso'].forms)
            if deep < 0.86:
                bad.append(f'{name} {i}: {f} is inside the body ({deep:.2f})')
    tip = [np.array(KO.record(mod.model(p))['anchors']['tail'][:2]) + np.array([(c.path(t)[0] if c.path else 0.0), 0]) for p, t in zip(ps, c.times())]
    d = [float(np.linalg.norm(b - a)) * 2 / k for a, b, k in zip(tip, tip[1:], c.ticks)]      # by the 15th of a second
    for i, v in enumerate(d):
        side = max(d[max(0, i - 1)] if i else 0, d[i + 1] if i + 1 < len(d) else 0)
        if v > side + 34:
            bad.append(f'{name} {i}>{i + 1}: the tail\'s tip jumps {v:.0f} (beside it {side:.0f})')
    return bad


if __name__ == '__main__':
    mod = importlib.import_module(sys.argv[1] + '_clips')
    bad = sum((hand_overs(mod, s) for s in sys.argv[2:]), [])
    for n in dict.fromkeys(w.partition('*')[0].lstrip('<') for s in sys.argv[2:] for w in s.split()):
        bad += inside(mod, n)
    print('\n'.join(bad) or 'clean')
    sys.exit(bool(bad))
