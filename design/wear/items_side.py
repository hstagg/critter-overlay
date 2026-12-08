"""Side views of the face clothes (glasses), for the critters that sit facing
you and walk side-on. Each draw(s) takes a side face's metrics (build.py SIDE)
and returns the item's SVG in that face's own 300 x 280 frame (the same
coordinates as its head-side.svg), so the rig hangs it on the walking head.

A side face looks left. Its metrics:
  eye_x, eye_y, eye_rx, eye_ry   the eye that shows (the near one)
  far (x, y, rx, ry)             the other eye, on a three-quarter face (the otter)
  arm (x, y)                     where the arm of the glasses ends, by the ear

One lens sits on the eye that shows, with an arm back to the ear; a
three-quarter face gets both lenses and the bridge between them.

And of the hats that do not read side-on when the sitting drawing is only
moved over (the rig's side fit, godot/critters/two_head.gd): the hoods, whose
face opening must turn to the front, and the headphones, which show one cup.
These need the side head itself, which a profile has and a three-quarter face
(which wears the sitting drawing well) does not:
  k                              how big sitting-head things are on this head
  head (cx, cy, rx, ry)          the skull
  face (x, y, rx, ry)            the hood's opening: eye, cheek and muzzle
  cup (x, y, size), band (x, y)  the near ear's cup, and where the band goes
                                 over the top of the head
A draw returns None for a face it has no drawing for.
"""
import math

import items_large
from common import LINE, W, svg, heart, star


def _lenses(s, pad):
    # (x, y, rx, ry) of each lens, the far one first so the near one is on top.
    out = []
    if "far" in s:
        fx, fy, frx, fry = s["far"]
        out.append((fx, fy, frx + pad, fry + pad))
    out.append((s["eye_x"], s["eye_y"], s["eye_rx"] + pad, s["eye_ry"] + pad))
    return out


def _arm(s, pad, colour=LINE, width=W, under=None):
    # From the back of the near lens to the ear, hooked down behind it.
    x0, y0 = s["eye_x"] + s["eye_rx"] + pad, s["eye_y"] - 3
    ax, ay = s["arm"]
    d = f'M{x0:.1f} {y0:.1f} L {ax:.1f} {ay:.1f} q 5 1 5 8'
    out = ""
    if under is not None:
        out += f'<path d="{d}" stroke="{under}" stroke-width="{width + 4}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    return out + f'<path d="{d}" stroke="{colour}" stroke-width="{width}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'


def _bridge(s, pad, colour=LINE, width=W, under=None):
    # Between the two lenses of a three-quarter face. A profile has none: the
    # other lens is round the far side of the face.
    if "far" not in s:
        return ""
    fx, fy, frx, fry = s["far"]
    x0, x1, y = fx + frx + pad, s["eye_x"] - s["eye_rx"] - pad, s["eye_y"] - 2
    d = f'M{x0 - 2:.1f} {fy - 2:.1f} Q {(x0 + x1) / 2:.1f} {y - 9:.1f} {x1 + 2:.1f} {y:.1f}'
    out = ""
    if under is not None:
        out += f'<path d="{d}" stroke="{under}" stroke-width="{width + 4}" fill="none" stroke-linecap="round"/>'
    return out + f'<path d="{d}" stroke="{colour}" stroke-width="{width}" fill="none" stroke-linecap="round"/>'


def glasses_side(s):
    # Round glasses: a clear lens on the eye, an arm back to the ear.
    pad = 8
    lens = "".join(
        f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#DDEEFF" fill-opacity="0.35" stroke="{LINE}" stroke-width="{W + 1}"/>'
        f'<path d="M{x - rx * 0.45:.1f} {y - ry * 0.5:.1f} q {rx * 0.25:.1f} {-ry * 0.18:.1f} {rx * 0.5:.1f} {-ry * 0.12:.1f}" stroke="#FFFFFF" stroke-width="3" fill="none" stroke-linecap="round"/>'
        for x, y, rx, ry in _lenses(s, pad))
    return svg(_arm(s, pad) + _bridge(s, pad) + lens)


def sunglasses_side(s):
    # Dark lenses, flat across the top.
    pad = 8
    lens = "".join(
        f'<path d="M{x - rx:.1f} {y - ry * 0.6:.1f} H {x + rx:.1f} Q {x + rx:.1f} {y + ry:.1f} {x:.1f} {y + ry * 0.9:.1f} Q {x - rx:.1f} {y + ry:.1f} {x - rx:.1f} {y - ry * 0.6:.1f} Z" fill="#2B2330" stroke="{LINE}" stroke-width="{W}" stroke-linejoin="round"/>'
        f'<path d="M{x - rx * 0.6:.1f} {y - ry * 0.25:.1f} l {rx * 0.5:.1f} 0" stroke="#7A6E85" stroke-width="4" stroke-linecap="round"/>'
        for x, y, rx, ry in _lenses(s, pad))
    return svg(_arm(s, pad) + _bridge(s, pad) + lens)


def heart_glasses_side(s):
    # Pink heart lenses.
    pad = 8
    lens = "".join(
        heart(x, y - 4, ry, "#F590B4", opacity=0.85)
        + f'<circle cx="{x - rx * 0.4:.1f}" cy="{y - ry * 0.4:.1f}" r="3" fill="#FFFFFF" opacity="0.8"/>'
        for x, y, rx, ry in _lenses(s, pad))
    return svg(_arm(s, pad) + _bridge(s, pad) + lens)


def monocle_side(s):
    # The gold monocle on the eye that shows, its chain hanging down (shorter
    # than sitting: the walking and napping faces are nearer the ground).
    x, y = s["eye_x"], s["eye_y"]
    rx, ry = s["eye_rx"] + 7, s["eye_ry"] + 7
    return svg(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#DDEEFF" fill-opacity="0.35" stroke="#D9961A" stroke-width="{W + 1}"/>'
               f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
               f'<path d="M{x + rx * 0.5:.1f} {y + ry * 0.85:.1f} q 8 22 -5 38" stroke="#D9961A" stroke-width="3" fill="none" stroke-dasharray="4 3" stroke-linecap="round"/>'
               f'<path d="M{x - rx * 0.45:.1f} {y - ry * 0.5:.1f} q {rx * 0.25:.1f} {-ry * 0.2:.1f} {rx * 0.5:.1f} {-ry * 0.12:.1f}" stroke="#FFFFFF" stroke-width="3" fill="none" stroke-linecap="round"/>')


def star_glasses_side(s):
    # Gold star lenses; the eye shows through.
    pad = 13

    def pts(x, y, r):
        out = []
        for i in range(10):
            a = math.radians(-90 + i * 36)
            rr = r if i % 2 == 0 else r * 0.58
            out.append(f"{x + rr * math.cos(a):.1f},{y + 2 + rr * math.sin(a):.1f}")
        return " ".join(out)
    lens = "".join(
        f'<polygon points="{pts(x, y, (rx + ry) / 2)}" fill="#FFF3B0" fill-opacity="0.28" stroke="{LINE}" stroke-width="{W + 5}" stroke-linejoin="round"/>'
        f'<polygon points="{pts(x, y, (rx + ry) / 2)}" fill="none" stroke="#FFC93C" stroke-width="{W}" stroke-linejoin="round"/>'
        f'<path d="M{x - (rx + ry) / 2 * 0.35:.1f} {y - (rx + ry) / 2 * 0.2:.1f} l 5 -6" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round"/>'
        for x, y, rx, ry in _lenses(s, pad))
    return svg(_arm(s, 4, "#FFC93C", 3, LINE) + _bridge(s, 4, "#FFC93C", 3, LINE) + lens)


def _hood_side(draw):
    # A hood from items_large.py on the side head. It is drawn for that head
    # grown to sitting size about its middle, then shrunk back, so its
    # outline and trimmings shrink as a hat's do on this head.
    def side(s):
        if "head" not in s:
            return None
        (cx, cy, rx, ry), (fx, fy, frx, fry), k = s["head"], s["face"], s["k"]
        drawn = draw(dict(cx=cx, cy=cy, rx=rx / k, ry=ry / k,
                          face=(cx + (fx - cx) / k, cy + (fy - cy) / k, frx / k, fry / k)))
        body = drawn[drawn.index(">") + 1:drawn.rindex("</svg>")]
        return svg(f'<g transform="translate({cx} {cy}) scale({k}) translate({-cx} {-cy})">{body}</g>')
    return side


def _band(s, colour, wide):
    # From the cup up the side of the head and forward over the top of it;
    # the rest is round the far side.
    (x, y, k), (bx, by) = s["cup"], s["band"]
    d = f'M{x:.1f} {y - 10 * k:.1f} Q {x + 3 * k:.1f} {by - 2:.1f} {bx:.1f} {by:.1f}'
    return (f'<path d="{d}" stroke="{LINE}" stroke-width="{wide * k:.1f}" fill="none" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="{colour}" stroke-width="{(wide - 7) * k:.1f}" fill="none" stroke-linecap="round"/>')


def headphones_side(s):
    if "cup" not in s:
        return None
    x, y, k = s["cup"]
    return svg(_band(s, "#B59AF0", 16)
               + f'<rect x="{x - 13 * k:.1f}" y="{y - 20 * k:.1f}" width="{26 * k:.1f}" height="{40 * k:.1f}" rx="{12 * k:.1f}" fill="#7C4DD6" stroke="{LINE}" stroke-width="{max(2.5, W * k):.1f}"/>'
               + f'<rect x="{x - 7 * k:.1f}" y="{y - 12 * k:.1f}" width="{14 * k:.1f}" height="{24 * k:.1f}" rx="{7 * k:.1f}" fill="#C8A8FF"/>')


def disco_headphones_side(s):
    if "cup" not in s:
        return None
    x, y, k = s["cup"]
    nx, ny = x + 30 * k, y - 34 * k
    notes = (f'<path d="M{nx + 4 * k:.1f} {ny:.1f} v {-22 * k:.1f} l {14 * k:.1f} {-4 * k:.1f} v {22 * k:.1f}" stroke="{LINE}" stroke-width="{max(2.0, 3.5 * k):.1f}" fill="none"/>'
             f'<ellipse cx="{nx:.1f}" cy="{ny:.1f}" rx="{6 * k:.1f}" ry="{4.5 * k:.1f}" fill="#7C4DD6" stroke="{LINE}" stroke-width="{max(1.5, 2.5 * k):.1f}"/>'
             f'<ellipse cx="{nx + 14 * k:.1f}" cy="{ny - 4 * k:.1f}" rx="{6 * k:.1f}" ry="{4.5 * k:.1f}" fill="#7C4DD6" stroke="{LINE}" stroke-width="{max(1.5, 2.5 * k):.1f}"/>')
    return svg(_band(s, "#FFCF5C", 18)
               + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{22 * k:.1f}" fill="#F590B4" stroke="{LINE}" stroke-width="{max(2.5, W * k):.1f}"/>'
               + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{12 * k:.1f}" fill="#FFCF5C" stroke="{LINE}" stroke-width="{max(2.0, 3 * k):.1f}"/>'
               + star(x, y, 7 * k, "#FFFFFF", sw=max(1.5, 2 * k)) + notes)


# id: draw. Every item of the "face" slot has one; a head item has one where
# moving the sitting drawing over is not enough.
ITEMS = {
    "glasses": glasses_side,
    "sunglasses": sunglasses_side,
    "heart_glasses": heart_glasses_side,
    "monocle": monocle_side,
    "star_glasses": star_glasses_side,
    "frog_hood": _hood_side(items_large.frog_hood),
    "dino_hood": _hood_side(items_large.dino_hood),
    "bear_hood": _hood_side(items_large.bear_hood),
    "headphones": headphones_side,
    "disco_headphones": disco_headphones_side,
}
