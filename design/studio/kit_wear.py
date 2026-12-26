"""Clothes on a critter that turns: drawn once for each view of the head, then laid on every frame by its record.

Three ways, one for each kind of thing. None needs a clip drawn again, and none needs a second picture of the critter.

  HEAD (hats, clips, headphones)   The thing is modelled in the head's own frame and solved together with the skull and the
      ears, but only its own pixels are kept: so an ear that should be in front of a brim is, from every side, in one layer.
      One picture for every STEP degrees of yaw and of pitch, which the frame then turns by its lean (`seen`); it is hung by the crown.
  NECK (scarves, collars, ties)    The same with a stand-in for the chest, hung by the record's `neck`, and cut away where the
      head's outline (an ellipse, from the record) passes in front of it, if the head is the nearer.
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


def seen(r, part):
    """A record's head or neck as the viewer has it: [x, y, z, size, yaw, pitch, lean]. The record's tilt is about the way the part faces,
    which is a turn of the picture only when it faces us: from behind it goes the other way, side on it is towards us. So the same
    turn is split again, into a view (yaw, then pitch) and a lean of the picture. A record marked `leans` has the picture's lean already."""
    *at, yaw, pitch, tilt = r[part]
    R = rot(0, 0, tilt) @ rot(yaw, pitch) if r.get('leans') else rot(yaw, pitch, tilt)
    lean = math.atan2(R[0, 1], R[1, 1])                                 # its top, on the screen
    R = rot(0, 0, -math.degrees(lean)) @ R
    return [*at, *(math.degrees(a) for a in (math.atan2(R[0, 2], R[0, 0]), math.atan2(-R[2, 1], R[1, 1]), lean))]


class Wardrobe:
    def __init__(self, items):
        self.items, self.views = items, {}

    def view(self, name, yaw, pitch, zoom):
        """One picture of one thing: (picture, its left and top in units from the anchor)."""
        k = (name, yaw, pitch, zoom)
        if k not in self.views:
            it = self.items[name]
            R = K.camera().T @ rot(0, pitch) @ rot(yaw)                   # the record's angles are the viewer's; the scene's are the room's
            s, keep = it['scene'](R)
            g = K.solve(s)
            _, a = K.master(g, it['look'])
            at = K.camera() @ (R @ v3(it['anchor']))
            self.views[k] = K.colour(g, it['look'], zoom, keep=keep), g.x0 - at[0], g.y1 - at[1]
        return self.views[k]

    def place(self, name, r):
        """Where a thing hangs on a frame with record r: (yaw and pitch of the view to take, x and y in units, lean in degrees, does the head's
        outline cut it), or None if there is nothing for it to hang from. What `lay` draws and what kit_export.py writes down for the game."""
        it = self.items[name]
        if it['kind'] == 'neck' and 'neck' not in r:
            return None
        head = seen(r, 'head')
        x, y, z, _, yaw, pitch, lean = head if it['kind'] == 'head' else seen(r, 'neck')
        if it['kind'] == 'head':
            x, y = r['crown'][:2]
        return round(yaw / STEP) * STEP, round(pitch / STEP) * STEP, x, y, lean, it['kind'] == 'neck' and head[2] > z      # cut: the head hangs over the collar

    def lay(self, name, sh, r, box, zoom, at=(0, 0)):
        """Put it on sheet `sh`, where a frame with record r and view box `box` was pasted at `at`."""
        it, s = self.items[name], K.PX * zoom
        px = lambda x, y: (at[0] + (x - box[0]) * s, at[1] + (box[3] - y) * s)
        head = seen(r, 'head')
        if it['kind'] == 'face':
            return it['draw'](ImageDraw, sh, dict(r, head=head), px, s)
        here = self.place(name, r)
        if here is None:
            return
        yaw, pitch, x, y, lean, cut = here
        im, dx, dy = self.view(name, yaw, pitch, zoom)
        room = max(im.size)                                             # round the sheet, or what is off it is lost before it is turned in
        big = Image.new('RGBA', (sh.width + 2 * room, sh.height + 2 * room))
        on = lambda *p: tuple(v + room for v in px(*p))
        X, Y = on(x + dx, y + dy)
        big.alpha_composite(im, (max(0, round(X)), max(0, round(Y))), (max(0, -round(X)), max(0, -round(Y))))
        big = big.rotate(-lean, Image.BICUBIC, center=on(x, y))
        if cut:
            hx, hy, _, w, *_, t = head
            m = Image.new('L', big.size)
            a, b = math.cos(math.radians(t)), math.sin(math.radians(t))
            W, H = w + 3.5, w * it['tall'] + 3.5
            pts = [on(hx + W * math.cos(q) * a + H * math.sin(q) * b, hy - W * math.cos(q) * b + H * math.sin(q) * a) for q in np.linspace(0, 2 * math.pi, 60)]
            ImageDraw.Draw(m).polygon(pts, fill=255)
            big.paste((0, 0, 0, 0), (0, 0), m)
        sh.alpha_composite(big, source=(room, room, room + sh.width, room + sh.height))
