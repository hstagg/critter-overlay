"""The dragon's frames for the game: every movement study, in each colour,
packed into one atlas per colour.

A frame critter (godot/critters/kit/frames.gd) shows one frame of a clip at a
time, drawn in a 300 x 280 frame with its feet on y 262. The dragon walks on
its clouds, so a cloud's underside is its feet. Each clip is drawn with the
camera riding along with it (the walk's clouds slide back under it, the
climb's slide down), then cropped to the clip's own box and set with the
bottom of that box on the ground line, centred. One scale for every clip, so
it never changes size.

The game's clips: walk (dragon_motion.py), climb (the spiral, dragon_spiral.py),
sit, nap, held, thrown (dragon_clips.py). Fewer frames than the studies, so
the atlas stays small.

Out: godot/art/dragon/<colour>/atlas.png and godot/art/dragon/clips.json, for
the game branch (the dragon's game code lives on release-3.6 until 3.6.0).

    python design/studio/dragon_export.py
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_spiral as S              # imports dragon_motion (the walk) too
import dragon_motion as M
import dragon_clips as C
import dragon_r5
from common import HERE
from dragon_r5 import OPTIONS, dragon, render, write

OUT = os.path.join(HERE, '..', '..', 'godot', 'art', 'dragon')
COLOURS = {'jade': 'A', 'azure': 'C', 'midnight': 'D', 'imperial': 'B'}   # the script's VARIANTS, commonest first
SCALE = 0.53                            # frame units per study unit
FRAME = (300, 280)
GROUND = 262
PART = 0.75                             # frames.gd's PART_SCALE: atlas pixels per frame unit
CANVAS = 900                            # the render, before cropping (px; one px a frame unit)
TMP = os.path.join(HERE, 'out', 'dragon-export')


def walk(k):                            # 2 hops, 16 frames each
    M.HOPS = 2
    ps, _ = M.frame_pose(k * 1.5)
    t = k * 1.5 / M.PER_HOP
    return ps, (M.D * t, 0.0)


def climb(k):                           # the spiral: 2 hops (a turn), 16 frames each
    M.HOPS = 2
    ps, _ = S.frame_pose(k * 1.5)
    t = k * 1.5 / S.PER_HOP
    return ps, (0.0, -S.RISE * t)


def still(fn):
    def f(k):
        ps, _ = fn(k * 2)
        return ps, (0.0, 0.0)
    return f


# name: (pose of frame k and where its camera rides, frames, fps)
CLIPS = {
    'walk': (walk, 32, 12),
    'climb': (climb, 32, 20),
    'sit': (still(C.sit_pose), 24, 8),
    'nap': (still(C.nap_pose), 16, 6),
    'held': (still(C.held_pose), 12, 10),
    'thrown': (still(C.thrown_pose), 8, 12),
}


def main():
    from PIL import Image
    os.makedirs(TMP, exist_ok=True)
    dragon_r5.W = dragon_r5.H = CANVAS
    info = {'faces': 'right', 'ground': GROUND, 'stride_px': round(2 * M.D * SCALE, 1), 'clips': {}}
    for colour, opt in COLOURS.items():
        if os.environ.get('ONE') and colour != 'jade':
            continue
        cells = []
        for name, (fn, n, fps) in CLIPS.items():
            M.QUEUE.clear()
            svgs = []
            for k in range(n):
                ps, (tx, ty) = fn(k)
                svgs.append(dragon(OPTIONS[opt], dict(ps, camera=(SCALE, tx, ty), no_shadow=True)))
            assert not M.QUEUE
            pairs = [write(TMP, f'{colour}-{name}-{k:02d}', s) for k, s in enumerate(svgs)]
            render(pairs, 1.0)
            ims = [Image.open(b).convert('RGBA') for _, b in pairs]
            box = None
            for im in ims:
                b = im.getbbox()
                box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
            w, h = box[2] - box[0], box[3] - box[1]
            if w > FRAME[0] - 4 or h > GROUND - 4:
                print(f'!! {name}: {w} x {h} does not fit the {FRAME[0]} x {GROUND} frame')
            at = ((FRAME[0] - w) // 2, GROUND - h)
            for im in ims:
                f = Image.new('RGBA', FRAME, (0, 0, 0, 0))
                f.alpha_composite(im.crop(box), at)
                cells.append((name, f.resize((round(FRAME[0] * PART), round(FRAME[1] * PART)), Image.LANCZOS)))
            if colour == 'jade':                 # its box in frame units, for the game's hit area
                info['clips'][name] = {'fps': fps, 'loop': True, 'frames': n,
                                       'bounds': [at[0], at[1], w, h]}
            print(f'{colour} {name}: {n} frames, {w} x {h}')
        cw, ch = cells[0][1].size
        cols = 2048 // cw
        rows = math.ceil(len(cells) / cols)
        sheet = Image.new('RGBA', (cols * cw, rows * ch), (0, 0, 0, 0))
        for i, (_, im) in enumerate(cells):
            sheet.alpha_composite(im, ((i % cols) * cw, (i // cols) * ch))
        os.makedirs(os.path.join(OUT, colour), exist_ok=True)
        # 256 colours: the flat cartoon colours survive, and the file is a fifth the size
        sheet = sheet.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        sheet.save(os.path.join(OUT, colour, 'atlas.png'), optimize=True)
        info['cell'] = [cw, ch]
        info['cols'] = cols
    with open(os.path.join(OUT, 'clips.json'), 'w') as fh:
        json.dump(info, fh, indent=1)
    for colour in COLOURS:
        print(colour, os.path.getsize(os.path.join(OUT, colour, 'atlas.png')) // 1024, 'KB')


if __name__ == '__main__':
    main()
