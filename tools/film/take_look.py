"""Look at a take frame by frame: contact sheets of any moment, and a hunt for one-frame pops.

A take is what vm_take.py brings back: every critter's window on every frame, and a log. Used for judging movement
(docs/animation-critique.md), where the faults are in single frames that a film at full speed hides.

    python tools/film/take_look.py TAKE marks
    python tools/film/take_look.py TAKE sheet MARK FROM TO COUNT OUT.png [--wide 520] [--cols 6] [--at X,Y]
    python tools/film/take_look.py TAKE pops [--species dragon]
    python tools/film/take_look.py TAKE flips [--species dragon]

marks  when each part of the take starts, and how long each pair waited before it acted.
sheet  COUNT frames evenly from FROM to TO seconds after the mark, each cell --wide screen px across (smaller is
       closer), following the critters, or held still at --at so a jump shows as one.
pops   frames where the outline changes far more than on the frames round it: a flash, a cut, something missing for
       one frame. It cannot tell a sneeze from a fault: look at a sheet of each.
flips  frames where a critter is its own mirror image of the frame before (it turned round with nothing in between),
       and frames where it is solid right up to the edge of its window (cut off). pops misses both. A head that flips
       on a body that does not is caught by neither: look at every turn frame by frame.
"""
import argparse
import json
import math
import statistics
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

TAKES = Path.home() / "Videos" / "Critter Overlay" / "takes"
CELL = 330


class Take:
    def __init__(self, name):
        self.dir = Path(name) if Path(name).is_dir() else TAKES / name / "frames"
        rows = [json.loads(q) for q in (self.dir / "frames.jsonl").read_text(encoding="utf-8").splitlines() if q.strip()]
        self.screen, self.frames = rows[0]["screen"], rows[1:]
        self.marks = [(k, f["mark"], f["t"]) for k, f in enumerate(self.frames) if "mark" in f]

    def part(self, mark):
        """The frames from a mark to the next."""
        at = [k for k, m, _ in self.marks] + [len(self.frames)]
        i = next((k for k, q in enumerate(self.marks) if q[1] == mark), None)
        if i is None:
            sys.exit(f"no mark {mark}: {[m for _, m, _ in self.marks]}")
        return self.frames[at[i]:at[i + 1]]

    def wins(self, f, species=None):
        """A frame's windows on the screen (one waiting off it is parked far away): (window, its picture)."""
        for w in f["wins"]:
            if w["x"] > -20000 and (species is None or w["sp"] == species) and (self.dir / w["png"]).exists():
                yield w, Image.open(self.dir / w["png"]).convert("RGBA")

    def shot(self, f, box, back=(48, 42, 66)):
        """What the screen showed inside box. The windows' colours come already multiplied by their alpha: pasted
        plainly, every soft edge and glow goes dark."""
        im = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), back)
        for w, p in self.wins(f):
            at = (round(w["x"] - self.screen[0] - box[0]), round(w["y"] - self.screen[1] - box[1]))
            to = (at[0], at[1], at[0] + p.width, at[1] + p.height)
            under = Image.composite(Image.new("RGB", p.size), im.crop(to), p.getchannel("A"))
            im.paste(ImageChops.add(under, p.convert("RGB")), to)
        return im


def sheet(t, a):
    part = t.part(a.mark)
    t0, cells = part[0]["t"], []
    tall = round(a.wide * 0.76)
    for q in range(a.count):
        want = a.start + (a.end - a.start) * q / max(1, a.count - 1)
        f = min(part, key=lambda f: abs(f["t"] - t0 - want))
        mids = [(w["x"] - t.screen[0] + p.width / 2, w["y"] - t.screen[1] + p.height / 2) for w, p in t.wins(f)]
        x, y = a.at or ((sum(m[0] for m in mids) / len(mids), sum(m[1] for m in mids) / len(mids)) if mids else (0, 0))
        box = (round(x - a.wide / 2), round(y - tall / 2), round(x + a.wide / 2), round(y + tall / 2))
        im = t.shot(f, box).resize((CELL, round(CELL * 0.76)), Image.LANCZOS)
        ImageDraw.Draw(im).text((4, 2), f"{f['t'] - t0:.2f}", fill="white")
        cells.append(im)
    w, h = cells[0].size
    out = Image.new("RGB", (w * a.cols, h * math.ceil(len(cells) / a.cols)))
    for q, im in enumerate(cells):
        out.paste(im, (q % a.cols * w, q // a.cols * h))
    out.save(a.out)
    print(a.out, out.size)


def pops(t, species):
    W, H = 320, round(320 * t.screen[3] / t.screen[2])
    k, last, rows, mark, t0 = W / t.screen[2], None, [], "", 0.0
    for f in t.frames:
        if "mark" in f:
            mark, t0 = f["mark"], f["t"]
        m = Image.new("L", (W, H))
        for w, p in t.wins(f, species):
            # small first, then what is solid: the glow round it is not its outline
            a = p.getchannel("A").resize((max(1, round(p.width * k)), max(1, round(p.height * k)))).point(lambda v: 255 if v > 150 else 0)
            m.paste(255, (round((w["x"] - t.screen[0]) * k), round((w["y"] - t.screen[1]) * k)), a)
        n = m.histogram()[255]
        if last and n and last[1]:
            rows.append((ImageChops.difference(m, last[0]).histogram()[255] / min(n, last[1]), mark, f["t"] - t0))
        last = (m, n)
    found = 0
    for i in range(6, len(rows) - 6):
        near = statistics.median(r[0] for r in rows[i - 6:i] + rows[i + 1:i + 7])
        if rows[i][0] > 0.35 and rows[i][0] > 4 * near + 0.05:
            found += 1
            print(f"{rows[i][1]} at {rows[i][2]:.2f} s: {rows[i][0]:.2f} of its outline changed, {near:.2f} on the frames round it")
    print(f"{found} to look at in {len(rows)} frames")


def flips(t, species):
    last, mark, t0, found, cut = {}, "", 0.0, 0, {}
    for f in t.frames:
        if "mark" in f:
            mark, t0 = f["mark"], f["t"]
        now = {}
        for i, (w, p) in enumerate(t.wins(f, species)):
            a = p.getchannel("A").point(lambda v: 255 if v > 200 else 0)
            for box in ((0, 0, p.width, 1), (0, p.height - 1, p.width, p.height), (0, 0, 1, p.height), (p.width - 1, 0, p.width, p.height)):
                if a.crop(box).histogram()[255] > 3:
                    cut.setdefault((mark, w["sp"]), []).append(f["t"] - t0)
                    break
            key = (w["sp"], i)
            now[key] = m = a.resize((96, 96))
            old = last.get(key)
            n = m.histogram()[255]
            if old is None or n < 60:
                continue
            same, mirrored = (sum(ImageChops.difference(m, q).histogram()[128:]) / n for q in (old, old.transpose(Image.FLIP_LEFT_RIGHT)))
            if same > 0.35 and mirrored < 0.45 * same:
                found += 1
                print(f"{mark} at {f['t'] - t0:.2f} s: the {w['sp']} turns into its mirror image ({same:.2f} changed, {mirrored:.2f} if it is flipped)")
        last = now
    for (m, sp), at in cut.items():
        print(f"{m}: the {sp} is cut off by the edge of its window in {len(at)} frames, first at {at[0]:.2f} s")
    print(f"{found} flips, {len(cut)} parts cut off, in {len(t.frames)} frames")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("take")
    sub = ap.add_subparsers(dest="what", required=True)
    sub.add_parser("marks")
    s = sub.add_parser("sheet")
    s.add_argument("mark")
    s.add_argument("start", type=float)
    s.add_argument("end", type=float)
    s.add_argument("count", type=int)
    s.add_argument("out")
    s.add_argument("--wide", type=int, default=520)
    s.add_argument("--cols", type=int, default=6)
    s.add_argument("--at", type=lambda v: tuple(float(q) for q in v.split(",")))
    for name in ("pops", "flips"):
        sub.add_parser(name).add_argument("--species")
    a = ap.parse_args()
    t = Take(a.take)
    if a.what == "sheet":
        sheet(t, a)
    elif a.what == "pops":
        pops(t, a.species)
    elif a.what == "flips":
        flips(t, a.species)
    else:
        for _, m, at in t.marks:
            part = t.part(m)
            act = next((f["t"] - at for f in part for q in f["pairs"] if q["stage"] == "act"), None)
            print(f"{at:7.1f} s  {m}  ({part[-1]['t'] - at:.1f} s)" + (f", acts after {act:.1f} s" if act is not None else ""))


if __name__ == "__main__":
    main()
