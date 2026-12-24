"""The golden kitten: the kitten in polished gold. Three variants, commonest first (approved in golden_rig.py): glitter;
lynx, with ear tufts and a ruff on its cheeks; royal, with the cheek ruff, a heart gem on its brow and stars in its eyes.

What is new in three dimensions is that the gold behaves like metal: the sheen is where the surface faces a fixed place in
the room, so it slides over the coat as the kitten turns, and each speck of glitter has a facing of its own and flares when
it comes round to the light. Both are worked out from the pose, so a frame is the same whenever it is drawn.
"""
import math

import numpy as np

import kit as K
from kitten_model import SKULL, tabby

GOLD, DEEP, GEM = '#FAD260', '#D69628', '#F07FA8'
BODY = {'skull': ((0, 0, 0), tuple(SKULL), 70), 'hip': ((0, 0, -34), (42, 39, 42), 26), 'belly': ((0, 0, 0), (41, 35, 34), 10), 'chest': ((0, 0, 34), (38, 37, 36), 14)}


def _specks():
    """{part: (places on the resting animal, which way each is turned)}: scattered evenly, the same every time."""
    rnd, out = np.random.default_rng(7), {}
    for part, (c, r, n) in BODY.items():
        i = np.arange(n) + 0.5
        y, a = 1 - 2 * i / n, i * math.pi * (3 - math.sqrt(5)) + rnd.uniform(-0.5, 0.5, n)
        d = np.stack([np.cos(a) * np.sqrt(1 - y * y), y, np.sin(a) * np.sqrt(1 - y * y)], 1)
        out[part] = (d * np.array(r) + np.array(c), rnd.normal(0, 0.28, (n, 3)))
    return out


SPECKS = _specks()
SUN = K.unit(K.v3(-0.42, 0.62, 0.66))


def polish(col, q, part, n):
    """Two soft bands of sheen, then the glitter."""
    s = 0.80 * n[:, 0] - 0.45 * n[:, 1]                                 # slanting, as on the approved drawing
    ends = np.clip((n[:, 2] - 0.15) * 4, 0, 1) * np.clip((n[:, 1] + 0.35) * 2.2, 0, 1)
    band = (np.clip((0.125 - np.abs(s + 0.52)) / 0.03, 0, 1) * 0.42 + np.clip((0.030 - np.abs(s + 0.32)) / 0.015, 0, 1) * 0.32) * ends
    fur = np.isin(part, ('skull', 'hip', 'belly', 'chest', 'tail', 'ear', 'thigh', 'cheeks'))
    pale = col.min(-1) > 200                                            # not on the muzzle and paws
    col = col + (np.array([255, 252, 232], np.float32) - col) * (band * fur * ~pale)[:, None]
    for name, (at, tilt) in SPECKS.items():
        j = np.nonzero((part == name) & ~pale)[0]
        for p, t in zip(at, tilt):
            d = ((q[j] - p) ** 2).sum(1)
            k = j[d < 36]
            if len(k):
                m = n[k].mean(0) + t
                flare = max(0.0, float(m @ SUN) / max(1e-6, float(np.linalg.norm(m))))
                r = 1.8 + 2.0 * max(0.0, flare - 0.80) / 0.20
                e = q[k] - p
                star = np.sqrt(np.abs(e[:, 0])) + np.sqrt(np.abs(e[:, 1]) + np.abs(e[:, 2]) * 0.5) if r > 2.2 else np.sqrt((e ** 2).sum(1)) / 1.0
                hit = star < (math.sqrt(r * 1.9) if r > 2.2 else r)
                col[k[hit]] = (255, 251, 232)
    return col


def look(**k):
    lk = tabby(GOLD, DEEP, finish=polish, **k)
    lk.parts.update({'gem': GEM, 'tuft': GOLD})
    lk.marks.append(('#FFD9E8', ('gem',), lambda q: (q[:, 0] + 3.4) ** 2 + (q[:, 1] - 4) ** 2 < 4.5))
    return lk
