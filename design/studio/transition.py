"""Does a critter keep its body through its changes of pose?   python design/studio/transition.py kitten_clips lie-down loaf-up ...

A strip of the pictures in between, and under each what the eye catches and a still sheet does not:
  body    how much solid there is without the head, in % of what the clip began with. An animal is as heavy lying as it is sitting: past
          SOLID per cent either way, it swells or melts.
  wide    how wide its outline is without the head, in units; and
  change  how much of that outline is new or gone since the tick before (1/30 s), in %. What the whole critter moves by does not count.
  legs    how much of the legs stands clear of the body, in % of the most in the clip: they may fold in, but should not vanish.
Only the body is judged: SOLID for how much, SUDDEN for how fast (per cent in a tenth of a second). The other three are to look at: tried on
31 December, the rabbit and the unicorn he had approved change their outline faster than the kitten he sent back.
A fault here means look at the strip, not that it is wrong: an animal rolled into a ball may well be smaller.
The outline of the whole critter is no use for this: the head hides what the body does. The kitten the developer sent back grew to 179% of its body
on its way into a loaf, and its whole outline stayed within 94 to 101%. A script that measures the lowest part of the finished pictures has the
head and the tail in it: there the mended kitten jumps by 8% as its tail comes down. Use this one for whatever is drawn with kit.py.

Nothing is rendered for the numbers, so they take seconds, for any critter drawn with kit.py. --sheet draws the strip (quick, through the gate).
    --all      every clip that begins and ends in a different pose, or holds one of --poses
    --every N  a column every N ticks on the sheet (3)
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if '--sheet' in sys.argv:
    os.environ['KIT_QUICK'] = '1'
import kit as K
import numpy as np

SOLID, SUDDEN = 10.0, 10.0
CELL = 5.0
HEADS = ('head', 'ear', 'face', 'nose', 'cheek', 'ruff', 'gem', 'tuft', 'horn', 'ring', 'beak', 'crest', 'fore', 'nape', 'curtain', 'curl-l', 'curl-r')
TAILS = ('tail', 'curl-t')
LOOSE = ('down', 'mouth', 'water', 'stem', 'leaf', 'leaves', 'daisy', 'petals')        # fluff that is ruffled up, and what it eats, wears or floats in: no part of its bulk
FEET = ('fl', 'fr', 'bl', 'br', 'foot', 'leg', 'hoof', 'cuff')               # what the species files call their groups, all nine of them


def is_leg(name):
    return name.startswith(FEET) or name.endswith(FEET[:4])


def measure(s):
    """(solid, outline as {cell}, how much of the legs is clear of the rest) of a scene, without its head."""
    K._prepare(s)
    gs = [g for n, g in s.groups.items() if g.forms and not n.startswith(HEADS + TAILS + LOOSE)]
    lo = np.min([f.lo for g in gs for f in g.forms], 0) - 4
    hi = np.max([f.hi for g in gs for f in g.forms], 0) + 4
    ax = [np.arange(np.floor(a / CELL), np.ceil(b / CELL) + 1) for a, b in zip(lo, hi)]
    X, Y = np.meshgrid(ax[0] * CELL, ax[1] * CELL)
    R = K.Rays(K._near(gs, -1e6, -1e6, 1e6, 1e6), X.ravel().astype(K.F), Y.ravel().astype(K.F))
    rest = K.Rays(K._near([g for g in gs if not is_leg(g.name)], -1e6, -1e6, 1e6, 1e6), X.ravel().astype(K.F), Y.ravel().astype(K.F))
    inside = lambda d: np.clip(0.5 - d / CELL, 0, 1)
    solid, clear, out = 0.0, 0.0, np.zeros(X.size)
    for z in ax[2] * CELL:
        z = np.full(X.size, z, K.F)
        a = inside(R.at(z))
        solid += a.sum()
        clear += np.maximum(0, a - inside(rest.at(z))).sum()
        out = np.maximum(out, a)
    full, o = np.zeros((160, 240), np.float32), out.reshape(X.shape)                          # one picture for all, each about its own middle, so that they can be laid over each other
    cy, cx = 80 - round(float((o.sum(1) * np.arange(o.shape[0])).sum() / o.sum())), 120 - round(float((o.sum(0) * np.arange(o.shape[1])).sum() / o.sum()))
    full[cy:cy + o.shape[0], cx:cx + o.shape[1]] = o
    return solid * CELL ** 3, full, clear * CELL ** 3


def slid(a, b):
    """How much of outline a is not in b, wherever b has been carried to: the best of a few places near by."""
    best = 1e9
    for dx in range(-3, 4):
        for dy in (-1, 0, 1):
            best = min(best, np.abs(a - np.roll(b, (dy, dx), (0, 1))).sum())
    return best


def steady(model, pose, T, fps=15):
    """The same move with its bulk kept: it goes evenly from what the first pose has to what the last has, by the pose's `fat`, whatever the
    keys between say. For a change of pose the check finds uneven: clip(..., steady(model, act(...), T), T, ...). First put right the two poses
    themselves: from a thin one to a fat one it still swells, only slowly. Not for a model without `fat` (duckling, turtle)."""
    table = []

    def f(t):
        if not table:
            ts = np.linspace(0, T, max(3, round(T * fps) + 1))
            ps, k = [pose(u) for u in ts], np.ones(len(ts))
            for _ in range(2):
                v = np.array([measure(model({**p, 'fat': p['fat'] * q}))[0] for p, q in zip(ps, k)])
                k = k * ((v[0] + (v[-1] - v[0]) * np.array([float(K.ease(u / T)) for u in ts])) / v) ** 0.4      # a cube root, and a little more: the legs do not follow `fat`
            table.extend((ts, k))
        p = pose(t)
        return {**p, 'fat': p['fat'] * float(np.interp(t, *table))}
    return f


def _one(job):
    mod, clip, t = job
    m = importlib.import_module(mod)
    return measure(m.model(m.CLIPS[clip].pose(t)))


def rows(mod, clip, pool=None):
    m = importlib.import_module(mod)
    n = round(m.CLIPS[clip].T * 30)
    got = list((pool.map if pool else map)(_one, [(mod, clip, i / 30) for i in range(n + 1)]))
    v0, legs0 = got[0][0], max(g[2] for g in got)
    out = []
    for i, (v, o, c) in enumerate(got):
        w = np.nonzero(o.max(0) > 0.5)[0]
        out.append(dict(t=i / 30, body=100 * v / v0, wide=(w[-1] - w[0] + 1) * CELL, change=0.0 if not i else 100 * slid(o, got[i - 1][1]) / o.sum(), legs=100 * c / max(legs0, 1e-6)))
    return out


def faults(rs):
    bad = []
    b = [r['body'] for r in rs]
    if max(b) > 100 + SOLID or min(b) < 100 - SOLID:
        bad.append(f'the body goes from {min(b):.0f} to {max(b):.0f}% of itself')
    d, i = max((abs(b[i] - b[max(0, i - 3)]), i) for i in range(len(b)))
    if d > SUDDEN:
        bad.append(f'{d:.0f}% of it comes or goes in a tenth of a second, by {rs[i]["t"]:.2f} s')
    return bad


def sheet(mod, clip, rs, every, out):
    import kit_out as O
    from PIL import Image, ImageDraw
    m = importlib.import_module(mod)
    look, z = m.LOOKS.get('common') or next(iter(m.LOOKS.values())), 3
    pick = sorted({*range(0, len(rs), every), len(rs) - 1})
    ims = []
    with O.gate(quiet=True):
        for i in pick:
            g = K.solve(m.model(m.CLIPS[clip].pose(rs[i]['t'])))
            ims.append((K.colour(g, look, z), g.x0 * K.PX * z, g.y1 * K.PX * z))
    x0, x1 = min(x for _, x, _ in ims), max(x + im.width for im, x, _ in ims)
    top, low = max(y for *_, y in ims), max(im.height - y for im, _, y in ims)
    w, h, cols = round(x1 - x0) + 12, round(top + low) + 66, 8
    sh = Image.new('RGB', (w * min(cols, len(pick)), h * -(-len(pick) // cols)), O.NIGHT)
    d, f = ImageDraw.Draw(sh), O._font(15)
    for j, (i, (im, x, y)) in enumerate(zip(pick, ims)):
        X, Y, r = j % cols * w, j // cols * h, rs[i]
        sh.paste(im, (round(X + 6 + x - x0), round(Y + 6 + top - y)), im)
        worst = max((rs[k]['change'] for k in range(max(1, i - every + 1), i + 1)), default=0)
        for l, (txt, bad) in enumerate(((f'{r["t"]:.2f} s   body {r["body"]:.0f}%', abs(r['body'] - 100) > SOLID), (f'wide {r["wide"]:.0f}   change {worst:.0f}%', False), (f'legs {r["legs"]:.0f}%', False))):
            d.text((X + 8, Y + h - 54 + 17 * l), txt, fill=(255, 140, 130) if bad else (214, 204, 224), font=f)
    sh.save(out)
    print(out, sh.size)


def main():
    from concurrent.futures import ProcessPoolExecutor
    a = [v for v in sys.argv[1:] if not v.startswith('--')]
    every = int(a.pop(a.index(sys.argv[sys.argv.index('--every') + 1]))) if '--every' in sys.argv else 3
    mod, clips = a[0], a[1:]
    m = importlib.import_module(mod)
    if '--all' in sys.argv:
        clips = [n for n, c in m.CLIPS.items() if not c.loop]
    worst = 0
    with ProcessPoolExecutor(2) as pool:
        for c in clips:
            rs = rows(mod, c, pool)
            bad = faults(rs)
            worst += bool(bad)
            print(f'{c}: body {min(r["body"] for r in rs):.0f}-{max(r["body"] for r in rs):.0f}%, wide {rs[0]["wide"]:.0f} to {rs[-1]["wide"]:.0f}, most change {max(r["change"] for r in rs):.1f}%, legs {rs[0]["legs"]:.0f} to {rs[-1]["legs"]:.0f}%', '|', '; '.join(bad) or 'right', flush=True)
            if '--sheet' in sys.argv:
                sheet(mod, c, rs, every, os.path.join(K.HERE, 'out', f'transition-{mod}-{c}.png'))
    print(f'{len(clips)} clips, {worst} with something to look at')


if __name__ == '__main__':
    main()
