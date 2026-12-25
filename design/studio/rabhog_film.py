"""Films of the rabbit and the hedgehog: every move with the ways in and out of it, as the game would run them on, large, and at
real size in the corner. Nothing is cut: each move starts on the very pose the last one ended on.

    python design/studio/rabhog_film.py rabbit|hedgehog|near_miss|hedgehog_defence|pals[-rabbit|-hedgehog]
    python design/studio/rabhog_film.py rabbit-dressed|rabbit-dutch|rabbit-lop|hedgehog-dressed|hedgehog-blonde|hedgehog-albino     (a short one)

Writes out/<name>/film/<name>.mp4, and beside it <name>.marks.txt: when each move begins, in seconds."""
import importlib
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageOps

import kit as K
import kit_out as O
import rabhog_touch
import rabhog_wear
from kit_wear import Wardrobe
from kitten_wear import dressed

FLIPS = ('turn', 'bolt', 'near_miss-b')                                                 # these end facing the other way
R, H = 'rabbit_clips', 'hedgehog_clips'
REEL = dict(
    rabbit=(R, [
        ('sits, and breathes', ['sit-rest']), ('gets up, and hops', ['stand-up', 'stand-rest', 'walk*4']), ('turns round', ['turn', 'walk*2', 'turn']), ('sits down', ['sit-down']),
        ('washes its face', ['groom']), ('washes an ear', ['groom-ear']), ('hears something', ['listen']), ('looks about', ['sit_and_look']), ('up for a proper look', ['stand_lookout']), ('scratches', ['scratch']), ('shakes', ['shake_off']),
        ('ear flick', ['ear_flick']), ('nose', ['nose_twitch']), ('sneezes', ['sneeze']), ('yawns', ['yawn']), ('stretches', ['stand-up', 'stretch', 'tail_swish', 'sit-down']),
        ('lies down, falls asleep, wakes', ['lie-down', 'loaf-rest', 'fall-asleep', 'nap*2', 'wake', 'loaf-up']), ('wakes with a start', ['wake_up']),
        ('hello', ['hello']), ('tickled', ['tickle']), ('eep', ['eep']), ('hooray', ['celebrate']), ('dances', ['dance-in', 'dance*3', 'dance-out']), ('flies by its ears', ['fly-in', 'fly*2', 'fly-out']), ('dizzy', ['dizzy']),
        ('picked up, kicks, dropped', ['pickup', 'held*2', 'held-kick', 'let-go', 'air', 'land']), ('up the wall, and off', ['wall-on', 'climb*3', 'wall-off', 'air', 'land-hard']),
        ('frightened: stone still, a thump, and gone', ['stand-rest', 'freeze', 'bolt', 'bound*4', 'bound-stop'])]),
    hedgehog=(H, [
        ('sits, and sniffs', ['sit-rest']), ('sleepy: curls up, its face out', ['ball_up-in', 'ball_up*2']), ('one eye, then the other', ['ball_up-out']),
        ('frightened: frowns, tucks, shuts', ['ball-in', 'ball-rest']), ('nose, one eye, then out', ['ball-peek', 'ball-out']), ('down on all fours, and patters off', ['stand-up', 'walk-start', 'walk*5', 'walk-stop']), ('turns round', ['turn', 'walk-start', 'walk*3', 'walk-stop', 'turn']), ('snuffles about', ['snuffle']), ('sits up', ['sit-down']),
        ('the same from a walk', ['stand-up', 'walk-start', 'walk*2', 'walk-stop', 'ball-in-walk', 'ball-rest', 'ball-peek', 'ball-out']),
        ('washes its face', ['groom']), ('hears something', ['listen']), ('looks about', ['sit_and_look']), ('scratches', ['scratch']), ('shakes', ['shake_off']), ('ear flick', ['ear_flick']), ('nose', ['nose_twitch']), ('sneezes', ['sneeze']), ('yawns', ['yawn']),
        ('stretches out flat', ['stand-up', 'stretch']), ('lies down, falls asleep, wakes', ['lie-down', 'loaf-rest', 'fall-asleep', 'nap*2', 'wake', 'sit-down']), ('wakes with a start', ['wake_up']),
        ('hello', ['hello']), ('tickled', ['tickle']), ('eep', ['eep']), ('hooray', ['celebrate']), ('dances', ['dance-in', 'dance*3', 'dance-out']), ('fills up with air, and floats', ['fly-in', 'fly*2', 'fly-out']), ('dizzy', ['dizzy']),
        ('picked up, dropped', ['pickup', 'held*2', 'let-go', 'air', 'land']), ('up the wall, and off', ['wall-on', 'climb*4', 'wall-off', 'air', 'land', 'sit-down']),
        ('thrown: a ball lands', ['pickup', 'held', 'held-ball', 'land-ball', 'ball-peek', 'ball-out'])]),
)
SHORT = dict(
    rabbit=[('sits', ['sit-rest']), ('gets up, and hops', ['stand-up', 'stand-rest', 'walk*3']), ('turns round', ['turn', 'walk*2', 'turn']), ('sits down', ['sit-down']), ('washes its face', ['groom']), ('washes an ear', ['groom-ear']), ('scratches', ['scratch']),
            ('up for a proper look', ['stand_lookout']), ('hello', ['hello']), ('hooray', ['celebrate']), ('lies down, falls asleep', ['lie-down', 'loaf-rest', 'fall-asleep', 'nap'])],
    hedgehog=[('sits', ['sit-rest']), ('curls up asleep', ['ball_up-in', 'ball_up', 'ball_up-out']), ('fills up with air', ['fly-in', 'fly', 'fly-out']), ('frightened', ['ball-in', 'ball-rest', 'ball-peek', 'ball-out']), ('patters off', ['stand-up', 'walk-start', 'walk*4', 'walk-stop']), ('turns round', ['turn', 'walk-start', 'walk*2', 'walk-stop', 'turn']), ('sits up', ['sit-down']),
              ('washes its face', ['groom']), ('hello', ['hello']), ('hooray', ['celebrate']), ('lies down, falls asleep', ['stand-up', 'lie-down', 'loaf-rest', 'fall-asleep', 'nap'])])
SCENES = dict(
    near_miss=[('kitten_scenes', 1, 215.3, ['near_miss-a']), ('rabbit_scenes', -1, 183.0, ['near_miss-b', 'rabbit_clips:bound*4'])],
    hedgehog_defence=[('kitten_scenes', 1, 142.0, ['hedgehog_defence-b', 'kitten_clips:sit-down', 'kitten_clips:sit-rest']), ('hedgehog_scenes', -1, 62.0, ['hedgehog_defence-a', 'hedgehog_clips:ball-out', 'hedgehog_clips:sit-rest'])],
)
_long = lambda s: [s + '-in', s + '-loop*2', s + '-out']
PALS = [('they meet', 'sniff', lambda h: ['sniff' + h]), ('who blinks first', 'stare_contest', lambda h: _long('stare_contest' + h)), ('come and play', 'play_bow', lambda h: ['play_bow' + h]),
        ('one washes the other', 'mutual_groom', lambda h: _long('mutual_groom' + h)), ('side by side', 'sit_together', lambda h: _long('sit_together' + h)), ('bump!', 'bump', lambda h: ['bump' + h])]
FPS, SIZE, ZOOM = 30, (960, 600), 3


def high(name, u, y):
    """What the player's hand and gravity do, `u` of the way through the clip."""
    if name == 'pickup':
        return 60 * float(K.ease(u))
    if name in ('air', 'held-ball'):
        u = u if name == 'air' else max(0.0, (u - 0.25) / 0.75)
        return y * (1 - u * u)
    return y


def track(modname, face, x, clips):
    """[(module, clip, frame, facing, x, y)] for every thirtieth of a second, and where each clip began."""
    out, begins, t, y = [], [], 0.0, 0.0
    for c in clips:
        name, _, n = c.partition('*')
        m, _, name = name.rpartition(':')
        mod = importlib.import_module(m or modname)
        clip, rs = mod.CLIPS[name], O.recs(mod, name)
        n = int(n or 1)
        for i in range(n):
            begins.append((t, name))
            u = 0.0
            for k, r in enumerate(rs):
                d = clip.ticks[k] / O.TICK
                while len(out) < math.floor((t + u + d) * FPS + 0.501) and not (k == len(rs) - 1 and not clip.loop):
                    out.append((mod, name, k, face, x + face * r['path'][0], high(name, (i + min(1.0, (len(out) / FPS - t) / clip.T)) / n, y) + r['path'][1], r))
                u += d
            t += clip.T
            if clip.path:
                e = clip.path(clip.T)
                x, y = x + face * e[0], y + e[1]
            y = high(name, (i + 1) / n, y) if i == n - 1 else y
            if name in FLIPS:
                face = -face
    return out, begins


def film(name, tracks, titles, follow=True, look='common'):
    path = os.path.join(O.out_dir(tracks[0][0][0], 'film'), name + '.mp4')
    w, h = SIZE
    s, ground = 0.45 * ZOOM, h - 80                                      # the rabbit's and the hedgehog's unit; a partner has its own
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '1', '-crf', '17', '-pix_fmt', 'yuv420p', path]
    cache, wd = {}, Wardrobe(rabhog_wear.ITEMS[name.split('-')[0]]) if look == 'dressed' else None

    def pic(mod, clip, k, face, z, r):                                   # and its box: clothes stand out past the critter's own
        key = (mod.SPECIES, clip, k, face, z)
        if key not in cache:
            if wd:
                b = r['box']
                b = (b[0] - 20, b[1] - 20, b[2] + 20, b[3] + 40)
                im = dressed(wd, clip, k, O.recs(mod, clip), b, z, rabhog_wear.worn(r), mod=mod)
            else:
                b, im = r['box'], O.frame_png(mod, clip, k, look, z)
            cache[key] = ImageOps.mirror(im) if face < 0 else im, b
        return cache[key]
    with O.gate():
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        cx = cy = 0.0
        for i in range(max(len(t) for t in tracks)):
            now = [t[min(i, len(t) - 1)] for t in tracks]
            if follow:
                x, y = now[0][4], now[0][5]
                cx += (x - cx) * 0.12
                cy += (max(0.0, y - 60) - cy) * 0.12
            im = Image.new('RGBA', SIZE, O.NIGHT + (255,))
            d = ImageDraw.Draw(im)
            gy = ground + cy * s
            d.line((0, gy, w, gy), fill=(96, 86, 112, 255))
            for q in range(-6, 7):                                       # posts, so that its travel shows
                gx = w / 2 + ((q * 60 - cx) % 720 - 360) * s
                d.line((gx, gy, gx, gy + 6), fill=(96, 86, 112, 255))
            d.rectangle((w - 230, 14, w - 14, 134), outline=(70, 62, 86, 255))
            small = Image.new('RGBA', (214, 118), O.NIGHT + (255,))          # real size, cut off at the edge of its box
            for mod, clip, k, face, x, y, r in reversed(now):                # the first is in front
                for z, ox, oy, px in ((ZOOM, w / 2, gy, x - cx), (1, 107, 109, x - cx)):
                    try:
                        p, b = pic(mod, clip, k, face, z, r)
                    except OSError:
                        continue
                    q = r.get('px', 0.45) * z
                    left = b[0] if face > 0 else -b[2]
                    assert abs(p.width - (b[2] - b[0]) * q) < 2, f'{clip} {k}: the picture and its record are from different drawings'
                    X, Y = round(ox + (px + left) * q), round(oy - (y - (cy if z == 1 else 0) + b[3]) * q)
                    on = small if z == 1 else im
                    if -p.width < X < on.width and -p.height < Y < on.height:
                        on.alpha_composite(p, (max(0, X), max(0, Y)), (max(0, -X), max(0, -Y)))
            im.paste(small, (w - 229, 15))
            t = i / FPS
            if len(tracks) > 1 and len(titles) > 1:                          # one scene is not cut into the next
                off = min(abs(i - round(a * FPS)) for a, _ in titles[1:])
                if off < 6:
                    im = Image.blend(Image.new('RGBA', SIZE, O.NIGHT + (255,)), im, off / 6)
                    d = ImageDraw.Draw(im)
            cap = [c for a, c in titles if a <= t + 1e-6][-1]
            d.text((16, 12), cap, fill=(235, 226, 240, 255), font=O._font(24))
            d.text((16, 46), f'{t:5.2f} s   {now[0][1]} {now[0][2]}' + (f'   /   {now[1][1]} {now[1][2]}' if len(now) > 1 else ''), fill=(150, 140, 165, 255), font=O._font(14))
            pr.stdin.write(im.convert('RGB').tobytes())
        pr.stdin.close()
        pr.wait()
    return path


def main():
    name = sys.argv[1]
    sp, _, look = name.partition('-')
    if sp in REEL:
        modname, rows = (REEL[sp][0], SHORT[sp]) if look else REEL[sp]
        if look == 'lop':
            modname, look = 'rabbit_lop', ''
        tr, begins = track(modname, 1, 0.0, [c for _, cs in rows for c in cs])
        n, titles = 0, []
        for cap, cs in rows:
            titles.append((begins[n][0], cap))
            n += sum(int((c.partition('*')[2]) or 1) for c in cs)
        tracks = [tr]
    elif name.startswith('pals'):                                        # every scene any two share; between themselves, or each with the other, turn about
        tracks, titles, begins = [[], []], [], []
        for i, (cap, sc, cs) in enumerate(PALS):
            two = {'pals-rabbit': 'rr', 'pals-hedgehog': 'hh'}.get(name, 'rh' if i % 2 == 0 else 'hr')
            mods = [dict(r='rabbit_scenes', h='hedgehog_scenes')[q] for q in two]
            segs, start = [], len(tracks[0]) / FPS
            near = rabhog_touch.nearer(*map(importlib.import_module, mods), sc) / 0.45 / 2      # each half of what they stop short by
            for m, f, h in zip(mods, (1, -1), ('-a', '-b')):
                first = cs(h)[0]
                tr, b = track(m, f, -f * (importlib.import_module(m).REACH[first] - near), cs(h))
                segs.append(tr)
                begins += [(start + a, c) for a, c in b]
            n = max(len(q) for q in segs) + 12                           # and a moment to take it in
            for q, seg in zip(tracks, segs):
                q += seg + [seg[-1]] * (n - len(seg))
            titles.append((start, cap))
        begins.sort()
    else:
        got = [track(m, f, -f * reach, cs) for m, f, reach, cs in SCENES[name]]
        tracks, begins, titles = [g[0][:len(got[0][0])] for g in got], got[0][1] + got[1][1], [(0.0, name.replace('_', ' '))]
    path = film(name, tracks, titles, sp in REEL, (sp in REEL and look) or 'common')
    with open(path[:-4] + '.marks.txt', 'w') as f:
        f.writelines(f'{a:7.2f}  {c}\n' for a, c in titles)
        f.write('\nclips\n')
        f.writelines(f'{a:7.2f}  {c}\n' for a, c in begins)
    print(path, f'{len(tracks[0]) / FPS:.1f} s')


if __name__ == '__main__':
    main()
