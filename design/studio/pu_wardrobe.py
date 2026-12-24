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
import math
import sys

import numpy as np

import kit as K
import kit_out as O
import ottsq_wardrobe as W
import ottsq_wardrobe2 as W2
from kit import rot, unit, v3
from kit_wear import Wardrobe
from kitten_wear import SCARF
from ottsq_wardrobe import hat, loop, necklace, on, ring

LINE = W.LINE


def panda_head(s, R):
    s.group('head', k=11)
    s.egg('head', v3(0, 0, 0), (70.5, 58.5, 58.5), R, part='skull', rest=((0, 0, 0), (70.5, 58.5, 58.5)))
    for sd in (1, -1):
        s.group('ear%d' % sd, k=4)
        s.egg('ear%d' % sd, R @ v3(sd * 57.5, 47, -6), (17.5, 17.5, 11.5), R @ rot(sd * 14, 0, sd * 38), part='ear')


def unicorn_head(s, R):
    import unicorn_model as M
    at = lambda v: R @ v3(v)
    s.group('head', k=8)
    s.egg('head', v3(0, 0, 0), M.SKULL, R, part='skull')
    M.rope(s, 'crest', [at(M.skull(180, e, q)) for e, q in ((84, 0.99), (55, 1.03), (22, 1.05), (-12, 1.02))], [11, 16, 17, 16], 2, 7, side=R[:, 0])
    M.ears_and_horn(s, at, R, M.STAND)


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
    panda=dict(head=panda_head, dome=((0, 0, 0), (70.5, 58.5, 58.5)), side=71.0, ear=2.0, brow=30.0, perch=54.0, across=34.0, crown=58.5, neck=(45, 41, 9), chest=(42, 32, 38), tall=0.83, floor=54, hair=0.0, face=(66, 53), hood=(95, 81, 76)),
    unicorn=dict(head=unicorn_head, dome=((0, 0, 0), (56.5, 49.5, 50.5)), side=58.0, ear=-2.0, brow=27.0, perch=44.0, across=30.0, crown=49.5, neck=(21, 21, 6), chest=(20, 24, 20), tall=0.87, floor=48, hair=9.0, face=(53, 45), hood=(73, 67, 76)),
)


def about(f, y, out=0.0):
    """How wide and how deep the skull is at height y."""
    (cx, cy, cz), (a, b, c) = f['dome']
    k = math.sqrt(max(0.05, 1 - ((y - cy) / b) ** 2))
    return a * k + out, c * k + out, cz


# --- a visor: a band, and a clear peak ------------------------------------------------------------------------------------------------------
def visor(s, R, f):
    y = f['brow'] + 9
    rx, rz, z = about(f, y, 1.5 + f['hair'])
    s.group('band', k=1)
    loop(s, 'band', ring(R, rx, y, rz, z, 3), 6.0, 'band')
    s.group('peak', k=2)
    s.egg('peak', R @ v3(0, y - 2, z + rz * 0.62), (rx * 0.74, 4.5, 44), R @ rot(0, -26), part='peak', rest=((0, 0, 0), (rx * 0.74, 4.5, 44)), cut=[((0, 0, -1), -10.0)])


VISOR = K.Look('#86D9B0', {'peak': '#A9E8CB'})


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


TIARA = K.Look('#E8EEF7', {'heart': '#F590B4', 'gem': '#7FBCF5'})


# --- a bandana: a kerchief, its point in front, tied at the side ------------------------------------------------------------------------------------
def bandana(s, R, f, low=False):
    rx, rz, drop = f['neck']
    s.group('ring', k=1)
    loop(s, 'ring', ring(R, rx + 1, -drop, rz + 1, 1, 5), 8.0, 'cloth')
    wide, n = max(23.0, rx * 0.72), 13
    s.group('point', k=1)
    for x in np.linspace(-wide, wide, n):                                      # a triangle: folds from its long edge down to one tip
        q = min(0.98, abs(x) / (rx + 1))
        a, b = v3(x, -drop - 4, rz * math.sqrt(1 - q * q) + 3), v3(0.12 * x, -drop - 14 - wide, rz + 2)
        s.limb('point', R @ a, R @ b, 4.4, 3.2, part='cloth', rest=((x, 0, 0), float(np.linalg.norm(b - a))))
    s.group('ends', k=1)
    a = v3((rx + 7) * 0.86, -drop - 1, (rz + 7) * 0.5)
    for up in (9, -9):
        s.limb('ends', R @ a, R @ (a + v3(15, up, -1)), 3.5, 7, flat=0.5, near=R @ v3(0.4, 0, 1), part='cloth')


SPOT = lambda q: ((q[:, 0] % 15 - 7.5) ** 2 + (q[:, 1] % 15 - 7.5) ** 2) < 12
CLOTH = K.Look('#5B8FD6', {}, [('#FFFFFF', ('cloth',), SPOT)])


# --- a necktie on a white collar --------------------------------------------------------------------------------------------------------------------
def necktie(s, R, f):
    rx, rz, drop = f['neck']
    s.group('collar', k=1)
    loop(s, 'collar', ring(R, rx + 1, -drop, rz + 1, 0, 5), 6.5, 'collar')
    a, F = v3(0, -drop - 9, rz + 6), R @ v3(0, 0, 1)
    s.group('blade', k=1)
    s.limb('blade', R @ (a + v3(0, -6, 0)), R @ (a + v3(0, -27, -3)), 5, 10, flat=0.42, near=F, part='blade', rest=((0, 0, 0), 21))
    s.limb('blade', R @ (a + v3(0, -29, -3)), R @ (a + v3(0, -39, -5)), 10, 1.5, flat=0.42, near=F, part='blade', rest=((0, -30, 0), 11))
    s.group('knot', k=1)
    s.limb('knot', R @ (a + v3(-3.5, 0, 1)), R @ (a + v3(3.5, 0, 1)), 7, 7, flat=0.7, near=F, part='knot')


STRIPE = lambda q: ((q[:, 1] + 0.4 * q[:, 0]) % 9) < 3.4
TIE = K.Look('#5B8FD6', {'collar': '#FFFFFF', 'knot': '#4F82C8'}, [('#FFCF5C', ('blade',), STRIPE)])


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


def scarf(s, R, f):
    """Today's first scarf, as pu_wear.py has it."""
    rx, rz, drop = f['neck']
    fat = max(1.0, rx / 45)
    if rx < 30:                                                            # a thin neck under a round chin: lower, or its chin hides the lot
        rx, rz, drop = rx + 2, rz + 2, drop + 4
    s.group('scarf', k=4)
    ring = [R @ v3(rx * math.cos(a), -drop - 5 * math.sin(a), rz * math.sin(a) + 4) for a in np.linspace(0, 2 * math.pi, 17)]
    for i, (a, b) in enumerate(zip(ring, ring[1:])):
        s.limb('scarf', a, b, 5 + 7 * fat, 5 + 7 * fat, part='scarf', rest=((i * 15.0, 0, 0), 15))
    s.group('end', k=3)
    s.limb('end', R @ v3(-0.42 * rx, -drop - 7, rz + 4), R @ v3(-0.55 * rx, -drop - 7 - 30 * fat, rz), 4 + 5.5 * fat, 5 + 6.5 * fat, flat=0.55, near=R @ v3(0, 0, 1), part='end', rest=((0, 0, 0), 32))


ITEMS = dict(
    scarf=necklace(scarf, SCARF, ['scarf', 'end'], hangs=('end',)),
    visor=hat(visor, VISOR, ['band', 'peak']), headphones=hat(headphones, PHONES, ['band', 'cup1', 'cup-1'], over=True), alice_band=hat(alice, ALICE, ['band', 'bow', 'knot'], over=True),
    tiara=hat(tiara, TIARA, ['points', 'gem0', 'gem1', 'gem2']), bandana=necklace(bandana, CLOTH, ['ring', 'point', 'ends'], ('point',)),
    necktie=necklace(necktie, TIE, ['collar', 'blade', 'knot'], ('blade',)), cloud_scarf=necklace(cloud, K.Look('#FFFFFF'), ['cloud']))
W.SIDED += ('alice_band', 'bandana')                                       # the bow, the knot: on its left whichever way it faces
THEIRS = ('baseball_cap', 'disco_headphones', 'aviator_cap', 'frog_hood', 'bow_tie')
# the head at 0, to each side, walking, side on and from behind, from the clips there are
VIEWS = dict(panda=[('sit-rest', 0), ('sit_and_look', 8), ('sit_and_look', 20), ('stand-rest', 0), ('walk-threequarter', 4), ('turn', 9), ('walk-away-threequarter', 6), ('walk-away', 4)],
             unicorn=[('sit-rest', 0), ('sit_and_look', 8), ('sit_and_look', 20), ('stand-rest', 0), ('walk-threequarter', 4), ('turn', 9), ('walk-away-threequarter', 6), ('walk-away', 4)])


BACK = ('tickle-in', 'tickle', 'tickle-out')                              # the panda on its back: which of head and neck is nearer changes as it rocks


def wardrobe(sp):
    f = FIT[sp]
    c, r = f['dome']
    over = dict(f, dome=(c, (r[0] + 1.4 * f['hair'], r[1] + 1.4 * f['hair'], r[2] + 2.3 * f['hair'])))      # a cap goes on over the forelock and the crest, not under them
    if sp == 'unicorn':
        over['head'] = under_a_hat
    items = {**{n: W.ITEMS[n](over if n.endswith('cap') else f) for n in THEIRS}, **{n: it(over) for n, it in W2.ITEMS.items()}, **{n + '+': it(over) for n, it in W2.WITH.items()}, **{n: it(dict(f, head=no_crest) if n == 'visor' and sp == 'unicorn' else f) for n, it in ITEMS.items()}}
    items.update({f'{n}-{i + 1}': q for n, it in items.items() for i, q in enumerate(it.get('shapes', ()))})
    items.update({n + '-low': it['low'] for n, it in items.items() if 'low' in it})
    import pu_wear
    pu_wear.MODEL = importlib.import_module(sp + '_model')
    items.update({k + '0': it for k, it in pu_wear.ITEMS[sp].items()})                # the first three, which every clip is tried in
    w = Wardrobe(items)
    w.floor, w.tall, w.lows = f['floor'], f['tall'], {}
    return w


def seen(v):
    """A record's (x, y, z, size, yaw, pitch, tilt), with the turn split the way a worn picture needs it: seen from (yaw, pitch), then the picture
    itself turned by the tilt. The kit tilts about the head's own nose, and then it is not the picture that turns: walking away a hat leant
    the wrong way, by up to 21 degrees, and in a roll it sat beside its place."""
    *at, yaw, pitch, tilt = v
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    R = rot(yaw, pitch) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]])
    lean = -math.degrees(math.atan2(R[1, 0], R[0, 0]))                     # with this undone its ears are level
    if R[2, 2] < 0:                                                        # facing away, its left is on our left
        lean -= math.copysign(180, lean)
    c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    f = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]) @ R[:, 2]
    return [*at, math.degrees(math.atan2(f[0], f[2])), math.degrees(math.asin(max(-1, min(1, f[1])))), lean]


def moment(sp, wd, clip, k, wear, up=62):
    mod = next(m for m in (importlib.import_module(f'{sp}_{q}') for q in ('clips', 'play', 'scenes', 'dragon')) if clip in m.CLIPS)
    rs = [dict(r, head=seen(r['head']), neck=seen(r['neck'])) for r in O.recs(mod, clip)]
    if sp == 'panda' and clip in BACK:                                      # so on its back the neck thing always lies over it, and slips down clear of the mouth
        r = rs[k]
        d = 13.0 * min(1.0, max(0.0, (r['neck'][5] + 30) / 30))
        rs = [dict(r, neck=[r['neck'][0], r['neck'][1] - d, r['head'][2] + (1 if d > 6 else -1), *r['neck'][3:]]) if i == k else q for i, q in enumerate(rs)]
    if clip in ('climb', 'climb-down') and k is not None:                     # flat against the wall, an end would stick out past its paws
        wear = [n + '-low' if n + '-low' in wd.items else n for n in wear]
    return W.half(W.dressed(wd, clip, k, rs, W.BOX(O.view([rs[k]], 3), up), wear=wear, mod=mod))


def turn(sp, out, *names):
    wd = wardrobe(sp)
    with O.gate(quiet=True):
        rows = [(n.replace('_', ' '), [moment(sp, wd, c, k, (n,)) for c, k in VIEWS[sp]]) for n in names or ITEMS]
    print(W.worn_sheet(rows, out))


def worn(sp, out, *asked):
    wd, rows = wardrobe(sp), []
    for a in asked:
        clip, wear, every = (a.split(':') + ['1'])[:3]
        mod = next(m for m in (importlib.import_module(f'{sp}_{q}') for q in ('clips', 'play', 'scenes', 'dragon')) if clip in m.CLIPS)
        with O.gate(quiet=True):
            rows.append((f'{clip}   {wear}', [moment(sp, wd, clip, k, wear.split(',')) for k in range(0, len(O.recs(mod, clip)), int(every))]))
    print(W.worn_sheet(rows, out, 2000), len(wd.views), 'views')


def every(sp, out):
    """Every clip in the first hat, glasses and scarf, four pictures of each: OUT-1.png, OUT-2.png ..."""
    wd, rows = wardrobe(sp), []
    for m in ('clips', 'play', 'scenes', 'dragon'):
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
