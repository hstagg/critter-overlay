"""Today's rabbit and hedgehog, put together from the game's own parts, as stills: the "old" half of every
old-beside-new sheet, and what the new drawings are held against.

    python design/studio/rabhog_old.py        ->  out/<species>-3d/frames/old/<version>-<pose>.png  (2 px a unit)
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, render

ART = os.path.join(HERE, '..', '..', 'godot', 'art')
SCALE = 2.0
RAB = {'sit': ['tail', 'body', 'foot-l', 'foot-r', 'paws', '@sit'],
       'walk': ['tail>236,198', 'leg-back-far', 'leg-front-far', 'leg-front', 'walk-body', 'leg-back', '@120,206'],
       'loaf': ['loaf-body', '@150,226 loaf', 'loaf-paws'],
       'stand': ['tail>190,242', 'stand-feet', 'stand-body', '@150,150']}
RAB_HEAD = ['ear-l', 'ear-r', 'head', 'eyes', 'nose']
HOG = {'sit': ['foot-l', 'foot-r', 'body', 'paw-l', 'paw-r', 'ear-l', 'ear-r', 'head', 'eyes', 'nose'],
       'walk': ['leg-front-far', 'leg-back-far', 'leg-front', 'leg-back', 'walk-body', 'head-side', 'eye-side'],
       'loaf': ['loaf-body', 'loaf-eyes-closed'], 'ball': ['ball']}


def part(sp, ver, name):
    for d in ([ver] if ver else []) + ['']:
        p = os.path.join(ART, sp, d, name + '.svg')
        if os.path.exists(p):
            s = open(p).read()
            s = s[s.index('>', s.index('<svg')) + 1:s.rindex('</svg>')]
            return re.sub(r'(id="|#)(hc|p\d+)', lambda m: m.group(1) + m.group(2) + name.replace('-', ''), s)
    return ''


def still(sp, ver, pose):
    out = ''
    for q in (RAB if sp == 'rabbit' else HOG)[pose]:
        if q[0] == '@':
            at = (150, 196) if q[1:] == 'sit' else tuple(float(v) for v in q[1:].split()[0].split(','))
            dx, dy = at[0] - 150, at[1] - 196
            loaf = q.endswith('loaf')
            for h in RAB_HEAD:
                h2 = 'eyes-closed' if loaf and h == 'eyes' else h
                body = part(sp, ver, h2)
                if loaf and h.startswith('ear'):
                    a, x = (-100, 126) if h == 'ear-l' else (100, 174)
                    body = f'<g transform="rotate({a} {x} 90)">{body}</g>'
                out += f'<g transform="translate({dx} {dy})">{body}</g>'
        elif '>' in q:
            n, to = q.split('>')
            x, y = (float(v) for v in to.split(','))
            out += f'<g transform="translate({x - 194} {y - 238})">{part(sp, ver, n)}</g>'
        else:
            out += part(sp, ver, q)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -50 300 330" width="300" height="330">{out}</svg>'


def main():
    jobs = []
    for sp, table, vers in (('rabbit', RAB, ('', 'dutch', 'lop')), ('hedgehog', HOG, ('', 'blonde', 'albino'))):
        d = f'{HERE}/out/{sp}-3d/frames/old'
        os.makedirs(d, exist_ok=True)
        for v in vers:
            for pose in table:
                f = f'{d}/{v or "common"}-{pose}'
                open(f + '.svg', 'w').write(still(sp, v, pose))
                jobs.append((f + '.svg', f + '.png'))
    render(jobs, SCALE)


if __name__ == '__main__':
    main()
