"""One critter from eight sides, sitting and standing, with today's drawing beside each at the same scale.

    python design/studio/ottsq_sides.py otter FOLDER_WITH_TODAYS_PICTURES     (sit.png and walk.png, one pixel a unit)
    -> design/studio/out/<species>/<species>-eight-sides.png
"""
import importlib
import os
import sys

from PIL import Image, ImageDraw

import kit as K
import kit_out as KO

INK, PAPER, WORDS = (39, 33, 48, 255), (52, 44, 66, 255), (190, 178, 208, 255)


def sheet(name, before, zoom=2):
    mod = importlib.import_module(name + '_clips')
    rows = [('sitting', 'sit.png', 'sit'), ('standing', 'walk.png', 'stand')]
    s, f, got = K.PX * zoom, KO._font(15), []
    for word, old, pose in rows:
        im = Image.open(os.path.join(before, old)).convert('RGBA')
        ims = [im.resize([round(v * s) for v in im.size], Image.LANCZOS)]
        for a in range(0, 360, 45):
            with KO.gate():
                ims.append(K.colour(K.solve(mod.model(dict(mod.POSES[pose], yaw=float(a), hyaw=float(a)))), mod.LOOKS['common'], zoom))
        got.append((word, ims))
    w, hs = max(i.width for _, q in got for i in q) + 14, [max(i.height for i in q) + 34 for _, q in got]
    out = Image.new('RGBA', (w * 9 + 12, sum(hs) + 10), INK)
    d = ImageDraw.Draw(out)
    d.rectangle((0, 0, w + 4, out.height), fill=PAPER)
    y = 0
    for (word, ims), h in zip(got, hs):
        d.text((10, y + 8), 'today, ' + word, fill=WORDS, font=f)
        d.text((w + 22, y + 8), 'new, ' + word + ', turned an eighth at a time', fill=WORDS, font=f)
        for i, im in enumerate(ims):
            out.alpha_composite(im, (i * w + (12 if i else 2) + (w - im.width) // 2, y + h - im.height))
        y += h
    path = KO.out_dir(mod) + f'/{name}-eight-sides.png'
    out.convert('RGB').save(path)
    return path


if __name__ == '__main__':
    print(sheet(sys.argv[1], sys.argv[2]))
