"""The side-view clothes (items_side.py) on the real walking and napping art.

    python design/wear/side_sheet.py design/wear/side-view

Stacks each species' rig parts into its poses (as design/studio/comp.py
does), lays each side drawing on as the rig does, rasterises with Godot (the
game's own SVG renderer) and writes, for the glasses, side-close.png,
side-walk.png, side-nap.png and front-sit.png (the sitting art, for
comparison); for the hoods and headphones, side-hats-walk.png and
side-hats-nap.png.
"""
import os
import pathlib
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import build  # noqa: E402
import items_side  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[2]
GODOT = os.environ.get("GODOT", "godot")
ART = {sp: REPO / "godot" / "art" / sp for sp in ("hedgehog", "turtle", "squirrel", "otter")}
ART["unicorn"] = REPO / "godot" / "art" / "unicorn" / "lavender"
# The sitting pose's parts, back to front (each rig's sit_parts, then its head).
SIT = {
    "hedgehog": ["foot-l", "foot-r", "body", "paw-l", "paw-r", "ear-l", "ear-r", "head", "eyes", "nose"],
    "turtle": ["body", "foot-l", "foot-r", "head", "eyes"],
    "squirrel": ["tail", "foot-l", "foot-r", "body", "paws", "ear-l", "ear-r", "head", "eyes", "nose"],
    "otter": ["tail", "foot-l", "foot-r", "body", "paws", "ear-l", "ear-r", "head", "eyes", "nose"],
    "unicorn": ["tail", "body", "head", "eyes"],
}
BG = (243, 238, 248, 255)
INK = (37, 26, 53, 255)


def inner(sp, part, move=""):
    p = ART[sp] / f"{part}.svg"
    if not p.exists():
        return ""
    s = p.read_text(encoding="utf-8")
    return f'<g transform="{move}">' + s[s.index(">") + 1:s.rindex("</svg>")] + "</g>"


def legs(sp):
    names = sorted(p.stem for p in ART[sp].glob("leg-*.svg"))
    return [n for n in names if n.endswith("-far")] + [n for n in names if not n.endswith("-far")]


def pose(sp, which, wear, slot="face"):
    # The parts of a side pose, back to front, with the item on.
    w = wear[wear.index(">") + 1:wear.rindex("</svg>")]
    s = build.SIDE[sp]
    if which == "sit":
        return "".join(inner(sp, n) for n in SIT[sp]) + w
    if which == "walk":
        return (inner(sp, "tail-side") + "".join(inner(sp, n) for n in legs(sp)) + inner(sp, "walk-body")
                + inner(sp, "head-side") + inner(sp, "eye-side") + w)
    if "nap_eye" in s:
        # The nap body has its own, smaller face: glasses move to its eye,
        # a hat to where hats sit on it.
        (nx, ny), k, (ox, oy) = s["nap_eye"], s["nap_scale"], (s["eye_x"], s["eye_y"])
        if slot == "head":
            (ox, oy, kw, _), (nx, ny, kn, _) = build.SIDE_HATS[sp]["walk"], build.SIDE_HATS[sp]["nap"]
            k = kn / kw
        move = f'translate({nx} {ny}) scale({k}) translate({-ox} {-oy})'
        return inner(sp, "loaf-body") + inner(sp, "loaf-eyes") + f'<g transform="{move}">{w}</g>'
    move = f'translate({s["nap_drop"][0]} {s["nap_drop"][1]})'
    return (inner(sp, "tail-side") + inner(sp, "loaf-body") + inner(sp, "head-side", move) + inner(sp, "eye-side", move)
            + f'<g transform="{move}">{w}</g>')


def font(size, bold=True):
    try:
        return ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)
    except OSError:
        return ImageFont.load_default()


def main():
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="side-sheet-"))
    slot = {it: build.ITEMS[it][2] for it in items_side.ITEMS}
    species = list(build.SIDE)
    pairs = []
    for sp in species:
        for it, draw in items_side.ITEMS.items():
            wear = draw(build.SIDE[sp])
            if wear is None:
                continue
            front = (REPO / "godot" / "art" / "wear" / it / f"{sp}.svg").read_text(encoding="utf-8")
            for which in ("sit", "walk", "nap"):
                f = tmp / f"{sp}-{it}-{which}.svg"
                f.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 280" width="300" height="280">'
                             + pose(sp, which, front if which == "sit" else wear, slot[it]) + "</svg>", encoding="utf-8")
                pairs.append(f)
    lst = tmp / "_list.txt"
    lst.write_text("".join(f"{f.as_posix()}|{f.with_suffix('.png').as_posix()}\n" for f in pairs))
    subprocess.run([GODOT, "--headless", "-s", str(REPO / "design" / "studio" / "render.gd"), "--", str(lst), "3.0"],
                   check=True, capture_output=True)

    def sheet(name, which, title, crop, scale, of="face"):
        # crop: sp -> (x, y, w, h) in units; scale: px per unit of the cell.
        items = [it for it in items_side.ITEMS if slot[it] == of]
        rows = [sp for sp in species if any((tmp / f"{sp}-{it}-{which}.png").exists() for it in items)]
        cw = max(c[2] for c in crop.values()) * scale
        ch = max(c[3] for c in crop.values()) * scale
        left, top = 190, 110
        im = Image.new("RGBA", (int(left + cw * len(items) + 20), int(top + ch * len(rows) + 20)), BG)
        d = ImageDraw.Draw(im)
        d.text((24, 22), title, fill=INK, font=font(34))
        for c, it in enumerate(items):
            d.text((left + c * cw + cw / 2, top - 22), build.ITEMS[it][1], fill=INK, font=font(22), anchor="mm")
        for r, sp in enumerate(rows):
            d.text((24, top + r * ch + ch / 2), sp.capitalize(), fill=INK, font=font(22), anchor="lm")
            x, y, w, h = crop[sp]
            for c, it in enumerate(items):
                cell = Image.open(tmp / f"{sp}-{it}-{which}.png").convert("RGBA")
                cell = cell.crop((int(x * 3), int(y * 3), int((x + w) * 3), int((y + h) * 3)))
                cell = cell.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
                im.alpha_composite(cell, (int(left + c * cw + (cw - cell.width) / 2), int(top + r * ch + (ch - cell.height) / 2)))
        im.save(out / name)
        print(out / name, im.size)

    whole = {sp: (0, 40, 300, 240) for sp in species}
    sheet("front-sit.png", "sit", "For comparison: the same glasses sitting (unchanged)", {sp: (0, 20, 300, 260) for sp in species}, 1.0)
    sheet("side-walk.png", "walk", "Glasses from the side: walking", whole, 1.0)
    sheet("side-nap.png", "nap", "Glasses from the side: napping", {sp: (0, 100, 300, 180) for sp in species}, 1.0)
    # Close up on each walking face.
    close = {sp: (max(0, build.SIDE[sp]["eye_x"] - 75), max(0, build.SIDE[sp]["eye_y"] - 75), 150, 130) for sp in species}
    close["otter"] = (25, 105, 150, 130)
    sheet("side-close.png", "walk", "Glasses from the side: close up", close, 2.0)
    sheet("side-hats-walk.png", "walk", "Hoods and headphones from the side: walking", {sp: (0, 40, 240, 240) for sp in species}, 1.25, "head")
    sheet("side-hats-nap.png", "nap", "Hoods and headphones from the side: napping", {sp: (0, 100, 240, 180) for sp in species}, 1.25, "head")


if __name__ == "__main__":
    main()
