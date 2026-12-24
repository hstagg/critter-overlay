"""The kitten's sheets for review, drawn at full quality into out/kitten: `python kitten_pack.py [turn versions golden sizes]`.

`golden` wants today's frames (GOLD_THEN, one folder a move); the others need nothing but the scripts. `sizes` counts the frames drawn."""
import importlib
import os
import sys

from PIL import Image, ImageDraw

import kit as K
import kit_out as O
import kitten_clips as C
import kitten_longhair as L
import kitten_model as M
from kitten_poses import NAP, SIT, STAND

OUT, THEN = 'out/kitten/', os.environ.get('GOLD_THEN', '')


def still(mod, pose, look='common', zoom=3):
    with O.gate(quiet=True):
        g = K.solve(mod.model(pose))
        im = K.colour(g, mod.LOOKS[look], zoom)
    return im, g


def grid(rows, name, cell=(268, 292), heads=()):
    """rows of (label, [(picture, solved or None)]): every one on the ground line, centred on its own origin where it has one."""
    top, left = (34 if heads else 8), 118
    w, h = cell
    sh = Image.new('RGBA', (left + w * max(len(r) for _, r in rows), top + h * len(rows)), O.NIGHT + (255,))
    d, f, k = ImageDraw.Draw(sh), O._font(17), K.PX * 3
    for i, t in enumerate(heads):
        d.text((left + i * w + 12, 8), t, fill=(200, 190, 214, 255), font=f)
    for j, (lab, ims) in enumerate(rows):
        gy = top + j * h + h - 24
        d.line((left, gy, sh.width, gy), fill=(78, 68, 94, 255))
        d.text((12, gy - h // 2), lab, fill=(240, 232, 244, 255), font=f)
        for i, (im, g) in enumerate(ims):
            x, y = left + i * w + (w - im.width) // 2, gy - im.height
            if g:
                y = round(gy - g.y1 * k)
            sh.alpha_composite(im, (max(0, x), max(0, y)))
    sh.convert('RGB').save(OUT + name)
    print(OUT + name, sh.size, flush=True)


def turn():
    rows = [(n, [still(M, dict(p, yaw=float(a), hyaw=float(a))) for a in range(0, 360, 45)]) for n, p in (('Sitting', SIT), ('Standing', STAND))]
    grid(rows, 'turn.png', heads=['front', '', 'side', '', 'back', '', 'side', ''])


def versions():
    poses = [SIT, STAND, C.CLIPS['hunt'].pose(2.92), NAP, dict(STAND, yaw=150.0, hyaw=165.0)]
    rows = [(n.replace('_', ' ').replace('common', 'ginger').capitalize(), [still(M, p, n) for p in poses]) for n in M.LOOKS]
    rows.append(('Longhair', [still(L, p) for p in poses]))
    grid(rows, 'versions.png', (330, 292))


def golden():
    rows = []
    for v in ('glitter', 'lynx', 'royal'):
        m = importlib.import_module('golden_' + v)
        old = [Image.open(f'{THEN}/golden_kitten{v}-{a}/f{k}.png').convert('RGBA') for a, k in (('sit', 2), ('walk', 3))]
        new = [still(m, p) for p in (SIT, C.CLIPS['walk'].pose(0.13), C.CLIPS['hunt'].pose(1.9), C.CLIPS['hunt'].pose(2.92))]
        rows.append((v.capitalize(), [(im.crop(im.getbbox()), None) for im in old] + new))
    grid(rows, 'golden.png', (372, 292), ['today', 'today', 'new', 'new', 'new: the crouch', 'new: the spring'])


def sizes():
    """Frames in each clip, and what the pictures weigh at real size and three times it."""
    for mod in ('kitten_clips', 'kitten_scenes'):
        m = importlib.import_module(mod)
        n, by = 0, {1: 0, 3: 0}
        for c in m.CLIPS:
            n += m.CLIPS[c].n
            for z in by:
                by[z] += sum(os.path.getsize(f'{OUT}frames/common/{c}/x{z}/{k:03d}.png') for k in range(m.CLIPS[c].n))
        print(f'{mod}: {len(m.CLIPS)} clips, {n} frames, {by[1] / 1e6:.1f} MB at real size, {by[3] / 1e6:.1f} MB at three times')


if __name__ == '__main__':
    for a in sys.argv[1:] or ('turn', 'versions', 'golden', 'sizes'):
        globals()[a]()
