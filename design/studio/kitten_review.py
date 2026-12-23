"""The kitten's review sheets for the developer (docs/release-3.7-plan.md, section 5, step 7).

    python design/studio/kitten_review.py technique     # the drawing-technique trial: out/kitten/technique.png
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image

import kit
import kitten_model as K

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', 'kitten')
OLD = os.path.join(OUT, 'frames', 'old')


def old_still(pose='sit', version='', species='kitten', scale=1.0):
    """Today's kitten, stacked from its parts as the game stacks them, front on (sit) or walking (walk)."""
    def inner(n):
        for d in ([os.path.join(K.ART, species, version)] if version else []) + [os.path.join(K.ART, species),
                                                                                 os.path.join(K.ART, 'kitten')]:
            f = os.path.join(d, n + '.svg')
            if os.path.exists(f):
                s = open(f, encoding='utf-8').read()
                return s[s.index('>') + 1:s.rindex('</svg>')]
        return ''

    def g(n, tx=0, ty=0):
        return f'<g transform="translate({tx} {ty})">{inner(n)}</g>'
    if pose == 'sit':
        body = (g('tail') + g('body') + g('foot-l') + g('foot-r') + g('paws') + g('ear-l') + g('ear-r') + g('head')
                + g('eyes'))
    else:
        body = (g('tail', 30, -30) + g('leg-front-far', 16) + g('leg-back-far', 96) + g('walk-body') + g('leg-front', -2)
                + g('leg-back', 78) + g('ear-l', -38, 8) + g('ear-r', -38, 8) + g('head', -38, 8) + g('eyes', -38, 8))
    w, h = round(300 * scale), round(280 * scale)
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 280" width="{w}" height="{h}">{body}</svg>')
    return Image.open(kit.svg_png(doc)).convert('RGBA')


def separate(m):
    """The same solids drawn the dragon's way: each on its own, no melting, a line wherever two meet."""
    for s in m.solids:
        s.group = s.name
    m.blend = {}
    m.faces = [(n, 'head', c, M, r, e, t) for n, g, c, M, r, e, t in m.faces]
    return m


def technique():
    px = 1.0
    rows = []
    for pose, yaw in ((K.SIT, 0), (K.SIT, 40), (K.STAND, 55)):
        cam = kit.Camera(yaw=yaw, pitch=10, px=px, w=300, h=280, at=(0, 128, 0))
        new, _ = kit.draw(K.build(pose), cam, K.palette('common'), faces=K.faces_for('common'))
        sep, _ = kit.draw(separate(K.build(pose)), cam, K.palette('common'), faces=K.faces_for('common'))
        rows.append((new, sep))
    old_s = old_still('sit', scale=0.88)
    old_w = old_still('walk', scale=0.88)
    big = kit.beside([(old_s, rows[0][0], rows[0][1]), (old_s, rows[1][0], rows[1][1]), (old_w, rows[2][0], rows[2][1])],
                     ['today (parts)', 'soft solids (this kit)', 'each solid on its own (the dragon\'s way)'])
    small = kit.beside([(kit.real(old_s, 0.88), kit.real(r[0], px), kit.real(r[1], px)) for r in rows],
                       ['today', 'kit', 'separate'])
    out = Image.new('RGBA', (big.width + small.width + 20, max(big.height, small.height)), kit.BOARD)
    out.alpha_composite(big, (0, 0))
    out.alpha_composite(small, (big.width + 20, 0))
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, 'technique.png'))
    print(os.path.join(OUT, 'technique.png'))


if __name__ == '__main__':
    {'technique': technique}[sys.argv[1]]()
