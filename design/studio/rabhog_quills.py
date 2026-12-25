"""Trials of the hedgehog's quills, side by side with today's: the shut ball curling, turning, rolling and opening.

    python design/studio/rabhog_quills.py draw LOOK        one look: now, a, b or c (STYLE in hedgehog_model.py), a process each
    python design/studio/rabhog_quills.py size             how steady each ball looks as it rolls
    python design/studio/rabhog_quills.py film [LOOKS]     all of them, or those named, at once, three times real size, and at real size underneath

What was taken from where (ideas only, no code):
  quills fixed to the animal, in rows, and drawn mostly round the edge     Kowalski and others 1999, Markosian and others 2000 ("graftals")
  two flat tones of brown, few and shallow points                          a vector-drawing tutorial of a hedgehog
  the light stays put and only the markings roll                           how pixel artists draw a rolling ball
  brow first, then round, and the edge drawn in like a purse               how the muscles of a real one work"""
import os
import pickle
import sys

LOOKS = dict(now='today', a='new: rows of quills, pale tips', b='B: pale tips round the edge', c='C: two browns')
if len(sys.argv) > 2 and sys.argv[1] == 'draw':
    os.environ['HOG'] = '' if sys.argv[2] == 'now' else sys.argv[2]

import numpy as np
from PIL import Image, ImageDraw

import hedgehog_clips as M
import kit as K
import kit_out as O

SHOW = ['ball-in', 'ball-rest', 'ball-peek', 'ball-out', 'stand-up', 'turn', 'land-ball', 'ball-peek', 'ball-out', 'celebrate']
FPS = 30


def keep(look):
    return os.path.join(O.out_dir(M, 'quills'), look + '.pickle')


def draw(look):
    got = {}
    with O.gate():
        for name in dict.fromkeys(SHOW):
            c = M.CLIPS[name]
            for i, t in enumerate(c.times()):
                g = K.solve(M.model(c.pose(t)))
                got[name, i] = (g.x0, g.y1, {z: K.colour(g, M.LOOKS['common'], z) for z in (1, 3)}, c.path(t) if c.path else (0.0, 0.0))
    with open(keep(look), 'wb') as f:
        pickle.dump(got, f)


def load(look):
    with open(keep(look), 'rb') as f:
        return pickle.load(f)


def size():
    """The ball while it is in the air or rolling: how wide and how tall it is seen, and how much of the screen it covers (as a width)."""
    for look in LOOKS:
        if not os.path.exists(keep(look)):
            continue
        got, rows = load(look), []
        for (name, i), v in sorted(got.items()):
            if name == 'land-ball':
                m = np.asarray(v[2][3])[:, :, 3] > 127
                ys, xs = np.nonzero(m)
                rows.append((np.ptp(xs) + 1, np.ptp(ys) + 1, 2 * np.sqrt(m.sum() / np.pi)))
        r = np.array(rows) / 3
        print(f'{look:4s} width {r[:, 0].min():.1f}-{r[:, 0].max():.1f}   height {r[:, 1].min():.1f}-{r[:, 1].max():.1f}   covers {r[:, 2].min():.1f}-{r[:, 2].max():.1f} px,'
              f' biggest step {np.abs(np.diff(r[:, 2])).max():.2f}')


def film(looks):
    import subprocess
    W, H, B = 270, 270, 110
    path = os.path.join(O.out_dir(M, 'film'), 'quills-%s.mp4' % '-'.join(looks))
    data = {q: load(q) for q in looks}
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * len(looks)}x{H + B}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    n = 0
    for name in SHOW:
        c = M.CLIPS[name]
        ends = np.cumsum([k / O.TICK for k in c.ticks])
        for f in range(int(round(min(c.T, 1.2 if name == 'ball-rest' else 9) * FPS))):
            i = min(int(np.searchsorted(ends, f / FPS + 1e-6, side='right')), c.n - 1)
            im = Image.new('RGBA', (W * len(looks), H + B), O.NIGHT + (255,))
            d = ImageDraw.Draw(im)
            for j, q in enumerate(looks):
                x0, y1, pics, (px, py) = data[q][name, i]
                for z, ground in ((3, H - 24), (1, H + B - 22)):
                    k = K.PX * z
                    im.alpha_composite(pics[z], (int(round((j + 0.5) * W + x0 * k)), int(round(ground - (y1 + py) * k))))
                d.text((j * W + 10, 8), LOOKS[q], fill=(235, 226, 240, 255), font=O._font(15))
            pr.stdin.write(im.convert('RGB').tobytes())
            n += 1
    pr.stdin.close()
    pr.wait()
    print(path, n / FPS)


if __name__ == '__main__':
    dict(draw=lambda: draw(sys.argv[2]), size=size, film=lambda: film(sys.argv[2:] or list(LOOKS)))[sys.argv[1]]()
