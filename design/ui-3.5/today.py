"""The three numbered sheets of today's screens (3.4.0), in today/.

Sheets 1 and 2 are the settings tour's contact sheets with a number and a
title put on them. Sheet 3 gathers what the tour does not cover: the tray
panel, the notes, the welcome, the Critter Studio and the report windows.
The pictures come from runs on the test VM (the settings tour, the welcome
tour, gui/tray_demo.tscn, --toast-demo and a Studio build film) and are not
kept in the repo: pass the folder that holds them.

    python design/ui-3.5/today.py TOUR_DIR
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
FONTS = HERE.parent.parent / "godot" / "fonts"
OUT = HERE / "today"
BG, INK, SUB, BADGE = (244, 239, 232), (58, 42, 34), (93, 81, 115), (74, 52, 102)


def font(name, size, weight):
    f = ImageFont.truetype(str(FONTS / name), size)
    axes = [weight, 100] if name == "Fredoka.ttf" else [weight]
    try:
        f.set_variation_by_axes(axes)
    except OSError:
        f.set_variation_by_axes([weight])
    return f


def header(canvas, n, title, lede):
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((44, 36, 108, 100), 16, fill=BADGE)
    d.text((76, 68), str(n), font=font("Fredoka.ttf", 36, 600), fill="white", anchor="mm")
    d.text((126, 68), title, font=font("Fredoka.ttf", 44, 600), fill=INK, anchor="lm")
    d.text((44, 128), lede, font=font("Nunito.ttf", 21, 600), fill=SUB, anchor="lm")


def wrap(n, title, lede, src, name):
    im = Image.open(src).convert("RGB")
    c = Image.new("RGB", (im.width + 40, im.height + 170), BG)
    c.paste(im, (20, 160))
    header(c, n, title, lede)
    c.save(OUT / name, optimize=True)


def around(tour):
    c = Image.new("RGB", (2400, 1440), BG)
    d = ImageDraw.Draw(c)
    header(c, 3, "Today: around the window",
           "The tray panel, the notes, the report windows, the welcome and the Critter Studio.")
    cap, small = font("Fredoka.ttf", 26, 600), font("Nunito.ttf", 17, 700)

    def put(path, x, y, scale=1.0, box=None, label=None, sub=None):
        im = Image.open(path).convert("RGBA")
        if box:
            im = im.crop(box)
        if scale != 1.0:
            im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        c.paste(im, (x, y), im)
        lx = x
        if label:
            d.text((x, y - 16), label, font=cap, fill=INK, anchor="ls")
            lx = x + round(d.textlength(label, font=cap)) + 12
        if sub:
            d.text((lx, y - 16), sub, font=small, fill=SUB, anchor="ls")
        return im.size

    other = tour / "other"
    x, y = 44, 230
    for mode, sub in (("running", "working"), ("paused", "paused"), ("napping", "away")):
        w, _ = put(other / f"tray-{mode}.png", x, y,
                   label="Tray panel" if mode == "running" else None, sub=sub)
        x += w + 26
    nx = x + 30
    for i in range(3):
        put(other / f"toast-{i}.png", nx, y + i * 118,
            label="Notes" if i == 0 else None, sub="six seconds each" if i == 0 else None)
    rx = nx + 400
    put(tour / "report-manual.png", rx, y, 0.72, label="Report a problem", sub="System, Help")
    put(tour / "report-crash.png", rx + 400, y, 0.72, label="Crash report", sub="after a crash")

    x, y = 44, 720
    for i in range(4):
        w, _ = put(other / f"welcome-{i}.png", x, y, 0.62,
                   label="Welcome" if i == 0 else None,
                   sub="four steps, shown once" if i == 0 else None)
        x += w + 22
    put(other / "screen" / "s-180.png", x + 30, y, 0.85, box=(66, 16, 1212, 735),
        label="Critter Studio", sub="its own window, opened from My critters")
    c.save(OUT / "3-around-the-window.png", optimize=True)


def main():
    tour = pathlib.Path(sys.argv[1])
    OUT.mkdir(exist_ok=True)
    wrap(1, "Today: the window's nine pages",
         "Critter Overlay 3.4.0, from the settings tour on the test VM. The top of each page.",
         tour / "critter-ui-today-3.4.0.png", "1-pages.png")
    wrap(2, "Today: further down each page",
         "The same pages scrolled down. Focus and System are three and four screens long.",
         tour / "critter-ui-today-3.4.0-lower.png", "2-pages-lower.png")
    around(tour)


if __name__ == "__main__":
    main()
