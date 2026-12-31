"""The kitten's key poses, and a sheet of them:  python design/studio/kitten_poses.py OUT.png [name ...]

Places are in its own frame: X its own left, Y up, Z ahead. See kitten_model.py."""
from kitten_model import SIT, STAND

LOAF = dict(                                                            # chest down between the elbows, paws drawn in; as much of it as sitting (transition.py)
    SIT, yaw=0.0, fit=36.0, fat=0.92, broad=1.6, hip=(0, 38, -22), hip_p=4.0, chest=(0, 39, 10), chest_p=40.0, belly=-1.0, head=(0, 114, 25), hyaw=0.0, hpitch=5.0,
    fl=(13, 0, 38), fr=(-13, 0, 38), bl=(54, 0, -12), br=(-54, 0, -12), bl_w=14.0, br_w=14.0, tail=(-62, -34, 2, 4), tail_w=(60, 80, 112, 150), tail_k=1.3,
)
NAP = dict(
    LOAF, yaw=58.0, fit=30.0, fat=1.02, broad=1.0, hip=(-6, 42, -30), hip_p=0.0, hip_w=-6.0, chest=(0, 40, 22), chest_p=-4.0, chest_w=8.0, head=(18, 80, 40), hyaw=16.0,
    hpitch=-7.0, hroll=9.0, lid_l=1.0, lid_r=1.0, tail=(-62, -34, 2, 4), tail_w=(64, 100, 156, 200), tail_k=1.0, ear_l=-8.0, ear_r=-6.0, fl=(13, 0, 66), fr=(-15, 0, 60), bl=(34, 0, -14), br=(-32, 0, 4), heel=0.5,      # its chin on its paws
)
CROUCH = dict(                                                          # a hunter's: low behind as well, knees folded, shoulder blades up, chin just clear
    STAND, yaw=64.0, hip=(0, 57, -44), hip_p=-6.0, chest=(0, 42, 4), chest_p=-4.0, belly=0.0, head=(0, 91, 76), hyaw=40.0, hpitch=1.0,
    fl=(26, 0, 74), fr=(-34, 0, 86), bl=(24, 0, -52), br=(-24, 0, -38), tail=(4, -6, -2, 10), wide=1.12, ear_l=12.0, ear_r=12.0, ear_wl=12.0, ear_wr=12.0,
    lid_l=0.17, lid_r=0.17,
)
LAUNCH = dict(                                                          # full stretch in the air
    STAND, y=0.0, hip=(0, 66, -46), hip_p=16.0, chest=(0, 86, 32), chest_p=20.0, head=(-12, 146, 34), hyaw=42.0, hpitch=6.0,
    fl=(20, 84, 116), fr=(-20, 74, 130), fl_p=16.0, fr_p=16.0, bl=(18, 48, -112), br=(-18, 38, -120), bl_p=-122.0, br_p=-122.0,
    tail=(8, 0, 4, 20), wide=1.14, ear_l=-28.0, ear_r=-28.0,
)
BOW = dict(
    STAND, hip=(0, 76, -30), hip_p=-24.0, chest=(0, 36, 28), chest_p=-18.0, belly=-6.0, head=(0, 84, 58), hyaw=30.0, hpitch=14.0,
    fl=(18, 0, 74), fr=(-18, 0, 86), tail=(70, 80, 84, 50), lid_l=1.0, lid_r=1.0, mouth=0.9, ear_l=-10.0, ear_r=-10.0,
)
GROOM = dict(                                                           # head bent down to a raised paw
    SIT, chest=(3, 71, 8), head=(6, 128, 22), hyaw=-8.0, hpitch=-8.0, hroll=-7.0, fr=(-6, 63, 91), fr_p=62.0, fr_w=-14.0, fr_e=1.0, lid_l=1.0, lid_r=1.0,
    tongue=0.8,
)
SCRATCH = dict(
    SIT, yaw=12.0, lean=12.0, hip=(4, 44, -14), chest=(10, 70, 8), head=(14, 130, 22), hyaw=14.0, hroll=26.0, hpitch=2.0,
    br=(-80, 100, 34), br_p=70.0, br_w=20.0, knee=0.9, lid_l=1.0, lid_r=1.0, happy=0.0, ear_r=-16.0,
)
HELD = dict(
    SIT, yaw=16.0, y=26.0, heel=0.0, fit=36.0, fat=1.05, hip=(0, 34, 2), hip_p=66.0, chest=(0, 82, 0), chest_p=84.0, head=(0, 146, 16), hyaw=6.0, hpitch=2.0,
    fl=(27, 44, 38), fr=(-25, 33, 40), fl_p=-52.0, fr_p=-46.0, fl_w=18.0, fr_w=18.0, bl=(26, -10, 26), br=(-26, -10, 26), bl_p=-24.0, br_p=-24.0,
    tail=(-70, -50, -10, 40), tail_w=(30, 40, 50, 60), wide=1.08,
)
WALL = dict(                                                            # hugging it: every sole on the wall, 92 ahead; the head leans back
    STAND, yaw=90.0, hip=(0, 48, 38), hip_p=84.0, chest=(0, 104, 30), chest_p=84.0, belly=0.0, head=(0, 162, -6), hyaw=30.0, hpitch=14.0,
    fl=(20, 146, 92), fr=(-20, 126, 92), fl_p=90.0, fr_p=90.0, bl=(22, 14, 92), br=(-22, 34, 92), bl_p=90.0, br_p=90.0,
    tail=(-26, -12, 12, 44), tail_w=(0, 0, 0, 0), ear_l=-8.0, ear_r=-8.0,
)
AIR = dict(                                                             # falling, right way up, legs spread, tail for balance
    STAND, yaw=78.0, y=6.0, hip=(0, 66, -34), hip_p=4.0, chest=(0, 70, 26), chest_p=10.0, belly=4.0, head=(0, 138, 44), hyaw=26.0, hpitch=2.0,
    fl=(34, 28, 58), fr=(-34, 24, 66), fl_p=-20.0, fr_p=-20.0, bl=(34, 18, -66), br=(-34, 14, -56), bl_p=-34.0, br_p=-34.0,
    tail=(50, 74, 86, 70), wide=1.24, ear_l=-16.0, ear_r=-16.0,
)
ALL = dict(stand=STAND, sit=SIT, loaf=LOAF, nap=NAP, crouch=CROUCH, launch=LAUNCH, bow=BOW, groom=GROOM, scratch=SCRATCH, held=HELD, wall=WALL, air=AIR)


def sheet(poses, out, cols=4, zoom=3, look='common'):
    import kit as K
    import kitten_model as M
    from kit_out import _font
    from PIL import Image, ImageDraw
    k, w, h = K.PX * zoom, 440, 380
    names = list(poses)
    sh = Image.new('RGBA', (w * cols, h * -(-len(names) // cols)), (38, 32, 48, 255))
    d = ImageDraw.Draw(sh)
    for i, n in enumerate(names):
        g = K.solve(M.model(poses[n]))
        im = K.colour(g, M.LOOKS[look], zoom)
        gx, gy = w * (i % cols) + w // 2, h * (i // cols) + h - 34
        d.line((gx - 200, gy, gx + 200, gy), fill=(96, 86, 112, 255))
        x, y = round(gx + g.x0 * k), round(gy - g.y1 * k)
        sh.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
        d.text((gx - 210, gy - 340), n, fill=(230, 220, 235, 255), font=_font(18))
    sh.convert('RGB').save(out)


if __name__ == '__main__':
    import os
    import sys
    os.environ.setdefault('KIT_QUICK', '1')
    sheet({n: ALL[n] for n in (sys.argv[2:] or ALL)}, sys.argv[1])
