"""The rabbit's moves, typed from rabbit_study.md: each clip is a function of time giving a pose (rabbit_model.py).

    python design/studio/rabbit_moves.py [clip ...]     -> out/rabbit-3d/frames/<clip>.png, a sheet of its frames
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rabhog_draw as D
import rabbit_model as M
from rabhog_rig import keys, lerp, mix, poses, sd, cd, smooth

HW = 156.0                        # a head's width, the study's unit


def P(pel, chest, head, hunch=50, pitch=0, yaw=90, face=45, ears=(12, 8, 15, 12), bend=(0, 0), fl=(0.10, 0), fr=(0.02, 0), hl=(0, 0, 0),
      hr=None, tail=20, wide=0.07, hwide=0.245, tilt=0, turned=(8, 8), **kw):
    """A pose in the study's terms: places in head widths from the hind toes at the start, x ahead and y up."""
    pel, chest, head = (np.asarray(v, float) * HW for v in (pel, chest, head))
    d = chest - pel
    hr = hl if hr is None else hr

    def hind(v, sg):                                 # the study gives the toes; the model wants the middle of the sole
        x, y, a = v
        return [x * HW - 28 * cd(a), y * HW + 28 * sd(a), sg * hwide * HW, -a]
    return M.pose(pelvis=[pel[0], pel[1], 0.0], spine=math.degrees(math.atan2(d[1], d[0])), len=float(np.hypot(*d)), hunch=hunch,
                  head=[head[0] - chest[0], head[1] - chest[1], 0.0], pitch=pitch, tilt=tilt, heading=yaw, yaw=yaw - face,
                  ear_l=dict(back=ears[0], out=ears[1], bend=8.0 + bend[0], twist=turned[0]), ear_r=dict(back=ears[2], out=ears[3], bend=8.0 + bend[1], twist=turned[1]),
                  fl=[fl[0] * HW, fl[1] * HW, -wide * HW, fl[2] if len(fl) > 2 else 0.0], fr=[fr[0] * HW, fr[1] * HW, wide * HW, fr[2] if len(fr) > 2 else 0.0],
                  hl=hind(hl, -1), hr=hind(hr, 1), tail=[tail, 0.0], **kw)


# f: pelvis, chest, hunch, head, its pitch, left ear, left paw, right paw, hind toes and foot angle, tail (rabbit_study.md 3.2)
HOP = [
    ((-.18, .27), (.14, .28), 50, (.24, .77), 0, 12, (.10, 0), (.02, 0), (0, 0, 0), 20),
    ((-.16, .25), (.14, .27), 52, (.25, .76), 0, 13, (.10, 0), (.02, 0), (0, 0, 0), 18),
    ((-.15, .24), (.15, .25), 55, (.26, .75), 1, 15, (.10, 0), (.02, 0), (0, 0, 0), 15),
    ((-.14, .24), (.18, .27), 45, (.28, .75), 3, 18, (.10, 0), (.05, .03, -25), (0, 0, 0), 15),
    ((-.11, .27), (.24, .34), 32, (.33, .77), 5, 22, (.16, .06, -35), (.18, .12, -40), (0, 0, 15), 20),
    ((-.06, .32), (.33, .42), 18, (.42, .80), 6, 28, (.30, .17, -40), (.32, .20, -30), (0, 0, 35), 30),
    ((.00, .38), (.44, .47), 5, (.53, .82), 5, 34, (.47, .23, -25), (.46, .24, -10), (0, 0, 58), 45),
    ((.08, .43), (.53, .49), -5, (.63, .83), 4, 38, (.64, .25, -5), (.60, .23, 5), (0, 0, 80), 58),
    ((.16, .46), (.62, .47), -8, (.72, .82), 1, 38, (.79, .21, 10), (.74, .14, 15), (.06, .10, 100), 60),
    ((.25, .49), (.70, .42), 8, (.80, .80), -2, 34, (.90, .11, 15), (.86, 0), (.20, .17, 75), 58),
    ((.35, .51), (.76, .36), 28, (.87, .77), -4, 26, (.94, 0), (.86, 0), (.38, .20, 48), 50),
    ((.46, .50), (.80, .32), 48, (.92, .75), -6, 16, (.94, 0), (.86, 0), (.56, .18, 20), 38),
    ((.55, .45), (.84, .30), 62, (.96, .74), -6, 6, (.94, 0), (.86, 0), (.71, .12, -5), 25),
    ((.60, .37), (.89, .30), 64, (1.00, .74), -4, 0, (.94, 0), (.86, 0), (.81, .05, -5), 12),
    ((.64, .30), (.93, .30), 58, (1.04, .75), -2, 0, (.94, 0), (.86, 0), (.84, 0, 0), 6),
    ((.65, .26), (.96, .29), 54, (1.07, .76), 0, 6, (.94, 0), (.86, 0), (.84, 0, 0), 12)]
STEP = 0.84                        # head widths a hop


def _hop_poses(face=45, yaw=90):
    out = []
    for f, (pel, ch, hu, hd, pt, el, fl, fr, hi, tl) in enumerate(HOP):
        er = HOP[f - 1][5] + 4
        tip = keys(f, [(0, 0), (4, 6), (6, 15), (9, 5), (12, -12), (15, 0)])
        tip2 = keys((f - 1) % 16, [(0, 0), (4, 6), (6, 15), (9, 5), (12, -12), (15, 0)])
        sp = keys(f, [(0, 8), (11, 8), (13, 14), (15, 11)])
        out.append(P(pel, ch, hd, hu, pt, yaw, face, (el, sp, er, sp + 2), (tip, tip2), fl, fr, hi, tail=tl))
    end = P((.66, .27), (.98, .28), (1.08, .77), 50, 0, yaw, face, (12, 8, 15, 12), (0, 0), (.94, 0), (.86, 0), (.84, 0, 0), tail=20)
    return out + [end]


def hop(t, face=45, yaw=90):
    """One hop, 0.8 s, over the ground: places are from where the hind toes began."""
    q = _hop_poses(face, yaw)
    return poses((t % 0.8) * 20, list(enumerate(q)))


CLIPS = {'hop': (hop, 0.8, 20, True)}


def sheet(name, look='common', px=0.9, cols=4, box=(-250, 282, 130, -14)):
    fn, T, fps, loop = CLIPS[name]
    n = round(T * fps) + (0 if loop else 1)
    ims = []
    for i in range(n):
        g, _ = M.build(fn(i / fps), look)
        ims.append(Image.fromarray(D.picture(g, box, px, 2)))
    w, h = ims[0].size
    s = Image.new('RGB', (cols * w, math.ceil(n / cols) * h), (243, 230, 214))
    d = ImageDraw.Draw(s)
    for i, im in enumerate(ims):
        x, y = i % cols * w, i // cols * h
        s.paste(im, (x, y), im)
        d.line([(x, y + h - 13 * px), (x + w, y + h - 13 * px)], fill=(205, 185, 165))
        d.text((x + 4, y + 4), str(i), fill=(90, 70, 60))
    out = os.path.join(D.HERE, 'out', 'rabbit-3d', 'frames')
    os.makedirs(out, exist_ok=True)
    s.save(os.path.join(out, name + '.png'))
    return ims


if __name__ == '__main__':
    for n in sys.argv[1:] or CLIPS:
        sheet(n)
