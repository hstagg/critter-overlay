"""Packs a few things worn again, without a picture of the critter: they hang by its records, and those come from the poses alone.

    python design/studio/ottsq_rewear.py otter|squirrel records            the records of every clip the game plays, into out/<species>/frames
    python design/studio/ottsq_rewear.py otter|squirrel ITEM[,ITEM...] FOLDER    these items into FOLDER/<species>, a copy of the game's

Only good while the poses and the model are the ones the game's drawings were made from (ottsq_export.py draws those).
"""
import importlib
import json
import os
import shutil
import sys

import kit as K
import kit_export as X
import kit_out as O


def main():
    name, what = sys.argv[1:3]
    sheet = importlib.import_module(name + '_game')
    game = f'{X.GAME}/{sheet.SHAPE}'
    if what == 'records':
        clips, far = json.load(open(f'{game}/clips.json'))['clips'], 0
        shutil.rmtree(O.out_dir(importlib.import_module(sheet.CLIPS[0]), 'frames', '_rec'), ignore_errors=True)
        px = json.load(open(f'{game}/clips.json'))['px']
        for m in map(importlib.import_module, sheet.CLIPS):
            K.size(px / 0.75)
            for c, clip in m.CLIPS.items():
                if c in sheet.SKIP:
                    continue
                rs = []
                for t in clip.times():
                    r = O.record(m.model(clip.pose(t)))
                    O.along(r, clip, t)
                    x0, y0, x1, y1 = clips[c]['box']
                    rs.append(dict(r, key='', px=px, box=[x0, y0, x1, y1]))
                json.dump(dict(ticks=clip.ticks, loop=clip.loop, start=clip.a, end=clip.b, frames=rs), open(O.out_dir(m, 'frames') + f'/{c}.json', 'w'))
                head = sum((X.numbers(X.seen(r, 'head')) for r in rs), [])
                assert len(head) == len(clips[c]['head']), c
                far = max(far, max(abs(a - b) for a, b in zip(head, clips[c]['head'])))
        print(f'{name}: {len(clips)} clips; the furthest any head is from where the game has it: {far}')
        return
    from concurrent.futures import ProcessPoolExecutor
    folder = f'{sys.argv[3]}/{sheet.SHAPE}'
    sheet.WEAR = {n: sheet.WEAR[n] for n in what.split(',')}
    every = [(m, c, getattr(sheet, 'NAMES', {}).get(c, c)) for m in map(importlib.import_module, sheet.CLIPS) for c in m.CLIPS if c not in sheet.SKIP]
    with ProcessPoolExecutor(2) as ex:
        wear = X.worn(ex, sheet, every, folder)
    text = lambda d: X.re.sub(r'(\d)\.0(?=[,\]])', r'\1', json.dumps(d, separators=(',', ':')))
    for f, pick in [(f'{folder}/clips.json', lambda w: {q: v for q, v in w.items() if q not in X.SIZES})] + [(f'{folder}/x{s}/index.json', lambda w, s=s: w.get(s)) for s in X.SIZES]:
        d = json.load(open(f))
        d['wear'].update({n: pick(w) for n, w in wear.items() if pick(w) is not None})
        open(f, 'w', newline='\n').write(text(d))
    print('PACKED', *wear)


if __name__ == '__main__':
    main()
