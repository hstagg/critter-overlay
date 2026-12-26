"""The toy sword: the panda holds it in both paws; the unicorn has no hands, so its horn's magic holds it.

The way of holding is ottsq_sword.py's. A panda's paws are wide and its tummy stands out, so the handle is held further out, and is longer.
The unicorn's floats in front of its shoulder in a soft light the colour of its mane, bobbing a little, and lies down beside it when it sleeps.

    python design/studio/pu_sword.py panda|unicorn OUTDIR [pose ...]     A PNG a pose, three times real size
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import kit as K
import kit_out as O
from kit import rot, unit, v3
from ottsq_sword import APART, blade, look
from ottsq_wardrobe2 import SWORD

GLOW, SPARK = (190, 150, 255), (255, 246, 214)


def held(p, at, up, m=1.0, **k):
    """Both paws on the handle, its left below and its right above."""
    at, up = v3(at), unit(v3(up))
    return dict(p, sword=(tuple(at), tuple(up)), fl=tuple(at - up * APART * m), fr=tuple(at + up * APART * m), fl_p=0.0, fr_p=0.0, **k)


def panda():
    import panda_model as M
    front = lambda a: (math.sin(math.radians(a)), math.cos(math.radians(a)), 0.12)
    ahead = lambda a: (-0.1, math.cos(math.radians(a)), math.sin(math.radians(a)))
    sit = held(M.SIT, (6, 60, 72), front(40), 1.25)
    up = dict(M.SIT, yaw=56.0, hyaw=30.0, hip=(0, 62, -10), hip_p=74.0, chest=(0, 108, 2), chest_p=82.0, broad=1.24, fat=1.0, head=(0, 154, 16),
              bl=(28, 0, 14), br=(-28, 0, 8), bl_p=0.0, br_p=0.0, bl_w=10.0, br_w=10.0)
    step = dict(up, bl=(24, 0, 36), br=(-26, 12, -26), br_p=-40.0, lean=4.0)
    return M, 1.25, dict(sit=sit, proud=dict(held(M.SIT, (0, 62, 74), front(24), 1.25), hroll=7.0, happy=1.0, mouth=0.4),
                         stand=held(up, (0, 86, 66), ahead(40), 1.25), walk=held(step, (0, 88, 66), ahead(46), 1.25))


def unicorn():
    import unicorn_model as M
    import unicorn_clips as C
    return M, 1.0, dict(sit=(M.SIT, (62, 74, 40), (0.30, 0.95, 0)), stand=(M.STAND, (0, 40, 142), (0, 0.80, 0.60)), nap=(C.CLIPS['nap'].pose(0.0), None, None))


def alone(at, up, m, yaw, zoom):
    """The sword by itself, as it is seen in the critter's own frame: (geometry, picture)."""
    s, B = K.Scene(), rot(yaw)
    blade(s, B @ v3(at), unit(B @ v3(up)), K.camera().T @ v3(0, 0, 1), m)
    g = K.solve(s)
    return g, K.colour(g, SWORD, zoom)


def lit(im, zoom, t=0.0):
    """A picture with the light round it: two soft rims and a few sparks. -> (picture, how much wider on each side)"""
    e = round(16 * zoom)
    big = Image.new('RGBA', (im.width + 2 * e, im.height + 2 * e))
    big.paste(im, (e, e))
    a = big.getchannel('A')
    out = Image.new('RGBA', big.size)
    for r, most in ((9, 0.55), (3.2, 0.95)):
        rim = a.filter(ImageFilter.MaxFilter(2 * round(r * zoom * 0.45) + 1)).filter(ImageFilter.GaussianBlur(r * zoom * 0.42))
        out = Image.alpha_composite(out, Image.merge('RGBA', [Image.new('L', big.size, c) for c in GLOW] + [rim.point(lambda v, m=most: round(v * m))]))
    out.alpha_composite(big)
    d = ImageDraw.Draw(out)
    for i, (u, v, r) in enumerate(((0.10, 0.30, 3.4), (0.86, 0.62, 2.8), (0.30, 0.88, 2.4), (0.80, 0.14, 3.0))):
        r *= zoom * (0.7 + 0.3 * math.sin(2 * math.pi * (t + i / 4)))
        x, y = u * big.width, v * big.height
        d.polygon([(x + r * k * math.cos(j * math.pi / 4), y + r * k * math.sin(j * math.pi / 4)) for j in range(8) for k in ((1.0,) if j % 2 == 0 else (0.32,))], fill=SPARK)
    return out, e


def picture(sp, name, zoom=3):
    """One pose as it would be seen: (picture, left and top in units from its middle on the floor)."""
    M, m, P = (panda if sp == 'panda' else unicorn)()
    if sp == 'panda':
        s = M.model(P[name])
        B, (at, up) = rot(P[name]['yaw']), P[name]['sword']
        blade(s, B @ v3(at), unit(B @ v3(up)), K.camera().T @ v3(0, 0, 1), m)
        g = K.solve(s)
        return K.colour(g, look(M), zoom), g.x0, g.y1
    p, at, up = P[name]
    g = K.solve(M.model(p))
    im = K.colour(g, M.LOOKS['common'], zoom)
    if at is None:
        return im, g.x0, g.y1
    h, sw = alone(at, up, m, p['yaw'], zoom)
    sw, e = lit(sw, zoom * K.PX)
    k = K.PX * zoom
    x0, y1 = min(g.x0, h.x0 - e / k), max(g.y1, h.y1 + e / k)
    w = max(g.x0 * k + im.width, h.x0 * k - e + sw.width) - x0 * k
    t = max(-g.y1 * k + im.height, -h.y1 * k - e + sw.height) + y1 * k
    out = Image.new('RGBA', (math.ceil(w) + 1, math.ceil(t) + 1))
    out.alpha_composite(im, (round((g.x0 - x0) * k), round((y1 - g.y1) * k)))
    out.alpha_composite(sw, (round((h.x0 - x0) * k - e), round((y1 - h.y1) * k - e)))
    return out, x0, y1


if __name__ == '__main__':
    sp, out, *want = sys.argv[1:]
    os.makedirs(out, exist_ok=True)
    P = (panda if sp == 'panda' else unicorn)()[2]
    K.size(dict(panda=0.66, unicorn=0.44)[sp])
    with O.gate():
        for n in want or P:
            picture(sp, n)[0].save(os.path.join(out, f'{sp}-{n}.png'))
