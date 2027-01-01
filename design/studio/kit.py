"""The movement pass's shared drawing kit: soft solids in, outlined frames in the house style out.

Read design/studio/kit.md for the rules the whole cast keeps. This file is how they are carried out.

WHY THIS TECHNIQUE. A dragon is one tube, so it can be drawn as points on a tube. A cat is soft lumps that run into
each other: chest into haunch, thigh into belly. So a critter here is a list of simple forms (eggs and tapering
limbs), and the picture is of the one soft surface round all of them: a distance field whose forms melt together by
as much as each group allows. That gives, with no drawing by hand:
  - one surface where forms join, and a pen line only where one part really passes in front of another. The line
    thins out and stops as a leg runs up into its haunch, as an illustrator's does, because it is drawn from the
    step in depth;
  - the same volumes from every side;
  - markings that sit on the body and turn with it, because each point knows where it is on the resting animal.
The face is not left to the solid. Eyes, nose, mouth, blush and whiskers are the approved drawing, placed on the head
by rule (Face): the near eye is held back from the edge, the far eye keeps a readable width and then goes, so there is
never a sliver. Everything is numpy; nothing new is installed and nothing here ships with the game.

SPACE. Units are the old rig's SVG units (a sitting kitten is 234 tall; 0.45 screen px each at zoom 1). x right, y UP
from the ground at 0, z towards the viewer. A critter faces +z at yaw 0, +x (right) at yaw 90. Its own frame: X is
screen right when it faces us, Y up, Z forward. The camera looks down CAM_PITCH degrees at everything, always.

USE.
    s = Scene()
    s.group('torso', k=18)
    s.egg('torso', centre, radii, R, rest=(centre0, radii0), part='chest')
    s.group('leg', k=8, into='torso', kin=14, root=hip, reach=30)      # melts into the torso near `root` only
    s.limb('leg', a, b, ra, rb, part='shin')
    s.egg(..., cut=[((0, -1, 0), 9)])                                    # a flat sole: optional
    s.hollow(('shell', 'rim'), centre, radii, R)                         # an egg taken out of them, open where it comes through
    s.gloom = [(('head', 'neck'), mouth, outward, 40, '#3F3A33', 0.6)]   # and these darken towards the back of it
    s.face = Face(...)                                                   # optional
    g = solve(s)                                                         # the slow part, once a pose
    img = colour(g, look, zoom=2)                                        # fast, once a version; RGBA at 1, 2 or 3 x real size
A species file gives model(pose) -> Scene, LOOKS {version: Look} and CLIPS; kit_out.py does the rest.
"""
import math
import os

for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')          # a worker is one process; a thread pool in each only takes memory
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
INK = '#6B4A3A'
EYE = '#2B2330'
F = np.float32

CAM_PITCH = 9.0             # degrees the camera looks down: enough to set far feet a little higher than near ones
QUICK = bool(os.environ.get('KIT_QUICK')) or os.environ.get('KIT_MASTER') == '1.35'     # drafts: a quarter of the pixels


def size(critter_scale):
    """How big this species is on the desktop: `critter_scale` in its script in godot/critters/. A model calls this once.
    PX: pixels a unit at real size; the game keeps its drawings at 0.75 of an SVG unit, then scales them. MASTER: pixels a
    unit while drawing; every output size is this over a whole number."""
    global PX, MASTER
    PX = 0.75 * critter_scale
    MASTER = PX * (3 if QUICK else 6)


size(0.45)
LINE = 3.2                  # the pen, in units, everywhere. All of it lies outside the form it goes round
LIGHT = np.array([0.0, 0.80, 0.60], F)      # from above and in front, never from a side: a mirrored frame is still lit right
SHADE = np.array([0.955, 0.905, 0.895], F)   # what the shaded side of any colour is multiplied by: warmer, not greyer


# --- small sums ----------------------------------------------------------------------------------------------------
def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], F)


def v3(*a):
    return np.array(a[0] if len(a) == 1 else a, dtype=np.float64)


def unit(v):
    v = np.asarray(v, dtype=np.float64)
    return v / max(math.sqrt(v @ v), 1e-9)


def cross(a, b):
    """np.cross for two single vectors, some twenty times faster; a model asks for hundreds a frame."""
    (a0, a1, a2), (b0, b1, b2) = a.tolist(), b.tolist()
    return np.array((a1 * b2 - a2 * b1, a2 * b0 - a0 * b2, a0 * b1 - a1 * b0))


def rot(yaw=0.0, pitch=0.0, roll=0.0):
    """Columns are the part's X, Y, Z in space. Yaw + turns it to screen right, pitch + lifts its nose, roll + tips its
    head to screen right (clockwise as seen from the front)."""
    y, p, r = (math.radians(a) for a in (yaw, pitch, roll))
    cy, sy, cp, sp, cr, sr = math.cos(y), math.sin(y), math.cos(p), math.sin(p), math.cos(r), math.sin(r)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rx = np.array([[1, 0, 0], [0, cp, sp], [0, -sp, cp]])
    Rz = np.array([[cr, sr, 0], [-sr, cr, 0], [0, 0, 1]])
    return Ry @ Rx @ Rz


def aim(y_axis, near=(0, 0, 1)):
    """A rotation whose Y lies along y_axis and whose Z is as near `near` as it can be."""
    u = unit(y_axis)
    n = np.asarray(near, dtype=np.float64)
    z = n - u * (n @ u)
    if z @ z < 1e-8:
        z = cross(u, v3(1.0, 0.3, 0.2))
    z = unit(z)
    return np.array((cross(u, z), u, z)).T


def ease(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0)
    return np.minimum(a, b) - h * h / (4 * k + 1e-6)


def reach_joint(a, c, la, lb, pole):
    """Where the elbow or knee goes between a and c, bones la and lb long, bending towards pole. (joint, end)"""
    a, c = v3(a), v3(c)
    d = c - a
    n = np.linalg.norm(d)
    if n > la + lb - 0.05:
        c = a + d / max(n, 1e-9) * (la + lb - 0.05)
        d, n = c - a, la + lb - 0.05
    n = max(n, abs(la - lb) + 0.05)
    u = unit(d)
    p = np.asarray(pole, dtype=np.float64)
    p = unit(p - u * (p @ u))
    ca = (la * la + n * n - lb * lb) / (2 * la * n)
    return a + u * la * ca + p * la * math.sqrt(max(0.0, 1 - ca * ca)), c


# --- the scene -----------------------------------------------------------------------------------------------------
class Group:
    def __init__(self, name, k, into, kin, root, reach, ink, plain, inner=3.0):
        self.name, self.k, self.into, self.kin, self.reach, self.ink, self.plain, self.inner = name, k, into, kin, reach, ink, plain, inner
        self.root = None if root is None else v3(root)
        self.forms, self.bites = [], []


class Form:
    pass


class Scene:
    def __init__(self):
        self.groups, self.parts = {}, []
        self.gloom = []
        self.face, self.marks, self.record, self.over = None, [], {}, ()     # over: groups also saved on a sheet of their own
        self.over_front = None                                         # and only what of them is nearer than this depth
        self.sheets = []                                               # flat cut-outs laid over the solid (sheet)
        self.spikes, self.line = [], LINE                                    # line: a finer pen, for an animal drawn much smaller than the rest
        self.least = None                                              # nothing lower than this on the screen is drawn: a critter in water
        self.whole = 4                                                  # inner lines shorter than about this fade out; more than 4 holds small steps to it too

    def group(self, name, k=10.0, into=None, kin=0.0, root=None, reach=30.0, ink=True, plain=False, inner=3.0):
        """Forms in one group melt together by k. With `into`, the group also melts into that (earlier) group by kin,
        fading to nothing `reach` from root: so a thigh is part of the belly and its paw is not. plain: no lines inside it,
        only round it (a coat of quills). inner: a step in depth within the group smaller than this gets no line (deep fur,
        whose tufts would each have one)."""
        self.groups[name] = Group(name, k, into, kin, root, reach, ink, plain, inner)

    def _add(self, g, f, part):
        if part not in self.parts:
            self.parts.append(part)
        f.part = self.parts.index(part)
        self.groups[g].forms.append(f)

    def egg(self, g, c, r, R=None, rest=None, part=None, cut=()):
        """rest = (centre, radii) of the same form on the resting animal, for the markings. cut = [(direction, how far, round)]:
        sliced flat across the egg's own `direction`, that far from its centre; what lies beyond is gone. `round` softens the
        edge it leaves by about that many units (none if left out)."""
        self._add(g, self._egg(c, r, R, rest, cut), part or g)

    def hollow(self, groups, c, r, R=None, rest=None, part='inside', cut=()):
        """Take an egg (its cut too) out of these groups, after their own forms have melted together. Where it comes out through
        the surface there is an opening, with the pen round it; its walls are `part`, for a Look to colour."""
        f = self._egg(c, r, R, rest, cut)
        if part not in self.parts:
            self.parts.append(part)
        f.part = self.parts.index(part)
        for g in groups:
            self.groups[g].bites.append(f)

    @staticmethod
    def _egg(c, r, R, rest, cut):
        f = Form()
        f.kind, f.c, f.r, f.R = 'egg', v3(c), v3(r), np.eye(3) if R is None else R
        f.c0, f.r0 = (v3(rest[0]), v3(rest[1])) if rest else (v3(0, 0, 0), f.r)
        f.cut = [(unit(c[0]), float(c[1]), float(c[2]) if len(c) > 2 else 0.0) for c in cut]
        return f

    def limb(self, g, a, b, ra, rb, flat=1.0, near=(0, 0, 1), rest=None, part=None, fluff=None):
        """A round limb from a to b. flat < 1 thins it along `near` (an ear). rest = (start, length): markings read its
        length along rest y from `start`, and round it in x and z. fluff = (depth, period[, depth, period of its puffs]): deep fur, its edge in tufts
        `period` apart along the whole tail (counted from rest's start, so a chain of limbs is one coat)."""
        f = Form()
        a, b = v3(a), v3(b)
        f.kind, f.c, f.L = 'limb', a, max(float(np.linalg.norm(b - a)), 0.01)
        f.R, f.ra, f.rb, f.flat, f.fluff = aim(b - a, near), float(ra), float(rb), float(flat), fluff
        s = min(max((f.ra - f.rb) / f.L, -0.95), 0.95)
        f.tan = s / math.sqrt(1 - s * s)
        f.c0, f.L0 = (v3(rest[0]), float(rest[1])) if rest else (v3(0, 0, 0), f.L)
        self._add(g, f, part or g)


    def spike(self, g, root, tip, width, n, bend=0.0, part='spike'):
        """A flat pointed leaf from root to tip, `width` across at its root, on a surface that faces n there: a quill, a tuft, a
        feather. It hides what is behind it and is outlined with its group. Places at rest are (across, up its length 0..1, 0)."""
        self._spike(g, root, tip, width, n, bend, part, False)

    def fleck(self, g, root, tip, width, n, part='fleck'):
        """The same shape, rounded at both ends, painted on the group's surface: a pale quill lying among the others."""
        self._spike(g, root, tip, width, n, 0.0, part, True)

    def sheet(self, g, outline, z, strokes=(), above=(), part=None, stroke='fleck'):
        """A flat piece of one tone cut out along `outline`, points (across, up) as the viewer sees them, and laid at depth z: a coat of
        quills as one shape. It belongs to group g, hides what is further back than z, and is outlined with the group. above: groups that
        are never under it. strokes = [(middle, way, size 0..1, how much of its length shows)], small pale leaves painted on the group."""
        for q in (part or g, stroke):
            if q not in self.parts:
                self.parts.append(q)
        self.sheets.append((g, np.asarray(outline, float), float(z), list(strokes), tuple(above), part or g, stroke))

    def _spike(self, g, root, tip, width, n, bend, part, flat):
        if part not in self.parts:
            self.parts.append(part)
        self.spikes.append((list(self.groups).index(g), v3(root), v3(tip), float(width) / 2, unit(n), float(bend), self.parts.index(part), flat))


# THE HEAD FIX, 25 December 2026, on unless the environment says KIT_HEADS=old: a head keeps its size as it turns. The old heads are then drawn and
# read in folders of their own (out/<species>-old-heads), so both can be had at once.
OLD_HEADS = os.environ.get('KIT_HEADS') == 'old'


def skull(H, R, size, share=0.5):
    """Where to put a skull and how big: (place, half sizes), for s.egg and Face. A head is wider than it is deep, so it is drawn smaller as it turns to the
    side, and a viewer sees it shrink and swell. This one goes further back the more it is turned sideways, and only behind: the face, the hat and
    a nod are as they were. share: 1 for as big side on as from the front, which leaves a blank half behind the ear; half of that is what two people who were not told chose."""
    H, size = np.asarray(H, float), v3(size)
    w, d = size[0], size[2]
    if OLD_HEADS or w <= d:
        return H, size
    x, y = (camera() @ R)[2, :2]                                            # how far sideways, and up or down, it is turned from us
    e = 0.003                                                               # facing us exactly it has no side to turn to: as it was
    back = v3(0, 0, share * (w * d * math.sqrt((x * x + y * y + e) / (d * d * x * x + w * w * (y * y + e))) - d))
    return H - R @ back, size + back


def camera():
    p = math.radians(CAM_PITCH)
    return np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])


# --- the field, along rays ------------------------------------------------------------------------------------------
class Rays:
    """Some forms and some rays (all straight into the screen). Along a ray everything about a form is a quadratic in z,
    worked out once; asking for the distance at a depth is then a few sums."""

    def __init__(self, groups, x, y):
        self.g, self.x, self.y = [], x, y
        for g in groups:
            fs = []
            for f in g.vis + g.bitten:
                q = [f.W[i, 0] * x + f.W[i, 1] * y - f.Wc[i] for i in range(3)]
                if f.kind == 'egg':
                    B, i2 = f.W[:, 2], f.ir
                    fs.append((f, (sum(a * a for a in q), 2 * sum(a * b for a, b in zip(q, B)), F(sum(b * b for b in B)),
                                   sum((a * i) ** 2 for a, i in zip(q, i2)), 2 * sum(a * b * i * i for a, b, i in zip(q, B, i2)),
                                   F(sum((b * i) ** 2 for b, i in zip(B, i2))),
                                   [(sum(F(m) * a for m, a in zip(n * f.r, q)) - F(d), F((n * f.r) @ B), F(k)) for n, d, k in f.cut])))
                else:
                    B = f.W[:, 2]
                    fs.append((f, (q[1], B[1], q[0] * q[0] + q[2] * q[2], 2 * (q[0] * B[0] + q[2] * B[2]), F(B[0] ** 2 + B[2] ** 2),
                                   q[0], F(B[0]), q[2], F(B[2]))))
            rt = None
            if g.into and g.kin > 0:
                a, b = x - F(g.croot[0]), y - F(g.croot[1])
                rt = (a * a + b * b, F(g.croot[2]))
            self.g.append((g, fs[:len(g.vis)], rt, fs[len(g.vis):]))

    @staticmethod
    def one(f, c, z):
        if f.kind == 'egg':
            k0 = np.sqrt(np.maximum(c[0] + z * (c[1] + z * c[2]), 1e-9))
            k1 = np.sqrt(np.maximum(c[3] + z * (c[4] + z * c[5]), 1e-12))
            d = k0 * (k0 - 1) / k1
            for a, b, k in c[6]:
                d = -smin(-d, -(a + z * b), k)
            return d
        y = c[0] + z * c[1]
        rad = np.sqrt(np.maximum(c[2] + z * (c[3] + z * c[4]), 0))
        t = np.clip((y - rad * f.ftan) * f.iL, 0, 1)
        q = y - t * f.fL
        d = np.sqrt(rad * rad + q * q) - (f.fra + f.fdr * t)
        if f.fluff:                                                    # tufts: rounded lobes along it, half a step on at the front; none end-on, where they would be rings
            u, v = c[5] + z * c[6], c[7] + z * c[8]
            y, w = F(f.c0[1]) + y * F(f.L0 / f.L), v * v / np.maximum(u * u + v * v, 1e-3)
            deep = 1 - f.RR[2, 1] ** 2
            s = np.sin((y / F(f.fluff[1]) + F(0.5) * w) * F(math.pi))
            if len(f.fluff) > 2:                                       # and swelling into puffs: small round tufts on bigger ones
                deep = 1 - f.RR[2, 1] ** 4                             # still ragged where it bends round towards us
                q = np.sin((y / F(f.fluff[3]) + F(0.5) * w) * F(math.pi))
                d = d - F(f.fluff[0] * deep) * ((s * s + F(0.01)) ** F(0.5) - F(0.6)) - F(f.fluff[2] * deep) * ((q * q + F(0.01)) ** F(0.5) - F(0.6))
            else:
                d = d - F(f.fluff[0] * deep) * ((s * s + F(0.004)) ** F(0.30) - F(0.65))
        return d * f.fflat

    def at(self, z, full=False):
        """The distance at depth z on every ray. full: also (group index, each form's own distance)."""
        best, dg, who, rows = None, {}, None, []
        self.walls = []                                                # after a full look: (hollow, group index, which rays end on it)
        for i, (g, fs, rt, bites) in enumerate(self.g):
            d = None
            for f, c in fs:
                e = self.one(f, c, z)
                if full:
                    rows.append((f, i, e))
                d = e if d is None else smin(d, e, F(g.k))
            if d is None:
                continue
            own = d
            if rt is not None and g.into in dg:
                q = np.sqrt(rt[0] + (z - rt[1]) ** 2)
                d = smin(d, dg[g.into], F(g.kin) * ease(1.35 - q / F(g.reach)) + F(1e-3))
            for f, c in bites:
                e = -self.one(f, c, z)
                if full:
                    self.walls.append((f, i, e > d))
                own, d = np.maximum(own, e), np.maximum(d, e)
            dg[g.name] = own
            if best is None:
                best = d
                if full:
                    who, bo = np.full(z.shape, i, np.int8), own
            else:
                if full:
                    m = own < bo
                    who[m], bo = i, np.minimum(own, bo)
                best = np.minimum(best, d)
        return (best, who, rows) if full else best


def _prepare(s):
    C = camera()
    for g in s.groups.values():
        if g.root is not None:
            g.croot = (C @ g.root).astype(F)
        for f in g.forms + g.bites:
            f.cc, RR = C @ f.c, C @ f.R
            f.RR = RR
            if f.kind == 'egg':
                f.W = ((RR / f.r).T).astype(F)
                f.ir = (1 / f.r).astype(F)
                e = np.sqrt(((RR * f.r) ** 2).sum(1))
                f.lo, f.hi = f.cc - e, f.cc + e
            else:
                f.W = (RR / np.array([1, 1, f.flat])).T.astype(F)
                b, m = f.cc + RR[:, 1] * f.L, 0.4 * (f.fluff[0] + (f.fluff[2] if len(f.fluff) > 2 else 0)) if f.fluff else 0.0
                f.lo = np.minimum(f.cc - f.ra, b - f.rb) - m
                f.hi = np.maximum(f.cc + f.ra, b + f.rb) + m
                f.ftan, f.iL, f.fL, f.fra, f.fdr, f.fflat = (F(v) for v in (f.tan, 1 / f.L, f.L, f.ra, f.rb - f.ra, min(1.0, f.flat)))
            f.Wc = (f.W.astype(np.float64) @ f.cc).astype(F)
    return C


def _near(groups, x0, y0, x1, y1):
    """The groups with only the forms that can matter inside a box on the screen."""
    out = []
    for g in groups:
        pad = max(g.k, g.kin) * 0.6 + 2.0
        vis = [f for f in g.forms if f.lo[0] - pad < x1 and f.hi[0] + pad > x0 and f.lo[1] - pad < y1 and f.hi[1] + pad > y0]
        h = Group.__new__(Group)
        h.__dict__.update(g.__dict__)
        h.vis = vis
        h.bitten = [f for f in g.bites if f.lo[0] < x1 and f.hi[0] > x0 and f.lo[1] < y1 and f.hi[1] > y0] if vis else []
        out.append(h)
    return out


def _march(R, z, lo, most, eps):
    """Walk each ray in to the surface: first by the distance itself, then by how fast the distance is really falling,
    which finishes in three or four looks where the plain walk takes twenty."""
    d = R.at(z)
    s = np.full_like(d, F(1.05))
    for _ in range(most):
        go = (np.abs(d) > eps) & (z > lo)
        if not go.any():
            break
        step = np.where(go, d * s, 0)
        d2 = R.at(z - step)
        fall = (d - d2) / np.where(np.abs(step) > 1e-6, step, 1)
        s = np.where((fall > 0.15) & (d2 < 3), np.clip(1 / np.maximum(fall, 0.15), 1.0, 3.0), F(1.0))   # only close in, and only if it is nearing
        z, d = z - step, d2
    return z, d


def _walk(R_of, x, y, z, lo, eps, first=6):
    """_march, then the few rays that skim an edge finished on their own."""
    z0 = z
    z, d = _march(R_of(x, y), z, lo, first, eps)
    left = np.nonzero((np.abs(d) > eps) & (z > lo))[0]
    if len(left):
        z[left], d[left] = _march(R_of(x[left], y[left]), z[left], lo, 16 if OLD_HEADS else 64, eps)      # a ray that skims the cheek gives up at 16, and leaves a crack
        left = left[(np.abs(d[left]) > eps) & (z[left] > lo)]
        if len(left):                                                  # between deep puffs a ray may hop to and fro over the surface: from the start again, in short steps
            R = R_of(x[left], y[left])
            if any(f.kind != 'egg' and f.fluff and len(f.fluff) > 2 for _, fs, *_ in R.g for f, _ in fs):
                q, e = z0[left], None
                for _ in range(120):
                    e = R.at(q)
                    go = (np.abs(e) > eps) & (q > lo)
                    if not go.any():
                        break
                    q = np.where(go, q - F(0.4) * e, q)
                z[left], d[left] = q, e
    return z, (np.abs(d) < 0.3) & (z > lo)


def _shift(a, dx, dy, fill):
    out = np.full_like(a, fill)
    h, w = a.shape[:2]
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = a[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return out


def _grow3(a):
    b = np.maximum(np.maximum(a, _shift(a, 1, 0, -1e9)), _shift(a, -1, 0, -1e9))
    return np.maximum(np.maximum(b, _shift(b, 0, 1, -1e9)), _shift(b, 0, -1, -1e9))


NONE = F(-1e9)


def _points(gl, xs, ys, start, tile, first):
    """Depth, group, part and place at rest on a grid of rays, each walked in from `start` (NONE: skip it)."""
    h, w = start.shape
    depth, rest = np.full((h, w), NONE, F), np.zeros((h, w, 3), F)
    gid, pid = np.full((h, w), -1, np.int8), np.full((h, w), -1, np.int8)
    for j in range(0, h, tile):
        for i in range(0, w, tile):
            z0 = start[j:j + tile, i:i + tile]
            on = z0 > -1e8
            if not on.any():
                continue
            jj, ii = np.nonzero(on)
            x, y, z = xs[ii + i], ys[jj + j], z0[on]
            gs = _near(gl, x.min(), y.min(), x.max(), y.max())
            if not any(g.vis for g in gs):
                continue
            zlo = F(min(f.lo[2] for g in gs for f in g.vis) - 1)
            z = np.minimum(z, F(max(f.hi[2] + g.k * 0.4 for g in gs for f in g.vis) + 1))
            mk = lambda a, b, gs=gs: Rays(gs, a, b)
            z, ok = _walk(mk, x, y, z, zlo, F(0.08), first)
            if not ok.any():
                continue
            x, y, z = x[ok], y[ok], z[ok]
            R = mk(x, y)
            _, who, rows = R.at(z, True)
            near = np.full(len(z), 1e9, F)                           # the nearest form of the group each point is on
            for f, gi, e in rows:
                near = np.where(who == gi, np.minimum(near, e), near)
            q, tot, part = np.zeros((len(z), 3), F), np.zeros(len(z), F), np.zeros(len(z), np.int8)
            for f, gi, e in rows:                                    # its place at rest: each form's own answer, by nearness
                k = np.nonzero((who == gi) & (e - near < 16))[0]
                if not len(k):
                    continue
                wt = np.exp((near[k] - e[k]) * F(0.45))
                L = np.stack([x[k] - F(f.cc[0]), y[k] - F(f.cc[1]), z[k] - F(f.cc[2])], 1) @ f.RR.astype(F)
                if f.kind == 'egg':
                    L = L * (f.r0 / f.r).astype(F)
                else:
                    L[:, 1] *= F(f.L0 / f.L)
                q[k] += wt[:, None] * (L + f.c0.astype(F))
                tot[k] += wt
                b = e[k] <= near[k]
                part[k[b]] = f.part
            for f, gi, m in R.walls:                                 # the inside of a hollow is a place of its own
                k = np.nonzero(m & (who == gi))[0]
                L = np.stack([x[k] - F(f.cc[0]), y[k] - F(f.cc[1]), z[k] - F(f.cc[2])], 1) @ f.RR.astype(F)
                q[k], tot[k], part[k] = L * (f.r0 / f.r).astype(F) + f.c0.astype(F), 1, f.part
            jj, ii = jj[ok] + j, ii[ok] + i
            depth[jj, ii], gid[jj, ii], pid[jj, ii] = z, who, part
            rest[jj, ii] = q / np.maximum(tot, 1e-9)[:, None]
    return depth, gid, pid, rest


class Solved:
    """A pose worked out: for every master pixel its depth, part, place on the resting animal, light and pen line."""


def solve(s, box=None):
    """box = (left, bottom, right, top) in units to draw; by default all of the critter with room for its line."""
    C = _prepare(s)
    forms = [f for g in s.groups.values() for f in g.forms]
    gl = list(s.groups.values())
    ends = [C @ q for k in s.spikes if not k[7] for q in (k[1], k[2])] + [np.array([*q, k[2]]) for k in s.sheets for q in k[1]]
    lo, hi = np.min([f.lo for f in forms] + ends, 0), np.max([f.hi for f in forms] + ends, 0)
    if box is None:
        pad = LINE + 5
        box = (lo[0] - pad, lo[1] - pad, hi[0] + pad, hi[1] + pad)
        if s.face:
            m = s.face.whisk + 4
            h = C @ s.face.c
            box = (min(box[0], h[0] - m), box[1], max(box[2], h[0] + m), box[3])
    if s.least is not None:
        box = (box[0], max(box[1], s.least), box[2], max(box[3], s.least + 4))
    lcm = 12.0 / MASTER                                             # snapped, so every output size sits on whole pixels
    x0, y1 = math.floor(box[0] / lcm) * lcm, math.ceil(box[3] / lcm) * lcm
    w, h = (int(math.ceil((b - a) / lcm)) * 12 for a, b in ((x0, box[2]), (box[1], y1)))
    zhi = F(hi[2] + 20)
    px, py = (x0 + (np.arange(w + 1) + 0.5) / MASTER).astype(F), (y1 - (np.arange(h + 1) + 0.5) / MASTER).astype(F)
    # Every fourth pixel first. Where four of those agree the surface between them is smooth and is filled in; only the
    # cells an edge runs through are worked out pixel by pixel.
    st = 4
    co = _points(gl, px[::st], py[::st], np.full((h // st + 1, w // st + 1), zhi, F), 48, 7)
    dc, gc = co[0], co[1]
    ok = dc > -1e8
    def four(a):
        return a[:-1, :-1], a[:-1, 1:], a[1:, :-1], a[1:, 1:]
    q = four(dc)
    flat = np.logical_and.reduce(four(ok)) & (np.maximum.reduce(q) - np.minimum.reduce(q) < 4.2)
    gq = four(gc)
    pq = four(co[2])
    for v in (gq, pq):
        flat &= (v[0] == v[1]) & (v[0] == v[2]) & (v[0] == v[3])
    flat &= np.abs(q[0] + q[3] - q[1] - q[2]) < 0.7
    dh, dv = np.abs(np.diff(dc, 2, axis=1)), np.abs(np.diff(dc, 2, axis=0))                 # and not on a fold
    rough = np.zeros(ok.shape, bool)
    rough[:, 1:-1] |= dh > 0.8
    rough[1:-1] |= dv > 0.8
    flat &= ~np.logical_or.reduce(four(rough))
    full = np.repeat(np.repeat(flat, st, 0), st, 1)
    near = np.maximum.reduce(four(dc))
    start = np.where(full, NONE, np.repeat(np.repeat(near, st, 0), st, 1) + F(3))
    start[start < -1e8] = NONE
    depth, gid, pid, rest = _points(gl, px[:w], py[:h], start, 144, 5)
    f = np.arange(st, dtype=F) / st
    wy, wx = f[None, :, None], f[None, None]
    wt = [(1 - wx) * (1 - wy), wx * (1 - wy), (1 - wx) * wy, wx * wy]
    def fill(into, a):                                                # the smooth cells of a picture, from their corners
        c = into.reshape(h // st, st, w // st, st, *into.shape[2:]).swapaxes(1, 2)
        v = [q[flat] for q in four(a)]
        c[flat] = sum(q[:, None, None] * (k if a.ndim == 2 else k[..., None]) for q, k in zip(v, wt)) if a.dtype == F else v[0][:, None, None]
    nc = _normals(dc, st / MASTER)
    for a, v in ((depth, dc), (rest, co[3]), (gid, gc), (pid, co[2])):
        fill(a, v)
    by = [_shift(depth, *v, NONE) for v in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    pin = depth < np.minimum.reduce(by) - 3                            # one pixel the search missed would get a blob of line round it: it is as the ones beside it
    pin[:, 0] = pin[:, -1] = False
    yy, xx = np.nonzero(pin)
    gid[yy, xx], pid[yy, xx] = gid[yy, xx - 1], pid[yy, xx - 1]
    for a in (depth, rest):
        a[yy, xx] = (a[yy, xx - 1] + a[yy, xx + 1]) / 2
    nor = _normals(depth, 1 / MASTER).astype(F)
    fill(nor, nc.astype(F))
    _sheets(s, px[:w], py[:h], depth, gid, pid, rest, nor)
    _spikes(s, C, px[:w], py[:h], depth, gid, pid, rest, nor)
    _strokes(s, px[:w], py[:h], gid, pid)
    g = Solved()
    g.scene, g.C, g.x0, g.y1, g.w, g.h = s, C, x0, y1, w, h
    g.depth, g.gid, g.pid, g.rest, g.hit = depth, gid, pid, rest, depth > -1e8
    g.n = nor
    _light(g)
    _pen(g)
    return g


def _cut(px, py, pts):
    """The pixels inside an outline."""
    im = Image.new('L', (len(px), len(py)))
    ImageDraw.Draw(im).polygon([(float((x - px[0]) * MASTER), float((py[0] - y) * MASTER)) for x, y in pts], fill=1)
    return np.asarray(im, bool)


def _sheets(s, px, py, depth, gid, pid, rest, nor):
    names = list(s.groups)
    for g, outline, z, _, above, part, _ in s.sheets:
        m = _cut(px, py, outline) & (depth < z) & ~np.isin(gid, [names.index(n) for n in above])
        depth[m], gid[m], pid[m], nor[m], rest[m] = z, names.index(g), s.parts.index(part), (0, 0, 1), 0


def _strokes(s, px, py, gid, pid):
    a = np.linspace(0, 2 * math.pi, 24, endpoint=False)[:, None]
    for g, _, _, strokes, _, _, part in s.sheets:
        for at, way, k, long in strokes:
            if k >= 0.12:
                w = np.asarray(way, float)
                leaf = at + w * (6.6 * k * long) * np.cos(a) + np.array([-w[1], w[0]]) * (1.9 * k ** 0.5) * np.sin(a)
                pid[_cut(px, py, leaf) & (gid == list(s.groups).index(g))] = s.parts.index(part)


def _spikes(s, C, px, py, depth, gid, pid, rest, nor):
    for i, a, b, half, n, bend, part, flat in s.spikes:
        a, b, n = C @ a, C @ b, C @ n
        d = b[:2] - a[:2]
        L = math.hypot(*d)
        if L < 0.5 or (flat and n[2] < 0.12):
            continue
        r = half + abs(bend) + 1
        x0, x1 = np.searchsorted(px, (min(a[0], b[0]) - r, max(a[0], b[0]) + r))
        y0, y1 = np.searchsorted(-py, (-max(a[1], b[1]) - r, -min(a[1], b[1]) + r))
        if x0 >= x1 or y0 >= y1:
            continue
        at = slice(y0, y1), slice(x0, x1)
        X, Y = px[None, x0:x1] - F(a[0]), py[y0:y1, None] - F(a[1])
        u = (X * F(d[0]) + Y * F(d[1])) / F(L * L)
        v = (Y * F(d[0]) - X * F(d[1])) / F(L)
        q = np.clip(u, 0, 1)
        v = v - F(bend * 4) * q * (1 - q)
        z = F(a[2]) + F(b[2] - a[2]) * u
        if flat:
            m = (((u - 0.5) * 2) ** 2 + (v / F(half)) ** 2 < 1) & (gid[at] == i) & (np.abs(depth[at] - z) < 9)
        else:
            m = (u > -0.12) & (u < 1) & (np.abs(v) < F(half) * (1 - q) ** F(0.8)) & (z > depth[at])
            depth[at][m], gid[at][m], nor[at][m] = z[m], i, n.astype(F)
        pid[at][m] = part
        rest[at][m] = np.stack([v[m], q[m], np.zeros(int(m.sum()), F)], 1)


def _normals(d, u):
    def slope(ax):
        a, b = np.diff(d, axis=ax, prepend=np.take(d, [0], ax)) / F(u), np.diff(d, axis=ax, append=np.take(d, [-1], ax)) / F(u)
        return np.where(np.abs(a) < np.abs(b) * 0.5, a, np.where(np.abs(b) < np.abs(a) * 0.5, b, (a + b) / 2))
    n = np.stack([-np.clip(slope(1), -30, 30), np.clip(slope(0), -30, 30), np.ones_like(d)], -1)
    return n / np.sqrt((n * n).sum(-1, keepdims=True))


def _light(g):
    d, n = g.depth, g.n
    g.lam = n @ LIGHT
    # a soft shadow straight down from whatever is nearer: the head on the chest, the body on the far legs
    c = d
    for k in (3, 6, 9, 12):
        c = np.maximum(c, _shift(d, 0, round(k * MASTER), NONE) - F(k * 0.5))
    g.cast = np.clip((c - d - 9) / 9, 0, 1) * g.hit


def _box(a, b):
    """The sum over the square of b pixels each way round every pixel."""
    c = np.pad(a, ((b + 1, b), (b + 1, b))).cumsum(0).cumsum(1)
    n = 2 * b + 1
    return c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]


def _islands(ink, most):
    """The pieces of the picture's line that touch no other piece and are under `most` pixels each way: (top, bottom, [(row, from, to)])."""
    edge = np.diff(np.pad(ink, ((0, 0), (1, 1))).astype(np.int8), axis=1)
    ys, a = np.nonzero(edge == 1)
    b = np.nonzero(edge == -1)[1]
    runs, up = list(zip(ys.tolist(), a.tolist(), b.tolist())), list(range(len(ys)))

    def top(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    first = np.searchsorted(ys, np.arange(ink.shape[0] + 1)).tolist()
    for y in range(1, ink.shape[0]):
        i, j = first[y - 1], first[y]
        while i < first[y] and j < first[y + 1]:
            if runs[i][1] <= runs[j][2] and runs[j][1] <= runs[i][2]:
                up[top(i)] = top(j)
            if runs[i][2] < runs[j][2]:
                i += 1
            else:
                j += 1
    pieces = {}
    for i, r in enumerate(runs):
        pieces.setdefault(top(i), []).append(r)
    for rs in pieces.values():
        y0, y1 = rs[0][0], rs[-1][0]
        if y1 - y0 < most and max(r[2] for r in rs) - min(r[1] for r in rs) < most:
            yield y0, y1, rs


def _pen(g):
    """The line. Wherever a nearer thing passes in front of a farther one (or of nothing), the pen goes along the edge on
    the far side. A small step in depth gets a thin line and a tiny one none: so a line dies away as two forms join."""
    d, hit = g.depth, g.hit
    h, w = d.shape
    seeds = []
    ids, names = g.gid, list(g.scene.groups.values())
    kin = np.array([[a.into == b.name or b.into == a.name for b in names] for a in names])
    ok = np.array([[a is not b and a.ink and b.ink for b in names] for a in names])
    holed = [i for i, a in enumerate(names) if a.bites]
    caves = list({f.part for a in names for f in a.bites})
    plain = np.array([a.plain for a in names] + [False])                 # the last is for -1, no group
    inner = np.array([a.inner for a in names], F)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        q, qi, back = _shift(d, dx, dy, NONE), _shift(ids, dx, dy, -1), _shift(d, -dx, -dy, NONE)
        jump = q - d
        yy, xx = np.nonzero((q > -1e8) & ((jump > 3.0) | ((qi != ids) & (jump > -0.4))) & ~((qi == ids) & plain[ids]))
        c, z, b, k = d[yy, xx], q[yy, xx], back[yy, xx], hit[yy, xx]
        j = np.where(k, z - c - np.maximum(np.where(b > -1e8, c - b, 0), 0), 99)     # less what this surface is doing already
        i0, i1 = ids[yy, xx], qi[yy, xx]
        # two parts that touch without a step still get a line in the crease between them, unless they are melting together
        touch = k & (i0 != i1) & ok[i0, i1]
        n1, n2 = g.n[yy, xx], g.n[yy + -dy, xx - dx]
        touch &= ~kin[i0, i1] | ((n1 * n2).sum(-1) < 0.62)
        if caves:                                                      # and none on the one wall inside a hollow in several groups
            touch &= ~(np.isin(g.pid[yy, xx], caves) & np.isin(g.pid[yy - dy, xx - dx], caves))
        wt = np.where(j > 3.0, np.clip(0.28 + j / 12, 0, 1), 0)
        wt = np.where(touch, np.maximum(wt, 0.8), wt)
        room = np.where(touch & (j <= 3.0), 2.5, -0.6)                    # a crease is drawn on both its sides, or it comes out dashed
        m = (wt > 0) & ((i0 != i1) | (j > inner[i1]))
        level = touch & (np.isin(i0, holed) != np.isin(i1, holed))      # what fills an opening level with its edge: a whole line all the same
        wt = np.where(level, 1.0, wt)
        seeds.append((yy[m], xx[m], z[m], wt[m], i1[m], room[m], np.where(room > 0, i0, i1)[m], level[m]))
    yy, xx, zz, ww, gg, rr, g2, ll = (np.concatenate([a[i] for a in seeds]) for i in range(8))
    # A crease that comes and goes would be dots and dashes: where less than half of it is there it fades out instead.
    here = np.zeros((h, w), np.float32)
    here[yy, xx] = 1
    b = round(g.scene.whole * MASTER)
    full = np.minimum(_box(here, b) / (2 * b + 1), 1)[yy, xx]
    faint = (rr > 0) | ((g.scene.whole > 4) & (zz > -1e8) & (ww < 0.9))     # a scene that asks for whole lines asks it of small steps too
    ww = np.where(faint & ~ll, ww * np.clip((full - (0.3 if g.scene.whole <= 4 else 0.42)) / 0.4, 0, 1), ww)
    m = ww > 0.25
    yy, xx, zz, ww, gg, rr, g2, ll = (q[m] for q in (yy, xx, zz, ww, gg, rr, g2, ll))
    ink, own, own2 = np.zeros(h * w, bool), np.full(h * w, -1, np.int8), np.full(h * w, -1, np.int8)
    flat = d.ravel()
    lev = np.clip((ww * 5).round().astype(int), 2, 5)
    for l in range(2, 6):
        m = lev == l
        if not m.any():
            continue
        r = g.scene.line * MASTER * l / 5 - 0.4                                 # a dot covers its whole pixel, so ask for a little less
        n = int(r) + 1
        oy, ox = np.mgrid[-n:n + 1, -n:n + 1]
        k = ox * ox + oy * oy <= r * r
        Y, X = yy[m][:, None] + oy[k][None], xx[m][:, None] + ox[k][None]
        ok = (X >= 0) & (X < w) & (Y >= 0) & (Y < h)
        i = (Y * w + X)[ok]
        near = flat[i] < np.broadcast_to((zz + rr)[m][:, None], Y.shape)[ok]
        if holed:
            on = lambda v: np.broadcast_to(v[m][:, None], Y.shape)[ok]
            near |= on(ll) & (ids.ravel()[i] != on(gg)) & np.isin(on(gg), holed) & (flat[i] < on(zz) + 6)
        ink[i[near]] = True
        own[i[near]] = np.broadcast_to(gg[m][:, None], Y.shape)[ok][near]
        own2[i[near]] = np.broadcast_to(g2[m][:, None], Y.shape)[ok][near]
    kin |= np.diag([any(getattr(f, 'fluff', None) for f in q.forms) for q in names])       # nor is a scrap inside deep fur: tufts that nearly close
    ink, melt = ink.reshape(h, w), np.pad(kin, (0, 1))[own, own2].reshape(h, w)      # the last row and column are for -1, no line
    for y0, y1, runs in _islands(ink, 14 * MASTER):                       # a scrap of a crease between two forms that melt is no line
        if all(melt[y, a:b].all() for y, a, b in runs):
            for y, a, b in runs:
                ink[y, a:b] = False
    g.ink, g.inkof, g.inkby = (q.reshape(h, w) for q in (ink, own, own2))      # and whose line it is: a crease is both forms'


# --- the face ----------------------------------------------------------------------------------------------------------
class Face:
    """The approved face, on a head that turns. Places are the front-on drawing's: (across, up) from the head's centre, in
    units. c, R: the head's centre and rotation; r: the skull's radii.

    eyes=(across, up, rx, ry). Other species may pass their own; `nose` is a list of (across, up) round a small filled
    shape, `mouth` a list of polylines, `marks` [(colour, [(across, up)...], width)].
    State: lid 0 open..1 shut (l and r, screen-left first when facing us); shut 'down' (asleep), 'up' (happy) or 'tight' (> <, at a knock); wide 1.0;
    look (dx, dy) units; mouth_open 0..1, a round mouth, or a wide smile with its corners up as grin goes to 1; tongue 0..1;
    light 1 (the big shine is upper left) or -1: a clip that ends as its own mirror image changes it while the eyes are shut.
    fine: the weight of its strokes, for a face drawn smaller.
    eye: paints an eye in place of the kit's round one: eye(canvas, face, look, side, centre, across, up, width, lid, head groups).
    gone: gone(side) says that such an eye is not drawn just now, so that the glass before it goes too."""

    def __init__(self, c, R, r, eyes, nose=(), mouth=(), blush=None, whiskers=(), marks=(), lid=(0.0, 0.0), shut='down', wide=1.0,
                 look=(0.0, 0.0), mouth_open=0.0, tongue=0.0, mouth_at=(0.0, -39.0), muzzle=0.0, brow=0.0, group='head', shine=1.0,
                 pale=1.0, grin=0.0, light=1, fine=1.0, eye=None, gone=None):
        self.__dict__.update(locals())
        self.whisk = max([max(abs(p[0]) for p in q) for q in whiskers], default=0) if whiskers else 0
        f = R[:, 2]
        cam = camera() @ f
        self.yaw = math.degrees(math.atan2(cam[0], cam[2]))           # as the viewer sees it: 0 at us, + to the right

    def spot(self, u, v, swing=0.0, out=0.0):
        """Where (across, up) on the front-on face is on the solid head: place, and its across and up directions."""
        rx, ry, rz = self.r
        a = math.asin(max(-0.985, min(0.985, u / rx))) + math.radians(swing)
        sv = max(-0.98, min(0.98, v / ry))
        cv = math.sqrt(1 - sv * sv)
        # keep front-on places exact: widen the angle for the height we are at
        s = max(-0.985, min(0.985, u / (rx * cv)))
        a = math.asin(s) + math.radians(swing)
        n = v3(math.sin(a) * cv, sv, math.cos(a) * cv)
        bump = self.muzzle * math.exp(-((u / 30) ** 2 + ((v + 31) / 20) ** 2)) if self.muzzle else 0.0
        p = v3(rx * n[0], ry * n[1], (rz + bump) * n[2] + out)
        across = v3(math.cos(a), 0, -math.sin(a) * rz / rx)
        return self.c + self.R @ p, self.R @ across, self.R @ unit(n / np.array(self.r))


def _cam2(C, p):
    q = C @ p
    return q[0], q[1], q[2]


class _Canvas:
    """Decals onto the coloured master picture, in units."""

    def __init__(self, g, im, a):
        self.g, self.im, self.a = g, im, a

    def window(self, x0, y0, x1, y1):
        g = self.g
        i0, i1 = max(0, int((x0 - g.x0) * MASTER)), min(g.w, int((x1 - g.x0) * MASTER) + 2)
        j0, j1 = max(0, int((g.y1 - y1) * MASTER)), min(g.h, int((g.y1 - y0) * MASTER) + 2)
        if i0 >= i1 or j0 >= j1:
            return None
        X, Y = np.meshgrid(g.x0 + (np.arange(i0, i1) + 0.5) / MASTER, g.y1 - (np.arange(j0, j1) + 0.5) / MASTER)
        return (slice(j0, j1), slice(i0, i1)), X.astype(F), Y.astype(F)

    def put(self, at, m, col, alpha=1.0, z=None, only=None):
        """only: a group's index the decal must lie on (it is clipped to that group). z: hidden by anything nearer."""
        g = self.g
        if only is not None:
            m = m & np.isin(g.gid[at], only) & ~g.ink[at]
        elif z is not None:
            m = m & (g.depth[at] < z)
        o = self.im[at]
        o[m] = o[m] * (1 - alpha) + rgb(col) * alpha
        if only is None:
            self.a[at][m] = np.maximum(self.a[at][m], alpha)

    def stroke(self, pts, width, col, alpha=1.0, z=None, only=None):
        P = np.asarray(pts, dtype=F)
        r = width / 2
        q = self.window(P[:, 0].min() - r - 1, P[:, 1].min() - r - 1, P[:, 0].max() + r + 1, P[:, 1].max() + r + 1)
        if q is None:
            return
        at, X, Y = q
        best = np.full(X.shape, 1e9, F)
        for (ax, ay), (bx, by) in zip(P[:-1], P[1:]):
            dx, dy = bx - ax, by - ay
            t = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
            best = np.minimum(best, (X - ax - t * dx) ** 2 + (Y - ay - t * dy) ** 2)
        self.put(at, best < r * r, col, alpha, z, only)

    def fill(self, pts, col, alpha=1.0, z=None, only=None):
        P = np.asarray(pts, dtype=F)
        q = self.window(P[:, 0].min() - 1, P[:, 1].min() - 1, P[:, 0].max() + 1, P[:, 1].max() + 1)
        if q is None:
            return
        at, X, Y = q
        m = np.zeros(X.shape, bool)
        for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, 0)):
            c = (ay > Y) != (by > Y)
            m ^= c & (X < (bx - ax) * (Y - ay) / (by - ay + 1e-9) + ax)
        self.put(at, m, col, alpha, z, only)


def curve(pts, n=8):
    """A smooth line through the points."""
    P = np.asarray(pts, dtype=np.float64)
    if len(P) < 3:
        return P
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    t = (np.arange(n) / n)[None, :, None]
    a, b, c, d = (Q[i:len(Q) - 3 + i][:, None, :] for i in range(4))
    S = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
    return np.vstack([S.reshape(-1, P.shape[1]), P[-1:]])


def eye_places(f):
    """[(side, swing, width)] for the screen-left (-1) and screen-right (+1) eyes of a head turned f.yaw. The near one is
    held back from the edge as the head goes side-on; the far one is drawn in, keeps at least half its width while it is
    seen, and is gone (behind the bridge of the nose) by about 54 degrees."""
    y = abs(f.yaw)
    if y > 128:
        return []
    out = []
    way = 1 if f.yaw >= 0 else -1
    k = y / 90 if y < 90 else max(0.0, (128 - y) / 38)                  # and home again before a back view
    out.append((-way, -way * 27 * k * k, 0.62 if y < 100 else 0.30))
    if y < 54:
        out.append((way, -way * 9 * min(y, 45) / 45, 0.50 if y < 46 else 0.50 * (54 - y) / 8))
    return out


def _face(cv, f, look, g):
    C, head = g.C, [i for i, q in enumerate(g.scene.groups) if q == f.group]
    front = (C @ f.R[:, 2])[2]
    mid, M2 = (C @ f.c)[:2], (C @ f.R)[:2] * np.array(f.r)
    M2 = M2 @ M2.T                                                     # the skull's outline on the screen: an ellipse
    def flat(uv, swing=0.0, out=0.0):
        p, _, n = f.spot(uv[0], uv[1], swing, out)
        q = C @ p
        return q, (C @ n)[2]
    def run(pts, **k):
        q = [flat(p, **k) for p in pts]
        return np.array([a[:2] for a, _ in q]), max(a[2] for a, _ in q), min(n for _, n in q)
    ey, y0 = f.eyes, abs(f.yaw)
    if f.blush and front > -0.5:
        for sd in (-1, 1):
            u, v, rx, ry = f.blush
            ring = [(sd * u + rx * math.cos(t), v + ry * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
            p, z, n = run(ring)
            if n > 0.03:
                cv.fill(p, look.blush, 0.55, only=head)
    if front < -0.35:
        return
    for sd, swing, least in eye_places(f):
        u, v, rx, ry = ey
        lid = f.lid[0 if sd < 0 else 1]
        p, ac, n = f.spot(sd * u + f.look[0], v + f.look[1], swing)
        q = C @ p
        if (C @ n)[2] < (-0.12 if y0 < 100 else 0.10):
            continue
        a2 = (C @ unit(ac))[:2]
        across = unit(np.append(a2, 0))[:2] if np.linalg.norm(a2) > 0.05 else v3(1, 0)
        wd = max(np.linalg.norm(a2), least) if least >= 0.5 else np.linalg.norm(a2) * least * 2
        upv = v3(-across[1], across[0])
        if f.eye:                                                      # a species may paint its own: a panda's patch, a unicorn's lashes
            f.eye(cv, f, look, sd, q, across, upv, wd, lid, head)
            continue
        rx, ry = rx * f.wide * wd, ry * f.wide
        R = max(rx, ry) + 4
        w = cv.window(q[0] - R, q[1] - R, q[0] + R, q[1] + R)
        if w is None or rx < 2.0 or (least < 0.5 and wd < 0.30):         # a sliver at the edge is a stray line, not an eye
            continue
        at, X, Y = w
        if least >= 0.5 or y0 < 54:                                    # all of an eye, or none: never cut by the edge of the face
            d = q[:2] - mid
            room = math.sqrt(max(1e-6, M2[0, 0] - M2[0, 1] ** 2 / M2[1, 1])) * math.sqrt(max(0.05, 1 - d[1] ** 2 / M2[1, 1])) + M2[0, 1] / M2[1, 1] * d[1] * np.sign(d[0])
            over_ = abs(d[0]) + rx + 1.5 - room
            if over_ > 0:
                q = q - np.array([np.sign(d[0]) * over_, 0, 0])
        x, y = (X - q[0]) * across[0] + (Y - q[1]) * across[1], (X - q[0]) * upv[0] + (Y - q[1]) * upv[1]
        if lid < 0.82:                                                 # a soft squash, never a flat lid: that looks cross
            h = 1 - 0.93 * lid
            y = y + (0.30 if f.shut == 'down' else -0.30) * ry * (1 - h) + 0.10 * lid * sd * x + f.brow * x * sd / max(rx, 1) * 3
            ey_ = ry * h
            seen = (x / rx) ** 2 + (y / ey_) ** 2 < 1
            cv.put(at, seen, look.eye, only=head)
            if look.iris and look.glow:
                cv.put(at, seen & ((x / (rx * 0.72)) ** 2 + ((y + ey_ * 0.30) / (ey_ * 0.50)) ** 2 < 1), look.iris, only=head)
            elif look.iris:
                cv.put(at, seen & ((x / rx) ** 2 + (y / ey_) ** 2 < 0.80) & (((x / (rx * 0.62)) ** 2 + (y / (ey_ * 0.70)) ** 2) > 1), look.iris, only=head)
            k = min(1.0, max(0.0, h - 0.25) / 0.6)
            w1, w2 = max(0.62, wd) * min(1.0, wd / 0.5), f.shine * k * min(1.0, max(0.0, (wd - 0.24) / 0.14))      # a far eye that narrows away takes its shines with it
            ca, sa = across                                                           # the shines stay up and to the left on the page, however the head is tipped
            lit = lambda px, py: ((px * f.light * ca + py * sa) * rx, (py * ca - px * f.light * sa) * ey_)
            (bx, by), (cx, cy), (tx, ty) = lit(-0.40, 0.44), lit(0.40, -0.39), lit(-0.30, 0.34)
            big = ((x - bx) / w1) ** 2 + (y - by) ** 2 < (6.0 * f.wide * w2) ** 2
            if look.star:
                big = np.sqrt(np.abs(x - tx) / w1) + np.sqrt(np.abs(y - ty)) < math.sqrt(max(0.0, 11.5 * f.wide * w2))
            cv.put(at, seen & big, '#FFFFFF', only=head)
            cv.put(at, seen & (((x - cx) / w1) ** 2 + (y - cy) ** 2 < (2.8 * f.wide * w2) ** 2), '#FFFFFF', only=head)
        elif f.shut == 'tight':                                        # screwed up: > <
            i = -1 if sd > 0 else 1                                   # the points towards the nose
            lx, ly = np.array([-0.7, 0.55, -0.7]) * rx * i, np.array([0.50, 0.0, -0.50]) * ry * 0.95
            cv.stroke(np.stack([q[0] + lx * across[0] + ly * upv[0], q[1] + lx * across[1] + ly * upv[1]], 1), 4.6 * f.fine, look.lash, only=head)
        else:
            s = -1 if f.shut == 'down' else 1
            t = np.linspace(-1, 1, 13)
            wv = rx * 0.95
            lx, ly = t * wv, ((1 - t * t) * 5.5 * s - (0 if s < 0 else 2.5) + 1.0) * f.fine
            cv.stroke(np.stack([q[0] + lx * across[0] + ly * upv[0], q[1] + lx * across[1] + ly * upv[1]], 1), 4.6 * f.fine, look.lash, only=head)
    if front > -0.25:
        for col, pts, wd in f.marks:
            p, z, n = run(pts)
            if n > 0.02:
                cv.stroke(p, wd, col, only=head)
        if f.mouth_open > 0.04:
            o = f.mouth_open
            mu, mv = f.mouth_at
            ring = [(11 * (0.55 + 0.45 * o) * math.cos(t), -6 * o + (3 + 11 * o) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
            tg = [(7 * (0.5 + 0.5 * o) * math.cos(t), -6 * o - 4 - 5 * o + (1 + 4 * o) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 19)[:-1]]
            if f.grin:                                                 # a D on its back: a top lip that sags a little, corners up
                gw, gd = 9 + 6 * o, 5 + 12 * o
                smile = [(gw * math.cos(t), 4.5 + ((-2.5 * (1 - math.cos(t) ** 2)) if t < math.pi else gd * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
                low = [((gw - 5) * math.cos(t), 5.5 - 0.6 * gd + 0.40 * gd * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 19)[:-1]]
                ring, tg = ([tuple(a + (b - a) * f.grin for a, b in zip(p, q)) for p, q in zip(*two)] for two in ((ring, smile), (tg, low)))
            ring, tg = ([(mu + a * f.fine, mv + b * f.fine) for a, b in ps] for ps in (ring, tg))
            p, z, n = run(ring)
            cv.fill(p, '#8C3F45', z=z + 14)
            cv.fill(run(tg)[0], '#F08C8C', z=z + 14)
            cv.stroke(np.vstack([p, p[:1]]), 2.6 * f.fine, look.ink, z=z + 14)
        if f.tongue > 0.04:
            mu, mv = f.mouth_at
            t = f.tongue
            side = min(1.0, max(0.0, (y0 - 30) / 30))                  # seen from the side it comes straight out, from the middle
            ps = [(1, 4, 0), (2, 3 - 9 * t, 11 * t), (6, 1 - 12 * t, 15 * t), (11, 3 - 9 * t, 11 * t), (11, 4, 0)]
            top = [(0, 5, 0), (0, 6, 9 * t), (0, 1, 17 * t), (0, -6, 9 * t), (0, -6, 0)]
            ps = [tuple((a + (b - a) * side) * f.fine for a, b in zip(p, q)) for p, q in zip(ps, top)]
            got = [flat((mu + a, mv + b), out=c) for a, b, c in ps]
            p, z = curve([a[:2] for a, _ in got]), max(a[2] for a, _ in got)
            cv.fill(p, '#F08C8C', z=z + 14)
            cv.stroke(p, 2.0 * f.fine, look.ink, z=z + 14)
        for pts in f.mouth:
            if f.mouth_open < 0.35 - 0.30 * f.grin:
                far = np.mean([a for a, _ in pts]) * f.yaw > 0
                k = min(1.0, max(0.0, (52 - y0) / 18)) if far and y0 < 118 else 1.0         # side-on, only the near half shows
                if k < 0.05:
                    continue
                p, z, n = run(curve([(f.mouth_at[0] + (a - f.mouth_at[0]) * k, b) for a, b in pts]))
                if n > -0.35:
                    cv.stroke(p, 3.0 * f.fine, look.ink, z=z + 14)
        if f.nose:
            p, z, n = run(curve(list(f.nose) + [f.nose[0]], 5), out=1.5)
            if (C @ f.R[:, 2])[2] > -0.12:
                cv.fill(p, look.nose, z=z + 15)
                cv.stroke(p, 2.0 * f.fine, look.ink, z=z + 15)
    for pts in f.whiskers:                                             # rooted on the cheek, standing out in the air
        a, _, n = f.spot(*pts[0])
        b = f.c + f.R @ v3(pts[1][0], pts[1][1], f.r[2] * 0.30)
        there = min(1.0, max(0.0, ((C @ n)[2] + 0.02) / 0.2))              # the far ones fade as the cheek turns away, or a bit of one is left
        if there < 0.05:
            continue
        qa, qb = C @ a, C @ b
        cv.stroke([qa[:2], (qa[:2] + qb[:2]) / 2, qb[:2]], 2.0, look.ink, 0.55 * there, z=max(qa[2], qb[2]) + 6)


# --- colour ------------------------------------------------------------------------------------------------------------
class Look:
    """A version's colours. coat: base colour. parts: {part name: colour}. marks: [(colour, part names or None, test)], later
    over earlier, where test(q) says which points are in the marking: q is (n, 3), places on the resting animal."""

    def __init__(self, coat, parts=None, marks=(), ink=INK, eye=EYE, iris=None, blush='#F59C9C', nose='#E7837F', shade=1.0, gloss=0.0,
                 handed=False, lash=None, star=False, finish=None, glow=False):
        self.glow = glow                                               # iris is a light low in a dark eye, as in the game's first drawings; else a ring
        self.star, self.finish = star, finish                          # shines like stars; finish(colours, rest, part names, normals) -> colours
        self.lash = lash or eye                                        # a shut eye's line: lighter on a dark coat, or it is lost
        self.coat, self.parts, self.marks, self.ink, self.eye, self.iris = coat, parts or {}, marks, ink, eye, iris
        self.blush, self.nose, self.shade, self.gloss, self.handed = blush, nose, shade, gloss, handed


def _gloom(g, col):
    """Colours darkened by how far each point is behind an opening: (groups, a place on it, the way out, how deep, colour, most)."""
    if not g.scene.gloom:
        return col
    yy, xx = np.nonzero(g.hit)
    at = np.stack([g.x0 + (xx + 0.5) / MASTER, g.y1 - (yy + 0.5) / MASTER, g.depth[g.hit]], 1)
    names = list(g.scene.groups)
    for groups, place, way, deep, c, most in g.scene.gloom:
        k = np.clip((v3(place) - at @ g.C) @ unit(way) / deep, 0, 1) * most * np.isin(g.gid[g.hit], [names.index(q) for q in groups])
        col = col + (rgb(c) - col) * k[:, None].astype(F)
    return col


def master(g, look, shade=True):
    s = g.scene
    im, a = np.zeros((g.h, g.w, 3), F), np.zeros((g.h, g.w), F)
    hit = g.hit
    q, pid = g.rest[hit], g.pid[hit]
    col = np.tile(rgb(look.coat), (len(q), 1))
    for i, p in enumerate(s.parts):
        if p in look.parts:
            col[pid == i] = rgb(look.parts[p])
    for c, parts, test in look.marks:
        m = np.ones(len(q), bool) if parts is None else np.isin(pid, [i for i, p in enumerate(s.parts) if p in parts])
        if m.any():
            j = np.nonzero(m)[0]
            col[j[test(q[j])]] = rgb(c)
    if shade:
        lam = g.lam[hit]
        dk = np.clip((-0.2 - lam) * 3, 0, 0.7)
        far = np.clip((-(g.depth[hit]) - 18) / 60, 0, 1) * 0.40        # the far side sits back a little
        dk = np.maximum(np.maximum(dk, g.cast[hit] * 0.9), far) * look.shade
        col = col * (1 - dk[:, None] * (1 - SHADE))
        if look.gloss:
            gl = np.clip((g.n[hit] @ np.array([0, 0.62, 0.785], F) - 0.965) * 60, 0, 1) * look.gloss
            col = col + (255 - col) * gl[:, None]
    if look.finish:
        col = look.finish(col, q, np.array(s.parts)[pid], g.n[hit] * np.array([getattr(s, 'sun', 1.0), 1, 1], F))
    col = _gloom(g, col)
    im[hit], a[hit] = col, 1
    im[g.ink], a[g.ink] = rgb(look.ink), 1
    cv = _Canvas(g, im, a)
    if s.face:
        _face(cv, s.face, look, g)
    for m in s.marks:                                                  # strokes in space (toes): (points, width, colour or None, alpha)
        pts, wd, c, al = m
        P = np.array([g.C @ v3(p) for p in pts])
        cv.stroke(P[:, :2], wd, c or look.ink, al, z=P[:, 2].max() + 1.2)
    return im, a


def shrink(im, a, out):
    h, w = a.shape
    p = np.concatenate([im * a[..., None], a[..., None] * 255], 2).reshape(h // out, out, w // out, out, 4).mean((1, 3))
    al = p[..., 3:4] / 255
    c = np.where(al > 0, p[..., :3] / np.maximum(al, 1e-6), 0)
    return Image.fromarray(np.concatenate([np.clip(c, 0, 255), p[..., 3:4]], 2).round().astype(np.uint8), 'RGBA')


def over(zoom):
    """How many master pixels go into one at this many times real size (1, 2 or 3)."""
    n = MASTER / (PX * zoom)
    assert abs(n - round(n)) < 1e-6 and n >= 1, f'zoom {zoom} does not divide MASTER {MASTER}'
    return round(n)


def layer(g, a, keep, front=None):
    """The alpha of only some groups and their lines, for a sheet that goes over something put between (a held acorn, a hat
    behind the ears). front: only what is nearer than this depth."""
    names = list(g.scene.groups)
    k = [names.index(q) for q in keep]
    face = names.index(g.scene.face.group) if g.scene.face else -1
    who = np.where(g.ink, g.inkof, np.where(g.hit, g.gid, face))
    m = np.isin(who, k) | (g.ink & np.isin(g.inkby, k))
    b = round(LINE * MASTER)                                             # and any line on another form that touches these
    m |= g.ink & g.hit & (_box((g.hit & np.isin(g.gid, k) & ~g.ink).astype(np.float32), b) > 0.5)
    if front is not None:
        m &= g.depth > front
    return np.where(m, a, 0)


def colour(g, look, zoom=2, mirror=False, keep=None):
    im, a = master(g, look)
    im = shrink(im, a if keep is None else layer(g, a, keep), over(zoom))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if mirror else im
