"""The movement pass's kit, second half: clips to frames, records, checks, sheets and films. (kit.py draws one pose.)

A species module has
    model(pose) -> kit.Scene         s.record: head (centre, radii, R), body, feet {name: (place, planted)}, anchors {name: place},
                                     bones {name: [places]} (tails, spines: checked for kinks),
                                     and, for clothes and held things, neck, chest, grip (place, rotation, radius)
    LOOKS  {version: kit.Look}
    POSES  {name: pose}              the named poses, where one clip may change into another
    CLIPS  {name: Clip}

    python design/studio/kit_out.py kitten_clips walk pounce         frames, records, checks and a contact sheet of each
        --looks common,snow   --zoom 2,3   --quick (a quarter of the pixels, zoom 1 or 3 only)   --film NAME (all of them, one film)
        --far (draw on the spare host: kit_remote.py)   --draw (frames only, no sheets)
        --dry (draw nothing: the checks a pose alone can answer, for every clip in seconds. Do this first)
    -> design/studio/out/<species>/frames/<look>/<clip>/x<zoom>/000.png, .../frames/<clip>.json, .../film/, and sheets

A frame is drawn again only if its pose, its model or the kit has changed.

THE GATE. Every heavy step here (a render worker, ffmpeg) first takes one of the machine's slots, shared by every chat
through lock files in ~/.critter-render, and waits for free memory: two at once on the PC and never the second under
2.5 GB free, nor any under 1.5. On Linux (the spare host) it is one, and 0.9 GB: it also runs the test VM, and three at once
spoiled the checks there. Nothing new starts there under 2.5 GB of free disk, nor while ~/.critter-render/HOLD exists and is under 45 minutes old: whoever checks
an installer on the VM makes it (touch) and takes it away. Other scripts: `with kit_out.gate():`.
"""
import contextlib
import copy
import hashlib
import importlib
import json
import math
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if '--quick' in sys.argv:
    os.environ['KIT_QUICK'] = '1'
import kit as K
import numpy as np
from PIL import Image, ImageDraw, ImageFont

with contextlib.suppress(ImportError, OSError):
    import kit_fast  # noqa: F401  (the march in machine code, if it has been built here: the same pictures)

WIN = os.name == 'nt'
SLOTS = [1.5, 2.5] if WIN else [0.9]                                   # GB that must be free to take each slot
DISK = 0 if WIN else 2.5                                                # GB of disk that must be free there: the test VM's own disk is a file on it, and grows
LOCKS = os.path.join(os.path.expanduser('~'), '.critter-render')
NIGHT, PAPER = (38, 32, 48), (243, 230, 214)
TICK = 30                   # the game's clock. Every frame is held for a whole number of its ticks, or the timing limps
FPS = 15


# --- the gate ------------------------------------------------------------------------------------------------------
def free_gb():
    if WIN:
        import ctypes

        class M(ctypes.Structure):
            _fields_ = [('n', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(q, ctypes.c_ulonglong) for q in 'abcdefg']
        m = M()
        m.n = ctypes.sizeof(M)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.b / 2 ** 30
    with open('/proc/meminfo') as fh:
        return next(int(q.split()[1]) for q in fh if q.startswith('MemAvailable')) / 2 ** 20


def _held_back():
    """Somebody is checking an installer on the test VM. An old mark is one that was forgotten."""
    try:
        return time.time() - os.path.getmtime(f'{LOCKS}/HOLD') < 45 * 60
    except OSError:
        return False


def disk_gb():
    return shutil.disk_usage(os.path.expanduser('~')).free / 2 ** 30


def _hold(path):
    """The file, open and locked, or None if another process has it. The lock goes by itself if the process dies."""
    os.makedirs(LOCKS, exist_ok=True)
    try:
        fh = open(path, 'a+')
    except OSError:
        return None
    try:
        if WIN:
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return fh
    except OSError:
        fh.close()


def _drop(path):
    try:
        os.remove(path)
    except OSError:
        pass


def _ahead(mine):
    """How many are waiting who came before us; a ticket nobody holds was left by a process that died."""
    n = 0
    for t in sorted(f for f in os.listdir(LOCKS) if f.startswith('ticket')):
        if t >= mine:
            break
        fh = _hold(f'{LOCKS}/{t}')
        if fh:
            fh.close()
            _drop(f'{LOCKS}/{t}')
        else:
            n += 1
    return n


@contextlib.contextmanager
def gate(quiet=False):
    """Wait for a slot and for memory, then hold the slot. First come, first served, across every chat."""
    said, fh, mine = False, None, f'ticket-{time.time_ns()}-{os.getpid()}'
    ticket = _hold(f'{LOCKS}/{mine}')
    while fh is None:
        free, disk = free_gb(), disk_gb()
        if _ahead(mine) == 0 and disk >= DISK and not _held_back():
            for i, need in enumerate(SLOTS):
                if free >= need:
                    fh = _hold(f'{LOCKS}/slot{i}.lock')
                    if fh:
                        break
        if fh is None:
            if not said and not quiet:
                print(f'  gate: waiting ({free:.1f} GB of memory and {disk:.1f} GB of disk free' + (f'; it needs {DISK} GB of disk: clear finished drawings)' if disk < DISK else ')'), flush=True)
                said = True
            time.sleep(0.25)
    if ticket:
        ticket.close()
    _drop(f'{LOCKS}/{mine}')
    try:
        yield
    finally:
        fh.close()


# --- clips -----------------------------------------------------------------------------------------------------------
class Clip:
    """pose(t) for t in seconds, 0..T. A loop's pose(T) is its pose(0) again and is not drawn twice. A clip that is not a loop
    starts on the named pose `a` and ends on `b`, both drawn. path(t): how far the whole critter has gone, (x, y) units, for
    the game to move it by; the pose itself stays about the origin."""

    def __init__(self, pose, T, a=None, b=None, loop=False, fps=FPS, fast=(), path=None, note=''):
        self.pose, self.T, self.a, self.b, self.loop, self.fps, self.path, self.note = pose, T, a, b, loop, fps, path, note
        self.fast = [(*f, 30)[:3] for f in fast]                       # [(from, to)] or [(from, to, fps)]: parts drawn faster than the rest
        for f in (fps, *(f[2] for f in self.fast)):
            if TICK / f != int(TICK / f):
                raise ValueError(f'{f} frames a second does not fit the game\'s {TICK}: use 30, 15, 10, 7.5, 6 or 5')
        end, i, self.at = max(2, round(T * TICK)), 0, []
        while i < end:
            self.at.append(i)
            i += min([int(TICK / fps)] + [int(TICK / f) for lo, hi, f in self.fast if lo - 1e-6 <= i / TICK < hi - 1e-6])
        if not loop:
            self.at.append(end)
        self.ticks = [q - p for p, q in zip(self.at, self.at[1:] + ([end] if loop else [end + 1]))]     # how long each is shown
        self.end = end

    def quicker(self, *fast):
        """The same move, with these parts drawn at 30 pictures a second too: where smooth.py finds that it goes in steps."""
        self.__init__(self.pose, self.T, self.a, self.b, self.loop, self.fps, (*self.fast, *fast), self.path, self.note)

    @property
    def n(self):
        return len(self.at)

    def times(self):
        return [i * self.T / self.end for i in self.at]


def mix(a, b, t):
    """Between two poses; every value may be a number or a list of them."""
    if isinstance(t, dict):                                            # a different amount for some of them
        return {k: _mix(a[k], b[k], t.get(k, t.get('*', 0.0))) for k in a}
    return {k: _mix(a[k], b[k], t) for k in a}


def _mix(x, y, t):
    if x is y or t <= 0:
        return x
    if t >= 1:
        return y
    if isinstance(x, (tuple, list, np.ndarray)):
        return tuple(p + (q - p) * t for p, q in zip(x, y))
    return x + (y - x) * t if isinstance(x, (int, float)) else (x if t < 0.5 else y)


def keyed(keys, lag=None, hard=()):
    """keys = [(time, pose)] -> pose(t): through every key on a smooth curve that never overshoots (a value holds still at a
    key where it turns round). lag = {name: seconds}: that value runs late (ears, tail). hard: names that switch, not blend."""
    T = np.array([k[0] for k in keys], float)
    names = list(keys[0][1])
    tracks = {}
    for n in names:
        v = [k[1][n] for k in keys]
        if isinstance(v[0], (str, bool, type(None))) or n in hard:
            tracks[n] = v
            continue
        A = np.array([np.atleast_1d(np.asarray(q, float)) for q in v])
        h = np.diff(T)[:, None]
        s = np.diff(A, axis=0) / h
        m = np.zeros_like(A)
        if len(T) > 2:                                                 # Fritsch-Carlson slopes: monotone between keys
            w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
            ok = s[:-1] * s[1:] > 0
            m[1:-1] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, s[:-1], 1) + w2 / np.where(ok, s[1:], 1)), 0)
        tracks[n] = (A, m, np.ndim(v[0]) > 0)

    def pose(t):
        out = {}
        for n, tr in tracks.items():
            u = t - (lag or {}).get(n, 0.0) * _in_out(t, T[0], T[-1])
            u = min(max(u, T[0]), T[-1])
            i = min(int(np.searchsorted(T, u, 'right')) - 1, len(T) - 2)
            if isinstance(tr, list):
                out[n] = tr[i + 1] if u >= T[-1] else tr[i]
                continue
            A, m, many = tr
            h = T[i + 1] - T[i]
            x = (u - T[i]) / h
            v = ((1 + 2 * x) * (1 - x) ** 2 * A[i] + x * (1 - x) ** 2 * h * m[i] + x * x * (3 - 2 * x) * A[i + 1]
                 + x * x * (x - 1) * h * m[i + 1])
            out[n] = tuple(float(q) for q in v) if many else float(v[0])
        return out
    return pose


def _in_out(t, a, b, r=0.25):
    """The lag fades out at both ends, so a clip still starts and ends exactly on its poses."""
    r = min(r, (b - a) / 3)
    return float(K.ease((t - a) / r) * K.ease((b - t) / r))


# --- the record --------------------------------------------------------------------------------------------------------
def record(s):
    """What clothes, scenes and clicks hang off, as the viewer sees it: x right and y up, in units from the critter's origin
    (between its feet, on the ground). z is nearness, for deciding what goes in front. Angles are as seen by the viewer: yaw 0
    at us and + to screen right, pitch + up, tilt + clockwise."""
    C, r = K.camera(), s.record
    at = lambda p: [round(float(v), 2) for v in C @ K.v3(p)]

    def turn(R):
        Q = C @ R
        f, u = Q[:, 2], Q[:, 1]
        yaw, pitch = math.degrees(math.atan2(f[0], f[2])), math.degrees(math.asin(max(-1, min(1, f[1]))))
        flat = K.rot(yaw, pitch)
        return [round(yaw, 2), round(pitch, 2), round(math.degrees(math.atan2(u @ flat[:, 0], u @ flat[:, 1])), 2)]
    c, rad, R = r['head']
    out = dict(head=at(c) + [round(float(rad[0]), 2)] + turn(R), crown=at(c + R @ K.v3(0, rad[1], 0)), body=at(r['body']),
               feet={k: at(p) + [bool(d)] for k, (p, d) in r['feet'].items()},
               anchors={k: at(p) for k, p in r['anchors'].items()},
               bones={k: [at(p) for p in v] for k, v in r.get('bones', {}).items()})
    for k in ('neck', 'chest', 'grip'):                                 # (place, rotation, radius): a collar, a medal, a held thing
        if r.get(k):
            p, Rk, rk = r[k]
            out[k] = at(p) + [round(float(rk), 2)] + turn(Rk)
    if s.face:                                                         # glasses: where each eye is, how wide it looks, or gone
        out['eyes'] = {}
        for sd, swing, least in K.eye_places(s.face):
            p, ac, n = s.face.spot(sd * s.face.eyes[0], s.face.eyes[1], swing)
            if (C @ n)[2] > -0.1 and not (s.face.gone and s.face.gone(sd)):
                out['eyes']['l' if sd < 0 else 'r'] = at(p) + [round(max(float(np.hypot(*(C @ K.unit(ac))[:2])), least), 2)]
    return out


def along(rec, clip, t):
    """How far the whole critter has gone by now; off the ground, no foot is planted."""
    rec['path'] = [round(float(v), 2) for v in (clip.path(t) if clip.path else (0, 0))]
    if not clip.loop and rec['path'][1] > 0.5:
        for f in rec['feet'].values():
            f[3] = False


# --- drawing clips ------------------------------------------------------------------------------------------------------
def _hash(*parts):
    h = hashlib.sha1()
    for p in parts:
        h.update(p.encode() if isinstance(p, str) else p)
    return h.hexdigest()[:16]


def _tidy(v):
    if isinstance(v, dict):
        return {k: _tidy(q) for k, q in sorted(v.items())}
    if isinstance(v, (list, tuple, np.ndarray)):
        return [_tidy(q) for q in v]
    return round(float(v), 4) if isinstance(v, (int, float, np.number)) and not isinstance(v, bool) else v


def species_of(mod):
    return getattr(mod, 'SPECIES', mod.__name__.split('_')[0])


def out_dir(mod, *more):
    d = '/'.join([K.HERE, 'out', species_of(mod) + ('-old-heads' if K.OLD_HEADS else ''), *more])
    os.makedirs(d, exist_ok=True)
    return d


def _sources(mod):
    names = [mod.__name__, 'kit'] + list(getattr(mod, 'USES', ()))
    return b''.join(open(os.path.join(K.HERE, n + '.py'), 'rb').read() for n in names if n != mod.__name__ or not getattr(mod, 'USES', None))


def _work(job):
    """A few frames, in every look and size, behind the gate."""
    modname, clip, ks, looks, zooms, src = job
    mod = importlib.import_module(modname)
    c, done, todo = mod.CLIPS[clip], [], []
    ts = c.times()
    ready = lambda old, rec, files: old and old['key'] == rec['key'] and all(os.path.exists(f) for *_, f in files) and set(old.get('drawn', [])) >= {f'{lk}x{z}' for lk, z, _ in files}
    for k in ks:                                                        # what is drawn already waits for nobody
        pose = c.pose(ts[k])
        s = mod.model(pose)
        rec = record(s)
        rec['key'] = _hash(json.dumps(_tidy(pose)), src, str(K.MASTER))
        along(rec, c, ts[k])
        files = [(lk, z, out_dir(mod, 'frames', lk, clip, f'x{z}') + f'/{k:03d}.png') for lk in looks for z in zooms]
        old = _old(mod, clip, k)
        if not ready(old, rec, files):
            todo.append((k, s, rec, files, old))
            continue
        now = json.loads(json.dumps({q: rec[q] for q in ('path', 'feet')}))
        if any(old.get(q) != v for q, v in now.items()):                # the same picture on another way along: its record goes with the clip
            old.update(now)
            json.dump(old, open(out_dir(mod, 'frames', '_rec', clip) + f'/{k:03d}.json', 'w'))
        done.append((k, old))
    if not todo:
        return clip, done
    with gate(quiet=True):
        for k, s, rec, files, _ in todo:
            old = _old(mod, clip, k)                                    # another run may have drawn it since
            if ready(old, rec, files):
                done.append((k, old))
                continue
            g = K.solve(s)
            rec['box'] = [round(g.x0, 3), round(g.y1 - g.h / K.MASTER, 3), round(g.x0 + g.w / K.MASTER, 3), round(g.y1, 3)]
            rec['px'] = round(K.PX, 5)
            rec['area'] = round(float(g.hit.sum()) / K.MASTER ** 2)
            same = old and old['key'] == rec['key']
            rec['drawn'] = sorted({f'{lk}x{z}' for lk, z, _ in files} | set(old.get('drawn', []) if same else []))
            for lk in looks:
                im, a = K.master(g, look(mod, lk))
                for l2, z, f in files:
                    if l2 == lk:
                        K.shrink(im, a, K.over(z)).save(f, compress_level=3)
                        if s.over:                                     # what goes over a thing held or worn, as its own picture
                            K.shrink(im, K.layer(g, a, s.over, s.over_front), K.over(z)).save(f[:-4] + '-over.png', compress_level=3)
                        elif os.path.exists(f[:-4] + '-over.png'):    # it had one when it was last drawn
                            os.remove(f[:-4] + '-over.png')
            json.dump(rec, open(out_dir(mod, 'frames', '_rec', clip) + f'/{k:03d}.json', 'w'))
            done.append((k, rec))
    return clip, done


def look(mod, name):
    """A version's colours. `calico-other` is the calico as seen from its other side: the game mirrors a picture to face left, and
    a coat with a patch on one side (Look handed=True) must then be drawn with the patch on the other to stay where it is."""
    if not name.endswith('-other'):
        return mod.LOOKS[name]
    lk = copy.copy(mod.LOOKS[name[:-6]])
    lk.marks = [(c, parts, lambda q, test=test: test(q * np.array([-1, 1, 1], q.dtype))) for c, parts, test in lk.marks]
    return lk


def _old(mod, clip, k):
    try:
        return json.load(open(out_dir(mod, 'frames', '_rec', clip) + f'/{k:03d}.json'))
    except (OSError, ValueError):
        return None


def render(mod, clips, looks=('common',), zooms=(3,), workers=None):
    """Draw these clips; returns {clip: [record of each frame]} and writes frames/<clip>.json."""
    from concurrent.futures import ProcessPoolExecutor
    src = _hash(_sources(mod))
    jobs = []
    for c in clips:
        n = mod.CLIPS[c].n
        jobs += [(mod.__name__, c, list(range(i, min(n, i + 6))), list(looks), list(zooms), src) for i in range(0, n, 6)]
    got = {c: {} for c in clips}
    t0 = time.time()
    with ProcessPoolExecutor(workers or len(SLOTS)) as ex:
        for i, (c, rows) in enumerate(ex.map(_work, jobs)):
            got[c].update(rows)
    out = {}
    for c in clips:
        cl = mod.CLIPS[c]
        out[c] = [got[c][k] for k in range(cl.n)]
        json.dump(dict(ticks=cl.ticks, loop=cl.loop, start=cl.a, end=cl.b, frames=out[c]), open(out_dir(mod, 'frames') + f'/{c}.json', 'w'))
    print(f'drew {sum(len(v) for v in out.values())} frames of {len(clips)} clips in {time.time() - t0:.0f} s', flush=True)
    return out


def recs(mod, clip):
    """The clip's records. It stops if its pictures have been drawn again since: they would be put in the old pictures' places."""
    rs = json.load(open(out_dir(mod, 'frames') + f'/{clip}.json'))['frames']
    late = [k for k, r in enumerate(rs) if (_old(mod, clip, k) or r)['key'] != r['key']]
    if late:
        raise SystemExit(f'{clip}: frames {late[:6]} were drawn again after {clip}.json was written; let the drawing finish')
    return rs


# --- the checks ----------------------------------------------------------------------------------------------------------
def check(mod, clip, rs=None):
    """What a script can see: [fault]. Feet that slide, sizes that jump, kinks, pops, and ends that do not meet."""
    c, rs = mod.CLIPS[clip], rs or recs(mod, clip)
    bad, n = [], len(rs)
    pairs = [(i, (i + 1) % n) for i in range(n if c.loop else n - 1)]
    end = c.path(c.T) if c.path else (0, 0)
    for i, j in pairs:
        a, b, k = rs[i], rs[j], max(1.0, c.ticks[i] / 1.5)           # a longer hold may move further
        wrap = end if j < i else (0, 0)
        go = [b['path'][q] + wrap[q] - a['path'][q] for q in (0, 1)]
        for f, p in a['feet'].items():
            q = b['feet'][f]
            d = math.dist([p[i] - a['body'][i] for i in (0, 1)], [q[i] - b['body'][i] for i in (0, 1)])
            if d > 38 * k:
                bad.append(f'{i}>{j}: foot {f} jumps {d:.0f}')
            if p[3] and q[3]:
                d = math.hypot(q[0] + go[0] - p[0], q[1] + go[1] - p[1])
                if d > 1.5:
                    bad.append(f'{i}>{j}: planted foot {f} slides {d:.1f}')
        if 'area' in a and 'area' in b and abs(b['area'] / a['area'] - 1) > 0.10 * k:
            bad.append(f'{i}>{j}: size jumps {100 * (b["area"] / a["area"] - 1):+.0f}%')
        for nm, P in a['bones'].items():
            P, Q = np.array(P), np.array(b['bones'][nm])
            u, v = (np.diff(q, axis=0) for q in (P, Q))
            u, v = (q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6) for q in (u, v))
            bend = np.degrees(np.arccos(np.clip((u[1:] * u[:-1]).sum(1), -1, 1)))
            if len(bend) and bend.max() > 32:
                bad.append(f'{i}: {nm} bends {bend.max():.0f} deg at joint {int(bend.argmax()) + 1}')
            turn = np.degrees(np.arccos(np.clip((u * v).sum(1), -1, 1)))
            if turn.max() > 40 * k:
                bad.append(f'{i}>{j}: {nm} swings {turn.max():.0f} deg in a frame at bone {int(turn.argmax())}')
    H = np.array([[r['head'][0] + r['path'][0], r['head'][1] + r['path'][1]] for r in rs])
    if n > 5:
        v = np.linalg.norm(np.diff(H, axis=0), axis=1) / np.array(c.ticks[:n - 1]) * 1.5
        for i in range(1, len(v) - 1):
            if v[i] > 6 and v[i] > 3.0 * max(v[i - 1], v[i + 1]):
                bad.append(f'{i}>{i + 1}: the head pops {v[i]:.0f}')
    for e in ('lid_l', 'lid_r') if clip not in getattr(mod, 'DROWSY', ()) else ():
        held = 0
        for i, (t, k) in enumerate(zip(c.times(), c.ticks)):
            held = held + k if 0.3 < c.pose(t).get(e, 0) < 0.8 else 0
            if held > 4:
                bad.append(f'{i}: an eye is left half shut')
                break
    held = 0
    for i, r in enumerate(rs):                                           # passing through in a tenth of a second is a turn of the head
        held = held + c.ticks[i] if 47 < abs(r['head'][4]) < 54 else 0
        if held > 4:
            bad.append(f'{i}: head held at {r["head"][4]:.0f} deg, where the far eye is going')
            break
    P = getattr(mod, 'POSES', {})
    ends = [(c.pose(0), c.pose(c.T), 'loop')] if c.loop else [(c.pose(0), P.get(c.a), f'start, {c.a}')] * (c.a in P) + [(c.pose(c.T), P.get(c.b), f'end, {c.b}')] * (c.b in P)
    for x, y, w in ends:
        g = gap(x, y)
        if g[0] > 0.02:
            bad.append(f'{w}: does not meet ({g[1]} is {g[0]:.2f} out)')
    return bad


def dry(mod, clips):
    n = 0
    for c in clips:
        cl, rs = mod.CLIPS[c], []
        for t in cl.times():
            r = record(mod.model(cl.pose(t)))
            along(r, cl, t)
            rs.append(r)
        n += cl.n
        bad = check(mod, c, rs)
        print(f'{c:26s}{cl.n:4d}  ' + ('clean' if not bad else f'{len(bad)}: ' + ' | '.join(bad[:3])))
    print(f'{len(clips)} clips, {n} frames')


def gap(x, y):
    """The biggest difference between two poses, and in what."""
    out = (0.0, '')
    for k in y:
        a, b = x.get(k), y[k]
        d = 0.0 if a == b else (99.0 if isinstance(b, (str, type(None))) else float(np.abs(np.asarray(a, float) - np.asarray(b, float)).max()))
        out = max(out, (d, k))
    return out


# --- looking at it ----------------------------------------------------------------------------------------------------------
def _font(px):
    for f in ('segoeui.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(f, px)
        except OSError:
            pass
    return ImageFont.load_default()


def frame_png(mod, clip, k, look='common', zoom=3):
    return Image.open(out_dir(mod, 'frames', look, clip, f'x{zoom}') + f'/{k:03d}.png').convert('RGBA')


def view(rs, zoom, moving=False, pad=8):
    """The box, in units, that holds every frame."""
    b = np.array([r['box'] for r in rs]) + (np.array([[r['path'][0], r['path'][1]] * 2 for r in rs]) if moving else 0)
    return b[:, 0].min() - pad, min(b[:, 1].min(), -12) - 4, b[:, 2].max() + pad, b[:, 3].max() + pad


def paste(onto, im, r, box, zoom, at=(0, 0), moving=False, alpha=1.0):
    s = K.PX * zoom
    dx, dy = r['path'] if moving else (0, 0)
    if alpha < 1:
        im = im.copy()
        im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    x, y = at[0] + round((r['box'][0] + dx - box[0]) * s), at[1] + round((box[3] - r['box'][3] - dy) * s)
    onto.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))


def contact(mod, clip, look='common', zoom=3, wide=1900, bg=NIGHT, every=1, save=True):
    """Every frame, numbered, on one sheet (and the ground line under each)."""
    rs = recs(mod, clip)
    ks = list(range(0, len(rs), every))
    box, s = view(rs, zoom), K.PX * zoom
    w, h = int((box[2] - box[0]) * s), int((box[3] - box[1]) * s)
    cols = max(1, min(len(ks), wide // w))
    sh = Image.new('RGBA', (cols * w, math.ceil(len(ks) / cols) * h), bg + (255,))
    d, f = ImageDraw.Draw(sh), _font(9 + 3 * zoom)
    ink = (170, 160, 185, 255) if sum(bg) < 380 else (110, 90, 80, 255)
    for i, k in enumerate(ks):
        x, y = i % cols * w, i // cols * h
        gy = y + round(box[3] * s)
        d.line((x + 6, gy, x + w - 6, gy), fill=ink[:3] + (70,))
        paste(sh, frame_png(mod, clip, k, look, zoom), rs[k], box, zoom, (x, y))
        d.text((x + 4, y + 2), str(k), fill=ink, font=f)
    if save:
        p = out_dir(mod, 'frames') + f'/{clip}-{look}-x{zoom}.png'
        sh.save(p)
        return p
    return sh


def onion(mod, clip, look='common', zoom=3, every=3, bg=NIGHT):
    """Frames laid over each other along the way it goes, the last one solid: the arcs show."""
    rs = recs(mod, clip)
    box, s = view(rs, zoom, True), K.PX * zoom
    sh = Image.new('RGBA', (int((box[2] - box[0]) * s), int((box[3] - box[1]) * s)), bg + (255,))
    ks = list(range(0, len(rs), every))
    if ks[-1] != len(rs) - 1:
        ks.append(len(rs) - 1)
    for i, k in enumerate(ks):
        paste(sh, frame_png(mod, clip, k, look, zoom), rs[k], box, zoom, (0, 0), True, 1.0 if k == ks[-1] else 0.30 + 0.35 * i / len(ks))
    p = out_dir(mod, 'frames') + f'/{clip}-{look}-onion.png'
    sh.save(p)
    return p


def film(mod, rows, name, look='common', zoom=3, bg=NIGHT, size=(900, 560), fps=60, label=True):
    """One film of clips played end to end, moving along by each clip's path, with the real size in the corner.
    rows = [clip] or [(clip, times over)] or (clip, times, caption)."""
    rows = [(r, 1, r) if isinstance(r, str) else (*r, r[0])[:3] if len(r) == 2 else r for r in rows]
    path = out_dir(mod, 'film') + f'/{name}.mp4'
    s, ground = K.PX * zoom, size[1] - 70
    f, small = _font(22), _font(14)
    zooms = sorted({zoom} | ({1} if os.path.exists(out_dir(mod, 'frames', look, rows[0][0], 'x1') + '/000.png') else set()))
    shots, x, y = [], 0.0, 0.0
    for clip, times, cap in rows:
        c, rs = mod.CLIPS[clip], recs(mod, clip)
        end = c.path(c.T) if c.path else (0, 0)
        for _ in range(times):
            for k, r in enumerate(rs):
                last = (not c.loop) and k == len(rs) - 1
                shots.append((clip, k, r, x, y, cap, 0 if last else c.ticks[k] / TICK))
            x, y = x + end[0], y + end[1]
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{size[0]}x{size[1]}', '-r', str(fps), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '2', '-crf', '18', '-pix_fmt', 'yuv420p', path]
    with gate():
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        t, shown, cache = 0.0, 0, {}
        cam = 0.0
        for clip, k, r, ox, oy, cap, dur in shots:
            t += dur
            want = round(t * fps)
            if want <= shown:
                continue
            im = Image.new('RGBA', size, bg + (255,))
            d = ImageDraw.Draw(im)
            d.line((0, ground, size[0], ground), fill=(96, 86, 112, 255))
            px, py = ox + r['path'][0], oy + r['path'][1]
            cam += (px - cam) * 0.10 if abs(px - cam) < 160 else (px - cam) * 0.3
            for m in range(-3, 12):                                  # posts along the ground, so its travel shows
                gx = size[0] / 2 + ((m * 120 - cam) % 1200 - 120) * s * 0.8
                d.line((gx, ground, gx, ground + 6), fill=(96, 86, 112, 255))
            for z in zooms:
                q = cache.get((clip, k, z)) or frame_png(mod, clip, k, look, z)
                sz = K.PX * z
                cx, gy = (size[0] / 2, ground) if z == zoom else (size[0] - 90, 120)
                X, Y = round(cx + (r['box'][0] + (px - cam if z == zoom else 0)) * sz), round(gy - (r['box'][3] + py) * sz)
                im.alpha_composite(q, (max(0, min(X, size[0] - 1)), max(0, Y)), (max(0, -X), max(0, -Y)))
            if label:
                d.text((16, 12), cap, fill=(235, 226, 240, 255), font=f)
                d.text((16, 42), f'{clip} {k}', fill=(150, 140, 165, 255), font=small)
            raw = im.convert('RGB').tobytes()
            for _ in range(want - shown):
                pr.stdin.write(raw)
            shown = want
        pr.stdin.close()
        pr.wait()
    return path


def main():
    args = [a for a in sys.argv[1:]]
    opt = lambda n, d: args.pop(args.index(n) + 1) if n in args and args.index(n) + 1 < len(args) else d
    looks, zooms, name = opt('--looks', 'common').split(','), [int(z) for z in opt('--zoom', '3').split(',')], opt('--film', None)
    args = [a for a in args if not a.startswith('--')]
    mod = importlib.import_module(args[0])
    clips = args[1:] or list(mod.CLIPS)
    if '--dry' in sys.argv:
        return dry(mod, clips)
    if '--far' in sys.argv:
        import kit_remote
        kit_remote.render(args[0], species_of(mod), clips, looks, zooms, '--quick' in sys.argv)
        rs = {c: recs(mod, c) for c in clips}
    else:
        rs = render(mod, clips, looks, zooms)
    if '--draw' in sys.argv:
        return
    for c in clips:
        bad = check(mod, c, rs[c])
        print(f'{c}: {len(rs[c])} frames, ' + ('clean' if not bad else f'{len(bad)} faults: ' + '; '.join(bad[:8])))
        print('  ', contact(mod, c, looks[0], max(zooms)))
    if name:
        print('  ', film(mod, clips, name, looks[0], max(zooms)))


if __name__ == '__main__':
    main()
