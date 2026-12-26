"""The duckling dreams: now and then, fast asleep, its feet paddle and its tail goes, as a real one's do. Nap to nap."""
import math

from duckling_moves import NAP, R, adds, keys, wag
from duckling_motion import TAU, Clip, K, env

PADDLE = (1.15, 3.05)
HZ = 1.55


def swims(t, p):
    """Its feet go like a slow swim, one and then the other, and the body rocks with them. It starts slowly and dies away."""
    e = env(t, *PADDLE, 0.45, 0.5)
    a = TAU * HZ * (t - PADDLE[0])
    for k, s in (('l', 1), ('r', -1)):
        w = s * math.sin(a)
        p[k + 'a'] += e * (17 + 17 * w)
        p[k + 'u'] += e * (5 + 7 * s * math.cos(a))
        p[k + 'p'] += e * (-4 + 20 * s * math.cos(a))
        p[k + 'o'] += e * 3
    p['roll'] += e * 3.2 * math.sin(a)
    p['bl'] += e * 2.0 * math.sin(a)
    p['hroll'] += e * 2.0 * math.sin(a - 0.7)
    p['tf'] += e * 7 * math.sin(a - 1.0)


def twitch(at, k, how):
    """A foot kicks once, by itself."""
    def add(t, p):
        e = env(t, at, at + 0.26, 0.07, 0.16)
        p[k + 'a'] += how * e
        p[k + 'u'] += 0.32 * how * e
        p[k + 'p'] += 0.8 * how * e
    return add


def nibbles(*at):
    def add(t, p):
        p['beak'] = max([p['beak']] + [0.34 * max(0.0, 1 - abs(t - a) / 0.075) for a in at])
    return add


def breath(t, p):
    b = 0.5 - 0.5 * math.cos(TAU * min(1.0, t / 1.15)) if t < 1.15 else 0.0
    p['sq'] += 0.045 * b
    p['y'] += 1.8 * b
    p['hu'] += 4.0 * b


DREAM = Clip('duckling', 'nap_dream', 4.6, NAP, NAP, keys(
    K(1.02, happy=0), K(1.04, happy=1),
    R(1.0, body=(66, 0, 0), h=-7.6, head=(-38, 24, -15), n=0.0, f=-16, u=-41, l=12, wl=(0.6, 68, 0), tail=(-5, 0), fluff=0.5),
    R(1.5, 0.04, body=(66, -7, 0), h=-6.7, head=(-37, 22, -13), n=0.03, f=-17, u=-37, l=12, wl=(0.66, 74, 0), tail=(10, 0), fluff=0.42),
    R(2.7, 0.04, body=(66, -7, 0), h=-6.7, head=(-37, 22, -13), n=0.03, f=-17, u=-37, l=12, wl=(0.66, 74, 0), tail=(10, 0), fluff=0.42),
    K(3.36, happy=1), K(3.38, happy=0),
    R(3.55, 0.05, body=(66, -1, 0), h=-7.4, head=(-38, 21, -15), n=0.05, f=-16, u=-39, l=12, wl=(0.62, 72, 0), tail=(0, 0), fluff=0.54, sq=1.03),
    R(4.15, 0.05, body=(66, 1, 0), h=-7.9, head=(-38, 25, -15), n=0.0, f=-16, u=-43, l=12, wl=(0.6, 67, 0), tail=(-6, 0), fluff=0.47, sq=0.985)),
    add=adds(breath, twitch(0.62, 'r', 20), twitch(0.92, 'l', 16), swims, wag(1.4, 2.9, 15, 4.4), nibbles(1.62, 1.86, 2.1, 2.62, 2.84), twitch(3.2, 'r', 15)),
    story='a dream of swimming: its feet paddle, its tail goes, its beak nibbles; then a sigh')
