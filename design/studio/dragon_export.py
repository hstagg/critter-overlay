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
import dragon_props as PR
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


STUDY_MS = 70                           # the studies' frame time: a one-shot clip keeps its designed length


def shot(fn, n_src, cam, extra=None):
    """A clip played once, first to last: 10 fps, as many frames as keep the study's timing."""
    n = max(10, round(n_src * STUDY_MS / 100))
    return (fixed(at(fn, n_src, n, False), cam), n, 10, False, extra or {})


def _end_moves(start_cam, end_cam):
    """How far the feet point moves over a clip that starts in one camera's place and ends in another's, in frame units."""
    return [round((end_cam[0] - start_cam[0]) * SCALE, 2), round((end_cam[1] - start_cam[1]) * SCALE, 2)]


def _fu(info):
    """A pair clip's info for the game: its spots also in frame units from the feet point (x the way it
    faces, y down), as '<key>_fu'; the study's GIF camera left out."""
    def fx(p):
        return [round((p[0] - REST_CAM[0]) * SCALE, 1), round((p[1] - REST_CAM[1]) * SCALE, 1)]
    out = {k: v for k, v in info.items() if k != 'camera'}
    for k in ('aim', 'arc_from', 'centre'):
        if k in info:
            out[k + '_fu'] = fx(info[k])
    if 'aims' in info:
        out['aims_fu'] = [fx(a) for a in info['aims']]
    if 'floor' in info:
        out['floor_fu'] = round((info['floor'] - REST_CAM[1]) * SCALE, 1)
    return json.loads(json.dumps(out))


# name: (frame k -> (pose, camera), frames, fps, loop, extra)
CLIPS = {
    # the walk: its whole loop, three hops (each hop's head does something of its own); it can stop
    # to land or turn only where the walk-18 pose comes round (export frames 12 and 28; the third
    # hop's has its tongue out)
    'walk': (walk_frame, WALK_N, 12, True, {'stride': round(3 * M.D * SCALE, 2), 'stops': [12, 28]}),
    'climb': (climb_frame, 32, 20, True, {'stride': round(2 * S.RISE * SCALE, 2), 'out_at': 16}),
    'climbin': shot(S.climbin_pose, S.TRANS_N, walk_cam(T_LAND), {'moves': [0.0, 0.0]}),
    'climbout': shot(S.climbout_pose, S.TRANS_N, climb_cam(1), {'moves': CLIMBOUT_MOVES, 'ends': 'turned'}),
    'sit': (fixed(at(C.sit_pose, C.SIT_N, 32), REST_CAM), 32, 8, True, {}),
    'nap': (fixed(at(getattr(C, 'nap_rest', C.nap_pose), C.NAP_N, 16), REST_CAM), 16, 6, True, {}),   # placed on the rest's cloud, as coil leaves it
    'coil': shot(C.coil_pose, C.COIL_N, REST_CAM),
    'land': shot(C.land_pose, C.LAND_N, walk_cam(T_LAND), {'moves': _end_moves(walk_cam(T_LAND), walk_cam(T_LAND))}),
    'rise': shot(C.rise_pose, C.RISE_N, walk_cam(T_LAND), {'moves': _end_moves(walk_cam(T_LAND), walk_cam(1.0)), 'walk_from': 16}),
    'held': (fixed(at(C.held_pose, C.HELD_N, 12), REST_CAM), 12, 10, True, {}),
    'thrown': (fixed(at(C.thrown_pose, C.THROWN_N, 8), REST_CAM), 8, 12, True, {}),
    'act-fire': shot(C.fire_pose, C.FIRE_N, REST_CAM),
}
if TU:
    CLIPS['turn'] = shot(TU.turn_pose, TU.TURN_N, walk_cam(T_LAND), {'ends': 'turned'})
for _name, (_fn, _n) in (A.ACTS.items() if A else []):
    CLIPS['act-' + _name] = shot(_fn, _n, REST_CAM)
def _per_frame(info, n_src, n):
    """carry and guard: their per-frame spots (the rider's seat, the snout) for each export frame, in frame
    units from the feet; their beats (study frame ranges) as fractions of the clip."""
    out = _fu(info)
    pick = [round(k * (n_src - 1) / max(1, n - 1)) for k in range(n)]
    for key in ('rider', 'snout'):
        if key in info:
            out[key] = None
            out[key + '_fu'] = [[round((info[key][i][0] - REST_CAM[0]) * SCALE, 1),
                                 round((info[key][i][1] - REST_CAM[1]) * SCALE, 1)] for i in pick]
    if 'wait' in info:
        out['wait_fu'] = [round((info['wait'][0] - REST_CAM[0]) * SCALE, 1), round((info['wait'][1] - REST_CAM[1]) * SCALE, 1)]
    if 'ring' in info:
        cx, cy, rx, ry = info['ring']
        out['ring_fu'] = [round((cx - REST_CAM[0]) * SCALE, 1), round((cy - REST_CAM[1]) * SCALE, 1), round(rx * SCALE, 1), round(ry * SCALE, 1)]
    out['beats'] = {k: ([round(v[0] / (n_src - 1), 3), round(v[1] / (n_src - 1), 3)] if isinstance(v, (list, tuple)) else v)
                    for k, v in info.get('beats', {}).items()}
    return {k: v for k, v in out.items() if v is not None}


for _src in (P.PAIRCLIPS if P else {}, K.CARRY if K else {}):
    if K and _src is K.CARRY:
        K.setup()
    for _name, (_fn, _n, _info) in _src.items():
        if K and _src is K.CARRY:
            c = shot(_fn, _n, REST_CAM)
            c[4].update({'info': _per_frame(_info, _n, c[1])})
            if _name == 'guard':
                c[4]['layers'] = True          # round the kitten: the near side in front of it, drawn in its window
            CLIPS['act-' + _name] = c
        else:
            CLIPS['act-' + _name] = shot(_fn, _n, REST_CAM, {'info': _fu(_info)})
_ring = lambda fn: (lambda k: (_pose(fn(k * 1.5)), RING_CAM))   # 2/3 of the study's frames, at 9.5 fps: its 80 ms timing
CLIPS.update({
    'twin-ring': (_ring(lambda f: T.ring_pose(f)), T.RING_N * 2 // 3, 9.5, True, {'layers': True, 'partner_offset': T.RING_N // 3}),
    'twin-bite': (_ring(T.bite_pose), T.BITE_N * 2 // 3, 9.5, False, {'layers': True, 'nip': T.BITE_AT}),
    'twin-bitten': (_ring(T.bitten_pose), T.BITE_N * 2 // 3, 9.5, False, {'layers': True}),
    'twin-liftA': shot(lambda f: T.lift_pose(f, 'A'), T.LIFT_N, RING_CAM, {'layers': True, 'rest_at': round(-(T.RR + 40) * SCALE, 2)}),
    'twin-liftB': shot(lambda f: T.lift_pose(f, 'B'), T.LIFT_N, RING_CAM, {'layers': True, 'rest_at': round((T.RR + 40) * SCALE, 2)}),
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


def props(info):
    """The props (dragon_props.py), drawn once for every colour, about their anchors."""
    from PIL import Image
    info['props'] = {}
    for name, (fn, n, fps) in PR.PROPS.items():
        svgs = [PR.svg_at(fn, k, SCALE, CANVAS, CANVAS, CANVAS / 2, CANVAS / 2) for k in range(n)]
        pairs = [write(TMP, f'prop-{name}-{k:02d}', s) for k, s in enumerate(svgs)]
        render(pairs, 1.0)
        ims = [Image.open(b).convert('RGBA') for _, b in pairs]
        box = None
        for im in ims:
            b = im.getbbox()
            if b:
                box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        box = (box[0] - 3, box[1] - 3, box[2] + 3, box[3] + 3)
        w, h = box[2] - box[0], box[3] - box[1]
        cw, ch = round(w * PART), round(h * PART)
        cols = max(1, min(n, 4096 // cw))
        sheet = Image.new('RGBA', (cols * cw, math.ceil(n / cols) * ch), (0, 0, 0, 0))
        for i, im in enumerate(ims):
            sheet.alpha_composite(im.crop(box).resize((cw, ch), Image.LANCZOS), ((i % cols) * cw, (i // cols) * ch))
        os.makedirs(os.path.join(OUT, 'props'), exist_ok=True)
        png = os.path.join(OUT, 'props', name + '.png')
        sheet.save(png, optimize=True)
        with open(png + '.import', 'w', newline='\n') as fh:
            fh.write('[remap]\n\nimporter="keep"\n')
        c0 = CANVAS / 2
        info['props'][name] = {'frames': n, 'fps': fps, 'cell': [cw, ch], 'cols': cols,
                               'box': [box[0] - c0, box[1] - c0, w, h]}
        if name in PR.LOOPS:
            info['props'][name]['loop'] = PR.LOOPS[name]
        print(f'prop {name}: {n} frames, {w} x {h}')


def main():
    from PIL import Image
    os.makedirs(TMP, exist_ok=True)
    dragon_r5.W = dragon_r5.H = CANVAS
    old = {}
    if os.path.exists(os.path.join(OUT, 'clips.json')):
        old = json.load(open(os.path.join(OUT, 'clips.json')))
    info = {'faces': 'right', 'ground': 262, 'stride_px': round(3 * M.D * SCALE, 1), 'part': PART,
            'rest_floor': round(((P.FLOOR if P else 144.0) - REST_CAM[1]) * SCALE, 1),
            'sheets': True, 'clips': dict(old.get('clips', {})) if _ARGS else {}}
    names = [n for n in CLIPS if not _ARGS or n in _ARGS]
    if os.environ.get('COLOUR', 'jade') == 'jade' and (not _ARGS or 'props' in _ARGS):
        dragon_r5.W = dragon_r5.H = CANVAS
        props(info)
    elif 'props' in old:
        info['props'] = old['props']
    boxes, heads, frames = {}, {}, {}
    for colour, opt in COLOURS.items():
        if os.environ.get('ONE') and colour != 'jade':
            continue
        if os.environ.get('COLOUR') and colour != os.environ['COLOUR']:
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
                q0 = [dict(q) for q in M.QUEUE]     # the clouds' specs the pose made: each layer draws them all again
                for ly in layers:
                    M.QUEUE[:] = [dict(q) for q in q0]
                    s, h = draw(opt, pose, cam, ly)
                    svgs[ly].append(s)
                hs.append(h)
                M.QUEUE.clear()
            M.QUEUE.clear()
            ims = {}
            for ly in layers:
                tag = f'{colour}-{name}' + (f'-{ly}' if ly else '')
                pairs = [write(TMP, f'{tag}-{k:02d}', s) for k, s in enumerate(svgs[ly])]
                render(pairs, 1.0)
                ims[ly] = [Image.open(b).convert('RGBA') for _, b in pairs]
            c0 = CANVAS / 2
            if name not in boxes and os.environ.get('COLOUR', 'jade') != 'jade' and name in old.get('clips', {}):
                b = old['clips'][name]['box']             # the jade run's box: every colour's sheets match it
                boxes[name] = (round(b[0] + c0), round(b[1] + c0), round(b[0] + c0) + b[2], round(b[1] + c0) + b[3])
                heads[name] = hs
            if name not in boxes:                         # the box from the first colour: they all match
                box = None
                for ly in layers:
                    for im in ims[ly]:
                        b = im.getbbox()
                        if b:
                            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
                box = (box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6)   # room for another colour's horns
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
                png = os.path.join(OUT, colour, f'{name}' + (f'-{ly}' if ly else '') + '.png')
                sheet.save(png, optimize=True)
                with open(png + '.import', 'w', newline='\n') as fh:   # read as the file itself, not imported
                    fh.write('[remap]\n\nimporter="keep"\n')
            entry = {'fps': fps, 'loop': loop, 'frames': n, 'cell': [cw, ch], 'cols': cols,
                     'box': [box[0] - c0, box[1] - c0, w, h],
                     'bounds': [box[0] - c0, box[1] - c0, w, h],
                     'head': {str(k): hh for k, hh in enumerate(heads[name]) if hh}}
            entry.update({k: v for k, v in extra.items() if k not in ('layers', 'svg')})
            if extra.get('layers'):
                entry['layers'] = ['far', 'near']
            info['clips'][name] = entry
            print(f'{colour} {name}: {n} frames, {w} x {h} frame units, sheet {cols * cw} x {rows * ch}')
    if os.environ.get('COLOUR', 'jade') == 'jade' and not os.environ.get('NO_JSON'):
        with open(os.path.join(OUT, 'clips.json'), 'w', newline='\n') as fh:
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
