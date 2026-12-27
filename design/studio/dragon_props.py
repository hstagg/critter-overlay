"""The things the dragon makes for its partners, drawn for the game.

In the game each critter of a pair has its own window, and the dragon's
clips show only the dragon (dragon_pairclips.py). What it makes for the other
critter stays after its clip, beside the partner, so the game draws it there:

- campfire (the panda): three logs in a ring of stones. Frame 0 is unlit; 1
  to 16 burn, a loop of layered flame tongues and rising embers.
- raincloud (the otter): the dragon's puff of cloud, grown into a big grey
  storm cloud raining on the otter below it. 0 to 7 it goes from white to
  grey; 8 to 19 rain, streaks falling to the floor RAIN_DROP below its middle. Its anchor is that floor.
- acorn (the squirrel): an acorn on the floor. 0 plain, 1 to 3 warming in the
  flame (it glows), 4 to 6 it pops (the cap flies off, a burst), 7 a toasted
  nut in its open shell.
- floss (the rabbit's candyfloss), smokemouse (the kitten's) and the pearl two
  dragons wind round: dragon_together.py, dragon_sky.py.

Each is drawn about its anchor at (0, 0): the floor under it (campfire,
acorn) or its middle (the rain cloud), in the study's units, in the same outline
and colours as the dragon (dragon_r5.cloud, FLAME). dragon_export.py renders
them once (they have no colours) into art/dragon/props/.

    python design/studio/dragon_props.py   ->  out/dragon-motion/_props.png (a contact sheet)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_r5
from common import OL, path, ell, line
from dragon_r5 import FLAME, SMOKE, OPTIONS, f1

RAIN_DROP = 366.0          # how far the rain falls, cloud middle to floor: where the puff stops over the floor (dragon_pairclips puff)


def _glow(cx, cy, rx, ry, a, gid):
    """A warm glow fading to nothing at its edge (a flat pale disc reads grey on a dark desktop)."""
    return (f'<defs><radialGradient id="{gid}"><stop offset="0" stop-color="#FFC24D" stop-opacity="{a:.2f}"/>'
            f'<stop offset="1" stop-color="#FF9A3B" stop-opacity="0"/></radialGradient></defs>'
            f'<ellipse cx="{f1(cx)}" cy="{f1(cy)}" rx="{f1(rx)}" ry="{f1(ry)}" fill="url(#{gid})"/>')


def _logs():
    o = ''
    for x, w in ((-34, 15), (-12, 17), (12, 17), (34, 15)):
        o += ell(x, 4, w, 9, '#9A9C9E', 3.0)                                           # stones
        o += ell(x - 3, 1, w * 0.5, 3, '#C4C6C8', 0)
    o += path('M-40 -2 L30 -16 Q36 -17 37 -11 Q38 -5 32 -4 L-38 9 Q-44 10 -45 4 Q-46 -1 -40 -2 Z', '#8A5A3C', 3.0)
    o += path('M40 -2 L-30 -16 Q-36 -17 -37 -11 Q-38 -5 -32 -4 L38 9 Q44 10 45 4 Q46 -1 40 -2 Z', '#A26B47', 3.0)
    o += ell(-40, 3, 4, 5, '#E8C7A0', 2.0) + ell(40, 3, 4, 5, '#E8C7A0', 2.0)            # cut ends
    return o


def _tongue(x, h, w, sway, col, sw=2.6):
    return path(f'M{f1(x - w)} -6 C{f1(x - w)} {f1(-h * 0.45)} {f1(x + sway - w * 0.3)} {f1(-h * 0.7)} {f1(x + sway)} {f1(-h)} '
                f'C{f1(x + sway + w * 0.2)} {f1(-h * 0.65)} {f1(x + w)} {f1(-h * 0.4)} {f1(x + w)} -6 Z', col, sw)


def campfire(k):
    """k 0: unlit; 1..16: burning, a loop."""
    o = _logs()
    if k == 0:
        return o + line('M-6 -8 Q-2 -16 2 -9', SMOKE, 2.4, 0.6)
    t = (k - 1) / 16
    fl = ''
    for i, (x, h, w, col) in enumerate(((-12, 52, 13, FLAME[3]), (12, 48, 13, FLAME[3]), (0, 70, 18, FLAME[2]),
                                       (-4, 50, 12, FLAME[1]), (3, 34, 8, FLAME[0]))):
        ph = 2 * math.pi * (t + i * 0.21)
        hh = h * (1 + 0.12 * math.sin(ph * (2 if i % 2 else 1)))
        fl += _tongue(x, hh, w, 6 * math.sin(ph + 1.3), col, 2.6 if i < 3 else 0)
    emb = ''
    for i in range(4):
        u = (t + i / 4) % 1.0
        ex, ey = 10 * math.sin(2 * math.pi * (u * 1.5 + i)) + (i - 1.5) * 8, -60 - 70 * u
        emb += ell(ex, ey, 2.4 * (1 - u) + 0.6, 2.4 * (1 - u) + 0.6, FLAME[1 + i % 2], 0, f'opacity="{1 - u:.2f}"')
    glow = _glow(0, -26, 70, 52, 0.45, 'fireglow')
    return glow + o + fl + emb


STORM = [(-92, 8, 21), (-58, -14, 32), (-8, -30, 40), (46, -18, 33), (88, 6, 22), (0, 10, 40), (-46, 14, 30), (50, 14, 29)]


def raincloud(k):
    """A big grey storm cloud over the otter (the developer, 2026-12-23: bigger, and grey), its middle at (0, 0). 0..7:
    the dragon's white puff going grey; 8..19: raining, a loop."""
    o = ''
    n = 12
    dark = min(1.0, k / 6)

    def grey(c):
        return '#' + ''.join('%02X' % round(255 + (int(c[i:i + 2], 16) - 255) * dark) for i in (1, 3, 5))
    if k >= 8:
        t = (k - 8) / n
        for i in range(21):
            x = -98 + i * 9.8 + (i % 3) * 3
            for j in range(3):
                y = 34 + ((t + j / 3 + (i * 0.618) % 1.0) % 1.0) * (RAIN_DROP - 40)
                o += line(f'M{f1(x)} {f1(y)} l-4 17', OL, 5.6, 0.35) + line(f'M{f1(x)} {f1(y)} l-4 17', '#8EC2F0', 3.4, 0.95)
        for i in range(7):                                           # splashes on the floor
            u = (t + i * 0.37) % 1.0
            x = -90 + i * 30
            o += ell(x, RAIN_DROP - 3, 5 + 10 * u, 2 + 2.4 * u, 'none', 2.4, f'stroke="#8EC2F0" opacity="{1 - u:.2f}"')
            for sx in (-1, 1):
                o += ell(x + sx * (3 + 9 * u), RAIN_DROP - 6 - 34 * u * (1 - u), 2.0, 2.4, '#8EC2F0', 0, f'opacity="{1 - u:.2f}"')
    puff = 1.0 if k < 8 else 1 + 0.02 * math.sin(2 * math.pi * (k - 8) / n)
    c = ''
    for x, y, r in STORM:
        c += ell(x, y, r * 1.18 * puff, r * 0.95 * puff, grey('#7E8397'), 3.6)
    for x, y, r in STORM:
        c += ell(x, y, r * 1.18 * puff - 1.8, r * 0.95 * puff - 1.8, grey('#7E8397'), 0)
    for x, y, r in STORM[:5]:                                        # lit from above
        c += ell(x - r * 0.12, y - r * 0.22, r * 0.94, r * 0.66, grey('#A4A9BB'), 0)
    for x, y, r in STORM[1:4]:
        c += dragon_r5.swirl(x, y - r * 0.05, r * 0.42, grey('#6A6F84') if k > 2 else '#C9BCD8', 2.6)
    return o + c


def _together():
    import dragon_together                      # the pairs made there draw their own (it needs the whole dragon, so only when asked)
    return dragon_together


def _sky():
    import dragon_sky
    return dragon_sky


def acorn(k):
    """0 plain, 1..3 warming, 4..6 popping, 7 toasted."""
    glow = min(1.0, k / 3) if k < 7 else 0.0
    shell = '#B77A43' if k < 7 else '#8E5A2E'
    o = ''
    if 1 <= k <= 6:
        o += _glow(0, -16, 30 + 6 * glow, 26 + 6 * glow, 0.6 * glow, 'nutglow')
    if k < 4:
        o += path('M-15 -20 Q-16 -2 0 2 Q16 -2 15 -20 Z', shell, 3.0)                        # nut
        o += path('M-8 -16 Q-6 -6 0 -2', '#D9A26B', 0, 'opacity="0.7"')
        o += path('M-19 -20 Q-18 -34 0 -35 Q18 -34 19 -20 Z', '#7A5230', 3.0)                  # cap
        o += line('M0 -35 L2 -42', OL, 3.0)
        for x in (-10, -2, 6, 14):
            o += line(f'M{x - 4} -27 l4 -4 l4 4', '#5C3D22', 1.6)
    elif k < 7:
        u = (k - 4) / 2
        o += path('M-15 -20 Q-16 -2 0 2 Q16 -2 15 -20 Q8 -16 0 -22 Q-8 -16 -15 -20 Z', shell, 3.0)
        o += ell(0, -18, 9, 6, '#F3D9A4', 2.4)
        cx, cy, a = 18 + 30 * u, -44 - 30 * u + 30 * u * u, 40 + 140 * u
        o += f'<g transform="translate({f1(cx)} {f1(cy)}) rotate({f1(a)})">' + path('M-19 6 Q-18 -8 0 -9 Q18 -8 19 6 Z', '#7A5230', 3.0) + '</g>'
        r = 14 + 26 * u
        star = ' '.join(f'{f1(r * (1 if i % 2 == 0 else 0.45) * math.cos(math.pi * i / 5))},{f1(-26 + r * (1 if i % 2 == 0 else 0.45) * math.sin(math.pi * i / 5))}'
                        for i in range(10))
        o += f'<polygon points="{star}" fill="#FFF1B0" stroke="{OL}" stroke-width="2.4" opacity="{1 - u * 0.8:.2f}"/>'
    else:
        o += path('M-16 -14 Q-16 2 0 3 Q16 2 16 -14 Q8 -10 0 -12 Q-8 -10 -16 -14 Z', shell, 3.0)
        o += ell(0, -14, 10, 7, '#E9B96E', 2.4)
        o += line('M-4 -16 q2 -2 5 0', '#B5793A', 1.6)
        for i in range(2):
            o += line(f'M{-4 + i * 8} -26 q-3 -6 0 -12', SMOKE, 2.0, 0.7)
    return o


def _cloud(*a):
    """A cloud, still. Once dragon_motion has taken over the clouds (the export), each one drawn takes its
    squash from its queue: this one is given a plain spec."""
    if dragon_r5.cloud.__module__ != 'dragon_r5' and 'dragon_motion' in sys.modules:
        sys.modules['dragon_motion'].QUEUE.append(dict(g=0.0, scale=1.0, spread=0.0, presses=[]))
    return dragon_r5.cloud(*a)


PROPS = {'campfire': (campfire, 17, 20), 'raincloud': (raincloud, 20, 20), 'acorn': (acorn, 8, 8),
         'floss': (lambda k: _together().floss_prop(k), 27, 5), 'smokemouse': (lambda k: _together().mouse_prop(k), 36, 16),
         'pearl': (lambda k: _sky().pearl_svg(k / 16), 16, 12)}
LOOPS = {'campfire': [1, 16], 'raincloud': [8, 19], 'pearl': [0, 15]}      # the frames that loop once it is going
REACH = {'raincloud': 440, 'campfire': 170, 'floss': 170, 'smokemouse': 160}             # how far from its anchor a prop's picture goes (130 if not here)


def svg_at(fn, k, scale, w, h, ax, ay):
    """The prop's frame k, its anchor at (ax, ay) of a w x h picture, at scale."""
    return dragon_r5.svg(f'<g transform="translate({f1(ax)} {f1(ay)}) scale({scale:.4f})">{fn(k)}</g>', w, h)


if __name__ == '__main__':
    from PIL import Image
    from common import HERE
    from dragon_r5 import write, render
    out = os.path.join(HERE, 'out', 'dragon-motion')
    os.makedirs(out, exist_ok=True)
    cells = []
    for name, (fn, n, fps) in PROPS.items():
        for k in range(n):
            cells.append(write(out, f'prop-{name}-{k:02d}', svg_at(fn, k, 1.6, 300, 460, 150, 380 if name != 'cloud' else 70)))
    render(cells, 1.0)
    ims = [Image.open(b).convert('RGBA') for _, b in cells]
    sheet = Image.new('RGBA', (300 * 9, 460 * 4), (34, 28, 46, 255))
    i = 0
    for row, (name, (fn, n, fps)) in enumerate(PROPS.items()):
        for k in range(n):
            sheet.alpha_composite(ims[i], (k * 300, row * 460))
            i += 1
    sheet.convert('RGB').resize((300 * 9 // 2, 460 * 4 // 2)).save(os.path.join(out, '_props.png'))
    print('props', ', '.join(PROPS))
