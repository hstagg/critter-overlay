"""The dragon's scenes with the panda and the unicorn, filmed: the dragon as the game has it (its own sheets, props and script, none of
them changed), and the partner's half laid where dragon_pairs.gd would put it.

    python design/studio/pu_dragon.py campfire|aurora [stand]          # out/<species>/film/dragon_<scene>.mp4; stand: only the dragon

A frame unit of the dragon is 0.465 px on the desktop; the partner's units are its own.
"""
import base64
import io
import json
import math
import subprocess
import sys

from PIL import Image, ImageDraw

import kit_out as O

ART = '../../godot/art/dragon'
INFO = json.load(open(f'{ART}/clips.json'))
FU, PART = 0.75 * 0.62, 0.75
SCENES = {'campfire': ('dragon_campfire', 'act-kindle', 'panda', (1100, 620), 3), 'aurora': ('dragon_aurora', 'act-aurora', 'unicorn', (1280, 900), 2)}


def sheet(name, colour='jade'):
    data = open(f'{ART}/sheets/{name}.png', 'rb').read()
    pal = base64.b64decode(json.load(open(f'{ART}/sheets/{name}.pal.json'))[colour])
    a = INFO['pal_at']
    return Image.open(io.BytesIO(data[:a] + pal + data[a + INFO['pal_bytes']:])).convert('RGBA')


def cut(sh, info, i, layer='all'):
    """One frame of a sheet: (picture, left, top in frame units from the anchor)."""
    x, y, w, h, dx, dy = info['rects'][layer][6 * i:6 * i + 6]
    return sh.crop((x, y, x + w, y + h)), info['box'][0] + dx / PART, info['box'][1] + dy / PART


def at(rows, t):
    """[(module, clip, times)] -> (clip's module, clip, frame, record, how far along the floor the clips before it took it) at t."""
    went = 0.0
    for j, (m, c, n) in enumerate(rows):
        C = m.CLIPS[c]
        if t < n * C.T - 1e-6 or j == len(rows) - 1:
            tk = int(round((t % C.T if n > 1 or C.loop else min(t, C.T)) * O.TICK))
            k = max(i for i, q in enumerate(C.at) if q <= tk)
            return m, c, k, O.recs(m, c)[k], went
        went += n * C.path(C.T)[0] if C.path else 0.0
        t -= n * C.T


def film(scene, alone=False):
    name, clip, who, size, zoom = SCENES[scene]
    info = INFO['clips'][clip]
    sc = info['scripts'][name]
    sheets = {ly: sheet(clip if ly == 'all' else f'{clip}-{ly}') for ly in info['rects']}
    rest = INFO['clips']['sit']
    sit = sheet('sit')
    T = info['frames'] / info['fps']
    long = max(T + sc['after'], 14.4 if scene == 'campfire' else 16.6)      # and a little after the pair ends: it wakes
    rows, flips = [], []
    if not alone:
        from pu_films import book
        b = book(who)
        import importlib
        S = importlib.import_module(f'{who}_dragon')
        rows = [(S if c in S.CLIPS else b[c], c, n) for c, n in S.ROWS]
        flips = S.FLIPS                                                  # when it turns round: [(from, facing)], 1 the way the dragon faces
    props = [(p, Image.open(f'{ART}/props/{p["name"]}.png').convert('RGBA')) for p in sc.get('props', [])]
    path = f'out/{who}/film/{name}.mp4'
    s = FU * zoom
    cx, ground = (0.24 if scene == 'campfire' else 0.30) * size[0], size[1] - 60
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{size[0]}x{size[1]}', '-r', '30', '-i', '-', '-c:v', 'libx264',
           '-preset', 'veryfast', '-threads', '2', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path]
    floor = INFO['rest_floor']
    way = info.get('path')
    if way:                                                              # it flies about: the picture holds the whole of its flight
        xs, ys = [q[0] for q in way], [q[1] for q in way]
        s = min(s, (size[0] - 60) / (max(xs) - min(xs) + 560), (size[1] - 80) / (max(ys) - min(ys) + 430))
        cx, ground = 30 + (240 - min(xs)) * s, size[1] - 40
    with O.gate():
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(int(long * 30)):
            t = i / 30
            im = Image.new('RGBA', size, O.NIGHT + (255,))
            d = ImageDraw.Draw(im)
            d.line((0, ground, size[0], ground), fill=(96, 86, 112, 255))
            f = min(int(t * info['fps'] + 1e-6), info['frames'] - 1)
            here = way[f] if way else (0, 0)
            X = lambda x: cx + (x + here[0]) * s
            Y = lambda y: ground + (y - floor + here[1]) * s

            def put(q, x, y, k=1.0):
                q = q.resize((max(1, round(q.width / PART * s * k)), max(1, round(q.height / PART * s * k))), Image.LANCZOS)
                im.alpha_composite(q, (max(0, round(X(x))), max(0, round(Y(y)))), (max(0, -round(X(x))), max(0, -round(Y(y)))))
            if t < T:
                pics = [cut(sheets[ly], info, f, ly) for ly in ('all', 'far') if ly in sheets]
            else:
                pics = [cut(sit, rest, int((t - T) * rest['fps']) % rest['frames'])]
            for q in pics:
                put(*q)
            for p, sh in props:
                show = [w for w in p['show'] if t - p['from'] >= w[0]][-1]
                n = show[2] - show[1] + 1
                g = int((t - p['from'] - show[0]) * show[3] + 1e-6)
                pi = INFO['props'][p['name']]
                q, x, y = cut(sh, pi, show[1] + (g % n if show[4] else min(g, n - 1)))
                k = p['at'][3]
                put(q, p['at'][0] + x * k, p['at'][1] + y * k, k)
            if rows:
                m, c, k, r, went = at(rows, t)
                q = O.frame_png(m, c, k, 'common', 3)
                face = [v for u, v in flips if t >= u - 1e-6][-1]
                x, y, turn, big = (*sc['stand'], 0.0, 1.0)
                x, y = x - here[0], y - here[1]                           # where it stands does not move with the dragon
                if 'guest' in sc and sc['guest']['from'] <= t < sc['guest']['to']:
                    g = sc['guest']['at'][min(int((t - sc['guest']['from']) * info['fps'] + 1e-3), len(sc['guest']['at']) - 1)]
                    x, y, turn, big = (*g, 0.0, 1.0)[:4]
                e = r['px'] / FU * s * big                                # picture pixels a unit of its own
                px, py = r['path'] if r.get('path') else (0, 0)
                w = Image.new('RGBA', size)
                q = q.resize((max(1, round(q.width / (r['px'] * 3) * e)), max(1, round(q.height / (r['px'] * 3) * e))), Image.LANCZOS)
                left = r['box'][0] * e
                if face < 0:
                    q, left = q.transpose(Image.FLIP_LEFT_RIGHT), -left - q.width
                a, b_ = round(X(x) + left + face * (went + px) * e), round(Y(y) - (r['box'][3] + py) * e)
                w.alpha_composite(q, (max(0, a), max(0, b_)), (max(0, -a), max(0, -b_)))
                im.alpha_composite(w.rotate(-turn, Image.BICUBIC, center=(X(x), Y(y))) if turn % 360 else w)
            if 'near' in sheets and t < T:
                put(*cut(sheets['near'], info, f, 'near'))
            d.text((14, 12), f'{t:5.2f} s' + (f'   {c} {k}' if rows else ''), fill=(140, 130, 156, 255), font=O._font(14))
            pr.stdin.write(im.convert('RGB').tobytes())
        pr.stdin.close()
        pr.wait()
    return path


if __name__ == '__main__':
    print(film(sys.argv[1], 'stand' in sys.argv[2:]))
