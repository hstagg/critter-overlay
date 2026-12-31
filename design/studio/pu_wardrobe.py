"""Clothes with a front, as solids: the panda and unicorn chat's share, built the way ottsq_wardrobe.py builds its own, and all of them
tried on these two.

    python design/studio/pu_wardrobe.py turn panda|unicorn OUT.png [item ...]       each item at eight turns of the head
    python design/studio/pu_wardrobe.py worn panda|unicorn OUT.png clip:item,item[:every] ...
    python design/studio/pu_wardrobe.py every panda|unicorn OUT                     every clip in a hat, glasses and a scarf: which cannot wear them

Each builder takes a FIT, a head's measurements (ottsq_wardrobe.py says what they are; `hair`: how
thick a forelock is, for what sits on it). The unicorn wears a hat behind its horn, its
ears and its forelock, never over them: they are in the solid the hat is drawn with, so the horn comes through a cap from any side.
"""
import importlib
import itertools
import math
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import kit as K
import kit_export as E
import flat_wardrobe as F
import kit_out as O
import ottsq_wardrobe as W
import ottsq_wardrobe2 as W2
import pu_swordworn
from kit import rot, unit, v3
from kit_wear import seen
from kitten_wear import HAT, SCARF
from ottsq_wardrobe import hat, loop, necklace, on, ring

LINE = W.LINE
F.SPOT += ('bamboo_sprig',) * ('bamboo_sprig' not in F.SPOT)              # the panda's own: a little bamboo behind its ear


def panda_head(s, R):
    s.group('head', k=11)
    s.egg('head', *K.skull(v3(0, 0, 0), R, (70.5, 58.5, 58.5)), R, part='skull', rest=((0, 0, 0), (70.5, 58.5, 58.5)))
    for sd in (1, -1):
        s.group('ear%d' % sd, k=4)
        s.egg('ear%d' % sd, R @ v3(sd * 57.5, 47, -6), (17.5, 17.5, 11.5), R @ rot(sd * 14, 0, sd * 38), part='ear')


def unicorn_head(s, R):
    import unicorn_model as M
    at = lambda v: R @ v3(v)
    s.group('head', k=14)
    s.egg('head', v3(0, 0, 0), M.SKULL, R, part='skull')
    low, out = -M.SKULL[1] * 0.53, M.SKULL[2] * 0.80                        # its snout, as the model has it: without it the far edge of a hood was drawn across its nose
    s.egg('head', at((0, low + 2, out)), (15, 13, 24), R, part='skull')
    s.egg('head', at((0, low + 1, out + 23)), (14.5, 12, 12.5), R, part='skull')
    M.rope(s, 'crest', [at(M.skull(180, e, q)) for e, q in ((84, 0.99), (55, 1.03), (22, 1.05), (-12, 1.02))], [11, 16, 17, 16], 2, 7, side=R[:, 0])
    M.ears_and_horn(s, at, R, M.STAND)


def no_ears(s, R):
    panda_head(s, R)
    del s.groups['ear1'], s.groups['ear-1']


def under_a_hat(s, R):
    """The unicorn with a hat on: the hat covers its ears and its mane, and its whole horn comes out through the front. Seen from the front its horn is
    therefore moved towards us, which changes nothing in the picture but what is in front of what."""
    unicorn_head(s, R)
    for g in ('crest', 'earl', 'earr'):
        del s.groups[g]
    us = K.camera().T[:, 2]
    near = float(K.ease((us @ R[:, 2] + 0.05) / 0.3)) * 60
    del s.groups['ring']
    horn, = s.groups['horn'].forms
    a, b = horn.c, horn.c + horn.R[:, 1] * horn.L
    a = a + (b - a) * 0.30                                                 # its foot is under the forelock, and that stays under the hat
    s.group('horn', k=1)
    s.limb('horn', a + us * near, b + us * near, 5.5, 0.9, near=R[:, 2], part='horn')


def no_crest(s, R):
    unicorn_head(s, R)
    del s.groups['crest']


FIT = dict(
    panda=dict(head=panda_head, dome=((0, 0, 0), (70.5, 58.5, 58.5)), side=71.0, ear=2.0, brow=30.0, perch=54.0, across=34.0, crown=58.5, neck=(45, 41, 9), chest=(42, 32, 38), tall=0.83, floor=60, hair=0.0, face=(66, 53), hood=(95, 81, 76), lie=(8, 14), hump=20, trunk=[((0, -26, 3), (42, 32, 38)), ((0, -14, -26), (56, 40, 34))]),
    unicorn=dict(head=unicorn_head, dome=((0, 0, 0), (56.5, 49.5, 50.5)), side=58.0, ear=-2.0, brow=27.0, perch=44.0, across=30.0, crown=49.5, neck=(21, 21, 6), chest=(20, 24, 20), tall=0.87, floor=48, hair=9.0, face=(53, 45), hood=(73, 67, 76), lie=(-20, -20), hump=0, trunk=[((0, -26, 0), (20, 24, 20))]),
)


def about(f, y, out=0.0):
    """How wide and how deep the skull is at height y."""
    (cx, cy, cz), (a, b, c) = f['dome']
    k = math.sqrt(max(0.05, 1 - ((y - cy) / b) ** 2))
    return a * k + out, c * k + out, cz


# --- a visor: a band, and a clear peak ------------------------------------------------------------------------------------------------------
def in_front(s, g, R, y, rx, rz, z, tip, fat, part, back=0.12):
    """A band round the head, but only the side of it that is nearer to us: from a little above, the far side showed over the head as a second rim."""
    us, pts = K.camera()[2], ring(R, rx, y, rz, z, tip, 49)
    mid = us @ (R @ v3(0, y, z))
    s.groups[g].k = min(s.groups[g].k, 0.6)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        if us @ (a + b) / 2 - mid > -back * rx:
            s.limb(g, a, b, fat, fat, part=part, rest=((i * 5.0, 0, 0), 5))


def visor(s, R, f):
    y = f['brow'] + 9
    rx, rz, z = about(f, y, 1.5 + f['hair'])
    s.group('band', k=1)
    in_front(s, 'band', R, y, rx, rz, z, 3, 6.0, 'band')
    s.group('peak', k=2)
    s.egg('peak', R @ v3(0, y - 2, z + rz * 0.62), (rx * 0.74, 4.5, 44), R @ rot(0, -26), part='peak', rest=((0, 0, 0), (rx * 0.74, 4.5, 44)), cut=[((0, 0, -1), -10.0)])


VISOR = K.Look('#86D9B0', {'peak': '#A9E8CB'})


# --- a sweatband, round the brow (today's is a flat strip, and its ends stuck out past the head) -----------------------------------------------
def sweatband(s, R, f):
    y = f['brow'] + 8
    rx, rz, z = about(f, y, 0.5 + f['hair'])
    s.group('band', k=1)
    in_front(s, 'band', R, y, rx, rz, z, 3, 8.5, 'band')
    s.group('stripe', k=1, ink=False)
    in_front(s, 'stripe', R, y, rx + 6.6, rz + 6.6, z, 3, 2.6, 'stripe', 0.0)


SWEAT = K.Look('#FFFFFF', {'stripe': '#7FBCF5'})


# --- the space helmet's collar: nearer its neck than on the others, and only the near side of it ------------------------------------------------
def collar(s, R, f):
    """A hoop that closes the glass: as wide as the globe is there, so its ends lie on the glass, and bowed as the glass is. Straight and wider, it was a
    stick across its chest as soon as the head tipped."""
    (cx, cy, cz), r = f['dome']
    G, fat = max(r[0], r[1]) + 22, 8.0
    y, w = cy - G * 0.76, G * 0.65 - fat * 0.5
    us = R.T @ K.camera()[2]
    flat = math.hypot(us[0], us[2])
    deep = G * 0.15 + w * max(0.0, -us[1])                                   # upside down we see it from its other side, and that took the bow out of it
    bow = lambda q: v3(0, -deep * max(0.0, (math.cos(q) * us[0] + math.sin(q) * us[2]) / max(flat, 0.2)) * min(1.0, flat * 1.6), 0)      # its near side hangs lower
    pts = [R @ (v3(cx + w * math.cos(q), y + G * 0.07, cz + w * math.sin(q)) + bow(q)) for q in np.linspace(0, 2 * math.pi, 73)]
    s.group('collar', k=0.6)
    cam = K.camera()[2]
    mid = cam @ (R @ v3(cx, y, cz))
    for a, b in zip(pts, pts[1:]):
        if cam @ (a + b) / 2 - mid > -0.02 * w:
            s.limb('collar', a, b, fat, fat, part='collar')
    q = math.radians(62)
    s.group('button', k=1)
    s.egg('button', R @ (v3(cx + (w + fat) * math.cos(q), y + G * 0.07, cz + (w + fat) * math.sin(q)) + bow(q)), (5.5, 5.5, 4.5), R, part='button')


def near_ribbon(it):
    """The bonnet's far ribbon came out past its chin, as a crumb at its mouth."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        us = K.camera()[2]
        if abs(us @ R[:, 0]) > 0.45:
            s.groups['ribbon'].forms = [q for q in s.groups['ribbon'].forms if us @ q.c > 0]
        return s, keep
    return dict(it, scene=scene)


# --- headphones: long purple cups ------------------------------------------------------------------------------------------------------------
def headphones(s, R, f):
    (_, cy, _), r = f['dome']
    w, y0, top = f['side'] + 2, f['ear'] - 2, cy + r[1] + 7 + f['hair']
    s.group('band', k=1)
    loop(s, 'band', [R @ v3(w * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), y0 + (top - y0) * math.sin(a) ** 0.8, 3) for a in np.linspace(0, math.pi, 21)], 5.2, 'band')
    for sd in (1, -1):
        g, L = 'cup%d' % sd, R @ K.aim(v3(0, 1, 0), v3(sd, 0, 0.25))
        s.group(g, k=2)
        s.egg(g, R @ v3(sd * (w - 1), y0, 5), (15.5, 21, 10.5), L, part='cup', rest=((0, 0, 0), (15.5, 21, 10.5)))


PADS = lambda q: (q[:, 2] > 0) & ((q[:, 0] / 8.0) ** 2 + (q[:, 1] / 13.0) ** 2 < 1)
PHONES = K.Look('#7C4DD6', {'band': '#B59AF0'}, [('#C8A8FF', ('cup',), PADS)])


# --- an alice band, and its bow ----------------------------------------------------------------------------------------------------------------
def alice(s, R, f):
    (_, cy, cz), (a, b, _) = f['dome']
    way = lambda q, out=2.0: v3((a + out) * math.cos(q), cy + (b + out + f['hair']) * math.sin(q), cz + 4)
    s.group('band', k=1)
    loop(s, 'band', [R @ way(q) for q in np.linspace(math.radians(14), math.radians(166), 25)], 4.6, 'band')
    q = math.radians(52)
    c, u, t = way(q, 7) + v3(0, 0, 4), v3(math.cos(q), math.sin(q), 0), v3(math.sin(q), -math.cos(q), 0)
    s.group('bow', k=1)
    for sd in (1, -1):
        s.limb('bow', R @ (c + t * sd * 3), R @ (c + t * sd * 18 + u * 1.5), 4.5, 12, flat=0.5, near=R @ unit(v3(0, 0, 1) + 0.5 * u), part='bow')
    s.group('knot', k=1)
    s.egg('knot', R @ (c + v3(0, 0, 4)), (6.5, 6.5, 6.5), R, part='knot')


ALICE = K.Look('#F590B4', {'knot': '#E07BA0'})


# --- a tiara: five silver points standing on its brow ------------------------------------------------------------------------------------------
def tiara(s, R, f):
    y = f['brow'] + 15
    rx, rz, z = about(f, y, 1.5 + f['hair'])
    at = lambda q, up=0.0, out=0.0: v3((rx + out) * math.sin(q), y + up + 5 * (1 - math.cos(q * 1.5)), z + (rz + out) * math.cos(q))
    s.group('points', k=1.5)
    qs = np.radians([-46, -24, 0, 24, 46])
    for i, (q, up) in enumerate(zip(qs, (13, 19, 29, 19, 13))):
        s.limb('points', R @ at(q), R @ at(q, up, 2), 10.5, 1.6, flat=0.3, near=R @ v3(math.sin(q), 0, math.cos(q)), part='tiara')
    loop(s, 'points', [R @ at(q) for q in np.radians(np.linspace(-62, 62, 13))], 4.0, 'tiara')
    for i, (q, up, big) in enumerate(((0, 9, 5.4), (qs[1], 5, 3.8), (qs[3], 5, 3.8))):
        s.group('gem%d' % i, k=1)
        s.egg('gem%d' % i, R @ at(q, up, 4.5), (big, big, big * 0.8), R, part='gem' if i else 'heart')


def coronet(s, R, f):
    """The unicorn's tiara: three plump points on a band, the horn standing up behind the middle one, and one heart. Five thin ones with three gems were a
    grey tangle among the horn and the ears."""
    y = f['brow'] + 11
    rx, rz, z = about(f, y, 2.5 + f['hair'])
    at = lambda q, up=0.0, out=0.0: v3((rx + out) * math.sin(q), y + up + 5 * (1 - math.cos(q * 1.5)), z + (rz + out) * math.cos(q))
    s.group('points', k=3)
    for q, up, fat in ((0, 25, 14.5), (math.radians(44), 19, 12), (math.radians(-44), 19, 12)):
        s.limb('points', R @ at(q, 1), R @ at(q, up, 2), fat, 3.0, flat=0.34, near=R @ v3(math.sin(q), 0, math.cos(q)), part='tiara')
    loop(s, 'points', [R @ at(q) for q in np.radians(np.linspace(-72, 72, 15))], 5.0, 'tiara')
    s.group('gem0', k=1.5)
    for sd in (1, -1):
        s.limb('gem0', R @ (at(0, 10.5, 6) + v3(sd * 3.2, 0, 0)), R @ at(0, 4.0, 6), 5.0, 2.4, part='heart')


TIARA = K.Look('#E8EEF7', {'heart': '#F590B4', 'gem': '#7FBCF5'})


# --- a bandana: a kerchief, its point in front, tied at the back ------------------------------------------------------------------------------------
def bandana(s, R, f, end=1.0):
    rx, rz, drop = f['neck']
    s.group('ring', k=1)
    loop(s, 'ring', ring(R, rx + 1, -drop, rz + 1, 1, 5), 8.0, 'cloth')
    wide, n = max(23.0, rx * 0.72), 13
    s.group('point', k=1)
    for x in np.linspace(-wide, wide, n):                                      # a triangle: folds from its long edge down to one tip
        q = min(0.98, abs(x) / (rx + 1))
        a, b = v3(x, -drop - 4, rz * math.sqrt(1 - q * q) + 3), v3((1 - 0.88 * end) * x, -drop - 6 - (8 + wide) * end, rz + 2)
        s.limb('point', R @ a, R @ b, 4.4, 3.2, part='cloth', rest=((x, 0, 0), float(np.linalg.norm(b - a))))
    s.group('ends', k=1)
    a = v3(0, -drop - 1, -(rz + 9))
    for sd in (1, -1):
        s.limb('ends', R @ a, R @ (a + v3(sd * 13, -11, -2)), 3.5, 7, flat=0.5, near=R @ v3(0, 0.2, -1), part='cloth')


SPOT = lambda q: ((q[:, 0] % 15 - 7.5) ** 2 + (q[:, 1] % 15 - 7.5) ** 2) < 12
CLOTH = K.Look('#5B8FD6', {}, [('#FFFFFF', ('cloth',), SPOT)])


# --- a necktie on a white collar --------------------------------------------------------------------------------------------------------------------
def necktie(s, R, f, end=1.0, along=0.0):
    rx, rz, drop = f['neck']
    s.group('collar', k=1)
    loop(s, 'collar', ring(R, rx + 1, -drop, rz + 1, 0, 5), 6.5, 'collar')
    a, F = R @ v3(0, -drop - 9, rz + 6), R @ v3(0, 0, 1)
    d = unit(0.4 * (R @ v3(0, -1, 0)) + 0.6 * v3(0, -1, 0))                    # it hangs, whichever way its neck leans
    if along:                                                              # or lies along the floor, that way on the picture
        d = unit(along * K.camera()[0] + v3(0, -0.22, 0))
        F = K.camera()[2]
    s.group('blade', k=1)
    s.limb('blade', a + d * 6, a + d * (6 + 21 * end), 5, 10, flat=0.42, near=F, part='blade', rest=((0, 0, 0), 21))
    s.limb('blade', a + d * (8 + 21 * end), a + d * (10 + 29 * end), 10, 1.5, flat=0.42, near=F, part='blade', rest=((0, -30, 0), 11))
    s.group('knot', k=1)
    s.limb('knot', a + R @ v3(-3.5, 0, 1), a + R @ v3(3.5, 0, 1), 7, 7, flat=0.7, near=F, part='knot')


STRIPE = lambda q: ((q[:, 1] + 0.4 * q[:, 0]) % 9) < 3.4
TIE = K.Look('#5B8FD6', {'collar': '#DDE5F4', 'knot': '#4F82C8'}, [('#FFCF5C', ('blade',), STRIPE)])


# --- a scarf of cloud ---------------------------------------------------------------------------------------------------------------------------------
def cloud(s, R, f):
    rx, rz, drop = f['neck']
    n = max(9, round(2 * math.pi * (rx + rz) / 2 / 17))
    drop += 9 if rx < 30 else 7
    s.group('cloud', k=2)
    for i in range(n):
        a = 2 * math.pi * (i + 0.25) / n
        r = (16, 11.5, 17)[i % 3]
        s.egg('cloud', R @ v3((rx + 2) * math.cos(a), -drop - 4 * math.sin(a) + (1.5, -2, 0)[i % 3], (rz + 2) * math.sin(a)), (r, r, r), R, part='cloud')


def scarf(s, R, f, end=1.0):
    """Today's first scarf, as pu_wear.py has it."""
    rx, rz, drop = f['neck']
    fat = max(1.0, rx / 45)
    if rx < 30:                                                            # a thin neck under a round chin: lower, or its chin hides the lot
        rx, rz, drop = rx + 2, rz + 2, drop + 4
    s.group('scarf', k=4)
    ring = [R @ v3(rx * math.cos(a), -drop - 5 * math.sin(a), rz * math.sin(a) + 4) for a in np.linspace(0, 2 * math.pi, 17)]
    for i, (a, b) in enumerate(zip(ring, ring[1:])):
        s.limb('scarf', a, b, 5 + 7 * fat, 5 + 7 * fat, part='scarf', rest=((i * 15.0, 0, 0), 15))
    if not end:
        return
    s.group('end', k=3)
    s.limb('end', R @ v3(-0.42 * rx, -drop - 7, rz + 4), R @ v3(-0.55 * rx, -drop - 7 - 30 * fat * end, rz), 4 + 5.5 * fat, 5 + 6.5 * fat, flat=0.55, near=R @ v3(0, 0, 1), part='end', rest=((0, 0, 0), 32))


def ends(build):
    return [lambda s, R, f, q=q: build(s, R, f, q) for _, q in W.ENDS[:-1]]           # shorter in steps as the neck comes down; then the drawing without it


ITEMS = dict(
    scarf=necklace(scarf, SCARF, ['scarf', 'end'], hangs=('end',), ends=ends(scarf)),
    visor=hat(visor, VISOR, ['band', 'peak']), headphones=hat(headphones, PHONES, ['band', 'cup1', 'cup-1'], over=True), alice_band=hat(alice, ALICE, ['band', 'bow', 'knot'], over=True),
    sweatband=hat(sweatband, SWEAT, ['band', 'stripe']), astronaut_helmet=hat(collar, W2.ASTRO, ['collar', 'button']),
    tiara=hat(tiara, TIARA, ['points', 'gem0', 'gem1', 'gem2']), bandana=necklace(bandana, CLOTH, ['ring', 'point', 'ends'], ('point',), ends=ends(bandana)),
    necktie=necklace(necktie, TIE, ['collar', 'blade', 'knot'], ('blade',), ends=ends(necktie)), cloud_scarf=necklace(cloud, K.Look('#FFFFFF'), ['cloud']))
W.SIDED += ('alice_band',)                                                 # the bow: on its left whichever way it faces
THEIRS = ('baseball_cap', 'disco_headphones', 'aviator_cap', 'frog_hood', 'bow_tie', 'confetti_crown')
# the head at 0, to each side, walking, side on and from behind, from the clips there are
VIEWS = dict(panda=[('sit-rest', 0), ('sit_and_look', 8), ('sit_and_look', 36), ('stand-rest', 0), ('walk-threequarter', 4), ('turn', 12), ('walk-away-threequarter', 6), ('walk-away', 4)],
             unicorn=[('sit-rest', 0), ('sit_and_look', 8), ('sit_and_look', 36), ('stand-rest', 0), ('walk-threequarter', 4), ('turn', 9), ('walk-away-threequarter', 6), ('walk-away', 4)])


ON_ITS_BACK = ('tickle-in', 'tickle', 'tickle-out', 'play_bow-b')                              # the panda on its back: which of head and neck is nearer changes as it rocks


OFF_THE_FLOOR = ('fly-in', 'fly', 'fly-out', 'air', 'held', 'pickup', 'let-go', 'put-down', 'wall-on', 'climb', 'wall-off')


def towards_us(build):
    """What hangs in front comes round its neck a little towards the viewer as the panda turns away: exactly side on, a bow tie was one red oval."""
    def turned(s, R, f, *end):
        us = R.T @ K.camera()[2]
        az = math.degrees(math.atan2(us[0], us[2]))
        build(s, R @ rot(az * 0.45 * min(1.0, max(0.0, (150 - abs(az)) / 40))), f, *end)
    return turned


def facing_us(it):
    """The same for a thing the other chats built: seen from the side its bell, heart or coin was a sliver."""
    def scene(R, first=it['scene']):
        us = R.T @ K.camera()[2]
        az = math.degrees(math.atan2(us[0], us[2]))
        return first(R @ rot(az * 0.45 * min(1.0, max(0.0, (150 - abs(az)) / 40))))
    return dict(it, scene=scene, **{q: [facing_us(e) for e in it[q]] for q in ('ends',) if q in it}, **({'low': facing_us(it['low'])} if 'low' in it else {}))


def brim(it, f):
    """The cowboy hat's brim for a head this wide: rolled up from many short links, not eight long ones, which showed as a chewed edge."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        del s.groups['brim']
        (cx, _, cz), r = f['dome']
        y, a = f['brow'] + 9, r[0]
        s.group('brim', k=2, inner=40)
        rows = [[R @ v3(cx + a * w * math.sin(q), y + 13 * max(0.0, w - 0.72) / 0.36 * abs(math.sin(q)) ** 3 - 1, cz + 2 + a * 0.98 * min(w, 0.96) * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 57)] for w in (0.62, 0.76, 0.90, 1.0, 1.07)]
        for i, row in enumerate(rows):
            for p, q in zip(row, row[1:]):
                s.limb('brim', p, q, 5.5, 5.5, part='brim')
        return s, keep
    return dict(it, scene=scene)


def near_side(it):
    """A string round a neck, only as far round as we see it: seen from the side its far half hooked up into the air in front of the chest."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        us = K.camera()[2]
        of = {g: s.groups[g].forms for g in s.groups if g == 'band' or re.fullmatch(r'[bf]\d+', g)}
        at = {g: [us @ (f.c + (0.5 * f.L * f.R[:, 1] if f.kind != 'egg' else 0.0)) for f in fs] for g, fs in of.items()}
        mid = np.mean([d for q in at.values() for d in q])
        for g, fs in of.items():
            s.groups[g].forms = [f for f, d in zip(fs, at[g]) if d > mid]
            if not s.groups[g].forms:
                del s.groups[g]
        return s, [g for g in keep if g in s.groups]
    return dict(it, scene=scene, **{q: [near_side(e) for e in it[q]] for q in ('ends',) if q in it}, **({'low': near_side(it['low'])} if 'low' in it else {}))


def charm(s, R, f):
    """The lucky charm on a chain of fewer, bigger links: two dozen small ones were all outline on a black arm."""
    import duckling_wardrobe as D
    n, z = 16, D.small(f)
    for i in range(n):
        s.group('b%d' % i, k=0.5)
        s.egg('b%d' % i, R @ D.on_string(f, 2 * math.pi * (i + 0.5) / n, 3, 11 * z), (6.0, 6.0, 6.0), R, part='bead')
    p = D.on_string(f, math.pi / 2, 3, 11 * z)
    s.group('coin', k=1)
    s.egg('coin', R @ (p + v3(0, -14, 3) * z), v3(14.5, 14.5, 5) * z, R @ rot(0, 4), part='coin', rest=((0, 0, 0), (14.5, 14.5, 5)))


UNDER_ITS_CHIN = ('bow_tie', 'bead_necklace', 'bell_collar', 'heart_tag', 'lei', 'lucky_charm', 'pearl_necklace')      # on the unicorn asleep or stretching only crumbs of these were left


def cape_behind(f):
    """The panda's cape when it is tickled over on to its back: the cloth, whole, behind it. Cut out round a panda sitting up it was two blue strips."""
    def scene(R):
        s = K.Scene()
        W2.cape(0)(s, R, dict(f, chest=(f['chest'][0] + 12, *f['chest'][1:])))
        return s, ['cape']
    return dict(kind='neck', scene=scene, look=W2.CAPE, anchor=(0, 0, 0), tall=f['tall'])


def walking_away(it, gone):
    """What hangs in front is not seen from behind: past a leg it was a stray line, or a blob stuck to a foot."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        return s, [g for g in keep if g not in gone] if K.camera()[2] @ R[:, 2] < -0.2 else keep
    return dict(it, scene=scene)


# --- a beanie for the unicorn, its horn out through the front (the panda's is in pu_wear.py) ------------------------------------------------------
def beanie(s, R, f):
    (cx, cy, cz), (a, b, c) = f['dome']
    s.group('hat', k=3)
    s.egg('hat', R @ v3(0, cy + 0.67 * b, cz - 1), v3(0.83 * a, 0.55 * b, 0.86 * c), R, part='hat', rest=((0, 0, 0), (56, 45, 51)))
    s.group('bob', k=2)
    s.egg('bob', R @ v3(0, cy + 1.27 * b, cz - 3), v3(10.5, 10.5, 10.5), R, part='bob', rest=((0, 0, 0), (12, 12, 12)))
    s.group('brim', k=4)
    ring = [R @ v3(0.82 * a * math.cos(q), cy + 0.56 * b - 3.5 * math.sin(q), cz + 0.86 * c * math.sin(q) - 1) for q in np.linspace(0, 2 * math.pi, 37)]
    for i, (p, q) in enumerate(zip(ring, ring[1:])):
        s.limb('brim', p, q, 7.5, 7.5, part='brim', rest=((i * 9.0, 0, 0), 9))


def cloak(f):
    """The star cape for the panda, sitting up: over its shoulders, with the collar and the clasp. On its back it is `draped`."""
    lies = lambda t, down=0.0: necklace(W2.cape(t, down), W2.CAPE, W2.FOLDS if t < 0.4 else ['cape'], bare=t > 0.5)(f)
    ts = [i / (W.STEPS - 1) for i in range(1, W.STEPS)]
    return dict(necklace(W2.cape(0), W2.CAPE, W2.FOLDS)(f), shapes=[lies(t) for t in ts])


# On all fours, asleep or up a wall it lies over the back, down to a pale hem, and goes with the chest: hung from the neck it was a loose blue patch
# that floated as the head went down. The tail shows behind it. All from the middle of the chest, as the models stand them; then the hem, how far back
# and how far forward it goes, how big its stars are and where (along the back, and round from the spine), and where the record's `chest` is.
BACK = dict(
    panda=dict(body=[((0, 0, 0), (41, 41, 36)), ((0, -2, -29), (47, 44, 40)), ((0, -1, -58), (46, 43, 41))], hem=7.0, rear=58.0, front=20.0, size=1.0, off=(0, -28, 26),
               stars=((-2, 47), (-26, 26), (-34, 62), (-58, 42), (-74, 14), (-78, 63), (-8, 8))),
    unicorn=dict(body=[((0, 0, 0), (24.4, 25.6, 24.5)), ((0, -2, -27), (25.6, 25.4, 32)), ((0, -1, -53), (25.4, 26.5, 27))], neck=((0, 6, 6), (0, 40, 24), 20), hem=4.0, rear=47.0, front=16.0, size=0.72, off=(0, -12, 24),
                 stars=((-4, 34), (-18, 12), (-24, 40), (-42, 26), (-58, 8), (-60, 42))))
_HEM, _REAR = unit(v3(0, -1, 0.10)), unit(v3(0, -0.75, -1))


def draped(sp, f):
    b, k = BACK[sp], BACK[sp]['size']

    def starry(q):
        out, wide = np.zeros(len(q), bool), b['body'][0][1][0] * 1.2
        round_ = wide * np.arctan2(np.abs(q[:, 0]), q[:, 1])              # along the cloth, from its spine down either side
        for z, a in b['stars']:
            out |= W2.star(np.stack([(q[:, 2] - z) * 1.1 / k, (a - round_) * 1.1 / k, np.ones(len(q))], 1))
        return out

    def scene(R):
        s = K.Scene()
        s.group('chest', k=17 * k)
        for c, r in b['body']:
            s.egg('chest', R @ v3(c), r, R)
        if 'neck' in b:
            p, q, r = b['neck']
            s.limb('chest', R @ v3(p), R @ v3(q), r, r)
        s.group('cape', k=12 * k)
        for c, r in b['body']:
            c, r = v3(c), v3(r) + v3(4.5, 4.5, 5) * k
            cut = [(_HEM, b['hem'] - float(c @ _HEM), 1.5), (_REAR, b['rear'] - float(c @ _REAR), 1.5), (v3(0, 0, 1), b['front'] - c[2], 1.5)]
            s.egg('cape', R @ c, r, R, part='cape', rest=(tuple(c), tuple(r)), cut=cut)
        if 'neck' not in b:
            return s, ['cape']
        p, q, r = b['neck']                                                # the collar and clasp it has sitting up: without them it was a saddle cloth
        p, q = v3(p), v3(q)
        d = unit(q - p)
        side, down = v3(1, 0, 0), unit(np.cross(v3(1, 0, 0), d))
        c = p + d * 7.0
        way = lambda a, out: c + (side * math.cos(a) + down * math.sin(a)) * (r + out)
        s.group('collar', k=0.6)
        pts = [R @ way(a, 2.5) for a in np.linspace(0, 2 * math.pi, 41)]
        for a, e in zip(pts, pts[1:]):
            s.limb('collar', a, e, 4.8, 4.8, part='collar')
        front = max((way(a, 6.0) for a in (math.pi / 2, -math.pi / 2)), key=lambda v: v[2])
        s.group('pin', k=1)
        s.egg('pin', R @ front, (7.5, 7.5, 4.0), R, part='pin')
        return s, ['cape', 'collar', 'pin']
    edge = lambda q: np.maximum(q @ _HEM - b['hem'], q @ _REAR - b['rear']) > -7.0 * k
    return dict(kind='neck', scene=scene, look=K.Look('#4B4C9A', {'collar': '#E9E4F7', 'pin': '#FFD45C'}, [('#FFF0C2', ('cape',), starry), ('#E9E4F7', ('cape',), edge)]), anchor=(0, 0, 0), tall=f['tall'])


def edge_of(f, r, back, up=0.0):
    """The plane a cap is cut off by: which way is out of it, and how far from the middle of the skull."""
    way = unit(v3(0, -1, back))
    return way, float(way @ v3(0, f['brow'] + up - f['dome'][0][1], r[2] * 0.85))


TIED = 0.42                                                                # how much lower behind than in front


def knotted(r, way, e):
    z, at = r[0] / 60, -0.90 * r[2]
    return v3(0.26 * r[0], (way[2] * at - e) / -way[1] + 6 * z, at - 5 * z)


def kerchief(s, R, f):
    """A pirate's, on the unicorn: low over the back of its head and knotted there, where it is seen from both sides, with two long ends. Tied beside one ear
    it was a toadstool from the other side."""
    c, r = v3(f['dome'][0]), v3(f['dome'][1]) + v3(2, 4, 2)
    way, e = edge_of(f, r, TIED)
    s.group('cap', k=3)
    s.egg('cap', R @ c, r, R, part='cap', rest=((0, 0, 0), r), cut=[(way, e, 9.0)])
    z, p, us = r[0] / 60, c + knotted(r, way, e), R.T @ K.camera()[2]
    side = min(1.0, max(0.0, (0.80 - us[2] / math.hypot(us[0], us[2])) / 0.20))      # and they come out as it turns, not all at once
    s.group('ends', k=1)
    for q, long in (((0.66, -0.22, -0.90), 40), ((0.10, -0.70, -1.0), 44)) if side > 0.15 else ():      # from in front they are behind its neck: a red scrap showed under its chin
        s.limb('ends', R @ p, R @ (p + unit(v3(q)) * long * z * side), 4.5 * z, 10.5 * z, flat=0.40, near=R @ v3(0.7, 0.2, -0.5), part='cap', rest=((0, 200, 0), 24))
    s.group('knot', k=1)
    s.egg('knot', R @ p, v3(9, 9, 9) * z, R, part='knot')


def kerchief_look(f):
    import duckling_wardrobe as D
    r = v3(f['dome'][1]) + v3(2, 4, 2)
    way, e = edge_of(f, r, TIED)
    cap = lambda q: q[:, 1] < 150
    k = unit(knotted(r, way, e))
    a, b = np.cross(k, unit(np.cross(k, v3(0, 1, 0)))), unit(np.cross(k, v3(0, 1, 0)))

    def creased(q):                                                        # the cloth is pulled together at the knot
        u = q / np.maximum(np.linalg.norm(q, axis=1), 1e-6)[:, None]
        t, x, y = u @ k, u @ a, u @ b
        far = np.arccos(np.clip(t, -1, 1))
        return cap(q) & np.logical_or.reduce([(np.abs(x * math.sin(w) - y * math.cos(w)) < 0.030 * np.clip((long - far) / 0.5, 0, 1)) & (x * math.cos(w) + y * math.sin(w) > 0) for w, long in ((math.pi - 0.95, 1.15), (math.pi - 0.05, 0.95), (math.pi + 0.85, 1.15))])
    return K.Look(D.RED, {'knot': '#C93C48'}, [('#FFFFFF', ('cap',), lambda q: D.spots(60, 0.075)(q) & cap(q)), ('#C93C48', ('cap',), lambda q: (q @ way > e - 8.0) & cap(q)), ('#A92C38', ('cap',), creased)])


FLAP = (8.0, 27.0, 17.0)


def flyer(s, R, f):
    """The aviator's cap on the unicorn: soft leather with a woolly edge, and a long flap over each ear. With short ones it was a soldier's helmet from the side."""
    (cx, cy, cz), r = f['dome']
    r = v3(r) + v3(3, 4, 4)
    way, e = edge_of(f, r, 0.30)
    s.group('cap', k=5)
    s.egg('cap', R @ v3(cx, cy, cz), r, R, part='cap', rest=((0, 0, 0), r), cut=[(way, e, 2.0)])
    for sd in (1, -1):
        s.egg('cap', R @ v3(sd * (r[0] - 6), f['ear'] - 9, -10), FLAP, R @ rot(0, 0, sd * 8), part='flap', rest=((0, 0, 0), FLAP))
    for sd in (1, -1):
        q, n = on(dict(f, dome=((cx, cy, cz), tuple(r))), sd * 20, f['brow'] + 15, 3)
        g = 'lens%d' % sd
        s.group(g, k=1)
        s.egg(g, R @ q, (15.5, 15.5, 6), R @ K.aim(v3(0, 1, 0), n), part='lens', rest=((0, 0, 0), (15.5, 15.5, 6)))


def flyer_look(f):
    r = v3(f['dome'][1]) + v3(3, 4, 4)
    way, e = edge_of(f, r, 0.30)
    y = f['brow'] + 15 - f['dome'][0][1]
    wool = '#F6E7C8'
    return K.Look('#B98A5A', {'lens': '#E2A52C'}, [('#8C6440', ('cap',), W.seam), ('#7A5638', ('cap',), lambda q: np.abs(q[:, 1] - y) < 3.6), (wool, ('cap',), lambda q: q @ way > e - 7.5),
                                                     (wool, ('flap',), lambda q: (q[:, 1] / FLAP[1]) ** 2 + (q[:, 2] / FLAP[2]) ** 2 > 0.52), *W.AVIATOR.marks[2:]])


RABHOG = ('bear_hood', 'dino_hood', 'flower_bonnet')                        # the other chats' things, built to the same measurements
DUCK_HEAD, DUCK_NECK = ('bee_antennae', 'devil_horns', 'moon_nightcap', 'pirate_bandana', 'santa_hat'), ('bead_necklace', 'bell_collar', 'heart_tag', 'lei', 'lucky_charm', 'pearl_necklace')
HANGS = dict(bell_collar=('bell',), heart_tag=('tag',), lucky_charm=('coin',))


def borrowed(sp, f, over, snug=None):
    import duckling_wardrobe as D
    import rabhog_wardrobe as H
    f, over = (dict(q, tuft=0.0, flat=28.0 if sp == 'unicorn' else 0.74 * f['hood'][2]) for q in (f, over))      # flat enough in front for a snout to come out of it
    if sp == 'panda':
        D_ITEMS = dict(D.ITEMS, lucky_charm=necklace(charm, D.CHARM, ['b%d' % i for i in range(16)] + ['coin'], ('coin',)))
    else:
        D_ITEMS = D.ITEMS
    out = {**{n: H.ITEMS[n](over) for n in RABHOG}, **{n: D.ITEMS[n](over) for n in DUCK_HEAD}, **{n: D_ITEMS[n](dict(f, neck=snug or f['neck'])) for n in DUCK_NECK}}
    out.update({n: W.standing(out[n], over) for n in ('santa_hat', 'moon_nightcap')})
    out.update({n: walking_away(facing_us(out[n]) if sp == 'panda' else out[n], gone) for n, gone in HANGS.items()})
    return out


def wardrobe(sp):
    f = FIT[sp]
    c, r = f['dome']
    over = dict(f, dome=(c, (r[0] + 1.4 * f['hair'], r[1] + 1.4 * f['hair'], r[2] + 2.3 * f['hair'])))      # a cap goes on over the forelock and the crest, not under them
    if sp == 'unicorn':
        over['head'] = under_a_hat
    band = dict(over, brow=33.0, hair=3.0, dome=(c, (r[0] + 3, r[1] + 11, r[2] + 6)))      # a band goes round its brow, not round its hair
    items = {**{n: W.ITEMS[n](over if n.endswith('cap') else f) for n in THEIRS}, **{n: it(over) for n, it in W2.ITEMS.items()}, **{n + '+': it(over) for n, it in W2.WITH.items()}, **{n: it(band if n in ('visor', 'sweatband') and sp == 'unicorn' else dict(f, brow=37.0) if n == 'visor' else over if n == 'astronaut_helmet' else f) for n, it in ITEMS.items()}}
    if sp == 'panda':
        snug = dict(f, neck=(45, 33, 9))                                       # what sits in front of its neck, back against the chest
        near = {n: towards_us(q) for n, q in (('bow_tie', W.bow_tie), ('necktie', necktie), ('bandana', bandana))}
        items.update(bow_tie=necklace(near['bow_tie'], W.BOW, ['bow', 'knot'])(snug), necktie=necklace(near['necktie'], TIE, ['collar', 'blade', 'knot'], ('blade',), ends=ends(near['necktie']))(snug),
                     bandana=necklace(near['bandana'], CLOTH, ['ring', 'point', 'ends'], ('point',), ends=ends(near['bandana']))(f), **{n: it(dict(over, head=no_ears)) for n, it in (('cowboy_hat', W2.ITEMS['cowboy_hat']), ('disco_headphones', W.ITEMS['disco_headphones']))})
    items.update(borrowed(sp, f, over, (45, 33, 9) if sp == 'panda' else None))
    if sp == 'unicorn':
        items['pirate_bandana'] = hat(kerchief, kerchief_look(over), ['cap', 'ends', 'knot'])(over)
        items['aviator_cap'] = hat(flyer, flyer_look(over), W.LENS, True)(over)
    items['flower_bonnet'] = near_ribbon(items['flower_bonnet'])
    if sp == 'panda':
        items['star_cape'] = cloak(f)
        import duckling_wardrobe as D
        items['pearl_necklace'] = necklace(D.beads(18, 8.4, ['pearl']), K.Look('#FFFDF8'), ['b%d' % i for i in range(18)])(dict(f, neck=(45, 33, 9), tuft=0.0))      # two dozen small ones were all outline
        items.update({n: near_side(items[n]) for n in DUCK_NECK})
        items.update({n + '-us': facing_us(facing_us(items[n])) for n in ('bell_collar', 'heart_tag', 'lucky_charm')})
        items['necktie-us'] = facing_us(facing_us(necklace(lambda s, R, f: necktie(s, R, f, 0.62, 1.0), TIE, ['collar', 'blade', 'knot'])(snug)))
        items['star_cape-front'], items['cape_back0'] = necklace(W2.cape(0), W2.CAPE, ['collar', 'pin'])(f), cape_behind(f)
    x, q = over['dome']
    room = dict(over, dome=(x, tuple(v + (7 if sp == 'unicorn' else 0) for v in q)))
    items.update({f'astronaut_helmet+{i}': ringed(room, down) for i, down in enumerate(SLIDES_DOWN, 1)})
    items['astronaut_helmet+'] = W2.helmet(room)      # glass and ring in one: the ring by itself turned with its head, out past the glass
    items['star_cape-0'] = draped(sp, f)
    items['cowboy_hat'] = brim(items['cowboy_hat'], over)
    if sp == 'unicorn':
        import duckling_wardrobe as D
        items['pearl_necklace'] = necklace(D.beads(12, 8.6, ['pearl']), K.Look('#FFFDF8'), ['b%d' % i for i in range(12)])(dict(f, neck=(23, 23, 9), tuft=0.0))      # few and big: on so thin a neck two dozen were all outline
        items['tiara'] = hat(coronet, K.Look('#F4F6FC', {'heart': '#F2749E'}), ['points', 'gem0'])(f)
    if sp == 'unicorn':                                                    # its star sat half behind the horn, and looked like a chip off it
        items['cowboy_hat'] = dict(items['cowboy_hat'], look=K.Look(W2.COWBOY.coat, W2.COWBOY.parts, W2.COWBOY.marks[:1]))
    for n, gone in dict(bandana=('point',), necktie=('blade', 'knot'), bow_tie=('bow', 'knot')).items():
        items[n] = walking_away(items[n], gone)
    if sp == 'panda':
        import duckling_wardrobe as D
        D.short_tassel(sp)                                                 # it ended on the patch round its eye
    items.update({n: it for n, it in F.items(sp, f).items() if n != 'sweatband'})      # its own is round the head
    if sp == 'panda':                                                      # off the edge of its head, or down over its eye: a little further in, or up
        for n, (inward, up) in dict(bamboo_sprig=(0.66, 2), cherry_clip=(0.92, 11), flower_clip=(0.94, 6)).items():
            x, y, at, way = F._fixed(items[n])                             # from where it was made, not from where it was put last: it crept inward each time the wardrobe was built
            at = v3(at[0] * inward, min(at[1] + up, 0.86 * r[1]), 0)
            F._base[id(f), sp, n] = x, y, v3(at[0], at[1], r[2] * math.sqrt(max(0.1, 1 - (at[0] / r[0]) ** 2 - (at[1] / r[1]) ** 2))), way
    items.update(pu_swordworn.items(sp, f))
    items.update({f'{n}-{i + 1}': q for n, it in items.items() for i, q in enumerate(it.get('shapes', ()))})
    items.update({f'{n}-{i + 1}n': q for n, it in items.items() for i, q in enumerate(it.get('down', ()))})
    items.update({f'{n}-e{i + 1}': q for n, it in items.items() for i, q in enumerate(it.get('ends', ()))})
    items.update({n + '-low': it['low'] for n, it in items.items() if 'low' in it})
    import pu_wear
    pu_wear.MODEL = importlib.import_module(sp + '_model')
    items.update({k + '0': it for k, it in pu_wear.ITEMS[sp].items()})                # the first three, which every clip is tried in
    items['beanie'] = items['head0'] if sp == 'panda' else hat(beanie, HAT, ['hat', 'bob', 'brim'])(dict(f, head=under_a_hat, dome=((0, 1, 0), (65.0, 57.0, 66.0))))
    w = W.Own(items)
    w.floor, w.tall, w.lows, w.middles = f['floor'], f['tall'], {}, {}
    return w


MOVES = lambda sp: ('clips', 'play', 'scenes', 'low', 'dragon') + ('gallop',) * (sp == 'unicorn')      # the modules its clips are in


def fitted(sp, clip, r, n):
    """The record a neck thing hangs by."""
    if sp == 'panda' and clip in ON_ITS_BACK:                                      # so on its back the neck thing always lies over it, and slips down clear of the mouth
        lies = min(1.0, max(0.0, (r['neck'][5] + 30) / 30))
        d = (5.0 if n in ('scarf', 'neck0') else 12.0 if n == 'lei' else -2.0) * lies
        return dict(r, neck=[r['neck'][0], r['neck'][1] - d, r['head'][2] + (1 if lies > 0.5 else -1), *r['neck'][3:]])
    if sp == 'panda' and clip not in ('panda_roll', 'lie-down') and n in ('scarf', 'neck0'):       # asleep its chin is down over the lot: it shows beside its cheek
        down = min(1.0, max(0.0, (28 - (r['head'][1] - r['neck'][1])) / 7)) * min(1.0, max(0.0, (54 - r['neck'][1]) / 8))
        return dict(r, neck=[r['neck'][0] - 31 * down, r['neck'][1] + 8 * down, *r['neck'][2:]])
    return r


def moment(sp, wd, clip, k, wear, up=62):
    mod = next(m for m in (importlib.import_module(f'{sp}_{q}') for q in MOVES(sp)) if clip in m.CLIPS)
    rs = O.recs(mod, clip)
    for n in wear:
        if wd.items[n]['kind'] == 'neck':
            rs = [fitted(sp, clip, r, n) if i == k else r for i, r in enumerate(rs)]
    if clip in ('climb', 'climb-down') and k is not None:                     # flat against the wall, an end would stick out past its paws
        wear = [n + '-low' if n + '-low' in wd.items else n for n in wear]
        if sp == 'panda':                                                  # only a red fleck of it shows past the arm
            wear = [n for n in wear if n != 'bow_tie']
    return W.half(W.dressed(wd, clip, k, rs, W.BOX(O.view([rs[k]], 3), up), wear=wear, mod=mod))


NOT_OURS = ('rain_hat', 'garden_hat')
USES = ['pu_wear', 'ottsq_wardrobe', 'ottsq_wardrobe2', 'flat_wardrobe', 'rabhog_wardrobe', 'duckling_wardrobe', 'kitten_wear', 'panda_sprig', 'pu_sword', 'pu_swordworn', 'ottsq_sword']      # for a game sheet's WEAR_USES
BRIMS = ('beanie', 'cowboy_hat', 'baseball_cap', 'visor')                      # a nod is seen in a brim before anything else: at ten degrees a picture it snapped from thin to deep


def names(sp, items):
    """Everything it can wear, for its game sheet: the game's name, and its pieces here, the one behind first."""
    base = [n for n in items if n[-1] not in '0+' and not n.endswith('-low') and not re.search(r'-(e?\d+n?|off|us|front)$|\+\d$', n) and 'flat' not in items[n] and n not in ('sprig', 'cloud_scarf')]
    more = {} if sp == 'panda' else dict(cloud_scarf=['cloud_scarf'], flower_crown=['head0'])      # the unicorn's own flowers, drawn before the others came
    return {**{n: [n + '+'] if n + '+' in items else ['cape_back0', n] if n == 'star_cape' and sp == 'panda' else [n] for n in base}, **{n: q for n, q in F.names(sp).items() if n != 'sweatband'}, 'glasses': ['face0'], **more}


def sided(sp):
    return tuple(sorted({*W.SIDED, *F.sided(sp), 'flower_crown'} & {*names(sp, wardrobe(sp).items)} - {'toy_sword'}))


def horned(got, it, yaw, pitch, zoom, out=0.40):
    """A flat hat with the unicorn's horn through it, as it comes through the ones made solid: the upper part of the horn is cut out of it."""
    import unicorn_model as M
    im, x0, y0 = got
    V, k, big = K.camera() @ rot(0, pitch) @ rot(yaw), K.PX * zoom, 4
    foot, way = v3(M.skull(0, 62, 0.97)), unit(v3(0, 1.0, 0.42))
    at = lambda f: V @ (foot + way * 47 * f - v3(it['anchor']))
    a, b = at(out), at(1.06)
    if (V @ foot)[2] < -8:                                                 # behind the hat, from the back
        return got
    px = lambda p: v3((p[0] - x0) * k, (y0 - p[1]) * k, 0) * big
    a, b = px(a), px(b)
    r, tip = (7.4 * (1 - out) + 0.9 * out + 2.2) * k * big, 2.6 * k * big
    d = unit(b - a)
    n = v3(-d[1], d[0], 0)

    def cone(grow):
        m = Image.new('L', (im.width * big, im.height * big))
        w = ImageDraw.Draw(m)
        w.polygon([tuple((a + n * (r + grow))[:2]), tuple((b + n * (tip + grow))[:2]), tuple((b - n * (tip + grow))[:2]), tuple((a - n * (r + grow))[:2])], fill=255)
        h = 0.45 * (r + grow)                                              # the hole's near rim, seen a little from above
        q = [a + n * (r + grow) * math.cos(t) - d * h * math.sin(t) for t in np.linspace(0, math.pi, 24)]
        w.polygon([tuple(v[:2]) for v in q], fill=255)
        return m.resize(im.size, Image.LANCZOS)
    hole, rim = np.asarray(cone(0)) / 255.0, np.asarray(cone(2.4 * k * big)) / 255.0
    c = np.asarray(im).astype(float).copy()
    al = c[:, :, 3] / 255.0
    ink = np.clip(rim - hole, 0, 1) * (al > 0.5)
    c[:, :, :3] = c[:, :, :3] * (1 - ink[..., None]) + v3([int(LINE[i:i + 2], 16) for i in (1, 3, 5)]) * ink[..., None]
    c[:, :, 3] *= 1 - hole
    return Image.fromarray(np.clip(np.rint(c), 0, 255).astype('u1'), 'RGBA'), x0, y0


ARM = dict(sunglasses='#4A3A4E', heart_glasses='#E4508C', star_glasses='#F2B63C')


def armed(got, it, zoom):
    """One lens, seen from the side, with the arm that goes back to its ear: without it a lens was a patch on its cheek."""
    im, x0, y0 = got
    k, big, back = K.PX * zoom, 4, 19.0
    s = -1 if it['side'] == 'l' else 1
    add = math.ceil(back * k)
    al = np.asarray(im)[:, :, 3] > 120
    row = min(im.height - 1, max(0, round(y0 * k - 3.0 * k)))                  # a little over the middle of its eye
    xs = np.flatnonzero(al[row])
    if not len(xs):
        return got
    edge = xs[0] + 1.5 * k if s < 0 else xs[-1] - 1.5 * k
    out = Image.new('RGBA', (im.width + add, im.height))
    left = add if s < 0 else 0
    pen = Image.new('RGBA', (out.width * big, out.height * big))
    d, (a, b) = ImageDraw.Draw(pen), ((left + edge) * big, (left + edge + s * back * k) * big)
    y, up = row * big, 3.0 * k * big
    d.line([a, y, b, y - up], fill=LINE, width=round(5.4 * k * big))
    d.line([a, y, b - s * 1.4 * k * big, y - up], fill=ARM[it['flat']], width=round(2.4 * k * big))
    out.alpha_composite(pen.resize(out.size, Image.LANCZOS))
    out.alpha_composite(im, (left, 0))
    return out, x0 - left / k, y0


SQUASH, NARROW = (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.42, 0.35, 0.29, 0.24), (1.0, 0.94, 0.88, 0.82)      # how far down on to its head a hat goes, and in at the sides
HOODS = 'bear_hood', 'dino_hood', 'frog_hood'
STAYS = 'aviator_cap', 'pirate_bandana', 'alice_band', 'sweatband', 'visor', 'devil_horns'      # on through the panda's roll: close round its head. (Headphones lay with one cup on its shoulder, and a hood's ears went through the floor: they fly, as hats do)
OFF, ON_AGAIN, TOSS = 31, 72, 112.0                                         # the rest is thrown up as it goes over: pictures of panda_roll, and how high
LOWER = dict(headphones=55.0, disco_headphones=55.0, moon_nightcap=72.0, knight_helmet=74.0, santa_hat=83.0, jester_hat=87.0, cowboy_hat=92.0, tricorn=92.0)      # the tall ones, or the panda's window (170 px above its feet) cuts them off upside down
BRIM = 34.0                                                                # what is under this, up from the middle of its head, keeps its shape


SLIDES_DOWN = 0.045, 0.09, 0.13, 0.17                                      # the astronaut's ring: how far down the glass it slips as its head sinks to the floor, by the glass's half height


def ringed(fit, down):
    """ottsq_wardrobe2.helmet with its ring lower on the glass. The glass rests on the floor when the critter lies down; its head goes on sinking, and the ring lay
    across its nose and mouth all through a nap."""
    G, first = W2.globe(fit), W2.glass(fit)['picture']
    y = 0.52 + down
    x, low = math.sqrt(0.895 - y * y), 0.92 + 0.8 * down

    def picture(zoom):
        im, left, top = first(zoom)
        k, m = K.PX * zoom, 3
        big = Image.new('RGBA', (im.width * m, im.height * m))
        d, c = ImageDraw.Draw(big), im.width * m / 2
        at = lambda t: (c + x * (2 * t - 1) * G * k * m, c + (y * ((1 - t) ** 2 + t * t) + low * 2 * t * (1 - t)) * G * k * m)
        pts = [at(t) for t in np.linspace(0, 1, 60)]
        im.paste((0, 0, 0, 0), (0, 0), W2.below([(p / m, q / m) for p, q in pts], im.size))
        for wide, colour in ((11.5, (107, 74, 58, 255)), (7.5, (232, 238, 247, 255))):
            for p, q in pts:
                w = wide * k * m
                d.ellipse([p - w, q - w, p + w, q + w], fill=colour)
        p, q = at(0.867)
        for w, colour in ((7, (107, 74, 58, 255)), (4.5, (228, 80, 92, 255))):
            d.ellipse([p - w * k * m, q - w * k * m, p + w * k * m, q + w * k * m], fill=colour)
        im.alpha_composite(big.resize(im.size, Image.LANCZOS))
        return im, left, top
    return dict(kind='globe', picture=picture, size=G)


def squashed(got, base, sy, sx, zoom):
    """A hat between its head and the floor: the picture pressed down towards its brim (`base`, in units, y up from where it hangs), and the line
    round it drawn again as thick as it was."""
    im, x0, y0 = got
    k = K.PX * zoom
    line = max(0, min(im.height, round((y0 - base) * k)))                      # the row the brim is on
    top, low = im.crop((0, 0, im.width, line)), im.crop((0, line, im.width, im.height))
    h = max(1, round(line * sy))
    out = Image.new('RGBA', (im.width, h + low.height))
    mul = lambda q: Image.fromarray((np.asarray(q).astype(float) * np.where(np.arange(4) < 3, np.asarray(q)[..., 3:] / 255.0, 1.0)).astype('u1'), 'RGBA')

    def un(q):
        a = np.asarray(q).astype(float)
        a[..., :3] = np.clip(a[..., :3] * 255.0 / np.maximum(a[..., 3:], 1), 0, 255)
        return Image.fromarray(a.astype('u1'), 'RGBA')
    if line:
        out.paste(un(mul(top).resize((im.width, h), Image.LANCZOS)), (0, 0))
    out.paste(low, (0, h))
    if sx < 1:
        w = max(1, round(out.width * sx))
        out = un(mul(out).resize((w, out.height), Image.LANCZOS))
    a = out.getchannel('A')
    pad = Image.new('L', (a.width + 40, a.height + 40))
    pad.paste(a, (20, 20))
    thin = pad.filter(ImageFilter.MinFilter(max(3, 2 * round(K.LINE * k * 0.42) + 1))).crop((20, 20, 20 + a.width, 20 + a.height))
    c, edge = np.asarray(out).astype(float).copy(), (np.asarray(a).astype(float) - np.asarray(thin)) / 255.0
    edge[h + 2:] = 0                                                       # under its brim it is as it was
    c[..., :3] = c[..., :3] * (1 - edge[..., None]) + v3([int(LINE[i:i + 2], 16) for i in (1, 3, 5)]) * edge[..., None]
    return Image.fromarray(np.clip(np.rint(c), 0, 255).astype('u1'), 'RGBA'), x0 * sx, base + (y0 - base) * sy if line else y0


class Game(W.Own):
    """The wardrobe as kit_export.py asks for it (panda_game.py, unicorn_game.py): the same rules as moment() and ottsq_wardrobe.dressed(), and the panda's sprig."""
    def __init__(self, sp):
        w = wardrobe(sp)
        super().__init__(w.items)
        self.sp, self.floor, self.lows, self.w, self.edges, self.flat = sp, w.floor, {}, w, {}, {}
        if sp == 'panda':
            self.items['sprig'] = dict(kind='sprig')

    def base(self, name, yaw, pitch):
        """How high a hat's brim is over the place it hangs from, in the picture of it from there."""
        return BRIM * math.cos(math.radians(pitch)) - float((rot(0, pitch) @ rot(yaw) @ v3(self.items[name]['anchor']))[1])

    def pressed(self, n, clip, rs, floor):
        """Picture by picture, how a hat is squashed so that it stays over the floor while its head is upside down: the name of the drawing for each."""
        def fits(r):
            here = self.place(n, r)
            if not here:
                return 1.0, 1.0
            yaw, pitch, x, y, lean, _ = here
            key = n, yaw, pitch
            if key not in self.edges:
                im, x0, y0 = self.view(n, yaw, pitch, 1)
                rows, cols = np.nonzero(np.asarray(im)[:, :, 3] > 128)
                self.edges[key] = x0 + cols / K.PX, y0 - rows / K.PX
            (px, py), b, q = self.edges[key], self.base(n, yaw, pitch), math.radians(lean)
            low = lambda sy, sx: y + float(np.min(np.where(py > b, b + (py - b) * sy, py) * math.cos(q) - px * sx * math.sin(q)))
            hood = n in HOODS                                              # close round its whole head: pressed far it left its head bare on that side
            for sx in NARROW[:2] if hood else NARROW:
                for sy in SQUASH[:4] if hood else SQUASH:
                    if low(sy, sx) >= floor(r):
                        return sy, sx
            return (SQUASH[3], NARROW[1]) if hood else (SQUASH[-1], NARROW[-1])
        got = [fits(r) for r in rs]
        out = []
        for i in range(len(got)):                                          # it gives a little before it touches, and takes a moment to spring back
            near = [(max(g[0], 1 - (1 - g[0]) * f), max(g[1], 1 - (1 - g[1]) * f)) for d, f in ((-2, 0.4), (-1, 0.75), (0, 1.0), (1, 0.75), (2, 0.4)) for g in got[max(0, i + d):max(0, i + d) + 1]]
            sy, sx = (min(q[a] for q in near) for a in (0, 1))
            sy, sx = min(SQUASH, key=lambda q: abs(q - sy)), min(NARROW, key=lambda q: abs(q - sx))
            out.append(n if (sy, sx) == (1.0, 1.0) else f'{n}~{round(sy * 100)}~{round(sx * 100)}')
        for m in {*out} - {n}:
            self.items.setdefault(m, self.items[n])
        return out

    def tossed(self, n, k, rs):
        """In the roll a hat comes off as the head goes over, turns once in the air at the speed the head turned, and is caught on the way up.
        Under the head it was cut off flat at the floor, and pressed flat instead it was a line nobody could have named."""
        a, b, u = seen(rs[OFF], 'head'), seen(rs[ON_AGAIN], 'head'), (k - OFF) / (ON_AGAIN - OFF)
        at = lambda p, q: p + (q - p) * u
        way = math.copysign(360.0, a[6])
        go = lambda i: rs[i]['path'][0]
        by = (at(go(OFF), go(ON_AGAIN)) - go(k)) * math.copysign(1.0, a[6])      # it flies at one speed over the ground, while the panda rolls ahead under it
        (ax, ay, *_), (bx, cy, *_) = rs[OFF]['crown'], rs[ON_AGAIN]['crown']
        x, y = at(ax, bx) + by, at(ay, cy) + LOWER.get(n.split('-')[0], TOSS) * 4 * u * (1 - u)
        if n == 'astronaut_helmet+':                                       # by its middle, and higher: it is big
            (gx, gy), (hx, hy) = a[:2], b[:2]
            return dict(rs[k], thrown=(at(gx, hx) + by, at(gy, hy) + 140.0 * 4 * u * (1 - u), at(0.0, way)))
        lean = at(a[6], b[6] + way)
        if n in (*HOODS, 'flower_bonnet'):                                 # it hangs from its brow, and turns about its own middle
            sn, cs = (lambda q: math.sin(math.radians(q))), (lambda q: math.cos(math.radians(q)))
            x, y = x + 52 * (sn(lean) - at(sn(a[6]), sn(b[6]))), y + 52 * (cs(lean) - at(cs(a[6]), cs(b[6])))
        return dict(rs[k], leans=True, crown=[x, y, 0.0], head=[x, y, *rs[k]['head'][2:4], at(a[4], b[4]), at(a[5], b[5]), lean])

    def view(self, name, yaw, pitch, zoom):
        if '~' in name:                                                    # a hat squashed flat
            n, sy, sx = name.split('~')
            return squashed(self.view(n, yaw, pitch, zoom), self.base(n, yaw, pitch), int(sy) / 100, int(sx) / 100, zoom)
        if name.startswith('sprig'):
            import panda_sprig as S
            return S.view(S.SLIDES[int(name[5])], yaw, pitch, zoom, name.endswith('s'))
        got, it = super().view(name, yaw, pitch, zoom), self.items[name]
        if name == pu_swordworn.ITEM:
            return pu_swordworn.view(name, self.sp, got, zoom)
        if it['kind'] == 'lens' and pitch:
            return armed(got, it, zoom)
        if self.sp == 'unicorn' and name == 'devil_horns' and abs(yaw) > 35:   # side on, its own horn is in front of the far one
            return horned(got, it, yaw, pitch, zoom, 0.12)
        if self.sp == 'unicorn' and it.get('flat') in F.ROUND:
            return horned(got, it, yaw, pitch, zoom)
        if it.get('flat') in F.SPOT and it['flat'] != 'plaster':                # turned to its edge it is never thinner than this: a feather was a needle
            _, _, at, way = F.base(it)
            M = rot(0, pitch) @ rot(yaw)
            w = min(1.0, max(0.3, abs((M @ way)[2]) / max(0.35, way[2])))
            if w < 0.62:
                (im, x, y), mid = got, (M @ (at - v3(it['anchor'])))[0]
                got = F.scaled(im, 0.62 / w, 1.0), mid - (mid - x) * 0.62 / w, y
        return got

    def place(self, name, r):
        if name.startswith('sprig'):
            import panda_sprig as S
            *_, yaw, pitch, lean = seen(r, 'head')
            x, y, _ = r['anchors']['mouth']
            return round(yaw / S.STEP) * S.STEP, round(pitch / S.STEP) * S.STEP, x, y, lean, False
        here = super().place(name, r)
        if name == 'astronaut_helmet+' and 'thrown' in r:
            return 0, 0, *r['thrown'], False
        if here and self.items[name]['kind'] == 'lens' and self.items[name]['flat'] != 'monocle' and len(r['eyes']) == 1:
            return here[0], 1, *here[2:]                                  # side on: the arm that goes back to its ear shows
        if name in BRIMS:
            here = here[0], round(seen(r, 'head')[5] / 4) * 4, *here[2:]
        return here

    def shape(self, n, end, low):
        return f'{n}-e{end}' if end and f'{n}-e{end}' in self.items else n + '-low' if low and n + '-low' in self.items else n

    def lies_on_it(self, clip, k, rs):
        """In the roll: is its back to the floor, with the cape behind it (1), or the whole cape under it (2)?"""
        if self.sp != 'panda' or clip != 'panda_roll':
            return 0
        x, y, _ = rot(*seen(rs[k], 'chest')[4:7]) @ v3(0, 1, 0)
        return 0 if y > -0.2 else 2 if x < 0 else 1

    def cape(self, n, mod, clip, k, rs):
        """Which of the cape's shapes: by how level its body is, in every clip (by the names of the poses, it hung upright on a unicorn in full gallop).
        0 sitting up; from 3 on it lies over the back. A loop has one shape, and it does not change to and fro."""
        key = n, clip
        if key not in self.flat:
            loop, up, pitch = mod.CLIPS[clip].loop, 70.0 if self.sp == 'panda' else 28.0, [r['chest'][5] for r in rs]
            tipped = [clip == 'panda_roll' and any(abs(r['head'][6]) > 20 for r in rs[max(0, i - 1):i + 2]) for i in range(len(rs))]      # rolled up, its pitch says nothing
            if loop:
                pitch = [sum(pitch) / len(pitch)] * len(pitch)
            v = [6 if t else max(0, min(6, round(6 * (up - p) / up))) for t, p in zip(tipped, pitch)]
            runs = [[a, len(list(g))] for a, g in itertools.groupby(q > 2 for q in v)]
            while len(runs) > 1 and min(m for _, m in runs) < 5:
                short = min(range(len(runs)), key=lambda i: runs[i][1])
                runs[short][0] = not runs[short][0]
                runs = [[a, sum(m for _, m in g)] for a, g in ((a, list(g)) for a, g in itertools.groupby(runs, key=lambda q: q[0]))]
            over = [a for a, m in runs for _ in range(m)]
            self.flat[key] = [6 if a else min(2, q) for a, q in zip(over, v)]
        v = self.flat[key][k]
        return f'{n}-{v}' if v else n

    def hung(self, n, mod, clip, k, rs, left):
        r, c, kind = rs[k], mod.CLIPS[clip], self.items[n]['kind']
        if n == pu_swordworn.ITEM:
            return pu_swordworn.hung(self.sp, mod, clip, k, rs)
        floor = None if clip in OFF_THE_FLOOR else r['box'][1] + 1                        # an end, or the sprig in a somersault, lies on the floor and does not go through it
        if kind == 'sprig':
            import panda_sprig as S
            p = c.pose(c.times()[k])
            slide = min(range(len(S.SLIDES)), key=lambda i: abs(S.SLIDES[i] - p['sprig']))
            licks = clip == 'groom' and 41 <= k <= 55                      # its paw is over its mouth then: the scrap of cheek that hides the smile would hide the paw
            return f'sprig{slide}' + ('s' if p['mouth'] < 0.04 and r.get('eyes') and not licks else ''), r, E.TOP, floor
        if n == 'astronaut_helmet+':
            if clip == 'panda_roll' and OFF < k < ON_AGAIN:
                return n, self.tossed(n, k, rs), E.TOP, None
            if {c.a, c.b} & {'loaf', 'nap'}:                              # its chin down, the globe rests on the floor
                rest = 82.0 if self.sp == 'unicorn' else 96.0
                down = max(0.0, rest - r['head'][1]) / self.items[n]['size'] * 0.65
                i = min(range(len(SLIDES_DOWN) + 1), key=lambda i: abs((0.0, *SLIDES_DOWN)[i] - down))
                return n + (str(i) if i else ''), dict(r, head=[r['head'][0], max(r['head'][1], rest), *r['head'][2:]]), None, floor
            return n, r, None, floor
        if n == 'cape_back0':
            return (n, r, E.UNDER, floor) if clip in ON_ITS_BACK else None
        if kind in ('face', 'lens') or n.endswith('+'):
            return n, r
        if self.items[n].get('shapes'):                                         # a cape goes with the body, in a shape for how level it is
            body = [dict(e, neck=[*e['neck'][:6], 0.4 * e['neck'][6]]) for e in rs]
            if self.sp == 'panda' and n == 'star_cape' and clip in ON_ITS_BACK:
                return n + '-front', fitted(self.sp, clip, r, n), None, floor
            m = self.cape(n, mod, clip, k, rs) if n == 'star_cape' else W.shape(self.w, n, mod, clip, k, rs)
            if n == 'star_cape' and (m[-1] == '6' or clip.startswith(('climb', 'wall')) or {c.a, c.b} <= {'loaf', 'nap'}):
                lies = self.lies_on_it(clip, k, rs)
                if clip == 'panda_roll' and k > 50:                    # by then it has slipped out of sight behind it, and stays there until it sits up
                    return None
                back = [dict(e, neck=[*(v3(e['chest'][:3]) - rot(*e['chest'][4:7]) @ v3(BACK[self.sp]['off'])), *e['chest'][3:]]) for e in rs]
                return n + '-0', W.steady(self.w, n + '-0', back, k, 3, bool(c.loop)), E.UNDER if lies else None, floor
            on = W.steady(self.w, m, body, k, 3, bool(c.loop))
            return m, fitted(self.sp, clip, on, n), None, floor            # on its back its collar and clasp lie over it all the time, not now and then
        if n in W.POINTED:
            r = W.steady(self.w, n, rs, k, 3, bool(c.loop), 'head')
        if kind == 'head' and clip == 'panda_roll' and not n.startswith('astronaut_helmet'):      # upside down in the roll it is squashed between head and floor
            if n not in STAYS and self.items[n].get('flat') not in F.SPOT:
                return (n + '-air' if n + '-air' in self.items else n, self.tossed(n, k, rs), E.HAT, None) if OFF < k < ON_AGAIN else (n, r)
            if n == 'devil_horns':                                         # too small to squash: they dip a little under the line, as its paws do, and are not sliced off
                return n, r, E.HAT, None
            key = n, left
            if key not in self.flat:
                self.flat[key] = self.pressed(n, clip, rs, lambda q: q['box'][1] + 1)
            return self.flat[key][k], r, E.HAT, floor
        if n == 'baseball_cap' and self.sp == 'unicorn' and seen(r, 'head')[5] > 8:      # its head right down: the white peak was a grin over its eyes
            q = seen(r, 'head')
            return n, dict(r, leans=True, head=[*q[:5], 8.0, q[6]])
        if kind == 'head':
            return n, r
        if clip == 'panda_roll' and abs(seen(r, 'head')[6]) > 60:          # its chin is on its chest: what is round its neck is in there, and only scraps of it came out
            return None
        if clip == 'climb':
            return None if self.sp == 'panda' and n in ('bow_tie', *(q for q in DUCK_NECK if q != 'lei')) else (n + '-low' if n + '-low' in self.items else n, r)
        if self.sp == 'unicorn' and n in UNDER_ITS_CHIN and clip in ('nap', 'fall-asleep', 'wake', 'stretch') and r['head'][1] - r['neck'][1] < 20.5:
            return None
        if clip not in self.lows:
            self.lows[clip] = [sum(q) for q in zip(*(W.under(rs, self.floor * h, c.loop, 2) for h, _ in W.ENDS))], W.under(rs, self.floor, c.loop)
        end, low = (q[k] for q in self.lows[clip])
        if self.sp == 'panda' and n == 'necktie':                              # lying down its tip was a grey scrap on a paw
            if clip == 'nap' or clip in ('fall-asleep', 'wake') and low:
                return None
            low = low or clip in ('stretch', 'sniff-a-low', 'sniff-b-low') and r['neck'][1] < 60
            end = 0 if low else end
            if low and clip in ('stretch', 'sniff-b-low'):
                return 'necktie-us', fitted(self.sp, clip, r, n), E.ON, floor
        if self.sp == 'panda' and clip == 'stretch' and n + '-us' in self.items:      # side on for long, and what hangs from it was out of sight
            return n + '-us', fitted(self.sp, clip, r, n), E.ON, floor
        if clip == 'fall-asleep' and n in ('scarf', 'neck0'):               # while it still nods the scarf stays put; then it slides round beside its cheek, once, in half a second
            up = max((i for i, q in enumerate(rs) if q['head'][1] - q['neck'][1] > 28), default=-1)
            w = min(1.0, max(0.0, (k - up + 6) / 9)) if up >= 0 else 1.0
            w, last = w * w * (3 - 2 * w), rs[-1]['neck']
            there = fitted(self.sp, clip, W.mirrored(rs[-1]) if left else rs[-1], n)['neck']
            dx, dy = there[0] + last[0] if left else there[0] - last[0], there[1] - last[1]
            q = W.mirrored(r) if left else r
            q = dict(q, neck=[q['neck'][0] + dx * w, q['neck'][1] + dy * w, *q['neck'][2:]])
            return self.shape(n, end, low), W.mirrored(q) if left else q, E.ON, floor
        if self.sp == 'panda' and n == 'necktie' and clip in ('lie-down', 'fall-asleep', 'nap', 'wake'):
            return self.shape(n, end, low), r, E.TOP, floor                # its tip lies on its paw, and stays there as the paw comes up to its cheek
        return self.shape(n, end, low), W.mirrored(fitted(self.sp, clip, W.mirrored(r), n)) if left else fitted(self.sp, clip, r, n), E.ON, floor


def turn(sp, out, *names):
    wd = wardrobe(sp)
    with O.gate(quiet=True):
        rows = [(n.replace('_', ' '), [moment(sp, wd, c, k, (n,)) for c, k in VIEWS[sp]]) for n in names or ITEMS]
    print(W.worn_sheet(rows, out))


def worn(sp, out, *asked):
    wd, rows = wardrobe(sp), []
    for a in asked:
        clip, wear, every = (a.split(':') + ['1'])[:3]
        mod = next(m for m in (importlib.import_module(f'{sp}_{q}') for q in MOVES(sp)) if clip in m.CLIPS)
        with O.gate(quiet=True):
            rows.append((f'{clip}   {wear}', [moment(sp, wd, clip, k, wear.split(',')) for k in range(0, len(O.recs(mod, clip)), int(every))]))
    print(W.worn_sheet(rows, out, 2000), len(wd.views), 'views')


def every(sp, out):
    """Every clip in the first hat, glasses and scarf, four pictures of each: OUT-1.png, OUT-2.png ..."""
    wd, rows = wardrobe(sp), []
    for m in MOVES(sp):
        mod = importlib.import_module(f'{sp}_{m}')
        for c in mod.CLIPS:
            if c != 'look_at_cursor':
                n = len(O.recs(mod, c))
                with O.gate(quiet=True):
                    rows.append((c, [moment(sp, wd, c, round(k), ('neck0', 'face0', 'head0'), 40) for k in np.linspace(0, n - 1, 4)]))
    for i in range(0, len(rows), 24):                                          # two columns
        pages = [W.worn_sheet(rows[j:j + 12], f'{out}-{i // 24 + 1}{q}.png', 1050) for j, q in ((i, 'a'), (i + 12, 'b')) if rows[j:j + 12]]
        print(pages, flush=True)


if __name__ == '__main__':
    dict(turn=turn, worn=worn, every=every)[sys.argv[1]](*sys.argv[2:])
