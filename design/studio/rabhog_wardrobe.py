"""Clothes with a front, as solids: the rabbit and hedgehog chat's share (three hoods' animals, the bonnet, the garden hat, two
neck things and the hedgehog's own), built the way ottsq_wardrobe.py builds its share, and everything all the chats made tried on the
rabbit, the lop (its hanging ears) and the hedgehog.

    python design/studio/rabhog_wardrobe.py turn rabbit|lop|hedgehog OUT.png [item ...]      each item at eight turns of the head
    python design/studio/rabhog_wardrobe.py worn rabbit|lop|hedgehog OUT.png clip:item,item[:every] ...
    python design/studio/rabhog_wardrobe.py fits rabbit|lop|hedgehog                        which poses cannot wear a thing, measured

Each builder takes a FIT, a head's measurements (ottsq_wardrobe.py says what they are); another animal needs only its own.
A hat lies over the rabbit's ears, as it does today: they move too much to have holes cut for them. The hedgehog's head is two
thirds the size of the others', so its clothes are built for a head of their size and then made smaller, line and all but the pen.
"""
import importlib
import math
import os
import sys
import types

import numpy as np
from PIL import Image, ImageDraw

import flat_wardrobe as F
import kit as K
import kit_export as E
import kit_out as O
import ottsq_wardrobe as W
import rabhog_sword
from kit import rot, unit, v3
from kitten_wear import SCARF, glasses
from ottsq_wardrobe import hat, loop, ring
from rabhog_wear import ITEMS as PLAIN, worn

LINE, SMALL = '#6B4A3A', 0.70                                            # the hedgehog's head beside the others'
SKULLS = dict(rabbit=[((0, 0, 0), (61.5, 48.5, 50))], hedgehog=[((0, 4, -8), (47, 41, 34)), ((0, 0, 4), (40, 28, 25))])


def skull(sp, k=1.0, last=0):
    def put(s, R):
        s.group('head', k=8)
        for c, r in SKULLS[sp][last:]:
            s.egg('head', R @ v3(c) / k, v3(r) / k, R)
    return put


FIT = dict(
    rabbit=dict(head=skull('rabbit'), dome=((0, 0, 0), (61.5, 48.5, 50)), side=61.0, ear=-5.0, brow=24.0, band=(2, -3), peak=(12, 40, -19), blade=0.70, perch=44.0, across=30.0, crown=48.5, neck=(29, 27, 7), chest=(29, 27, 26), tall=0.80, face=(59, 40), flat=45.0, hood=(75, 62, 61), trunk=[((0, -26, 0), (29, 27, 26)), ((0, -48, -16), (38, 38, 34))]),
    hedgehog=dict(head=skull('hedgehog', SMALL), dome=((0, 5, -7), (62, 53, 52)), side=60.0, ear=-3.0, brow=20.0, band=(10, 1), peak=(15, 38, -16), perch=43.0, across=28.0, crown=40.0, neck=(33, 6, 6), chest=(36, 32, 34), tall=0.62, face=(62, 45), flat=26, hood=(81, 69, 64), k=SMALL, bare=skull('hedgehog', SMALL, 1),
                  open=-12, around=(34, 27, -20), throat=dict(neck=(33, 15, 6), chest=(36, 32, 17), lie=(24, 24)), back=100, trunk=[((0, -11, -37), (57, 49, 43)), ((0, -40, -32), (50, 46, 44))]),
)
FIT['lop'] = {**FIT['rabbit'], 'glass': 8, 'cap': dict(side=30.0, ear=8.0)}          # no flaps on its aviator cap: the ears that hang there would be cut in two by them


def snouted(head):
    """The hedgehog's head with its snout, which stands out through the opening of a hood: without it the edge ran across its nose and mouth."""
    def put(s, R):
        head(s, R)
        s.limb('head', R @ v3(0, -10, 17), R @ v3(0, -13, 48), 21, 10.5, part='head')
        s.egg('head', R @ v3(0, -13.5, 56), (8.5, 7.5, 7.5), R)
    return put


# --- hoods: the whole head, the face looking out ----------------------------------------------------------------------------------------
def hood(s, R, f, more=None):
    r = v3(f['hood'])
    s.group('hood', k=4)
    s.egg('hood', R @ v3(0, 0, -5), r, R, part='hood', rest=((0, 0, 0), r), cut=[((0, 0, 1), f['flat'], 3.0)])      # flat in front, or from the side it covers the face
    if more:
        more(s, R, r)
    s.hollow(['hood'], R @ v3(0, f.get('open', -7), r[2] - 5), (*f['face'], r[2] * 0.95), R, part='in')


def dino(s, R, f):
    """Four spikes over the top, as today's; the middle two go on down its back."""
    r = v3(f['hood'])
    for row, (side, big, backs) in enumerate(((13, 1.0, (6, 48, 90)), (40, 0.86, (6,)))):
        for sd in (1, -1):
            for i, back in enumerate(backs):
                a, b = math.radians(sd * side), math.radians(back)
                n = v3(math.sin(a) * (1 - 0.35 * abs(math.sin(b))), math.cos(a) * math.cos(b), -math.cos(a) * math.sin(b))
                p = n * r + v3(0, 0, -5)
                m, g = unit(n / r), 'plate%d%d%d' % (row, i, sd)
                s.group(g, k=1)
                s.limb(g, R @ (p - m * 6), R @ (p + m * 21 * big), 13 * big, 2.4, flat=0.7, near=R @ v3(0, math.sin(b), math.cos(b)), part='plate')
    hood(s, R, f)


PLATES = ['plate%d%d%d' % (a, b, c) for a, n in ((0, 3), (1, 1)) for b in range(n) for c in (1, -1)]


def spots(q):
    return np.any([np.sum((q / np.linalg.norm(q, axis=1)[:, None] - unit(v3(p))) ** 2, 1) < s * s for p, s in
                   (((-1, 0.2, 0.25), .13), ((1, 0.02, 0.2), .11), ((-.75, .75, .1), .11), ((.8, .5, -.5), .14), ((-.7, .1, -.8), .16), ((.2, .3, -1), .13), ((.5, -.5, -.8), .14), ((-.9, -.45, -.1), .11))], axis=0)


def bear(s, R, f):
    r = v3(f['hood'])
    for sd in (1, -1):
        g, L = 'ear%d' % sd, R @ rot(sd * 14, 6, sd * 34)
        s.group(g, k=2)
        s.egg(g, R @ v3(sd * r[0] * 0.70, r[1] * 0.80, -4), (20, 20, 11), L, part='ear', rest=((0, 0, 0), (20, 20, 11)))
    hood(s, R, f)


def frog(s, R, f):
    r = v3(f['hood'])
    hood(s, R, f, lambda s, R, r: [s.egg('hood', R @ v3(sd * 27, r[1] - 2, 12), (18, 18, 17), R, part='hood', rest=((0, 60, 0), (18, 18, 17))) for sd in (1, -1)])
    for sd in (1, -1):
        g, L = 'eye%d' % sd, R @ rot(sd * 10, 8)
        s.group(g, k=1)
        s.egg(g, R @ v3(sd * 27, r[1] - 2, 12) + L @ v3(0, 1, 13), (13.5, 13.5, 8), L, part='eye', rest=((0, 0, 0), (13.5, 13.5, 8)))


disc = W.disc
DINO = K.Look('#86C9E8', {'in': '#C9E8F5', 'plate': '#F59A4A'}, [('#5FA8CF', ('hood',), spots)])
BEAR = K.Look('#B98A5A', {'in': '#E2C9A6'}, [('#E2C9A6', ('ear',), disc(11))])


# --- flowers: petals round a middle, facing `n` ----------------------------------------------------------------------------------------------
def flower(s, name, c, L, size, part, petals=5):
    s.group(name, k=0.8, plain=True)                                     # one line, round it all
    for i in range(petals):
        a = 2 * math.pi * i / petals + 0.3
        s.egg(name, c + L @ v3(math.cos(a), math.sin(a), 0) * size * 0.95, v3(0.70, 0.70, 0.40) * size, L, part=part)
    s.egg(name, c + L @ v3(0, 0, 0.30 * size), v3(0.60, 0.60, 0.45) * size, L, part='mid')


# --- the bonnet: a straw bowl on the back of the head, its brim standing up round the face, flowers on the brim, ribbons down the cheeks --------
def bonnet(s, R, f):
    (cx, cy, cz), r = f['dome']
    r = v3(r) + v3(7, 7, 7)
    s.group('ribbon', k=2)
    for sd in (1, -1):
        pts = [v3(sd * (f['side'] + 5 + 3 * math.sin(2.2 * u)), f['ear'] + 8 - 48 * u, 6 + 4 * u) for u in np.linspace(0, 1, 6)]
        for a, b in zip(pts, pts[1:]):
            s.limb('ribbon', R @ a, R @ b, 4.6, 4.6, flat=0.5, near=R @ v3(0, 0, 1), part='ribbon')
    s.group('bowl', k=3)
    way = unit(v3(0, -0.42, 1))
    s.egg('bowl', R @ v3(cx, cy, cz), r, R, part='bowl', rest=((0, 0, 0), r), cut=[(way, 4.0, 2.0), ((0, -1, 0), r[1] * 0.5, 2.0)])
    s.group('brim', k=3)
    n = 15
    arc = [math.radians(a) for a in np.linspace(-14, 194, n)]
    rim = [v3(cx + (r[0] + 1) * math.cos(a), cy + (r[1] - 4) * math.sin(a) + 2, cz + 3 + 13 * max(0.0, math.sin(a))) for a in arc]
    out = [p + unit(v3(math.cos(a) * 0.9, 0.75 * math.sin(a), 0.62)) * (9 + 9 * max(0.0, math.sin(a))) for p, a in zip(rim, arc)]
    for i in range(n):
        near = unit(np.cross(rim[min(n - 1, i + 1)] - rim[max(0, i - 1)], out[i] - rim[i]))
        s.limb('brim', R @ rim[i], R @ out[i], 11.5, 11.5, flat=0.36, near=R @ near, part='brim', rest=((i * 14.0, 0, 0), 14))
    for j, (i, p) in enumerate(((9, 'pink'), (7, 'white'), (5, 'lilac'))):
        q = rim[i] * 0.45 + out[i] * 0.55 + v3(0, 5, 6)
        flower(s, 'fl%d' % j, R @ q, R @ rot(math.degrees(math.cos(arc[i])) * 0.4, 38), 8.6, p)


BONNET = K.Look('#FCEFC0', {'ribbon': '#F7A8C4', 'pink': '#F7A8C4', 'white': '#FFFFFF', 'lilac': '#C8A8FF', 'mid': '#FFD84D'},
                [('#E2C27A', ('brim',), lambda q: (np.abs(q[:, 0] % 28 - 14) < 1.7) & (q[:, 1] > 1) & (q[:, 1] < 13)), ('#E2C27A', ('bowl',), lambda q: (np.abs(q[:, 2] % 17 - 8.5) < 1.2))])


# --- the garden hat: a wide straw brim, a low crown, a green band and two carrots tucked in it -------------------------------------------------
def garden(s, R, f):
    y, w = f['perch'] - 7, f['side'] * 1.22
    s.group('brim', k=2)
    s.egg('brim', R @ v3(0, y, 0), (w, 5.0, w * 0.90), R, part='brim', rest=((0, 0, 0), (w, 5, w * 0.9)))
    s.group('crown', k=3)
    s.egg('crown', R @ v3(0, y, 0), (43, 32, 41), R, part='crown', rest=((0, 0, 0), (43, 32, 41)), cut=[((0, -1, 0), 0.0)])
    for i, (a, tip) in enumerate(((36, 26), (62, -14))):
        a = math.radians(a)
        n = v3(math.cos(a), 0, math.sin(a))
        c, L = v3(43 * n[0], y + 13, 41 * n[2]) + n * 4, rot(0, 0, tip)
        g = 'carrot%d' % i
        s.group(g, k=1)
        s.limb(g, R @ (c + L @ v3(0, 7, 0)), R @ (c + L @ v3(0, -13, 0)), 6.4, 1.8, part='carrot')
        s.group('top%d' % i, k=1)
        for b in (-24, 8, 36):
            s.limb('top%d' % i, R @ (c + L @ v3(0, 11, 0)), R @ (c + L @ v3(0, 11, 0) + L @ rot(0, 0, b) @ v3(0, 12, 0)), 2.6, 2.2, part='top')


def weave(q):
    a = np.degrees(np.arctan2(q[:, 0], q[:, 2]))
    d = np.hypot(q[:, 0], q[:, 2])
    return (np.abs((a + 0.25 * d) % 14 - 7) < 60 / np.maximum(d, 20)) & (np.abs(d % 16 - 8) < 4.5) & (d > 46)


GARDEN = K.Look('#F2D58A', {'carrot': '#F59A4A', 'top': '#6CC27A'}, [('#D9B45A', ('brim',), weave), ('#86D9B0', ('crown',), lambda q: (q[:, 1] > 6) & (q[:, 1] < 14.5))])


def shut(it):
    """A hood on a rolled up hedgehog: no face looks out, and the hole for one was an empty brown patch."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        del s.groups['head']
        for g in s.groups.values():
            g.bites.clear()
        return s, keep
    return dict(it, scene=scene)


def over(build, look, keep, nosed=False):
    """A hat that goes on over the quills: only the face is in its way."""
    return lambda f: hat(build, look, keep)({**f, 'head': snouted(f['bare']) if nosed and 'bare' in f else f.get('bare', f['head'])})


def necklace(build, look, keep):
    def item(fit):
        def scene(R):
            s = K.Scene()
            s.group('trunk', k=8)
            for c, q in fit['trunk']:
                s.egg('trunk', R @ v3(c), q, R)
            build(s, R, fit)
            return s, keep
        return dict(kind='neck', scene=scene, look=look, anchor=(0, 0, 0), tall=fit['tall'])
    return item


def sweat(s, R, f):
    """A band right round the head, with a stripe. The flat drawing is only its front: from the side it was a strip stuck on. The far side of it
    is left out: with the head bent it stood up behind the ears as a second ring."""
    from pu_wardrobe import in_front
    (cx, cy, cz), r = f['dome']
    y, out = f['brow'] + f['band'][0], f['band'][1]
    q = math.sqrt(1 - ((y - cy) / r[1]) ** 2)
    s.group('band', k=0.6)
    for d in (-3.5, 3.5):
        in_front(s, 'band', R, y + d, r[0] * q + out, r[2] * q + out, cz, 5, 6.5, 'band')
    in_front(s, 'band', R, y + 1, r[0] * q + out + 4.5, r[2] * q + out + 4.5, cz, 5, 3.4, 'stripe')


def visor(s, R, f):
    """pu_wardrobe.py's, higher up and its peak shorter and more level: these two have their eyes close under it, and it lay over them."""
    from pu_wardrobe import about, in_front
    y = f['brow'] + f['peak'][0]
    rx, rz, z = about(f, y, 1.5)
    s.group('band', k=1)
    in_front(s, 'band', R, y, rx, rz, z, 3, 6.0, 'band')
    s.group('peak', k=2)
    size = (rx * 0.74, 4.5, f['peak'][1])
    s.egg('peak', R @ v3(0, y - 1, z + rz * 0.62), size, R @ rot(0, f['peak'][2]), part='peak', rest=((0, 0, 0), size), cut=[((0, 0, -1), -10.0)])


SWEAT = K.Look('#FFFFFF', {'stripe': '#5EA8F2'})


def astronaut(s, R, f):
    """ottsq_wardrobe2.py's collar, small enough to sit on these necks and shut underneath: theirs hung round a rabbit like a hoop."""
    (cx, cy, cz), r = f['dome']
    G = max(r[0], r[1]) + 22 + f.get('glass', 0) * 0.5
    s.group('collar', k=2)
    s.egg('collar', R @ v3(0, cy - G * 0.76, cz), (G * 0.52, 5, G * 0.52), R, part='seal')
    loop(s, 'collar', ring(R, G * 0.55, cy - G * 0.76, G * 0.55, cz, G * 0.05, n=23), 6.5, 'collar')
    s.group('button', k=1)
    s.egg('button', R @ v3(G * 0.30, cy - G * 0.80, cz + G * 0.49 + 8), (5, 5, 4.5), R, part='button')


def seal(f):
    """The rim of the hole in the glass that a tall ear stands out through."""
    def scene(R):
        s = K.Scene()
        s.group('head', k=1)
        s.limb('head', R @ v3(0, -30, 0), R @ v3(0, 9, 0), 14.5, 14.5, flat=0.42, near=R[:, 2])
        s.group('seal', k=1)
        loop(s, 'seal', ring(R, 17.5, 0, 9.5, 0, 0, n=23), 3.6, 'seal')
        return s, ['seal']
    return dict(kind='neck', scene=scene, look=K.Look('#E8EEF7'), anchor=(0, 0, 0), tall=f['tall'])


def eared(head):
    """The lop's head with its hanging ears: a band goes round under them, and across them it was a bar with two blunt ends."""
    import rabbit_model as M

    def put(s, R):
        head(s, R)
        for sd in (1, -1):
            for a, b in zip(M.LOP, M.LOP[1:]):
                s.limb('head', R @ (v3(a) * v3(sd, 1, 1)), R @ (v3(b) * v3(sd, 1, 1)), 13, 13, flat=0.6, near=R @ unit(v3(sd * 0.45, 0.4, 0.85)))
    return put


def under_ears(build, f):
    """That band on the lop: only as much of it as is between its ears, or a crumb of it stood out behind the far one."""
    it = build({**f, 'head': eared(f['head'])})

    def scene(R, first=it['scene']):
        s, keep = first(R)
        s.groups['band'].forms[:] = [q for q in s.groups['band'].forms if float((R.T @ q.c)[2]) > 8]
        return s, keep
    return dict(it, scene=scene)


def sealed(r, left, ear, short=11.0):
    """The record to hang that rim by: where the ear goes through the glass, r being the lifted one, as the glass has it. An ear that is all inside
    keeps it near its tip: put on and taken off, it blinked at every beat of the ears."""
    pts = [v3(p) * v3(-1 if left else 1, 1, 1) for p in r['bones']['ear ' + ear]]
    c, G = np.array(W.seen(r, 'head')[:2]), real(FIT['rabbit'])['bubble'] - 3
    long = np.cumsum([0.0] + [np.linalg.norm(q - p) for p, q in zip(pts, pts[1:])])
    along = lambda d: v3([np.interp(d, long, [p[i] for p in pts]) for i in range(3)])
    ds = np.linspace(4.0, long[-1] - short, 40)
    d = next((d for d in ds if np.linalg.norm((K.camera() @ along(d))[:2] - c) > G), ds[-1])
    at, u = along(d), unit(along(min(d + 5, long[-1])) - along(d - 4))
    return dict(r, neck=[*(round(float(v), 2) for v in at), 13, 0.0, math.degrees(math.asin(np.clip(u[2], -1, 1))), math.degrees(math.atan2(u[0], u[1]))], leans=True)


def mostly(rs, k, says, loop):
    """What says(r) is for most of the five pictures round this one: a thing changed for a single picture blinks."""
    n = len(rs)
    near = [rs[(k + d) % n if loop else min(n - 1, max(0, k + d))] for d in (-2, -1, 0, 1, 2)]
    return sum(bool(says(r)) for r in near) > 2


SEALS = {'astronaut_helmet-earl': 'left', 'astronaut_helmet-earr': 'right'}


def names(wd, sp):
    """ottsq_wardrobe.py's, and the rims round the rabbit's ears are pieces of the helmet."""
    out = {n: q for n, q in W.names(wd, sp).items() if n not in SEALS}
    if sp == 'rabbit':
        out['astronaut_helmet'] = [*out['astronaut_helmet'], *SEALS]
    return out


ASTRO = K.Look('#E8EEF7', {'button': '#E4505C', 'seal': '#B4BFD0'})
PEARLS = 13                                                                     # fewer and fatter than the others wear: on these small necks theirs were all outline, a brown spring


# --- neck ----------------------------------------------------------------------------------------------------------------------------------------
def band(s, R, f, g='scarf', thick=9.5):
    (rx, rz, z), drop = f.get('around', (*f['neck'][:2], 2)), f['neck'][2]
    s.group(g, k=4)
    loop(s, g, ring(R, rx, -drop, rz, z, 4, 17), thick, g)


def carrot_scarf(s, R, f):
    """An orange scarf whose end is a carrot, its green leaves at the bottom."""
    rx, rz, drop = f['neck']
    band(s, R, f)
    a, b = v3(rx * 0.42, -drop - 7, rz + 6), v3(rx * 0.52, -drop - 27, rz + 3)
    s.group('leaf', k=1)
    for t in (-38, 0, 38):
        s.limb('leaf', R @ (b + v3(0, -4, 0)), R @ (b + v3(0, -4, 0) + rot(0, 0, t) @ v3(0, -12, 0)), 4.0, 3.4, part='leaf')
    s.group('end', k=2)
    s.limb('end', R @ a, R @ b, 7.4, 10.2, flat=0.6, near=R @ v3(0, 0, 1), part='end', rest=((0, 0, 0), 30))


CARROT = K.Look('#F59A4A', {'leaf': '#6CC27A'}, [('#D9762B', ('scarf',), lambda q: q[:, 0] % 14 < 2.4), ('#D9762B', ('end',), lambda q: (q[:, 1] % 9 < 2.2) & (q[:, 0] < 3))])


def capelet(s, R, f, t=0.0):
    """The front of the hedgehog's cape. t: 1 on all fours, where there is only the floor under its chin: the collar and the clasp."""
    rx, rz, drop = f['neck']
    s.group('cape', k=8)
    for i, a in enumerate(np.linspace(-0.12, math.pi + 0.12, 9)):
        if 2 < i < 6:                                                    # open in front, over its shoulders: all the way round it was a skirt
            continue
        n = v3(math.cos(a), 0, math.sin(a))
        p, q = v3(rx * n[0], -drop, rz * n[2]), v3((rx + 17 * (1 - t)) * n[0], -drop - (33 - 5 * abs(n[0])) * (1 - t), (rz + 9 * (1 - t)) * n[2])
        s.limb('cape', R @ p, R @ q, 6.0, 9.0, part='cape', flat=0.6, near=R @ unit(n + v3(0, 0.3, 0.2)), rest=((-44 + 11.0 * i, 22, 0), 34))
    if t == 1:
        del s.groups['cape']
    s.group('collar', k=1)
    loop(s, 'collar', ring(R, rx + 1, -drop + 1, rz + 2, 0, 5), 4.8, 'collar')
    s.group('pin', k=1)
    s.egg('pin', R @ v3(0, -drop - 7, rz + 11), (11, 11, 4), R, part='pin', rest=((0, 0, 0), (12, 12, 4)))


STEPS = [i / (W.STEPS - 1) for i in range(1, W.STEPS)]                           # from upright to all fours

# The hedgehog's cape over its quills: an egg round its back, in its own measure from the record's `chest` (whose z runs up its spine and y out of its back).
BACK = dict(at=(0, 21, 0), r=(45, 43, 50), hem=-4.0, front=36.0)
SPOTS = ((8, -14), (30, 12), (-26, 14), (52, -18), (-50, -16), (4, 38), (-8, -44), (34, -46), (-38, -42), (62, 14), (-66, 12))      # its stars: degrees round from its spine, and how far up it


def back(f):
    k = f['k']
    at, r, hem, front = v3(BACK['at']) / k, v3(BACK['r']) / k, BACK['hem'] / k, BACK['front'] / k

    def starry(q):
        out = np.zeros(len(q), bool)
        for b, z in SPOTS:                                               # each in the plane of the cloth where it is, or those on its rump were smeared
            up = z / k * 0.8
            wide = math.sqrt(1 - (up / r[2]) ** 2)
            p = v3(r[0] * wide * math.sin(math.radians(b)), r[1] * wide * math.cos(math.radians(b)), up)
            n = unit(p / r ** 2)
            x = unit(np.cross(v3(0, 0, 1), n))
            d = q - p
            out |= W.star(np.stack([d @ x * 0.95, d @ np.cross(n, x) * 0.95, np.ones(len(q))], 1)) & (np.sum(d * d, 1) < 400)
        return out
    edge = lambda q: (q[:, 1] < hem + 5) | (q[:, 2] > front - 6)

    def scene(R):
        s = K.Scene()
        s.group('body', k=8)
        s.egg('body', R @ at, r - 5, R)
        s.group('cape', k=4)
        s.egg('cape', R @ at, r, R, part='cape', rest=((0, 0, 0), r), cut=[(v3(0, -1, 0), -hem, 2.0), (v3(0, 0, 1), front, 2.0)])
        return s, ['cape']
    return dict(kind='neck', scene=scene, look=K.Look('#4B4C9A', {}, [('#FFF0C2', ('cape',), starry), ('#E9E4F7', ('cape',), edge)]), anchor=(0, 0, 0), tall=f['tall'])


def tucked(it, f, hangs, t, short=0.30, lean=0.15):
    """What hangs down in front of it, for a rabbit on all fours: seen from the side it stood clear of the chest like one more leg, and its end was cut
    off at the floor. It is shorter, and lies back against the chest. A knot behind is seen from behind only: from the side it was a brown crumb."""
    y0 = -f['neck'][2] - 4

    def to(R, p):
        q = R.T @ np.asarray(p, float)
        d = max(0.0, y0 - q[1])
        return R @ v3(q[0], q[1] + d * short * t, q[2] - d * lean * t)

    def scene(R, first=it['scene']):
        s, keep = first(R)
        for q in [q for g in hangs if g in s.groups for q in s.groups[g].forms]:
            if q.kind == 'egg':
                q.c = to(R, q.c)
                continue
            a, b = to(R, q.c), to(R, q.c + q.R[:, 1] * q.L)
            q.c, q.R, q.L = a, K.aim(b - a, q.R[:, 2]), max(float(np.linalg.norm(b - a)), 0.01)
            e = min(max((q.ra - q.rb) / q.L, -0.95), 0.95)
            q.tan = e / math.sqrt(1 - e * e)
        return s, [g for g in keep if g != 'ends' or K.camera()[2] @ R[:, 2] < -0.2]
    return dict(it, scene=scene)


def closer(it, t, far=11.0):
    """The cape's collar and clasp drawn in to the chest of a rabbit on all fours: from the side they stood out before it like a rod."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        for q in s.groups['collar'].forms + s.groups['pin'].forms:
            q.c = q.c - R[:, 2] * far * t * abs(R[0, 2]) * max(0.0, float((R.T @ q.c)[2])) / 27
        return s, keep
    return dict(it, scene=scene)


def upper(it, R):
    """The half of a cape that is uppermost on a rabbit lying on its side: the other half is under it, and came out as a scrap cut flat at the floor."""
    s, _ = it['scene'](R)
    s.groups['cape'].forms[:] = [q for q in s.groups['cape'].forms if float((R.T @ q.c)[0]) < -4]
    return s, ['cape']


TUCKED = dict(bandana=('point',), necktie=('blade', 'knot'), scarf=('end',), carrot_scarf=('end', 'leaf'))


def lei(s, R, f, n=9, size=0.31, face=0.75, low=7):
    """duckling_wardrobe.py's, its flowers turned up to us: this neck bows so far forward that they were seen from their edges, a row of scraps."""
    rx, rz, drop = f['neck']
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        c = v3((rx + 5) * math.cos(a), -drop - low * max(0.0, math.sin(a)) ** 2, (rz + 5) * math.sin(a))
        flower(s, 'f%d' % i, R @ c, R @ K.aim(v3(0, 1, -0.3), v3(math.cos(a), face, math.sin(a))), size * rx, 'p%d' % (i % 4))


def scarf(s, R, f):
    rx, rz, drop = f['neck']
    band(s, R, f)
    s.group('end', k=3)
    s.limb('end', R @ v3(-rx * 0.45, -drop - 6, rz + 5), R @ v3(-rx * 0.58, -drop - 30, rz + 2), 8.0, 10.0, flat=0.55, near=R @ v3(0, 0, 1), part='end', rest=((0, 0, 0), 32))


def daisies(s, R, f):
    rx, rz, drop = f['neck']
    s.group('stem', k=1)
    pts = [v3((rx + 5) * math.cos(a), -drop - 6 - 7 * max(0.0, math.sin(a)) ** 2, (rz + 7) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 23)]
    loop(s, 'stem', [R @ p for p in pts], 2.4, 'stem')
    for i in range(9):
        a = 2 * math.pi * (i + 0.25) / 9
        n = v3(math.cos(a), 0.12, math.sin(a))
        c = v3((rx + 7) * math.cos(a), -drop - 6 - 7 * max(0.0, math.sin(a)) ** 2, (rz + 9) * math.sin(a))
        flower(s, 'd%d' % i, R @ c, R @ K.aim(v3(0, 1, 0), n), 7.0, 'white', 6)


DAISY = K.Look('#6CC27A', {'white': '#FFFFFF', 'mid': '#FFD84D'})


# --- the hedgehog's own: things stuck on its quills --------------------------------------------------------------------------------------------------
def apple(s, R, f):
    c = v3(36, f['perch'] + 6, 6)
    s.group('apple', k=5)
    s.egg('apple', R @ (c + v3(-4, 0, 0)), (15, 16.5, 15), R @ rot(0, 0, -8), part='apple', rest=((-4, 0, 0), (15, 16.5, 15)))
    s.egg('apple', R @ (c + v3(5, 0, 0)), (14, 16, 15), R @ rot(0, 0, 10), part='apple', rest=((5, 0, 0), (14, 16, 15)))
    s.group('stalk', k=1)
    s.limb('stalk', R @ (c + v3(1, 13, 0)), R @ (c + v3(4, 25, 0)), 2.4, 2.0, part='stalk')
    s.group('leaf', k=1)
    s.egg('leaf', R @ (c + v3(14, 22, 1)), (10, 5, 3.4), R @ rot(0, 0, 14), part='leaf')


APPLE = K.Look('#E4505C', {'stalk': LINE, 'leaf': '#7FCF86'}, [('#F9C7CB', ('apple',), lambda q: (((q[:, 0] + 9) / 3.6) ** 2 + ((q[:, 1] - 6) / 5.5) ** 2 < 1) & (q[:, 2] > 0))])


def leaves(s, R, f):
    for g, x, z, t, r in (('back', -26, 2, -34, 1.4), ('front', -30, 7, 18, 1.4)):
        L, c = R @ rot(-12, 14, t), R @ v3(x, f['perch'] + 5, z)
        s.group(g, k=2)
        s.limb(g, c, c + L @ v3(0, 13, 0) * r, 3.0, 10.5 * r, flat=0.32, near=L[:, 2], part=g, rest=((0, 0, 0), 13))
        s.limb(g, c + L @ v3(0, 13, 0) * r, c + L @ v3(0, 33, 0) * r, 10.5 * r, 1.6, flat=0.32, near=L[:, 2], part=g, rest=((0, 13, 0), 20))


rib = lambda q: ((np.abs(q[:, 0]) < 1.1) | (np.abs((q[:, 1] - np.abs(q[:, 0]) * 0.8) % 8 - 4) < 0.8)) & (q[:, 1] > 2) & (q[:, 2] > 0)
LEAVES = K.Look('#F59A4A', {'front': '#F2C14E'}, [('#C96F28', ('back',), rib), ('#C9902A', ('front',), rib)])

hoodish = ['hood']
ITEMS = dict(W.ITEMS, aviator_cap=over(W.aviator, W.AVIATOR, W.LENS), baseball_cap=over(W.cap, W.CAP, ['cap', 'button', 'peak']), confetti_crown=over(W.crown, W.CROWN, ['points', 'base'] + ['gem%d' % i for i in range(8)]), bow_tie=necklace(W.bow_tie, W.BOW, ['bow', 'knot']),
             frog_hood=over(frog, W.HOOD, ['hood', 'eye1', 'eye-1'], True), dino_hood=over(dino, DINO, PLATES + ['hood'], True), bear_hood=over(bear, BEAR, ['ear1', 'ear-1', 'hood'], True),
             flower_bonnet=over(bonnet, BONNET, ['ribbon', 'bowl', 'brim'] + ['fl%d' % i for i in range(3)]),
             garden_hat=hat(garden, GARDEN, ['brim', 'crown', 'carrot0', 'top0', 'carrot1', 'top1']), carrot_scarf=necklace(carrot_scarf, CARROT, ['scarf', 'leaf', 'end']),
             scarf=necklace(scarf, SCARF, ['scarf', 'end']), daisy_chain=necklace(daisies, DAISY, ['stem'] + ['d%d' % i for i in range(9)]),
             quill_apple=hat(apple, APPLE, ['apple', 'stalk', 'leaf']), autumn_leaves=hat(leaves, LEAVES, ['back', 'front']))
FOR = dict(rabbit=('aviator_cap', 'garden_hat', 'frog_hood', 'dino_hood', 'bear_hood', 'flower_bonnet', 'disco_headphones', 'confetti_crown', 'baseball_cap', 'scarf', 'carrot_scarf', 'daisy_chain', 'bow_tie'),
           hedgehog=('aviator_cap', 'quill_apple', 'autumn_leaves', 'frog_hood', 'dino_hood', 'bear_hood', 'flower_bonnet', 'disco_headphones', 'confetti_crown', 'baseball_cap', 'scarf', 'bow_tie'))


def smaller(item, k):
    """The same thing for a head k times the size: every form and place, but not the markings' own measure or the pen."""
    def scene(R):
        s, keep = item['scene'](R)
        for g in s.groups.values():
            g.k *= k
            for f in g.forms + g.bites:
                f.c = f.c * k
                if f.kind == 'egg':
                    f.r, f.cut = f.r * k, [(n, d * k, b * k) for n, d, b in f.cut]
                else:
                    f.L, f.ra, f.rb = f.L * k, f.ra * k, f.rb * k
        s.line = K.LINE * 0.78
        return s, keep
    return dict(item, scene=scene, anchor=tuple(k * v for v in item['anchor']))


def spectacles(D, sh, r, px, s):
    """The kitten's glasses; a far lens goes when the eye behind it does, or it hangs in the air past the cheek."""
    e = r.get('eyes', {})
    e = {k: v for k, v in e.items() if v[3] > 0.52 or len(e) == 1}
    glasses(D, sh, {**r, 'eyes': e}, px, s)
    if len(e) == 1:                                                      # side on: the arm that goes back to the ear, and the start of the bridge, or it is a monocle
        (k, q), = e.items()
        way, size, a = (1 if k == 'l' else -1), r['head'][3] / 90, math.radians(r['head'][6])
        big = Image.new('RGBA', (sh.width * 3, sh.height * 3))
        lens = 25 * size * (0.25 + 0.75 * min(1, q[3]))
        at = lambda u, v: tuple(3 * c for c in px(q[0] + u * math.cos(a) + v * math.sin(a), q[1] - u * math.sin(a) + v * math.cos(a)))
        ink = dict(fill=(0x5B, 0x3A, 0x8C, 255), width=max(2, round(4.2 * s * 3)))
        D.Draw(big).line([at(-way * lens, 3), at(-way * (lens + 34 * size), 9)], **ink)
        D.Draw(big).line([at(way * lens, 1), at(way * (lens + 7 * size), 4)], **ink)
        sh.alpha_composite(big.resize(sh.size, Image.LANCZOS))


STUCK = ('feather_clip', 'carrot_clip', 'cherry_clip', 'heart_clip')


class Clothes(W.Own):
    def view(self, name, yaw, pitch, zoom):
        """A clip on the side of the head is never seen edge on: a feather was one thin line."""
        got, it = super().view(name, yaw, pitch, zoom), self.items[name]
        if it.get('flat') not in STUCK or (name, yaw, pitch, zoom, 'wide') in self.views:
            return self.views.get((name, yaw, pitch, zoom, 'wide'), got)
        at, way = F.base(it)[2:]
        M = rot(0, pitch) @ rot(yaw)
        was = min(1.0, max(0.3, abs((M @ way)[2]) / max(0.35, way[2]))) if way is not None else 1.0
        if was < 0.62:
            im, x, y = got
            u, off = 0.62 / was, float((M @ (at - v3(it['anchor'])))[0])
            got = im.resize((max(1, round(im.width * u)), im.height), Image.LANCZOS), off + (x - off) * u, y
        self.views[name, yaw, pitch, zoom, 'wide'] = got
        return got

    def place(self, name, r):
        """And it stays on a head that has only just turned past it: the head's outline cut the clip off and left the feather in the air."""
        got, it = super().place(name, r), self.items[name]
        if got and got[5] and it.get('flat') in STUCK:
            there = rot(0, got[1]) @ rot(got[0]) @ (F.base(it)[2] - v3(it['fit']['dome'][0]))
            got = (*got[:5], there[2] < -0.75 * it['fit']['dome'][1][2])
        return got

    back = 999                                                           # a neck behind so many degrees of turned head is hidden by the quills

    def lay(self, name, sh, r, box, zoom, at=(0, 0)):
        """As kit_wear's, but the end of a scarf lies on the floor and does not go through it."""
        if self.items[name]['kind'] == 'neck' and ('neck' not in r or name != 'star_cape+' and abs(r['head'][4]) > self.back):      # no neck: a shut ball
            return None
        if self.items[name]['kind'] != 'neck' and name != 'astronaut_helmet' or name == 'toy_sword' or not any(f[3] for f in r['feet'].values()):
            return super().lay(name, sh, r, box, zoom, at)
        layer = Image.new('RGBA', sh.size)
        super().lay(name, layer, r, box, zoom, at)
        low = round(at[1] + (box[3] + 5) * K.PX * zoom)
        layer.paste((0, 0, 0, 0), (0, low, sh.width, sh.height))
        edge = (0, max(0, low - max(1, round(K.LINE * K.PX * zoom))), sh.width, low)      # and it has an edge there like any other
        if edge[3] > edge[1]:
            q = layer.crop(edge)
            layer.paste(Image.merge('RGBA', (*Image.new('RGB', q.size, K.INK).split(), q.getchannel('A'))), edge[:2])
        sh.alpha_composite(layer)


def chinned(it):
    """The hedgehog's chin is right on its neck: it hides the far side of a ring there, which looked like a plate held under it."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        s.group('chin', k=1)
        s.egg('chin', R @ v3(0, 14, -8), v3(37, 26, 22), R)
        return s, keep
    more = {k: [chinned(q) for q in it[k]] for k in ('shapes', 'ends', 'down', 'steps') if k in it}
    return dict(it, scene=scene, **more, **({'low': chinned(it['low'])} if 'low' in it else {}))


def real(fit):
    """A FIT in the critter's own units."""
    k = fit.get('k', 1.0)
    r = fit['dome'][1]
    return dict(fit, bubble=k * (max(r[0], r[1]) + 22 + fit.get('glass', 0)), dome=tuple(tuple(k * v for v in q) for q in fit['dome']), crown=k * fit['crown'])


def theirs(fit):
    """What the other three chats made as solids, from these measurements alone."""
    import duckling_wardrobe
    import ottsq_wardrobe2 as two
    import pu_wardrobe
    f = dict(fit, **{'tuft': 0.0, 'hair': 0.0, **fit.get('throat', {})})
    out = {n: it(f) for n, it in two.ITEMS.items()}
    out.update({n: m.ITEMS[n](f) for m, names in ((pu_wardrobe, W.PU), (duckling_wardrobe, W.DUCK)) for n in names})
    out.update({n: W.standing(out[n], f) for n in ('santa_hat', 'moon_nightcap')})
    out.update({n: pu_wardrobe.walking_away(out[n], gone) for n, gone in dict(bandana=('point',), necktie=('blade', 'knot')).items()})
    f = {**f, 'trunk': fit['trunk']}
    out['pearl_necklace'] = necklace(duckling_wardrobe.beads(PEARLS, 9.4, ['pearl']), K.Look('#F3ECFA', {}, [('#FFFFFF', None, duckling_wardrobe.SHINE(9.4))]), ['b%d' % i for i in range(PEARLS)])(f)
    out['astronaut_helmet'], out['sweatband'] = hat(astronaut, ASTRO, ['collar', 'button'])(f), hat(sweat, SWEAT, ['band'])(f)
    out['cowboy_hat'] = pu_wardrobe.brim(two.ITEMS['cowboy_hat']({**f, 'head': fit.get('bare', fit['head'])}), f)
    out['visor'] = hat(visor, pu_wardrobe.VISOR, ['band', 'peak'])(f)
    if 'glass' in f:                                                     # the lop
        out['visor'], out['sweatband'] = under_ears(hat(visor, pu_wardrobe.VISOR, ['band', 'peak']), {**f, 'peak': (14, 41, -32)}), under_ears(hat(sweat, SWEAT, ['band']), f)
    if 'bare' in fit:                                                    # these go on over the quills, or from behind they came up through the crown and the hat was in two pieces
        g = {**f, 'head': fit['bare']}
        out.update({n: two.ITEMS[n](g) for n in ('viking_helmet', 'knight_helmet', 'tricorn', 'jester_hat')}, pirate_bandana=duckling_wardrobe.ITEMS['pirate_bandana'](g), sweatband=hat(sweat, SWEAT, ['band'])(g))
        out.update({n: W.standing(duckling_wardrobe.ITEMS[n](g), g) for n in ('santa_hat', 'moon_nightcap')})
    else:
        out['lucky_charm'] = dict(out['lucky_charm'], upper=out['lucky_charm']['low'])
        for n in ('bandana', 'necktie'):
            out[n] = dict(out[n], steps=[tucked(out[n], f, TUCKED[n], t) for t in STEPS])
        lie = W.necklace(two.cape(0), two.CAPE, two.FOLDS, bare=True)(f)      # on its side it lies on its cape: that is behind it, and only the collar and the clasp before
        out['star_cape'] = dict(out['star_cape'], shapes=[closer(q, t) for q, t in zip(out['star_cape']['shapes'], STEPS)], behind=dict(lie, scene=lambda R: (lie['scene'](R)[0], ['cape'])), upper=dict(lie, scene=lambda R: upper(lie, R)), beside=dict(out['star_cape'], scene=lambda R, first=out['star_cape']['scene']: (first(R)[0], ['collar', 'pin'])))
    if 'throat' in fit:                                                  # quills down its back: a cape goes over its shoulders and stops there, as today's
        short = lambda t: necklace(lambda s, R, f: capelet(s, R, f, t), two.CAPE, ['cape', 'collar', 'pin'][t == 1:])({**f, 'trunk': fit['trunk']})
        out['star_cape'] = dict(short(0), steps=[short(t) for t in STEPS])
        L = duckling_wardrobe.LEI
        out['lei'] = dict(necklace(lei, L, ['f%d' % i for i in range(9)])(f), steps=[necklace(lambda s, R, f, t=t: lei(s, R, f, 9, 0.31 - 0.085 * t, 0.75 - 0.3 * t, 7 - 5 * t), L, ['f%d' % i for i in range(9)])(f) for t in STEPS])
        out = {n: chinned(it) if it['kind'] == 'neck' else it for n, it in out.items()}
        out['star_cape']['behind'] = back(fit)
    return out


def wardrobe(sp, names=None):
    """names: only these of the solid things, and none of the flat drawings."""
    import ottsq_wardrobe2 as two
    fit, kind = FIT[sp], 'rabbit' if sp == 'lop' else sp
    items = theirs(fit)
    items.update({n: ITEMS[n]({**fit, **fit.get('cap', {})} if n == 'aviator_cap' else fit) for n in FOR[kind]})
    if 'bare' not in fit:
        items.update({n: dict(items[n], steps=[tucked(items[n], fit, TUCKED[n], t) for t in STEPS]) for n in ('scarf', 'carrot_scarf')})
    else:
        items.update({n: dict(items[n], beside=shut(items[n])) for n in ('frog_hood', 'dino_hood', 'bear_hood')})
    items = {n: it for n, it in items.items() if not names or n in names}
    items.update({f'{n}-{i + 1}': q for n, it in items.items() for i, q in enumerate(it.get('shapes', it.get('steps', ())))})
    items.update({n + tag: it[key] for n, it in list(items.items()) for tag, key in (('+', 'behind'), ('-0', 'beside'), ('-9', 'upper')) if key in it})
    if 'k' in fit:
        items = {n: smaller(it, fit['k']) for n, it in items.items()}
    if sp in rabhog_sword.HELD and not (names and 'toy_sword' not in names):
        items = {n: it for n, it in items.items() if not n.startswith('toy_sword')}
        items['toy_sword'] = rabhog_sword.item(kind, real(fit).get('tall', 1.0))       # in its paws, on its back or on the ground; or on a red strap, as theirs() has it
    if 'astronaut_helmet' in items:
        items['astronaut_helmet+'] = two.glass({**real(fit), 'dome': ((0, 0, 0), (real(fit)['bubble'] - 22,) * 3)})
        if kind == 'rabbit':
            items.update({n: seal(fit) for n in SEALS})
    w = Clothes({**PLAIN.get(sp, PLAIN['rabbit']), 'glasses': dict(kind='face', draw=spectacles), **items, **({} if names else {n: it for n, it in F.items(kind, real(fit)).items() if n not in items})})
    w.back, w.floor, w.lows, w.middles = fit.get('back', w.back), -999.0, {}, {}
    return w


LEVEL = ('stand', 'back', 'bound', 'tuck', 'crouch', 'flat', 'nap', 'loaf', 'walking', 'bow', 'stare-a', 'air')      # on all fours in these


def set_back(r, t, far=9.0):
    if not t or 'neck' not in r:
        return r
    x, y, z, w, yaw, *more = r['neck']
    a = math.radians(yaw)
    return dict(r, neck=[x - t * far * math.sin(a), y, z - t * far * math.sin(a) ** 2 * math.cos(a), w, yaw, *more])


FAR_SIDE = ('quill_apple', 'bow', 'heart_clip', 'cherry_clip')
LESS = (3, 5)                                                             # how far below the glass its collar stays: a rabbit, a hedgehog


def lifted(r, f, less=0.0):
    """The astronaut's bubble is much bigger than its head: near the floor it stands on the floor, where it was sliced off level."""
    low = min(24.0, max(0.0, f['bubble'] - 5 - r['head'][1]))
    up = max(0.0, low - less)
    x, y, z, w, yaw, pitch, tilt = r['head']
    if less:                                                             # its collar lies level there, whichever way the head nods in it: tipped, its front went through the floor
        pitch *= 1 - min(1.0, low / 10)
    top = v3(x, y + up, z) + rot(yaw, pitch, tilt) @ v3(0, f['crown'], 0)
    return dict(r, head=[x, y + up, z, w, yaw, pitch, tilt], crown=[*top, *r['crown'][3:]])


def hung(wd, n, mod, clip, k, rs, left=False, zoom=1):
    """kit_export.py's: what hangs from the neck is cut level with the floor while it has a foot on it, so it lies there; none on a shut ball, nor where the quills hide it."""
    r, c = rs[k], mod.CLIPS[clip]
    if n == 'toy_sword' and rabhog_sword.HELD:
        return rabhog_sword.hung(mod.SPECIES.split('-')[0], mod, clip, k, rs)
    if clip not in wd.lows:                                              # first, or ottsq_wardrobe.py works it out and wants a neck in every picture
        flat = lambda pose: 'stand' if pose in LEVEL or pose is None and clip != 'look_at_cursor' else 'sit'      # that one names no pose, as a walk does not, but it sits
        at = [q for q in rs if 'neck' in q]
        lv = iter(W.level(types.SimpleNamespace(a=flat(c.a), b=flat(c.b)), at))
        wd.lows[clip] = dict(level=[next(lv) if 'neck' in q else 0 for q in rs], down=[0] * len(rs), cape=[0] * len(rs), wall=[0.0] * len(rs), short=['nap' in (c.a, c.b)] * len(rs), floor=[False] * len(rs), ends=[0] * len(rs))
    hog, floored = mod.SPECIES == 'hedgehog', any(f[3] for f in r['feet'].values())
    if n == 'star_cape+' and hog:                                        # over the quills of its back; not seen when it faces us
        if 'neck' not in r or (K.camera() @ rot(*r['chest'][4:7]))[2, 1] < -0.80:
            return None
        if abs(r['head'][4]) > 100:                                      # from behind nothing of the head is before it
            rs = [dict(e, head=[*e['head'][:2], -999.0, *e['head'][3:]]) for e in rs]
        m, q = n, W.steady(wd, n, [dict(e, neck=e['chest']) if 'neck' in e else dict(e, neck=r['chest']) for e in rs], k, zoom, bool(c.loop))
        return m, q, E.ON, -5 if floored else None
    if hog and n in ('frog_hood', 'dino_hood', 'bear_hood') and 'neck' not in r and not r.get('eyes'):
        n += '-0'
    if n.split('-')[0] in ('frog_hood', 'dino_hood', 'bear_hood') and abs(r['head'][4]) > 100:      # from behind, a raised paw showed through it as a scrap
        return n, r, E.TOP, None
    if n.startswith('astronaut'):
        lop = mod.SPECIES != 'hedgehog' and 'lop' in getattr(mod, '__name__', '')
        if n in SEALS and lop:
            return None
        rs = [lifted(e, real(FIT['hedgehog' if hog else 'lop' if lop else 'rabbit']), 0 if n.endswith('+') or n in SEALS else LESS[hog]) for e in rs]      # its collar less, or it is over its mouth
        if n in SEALS:
            return 'astronaut_helmet-earl', sealed(rs[k], left, SEALS[n]), E.ON, None
    if n.startswith('star_cape') and not hog:                            # on its side: over so far, it is lying on it
        side = 'neck' in r and 'flopped' in (c.a, c.b) and abs(W.seen(r, 'neck')[6]) > 20
        if n.endswith('+') and not side:
            return None
        if 'flopped' in (c.a, c.b) and not side:                         # as it goes over the cape stays on its back
            n += '-%d' % (W.STEPS - 1)
        if side:
            down = abs(W.seen(r, 'neck')[6]) > 55
            return (n[:-1] + '-9' if n.endswith('+') and down else n if n.endswith('+') else n + '-0'), r, E.UNDER if n.endswith('+') else E.ON, -5 if floored else None
    if hog and n in FAR_SIDE and 38 < r['head'][4] < 115:                # side on, what sits past the middle of its head was a red sliver: it is seen as from the front of that side
        x, y, z, w, yaw, *more = r['head']
        far = float(K.ease((yaw - 38) / 30)) * (1 - float(K.ease((yaw - 90) / 25)))      # and a little further back, on the quills and not on the edge of its forehead
        r = dict(r, head=[x, y, z, w, yaw - (yaw - 12) * far, *more], crown=[r['crown'][0] - 19 * far, r['crown'][1] - 1 * far, *r['crown'][2:]])
        rs = [*rs[:k], r, *rs[k + 1:]]
    if wd.items[n]['kind'] != 'neck':
        low = -5 if n.startswith(('astronaut', 'monocle')) and (floored or hog and clip.startswith('ball')) else None      # its collar, and the end of the chain, are on the floor before its chin is; in a ball it has no paw down
        return (*W.hung(wd, n, mod, clip, k, rs, left, zoom), E.ON, low)
    if 'neck' not in r or abs(r['head'][4]) > wd.back:
        return None
    if mod.SPECIES == 'hedgehog':                                        # asleep its neck is on the floor, and a row of pearls would be under it
        if (clip, left) not in wd.lows:
            wd.lows[clip, left] = [dict(q, neck=[q['neck'][0], max(q['neck'][1], 13.0), *q['neck'][2:]]) if 'neck' in q else q for q in rs]
        rs = wd.lows[clip, left]
        r = rs[k]
    else:                                                                # on all fours its neck is set further back in its chest than sitting: a ring round it stood out in front
        rs = [set_back(q, wd.lows[clip]['level'][i] / (W.STEPS - 1)) for i, q in enumerate(rs)]
        r = rs[k]
    if n == 'lucky_charm' and not hog and mostly(rs, k, lambda q: 'neck' in q and q['neck'][1] < 45, c.loop):               # so low down that the floor cut the coin in half: it is under its chest
        n += '-9'
    m, r = W.hung(wd, n, mod, clip, k, [q if 'neck' in q else rs[k] for q in rs], left, zoom)
    if hog and n == 'star_cape' and ('wall' in (c.a, c.b) or mostly(rs, k, lambda q: abs(q['chest'][4]) > 35, c.loop)):             # side on its cape is over its back, and those two ends were two more legs
        m = f'{n}-{W.STEPS - 1}'
    return m, r, E.ON, -5 if any(f[3] for f in r['feet'].values()) else None


def dressed(wd, clip, k, rs, box, zoom=3, wear=('scarf',), look='common', mod=None, left=False):
    """Frame k with these on, by the rules the game has. left: the picture will be shown mirrored."""
    r, kind = rs[k], 'rabbit' if mod.SPECIES.startswith('rabbit') else 'hedgehog'
    K.size(r['px'] / 0.75)
    s = K.PX * zoom
    sh = Image.new('RGBA', (int((box[2] - box[0]) * s), int((box[3] - box[1]) * s)))
    O.paste(sh, O.frame_png(mod, clip, k, look, zoom), r, box, zoom)
    pieces, top = {**names(wd, kind), 'hat': ['hat']}, []
    for n in wear:
        turn = left and n in SIDED + F.sided(kind)
        for q in pieces[n]:
            got = hung(wd, q, mod, clip, k, [W.mirrored(e) if 'neck' in e else e for e in rs] if turn else rs, turn, zoom)
            if got is None:
                continue
            if got[2:3] == (E.UNDER,):                                   # behind it
                b = Image.new('RGBA', sh.size)
                wd.lay(got[0], b, got[1], box, zoom)
                b.alpha_composite(sh)
                sh = b
                continue
            if got[2:3] == (E.TOP,):
                top.append((got, turn))
                continue
            sh = W.FLIP(sh) if turn else sh
            wd.lay(got[0], sh, got[1], (box[0] - sh.width / s - 2 * box[0], box[1], -box[0], box[3]) if turn else box, zoom)
            sh = W.FLIP(sh) if turn else sh
    over = O.out_dir(mod, 'frames', look, clip, f'x{zoom}') + f'/{k:03d}-over.png'
    if os.path.exists(over):
        O.paste(sh, Image.open(over).convert('RGBA'), r, box, zoom)
    for got, turn in top:
        sh = W.FLIP(sh) if turn else sh
        wd.lay(got[0], sh, got[1], (box[0] - sh.width / s - 2 * box[0], box[1], -box[0], box[3]) if turn else box, zoom)
        sh = W.FLIP(sh) if turn else sh
    return sh


SIDED = W.SIDED + ('toy_sword',) * (not rabhog_sword.HELD) + ('garden_hat', 'carrot_scarf', 'flower_bonnet', 'quill_apple', 'autumn_leaves', 'alice_band')


# the head face on, a little to each side, as it walks, side on and from behind, from the clips there are
VIEWS = dict(rabbit=[('sit-rest', 0), ('sit_and_look', 12), ('sit_and_look', 26), ('stand-rest', 0), ('turn', 15), ('walk-away-threequarter', 6), ('walk-away', 4), ('nap', 0), ('celebrate', 16)],
             hedgehog=[('sit-rest', 0), ('sit_and_look', 12), ('sit_and_look', 26), ('stand-rest', 0), ('turn', 12), ('walk-away-threequarter', 6), ('walk-away', 4), ('nap', 0), ('hello', 12)])
VIEWS['lop'] = VIEWS['rabbit']
CLIPS_OF = lambda sp, m='_clips': importlib.import_module('rabbit_lop' if sp == 'lop' and m == '_clips' else sp + m)
BOX = lambda b, up=40: (b[0] - 26, b[1] - 4, b[2] + 26, b[3] + up)


def turned(sp, names, path):
    mod, wd, rows = CLIPS_OF(sp), wardrobe(sp), []
    at = [(clip, k, O.recs(mod, clip)) for clip, k in VIEWS[sp]]
    for i in range(0, len(names), 5):
        with O.gate(quiet=True):                                         # one turn at the gate for five things
            for n in names[i:i + 5]:
                rows.append((n.replace('_', ' '), [W.half(dressed(wd, clip, k, rs, BOX(O.view([rs[k]], 3)), wear=(n,), mod=mod)) for clip, k, rs in at]))
                print(n, flush=True)
    return W.worn_sheet(rows, path, 1500)


def worn_in(sp, asks, path):
    names = {i for a in asks for i in a.split(':')[1].split(',')}
    mod, wd, rows = CLIPS_OF(sp), wardrobe(sp), []
    for a in asks:
        clip, items, every = (a.split(':') + ['3'])[:3]
        rs = O.recs(mod, clip)
        with O.gate(quiet=True):
            rows.append((a, [W.half(dressed(wd, clip, k, rs, BOX(O.view([rs[k]], 3)), wear=items.split(','), mod=mod)) for k in range(0, len(rs), int(every))]))
    return W.worn_sheet(rows, path, 1800)


def every(sp, wear, folder, tag):
    """Every clip of its own and of its scenes in these things, nine pictures of each."""
    wd, page, rows = wardrobe(sp), 0, []
    for m in (sp + '_clips', sp + '_scenes'):
        mod = importlib.import_module(m)
        for n in mod.CLIPS:
            if n == 'look_at_cursor' or mod.CLIPS[n] in rows:
                continue
            try:
                rs = O.recs(mod, n)
            except Exception as e:
                print(n, 'not drawn', type(e).__name__)
                continue
            ks = sorted({round(k) for k in np.linspace(0, len(rs) - 1, 9)})
            with O.gate(quiet=True):
                rows.append((n, [W.half(dressed(wd, n, k, rs, BOX(O.view([rs[k]], 3)), wear=wear, mod=mod)) for k in ks]))
            if len(rows) == 13:
                page += 1
                print(W.worn_sheet(rows, f'{folder}/{sp}-{tag}-{page}.png', 1600), flush=True)
                rows = []
    if rows:
        print(W.worn_sheet(rows, f'{folder}/{sp}-{tag}-{page + 1}.png', 1600))


def fits(sp, names):
    """Where a thing goes through the floor, the wall or the friend beside it: {clip: [(thing, what, units, frames)]}."""
    wd, out, ZOOM = wardrobe(sp, names), {}, 1
    for m in (sp + '_clips', sp + '_scenes'):
        mod = importlib.import_module(m)
        for n, c in mod.CLIPS.items():
            try:
                rs = O.recs(mod, n)
            except Exception:
                continue
            wall = {'rabbit': 84.0, 'hedgehog': 57.0}[sp] if n in ('climb', 'wall-on') else None
            reach = float(c.note.split()[1].rstrip(';')) if c.note.startswith('reach') else None
            for name in names:
                kind, bad = wd.items[name]['kind'], {}
                for k, r in enumerate(rs):
                    if kind == 'neck' and 'neck' not in r:
                        bad.setdefault('no neck', []).append(0)
                        continue
                    x, y, z, size, yaw, pitch, tilt = r['head'] if kind == 'head' else r['neck']
                    im, dx, dy = wd.view(name, round(yaw / 10) * 10, round(pitch / 10) * 10, ZOOM)
                    if kind == 'head':
                        x, y = r['crown'][:2]
                    a = np.argwhere(np.asarray(im)[:, :, 3] > 100)
                    if not len(a):
                        continue
                    s, t = K.PX * ZOOM, math.radians(tilt)
                    u, v = dx + a[:, 1] / s, dy - a[:, 0] / s
                    X, Y = x + u * math.cos(t) + v * math.sin(t), y - u * math.sin(t) + v * math.cos(t)
                    if any(f[3] for f in r['feet'].values()) and Y.min() < -6:
                        bad.setdefault('floor', []).append(-Y.min())
                    if wall and X.max() > wall + 4:
                        bad.setdefault('wall', []).append(X.max() - wall)
                    if reach and X.max() - r['path'][0] * 0 > reach + 6:
                        bad.setdefault('friend', []).append(X.max() - reach)
                    if abs(tilt) > 75:
                        bad.setdefault('on its side', []).append(abs(tilt))
                for what, q in bad.items():
                    out.setdefault(n, []).append((name, what, round(max(q)), len(q), len(rs)))
    return out


def flying(path):
    """The rabbit, the Dutch and the lop taking off, floating and coming down; the first and last in the cap that gives them the move."""
    import kit_stage as S
    import rabbit_clips
    import rabbit_lop
    rows, wd = ['ear_flick', 'fly-in', ('fly', 2), 'fly-out', 'ear_flick'], {0: wardrobe('rabbit', ['aviator_cap']), 2: wardrobe('lop', ['aviator_cap'])}
    cast = [S.Actor(rabbit_clips, rows, -300), S.Actor(rabbit_clips, rows[1:-1], 0, look='dutch', wait=0.5 + rabbit_clips.CLIPS['ear_flick'].T), S.Actor(rabbit_lop, rows, 300, face=-1, wait=1.0)]
    grow = lambda q: dict(q, box=BOX(q['box'], 26))
    recs = {i: {c: O.recs(m, c) for c in ('ear_flick', 'fly-in', 'fly', 'fly-out')} for i, m in ((0, rabbit_clips), (2, rabbit_lop))}
    for i in (0, 2):
        cast[i].ticks = [(*q[:3], grow(q[3]), *q[4:]) for q in cast[i].ticks]

    def dress(i, im, clip, k, z):
        if i == 1:
            return im
        return dressed(wd[i], clip, k, recs[i][clip], BOX(recs[i][clip][k]['box'], 26), z, ('aviator_cap',), mod=(rabbit_clips, None, rabbit_lop)[i])
    folder, name = path.rsplit('/', 1)
    return S.film(name, cast, folder, zoom=3, size=(1560, 620), follow=False, dress=dress)


if __name__ == '__main__':
    what, sp = sys.argv[1:3]
    if what == 'flying':                                                 # sp: where to, without .mp4
        print(flying(sp))
    if what == 'every':
        every(sp, sys.argv[3].split(','), sys.argv[4], sys.argv[5])
    if what == 'fits':
        for n, q in fits(sp, sys.argv[3:] or list(FOR[sp])).items():
            print(f'{n:22}', '; '.join('%s %s %d (%d of %d)' % i for i in q))
    if what == 'turn':
        print(turned(sp, sys.argv[4:] or FOR[sp], sys.argv[3]))
    if what == 'worn':
        print(worn_in(sp, sys.argv[4:], sys.argv[3]))
