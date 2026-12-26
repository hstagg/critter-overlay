"""Everything the kitten and the golden kittens can wear: the other chats' things, made to this head's measurements (ottsq_wardrobe.py says what
each number of a FIT is), and the two that are cats' own, the lion's mane and the fish bow tie.

    python design/studio/kitten_wardrobe.py turned OUT.png item ...              each item at eight turns of the head
    python design/studio/kitten_wardrobe.py worn OUT.png clip:item,item:every ...  a clip in these, every so many pictures
"""
import importlib
import math
import os
import sys
import types

import numpy as np
from PIL import Image

import flat_wardrobe as F
import kit as K
import kit_export as E
import kit_out as O
import kitten_swordworn
import kitten_wear
import ottsq_wardrobe as W
import ottsq_wardrobe2 as W2
import pu_wardrobe as P
from kit import rot, v3
from kit_wear import seen
from kitten_model import SKULL

SP, BIG = 'kitten', 1.28                                                  # its head is this much bigger than the panda's, in the kit's units


def plain_head(s, R):
    """The skull and ears, only to be in the way. As the skull is from the front: `longer` draws it out as it turns, with the hat."""
    s.group('head', k=12 / BIG)
    s.egg('head', v3(0, 0, 0), SKULL / BIG, R, part='skull')
    for sd in (1, -1):
        s.group('ear%d' % sd, k=5 / BIG)
        E, a = R @ rot(0, 0, sd * 15) @ rot(sd * 16, 0), R @ v3(sd * 52, 41, -6) / BIG
        s.limb('ear%d' % sd, a, a + E @ v3(0, 25, 0) / BIG, 28.5 / BIG, 19.5 / BIG, flat=0.55, near=E[:, 2], part='ear')
        s.limb('ear%d' % sd, a + E @ v3(0, 25, 0) / BIG, a + E @ v3(sd * -1, 45.5, 0) / BIG, 19.5 / BIG, 8.8 / BIG, flat=0.55, near=E[:, 2], part='ear')


# Things are made for a head the panda's size and then made bigger whole, or a bow, a bell or a hem of a fixed size would be a small one on it.
FIT = dict(head=plain_head, dome=((0, 0, 0), tuple(SKULL / BIG)), side=70.5, ear=-3.0, brow=28.0, perch=51.5, across=31.5, crown=72 / BIG, neck=(30, 28, 8.5), chest=(28, 24, 26),
           trunk=[((0, -26, 3), (28, 24, 26)), ((0, -14, -22), (35, 30, 29))], tall=0.80, face=(66, 52), hood=(94, 77, 75), lie=(8, 10), hump=8)
FLOOR = 50                                                               # a neck lower than this is too near the floor for a long end


def mane(s, R, f):
    """A lion's: sixteen locks round the face, and behind it a full head of hair. The ears come out through it."""
    (cx, cy, cz), (a, b, c) = f['dome']
    s.group('mane', k=5)
    s.egg('mane', R @ v3(cx, cy, cz - 14), (a + 9, b + 10, c + 2), R, part='back', cut=[((0, 0, 1), 8.0, 3.0)])
    for i in range(16):
        t = 2 * math.pi * (i + 0.5) / 16
        out = v3(math.cos(t), math.sin(t), 0)
        L = R @ np.stack([v3(out[1], -out[0], 0), out, v3(0, 0, 1)], 1)       # its own up is outward
        s.egg('mane', R @ v3(cx + out[0] * (a + 4), cy + out[1] * (b + 5), cz - 6), (15, 17, 15), L, part='lock')


def hairs(q):
    return (np.abs(q[:, 0]) < 1.3) & (q[:, 1] > 1) & (q[:, 1] < 12) & (q[:, 2] > -9)


def combed(q):
    t = np.degrees(np.arctan2(q[:, 1], q[:, 0])) % 45
    r = np.hypot(q[:, 0], q[:, 1])
    return (np.abs(t - 22.5) * r < 75) & (r > 26) & (r < 50)


MANE = K.Look('#E8A04F', {}, [('#C47A2E', ('lock',), hairs), ('#C47A2E', ('back',), combed)])


def fishes(s, R, f):
    """The fish bow tie: two of them, nose to nose at the knot."""
    rx, rz, drop = f['neck']
    at = v3(0, -drop - 5, rz + 5)
    for sd in (1, -1):
        g, L = 'fish%d' % sd, R @ rot(sd * 14)
        s.group(g, k=1.5)
        s.egg(g, R @ (at + v3(sd * 18, 0, -1)), (14, 9.5, 5.5), L, part='fish')
        n = R @ (at + v3(sd * 29, 0, -4))
        for up in (1, -1):
            s.limb(g, n, n + L @ v3(sd * 9, up * 7.5, 0), 2.5, 3.2, flat=0.7, near=L[:, 2], part='fin')
    s.group('eyes', k=0.5, ink=False)
    for sd in (1, -1):
        s.egg('eyes', R @ (at + v3(sd * 10.5, 2.2, 3.6)), (1.9, 2.1, 1.6), R, part='eye')
    s.group('knot', k=1)
    s.egg('knot', R @ (at + v3(0, 0, 3)), (5.5, 6, 5), R, part='knot')


FISH = K.Look('#7FBCF5', {'knot': '#F590B4', 'eye': W.LINE}, [('#4F8FD0', ('fish',), lambda q: (np.abs(np.abs(q[:, 0]) - 1.5 - 0.03 * q[:, 1] ** 2) < 0.9) & (np.abs(q[:, 1]) < 5.5))])


def real(f):
    """The same measurements in the kitten's own units."""
    size = lambda v: v * BIG if isinstance(v, (int, float)) else tuple(size(q) for q in v)
    return {k: v if k in ('head', 'tall') else [tuple(size(q) for q in v)] if k == 'trunk' else size(v) for k, v in f.items()}


def bigger(it):
    """It, BIG times the size: every form and place, but not the pen."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        for g in s.groups.values():
            g.k *= BIG
            for f in [f for f in g.forms + g.bites if not hasattr(f, 'big')]:      # one bite may be out of several groups
                f.big, f.c = True, f.c * BIG
                if f.kind == 'egg':
                    f.r, f.cut = f.r * BIG, [(n, d * BIG, b * BIG) for n, d, b in f.cut]
                else:
                    f.L, f.ra, f.rb = f.L * BIG, f.ra * BIG, f.rb * BIG
        return s, keep
    more = {k: [bigger(q) for q in it[k]] for k in ('shapes', 'ends', 'down') if k in it}
    return dict(it, scene=scene, anchor=tuple(BIG * v for v in it['anchor']), **more, **({'low': bigger(it['low'])} if 'low' in it else {}))


def wardrobe():
    f = FIT
    items = {n: it(f) for n, it in W.ITEMS.items() if n not in ('shell_clip', 'kelp_scarf', 'acorn_cap', 'acorn_pendant')}
    items.update({n: it(f) for n, it in W2.ITEMS.items() if n != 'toy_sword'})
    items.update(W.borrowed(f))
    items['lion_mane'] = W.hat(mane, MANE, ['mane'])(f)
    items['fish_bowtie'] = W.necklace(fishes, FISH, ['fish1', 'fish-1', 'eyes', 'knot'])(f)
    items['cowboy_hat'] = P.brim(items['cowboy_hat'], f)
    items['astronaut_helmet'] = P.ITEMS['astronaut_helmet'](f)                  # its ring nearer the neck, as on the panda
    items = {n: bigger(it) for n, it in items.items()}
    items = {n: W.longer(it, SKULL, 0.5) if it['kind'] == 'head' and n not in W.ROUNDED else it for n, it in items.items()}      # a hat goes back with the skull as it turns side on
    items.update({n + '+': it(real(f)) for n, it in W2.WITH.items()})
    items.update({**kitten_wear.ITEMS, **F.items(SP, real(f))})
    items['beanie'] = items.pop('hat')
    import kitten_sword                                                    # noqa: F401  how big the sword is for it
    items['toy_sword'] = kitten_swordworn.item(SP, FIT['tall'])
    items.update({f'{n}-{i + 1}': q for n, it in items.items() for i, q in enumerate(it.get('shapes', ()))})
    items.update({f'{n}-e{i + 1}': q for n, it in items.items() for i, q in enumerate(it.get('ends', ()))})
    items.update({f'{n}-{i + 1}n': q for n, it in items.items() for i, q in enumerate(it.get('down', ()))})
    items.update({n + '-low': it['low'] for n, it in items.items() if 'low' in it})
    w = W.Own(items)
    w.floor, w.lows, w.middles = FLOOR, {}, {}
    return w


MODS = ('kitten_clips', 'kitten_scenes', 'kitten_dragon', 'kitten_sword')
SIDED = tuple(sorted({*W.SIDED, *P.W.SIDED, *F.sided(SP), 'flower_crown'} - {'shell_clip', 'kelp_scarf', 'toy_sword'}))      # drawn as they really hang whichever way it faces, not mirrored with it
CRUMBS = ('heart_clip', 'star_clip', 'cherry_clip', 'fish_clip', 'rose_clip', 'clover_clip')
FLAT = (None, 'stand', 'back', 'walk', 'loaf', 'nap', 'air', 'flying', 'wall', 'stare-a', 'groom-a')      # its back is level in these poses: a cape lies along it


def hung(wd, n, mod, clip, k, rs, left=False, zoom=1):
    """How n hangs on picture k of a clip, for kit_export.py. What hangs from the neck is cut level with the floor while a foot is on it, so its end lies there."""
    r, c = rs[k], mod.CLIPS[clip]
    if n == kitten_swordworn.ITEM:
        return (*kitten_swordworn.hung(mod, clip, k, rs), None)
    lies = lambda pose: 'sit' if clip == 'look_at_cursor' else 'nap' if pose in ('nap', 'loaf') else 'stand' if pose in FLAT else 'sit'      # awake and lying down as asleep, or its collar went as it dropped off
    c = types.SimpleNamespace(a=lies(c.a), b=lies(c.b), loop=c.loop)
    mod = types.SimpleNamespace(CLIPS={clip: c}, SPECIES=mod.SPECIES)
    if n in CRUMBS and abs(seen(r, 'head')[4]) > 125:                     # from behind only a crumb of it showed over the ear
        return None
    low = -5 if any(f[3] for f in r['feet'].values()) else None
    if wd.items[n]['kind'] != 'neck':
        return (*W.hung(wd, n, mod, clip, k, rs, left, zoom), None, low if n.startswith(('astronaut', 'monocle')) else None)
    return (*W.hung(wd, n, mod, clip, k, rs, left, zoom), None, low)


VIEWS = [('sit-rest', 0), ('sit_and_look', 12), ('sit_and_look', 26), ('stand-rest', 0), ('walk-threequarter', 4), ('turn', 9), ('walk-away-threequarter', 6), ('walk-away', 4)]


def moment(wd, clip, k, wear, up=40, zoom=3):
    """Picture k of a clip with these on, by the rules the game has."""
    mod = next(m for m in map(importlib.import_module, MODS) if clip in m.CLIPS)
    rs = O.recs(mod, clip)
    r, box = rs[k], W.BOX(O.view([rs[k]], zoom), up)
    K.size(r['px'] / 0.75)
    s = K.PX * zoom
    sh = Image.new('RGBA', (int((box[2] - box[0]) * s), int((box[3] - box[1]) * s)))
    O.paste(sh, O.frame_png(mod, clip, k, 'common', zoom), r, box, zoom)
    for n in wear:
        for q in W.names(wd, SP)[n]:
            got = hung(wd, q, mod, clip, k, rs)
            if got is None:
                continue
            on = Image.new('RGBA', sh.size)
            wd.lay(got[0], on, got[1], box, zoom)
            if got[3] is not None:
                on.paste((0, 0, 0, 0), (0, max(0, round((box[3] - got[3]) * s)), *on.size))
            sh = Image.alpha_composite(on, sh) if got[2] == E.UNDER else Image.alpha_composite(sh, on)
    over = O.out_dir(mod, 'frames', 'common', clip, f'x{zoom}') + f'/{k:03d}-over.png'
    if os.path.exists(over):
        O.paste(sh, Image.open(over).convert('RGBA'), r, box, zoom)
    return W.half(sh)


def main():
    what, out, *asked = sys.argv[1:]
    wd, rows = wardrobe(), []
    if what == 'turned':
        for n in asked or W.names(wd, SP):
            rows.append((n.replace('_', ' '), [moment(wd, c, k, (n,)) for c, k in VIEWS]))
    else:
        for a in asked:
            clip, wear, every = (a.split(':') + ['4'])[:3]
            n = len(O.recs(next(m for m in map(importlib.import_module, MODS) if clip in m.CLIPS), clip))
            rows.append((f'{clip}   {wear}', [moment(wd, clip, k, wear.split(',')) for k in range(0, n, int(every))]))
    print(W.worn_sheet(rows, out, 0 if what == 'turned' else 2000), len(wd.views), 'views')


if __name__ == '__main__':
    with O.gate(quiet=True):
        main()
