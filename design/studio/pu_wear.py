"""Clothes on the panda and the unicorn: a hat, something on the face and something round the neck of each (kit_wear.py says how).

    python design/studio/pu_wear.py panda clip:every ...        # out/panda/wear.png; the clips' frames must be drawn
    python design/studio/pu_wear.py unicorn clip:every ...
    python design/studio/pu_wear.py panda clip@number ...       # out/panda/wear-sheet.png: one moment of each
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
from kitten_wear import HAT, SCARF, dressed

MODEL = None                                                             # only the one being dressed: loading a model sets the kit to its size

RING = lambda n, turn=0.0: np.linspace(0, 2 * math.pi, n) + turn


def panda_head(s, R):
    s.group('head', k=11)
    s.egg('head', *K.skull(v3(0, 0, 0), R, MODEL.SKULL), R, part='skull')
    for sd in (1, -1):
        s.group('ear%d' % sd, k=4)
        s.egg('ear%d' % sd, R @ v3(sd * 57.5, 47, -6), (17.5, 17.5, 11.5), R @ rot(sd * 14, 0, sd * 38), part='ear')


def beanie(R):
    s = K.Scene()
    panda_head(s, R)
    s.group('hat', k=3)
    s.egg('hat', R @ v3(0, 29, -3), v3(56, 45, 51), R, part='hat', rest=((0, 0, 0), (56, 45, 51)))
    s.group('bob', k=2)
    s.egg('bob', R @ v3(0, 80, -4), v3(12, 12, 12), R, part='bob', rest=((0, 0, 0), (12, 12, 12)))
    s.group('brim', k=4)
    ring = [R @ v3(55 * math.cos(a), 39 - 4 * math.sin(a), 49 * math.sin(a) - 2) for a in RING(19)]
    for i, (a, b) in enumerate(zip(ring, ring[1:])):
        s.limb('brim', a, b, 9, 9, part='brim', rest=((i * 18.0, 0, 0), 18))
    return s, ['hat', 'bob', 'brim']


def scarf(R):
    s = K.Scene()
    s.group('chest', k=6)
    s.egg('chest', R @ v3(0, -26, 3), v3(42, 32, 38), R, part='chest')
    s.egg('chest', R @ v3(0, -14, -26), v3(56, 40, 34), R, part='chest')            # the shoulders, which the back of it lies behind
    s.group('scarf', k=4)
    ring = [R @ v3(45 * math.cos(a), -9 - 5 * math.sin(a), 41 * math.sin(a) + 4) for a in RING(17)]
    for i, (a, b) in enumerate(zip(ring, ring[1:])):
        s.limb('scarf', a, b, 12, 12, part='scarf', rest=((i * 15.0, 0, 0), 15))
    s.group('end', k=3)
    s.limb('end', R @ v3(-19, -16, 45), R @ v3(-25, -42, 41), 9.5, 11.5, flat=0.55, near=R @ v3(0, 0, 1), part='end', rest=((0, 0, 0), 32))
    return s, ['scarf', 'end']


def flowers(R):
    """A ring of flowers, worn round the horn and over the hair."""
    s = K.Scene()
    at = lambda v: R @ v3(v)
    s.group('head', k=8)
    s.egg('head', v3(0, 0, 0), MODEL.SKULL, R, part='skull')
    MODEL.rope(s, 'crest', [at(MODEL.skull(180, e, q)) for e, q in ((84, 0.99), (55, 1.03), (22, 1.05), (-12, 1.02))], [11, 16, 17, 16], 2, 7, side=R[:, 0])
    MODEL.ears_and_horn(s, at, R, MODEL.STAND)
    keep = []
    for i, a in enumerate(RING(12)[:-1]):
        n = R @ rot(math.degrees(math.pi / 2 - a), 24)
        c = at((53 * math.cos(a), 36 - 5 * math.sin(a), 50 * math.sin(a) - 1))
        g, big = 'flower%d' % i, 1.0 if i % 2 else 0.86
        s.group(g, k=1.5)
        for q in range(5):
            t = 2 * math.pi * q / 5 + i
            s.egg(g, c + n @ v3(6.6 * big * math.cos(t), 6.6 * big * math.sin(t), 0), v3(5.4, 5.4, 3.6) * big, n, part='petal%d' % (i % 3))
        s.group('eye%d' % i, k=1)
        s.egg('eye%d' % i, c + n @ v3(0, 0, 3), v3(3.6, 3.6, 3) * big, n, part='middle')
        s.group('leaf%d' % i, k=1)
        m = a + math.pi / 11
        s.egg('leaf%d' % i, at((52 * math.cos(m), 34 - 5 * math.sin(m), 49 * math.sin(m) - 1)), (7.5, 4, 3), R @ rot(math.degrees(math.pi / 2 - m), 24, 18 if i % 2 else -18), part='leaf')
        keep += [g, 'eye%d' % i, 'leaf%d' % i]
    return s, keep


def pearls(R):
    s = K.Scene()
    s.group('chest', k=6)
    s.limb('chest', R @ v3(0, -30, 0), R @ v3(0, 14, 0), 20, 17.5, part='chest')
    s.group('pearls', k=0.5)
    for a in RING(18)[:-1]:
        s.egg('pearls', R @ v3(20.5 * math.cos(a), -5 - 6 * math.sin(a), 20.5 * math.sin(a)), (4.5, 4.5, 4.5), R, part='pearl')
    s.group('heart', k=1.5)
    for sd in (1, -1):
        s.limb('heart', R @ v3(sd * 3.6, -16.5, 23), R @ v3(0, -23, 23), 5, 2.6, part='heart')
    return s, ['pearls', 'heart']


HEART = lambda q: (math.sin(q) ** 3 * 20.5, -(13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q)) / 16 * 19.5 - 1.5)
ROUND = lambda q: (math.cos(q) * 25.5, math.sin(q) * 25.5)


def lenses(shape, half, ink, tint, unit):
    """Glasses of any shape, a lens on each eye, as narrow as the head's turn makes that eye. unit: the head they were drawn for."""
    def draw(D, sh, r, px, s):
        size, tilt = r['head'][3] / unit * s * 3, math.radians(r['head'][6])
        big = Image.new('RGBA', (sh.width * 3, sh.height * 3))
        d = D.Draw(big)
        w, col, ca, sa = max(2, round(4.0 * s * 3)), (*K.rgb(ink).astype(int), 255), math.cos(tilt), math.sin(tilt)
        rim = {}
        for k, e in r.get('eyes', {}).items():
            (x, y), wide = px(e[0], e[1]), 0.25 + 0.75 * min(1, e[3])
            pts = []
            for q in np.linspace(0, 2 * math.pi, 60):
                u, v = shape(q)
                u, v = u * wide * size, v * size
                pts.append((x * 3 + u * ca - v * sa, y * 3 + u * sa + v * ca))
            if tint:
                d.polygon(pts, fill=tint)
            d.line(pts + pts[:2], fill=col, width=w, joint='curve')
            rim[k] = (x * 3, y * 3, half * wide * size)
        if len(rim) == 2:
            (x0, y0, a), (x1, y1, b) = rim['l'], rim['r']
            up = 5 * size
            p, q = (x0 + a * ca, y0 + a * sa - up), (x1 - b * ca, y1 - b * sa - up)
            if q[0] > p[0]:
                d.line([p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - up * 0.6), q], fill=col, width=w, joint='curve')
        elif rim and abs(r['head'][4]) > 50:                               # side on: the arm that goes back to its ear
            (x, y, a), = rim.values()
            b, up = (1 if r['head'][4] < 0 else -1), 5 * size
            d.line([(x + b * a * 1.02, y - up), (x + b * (a * 1.02 + 20 * size), y - up * 1.7)], fill=col, width=w)
        sh.alpha_composite(big.resize(sh.size, Image.LANCZOS))
    return draw


FLOWERS = K.Look('#FFFFFF', {'petal0': '#FF9EC4', 'petal1': '#FFF3F7', 'petal2': '#FFD86B', 'middle': '#F2A33C', 'leaf': '#8CCB74'}, [])
PEARLS = K.Look('#FFF6EA', {'heart': '#F06E9C'}, [])
ITEMS = dict(
    panda=dict(neck=dict(kind='neck', scene=scarf, look=SCARF, anchor=(0, 0, 0), tall=0.83), face=dict(kind='face', draw=lenses(ROUND, 24, '#E9A52F', None, 76)), head=dict(kind='head', scene=beanie, look=HAT, anchor=(0, 58.5, 0))),
    unicorn=dict(neck=dict(kind='neck', scene=pearls, look=PEARLS, anchor=(0, 0, 0), tall=0.87), face=dict(kind='face', draw=lenses(HEART, 19, '#D6457F', (255, 170, 205, 70), 56.5)), head=dict(kind='head', scene=flowers, look=FLOWERS, anchor=(0, 49.5, 0))))
WEAR = ('neck', 'face', 'head')


def load(species):
    global MODEL
    MODEL = importlib.import_module(species + '_model')
    return Wardrobe(ITEMS[species])


def sheet(species, *asked):
    """One dressed moment of each `clip@number`, close in, all standing on one line: out/<species>/wear-sheet.png."""
    wd, ims = load(species), []
    mods = [importlib.import_module(f'{species}_{m}') for m in ('clips', 'play')]
    for a in asked:
        clip, k = a.split('@')
        M = next(m for m in mods if clip in m.CLIPS)
        rs = O.recs(M, clip)
        b = O.view(rs, 3)
        with O.gate(quiet=True):
            im = dressed(wd, clip, int(k), rs, (b[0] - 8, b[1], b[2] + 8, b[3] + 34), wear=WEAR, mod=M)
        ims.append(im.crop(im.getbbox()))
    half = (len(ims) + 1) // 2
    w, h = max(sum(i.width + 30 for i in q) for q in (ims[:half], ims[half:])) + 30, max(i.height for i in ims) + 30
    sh = Image.new('RGB', (w, 2 * h + 20), O.NIGHT)
    for j, q in enumerate((ims[:half], ims[half:])):
        x = 30
        for i in q:
            sh.paste(i, (x, (j + 1) * h - i.height), i)
            x += i.width + 30
    out = O.out_dir(mods[0]) + '/wear-sheet.png'
    sh.save(out)
    print(out, sh.size)


def main(species, *asked):
    wd, rows = load(species), []
    mods = [importlib.import_module(f'{species}_{m}') for m in ('clips', 'play')]
    for a in asked:
        clip, every = (a.split(':') + ['1'])[:2]
        M = next(m for m in mods if clip in m.CLIPS)
        rs = O.recs(M, clip)
        b = O.view(rs, 3)
        box = (b[0] - 8, b[1], b[2] + 8, b[3] + 34)
        with O.gate(quiet=True):
            ims = [dressed(wd, clip, k, rs, box, wear=WEAR, mod=M) for k in range(0, len(rs), int(every))]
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
    out = O.out_dir(mods[0]) + '/wear.png'
    sh.save(out)
    print(out, sh.size, len(wd.views), 'views')


if __name__ == '__main__':
    (sheet if any('@' in a for a in sys.argv[2:]) else main)(*sys.argv[1:])
