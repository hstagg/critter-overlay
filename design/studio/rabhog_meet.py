"""The rabbit's and the hedgehog's halves of the scenes any two critters share, to the kitten's beats (shared-scene-beats.md in
the notes). The times are the same for both, so they are written once, here; each species hands over its own poses.

    python design/studio/rabhog_meet.py OUT.png A-MODULE:CLIP:SECONDS B-MODULE:CLIP:SECONDS ...     pairs, staged, as stills
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
from kit_act import act, add, blink, both, bump, hold

ALL4 = ('fl', 'fr', 'bl', 'br')
ease = lambda u: float(K.ease(u))


def but(p, **k):
    return {**p, **k}


def putter(model):
    def put(p, x, y, body=(('head', 1.0), ('chest', 0.35), ('hip', 0.15))):
        """The same pose with its nose at (x, y): the head goes most of the way and the body leans after it."""
        p = dict(p)
        for _ in range(5):
            n = K.camera() @ model(p).record['anchors']['mouth']
            d = K.rot(p['yaw']).T @ K.v3(x - n[0], (y - n[1]) / math.cos(math.radians(K.CAM_PITCH)), 0)
            for k, f in body:
                if k in p:
                    p[k] = tuple(float(v + f * e) for v, e in zip(p[k], d))
        return p
    return put


def rooted(p, base):
    """The same pose with its feet left where `base` has them, though the body has turned."""
    p, d = dict(p), p['yaw'] - base['yaw']
    for f, sd in (('fl', 1), ('fr', -1), ('bl', 1), ('br', -1)):
        if base[f][1] < 6:
            p[f], p[f + '_w'] = tuple(float(v) for v in K.rot(d).T @ K.v3(base[f])), base[f + '_w'] - sd * d
    return p


def hop(a, b, h, x=0.0):
    """Off the ground from a to b."""
    return lambda t: (x * ease((t - a) / (b - a)), h * 4 * (u := (t - a) / (b - a)) * (1 - u) if a < t < b else 0.0)


def off(a, b, P, tuck=6.0, lag=0.02):
    """All four feet off the ground from a to b, the hind ones last."""
    return {f: [(a - (0.0 if f[0] == 'b' else 0.03), b + (lag if f[0] == 'b' else 0.0), [((a + b) / 2, (P[f][0], tuck, P[f][2]), -18)])] for f in ALL4}


def join(*feet):
    return {f: sorted(sum((list(q.get(f, [])) for q in feet), [])) for f in ALL4}


def waits(T, keys, steps=None, **k):
    """act() for the one that waited: paws it holds up in front of it go with its body, and are not left where they were."""
    steps, full, cur = dict(steps or {}), [], {}
    for t, d in keys:
        cur = {**cur, **d}
        full.append((t, cur))
    for f in ('fl', 'fr'):
        if full[0][1][f][1] > 6 and f not in steps:
            steps[f] = [(0.0, T, [(t, q[f], q[f + '_p']) for t, q in full[1:-1]])]
    return act(T, keys, steps, **k)


def lick(t):
    """0 up to 1, slowly, and quickly back: the drag of a tongue."""
    return sum(ease((t - a) / 0.26) - ease((t - a - 0.26) / 0.14) for a in (0.08, 0.52))


def pairs(scene, S):
    """S: a species' poses, reaches and habits (see rabbit_scenes.py)."""
    STAND, SIT, lag, sniffs, look = S['stand'], S['sit'], S['lag'], S['sniffs'], S['look']
    perk, back_ = S['perk'], S['ears_back']
    # --- sniff ------------------------------------------------------------------------------------------------------------------
    RA, RB = S['reach']['sniff']
    glad = dict(lid_l=1.0, lid_r=1.0, happy=1.0)
    scene('sniff-a', RA, act(2.4, [(0, STAND), (0.14, dict(look, **perk)), (0.5, but(S['near'], **perk)), (1.5, {}), (1.76, but(S['pleased'], **glad)), (2.05, {}), (2.4, STAND)],
                             S['creep'], lag=lag, over=sniffs((0.58, 0.74), (0.88, 1.04), (1.18, 1.34))), 2.4, 'stand', 'stand', fast=[(0.55, 1.45)])
    scene('sniff-b', RB, waits(2.4, [(0, SIT), (0.12, dict(look=(4.0, 0.0))), (0.4, rooted(but(SIT, yaw=10.0, hyaw=36.0, look=(3.0, 0.0), **perk), SIT)), (0.7, but(S['unsure'], **back_)), (1.05, {}),
                                   (1.5, but(S['meet'], **perk)), (1.8, {}), (2.05, but(SIT, hyaw=14.0, hroll=4.0, **glad)), (2.4, SIT)], lag=lag, over=both(blink(0.95), sniffs((1.50, 1.74)))), 2.4, 'sit', 'sit', fast=[(1.45, 1.8)])
    # --- stare --------------------------------------------------------------------------------------------------------------------
    A, B = S['stare']

    def creeping(d):
        return both(lambda t: dict(head=(0, 0, 2 - 2 * math.cos(2 * math.pi * t))), lambda t: S['twitch'](t, d))
    for h, P0, P, d, R in (('a', STAND, A, 0.10, RA), ('b', SIT, B, 0.45, RB)):
        n0 = 'stand' if h == 'a' else 'sit'
        scene(f'stare_contest-{h}-in', R, waits(0.6, [(0, P0), (0.12, dict(look, wide=1.06)), (0.6, P)], lag=lag), 0.6, n0, f'stare-{h}', pose_=P)
        scene(f'stare_contest-{h}-loop', R, lambda t, P=P, d=d: add(dict(P), creeping(d)(t)), 1.0, f'stare-{h}', f'stare-{h}', loop=True)
    scene('stare_contest-a-out', RA, act(1.4, [(0, A), (0.5, {}), (0.78, but(S['proud'], **glad)), (1.12, {}), (1.4, STAND)], lag=lag), 1.4, 'stare-a', 'stand')
    scene('stare_contest-b-out', RB, waits(1.4, [(0, B), (0.14, dict(lid_l=1.0, lid_r=1.0, wide=1.0)), (0.36, rooted(but(SIT, yaw=6.0, hyaw=6.0, lid_l=1.0, lid_r=1.0), SIT)), (0.48, but(SIT, hyaw=-24.0, hpitch=-3.0, look=(-3.0, -2.0))), (0.76, {}), (1.4, SIT)],
                                         lag=lag, over=S['shake'](0.80, 1.20, 0.6)), 1.4, 'stare-b', 'sit', fast=[(0.10, 0.50), (0.78, 1.2)])
    # --- play bow -----------------------------------------------------------------------------------------------------------------
    RP, BOW, UP, JOY = S['reach']['play_bow'], S['bow'], S['up'], dict(happy=1.0, lid_l=0.12, lid_r=0.12, mouth=0.4)
    gather, spring, high = S['gather'], S['spring'], S['bounce']
    step = S['step']
    reach_out = lambda a, b: dict(fr=[(a, a + 0.20, step)], fl=[(a + 0.07, a + 0.27, step)])
    ga = hop(1.36, 1.64, high)
    scene('play_bow-a', RP, act(2.2, [(0, STAND), (0.12, but(gather, **look)), (0.5, BOW), (0.9, {}), (1.12, but(STAND, **JOY)), (1.30, but(gather, **JOY)), (1.5, but(spring, **{**JOY, 'mouth': 0.6})),
                                      (1.70, but(gather, **JOY)), (1.92, but(STAND, happy=1.0, lid_l=0.1, lid_r=0.1)), (2.2, STAND)],
                                join(reach_out(0.12, 0), reach_out(0.90, 0), off(1.36, 1.64, STAND)), path=ga, lag=lag, over=S['wag'](0.44, 0.96)), 2.2, 'stand', 'stand', fast=[(0.42, 0.96), (1.28, 1.75)], path=ga)
    turn_up, turn_down = S['turn_up'], S['turn_down']
    gb = lambda t: tuple(p + q for p, q in zip(hop(1.57, 1.83, high * 0.8)(t), S['turn_hop'](t)))
    scene('play_bow-b', RP, waits(2.4, [(0, SIT), (0.16, dict(look=(4.0, 0.0), hyaw=20.0, wide=1.08)), (0.54, UP), (0.9, but(BOW, yaw=UP['yaw'])), (1.28, {}), (1.44, but(UP, **JOY)), (1.54, but(gather, yaw=UP['yaw'], **JOY)),
                                      (1.70, but(spring, yaw=UP['yaw'], **{**JOY, 'mouth': 0.6})), (1.88, but(gather, yaw=UP['yaw'] - 8, **JOY)), (2.14, S['down']), (2.4, SIT)],
                                join(turn_up, reach_out(0.62, 0), reach_out(1.26, 0), off(1.57, 1.83, STAND), turn_down), path=gb, lag=lag, over=S['wag'](0.86, 1.32)), 2.4, 'sit', 'sit', fast=[(0.2, 0.56), (0.84, 1.32), (1.5, 2.2)], path=gb)
    # --- one washes the other --------------------------------------------------------------------------------------------------------
    GA, GB = S['groom']
    RG, RGB = S['reach']['groom']

    def washing(t):
        v, out = lick(t), sum(hold(t, a - 0.04, a + 0.32, 0.07) for a in (0.08, 0.52))
        see = hold(t, 1.06, 1.40, 0.10)                                       # two licks, then a look at how it is going
        return dict(tongue=min(1.0, out) * S.get('tongue', 1.0), head=(0, S['lick'] * v, -2 * v - 3 * see), hpitch=11 * v, lid_l=-see, lid_r=-see, **{k: 0.5 * e * see for k, e in perk.items()})

    def pressed(t):                                                      # it leans its cheek into the tongue, as they do: away from it reads as dislike
        v = lick(max(0.0, t - 0.07))
        return dict(head=(2 * v, -1.0 * v, 0), hroll=4 * v, **{k: 0.5 * e * v for k, e in back_.items() if k.endswith('l')})
    scene('mutual_groom-a-in', RG, act(0.6, [(0, STAND), (0.12, look), (0.6, GA)], lag=lag), 0.6, 'stand', 'groom-a', pose_=GA)
    scene('mutual_groom-a-loop', RG, lambda t: add(dict(GA), washing(t)), 1.6, 'groom-a', 'groom-a', loop=True, fast=[(0.0, 1.0)])
    scene('mutual_groom-a-out', RG, act(0.6, [(0, GA), (0.2, dict(lid_l=0.2, lid_r=0.2)), (0.6, STAND)], lag=lag), 0.6, 'groom-a', 'stand')
    scene('mutual_groom-b-in', RGB, waits(0.6, [(0, SIT), (0.16, dict(look=(4.0, 0.0))), (0.6, GB)], lag=lag), 0.6, 'sit', 'groom-b', pose_=GB)
    scene('mutual_groom-b-loop', RGB, lambda t: add(dict(GB), pressed(t)), 1.6, 'groom-b', 'groom-b', loop=True, fast=[(0.0, 1.07)])
    scene('mutual_groom-b-out', RGB, waits(0.6, [(0, GB), (0.25, dict(hroll=3.0)), (0.6, SIT)], lag=lag), 0.6, 'groom-b', 'sit')
    # --- side by side, leaning ----------------------------------------------------------------------------------------------------------
    T_, (RT, CLOSER) = S['lean'], S['reach']['together']

    def dozing(first, more):
        def f(t):
            v = ease((t - first) / 1.0) * (1 - ease((t - first - 1.0) / 1.1))
            return add(dict(T_), both(lambda t: dict(breath=v, head=(0, 3.5 * v, 0), hroll=-1.2 * v), more)(t))
        return f
    past = but(T_, hroll=T_['hroll'] + 2.5, lean=T_['lean'] - 1.5, lid_l=0.2, lid_r=0.2)
    keys, feet, come = S['come'](CLOSER)
    scene('sit_together-a-in', RT, act(1.6, [(0, STAND), *keys, (1.0, SIT), (1.28, past), (1.6, T_)], feet, path=come, lag=lag), 1.6, 'stand', 'together', fps=30, path=come, pose_=T_)
    scene('sit_together-a-loop', RT - CLOSER, dozing(0.0, S['small'][0]), 3.0, 'together', 'together', loop=True, fps=10)
    keys, feet, away = S['go'](CLOSER)
    scene('sit_together-a-out', RT - CLOSER, act(1.0, [(0, T_), (0.26, but(SIT, lid_l=0.1, lid_r=0.1)), *keys, (1.0, STAND)], feet, path=away, lag=lag), 1.0, 'together', 'stand', fps=30, path=away)
    nearer = lambda t: (5 * ease((t - 0.78) / 0.24), 0.0)
    shuffle = lambda a, order: {f: [(a + i * 0.05, a + 0.16 + i * 0.05, 3)] for i, f in enumerate(order) if SIT[f][1] < 6}
    scene('sit_together-b-in', RT - CLOSER + 5, waits(1.6, [(0, SIT), (0.2, dict(hyaw=26.0, look=(4.0, 0.0))), (0.7, dict(hyaw=18.0)), (0.9, but(SIT, hyaw=6.0)), (1.10, {}), (1.30, past), (1.6, T_)], shuffle(0.76, ('fl', 'bl', 'fr', 'br')), path=nearer, lag=lag),
          1.6, 'sit', 'together', path=nearer, fast=[(0.76, 1.4)])
    scene('sit_together-b-loop', RT - CLOSER, dozing(0.85, S['small'][1]), 3.0, 'together', 'together', loop=True, fps=10)
    apart = lambda t: (-5 * ease((t - 0.5) / 0.24), 0.0)
    scene('sit_together-b-out', RT - CLOSER, waits(1.0, [(0, T_), (0.36, dict(lid_l=0.1, lid_r=0.1, hroll=4.0)), (0.6, SIT), (1.0, SIT)], shuffle(0.46, ('fr', 'br', 'fl', 'bl')), path=apart, lag=lag), 1.0, 'together', 'sit', path=apart)
    # --- the panda leans on it: panda-snuggle-beats.md has the panda's times ----------------------------------------------------------------
    SNUG = but(T_, head=tuple(v + d for v, d in zip(T_['head'], (-2, -4, 0))), hroll=T_['hroll'] - 4, lean=T_['lean'] + 4, happy=1.0)
    give = but(SNUG, lid_l=0.0, lid_r=0.0, wide=1.2, happy=0.0, lean=T_['lean'] + 11, hroll=-4.0, head=tuple(v + d for v, d in zip(SNUG['head'], (-6, -5, 0))), **back_)
    scene('panda_snuggle-b-in', RT - CLOSER, waits(3.4, [(0, SIT), (0.12, dict(look=(4.0, 0.0))), (0.3, dict(hyaw=24.0, **perk)), (0.72, {}), (0.96, dict(look=(-2.0, 1.0), hyaw=-10.0)), (1.40, {}), (1.52, dict(look=(4.0, 1.0))), (1.90, dict(hyaw=6.0)),
                                                         (2.03, {}), (2.13, give), (2.32, {}), (2.80, but(SNUG, lid_l=0.2, lid_r=0.2, happy=1.0)), (2.92, dict(lid_l=1.0, lid_r=1.0)), (3.4, SNUG)], lag=lag, over=blink(0.86)), 3.4, 'sit', 'snug', fast=[(1.98, 2.4)], pose_=SNUG)

    def together(t):
        v = ease(t / 1.7) if t < 1.7 else 1 - ease((t - 1.7) / 2.3)
        return dict(breath=v, head=(0, 3.0 * v, 0), hroll=2.0 * bump(t, 1.95, 2.75))
    scene('panda_snuggle-b-loop', RT - CLOSER, lambda t: add(dict(SNUG), together(t)), 4.0, 'snug', 'snug', loop=True, fps=10)
    scene('panda_snuggle-b-out', RT - CLOSER, waits(1.6, [(0, SNUG), (0.34, {}), (0.42, dict(lid_l=0.0, lid_r=0.0, happy=0.0)), (0.62, but(SIT, hroll=3.0)), (0.84, but(SIT, hyaw=22.0, hpitch=6.0, look=(3.0, 1.0))), (1.24, {}), (1.6, SIT)], lag=lag, over=blink(1.40)), 1.6, 'snug', 'sit')
    # --- bump! --------------------------------------------------------------------------------------------------------------------------
    HIT, PART = 0.10, 0.24                                               # heads touch; heads part. They start a little further off, or they are already touching
    for h, up, rise, late, side in (('a', 0.40, 1.0, 0.0, 1), ('b', 0.32, 0.62, 0.14, -1)):
        land, high = PART + up, S['knock'] * rise

        def flung(t, up=up, high=high, land=land):
            if t < PART:
                return (-16 + 20 * min(1.0, t / HIT) + 5 * ease((t - HIT) / (PART - HIT)), 0.0)
            return (9 - 36 * ease((t - PART + 0.06) / (up + 0.10)), high * math.sin(math.pi * (t - PART) / up) if t < land else 0.0)
        mid = PART + up / 2
        feet = {f: [(PART, land, [(mid, (STAND[f][0] * 1.2, 7, STAND[f][2] + (10 if f[0] == 'f' else 5)), 20)])] for f in ALL4}
        if late:
            feet['br'].append((land + 0.28, land + 0.44, 3))                # once it is up out of its crouch: any sooner and the heel meets the hip
            feet['fr'].append((land + 0.38, land + 0.54, step))
        scene('bump-' + h, S['reach']['bump'], act(1.6, [(0, S['walking']), (HIT, dict(lid_l=1.0, lid_r=1.0, tight=1.0)), (PART - 0.04, but(S['squash'], lid_l=1.0, lid_r=1.0, tight=1.0, fat=1.05, **back_)),
                                                         (mid, but(S['flung'], lid_l=0.0, lid_r=0.0, wide=1.18, **back_)), (land + 0.07, but(gather, wide=1.18, fat=1.04, hyaw=S['walking']['hyaw'], **back_)),
                                                         (0.92 + late, but(STAND, wide=1.12, hroll=4.0 * side)), (1.6, STAND)], feet, path=flung, lag=lag,
                                                   over=both(S['shake'](0.78 + late, 1.16 + late, 0.55), blink(1.24 + 1.4 * late))), 1.6, None, 'stand', fps=30, path=flung)


def still(a, b, zoom=3):
    """Two halves at one moment, as the game would lay them: a's origin its reach left of the line, b mirrored on the right, a in front."""
    import importlib
    from PIL import Image
    import kit_out as O
    got = []
    for spec in (a, b):
        m, c, t = spec.split(':')
        m = importlib.import_module(m)
        px, clip = K.PX, m.CLIPS[c]
        g = K.solve(m.model(clip.pose(float(t))))
        x, y = clip.path(float(t)) if clip.path else (0.0, 0.0)
        got.append((K.colour(g, m.LOOKS['common'], zoom), g, x - m.REACH[c], y))
    s, W, H = K.PX * zoom, 170, 215
    sh = Image.new('RGBA', (round(2 * W * s), round(H * s)), O.NIGHT + (255,))
    for i, (im, g, x, y) in reversed(list(enumerate(got))):
        X = (W + x + g.x0) * s
        if i:
            im, X = im.transpose(Image.FLIP_LEFT_RIGHT), (W - x - g.x0) * s - im.width
        sh.alpha_composite(im, (max(0, round(X)), max(0, round((H - 12 - y - g.y1) * s))))
    return sh


if __name__ == '__main__':
    from PIL import Image
    import kit_out as O
    a = [q for q in sys.argv[2:] if not q.startswith('--')]
    with O.gate():
        got = [still(p, q) for p, q in zip(a[::2], a[1::2])]
    cols = 4
    sh = Image.new('RGBA', (got[0].width * min(cols, len(got)), got[0].height * -(-len(got) // cols)))
    for i, im in enumerate(got):
        sh.paste(im, (i % cols * im.width, i // cols * im.height))
    sh.convert('RGB').save(sys.argv[1])
