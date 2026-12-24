"""The clothes proof for the otter and the squirrel: a woolly hat, round glasses and a scarf through whole clips (kit_wear.py).

    python design/studio/ottsq_wear.py otter "sit-down:3 groom:8"        every 3rd picture of one, every 8th of the other
    -> design/studio/out/<species>/<species>-wear.png                    (the clips' frames must be drawn first)
"""
import importlib
import math
import sys

import numpy as np
from PIL import Image

import kit as K
import kit_out as O
from kit import rot, v3
from kit_wear import Wardrobe
from kitten_wear import HAT, SCARF, dressed, glasses


def otter_head(s, R):
    from otter_model import SKULL
    s.group('head', k=13)
    s.egg('head', v3(0, 0, 0), SKULL, R, part='skull', rest=((0, 0, 0), SKULL))
    for sd in (1, -1):
        s.group('ear%d' % sd, k=4)
        s.egg('ear%d' % sd, R @ v3(sd * 46, 31, -6), (11.5, 10.5, 7), R @ rot(sd * 16, 0, 0), part='ear', rest=((0, 0, 0), (11.5, 10.5, 7)))


def squirrel_head(s, R):
    s.group('head', k=24)
    s.egg('head', R @ v3(0, 4, -4), (67, 50, 49), R, part='skull', rest=((0, 4, -4), (67, 50, 49)))
    for sd in (1, -1):
        g, E, a = 'ear%d' % sd, R @ rot(0, 0, sd * 8) @ rot(sd * 12, 0), R @ v3(sd * 38, 37, -5)
        s.group(g, k=4)
        s.limb(g, a, a + E @ v3(0, 16, 0), 16, 11.5, flat=0.6, near=E @ v3(0, 0, 1), part='ear', rest=((0, 0, 0), 16))
        s.limb(g, a + E @ v3(0, 16, 0), a + E @ v3(0, 31, 0), 11.5, 6, flat=0.6, near=E @ v3(0, 0, 1), part='ear', rest=((0, 16, 0), 15))


def beanie(head, at, size, brim):
    """at: the middle of the knitted part above the skull's middle; brim: its ring's radius across, its radius deep, and its height."""
    def scene(R):
        s = K.Scene()
        head(s, R)
        s.group('hat', k=3)
        s.egg('hat', R @ v3(0, at, -4), v3(size), R, part='hat', rest=((0, 0, 0), size))
        s.group('bob', k=2)
        s.egg('bob', R @ v3(0, at + size[1] + 5, -4), v3(12, 12, 12), R, part='bob', rest=((0, 0, 0), (12, 12, 12)))
        s.group('brim', k=4)
        ring = [R @ v3(brim[0] * math.cos(a), brim[2] - 4 * math.sin(a), brim[1] * math.sin(a) - 4) for a in np.linspace(0, 2 * math.pi, 21)]
        for i, (a, b) in enumerate(zip(ring, ring[1:])):
            s.limb('brim', a, b, 9, 9, part='brim', rest=((i * 16.0, 0, 0), 16))
        return s, ['hat', 'bob', 'brim']
    return scene


def torso(s, R, chest, bare=False):
    """The stand-in for what a neck thing lies on. It goes on down the body, or an end that hangs in front shows through from behind."""
    s.group('chest', k=6)
    s.egg('chest', R @ v3(0, -26, 0), v3(chest), R, part='chest', rest=((0, 0, 0), chest))
    s.limb('chest', R @ v3(0, -34, -4), R @ v3(0, -92, -26), chest[2] - 2, chest[2] + 4, part='chest')
    if bare:                                                                # under what lies on the back: enough to hide its far side
        w, d = chest[0], chest[2]
        s.limb('chest', R @ v3(0, -10 - 0.72 * w, 0), R @ v3(0, -42 - 0.72 * w, -d - 50), 0.72 * w, 0.72 * w)
        return
    s.limb('chest', R @ v3(0, -38, -18), R @ v3(0, -72, -74), chest[2] + 9, chest[2] + 12, part='chest')      # and back along it, on all fours


def scarf(rx, rz, drop, chest, end=True):
    """A ring round the neck, rx by rz, with one end hanging, or without it for when the neck is near the floor."""
    def scene(R):
        s = K.Scene()
        torso(s, R, chest)
        s.group('scarf', k=4)
        ring = [R @ v3(rx * math.cos(a), -drop - 5 * math.sin(a), rz * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)]
        for i, (a, b) in enumerate(zip(ring, ring[1:])):
            s.limb('scarf', a, b, 10.5, 10.5, part='scarf', rest=((i * 15.0, 0, 0), 15))
        if not end:
            return s, ['scarf']
        s.group('end', k=3)
        s.limb('end', R @ v3(-rx * 0.45, -drop - 6, rz + 5), R @ v3(-rx * 0.58, -drop - 30, rz + 2), 8.5, 10.5, flat=0.55, near=R @ v3(0, 0, 1), part='end', rest=((0, 0, 0), 32))
        return s, ['scarf', 'end']
    return scene


WORN = dict(
    otter=dict(hat=dict(kind='head', scene=beanie(otter_head, 26, (42, 38, 42), (39, 37, 37)), look=HAT, anchor=(0, 48, 0)),
               scarf=dict(kind='neck', scene=scarf(35, 32, 8, (37, 32, 32)), look=SCARF, anchor=(0, 0, 0), tall=0.83), glasses=dict(kind='face', draw=glasses)),
    squirrel=dict(hat=dict(kind='head', scene=beanie(squirrel_head, 34, (33, 34, 36), (31, 33, 45)), look=HAT, anchor=(0, 54, 0)),
                  scarf=dict(kind='neck', scene=scarf(27, 25, 6, (28, 26, 26)), look=SCARF, anchor=(0, 0, 0), tall=0.68), glasses=dict(kind='face', draw=glasses)))


def sheet(name, clips):
    mod, wd, ims = importlib.import_module(name + '_clips'), Wardrobe(WORN[name]), []
    for a in clips.split():
        clip, every = (a.split(':') + ['1'])[:2]
        rs = O.recs(mod, clip)
        b = O.view(rs, 3)
        with O.gate(quiet=True):
            ims += [dressed(wd, clip, k, rs, (b[0] - 6, b[1], b[2] + 6, b[3] + 40), mod=mod) for k in range(0, len(rs), int(every))]
    rows, row = [], []
    for im in ims:
        if sum(i.width for i in row) + im.width > 2400:
            rows, row = rows + [row], []
        row.append(im)
    rows.append(row)
    hs = [max(i.height for i in r) for r in rows]
    sh, y = Image.new('RGBA', (2400, sum(hs)), O.NIGHT + (255,)), 0
    for r, h in zip(rows, hs):
        x = 0
        for im in r:
            sh.alpha_composite(im, (x, y + h - im.height))
            x += im.width
        y += h
    path = O.out_dir(mod) + f'/{name}-wear.png'
    sh.convert('RGB').save(path)
    return path


if __name__ == '__main__':
    print(sheet(sys.argv[1], sys.argv[2]))
