"""Dragon, studio round 3: six new body plans, one picture each.

Design note (2026-12-16): rounds 1 and 2 were "way too similar to the
unicorn" (a round-headed foal on four stubby legs, in pastels). This round
changes the build, the way it moves and the colours, and keeps only the
house face (warm brown outline, big eyes, blush). Each concept is drawn in
the view that shows it best; the picked one gets its front and side next.

    python design/studio/dragon_r3.py   ->  design/studio/out/dragon-r3/
"""
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (OL, W, H, GROUND, svg, path, ell, line, eye, blush, shadow, tufts, egg, HERE)
from dragon_r1 import wing, horn, spade, puff, render


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1])


def flame(x, y, h, w, lean, fill, sw=2.6):
    """A tuft or flame: a teardrop from a base at (x, y), tip h up."""
    return path(f'M{x - w / 2:.1f} {y:.1f} Q{x - w * 0.6 + lean * 0.4:.1f} {y - h * 0.55:.1f} {x + lean:.1f} {y - h:.1f} '
                f'Q{x + w * 0.1 + lean * 0.3:.1f} {y - h * 0.5:.1f} {x + w / 2:.1f} {y:.1f} Z', fill, sw)


def mirror(out):
    return svg(f'<g transform="translate({W} 0) scale(-1 1)">{out}</g>')


def face_side(hx, hy, rx, ry, k=1.0):
    return eye(hx, hy, rx * 0.2 * k, ry * 0.26 * k) + blush(hx + rx * 0.36, hy + ry * 0.4, rx * 0.17, ry * 0.11)


# --- A. Noodle: a long Eastern dragon that floats on a little cloud ---------
def noodle(p):
    out = ell(170, GROUND + 2, 70, 6, '#000000', 0, 'opacity="0.06"')
    seg = [((96, 132), (140, 196), (176, 84), (214, 140)), ((214, 140), (238, 176), (268, 170), (288, 120))]
    d = 'M96 132 C140 196 176 84 214 140 C238 176 268 170 288 120'
    # cloud it rides on
    for x, y, r in ((150, 214, 20), (176, 206, 24), (204, 214, 20), (226, 220, 14), (128, 222, 14)):
        out += ell(x, y, r * 1.2, r * 0.8, '#FFFFFF', 3, 'opacity="0.95"')
    # mane tufts along the back
    for s in seg:
        for t in (0.12, 0.32, 0.52, 0.72, 0.9):
            x, y = bez(*s, t)
            out += flame(x + 3, y - 10, 22, 14, 8, p['mane'])
    # little legs hanging down
    for s, t in ((seg[0], 0.3), (seg[0], 0.8), (seg[1], 0.3), (seg[1], 0.75)):
        x, y = bez(*s, t)
        out += path(f'M{x - 5:.1f} {y + 6:.1f} L{x - 7:.1f} {y + 26:.1f} L{x + 7:.1f} {y + 26:.1f} L{x + 6:.1f} {y + 6:.1f} Z', p['coat'], 3)
        out += line(f'M{x - 7:.1f} {y + 28:.1f} l-3 4 M{x:.1f} {y + 28:.1f} l0 5 M{x + 7:.1f} {y + 28:.1f} l3 4', OL, 2.4)
    # the body: an outlined tube with a gold belly stripe
    out += f'<path d="{d}" stroke="{OL}" stroke-width="34" fill="none" stroke-linecap="round"/>'
    out += f'<path d="{d}" stroke="{p["coat"]}" stroke-width="27" fill="none" stroke-linecap="round"/>'
    out += f'<path d="{d}" stroke="{p["belly"]}" stroke-width="9" fill="none" stroke-linecap="round" transform="translate(0 8)" stroke-dasharray="7 4"/>'
    out += flame(292, 124, 34, 24, 14, p['mane'])
    # head: long snout, antlers, whiskers
    hx, hy = 84, 112
    out += path(f'M{hx + 22} {hy - 26} Q{hx + 30} {hy - 58} {hx + 50} {hy - 66} M{hx + 34} {hy - 48} L{hx + 48} {hy - 46}', 'none', 0)
    out += line(f'M{hx + 18} {hy - 24} Q{hx + 26} {hy - 56} {hx + 48} {hy - 64} M{hx + 30} {hy - 46} L{hx + 46} {hy - 44}', OL, 9)
    out += line(f'M{hx + 18} {hy - 24} Q{hx + 26} {hy - 56} {hx + 48} {hy - 64} M{hx + 30} {hy - 46} L{hx + 46} {hy - 44}', p['horn'], 5)
    out += flame(hx + 30, hy - 8, 30, 22, 18, p['mane'])
    out += ell(hx, hy, 38, 32, p['coat'], 4)
    out += ell(hx - 34, hy + 10, 30, 18, p['coat'], 4)
    out += ell(hx - 32, hy + 16, 22, 10, p['belly'], 0)
    out += ell(hx - 58, hy + 2, 3, 2.4, OL, 0, 'opacity="0.6"')
    out += line(f'M{hx - 58} {hy + 6} Q{hx - 80} {hy + 4} {hx - 84} {hy + 26} Q{hx - 86} {hy + 40} {hx - 74} {hy + 42}', OL, 2.6)
    out += line(f'M{hx - 52} {hy + 12} Q{hx - 68} {hy + 22} {hx - 64} {hy + 40}', OL, 2.4)
    out += line(f'M{hx - 50} {hy + 22} Q{hx - 38} {hy + 28} {hx - 26} {hy + 22}', OL, 2.5)
    out += face_side(hx - 6, hy - 6, 38, 32, 1.15)
    return mirror(out)


# --- B. Stompy: stands up on two big feet and faces you ----------------------
def stompy(p):
    out = shadow(160, 74)
    # thick tail on the ground behind, to the side, with spikes
    out += path('M190 222 Q250 236 272 206 Q262 228 196 238 Z', p['coat_dk'], 3.5)
    for x, y in ((226, 226), (246, 222), (262, 212)):
        out += path(f'M{x - 6} {y} L{x} {y - 12} L{x + 6} {y - 2} Z', p['wing'], 2.5)
    # small wings behind the shoulders
    out += wing((136, 150), (88, 110), (132, 176), 3, p['wing'], p['coat_dk'], 14)
    out += wing((184, 150), (232, 110), (188, 176), 3, p['wing'], p['coat_dk'], 14)
    # pear body, belly plates, big feet
    out += path('M160 120 C204 120 214 196 206 220 Q200 240 160 240 Q120 240 114 220 C106 196 116 120 160 120 Z', p['coat'], 4)
    out += path('M160 146 C186 146 192 200 186 222 Q160 236 134 222 C128 200 134 146 160 146 Z', p['belly'], 0)
    for y in (166, 184, 202, 218):
        out += line(f'M{140 + (y - 166) * 0.05:.1f} {y} Q160 {y + 6} {180 - (y - 166) * 0.05:.1f} {y}', p['belly_ln'], 2.4, 0.8)
    for s in (-1, 1):
        fx = 160 + s * 30
        out += ell(fx, GROUND - 6, 26, 12, p['coat_dk'], 4)
        out += line(f'M{fx - 12} {GROUND - 8} l-2 7 M{fx} {GROUND - 6} l0 7 M{fx + 12} {GROUND - 8} l2 7', '#FFF6E6', 3)
        # tiny arms held up in front
        out += path(f'M{160 + s * 40} {156} Q{160 + s * 30} {178} {160 + s * 16} {176} Q{160 + s * 18} {166} {160 + s * 30} {150} Z', p['coat'], 3.5)
    # head: wide, with a broad snout and two little teeth
    hx, hy = 160, 92
    for s in (-1, 1):
        out += horn(hx + s * 30, hy - 30, 30, 16, s * 16, p['horn'])
    for dx, h in ((-14, 10), (0, 14), (14, 10)):
        out += path(f'M{hx + dx - 6} {hy - 40} L{hx + dx} {hy - 40 - h} L{hx + dx + 6} {hy - 40} Z', p['wing'], 2.5)
    out += ell(hx, hy, 60, 46, p['coat'], 4)
    out += ell(hx, hy + 18, 40, 22, p['belly'], 0)
    out += ell(hx - 12, hy + 8, 3.2, 2.4, OL, 0, 'opacity="0.6"') + ell(hx + 12, hy + 8, 3.2, 2.4, OL, 0, 'opacity="0.6"')
    out += line(f'M{hx - 22} {hy + 22} Q{hx} {hy + 34} {hx + 22} {hy + 22}', OL, 3)
    out += path(f'M{hx - 10} {hy + 26} l3 7 l3 -6 Z M{hx + 4} {hy + 27} l3 6 l3 -7 Z', '#FFFFFF', 1.6)
    for s in (-1, 1):
        out += eye(hx + s * 26, hy - 10, 9, 12)
    out += blush(hx - 44, hy + 8, 9, 6) + blush(hx + 44, hy + 8, 9, 6)
    return svg(out)


# --- C. Puffball: a round dragon that is mostly head, and flies -------------
def puffball(p):
    out = ell(160, GROUND + 2, 36, 5, '#000000', 0, 'opacity="0.07"')
    cx, cy = 160, 118
    # big wings, up mid-flap
    out += wing((cx - 40, cy - 6), (cx - 136, cy - 70), (cx - 46, cy + 28), 4, p['wing'], p['coat_dk'], 30)
    out += wing((cx + 40, cy - 6), (cx + 136, cy - 70), (cx + 46, cy + 28), 4, p['wing'], p['coat_dk'], 30)
    # dangling feet and a curled tail
    out += path(f'M{cx + 30} {cy + 50} Q{cx + 60} {cy + 96} {cx + 40} {cy + 110} Q{cx + 22} {cy + 112} {cx + 30} {cy + 96}', 'none', 0)
    out += line(f'M{cx + 30} {cy + 50} Q{cx + 62} {cy + 96} {cx + 40} {cy + 110} Q{cx + 24} {cy + 112} {cx + 30} {cy + 98}', OL, 12)
    out += line(f'M{cx + 30} {cy + 50} Q{cx + 62} {cy + 96} {cx + 40} {cy + 110} Q{cx + 24} {cy + 112} {cx + 30} {cy + 98}', p['coat_dk'], 6)
    for s in (-1, 1):
        out += ell(cx + s * 20, cy + 66, 10, 13, p['coat_dk'], 3.2)
    for s in (-1, 1):
        out += horn(cx + s * 28, cy - 52, 26, 16, s * 14, p['horn'])
    out += ell(cx, cy, 64, 60, p['coat'], 4)
    out += ell(cx, cy + 22, 42, 30, p['belly'], 0)
    out += ell(cx - 8, cy + 14, 2.8, 2.2, OL, 0, 'opacity="0.6"') + ell(cx + 8, cy + 14, 2.8, 2.2, OL, 0, 'opacity="0.6"')
    out += path(f'M{cx - 12} {cy + 24} Q{cx} {cy + 40} {cx + 12} {cy + 24} Z', '#E9726B', 2.6)
    for s in (-1, 1):
        out += eye(cx + s * 26, cy - 6, 11, 14)
    out += blush(cx - 44, cy + 14, 10, 6) + blush(cx + 44, cy + 14, 10, 6)
    # flap lines
    for s in (-1, 1):
        out += line(f'M{cx + s * 120} {cy - 10} l{s * 14} 6 M{cx + s * 112} {cy + 6} l{s * 12} 8', OL, 2.4, 0.4)
    return svg(out)


# --- D. Wyvern: two legs, wings for arms, a long neck ------------------------
def wyvern(p):
    out = shadow(170, 86)
    bx, by = 186, 176
    # tail
    out += path(f'M{bx + 30} {by - 6} Q{bx + 80} {by + 10} {bx + 104} {by - 30} L{bx + 98} {by - 34} Q{bx + 74} {by - 6} {bx + 26} {by - 22} Z', p['coat'], 3.5)
    out += spade(bx + 100, by - 32, 1, p['wing'])
    # far wing-arm, folded, knuckle on the ground
    out += path(f'M{bx - 20} {by - 30} L{bx - 70} {by - 74} L{bx - 50} {GROUND - 4} Z', p['wing'], 3.5)
    out += line(f'M{bx - 20} {by - 30} L{bx - 70} {by - 74} L{bx - 50} {GROUND - 4}', p['coat_dk'], 7)
    # legs, body
    out += ell(bx + 14, GROUND - 22, 18, 26, p['coat_dk'], 3.5)
    out += ell(bx, by, 44, 34, p['coat'], 4)
    out += ell(bx - 8, by + 12, 28, 18, p['belly'], 0)
    out += ell(bx - 8, GROUND - 22, 20, 28, p['coat'], 3.5)
    out += ell(bx - 14, GROUND - 4, 18, 7, p['coat'], 3)
    # near wing-arm, folded: a bony arm and the membrane down to the ground
    out += path(f'M{bx - 24} {by - 20} L{bx - 84} {by - 86} Q{bx - 96} {by - 20} {bx - 72} {GROUND - 4} Q{bx - 52} {by + 10} {bx - 24} {by + 8} Z', p['wing'], 3.5)
    out += line(f'M{bx - 24} {by - 20} L{bx - 84} {by - 86} L{bx - 72} {GROUND - 4}', p['coat_dk'], 8)
    out += line(f'M{bx - 84} {by - 86} Q{bx - 60} {by - 40} {bx - 50} {by + 6}', p['coat_dk'], 3, 0.7)
    # long neck up to the head
    out += path(f'M{bx - 30} {by - 14} Q{bx - 30} {by - 70} {bx - 70} {by - 92} L{bx - 52} {by - 108} Q{bx - 6} {by - 80} {bx - 6} {by - 22} Z', p['coat'], 4)
    for i in range(4):
        y = by - 30 - i * 18
        out += path(f'M{bx - 14 - i * 8} {y} L{bx - 2 - i * 9} {y - 8} L{bx - 12 - i * 9} {y - 14} Z', p['belly'], 2.2)
    hx, hy = bx - 74, by - 108
    out += horn(hx + 20, hy - 18, 34, 14, 26, p['horn'])
    out += ell(hx, hy, 34, 28, p['coat'], 4)
    out += path(f'M{hx - 20} {hy - 8} Q{hx - 66} {hy - 4} {hx - 64} {hy + 12} Q{hx - 40} {hy + 26} {hx - 8} {hy + 20} Z', p['coat'], 4)
    out += ell(hx - 56, hy + 1, 2.8, 2.2, OL, 0, 'opacity="0.6"')
    out += line(f'M{hx - 56} {hy + 14} Q{hx - 36} {hy + 20} {hx - 16} {hy + 14}', OL, 2.5)
    out += face_side(hx + 2, hy - 4, 34, 28, 1.1)
    return mirror(out)


# --- E. Fluffy: a furry dragon with an ember mane, low like a pup ------------
def fluffy(p):
    out = shadow(164, 92)
    bx, by, brx, bry = 186, 190, 62, 38
    # plume tail
    for i, (x, y, h, ln) in enumerate(((bx + 70, by - 10, 46, 30), (bx + 82, by - 22, 40, 34), (bx + 64, by - 26, 36, 26))):
        out += flame(x, y, h, 30, ln, p['mane'])
    out += ell(bx - 34, GROUND - 14, 15, 16, p['coat_dk'], 3.5) + ell(bx + 40, GROUND - 14, 15, 16, p['coat_dk'], 3.5)
    f = egg(bx, by, brx, bry, back=0.05)
    out += path(tufts(f, 190, 350, 12, depth=0.04, tip=1.1, lean=5, seed=4) + ' Z', p['coat'], 4)
    out += ell(bx, by, brx * 0.98, bry * 0.95, p['coat'], 0)
    out += ell(bx - 10, by + 14, brx * 0.55, bry * 0.42, p['belly'], 0)
    out += ell(bx - 48, GROUND - 12, 16, 16, p['coat'], 3.5) + ell(bx + 28, GROUND - 12, 16, 16, p['coat'], 3.5)
    # little feathered wing
    for i in range(3):
        out += flame(bx + 6 + i * 10, by - bry * 0.6, 34 - i * 6, 16, 22, p['wing'])
    # ember ruff around the neck
    hx, hy, rx, ry = 104, 134, 46, 40
    rf = egg(hx + 6, hy + 8, rx * 1.18, ry * 1.2)
    out += path(tufts(rf, -40, 300, 16, depth=0.05, tip=1.16, lean=0, seed=7, puff=0.05) + ' Z', p['mane'], 3.5)
    out += horn(hx + 10, hy - ry * 0.85, 26, 14, 14, p['horn']) + horn(hx + 30, hy - ry * 0.7, 24, 14, 18, p['horn'])
    out += ell(hx, hy, rx, ry, p['coat'], 4)
    out += ell(hx - rx * 0.72, hy + ry * 0.3, rx * 0.5, ry * 0.38, p['coat'], 4)
    out += ell(hx - rx * 0.68, hy + ry * 0.42, rx * 0.36, ry * 0.2, p['belly'], 0)
    out += ell(hx - rx * 1.1, hy + ry * 0.18, 2.8, 2.2, OL, 0, 'opacity="0.6"')
    out += line(f'M{hx - rx * 1.06:.1f} {hy + ry * 0.56:.1f} Q{hx - rx * 0.9:.1f} {hy + ry * 0.68:.1f} {hx - rx * 0.66:.1f} {hy + ry * 0.58:.1f}', OL, 2.5)
    out += face_side(hx - rx * 0.12, hy - ry * 0.12, rx, ry, 1.1)
    out += puff(hx - rx * 1.6, hy - ry * 0.2, 0.7)
    return mirror(out)


# --- F. Gecko: low and sprawled, with crystal spikes down its back ----------
def gecko(p):
    out = ell(170, GROUND + 2, 112, 7, '#000000', 0, 'opacity="0.07"')
    # long tail curling up at the end
    out += path('M226 214 Q282 230 300 196 Q306 178 292 176 Q296 196 276 212 Q252 226 222 200 Z', p['coat'], 3.5)
    # sprawled legs: elbows out, feet flat
    for x, s in ((118, -1), (206, 1)):
        out += path(f'M{x} 206 Q{x + s * 26} 196 {x + s * 34} 228 L{x + s * 22} 232 Q{x + s * 16} 214 {x} 222 Z', p['coat_dk'], 3.5)
        out += ell(x + s * 30, GROUND - 6, 14, 7, p['coat_dk'], 3)
    # body low to the ground
    out += path('M100 206 Q110 176 168 174 Q224 174 236 204 Q232 226 168 228 Q108 228 100 206 Z', p['coat'], 4)
    out += path('M116 214 Q168 230 220 214 Q200 224 168 224 Q132 224 116 214 Z', p['belly'], 0)
    # crystal spikes along the back
    for i, (x, h) in enumerate(((138, 22), (158, 30), (178, 34), (198, 28), (216, 20), (252, 16), (272, 14))):
        y = 178 if x < 230 else (214 - (x - 240) * 0.9)
        col = p['gem'] if i % 2 == 0 else p['gem2']
        out += path(f'M{x - 8} {y + 4} L{x - 3} {y - h} L{x + 4} {y - h + 6} L{x + 9} {y + 4} Z', col, 2.6)
        out += line(f'M{x - 3} {y - h} L{x + 1} {y + 2}', '#FFFFFF', 1.6, 0.6)
    for x, s in ((136, -1), (196, 1)):
        out += path(f'M{x} 212 Q{x + s * 30} 202 {x + s * 38} 234 L{x + s * 24} 238 Q{x + s * 18} 220 {x} 226 Z', p['coat'], 3.5)
        out += ell(x + s * 34, GROUND - 4, 15, 7, p['coat'], 3)
        out += line(f'M{x + s * 34 - 10} {GROUND - 2} l-3 5 M{x + s * 34} {GROUND} l0 5 M{x + s * 34 + 10} {GROUND - 2} l3 5', OL, 2.2)
    # a wide, flat head with a big smile
    hx, hy = 78, 194
    out += path(f'M{hx + 30} {hy - 20} L{hx + 48} {hy - 40} L{hx + 44} {hy - 14} Z', p['gem'], 2.6)
    out += path(f'M{hx - 46} {hy + 6} Q{hx - 44} {hy - 30} {hx} {hy - 32} Q{hx + 40} {hy - 30} {hx + 40} {hy + 2} Q{hx + 30} {hy + 26} {hx} {hy + 26} Q{hx - 40} {hy + 26} {hx - 46} {hy + 6} Z', p['coat'], 4)
    out += line(f'M{hx - 42} {hy + 8} Q{hx - 10} {hy + 22} {hx + 14} {hy + 10}', OL, 2.8)
    out += ell(hx - 38, hy - 8, 2.6, 2, OL, 0, 'opacity="0.6"')
    out += eye(hx + 6, hy - 14, 9, 12) + blush(hx + 22, hy + 6, 8, 5)
    return mirror(out)


OPTIONS = {
    'A': dict(name='Noodle', note='A long Eastern dragon with whiskers and a red mane. It floats along on a little cloud instead of walking.',
              draw=noodle, coat='#5FBF8F', belly='#F6D776', mane='#E8604C', horn='#FFF1CC'),
    'B': dict(name='Stompy', note='Stands up on two big feet, faces you, tiny arms, a thick tail. Stomps about.',
              draw=stompy, coat='#E05A4F', coat_dk='#C2463D', belly='#FFD98A', belly_ln='#E5B45C', wing='#F7A35C', horn='#FFF1D0'),
    'C': dict(name='Puffball', note='Almost all head, with big wings. It flies around the desk and only lands to rest.',
              draw=puffball, coat='#FFB347', coat_dk='#E8922E', belly='#FFE7B0', wing='#F27A3A', horn='#FFF6E0'),
    'D': dict(name='Wyvern', note='Two legs and wings for arms, a long neck. Walks on its wing-knuckles like a bat.',
              draw=wyvern, coat='#3FA7A3', coat_dk='#2E8783', belly='#E9F3D9', wing='#8064B4', horn='#F2E6C8'),
    'E': dict(name='Fluffy', note='A furry charcoal dragon with an ember-orange ruff and a plume tail; puffs smoke.',
              draw=fluffy, coat='#6A6470', coat_dk='#544F5A', belly='#A9A2AE', mane='#F59E4C', wing='#F7BD7A', horn='#FFE9C2'),
    'F': dict(name='Gecko', note='Low and sprawled like a lizard, with crystal spikes down its back and a wide grin.',
              draw=gecko, coat='#C94A6A', coat_dk='#A93A56', belly='#F7C9C2', gem='#9EE6F0', gem2='#FFD3E0'),
}


def build(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    pairs = []
    for key, o in OPTIONS.items():
        sp = f'{out_dir}/dragon-r3-{key}.svg'
        with open(sp, 'w') as fh:
            fh.write(o['draw'](o))
        pairs.append((sp, sp[:-4] + '.png'))
    render(pairs, os.path.join(tempfile.gettempdir(), 'dragon_r3_render.log'))


if __name__ == '__main__':
    build(HERE + '/out/dragon-r3')
