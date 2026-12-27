"""The rabbit's and the hedgehog's review sheets:

    python design/studio/rabhog_pack.py rabbit|hedgehog turn OUT.png        today's drawings beside the new ones, then the new one from eight sides
    python design/studio/rabhog_pack.py rabbit|hedgehog versions OUT.png    every version, today's beside the new

Needs today's drawings first: python design/studio/rabhog_old.py"""
import importlib
import os
import sys

from PIL import Image, ImageDraw, ImageOps

import kit as K
import kit_out as O

HERE = os.path.dirname(os.path.abspath(__file__))
SETS = dict(
    rabbit=dict(mod='rabbit_clips', scale=0.8167, twist=1, poses=(('sit', 'sit', 'sitting'), ('walk', 'stand', 'walking'), ('loaf', 'nap', 'asleep')), looks=(('common', 'rabbit_clips', 'common'), ('dutch', 'rabbit_clips', 'dutch'), ('lop', 'rabbit_lop', 'common'))),
    hedgehog=dict(mod='hedgehog_clips', scale=0.533, twist=1, poses=(('sit', 'sit', 'sitting'), ('walk', 'stand', 'walking'), ('ball', 'peek', 'the ball'), ('loaf', 'nap', 'asleep')),
                  looks=(('common', 'hedgehog_clips', 'common'), ('blonde', 'hedgehog_clips', 'blonde'), ('albino', 'hedgehog_clips', 'albino'))))
Z = 3
S = 0.45 * Z                                                             # both models are 0.45 px a unit
INK, SOFT = (235, 226, 240, 255), (150, 140, 165, 255)


def new(mod, pose, look='common', at=None):
    m = importlib.import_module(mod)
    p = dict(m.POSES[pose])
    if at is not None:
        p.update(yaw=float(at), hyaw=float(at))
    with O.gate(quiet=True):
        g = K.solve(m.model(p))
        im = K.colour(g, m.LOOKS[look], Z)
    return im, round(-g.x0 * S) if at is not None else im.width // 2, round(g.y1 * S)       # the picture, and where the floor is in it


def old(sp, ver, pose, scale):
    im = Image.open(os.path.join(HERE, 'out', f'{sp}-3d', 'frames', 'old', f'{ver}-{pose}.png')).convert('RGBA')
    k = scale * S / 2
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    if pose != 'sit':                                                    # today's face left
        im = ImageOps.mirror(im)
    im = im.crop(im.getbbox())
    return im, im.width // 2, im.height - 4


def row(cells, w, up, down, title=''):
    sh = Image.new('RGBA', (w * len(cells), up + down + 34), O.NIGHT + (255,))
    d = ImageDraw.Draw(sh)
    d.line((0, up + 34, sh.width, up + 34), fill=(96, 86, 112, 255))
    for i, ((im, ax, ay), cap) in enumerate(cells):
        sh.alpha_composite(im, (max(0, i * w + w // 2 - ax), max(0, 34 + up - ay)))
        d.text((i * w + 10, 8), cap, fill=INK if cap.isupper() else SOFT, font=O._font(18))
    return sh


def stack(rows):
    sh = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), O.NIGHT)
    y = 0
    for r in rows:
        sh.paste(r.convert('RGB'), (0, y))
        y += r.height
    return sh


def main():
    sp, what, out = sys.argv[1:4]
    c = SETS[sp]
    hi = 292 if sp == 'rabbit' else 190
    w = 230 if sp == 'rabbit' else 190
    if what == 'turn':
        rows = [row([x for o, n, cap in c['poses'] for x in ((old(sp, 'common', o, c['scale']), 'today, ' + cap), (new(c['mod'], n), 'new, ' + cap))], w + 40, hi, 30)]
        for p in ('sit', 'stand'):
            rows.append(row([(new(c['mod'], p, at=a), ('new, all the way round' if p == 'sit' else 'on all fours') if a == 0 else '') for a in range(0, 360, 45)], w, hi, 30))
    else:
        rows = [row([x for o, n, cap in c['poses'] for x in ((old(sp, ver, o, c['scale']), f'today, {ver}'), (new(m, n, lk), f'new, {ver}'))], w + 40, hi, 30) for ver, m, lk in c['looks']]
    stack(rows).save(out)


if __name__ == '__main__':
    main()
