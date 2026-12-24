"""Today's moves above the new ones, eight pictures of each spread over the move:

    python design/studio/rabhog_moves.py rabbit|hedgehog FOLDER OUT.png

FOLDER holds frames recorded from today's game at --zoom=2, FOLDER/rabbit/walk/f3.png (clips.py says how). The new ones must be drawn."""
import glob
import json
import os
import sys

from PIL import Image, ImageDraw

import kit_out as O

HERE = os.path.dirname(os.path.abspath(__file__))
N, S = 8, 0.45 * 2                                                      # both at twice real size
CELL = dict(rabbit=(200, 276), hedgehog=(170, 176))
SETS = dict(
    rabbit=[('walking', 'walk', 'walk'), ('washing', 'groom', 'groom'), ('scratching', 'scratch', 'scratch'), ('stretching', 'stretch', 'stretch'), ('wagging its tail', 'tail_swish', 'tail_swish'),
            ('up for a look', 'stand_lookout', 'stand_lookout'), ('climbing', 'climb', 'climb')],
    hedgehog=[('walking', 'walk', 'walk'), ('into a ball', 'ball_up', 'ball-in'), ('washing', 'groom', 'groom'), ('scratching', 'scratch', 'scratch'), ('stretching', 'stretch', 'stretch'),
              ('snuffling', 'snuffle', 'snuffle'), ('climbing', 'climb', 'climb')])


def spread(n):                                                          # over the whole of it
    return [round(i * (n - 1) / (N - 1)) for i in range(N)]


def old(folder, sp, name):
    W, H = CELL[sp]
    fs = sorted(glob.glob(f'{folder}/{sp}/{name}/f*.png'), key=lambda p: int(os.path.basename(p)[1:-4]))
    fs = fs[:len(fs) * 3 // 8] if name == 'climb' else fs                # then it is back on the ground
    ims = [Image.open(fs[k]).convert('RGBA') for k in spread(len(fs))]
    floor = max((im.getbbox() or (0, 0, 0, 344))[3] for im in ims)
    out = []
    for im in ims:
        b = im.getbbox() or (200, 200, 280, 344)
        c = (b[0] + b[2]) // 2
        out.append(im.crop((c - W // 2, floor + 14 - H, c - W // 2 + W, floor + 14)))
    return out


def new(sp, clip):
    W, H = CELL[sp]
    base = f'{HERE}/out/{sp}/frames'
    rs = json.load(open(f'{base}/{clip}.json'))['frames']
    out = []
    low = min(r['box'][1] for r in rs)
    for k in spread(len(rs)):
        r = rs[k]
        f = Image.open(f'{base}/common/{clip}/x3/{k:03d}.png').convert('RGBA')
        f = f.resize((round(f.width * 2 / 3), round(f.height * 2 / 3)), Image.LANCZOS)
        cell = Image.new('RGBA', (W, H))
        y = H - 14 - round((r['box'][3] - min(0, low + 4)) * S)
        cell.alpha_composite(f, (max(0, (W - f.width) // 2), max(0, y)))
        out.append(cell)
    return out


def main(sp, folder, out):
    rows, (W, H) = SETS[sp], CELL[sp]
    sh = Image.new('RGBA', (N * W + 120, len(rows) * (2 * H + 10)), O.NIGHT + (255,))
    d = ImageDraw.Draw(sh)
    for i, (cap, a, b) in enumerate(rows):
        y = i * (2 * H + 10)
        d.rectangle((0, y + H, sh.width, y + 2 * H), fill=(50, 42, 64, 255))
        d.text((8, y + 10), cap + '\n\ntoday', fill=(235, 226, 240), font=O._font(15))
        d.text((8, y + H + 10), 'new', fill=(235, 226, 240), font=O._font(15))
        for r, ims in enumerate((old(folder, sp, a), new(sp, b))):
            for j, im in enumerate(ims):
                sh.alpha_composite(im, (120 + j * W, y + r * H))
    sh.convert('RGB').save(out)


if __name__ == '__main__':
    main(*sys.argv[1:4])
