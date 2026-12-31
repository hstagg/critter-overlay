"""The golden kitten: the kitten in polished gold. Three variants, commonest first (approved in golden_rig.py): glitter;
lynx, with ear tufts and a ruff on its cheeks; royal, with the cheek ruff, a heart gem on its brow and stars in its eyes.

What is new in three dimensions is that the gold behaves like metal: the sheen is where the surface faces a fixed place in
the room, so it slides over the coat as the kitten turns, and each speck of glitter has a facing of its own and flares when
it comes round to the light. Both are worked out from the pose, so a frame is the same whenever it is drawn.
"""
import math

import numpy as np

import kit as K
from kitten_model import SKULL, bars, tabby

GOLD, DEEP, GEM = '#FAD260', '#D69628', '#F07FA8'
BODY = {'skull': ((0, 0, 0), tuple(SKULL), 70), 'hip': ((0, 0, -34), (42, 39, 42), 26), 'belly': ((0, 0, 0), (41, 35, 34), 10), 'chest': ((0, 0, 34), (38, 37, 36), 14)}


def _specks():
    """{part: (places on the resting animal, which way each is turned)}: scattered evenly, the same every time."""
    rnd, out = np.random.default_rng(7), {}
    for part, (c, r, n) in BODY.items():
        n //= 2                                                             # half on each side, the same: a turn ends as its own mirror image
        i = np.arange(n) + 0.5
        y, a = 1 - 2 * i / n, i * math.pi * (3 - math.sqrt(5)) + rnd.uniform(-0.5, 0.5, n)
        d = np.stack([np.abs(np.cos(a)) * np.sqrt(1 - y * y), y, np.sin(a) * np.sqrt(1 - y * y)], 1)
        at, tilt = d * np.array(r) + np.array(c), rnd.normal(0, 0.28, (n, 3))
        out[part] = (np.concatenate([at, at * (-1, 1, 1)]), np.concatenate([tilt, tilt]))
    return out


SPECKS = _specks()
SUN = K.unit(K.v3(-0.42, 0.62, 0.66))


def polish(col, q, part, n):
    """Two soft bands of sheen, then the glitter."""
    s = 0.80 * n[:, 0] - 0.45 * n[:, 1]                                 # slanting, as on the approved drawing
    ends = np.clip((n[:, 2] - 0.15) * 4, 0, 1) * np.clip((n[:, 1] + 0.35) * 2.2, 0, 1)
    band = (np.clip((0.125 - np.abs(s + 0.52)) / 0.03, 0, 1) * 0.42 + np.clip((0.030 - np.abs(s + 0.32)) / 0.015, 0, 1) * 0.32) * ends
    band *= np.where(np.isin(part, ('hip', 'belly', 'chest', 'thigh')), 0.5, 1.0)        # the body turns in many small ways: fainter there, or it pools
    fur = np.isin(part, ('skull', 'hip', 'belly', 'chest', 'tail', 'ear', 'thigh', 'cheeks'))
    pale = col.min(-1) > 200                                            # not on the muzzle and paws
    col = col + (np.array([255, 252, 232], np.float32) - col) * (band * fur * ~pale)[:, None]
    for name, (at, tilt) in SPECKS.items():
        j = np.nonzero((part == name) & ~pale)[0]
        for i, (p, t) in enumerate(zip(at, tilt)):
            d = ((q[j] - p) ** 2).sum(1)
            k = j[d < 240]
            if len(k):
                m = n[k].mean(0) + t * (0.55 if i % 3 else 1.0)
                flare = max(0.0, float(m @ SUN) / max(1e-6, float(np.linalg.norm(m))))
                r = 2.1 + (2.0 if i % 3 else 5.0) * max(0.0, flare - 0.82) / 0.18          # one in three opens wide, and only as it faces the light
                e = q[k] - p
                star = np.sqrt(np.abs(e[:, 0])) + np.sqrt(np.abs(e[:, 1]) + np.abs(e[:, 2]) * 0.5) if r > 2.2 else np.sqrt((e ** 2).sum(1)) / 1.0
                hit = star < (math.sqrt(r * 1.9) if r > 2.2 else r)
                col[k[hit]] = (255, 251, 232)
    return col


def look(gem=False, **k):
    lk = tabby(GOLD, DEEP, finish=polish, **k)
    if gem:                                                             # the middle stripe on the brow makes way for the gem
        lk.marks = [(c, p, (lambda q: bars(q) & ~((np.abs(q[:, 0]) < 5) & (q[:, 1] > 36) & (q[:, 2] > 0))) if t is bars else t) for c, p, t in lk.marks]
    lk.parts.update({'gem': GEM, 'tuft': GOLD})
    lk.marks.append(('#FFFFFF', ('gem',), lambda q: (q[:, 0] + 5.2) ** 2 + (q[:, 1] - 4.6) ** 2 < 5.5))
    return lk
