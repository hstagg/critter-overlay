"""Old beside new, large: python panda_side.py OUT.png OLD_DIR"""
import sys
import panda_look as L, panda_model as M
from PIL import Image
out, SP = sys.argv[1:3]
old = [Image.open(f'{SP}/panda-{k}.png').convert('RGBA') for k in ('sit', 'walk')]
B = (-150, -20, 150, 270)
ims = [L.draw(M.SIT, 2.0, B), L.draw(dict(M.STAND, head=M.WALKHEAD), 2.0, B)]
s = Image.new('RGBA', (2400, 580), L.BG)
for i, m in enumerate([old[0], ims[0], old[1], ims[1]]):
    s.alpha_composite(m, (i * 600, 0))
s.save(out)
