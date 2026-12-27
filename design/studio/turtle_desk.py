"""What the game asks of the turtle besides its own moves (docs/movement-in-game-plan.md, section 3): a pose between sitting and sleeping, the
ways into and out of it, waking up, the way into being dizzy, and its head turned to the pointer. turtle_game.py puts them with the rest, under
the game's names."""
from duckling_motion import Clip, K
from turtle_moves import DIZ, DOWN, NAP, SIT, adds, blink, breath, puffs, rock, wag
from turtle_model import REST

C = {}
# Down on its plate, legs out where they lie when it sleeps, chin just off the floor and its eyes half shut.
LOAF = dict(REST, **dict(NAP, yaw=32.0, hyaw=26.0, hpitch=-1.0, hroll=0.0, neck=1.0, ny=3.0, eyel=0.74, eyer=0.74, tp=-6.0, tw=8.0))


def clip(name, T, start, end, *rows, **kw):
    C[name] = Clip('turtle', name, T, start, end, list(rows), **kw)


def eyes(t, *v):
    """Its own left eye, then its right."""
    return K(t, eyel=v[0], eyer=v[-1])


clip('loaf-rest', 4.0, LOAF, LOAF, loop=True, still=8, add=breath(4.0, 0.03, 2), story='flat on its plate, half asleep already')
clip('lie-down', 1.5, SIT, LOAF, eyes(0.15, 0.8), K(0.30, y=SIT['y'] - 1, pitch=-9.0, hpitch=4.0, neck=0.96), eyes(0.42, 1.0), K(0.62, y=DOWN + 5, pitch=-3.0, hpitch=3.0, neck=0.94),
     K(0.78, y=DOWN, pitch=0.0), K(0.86, hpitch=8.0, neck=0.96, ny=-2.0), eyes(0.95, 0.4), K(1.15, hpitch=-3.0, neck=1.02, ny=4.0), eyes(1.25, 0.8), fx=puffs((0.78, 6, 95)), add=rock(0.78, 2), story='lets itself down with a small thump')
clip('loaf-up', 1.3, LOAF, SIT, eyes(0.12, 1.1), K(0.25, hpitch=-6.0, neck=1.10, ny=4.0), K(0.42, y=DOWN + 1), K(0.72, y=SIT['y'] + 2.5, pitch=-13.0, hpitch=3.0, neck=1.02, ny=0.0), eyes(0.80, 1.0), add=adds(blink(0.95), wag(0.6, 1.2)),
     story='heaves its front up off the floor')
clip('fall-asleep', 2.4, LOAF, NAP, eyes(0.40, 0.25), K(0.45, hpitch=5.0, ny=0.0), eyes(0.62, 0.0), K(0.72, hpitch=9.0, ny=-3.0), eyes(0.86, 0.85), K(0.90, hpitch=-4.0, ny=4.0, neck=1.03), eyes(1.30, 0.62), K(1.35, hpitch=0.0, ny=2.0), eyes(1.62, 0.0),
     K(1.95, hpitch=9.0, hroll=6.0, ny=-1.0, neck=1.12), story='nods, catches itself, and lets its cheek find the floor')
clip('wake', 1.8, NAP, LOAF, eyes(0.30, 0.72, 0.0), eyes(0.62, 0.72, 0.0), eyes(0.80, 0.7, 0.7), K(0.55, hpitch=5.0, hroll=9.0), K(1.00, hpitch=-7.0, hroll=2.0, neck=1.10, ny=6.0), eyes(1.25, 0.0), K(1.35, hpitch=-3.0, ny=4.0), eyes(1.50, 0.8),
     story='first one eye, then the other')
clip('wake_up', 2.0, SIT, SIT, eyes(0.25, 0.4), K(0.35, hpitch=9.0, neck=0.94), eyes(0.60, 0.0), K(0.95, hpitch=-14.0, neck=1.32, pitch=-13.0), eyes(0.95, 0.0), K(1.15, hpitch=-15.0, neck=1.36), eyes(1.28, 0.0), eyes(1.42, 1.2), K(1.5, hpitch=-4.0, neck=1.10), eyes(1.75, 1.0),
     add=wag(1.4, 1.95), story='stretches its neck out of the last of a dream')
clip('dizzy-in', 0.34, SIT, DIZ, eyes(0.10, 0.0), eyes(0.20, 0.3), K(0.18, hpitch=6.0, roll=-4.0), story='the room begins to turn')

AT = [(a, p) for p in (-1, 0, 1) for a in range(-3, 4)]                    # the game's grid: 7 across from behind it to ahead of it, 3 down from up to down


def look_at(a, p):
    """Its head towards the pointer. The middle one is it sitting, to the last number."""
    if not a and not p:
        return dict(SIT)
    return dict(SIT, hyaw=5.0 + (14.0 if a > 0 else 15.7) * a, hpitch=(18.0 if p > 0 else 24.0) * p - abs(a), neck=1.0 + 0.04 * max(abs(a), 2 * abs(p)), roll=a * 1.0, lx=-1.3 * a, ly=-3.0 * p)
