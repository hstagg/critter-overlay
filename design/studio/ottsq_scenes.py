"""Both critters' halves of the scenes any two can play, to the beats every species keeps (0 is when both are in place).

A walked over and starts in `stand`; B waited and starts in `sit`. Each half is drawn facing right, towards the other. They meet
at about 36 pixels up on the desktop, so a big critter dips to it and a small one stretches (`line`, in its own units); `reach`
in a clip's note is how far this critter's origin stands from the line half way between them.
"""
import math

import numpy as np

import kit as K
from kit_act import blink, both, bump, hold, wave
from ottsq_tools import HANDS, TAU, but, move


def add(book, poses, model, STAND, SIT, turned, ear=1.0, low=0.0, tail=None, line=(95.0, 95.0), cheek=(104.0, -5.0), press=5.0, quick=False, small={}):
    """turned: the pose of sitting half turned to the right (B's way of facing the other). low: how far down it can bow. line: how high
    its nose meets the other's, as A and as B. cheek: how high it washes as A, and how far its head drops to offer a cheek as B. press: how far
    inside the edge of its head the other's begins, in a bump. quick: it bumps out of a run, not a walk.
    small: the heights for the halves played with a much smaller one, {'sniff': (as A, as B), 'wash': as A}: the clips '-low'."""
    H, C, P, SH, SC, SP = (q[n] for q in (STAND, SIT) for n in ('head', 'chest', 'hip'))
    st = lambda **k: _rel(STAND, k)
    si = lambda **k: _rel(SIT, k)
    NECK = 1.04 * max(math.dist(H, C), math.dist(SH, SC))
    late = dict(tail=0.08, tail_w=0.10, ear_l=0.05, ear_r=0.05)
    lids = lambda v: dict(lid_l=v, lid_r=v)
    ears = lambda v: dict(ear_l=v * ear, ear_r=v * ear)
    mouth = lambda p: K.camera() @ K.v3(model(p).record['anchors']['mouth'])
    wag = lambda a, b, n, w=(3, 10, 17, 25): lambda t: dict(tail_w=tuple(v * wave(t, a, b, n) for v in w))

    def meet(p, y):
        """The same pose with its head raised or dipped until the nose is on the line's height."""
        d = y - mouth(p)[1]
        h, c = np.add(p['head'], (0, d, 0)), np.add(p['chest'], (0, d * 0.45, 0))
        far = np.linalg.norm(h - c)
        if far > NECK:                                                  # the shoulders come up after it: a head stays on its body
            c = h - (h - c) * NECK / far
        up = {}
        if c[1] > 88:                                                   # too high for its paws to reach the floor: up on its hind legs, paws on its friend
            up = {f: (s * 15, float(c[1]) - 12, float(c[2]) + 39) for f, s in (('fl', 1), ('fr', -1))}
        return but(p, head=tuple(h), chest=tuple(c), **up)

    def one(name, T, keys, touch=None, steps=None, over=None, own=None, a='sit', b='sit', path=None, loop=False, reach=None):
        r = reach if reach is not None else mouth(touch)[0] + 2 if touch else 0
        book.clip(name, move(T, keys, steps, path, None if loop else late, over, own), T, a, b, loop=loop, path=path, note=f'reach {r:.0f}')
        return r

    # --- sniff -----------------------------------------------------------------------------------------------------------------
    sniffs = lambda t: dict(hpitch=3.0 * sum(bump(t, q, q + 0.2) for q in (0.6, 0.9, 1.2)), head=(0, 1.5 * sum(bump(t, q, q + 0.2) for q in (0.6, 0.9, 1.2)), 0))

    def nose_a(y, tag=''):
        NOSE_A = meet(st(head=(0, 0, 22), chest=(0, 4, 10), hip=(0, 0, 6), hyaw=68.0, hpitch=4.0, look=(2.0, 0.0), **ears(6)), y)
        return one('sniff-a' + tag, 2.4, [(0, STAND), (0.14, st(head=(0, -3, -4), hip=(0, -2, -3), chest=(0, -2, -3))), (0.5, NOSE_A), (1.5, {}),
                                   (1.68, but(NOSE_A, hyaw=36.0, happy=1.0, head=(0, NOSE_A['head'][1] + 5, H[2] + 6), hroll=5.0, **lids(1.0))), (1.98, {}), (2.1, lids(0.0)), (2.4, STAND)], NOSE_A,
                  over=both(sniffs, wag(1.5, 2.3, 3)), a='stand', b='stand')

    def nose_b(y, tag=''):
        NOSE_B = meet(si(head=(26, 0, 8), chest=(9, 0, 4), lean=7.0, hyaw=68.0, hpitch=2.0, chest_w=22.0, fl=(8, 0, 0), fr=(8, 0, 0), look=(2.0, 0.0)), y)
        return one('sniff-b' + tag, 2.4, [(0, SIT), (0.08, dict(look=(5.0, 0.0))), (0.32, si(hyaw=36.0, head=(3, 1, 0), look=(3.0, 0.0), wide=1.08)),
                                   (0.7, si(hyaw=34.0, head=(-13, 3, -6), chest=(-5, 1, -3), lean=-6.0, look=(4.0, 0.0), wide=1.12, fl=(-4, 4, 0), fr=(-4, 4, 0), **ears(-14))), (1.05, {}),
                                   (1.45, NOSE_B), (1.72, {}), (1.9, si(hyaw=24.0, head=(6, 2, 0), happy=1.0, hroll=6.0, chest_w=8.0, **lids(1.0))), (2.12, {}), (2.2, lids(0.0)), (2.4, SIT)], NOSE_B, own=HANDS)
    r_a, r_b = nose_a(line[0]), nose_b(line[1])
    if 'sniff' in small:                                                # beside a hedgehog, whose nose is half as high
        nose_a(small['sniff'][0], '-low'), nose_b(small['sniff'][1], '-low')

    # --- the stare -------------------------------------------------------------------------------------------------------------
    def glare(p, r):                                                    # noses about 20 short of the line, eyes narrowed
        return but(p, wide=1.05, brow=-1.0, look=(3.0, 0.0), **lids(0.2)), r
    dip = (line[0] - 95) * 0.5
    ST_A, ra = glare(st(head=(0, -13 + dip, 16), chest=(0, -7, 6), hyaw=38.0, hpitch=2.0, **ears(8)), 0)
    ST_B, rb = glare(si(head=(12, -13 + dip, 9), chest=(5, -6, 3), lean=4.0, hyaw=38.0, hpitch=0.0, chest_w=20.0, fl=(4, 2, 0), fr=(4, 2, 0), **ears(8)), 0)
    edge = lambda p: (K.camera() @ K.v3(model(p).record['head'][0]))[0] + SKULLX(model)          # face half turned: the cheek is in front of the nose
    ra, rb = edge(ST_A) + 9, edge(ST_B) + 9
    creep = lambda w: lambda t: {'head': (w[0] * (0.5 - 0.5 * math.cos(TAU * t)), 0, w[1] * (0.5 - 0.5 * math.cos(TAU * t))), 'ear_r': -10 * ear * bump(t, 0.55, 0.72), 'tail': (0, 0, 3 * bump(t, 0.2, 0.5), 9 * bump(t, 0.25, 0.6))}
    for s, base, G, r, w, own in (('a', STAND, ST_A, ra, (0, 4), None), ('b', SIT, ST_B, rb, (4, 0), HANDS)):
        e = 'stand' if s == 'a' else 'sit'
        poses['stare-' + s] = G
        one(f'stare_contest-{s}-in', 0.6, [(0, base), (0.12, dict(look=(4.0, 0.0), wide=1.1)), (0.6, G)], reach=r, own=own, a=e, b='stare-' + s)
        one(f'stare_contest-{s}-loop', 1.0, [(0, G), (1.0, G)], reach=r, own=own, a='stare-' + s, b='stare-' + s, loop=True, over=creep(w))
    one('stare_contest-a-out', 1.4, [(0, ST_A), (0.5, {}), (0.74, st(head=(0, 9, -3), chest=(0, 5, 0), hpitch=14.0, happy=1.0, hyaw=30.0, **lids(1.0))), (1.1, {}), (1.2, lids(0.0)), (1.4, STAND)], reach=ra,
        over=wag(0.6, 1.3, 3), a='stare-a', b='stand')
    one('stare_contest-b-out', 1.4, [(0, ST_B), (0.10, dict(wide=1.2, brow=0.0, **lids(0.0))), (0.2, lids(1.0)), (0.36, si(hyaw=4.0, head=(3, -5, 4), hpitch=0.0, chest_w=6.0, look=(0.0, 0.0), wide=1.0, **lids(1.0))), (0.50, lids(0.0)), (0.62, si(hyaw=-26.0, head=(-6, 0, -1), look=(-3.0, -1.0), hpitch=0.0, wide=1.0, chest_w=-6.0, **ears(-12))), (0.8, {}),
                                     (1.12, si(head=(0, 1, 0), hyaw=0.0, hpitch=4.0, **ears(0))), (1.4, SIT)], reach=rb, own=HANDS,
        over=both(lambda t: dict(ear_l=-22 * ear * bump(t, 0.42, 0.6), hyaw=10 * wave(t, 0.8, 1.16, 2), hroll=4 * wave(t, 0.82, 1.18, 2))), a='stare-b')

    # --- come and play ---------------------------------------------------------------------------------------------------------------
    fwd = 22 + low
    BOW = st(chest=(0, -(C[1] - 27 - low / 4), 6), chest_p=-8.0, hip=(0, 9, -2), hip_p=-14.0, head=(0, -34 + low / 3, 10), hpitch=10.0, fl=(0, 0, fwd), fr=(0, 0, fwd - 10), mouth=0.35, look=(1.0, 2.0), wide=1.08, **(tail or {}))
    UP = lambda b: lambda t: (0, 26 * max(0.0, math.sin(math.pi * (t - b) / 0.26)) if b < t < b + 0.26 else 0.0)
    jump = lambda p, a, z, y=6: {f: [(a, z, [((a + z) / 2, (p[f][0], y, p[f][2]), -26)])] for f in ('fl', 'fr', 'bl', 'br')}
    s = jump(STAND, 1.36, 1.66)
    s = {f: ([(0.10, 0.28, 7), (0.90, 1.08, 7)] if f == 'fl' else [(0.18, 0.38, 7), (0.96, 1.14, 7)] if f == 'fr' else []) + v for f, v in s.items()}
    one('play_bow-a', 2.2, [(0, STAND), (0.10, st(head=(0, 4, 0), wide=1.06)), (0.48, BOW), (0.9, {}), (1.12, st(head=(0, 3, 0), mouth=0.3)), (1.30, st(hip=(0, -7, 0), chest=(0, -8, 0), head=(0, -9, 2), fat=1.03)),
                            (1.50, st(hip=(0, 3, 0), chest=(0, 4, 0), head=(0, 6, 0), fat=0.97, mouth=0.4, **ears(-8))), (1.72, st(hip=(0, -8, 0), chest=(0, -9, 0), head=(0, -11, 2), fat=1.04, mouth=0.2, **ears(8))),
                            (1.92, st(head=(0, 3, 0))), (2.2, STAND)], reach=60 + r_a, steps=s, path=UP(1.38), a='stand', b='stand', over=both(wag(0.4, 1.0, 3, (6, 13, 20, 28)), lambda t: dict(hip=(5 * wave(t, 0.45, 0.95, 2), 0, 0))))
    HALF = but(BOW, yaw=72.0, bl=(SIT['bl'][0], 0, STAND['bl'][2]), br=(SIT['br'][0], 0, STAND['br'][2]))
    s = {'fl': [(0.50, 0.80, [(0.62, (1.7 * STAND['fl'][0], 30, SIT['fl'][2] + 26), -14)]), (1.30, 1.62, 9)], 'fr': [(0.44, 0.74, [(0.56, (1.7 * STAND['fr'][0], 30, SIT['fr'][2] + 26), -14)]), (1.30, 1.56, 9)], 'bl': [(0.48, 0.74, 13), (1.50, 1.86, [(1.71, (SIT['bl'][0], 11, 4), -26)])], 'br': [(0.58, 0.88, 17), (1.55, 1.86, [(1.71, (SIT['br'][0], 11, 10), -26)])]}
    one('play_bow-b', 2.2, [(0, SIT), (0.2, si(hyaw=34.0, look=(3.0, -1.0), wide=1.1, head=(2, 2, 0))), (0.42, si(hyaw=35.0, chest=(0, -5, 4), head=(4, -7, 10))), (0.88, HALF), (1.28, {}),
                            (1.52, but(turned, mouth=0.4, fat=0.97)), (1.72, but(si(chest=(0, 5, 0), head=(0, 10, -1), hyaw=14.0, mouth=0.45, fl=(12, 8, 2), fr=(-12, 8, 2), fat=0.96, **ears(-10)), yaw=10.0)),
                            (1.88, si(chest=(0, -10, 3), head=(0, -15, 5), fat=1.05, hyaw=10.0, **ears(8))), (2.02, si(head=(0, 3, 0))), (2.2, SIT)], reach=60 + r_b, steps=s, path=UP(1.58),
        own={'fl': [(-1, 0.52, 0.1), (1.34, 99, 0.16)], 'fr': [(-1, 0.46, 0.1), (1.34, 99, 0.16)]}, over=wag(0.85, 1.35, 2, (6, 13, 20, 28)))

    # --- a wash for a friend --------------------------------------------------------------------------------------------------------------
    LEAN_A = meet(st(head=(0, 0, 26), chest=(0, 6, 12), hip=(0, 1, 7), hyaw=66.0, hpitch=-4.0, look=(2.0, -1.0), brow=0.0, **lids(1.0)), cheek[0])
    CHEEK_B = si(head=(15, cheek[1], 4), chest=(5, 0.45 * cheek[1], 2), hyaw=-16.0, hroll=17.0, lean=4.0, fl=(3, 0, 0), fr=(3, 0, 0), happy=1.0, **lids(1.0))
    poses.update({'wash-a': LEAN_A, 'wash-b': CHEEK_B})
    rw_a, rw_b = mouth(LEAN_A)[0] - 2, mouth(CHEEK_B)[0] + 0
    head_b = K.camera() @ K.v3(model(CHEEK_B).record['head'][0])
    rw_b = head_b[0] + SKULLX(model) * 0.92
    lick = lambda t: sum(math.sin(math.pi * (t - a) / 0.4) ** 1.5 if a < t < a + 0.4 else 0.0 for a in (0.2, 1.0))
    rise = lambda t: sum((K.ease((t - a) / 0.4) - K.ease((t - a - 0.4) / 0.2)) if a < t < a + 0.6 else 0.0 for a in (0.2, 1.0))

    def wash(G, r, tag=''):
        lift = lambda a, b: {f: [(a + d, b + d, 6)] for f, d in (('fl', 0.0), ('fr', 0.04))} if G['fl'][1] > 18 else None        # its paws up onto its friend
        one(f'mutual_groom-a{tag}-in', 0.6, [(0, STAND), (0.12, dict(hyaw=36.0, look=(3.0, 0.0))), (0.6, G)], steps=lift(0.14, 0.54), reach=r, a='stand', b='wash-a' + tag)
        one(f'mutual_groom-a{tag}-loop', 1.6, [(0, G), (1.6, G)], reach=r, a='wash-a' + tag, b='wash-a' + tag, loop=True,
            over=lambda t: dict(tongue=0.9 * lick(t), head=(0, 9 * float(rise(t)) - 3 * float(rise(t) > 0) * 0, 1.5 * lick(t)), hpitch=9 * float(rise(t)), chest=(0, 7 * float(rise(t)), 0), tail_w=(0, 2 * math.sin(TAU * t / 1.6), 4 * math.sin(TAU * t / 1.6), 7 * math.sin(TAU * t / 1.6))))
        one(f'mutual_groom-a{tag}-out', 0.6, [(0, G), (0.24, st(hyaw=34.0, head=(0, 3, 6), happy=1.0, **lids(1.0))), (0.42, lids(0.0)), (0.6, STAND)], steps=lift(0.04, 0.40), reach=r, a='wash-a' + tag, b='stand')
    wash(LEAN_A, rw_a)
    if 'wash' in small:
        poses['wash-a-low'] = low_ = meet(but(LEAN_A, chest=C), small['wash'])
        wash(low_, mouth(low_)[0] - 2, '-low')
    one('mutual_groom-b-in', 0.6, [(0, SIT), (0.16, si(hyaw=26.0, look=(3.0, 0.0), head=(2, 1, 0))), (0.6, CHEEK_B)], reach=rw_b, own=HANDS, b='wash-b')
    one('mutual_groom-b-loop', 1.6, [(0, CHEEK_B), (1.6, CHEEK_B)], reach=rw_b, own=HANDS, a='wash-b', b='wash-b', loop=True,
        over=lambda t: dict(head=(-2 * lick(t) + 2.5 * float(rise(t)), 4 * float(rise(t)), 0), hroll=-5 * float(rise(t)), chest=(1.5 * float(rise(t)), 0, 0)))
    one('mutual_groom-b-out', 0.6, [(0, CHEEK_B), (0.2, dict(lid_l=0.4, lid_r=0.4)), (0.34, si(hyaw=22.0, head=(2, 2, 0), **lids(0.0))), (0.6, SIT)], reach=rw_b, own=HANDS, a='wash-b')

    # --- side by side ------------------------------------------------------------------------------------------------------------------------
    LEAN = si(lean=6.0, chest=(6, -3, 0), head=(18, -7, 2), hroll=13.0, hyaw=4.0, hpitch=1.0, fl=(6, -3, 0), fr=(6, -3, 0), brow=0.0, happy=0.0, **lids(1.0))
    poses['lean'] = LEAN
    PAST = but(LEAN, lean=LEAN['lean'] + 3, head=tuple(a + b for a, b in zip(LEAN['head'], (3, -3, 0))), hroll=LEAN['hroll'] + 4)           # it leans too far, and settles
    c = K.camera() @ K.v3(model(LEAN).record['head'][0])
    r_l = c[0] + SKULLX(model) * 0.985
    parts = [book[n] for n in (('walk-start', 'sit-down-moving') if 'sit-down-moving' in book else ('sit-down',))]           # a step nearer, and down: one with a long nose starts further off
    T0 = sum(c.T for c in parts)

    def in_a(t):
        for c in parts:
            if t < c.T:
                return c.pose(t)
            t -= c.T
        return tail_in(t)

    SCOOT = 24.0 if len(parts) > 1 else 0.0                                      # and then it shuffles up on its bottom
    scoot = lambda t: (SCOOT * float(K.ease((t - 0.04) / 0.26)), 0.0)

    def nearer(t):
        x = 0.0
        for c in parts:
            x += c.path(min(t, c.T))[0] if c.path else 0.0
            t = max(0.0, t - c.T)
        return (x + scoot(t)[0], 0.0)
    tail_in = move(1.2 - T0 + 0.4, [(0, SIT), (1.34 - T0, but(PAST, **lids(0.2))), (1.6 - T0, LEAN)],
                   dict(bl=[(0.02, 0.17, 12)], br=[(0.13, 0.30, 12)]) if SCOOT else None, scoot if SCOOT else None, own=HANDS)
    book.clip('sit_together-a-in', in_a, 1.6, 'stand', 'lean', path=nearer, note=f'reach {r_l + nearer(9)[0]:.0f}')
    one('sit_together-b-in', 1.6, [(0, SIT), (0.3, si(hyaw=30.0, look=(3.0, 0.0), head=(2, 1, 0))), (0.9, si(hyaw=12.0, head=(3, 3, 0), hip=(0, 3, 0), chest=(1, 3, 0))), (1.36, but(PAST, **lids(0.2))), (1.6, LEAN)], reach=r_l, own=HANDS, b='lean')

    def slow(late, more):                                               # they breathe out of step, and each does one small thing of its own
        def f(t):
            u = (t + late) % 3.0
            v = 0.5 - 0.5 * math.cos(math.pi * u / 1.4) if u < 1.4 else 0.5 + 0.5 * math.cos(math.pi * (u - 1.4) / 1.6)
            v -= 0.5 - 0.5 * math.cos(math.pi * late / 1.4)
            return dict(breath=v, chest=(0, v, 0), head=(0.4 * v, 1.6 * v, 0), hroll=-1.0 * v, fl=(0, v, 0), fr=(0, v, 0), tail=(0, 0, v, 4 * v))
        return both(f, more)
    snuggle = lambda t: dict(hroll=4 * bump(t, 1.2, 2.2), head=(2.5 * bump(t, 1.2, 2.2), -2.0 * bump(t, 1.2, 2.2), 0), happy=0.0)
    peek = lambda t: dict(lid_l=-0.75 * hold(t, 1.75, 2.35, 0.1), look=(2.0 * hold(t, 1.75, 2.35, 0.1), 1.0 * hold(t, 1.75, 2.35, 0.1)), ear_l=-14 * ear * bump(t, 1.7, 1.95), tail=(0, 0, 4 * bump(t, 1.8, 2.5), 14 * bump(t, 1.85, 2.6)))
    for s, off, more, open_ in (('a', 0.0, snuggle, 0.3), ('b', 0.9, peek, 0.22)):
        one(f'sit_together-{s}-loop', 3.0, [(0, LEAN), (3.0, LEAN)], reach=r_l, own=HANDS, a='lean', b='lean', loop=True, over=slow(off, more))
        one(f'sit_together-{s}-out', 1.0, [(0, LEAN), (open_, dict(lid_l=0.35, lid_r=0.45)), (open_ + 0.32, si(head=(0, 5, -2), chest=(0, 3, 0), hpitch=10.0, **lids(0.0))), (1.0, SIT)], reach=r_l, own=HANDS, a='lean', over=blink(0.78))

    # --- a panda comes to lean on you (panda_scenes.py, panda_snuggle-a: its weight arrives at 2.05, and it is asleep by 3.0) ----------------
    HELD = but(LEAN, happy=0.85)
    poses['snug-b'] = HELD
    rock = si(lean=-5.0, chest=(-4, -3, 0), head=(-9, -4, 0), hroll=-7.0, hyaw=12.0, look=(2.0, 0.0), wide=1.12, **ears(-8))
    one('panda_snuggle-b-in', 3.4, [(0, SIT), (0.28, si(hyaw=30.0, look=(4.0, 0.0), wide=1.08, head=(1, 2, 0))), (0.85, {}), (1.15, si(hyaw=10.0, look=(1.0, 0.0), head=(0, 1, 0))), (1.55, si(hyaw=26.0, look=(4.0, 1.0), head=(1, 1, 0), hpitch=-3.0)),
                                    (2.0, {}), (2.2, rock), (2.42, {}), (2.85, but(PAST, happy=0.0, **lids(0.35))), (3.4, HELD)], reach=r_l, own=HANDS, b='snug-b', over=blink(0.95))

    def dozing(t):                                                      # the panda nuzzles in at 1.7: it answers a fifth of a second behind
        v = float(K.ease(t / 1.9)) if t < 1.9 else 1 - float(K.ease((t - 1.9) / 2.1))
        n = bump(t, 1.95, 2.95)
        return dict(breath=v, chest=(1.0 * n, v, 0), head=(0.4 * v + 2.5 * n, 1.6 * v - 2.0 * n, 0), hroll=4.0 * n - v, fl=(0, v, 0), fr=(0, v, 0), tail=(0, 0, 3 * bump(t, 2.1, 3.0), 10 * bump(t, 2.2, 3.2)))
    one('panda_snuggle-b-loop', 4.0, [(0, HELD), (4.0, HELD)], reach=r_l, own=HANDS, a='snug-b', b='snug-b', loop=True, over=dozing)
    one('panda_snuggle-b-out', 1.6, [(0, HELD), (0.4, dict(happy=0.2, lid_l=0.4, lid_r=0.5)), (0.8, si(hyaw=30.0, look=(3.0, 0.0), head=(1, 3, 0), hpitch=5.0, **lids(0.0))), (1.15, {}), (1.6, SIT)], reach=r_l, own=HANDS, a='snug-b', over=blink(1.0))

    # --- bonk ----------------------------------------------------------------------------------------------------------------------------------
    BONK = meet(st(head=(0, 0, 8), hyaw=66.0, hpitch=-14.0, chest=(0, -2, 2), fat=1.04, tight=1.0, **lids(1.0)), line[0] - 4)
    poses['bonk'] = BONK
    r_k = max(edge(BONK), mouth(BONK)[0]) - press

    go_in = 'walk' if quick else 'stand'                            # out of its own walk; heads touch at 0.10, as the whole cast's do
    near = 29.5 if quick else 12.0

    def back(a, far, high):
        def go(t):
            w = min(1.0, max(0.0, (t - a + 0.16) / 0.36))
            v = (t - a + 0.13) / 0.30
            return (-far * (1 - (1 - w) ** 1.6) + near * min(1.0, t / 0.10), high * math.sin(math.pi * v) if 0 < v < 1 else 0.0)
        return go
    for nm, a, far, high in (('a', 0.427, 46, 25), ('b', 0.46, 36, 17)):
        z0, z1, r = a - 0.16, a + 0.20, 4.0 if nm == 'a' else -4.0
        one(f'bump-{nm}', 1.6, [(0, poses[go_in]), (0.10, BONK), (0.15, but(BONK, fat=1.07, head=(0, BONK['head'][1] - 2, BONK['head'][2] + 1), chest=(0, BONK['chest'][1], BONK['chest'][2] + 6), hroll=r)),
                                (0.20, but(BONK, fat=1.10, head=(0, BONK['head'][1] - 5, BONK['head'][2]), chest=(0, BONK['chest'][1] + 2, BONK['chest'][2] + 8), hroll=r)), (0.24, {}),
                                (a, st(hyaw=36.0, chest=(0, 9, -6), chest_p=16.0, head=(0, 13, -12), hpitch=14.0, fat=0.97, wide=1.2, **ears(-16))),
                                (a + 0.24, st(hip=(0, -9, 0), chest=(0, -7, -4), head=(0, -10, -5), fat=1.05, wide=1.15, hyaw=36.0, **ears(8))), (1.04, st(head=(0, 1, -2), wide=1.15, hyaw=36.0)),
                                (1.30, st(head=(0, 0, -1), look=(-3.0, 0.0), hyaw=20.0)), (1.6, STAND)], reach=r_k + near, a=None, b='stand', path=back(a, far, high),
            steps={f: [(0.0, 0.17 if f[0] == 'f' and BONK[f][1] > 18 else 0.10, 4), (z0, z1, [(a, (STAND[f][0], 6, STAND[f][2] + 6), -20)])] for f in ('fl', 'fr', 'bl', 'br')}, over=both(blink(0.94, d=0.14), lambda t: dict(hyaw=8 * wave(t, 0.78, 1.10, 2), hroll=5 * wave(t, 0.80, 1.12, 2))))


def _rel(base, k):
    """The pose with places moved by, and everything else set to."""
    q = dict(base)
    for n, v in k.items():
        q[n] = tuple(a + b for a, b in zip(base[n], v)) if n in ('head', 'chest', 'hip', 'fl', 'fr', 'bl', 'br', 'tail') else v
    return q


def SKULLX(model):
    return float(sys_mod(model).SKULL[0])


def sys_mod(model):
    import sys
    return sys.modules[model.__module__]
