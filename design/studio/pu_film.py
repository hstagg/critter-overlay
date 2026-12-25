"""Films made from the packed drawings themselves (godot/art/drawn/<species>/x2), put together as critters/drawn.gd does it: what is seen here is what
the game has. No Godot, no frames needed, so it also shows looks and clothes whose frames were drawn elsewhere.

    python design/studio/pu_film.py OUT.mp4 SCRIPT.py       # SCRIPT.py defines scenes = [(title, [Actor, ...], seconds or None), ...]

Actor('panda', 'common', x, face, 'sit-rest walk*3 ...', wear=('beanie', 'scarf', 'glasses', 'sprig')): the clips it plays one after another, `*3` three times
round, `clip~2.5` round and round for 2.5 s. x in px from the middle at real size. The way along, the turning round and the height are the clips' own."""
import functools
import json
import math
import os
import runpy
import subprocess
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import kit_export as E
import kit_out as O

Z, FPS = 2, 30
PACKS = {}


def pack(sp):
    if sp not in PACKS:
        d = f'{E.GAME}/{sp}'
        PACKS[sp] = json.load(open(f'{d}/clips.json')), json.load(open(f'{d}/x{Z}/index.json')), {}
    return PACKS[sp]


def strip(sp, name, n):
    top, index, seen = pack(sp)
    row = index['wear'][name[5:]] if name.startswith('wear-') else index['clips'][name]
    if (name, 0) not in seen:
        b = seen[name, 0] = open(f'{E.GAME}/{sp}/x{Z}/{name}.bin', 'rb').read()
        seen[name, 1] = np.frombuffer(b[:row['strips'][0]], np.uint8).reshape(-1, 256, 4)
    if (name, 0, n) not in seen:
        a, m, w, h = row['strips'][n * 4:n * 4 + 4]
        seen[name, 0, n] = np.frombuffer(zlib.decompress(seen[name, 0][a:a + m]), np.uint8).reshape(h, w)
    return row, seen[name, 0, n], seen[name, 1]


def cut(sp, name, at, look):
    n, x, w, h = at[:4]
    if not w:
        return None
    _, s, pal = strip(sp, name, n)
    return Image.fromarray(pal[look % len(pal)][s[:h, x:x + w]], 'RGBA')


def hang(sp, id):
    seen = pack(sp)[2]
    if ('hang', id) not in seen:
        it = pack(sp)[0]['wear'][id]
        seen['hang', id] = np.frombuffer(zlib.decompress(open(f'{E.GAME}/{sp}/hang-{id}.bin', 'rb').read()), '<f4').reshape(it['pieces'], -1, 6)
    return seen['hang', id]


def glasses(sh, c, i, H, it, px, o):
    e, d, big = c['eyes'][i * 6:i * 6 + 6], None, Image.new('RGBA', sh.size)
    d, r, t, inner = ImageDraw.Draw(big), it['lens'] * H[3] * px, math.radians(H[6]), []
    for q, other in ((e[:3], e[5]), (e[3:], e[2])):
        if q[2] > (it['least'] if other > 0 else 0):
            m, w = (o[0] + q[0] * px, o[1] - q[1] * px), r * (0.25 + 0.75 * min(1, q[2]))
            pts = [(m[0] + w * math.cos(k) * math.cos(t) - r * math.sin(k) * math.sin(t), m[1] + w * math.cos(k) * math.sin(t) + r * math.sin(k) * math.cos(t)) for k in np.linspace(0, 2 * math.pi, 33)]
            d.polygon(pts, fill=(255, 255, 255, 46))
            d.line(pts, fill='#5B3A8C', width=max(1, round(r * 0.168)))
            s = -1 if inner else 1
            inner.append((m[0] + s * w * math.cos(t), m[1] + s * w * math.sin(t)))
    if len(inner) == 2 and inner[1][0] > inner[0][0]:
        d.line(inner, fill='#5B3A8C', width=max(1, round(r * 0.168)))
    sh.alpha_composite(big)


@functools.lru_cache(600)
def picture(sp, clip, i, look='common', wear=(), left=False):
    """One picture as the game has it, on a sheet cut to what is on it: (sheet, where its feet are on it). left: it will be shown mirrored."""
    top, index, _ = pack(sp)
    c, q, px = top['clips'][clip], index['clips'][clip], top['px'] * Z
    side, o = 256 * Z, (128 * Z, 190 * Z)
    layers = [None] * 6                    # UNDER, the critter, ON, HAT, its own paw or tail, TOP
    row = top['looks'].index('common' if look == 'bamboo' else look)

    def put(im, x, y, lean=0.0, at=(0, 0)):
        big = Image.new('RGBA', (side, side))
        if im is not None:
            big.alpha_composite(im, (round(o[0] + at[0] + x), round(o[1] + at[1] + y)))
        return big.rotate(-lean, Image.BICUBIC, center=(o[0] + at[0], o[1] + at[1])) if lean else big
    def on(n, im):
        layers[n] = Image.alpha_composite(layers[n], im) if layers[n] else im
    a = q['at'][i * 6:i * 6 + 6]
    on(1, put(cut(sp, clip, a, row), a[4], a[5]))
    H = c['head'][i * 7:i * 7 + 7]
    for id in (w for w in (*wear, *(('sprig',) if look == 'bamboo' else ())) if w in top['wear']):
        it = top['wear'][id]
        flip = left and 'left' in it
        for piece in hang(sp, id):
            n, x, y, lean, flags, floor = piece[(it['left'] if flip else it['at'])[clip] + i]
            if n < 0:
                continue
            if it['kind'] == 'face':
                on(2, Image.new('RGBA', (side, side)))
                glasses(layers[2], c, i, H, it, px, o)
                continue
            g = index['wear'][id]['at'][int(n) * 6:int(n) * 6 + 6]
            big = put(cut(sp, 'wear-' + id, g, 0), g[4], g[5], lean, (x * px, -y * px))
            if flip:
                big = big.transpose(Image.FLIP_LEFT_RIGHT)
            A = np.array(big)
            if floor > -9999:
                A[max(0, round(o[1] - floor * px)):] = 0
            if int(flags) & 1:                                          # the head hangs over it
                Y, X = np.mgrid[:side, :side]
                u, v, t = X + 0.5 - o[0] - H[0] * px, Y + 0.5 - o[1] + H[1] * px, math.radians(H[6])
                rx, ry = (H[3] + 3.5) * px, (H[3] * it['tall'] + 3.5) * px
                A[np.hypot((u * math.cos(t) + v * math.sin(t)) / rx, (v * math.cos(t) - u * math.sin(t)) / ry) < 1] = 0
            on([0, 2, 3, 5][int(flags) >> 1], Image.fromarray(A, 'RGBA'))
    if wear and 'over' in q and (g := q['over'][i * 6:i * 6 + 6])[2]:
        on(4, put(cut(sp, clip, g, row), g[4], g[5]))
    ims = [im for im in layers if im]
    for im in ims[1:]:
        ims[0].alpha_composite(im)
    l, t, r, b = ims[0].getbbox()
    return ims[0].crop((l, t, r, b)), (o[0] - l, o[1] - t)


class Actor:
    def __init__(self, sp, look, x, face, clips, wear=(), y=0):
        self.sp, self.look, self.x, self.face, self.wear, self.y = sp, look, x, face, wear, y
        top, t = pack(sp)[0], 0.0
        self.steps, px, lift = [], top['px'], 0.0                          # [from, to, clip, x, face, lift]
        for w in clips.split():
            name, _, s = w.partition('~')
            name, _, n = name.partition('*')
            c = top['clips'][name]
            ends = np.cumsum(c['ticks']) / 30
            T = ends[-1] if c['loop'] else ends[-1] - 1 / 30
            way = c.get('way', (0, 0))
            for k in range(math.ceil(float(s) / T) if s else int(n or 1)):
                self.steps.append((t, t + T, name, x, face, lift))
                t, x = t + T, x + way[0] * px * face
                if not c['loop']:
                    lift = max(0.0, lift + way[1] * px)
            if c['end'] == 'back':
                face = -face
        self.T = t

    def at(self, t):
        a, b, name, x, face, lift = next((s for s in self.steps if t < s[1] - 1e-6), self.steps[-1])
        c = pack(self.sp)[0]['clips'][name]
        i = min(int(np.searchsorted(np.cumsum(c['ticks']) / 30, t - a + 1e-4, 'right')), len(c['ticks']) - 1)
        p = c['path'][i * 2:i * 2 + 2] if c.get('path') else (0, 0)
        px = pack(self.sp)[0]['px']
        return name, i, x + p[0] * px * face, lift + p[1] * px, face

    def draw(self, sh, t, floor):
        name, i, x, up, face = self.at(t)
        im, (ox, oy) = picture(self.sp, name, i, self.look, tuple(self.wear), face < 0)
        if face < 0:
            im, ox = im.transpose(Image.FLIP_LEFT_RIGHT), im.width - ox
        X, Y = round(sh.width / 2 + x * Z - ox), round(floor - (up + self.y) * Z - oy)
        l, t_ = max(0, -X), max(0, -Y)
        if l < im.width and t_ < im.height and X < sh.width and Y < sh.height:
            sh.alpha_composite(im.crop((l, t_, im.width, im.height)), (max(0, X), max(0, Y)))


def frames(scenes, size=(960, 480)):
    font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 24)
    for title, actors, T in scenes:
        T = T or max(a.T for a in actors)
        for k in range(round(T * FPS)):
            sh = Image.new('RGBA', size, (*O.NIGHT, 255))
            d = ImageDraw.Draw(sh)
            d.line([(0, size[1] - 40), (size[0], size[1] - 40)], fill=(70, 60, 84, 255), width=2)
            for a in actors:
                a.draw(sh, k / FPS, size[1] - 42)
            d.text((20, 14), title, font=font, fill=(236, 230, 246, 255))
            yield sh.convert('RGB')


def film(out, scenes, size=(960, 480)):
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % size, '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-threads', '2', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    n = 0
    for f in frames(scenes, size):
        p.stdin.write(f.tobytes())
        n += 1
    p.stdin.close()
    print(out, 'ok' if p.wait() == 0 else 'FAILED', n / FPS, 's', os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    q = runpy.run_path(sys.argv[2])
    film(sys.argv[1], q['scenes'], q.get('size', (960, 480)))
