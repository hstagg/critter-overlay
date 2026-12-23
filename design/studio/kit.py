"""The movement pass's drawing kit: a critter built as soft solids in space, drawn as outlined frames.

Why this way (decided 23 Dec 2026, for docs/release-3.7-plan.md section 5). Three ways were weighed:

1. The dragon's: points scattered over each solid's surface, kept or hidden by depth
   (design/studio/dragon3d.py on the 3.6 line). Fast, but each solid is drawn on its own: where a
   kitten's chest meets its haunch, or a paw its leg, there is a crease and an ink line. A dragon is one
   tube, so it never needed more; a cat is soft lumps that run into each other.
2. A true 3D model drawn with outlines by a headless tool (Blender and its line renderer). Best for
   modelling by hand, but a large new install on a PC short of memory, lines whose weight wanders at
   88 px, and the face, stripes and blush rebuilt as textures in its own material system.
3. This one: each solid is a distance field (ellipsoids and round cones), solids of one group melt into
   each other with a smooth union, and every pixel is found by marching a ray into the field. The body
   is one soft surface that bends and bunches as the spine does; outlines are drawn at one width in
   screen space, so at real size every line is the house's 1.7 px; the face is today's drawing laid on
   the head, so front on it is exactly the approved face, and turning, it wraps round with the head.
   numpy and Pillow only (and Godot, already here, to turn SVG faces into pictures).

It looked best at real size on the kitten: out/kitten/technique.png has the trial (today's parts, this
kit, and the same solids each drawn on its own). So it is the kit.

Making a critter (kitten_model.py is the worked example):

    import kit
    def build(pose, version='common'):        # your species: a pose (a dict you design) -> a Model
        m = kit.Model()
        m.blend['body'] = 24                  # how much the body's solids melt together, units
        m.ell('chest', c, axes, radii, group='body', paint=fn_or_name)
        m.cone('fl_up', a, b, ra, rb, group='leg_fl')
        m.face('face', 'head', c, axes, radii, expr)     # today's face drawing, on every solid of 'head'
        m.head = dict(at=c, axes=axes, r=radius); m.body = centre
        m.point('nose', p); m.contact('paw_fl', ground_point, down)
        return m
    def palette(version): ...                 # colour name -> '#rrggbb', 'ol' the outline
    def faces_for(version): ...               # fn(face name, expr) -> kit.FaceTex
    # optional: shape_of(version) -> a key; versions with the same key share one trace

    cam = kit.Camera(yaw=90, pitch=10, px=1.0, w=330, h=260, at=(0, 110, 0))
    im, rec = kit.draw(build(pose), cam, palette('common'), faces=faces_for('common'))
    ims, recs = kit.shoot_all('kitten_model', poses, cam, versions, workers=2)   # a clip, every version

Space. Units are the rig parts' (the kitten's head is 184 wide; at real size a unit is REAL = 0.42 px, so
a kitten sits about 88 px tall). y up, the ground y = 0, the critter's feet point the origin. A critter
faces +z at rest; +x is its own left, so the viewer's right when it faces you. Camera(yaw=0) sees its
face; yaw=90 its left side, so it faces screen left (as the game's walk draws it); yaw=-90 its right
side. The camera is orthographic and looks down by `pitch` degrees. Review frames are drawn at px = 1.0
(2.4 times real size); real() shrinks one to the game's size.

Groups. Solids in one group melt together (smooth union, Model.blend[group] in units) and are outlined
as one shape. Different groups meet with an ink line, so a near leg is outlined over the body. Within a
group, a fold that hides part of itself (a haunch over the belly) is inked where the depth jumps by FOLD.

Paint. A solid's `paint` is a colour name, or fn(P, L) -> names: P its points in the model's space, L
the same in the solid's own terms, 1 at its surface (an ellipsoid: its axes; a cone: along it 0..1,
towards its `side`, and square to both). Names go through the version's palette, so a version is a
palette, and where its markings differ, its own paint. Light comes from over the viewer's left
shoulder whichever way the camera turns, and the shaded side goes SHADE darker, towards a warm dusk.

The record (one dict per frame) is what clothes, pairs and click bounds hang off. Screen places are
[x, y, depth] in units from the feet point, y down, as the game's frames are: every named point, the
head (centre, size, yaw, pitch, tilt), the body's centre, and every ground contact with whether it is
planted. 'world' keeps the same in the model's space, with each bone and each group's volume, for the
checks; 'area' (from shoot) each group's drawn area.

Clips: frame_times(n, loop), ease, lerp, blend (two poses mixed), follow (a trailing, overshooting
follow-through for tails and ears; loops meet themselves). Pictures: sheet (numbered contact sheet),
strip (real size in a row), onion (frames laid over each other), film (mp4, or GIF without ffmpeg),
beside (old next to new). Checks (plan section 6, step 2), each a list of faults: check_slide (planted
feet stay put), check_volume and check_area (nothing swells), check_bends (no bone turns more than 30
degrees a frame), check_loop (the last frame meets the first), check_join (a join meets its clips);
report() runs them all on a clip.

Speed. About 3 to 7 seconds a review frame, one process. Run at most two at once on the developer's PC
(shoot_all's workers). design/studio/kit.md has the conventions every critter of the pass keeps, and
how to render elsewhere. SVG faces are drawn by Godot once and kept in out/_kit_cache by what is in
them, so a run on another machine needs that folder copied with it.

    python design/studio/kit.py               # draws a test shape and times it
"""
import hashlib
import json
import math
import os
import shutil
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
GODOT = os.environ.get('GODOT', 'godot_console')
OL = '#6B4A3A'                  # warm dark-brown outline
REAL = 0.42                     # px per unit at the game's real size
SS = 3                          # drawn this many times larger, then shrunk: smooth edges
LINE = 4.0                      # outline width, units (today's parts use stroke-width 4)
FOLD = 9.0                      # a depth jump within one group, in units, that gets an ink line
LIGHT = np.array([-0.45, 0.70, 0.55])         # in camera space: up and left of the viewer
LIGHT = LIGHT / np.linalg.norm(LIGHT)
SHADE = 0.26                    # how dark the shaded side goes (0: flat, as today's parts)
SHADE_AT = -0.05                # n.light below this is in shade
BOARD = (38, 32, 50, 255)       # review background: dark, as the app is
TETRA = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], dtype=np.float64)
CACHE = os.path.join(HERE, 'out', '_kit_cache')


# --- small maths --------------------------------------------------------------------------------
def v3(*a):
    return np.array(a[0] if len(a) == 1 else a, dtype=np.float64)


def unit(v):
    v = np.asarray(v, dtype=np.float64)
    return v / max(np.linalg.norm(v), 1e-12)


def rot(axis, deg):
    """Rotation matrix about 'x', 'y', 'z' or a vector, degrees, right-handed."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if isinstance(axis, str):
        axis = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis]
    x, y, z = unit(axis)
    C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
                     [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def ypr(yaw=0.0, pitch=0.0, roll=0.0):
    """Axes turned by yaw (about y, + turns the front towards +x), then pitch (+ nods down), then roll (+ tips
    the top towards +x). Columns are the turned x, y, z axes."""
    return rot('y', yaw) @ rot('x', pitch) @ rot('z', -roll)


def lerp(a, b, u):
    return a + (b - a) * u


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease(u, kind='io'):
    """0..1 -> 0..1. 'io' in and out (smoothstep), 'in' slow start, 'out' slow end, 'io5' smootherstep,
    'back' a little past and back (settle), 'lin'."""
    u = clamp(u)
    if kind == 'in':
        return u * u
    if kind == 'out':
        return 1 - (1 - u) * (1 - u)
    if kind == 'io5':
        return u * u * u * (u * (u * 6 - 15) + 10)
    if kind == 'back':
        s = 1.7
        u -= 1
        return u * u * ((s + 1) * u + s) + 1
    if kind == 'lin':
        return u
    return u * u * (3 - 2 * u)


def two_bone(root, target, l1, l2, pole):
    """Two-bone reach (hip to knee to foot): the middle joint for a root and target, the knee bending towards
    the point `pole`. The target is pulled in if out of reach. Returns (mid, end)."""
    root, target, pole = v3(root), v3(target), v3(pole) - v3(root)
    d = target - root
    L = np.linalg.norm(d)
    L = min(max(L, abs(l1 - l2) + 1e-3), l1 + l2 - 1e-3)
    n = unit(d)
    end = root + n * L
    p = pole - n * (pole @ n)
    p = unit(p) if np.linalg.norm(p) > 1e-9 else unit(np.cross(n, [0, 0, 1.0]))
    ca = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L)
    mid = root + n * l1 * ca + p * l1 * math.sqrt(max(0.0, 1 - ca * ca))
    return mid, end


# --- solids ---------------------------------------------------------------------------------------
class Solid:
    """One solid: an ellipsoid ('ell': centre, axes as columns, radii) or a round cone ('cone': a, b, ra, rb,
    with `flat` < 1 squashing it across `side`, for an ear or a flat tail)."""

    def __init__(self, kind, name, group, paint, face=None, ink=True, **k):
        self.kind, self.name, self.group, self.paint, self.face, self.ink = kind, name, group, paint, face, ink
        self.k = k


class Model:
    """A frame's worth of solids, named points, ground contacts, strokes (whiskers) and the facts the record
    carries (head, body)."""

    def __init__(self):
        self.solids, self.points, self.contacts, self.strokes = [], {}, {}, []
        self.blend = {}                 # group -> smooth-union size, units
        self.head = None                # dict(at, axes, r): the head's centre, its axes, its radius
        self.body = None                # the body's centre
        self.root = v3(0, 0, 0)         # the feet point in the model's space
        self.bones = {}                 # name -> (a, b): for the bend check
        self.faces = []                 # (name, group, centre, axes, radii, expr): a face laid on a group

    def ell(self, name, c, axes, r, group=None, paint='coat', face=None, ink=True):
        s = Solid('ell', name, group or name, paint, face, ink, c=v3(c), M=np.asarray(axes, dtype=np.float64),
                  r=v3(r))
        self.solids.append(s)
        return s

    def cone(self, name, a, b, ra, rb, group=None, paint='coat', flat=1.0, side=(0, 0, 1), ink=True):
        s = Solid('cone', name, group or name, paint, None, ink, a=v3(a), b=v3(b), ra=float(ra), rb=float(rb),
                  flat=float(flat), side=v3(side))
        self.solids.append(s)
        self.bones[name] = (v3(a), v3(b))
        return s

    def chain(self, name, pts, radii, group=None, paint='coat', flat=1.0, side=(0, 0, 1)):
        """A run of cones through pts (a tail, a spine), radius radii[i] at pts[i]."""
        for i in range(len(pts) - 1):
            self.cone(f'{name}{i}', pts[i], pts[i + 1], radii[i], radii[i + 1], group or name, paint, flat, side)

    def face(self, name, group, c, axes, r, expr=None, tex=None):
        """A face drawing laid over every solid of `group` (a head and its muzzle), from the front of the frame
        (c, axes, r): its +z is the way the face looks, r its half-size. expr: what the drawing shows this
        frame (eyes, mouth, look), handed to paint()'s `faces` function to get the picture; or give tex."""
        self.faces.append((name, group, v3(c), np.asarray(axes, dtype=np.float64), v3(r), expr or {}, tex))

    def point(self, name, p):
        self.points[name] = v3(p)

    def contact(self, name, p, down):
        self.contacts[name] = (v3(p), bool(down))

    def stroke(self, pts, width=2.0, colour=OL, alpha=1.0, front=None):
        """A line in space drawn over the picture (a whisker): pts, width in units. front: a point and normal
        (p, n); the stroke is only drawn while n faces the camera."""
        self.strokes.append((np.asarray(pts, dtype=np.float64), width, colour, alpha, front))


# --- the camera -------------------------------------------------------------------------------------
class Camera:
    """Orthographic. yaw turns the camera round the critter (0 sees its face, 90 its left side), pitch looks
    down. px: pixels per unit in the final picture; w, h: its size in pixels; at: the model point at the
    picture's middle."""

    def __init__(self, yaw=0.0, pitch=12.0, px=1.0, w=300, h=260, at=(0, 100, 0)):
        self.yaw, self.pitch, self.px, self.w, self.h, self.at = yaw, pitch, px, int(w), int(h), v3(at)
        # model -> camera: turn the world by -yaw, then tip it towards us by pitch
        self.R = rot('x', pitch) @ rot('y', -yaw)

    def to_cam(self, p):
        return (np.asarray(p, dtype=np.float64) - self.at) @ self.R.T

    def screen(self, p):
        """Model points -> picture pixels (x right, y down) and depth (bigger is nearer)."""
        q = self.to_cam(p)
        q = np.atleast_2d(q)
        x = q[:, 0] * self.px + self.w / 2
        y = -q[:, 1] * self.px + self.h / 2
        return np.stack([x, y, q[:, 2]], 1)


# --- distance fields, in camera space ---------------------------------------------------------------
def _prep(s, cam):
    """A solid moved into camera space, with what its distance and bounds need (in float32: half the
    memory, twice the speed, and a ray's depth is still good to a hundredth of a unit)."""
    q = _prep64(s, cam)
    return {k: (np.asarray(v, dtype=np.float32) if isinstance(v, np.ndarray) else v) for k, v in q.items()}


def _prep64(s, cam):
    R = cam.R
    if s.kind == 'ell':
        c = (s.k['c'] - cam.at) @ R.T
        M = R @ s.k['M']                       # its axes, in camera space (columns)
        r = s.k['r']
        rad = float(r.max())
        return dict(kind='ell', c=c, M=M, r=r, rad=rad, lo=c - rad, hi=c + rad)
    a = (s.k['a'] - cam.at) @ R.T
    b = (s.k['b'] - cam.at) @ R.T
    ra, rb = s.k['ra'], s.k['rb']
    side = R @ unit(s.k['side'])
    lo = np.minimum(a - ra, b - rb)
    hi = np.maximum(a + ra, b + rb)
    return dict(kind='cone', a=a, b=b, ra=ra, rb=rb, flat=s.k['flat'], side=side, lo=lo, hi=hi)


def _dist(q, p):
    """Distance (a bound, close to the surface) from points p (n, 3) to a prepared solid q."""
    if q['kind'] == 'ell':
        L = (p - q['c']) @ q['M']
        r = q['r']
        k0 = np.sqrt(((L / r) ** 2).sum(1))
        k1 = np.sqrt(((L / (r * r)) ** 2).sum(1))
        return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
    a, b, r1, r2 = q['a'], q['b'], q['ra'], q['rb']
    pp = p
    f = q['flat']
    if f < 0.999:                              # squash across `side` about the axis: an ear, a flat tail
        sd = q['side']
        mid = (a + b) / 2
        t = (p - mid) @ sd
        pp = p + np.outer(t, sd) * (1 / f - 1)
    ba = b - a
    l2 = ba @ ba
    rr = r1 - r2
    a2 = l2 - rr * rr
    il2 = 1.0 / l2
    pa = pp - a
    y = pa @ ba
    z = y - l2
    x2 = (((pa * l2) - np.outer(y, ba)) ** 2).sum(1)
    y2 = y * y * l2
    z2 = z * z * l2
    k = np.sign(rr) * rr * rr * x2
    d = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1
    d = np.where(np.sign(y) * a2 * y2 < k, np.sqrt(x2 + y2) * il2 - r1, d)
    d = np.where(np.sign(z) * a2 * z2 > k, np.sqrt(x2 + z2) * il2 - r2, d)
    return d * (f if f < 0.999 else 1.0)


def _smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def _local(q, p):
    """Points in a solid's own terms, for paint. Ellipsoid: its axes, 1 at the surface. Cone: (along 0..1 from
    a to b, towards its `side` and square to both, each 1 at the surface)."""
    if q['kind'] == 'ell':
        return ((p - q['c']) @ q['M']) / q['r']
    ba = q['b'] - q['a']
    u = ((p - q['a']) @ ba) / (ba @ ba)
    off = p - q['a'] - np.outer(u, ba)
    sd = q['side'] - unit(ba) * (q['side'] @ unit(ba))
    sd = unit(sd) if np.linalg.norm(sd) > 1e-9 else unit(np.cross(ba, [1, 0, 0]))
    wd = unit(np.cross(unit(ba), sd))
    r = np.maximum(q['ra'] + (q['rb'] - q['ra']) * np.clip(u, 0, 1), 1e-6)
    return np.stack([u, (off @ sd) / (r * q['flat']), (off @ wd) / r], 1)


# --- faces: an SVG drawing laid on a head ---------------------------------------------------------------
class FaceTex:
    """A face drawing as a picture to lay on a solid's front. svg: the drawing's elements (no <svg> tag), in
    its own coordinates; box (x0, y0, x1, y1): the part of the drawing that spans the solid from -1 to 1 in
    its x and y (the head ellipse's box, for today's heads). wrap: 0 lays it straight on from the front, so
    front on it is exactly the drawing and turning, the far eye narrows as a real one would; above 0 spreads
    it round the head (and front on, moves features outwards)."""

    def __init__(self, svg, box, res=4.0, wrap=0.0):
        self.svg, self.box, self.res, self.wrap = svg, box, res, wrap
        self._im = None

    _seen = {}

    def image(self):
        if self._im is None and self.svg in FaceTex._seen:
            self._im = FaceTex._seen[self.svg]
        if self._im is None:
            x0, y0, x1, y1 = self.box
            w, h = round((x1 - x0) * self.res), round((y1 - y0) * self.res)
            doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}" '
                   f'width="{w}" height="{h}">{self.svg}</svg>')
            self._im = np.asarray(Image.open(svg_png(doc)).convert('RGBA'), dtype=np.float32) / 255.0
            if len(FaceTex._seen) > 64:
                FaceTex._seen.clear()
            FaceTex._seen[self.svg] = self._im
        return self._im

    def sample(self, L):
        """RGBA at local points L (n, 3) of an ellipsoid (1 at its surface); transparent behind the face."""
        im = self.image()
        h, w = im.shape[:2]
        x, y, z = L[:, 0], L[:, 1], L[:, 2]
        # straight on: u = x; wrapped: u from the angle round the head, so a feature keeps its size
        u = x if self.wrap <= 0 else lerp(x, np.arctan2(x, np.maximum(z, 1e-6)) / (math.pi / 2), self.wrap)
        v = y
        fx = (u + 1) / 2 * (w - 1)
        fy = (1 - v) / 2 * (h - 1)
        ok = (z > -0.05) & (fx >= 0) & (fx <= w - 1) & (fy >= 0) & (fy <= h - 1)
        out = np.zeros((len(L), 4), dtype=np.float32)
        if ok.any():
            X, Y = fx[ok], fy[ok]
            x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int)
            x1, y1 = np.minimum(x0 + 1, w - 1), np.minimum(y0 + 1, h - 1)
            tx, ty = (X - x0)[:, None], (Y - y0)[:, None]
            c = (im[y0, x0] * (1 - tx) * (1 - ty) + im[y0, x1] * tx * (1 - ty)
                 + im[y1, x0] * (1 - tx) * ty + im[y1, x1] * tx * ty)
            out[ok] = c
        return out


def svg_png(doc):
    """An SVG document -> the path of its PNG, drawn by Godot once and kept by what is in it."""
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, hashlib.sha1(doc.encode()).hexdigest()[:20] + '.png').replace('\\', '/')
    if not os.path.exists(f):
        svg_pngs([doc])
    return f


def svg_pngs(docs):
    """Many SVG documents drawn in one Godot run (each is kept by what is in it). Returns their paths."""
    os.makedirs(CACHE, exist_ok=True)
    out, todo = [], {}
    for d in docs:
        f = os.path.join(CACHE, hashlib.sha1(d.encode()).hexdigest()[:20] + '.png').replace('\\', '/')
        out.append(f)
        if not os.path.exists(f):
            todo[f] = d
    if todo:
        tmp = tempfile.mkdtemp(prefix='kit-').replace('\\', '/')
        lines = []
        for i, (f, d) in enumerate(todo.items()):
            with open(f'{tmp}/{i}.svg', 'w') as fh:
                fh.write(d)
            lines.append(f'{tmp}/{i}.svg|{tmp}/{i}.png')
        with open(tmp + '/list.txt', 'w') as fh:
            fh.write('\n'.join(lines) + '\n')
        # --log-file: a run without it rotates the installed app's own logs away
        subprocess.run([GODOT, '--headless', '--log-file', tmp + '/log.txt', '-s', HERE + '/render.gd', '--',
                        tmp + '/list.txt', '1.0'], check=True, capture_output=True)
        for i, f in enumerate(todo):
            try:
                os.replace(f'{tmp}/{i}.png', f)
            except OSError:
                if not os.path.exists(f):
                    raise
        shutil.rmtree(tmp, ignore_errors=True)
    return out


# --- drawing a frame -----------------------------------------------------------------------------------
def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32) / 255.0


def _shift(a, dx, dy, fill):
    out = np.full_like(a, fill)
    h, w = a.shape[:2]
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = a[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return out


def _disc(r):
    r = max(1, int(round(r)))
    return [(dx, dy) for dy in range(-r, r + 1) for dx in range(-r, r + 1) if dx * dx + dy * dy <= r * r + r * 0.5]


def _grow(mask, r):
    out = mask.copy()
    for dx, dy in _disc(r):
        if dx or dy:
            out |= _shift(mask, dx, dy, False)
    return out


def _cover(q, px, W, H, grow):
    """Where a prepared solid can be seen: (pixel ys, xs, the depth at which a ray there first meets it grown
    by `grow` units). Exact for an ellipsoid; a cone is taken as balls along its axis."""
    if q['kind'] == 'ell':
        balls = None
    else:
        a, b, ra, rb = q['a'], q['b'], q['ra'], q['rb']
        n = max(2, int(np.linalg.norm(b - a) / max(1.0, min(ra, rb) * 0.35)) + 1)
        u = np.linspace(0, 1, n)
        balls = (a[None] + (b - a)[None] * u[:, None], ra + (rb - ra) * u)
    lo, hi = q['lo'] - grow, q['hi'] + grow
    x0 = int(max(0, math.floor(lo[0] * px + W / 2)))
    x1 = int(min(W, math.ceil(hi[0] * px + W / 2)))
    y0 = int(max(0, math.floor(-hi[1] * px + H / 2)))
    y1 = int(min(H, math.ceil(-lo[1] * px + H / 2)))
    if x0 >= x1 or y0 >= y1:
        return None
    yy, xx = np.mgrid[y0:y1, x0:x1]
    X = (xx + 0.5 - W / 2) / px
    Y = -(yy + 0.5 - H / 2) / px
    if balls is None:
        r = q['r'] + grow
        m = q['M'][2, :] / r                   # a step along z in its own terms
        base = (np.stack([X - q['c'][0], Y - q['c'][1], np.zeros_like(X)], -1) @ q['M']) / r
        A = m @ m
        B = base @ m
        C = (base ** 2).sum(-1) - 1
        disc = B * B - A * C
        ok = disc >= 0
        z = np.where(ok, q['c'][2] + (-B + np.sqrt(np.maximum(disc, 0))) / A, -1e9)
    else:
        z = np.full(X.shape, -1e9)
        for c, r in zip(*balls):
            r = r + grow
            d2 = r * r - (X - c[0]) ** 2 - (Y - c[1]) ** 2
            z = np.where(d2 >= 0, np.maximum(z, c[2] + np.sqrt(np.maximum(d2, 0))), z)
        ok = z > -1e8
    return yy[ok], xx[ok], z[ok]


class Geometry:
    """A frame traced once (where each pixel meets the critter, which solid, which way it faces), so each
    colour version is only painted again."""


def trace(model, cam, ss=SS, stats=None):
    """Where every pixel of the picture (ss times larger) meets the model: a Geometry for paint()."""
    px = cam.px * ss
    W, H = cam.w * ss, cam.h * ss
    Q = [_prep(s, cam) for s in model.solids]
    order = []
    for s in model.solids:
        if s.group not in order:
            order.append(s.group)
    gi = {g: i for i, g in enumerate(order)}
    sg = np.array([gi[s.group] for s in model.solids])
    blend = np.array([model.blend.get(g, 0.0) for g in order])
    ns = len(Q)

    # where each ray starts (in front of the nearest solid it can meet), and which solids can matter to it
    zstart = np.full((H, W), -1e9)
    near = np.zeros((H, W, ns), dtype=bool)
    for j, q in enumerate(Q):
        k = blend[sg[j]]
        c = _cover(q, px, W, H, k * 0.3 + 0.6)
        if c is None:
            continue
        yy, xx, z = c
        np.maximum.at(zstart, (yy, xx), z)
        c = _cover(q, px, W, H, k + 1.0) if k > 0 else c
        near[c[0], c[1], j] = True
    iy, ix = np.nonzero(zstart > -1e8)
    NEAR = near[iy, ix]
    del near
    X = ((ix + 0.5 - W / 2) / px).astype(np.float32)
    Y = (-(iy + 0.5 - H / 2) / px).astype(np.float32)
    Z = zstart[iy, ix].astype(np.float32)
    zmin = min(q['lo'][2] for q in Q) - 2.0
    eps = 0.45 / px
    if stats is not None:
        stats['rays'] = len(X)

    def field(P, nm):
        """Distance per group, (n, groups), each solid measured only where it can matter (nm: (n, solids))."""
        G = np.full((len(P), len(order)), 1e9, dtype=np.float32)
        for j in range(ns):
            sel = np.nonzero(nm[:, j])[0]
            if not len(sel):
                continue
            g = sg[j]
            G[sel, g] = _smin(G[sel, g], _dist(Q[j], P[sel]), blend[g])
        return G

    # march every ray into the field
    hit = np.zeros(len(X), dtype=bool)
    alive = np.arange(len(X))
    for it in range(48):
        if not len(alive):
            break
        if stats is not None:
            stats['steps'] = stats.get('steps', 0) + len(alive)
        P = np.stack([X[alive], Y[alive], Z[alive]], 1)
        d = field(P, NEAR[alive]).min(1)
        Z[alive] -= d * 0.9
        done = d < eps
        hit[alive[done]] = True
        alive = alive[~done & (Z[alive] > zmin)]
    got = np.nonzero(hit)[0]
    P = np.stack([X[got], Y[got], Z[got]], 1)
    nm = NEAR[got]
    G = field(P, nm)
    grp = np.zeros(len(X), dtype=np.int32)
    grp[got] = G.argmin(1)
    ar = np.arange(len(got))
    nn = np.zeros((len(got), 3))
    for t4 in TETRA:                           # the slope of the field, from four points round each hit
        nn += np.outer(field(P + (t4 * 0.4).astype(np.float32), nm)[ar, grp[got]], t4)
    nrm = np.zeros((len(X), 3))
    nrm[got] = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
    # the solid that owns each point: the nearest of its group
    own = np.full(len(X), -1)
    best = np.full(len(X), 1e9)
    P = np.stack([X, Y, Z], 1)
    for j, q in enumerate(Q):
        m = hit & (grp == sg[j]) & NEAR[:, j]
        if not m.any():
            continue
        d = np.full(len(X), 1e9)
        d[m] = _dist(q, P[m])
        better = d < best
        own[better], best[better] = j, d[better]
    G_ = Geometry()
    G_.cam, G_.ss, G_.W, G_.H, G_.Q, G_.order, G_.sg = cam, ss, W, H, Q, order, sg
    G_.iy, G_.ix, G_.P, G_.grp, G_.own, G_.nrm = iy[hit], ix[hit], P[hit], grp[hit], own[hit], nrm[hit]
    G_.model = model
    return G_


def paint(geo, palette, shade=SHADE, line=LINE, paints=None, faces=None, stats=None):
    """A traced frame in a palette: the RGBA picture at the camera's size. paints: solid name -> a paint to use
    instead of the model's own (a version with its own markings). faces: fn(face name, expr) -> FaceTex, the
    version's face for what this frame shows."""
    cam, ss, W, H, model = geo.cam, geo.ss, geo.W, geo.H, geo.model
    px = cam.px * ss
    P, own, nrm = geo.P, geo.own, geo.nrm
    Pm = P @ cam.R + cam.at                    # back in the model's space, for paint
    col = np.zeros((len(P), 3), dtype=np.float32)
    cache = {}
    for j, (q, s) in enumerate(zip(geo.Q, model.solids)):
        m = own == j
        if not m.any():
            continue
        L = _local(q, P[m])
        pf = (paints or {}).get(s.name, s.paint)
        nm = pf(Pm[m], L) if callable(pf) else np.full(int(m.sum()), pf, dtype=object)
        c = np.zeros((int(m.sum()), 3), dtype=np.float32)
        for name in set(nm):
            if name not in cache:
                cache[name] = rgb(palette[name])
            c[nm == name] = cache[name]
        if s.face is not None:
            f = s.face.sample(L)
            c = c * (1 - f[:, 3:]) + f[:, :3] * f[:, 3:]
        col[m] = c
    for name, group, c0, M0, r0, expr, tex in model.faces:
        tex = faces(name, expr) if faces is not None else tex
        m = geo.grp == geo.order.index(group) if group in geo.order else None
        if tex is None or m is None or not m.any():
            continue
        f = tex.sample(((Pm[m] - c0) @ M0) / r0)
        col[m] = col[m] * (1 - f[:, 3:]) + f[:, :3] * f[:, 3:]

    # light: a soft two-tone cartoon shade, towards a warm dusk rather than grey
    lam = nrm @ LIGHT                          # the light comes from over the viewer's left shoulder, whichever way the camera turns
    dark = np.clip((SHADE_AT - lam) * 6 + 0.5, 0, 1) * shade
    tint = np.array([0.78, 0.70, 0.86], dtype=np.float32)
    col = col * (1 - dark[:, None] * (1 - tint))

    rgbim = np.zeros((H, W, 3), dtype=np.float32)
    mask = np.zeros((H, W), dtype=bool)
    gim = np.full((H, W), -1, dtype=np.int32)
    zim = np.full((H, W), -1e9, dtype=np.float32)
    rgbim[geo.iy, geo.ix] = col
    mask[geo.iy, geo.ix] = True
    gim[geo.iy, geo.ix] = geo.grp
    zim[geo.iy, geo.ix] = P[:, 2]
    inkable = np.array([any(s.ink for s in model.solids if s.group == g) for g in geo.order])

    # ink: round the outside, between groups, and on folds. Centred on each edge, LINE units wide.
    half = line * 0.5 * px
    ink = _grow(mask, half) & ~mask
    ink |= mask & _grow(~mask, half)
    r = max(1, int(round(half)))
    edge = np.zeros_like(mask)
    for k in range(16):
        a = k * math.pi / 8
        for rr in (r, max(1, r // 2)):
            dx, dy = int(round(rr * math.cos(a))), int(round(rr * math.sin(a)))
            g2, z2 = _shift(gim, dx, dy, -1), _shift(zim, dx, dy, -1e9)
            other = (g2 >= 0) & mask
            edge |= other & (g2 != gim)
            edge |= other & (g2 == gim) & (z2 > zim + FOLD)
    ok = inkable[np.maximum(gim, 0)] & mask
    edge &= ok
    ink |= edge
    rgbim[ink] = rgb(palette.get('ol', OL))
    alpha = (mask | ink).astype(np.float32)

    for pts, width, colour, a, front in model.strokes:
        if front is not None and (cam.R @ unit(front[1]))[2] < 0.05:
            continue
        S = cam.screen(pts) * ss
        _line(rgbim, alpha, S[:, :2], width * px / 2, rgb(palette.get(colour, colour) if not colour.startswith('#') else colour), a)

    pre = np.concatenate([rgbim * alpha[..., None], alpha[..., None]], 2)
    q = pre.reshape(cam.h, ss, cam.w, ss, 4).mean((1, 3))
    al = q[..., 3:4]
    out = np.where(al > 0, q[..., :3] / np.maximum(al, 1e-6), 0)
    if stats is not None:
        stats['area'] = {g: int((gim == i).sum()) / (ss * ss) for i, g in enumerate(geo.order)}
    return Image.fromarray((np.concatenate([np.clip(out, 0, 1), al], 2) * 255).round().astype(np.uint8), 'RGBA')


def draw(model, cam, palette, shade=SHADE, line=LINE, ss=SS, stats=None, paints=None, faces=None):
    """One frame: (RGBA picture, its record). palette: colour name -> '#rrggbb' (and 'ol' for the ink)."""
    geo = trace(model, cam, ss, stats)
    return paint(geo, palette, shade, line, paints, faces, stats), record(model, cam)


def _line(rgbim, alpha, pts, hw, colour, a):
    """A round-ended polyline, half-width hw pixels, painted into the picture."""
    H, W = alpha.shape
    for p0, p1 in zip(pts[:-1], pts[1:]):
        x0, y0 = int(max(0, min(p0[0], p1[0]) - hw - 2)), int(max(0, min(p0[1], p1[1]) - hw - 2))
        x1, y1 = int(min(W, max(p0[0], p1[0]) + hw + 2)), int(min(H, max(p0[1], p1[1]) + hw + 2))
        if x0 >= x1 or y0 >= y1:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5
        d = p1 - p0
        t = np.clip(((xx - p0[0]) * d[0] + (yy - p0[1]) * d[1]) / max(d @ d, 1e-9), 0, 1)
        dist = np.hypot(xx - p0[0] - t * d[0], yy - p0[1] - t * d[1])
        m = np.clip(hw + 0.5 - dist, 0, 1) * a
        sl = (slice(y0, y1), slice(x0, x1))
        rgbim[sl] = rgbim[sl] * (1 - m[..., None]) + colour * m[..., None]
        alpha[sl] = np.maximum(alpha[sl], m)


# --- the frame record --------------------------------------------------------------------------------
def _volume(s):
    if s.kind == 'ell':
        r = s.k['r']
        return 4 / 3 * math.pi * r[0] * r[1] * r[2]
    h = float(np.linalg.norm(s.k['b'] - s.k['a']))
    ra, rb = s.k['ra'], s.k['rb']
    return s.k['flat'] * (math.pi * h * (ra * ra + ra * rb + rb * rb) / 3 + 2 / 3 * math.pi * (ra ** 3 + rb ** 3) / 2)


def record(model, cam):
    """What clothes, pairs and click bounds hang off. Screen places are in units from the feet point, y down,
    and a depth (bigger is nearer), as [x, y, depth]: the game's frame units. 'world' keeps the model's own
    places for the checks."""
    base = cam.screen(model.root)[0]

    def at(p):
        s = cam.screen(p)[0]
        return [round((s[0] - base[0]) / cam.px, 2), round((s[1] - base[1]) / cam.px, 2), round(s[2] / cam.px, 2)]

    def wl(p):
        return [round(float(v), 2) for v in p]

    rec = {'points': {k: at(p) for k, p in model.points.items()}}
    if model.head:
        h = model.head
        M = cam.R @ np.asarray(h['axes'])             # head axes in camera space
        fwd, up = M[:, 2], M[:, 1]
        rec['head'] = dict(at=at(h['at']), r=round(float(h['r']), 2),
                           yaw=round(math.degrees(math.atan2(fwd[0], fwd[2])), 1),
                           pitch=round(math.degrees(math.asin(clamp(-fwd[1], -1, 1))), 1),
                           tilt=round(math.degrees(math.atan2(up[0], up[1])), 1))
    if model.body is not None:
        rec['body'] = at(model.body)
    rec['contacts'] = {k: dict(at=at(p), down=d) for k, (p, d) in model.contacts.items()}
    vol = {}
    for s in model.solids:
        vol[s.group] = vol.get(s.group, 0.0) + _volume(s)
    rec['world'] = dict(root=wl(model.root), points={k: wl(p) for k, p in model.points.items()},
                        contacts={k: wl(p) for k, (p, d) in model.contacts.items()},
                        bones={k: [wl(a), wl(b)] for k, (a, b) in model.bones.items()},
                        volume={g: round(v) for g, v in vol.items()})
    return rec


# --- clips and joins ------------------------------------------------------------------------------------
def frame_times(n, loop):
    """n frames over 0..1: a loop leaves out its end (it is the start again); a one-shot keeps both ends."""
    return [i / n for i in range(n)] if loop else [i / (n - 1) for i in range(n)]


def blend(a, b, u):
    """Two poses mixed: numbers and lists of numbers in between, anything else a's until halfway."""
    if isinstance(a, dict):
        return {k: blend(a[k], b.get(k, a[k]), u) if k in b else a[k] for k in a}
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return a + (b - a) * u
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)) and len(a) == len(b):
        out = [blend(x, y, u) for x, y in zip(a, b)]
        return tuple(out) if isinstance(a, tuple) else out
    if a is None or b is None:
        return a if u < 0.5 else b
    return a if u < 0.5 else b


def follow(seq, lag=0.35, give=0.12, loop=False):
    """Follow-through for a run of numbers (or equal-length lists), one a frame: each frame moves towards the
    target by (1 - lag) and keeps `give` of its own speed, so a tail or an ear trails and overshoots a little.
    A loop is run three times and the last kept, so it meets itself."""
    x = np.asarray(seq, dtype=np.float64)
    n = len(x)
    reps = 3 if loop else 1
    y, v = x[0].copy(), np.zeros_like(x[0])
    out = []
    for r in range(reps):
        for i in range(n):
            nv = (x[i] - y) * (1 - lag) + v * give
            y = y + nv
            v = nv
            if r == reps - 1:
                out.append(y.copy())
    return [o.tolist() if np.ndim(o) else float(o) for o in out]


# --- drawing many frames at once ------------------------------------------------------------------------
def shoot(job):
    """One frame of one clip, every version: job = (species module, pose, camera dict, versions, ss). Versions
    that share a shape (the module's shape_of(version), default all one) are traced once and painted each."""
    import importlib
    mod, pose, camd, versions, ss = job
    M = importlib.import_module(mod)
    cam = Camera(**camd)
    shape_of = getattr(M, 'shape_of', lambda v: 'base')
    out, recs, st = {}, {}, {}
    for key in dict.fromkeys(shape_of(v) for v in versions):
        vs = [v for v in versions if shape_of(v) == key]
        model = M.build(pose, vs[0])
        geo = trace(model, cam, ss)
        for v in vs:
            st = {}
            out[v] = paint(geo, M.palette(v), faces=M.faces_for(v), stats=st)
        recs[key] = record(model, cam)
        recs[key]['area'] = st.get('area', {})
    return out, recs


def shoot_all(mod, poses, cam, versions=('common',), ss=SS, workers=2):
    """Every pose, in every version: ([{version: picture}], [{shape: record}]). workers: processes at once
    (two on the developer's PC, three on the render host; each takes about 300 MB)."""
    camd = dict(yaw=cam.yaw, pitch=cam.pitch, px=cam.px, w=cam.w, h=cam.h, at=tuple(cam.at))
    jobs = [(mod, p, camd, tuple(versions), ss) for p in poses]
    if workers <= 1 or len(jobs) == 1:
        got = [shoot(j) for j in jobs]
    else:
        from concurrent.futures import ProcessPoolExecutor
        for v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
            os.environ.setdefault(v, '1')
        with ProcessPoolExecutor(workers) as ex:
            got = list(ex.map(shoot, jobs))
    return [g[0] for g in got], [g[1] for g in got]


def save_frames(ims, recs, folder, meta=None):
    """Frames as numbered PNGs per version and the clip's record as record.json, under folder (keep it in a
    frames/ folder: frames are never committed)."""
    os.makedirs(folder, exist_ok=True)
    for i, d in enumerate(ims):
        for v, im in d.items():
            os.makedirs(os.path.join(folder, v), exist_ok=True)
            im.save(os.path.join(folder, v, f'f{i:03d}.png'))
    with open(os.path.join(folder, 'record.json'), 'w', newline='\n') as fh:
        json.dump(dict(meta or {}, frames=recs), fh, separators=(',', ':'))


# --- pictures to look at ---------------------------------------------------------------------------------
def _font(size):
    from PIL import ImageFont
    for f in ('arial.ttf', 'DejaVuSans.ttf', 'LiberationSans-Regular.ttf'):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def sheet(ims, cols=8, scale=1.0, numbers=True, title=None, bg=BOARD, pad=6):
    """A numbered contact sheet. scale resizes each frame (frames drawn at px = 1 are 2.4 times real size)."""
    ims = [im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS) if scale != 1 else im
           for im in ims]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    top = 28 if title else 0
    s = Image.new('RGBA', (cols * (w + pad) + pad, rows * (h + pad) + pad + top), bg)
    d = ImageDraw.Draw(s)
    if title:
        d.text((pad + 2, 6), title, fill=(236, 226, 244, 255), font=_font(16))
    f = _font(13)
    for i, im in enumerate(ims):
        x, y = pad + (i % cols) * (w + pad), top + pad + (i // cols) * (h + pad)
        d.rectangle([x, y, x + w - 1, y + h - 1], fill=tuple(min(255, c + 8) for c in bg[:3]) + (255,))
        s.alpha_composite(im, (x, y))
        if numbers:
            d.text((x + 4, y + 2), str(i), fill=(200, 190, 215, 255), font=f)
    return s


def real(im, px):
    """A frame drawn at px pixels a unit, at the game's real size."""
    k = REAL / px
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


def strip(ims, px, gap=4, bg=BOARD):
    """The frames at real size in a row: is it readable at 88 px?"""
    rs = [real(im, px) for im in ims]
    s = Image.new('RGBA', (sum(r.width + gap for r in rs) + gap, rs[0].height + 2 * gap), bg)
    x = gap
    for r in rs:
        s.alpha_composite(r, (x, gap))
        x += r.width + gap
    return s


def onion(ims, every=1, bg=BOARD, last=None):
    """Every `every`-th frame laid over the others, older ones fainter: the arcs a move makes."""
    pick = ims[::every] if last is None else ims[::every][-last:]
    s = Image.new('RGBA', pick[0].size, bg)
    n = len(pick)
    for i, im in enumerate(pick):
        a = np.asarray(im, dtype=np.float32).copy()
        k = 0.18 + 0.82 * ((i + 1) / n) ** 2
        if i < n - 1:
            a[..., :3] = a[..., :3] * 0.6 + np.array([150, 140, 220]) * 0.4
        a[..., 3] *= k
        s.alpha_composite(Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA'))
    return s


def film(ims, path, fps=12, scale=1.0, bg=BOARD, hold=0):
    """A film of the frames on the board colour: mp4 if ffmpeg is here, else a GIF. hold: frames to stay on
    the last one. Keep films in a film/ folder: they are never committed."""
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    fr = []
    for im in list(ims) + [ims[-1]] * hold:
        b = Image.new('RGBA', im.size, bg)
        b.alpha_composite(im)
        if scale != 1:
            b = b.resize((round(b.width * scale) // 2 * 2, round(b.height * scale) // 2 * 2), Image.LANCZOS)
        fr.append(b.convert('RGB'))
    if shutil.which('ffmpeg') and path.endswith('.mp4'):
        tmp = tempfile.mkdtemp(prefix='kit-film-')
        w, h = fr[0].width // 2 * 2, fr[0].height // 2 * 2
        for i, f in enumerate(fr):
            f.crop((0, 0, w, h)).save(f'{tmp}/{i:05d}.png')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', f'{tmp}/%05d.png',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', path], check=True)
        shutil.rmtree(tmp, ignore_errors=True)
    else:
        path = path[:-4] + '.gif' if path.endswith('.mp4') else path
        fr[0].save(path, save_all=True, append_images=fr[1:], duration=round(1000 / fps), loop=0)
    return path


def beside(pairs, labels=None, bg=BOARD, pad=10):
    """Pictures side by side in rows: [(old, new), ...] with a label over each column."""
    rows = [[p for p in r] for r in pairs]
    cw = [max(r[i].width for r in rows) for i in range(len(rows[0]))]
    rh = [max(p.height for p in r) for r in rows]
    top = 26 if labels else 0
    s = Image.new('RGBA', (sum(cw) + pad * (len(cw) + 1), sum(rh) + pad * (len(rh) + 1) + top), bg)
    d = ImageDraw.Draw(s)
    f = _font(15)
    x = pad
    for i, w in enumerate(cw):
        if labels:
            d.text((x + 2, 6), labels[i], fill=(236, 226, 244, 255), font=f)
        y = top + pad
        for r, h in zip(rows, rh):
            s.alpha_composite(r[i], (x + (w - r[i].width) // 2, y + (h - r[i].height) // 2))
            y += h + pad
        x += w + pad
    return s


# --- the measuring checks (plan section 6, step 2) ----------------------------------------------------------
def _angle(u, v):
    u, v = unit(u), unit(v)
    return math.degrees(math.acos(clamp(float(u @ v), -1, 1)))


def check_slide(recs, tol=1.5):
    """Planted feet don't slide: a contact down in two frames running stays put in the world (units)."""
    bad = []
    for i in range(1, len(recs)):
        a, b = recs[i - 1], recs[i]
        for k, c in b['contacts'].items():
            if c['down'] and a['contacts'].get(k, {}).get('down'):
                d = float(np.linalg.norm(v3(b['world']['contacts'][k]) - v3(a['world']['contacts'][k])))
                if d > tol:
                    bad.append(f'{k} slides {d:.1f} units, frames {i - 1}-{i}')
    return bad


def check_volume(recs, tol=0.06):
    """Volumes keep their size: each group's solid volume changes by less than tol between frames."""
    bad = []
    for i in range(1, len(recs)):
        a, b = recs[i - 1]['world']['volume'], recs[i]['world']['volume']
        for g in b:
            if g in a and a[g] > 0 and abs(b[g] / a[g] - 1) > tol:
                bad.append(f'{g} volume {100 * (b[g] / a[g] - 1):+.0f}%, frames {i - 1}-{i}')
    return bad


def check_area(recs, tol=0.12, groups=('all', 'head')):
    """Areas don't swell or shrink: the drawn area of the whole critter and of the named groups changes by
    less than tol between frames. Legs pass behind each other, so they are left to check_volume; a turn
    changes areas honestly, so read these with the film."""
    bad = []
    for i in range(1, len(recs)):
        a, b = recs[i - 1].get('area', {}), recs[i].get('area', {})
        a, b = dict(a, all=sum(a.values())), dict(b, all=sum(b.values()))
        for g in groups:
            if g not in b:
                continue
            if a.get(g, 0) > 200 and abs(b[g] / a[g] - 1) > tol:
                bad.append(f'{g} area {100 * (b[g] / a[g] - 1):+.0f}%, frames {i - 1}-{i}')
    return bad


def check_bends(recs, most=30.0, loop=False):
    """No joint turns more than `most` degrees between frames (each bone's direction, in the world)."""
    bad = []
    n = len(recs)
    for i in range(1, n + (1 if loop else 0)):
        a, b = recs[i - 1]['world']['bones'], recs[i % n]['world']['bones']
        for k in b:
            if k in a:
                ang = _angle(v3(b[k][1]) - v3(b[k][0]), v3(a[k][1]) - v3(a[k][0]))
                if ang > most:
                    bad.append(f'{k} turns {ang:.0f} deg, frames {i - 1}-{i % n}')
    return bad


def _step(a, b):
    """The largest move of any named point between two records, units (the root's own travel taken out)."""
    ra, rb = v3(a['world']['root']), v3(b['world']['root'])
    return max(float(np.linalg.norm((v3(b['world']['points'][k]) - rb) - (v3(a['world']['points'][k]) - ra)))
               for k in b['world']['points'] if k in a['world']['points'])


def check_loop(recs, k=2.0):
    """A loop's last frame meets its first: the step from last to first is no bigger than k times the
    clip's usual step."""
    steps = [_step(recs[i - 1], recs[i]) for i in range(1, len(recs))]
    wrap = _step(recs[-1], recs[0])
    usual = float(np.median(steps)) if steps else 0.0
    return [] if wrap <= max(k * usual, 1.0) else [f'loop pops: last to first moves {wrap:.1f}, usual step {usual:.1f}']


def check_join(end, start, tol=2.0, what='join'):
    """A join's end matches the clip it joins: the two records' named points within tol units."""
    d = _step(end, start)
    return [] if d <= tol else [f'{what} does not meet: {d:.1f} units apart']


def report(name, recs, loop=False):
    """Every check on one clip, as lines of text (empty: all pass)."""
    out = check_slide(recs) + check_volume(recs) + check_area(recs) + check_bends(recs, loop=loop)
    if loop:
        out += check_loop(recs)
    return [f'{name}: {x}' for x in out]


if __name__ == '__main__':
    import time
    m = Model()
    m.blend['body'] = 18
    m.ell('head', (0, 150, 10), ypr(), (90, 74, 70), group='head')
    m.ell('chest', (0, 60, 0), ypr(), (55, 50, 45), group='body')
    m.ell('hip', (0, 40, -30), ypr(), (60, 42, 50), group='body')
    m.cone('tail', (40, 20, -60), (90, 80, -50), 14, 9, group='tail', paint='tip')
    pal = {'coat': '#F6C28F', 'tip': '#E89A5B'}
    cam = Camera(yaw=30, px=1.0, w=300, h=260, at=(0, 110, 0))
    st = {}
    t = time.time()
    im, rec = draw(m, cam, pal, stats=st)
    print('drew in %.2fs, %d rays' % (time.time() - t, st['rays']))
    os.makedirs(os.path.join(HERE, 'out', '_kit_test'), exist_ok=True)
    im.save(os.path.join(HERE, 'out', '_kit_test', 'ball.png'))
    print(json.dumps(rec)[:300])
