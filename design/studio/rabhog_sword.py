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
                  hedgehog=((18, 20, 5), (0.0, -0.06, -1)))                 # stuck on its quills, behind its ear
S0.ON_GROUND.update(rabbit=((-24, 16, 62), (1, 0.05, 0.1)), hedgehog=((-20, 13, 44), (1, 0.05, 0.1)))      # sitting facing you
OFF = dict(rabbit=(0, -18, 20), hedgehog=(0, -24, 0))                       # the record's chest, from the place ON_BACK counts from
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
        blade(s, v3(0, 0, 0), R[:, 1], R[:, 2], S0.BIG[sp])
        return s, ['blade', 'grip', 'pommel', 'guard']
    return dict(kind='neck', scene=scene, look=K.Look(SWORD.coat, dict(SWORD.parts), list(SWORD.marks)), anchor=(0, 0, 0), tall=tall)


def _back(sp, r):
    *at, _, yaw, pitch, tilt = r['chest']
    R = rot(yaw, pitch, tilt)
    a, u = slung(sp, R)
    p, w = v3(at) + R @ (a - v3(OFF[sp])), R @ u
    lean = rot(0, 0, 48 * float(np.clip(-R[2, 1], 0, 1)))      # facing us it is slung across: the handle over one shoulder, the point under the other arm
    c = p + w * 42 * S0.BIG[sp]
    return c + lean @ (p - c), lean @ w


def hung(sp, mod, clip, k, rs):
    """Where it is on picture k of a clip: the piece, the record to hang it by, how deep."""
    r = rs[k]
    if 'grip' in r:
        *at, _, yaw, pitch, tilt = r['grip']
        return _hang(r, at, rot(yaw, pitch, tilt)[:, 1], ON)                  # it is this side of it all through
    c = mod.CLIPS[clip]
    a, b = (q in HERE or clip == 'look_at_cursor' for q in (c.a, c.b))
    if a and b:
        return _hang(r, *_ground(sp, r), TOP)
    at, up = _back(sp, r)
    layer = ON if _nearer(r, at) or abs(rot(*r['chest'][4:7])[2, 0]) > 0.5 else UNDER
    if a or b:                                                             # off its back on to the ground, or up on to it, over a few pictures
        u = c.times()[k] / c.T
        w = float(ease((u - 0.25) / 0.35)) if b else float(ease((0.35 - u) / 0.35))
        g, gu = _ground(sp, r)
        at, up = at * (1 - w) + g * w + v3(0, 10 * math.sin(math.pi * w), 0), unit(up) * (1 - w) + unit(gu) * w
        layer = TOP if w > 0.5 else layer
    return _hang(r, at, up, layer)
