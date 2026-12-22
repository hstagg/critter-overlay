"""Dragon, studio round 5: the Noodle rebuilt from segments so it can coil.

Design note (2026-12-16): the developer kept all four colours from round 4
and asked for more detail and a stronger shape, inspired by a cartoon Chinese
dragon (general traits only: a big mane around the head, branching antlers,
scales all over, gold belly plates, a fin down the back, strong clawed legs,
a flame tail, a high arch between the front and back legs). Movement should
be able to coil the body into S shapes and loops.

So the body is no longer one outline. It is a chain of segments along the
spine, each drawn as its own piece (fill, belly plates, scales, fin, side
outlines) and sorted by depth. Where a loop crosses itself, the nearer
segments are drawn over the farther ones, as a rig will do. A pose is a few
key points with a depth; the spine is resampled to equal bones through them.

    python design/studio/dragon_r5.py   ->  design/studio/out/dragon-r5/
"""
import math
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OL, W, H, GROUND, GODOT, svg, path, ell, line, eye, HERE
from sheet import sheet

BONES = 36
LENGTH = 320
HEAD_FIT = False   # round 6: fit the frame to the turned head's real corners
THICK = 1.0        # round 6: the body's thickness
LIZARD = False     # round 6: legs splay to both sides of the body, feet follow the leg
CHEST = None       # round 6: where the chest puffs out (0..1 along the body), set per pose
LEGS = dict(thigh=18, shin=15, hip=9.5, knee=6.4, knee2=6.2, ankle=4.6)   # lengths and radii


def f1(v):
    return f'{v:.1f}'


def P(q):
    return f'{q[0]:.1f} {q[1]:.1f}'


# --- the spine ---------------------------------------------------------------
def catmull(keys, per=24):
    K = [keys[0]] + keys + [keys[-1]]
    out = []
    for i in range(1, len(K) - 2):
        p0, p1, p2, p3 = K[i - 1], K[i], K[i + 1], K[i + 2]
        for k in range(per):
            t = k / per
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(3)))
    out.append(keys[-1])
    return out


def spine(keys):
    """BONES + 1 points (x, y, depth), equal bones, neck first."""
    keys = [k if len(k) == 3 else (k[0], k[1], 0.0) for k in keys]
    d = catmull(keys)
    cum = [0.0]
    for a, b in zip(d, d[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    k = LENGTH / cum[-1]
    out, j = [], 0
    for i in range(BONES + 1):
        s = cum[-1] * i / BONES
        while j < len(cum) - 2 and cum[j + 1] < s:
            j += 1
        f = (s - cum[j]) / ((cum[j + 1] - cum[j]) or 1)
        a, b = d[j], d[j + 1]
        out.append(tuple(a[m] + (b[m] - a[m]) * f for m in range(3)))
    x0, y0 = out[0][0], out[0][1]
    spine.last = (x0, y0, k)
    return [((x - x0) * k, (y - y0) * k, z) for x, y, z in out]


def width(u):
    w = THICK * (4.5 + 11.5 * (1 - u) ** 0.7) * (0.8 + 0.2 * min(1, u / 0.1))
    if CHEST is not None:
        w *= 1 + 0.28 * math.exp(-((u - CHEST) / 0.07) ** 2)
    return w


def placed(pts, k):
    """Points already on the page (a 3D study's projection, in its own units), put
    where spine() puts its own: the first at 0, scaled by k. As spine(), it
    leaves (x0, y0, k) in spine.last."""
    x0, y0 = pts[0][0], pts[0][1]
    spine.last = (x0, y0, k)
    return [((x - x0) * k, (y - y0) * k, z) for x, y, z in pts]


class Body:
    def __init__(self, pts, wk=None):
        self.wk = wk                                    # 3D studies: each point's size for its distance (perspective)
        self.p = [(x, y) for x, y, _ in pts]
        self.z = [z for _, _, z in pts]
        self.n = len(pts) - 1
        self.t, self.nb = [], []
        for i in range(self.n + 1):
            a, b = self.p[max(0, i - 1)], self.p[min(self.n, i + 1)]
            tx, ty = b[0] - a[0], b[1] - a[1]
            m = math.hypot(tx, ty) or 1
            self.t.append((tx / m, ty / m))
            self.nb.append((-ty / m, tx / m))          # the back's side

    def w(self, i):
        return width(i / self.n) * (self.wk[i] if self.wk else 1.0)

    def k_at(self, s):
        if not self.wk:
            return 1.0
        f = s * self.n
        i = min(int(f), self.n - 1)
        return self.wk[i] + (self.wk[i + 1] - self.wk[i]) * (f - i)

    def side(self, f):
        fs = f if isinstance(f, (list, tuple)) else [f] * (self.n + 1)      # one across-the-body place, or one per point
        return [(self.p[i][0] + self.nb[i][0] * self.w(i) * fs[i], self.p[i][1] + self.nb[i][1] * self.w(i) * fs[i]) for i in range(self.n + 1)]

    def at(self, s):
        f = s * self.n
        i = min(int(f), self.n - 1)
        k = f - i
        p = (self.p[i][0] + (self.p[i + 1][0] - self.p[i][0]) * k, self.p[i][1] + (self.p[i + 1][1] - self.p[i][1]) * k)
        return p, self.t[i], self.nb[i], width(s) * self.k_at(s), self.z[i], i


def piece(L, i, rev=False):
    """The cubic of a Catmull-Rom curve through L between points i and i + 1."""
    n = len(L) - 1
    p0, p1, p2, p3 = L[max(0, i - 1)], L[i], L[i + 1], L[min(n, i + 2)]
    c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
    c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
    if rev:
        return f'C{P(c2)} {P(c1)} {P(p1)}'
    return f'C{P(c1)} {P(c2)} {P(p2)}'


def off(p, n, d):
    return (p[0] + n[0] * d, p[1] + n[1] * d)


# --- small parts -------------------------------------------------------------
def tuft(x, y, dx, dy, h, w, fill, sw=2.4, curl=0.3):
    a = math.degrees(math.atan2(dx, -dy))
    lean = h * curl
    d = (f'M{-w / 2:.1f} 0 Q{-w * 0.6:.1f} {-h * 0.55:.1f} {lean:.1f} {-h:.1f} '
         f'Q{w * 0.15:.1f} {-h * 0.5:.1f} {w / 2:.1f} 0 Z')
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.1f})">' + path(d, fill, sw) + '</g>'


def lock(x, y, dx, dy, h, w, fill, sw=2.4, curl=0.45):
    """A mane lock: a long flame with a hooked tip and a parting line."""
    a = math.degrees(math.atan2(dx, -dy))
    c = h * curl
    d = (f'M{-w / 2:.1f} 0 C{-w * 0.7:.1f} {-h * 0.4:.1f} {-w * 0.1 + c * 0.3:.1f} {-h * 0.8:.1f} {c:.1f} {-h:.1f} '
         f'C{c * 0.55:.1f} {-h * 0.86:.1f} {w * 0.35:.1f} {-h * 0.45:.1f} {w / 2:.1f} 0 Z')
    v = f'M{-w * 0.05:.1f} {-h * 0.1:.1f} Q{-w * 0.1 + c * 0.2:.1f} {-h * 0.5:.1f} {c * 0.6:.1f} {-h * 0.82:.1f}'
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.1f})">' + path(d, fill, sw)
            + line(v, OL, 1.5, 0.45) + '</g>')


def tube(d, fill, w, sw=3.0):
    return (f'<path d="{d}" stroke="{OL}" stroke-width="{w + sw * 2:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{fill}" stroke-width="{w:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def capsule(a, b, ra, rb, fill, sw=3.0):
    """A tapered limb from a (radius ra) to b (radius rb), outlined as one shape."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    m = math.hypot(dx, dy) or 1
    nx, ny = -dy / m, dx / m
    quad = (f'M{f1(a[0] + nx * ra)} {f1(a[1] + ny * ra)} L{f1(b[0] + nx * rb)} {f1(b[1] + ny * rb)} '
            f'L{f1(b[0] - nx * rb)} {f1(b[1] - ny * rb)} L{f1(a[0] - nx * ra)} {f1(a[1] - ny * ra)} Z')
    def shape(c, extra):
        return (f'<circle cx="{f1(a[0])}" cy="{f1(a[1])}" r="{f1(ra)}" fill="{c}" {extra}/>'
                f'<circle cx="{f1(b[0])}" cy="{f1(b[1])}" r="{f1(rb)}" fill="{c}" {extra}/>'
                f'<path d="{quad}" fill="{c}" {extra}/>')
    return shape(OL, f'stroke="{OL}" stroke-width="{sw * 2:.1f}" stroke-linejoin="round"') + shape(fill, '')


def swirl(x, y, r, color, sw=2.0, op=1.0):
    return line(f'M{f1(x - r)} {f1(y + r * 0.3)} A{f1(r)} {f1(r)} 0 1 1 {f1(x + r * 0.2)} {f1(y + r)} '
                f'A{f1(r * 0.5)} {f1(r * 0.5)} 0 1 1 {f1(x + r * 0.1)} {f1(y)}', color, sw, op)


def cloud(cx, cy, k=1.0, op=1.0, p=None):
    lobes = [(-30, 4, 11), (-14, -4, 15), (6, -9, 17), (24, -2, 13), (38, 5, 9), (2, 6, 20)]
    shade = p['cloud_ln']
    o = line(f'M{f1(cx - 52 * k)} {f1(cy + 12 * k)} Q{f1(cx - 10 * k)} {f1(cy + 20 * k)} {f1(cx + 48 * k)} {f1(cy + 12 * k)}', OL, 5.4 * k)
    o += line(f'M{f1(cx - 52 * k)} {f1(cy + 12 * k)} Q{f1(cx - 10 * k)} {f1(cy + 20 * k)} {f1(cx + 48 * k)} {f1(cy + 12 * k)}', '#FFFFFF', 2.2 * k)
    for x, y, r in lobes:
        o += ell(cx + x * k, cy + y * k, r * k * 1.15, r * k * 0.9, '#FFFFFF', 3.2)
    for x, y, r in lobes:
        o += ell(cx + x * k, cy + y * k, r * k * 1.15 - 1.8, r * k * 0.9 - 1.8, '#FFFFFF', 0)
    for x, y, r in ((-14, -4, 15), (6, -9, 17), (24, -2, 13)):
        o += swirl(cx + x * k, cy + y * k, r * k * 0.45, shade, 2.2)
    o += line(f'M{f1(cx - 34 * k)} {f1(cy + 10 * k)} Q{f1(cx)} {f1(cy + 16 * k)} {f1(cx + 36 * k)} {f1(cy + 10 * k)}', shade, 2.0)
    return f'<g opacity="{op}">{o}</g>'


FLAME = ('#FFF6C8', '#F6D776', '#F59A3B', '#E8604C')   # from the mouth outward
SMOKE = '#DDD5CE'
MOUTH = (60.0, 15.0)                       # the mouth's tip, in the head's own drawing


def _tongue(x0, y0, length, ph, half, wob, ang=0.0):
    """A tongue of flame from (x0, y0) along ang degrees (the head's own x axis
    at 0): thin at its root, fullest a third of the way, to a flickering point.
    Its outline ripples with ph, so it changes shape every frame."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    up, dn = [], []
    for i in range(23):
        u = i / 22
        a = u * length
        c = wob * u * math.sin(2 * math.pi * (ph + 1.6 * u))
        w = half * 2.3 * math.sqrt(u) * (1 - u) ** 0.85 + 0.8
        w *= 1 + 0.16 * math.sin(2 * math.pi * (ph * 1.7 + 3 * u)) + 0.08 * math.sin(2 * math.pi * (ph * 2.9 - 5 * u))
        for lst, side in ((up, -1), (dn, 1)):
            q = c + side * w
            lst.append((x0 + a * ca - q * sa, y0 + a * sa + q * ca))
    pts = up + dn[::-1]
    return 'M' + ' L'.join(f'{f1(x)} {f1(y)}' for x, y in pts) + ' Z'


def smooth(v):
    v = min(1.0, max(0.0, v))
    return v * v * (3 - 2 * v)


FIRE_LAYERS = ((1.0, 1.0, 3), (0.9, 0.74, 2), (0.76, 0.5, 1), (0.55, 0.28, 0))   # length, width, FLAME colour: red outside, pale inside


def _flame(x0, y0, L, ph, half, wob, ang=0.0, outline=2.4):
    o = ''
    for j, (lk, wk, c) in enumerate(FIRE_LAYERS):
        d = _tongue(x0, y0, L * lk, ph + j * 0.13, half * wk, wob, ang)
        o += path(d, FLAME[c], outline if j == 0 else 0)
    return o


def breath(pose):
    """Fire and smoke from the mouth, in the head's own drawing (so they come
    from the mouth whichever way the head turns).

    pose['fire'] = (strength 0..1, phase[, front 0..1, gone 0..1]): tongues of
    flame as the campfire's and the kindle jet's are (pale yellow core, orange,
    red-tipped), their shapes changing every frame. front is how far the flame
    has come out of the mouth (it grows over a few frames); gone, after the
    breath stops, breaks what is left into puffs that rise and fade (the
    critique, 2026-12-22: it was a stack of discs that switched on and off).
    pose['smoke'] = (amount, phase) is grey puffs drifting up from the mouth."""
    o = ''
    mx, my = MOUTH
    fire = pose.get('fire')
    if fire and fire[0] > 0.02 and (len(fire) < 4 or fire[3] < 1.0):
        k, ph = fire[0], fire[1]
        front = fire[2] if len(fire) > 2 else 1.0
        gone = fire[3] if len(fire) > 3 else 0.0
        full = 190 * k                                              # its full reach (k: how strong it was)
        half = 30 * (0.55 + 0.45 * k)
        if gone <= 0.0:
            L = full * (0.15 + 0.85 * front)
            o += _flame(mx - 2, my, L, ph, half, 6)
            # three tongues that split off its far half and lick out, each on its own flicker
            for f_, a_, l_, h_ in ((0.5, -24, 0.42, 0.42), (0.62, 20, 0.38, 0.38), (0.78, -9, 0.34, 0.32)):
                if front > f_:
                    q = 0.5 + 0.5 * math.sin(2 * math.pi * (ph * 1.3 + f_ * 3))
                    ll = L * l_ * (0.65 + 0.35 * q) * min(1.0, (front - f_) / 0.25)
                    o += _flame(mx + L * f_, my + 4 * math.sin(ph * 5 + f_ * 7), ll, ph * 1.4 + f_, half * h_, 4,
                                a_ + 10 * (q - 0.5), 2.0)
            for e in range(4):                                      # embers off the front
                u = (ph * 1.2 + e / 4) % 1.0
                x = mx + L * (0.8 + 0.3 * u)
                y = my + 18 * math.sin(e * 2.4 + ph * 3) * u - 16 * u
                r = 3.2 * (1 - u) + 0.8
                o += ell(x, y, r, r, FLAME[1], 1.2, f'opacity="{(1 - u) * min(1.0, k * 2):.2f}"')
        else:
            # the breath has stopped: the flame lets go of the mouth and thins as it
            # flies on, then breaks into puffs that rise, darken to smoke and fade
            g = gone
            if g < 0.45:
                v = g / 0.45
                root = full * 0.55 * smooth(v)
                o += _flame(mx + root, my - 10 * v, full * (1 - 0.45 * v) - root * 0.4, ph, half * (1 - 0.6 * v), 6,
                            outline=2.4)
            if g > 0.2:
                v = (g - 0.2) / 0.8
                for i, (u, dy, r0) in enumerate(((0.45, -4, 15), (0.62, 6, 19), (0.8, -6, 17), (0.97, 4, 12))):
                    x = mx + full * u + 22 * v * (0.4 + u)
                    y = my + dy - 12 - (40 + 40 * u) * v ** 0.8
                    r = r0 * (0.75 + 0.5 * v) * (0.9 + 0.1 * math.sin(ph * 4 + i))
                    op = smooth(v / 0.15) * (1 - smooth((v - 0.3) / 0.7))
                    c = FLAME[3] if v < 0.15 else FLAME[2] if v < 0.35 else SMOKE
                    o += ell(x, y, r * 1.15, r, c, 2.2, f'opacity="{op:.2f}"')
                    if v < 0.45:                                    # a lick of flame still in it
                        o += ell(x - r * 0.2, y + r * 0.15, r * 0.55, r * 0.42, FLAME[1], 0, f'opacity="{op * (1 - v / 0.45):.2f}"')
    smoke = pose.get('smoke')
    if smoke and smoke[0] > 0.02:
        a, ph = smoke
        for i in range(5):
            u = (ph + i / 5) % 1.0
            x = mx - 4 + 22 * u + 4 * math.sin(i * 2.1 + ph * 6)
            y = my - 8 - 46 * u
            r = (3 + 9 * u) * a
            o += ell(x, y, r * 1.1, r, SMOKE, 2.0, f'opacity="{0.9 * (1 - u):.2f}"')
    return o


def wisp(x, y, k, p, op=0.9):
    """A small floating cloud swirl, the kind that comes and goes."""
    o = path(f'M{f1(x - 16 * k)} {f1(y + 4 * k)} Q{f1(x - 18 * k)} {f1(y - 8 * k)} {f1(x - 6 * k)} {f1(y - 6 * k)} '
             f'Q{f1(x)} {f1(y - 16 * k)} {f1(x + 10 * k)} {f1(y - 8 * k)} Q{f1(x + 20 * k)} {f1(y - 6 * k)} {f1(x + 18 * k)} {f1(y + 4 * k)} Z',
             '#FFFFFF', 2.6)
    o += swirl(x - 6 * k, y - 1 * k, 4 * k, p['cloud_ln'], 1.8) + swirl(x + 8 * k, y - 1 * k, 3.6 * k, p['cloud_ln'], 1.8)
    return f'<g opacity="{op}">{o}</g>'


def antler(x, y, fill, k=1.0):
    d = (f'M{f1(x)} {f1(y)} C{f1(x - 2 * k)} {f1(y - 16 * k)} {f1(x - 10 * k)} {f1(y - 30 * k)} {f1(x - 26 * k)} {f1(y - 40 * k)} '
         f'M{f1(x - 3 * k)} {f1(y - 13 * k)} Q{f1(x + 7 * k)} {f1(y - 19 * k)} {f1(x + 11 * k)} {f1(y - 30 * k)} '
         f'M{f1(x - 11 * k)} {f1(y - 29 * k)} Q{f1(x - 7 * k)} {f1(y - 40 * k)} {f1(x - 2 * k)} {f1(y - 47 * k)} '
         f'M{f1(x - 19 * k)} {f1(y - 36 * k)} Q{f1(x - 20 * k)} {f1(y - 46 * k)} {f1(x - 15 * k)} {f1(y - 54 * k)}')
    return tube(d, fill, 5.2 * k, 2.4)


# --- legs ----------------------------------------------------------------------
def unit(x, y):
    m = math.hypot(x, y) or 1
    return x / m, y / m


def lizard_foot(ank, r2, fwd, coat, p, k):
    """Four toes fanned along the shin's line, claws curling the way it is going."""
    d = (math.sin(r2), math.cos(r2))
    pp = (-d[1], d[0])
    cs = 1 if pp[0] * fwd >= 0 else -1
    o, toes = '', []
    for a in (-1.5, -0.5, 0.5, 1.5):
        tip = (ank[0] + (d[0] * (8 - abs(a) * 1.4) + pp[0] * a * 4) * k, ank[1] + (d[1] * (8 - abs(a) * 1.4) + pp[1] * a * 4) * k)
        toes.append(tip)
        def at_(f, g):
            return f'{f1(tip[0] + d[0] * f + pp[0] * g)} {f1(tip[1] + d[1] * f + pp[1] * g)}'
        o += path(f'M{at_(0, -3)} Q{at_(5, cs * 3)} {at_(8, cs * 2.5)} Q{at_(3, cs * 1)} {at_(0, 3)} Z', p['claw'], 2.0)
        o += capsule(ank, tip, 3.4 * k, 2.6 * k, coat, 2.2)
    o += f'<circle cx="{f1(ank[0])}" cy="{f1(ank[1])}" r="{f1(5 * k)}" fill="{coat}"/>'
    return o, toes


def leg(hip, a1, a2, p, far=False, k=1.0, fwd=None):
    """Upper leg, lower leg, knee tuft, and a foot of four clawed toes.
    a1, a2: angles from straight down, positive towards the head."""
    coat = p['coat_dk'] if far else p['coat']
    mane = p['mane_dk'] if far else p['mane']
    r1, r2 = math.radians(a1), math.radians(a2)
    G = LEGS
    knee = (hip[0] + math.sin(r1) * G['thigh'] * k, hip[1] + math.cos(r1) * G['thigh'] * k)
    ank = (knee[0] + math.sin(r2) * G['shin'] * k, knee[1] + math.cos(r2) * G['shin'] * k)
    if fwd is None:
        fwd = 1 if a2 >= -40 else -1
    o = ''
    if LIZARD:                                     # the tuft points out of the bend
        u1 = unit(knee[0] - hip[0], knee[1] - hip[1])
        u2 = unit(knee[0] - ank[0], knee[1] - ank[1])
        tx, ty = unit(u1[0] + u2[0], u1[1] + u2[1])
        o += lock(knee[0], knee[1], tx - u2[0] * 0.4, ty - u2[1] * 0.4, 15 * k, 9 * k, mane, 2.2, 0.35)
        o += lock(knee[0], knee[1], tx + u1[0] * 0.3, ty + u1[1] * 0.3, 12 * k, 8 * k, mane, 2.2, 0.35)
    else:
        for j, (dx, dy, h) in enumerate(((-1, 0.2, 15), (-1, 0.7, 13))):
            o += lock(knee[0] - 2 * fwd, knee[1], -fwd * abs(dx), dy, h * k, 9 * k, mane, 2.2, 0.35)
    o += capsule(ank, knee, G['ankle'] * k, G['knee2'] * k, coat, 2.8)
    o += capsule(knee, hip, G['knee'] * k, G['hip'] * k, coat, 3.0)
    o += line(f'M{f1(hip[0] - 3)} {f1(hip[1] + 4)} q3 3 6 0 M{f1(hip[0] - 1)} {f1(hip[1] + 10)} q3 3 6 0', p['coat_dk'] if not far else OL, 1.4, 0.6)
    if LIZARD:
        f, toes = lizard_foot(ank, r2, fwd, coat, p, k)
        return o + f, toes
    toes = []
    for a in (-55, -20, 15, 50):
        ta = math.radians(a * fwd + 90 * fwd)
        tip = (ank[0] + math.sin(ta) * 10 * k, ank[1] + math.cos(ta) * 4 * k + 7 * k)
        toes.append(tip)
    for tip in toes:
        claw = f'M{f1(tip[0] - 3)} {f1(tip[1])} Q{f1(tip[0] + fwd * 5)} {f1(tip[1] + 1)} {f1(tip[0] + fwd * 6)} {f1(tip[1] + 8)} Q{f1(tip[0] + fwd * 1)} {f1(tip[1] + 4)} {f1(tip[0] + 3)} {f1(tip[1])} Z'
        o += path(claw, p['claw'], 2.0)
        o += capsule(ank, tip, 3.4 * k, 2.6 * k, coat, 2.2)
    o += ell(ank[0], ank[1] + 1, 5.6 * k, 4.6 * k, coat, 0)
    return o, toes


# --- the head (local: +x forward, -y up, origin at the neck joint) -----------
FIRE = ('#E8503A', '#F7963A', '#FFE27A')


def fire(x, y, ang, L):
    """Fire breath from the mouth at (x, y), along ang degrees, L long: three
    layers that widen and break into licking tongues at the end."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    o = ''
    for c, kl, kw, sw in ((FIRE[0], 1.0, 1.0, 2.8), (FIRE[1], 0.8, 0.68, 0), (FIRE[2], 0.55, 0.4, 0)):
        top, bot = [], []
        n = 14
        for j in range(n + 1):
            s = j / n
            hw = (3 + 30 * s ** 0.75) * kw
            if s > 0.72:
                hw *= math.sqrt(max(0.0, 1 - ((s - 0.72) / 0.28) ** 2))
            a_, b_ = s * L * kl, 0
            for sign, lst, ph in ((-1, top, 0.0), (1, bot, 1.7)):
                w = hw + 4.5 * kw * s * math.sin(s * 17 + ph)
                lst.append((x + a_ * ca - sign * w * sa, y + a_ * sa + sign * w * ca))
        d = f'M{P(top[0])} ' + ' '.join(piece(top, i) for i in range(n)) + f' L{P(bot[-1])} '
        d += ' '.join(piece(bot, i, True) for i in range(n - 1, -1, -1)) + ' Z'
        o += path(d, c, sw) if sw else f'<path d="{d}" fill="{c}"/>'
    for f_, off_, r in ((1.08, -14, 9), (1.14, 10, 7), (0.98, 26, 6), (1.2, -2, 5)):    # licks breaking away
        cx, cy = x + L * f_ * ca - off_ * sa, y + L * f_ * sa + off_ * ca
        o += path(f'M{f1(cx - r * ca)} {f1(cy - r * sa)} Q{f1(cx + r * 0.8 * sa)} {f1(cy - r * 0.8 * ca)} {f1(cx + r * 1.6 * ca)} {f1(cy + r * 1.6 * sa)} '
                  f'Q{f1(cx - r * 0.8 * sa)} {f1(cy + r * 0.8 * ca)} {f1(cx - r * ca)} {f1(cy - r * sa)} Z', FIRE[1], 2.2)
    for f_, off_ in ((0.5, -40), (0.7, 44), (0.88, -46), (1.3, 18)):                     # embers
        o += f'<circle cx="{f1(x + L * f_ * ca - off_ * sa)}" cy="{f1(y + L * f_ * sa + off_ * ca)}" r="2.6" fill="{FIRE[2]}" stroke="{FIRE[0]}" stroke-width="1.4"/>'
    return o


def head(p, pearl=False, sleep=False, mouth=None):
    """mouth (round 7): None open and smiling, 'tongue' with the tongue
    poking out, 'roar' wide open breathing fire, 'puff' a small o for smoke
    rings with lazy eyes, 'bite' shut on its own tail."""
    o = antler(8, -26, p['horn_dk'], 1.0)                                       # far antler
    for x, y, dx, dy, h, w in ((-4, -26, -0.5, -1, 40, 17), (-10, -16, -1, -0.6, 46, 19),
                               (-12, -2, -1, -0.15, 48, 19), (-10, 12, -1, 0.35, 42, 17),
                               (-2, 22, -0.7, 0.8, 34, 15)):
        o += lock(x, y, dx, dy, h, w, p['mane_dk'], 2.6)                         # back of the mane
    o += line('M58 6 C46 26 28 30 14 36 C2 42 -2 56 10 62 C18 66 22 56 14 54', OL, 2.4)  # far whisker
    o += path('M-4 -10 L-26 -30 Q-22 -16 -18 -6 Z', p['fin'], 2.4)              # ear
    o += line('M-6 -10 L-20 -24', p['coat_dk'], 1.6, 0.8)
    for x, y, dx, dy, h in ((-6, -18, -1, -0.8, 30), (-8, -4, -1, -0.2, 32), (-6, 10, -1, 0.4, 28)):
        o += lock(x, y, dx, dy, h, 14, p['mane'], 2.4)                          # front of the mane
    for x, y, dx, h in ((26, 20, -0.25, 22), (34, 22, -0.05, 20), (42, 21, 0.15, 16), (18, 18, -0.6, 18)):
        o += lock(x, y, dx, 1, h, 10, p['mane'], 2.2, 0.3)                       # beard
    if sleep or mouth in ('puff', 'bite'):                                       # mouth shut
        o += path('M22 8 C40 10 56 10 68 9 C68 15 62 18 54 18 C42 18 30 17 20 13 Z', p['coat'], 3.2)
        o += ell(44, 15, 14, 2.8, p['belly'], 0)
    elif mouth == 'roar':                                                         # jaw dropped wide
        o += path('M20 9 L72 8 Q72 26 62 34 L24 20 Z', '#8E3B46', 2.4)
        o += path('M34 22 Q48 18 60 28 L56 32 L38 26 Z', '#E8828E', 0)
        o += ('<g transform="rotate(26 24 12)">'
              + path('M24 10 C40 13 56 14 66 14 C68 20 62 24 56 24 C42 24 30 22 22 17 Z', p['coat'], 3.2)
              + ell(44, 20, 15, 3.4, p['belly'], 0)
              + path('M60 14 l2.5 -5 l2.5 5 Z M50 14 l2 -4 l2 4 Z', '#FFFFFF', 1.4) + '</g>')
    else:
        o += path('M26 8 L70 9 L66 17 L30 16 Z', '#8E3B46', 2.4)                 # mouth
        o += path('M40 15 Q52 10 62 14 L58 17 L42 17 Z', '#E8828E', 0)           # tongue
        o += path('M24 10 C40 13 56 14 66 14 C68 20 62 24 56 24 C42 24 30 22 22 17 Z', p['coat'], 3.2)  # jaw
        o += ell(44, 20, 15, 3.4, p['belly'], 0)
        o += path('M60 14 l2.5 -5 l2.5 5 Z', '#FFFFFF', 1.4)                      # lower fang
    o += path('M-14 8 C-20 -10 -6 -30 12 -30 C26 -30 32 -22 36 -16 C46 -15 60 -16 68 -15 '
              'C78 -14 82 -6 80 1 C78 8 72 9 66 9 L28 10 C20 18 -4 22 -14 8 Z', p['coat'], 3.6)  # skull and snout
    o += path('M30 6 C44 5 58 5 68 5 C66 9 62 9.5 58 9.5 L32 10.5 Z', p['belly'], 0)  # upper lip
    if sleep:
        o += line('M46 10 Q56 14 66 9', OL, 2.2)                                 # a little smile
    elif mouth == 'puff':
        o += line('M44 11 Q54 14 62 11', OL, 2.0)
        o += ell(72, 12, 4.6, 4.2, '#8E3B46', 2.4)                                 # a little o
    elif mouth == 'bite':
        o += path('M50 9.5 l2.4 5 l2.4 -5 Z M64 9 l3 8 l3 -8 Z', '#FFFFFF', 1.4)
    else:
        o += path('M40 9.5 l2.4 4 l2.4 -4 Z M48 9.5 l2.4 4 l2.4 -4 Z M56 9.5 l2.4 4 l2.4 -4 Z', '#FFFFFF', 1.3)  # teeth
        o += path('M64 9 l3 7 l3 -7 Z', '#FFFFFF', 1.6)                           # fang
        if mouth == 'tongue':                                                     # forked tongue out
            o += path('M58 13 C68 13 78 15 86 19 L94 16 L90 22 L95 27 L86 24 C76 22 66 19 58 17 Z', '#E8828E', 2.2)
            o += line('M64 15 C72 16 80 18 87 21', '#C9606E', 1.4, 0.8)
    o += ell(72, -8, 10.5, 9, p['coat'], 3.4)                                     # nose
    o += swirl(69, -9, 3.4, OL, 2.0) + swirl(77, -6, 2.4, OL, 1.6, 0.7)
    o += swirl(6, 4, 6.5, p['belly'], 2.6)                                        # cheek scroll
    o += line('M38 -10 L42 -12 M48 -12 L52 -13 M56 -12 L60 -13', p['coat_dk'], 1.8, 0.7)
    if sleep:                                                                     # eyes closed
        o += line('M10 -12 Q20 -3 30 -12', OL, 3.2) + line('M12 -9 l-4 2 M16 -6 l-3 4', OL, 2.0)
        o += ell(34, 1, 9, 5.5, '#F27C8E', 0, 'opacity="0.9"')
        for x, y, z in ((50, -44, 7), (52, -66, 9.5), (58, -94, 12)):           # Z z z
            d = f'M{x} {y} h{z} l{-z} {z} h{z}'
            o += line(d, OL, 5.6) + line(d, '#B79CF0', 2.6)
    else:
        o += eye(20, -11, 9, 11) + ell(34, 0, 7.5, 4.5, '#F27C8E', 0, 'opacity="0.8"')
        o += line('M10 -22 Q16 -25 26 -23', OL, 2.2)                             # lid
        if mouth == 'puff':                                                       # lazy, half shut
            o += path('M9.5 -11 C10 -26 30 -26 30.5 -11 Z', p['coat'], 0)
            o += line('M9.5 -11 Q20 -7 30.5 -11', OL, 2.8)
    o += lock(14, -24, -1, -0.45, 22, 11, p['brow'], 2.2, 0.35)                  # eyebrow
    o += lock(24, -24, -1, -0.7, 16, 9, p['brow'], 2.0, 0.3)
    o += antler(4, -28, p['horn'], 1.08)                                          # near antler
    o += line('M70 6 C90 12 92 32 76 40 C62 48 64 64 80 68 C90 70 92 60 84 58', OL, 2.6)  # near whisker
    if pearl:
        for a in (-70, -35, 0, 35, 70):
            o += lock(90, -34, math.sin(math.radians(a)), -math.cos(math.radians(a)), 19 if a == 0 else 15, 9, p['mane'], 2.0, 0.25)
        o += ell(90, -34, 9, 9, '#FFF8E8', 3.0) + ell(87, -37, 3.4, 2.6, '#FFFFFF', 0) + swirl(91, -33, 3.6, p['belly'], 1.8)
    if mouth == 'roar':
        o += fire(72, 20, 14, 112)
    return o


def smoke(x, y, r, op):
    """A smoke ring, puffed lazily."""
    return (f'<g opacity="{op}"><ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(r)}" ry="{f1(r * 0.8)}" fill="none" stroke="{OL}" stroke-width="{f1(r * 0.55 + 3)}"/>'
            f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(r)}" ry="{f1(r * 0.8)}" fill="none" stroke="#ECE6F2" stroke-width="{f1(r * 0.55)}"/>'
            f'<path d="M{f1(x - r * 0.7)} {f1(y - r * 0.35)} A{f1(r)} {f1(r * 0.8)} 0 0 1 {f1(x + r * 0.2)} {f1(y - r * 0.78)}" '
            f'stroke="#FFFFFF" stroke-width="{f1(r * 0.2)}" fill="none" stroke-linecap="round"/></g>')


# --- rolling (motion): the body seen from another side -------------------------
# Round the body, a place is an angle a: 0 the top of the back, 180 the belly,
# +90 the flank seen at rest (roll 0, heading right). Rolled by r, it shows at
# cos(a + r) across the body (1 the back's edge, -1 the belly's) and is in view
# while sin(a + r) >= 0. Roll pi is the other flank, heading left, back still up.
def belly_band(r):
    """(lo, hi) across the body of the belly plates in view at roll r; at roll 0, (-0.9, -0.12)."""
    fs = [math.cos(math.radians(a) + r) for a in list(range(97, 263, 4)) + [263]
          if math.sin(math.radians(a) + r) >= 0]
    if not fs:                                     # out of sight: a hairline at the nearer edge
        a = max((97, 263), key=lambda a: math.sin(math.radians(a) + r))
        f = max(-0.9, min(0.9, math.cos(math.radians(a) + r)))
        return f, f
    return max(-0.9, min(fs)), min(0.9, max(fs))


def scale_rows(r):
    """(stagger, place across the body) for the rows of scales in view at roll r."""
    if r is None:
        return list(enumerate((0.12, 0.42, 0.72)))
    out = []
    for j, a in enumerate((83, 65, 44, 22, 0, -22, -44, -65, -83)):
        ar = math.radians(a) + r
        if math.sin(ar) >= 0.2 and abs(math.cos(ar)) <= 0.8:
            out.append((j, math.cos(ar)))
    return out


# --- the whole dragon ----------------------------------------------------------
def legs_for(B, pose):
    """(where, upper angle, lower angle, near 1 / far -1, toe way, hip offset).
    The pose's own legs; else, in LIZARD mode, each pair splays across the
    body (near leg out from the belly, far leg out from behind the back) in a
    lizard's diagonal step; else legs that hang from the belly."""
    if pose.get('legs'):
        return [(s, a1, a2, side, None, -0.15 if side < 0 else -0.4) for s, a1, a2, side in pose['legs']]
    shift, trim = pose.get('leg_shift', 0.0), pose.get('leg_trim', 0.0)
    out = []
    if LIZARD and not pose.get('tuck'):
        g = pose.get('gait', 1)
        for s0, front in ((pose.get('front_at', 0.19), True), (pose.get('hind_at', 0.57), False)):
            s = shift + (1 - shift) * max(0.0, s0 - trim)
            q, t, nb, w, z, i = B.at(s)
            fwd = 1 if -t[0] >= 0 else -1
            ah = math.degrees(math.atan2(-t[0], -t[1]))            # towards the head
            for side in (1, -1):
                n = (-nb[0], -nb[1]) if side > 0 else nb
                base = math.degrees(math.atan2(n[0], n[1]))
                sign = 1 if ((ah - base + 180) % 360 - 180) >= 0 else -1
                step = g * side * (1 if front else -1)              # diagonal pairs move together
                a1 = base + (38 if step > 0 else -28) * sign
                a2 = a1 + (50 if front else -50) * sign             # forearm forward, shin back
                out.append((s, a1, a2, side, fwd, -0.4 if side > 0 else 0.25))
        return out
    swing = pose.get('leg_swing', [(0, 0)] * 4)        # motion: added to each leg's angles
    for j, (s, sw1, sw2, side) in enumerate(((0.19, 25, -5, -1), (0.22, 40, 5, 1), (0.56, -20, 10, -1), (0.59, -38, 15, 1))):
        sw1, sw2 = sw1 + swing[j][0], sw2 + swing[j][1]
        s = shift + (1 - shift) * max(0.0, s - trim)
        q, t, nb, w, z, i = B.at(s)
        base = math.degrees(math.atan2(-nb[0], -nb[1]))
        ah = math.degrees(math.atan2(-t[0], -t[1]))
        sign = 1 if ((ah - base + 180) % 360 - 180) >= 0 else -1
        out.append((s, base + sw1 * sign, base + sw1 * sign + (sw2 - sw1) * sign * 0.6, side, 1 if -t[0] >= 0 else -1,
                    -0.15 if side < 0 else -0.4))
    return out


def dragon(p, pose, bones=False):
    global CHEST
    CHEST = pose.get('chest')
    if pose.get('pts'):                            # a 3D study: the points come projected, with their sizes
        B = Body(placed(pose['pts'], pose['pts_k']), pose.get('wk'))
    else:
        B = Body(spine(pose['keys']))
    fog = pose.get('fog')                          # 3D studies: how far back each point is, 0..1 (drawn darker)
    fs = pose.get('fs')                            # 3D studies: how much each bone is shortened by turning away
    up, dn = B.side(1.0), B.side(-1.0)
    roll = pose.get('roll')                        # motion: how far the body has rolled at each point (radians)
    if roll:
        band = [belly_band(r) for r in roll]
        bt, bb = B.side([b[1] for b in band]), B.side([b[0] for b in band])
        hl = B.side([0.5 * math.cos(r) for r in roll])
    else:
        bt, bb = B.side(-0.12), B.side(-0.9)
        hl = B.side(0.5)
    items = []                                     # (depth, order, svg)

    def add(z, order, s):
        items.append((z, order, s))

    for i in range(B.n):
        z = (B.z[i] + B.z[i + 1]) / 2
        o = ''
        q, t, nb, w = B.p[i], B.t[i], B.nb[i], B.w(i)
        rl = roll[i] if roll else 0.0
        cr = math.cos(rl)
        fin = ''
        if 1 <= i < B.n - 1 and i % 2:                # fin down the back
            b = off(q, nb, w * 0.6 * cr)
            fin = tuft(b[0], b[1], nb[0] * cr + t[0] * 0.9, nb[1] * cr + t[1] * 0.9, 10 + w * 0.8, 10 + w * 0.4,
                       p['mane'] if i % 4 == 1 else p['mane_dk'], 2.2)
        on_top = roll and math.sin(rl) > 0.35         # rolled to show its back: the fin lies along the top
        if not on_top:
            o += fin
        seg = f'M{P(up[i])} {piece(up, i)} L{P(dn[i + 1])} {piece(dn, i, True)} Z'
        o += f'<path d="{seg}" fill="{p["coat"]}" stroke="{p["coat"]}" stroke-width="1.4"/>'
        bel = f'M{P(bt[i])} {piece(bt, i)} L{P(bb[i + 1])} {piece(bb, i, True)} Z'
        o += f'<path d="{bel}" fill="{p["belly"]}" stroke="{p["belly"]}" stroke-width="1.0"/>'
        lo_, hi_ = band[i] if roll else (-0.9, -0.12)
        a, b = off(q, nb, w * (hi_ - 0.02)), off(q, nb, w * (lo_ + 0.02))
        fk = fs[i] if fs else 1.0                  # a plate or scale is shorter where the body turns away
        sk = B.wk[i] if B.wk else 1.0
        if i > 0 and hi_ - lo_ > 0.12:
            o += line(f'M{P(a)} Q{f1((a[0] + b[0]) / 2 + t[0] * 2.5 * fk)} {f1((a[1] + b[1]) / 2 + t[1] * 2.5 * fk)} {P(b)}', p['belly_ln'], 1.8, 0.9)
        for r, frac in scale_rows(rl if roll else None):          # scales, staggered
            if (i + r) % 2 and w > 7:
                c = off((q[0] + t[0] * 3 * fk, q[1] + t[1] * 3 * fk), nb, w * frac)
                e1, e2 = off(c, nb, 3.6 * sk), off(c, nb, -3.6 * sk)
                m = (c[0] + t[0] * 5.5 * fk, c[1] + t[1] * 5.5 * fk)
                o += f'<path d="M{P(e1)} Q{P(m)} {P(e2)}" fill="{p["scale"]}" stroke="{p["coat_dk"]}" stroke-width="1.5"/>'
        o += f'<path d="M{P(hl[i])} {piece(hl, i)}" stroke="#FFFFFF" stroke-width="2.6" fill="none" opacity="0.28" stroke-linecap="round"/>'
        for L, rv in ((up, False), (dn, False)):
            o += f'<path d="M{P(L[i])} {piece(L, i)}" stroke="{OL}" stroke-width="3.6" fill="none" stroke-linecap="round"/>'
        if on_top:
            o += fin
        if fog and fog[i] > 0.01:                  # the far side of a coil, in the shade of the near side
            o += (f'<path d="{seg}" fill="{OL}" stroke="{OL}" stroke-width="3.6" opacity="{fog[i]:.2f}"/>')
        add(z, -i, o)
    if pose.get('caps'):                           # round 7: where a coil turns away, the body seen end-on
        for i in range(1, B.n):
            (ax, ay), (bx, by), (cx_, cy_) = B.p[i - 1], B.p[i], B.p[i + 1]
            bend = abs((math.degrees(math.atan2(cy_ - by, cx_ - bx) - math.atan2(by - ay, bx - ax)) + 180) % 360 - 180)
            if bend > 50:
                w = B.w(i) * 1.02
                o = ell(bx, by, w, w, p['coat'], 3.6)
                o += f'<path d="M{f1(bx - w * 0.55)} {f1(by - w * 0.2)} A{f1(w * 0.6)} {f1(w * 0.6)} 0 0 1 {f1(bx + w * 0.1)} {f1(by - w * 0.6)}" stroke="#FFFFFF" stroke-width="2.4" fill="none" opacity="0.35" stroke-linecap="round"/>'
                o += swirl(bx, by + w * 0.1, w * 0.38, p['coat_dk'], 1.8, 0.7)
                add(B.z[i], 0.5, o)
    # tail flame
    q, t, nb, w, z, _ = B.at(1.0)
    o = ''
    for a, h, c in ((-50, 30, 'mane_dk'), (50, 28, 'mane_dk'), (-25, 38, 'mane'), (25, 36, 'mane'), (0, 44, 'mane')):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        o += lock(q[0] - t[0] * 3, q[1] - t[1] * 3, t[0] * ca - t[1] * sa, t[0] * sa + t[1] * ca, h, 16, p[c], 2.4, 0.3)
    if not pose.get('no_flame'):
        add(z - 0.01, -B.n - 1, o)
    # legs
    feet = []
    for L in legs_for(B, pose):
        s, a1, a2, side, fwd, hipf = L[:6]
        q, t, nb, w, z, i = B.at(s)
        far = side < 0
        hip = off(q, nb, w * hipf)
        o, toes = leg(hip, a1, a2, p, far, k=L[6] if len(L) > 6 else pose.get('leg_k', 1.0), fwd=fwd)
        feet += toes
        add(z + (0.5 if not far else -0.5), -i, o)
    # head
    t0 = B.t[0]
    flip = -t0[0] < 0                              # the head turns to face left
    dx_ = abs(t0[0])
    ha = max(-45, min(45, math.degrees(math.atan2(-t0[1], dx_)) * pose.get('tilt', 0.2))) + pose.get('nod', 6)
    hx, hy = B.p[0]
    hk = 1.15 * pose.get('head_k', 1.0)            # 3D studies: the head nearer or further
    hs = f'rotate({f1(-ha)}) scale({-hk:.3f} {hk:.3f})' if flip else f'rotate({f1(ha)}) scale({hk:.3f})'
    if 'head_sx' in pose:                          # 3D studies: narrower on the page as it turns from one side to the other
        hs = f'scale({pose["head_sx"]:.3f} 1) ' + hs
    dragon.head = (hx, hy, ha, flip, hk, pose.get('head_sx', 1.0))     # for head_point() (the game's head marks)
    add(B.z[0] + pose.get('head_z', 0.6), 1, f'<g transform="translate({f1(hx)} {f1(hy)}) {hs}">{head(p, p.get("pearl"), pose.get("sleep", False), pose.get("mouth"))}{breath(pose)}{pose.get("head_fx", "")}</g>')
    x0, y0, kk = spine.last
    for kind, x, y, ck, op, z in pose.get('items', []):
        x, y = (x - x0) * kk, (y - y0) * kk
        add(z, 0, cloud(x, y, ck, op, p) if kind == 'cloud' else wisp(x, y, ck, p, op))
    for fx, fy, fz, fsvg in pose.get('fx', []):    # motion: anything else (smoke rings, a pearl, a friend's prop),
        add(fz, 0.5, f'<g transform="translate({f1((fx - x0) * kk)} {f1((fy - y0) * kk)}) scale({kk:.4f})">{fsvg}</g>')   # drawn at (x, y) in the keys' space
    if pose.get('trail'):                          # a puff left where the tail has been
        q, t, nb, w, z, _ = B.at(1.0)
        add(-5, 0, wisp(q[0] + t[0] * 34, q[1] + t[1] * 34 + 6, 0.9, p, 0.55))

    if pose.get('layer'):                          # 3D studies: only the parts in front of (near) or behind (far) z = 0,
        keep = (lambda z: z >= 0) if pose['layer'] == 'near' else (lambda z: z < 0)   # for two dragons drawn interleaved
        items = [it for it in items if keep(it[0])]
    body = ''.join(s for _, _, s in sorted(items, key=lambda it: (it[0], it[1])))
    back = ''
    for which, ck, op, cdx in pose.get('clouds', []):
        ts = feet[:8] if which == 'front' else feet[8:]
        back += cloud(sum(t[0] for t in ts) / len(ts) + cdx, max(t[1] for t in ts) + 4 + 9 * ck, ck, op, p)
    for c in pose.get('wisps', []):
        back += wisp(c[0], c[1], c[2], p, c[3])
    if bones:
        body = f'<g opacity="0.35">{body}</g>'
        for k in range(B.n):
            body += line(f'M{P(B.p[k])} L{P(B.p[k + 1])}', '#7A4FC9', 2.6)
        for k in range(B.n + 1):
            body += f'<circle cx="{f1(B.p[k][0])}" cy="{f1(B.p[k][1])}" r="{3.4 if k % 6 == 0 else 2.2}" fill="#7A4FC9"/>'
        for s, *_ in legs_for(B, pose):
            q = B.at(s)[0]
            body += f'<circle cx="{f1(q[0])}" cy="{f1(q[1])}" r="5" fill="none" stroke="#E0457B" stroke-width="2.4"/>'
    # fit the frame: the spine, a box for the head, the feet
    tip = (B.p[-1][0] + B.t[-1][0] * 40, B.p[-1][1] + B.t[-1][1] * 40)
    xs = [x for x, _ in B.p] + [hx - 34, hx + 110, tip[0]] + [f[0] for f in feet]
    ys = [y for _, y in B.p] + [hy - 80, hy + 76, tip[1]] + [f[1] + 8 for f in feet]
    r = math.radians(-ha if flip else ha)
    sx = -1.15 if flip else 1.15

    def world(lx, ly):                             # a point in the head's own drawing, on the page
        lx, ly = lx * sx, ly * 1.15
        return hx + lx * math.cos(r) - ly * math.sin(r), hy + lx * math.sin(r) + ly * math.cos(r)
    front = ''
    if pose.get('flip_y'):                         # on its back: the whole dragon turned over
        body, back = f'<g transform="scale(1 -1)">{back}{body}</g>', ''
        ys = [-y for y in ys]
        mx, my = world(72, 12)
        my = -my
        for dx, dy, rr, op in pose.get('smoke', []):
            front += smoke(mx + dx, my + dy, rr, op)
            xs += [mx + dx - rr - 4, mx + dx + rr + 4]
            ys += [my + dy - rr - 4, my + dy + rr + 4]
    if HEAD_FIT:
        keep = slice(0, B.n + 1)
        xs, ys = xs[keep] + xs[B.n + 3:], ys[keep] + ys[B.n + 3:]
        hb = pose.get('head_box', ((-40, -92), (110, -92), (110, 84), (-40, 84)))
        for cx_, cy_ in hb:
            if pose.get('flip_y'):
                wx, wy = world(cx_, cy_)
                xs.append(wx)
                ys.append(-wy)
                continue
            cx_, cy_ = cx_ * 1.15 * (-1 if flip else 1), cy_ * 1.15
            xs.append(hx + cx_ * math.cos(r) - cy_ * math.sin(r))
            ys.append(hy + cx_ * math.sin(r) + cy_ * math.cos(r))
    k = min(1.0, (W - 16) / (max(xs) - min(xs)), (H - 20) / (max(ys) - min(ys)))
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    g = f'translate({f1(W / 2 + pose.get("dx", 0))} {f1(H / 2 - 4)}) scale({k:.3f}) translate({f1(-cx)} {f1(-cy)})'
    if pose.get('camera'):                         # motion: a fixed camera on the keys' own space
        cs, camx, camy = pose['camera']
        g = (f'translate({f1(W / 2)} {f1(H / 2)}) scale({cs:.3f}) '
             f'translate({x0 - camx:.2f} {y0 - camy:.2f}) scale({1 / kk:.5f})')
        dragon.view = (W, H, cs, camx, camy, x0, y0, kk)
    shadow = '' if pose.get('no_shadow') else ell(W / 2, H - 10, 80, 5, '#000000', 0, 'opacity="0.05"')
    return svg(f'{shadow}<g transform="{g}">{back}{body}{front}</g>', W, H)


BASE = dict(horn='#FFF1CC', horn_dk='#E6D3A6', claw='#FFF6E6')
OPTIONS = {
    'A': dict(BASE, name='Jade', coat='#4DB88A', coat_dk='#3A9A72', scale='#5CC798', belly='#F6D776', belly_ln='#D9B24E',
              mane='#E8604C', mane_dk='#C9483A', brow='#F6D776', fin='#F6D776', cloud_ln='#C9BCD8'),
    'B': dict(BASE, name='Imperial', pearl=True, coat='#D9473C', coat_dk='#B5372E', scale='#E5594C', belly='#F8CF5A', belly_ln='#D9A93A',
              mane='#F7A93B', mane_dk='#E08A22', brow='#F8CF5A', fin='#F8CF5A', cloud_ln='#E7C9B8'),
    'C': dict(BASE, name='Azure', coat='#4A8FD8', coat_dk='#3772B8', scale='#5B9FE4', belly='#FCEBD5', belly_ln='#E2C7A6',
              mane='#4FD1B8', mane_dk='#36AE97', brow='#FCEBD5', fin='#B8E8F5', cloud_ln='#BFD3EA'),
    'D': dict(BASE, name='Midnight', coat='#6C4FA8', coat_dk='#553C8A', scale='#7B5EB8', belly='#F3C6E0', belly_ln='#D9A1C3',
              mane='#FFC857', mane_dk='#E8A93A', brow='#FFC857', fin='#F3C6E0', cloud_ln='#C9BCD8'),
}

# Poses: key points from the neck to the tail tip (x, y, depth); legs as
# (where along the body, upper angle, lower angle, near 1 / far -1).
POSES = {
    'walk': dict(name='Walking on clouds',
                 keys=[(0, 0), (-30, 40), (-70, 54), (-110, -2), (-150, -30), (-192, 22), (-224, 48), (-258, 26), (-276, -16)],
                 legs=[(0.17, -20, 5, -1), (0.2, 25, -5, 1), (0.6, 10, -10, -1), (0.64, -30, 10, 1)],
                 clouds=[('front', 1.0, 1.0, 4), ('hind', 0.85, 0.55, -4)], wisps=[(-150, -40, 1.0, 0.8)]),
    'coil': dict(name='S-coil in the air', nod=4,
                 keys=[(0, 0, 0), (-25, 20, 0), (-35, 50, 0), (-15, 75, 0), (20, 85, 0), (45, 105, 0), (50, 135, 0), (30, 160, 0),
                       (0, 168, 0), (-30, 160, 0), (-45, 135, 0), (-30, 110, 1), (0, 100, 1), (25, 112, 1)],
                 legs=[(0.12, 30, -10, -1), (0.15, 50, 10, 1), (0.5, -40, -20, -1), (0.54, -20, 20, 1)],
                 wisps=[(-70, 40, 1.2, 0.9), (95, 60, 1.0, 0.6), (-80, 200, 1.0, 0.5)]),
    'leap': dict(name='Bounding to the next cloud', nod=-10,
                 keys=[(0, 0), (-40, 22), (-90, 40), (-140, 60), (-185, 92), (-220, 132), (-250, 150), (-275, 140)],
                 legs=[(0.15, 60, 40, -1), (0.18, 75, 55, 1), (0.6, -60, -40, -1), (0.63, -75, -55, 1)],
                 clouds=[('hind', 0.8, 0.4, -10)], wisps=[(60, 40, 1.0, 0.7)]),
}


def render(pairs, scale):
    with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as fh:
        for a, b in pairs:
            fh.write(f'{a}|{b}\n')
    log = os.path.join(tempfile.gettempdir(), 'dragon_r5_render.log')
    subprocess.run([GODOT, '--headless', '--log-file', log, '-s', HERE + '/render.gd', '--', fh.name, str(scale)],
                   check=True, capture_output=True)
    os.remove(fh.name)


def write(out_dir, name, s):
    sp = f'{out_dir}/{name}.svg'
    with open(sp, 'w') as fh:
        fh.write(s)
    return sp, sp[:-4] + '.png'


def build(out_dir):
    os.makedirs(out_dir + '/1x', exist_ok=True)
    big = [write(out_dir, f'dragon-r5-{k}', dragon(o, POSES['walk'])) for k, o in OPTIONS.items()]
    big += [write(out_dir, f'dragon-r5-pose-{k}', dragon(OPTIONS['A'], ps)) for k, ps in POSES.items() if k != 'walk']
    big += [write(out_dir, 'dragon-r5-coil-D', dragon(OPTIONS['D'], POSES['coil']))]
    big += [write(out_dir, 'dragon-r5-bones-coil', dragon(OPTIONS['A'], POSES['coil'], bones=True))]
    small = [write(out_dir + '/1x', f'dragon-r5-{k}-1x', dragon(OPTIONS[k], POSES['walk'])) for k in ('A', 'D')]
    render(big, 2.0)
    render(small, 1.0)
    Pn = [b for _, b in big]
    sheet([Pn[0:2], Pn[2:4]], out_dir + '/_sheet1.png')
    sheet([Pn[4:6], Pn[6:8]], out_dir + '/_sheet2.png')


if __name__ == '__main__':
    build(HERE + '/out/dragon-r5')


def head_point(lx, ly):
    """Where a point of the head's own drawing (lx, ly) landed on the page in the last
    dragon() drawn with a camera: (x, y) in its pixels."""
    hx, hy, ha, flip, hk, sx = dragon.head
    W_, H_, cs, camx, camy, x0, y0, kk = dragon.view
    x, y = lx * hk * (-1 if flip else 1), ly * hk
    r = math.radians(-ha if flip else ha)
    x, y = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
    x, y = (hx + x * sx), hy + y
    return W_ / 2 + cs * (x / kk + x0 - camx), H_ / 2 + cs * (y / kk + y0 - camy)
