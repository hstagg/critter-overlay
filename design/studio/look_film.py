"""Frames of films on one sheet, to look at: python design/studio/look_film.py OUT.png every=0.2 [from=0] [to=99] [w=480] [cols=5] [cut=1] film.mp4 ...
Every `every` seconds, several films under each other. cut: only the middle of the ground, no titles.
Goes through the gate, as ffmpeg is a heavy step."""
import subprocess
import sys

from PIL import Image

import kit_out as O


def main():
    out, films, o = sys.argv[1], [], dict(every=0.2, w=480, cols=5, cut=0)
    o.update({'from': 0.0, 'to': 99.0})
    for a in sys.argv[2:]:
        k, _, v = a.partition('=')
        o[k] = float(v) if v else films.append(a) or o.get(k)
    w, rows = int(o['w']), []
    h = w * 9 // 16
    for f in films:
        with O.gate(quiet=True):
            raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(o['from']), '-to', str(o['to']), '-i', f, '-vf', f"fps={1 / o['every']},scale={w}:{h}",
                                  '-threads', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        ims = [Image.frombytes('RGB', (w, h), raw[i:i + w * h * 3]) for i in range(0, len(raw) - w * h * 3 + 1, w * h * 3)]
        if o['cut']:
            ims = [im.crop((w // 5, h * 3 // 10, w * 4 // 5, h * 19 // 20)) for im in ims]
        rows += [ims[i:i + int(o['cols'])] for i in range(0, len(ims), int(o['cols']))]
    w, h = rows[0][0].size
    sh = Image.new('RGB', (w * int(o['cols']), h * len(rows)))
    for j, r in enumerate(rows):
        for i, im in enumerate(r):
            sh.paste(im, (i * w, j * h))
    sh.save(out)
    print(out, sh.size)


if __name__ == '__main__':
    main()
