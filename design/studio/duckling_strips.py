"""Stack clips' sheets into one picture to look at: python strips.py turtle 1.0 walk turn ..."""
import sys
from PIL import Image

sp, k = sys.argv[1], float(sys.argv[2])
a = [Image.open(f'out/{sp}/frames/sheet-{n}.png') for n in sys.argv[3:]]
s = Image.new('RGB', (max(i.width for i in a), sum(i.height for i in a)))
y = 0
for i in a:
    s.paste(i, (0, y))
    y += i.height
s = s.resize((int(s.width * k), int(s.height * k)), Image.LANCZOS)
s.save(f'out/{sp}/frames/look.png')
print(s.size)
