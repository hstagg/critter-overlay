"""The dragon's head, standing in space (dragon3d.py draws the rest of it).

Side on, it is the approved drawing (dragon_motion.head, round 7's). Each part
of that drawing is given a place across the head as well: the skull, snout and
jaw a width, the eyes, cheeks, nostrils, brows, ears, antlers, whiskers and
front mane one on each side, the back of the mane a spray all round. Turned by
yaw (0 facing right, 90 facing us, 180 facing left, 270 facing away) and
pitch, each part goes where it would, what faces away is not drawn, and what
is nearer covers what is further. So it turns through its own face.

Faces: the studies' mouth dict (jaw, tongue, flick, blink, look, happy, smile,
whisk), and dizzy (0..1: swirls for eyes), wide (0..1: startled), bite (0..1:
the jaws shut on something), grit (0..1: eyes squeezed).
"""
import math
import re

import dragon_r5
from common import EYE, OL, ell, line, path
from dragon_r5 import f1

HK = 1.15
LOOKDOWN = 0.30                         # what is towards us sits a little lower: seen from a little above


def rot(x, y, a, cx, cy):
    r = math.radians(a)
    return cx + (x - cx) * math.cos(r) - (y - cy) * math.sin(r), cy + (x - cx) * math.sin(r) + (y - cy) * math.cos(r)


_TOK = re.compile(r'[MLCQZ]|-?\d+\.?\d*')


def move(d, fn):
    """A path (absolute M L C Q Z only) with every point put through fn(x, y)."""
    out, nums = [], []
    for t in _TOK.findall(d):
        if t.isalpha():
            out.append(t)
        else:
            nums.append(float(t))
            if len(nums) == 2:
                x, y = fn(*nums)
                out.append(f'{x:.2f} {y:.2f}')
                nums = []
    return ' '.join(out)


def flat(d, n=10):
    """A closed path as a polygon."""
    toks, pts, cur, i, cmd = _TOK.findall(d), [], None, 0, None
    def take(k):
        nonlocal i
        v = [float(q) for q in toks[i:i + 2 * k]]
        i += 2 * k
        return [(v[j], v[j + 1]) for j in range(0, 2 * k, 2)]
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
            if cmd == 'Z':
                continue
        if cmd in 'ML':
            cur = take(1)[0]
            pts.append(cur)
        else:
            q = [cur] + take(3 if cmd == 'C' else 2)
            for k in range(1, n + 1):
                t = k / n
                r = q
                while len(r) > 1:
                    r = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(r, r[1:])]
                pts.append(r[0])
            cur = q[-1]
    if math.dist(pts[0], pts[-1]) < 0.01:
        pts.pop()
    return pts


CRANIUM = flat('M-14 8 C-20 -10 -6 -30 12 -30 C26 -30 32 -22 36 -16 C41 -8 38 4 28 10 C20 18 -4 22 -14 8 Z')
SNOUT = flat('M36 -16 C46 -15 60 -16 68 -15 C78 -14 82 -6 80 1 C78 8 72 9 66 9 L28 10 C16 8 18 -12 36 -16 Z')
JAW = flat('M24 10 C40 13 56 14 66 14 C68 20 62 24 56 24 C42 24 30 22 22 17 Z')
NEAR_W = 'M70 6 C90 12 92 32 76 40 C62 48 64 64 80 68 C90 70 92 60 84 58'
FAR_W = 'M58 6 C46 26 28 30 14 36 C2 42 -2 56 10 62 C18 66 22 56 14 54'


def blend_hex(a, b, g):
    A, B = ([int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in (a, b))
    return '#%02X%02X%02X' % tuple(round(x + (y - x) * g) for x, y in zip(A, B))


class Head:
    def __init__(self, yaw, pitch, p):
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        self.pc, self.ps = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        self.p, self.parts = p, []

    def pt(self, x, y, z=0.0):
        xr, yr = x * self.pc - y * self.ps, x * self.ps + y * self.pc
        return xr * self.c - z * self.s, yr + LOOKDOWN * xr * self.s * (1 if self.s > 0 else 0.5)

    def add(self, key, svg):
        self.parts.append((key, len(self.parts), svg))

    def key(self, kx, near, far=None, side=1):
        """Its depth: kx forward along the head, near and far the depth with its side towards us or away."""
        far = near if far is None else far
        return kx * self.s + far + (near - far) * (1 + side * self.c) / 2

    def on(self, near, snout=False):
        """The depth of a mark on the skull (or the snout): just over it, wherever it is."""
        if snout:
            return self.key(25, 0.02) + near + (3 * self.s if self.s > 0 else 0)
        return near + (30 * self.s if self.s > 0 else 0)

    def solid(self, poly, W, fill, sw, key, jaw=0.0, about=(24, 12)):
        """A rounded lump: its side view a polygon, W its half width. Returns its outline's points."""
        pts = [rot(x, y, jaw, *about) for x, y in poly] if jaw else poly
        n, out, inn = len(pts), [], []
        for i in range(n):
            (ax, ay), (bx, by) = pts[i - 1], pts[(i + 1) % n]
            m = math.hypot(bx - ax, by - ay) or 1
            nx, ny = (by - ay) / m, -(bx - ax) / m                 # outward (the polygons run clockwise on the page)
            nx, ny = nx * self.pc - ny * self.ps, nx * self.ps + ny * self.pc
            x, y = self.pt(*pts[i])
            sgn = 1 if self.c >= 0 else -1
            X = x + sgn * nx * W * abs(self.s)
            out.append((X, y))
            inn.append((X - sgn * nx * sw / 2, y - ny * sw / 2))
        d = lambda q: 'M' + ' L'.join(f'{f1(x)} {f1(y)}' for x, y in q) + ' Z'
        self.add(key, (f'<path d="{d(out)}" fill="{OL}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round"/>',
                       f'<path d="{d(inn)}" fill="{fill}"/>'))

    def patch(self, side, beta, cx, cy, z, lift=0.0):
        """A flat bit on one side of the head, turned beta degrees towards the front: (how much it faces us,
        a function placing its points), or None if it faces away."""
        b = math.radians(beta)
        see = side * math.cos(b) * self.c + math.sin(b) * self.s   # its normal, towards us
        if see < 0.06:
            return None
        wide = max(-1.12, min(1.12, side * see / math.cos(b)))
        if side * self.c < 0:
            wide = side * abs(wide)
        X, Y = self.pt(cx, cy, z * side)
        def fn(x, y):
            dx, dy = x - cx, y - cy
            return X + (dx * self.pc - dy * self.ps) * wide, Y - lift + dx * self.ps + dy * self.pc
        return min(1.0, see / math.cos(b)), fn

    def lock(self, x, y, z, dx, dy, dz, h, w, fill, sw, key, curl=0.45, hs=1.0):
        X, Y = self.pt(x, y, z)
        X2, Y2 = self.pt(x + dx, y + dy, z + dz)
        X0, Y0 = self.pt(x, y, z)
        ddx, ddy = X2 - X0, Y2 - Y0
        full, seen = math.hypot(math.hypot(dx, dy), dz), math.hypot(ddx, ddy)
        side = math.hypot(dx, dy)
        k = 0.5 + 0.5 * min(1.15, seen / side) if full else 1.0
        if seen < 1e-3:
            ddy = -1.0
        self.add(key, dragon_r5.lock(X, Y, ddx, ddy, h * k * hs, w * (0.75 + 0.25 * hs), fill, sw, curl * self.c))


def eye_marks(h, side, m, p):
    """One eye: open, blinking, shut happy, squeezed, startled or dizzy."""
    r = h.patch(side, 34, 20, -11, 13.5, lift=5 * max(0.0, h.s))
    if r is None:
        return
    see, fn = r
    k = h.on(3)
    j = lambda d, c=OL, sw=3.0, op=1.0: line(move(d, fn), c, sw, op)
    def oval(cx, cy, rx, ry, fill, sw=0):
        q = [fn(cx + rx * math.cos(2 * math.pi * i / 24), cy + ry * math.sin(2 * math.pi * i / 24)) for i in range(24)]
        return path('M' + ' L'.join(f'{f1(x)} {f1(y)}' for x, y in q) + ' Z', fill, sw)
    dizzy, wide, grit, blink = (m.get(q, 0.0) for q in ('dizzy', 'wide', 'grit', 'blink'))
    if dizzy > 0.05:                                               # a swirl going round
        a0, o = m.get('spin', 0.0) * 2 * math.pi, oval(20, -12, 11.5, 12.5, '#FFFFFF', 2.8)
        q = []
        for i in range(34):
            u = i / 33
            a, rr = a0 + side * u * 2.3 * 2 * math.pi, 1.0 + 8.6 * u
            q.append(fn(20 + rr * math.cos(a), -12 + rr * 1.05 * math.sin(a)))
        o += line('M' + ' L'.join(f'{f1(x)} {f1(y)}' for x, y in q), EYE, 2.7)
        h.add(k, o)
        return
    if m.get('gold', 0.0) > 0.5:                                    # a gleam of gold
        import dragon_acts
        X, Y = fn(20, -12)
        h.add(k, oval(20, -12, 11, 12.5, '#FFF6D6', 2.8) + f'<g transform="translate({f1(X)} {f1(Y)})">{dragon_acts.star(11.5, 1.0, 0, "#FFC93D")}</g>')
        return
    if m.get('happy', 0.0) > 0.5:
        h.add(k, j('M10 -10 Q20 -21 30 -10', OL, 3.2) + j('M12 -4 Q14 -2 16 -3', OL, 1.6, 0.6))
        return
    if grit > 0.5:
        h.add(k, j('M11 -18 L28 -11 L11 -4', OL, 3.4))
        return
    if blink > 0.6:
        h.add(k, j('M10 -12 Q20 -4 30 -12', OL, 3.2) + (j('M12 -9 L8 -7 M16 -6 L13 -2', OL, 2.0) if m.get('sleep') else ''))
        return
    lk = m.get('look', 0.0)
    if wide > 0.05:
        o = oval(20, -12, 9 + 2.6 * wide, 11 + 2.8 * wide, '#FFFFFF', 3.0) + oval(22, -10.5, 6.2, 7.6, EYE)
        o += oval(20.2, -13.4, 2.3, 2.4, '#FFFFFF')
        h.add(k, o)
        return
    o = oval(20, -11, 9, 11, EYE)
    o += oval(20 - 9 * 0.38 + lk, -11 - 11 * 0.42, 9 * 0.42, 9 * 0.42, '#FFFFFF')
    o += oval(20 + 9 * 0.4 + lk, -11 + 11 * 0.38, 9 * 0.19, 9 * 0.19, '#FFFFFF')
    if blink > 0.2:
        o += path(move('M9.5 -11 C10 -26 30 -26 30.5 -11 Z', fn), p['coat'], 0) + j('M9.5 -11 Q20 -7 30.5 -11', OL, 2.8)
    o += j('M10 -22 Q16 -25 26 -23', OL, 2.2)
    h.add(k, o)


def antler(h, side, p):
    """The approved antler, leaning out to its own side."""
    g = (1 + side * h.c) / 2                                       # 1: the near one
    x0, y0, k = 8 + (4 - 8) * g, -26 + (-28 + 26) * g, 1.0 + 0.08 * g
    fill = blend_hex(p['horn_dk'], p['horn'], min(1.0, max(0.0, (g - 0.3) / 0.4)))
    base = ('M0 0 C-2 -16 -10 -30 -26 -40', 'M-3 -13 Q7 -19 11 -30', 'M-11 -29 Q-7 -40 -2 -47', 'M-19 -36 Q-20 -46 -15 -54')
    def fn(x, y):
        z = side * (9 + 0.22 * -y - 0.75 * x)
        return h.pt(x0 + x * k, y0 + y * k, z * k)
    d = ' '.join(move(b, fn) for b in base)
    h.add(h.key(-3, 8, -8, side), dragon_r5.tube(d, fill, 5.2 * k, 2.4))


def whisker(h, side, m):
    """Mixed from the near one's shape and the far one's, by which side is towards us; both swing out."""
    g = (1 + side * h.c) / 2
    sway = m.get('sway', 0.0)
    wa = m.get('whisk', 0.0)
    a, b = (re.findall(r'-?\d+\.?\d*', w) for w in (NEAR_W, FAR_W))
    pts = []
    for i in range(0, len(a), 2):
        nx, ny = rot(float(a[i]), float(a[i + 1]), wa, 70, 6)
        fx, fy = rot(float(b[i]), float(b[i + 1]), wa, 58, 6)
        x, y = fx + (nx - fx) * g, fy + (ny - fy) * g
        u = i / (len(a) - 2)
        x += sway * u * u * 12
        x0, y0 = 58 + 12 * g, 6
        out = side * (8 + 26 * math.sin(math.pi * min(1.0, u * 0.75)))
        pts.append(h.pt(x, y, out))
    s = [f'{f1(x)} {f1(y)}' for x, y in pts]
    d = f'M{s[0]} C{s[1]} {s[2]} {s[3]} C{s[4]} {s[5]} {s[6]} C{s[7]} {s[8]} {s[9]}'
    h.add(h.key(34, 9, -3, side), line(d, OL, 2.6))


def draw(p, yaw, pitch, m, sleep=False, pearl=False):
    """The head's SVG, its neck joint at (0, 0), in its own units (HK times these on the page)."""
    m = dict(m or {})
    if sleep:
        m.update(blink=1.0, sleep=True, jaw=0.0, shut=1.0)
    h = Head(yaw, pitch, p)
    j = m.get('jaw', 0.0)
    shut = max(m.get('shut', 0.0), m.get('bite', 0.0))
    j = j * (1 - shut) - 5.5 * shut
    # the mane: a spray behind, one more ring of it that opens as the face or the back of the head comes round
    for x, y, dx, dy, hh, w in ((-4, -26, -0.5, -1, 40, 17), (-10, -16, -1, -0.6, 46, 19), (-12, -2, -1, -0.15, 48, 19),
                                (-10, 12, -1, 0.35, 42, 17), (-2, 22, -0.7, 0.8, 34, 15)):
        h.lock(x, y, 0, dx, dy, 0, hh, w, p['mane_dk'], 2.6, h.key(-14, -4))
        side_on = abs(h.s)
        if side_on > 0.12:
            for sd in (1, -1):
                h.lock(x * 0.6, y, sd * 15, dx * 0.4, dy * 0.8, sd * 1.15, hh * 0.95, w, p['mane_dk'], 2.6,
                       h.key(-10, -4.5), hs=min(1.0, side_on * 1.2))
    if h.s < -0.1:                                                 # facing away: the mane down the back of its neck
        for y, z in ((-12, 8), (-14, -8), (2, 0), (10, 9), (11, -9)):
            h.lock(-14, y, z, -0.5, 0.75, z * 0.03, 34, 17, p['mane'] if z else p['mane_dk'], 2.4, 13 + y * 0.05,
                   hs=min(1.0, -h.s * 1.3))
    for sd in (-1, 1):
        ear = lambda x, y: h.pt(x, y, sd * (13 + max(0.0, -x - 4) * 0.75))
        k = h.key(-8, -2, -7, sd)
        h.add(k, path(move('M-4 -10 L-26 -30 Q-22 -16 -18 -6 Z', ear), p['fin'], 2.4)
              + line(move('M-6 -10 L-20 -24', ear), p['coat_dk'], 1.6, 0.8))
        for x, y, dx, dy, hh in ((-6, -18, -1, -0.8, 30), (-8, -4, -1, -0.2, 32), (-6, 10, -1, 0.4, 28)):
            h.lock(x, y, sd * 13, dx, dy, sd * 0.75, hh, 14, p['mane'], 2.4, h.key(-8, -1, -6, sd))
        antler(h, sd, p)
        whisker(h, sd, m)
    for x, y, dx, hh in ((26, 20, -0.25, 22), (34, 22, -0.05, 20), (42, 21, 0.15, 16), (18, 18, -0.6, 18)):
        bx, by = rot(x, y, j * 0.8, 24, 12)
        h.lock(bx, by, 0, dx, 1, 0, hh, 10, p['mane'], 2.2, h.key(10, -0.6), 0.3)
        if abs(h.s) > 0.2:
            for sd in (1, -1):
                h.lock(bx, by - 2, sd * 9, dx, 1, sd * 0.3, hh * 0.8, 10, p['mane'], 2.2, h.key(9, -0.7), 0.3, hs=abs(h.s))
    # the mouth: its inside, the tongue, the jaw
    if shut < 0.7:
        l1, l2 = rot(66, 17, j, 24, 12), rot(30, 16, j, 24, 12)
        h.solid([(24, 8), (47, 8.5), (70, 9), l1, ((l1[0] + l2[0]) / 2, (l1[1] + l2[1]) / 2 + 0.5), l2], 9, '#8E3B46', 2.4, h.key(19 if h.s > 0 else 27, -0.45))
        t1, t2, t3 = rot(40, 15, j * 0.7, 24, 12), rot(52, 10, j * 0.7, 24, 12), rot(62, 14, j * 0.7, 24, 12)
        h.solid([t1, t2, t3, (t3[0] - 4, t3[1] + 3), (t1[0] + 2, t1[1] + 2)], 5, '#E8828E', 0.01, h.key(19.5 if h.s > 0 else 26.5, -0.4))
    h.solid(JAW, 11, p['coat'], 3.2, h.key(20, -0.3), jaw=j)
    for sd in (1, -1):
        r = h.patch(sd, 6, 44, 20, 9)
        if r and shut < 0.7:
            jw = lambda x, y, fn=r[1]: fn(*rot(x, y, j, 24, 12))
            q = [jw(44 + 15 * math.cos(2 * math.pi * i / 20), 20 + 3.4 * math.sin(2 * math.pi * i / 20)) for i in range(20)]
            h.add(h.key(20.5, -0.2), path('M' + ' L'.join(f'{f1(x)} {f1(y)}' for x, y in q) + ' Z', p['belly'], 0)
                  + path(move('M60 14 L62.5 9 L65 14 Z', jw), '#FFFFFF', 1.4))
    if h.s > 0.5 and shut < 0.7:                                    # from the front: the lip under its chin
        x, y = h.pt(*rot(60, 20, j, 24, 12))
        h.add(h.key(20.5, -0.2), ell(x, y, 7 * h.s, 2.6, p['belly'], 0))
    h.solid(CRANIUM, 24, p['coat'], 3.6, 0.0)
    h.solid(SNOUT, 15, p['coat'], 3.6, h.key(25, 0.02))
    for sd in (1, -1):
        r = h.patch(sd, 6, 50, 7, 13)                               # the upper lip and teeth
        if r:
            fn = r[1]
            o = path(move('M30 6 C44 5 58 5 68 5 C66 9 62 9.5 58 9.5 L32 10.5 Z', fn), p['belly'], 0)
            if not sleep:
                if shut < 0.7:
                    o += path(move('M40 9.5 L42.4 13.5 L44.8 9.5 Z M48 9.5 L50.4 13.5 L52.8 9.5 Z M56 9.5 L58.4 13.5 L60.8 9.5 Z', fn), '#FFFFFF', 1.3)
                o += path(move('M64 9 L67 16 L70 9 Z', fn), '#FFFFFF', 1.6)
            else:
                o += line(move('M46 10 Q56 14 66 9', fn), OL, 2.2)
            h.add(h.on(0.3, True), o)
        r = h.patch(sd, 60, 68, 11, 7)                              # the front two fangs, seen facing us
        if r and h.s > 0.55 and not sleep and shut < 0.7:
            h.add(h.key(27, 0.3), path(move('M65 10 L68 17 L71 10 Z', r[1]), '#FFFFFF', 1.6))
        r = h.patch(sd, 40, 34, 0, 17)
        if r:
            s_ = 1.0 + 0.2 * m.get('smile', 0.0)
            q = [r[1](34 + 7.5 * s_ * math.cos(2 * math.pi * i / 20), 4.5 * s_ * math.sin(2 * math.pi * i / 20)) for i in range(20)]
            h.add(h.on(1.0), path('M' + ' L'.join(f'{f1(x)} {f1(y)}' for x, y in q) + ' Z', '#F27C8E', 0, 'opacity="0.8"')
                  + (line(move('M15 6 Q19 12 25 10', r[1]), OL, 2.2, round(min(1.0, m['smile']), 2)) if m.get('smile', 0.0) > 0.02 else ''))
        r = h.patch(sd, -12, 6, 4, 21)
        if r and r[0] > 0.25:
            x, y = r[1](6, 4)
            sw = dragon_r5.swirl(0, 0, 6.5, p['belly'], 2.6)
            wide = min(1.0, r[0]) * (1 if sd * h.c >= 0 else -1) * sd
            h.add(h.on(0.5) if h.s < 0 else h.key(0, 0.5), f'<g transform="translate({f1(x)} {f1(y)}) scale({max(0.25, abs(wide)) * (1 if h.c >= 0 else -1):.2f} 1)">{sw}</g>')
        r = h.patch(sd, 8, 50, -12, 9)
        if r:
            h.add(h.on(0.4, True), line(move('M38 -10 L42 -12 M48 -12 L52 -13 M56 -12 L60 -13', r[1]), p['coat_dk'], 1.8, 0.7))
        eye_marks(h, sd, m, p)
    ext = m.get('tongue', 0.0)
    if ext > 0.12 and shut < 0.7:
        a = j * 0.55 + m.get('flick', 0.0)
        def tg(x, y):
            x, y = (x - 58) * 1.35 * ext, (y - 15) * 1.15
            r = math.radians(a)
            return h.pt(60 + x * math.cos(r) - y * math.sin(r), 14 + x * math.sin(r) + y * math.cos(r), 0)
        h.add(h.key(29, 0.6), path(move('M58 13 C68 13 78 15 86 19 L94 16 L90 22 L95 27 L86 24 C76 22 66 19 58 17 Z', tg), '#E8828E', 2.2)
              + line(move('M64 15 C72 16 80 18 87 21', tg), '#C9606E', 1.4, 0.8))
    # the nose
    q = [(72 + 10.5 * math.cos(2 * math.pi * i / 28), -8 + 9 * math.sin(2 * math.pi * i / 28)) for i in range(28)]
    h.solid(q, 11.5, p['coat'], 3.4, h.on(0.7, True))
    x1, y1 = h.pt(69, -9, 2.5)
    x2, y2 = h.pt(77, -6, 4.0)
    if h.s > -0.35:
        if abs(h.c) > 0.55:
            f = 1 if h.c >= 0 else -1
            x1, y1 = h.pt(69, -9, 0)
            x2, y2 = h.pt(77, -6, 0)
            h.add(h.on(0.8, True), f'<g transform="translate({f1(x1)} {f1(y1)}) scale({f} 1)">' + dragon_r5.swirl(0, 0, 3.4, OL, 2.0) + '</g>'
                  + f'<g transform="translate({f1(x2)} {f1(y2)}) scale({f} 1)">' + dragon_r5.swirl(0, 0, 2.4, OL, 1.6, 0.7) + '</g>')
        else:
            for sd in (1, -1):
                x, y = h.pt(76, -8, sd * 5.5)
                h.add(h.on(0.8, True), f'<g transform="translate({f1(x)} {f1(y)}) scale({sd} 1)">' + dragon_r5.swirl(0, 0, 2.9, OL, 1.9) + '</g>')
    lift = 3 * (-m.get('look', 0.0) / 2.5) + 3 * m.get('wide', 0.0)
    for sd in (1, -1):
        if sd * h.c > -0.6 and h.s > -0.5:
            h.lock(14, -24 - lift, sd * 10, -1, -0.45, sd * 0.5, 22, 11, p['brow'], 2.2, h.key(28, 4, -5, sd), 0.35)
            h.lock(24, -24 - lift, sd * 9, -1, -0.7, sd * 0.5, 16, 9, p['brow'], 2.0, h.key(29, 4.1, -5, sd), 0.3)
    if pearl:                                                       # imperial wears its pearl on its brow
        X, Y = h.pt(34, -30, 0)
        k = h.key(26, 5)
        for a in (-60, -20, 20, 60):
            h.add(k, dragon_r5.lock(X, Y, math.sin(math.radians(a)), -math.cos(math.radians(a)), 15, 8, p['mane'], 2.0, 0.2))
        h.add(k + 0.1, ell(X, Y, 7.5, 7.5, '#FFF8E8', 2.8) + ell(X - 2.4, Y - 2.6, 2.6, 2.0, '#FFFFFF', 0))
    o, parts = '', sorted(h.parts, key=lambda q: (round(q[0], 2), q[1]))
    i = 0
    while i < len(parts):                                           # lumps next to each other join into one shape
        if isinstance(parts[i][2], tuple):
            run = [parts[i]]
            while i + 1 < len(parts) and isinstance(parts[i + 1][2], tuple) and len(run) < 2 and abs(parts[i + 1][0]) < 26 \
                    and {round(run[0][2][1].count('L'))} != {0} and _joins(run[0], parts[i + 1], p):
                i += 1
                run.append(parts[i])
            o += ''.join(r[2][0] for r in run) + ''.join(r[2][1] for r in run)
        else:
            o += parts[i][2]
        i += 1
    return o, h


def _joins(a, b, p):
    """The skull and snout are one shape, with no line between them."""
    return p['coat'] in a[2][1] and p['coat'] in b[2][1]


def matrix(h):
    """The page transform for things drawn in the head's own side view (fire, smoke): turned with it."""
    c = h.c if abs(h.c) > 0.05 else 0.05
    return f'matrix({h.pc * c:.4f} {h.ps:.4f} {-h.ps * c:.4f} {h.pc:.4f} 0 0)'


def head_sprite(pose, p):
    import dragon3d
    hd = pose['head']
    old = hd.get('pose', {}) or {}
    svg, h = draw(p, hd['yaw'], hd['pitch'], hd.get('mouth'), hd.get('sleep', False), p.get('pearl', False))
    fx = dragon_r5.breath(old) + old.get('head_fx', '').replace('__none__', '')
    if fx and not hd.get('no_fx'):
        svg += f'<g transform="{matrix(h)}">{fx}</g>'
    if hd.get('sleep'):
        z = ''
        ph = hd.get('zzz', 0.0)
        for i in range(3):
            u = (ph + i / 3) % 1.0
            x, y, s = 50 + 10 * u + 3 * math.sin(2 * math.pi * u), -44 - 54 * u, 6 + 7 * u
            d = f'M{f1(x)} {f1(y)} h{f1(s)} l{f1(-s)} {f1(s)} h{f1(s)}'
            op = min(1.0, 4 * u, 4 * (1 - u))
            z += line(d, OL, 5.6, round(op, 2)) + line(d, '#B79CF0', 2.6, round(op, 2))
        svg += z
    k = HK * hd.get('k', 1.0)
    r = hd.get('roll', 0.0)
    body = f'<g transform="rotate({r:.2f}) scale({k:.4f})">{svg}</g>'
    big = 300 if fx else 135
    x, y, _ = hd['at']
    return dragon3d.Sprite(hd['z'], x, y, body, big * k, big * k, order=1, cast=True)
