"""Any two critters in a shared scene, on the kit's stage: python design/studio/duckling_scenes.py NAME <module of a> <module of b> [look a] [look b] [NAME ...]
    -> design/studio/out/<species of a>/film/<NAME>-<species of b>.mp4
Each half's reach is the start of its clips' notes. Their frames must be drawn already, at zoom 1 and 3 (kit_out.py); from drafts
at zoom 3 alone, the real size in the corner is those made smaller."""
import importlib
import re
import sys

from PIL import Image

import kit_out as O
import kit_stage as S


_frame = O.frame_png


def shrunk(mod, clip, k, look, zoom):
    try:
        return _frame(mod, clip, k, look, zoom)
    except FileNotFoundError:
        im = _frame(mod, clip, k, look, 3)
        return im.resize((im.width // 3, im.height // 3), Image.LANCZOS) if zoom == 1 else im


O.frame_png = shrunk


def half(mod, scene, side, loops):
    """The clips of this half, in order: one clip, or in, loop and out."""
    rows, C = [], mod.CLIPS
    if f'{scene}-{side}' in C:
        rows = [f'{scene}-{side}']
    elif f'{scene}-{side}-in' in C:
        rows = [f'{scene}-{side}-in', (f'{scene}-{side}-loop', loops), f'{scene}-{side}-out']
    else:
        rows = [f'{scene}-in-{side}', (f'{scene}-loop-{side}' if f'{scene}-loop-{side}' in C else f'{scene}-loop', loops), f'{scene}-out-{side}']
    first = C[rows[0]]
    return rows, float(re.match(r'reach ([\d.]+)', first.note).group(1))


def main(args):
    ma, mb = (importlib.import_module(q) for q in args[1:3])
    looks = args[3:5] + [None, None]
    for scene in [args[0]] + args[5:]:
        loops = 2 if scene in ('stare_contest', 'mutual_groom') else 1
        acts = []
        for m, side, face, look in ((ma, 'a', 1, looks[0]), (mb, 'b', -1, looks[1])):
            rows, far = half(m, scene, side, loops)
            C = m.CLIPS
            lead = scene == 'bump' and 'walk' in C                       # they are walking when they meet: show them coming
            run = 2 * C['walk'].path(C['walk'].T)[0] if lead else 0.0
            acts.append(S.Actor(m, [('walk', 2)] * lead + rows, x=-face * (far + run), face=face, look=look or list(m.LOOKS)[0]))
            if lead:                                                     # the last second of it, so both arrive together
                acts[-1].ticks = acts[-1].ticks[max(0, 2 * sum(C['walk'].ticks) - 30):]
        print(S.film(f'{scene}-{mb.SPECIES}', acts, O.out_dir(ma, 'film'), {c: scene.replace('_', ' ') for c in ma.CLIPS}, follow=False))


if __name__ == '__main__':
    main(sys.argv[1:])
