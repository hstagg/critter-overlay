"""Does a critter push itself along?   python design/studio/gait.py squirrel_clips walk [walk-start ...]

A walk can pass every check on sliding feet and still look like legs paddling under a body on rails. Picture by picture, from the poses alone:
  speed   how fast the body itself (its solid middle: hips and chest) goes over the ground, in % of its mean
  height  of that middle
  feet    which touch the ground. A foot up on its toes still touches, and is watched too
  hind    where the hind foot that is down stands, from the hip above it: + ahead, - behind. It has to end well behind to have pushed
Then what it comes to: how far a standing foot drifts at worst, the share of the round in the air, the speed as the hind feet take the weight, as they
leave, and in the air. Written after the developer said of a squirrel that nothing slid in: "our brains know that the legs are pushing off solid
ground to propel the squirrel forward and it's not quite what we are seeing".
"""
import importlib
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

TOUCH = 1.2                                                                # units off the ground that still count as on it


def stands(scene, name, ahead):
    """(how high the lowest point of this foot is, how far along it is from the scene's middle, the foot itself, that point in the foot's own frame)"""
    f = [q for q in scene.groups[name].forms if hasattr(q, 'c')][-1]       # the paw is an egg, and comes after the leg
    R, w, c = np.asarray(f.R, float), np.asarray(f.r, float), np.asarray(f.c, float)
    q = w * (R.T @ np.array([0.0, -1.0, 0.0]))
    own = w * q / max(1e-9, np.linalg.norm(q))
    p = c + R @ own
    return p[1], float(p @ ahead), (R, c), own


def slip(a, b, way, ahead):
    """How far a standing foot slides between two pictures. A foot may roll up on to its toes: it is the skin on the ground that must not move."""
    (za, (Ra, ca), qa), (zb, (Rb, cb), qb) = a, b
    d = lambda q: float((cb + Rb @ q - ca - Ra @ q) @ ahead) + way
    return abs(d(qa) + d(qb)) / 2


def look(mod, name):
    c = mod.CLIPS[name]
    n = int(round(c.T * 30)) + (0 if c.loop else 1)
    rows = []
    for k in range(n):
        t = min(k / 30, c.T)
        p = c.pose(t)
        a = math.radians(p['yaw'])
        ahead = np.array([math.sin(a), 0.0, math.cos(a)])
        go = c.path(t)[0] / max(1e-6, math.sin(a)) if c.path and abs(math.sin(a)) > 0.5 else 0.0
        up = p['y'] + (c.path(t)[1] if c.path else 0.0)
        s = mod.model(p)
        feet = {f: stands(s, f, ahead) for f in ('fl', 'fr', 'bl', 'br')}
        rows.append(dict(t=t, x=go + (p['hip'][2] + p['chest'][2]) / 2, y=up + (p['hip'][1] + p['chest'][1]) / 2, hip=go + p['hip'][2],
                         ahead=ahead, go=go, feet={f: (z, form, own) for f, (y, z, form, own) in feet.items() if y + (c.path(t)[1] if c.path else 0.0) < TOUCH}))
    way = c.path(c.T)[0] if c.loop and c.path else None
    return rows, way


def main():
    mod = importlib.import_module(sys.argv[1])
    for name in sys.argv[2:]:
        rows, way = look(mod, name)
        n = len(rows)
        nxt = lambda i: (rows[(i + 1) % n], way if i + 1 == n else 0.0)
        v = [nxt(i)[0]['x'] + nxt(i)[1] - rows[i]['x'] for i in range(n if way else n - 1)]
        mean, drift, behind = np.mean(v), [], []
        print(f'== {name}: {n} pictures, {mean * 30:.0f} units a second')
        for i, r in enumerate(rows):
            for f, z in r['feet'].items():
                if i < len(v) and f in nxt(i)[0]['feet']:
                    b, wrap = nxt(i)
                    drift.append((slip(z, b['feet'][f], b['go'] + wrap - r['go'], r['ahead']), i, f))
            hind = [r['go'] + z[0] - r['hip'] for f, z in r['feet'].items() if f[0] == 'b']
            behind += hind
            print(f'{i:3d}  speed {100 * v[i] / mean if i < len(v) else 0:4.0f}%  height {r["y"]:4.0f}  hind {" ".join(f"{h:+4.0f}" for h in hind):10s} {" ".join(sorted(r["feet"])) or "in the air"}')
        air = [v[i] for i in range(len(v)) if not rows[i]['feet'] and not nxt(i)[0]['feet']]
        on = [v[i] for i in range(len(v)) if any(f[0] == 'b' for f in rows[i]['feet'])]
        worst = max(drift, default=(0, 0, '-'))
        print(f'   drift {worst[0]:.1f} ({worst[2]} at {worst[1]})   in the air {100 * sum(not r["feet"] for r in rows) / n:.0f}%   hind feet from {max(behind, default=0):+.0f} to {min(behind, default=0):+.0f}'
              + (f'   slowest on them {100 * min(on) / mean:.0f}%, fastest {100 * max(on) / mean:.0f}%' if on else '') + (f', in the air {100 * np.mean(air) / mean:.0f}%' if air else ''))


if __name__ == '__main__':
    main()
