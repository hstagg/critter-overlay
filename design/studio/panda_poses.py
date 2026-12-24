"""The panda's key poses, and a sheet of them:  python design/studio/panda_poses.py OUT.png [name ...]

Places are in its own frame: X its own left, Y up, Z ahead. See panda_model.py."""
from panda_model import SIT, STAND

LOAF = dict(                                                            # down on its tummy, awake, chin just off its paws
    STAND, yaw=68.0, hip=(0, 45, -30), hip_p=-1.0, chest=(0, 43, 25), chest_p=1.0, belly=0.0, broad=1.12, fat=1.02, head=(0, 84, 68), hyaw=26.0, hpitch=6.0,
    fl=(25, 0, 72), fr=(-25, 0, 72), fl_w=-10.0, fr_w=-10.0, bl=(40, 0, -34), br=(-40, 0, -34), bl_w=24.0, br_w=24.0,
)
NAP = dict(LOAF, hip=(0, 44, -30), chest=(0, 41, 25), head=(0, 68, 70), hyaw=28.0, hpitch=0.0, hroll=5.0, lid_l=1.0, lid_r=1.0, cheek=0.35, ear_l=-6.0, ear_r=-6.0, fat=1.03)
HELD = dict(                                                            # by the scruff: its head sunk in its shoulders, everything else hanging
    SIT, yaw=22.0, y=24.0, hip=(0, 48, 2), hip_p=84.0, chest=(0, 100, 0), chest_p=88.0, broad=1.14, fat=1.02, head=(0, 140, 16), hyaw=10.0, hpitch=3.0,
    fl=(62, 74, 24), fr=(-62, 74, 24), fl_p=-44.0, fr_p=-44.0, fl_w=16.0, fr_w=16.0, elbow=(1.0, -0.4, -0.1),
    bl=(24, -12, 14), br=(-24, -12, 14), bl_p=-26.0, br_p=-26.0, bl_w=6.0, br_w=6.0, knee=(0.4, 0.2, 1.0), ear_l=-8.0, ear_r=-8.0, wide=1.06,
)
AIR = dict(                                                             # a ball: chin in, four paws in. The game turns the picture
    SIT, yaw=24.0, y=22.0, hip=(0, 40, -6), hip_p=52.0, chest=(0, 82, -4), chest_p=108.0, broad=1.26, fat=1.04, head=(0, 112, 26), hyaw=14.0, hpitch=-6.0,
    fl=(34, 56, 46), fr=(-34, 56, 46), fl_p=-40.0, fr_p=-40.0, bl=(30, 14, 46), br=(-30, 14, 46), bl_p=64.0, br_p=64.0, ear_l=-22.0, ear_r=-22.0, wide=1.12, mouth=0.25, grin=0.0,
)
WALL = dict(                                                            # hugging the wall to its right, belly to it, head up
    STAND, yaw=90.0, hip=(0, 50, 10), hip_p=82.0, chest=(0, 104, 6), chest_p=80.0, broad=1.06, belly=0.0, head=(0, 152, -12), hyaw=32.0, hpitch=8.0,
    fl=(26, 138, 66), fr=(-26, 112, 66), fl_p=88.0, fr_p=88.0, fl_w=-10.0, fr_w=-10.0, bl=(28, 14, 66), br=(-28, 34, 66), bl_p=88.0, br_p=88.0,
    elbow=(0.8, -0.8, 0.0), knee=(1.0, 0.4, 0.0), ear_l=-6.0, ear_r=-6.0,
)
ALL = dict(stand=STAND, sit=SIT, loaf=LOAF, nap=NAP, held=HELD, air=AIR, wall=WALL)


def sheet(poses, out, cols=4, zoom=3, look='common', version=''):
    import kit as K
    import panda_model as M
    from kit_out import _font, gate
    from PIL import Image, ImageDraw
    k = K.PX * zoom
    w, h = int(300 * k), int(262 * k)
    names = list(poses)
    sh = Image.new('RGBA', (w * cols, h * -(-len(names) // cols)), (38, 32, 48, 255))
    d = ImageDraw.Draw(sh)
    for i, n in enumerate(names):
        with gate(quiet=True):
            g = K.solve(M.model(poses[n], version))
        im = K.colour(g, M.LOOKS[look], zoom)
        gx, gy = w * (i % cols) + w // 2, h * (i // cols) + h - int(28 * k)
        d.line((gx - w * 0.45, gy, gx + w * 0.45, gy), fill=(96, 86, 112, 255))
        x, y = round(gx + g.x0 * k), round(gy - g.y1 * k)
        sh.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
        d.text((gx - w * 0.47, gy - h + int(30 * k)), n, fill=(230, 220, 235, 255), font=_font(18))
    sh.convert('RGB').save(out)


if __name__ == '__main__':
    import sys
    sheet({n: ALL[n] for n in (sys.argv[2:] or ALL)}, sys.argv[1])
