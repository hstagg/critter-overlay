"""The duckling with the toy sword in both wings: the twelve clips godot/critters/sword_drawn.gd asks for (named in ottsq_sword.py). It stands, sits,
walks and turns as it does without one (duckling_moves.py), its wings round the handle; it bows to lay the sword down, and draws it from its side.

A pose with the sword (sw) has its place from the body's middle, turned with it: sx sy sz, the handle's middle, and ux uy uz, the way the blade
points. sg: how far it is on the ground instead, ss: how far it is at its side (duckling_swordworn.py says where both are). gl, gr: how far each
wing is on the handle; gs: 1 its left wing is the lower one, -1 its right (after the turn it is its own mirror image).
"""
import math

import numpy as np

import duckling_clips as D
import duckling_model as DM
import duckling_moves as V
import duckling_swordworn as W
import kit as KIT
from duckling_forms import M, Build, rx, ry, rz
from duckling_motion import Clip, K, TAU, env, for_kit
from duckling_moves import R, adds, keys
from kit import unit, v3

SPECIES, LOOKS = 'duckling', D.LOOKS
USES = ('duckling_sword', 'duckling_model', 'duckling_forms', 'duckling_swordworn')
BIG = W.BIG['duckling']
_plain = DM._wing


def frame(p):
    """The body's middle and its turn, as duckling_model.py has them."""
    return np.array([p['x'], p['y'], p['z']], float) + ry(p['yaw']) @ np.array([p['bl'], 0, p['bf']]), ry(p['yaw']) @ rx(p['pitch'] - 6) @ rz(-p['roll'])


def place(p):
    """Where the sword is in this pose, before the mirror: the handle's middle, and the way the blade points."""
    c, Rb = frame(p)
    at, up = c + Rb @ v3(p['sx'], p['sy'], p['sz']), Rb @ unit(v3(p['ux'], p['uy'], p['uz']))
    g, gu = (M @ q for q in W.grounded('duckling'))
    a, au = W.put_away('duckling', c + Rb @ np.array([0, 6, DM.BODY[2] * p['sq'] ** -0.5 * 0.94]), Rb)
    for w, q, u in ((p['ss'], a, au), (p['sg'], g, gu)):
        at, up = at * (1 - w) + q * w, unit(up * (1 - w) + u * w)
    return at, up


def round_handle(p):
    """Its wings on the way to the handle: from the shoulder out over the breast, the tip closed over it like a mitten."""
    at, up = place(p)

    def wing(b, name, side, c, shoulder, Rb, spread, raise_, sweep, front):
        k, s = p['gl' if side > 0 else 'gr'], side * p['gs']
        if k < 0.01:
            return _plain(b, name, side, c, shoulder, Rb, spread, raise_, sweep, front)
        b.group(name, k=5)
        # folded or spread, as duckling_model._wing has it
        fold, a = unit([0.20 * side, -0.52, -0.84]), math.radians(raise_ - 90)
        out, w = unit([side * math.cos(a), math.sin(a), -0.22 + 1.1 * math.sin(math.radians(sweep))]), float(np.clip(spread, 0, 1))
        d = unit(fold * (1 - w) + out * w)
        n = unit([side, 0.30, 0.0]) * (1 - w) + unit([-side * math.sin(a), math.cos(a), 0.25]) * w
        n = unit(n - (n @ d) * d)
        e = np.cross(n, d) * side
        e = -e if e @ np.array([0, -0.4, -1.0]) < 0 else e
        L, f0 = 52 + 6 * w, np.array([0, 0, front])
        free = [q + f0 for q in (shoulder - d * 2, shoulder + d * L * 0.35 + n * 3, shoulder + d * L * 0.75 + n * 3 + e * 2, shoulder + d * L + e * 5)]
        # and round the handle
        to = Rb.T @ (at + up * (5 - 7 * (1 + s)) * BIG - c) + v3(6 * side, -1, -6 + 4.5 * (1 - s))
        reach = np.linalg.norm(to - shoulder)
        over = np.array([side * 1.10 * abs(shoulder[0]), (shoulder[1] + to[1]) / 2 + 1, 0.72 * to[2]])
        bend = min(1.0, max(0.0, (to[2] - 20) / 40))                               # ahead of it the wing goes out and round; at its side it goes straight there
        over = over * bend + (1 - bend) * (shoulder * 0.4 + to * 0.6 + np.array([side * 6, 2, 0]))
        held = [shoulder + np.array([-side * 4, 2, -4]), shoulder * np.array([1.08, 0.86, 1.0]) + np.array([0, 0, 13 * bend]), over, to]
        P = [c + Rb @ (q * (1 - k) + h * k) for q, h in zip(free, held)]
        near = Rb @ unit(n * (1 - k) + unit([side * 0.6, 0.5, 0.7]) * k)
        b.curve(name, P, [q * (1 - k) + h * k for q, h in zip([12, 17.5, 14, 6], [12, 15.0, 12.0, 7.5])], n=3, part='wing', flat=0.46 + 0.16 * k, near=near)
        for f, q in ((0.52, 13), (0.74, 12)):                                      # its two short feathers, gone into it as it closes
            if k < 0.75:
                z = 1 - k / 0.75
                v = shoulder + d * L * f + n * 2 + e * 8 + f0
                v = c + Rb @ v * (1 - k) + Rb @ (held[1] * (1 - f) + held[2] * f) * k
                b.chain(name, [v, v + Rb @ (e * q * 0.72 + d * q) * z], [9, 4 + 3 * (1 - z)], part='wing', flat=0.4, near=near)
        return P[-1]
    return wing


def model(p):
    if not p.get('sw'):
        return D.model(p)
    DM._wing = round_handle(p)
    try:
        s = D.model(p)
    finally:
        DM._wing = _plain
    b, (at, up) = Build(p['wall']), place(p)
    s.over = [n for n, h, s_ in (('wing-l', p['gl'], 1), ('wing-r', p['gr'], -1)) if h > 0.4 and s_ * p['gs'] > -0.5]      # the near one closes over the handle, the other is behind it
    s.record['grip'] = (b.at(at), KIT.aim(b.A @ up), 13)
    return s


# --- the poses ----------------------------------------------------------------------------------------------------------
def S(at, up, **k):
    up = unit(v3(up))
    return dict(sx=float(at[0]), sy=float(at[1]), sz=float(at[2]), ux=float(up[0]), uy=float(up[1]), uz=float(up[2]), **{q: float(v) for q, v in k.items()})


def ahead(a, x=0.05):
    return x, math.cos(math.radians(a)), math.sin(math.radians(a))


HOLD = dict(sw=1.0, sg=0.0, ss=0.0, gl=1.0, gr=1.0, gs=1.0)
_a = math.radians(-58)
AT, SAT = (0, -6, 88), (-4, -8, 86)
G = dict(V.STAND, **HOLD, **S(AT, ahead(40)))
SG = dict(V.SIT, **HOLD, **S(SAT, (math.sin(_a), math.cos(_a), 0.30)))
GR = dict(V.STANDR, **dict(HOLD, gs=-1.0), **S((-AT[0], *AT[1:]), ahead(40, -0.05)))


def own(p, at, up):
    """A place in the room as the body has it."""
    c, Rb = frame(p)
    return Rb.T @ (at - c), Rb.T @ up


_c, _Rb = frame(V.STAND)
SIDE = own(V.STAND, *W.put_away('duckling', _c + _Rb @ np.array([0, 6, DM.BODY[2] * 0.94]), _Rb))
D_ = dict(V.STAND, **dict(HOLD, ss=1.0, gl=0.0, gr=0.0), **S(*SIDE))
FLOOR = own(V.SIT, *(M @ q for q in W.grounded('duckling')))
L = dict(V.SIT, **dict(HOLD, sg=1.0, gl=0.0, gr=0.0), **S(*FLOOR))
C = {}


def over(name, old, start, end, *rows, add=None, T=None, **kw):
    """One of its own moves with the sword in its wings: the body's keys as they are, the sword's beside them."""
    q = V.CLIPS[old]
    c = Clip('duckling', name, T or q.T, start, end, keys(*rows), add=adds(*(f for f in (q.add, add) if f)), loop=q.loop, fx=q.fx, path=q.path, still=q.still, course=q.course, story=q.story, **kw)
    c.ch = {**{k: v for k, v in q.ch.items() if k not in c.ch}, **c.ch}
    C[name] = c
    return c


def bob(t, p):
    """Breathing, the sword goes with its breast."""
    b = 0.5 - 0.5 * math.cos(TAU * t / 3.0)
    p['sy'] += 1.4 * b
    p['uz'] -= 0.05 * b


def jog(t, p):
    """Walking, the point dips a little after each foot lands."""
    w = math.cos(2 * TAU * (t / V.CYCLE - 0.14))
    p['sy'] -= 1.6 * w
    p['uy'] -= 0.07 * w
    p['uz'] += 0.07 * w
    p['roll'] *= 0.75                                                      # it carries it with care


over('guard-rest', 'stand', G, G, add=bob)
over('guard-sit-rest', 'sit', SG, SG, add=bob)
over('march', 'walk', G, G, add=jog)
MARCH = dict(G, **{k: v for k, v in C['march'].raw(0.0).items()})
over('march-start', 'stand_to_walk', G, MARCH, K(0.10, **S((0, -2, 90), ahead(33))))
over('march-stop', 'walk_to_stand', MARCH, G, K(0.13, **S((0, -9, 92), ahead(52))), K(0.27, **S((0, -4, 87), ahead(36))))
# round: the point goes down under its chin as it comes to face us, and up again on the other side
over('guard-turn', 'turn', G, GR, K(0.10, **S((0, -8, 88), ahead(66))), K(0.20, **S((0, -4, 88), ahead(108, 0.0)), gs=1.0), K(0.30, **S((0, -2, 88), (0.0, -0.66, 0.75)), gs=0.0),
     K(0.40, **S((0, -4, 88), ahead(108, 0.0)), gs=-1.0), K(0.50, **S((0, -8, 88), ahead(62, 0.0))))
over('guard-down', 'stand_to_sit', G, SG, K(0.12, **S((0, -8, 90), ahead(52))), K(0.30, **S((-4, -2, 86), (-0.55, 0.60, 0.5))), K(0.42, **S((-4, -12, 86), (-0.88, 0.42, 0.3))))
over('guard-up', 'sit_to_stand', SG, G, K(0.12, **S((-4, -11, 87), (-0.84, 0.46, 0.40))), K(0.27, **S((-2, -9, 89), (-0.45, 0.50, 0.75))), K(0.41, **S((0, -2, 88), ahead(32))))


def clip(name, T, start, end, *rows, **kw):
    C[name] = Clip('duckling', name, T, start, end, keys(*rows), **kw)


BOW = dict(body=(30, 20, 0), h=-7.6, head=(20, 17, 0), n=0.2, f=12, u=-24, tail=(26, 0), ly=-3, eyes=0.8)
clip('sword-down', 1.10, SG, L,
     R(0.10, ly=-3, body=(30, -16, 0), h=-8.0, head=(16, 4, 0), n=0.45, f=-14, u=-12), K(0.10, sg=0.0, **S((-4, -4, 88), (-0.90, 0.40, 0.25))),
     R(0.40, 0.02, **BOW), K(0.42, sg=1.0, gl=1.0, gr=1.0, **S(*FLOOR)), R(0.50, **BOW), K(0.50, gl=1.0, gr=1.0), K(0.80, gl=0.0), K(0.86, gr=0.0),
     R(0.86, 0.02, body=(30, -18, 0), h=-7.4, head=(15, -4, 0), n=0.5, f=-16, u=-10, tail=(10, 0), eyes=1.0, ly=0), add=V.wag(0.72, 1.08, 14), story='bows, lays it down in front and lets go')
clip('sword-up', 0.90, L, SG,
     R(0.10, ly=-3, body=(30, -10, 0), h=-8.2, head=(18, 8, 0), n=0.35, f=-8, u=-16), K(0.04, gl=0.0, gr=0.0), R(0.32, 0.02, **BOW), K(0.32, gl=1.0, gr=1.0, sg=1.0), R(0.42, **BOW), K(0.42, sg=1.0, **S(*FLOOR)),
     K(0.64, sg=0.0, **S((-4, 0, 88), (-0.72, 0.62, 0.3))), R(0.68, 0.02, body=(30, -20, 0), h=-7.2, head=(14, -5, 0), n=0.55, f=-18, u=-9, tail=(6, 0), eyes=1.1, ly=0), story='bows, and up it comes again')

# drawn from its side: the near wing takes it, lifts it clear and swings it under its chin to in front, where the other wing comes to meet it
PULL, SWING, LEVEL = S((50, 16, 6), (0.10, -0.62, -0.78)), S((50, 14, 48), (0.10, -0.86, 0.50)), S((26, 0, 82), (0.05, -0.10, 1.0))
clip('sword-out', 1.0, D_, G,
     R(0.14, 0.02, body=(70, 6, 0), h=-2.6, head=(42, 10, 0), n=0.3, f=4, u=-6, tail=(22, 0)), K(0.06, gl=0.0), K(0.10, wls=0.9, wlr=128.0), K(0.24, gl=1.0, ss=1.0, wls=0.0, wlr=0.0, **S(*SIDE)),
     K(0.28, ss=0.0, **S(*SIDE)), R(0.34, 0.02, body=(78, -8, 0), h=0.6, head=(40, -2, 0), n=0.5, u=3, tail=(8, 0)), K(0.36, **PULL), K(0.45, **SWING), K(0.53, **LEVEL), K(0.40, gr=0.0), K(0.64, gr=1.0),
     R(0.64, 0.02, body=(74, -10, 0), h=2.4, head=(34, -9, 0), n=0.75, f=-4, u=6, beak=0.8, eyes=1.2, tail=(30, 0)), K(0.64, **S((4, -3, 90), ahead(66))),
     R(0.80, 0.02, body=(74, 3, 0), h=-1.8, head=(35, 3, 0), n=0.35, f=4, u=-4, beak=0.3, eyes=1.0, tail=(16, 8)), K(0.80, **S((0, -9, 89), ahead(48))), story='draws it: en garde!')
clip('sword-away', 0.95, G, D_,
     K(0.10, **S((0, -5, 88), ahead(48))), K(0.10, gr=1.0), K(0.24, **LEVEL), K(0.34, gr=0.0), K(0.33, **SWING), K(0.43, **PULL), R(0.40, 0.02, body=(78, -4, 0), h=0.4, head=(46, 6, 0), n=0.45, f=0, tail=(20, 0)),
     K(0.53, ss=0.0, **S(*SIDE)), K(0.57, ss=1.0, gl=1.0), R(0.60, 0.02, body=(71, 5, 0), h=-2.0, head=(44, 9, 0), n=0.3, f=4, u=-5, tail=(8, 10)), K(0.58, gl=1.0, wls=0.0, wlr=0.0), K(0.70, wls=0.9, wlr=128.0), K(0.80, gl=0.0), K(0.95, wls=0.0, wlr=0.0),
     R(0.78, 0.02, body=(75, -2, 0), h=0.5, head=(35, -2, 0), n=0.45, tail=(16, -6)), story='puts it back at its side')

POSES = {'guard': G, 'guard-sit': SG, 'march': MARCH, 'stand': V.STAND, 'sit': V.SIT}
CLIPS = for_kit(C, POSES, list(C), V.CLIPS['sit'].model, {})
for _n, _ends in {'guard-rest': 'guard guard', 'guard-sit-rest': 'guard-sit guard-sit', 'march': 'march march', 'march-start': 'guard march', 'march-stop': 'march guard', 'guard-turn': 'guard back:guard',
                  'guard-down': 'guard guard-sit', 'guard-up': 'guard-sit guard', 'sword-down': 'guard-sit sit', 'sword-up': 'sit guard-sit', 'sword-out': 'stand guard', 'sword-away': 'guard stand'}.items():
    CLIPS[_n].a, CLIPS[_n].b = _ends.split()
CLIPS['guard-turn'].pose = (lambda f: lambda t: dict(f(t), light=1 if t < 0.3 else -1))(CLIPS['guard-turn'].pose)      # the light changes sides while its eyes are shut
POSES['march'] = CLIPS['march'].pose(0.0)                                    # met as it is drawn, trailing parts and all
