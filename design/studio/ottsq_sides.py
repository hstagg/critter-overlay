"""One critter from eight sides, sitting and standing, with today's drawing beside each at the same scale.

    python design/studio/ottsq_sides.py otter FOLDER_WITH_TODAYS_PICTURES     (sit.png and walk.png, one pixel a unit)
    -> design/studio/out/<species>/<species>-eight-sides.png
    python design/studio/ottsq_sides.py otter versions "sit-rest:0 walk:0.3 stretch:0.9"     every colour in a few moments
    -> design/studio/out/<species>/<species>-versions.png
"""
import importlib
import os
import sys

from PIL import Image, ImageDraw

import kit as K
import kit_out as KO

INK, PAPER, WORDS = (39, 33, 48, 255), (52, 44, 66, 255), (190, 178, 208, 255)


def sheet(name, before):
    mod = importlib.import_module(name + '_clips')
    zoom = round(1 / K.PX)                                               # about a pixel a unit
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


def versions(name, moments):
    mod, f = importlib.import_module(name + '_clips'), KO._font(15)
    zoom = round(1 / K.PX)
    with KO.gate():
        gs = [K.solve(mod.model(mod.CLIPS[c].pose(float(t)))) for c, t in (m.split(':') for m in moments.split())]
        rows = [(look, [K.colour(g, mod.LOOKS[look], zoom) for g in gs]) for look in mod.LOOKS]
    ws, h = [max(r[i].width for _, r in rows) + 16 for i in range(len(gs))], max(i.height for _, r in rows for i in r) + 12
    out = Image.new('RGBA', (sum(ws) + 90, h * len(rows)), INK)
    for j, (look, ims) in enumerate(rows):
        ImageDraw.Draw(out).text((10, j * h + h // 2), look, fill=WORDS, font=f)
        for i, im in enumerate(ims):
            out.alpha_composite(im, (90 + sum(ws[:i]) + (ws[i] - im.width) // 2, (j + 1) * h - im.height - 4))
    path = KO.out_dir(mod) + f'/{name}-versions.png'
    out.convert('RGB').save(path)
    return path


if __name__ == '__main__':
    print(versions(sys.argv[1], sys.argv[3]) if sys.argv[2] == 'versions' else sheet(sys.argv[1], sys.argv[2]))
