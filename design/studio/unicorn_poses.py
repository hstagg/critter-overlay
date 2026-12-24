"""The unicorn's key poses, and a sheet of them:  python design/studio/unicorn_poses.py OUT.png [name ...]

Places are in its own frame: X its own left, Y up, Z ahead; the front hooves stay near z = 34 in every pose on the
ground, so nothing slides between them. See unicorn_model.py."""
from unicorn_model import SIT, STAND

LOAF = dict(                                                            # down, legs folded, head up: a horse at rest
    STAND, yaw=66.0, hip=(0, 28, -28), hip_p=0.0, chest=(0, 29, 25), chest_p=2.0, belly=-1.0, head=(0, 102, 58), hyaw=24.0, hpitch=4.0, fat=1.03,
    fl=(15, 3, 30), fr=(-15, 3, 26), fl_p=-78.0, fr_p=-78.0, bl=(24, 1, -4), br=(-24, 1, -8), bl_w=10.0, br_w=10.0, tail=(6.0, -18.0),
)
NAP = dict(LOAF, chest=(0, 27, 25), chest_p=-3.0, head=(0, 62, 76), fl=(30, 0, 103), fr=(-30, 0, 103), fl_p=0.0, fr_p=0.0, fl_w=8.0, fr_w=8.0, hyaw=26.0, hpitch=-3.0, hroll=5.0, lid_l=1.0, lid_r=1.0, ear_l=-8.0, ear_r=-8.0, ear_wl=22.0, ear_wr=22.0, tail=(2.0, -20.0))
HELD = dict(
    STAND, yaw=52.0, y=26.0, hip=(0, 56, -24), hip_p=14.0, chest=(0, 70, 24), chest_p=16.0, head=(0, 140, 50), hyaw=20.0, hpitch=2.0,
    fl=(13, 14, 40), fr=(-13, 6, 34), fl_p=-28.0, fr_p=-34.0, bl=(14, -10, -24), br=(-14, -6, -34), bl_p=-30.0, br_p=-38.0, tail=(8.0, 0.0), ear_l=-10.0, ear_r=-10.0, wide=1.06,
)
AIR = dict(                                                             # tucked, chin in; the game turns the picture
    STAND, yaw=40.0, y=34.0, hip=(0, 48, -20), hip_p=4.0, chest=(0, 58, 20), chest_p=14.0, belly=3.0, head=(0, 112, 42), hyaw=18.0, hpitch=-6.0,
    fl=(13, 30, 40), fr=(-13, 24, 36), fl_p=-50.0, fr_p=-54.0, bl=(15, 10, -4), br=(-15, 12, -8), bl_p=-20.0, br_p=-20.0, tail=(30.0, 14.0), ear_l=-18.0, ear_r=-18.0, wide=1.12, mouth=0.25, grin=0.0,
)
WALL = dict(                                                            # up a wall to its right, a hoof's width off it
    STAND, yaw=90.0, hip=(0, 52, 4), hip_p=84.0, chest=(0, 104, 6), chest_p=84.0, head=(0, 170, -8), hyaw=30.0, hpitch=6.0,
    fl=(12, 124, 62), fr=(-12, 104, 62), fl_p=90.0, fr_p=90.0, bl=(13, 6, 62), br=(-13, 26, 62), bl_p=90.0, br_p=90.0, tail=(-34.0, 0.0), floor=0.0, ear_l=-8.0, ear_r=-8.0,
)
REAR = dict(                                                            # the levade: haunches deep, forelegs folded, head over its hind feet
    STAND, yaw=74.0, hip=(0, 47, -26), hip_p=38.0, chest=(0, 84, 12), chest_p=44.0, belly=0.0, head=(0, 158, 14), hyaw=32.0, hpitch=8.0,
    fl=(13, 78, 48), fr=(-13, 70, 54), fl_p=-62.0, fr_p=-40.0, bl=(15, 0, -20), br=(-15, 0, -11), tail=(26.0, 0.0), mane=(22.0, 0.0), ear_l=8.0, ear_r=8.0,
)
STRETCH = dict(                                                         # forelegs out, croup high, chin along them
    STAND, hip=(0, 66, -38), hip_p=-16.0, chest=(0, 45, 14), chest_p=-20.0, belly=-3.0, head=(0, 84, 58), hyaw=30.0, hpitch=16.0,
    fl=(13, 0, 62), fr=(-13, 0, 58), lid_l=1.0, lid_r=1.0, happy=1.0, tail=(58.0, 0.0), ear_l=-14.0, ear_r=-14.0,
)
ALL = dict(stand=STAND, sit=SIT, loaf=LOAF, nap=NAP, held=HELD, air=AIR, wall=WALL, rear=REAR, stretch=STRETCH)


def sheet(poses, out, cols=5, zoom=3, look='common'):
    import kit as K
    import unicorn_model as M
    from kit_out import _font, gate
    from PIL import Image, ImageDraw
    k = K.PX * zoom
    w, h = int(330 * k), int(280 * k)
    names = list(poses)
    sh = Image.new('RGBA', (w * cols, h * -(-len(names) // cols)), (38, 32, 48, 255))
    d = ImageDraw.Draw(sh)
    for i, n in enumerate(names):
        with gate(quiet=True):
            g = K.solve(M.model(poses[n]))
        im = K.colour(g, M.LOOKS[look], zoom)
        gx, gy = w * (i % cols) + w // 2, h * (i // cols) + h - int(28 * k)
        d.line((gx - w * 0.45, gy, gx + w * 0.45, gy), fill=(96, 86, 112, 255))
        x, y = round(gx + g.x0 * k), round(gy - g.y1 * k)
        sh.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
        d.text((gx - w * 0.47, gy - h + int(30 * k)), n, fill=(230, 220, 235, 255), font=_font(16))
    sh.convert('RGB').save(out)


if __name__ == '__main__':
    import sys
    sheet({n: ALL[n] for n in (sys.argv[2:] or ALL)}, sys.argv[1])
