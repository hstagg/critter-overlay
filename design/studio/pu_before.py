"""Today's drawing beside the new one, from pictures already drawn: `python pu_before.py panda|unicorn OUT.png FOLDER [row ...]`.

FOLDER holds frames recorded from today's game at --zoom=3, one folder a move (panda-sit/f3.png). Both are at the same size.
"""
import importlib
import sys

from PIL import Image, ImageDraw, ImageOps

import kit_out as O

# name: caption, today's (frame, turned), the new (module, clip, second)
ROWS = {
    'panda': {
        'sit': ('sitting', (3, 0), ('clips', 'sit-rest', 0.0)), 'walk': ('walking', (5, 1), ('clips', 'walk', 0.3)), 'panda_roll': ('the roll: over it goes', (1, 0), ('clips', 'panda_roll', 1.24)),
        'panda_roll+': ('the roll: up again', (4, 1), ('clips', 'panda_roll', 1.9)), 'nap': ('asleep', (16, 1), ('clips', 'nap', 0.0)), 'stretch': ('stretching', (6, 0), ('clips', 'stretch', 1.3)),
        'groom': ('washing', (6, 0), ('clips', 'groom', 1.2)), 'yawn': ('yawning', (10, 0), ('clips', 'yawn', 1.0)), 'climb': ('climbing', (3, 0), ('play', 'climb', 0.2)), 'dance': ('dancing', (6, 0), ('play', 'dance', 0.6)),
    },
    'unicorn': {
        'sit': ('sitting', (3, 0), ('clips', 'sit-rest', 0.0)), 'walk': ('getting about: a trot now', (3, 1), ('clips', 'trot', 0.2)), 'walk+': ('and a real walk', (12, 1), ('clips', 'walk', 0.2)),
        'prance': ('the prance', (0, 1), ('play', 'prance', 0.95)), 'nap': ('asleep', (18, 0), ('clips', 'nap', 0.0)), 'stretch': ('stretching', (6, 1), ('clips', 'stretch', 1.3)),
        'yawn': ('yawning', (10, 0), ('clips', 'yawn', 1.0)), 'climb': ('climbing', (3, 0), ('play', 'climb', 0.2)), 'dance': ('dancing', (6, 0), ('play', 'dance', 0.6)), 'fly': ('flying', (6, 1), ('play', 'fly', 0.4)),
    },
}


def main(species, out, folder, names):
    rows = [(n, *ROWS[species][n]) for n in names or ROWS[species]]
    cols = min(5, len(rows))
    cw, chh, top = 370, 372, 52
    sh = Image.new('RGBA', (cols * cw, -(-len(rows) // cols) * (2 * chh + top)), O.NIGHT + (255,))
    d, f, small = ImageDraw.Draw(sh), O._font(21), O._font(15)
    for i, (n, cap, (k, flip), (mod, clip, t)) in enumerate(rows):
        x, y = (i % cols) * cw, (i // cols) * (2 * chh + top)
        a = Image.open(f'{folder}/{species}-{n.rstrip("+")}/f{k}.png').convert('RGBA')
        M = importlib.import_module(f'{species}_{mod}')
        ts = list(M.CLIPS[clip].times())
        b = O.frame_png(M, clip, min(range(len(ts)), key=lambda j: abs(ts[j] - t)), 'common', 3)
        d.text((x + 14, y + 12), cap, fill=(240, 232, 244, 255), font=f)
        for j, (im, lab) in enumerate(((ImageOps.mirror(a) if flip else a, 'today'), (b, 'new'))):
            im = im.crop(im.getbbox())
            Y = y + top + j * chh
            d.rounded_rectangle((x + 6, Y, x + cw - 6, Y + chh - 10), 12, fill=(48, 41, 60, 255) if j else (43, 36, 54, 255))
            sh.alpha_composite(im, (x + (cw - im.width) // 2, max(Y, Y + chh - 26 - im.height)))
            d.text((x + 16, Y + 6), lab, fill=(150, 140, 166, 255), font=small)
    sh.convert('RGB').save(out)
    print(out, sh.size)


if __name__ == '__main__':
    main(*sys.argv[1:4], sys.argv[4:])
