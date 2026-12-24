"""Every clip the dragon has in the game: what draws it at each moment, the feet point's place then (the game's own
point for a critter, on its floor), how long it lasts and how it is played. dragon_export.py draws them all.

Two kinds: the moves made in space (dragon_moves.py, dragon_wall.py, dragon_together.py), and the older studies
(dragon_motion.py the walk, dragon_clips.py, dragon_acts.py, dragon_pairclips.py, dragon_carry.py, dragon_turn.py), whose
poses dragon3d.from_study() takes into space.

A clip is a dict: pose(t) (t in seconds), feet(t) (x, y) in that pose's space, T its length, fps, loop, and what the
game needs to know about it (extra). A one-shot clip's last frame is its very end; a loop's is one frame short of it.
"""
import math

import dragon_acts as A
import dragon_carry as K
import dragon_clips as C
import dragon_motion as M
import dragon_moves as V
import dragon_pairclips as P
import dragon_props as PR
import dragon_sky as K2
import dragon_together as G
import dragon_turn as TU
import dragon_wall as W
from dragon_track import study

SCALE = 0.53 * 1.15                     # frame units per study unit (the developer, 2026-12-21: a little bigger)
FPS = 20
FLOOR = M.CLOUD_Y + 18 * M.CK           # the walk's floor: the bottom of its clouds, in its space
T_LAND = C.F_LAND / M.PER_HOP           # the walk's time where it lands
STUDY_S = 0.070                         # the studies' frame time


def walk_feet(t):
    return (M.D * t - 10, FLOOR)


# land's feet point, in the rest's own space (its cloud at 0, 4 CS)
REST_FEET = (walk_feet(T_LAND)[0] - (1 + M.D), FLOOR - (M.CLOUD_Y - 4 * C.CS))
WALK_T = 4.0                            # s for its three hops


def at(fn, n, T):
    """A study's pose at time t of T, its n frames run through smoothly."""
    return lambda t: study(fn, min(n - 1, t / T * (n - 1)))


def loop_at(fn, n, T):
    return lambda t: study(fn, (t / T % 1.0) * n)


def rest(t=0.0):
    return REST_FEET


def move(fn, T, feet=rest, loop=False, fps=FPS, **extra):
    return dict(pose=fn, feet=feet, T=T, loop=loop, fps=fps, extra=extra)


def shot(fn, n, feet=rest, k=1.0, **extra):
    T = n * STUDY_S * k
    return move(at(fn, n, T), T, feet, **extra)


def path(feet, T, fps=FPS):
    """How far the feet point has gone at each frame, in frame units: the game moves the window by it."""
    n = frames(T, fps, False)
    x0, y0 = feet(0.0)[:2]
    return [[round((feet(k * T / (n - 1))[0] - x0) * SCALE, 2), round((feet(k * T / (n - 1))[1] - y0) * SCALE, 2)] for k in range(n)]


def frames(T, fps, loop):
    return max(2, round(T * fps) + (0 if loop else 1))


def going(fn, T, feet, **extra):
    return move(fn, T, feet, path=lambda: path(feet, T), **extra)


def rise_feet(t):
    g = float(C.smooth(t / RISE_T))
    a, b = walk_feet(T_LAND), walk_feet(1.0)
    return (a[0] + (b[0] - a[0]) * g, a[1])


def after_throw(T):
    """The feet point as the dragon crawls onto the cloud that came up ahead of it: from under where it hung to the cloud."""
    def f(t):
        g = float(V.sm((t / T - 0.33) / 0.5))
        return (REST_FEET[0] - V.CLOUD_AHEAD * (1 - g), REST_FEET[1])
    return f


def fu(p):
    """A point of the rest's space in frame units from the feet."""
    return [round((p[0] - REST_FEET[0]) * SCALE, 1), round((p[1] - REST_FEET[1]) * SCALE, 1)]


WALK_AT = (REST_FEET[0] - walk_feet(T_LAND)[0], REST_FEET[1] - walk_feet(T_LAND)[1])      # the walk, in the rest's space
LAND_T, RISE_T, TURN_T = C.LAND_N * STUDY_S * 0.95, C.RISE_N * STUDY_S * 0.9, 2.6
CLIPS = {
    # the walk: its whole loop, three hops. It stops to land or turn only where the walk's frame 18 comes round
    # (the third hop's has its tongue out)
    'walk': move(lambda t: study(M.frame_pose, t / WALK_T * M.FRAMES), WALK_T, lambda t: walk_feet(t / WALK_T * 3), True, 24,
                 stride=round(3 * M.D * SCALE, 2), stops=[24, 56]),
    'turn': move(at(TU.turn_pose, TU.TURN_N, TURN_T), TURN_T, lambda t: walk_feet(T_LAND), ends='turned'),
    'land': move(at(C.land_pose, C.LAND_N, LAND_T), LAND_T, lambda t: walk_feet(T_LAND)),
    'rise': going(at(C.rise_pose, C.RISE_N, RISE_T), RISE_T, rise_feet, walk_from=32),
    'sit': move(loop_at(C.sit_pose, C.SIT_N, 4.4), 4.4, loop=True),
    'coil': move(V.coil, V.COIL_T), 'nap': move(V.nap, V.NAP_T, loop=True, fps=15), 'wake': move(V.wake, V.WAKE_T),
    'pickup': move(V.pickup, V.PICKUP_T, fps=25), 'pickup-walk': move(lambda t: V.pickup_walk(t, WALK_AT), V.PICKUP_T, fps=25), 'fling': move(V.fling, V.FLING_T, fps=25),
    'held': move(V.held, V.HELD_T, loop=True), 'thrown': move(V.thrown, V.THROWN_T, loop=True, fps=25),
    'dizzy': going(V.dizzy, V.DIZZY_T, after_throw(V.DIZZY_T)), 'drop': going(V.drop, V.DROP_T, after_throw(V.DROP_T)),
    'act-fire': shot(C.fire_pose, C.FIRE_N),
    'act-smokerings': shot(A.rings_pose, A.RINGS_N),
    'act-sneeze': shot(A.sneeze_pose, A.SNEEZE_N),
    'act-stretch': move(V.stretch, V.STRETCH_T),
    'act-tailchase': move(V.tailchase, V.CHASE_T),
}
for _n, _i, _l, _o, _sg in (('climbin', W.climbin, W.climb, W.climbout, -1), ('divein', W.divein, W.descend, W.diveout, 1)):
    _u = _n[:-2]
    CLIPS[_n] = going(_i, W.IN_T, lambda t, g=_sg: W.feet_in(t, g))
    CLIPS['climb' if _sg < 0 else 'descend'] = move(_l, W.TURN_T, lambda t, g=_sg: W.feet_loop(t, g), True, 24, rise=round(-_sg * W.RISE * SCALE, 2))
    CLIPS[_u + 'out'] = going(_o, W.OUT_T, lambda t, g=_sg: W.feet_out(t, g), ends='turned')


# --- its side of the pairs, and their scripts (godot/dragon_pairs.gd plays them) -----------------------------
# What an entry's extra holds may be a function, worked out when the clip is exported: some take a while.
FLOOR_FU = fu((0, G.FLOOR_Y))[1]
PX = G.PX * SCALE                       # a px at zoom 1, in frame units


def _spot(info, key='aim'):
    return fu((info[key][0], G.FLOOR_Y))


def _nut_way(at, T):
    """The acorn: on the floor till it is toasted, then up in the squirrel's paws, going down bite by bite."""
    out = []
    for i in range(int((T + 3.0) * FPS)):
        t = i / FPS
        up = float(V.sm((t - T - 0.05) / 0.35))
        left = 1 - 0.8 * min(1.0, max(0, math.floor((t - T - 0.5) / 0.45) + 1) / 5.0)
        nib = 1.2 * PX * math.sin(2 * math.pi * 3 * t) * up
        out.append([round(at[0] + 30 * PX * up, 1), round(at[1] - 27 * PX * up + nib, 1), round(8 * up * math.sin(11 * t), 1), round(1.35 * (1 + (left - 1) * up), 3)])
    return out


def _kindle():
    fn, n, inf = P.PAIRCLIPS['kindle']
    T = n * STUDY_S
    on, off, at = inf['beats']['flame_on'] * T, inf['beats']['flame_off'] * T, _spot(inf)
    fire = {'partner': 'panda', 'side': 1, 'stand': [at[0] + 118 * PX, FLOOR_FU], 'after': 7.0,
            'do': [[0.0, ['look_at_cursor'], T * 0.6], [off, ['hello'], 0.7], [T, ['doze'], 7.0]],
            'props': [{'name': 'campfire', 'from': 0.0, 'at': at + [0.0, 1.55], 'show': [[0.0, 0, 0, 1, False], [on + 0.35, 1, 16, 20, True]]}]}
    nut = {'partner': 'squirrel', 'side': 1, 'stand': [at[0] + 34 * PX, FLOOR_FU], 'after': 3.0,
           'do': [[0.0, ['look_at_cursor'], off], [off + 0.05, ['chitter', 'hello'], 1.0], [T, ['groom'], 3.0]],
           'props': [{'name': 'acorn', 'from': 0.0, 'to': T + 2.9, 'path': _nut_way(at, T),
                      'show': [[0.0, 0, 0, 1, False], [on, 1, 3, 3 / (off - on), False], [off, 4, 7, 9, False]]}]}
    return shot(fn, n, scripts={'dragon_campfire': fire, 'dragon_acorn': nut})


def _puff():
    fn, n, inf = P.PAIRCLIPS['puff']
    T = n * STUDY_S
    at = _spot(inf)
    at = [at[0] + 24 * PX, at[1]]                                        # clear of its snout
    sky = round(FLOOR_FU - PR.RAIN_DROP * SCALE, 1)
    assert abs(fu(P.P_AIM)[1] - sky) < 2.0, 'the puff stops where the rain cloud starts: move P_AIM with RAIN_DROP'
    # one cloud all the way: the dragon's puff swells where it stops, going grey, drifts over the otter and rains
    way = []
    for i in range(int(8.0 * FPS)):
        t = i / FPS
        g = float(V.sm(t / 0.95))
        way.append([round(at[0] - 24 * PX * (1 - float(V.sm((t - 0.2) / 1.0))), 1), round(sky + 2.0 * math.sin(1.9 * t) * g, 1), 0.0, round(0.36 + 0.64 * g + 0.07 * math.sin(math.pi * min(1.0, max(0.0, (t - 0.8) / 0.35))), 3)])
    rain = {'partner': 'otter', 'side': 1, 'stand': at, 'after': 6.6,
            'do': [[0.0, ['look_at_cursor'], T + 0.9], [T + 1.5, ['belly_roll', 'groom'], 4.6]],
            'props': [{'name': 'raincloud', 'from': T * 0.95, 'by': 'partner', 'path': way,
                       'show': [[0.0, 0, 7, 8, False], [1.2, 8, 19, 20, True]]}]}
    return shot(fn, n, scripts={'dragon_rain': rain})


def _carry():
    """The turtle's ride: up the dragon's snout as it lays its head down, on its head, and off again."""
    K.setup()
    fn, n, info = K.CARRY['carry']
    c = shot(fn, n)
    T, b = c['T'], info['beats']
    sec = lambda k: tuple(v / (n - 1) * T for v in b[k])
    board, alight = sec('board'), sec('alight')
    wait = (info['snout'][0][0] + 34 / SCALE, G.FLOOR_Y)

    def way():
        out = []
        for k in range(frames(T, FPS, False)):
            t = k / FPS
            i = min(n - 1, t / T * (n - 1))
            j, g = int(i), i - int(i)
            spot = lambda q: [info[q][j][d] + (info[q][min(n - 1, j + 1)][d] - info[q][j][d]) * g for d in (0, 1)]
            seat, snout = spot('rider'), spot('snout')
            mix = lambda p, q, u: [p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u]
            if t < board[0] or t >= alight[1]:
                at = wait
            elif t < board[1]:
                u = float(V.sm((t - board[0]) / (board[1] - board[0])))
                at = mix(wait, snout, u * 2) if u < 0.5 else mix(snout, seat, u * 2 - 1)
            elif t < alight[0]:
                at = seat
            else:
                u = float(V.sm((t - alight[0]) / (alight[1] - alight[0])))
                at = mix(seat, snout, u * 2) if u < 0.5 else mix(snout, wait, u * 2 - 1)
            up = float(V.sm((t - board[0]) / (board[1] - board[0])) - V.sm((t - alight[0]) / (alight[1] - alight[0])))
            at = [at[0], at[1] + 6 * up]
            out.append(fu(at) + [0.0, round(1 - 0.36 * up, 3)])                # a baby turtle: up on its head it looks its size
        return out
    c['extra']['scripts'] = lambda: {'dragon_ride': {
        'partner': 'turtle', 'side': 1, 'stand': fu(wait), 'after': 1.0, 'lent': True, 'guest': {'from': 0.0, 'at': way()},
        'do': [[0.0, ['sit_and_look'], board[0]], [(board[0] + board[1]) / 2, ['face'], 1], [board[1], ['sit_and_look'], 2.0],
               [(board[1] + alight[0]) / 2, ['hello'], 0.8], [(alight[0] + alight[1]) / 2, ['face'], -1]]}}
    return c


CLIPS.update({'act-kindle': _kindle(), 'act-puff': _puff(), 'act-carry': _carry()})
for _n in ('floss', 'mouse', 'roll', 'surf', 'hoard'):
    CLIPS['act-' + _n] = move(getattr(G, _n), getattr(G, _n.upper() + '_T'), layers=_n == 'hoard', scripts=lambda n=_n: G.scripts(REST_FEET)[n][3])


def _aurora_script():
    sc = K2.scripts(REST_FEET)['aurora']
    t0 = sc.pop('guest_from')
    pts = K2.rider_path()
    sc['guest'] = {'from': t0, 'to': K2.OFF + 0.95, 'at': [[round((q[0] - f[0]) * SCALE, 1), round((q[1] - f[1]) * SCALE, 1), round(q[2], 1), round(q[3], 3)]
                                      for q, f in ((q, K2.aurora_feet(min(K2.AURORA_T, t0 + i / K2.AUR_FPS))) for i, q in enumerate(pts))]}
    return {'dragon_aurora': sc}


CLIPS['act-aurora'] = move(K2.aurora, K2.AURORA_T, K2.aurora_feet, fps=K2.AUR_FPS, path=lambda: path(K2.aurora_feet, K2.AURORA_T, K2.AUR_FPS), scripts=_aurora_script)

# Two dragons, about the middle of their ring: where each one's own rest is, and what each plays while the first plays this.
RING_FEET = (0.0, REST_FEET[1])
REST_AT = round((K2.APART - REST_FEET[0]) * SCALE, 2)
for _n, _fn, _T, _side, _x in (
        ('twin-up', K2.twin_up, K2.UP_T, -1, {'rest_at': -REST_AT, 'other': 'twin-upb', 'pearl': lambda: _pearl('up')}),
        ('twin-upb', K2.twin_up, K2.UP_T, 1, {'rest_at': REST_AT}),
        ('twin-bite', K2.twin_bite, K2.RING_T, -1, {'other': 'twin-bitten', 'nip': K2.NIP}),
        ('twin-bitten', K2.twin_bite, K2.RING_T, 1, {}),
        ('twin-end', K2.twin_end, K2.END_T, -1, {'rest_at': -REST_AT, 'other': 'twin-endb', 'pearl': lambda: _pearl('end'), 'burst': K2.BURST_AT}),
        ('twin-endb', K2.twin_end, K2.END_T, 1, {'rest_at': REST_AT})):
    CLIPS[_n] = move(lambda t, f=_fn, s=_side: f(t, s), _T, lambda t: RING_FEET, layers=True, **_x)
CLIPS['twin-ring'] = move(K2.twin_ring, K2.RING_T, lambda t: RING_FEET, True, layers=True, other='twin-ring', offset=0.5)
RING_AT = [0.0, round((K2.RY - REST_FEET[1]) * SCALE, 1)]


def _pearl(which):
    return [[round(x * SCALE, 1), round((y - REST_FEET[1]) * SCALE, 1), round(k, 3), round(g, 3)] for x, y, k, g in K2.pearl_way(which)]
