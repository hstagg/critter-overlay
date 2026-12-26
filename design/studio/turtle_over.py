"""After drawing the turtles, before kit_export.py: the shell's own layer (-over.png), which goes over a hat, loses its hair-thin leftovers. As the
head comes clear of the dome they were an arc across the hat. Safe to run twice.   python design/studio/turtle_over.py"""
import glob
import os

import numpy as np
from PIL import Image


def _all(a, best):
    p = np.pad(a, 1)
    n = [p[1 + y:p.shape[0] - 1 + y, 1 + x:p.shape[1] - 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1)]
    return best.reduce(n)


def tidy(f):
    im = np.asarray(Image.open(f).convert('RGBA')).copy()
    on = im[..., 3] > 0
    keep = _all(_all(_all(on, np.logical_and), np.logical_or), np.logical_or)      # three pixels thick somewhere near
    if not (on & ~keep).any():
        return 0
    when = os.stat(f)
    im[~keep] = 0
    Image.fromarray(im).save(f, compress_level=3)
    os.utime(f, ns=(when.st_atime_ns, when.st_mtime_ns))                         # not a new picture
    return 1


if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    for d in ('turtle', 'turtle-sprout', 'turtle-hatchling'):
        fs = glob.glob(f'out/{d}/frames/*/*/x3/*-over.png')
        print(d, len(fs), 'layers,', sum(map(tidy, fs)), 'trimmed')
