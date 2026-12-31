"""Clips to the game: what kit_out.py has drawn, packed the way godot/critters/drawn.gd reads it. FORMAT 1 (kit.md, "Into the game").

    python design/studio/kit_export.py kitten_game           everything its game sheet names (kitten_game.py is the example)
        --clips walk,hunt   only these, by the game's names (the others stay as they were exported), and what is worn
        --wear              only the things worn
    -> godot/art/drawn/<shape>/clips.json        what every size shares: times, poses, the way along, where the head and eyes are
       godot/art/drawn/<shape>/x<size>/index.json     where each picture is
       godot/art/drawn/<shape>/x<size>/<clip>.bin     its colours, then its pictures
       godot/art/drawn/<shape>/x<size>/wear-<item>.bin    a thing worn, from every side it is seen from
       godot/art/drawn/<shape>/hang-<item>.bin        and where it hangs in every picture of every clip

THE GAME SHEET, a module <shape>_game.py. Nothing that is drawn depends on it, so changing it redraws nothing.
    SPECIES  'kitten'                       the game's name for it (species.gd)
    SHAPE    'kitten'                       its folder. A version with a shape of its own has a sheet and a folder of its own
    CLIPS    ['kitten_clips', ...]          the modules its clips are in
    LOOKS    ['common', 'calico', ...]      the versions that are colourings of this shape, by the game's names; 'x-other' after a look with a patch on one side
  and only if it needs them:
    SKIP     ['walk-towards', ...]          clips the game has no use for
    NAMES    {'tucked': 'head_tuck', ...}   the drawn clip's name: what the game calls it
    ENDS     {'dance': ('dancing', 'dancing')}   the poses a clip starts and ends on, by the game's names, where the Clip does not say or says otherwise.
                                            'back' is standing, facing the other way; 'back:bound' is bounding, the other way
    RESTS    {'ball': 'ball-rest'}          the clip for staying in a pose of its own
    JOINS    ['ball-in', 'trot-start']      its own ways from one pose to another
    REACH    {'sniff-a': 105, ...}          how far each stands from the middle in a scene, where the modules' REACH does not say
    WALL     84                             from its middle to the wall it climbs (else the outside of its climb's box)
    WEAR     {'beanie': ['hat'], ...}       the game's name of a thing worn: its names in the wardrobe, one or more, the one behind first
    WEAR_USES ['kitten_wear']                the modules those things are modelled in: when one changes, their pictures are made again
    WEAR_FROM 'kitten'                      the folder in out/ to share pictures of things worn with, for a shape that wears the very same ones
    LENS     (25 / 90, 0.0)                 glasses: how big a lens is, of the head's size; how open an eye must be to be given one
    wardrobe()                              -> its kit_wear.Wardrobe, or one of its own that keeps `view` and `place`
    hung(wd, name, mod, clip, k, rs, left)  -> how a thing hangs on picture k of a clip: (name to draw, record to hang it by, layer, floor), or None where it is
                                            not shown. The last two may be left out: floor is the height, in units, below which it is cut off, so that an end lies on the floor. The drawn clip's name. left: the picture is mirrored, facing left: only asked for a thing in SIDED,
                                            and the record is then the mirrored one. Layers: UNDER the critter, ON it, HAT, TOP of everything. Without this
                                            function a thing hangs by its record.
    SIDED    ['feather', ...]               things that are not the same left and right: they are not mirrored with the critter

The frames must be drawn in every look at zoom 3 first (kit_out.py ... --looks <the same> --zoom 3 --draw). Nothing is measured
here but one thing: how far each picture of a rest is from its first, so that the game knows when it may leave it.

A PICTURE IS NUMBERS, one byte a pixel, 0 for nothing. What colour each number is stands in a table, a row a look, so one picture
serves every look that has the same shape. The numbers are chosen for all the looks at once: two pixels share one only if they are
alike in every look.

STRIPS. Pictures are packed four side by side, each strip by itself (zlib), so the game unpacks one just before it needs it.
Four together pack as well as a whole sheet; one alone takes a third more. The same picture twice is kept once.

<clip>.bin: looks x 256 x RGBA, then the strips. index.json, for a clip: "strips" [from, bytes, width, height, ...],
"at" [strip, x, width, height, left, top, ...] a picture (left and top in its own pixels from the critter's origin, y down),
"over" the same for what goes over a thing worn (kit_out.py's -over.png), width 0 where there is none. A thing worn has one "at" for each side it is seen from.

hang-<item>.bin, zlib over little-endian floats, six a picture: [which of its "at", x, y, lean, layer x 2 + cut, floor]. x and y in units from the critter's origin, y up; lean in
degrees clockwise; -1 for "which" where it is not shown; cut 1 where the head's outline is cut out of it; nothing of it is
shown below floor (-9999: no floor). clips.json says where each clip starts: "wear": {item: {"kind", "tall",
"at": {clip: picture}, "left": {clip: picture} for one that is SIDED}}.

repack.py packs all the critters' folders smaller for the repo and the installer; the game reads both.
"""
import glob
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
from kit_wear import seen

SIZES = {'1.5': Image.BOX, '2': Image.LANCZOS}                          # times real size, and how to get there from zoom 3
GAME = os.path.normpath(os.path.join(K.HERE, '../../godot/art/drawn'))
FOUR = 4
FORMAT = 1
NONE = -9999
UNDER, ON, HAT, TOP = range(4)                                          # where a thing worn is laid (Pic in drawn.gd)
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
    modname, clip, name, looks, size, folder = job
    mod = importlib.import_module(modname)
    rs, pics, at = O.recs(mod, clip), [], []
    K.size(O.recs(importlib.import_module(modname), clip)[0]['px'] / 0.75)                     # the kit is the size of the model it loaded last, which may be somebody else's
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
    open(f'{folder}/{name}.bin', 'wb').write(data)
    rows, n = [w + list(a) for w, a in zip(where, at)], len(rs)
    d = dict(strips=strips, at=sum(rows[:n], []))
    if any(w[2] for w in where[n:]):
        d['over'] = sum(rows[n:], [])
    return name, size, d, len(data), err


# --- what every size shares ------------------------------------------------------------------------------------------
def ends(mod, clip, name, sheet):
    c = mod.CLIPS[clip]
    return getattr(sheet, 'ENDS', {}).get(name, (c.a, c.b or ('back' if name == 'turn' else None)))


def shared(mod, clip, name, sheet):
    c, rs = mod.CLIPS[clip], O.recs(mod, clip)
    a, b = ends(mod, clip, name, sheet)
    d = dict(ticks=c.ticks, loop=c.loop, start=a, end=b, box=numbers([f([r['box'][i] for r in rs]) for i, f in enumerate((min, min, max, max))]),
             head=sum((numbers(seen(r, 'head')) for r in rs), []), crown=sum((numbers(r['crown'][:2]) for r in rs), []), scruff=sum((numbers(r['anchors']['scruff'][:2]) for r in rs), []),
             eyes=sum((sum(([round(v, 2) for v in (*e[:2], e[3])] for e in (r.get('eyes', {}).get(q, (0, 0, 0, 0)) for q in 'lr')), []) for r in rs), []))
    if c.path:
        d.update(path=sum((r['path'] for r in rs), []), way=numbers(c.path(c.T)))
    near = [getattr(sheet, 'REACH', {}), getattr(mod, 'REACH', {})]
    near = [r[q] for r in near if isinstance(r, dict) for q in (name, clip, name.removesuffix('-in'), name.removesuffix('-in')[:-2]) if q in r]
    if near and re.search(r'-[ab](-|$)', name) and not name.endswith(('-loop', '-out')):
        d['reach'] = near[0]
    if c.loop:
        at = lambda r: np.array([r['head'][:2], r['crown'][:2], r['body'][:2], *(p[:2] for b in r['bones'].values() for p in b), *(f[:2] for f in r['feet'].values())])
        d['near'] = [i for i, r in enumerate(rs) if np.linalg.norm(at(r) - at(rs[0]), axis=1).max() <= NEAR]
    return d


# --- things worn ------------------------------------------------------------------------------------------------------
def mirrored(r):
    """The record of the same picture in a mirror."""
    turn = lambda q: [-q[0], *q[1:4], -q[4], q[5], -q[6]]
    out = dict(r, crown=[-r['crown'][0], *r['crown'][1:]], anchors={k: [-p[0], *p[1:]] for k, p in r['anchors'].items()})
    out.update({k: turn(r[k]) for k in ('head', 'neck', 'chest', 'grip') if k in r})
    out['eyes'] = {'r' if k == 'l' else 'l': [-e[0], *e[1:]] for k, e in r.get('eyes', {}).items()}
    out['feet'] = {k: [-f[0], *f[1:]] for k, f in r['feet'].items()}
    return out


def views(job):
    """Some things worn, each from one side, at zoom 3: [(file, left and top in units from where it hangs)]. Twelve to a turn at the gate."""
    sheetname, px, sides, folder, new = job
    files = [f'{folder}/{key}-{yaw}-{pitch}' for key, yaw, pitch in sides]
    late = lambda: [i for i, f in enumerate(files) if not os.path.exists(f + '.json') or os.path.getmtime(f + '.json') < new]
    if late():
        with O.gate(quiet=True):
            wd = importlib.import_module(sheetname).wardrobe()
            K.size(px / 0.75)
            for i in late():
                im, x, y = wd.view(*sides[i], 3)
                im.save(files[i] + '.png')
                json.dump([float(x), float(y)], open(files[i] + '.json', 'w'))
    return [(f + '.png', *json.load(open(f + '.json'))) for f in files]


def worn(ex, sheet, todo, folder):
    """-> {name: how it hangs}, and each one's pictures at every size. Every clip each time: a thing's pictures are shared by them all."""
    out, wd = {}, sheet.wardrobe()
    lens, least = getattr(sheet, 'LENS', (25 / 90, 0.0))
    ask = getattr(sheet, 'hung', lambda wd, name, mod, clip, k, rs, left: (name, rs[k]))
    clips = [(m, c, n, O.recs(m, c)) for m, c, n in todo]
    other = [[mirrored(r) for r in rs] for *_, rs in clips]
    made = {type(wd).__module__, 'kit_wear', *getattr(sheet, 'WEAR_USES', ()), *(getattr(it.get('scene'), '__module__', None) or 'kit_wear' for it in wd.items.values())}
    new = max(os.path.getmtime(importlib.import_module(n).__file__) for n in made)
    px = O.recs(*todo[0][:2])[0]['px']
    K.size(px / 0.75)                                                                      # after those are loaded: a model sets the kit's size as it loads, and one of them may be somebody else's
    for item, keys in sheet.WEAR.items():
        kind = wd.items[keys[0]]['kind']
        sides, rows = {}, [[] for _ in keys]
        one = dict(kind=kind, tall=wd.items[keys[0]].get('tall', 0), pieces=len(keys))
        if kind == 'face':
            one.update(lens=round(lens, 4), least=least)
        for side in ('at', 'left') if item in getattr(sheet, 'SIDED', ()) else ('at',):
            one[side] = {}
            for (mod, clip, name, rs), rl in zip(clips, other):
                one[side][name] = len(rows[0])
                use = rl if side == 'left' else rs
                for k in range(len(rs)):
                    for row, key in zip(rows, keys):
                        got = ask(wd, key, mod, clip, k, use, side == 'left')
                        if kind == 'face':
                            row.append([0 if got else -1, 0, 0, 0, ON * 2, NONE])
                            continue
                        here = wd.place(got[0], got[1]) if got else None
                        if here is None:
                            row.append([-1, 0, 0, 0, 0, NONE])
                            continue
                        yaw, pitch, x, y, lean, cut = here
                        layer, floor = [*got[2:], None, None][:2]
                        layer = layer if layer is not None else HAT if kind == 'head' else ON
                        row.append([sides.setdefault((got[0], yaw, pitch), len(sides)), x, y, lean, layer * 2 + bool(cut), NONE if floor is None else floor])
        out[item] = one
        open(f'{folder}/hang-{item}.bin', 'wb').write(zlib.compress(np.array(rows, '<f4').tobytes(), 9))
        if kind == 'face':
            continue
        tmp = f"{K.HERE}/out/{sheet.WEAR_FROM}/wear/views" if hasattr(sheet, 'WEAR_FROM') else O.out_dir(clips[0][0], 'wear', 'views')
        os.makedirs(tmp, exist_ok=True)
        q = list(sides)
        got = sum(ex.map(views, [(sheet.__name__, K.PX, q[i:i + 12], tmp, new) for i in range(0, len(q), 12)]), [])
        assert abs(K.PX - px) < 1e-6, f'{item}: the kit is now {K.PX / px:.2f} times the size of {sheet.SHAPE}: something loaded another critter\'s model on the way. Load it in {sheet.__name__}.wardrobe()'
        print(f'{item}: {len(sides)} sides', flush=True)
        for size in SIZES:
            k, pics, at = K.PX * float(size), [], []
            for f, x, y in got:
                p, l, t = trimmed(load(f, size)[None])
                pics.append(p)
                at.append([round(x * k + l, 2), round(-y * k + t, 2)])
            data, strips, where, err = pack(pics)
            open(f'{folder}/x{size}/wear-{item}.bin', 'wb').write(data)
            one[size] = dict(strips=strips, at=sum((w + a for w, a in zip(where, at)), []))
    return out


def main():
    from concurrent.futures import ProcessPoolExecutor
    a = sys.argv[1:]
    sheet = importlib.import_module(a[0])
    only = a[a.index('--clips') + 1].split(',') if '--clips' in a else []
    folder, names = f'{GAME}/{sheet.SHAPE}', getattr(sheet, 'NAMES', {})
    for size in SIZES:
        os.makedirs(f'{folder}/x{size}', exist_ok=True)
    every = [(m, c, names.get(c, c)) for m in map(importlib.import_module, sheet.CLIPS) for c in m.CLIPS if c not in getattr(sheet, 'SKIP', ())]
    twice = {n for _, _, n in every if sum(n == q for *_, q in every) > 1}
    lost = (set(only) | set(getattr(sheet, 'ENDS', ())) | set(getattr(sheet, 'JOINS', ())) | set(getattr(sheet, 'RESTS', {}).values())) - {n for *_, n in every}
    assert not twice and not lost, f'two clips of one name: {twice}; no such clip: {lost}'

    def old(f):
        return json.load(open(f)) if (only or '--wear' in a) and os.path.exists(f) else {}
    poseless = [n for m, c, n in every if None in ends(m, c, n, sheet) and n not in ('walk', 'look_at_cursor', 'bump-a', 'bump-b')]
    assert not poseless, f'say in ENDS which pose these start and end on (only a walk may do without): {poseless}'
    was = old(f'{folder}/clips.json')
    assert not was or was.get('format') == FORMAT, 'what is there is in another format: export the whole critter'
    assert 'same' not in was, 'repack.py has been over this folder: export the whole critter, then run it again on all of them'
    clips = was.get('clips', {})
    index = {s: old(f'{folder}/x{s}/index.json') or dict(clips={}, wear={}) for s in SIZES}
    todo = [q for q in every if q[2] in only or not (only or '--wear' in a)]
    for m, c, n in todo:
        clips[n] = shared(m, c, n, sheet)
    total, bad, wear = dict.fromkeys(SIZES, 0), [], was.get('wear', {})
    with ProcessPoolExecutor(2) as ex:
        for clip, size, d, n, err in ex.map(pictures, [(m.__name__, c, n, sheet.LOOKS, s, f'{folder}/x{s}') for m, c, n in todo for s in SIZES]):
            index[size]['clips'][clip] = d
            total[size] += n
            bad.append((round(err[1], 1), round(err[0], 1), clip, size))
        if getattr(sheet, 'WEAR', None):
            wear = worn(ex, sheet, every, folder)
            for s in SIZES:
                index[s]['wear'] = {n: w[s] for n, w in wear.items() if s in w}
            wear = {n: {q: v for q, v in w.items() if q not in SIZES} for n, w in wear.items()}
    K.size(O.recs(*every[0][:2])[0]['px'] / 0.75)
    paws = getattr(sheet, 'WALL', clips['climb']['box'][2] - 2 if 'climb' in clips else 0)       # from its middle to the wall it climbs: the outside of its paws
    head = dict(format=FORMAT, species=sheet.SPECIES, px=round(K.PX, 5), looks=sheet.LOOKS, paws=paws, rests=getattr(sheet, 'RESTS', {}), joins=getattr(sheet, 'JOINS', []),
                wear=wear, clips={n: clips[n] for *_, n in every if n in clips})
    text = lambda d: re.sub(r'(\d)\.0(?=[,\]])', r'\1', json.dumps(d, separators=(',', ':')))
    open(f'{folder}/clips.json', 'w', newline='\n').write(text(head))
    keep = {*head['clips'], *(f'wear-{n}' for n in wear)}
    for f in glob.glob(f'{folder}/x*/*.bin'):                            # what the sheet no longer names
        if os.path.basename(f)[:-4] not in keep:
            os.remove(f)
    for s in SIZES:
        open(f'{folder}/x{s}/index.json', 'w', newline='\n').write(text(index[s]))
        print(f'x{s}: {total[s] / 1e6:.2f} MB in {len(todo)} clips')
    print('colours furthest out (worst hundredth, typical, of 255):', sorted(bad, reverse=True)[:5])


if __name__ == '__main__':
    main()
