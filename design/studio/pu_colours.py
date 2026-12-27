"""Every colour of a critter in one pose each way: `python pu_colours.py OUT.png MODULE clip@second ...`. One solve a pose, coloured once a look."""
import importlib
import os
import sys

from PIL import Image

import kit as K
from kit_out import gate


def main(out, module, *moments):
    m = importlib.import_module(module)
    rows = []
    for a in moments:
        c, t = a.split('@')
        with gate(quiet=True):
            g = K.solve(m.model(m.CLIPS[c].pose(float(t))))
        rows.append([K.colour(g, L, 3) for L in m.LOOKS.values()])
    w, h = max(i.width for r in rows for i in r) + 10, [max(i.height for i in r) + 10 for r in rows]
    sh = Image.new('RGBA', (w * len(rows[0]), sum(h)), (38, 32, 48, 255))
    for j, r in enumerate(rows):
        for i, im in enumerate(r):
            sh.alpha_composite(im, (i * w + (w - im.width) // 2, sum(h[:j + 1]) - im.height - 4))
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    sh.convert('RGB').save(out)


if __name__ == '__main__':
    main(*[a for a in sys.argv[1:] if a != '--quick'])
