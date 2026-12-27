"""Look at drawn clips: python strips.py duckling OUT.png [w=1900] [n=14] [look=common] clip[:every] ...  One row a clip, on the floor line, true to where the window goes."""
import importlib, sys, os
import kit as K, kit_out as O
from PIL import Image, ImageDraw
sp, out = sys.argv[1:3]; W, N, look, k, rows = 1900, 14, None, 0.62, []
m = importlib.import_module(sp if '_' in sp else sp + '_clips')
for a in sys.argv[3:]:
    if a[:2] == 'w=': W = int(a[2:]); continue
    if a[:2] == 'n=': N = int(a[2:]); continue
    if a[:2] == 'k=': k = float(a[2:]); continue
    if a[:5] == 'look=': look = a[5:]; continue
    c, _, ev = a.partition(':'); rows.append((c, int(ev or 0)))
look = look or list(m.LOOKS)[0]
ims = []
for c, ev in rows:
    d = O.out_dir(m, 'frames', look, c, 'x3'); n = m.CLIPS[c].n
    ev = ev or max(1, -(-n // N)); ks = list(range(0, n, ev))
    if ks[-1] != n - 1 and not m.CLIPS[c].loop: ks.append(n - 1)
    rs = [O._old(m, c, i) for i in ks]; ks, rs = [i for i, r in zip(ks, rs) if r], [r for r in rs if r]
    if not rs: print('not drawn:', c); continue
    b = [min(r['box'][0] for r in rs), min(r['box'][1] for r in rs), max(r['box'][2] for r in rs), max(r['box'][3] for r in rs)]
    s = K.PX * 3
    cell = (int((b[2] - b[0]) * s) + 2, int((b[3] - b[1]) * s) + 2)
    per = max(1, int(W / (cell[0] * k)))
    S = Image.new('RGB', (cell[0] * min(per, len(ks)), (cell[1] + 14) * -(-len(ks) // per)), '#7f8794'); D = ImageDraw.Draw(S)
    for j, (i, r) in enumerate(zip(ks, rs)):
        x, y = j % per * cell[0], j // per * (cell[1] + 14) + 14
        im = Image.open(d + f'/{i:03d}.png').convert('RGBA')
        yf = y + (b[3]) * s
        D.line([x, yf, x + cell[0], yf], fill='#6d7480')
        S.paste(im, (int(x + (r['box'][0] - b[0]) * s), int(y + (b[3] - r['box'][3]) * s)), im)
        D.text((x + 3, y - 13), f'{c if j == 0 else ""} {i}', fill='white')
    ims.append(S.resize((int(S.width * k), int(S.height * k)), Image.LANCZOS))
T = Image.new('RGB', (max(i.width for i in ims), sum(i.height for i in ims)), '#7f8794'); y = 0
for i in ims: T.paste(i, (0, y)); y += i.height
T.save(out); print(T.size)
