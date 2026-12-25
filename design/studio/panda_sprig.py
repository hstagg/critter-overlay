"""The bamboo panda's sprig as a picture of its own, laid over the common panda's frames by the record, as a hat is.

    python design/studio/panda_sprig.py [module/clip@number ...]     # out/panda/sprig.png: each moment drawn whole, and laid over

The sprig is stiff and is held in the mouth, so it is one solid seen from every side the head is seen from. It hangs from the
record's `mouth`, not from the crown: a step of the head's turn then moves it by a unit or two, not by ten. It goes
on last of all: it stands out from the face, so a climbing arm or a washing paw is behind it. In one clip (`turn`) it slides through the mouth, so there it is
seen in nine places; which one is in the clip's pose (`sprig`, 1 to -1).
"""
import importlib
import sys

import numpy as np
from PIL import Image

import kit as K
import kit_out as O
import panda_bamboo
import panda_model as M
from kit import rot, unit, v3
from kit_wear import seen

STEP, SLIDES = 5, tuple(i / 4 for i in range(4, -5, -1))
MOUTH = v3(0, -30, 64)                                                    # the record's `mouth`, from the middle of the head
LOOK, VIEWS = M.LOOKS['common'], {}


def view(slide, yaw, pitch, zoom, lips):
    """The sprig from one side, behind whatever of the head is before it: (picture, its left and top in units from the mouth)."""
    k = (slide, yaw, pitch, zoom, lips)
    if k not in VIEWS:
        R = K.camera().T @ rot(0, pitch) @ rot(yaw)                                # the record's angles are the viewer's
        s = K.Scene()
        s.group('head', k=11)
        s.egg('head', *K.skull(v3(0, 0, 0), R, M.SKULL), R, part='skull')
        s.egg('head', R @ v3(0, -21, 41), (22.5, 15.5, 22), R, part='skull')
        a, b = (R @ v3(sd * slide, y + q * (1 - abs(slide)), z) for sd, y, q, z in ((-36, -20.5, -6, 83), (28, -42.5, 6, 85)))
        s.group('stem', k=1, ink=False)
        s.limb('stem', a, b, 4.6, 4.6, part='stem', rest=((0, 0, 0), 68))
        s.group('leaf', k=1, ink=False)
        up = R @ unit((-0.10 * slide, 1.0, 0.0))                               # it stands up beside its nose, from near the stem's upper end, as the leaf players know does
        s.egg('leaf', a + (b - a) * 0.24 + up * 13.0, (4.4, 11.5, 2.6), R @ rot(0, 0, 6 * slide), part='leaf')
        g = K.solve(s)
        im, a = K.master(g, LOOK)
        at, a = K.camera() @ (R @ MOUTH), K.layer(g, a, ['stem', 'leaf'])
        if lips:                                                         # a scrap of its own cheek over the closed mouth, whose line would stick out from under the stem
            n, m = K.MASTER, K.camera() @ (R @ v3(0, -29.5, 61))
            Y, X = np.mgrid[:a.shape[0], :a.shape[1]]
            C = K.camera() @ R                                            # foreshortened as its face is
            u, v = (X + 0.5) / n + g.x0 - m[0], g.y1 - (Y + 0.5) / n - m[1]
            k2 = C[0, 0] * C[1, 1] - C[0, 1] * C[1, 0]
            if k2 > 0.2:
                e = ((C[1, 1] * u - C[0, 1] * v) / k2 / 14) ** 2 + ((C[0, 0] * v - C[1, 0] * u) / k2 / 7.5) ** 2 < 1
                a = np.maximum(a, (e & g.hit & (g.gid == 0) & ~g.ink).astype(a.dtype))
        VIEWS[k] = K.shrink(im, a, K.over(zoom)), g.x0 - at[0], g.y1 - at[1]
    return VIEWS[k]


def lay(sh, r, slide, box, zoom, shut):
    """Put it on sheet `sh`, on which a frame with record r stands in view box `box`."""
    s, (x, y, _) = K.PX * zoom, r['anchors']['mouth']
    *_, yaw, pitch, lean = seen(r, 'head')
    near = lambda v: int(round(v / STEP)) * STEP
    im, dx, dy = view(min(SLIDES, key=lambda q: abs(q - slide)), near(yaw), near(pitch), zoom, shut)
    X, Y = (x + dx - box[0]) * s, (box[3] - y - dy) * s
    big = Image.new('RGBA', sh.size)
    big.alpha_composite(im, (max(0, round(X)), max(0, round(Y))), (max(0, -round(X)), max(0, -round(Y))))
    sh.alpha_composite(big.rotate(-lean, Image.BICUBIC, center=((x - box[0]) * s, (box[3] - y) * s)))


def moment(mod, clip, k):
    """The same moment twice, at zoom 3: (drawn whole, laid over the common panda's frame)."""
    r, c = O.recs(mod, clip)[k], mod.CLIPS[clip]
    p = c.pose(c.times()[k])
    g = K.solve(panda_bamboo.model(p))
    b = r['box'][0] - 14, r['box'][1] - 14, r['box'][2] + 14, r['box'][3] + 14
    s = K.PX * 3
    out = []
    for way in 'ab':
        sh = Image.new('RGBA', (round((b[2] - b[0]) * s), round((b[3] - b[1]) * s)))
        if way == 'a':
            im = K.colour(g, LOOK, 3)
            sh.alpha_composite(im, (round((g.x0 - b[0]) * s), round((b[3] - g.y1) * s)))
        else:
            O.paste(sh, O.frame_png(mod, clip, k, 'common', 3), r, b, 3)
            try:
                O.paste(sh, Image.open(O.out_dir(mod, 'frames', 'common', clip, 'x3') + f'/{k:03d}-over.png').convert('RGBA'), r, b, 3)
            except OSError:
                pass
            lay(sh, r, p['sprig'], b, 3, p['mouth'] < 0.04 and bool(r.get('eyes')))
        out.append(sh)
    return out


def main(*asked):
    ims = []
    for a in asked:
        m, rest = a.split('/')
        clip, k = rest.split('@')
        with O.gate(quiet=True):
            x, y = moment(importlib.import_module(m), clip, int(k))
        d = np.abs(np.asarray(x).astype(int) - np.asarray(y).astype(int)).max(-1) > 40
        print(a, int(d.sum()), flush=True)
        ims.append((x, y))
    w, h, cols = max(x.width for x, _ in ims), max(x.height for x, _ in ims), 12
    sh = Image.new('RGB', (w * min(cols, len(ims)), 2 * h * -(-len(ims) // cols)), O.NIGHT)
    for i, q in enumerate(ims):
        for j, im in enumerate(q):
            sh.paste(im, (i % cols * w + (w - im.width) // 2, (2 * (i // cols) + j + 1) * h - im.height), im)
    sh.save('out/panda/sprig.png')
    print(sh.size, len(VIEWS), 'views')


if __name__ == '__main__':
    main(*sys.argv[1:])
