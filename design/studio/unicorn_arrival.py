"""How a Legendary visitor could arrive: out of the sky, down a road of rainbow that comes up under its hooves and goes to stars behind it.

    python design/studio/unicorn_arrival.py OUT.mp4 [look] [today]       a film at twice real size; today: as it comes now, trotting in from the side
    python design/studio/unicorn_arrival.py OUT.png [look]               eight moments of it, side by side

A glint high up; it gallops out of it, small and far away, and grows as it comes; it lands, and the last of the road bursts into stars; up on its
hind legs with its horn alight; hello. Everything is in px of the desktop, y up from the floor, so that the game can use the same numbers.
"""
import math
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import kit as K
import kit_out as O

W, H, Z = 700, 380, 2                                                    # the piece of desktop filmed, and how big
GLINT, FLIGHT, LAND = 0.7, 3.2, 0.16                                      # s: the star before it; eight strides down to the floor; and its front hooves brace
ROAD = ['#FF9DB5', '#FFC59A', '#FFE9A0', '#A9EBC0', '#9FD0FF', '#C9A9FF']
LIFE, WIDE = 1.25, 30.0                                                  # s a piece of the road lasts; px across at full size
STARS = ['#FFF3C4', '#FFFFFF', '#FFC9DE', '#CBB5FF', '#BFE3FF']
# where its hooves are: s from the start of the flight, px from the left, px over the floor, how big (it comes from far away). The times are such
# that it goes as fast as its legs do (unicorn_gallop.py SPEED, times how big it is). The first and the last row are only for the curve.
WAY = [(-0.4, 65, 281, 0.11), (0.0, 80, 272, 0.2), (0.4, 100.8, 259.8, 0.306), (0.8, 129, 241, 0.416), (1.2, 165.1, 213.9, 0.542), (1.6, 209.3, 177.1, 0.679),
       (2.0, 262.3, 130.6, 0.814), (2.4, 325.6, 77.7, 0.927), (2.8, 401.5, 27.8, 0.992), (3.2, 491, 0, 1.0), (3.6, 585, 0, 1.0)]
HOME = 550                                                               # where it comes to a stand
TIP = 0.8                                                                # how much of the road's slope it tips with


def way(t):
    """Smoothly through WAY: (x, y, size)."""
    ts = [w[0] for w in WAY]
    t = min(max(t, 0.0), FLIGHT)
    i = min(max(k for k, q in enumerate(ts) if q <= t + 1e-9), len(WAY) - 3)
    u = (t - ts[i]) / (ts[i + 1] - ts[i])
    P = [np.array(WAY[j][1:], float) for j in (i - 1, i, i + 1, i + 2)]
    return 0.5 * (2 * P[1] + (P[2] - P[0]) * u + (2 * P[0] - 5 * P[1] + 4 * P[2] - P[3]) * u * u + (3 * P[1] - P[0] - 3 * P[2] + P[3]) * u ** 3)


def star(d, x, y, r, fill, thin=0.30, turn=0.0):
    d.polygon([(x + r * (1 if j % 2 == 0 else thin) * math.cos(turn + j * math.pi / 4), y + r * (1 if j % 2 == 0 else thin) * math.sin(turn + j * math.pi / 4)) for j in range(8)], fill=fill)


def blurred(im, r):
    """Soft, and as light at its edge as in its middle: a plain blur mixes in the black of what is not there."""
    a = np.asarray(im).astype(np.float32)
    a[..., :3] *= a[..., 3:] / 255
    b = np.asarray(Image.fromarray(a.round().astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
    b[..., :3] *= 255 / np.maximum(b[..., 3:], 1)
    return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))


def rgb(c, a=1.0):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (round(255 * max(0.0, min(1.0, a))),)


class Show:
    def __init__(self, look):
        import unicorn_clips as C, unicorn_gallop as A, unicorn_play as P, unicorn_scenes as S
        self.look, self.mods, self.ims = look, (A, P, C, S), {}
        rnd = random.Random(4)
        self.dust = []                                                   # [born, x, y, vx, vy, size, colour, life]
        for i in range(150):                                             # off the road behind it
            t = GLINT + FLIGHT * i / 150 + 0.1
            x, y, s = way(t - GLINT)
            self.dust.append((t + rnd.uniform(0.25, 1.0), x + rnd.uniform(-6, 6), y - rnd.uniform(-8, 26) * s, rnd.uniform(-16, 10), rnd.uniform(-34, -6), rnd.uniform(1.6, 4.2) * (0.5 + s / 2), rnd.choice(STARS), rnd.uniform(0.5, 1.1)))
        self.down = GLINT + FLIGHT + LAND                                # it lands
        x = HOME - 6
        for i in range(34):                                              # and as it lands
            a, v = math.pi * (i + rnd.random()) / 34, rnd.uniform(70, 175)
            self.dust.append((self.down, x + 26 * math.cos(a), 6, v * math.cos(a) * 1.15, v * math.sin(a) * 0.95, rnd.uniform(2.6, 6.5), rnd.choice(STARS), rnd.uniform(0.6, 1.15)))

    def clip(self, name):
        return next(m for m in self.mods if name in m.CLIPS)

    def pic(self, name, t):
        m = self.clip(name)
        c = m.CLIPS[name]
        t = t % c.T if c.loop else min(t, c.T)
        k = max(i for i, q in enumerate(c.at) if q <= round(t * O.TICK))
        return O.frame_png(m, name, k, self.look, 3), O.recs(m, name)[k]

    def doing(self, t):
        """(clip, s into it, hooves' x and y, size, lean)"""
        t -= GLINT
        if t < FLIGHT - 1e-6:                                            # it moves on with each picture, so a hoof that is down stays where it is
            x, y, s = way(math.floor(t * 30 + 0.01) / 30)
            (ax, ay, _), (bx, by, _) = way(t + 0.06), way(t)
            return 'gallop', t, x, max(0.0, y), s, -TIP * math.degrees(math.atan2(ay - by, max(1.0, ax - bx)))
        u, x = t - FLIGHT, way(FLIGHT)[0]
        for n, T in [('gallop-stop', 0.80), ('prance', 2.8), ('hello', 2.8), ('stand-rest', 9)]:
            if u < T - 1e-6:
                return n, max(0.0, u), x, 0.0, 1.0, 0.0
            u, x = u - T, HOME

    def frame(self, t, z=Z):
        im = Image.new('RGBA', (W * z, H * z), O.NIGHT + (255,))
        d = ImageDraw.Draw(im)
        floor = (H - 34) * z
        P = lambda x, y: (x * z, floor - y * z)
        d.line((0, floor, W * z, floor), fill=(96, 86, 112, 255))
        fx = Image.new('RGBA', im.size)
        g = ImageDraw.Draw(fx)
        # the road, from its oldest piece to a body's length ahead of its hooves
        u = t - GLINT
        n0, n1, step = u - LIFE, min(u + 0.12 + 0.42 * way(u)[2], FLIGHT) if u > 0 else 0, 1 / 60
        cells = []
        q = max(0.0, n0)
        while q < n1:
            cells.append(q)
            q += step
        rows = []
        for q in cells:
            x, y, s = way(q)
            ax, ay, _ = way(q + 0.02)
            nx, ny = -(ay - y), ax - x
            L = math.hypot(nx, ny) or 1.0
            old = max(0.0, min(1.0, (u - q) / LIFE))
            new = math.sqrt(1 - (1 - min(1.0, (n1 - q) / 0.24)) ** 2)           # its front is round
            k = WIDE * s * (1 - 0.55 * old ** 2) * new                     # it opens under the hooves and thins to a thread behind
            mid = WIDE * s * 0.5 - 1.0 * s                                 # it narrows about its middle
            top = max(0.0, y - ny / L * (mid - k / 2))
            k = min(k, max(0.0, top + 1) * L / max(1e-6, ny))              # it thins to nothing where it meets the floor
            rows.append((x - nx / L * (mid - (WIDE * s * (1 - 0.55 * old ** 2) * new) / 2), top, nx / L * k, ny / L * k, (1 - old) ** 0.7 * min(1.0, 0.25 + new)))
        for (a, b) in zip(rows, rows[1:]):
            for i, c in enumerate(ROAD):
                lo, hi = i / 6, (i + 1) / 6 + 0.02
                pts = [P(a[0] - a[2] * lo, a[1] - a[3] * lo), P(b[0] - b[2] * lo, b[1] - b[3] * lo), P(b[0] - b[2] * hi, b[1] - b[3] * hi), P(a[0] - a[2] * hi, a[1] - a[3] * hi)]
                g.polygon(pts, fill=rgb(c, 0.92 * min(a[4], b[4])))
        soft = blurred(fx, 5 * z)
        soft.putalpha(soft.getchannel('A').point(lambda v: v // 2))
        im.alpha_composite(soft)
        im.alpha_composite(fx)
        light = Image.new('RGBA', im.size)
        g = ImageDraw.Draw(light)
        # the glint it comes out of
        k = math.sin(math.pi * min(1.0, max(0.0, t / (GLINT + 0.45)))) ** 1.5
        x, y, _ = way(0)
        if k > 0.02:
            star(g, *P(x, y + 8), 30 * z * k, rgb('#FFF3C4', 1), 0.13, 0.5 * t)
            star(g, *P(x, y + 8), 17 * z * k, rgb('#FFFFFF', 1), 0.2, 0.5 * t + math.pi / 4)
        # the ring as it lands
        v = (t - self.down) / 0.55
        if 0 < v < 1:
            x, r = HOME - 4, (20 + 92 * (1 - (1 - v) ** 2)) * z
            for on, a in ((ImageDraw.Draw(im, 'RGBA'), 180), (g, 0)):             # the far half is behind it
                on.arc((x * z - r, floor - r * 0.24, x * z + r, floor + r * 0.24), a, a + 180, fill=rgb('#FFF3C4', 0.9 * (1 - v)), width=round(4 * z * (1 - v)) + 1)
        burst = Image.new('RGBA', im.size)                                # what flies up as it lands is behind it: in front, a star sat on its eye
        for born, x, y, vx, vy, r, c, life in self.dust:
            a = (t - born) / life
            if 0 < a < 1:
                s = a * life
                star(ImageDraw.Draw(burst) if born == self.down else g, *P(x + vx * s, max(3.0, y + vy * s - (95 * s * s if vy > 0 else 0))), r * z * math.sin(math.pi * min(1, a * 1.15 + 0.12)) * (0.8 + 0.2 * math.sin(20 * t + x)), rgb(c, 1 - a ** 3))
        if burst.getbbox():
            im.alpha_composite(blurred(burst, 4 * z))
            im.alpha_composite(burst)
        glow = blurred(light, 4 * z)
        got = self.doing(t) if t > GLINT * 0.8 else None
        if got:
            name, at, x, y, s, lean = got if t >= GLINT else ('gallop', 0.0, *way(0), 0.0)
            q, r = self.pic(name, at)
            e = r['px'] * z * s * min(1.0, (t - GLINT * 0.8) / 0.2 + 0.05)
            px, py = r['path'] if r.get('path') and name != 'gallop' else (0, 0)
            layer = Image.new('RGBA', im.size)
            w = q.resize((max(1, round(q.width / (r['px'] * 3) * e)), max(1, round(q.height / (r['px'] * 3) * e))), Image.LANCZOS)
            X, Y = P(x, y)
            a, b = round(X + (r['box'][0] + px) * e), round(Y - (r['box'][3] + py) * e)
            layer.alpha_composite(w, (max(0, a), max(0, b)), (max(0, -a), max(0, -b)))
            # its horn alight as it stands up, the light behind it
            if name == 'prance' and 'tip' in r.get('anchors', {}):
                k = math.sin(math.pi * min(1.0, max(0.0, (at - 0.45) / 1.15))) ** 1.5
                hx, hy = r['anchors']['tip'][:2]
                if k > 0.02:
                    c = (X + (hx + px) * e, Y - (hy + py) * e)
                    halo = Image.new('RGBA', im.size)
                    h = ImageDraw.Draw(halo)
                    h.ellipse([c[0] - 34 * z * k, c[1] - 34 * z * k, c[0] + 34 * z * k, c[1] + 34 * z * k], fill=rgb('#FFE9A0', 0.6))
                    im.alpha_composite(blurred(halo, 12 * z))
                    star(g, *c, 16 * z * k, rgb('#FFF3C4', 1), 0.12, 0.35 * at)
                    star(g, *c, 10 * z * k, rgb('#FFFFFF', 1), 0.2, 0.35 * at + math.pi / 4)
            im.alpha_composite(layer.rotate(-lean, Image.BICUBIC, center=(X, Y - 40 * e)) if abs(lean) > 0.2 else layer)
        im.alpha_composite(glow)
        im.alpha_composite(light)
        return im


def today(show, t, z=Z):
    """As every critter comes: trotting in from the side of the screen."""
    im = Image.new('RGBA', (W * z, H * z), O.NIGHT + (255,))
    floor = (H - 34) * z
    ImageDraw.Draw(im).line((0, floor, W * z, floor), fill=(96, 86, 112, 255))
    c = show.clip('trot').CLIPS['trot']
    q, r = show.pic('trot', t)
    e = r['px'] * z
    px = (r['path'] or (0, 0))[0] + int(t / c.T) * c.path(c.T)[0]
    q = q.resize((round(q.width / (r['px'] * 3) * e), round(q.height / (r['px'] * 3) * e)), Image.LANCZOS)
    a, b = round(-70 * z + (px + r['box'][0]) * e), round(floor - r['box'][3] * e)
    if a > -q.width:
        im.alpha_composite(q, (max(0, a), b), (max(0, -a), 0))
    return im


def main(out, look='common', *how):
    show = Show(look)
    if out.endswith('.png'):
        ts = [0.45, 1.3, 2.1, 2.9, 3.6, 4.15, 5.7, 7.7]
        ims = [show.frame(t) for t in ts]
        sh = Image.new('RGB', (W * 2 * 2, H * 2 * 4))
        for i, im in enumerate(ims):
            sh.paste(im.convert('RGB'), (W * 2 * (i % 2), H * 2 * (i // 2)))
        sh.resize((W * 3, H * 6), Image.LANCZOS).save(out)
        return
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * Z}x{H * Z}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                           '-threads', '2', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(300):
        pr.stdin.write((today(show, i / 30) if 'today' in how else show.frame(i / 30)).convert('RGB').tobytes())
    pr.stdin.close()
    pr.wait()


if __name__ == '__main__':
    main(*sys.argv[1:])
