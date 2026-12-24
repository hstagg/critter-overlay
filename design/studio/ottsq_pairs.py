"""Two critters in the scenes they share, on a strip of desktop: one arrives, the scene plays at the clips' own reach, they rest.

    python design/studio/ottsq_pairs.py NAME "otter squirrel sniff" "squirrel otter play_bow" ...
    -> design/studio/out/<first species>/film/NAME.mp4               (the clips' frames must be drawn)
"""
import importlib
import subprocess
import sys

from PIL import Image, ImageDraw

import kit as K
import kit_out as KO

ARRIVE = {'otter': 'walk*2', 'squirrel': 'dash*3 stop'}


def line(mod, words, x1=0.0):
    """[(clip, picture, how far along it is)] for each tick of the clock, ending its travel at x1."""
    out, x = [], 0.0
    for w in words.split():
        w, _, n = w.partition('*')
        c, rs = mod.CLIPS[w], KO.recs(mod, w)
        for _ in range(int(n or 1)):
            for k, (r, t) in enumerate(zip(rs, c.ticks)):
                if c.loop or k < len(rs) - 1:
                    out += [(w, k, r, x)] * t
            x += c.path(c.T)[0] if c.path else 0.0
    return [(w, k, r, q + r['path'][0] - x + x1, r['path'][1]) for w, k, r, q in out]


def half(mod, scene, s):
    """The clips that make up one critter's half of a scene, and its reach."""
    names = [n for n in (f'{scene}-{s}', f'{scene}-{s}-in') if n in mod.CLIPS]
    if names[0].endswith('-in'):
        pick = lambda e: f'{scene}-{s}-{e}' if f'{scene}-{s}-{e}' in mod.CLIPS else f'{scene}-{e}'
        names += [pick('loop') + ('*2' if scene != 'sit_together' else '*1'), pick('out')]
    return ' '.join(names), float(mod.CLIPS[names[0]].note.split('reach ')[1])


def film(name, scenes, zoom=2, size=(960, 420)):
    mods = {n: importlib.import_module(n + '_clips') for q in scenes for n in q.split()[:2]}
    first = mods[scenes[0].split()[0]]
    path, ground, s, pics = KO.out_dir(first, 'film') + f'/{name}.mp4', size[1] - 60, K.PX * zoom, {}
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{size[0]}x{size[1]}', '-r', '30', '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '2', '-crf', '17', '-pix_fmt', 'yuv420p', path]

    def pic(mod, clip, k, z):
        if (mod, clip, k, z) not in pics:
            im = KO.frame_png(mod, clip, k, 'common', 3)
            pics[mod, clip, k, z] = im.resize([max(1, round(v * z / 3)) for v in im.size], Image.LANCZOS)
        return pics[mod, clip, k, z]
    with KO.gate():
        pr, t0 = subprocess.Popen(cmd, stdin=subprocess.PIPE), 0
        for q in scenes:
            a, b, scene = q.split()
            (wa, ra), (wb, rb) = half(mods[a], scene, 'a'), half(mods[b], scene, 'b')
            come = line(mods[a], ARRIVE[a], -ra)
            there = line(mods[b], ARRIVE[b] if scene == 'bump' else 'sit-rest*3', 0.0)           # as it sees it: forward is towards the line
            there = [there[0]] * (len(come) - len(there)) + there[-len(come):]
            A = come + line(mods[a], wa, -ra + travels(mods[a], wa))
            B = [(w, k, r, rb - x, y) for w, k, r, x, y in there + line(mods[b], wb, travels(mods[b], wb))]
            n = max(len(A), len(B)) + 12
            A, B = A + [A[-1]] * (n - len(A)), B + [B[-1]] * (n - len(B))
            print(f'{t0 / 30:.2f} {q}')
            for (ca, ka, qa, xa, ya), (cb, kb, qb, xb, yb) in zip(A, B):
                im = Image.new('RGBA', size, (39, 33, 48, 255))
                d = ImageDraw.Draw(im)
                d.rectangle((0, ground, *size), fill=(52, 44, 66, 255))
                for z, cx, gy in ((zoom, size[0] / 2, ground + 3), (1, size[0] - 130, 130)):
                    for mod, clip, k, r, x, y, flip in ((mods[b], cb, kb, qb, xb, yb, True), (mods[a], ca, ka, qa, xa, ya, False)):
                        p = pic(mod, clip, k, z)
                        p = p.transpose(Image.FLIP_LEFT_RIGHT) if flip else p
                        X, Y = round(cx + (x + (-r['box'][2] if flip else r['box'][0])) * K.PX * z), round(gy - (r['box'][3] + y) * K.PX * z)
                        if X < size[0] and X + p.width > 0:
                            im.alpha_composite(p, (max(0, X), max(0, Y)), (max(0, -X), max(0, -Y)))
                d.text((14, 10), f'{scene}: {a} comes to {b}', fill=(170, 158, 188, 255), font=KO._font(17))
                pr.stdin.write(im.convert('RGB').tobytes())
            t0 += n
        pr.stdin.close()
        pr.wait()
    return path


def travels(mod, words):
    """How far a half goes in all (the bump hops back)."""
    return sum(c.path(c.T)[0] for c in (mod.CLIPS[w.partition('*')[0]] for w in words.split()) if c.path)


if __name__ == '__main__':
    print(film(sys.argv[1], sys.argv[2:]))
