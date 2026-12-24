"""One critter from eight directions, or every version of a few poses, on one sheet.

    python design/studio/turnaround.py <clips module> OUT.png turn            # sit and stand, all the way round
    python design/studio/turnaround.py <clips module> OUT.png versions        # every Look, in a few poses
"""
import importlib
import sys

from PIL import Image, ImageDraw

import kit as K
import kit_out as O


def draw(mod, poses, looks, zoom):
    """{(pose number, look): (picture, corner)}; each pose is solved once."""
    out = {}
    for i, p in enumerate(poses):
        with O.gate(quiet=True):
            g = K.solve(mod.model(p))
            for lk in looks:
                out[i, lk] = K.colour(g, mod.LOOKS[lk], zoom), (g.x0, g.y1)
    return out


def row(cells, zoom, w, up, down, bg=O.NIGHT):
    """Pictures side by side, standing on one line."""
    s = K.PX * zoom
    sh = Image.new('RGBA', (int(w * s) * len(cells), int((up + down) * s)), bg + (255,))
    ImageDraw.Draw(sh).line((0, up * s, sh.width, up * s), fill=(96, 86, 112, 255))
    for i, (im, (x0, y1)) in enumerate(cells):
        sh.alpha_composite(im, (max(0, round((i + 0.5) * int(w * s) + x0 * s)), max(0, round((up - y1) * s))))
    return sh


def stack(rows, bg=O.NIGHT):
    sh = Image.new('RGBA', (max(r.width for r in rows), sum(r.height for r in rows)), bg + (255,))
    y = 0
    for r in rows:
        sh.alpha_composite(r, (0, y))
        y += r.height
    return sh


def main():
    mod, out, what = importlib.import_module(sys.argv[1]), sys.argv[2], (sys.argv[3:] or ['turn'])[0]
    if what == 'turn':
        rows = []
        for nm in ('sit', 'stand'):
            d = draw(mod, [dict(mod.POSES[nm], yaw=float(y), hyaw=float(y)) for y in range(0, 360, 45)], ['common'], 3)
            rows.append(row([d[i, 'common'] for i in range(8)], 3, 250, 250, 26))
    else:
        poses, looks = [mod.POSES[n] for n in ('sit', 'stand', 'nap')] + [dict(mod.POSES['stand'], yaw=135.0, hyaw=170.0)], list(mod.LOOKS)
        d = draw(mod, poses, looks, 3)
        rows = [row([d[i, lk] for i in range(len(poses))], 3, 270, 250, 26) for lk in looks]
    stack(rows).save(out)
    print(out)


if __name__ == '__main__':
    main()
