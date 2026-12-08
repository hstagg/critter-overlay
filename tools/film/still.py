"""One frame of a --film capture as a full-screen still, for store screenshots.

The capture's critter windows are pasted, at their own size and untouched, onto
a mock desktop from tools/desk drawn at the still's size. The test VM's screen
is 1280x800, so each critter keeps its place relative to the screen: its feet
(the bottom middle of what is drawn in its window) are moved in proportion to the larger work
area. The critters stay pixel for pixel what the game drew, at the size they
would be on a 1920x1080 screen at 100% scale (film with --zoom to show the
Size setting larger, as the store screenshots do).

  python tools/film/still.py CAPTURE out.png --t 12.4 [--scene spreadsheet]
      [--theme light] [--wall bloom] [--size 1920x1080] [--cursor 0.52,0.48]
  python tools/film/still.py CAPTURE sheet.png --sheet 24
      a contact sheet of 24 moments spread over the take, each labelled with
      its time, for picking --t

Needs Pillow, numpy and Edge (for tools/desk).
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "desk"))
from compose import load_frames, paste_premultiplied  # noqa: E402
from desk import Desk, cursor_sprite  # noqa: E402

TASKBAR = 48


def frame_at(frames, t):
    return min(frames, key=lambda f: abs(f["t"] - t))


def still(cap, head, frame, base, size, cursor=None):
    ax, ay, aw, ah = head["area"]
    W, H = size
    sx, sy = W / aw, (H - TASKBAR) / ah
    buf = np.asarray(base.convert("RGB"), dtype=np.float32).copy()
    for w in frame["wins"]:
        if w["x"] < -1000 or w.get("state", "live") != "live":
            continue
        im = Image.open(cap / w["png"]).convert("RGBA")
        # Solid pixels only, so a rarity glow or a soft shadow isn't taken for feet
        box = im.getchannel("A").point(lambda a: 255 if a > 200 else 0).getbbox()
        if not box:
            continue
        # The window is padded round the critter: its feet are the bottom
        # middle of what is drawn, not of the window.
        fx, fy = (box[0] + box[2]) / 2, box[3]
        x = round((w["x"] + fx - ax) * sx - fx)
        y = round((w["y"] + fy - ay) * sy - fy)
        paste_premultiplied(buf, im, x, y)
    out = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8))
    if cursor:
        c = cursor_sprite(1)
        out.paste(c, (round(cursor[0] * W), round(cursor[1] * H)), c)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("capture", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--t", type=float, default=0.0)
    p.add_argument("--sheet", type=int, default=0)
    p.add_argument("--scene", default="spreadsheet")
    p.add_argument("--theme", default="light")
    p.add_argument("--wall", default="")
    p.add_argument("--clock", default="")
    p.add_argument("--size", default="1920x1080")
    p.add_argument("--cursor", default="")
    a = p.parse_args()
    size = tuple(int(v) for v in a.size.split("x"))
    head, frames = load_frames(a.capture)
    spec = {"scene": a.scene, "theme": a.theme, "wall": a.wall, "clock": a.clock}
    base = Desk(spec, size, taskbar=TASKBAR, ss=1).base
    cursor = tuple(float(v) for v in a.cursor.split(",")) if a.cursor else None
    if not a.sheet:
        still(a.capture, head, frame_at(frames, a.t), base, size, cursor).save(a.out)
        print(a.out)
        return
    cols, tw = 4, 480
    th = round(tw * size[1] / size[0])
    rows = -(-a.sheet // cols)
    sheet = Image.new("RGB", (cols * tw, rows * th), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    end = frames[-1]["t"]
    for i in range(a.sheet):
        t = end * (i + 0.5) / a.sheet
        im = still(a.capture, head, frame_at(frames, t), base, size).resize((tw, th), Image.LANCZOS)
        x, y = (i % cols) * tw, (i // cols) * th
        sheet.paste(im, (x, y))
        d.rectangle([x, y, x + 70, y + 22], fill=(0, 0, 0))
        d.text((x + 6, y + 5), f"{t:.1f}", fill=(255, 255, 255))
    sheet.save(a.out)
    print(a.out)


if __name__ == "__main__":
    main()
