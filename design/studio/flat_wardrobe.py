"""Clothes that keep today's own drawing (docs/movement-in-game-plan.md, section 4, the first two kinds, and the glasses): round hats, clips worn at one
spot, and lenses, for every critter.

    python design/studio/flat_wardrobe.py [species ...]      godot/art/wear/<item>/<species>.svg -> out/flat/<species>.npz   (needs PyMuPDF; run once)

A wardrobe takes them in one line, and hangs them by the same FIT as everything else (ottsq_wardrobe.py):

    items.update(flat_wardrobe.items('otter', FIT['otter']))         # and the Wardrobe must be a flat_wardrobe.Flat, or answer place() and view() as it does

A drawing stays flat to you; what moves is the spot on the skull it is fixed to. A round hat is the same from every side. A clip grows narrower as its spot
turns away, and is behind the head when that is. Each half of a pair of glasses hangs on its own eye, which the record has, and is as wide as the eyes are
apart, so the halves always meet. Where this is made, a species' drawings must be in out/flat: copy that file to the host with the scripts.
"""
import math
import os
import re
import sys

import numpy as np
from PIL import Image

import kit as K
from kit import rot, unit, v3
from kit_wear import STEP, Wardrobe, seen

ROUND = ('party_hat', 'strawberry_hat', 'wizard_hat', 'paw_beret', 'sailor_hat', 'lily_pad', 'bucket_hat', 'flower_crown', 'chef_hat', 'sweatband', 'halo', 'mushroom_hat', 'pumpkin_hat',
         'propeller_cap', 'top_hat', 'mortarboard', 'director_beret', 'bamboo_hat', 'leaf_umbrella')
SPOT = ('bow', 'rainbow_bow', 'flower_clip', 'carrot_clip', 'heart_clip', 'star_clip', 'cherry_clip', 'leaf_sprig', 'plaster', 'rose_clip', 'feather_clip', 'clover_clip', 'fish_clip')
LENSES = ('sunglasses', 'heart_glasses', 'star_glasses', 'monocle')
FINE = 4                                                                        # pixels to one of the drawing's units in out/flat
# the head each drawing was made for: design/wear/build.py SPECIES
TODAY = dict(kitten=(150, 122, 92, 74, 124, 38), rabbit=(150, 142, 78, 62, 142, 28), duckling=(150, 128, 72, 72, 132, 30), hedgehog=(150, 136, 80, 58, 140, 28), turtle=(162, 184, 52, 48, 181, 22),
             squirrel=(134, 140, 70, 60, 139, 28), otter=(124, 128, 60, 50, 124, 25), panda=(150, 130, 72, 60, 127, 29), unicorn=(150, 130, 64, 56, 132, 26), golden_kitten=(150, 122, 92, 74, 124, 38))
RAISED = {('squirrel', 'sunglasses'): 2.5,                                       # units: or the tops of its eyes show over them
          ('squirrel', 'cherry_clip'): 13.0, ('squirrel', 'flower_clip'): 6.0, ('squirrel', 'plaster'): 6.0,      # and these hung over an eye
          ('otter', 'cherry_clip'): 15.0, ('otter', 'flower_clip'): 9.0, ('otter', 'plaster'): 8.5, ('otter', 'clover_clip'): 5.0, ('otter', 'star_clip'): 4.0, ('otter', 'sunglasses'): 4.5, ('otter', 'mortarboard'): 11.0}
BIGGER = {('otter', 'plaster'): 0.80, ('otter', 'heart_glasses'): 1.22, ('squirrel', 'heart_glasses'): 1.18, ('otter', 'star_glasses'): 0.9,      # shares: lenses that cover the eyes, and not the nose
          ('squirrel', 'heart_clip'): 1.4}                                       # and a heart that was a pink speck
GONE = dict(otter=-0.42, squirrel=-0.30)                                         # how far behind the middle of the skull a clip is out of sight, in its depths
NOD = 12.0                                                                      # units: how far lenses go up or down with a nodding head, at most
LEAST = dict(otter=0.62, squirrel=0.62)                                         # shares: how narrow a clip may get at the edge of the head, before nobody can tell what it is; 0.3 for the others
INWARD = {('otter', 'plaster'): 0.17}                                           # shares of the skull: nearer the middle than it was drawn, or half of it hung over the edge of a turned head
EDGE = dict(otter=0.45)                                                         # and how deep in the skull a plaster is gone, in its depths
INSIDE = dict(otter=0.88)                                                       # shares of the skull: a plaster's middle comes no nearer its edge
_art, _base = {}, {}


def art(species, item):
    """-> the drawing's cut-out, and where its left and top are, in its own units."""
    if species not in _art:
        with np.load(os.path.join(K.HERE, 'out', 'flat', species + '.npz')) as z:       # all at once: workers would share the open file, and its place in it
            _art[species] = dict(z)
    return Image.fromarray(_art[species][item]), *_art[species][item + '.at']


def has(species, item):
    art(species, 'party_hat')
    return item in _art[species]


def items(species, fit):
    """Every one of these that the species can wear, for a Wardrobe. Glasses are in two pieces, `-l` and `-r` (`names`)."""
    out = {}
    for n in ROUND + SPOT + LENSES:
        if has(species, n):
            it = dict(kind='head', flat=n, species=species, fit=fit, tall=fit['tall'], anchor=(0, fit['crown'], 0))
            if n in LENSES:
                out.update({f'{n}-{s}': dict(it, kind='lens', side=s) for s in 'lr' if n != 'monocle' or s == _monocle(species)})
            else:
                out[n] = it
    return out


def names(species):
    """The game's name, and its pieces here: for a sheet's WEAR."""
    out = {n: [n] for n in ROUND + SPOT if has(species, n)}
    return {**out, **{n: [f'{n}-{s}' for s in 'lr' if n != 'monocle' or s == _monocle(species)] for n in LENSES if has(species, n)}}


def sided(species):
    """Those that are not the same from left and right: a clip, a hat worn at an angle, a monocle."""
    return tuple(n for n in names(species) if n in SPOT or n == 'monocle' or n in ROUND and _uneven(species, n))


def _uneven(species, n):
    """Does a mirror show? By its outline, or by what is drawn on it: a tip that bends, a tassel, stripes, a cap of many colours."""
    im, x0, _ = art(species, n)
    a, mid = np.asarray(im).astype(float), round((TODAY[species][0] - x0) * FINE)
    b = np.zeros((a.shape[0], 2 * max(mid, a.shape[1] - mid), 4))
    at = b.shape[1] // 2 - mid
    b[:, at:at + a.shape[1]] = a
    on, m = b[..., 3] > 128, b[:, ::-1]
    both = on & on[:, ::-1]
    return (on ^ on[:, ::-1]).sum() > 0.1 * on.sum() or (np.abs(b - m)[..., :3].sum(-1) > 90)[both].sum() > 0.2 * on.sum()


def _monocle(species):
    """The eye it is on: the one its rim is round."""
    im, x0, y0 = art(species, 'monocle')
    cx, _, _, _, ey, dx = TODAY[species]
    a = np.asarray(im)[:, :, 3] > 0
    near = [a[max(0, round((ey - 30 - y0) * FINE)):round((ey + 30 - y0) * FINE), max(0, round((cx + s * dx - 30 - x0) * FINE)):max(0, round((cx + s * dx + 30 - x0) * FINE))].sum() for s in (-1, 1)]
    return 'lr'[int(near[1] > near[0])]


def base(it):
    key = id(it['fit']), it['species'], it['flat']
    if key not in _base:
        _base[key] = _fixed(it)
    return _base[key]


def _fixed(it):
    """Where a drawing is fixed: (its x and y in the drawing, the place on the skull, the way it faces, or None if from every side the same)."""
    cx, cy, rx, ry, *_ = TODAY[it['species']]
    (dx, dy, dz), (a, b, c) = it['fit']['dome']
    im, x0, y0 = art(it['species'], it['flat'])
    al = np.asarray(im)[:, :, 3] / 255.0
    x = x0 + (al.sum(0) @ np.arange(al.shape[1])) / al.sum() / FINE
    u = min(0.98, max(-0.98, (x - cx) / rx))
    u -= math.copysign(INWARD.get((it['species'], it['flat']), 0.0), u)
    if it['flat'] in ROUND:
        return x, cy - ry * math.sqrt(1 - u * u), v3(dx + a * u, dy + b * math.sqrt(1 - u * u), dz), None
    y = y0 + (al.sum(1) @ np.arange(al.shape[0])) / al.sum() / FINE
    v = (cy - y) / ry
    z = math.sqrt(max(0.10, 1 - u * u - min(1, abs(v)) ** 2))
    return x, y, v3(dx + a * u, dy + b * v, dz + c * z), unit(v3(u / a, 0, z / c))


def lens(it):
    """One half of a pair of glasses, without the arm that goes to the ear: (picture, the eye's place in it)."""
    cx, _, _, _, ey, dx = TODAY[it['species']]
    im, x0, y0 = art(it['species'], it['flat'])
    s = -1 if it['side'] == 'l' else 1
    a = np.asarray(im).copy()
    if it['flat'] == 'monocle':
        return Image.fromarray(a), cx + s * dx - x0, ey - y0
    mid, eye = round((cx - x0) * FINE), round((cx + s * dx - x0) * FINE)
    tall = (a[:, :, 3] > 40).sum(0) / FINE
    x = eye
    while 0 < x < a.shape[1] - 1 and tall[x] > 13:                              # out to where the lens ends and the arm goes on
        x += s
    lo, hi = (x, mid) if s < 0 else (mid, x)
    return Image.fromarray(a[:, max(0, lo):hi]), cx + s * dx - x0 - max(0, lo) / FINE, ey - y0


def scaled(im, wide, high):
    return im.convert('RGBa').resize((max(1, round(im.width * wide)), max(1, round(im.height * high))), Image.LANCZOS).convert('RGBA')


def exact(r, on, yaw, pitch, x, y, lean):
    """Where to hang a small thing that sits `on` the skull, away from the crown it hangs by. There is a picture for every STEP degrees, but its
    place is the head's own: with that rounded too, a daisy hopped on its hat at each step."""
    head, a = seen(r, 'head'), math.radians(lean)
    dx, dy, _ = rot(0, head[5]) @ rot(head[4]) @ on - rot(0, pitch) @ rot(yaw) @ on
    return x + dx * math.cos(a) + dy * math.sin(a), y - dx * math.sin(a) + dy * math.cos(a)


class Flat(Wardrobe):
    """The kit's, with these in it."""
    def place(self, name, r):
        it = self.items[name]
        if 'flat' not in it:
            return super().place(name, r)
        if it['kind'] == 'lens':
            eyes = r.get('eyes', {})
            if it['side'] not in eyes:
                return None
            dx = TODAY[it['species']][5] * self.size(it)
            lean = seen(r, 'head')[6]
            if len(eyes) == 2:
                l, q = eyes['l'], eyes['r']
                wide = math.hypot(q[0] - l[0], q[1] - l[1]) / (2 * dx)
                lean = math.degrees(math.atan2(l[1] - q[1], q[0] - l[0]))
            else:
                wide = eyes[it['side']][3]
            x, y = eyes[it['side']][:2]
            if it['species'] in GONE:                                           # they stand off the face: as the head nods, an eye came out over them, or under
                nod = math.sin(math.radians(seen(r, 'head')[5] + 4))
                y += nod * (NOD if nod > 0 else 0.4 * NOD)
            return round(20 * min(1.25, max(0.25, wide))) * 5, 0, x, y, lean, False
        yaw, pitch, x, y, lean, _ = super().place(name, r)
        x, y = r['crown'][:2]
        spot, way = base(it)[2:]
        there = rot(0, pitch) @ rot(yaw) @ (spot - v3(it['fit']['dome'][0]))
        x, y = exact(r, spot - v3(it['anchor']), yaw, pitch, x, y, lean)
        if it['flat'] == 'plaster' and there[2] < EDGE.get(it['species'], 0) * it['fit']['dome'][1][2]:                              # it lies flat on the skull: nothing of it stands out past the edge
            return None
        if it['flat'] == 'plaster' and it['species'] in INSIDE:                 # nor half of it, at the edge of a turned head
            q, a = v3(there[0], there[1] + RAISED.get((it['species'], 'plaster'), 0), 0), math.radians(lean)
            far = math.hypot(q[0] / it['fit']['dome'][1][0], q[1] / it['fit']['dome'][1][1])
            q = q * min(0, INSIDE[it['species']] / max(far, 1e-6) - 1)
            x, y = x + q[0] * math.cos(a) + q[1] * math.sin(a), y - q[0] * math.sin(a) + q[1] * math.cos(a)
        behind, deep = way is not None, there[2] / it['fit']['dome'][1][2]
        if it['species'] in GONE:                                               # whole, and then not at all: cut by the outline, a stem was left with no cherries
            self.hid = behind and deep < GONE[it['species']]
            return None if self.hid and it['flat'] != 'feather_clip' else (yaw, pitch, x, y, lean, False)
        return yaw, pitch, x, y, lean, behind and deep < -0.2                   # behind the head: its outline is cut out

    def size(self, it):
        """The drawing's units in the skull's."""
        return it['fit']['dome'][1][0] / TODAY[it['species']][2]

    def view(self, name, yaw, pitch, zoom):
        it = self.items[name]
        if 'flat' not in it:
            return super().view(name, yaw, pitch, zoom)
        if (name, yaw, pitch, zoom) not in self.views:
            k = self.size(it)
            k *= BIGGER.get((it['species'], it['flat']), 1.0)
            px = k * K.PX * zoom / FINE
            if it['kind'] == 'lens':
                im, x, y = lens(it)
                w = yaw / 100.0
                got = scaled(im, px * w, px), -x * k * w, y * k + RAISED.get((it['species'], it['flat']), 0.0)
            else:
                im, x0, y0 = art(it['species'], it['flat'])
                x, y, at, way = base(it)
                M, w = rot(0, pitch) @ rot(yaw), 1.0
                if way is not None:
                    w = min(1.0, max(LEAST.get(it['species'], 0.3), abs((M @ way)[2]) / max(0.35, way[2])))
                off = M @ (at - v3(it['anchor']))
                got = scaled(im, px * w, px), off[0] - (x - x0) * k * w, off[1] + (y - y0) * k + RAISED.get((it['species'], it['flat']), 0.0)
            self.views[name, yaw, pitch, zoom] = got
        return self.views[name, yaw, pitch, zoom]


def make(species):
    import fitz
    out, folder = {}, os.path.normpath(os.path.join(K.HERE, '../../godot/art/wear'))
    for n in ROUND + SPOT + LENSES:
        f = f'{folder}/{n}/{species}.svg'
        if not os.path.exists(f):
            continue
        with open(f, encoding='utf-8') as t:                                    # MuPDF leaves a polygon's last corner open: say its first two again
            art = re.sub(r'points="(\S+) (\S+) ([^"]*)"', r'points="\1 \2 \3 \1 \2"', t.read())
        page = fitz.open('svg', art.encode())[0]
        p = page.get_pixmap(matrix=fitz.Matrix(FINE, FINE), alpha=True)
        a = np.frombuffer(p.samples, 'u1').reshape(p.height, p.width, 4).astype(float)
        a[:, :, :3] = np.where(a[:, :, 3:] > 0, a[:, :, :3] * 255 / np.maximum(1, a[:, :, 3:]), 0)      # it comes with the alpha multiplied in
        ys, xs = np.nonzero(a[:, :, 3])
        t, b, l, r = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        out[n] = np.clip(a[t:b, l:r], 0, 255).astype('u1')
        out[n + '.at'] = np.array([l / FINE, t / FINE - 120])                   # every file's view box starts at 0, -120
    os.makedirs(os.path.join(K.HERE, 'out', 'flat'), exist_ok=True)
    np.savez_compressed(os.path.join(K.HERE, 'out', 'flat', species + '.npz'), **out)
    print(species, len(out) // 2)


if __name__ == '__main__':
    for sp in sys.argv[1:] or TODAY:
        make(sp)
