"""Dragon, studio round 1: six takes, each a front view and a side view.

The dragon is the first full-edition Legendary (decided 2026-12-15): a
mythical visitor like the unicorn, never in groups, with secret colours.
A chibi baby dragon on four legs: little horns, bat wings, a cream belly
with plates and a spade on its tail. The options vary the shape (head size,
wings, horns) and the colour; whichever shape is picked, the other colours
can become its secret colours.

    python design/studio/dragon_r1.py   ->  design/studio/out/dragon-r1/
"""
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (OL, W, GROUND, svg, path, ell, line, eye, blush, shadow, HERE, GODOT)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def wing(root, tip, low, n, fill, bone, lift=26):
    """A bat wing: an arched top edge from root to tip, then n scallops back
    to low, and a bone from the wrist to each scallop point."""
    d = 'M%.1f %.1f Q %.1f %.1f %.1f %.1f' % (root + ((root[0] + tip[0]) / 2, min(root[1], tip[1]) - lift) + tip)
    prev = tip
    pts = []
    for i in range(1, n + 1):
        pt = lerp(tip, low, i / n)
        mid = lerp(prev, pt, 0.5)
        c = lerp(mid, root, 0.28)
        d += ' Q %.1f %.1f %.1f %.1f' % (c + pt)
        pts.append(pt)
        prev = pt
    d += ' Z'
    out = path(d, fill, 3.5)
    wrist = lerp(root, tip, 0.45)
    wrist = (wrist[0], wrist[1] - lift * 0.3)
    for pt in pts[:-1]:
        out += line('M%.1f %.1f L%.1f %.1f' % (wrist + pt), bone, 2.6, 0.7)
    return out


def horn(x, y, h, w, lean, fill):
    """A curved cone from a base at (x, y), its tip h up and leaning by lean."""
    return path(f'M{x - w / 2:.1f} {y:.1f} Q{x - w * 0.3 + lean * 0.3:.1f} {y - h * 0.6:.1f} {x + lean:.1f} {y - h:.1f} '
                f'Q{x + w * 0.4 + lean * 0.4:.1f} {y - h * 0.45:.1f} {x + w / 2:.1f} {y:.1f} Z', fill, 3.2)


def spade(x, y, s, fill):
    """The tail's spade tip, pointing along +x (s = -1 points along -x)."""
    return path(f'M{x:.1f} {y:.1f} Q{x + s * 6:.1f} {y - 16:.1f} {x + s * 22:.1f} {y - 4:.1f} '
                f'Q{x + s * 8:.1f} {y + 2:.1f} {x + s * 14:.1f} {y + 14:.1f} Q{x + s * 2:.1f} {y + 10:.1f} {x:.1f} {y:.1f} Z', fill, 3.2)


def stars(pts, colour):
    out = ''
    for x, y, r in pts:
        out += path(f'M{x} {y - r} L{x + r * 0.3} {y - r * 0.3} L{x + r} {y} L{x + r * 0.3} {y + r * 0.3} '
                    f'L{x} {y + r} L{x - r * 0.3} {y + r * 0.3} L{x - r} {y} L{x - r * 0.3} {y - r * 0.3} Z', colour, 0)
    return out


def puff(x, y, k=1.0):
    return (ell(x, y, 9 * k, 7 * k, '#FFFFFF', 2.5, 'opacity="0.9"') + ell(x + 9 * k, y - 6 * k, 7 * k, 6 * k, '#FFFFFF', 2.5, 'opacity="0.9"')
            + ell(x + 16 * k, y - 15 * k, 5 * k, 4 * k, '#FFFFFF', 2.2, 'opacity="0.85"'))


def toes(cx, cy, rx):
    return line('M%.1f %.1f l0 5 M%.1f %.1f l0 5' % (cx - rx * 0.3, cy, cx + rx * 0.3, cy), OL, 2, 0.6)


def front(p):
    out = shadow(160, 72)
    hx, hy, rx, ry = p['head']
    by = p.get('body_y', 196)
    bw = p.get('body_w', 50)
    ws = p.get('wing_k', 1.0)
    # tail curling out to the right, behind
    out += path(f'M{160 + bw * 0.6:.1f} {by + 18} Q{236} {by + 52} {252} {by + 14} L{246} {by + 8} Q{228} {by + 34} {160 + bw * 0.5:.1f} {by + 2} Z', p['coat_dk'], 3.5)
    out += spade(250, by + 10, 1, p['coat_dk'])
    # wings behind the body
    for s in (-1, 1):
        root = (160 + s * bw * 0.45, by - 26)
        tip = (160 + s * (bw * 0.45 + 70 * ws), by - 26 - 54 * ws)
        low = (160 + s * (bw * 0.6 + 6), by + 8)
        out += wing(root, tip, low, 3, p['wing'], p['coat_dk'], 22 * ws)
    # back feet, body, belly, front feet
    out += ell(160 - bw * 0.62, GROUND - 8, 17, 10, p['coat_dk'], 3.5) + ell(160 + bw * 0.62, GROUND - 8, 17, 10, p['coat_dk'], 3.5)
    out += ell(160, by, bw, by * 0 + 44, p['coat'], 4)
    out += ell(160, by + 8, bw * 0.56, 32, p['belly'], 0)
    for i in range(3):
        y = by - 10 + i * 13
        out += line(f'M{160 - bw * 0.42:.1f} {y} Q160 {y + 6} {160 + bw * 0.42:.1f} {y}', p['belly_ln'], 2.4, 0.8)
    for s in (-1, 1):
        fx = 160 + s * bw * 0.36
        out += ell(fx, GROUND - 6, 16, 10, p['coat'], 3.5) + toes(fx, GROUND - 6, 16)
    # neck frills and horns behind the head
    for s in (-1, 1):
        fx, fy = hx + s * rx * 0.9, hy - ry * 0.15
        out += path(f'M{fx:.1f} {fy - 16:.1f} L{fx + s * 26:.1f} {fy - 8:.1f} L{fx + s * 6:.1f} {fy:.1f} '
                    f'L{fx + s * 22:.1f} {fy + 10:.1f} L{fx:.1f} {fy + 14:.1f} Z', p['wing'], 3.2)
        out += horn(hx + s * rx * 0.42, hy - ry * 0.72, p['horn_h'], 18, s * p.get('horn_lean', 10), p['horn'])
    out += ell(hx, hy, rx, ry, p['coat'], 4)
    # little crest on the crown
    for i, (dx, h) in enumerate(((-9, 9), (0, 13), (9, 9))):
        x = hx + dx
        y = hy - ry * 0.97
        out += path(f'M{x - 5} {y + 3} L{x} {y - h} L{x + 5} {y + 3} Z', p['wing'], 2.6)
    # snout, nostrils, smile
    out += ell(hx, hy + ry * 0.44, rx * 0.46, ry * 0.3, p['muzzle'], 0)
    out += ell(hx - 9, hy + ry * 0.36, 2.6, 2, OL, 0, 'opacity="0.6"') + ell(hx + 9, hy + ry * 0.36, 2.6, 2, OL, 0, 'opacity="0.6"')
    out += line(f'M{hx - 10} {hy + ry * 0.55:.1f} Q{hx} {hy + ry * 0.66:.1f} {hx + 10} {hy + ry * 0.55:.1f}', OL, 2.6)
    if p.get('fang'):
        out += path(f'M{hx + 3} {hy + ry * 0.6:.1f} L{hx + 6} {hy + ry * 0.72:.1f} L{hx + 9} {hy + ry * 0.58:.1f} Z', '#FFFFFF', 1.8)
    k = p.get('eye_k', 1.0)
    for s in (-1, 1):
        out += eye(hx + s * rx * 0.42, hy - ry * 0.06, rx * 0.16 * k, ry * 0.22 * k)
    out += blush(hx - rx * 0.72, hy + ry * 0.28, rx * 0.15, ry * 0.1) + blush(hx + rx * 0.72, hy + ry * 0.28, rx * 0.15, ry * 0.1)
    if p.get('shell'):
        out += path(f'M{hx - 30} {hy - ry * 0.82:.1f} L{hx - 22} {hy - ry * 1.02:.1f} L{hx - 12} {hy - ry * 0.9:.1f} L{hx - 2} {hy - ry * 1.1:.1f} '
                    f'L{hx + 8} {hy - ry * 0.92:.1f} L{hx + 18} {hy - ry * 1.06:.1f} L{hx + 30} {hy - ry * 0.84:.1f} '
                    f'Q{hx} {hy - ry * 1.32:.1f} {hx - 30} {hy - ry * 0.82:.1f} Z', '#FFFDF6', 3.2)
    if p.get('smoke'):
        out += puff(hx + rx * 0.95, hy - ry * 0.75, 0.9)
    if p.get('stars'):
        out += stars([(160 - bw - 30, by - 48, 5), (160 + bw + 34, by - 54, 4.5), (160 - 14, by + 2, 3.5), (160 + 18, by + 22, 3)], p['stars'])
    return svg(out)


def side(p):
    out = shadow(164, 94)
    bx, by, brx, bry = p['side_body']
    hx, hy, rx, ry = p['side_head']
    ws = p.get('wing_k', 1.0)
    # tail out behind and up into a spade
    tx = bx + brx + 52
    out += path(f'M{bx + brx * 0.7:.1f} {by - 6:.1f} Q{bx + brx + 26:.1f} {by + 26:.1f} {tx:.1f} {by - 8:.1f} '
                f'L{tx - 4:.1f} {by - 16:.1f} Q{bx + brx + 22:.1f} {by + 12:.1f} {bx + brx * 0.7:.1f} {by - 22:.1f} Z', p['coat'], 3.5)
    out += spade(tx - 3, by - 12, 1, p['coat'])
    # far legs
    out += ell(bx - brx * 0.5 + 12, GROUND - 14, 14, 16, p['coat_dk'], 3.5)
    out += ell(bx + brx * 0.55 + 12, GROUND - 14, 14, 16, p['coat_dk'], 3.5)
    # far wing, then body, belly, back spines
    out += wing((bx - brx * 0.1, by - bry * 0.8), (bx + 30 * ws, by - bry - 62 * ws), (bx + brx * 0.55, by - bry * 0.55), 3, p['wing'], p['coat_dk'], 18 * ws)
    out += ell(bx, by, brx, bry, p['coat'], 4)
    out += ell(bx - brx * 0.12, by + bry * 0.36, brx * 0.62, bry * 0.5, p['belly'], 0)
    for i in range(4):
        x = bx - brx * 0.6 + i * brx * 0.3
        out += line(f'M{x:.1f} {by + bry * 0.0:.1f} Q{x - 4:.1f} {by + bry * 0.45:.1f} {x:.1f} {by + bry * 0.8:.1f}', p['belly_ln'], 2.2, 0.75)
    for i in range(4):
        x = bx - brx * 0.35 + i * brx * 0.32
        y = by - bry * (0.98 - 0.04 * i * i * 0.3)
        out += path(f'M{x - 7:.1f} {y + 4:.1f} L{x + 2:.1f} {y - 12:.1f} L{x + 8:.1f} {y + 4:.1f} Z', p['wing'], 2.6)
    # near wing folded over the back
    out += wing((bx - brx * 0.05, by - bry * 0.7), (bx + 46 * ws, by - bry - 40 * ws), (bx + brx * 0.62, by - bry * 0.3), 3, p['wing'], p['coat_dk'], 14 * ws)
    # near legs
    out += ell(bx - brx * 0.5, GROUND - 12, 15, 16, p['coat'], 3.5) + toes(bx - brx * 0.5 - 6, GROUND - 6, 10)
    out += ell(bx + brx * 0.55, GROUND - 12, 15, 16, p['coat'], 3.5) + toes(bx + brx * 0.55 - 6, GROUND - 6, 10)
    # frill and horn behind the head, then the head and snout
    out += path(f'M{hx + rx * 0.7:.1f} {hy - ry * 0.4:.1f} L{hx + rx * 1.35:.1f} {hy - ry * 0.3:.1f} L{hx + rx * 0.95:.1f} {hy:.1f} '
                f'L{hx + rx * 1.3:.1f} {hy + ry * 0.25:.1f} L{hx + rx * 0.75:.1f} {hy + ry * 0.3:.1f} Z', p['wing'], 3.2)
    out += horn(hx + rx * 0.25, hy - ry * 0.75, p['horn_h'], 18, p.get('horn_lean', 10) + 8, p['horn'])
    out += ell(hx, hy, rx, ry, p['coat'], 4)
    out += ell(hx - rx * 0.78, hy + ry * 0.32, rx * 0.52, ry * 0.42, p['coat'], 4)
    out += ell(hx - rx * 0.7, hy + ry * 0.46, rx * 0.38, ry * 0.22, p['muzzle'], 0)
    out += ell(hx - rx * 1.18, hy + ry * 0.18, 2.8, 2.2, OL, 0, 'opacity="0.6"')
    out += line(f'M{hx - rx * 1.16:.1f} {hy + ry * 0.56:.1f} Q{hx - rx * 0.95:.1f} {hy + ry * 0.68:.1f} {hx - rx * 0.72:.1f} {hy + ry * 0.58:.1f}', OL, 2.5)
    k = p.get('eye_k', 1.0)
    out += eye(hx - rx * 0.12, hy - ry * 0.12, rx * 0.2 * k, ry * 0.26 * k)
    out += blush(hx + rx * 0.24, hy + ry * 0.3, rx * 0.18, ry * 0.11)
    if p.get('shell'):
        out += path(f'M{hx - rx * 0.6:.1f} {hy - ry * 0.75:.1f} L{hx - rx * 0.4:.1f} {hy - ry * 1.0:.1f} L{hx - rx * 0.15:.1f} {hy - ry * 0.85:.1f} '
                    f'L{hx + rx * 0.1:.1f} {hy - ry * 1.05:.1f} L{hx + rx * 0.35:.1f} {hy - ry * 0.8:.1f} '
                    f'Q{hx - rx * 0.1:.1f} {hy - ry * 1.35:.1f} {hx - rx * 0.6:.1f} {hy - ry * 0.75:.1f} Z', '#FFFDF6', 3.2)
    if p.get('smoke'):
        out += puff(hx - rx * 1.45, hy - ry * 0.05, 0.85)
    if p.get('stars'):
        out += stars([(bx + 20, by - bry - 30, 4.5), (bx - brx - 20, by - 30, 4), (bx + brx * 0.2, by + 6, 3.5)], p['stars'])
    return svg(f'<g transform="translate({W} 0) scale(-1 1)">{out}</g>')


BASE = dict(head=(160, 108, 62, 52), side_body=(180, 192, 60, 38), side_head=(110, 138, 44, 40), horn_h=30)

OPTIONS = {
    'A': dict(BASE, name='Mint', note='The classic: mint green, cream belly, pink wings.',
              coat='#A9E2BC', coat_dk='#86C99E', belly='#FFF1CC', belly_ln='#E6CC98', wing='#F7C3D6', muzzle='#C9EFD5', horn='#FFF1CC'),
    'B': dict(BASE, name='Lilac', note='Lilac with a blush-pink belly: the app\'s own purple.',
              coat='#CDB9F1', coat_dk='#B19DE0', belly='#FBE4F0', belly_ln='#E8BCD3', wing='#F3B4D4', muzzle='#E2D5F8', horn='#FFF3D9'),
    'C': dict(BASE, name='Hatchling', note='A huge head, tiny wings and a bit of eggshell still on top.', eye_k=1.2, wing_k=0.7, shell=True,
              head=(160, 114, 74, 62), side_head=(114, 142, 54, 48), side_body=(184, 200, 50, 32), body_y=204, body_w=44, horn_h=22,
              coat='#A6D6F4', coat_dk='#86BEE3', belly='#FFF3D6', belly_ln='#E8D2A2', wing='#FFD6A6', muzzle='#CBE7F9', horn='#FFF3D6'),
    'D': dict(BASE, name='Ember', note='Coral and gold, a tiny fang, a puff of smoke.', fang=True, smoke=True,
              coat='#F6A182', coat_dk='#E3836A', belly='#FFE1A6', belly_ln='#EBC07A', wing='#FFC98C', muzzle='#FBC3AD', horn='#FFF4DE'),
    'E': dict(BASE, name='Starry', note='Midnight blue with stars on its wings and a gold horn.', stars='#FFE58A',
              coat='#4A5696', coat_dk='#3A457E', belly='#9CA7DA', belly_ln='#7C88C2', wing='#2E3769', muzzle='#6672B0', horn='#F6D77A'),
    'F': dict(BASE, name='Big wings', note='Gold, with wings twice the size and long swept horns.', wing_k=1.35, horn_h=40, horn_lean=18,
              coat='#F5D46E', coat_dk='#E2B94C', belly='#FFF6DA', belly_ln='#E9D59A', wing='#FBE5A8', muzzle='#FAE4A2', horn='#FFFFFF'),
}


def render(pairs, log):
    with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as fh:
        for a, b in pairs:
            fh.write(f'{a}|{b}\n')
    subprocess.run([GODOT, '--headless', '--log-file', log, '-s', HERE + '/render.gd', '--', fh.name, '1.0'],
                   check=True, capture_output=True)
    os.remove(fh.name)


def build(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    pairs = []
    for key, o in OPTIONS.items():
        for view, s in (('front', front(o)), ('side', side(o))):
            sp = f'{out_dir}/dragon-r1-{key}-{view}.svg'
            with open(sp, 'w') as fh:
                fh.write(s)
            pairs.append((sp, sp[:-4] + '.png'))
    render(pairs, os.path.join(tempfile.gettempdir(), 'dragon_r1_render.log'))


if __name__ == '__main__':
    build(HERE + '/out/dragon-r1')
