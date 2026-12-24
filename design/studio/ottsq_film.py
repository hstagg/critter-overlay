"""Films for the review packs: clips played end to end on a strip of desktop, facing either way, with the real size beside.

    python design/studio/ottsq_film.py otter_clips NAME "walk*3 sit-down sit-rest stand-up walk*2 turn <walk*3"

A < in front plays a clip mirrored, as the game does for a critter facing left.
"""
import importlib
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

import kit as K
import kit_out as KO


def shots(mod, script):
    x = y = 0.0
    for word in script.split():
        word, _, times = word.partition('*')
        flip = word.startswith('<')
        clip = word.lstrip('<')
        c, rs = mod.CLIPS[clip], KO.recs(mod, clip)
        end, sg = (c.path(c.T) if c.path else (0, 0)), -1 if flip else 1
        for _ in range(int(times or 1)):
            for k, (r, tk) in enumerate(zip(rs, c.ticks)):
                yield clip, k, r, x + sg * r['path'][0], y + r['path'][1], flip, 0 if (not c.loop and k == len(rs) - 1) else tk / 30
            x, y = x + sg * end[0], y + end[1]


def acorn(zoom):
    """A toasted acorn, as a picture and where its middle is in it."""
    s = K.Scene()
    s.group('nut', k=3)
    s.egg('nut', K.v3(0, -3, 0), (11.5, 13.5, 11.5), K.rot(0, 0, 0), part='nut', rest=((0, 0, 0), (11, 13, 11)))
    s.limb('nut', K.v3(0, -14, 0), K.v3(0, -18.5, 0), 3.5, 1.2, part='nut', rest=((0, 0, 0), 5))
    s.group('cap', k=3)
    s.egg('cap', K.v3(0, 7, 0), (13.5, 7.5, 13.5), K.rot(0, 0, 0), part='cap', rest=((0, 0, 0), (13, 7, 13)))
    s.limb('cap', K.v3(0, 13, 0), K.v3(1.5, 19, 0), 2.6, 2.2, part='cap', rest=((0, 0, 0), 6))
    g = K.solve(s)
    return K.colour(g, K.Look('#C98A4B', {'cap': '#8F5F3C'}), zoom), (-g.x0 * K.PX * zoom, g.y1 * K.PX * zoom)


HOLDS = {'nut-take': (0.30, 9), 'nut-turn': (0, 9), 'nut-nibble': (0, 9), 'nut-tuck': (0, 0.80)}      # from when to when the acorn shows


def with_acorn(mod, q, clip, k, z, look='common'):
    """The picture with an acorn between its paws, if it holds one now."""
    if clip not in HOLDS or not HOLDS[clip][0] <= mod.CLIPS[clip].times()[k] < HOLDS[clip][1]:
        return q
    r, q, (nut, at) = KO.recs(mod, clip)[k], q.copy(), acorn(z)
    (gx, gy), turn = r['grip'][:2], (12 * np.sin(k * 0.9) if clip == 'nut-turn' else 0)
    q.alpha_composite(nut.rotate(turn, Image.BICUBIC, center=at), (round((gx - r['box'][0]) * K.PX * z - at[0]), round((r['box'][3] - gy) * K.PX * z - at[1])))
    q.alpha_composite(Image.open(KO.out_dir(mod, 'frames', look, clip, f'x{z}') + f'/{k:03d}-over.png').convert('RGBA'))
    return q


def film(mod, name, script, look='common', zoom=3, size=(960, 540), fps=60):
    path = KO.out_dir(mod, 'film') + f'/{name}.mp4'
    ground, s = size[1] - 74, K.PX * zoom
    f, small = KO._font(17), KO._font(13)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{size[0]}x{size[1]}', '-r', str(fps), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '2', '-crf', '17', '-pix_fmt', 'yuv420p', path]
    with KO.gate():
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        t, shown, cam, pics = 0.0, 0, None, {}
        for clip, k, r, px, py, flip, dur in shots(mod, script):
            t += dur
            want = round(t * fps)
            cam = px if cam is None else cam + (px - cam) * (0.12 if abs(px - cam) < 120 else 0.3)
            if want <= shown:
                continue
            im = Image.new('RGBA', size, (39, 33, 48, 255))
            d = ImageDraw.Draw(im)
            d.rectangle((0, ground, size[0], size[1]), fill=(52, 44, 66, 255))          # the taskbar it walks along
            for m in range(-2, 14):
                gx = size[0] / 2 + ((m * 130 - cam) % 1690 - 260) * s
                d.rounded_rectangle((gx, ground + 20, gx + 34, ground + 54), 8, fill=(74, 63, 94, 255))
            for z in (zoom, 1):
                q = pics.get((clip, k, z))
                if q is None:
                    p = KO.out_dir(mod, 'frames', look, clip, f'x{z}') + f'/{k:03d}.png'
                    q = Image.open(p).convert('RGBA') if os.path.exists(p) else KO.frame_png(mod, clip, k, look, zoom).resize([max(1, round(v / zoom)) for v in KO.frame_png(mod, clip, k, look, zoom).size], Image.LANCZOS)
                    q = with_acorn(mod, q, clip, k, z)
                    pics[(clip, k, z)] = q
                sz = K.PX * z
                left = -r['box'][2] if flip else r['box'][0]
                q = q.transpose(Image.FLIP_LEFT_RIGHT) if flip else q
                cx, gy = (size[0] / 2 + (px - cam) * sz, ground + 3) if z == zoom else (size[0] - 90, 130)
                X, Y = round(cx + left * sz), round(gy - (r['box'][3] + py) * sz)
                if X < size[0] and X + q.width > 0:
                    im.alpha_composite(q, (max(0, X), max(0, Y)), (max(0, -X), max(0, -Y)))
            d.text((14, 10), f'{clip}  {k}', fill=(170, 158, 188, 255), font=f)
            d.text((size[0] - 128, 138), 'real size', fill=(130, 120, 146, 255), font=small)
            raw = im.convert('RGB').tobytes()
            for _ in range(want - shown):
                pr.stdin.write(raw)
            shown = want
        pr.stdin.close()
        pr.wait()
    return path


if __name__ == '__main__':
    print(film(importlib.import_module(sys.argv[1]), sys.argv[2], sys.argv[3], *(sys.argv[4:5])))
