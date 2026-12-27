"""The duckling's and the turtle's scenes with the dragon, on a stage with the dragon's own pictures as they ship (read only):

    python design/studio/duckling_with_dragon.py surf|ride [--look brown] [--colour jade] [--draft] [--sheet T,T,...]
        -> out/<species>/film/dragon-surf.mp4, dragon-ride.mp4 (or a sheet of those moments, film/dragon-surf.png)

The dragon says where its partner is, twenty times a second (clips.json, scripts, guest: x, y, turn, size, from its feet). Ours is
put there about its FEET, at that size; the turn is not used, as every tilt and the whole somersault is drawn. --draft solves our
half on the spot at a quarter of the pixels, so nothing need be drawn first."""
import base64
import functools
import importlib
import io
import json
import os
import subprocess
import sys

if '--draft' in sys.argv:
    os.environ['KIT_QUICK'] = '1'
from PIL import Image, ImageDraw

import kit as K
import kit_out as O
from duckling_dragon_way import FU, way
from duckling_dragon import WAY as SURF
from turtle_dragon import WAY as RIDE

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'godot', 'art', 'dragon')
INFO = json.load(open(os.path.join(ART, 'clips.json'), encoding='utf8'))
SCENE = dict(surf=('act-surf', 'dragon_surf', 'duckling_clips'), ride=('act-carry', 'dragon_ride', 'turtle_clips'))
TICK = 30


class Dragon:
    def __init__(self, clip, colour='jade'):
        self.c = INFO['clips'][clip]
        d = open(os.path.join(ART, 'sheets', clip + '.png'), 'rb').read()
        pal = json.load(open(os.path.join(ART, 'sheets', clip + '.pal.json')))[colour]
        at = int(INFO['pal_at'])
        self.sheet = Image.open(io.BytesIO(d[:at] + base64.b64decode(pal) + d[at + int(INFO['pal_bytes']):])).convert('RGBA')
        self.r = self.c['rects']['all']

    def frame(self, t, zoom):
        """(picture, left, top) at real size times zoom, from its feet."""
        i = min(self.c['frames'] - 1, int(t * self.c['fps'] + 0.001))
        x, y, w, h, ox, oy = self.r[i * 6:i * 6 + 6]
        k = 0.62 * zoom
        im = self.sheet.crop((x, y, x + w, y + h))
        im = im.resize((max(1, round(w * k)), max(1, round(h * k))), Image.LANCZOS)
        return im, (self.c['box'][0] * 0.75 + ox) * k, (self.c['box'][1] * 0.75 + oy) * k


def main(args):
    opt = lambda n, d: args[args.index(n) + 1] if n in args else d
    scene = args[0]
    clip, name, mod = SCENE[scene]
    m = importlib.import_module(opt('--as', mod))
    draft, look = '--draft' in args, opt('--look', list(m.LOOKS)[0])
    D, sc = Dragon(clip, opt('--colour', 'jade')), INFO['clips'][clip]['scripts'][name]
    c = m.CLIPS[name + '-a']
    go, face = RIDE if scene == 'ride' else SURF, -int(sc['side'])
    Z, W, H = 3, 980, 600
    left = min(D.c['box'][0], sc['stand'][0] - 60, min(q[0] for q in sc['guest']['at']) - 60)
    right = max(D.c['box'][0] + D.c['box'][2], sc['stand'][0] + 60, max(q[0] for q in sc['guest']['at']) + 60)
    mid = (left + right) / 2
    rs = None if draft else O.recs(m, name + '-a')
    ticks = [k for k, h in enumerate(c.ticks) for _ in range(h)]

    @functools.lru_cache(maxsize=None)
    def ours(k, z):
        if draft:
            g = K.solve(m.model(c.pose(c.times()[k])))
            im = K.colour(g, m.LOOKS[look], 3)
            box = (g.x0, g.y1)
            return (im if z == 3 else im.resize((max(1, im.width // 3), max(1, im.height // 3)), Image.LANCZOS)), box
        return O.frame_png(m, name + '-a', k, look, z), (rs[k]['box'][0], rs[k]['box'][3])

    def draw(sh, t, ox, oy, z):
        im, X, Y = D.frame(t, z)
        sh.alpha_composite(im, (max(0, round(ox + X)), max(0, round(oy + Y))), (max(0, -round(ox + X)), max(0, -round(oy + Y))))
        k = ticks[min(len(ticks) - 1, round(t * TICK))]
        im, (x0, y1) = ours(k, z)
        td = int(t * 20 + 0.001) / 20                                   # it stands on the picture of the dragon that is showing
        x, y, s = go(td)
        u = K.PX * z
        if s < 0.999:
            im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        X = ox + sc['stand'][0] * FU * z + face * x * u
        X = X + x0 * u * s if face > 0 else X - x0 * u * s - im.width
        if face < 0:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        Y = oy + sc['stand'][1] * FU * z - y * u - y1 * u * s
        sh.alpha_composite(im, (max(0, round(X)), max(0, round(Y))))

    def page(t, words=True):
        sh = Image.new('RGBA', (W, H), O.NIGHT + (255,))
        d = ImageDraw.Draw(sh)
        gy = H - 40 - sc['stand'][1] * FU * Z
        d.line((0, H - 40, W, H - 40), fill=(96, 86, 112, 255))
        draw(sh, t, W / 2 - mid * FU * Z, gy, Z)
        draw(sh, t, W - 130 - mid * FU, 130 - sc['stand'][1] * FU, 1)
        if words:
            d.text((18, 14), f'{scene}  {t:5.2f} s', fill=(240, 232, 244, 255), font=O._font(20))
        return sh

    T = max(c.T, D.c['frames'] / 20 + sc['after'])
    out = O.out_dir(m, 'film') + f'/dragon-{scene}' + ('' if look == list(m.LOOKS)[0] and '--as' not in args else '-' + look)
    if '--sheet' in args:
        ts = [float(v) for v in opt('--sheet', '').split(',')]
        n = min(4, len(ts))
        sh = Image.new('RGB', (W * n // 2, H // 2 * -(-len(ts) // n)))
        for i, t in enumerate(ts):
            sh.paste(page(t).convert('RGB').resize((W // 2, H // 2), Image.LANCZOS), (i % n * (W // 2), i // n * (H // 2)))
        sh.save(out + '.png')
        return print(out + '.png', sh.size)
    with O.gate():
        pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(TICK), '-i', '-', '-c:v', 'libx264',
                               '-preset', 'veryfast', '-threads', '2', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out + '.mp4'], stdin=subprocess.PIPE)
        for i in range(round(T * TICK) + 12):
            pr.stdin.write(page(min(T, i / TICK)).convert('RGB').tobytes())
        pr.stdin.close()
        pr.wait()
    print(out + '.mp4')


if __name__ == '__main__':
    main(sys.argv[1:])
