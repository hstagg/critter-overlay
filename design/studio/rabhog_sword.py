"""The toy sword held in both paws, for the rabbit, the lop and the hedgehog: what rabbit_sword.py and hedgehog_sword.py share, and where the
sword is in every clip that is not one of theirs. The way of holding and the twelve clips are ottsq_sword.py's.

HELD says who holds it. With nobody in it they wear the sword at their side on the red strap again (rabhog_wardrobe.py); no clip has to be drawn.
"""
import math

import numpy as np

import kit as K
import ottsq_sword as S0
from kit import ease, rot, unit, v3
from ottsq_sword import ahead, blade, slung
from ottsq_swordworn import UNDER, ON, TOP, _ground, _hang, _nearer
from ottsq_tools import but
from ottsq_wardrobe2 import SWORD

HELD = ('rabbit', 'lop', 'hedgehog')                                        # all of them, or ()
ITEM = 'toy_sword'
S0.BIG.update(rabbit=0.88, hedgehog=0.74)                                   # how big it is
S0.ON_BACK.update(rabbit=((30, 3, 10), (0.05, -0.10, -1)),                  # from the chest, turned with it (slung): at its side, the handle just behind the cheek
                  hedgehog=((20, 12, -1), (0.0, 0.25, -1)))                 # stuck on its quills, behind its ear
S0.ON_GROUND.update(rabbit=((-24, 22, 62), (1, 0.05, 0.1)), hedgehog=((-20, 18, 44), (1, 0.05, 0.1)))      # sitting facing you
OFF = dict(rabbit=(0, -18, 20), hedgehog=(0, -24, 0))                       # the record's chest, from the place ON_BACK counts from
CHIN = {('hedgehog', 'loaf'): (-15, 0), ('hedgehog', 'nap'): (-15, 0), ('rabbit', 'nap'): (-25, -9), ('rabbit', 'flopped'): (-26, 0)}      # how far it lies from there when its head is down
AT_HIP = dict(rabbit=((-23, -46, 26), (-0.20, -1, 0.1)), hedgehog=((-19, -8, 26), (-0.28, -1, 0.1)))      # picked up, facing you: from the record's chest
WALL = dict(rabbit=(50, -10, 0.30, -1))                                       # on a wall: how far behind the chest and above it the handle is, and which way the point goes. The hedgehog's is stuck in its quills there too
# poses it lies on the ground for; what a rabbit or a hedgehog does sitting or lying facing us
HERE = ('sit', 'nap', 'loaf', 'flopped', 'dancing', 'aloft', 'stare-b', 'groom-b', 'together', 'snug', 'ball', 'peek', 'doze')

hy = lambda p, d: tuple(a + b for a, b in zip(p, d))
mix = lambda a, b, w: tuple(p * (1 - w) + q * w for p, q in zip(a, b))
holding = S0.holding


def middle(sp, p):
    """The chest it hangs from: its place and its turn, in the critter's own frame."""
    if sp == 'hedgehog':
        import hedgehog_model as M
        ang, pts = M.back(p)
        return pts[2], rot(p['twist'] / 2, ang[2])                       # the lean is in the frame itself
    d = v3(p['chest']) - v3(p['hip'])
    return v3(p['chest']), rot(0, 0, p['lean']) @ rot(p['chest_w'], math.degrees(math.atan2(d[1], d[2])) - p['hunch'] / 2)


def on_back(sp, p):
    o, L = middle(sp, p)
    at, up = slung(sp, rot(p['yaw']) @ L)
    return dict(sw_at=tuple(float(v) for v in o + L @ at), sw_up=tuple(float(v) for v in L @ up))


def glued(C, sp, *spans):
    """On its back the sword goes exactly with the back, whatever the keys between say; into the paw over a few pictures."""
    for n, a, z in spans:
        def pose(t, f=C[n].pose, a=a, z=z):
            p, r = f(t), 0.08
            w = (float(ease((t - a + r) / r)) if a > 0 else 1.0) * (float(ease((z + r - t) / r)) if t > z else 1.0)
            if w <= 0:
                return p
            b = on_back(sp, p)
            return but(p, sw_at=mix(p['sw_at'], b['sw_at'], w), sw_up=tuple(unit(v3(p['sw_up']) * (1 - w) + v3(b['sw_up']) * w)))
        C[n].pose = pose


def flipped(mirror, p):
    """The pose facing the other way, the sword with it. The paws change places on the handle, each behind the other, where nobody sees it."""
    return dict(mirror(p), sw_at=(-p['sw_at'][0], *p['sw_at'][1:]), sw_up=(-p['sw_up'][0], *p['sw_up'][1:]), hl=p['hr'], hr=p['hl'], sw_s=-p['sw_s'])


def hands(base):
    """ottsq_sword.hands, and white on white: an arm in front of a white chest needs an edge of its own."""
    held = S0.hands(base)

    def model(p):
        s = held(p)
        if 'sw_at' in p and 'hunch' in p:
            for n, h in (('fl', p['hl']), ('fr', p['hr'])):
                g = s.groups[n]
                g.reach, g.kin = g.reach + (12 - g.reach) * h, g.kin + (6 - g.kin) * h
        return s
    return model


# --- the sword as a thing worn --------------------------------------------------------------------------------------------
def item(sp, tall=1.0):
    def scene(R):
        s = K.Scene()
        u, m = R[:, 1], S0.BIG[sp]
        blade(s, u * 10 * m, u, R[:, 2], m)                                # a little up through the paws, on a longer handle: its brown shows on both sides of them
        for g in ('grip', 'pommel'):
            f = s.groups[g].forms[0]
            f.c = f.c - u * 11 * m
        s.groups['grip'].forms[0].L += 11 * m
        return s, ['blade', 'grip', 'pommel', 'guard']
    return dict(kind='neck', scene=scene, look=K.Look(SWORD.coat, dict(SWORD.parts), list(SWORD.marks)), anchor=(0, 0, 0), tall=tall)


def _back(sp, r):
    *at, _, yaw, pitch, tilt = r['chest']
    R = rot(yaw, pitch, tilt)
    a, u = slung(sp, R)
    p, w = v3(at) + R @ (a - v3(OFF[sp])), R @ u
    lean = rot(0, 0, 48 * float(np.clip(-R[2, 1], 0, 1)))      # facing us it is slung across: the handle over one shoulder, the point under the other arm
    if w[1] > 0.38:                                                        # running downhill, say: the blade does not come up across its cheek
        w = unit(v3(w[0], 0.38 * math.hypot(w[0], w[2]) / 0.925, w[2]))
    c = p + w * 42 * S0.BIG[sp]
    return c + lean @ (p - c), lean @ w


def laid(hang, flat):
    """On the ground it lies flat: turned about its own length, so its guard is short and stays out of a face bent over it."""
    n = hang[1]['neck']
    n[4], n[5] = 62.0 * float(flat), n[5] * (1 - float(flat))
    return hang


def hung(sp, mod, clip, k, rs):
    """Where it is on picture k of a clip: the piece, the record to hang it by, how deep."""
    r, c = rs[k], mod.CLIPS[clip]
    u = c.times()[k] / c.T
    if 'grip' in r:
        *at, _, yaw, pitch, tilt = r['grip']
        flat = dict(zip(('sword-down', 'sword-up'), (ease((u - 0.2) / 0.3), ease((0.75 - u) / 0.3)))).get(clip, 0)
        return laid(_hang(r, at, rot(yaw, pitch, tilt)[:, 1], ON), flat)      # it is this side of it all through
    a, b = (q in HERE or clip == 'look_at_cursor' for q in (c.a, c.b))
    g, gu = _ground(sp, r)
    w = float(ease(u))                                                     # its chin is on the floor: not across its mouth
    g = g + v3(*CHIN.get((sp, c.a), (0, 0)), 0) * (1 - w) + v3(*CHIN.get((sp, c.b), (0, 0)), 0) * w
    if b and not a:                                                        # put where it will be when the critter has got there
        g = g + v3(*rs[-1]['path'], 0)
    if a and b:
        return laid(_hang(r, g, gu, TOP), 1)
    at, up = _back(sp, r)
    hip, hu = v3(r['chest'][:3]) + v3(AT_HIP[sp][0]), v3(AT_HIP[sp][1])
    if c.a == 'held' and c.b in ('held', None):
        return _hang(r, hip, hu, ON)
    if c.b == 'held':                                                      # up off the ground, and it swings at its side
        w, v = float(ease((u - 0.05) / 0.55)), float(ease((u - 0.25) / 0.6))      # it is up before it swings: the point stays off the floor
        return laid(_hang(r, g * (1 - w) + hip * w, unit(unit(gu) * (1 - v) + unit(hu) * v + v3(0, 0, 0.3 * math.sin(math.pi * v))), TOP if w < 0.5 else ON), 1 - v)
    if c.a == 'held':
        w = float(ease(u / 0.7))
        at, up = hip * (1 - w) + at * w, unit(unit(hu) * (1 - w) + unit(up) * w)
        return _hang(r, at, up, UNDER if c.b == 'tuck' and w > 0.4 else ON)
    if sp in WALL and 'wall' in (c.a, c.b):                                               # up a wall we see its side, with both arms up: the sword goes down its back, behind it, not across its belly
        w = 1.0 if c.a == c.b else float(ease((u - 0.2) / 0.4)) if c.b == 'wall' else float(ease((0.8 - u) / 0.4))
        e = rs[-1] if c.b == 'wall' else rs[0]
        way = -math.copysign(1.0, sum(f[0] for f in e['feet'].values()) / 4 - e['chest'][0])      # away from the wall
        bx, by, dx, dy = WALL[sp]
        bat, bup = v3(r['chest'][:3]) + v3(way * bx, by, -10), unit(v3(way * dx, dy, -0.1))
        at, up = at * (1 - w) + bat * w, unit(unit(up) * (1 - w) + bup * w)
        return _hang(r, at, up, UNDER if w > 0.5 else ON if _nearer(r, at) else UNDER)
    layer = ON if _nearer(r, at) or abs(rot(*r['chest'][4:7])[2, 0]) > 0.5 else UNDER
    if clip == 'land-ball':                                                # thrown while it was in your hand
        at, up, layer = hip, hu, ON
    if c.b == 'tuck' or c.a == 'tuck' and u < 0.6:                                          # rolled up its face is where its side was
        layer = UNDER
    if a or b:                                                             # off its back on to the ground, or up on to it, over a few pictures
        w = float(ease((u - 0.25) / 0.35)) if b else float(ease((0.35 - u) / 0.35))
        at, up = at * (1 - w) + g * w + v3(0, 10 * math.sin(math.pi * w), 0), unit(up) * (1 - w) + unit(gu) * w
        layer = TOP if w > 0.5 else layer
        return laid(_hang(r, at, up, layer), w)
    return _hang(r, at, up, layer)
