"""How big the head is drawn, picture by picture, wherever it turns: the skull's own outline (no ears, nothing in front of it).

    python design/studio/ottsq_heads.py otter|squirrel     -> out/<species>/film/heads.json and heads.png, and a list on the screen
The head is one solid that never changes, seen without perspective, so its outline depends only on the way it faces.
size is the square root of the area against the sitting face-on head: 1.10 looks a tenth bigger."""
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

import kit as K
import kit_out as KO

STEP = 1.0                                                              # units between the points looked at


def outline(p, mod, cache={}):
    key = tuple(round(2 * p[k]) / 2 for k in ('hyaw', 'hpitch', 'hroll'))
    if (mod.__name__, key) in cache:
        return cache[mod.__name__, key]
    s = mod.model(dict(p, **dict(zip(('hyaw', 'hpitch', 'hroll'), key))))
    K._prepare(s)
    H = K.camera() @ np.array(s.record['head'][0])
    xs = np.arange(-95, 95, STEP)
    x, y = (xs + H[0]).astype(K.F), (xs[::-1] + H[1]).astype(K.F)
    hit = K._points([s.groups['head']], x, y, np.full((len(y), len(x)), K.F(H[2] + 100), K.F), 48, 7)[0] > -1e8
    X, Y = np.nonzero(hit.any(0))[0], np.nonzero(hit.any(1))[0]
    cache[mod.__name__, key] = (float(hit.sum()) * STEP ** 2, (X[-1] - X[0] + 1) * STEP, (Y[-1] - Y[0] + 1) * STEP)
    return cache[mod.__name__, key]


def main(name):
    import importlib
    mod = importlib.import_module(name + '_clips')
    base, got, odd = outline(mod.POSES['sit'], mod), {}, []
    for n, c in mod.CLIPS.items():
        ps = [c.pose(t) for t in c.times()]
        if max(p['hyaw'] for p in ps) - min(p['hyaw'] for p in ps) < 8:
            continue
        rows = [(round(p['hyaw'], 1), round(p['hpitch'], 1), *outline(p, mod)) for p in ps]
        z = [math.sqrt(r[2] / base[0]) for r in rows]
        got[n] = [dict(k=i, yaw=r[0], pitch=r[1], area=round(r[2]), wide=r[3], tall=r[4], size=round(q, 3)) for i, (r, q) in enumerate(zip(rows, z))]
        for i in range(1, len(z) - 1):                                  # out of step with the ones beside it, or a big step
            bump, step = z[i] / ((z[i - 1] + z[i + 1]) / 2) - 1, z[i] / z[i - 1] - 1
            if abs(bump) > 0.01 or abs(step) > 0.025:
                odd.append((n, i, round(100 * bump, 1), round(100 * step, 1)))
    json.dump(dict(base=base, clips=got, odd=odd), open(KO.out_dir(mod, 'film') + '/heads.json', 'w'))
    print(name, 'face-on: area %.0f, wide %.0f, tall %.0f' % base)
    for a in range(0, 181, 15):
        q = outline(dict(mod.POSES['sit'], hyaw=float(a)), mod)
        print(f'  turned {a:3d}: size {math.sqrt(q[0] / base[0]):.3f}  wide {q[1]:.0f}  tall {q[2]:.0f}')
    for n, rows in got.items():
        s = [r['size'] for r in rows]
        print(f'{n:24s} {len(s):3d} pictures, size {min(s):.3f} to {max(s):.3f}, out of step: ' + (' '.join(f'{i}({b:+.1f}/{t:+.1f})' for m, i, b, t in odd if m == n) or 'none'))


def sheet(name):
    """Each place it is out of step, at real size, with two pictures either side; its size against face-on is under each, marked where it is out."""
    d = f'{K.HERE}/out/{name}'
    got = json.load(open(d + '/film/heads.json'))
    runs = []
    for n, i, *_ in got['odd']:
        if runs and runs[-1][0] == n and i - runs[-1][-1] <= 4:
            runs[-1].append(i)
        else:
            runs.append([n, i])
    f, rows = KO._font(12), []
    for n, *ks in runs:
        ims = [(k, Image.open(f'{d}/frames/common/{n}/x1/{k:03d}.png').convert('RGBA')) for k in range(max(0, ks[0] - 2), min(len(got['clips'][n]), ks[-1] + 3))]
        w, h = max(110, max(i.width for _, i in ims) + 10), max(i.height for _, i in ims) + 44
        row = Image.new('RGBA', (140 + w * len(ims), h), (39, 33, 48, 255))
        t = ImageDraw.Draw(row)
        t.text((8, h // 2 - 8), n, fill=(240, 232, 244, 255), font=f)
        for j, (k, im) in enumerate(ims):
            r = got['clips'][n][k]
            row.alpha_composite(im, (140 + j * w + (w - im.width) // 2, h - 38 - im.height))
            t.text((146 + j * w, h - 34), f"{k}: {r['size']:.3f}\nturned {r['yaw']:.0f}", fill=(255, 170, 120, 255) if k in ks else (170, 160, 186, 255), font=f)
        rows.append(row)
    out = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), (39, 33, 48))
    for r, y in zip(rows, np.cumsum([0] + [r.height for r in rows])):
        out.paste(r.convert('RGB'), (0, int(y)))
    out.save(d + '/film/heads.png')


if __name__ == '__main__':
    main(sys.argv[1])
    sheet(sys.argv[1])
