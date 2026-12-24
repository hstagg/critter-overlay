"""The clothes proof for the duckling and the turtle: a woolly hat, round glasses and a scarf on each, through whole clips
(kit_wear.py says how it works; the clips' frames must be drawn first).

    python design/studio/duckling_wear.py duckling|turtle [look=common] [wear=hat,glasses,scarf] clip[:every] ...     -> out/<species>/wear.png

Clothes sit where today's do. The hat's crown is the head's; on the turtle everything goes into the shell with the head,
because the front of the shell is saved as a sheet that goes over it (turtle_model.py, just before the record).
"""
import importlib
import math
import sys

import numpy as np
from PIL import Image

import kit as K
import kit_out as O
import kitten_wear as KW
from kit import v3
from kit_wear import Wardrobe

FIT = dict(duckling=dict(skull=(72, 72, 72), hat=0.98, crown=11, seat=36, lens=24.5, neck=(45, 40), tall=1.0, chest=(31, 28, 27), drop=24, round=(0, 2)),
           turtle=dict(skull=(52, 47.8, 51), hat=0.74, crown=0, seat=24, lens=17.5, neck=(36, 30), tall=0.92, chest=(20, 20, 20), drop=20, round=(-0.06, 1.06)))


def hat(f):
    """A bobble hat over a round skull: `hat` is its size, `seat` how high its brim sits,
    `crown` how much taller it is, to hold a tuft."""
    def scene(R):
        s, z, r = K.Scene(), f['hat'], v3(f['skull'])
        s.group('head', k=4)
        s.egg('head', v3(0, 0, 0), r, R, part='skull')
        y0 = f['seat']
        rad = r[0] * math.sqrt(1 - (y0 / r[1]) ** 2)                 # as wide as the head is there
        s.group('hat', k=3)
        s.egg('hat', R @ v3(0, y0 + 2, -2), v3(rad + 3, 54 * z + f['crown'], rad + 3), R, part='hat', rest=((0, 0, 0), (50, 46, 50)))
        s.group('bob', k=2)
        s.egg('bob', R @ v3(0, y0 + 60 * z + f['crown'], -2), v3(14, 14, 14) * z, R, part='bob', rest=((0, 0, 0), (13, 13, 13)))
        s.group('brim', k=4)
        ring = [R @ v3((rad + 2) * math.cos(a), y0 + 2 - 4 * math.sin(a), (rad + 2) * math.sin(a) - 1) for a in np.linspace(0, 2 * math.pi, 19)]
        for i, (a, b) in enumerate(zip(ring, ring[1:])):
            s.limb('brim', a, b, 10 * z, 10 * z, part='brim', rest=((i * 18.0, 0, 0), 18))
        return s, ['hat', 'bob', 'brim']
    return scene


def scarf(f):
    def scene(R):
        s, (nx, nz) = K.Scene(), f['neck']
        s.group('chest', k=6)
        s.egg('chest', R @ v3(0, -20, 0), v3(f['chest']), R, part='chest')
        s.group('scarf', k=4)
        ring = [R @ v3(nx * math.cos(a), -4 - 5 * math.sin(a), nz * math.sin(a)) for a in np.linspace(f['round'][0] * math.pi, f['round'][1] * math.pi, 15)]
        for i, (a, b) in enumerate(zip(ring, ring[1:])):
            s.limb('scarf', a, b, 11, 11, part='scarf', rest=((i * 15.0, 0, 0), 15))
        s.group('end', k=3)
        a = R @ v3(-nx * 0.5, -10, nz + 5)
        s.limb('end', a, R @ v3(-nx * 0.62, -10 - f['drop'], nz + 4), 8.5, 10.5, flat=0.55, near=R @ v3(0, 0, 1), part='end', rest=((0, 0, 0), 32))
        return s, ['scarf', 'end']
    return scene


def glasses(f):
    def draw(D, sh, r, px, s):
        r = dict(r, head=list(r['head']))
        r['head'][3] *= 90 / f['skull'][0] * f['lens'] / 25          # kitten_wear's lens is 25 on a head of 90
        KW.glasses(D, sh, r, px, s)
    return draw


def items(sp):
    f = FIT[sp]
    return dict(hat=dict(kind='head', scene=hat(f), look=KW.HAT, anchor=(0, f['skull'][1], 0)),
                scarf=dict(kind='neck', scene=scarf(f), look=KW.SCARF, anchor=(0, 0, 0), tall=f['tall']), glasses=dict(kind='face', draw=glasses(f)))


def main():
    sp, look, wear, clips = sys.argv[1], None, ('scarf', 'glasses', 'hat'), []
    for a in sys.argv[2:]:
        if a.startswith('look='):
            look = a[5:]
        elif a.startswith('wear='):
            wear = tuple(a[5:].split(','))
        else:
            clips.append((a.split(':') + ['1'])[:2])
    mod = importlib.import_module(sp + '_clips')
    wd, rows = Wardrobe(items(sp)), []
    for clip, every in clips:
        rs, c = O.recs(mod, clip), mod.CLIPS[clip]
        rs = [dict(r, neck=O.record(mod.model(c.pose(t))).get('neck')) for r, t in zip(rs, c.times())]        # drafts may be older than the model
        b = O.view(rs, 3)
        box = (b[0] - 6, b[1], b[2] + 6, b[3] + 44)
        with O.gate(quiet=True):
            ims = [KW.dressed(wd, clip, k, rs, box, wear=[w for w in wear if w != 'scarf' or rs[k]['neck']], look=look or list(mod.LOOKS)[0], mod=mod) for k in range(0, len(rs), int(every))]
        cols = max(1, 2400 // ims[0].width)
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
    sh.save(O.out_dir(mod) + '/wear.png')
    print(sh.size, len(wd.views), 'views')


if __name__ == '__main__':
    main()
