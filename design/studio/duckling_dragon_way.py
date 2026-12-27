"""Where the dragon takes its two partners of mine, and when: its own figures, read out of godot/art/dragon/clips.json (scripts, guest).
The drawing host is sent only .py files, so they are kept in duckling_dragon_table.py as well, rewritten here whenever the dragon's have changed."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FU = 0.75 * 0.62                                                       # a frame unit of the dragon's, in pixels at real size (critter.gd px, dragon.gd _define)
UNIT = 0.3375                                                          # one of ours (kit.PX)
SCENE = dict(surf=('act-surf', 'dragon_surf'), ride=('act-carry', 'dragon_ride'))


def _table():
    src, copy = os.path.join(HERE, '..', '..', 'godot', 'art', 'dragon', 'clips.json'), os.path.join(HERE, 'duckling_dragon_table.py')
    if os.path.exists(src):
        clips, out = json.load(open(src, encoding='utf8'))['clips'], '"""Written by duckling_dragon_way.py from the dragon\'s clips.json: do not change it here."""\nTABLE = {\n'
        for k, (clip, name) in SCENE.items():
            sc = clips[clip]['scripts'][name]
            d = dict(side=sc['side'], stand=sc['stand'], start=sc['guest']['from'], at=sc['guest']['at'], nose=[h[3] for h in clips[clip]['head']])
            out += f'    {k!r}: {d!r},\n'
        out += '}\n'
        if not os.path.exists(copy) or open(copy, encoding='utf8').read() != out:
            open(copy, 'w', encoding='utf8', newline='\n').write(out)
    from duckling_dragon_table import TABLE
    return TABLE


TABLE = _table()


def way(scene):
    """Our half's way as the dragon has it: t -> (along, up) in our units from where the dragon has us stand, along being the way we face
    at first, and the size. Between the dragon's own frames (twenty a second) it goes straight."""
    d = TABLE[scene]
    at_, k, face, (sx, sy) = d['at'], FU / UNIT, -int(d['side']), d['stand']

    def at(t):
        f = (t - d['start']) * 20
        if f <= 0:
            return 0.0, 0.0, 1.0
        i = min(int(f + 1e-6), len(at_) - 1)
        a, b, u = at_[i], at_[min(i + 1, len(at_) - 1)], min(1.0, max(0.0, f - i)) if i < len(at_) - 1 else 0.0
        x, y, z = (a[q] + (b[q] - a[q]) * u for q in (0, 1, 3))
        return (x - sx) * k * face, (sy - y) * k, z
    return at
