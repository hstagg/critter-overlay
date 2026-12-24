"""The dragon's frames for the game: every clip in dragon_set.py, in each colour, one sheet per clip.

A frame critter (godot/critters/kit/frames.gd) shows one frame of a clip at a time. The dragon's clips are many, so
each clip has its own sheet, art/dragon/sheets/<clip>.png, loaded just before it plays and let go when it has not been
drawn for a while (godot/critters/dragon.gd). The four colours are the same drawing, so it is kept once: a picture of
numbers, and a palette for each colour (<clip>.pal.json) that is put into it as it is read. Four sets of sheets were
four times the download.

Where the frames sit. Every frame is drawn about the dragon's feet point (the game's base_pt), wherever that is in the
clip's own space at that moment (dragon_set.py's feet(t)). Clips hand over to each other in the same place because
their feet points agree there. A clip whose feet point goes somewhere (rising into the walk, the leap at a wall, the
crawl onto a cloud) says so in "path": how far it has gone, in frame units, at each frame. The game moves the critter
by it, so the window goes smoothly with the picture instead of jumping when the clip ends.

clips.json, per clip: fps, loop, frames, "box" [x, y, w, h] all it draws, in frame units with the feet point at 0, 0, "rects"
each frame's place (six numbers a frame: x, y, w, h on the sheet, then where that goes in the box, in sheet pixels: every
frame is trimmed to what is drawn, which halves the memory), "head" per frame [cx, cy, r, turn, yaw] (its middle and size
in frame units, its turn in degrees; for clothes and for a rider), "layers" for clips that go round something (far and
near, two sheets), "path", and whatever else dragon_set.py says of it.

    python design/studio/dragon_export.py [clip ... | props | scripts]     (COLOURS=jade,midnight: only those; WORKERS=6)
    ->  godot/art/dragon/sheets/, godot/art/dragon/props/ and godot/art/dragon/clips.json
"""
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')          # each worker is one process: a pool of threads in each only takes memory
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]
from common import HERE

OUT = os.environ.get('DRAGON_OUT') or os.path.join(HERE, '..', '..', 'godot', 'art', 'dragon')
COLOURS = {'jade': 'A', 'azure': 'C', 'midnight': 'D', 'imperial': 'B'}   # the script's VARIANTS, commonest first
PART = 0.75                             # frames.gd's PART_SCALE: sheet pixels per frame unit
TMP = os.path.join(HERE, 'out', 'dragon-export')
HEAD_C, HEAD_R = (24.0, -8.0), 36.0     # the middle of the head in its own drawing, and its size


def spread(pose):
    """The box a pose is drawn in, roughly, in its own space: (left, top, right, bottom)."""
    P = np.asarray(pose['p3'])
    h = pose['head']
    fx = h.get('pose') or {}
    g = float(np.max(pose['k'])) if pose.get('k') is not None else 1.0          # drawn nearer: all of it is bigger
    g = max(g, h.get('k', 1.0))
    big = (330 if (fx.get('fire') and fx['fire'][0] > 0.02) or fx.get('head_fx') else 160) * g
    x0, y0, x1, y1 = [P[0][0] - big], [P[0][1] - big], [P[0][0] + big], [P[0][1] + big]
    r = 88 * g
    x0.append(P[:, 0].min() - r), y0.append(P[:, 1].min() - r), x1.append(P[:, 0].max() + r), y1.append(P[:, 1].max() + r)
    for it in pose.get('items', []):
        sp = (it[6] if len(it) > 6 else None) or {}
        k = it[3] * max(1.45, 1.35 * sp.get('scale', 1.0) * (1 + 0.6 * sp.get('spread', 0.0)))      # one puffing away is wider
        x0.append(it[1] - 74 * k), x1.append(it[1] + 74 * k), y0.append(it[2] - 48 * k), y1.append(it[2] + 48 * k)
    for pts, radii, _ in pose.get('tubes', []):                      # (left out, the rabbit's smoke stopped half way to it)
        x0.append(pts[:, 0].min() - 20), x1.append(pts[:, 0].max() + 20), y0.append(pts[:, 1].min() - 20), y1.append(pts[:, 1].max() + 20)
    for f in pose.get('fx', []):
        r = f[4] if len(f) > 4 else 110
        x0.append(f[0] - r), x1.append(f[0] + r), y0.append(f[1] - r), y1.append(f[1] + r)
    return min(x0), min(y0), max(x1), max(y1)


def _about(c, t):
    ps = c['pose'](t)
    fx, fy = c['feet'](t)[:2]
    x0, y0, x1, y1 = spread(ps)
    return ps, (fx, fy), (x0 - fx, y0 - fy, x1 - fx, y1 - fy)


def times(c):
    import dragon_set
    n = dragon_set.frames(c['T'], c['fps'], c['loop'])
    return [k * c['T'] / (n if c['loop'] else n - 1) for k in range(n)]


def measure(name):
    """The clip's view: the box, in study units from the feet point, that holds every frame."""
    import dragon_set
    c = dragon_set.CLIPS[name]
    b = np.array([_about(c, t)[2] for t in times(c)])
    return name, (float(b[:, 0].min()), float(b[:, 1].min()), float(b[:, 2].max()), float(b[:, 3].max())), len(b)


def chunk(job):
    """Some frames of a clip, in every colour and layer: each trimmed to what is drawn ((x, y, its picture in each
    colour) by layer), and the head's place in each."""
    import dragon3d as D
    import dragon_set
    name, box, ks, colours = job
    c = dragon_set.CLIPS[name]
    px = dragon_set.SCALE * PART
    ts, shots, heads, at = times(c), [], [], []
    for k in ks:
        ps, f, own = _about(c, ts[k])
        # its own window onto the clip's grid of pixels, no bigger than it needs
        ox, oy = math.floor((own[0] - box[0]) * px), math.floor((own[1] - box[1]) * px)
        w, h = math.ceil((own[2] - own[0]) * px) + 2, math.ceil((own[3] - own[1]) * px) + 2
        shots.append((ps, (f[0] + box[0] + (ox + w / 2) / px, f[1] + box[1] + (oy + h / 2) / px), px, w, h))
        at.append((ox, oy))
        hd = ps['head']
        p, y, m = math.radians(hd['pitch']), math.radians(hd['yaw']), 1.15 * hd.get('k', 1.0)
        lx, ly = HEAD_C[0] * math.cos(p) - HEAD_C[1] * math.sin(p), HEAD_C[0] * math.sin(p) + HEAD_C[1] * math.cos(p)
        s = dragon_set.SCALE
        heads.append([round((hd['at'][0] - f[0] + lx * math.cos(y) * m) * s, 1), round((hd['at'][1] - f[1] + ly * m) * s, 1),
                      round(HEAD_R * s * hd.get('k', 1.0), 1), round(hd['pitch'] + hd.get('roll', 0.0), 1), round(hd['yaw'] % 360, 1)])
    layers = ('far', 'near') if c['extra'].get('layers') else (None,)
    out = []
    for im, (ox, oy) in zip(D.pictures(shots, [COLOURS[q] for q in colours], layers), at):
        got = {}
        for ly in layers:
            all_ = [np.asarray(im[COLOURS[q], ly]) for q in colours]
            x, y, w, h = trim(all_)
            a = all_[0][..., 3]
            cut = max(int((e > 120).sum()) for e in (a[0], a[-1], a[:, 0], a[:, -1]))
            if cut > 2:                                                  # the surfer's antlers were sliced off flat, and nothing said so
                print(f'CUT OFF: {name}, frame {ks[len(out)]}: {cut} solid pixels on the edge of its picture (spread())', flush=True)
            got[ly] = (ox + x, oy + y, np.stack([v[y:y + h, x:x + w] for v in all_]))
        out.append(got)
    return name, ks, heads, out


def pack(sizes, most=4096):
    """Where each trimmed frame goes on its sheet, in rows: ([(x, y)], width, height)."""
    wide = min(most, max(max(w for w, _ in sizes) + 2, int(math.sqrt(sum((w + 2) * (h + 2) for w, h in sizes)) * 1.15)))
    at, x, y, row, right = [], 1, 1, 0, 0
    for w, h in sizes:
        if x + w + 1 > wide:
            x, y, row = 1, y + row + 2, 0
        at.append((x, y))
        x, row, right = x + w + 2, max(row, h), max(right, x + w + 1)
    return at, right, y + row + 1


def trim(ims, floor=6):
    """The part of a frame that is drawn, over all its colours: (x0, y0, w, h) (a dot if nothing is)."""
    m = np.max([im[..., 3] for im in ims], 0) > floor
    if not m.any():
        return 0, 0, 1, 1
    ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
    h, w = m.shape
    x0, y0, x1, y1 = max(0, xs[0] - 1), max(0, ys[0] - 1), min(w, xs[-1] + 2), min(h, ys[-1] + 2)
    return int(x0), int(y0), int(x1 - x0), int(y1 - y0)


def few(sheet, most=255, seed=7):
    """One picture's pixels as a number each, and what each number is in every colour: the colours' sheets are the same
    drawing, so pixels alike in all of them share a number. sheet: (colours, h, w, 4). Returns (h, w) of numbers, and
    (colours, 256, 4); 0 is clear."""
    n, h, w, _ = sheet.shape
    a = sheet[0, ..., 3].reshape(-1).astype(np.float32)
    on = np.nonzero(a > 3)[0]
    v = np.concatenate([sheet[c, ..., :3].reshape(-1, 3)[on].astype(np.float32) * (a[on, None] / 255) for c in range(n)] + [a[on, None] * 1.5], 1)
    q = np.round(v / 6).astype(np.uint64)
    key = np.zeros(len(q), dtype=np.uint64)
    for j in range(q.shape[1]):
        key = key * np.uint64(1000003) + q[:, j] + np.uint64(j)
    _, first, back, count = np.unique(key, return_index=True, return_inverse=True, return_counts=True)
    U, W = v[first], np.sqrt(count.astype(np.float32))
    # cut the widest box in two until there are enough, then settle the middles
    boxes = [np.arange(len(U))]
    spread_ = lambda ix: float((U[ix].max(0) - U[ix].min(0)).max() * W[ix].sum() ** 0.35) if len(ix) > 1 else 0.0
    size = [spread_(boxes[0])]
    while len(boxes) < min(most, len(U)):
        i = int(np.argmax(size))
        if size[i] <= 0:
            break
        ix = boxes[i]
        d = int(np.argmax(U[ix].max(0) - U[ix].min(0)))
        o = ix[np.argsort(U[ix, d], kind='stable')]
        cut = int(np.clip(np.searchsorted(np.cumsum(W[o]), W[o].sum() / 2), 1, len(o) - 1))
        boxes[i], size[i] = o[:cut], spread_(o[:cut])
        boxes.append(o[cut:])
        size.append(spread_(o[cut:]))
    mid = np.stack([(U[ix] * W[ix, None]).sum(0) / W[ix].sum() for ix in boxes])

    def nearest():
        out = np.empty(len(U), dtype=np.int32)
        m2 = (mid ** 2).sum(1)
        for i in range(0, len(U), 20000):
            out[i:i + 20000] = np.argmin(m2 - 2 * U[i:i + 20000] @ mid.T, 1)
        return out
    for _ in range(4):
        own = nearest()
        for d in range(mid.shape[1]):
            s = np.bincount(own, U[:, d] * W, len(mid))
            t = np.bincount(own, W, len(mid))
            mid[:, d] = np.where(t > 0, s / np.maximum(t, 1e-6), mid[:, d])
    own = nearest()
    num = np.zeros(h * w, dtype=np.uint8)
    num[on] = (own[back.reshape(-1)] + 1).astype(np.uint8)
    pal = np.zeros((n, 256, 4), dtype=np.uint8)
    al = np.clip(mid[:, -1] / 1.5, 1, 255)
    for c in range(n):
        pal[c, 1:len(mid) + 1, :3] = np.clip(mid[:, 3 * c:3 * c + 3] / (al[:, None] / 255), 0, 255).round()
        pal[c, 1:len(mid) + 1, 3] = al.round()
    return num.reshape(h, w), pal


def _part(kind, data):
    import struct
    import zlib
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))


def paints(pal):
    """A palette as the two pieces of a PNG that hold it (its colours, then how clear each is): always PAL_BYTES long."""
    return _part(b'PLTE', pal[:, :3].tobytes()) + _part(b'tRNS', pal[:, 3].tobytes())


PAL_AT, PAL_BYTES = 33, (12 + 768) + (12 + 256)    # where the palette is in one of these files, and how long


def save_sheet(sheet, path, colours):
    """The drawing once, as a PNG of numbers with the first colour's palette in it, and beside it (.pal.json) the
    palette of every colour, ready to be put in its place as it is read (dragon.gd _read)."""
    import base64
    import struct
    import zlib
    num, pal = few(sheet)
    h, w = num.shape
    rows = np.zeros((h, w + 1), dtype=np.uint8)
    rows[:, 1:] = num
    data = (b'\x89PNG\r\n\x1a\n' + _part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 3, 0, 0, 0)) + paints(pal[0])
            + _part(b'IDAT', zlib.compress(rows.tobytes(), 9)) + _part(b'IEND', b''))
    assert data[PAL_AT:PAL_AT + PAL_BYTES] == paints(pal[0])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as fh:
        fh.write(data)
    with open(path + '.import', 'w', newline='\n') as fh:              # read as the file itself, not imported
        fh.write('[remap]\n\nimporter="keep"\n')
    if len(colours) > 1:
        with open(path[:-4] + '.pal.json', 'w', newline='\n') as fh:
            json.dump({q: base64.b64encode(paints(pal[i])).decode() for i, q in enumerate(colours)}, fh, indent=0)


def sheets(got, path, colours, corner, k):
    """Pack each layer's trimmed frames onto a sheet. got: per frame {layer: (x, y, its picture in each colour)}.
    Returns the box of all of it (frame units; corner: where the pixel grid's 0, 0 is; k: frame units a pixel) and the
    frames' places: per layer a flat list, six numbers a frame: x, y, w, h on the sheet, then where it goes in the box."""
    layers = list(got[0])
    size = lambda q: (q[2].shape[2], q[2].shape[1])
    real = [f[ly] for f in got for ly in layers if size(f[ly])[0] > 1]
    bx, by = min(q[0] for q in real), min(q[1] for q in real)
    bw, bh = max(q[0] + size(q)[0] for q in real) - bx, max(q[1] + size(q)[1] for q in real) - by
    rects, dims = {}, []
    for ly in layers:
        at, sw, sh = pack([size(f[ly]) for f in got])
        if sh > 4096:
            raise SystemExit(f'{path}: its sheet is {sw} x {sh}: more than an older graphics card takes. Fewer frames, or smaller ones')
        sheet = np.zeros((len(colours), sh, sw, 4), dtype=np.uint8)
        for f, (x, y) in zip(got, at):
            w, h = size(f[ly])
            sheet[:, y:y + h, x:x + w] = f[ly][2]
        save_sheet(sheet, path + (f'-{ly}' if ly else '') + '.png', colours)
        dims.append((sw, sh))
        rects[ly or 'all'] = [v for f, p in zip(got, at) for v in (p[0], p[1], *size(f[ly]), max(0, f[ly][0] - bx), max(0, f[ly][1] - by))]
    return [round(corner[0] + bx * k, 2), round(corner[1] + by * k, 2), round(bw * k, 2), round(bh * k, 2)], rects, dims


def finish(name, box, got, heads, info, colours):
    """Pack a clip's frames, and write its entry."""
    import dragon_set
    c, s = dragon_set.CLIPS[name], dragon_set.SCALE
    place, rects, size = sheets(got, os.path.join(OUT, 'sheets', name), colours, (box[0] * s, box[1] * s), 1 / PART)
    e = {'fps': c['fps'], 'loop': c['loop'], 'frames': len(got), 'box': place, 'rects': rects, 'head': heads}
    e.update({k: (v() if callable(v) else v) for k, v in c['extra'].items() if k != 'layers'})
    if c['extra'].get('layers'):
        e['layers'] = ['far', 'near']
    info['clips'][name] = e
    return size


def props(info):
    """The things it makes (dragon_props.py), drawn once for every colour, about their anchors."""
    import dragon3d as D
    import dragon_props as PR
    import dragon_set
    from PIL import Image
    info['props'] = {}
    px = dragon_set.SCALE * PART
    for name, (fn, n, fps) in PR.PROPS.items():
        r = PR.REACH.get(name, 130)
        sp = [D.Sprite(0, 0, 0, fn(k), r, r) for k in range(n)]
        files = D.render_svgs([s.svg(px * 4) for s in sp])
        ims = []
        for f in files:
            im = Image.open(f).convert('RGBA')
            side = math.ceil(im.width / 4)
            pad = Image.new('RGBA', (side * 4, side * 4), (0, 0, 0, 0))
            pad.paste(im, ((side * 4 - im.width) // 2, (side * 4 - im.height) // 2))
            a = np.asarray(pad, dtype=np.float32)
            a = np.concatenate([a[..., :3] * a[..., 3:] / 255, a[..., 3:]], 2).reshape(side, 4, side, 4, 4).mean((1, 3))
            a[..., :3] = np.where(a[..., 3:] > 0, a[..., :3] * 255 / np.maximum(a[..., 3:], 1e-3), 0)
            ims.append(a.clip(0, 255).round().astype(np.uint8))
        side = len(ims[0])
        for im in ims:
            if im[[0, -1], :, 3].max() > 8 or im[:, [0, -1], 3].max() > 8:
                raise SystemExit(f'prop {name} is cut off by its own picture: give it more room (dragon_props.REACH)')
        got = []
        for im in ims:
            x, y, w, h = trim([im])
            got.append({None: (x, y, im[None, y:y + h, x:x + w])})
        box, rects, size = sheets(got, os.path.join(OUT, 'props', name), ['all'], (-side / 2 / PART, -side / 2 / PART), 1 / PART)
        info['props'][name] = {'frames': n, 'fps': fps, 'box': box, 'rects': rects}
        if name in PR.LOOPS:
            info['props'][name]['loop'] = PR.LOOPS[name]
        print(f'prop {name}: {n} frames, {size[0][0]} x {size[0][1]}')


def main():
    import dragon_set
    os.makedirs(TMP, exist_ok=True)
    colours = os.environ.get('COLOURS', ','.join(COLOURS)).split(',')
    path = os.path.join(OUT, 'clips.json')
    old = json.load(open(path)) if os.path.exists(path) else {}
    info = {'faces': 'right', 'ground': 262, 'stride_px': round(3 * dragon_set.M.D * dragon_set.SCALE, 1), 'part': PART,
            'rest_floor': round((144.0 - dragon_set.REST_FEET[1]) * dragon_set.SCALE, 1), 'sheets': True, 'pal_at': PAL_AT, 'pal_bytes': PAL_BYTES,
            'wall': dict(up=[round((dragon_set.W.feet_in(dragon_set.W.IN_T, g)[1] - dragon_set.FLOOR) * dragon_set.SCALE, 2) for g in (-1, 1)],
                         reach=round(dragon_set.W.REACH * dragon_set.SCALE, 2)),
            'ring_at': dragon_set.RING_AT,
            'clips': dict(old.get('clips', {})) if _ARGS else {}, 'props': old.get('props', {})}
    names = [n for n in dragon_set.CLIPS if not _ARGS or n in _ARGS]

    def save():
        with open(path, 'w', newline='\n') as fh:
            json.dump(info, fh, separators=(',', ':'))
    if not _ARGS or 'props' in _ARGS:
        props(info)
        save()                                                          # with the pictures it belongs to
    if os.name == 'nt':                                                 # out of the way of whoever is using the PC
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    t0 = time.time()
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', 6))) as ex:
        views = {n: (b, k) for n, b, k in ex.map(measure, names)}
        jobs = []
        for n in names:
            b, k = views[n]
            jobs += [(n, b, list(range(i, min(k, i + 12))), colours) for i in range(0, k, 12)]
        got = {}
        for name, ks, heads, ims in ex.map(chunk, jobs):
            g = got.setdefault(name, ({}, {}))
            g[0].update(zip(ks, ims))
            g[1].update(zip(ks, heads))
            box, n = views[name]
            if len(g[0]) == n:
                size = finish(name, box, [g[0][k] for k in range(n)], [g[1][k] for k in range(n)], info, colours)
                del got[name]
                save()                                                  # its sheets are written: a run cut short keeps what it did
                print(f'{name}: {n} frames, {size}, {time.time() - t0:.0f} s', flush=True)
    os.makedirs(OUT, exist_ok=True)
    for n, e in info['clips'].items():                                  # what the game is told of the clips not redrawn now
        if n not in names:
            e.update({k: (v() if callable(v) else v) for k, v in dragon_set.CLIPS[n]['extra'].items() if k != 'layers'})
    save()
    total = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs)
    print(f'{total // 1024} KB in all')


if __name__ == '__main__':
    main()
