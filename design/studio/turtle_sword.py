"""The turtle with the toy sword: the twelve clips godot/critters/sword_drawn.gd asks for (named in ottsq_sword.py). On its feet it carries it across
its mouth, as a dog does a stick; sitting, it has it in both front paws. To have its mouth free it tosses the sword on to its shell, and to have it
back it gives its house a shrug and catches it. Its own moves are under them as they are (turtle_moves.py). turtle_sprout_sword.py and
turtle_hatchling_sword.py are the same on the other two shapes.

A pose with the sword (sw) says who has it: sm, its mouth (else its paws); sg, the ground; ss, its shell, or how far it has flown on the way there.
vx vy vz: the way the blade points out of its mouth, in its head's own frame; mx: the handle's middle there. gl, gr: how far each paw is on it.
"""
import math

import numpy as np

import duckling_swordworn as W
import kit as KIT
import turtle_clips as T
import turtle_moves as V
from duckling_forms import Build, rx, ry, rz
from duckling_motion import Clip, K, for_kit
from kit import unit, v3
from turtle_model import DOWN, KINDS, REST

SPECIES, LOOKS = 'turtle', T.LOOKS
USES = ('turtle_sword', 'turtle_model', 'duckling_forms', 'duckling_swordworn')
PAWS = dict(common=(0, -4, 150), sprout=(0, -4, 150), hatchling=(0, -10, 176))                  # where they hold it, in the shell's frame
LEAN = (math.sin(math.radians(-62)), math.cos(math.radians(-62)), 0.2)
SHAPE = dict(common='turtle', sprout='turtle_sprout', hatchling='turtle_hatchling')


def lean(u):
    """The way a blade points as an angle on the page, clockwise from straight up, and how much of it is towards us."""
    return math.degrees(math.atan2(u[0], u[1])), float(u[2])


def model_of(kind, plain):
    Z, sp = KINDS[kind][0], SHAPE[kind]
    m = W.BIG[sp]

    def model(p):
        if not p.get('sw'):
            return plain(p)
        p = dict(REST, **p)
        b = Build(p['wall'])
        Rb = ry(p['yaw']) @ rx(p['pitch']) @ rz(-p['roll'])
        o = np.array([p['x'], p['y'] - DOWN * (1 - Z), p['z']], float)
        rec = plain(p).record
        c, r, R = rec['head']
        at, up = c + R @ (v3(p['mx'] - 4, -30, 59) * (r[0] / 52.0)), R @ unit(v3(p['vx'], p['vy'], p['vz']))
        q, qu = b.at(o + Rb @ (v3(PAWS[kind]) * Z)), b.A @ Rb @ unit(v3(LEAN))
        g, gu = W.grounded(sp)
        for w, x, u in ((1 - p['sm'], q, qu), (p['sg'], g, gu)):
            at, up = at * (1 - w) + x * w, unit(up * (1 - w) + u * w)
        w = p['ss']
        if w > 0:                                                              # over its head and on to its shell, end over end
            x, u = W.put_away(sp, rec['chest'][0], rec['chest'][1])
            (a0, z0), (a1, z1) = lean(up), lean(u)
            if a1 > a0:
                a1 -= 360
            a, z = math.radians(a0 + (a1 - a0) * w), z0 + (z1 - z0) * w
            go = v3(w * w, w, w)                                                 # up first, clear of its face, and then back
            out = math.copysign(58 * math.sin(math.pi * min(1.0, w / 0.45)), (R @ v3(0, 0, 1))[0])                # and out in front of its nose
            at = at * (1 - go) + x * go + v3(out, p['sa'] * 4 * w * (1 - w), 40 * math.sin(math.pi * w))
            up = v3(math.sin(a) * math.sqrt(1 - z * z), math.cos(a) * math.sqrt(1 - z * z), z)
        A = np.linalg.inv(b.A)
        h, hu = A @ (at - b.at(np.zeros(3))), A @ up
        for k, d, off in (('fl', 8, (17, -20, 5)), ('fr', -9, (6, -11, 9))):          # one closed over the handle, one behind it
            w = p['gl' if k == 'fl' else 'gr']
            if w > 0:
                f = h + hu * d * m + Rb @ (v3(off) * Z)
                to = {k + 'x': f[0] / Z, k + 'y': f[1], k + 'z': f[2] / Z, k + 'e': 1.0, k + 'p': p['pitch'] - 62.0}
                p.update({n: p[n] * (1 - w) + v * w for n, v in to.items()})
                p[k + 'y'] += 26 * math.sin(math.pi * w)                               # it steps there, it does not slide
                if k == 'fr':                                                       # off the ground the far one leaves the handle upwards, clear of the blade
                    p[k + 'y'] += 30 * p['sg'] * max(0.0, math.sin(math.pi * w)) ** 0.6 * w ** 1.5
        s = plain(p)
        if p['gr'] > 0.93:                                                     # the paw is over the handle, its arm behind the blade; on its way, all of it is behind
            s.over, s.over_front = [*s.over, 'leg-fr'], float((KIT.camera() @ at)[2]) + 3 - 95 * (1 - p['gr'])
        s.record['grip'] = (at, KIT.aim(up), 13)
        return s
    return model


# --- the poses ----------------------------------------------------------------------------------------------------------
HOLD = dict(sw=1.0, sm=1.0, sg=0.0, ss=0.0, sa=0.0, gl=0.0, gr=0.0, mx=-4.0, vx=1.0, vy=-0.13, vz=-0.05)
BITE = 0.0          # shut on the handle: open, it is a dark lump above it, and reads as a moustache
CARRY = dict(HOLD, mouth=BITE)
G = dict(V.STAND, **CARRY)
SG = dict(V.SIT, **dict(HOLD, sm=0.0, gl=1.0, gr=1.0))
GR = dict(V.STANDR, **dict(CARRY, mx=4.0, vx=-1.0))
D = dict(V.STAND, **dict(HOLD, ss=1.0))
L = dict(V.SIT, **dict(HOLD, sm=0.0, sg=1.0))


def clips():
    C = {}

    def over(name, old, start, end, *rows, **kw):
        """One of its own moves with the sword: the body's keys as they are, the sword's beside them."""
        q = V.CLIPS[old]
        c = Clip('turtle', name, q.T, start, end, list(rows), add=q.add, loop=q.loop, fx=q.fx, path=q.path, still=q.still, course=q.course, story=q.story, **kw)
        c.ch = {**{k: v for k, v in q.ch.items() if k != 'mouth'}, **{k: v for k, v in c.ch.items() if k in HOLD or k == 'mouth'}}
        C[name] = c

    def clip(name, T, start, end, *rows, **kw):
        C[name] = Clip('turtle', name, T, start, end, list(rows), **kw)

    over('guard-rest', 'stand', G, G)
    over('guard-sit-rest', 'sit', SG, SG)
    over('march', 'walk', G, G)
    march = dict(G, **C['march'].raw(0.0))
    over('march-start', 'stand_to_walk', G, march)
    over('march-stop', 'walk_to_stand', march, G)
    # facing us with its eyes shut it shifts its bite: the point comes round towards us and out at the other side
    over('guard-turn', 'turn', G, GR, K(0.80, mx=-4.0, vx=1.0, vy=-0.13, vz=-0.05), K(1.0, mx=0.0, vx=0.0, vy=-0.42, vz=0.9), K(1.20, mx=4.0, vx=-1.0, vy=-0.13, vz=-0.05))
    # it sits, then takes the sword out of its mouth with both paws
    T0 = V.CLIPS['stand_to_sit'].T
    over('guard-down', 'stand_to_sit', G, SG, K(T0 - 0.62, sm=1.0, gl=0.0, gr=0.0, mouth=BITE), K(T0 - 0.32, gl=1.0, gr=1.0, sm=1.0, mouth=BITE), K(T0 - 0.22, sm=1.0, mouth=0.8), K(T0 - 0.04, sm=0.0, mouth=0.2))
    over('guard-up', 'sit_to_stand', SG, G, K(0.06, sm=0.0, mouth=0.9), K(0.26, sm=1.0, mouth=1.0, gl=1.0, gr=1.0), K(0.38, mouth=BITE, gl=1.0, gr=1.0), K(0.58, gl=0.0, gr=0.0, sm=1.0))

    bow = dict(pitch=5.0, y=V.SIT['y'] + 3, hpitch=15.0, ny=0.0, neck=1.05)
    up = dict(pitch=-14.0, y=V.SIT['y'] + 1, hpitch=-6.0, ny=0.0, neck=1.0)
    clip('sword-down', 1.15, SG, L, K(0.12, pitch=-14.0, hpitch=-4.0, sg=0.0), K(0.44, **bow, sg=1.0, gl=1.0, gr=1.0), K(0.54, **bow, gl=1.0, gr=1.0), K(0.86, gl=0.0, gr=0.0), K(0.92, **up), story='leans out and lays it down at its door')
    clip('sword-up', 1.0, L, SG, K(0.06, gl=0.0, gr=0.0), K(0.30, **bow, gl=1.0, gr=1.0), K(0.42, **bow, sg=1.0, gl=1.0, gr=1.0), K(0.70, **up, sg=0.0), story='leans out and has it again')

    # up and over: the head ducks, flings, and looks round to see it land; the house gives a little under it
    clip('sword-away', 1.25, G, D,
         K(0.18, hpitch=16.0, neck=0.85, pitch=2.0, y=V.STAND['y'] - 5, ss=0.0, sa=85.0, mouth=0.9), K(0.30, hpitch=-20.0, neck=1.15, pitch=-3.0, y=V.STAND['y'] + 3, ss=0.06, mouth=1.3),
         K(0.40, hpitch=-26.0, hyaw=30.0, neck=1.15, mouth=1.2), K(0.68, ss=1.0, sa=85.0, hpitch=-12.0, hyaw=14.0, neck=1.1, mouth=0.7, y=V.STAND['y'] + 1), K(0.76, y=V.STAND['y'] - 6, pitch=0.0, roll=-2.0),
         K(0.92, y=V.STAND['y'] + 1.5, roll=0.6, hyaw=14.0, hpitch=-8.0, mouth=0.0), K(1.02, hyaw=16.0, hpitch=-6.0), story='tosses it over its head on to its shell')
    # a shrug, and it is in the air; the mouth is there when it comes down
    clip('sword-out', 1.2, D, G,
         K(0.20, y=V.STAND['y'] - 9, pitch=3.0, hpitch=-8.0, hyaw=22.0, neck=0.9, ss=1.0, sa=90.0), K(0.32, y=V.STAND['y'] + 9, pitch=-2.0, hpitch=-20.0, hyaw=20.0, neck=1.1, ss=0.96, mouth=0.5),
         K(0.46, y=V.STAND['y'] + 1, hpitch=-28.0, hyaw=26.0, neck=1.15, mouth=1.4), K(0.68, ss=0.0, sa=90.0, hpitch=-14.0, hyaw=32.0, mouth=1.4), K(0.74, hpitch=-2.0, mouth=0.7, y=V.STAND['y'] - 3),
         K(0.86, hpitch=8.0, neck=0.95, y=V.STAND['y'] - 4, pitch=1.0, mouth=BITE), K(1.02, hpitch=-1.0, neck=1.03, y=V.STAND['y'] + 1), story='shrugs it off its shell and catches it')
    return C, march


ENDS = {'guard-rest': 'guard guard', 'guard-sit-rest': 'guard-sit guard-sit', 'march': 'march march', 'march-start': 'guard march', 'march-stop': 'march guard', 'guard-turn': 'guard back:guard',
        'guard-down': 'guard guard-sit', 'guard-up': 'guard-sit guard', 'sword-down': 'guard-sit sit', 'sword-up': 'sit guard-sit', 'sword-out': 'stand guard', 'sword-away': 'guard stand'}
C, MARCH = clips()
POSES = {'guard': G, 'guard-sit': SG, 'march': MARCH, 'stand': V.STAND, 'sit': V.SIT}
CLIPS = for_kit(C, POSES, list(C), V.CLIPS['sit'].model, {})
for _n, _e in ENDS.items():
    CLIPS[_n].a, CLIPS[_n].b = _e.split()
CLIPS['guard-turn'].pose = (lambda f: lambda t: dict(f(t), light=T._light(t)))(CLIPS['guard-turn'].pose)
POSES['march'] = CLIPS['march'].pose(0.0)                                    # met as it is drawn, trailing parts and all
model = model_of('common', T.model)
