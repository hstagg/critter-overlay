"""The puddle for splash_play: one flat picture under the duckling and the otter, its middle on the line between them, there from
0.1 to 2.6 of the scene's 2.8 seconds. It spreads, shivers at every splash, and soaks away.

    python design/studio/kit_out.py duckling_puddle puddle --quick --zoom 1,3
"""
import math

import numpy as np

import kit as K
from kit_out import Clip

SPECIES = 'puddle'
USES = ('duckling_puddle',)
HITS = (0.17, 0.37, 0.80, 1.24, 1.27, 1.44, 1.53, 1.64)               # the otter's pats and slaps, the duckling's jump and wings
WET, SHINE = '#9ED4EE', '#D3EEF9'


def model(p):
    s, w = K.Scene(), max(0.02, p['w'])
    s.group('water', k=6, plain=True)
    for x, r in ((0, 104), (-76, 70), (80, 74)):
        s.egg('water', (x * w, 0, 4), (r * w, 3.4, (20 if x else 27) * min(1, w * 1.1)), part='water')
    s.group('shine', k=2, ink=False)                                    # light on the water has no line round it
    for i, (x, z, r) in enumerate(((-62, 9, 24), (54, 12, 32))):
        q = r * w * (1 + 0.45 * p['wave'] * (-1) ** i)
        s.egg('shine', (x * w, 3.4, z * w), (q, 1.7, 7.0 * w), part='shine')
    s.record = dict(head=((0, 0, 0), (60, 4, 24), np.eye(3)), body=(0, 0, 0), feet={}, anchors={}, bones={})
    return s


def pose(t):
    g = lambda a, b: float(K.ease((t - a) / (b - a)))
    wave = sum(math.cos(31 * (t - h)) * math.exp(-6 * (t - h)) for h in HITS if t >= h)
    return dict(w=(0.1 + 0.55 * g(0.1, 0.35) + 0.35 * g(0.78, 0.95)) * (1 - 0.96 * g(2.25, 2.62)), wave=max(-1, min(1, wave)))


POSES = {}
LOOKS = dict(common=K.Look(WET, dict(shine=SHINE)))
CLIPS = dict(puddle=Clip(pose, 2.8, fps=30, note='under both, its middle on the line; not drawn before 0.1 or after 2.6'))
