"""The clothes proof for the rabbit and the hedgehog: a hat, something on the face, something at the neck, on whole clips
(kit_wear.py says how; the kitten's glasses are borrowed).

    python design/studio/rabhog_wear.py rabbit|hedgehog OUT.png clip:every ...      (the clips' frames must be drawn)
"""
import importlib
import math
import sys

import numpy as np
from PIL import Image

import hedgehog_model
import kit as K
import kit_out as O
import rabbit_model
from kit import rot, v3
from kit_wear import Wardrobe
from kitten_wear import KNIT, SCARF, dressed, glasses

GREEN, CREAM, NAVY, GOLD = '#5DA27B', '#FBF3E2', '#4A5B8C', '#F2C14E'


def rabbit_head(s, R):
    """The skull and the ears, only to be in the way."""
    s.group('head', k=10)
    s.egg('head', v3(0, 0, 0), rabbit_model.SKULL, R)
    for sd in (1, -1):
        rabbit_model._ear(s, rabbit_model.SIT, v3(0, 0, 0), R, sd, False)


def hedgehog_head(s, R):
    s.group('head', k=6)
    s.egg('head', R @ v3(0, 4, -8), (47, 41, 34), R)
    s.egg('head', R @ v3(0, 0, 4), (40, 28, 25), R)
    for sd in (1, -1):
        s.group('ear%d' % sd, k=1)
        s.egg('ear%d' % sd, R @ v3(sd * 44, 21, -5), (9, 9, 4), R @ rot(sd * 26, 0))


def beanie(R):
    """A small bobble hat, set forward between the rabbit's ears."""
    s = K.Scene()
    rabbit_head(s, R)
    s.group('hat', k=3)
    s.egg('hat', R @ v3(0, 48, 13), v3(22, 25, 20), R, part='hat', rest=((0, 0, 0), (22, 25, 20)))
    s.group('bob', k=2)
    s.egg('bob', R @ v3(0, 75, 13), v3(8.5, 8.5, 8.5), R, part='bob', rest=((0, 0, 0), (8, 8, 8)))
    s.group('brim', k=3)
    ring = [R @ v3(23 * math.cos(a), 47 - 0.12 * 23 * math.sin(a), 21 * math.sin(a) + 14) for a in np.linspace(0, 2 * math.pi, 17)]
    for i, (a, b) in enumerate(zip(ring, ring[1:])):
        s.limb('brim', a, b, 5.6, 5.6, part='brim', rest=((i * 9.0, 0, 0), 9))
    return s, ['hat', 'bob', 'brim']


def acorn(R):
    """An acorn cap, its stalk leaning, sat on the hedgehog's quills."""
    s = K.Scene()
    hedgehog_head(s, R)
    s.group('hat', k=3)
    s.egg('hat', R @ v3(0, 45, -4), v3(34, 17, 28), R, part='hat', rest=((0, 0, 0), (34, 17, 28)))
    s.group('stalk', k=2)
    s.limb('stalk', R @ v3(0, 58, -4), R @ v3(5, 71, -4), 4.6, 3.4, part='stalk')
    s.group('brim', k=3)
    ring = [R @ v3(34 * math.cos(a), 41, 28 * math.sin(a) - 4) for a in np.linspace(0, 2 * math.pi, 19)]
    for i, (a, b) in enumerate(zip(ring, ring[1:])):
        s.limb('brim', a, b, 4.6, 4.6, part='brim')
    return s, ['hat', 'stalk', 'brim']


def scarf(R):
    s = K.Scene()
    s.group('chest', k=6)
    s.egg('chest', R @ v3(0, -24, 0), v3(27, 26, 25), R)
    s.group('scarf', k=4)
    ring = [R @ v3(27 * math.cos(a), -5 - 3 * math.sin(a), 25 * math.sin(a) + 2) for a in np.linspace(0, 2 * math.pi, 15)]
    for i, (a, b) in enumerate(zip(ring, ring[1:])):
        s.limb('scarf', a, b, 9.0, 9.0, part='scarf', rest=((i * 15.0, 0, 0), 15))
    s.group('end', k=3)
    s.limb('end', R @ v3(-12, -10, 29), R @ v3(-16, -30, 27), 6.8, 8.2, flat=0.55, near=R @ v3(0, 0, 1), part='end', rest=((0, 0, 0), 32))
    return s, ['scarf', 'end']


def bow(R):
    """A bow tie, under the chin."""
    s = K.Scene()
    s.group('coat', k=6)
    s.egg('coat', R @ v3(0, -8, -26), v3(40, 34, 30), R)
    for sd in (1, -1):
        g = 'wing%d' % sd
        s.group(g, k=2)
        s.limb(g, R @ v3(sd * 4, -3, 8), R @ v3(sd * 15, -3, 6), 3.4, 8.2, flat=0.5, near=R @ v3(0, 0, 1), part='bow')
    s.group('knot', k=2)
    s.egg('knot', R @ v3(0, -3, 10), v3(4.6, 5.0, 4.0), R, part='knot')
    return s, ['wing1', 'wing-1', 'knot']


ITEMS = dict(
    rabbit=dict(hat=dict(kind='head', scene=beanie, look=K.Look(GREEN, dict(brim=CREAM, bob=CREAM), [('#4B8A66', ('hat',), KNIT)]), anchor=(0, 48.5, 0)),
                scarf=dict(kind='neck', scene=scarf, look=SCARF, anchor=(0, 0, 0), tall=0.80), glasses=dict(kind='face', draw=glasses)),
    hedgehog=dict(hat=dict(kind='head', scene=acorn, look=K.Look('#A9713F', dict(stalk='#7C4F2C', brim='#C08A54'), [('#8E5C32', ('hat',), lambda q: (np.abs((q[:, 0] + q[:, 2]) % 11 - 5.5) < 1.1) | (np.abs((q[:, 0] - q[:, 2]) % 11 - 5.5) < 1.1))]), anchor=(0, 28, 0)),
                  scarf=dict(kind='neck', scene=bow, look=K.Look('#E4606A', dict(knot='#C94852')), anchor=(0, 0, 0), tall=0.62), glasses=dict(kind='face', draw=glasses)),
)


def worn(r):
    """What shows on this frame: shut in a ball it has no neck, and the glasses wait until both eyes look out of it."""
    eyes = r.get('eyes') or {}
    out = eyes if 'neck' in r or r['head'][3] > 45 else min(eyes.values(), key=lambda e: e[0])[2] > 47 if eyes else False
    return (('scarf',) if 'neck' in r else ()) + (('glasses',) if out else ()) + ('hat',)


def main():
    sp, out = sys.argv[1:3]
    mod, wd, rows = importlib.import_module(sp + '_clips'), Wardrobe(ITEMS[sp]), []
    for a in sys.argv[3:]:
        clip, every = (a.split(':') + ['1'])[:2]
        rs = O.recs(mod, clip)
        b = O.view(rs, 3)
        box = (b[0] - 6, b[1], b[2] + 6, b[3] + 24)
        with O.gate(quiet=True):
            ims = [dressed(wd, clip, k, rs, box, mod=mod, wear=worn(rs[k])) for k in range(0, len(rs), int(every))]
        cols = max(1, 1900 // ims[0].width)
        for i in range(0, len(ims), cols):
            row = Image.new('RGBA', (cols * ims[0].width, ims[0].height), O.NIGHT + (255,))
            for j, im in enumerate(ims[i:i + cols]):
                row.alpha_composite(im, (j * im.width, 0))
            rows.append(row)
    sh = Image.new('RGBA', (max(r.width for r in rows), sum(r.height for r in rows)), O.NIGHT + (255,))
    y = 0
    for r in rows:
        sh.alpha_composite(r, (0, y))
        y += r.height
    sh.convert('RGB').save(out)
    print(sh.size, len(wd.views), 'views')


if __name__ == '__main__':
    main()
