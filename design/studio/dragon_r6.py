"""Dragon, studio round 6: a set of still body shapes for the Noodle's movement.

Design note (2026-12-16): the body should never go straight. It meanders
like a river, coils, and now and then loops over itself (to go straight up,
say). Before any motion is made, the developer picks from numbered stills;
the kept ones become the key poses that the motion is threaded through.

All are round 5's Jade dragon, with a longer body (420 against 320) so a
loop is bigger than the head, in a 400 x 300 frame. Each still is fitted to the frame, so sizes
vary a little between them. Legs hang from the belly on their own; the head
turns to face left when the neck points that way.

    python design/studio/dragon_r6.py   ->  design/studio/out/dragon-r6/
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE
import dragon_r5
from dragon_r5 import OPTIONS, dragon, render, write

dragon_r5.LENGTH = 420           # longer than round 5, so the coils show past the head
dragon_r5.HEAD_FIT = True
dragon_r5.LIZARD = False         # the splayed lizard legs were tried and dropped; back to the earlier legs
dragon_r5.THICK = 1.2            # notes on round 6: a little thicker
dragon_r5.LEGS = dict(thigh=25, shin=21, hip=12.5, knee=7.6, knee2=7.0, ankle=3.6)   # longer; thick thighs tapering to a slim shin
dragon_r5.W, dragon_r5.H = 400, 300
from PIL import Image, ImageDraw, ImageFont


def ring(cx, cy, rx, ry, a0, a1, n, front_low=True):
    """Points round an ellipse from angle a0 to a1 (degrees); the lower half is in front."""
    out = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        out.append((x, y, (1 if math.sin(a) > 0 else -1) if front_low else 0))
    return out


def trochoid(turns, step, r, ry, up=False, start=0.0):
    """Loops that cross over themselves, like a corkscrew seen from the side."""
    out = []
    n = int(turns * 10)
    for k in range(n + 1):
        f = start + 2 * math.pi * turns * k / n
        a, b = -step * f + r * math.cos(f), ry * math.sin(f)
        z = math.cos(f)
        out.append((b, -a, z) if up else (a, b, z))
    return out


def spiral(cx, cy, r0, r1, a0, turns, n):
    out = []
    for k in range(n + 1):
        f = k / n
        a = math.radians(a0 + 360 * turns * f)
        r = r0 + (r1 - r0) * f
        out.append((cx + r * math.cos(a), cy + r * 0.62 * math.sin(a), -f * 2))
    return out


def plen(keys):
    d = dragon_r5.catmull([k if len(k) == 3 else (k[0], k[1], 0.0) for k in keys])
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(d, d[1:]))


def proud(name, pose):
    """Head held high, chest out (the developer's note on round 6): the
    shape's own neck end becomes the chest, which bulges forward, and a new
    neck rises from it to a head carried high and looking a little up."""
    keys = [k if len(k) == 3 else (k[0], k[1], 0.0) for k in pose['keys']]
    (x0, y0, z0), (x1, y1, _) = keys[0], keys[1]
    m = math.hypot(x0 - x1, y0 - y1) or 1
    fx, fy = (x0 - x1) / m, (y0 - y1) / m
    if abs(fx) < 0.3:                      # a near-vertical start: lean the neck forward
        fx, fy = (1.0 if fx >= 0 else -1.0), 0.0
    g = math.copysign(1, fx)
    # one smooth curve: it leaves the chest the way the body was already
    # going, then bends up to the head, so there is no kink at the join
    B0, B1 = (x0, y0), (x0 + fx * 28, y0 + fy * 28)
    B2, B3 = (x0 + g * 30, y0 - 40), (x0 + g * 46, y0 - 80)
    neck = []
    for t in (1.0, 0.8, 0.6, 0.4, 0.2):
        u = 1 - t
        neck.append((u ** 3 * B0[0] + 3 * u * u * t * B1[0] + 3 * u * t * t * B2[0] + t ** 3 * B3[0],
                     u ** 3 * B0[1] + 3 * u * u * t * B1[1] + 3 * u * t * t * B2[1] + t ** 3 * B3[1], z0))
    keys = neck + keys
    shift = plen(keys[:len(neck) + 1]) / plen(keys)
    return name, dict(pose, keys=keys, chest=shift + 0.02, leg_shift=shift, leg_trim=0.12, nod=pose.get('nod', 6) + 4)


POSES = [
    ('River glide', dict(keys=[(0, 0), (-40, 25), (-90, 30), (-130, 5), (-170, -15), (-215, -5), (-250, 20), (-290, 25)], trail=True)),
    ('Double meander', dict(keys=[(0, 0), (-25, 30), (-60, 45), (-90, 25), (-100, -5), (-125, -30), (-160, -25), (-180, 5),
                                  (-200, 35), (-235, 40), (-260, 15)], trail=True)),
    ('Big swell', dict(keys=[(0, 0), (-30, -30), (-70, -35), (-100, 0), (-120, 40), (-155, 55), (-190, 30), (-205, -5),
                             (-240, -20), (-270, -5)], trail=True)),
    ('Climbing up', dict(keys=[(0, 0), (-20, 30), (-10, 65), (20, 95), (15, 130), (-15, 160), (-25, 195), (0, 225)], tilt=0.45, trail=True)),
    ('Diving down', dict(keys=[(0, 0), (-25, -25), (-30, -60), (-5, -90), (25, -115), (15, -150), (-15, -175), (-45, -185)], tilt=0.45, nod=10)),
    ('Loop, then up', dict(keys=[(85, 25, 1), (75, 60, 1), (55, 90, 1), (20, 105, 1), (-15, 100, 1), (-45, 75, 1), (-50, 40, 0),
                                 (-25, 20, 0), (5, 35, 0), (5, 70, -1), (-30, 95, -1), (-70, 100, -1), (-120, 95, -1), (-170, 100, -1)],
                           tilt=0.45, trail=True)),
    ('Corkscrew', dict(keys=[(40, -30, 1)] + trochoid(2.0, 16, 38, 40, start=0.6), trail=True, hind_at=0.5)),
    ('Corkscrew upwards', dict(keys=[(-30, -40, 1)] + trochoid(2.0, 16, 38, 40, up=True, start=0.6), tilt=0.45)),
    ('Round a cloud', dict(keys=ring(-70, 90, 72, 34, -20, -340, 12) + [(10, 150, 1), (40, 160, 1)],
                           items=[('cloud', -70, 92, 1.0, 1.0, 0)])),
    ('Head down, sniffing', dict(keys=[(0, 0), (-25, -30), (-40, -70), (-75, -95), (-115, -90), (-140, -60), (-150, -20), (-175, 5),
                                       (-210, 5)], tilt=0.3, nod=14)),
    ('Asleep on a cloud', dict(keys=ring(-62, 34, 64, 40, -15, -345, 14) + [(-10, 82, 2), (28, 90, 2), (62, 80, 2)],
                               sleep=True, nod=24, head_z=3, leg_k=0.5, tuck=True,
                               items=[('cloud', -62, 92, 1.7, 1.0, -9)])),
    ('Lazy drift', dict(keys=[(0, 0), (-35, 10), (-75, 30), (-110, 30), (-140, 10), (-160, -15), (-200, -25), (-240, -10),
                              (-265, 15)], nod=12, trail=True)),
    ('Stretch and reach', dict(keys=[(0, 0), (-30, 20), (-55, 50), (-90, 70), (-130, 60), (-155, 30), (-180, 25), (-215, 45),
                                     (-240, 70)], tilt=0.35, nod=-6)),
]

# Proud posture on the shapes it suits; not 4 (climbing), 5 (diving), 8 (corkscrew
# upwards), 13 (sniffing, head down on purpose) or 14 (asleep).
PROUD = {1, 2, 3, 6, 7, 9, 15, 16}

# The developer's numbers from the first sheet; 10-12 were cut.
NUMBERS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 13, 14, 15, 16]
POSES = [proud(*np) if n in PROUD else np for n, np in zip(NUMBERS, POSES)]
# alternate which diagonal pair is stepping forward, shape to shape
POSES = [(nm, dict(ps, gait=1 if n % 2 else -1)) for n, (nm, ps) in zip(NUMBERS, POSES)]


def numbered(paths, labels, nums, out, cols=4, pad=14, bg=(243, 230, 214, 255)):
    ims = [Image.open(p).convert('RGBA') for p in paths]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    s = Image.new('RGBA', (cols * (w + pad) + pad, rows * (h + pad) + pad), bg)
    d = ImageDraw.Draw(s)
    try:
        font = ImageFont.truetype('arialbd.ttf', 22)
        small = ImageFont.truetype('arial.ttf', 15)
    except OSError:
        font = small = ImageFont.load_default()
    for k, (im, lab) in enumerate(zip(ims, labels)):
        x, y = pad + (k % cols) * (w + pad), pad + (k // cols) * (h + pad)
        s.alpha_composite(im, (x, y))
        d.text((x + 8, y + 6), str(nums[k]), fill=(122, 79, 201, 255), font=font)
        d.text((x + 40, y + 11), lab, fill=(90, 70, 60, 255), font=small)
    s.save(out)


def build(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    pairs = [write(out_dir, f'dragon-r6-{n:02d}', dragon(OPTIONS['A'], dict(pose, name=name)))
             for n, (name, pose) in zip(NUMBERS, POSES)]
    render(pairs, 1.0)
    pngs = [b for _, b in pairs]
    names = [n for n, _ in POSES]
    numbered(pngs[:8], names[:8], NUMBERS[:8], out_dir + '/_sheet1.png')
    numbered(pngs[8:], names[8:], NUMBERS[8:], out_dir + '/_sheet2.png')


if __name__ == '__main__':
    build(HERE + '/out/dragon-r6')
