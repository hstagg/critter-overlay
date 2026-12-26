"""Moving the duckling and the turtle: clips made of keys, with everything that trails worked out by springs.

A clip starts on one resting pose and ends on one (they may be the same), so any two clips that share a rest join with no
cut. Between them it is keys: K(time, channel=value, ...). Each channel runs through its own keys on a smooth curve that
never overshoots them, flat at every turning point; two equal keys in a row are a hold. A channel with no key at the start
or end takes the rest's value there. On top of the keys a clip may add a function of time (a shiver, a waddle).

What trails is not keyed: the duckling's tuft and the turtle's seedling hang on springs from the head or shell, stepped
finely, so they lag, overshoot and settle by themselves (after()).
"""
import bisect
import functools
import math

import numpy as np

import duckling_model
import turtle_model
from duckling_forms import pose_puffs, rx, ry, rz

FPS = 30                                     # the game's clock; for_kit() says which clips are drawn at half of it or less
TAU = 2 * math.pi


def K(t, **v):
    return (float(t), v)


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def env(t, a, b, up=0.2, down=0.2):
    """0 before a, 1 between, 0 after b, eased in over `up` and out over `down`."""
    return smooth((t - a) / max(up, 1e-6)) * smooth((b - t) / max(down, 1e-6))


@functools.lru_cache(maxsize=None)
def _slopes(ts, vs):
    """The two rows of bytes, as plain numbers, with the slope at each."""
    ts, vs = np.frombuffer(ts).tolist(), np.frombuffer(vs).tolist()
    n = len(ts)
    h = [b - a for a, b in zip(ts, ts[1:])]
    d = [(b - a) / q if q else 0.0 for a, b, q in zip(vs, vs[1:], h)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    return ts, vs, h, m


def curve(ts, vs, t):
    """A monotone cubic through (ts, vs): no overshoot, flat at peaks and holds, flat at both ends."""
    ts, vs, h, m = _slopes(np.asarray(ts, float).tobytes(), np.asarray(vs, float).tobytes())
    if t <= ts[0]:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    i = bisect.bisect_right(ts, t) - 1
    u = (t - ts[i]) / h[i]
    return ((1 + 2 * u) * (1 - u) ** 2 * vs[i] + u * (1 - u) ** 2 * h[i] * m[i]
            + u * u * (3 - 2 * u) * vs[i + 1] + u * u * (u - 1) * h[i] * m[i + 1])


def go_from(T, v):
    """The way gone while setting off: from rest to v units a second at T."""
    return lambda t: v * t * t / (2 * T)


def stop_in(T, v):
    """And while pulling up: from v to rest at T."""
    return lambda t: v * (t - t * t / (2 * T))


def hauled(clip, n=240):
    """How far a climber that goes in heaves has got at each moment: as far as its planted feet have gone back under it."""
    P = [[_get(clip.species, clip.raw(i * clip.T / n), f) for f in FEET[clip.species]] for i in range(n)]
    P.append(P[0])
    d = [0.0]
    for a, b in zip(P[:-1], P[1:]):
        g = [q[0] - p[0] for p, q in zip(a, b) if p[2] < 0.5 and q[2] < 0.5]
        d.append(d[-1] + (float(np.median(g)) if g else 0.0))
    d = np.array(d)
    return lambda t: d[-1] * math.floor(t / clip.T) + float(np.interp(t % clip.T, np.linspace(0, clip.T, n + 1), d))


FEET = {'duckling': ('l', 'r'), 'turtle': ('fr', 'bl', 'fl', 'br')}


def _get(sp, p, f):
    """A foot on the page's floor: (x, z, how high)."""
    if sp == 'turtle':
        return p[f + 'x'], p[f + 'z'], p[f + 'y']
    sd = 1 if f == 'l' else -1
    q = ry(p['fyaw']) @ np.array([sd * p[f + 'o'], 0, p[f + 'a']])
    return p['x'] + q[0], p['z'] + q[2], p[f + 'u']


def _put(sp, p, f, x, z, up):
    if sp == 'turtle':
        p[f + 'x'], p[f + 'z'], p[f + 'y'] = x, z, up
        return
    q = ry(p['fyaw']).T @ np.array([x - p['x'], 0, z - p['z']])
    p[f + 'o'], p[f + 'a'], p[f + 'u'] = float(q[0]) * (1 if f == 'l' else -1), float(q[2]), up


class Clip:
    def __init__(self, species, name, T, start, end=None, keys=(), add=None, loop=False, story='', fx=None, path=None, still=0, course=None, way=None):
        self.species, self.name, self.T, self.loop = species, name, float(T), loop
        self.model = {'duckling': duckling_model, 'turtle': turtle_model}[species]
        self.start = dict(self.model.REST, **start)
        self.end = dict(self.model.REST, **(end if end is not None else start))
        self.add, self.story, self.fx, self.path = add, story, fx, path
        self.way = way                          # its way along and up, (x, y) at a moment, for a clip that leaves the floor: its feet are left to its keys
        self.course = course                    # which way a walk goes, if not the way its rest faces
        self.still = still                      # a rest: this many drawings, played there and back, nothing trailing
        self.ch = {}
        used = {c for _, v in keys for c in v} | {c for c in self.start if self.start[c] != self.end[c]}
        for c in used:
            ks = sorted((t, float(v[c])) for t, v in keys if c in v)
            if not ks or ks[0][0] > 0:
                ks = [(0.0, self.start[c])] + ks
            if ks[-1][0] < self.T:
                ks = ks + [(self.T, self.end[c])]
            if not loop:                                             # it starts and ends on its rests exactly, whatever a key there says
                ks = [(t, self.start[c] if t < 1e-6 else self.end[c] if t > self.T - 1e-6 else v) for t, v in ks]
            else:
                ks = [(t, ks[0][1] if t > self.T - 1e-6 else v) for t, v in ks]
            ks = [k for i, k in enumerate(ks) if i + 1 == len(ks) or ks[i + 1][0] - k[0] > 1e-4]     # two keys at once: the later one
            self.ch[c] = (np.array([k[0] for k in ks]), np.array([k[1] for k in ks]))
        self._lag = self._feet = None
        self.prev = self.next = None            # the loop this comes out of, and the one it runs into (link() finds them)

    def raw(self, t):
        if self.loop:
            t = t % self.T
        p = dict(self.start)
        for c, (ts, vs) in self.ch.items():
            p[c] = float(curve(ts, vs, t))
        if self.add:
            was = dict(p)
            self.add(t, p)
            if not self.loop:                                        # what is added is let go of at both ends, for the same reason
                k = smooth(t / 0.06) * smooth((self.T - t) / 0.12)
                if k < 1:
                    p = {c: was[c] + (v - was[c]) * k if isinstance(v, float) and c in was else v for c, v in p.items()}
        return p

    def n(self):
        return max(1, int(round(self.T * FPS))) + (0 if self.loop else 1)

    def times(self):
        n = self.n()
        return [k * self.T / (n if self.loop else n - 1) for k in range(n)]

    def after(self):
        """The springs, run once over the whole clip."""
        if self._lag is not None:
            return self._lag
        H = 1 / 240
        turns = 3 if self.loop else 1
        k = max(1, int(round(self.T / H)))
        h = self.T / k
        pos = vel = None
        out = np.zeros((k + 1, 2))
        w, z = (15.0, 0.30) if self.species == 'duckling' else (17.0, 0.22)
        for r in range(turns):
            for i in range(k + 1):
                if self.loop and i == k:
                    out[k] = out[0]
                    break
                p = self.raw(i * h)
                a, R = anchor(self.species, p)
                if pos is None:
                    pos, vel = a.copy(), np.zeros(3)
                acc = -w * w * (pos - a) - 2 * z * w * vel
                vel = vel + acc * h
                pos = pos + vel * h
                out[i] = (R.T @ (pos - a))[[0, 2]]
        if self.species == 'duckling':                               # its tuft, in degrees, no faster than the eye can follow
            out, most = 27 * np.tanh(out * (1.6, -1.6) / 27), 330 * h
            for r in range(turns):
                now = out[-1].copy() if self.loop and r else out[0].copy()
                for i in range(k + 1):
                    now += np.clip(out[i] - now, -most, most)
                    out[i] = now
        self._lag = out
        return out

    # Keys say where the feet belong under the body; on the ground a foot can only stay or step. So over a clip that is not a
    # loop: a foot that is down stays exactly where it is on the floor until it belongs somewhere else by more than NEAR units,
    # and then goes there in one short step, one foot at a time. (Feet in the air are left to the keys.)
    NEAR, STEP, HZ = 3.5, 0.13, 120

    def planted(self):
        if self._feet is not None:
            return self._feet
        n = int(round(self.T * self.HZ)) + 1
        way = self.path if callable(self.path) else (lambda t: 0.0)
        a = math.radians(self.end['yaw'] if self.course is None else self.course)
        P = [self.raw(i * self.T / (n - 1)) for i in range(n)]
        gone = np.array([way(i * self.T / (n - 1)) for i in range(n)])[:, None] * np.array([[-math.sin(a), math.cos(a)]])
        L = max(3, int(self.STEP * self.HZ))
        busy, out = np.zeros(n, bool), {}
        for f in FEET[self.species]:
            G = np.array([_get(self.species, p, f) for p in P])
            q, up = G[:, :2] + gone, G[:, 2].copy()
            down, w = (up < 0.5) & np.array([p.get(f + 'e', 1.0) > 0.75 for p in P]), q.copy()     # a foot drawn half in is not standing on anything
            runs, i = [], 0
            while i < n:
                j = i
                while j + 1 < n and down[j + 1] == down[i]:
                    j += 1
                if down[i]:
                    runs.append((i, j))
                i = j + 1
            for r, (i0, i1) in enumerate(runs):
                last = i1 == n - 1
                here = q[i0] if i0 == 0 else q[i1 if last and i1 - i0 < self.HZ * 0.35 else min(i1, i0 + int(0.12 * self.HZ))]
                land, i = here.copy(), i0
                while i <= i1:
                    off = np.linalg.norm(q[i:i1 + 1] - here, axis=1)
                    k = np.nonzero(off > (40.0 if self.loop else self.NEAR))[0]
                    if not len(k):
                        w[i:i1 + 1] = here
                        break
                    s = i + int(k[0])
                    e = s + int(0.30 * self.HZ)                         # where it is going: as far as it gets while it steps and a little on
                    s = max(i, min(s, i1 - L))
                    while s + L < i1 and busy[s:s + L].any():
                        s += 1
                    m = min(L, i1 - s)
                    e = max(e, s + m)
                    to = q[i1] if i1 - e < int(0.2 * self.HZ) else q[e]
                    w[i:s] = here
                    if m < 2:
                        w[s:i1 + 1] = q[s:i1 + 1]
                        break
                    u = np.arange(m + 1) / m
                    w[s:s + m + 1] = here + (to - here) * (u ** 3 * (10 - 15 * u + 6 * u * u))[:, None]
                    up[s:s + m + 1] = np.sin(np.pi * u) ** 0.55 * min(9.0, 3.5 + 0.25 * np.linalg.norm(to - here))
                    busy[s:s + m + 1] = True
                    here, i = to, s + m + 1
                if last:                                                # the last few units, too few for a step: over the whole of the rest of it
                    m = min(i1 - i0, int(0.4 * self.HZ))
                    if m > 0 and np.linalg.norm(q[i1] - w[i1]) > 1e-6:
                        u = np.arange(m + 1) / m
                        w[i1 - m:i1 + 1] += (q[i1] - w[i1]) * (u * u * (3 - 2 * u))[:, None]
                if r and runs[r - 1][1] < i0:                            # the flight before it joins the two places
                    j0 = runs[r - 1][1]
                    u = (np.arange(j0 + 1, i0) - j0) / (i0 - j0)
                    s = (u * u * (3 - 2 * u))[:, None]
                    w[j0 + 1:i0] = q[j0 + 1:i0] + (w[j0] - q[j0]) * (1 - s) + (land - q[i0]) * s
                elif not r and i0 > 0:
                    u = np.arange(i0) / i0
                    w[:i0] = q[:i0] + (land - q[i0]) * (u * u * (3 - 2 * u))[:, None]
            if runs and runs[-1][1] < n - 1:                            # and one that ends in the air comes back to its keys
                j0 = runs[-1][1]
                u = (np.arange(j0 + 1, n) - j0) / (n - 1 - j0)
                w[j0 + 1:] = q[j0 + 1:] + (w[j0] - q[j0]) * (1 - u * u * (3 - 2 * u))[:, None]
            out[f] = np.column_stack([w - gone, up])
        self._feet = out
        return out

    def stand(self, p, t):
        if self.path and self.loop or self.still or self.way:
            return p
        for f, w in self.planted().items():
            i = min(max(t, 0) / self.T, 1) * (len(w) - 1)
            k = min(int(i), len(w) - 2)
            _put(self.species, p, f, *(float(v) for v in w[k] + (w[k + 1] - w[k]) * (i - k)))
        return p

    def pose(self, t):
        if self.still:
            u = 1 - abs((t % self.T) / self.T * 2 - 1)
            return self.raw(round(u * (self.still - 1)) / (self.still - 1) * self.T / 2)
        p = self.stand(self.raw(t), t)
        if self.fx and t < self.T - 1e-6:
            p['drops' if self.name.startswith('splash') else 'puff'] = self.fx(t, p)
        L = self.after()
        x, y = L[min(len(L) - 1, int(round((t % self.T if self.loop else min(t, self.T)) / self.T * (len(L) - 1))))]
        if not self.loop:                                            # handed over at both ends: to the loop's own swing there, or to rest
            k = smooth((self.T - t) / 0.12)
            x, y = np.array([x, y]) * k + (1 - k) * (self.next.after()[0] if self.next else 0)
            if self.prev:
                k = smooth(t / 0.12)
                x, y = np.array([x, y]) * k + (1 - k) * self.prev.after()[0]
        lim = lambda v: 42 * math.tanh(float(v) / 42)
        if self.species == 'duckling':
            p['ts'] += float(x)
            p['tf'] += float(y)
            shut = lambda q: q.get('happy', 0) > 0.5 or q.get('eyes', 1) < 0.26 and self.name != 'peck_ground'      # a peck may snap
            if not shut(p) and any(0 <= t + d <= self.T and shut(self.raw(t + d)) for d in (-1 / 30, 1 / 30)):
                p['eyes'] = min(p['eyes'], 0.62)                      # into a smile or a blink and out of it through one half-shut drawing
        else:
            p['spr'] = p.get('spr', 0.0) + lim(-x * 4.0)
        return p


def anchor(species, p):
    """The top of what the springs hang from, in space, and its axes."""
    if species == 'duckling':
        R = ry(p['hyaw']) @ rx(p['hpitch']) @ rz(-p['hroll'])
        return np.array([p['x'], p['hu'], p['z']]) + ry(p['yaw']) @ np.array([p['bl'] + p['hl'], 0, p['bf'] + p['hf']]) + R @ np.array([0, 100.0, 0]), R
    c = np.array([p['x'], p['y'], p['z']])
    R = ry(p['yaw']) @ rx(p['pitch']) @ rz(-p['roll'])
    return c + R @ np.array([0, 135.0, 0]), R


def meet(before, loop, after=None):
    """Clips built to run into and out of a loop's plain pose meet it on its first drawing instead, whatever that has added."""
    first = loop.raw(0.0)
    for c, end in ((before, True), (after, False)):
        if c is None:
            continue
        old = c.end if end else c.start
        for k, v in first.items():
            if isinstance(v, (int, float)) and abs(v - old.get(k, v)) > 1e-9:
                ts, vs = c.ch.get(k) or (np.array([0.0, c.T]), np.array([c.start[k], c.end[k]], float))
                vs = vs.astype(float)
                vs[-1 if end else 0] = v
                c.ch[k] = ts, vs
        if end:
            c.end = dict(first)
        else:
            c.start = dict(first)


def link(clips):
    """Find what runs into which loop, by their poses, so that what trails is handed over with the rest."""
    at = lambda p: {k: v for k, v in p.items() if isinstance(v, (int, float))}
    same = lambda p, q: all(abs(v - q.get(k, v)) < 0.5 for k, v in at(p).items())
    loops = [(c, c.raw(0.0)) for c in clips.values() if c.loop and not c.still]
    for c in clips.values():
        if not c.loop:
            c.prev = next((q for q, p in loops if same(c.start, p)), None)
            c.next = next((q for q, p in loops if same(c.end, p)), None)


def for_kit(clips, poses, fast, model, reach):
    """These clips as the kit's (kit_out.Clip): each at 30, 15 or (resting) 7.5 a second, its ends named where they are named
    poses, and its way along as the viewer sees it. fast: names, or beginnings ending in *, that need all 30.
    reach: {'sniff-a', or 'sniff' for both halves: how far its origin stands from the line where the two meet}."""
    from kit import CAM_PITCH
    from kit_out import Clip as Out
    link(clips)
    down = math.sin(math.radians(CAM_PITCH))
    known = {k: dict(model.REST, **v) for k, v in poses.items()}

    def name(p):
        return next((k for k, v in known.items() if all(abs(p[c] - v[c]) < 1e-6 for c in v if not isinstance(v[c], tuple))), None)
    out = {}
    for n, c in clips.items():
        fps = 7.5 if c.still else 30 if c.path or c.way or any(n == f or (f[-1] == '*' and n.startswith(f[:-1])) for f in fast) else 15
        T = max(2, round(c.T * fps)) / fps                           # whole frames; the clip is stretched the hair it takes
        way = (lambda t, f=c.way, k=c.T / T: f(t * k)) if c.way else None
        if c.path:
            a = math.radians(c.start['yaw'] if c.course is None else c.course)
            go = (0.0, 1.0) if c.start.get('wall') else (math.sin(a), -math.cos(a) * down)
            if abs(go[0]) > 0.97:                                    # as good as side on: along the floor, not off it
                go = (go[0], 0.0)
            f = c.path if callable(c.path) else (lambda t, v=c.path: v * t)
            way = lambda t, f=f, k=c.T / T, go=go: (f(t * k) * go[0], f(t * k) * go[1])
        pose = lambda t, c=c, k=c.T / T: c.pose(t * k)
        if c.still and c.start.get('eyes', c.start.get('eyel', 0)) > 0.9:        # awake and still: one blink a loop
            pose = lambda t, f=pose, a=round(0.72 * T * fps) / fps, e=[q for q in ('eyes', 'eyel', 'eyer') if q in c.start]: {**f(t), **({q: 0.0 for q in e} if abs(t - a) < 0.4 / 7.5 else {})}
        scene = n.split('-')
        far = reach.get(f'{scene[0]}-{scene[-1]}', reach.get(scene[0]))
        if far and way and scene[0] == 'sit_together':                   # it starts further off and comes nearer itself
            far += round(way(T)[0])
        out[n] = Out(pose, T, name(c.raw(0.0) if c.loop else c.start), name(c.raw(0.0) if c.loop else c.end), loop=c.loop, fps=fps, path=way,
                     note=(f'reach {far}. ' if far else '') + c.story)
    return out


# --- how high it is, for the game ---------------------------------------------------------------------------------------------------------
FLIGHT = 137.0                              # units it flies over the floor: 46 px at real size


def flying(clips, up, down):
    """Its height in take_off and fly_down is the way the whole critter goes, which the game keeps count of. up: (from, to) in take_off; down: touching
    the floor again in fly_down, faster and faster."""
    clips['take_off'].path = lambda t: (0.0, FLIGHT * smooth((t - up[0]) / (up[1] - up[0])))
    clips['fly_down'].path = lambda t: (0.0, -FLIGHT * min(1.0, t / down) ** 2)


def level(clip):
    """It goes along the floor and nowhere else."""
    along = clip.path
    clip.path = lambda t: (along(t)[0], 0.0)


def lofted(clip, feet, others, gain):
    """The same jump, but its height is the way the whole critter goes and not in its pose, and `gain` times as high."""
    pose = clip.pose

    def high(t):
        p = pose(t)
        return max(0.0, min(p[f] for f in feet))

    def low(t):
        p, a = dict(pose(t)), high(t)
        return dict(p, **{k: p[k] - a for k in (*feet, *others)}) if a else p
    clip.pose, clip.path = low, lambda t: (0.0, gain * high(t))
