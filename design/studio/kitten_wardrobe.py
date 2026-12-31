"""Everything the kitten and the golden kittens can wear: the other chats' things, made to this head's measurements (ottsq_wardrobe.py says what
each number of a FIT is), and the two that are cats' own, the lion's mane and the fish bow tie.

    python design/studio/kitten_wardrobe.py turned OUT.png item ...              each item at eight turns of the head
    python design/studio/kitten_wardrobe.py worn OUT.png clip:item,item:every ...  a clip in these, every so many pictures
"""
import importlib
import math
import os
import sys
import types

import numpy as np
from PIL import Image

import flat_wardrobe as F
import kit as K
import kit_export as E
import kit_out as O
import kitten_swordworn
import kitten_wear
import ottsq_wardrobe as W
import ottsq_wardrobe2 as W2
import pu_wardrobe as P
from kit import rot, v3
from kit_wear import seen
from kitten_model import SKULL

F.GONE['kitten'], F.LEAST['kitten'] = -0.30, 0.62                          # a clip is whole and then not at all, and never a sliver (flat_wardrobe.py)
F.BIGGER.update({('kitten', 'heart_glasses'): 1.2})                      # or its eyes stood out over the dip of the hearts
SP, BIG = 'kitten', 1.28                                                  # its head is this much bigger than the panda's, in the kit's units


def plain_head(s, R):
    """The skull and ears, only to be in the way. As the skull is from the front: `longer` draws it out as it turns, with the hat."""
    s.group('head', k=12 / BIG)
    s.egg('head', v3(0, 0, 0), SKULL / BIG, R, part='skull')
    ears(s, R, 1 / BIG)


def ears(s, R, m=1.0):
    """What an ear hides of a hat. Side on, the near one stood in the middle of every hat and cut it in two: as it comes round to us the hat
    goes over it, from its root up."""
    for sd in (1, -1):
        g = 'ear%d' % sd
        s.groups.pop(g, None)
        w = float(np.clip((sd * (K.camera() @ R[:, 0])[2] - 0.5) / 0.26, 0, 1))
        if w > 0.95:
            continue
        s.group(g, k=5 * m)
        E = R @ rot(0, 0, sd * 15) @ rot(sd * 16, 0)
        a, up = R @ v3(sd * 52, 41, -6) * m, lambda y: E @ v3(-sd * y / 45.5, y, 0) * m
        if w < 0.5:
            s.limb(g, a + up(50 * w), a + up(25), (28.5 - 18 * w) * m, 19.5 * m, flat=0.55, near=E[:, 2], part='ear')
        s.limb(g, a + up(max(25, 50 * w)), a + up(45.5), (19.5 - 21 * max(0.0, w - 0.5)) * m, 8.8 * m, flat=0.55, near=E[:, 2], part='ear')


def beanie(it):
    def scene(R, first=it['scene']):
        s, keep = first(R)
        ears(s, R)
        us, b = K.camera()[2], s.groups['brim']                              # the far side of its rim showed in scraps behind an ear
        b.forms[:] = [q for q in b.forms if us @ (q.c - R @ v3(0, 56, -4)) > -14]
        return s, keep
    return dict(it, scene=scene)


# Things are made for a head the panda's size and then made bigger whole, or a bow, a bell or a hem of a fixed size would be a small one on it.
FIT = dict(head=plain_head, dome=((0, 0, 0), tuple(SKULL / BIG)), side=70.5, ear=-3.0, brow=28.0, open=55.5, perch=51.5, across=31.5, crown=72 / BIG, neck=(30, 28, 8.5), down=((31, 31, 20), 58, 44), chest=(28, 24, 26),
           trunk=[((0, -26, 3), (28, 24, 26)), ((0, -14, -22), (35, 30, 29))], tall=0.80, face=(66, 52), hood=(94, 77, 75), lie=(8, 10), hump=8)
FLOOR = 50                                                               # a neck lower than this is too near the floor for a long end


def mane(s, R, f):
    """A lion's: sixteen locks round the face, and behind it a full head of hair. The ears come out through it."""
    (cx, cy, cz), (a, b, c) = f['dome']
    s.group('mane', k=5)
    s.egg('mane', R @ v3(cx, cy, cz - 14), (a + 9, b + 10, c + 2), R, part='back', cut=[((0, 0, 1), 8.0, 3.0)])
    for i in range(16):
        t = 2 * math.pi * (i + 0.5) / 16
        out = v3(math.cos(t), math.sin(t), 0)
        L = R @ np.stack([v3(out[1], -out[0], 0), out, v3(0, 0, 1)], 1)       # its own up is outward
        s.egg('mane', R @ v3(cx + out[0] * (a + 4), cy + out[1] * (b + 5), cz - 6), (15, 17, 15), L, part='lock')


def hairs(q):
    return (np.abs(q[:, 0]) < 1.3) & (q[:, 1] > 1) & (q[:, 1] < 12) & (q[:, 2] > -9)


def combed(q):
    t = np.degrees(np.arctan2(q[:, 1], q[:, 0])) % 45
    r = np.hypot(q[:, 0], q[:, 1])
    return (np.abs(t - 22.5) * r < 75) & (r > 26) & (r < 50)


MANE = K.Look('#E8A04F', {}, [('#C47A2E', ('lock',), hairs), ('#C47A2E', ('back',), combed)])


def fishes(s, R, f):
    """The fish bow tie: two of them, nose to nose at the knot."""
    rx, rz, drop = f['neck']
    at = v3(0, -drop - 5, rz + 5)
    for sd in (1, -1):
        g, L = 'fish%d' % sd, R @ rot(sd * 14)
        s.group(g, k=1.5)
        s.egg(g, R @ (at + v3(sd * 18, 0, -1)), (14, 9.5, 5.5), L, part='fish')
        n = R @ (at + v3(sd * 29, 0, -4))
        for up in (1, -1):
            s.limb(g, n, n + L @ v3(sd * 9, up * 7.5, 0), 2.5, 3.2, flat=0.7, near=L[:, 2], part='fin')
    s.group('eyes', k=0.5, ink=False)
    for sd in (1, -1):
        s.egg('eyes', R @ (at + v3(sd * 10.5, 2.2, 3.6)), (1.9, 2.1, 1.6), R, part='eye')
    s.group('knot', k=1)
    s.egg('knot', R @ (at + v3(0, 0, 3)), (5.5, 6, 5), R, part='knot')


FISH = K.Look('#7FBCF5', {'knot': '#F590B4', 'eye': W.LINE}, [('#4F8FD0', ('fish',), lambda q: (np.abs(np.abs(q[:, 0]) - 1.5 - 0.03 * q[:, 1] ** 2) < 0.9) & (np.abs(q[:, 1]) < 5.5))])


def real(f):
    """The same measurements in the kitten's own units."""
    size = lambda v: v * BIG if isinstance(v, (int, float)) else tuple(size(q) for q in v)
    return {k: v if k in ('head', 'tall') else [tuple(size(q) for q in v)] if k == 'trunk' else size(v) for k, v in f.items()}


def bigger(it):
    """It, BIG times the size: every form and place, but not the pen."""
    def scene(R, first=it['scene']):
        s, keep = first(R)
        for g in s.groups.values():
            g.k *= BIG
            for f in [f for f in g.forms + g.bites if not hasattr(f, 'big')]:      # one bite may be out of several groups
                f.big, f.c = True, f.c * BIG
                if f.kind == 'egg':
                    f.r, f.cut = f.r * BIG, [(n, d * BIG, b * BIG) for n, d, b in f.cut]
                else:
                    f.L, f.ra, f.rb = f.L * BIG, f.ra * BIG, f.rb * BIG
        return s, keep
    more = {k: [bigger(q) for q in it[k]] for k in ('shapes', 'ends', 'down', 'lying') if k in it}
    return dict(it, scene=scene, anchor=tuple(BIG * v for v in it['anchor']), **more, **({'low': bigger(it['low'])} if 'low' in it else {}))


WIDER = 4                                                               # shapes of its cape on the way from sitting to lying with its paws in front


def spread(t):
    """The cape of one that lies facing us: its haunches are out on both sides (kitten_poses.LOAF), so the cloth lies over them and out on to the floor."""
    def build(s, R, f):
        rx, rz, drop = f['neck']
        w, d = f['chest'][0], f['chest'][2]
        s.group('cape', k=10)
        for x in np.linspace(-1, 1, 11):
            z = math.sqrt(1 - (0.92 * x) ** 2)
            top = v3(x * rx * 0.95, -drop + 1, -rz * 0.9 * z)
            end = v3(x * (w + 22 + 13 * t), -drop - 50 + 5 * abs(x) + 22 * t, -d * 0.9 * z - 24)
            mid = (top + end) / 2 + v3(x * (3 + 12 * t), 3 * t, -3)
            y = 0.0
            for p, q, r0, r1 in ((top, mid, 6, 9 + 2 * t), (mid, end, 9 + 2 * t, 11)):
                far = float(np.linalg.norm(q - p))
                s.limb('cape', R @ p, R @ q, r0, r1, part='cape', flat=0.6, near=R @ K.unit(v3(x, 0.5, -z)), rest=((x * (w + 8), y, 0), far))
                y += far
        s.group('collar', k=1)
        W.loop(s, 'collar', W.ring(R, rx + 1, -drop, rz + 1, 0, 5), 5.2, 'collar')
        s.group('pin', k=1)
        s.egg('pin', R @ v3(0, -drop - 6, rz + 7), (12, 12, 4), R, part='pin', rest=((0, 0, 0), (12, 12, 4)))
    return build


def wardrobe():
    f = FIT
    items = {n: it(f) for n, it in W.ITEMS.items() if n not in ('shell_clip', 'kelp_scarf', 'acorn_cap', 'acorn_pendant')}
    items.update({n: it(f) for n, it in W2.ITEMS.items() if n != 'toy_sword'})
    items.update(W.borrowed(f))
    items['lion_mane'] = W.hat(mane, MANE, ['mane'])(f)
    items['fish_bowtie'] = W.necklace(fishes, FISH, ['fish1', 'fish-1', 'eyes', 'knot'])(f)
    items['cowboy_hat'] = P.brim(items['cowboy_hat'], f)
    items['sweatband'] = P.ITEMS['sweatband'](dict(f, hair=0.0))                # round the head; today's flat strip had two ends
    items['astronaut_helmet'] = P.ITEMS['astronaut_helmet'](f)                  # its ring nearer the neck, as on the panda
    items['bandana'] = dict(items['bandana'], lying=W.downs(lambda s, R, q: P.bandana(s, R, q, 0.72), P.CLOTH, ['ring', 'point', 'ends'], ('point',))(f))
    items.update({f'star_cape-w{i}': W.necklace(spread(i / WIDER), W2.CAPE, W2.FOLDS)(f) for i in range(1, WIDER + 1)})
    items = {n: bigger(it) for n, it in items.items()}
    items = {n: W.longer(it, SKULL, 0.5) if it['kind'] == 'head' and n not in W.ROUNDED else it for n, it in items.items()}      # a hat goes back with the skull as it turns side on
    items.update({n + '+': it(real(f)) for n, it in W2.WITH.items()})
    items.update({**kitten_wear.ITEMS, **{n: it for n, it in F.items(SP, real(f)).items() if n != 'sweatband'}})
    items['beanie'] = beanie(items.pop('hat'))
    import kitten_sword                                                    # noqa: F401  how big the sword is for it
    items['toy_sword'] = kitten_swordworn.item(SP, FIT['tall'])
    items.update({f'{n}-{i + 1}': q for n, it in items.items() for i, q in enumerate(it.get('shapes', ()))})
    items.update({f'{n}-e{i + 1}': q for n, it in items.items() for i, q in enumerate(it.get('ends', ()))})
    items.update({f'{n}-d{i + 1}': q for n, it in items.items() if n in LYING for i, q in enumerate(it.get('lying', ()))})
    items.update({f'{n}-{i + 1}n': q for n, it in items.items() for i, q in enumerate(it.get('down', ()))})
    items.update({n + '-low': it['low'] for n, it in items.items() if 'low' in it})
    w = W.Own(items)
    w.floor, w.lows, w.middles = FLOOR, {}, {}
    return w


def names(wd):
    """What the game sells it, and the pieces of each here."""
    return dict(W.names(wd, SP), sweatband=['sweatband'])


MODS = ('kitten_clips', 'kitten_scenes', 'kitten_dragon', 'kitten_sword')
SIDED = tuple(sorted({*W.SIDED, *P.W.SIDED, *F.sided(SP), 'flower_crown'} - {'shell_clip', 'kelp_scarf', 'toy_sword'}))      # drawn as they really hang whichever way it faces, not mirrored with it
CRUMBS = ('feather_clip', 'heart_clip', 'star_clip', 'cherry_clip', 'fish_clip', 'rose_clip', 'clover_clip')
FLAT = (None, 'stand', 'back', 'walk', 'loaf', 'nap', 'air', 'flying', 'wall', 'stare-a', 'groom-a')      # its back is level in these poses: a cape lies along it


def settled(r):
    """With its chin down on the floor the whole of a scarf was under its head, or crumbs of it showed. Facing along the floor it is worn as in
    the hunter's crouch, where it is good: back round the neck, behind the cheek. Facing us it only comes up a little."""
    x, y, z, size, yaw, pitch, *more = r['neck']
    w = float(np.clip((62 - y) / 18, 0, 1))
    if not w:
        return r
    side = float(np.clip((abs(yaw) - 25) / 25, 0, 1)) * math.copysign(1, yaw)
    head, to = r['head'], lambda a, b: a + (b - a) * w * abs(side)
    return dict(r, neck=[to(x, head[0] - 48 * math.copysign(1, yaw)), to(y + 6 * w, head[1] - 34), z, size, to(yaw, math.copysign(78, yaw)), to(pitch, -58), *more])


LYING = ('bandana', 'necktie', 'bow_tie', 'fish_bowtie', 'bead_necklace', 'pearl_necklace', 'heart_tag', 'lucky_charm')      # on all fours and near the floor these slide round to the side you see (ottsq_wardrobe.lying)
REST = 40                                                                # with its neck below this what hangs lies on the band


def lain(wd, clip, c, rs):
    """Picture by picture, how far each of LYING has slid round: 0 sitting up, then the four shapes of `lying`."""
    if (clip, 'lain') not in wd.lows:
        n, (_, high, low) = len(rs), FIT['down']
        down = [sum(q) for q in zip(*(W.under(rs, high + (low - high) * h, c.loop, 2) for h in W.DOWN))]
        down = [max(d, round(len(W.DOWN) * v / (W.STEPS - 1))) for d, v in zip(down, W.level(c, rs))]
        wd.lows[clip, 'lain'] = W.gently([d + (r and d == len(W.DOWN)) for d, r in zip(down, W.under(rs, REST, c.loop, 2))])
    return wd.lows[clip, 'lain']


BACK, UP = 26, 8
AHEAD, STEEP = 13, -32                                                  # how far in front of its neck its head is lying down, and how much the neck points down


def eased(r):
    """The nearer its neck is to the floor, the higher and further back on it these are worn: where the neck really is, half of each was in the floor.
    Stalking, its head is out in front of its neck already, and the neck points down: they lay on its flank, on their side."""
    x, y, z, size, yaw, pitch, *more = r['neck']
    w = float(np.clip((58 - y) / 20, 0, 1))
    side = math.sin(math.radians(yaw))
    back = BACK - max(0.0, (r['head'][0] - x) * math.copysign(1, side) - AHEAD)
    return dict(r, neck=[x - back * w * side, y + UP * w, z, size, yaw, pitch + w * (max(pitch, STEEP) - pitch), *more])


BUBBLE = 112


def lifted(r):
    """The astronaut's bubble is much bigger than its head: near the floor it stands on the floor, where it was sliced off level."""
    up = float(np.clip(BUBBLE - 5 - r['head'][1], 0, 44))
    return dict(r, **{p: [r[p][0], r[p][1] + up, *r[p][2:]] for p in ('head', 'crown')})


def clear(wd, m, r, floor, most=16.0):
    """r, with the helmet's ring as far up as it takes for all of it to be clear of the floor."""
    yaw, pitch, _, y, *_ = wd.place(m, r)
    im, _, top = wd.view(m, yaw, pitch, 1)
    up = min(most, max(0.0, floor - (y + top - im.height / K.PX)))
    return dict(r, **{p: [r[p][0], r[p][1] + up, *r[p][2:]] for p in ('head', 'crown')})


def hung(wd, n, mod, clip, k, rs, left=False, zoom=1):
    """How n hangs on picture k of a clip, for kit_export.py. What hangs from the neck is cut level with the floor while a foot is on it, so its end lies there."""
    r, c = rs[k], mod.CLIPS[clip]
    if n == kitten_swordworn.ITEM:
        return (*kitten_swordworn.hung(mod, clip, k, rs), None)
    lies = lambda pose: 'sit' if clip == 'look_at_cursor' or pose == 'loaf' else 'nap' if pose == 'nap' else 'stand' if pose in FLAT else 'sit'      # awake and lying down as asleep, or its collar went as it dropped off
    on, c = c, types.SimpleNamespace(a=lies(c.a), b=lies(c.b), loop=c.loop)
    mod = types.SimpleNamespace(CLIPS={clip: c}, SPECIES=mod.SPECIES)
    if n in CRUMBS and abs(seen(r, 'head')[4]) > 125:      # from behind only a crumb of it showed over the ear
        return None
    if n in LYING:                                                        # up a wall as sitting up
        d = lain(wd, clip, types.SimpleNamespace(a=on.a and (on.a != 'wall' and c.a), b=on.b and (on.b != 'wall' and c.b), loop=c.loop), rs)[k]
        return f'{n}-d{d}' if d else n, eased(r), None, -5
    low = -5 if any(f[3] for f in r['feet'].values()) else None
    if n.startswith('astronaut'):
        rs = [lifted(q) for q in rs]
        if low is not None:                                               # the glass goes up with its ring
            rs = [*rs[:k], clear(wd, 'astronaut_helmet', rs[k], low), *rs[k + 1:]]
    if wd.items[n]['kind'] == 'lens' and abs(seen(r, 'head')[4]) > 100:      # from behind the edge of one stood out past the cheek
        return None
    if wd.items[n]['kind'] != 'neck':
        return (*W.hung(wd, n, mod, clip, k, rs, left, zoom), None, low if n.startswith(('astronaut', 'monocle')) else None)
    sat = [settled(q) for q in rs]
    if n == 'star_cape' and 'nap' in (c.a, c.b):                          # along its back asleep; to and from there it goes over bit by bit, or it leapt as it woke
        share = [1.0 if c.a == c.b else i / max(1, len(rs) - 1) if c.b == 'nap' else 1 - i / max(1, len(rs) - 1) for i in range(len(rs))]
        sat = [dict(q, neck=[b + (a - b) * t for a, b in zip(q['neck'], e['neck'])]) for q, e, t in zip(rs, sat, share)]
    if n == 'star_cape' and 'loaf' in (on.a, on.b):
        wide = round(WIDER * float(np.clip((77 - r['neck'][1]) / 24, 0, 1) * np.clip((38 - abs(r['neck'][4])) / 26, 0, 1)))
        if wide:
            return f'{n}-w{wide}', sat[k], None, low
    return (*W.hung(wd, n, mod, clip, k, sat, left, zoom), None, low)


VIEWS = [('sit-rest', 0), ('sit_and_look', 12), ('sit_and_look', 26), ('stand-rest', 0), ('walk-threequarter', 4), ('turn', 9), ('walk-away-threequarter', 6), ('walk-away', 4)]


def moment(wd, clip, k, wear, up=40, zoom=3):
    """Picture k of a clip with these on, by the rules the game has."""
    mod = next(m for m in map(importlib.import_module, MODS) if clip in m.CLIPS)
    rs = O.recs(mod, clip)
    r, box = rs[k], W.BOX(O.view([rs[k]], zoom), up)
    K.size(r['px'] / 0.75)
    s = K.PX * zoom
    sh = Image.new('RGBA', (int((box[2] - box[0]) * s), int((box[3] - box[1]) * s)))
    O.paste(sh, O.frame_png(mod, clip, k, 'common', zoom), r, box, zoom)
    for n in wear:
        for q in names(wd)[n]:
            got = hung(wd, q, mod, clip, k, rs)
            if got is None:
                continue
            on = Image.new('RGBA', sh.size)
            wd.lay(got[0], on, got[1], box, zoom)
            if got[3] is not None:
                on.paste((0, 0, 0, 0), (0, max(0, round((box[3] - got[3]) * s)), *on.size))
            sh = Image.alpha_composite(on, sh) if got[2] == E.UNDER else Image.alpha_composite(sh, on)
    over = O.out_dir(mod, 'frames', 'common', clip, f'x{zoom}') + f'/{k:03d}-over.png'
    if os.path.exists(over):
        O.paste(sh, Image.open(over).convert('RGBA'), r, box, zoom)
    return W.half(sh)


def main():
    what, out, *asked = sys.argv[1:]
    wd, rows = wardrobe(), []
    if what == 'turned':
        for n in asked or names(wd):
            rows.append((n.replace('_', ' '), [moment(wd, c, k, (n,)) for c, k in VIEWS]))
    else:
        for a in asked:
            clip, wear, every = (a.split(':') + ['4'])[:3]
            n = len(O.recs(next(m for m in map(importlib.import_module, MODS) if clip in m.CLIPS), clip))
            rows.append((f'{clip}   {wear}', [moment(wd, clip, k, wear.split(',')) for k in range(0, n, int(every))]))
    print(W.worn_sheet(rows, out, 0 if what == 'turned' else 2000), len(wd.views), 'views')


if __name__ == '__main__':
    with O.gate(quiet=True):
        main()
