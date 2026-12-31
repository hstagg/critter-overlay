"""The toy sword as a thing worn, by the panda and the unicorn: one drawing of it, hung on every picture of every clip by its record.

The panda has it in its paws in the clips of panda_sword.py, on the ground in front of it when it sits or lies, and along its back in every
other, as the otter and the squirrel do (ottsq_swordworn.py). The unicorn has no hands: its horn's magic holds the sword up in front of it, in a
soft light, point up, bobbing a little. It lets it down on the ground to sleep, and swings it out of the way, up over its back, when it meets
somebody.
"""
import math

import numpy as np

import kit as K
import kit_export as E
from kit import ease, rot, unit, v3
from ottsq_sword import blade
from ottsq_wardrobe2 import SWORD

ITEM, OFF = 'toy_sword', 'toy_sword-off'                                   # the unicorn's, with its light on and off
UNDER, ON, TOP = E.UNDER, E.ON, E.TOP
GROUND = ('sit', 'loaf', 'nap', 'tickled', 'groove', 'snug', 'snug-low', 'snug-b', 'warm', 'doze', 'together', 'stare-b', 'stare-b-low', 'groom-b')      # the panda's poses it is on the ground for
SCENE = ('sniff', 'stare_contest', 'play_bow', 'mutual_groom', 'sit_together', 'bump', 'panda_snuggle', 'aurora')
SLEEP = ('loaf', 'nap')


def items(sp, fit):
    big = 1.25 if sp == 'panda' else 1.0

    def scene(R):
        s = K.Scene()
        blade(s, v3(0, 0, 0), R[:, 1], R[:, 2], big)
        return s, ['blade', 'grip', 'pommel', 'guard']
    it = dict(kind='neck', scene=scene, look=K.Look(SWORD.coat, dict(SWORD.parts), list(SWORD.marks)), anchor=(0, 0, 0), tall=fit['tall'])
    return {ITEM: it} if sp == 'panda' else {ITEM: it, OFF: dict(it)}


def view(name, sp, got, zoom):
    """The unicorn's has its light round it."""
    if sp != 'unicorn' or name != ITEM:
        return got
    from pu_sword import lit
    im, e = lit(got[0], zoom * K.PX)
    return im, got[1] - e / (K.PX * zoom), got[2] + e / (K.PX * zoom)


def _hang(r, at, up, layer, name=ITEM):
    up = unit(v3(up))
    lean, pitch = math.degrees(math.atan2(up[0], up[1])), math.degrees(math.asin(np.clip(up[2], -1, 1)))
    return name, dict(r, neck=[*(round(float(v), 2) for v in at), 13, 0.0, pitch, lean], leans=True, head=[*r['head'][:2], -999, *r['head'][3:]]), layer      # nothing of the head's outline cuts it


def _nearer(r, at):
    """Is it this side of the body? In the room, not as the camera has it: looking down a little, whatever is higher is nearer."""
    return ((v3(at) - v3(r['body'])) @ K.camera())[2] > 8


# --- the panda -----------------------------------------------------------------------------------------------------------
def _back(r):
    import panda_sword  # noqa: F401
    from ottsq_sword import BIG, slung
    *at, _, yaw, pitch, tilt = r['chest']
    R = rot(yaw, pitch, tilt)
    a, u = slung('panda', R)                                               # the same place its own sword clips start and end with
    p, w = v3(at) + R @ (a - v3(0, -28, 26)), R @ u
    lean = rot(0, 0, 48 * float(np.clip(-R[2, 1], 0, 1)))                  # facing us it is slung across, as the otter's is (ottsq_swordworn.py)
    c = p + w * 42 * BIG['panda']
    return c + lean @ (p - c), lean @ w


LONG = 108.0                                                               # from where it hangs to its point
ASIDE = v3(-34, 0, 0)                                                      # lying down its paws push it along: where it sat, the blade was across its mouth


def _aside(clip, u):
    if clip == 'lie-down':
        return float(ease((u - 0.30) / 0.40))
    if clip == 'loaf-up':
        return float(ease((0.70 - u) / 0.40))
    return float(clip in ('loaf-rest', 'nap', 'fall-asleep', 'wake'))


def _ground(r, aside=0.0):
    import panda_sword  # noqa: F401
    from ottsq_sword import ON_GROUND
    C, (a, u) = K.camera(), ON_GROUND['panda']
    return C @ (v3(a) + ASIDE * aside) - v3(*r['path'], 0), C @ unit(v3(u))    # else it stays where it was put, whatever the critter does


def _over(at, up, floor):
    """Up its back a little, where the floor is in the way of the point: sitting up, it stuck out under the panda."""
    return at + v3(0, max(0.0, floor + 6.0 - min(at[1], (at + unit(up) * LONG)[1])), 0)


def panda(mod, clip, k, rs):
    r = rs[k]
    if mod.__name__ == 'panda_sword':
        *at, _, yaw, pitch, tilt = r['grip']
        return _hang(r, at, rot(yaw, pitch, tilt)[:, 1], ON if _nearer(r, at) else UNDER)
    c = mod.CLIPS[clip]
    if clip == 'panda_roll':                                                # it does not leave it behind: up on to its back before it goes, and down beside it when it has sat up again
        t = c.times()[k] / c.T
        w = max(1 - float(ease((t - 0.03) / 0.13)), float(ease((t - 0.70) / 0.13)))
        (at, up), (g, gu) = _back(r), _ground(dict(r, path=(0.0, 0.0)))
        layer = TOP if w > 0.68 else ON if _nearer(r, at) else UNDER
        at, up = at * (1 - w) + g * w + v3(0, 10 * math.sin(math.pi * w), 0), unit(up) * (1 - w) + unit(gu) * w
        at = _over(at, up, -16.0 if w > 0.68 else 0.0)
        return *_hang(r, at, up, layer), r['box'][1] + 1
    a, b = (q in GROUND or clip == 'look_at_cursor' or clip.startswith('sit_together-b') for q in (c.a, c.b))
    if a and b:
        return _hang(r, *_ground(r, _aside(clip, c.times()[k] / c.T)), TOP)
    at, up = _back(r)
    layer = ON if _nearer(r, at) else UNDER
    if clip in ('fly', 'fly-in', 'fly-out'):                               # stretched out in the air it hid all but a sliver of it: the blade shows behind, as when it walks
        u = c.times()[k] / c.T
        at = at + v3(-46, 12, 0) * (1.0 if clip == 'fly' else float(ease((u - 0.40) / 0.35)) if clip == 'fly-in' else float(ease((0.45 - u) / 0.35)))
    if a or b:                                                             # it slips off its back on to the ground, or goes up on to it, over a few pictures
        u = c.times()[k] / c.T
        w = float(ease((u - (0.60 if clip == 'fly-out' else 0.25)) / 0.35)) if b else float(ease((0.35 - u) / 0.35))      # out of the air, once it has landed
        g, gu = _ground(dict(r, path=np.subtract(r['path'], rs[-1]['path'])) if b else r)      # the ground it comes down on is where it ends, not where it set out
        at, up = at * (1 - w) + g * w + v3(0, 10 * math.sin(math.pi * w), 0), unit(up) * (1 - w) + unit(gu) * w
        at = _over(at, up, (rs[-1]['path'][1] if b else 0.0) - r['path'][1] - (16.0 if w > 0.68 else 0.0))      # in front it is let lower, or its handle crosses the panda's mouth
        layer = TOP if w > 0.68 else layer
    return _hang(r, at, up, layer)


# --- the unicorn ---------------------------------------------------------------------------------------------------------
FRONT, BESIDE = (v3(0, 46, 126), v3(0, 0.80, 0.60)), (v3(64, 72, 44), v3(0.30, 0.95, 0.0))      # side on, and facing us: from its middle on the ground
ABOVE = v3(0, 176, -58), v3(0, 0.30, -1.0)                                # over its back
LAID = v3(20, 17, 106), v3(1.0, 0.06, 0.1)


def _floats(r, spot, bob):
    """Where one of those is on this picture: it goes with the body, wherever that is, and its turn; not with each step."""
    C = K.camera()
    (at, up), yaw = spot, r['chest'][4]
    foot = v3(r['body']) - C @ v3(0, 62, 0)
    B = rot(yaw)
    return foot + C @ (B @ at + v3(0, bob, 0)), C @ (B @ up)


def _carried(r, bob):
    """In front as it stands side on; round to beside it as it faces us."""
    w = min(1.0, abs(math.sin(math.radians(r['chest'][4]))) / 0.85) ** 1.5
    spot = FRONT[0] * w + BESIDE[0] * (1 - w), FRONT[1] * w + BESIDE[1] * (1 - w)
    return _floats(r, spot, bob)


def _between(p, q, w, out=0.0):
    return p[0] * (1 - w) + q[0] * w + v3(out * math.sin(math.pi * w), 0, 0), unit(p[1]) * (1 - w) + unit(q[1]) * w


def unicorn(mod, clip, k, rs):
    r, c = rs[k], mod.CLIPS[clip]
    t = c.times()[k]
    n = max(1, round(c.T / 2.2)) if c.loop else 0
    bob = 3.0 * math.sin(2 * math.pi * n * t / c.T)
    here = _carried(r, bob)
    if clip in ('nap', 'loaf-rest', 'lie-down', 'loaf-up', 'fall-asleep', 'wake'):
        C = K.camera()
        there = C @ LAID[0] - v3(*r['path'], 0), C @ unit(LAID[1])
        w = 1.0 if c.a in SLEEP and c.b in SLEEP else float(ease((t / c.T - 0.08) / 0.40)) if c.b in SLEEP else float(ease((0.92 - t / c.T) / 0.40))      # down before its head is, and up after it: else the blade crossed its chin
        at, up = _between(here, there, w, 26)
        return _hang(r, at, up, TOP if w > 0.4 else ON, OFF if w > 0.92 else ITEM)
    if clip.startswith(SCENE):
        over = _floats(r, ABOVE, bob)
        first, last = c.a in ('stand', 'sit', 'back', None), c.b in ('stand', 'sit', 'back')
        w = 1.0
        if first:
            w = min(w, float(ease(t / 0.45)))
        if last:
            w = min(w, float(ease((c.T - t) / 0.45)))
        at, up = _between(here, over, w)
        return _hang(r, at, up, ON if w < 0.5 else UNDER)
    if clip.startswith(('climb', 'wall')):                                 # by its side, away from the wall
        u = t / c.T
        w = 1.0 if clip == 'climb' else float(ease(u / 0.6)) if clip == 'wall-on' else float(ease((0.8 - u) / 0.8))
        side = v3(r['body']) + v3(-78, 4 + bob, 20), v3(-0.18, 1.0, 0.0)
        at, up = _between(here, side, w)
        return _hang(r, at, up, ON)
    over = -72 < r['chest'][4] < -24 and c.a != c.b or clip.startswith('dragon') and -72 < r['chest'][4] < -24       # turning to its right it goes from one side of it to the other: behind it, not across its face
    return _hang(r, *here, ON if _nearer(r, here[0]) and not over else UNDER)


def hung(sp, mod, clip, k, rs):
    return (panda if sp == 'panda' else unicorn)(mod, clip, k, rs)
