"""The panda and the unicorn to the game: kit_export.py, and what is particular to these two.

    python design/studio/pu_export.py panda [clip,clip,...]
    python design/studio/pu_export.py unicorn [clip,clip,...]          # only these, by their names here

- Clips the game never plays are left out.
- The unicorn goes about at a trot, so its trot is the game's `walk`, and `trot-start` and `trot-stop` are `walk-start` and `walk-stop`.
- `paws`: how far the middle of the critter is from the wall it climbs, measured from the soles and not from the widest it gets.
- The bamboo panda is the common one with a sprig in its mouth (panda_sprig.py). clips.json has "sprig" for each clip: [x, y, lean, view]
  a picture, where it hangs in units, and wear.sprig its views, kept like anything else that is worn.
"""
import importlib
import json
import os
import re
import sys

import numpy as np

import kit as K
import kit_export as E
import kit_out as O

MODS = ('clips', 'play', 'scenes', 'dragon')
LOOKS = dict(panda='common,brown', unicorn='common,cotton_candy,sky,rainbow,golden_sun,starry_night,twilight_neon')
WEAR = dict(panda='panda_wear:beanie=beanie,scarf=scarf,glasses=glasses,cowboy_hat=cowboy_hat',
            unicorn='unicorn_wear:beanie=beanie,scarf=scarf,glasses=glasses,flower_crown=flower_crown,cowboy_hat=cowboy_hat')
PAWS = dict(panda=66, unicorn=62)
UNPLAYED = dict(panda=r'^walk-(threequarter|towards|away)|^climb-down|^put-down', unicorn=r'^walk|^trot-(threequarter|towards|away)|^climb-down|^put-down')
RENAME = dict(panda={}, unicorn={'trot': 'walk', 'trot-start': 'walk-start', 'trot-stop': 'walk-stop'})


def mods(sp):
    return [importlib.import_module(f'{sp}_{m}') for m in MODS]


def played(sp):
    return [c for m in mods(sp) for c in m.CLIPS if not re.search(UNPLAYED[sp], c)]


def text(d):
    return re.sub(r'(\d)\.0(?=[,\]])', r'\1', json.dumps(d, separators=(',', ':')))


def rename(sp, folder):
    """The names the game knows, and the poses that go with them."""
    names = RENAME[sp]
    for f in [f'{folder}/clips.json'] + [f'{folder}/x{s}/index.json' for s in E.SIZES]:
        d = json.load(open(f))
        d['clips'] = {names.get(c, c): q for c, q in sorted(d['clips'].items(), key=lambda q: q[0] in names)}
        for q in d['clips'].values():
            for end in ('start', 'end'):
                if q.get(end) in names:
                    q[end] = names[q[end]]
        if f.endswith('clips.json'):
            d['paws'] = PAWS[sp]
        open(f, 'w', newline='\n').write(text(d))
    for s in E.SIZES:
        for a, b in names.items():
            if os.path.exists(f'{folder}/x{s}/{a}.bin'):
                os.replace(f'{folder}/x{s}/{a}.bin', f'{folder}/x{s}/{b}.bin')


def sprig(folder):
    import panda_sprig as S
    top = json.load(open(f'{folder}/clips.json'))
    views, near = {}, lambda v: int(abs(v) / S.STEP + 0.5) * S.STEP * (1 if v > 0 else -1)
    for m in mods('panda'):
        for c, cl in m.CLIPS.items():
            if c not in top['clips']:
                continue
            row, rs = [], O.recs(m, c)
            for t, r in zip(cl.times(), rs):
                p, (x, y, _) = cl.pose(t), r['anchors']['mouth']
                *_, yaw, pitch, lean = S.seen(r, 'head')
                k = min(S.SLIDES, key=lambda q: abs(q - p['sprig'])), near(yaw), near(pitch), bool(p['mouth'] < 0.04 and r.get('eyes'))
                row += [*E.numbers((x, y, lean)), views.setdefault(k, len(views))]
            assert len(row) == 4 * len(rs), c
            top['clips'][c]['sprig'] = row
    print(f'sprig: {len(views)} views', flush=True)
    with O.gate(quiet=True):
        got = [S.view(*k[:3], 3, k[3]) for k in views]
    tmp = O.out_dir(mods('panda')[0], 'wear')
    os.makedirs(tmp, exist_ok=True)
    for i, (im, _, _) in enumerate(got):
        im.save(f'{tmp}/sprig-{i}.png')
    top['wear']['sprig'] = dict(kind='sprig', step=S.STEP, tall=0)
    open(f'{folder}/clips.json', 'w', newline='\n').write(text(top))
    for size in E.SIZES:
        k, pics, at = K.PX * float(size), [], []
        for i, (_, x, y) in enumerate(got):
            p, l, t = E.trimmed(E.load(f'{tmp}/sprig-{i}.png', size)[None])
            pics.append(p)
            at.append([round(x * k + l, 2), round(-y * k + t, 2)])
        data, strips, where, _ = E.pack(pics)
        open(f'{folder}/x{size}/wear-sprig.bin', 'wb').write(data)
        f = f'{folder}/x{size}/index.json'
        d = json.load(open(f))
        d['wear']['sprig'] = dict(strips=strips, at={str(i): w + a for i, (w, a) in enumerate(zip(where, at))})
        open(f, 'w', newline='\n').write(text(d))


def main(sp, only='', wear=True):
    folder = f'{E.GAME}/{sp}'
    clips = only.split(',') if only else played(sp)
    if not only and os.path.exists(f'{folder}/clips.json'):
        os.remove(f'{folder}/clips.json')                               # everything anew: nothing is kept from before
    sys.argv = ['kit_export.py', *(m.__name__ for m in mods(sp)), '--looks', LOOKS[sp], '--clips', ','.join(clips)] + (['--wear', WEAR[sp]] if wear and not only else [])
    E.main()
    rename(sp, folder)
    if sp == 'panda':
        sprig(folder)


if __name__ == '__main__':
    main(*sys.argv[1:])
