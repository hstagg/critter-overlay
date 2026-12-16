"""The toy sword on every species: sitting,
walking and napping, laid on as the rigs lay neckwear.

    python design/wear/sword_sheet.py OUT_DIR

Stacks each species' rig parts into its poses (as side_sheet.py does),
rasterises with Godot (the game's own SVG renderer, headless) and writes
sword-sheet.png. Neckwear rides the head: on the critters with one face the
whole head moves to the pose's neck; on those with two faces it is scaled
by the rig's k about the sitting neck and moved by its shift (critter.gd
_place_wear_on()).
"""
import pathlib
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from PIL import Image, ImageDraw  # noqa: E402
import items_large  # noqa: E402
import build  # noqa: E402
from side_sheet import REPO, GODOT, BG, INK, font  # noqa: E402

ART = REPO / "godot" / "art"
DIRS = {sp: ART / sp for sp in build.SPECIES}
DIRS["unicorn"] = ART / "unicorn" / "lavender"
DIRS["golden_kitten"] = ART / "golden_kitten" / "royal"

# The sitting pose, back to front: the body parts, then the head's.
SIT_BODY = {
    "kitten": ["tail", "body", "foot-l", "foot-r", "paws"],
    "golden_kitten": ["body", "foot-l", "foot-r", "paws"],
    "rabbit": ["tail", "body", "foot-l", "foot-r", "paws"],
    "duckling": ["tail", "body", "foot-l", "foot-r", "wing-l", "wing-r"],
    "hedgehog": ["foot-l", "foot-r", "body", "paw-l", "paw-r"],
    "turtle": ["body", "foot-l", "foot-r"],
    "squirrel": ["tail", "foot-l", "foot-r", "body", "paws"],
    "otter": ["tail", "foot-l", "foot-r", "body", "paws"],
    "panda": ["body", "foot-l", "foot-r"],
    "unicorn": ["tail", "body"],
}
HEAD = ["ear-l", "ear-r", "head", "eyes", "nose", "beak", "tuft"]
# One face: the head's sitting and walking necks (the rigs' head_at).
ONE_FACE = {
    "kitten": ((150, 190), (112, 198)),
    "golden_kitten": ((150, 190), (112, 198)),
    "rabbit": ((150, 196), (120, 206)),
    "duckling": ((150, 196), (126, 196)),
    "panda": ((150, 181), (120, 199)),
}
# Two faces: the sitting neck, the walking neck, neckwear's walking shift
# and its size on the side face (the rigs' wear_* numbers).
TWO_FACE = {
    "hedgehog": ((150, 194), (110, 224), (-14, 14), 0.8),
    "turtle": ((162, 230), (106, 220), (-42, 10), 0.8),
    "squirrel": ((134, 194), (117, 199), (-35, 31), 0.8),
    "otter": ((124, 174), (122, 217), (-16, 13), 0.8),
    "unicorn": ((150, 183), (116.5, 185), (-22.5, 32), 0.8),
}
NECK = {"hedgehog": (150, 194), "turtle": (162, 232), "squirrel": (134, 194), "otter": (124, 174), "unicorn": (150, 186)}
VIEW = (-20, -40, 340, 340)
PX = 2.0


def inner(sp, part, move=""):
    p = DIRS[sp] / f"{part}.svg"
    if not p.exists():
        return ""
    s = p.read_text(encoding="utf-8")
    g = s[s.index(">") + 1:s.rindex("</svg>")]
    return f'<g transform="{move}">{g}</g>' if move else g


def body(art):
    return art[art.index(">") + 1:art.rindex("</svg>")]


def legs(sp):
    names = sorted(p.stem for p in DIRS[sp].glob("leg-*.svg"))
    return [n for n in names if n.endswith("-far")] + [n for n in names if not n.endswith("-far")]


def sit(sp, item):
    return "".join(inner(sp, n) for n in SIT_BODY[sp]) + "".join(inner(sp, n) for n in HEAD) + body(item)


def walk(sp, item):
    if sp in ONE_FACE:
        (sx, sy), (wx, wy) = ONE_FACE[sp]
        move = f"translate({wx - sx} {wy - sy})"
        head = "".join(inner(sp, n) for n in HEAD) + body(item)
        return "".join(inner(sp, n) for n in legs(sp)) + inner(sp, "walk-body") + f'<g transform="{move}">{head}</g>'
    (hx, hy), (wx, wy), (dx, dy), k = TWO_FACE[sp]
    nx, ny = NECK[sp]
    # The point P of the drawing lands at walk + (neck - head) + (P - neck) k + shift.
    tx, ty = wx - hx + nx + dx, wy - hy + ny + dy
    placed = f'<g transform="translate({tx} {ty}) scale({k}) translate({-nx} {-ny})">{body(item)}</g>'
    return (inner(sp, "tail-side") + "".join(inner(sp, n) for n in legs(sp)) + inner(sp, "walk-body")
            + inner(sp, "head-side") + inner(sp, "eye-side") + placed)


def main():
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="sword-sheet-"))
    looks = {"sword": items_large.toy_sword}
    species = list(build.SPECIES)
    jobs = []
    for sp in species:
        for name, draw in looks.items():
            item = draw(build.SPECIES[sp])
            for which, stack in (("sit", sit), ("walk", walk)):
                f = tmp / f"{sp}-{name}-{which}.svg"
                f.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, VIEW))}" '
                             f'width="{VIEW[2]}" height="{VIEW[3]}">' + stack(sp, item) + "</svg>", encoding="utf-8")
                jobs.append(f)
    lst = tmp / "_list.txt"
    lst.write_text("".join(f"{f.as_posix()}|{f.with_suffix('.png').as_posix()}\n" for f in jobs))
    subprocess.run([GODOT, "--headless", "--log-file", str(tmp / "godot.log"), "-s",
                    str(REPO / "design" / "studio" / "render.gd"), "--", str(lst), str(PX)], check=True, capture_output=True)
    cols = [(n, w) for n in looks for w in ("sit", "walk")]
    cw, ch = int(VIEW[2] * 0.7), int(VIEW[3] * 0.7)
    left, top = 170, 90
    im = Image.new("RGBA", (left + cw * len(cols) + 20, top + ch * len(species) + 20), BG)
    d = ImageDraw.Draw(im)
    d.text((24, 20), "Toy sword: every species, sitting and walking", fill=INK, font=font(30))
    for c, (n, w) in enumerate(cols):
        d.text((left + c * cw + cw / 2, top - 18), f"{n}, {w}", fill=INK, font=font(20), anchor="mm")
    for r, sp in enumerate(species):
        d.text((20, top + r * ch + ch / 2), sp.replace("_", " ").capitalize(), fill=INK, font=font(20), anchor="lm")
        for c, (n, w) in enumerate(cols):
            png = tmp / f"{sp}-{n}-{w}.png"
            if png.exists():
                cell = Image.open(png).convert("RGBA").resize((cw, ch), Image.LANCZOS)
                im.alpha_composite(cell, (left + c * cw, top + r * ch))
    im.save(out / "sword-sheet.png")
    print(out / "sword-sheet.png", im.size)


if __name__ == "__main__":
    main()
