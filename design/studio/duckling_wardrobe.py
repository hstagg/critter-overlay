"""The duckling and turtle chat's share of the clothes that must be seen from every side: six hats and nine things round a neck. Built like
ottsq_wardrobe.py, whose tools and FIT tables it uses (that file says what each number is); another animal needs only its own FIT.

    python design/studio/duckling_wardrobe.py turn duckling|turtle|turtle_hatchling [item ...]     each item at nine turns of the head -> out/<species>/wardrobe.png
    python design/studio/duckling_wardrobe.py worn <species> OUT.png clip:item,item[:every] ...
    python design/studio/duckling_wardrobe.py all <species> OUT_FOLDER [item,item]                  every clip in these things, nine pictures of each
    python design/studio/duckling_wardrobe.py fits <species> [item ...]                             where a thing goes through the floor, measured

Colours and places are today's drawings' (godot/art/wear).
"""
import importlib
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops

import kit as K
import kit_out as O
import kitten_wear
import ottsq_wardrobe as W
import ottsq_wardrobe2 as W2
from kit import rot, unit, v3
from kit_wear import Wardrobe
from kitten_wear import HAT, SCARF
from duckling_wear import glasses as spectacles
from ottsq_wardrobe import disc, hat, loop, on, ring

LINE, RED, GOLD = '#6B4A3A', '#E4505C', '#FFCF5C'


# --- the heads -----------------------------------------------------------------------------------------------------------------------------
def skull(r):
    def put(s, R):
        s.group('head', k=8)
        s.egg('head', v3(0, 0, 0), r, R, part='skull')
    return put


def scaled(f, k):
    """The same head, k times the size."""
    grow = lambda v: tuple(grow(q) for q in v) if isinstance(v, tuple) else v * k
    return {n: v if n in ('head', 'tall', 'trunk') else grow(v) for n, v in f.items()}


DUCK, TURTLE = (72.0, 72.0, 72.0), (52.0, 47.8, 51.0)
FIT = dict(
    duckling=dict(head=skull(DUCK), dome=((0, 0, 0), DUCK), side=72.0, ear=-4.0, brow=33.0, perch=66.0, across=33.0, crown=72.0, neck=(41, 38, 4), chest=(38, 34, 34), trunk=[((0, -26, 0), (37, 34, 34)), ((0, -52, -20), (47, 40, 47))], tuft=20, tall=1.0, floor=31, face=(58, 50), hood=(86, 84, 82), lens=24.5),
    turtle=dict(head=skull(TURTLE), dome=((0, 0, 0), TURTLE), side=52.0, ear=-2.0, brow=23.0, perch=43.0, across=27.0, crown=47.8, neck=(31, 28, 4), chest=(26, 26, 25), trunk=[((0, -22, -6), (25, 26, 23))], tuft=0, tall=0.92, floor=14, face=(46, 36), hood=(63, 58, 60), lens=17.5))
FIT['turtle_sprout'] = FIT['turtle']
FIT['turtle_hatchling'] = dict(scaled(FIT['turtle'], 1.2), head=skull(tuple(1.2 * v for v in TURTLE)), neck=(33, 30, 3), chest=(26, 26, 25), trunk=[((0, -22, -6), (25, 26, 23))], floor=9)


# --- hats ----------------------------------------------------------------------------------------------------------------------------------
def chain(s, g, R, pts, radii, part=None, **kw):
    """A limb through points, its radius given at each. Its rest runs along y, for the markings."""
    y = 0.0
    for a, b, p, q in zip(pts, pts[1:], radii, radii[1:]):
        n = float(np.linalg.norm(v3(b) - v3(a)))
        s.limb(g, R @ v3(a), R @ v3(b), p, q, part=part or g, rest=((0, y, 0), n), **kw)
        y += n


def spots(n, size, turn=0.0):
    """Spots spread evenly over a round thing, whichever side one looks at."""
    i = np.arange(n) + 0.5
    a, h = math.pi * (1 + 5 ** 0.5) * i + turn, 1 - 2 * i / n
    at = np.stack([np.sqrt(1 - h * h) * np.cos(a), h, np.sqrt(1 - h * h) * np.sin(a)], 1)
    return lambda q: (q / np.maximum(np.linalg.norm(q, axis=1), 1e-6)[:, None] @ at.T).max(1) > math.cos(size)


def capped(s, R, f, g='cap', grow=(4, 6, 4), back=0.16, up=0.0, k=3):
    """Cloth over the top of the skull, cut off above the eyes and lower behind. Gives its middle and radii."""
    (cx, cy, cz), r = f['dome']
    r = v3(r) + v3(grow)
    s.group(g, k=k)
    way = unit(v3(0, -1, back))
    s.egg(g, R @ v3(cx, cy, cz), r, R, part=g, rest=((0, 0, 0), r), cut=[(way, float(way @ v3(0, f['brow'] + up - cy, r[2] * 0.85)), 2.0)])
    return v3(cx, cy, cz), r


def bandana(s, R, f):
    """Tied behind one ear, its two ends hanging from the knot."""
    c, r = capped(s, R, f, back=0.30)
    z = r[0] / 60
    p = v3(r[0] * 0.80, f['brow'] - 7 * z, -r[2] * 0.52)
    s.group('ends', k=1)
    for a, b in ((-4, 0.92), (30, 1.0)):
        q = rot(0, 0, 0) @ v3(math.sin(math.radians(a)) * 0.8 + 0.25, -math.cos(math.radians(a)), -0.35)
        s.limb('ends', R @ p, R @ (p + unit(q) * 25 * z * b), 4 * z, 10.5 * z, flat=0.42, near=R @ v3(0.8, 0, 0.6), part='cap', rest=((0, 200, 0), 24))
    s.group('knot', k=1)
    s.egg('knot', R @ p, v3(8, 8.5, 8) * z, R, part='knot')


PIRATE = K.Look(RED, {'knot': '#C93C48'}, [('#FFFFFF', ('cap',), lambda q: spots(46, 0.105)(q) & (q[:, 1] < 150))])


def furred(s, R, f, y, thick, wide, part='brim'):
    """A soft roll round the head at height y."""
    (cx, cy, cz), r = f['dome']
    k = math.sqrt(1 - ((y - cy) / r[1]) ** 2)
    s.group('brim', k=1)
    loop(s, 'brim', ring(R, r[0] * k + wide, y, r[2] * k + wide, cz, 0.10 * r[2] * k, n=25), thick, part)
    return r[0] * k + wide


def santa(s, R, f):
    """The point comes over to one side and the bobble hangs clear of the brim."""
    z = f['across'] / 33
    y = f['brow'] + 6 * z
    w = furred(s, R, f, y, 9.5 * z, 1)
    up = f['dome'][1][1] - y + 10 * z + f['tuft']
    s.group('cone', k=12)
    s.egg('cone', R @ v3(0, y, 0), (w - 1, up, w - 1), R, part='cone', cut=[((0, -1, 0), 0.0)])
    top = y + up
    chain(s, 'cone', R, [(4 * z, top - 35 * z, -2), (30 * z, top - 19 * z, -4), (0.90 * w, top - 20 * z, -5), (1.16 * w, top - 38 * z, -4)], [34 * z, 23 * z, 13 * z, 7 * z], part='cone')
    s.group('bob', k=1)
    s.egg('bob', R @ v3(1.20 * w, top - 49 * z, -3), v3(14, 14, 14) * z, R, part='bob')


SANTA = K.Look(RED, {'brim': '#FFFFFF', 'bob': '#FFFFFF'})


def starred(s, R, g, c, L, size, part='star'):
    """A fat five-pointed star, flat, its face along L's z."""
    s.group(g, k=1.5)
    for i in range(5):
        a = 2 * math.pi * i / 5
        s.limb(g, R @ c, R @ (c + L @ v3(math.sin(a), math.cos(a), 0) * size), 0.52 * size, 0.10 * size, flat=0.42, near=R @ L[:, 2], part=part)


def nightcap(s, R, f):
    """The long end comes over and hangs down at one side, a star on it."""
    z = f['across'] / 33
    y = f['brow'] + 6 * z
    w = furred(s, R, f, y, 9.0 * z, 1)
    up = f['dome'][1][1] - y + 10 * z + f['tuft']
    s.group('cone', k=12)
    s.egg('cone', R @ v3(0, y, 0), (w - 1, up, w - 1), R, part='cone', rest=((0, 0, 0), (w - 1, up, w - 1)), cut=[((0, -1, 0), 0.0)])
    top = y + up
    x = w + 8 * z
    chain(s, 'cone', R, [(6 * z, top - 27 * z, -4), (28 * z, top - 9 * z, -7), (0.86 * x, top - 18 * z, -9), (1.02 * x, y + 6 * z, -8), (1.05 * x, y - 16 * z, -4)], [27 * z, 19 * z, 14 * z, 10 * z, 5 * z], part='tail')
    starred(s, R, 'star', v3(1.06 * x, y - 30 * z, 0), rot(36, 0, 8), 17 * z)


def night(q):
    """A crescent on the front, small stars all over."""
    a, h = np.degrees(np.arctan2(q[:, 0], q[:, 2])), q[:, 1]
    small = np.zeros(len(q), bool)
    for x, y, n in ((24, 30, 3.2), (-52, 24, 2.6), (64, 20, 2.6), (118, 32, 3.0), (-112, 28, 3.0), (172, 24, 3.2), (150, 40, 2.2), (-150, 40, 2.2)):
        small |= ((((a - x + 180) % 360 - 180) * 0.9) ** 2 + (h - y) ** 2) < n * n
    b = a + 14
    return ((b * 0.9) ** 2 + (h - 27) ** 2 < 100) & (((b - 6) * 0.9) ** 2 + (h - 30) ** 2 > 78) | small


NIGHT = K.Look('#4B4C9A', {'brim': '#E9E4F7', 'star': '#FFD45C'}, [('#FFD45C', ('cone',), night)])


def horns(s, R, f):
    z = f['dome'][1][0] / 60
    for sd in (1, -1):
        p, n = on(f, sd * f['dome'][1][0] * 0.44, f['dome'][1][1] * 0.80, -4)
        g = 'horn%d' % sd
        s.group(g, k=2)
        chain(s, g, R, [p, p + v3(sd * 5, 11, 1) * z, p + v3(sd * 7.5, 22, 0) * z, p + v3(sd * 5, 32, -1) * z], [9.5 * z, 8.2 * z, 5.2 * z, 1.2 * z], part='horn')


HORNS = K.Look(RED)


def antennae(s, R, f):
    """On a band over the top of the head, from side to side."""
    (cx, cy, cz), r = f['dome']
    z = r[0] / 60
    s.group('band', k=0.6)
    arc = [v3(cx + (r[0] + 1.5) * math.cos(a), cy + (r[1] + 1.5) * math.sin(a), cz + 6) for a in np.radians(np.linspace(38, 142, 13))]
    for a, b in zip(arc, arc[1:]):
        s.limb('band', R @ a, R @ b, 4.4 * z, 4.4 * z, part='band')
    for sd in (1, -1):
        a = math.radians(90 - sd * 24)
        p = v3(cx + r[0] * math.cos(a), cy + r[1] * math.sin(a), cz + 6)
        g = 'stalk%d' % sd
        s.group(g, k=1)
        chain(s, g, R, [p, p + v3(sd * 6, 14, 1) * z, p + v3(sd * 14, 26, 3) * z], [2.6 * z, 2.5 * z, 2.4 * z], part='stalk')
        s.group('ball%d' % sd, k=1)
        s.egg('ball%d' % sd, R @ (p + v3(sd * 17, 33, 4) * z), v3(9.5, 9.5, 9.5) * z, R, part='ball', rest=((0, 0, 0), (9.5, 9.5, 9.5)))


BEE = K.Look('#2B2330', {'ball': '#FFD84D', 'stalk': LINE}, [('#2B2330', ('ball',), lambda q: np.abs(q[:, 1]) < 1.9)])


def rainhat(s, R, f):
    """A fisherman's: its brim runs out long behind, to keep the rain off the neck."""
    c, r = capped(s, R, f, 'cap', grow=(-3, 9, -2), back=0.05, up=9)
    z, y = r[0] / 60, f['brow'] + 11
    k = math.sqrt(1 - ((y - c[1]) / r[1]) ** 2)
    s.group('brim', k=3)
    n = 28
    for i in range(n):
        a = 2 * math.pi * i / n
        d = v3(math.cos(a), 0, math.sin(a))
        p, long = v3(r[0] * k, 0, r[2] * k) * d + v3(0, y, 0), (13 - 6 * min(0.0, d[2])) * z
        s.limb('brim', R @ (p - d * 3), R @ (p + d * long + v3(0, -5 * z, 0)), 11 * z, 12 * z, flat=0.26, near=R @ unit(d * 0.45 + v3(0, 1, 0)), part='brim')


RAIN = K.Look('#7FBCF5', {}, [('#4F8FD0', ('cap',), lambda q: (np.abs(np.abs(((np.degrees(np.arctan2(q[:, 0], q[:, 2])) + 180) % 90) - 45) - 45) < 1.3) & (q[:, 1] > 10)),
                              ('#4F8FD0', ('cap',), lambda q: (np.abs(q[:, 1] - 48) < 1.1) & (np.degrees(np.arctan2(q[:, 0], q[:, 2])) % 12 < 7))])


# --- round the neck -------------------------------------------------------------------------------------------------------------------------
def necklace(build, look, keep, hangs=()):
    """As ottsq_wardrobe.necklace, on a body of ours: `trunk`, eggs (middle, radii) from the neck down."""
    def item(f):
        def scene(R, keep=keep):
            s = K.Scene()
            s.group('trunk', k=8)
            for c, r in f['trunk']:
                s.egg('trunk', R @ v3(c), r, R)
            build(s, R, f)
            return s, keep
        it = dict(kind='neck', scene=scene, look=look, anchor=(0, 0, 0), tall=f['tall'])
        return dict(it, low=without(it, hangs)) if hangs else it
    return item


def without(it, hangs):
    """The same thing with nothing hanging from it, and no gap where that was in front."""
    def scene(R):
        s, keep = it['scene'](R)
        for g in hangs:
            del s.groups[g]
        return s, [g for g in keep if g not in hangs]
    return dict(it, scene=scene)


def hung(f, a, out=2.0, low=7.0):
    """The place at angle a (90 in front) on a string round the neck, lying lower in front; up under the back of a head that has no neck."""
    rx, rz, drop = f['neck']
    return v3((rx + out) * math.cos(a), -drop - 4 - low * max(0.0, math.sin(a)) ** 2 + 0.5 * f['tuft'] * max(0.0, -math.sin(a)), (rz + out + 2) * math.sin(a))


small = lambda f: min(1.0, f['neck'][0] / 41)                                      # a turtle's neck is near the ground: what hangs from it is smaller


def collar(s, R, f, part='band', thick=6.4):
    s.group('band', k=0.6)
    pts = [R @ hung(f, a, 0, 5) for a in np.linspace(0, 2 * math.pi, 27)]
    loop(s, 'band', pts, thick, part)
    return hung(f, math.pi / 2, 0, 5) + v3(0, 0, thick)


def bell(s, R, f):
    p, z = collar(s, R, f), small(f)
    s.group('bell', k=1)
    s.egg('bell', R @ (p + v3(0, -8, 3) * z), v3(10, 10, 10) * z, R, part='bell', rest=((0, 0, 0), (10, 10, 10)))


BELL = K.Look('#E2554F', {'bell': GOLD}, [('#FFF4CC', ('bell',), lambda q: ((q[:, 0] + 4) / 2.4) ** 2 + ((q[:, 1] - 5) / 1.8) ** 2 < 1), (LINE, ('bell',), lambda q: (np.abs(q[:, 1] + 0.5) < 0.9) | ((np.abs(q[:, 0]) < 0.9) & (q[:, 1] < -0.5)) | ((q[:, 0] ** 2 + (q[:, 1] + 3.4) ** 2 < 3.6) & (q[:, 2] > 0)))])


def heart(s, R, f):
    z = small(f)
    c = collar(s, R, f) + v3(0, -9, 1) * z
    s.group('tag', k=1.5)
    for sd in (1, -1):
        s.limb('tag', R @ (c + v3(0, -9, 0) * z), R @ (c + v3(sd * 5.4, 4, 0) * z), 1.6 * z, 6.6 * z, flat=0.5, near=R @ v3(0, 0, 1), part='tag')


HEART = K.Look('#7C4DD6', {'tag': GOLD})


def charm(s, R, f):
    n, z = 26, small(f)
    for i in range(n):
        s.group('b%d' % i, k=0.5)
        s.egg('b%d' % i, R @ hung(f, 2 * math.pi * (i + 0.5) / n, 3, 11 * z), (3.3, 3.3, 3.3), R, part='bead')
    p = hung(f, math.pi / 2, 3, 11 * z)
    s.group('coin', k=1)
    s.egg('coin', R @ (p + v3(0, -14, 3) * z), v3(14.5, 14.5, 5) * z, R @ rot(0, 4), part='coin', rest=((0, 0, 0), (14.5, 14.5, 5)))


def clover(q):
    leaf = np.zeros(len(q), bool)
    for x, y in ((0, 4.6), (4.6, 0), (0, -4.6), (-4.6, 0)):
        leaf |= (q[:, 0] - x) ** 2 + (q[:, 1] - y) ** 2 < 10.5
    return leaf


CHARM = K.Look(GOLD, {}, [(LINE, ('coin',), lambda q: np.min([(q[:, 0] - x) ** 2 + (q[:, 1] - y) ** 2 for x, y in ((0, 4.6), (4.6, 0), (0, -4.6), (-4.6, 0))], 0) < 18.5), ('#6CC27A', ('coin',), clover)])


def flower(s, name, c, L, size, part):
    s.group(name, k=0.8, plain=True)                                             # one line, round it all
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        s.egg(name, c + L @ v3(math.cos(a), math.sin(a), 0) * size * 0.95, v3(0.72, 0.72, 0.42) * size, L, part=part)
    s.egg(name, c + L @ v3(0, 0, 0.32 * size), v3(0.55, 0.55, 0.42) * size, L, part='mid')


LEIS = 10


def lei(s, R, f):
    """One thick ring of flowers, every other one a little higher."""
    for i in range(LEIS):
        a = 2 * math.pi * (i + 0.5) / LEIS
        p = hung(f, a, 5, 7)
        flower(s, 'f%d' % i, R @ p, R @ K.aim(v3(0, 1, 0), v3(math.cos(a), 0.10, math.sin(a))), 0.285 * f['neck'][0] + 1.3, 'p%d' % (i % 4))


LEI = K.Look('#F7A8C4', {'p0': '#F7A8C4', 'p1': '#FFFFFF', 'p2': '#C8A8FF', 'p3': '#F59A4A', 'mid': '#FFD84D'})


def beads(n, size, parts):
    def build(s, R, f):
        for i in range(n):
            s.group('b%d' % i, k=0.5)
            s.egg('b%d' % i, R @ hung(f, 2 * math.pi * (i + 0.5) / n, 3, 9), (size,) * 3, R, part=parts[i % len(parts)], rest=((0, 0, 0), (size,) * 3))
    return build


SHINE = lambda k: (lambda q: ((q[:, 0] + 0.32 * k) / (0.30 * k)) ** 2 + ((q[:, 1] - 0.42 * k) / (0.24 * k)) ** 2 < 1)
PEARL = K.Look('#FBF7F0')
BEADS = K.Look('#F590B4', {'c1': GOLD, 'c2': '#86D9B0', 'c3': '#7FBCF5', 'c4': '#C8A8FF'}, [('#FFFFFF', None, SHINE(7.4))])


def swim(s, R, f):
    """Round its middle, blown up fat, tipped a little down in front."""
    rx, rz, drop = f['neck']
    s.group('ring', k=0.6)
    a = np.linspace(0, 2 * math.pi, 41)
    pts = [R @ v3((rx + 15) * math.cos(t), -drop - 13 - 5 * math.sin(t), (rz + 15) * math.sin(t)) for t in a]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        s.limb('ring', p, q, 13.5, 13.5, part='red' if (i // 4) % 2 else 'white', rest=((0, i * 9.0, 0), 9))


SWIM = K.Look('#FFFFFF', {'red': '#E2554F'})


def bubbles(s, R, f):
    s.group('scarf', k=0.6)
    a = np.linspace(0, 2 * math.pi, 31)
    pts = [R @ (hung(f, t, 1, 4)) for t in a]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        s.limb('scarf', p, q, 9.5, 9.5, part='scarf', rest=((0, i * 7.2, 0), 7.2))


def blobs(q):
    y, a = q[:, 1], np.arctan2(q[:, 0], q[:, 2]) * 9.5
    row = np.floor(y / 15)
    return ((y % 15 - 7.5) ** 2 + ((a + 7 * (row % 2) + 30) % 15 - 7.5) ** 2) < np.where(row % 3 == 0, 11.0, 6.0)


BUBBLE = K.Look('#5FB7D9', {}, [('#FFFFFF', ('scarf',), blobs)])


def knitted(s, R, f):
    rx, rz, drop = f['neck']
    s.group('scarf', k=0.6)
    loop(s, 'scarf', [R @ hung(f, t, 0, 4) for t in np.linspace(0, 2 * math.pi, 27)], 10, 'scarf')
    s.group('end', k=2)
    s.limb('end', R @ v3(-rx * 0.45, -drop - 8, rz + 6), R @ v3(-rx * 0.56, -drop - 8 - 24 * small(f) ** 2, rz + 4), 8.5, 10.5, flat=0.55, near=R @ v3(0, 0, 1), part='end', rest=((0, 0, 0), 32))


def beanie(s, R, f):
    z = f['across'] / 33
    y = f['brow'] + 5 * z
    w = furred(s, R, f, y, 9.0 * z, 1)
    up = f['dome'][1][1] - y + 9 * z + f['tuft']
    s.group('hat', k=3)
    s.egg('hat', R @ v3(0, y, 0), (w - 1, up, w - 1), R, part='hat', rest=((0, 0, 0), (50, 46, 50)), cut=[((0, -1, 0), 0.0)])
    s.group('bob', k=2)
    s.egg('bob', R @ v3(0, y + up + 6 * z, 0), v3(13, 13, 13) * z, R, part='bob', rest=((0, 0, 0), (13, 13, 13)))


# --- trying them on ---------------------------------------------------------------------------------------------------------------------------
def loose(build, look, keep, hangs):
    """A hat with a part that hangs: that part is left off while the head is drawn into its shell."""
    def item(f):
        it = hat(build, look, keep)(f)
        return dict(it, low=without(it, hangs))
    return item


ITEMS = dict(
    hat=loose(beanie, HAT, ['brim', 'hat', 'bob'], ('bob',)), scarf=necklace(knitted, SCARF, ['scarf', 'end'], ('end',)),
    pirate_bandana=loose(bandana, PIRATE, ['cap', 'ends', 'knot'], ('ends', 'knot')), santa_hat=loose(santa, SANTA, ['brim', 'cone', 'bob'], ('bob',)), moon_nightcap=loose(nightcap, NIGHT, ['brim', 'cone', 'star'], ('star',)),
    devil_horns=hat(horns, HORNS, ['horn1', 'horn-1']), bee_antennae=hat(antennae, BEE, ['band', 'stalk1', 'stalk-1', 'ball1', 'ball-1']), rain_hat=hat(rainhat, RAIN, ['cap', 'brim']),
    bell_collar=necklace(bell, BELL, ['band', 'bell'], ('bell',)), heart_tag=necklace(heart, HEART, ['band', 'tag'], ('tag',)),
    lucky_charm=necklace(charm, CHARM, ['b%d' % i for i in range(26)] + ['coin'], ('coin',)), lei=necklace(lei, LEI, ['f%d' % i for i in range(LEIS)]),
    pearl_necklace=necklace(beads(24, 5.6, ['pearl']), PEARL, ['b%d' % i for i in range(24)]), bead_necklace=necklace(beads(20, 7.4, ['c0', 'c1', 'c2', 'c3', 'c4']), BEADS, ['b%d' % i for i in range(20)]),
    swim_ring=necklace(swim, SWIM, ['ring']), bubble_scarf=necklace(bubbles, BUBBLE, ['scarf']))
HEADS = ('pirate_bandana', 'santa_hat', 'moon_nightcap', 'devil_horns', 'bee_antennae', 'rain_hat')
NECKS = ('bell_collar', 'heart_tag', 'lucky_charm', 'lei', 'pearl_necklace', 'bead_necklace')
FOR = lambda sp: HEADS + NECKS + (('swim_ring',) if sp == 'duckling' else ('bubble_scarf',))


class Clothes(Wardrobe):
    def lay(self, name, sh, r, box, zoom, at=(0, 0)):
        it = self.items[name]
        if it['kind'] == 'neck':
            if not r.get('neck'):
                return None                                                      # drawn in, there is no neck to see
            if r.get('floor', True):                                        # what hangs too low lies on the floor under the front of the neck, it does not go through it
                layer = Image.new('RGBA', sh.size)
                super().lay(name, layer, r, box, zoom, at)
                low, s = 0.158 * (r['neck'][2] + self.reach) + 1.5, K.PX * zoom
                line = round(at[1] + (box[3] + low) * s)
                deep = (layer.getbbox() or (0, 0, 0, 0))[3] - line
                if deep > 0:                                                    # first it is pushed up under the chin, and only what is still too low is cut
                    x, y, *q = r['neck']
                    layer = Image.new('RGBA', sh.size)
                    super().lay(name, layer, dict(r, neck=[x, y + min(deep / s, 18), *q]), box, zoom, at)
                layer.paste((0, 0, 0, 0), (0, line, sh.width, sh.height))
                sh.alpha_composite(layer)
                return None
        elif it['kind'] == 'head' and r['head'][3] < self.inside:           # drawn into the shell: nothing of it can stick out of the shell
            if abs((r['head'][4] + 180) % 360 - 180) > 80:
                return None
            layer = Image.new('RGBA', sh.size)
            super().lay(name, layer, r, box, zoom, at)
            layer.putalpha(ImageChops.multiply(layer.getchannel('A'), sh.getchannel('A')))
            sh.alpha_composite(layer)
            return None
        return super().lay(name, sh, r, box, zoom, at)


def wardrobe(sp, names=None):
    f = FIT[sp]
    items = {n: {**W.ITEMS, **W2.ITEMS, **ITEMS}[n](f) for n in names or ITEMS}      # the otter chat's fit ours by the same numbers
    items.update({n + '-low': it['low'] for n, it in items.items() if 'low' in it})
    w = Clothes({**items, 'glasses': dict(kind='face', draw=spectacles(dict(skull=f['dome'][1], lens=f['lens'])))})
    w.floor, w.lows = f['floor'], {}
    w.tuft, w.reach, w.inside = f['tuft'], f['neck'][1] + 4, 0.86 * f['dome'][1][0]
    return w


def module(sp):
    return importlib.import_module(sp if sp.startswith('turtle_') else sp + '_clips')


WALL = ('climb', 'climb_slip', 'wall_on', 'wall_off')                              # there is no floor to lie on
AIR = ('held', 'pick_up', 'set_down', 'look_down', 'falling', 'flung', 'let_go', 'thrown', 'tumble', 'fly', 'take_off', 'fly_down', 'dragon_surf-a', 'dragon_ride-a')      # nor here: the game carries it


STANDS = ('devil_horns', 'bee_antennae')
THIN = ('bell_collar', 'heart_tag', 'lucky_charm', 'pearl_necklace', 'bead_necklace')


def lidded(mod, look, clip, k, r):
    """Is the top of its head under the edge of its shell? Then nothing that stands on it can show."""
    f = O.out_dir(mod, 'frames', look, clip, 'x3') + f'/{k:03d}-over.png'
    if not os.path.exists(f):
        return False
    im, s = Image.open(f).convert('RGBA'), K.PX * 3
    x = round((r['crown'][0] - r['box'][0]) * s)
    ys = [round((r['box'][3] - r['crown'][1] - up * r['head'][3]) * s) for up in (0, 0.12, 0.24)]                    # or just above it, where the hat is
    return any(0 <= x < im.width and 0 <= y < im.height and im.getpixel((x, y))[3] > 128 for y in ys)


def under(rs, y, loop):
    """Frame by frame, is the neck so low that nothing may hang from it? It hangs again only a little higher up, so it never flickers;
    and a clip starts as the rest before it ended (W.under gives a dip of a few drawings to its whole beginning)."""
    if loop:
        return W.under(rs, y, True)
    out, low = [], rs[0]['neck'][1] < y
    for r in rs:
        low = r['neck'][1] < y + (4 if low else 0)
        out.append(low)
    return out


def dressed(wd, clip, k, rs, box, zoom=3, wear=('scarf', 'glasses', 'hat'), look=None, mod=None):
    if clip not in wd.lows:
        ys = [dict(r, neck=r.get('neck') or [0, 999]) for r in rs]
        wd.lows[clip] = [False] * len(rs) if clip in WALL else under(ys, wd.floor, mod.CLIPS[clip].loop)
    if clip in WALL + AIR:
        rs = [dict(r, floor=False) for r in rs]
    r, low, look = rs[k], wd.lows[clip][k], look or list(mod.LOOKS)[0]
    hid = r['head'][3] < wd.inside or lidded(mod, look, clip, k, r)
    away = abs((r['head'][4] + 180) % 360 - 180) > 80
    names, last = [], []
    for n in wear:
        head = wd.items[n]['kind'] == 'head'
        if head and hid and away or not head and low and wd.tuft and n in THIN:                    # the shell hides it; or it is lost under a duckling asleep
            continue
        up = n in STANDS and r['head'][3] >= wd.inside and abs(r['head'][4]) < 60                                  # thin things that stand up: with the head in front of the shell, all of them is in front of it
        (last if up else names).append(n + '-low' if n + '-low' in wd.items and (hid if head else low) else n)
    sh = kitten_wear.dressed(wd, clip, k, rs, box, zoom, names, look, mod)
    for n in last:
        wd.lay(n, sh, r, box, zoom)
    return sh


BOX = lambda b, up=52: (b[0] - 34, b[1] - 6, b[2] + 34, b[3] + up)
# face on, a little to each side, as it walks, side on, from behind, asleep
VIEWS = dict(duckling=[('sit', 0), ('sit_and_look', 30), ('stand', 0), ('walk', 4), ('turn', 6), ('walk_34_away', 4), ('walk_away', 0), ('walk_away', 8), ('nap', 0)],
             turtle=[('sit', 0), ('sit_and_look', 30), ('stand', 0), ('walk', 4), ('turn', 20), ('walk_34_away', 4), ('walk_away', 0), ('walk_towards', 0), ('nap', 0)])


def picture(sp, wd, mod, clip, k, wear, up=52):
    rs = O.recs(mod, clip)
    k = min(k, len(rs) - 1)
    return W.half(dressed(wd, clip, k, rs, BOX(O.view([rs[k]], 3), up), wear=wear, mod=mod))


def main(what, sp, *args):
    mod, folder = module(sp), O.out_dir(module(sp))
    if what == 'turn':
        rows, names = [], args or FOR(sp)
        wd = wardrobe(sp, names)
        for n in names:
            with O.gate(quiet=True):
                rows.append((n.replace('_', ' '), [picture(sp, wd, mod, c, k, (n,)) for c, k in VIEWS[sp.split('_')[0]]]))
            print(n, flush=True)
        print(W.worn_sheet(rows, folder + ('/film/wardrobe-part.png' if args else '/wardrobe.png')))
    if what == 'worn':
        rows, wd = [], wardrobe(sp)
        for a in args[1:]:
            clip, wear, every = (a.split(':') + ['3'])[:3]
            with O.gate(quiet=True):
                rows.append((a, [picture(sp, wd, mod, clip, k, wear.split(',')) for k in range(0, len(O.recs(mod, clip)), int(every))]))
        print(W.worn_sheet(rows, args[0], 1800))
    if what == 'all':
        wear = tuple(args[1].split(',')) if len(args) > 1 else ('scarf', 'glasses', 'hat')
        names, wd, page, rows = list(mod.CLIPS), wardrobe(sp, [w for w in wear if w != 'glasses']), 0, []
        for i, n in enumerate(names):
            ks = sorted({round(k) for k in np.linspace(0, len(O.recs(mod, n)) - 1, 9)})
            with O.gate(quiet=True):
                rows.append((n, [picture(sp, wd, mod, n, k, wear, 40) for k in ks]))
            if len(rows) == 15 or i == len(names) - 1:
                page, rows = page + 1, print(W.worn_sheet(rows, f'{args[0]}/{sp}-worn-{page + 1}.png', 1500), flush=True) or []
    if what == 'fits':
        for clip in mod.CLIPS:
            rs = O.recs(mod, clip)
            ys = [r['neck'][1] for r in rs if r.get('neck')]
            print(f"{clip:22} neck {min(ys, default=0):5.0f} to {max(ys, default=0):4.0f}, none in {len(rs) - len(ys)} of {len(rs)}")


if __name__ == '__main__':
    main(*sys.argv[1:])
