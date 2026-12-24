"""Rough strips, a dozen frames a clip, without drawing every frame of it. The first thing to look at after changing a move.

    python design/studio/rough.py <module> <name> [n=11] [w=2000] [k=0.62] [look=common] clip ...        -> out/<species>/frames/rough/<name>.png
    python design/studio/kit_remote.py out/<species>/frames/rough design/studio/rough.py ...             the same, on the spare host
"""
import importlib
import os
import sys

os.environ['KIT_MASTER'] = '0.9'                                     # small and quick: these are for looking, not for showing
import kit as K
import kit_out as O
from PIL import Image, ImageDraw


def draw(job):
    mod, clip, ks, look = job
    m = importlib.import_module(mod)
    c = m.CLIPS[clip]
    out = []
    with O.gate(quiet=True):
        for k in ks:
            g = K.solve(m.model(c.pose(c.times()[k])))
            im = K.colour(g, m.LOOKS[look], 2)
            dx, dy = c.path(c.times()[k]) if c.path else (0, 0)
            out.append((clip, k, im, g.x0, g.y1, dx, dy))
    return out


def main():
    from concurrent.futures import ProcessPoolExecutor
    mod, name, n, w, z, look, clips = sys.argv[1], sys.argv[2], 11, 2000, 0.62, None, []
    for a in sys.argv[3:]:
        q, _, v = a.partition('=')
        if v and q in ('n', 'w', 'k', 'look'):
            n, w, z, look = (int(v) if q == 'n' else n), (int(v) if q == 'w' else w), (float(v) if q == 'k' else z), (v if q == 'look' else look)
        else:
            clips.append(a)
    m = importlib.import_module(mod)
    look, clips = look or list(m.LOOKS)[0], clips or list(m.CLIPS)
    jobs = []
    for c in clips:
        N = m.CLIPS[c].n
        ks = sorted({round(i * (N - 1) / (n - 1)) for i in range(n)}) if N > n else list(range(N))
        jobs += [(mod, c, ks[i:i + 4], look) for i in range(0, len(ks), 4)]
    got = {c: [] for c in clips}
    with ProcessPoolExecutor(len(O.SLOTS)) as ex:
        for rows in ex.map(draw, jobs):
            for r in rows:
                got[r[0]].append(r[1:])
    s, strips = K.PX * 2, []
    for c in clips:
        fr = got[c]
        x0, y1 = min(f[2] for f in fr), max(f[3] + f[5] for f in fr)
        x1, y0 = max(f[2] + f[1].width / s for f in fr), min(-14, *(f[3] + f[5] - f[1].height / s for f in fr))
        cw, ch = int((x1 - x0) * s) + 2, int((y1 - y0) * s) + 16
        per = max(1, int(w / (cw * z)))
        S = Image.new('RGB', (cw * min(per, len(fr)), ch * -(-len(fr) // per)), '#7f8794')
        d = ImageDraw.Draw(S)
        for j, (k, im, gx, gy, dx, dy) in enumerate(fr):
            X, Y = j % per * cw, j // per * ch + 14
            d.line((X, Y + y1 * s, X + cw, Y + y1 * s), fill='#666d7a')
            S.paste(im, (round(X + (gx - x0) * s), round(Y + (y1 - gy - dy) * s)), im)
            d.text((X + 3, Y - 13), f'{c if j == 0 else ""} {k}', fill='white')
        strips.append(S.resize((int(S.width * z), int(S.height * z)), Image.LANCZOS))
    T = Image.new('RGB', (max(i.width for i in strips), sum(i.height for i in strips)), '#7f8794')
    y = 0
    for i in strips:
        T.paste(i, (0, y))
        y += i.height
    T.save(O.out_dir(m, 'frames', 'rough') + f'/{name}.png')
    print(T.size)


if __name__ == '__main__':
    main()
