"""The study's turnaround sheets: today's drawing, then the solid from eight directions, sitting and walking.

    python design/studio/otter_turnaround.py otter|squirrel BEFORE_DIR
BEFORE_DIR holds sit.png and walk.png, today's drawing cut out at two times real size.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw

if __name__ == '__main__':
    from otter_solid import run
    which, before = sys.argv[1:3]
    M = __import__(which + '_model')
    B, CELL = (-172, -16, 172, 250), (344, 266)
    jobs = [(p, dict(turn=k * 45, ss=2, box=B)) for p in (M.SIT, M.WALK) for k in range(8)]
    ims = run(M._one, jobs, 2)
    W, top = CELL[0], 24
    sheet = Image.new('RGBA', (W * 9, (CELL[1] + top) * 2), (243, 230, 214, 255))
    d = ImageDraw.Draw(sheet)
    for j, name in enumerate(('sit', 'walk')):
        y = j * (CELL[1] + top)
        old = Image.open(os.path.join(before, name + '.png')).convert('RGBA')
        sheet.alpha_composite(old, ((W - old.width) // 2, y + top + CELL[1] - 16 - old.height))
        d.text((8, y + 6), 'today, ' + name, fill=(80, 60, 50, 255))
        for k in range(8):
            sheet.alpha_composite(ims[j * 8 + k], ((k + 1) * W, y + top))
            d.text(((k + 1) * W + 8, y + 6), '%d degrees' % (k * 45), fill=(80, 60, 50, 255))
        d.line([(W, y + 4), (W, y + CELL[1] + top - 4)], fill=(190, 165, 145, 255), width=2)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', which + '-solid')
    os.makedirs(out, exist_ok=True)
    sheet.convert('RGB').save(os.path.join(out, 'turnaround.png'))
