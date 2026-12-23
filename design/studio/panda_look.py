"""Look at poses: python panda_look.py OUT.png  (the turnaround of the standing and sitting panda)."""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image

import panda_model as M
import panda_solid as S

BG = (243, 230, 214, 255)


def draw(p, px=0.9, box=(-140, -26, 140, 215), version='', pal=None):
    g, rec = M.build(p, version)
    f = S.Frame(g, px, box)
    return f.paint(*(pal or M.palette(version)))


def grid(ims, cols, out, bg=BG):
    w, h = ims[0].size
    s = Image.new('RGBA', (w * cols, h * -(-len(ims) // cols)), bg)
    for i, m in enumerate(ims):
        s.alpha_composite(m, ((i % cols) * w, (i // cols) * h))
    s.save(out)


if __name__ == '__main__':
    t = time.time()
    ims = [draw(dict(p, yaw=y)) for p in (M.SIT, M.STAND) for y in (0, 45, 90, 135, 180, 225, 270, 315)]
    print(round((time.time() - t) / len(ims), 2), 's a frame')
    grid(ims, 8, sys.argv[1])
