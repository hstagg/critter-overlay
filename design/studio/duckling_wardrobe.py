"""The duckling and turtle chat's share of the clothes that must be seen from every side: six hats and nine things round a neck. Built like
ottsq_wardrobe.py, whose tools and FIT tables it uses (that file says what each number is); another animal needs only its own FIT.

    python design/studio/duckling_wardrobe.py turn duckling|turtle|turtle_hatchling [item ...]     each item at nine turns of the head -> out/<species>/wardrobe.png
    python design/studio/duckling_wardrobe.py worn <species> OUT.png clip:item,item[:every] ...
    python design/studio/duckling_wardrobe.py all <species> OUT_FOLDER [item,item]                  every clip in these things, nine pictures of each
    python design/studio/duckling_wardrobe.py fits <species> [item ...]                             where a thing goes through the floor, measured

Colours and places are today's drawings' (godot/art/wear).
"""
import functools
import hashlib
import importlib
import math
from functools import partial
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw

import kit as K
import duckling_puddle
import flat_wardrobe as F
import kit_out as O
from duckling_forms import ramp
import ottsq_wardrobe as W
import ottsq_wardrobe2 as W2
from kit import rot, unit, v3
from kit_export import HAT as HATS, ON, TOP, UNDER
from kit_wear import seen
from kitten_wear import HAT, SCARF
from duckling_wear import glasses as spectacles
from ottsq_wardrobe import disc, hat, loop, on, ring, star
from turtle_model import DARK, DOME, DOOR, RIM_TOP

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
    return {n: v if n in ('head', 'tall', 'trunk', 'blade', 'jest', 'strap') else grow(v) for n, v in f.items()}


DUCK, TURTLE = (72.0, 72.0, 72.0), (52.0, 47.8, 51.0)
FIT = dict(
    duckling=dict(head=skull(DUCK), dome=((0, 0, 0), DUCK), side=72.0, ear=-4.0, brow=33.0, perch=66.0, across=33.0, crown=72.0, neck=(41, 38, 4), chest=(38, 34, 34), trunk=[((0, -26, 0), (37, 34, 34)), ((0, -52, -20), (47, 40, 47))], tuft=20, blade=0.64, strap=(44, 40, 62), jest=1.26, tall=1.0, floor=31, face=(58, 50), hood=(86, 84, 82), lens=24.5),
    turtle=dict(head=skull(TURTLE), dome=((0, 0, 0), TURTLE), side=52.0, ear=-2.0, brow=23.0, perch=43.0, across=27.0, crown=47.8, neck=(31, 28, 4), chest=(26, 26, 25), trunk=[((0, -22, -6), (25, 26, 23))], tuft=0, blade=0.50, strap=(29, 27, 34), jest=1.20, tall=0.92, floor=14, face=(46, 36), hood=(63, 58, 60), lens=17.5))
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


def sweatband(s, R, f):
    """All round the head, above the eyes and lower behind: the flat drawing was a bar with two ends."""
    (cx, cy, cz), r = f['dome']
    m = r[0] / 60
    s.group('band', k=1)
    way, r = unit(v3(0, 1, -0.16)), v3(r) + v3(2.6, 2.6, 2.6 if f['tuft'] else -0.6) * m
    y = float(way @ v3(0, f['brow'] - cy, r[2] * 0.8)) + 3 * m
    s.egg('band', R @ v3(cx, cy, cz), r, R, part='band', rest=((0, 0, 0), (1, 1, 1)), cut=[(way, y + 17 * m, 3.0), (-way, -y, 3.0)])


def tiara(s, R, f):
    """A crown that goes on round to the ears, lower and lower: one across the brow alone was a scrap from the side."""
    import pu_wardrobe as P
    y, m = f['brow'] + 13, f['dome'][1][0] / 60
    rx, rz, z = P.about(f, y, 1.0)
    at = lambda q, up=0.0, out=0.0: v3((rx + out) * math.sin(q), y + up + 3 * (1 - math.cos(q)), z + (rz + out) * math.cos(q))
    s.group('points', k=1.5)
    for q, up in zip(np.radians([-102, -77, -52, -26, 0, 26, 52, 77, 102]), (9, 13, 17, 21, 29, 21, 17, 13, 9)):
        s.limb('points', R @ at(q), R @ at(q, up * m, 2), 10.5 * m, 1.6, flat=0.3, near=R @ v3(math.sin(q), 0, math.cos(q)), part='tiara')
    loop(s, 'points', [R @ at(q) for q in np.radians(np.linspace(-112, 112, 23))], 3.6 * m, 'tiara')
    for i, (q, up, big) in enumerate(((0, 9, 5.4), (-52, 4, 3.8), (52, 4, 3.8))):
        s.group('gem%d' % i, k=1)
        s.egg('gem%d' % i, R @ at(math.radians(q), up * m, 4.5), (big * m, big * m, big * 0.8 * m), R, part='gem' if i else 'heart')


def visor(s, R, f, far=1.0):
    """The panda chat's, with a peak long enough to be seen on a head as round as these."""
    import pu_wardrobe as P
    if far == 1:
        P.visor(s, R, dict(f, hair=f.get('hair', 0)))
        del s.groups['peak']
    else:                                                                        # on a turtle's round head the ends of a band of pieces stuck out: this one is the head itself, a little bigger, between two cuts
        (cx, cy, cz), r = f['dome']
        way, r = unit(v3(0, 1, -0.10)), v3(r) + v3(2.0, 2.0, 2.0)
        low = float(way @ v3(0, f['brow'] + 5 - cy, r[2] * 0.8))
        s.group('band', k=1)
        s.egg('band', R @ v3(cx, cy, cz), r, R, part='band', rest=((0, 0, 0), (1, 1, 1)), cut=[(way, low + 9.5 * r[0] / 60, 2.0), (-way, -low, 2.0)])
    y, m = f['brow'] + 9, f['dome'][1][0] / 60
    rx, rz, z = P.about(f, y, 1.5)
    q = v3(rx * 0.72 * (1 + 0.25 * (far - 1)), 5.0 * m, 34 * m * far)                  # `far`: a turtle's is longer, or from the side it was a bar on a green head
    s.group('peak', k=2)
    s.egg('peak', R @ v3(0, y + (1 if far == 1 else 4), z + rz * 0.80), q, R @ rot(0, -28), part='peak', rest=((0, 0, 0), q), cut=[((0, 0, -1), 0.0)])


def stripe(f):
    """The blue line round the middle of it."""
    (_, cy, _), r = f['dome']
    m = r[0] / 60
    way, r = unit(v3(0, 1, -0.16)), v3(r) + v3(2.6, 2.6, 2.6 if f['tuft'] else -0.6) * m
    y = float(way @ v3(0, f['brow'] - cy, r[2] * 0.8)) + 3 * m
    return lambda q: np.abs((q * r) @ way - y - 8.5 * m) < 2.6 * m


def globe(f):
    """How big the astronaut's glass is: close round the head, and on a duckling with room above for the tuft (Clothes.place puts it that much higher)."""
    return max(f['dome'][1][:2]) + (19 if f['tuft'] else 13)


UP = 14                                                                         # the duckling's globe: how much higher than its head


def glass(f, shine):
    """W2.glass in two: the globe itself, clear where the head is, and what lies on the head in it. From the side a turtle's globe goes behind the turtle,
    so that it comes out of the shell; its shine stays on the head."""
    G, inner = globe(f), 0.97 * min(f['dome'][1][:2])

    def picture(zoom):
        s, m = K.PX * zoom, 3
        half = math.ceil((G + 4) * s)
        big = Image.new('RGBA', (2 * half * m, 2 * half * m))
        d, c, box = ImageDraw.Draw(big), half * m, lambda q: [half * m - q * s * m, half * m - q * s * m, half * m + q * s * m, half * m + q * s * m]
        if shine:
            d.ellipse(box(inner), fill=(221, 238, 255, 44))
            d.arc(box(0.74 * inner), 206, 262, fill=(255, 255, 255, 215), width=round(6 * s * m))
        else:
            d.ellipse(box(G), fill=(221, 238, 255, 60), outline=(107, 74, 58, 255), width=round(4 * s * m))
            if f['tuft']:
                d.ellipse([v + (UP * s * m if i % 2 else 0) for i, v in enumerate(box(inner))], fill=(0, 0, 0, 0))
            else:
                d.ellipse(box(inner), fill=(0, 0, 0, 0))
        return big.resize((2 * half, 2 * half), Image.LANCZOS), -half / s, half / s
    return dict(kind='globe', picture=picture, up=0 if shine or not f['tuft'] else UP)


def rim(s, R, f):
    """The ring of the astronaut's helmet, on the glass itself where the neck goes in."""
    G = globe(f)
    wide, low = (0.52, 0.85) if f['tuft'] else (0.66, 0.75)                       # a duckling's body is so small that a ring as wide as the turtles' was a hoop round it
    s.group('collar', k=2)
    you = R[2]                                                                   # the way to who looks. On a turtle only the near half shows, from one side of the globe to the other: the rest is in the shell
    mid, half = math.atan2(you[2], you[0]), math.pi if f['tuft'] else math.pi / 2 + 0.06 + 1.5 * float(ramp(abs(you[1]), 0.55, 0.9))
    loop(s, 'collar', [R @ v3(G * wide * math.cos(a), -G * low, G * wide * math.sin(a)) for a in np.linspace(mid - half, mid + half, 41 if f['tuft'] else 25)], 8, 'collar')
    s.group('inside', k=1)
    s.limb('inside', R @ v3(0, -G * 0.2, 0), R @ v3(0, -G * 1.6, 0), f['neck'][1] - 2, f['neck'][1] - 2, part='inside')      # its far side is behind the neck
    s.group('button', k=1)
    seen_ = R[2] @ v3(0.30, 0, 0.59) > 0                                         # round the far side it is hidden in the ring
    s.egg('button', R @ v3(G * wide * 0.45, -G * low, G * wide * 0.89 + 7) if seen_ else R @ v3(0, -G * low, G * wide), (5.5, 5.5, 4.5) if seen_ else (1.0, 1.0, 1.0), R, part='button')


def banded(f):
    return dict(hat(sweatband, K.Look('#FFFFFF', {}, [('#7FBCF5', ('band',), stripe(f))]), ['band'])(f))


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


TIPS = 18, 36, 54, 70                                                                  # degrees: how far a thing round a turtle's neck tips as the neck comes out
BACK = (34, 0.62), (56, 0.72), (78, 0.72), (78, 0.86)                                    # then degrees, and of its head's size: the same thing on its way to the back of a head that is still close to the shell, and round it


def tipped(it, hangs, deg, f, small_=1.0, wide=1.0, up=38):
    """The same thing round a neck that comes out forwards: its ring tipped, front down and back up, till it goes round the neck, and what hangs from it
    still hanging straight down. `wide`: so much bigger round, to go round the back of a head that is still close to the shell. `up`: how far round to the side you see it hangs then, in degrees."""
    rx, rz, drop = f['neck']

    def scene(R):
        s, keep = it['scene'](R)
        c, Q = R @ v3(0, -drop - 4, 0), R @ rot(0, -deg) @ R.T
        front = R @ v3(0, -drop - 9, rz + 4)
        to = Q @ (front - c) * wide
        bow = 'bow' in hangs and deg >= TIPS[-1]                                 # round a neck far out: in front it was edge on, and half under the shell
        if wide > 1 or bow:                                                      # a little to the side you see, or it was under the chin and in the floor
            axis, long = unit(Q @ R[:, 1]), np.linalg.norm(to)
            here = v3(0, 0, 1) - axis * axis[2]
            to = 1.1 * long * unit(unit(to) * math.cos(math.radians(up)) + unit(here) * math.sin(math.radians(up))) if np.linalg.norm(here) > 0.3 else to
        move = c + to - front
        yaw = math.degrees(math.atan2(R[0, 2], R[2, 2]))                          # side on, what hangs turns to you, or a heart was a sliver
        Y = rot(-math.copysign(max(0.0, abs(yaw) - (8 if bow else 25)), yaw)) if abs(yaw) < 115 else np.eye(3)
        for n in keep:
            if n not in hangs and deg < TIPS[-1] and wide == 1:                               # under the chin only the front half of it is in sight: the rest is in the shell
                s.groups[n].forms = [q for q in s.groups[n].forms if (q.c - c) @ R[:, 2] > -6]
            for q in s.groups[n].forms:
                if n in hangs:
                    q.c, q.R = front + Y @ (q.c - front), Y @ q.R
                    if small_ != 1:                                             # the little one's chin is close to the floor
                        q.c, q.r, q.L, q.ra, q.rb = front + (q.c - front) * small_, *(getattr(q, w, 0) * small_ for w in ('r', 'L', 'ra', 'rb'))
                    q.c = q.c + move
                else:
                    q.c, q.R = c + Q @ (q.c - c) * wide, Q @ q.R
                    if wide > 1:
                        for w in ('r', 'L', 'ra', 'rb'):
                            if hasattr(q, w):
                                setattr(q, w, getattr(q, w) * wide)
        for n in [n for n in s.groups if n not in keep]:                        # what it was drawn round
            del s.groups[n]
        along = Q @ R[:, 1]
        if not set(keep) - set(hangs):                             # a bow by itself lay on the shell: it needs something round the head to be tied to
            s.group('cord', k=1)
            loop(s, 'cord', [c + Q @ R @ v3(rx * wide * math.cos(a), 0, (rz + 2) * wide * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 33)], 4.0, 'knot')
            keep = [*keep, 'cord']
        s.group('trunk', k=2)
        s.limb('trunk', c - along * 70, c + along * 45, rz * wide - 3, rz * wide - 3, part='trunk')
        return s, keep
    return dict(it, scene=scene)


def swung(it, hangs, f):
    """What hangs from it a little round to the side you see, and turned to you: straight in front, a duckling's cheek and foot hid it from the side."""
    def scene(R):
        s, keep = it['scene'](R)
        yaw = math.degrees(math.atan2(R[0, 2], R[2, 2]))
        by = -math.copysign(float(ramp(abs(yaw), 20, 70) * (1 - ramp(abs(yaw), 115, 150))), yaw)
        front, c = R @ v3(0, -f['neck'][2], f['neck'][1] + 4), R @ v3(0, -f['neck'][2], 0)
        T, Y = R @ rot(48 * by) @ R.T, rot(20 * by)
        to = c + T @ (front - c)
        for n in hangs:
            for q in s.groups[n].forms:
                q.c, q.R = to + Y @ T @ (q.c - front), Y @ T @ q.R
        return s, keep
    return dict(it, scene=scene)


def without(it, hangs):
    """The same thing with nothing hanging from it, and no gap where that was in front."""
    def scene(R):
        s, keep = it['scene'](R)
        for g in hangs:
            del s.groups[g]
        return s, [g for g in keep if g not in hangs]
    return dict(it, scene=scene)


def on_string(f, a, out=2.0, low=7.0):
    """The place at angle a (90 in front) on a string round the neck, lying lower in front; up under the back of a head that has no neck."""
    rx, rz, drop = f['neck']
    return v3((rx + out) * math.cos(a), -drop - 4 - low * max(0.0, math.sin(a)) ** 2 + 0.5 * f['tuft'] * max(0.0, -math.sin(a)), (rz + out + 2) * math.sin(a))


small = lambda f: min(1.0, f['neck'][0] / 41)                                      # a turtle's neck is near the ground: what hangs from it is smaller


def collar(s, R, f, part='band', thick=6.4):
    s.group('band', k=0.6)
    pts = [R @ on_string(f, a, 0, 5) for a in np.linspace(0, 2 * math.pi, 27)]
    loop(s, 'band', pts, thick, part)
    return on_string(f, math.pi / 2, 0, 5) + v3(0, 0, thick)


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
        s.egg('b%d' % i, R @ on_string(f, 2 * math.pi * (i + 0.5) / n, 3, 11 * z), (3.3, 3.3, 3.3), R, part='bead')
    p = on_string(f, math.pi / 2, 3, 11 * z)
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
        p = on_string(f, a, 5, 7)
        flower(s, 'f%d' % i, R @ p, R @ K.aim(v3(0, 1, 0), v3(math.cos(a), 0.10, math.sin(a))), 0.285 * f['neck'][0] + 1.3, 'p%d' % (i % 4))


LEI = K.Look('#F7A8C4', {'p0': '#F7A8C4', 'p1': '#FFFFFF', 'p2': '#C8A8FF', 'p3': '#F59A4A', 'mid': '#FFD84D'})


def beads(n, size, parts):
    def build(s, R, f):
        for i in range(n):
            s.group('b%d' % i, k=0.5)
            s.egg('b%d' % i, R @ on_string(f, 2 * math.pi * (i + 0.5) / n, 3, 9), (size,) * 3, R, part=parts[i % len(parts)], rest=((0, 0, 0), (size,) * 3))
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
    pts = [R @ (on_string(f, t, 1, 4)) for t in a]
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
    loop(s, 'scarf', [R @ on_string(f, t, 0, 4) for t in np.linspace(0, 2 * math.pi, 27)], 10, 'scarf')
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
        return dict(it, low=without(it, hangs), small={q: hat(partial(build, size=v), look, keep)(f) for q, v in SMALL.items() if build is jester})
    return item


SMALL = {'-1': 0.20, '-2': 0.40, '-3': 0.60, '-4': 0.80}                        # just out of the shell, and on the way in: the horns come up, they are not there all at once


# --- the otter and squirrel chat's three, cut for these two bodies ------------------------------------------------------------------------------
def jester(s, R, f, size=1.0):
    """Theirs, on a head as round as a ball: as wide as the head is where its rim goes, so the rim lies on it and not in it."""
    c, r = f['dome']
    f = dict(f, dome=(c, (r[0] * f['jest'], r[1], r[2] * f['jest'] / 1.06)))
    W2.jester(s, R, f)
    if size < 1:
        t, z = c[1] + f['dome'][1][1], c[2]
        for g, way in dict(left=((-10, -12), (-28, 7), (-48, 11), (-65, 1), (-74, -15)), right=((10, -12), (28, 7), (48, 11), (65, 1), (74, -15)), mid=((0, -14), (0, 8), (2, 24), (0, 40))).items():
            pts = [v3(x, t + y, z + (2 if g == 'mid' else 0)) for x, y in way]
            pts = [pts[0] + (p - pts[0]) * size for p in pts]
            del s.groups[g], s.groups['bell' + g]
            s.group(g, k=5)
            W2.chain(s, g, R, [tuple(p) for p in pts], 19 * (0.55 + 0.45 * size), 5, g)
            s.group('bell' + g, k=1)
            s.egg('bell' + g, R @ (pts[-1] + v3(0, 7 if g == 'mid' else -5, 0)), (8.5 * (0.5 + 0.5 * size),) * 3, R, part='bell')
    del s.groups['cap']                                                         # its edge behind hung out below the rim
    W2.dome(s, R, f, grow=(0.80, 8, 0.86), tilt=-0.10, up=7, part='green')


def sword(s, R, f):
    """Theirs, smaller, on a strap that goes round this body: ours stands out further behind the neck than in front."""
    W2.sword(0)(s, R, dict(f, blade=0.80 * f.get('blade', 0.92)))
    del s.groups['strap']
    s.group('strap', k=1)
    w, front, back = f['strap']
    loop(s, 'strap', [R @ v3(w * math.cos(q), -f['neck'][2] - 14 + 13 * math.cos(q), (front - back) / 2 + (front + back) / 2 * math.sin(q)) for q in np.linspace(0.09 * math.pi, 1.10 * math.pi, 18)], 2.6, 'strap')      # over the chest only: all the way round, it was a noose on the wing


def laid_sword(s, R, f):
    """Asleep it lies across in front of it: at its side only the end of a blade came out under the chin."""
    sword(s, R, f)
    del s.groups['strap']
    Z, a, b = rot(0, 0, 76), v3(-f['chest'][0] - 15, -13, 2), v3(-34, -30, 52)
    for n in ('blade', 'grip', 'pommel', 'guard'):
        for q in s.groups[n].forms:
            q.c, q.R = R @ (Z @ (R.T @ q.c - a) + b), R @ Z @ R.T @ q.R


def back_sword(s, R, f):
    """From behind: slung across its back, on a strap from one shoulder to under the other wing."""
    sword(s, R, f)
    s.groups['strap'].forms = []
    c, r = (0, -40, -18), (49, 46, 52)
    n = unit(v3(0.40, 0.92, 0))
    u, w = unit(np.cross(n, v3(0, 0, 1))), v3(0, 0, 1)
    loop(s, 'strap', [R @ (v3(c) + (u * math.cos(q) + w * math.sin(q)) * v3(r) * 1.03) for q in np.linspace(math.pi, 2 * math.pi, 25)], 3.4, 'strap')


CROWN = dict(tricorn=('cap', 'felt'), cowboy_hat=('crown', 'crown'), viking_helmet=('cap', 'cap'), rain_hat=('cap', 'cap'), pirate_bandana=('cap', 'cap'))


def roomy(it, f, group, part):
    """A hat with a crown high enough for the tuft inside: its tips stood out of the top of every low one."""
    (cx, cy, cz), r = f['dome']

    def scene(R, first=it['scene']):
        s, keep = first(R)
        q = v3((0.80 if part == 'cap' and 'ends' in s.groups else 0.66) * r[0], 0.45 * r[1] + 34, 0.62 * r[2])
        s.egg(group, R @ v3(cx, cy + 0.55 * r[1], cz - 4), q, R, part=part, rest=((0, 0.55 * r[1], -4), q))
        s.groups[group].k = max(s.groups[group].k, 8)
        return s, keep
    return dict(it, scene=scene, **({'low': roomy(it['low'], f, group, part)} if 'low' in it else {}))


def crested(it, f):
    """The knight's crest ends where the helmet does: it hung on down a round bare head."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        g = s.groups['plume']
        g.forms = [q for q in g.forms if (q.c + q.R[:, 1] * q.L) @ R[:, 1] > f['brow'] - 8]
        return s, keep
    return dict(it, scene=scene)


def low_bow(s, R, f):
    """The duckling's sits lower: under so big a head only the bottom half of it showed."""
    rx, rz, drop = f['neck']
    W.bow_tie(s, R, dict(f, neck=(rx, rz + 2, drop + 11)))
    s.group('cord', k=1)
    loop(s, 'cord', ring(R, rx + 1, -drop - 6, rz + 2, 0, 12), 3.6, 'knot')


def slim_tie(build, s, R, f):
    """A turtle's tie: its band thin, or the tie on it was lost."""
    build(s, R, f)
    for q in s.groups['collar'].forms:
        for w in ('r', 'ra', 'rb'):
            if hasattr(q, w):
                setattr(q, w, getattr(q, w) * 0.62)


def short_tie(s, R, f):
    """The baby turtle's: its knot out in front of its chin, and short, or all that showed was the tip."""
    import pu_wardrobe as P
    rx, rz, drop = f['neck']
    P.necktie(s, R, dict(f, neck=(rx, rz + 12, drop - 1)))
    del s.groups['blade']
    a, F = R @ v3(0, -drop - 8, rz + 18), R @ v3(0, 0, 1)
    d = unit(0.4 * (R @ v3(0, -1, 0)) + 0.6 * v3(0, -1, 0))
    s.group('blade', k=1)
    s.limb('blade', a + d * 4, a + d * 10, 4.5, 7.5, flat=0.42, near=F, part='blade', rest=((0, 0, 0), 6))
    s.limb('blade', a + d * 10, a + d * 19, 7.5, 1.5, flat=0.42, near=F, part='blade', rest=((0, -6, 0), 9))


def drape(s, R, centre, r, front, hem, at=(0, 0, 0), k=6):
    """Cloth over a round thing: an egg round it, open in front of `front` and below `hem`, each a (way, how far) from its middle."""
    s.egg('cape', R @ (v3(centre) + v3(at)), r, R, part='cape', rest=((0, 0, 0), r), cut=[(unit(v3(w)), d, 3.0) for w, d in (front, hem)])


def duck_cape(s, R, f, up=15.0):
    """Over its back and its folded wings, from the neck to the tail, open down the front."""
    rx, rz, drop = f['neck']
    s.group('cape', k=16)
    front = lambda d: ((0, 0.12, 1), d)
    s.egg('trunk', R @ v3(0, -90, 4), (42, 26, 34), R)                          # its legs: the hem behind them went across in front of them
    drape(s, R, (0, -42, -4), (46, 38, 44), front(6), ((0, -1, 0), 20 - up))
    drape(s, R, (0, -56, -18), (58, 50, 57), front(20), ((0, -1, -0.30), 25 - up))
    for x in np.linspace(-1, 1, 7):                                             # the folds stand out at the hem
        a = math.radians(74 * x)
        out = v3(math.sin(a), 0, -math.cos(a))
        s.limb('cape', R @ (v3(0, -44, -14) + out * v3(48, 0, 46)), R @ (v3(0, -76 + up + 7 * abs(x), -22) + out * v3(58, 0, 52)), 5, 8, part='fold')
    s.group('collar', k=1)
    loop(s, 'collar', ring(R, rx + 1, -drop, rz + 1, 0, 5), 5.4, 'collar')
    p = v3(0, -drop - 20, rz + 5)                                               # its clasp hangs clear of the chin, on two ties: without them the cape was two blue slabs
    for sd in (-1, 1):
        s.limb('collar', R @ v3(sd * (rx + 2), -drop - 6, rz * 0.45), R @ (p + v3(sd * 5, 2, 0)), 4.6, 3.6, part='collar')
    s.group('pin', k=1)
    s.egg('pin', R @ p, (13, 13, 4), R, part='pin', rest=((0, 0, 0), (13, 13, 4)))


def on_folds(q):
    """Stars all over the cloth, whichever way it hangs: by the way round it and how high."""
    out, a, y = np.zeros(len(q), bool), np.degrees(np.arctan2(q[:, 0], -q[:, 2])), q[:, 1]
    size = np.hypot(q[:, 0], q[:, 2])
    for i, (b, h) in enumerate(((-78, 6), (-52, 34), (-44, -14), (-18, 12), (-2, 46), (12, -20), (30, 22), (56, -8), (74, 28))):
        out |= star(np.stack([np.radians(a - b) * size * 1.2, (y - h) * 1.2, np.ones(len(q))], 1))
    return out


def on_shell(q):
    """The turtles': stars in rows round the dome, some of them where they are seen from in front."""
    out, a = np.zeros(len(q), bool), np.degrees(np.arctan2(q[:, 0], -q[:, 2]))
    size, y = np.hypot(q[:, 0], q[:, 2]), q[:, 1]
    for b, h in ((-150, 78), (-118, 60), (-84, 82), (-62, 50), (-30, 74), (0, 48), (30, 80), (62, 50), (84, 82), (118, 60), (150, 78), (180, 94), (-100, 38), (100, 38)):
        d = np.radians((a - b + 180) % 360 - 180)
        out |= star(np.stack([d * size * 1.05, (y - h) * 1.05, np.ones(len(q))], 1))
    return out


CAPE = K.Look('#4B4C9A', {'collar': '#E9E4F7', 'pin': '#FFD45C'}, [('#FFF0C2', ('cape',), on_folds), ('#E9E4F7', ('pin',), W2.PIN)])


EDGE = 84.0                                                                      # how far forward it comes: at 40 only its white edge showed from in front, a band over the shell


SLOPE, HEM = 0.24, 30.0                                                           # how its hem rises towards the front, and how high it is at the sides


def shell_cape(z):
    """The turtle's goes over its house, which it never takes off: pinned over the doorway, short at the sides, down to the rim behind. It is hung by
    the middle of the dome, so it stays on the shell whether its head is in or out. z: how big the shell is."""
    def item(f):
        def scene(R):
            s = K.Scene()
            s.group('shell', k=2)
            s.egg('shell', v3(0, 0, 0), DOME * z, R, part='shell', cut=[(v3(0, -1, 0), 0.0, 2.0)])
            s.egg('shell', R @ (v3(0, -9, 0) * z), v3(113, 13, 111) * z, R, part='shell')
            r, q = (DOME + 6.0) * z, []
            s.group('cape', k=3)
            drape(s, R, (0, 0, 0), r, ((0, 0.34, 1), EDGE * z), ((0, -1, SLOPE), -HEM * z))
            for a in np.linspace(-118, 118, 41):                                # the hem, in waves, where the cloth ends
                w, y = math.radians(a), 0.0
                for _ in range(12):                                             # the place on the dome that is also on the cut
                    c = math.sqrt(max(0.0, 1 - (y / r[1]) ** 2))
                    y = HEM * z * math.hypot(1, SLOPE) - SLOPE * math.cos(w) * r[2] * c
                    y = max(y, 2.0)
                q.append(v3(math.sin(w) * r[0] * c, y, -math.cos(w) * r[2] * c) * (1 + 0.018 * math.cos(math.radians(a * 9))))
            q = [p for p in q if unit(v3(0, 0.34, 1)) @ p < EDGE * z]
            for a, b in zip(q, q[1:]):
                s.limb('cape', R @ a, R @ b, 5.5 * z, 5.5 * z, part='hem')
            s.group('collar', k=1)                                              # the edge over the doorway
            n, up = unit(v3(0, 0.34, 1)), unit(v3(0, 1, -0.34))
            d, arc = EDGE * z, []
            for a in np.linspace(-90, 90, 41):
                way = v3(math.sin(math.radians(a)), 0, 0) + up * math.cos(math.radians(a))
                A, B, C = ((way / r) ** 2).sum(), (way * n * d / r ** 2).sum(), ((n * d / r) ** 2).sum() - 1
                p = n * d + way * (-B + math.sqrt(B * B - A * C)) / A
                if -p[1] + SLOPE * p[2] < -HEM * z * math.hypot(1, SLOPE):
                    arc.append(p)
            for a, b in zip(arc, arc[1:]):
                s.limb('collar', R @ a, R @ b, 5.6 * z, 5.6 * z, part='collar')
            s.group('pin', k=1)
            p = n * d + up * (np.linalg.norm(arc[len(arc) // 2] - n * d) + 1)
            L = R @ rot(0, -42)
            s.egg('pin', R @ p + L @ v3(0, 0, 5 * z), v3(13, 13, 4) * z, L, part='pin', rest=((0, 0, 0), (13, 13, 4)))
            return s, ['cape', 'collar', 'pin']
        return dict(kind='neck', scene=scene, look=K.Look('#4B4C9A', {'collar': '#6A6BC0', 'hem': '#6A6BC0', 'pin': '#FFD45C'}, [('#FFF0C2', ('cape',), on_shell), ('#E9E4F7', ('pin',), W2.PIN)]),
                    anchor=(0, 0, 0), tall=f['tall'], shell=v3(0, RIM_TOP - 30, -100) * z)
    return item


def shell_sword(z):
    """The turtle's is slung on the side of its house, hilt forward, on a strap over the top: under its chin there was no room to see it."""
    def item(f):
        def scene(R):
            s = K.Scene()
            s.group('shell', k=2)
            s.egg('shell', v3(0, 0, 0), DOME * z, R, part='shell', cut=[(v3(0, -1, 0), 0.0, 2.0)])
            s.egg('shell', R @ (v3(0, -9, 0) * z), v3(113, 13, 111) * z, R, part='shell')
            way = unit(v3(-0.80, 0.56, 0.04 if z == 1 else -0.34))                    # on the little one further back, clear of its big head
            on_it = lambda w: w / np.linalg.norm(w / DOME)                       # the dome's skin that way
            n = unit(on_it(way) / DOME ** 2)
            u = unit(v3(0, -0.30, -0.95) - n * (n @ v3(0, -0.30, -0.95)))        # from the hilt to the point
            m, across = 1.12, np.cross(n, u)
            a = on_it(way) + n * 9 - u * 40 * m
            at = lambda v: R @ (v * z)
            side = R @ n
            s.group('strap', k=1)
            arc = [on_it(unit(v3(math.sin(q), math.cos(q), 0.02))) * 1.025 for q in np.linspace(-1.62, 1.62, 47)]
            for p, q in zip(arc, arc[1:]):
                s.limb('strap', at(p), at(q), 5.2 * z, 5.2 * z, part='strap')
            r = 9.5 * m
            s.group('blade', k=1)
            s.limb('blade', at(a + u * 22 * m), at(a + u * 68 * m), r * z, r * z, flat=0.6, near=side, part='blade', rest=((0, 0, 0), 80))
            s.limb('blade', at(a + u * 68 * m), at(a + u * 86 * m), r * z, 2 * z, flat=0.6, near=side, part='blade', rest=((0, 0, 0), 80))
            s.group('grip', k=1)
            s.limb('grip', at(a - u * 2 * m), at(a + u * 17 * m), 6 * m * z, 6 * m * z, part='grip', rest=((0, 0, 0), 19))
            s.group('pommel', k=1)
            s.egg('pommel', at(a - u * 7 * m), v3(7.5, 7.5, 7.5) * m * z, R, part='pommel')
            s.group('guard', k=2)
            s.limb('guard', at(a + u * 19 * m - across * 18 * m), at(a + u * 19 * m + across * 18 * m), 6 * m * z, 6 * m * z, part='guard')
            return s, W2.BLADE
        return dict(kind='neck', scene=scene, look=W2.SWORD, anchor=(0, 0, 0), tall=f['tall'], shell=v3(0, RIM_TOP - 30, -100) * z)
    return item


OURS = {'star_cape': necklace(duck_cape, CAPE, ['cape', 'collar', 'pin']), 'toy_sword': necklace(sword, W2.SWORD, W2.BLADE), 'jester_hat': loose(jester, W2.JESTER, ['cap', 'rim', 'left', 'right', 'mid', 'bellleft', 'bellright', 'bellmid'], ('left', 'right', 'mid', 'bellleft', 'bellright', 'bellmid'))}
def borrowed(f):
    """The other chats' things, from our own numbers. What goes round a neck lies on our bodies, not on theirs."""
    import pu_wardrobe as P
    import rabhog_wardrobe as H
    f = dict(f, hair=0.0, flat=0.74 * f['hood'][2])
    return {**{n: P.ITEMS[n](f) for n in ('visor', 'headphones', 'alice_band', 'tiara')}, **{n: H.ITEMS[n](f) for n in ('dino_hood', 'bear_hood', 'flower_bonnet')},
            'bandana': necklace(P.bandana, P.CLOTH, ['ring', 'point', 'ends'], ('point',))(f), 'necktie': necklace(P.necktie, P.TIE, ['collar', 'blade', 'knot'], ('blade',))(f)}


SHELLS = dict(turtle=1.0, turtle_sprout=1.0, turtle_hatchling=0.84)
BORROWED = ('visor', 'headphones', 'alice_band', 'tiara', 'dino_hood', 'bear_hood', 'flower_bonnet', 'bandana', 'necktie')
ART = dict(duckling='duckling', turtle='turtle', turtle_sprout='turtle', turtle_hatchling='turtle')         # whose flat drawings it wears (flat_wardrobe.py)
FINE = ('star_cape', 'toy_sword', 'toy_sword-far', 'toy_sword-bare', 'toy_sword-back')                                               # far from where they hang, so each picture is only 5 degrees from the next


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


def turned(r, v):
    """A place that goes round with a part of the record: v from its middle."""
    *at, size, yaw, pitch, tilt = r
    return v3(at) + (rot(yaw, pitch, tilt) @ v3(v))


def doorway(yaw, pitch, door):
    """The edge of the doorway as it looks from the middle of a dome turned that way, down to its sill."""
    out, (mid, wide, high) = [], door
    for x, y in [(wide, -RIM_TOP), *((wide * math.cos(q), mid + high * math.sin(q) - RIM_TOP) for q in np.linspace(0, math.pi, 25)), (-wide, -RIM_TOP)]:
        z = DOME[2] * math.sqrt(max(0.0, 1 - (x / DOME[0]) ** 2 - (max(0.0, y) / DOME[1]) ** 2))
        out.append((rot(yaw, pitch) @ v3(x, y, z))[:2])
    return out


def barefaced(it):
    """A helmet without its cheeks: in the shell they came down over the paws."""
    def scene(R):
        s, keep = it['scene'](R)
        s.groups['cap'].forms = [f for f in s.groups['cap'].forms if s.parts[f.part] != 'cheek']
        return s, keep
    return dict(it, scene=scene)


class Things(dict):
    def __missing__(self, name):                                             # `hat@x,y` is the hat, seen through a doorway
        return self[name.partition('@')[0]] if '@' in name else self.raise_(name)

    def raise_(self, name):
        raise KeyError(name)


class Clothes(W.Own):
    """What `place` and `hung` say goes for our sheets and for the game alike (kit_export.py)."""
    dome = None                                                                  # a critter in a shell: how big the shell is

    def place(self, name, r):
        base = name.split('@')[0]
        it = self.items[base]
        if base in PUDDLE:                                                     # flat on the floor, half way to the otter
            return 0, 0, r['splash'], 0.0, 0.0, False
        if it['kind'] == 'lens':                                               # each half hangs on its own eye; `@` says how small the head is, and its eyes are as near together
            here, small = super().place(base, r), float(name.partition('@')[2].split(',')[0] or self.skull[0]) / self.skull[0]
            return here and (round(min(1.25, max(0.25, here[0] / 100 / small)) * 20) * 5, *here[1:])
        if it.get('up'):
            r = dict(r, head=[*(v3(r['head'][:3]) + frame(r, 'head')[:, 1] * it['up']), *r['head'][3:]])
        if 'shell' in it:                                                    # on its house: hung by the middle of the dome, and only a head that is out can hide it
            mid = turned(r['chest'], it['shell'])
            r = dict(r, neck=[*mid, *r['chest'][3:]], head=r['head'] if r.get('neck') else [0, 0, -999, *r['head'][3:]])
        elif it['kind'] == 'neck' and not r.get('neck'):
            return None                                                          # drawn in, there is no neck to see
        here = super().place(base, r)
        if base[-3:] in ROUND_HEAD:                                       # it goes round the head: that does not hang over it
            here = (*here[:5], False)
        if it.get('flat') == 'cherry_clip' and self.dome and here[5]:           # just past the edge of the head they were cut to a stalk and a red sliver
            here = (*here[:5], abs(seen(r, 'head')[4]) > 100)
        if base in FINE:
            here = (*(round(v / 5) * 5 for v in seen(r, 'neck')[4:6]), *here[2:])
        return here

    def view(self, name, yaw, pitch, zoom):
        """`hat@size,shade`: made as small as the head is while it grows, and as dark as it is in there. `hat@size,shade,x,y,yaw,pitch`: and only as much of
        it as shows in the doorway of a shell turned that way, whose middle is that far from where it hangs, or against the head."""
        base, _, at = name.partition('@')
        if base.endswith('-far') and (name, yaw, pitch, zoom) not in self.views:     # the same thing on its other side
            im, dx, dy = self.view(base[:-4], -yaw, pitch, zoom)
            self.views[name, yaw, pitch, zoom] = im.transpose(Image.FLIP_LEFT_RIGHT), -dx - im.width / (K.PX * zoom), dy
        if (name, yaw, pitch, zoom) in self.views:
            return self.views[name, yaw, pitch, zoom]
        if at and self.dome:
            im, dx, dy = self.view(base, yaw, pitch, zoom)
            return self.through(name, im, dx, dy, yaw, pitch, zoom)
        im, dx, dy = super().view(base, yaw, pitch, zoom)
        if self.items[base].get('flat') in F.SPOT and base != 'plaster':      # from the side a bow was a sliver: never under 0.6 of its width
            it, k = self.items[base], self.size(self.items[base])
            way = F.base(it)[3]
            w = min(1.0, max(0.3, abs((rot(0, pitch) @ rot(yaw) @ way)[2]) / max(0.35, way[2])))
            if w < 0.6:
                mid = dx + (F.base(it)[0] - F.art(it['species'], it['flat'])[1]) * k * w
                im, dx = F.scaled(im, 0.6 / w, 1.0), mid - (mid - dx) * 0.6 / w
                self.views[base, yaw, pitch, zoom] = im, dx, dy
        if base in ROOMY and self.tuft:                                       # a little bigger, from its brim up, or the tips of the tuft stand out of it
            (a, b), low = ROOMY[base], dy - im.height / (K.PX * zoom)
            im = im.convert('RGBa').resize((round(im.width * a), round(im.height * b)), Image.LANCZOS).convert('RGBA')
            dx, dy = dx * a, low + (dy - low) * b
            self.views[base, yaw, pitch, zoom] = im, dx, dy
        if self.tuft and base == 'heart_glasses':                              # or the tops of its eyes show over the hearts
            dy += 5.0
            self.views[base, yaw, pitch, zoom] = im, dx, dy
        if self.dome and base in RAISE:                                       # clear of the turtle's eye, which is higher in its face than the duckling's
            dy += RAISE[base]
        if self.dome and self.dome < 1 and base in LONG:                     # shorter on the little one, or the floor cut its end off
            im = im.convert('RGBa').resize((im.width, max(1, round(im.height * 0.74))), Image.LANCZOS).convert('RGBA')
        if self.dome:
            self.views[base, yaw, pitch, zoom] = im, dx, dy
        return im, dx, dy

    def through(self, name, im, dx, dy, yaw, pitch, zoom):
        """It, as small and dark as `@` says, and cut to the doorway."""
        at = name.partition('@')[2]
        w, shade, *door = map(float, at.split(','))
        s, k = K.PX * zoom, w / self.skull[0]
        im = im.convert('RGBa').resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS).convert('RGBA')
        dx, dy, whole = dx * k, dy * k, im.getchannel('A')
        if shade:
            im = Image.blend(im, Image.new('RGBA', im.size, DARK), shade)
        if door:
            cx, cy, a, b = door
            m = Image.new('L', im.size)
            put = lambda pts: ImageDraw.Draw(m).polygon([((x - dx) * s, (dy - y) * s) for x, y in pts], fill=255)
            put([(cx + x * self.dome, cy + y * self.dome) for x, y in doorway(a, b, self.door)])
            q = (rot(0, pitch) @ rot(yaw) * (np.array(self.skull) * k))[:2]                                  # the head's egg on the screen, hanging from its crown
            put([q @ (q.T @ d / np.linalg.norm(q.T @ d)) - q[:, 1] for d in (v3(math.cos(t), math.sin(t), 0)[:2] for t in np.linspace(0, 2 * math.pi, 60))])
            whole = ImageChops.multiply(m, whole)
        im.putalpha(whole)
        self.views[name, yaw, pitch, zoom] = im, dx, dy
        return self.views[name, yaw, pitch, zoom]

    def size(self, it):
        return super().size(it) * (0.84 if self.dome and self.dome < 1 and it['flat'] in F.SPOT else 1)          # a clip as big as the turtle's: on the little one's big head they grew down over an eye

    def reaches(self, name):
        """How far below its neck a thing comes, in units."""
        if name not in self.low_:
            im, _, dy = self.view(name, 0, 0, 1)
            self.low_[name] = (im.getbbox() or (0, 0, 0, 0))[3] / K.PX - dy
        return self.low_[name]


def short_tassel(species, up=12, tall=19):
    """The mortarboard's tassel a little shorter: it ended on an eye."""
    F.has(species, 'mortarboard')
    a, u = F._art[species].get('mortarboard'), F.FINE
    if a is None or species in SHORT:
        return
    a, h = a.copy(), a.shape[0]
    on = np.flatnonzero((a[h - 10 * u:, :, 3] > 0).any(0))
    q = slice(max(0, on[0] - 3), on[-1] + 4)
    brush = a[h - tall * u:, q].copy()
    a[h - (tall + up) * u:, q] = 0
    a[h - (tall + up) * u:h - up * u, q] = brush
    F._art[species]['mortarboard'] = a
    SHORT.add(species)


SHORT = set()


def wardrobe(sp, names=None):
    short_tassel(ART[sp])
    f = FIT[sp]
    items = {n: {**W.ITEMS, **W2.ITEMS, **OURS, **({'star_cape': shell_cape(SHELLS[sp]), 'toy_sword': shell_sword(SHELLS[sp])} if sp in SHELLS else {}), **ITEMS}[n](f) for n in names or ITEMS if n in ITEMS or n in W.ITEMS or n in W2.ITEMS}      # the otter chat's fit ours by the same numbers
    if sp in SHELLS and 'knight_helmet' in items:
        items['knight_helmet']['low'] = barefaced(items['knight_helmet'])
    if names is None or set(names) & set(BORROWED):
        items.update({n: it for n, it in borrowed(f).items() if names is None or n in names})
    if f['tuft']:
        items.update({n: roomy(items[n], f, *q) for n, q in CROWN.items() if n in items})
        if 'knight_helmet' in items:
            items['knight_helmet'] = crested(items['knight_helmet'], f)
    if f['tuft'] and 'bow_tie' in items:
        items['bow_tie'] = necklace(low_bow, W.BOW, ['cord', 'bow', 'knot'])(f)
    if f['tuft']:
        items.update({n: swung(items[n], hangs, f) for n, hangs in HANGS.items() if hangs and n in items})
    if sp in SHELLS and 'necktie' in items:                                      # its band is the tie's own blue: a white collar round a turtle was a white bar
        import pu_wardrobe as P
        look = K.Look('#5B8FD6', {'collar': '#4F82C8', 'knot': '#3F6FB4'}, [('#FFCF5C', ('blade',), P.STRIPE)])
        items['necktie'] = necklace(partial(slim_tie, P.necktie if SHELLS[sp] == 1 else short_tie), look, ['collar', 'blade', 'knot'], ('blade',))(f)
        long_tie = necklace(partial(slim_tie, P.necktie), look, ['collar', 'blade', 'knot'], ('blade',))(f)
    if 'astronaut_helmet' in items:
        items['astronaut_helmet'] = hat(rim, W2.ASTRO, ['collar', 'button'])(f)
        items.update({'astronaut_helmet+': glass(f, False), 'astronaut_helmet-shine': glass(f, True)})
    items.update(F.items(ART[sp], f))
    if 'tiara' in items:
        import pu_wardrobe as P
        items['tiara'] = hat(tiara, P.TIARA, ['points', 'gem0', 'gem1', 'gem2'])(f)
    if 'visor' in items:
        items['visor'] = hat(partial(visor, far=1.4 if sp in SHELLS else 1.0), K.Look('#5FC79A', {'peak': '#BDF0D8'}), ['band', 'peak'])(f)
    if 'sweatband' in items:
        items['sweatband'] = banded(f)
    items.update({n + '-low': it['low'] for n, it in items.items() if 'low' in it})
    if sp in SHELLS:
        items.update({f'{n}-t{i + 1}': tipped(long_tie if n == 'necktie' else items[n], hangs, deg, f, (1.0 if SHELLS[sp] == 1 else 0.85 if n == 'necktie' else 0.62) * (0.66 if n == 'bow_tie' and deg == TIPS[-1] else 1.0)) for n, hangs in HANGS.items() if n in items for i, deg in enumerate(TIPS)})
        ring_ = lambda q: q * f['dome'][1][0] / (f['neck'][1] + 3)                        # round the back of its head: so much of the head's own size
        items.update({f'{n}-t{len(TIPS) + i + 1}': tipped(long_tie if n == 'necktie' else items[n], hangs, deg, f, (1.3 if SHELLS[sp] == 1 else 1.1) * LARGE.get(n, 1.0), ring_(q) * (1 if n != 'necktie' else 0.92 if SHELLS[sp] == 1 else 0.80), ASIDE.get(n, 38) + (0 if SHELLS[sp] == 1 or n not in ASIDE else 4 if n == 'bandana' else 14)) for n, hangs in HANGS.items() if n in items for i, (deg, q) in enumerate(BACK)})
        items.update({f'{n}-low-t{len(TIPS) + i + 1}': tipped(items[n]['low'], (), deg, f, 1.0, ring_(q)) for n in HANGS if 'low' in items.get(n, ()) for i, (deg, q) in enumerate(BACK)})
        items.update({f'{n}-low-t{i + 1}': tipped(items[n]['low'], (), deg, f) for n in HANGS if 'low' in items.get(n, ()) for i, deg in enumerate(TIPS)})
    if 'toy_sword' in items:
        items['toy_sword-far'] = items['toy_sword']
        if f['tuft']:
            if 'star_cape' in items:
                items['star_cape-low'] = necklace(lambda s, R, f: duck_cape(s, R, f, 36.0), CAPE, ['cape', 'collar', 'pin'])(f)
            items.update({'toy_sword-bare': without(items['toy_sword'], ['strap']), 'toy_sword-back': necklace(back_sword, W2.SWORD, W2.BLADE)(f), 'toy_sword-low': necklace(laid_sword, W2.SWORD, W2.BLADE[:-1])(f)})
    items.update({n + q: v for n, it in list(items.items()) for q, v in it.get('small', {}).items()})
    if sp == 'duckling':
        items.update(PUDDLE)
    w = Clothes(Things({**items, 'glasses': dict(kind='face', draw=spectacles(dict(skull=f['dome'][1], lens=f['lens'])))}))
    w.floor, w.lows = f['floor'], {}
    w.tuft, w.reach, w.middle, w.low_ = f['tuft'], f['neck'][1] + 4, f['neck'][2] + 4, {}
    w.dome, w.door, w.skull = SHELLS.get(sp), DOOR, f['dome'][1]
    return w


def module(sp):
    return importlib.import_module(sp if sp.startswith('turtle_') else sp + '_clips')


WALL = ('climb', 'climb_slip', 'wall_on', 'wall_off')                              # there is no floor to lie on
AIR = ('held', 'pick_up', 'set_down', 'look_down', 'falling', 'flung', 'let_go', 'thrown', 'tumble', 'fly', 'take_off', 'fly_down', 'dragon_surf-a', 'dragon_ride-a')      # nor here: the game carries it


ROOMY = {'bucket_hat': (1.10, 1.55), 'mushroom_hat': (1.06, 1.25), 'propeller_cap': (1.12, 1.35), 'mortarboard': (1.08, 1.35), 'party_hat': (1.35, 1.15), 'halo': (1.1, 1.0)}         # on a duckling: how much wider, how much higher
RAISE = {'mortarboard': 6.0, 'cherry_clip': 9.0, 'plaster': 8.0, 'flower_clip': 6.0}                    # units
LONG = ('bandana',)
HANGS = dict(bell_collar=('bell',), heart_tag=('tag',), lucky_charm=('coin',), lei=(), pearl_necklace=(), bead_necklace=(), bubble_scarf=(), scarf=('end',), bandana=('point',), necktie=('blade', 'knot'),
             bow_tie=('bow', 'knot'))                                             # what goes round a neck, and what of it hangs down
SOFT = ('hat', 'santa_hat', 'moon_nightcap', 'pirate_bandana', 'baseball_cap', 'visor', 'tricorn', 'cowboy_hat', 'jester_hat', 'viking_helmet', 'sweatband', 'rain_hat')      # hats with an edge over the brow
CAPS = ('baseball_cap', 'visor')                                                 # from below there is only the underside of the peak: never seen from there
HOODS = ('frog_hood', 'dino_hood', 'bear_hood')
BULKY = HOODS + ('disco_headphones', 'headphones', 'flower_bonnet', 'monocle-l', 'monocle-r')      # not worn in the shell: their edges lay across its lip and its paws
ROUND_HEAD = tuple(f'-t{len(TIPS) + i + 1}' for i in range(len(BACK)))
ASIDE = dict(necktie=66, lucky_charm=50, scarf=50, bandana=50)                    # and hangs clear of the floor only from further up its side
LARGE = dict(necktie=0.8, bandana=0.72, lucky_charm=0.85, bow_tie=0.75)           # what of these hangs is long already
OVER = HOODS + ('disco_headphones', 'headphones', 'flower_bonnet')                               # over the edge of the shell: their near side was cut away by it
STANDS = ('devil_horns', 'bee_antennae')


@functools.lru_cache(400)
def lid(f):
    return Image.open(f).convert('RGBA') if os.path.exists(f) else None


def lidded(mod, look, clip, k, r):
    if clip in WALL:                                                             # there it only ducks a little: its hat was cut to a strip and whole again from one picture to the next
        return False
    """Is the top of its head under the edge of its shell? Then nothing that stands on it can show."""
    im, s = lid(O.out_dir(mod, 'frames', look, clip, 'x3') + f'/{k:03d}-over.png'), K.PX * 3
    if not im:
        return False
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


@functools.lru_cache(None)
def neck(mod, clip):
    """How far out its neck is, picture by picture."""
    return [mod.CLIPS[clip].pose(t)['neck'] for t in mod.CLIPS[clip].times()]


def near(rs, k, shut):
    """How many pictures off the nearest one is where the shell has it (9: none near)."""
    return min((abs(i - k) for i in range(max(0, k - 8), min(len(rs), k + 9)) if shut(i)), default=9)


def shrunk(wd, mod, clip, k, r, hid=False):
    """In the shell, or still growing on its way out: as small and as dark as the head is."""
    w, full = r['head'][3], wd.skull[0]
    return f"@{min(full, round(w / 3) * 3)},{round(0.6 * (1 - float(ramp(neck(mod, clip)[k], 0.40, 0.64))), 1)}" if hid or w < 0.96 * full else ''


def frame(r, part):
    return rot(*r[part][4:7])


def angles(R):
    """yaw, pitch and tilt, as the record writes them (kit_out.record)."""
    f, u = R[:, 2], R[:, 1]
    yaw, pitch = math.degrees(math.atan2(f[0], f[2])), math.degrees(math.asin(max(-1.0, min(1.0, f[1]))))
    flat = rot(yaw, pitch)
    return [yaw, pitch, math.degrees(math.atan2(u @ flat[:, 0], u @ flat[:, 1]))]


def leaning(R, up):
    """R turned the shortest way until its top points `up`."""
    return brought(R, R[:, 1], up)


def brought(R, a, up):
    """R turned the shortest way until `a`, a way in it, points `up`."""
    a, up = unit(a), unit(up)
    v, c = np.cross(a, up), float(a @ up)
    if c < -0.999:
        return R
    X = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return (np.eye(3) + X + X @ X / (1 + c)) @ R


def mended(wd, mod, clip, k, rs):
    """The record of picture k, with a neck in it if the shell hides it for a moment only: it was off for two pictures as the turtle was picked up."""
    r = rs[k]
    if not wd.dome or r.get('neck') or neck(mod, clip)[k] < 0.5:
        return r
    a = next((i for i in range(k, max(-1, k - 7), -1) if rs[i].get('neck')), None)
    b = next((i for i in range(k, min(len(rs), k + 7)) if rs[i].get('neck')), None)
    if a is None or b is None or b - a > 7:
        return r
    t = (k - a) / (b - a)
    off = [(v3(rs[i]['neck'][:3]) - v3(rs[i]['head'][:3])) * (1 - t if i == a else t) for i in (a, b)]
    turn = [(q + 180) % 360 - 180 for q in v3(rs[b]['neck'][4:7]) - v3(rs[a]['neck'][4:7])]
    return dict(r, neck=[*(v3(r['head'][:3]) + off[0] + off[1]), rs[a]['neck'][3], *(v3(rs[a]['neck'][4:7]) + t * v3(turn))])


MOUTH = 110.0                                                                     # from the root of its neck to where that comes out of the shell


def eased(vs, step):
    """As high as it was everywhere, and never more than `step` from one picture to the next."""
    vs = list(vs)
    for order in (range(1, len(vs)), range(len(vs) - 2, -1, -1)):
        for i in order:
            vs[i] = max(vs[i], vs[i - 1 if order.step > 0 else i + 1] - step)
    return vs


def out_of_shell(wd, mod, clip, k, r, rs):
    """How far what is round a turtle's neck has tipped (0 to 1), and the record to hang it by: from under its chin to round the neck behind its head."""
    if (clip, 'part') not in wd.lows:
        wd.lows[clip, 'part'] = eased([max(float(ramp(nk, 1.05, 1.40)), float(ramp(abs(math.sin(math.radians(seen(q, 'head')[4]))), 0.70, 0.95)) * float(ramp(nk, 0.75, 0.95)))
                                       for nk, q in zip(neck(mod, clip), rs)], 0.22)
    part = wd.lows[clip, 'part'][k]
    if not part:
        return 0.0, r
    N, H, C, size = frame(r, 'neck'), v3(r['head'][:3]), frame(r, 'chest'), r['head'][3]
    root = v3(r['chest'][:3]) - C @ (v3(0, 8, 94) * wd.dome)
    past = np.linalg.norm(H - root) - MOUTH * wd.dome                             # how far out the middle of the head is: nearer than its own size it hides the neck, and the ring shows under its chin
    under = max(0.0, 0.92 * math.sqrt(max(0.0, size ** 2 - max(0.0, past) ** 2)) - 24 * wd.dome)
    low = min(1.0, under / (0.46 * size))
    ring_ = root + unit(H - root) * (MOUTH - 14 * low) * wd.dome + N @ v3(0, wd.middle - under - (9 if wd.dome == 1 else 12) * low * wd.dome, 0)
    tip, hang = part * (1 - 0.4 * low), v3(r['neck'][:3]) * (1 - part) + ring_ * part
    if (clip, 'side') not in wd.lows:                                            # side on, it goes round whatever comes out of the shell: its neck, or the back of its head
        wd.lows[clip, 'side'] = [-v for v in eased([-sideways(wd, q) for q in rs], 0.2)]      # never before the head has turned: it went across the face
        vs, i = wd.lows[clip, 'side'], 0
        while i < len(vs):                                                       # nor for a moment only: there and gone again in three pictures
            j = next((j for j in range(i, len(vs)) if vs[j] <= 0), len(vs))
            if max(vs[i:j], default=1) < 0.75:
                vs[i:j] = [0.0] * (j - i)
            i = j + 1
    side = wd.lows[clip, 'side'][k]
    if side:
        far = np.linalg.norm(H - root)
        at = far - 0.46 * size                                                   # it goes along with the head: left at the shell's mouth, a far head hid all but a sliver
        round_ = math.sqrt(max(0.0, 1 - ((far - at) / size) ** 2))
        tip += ((1.0 if round_ < 0.61 else 1.75 if round_ < 0.79 else 2.0) - tip) * side
        out = N @ rot(0, -BACK[-1][0]) @ v3(0, 1, 0)                              # its ring faces the way the head has gone, up or down
        N = brought(N, out, out * (1 - side) + unit(H - root) * side)
        hang = hang * (1 - side) + (root + unit(H - root) * at + N @ v3(0, wd.middle, 0)) * side
        return tip, dict(r, neck=[*hang, r['neck'][3], *angles(N)])
    return tip, dict(r, neck=[*hang, *r['neck'][3:]])


SCRAP = 3.5                                                                      # units of the baby's neck thing cut off by the floor
CLEAR = 0.07, 0.12                                                              # of its head's size: how far out the middle of its head is when there is a neck behind it to go round


def sideways(wd, r):
    """Is its head out of the shell and seen from the side? 0 to 1."""
    far = np.linalg.norm(v3(r['head'][:3]) - v3(r['chest'][:3]) + frame(r, 'chest') @ (v3(0, 8, 94) * wd.dome)) - MOUTH * wd.dome
    return float(ramp(abs(math.sin(math.radians(seen(r, 'head')[4]))), 0.70, 0.92)) * float(ramp(far / r['head'][3], *CLEAR))


def tips(wd, mod, clip, rs):
    """Which of TIPS it is on every picture (0: none): one for a whole loop that hardly moves, and never a change of one picture's length."""
    if (clip, 'tips') not in wd.lows:
        at = [out_of_shell(wd, mod, clip, k, q, rs)[0] * len(TIPS) if q.get('neck') else 0.0 for k, q in enumerate(mended(wd, mod, clip, k, rs) for k in range(len(rs)))]
        if mod.CLIPS[clip].loop and max(at) - min(at) < 1.3:
            at = [sum(at) / len(at)] * len(at)
        out = [round(at[0])]
        for v in at[1:]:
            out.append(round(v) if abs(v - out[-1]) > 0.7 else out[-1])
        wd.lows[clip, 'tips'] = out
    return wd.lows[clip, 'tips']


def round_neck(r, most=1.0):
    """The duckling's: what is round its neck goes round the line from its body to its head, however it bows."""
    N, along = frame(r, 'neck'), unit(v3(r['head'][:3]) - v3(r['body'][:3]))
    off = math.degrees(math.acos(max(-1.0, min(1.0, float(N[:, 1] @ along)))))
    part = float(ramp(off, 18, 45)) * most
    up = max(4.0 * part, 20.0 * float(ramp(abs(r['neck'][6]), 60, 100)))        # and close up under the head: further down, it is a strip over the wing
    if not up:
        return r
    return dict(r, neck=[*(v3(r['neck'][:3]) + along * up), r['neck'][3], *angles(leaning(N, N[:, 1] * (1 - part) + along * part))])


def hanging(r):
    """A cape on a back that leans forward: it hangs down over it, it does not stand up behind."""
    N = frame(r, 'neck')
    part = 0.3 * float(ramp(N[1, 1], 0.1, 0.35)) * float(ramp(-N[1, 1], -0.97, -0.85))
    return dict(r, neck=[*r['neck'][:4], *angles(leaning(N, N[:, 1] * (1 - part) + v3(0, 1, 0) * part))]) if part else r


def scraps(wd, n, mod, clip, rs):
    """On which pictures the baby's chin lies on the floor over a neck thing: while it sleeps, never for a moment only."""
    if (clip, n, 'scraps') not in wd.lows:
        on = [hung(wd, n, mod, clip, k, rs, probe=True) is True for k in range(len(rs))]
        for want in (True, False):                                               # short runs go, then short gaps between those that are left
            i = 0
            while i < len(on):
                j = next((j for j in range(i, len(on)) if on[j] != on[i]), len(on))
                if on[i] == want and j - i < (12 if i > 0 and j < len(on) else 6):
                    on[i:j] = [not want] * (j - i)
                i = j
        wd.lows[clip, n, 'scraps'] = [sum(on) > 0.3 * len(on)] * len(on) if mod.CLIPS[clip].loop else on
    return wd.lows[clip, n, 'scraps']


def side_on(wd, clip, k, rs):
    """Is it seen from the side? Not on and off again from one picture to the next."""
    if (clip, 'side on') not in wd.lows:
        on, out = False, []
        for r in rs:
            v = abs(math.sin(math.radians(r['chest'][4])))
            on = v > (0.40 if on else 0.55)
            out.append(on)
        wd.lows[clip, 'side on'] = out
    return wd.lows[clip, 'side on'][k]


def ring_of_glass(wd, mod, clip, k, r, rs):
    """A helmet's ring is where the neck comes in, whichever way the head in it looks."""
    if not r.get('neck'):
        return r
    H, N = v3(r['head'][:3]), frame(r, 'neck')
    if wd.dome:
        if (clip, 'ring') not in wd.lows:                                        # under its chin till there is a neck to go round
            out = lambda i, q: float(ramp((np.linalg.norm(v3(q['head'][:3]) - v3(q['chest'][:3]) + frame(q, 'chest') @ (v3(0, 8, 94) * wd.dome)) - MOUTH * wd.dome) / q['head'][3], 0.30, 0.55)) \
                * min(out_of_shell(wd, mod, clip, i, q, rs)[0], 1.4) if q.get('neck') else 0.0
            wd.lows[clip, 'ring'] = eased([out(i, mended(wd, mod, clip, i, rs)) for i in range(len(rs))], 0.18)
        R = N @ rot(0, -55 * wd.lows[clip, 'ring'][k])
    else:
        R = leaning(N, H - v3(r['body'][:3]))
    return dict(r, head=[*H, r['head'][3], *angles(R)], crown=[*(H + R @ v3(0, wd.skull[1], 0))])


def level(r):
    """The record of a head that does not look up."""
    yaw, pitch, lean = seen(r, 'head')[4:]
    R, H = rot(0, 0, lean) @ rot(0, min(pitch, 0.0)) @ rot(yaw), v3(r['head'][:3])
    top = H + R @ (frame(r, 'head').T @ (v3(r['crown'][:3]) - H))                # its crown goes along, or its band slid off the head
    return dict(r, head=[*r['head'][:4], *angles(R)], crown=[*top, *r['crown'][3:]])


def opened(r):
    """The record of a head in a hood, for the hood: side on or nose down it lags a little behind, so that there is still an eye in its opening."""
    yaw, pitch, lean = seen(r, 'head')[4:]
    yaw = math.copysign(min(abs(yaw), 48 + 0.35 * (abs(yaw) - 48)), yaw) if 48 < abs(yaw) < 110 else yaw if abs(yaw) <= 48 else math.copysign(180 - (180 - abs(yaw)) * 1.54, yaw)
    pitch = max(pitch, -12 + 0.4 * (pitch + 12))
    R = rot(0, 0, lean) @ rot(0, pitch) @ rot(yaw)
    top = v3(r['crown'][:3]) - v3(r['head'][:3])
    return dict(r, head=[*r['head'][:4], *angles(R)], crown=[*(v3(r['head'][:3]) + R[:, 1] * np.linalg.norm(top))])


def brim(wd, n, yaw, pitch):
    """The lower edge of a hat, column by column of its picture: how many rows down (0: nothing there), its left and top, and its scale. Kept in out/turtle/wear/edges
    under the hat's own forms, or every export would draw the hats once more only to measure them."""
    if (n, yaw, pitch) not in wd.lows:
        it, f = wd.items[n], None
        if 'scene' in it:
            forms = {g: [sorted((k, np.round(v, 4).tolist() if isinstance(v, np.ndarray) else str(v)) for k, v in vars(q).items()) for q in G.forms] for g, G in it['scene'](rot(0, pitch) @ rot(yaw))[0].groups.items()}
            f = os.path.join(K.HERE, 'out', 'turtle', 'wear', 'edges', hashlib.sha1(repr((forms, K.PX)).encode()).hexdigest()[:20] + '.npy')
        if f and os.path.exists(f):
            q = np.load(f)
        else:
            im, dx, dy = wd.view(n, yaw, pitch, 1)
            on = np.asarray(im.getchannel('A')) > 128
            q = np.array([dx, dy, *np.where(on.any(0), on.shape[0] - on[::-1].argmax(0), 0)], float)
            if f:
                os.makedirs(os.path.dirname(f), exist_ok=True)
                np.save(f, q)
        wd.lows[n, yaw, pitch] = q[2:], q[0], q[1], K.PX
    return wd.lows[n, yaw, pitch]


def clear(wd, n, r):
    """How far a flat hat must go up so as not to hide an eye, in units: when the head tips up the eyes come up under the brim."""
    it = wd.items[n]
    if not r.get('eyes') or (it['flat'] not in F.ROUND + ('cherry_clip',) or it['flat'] in ('halo', 'leaf_umbrella') if 'flat' in it else n.split('-')[0] not in SOFT):
        return 0.0
    yaw, pitch, x, y, lean, _ = wd.place(n, r)
    edge, dx, dy, s = brim(wd, n, yaw, pitch)
    a, k, up = math.radians(lean), r['head'][3] / wd.skull[0], 0.0
    wide, high = (10.8, 13.4) if wd.dome else (14.0, 17.0)
    for ex, ey, _, w in r['eyes'].values():
        ex, ey = ex - x, ey - y
        ex, ey = ex * math.cos(a) - ey * math.sin(a), ex * math.sin(a) + ey * math.cos(a)          # as the hat has it, before it leans
        lo, hi = (round((ex + q * wide * k * w - dx) * s) for q in (-1, 1))
        part = edge[max(0, lo):max(0, hi)]
        if part.any():
            up = max(up, (ey + high * k + (4.0 if wd.dome else 1.5) + (4.0 if n == 'bucket_hat' else 0.0) - dy + part.max() / s) * float(ramp(w, 0.25, 0.55)))
    return min(up, (22.0 if 'flat' in it or n == 'visor' else 14.0) * k)


def hung(wd, n, mod, clip, k, rs, left=False, probe=False):
    """How a thing hangs on picture k of a clip (kit_export.py): (its name, the record to hang it by, its layer, the floor), or None."""
    r, it, base = mended(wd, mod, clip, k, rs), wd.items[n], n
    if n == 'puddle':
        return (f'puddle{k}', dict(r, splash=mod.REACH['splash_play'] * (-1 if left else 1)), UNDER, None) if clip == 'splash_play-b' and k in WET else None
    if it['kind'] == 'face':
        return n, r
    if wd.dome and n in BULKY and neck(mod, clip)[k] < 0.78:
        return None
    if it['kind'] == 'lens':
        return (n + shrunk(wd, mod, clip, k, r) if wd.dome else n), r
    if n == 'toy_sword' and (r['chest'][4] < 0 if clip == 'turn' else -160 < r['chest'][4] < -28):              # always at the side you see: it changes over as the critter faces you, in a blink
        n += '-far'
    if it['kind'] == 'globe' and wd.dome and (not r.get('neck') or lidded(mod, list(mod.LOOKS)[0], clip, k, dict(r, crown=[-r['crown'][0], *r['crown'][1:]]) if left else r)):                # it cannot go in by the door with that on
        return None
    if 'shell' in it:                                                            # on the shell: over whatever of it is laid on last
        shell = O.out_dir(mod, 'frames', list(mod.LOOKS)[0], clip, 'x3') + f'/{k:03d}-over.png'
        return n, r, TOP if lid(shell) else ON, None
    floor = wd.floor + (10 if wd.dome and n in ('necktie', 'bandana') else 0)     # the longest: a scrap of them lay under a sleeping chin
    if (clip, floor) not in wd.lows:
        ys = [dict(q, neck=q.get('neck') or [0, 999]) for q in rs]
        wd.lows[clip, floor] = [False] * len(rs) if clip in WALL or clip.startswith('dragon_') or wd.dome and clip in AIR else under(ys, floor, mod.CLIPS[clip].loop)
    low = wd.lows[clip, floor][k]
    if it['kind'] == 'neck':
        if not r.get('neck'):
            return None
        n = n + '-low' if low and n + '-low' in wd.items else n
        if n == 'toy_sword' and wd.tuft and math.cos(math.radians(r['chest'][4])) < 0.05:      # from behind, all there was of its strap was a scrap at each wing
            n = 'toy_sword-back' if math.cos(math.radians(r['chest'][4])) < -0.6 else n + '-bare'
        if not wd.dome:
            r = hanging(round_neck(r)) if n.startswith('star_cape') else round_neck(r)
        elif n.removesuffix('-low') in HANGS:
            r, tip = out_of_shell(wd, mod, clip, k, r, rs)[1], tips(wd, mod, clip, rs)[k]
            n += f'-t{tip}' if tip else ''
        if clip in WALL + AIR:
            return n, r, ON, None
        x, y, *q = r['neck']                                                     # what hangs too low lies on the floor under the front of the neck, it does not go through it
        line = -0.158 * (r['neck'][2] + wd.reach) - 1.5
        tilted = (wd.reach + 10) * max(0.0, -math.sin(math.radians(seen(r, 'neck')[5])))      # its front comes lower on the screen as the neck tips forward
        push = min(22.0 if wd.tuft and 'sword' in n else 44.0 if wd.tuft and 'cape' not in n else 28.0 if wd.dome and wd.dome < 1 and '-t' not in n else 14.0 if '-t' in n else 18.0, max(0.0, line - (y - wd.reaches(n) - tilted)))                  # first it is pushed up under the chin, and only what is still too low is cut
        if n[-3:] in ROUND_HEAD:
            return n, r, TOP, line
        if wd.dome:
            out, long = near(rs, k, lambda i: not mended(wd, mod, clip, i, rs).get('neck')), n.split('-')[0] in ('necktie', 'bandana')
            if long and out < 2:
                return None                                                      # a speck of it under the chin
            if probe:
                return bool(line - (y + push - wd.reaches(n) - tilted) > SCRAP)
            if wd.dome < 1 and scraps(wd, base, mod, clip, rs)[k]:
                return None                                                      # the baby's chin is on the floor, and hides it: what was left was a flat-cut scrap
            push += (9.0 * max(0, 3 - out) if long else 6.0 * max(0, 5 - out))   # just out of the shell it is still under the chin
        return n, dict(r, neck=[x, y + push, *q]), ON, line
    true = dict(r, crown=[-r['crown'][0], *r['crown'][1:]]) if left else r
    hid, away = bool(wd.dome) and (not r.get('neck') or lidded(mod, list(mod.LOOKS)[0], clip, k, true)), abs(r['head'][4]) > 80
    if hid and (away or n in ('visor', 'astronaut_helmet')):
        return None                                                              # the shell hides it
    n = n + '-low' if hid and n + '-low' in wd.items else n
    if wd.dome and not hid and n + '-1' in wd.items:
        d = near(rs, k, lambda i: not mended(wd, mod, clip, i, rs).get('neck') or lidded(mod, list(mod.LOOKS)[0], clip, i, dict(rs[i], crown=[-rs[i]['crown'][0], *rs[i]['crown'][1:]]) if left else rs[i]))
        n += f'-{(d + 1) // 2}' if d < 9 else ''
    if wd.dome:
        n += shrunk(wd, mod, clip, k, r, hid)
    if hid:
        mid, lean = turned(r['chest'], v3(0, RIM_TOP - 30, -100) * wd.dome), math.radians(seen(r, 'head')[6])
        x, y = mid[0] - r['crown'][0], mid[1] - r['crown'][1]
        x, y = x * math.cos(lean) - y * math.sin(lean), x * math.sin(lean) + y * math.cos(lean)          # as the hat has it, before it leans
        return f"{n},{round(x / 4) * 4},{round(y / 4) * 4},{round(r['chest'][4] / 5) * 5},{round(r['chest'][5] / 8) * 8}", r, HATS, None       # it can be seen in the doorway and against the head, and nowhere else
    if n.startswith('astronaut_helmet') and it['kind'] != 'globe':
        r = ring_of_glass(wd, mod, clip, k, r, rs)
        if wd.dome:
            return n, r, ON, None                                                # it comes out of the shell with the head: laid over it, it went through it
        up = frame(r, 'head')[:, 1] * UP
        r = dict(r, head=[*(v3(r['head'][:3]) + up), *r['head'][3:]], crown=[*(v3(r['crown'][:3]) + up)])
    if it['kind'] == 'globe' and wd.dome:
        return n, r, UNDER if n[-1] == '+' and side_on(wd, clip, k, rs) else ON, None
    if n in CAPS and wd.dome:
        r = level(r)
    if n in ('dino_hood', 'bear_hood') and abs(r['head'][4]) > 48:
        r = opened(r)
    if '@' not in n:
        if (clip, n, left) not in wd.lows:
            wd.lows[clip, n, left] = eased([clear(wd, n, level(q) if n in CAPS and wd.dome else q) for q in rs], 4.0)
        up, a = wd.lows[clip, n, left][k], math.radians(seen(r, 'head')[6])
        r = dict(r, crown=[r['crown'][0] + up * math.sin(a), r['crown'][1] + up * math.cos(a), *r['crown'][2:]])
    return n, r, TOP if n in STANDS and abs(r['head'][4]) < 60 or wd.dome and n in OVER else HATS, None          # thin things that stand up: with the head in front of the shell, all of them is in front of it


def cut_off(layer, floor, r, box, zoom):
    """Nothing of it below the floor, and the pen goes along the cut (as in the game, drawn.gdshader)."""
    if floor is not None:
        y, pen = max(0, round((box[3] - floor) * K.PX * zoom)), max(1, round(2.4 * zoom / 2))
        if 0 < y < layer.height:
            edge = layer.crop((0, y - pen, layer.width, y))
            past = layer.crop((0, y, layer.width, y + 1)).getchannel('A').resize(edge.size)                    # where it went on below
            layer.paste(Image.composite(Image.merge('RGBA', [*Image.new('RGB', edge.size, (107, 74, 58)).split(), edge.getchannel('A')]), edge, past), (0, y - pen))
        layer.paste((0, 0, 0, 0), (0, y, layer.width, layer.height))
    return layer


def dressed(wd, clip, k, rs, box, zoom=3, wear=('scarf', 'glasses', 'hat'), look=None, mod=None):
    look, r = look or list(mod.LOOKS)[0], rs[k]
    K.size(r['px'] / 0.75)
    s = K.PX * zoom
    sheet = lambda: Image.new('RGBA', (int((box[2] - box[0]) * s), int((box[3] - box[1]) * s)))
    layers = [[], [], [], [], []]                                                # under it, on it, its glasses, hats, over everything
    for n in wear:
        got = hung(wd, n, mod, clip, k, rs)
        if got:
            layer, floor = [*got[2:], None, None][:2]
            layer = {None: 2, 0: 0, 1: 1, 2: 3, 3: 4}[layer]
            wd.lay(got[0], new := sheet(), got[1], box, zoom)
            layers[layer].append(cut_off(new, floor, r, box, zoom))
    sh = sheet()
    folder = O.out_dir(mod, 'frames', look, clip, f'x{zoom}') + f'/{k:03d}'
    for i, group in enumerate(layers):
        if i == 1:
            O.paste(sh, Image.open(folder + '.png').convert('RGBA'), r, box, zoom)
        if i == 4 and os.path.exists(folder + '-over.png'):
            O.paste(sh, Image.open(folder + '-over.png').convert('RGBA'), r, box, zoom)
        for g in group:
            sh.alpha_composite(g)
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



# --- the puddle of splash_play: not worn, but the game draws it the same way: under the duckling, in that scene alone -------------------------
def puddle(k):
    def scene(R):
        clip = duckling_puddle.CLIPS['puddle']
        s = duckling_puddle.model(clip.pose(clip.times()[k]))
        return s, list(s.groups)
    return dict(kind='neck', scene=scene, look=duckling_puddle.LOOKS['common'], anchor=(0, 0, 0), tall=0)


WET = [k for k, t in enumerate(duckling_puddle.CLIPS['puddle'].times()) if 0.1 < t < 2.6]
PUDDLE = {'puddle': puddle(WET[0]), **{f'puddle{k}': puddle(k) for k in WET}}


# --- for the game sheets --------------------------------------------------------------------------------------------------------------------
NOT_THEIRS = ('acorn_cap', 'acorn_pendant', 'shell_clip', 'kelp_scarf')                                # made for the squirrel and the otter alone
WEAR = {'beanie': ['hat'], 'glasses': ['glasses'], **{n: [n] for n in (*ITEMS, *W.ITEMS, *W2.ITEMS, *BORROWED) if n not in ('hat', *NOT_THEIRS)}, 'astronaut_helmet': ['astronaut_helmet+', 'astronaut_helmet-shine', 'astronaut_helmet']}
NAMES = [q[-1] for n, q in WEAR.items() if n != 'glasses']
WEAR_USES = ['ottsq_wardrobe', 'ottsq_wardrobe2', 'pu_wardrobe', 'rabhog_wardrobe', 'flat_wardrobe', 'kitten_wear', 'duckling_wear']
THEIR_OWN = dict(duckling=('bubble_scarf',), turtle=('swim_ring', 'rain_hat'))                        # what the shop sells to the other of the two


def worn_by(sp):
    """Everything the shop sells it, for a game sheet: the game's name, and its pieces here."""
    return {**{n: q for n, q in WEAR.items() if n not in THEIR_OWN[ART[sp]]}, **F.names(ART[sp])}


def sided(sp):
    return tuple(dict.fromkeys(n for n in (*W.SIDED, 'alice_band', *F.sided(ART[sp])) if n in worn_by(sp) and n != 'toy_sword'))      # the sword: see `hung`


if __name__ == '__main__':
    main(*sys.argv[1:])
