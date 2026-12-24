"""Today's drawing beside the new one, move by move, at the same size: `python before_after.py OUT.png FOLDER [real]`.

FOLDER holds frames recorded from today's game at --zoom=3, one folder a move (kitten-sit/f3.png). `real` makes the sheet at the
size on the desktop. The new ones are drawn here at full quality; today's is turned to face the same way.
"""
import importlib
import sys

from PIL import Image, ImageDraw, ImageOps

import kit as K
import kit_out as O
import kitten_clips as C

# caption, today's (folder, frame, turned), the new (clip, seconds or None for a pose)
ROWS = [
    ('sitting', ('kitten-sit', 3, 0), ('sit-rest', 0.0)), ('walking', ('kitten-walk', 5, 0), ('walk', 0.1)), ('the hunt: crouched', ('kitten-hunt', 8, 0), ('hunt', 1.9)),
    ('the hunt: the spring', ('kitten-hunt', 18, 0), ('hunt', 2.72)), ('stretching', ('kitten-stretch', 1, 0), ('stretch', 0.8)), ('washing', ('kitten-groom', 1, 0), ('groom', 0.9)),
    ('scratching', ('kitten-scratch', 0, 0), ('scratch', 0.9)), ('asleep', ('kitten-nap', 11, 0), ('nap', 0.0)), ('chasing its tail', ('kitten-chase_tail', 1, 0), ('chase_tail', 1.0)),
    ('climbing', ('kitten-climb', 3, 0), ('climb', 0.2)),
]


def main(out, folder, real=False, cols=5):
    z = 3
    cw, chh, top = 360, 290, 56
    n = -(-len(ROWS) // cols)
    sh = Image.new('RGBA', (cols * cw, n * (2 * chh + top)), O.NIGHT + (255,))
    d, f, small = ImageDraw.Draw(sh), O._font(22), O._font(15)
    for i, (cap, (old, k, flip), (clip, t)) in enumerate(ROWS):
        x, y = (i % cols) * cw, (i // cols) * (2 * chh + top)
        a = Image.open(f'{folder}/{old}/f{k}.png').convert('RGBA')
        a = a.crop(a.getbbox())
        with O.gate(quiet=True):
            g = K.solve(C.model(C.CLIPS[clip].pose(t)))
        b = K.colour(g, C.LOOKS['common'], z)
        d.text((x + 14, y + 10), cap, fill=(240, 232, 244, 255), font=f)
        for j, (im, lab) in enumerate(((ImageOps.mirror(a) if flip else a, 'today'), (b, 'new'))):
            im = im.crop(im.getbbox())
            Y = y + top + j * chh
            d.rounded_rectangle((x + 6, Y, x + cw - 6, Y + chh - 10), 12, fill=(48, 41, 60, 255) if j else (43, 36, 54, 255))
            sh.alpha_composite(im, (x + (cw - im.width) // 2, Y + chh - 30 - im.height if clip != 'climb' else Y + (chh - im.height) // 2))
            d.text((x + 16, Y + 6), lab, fill=(150, 140, 166, 255), font=small)
    if real:
        sh = sh.resize((sh.width // z, sh.height // z), Image.LANCZOS)
    sh.convert('RGB').save(out)
    print(out, sh.size)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], 'real' in sys.argv)
