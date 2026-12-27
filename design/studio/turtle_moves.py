"""Every move the turtle makes. The pose tables are read straight out of turtle_study.md (section 3), so the study is the
animation: T('3.7') is the first table under heading 3.7, T('3.4', 1) the second. What a table cannot say (a wobble, an arc
through the air, what the pupils do) is added here on top.
"""
import functools
import math
import os
import re

import numpy as np

from duckling_forms import pose_puffs, ramp
from duckling_motion import meet, Clip, K, TAU, curve, env, go_from, hauled, smooth, stop_in
from turtle_model import DOWN, LEGS, REST

HERE = os.path.dirname(os.path.abspath(__file__))
UNIT = 1.54                                   # units of height in one per cent
COLS = {'LF': 'fl', 'RF': 'fr', 'LH': 'bl', 'RH': 'br'}
TAIL = {'in': (0, 0, 0), 'up': (1, 38, 0), 'straight up': (1, 62, 0), 'quivers': (1, 60, 6), 'left': (1, 8, 38), 'right': (1, 8, -38), 'flung left': (1, 25, 55),
        'flung right': (1, 25, -55), 'flung out': (1, 45, 0), 'stiff': (1, 14, 0), 'limp': (1, -12, 16), 'down': (1, -10, 0), 'droops': (1, -12, 0), 'flick': (1, 30, 26),
        'wags': (1, 22, 22), 'trapped': (0.5, 0, 0), 'tucked': (0.4, 0, 0), 'behind': (0.9, 0, 8), 'twitch': (1, 0, -10)}
EYES = {'open': 1.0, 'half': 0.5, 'shut': 0.0, 'wide': 1.25, 'arcs': 0.0}


def tables():
    """The study's tables as text. The drawing host is sent only .py files, so they are kept in turtle_tables.py too, rewritten
    here whenever the study has changed."""
    study, copy = (os.path.join(HERE, f) for f in ('turtle_study.md', 'turtle_tables.py'))
    if os.path.exists(study):
        rows = [ln.rstrip() for ln in open(study, encoding='utf8') if ln.startswith(('#', '|')) or not ln.strip()]
        text = '"""Written by turtle_moves.py from turtle_study.md: change it there."""\nTEXT = """\\\n' + '\n'.join(rows).replace('\\', '\\\\') + '\n"""\n'
        if not os.path.exists(copy) or open(copy, encoding='utf8').read() != text:
            open(copy, 'w', encoding='utf8').write(text)
    from turtle_tables import TEXT
    return TEXT


TEXT = tables()


def sections():
    out, name = {}, None
    for ln in TEXT.splitlines():
        m = re.match(r'### (3\.\d+)', ln)
        if m:
            name = m.group(1)
            out[name] = []
            new = True
        elif ln.startswith('#'):
            name = None
        elif name and ln.startswith('|'):
            c = [x.strip() for x in ln.strip().strip('|').split('|')]
            if new:
                out[name].append([c])
                new = False
            elif not set(ln.strip()) <= set('|- '):
                out[name][-1].append(c)
        else:
            new = True
    return out


STUDY = sections()


@functools.lru_cache(maxsize=None)
def num(s, d=0.0):
    m = re.search(r'-?\d+(\.\d+)?', s)
    return float(m.group()) if m else d


@functools.lru_cache(maxsize=None)
def leg(cell):
    """(kind, out, forward, outward, lifted, door)"""
    g = lambda k: (lambda m: float(m.group(1)) if m else 0.0)(re.search(r'\b' + k + r'(\d+)', cell))
    e = re.match(r'E([\d.]+)', cell)
    lift = re.match(r'L(\d+)', cell)
    return ('E' if e else 'L' if lift else 'P', float(e.group(1)) if e else 1.0, g('f') - g('b'), g('o'), float(lift.group(1)) if lift else 0.0, 1.0 if 'door' in cell else 0.0)


def row(head, cells):
    r = dict(zip(head, cells))
    v = dict(yaw=num(r['yaw']), pitch=num(r['P']), roll=num(r['R']), neck=num(r['N']))
    if 'air' not in r['H']:
        v['y'] = DOWN + (22 + num(r['H'])) * UNIT
    v['hyaw'], v['hpitch'], v['hroll'] = (float(x) for x in r['Head'].split('/'))
    e = r['Eyes']
    base = next((k for k in EYES if k in e), 'open')
    v['eyel'] = v['eyer'] = EYES[base]
    if 'left' in e:
        v['eyer'] = 0.0
    if 'right' in e:
        v['eyel'] = 0.0
    v['happy'] = 1.0 if 'arcs' in e else 0.0
    v['mouth'] = num(r.get('Mouth', '0'))
    v['tl'], v['tp'], v['tw'] = TAIL.get(r['Tail'], (1, 0, 0))
    return num(r.get('t', '0')), v, {COLS[c]: leg(r[c]) for c in COLS}


def place(k, yaw, f, o):
    """Where a foot is on the page's floor for a body turned by yaw."""
    sx, sz = next((a, b) for n, a, b in LEGS if n == k)
    x, z = sx * (66 + o), sz * 60 + f
    a = math.radians(-yaw)
    return math.cos(a) * x + math.sin(a) * z, -math.sin(a) * x + math.cos(a) * z


def feet(v, legs):
    for k, (kind, out, f, o, up, door) in legs.items():
        x, z = place(k, v['yaw'], f, o)
        v.update({k + 'e': out, k + 'x': x, k + 'z': z, k + 'y': up, k + 'p': 14.0 if up else -40.0 if kind == 'E' and out > 0.55 and k[0] == 'b' else 0.0, k + 'd': door})
    return v


def T(sec, i=0):
    t = STUDY[sec][i]
    return [row(t[0], c) for c in t[1:]]


def pose(name):
    t = next(t for t in STUDY['3.1'] + STUDY['3.23'] if t[0][0] == 'Pose' and any(name in r[0] for r in t[1:]))
    r = next(r for r in t[1:] if name in r[0])
    _, v, legs = row(t[0], r)
    return dict(REST, **feet(v, legs))


STAND, SIT, NAP, TUCK, LOW, PERCH = (pose(n) for n in ('STAND', 'SIT', 'NAP', 'TUCK', 'DOWN', 'PERCH'))
TUCK['smile'] = 0.0
LEGCH = 'exzypd'


def keys(rows, lag=0.05, t0=0.0, speed=1.0, first=True):
    """Rows to keys. A planted foot stays where it is on the floor though the body turns or leans; where it has to be somewhere
    else by the next row and no row lifts it, it takes a small quick step. The tail comes last."""
    out, at = [], {}
    prev = None
    for n, (t, v, legs) in enumerate(rows):
        t = t0 + t / speed
        w = feet(dict(v), legs)
        for k in legs:
            kind, _, f, o, up, _ = legs[k]
            here = (w[k + 'x'], w[k + 'z'])
            if prev and kind == 'P' and prev[2][k][0] == 'P' and prev[2][k][2:4] == (f, o) and n < len(rows) - 1:
                here = at[k]                                       # not moved: it stands where it stood
            elif prev and kind == 'P' and prev[2][k][0] == 'P' and math.dist(here, at[k]) > 5:
                d = min(0.16, t - prev[0])
                out += [K(t - d, **{k + 'x': at[k][0], k + 'z': at[k][1], k + 'y': 0.0}), K(t - d / 2, **{k + 'y': 9.0})]
            at[k] = here
            w[k + 'x'], w[k + 'z'] = here
        late = {c: w.pop(c) for c in ('tl', 'tp', 'tw')}
        if first or n:
            out += [K(t, **w), K(min(t + 1.6 * lag, t0 + rows[-1][0] / speed) if n else t, **late)]
        prev = (t, v, legs)
    return out


C = {}


def clip(name, T_, start, end=None, ks=(), **kw):
    C[name] = Clip('turtle', name, T_, start, end, ks, **kw)
    return C[name]


def table(name, sec, i=0, start=None, end=None, story='', add=None, fx=None, extra=(), rows=None, **kw):
    r = rows or T(sec, i)
    return clip(name, r[-1][0], start or SIT, end or start or SIT, keys(r, **kw) + list(extra), story=story, add=add, fx=fx)


def adds(*fs):
    def add(t, p):
        for f in fs:
            f(t, p)
    return add


def blink(*at, slow=1.0):
    def add(t, p):
        for a in at:
            k = abs(t - a) / slow
            if k < 0.10:
                e = 0.0 if k < 0.05 else 0.45
                p['eyel'], p['eyer'] = min(p['eyel'], e), min(p['eyer'], e)
    return add


def rock(at, amp=4.0, swing=0.21, side=0.0, hop=0.0):
    """After a thud the rigid shell rocks on its belly, 4, -2, 1 degrees; dropped, it bounces once first and rocks side to side."""
    def add(t, p):
        up = (t - at) / 0.17
        if hop and 0 < up < 1:
            p['y'] += hop * 4 * up * (1 - up)
        u = (t - at - (0.17 if hop else 0)) / swing
        if 0 < u < 4:
            p['pitch'] += amp * 0.5 ** u * math.sin(math.pi * u)
            w = side * 0.55 ** u * math.sin(math.pi * u)
            p['roll'] += w
            p['y'] += 70 * abs(math.sin(math.radians(w)))                 # on its edge, not through the floor
    return add


def wag(a, b, amp=30, hz=3.0):
    def add(t, p):
        p['tw'] += amp * math.sin(TAU * hz * (t - a)) * env(t, a, b, 0.1, 0.25)
    return add


def puffs(*at):
    """Breath out of the doorway, or dust: (time, across, up) and two little clouds go off to the sides."""
    return lambda t, p: pose_puffs(at, t, (p['x'], p['z']))


# --- rests ----------------------------------------------------------------------------------------------------------
def breath(period, n=0.03, up=5):
    def add(t, p):
        b = 0.5 - 0.5 * math.cos(TAU * t / period)
        p['neck'] += n * b
        p['ny'] += up * b
    return add


clip('stand', 3.4, STAND, loop=True, still=8, add=breath(3.4), story='stands')
clip('sit', 3.4, SIT, loop=True, still=8, add=breath(3.4), story='sits like a toddler')
clip('nap', 4.6, NAP, loop=True, still=8, add=breath(4.6, 0.02, 9), story='asleep, cheek on the floor')
clip('perch', 3.4, PERCH, loop=True, still=8, add=breath(3.4), story='a limpet with a face')

# --- joins and the turn -----------------------------------------------------------------------------------------------
table('stand_to_sit', '3.3', start=STAND, end=SIT, story='looks over its shoulder, shuffles its house round after its head, sits')
# sit to stand, from the words under the table
_up = [T('3.3')[-1], (0.22, *T('3.3')[5][1:]), (0.42, *T('3.3')[4][1:])] + [(1.35 - 0.95 * r[0] / 0.83, *r[1:]) for r in reversed(T('3.3')[:5])]
_up[0] = (0.0,) + _up[0][1:]
_up[1] = (0.20, dict(_up[1][1], pitch=6.0, y=DOWN + 10 * UNIT, eyel=1.0, eyer=1.0, hpitch=6.0), _up[1][2])
_up[2] = (0.44, dict(_up[2][1], y=DOWN + 24 * UNIT), _up[2][2])
_up = _up[:3] + [r for r in _up[3:] if r[0] > 0.45]
for _i, _y in ((3, 24), (4, 31), (5, 34)):
    if _i < len(_up):
        _up[_i][1]['hyaw'] = float(_y)
clip('sit_to_stand', _up[-1][0], SIT, STAND, keys(_up), story='heaves up, then shuffles round after its head')
FACE = pose('STAND')
_t = T('3.3')[:5]
_mir = lambda v: {**v, 'yaw': -v['yaw'], 'roll': -v['roll'], 'hyaw': -v['hyaw'], 'hroll': -v['hroll'], 'tw': -v['tw']}
_sw = lambda g: {'fl': g['fr'], 'fr': g['fl'], 'bl': g['br'], 'br': g['bl']}
_back = [(2.0 - r[0], _mir(r[1]), _sw(r[2])) for r in reversed(_t)]
for _r, _y in zip(_back, (-12, -24, -31, -34, -34)):
    _r[1]['hyaw'] = float(_y)
_mid = (1.0, dict(_t[4][1], yaw=0.0, hyaw=-14.0, eyel=0.0, eyer=0.0), {**_t[4][2], 'fl': ('L', 1, 10, 8, 9, 0), 'br': ('L', 1, 0, 0, 7, 0)})
STANDR = dict(REST, **feet(dict(_back[-1][1]), _back[-1][2]))


def shuffled(t, p):
    """Its feet, in the turn: one crossed pair and then the other, four short steps each, and dead still in between."""
    yaw = lambda q: _way.raw(q)['yaw']
    for k, t0 in (('fr', 0.20), ('bl', 0.22), ('fl', 0.40), ('br', 0.42)):
        lifts = [t0 + 0.40 * i for i in range(4)]
        spot = lambda i: place(k, 90 if i < 0 else -90 if i == 3 else yaw(lifts[i] + 0.30), 0, 0)      # each lands where it will be under the house half way through its stand
        i = sum(t >= q for q in lifts) - 1
        u = 1.0 if i < 0 else min(1.0, (t - lifts[i]) / 0.19)
        (x0, z0), (x1, z1), e = spot(i - 1), spot(i), smooth(u)
        up = math.sin(math.pi * u)
        p.update({k + 'x': x0 + (x1 - x0) * e, k + 'z': z0 + (z1 - z0) * e, k + 'y': 13 * up, k + 'p': 14 * up})


_way = clip('turn', 2.0, STAND, STANDR, keys(_t + [_mid] + _back))
clip('turn', 2.0, STAND, STANDR, keys(_t + [_mid] + _back) + [K(q, eyel=e, eyer=e) for q, e in ((0.92, 1.0), (0.97, 0.0), (1.03, 0.0), (1.08, 1.0))], add=shuffled, story='turns its house round after its head')

# --- the walk ------------------------------------------------------------------------------------------------------------
GO = np.full(12, 3.0)                          # as steady as the ground under it: a surge in the stance is a skate
GONE = np.concatenate([[0], np.cumsum(np.concatenate([GO, GO]))])
CYCLE = 1.1
AIRT = {'fr': (4.2, 10.0), 'bl': (6.2, 12.0), 'fl': (16.2, 22.0), 'br': (18.2, 24.0)}


def gone(f):
    n = math.floor(f / 24)
    return 72 * n + float(np.interp(f - 24 * n, np.arange(25), GONE))


def walk_pose(ph, yaw, head, sway=1.0):
    f = (ph % 1.0) * 24
    half = STUDY['3.2'][0][1:]
    pts = []
    for h in (0, 1):
        for c in half[:-1] if h == 0 else half[:-1]:
            sg = 1 if h == 0 else -1
            pts.append((num(c[0]) + 12 * h, sg * (num(c[1]) - 90), num(c[2]), sg * num(c[3]), num(c[4]), num(c[5]), float(c[6].split('/')[1])))
    pts = [(p[0] - 24, *p[1:]) for p in pts[-2:]] + pts + [(p[0] + 24, *p[1:]) for p in pts[:2]]
    a = np.array(pts)
    g = [float(curve(a[:, 0], a[:, j], f)) for j in range(1, 7)]
    dip = lambda q: math.cos(TAU * (q - 12.5) / 12)                 # the house is the steadiest thing on the page: one slow swell, lowest just after each front foot lands
    v = dict(yaw=yaw + g[0] * 0.6, pitch=0.3 + 0.9 * dip(f), roll=2.0 * math.cos(TAU * (f - 6) / 24) * sway, y=DOWN + (21.5 - 0.9 * dip(f)) * UNIT, neck=g[4], hyaw=head, hpitch=-1.0 * dip(f - 3), hroll=0.0, tw=-26 * math.sin(TAU * (f - 1.5) / 24), tp=4.0, tl=1.0)
    if abs(head) > 150:                                              # from behind, a head that bobs over the dome is a flicker, so it goes low
        v['neck'], v['hpitch'] = v['neck'] - 0.25, v['hpitch'] + 8
    for k, (up, dn) in AIRT.items():
        ff = f if f >= dn - 24 + 0 else f
        u = ((f - up) % 24) / (dn - up)
        if u < 1:                                                    # in the air: rises fast, hangs, stamps
            a0 = 28 - (gone(up + 24) - gone(dn))
            e = smooth(u)
            rel = a0 * (1 - e) + 28 * e
            lift = 13 * min(1, u / 0.35) ** 0.7 * (1 - max(0, (u - 0.72) / 0.28) ** 2.2)
            toe = 26 * math.sin(math.pi * min(1, u * 1.25)) * (1 - u)
        else:
            rel = 28 - (gone(f + (24 if f < dn else 0)) - gone(dn))
            lift, toe = 0.0, 0.0
        x, z = place(k, yaw, rel, 0)
        v.update({k + 'x': x, k + 'z': z, k + 'y': lift, k + 'p': toe, k + 'e': 1.0, k + 'd': 0.0})
    return v


def walker(yaw, head, sway=1.0):
    return lambda t, p: p.update(walk_pose(t / CYCLE, yaw, head, sway))


for _n, _v in {'walk': (90, 34), 'walk_towards': (0, 0, 1.4), 'walk_away': (180, 180, 1.4), 'walk_34': (45, 32), 'walk_34_away': (135, 97)}.items():
    clip(_n, CYCLE, STAND, loop=True, add=walker(*_v), course=_v[0], path=72 / CYCLE, story='hauls itself along, one foot at a time')
WALK0 = dict(STAND, **walk_pose(0, 90, 34))
_w = lambda *n: {k: WALK0[k + 'x'] - STAND[k + 'x'] for k in n}
clip('stand_to_walk', 0.5, STAND, WALK0, [K(0.16, neck=1.15, hpitch=-4), K(0.28, roll=4, neck=1.1)] + [q for j, k in enumerate(('fr', 'bl', 'fl', 'br')) for q in
     (K(0.10 + 0.07 * j, **{k + 'y': 0, k + 'x': STAND[k + 'x'], k + 'z': STAND[k + 'z']}), K(0.18 + 0.07 * j, **{k + 'y': 9}), K(0.26 + 0.07 * j, **{k + 'y': 0, k + 'x': WALK0[k + 'x'], k + 'z': WALK0[k + 'z']}))], path=go_from(0.5, 72 / CYCLE), story='decides, leans, goes')
clip('walk_to_stand', 0.5, WALK0, STAND, [K(0.14, pitch=1.6, hpitch=1.5), K(0.32, pitch=0.3)] + [q for j, k in enumerate(('bl', 'fr', 'br', 'fl')) for q in
     (K(0.04 + 0.08 * j, **{k + 'y': 0, k + 'x': WALK0[k + 'x'], k + 'z': WALK0[k + 'z']}), K(0.12 + 0.08 * j, **{k + 'y': 8}), K(0.20 + 0.08 * j, **{k + 'y': 0, k + 'x': STAND[k + 'x'], k + 'z': STAND[k + 'z']}))], path=stop_in(0.5, 72 / CYCLE), story='steps up level and rocks to a stop')

def fright(a, b):
    """No smile, eyes as big as they go while they are open, screwed up when they are not."""
    def add(t, p):
        if a <= t < b:
            p['smile'], p['fear'] = 0.0, 1.0
            for e in ('eyel', 'eyer'):
                p[e] = 1.45 if p[e] > 1.05 else p[e]
    return add


def door(t, p):
    p['sill'] = 1.0


def sober(until):
    """It has had a fright: no smile until it is out and has looked about."""
    return lambda t, p: p.update(smile=ramp(t, until, until + 0.15) if t < until + 0.15 else p['smile'])


def paws_in(t, p):
    """The house comes down on its paws: they are in under it before it lands, or for a picture they stand outside the rim."""
    k = float(ramp(p['y'], 15.0, 21.0)) if p['neck'] < 0.6 else 1.0
    p['fle'], p['fre'] = p['fle'] * k, p['fre'] * k


# --- the signature ---------------------------------------------------------------------------------------------------------
table('tuck_in', '3.4', 0, SIT, TUCK, story='freezes; then the house slams shut', add=adds(rock(0.58), fright(0.05, 0.9), paws_in, lambda t, p: p.update({k: smooth((t - 0.53) / 0.17) for k in ('fld', 'frd')})), fx=puffs((0.58, 14, 90)))
clip('tucked', 1.0, TUCK, loop=True, still=2, story='shut, holding its breath')


def look(*at):
    """Pupils: (from, to, x, y)."""
    def add(t, p):
        for a, b, x, y in at:
            k = env(t, a, b, 0.05, 0.05)
            p['lx'] += x * k
            p['ly'] += y * k
    return add


def sniffs(a, b, amp=0.04, hz=4.0):
    def add(t, p):
        p['neck'] += amp * math.sin(TAU * hz * (t - a)) * env(t, a, b, 0.05, 0.05)
    return add


_A = T('3.4', 1)
table('peek_slow', '3.4', 1, TUCK, SIT, add=adds(door, look((0.42, 0.66, -4, 0), (0.70, 0.96, 4, 0), (2.22, 2.5, -4, 0)), sniffs(1.45, 1.8), blink(3.06), sober(3.2)), story='the lid lifts, two eyes in the dark, and bit by bit it comes out')


def one_eye(t, p):
    """It draws its arms aside and puts an eye to the gap."""
    k = env(t, 0.06, 1.12, 0.22, 0.16)
    p['neck'] += 0.05 * k
    p['fld'], p['frd'] = p['fld'] * (1 - k), p['frd'] * (1 - k)


_B = [r for r in T('3.4', 2) if r[0] < 1.9] + [(t, *_A[i][1:]) for t, i in ((2.05, 1), (2.13, 2), (2.55, 3), (2.92, 4))] + [(r[0] + 1.12, *r[1:]) for r in _A if r[0] >= 1.8]
clip('peek_eye', _B[-1][0], TUCK, SIT, keys(_B), add=adds(door, one_eye, look((0.45, 0.6, -4, 0), (0.62, 0.76, 0, 4)), blink(4.18), sober(4.3), rock(1.08, 2)), fx=puffs((1.08, 6, 70)), story='one big eye at the gap; shut again; a second look')
_in = T('3.4', 0)
_bold = dict(_A[8][1], hyaw=10.0, neck=0.9)
_seen = dict(_bold, eyel=1.45, eyer=1.45, neck=0.98, hpitch=-8.0, smile=0.0, fear=1.0, mouth=0.15)
_C = [(0.0, *_A[0][1:]), (0.22, *_A[1][1:]), (0.29, *_A[2][1:]), (0.62, *_A[3][1:]), (0.88, *_A[4][1:]), (1.0, *_A[4][1:]), (1.22, _bold, _A[8][2]), (1.55, _bold, _A[8][2]),      # out it comes, far too bold
      (1.64, _seen, _A[8][2]), (1.93, _seen, _A[8][2]), (2.05, _in[4][1], _in[4][2]), (2.20, *_A[0][1:]), (2.7, *_A[0][1:]), (2.95, *_A[1][1:]), (3.02, *_A[2][1:]), (3.4, *_A[3][1:]), (3.75, *_A[4][1:])] + [(r[0] + 2.12, *r[1:]) for r in _A if r[0] >= 1.8]
_C = [(q, dict(v, smile=1.0 if 1.1 < q < 1.6 or q > 5.0 else 0.0, fear=1.0 if 1.6 < q < 2.7 else 0.0), f) for q, v, f in _C]
clip('peek_false', _C[-1][0], TUCK, SIT, keys(_C), add=adds(door, rock(2.05, 3), fright(1.9, 2.75), lambda t, p: paws_in(t, p) if 1.9 < t < 2.4 else None, sniffs(3.7, 3.95), blink(5.18)), fx=puffs((2.05, 14, 90)), story='comes out too bold, sees you, slams shut, tries again')

# --- the rest, straight from their tables ---------------------------------------------------------------------------------------
table('sit_to_nap', '3.5', 0, SIT, NAP, fx=puffs((1.1, 6, 95)), story='nods, catches itself, lets itself down, and its chin finds the floor')
table('nap_to_sit', '3.5', 1, NAP, SIT, add=blink(2.36), story='first one eye, then the other, then the rest of it')


def tremble(a, b, amp=0.012):
    def add(t, p):
        s = math.sin(TAU * 11 * t) * env(t, a, b, 0.1, 0.1)
        p['neck'] += amp * s
        p['pitch'] += 0.4 * s
    return add


def choo(at):
    """One small cloud off the end of its nose, forward and down."""
    def fx(t, p):
        u = (t - at) / 0.42
        if not 0 < u < 1:
            return ()
        k = 1 - (1 - u) ** 2
        return tuple((-22 - (34 + 26 * k) * f, 62 - 46 * k + d, 150 + 30 * k, max(0.8, q * math.sin(math.pi * min(1, u * 0.85 + 0.12)))) for f, d, q in ((1, 0, 11), (0.72, 9, 7)))
    return fx


table('stretch', '3.6', start=STAND, add=tremble(1.4, 2.3), story='the longest stretch such a short animal can manage')
table('yawn', '3.7', add=tremble(1.0, 1.5, 0.008), story='a yawn far too big for it')
table('listen', '3.9', story='did you hear that?')
table('sneeze', '3.10', fx=choo(0.9), add=adds(blink(1.55), sober(1.75), lambda t, p: p.update(mouth=max(p['mouth'], 0.22 * env(t, 1.02, 1.6, 0.05, 0.15)))), story='a tiny sneeze that shoots its own head into its shell')
table('shake_off', '3.11', add=look((1.35, 1.6, 0, 4)), story='shakes like a dog, and the house wobbles on after it')
_L = [(0.0, SIT, 5, 0, 1.0, 0), (0.25, SIT, 5, 0, 1.0, 0), (0.95, SIT, -42, -4, 1.12, -3), (1.6, SIT, -42, -4, 1.12, -3), (2.5, SIT, 42, -4, 1.12, 3), (3.2, SIT, 42, -4, 1.12, 3), (3.85, SIT, 3, -3, 1.05, 0), (4.1, SIT, 5, 0, 1.0, 0)]
clip('sit_and_look', 4.1, SIT, None, [K(t, hyaw=y, hpitch=p, neck=n, roll=r) for t, _, y, p, n, r in _L], add=adds(look((0.05, 0.9, 5, 0), (1.5, 2.4, -5, 0)), blink(1.55, 3.3)), story='looks one way, thinks, looks the other')
for _n, _y, _p in (('look_ahead', 44, -4), ('look_behind', -42, -4), ('look_up', 20, -26), ('look_down', 12, 20)):
    clip(_n, 2.4, SIT, None, [K(0.25, hyaw=5), K(0.95, hyaw=_y, hpitch=_p, neck=1.12, roll=3 if _y > 0 else -3), K(1.8, hyaw=_y, hpitch=_p, neck=1.12, roll=3 if _y > 0 else -3)],
         add=adds(look((0.02, 0.9, -5 if _y > 0 else 5, 0)), blink(1.6, slow=1.8)), story='its head comes round after you, slowly')
_tk = T('3.12')
table('tickle_in', '3.12', rows=_tk[:3], start=SIT, end=dict(REST, **feet(dict(_tk[2][1]), _tk[2][2])), story='oh!')
TICK = C['tickle_in'].end


def hips(k=1.0):
    def add(t, p):
        a = TAU * t / 0.4167
        e = k(t) if callable(k) else k
        s, c = math.sin(a), math.cos(2 * a)
        p['yaw'] += 12 * s * e
        p['roll'] += 8 * s * e
        p['y'] += 2.6 * c * e
        p['neck'] += 0.05 * c * e
        p['hroll'] += 9 * s * e
        p['tw'] += 50 * s * e
        p['mouth'] += 0.15 * c * e
        for kk, o in (('br', 0), ('bl', math.pi)):
            p[kk + 'y'] += 6 * max(0, math.sin(a + o)) * e
    return add


clip('tickle', 0.4167, TICK, loop=True, add=hips(), story='you found the spot: its back end takes over')
clip('tickle_out', 1.5, TICK, SIT, keys([(0.0, _tk[2][1], _tk[2][2]), (0.75, dict(_tk[2][1], happy=0.0, eyel=0.0, eyer=0.0, mouth=0.1), _tk[2][2]), (0.92, dict(_tk[2][1], happy=0.0, eyel=1.0, eyer=0.0, mouth=0.0, hyaw=10.0, hpitch=-6.0), _tk[2][2]), (1.15, dict(T('3.3')[5][1], yaw=20.0), T('3.3')[5][2]), (1.5, *T('3.3')[-1][1:])]),
     add=hips(lambda t: 0.6 * max(0, 1 - t / 0.55)), story='hopes for more, opens one eye, sits')
def waving(t, p):
    """One paw up beside its cheek, flat to you, and twice from side to side."""
    k = env(t, 0.56, 1.58, 0.2, 0.2)
    if k:
        was = {c: p['fl' + c] for c in 'xzyp'}
        s = math.sin(TAU * 2.4 * (t - 0.72)) * env(t, 0.72, 1.45, 0.08, 0.1)
        free(p, 'fl', 10, 50 + 15 * s, p['y'] + 42 - 6 * abs(s), -34)
        for c in 'xzyp':
            p['fl' + c] = was[c] * (1 - k) + p['fl' + c] * k


table('hello', '3.13', add=adds(wag(0.5, 1.7), waving), story='it knows you: up it comes, as tall as it goes')
_d = [(t, dict(v, yaw=18.5), g) for t, v, g in T('3.14')]              # its feet stay under it: the shell rocks, it does not turn
GROOVE = dict(REST, **feet(dict(_d[0][1]), _d[0][2]))


def poses(rows, T_, hold=0.10, early=0.04):
    """A beat is reached a little early and held: a dance is poses, not waving."""
    out = []
    for t, v, g in rows:
        for q in (t - early, t - early + hold):
            if 0 < q < T_:
                out.append((q, v, g))
    return [rows[0]] + out + [rows[-1]]


clip('dance', 1.0, GROOVE, None, keys(poses(_d, 1.0), lag=0.0), loop=True, story='its head goes in and out on the beat')
clip('dance_in', 0.45, SIT, GROOVE, keys([(0.0, *T('3.3')[-1][1:]), (0.2, dict(_d[1][1], neck=0.8), _d[0][2]), (0.45, *_d[0][1:])]), story='up on its feet')
clip('dance_out', 0.7, GROOVE, SIT, keys([_d[0], (0.25, *T('3.3')[5][1:]), (0.42, *T('3.3')[6][1:]), (0.7, *T('3.3')[-1][1:])]), story='plonk')

# in the air, under the pointer, on a wall: the feet are free, so they are placed by hand


def free(p, k, f, o, y, pitch=0.0, e=1.0):
    x, z = place(k, p['yaw'], f, o)
    p.update({k + 'x': x, k + 'z': z, k + 'y': y, k + 'p': pitch, k + 'e': e, k + 'd': 0.0})


def paddling(t, p):
    w = t / 1.6667
    for k, o in (('fr', 0.42), ('bl', 0.50), ('fl', 0.92), ('br', 0.0)):
        u = (w + o) % 1.0
        s = math.cos(TAU * u)
        free(p, k, 28 * s, -4, p['y'] - 36 + 14 * max(0, -math.sin(TAU * u)), 16 - 24 * s)
    p['roll'] += 2.5 * math.sin(TAU * w)
    p['tw'] += 14 * math.sin(TAU * w - 1)


HELD = dict(REST, yaw=25.0, y=84.0, pitch=-10.0, neck=1.1, hyaw=18.0, tp=-20.0)
paddling(0.0, HELD)
HELD['tw'], HELD['roll'] = 0.0, 0.0
clip('held', 1.6667, HELD, loop=True, add=paddling, story="lifted, its legs just carry on walking; it hasn't noticed")
clip('pick_up', 0.4, SIT, HELD, [K(0.1, neck=0.6, eyel=1.25, eyer=1.25, hpitch=6, y=52, pitch=-10), K(0.26, y=88, eyel=1.25, eyer=1.25)], story='hoisted')
clip('look_down', 2.0, HELD, None, [K(0.3, hpitch=0), K(0.7, hpitch=34, neck=1.3, eyel=1.25, eyer=1.25), K(1.15, hpitch=34, neck=1.3, eyel=1.25, eyer=1.25), K(1.5, hpitch=-16, hyaw=6, neck=1.1, eyel=1.2, eyer=1.2), K(1.8, hpitch=-16, hyaw=6)], add=blink(1.62), story='notices. looks at the floor, then at you')
SPIN = dict(TUCK, eyel=1.0, eyer=1.0, neck=0.12, fld=0.0, frd=0.0, fle=0.0, fre=0.0)
clip('thrown', 1.0, SPIN, loop=True, add=lambda t, p: p.update(yaw=p['yaw'] + 360 * t, hyaw=p['hyaw'] + 360 * t, roll=4.0), story='away it goes, flat on its belly like a curling stone')
_dz = T('3.20')
DIZ = dict(REST, **feet(dict(_dz[0][1]), _dz[0][2]), stars=1.0)
_out = [(0.0, *_in[7][1:]), (0.35, dict(_in[7][1], y=DOWN + 6 * UNIT), {**_in[7][2], 'fl': ('E', 0.9, 14, 16, 0, 0)}), (0.5, dict(_in[7][1], roll=-4.0, y=DOWN + 9 * UNIT), {**_in[7][2], 'fl': ('P', 1, 14, 16, 0, 0), 'br': ('P', 1, 0, 14, 0, 0)}),
        (0.75, dict(_in[7][1], y=DOWN + 15 * UNIT), {'fl': ('P', 1, 14, 16, 0, 0), 'br': ('P', 1, 0, 14, 0, 0), 'fr': ('P', 1, 14, 16, 0, 0), 'bl': ('P', 1, 0, 14, 0, 0)}), (1.2, _dz[0][1], _dz[0][2])]
SLOWS = 1.4                                                             # it spins on, slower and slower, before it lies still


def spun(t):
    """How far round it has gone: as fast as it was thrown, then steadily slower."""
    full = 360.0 * (t if t < 0.6 else 1.0 if t > SLOWS else 0.6 + (t - 0.6) - (t - 0.6) ** 2 / (2 * (SLOWS - 0.6)))
    return full % 360 / max(0.05, smooth(t / 0.06))                      # a clip lets go of what is added as it starts; this is not to be let go of


_spin = {k: SPIN[k] for k in _in[7][1]}
_out = [(0.0, dict(_spin, roll=4.0), _in[7][2]), (SLOWS - 0.3, dict(_spin, roll=3.0), _in[7][2]), (SLOWS, dict(_spin, eyel=0.0, eyer=0.0), _in[7][2]), (SLOWS + 0.1, dict(_spin, eyel=0.0, eyer=0.0), _in[7][2])] + [(q + SLOWS, *z) for q, *z in _out[1:]]
def skips(t, p):
    """It comes down hard: one bounce, a little one after it, and it goes on spinning through both."""
    for a, w, h in ((0.0, 0.24, 30.0), (0.24, 0.13, 9.0)):
        u = (t - a) / w
        if 0 < u < 1:
            p['y'] += h * 4 * u * (1 - u)


clip('slide_stop', 1.2 + SLOWS, dict(SPIN, roll=4.0), DIZ, [(q, {k: v for k, v in kv.items() if k not in ('fld', 'frd')}) for q, kv in keys(_out)],
     add=adds(rock(SLOWS - 0.03, side=4.0), skips, lambda t, p: p.update(yaw=p['yaw'] + spun(t), hyaw=p['hyaw'] + spun(t), stars=smooth((t - 0.8 - SLOWS) / 0.35), starp=240 * (t - 1.2 - SLOWS))), fx=puffs((0.02, 6, 110)), story='rocks to a stop, puts its legs down one at a time like a table, then its head')
_r = [(r[0] + 1.0 * q, *r[1:]) for q in (0, 1) for r in (_dz if q == 0 else _dz[1:])]
clip('dizzy', 1.0, DIZ, None, keys(_dz, lag=0.0), loop=True, add=lambda t, p: p.update(lx=3 * math.cos(TAU * t), ly=3 * math.sin(TAU * t), starp=240 * t), story='the world is still going round, and its head with it')
clip('dizzy_out', 1.3, DIZ, SIT, keys([_dz[0], (0.3, dict(_dz[0][1], hpitch=0.0, eyel=1.0, eyer=1.0), _dz[0][2]), (0.55, dict(_dz[0][1], roll=9.0, hpitch=0.0, hroll=10.0, eyel=1.25, eyer=1.25), {**_dz[0][2], 'fl': ('L', 1, 14, 30, 10, 0)}), (0.8, *T('3.3')[6][1:]), (1.3, *T('3.3')[-1][1:])]), add=adds(blink(1.0, 1.15), lambda t, p: p.update(stars=1 - smooth((t - 0.2) / 0.3), starp=240 * t)), story='fine. takes one step sideways. sits')


def stroke(t, p):
    u = (t / 1.3333) % 1.0
    ang = float(curve(np.array([0, 0.09, 0.25, 0.42, 0.7, 1.0]), np.array([35, 35, 0, -40, 0, 35.0]), u))
    for k in ('fl', 'fr'):
        back = smooth((u - 0.08) / 0.40) * (1 - smooth((u - 0.52) / 0.46))    # forward and up, then down and back: it pushes the air behind it
        free(p, k, (56 if k == 'fl' else 80) - (88 if k == 'fl' else 74) * back, 30 + 4 * back, p['y'] - 30 + (0.30 if k == 'fl' else 0.5) * ang, 24 - 40 * back)      # the near one a little lower, so the two never run together
    for k, o in (('bl', 0), ('br', 0.5)):
        free(p, k, -34 + 11 * math.sin(TAU * (u - 0.25)), 4, p['y'] - 16, 55 + 9 * math.sin(TAU * (u - 0.45)))      # they trail the stroke, a quarter of a beat late
        if k == 'br':
            p['bre'] = 0.0                                               # the far one is behind the house: a speck of it came and went
    p['y'] += 6 * math.sin(TAU * (u - 0.18))
    p['pitch'] += -3 * math.sin(TAU * (u - 0.1))
    p['neck'] += 0.05 * math.cos(TAU * u)


FLY = dict(REST, yaw=62.0, y=92.0, pitch=-10.0, neck=1.28, hyaw=38.0, hpitch=-4.0, mouth=0.25, tp=20.0)
stroke(0.0, FLY)
FLY['y'], FLY['pitch'], FLY['neck'] = 92.0, -10.0, 1.28
clip('fly', 1.3333, FLY, loop=True, add=stroke, story='swims through the air like a sea turtle')
clip('take_off', 1.0, STAND, FLY, [K(0.22, y=24, neck=0.75, hpitch=8), K(0.32, y=23, neck=0.75, hpitch=8), K(0.42, y=62, neck=1.2, eyel=1.25, eyer=1.25, hpitch=-8, mouth=0.1), K(0.62, y=88)]
     + [K(q, **{k + 'y': 0.0, k + 'p': a, k + 'x': STAND[k + 'x'], k + 'z': STAND[k + 'z']}) for k in ('fl', 'fr', 'bl', 'br') for q, a in ((0.32, 0.0), (0.42, 22.0))], story='sinks, shoves off with all four, and swims')


LEAP = 0.37, 0.60, 18.7, 58.74                                          # the push: from when to when, from how high to how high


def star(t, p):
    a, b = LEAP[1], 1.18
    if LEAP[0] < t <= a:                                                 # faster and faster until its paws leave the floor
        p['y'] = LEAP[2] + (LEAP[3] - LEAP[2]) * ((t - LEAP[0]) / (a - LEAP[0])) ** 2
    if a < t < b:
        u = (t - a) / (b - a)
        z = 62 * 4 * u * (1 - u)
        v = 2 * (LEAP[3] - LEAP[2]) / (a - LEAP[0])                      # and from there only its own weight
        p['y'] = LEAP[3] + v * (t - a) - (LEAP[3] - DOWN + v * (b - a)) * u * u
        k, reach = smooth((t - 0.86) / 0.13), smooth((t - 1.00) / 0.16)      # out by its neck, and down for the floor before the shell gets there
        for n, f, o, y, q in (('fl', 14, 34, 46, -30), ('fr', 14, 34, 46, -30), ('bl', 0, 26, -20, 40), ('br', 0, 26, -20, 40)):
            x0 = {c: p[n + c] for c in 'xzype'}
            free(p, n, f, o, p['y'] + y, q)
            g = smooth((t - a) / 0.14)                                       # they fold as it leaves the ground, not all at once
            for c in 'xzyp':
                p[n + c] = x0[c] * (1 - k) + p[n + c] * k if c != 'y' else x0['y'] * (1 - g) + ((p['y'] - 12) * (1 - k) + p[n + c] * k) * g
                p[n + c] = p[n + c] * (1 - reach) + (x0[c] + (0.6 * z if c == 'y' else 0)) * reach
            p[n + 'e'] = (x0['e'] * (1 - g) + max(0.12, k) * g) * (1 - reach) + x0['e'] * reach


_cb = [(t, dict(v, neck=0.0) if t == 0.7 else v, *r) for t, v, *r in T('3.16') if t != 0.84]
_cb = sorted(_cb + [(0.86, dict(_cb[3][1], neck=0.0), *_cb[3][2:]), (1.02, dict(_cb[3][1], neck=1.4), *_cb[3][2:])], key=lambda r: r[0])      # shut over the top of the hop, long enough to be seen
_NECK = [K(t, neck=n) for t, n in ((0.57, 1.2), (0.63, 0.86), (0.67, 0.58), (0.70, 0.42), (0.735, 0.2), (0.77, 0.0), (0.84, 0.0), (0.87, 0.2), (0.90, 0.42), (0.935, 0.58), (0.97, 0.84), (1.02, 1.36))]      # in and out by the same steps, each of them seen
clip('celebrate', 2.2, SIT, None, [q for q in keys(_cb)] + _NECK, add=adds(star, rock(1.18, side=5.0, hop=18.0)), fx=puffs((1.18, 6, 110)), story='goes up as a shut shell and opens like a star')


def nods(a, b, amp=6, hz=2.0):
    return lambda t, p: p.update(hpitch=p['hpitch'] + amp * math.sin(TAU * hz * (t - a)) * env(t, a, b, 0.1, 0.1))


def rump(a, b, hz=2.4):
    return lambda t, p: (p.update(roll=p['roll'] + 5 * math.sin(TAU * hz * t) * env(t, a, b, 0.1, 0.1), tw=p['tw'] + 34 * math.sin(TAU * 2 * hz * t) * env(t, a, b, 0.1, 0.1)))


CL = 1.3333


def climbing(t, p):
    """Its own table (3.21): hangs, looks up, reaches, pats too low, hooks on, and hauls the lot up in four drawings."""
    f = (t / CL % 1.0) * 32
    half, f = int(f // 16), f % 16
    tb = [r for r in STUDY['3.21'][0][1:]]
    at = np.array([num(r[0]) for r in tb])
    g = lambda j, k=None: float(curve(at, np.array([num(r[j]) if k is None else float(r[j].split('/')[k]) for r in tb]), f))
    sg = -1 if half else 1
    p.update(pitch=g(2), roll=sg * g(3), y=DOWN + (22 + g(4)) * UNIT, neck=g(5), hyaw=g(6, 0) - 43, hpitch=g(6, 1), eyel=1.0, eyer=1.0)
    for j, c in ((7, 'fl'), (8, 'fr'), (9, 'bl'), (10, 'br')):
        k = c if not half else {'fl': 'fr', 'fr': 'fl', 'bl': 'br', 'br': 'bl'}[c]
        cells = [leg(r[j]) for r in tb]
        fw = float(curve(at, np.array([q[2] for q in cells]), f))
        up = float(curve(at, np.array([q[4] for q in cells]), f))
        if c == 'bl':
            up += 9 * env(f, 11.4, 14.8, 1.2, 1.2)
        x, z = place(k, 90, fw, 0)
        p.update({k + 'x': x, k + 'z': z, k + 'y': up, k + 'p': 0.8 * up, k + 'e': 1.0, k + 'd': 0.0})
    p['tw'] = 16 * math.sin(TAU * t / CL)


CLIMB = dict(STAND, wall=90.0)
climbing(0.0, CLIMB)
clip('climb', CL, CLIMB, loop=True, add=climbing, path=72 / CL, story='not built for this, does it anyway, one claw at a time')
C['climb'].path = hauled(C['climb'])


def slipped(t):
    """Down the wall in four drawings, a little past, and held."""
    return -44.0 * float(curve(np.array([0, 0.36, 0.52, 0.60, 0.72, 1.7]), np.array([0, 0, 1.12, 1.12, 1.0, 1.0]), t))


def losing(t, p):
    """One paw comes off first and gropes; the rest scrape after it; then it finds the wall again."""
    off = env(t, 0.12, 0.98, 0.10, 0.12)
    p['fly'] += 20 * off
    p['flx'] += (-14 + 12 * math.sin(TAU * 3.0 * t)) * off
    p['flp'] -= 20 * off
    k = env(t, 0.34, 0.66, 0.04, 0.08)
    for j, c in enumerate(('fr', 'bl', 'br')):
        p[c + 'y'] += (2 + 4 * max(0, math.sin(TAU * 9 * t + j * 2.1))) * k
        p[c + 'x'] -= (9 - 3 * j) * k                                       # dragged out behind it
    p['roll'] -= 4 * env(t, 0.14, 1.0, 0.16, 0.2)


clip('climb_slip', 1.7, CLIMB, None, [K(0.10, smile=1, mouth=0), K(0.14, neck=1.2, eyel=1.25, eyer=1.25, smile=0, mouth=0.4), K(0.34, neck=1.12, pitch=-4), K(0.52, neck=1.0, eyel=1.35, eyer=1.35, pitch=3), K(1.0, mouth=0.4), K(1.12, neck=1.0, eyel=1.35, eyer=1.35, hyaw=24, mouth=0), K(1.3, hyaw=4, hpitch=0, neck=1.0), K(1.40, smile=0), K(1.44, smile=1), K(1.5, hyaw=4, hpitch=0, neck=1.0)], add=adds(losing, blink(1.4)), story='a paw comes off, down it slides, holds; looks at you as if nothing had happened')
C['climb_slip'].path = slipped

FALL = dict(REST, yaw=20.0, y=96.0, pitch=-6.0, neck=1.25, hyaw=10.0, hpitch=8.0, eyel=1.25, eyer=1.25, mouth=0.4, tp=50.0)
for _k, _f, _o, _y in (('fl', 18, 26, 96), ('fr', 18, 26, 96), ('bl', -8, 20, 78), ('br', -8, 20, 78)):
    free(FALL, _k, _f, _o, _y, -20 if _k[0] == 'f' else 30)


def flail(t, p):
    for j, k in enumerate(('fl', 'br', 'fr', 'bl')):
        p[k + 'y'] += 12 * math.sin(TAU * t / 0.3333 + j * math.pi / 2)
    p['roll'] += 5 * math.sin(TAU * t / 0.3333)


clip('falling', 0.3333, FALL, loop=True, add=flail, story='all four feet looking for the floor')
FALLING = C['falling'].raw(0.0)
clip('landing', 1.9, FALLING, SIT, [K(0.033, y=FALLING['y'] - 23), K(0.067, y=FALLING['y'] - 49), K(0.10, neck=0.25, eyel=0, eyer=0, mouth=0, y=DOWN + 7, pitch=0, yaw=17), K(0.13, y=DOWN, pitch=0, neck=0.12), K(0.62, y=DOWN, neck=0.12, eyel=0, eyer=0), K(0.76, eyel=1.2, eyer=1.2, neck=0.3), K(1.05, eyel=1.2, eyer=1.2, neck=0.3, y=DOWN + 2), K(1.45, neck=0.95, eyel=1.0, eyer=1.0, y=DOWN + 10)]
     + [q for k in ('fl', 'fr', 'bl', 'br') for q in (K(0.12, **{k + 'e': 0.15, k + 'y': 2.0, k + 'x': SIT[k + 'x'], k + 'z': SIT[k + 'z']}), K(0.95, **{k + 'e': 0.15, k + 'y': 2.0, k + 'x': SIT[k + 'x'], k + 'z': SIT[k + 'z']}), K(1.3, **{k + 'e': SIT[k + 'e'], k + 'y': SIT[k + 'y']}))],
     add=adds(rock(0.13, 5, side=5.0, hop=9.0), blink(1.62)), fx=puffs((0.12, 6, 105)), story='shell first: thud, rocks, one look out, sits')
clip('set_down', 0.6, HELD, SIT, [K(0.22, y=58, neck=0.9, hpitch=8)] + [q for j, k in enumerate(('fr', 'fl', 'br', 'bl')) for q in (K(0.2 + 0.05 * j, **{k + 'x': SIT[k + 'x'], k + 'z': SIT[k + 'z'], k + 'y': 0.0, k + 'e': 1.0}),)], add=rock(0.4, 2), story='put down gently, legs first')

# --- its half of every scene with another critter (the cast's beats) -------------------------------------------------------------
# Drawn facing the left of the page, as all its side views are; the game mirrors one of the two.
HOME = {k: ('P', 1.0, 0.0, 0.0, 0.0, 0.0) for k in ('fl', 'fr', 'bl', 'br')}
SEAT = T('3.3')[-1][2]


def at(t, yaw=90, H=0.0, P=0.0, R=0.0, N=1.0, head=(34, -2, 0), eyes=1.0, mouth=0.0, happy=0.0, tail='', legs=None, **more):
    tl, tp, tw = TAIL.get(tail, (1, 0, 0))
    v = dict(yaw=yaw, pitch=P, roll=R, neck=N, y=DOWN + (22 + H) * UNIT, hyaw=head[0], hpitch=head[1], hroll=head[2], eyel=eyes, eyer=eyes, happy=happy, mouth=mouth, tl=tl, tp=tp, tw=tw)
    v.update(more)
    return (t, {k: float(x) for k, x in v.items()}, {**HOME, **(legs or {})})


def posed(r):
    return dict(REST, **feet(dict(r[1]), r[2]))


def scene(name, start, end, rows, **kw):
    """rows between a rest and a rest."""
    T_ = kw.pop('T')
    ks = keys([(0.0, {k: start[k] for k in rows[0][1]}, HOME if start['yaw'] > 60 else SEAT)] + rows + [(T_, {k: end[k] for k in rows[0][1]}, HOME if end['yaw'] > 60 else SEAT)])
    for t, v in ks:                                                    # the ends are the rests themselves, to the last foot
        for q, rest in ((0.0, start), (T_, end)):
            if abs(t - q) < 1e-6:
                v.update({k: rest[k] for k in v})
    return clip(name, T_, start, end, ks, **kw)


BYAW = 48                                                              # the one that waited sits; it turns this far to the other
OFFER = {'fl': ('P', 1.0, 10, 8, 0, 0), 'fr': ('P', 1.0, 10, 8, 0, 0)}
scene('sniff-a', STAND, STAND, [at(0.5, 88, 0, 1, 0, 1.4, (80, 6, 0), ny=17), at(1.76, 88, 0, 1, 0, 1.4, (80, 6, 0), ny=17), at(1.90, 88, 1, -2, 0, 1.32, (80, -8, 0), happy=0.0, tail='wags'), at(1.92, 88, 1, -2, 0, 1.32, (80, -8, 0), happy=1.0, tail='wags'), at(2.12, 88, 1, -3, 0, 1.2, (78, -8, 0), happy=1.0), at(2.14, 88, 1, -3, 0, 1.2, (78, -8, 0))],
      T=2.4, add=adds(*[nods(a - 0.07, a + 0.17, -9, 4) for a in (0.6, 0.9, 1.2, 1.5)], wag(1.6, 2.3)), story='a long slow neck, and three polite sniffs')
scene('sniff-b', SIT, SIT, [at(0.4, 22, -12, -4, 0, 0.9, (66, 0, 0), eyes=1.15), at(0.7, 34, -13, -2, 0, 0.88, (60, 0, 0), eyes=1.25), at(1.0, 40, -13, -2, 0, 0.88, (64, 0, 0), eyes=1.25), at(1.36, BYAW, -8, 0, 0, 1.4, (80, 2, 0), ny=30), at(1.62, BYAW, -8, 0, 0, 1.42, (80, 2, 0), ny=30, happy=0), at(1.64, BYAW, -8, 0, 0, 1.42, (80, 2, 0), ny=30, happy=1), at(1.8, BYAW, -8, 0, 0, 1.4, (80, 2, 0), ny=30, happy=1), at(1.82, BYAW, -8, 0, 0, 1.4, (80, 2, 0), ny=30)],
      T=2.4, story='ducks half in; decides it is fine; touches noses')
def side_on(p):
    """Standing where it already stands, to the last foot."""
    return dict(p, **{k + q: STAND[k + q] for k in ('fl', 'fr', 'bl', 'br') for q in 'xz'})


STA = at(0.6, 88, 3, -5, 0, 1.35, (76, 4, 0), eyes=1.15, smile=0.0)
STB = at(0.6, BYAW, -4, -4, 0, 1.3, (80, 4, 0), eyes=1.15, smile=0.0, ny=20)
PSTA, PSTB = side_on(posed(STA)), posed(STB)


def trembles(a, b):
    def add(t, p):
        s = math.sin(TAU * 13 * t) * env(t, a, b, 0.1, 0.06)
        p['neck'] += 0.032 * s
        p['hroll'] += 1.5 * s
    return add


def creep(t, p):
    k = 0.5 - 0.5 * math.cos(TAU * t)
    p['neck'] += 0.09 * k
    p['tw'] += 22 * env(t, 0.55, 0.85, 0.08, 0.12)


scene('stare_contest-in-a', STAND, PSTA, [at(0.25, 88, -4, 4, 0, 1.1, (76, 8, 0), eyes=1.0, smile=0.4)], T=0.6, story='whoever has the longer neck wins')
scene('stare_contest-in-b', SIT, PSTB, [at(0.12, 26, -11, -4, 0, 0.9, (50, 4, 0), eyes=1.0, smile=0.8, legs=SEAT), at(0.30, BYAW, -8, -4, 0, 1.05, (76, 8, 0), eyes=1.0, smile=0.3, legs=SEAT)], T=0.6, story='all right then')
clip('stare_contest-loop-a', 1.0, PSTA, loop=True, add=creep, story='one more millimetre of neck')
clip('stare_contest-loop-b', 1.0, PSTB, loop=True, add=adds(lambda t, p: p.update(neck=p['neck'] + 0.03 * (0.5 - 0.5 * math.cos(TAU * t))), trembles(0.45, 0.97)), story='holds; it is getting hard')
scene('stare_contest-out-a', PSTA, STAND, [at(0.5, 88, 3, -5, 0, 1.35, (76, 4, 0), eyes=1.15, smile=0.0), at(0.8, 88, 6, -7, 0, 1.5, (76, -18, 0), eyes=0.0, smile=1.0), at(1.05, 88, 6, -7, 0, 1.45, (76, -10, 0), eyes=0.0, smile=1.0)], T=1.4, add=wag(0.7, 1.3), story='chin up, one slow nod: won')
scene('stare_contest-out-b', PSTB, SIT, [at(0.14, BYAW, -4, -4, 0, 1.3, (80, 4, 0), ny=20, eyes=0.0, smile=0.0, legs=SEAT), at(0.24, BYAW, -4, -4, 0, 1.25, (80, 4, 0), ny=20, eyes=1.0, smile=0.0, legs=SEAT), at(0.42, BYAW, -19, 0, 0, 0.6, (20, 16, 0), eyes=1.0, smile=0.0, legs=SEAT), at(0.8, 40, -19, 0, 0, 0.64, (14, 14, 0), eyes=1.0, smile=0.0, legs=SEAT)], T=1.4, add=adds(trembles(-0.1, 0.2), lambda t, p: p.update(hyaw=p['hyaw'] + 16 * math.sin(TAU * 3.2 * (t - 0.75)) * env(t, 0.75, 1.15, 0.08, 0.1))), fx=puffs((0.42, 14, 90)), story='it deflates')
def looks_up(t, p, a):
    """Eyes open until the jump: a bow asks the other something, and looks for the answer."""
    if t < a:
        p['happy'] = 0.0


BOWP = dict(H=-4, P=13, N=1.2)                                        # as low as its front paws can stay under the rim
scene('play_bow-a', STAND, STAND, [at(0.16, 88, 3, -4, 0, 0.9, (80, -4, 0)), at(0.5, 86, head=(76, -14, 0), mouth=0.4, happy=1, **BOWP), at(0.9, 86, head=(76, -14, 0), mouth=0.4, happy=1, **BOWP), at(1.1, 88, 1, 0, 0, 1.0, (76, 0, 0), happy=1), at(1.3, 88, -7, 0, 0, 0.8, (76, 4, 0), happy=1), at(1.8, 88, -7, 0, 0, 0.8, (76, 4, 0), happy=1), at(1.82, 88, -7, 0, 0, 0.8, (76, 4, 0))], T=2.2, add=lambda t, p: (rump(0.35, 1.0)(t, p), bounce(t, p, 1.32, 1.68), looks_up(t, p, 1.3)), fx=puffs((1.68, 4, 95)), story='bottom up, tail going: come on then. and one very small jump')
scene('play_bow-b', SIT, SIT, [at(0.34, 30, -10, -4, 0, 1.1, (74, -4, 0)), at(0.52, 60, 0, 0, 0, 1.0, (76, 0, 0), happy=0), at(0.54, 62, 0, 0, 0, 1.0, (76, 0, 0), happy=1), at(0.76, 64, head=(74, -14, 0), mouth=0.4, happy=1, **BOWP), at(1.27, 64, head=(74, -14, 0), mouth=0.4, happy=1, **BOWP), at(1.45, 60, -7, 0, 0, 0.8, (70, 4, 0), happy=1), at(1.90, 48, -8, 0, 0, 0.8, (44, 4, 0), happy=1), at(1.92, 47, -8, 0, 0, 0.8, (42, 4, 0))], T=2.2, add=lambda t, p: (rump(0.66, 1.3)(t, p), bounce(t, p, 1.48, 1.84), looks_up(t, p, 1.46)), fx=puffs((1.84, 4, 95)), story='copies it, half a second late')


def bounce(t, p, a, b, high=26):
    if a < t < b:
        u = (t - a) / (b - a)
        z = high * 4 * u * (1 - u)
        p['y'] += z
        for k in ('fl', 'fr', 'bl', 'br'):
            p[k + 'y'] += z * 0.8


GRA = at(0.6, 88, 0, 3, 0, 1.45, (78, 8, 0), eyes=1.0)
GRB = at(0.6, BYAW, -3, -4, 0, 1.38, (10, 0, 12), happy=1)              # a cheek, not a nose
PGRA = side_on(posed(GRA))


def washing(t, p):
    k = max(env(t, 0.06, 0.74, 0.1, 0.1), env(t, 0.86, 1.54, 0.1, 0.1))
    s = (t % 0.8) / 0.8
    p['hpitch'] += (12 - 34 * smooth((s - 0.2) / 0.5)) * k
    p['ny'] += (-6 + 14 * smooth((s - 0.2) / 0.5)) * k
    p['neck'] += (0.05 + 0.06 * smooth((s - 0.2) / 0.3) * (1 - smooth((s - 0.6) / 0.3))) * k      # and it leans into it
    p['eyel'] = p['eyer'] = 1 - smooth(1.6 * k)                      # shut while it rubs; a look between


def washed(t, p):
    k = max(env(t, 0.15, 0.7, 0.1, 0.15), env(t, 0.95, 1.5, 0.1, 0.15))
    s = (t % 0.8) / 0.8
    p['hroll'] += 6 * k
    p['ny'] += 5 * k
    p['neck'] -= 0.12 * smooth((s - 0.2) / 0.3) * (1 - smooth((s - 0.6) / 0.3)) * k      # pushed a little by each stroke
    p['tw'] += 14 * math.sin(TAU * t / 0.8)


scene('mutual_groom-in-a', STAND, PGRA, [at(0.3, 88, 0, 1, 0, 1.2, (80, 0, 0))], T=0.6, story='leans over')
scene('mutual_groom-in-b', SIT, posed(GRB), [at(0.16, 30, -10, -5, 0, 1.05, (30, 0, 4), eyes=1, legs=SEAT), at(0.32, BYAW, -6, -4, 0, 1.25, (16, 0, 8), eyes=1, happy=0, legs=SEAT), at(0.42, BYAW, -4, -4, 0, 1.3, (12, 0, 10), eyes=0.0, happy=0, legs=SEAT)], T=0.6, story='stands up tall and sticks its neck out')
clip('mutual_groom-loop-a', 1.6, PGRA, loop=True, add=washing, story='rubs its nose up a cheek, slowly, twice')
clip('mutual_groom-loop-b', 1.6, posed(GRB), loop=True, add=washed, story='eyes shut: do me, please')
scene('mutual_groom-out-a', PGRA, STAND, [at(0.3, 88, 0, 0, 0, 1.15, (78, -4, 0))], T=0.6, story='there')
scene('mutual_groom-out-b', posed(GRB), SIT, [at(0.1, BYAW, -4, -4, 0, 1.3, (10, 0, 10), eyes=0.0, legs=SEAT), at(0.2, 42, -7, -5, 0, 1.2, (16, 0, 6), eyes=1.0, legs=SEAT), at(0.35, 32, -10, -6, 0, 1.1, (24, 0, 2), eyes=1.0, legs=SEAT)], T=0.6, story='opens its eyes')
# facing us, leaning towards the left of the page, where the other one is
LEANP = at(1.2, 24, -20, 0, -5, 1.2, (24, 4, -15), eyes=0.0, legs=SEAT)
PLEAN = posed(LEANP)
for _k in ('fl', 'fr', 'bl', 'br'):
    PLEAN[_k + 'x'], PLEAN[_k + 'z'] = SIT[_k + 'x'], SIT[_k + 'z']
def nods_off(t0):
    """Its eyes go at about this moment, and not when its friend's do: heavy, up again, and gone."""
    def add(t, p):
        k = env(t, t0 - 0.30, t0, 0.12, 0.12)
        p['eyel'] = p['eyer'] = min(1 - 0.65 * k, 1 - smooth((t - t0) / 0.2))
        p['hpitch'] += 5 * k
    return add


def over(w):
    """The lean, this much of it: it goes past, comes back, and settles."""
    return dict(yaw=24, H=-20, P=0, R=-5 * w, N=1.0 + 0.2 * w, head=(24, 4, -15 * w), eyes=1.0, legs=SEAT)


SHUFFLE = 104.0
NEARER = lambda t: SHUFFLE * smooth((t - 0.10) / 0.62)
STEPS = dict(fr=(0.08, 0.30), bl=(0.20, 0.42), fl=(0.36, 0.58), br=(0.30, 0.54))


def nearing(t, p):
    """One step with each leg while the shell slides nearer; a foot on the floor stays where it is on the floor."""
    for k, (a, b) in STEPS.items():
        u = min(1.0, max(0.0, (t - a) / (b - a)))
        p[k + "x"] -= SHUFFLE * smooth(u) - NEARER(t)
        p[k + 'y'] += 15 * math.sin(math.pi * u)


scene('sit_together-in-a', STAND, PLEAN, [at(0.3, 66, -3, 0, 0, 1.0, (30, 0, 0)), at(0.6, 30, -5, 0, 0, 1.0, (16, 0, 0), legs=SEAT), at(0.95, 22, -20, -2, 2, 1.0, (14, 4, 0), legs=SEAT), at(1.0, 22, -20, -2, 2, 1.0, (14, 4, 0), legs=SEAT), at(1.24, **over(1.35)), at(1.44, **over(0.85))], T=1.6, add=adds(nearing, nods_off(1.36)), way=lambda t: (NEARER(t), 0.0), story='a step nearer with each leg, turns round, sits, leans too far, settles')
scene('sit_together-in-b', SIT, PLEAN, [at(0.4, 18, -13, -6, 0, 1.05, (34, 0, 0), legs=SEAT), at(0.92, 20, -14, -4, 3, 1.0, (24, 0, 0), legs=SEAT), at(1.26, **over(1.3)), at(1.46, **over(0.88))], T=1.6, add=nods_off(0.88), story='shuffles up, settles')


def dozing(late, more):
    """Each breathes in its own time, and does one small thing of its own."""
    def f(t, p):
        b = math.sin(math.pi * min(1.0, max(0.0, t - late) / (3.0 - late))) ** 2
        p['neck'] += 0.04 * b
        p['ny'] += 6 * b
        more(t, p)
    return f


clip('sit_together-loop-a', 3.0, PLEAN, loop=True, add=dozing(0.0, lambda t, p: p.update(mouth=p['mouth'] + 0.22 * env(t, 2.2, 2.5, 0.12, 0.12))), story='dozes against a friend, and chews on nothing')
clip('sit_together-loop-b', 3.0, PLEAN, loop=True, add=dozing(0.8, wag(0.9, 1.5)), story='dozes against a friend; its tail is still awake')
scene('sit_together-out-a', PLEAN, SIT, [at(0.14, **dict(over(1.0), eyes=0.0)), at(0.24, **dict(over(0.9), eyes=1.0)), at(0.38, 24, -19, 0, -3, 1.15, (10, -4, -6), eyes=1.0, legs=SEAT)], T=1.0, add=blink(0.8), story='wakes, sits up')
scene('sit_together-out-b', PLEAN, SIT, [at(0.44, **dict(over(0.9), eyes=0.0)), at(0.54, **dict(over(0.8), eyes=1.0)), at(0.66, 24, -19, 0, -3, 1.1, (22, 0, -8), eyes=1.0, legs=SEAT)], T=1.0, story='wakes, sits up')
# With the panda: it leans its whole weight on the house at 2.05, and falls asleep there. What else is a roof for?
UND = dict(yaw=20, H=-21, P=0, R=-3, N=0.92, head=(18, 6, -8), eyes=0.0, legs=SEAT)
PUND = posed(at(0, **UND))
for _k in ('fl', 'fr', 'bl', 'br'):
    PUND[_k + 'x'], PUND[_k + 'z'] = SIT[_k + 'x'], SIT[_k + 'z']
scene('panda_snuggle-b-in', SIT, PUND, [at(0.32, 18, -13, -6, 0, 1.15, (48, -8, 0), eyes=1.1, legs=SEAT), at(0.85, 18, -13, -6, 0, 1.15, (48, -8, 0), eyes=1.1, legs=SEAT), at(1.2, 15, -13, -6, 0, 1.0, (-14, 0, 0), legs=SEAT), at(1.95, 15, -13, -6, 0, 1.0, (-14, 0, 0), legs=SEAT),
      at(2.12, 16, -22, 2, 6, 0.34, (4, 4, 0), eyes=1.25, legs=SEAT), at(2.45, 16, -22, 2, 5, 0.34, (4, 4, 0), eyes=1.25, legs=SEAT), at(2.75, 20, -20, 0, -5, 1.0, (30, -4, -4), eyes=1.0, legs=SEAT), at(2.95, 20, -20, 0, -4, 1.0, (28, -2, -6), eyes=0.78, legs=SEAT), at(3.1, **UND)],
      T=3.4, fx=puffs((2.1, 8, 95)), story='nothing to do with me. the roof creaks. oh, it is only you')
clip('panda_snuggle-b-loop', 4.0, PUND, loop=True, add=lambda t, p: (lambda b: p.update(neck=p['neck'] + 0.04 * b, ny=p['ny'] + 5 * b))(0.5 - 0.5 * math.cos(math.pi * (t / 1.7 if t < 1.7 else 1 + (t - 1.7) / 2.3))), story='asleep under a friend, breathing with it')
scene('panda_snuggle-b-out', PUND, SIT, [at(0.36, **UND), at(0.44, **dict(UND, eyes=1.0)), at(0.8, 18, -14, -5, 0, 1.2, (46, -12, 0), legs=SEAT), at(1.15, 18, -14, -5, 0, 1.2, (46, -12, 0), legs=SEAT)], T=1.6, add=wag(0.9, 1.4), story='looks up at it')
AWAY = 40.0


def bumped(late):
    """The last half step; noses meet at 0.10 and press until 0.24; the head goes in and the whole house hops back. The second is later, and goes higher."""
    q, far = 0.14 + late, AWAY - 90 * late
    rows = [at(0.10, 88, -1, -2, 0, 0.95, (78, 4, 0), eyes=1.15), at(0.14, 88, -1, -2, 0, 0.88, (78, 4, 0), eyes=0.0), at(0.24 + late, 88, -2, -3, 0, 0.80, (78, 4, 0), eyes=0.0), at(0.30 + q, 87, -10, -2, 0, 0.3, (76, 0, 0), eyes=0.0), at(0.5 + q, 86, -21, 0, 0, 0.2, (76, 0, 0), eyes=0.0, x=0.0), at(0.62 + q, 86, -21, 0, 0, 0.2, (76, 0, 0), eyes=1.25), at(0.74 + q, 86, -20, 0, 0, 0.64, (76, 0, 0), eyes=1.25), at(0.98 + q, 86, -20, 0, 0, 0.66, (72, 0, 0), eyes=1.25), at(1.17 + q, 88, -8, 0, 0, 0.9, (60, 0, 0))]
    c = scene('bump-' + ('b' if late else 'a'), dict(WALK0), STAND, rows, T=1.6, add=None, path=lambda t: 16 * min(1.0, t / 0.10) - far * min(1.0, max(0.0, (t - 0.10 - q) / 0.4)), fx=puffs((0.5 + q, 6, 100)), story='bonk. hops back shut. is it safe?')

    def add(t, p, a=0.10 + q, b=0.5 + q):
        u = min(1.0, max(0.0, (t - a) / (b - a)))
        z = (70 + 400 * late) * u * (1 - u)
        p['y'] += z
        for k in ('fl', 'fr', 'bl', 'br'):
            p[k + 'y'] += z
        if 0.29 < p['neck'] < 0.48:                                      # side on, a head just inside leaves scraps in the doorway: it is in or it is out
            p['neck'] = 0.29 if p['neck'] < 0.38 else 0.48
    c.add = adds(add, rock(0.5 + q, 5))
    c.raw(0)


bumped(0.0)
bumped(0.07)
LEANT = dict(NAP, yaw=60.0, hyaw=74.0, hroll=14.0, neck=1.35, ny=14.0)
for _k, _, _ in LEGS:
    LEANT[_k + 'x'], LEANT[_k + 'z'] = place(_k, 60, {'fl': 24, 'fr': 10, 'bl': -30, 'br': 0}[_k], 10)
clip('settle_beside', 2.2, STAND, LEANT, [K(0.4, yaw=74, y=DOWN + 14 * UNIT, neck=1.0, hyaw=76), K(0.9, yaw=62, y=DOWN + 1, neck=1.0, eyel=0.5, eyer=0.5), K(1.7, neck=1.38, eyel=0.5, eyer=0.5)], fx=puffs((0.9, 6, 95)), story='lets itself down beside a friend and lays its chin on them')
clip('beside', 4.6, LEANT, loop=True, still=8, add=breath(4.6, 0.02), story='asleep on a friend')
clip('leave_beside', 1.6, LEANT, STAND, [K(0.4, eyel=0.5, eyer=0.5, neck=1.2), K(0.8, y=DOWN + 8 * UNIT, eyel=0.6, eyer=0.6, hpitch=10, hyaw=66), K(1.0, hyaw=38)], story='lifts its chin off, gets up')

# --- riding on something (the dragon's head, later) --------------------------------------------------------------------------------
clip('perch_duck', 0.8, PERCH, None, [K(0.16, neck=0.3, eyel=0, eyer=0), K(0.45, neck=0.3, eyel=0, eyer=0)], story='ducks')
HOLD = dict(PERCH, neck=0.58, ny=-3.0, pitch=2.0, eyel=1.2, eyer=1.2, smile=0.0, flx=PERCH['flx'] + 9, frx=PERCH['frx'] - 9)
clip('perch_grip', 0.6667, HOLD, loop=True, add=lambda t, p: p.update(roll=p['roll'] + 2.6 * math.sin(TAU * t / 0.6667), neck=p['neck'] + 0.02 * math.cos(TAU * t / 0.6667), flx=p['flx'] + 1.6 * math.sin(TAU * 6 * t), frx=p['frx'] - 1.6 * math.sin(TAU * 6 * t)), story='holds on tight')
clip('perch_grip_in', 0.3, PERCH, C['perch_grip'].raw(0.0), [K(0.12, neck=0.72, eyel=1.3, eyer=1.3)], story='whoa')
clip('perch_grip_out', 0.4, C['perch_grip'].raw(0.0), PERCH, [K(0.25, neck=1.15)], story='lets go, a claw at a time')
def swaying(t, p):
    """Its head goes with the ride, the neck a moment behind, and one paw pats."""
    k = env(t, 0.42, 1.6, 0.12, 0.2)
    p['ny'] += 6 * math.sin(TAU * 2 * (t - 0.42)) * k
    p['hroll'] += 6 * math.sin(TAU * (t - 0.42)) * k
    p['neck'] += 0.05 * math.sin(TAU * 2 * (t - 0.49)) * k
    u = ((t - 0.55) / 0.5) % 1.0                                         # up in four drawings, held for two, down in two
    pat = smooth(u / 0.27) * (1 - smooth((u - 0.40) / 0.14)) * (1 if 0.55 < t < 1.55 else 0)
    out = env(t, 0.40, 1.62, 0.12, 0.12)                                 # the paw comes out from under the rim first, and stays out
    p['fle'] += (1 - p['fle']) * out
    p['flx'] += 10 * out
    p['flz'] += 16 * out
    p['fly'] += 26 * pat
    p['flp'] -= 16 * pat
    p['y'] += 7 * (0.5 - 0.5 * math.cos(TAU * 2 * (t - 0.42))) * k       # and the house with it
    p['roll'] += 3 * math.sin(TAU * (t - 0.36)) * k


clip('perch_enjoy', 2.0, PERCH, None, [K(0.4, neck=1.5, hpitch=-14, mouth=0.4), K(0.42, happy=0), K(0.44, happy=1), K(1.5, happy=1), K(1.52, happy=0), K(1.6, neck=1.5, hpitch=-14, mouth=0.4)], add=adds(wag(0.5, 1.5), swaying), story='neck out into the wind')
for _q in (('pick_up', 'held', 'set_down'), ('tickle_in', 'tickle', 'tickle_out'), ('slide_stop', 'dizzy', 'dizzy_out'), ('take_off', 'fly', None), ('look_down', 'held', 'look_down')):
    meet(*(C.get(n) for n in _q))
HELD = C['held'].raw(0.0)

# --- between one thing and the next: nothing is cut to ----------------------------------------------------------------
UP = lambda t: 90 * smooth((t - 0.25) / 1.0)


WALL = 180.0                                                            # how far off the wall it stops: its nose is just short of it
UP_X = lambda t: WALL * smooth((t - 0.26) / 0.96)
HEAVE = lambda t: 14 * smooth((t - 1.17) / 0.35)                          # it hauls itself up to where its front claws hold


def UP_Y(t):
    """It turns about its hind feet, so the back of the rim swings down to the floor and no further."""
    s, c = math.sin(math.radians(UP(t))), math.cos(math.radians(UP(t)))
    e = 52 * s - 42 * c
    return 60 * s + 0.5 * (e + math.hypot(e, 10)) - 0.6 + HEAVE(t)


FORE = dict(fl=((0.36, 0.62, 78), (0.94, 1.10, None)), fr=((0.52, 0.78, 100), (1.14, 1.30, None)))      # and its front ones: when each leaves, when it is on the wall, how high (None: where the climb has it)
HIND = dict(bl=((0.36, 0.52), (0.72, 0.88), (1.05, 1.19), (1.36, 1.52)), br=((0.54, 0.70), (0.89, 1.04), (1.21, 1.38)))      # its hind steps: when each leaves the floor and lands; the last lands on the wall


def heaving(t, p):
    """Up on its hind legs with its front claws on the wall, then it walks the rest of itself up after them. Its hind feet
    stay where they step on the real floor, whatever its own floor is doing."""
    p['wall'] = UP(t)
    w = math.radians(p['wall'])
    under = lambda q: UP_X(q) - 60 * math.cos(math.radians(UP(q)))
    for c, steps in HIND.items():
        at, up, u = -60.0, 0.0, 0.0                                      # along the floor, off it, how far onto the wall
        for k, (a, b) in enumerate(steps):
            if t < a:
                break
            q = smooth((t - a) / (b - a))
            if k == len(steps) - 1:
                u = q
            else:
                at += (min(WALL - 22, under((b + steps[k + 1][0]) / 2)) - at) * q
            up = 20 * math.sin(math.pi * min(1.0, (t - a) / (b - a)))
        dx, dy = at - UP_X(t), up * (1 - u) - UP_Y(t)
        along, off = dx * math.cos(w) + dy * math.sin(w), -dx * math.sin(w) + dy * math.cos(w)
        p[c + 'x'] = -along * (1 - u) + (C['climb'].raw(0.0)[c + 'x'] - HEAVE(9.0) + HEAVE(t)) * u
        p[c + 'y'] = off * (1 - u) + up * u
        p[c + 'p'] = FLAT * math.degrees(w) * (1 - u)
    p['tl'] *= 1 - 0.7 * env(t, 0.3, 1.55, 0.25, 0.15)                   # tucked up out of the way of the floor
    for c, steps in FORE.items():                                        # these stay where they are put on the real wall
        end = UP_Y(9.0) - C['climb'].raw(0.0)[c + 'x']
        X, Y, lean = -STAND[c + 'x'], 0.0, 0.0
        for a, b, high in steps:
            if t < a:
                break
            q = smooth((t - a) / (b - a))
            arc = math.sin(math.pi * min(1.0, (t - a) / (b - a)))
            X, Y, lean = X + (WALL - 8 - X) * q - (12 * arc if high is None else 0), Y + ((end if high is None else high) - Y) * q + (0 if high is None else 16 * arc), max(lean, q)
        dx, dy = X - UP_X(t), Y - UP_Y(t)
        p[c + 'x'] = -(dx * math.cos(w) + dy * math.sin(w))
        p[c + 'y'] = -dx * math.sin(w) + dy * math.cos(w)
        p[c + 'p'] = FLAT * (math.degrees(w) - 90 * lean)


FLAT = 1.0                                                              # its soles stay level while the house tips
both = lambda ks, **v: {k + c: x for k in ks for c, x in v.items()}
clip('wall_on', 1.6, STAND, C['climb'].raw(0.0), [K(0.22, neck=1.0, pitch=-3, hpitch=-10), K(0.42, y=48), K(0.85, neck=1.1, eyel=1, eyer=1),
     K(0.92, eyel=0, eyer=0, neck=1.0), K(1.16, eyel=0, eyer=0), K(1.24, eyel=1.1, eyer=1.1, y=44)], add=heaving,
     way=lambda t: (UP_X(t), UP_Y(t)), story='front claws first, then the house, one shove at a time')
clip('wall_off', 0.54, C['climb'].raw(0.0), FALLING, [K(0.03, **both(('fl', 'fr', 'bl', 'br'), y=1.0)), K(0.12, eyel=1.3, eyer=1.3, neck=0.6, y=48, wall=90, **both(('fl', 'fr', 'bl', 'br'), y=4.0)), K(0.46, wall=0)],
     way=lambda t: (-158 * smooth((t - 0.10) / 0.40), -750 * max(0.0, t - 0.14) ** 2), story='every claw at once')
def sinks(t, p):
    """It is still coming down as its feet touch, and its legs take that up without a stop."""
    u, top = (t - 0.66) / 0.20, STAND['y'] + 3
    if 0 < u < 1:
        p['y'] = top - (top - DOWN - 8 * UNIT) * (1 - (1 - u) ** 2)


clip('fly_down', 1.2, C['fly'].raw(0.0), STAND, [K(0.45, eyel=1, eyer=1, neck=1.15, hpitch=14), K(0.55, y=STAND['y'] + 5, pitch=-4), K(0.66, y=STAND['y'] + 3, pitch=0)] + [K(0.55 + 0.05 * j, **both((k,), y=0.0, p=0.0, e=1.0, x=STAND[k + 'x'], z=STAND[k + 'z'])) for j, k in enumerate(('bl', 'br', 'fl', 'fr'))]
     + [K(0.79, neck=0.75, eyel=0, eyer=0, hpitch=6), K(0.86, y=DOWN + 8 * UNIT, eyel=0, eyer=0), K(0.90, y=DOWN + 8 * UNIT), K(0.94, eyel=1, eyer=1)], add=sinks, story='glides in, legs down, and settles on them')
clip('let_go', 0.26, HELD, FALLING, [K(0.1, eyel=1.35, eyer=1.35, neck=0.8)], story='oh')
clip('flung', 0.3, HELD, C['thrown'].raw(0.0), [K(0.1, eyel=1.3, eyer=1.3), K(0.18, eyel=0, eyer=0, neck=0.3)], story='shuts the door on the way')
# When its feet leave the floor and when they find it again: whatever carries it up or down does so between these times
AIR = dict(pick_up=(0.05, 0.4), take_off=(0.40, 1.0), fly_down=(0.0, 0.66), set_down=(0.0, 0.30))
CLIPS = C
