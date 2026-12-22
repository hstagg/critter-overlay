"""The dragon's frames for the game: every movement study, in each colour, one
sheet per clip.

A frame critter (godot/critters/kit/frames.gd) shows one frame of a clip at a
time. The dragon's clips are many (walking, climbing, resting, its acts, its
pairs, two dragons together), so each clip has its own sheet,
art/dragon/<colour>/<clip>.png, loaded the first time it plays and let go when
it has not been drawn for a while (godot/critters/dragon.gd). Only the
colours on screen are ever loaded.

Where the frames sit. Every clip is drawn by a fixed camera in its own study's
space, centred on the dragon's feet point (the game's base_pt), and the joins
between clips are lined up through those cameras: the last frame of one clip
is the first of the next, in the same place on the screen. The spaces:

  walk    the walk's own space; its camera rides along with the hops (the
          clouds slide back under it), so the feet point is always the
          dragon's own, moving with it.
  rest    the resting coil on its cloud, and everything done from it (sit,
          nap, coil, the acts, the pair moves): one fixed camera, placed where
          the land clip leaves it, so landing hands over to resting exactly.
  climb   the coil up a wall; its camera rides up with the climb.
  ring    two dragons round the pearl, centred on the ring's middle.

A clip that ends somewhere else than it began (land, rise, the joins onto and
off the coil) says so in clips.json as "moves": how far, in frame units, the
feet point has to move when the clip ends for the next clip to carry on from
the same place.

clips.json, per clip: fps, loop, frames, "cell" [w, h] in sheet pixels,
"box" [x, y, w, h] the cell in frame units with the feet point at 0, 0,
"bounds" the drawn part (for the hit area), "head" per frame [cx, cy, r, turn]
(the head's middle and size in frame units from the feet point, its turn in
degrees; for clothes and for a rider), "layer" for the two-dragon clips
(near/far, two sheets), "moves", and the study's own "info" (when a breath
lands, where a partner stands, a rider's path).

    python design/studio/dragon_export.py [clip ...]     (ONE=1: jade only)
    ->  godot/art/dragon/<colour>/<clip>.png and godot/art/dragon/clips.json
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]
import dragon_spiral as S              # imports dragon_motion (the walk) too
import dragon_motion as M
import dragon_clips as C
import dragon_twin as T
import dragon_r5
from common import HERE
from dragon_r5 import OPTIONS, dragon, render, write

try:
    import dragon_acts as A
except ImportError:
    A = None
try:
    import dragon_pairclips as P
except ImportError:
    P = None
try:
    import dragon_carry as K
except ImportError:
    K = None
try:
    import dragon_turn as TU
except ImportError:
    TU = None

OUT = os.environ.get('DRAGON_OUT') or os.path.join(HERE, '..', '..', 'godot', 'art', 'dragon')
COLOURS = {'jade': 'A', 'azure': 'C', 'midnight': 'D', 'imperial': 'B'}   # the script's VARIANTS, commonest first
SCALE = 0.53 * 1.15                     # frame units per study unit (the developer, 2026-12-21: a little bigger)
PART = 0.75                             # frames.gd's PART_SCALE: sheet pixels per frame unit
CANVAS = 1100                           # the render, before cropping (px; one px a frame unit)
TMP = os.path.join(HERE, 'out', 'dragon-export')
HEAD_C = (24.0, -8.0)                   # the middle of the head in its own drawing, and its size
HEAD_R = 36.0

# --- the cameras ---------------------------------------------------------------------------------
FLOOR = M.CLOUD_Y + 18 * M.CK           # the walk's floor: the bottom of its clouds, in its space
T_LAND = C.F_LAND / M.PER_HOP           # the walk's time where it lands and where it winds into the climb


def walk_cam(t):
    return (M.D * t - 10, FLOOR)


REST_CAM = (walk_cam(T_LAND)[0] - (1 + M.D), FLOOR - (M.CLOUD_Y - 4 * C.CS))   # land's camera, in the rest's space


def _climb_shift():
    """Where climbin put the climb's frame 0 (its shift into the walk's space)."""
    a = S._quiet(M.frame_pose, S.F_IN)[0]
    b = S._quiet(S.frame_pose, 0)[0]
    ahead = max(a['items'], key=lambda it: it[1])
    c0 = min(b['items'], key=lambda it: abs(it[1]) + abs(it[2]))
    return ahead[1] - c0[1], ahead[2] - c0[2]


CLIMB_DX, CLIMB_DY = _climb_shift()


def climb_cam(t):
    w = walk_cam(T_LAND)
    return (w[0] - CLIMB_DX, w[1] - CLIMB_DY - S.RISE * t)


RING_CAM = (0.0, REST_CAM[1])
WALK_N = 48                             # export frames of the walk: its three hops (72 study frames)


def _climbout_moves():
    """Where climbout leaves the feet point (the turned walk's, heading left), from the climb's at t = 1."""
    a = S._quiet(S.frame_pose, S.F_OUT)[0]
    b = S.turned(S._quiet(M.frame_pose, S.F_IN)[0])
    cb = min(b['items'], key=lambda it: it[1])
    ca = min(a['items'], key=lambda it: math.hypot(it[1] - a['pts'][20][0], it[2] - a['pts'][20][1]) if it[4] > 0.5 else 1e9)
    w = walk_cam(T_LAND)
    end = (-w[0] + ca[1] - cb[1], w[1] + ca[2] - cb[2])
    c = climb_cam(1)
    return [round((end[0] - c[0]) * SCALE, 2), round((end[1] - c[1]) * SCALE, 2)]


CLIMBOUT_MOVES = _climbout_moves()           # the ring's middle; its rests stand at -/+ (RR + 40), as dragon_twin puts them


# --- the clips -----------------------------------------------------------------------------------
def _pose(r):
    return r[0] if isinstance(r, tuple) else r


def at(fn, n_src, n, loop=True):
    """Study frame for export frame k of n: evenly through a loop, or first to last."""
    return lambda k: _pose(fn(k * n_src / n if loop else round(k * (n_src - 1) / max(1, n - 1))))


def walk_frame(k):
    t = k * 1.5 / M.PER_HOP                    # 48 frames: the study's 72, so the loop closes
    return _pose(M.frame_pose(k * 1.5)), walk_cam(t)


def climb_frame(k):
    t = k * 1.5 / S.PER_HOP
    return _pose(S.frame_pose(k * 1.5)), climb_cam(t)


def fixed(fn, cam):
    return lambda k: (fn(k), cam)


def _end_moves(start_cam, end_cam):
    """How far the feet point moves over a clip that starts in one camera's place and ends in another's, in frame units."""
    return [round((end_cam[0] - start_cam[0]) * SCALE, 2), round((end_cam[1] - start_cam[1]) * SCALE, 2)]


# name: (frame k -> (pose, camera), frames, fps, loop, extra)
CLIPS = {
    # the walk: its whole loop, three hops (each hop's head does something of its own); it can stop
    # to land or turn only where the walk-18 pose comes round (export frames 12 and 28; the third
    # hop's has its tongue out)
    'walk': (walk_frame, WALK_N, 12, True, {'stride': round(3 * M.D * SCALE, 2), 'stops': [12, 28]}),
    'climb': (climb_frame, 32, 20, True, {'stride': round(2 * S.RISE * SCALE, 2), 'out_at': 16}),
    'climbin': (fixed(at(S.climbin_pose, S.TRANS_N, 12, False), walk_cam(T_LAND)), 12, 12, False,
                {'moves': [0.0, 0.0]}),
    'climbout': (fixed(at(S.climbout_pose, S.TRANS_N, 12, False), climb_cam(1)), 12, 12, False,
                 {'moves': CLIMBOUT_MOVES, 'ends': 'turned'}),
    'sit': (fixed(at(C.sit_pose, C.SIT_N, 32), REST_CAM), 32, 8, True, {}),
    'nap': (fixed(at(C.nap_pose, C.NAP_N, 16), REST_CAM), 16, 6, True, {}),
    'coil': (fixed(at(C.coil_pose, C.COIL_N, 18, False), REST_CAM), 18, 10, False, {}),
    'land': (fixed(at(C.land_pose, C.LAND_N, 15, False), walk_cam(T_LAND)), 15, 12, False,
             {'moves': _end_moves(walk_cam(T_LAND), walk_cam(T_LAND))}),
    'rise': (fixed(at(C.rise_pose, C.RISE_N, 15, False), walk_cam(T_LAND)), 15, 12, False,
             {'moves': _end_moves(walk_cam(T_LAND), walk_cam(1.0)), 'walk_from': 16}),
    'held': (fixed(at(C.held_pose, C.HELD_N, 12), REST_CAM), 12, 10, True, {}),
    'thrown': (fixed(at(C.thrown_pose, C.THROWN_N, 8), REST_CAM), 8, 12, True, {}),
    'act-fire': (fixed(at(C.fire_pose, C.FIRE_N, 24, False), REST_CAM), 24, 10, False, {}),
}
if TU:
    CLIPS['turn'] = (fixed(at(TU.turn_pose, TU.TURN_N, max(12, TU.TURN_N // 2), False), walk_cam(T_LAND)),
                     max(12, TU.TURN_N // 2), 12, False, {'ends': 'turned'})
for _name, (_fn, _n) in (A.ACTS.items() if A else []):
    CLIPS['act-' + _name] = (fixed(at(_fn, _n, max(12, _n // 2), False), REST_CAM), max(12, _n // 2), 10, False, {})
for _src in (P.PAIRCLIPS if P else {}, K.CARRY if K else {}):
    for _name, (_fn, _n, _info) in _src.items():
        CLIPS['act-' + _name] = (fixed(at(_fn, _n, max(12, _n // 2), False), REST_CAM), max(12, _n // 2), 10, False,
                                 {'info': _info})
_ring = lambda fn: (lambda k: (_pose(fn(k * 2)), RING_CAM))
CLIPS.update({
    'twin-ring': (_ring(lambda f: T.ring_pose(f)), T.RING_N // 2, 12, True, {'layers': True, 'partner_offset': T.RING_N // 4}),
    'twin-bite': (_ring(T.bite_pose), T.BITE_N // 2, 12, False, {'layers': True, 'nip': T.BITE_AT}),
    'twin-bitten': (_ring(T.bitten_pose), T.BITE_N // 2, 12, False, {'layers': True}),
    'twin-liftA': (fixed(at(lambda f: T.lift_pose(f, 'A'), T.LIFT_N, 15, False), RING_CAM), 15, 12, False,
                   {'layers': True, 'rest_at': round(-(T.RR + 40) * SCALE, 2)}),
    'twin-liftB': (fixed(at(lambda f: T.lift_pose(f, 'B'), T.LIFT_N, 15, False), RING_CAM), 15, 12, False,
                   {'layers': True, 'rest_at': round((T.RR + 40) * SCALE, 2)}),
    # the pearl they circle, drawn by the game between the far and near layers: a glow that pulses
    'pearl': (lambda k: (None, RING_CAM), 12, 12, True, {'svg': lambda k: T.pearl_only((SCALE,) + RING_CAM, k / 12)}),
})


# --- drawing ------------------------------------------------------------------------------------
def draw(opt, pose, cam, layer=None):
    M.QUEUE.extend(dict(q) for q in pose.get('_q', []))
    ps = dict(pose, camera=(SCALE, cam[0], cam[1]), no_shadow=True)
    if layer:
        ps['layer'] = layer
    q = len(M.QUEUE)
    svg = dragon(OPTIONS[opt], ps)
    head = None
    if getattr(dragon, 'view', None):
        hx, hy = dragon_r5.head_point(*HEAD_C)
        ex, ey = dragon_r5.head_point(HEAD_C[0] + 40, HEAD_C[1])
        turn = math.degrees(math.atan2(ey - hy, ex - hx))
        head = [round(hx - CANVAS / 2, 1), round(hy - CANVAS / 2, 1), round(HEAD_R * SCALE * dragon.head[4] / 1.15, 1),
                round(turn, 1)]
    return svg, head


def main():
    from PIL import Image
    os.makedirs(TMP, exist_ok=True)
    dragon_r5.W = dragon_r5.H = CANVAS
    old = {}
    if os.path.exists(os.path.join(OUT, 'clips.json')):
        old = json.load(open(os.path.join(OUT, 'clips.json')))
    info = {'faces': 'right', 'ground': 262, 'stride_px': round(3 * M.D * SCALE, 1), 'part': PART,
            'sheets': True, 'clips': dict(old.get('clips', {})) if _ARGS else {}}
    names = [n for n in CLIPS if not _ARGS or n in _ARGS]
    boxes, heads, frames = {}, {}, {}
    for colour, opt in COLOURS.items():
        if os.environ.get('ONE') and colour != 'jade':
            continue
        for name in names:
            fn, n, fps, loop, extra = CLIPS[name]
            layers = ['far', 'near'] if extra.get('layers') else [None]
            M.QUEUE.clear()
            svgs, hs = {ly: [] for ly in layers}, []
            for k in range(n):
                if extra.get('svg'):
                    svgs[None].append(extra['svg'](k))
                    hs.append(None)
                    continue
                pose, cam = fn(k)
                for ly in layers:
                    s, h = draw(opt, pose, cam, ly)
                    svgs[ly].append(s)
                hs.append(h)
            M.QUEUE.clear()
            ims = {}
            for ly in layers:
                tag = f'{colour}-{name}' + (f'-{ly}' if ly else '')
                pairs = [write(TMP, f'{tag}-{k:02d}', s) for k, s in enumerate(svgs[ly])]
                render(pairs, 1.0)
                ims[ly] = [Image.open(b).convert('RGBA') for _, b in pairs]
            if name not in boxes:                         # the box from the first colour: they all match
                box = None
                for ly in layers:
                    for im in ims[ly]:
                        b = im.getbbox()
                        if b:
                            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
                box = (box[0] - 2, box[1] - 2, box[2] + 2, box[3] + 2)
                boxes[name], heads[name] = box, hs
            box = boxes[name]
            w, h = box[2] - box[0], box[3] - box[1]
            cw, ch = round(w * PART), round(h * PART)
            cols = max(1, min(n, 4096 // cw))
            rows = math.ceil(n / cols)
            for ly in layers:
                sheet = Image.new('RGBA', (cols * cw, rows * ch), (0, 0, 0, 0))
                for i, im in enumerate(ims[ly]):
                    sheet.alpha_composite(im.crop(box).resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
                sheet = sheet.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
                os.makedirs(os.path.join(OUT, colour), exist_ok=True)
                sheet.save(os.path.join(OUT, colour, f'{name}' + (f'-{ly}' if ly else '') + '.png'), optimize=True)
            c0 = CANVAS / 2
            entry = {'fps': fps, 'loop': loop, 'frames': n, 'cell': [cw, ch], 'cols': cols,
                     'box': [box[0] - c0, box[1] - c0, w, h],
                     'bounds': [box[0] - c0, box[1] - c0, w, h],
                     'head': {str(k): hh for k, hh in enumerate(heads[name]) if hh}}
            entry.update({k: v for k, v in extra.items() if k not in ('layers', 'svg')})
            if extra.get('layers'):
                entry['layers'] = ['far', 'near']
            info['clips'][name] = entry
            print(f'{colour} {name}: {n} frames, {w} x {h} frame units, sheet {cols * cw} x {rows * ch}')
    with open(os.path.join(OUT, 'clips.json'), 'w') as fh:
        json.dump(info, fh, indent=1)
    total = 0
    for colour in COLOURS:
        d = os.path.join(OUT, colour)
        if os.path.isdir(d):
            size = sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d) if f.endswith('.png'))
            total += size
            print(colour, size // 1024, 'KB')
    print('all colours', total // 1024, 'KB')


if __name__ == '__main__':
    main()
