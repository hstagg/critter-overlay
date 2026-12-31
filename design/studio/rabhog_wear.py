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
from kitten_wear import HAT, SCARF, dressed, glasses


def skull(s, R):
    """The rabbit's, and not its ears: today's hat is over the foot of them, and they stand up out of it."""
    s.group('head', k=10)
    s.egg('head', v3(0, 0, 0), rabbit_model.SKULL, R)


def hedgehog_head(s, R):
    s.line = K.LINE * 0.78                                               # as on its other clothes (rabhog_wardrobe.smaller)
    s.group('head', k=6)
    s.egg('head', R @ v3(0, 4, -8), (47, 41, 34), R)
    s.egg('head', R @ v3(0, 0, 4), (40, 28, 25), R)
    for sd in (1, -1):
        s.group('ear%d' % sd, k=1)
        s.egg('ear%d' % sd, R @ v3(sd * 44, 21, -5), (9, 9, 4), R @ rot(sd * 26, 0))


def beanie(head, rim, tube, top, bob, z=0.0):
    """Today's knitted hat (godot/art/wear/beanie): pulled down over the whole crown, its rim nearly as wide as the face. rim: its ring's radius
    across and deep, and its height; tube: how thick it is; top: the height of the knitted part; bob: its size; z: how far forward it all is."""
    (rx, rz, y), size = rim, (rim[0] + 2, top - rim[2], rim[1] + 2)

    def scene(R):
        s = K.Scene()
        head(s, R)
        s.group('hat', k=3)
        s.egg('hat', R @ v3(0, y, z), v3(size), R, part='hat', rest=((0, 0, 0), size), cut=[((0, -1, 0), 0.0)])
        s.group('bob', k=2)
        s.egg('bob', R @ v3(0, top + bob * 0.45, z), v3(bob, bob, bob), R, part='bob', rest=((0, 0, 0), (bob, bob, bob)))
        s.group('brim', k=3)
        ring = [R @ v3(rx * math.cos(a), y - 2 * math.sin(a), rz * math.sin(a) + z) for a in np.linspace(0, 2 * math.pi, 31)]
        for i, (a, b) in enumerate(zip(ring, ring[1:])):
            s.limb('brim', a, b, tube, tube, part='brim', rest=((i * 9.0, 0, 0), 9))
        return s, ['hat', 'bob', 'brim']
    return scene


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
    rabbit=dict(hat=dict(kind='head', scene=beanie(skull, (46, 38, 32), 8.5, 68, 11.5), look=HAT, anchor=(0, 48.5, 0)),
                scarf=dict(kind='neck', scene=scarf, look=SCARF, anchor=(0, 0, 0), tall=0.80), glasses=dict(kind='face', draw=glasses)),
    hedgehog=dict(hat=dict(kind='head', scene=beanie(hedgehog_head, (32, 25, 33), 5.4, 56, 7.6, -6), look=HAT, anchor=(0, 28, 0)),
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
