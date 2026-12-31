"""The otter and squirrel chat's share of the clothes that must be seen from the side: six hats, the toy sword and the star cape.
Built like ottsq_wardrobe.py, whose tools and FIT tables it uses; `python ottsq_wardrobe.py turn otter viking_helmet ...` draws them.
"""
import math

import numpy as np

import kit as K
from kit import rot, unit, v3
from ottsq_wardrobe import DOWN, STEPS, UP, disc, hat, loop, lying as laid, necklace, on, ring, slid, star

LINE, GOLD = '#6B4A3A', '#D9961A'


def dome(s, R, f, grow=(0.94, 12, 1.0), k=3, tilt=0.10, up=3, part='cap'):
    """A round cap on the top of the skull, cut off level above the eyes. Gives its middle and its radii."""
    (cx, cy, cz), r = f['dome']
    r = v3(r[0] * grow[0], r[1] + grow[1], r[2] * grow[2])
    s.group('cap', k=k)
    way = unit(v3(0, -1, tilt))
    s.egg('cap', R @ v3(cx, cy, cz), r, R, part=part, rest=((0, 0, 0), r), cut=[(way, float(way @ v3(0, f['brow'] + up - cy, 0)), 2.0)])
    return v3(cx, cy, cz), r


def rim(s, R, f, c, r, y, thick, part, tip=0.10, g='rim', wide=1.0):
    k = math.sqrt(max(0.05, 1 - ((y - c[1]) / r[1]) ** 2))
    s.group(g, k=2)
    loop(s, g, ring(R, r[0] * k * wide, y, r[2] * k * wide, c[2], tip * r[2] * k, n=21), thick, part)
    return k


def chain(s, g, R, pts, ra, rb, part, **kw):
    n = len(pts) - 1
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        s.limb(g, R @ v3(a), R @ v3(b), ra + (rb - ra) * i / n, ra + (rb - ra) * (i + 1) / n, part=part, rest=((0, i * 10.0, 0), 10), **kw)


def viking(s, R, f):
    c, r = dome(s, R, f)
    rim(s, R, f, c, r, f['brow'] + 5, 6.6, 'gold')
    x, y = r[0] * 0.80, f['brow'] + 15
    for sd in (1, -1):
        g = 'horn%d' % sd
        s.group(g, k=3)
        chain(s, g, R, [(sd * (x + a), y + b, c[2] + 4) for a, b in ((-8, 0), (8, 3), (19, 10), (24, 21), (23, 33), (18, 43))], 11, 2.5, 'horn')


VIKING = K.Look('#A9B4C2', {'gold': GOLD, 'horn': '#FFF4CC'}, [(GOLD, ('cap',), lambda q: np.abs(q[:, 0]) < 3.8)])


def knight(s, R, f):
    """Steel over the skull and down the cheeks, a visor with its slits pushed up, and a crest from the front to the nape."""
    c, r = dome(s, R, f, grow=(0.99, 16, 1.02), k=9)
    for sd in (1, -1):                                                          # close in, and one piece with the cap: standing off, they read as headphones or long ears
        s.egg('cap', R @ v3(sd * (f['side'] - 13), f['ear'] + 7, -9 + f.get('cheek', 0)), (15, 31, 26), R, part='cheek', rest=((0, 0, 0), (15, 31, 26)))
    s.group('visor', k=1)
    q = r + v3(5, 4, 6)
    up, lo, hi = unit(v3(0, 1, 0.12)), f['brow'] + 6 - c[1], f['brow'] + 31 - c[1]
    s.egg('visor', R @ c, q, R, part='visor', rest=((0, 0, 0), q), cut=[(up, hi, 2.0), (-up, -lo, 2.0), ((0, 0, -1), -r[2] * 0.12, 3.0)])
    s.group('plume', k=6)
    arc = [(0, c[1] + (r[1] + 7) * math.cos(a), c[2] - (r[2] + 7) * math.sin(a)) for a in np.linspace(-0.35, 1.5, 9)]
    chain(s, 'plume', R, arc[:7] if f.get('plume') else arc + [(0, arc[-1][1] - 16, arc[-1][2] - 5)], 8.5, 6.5, 'plume')


SLITS = lambda q: (np.abs(q[:, 0]) < 33) & (np.abs(q[:, 0]) > 4) & (np.abs(q[:, 1] - SLIT) < 1.9)
SLIT = 42.0                                                                     # how high up the visor its slit is
KNIGHT = K.Look('#C5CEDA', {'cheek': '#C5CEDA', 'visor': '#E8EEF7', 'plume': '#E4505C'}, [('#F590B4', ('plume',), lambda q: np.abs(q[:, 0]) < 2.4), ('#55506A', ('visor',), SLITS)])


def astronaut(s, R, f):
    """Only the collar turns: a globe of glass is a circle from every side, so it is drawn on the head as it stands (glass)."""
    (cx, cy, cz), r = f['dome']
    G = max(r[0], r[1]) + 22
    s.group('collar', k=2)
    loop(s, 'collar', ring(R, G * 0.72, cy - G * 0.70, G * 0.72, cz, G * 0.16, n=23), 9, 'collar')
    s.group('button', k=1)
    s.egg('button', R @ v3(G * 0.42, cy - G * 0.70 - G * 0.13, cz + G * 0.60 + 8), (5.5, 5.5, 4.5), R, part='button')


ASTRO = K.Look('#E8EEF7', {'button': '#E4505C'})


def globe(fit):
    return max(fit['dome'][1][0], fit['dome'][1][1]) + (29 if fit.get('plume') else 22)      # tall ears need more room


def glass(fit):
    """The see-through globe and its shine: the same from every side, round the head's middle (Own.place in ottsq_wardrobe.py)."""
    (cx, cy, cz), r = fit['dome']
    G = globe(fit)

    def picture(zoom):
        """-> the picture, its left and top in units from the globe's middle"""
        from PIL import Image, ImageDraw
        s, m = K.PX * zoom, 3
        half = math.ceil((G + 4) * s)
        big = Image.new('RGBA', (2 * half * m, 2 * half * m))
        d, c, q = ImageDraw.Draw(big), half * m, G * s * m
        d.ellipse([c - q, c - q, c + q, c + q], fill=(221, 238, 255, 44), outline=(107, 74, 58, 255), width=round(4 * s * m))
        e = 0.72 * q
        d.arc([c - e, c - e, c + e, c + e], 206, 262, fill=(255, 255, 255, 215), width=round(7 * s * m))
        return big.resize((2 * half, 2 * half), Image.LANCZOS), -half / s, half / s
    return dict(kind='globe', picture=picture, size=G)


def below(pts, size):
    from PIL import Image, ImageDraw
    m = Image.new('L', size)
    ImageDraw.Draw(m).polygon([(-9, pts[0][1]), *pts, (size[0] + 9, pts[-1][1]), (size[0] + 9, size[1] + 9), (-9, size[1] + 9)], fill=255)
    return m


def helmet(fit):
    """The globe with its collar on it, as today's is drawn. As a solid ring it swung round the arms like a swimming ring each time the head bowed;
    this one turns to where the neck is (Own.place)."""
    G, first = globe(fit), glass(fit)['picture']

    def picture(zoom):
        from PIL import Image, ImageDraw
        s, m = K.PX * zoom, 3
        im, x, y = first(zoom)
        big = Image.new('RGBA', (im.width * m, im.height * m))
        d, c = ImageDraw.Draw(big), im.width * m / 2
        at = lambda p, q: (c + p * G * s * m, c - q * G * s * m)
        pts = [at(0.79 * (2 * t - 1), -0.52 * ((1 - t) ** 2 + t * t) - 1.84 * t * (1 - t)) for t in np.linspace(0, 1, 60)]
        im.paste((0, 0, 0, 0), (0, 0), below([(p / m, q / m) for p, q in pts], im.size))      # no glass under its collar
        for wide, colour in ((11.5, (107, 74, 58, 255)), (7.5, (232, 238, 247, 255))):
            for p, q in pts:
                w = wide * s * m
                d.ellipse([p - w, q - w, p + w, q + w], fill=colour)
        p, q = at(0.58, -0.615)
        for w, colour in ((7, (107, 74, 58, 255)), (4.5, (228, 80, 92, 255))):
            d.ellipse([p - w * s * m, q - w * s * m, p + w * s * m, q + w * s * m], fill=colour)
        im.alpha_composite(big.resize(im.size, Image.LANCZOS))
        return im, x, y
    return dict(kind='globe', picture=picture, size=G)


def sweatband(s, R, f):
    (cx, cy, cz), r = f['dome']
    r = v3(r) + v3(3.5, 3.5, 3.5)
    s.group('band', k=1)
    s.egg('band', R @ v3(cx, cy, cz), r, R, part='band', rest=((0, 0, 0), r), cut=[(unit(v3(0, 1, 0.10)), f['brow'] - cy + 16, 1.5), (unit(v3(0, -1, -0.10)), -(f['brow'] - cy + 2.5), 1.5)])


def visor(s, R, f):
    """pu_wardrobe's, with a smooth band."""
    (cx, cy, cz), r = f['dome']
    r, y = v3(r) + v3(3.5, 3.5, 3.5), f['brow'] + 8
    s.group('band', k=1)
    s.egg('band', R @ v3(cx, cy, cz), r, R, part='band', rest=((0, 0, 0), r), cut=[(unit(v3(0, 1, 0.10)), y - cy + 6, 1.5), (unit(v3(0, -1, -0.10)), -(y - cy - 5), 1.5)])
    u = (y - cy) / r[1]
    rx, z = r[0] * math.sqrt(1 - u * u), cz + r[2] * math.sqrt(1 - u * u)
    s.group('peak', k=2)
    s.egg('peak', R @ v3(cx, y - 1, z - 4), (rx * 0.78, 5, 38), R @ rot(0, -7), part='peak', rest=((0, 0, 0), (rx * 0.74, 4.5, 34)), cut=[((0, 0, -1), -6.0)])


def SWEAT(f):
    y = f['brow'] - f['dome'][0][1] + 9
    return K.Look('#FFFFFF', {}, [('#7FBCF5', ('band',), lambda q: np.abs(q[:, 1] + 0.10 * q[:, 2] - y) < 2.6)])


def tricorn(s, R, f):
    wide = f.get('plume')                                                       # a skull wider than its dome: a cap that covers it, and corners that meet
    c, r = dome(s, R, f, grow=(0.95, 13, 1.04) if wide else (0.80, 10, 0.88), up=13 if wide else 6, part='felt')
    y, a = f['brow'] + 12, f['dome'][1][0] * (0.90 if wide else 0.80) * 0.92
    for i, turn in enumerate((0, 120, 240)):                                    # a turned-up side in front and two behind, meeting in points
        T = rot(turn)
        g = 'side%d' % i
        s.group(g, k=2)
        out = 0.24 if wide and i else 0.0                                       # the two behind bow out round so wide a cap, or it came through them
        for sd in (1, -1):
            s.limb(g, R @ (T @ v3(0, y + 9, a * (0.80 + out)) + v3(0, 0, c[2])), R @ (T @ v3(sd * a * 1.18, y + 1, a * 0.74) + v3(0, 0, c[2])), 19, 10 if wide else 7, flat=0.24, near=R @ T @ unit(v3(0, -0.16, 1)), part='felt')
            s.limb(g, R @ (T @ v3(0, y + 27, a * (0.86 + out)) + v3(0, 0, c[2])), R @ (T @ v3(sd * a * 1.22, y + 7, a * 0.76) + v3(0, 0, c[2])), 3.4, 3.0, part='gold')
    s.group('badge', k=1)
    L = R @ rot(0, 9)
    s.egg('badge', R @ v3(0, y + 9, c[2] + a * 0.80 + 5), (9.5, 9.5, 4), L, part='badge', rest=((0, 0, 0), (9.5, 9.5, 4)))
    s.group('feather', k=3)
    pts = [(a * 0.52, y + 12, c[2] + a * 0.45), (a * 0.62, y + 26, c[2] + a * 0.36), (a * 0.78, y + 38, c[2] + a * 0.25), (a * 0.99, y + 45, c[2] + a * 0.1), (a * 1.22, y + 46, c[2] - a * 0.05)]
    if f.get('plume'):                                                          # tall ears: it stands up between them, or it is lost in one
        pts = [(a * x, y + h, c[2] + a * z) for x, h, z in ((0.10, 14, 0.62), (0.20, 32, 0.52), (0.18, 48, 0.42), (0.02, 61, 0.32), (-0.24, 66, 0.22))]
    chain(s, 'feather', R, pts, 8, 2.5, 'feather')


SKULLY = lambda q: (q[:, 2] > 0) & ((((np.abs(q[:, 0]) - 3) / 1.9) ** 2 + ((q[:, 1] - 0.5) / 2.2) ** 2 < 1) | ((np.abs(q[:, 0]) < 2.4) & (np.abs(q[:, 1] + 5) < 0.9)))
TRICORN = K.Look('#3B3346', {'gold': GOLD, 'badge': '#FFFFFF', 'feather': '#E4505C'}, [(LINE, ('badge',), SKULLY)])


def cowboy(s, R, f):
    (cx, cy, cz), r = f['dome']
    y, a = f['brow'] + 9, r[0]
    s.group('crown', k=4)
    q = v3(a * 0.66, 40, a * 0.62)
    s.egg('crown', R @ v3(cx, y + 6, cz), q, R, part='crown', rest=((0, 0, 0), q))
    s.hollow(['crown'], R @ v3(cx, y + 53, cz), (9, 14, a * 0.8), R, part='dent')
    s.group('brim', k=6)
    s.egg('brim', R @ v3(cx, y, cz + 2), (a * 1.0, 5.0, a * 0.98), R, part='brim')
    for sd in (1, -1):                                                          # rolled up at the sides, thinning to nothing fore and aft
        t = np.linspace(-1, 1, 9)
        pts = [v3(sd * a * (0.80 + 0.26 * (1 - q * q)), y + 14 * (1 - q * q) ** 1.5 - 1, cz + 2 + a * 0.66 * q) for q in t]
        for p, q, u, v in zip(pts, pts[1:], t, t[1:]):
            s.limb('brim', R @ p, R @ q, 1.5 + 4.5 * (1 - u * u), 1.5 + 4.5 * (1 - v * v), part='brim')


COWBOY = K.Look('#D99A5B', {'brim': '#C88A4E', 'dent': '#B87C44'}, [('#7A4A2A', ('crown',), lambda q: q[:, 1] < 9.5), ('#FFCF5C', ('crown',), lambda q: (q[:, 2] > 0) & star(np.stack([q[:, 0] * 0.95, (q[:, 1] - 8) * 0.95, q[:, 2]], 1)))])


def jester(s, R, f):
    c, r = dome(s, R, f, grow=(0.96, 9, 0.98), part='green')                              # as wide as the skull, or the head shows over the band
    rim(s, R, f, c, r, f['brow'] + 7, 7.2, 'cream')
    t, z = c[1] + r[1] - 8, c[2]
    arms = dict(left=((-10, t - 12), (-28, t + 7), (-48, t + 11), (-65, t + 1), (-74, t - 15)), right=((10, t - 12), (28, t + 7), (48, t + 11), (65, t + 1), (74, t - 15)), mid=((0, t - 14), (0, t + 8), (2, t + 24), (0, t + 40)))
    for g, pts in arms.items():
        s.group(g, k=5)
        chain(s, g, R, [(x, y, z + (2 if g == 'mid' else 0)) for x, y in pts], 19, 5, g)
        s.group('bell' + g, k=1)
        x, y = pts[-1]
        y += 0 if g == 'mid' else f.get('clear', 0)                             # units: up off an eye that looks up
        s.egg('bell' + g, R @ v3(x * 1.04, y + (7 if g == 'mid' else -5), z), (8.5, 8.5, 8.5), R, part='bell')


JESTER = K.Look('#86D9B0', {'cream': '#FFF4CC', 'left': '#7C4DD6', 'right': '#F59A4A', 'mid': '#86D9B0', 'bell': '#FFD84D'})


# --- at the neck and on the back -----------------------------------------------------------------------------------------------------------
def sword(t):
    """Worn at its side on a strap, hilt at the shoulder: down beside it when it sits (t = 0), back along its flank on all fours (t = 1).
    Today's stands beside the body point up with nothing to hold it, and seen from the side would cross the face."""
    def build(s, R, f):
        R = R @ rot(0, t * f.get('lie', (0, 0))[0])                                              # with the body, not the neck, which bows lower
        w, d = f['chest'][0], f['chest'][2]
        a = v3(-w - 15, -13, 2)
        u = unit(v3(-0.30, -0.86, -0.36) * (1 - t) + v3(-0.10, -0.38, -0.92) * t + v3(-0.55, 0, 0) * math.sin(math.pi * t))      # outwards on its way back, or it shows between the arm and the belly
        n = unit(np.cross(u, v3(1, 0, 0)))
        flat = unit(np.cross(np.cross(u, v3(-0.35, 0, 1)), u))                      # flat to you as it sits: edge on it reads as a knife
        side = unit(flat * (1 - t) + unit(np.cross(n, u)) * t)
        n = unit(np.cross(u, side))
        m = f['side'] / 60.0 * f.get('blade', 0.92)
        s.group('blade', k=1)
        s.limb('blade', R @ (a + u * 22 * m), R @ (a + u * 68 * m), 9.5 * m, 9.5 * m, flat=0.6, near=R @ side, part='blade', rest=((0, 0, 0), 80))
        s.limb('blade', R @ (a + u * 68 * m), R @ (a + u * 84 * m), 9.5 * m, 2, flat=0.6, near=R @ side, part='blade', rest=((0, 0, 0), 80))
        s.group('grip', k=1)
        s.limb('grip', R @ (a - u * 2 * m), R @ (a + u * 17 * m), 5.8 * m, 5.8 * m, part='grip', rest=((0, 0, 0), 19))
        s.group('pommel', k=1)
        s.egg('pommel', R @ (a - u * 7 * m), v3(7, 7, 7) * m, R, part='pommel')
        s.group('guard', k=2)
        s.limb('guard', R @ (a + u * 19 * m - n * 18 * m), R @ (a + u * 19 * m + n * 18 * m), 5.8 * m, 5.8 * m, part='guard')
        # A cord round the neck, as a scarf goes, lower on the sword's side and tied to its guard. (A strap over the other shoulder had to end
        # where this stand-in body ends, not where the critter's does: a loose stub, the judge said.)
        rx, rz, drop = f['neck']
        s.group('strap', k=2)
        back = lambda q: max(0.0, -math.sin(q))                                         # higher at the nape, or the back hides it
        ring = [R @ v3((rx + 1) * math.cos(q), -drop - 3 - 4 * math.sin(q) + 11 * back(q) + 7 * math.cos(q), (rz + 1 + 7 * back(q)) * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 25)]
        loop(s, 'strap', ring, 4.4, 'strap')
        s.limb('strap', ring[12], R @ (a + u * 19 * m), 4.4, 4.4, part='strap')
    return build


SWORD = K.Look('#D5DFEC', {'grip': '#B98A5A', 'pommel': '#FFCF5C', 'guard': '#E4505C', 'strap': '#E4505C'}, [('#F3F7FC', ('blade',), lambda q: np.abs(q[:, 0]) < 1.8), ('#8A5F3B', ('grip',), lambda q: (q[:, 1] % 6) < 2)])

BLADE = ['blade', 'grip', 'pommel', 'guard', 'strap']


def cape(t, down=0.0, laid=0.0):
    """It hangs behind a critter that sits (t = 0), and lies over the back of one on all fours (t = 1): the neck turns further than the body.
    down: 1 for one lying down: a shorter hem, or it goes through the floor. laid: its collar on the way to where it is then (ottsq_wardrobe.lying)."""
    def build(s, R, f):
        rx, rz, drop = f['neck']
        w, d = f['chest'][0], f['chest'][2]
        lie, hump = f.get('lie', (0, 0)), f.get('hump', 0) * (1 - down)             # how far its back stands up behind the neck
        B = R @ rot(0, t * t * (lie[0] * (1 - down) + lie[1] * down))          # the cloth goes with the body, the collar with the neck, which bows lower
        if t > 0.5:                                                             # the back under it, enough to hide its far side
            s.limb('chest', B @ v3(0, 0.8 * hump - 10 - 0.72 * w, 0), B @ v3(0, 1.4 * hump - 38 - 0.72 * w, -d - 41), 0.72 * w, 0.72 * w)
        s.group('cape', k=10)
        for x in np.linspace(-1, 1, 9):                                         # folds, spreading from the neck to the hem
            z = math.sqrt(1 - (0.92 * x) ** 2)
            up = [v3(x * rx * 0.95, -drop + 1, -rz * 0.9 * z), None, v3(x * (w + 22), -drop - 50 + 5 * abs(x), -d * 0.9 * z - 24)]
            up[1] = (up[0] + up[2]) / 2 + v3(x * 3, 0, -3)
            lie = [v3(x * rx * 0.9, -4 - 10 * (1 - z), -rz * z - 2), v3(x * (w + 13), -6 + hump * z - (34 - 10 * down) * (1 - z), -d - 22 + 12 * (1 - z)),
                   v3(x * (w + 15), -34 + 10 * down + 1.4 * hump * z - (12 - 2 * down) * (1 - z), -d - 44 + 12 * (1 - z))]      # down over the rump, or from behind it is only an arch
            a, m, b = (p * (1 - t) + q * t for p, q in zip(up, lie))
            y = 0.0
            for p, q, r0, r1 in ((a, m, 6, 9), (m, b, 9, 11)):
                far = float(np.linalg.norm(q - p))
                s.limb('cape', B @ p, B @ q, r0, r1, part='cape', flat=0.6, near=B @ unit(v3(x, 0.5, -z)), rest=((x * (w + 8), y, 0), far))
                y += far
        s.group('collar', k=1)
        C, up, thick, pin = R, v3(0, 0, 0), 5.2, v3(0, -6, 7)
        if 'down' not in f:                                                     # tucked up under the chin
            drop, rz, thick, pin = drop - 13 * down, rz - 9 * down, 5.2 - 1.5 * down, v3(0, -6 + 9 * down, 7 - 3 * down)
        elif laid:
            rx, rz, drop = (a + (b - a) * laid for a, b in zip(f['neck'], f['down'][0]))
            C, up = R @ rot(slid(R, laid)), R @ v3(0, 0, -UP * laid)
            r = rz - 1.5
            s.limb('chest', up, up + R @ v3(0, -60, 0), r, r, part='chest')
        band = [p + up for p in ring(C, rx + 1, -drop, rz + 1, 0, 5)]
        if laid and down and 'down' in f:                                       # lying down, only its front: a scrap of it stood up at the nape
            band = band[3:len(band) // 2 - 2]
        loop(s, 'collar', band, thick, 'collar')
        s.group('pin', k=1)
        s.egg('pin', up + C @ (v3(0, -drop, rz) + pin), (12, 12, 4), C, part='pin', rest=((0, 0, 0), (12, 12, 4)))
    return build


def stars(q):
    """Little stars over the outside of the folds: q's x says which fold."""
    out = np.zeros(len(q), bool)
    for x, y in ((-37, 44), (-20, 34), (-4, 54), (12, 36), (27, 54), (40, 36)):
        out |= star(np.stack([(q[:, 0] - x) * 1.35, (q[:, 1] - y) * 1.35, np.ones(len(q))], 1))
    return out


PIN = lambda q: ~star(q * 0.9)                                                    # a gold star on the collar's own white
CAPE = K.Look('#4B4C9A', {'collar': '#E9E4F7', 'pin': '#FFD45C'}, [('#FFF0C2', ('cape',), stars), ('#E9E4F7', ('pin',), PIN)])
FOLDS = ['cape', 'collar', 'pin']



def lying(build, look, keep, bare=False):
    """The shapes between upright and level. bare: a cape lies over the back, so the stand-in body is made small under it; a sword keeps
    all of it, or it would be seen through the body."""
    return [necklace(build(i / (STEPS - 1)), look, keep, bare=bare and 2 * i > STEPS - 1) for i in range(1, STEPS)]


def cloak(fit):
    """The cape, with the shapes it goes through on the way to all fours, and those on the way to lying down."""
    down = lambda t: necklace(cape(t, t, t), CAPE, FOLDS, bare=t > 0.5)(fit)
    return dict(necklace(cape(0), CAPE, FOLDS, lies=lying(cape, CAPE, FOLDS, True))(fit), down=[down(i / (STEPS - 1)) for i in range(1, STEPS)],
                **(dict(laid=[necklace(cape(1, 0, t), CAPE, FOLDS, bare=True)(fit) for t in DOWN], collar=[laid(cape(0), CAPE, FOLDS[1:], t)(fit) for t in (0.0,) + DOWN], wall=laid(cape(0), CAPE, FOLDS, DOWN[1])(fit)) if 'down' in fit else {}))


def under(fit):
    """Only its cloth, for one that lies on its back on it (ottsq_wardrobe.hung)."""
    return necklace(cape(0), CAPE, FOLDS[:1])(fit)


ITEMS = dict(
    viking_helmet=hat(viking, VIKING, ['cap', 'rim', 'horn1', 'horn-1'], True), knight_helmet=hat(knight, KNIGHT, ['cap', 'visor', 'plume'], True),
    astronaut_helmet=hat(astronaut, ASTRO, ['collar', 'button']), tricorn=hat(tricorn, TRICORN, ['cap', 'side0', 'side1', 'side2', 'badge', 'feather']),
    cowboy_hat=hat(cowboy, COWBOY, ['crown', 'brim']), jester_hat=hat(jester, JESTER, ['cap', 'rim', 'left', 'right', 'mid', 'bellleft', 'bellright', 'bellmid']),
    toy_sword=necklace(sword(0), SWORD, BLADE, lies=lying(sword, SWORD, BLADE)), star_cape=cloak)
WITH = dict(astronaut_helmet=glass)                                             # a second layer over the first
