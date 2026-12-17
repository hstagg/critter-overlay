"""Dragon, studio round 7: the last round of still body shapes before motion.

Design note (2026-12-16), the developer's picks from round 6:
- keep 1-5 as they are;
- cut 6-9 (the twisted loops and corkscrews were a bad idea);
- 13 curlier, and a new one biting its own tail (an animation);
- 14 curled up asleep on the cloud, at least three coils;
- 15 the lazy drift upside down, puffing tiny smoke rings (an animation);
- 16 with its tongue poking out, and a new one roaring fire with the head
  tilted further up (an animation).

Round 6's body, legs and frame are used unchanged (importing it sets them).

For the movement (developer, 2026-12-17): the tail and body must change shape
smoothly in every frame, with no kinks. Wide curls rather than tight ones; on
every frame, no bone should bend more than about 30 degrees from the one before.
Coils that turn away from the viewer are drawn end-on ('caps').

    python design/studio/dragon_r7.py   ->  design/studio/out/dragon-r7/
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE
import dragon_r5
import dragon_r6
from dragon_r5 import OPTIONS, dragon, render, write
from dragon_r6 import proud, numbered

KEEP = dict(zip(dragon_r6.NUMBERS, dragon_r6.POSES))     # 1-5 with round 6's proud chest and gait


def pile(turns=3.25, n=40):
    """Three coils piled up like a sleeping snake's, the thick end at the
    bottom; the head rests on the cloud in front, the neck running back into the pile."""
    keys = [(-62, 52, 3), (-40, 44, -3), (-14, 40, -3), (14, 48, -3)]
    for k in range(1, n + 1):
        f = k / n
        a = math.radians(-120 - 360 * turns * f)        # this way round the back and fin show, not the belly
        rx, ry, cy = 40 - 20 * f, 12 - 6 * f, 64 - 74 * f
        keys.append((30 + rx * math.cos(a), cy + ry * math.sin(a), math.sin(a) + 0.8 * f))
    return keys


def bite_keys():
    """A ring from the neck round to the tail, the tip ending in the mouth.
    The end point is solved so the tip lands at the mouth however the ring is scaled."""
    ring = [(0, 0), (-30, 6), (-58, 26), (-72, 60), (-62, 95), (-32, 118), (8, 124), (48, 112), (86, 88), (112, 62), (120, 34), (104, 16)]
    end = [80, 22]
    for _ in range(30):
        pts = dragon_r5.spine(ring + [tuple(end)])
        x0, y0, k = dragon_r5.spine.last
        tip = pts[-1]
        want = (68 * 1.15, 13 * 1.15)                     # just inside the lips
        end[0] += (want[0] - tip[0]) / k * 0.5
        end[1] += (want[1] - tip[1]) / k * 0.5
    return ring + [tuple(end)]


def curly():
    """Head down sniffing, the body arching over and rolling into a curl at
    the tail. The curl carries straight on from the body and stays wide
    enough (radius 34 to 22) that no bone bends more than about 30 degrees."""
    keys = [(0, 0), (-18, -30), (-28, -64), (-55, -88), (-90, -88), (-110, -64), (-108, -34), (-122, -8), (-150, 0)]
    cx, cy = -168, -34                                        # the curl's centre, above where the body leaves off
    for k in range(15):
        f = k / 14
        a = math.radians(90 + 300 * f)
        r = 34 - 12 * f
        keys.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return keys


ROAR_BOX = ((-40, -92), (220, -92), (220, 84), (-40, 84))
RINGS = [(18, -16, 6, 0.95), (34, -42, 9, 0.8), (44, -76, 12, 0.6), (46, -116, 15, 0.4)]

# round 6's 16 before its proud neck was added
STRETCH = dict(keys=[(0, 0), (-30, 20), (-55, 50), (-90, 70), (-130, 60), (-155, 30), (-180, 25), (-215, 45),
                     (-240, 70)], tilt=0.35, nod=-6)

NEW = {
    13: ('Head down, curly', dict(keys=curly(), tilt=0.3, nod=14)),
    14: ('Curled up asleep', dict(keys=pile(), sleep=True, nod=24, head_z=6, leg_k=0.5, tuck=True, caps=True,
                                  legs=[(0.06, 70, 110, 1)],
                                  items=[('cloud', 6, 84, 2.0, 1.0, -9)])),
    15: ('Lazy drift, upside down', dict(keys=[(0, 0), (-35, 10), (-75, 30), (-110, 30), (-140, 10), (-160, -15), (-200, -25),
                                               (-240, -10), (-265, 15)],
                                         nod=4, leg_k=0.85, flip_y=True, mouth='puff', smoke=RINGS)),
    16: proud('Stretch, tongue out', dict(STRETCH, mouth='tongue')),
    17: ('Biting its own tail', dict(keys=bite_keys(), nod=6, mouth='bite', no_flame=True)),
    18: proud('Roaring fire', dict(STRETCH, mouth='roar', tilt=0.45, nod=-26, head_box=ROAR_BOX)),
}
NUMBERS = [1, 2, 3, 4, 5, 13, 14, 15, 16, 17, 18]
POSES = [KEEP[n] if n in (1, 2, 3, 4, 5) else NEW[n] for n in NUMBERS]


def build(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    pairs = [write(out_dir, f'dragon-r7-{n:02d}', dragon(OPTIONS['A'], dict(pose, name=name)))
             for n, (name, pose) in zip(NUMBERS, POSES)]
    render(pairs, 1.0)
    pngs = [b for _, b in pairs]
    names = [n for n, _ in POSES]
    numbered(pngs[:8], names[:8], NUMBERS[:8], out_dir + '/_sheet1.png')
    numbered(pngs[8:], names[8:], NUMBERS[8:], out_dir + '/_sheet2.png')


if __name__ == '__main__':
    build(HERE + '/out/dragon-r7')
