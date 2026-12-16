"""Dragon, studio round 2: remixes of round 1's C, the Hatchling.

Design pick (2026-12-16): C, a huge head, tiny wings and a bit of eggshell
still on top. Six options along that line, varying the wings, the shell,
the horns, a touch of personality and the colour. The colours not picked
can become its secret colours.

    python design/studio/dragon_r2.py   ->  design/studio/out/dragon-r2/
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE
from dragon_r1 import OPTIONS as R1, front, side, render

C = R1['C']
MINT = dict(coat='#A9E2BC', coat_dk='#86C99E', belly='#FFF1CC', belly_ln='#E6CC98', wing='#F7C3D6', muzzle='#C9EFD5', horn='#FFF1CC')
LILAC = dict(coat='#CDB9F1', coat_dk='#B19DE0', belly='#FBE4F0', belly_ln='#E8BCD3', wing='#F3B4D4', muzzle='#E2D5F8', horn='#FFF3D9')

OPTIONS = {
    'A': dict(C, name='As picked', note='Round 1 C unchanged, for comparison.'),
    'B': dict(C, name='Flapper', note='Wings grown to full size, so it can flutter when thrown.', wing_k=1.3),
    'C': dict(C, name='No shell', note='The shell gone, the horns a little longer.', shell=False, horn_h=28),
    'D': dict(C, name='Cheeky', note='The shell, plus a tiny fang and a puff of smoke.', fang=True, smoke=True),
    'E': dict(C, **LILAC, name='Lilac hatchling', note='The same shape in the app\'s purple.'),
    'F': dict(C, **MINT, name='Chubby mint', note='Mint, a rounder body and a slightly smaller head.',
              head=(160, 116, 70, 58), body_w=50, side_body=(184, 198, 56, 36), side_head=(114, 142, 50, 45)),
}


def build(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    pairs = []
    for key, o in OPTIONS.items():
        for view, s in (('front', front(o)), ('side', side(o))):
            sp = f'{out_dir}/dragon-r2-{key}-{view}.svg'
            with open(sp, 'w') as fh:
                fh.write(s)
            pairs.append((sp, sp[:-4] + '.png'))
    render(pairs, os.path.join(tempfile.gettempdir(), 'dragon_r2_render.log'))


if __name__ == '__main__':
    build(HERE + '/out/dragon-r2')
