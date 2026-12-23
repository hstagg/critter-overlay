"""The kitten's clips (kit_out.py draws them)."""
import math

import kitten_model as M
from kit_out import Clip, keyed, mix
from kitten_model import LOOKS, SIT, STAND, model

SPECIES, USES = 'kitten', ('kitten_model', 'kitten_clips')
SIDE = dict(STAND, yaw=90.0, hyaw=32.0)
POSES = {'stand': SIDE, 'sit': SIT}
TAU = 2 * math.pi
STEP, WALK_T = 34.0, 0.8


def walk(t):
    u, p = t / WALK_T, dict(SIDE)
    for n, ph in (('bl', 0.0), ('fl', 0.25), ('br', 0.5), ('fr', 0.75)):
        q = (u + ph) % 1.0
        x, y, z = STAND[n]
        if q < 0.62:
            p[n], p[n + '_p'] = (x, 0.0, z + STEP * (0.5 - q / 0.62)), 0.0
        else:
            v = (q - 0.62) / 0.38
            e = v * v * (3 - 2 * v)
            p[n], p[n + '_p'] = (x, 11 * math.sin(math.pi * v), z + STEP * (e - 0.5)), 26 * math.sin(math.pi * v) * (1 if v > .5 else -1) * -1
    b = math.sin(2 * TAU * u)
    p['chest'], p['hip'] = (0, 62 + 1.6 * b, 30), (0, 62 - 1.6 * b, -30)
    p['head'] = (0, 134 + 1.8 * math.sin(2 * TAU * u - 0.8), 50)
    return p


CLIPS = {
    'walk': Clip(walk, WALK_T, loop=True, path=lambda t: (STEP / 0.62 * t / WALK_T, 0)),
    'sit-down': Clip(keyed([(0, SIDE), (0.6, SIT)]), 0.6, 'stand', 'sit'),
}
