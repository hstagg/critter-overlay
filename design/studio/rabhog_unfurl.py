"""The hedgehog opening, as it is beside the one that uncurls: a sheet and a short film. python rabhog_unfurl.py OUT_FOLDER
Frames first: python kit_out.py hedgehog_clips ball-out-b ball-out ball-peek ball-rest --draw --zoom 1,3,6"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

import hedgehog_clips as M
import kit_out as O

LINE, PALE, DIM = (96, 86, 112), (240, 232, 245), (165, 155, 180)
A, B = ('A', 'as it is now', ['ball-peek', 'ball-out']), ('B', 'new: it uncurls', ['ball-peek', 'ball-out-b'])


def put(im, clip, k, x, y, z):
    """One frame with its feet on (x, y), z times real size."""
    b, q = O.recs(M, clip)[k]['box'], 0.45 * z
    im.alpha_composite(O.frame_png(M, clip, k, 'common', z), (round(x + b[0] * q), round(y - b[3] * q)))


def at(clips, t):
    for c in clips:
        clip = M.CLIPS[c]
        if t < clip.T - 1e-6 or c == clips[-1]:
            ts = clip.times()
            return c, max(i for i, u in enumerate(ts) if u <= t + 1e-6)
        t -= clip.T


def sheet(path):
    """Ten moments, one row each at three times real size, the same row at real size under it."""
    ts = [0.0, 0.2, 0.27, 0.33, 0.43, 0.53, 0.63, 0.73, 0.83, 1.2]
    w, W = 212, 212 * len(ts) + 40
    im = Image.new('RGBA', (W, 830), O.NIGHT + (255,))
    d = ImageDraw.Draw(im)
    d.text((20, 14), 'The hedgehog opening, after it has peeked out. Read each row from left to right.', fill=PALE, font=O._font(26))
    for r, (n, words, clips) in enumerate((A, B)):
        y = 70 + r * 380
        d.text((20, y), n, fill=PALE, font=O._font(52))
        d.text((70, y + 18), words, fill=PALE, font=O._font(28))
        d.line((20, y + 266, W - 20, y + 266), fill=LINE)
        d.line((20, y + 350, W - 20, y + 350), fill=LINE)
        for i, t in enumerate(ts):
            x = 20 + w * i + w // 2
            put(im, *at(clips[1:], t), x, y + 266, 3)
            put(im, *at(clips[1:], t), x, y + 350, 1)
            d.text((x - 96, y + 272), f'{t:.2f} s', fill=DIM, font=O._font(15))
        d.text((W - 88, y + 356), 'real size', fill=DIM, font=O._font(15))
    im.convert('RGB').save(path)


def film(path):
    """Both at once: as they play, twice, then the opening at a third of the speed."""
    w, h, fps = 1280, 720, 30
    whole = [(i / fps, 'as it plays') for i in range(round(3.4 * fps) + 20)]
    slow = [(1.3 + i / fps / 3, 'slowed down three times') for i in range(round(1.55 * fps * 3))]
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '1', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for t, how in whole + whole + slow + slow[-1:] * 30:
        im = Image.new('RGBA', (w, h), O.NIGHT + (255,))
        d = ImageDraw.Draw(im)
        d.line((w // 2, 20, w // 2, h - 20), fill=LINE)
        for i, (n, words, clips) in enumerate((A, B)):
            x = i * w // 2
            d.text((x + 24, 10), n, fill=PALE, font=O._font(60))
            d.text((x + 84, 34), words, fill=PALE, font=O._font(24))
            d.line((x + 30, 575, x + 610, 575), fill=LINE)
            d.line((x + 230, 695, x + 410, 695), fill=LINE)
            c, k = at(clips, t)
            put(im, c, k, x + 320, 575, 6)
            put(im, c, k, x + 320, 695, 1)
            d.text((x + 420, 676), 'real size', fill=DIM, font=O._font(16))
        d.text((24, h - 34), how, fill=DIM, font=O._font(18))
        pr.stdin.write(im.convert('RGB').tobytes())
    pr.stdin.close()
    pr.wait()


if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    sheet(os.path.join(sys.argv[1], 'hedgehog-1-opening.png'))
    film(os.path.join(sys.argv[1], 'hedgehog-1-opening.mp4'))
