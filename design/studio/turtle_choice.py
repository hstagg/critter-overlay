"""The choice sheet for the turtles' head, and its film. A: the head stays one size (the bigger doorway). B: the head grows as it comes out (the way of 24 December).
    python turtle_choice.py turtle|hatchling sheet 0,28,.. out.png        python turtle_choice.py turtle|hatchling film out.mp4
B's pictures are drawn with TURTLE_HEAD=old and lie in out/<species>/film/old/<clip>/x3, each with its box in a .json."""
import importlib, json, os, subprocess, sys

from PIL import Image, ImageDraw, ImageFont

import kit_out as O

NAME, WHAT = sys.argv[1:3]
M = importlib.import_module({'turtle': 'turtle_clips', 'hatchling': 'turtle_hatchling'}[NAME])
OUT, LOOK = {'turtle': ('out/turtle', 'common'), 'hatchling': ('out/turtle-hatchling', 'hatchling')}[NAME]
WHO = {'turtle': 'turtle', 'hatchling': 'baby turtle'}[NAME]
F = lambda n, b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), n)
BG, INK, DIM = (39, 33, 48), (240, 236, 246), (168, 158, 184)
LABEL = {'A': 'A:  the head stays one size (bigger doorway)', 'B': 'B:  the head grows as it comes out (small doorway)'}
rec = lambda c, k: json.load(open(f'{OUT}/frames/_rec/{c}/{k:03d}.json'))
s = rec('tuck_in', 0)['px'] * 3


def put(way, c, k, scale, W=170, up=170, low=24):
    """The picture with its middle and its floor always in the same place; scale 3 as drawn, 1 real size."""
    d = f'{OUT}/frames/{LOOK}/{c}/x3' if way == 'A' else f'{OUT}/film/old/{c}/x3'
    b = rec(c, k)['box'] if way == 'A' else json.load(open(f'{d}/{k:03d}.json'))
    im, C = Image.open(f'{d}/{k:03d}.png').convert('RGBA'), Image.new('RGBA', (int(2 * W * s), int((up + low) * s)))
    C.paste(im, (round(W * s + b[0] * s), round(up * s - b[3] * s)), im)
    return C if scale == 3 else C.resize((round(C.width * scale / 3), round(C.height * scale / 3)), Image.LANCZOS)


def sheet(picks, out):
    big, small = ({w: [put(w, 'peek_slow', k, z) for k in picks] for w in 'AB'} for z in (3, 1))
    (cw, ch), (sw, sh), m = big['A'][0].size, small['A'][0].size, 30
    P = Image.new('RGB', (2 * m + cw * len(picks), 80 + 2 * (90 + ch + sh)), BG)
    d, y = ImageDraw.Draw(P), 80
    d.text((m, 18), f"The {WHO}'s head as it comes out of the shell: which one?", font=F(28, True), fill=INK)
    for w in 'AB':
        d.text((m, y), LABEL[w], font=F(24, True), fill=INK)
        y += 42
        for i in range(len(picks)):
            P.paste(big[w][i], (m + cw * i, y), big[w][i])
            P.paste(small[w][i], (m + cw * i + (cw - sw) // 2, y + ch), small[w][i])
        d.text((m, y + ch + 4), 'real size', font=F(16), fill=DIM)
        y += ch + sh + 48
    P.save(out)
    print(P.size)


def film(out):
    seq = []
    for c in ('tuck_in', 'peek_slow'):
        C = M.CLIPS[c]
        ks = [k for k in range(C.n) if os.path.exists(f'{OUT}/film/old/{c}/x3/{k:03d}.json')]
        for i, k in enumerate(ks):
            seq += [(c, k)] * max(1, round(((C.at[ks[i + 1]] if i + 1 < len(ks) else C.end + 1) - C.at[k]) * 30 / O.TICK))
        seq += [(c, ks[-1])] * 20
    seq = [seq[0]] * 20 + seq
    a, b = put('A', *seq[0], 3), put('A', *seq[0], 1)
    W, H = 2 * a.width + 40, a.height + b.height + 130
    W, H = W + W % 2, H + H % 2
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '16',
                          '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for speed, times in (('normal speed', 1), ('half speed', 2)):
        last = None
        for q in seq:
            if q != last:
                P, last = Image.new('RGB', (W, H), BG), q
                d = ImageDraw.Draw(P)
                for i, w in enumerate('AB'):
                    x, (n, t) = i * (a.width + 40), LABEL[w].split(' (')[0].split(':  ')
                    d.text((x + 16, 10), f'{n}:  {t}', font=F(19, True), fill=INK)
                    u, v = put(w, *q, 3), put(w, *q, 1)
                    P.paste(u, (x, 46), u)
                    P.paste(v, (x + (u.width - v.width) // 2, 52 + u.height), v)
                d.text((16, H - 34), speed, font=F(17), fill=DIM)
                P = P.tobytes()
            for _ in range(times):
                p.stdin.write(P)
    p.stdin.close()
    print(p.wait(), W, H, len(seq) / 10, 's')


sheet([int(k) for k in sys.argv[3].split(',')], sys.argv[4]) if WHAT == 'sheet' else film(sys.argv[3])
