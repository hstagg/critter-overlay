"""The clothes proof: a woolly hat, round glasses and a scarf on the kitten, through whole clips (kit_wear.py says how).

    python design/studio/kitten_wear.py clip:every ...      # a sheet of each, out/kitten/wear.png (the clips' frames must be drawn)
"""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

import kit as K
import kit_out as O
import kitten_clips as M
from kit import rot, v3
from kit_wear import Wardrobe
from kitten_model import SKULL

BLUE, DARK, WHITE, RED = '#7FB3E8', '#5E95CF', '#F3F7FC', '#E4606A'


def bare_head(s, R):
    """The skull and ears, only to be in the way."""
    H = v3(0, 0, 0)
    s.group('head', k=12)
    s.egg('head', *K.skull(H, R, SKULL), R, part='skull', rest=((0, 0, 0), SKULL))
    for sd in (1, -1):
        g = 'ear%d' % sd
        s.group(g, k=5)
        E = R @ rot(0, 0, sd * 15) @ rot(sd * 16, 0)
        a = R @ v3(sd * 52, 41, -6)
        s.limb(g, a, a + E @ v3(0, 25, 0), 28.5, 19.5, flat=0.55, near=E @ v3(0, 0, 1), part='ear', rest=((0, 0, 0), 25))
        s.limb(g, a + E @ v3(0, 25, 0), a + E @ v3(sd * -1, 45.5, 0), 19.5, 8.8, flat=0.55, near=E @ v3(0, 0, 1), part='ear', rest=((0, 25, 0), 21))


def beanie(R):
    s = K.Scene()
    bare_head(s, R)
    s.group('hat', k=3)
    s.egg('hat', R @ v3(0, 40, -4), v3(50, 46, 50), R, part='hat', rest=((0, 0, 0), (50, 46, 50)))
    s.group('bob', k=2)
    s.egg('bob', R @ v3(0, 92, -4), v3(13, 13, 13), R, part='bob', rest=((0, 0, 0), (13, 13, 13)))
    s.group('brim', k=4)
    ring = [R @ v3(52 * math.cos(a), 56 - 4 * math.sin(a), 52 * math.sin(a) - 4) for a in np.linspace(0, 2 * math.pi, 37)]
    for i, (a, b) in enumerate(zip(ring, ring[1:])):
        s.limb('brim', a, b, 10, 10, part='brim', rest=((i * 9.0, 0, 0), 9))
    return s, ['hat', 'bob', 'brim']


def scarf(R):
    s = K.Scene()
    s.group('chest', k=6)
    s.egg('chest', R @ v3(0, -26, 4), v3(35, 30, 32), R, part='chest', rest=((0, 0, 0), (35, 30, 32)))
    s.group('scarf', k=4)
    ring = [R @ v3(38 * math.cos(a), -11 - 5 * math.sin(a), 36 * math.sin(a) + 5) for a in np.linspace(0, 2 * math.pi, 31)]
    for i, (a, b) in enumerate(zip(ring, ring[1:])):
        s.limb('scarf', a, b, 12.5, 12.5, part='scarf', rest=((i * 7.0, 0, 0), 7))
    s.group('end', k=3)
    s.limb('end', R @ v3(-18, -14, 42), R @ v3(-25, -36, 36), 9.5, 11, flat=0.55, near=R @ v3(0, 0, 1), part='end', rest=((0, 0, 0), 32))
    return s, ['scarf', 'end']


def glasses(D, sh, r, px, s):
    size, tilt = r['head'][3] / 90, r['head'][6]
    big = Image.new('RGBA', (sh.width * 3, sh.height * 3))
    d = D.Draw(big)
    w = max(2, round(4.2 * s * 3))
    c = K.rgb('#5B3A8C').astype(int)
    ink = (*c, 255)
    eyes = r.get('eyes', {})
    P = {k: (px(e[0], e[1]), e[3]) for k, e in eyes.items()}
    a = math.radians(tilt)
    rx, ry = 25 * size * s * 3, 25 * size * s * 3
    for k, ((x, y), wide) in P.items():
        pts = []
        for q in np.linspace(0, 2 * math.pi, 48):
            u, v = rx * (0.25 + 0.75 * min(1, wide)) * math.cos(q), ry * math.sin(q)
            pts.append((x * 3 + u * math.cos(a) - v * math.sin(a), y * 3 + u * math.sin(a) + v * math.cos(a)))
        d.polygon(pts, fill=(255, 255, 255, 46))
        d.line(pts + pts[:2], fill=ink, width=w, joint='curve')
    if len(P) == 2:
        (l, wl), (q, wr) = P['l'], P['r']
        u = lambda w_: rx * (0.25 + 0.75 * min(1, w_))
        ca, sa = math.cos(a), math.sin(a)
        p0, p1 = (l[0] * 3 + u(wl) * ca, l[1] * 3 + u(wl) * sa), (q[0] * 3 - u(wr) * ca, q[1] * 3 - u(wr) * sa)
        if p1[0] > p0[0]:
            m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - 4 * s * 3)
            d.line([p0, m, p1], fill=ink, width=w, joint='curve')
    sh.alpha_composite(big.resize(sh.size, Image.LANCZOS))


KNIT = lambda q: np.abs(((np.degrees(np.arctan2(q[:, 0], q[:, 2])) + 15) % 30) - 15) < 2.2
HAT = K.Look(BLUE, {'brim': WHITE, 'bob': WHITE}, [(DARK, ('hat',), KNIT)])
SCARF = K.Look(RED, {}, [('#F6C9A8', ('end',), lambda q: (q[:, 1] > 16) & (q[:, 1] < 24)), ('#F6C9A8', ('scarf',), lambda q: (np.floor(q[:, 0] / 30) % 2 == 0) & ((q[:, 0] % 30) < 9))])
ITEMS = dict(hat=dict(kind='head', scene=beanie, look=HAT, anchor=(0, 72, 0)), scarf=dict(kind='neck', scene=scarf, look=SCARF, anchor=(0, 0, 0), tall=0.80),
             glasses=dict(kind='face', draw=glasses))


def dressed(wd, clip, k, rs, box, zoom=3, wear=('scarf', 'glasses', 'hat'), look='common', mod=M):
    s = K.PX * zoom
    sh = Image.new('RGBA', (int((box[2] - box[0]) * s), int((box[3] - box[1]) * s)))
    O.paste(sh, O.frame_png(mod, clip, k, look, zoom), rs[k], box, zoom)
    for w in wear:
        wd.lay(w, sh, rs[k], box, zoom)
    try:
        over = Image.open(O.out_dir(mod, 'frames', look, clip, f'x{zoom}') + f'/{k:03d}-over.png').convert('RGBA')
        O.paste(sh, over, rs[k], box, zoom)
    except OSError:
        pass
    return sh


def main():
    wd, rows = Wardrobe(ITEMS), []
    for a in sys.argv[1:]:
        clip, every = (a.split(':') + ['1'])[:2]
        rs = O.recs(M, clip)
        b = O.view(rs, 3)
        box = (b[0] - 6, b[1], b[2] + 6, b[3] + 40)
        with O.gate(quiet=True):
            ims = [dressed(wd, clip, k, rs, box) for k in range(0, len(rs), int(every))]
        cols = max(1, 2400 // ims[0].width)
        for i in range(0, len(ims), cols):
            row = Image.new('RGBA', (cols * ims[0].width, ims[0].height), O.NIGHT + (255,))
            for j, im in enumerate(ims[i:i + cols]):
                row.alpha_composite(im, (j * im.width, 0))
            rows.append(row)
    sh = Image.new('RGBA', (max(r.width for r in rows), sum(r.height for r in rows)), O.NIGHT + (255,))
    y = 0
    for r in rows:
        sh.alpha_composite(r, (0, y))
        y += r.height
    sh.save(O.out_dir(M) + '/wear.png')
    print(sh.size, len(wd.views), 'views')


if __name__ == '__main__':
    main()
