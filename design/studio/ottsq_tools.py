"""What the otter's and the squirrel's clips share: breath at rest, a walk, and paws carried with the body."""
import math

import numpy as np

import kit as K
from kit import ease
from kit_act import act, add, both, brisk, bump
from kit_out import Clip, keyed
from transition import steady

TAU, SIN9 = 2 * math.pi, math.sin(math.radians(K.CAM_PITCH))


def but(p, **k):
    return {**p, **k}


def breathe(T, n=1, head=1.8, hands=1.0, up=1.0):
    """n breaths in T: in quicker than out; the head and any paws held to the chest ride on it, a little late."""
    def one(t):
        u = (t * n / T) % 1.0
        return 0.5 - 0.5 * math.cos(math.pi * u / 0.42) if u < 0.42 else 0.5 + 0.5 * math.cos(math.pi * (u - 0.42) / 0.58)

    def f(t):
        v, w = one(t), one(t - 0.03 * T / n)
        w0 = w - one(-0.03 * T / n)
        return dict(breath=v, chest=(0, up * v, 0), head=(0, head * w0, 0), fl=(0, hands * v, 0.5 * hands * v), fr=(0, hands * v, 0.5 * hands * v))
    return f


def sway(T, a=6.0, n=1, lift=0.0):
    """The tail's slow swing, from the root out; still at both ends of the loop."""
    def f(t):
        w = lambda d: math.sin(TAU * n * t / T - d) + math.sin(d)
        return dict(tail_w=tuple(a * k * w(d) for k, d in ((0.15, 0), (0.4, 0.4), (0.8, 0.9), (1.3, 1.5))),
                    tail=tuple(lift * k * w(d) for k, d in ((0.1, 0.3), (0.4, 0.8), (0.8, 1.3), (1.4, 1.9))))
    return f


def rest(pose, *more):
    return lambda t: add(dict(pose), both(*more)(t))


def move(T, keys, steps=None, path=None, lag=None, over=None, own=None):
    """act(), and own = {paw: [(from, to, seconds to blend)]}: while a paw is off the ground it goes with the body, where the
    keys put it, and is not left hanging where it was in the world."""
    f = act(T, keys, steps, path, lag)
    full, cur = [], {}
    for t, d in keys:
        cur = {**cur, **d}
        full.append((t, cur))
    body = keyed(full if full[-1][0] >= T else full + [(T, cur)], lag)
    end = full[-1][1]
    tiptoe = {n: max([z for _, z, _ in (steps or {}).get(n, [])], default=0.0) for n in ('fl', 'fr', 'bl', 'br') if n in end and abs(end[n][1]) <= 1 and abs(end[n + '_p']) > 0.5}
    tiptoe = {n: land for n, land in tiptoe.items() if land < T - 0.02 and (steps or {}).get(n)}

    def pose(t):
        b = f(t)
        for n, spans in (own or {}).items():
            q = body(t)
            for a, z, r in spans:
                if a <= t <= z:
                    w = (1.0 if a <= 0 else float(ease((t - a) / r))) * (1.0 if z >= T else float(ease((z - t) / r)))
                    b[n] = tuple(v + (u - v) * w for v, u in zip(b[n], q[n]))
                    for k in ('_p', '_w'):
                        b[n + k] += (q[n + k] - b[n + k]) * w
        for n, land in tiptoe.items():                                     # act() leaves a paw that has landed flat: this one ends up on its toes
            if t > land:
                foot, goal, was = OTTER_FOOT[n[0]], end[n + '_p'], b[n + '_p']
                a = was + (goal - was) * smooth((t - max(T - 0.12, land)) / min(0.12, T - land))
                b[n + '_p'], b[n] = a, (b[n][0], b[n][1], b[n][2] + on_toes(a, foot) - on_toes(goal, foot))
        return add(b, over(t)) if over else b
    return pose


def footed(T, keys, steps, path=None, lag=None, **k):
    """move(), for an otter between its gaits: a paw in the air is held clear of the floor by as much as it is tipped."""
    f = move(T, keys, steps, path, lag, **k)

    def pose(t):
        b = f(t)
        for n, spans in steps.items():
            for u, high in (((t - p) / (q - p), h) for p, q, h in spans if p < t < q):
                foot = OTTER_FOOT[n[0]]                                      # and it comes down on to its place, not forward along the floor to it
                late = 0.45 * high * math.sin(math.pi * max(0.0, (u - 0.5) / 0.5))
                b[n] = (b[n][0], b[n][1] + late + clear(b[n + '_p'], foot), b[n][2] + on_toes(b[n + '_p'], foot))
        return b
    return pose


HANDS = {'fl': [(-1, 99, 0.1)], 'fr': [(-1, 99, 0.1)]}                     # held to the chest all through


OTTER_FOOT = dict(b=(8.0, 4.0, 17.0), f=(7.5, 4.0, 14.0))                  # an otter's feet, as otter_model.py draws them, for on_toes


def swing(v, z0, z1, back):
    """From where a paw lifts to where it lands. It leaves the ground, and meets it, going back at the ground's own pace (`back`, for the whole swing):
    so it goes straight up off its toes, and does not skim forward along the floor."""
    s, r = v * v * (3 - 2 * v), v * (1 - v)
    return z0 + (z1 - z0) * s - back * (r * (1 - v) - r * v)


def paw(p, n, q, v, x, z0, z1, back, lift, out, roll):
    """One paw: q through its time on the ground (or None), or v through the air. It rolls up over its toes before it goes."""
    f = n[0]
    off = -roll[f]
    if q is not None:
        a = off * smooth((q - (0.62 if f == 'b' else 0.74)) / (0.38 if f == 'b' else 0.26))
        p[n], p[n + '_p'] = (x, 0.0, z0 + (z1 - z0) * q + on_toes(a, OTTER_FOOT[f])), a
        return
    toe, up, a = on_toes(off, OTTER_FOOT[f]), math.sin(math.pi * v), float(np.interp(v, (0, 0.16, 0.5, 0.78, 1.0), (off, off * 1.3, off * 0.5, 13.0, 0.0)))
    p[n] = (x * (1 + out * up), lift[f] * max(0.0, up) ** 0.8 + clear(a, OTTER_FOOT[f]), swing(v, z0 + toe, z1, back))
    p[n + '_p'] = a


def clear(pitch, foot):
    """How high a foot's place is when it is tipped up on its toes, or back on its heel, and only just touches the floor."""
    (h, mid, long), a = foot, math.radians(pitch)
    return math.hypot(h * math.cos(a), long * math.sin(a)) - h * math.cos(a) - mid * math.sin(a)


def smooth(v):
    v = min(1.0, max(0.0, v))
    return v * v * (3 - 2 * v)


ROLL = dict(f=26.0, b=40.0)


def feet_at(u, order, duty, travel, mids, lift, wide, roll=ROLL):
    """The four paws at phase u of a walk: {fl: place, fl_p: pitch, ...}. On the ground each goes straight back at one speed."""
    p = {}
    for n, ph in order.items():
        q, f = (u + ph) % 1.0, n[0]
        x, m = wide[f] * (1 if n[1] == 'l' else -1), mids[f]
        if q < duty - 1e-9:
            paw(p, n, q / duty, None, x, m + travel / 2, m - travel / 2, 0, lift, 0, roll)
        else:
            paw(p, n, None, (q - duty) / (1 - duty), x, m - travel / 2, m + travel / 2, travel * (1 - duty) / duty, lift, 0.14, roll)
    return p


def bound_feet(u, down, stride, wide, lift, roll=ROLL):
    """The paws at phase u of a bound. down = {paw: (lands, lifts, where it lands)}, phases; hind paws swing outside the fore."""
    p = {}
    for n, (a, b, z) in down.items():
        x = wide[n[0]] * (1 if n[1] == 'l' else -1)
        k, d = (u - a) % 1.0, b - a
        if k < d - 1e-9:
            paw(p, n, k / d, None, x, z, z - stride * d, 0, lift, 0, roll)
        else:
            paw(p, n, None, (k - d) / (1 - d), x, z - stride * d, z, stride * (1 - d), lift, 0.35 if n[0] == 'b' else 0.0, roll)
    return p


# A paw in the air in a bound: (share of the swing, height, how far through from where it lifted to where it lands, pitch).
FORE = ((0.0, 0, 0.0, 0), (0.13, 22, 0.30, -46), (0.30, 42, 0.90, -30), (0.52, 48, 1.75, 10), (0.74, 40, 1.95, 26), (0.89, 20, 1.60, 16), (1.0, 0, 1.0, 0))   # up and forward at once, clear of the hind feet; thrown out past its mark; comes back to it
HIND = ((0.0, 0, 0.0, -58), (0.04, 12, -0.02, -70), (0.10, 21, -0.07, -88), (0.30, 32, -0.13, -116), (0.55, 46, 0.16, -92), (0.77, 34, 0.74, -36), (0.92, 13, 1.02, -4), (1.0, 0, 1.0, 0))   # trails out behind, soles up, and comes through under the belly late, once the fore paws have done their work


def ring(table, u):
    """A smooth line round through even steps of a phase."""
    n = len(table)
    c = np.fft.rfft(np.asarray(table, float)) / n
    w = np.exp(2j * math.pi * (u % 1.0) * np.arange(len(c)))
    k = np.where((np.arange(len(c)) == 0) | ((n % 2 == 0) & (np.arange(len(c)) == n // 2)), 1.0, 2.0)
    return float((k * c * w).real.sum())


def balanced(clip, pace, climb, stride, carry, rise, damp=1.0):
    """(CARRY, RAISE) for a bound whose middle should go at `pace` along and `climb` up: from its clip as it is with these two. Run it two or three times
    over, by hand, whenever the bound's poses change; gait.py says whether it is needed."""
    import gait
    n, want = len(carry), surging(pace, stride)
    rs, _ = gait.looks(*clip)
    rs = rs[::len(rs) // n]
    x, y = np.array([r['x'] for r in rs]), np.array([r['y'] for r in rs])
    fine = np.linspace(0, 1, 401)
    v = np.interp(fine, *zip(*climb))
    h = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)]) * clip[0].CLIPS[clip[1]].T / 400
    h = np.interp(np.arange(n) / n, fine, h - fine * h[-1])
    off = lambda a, b: (a - b) - (a - b).mean()
    dx, dy = off(x, np.array([want(k / n) for k in range(n)])), off(y, h)
    return tuple(round(float(c + damp * d), 2) for c, d in zip(carry, dx)), tuple(round(float(c - damp * d), 2) for c, d in zip(rise, dy))


def surging(keys, stride, carry=None):
    """Units along by phase, from how fast it goes by phase: ((phase, speed), ...), any scale, smooth all the way round. A bound is not one speed.
    carry: what the pose itself does to the middle by then, to be taken off."""
    u, v = zip(*keys)
    even = np.linspace(0, 1, 401)
    w = np.interp(even, u, v)
    w = np.convolve(np.concatenate([w[-21:-1], w, w[1:21]]), np.hanning(21) / np.hanning(21).sum(), 'same')[20:-20]
    x = np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2)])
    x *= stride / x[-1]
    go = lambda q: stride * math.floor(q + 1e-9) + float(np.interp(q - math.floor(q + 1e-9), even, x))
    return go if carry is None else lambda q: go(q) - ring(carry, q) + ring(carry, 0.0)


FOOT = (7.4, 6.0, 21.0)                                                    # a squirrel's hind foot as squirrel_model.py draws it: half as high as this, its middle this far forward, half as long


def on_toes(pitch, foot=FOOT, cache={}):
    """How far a foot's place has moved along when it has rolled from flat up on to its toes, without slipping."""
    if (pitch, foot) not in cache:
        x, (h, mid, long) = 0.0, foot
        egg = np.array([h, long])
        for a, b in zip(np.linspace(0, pitch, 31)[:-1], np.linspace(0, pitch, 31)[1:]):
            a, b = math.radians(a), math.radians(b)
            down = np.array([-math.cos((a + b) / 2), -math.sin((a + b) / 2)]) * egg
            own = np.array([h, mid]) + egg * down / np.linalg.norm(down)           # the point it stands on half-way through this little turn stays put
            x += (-own[0] * math.sin(a) + own[1] * math.cos(a)) - (-own[0] * math.sin(b) + own[1] * math.cos(b))
        cache[pitch, foot] = float(x)
    return cache[pitch, foot]


def springing(u, down, way, wide, heel):
    """The paws at phase u of a bound that goes way(u) along. down = {paw: (lands, lifts, where it lands, FORE or HIND)}, phases. heel = ((how far
    through its time on the ground, pitch), ...) of a hind foot. A hind paw swings outside the fore."""
    p = {}
    for n, (a, b, z0, air) in down.items():
        f, x = n[0], wide[n[0]] * (1 if n[1] == 'l' else -1)
        k, d = (u - a) % 1.0, b - a
        gone = lambda k: way(a + k) - way(a)
        if k < d - 1e-9:
            q = float(np.interp(k / d, *zip(*heel))) if f == 'b' else 0.0
            p[n], p[n + '_p'] = (x, 0.0, z0 - gone(k) + on_toes(q)), q
            continue
        v, z1 = (k - d) / (1 - d), z0 - gone(d) + (on_toes(heel[-1][1]) if f == 'b' else 0.0)
        y, e, q = (float(np.interp(v, FINE, c)) for c in _air(air))
        p[n] = (x * (1 + (0.35 if f == 'b' else 0.0) * math.sin(math.pi * v)), max(0.0, y), z1 + (z0 - z1) * e)
        p[n + '_p'] = q
    return p


FINE = np.linspace(0, 1, 101)


def _air(rows, cache={}):
    if rows not in cache:
        r = np.array(rows, float)
        m = np.gradient(r[:, 1:], r[:, 0], axis=0)                      # a smooth line through them, leaving the ground and meeting it going up and down
        i = np.clip(np.searchsorted(r[:, 0], FINE, side='right') - 1, 0, len(r) - 2)
        h = (r[i + 1, 0] - r[i, 0])[:, None]
        s = (FINE - r[i, 0])[:, None] / h
        cache[rows] = ((2 * s ** 3 - 3 * s ** 2 + 1) * r[i, 1:] + (s ** 3 - 2 * s ** 2 + s) * h * m[i] + (3 * s ** 2 - 2 * s ** 3) * r[i + 1, 1:] + (s ** 3 - s ** 2) * h * m[i + 1]).T
    return cache[rows]


def round_keys(rows):
    """{phase: {name: value}} -> f(phase), smooth all the way round."""
    ks = sorted(rows.items())
    f = keyed([(p + k, v) for k in (-1, 0, 1) for p, v in ks])
    return lambda u: f(u % 1.0)


def speeds(*keys):
    """A path from speeds: ((time, units a second), ...), changing evenly between them. A clip that begins or ends in a walk or
    a run has its speed there, so that nothing stops or starts dead."""
    def path(t):
        x = 0.0
        for (a, v), (b, w) in zip(keys, keys[1:]):
            d = min(t, b) - a
            if d > 0:
                x += d * (v + (w - v) * d / (2 * (b - a)))
        return x, 0.0
    return path


def going(speed, yaw=90.0):
    a = math.radians(yaw)
    return lambda t: (speed * t * math.sin(a), -speed * t * math.cos(a) * SIN9)


# Pictures a second, by the cast's rule (kit.md, "Time"). What isn't named here is 15; True is 30 all through; a list is where it is 30.
QUICK = {**{n: True for n in ('walk', 'lope', 'slide', 'walk-start', 'walk-stop', 'turn', 'turn-moving', 'climb', 'freeze', 'wall-on', 'wall-off', 'hop', 'pickup', 'let-go', 'air', 'land', 'bump-a', 'bump-b', 'mutual_groom-a-in', 'mutual_groom-a-out', 'mutual_groom-b-in', 'mutual_groom-b-out', 'sit_together-a-in', 'sit_together-b-in')},
         'sit-down': [(0.05, 0.8)], 'stand-up': [(0.0, 0.7)], 'sit-down-moving': [(0.05, 0.8)], 'stand-up-moving': [(0.0, 0.7)], 'lie-down': [(0.2, 1.2)], 'flop': [(0.1, 0.85)], 'get-up': [(0.1, 0.65)], 'loaf-up': [(0.1, 0.9)], 'fall-asleep': [(1.5, 2.1)], 'sneeze': [(0.3, 1.05)], 'shake_off': [(0.1, 1.2)], 'ear_flick': [(0, 0.5)], 'hello': [(0.2, 1.75)], 'chitter': [(0, 1.8)], 'acorn-in': [(0.1, 0.95)], 'acorn-turn': [(0, 1.2)], 'acorn': [(0, 1.05)], 'acorn-out': [(0.1, 1.3)], 'acorn-take': [(0.1, 0.6)],
         'wake': [(0.15, 1.2)], 'settle': [(0.2, 1.4)], 'stand_tall': [(0.0, 0.8), (1.2, 1.7), (2.46, 2.76), (3.06, 3.56)], 'groom': [(0.1, 0.5), (1.1, 4.1)], 'stand_lookout': [(0, 0.5), (0.8, 1.1), (1.65, 1.95), (2.15, 3.0)], 'play_bow-a': [(0.0, 1.8)], 'play_bow-b': [(0.0, 2.0)], 'sniff-a': [(0.12, 0.5), (1.5, 2.4)], 'sniff-b': [(0.1, 0.3), (1.0, 2.4)], 'stretch': [(0.1, 2.4)], 'belly_roll': [(0.2, 2.5)], 'stare_contest-a-out': [(0.4, 0.8)], 'tickle': [(0.1, 1.7)], 'stare_contest-b-out': [(0, 1.2)], 'belly_roll-in': [(0.1, 0.8)], 'belly_roll-out': [(0.0, 0.85)], 'dizzy': [(0.1, 1.6), (2.2, 2.7)], 'sit_and_look': [(0.1, 0.4), (1.2, 1.6), (2.6, 2.95)], 'listen': [(0.1, 0.25), (1.0, 1.25)], 'tail_swish': [(0.1, 1.0)], 'panda_snuggle-b-in': [(0.05, 0.25), (2.0, 2.85)], 'wake_up': [(0.95, 1.3)]}


class Book(dict):
    """CLIPS, with a short way to add one."""

    def clip(self, name, pose, T, a=None, b=None, fps=None, fast=None, **k):
        q = QUICK.get(name.replace('-low', ''), QUICK.get(name.split('-')[0]) if name.split('-')[0] in ('walk', 'lope', 'slide') else None)
        self[name] = Clip(pose, T, a, b, fps=fps or (30 if q is True else 15), fast=fast if fast is not None else (q if isinstance(q, list) else ()), **k)


ROUND = ('yawn', 'sneeze', 'wake_up', 'stretch', 'chitter', 'acorn', 'pickup', 'held', 'let-go', 'air', 'land', 'wall-off')


DROWSY = ('settle', 'panda_snuggle-b-in', 'fall-asleep', 'sit_together-a-in', 'sit_together-b-in', 'sit_together-a-loop', 'sit_together-b-loop')      # falling asleep: the only half-shut eyes that may linger


def faces(clips, poses):
    """Last thing in a clips file. An open mouth is a smile, but round in a yawn, a sneeze, a call, a bite or a fright (ROUND).
    And a turn ends as its own mirror image, so the shine in the eyes changes sides while they are shut.
    Eyes are open or shut, and hardly a frame between (brisk), but for falling asleep."""
    poses['air'] = dict(poses['air'], grin=0.0)
    for n in ROUND:
        if n in clips:
            f = clips[n].pose
            clips[n].pose = lambda t, f=f: (lambda p: dict(p, grin=0.0) if p['mouth'] > 0.001 else p)(f(t))
    for n in [n for n in ('turn', 'turn-moving') if n in clips]:
        shine(clips[n])
    for n in clips:
        if n not in DROWSY:
            clips[n].pose = brisk(clips[n].pose)


CHANGES = ('sit-down', 'sit-down-moving', 'stand-up', 'stand-up-moving', 'turn', 'turn-moving', 'settle', 'wake', 'lie-down', 'loaf-up', 'flop', 'get-up', 'fall-asleep')


def evened(clips, model):
    """A critter is as heavy lying as it is sitting: its bulk goes evenly from one pose to the next (transition.py)."""
    for n in CHANGES:
        if n in clips:
            clips[n].pose = steady(model, clips[n].pose, clips[n].T)


def reaches(clips):
    """How far each stands from the middle between two, in the clips of a scene (their notes say it): what kit_export.py asks a module for."""
    return {n: float(c.note.split('reach ')[1]) for n, c in clips.items() if c.note.startswith('reach ')}


def shine(c):
    f, T = c.pose, c.T
    shut = max((i * T / 200 for i in range(201)), key=lambda t: f(t)['lid_l'])
    c.pose = lambda t: dict(f(t), light=1 if t < shut - 1e-6 else -1)
