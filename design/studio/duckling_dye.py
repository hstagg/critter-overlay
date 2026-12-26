"""The brown duckling and the cygnet from the common one's pictures. The three have the same shapes, marks and shades, and differ only in what colour each part is, so a
colour in one is always the same colour in another. The table from one to the other is learned from pictures drawn in both, and tried on pictures it has not seen.

    python design/studio/duckling_dye.py try            how far a dyed picture is from a drawn one
    python design/studio/duckling_dye.py dye clip ...   these again; none named: all of the game's that are not there yet
"""
import glob
import os
import sys

import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor

import duckling_clips as D
import kit_out as O

LEARN, TRY = ('loaf-up', 'look_at_cursor', 'fly_down', 'take_off', 'nap', 'sit'), ('celebrate', 'wake_up')
FINE = 2                                                                       # bits dropped of a colour in the table
OUT = O.out_dir(D, 'frames')


def key(a):
    q = (a[..., :3] >> FINE).astype(np.int64)
    return (q[..., 0] << 12) | (q[..., 1] << 6) | q[..., 2]


def table(look, z=3):
    n, tot = np.zeros(1 << 18), np.zeros((1 << 18, 3))
    for c in LEARN:
        for f in sorted(glob.glob(f'{OUT}/{look}/{c}/x{z}/*.png'))[::2]:
            if f.endswith('-over.png'):
                continue
            a, b = (np.asarray(Image.open(f.replace(f'/{look}/', f'/{q}/')).convert('RGBA')) for q in ('common', look))
            on = a[..., 3] > 0
            k = key(a[on])
            n += np.bincount(k, minlength=1 << 18)
            for d in range(3):
                tot[:, d] += np.bincount(k, b[on][:, d], 1 << 18)
    have = np.nonzero(n)[0]
    at = np.stack([have >> 12, (have >> 6) & 63, have & 63], 1).astype(np.float32)
    col = tot[have] / n[have, None]
    out = np.zeros((1 << 18, 3), np.uint8)
    every = np.arange(1 << 18)
    for i in range(0, len(every), 8192):                                       # a colour never seen goes by the nearest that was
        e = every[i:i + 8192]
        p = np.stack([e >> 12, (e >> 6) & 63, e & 63], 1).astype(np.float32)
        out[e] = np.round(col[np.argmin((at ** 2).sum(1) - 2 * p @ at.T, 1)])
    return out


def dyed(im, t):
    a = np.asarray(im.convert('RGBA')).copy()
    a[..., :3] = t[key(a)]
    return Image.fromarray(a)


def main():
    for look in ('brown', 'cygnet'):
        t = table(look)
        if sys.argv[1] == 'try':
            far, n = [], 0
            for c in TRY:
                for f in sorted(glob.glob(f'{OUT}/{look}/{c}/x3/*.png'))[::4]:
                    a = np.asarray(dyed(Image.open(f.replace(f'/{look}/', '/common/')), t)).astype(int)
                    b = np.asarray(Image.open(f).convert('RGBA')).astype(int)
                    on = b[..., 3] > 0
                    far.append(np.abs(a - b)[..., :3].max(-1)[on])
                    n += 1
            far = np.concatenate(far)
            print(look, n, 'pictures it has not seen: of 255, typical', round(float(np.sqrt((far ** 2).mean())), 2), 'worst hundredth', np.percentile(far, 99), 'worst thousandth', np.percentile(far, 99.9), 'more than 24 out:', f'{(far > 24).mean():.3%}')
            continue
        import duckling_game as G
        names = sys.argv[2:] or [c for c in D.CLIPS if c not in G.SKIP]
        jobs = []
        for c in names:
            d = f'{OUT}/{look}/{c}/x3'
            have = set(os.listdir(d)) if os.path.isdir(d) else set()
            want = [f for f in os.listdir(f'{OUT}/common/{c}/x3') if f.endswith('.png')]
            if sum(not f.endswith('-over.png') for f in have) >= D.CLIPS[c].n and not sys.argv[2:]:
                continue
            os.makedirs(d, exist_ok=True)
            jobs += [(f'{OUT}/common/{c}/x3/{f}', f'{d}/{f}') for f in want]
        with ThreadPoolExecutor(3) as ex:
            list(ex.map(lambda j: dyed(Image.open(j[0]), t).save(j[1], compress_level=3), jobs))
        print(look, len(jobs), 'pictures dyed', flush=True)


if __name__ == '__main__':
    main()
