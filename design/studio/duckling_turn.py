"""Turnaround sheets: a critter from eight directions, at two sizes, beside today's drawing.

    python design/studio/duckling_turn.py duckling|turtle [stand|sit] [colours]
"""
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duckling_model
import duckling_solids as S
import turtle_model

MODELS = {'duckling': duckling_model, 'turtle': turtle_model}
BOX = (-150, -26, 150, 254)
BG = '#8a8f98'


def frame(species, pose, colours='common', px=0.75, box=BOX, ss=S.SS, pitch=10.0):
    s = S.Scene(box, px, pitch=pitch, ss=ss)
    rec = MODELS[species].draw(s, pose, colours)
    return Image.fromarray(s.picture()), rec


def sheet(cells, cols, bg=BG, label=14):
    w, h = max(c[1].width for c in cells), max(c[1].height for c in cells)
    out = Image.new('RGBA', (w * cols, (h + label) * -(-len(cells) // cols)), bg)
    d = ImageDraw.Draw(out)
    for i, (t, im) in enumerate(cells):
        x, y = i % cols * w, i // cols * (h + label)
        out.alpha_composite(im, (x, y + label))
        d.text((x + 4, y + 1), t, fill='#ffffff')
    return out


if __name__ == '__main__':
    sp = sys.argv[1]
    M = MODELS[sp]
    base = M.SIT if 'sit' in sys.argv else M.REST
    colours = next((a for a in sys.argv[2:] if a in M.COLOURS), 'common')
    px = 1.0
    cells = []
    t = time.time()
    for y in range(0, 360, 45):
        cells.append((f'yaw {y}', frame(sp, dict(base, yaw=y, hyaw=y, fyaw=y), colours, px)[0]))
    print('%.2f s a frame' % ((time.time() - t) / 8))
    out = os.environ.get('OUT', '.')
    sheet(cells, 4).save(os.path.join(out, f'turn-{sp}-{"sit" if "sit" in sys.argv else "stand"}-{colours}.png'))
