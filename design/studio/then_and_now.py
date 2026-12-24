"""Today's drawing and the new one in one film, the same size, one above the other.

    python then_and_now.py OUT.mp4 CLIPS_MODULE clip[,clip...] FOLDER_OF_TODAYS_FRAMES FPS FIRST LAST

Today's frames are f0.png, f1.png ... recorded from the game at zoom 3 (720 square, feet line at 525)."""
import importlib
import subprocess
import sys

from PIL import Image, ImageDraw

import kit_out as O
import kit_stage as S

W, H, FEET = 960, 400, 525


def main(out, mod, clips, folder, fps, first, last):
    m = importlib.import_module(mod)
    a = S.Actor(m, clips.split(','))
    old = [Image.open(f'{folder}/f{i}.png').convert('RGBA') for i in range(int(first), int(last) + 1)]
    n = max(len(a.ticks), round(len(old) * O.TICK / float(fps))) + 12
    mid = (min(q[4] for q in a.ticks) + max(q[4] for q in a.ticks)) / 2
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{2 * H}', '-r', str(O.TICK), '-i', '-', '-c:v', 'libx264', '-threads', '2',
           '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    f = O._font(22)
    with O.gate():
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(n):
            im = Image.new('RGBA', (W, 2 * H), O.NIGHT + (255,))
            d = ImageDraw.Draw(im)
            for g, t in ((0, 'Today'), (H, 'New')):
                d.line((0, g + H - 40, W, g + H - 40), fill=(96, 86, 112, 255))
                d.text((18, g + 12), t, fill=(240, 232, 244, 255), font=f)
            o = old[min(int(i * float(fps) / O.TICK), len(old) - 1)]
            S.lay(im, o, W / 2 - o.width / 2, H - 40 - FEET)
            _, c, k, r, x, y, face = a.at(i)
            p, X, Y = S.picture(O.frame_png(m, c, k, a.look, 3), r, x - mid, y, face, 3, r['px'] * 3)
            S.lay(im, p, W / 2 + X, 2 * H - 40 - Y)
            pr.stdin.write(im.convert('RGB').tobytes())
        pr.stdin.close()
        pr.wait()


if __name__ == '__main__':
    main(*sys.argv[1:])
