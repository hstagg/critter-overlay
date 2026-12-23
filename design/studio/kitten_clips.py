"""The kitten's moves, as poses over time (kitten_model.py draws them, kit.py renders and checks them).

A clip is a function of u (0..1 through it) returning a pose, plus its frame count, fps and whether it
loops. The walk is a real cat's walk: a lateral sequence (left hind, left fore, right hind, right fore, a
quarter cycle apart), each paw planted for 62% of the cycle and still on the ground while planted; the
body bobs twice a stride, the shoulder blade lifts over the leg that is pushing, the head nods against
the shoulders and the tail sways behind, a little late.

    python design/studio/kitten_clips.py walk          # renders the clip, its sheets, film and checks
"""
import copy
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import kitten_model as K
from kit import ease, follow, lerp

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', 'kitten')
TAU = 2 * math.pi

# --- the walk ---------------------------------------------------------------------------------------------
STRIDE = 64.0                  # units the kitten goes in one cycle
DUTY = 0.62                    # how much of the cycle each paw is planted
PHASE = dict(bl=0.0, fl=0.25, br=0.5, fr=0.75)   # lateral sequence: LH, LF, RH, RF
LIFT = dict(f=13.0, b=11.0)
HIP_Z = dict(f=36.0 + 4.0, b=-38.0 + 2.0)        # where a leg's paw sits under the body at mid-stance
SIDE = dict(fl=19.0, fr=-19.0, bl=21.0, br=-21.0)


def _foot(key, u, root_z):
    """A paw's place in the world at u of the cycle: planted, or swinging forward."""
    ph = (u - PHASE[key]) % 1.0
    k = key[0]
    reach = STRIDE * DUTY / 2
    if ph < DUTY:                                   # planted: where it touched down, which was...
        z_td = (root_z - STRIDE * ph) + HIP_Z[k] + reach
        return np.array([SIDE[key], 0.0, z_td]), 0.0, True
    s = (ph - DUTY) / (1 - DUTY)                    # swinging: from lift-off to the next touch-down
    z0 = (root_z - STRIDE * (ph - DUTY)) + HIP_Z[k] - reach
    z1 = (root_z + STRIDE * (1 - ph)) + HIP_Z[k] + reach
    z = lerp(z0, z1, ease(s, 'io'))
    y = LIFT[k] * math.sin(math.pi * s) ** 1.2
    tip = -30 * math.sin(math.pi * min(1.0, s * 1.4))   # the paw curls under as it lifts, flat as it lands
    return np.array([SIDE[key], y, z]), tip, False


def walk(u, look=46.0, travel=True):
    """The walk at u of its cycle. look: how far the head turns towards the viewer (+ is its left)."""
    p = copy.deepcopy(K.STAND)
    root_z = STRIDE * u if travel else 0.0
    p['at'] = (0.0, 0.0, root_z)
    for key in PHASE:
        f, tip, down = _foot(key, u, root_z)
        p['paw_' + key] = tuple(f - np.array([0, 0, root_z]))
        p['lift_' + key] = tip
    # the body: two bobs a stride, highest as the legs pass under it; a small roll towards the planted side
    bob_f = 1.8 * math.cos(TAU * 2 * (u - 0.12))
    bob_b = 1.8 * math.cos(TAU * 2 * (u - 0.37))
    hip, sh = list(p['hip']), list(p['shoulder'])
    hip[1] += bob_b
    sh[1] += bob_f
    p['hip'], p['shoulder'] = tuple(hip), tuple(sh)
    p['roll'] = 2.5 * math.sin(TAU * (u - 0.2))
    # the shoulder blades: up over the front leg that is pushing (late in its stance)
    for key in ('fl', 'fr'):
        ph = (u - PHASE[key]) % 1.0
        p['blade_' + key[1]] = 5.0 * max(0.0, math.sin(math.pi * min(1.0, ph / DUTY))) ** 2 if ph < DUTY else 0.0
    # the head: turned to us, nodding against the shoulders
    p['head'] = (0.0, 52.0 - 0.8 * bob_f, 34.0)
    p['head_ypr'] = (look, 3.0 * math.cos(TAU * 2 * (u - 0.3)), -2.0 * math.sin(TAU * (u - 0.25)))
    # the tail: up in a soft hook, swaying side to side half a beat behind the hips
    sway = 9.0 * math.sin(TAU * (u - 0.35))
    p['tail_base'] = (34.0, sway * 0.4)
    p['tail'] = [(6.0 - 2.0 * i * 0.25, sway * (0.25 + 0.1 * i)) for i in range(K.NSEG)]
    p['ear_l'] = (2.0 * math.sin(TAU * 2 * u), 0.0)
    p['ear_r'] = (2.0 * math.sin(TAU * 2 * u + 1.0), 0.0)
    return p


CLIPS = {
    'walk': dict(fn=walk, frames=14, fps=20, loop=True, cam=dict(yaw=90, w=360, at=(0, 115, -24))),
}


def poses(name):
    c = CLIPS[name]
    return [c['fn'](u) for u in kit.frame_times(c['frames'], c['loop'])]


def camera(name, px=1.0, **over):
    c = dict(yaw=90, pitch=10, w=330, h=260, at=(0, 110, 0))
    c.update(CLIPS[name].get('cam', {}))
    c.update(over)
    return kit.Camera(px=px, **{k: v for k, v in c.items() if k != 'px'})


if __name__ == '__main__':
    import time
    name = sys.argv[1] if len(sys.argv) > 1 else 'walk'
    t = time.time()
    c = CLIPS[name]
    ps = poses(name)
    cam = camera(name)
    cams = [kit.Camera(yaw=cam.yaw, pitch=cam.pitch, px=cam.px, w=cam.w, h=cam.h,
                       at=np.array(cam.at) + np.array(p['at'])) for p in ps]
    from concurrent.futures import ProcessPoolExecutor
    jobs = [('kitten_model', p, dict(yaw=cm.yaw, pitch=cm.pitch, px=cm.px, w=cm.w, h=cm.h, at=tuple(cm.at)),
             ('common',), kit.SS) for p, cm in zip(ps, cams)]
    with ProcessPoolExecutor(2) as ex:
        got = list(ex.map(kit.shoot, jobs))
    ims = [g[0]['common'] for g in got]
    recs = [g[1]['base'] for g in got]
    d = os.path.join(OUT, 'frames', name)
    kit.save_frames([g[0] for g in got], recs, d, dict(fps=c['fps'], loop=c['loop']))
    kit.sheet(ims, cols=7, title=f'kitten {name}: {len(ims)} frames at {c["fps"]} fps').save(os.path.join(d, '_sheet.png'))
    kit.strip(ims, cam.px).save(os.path.join(d, '_real.png'))
    kit.onion(ims, every=2).save(os.path.join(d, '_onion.png'))
    kit.film(ims * 4, os.path.join(OUT, 'film', name + '.mp4'), fps=c['fps'])
    rep = kit.report(name, recs, loop=c['loop'])
    print('\n'.join(rep) or f'{name}: all checks pass')
    print('%.0fs' % (time.time() - t))
