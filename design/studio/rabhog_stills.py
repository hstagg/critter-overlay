"""Stills on one sheet, for the rabbit and the hedgehog:

    python design/studio/rabhog_stills.py MODULE OUT.png POSE[/LOOK][@TURN] ...      a pose by name, or CLIP:SECONDS, turned round by TURN degrees

    --quick  a quarter of the pixels    --zoom 1|2|3    --cols N    --paper  a light ground"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if '--quick' in sys.argv:
    os.environ['KIT_MASTER'] = '1.35'
import kit as K
import kit_out as O
from PIL import Image, ImageDraw


def one(mod, spec, zoom):
    name, _, turn = spec.partition('@')
    name, _, look = name.partition('/')
    p = dict(mod.CLIPS[name.split(':')[0]].pose(float(name.split(':')[1])) if ':' in name else mod.POSES[name])
    if turn:
        p.update(yaw=p['yaw'] + float(turn), hyaw=p['hyaw'] + float(turn))
    g = K.solve(mod.model(p))
    return g, K.colour(g, mod.LOOKS[look or 'common'], zoom)


def sheet(mod, specs, zoom=3, cols=4, bg=O.NIGHT, label=True):
    with O.gate():
        got = [one(mod, s, zoom) for s in specs]
    k = K.PX * zoom
    lo, hi = min(g.x0 for g, _ in got) - 6, max(g.x0 + g.w / K.MASTER for g, _ in got) + 6
    dn, up = min(min(g.y1 - g.h / K.MASTER for g, _ in got), -10) - 4, max(g.y1 for g, _ in got) + 6
    w, h = int((hi - lo) * k), int((up - dn) * k)
    sh = Image.new('RGBA', (w * cols, h * -(-len(got) // cols)), bg + (255,))
    d = ImageDraw.Draw(sh)
    for i, (g, im) in enumerate(got):
        x, y = i % cols * w, i // cols * h
        sh.alpha_composite(im, (x + round((g.x0 - lo) * k), y + round((up - g.y1) * k)))
        if label:
            d.text((x + 6, y + 4), specs[i], fill=(150, 140, 165, 255), font=O._font(13))
    return sh


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda n, v: a.pop(a.index(n) + 1) if n in a else v
    zoom, cols = int(opt('--zoom', 3)), int(opt('--cols', 4))
    bg = O.PAPER if '--paper' in a else O.NIGHT
    a = [q for q in a if not q.startswith('--')]
    sheet(importlib.import_module(a[0]), a[2:], zoom, cols, bg).convert('RGB').save(a[1])
