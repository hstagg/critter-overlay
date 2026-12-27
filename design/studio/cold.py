"""Sheets for a cold read: moves by number only, in a shuffled order, so a stranger has nothing but the pictures.

    python design/studio/cold.py duckling|turtle      -> out/<species>/frames/cold/<sheet>.png, and key.txt beside them (not for the reader)
"""
import importlib
import os
import random
import sys

from PIL import Image, ImageDraw

import kit_out as O

MOVES = dict(
    duckling=['preen', 'groom', 'stretch', 'scratch', 'shake_off', 'peck_ground', 'hello', 'celebrate', 'dance', 'tickle', 'held', 'thrown', 'landing', 'dizzy', 'sneeze', 'yawn',
              'loaf_to_nap', 'take_off', 'fly', 'climb', 'listen', 'splash_play-b', 'nap_to_sit', 'walk_towards'],
    turtle=['tuck_in', 'peek_slow', 'peek_eye', 'peek_false', 'sit_to_nap', 'nap_to_sit', 'stretch', 'yawn', 'sneeze', 'shake_off', 'tickle', 'tickle_out', 'hello', 'dance', 'held', 'slide_stop', 'dizzy',
            'fly', 'celebrate', 'climb', 'climb_slip', 'landing', 'perch_enjoy', 'sit_and_look'])


def strip(m, clip, n=12, k=0.62):
    c, rs, look = m.CLIPS[clip], O.recs(m, clip), list(m.LOOKS)[0]
    ks = sorted({round(i * (len(rs) - 1) / (n - 1)) for i in range(n)})
    b, s = O.view(rs, 3, moving=True), rs[0]['px'] * 3
    w, h = int((b[2] - b[0]) * s * k), int((b[3] - b[1]) * s * k)
    sh = Image.new('RGBA', (w * len(ks), h), O.NIGHT + (255,))
    ImageDraw.Draw(sh).line((0, b[3] * s * k, sh.width, b[3] * s * k), fill=(96, 86, 112, 255))
    for i, q in enumerate(ks):
        im = O.frame_png(m, clip, q, look, 3)
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        r = rs[q]
        sh.alpha_composite(im, (max(0, round(i * w + (r['box'][0] + r['path'][0] - b[0]) * s * k)), max(0, round((b[3] - r['box'][3] - r['path'][1]) * s * k))))
    return sh, c.T / (n if c.loop else n - 1)


def main(sp):
    m = importlib.import_module(sp + '_clips')
    names = MOVES[sp][:]
    random.Random(7).shuffle(names)
    out = O.out_dir(m, 'frames') + '/cold'
    os.makedirs(out, exist_ok=True)
    f = O._font(20)
    with open(out + '/key.txt', 'w') as fh:
        fh.write('\n'.join(f'{i + 1} {n}' for i, n in enumerate(names)))
    for a in range(0, len(names), 6):
        rows = [(i + 1, *strip(m, names[i])) for i in range(a, min(a + 6, len(names)))]
        sh = Image.new('RGB', (max(r[1].width for r in rows), sum(r[1].height + 30 for r in rows)), O.NIGHT)
        d, y = ImageDraw.Draw(sh), 0
        for i, im, gap in rows:
            d.text((8, y + 4), f'Move {i}     (one picture every {gap:.2f} s)', fill=(240, 232, 244), font=f)
            sh.paste(im.convert('RGB'), (0, y + 30))
            y += im.height + 30
        sh.save(f'{out}/{a // 6 + 1}.png')
        print(sh.size)


if __name__ == '__main__':
    main(sys.argv[1])
