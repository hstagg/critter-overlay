"""The duckling's and the turtle's review sheets and films.

    python design/studio/duckling_pack.py <species> before FOLDER      today's drawing beside the new one      -> out/<species>/before-after.png
    python design/studio/duckling_pack.py <species> turn               eight directions                        -> out/<species>/turnaround.png
    python design/studio/duckling_pack.py <species> versions           every version in the same poses         -> out/<species>/versions.png
    python design/studio/duckling_pack.py <species> moves              every clip in a table, under what is known of the animal -> out/<species>/moves.md
    python design/studio/duckling_pack.py <species> film [part ...]     every move with its joins      -> out/<species>/film/<part>.mp4   (turtle_sprout and turtle_hatchling too)

FOLDER holds frames recorded from today's game at twice real size, <species>/<version>/<move>/f3.png. Films need their clips drawn first
(kit_out.py), at zoom 1 and 3.
"""
import importlib
import sys

from PIL import Image, ImageDraw, ImageOps

import kit as K
import kit_out as O

VERSIONS = dict(duckling=[('duckling_clips', 'common', 'Common'), ('duckling_clips', 'brown', 'Brown (rare)'), ('duckling_clips', 'cygnet', 'Cygnet (epic)')],
                turtle=[('turtle_clips', 'common', 'Common'), ('turtle_sprout', 'sprout', 'Sprout (rare)'), ('turtle_hatchling', 'hatchling', 'Hatchling (epic)')])
# what it is, (today's move, frame, turned to face right), (new clip, seconds)
PAIRS = dict(
    duckling=[('sitting', ('sit', 9, 0), ('sit', 0.0)), ('walking', ('walk', 4, 0), ('walk', 0.12)), ('settled', ('loaf', 4, 0), ('loaf', 0.0)), ('preening', ('preen', 4, 1), ('preen', 1.2)),
              ('scratching', ('scratch', 9, 0), ('scratch', 0.75)), ('stretching', ('stretch', 9, 0), ('stretch', 1.15)), ('pecking', ('peck_ground', 9, 0), ('peck_ground', 0.8)),
              ('climbing', ('climb', 4, 0), ('climb', 0.1)), ('hello', ('hello', 9, 0), ('hello', 1.35)), ('tickled', ('tickle', 9, 0), ('tickle', 1.0))],
    turtle=[('sitting', ('sit', 9, 0), ('sit', 0.0)), ('walking', ('walk', 4, 1), ('walk', 0.5)), ('asleep', ('loaf', 9, 1), ('nap', 0.0)), ('tucked in', ('head_tuck', 9, 0), ('tucked', 0.0)),
            ('peeking out', ('head_tuck', 14, 0), ('peek_slow', 0.8)), ('stretching', ('stretch', 4, 1), ('stretch', 1.6)), ('yawning', ('yawn', 9, 0), ('yawn', 1.1)),
            ('climbing', ('climb', 4, 0), ('climb', 0.6)), ('hello', ('hello', 9, 0), ('hello', 0.95)), ('tickled', ('tickle', 4, 0), ('tickle', 0.1))])
# The one film, in parts. (clip, times) for a loop. Each clip starts where the one before it ended, or the part says why not.
FILM = dict(
    duckling=dict(
        walking=[('stand', 1, 0.8), 'stand_to_walk', ('walk', 7), 'walk_to_stand', 'turn', 'stand_to_walk', ('walk', 5), 'walk_to_stand', ('stand', 1, 0.8)],
        directions=[('walk', 5), ('walk_34_away', 5), ('walk_away', 5), ('walk_towards', 5), ('walk_34', 5)],
        resting=[('stand', 1, 0.8), 'stand_to_sit', 'sit', 'sit_and_look', 'listen', 'tuft_flick', 'yawn', 'sit_to_loaf', 'loaf', 'loaf_to_nap', 'nap', 'wake', 'loaf-up', 'wake_up', 'sneeze', 'sit_to_stand', 'stand'],
        busy=[('stand', 1, 0.8), 'preen', 'groom', 'stretch', 'scratch', 'shake_off', 'peck_ground', 'tail_wag', 'stand'],
        glad=[('stand', 1, 0.8), 'hello', 'hop', 'celebrate', 'dance_in', ('dance', 1), 'dance_out', 'tickle', 'sit', 'sit_to_stand', 'take_off', ('fly', 3), 'fly_down', 'stand'],
        handled=[('stand', 1, 0.8), 'pick_up', ('held', 3), 'let_go', ('falling', 3), 'landing', 'stand', 'pick_up', 'held', 'flung', ('thrown', 4), 'tumble', ('falling', 2), 'crash', 'pick_up', ('held', 2), 'set_down', 'stand'],
        climbing=[('stand', 1, 0.8), 'wall_on', ('climb', 2), 'wall_off', ('falling', 3), 'landing', 'stand']),
    turtle=dict(
        walking=[('stand', 1, 0.8), 'stand_to_walk', ('walk', 4), 'walk_to_stand', 'turn', 'stand_to_walk', ('walk', 3), 'walk_to_stand', ('stand', 1, 0.8)],
        directions=[('walk', 3), ('walk_34_away', 3), ('walk_away', 3), ('walk_towards', 3), ('walk_34', 3)],
        shell=[('sit', 1, 0.8), 'tuck_in', ('tucked', 1), 'peek_slow', 'tuck_in', 'tucked', 'peek_eye', 'tuck_in', 'tucked', 'peek_false', 'sit'],
        resting=[('stand', 1, 0.8), 'stretch', 'stand_to_sit', 'sit', 'sit_and_look', 'listen', 'yawn', 'sneeze', 'shake_off', 'sit_to_stand', 'stand'],
        sleeping=[('sit', 1, 0.8), 'lie-down', 'loaf-rest', 'fall-asleep', 'nap', 'wake', 'loaf-up', 'wake_up', ('sit', 1, 0.8), 'dizzy-in', ('dizzy', 3), 'dizzy_out', 'sit'],
        glad=[('sit', 1, 0.8), 'hello', 'tickle_in', ('tickle', 4), 'tickle_out', 'celebrate', 'dance_in', ('dance', 4), 'dance_out', 'sit_to_stand', 'take_off', ('fly', 3), 'fly_down', 'stand'],
        handled=[('sit', 1, 0.8), 'pick_up', ('held', 2), 'let_go', ('falling', 4), 'landing', 'sit'],
        climbing=[('stand', 1, 0.8), 'wall_on', ('climb', 3), 'wall_off', ('falling', 3), 'landing', 'sit'],
        riding=[('perch', 1, 0.8), 'perch_enjoy', 'perch_grip_in', ('perch_grip', 3), 'perch_grip_out', 'perch', 'perch_duck', 'perch']))
JUMPS = set()                                 # nothing is cut to


def module(name):
    return importlib.import_module(name)


def own(sp):
    """A species' clips; turtle_sprout and turtle_hatchling have a set each."""
    return module(sp if sp in ('turtle_sprout', 'turtle_hatchling') else sp + '_clips')


def before(sp, folder, cols=5):
    """At real size times three. Today's was recorded at twice, so both are drawn at twice and enlarged alike."""
    m, z = module(sp + '_clips'), 2
    cw, ch, top, n = 390, 330, 44, -(-len(PAIRS[sp]) // cols)
    sh = Image.new('RGBA', (cols * cw, n * (2 * ch + top)), O.NIGHT + (255,))
    d, f, small = ImageDraw.Draw(sh), O._font(22), O._font(15)
    for i, (cap, (old, k, flip), (clip, t)) in enumerate(PAIRS[sp]):
        x, y = i % cols * cw, i // cols * (2 * ch + top)
        a = Image.open(f'{folder}/{sp}/common/{old}/f{k}.png').convert('RGBA')
        a = ImageOps.mirror(a) if flip else a
        with O.gate(quiet=True):
            b = K.colour(K.solve(m.model(m.CLIPS[clip].pose(t))), m.LOOKS['common'], z)
        d.text((x + 14, y + 10), cap, fill=(240, 232, 244, 255), font=f)
        for j, (im, lab) in enumerate(((a, 'today'), (b, 'new'))):
            im = im.crop(im.getbbox())
            im = im.resize((round(im.width * 1.5), round(im.height * 1.5)), Image.LANCZOS)
            Y = y + top + j * ch
            d.rounded_rectangle((x + 6, Y, x + cw - 6, Y + ch - 10), 12, fill=(48, 41, 60, 255) if j else (43, 36, 54, 255))
            sh.alpha_composite(im, (x + (cw - im.width) // 2, max(Y, Y + ch - 26 - im.height)))
            d.text((x + 16, Y + 6), lab, fill=(150, 140, 166, 255), font=small)
    sh.convert('RGB').save(O.out_dir(m) + '/before-after.png')
    print(sh.size)


def sheet(sp, what):
    import turnaround as R
    m = module(sp + '_clips')
    if what == 'turn':
        turned = lambda p, y: dict(p, yaw=float(y), hyaw=float(y), **({'fyaw': float(y)} if 'fyaw' in p else feet_at(sp, p, y)))
        rows = []
        for nm in ('sit', 'stand'):
            d = R.draw(m, [turned(m.POSES[nm], y) for y in range(0, 360, 45)], ['common'], 3)
            rows.append(R.row([d[i, 'common'] for i in range(8)], 3, 270, 235, 26))
    else:
        rows, f = [], O._font(20)
        for mod, look, cap in VERSIONS[sp]:
            v = module(mod)
            P = [v.POSES['stand'], v.POSES['sit'], v.POSES['nap'], turned_away(sp, v.POSES['stand'])]
            d = R.draw(v, P, [look], 3)
            r = R.row([d[i, look] for i in range(4)], 3, 290, 240, 26)
            ImageDraw.Draw(r).text((14, 10), cap, fill=(240, 232, 244, 255), font=f)
            rows.append(r)
    out = O.out_dir(m) + ('/turnaround.png' if what == 'turn' else '/versions.png')
    R.stack(rows).convert('RGB').save(out)
    print(out)


def feet_at(sp, p, y):
    """The turtle's feet are where they stand on the page, so a turned one needs them turned."""
    import math
    d, out = math.radians(y - p['yaw']), {}
    for k in ('fl', 'fr', 'bl', 'br'):
        x, z = p[k + 'x'] - p['x'], p[k + 'z'] - p['z']
        out[k + 'x'], out[k + 'z'] = x * math.cos(d) - z * math.sin(d), x * math.sin(d) + z * math.cos(d)
    return out


def turned_away(sp, p):
    return dict(p, yaw=140.0, hyaw=112.0, **({'fyaw': 140.0} if 'fyaw' in p else feet_at(sp, p, 140.0)))


def ends(m, a, b):
    """Do these two meet? The clip's last pose and the next one's first."""
    ca, cb = m.CLIPS[a], m.CLIPS[b]
    p, q = ca.pose(ca.T), cb.pose(0.0)
    return max((abs(p[k] - q[k]) for k in p if isinstance(p[k], (int, float)) and k in q and k not in ('x', 'z')), default=0.0)


LIFT = dict(pick_up=170.0, take_off=110.0)                       # what a hand or its own wings add, in units
G = 1500.0                                                      # how fast it falls, units a second a second, as in wall_off
SOFTLY = ('set_down', 'fly_down')


def staged(m, rows):
    """The same rows with how high it goes: what is lifted or has climbed comes back down by falling, being set down or flying down."""
    y, out = 0.0, []
    for i, r in enumerate(rows):
        clip, times, cut = (r, 1, None) if isinstance(r, str) else (*r, None)[:3]
        c = m.CLIPS[clip]
        rise = (c.path(c.T)[1] if c.path else 0.0) * times
        up = LIFT.get(clip, 0.0)
        if clip == 'falling':                                        # it goes on at the speed it was already falling, under the same weight
            b = m.CLIPS[out[-1][0]]
            v = max(0.0, -(b.path(b.T)[1] - b.path(b.T - 0.02)[1]) / 0.02) if b.path else 0.0
            T = (-v + (v * v + 2 * G * y) ** 0.5) / G
            T = max(1, round(T * 30)) / 30
            fall = lambda t, v=v: -v * t - G * t * t / 2
            drop = lambda t, f=fall, k=-y / fall(T): k * f(t)            # to the floor exactly, on a whole frame
            drop.T = T
            out.append((clip, 1 + int(drop.T / c.T), drop))
            y += drop(drop.T)
            continue
        if clip in SOFTLY or (clip == 'thrown' and 'slide_stop' in rows[i + 1]):
            up = -(y + rise)
        y += rise + up
        if cut:
            flat = lambda t: 0.0
            flat.T = cut
            out.append((clip, times, flat))
            continue
        a, b = m.V.AIR.get(clip, (0.0, c.T * times))                 # it is carried only while its feet are off the floor
        b = min(b, c.T * times)
        u = lambda t, a=a, b=b: min(1.0, max(0.0, (t - a) / (b - a)))
        go = (lambda t, u=u, up=up: up * (1 - (1 - u(t)) ** 2)) if clip == 'take_off' else (lambda t, u=u, up=up: up * u(t) ** 2) if clip == 'thrown' else (lambda t, u=u, up=up: up * (1.55 * u(t) ** 2 - 0.55 * u(t) ** 3)) if clip == 'fly_down' and m.SPECIES != 'duckling' else (lambda t, u=u, up=up: up * u(t) ** 1.6 * (2.6 - 1.6 * u(t))) if clip in ('set_down', 'fly_down') else \
            (lambda t, u=u, up=up: up * (0.5 * u(t) ** 2 + 0.5 * u(t) * u(t) * (3 - 2 * u(t))))
        out.append((clip, times, go if up else 0.0))
    return out


def film(sp, parts):
    import duckling_scenes                                            # drafts drawn at one size will do
    import kit_stage as S
    m, kind = own(sp), sp.split('_')[0]
    out, look = O.out_dir(m, 'film'), list(m.LOOKS)[0]
    for name, rows in FILM[kind].items():
        if parts and name not in parts:
            continue
        names = [r if isinstance(r, str) else r[0] for r in rows]
        for a, b in zip(names, names[1:]):
            if (a, b) not in JUMPS and name != 'directions' and a != 'turn' and ends(m, a, b) > 1.0:
                print(f'   {name}: {a} and {b} do not meet by {ends(m, a, b):.1f}')
        print(S.film(name, [S.Actor(m, staged(m, rows), look=look)], out, wall={'duckling': 110, 'turtle': 180, 'turtle_sprout': 180, 'turtle_hatchling': 151}[sp] if name == 'climbing' else None))


ANIMAL = dict(
    duckling='''- **Walk.** Feet are down most of the time, about 0.7 of each stride ([mallards](https://www.nature.com/articles/s42003-024-06592-w)), point
  inwards and step wide ([Biology Open](https://journals.biologists.com/bio/article/5/8/1077/1723/Gait-in-ducks-Anas-platyrhynchos-and-chickens)). So the
  waddle is the body shifting and turning over each foot in turn while the head stays level. Ours rolls more than a real duck, to read when small.
- **Preening.** Nibbles a feather from base to tip; the oil comes from a gland above the tail
  ([Wikipedia](https://en.wikipedia.org/wiki/Preening)). Ours visits its tail first, then combs its wing.
- **Scratching.** The foot comes up under a folded wing ([Frontiers in Ethology](https://www.frontiersin.org/journals/ethology/articles/10.3389/fetho.2025.1520935/full)).
- **The tail wag.** Mallards wag after 83 in 100 landings ([Hailman and Baylis](https://sora.unm.edu/node/51647)). It ends every big move here.
- **Sleep.** Head turned back, bill under the shoulder feathers ([gadwall study](https://sora.unm.edu/sites/default/files/journals/condor/v102n02/p0307-p0313.pdf)).''',
    turtle='''- **Walk.** Hind foot, then the front one on its side; an opposite pair swings nearly together, the front first
  ([Schmidt et al.](https://journals.biologists.com/jeb/article/219/17/2693/15373/Shoulder-girdle-rotation-forelimb-movement-and-the)). Each step is a fresh
  heave, not a swing ([Zani et al.](https://pure.psu.edu/en/publications/giant-gal%C3%A1pagos-tortoises-walk-without-inverted-pendulum-mechanic/)), so ours lurches a little and pauses.
- **Going in.** The neck folds and the head comes straight back between the shoulders ([Anquetin et al.](https://link.springer.com/10.1038/srep42376)); the
  shell drops flat, and the front legs cover the opening ([San Diego Zoo](https://ielc.libguides.com/sdzg/factsheets/deserttortoise/characteristics)).
- **Shell scratch.** The back end wiggles from side to side
  ([Philadelphia Zoo](https://inquirer.com/news/turtle-tortoise-shell-scratcher-philadelphia-zoo-20200717.html)): that is its tickle.
- **Who wins.** Giant tortoises settle rank by who stretches the neck higher
  ([San Diego Zoo](https://ielc.libguides.com/sdzg/factsheets/galapagostortoises/behavior)): that is its staring match.
- **Judgement, no source found:** the yawn, turning on the spot, paddling when lifted, climbing.''')


def moves(sp):
    m = module(sp + '_clips')
    rows = [f'| {n} | {c.T:.1f}{" (loop)" if c.loop else ""} | {c.fps:g} | {c.a or "-"} | {c.b or "-"} | {c.note} |' for n, c in m.CLIPS.items()]
    head = (f'# The {sp}, move by move\n\nWritten by `duckling_pack.py {sp} moves` from the clips themselves. The longer study is `{sp}_study.md`.\n\n## The animal\n\n{ANIMAL[sp]}\n\n'
            f'## Everything it does\n\n{len(rows)} clips, {sum(c.n for c in m.CLIPS.values())} frames. "Reach" is how far it stands from the line where the two of a scene meet, in its own units.\n\n'
            '| Clip | Seconds | Drawn a second | From | To | What it is doing |\n|---|---|---|---|---|---|\n')
    with open(O.out_dir(m) + '/moves.md', 'w', encoding='utf8', newline='\n') as fh:
        fh.write(head + '\n'.join(rows) + '\n')


def main():
    a = sys.argv[1:]
    if a[1] == 'moves':
        moves(a[0])
    elif a[1] == 'before':
        before(a[0], a[2])
    elif a[1] in ('turn', 'versions'):
        sheet(a[0], a[1])
    elif a[1] == 'film':
        film(a[0], a[2:])


if __name__ == '__main__':
    main()
