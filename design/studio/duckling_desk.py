"""What the game asks of the duckling besides its own moves (docs/movement-in-game-plan.md, section 3): the ways out of its loaf and its nap,
waking up, and its head turned to the pointer. duckling_game.py puts them with the rest, under the game's names."""
from duckling_motion import Clip
from duckling_moves import FOLD, LOAF, NAP, P, R, SIT, adds, keys, shake_head, wag

C = {}


def clip(name, T, start, end, *rows, **kw):
    C[name] = Clip('duckling', name, T, start, end, keys(*rows), **kw)


clip('wake', 1.4, NAP, LOAF,
     R(0.30, eyes=0.35), R(0.42, eyes=0.35, head=(-38, 13, -15), n=0.0, f=-16, u=-33, l=12),
     R(0.68, 0.02, body=(56, 0, 0), h=-7.5, head=(-34, -4, -4), n=0.5, u=-6, wl=(0.2, 18, 0), eyes=0.5, fluff=0.6),
     R(0.98, 0.03, body=(36, -7, 0), h=-7.3, head=(18, 0, 0), n=0.45, f=-9, u=-10, wl=FOLD, eyes=0.35, fluff=0.6),
     R(1.18, body=(31, -6, 0), h=-7.6, head=(16, 6, 0), n=0.1, f=-10, u=-20, eyes=0.55), story='brings its head round, and settles again with its eyes half open')
clip('loaf-up', 0.8, LOAF, SIT,
     R(0.18, body=(30, -10, 0), h=-7.0, head=(16, 2, 0), n=0.5, f=-12, u=-10, w=(0.2, 20, 0), eyes=1.1, sq=1.03, fluff=0.1),
     R(0.36, 0.03, body=(30, -14, 6), h=-7.2, head=(14, 0, -3), n=0.55, f=-14, u=-8, w=(0.1, 10, 0), tail=(10, 14), eyes=1.0, sq=1.0, fluff=0.0),
     R(0.54, 0.03, body=(30, -14, -4), h=-7.9, head=(14, 0, 2), n=0.45, f=-14, u=-12, w=FOLD, tail=(8, -11)), story='up on its breast, and a wriggle')
clip('wake_up', 1.7, SIT, SIT,
     R(0.20, body=(30, -12, 0), h=-8.4, head=(14, 8, 0), n=0.1, f=-10, u=-20, eyes=0.4, fluff=0.4), R(0.46, eyes=0.62), R(0.62, eyes=0.0, head=(14, 4, 0), n=0.3, f=-12, u=-14, fluff=0.9, w=(0.12, 12, 0)),
     R(1.06, eyes=0.0, fluff=0.5), R(1.20, body=(30, -16, 0), h=-7.6, head=(14, -7, 0), n=0.75, f=-13, u=-4, eyes=1.25, fluff=0.15, w=FOLD), R(1.40, eyes=1.15, n=0.7, fluff=0.0),
     add=adds(shake_head(0.62, 1.10), wag(1.15, 1.65, 16)), story='shakes the sleep out of its down')

AT = [(a, p) for p in (-1, 0, 1) for a in range(-3, 4)]                    # the game's grid: 7 across from behind it to ahead of it, 3 down from up to down


def look_at(a, p):
    """Its head towards the pointer. The middle one is it sitting, to the last number."""
    if not a and not p:
        return dict(SIT)
    return dict(SIT, **P(body=(30 + 1.2 * a, -14 + 1.5 * p, 0), twist=True, head=(14 + a * (13.0 if a > 0 else 19.0), (15 if p > 0 else 20) * p - abs(a), 2.5 * a), n=0.4 + 0.08 * abs(a) - (0.22 if p > 0 else 0.24) * p,
                         f=-14 - 2 * p, u=-14 + 5 * max(0, -p), lx=-1.2 * a, ly=-3.0 * p))
