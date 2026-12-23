"""The unicorn's turnaround, or old beside new: python unicorn_look.py turn|side OUT.png [OLD_DIR]"""
import sys
import panda_solid as S
import unicorn_model as U
from panda_look import grid, BG
from PIL import Image


def draw(p, px=0.9, box=(-140, -26, 140, 225), variant='lavender'):
    g, rec = U.build(p, variant)
    f = S.Frame(g, px, box)
    return U.dress(f.paint(*U.palette(variant)), f, p, rec, variant)


if __name__ == '__main__':
    if sys.argv[1] == 'turn':
        grid([draw(dict(U.STAND, yaw=y)) for y in (0, 45, 90, 135, 180, 225, 270, 315)], 8, sys.argv[2])
    else:
        old = [Image.open(f'{sys.argv[3]}/unicorn-lavender-{k}.png').convert('RGBA') for k in ('sit', 'walk')]
        B = (-150, -20, 150, 270)
        ims = [old[0], draw(U.SIT, 2.0, B), old[1], draw(dict(U.STAND, head=(18, 0, 0)), 2.0, B)]
        grid(ims, 4, sys.argv[2])
