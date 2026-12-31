"""Two ideas of the developer's for the otter, sketched as films before anything is built: a smooth dive, and sticks (a dam; or, what a river otter
does with them, a nest to sleep in). The otter is drawn by the kit; the water, the sticks laid down and the cuts are only a sketch's.

    python design/studio/otter_ideas.py dive|dam|nest OUT_DIR      -> OUT_DIR/000.png ... and a sheet
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import kit as K
import kit_out as KO
import otter_clips as C
from kit import v3
from kit_act import blink
from kit_out import keyed

W, H, FLOOR, FPS, Z = 760, 330, 262, 15, 2
U = K.PX * Z
BACK, GROUND = (226, 219, 238), (206, 197, 222)
WATER, DEEP, RIM, INK = (158, 212, 238), (118, 184, 220), (232, 247, 253), (92, 64, 51)
but, STAND, SIT = C.but, C.STAND, C.SIT
BARK, BARK2 = '#9A6B45', '#B98457'
LOOK = K.Look(C.LOOKS['common'].coat, {'water': '#9ED4EE', 'stick': BARK, 'straw': '#DDBF7C'}, C.LOOKS['common'].marks, nose='#4A3632')
END = {}


def stick(s, name, a, b, r=4.6, twig=0.45, part='stick'):
    a, b = v3(a), v3(b)
    s.group(name, k=3)
    s.limb(name, a, b, r, r * 0.8, part=part)
    m, d = a + (b - a) * twig, K.unit(b - a)
    s.limb(name, m, m + d * 13 + v3(0, 12, 3), r * 0.62, r * 0.45, part=part)


def model(p):
    s = C.model(p)
    if p.get('carry'):                                                  # across its mouth
        h, _, R = s.record['head']
        at = h + R @ v3(0, -31, 60)
        stick(s, 'carried', at - R @ v3(56, 3, 0), at + R @ v3(50, -3, 0))
    return s


def draw(p, cache={}):
    k = repr(sorted((n, np.round(np.asarray(v, float), 2).tolist()) for n, v in p.items()))
    if k not in cache:
        g = K.solve(model(p))
        im = K.colour(g, LOOK, zoom=Z)
        cache[k] = (im[0] if isinstance(im, tuple) else im, g.x0 * U, g.y1 * U)
    return cache[k]


def pile(sticks, cache={}):
    """The laid sticks by themselves: [(a, b)] in units from the pile's own middle, on the floor."""
    k = repr(sticks)
    if k not in cache:
        s = K.Scene()
        for i, (a, b, *what) in enumerate(sticks):
            stick(s, f's{i}', a, b, (3.4 if what == ['straw'] else 5.2) - 0.25 * (i % 3), 0.3 + 0.12 * (i % 4), *what)
        g = K.solve(s)
        im = K.colour(g, LOOK, zoom=Z)
        cache[k] = (im[0] if isinstance(im, tuple) else im, g.x0 * U, g.y1 * U)
    return cache[k]


def put(im, sprite, x, y=0.0):
    q, x0, y1 = sprite
    big = Image.new('RGBA', im.size)
    big.paste(q, (int(round(x + x0)), int(round(FLOOR - y - y1))))
    im.alpha_composite(big)


class Pool:
    def __init__(self, x, rx, ry=None):
        self.x, self.rx, self.ry = x, rx, ry or rx * 0.17

    def paint(self, im, rings=()):
        big = Image.new('RGBA', (W * 3, H * 3))
        d, x, y, rx, ry = ImageDraw.Draw(big), self.x * 3, (FLOOR + 2) * 3, self.rx * 3, self.ry * 3
        if rx < 6:
            return
        d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=WATER, outline=INK, width=9)
        d.ellipse((x - rx * 0.80, y - ry * 0.55, x + rx * 0.80, y + ry * 0.74), fill=DEEP)
        for cx, r, a in rings:
            r = min(r, self.rx - abs(cx - self.x) - 6)
            if r > 3 and a > 0.03:
                q = r * self.ry / self.rx
                d.ellipse(((cx - r) * 3, y - q * 3, (cx + r) * 3, y + q * 3), outline=(*RIM, int(255 * a)), width=6)
        im.alpha_composite(big.resize((W, H), Image.LANCZOS))

    def front(self, x):
        k = max(0.0, 1 - ((x - self.x) / self.rx) ** 2)
        return FLOOR + 2 + self.ry * 0.35 * math.sqrt(k)

    def sunk(self, layer):
        """Only what of a picture is above the water stays."""
        a = np.array(layer)
        for x in range(W):
            a[int(self.front(x)):, x, 3] = 0
        return Image.fromarray(a)


def drops(im, rows):
    big = Image.new('RGBA', (W * 3, H * 3))
    d = ImageDraw.Draw(big)
    for x, y, vx, vy, r in rows:
        n = max(1.0, math.hypot(vx, vy))
        bx, by = x - vx / n * r * 1.7, y + vy / n * r * 1.7
        px, py = -vy / n * r * 0.85, -vx / n * r * 0.85
        for g, col in ((2.4, INK), (0, WATER)):
            q = r + g
            d.polygon([((x + px * q / r) * 3, (y + py * q / r) * 3), ((x - px * q / r) * 3, (y - py * q / r) * 3), ((bx - vx / n * g) * 3, (by + vy / n * g) * 3)], fill=col)
            d.ellipse(((x - q) * 3, (y - q) * 3, (x + q) * 3, (y + q) * 3), fill=col)
    im.alpha_composite(big.resize((W, H), Image.LANCZOS))


def burst(x, t, seed, n=16, up=250, wide=120):
    """A splash t seconds after it began: drops thrown up and falling back."""
    r = np.random.default_rng(seed)
    out = []
    for i in range(n):
        vx, vy, s = r.uniform(-wide, wide), r.uniform(0.45, 1.0) * up, r.uniform(2.6, 5.4)
        y = vy * t - 420 * t * t
        if t > 0 and y > 0:
            out.append((x + r.uniform(-14, 14) + vx * t, FLOOR - y, vx, vy - 840 * t, s))
    return out


def page():
    im = Image.new('RGBA', (W, H), (*BACK, 255))
    ImageDraw.Draw(im).rectangle((0, FLOOR + 2, W, H), fill=(*GROUND, 255))
    return im


def clip_at(n, t):
    c = C.CLIPS[n]
    return c.pose(t % c.T if c.loop else min(max(t, 0), c.T))


def arrow(th, **k):
    """Off the ground, drawn out along one line: th degrees nose up, its legs trailing."""
    a = math.radians(th)
    u, n = v3(0, math.sin(a), math.cos(a)), v3(0, math.cos(a), -math.sin(a))
    at = lambda f, up, x=0.0: tuple(u * f + n * up + v3(x, 0, 0))
    return but(STAND, y=0.0, off=900.0, hip=at(-44, 0), hip_p=th, chest=at(38, 0), chest_p=th, belly=2.0, fat=0.97, head=at(78, 16), hyaw=40.0, hpitch=0.75 * th if th > -50 else 1.1 * th + 17, fl=at(26, -30, 15), fr=at(18, -32, -15),
               bl=at(-92, -14, 16), br=at(-98, -12, -14), fl_p=70.0 - th, fr_p=70.0 - th, bl_p=100.0 - th, br_p=100.0 - th, bl_w=0.0, br_w=0.0, tail=(-th, -th, -th + 4, -th + 10), tail_w=(0, 0, 0, 0), ear_l=-20.0, ear_r=-20.0, **k)


# --- the dive ----------------------------------------------------------------------------------------------------------------------
def dive():
    pool, T = Pool(470, 172), 8.9
    crouch = but(STAND, off=900.0, hip=(0, 41, -34), chest=(0, 32, 34), head=(0, 68, 66), hpitch=-6.0, hyaw=40.0, belly=4.0, tail=(-10, 14, 40, 74), look=(3.0, -1.5), wide=1.08)
    leap = keyed([(0.0, but(STAND, off=0.0)), (0.40, but(STAND, off=0.0, head=(0, 88, 66), hpitch=-4.0, look=(3.0, -2.0))), (0.72, but(crouch, off=0.0)), (0.84, but(crouch, off=0.0, hip=(5, 42, -34), tail_w=(8, 16, 24, 30))),
                  (0.96, but(crouch, off=0.0, hip=(-5, 42, -34), tail_w=(-8, -16, -24, -30))), (1.08, but(crouch, off=0.0, chest=(0, 38, 36), hip=(0, 38, -34))), (1.24, arrow(36)), (1.42, arrow(6)), (1.60, arrow(-38)), (1.76, arrow(-66)), (2.0, arrow(-78)), (2.2, arrow(-80))])
    go = lambda t: (np.interp(t, *zip((0, 168), (1.08, 168), (1.24, 226), (1.42, 292), (1.60, 366), (1.76, 414), (2.0, 448), (2.2, 460))), np.interp(t, *zip((0, 0), (1.08, 0), (1.24, 74), (1.42, 128), (1.60, 108), (1.76, 30), (2.0, -120), (2.2, -270))))
    smooth = lambda t: tuple(np.mean([go(t + e) for e in (-0.05, 0, 0.05)], 0)) if t > 1.14 else go(t)
    low = but(SIT, tail=(-60, -60, -50, -40), tail_w=(10, 10, 10, 10))
    up = keyed([(3.0, but(low, off=900.0, lid_l=1.0, lid_r=1.0)), (3.45, but(low, off=900.0, lid_l=1.0, lid_r=1.0, hpitch=14.0)), (3.7, but(low, off=900.0, hroll=-13.0, lid_l=1.0, lid_r=1.0, happy=0.0)), (3.86, but(low, off=900.0, hroll=13.0, lid_l=1.0, lid_r=1.0)),
                (4.02, but(low, off=900.0, hroll=-9.0, lid_l=0.6, lid_r=0.6)), (4.3, but(low, off=900.0, mouth=0.75, wide=1.08, hroll=0.0)), (4.8, but(low, off=900.0, mouth=0.6, hroll=5.0)), (5.2, but(low, off=900.0))], hard=('happy',))
    def reach(th):                                                      # paws first, head up: it lands on its feet, not on its nose
        a = math.radians(th)
        at = lambda f, up, x: tuple(v3(0, math.sin(a), math.cos(a)) * f + v3(0, math.cos(a), -math.sin(a)) * up + v3(x, 0, 0))
        return but(arrow(th), head=at(72, 34, 0), hpitch=6.0, fl=at(56, -40, 15), fr=at(46, -40, -15), fl_p=-10.0, fr_p=-10.0)
    out = keyed([(5.6, arrow(66)), (5.78, arrow(56)), (5.94, arrow(30)), (6.10, reach(2)), (6.28, reach(-14)), (6.44, but(STAND, chest=(0, 36, 34), hip=(0, 56, -40), head=(0, 80, 60), hpitch=8.0)), (6.62, but(STAND, hip=(0, 43, -42))), (6.8, STAND)])
    rise = lambda t: float(np.interp(t, [3.0, 3.22, 3.4, 3.6, 4.0, 4.4, 4.8, 5.2, 5.6], [-190, -58, -40, -58, -52, -58, -52, -56, -190]))
    for i in range(int(T * FPS)):
        t, im, layer = i / FPS, page(), Image.new('RGBA', (W, H))
        rings = [(462, 30 + 190 * (t - 1.78), 1.1 - 0.9 * (t - 1.78)), (462, 10 + 170 * (t - 2.0), 1.0 - 0.9 * (t - 2.0))] if 1.78 < t < 3.1 else []
        rings += [(400, 60 + 130 * (t - q), 0.95 - 1.0 * (t - q)) for q in (3.1, 3.7, 4.3) if t > q]
        rings += [(462 - 62 * (t - 2.2) / 0.9 + dx, 5 + 14 * ((t * 2.3 + dx * 0.07) % 1), 0.9) for dx in (-8, 7, 0) if 2.3 < t < 3.1]      # its breath, moving across
        size = 1.0 if t < 7.3 else max(0.0, 1 - (t - 7.3) / 0.5)
        grown = min(1.0, max(0.0, t / 0.35)) if t < 1 else size
        pool.rx, pool.ry = 172 * grown, 172 * 0.17 * grown
        pool.paint(im, rings if grown == 1 else ())
        if t < 2.2:
            x, y = smooth(t)
            put(layer, draw(leap(t)), x, y)
            if x > 330:
                layer = pool.sunk(layer)
        elif 3.0 <= t < 5.6:
            put(layer, draw(up(t)), 400, rise(t))
            layer = pool.sunk(layer)
        elif 5.6 <= t < 6.8:                                            # and out again in one leap, the other way
            x, y = (float(np.interp(t, (5.6, 5.78, 5.94, 6.12, 6.28, 6.44, 6.62, 6.8), q)) for q in ((420, 372, 322, 270, 232, 214, 206, 206), (-170, -20, 66, 88, 52 * U, 0, 0, 0)))
            put(layer, draw(mirrored(out(t))), x, y)
            if x > 290:
                layer = pool.sunk(layer)
        elif t >= 6.8:
            a = C.CLIPS['sit-down'].T
            put(layer, draw(mirrored(clip_at('sit-down', t - 6.8)) if t - 6.8 < a else mirrored(clip_at('shake_off', t - 6.8 - a))), 206)
        im.alpha_composite(layer)
        wet = burst(440, t - 1.70, 3, 15, 300, 150) + burst(456, t - 1.84, 4, 18, 380, 90) + burst(400, t - 3.1, 5, 9, 170, 110) + burst(400, t - 3.72, 6, 9, 210, 230) + burst(352, t - 5.62, 8, 12, 230, 130)
        drops(im, wet)
        yield im


# --- sticks -----------------------------------------------------------------------------------------------------------------------
DAM = [((-34, 5, 10), (30, 6, 14)), ((-26, 6, -12), (38, 5, -6)), ((-36, 8, 0), (10, 40, 2)), ((34, 7, 6), (-8, 42, -4)), ((-30, 17, 12), (32, 20, 8)), ((-16, 5, 16), (16, 50, 0)),
       ((-34, 30, 4), (30, 33, 6)), ((28, 10, 14), (-24, 46, 6)), ((-26, 44, 0), (26, 46, 2))]
DAM = [tuple((1.5 * x, 5 + 1.4 * (y - 5), 1.2 * z) for x, y, z in ab) for ab in DAM]


def bowl(front):
    """A shallow ring of sticks and straw, high at its ends and low in the middle. Its far half, or its near one."""
    r, rows, sd = np.random.default_rng(4), [], 1 if front else -1
    for lay in range(3):
        for k in range(6):
            a = math.pi * (k + 0.5 + 0.28 * (lay - 1)) / 6
            m = v3(-128 * math.cos(a), 5 + 7 * lay * ((0.12 if front else 0.35) + 0.65 * abs(math.cos(a))) + 13 * abs(math.cos(a)) ** 3, sd * 34 * math.sin(a))
            d = v3(math.sin(a) * 30, 7 * -math.cos(a) * (1 if lay else 0.4), sd * math.cos(a) * 9) * r.uniform(0.85, 1.2)
            rows.append((tuple(m - d), tuple(m + d + v3(0, r.uniform(-3, 4), 0)), 'straw' if (k + lay) % 3 == 1 else 'stick'))
    return rows


NEST_BACK, NEST_FRONT = bowl(False), bowl(True)


def carrying(t, far, stop):
    """In from the left with a stick, to `stop`, then down with its head and the stick is laid. Returns (pose, x, laid)."""
    v = C.SPEED
    arrive = (stop - far) / v
    if t < arrive:
        return dict(clip_at('walk', t), carry=1), far + v * t, False
    q = t - arrive
    down = but(STAND, chest=(0, 38, 38), head=(0, 54, 74), hpitch=-14.0, carry=1)
    f = keyed([(0, but(STAND, carry=1)), (0.34, down), (0.50, down), (0.9, but(STAND, carry=1))])
    p = f(min(q, 0.9))
    return dict(p, carry=0) if q > 0.44 else p, stop, q > 0.44


def fade(im, t, *cuts):
    k = max([1 - abs(t - c) / 0.22 for c in cuts] + [0])
    return Image.blend(im, page(), min(1.0, max(0.0, k)))


def dam():
    X, T = 578, 10.6
    for i in range(int(T * FPS)):
        t, im = i / FPS, page()
        if t < 2.7:
            p, x, laid = carrying(t, 190, 402)
            n = 3 if laid else 2
        elif t < 4.7:
            p, x, laid = carrying(t - 2.7, 286, 402)
            n = 7 if laid else 6
        elif t < 6.4:                                                   # the last one on, and two pats
            p, x, laid = dict(STAND, carry=0), 404, True
            q = t - 4.9
            pat = max(0.0, math.sin(min(max(q, 0), 1.0) * 2 * TAU_)) if 0 < q < 1.0 else 0.0
            hold = float(K.ease(min(1, max(0, (t - 4.75) / 0.3)))) * (1 - float(K.ease(min(1, max(0, (t - 6.0) / 0.3)))))
            f = keyed([(0, STAND), (1, but(STAND, chest=(0, 56, 30), chest_p=16.0, head=(0, 106, 54), fl=(14, 0, 30), fr=(-16, 62, 92), fr_p=20.0))])
            p = f(hold)
            p = dict(p, fr=tuple(v3(p['fr']) - v3(0, 15 * pat * hold, 0)))
            n = 9
        else:
            p, x, n = None, 404, 9
        wet = float(K.ease(min(1, max(0, (t - 5.2) / 2.4)))) if t > 5.2 else 0.0
        pool = Pool(556 - 206 * wet, 206 * wet)                         # it rises against the sticks, and spreads back from them
        pool.paint(im, [(350, 40 + 60 * ((t * 0.5 + j / 2) % 1), 0.8 - 0.8 * ((t * 0.5 + j / 2) % 1)) for j in (0, 1)] if wet == 1 else ())
        put(im, pile(DAM[:n]), X)
        layer = Image.new('RGBA', (W, H))
        if p is not None:
            put(layer, draw(p), x)
        else:                                                           # it turns over on its back as the water comes in, and floats in its own pool
            c = C.CLIPS['belly_roll-in'].T
            q = t - 6.4
            sit = C.CLIPS['turn'].T
            if q < sit:
                put(layer, draw(dict(clip_at('turn', q), off=900.0)), 404 - 60 * q / sit, -21 * wet)
                layer = pool.sunk(layer) if wet > 0.3 else layer      # the water comes up round its legs
            else:
                r = q - sit
                m = mirrored(clip_at('sit-down', r)) if r < 0.8 else mirrored(clip_at('belly_roll-in', r - 0.8)) if r < 0.8 + c else mirrored(clip_at('belly_roll', r - 0.8 - c))
                sink = -21 * wet + 4 * wet * float(K.ease(min(1, max(0, (r - 1.0) / 0.5))))
                put(layer, draw(dict(m, off=900.0) if sink else m), 344, sink + (2.4 * math.sin(r * 3) if sink else 0))
                if wet and sink:
                    layer = pool.sunk(layer)
        im.alpha_composite(layer)
        yield fade(im, t, 2.7, 4.7)


TAU_ = math.pi


def mirrored(p):
    return C.mirror(p)


def nest():
    X, T = 470, 11.0
    for i in range(int(T * FPS)):
        t, im, layer = i / FPS, page(), Image.new('RGBA', (W, H))
        nb, nf = (18, 18)
        if t < 3.0:
            p, x, laid = carrying(t, 60, 244)
            nb, nf = (8, 5 if laid else 4)
        elif t < 5.0:
            p, x, laid = carrying(t - 3.0, 130, 244)
            nb, nf = (18, 14 if laid else 12)
        else:                                                           # round once on the spot, down, and asleep
            q, x = t - 5.0, 470
            a, b, c = C.CLIPS['turn'].T, C.CLIPS['sit-down'].T, C.CLIPS['settle'].T
            p = clip_at('turn', q) if q < a else mirrored(clip_at('sit-down', q - a)) if q < a + b else mirrored(clip_at('settle', q - a - b)) if q < a + b + c else mirrored(clip_at('nap', q - a - b - c))
        put(im, pile(NEST_BACK[:nb]), X)
        put(layer, draw(p), x + (12 if t > 5 else 0), 9 + 14 * float(K.ease(min(1, max(0, (t - 7.0) / 0.8)))) if t > 5 else 0)
        im.alpha_composite(layer)
        if t < 5:                                                       # it stands before the front sticks until it is in
            base = page()
            put(im, pile(NEST_FRONT[:nf]), X)
        else:
            put(im, pile(NEST_FRONT[:nf]), X)
        yield fade(im, t, 3.0, 5.0)


if __name__ == '__main__':
    what, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    ims = []
    with KO.gate():
        for i, im in enumerate(dict(dive=dive, dam=dam, nest=nest)[what]()):
            im.convert('RGB').save(f'{out}/{i:03d}.png')
            ims.append(im.convert('RGB').resize((W // 2, H // 2), Image.LANCZOS))
    pick = ims[::4 if what == 'dive' else 6]
    s = Image.new('RGB', (W // 2 * 4, H // 2 * -(-len(pick) // 4)))
    for i, q in enumerate(pick):
        ImageDraw.Draw(q).text((4, 3), f'{i * (4 if what == "dive" else 6) / FPS:.2f}', fill=(60, 40, 80))
        s.paste(q, (i % 4 * (W // 2), i // 4 * (H // 2)))
    s.save(f'{what}.png')
    print(len(ims), s.size)
