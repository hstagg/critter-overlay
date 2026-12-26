"""The rabbit's key poses and its hop, which is where its standing pose comes from (rabbit_study.md 3.0 to 3.3).

Places are in its own frame: X its own left, Y up, Z ahead. See rabbit_model.py."""
import math

import numpy as np

from kit_out import keyed
from rabbit_model import HW, SIT, mirror

# --- the hop: gather, reach, rock over the paws, tuck the feet in, sit. In head-widths from where the hind toes began: hips, chest, back's
# roundness, head, its pitch, near ear's lean, near paw (lands second), far paw (first), hind toes, their heel's lift, tail.
HOP = [
    (-.18, .27, .14, .28, 50, .24, .80, 4, -12, .18, .00, .10, .00, .00, .00, 0, 34),
    (-.16, .25, .14, .27, 52, .25, .79, 4, -13, .18, .00, .10, .00, .00, .00, 0, 31),
    (-.15, .24, .15, .25, 55, .26, .78, 5, -15, .18, .00, .10, .00, .00, .00, 0, 28),
    (-.14, .24, .18, .27, 45, .28, .78, 7, -18, .18, .00, .13, .03, .00, .00, 0, 27),
    (-.11, .27, .24, .34, 32, .33, .80, 9, -22, .23, .06, .25, .12, .00, .00, 15, 30),
    (-.06, .32, .33, .42, 18, .42, .84, 10, -28, .36, .16, .38, .19, .00, .00, 35, 36),
    (.00, .39, .44, .49, 5, .53, .87, 9, -34, .53, .21, .52, .22, .00, .00, 46, 46),
    (.08, .45, .53, .52, -5, .63, .89, 7, -38, .70, .23, .67, .21, -.03, .03, 72, 56),
    (.16, .50, .62, .50, -8, .72, .88, 4, -38, .85, .20, .80, .13, -.16, .15, 112, 62),
    (.25, .54, .70, .45, 8, .80, .85, 1, -34, .97, .11, .94, .00, -.19, .27, 140, 60),
    (.35, .55, .76, .38, 28, .87, .81, -2, -26, 1.02, .00, .94, .00, .03, .32, 128, 52),
    (.46, .54, .80, .33, 48, .92, .78, -4, -16, 1.02, .00, .94, .00, .42, .29, 78, 44),
    (.55, .48, .84, .30, 62, .96, .77, -4, -6, 1.02, .00, .94, .00, .69, .17, 34, 36),
    (.60, .39, .89, .29, 64, 1.00, .76, -2, 1, 1.02, .00, .94, .00, .81, .06, 6, 28),
    (.64, .31, .93, .29, 58, 1.04, .77, 0, 3, 1.02, .00, .94, .00, .84, .00, 0, 26),
    (.65, .26, .96, .28, 54, 1.07, .78, 2, -4, 1.02, .00, .94, .00, .84, .00, 0, 30),
]
GO = (.010, .010, .020, .045, .070, .085, .085, .085, .085, .080, .075, .065, .050, .035, .025, .015)
HOP_T, FAR = 0.8, 0.84
ALONG = (0, 2, 5, 9, 11, 13)


def _rows():
    rows = [list(r) for r in HOP]
    rows.append([v + (FAR if i in ALONG else 0) for i, v in enumerate(HOP[0])])
    return rows


_t = np.linspace(0, HOP_T, 17)
_body = keyed([(t, dict(q=tuple(r))) for t, r in zip(_t, _rows())])
_gone = keyed([(t, dict(q=(g,))) for t, g in zip(_t, np.concatenate([[0], np.cumsum(GO)]))])


def gone(t):
    """How far a hop has carried it by time t, in units; hops follow each other."""
    n, r = divmod(t, HOP_T)
    return HW * (n * FAR + (_gone(r)['q'][0] if r > 1e-9 else 0.0))


def hop(t, yaw=90.0, hyaw=34.0, base=None, big=1.0):
    r = t % HOP_T if t < HOP_T - 1e-9 or t > HOP_T + 1e-9 else 0.0
    q, s = _body(r)['q'], gone(r)
    z = lambda x: x * HW + 8 - s
    late = _body(max(0.0, r - 0.05))['q'][8]                               # the far ear a frame behind
    splay = 6 + 7 * math.exp(-((r - 0.70) / 0.09) ** 2)
    whip = -13 * math.exp(-((r - 0.33) / 0.10) ** 2) + 12 * math.exp(-((r - 0.62) / 0.08) ** 2)
    wide = 4 * math.exp(-((r - 0.60) / 0.12) ** 2)
    p = dict(base or SIT)
    p.update(yaw=yaw, hip=(0, q[1] * HW, z(q[0])), chest=(0, q[3] * HW, z(q[2])), hunch=q[4], head=(0, q[6] * HW, z(q[5])), hpitch=float(q[7]), hyaw=hyaw,
             fr=(-10, q[10] * HW, z(q[9])), fl=(10, q[12] * HW, z(q[11])), br=(-23 - wide, q[14] * HW, z(q[13]) - 12), bl=(23 + wide, q[14] * HW, z(q[13]) - 12),
             fr_p=_paw(q[10]), fl_p=_paw(q[12]), bl_p=-q[15], br_p=-q[15], bl_w=3.0, br_w=3.0, tail=q[16], ear_r=q[8] + 3, ear_l=late, ear_wl=splay, ear_wr=splay,
             ear_bl=-6 + whip, ear_br=-6 + whip)
    return p


def _paw(h):
    return -150.0 * h


STAND = hop(0.0)
BACK = mirror(STAND)
LOAF = dict(                                                            # paws under, a warm bun
    SIT, yaw=16.0, fat=1.10, broad=1.38, hip=(0, 33, -16), chest=(0, 31, 15), hunch=30.0, head=(3, 85, 25), hyaw=4.0, hpitch=5.0, fl=(12, 0, 35), fr=(-12, 0, 35),
    bl=(30, 0, -8), br=(-30, 0, -8), tail=22.0, ear_l=-26.0, ear_r=-30.0, ear_wl=16.0, ear_wr=20.0, ear_bl=-8.0, ear_br=-8.0,
)
NAP = dict(                                                             # today's: chin down, ears laid out to the sides
    LOAF, hip=(0, 32, -16), chest=(0, 29, 16), head=(4, 61, 30), hyaw=8.0, hpitch=-3.0, hroll=5.0, lid_l=1.0, lid_r=1.0, fat=1.12, broad=1.60, fl=(14, 0, 40), fr=(-14, 0, 40),
    ear_l=-22.0, ear_r=-26.0, ear_wl=78.0, ear_wr=82.0, ear_bl=-6.0, ear_br=-6.0,
)
FLOPPED = mirror(dict(                                                   # thrown down on its side, out cold: the whole of it rolled over, but for its head
    SIT, roll=-78.0, x=42.0, y=35.0, hip=(0, 30, 0), chest=(2, 74, 4), hunch=20.0, fat=1.04, head=(6, 113, 18), hyaw=6.0, hpitch=2.0, hroll=-64.0, lid_l=1.0, lid_r=1.0, happy=1.0,
    fl=(12, 52, 44), fr=(-6, 58, 46), fl_p=20.0, fr_p=20.0, bl=(20, -40, 16), br=(-13, -32, 12), bl_p=-84.0, br_p=-76.0, ear_l=-20.0, ear_r=-24.0, ear_wl=-6.0, ear_wr=40.0, tail=0.0,
))
LOOKOUT = dict(                                                         # up on its haunches like a skittle, paws hanging
    SIT, hip=(0, 34, 0), chest=(0, 78, 5), hunch=6.0, head=(0, 140, 9), hpitch=5.0, fl=(13, 70, 40), fr=(-13, 68, 40), fl_p=10.0, fr_p=10.0,
    tail=-6.0, ear_l=0.0, ear_r=-2.0, ear_wl=6.0, ear_wr=8.0, ear_bl=0.0, ear_br=0.0,
)
CROUCH = dict(                                                          # a stone: flat, ears down its back, eyes wide
    STAND, hip=(0, 30, -20), chest=(0, 27, 22), hunch=26.0, head=(0, 66, 40), hyaw=38.0, hpitch=2.0, ear_l=-78.0, ear_r=-82.0, ear_wl=10.0, ear_wr=12.0,
    ear_bl=0.0, ear_br=0.0, wide=1.14, worry=0.8, tail=20.0,
)
BOW = dict(
    STAND, hip=(0, 55, -18), chest=(0, 24, 34), hunch=-10.0, head=(0, 64, 48), hyaw=32.0, hpitch=12.0, fl=(10, 0, 62), fr=(-10, 0, 72), tail=62.0,
    ear_l=-28.0, ear_r=-32.0, ear_wl=14.0, ear_wr=17.0,
)
HELD = dict(                                                            # hung from the scruff like a wet sock
    SIT, yaw=16.0, hyaw=6.0, y=4.0, hip=(0, 52, 2), chest=(0, 98, 0), hunch=14.0, head=(0, 145, 14), hpitch=0.0, fl=(9, 78, 32), fr=(-9, 76, 32),
    fl_p=-14.0, fr_p=-14.0, bl=(15, 2, 20), br=(-15, 2, 18), bl_p=-30.0, br_p=-36.0, sunk=1.0, tail=0.0, ear_l=-26.0, ear_r=-30.0, ear_wl=20.0, ear_wr=22.0,
    ear_bl=-14.0, ear_br=-14.0, wide=1.08, worry=0.45,
)
AIR = dict(                                                             # ears up, paws out, waiting for the floor
    STAND, yaw=72.0, hyaw=26.0, y=20.0, hip=(0, 48, -20), chest=(0, 45, 22), hunch=10.0, head=(0, 108, 34), hpitch=-1.0, fl=(17, 6, 44), fr=(-17, 2, 48),
    fl_p=12.0, fr_p=12.0, bl=(22, 22, -62), br=(-22, 18, -56), bl_p=-130.0, br_p=-130.0, tail=60.0, ear_l=4.0, ear_r=2.0, ear_wl=12.0, ear_wr=14.0,
    ear_bl=4.0, ear_br=4.0, wide=1.14, worry=1.0,
)
WALL = dict(                                                            # the wall is at Z 84, its whole foot on it, leaning back to see where it is going
    STAND, yaw=90.0, hyaw=30.0, hip=(0, 48, 30), chest=(0, 84, 34), hunch=30.0, head=(0, 138, 4), hpitch=16.0, hroll=-4.0, fl=(12, 116, 84), fr=(-14, 108, 84), fl_p=90.0, fr_p=90.0,
    bl=(22, 44, 82), br=(-22, 40, 82), bl_p=90.0, br_p=90.0, tail=-30.0, ear_l=-20.0, ear_r=-24.0, ear_bl=-10.0, ear_br=-10.0,
)
POSES = dict(flopped=FLOPPED, stand=STAND, sit=SIT, loaf=LOAF, nap=NAP, held=HELD, air=AIR, wall=WALL, lookout=LOOKOUT, crouch=CROUCH, bow=BOW, back=BACK)
