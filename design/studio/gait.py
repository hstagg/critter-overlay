"""Do its legs carry it?   python design/studio/gait.py kitten_clips walk walk-start ...      (--ticks: every tick in full)

A leg moves an animal only by pushing on the ground, and the eye knows it. The developer, 31 December, on a squirrel whose feet did not slide
at all: "our brains know that the legs are pushing off solid ground to propel the squirrel forward and its not quite what we are seeing".
transition.py looks at a change of pose; this looks at whatever travels, side on. Nothing is drawn, so it takes seconds. Four questions:
  slide   does a foot held flat on the ground stay where it is on it?                         SLIDE units over the whole hold (a pixel)
  push    what it gains in speed, does it gain with a foot on the ground behind its middle?    at least PUSH % of it: a foot ahead of it can only brake
  air     with no foot down nothing can push it or hold it back: does it keep its speed?       within AIR %
  thrown  the legs throw it up and it falls back: as the last foot leaves it is still rising, by at least THROWN of the speed it
          comes down at. One that tops out as its feet leave is lowered through the air, not thrown. (Flights of AIRBORNE ticks or more.)
Its middle is where its weight is: every form by its size, without the tail and whatever is loose. How fast that goes is the clip's path and what the
pose does to it, together: a body that leans back while its path runs on evenly is a body that slows down, whatever the path says.
A gait that hardly changes its speed (LEVEL %) has nothing to push for and is only asked about its feet: a walk.
A fault here means look at that moment, as with transition.py. It says nothing about whether a gait is pretty, or the right one for the animal.
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import transition

TAILS = transition.TAILS + getattr(transition, 'LOOSE', ())

SLIDE, PUSH, AIR, LEVEL, AIRBORNE, THROWN = 3.0, 70.0, 18.0, 10.0, 2, 0.35   # 18: the approved rabbit's hop changes by 17, its body gathering in the air
FINE = 4                                                                 # looks a tick: a bound is over in twelve ticks


def weigh(s):
    """(its middle, {foot: (its place, how low its lowest point is, does the model hold it flat on the floor)}) of a scene."""
    tot, at = 0.0, np.zeros(3)
    low = {}
    for name, g in s.groups.items():
        for f in g.forms:
            if f.kind == 'egg':
                c, v = np.asarray(f.c, float), 4.19 * float(np.prod(f.r))
                q = f.R[1] * f.r
                bottom = c - f.R @ (f.r * q) / np.linalg.norm(q)
            else:
                a = np.asarray(f.c, float)
                b = a + f.R[:, 1] * f.L
                r = (f.ra + f.rb) / 2
                c, v = (a + b) / 2, 3.14 * r * r * (f.L + 1.33 * r) * f.flat
                bottom = min(a - (0, f.ra, 0), b - (0, f.rb, 0), key=lambda p: p[1])
            if name not in low or bottom[1] < low[name][1]:
                low[name] = bottom
            if not name.startswith(TAILS):
                tot, at = tot + v, at + v * c
    return at / tot, {n: (float(p[0]), float(low.get(n, p)[1]), bool(flat)) for n, (p, flat) in s.record['feet'].items()}


def looks(mod, clip):
    """Every quarter tick of a clip: t, its middle on the ground it crosses, and each foot there; and whether it is down."""
    c = mod.CLIPS[clip]
    n = max(4, round(c.T * 30) * FINE)
    out = []
    for i in range(n if c.loop else n + 1):
        t = c.T * i / n
        go = c.path(t) if c.path else (0.0, 0.0)
        m, feet = weigh(mod.model(c.pose(t)))
        out.append(dict(t=t, x=m[0] + go[0], y=m[1] + go[1], feet={k: (p[0] + go[0], p[1] + go[1], p[2]) for k, p in feet.items()}))
    for k in out[0]['feet']:
        flat = [r['feet'][k][1] for r in out if r['feet'][k][2]]
        floor = float(np.median(flat)) if flat else -4.0
        for r in out:                                                    # flat, or over on its toes as it pushes off, or less than a pixel up
            r.setdefault('flat', {})[k] = r['feet'][k][2]
            r.setdefault('down', {})[k] = r['feet'][k][2] or r['feet'][k][1] < floor + SLIDE
    return out, c


def judge(mod, clip):
    rs, c = looks(mod, clip)
    n, dt = len(rs), rs[1]['t'] - rs[0]['t']
    way = (c.path(c.T)[0] if c.path else 0.0)
    if abs(way) < 12:
        return None, rs
    d = 1.0 if way > 0 else -1.0
    X, Y = np.array([r['x'] for r in rs]) * d, np.array([r['y'] for r in rs])
    down = np.array([[r['down'][k] for k in r['down']] for r in rs])
    flat = np.array([[r['flat'][k] for k in r['down']] for r in rs])
    feet = np.array([[r['feet'][k][0] * d for k in r['down']] for r in rs])
    if c.loop:                                                          # one round more at each end
        w = abs(way)
        X, Y = np.concatenate([X - w, X, X + w]), np.tile(Y, 3)
        down, flat, feet = np.tile(down, (3, 1)), np.tile(flat, (3, 1)), np.concatenate([feet - w, feet, feet + w])
    soft = lambda v: np.convolve(np.pad(v, FINE // 2, mode='edge'), np.ones(FINE + 1) / (FINE + 1), 'valid')
    vx, vy = soft(np.gradient(X, dt)), soft(np.gradient(Y, dt))
    a, b = (n, 2 * n) if c.loop else (0, n)
    bad, usual = [], abs(way) / c.T
    names = list(rs[0]['down'])
    at = lambda i: rs[i % n if c.loop else i]['t']
    slid = 0.0
    for j, k in enumerate(names):
        i = a
        while i < b:
            if not flat[i, j]:
                i += 1
                continue
            e = i
            while e + 1 < len(X) and flat[e + 1, j] and e - i < n:
                e += 1
            m = feet[i:e + 1, j]
            slid = max(slid, float(np.ptp(m)))
            if np.ptp(m) > SLIDE:
                bad.append(f'{k} slides {np.ptp(m):.0f} while it is down, {at(i):.2f} to {at(min(e, len(X) - 1)):.2f} s')
            i = e + 1
    swing = 100 * (vx[a:b].max() - vx[a:b].min()) / usual
    gain = np.maximum(np.diff(vx, append=vx[-1]), 0)
    behind = (down & (feet < X[:, None])).any(1)
    share = 100 * gain[a:b][behind[a:b]].sum() / max(gain[a:b].sum(), 1e-6)
    air = ~down.any(1)
    if gain[a:b].sum() > LEVEL / 100 * usual and share < PUSH:
        worst = max(range(a, b), key=lambda i: gain[i] * (not behind[i]))
        bad.append(f'only {share:.0f}% of the speed it gains is pushed for; the most that is not, at {at(worst):.2f} s' + (', in the air' if air[worst] else ', with its feet ahead of it'))
    flights, i = [], a
    while i < b:
        if air[i] and not (i and air[i - 1]):
            e = i
            while e + 1 < len(X) and air[e + 1]:
                e += 1
            if e - i + 1 >= AIRBORNE * FINE:
                flights.append((i, e))
                up, fall = vy[i], -vy[i:e + 1].min()
                most = 100 * np.ptp(vx[i:e + 1]) / max(usual, vx[i:e + 1].mean())
                where = f'{at(i):.2f} to {at(e):.2f} s'
                if most > AIR:
                    bad.append(f'its speed changes by {most:.0f}% in the air, {where}')
                if fall > 60 and up < THROWN * fall:
                    bad.append(f'it is not thrown: rising by {up:.0f} units a second as its feet leave, coming down at {fall:.0f}, {where}')
            i = e + 1
        else:
            i += 1
    return dict(slide=slid, swing=swing, share=share, air=100 * air[a:b].mean(), vx=vx[a:b] / usual * 100, vy=vy[a:b], down=down[a:b], behind=behind[a:b], names=names, bad=bad), rs


def gaits(mod):
    """Every way it has of travelling over and over, seen from the side, and what leads into and out of one."""
    far = {k: c for k, c in mod.CLIPS.items() if c.path and abs(c.path(c.T)[0]) >= max(12, 10 * abs(c.path(c.T)[1]))}      # side on
    over = {k for k, c in far.items() if c.loop}
    return [k for k in far if k in over or over & set(k.replace('_', '-').split('-'))]


def main():
    a = [v for v in sys.argv[1:] if not v.startswith('--')]
    mod = importlib.import_module(a[0])
    n = worst = 0
    for clip in a[1:] or gaits(mod):
        g, rs = judge(mod, clip)
        if g is None:
            print(f'{clip}: goes nowhere')
            continue
        n, worst = n + 1, worst + bool(g['bad'])
        pushed = f'{g["share"]:.0f}% of what it gains is pushed for' if g['swing'] > LEVEL else 'as good as level'
        print(f'{clip}: feet slide {g["slide"]:.1f} at most, speed changes by {g["swing"]:.0f}% ({pushed}), in the air {g["air"]:.0f}% of the time |', '; '.join(g['bad']) or 'right', flush=True)
        if '--ticks' in sys.argv:
            for i in range(0, len(g['vx']), FINE):
                print(f'   {rs[i]["t"]:.2f} s  speed {g["vx"][i]:4.0f}%  up {g["vy"][i]:+5.0f}  down: {" ".join(k if q else "." * len(k) for k, q in zip(g["names"], g["down"][i])):12s}{"  can push" if g["behind"][i] else ""}')
    print(f'{n} clips, {worst} with something to look at')


if __name__ == '__main__':
    main()
