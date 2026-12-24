"""Clips to the game: what kit_out.py has drawn, packed the way godot/critters/drawn.gd reads it.

    python design/studio/kit_export.py kitten_clips kitten_scenes --looks common,calico,calico-other,snow --wear kitten_wear:beanie=hat,scarf=scarf
        --clips walk,hunt   only these (the others stay as they were exported)
    -> godot/art/drawn/<species>/clips.json        what every size shares: times, poses, the way along, where the head and eyes are
       godot/art/drawn/<species>/x<size>/index.json     where each picture is
       godot/art/drawn/<species>/x<size>/<clip>.bin     its colours, then its pictures
       godot/art/drawn/<species>/x<size>/wear-<item>.bin    a thing worn, from every side it is seen from

The frames must be drawn in every look at zoom 3 first (kit_out.py ... --looks <the same> --zoom 3 --draw). Nothing is measured
here but one thing: how far each picture of a rest is from its first, so that the game knows when it may leave it.

A PICTURE IS NUMBERS, one byte a pixel, 0 for nothing. What colour each number is stands in a table, a row a look, so one picture
serves every look that has the same shape. The numbers are chosen for all the looks at once: two pixels share one only if they are
alike in every look.

STRIPS. Pictures are packed four side by side, each strip by itself (zlib), so the game unpacks one just before it needs it.
Four together pack as well as a whole sheet; one alone takes a third more. The same picture twice is kept once.

<clip>.bin: looks x 256 x RGBA, then the strips. index.json, for a clip: "strips" [from, bytes, width, height, ...],
"at" [strip, x, width, height, left, top, ...] a picture (left and top in its own pixels from the critter's origin, y down),
"over" the same for what goes over a thing worn (kit_out.py's -over.png), width 0 where there is none.
"""
import importlib
import json
import os
import re
import sys
import zlib

import numpy as np
from PIL import Image

import kit as K
import kit_out as O
from kit import v3

SIZES = {'1.5': Image.BOX, '2': Image.LANCZOS}                          # times real size, and how to get there from zoom 3
GAME = os.path.normpath(os.path.join(K.HERE, '../../godot/art/drawn'))
FOUR = 4
NEAR = 2.2                                                              # units: a rest may be left where it is no further than this from its first picture


def numbers(a):
    return [round(float(v), 1) for v in a]


# --- pictures --------------------------------------------------------------------------------------------------------
def load(path, size):
    """A zoom 3 picture at this size, its colours multiplied by how solid they are: (height, width, 4), 0 to 255."""
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im).astype(np.float32)
    a[..., :3] *= a[..., 3:] / 255
    k = float(size) / 3
    a = np.pad(a, ((0, -a.shape[0] % 6), (0, -a.shape[1] % 6), (0, 0)))
    w, h = round(a.shape[1] * k), round(a.shape[0] * k)
    return np.clip(np.stack([np.asarray(Image.fromarray(a[..., c]).resize((w, h), SIZES[size])) for c in range(4)], -1), 0, 255)


def table(px, k=255, rounds=12):
    """The 255 colours that serve these pixels best, (n, looks x 4): (colours, number of each pixel from 1)."""
    cell = np.round(px / 5).astype(np.int64)
    _, first, inv, many = np.unique(cell @ np.random.default_rng(3).integers(1, 1 << 40, px.shape[1]), return_index=True, return_inverse=True, return_counts=True)
    inv = inv.reshape(-1)
    V = np.stack([np.bincount(inv, px[:, d], len(first)) / many for d in range(px.shape[1])], 1).astype(np.float32)
    if len(V) <= k:
        return V, inv + 1
    w = np.sqrt(many).astype(np.float32)
    C = V[np.random.default_rng(1).choice(len(V), k, replace=False, p=w / w.sum())]

    def nearest():
        out, m = np.empty(len(V), np.int64), (C ** 2).sum(1)
        for i in range(0, len(V), 20000):
            out[i:i + 20000] = np.argmin(m - 2 * V[i:i + 20000] @ C.T, 1)
        return out
    for _ in range(rounds):
        own = nearest()
        t = np.bincount(own, w, k)
        for d in range(V.shape[1]):
            C[:, d] = np.where(t > 0, np.bincount(own, V[:, d] * w, k) / np.maximum(t, 1e-6), C[:, d])
    return C, nearest()[inv] + 1


def pack(pics):
    """pics: [(looks, h, w, 4) or None]. -> (bytes, strips, [strip, x, width, height] a picture, how far its colours are out: typical, worst hundredth)."""
    looks = next(p for p in pics if p is not None).shape[0]
    on = [None if p is None else p[0, ..., 3] > 3 for p in pics]
    flat = [np.moveaxis(p, 0, 2).reshape(*p.shape[1:3], looks * 4)[o] for p, o in zip(pics, on) if p is not None]
    px = np.concatenate(flat)
    C, num = table(px)
    err = np.abs(C[num - 1] - px).max(1)
    pal = np.zeros((looks, 256, 4), np.uint8)
    for i in range(looks):                                              # the shader multiplies by how solid it is, so here it is divided out
        q = C[:, i * 4:i * 4 + 4]
        pal[i, 1:len(C) + 1, 3] = np.round(q[:, 3])
        pal[i, 1:len(C) + 1, :3] = np.round(np.clip(q[:, :3] * 255 / np.maximum(q[:, 3:], 1), 0, 255))
    out, strips, at, i, seen, todo = pal.tobytes(), [], [], 0, {}, []

    def close():
        nonlocal out
        h, w = max(q.shape[0] for q in todo), sum(q.shape[1] for q in todo)
        sh, x = np.zeros((h, w), np.uint8), 0
        for q in todo:
            sh[:q.shape[0], x:x + q.shape[1]] = q
            x += q.shape[1]
        z = zlib.compress(sh.tobytes(), 9)
        strips.extend([len(out), len(z), w, h])
        out += z
        todo.clear()
    for p, o in zip(pics, on):
        if p is None:
            at.append([0, 0, 0, 0])
            continue
        n = int(o.sum())
        im = np.zeros(o.shape, np.uint8)
        im[o] = num[i:i + n]
        i += n
        key = im.shape, im.tobytes()
        if key not in seen:
            seen[key] = [len(strips) // 4, sum(q.shape[1] for q in todo), im.shape[1], im.shape[0]]
            todo.append(im)
            if len(todo) == FOUR:
                close()
        at.append(seen[key])
    if todo:
        close()
    return out, strips, at, (float(np.sqrt((err ** 2).mean())), float(np.percentile(err, 99)))


def trimmed(p):
    """The picture without its empty edges, but for one pixel all round to fade out over: (picture, left, top), or None if it is empty."""
    ys, xs = (np.nonzero((p[..., 3] > 3).any((0, a)))[0] for a in (2, 1))
    if not len(ys):
        return None, 0, 0
    p = np.pad(p, ((0, 0), (1, 1), (1, 1), (0, 0)))
    return p[:, ys[0]:ys[-1] + 3, xs[0]:xs[-1] + 3], int(xs[0]) - 1, int(ys[0]) - 1


def pictures(job):
    """One clip at one size."""
    modname, clip, looks, size, folder = job
    mod = importlib.import_module(modname)
    rs, pics, at = O.recs(mod, clip), [], []
    k = K.PX * float(size)
    for end in ('.png', '-over.png'):
        for i, r in enumerate(rs):
            fs = [O.out_dir(mod, 'frames', lk, clip, 'x3') + f'/{i:03d}{end}' for lk in looks]
            if not os.path.exists(fs[0]):
                pics.append(None)
                at.append((0, 0))
                continue
            p, x, y = trimmed(np.stack([load(f, size) for f in fs]))
            pics.append(p)
            at.append((x + round(r['box'][0] * k), y - round(r['box'][3] * k)))
    data, strips, where, err = pack(pics)
    open(f'{folder}/{clip}.bin', 'wb').write(data)
    rows, n = [w + list(a) for w, a in zip(where, at)], len(rs)
    d = dict(strips=strips, at=sum(rows[:n], []))
    if any(w[2] for w in where[n:]):
        d['over'] = sum(rows[n:], [])
    return clip, size, d, len(data), err


# --- what every size shares ------------------------------------------------------------------------------------------
def shared(mod, clip):
    c, rs = mod.CLIPS[clip], O.recs(mod, clip)
    d = dict(ticks=c.ticks, loop=c.loop, start=c.a, end=c.b, box=numbers([f([r['box'][i] for r in rs]) for i, f in enumerate((min, min, max, max))]),
             head=sum((numbers(r['head']) for r in rs), []), crown=sum((numbers(r['crown'][:2]) for r in rs), []),
             neck=sum((numbers(r['neck']) for r in rs), []), scruff=sum((numbers(r['anchors']['scruff'][:2]) for r in rs), []),
             eyes=sum((sum(([round(v, 2) for v in (*e[:2], e[3])] for e in (r['eyes'].get(q, (0, 0, 0, 0)) for q in 'lr')), []) for r in rs), []))
    if c.path:
        d.update(path=sum((r['path'] for r in rs), []), way=numbers(c.path(c.T)))
    if clip in (reach if isinstance(reach := getattr(mod, 'REACH', 0), dict) else ()):
        d['reach'] = reach[clip]
    if c.loop:
        at = lambda r: np.array([r['head'][:2], r['crown'][:2], r['body'][:2], *(p[:2] for b in r['bones'].values() for p in b), *(f[:2] for f in r['feet'].values())])
        d['near'] = [i for i, r in enumerate(rs) if np.linalg.norm(at(r) - at(rs[0]), axis=1).max() <= NEAR]
    return d


# --- things worn ------------------------------------------------------------------------------------------------------
def view(job):
    """One thing worn, from one side, at zoom 3 (kit_wear.py): (file, left and top in units from where it hangs)."""
    modname, key, yaw, pitch, folder = job
    from kit_wear import Wardrobe
    f = f'{folder}/{key}-{yaw}-{pitch}'
    if not os.path.exists(f + '.json') or os.path.getmtime(f + '.json') < os.path.getmtime(os.path.join(K.HERE, modname + '.py')):
        with O.gate(quiet=True):
            im, x, y = Wardrobe(importlib.import_module(modname).ITEMS).view(key, yaw, pitch, 3)
        im.save(f + '.png')
        json.dump([float(x), float(y)], open(f + '.json', 'w'))
    return yaw, pitch, f + '.png', *json.load(open(f + '.json'))


def worn(ex, mod, spec, clips, folder):
    """spec: module:game's name=its name there,... -> {name: how it hangs}, and each one's pictures at every size."""
    modname, names = spec.split(':')
    items, out = importlib.import_module(modname).ITEMS, {}
    from kit_wear import STEP
    for pair in names.split(','):
        name, key = pair.split('=')
        it = items[key]
        out[name] = dict(kind=it['kind'], step=STEP, tall=it.get('tall', 0))
        if it['kind'] == 'face':
            continue
        turns = [clips[c][it['kind']][i + 4:i + 6] for c in clips for i in range(0, len(clips[c][it['kind']]), 7)]
        near = lambda v: int(abs(v) / STEP + 0.5) * STEP * (1 if v > 0 else -1)          # a half goes outward, as in the game
        sides = sorted({(near(y), near(p)) for y, p in turns})
        os.makedirs(tmp := O.out_dir(mod, 'wear'), exist_ok=True)
        got = list(ex.map(view, [(modname, key, *s, tmp) for s in sides]))
        print(f'{name}: {len(sides)} sides', flush=True)
        for size in SIZES:
            k, pics, at = K.PX * float(size), [], []
            for yaw, pitch, f, x, y in got:
                p, l, t = trimmed(load(f, size)[None])
                pics.append(p)
                at.append([round(x * k + l, 2), round(-y * k + t, 2)])
            data, strips, where, err = pack(pics)
            open(f'{folder}/x{size}/wear-{name}.bin', 'wb').write(data)
            out[name][size] = dict(strips=strips, at={f'{g[0]},{g[1]}': w + a for g, w, a in zip(got, where, at)})
    return out


def main():
    from concurrent.futures import ProcessPoolExecutor
    a = sys.argv[1:]
    opt = lambda n, d: a[a.index(n) + 1] if n in a else d
    mods = [importlib.import_module(m) for m in a[:next((i for i, v in enumerate(a) if v.startswith('--')), len(a))]]
    looks, only = opt('--looks', 'common').split(','), opt('--clips', '')
    folder = f'{GAME}/{O.species_of(mods[0])}'
    for size in SIZES:
        os.makedirs(f'{folder}/x{size}', exist_ok=True)

    def old(f):
        return json.load(open(f)) if only and os.path.exists(f) else {}
    clips = old(f'{folder}/clips.json').get('clips', {})
    index = {s: old(f'{folder}/x{s}/index.json').get('clips', {}) for s in SIZES}
    todo = [(m, c) for m in mods for c in m.CLIPS if not only or c in only.split(',')]
    for m, c in todo:
        clips[c] = shared(m, c)
    total, bad = dict.fromkeys(SIZES, 0), []
    with ProcessPoolExecutor(2) as ex:
        for clip, size, d, n, err in ex.map(pictures, [(m.__name__, c, looks, s, f'{folder}/x{s}') for m, c in todo for s in SIZES]):
            index[size][clip] = d
            total[size] += n
            bad.append((round(err[1], 1), round(err[0], 1), clip, size))
        wear = worn(ex, mods[0], opt('--wear', ''), clips, folder) if '--wear' in a else old(f'{folder}/clips.json').get('wear', {})
    paws = max(f[0] for f in O.recs(next(m for m, c in todo if c == 'climb'), 'climb')[0]['feet'].values()) if any(c == 'climb' for _, c in todo) else old(f'{folder}/clips.json').get('paws', 0)
    head = dict(px=round(K.PX, 5), looks=looks, paws=paws, clips=clips, wear={n: {q: v for q, v in w.items() if q not in SIZES} for n, w in wear.items()})
    text = lambda d: re.sub(r'(\d)\.0(?=[,\]])', r'\1', json.dumps(d, separators=(',', ':')))
    if '--wear' not in a and only:
        for s in SIZES:
            index[s] = dict(clips=index[s], wear=old(f'{folder}/x{s}/index.json').get('wear', {}))
    else:
        for s in SIZES:
            index[s] = dict(clips=index[s], wear={n: w[s] for n, w in wear.items() if s in w})
    open(f'{folder}/clips.json', 'w', newline='\n').write(text(head))
    for s in SIZES:
        open(f'{folder}/x{s}/index.json', 'w', newline='\n').write(text(index[s]))
        print(f'x{s}: {total[s] / 1e6:.2f} MB in {len(todo)} clips')
    print('colours furthest out (worst hundredth, typical, of 255):', sorted(bad, reverse=True)[:5])


if __name__ == '__main__':
    main()
