"""Clothes on a critter that turns: drawn once for each view of the head, then laid on every frame by its record.

Three ways, one for each kind of thing. None needs a clip drawn again, and none needs a second picture of the critter.

  HEAD (hats, clips, headphones)   The thing is modelled in the head's own frame and solved together with the skull and the
      ears, but only its own pixels are kept: so an ear that should be in front of a brim is, from every side, in one layer.
      One picture for every STEP degrees of yaw and of pitch; the frame's own tilt turns the picture; it is hung by the crown.
  NECK (scarves, collars, ties)    The same with a stand-in for the chest, hung by the record's `neck`, and cut away where the
      head's outline (an ellipse, from the record) passes in front of it.
  FACE (glasses, a monocle)        Not views at all: each lens is put on its own eye, as narrow as the record says that eye is,
      and left out when the eye has gone. It can never drift off the eyes, whatever the face does.

A paw or tail that crosses the head is in the frame's `-over.png` (scene.over), laid on last.

    w = Wardrobe(mod, item)            # item: dict(kind='head'|'neck', scene=f(R) -> (Scene, [groups to keep]), look=Look)
    w.dress(picture, record, zoom)     # -> the picture, dressed
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import kit as K
from kit import rot, v3

STEP = 10


class Wardrobe:
    def __init__(self, items):
        self.items, self.views = items, {}

    def view(self, name, yaw, pitch, zoom):
        """One picture of one thing: (picture, its left and top in units from the anchor)."""
        k = (name, yaw, pitch, zoom)
        if k not in self.views:
            it = self.items[name]
            R = K.camera().T @ rot(yaw, pitch)                         # the record's angles are the viewer's; the scene's are the room's
            s, keep = it['scene'](R)
            g = K.solve(s)
            _, a = K.master(g, it['look'])
            at = K.camera() @ (R @ v3(it['anchor']))
            self.views[k] = K.colour(g, it['look'], zoom, keep=keep), g.x0 - at[0], g.y1 - at[1]
        return self.views[k]

    def lay(self, name, sh, r, box, zoom, at=(0, 0)):
        """Put it on sheet `sh`, where a frame with record r and view box `box` was pasted at `at`."""
        it, s = self.items[name], K.PX * zoom
        px = lambda x, y: (at[0] + (x - box[0]) * s, at[1] + (box[3] - y) * s)
        if it['kind'] == 'face':
            return it['draw'](ImageDraw, sh, r, px, s)
        x, y, z, size, yaw, pitch, tilt = r['head'] if it['kind'] == 'head' else r['neck']
        im, dx, dy = self.view(name, round(yaw / STEP) * STEP, round(pitch / STEP) * STEP, zoom)
        if it['kind'] == 'head':
            x, y = r['crown'][:2]
        big = Image.new('RGBA', sh.size)
        X, Y = px(x + dx, y + dy)
        big.alpha_composite(im, (max(0, round(X)), max(0, round(Y))), (max(0, -round(X)), max(0, -round(Y))))
        big = big.rotate(-tilt, Image.BICUBIC, center=px(x, y))
        if it['kind'] == 'neck':                                        # the head hangs over the collar
            hx, hy, _, w, *_, t = r['head']
            m = Image.new('L', sh.size)
            a, b = math.cos(math.radians(t)), math.sin(math.radians(t))
            W, H = w + 3.5, w * it['tall'] + 3.5
            pts = [px(hx + W * math.cos(q) * a + H * math.sin(q) * b, hy - W * math.cos(q) * b + H * math.sin(q) * a) for q in np.linspace(0, 2 * math.pi, 60)]
            ImageDraw.Draw(m).polygon(pts, fill=255)
            big.paste((0, 0, 0, 0), (0, 0), m)
        sh.alpha_composite(big)
