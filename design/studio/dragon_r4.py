"""Dragon, studio round 4: the Noodle (round 3, A), worked up in detail.

Design note (2026-12-16): the developer picked the Noodle, an Eastern dragon
that bounds and flies between little clouds that appear and fade as it goes.
As a Legendary it gets more parts than an everyday critter: a head built from
a dozen pieces (skull, snout, nose, jaw, fang, brow, ear fin, cheek frills,
beard, two antlers, whiskers), four legs with knee tufts and talons, belly
plates, back scales, a mane down the spine and a flame tuft on the tail.

The body is drawn along a spine: a chain of equal-length bones whose angles
follow a wave. Every part (belly plates, scales, mane, legs) hangs off a
point on that chain, so the rig can later bend the same drawing into any pose
and the spine moves as one piece. Sheet 2 shows the bones and three poses.

    python design/studio/dragon_r4.py   ->  design/studio/out/dragon-r4/
"""
import math
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OL, W, H, GROUND, GODOT, svg, path, ell, line, eye, blush, HERE
from sheet import sheet

BONES = 30


# --- the spine ---------------------------------------------------------------
def spine(length=228, amp=1.1, waves=1.5, phase=0.9, rise=0.0):
    """Points from the neck (index 0) to the tail tip. Each bone has the same
    length; its angle is a wave along the body, so the drawing keeps its
    length whatever the pose (which is what the rig needs)."""
    ds = length / BONES
    pts = [(0.0, 0.0)]
    for i in range(BONES):
        u = (i + 0.5) / BONES
        th = math.pi + rise + amp * (0.55 + 0.6 * u) * math.sin(2 * math.pi * waves * u + phase)
        x, y = pts[-1]
        pts.append((x + math.cos(th) * ds, y + math.sin(th) * ds))
    return pts


def frames(pts):
    """Tangent (towards the tail) and back normal at each point."""
    out = []
    for i in range(len(pts)):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        m = math.hypot(tx, ty) or 1
        tx, ty = tx / m, ty / m
        out.append(((tx, ty), (-ty, tx)))  # back normal: up, when the tail trails to the left
    return out


def width(u):
    """Half the body's thickness at u (0 = neck, 1 = tail tip)."""
    return (4 + 12 * (1 - u) ** 0.8) * (0.8 + 0.2 * min(1, u / 0.12))


def smooth(pts, closed=False):
    """Catmull-Rom through the points, as an SVG path."""
    if closed:
        P = [pts[-1]] + pts + pts[:2]
    else:
        P = [pts[0]] + pts + [pts[-1]]
    d = f'M{P[1][0]:.1f} {P[1][1]:.1f}'
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f' C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}'
    return d + (' Z' if closed else '')


def at(pts, fr, s):
    """Point, tangent, normal and half-width at fraction s along the spine."""
    f = s * (len(pts) - 1)
    i = min(int(f), len(pts) - 2)
    k = f - i
    p = (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)
    return p, fr[i][0], fr[i][1], width(s)


def off(p, n, d):
    return (p[0] + n[0] * d, p[1] + n[1] * d)


# --- small parts -------------------------------------------------------------
def tuft(x, y, dx, dy, h, w, fill, sw=2.4, curl=0.3):
    """A flame-shaped tuft from a base at (x, y), pointing along (dx, dy)."""
    a = math.degrees(math.atan2(dx, -dy))
    lean = h * curl
    d = (f'M{-w / 2:.1f} 0 Q{-w * 0.6:.1f} {-h * 0.55:.1f} {lean:.1f} {-h:.1f} '
         f'Q{w * 0.15:.1f} {-h * 0.5:.1f} {w / 2:.1f} 0 Z')
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.1f})">' + path(d, fill, sw) + '</g>'


def tube(d, fill, w, sw=3.0):
    return (f'<path d="{d}" stroke="{OL}" stroke-width="{w + sw * 2:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{fill}" stroke-width="{w:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def cloud(cx, cy, k=1.0, op=1.0, p=None):
    """An auspicious cloud: round lobes, curls and a trailing wisp."""
    lobes = [(-30, 4, 11), (-14, -4, 15), (6, -9, 17), (24, -2, 13), (38, 5, 9), (2, 6, 20)]
    shade = p['cloud_ln'] if p else '#C9BCD8'
    o = line(f'M{cx - 52 * k:.1f} {cy + 12 * k:.1f} Q{cx - 10 * k:.1f} {cy + 20 * k:.1f} {cx + 48 * k:.1f} {cy + 12 * k:.1f}', OL, 5.4 * k)
    o += line(f'M{cx - 52 * k:.1f} {cy + 12 * k:.1f} Q{cx - 10 * k:.1f} {cy + 20 * k:.1f} {cx + 48 * k:.1f} {cy + 12 * k:.1f}', '#FFFFFF', 2.2 * k)
    for x, y, r in lobes:
        o += ell(cx + x * k, cy + y * k, r * k * 1.15, r * k * 0.9, '#FFFFFF', 3.2)
    for x, y, r in lobes:
        o += ell(cx + x * k, cy + y * k, r * k * 1.15 - 1.8, r * k * 0.9 - 1.8, '#FFFFFF', 0)
    for x, y, r in ((-14, -4, 15), (6, -9, 17), (24, -2, 13)):
        r *= k * 0.45
        X, Y = cx + x * k, cy + y * k
        o += line(f'M{X - r:.1f} {Y + r * 0.3:.1f} A{r:.1f} {r:.1f} 0 1 1 {X + r * 0.2:.1f} {Y + r:.1f} '
                  f'A{r * 0.5:.1f} {r * 0.5:.1f} 0 1 1 {X + r * 0.1:.1f} {Y:.1f}', shade, 2.2)
    o += line(f'M{cx - 34 * k:.1f} {cy + 10 * k:.1f} Q{cx:.1f} {cy + 16 * k:.1f} {cx + 36 * k:.1f} {cy + 10 * k:.1f}', shade, 2.0)
    return f'<g opacity="{op}">{o}</g>'


def antler(x, y, fill, k=1.0):
    d = (f'M{x:.1f} {y:.1f} C{x - 2 * k:.1f} {y - 14 * k:.1f} {x - 8 * k:.1f} {y - 26 * k:.1f} {x - 20 * k:.1f} {y - 36 * k:.1f} '
         f'M{x - 3 * k:.1f} {y - 12 * k:.1f} Q{x + 6 * k:.1f} {y - 18 * k:.1f} {x + 10 * k:.1f} {y - 28 * k:.1f} '
         f'M{x - 10 * k:.1f} {y - 26 * k:.1f} Q{x - 6 * k:.1f} {y - 36 * k:.1f} {x - 2 * k:.1f} {y - 42 * k:.1f}')
    return tube(d, fill, 4.6 * k, 2.4)


def leg(hip, reach, p, far=False):
    """Thigh, shin, a knee tuft and a foot with four talons."""
    coat = p['coat_dk'] if far else p['coat']
    hx, hy = hip
    kx, ky = hx + reach * 12, hy + 19
    fx, fy = kx + reach * 4, ky + 16
    o = tuft(kx - reach * 2, ky, -reach, 0.5, 13, 9, p['mane_dk'] if far else p['mane'], 2.2)
    o += tube(f'M{hx:.1f} {hy:.1f} L{kx:.1f} {ky:.1f} L{fx:.1f} {fy:.1f}', coat, 8.5, 2.8)
    o += f'<g transform="translate({hx:.1f} {hy:.1f}) rotate({reach * 30:.1f})">' + ell(0, 2, 8, 10, coat, 3.2) + '</g>'
    for a in (-0.9, -0.3, 0.3, 0.9):
        ax = fx + math.sin(a + reach * 0.5) * 6
        ay = fy + math.cos(a) * 4
        tx = fx + math.sin(a + reach * 0.5) * 12
        ty = fy + math.cos(a) * 9 + 1
        c = f'M{ax:.1f} {ay:.1f} Q{(ax + tx) / 2 + reach * 2:.1f} {(ay + ty) / 2 + 2:.1f} {tx:.1f} {ty:.1f}'
        o += line(c, OL, 4.6) + line(c, p['claw'], 2.0)
    o += ell(fx, fy, 6.5, 5, coat, 2.8)
    return o


# --- the head (local: +x forward, -y up, origin at the neck joint) -----------
def head(p, pearl=False):
    o = antler(10, -20, p['horn_dk'], 1.0)                          # far antler
    for x, y, dx, dy, h, w in ((-2, -18, -1, -0.5, 30, 15), (-8, -6, -1, -0.1, 34, 16),
                               (-6, 8, -1, 0.35, 28, 14), (4, -24, -0.6, -1, 22, 12)):
        o += tuft(x, y, dx, dy, h, w, p['mane'])                      # mane off the skull
    for x, y, dx, dy, h in ((2, 12, -0.8, 0.7, 20), (10, 16, -0.4, 1, 18)):
        o += tuft(x, y, dx, dy, h, 11, p['mane_dk'])                  # cheek frills
    for x, y, dx, h in ((30, 18, -0.3, 18), (38, 20, -0.1, 16), (46, 19, 0.15, 13)):
        o += tuft(x, y, dx, 1, h, 9, p['mane'], 2.2)                  # beard
    o += path('M30 9 L64 9 L60 15 L32 14 Z', '#8E3B46', 2.4)          # mouth
    o += path('M28 10 C40 12 54 13 62 13 C64 18 60 22 54 22 C42 22 32 21 26 16 Z', p['coat'], 3.2)  # jaw
    o += ell(44, 19, 14, 3.2, p['belly'], 0)
    o += path('M-2 -8 L-30 -20 Q-25 -12 -30 -5 Q-24 -3 -28 5 L-2 2 Z', p['fin'], 2.6)  # ear fin
    o += line('M-4 -6 L-24 -14 M-4 -2 L-24 0', p['coat_dk'], 2.0, 0.8)
    o += path('M-14 8 C-20 -8 -8 -26 10 -26 C24 -26 30 -20 34 -15 C42 -14 56 -15 64 -14 '
              'C72 -13 76 -6 74 0 C72 6 66 8 60 8 L30 9 C20 16 -4 20 -14 8 Z', p['coat'], 3.6)  # skull and snout
    o += path('M32 7 C44 6 56 6 64 6 C62 9 58 9 54 9 L34 10 Z', p['belly'], 0)
    o += ell(66, -8, 9, 7.5, p['coat'], 3.2)                           # nose
    o += line('M62 -9 Q65 -13 68 -10 Q69 -7 66 -7', OL, 2.2)
    o += path('M56 8 l3 6 l3 -6 Z', '#FFFFFF', 1.6)                    # fang
    o += line('M4 -21 Q18 -30 32 -17', OL, 3.0)                       # brow
    o += tuft(8, -22, -1, -0.6, 12, 8, p['horn'], 2.0)                # brow spike
    o += eye(20, -9, 8.5, 10.5) + ell(35, 1, 7.5, 4.5, '#F27C8E', 0, 'opacity="0.8"')
    o += line('M30 -6 L33 -8 M40 -10 L44 -11 M50 -11 L54 -11', p['coat_dk'], 1.8, 0.7)  # snout ridges
    o += antler(4, -22, p['horn'], 1.05)                               # near antler
    for d in ('M70 3 C86 8 86 28 70 36 C56 44 58 60 74 64', 'M62 7 C68 22 56 32 44 36 C32 40 30 52 40 60'):
        o += line(d, OL, 2.6)                                         # whiskers
    if pearl:
        o += f'<g opacity="0.9">{tuft(76, -42, 0.5, -1, 15, 9, p["mane"], 2.0)}{tuft(68, -38, -0.8, -0.6, 12, 8, p["mane"], 2.0)}</g>'
        o += ell(74, -34, 9, 9, '#FFF8E8', 3.0) + ell(71, -37, 3.4, 2.6, '#FFFFFF', 0) + ell(76, -31, 5, 4, p['belly'], 0, 'opacity="0.5"')
    return o


# --- the whole dragon ----------------------------------------------------------
def dragon(p, pose=None, clouds=True, bones=False, ghost=False):
    pose = pose or {}
    pts = spine(**pose.get('spine', {}))
    fr = frames(pts)
    t0 = fr[0][0]
    ha = math.degrees(math.atan2(-t0[1], -t0[0])) * 0.6 + pose.get('nod', -6)
    # centre the drawing: body plus a box for the head
    xs = [q[0] for q in pts] + [pts[0][0] + 90, pts[-1][0] - 26]
    ys = [q[1] for q in pts] + [pts[0][1] - 50, pts[0][1] + 60]
    dx = 160 - (min(xs) + max(xs)) / 2 + pose.get('dx', -6 if p.get('pearl') else 0)
    dy = 118 - (min(ys) + max(ys)) / 2 + pose.get('dy', 0)
    pts = [(x + dx, y + dy) for x, y in pts]
    n = len(pts) - 1

    o = ell(160, GROUND + 2, 90, 6, '#000000', 0, 'opacity="0.05"')
    legs = [(0.25, 0.9), (0.62, -0.6)]
    feet = []
    for s, r in legs:
        q, t, nb, w = at(pts, fr, s)
        feet.append((q[0] + r * 16, q[1] + w * 0.4 + 35))
    if clouds:
        o += cloud(feet[0][0] + 4, feet[0][1] + 14, 0.9, 1.0, p)
        o += cloud(feet[1][0] - 6, feet[1][1] + 14, 0.75, 0.55, p)
    # far legs and the far side of the tail tuft, behind the body
    for s, r in legs:
        q, t, nb, w = at(pts, fr, s - 0.025)
        o += leg(off(q, nb, -w * 0.2), r * 0.8, p, far=True)
    q, t, nb, w = at(pts, fr, 1.0)
    for a, h in ((-45, 26), (-15, 32), (15, 30), (45, 22)):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        o += tuft(q[0] - t[0] * 2, q[1] - t[1] * 2, t[0] * c - t[1] * s_, t[0] * s_ + t[1] * c, h, 15, p['mane'] if a % 30 else p['mane_dk'])
    # mane down the spine: base hidden inside the body
    i = 0
    s = 0.04
    while s < 0.93:
        q, t, nb, w = at(pts, fr, s)
        b = off(q, nb, w * 0.6)
        o += tuft(b[0], b[1], nb[0] + t[0] * 0.9, nb[1] + t[1] * 0.9, 9 + w * 0.75, 9 + w * 0.35,
                  p['mane'] if i % 2 == 0 else p['mane_dk'], 2.4)
        s += 0.045
        i += 1
    # body
    up = [off(pts[k], fr[k][1], width(k / n)) for k in range(n + 1)]
    dn = [off(pts[k], fr[k][1], -width(k / n)) for k in range(n + 1)]
    o += path(smooth(up + dn[::-1], True), p['coat'], 3.8)
    bt = [off(pts[k], fr[k][1], -width(k / n) * 0.12) for k in range(n)]
    bb = [off(pts[k], fr[k][1], -width(k / n) * 0.93) for k in range(n)]
    o += path(smooth(bt + bb[::-1], True), p['belly'], 0)
    s = 0.03
    while s < 0.95:                                                     # belly plates
        q, t, nb, w = at(pts, fr, s)
        a, b = off(q, nb, -w * 0.14), off(q, nb, -w * 0.9)
        o += line(f'M{a[0]:.1f} {a[1]:.1f} Q{(a[0] + b[0]) / 2 + t[0] * 2.5:.1f} {(a[1] + b[1]) / 2 + t[1] * 2.5:.1f} {b[0]:.1f} {b[1]:.1f}',
                  p['belly_ln'], 1.8, 0.9)
        s += 0.028
    row = 0
    for frac in (0.28, 0.66):                                           # back scales
        s = 0.05 + 0.017 * row
        while s < 0.9:
            q, t, nb, w = at(pts, fr, s)
            c = off(q, nb, w * frac)
            a, b = off(c, nb, 3.4), off(c, nb, -3.4)
            m = (c[0] + t[0] * 5, c[1] + t[1] * 5)
            o += line(f'M{a[0]:.1f} {a[1]:.1f} Q{m[0]:.1f} {m[1]:.1f} {b[0]:.1f} {b[1]:.1f}', p['coat_dk'], 1.6, 0.75)
            s += 0.034
        row += 1
    hl = [off(pts[k], fr[k][1], width(k / n) * 0.5) for k in range(1, int(n * 0.85))]
    o += line(smooth(hl), '#FFFFFF', 2.6, 0.3)                          # shine along the back
    # near legs
    for s, r in legs:
        q, t, nb, w = at(pts, fr, s)
        o += leg(off(q, nb, -w * 0.35), r, p)
    # head
    o += f'<g transform="translate({pts[0][0]:.1f} {pts[0][1]:.1f}) rotate({ha:.1f})">{head(p, p.get("pearl"))}</g>'
    if bones:
        o = f'<g opacity="0.35">{o}</g>'
        for k in range(n):
            o += line(f'M{pts[k][0]:.1f} {pts[k][1]:.1f} L{pts[k + 1][0]:.1f} {pts[k + 1][1]:.1f}', '#7A4FC9', 2.6)
        for k in range(n + 1):
            o += f'<circle cx="{pts[k][0]:.1f}" cy="{pts[k][1]:.1f}" r="{3.4 if k % 5 == 0 else 2.2}" fill="#7A4FC9"/>'
        for s, r in legs:
            q, t, nb, w = at(pts, fr, s)
            o += f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="5" fill="none" stroke="#E0457B" stroke-width="2.4"/>'
    return svg(o)


OPTIONS = {
    'A': dict(name='Jade', note='As picked: jade green, gold belly, red mane, cream antlers.',
              coat='#4DB88A', coat_dk='#3A9A72', belly='#F6D776', belly_ln='#D9B24E', mane='#E8604C', mane_dk='#C9483A',
              fin='#F6D776', horn='#FFF1CC', horn_dk='#E6D3A6', claw='#FFF6E6', cloud_ln='#C9BCD8'),
    'B': dict(name='Imperial', note='Red and gold, the classic; chases a flaming pearl.', pearl=True,
              coat='#D9473C', coat_dk='#B5372E', belly='#F8CF5A', belly_ln='#D9A93A', mane='#F7A93B', mane_dk='#E08A22',
              fin='#F8CF5A', horn='#FFF1CC', horn_dk='#E6D3A6', claw='#FFF6E6', cloud_ln='#E7C9B8'),
    'C': dict(name='Azure', note='Sky blue with a sea-green mane and pearly belly.',
              coat='#4A8FD8', coat_dk='#3772B8', belly='#FCEBD5', belly_ln='#E2C7A6', mane='#4FD1B8', mane_dk='#36AE97',
              fin='#B8E8F5', horn='#FFF1CC', horn_dk='#E6D3A6', claw='#FFF6E6', cloud_ln='#BFD3EA'),
    'D': dict(name='Midnight', note='The app\'s own purples: violet coat, pink belly, gold mane.',
              coat='#6C4FA8', coat_dk='#553C8A', belly='#F3C6E0', belly_ln='#D9A1C3', mane='#FFC857', mane_dk='#E8A93A',
              fin='#F3C6E0', horn='#FFF1CC', horn_dk='#E6D3A6', claw='#FFF6E6', cloud_ln='#C9BCD8'),
}

POSES = {
    'glide': dict(name='Glide (as drawn)'),
    'rise': dict(name='Rising', spine=dict(amp=0.85, waves=1.1, phase=1.6, rise=0.25), nod=-14),
    'coil': dict(name='Pounce', spine=dict(length=270, amp=1.25, waves=0.95, phase=-0.4), nod=4),
}


def render(pairs, scale):
    with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as fh:
        for a, b in pairs:
            fh.write(f'{a}|{b}\n')
    log = os.path.join(tempfile.gettempdir(), 'dragon_r4_render.log')
    subprocess.run([GODOT, '--headless', '--log-file', log, '-s', HERE + '/render.gd', '--', fh.name, str(scale)],
                   check=True, capture_output=True)
    os.remove(fh.name)


def write(out_dir, name, s):
    sp = f'{out_dir}/{name}.svg'
    with open(sp, 'w') as fh:
        fh.write(s)
    return sp, sp[:-4] + '.png'


def build(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    big, small = [], []
    for key, o in OPTIONS.items():
        big.append(write(out_dir, f'dragon-r4-{key}', dragon(o)))
    for key, ps in POSES.items():
        big.append(write(out_dir, f'dragon-r4-pose-{key}', dragon(OPTIONS['A'], ps, clouds=key != 'coil')))
    big.append(write(out_dir, 'dragon-r4-bones', dragon(OPTIONS['A'], bones=True, clouds=False)))
    os.makedirs(out_dir + '/1x', exist_ok=True)
    small.append(write(out_dir + '/1x', 'dragon-r4-A-1x', dragon(OPTIONS['A'])))
    render(big, 2.0)
    render(small, 1.0)
    P = [b for _, b in big]
    sheet([P[0:2], P[2:4]], out_dir + '/_sheet1.png')
    sheet([P[4:6], [P[6], P[7]]], out_dir + '/_sheet2.png')


if __name__ == '__main__':
    build(HERE + '/out/dragon-r4')
