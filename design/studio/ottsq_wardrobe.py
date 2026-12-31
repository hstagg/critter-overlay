"""Clothes with a front, as solids, so that they can be seen from every side (docs/movement-in-game-plan.md, section 4, the third kind).

    python design/studio/ottsq_wardrobe.py turn otter|squirrel [item ...]    every item at eight turns of the head -> out/<species>/<species>-wardrobe.png
    python design/studio/ottsq_wardrobe.py film otter|squirrel [2 ...]       (only these days) the three bought items in their own moves -> out/<species>/film/13-wardrobe.mp4
    python design/studio/ottsq_wardrobe.py all otter|squirrel OUT_FOLDER     every clip in a hat, glasses and scarf, a few pictures of each: which cannot wear them

Each builder takes a FIT, a head's measurements, and gives what kit_wear.Wardrobe wants; another animal needs only its own FIT. Sizes are today's
drawings' (godot/art/wear), whose units are the kit's. Y is up from the skull's middle, Z out of the face.
"""
import importlib
import itertools
import math
import re
import os
import sys
import types

import numpy as np
from PIL import Image, ImageDraw

import flat_wardrobe as F
import kit as K
import kit_out as O
import kit_stage as S
from kit import rot, unit, v3
from kit_wear import STEP, Wardrobe, seen
from kitten_wear import SCARF
from ottsq_wear import WORN, otter_head, squirrel_head, torso

LINE = '#6B4A3A'
# dome: the top of the skull as one egg; side: half the width a thing on the ears hangs at; brow: where a hat's front edge sits, above the eyes;
# floor: a neck lower than this is too near the floor for anything to hang from it; perch: the middle of a small thing sat on top; neck: a scarf's ring, how far it hangs, and the chest it lies on; tall: the head's height to its width;
# down: the same ring lying down, and the heights of the neck between which it gets there (lying)
FIT = dict(
    otter=dict(pearls=(17, 8.2), star=7.0, head=otter_head, dome=((0, 0, 0), (58, 48, 50)), side=60.0, ear=-1.0, brow=26.0, open=30.0, fours=True, up=22.0, wall=24.0, rest=36, perch=44.0, across=30.0, crown=48.0, lie=(15, 32), hump=16, neck=(35, 32, 8), chest=(37, 32, 32), tall=0.83, floor=42, face=(56, 45), hood=(76, 66, 64), down=((37, 36, 26), 50, 38)),
    squirrel=dict(pearls=(14, 7.4), star=7.0, head=squirrel_head, dome=((0, 4, -4), (67, 50, 49)), side=74.0, ear=-6.0, brow=27.5, open=25.0, fours=True, cheek=-7.0, clear=7.0, wall=17.0, rest=41, perch=49.0, across=33.0, crown=54.0, lie=(10, 10), plume=True, neck=(27, 25, 6), chest=(28, 26, 26), tall=0.68, blade=0.72, floor=44, face=(72, 47), hood=(89, 65, 62), down=((32, 31, 22), 56, 42)),
)


def ring(R, rx, y, rz, z=0.0, tip=0.0, n=25):
    return [R @ v3(rx * math.cos(a), y - tip * math.sin(a), rz * math.sin(a) + z) for a in np.linspace(0, 2 * math.pi, n)]


def loop(s, g, pts, r, part):
    s.groups[g].k = min(s.groups[g].k, 0.6)                                    # melted joints swell, and the edge comes out scalloped
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        s.limb(g, a, b, r, r, part=part, rest=((i * 10.0, 0, 0), 10))


def on(fit, x, y, out=0.0):
    """The place on the front of the skull at (x, y), `out` off it, and the way it faces: in the head's own frame."""
    (cx, cy, cz), (a, b, c) = fit['dome']
    z = cz + c * math.sqrt(max(0.0, 1 - ((x - cx) / a) ** 2 - ((y - cy) / b) ** 2))
    n = unit(v3((x - cx) / a ** 2, (y - cy) / b ** 2, (z - cz) / c ** 2))
    return v3(x, y, z) + n * out, n


def ears(s, over):
    """The stand-in's ears are never quite where the drawn ones are, and where they cut a hat too soon the background shows through. So a hat
    that goes over the ears has none in its way, and for the others they are a little smaller."""
    for n in [n for n in s.groups if n.startswith('ear')]:
        if over:
            del s.groups[n]
            continue
        for f in s.groups[n].forms:
            if f.kind == 'egg':
                f.r = f.r * 0.78
            else:
                f.ra, f.rb = f.ra * 0.78, f.rb * 0.78
                k = min(max((f.ra - f.rb) / f.L, -0.95), 0.95)
                f.tan = k / math.sqrt(1 - k * k)


def hat(build, look, keep, over=False):
    def item(fit):
        def scene(R):
            s = K.Scene()
            fit['head'](s, R)
            ears(s, over)
            build(s, R, fit)
            return s, keep
        return dict(kind='head', scene=scene, look=look, anchor=(0, fit['crown'], 0))
    return item


# An end that hangs is shorter the nearer the neck is to the floor, in steps: (share of the height where it would touch, share of the end).
# Taken away in one step, it was seen to vanish.
ENDS = ((1.12, 0.75), (0.95, 0.5), (0.8, 0.25), (0.68, 0.1), (0.58, 0.0))


UP = 17.0                                                                       # units: and nearer the back, or it is through the floor
NODS = ('nut', 'nutcap')                                                        # the acorn on its cord
DOWN = (0.34, 0.67, 1.0)                                                        # the shapes on the way to lying down
FRONT = 18.0                                                                    # degrees: how far round to the side the front of a collar is then


def slid(R, t, wall=False):
    """How far round, in degrees, the front of a collar has slid."""
    M = K.camera() @ R
    yaw = math.degrees(math.atan2(M[0, 2], M[0, 0]))
    if wall:                                                                    # all the way: in front of its chest it hung out beyond its paws
        return -max(-75.0, min(75.0, yaw))
    return -math.copysign(t * min(80, max(0, abs(yaw) - FRONT)) * min(1, max(0, (165 - abs(yaw)) / 25)), yaw)


def swing(s, R, f, t, hangs, rest=False, wall=False):
    """What hangs from a collar hangs down, whichever way the neck points, and turns its face to you: as built it lay along the neck, on edge.
    rest: the neck is at the floor, and it lies on the band and not through the floor."""
    C, a = R @ rot(slid(R, t, wall)), math.radians(0 if wall else 50 * t)
    y = R @ v3(0, math.cos(a), -math.sin(a))                                    # up, for a neck that leans forward by so much
    z = K.camera().T @ v3(0, 0, 1)
    z = unit(z - y * (z @ y))
    P, Q = C @ v3(0, -f['neck'][2] - 6, f['neck'][1] + 2), np.stack([np.cross(y, z), y, z], 1) @ C.T
    forms = [q for n in hangs for q in s.groups[n].forms]
    for q in forms:
        q.c, q.R = P + Q @ (q.c - P) + 4 * t * z, Q @ q.R
    if rest and forms:
        low = max(float((P - q.c) @ y) + float(np.linalg.norm((q.R.T @ y) * q.r)) if q.kind == 'egg' else max(float((P - q.c) @ y) + q.ra, float((P - q.c - q.L * q.R[:, 1]) @ y) + q.rb) for q in forms)
        for q in forms:
            q.c = q.c + max(0.0, low - 5) * y + 3 * z


def lying(build, look, keep, t, hangs=(), rest=False, wall=False):
    """A thing at the neck of one that lies down, t of the way there. The head comes down over the neck, and all that showed was a scrap under the
    chin: so the ring goes back to where the neck does show, is as wide as it is there, and slides round it until its front is on the side you see."""
    def item(fit):
        f = dict(fit, neck=[a + (b - a) * t for a, b in zip(fit['neck'], fit['down'][0])])

        def scene(R):
            s = K.Scene()
            s.group('chest', k=6)
            r = f['neck'][1] - 1.5
            s.limb('chest', R @ v3(0, 0, 0), R @ v3(0, -90, 0), r, r, part='chest')
            build(s, R @ rot(slid(R, t, wall)), f)
            swing(s, R, f, t, hangs, rest, wall)
            return s, keep
        return dict(kind='neck', scene=scene, look=look, anchor=(0, 0, fit.get('up', UP) * t), tall=fit['tall'])
    return item


def downs(build, look, keep, hangs=()):
    """Its shapes on the way to lying down, the one for a neck at the floor, and the one for up a wall."""
    swung = () if hangs == ('end',) else hangs                                  # a scarf's end is cloth, and lies where it lies
    return lambda f: [lying(build, look, keep, t, swung)(f) for t in DOWN] + [lying(build, look, keep, DOWN[-1], hangs, True)(f), lying(build, look, keep, DOWN[1], hangs, wall=True)(f)]


def necklace(build, look, keep, hangs=(), lies=(), bare=False, ends=()):
    """hangs: the groups that hang down. With the neck near the floor they would go through it, so there is a second drawing
    without them (`low`), and worn() changes to it."""
    def item(fit):
        def scene(R, keep=keep):
            s = K.Scene()
            torso(s, R, fit['chest'], bare)
            build(s, R, fit)
            return s, keep
        it = dict(kind='neck', scene=scene, look=look, anchor=(0, 0, 0), tall=fit['tall'])
        if lies:                                                                # lies: more builds, from a body upright to one that is level
            it = dict(it, shapes=[q(fit) for q in lies])
        if ends:                                                                # ends: builds with a shorter and shorter end, for ENDS
            it = dict(it, ends=[necklace(q, look, keep)(fit) for q in ends])
        if 'down' in fit and not lies:
            it = dict(it, lying=downs(ends[2] if ends else build, look, keep, NODS if NODS[0] in keep else ('end',) if 'end' in keep else ())(fit))
        # bare: a thing that lies on the back hides it, not the other way about
        return dict(it, low=dict(it, scene=lambda R: scene(R, [g for g in keep if g not in hangs]))) if hangs else it
    return item


# --- the aviator cap: leather over the skull, lower behind than in front, a flap on each side, goggles pushed up on the forehead -----------
def aviator(s, R, f):
    f = dict(f, brow=f['brow'] + 0.6 * f.get('clear', 0))
    (cx, cy, cz), r = f['dome']
    r = v3(r) * 1.0 + v3(5, 6, 5)
    s.group('cap', k=7)
    way = unit(v3(0, -1, 0.52))
    edge = float(way @ (v3(0, f['brow'], cz + r[2] * 0.8) - v3(cx, cy, cz)))
    s.egg('cap', R @ v3(cx, cy, cz), r, R, part='cap', rest=((0, 0, 0), r), cut=[(way, edge, 2.0)])
    for sd in (1, -1):
        s.egg('cap', R @ v3(sd * (f['side'] - 2), f['ear'] + 4, -8), (8, 20, 16), R, part='flap', rest=((0, 0, 0), (8, 20, 16)))
    for sd in (1, -1):
        q, n = on(f, sd * 20, f['brow'] + 14, 7)
        L = R @ K.aim(v3(0, 1, 0), n)
        g = 'lens%d' % sd
        s.group(g, k=1)
        s.egg(g, R @ q, (15.5, 15.5, 6), L, part='lens', rest=((0, 0, 0), (15.5, 15.5, 6)))


def strap(q):
    return np.abs(q[:, 1] - 0.36 * q[:, 2] - 14) < 3.4


def seam(q):
    return (np.abs(q[:, 0]) < 1.3) & (q[:, 1] > 0)


disc = lambda r: (lambda q: (q[:, 2] > 0) & (q[:, 0] ** 2 + q[:, 1] ** 2 < r * r))
glint = lambda q: (q[:, 2] > 0) & (((q[:, 0] + 4) / 4.5) ** 2 + ((q[:, 1] - 5) / 2.4) ** 2 < 1)
AVIATOR = K.Look('#B98A5A', {'lens': '#E2A52C'}, [('#8C6440', ('cap',), seam), ('#7A5638', ('cap',), strap), (LINE, ('lens',), disc(12.2)), ('#9FD6F0', ('lens',), disc(10.6)), ('#FFFFFF', ('lens',), glint)])


# --- disco headphones: a gold band in front of the ears, a pink cup each side with a star on it ------------------------------------------------
def headphones(s, R, f):
    (cx, cy, cz), r = f['dome']
    w, y0 = f['side'] + 3, f['ear']
    top = cy + r[1] + 7
    s.group('band', k=1)
    pts = [R @ v3(w * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), y0 + (top - y0) * math.sin(a) ** 0.8, 9) for a in np.linspace(0, math.pi, 17)]
    loop(s, 'band', pts, 5.2, 'band')
    for sd in (1, -1):
        g = 'cup%d' % sd
        s.group(g, k=2)
        L = R @ K.aim(v3(0, 1, 0), v3(sd, 0, 0.25))
        s.egg(g, R @ v3(sd * (w - 1), y0, 5), (21, 21, 10), L, part='cup', rest=((0, 0, 0), (21, 21, 10)))


def star(q):
    a = np.arctan2(q[:, 0], q[:, 1])
    k = np.abs(((a / (2 * math.pi) * 5 + 0.5) % 1) - 0.5) * 2                  # 0 at a point, 1 between two
    return (q[:, 2] > 0) & (np.hypot(q[:, 0], q[:, 1]) < 9.5 - 5.6 * k)


PHONES = K.Look('#F590B4', {'band': '#FFCF5C'}, [(LINE, ('cup',), disc(14.2)), ('#FFCF5C', ('cup',), disc(12.6)), ('#FFFFFF', ('cup',), star)])


# --- the confetti crown: a pink band with coloured stones, and gold points standing up from it --------------------------------------------------
def crown(s, R, f):
    r, y = f['across'], f['perch']
    s.group('points', k=2)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        s.limb('points', R @ v3(r * math.cos(a), y, r * math.sin(a) - 3), R @ v3(1.12 * r * math.cos(a), y + (31 if i % 2 else 25), 1.12 * r * math.sin(a) - 3), 13.5, 1.8, flat=0.33, near=R @ v3(math.cos(a), 0, math.sin(a)), part='points')
    s.group('base', k=2)
    loop(s, 'base', ring(R, r + 2, y, r + 2, -3, n=17), 6.0, 'base')
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        s.group('gem%d' % i, k=1)
        s.egg('gem%d' % i, R @ v3((r + 7.5) * math.cos(a), y, (r + 7.5) * math.sin(a) - 3), (4.6, 4.6, 4.6), R, part='gem%d' % (i % 3))


CROWN = K.Look('#FFCF5C', {'base': '#F590B4', 'gem0': '#7FBCF5', 'gem1': '#86D9B0', 'gem2': '#C8A8FF'})


# --- a baseball cap: its peak out in front at last -------------------------------------------------------------------------------------------------
def cap(s, R, f):
    (cx, cy, cz), r = f['dome']
    r = v3(r[0] * 0.92, r[1] + 15, r[2] * 0.98)
    s.group('cap', k=3)
    way = unit(v3(0, -1, 0.10))
    s.egg('cap', R @ v3(cx, cy, cz), r, R, part='cap', rest=((0, 0, 0), r), cut=[(way, float(way @ v3(0, f['brow'] + 3 - cy, 0)), 2.0)])
    s.group('button', k=1)
    s.egg('button', R @ v3(cx, cy + r[1] + 1, cz), (5.5, 4, 5.5), R, part='cap')
    s.group('peak', k=2)
    s.egg('peak', R @ v3(0, f['brow'] + 7, cz + r[2] * 0.72), (38, 5, 46), R @ rot(0, 4), part='peak', rest=((0, 0, 0), (38, 5, 46)), cut=[((0, 0, -1), 14.0)])


BADGE = lambda q: (q[:, 2] > 0) & star(np.stack([q[:, 0] * 0.8, (q[:, 1] - 54) * 0.8, q[:, 2]], 1))
CAP = K.Look('#E4505C', {'peak': '#FFFFFF'}, [('#B83A45', ('cap',), lambda q: (np.abs(np.degrees(np.arctan2(q[:, 0], q[:, 2])) % 60 - 30) < 1.6) & (q[:, 1] > 0)), ('#FFFFFF', ('cap',), BADGE)])


# --- a frog hood: round the whole head, the face looking out, and its own ears through it --------------------------------------------------------
def hood(s, R, f):
    r = v3(f['hood'])
    a, b = f['face']
    s.group('hood', k=4)
    s.egg('hood', R @ v3(0, 0, -5), r, R, part='hood', rest=((0, 0, 0), r), cut=[((0, 0, 1), 28.0, 5.0)])                          # flat in front, so a muzzle in profile is out of it
    for sd in (1, -1):
        s.egg('hood', R @ v3(sd * 27, r[1] - 2, 12), (18, 18, 17), R, part='hood', rest=((0, 60, 0), (18, 18, 17)))
    s.hollow(['hood'], R @ v3(0, -7, r[2] - 5), (a, b, r[2] * 0.95), R, part='in')
    for sd in (1, -1):
        g = 'eye%d' % sd
        s.group(g, k=1)
        L = R @ rot(sd * 10, 8)
        s.egg(g, R @ v3(sd * 27, r[1] - 2, 12) + L @ v3(0, 1, 13), (11.5, 11.5, 6.5), L, part='eye', rest=((0, 0, 0), (11.5, 11.5, 6.5)))


HOOD = K.Look('#7FCF86', {'in': '#B9E9BE', 'eye': '#FFFFFF'}, [('#2B2330', ('eye',), disc(6.0))])


# --- each one's own ----------------------------------------------------------------------------------------------------------------------------------
def wrap(s, R, f):
    """The scarf of ottsq_wear.py: a ring, and one end hanging."""
    rx, rz, drop = f['neck']
    s.group('scarf', k=4)
    pts = ring(R, rx, -drop, rz, 0, 5, n=15)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        s.limb('scarf', a, b, 10.5, 10.5, part='scarf', rest=((i * 15.0, 0, 0), 15))
    s.group('end', k=3)
    s.limb('end', R @ v3(-rx * 0.45, -drop - 6, rz + 5), R @ v3(-rx * 0.58, -drop - 30, rz + 2), 8.5, 10.5, flat=0.55, near=R @ v3(0, 0, 1), part='end', rest=((0, 0, 0), 32))


def acorn_cap(s, R, f):
    s.group('cap', k=3)
    s.egg('cap', R @ v3(0, f['perch'] - 6, 0), (40, 42, 39), R, part='cap', rest=((0, 0, 0), (40, 42, 39)), cut=[((0, -1, 0), -4.0, 5.0)])
    s.group('stalk', k=2)
    s.limb('stalk', R @ v3(0, f['perch'] + 34, 0), R @ v3(4, f['perch'] + 46, 0), 3.6, 2.8, part='stalk')


def scales(q):
    a = np.degrees(np.arctan2(q[:, 0], q[:, 2])) / 24
    row = (q[:, 1] - 5) / 10
    v = np.abs(((a + 0.5 * (np.floor(row) % 2)) % 1) - 0.5) * 2
    return np.abs(row % 1 - 0.62 * (1 - v)) < 0.13


ACORN = K.Look('#8A5A35', {'stalk': '#6E4528', 'cord': '#B9874F', 'nut': '#DDA264', 'nutcap': '#8A5A35'}, [('#6E4528', ('cap',), scales)])


def pendant(s, R, f):
    rx, rz, drop = f['neck']
    s.group('cord', k=1)
    loop(s, 'cord', [R @ v3((rx + 2) * math.cos(a), -drop - 8 - 7 * max(0.0, math.sin(a)) ** 2, (rz + 5) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 31)], 2.6, 'cord')
    s.group('nut', k=2)
    s.egg('nut', R @ v3(0, -drop - 29, rz + 9), (13.5, 16, 11.5), R, part='nut')
    s.group('nutcap', k=2)
    s.egg('nutcap', R @ v3(0, -drop - 19, rz + 8), (16, 9.5, 13.5), R, part='nutcap')


def shell(s, R, f):
    q, n = on(f, *SHELL_AT)
    L = R @ K.aim(unit(v3(-0.25, 1, 0)), n)
    s.group('shell', k=3)
    for i, a in enumerate(np.linspace(-0.9, 0.9, 5)):                           # five ribs opening from its hinge
        s.limb('shell', R @ q + L @ v3(0, -8, 1), R @ q + L @ v3(17 * math.sin(a), -8 + 18 * math.cos(a), 3), 4.2, 6.2, flat=0.6, near=L[:, 2], part='rib%d' % (i % 2))
    s.group('hinge', k=2)
    s.egg('hinge', R @ q + L @ v3(0, -10, 4), (6.5, 4, 4), L, part='rib1')


SHELL_AT = (-19, 31, -2)                                                        # x, y and how far off the skull: nearer the edge, it stood up from a turned head like a third ear
SHELL = K.Look('#F7C9C0', {'rib1': '#EFB3A8'})


def kelp(s, R, f, end=1.0):
    """end: how much of its long end there is."""
    rx, rz, drop = f['neck']
    s.group('kelp', k=3)
    tuck = 0.5 * (1 - end) if end else 0.8                                                              # and up under the chin, as it lies down
    loop(s, 'kelp', ring(R, rx + 1, -drop + 10 * tuck, rz + 1 - 9 * tuck, 0, 5 - 10 * tuck), 9.0, 'kelp')
    s.group('frond', k=6)                                                      # and one long wavy end
    pts = [R @ v3(rx * 0.5 + 5.5 * math.sin(1.25 * i), -drop - 4 + 10 * tuck - 6.4 * i * end, rz + 4 - 9 * tuck - 0.1 * i * i) for i in range(6 if end else 0)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        s.limb('frond', a, b, 6.8 - 0.4 * i, 6.4 - 0.4 * i, flat=0.75, near=R @ v3(0, 0, 1), part='frond')


KELP = K.Look('#4E9A6A', {'frond': '#5BAA77'}, [('#3F8258', ('kelp',), lambda q: (q[:, 0] % 20) < 3)])


def bow_tie(s, R, f):
    rx, rz, drop = f['neck']
    c = v3(0, -drop - 7, rz + 7)
    s.group('bow', k=1)
    for sd in (1, -1):
        s.limb('bow', R @ (c + v3(sd * 3, 0, 0)), R @ (c + v3(sd * 21, 0, -4)), 4, 13, flat=0.5, near=R @ v3(sd * 0.2, 0, 1), part='bow', rest=((0, 0, 0), 20))
    s.group('knot', k=1)
    s.egg('knot', R @ (c + v3(0, 0, 2)), (7.5, 8.5, 6.5), R, part='knot')


DOTS = lambda q: ((q[:, 0] % 9 - 4.5) ** 2 + (q[:, 1] % 9 - 4.5) ** 2) < 4.4
BOW = K.Look('#E4505C', {'knot': '#C93C48'}, [('#FFFFFF', ('bow',), DOTS)])

LENS = ['cap', 'lens1', 'lens-1']
ITEMS = dict(
    aviator_cap=hat(aviator, AVIATOR, LENS, True), disco_headphones=hat(headphones, PHONES, ['band', 'cup1', 'cup-1'], True), confetti_crown=hat(crown, CROWN, ['points', 'base'] + ['gem%d' % i for i in range(8)]),
    baseball_cap=hat(cap, CAP, ['cap', 'button', 'peak'], True), frog_hood=hat(hood, HOOD, ['hood', 'eye1', 'eye-1'], True), bow_tie=necklace(bow_tie, BOW, ['bow', 'knot']),
    acorn_cap=hat(acorn_cap, ACORN, ['cap', 'stalk']), acorn_pendant=necklace(pendant, ACORN, ['cord', 'nut', 'nutcap'], ('nut', 'nutcap')), shell_clip=hat(shell, SHELL, ['shell', 'hinge']), kelp_scarf=necklace(kelp, KELP, ['kelp', 'frond'], ends=[lambda s, R, f, e=e: kelp(s, R, f, e) for _, e in ENDS]))
OWN = dict(otter=('shell_clip', 'kelp_scarf'), squirrel=('acorn_cap', 'acorn_pendant'))
FOR = lambda sp: ('aviator_cap', 'disco_headphones', 'confetti_crown', 'baseball_cap', 'frog_hood', 'bow_tie') + OWN[sp]


O_TOP = 3                                                                       # kit_export.TOP: over its own paws
HOODS = ('frog_hood', 'bear_hood', 'dino_hood')
SNUG = HOODS + ('headphones', 'disco_headphones', 'knight_helmet', 'alice_band', 'flower_bonnet', 'aviator_cap', 'shell_clip')      # round the head or over its ears: they stay where they are

FLOOR = 13.0                                                                    # units under the ground a collar may go: the paws' own outline does
TIP = (12.0, 3.0)                                                               # degrees, units
PERCHED = ('party_hat', 'top_hat', 'propeller_cap', 'chef_hat', 'mortarboard', 'halo', 'leaf_umbrella')      # on top of the head, well clear of its eyes


class Own(F.Flat):
    """The kit's, and one more kind of thing: a globe round the head, the same from every side."""
    def place(self, name, r):
        if self.items[name]['kind'] == 'globe':
            (x, y), lean = seen(r, 'head')[:2], 0.0
            if 'neck' in r and hasattr(self, 'down'):                           # its collar goes to the neck
                a, b = x - r['neck'][0], y - r['neck'][1]
                lean = min(32, max(-32, math.degrees(math.atan2(a, max(b, 1))))) * min(1, math.hypot(a, b) / 25)
                G, a = self.items[name]['size'], math.radians(lean)
                y += max(0, -(y + G * min(q * math.cos(a) - p * math.sin(a) for p, q in ((-0.79, -0.52), (-0.4, -0.67), (0, -0.72), (0.4, -0.67), (0.79, -0.52))) - 11.5) - FLOOR)      # nor under the floor, in a deep stretch
            return 0, 0, x, y, lean, False
        got = super().place(name, r)
        flat = self.items[name].get('flat')
        if got and hasattr(self, 'down') and self.items[name]['kind'] == 'head' and (flat in F.ROUND or not flat and re.sub('-low$', '', name) not in SNUG):
            yaw, pitch, x, y, lean, cut = got                                    # a head that looks up has its eyes nearer to its hat, and a flat one does not tip back with it
            nod = max(0, seen(r, 'head')[5] + 2 * bool(flat))
            up = (44 if flat == 'top_hat' else 28 if flat in PERCHED else 62 if flat else 26) * math.sin(math.radians(nod if flat else min(nod, 12)))
            if flat in PERCHED:
                up += max(0, nod - 22)                                           # on its back, its eyes come up under a brim
                if flat == 'top_hat':                                            # so high up it stood on one end of its brim: level with the head, on it
                    tip = min(1, max(0, nod - 16) / 10)
                    lean, up = lean - TIP[0] * tip, up - TIP[1] * tip
            elif not flat:
                up *= min(1, max(0, (22 - nod) / 10))                            # and there a rim has gone up by itself: the hat stood off the head
            got = yaw, pitch, x + up * math.sin(math.radians(lean)), y + up * math.cos(math.radians(lean)), lean, cut
        if got and 'spot' in self.items[name]:
            yaw, pitch, x, y, lean, cut = got
            got = yaw, pitch, *F.exact(r, self.items[name]['spot'] - v3(self.items[name]['anchor']), yaw, pitch, x, y, lean), lean, cut
        return got

    def view(self, name, yaw, pitch, zoom):
        if self.items[name]['kind'] != 'globe':
            return super().view(name, yaw, pitch, zoom)
        if (name, zoom) not in self.views:
            self.views[name, zoom] = self.items[name]['picture'](zoom)
        return self.views[name, zoom]


PU = ('alice_band', 'bandana', 'headphones', 'necktie', 'tiara', 'visor')      # the other chats' things, built to the same measurements
RABHOG = ('bear_hood', 'dino_hood', 'flower_bonnet')
DUCK = ('bead_necklace', 'bee_antennae', 'bell_collar', 'devil_horns', 'heart_tag', 'lei', 'lucky_charm', 'moon_nightcap', 'pearl_necklace', 'pirate_bandana', 'santa_hat')


def borrowed(f):
    import duckling_wardrobe
    import pu_wardrobe
    import rabhog_wardrobe
    f = dict(f, hair=0.0, tuft=0.0, flat=f['open'], trunk=[((0, -26, 0), f['chest'])])
    out = {n: m.ITEMS[n](f) for m, names in ((pu_wardrobe, PU), (rabhog_wardrobe, RABHOG), (duckling_wardrobe, DUCK)) for n in names}
    D = duckling_wardrobe
    under = dict(f, head=earless(f['head']))                                                 # their ears are under it: a hole for each left a brown stump in the cloth
    out['flower_bonnet'] = rabhog_wardrobe.ITEMS['flower_bonnet'](under)
    out['pirate_bandana'] = D.ITEMS['pirate_bandana'](dict(f if f.get('plume') else under, brow=f['brow'] + 3.5))
    if f.get('plume'):                                                          # tall ears: the horns between them, not on them
        out['devil_horns'] = moved(out['devil_horns'], {'horn1': v3(-9, 5, 0), 'horn-1': v3(9, 5, 0)})
    n, wide = f.get('pearls', (24, 5.6))                                         # few and big: two dozen were a striped cord
    pearls = D.beads(n, wide, ['pearl'])
    out['pearl_necklace'] = D.necklace(pearls, D.PEARL, ['b%d' % i for i in range(n)])(f)
    for n, build in dict(bell_collar=D.bell, heart_tag=D.heart, lucky_charm=D.charm, lei=D.lei, pearl_necklace=pearls, bead_necklace=D.beads(20, 7.4, ['c0', 'c1', 'c2', 'c3', 'c4'])).items():
        out[n] = dict(out[n], lying=downs(build, out[n]['look'], out[n]['scene'](np.eye(3))[1], dict(bell_collar=('bell',), heart_tag=('tag',), lucky_charm=('coin',)).get(n, ()))(f))
    for n in ('santa_hat', 'moon_nightcap', 'pirate_bandana'):                  # what hangs from these is well clear of the floor on a head this high
        out[n].pop('low', None)
    out.update({n: standing(out[n], f) for n in ('santa_hat', 'moon_nightcap')})
    out['moon_nightcap'] = moonlit(out['moon_nightcap'], f)
    out['necktie'] = dict(out['necktie'], lying=downs(tie, pu_wardrobe.TIE, ['collar', 'blade', 'knot'], ('blade', 'knot'))(f))
    out['flower_bonnet'] = one_ribbon(out['flower_bonnet'])
    out.update({n: pu_wardrobe.walking_away(out[n], gone) for n, gone in dict(bandana=('point',), necktie=('blade', 'knot')).items()})
    return out


def tie(s, R, f):
    """The necktie of one on all fours: shorter, and hanging from its knot (swing)."""
    rx, rz, drop = f['neck']
    s.group('collar', k=1)
    loop(s, 'collar', ring(R, rx + 1, -drop, rz + 1, 0, 5), 6.5, 'collar')
    a, F = v3(0, -drop - 9, rz + 6), R @ v3(0, 0, 1)
    s.group('blade', k=1)
    s.limb('blade', R @ (a - v3(0, 4, 0)), R @ (a - v3(0, 17, 0)), 5.5, 10, flat=0.42, near=F, part='blade', rest=((0, 0, 0), 21))
    s.limb('blade', R @ (a - v3(0, 18, 0)), R @ (a - v3(0, 28, 0)), 10, 1.5, flat=0.42, near=F, part='blade', rest=((0, -30, 0), 11))
    s.group('knot', k=1)
    s.limb('knot', R @ (a + v3(-3.5, 0, 1)), R @ (a + v3(3.5, 0, 1)), 7, 7, flat=0.7, near=F, part='knot')


def one_ribbon(it):
    """A bonnet side on: the far ribbon is behind the face, muzzle and all."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        M = K.camera() @ R
        if abs(math.degrees(math.atan2(M[0, 2], M[0, 0]))) > 45:
            s.groups['ribbon'].forms = [q for q in s.groups['ribbon'].forms if float(R[:, 0] @ q.c) * M[2, 0] > 0]
        return s, keep
    return dict(it, scene=scene)


def earless(head):
    def bare(s, R):
        head(s, R)
        for n in [n for n in s.groups if n.startswith('ear')]:
            del s.groups[n]
    return bare


MOON = (13.0, 15.0, 9.0)                                                        # shares of across / 33: how far above the brow, how far in front of the skull's front, how big


def moonlit(it, f):
    """The nightcap's moon, solid and on the front of it: painted on, it lay on the very top, and was a yellow scrap."""
    look, z = it['look'], f['across'] / 33

    def small(q):
        a, h = np.degrees(np.arctan2(q[:, 0], q[:, 2])), q[:, 1]
        return np.any([(((a - x + 180) % 360 - 180) * 0.9) ** 2 + (h - y) ** 2 < n * n for x, y, n in ((62, 15, 3.0), (118, 20, 3.0), (172, 17, 3.2))], axis=0)

    def scene(R, first=it['scene']):
        s, keep = first(R)
        up, out, big = (v * z for v in MOON)
        c = v3(-2 * z, f['brow'] + 6 * z + up, f['dome'][0][2] + f['dome'][1][2] + out - 15 * z)
        L = rot(0, 24)                                                          # it leans back with the cap
        for q in s.groups['star'].forms if 'star' in s.groups else ():          # clear of the cheek, or half of it was behind the head, and a scrap
            q.c = q.c + R @ v3(f.get('star', 0.0) * z, 0, 0)
        s.group('moon', k=1.5)
        turn = np.radians(np.linspace(40, 260, 9))
        at = [c + L @ v3(math.cos(a) * big, math.sin(a) * big, 0) for a in turn]
        fat = [(1.0 + 3.4 * math.sin(math.pi * i / 8)) * z for i in range(9)]
        for i in range(8):
            s.limb('moon', R @ at[i], R @ at[i + 1], fat[i], fat[i + 1], flat=0.6, near=R @ L[:, 2], part='star')
        return s, list(keep) + ['moon']
    return dict(it, scene=scene, look=K.Look(look.coat, look.parts, [(look.marks[0][0], ('cone',), small)]))


def standing(it, f):
    """A cap with a long end, for a skull that is not as deep as it is wide: as deep as its own band (or it bursts out over it), and higher, so
    that the end is seen to come over and down to what hangs from it."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        lift = R[:, 1] * 0.24 * f['dome'][1][1]
        for n in ('cone', 'bob', 'star'):
            for q in s.groups[n].forms if n in s.groups else ():
                if n == 'cone' and q.kind == 'egg':
                    q.r = q.r * v3(1, 1.2, f['dome'][1][2] / f['dome'][1][0])
                else:
                    q.c = q.c + lift * (1.0 if n == 'cone' else 0.6)
        return s, keep
    return dict(it, scene=scene)


def longer(it, skull, share):
    """What is on the head, for a head that goes further back as it turns side on (K.skull): what lies behind the middle of the skull is
    drawn out by as much. The front, the ears and small things (a bobble) keep their shape."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        back = float((K.skull(v3(0, 0, 0), R, skull, share)[1] - skull)[2])
        k = 1 + 2 * back / skull[2]
        far = lambda z: z * k if z < 0 else z

        def to(p):
            q = R.T @ np.asarray(p, float)
            return R @ v3(q[0], q[1], far(q[2]))
        for n, g in s.groups.items():
            for f in [] if n.startswith('ear') or back < 0.5 else g.forms + g.bites:
                if f.kind == 'egg':
                    along = R[:, 2] @ f.R
                    e, z, i = float(np.linalg.norm(along * f.r)), float(R[:, 2] @ f.c), int(np.argmax(abs(along)))
                    if e < 20:
                        f.c = to(f.c)
                        continue
                    a, b = far(z - e), far(z + e)
                    move = R[:, 2] * ((a + b) / 2 - z)
                    f.c, f.r = f.c + move, f.r * np.where(np.arange(3) == i, (b - a) / (2 * e), 1.0)
                    f.cut = [(q, d - float(q @ (f.R.T @ move)), h) for q, d, h in f.cut]
                else:
                    a, b = to(f.c), to(f.c + f.R[:, 1] * f.L)
                    f.c, f.R, f.L = a, K.aim(b - a, f.R[:, 2]), max(float(np.linalg.norm(b - a)), 0.01)
                    t = min(max((f.ra - f.rb) / f.L, -0.95), 0.95)
                    f.tan = t / math.sqrt(1 - t * t)
        return s, keep
    out = dict(it, scene=scene)
    return dict(out, low=longer(it['low'], skull, share)) if 'low' in it else out


def moved(it, by):
    """The same thing with some of its groups moved by so much: {group: how far, in the head's frame}."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        for n, g in s.groups.items():
            for q in g.forms if n in by else ():
                q.c = q.c + R @ by[n]
        return s, keep
    return dict(it, scene=scene)


ROUNDED = ('confetti_crown', 'tiara', 'alice_band', 'headphones', 'disco_headphones', 'tricorn')      # these sit on top of the skull or over it: nothing goes round behind


def wardrobe(sp):
    f, items = FIT[sp], {**WORN[sp], **{n: ITEMS[n](FIT[sp]) for n in FOR(sp)}}
    items['scarf'] = necklace(wrap, SCARF, ['scarf', 'end'], ('end',))(f)
    import ottsq_wardrobe2 as two                                              # it uses this file's tools
    items.update({n: it(f) for n, it in two.ITEMS.items()})
    items.update({n + '+': it(f) for n, it in two.WITH.items()})
    items.update({'star_cape+': two.under(f), 'astronaut_helmet': two.helmet(f)})
    del items['astronaut_helmet+']
    items.update(borrowed(f))
    import ottsq_swordworn
    items = {n: it for n, it in items.items() if not n.startswith('toy_sword')}
    items['toy_sword'] = ottsq_swordworn.item(sp, f['tall'])                          # in its paws, on its back or on the ground
    items.update({n: moved(items[n], dict.fromkeys(('band', 'cup1', 'cup-1'), v3(0, 0, -11))) for n in ('headphones', 'disco_headphones')})      # or side on, a cup lay on its cheek
    if 'shell_clip' in items:
        items['shell_clip'] = dict(items['shell_clip'], spot=on(f, *SHELL_AT)[0])
    if sp == 'squirrel':
        from squirrel_model import HEAD_SHARE, SKULL
        items = {n: longer(it, SKULL, HEAD_SHARE) if it['kind'] == 'head' and n.rstrip('+') not in ROUNDED else it for n, it in items.items()}
    items.update(F.items(sp, f))
    items['tricorn'] = two.ITEMS['tricorn'](dict(f, head=earless(f['head'])))          # cut away for the ears, it was in pieces
    items['visor'] = hat(two.visor, items['visor']['look'], ['band', 'peak'])(f)
    items['sweatband'] = hat(two.sweatband, two.SWEAT(f), ['band'])(f)
    items.update({f'{n}-{i + 1}': q for n, it in items.items() for i, q in enumerate(it.get('shapes', ()))})
    items.update({f'{n}-e{i + 1}': q for n, it in items.items() for i, q in enumerate(it.get('ends', ()))})
    items.update({f'{n}-d{i + 1}': q for n, it in items.items() for i, q in enumerate(it.get('lying', ()))})
    items.update({f'{n}-{STEPS - 1}d{i + 1}': q for n, it in items.items() for i, q in enumerate(it.get('laid', ()))})
    items.update({f'{n}-c{i}': q for n, it in items.items() for i, q in enumerate(it.get('collar', ()))})
    items.update({f'{n}-c9': it['wall'] for n, it in items.items() if 'wall' in it})      # up a wall
    items.update({f'{n}-{i + 1}n': q for n, it in items.items() for i, q in enumerate(it.get('down', ()))})
    items.update({n + '-low': it['low'] for n, it in items.items() if 'low' in it})
    w = Own(items)
    w.floor, w.down, w.lows, w.middles = f['floor'], f['down'][1:], {}, {}
    return w


def under(rs, y, loop, short=6):
    """Frame by frame, is the neck lower than y? One answer for a whole loop, and never a change of less than `short` frames: an end
    that came and went would flicker."""
    low = [r['neck'][1] < y for r in rs]
    if loop:
        return [2 * sum(low) > len(low)] * len(low)
    runs = [[v, len(list(g))] for v, g in itertools.groupby(low)]
    while len(runs) > 1 and min(n for _, n in runs) < short:
        i = min(range(len(runs)), key=lambda i: runs[i][1])
        runs[i][0] = not runs[i][0]
        runs = [[v, sum(n for _, n in g)] for v, g in ((v, list(g)) for v, g in itertools.groupby(runs, key=lambda q: q[0]))]
    return [v for v, n in runs for _ in range(n)]


LEVEL = (None, 'stand', 'back', 'gather', 'slide', 'loaf', 'nap', 'float', 'stare-a', 'walk', 'fly', 'wash-a')      # a clip's two ends: on all fours in these


STEPS = 7                                                                       # shapes from upright to level, both ends counted


def level(clip, rs):
    """Frame by frame, which of a thing's STEPS shapes: 0 with the body upright, STEPS - 1 with it level. By the poses the clip starts and
    ends in, and between them by how far the neck has come; never back, or a cape would change its shape at the top of every bound."""
    a, b = clip.a in LEVEL, clip.b in LEVEL
    y, top = [r['neck'][1] for r in rs], STEPS - 1
    if a == b:
        return [a * top] * len(y)
    gone, out = 0.0, []
    for v in y:
        gone = max(gone, min(1, (y[0] - v) / ((y[0] - y[-1]) or 1)))
        out.append(int((gone if b else 1 - gone) * top + 0.6))                 # a little early: a blade lies back by the time the paw before it has gone down
    return out


RISES = ('turn', 'nest')                                                       # on all fours, up to sitting height and down again: the otter's


def risen(rs):
    """As `level`, picture by picture, for a clip that rises and comes down again; one that stays down is level all through."""
    y = [r['neck'][1] for r in rs]
    high = max(y) - y[0]
    return [STEPS - 1] * len(y) if high < 25 else gently([int((1 - min(1, max(0, (v - y[0]) / high))) * (STEPS - 1) + 0.6) for v in y])


# These are not the same from left and right. The game mirrors a critter that faces left, so its picture is mirrored but these are drawn as
# they really hang: or they jump across at the end of every turn.
SIDED = ('shell_clip', 'kelp_scarf', 'scarf', 'tricorn', 'jester_hat', 'astronaut_helmet', 'pirate_bandana', 'moon_nightcap', 'santa_hat')
POINTED = ('tricorn', 'jester_hat', 'viking_helmet')                            # hats whose far points come and go as the picture changes: they change it less often
FLIP = lambda im: im.transpose(Image.FLIP_LEFT_RIGHT)


def mirrored(r):
    (x, y, z, w, yaw, pitch, tilt), (a, b, c, d, e, f, g) = r['head'], r['neck']
    eyes = {'r' if k == 'l' else 'l': [-e[0], *e[1:]] for k, e in r.get('eyes', {}).items()}
    return dict(r, head=(-x, y, z, w, -yaw, pitch, -tilt), neck=(-a, b, c, d, -e, f, -g), crown=(-r['crown'][0], *r['crown'][1:]), eyes=eyes)


def pictures(turns, loop, hat=False):
    """[(yaw and pitch of the picture, whether the head turns slowly there)] for a clip. It begins and ends on the picture nearest to the pose it begins
    and ends in, as the clips before and after it do, or a hat hops where two clips meet (in a loop it may stay longer: a stride nods the head there and back): so one run is made from each end, and they change over
    where they agree, or where the head turns fastest. A hat keeps its picture through a nod of any speed, and the poses (4 to 7 degrees down) have one
    picture between them: its far brim came and went over the crown with each stroke of a wash."""
    near = lambda t: (round(t[0] / STEP) * STEP, round((t[1] + 2.5 * hat) / STEP) * STEP)

    def run(ts):
        was, last, out = near(ts[0]), ts[0], []
        for now in ts:
            slow = max(abs(a - b) for a, b in zip(now, last)) < 0.4 * STEP
            was, last = tuple(w if (slow or hat and i) and abs(a - w) <= (1.1 if loop or hat and i else 0.8) * STEP else n for i, (a, w, n) in enumerate(zip(now, was, near(now)))), now
            out.append((was, slow))
        return out
    n, ts = len(turns), list(turns) + [turns[0]] * bool(loop)
    there, back = run(ts), run(ts[::-1])[::-1]
    fast = lambda i: max(abs(a - b) for a, b in zip(ts[i], ts[i - 1]))
    at = max(range(1, len(ts)), key=lambda i: (there[i - 1][0] == back[i][0], fast(i)), default=1)
    return [there[i] if i < at else back[i] for i in range(n)]


def steady(wd, m, rs, k, zoom, loop, part='neck'):
    """Record k for a thing that hangs well away from the neck, such as a sword. It has one picture for every STEP degrees, so each change of picture
    would show as a hop. Here a picture stays until it is well out of date, and is moved by what the rounding leaves out. Not in a fast turn, which needs neither."""
    turns = [seen(r, part) for r in rs]
    was, slow = pictures([t[4:6] for t in turns], loop, part == 'head')[k]

    def middle(*at):
        if (m, *at, zoom) not in wd.middles:
            wd.middles[m, *at, zoom] = _middle(*at)
        return wd.middles[m, *at, zoom]

    def _middle(yaw, pitch):
        im, x, y = wd.view(m, yaw, pitch, zoom)
        a = np.asarray(im)[:, :, 3] / 255.0
        if a.sum() < 1:
            return np.zeros(3)
        return np.array([a.sum(), x + (a.sum(0) @ np.arange(a.shape[1])) / a.sum() / (K.PX * zoom), y - (a.sum(1) @ np.arange(a.shape[0])) / a.sum() / (K.PX * zoom)])
    x, y, z, w, yaw, pitch, lean = turns[k]
    (a, u), (b, v) = divmod(yaw / STEP, 1), divmod(pitch / STEP, 1)
    round_it = [(middle((a + i) * STEP, (b + j) * STEP), (u if i else 1 - u) * (v if j else 1 - v)) for i in (0, 1) for j in (0, 1)]
    here, q = middle(*was), math.radians(lean)
    sizes = [here[0], *(c[0] for c, _ in round_it)]
    if slow and max(sizes) and part == 'neck':                                    # a hat is on the crown, not away from it
        alike = min(1.0, max(0.0, 4 * min(sizes) / max(sizes) - 2))             # a sword half behind the body has its middle elsewhere
        dx, dy = alike * (sum(c * f for c, f in round_it) - here)[1:]
        x, y = x + dx * math.cos(q) + dy * math.sin(q), y - dx * math.sin(q) + dy * math.cos(q)
    R = rot(0, 0, lean) @ rot(0, was[1]) @ rot(was[0])                           # as the record has it: its tilt is about its own nose
    return dict(rs[k], **{part: [x, y, z, w, *(math.degrees(a) for a in (math.atan2(R[0, 2], R[2, 2]), math.asin(R[1, 2]), math.atan2(-R[1, 0], R[1, 1])))]})


USES = ['ottsq_wardrobe2', 'ottsq_sword', 'ottsq_swordworn', 'flat_wardrobe', 'pu_wardrobe', 'rabhog_wardrobe', 'duckling_wardrobe', 'ottsq_wear', 'kitten_wear']                          # the modules a wardrobe is made with, for kit_export.py


def names(wd, sp):
    """Everything there is to wear, for kit_export.py: the game's name, and the pieces of it here, the one behind first."""
    base = [n for n, it in wd.items.items() if not n.endswith(('+', '-low')) and not re.search(r'-([cde]?\d+(n|d\d)?)$', n) and 'flat' not in it]
    return {**{'beanie' if n == 'hat' else n: [n + '+'] * (n + '+' in wd.items) + [n] for n in base}, **F.names(sp)}


def gently(steps):
    """Never more than one step from one picture to the next."""
    out = list(steps)
    for k in range(1, len(out)):
        out[k] = min(out[k], out[k - 1] + 1)
    for k in range(len(out) - 2, -1, -1):
        out[k] = min(out[k], out[k + 1] + 1)
    return out


def lows(wd, sp, clip, c, rs):
    """For each picture of a clip, the shape that each kind of thing at the neck has: {rule: [a number a picture]}."""
    ours = hasattr(wd, 'down')                                                  # the others' wardrobes, which ask here too, keep to what they were fitted with
    n, up = len(rs), [0] * len(rs) if ours and clip == 'look_at_cursor' else level(c, rs)      # it names no pose, as a walk does not, but it sits
    if ours and clip in RISES:
        up = risen(rs)
    down = [0] * n if not ours else [sum(q) for q in zip(*(under(rs, wd.down[0] + (wd.down[1] - wd.down[0]) * h, c.loop, 2) for h in DOWN))]
    wall, share = [0] * n, [0.0] * n
    if FIT.get(sp, {}).get('fours'):                                            # its head hides its neck on all fours too, and on a wall an arm is over it
        down = [max(d, round(len(DOWN) * v / (STEPS - 1))) for d, v in zip(down, up)]
        if 'wall' in (c.a, c.b):
            share = [k / max(1, n - 1) if c.a != 'wall' else 1 - k / max(1, n - 1) if c.b != 'wall' else 1 for k in range(n)]
            wall = [round(2 * v) for v in share]
    lies = [p == 'nap' or ours and p == 'loaf' for p in (c.a, c.b)]        # a cape's hem is shorter lying down: all through these, or from halfway
    short = [any(lies) if 'nap' in (c.a, c.b) else lies[2 * k >= n] for k in range(n)]
    low, rest = under(rs, wd.floor, c.loop), under(rs, FIT[sp]['rest'], c.loop, 2) if ours else [0] * n      # rest: what hangs lies on the band; the last step down
    return dict(level=up, down=gently([max(q) + (r and max(q) == len(DOWN)) for *q, r in zip(down, wall, rest)]), cape=gently(down), wall=share, short=short, floor=low,
                ends=[sum(q) for q in zip(*(under(rs, wd.floor * h, c.loop, 2) for h, _ in ENDS))])


def shape(wd, n, mod, clip, k, rs):
    """The name of the drawing of n for picture k of a clip."""
    c = mod.CLIPS[clip]
    if clip not in wd.lows:
        wd.lows[clip] = lows(wd, mod.SPECIES, clip, c, rs)
    q = {a: v[k] for a, v in wd.lows[clip].items()}
    if n + '-c0' in wd.items and 'float' in (c.a, c.b):                          # on its back: the cloth is under it
        return '%s-c%d' % (n, q['cape'])
    if n + '-c9' in wd.items and q['wall'] > 0.6 and not q['level']:
        return n + '-c9'
    laid = f"{n}-{q['level']}d{q['cape']}"
    if laid in wd.items and not q['short']:
        return laid
    if f'{n}-d{len(DOWN) + 2}' in wd.items and q['wall'] > 0.6:
        return f'{n}-d{len(DOWN) + 2}'
    for v, tag in ((q['level'], '-%dn' if q['short'] else '-%d'), (q['level'], '-%d'), (q['down'], '-d%d'), (q['ends'], '-e%d'), (q['floor'], '-low')):
        t = n + (tag % v if '%' in tag else tag)
        if v and t in wd.items:
            return t
    return n


def hung(wd, n, mod, clip, k, rs, left=False, zoom=1):
    """How n hangs on picture k of a clip, here and in the game (kit_export.py): (the drawing's name, the record to hang it by). rs: the
    clip's records, mirrored if `left`."""
    if n == 'toy_sword':
        import ottsq_swordworn
        return ottsq_swordworn.hung(mod.SPECIES, mod, clip, k, rs)
    if n in HOODS and 'float' in (mod.CLIPS[clip].a, mod.CLIPS[clip].b):
        return n, rs[k], O_TOP                                                    # the paw behind its head came through the hood
    if n == 'star_cape+':
        if 'float' not in (mod.CLIPS[clip].a, mod.CLIPS[clip].b):
            return None
        x, y, z, w, _, _, lean = seen(rs[k], 'neck')
        if abs(lean) > 40:                                                      # it lies on all of it
            return None
        a, f = math.radians(abs(lean)), FIT[mod.SPECIES]
        hem = y - (f['chest'][0] + 27) * math.sin(a) - (f['neck'][2] + 58) * math.cos(a)       # its lowest corner: it lies on the floor, not through it
        return n, dict(rs[k], neck=[x, y + max(0.0, 2 - hem), z, w, 0, 0, lean]), 0
    if 'neck' not in rs[k] or n.endswith('+'):
        return n, rs[k]
    m = shape(wd, n, mod, clip, k, rs)
    if n in POINTED:
        return m, steady(wd, m, rs, k, zoom, bool(mod.CLIPS[clip].loop), 'head')
    c, r = mod.CLIPS[clip], rs[k]
    if n == 'feather_clip' and hasattr(wd, 'down') and wd.place(m, r) and wd.hid:                    # it stands out from behind the head
        return m, r, 0
    if not wd.items[n].get('shapes'):
        if wd.items[n]['kind'] == 'neck' and hasattr(wd, 'down'):
            on_wall = wd.lows[clip]['wall'][k]
            if on_wall:
                r = dict(r, neck=[*(v3(r['neck'][:3]) + rot(*r['neck'][4:7]) @ v3(0, 0, FIT[mod.SPECIES]['wall'] * on_wall)), *r['neck'][3:]])
        return m, r
    if m.endswith('-c9'):
        return m, dict(r, neck=[*(v3(r['neck'][:3]) + rot(*r['neck'][4:7]) @ v3(0, 0, FIT[mod.SPECIES]['wall'] * wd.lows[clip]['wall'][k])), *r['neck'][3:]])
    body = [dict(e, neck=[*e['neck'][:6], 0.4 * e['neck'][6]]) for e in rs]      # it lies on the body, which leans less than the neck
    return m, steady(wd, m, body, k, zoom, bool(mod.CLIPS[clip].loop))


def dressed(wd, clip, k, rs, box, zoom=3, wear=('scarf', 'glasses', 'hat'), look='common', mod=None, left=False):
    """left: the picture will be shown mirrored."""
    r = rs[k]
    K.size(r['px'] / 0.75)                                                       # the kit keeps the size of the model loaded last
    s = K.PX * zoom
    sh = Image.new('RGBA', (int((box[2] - box[0]) * s), int((box[3] - box[1]) * s)))
    O.paste(sh, O.frame_png(mod, clip, k, look, zoom), r, box, zoom)
    for n in wear:
        turned = left and n in SIDED + F.sided(mod.SPECIES)
        use = [mirrored(e) for e in rs] if turned else rs
        for q in names(wd, mod.SPECIES).get(n, [n]):
            got = hung(wd, q, mod, clip, k, use, turned, zoom)
            if got is None:
                continue
            m, q, *layer = got
            if layer[:1] == [0]:                                                        # behind it
                b = Image.new('RGBA', sh.size)
                wd.lay(m, b, q, box, zoom)
                b.alpha_composite(sh)
                sh = b
            elif turned:
                sh = FLIP(sh)
                wd.lay(m, sh, q, (box[0] - sh.width / s - 2 * box[0], box[1], -box[0], box[3]), zoom)
                sh = FLIP(sh)
            else:
                wd.lay(m, sh, q, box, zoom)
    over = O.out_dir(mod, 'frames', look, clip, f'x{zoom}') + f'/{k:03d}-over.png'
    if os.path.exists(over):
        O.paste(sh, Image.open(over).convert('RGBA'), r, box, zoom)
    return sh


def worn_sheet(rows, path, wide=0):
    """rows of (label, pictures) under each other."""
    wide = wide or max(sum(i.width for i in ims) for _, ims in rows)
    f = O._font(20)
    out = []
    for label, ims in rows:
        h = max(i.height for i in ims)
        r, x = Image.new('RGBA', (wide, h + 26), O.NIGHT + (255,)), 0
        ImageDraw.Draw(r).text((8, 2), label, fill=(240, 232, 244, 255), font=f)
        for im in ims:
            if x + im.width <= wide:
                r.alpha_composite(im, (x, 26 + h - im.height))
            x += im.width
        out.append(r)
    sh, y = Image.new('RGBA', (wide, sum(r.height for r in out)), O.NIGHT + (255,)), 0
    for r in out:
        sh.alpha_composite(r, (0, y))
        y += r.height
    sh.convert('RGB').save(path)
    return path


half = lambda im: im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
BOX = lambda b, up=62: (b[0] - 34, b[1] - 4, b[2] + 34, b[3] + up)


def turned(sp, names, wears=None):
    """Eight turns of the head, from what is drawn already: (clip, picture)."""
    mod, wd = importlib.import_module(sp + '_clips'), wardrobe(sp)
    rows = []
    for n in names:
        ims = []
        for clip, k in VIEWS[sp]:
            rs = O.recs(mod, clip)
            ims.append(half(dressed(wd, clip, k, rs, BOX(O.view([rs[k]], 3)), wear=(n,), mod=mod)))
        rows.append((n.replace('_', ' '), ims))
    return rows


# the head at 0, 30 left and right, 34 walking, side on and from behind, from the clips there are
VIEWS = dict(otter=[('sit-rest', 0), ('sit_and_look', 12), ('sit_and_look', 26), ('stand-rest', 0), ('walk-threequarter', 4), ('turn', 9), ('walk-away-threequarter', 6), ('walk-away', 4)],
             squirrel=[('sit-rest', 0), ('sit_and_look', 12), ('sit_and_look', 26), ('stand-rest', 0), ('walk-threequarter', 3), ('turn', 5), ('walk-away-threequarter', 3), ('walk-away', 3)])


def staged(sp, rows, name, wears):
    """A film of clips with their clothes on. wears: {clip: items}."""
    mod = importlib.import_module(sp + '_clips')
    return played([(sp, S.Actor(mod, rows), wears)], name, f'out/{sp}/film', (960, 720))


class Left(str):
    """The name of a clip that is being shown mirrored."""


def played(cast, name, out, size=(960, 620), **kw):
    """cast: [(species, its Actor, {clip: items} or items for every clip)]"""
    import ottsq_films
    acts, dress = [], []
    for sp, a, wears in cast:
        mod, wd, rs = importlib.import_module(sp + '_clips'), wardrobe(sp), {}
        for q in a.ticks:
            rs.setdefault(q[1], O.recs(mod, q[1]))
        turned = types.SimpleNamespace(**{**vars(mod), '__name__': mod.__name__ + ' mirrored'})      # another name, so that the film keeps the two apart
        a.ticks = [(q[0] if q[6] > 0 else turned, q[1] if q[6] > 0 else Left(q[1]), q[2], dict(q[3], box=BOX(q[3]['box'], 110)), *q[4:]) for q in a.ticks]
        acts.append(a)
        dress.append(lambda clip, k, z, mod=mod, wd=wd, rs=rs, wears=wears: dressed(wd, clip, k, rs[clip], BOX(rs[clip][k]['box'], 110), z, wears.get(clip, ()) if isinstance(wears, dict) else wears, mod=mod, left=isinstance(clip, Left)))
    return S.film(name, acts, out, ottsq_films.NAMES, size=size, dress=lambda i, im, clip, k, z: dress[i](clip, k, z), **kw)


WEARS = ('scarf', 'glasses', 'hat')

if __name__ == '__main__':
    if '--wear' in sys.argv:                                                    # other things to try in `all`
        WEARS = sys.argv.pop(sys.argv.index('--wear') + 1).split(',')
        sys.argv.remove('--wear')
    what, sp = sys.argv[1:3]
    if what == 'turn':
        with O.gate():
            print(worn_sheet(turned(sp, sys.argv[3:] or FOR(sp)), f'out/{sp}/{sp}-wardrobe%s.png' % ('-2' if sys.argv[3:] else '')))
    if what == 'film':
        n = 2 if sp == 'otter' else 4
        wears = {**{c: ('disco_headphones',) for c in ('dance-in', 'dance', 'dance-out')}, **{c: ('aviator_cap',) for c in ('fly-in', 'fly', 'fly-out')}, 'celebrate': ('confetti_crown',)}
        if not sys.argv[3:]:
            print(staged(sp, ['dance-in', ('dance', n), 'dance-out', 'fly-in', ('fly', 2), 'fly-out', 'celebrate'], '13-wardrobe', wears))
        gait, day = ('walk', 2 if sp == 'otter' else 4), ['sit_and_look', 'groom', 'stand-up']
        day += ['walk-start', gait, 'walk-stop']
        day += ['turn', 'sit-down', 'lie-down', 'loaf-rest', 'fall-asleep', ('nap', 1)]
        for i, w in enumerate((OWN[sp], ('tricorn', 'toy_sword'), ('viking_helmet', 'star_cape'), ('frog_hood',), ('wizard_hat', 'sunglasses', 'flower_clip'))):
            if sys.argv[3:] and str(i + 1) not in sys.argv[3:]:
                continue
            print(staged(sp, day, '14-day-%d' % (i + 1), {(c if isinstance(c, str) else c[0]): w for c in day}))
        if sp == 'otter' and not sys.argv[3:]:                                                       # heads together, in hats
            import otter_clips
            import ottsq_films
            import squirrel_clips
            for base in ('sit_together', 'mutual_groom'):
                pr = ottsq_films.pair(base, otter_clips, squirrel_clips)
                print(played([('otter', pr[0], ('cowboy_hat', 'kelp_scarf')), ('squirrel', pr[1], ('acorn_cap', 'star_cape'))], '15-together-' + base, 'out/otter/film', follow=False))
    if what == 'all':
        mod, wd = importlib.import_module(sp + '_clips'), wardrobe(sp)
        names, page = sys.argv[4:] or [n for n in mod.CLIPS if n != 'look_at_cursor'], 0
        for i in range(0, len(names), 12):
            rows = []
            with O.gate(quiet=True):
                for n in names[i:i + 12]:
                    try:
                        rs = O.recs(mod, n)
                    except Exception as e:
                        print(n, 'not drawn:', e)
                        continue
                    ks = sorted({round(k) for k in np.linspace(0, len(rs) - 1, 9)})
                    rows.append((n, [half(dressed(wd, n, k, rs, BOX(O.view([rs[k]], 3), 40), wear=WEARS, mod=mod)) for k in ks]))
            page += 1
            print(worn_sheet(rows, f'{sys.argv[3]}/{sp}-worn-{page}.png', 1500), flush=True)
