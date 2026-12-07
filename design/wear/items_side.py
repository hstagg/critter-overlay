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
"""
import math

from common import LINE, W, svg, heart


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


# id: draw. Every item of the "face" slot has one.
ITEMS = {
    "glasses": glasses_side,
    "sunglasses": sunglasses_side,
    "heart_glasses": heart_glasses_side,
    "monocle": monocle_side,
    "star_glasses": star_glasses_side,
}
