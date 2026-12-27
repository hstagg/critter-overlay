"""Single moments of any clips in one picture: `python pu_look.py OUT.png MODULE look clip@second ...`, at review quality.

On the spare machine: `python kit_remote.py out/pu pu_look.py out/pu/x.png panda_clips common walk@0.9`.
"""
import importlib
import os
import sys

from PIL import Image

import kit as K
from kit_out import gate


def main(out, module, look, *moments):
    m = importlib.import_module(module)
    ims = []
    for a in moments:
        c, t = a.split('@')
        with gate(quiet=True):
            ims.append(K.colour(K.solve(m.model(m.CLIPS[c].pose(float(t)))), m.LOOKS[look], 3))
    sh = Image.new('RGBA', (sum(i.width + 8 for i in ims), max(i.height for i in ims)), (38, 32, 48, 255))
    x = 0
    for i in ims:
        sh.alpha_composite(i, (x, sh.height - i.height))
        x += i.width + 8
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    sh.convert('RGB').save(out)


if __name__ == '__main__':
    main(*[a for a in sys.argv[1:] if a != '--quick'])
