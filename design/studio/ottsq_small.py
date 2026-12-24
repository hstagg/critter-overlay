"""The real-size pictures, made from the ones drawn three times as big: `python ottsq_small.py otter|squirrel ...`.
kit_out draws only the size it is asked for; the films show both."""
import glob
import os
import sys

from PIL import Image


def small(species, look='common'):
    n = 0
    for f in glob.glob(f'out/{species}/frames/{look}/*/x3/*.png'):
        to = f.replace('\\', '/').replace('/x3/', '/x1/')
        if os.path.exists(to) and os.path.getmtime(to) > os.path.getmtime(f):
            continue
        im = Image.open(f).convert('RGBA')
        w, h = -(-im.width // 3) * 3, -(-im.height // 3) * 3
        big = Image.new('RGBA', (w, h))
        big.paste(im, (0, 0))
        os.makedirs(os.path.dirname(to), exist_ok=True)
        big.convert('RGBa').reduce(3).convert('RGBA').save(to, compress_level=3)
        n += 1
    return n


if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    for s in sys.argv[1:]:
        print(s, small(s), 'made')
