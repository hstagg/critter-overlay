"""The duckling's and the turtle's review sheets and films.

    python design/studio/duckling_pack.py <species> before FOLDER      today's drawing beside the new one      -> out/<species>/before-after.png
    python design/studio/duckling_pack.py <species> turn               eight directions                        -> out/<species>/turnaround.png
    python design/studio/duckling_pack.py <species> versions           every version in the same poses         -> out/<species>/versions.png
    python design/studio/duckling_pack.py <species> film [quick] [part ...]     every move with its joins      -> out/<species>/film/<part>.mp4
    python design/studio/duckling_pack.py scene NAME A B [LOOK LOOK]   two of them in one scene (species a, species b)

FOLDER holds frames recorded from today's game at twice real size, <species>/<version>/<move>/f3.png. Films need their clips drawn first
(kit_out.py), at zoom 1 and 3, or only 3 with `quick`.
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
        walking=['stand', 'stand_to_walk', ('walk', 6), 'walk_to_stand', 'turn', 'stand_to_walk', ('walk', 4), 'walk_to_stand', 'stand'],
        directions=[('walk_towards', 5), ('walk_34', 5), ('walk', 5), ('walk_34_away', 5), ('walk_away', 5)],
        resting=['stand', 'stand_to_sit', 'sit', 'sit_and_look', 'listen', 'tuft_flick', 'yawn', 'sit_to_loaf', 'loaf', 'loaf_to_nap', 'nap', 'nap_to_sit', 'sneeze', 'sit_to_stand', 'stand'],
        busy=['stand', 'preen', 'groom', 'stretch', 'scratch', 'shake_off', 'peck_ground', 'stand'],
        glad=['stand', 'hello', 'hop', 'celebrate', 'dance_in', ('dance', 1), 'dance_out', 'tickle', 'sit', 'sit_to_stand', 'take_off', ('fly', 3), 'landing', 'stand'],
        handled=['stand', 'pick_up', ('held', 3), ('thrown', 4), ('falling', 3), 'landing', 'dizzy', 'pick_up', ('held', 2), 'set_down', 'stand'],
        climbing=[('climb', 8)]),
    turtle=dict(
        walking=['stand', 'stand_to_walk', ('walk', 4), 'walk_to_stand', 'turn', 'stand_to_walk', ('walk', 3), 'walk_to_stand', 'stand'],
        directions=[('walk_towards', 3), ('walk_34', 3), ('walk', 3), ('walk_34_away', 3), ('walk_away', 3)],
        shell=['sit', 'tuck_in', ('tucked', 2), 'peek_slow', 'tuck_in', 'tucked', 'peek_eye', 'tuck_in', 'tucked', 'peek_false', 'sit'],
        resting=['stand', 'stretch', 'stand_to_sit', 'sit', 'sit_and_look', 'listen', 'yawn', 'sneeze', 'shake_off', 'sit_to_nap', 'nap', 'nap_to_sit', 'sit_to_stand', 'stand'],
        glad=['sit', 'hello', 'tickle_in', ('tickle', 4), 'tickle_out', 'celebrate', 'dance_in', ('dance', 4), 'dance_out', 'sit_to_stand', 'take_off', ('fly', 3)],
        handled=['sit', 'pick_up', ('held', 2), ('thrown', 2), 'slide_stop', ('dizzy', 3), 'dizzy_out', 'pick_up', 'held', 'set_down', ('falling', 4), 'landing', 'sit'],
        climbing=[('climb', 3), 'climb_slip', ('climb', 2)],
        riding=['perch', 'perch_enjoy', ('perch_grip', 3), 'perch_duck', 'perch']))
JUMPS = {('fly', 'landing'), ('held', 'thrown'), ('thrown', 'falling'), ('thrown', 'slide_stop'), ('falling', 'landing'), ('set_down', 'falling')}      # the game moves or drops it here


def module(name):
    return importlib.import_module(name)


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


def film(sp, parts, quick, look='common'):
    import kit_stage as S
    m = module(sp + '_clips')
    out = O.out_dir(m, 'film')
    for name, rows in FILM[sp].items():
        if parts and name not in parts:
            continue
        names = [r if isinstance(r, str) else r[0] for r in rows]
        for a, b in zip(names, names[1:]):
            if (a, b) not in JUMPS and name != 'directions' and a != 'turn' and ends(m, a, b) > 1.0:
                print(f'   {name}: {a} and {b} do not meet by {ends(m, a, b):.1f}')
        print(S.film(name, [S.Actor(m, rows, look=look)], out))


def main():
    a = sys.argv[1:]
    if a[1] == 'before':
        before(a[0], a[2])
    elif a[1] in ('turn', 'versions'):
        sheet(a[0], a[1])
    elif a[1] == 'film':
        film(a[0], [q for q in a[2:] if q != 'quick'], 'quick' in a)


if __name__ == '__main__':
    main()
