"""Frames, sheets, films and checks for the duckling's and turtle's clips.

    python design/studio/duckling_render.py duckling|turtle [clip ...] [draft] [film] [colours=brown]

Frames go to out/<species>/frames/<colours>/<clip>/NNN.png (never stored); sheets beside them. `draft` is quicker and
coarser. Heavy work on the developer's PC is gated: each worker looks at the free memory first (release-3.7-plan.md, 8).
"""
import ctypes
import hashlib
import json
import math
import os
import sys
import time

for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import duckling_solids as S
from duckling_motion import FPS

BOX = {'duckling': (-160, -34, 160, 336), 'turtle': (-200, -34, 200, 250)}
WALL = {'duckling': (-34, -150, 290, 200), 'turtle': (-34, -150, 230, 200)}      # on a wall: the wall is x = 0
BG = '#7f8794'


def free_gb():
    if os.name != 'nt':
        for ln in open('/proc/meminfo'):
            if ln.startswith('MemAvailable'):
                return int(ln.split()[1]) / 1048576

    class M(ctypes.Structure):
        _fields_ = [('n', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(c, ctypes.c_ulonglong) for c in 'abcdefg']
    m = M()
    m.n = ctypes.sizeof(M)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.b / 2 ** 30


def gate(need=1.5):
    while os.name == 'nt' and free_gb() < need:
        print('  %.1f GB free: waiting' % free_gb(), flush=True)
        time.sleep(30)


def clips(species):
    return __import__(species + '_moves').CLIPS


def key(p):
    return tuple(round(p[c], 2) if isinstance(p[c], float) else p[c] for c in sorted(p))


def draw(species, pose, colours='common', px=0.75, ss=3, box=None, fx=None, t=0.0, wear=None):
    M = __import__(species + '_model')
    wall = pose.get('wall', 0.0)
    s = S.Scene(box or (WALL if wall else BOX)[species], px, ss=ss, wall=wall)
    rec = M.draw(s, pose, colours, wear)
    if fx:
        fx(s, rec, t)
    return Image.fromarray(s.picture()), rec


def folder(species, clip, colours='common', draft=False):
    d = os.path.join(HERE, 'out', species, 'frames', colours + ('-draft' if draft else ''), clip)
    os.makedirs(d, exist_ok=True)
    return d


def frames(species, name, colours='common', draft=False, step=1):
    """Every frame of a clip as [(png path, record)]; unchanged poses are drawn once and kept between runs."""
    c = clips(species)[name]
    d = folder(species, name, colours, draft)
    stamp = hashlib.md5(b''.join(open(os.path.join(HERE, f), 'rb').read() for f in ('duckling_solids.py', species + '_model.py'))).hexdigest()
    out = []
    for i, t in enumerate(c.times()):
        if draft and i % step and i != c.n() - 1:               # a quick look draws only the frames its sheet shows
            continue
        p = c.pose(t)
        h = hashlib.md5((stamp + repr(key(p)) + (repr(round(t, 3)) if c.fx else '') + str(draft)).encode()).hexdigest()[:16]
        f = os.path.join(d, h + '.png')
        if not os.path.exists(f):
            if i % 8 == 0:
                gate()
            im, rec = draw(species, p, colours, px=0.5 if draft else 0.75, ss=2 if draft else 3, fx=c.fx, t=t)
            im.save(f)
            json.dump(rec, open(f[:-4] + '.json', 'w'), default=lambda v: np.asarray(v).round(2).tolist())
        out.append((f, f[:-4] + '.json'))
    used = {os.path.basename(a)[:-4] for a, _ in out}
    for g in os.listdir(d):
        if g[:-4] not in used and g.split('.')[0] not in used:
            os.remove(os.path.join(d, g))
    return out


def crop(ims, pad=4):
    b = [im.getbbox() for im in ims]
    b = [x for x in b if x]
    return (max(0, min(x[0] for x in b) - pad), max(0, min(x[1] for x in b) - pad), max(x[2] for x in b) + pad, max(x[3] for x in b) + pad)


def contact(species, name, fr, step=1, cols=12, scale=1.0, bg=BG, label=True):
    """A numbered sheet of the frames, trimmed alike."""
    total = clips(species)[name].n()
    if len(fr) == total:
        fr = fr[::step] + ([fr[-1]] if (total - 1) % step else [])
    ims = [Image.open(f).convert('RGBA') for f, _ in fr]
    b = crop(ims)
    ims = [im.crop(b) for im in ims]
    if scale != 1:
        ims = [im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS) for im in ims]
    idx = list(range(len(ims)))
    if idx[-1] != len(ims) - 1:
        idx.append(len(ims) - 1)
    w, h, top = ims[0].width, ims[0].height, 12 if label else 0
    out = Image.new('RGB', (w * min(cols, len(idx)), (h + top) * -(-len(idx) // cols)), bg)
    d = ImageDraw.Draw(out)
    for k, i in enumerate(idx):
        x, y = k % cols * w, k // cols * (h + top)
        out.paste(ims[i], (x, y + top), ims[i])
        if label:
            d.text((x + 3, y), str(min(i * step, total - 1)), fill='#ffffff')
    return out


if __name__ == '__main__':
    sp = sys.argv[1]
    draft = 'draft' in sys.argv
    colours = next((a.split('=')[1] for a in sys.argv if a.startswith('colours=')), 'common')
    step = int(next((a.split('=')[1] for a in sys.argv if a.startswith('step=')), 2))
    names = [a for a in sys.argv[2:] if a in clips(sp)] or list(clips(sp))
    for n in names:
        t0 = time.time()
        fr = frames(sp, n, colours, draft, step)
        sh = contact(sp, n, fr, step=step)
        f = os.path.join(HERE, 'out', sp, 'frames', f'sheet-{n}{"" if colours == "common" else "-" + colours}.png')
        sh.save(f)
        print('%-14s %3d frames, %3d drawn, %4.0f s  %s' % (n, len(fr), len({a for a, _ in fr}), time.time() - t0, sh.size), flush=True)
