"""Every hat on the critters that sit facing you, in their side poses.

    python design/wear/hat_sheet.py design/wear/side-view [hat,hat,...]

Stacks each species' rig parts into its walking and napping poses and lays
each head item on twice: as the rig did until 3.4 ("now" on the sheets: the
sitting art, scaled about the crown and moved to the other face by one shift),
and as it does since ("fixed": its side drawing where it has one,
items_side.py, else the side fit, build.py SIDE_HATS). Rasterises with Godot
and writes hats-compare-<walk|nap>.png (a few hats, now above fixed) and,
without a hat list, hats-<now|fixed>-<walk|nap>-N.png (every hat, the species
down the side).
"""
import json
import pathlib
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from PIL import Image, ImageDraw  # noqa: E402
import build  # noqa: E402
import items_side  # noqa: E402
from side_sheet import REPO, GODOT, BG, INK, inner, legs, font  # noqa: E402

WEAR = REPO / "godot" / "art" / "wear"
# Each rig's numbers (godot/critters/<species>.gd): the sitting and walking
# necks, where hats sit on the sitting face, how far clothes move to the
# walking and napping faces, how much they shrink, and how far below the
# walking neck the head is while napping.
RIG = {
    "hedgehog": dict(head=(150, 194), side=(110, 224), crown=(150, 84), walk=(-14, 14), nap=(-14, 40), k=0.8, loaf=(0, 0)),
    "turtle": dict(head=(162, 230), side=(106, 220), crown=(162, 136), walk=(-42, 10), nap=(-42, 36), k=0.8, loaf=(0, 26)),
    "squirrel": dict(head=(134, 194), side=(117, 199), crown=(134, 80), walk=(-35, 31), nap=(-31, 119), k=0.8, loaf=(0, 0)),
    "otter": dict(head=(124, 174), side=(122, 217), crown=(124, 78), walk=(-16, 13), nap=(-16, 23), k=0.8, loaf=(0, 10)),
    "unicorn": dict(head=(150, 183), side=(116.5, 185), crown=(150, 74), walk=(-22.5, 32), nap=(-22.5, 50), k=0.8, loaf=(0, 18)),
}
OWN_FACE_NAP = ("hedgehog", "squirrel")   # the nap body carries its own face
PICK = ["beanie", "party_hat", "cowboy_hat", "baseball_cap", "top_hat", "flower_crown", "star_clip", "bow",
        "frog_hood", "astronaut_helmet", "headphones", "tiara"]
PER_PAGE = 12
VIEW = (0, -40, 300, 320)                 # room above the frame for tall hats
PX = 2.0                                  # rendered px per unit
CROP = {"walk": (0, -30, 210, 270), "nap": (0, 40, 210, 240)}
CELL = 0.75                               # sheet px per unit


def placed(sp, which, hid, hat, kind):
    r = RIG[sp]
    art = hat[hat.index(">") + 1:hat.rindex("</svg>")]
    back = f'translate({-r["crown"][0]} {-r["crown"][1]})'
    side = items_side.ITEMS.get(hid) if kind == "fixed" else None
    drawn = side(build.SIDE[sp]) if side else None
    if drawn is not None:
        # Its own drawing for the side face (items_side.py), on the walking
        # head; on a nap body's own face, moved as a hat is between the two.
        art = drawn[drawn.index(">") + 1:drawn.rindex("</svg>")]
        (wx, wy, kw, _), (nx, ny, kn, _) = build.SIDE_HATS[sp]["walk"], build.SIDE_HATS[sp]["nap"]
        if which == "walk":
            return art
        if sp in OWN_FACE_NAP:
            return f'<g transform="translate({nx} {ny}) scale({kn / kw}) translate({-wx} {-wy})">{art}</g>'
        return f'<g transform="translate({r["loaf"][0]} {r["loaf"][1]})">{art}</g>'
    if kind == "fixed":
        x, y, k, tilt = build.SIDE_HATS[sp][which]
        return f'<g transform="translate({x} {y}) rotate({tilt}) scale({-k if hid in build.FACING else k} {k}) {back}">{art}</g>'
    # As the rig did until 3.4.
    shift = r["walk"] if which == "walk" else r["nap"]
    loaf = (0, 0) if which == "walk" else r["loaf"]
    tx = r["side"][0] + loaf[0] - r["head"][0] + shift[0] + r["crown"][0]
    ty = r["side"][1] + loaf[1] - r["head"][1] + shift[1] + r["crown"][1]
    return f'<g transform="translate({tx} {ty}) scale({r["k"]}) {back}">{art}</g>'


def pose(sp, which, hat):
    if which == "walk":
        return (inner(sp, "tail-side") + "".join(inner(sp, n) for n in legs(sp)) + inner(sp, "walk-body")
                + inner(sp, "head-side") + inner(sp, "eye-side") + hat)
    if sp in OWN_FACE_NAP:
        return inner(sp, "loaf-body") + inner(sp, "loaf-eyes") + hat
    move = f'translate({RIG[sp]["loaf"][0]} {RIG[sp]["loaf"][1]})'
    return (inner(sp, "tail-side") + inner(sp, "loaf-body") + inner(sp, "head-side", move) + inner(sp, "eye-side", move) + hat)


def main():
    out = pathlib.Path(sys.argv[1])
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    out.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="hat-sheet-"))
    cat = json.loads((WEAR / "catalogue.json").read_text(encoding="utf-8"))
    species = list(RIG)
    # Every species' hats first, then each one's own.
    hats = [k for k, v in cat.items() if v[1] == "head" and len(v) < 4]
    hats += [k for k, v in cat.items() if v[1] == "head" and len(v) > 3 and v[3] in species]
    todo = only or hats
    jobs = []
    for sp in species:
        for h in todo:
            f = WEAR / h / f"{sp}.svg"
            if not f.exists():
                continue
            for which in ("walk", "nap"):
                for kind in ("now", "fixed"):
                    svg = tmp / f"{sp}-{h}-{which}-{kind}.svg"
                    svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VIEW[0]} {VIEW[1]} {VIEW[2]} {VIEW[3]}" '
                                   f'width="{VIEW[2]}" height="{VIEW[3]}">'
                                   + pose(sp, which, placed(sp, which, h, f.read_text(encoding="utf-8"), kind)) + "</svg>", encoding="utf-8")
                    jobs.append(svg)
    lst = tmp / "_list.txt"
    lst.write_text("".join(f"{f.as_posix()}|{f.with_suffix('.png').as_posix()}\n" for f in jobs))
    subprocess.run([GODOT, "--headless", "-s", str(REPO / "design" / "studio" / "render.gd"), "--", str(lst), str(PX)],
                   check=True, capture_output=True)

    def cell(sp, hid, which, kind, size):
        png = tmp / f"{sp}-{hid}-{which}-{kind}.png"
        if not png.exists():
            return None
        x, y, w, h = CROP[which]
        im = Image.open(png).convert("RGBA")
        im = im.crop((int((x - VIEW[0]) * PX), int((y - VIEW[1]) * PX), int((x - VIEW[0] + w) * PX), int((y - VIEW[1] + h) * PX)))
        return im.resize(size, Image.LANCZOS)

    def heads(d, cols, left, cw, y):
        for c, hid in enumerate(cols):
            lines = [""]
            for word in cat[hid][0].split():
                if len(lines[-1]) + len(word) > 13 and lines[-1]:
                    lines.append("")
                lines[-1] = (lines[-1] + " " + word).strip()
            d.multiline_text((left + c * cw + cw / 2, y), "\n".join(lines), fill=INK, font=font(17), anchor="mm", align="center")

    doing = {"walk": "walking", "nap": "napping"}
    titles = {"now": "as they are now", "fixed": "with the fix"}
    for which in ("walk", "nap"):
        x, y, w, h = CROP[which]
        # Now and fixed, one above the other, for a few hats of each kind.
        cols = [h_ for h_ in (only or PICK) if h_ in todo]
        cw, ch = int(w * 0.62), int(h * 0.62)
        left, top = 210, 150
        im = Image.new("RGBA", (left + cw * len(cols) + 20, top + ch * 2 * len(species) + 20), BG)
        d = ImageDraw.Draw(im)
        d.text((24, 20), f"Hats from the side, {doing[which]}: now, and with the fix", fill=INK, font=font(30))
        heads(d, cols, left, cw, top - 40)
        for r, sp in enumerate(species):
            for i, kind in enumerate(("now", "fixed")):
                yy = top + (r * 2 + i) * ch
                if i == 0:
                    d.line([(16, yy), (im.width - 16, yy)], fill=(200, 190, 215, 255), width=2)
                d.text((24, yy + ch / 2), f'{sp.capitalize()}\n{"now" if kind == "now" else "with the fix"}', fill=INK, font=font(19), anchor="lm")
                for c, hid in enumerate(cols):
                    got = cell(sp, hid, which, kind, (cw, ch))
                    if got:
                        im.alpha_composite(got, (left + c * cw, yy))
        im.save(out / f"hats-compare-{which}.png")
        print(out / f"hats-compare-{which}.png", im.size)
        if only:
            continue
        # Every hat, a dozen to a page.
        cw, ch = int(w * CELL), int(h * CELL)
        left = 150
        for kind in ("now", "fixed"):
            for page in range(0, len(hats), PER_PAGE):
                cols = hats[page:page + PER_PAGE]
                im = Image.new("RGBA", (left + cw * len(cols) + 20, top + ch * len(species) + 20), BG)
                d = ImageDraw.Draw(im)
                d.text((24, 20), f"Hats from the side, {doing[which]}, {titles[kind]} "
                                 f"({page // PER_PAGE + 1} of {(len(hats) + PER_PAGE - 1) // PER_PAGE})", fill=INK, font=font(30))
                heads(d, cols, left, cw, top - 40)
                for r, sp in enumerate(species):
                    d.text((24, top + r * ch + ch / 2), sp.capitalize(), fill=INK, font=font(20), anchor="lm")
                    for c, hid in enumerate(cols):
                        got = cell(sp, hid, which, kind, (cw, ch))
                        if got:
                            im.alpha_composite(got, (left + c * cw, top + r * ch))
                name = out / f"hats-{kind}-{which}-{page // PER_PAGE + 1}.png"
                im.save(name)
                print(name, im.size)


if __name__ == "__main__":
    main()
