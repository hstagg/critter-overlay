"""The turtle on the shared kit, measured off today's drawing (godot/art/turtle): a green dome of hexagon plates with a cream
rim, a big round head on a neck that slides in and out, four stub legs, a tiny tail.

    model(pose, kind) -> kit.Scene          kind: 'common', 'sprout' or 'hatchling' (which is a smaller shell with a bigger head)

The shell is rigid: nothing here can squash it. It is hollow, with a doorway at the front; the head, neck and front legs
stand in the same space as it and are hidden by it wherever they are inside, so pulling in and peeking out come by
themselves. Poses face the left of the page and are put in a mirror as they are built (duckling_forms.py).
"""
import math
import os

import numpy as np

import kit as K
from duckling_forms import Build, shut, ramp, rx, ry, rz, turned

KINDS = dict(common=(1.0, 1.0, 0), sprout=(1.0, 1.0, 1), hatchling=(0.84, 1.20, 2))      # the shell's size, the head's, what grows on it
DARK = '#3F3A33'
DOME = np.array([102.0, 98.0, 100.0])        # half its width, its height over the rim, half its length
HEAD = np.array([52.0, 47.8, 51.0])
RIM_LOW, RIM_TOP = 0.0, 19.0                 # the rim band, up from the shell's own zero
OUT = 1.17                                   # a paw beside the rim stands this far out, in rims
PLASTRON = -11.0                             # the flat underneath

# Its head keeps one size, in the shell or out of it (25 Dec 2026, provisional: the developer has not chosen yet). False, or TURTLE_HEAD=old
# for a look at it, is the way of 24 December: a low doorway, and a head that is 71 to 80% as big inside and grows as it comes out.
# The two ways are the same drawing, to the last number, while its neck is out by OUTSIDE or more: the arch goes up behind the head as it comes in.
ONE_SIZE = os.environ.get('TURTLE_HEAD') != 'old'
OUTSIDE = 0.86
DOOR, TALL = np.array([6.0, 60.0, 46.0]), np.array([24.0, 64.0, 68.0])      # the doorway: how high its middle is, half its width, its height over that

DOWN = 11.0                                  # the shell's zero when it lies on its plastron
# Signs are the study's (turtle_study.md, 0): roll + is its own left side down, yaw + turns it to the left of the page.
# Feet are where they stand on the page's floor (x to the right, z towards us), not turned with the body: a planted foot stays.
REST = dict(
    yaw=0.0, x=0.0, z=0.0, y=45.0,            # the shell: turn, where, how high (11 is lying down)
    pitch=0.0, roll=0.0,
    neck=1.0, ny=0.0,                         # 0 out of sight in the shell, 1 as today, 1.5 a long stretch
    hyaw=0.0, hpitch=0.0, hroll=0.0,
    eyel=1.0, eyer=1.0, lx=0.0, ly=0.0, happy=0.0, mouth=0.0, smile=1.0, fear=0.0, sill=0.0,             # sill: 1 while it goes in or out by the door
    light=1.0,                                # 1 the shine is at the upper left of the page, -1 the upper right
    tl=1.0, tp=0.0, tw=0.0,                   # tail: out, up, wag
    spr=0.0, wall=0.0,                        # seedling's sway; wall: 90 is climbing one at the left of the page
    stars=0.0, starp=0.0,                     # seeing stars: how big, how far round
    puff=(),                                  # clouds of breath or dust (duckling_forms.pose_puffs)
    **{k + c: v for k, sx, sz in (('fl', 1, 1), ('fr', -1, 1), ('bl', 1, -1), ('br', -1, -1))
       for c, v in (('e', 1.0), ('x', sx * 66.0), ('z', sz * 60.0), ('y', 0.0), ('p', 0.0), ('d', 0.0))},
)
LEGS = (('fl', 1, 1), ('fr', -1, 1), ('bl', 1, -1), ('br', -1, -1))




# --- building it ------------------------------------------------------------------------------------------------------
def model(pose, kind='common'):
    p = dict(REST, **pose)
    Z, HK, plant = KINDS[kind]
    b = Build(p['wall'])
    s = b.s
    o = np.array([p['x'], p['y'] - DOWN * (1 - Z), p['z']], float)
    Rb = ry(p['yaw']) @ rx(p['pitch']) @ rz(-p['roll'])
    W = lambda x, y, z: o + Rb @ (np.array([x, y, z], float) * Z)

    # --- the shell, and the room inside it
    b.group('shell', k=2)
    b.egg('shell', W(0, RIM_TOP, 0), DOME * Z, Rb, part='dome', cut=[((0, -1, 0), 8.0 * Z)])
    b.group('rim', k=2)
    b.egg('rim', W(0, 9.5, 0), np.array([112.0, 60.0, 110.0]) * Z, Rb, part='rim', cut=[((0, 1, 0), 9.5 * Z, 12.0 * Z), ((0, -1, 0), 9.5 * Z, 12.0 * Z)])
    b.group('plastron', k=2)
    b.egg('plastron', W(0, 2, 0), np.array([92.0, 40.0, 92.0]) * Z, Rb, part='plastron', cut=[((0, 1, 0), 0.0, 10.0 * Z), ((0, -1, 0), 13.0 * Z)])      # its top edge rounded: sharp, it drew a comb of teeth
    door = 1.0 if p['neck'] > 0.3 else float(ramp((K.camera() @ b.turn(Rb) @ np.array([0, 0, 1.0]))[2], 0.45, 0.80))      # shut, it narrows as it turns away: side on, its far doorpost would stick out past the edge
    if door > 0.12:
        arch = DOOR + (TALL - DOOR) * (1 - float(ramp(p['neck'], 0.60, OUTSIDE))) if ONE_SIZE and p['neck'] < OUTSIDE else DOOR
        for g, low in ((('shell', 'rim'), 8.0), (('plastron',), 5.0)):     # right through the bottom of the rim: a hair of it left across the doorway is all ink
            b.hollow(g, W(0, arch[0], 140 - 88 * door), np.array([arch[1], arch[2], 88.0]) * door * Z, Rb, cut=[((0, -1, 0), (low + arch[0] - 6) * Z)])
    b.group('back-wall', k=2, into='shell')                          # with its front raised one could see right through the house
    b.egg('back-wall', W(0, 10, -8), np.array([88.0, 34.0, 60.0]) * Z, Rb, part='inside', cut=[((0, -1, 0), 14.0 * Z)])

    if not p['wall']:                                               # a gleam that stays where the light is, whichever way it turns
        arc = []
        for u in np.linspace(0, 1, 9):
            az, el = math.radians(-43 * p['light'] + 46 * u - 23), math.radians(53 + 26 * p['light'] * (u - 0.5))
            v = np.array([-math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)])
            v = Rb.T @ (v / np.linalg.norm(v))
            v = v / np.linalg.norm(v / DOME)                         # out to the dome
            if v[1] > 4:
                arc.append(W(v[0], v[1] + RIM_TOP, v[2]))
        if len(arc) > 3:
            b.mark(arc, 6.0, '#FFFFFF', 0.30)

    # --- legs: columns with a flat sole, sliding up into the shell
    feet, pushed = {}, {}
    for k, sx, sz in LEGS:
        out, door = p[k + 'e'], p[k + 'd']
        hip = W(sx * 50, 14, sz * 48)
        f = np.array([p[k + 'x'] * Z, p[k + 'y'], p[k + 'z'] * Z])
        g = Rb.T @ (f - o) / Z                                      # where it is to the shell. The rim is hard: a leg goes under it, never through it
        far = max(math.hypot(g[0] / 112, g[2] / 110), 1e-3)
        w = float(ramp(g[1], -21, -11)) * (0.3 if 0 < p['wall'] < 90 else 1.0)                             # high enough to meet the rim: then it stands clear of it
        g[[0, 2]] *= 1 + w * max(0.0, OUT / far - 1)
        flat = np.array([g[0], 0, g[2]]) / max(far, w * OUT)        # on the rim's edge, the way the foot is
        hid = np.array([sx * 44, 12, sz * 42])
        way = w * (flat * 0.84 + np.array([0, -17, 0])) + (1 - w) * (hid + g) / 2
        u = 0.06 + 0.94 * out
        f = o + Rb @ ((1 - u) ** 2 * hid + 2 * u * (1 - u) * way + u ** 2 * g) * Z
        f[1] = max(f[1], min(0.0, p[k + 'y']))
        if door > 0:                                                # the paws side by side on the sill. Crossed, they were a dark box with something curled up in it
            f = f * (1 - door) + W(sx * 22, 1, 89) * door
        Rf = ry(p['yaw'] - sx * 10 + sx * 14 * door) @ rx(p[k + 'p'])
        sole = f + Rf @ np.array([0, 9.0, 0])
        r0 = 16.0 * (0.8 + 0.2 * out)
        n = 'leg-' + k
        b.group(n, k=5)
        mid = (hip + sole) / 2 + Rf @ np.array([sx * 2, 2, 2])
        w *= out * (1 - door)
        under = W(*(flat * 0.90 + np.array([0, -10, 0])))
        under[1] = max(under[1], 14.0)
        b.curve(n, [hip, mid * (1 - w) + under * w, sole + Rf @ np.array([0, 5, 0])], [17, 15.5, 15], n=2, part='leg')
        b.egg(n, sole, (r0 + 0.5, 11.5, r0 + 2.5), Rf, part='leg', cut=[((0, -1, 0), 9.0)])
        if (K.camera() @ b.at(Rf @ np.array([0, 0.1, 1])))[2] > 0.25 and (out > 0.3 or door > 0.6):
            for x in (-7, 0, 7):
                q = [Rf @ np.array([x, y, math.sqrt(max(0, 1 - (x / (r0 + 0.5)) ** 2 - (y / 11.5) ** 2)) * (r0 + 2.5)]) for y in (-7.5, -5, -2.5)]
                b.mark([sole + v for v in q], 2.2, None, 0.7)
        feet[k], pushed[k] = f, w > 0.02 and far < OUT

    # --- tail
    tl, tw, tu = p['tl'], math.radians(p['tw']), math.radians(p['tp'])
    t0 = np.array([0, 4, -92.0 + 34 * (1 - min(tl, 1))])            # drawn in, it slides under the rim rather than shrinking to nothing
    tl = max(tl, 0.35)
    td = np.array([math.sin(tw) * math.cos(tu), math.sin(tu) - 0.20, -math.cos(tw) * math.cos(tu)])
    tail = [W(*(t0 * np.array([1, 1, 0.8]))), W(*(t0 + td * 16 * tl)), W(*(t0 + td * 34 * tl + np.array([0, -3 * tl, 0])))]
    if not p['wall']:                                               # it lies on the floor, not in it
        tail = [np.array([v[0], max(v[1], q), v[2]]) for v, q in zip(tail, (9.0, 8.0, 4.0))]
    b.group('tail', k=4)
    b.curve('tail', tail, [9, 7.5, 1.8], n=3, part='tail')

    # --- neck and head
    nk = p['neck']
    if ONE_SIZE and nk < 0.46:                                      # it waits inside, or it is well out: between the two its brow is in the arch, and that goes by quickly
        nk = 0.46 * (nk / 0.46) ** 1.9
    off = turned(p['hyaw'] - p['yaw'])
    z = 22 + 92.0 * nk - 10 * (1 - math.cos(math.radians(off))) * min(nk, 1)
    y = 29 + 25.0 * min(nk, 1.0) ** 2.0 + p['ny'] + 14 * max(nk - 1, 0) - 6.5 * (1 - ramp(nk, 0.45, 0.9)) - 0.30 * p['hpitch'] * min(nk, 1)
    low = 0 if ONE_SIZE else p['sill'] * ramp(nk, 0.28, 0.40) * (1 - ramp(nk, 0.62, 0.92))           # forward under the arch first, small enough to pass; then up and out. The house never gives
    y += (19.5 - y) * low
    nx = -20 * math.sin(math.radians(off)) * min(nk, 1.2)
    if ONE_SIZE and nk < OUTSIDE:                                   # its forehead no further forward than 68 when it is right in, and its crown under the dome
        z0, y0 = 68 - HEAD[2] * HK / Z, 40.0 - 10 * (HK / Z - 1)
        z += (z0 - 22) * (1 - nk / OUTSIDE)
        y += (y0 - 22.5) * (1 - ramp(nk, 0.2, OUTSIDE))
    head = W(nx, y, z)
    Rh = ry(p['hyaw']) @ rx(p['hpitch'] - 7) @ rz(-p['hroll'])
    HK *= 1 if ONE_SIZE else 1 - (1 - min(1.0, (0.80 - 0.09 * p['sill'] * ramp(nk, 0.30, 0.42)) * Z / HK)) * (1 - ramp(nk, 0.28 + 0.28 * p['sill'], 0.6 + 0.28 * p['sill']))      # drawn right in, it has to fit: only in the dark
    rh = HEAD * HK
    neck = [W(0, 22, 6), W(nx * 0.45, 22 + (y - 22) * 0.42, 6 + (z - 6) * 0.55), head + Rh @ np.array([0, -6, -8.0])]
    b.group('head', k=10)
    b.curve('head', neck, np.array([24, 24, 25]) * (0.5 + 0.5 * HK), n=2, part='neck')
    floor = rh[1]
    if ONE_SIZE and nk < 0.5 and not p['wall']:
        inside = min((y + 7) * Z, floor)
        floor = inside + (max(inside, min(floor, float(head[1]) - 1)) - inside) * float(ramp(nk, 0.33, 0.47))       # a hatchling's is taller than its house: inside, in the dark, the chin is on the floor of it
    b.egg('head', head, rh, Rh, part='skull', cut=[((0, -1, 0), floor)] if floor < rh[1] else ())
    if nk > 0.2:                                                     # its chin goes over the front of the belly plate, never through it
        b.hollow(('plastron',), head, rh * 1.03, Rh, cut=[((0, -1, 0), floor)] if floor < rh[1] else ())
    dark = 0.66 - 0.36 * ramp(nk, 0.5, 0.75)
    was = float(ramp(nk, 0.60, OUTSIDE)) if ONE_SIZE else 1.0
    s.gloom = [(('head',), b.at(W(0, 20, 104 + 22 * (1 - ramp(nk, 0.25, 0.7)))), b.at(Rb @ np.array([0, 0, 1.0])), 44.0, DARK, dark if was == 1 else dark * was)] if was else []      # it comes out of the dark,
    if was < 1:                                                     # which begins where the dome does: a crown already out in the open is in the light
        s.gloom.append((('head',), b.at(W(0, 96, 62)), b.at(Rb @ np.array([0, 0.7, 0.714])), 44.0, DARK, dark * (1 - was)))
    s.gloom += [
               *((('leg-' + k,), b.at(W(0, 4, 0)), b.at(Rb @ np.array([0, -1.0, 0])), 30.0, DARK,                                    # and they hang from it,
                  0.62 * (1 - ramp((Rb.T @ (feet[k] - o))[1] / Z, -28, -10))) for k in ('fl', 'fr'))]                                    # unless they are held up
    s.gloom += [(('leg-' + k,), b.at(W(0, 20, 104 + 26 * p[k + 'd'])), b.at(Rb @ np.array([0, 0, 1.0])), 44.0, DARK, 0.94 * (1 - ramp(p[k + 'e'], 0.3, 0.9))) for k in ('fl', 'fr')]

    if plant:
        sprout(b, W, Rb, plant, p['spr'], p['yaw'])
    b.puffs(p['puff'])
    b.stars(head + np.array([0, 66 * HK, 0]), 50 * HK, p['stars'], p['starp'])

    H, R = b.at(head), b.turn(Rh)
    lo = -0.8 * min(1, max(0, 1 - nk))
    side = float((K.camera() @ R[:, 0])[2])                             # side on, the smile runs back along the cheek we see (today's does)
    go = ramp(abs(side), 0.72, 0.95)
    near = [(6.5, -22), (12, -18.5)] + [(12, -18.5)] * 3
    near = [(math.copysign(x + (u - x) * go, side) * HK, (y + (w - y) * go) * HK) for (x, y), (u, w) in zip(near, ((6.5, -24), (13, -24.4), (19.5, -23.4), (25, -20.6), (28, -17)))]
    away = [(-math.copysign(x, side) * HK, y * HK) for x, y in ((12, -18.5), (6.5, -22))]
    smile = away + [(0, (-23.2 - 0.4 * go) * HK)] + (near if go > 0.02 else near[:2])
    s.face = K.Face(H, R, rh, (23.4 * HK, 3.2 * HK, 10.8 * HK, 13.4 * HK),
                    mouth=[smile] if p['smile'] > 0.3 else
                    [[(-7 * HK, -21 * HK), (0, -21.5 * HK), (7 * HK, -21 * HK)]],
                    blush=(35.0 * HK, -17 * HK, 10.0 * HK, 5.8 * HK), marks=[(K.INK, [(sd * 4.4 * HK, -9.4 * HK), (sd * 4.4 * HK, -9.0 * HK)], 4.0) for sd in (-1, 1)],
                    lid=(shut(p['eyel']), shut(p['eyer'])) if p['happy'] < 0.5 else (1.0, 1.0), shut='up' if p['happy'] > 0.5 else 'tight' if p['fear'] > 0.5 else 'down', light=1 if p['light'] > 0 else -1,
                    wide=1 + 0.35 * max(0.0, max(p['eyel'], p['eyer']) - 1), look=(-p['lx'], p['ly']), mouth_open=p['mouth'], grin=1.0 if p['happy'] > 0.5 else 0.0, mouth_at=(0.0, -21.0 * HK), shine=0.74 * HK)
    up = lambda v: b.at(v)
    front = float((K.camera() @ H)[2]) - 30 + 44 * float(ramp(nk, 0.66, 0.86)) + 26 * float(ramp(nk, 0.86, 1.0))        # what of the shell is in front of what it wears: a hat's brim goes in under the dome where
    if front < float((K.camera() @ b.at(o))[2]) + 112 * Z:           # the dome is 40 nearer than the middle of the head, whichever way it faces. Never a switch: its neck goes in and out with each step
        s.over, s.over_front = ('shell', 'rim'), front
    s.record = dict(head=(H, rh, R), body=up(W(0, 50, 0)), feet={k: (up(v), p['wall'] % 90 == 0 and p[k + 'y'] < 0.5 and p[k + 'e'] > 0.985 and p[k + 'd'] < 0.05 and not pushed[k]) for k, v in feet.items()},
                    bones=dict(tail=[up(v) for v in tail]),
                    anchors=dict(mouth=up(head + Rh @ np.array([0, -20, rh[2]])), paw=up(feet['fl']), scruff=up(W(0, RIM_TOP + 98, 0)), tail=up(tail[-1]),
                                 seat=up(W(0, RIM_TOP + 98, 0)), door=up(W(0, 34, 104))),
                    neck=(up(head + ry(p['hyaw']) @ np.array([0, -0.84 * rh[1], -4])), b.turn(ry(p['hyaw'])), 25.0) if nk > 0.66 else None, chest=(up(W(0, 30, 100)), b.turn(Rb), 30.0))
    return s


def sprout(b, W, Rb, kind, sway=0.0, yaw=0.0):
    """The Rare's seedling, and the Epic's with a daisy, growing from the crown of the shell. It twists on its stem to keep
    both leaves (and the flower's face) in sight however the shell turns, as today's drawing does."""
    a = math.radians(sway)
    top = 19 + 98
    twist = ry(35 * math.sin(math.radians(yaw)) - yaw)
    e = lambda x, y, z=0: W(*(np.array([-10, top - 2, 0]) + twist @ np.array([x + math.sin(a) * y, y * math.cos(a), z])))
    Rb = Rb @ twist
    b.group('stem', k=2)
    b.curve('stem', [e(0, -3), e(1, 10), e(-2, 20)], [2.6, 2.4, 2.4], n=2, part='stem')
    b.group('leaves', k=2)
    b.curve('leaves', [e(-2, 19), e(-13, 26, 3), e(-27, 21, 6)], [2.5, 7, 2.0], n=3, part='leaf', flat=0.45, near=Rb @ np.array([0.2, 1, 0.35]))
    b.curve('leaves', [e(-1, 20), e(12, 30, 2), e(26, 31, 4)], [2.5, 7, 2.0], n=3, part='leaf2', flat=0.45, near=Rb @ np.array([-0.4, 1, 0.35]))
    if kind == 2:
        b.chain('stem', [e(-2, 18), e(-1, 33)], [2.2, 2.0], part='stem')
        b.group('petals', k=1)
        c = e(-1, 37, 3)
        Rf = Rb @ rx(-14)
        for i in range(6):
            t = math.radians(i * 60 + 30)
            d = Rf @ np.array([math.cos(t), math.sin(t), 0])
            b.chain('petals', [c + d * 3, c + d * 8.5], [3.6, 4.0], part='petal', flat=0.5, near=Rf @ np.array([0, 0, 1]))
        b.group('daisy', k=1)
        b.egg('daisy', c + Rf @ np.array([0, 0, 2]), (4.4, 4.4, 3), Rf, part='daisy')


# --- its markings: tests on places on the shell and head at rest -----------------------------------------------------------
PLATES = [(0.0, 0.0, 24, 24)] + [(i * 60 + 30, 41.0, 26, 22.5) for i in range(6)] + [(i * 360 / 11, 74.0, 25, 20.5) for i in range(11)]


def _plates(Z):
    """(on a plate, on the line round one): each plate a hexagon in its own flat patch of the dome."""
    def edge(q):
        u = q / (DOME * Z)
        on, line = np.zeros(len(q), bool), np.full(len(q), 99.0)
        for az, el, w, h in PLATES:                                    # (round from the front, out from the crown, half width, half height)
            az, e0 = math.radians(az), math.radians(el)
            f = np.array([math.sin(az) * math.sin(e0), math.cos(e0), math.cos(az) * math.sin(e0)])
            rt = np.array([math.cos(az), 0, -math.sin(az)])
            up = np.cross(f, rt)
            a, c = np.abs(u @ rt) * 100 / w, np.abs(u @ up) * 100 / h
            d = np.where(u @ f > 0.55, np.maximum(a + c * 0.5, c), 9.0)
            on, line = on | (d < 1), np.minimum(line, np.abs(d - 1) * min(w, h))
        return on, line
    return (lambda q: edge(q)[0]), (lambda q: edge(q)[1] < 1.5)


def _nicks(q):
    a = np.degrees(np.arctan2(q[:, 0], q[:, 2]))
    d = np.abs((a + 180) % 20.0 - 10.0)
    return d * math.pi / 180 * np.hypot(q[:, 0], q[:, 2]) < 1.2


def _look(kind, shell='#6FA65A', plate='#8CC46C', line='#4F7F3E', rim='#E9DDA2', skin='#A9D99B', belly='#CDEBC2'):
    Z, HK, _ = KINDS[kind]
    on, edge = _plates(Z)
    muzzle = lambda q: (q[:, 2] > 0) & ((q[:, 0] / (27 * HK)) ** 2 + ((q[:, 1] + 24 * HK) / (15.5 * HK)) ** 2 < 1)
    return K.Look(skin, dict(dome=shell, rim=rim, plastron='#C9B878', inside=DARK, stem='#5F8F3E', leaf='#9ED36A', leaf2='#B5E07E', petal='#FFFFFF', daisy='#F6C453', puff='#F6F2EC', star='#FFF2B8'),
                  [(plate, ('dome',), on), (line, ('dome',), edge), ('#D9CB90', ('rim',), _nicks), (belly, ('skull',), muzzle)], gloss=0.0, nose=K.INK)


LOOKS = {k: _look(k) for k in KINDS}
