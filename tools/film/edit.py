"""Cut a --film capture into a finished vertical clip: camera, slow motion,
effects, titles and sound, all timed to what the critters actually do.

  python tools/film/edit.py CAPTURE out.mp4 --cut cut.json

main.gd --film logs every frame's windows plus what each critter is doing
(species, tier, mode, act) and which pairs are running. This finds events in
that log and hangs the edit on them, so a cut written once works on any take.

Events (the "on" field anywhere below):
  pair_start, pair_act, pair_end   a pair walks over / starts acting / ends
  act:NAME, act:*                  a critter starts a behaviour (groom, hunt...)
  act_end:NAME                     ...and ends it (a hunt's pounce is 0.6 s before)
  arrive                           a critter appears
  t:SECONDS                        a fixed moment in the capture
  mark:NAME                        a moment the game marked in the log (the
                                   Studio build: open, saved, closed, done)
Add "nth": 1 to use the second occurrence, and "offset": -0.3 to shift it.
Pushes and sfx also take "at": OUTPUT_SECONDS in place of "on", for cuts
that should work the same on any take.

The cut (JSON, every key optional):
  "fps": 30                         output rate; capture at --fixed-fps 60 for
                                    clean slow motion
  "shutter": 4                      motion blur: blend up to 4 capture frames
                                    into each output frame (fast throws)
  "from": {"on": "pair_start", "lead": 1.5}, "length": 9
                                    where the clip starts (capture seconds
                                    before the event) and how long it runs
                                    (output seconds)
  "camera": {"mode": "pair"|"follow"|"all", "tight": 0.55,
             "targets": [{"t": 0, "tier": "common"}, {"t": 2.2, "tier": "rare"}],
             "push": [{"on": "pair_act", "tight": 0.36, "hold": 2.0}]}
                                    tight = crop height / screen height; push
                                    eases in at the event and back after hold
  "slowmo": [{"on": "pair_act", "before": 0.1, "dur": 1.2, "speed": 0.4}]
  "fast": [{"on": "mark:open", "until": "mark:saved", "speed": 8, "ramp": 2.0}]
                                    played faster from one event to another,
                                    easing in and out over ramp capture seconds
  "until": {"on": "mark:done", "after": 0}
                                    in place of "length": the clip ends at this
                                    event (plus after capture seconds)
  "fx": [{"on": "pair_act", "kind": "hearts"|"sparkles"|"stars"|"impact"|
          "flash"|"spotlight", "dur": 1.5, "who": "a"|"b"|"pair"}]
  "fx" also takes {"t": 0, "kind": "dark", "dur": 1.5}: the screen held near
  black from t, lifting over the last 0.2 s (pair it with a flash)
  "overlays": [{"t": 6.5, "dur": 3, "image": "row.png", "y": 1450, "w": 900}]
                                    an image popped in like a title (t output s)
  Titles and cards stay inside the feeds' safe area: the bottom 480 px sit
  under TikTok's and Reels' caption and the right 180 px under their buttons.
  "titles": [{"t": 0.0, "dur": 2.5, "text": "...", "pos": "top"|"bottom"|"centre",
              "size": 84, "plate": false}]  (t in output seconds; plate puts the
                                    text on a dark rounded plate, for busy screens;
                                    "on" an event, with "delay", in place of t;
                                    pos may be a y in px, and "x" a centre in
                                    px, for a label over one critter)
  "cursor": {"scale": 1.6, "trail": true, "rings": true}
                                    draws the pointer the capture logged (the
                                    Studio build): a soft trail behind it when
                                    sped up, a ring where it clicks
  "cards": [{"on": "...", "delay": 0.4, "dur": 3, "name": "Sea otter",
             "sub": "Rare  ·  1 in 25", "tier": "rare", "pos": 330}]
                                    pos (a y in px, or top/centre/bottom) moves a card
                                    off the bottom
  "sfx": [{"on": "pair_act", "sound": "sparkle"|"pop"|"whoosh"|"boing"|
           "bloop"|"chime"|"motif"|"game:otter"|"file:name.wav", "gain": 0.8}]
                                    motif is the brand's four-note signature
  "music": {"file": "bed.mp3", "gain": 0.5, "drop": 29.2, "at": 2.2, "fade": 1.0}
                                    drop/at line a moment of the track up with an
                                    output second (or give "start" in the track)
The cut as filled from --var is written beside the clip as <out>.cut.json.
Sound and music file names are looked up in --sounds DIR (licensed files stay
out of this public repo). --music FILE --drop S overrides the cut's music.
  "frame": [1920, 1080]              the output size (default 1080x1920, vertical);
                                    a landscape frame crops the screen at its own
                                    aspect; titles and cards then sit 150 px from
                                    the top and 170 px from the bottom
  "backdrop": "studio" | "image.png"   studio is a soft brand-coloured set for
                                    close-ups; default is the mock work screen
  "desk": {"scene": "spreadsheet", "theme": "light", "wall": "bloom",
           "clock": "14:32", "motion": [...]}
                                    a mock Windows desktop from tools/desk
                                    (scenes, wallpapers and motion are listed
                                    there), drawn at "ss" times the screen
                                    (default 2) so it stays sharp close up
  "look": {"kind": "phone", "wall": "#d8c8b8", "zoom": [[0, 1.0], [11, 1.12]]}
                                    the desktop on a monitor filmed by a phone
                                    (tools/desk/phone.py); the camera block is
                                    then ignored
  "camera" mode "fixed" holds on a place, "x" and "y" as fractions of the
  screen (a corner, an edge), with "tight" as usual; either may be a list of
  [output s, fraction] keys, a pan (eased by "lag", 0.08 a frame)
  "camera" mode "cursor" follows the logged pointer while the Studio or Settings is up,
  then the critters as "pair" does; "lag" (0.08) is how fast it catches up.
  "camera" also takes "tight": "full" (the whole desktop across the frame,
  with "surround" [r, g, b] above and below, room for titles), "intro":
  {"tight": "full", "hold": 1.8} to open on the whole desktop and then ease
  to "tight", and "ease" (0.12 default; lower is a slower push); "anchor": "bottom" keeps the
  crop on the screen's bottom edge (the taskbar stays in a landscape frame)
  "voiceover": {"file": "vo.wav", "at": 0.2, "gain": 1.0, "duck": 0.3}
                                    narration from tools/film/vo.py, starting at
                                    output second at; the music drops to duck
                                    times its gain while the voice speaks
  "captions": {"max_words": 3, "size": 96, "y": 1250, "accent": [255, 206, 84]}
                                    the voiceover's words a few at a time, the
                                    word being said in the accent colour (from
                                    vo.words.json beside the voiceover, or
                                    "words": FILE); a chunk never spans two lines
                                    of the script
  "split": {"ratio": 0.5, "card": {"title": "...", "tag": "story time"}}
                                    a story pane on top (a card drawn here, or
                                    "top": "image.png") and the camera's view in
                                    the band below; captions then sit on the seam

Needs Pillow, numpy and ffmpeg on PATH.
"""

import argparse
import json
import math
import random
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1] / "desk"))
from compose import load_frames, mock_backdrop, paste_premultiplied  # noqa: E402

W, H = 1080, 1920
SR = 48000
ROOT = Path(__file__).resolve().parents[2]
FONT = ROOT / "godot" / "fonts" / "Fredoka.ttf"
TIER = {"common": (240, 236, 246), "rare": (74, 150, 235), "epic": (222, 76, 140),
        "legendary": (246, 190, 60)}


# --- Events --------------------------------------------------------------------

def find_events(frames, fps_in):
    """Every event in the capture as dicts with t (capture s), kind, name, who."""
    ev = []
    prev_act, prev_stage, seen = {}, {}, set()
    for i, fr in enumerate(frames):
        t = i / fps_in
        if fr.get("mark"):
            ev.append({"t": t, "kind": "mark", "name": fr["mark"], "pos": []})
        pos = {w["id"]: (w["x"] + _size(w) / 2, w["y"] + _size(w) / 2) for w in fr["wins"] if "id" in w}
        for w in fr["wins"]:
            if "id" not in w:
                continue
            if w["id"] not in seen:
                seen.add(w["id"])
                ev.append({"t": t, "kind": "arrive", "name": w["sp"], "pos": [pos[w["id"]]], "tier": w["tier"]})
            a = w.get("act", "")
            was = prev_act.get(w["id"], "")
            if was and a != was:
                ev.append({"t": t, "kind": "act_end", "name": was, "pos": [pos[w["id"]]], "tier": w["tier"]})
            if a and a != was:
                ev.append({"t": t, "kind": "act", "name": a, "pos": [pos[w["id"]]], "tier": w["tier"]})
            prev_act[w["id"]] = a
        live = set()
        for p in fr.get("pairs", []):
            key = (p["a"], p["b"], p["name"])
            live.add(key)
            pp = [pos.get(p["a"]), pos.get(p["b"])]
            pp = [q for q in pp if q]
            if key not in prev_stage:
                ev.append({"t": t, "kind": "pair_start", "name": p["name"], "pos": pp, "ids": [p["a"], p["b"]]})
            if p["stage"] == "act" and prev_stage.get(key) != "act":
                ev.append({"t": t, "kind": "pair_act", "name": p["name"], "pos": pp, "ids": [p["a"], p["b"]]})
            prev_stage[key] = p["stage"]
        for key in list(prev_stage):
            if key not in live:
                ev.append({"t": t, "kind": "pair_end", "name": key[2], "pos": [], "ids": [key[0], key[1]]})
                del prev_stage[key]
    return ev


def _size(w):
    return w.get("_w", 0)


def pick(events, spec):
    """The event a cut entry hangs on, or None."""
    on = spec["on"]
    if on.startswith("t:"):
        return {"t": float(on[2:]) + spec.get("offset", 0.0), "kind": "t", "pos": [], "name": ""}
    if on.startswith("act:") or on.startswith("act_end:") or on.startswith("mark:"):
        kind, name = on.split(":", 1)
        hits = [e for e in events if e["kind"] == kind and (name == "*" or e["name"] == name)]
    else:
        hits = [e for e in events if e["kind"] == on]
    n = spec.get("nth", 0)
    if n >= len(hits):
        return None
    e = dict(hits[n])
    e["t"] += spec.get("offset", 0.0)
    return e


# --- Time ----------------------------------------------------------------------

def time_map(t0, length, fps_out, slowmo, events, fast=(), end=None):
    """Capture time for each output frame, slower inside slowmo windows and
    faster inside fast ones. With end (a capture second) the clip runs until
    it, else for length output seconds."""
    wins = []
    for s in slowmo:
        e = pick(events, s)
        if e:
            a = e["t"] - s.get("before", 0.1)
            # ease into and out of the slow part over 0.15 s so it reads as a ramp
            wins.append((a - 0.15, a + s.get("dur", 1.0) + 0.15, s.get("speed", 0.5), 0.15))
    for f in fast:
        e = pick(events, f)
        e2 = pick(events, {"on": f["until"], "offset": f.get("until_offset", 0.0)}) if f.get("until") else None
        if e:
            wins.append((e["t"], e2["t"] if e2 else math.inf, f.get("speed", 6.0), f.get("ramp", 1.5)))

    def speed(t):
        for a, b, sp, ramp in wins:
            if a <= t <= b:
                k = min(1.0, (t - a) / ramp, (b - t) / ramp)
                return 1.0 + (sp - 1.0) * max(0.0, k)
        return 1.0

    out, t = [], t0
    n = math.inf if end is not None else int(length * fps_out)
    while len(out) < n and (end is None or t <= end):
        out.append(t)
        t += speed(t) / fps_out
    return out


def to_out(src_times, t):
    """Output seconds at which capture time t is shown."""
    i = int(np.searchsorted(src_times, t))
    return i


# --- Drawing helpers -----------------------------------------------------------

def heart(d, cx, cy, r, fill):
    pts = []
    for k in range(40):
        a = k / 40 * 2 * math.pi
        x = 16 * math.sin(a) ** 3
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x * r / 17, cy + y * r / 17))
    d.polygon(pts, fill=fill)


def sparkle(d, cx, cy, r, fill, rot=0.0):
    pts = []
    for k in range(8):
        a = rot + k * math.pi / 4
        rr = r if k % 2 == 0 else r * 0.28
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=fill)


def star5(d, cx, cy, r, fill, rot=0.0):
    pts = []
    for k in range(10):
        a = rot - math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=fill)


def scale_premultiplied(im, s):
    """Resize a premultiplied RGBA window grab without premultiplying it again."""
    if s == 1:
        return im
    pm = Image.frombuffer("RGBa", im.size, im.tobytes(), "raw", "RGBa", 0, 1)
    pm = pm.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return Image.frombuffer("RGBA", pm.size, pm.tobytes(), "raw", "RGBA", 0, 1)


def studio_backdrop(sw, sh, rng):
    """A soft lavender set with out-of-focus lights: reads well at any zoom."""
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    r = np.sqrt(((xx - sw * 0.5) / sw) ** 2 + ((yy - sh * 0.62) / sh) ** 2)
    inner, outer = np.array([250, 244, 255], np.float32), np.array([214, 196, 240], np.float32)
    px = inner + (outer - inner) * np.clip(r / 0.75, 0, 1)[..., None]
    img = Image.fromarray(px.astype(np.uint8)).convert("RGBA")
    dots = Image.new("RGBA", (sw, sh))
    d = ImageDraw.Draw(dots)
    for _ in range(26):
        x, y, rad = rng.uniform(0, sw), rng.uniform(0, sh * 0.7), rng.uniform(30, 110)
        col = rng.choice([(255, 214, 236), (220, 206, 255), (255, 240, 210), (206, 232, 255)])
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=col + (int(rng.uniform(60, 130)),))
    img.alpha_composite(dots.filter(ImageFilter.GaussianBlur(18)))
    floor = Image.new("RGBA", (sw, sh))
    ImageDraw.Draw(floor).ellipse([-sw * 0.2, sh * 0.78, sw * 1.2, sh * 1.5], fill=(196, 176, 228, 120))
    img.alpha_composite(floor.filter(ImageFilter.GaussianBlur(40)))
    return img.convert("RGB")


def draw_cursor(shot, frames, fi, prev_fi, cfg, im, small, presses, t_out, origin, ss, crop):
    """The logged pointer onto the screen shot: rings where it pressed, a soft
    trail of where it was since the last output frame (sped-up footage), and
    the arrow, a little smaller while the button is down."""
    sx, sy = origin
    x0, y0 = crop
    at = lambda c: ((c[0] - sx) * ss - x0, (c[1] - sy) * ss - y0)  # noqa: E731
    over = Image.new("RGBA", shot.size)
    d = ImageDraw.Draw(over)
    if cfg.get("rings", True):
        for t0, px, py in presses:
            k = (t_out - t0) / 0.38
            if 0 <= k <= 1:
                x, y = at((px, py))
                r = (10 + 26 * (1 - (1 - k) ** 3)) * ss
                d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, int(220 * (1 - k))), width=max(2, int(3 * ss)))
    f0 = int(fi)
    if cfg.get("trail", True) and fi - prev_fi > 2:
        steps = 5
        for j in range(steps, 0, -1):
            g = int(f0 - (fi - prev_fi) * j / (steps + 1))
            c = frames[max(0, min(g, len(frames) - 1))].get("cursor")
            if c:
                x, y = at(c)
                ghost = im.copy()
                ghost.putalpha(ghost.getchannel("A").point(lambda v, a=0.32 * (1 - j / (steps + 1)): int(v * a)))
                over.paste(ghost, (int(x), int(y)), ghost)
    c = frames[min(f0, len(frames) - 1)]["cursor"]
    x, y = at(c)
    arrow = small if c[2] else im
    over.paste(arrow, (int(x), int(y)), arrow)
    shot.paste(over, (0, 0), over)


def ease_out_back(x):
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def text_img(text, size, fill=(255, 255, 255), stroke=(45, 30, 60), sw=None):
    f = ImageFont.truetype(str(FONT), size)
    sw = max(3, size // 12) if sw is None else sw
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    box = [int(round(v)) for v in tmp.multiline_textbbox((0, 0), text, font=f, stroke_width=sw, align="center", spacing=size // 6)]
    im = Image.new("RGBA", (box[2] - box[0] + 20, box[3] - box[1] + 20))
    ImageDraw.Draw(im).multiline_text((10 - box[0], 10 - box[1]), text, font=f, fill=fill, stroke_width=sw,
                                      stroke_fill=stroke, align="center", spacing=size // 6)
    return im


def plate(im, pad=34, fill=(28, 22, 40, 205)):
    """A title on a soft dark plate, readable over a busy desktop."""
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], 34, fill=fill)
    out.alpha_composite(im, (pad, pad // 2))
    return out


def card_img(name, sub, tier):
    col = TIER.get(tier, TIER["common"])
    n = text_img(name, 92, stroke=tuple(int(c * 0.45) for c in col))
    s = text_img(sub, 50, fill=(255, 255, 255), stroke=(40, 30, 50), sw=4)
    w = max(n.width, s.width) + 90
    h = n.height + s.height + 50
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 46, fill=col + (235,))
    d.rounded_rectangle([8, 8, w - 9, h - 9], 40, outline=(255, 255, 255, 170), width=4)
    im.alpha_composite(n, ((w - n.width) // 2, 18))
    im.alpha_composite(s, ((w - s.width) // 2, n.height + 22))
    return im


def bold(size, weight=b"Bold"):
    """Fredoka at a heavier weight: the file is a variable font that loads as Light."""
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_name(weight)
    return f


def caption_chunks(words, max_words, at):
    """The voiceover's words in groups of up to max_words, each with the output
    seconds it shows for. A group ends at a script line or after . ? ! , so
    phrases stay whole, and it stays up until the next one unless the voice
    pauses (then it leaves 0.35 s after its last word)."""
    groups, cur = [], []
    for k, w in enumerate(words):
        cur.append(w)
        nxt = words[k + 1] if k + 1 < len(words) else None
        if (len(cur) >= max_words or nxt is None or nxt["line"] != w["line"]
                or w["w"][-1:] in ".?!,"):
            groups.append(cur)
            cur = []
    out = []
    for k, g in enumerate(groups):
        t0 = g[0]["t0"] + at
        end = g[-1]["t1"] + at + 0.35
        if k + 1 < len(groups):
            nxt = groups[k + 1][0]["t0"] + at
            end = min(end, nxt) if nxt - (g[-1]["t1"] + at) > 0.6 else nxt
        out.append((t0, end, [(w["w"].strip(".,?!"), w["t0"] + at) for w in g]))
    return out


def caption_img(words, active, size, accent):
    """One caption group, the word being said (index active) in the accent colour."""
    f = bold(size)
    sw = max(5, size // 8)                      # heavy outline: captions sit on busy screens
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    space = tmp.textlength(" ", font=f)
    boxes = [tmp.textbbox((0, 0), w, font=f, stroke_width=sw) for w in words]
    m = 24                                      # margin for the shadow
    width = sum(b[2] - b[0] for b in boxes) + space * (len(words) - 1) + 2 * m
    top = min(b[1] for b in boxes)
    height = max(b[3] for b in boxes) - top + 2 * m
    im = Image.new("RGBA", (int(width), int(height)))
    shadow = Image.new("RGBA", im.size)
    d, ds = ImageDraw.Draw(im), ImageDraw.Draw(shadow)
    x = m
    for k, (w, b) in enumerate(zip(words, boxes)):
        ds.text((x - b[0], m - top + size // 14), w, font=f, fill=(20, 10, 30, 170), stroke_width=sw,
                stroke_fill=(20, 10, 30, 170))
        d.text((x - b[0], m - top), w, font=f, fill=tuple(accent) if k == active else (255, 255, 255),
               stroke_width=sw, stroke_fill=(45, 30, 60))
        x += b[2] - b[0] + space
    shadow = shadow.filter(ImageFilter.GaussianBlur(size // 16))
    shadow.alpha_composite(im)
    return shadow


def wrap(text, font, width):
    lines, cur = [], ""
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    for w in text.split():
        trial = f"{cur} {w}".strip()
        if cur and d.textlength(trial, font=font) > width:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    return lines + [cur] if cur else lines


def story_card(w, h, title, tag, rng):
    """The top pane of a split: our own soft card with the story's opening line,
    on the studio set. Deliberately not a copy of any site's post."""
    pane = studio_backdrop(w, h, rng).convert("RGBA")
    pad, cw = 70, w - 140
    tf = bold(76, b"SemiBold")
    gf = bold(40)
    lines = wrap(title, tf, cw - 2 * pad)
    line_h = 92
    ch = 60 + 64 + 30 + line_h * len(lines) + 60
    x0, y0 = 70, max(60, (h - ch) // 2)
    shadow = Image.new("RGBA", (w, h))
    ImageDraw.Draw(shadow).rounded_rectangle([x0 + 6, y0 + 14, x0 + cw + 6, y0 + ch + 14], 48, fill=(90, 60, 130, 70))
    pane.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(pane)
    d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], 48, fill=(255, 252, 250, 250))
    if tag:
        tw = d.textlength(tag, font=gf)
        d.rounded_rectangle([x0 + pad, y0 + 56, x0 + pad + tw + 48, y0 + 56 + 64], 32, fill=(236, 120, 170, 255))
        d.text((x0 + pad + 24, y0 + 56 + 32), tag, font=gf, fill=(255, 255, 255), anchor="lm")
    y = y0 + 56 + 64 + 30
    for ln in lines:
        d.text((x0 + pad, y), ln, font=tf, fill=(74, 44, 36))   # the warm dark brown of the art
        y += line_h
    return pane


# --- Particles -----------------------------------------------------------------

class Burst:
    """A one-off particle burst in screen coordinates, drawn in output space."""

    def __init__(self, kind, t0, origin, dur, rng):
        self.kind, self.t0, self.dur = kind, t0, dur
        n = {"hearts": 9, "sparkles": 16, "stars": 12, "impact": 1}.get(kind, 0)
        self.p = []
        for _ in range(n):
            a = rng.uniform(-math.pi * 0.95, -math.pi * 0.05) if kind == "hearts" else rng.uniform(0, 2 * math.pi)
            v = rng.uniform(140, 320) if kind != "hearts" else rng.uniform(90, 200)
            self.p.append({"x": origin[0] + rng.uniform(-30, 30), "y": origin[1] + rng.uniform(-40, 10),
                           "vx": math.cos(a) * v, "vy": math.sin(a) * v, "r": rng.uniform(14, 30),
                           "rot": rng.uniform(0, 6.28), "spin": rng.uniform(-3, 3),
                           "delay": rng.uniform(0, 0.35), "hue": rng.random()})
        self.origin = origin

    def shift(self, x, y):
        dx, dy = x - self.origin[0], y - self.origin[1]
        self.origin = (x, y)
        for q in self.p:
            q["x"] += dx
            q["y"] += dy

    def draw(self, d, t, cam, scale):
        age = t - self.t0
        if age < 0 or age > self.dur:
            return
        ox, oy = cam
        if self.kind == "impact":
            k = age / min(self.dur, 0.45)
            if k > 1:
                return
            r = (40 + 220 * ease_out_back(min(k, 1))) * scale
            cx, cy = (self.origin[0] - ox) * scale, (self.origin[1] - oy) * scale
            a = int(230 * (1 - k))
            wd = max(3, int(16 * (1 - k) * scale))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(236, 120, 190, a), width=wd + 4)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, a), width=max(1, wd // 2))
            return
        for q in self.p:
            age_q = age - q["delay"]
            if age_q < 0:
                continue
            life = age_q / (self.dur - q["delay"])
            if life > 1:
                continue
            g = 60 if self.kind == "hearts" else 260
            x = q["x"] + q["vx"] * age_q
            y = q["y"] + q["vy"] * age_q + 0.5 * g * age_q * age_q * (0.2 if self.kind == "hearts" else 1)
            if self.kind == "hearts":
                x += math.sin(age_q * 5 + q["rot"]) * 12
            pop = min(1.0, age_q / 0.18)
            # sizes follow the zoom only gently, or a close-up buries the critter
            r = q["r"] * ease_out_back(pop) * (1 - life * 0.35) * min(scale, 1.8)
            a = int(255 * min(1.0, (1 - life) * 2.2))
            cx, cy = (x - ox) * scale, (y - oy) * scale
            if self.kind == "hearts":
                heart(d, cx, cy, r * 1.3 + 4 * scale, (200, 60, 120, a))
                heart(d, cx, cy, r * 1.3, (255, 110 + int(q["hue"] * 60), 160 + int(q["hue"] * 30), a))
            elif self.kind == "sparkles":
                rot = q["rot"] + q["spin"] * age_q
                sparkle(d, cx, cy, r * 1.35, (246, 176, 40, a), rot)
                sparkle(d, cx, cy, r * 0.8, (255, 252, 226, a), rot)
            else:
                rot = q["rot"] + q["spin"] * age_q
                star5(d, cx, cy, r * 1.2, (232, 130, 30, a), rot)
                star5(d, cx, cy, r * 0.95, (255, 220 + int(q["hue"] * 30), 80, a), rot)


# --- Sound ---------------------------------------------------------------------

def synth(name, rng):
    """Small owned sound effects, made here so every clip has sound from day one."""
    def env(n, attack, decay):
        e = np.ones(n)
        a = max(1, int(attack * SR))
        e[:a] = np.linspace(0, 1, a)
        e[a:] = np.exp(-np.arange(n - a) / (decay * SR))
        return e
    t = lambda s: np.arange(int(s * SR)) / SR  # noqa: E731
    if name == "sparkle":
        out = np.zeros(int(1.2 * SR))
        for k in range(7):
            f = rng.choice([1568, 1760, 2093, 2349, 2637, 3136, 3520])
            st = int(k * 0.06 * SR)
            x = t(0.6)
            s = (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * f * 2.01 * x)) * env(len(x), 0.002, 0.12)
            out[st:st + len(s)] += s * 0.22
        return out
    if name == "chime":
        x = t(1.6)
        out = sum(np.sin(2 * np.pi * f * x) * env(len(x), 0.003, d) * g
                  for f, d, g in [(1046.5, 0.5, 0.4), (1568, 0.4, 0.25), (2093, 0.3, 0.18), (3136, 0.2, 0.08)])
        return out
    if name == "motif":
        # The signature: the same four bell notes (G5 C6 E6 G6) on every reveal,
        # so the brand has a sound people come to know.
        out = np.zeros(int(1.6 * SR))
        for k, f in enumerate([783.99, 1046.5, 1318.5, 1568.0]):
            x = t(1.2)
            s = sum(np.sin(2 * np.pi * f * r * x) * env(len(x), 0.002, d) * g
                    for r, d, g in [(1, 0.45, 0.5), (2.76, 0.12, 0.18), (5.4, 0.05, 0.07)])
            st = int(k * 0.085 * SR)
            out[st:st + len(s)] += s * (0.8 + 0.07 * k)
        return out * 0.5
    if name == "pop":
        x = t(0.18)
        f = 900 * np.exp(-x * 18) + 280
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(x), 0.001, 0.04) * 0.7
    if name == "bloop":
        x = t(0.3)
        f = 380 + 520 * (1 - np.exp(-x * 14))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(x), 0.004, 0.08) * 0.6
    if name == "boing":
        x = t(0.5)
        f = 210 * (1 + 0.5 * np.exp(-x * 6) * np.sin(2 * np.pi * 16 * x)) + 90 * np.exp(-x * 5)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(x), 0.002, 0.16) * 0.6
    if name == "whoosh":
        x = t(0.7)
        noise = np.random.default_rng(1).standard_normal(len(x))
        cut = 0.02 + 0.25 * np.sin(np.pi * x / x[-1])
        y = np.zeros_like(noise)
        acc = 0.0
        for i, (n, c) in enumerate(zip(noise, cut)):
            acc += c * (n - acc)
            y[i] = acc
        return y * np.sin(np.pi * x / x[-1]) ** 2 * 0.9
    raise ValueError(f"unknown sound {name}")


def load_wav(path):
    """Any audio file as mono float at SR, through ffmpeg."""
    raw = subprocess.run([shutil.which("ffmpeg"), "-loglevel", "error", "-i", str(path), "-f", "f32le",
                          "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def mix_audio(length, cues, music, rng, voice=None):
    track = np.zeros(int(length * SR) + SR)
    bed = np.zeros_like(track)
    if music:
        m = load_wav(music["file"])
        m = m[int(music.get("start", 0) * SR):][:len(track)]
        fade = int(music.get("fade", 1.0) * SR)
        g = np.full(len(m), music.get("gain", 0.5))
        if fade and len(m) > fade:
            g[-fade:] *= np.linspace(1, 0, fade)
            g[:int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))
        bed[:len(m)] = m * g
    if voice:
        v = load_wav(voice["file"]) * voice.get("gain", 1.0)
        a = int(voice.get("at", 0.0) * SR)
        v = v[:max(0, len(track) - a)]
        vt = np.zeros_like(track)
        vt[a:a + len(v)] = v
        # duck the bed while the voice speaks: a 0.25 s box over "is speaking",
        # so it dips just before the first word and comes back after the last
        on = (np.abs(vt) > 0.01).astype(np.float64)
        n = int(0.25 * SR)
        c = np.concatenate([[0.0], np.cumsum(np.pad(on, (n // 2, n - n // 2)))])
        speaking = np.clip((c[n:n + len(on)] - c[:len(on)]) / n * 4, 0, 1)
        bed *= 1 - (1 - voice.get("duck", 0.3)) * speaking
        track += vt
    track += bed
    for t, sound, gain in cues:
        if sound.startswith("game:"):
            # one file per species, or (since the softer pops) three takes: NAME_1..3
            snd = ROOT / "godot" / "sounds"
            takes = sorted(snd.glob(f"{sound[5:]}_[0-9].wav"))
            s = load_wav(snd / f"{sound[5:]}.wav" if not takes else rng.choice(takes))
        elif sound.startswith("file:"):
            s = load_wav(sound[5:])
        else:
            s = synth(sound, rng)
        a = int(t * SR)
        if a >= len(track):
            continue
        s = s[:len(track) - a]
        track[a:a + len(s)] += s * gain
    peak = np.max(np.abs(track)) or 1.0
    track = np.tanh(track / max(peak, 1.0) * 1.2) * 0.89   # soft limit
    return track[:int(length * SR)]


def write_wav(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


# --- Main ----------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("capture", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--cut", type=Path)
    ap.add_argument("--fps-in", type=float, default=0, help="capture rate; read from the log when 0")
    ap.add_argument("--events", action="store_true", help="list the capture's events and stop")
    ap.add_argument("--busiest", type=float, metavar="SECONDS",
                    help="print the capture second where the liveliest stretch this long starts, and stop")
    ap.add_argument("--sounds", type=Path, default=Path("."), help="folder for file: sounds and music")
    ap.add_argument("--music", help="music file, overriding the cut's")
    ap.add_argument("--var", action="append", default=[], help="NAME=VALUE, filling {NAME} in the cut")
    ap.add_argument("--drop", type=float, help="with --music: the track second to land on the cut's music 'at'")
    a = ap.parse_args()
    text = a.cut.read_text(encoding="utf-8") if a.cut else "{}"
    for kv in a.var:
        k, v = kv.split("=", 1)
        text = text.replace("{" + k + "}", v)
    cut = json.loads(text)
    # The cut as filled, beside the clip: the QA gate checks its layout, and
    # it records how the clip was made.
    a.out.with_name(a.out.stem + ".cut.json").write_text(text, encoding="utf-8")
    global W, H
    W, H = cut.get("frame", [W, H])
    rng = random.Random(cut.get("seed", 7))
    if a.music:
        cut["music"] = dict(cut.get("music", {}), file=a.music)
        if a.drop is not None:
            cut["music"]["drop"] = a.drop
    if cut.get("music"):
        m = cut["music"]
        m["file"] = str(a.sounds / m["file"])
        if "drop" in m:
            m["start"] = max(0.0, m["drop"] - m.get("at", 0.0))
    for sx_ in cut.get("sfx", []):
        if sx_["sound"].startswith("file:"):
            sx_["sound"] = "file:" + str(a.sounds / sx_["sound"][5:])
    voice = cut.get("voiceover")
    if voice:
        voice["file"] = str(a.sounds / voice["file"])
    capcfg = cut.get("captions")
    chunks = []
    if capcfg:
        if not voice and "words" not in capcfg:
            sys.exit("captions need a voiceover (or a words file)")
        wfile = a.sounds / capcfg["words"] if "words" in capcfg else Path(voice["file"]).with_suffix(".words.json")
        chunks = caption_chunks(json.loads(wfile.read_text(encoding="utf-8"))["words"],
                                capcfg.get("max_words", 3), (voice or {}).get("at", 0.0))

    head, frames = load_frames(a.capture)
    sx, sy, sw, sh = head["screen"]
    # The capture rate is in the log: t steps by one fixed frame each line
    # (the median step, since the first frames can step unevenly while windows open).
    steps = sorted(b["t"] - a_["t"] for a_, b in zip(frames, frames[1:]))
    fps_in = a.fps_in or (round(1.0 / steps[len(steps) // 2]) if steps else 30.0)
    # Critter windows in one capture share a size; centres need it.
    first = next((w for fr in frames for w in fr["wins"] if "id" in w), None)
    wsz = Image.open(a.capture / first["png"]).width if first else 240
    for fr in frames:
        for w in fr["wins"]:
            w["_w"] = wsz
    events = find_events(frames, fps_in)
    if a.events:
        for e in events:
            print(f"{e['t']:6.2f}  {e['kind']:10} {e['name']}")
        return
    if a.busiest:
        # liveliness per frame: critters on screen and moving or acting, pairs count double
        live = [sum(1 for w in fr["wins"] if w.get("x", -30000) > -1000 and w.get("mode") in ("walk", "act", "hop", "run"))
                + 2 * len(fr.get("pairs", [])) for fr in frames]
        n = int(a.busiest * fps_in)
        first = next((i for i, fr in enumerate(frames) if any(w.get("x", -30000) > -1000 for w in fr["wins"])), 0) + int(fps_in)
        best = max(range(first, max(first + 1, len(frames) - n)), key=lambda i: sum(live[i:i + n]))
        print(f"{best / fps_in:.2f}")
        return

    fps = cut.get("fps", 30)
    start = 0.5
    if "from" in cut:
        e = pick(events, cut["from"])
        if e:
            start = max(0.0, e["t"] - cut["from"].get("lead", 1.0))
    length = cut.get("length", min(12.0, len(frames) / fps_in - start))
    end = None
    if cut.get("until"):
        e = pick(events, cut["until"])
        end = (e["t"] if e else len(frames) / fps_in) + cut["until"].get("after", 0.0)
        end = min(end, (len(frames) - 1) / fps_in)
    src = time_map(start, length, fps, cut.get("slowmo", []), events, cut.get("fast", []), end)
    src = [min(s, (len(frames) - 1) / fps_in) for s in src]
    out_at = lambda t_src: to_out(src, t_src) / fps  # noqa: E731

    bd = cut.get("backdrop", "")
    desk = None
    look = cut.get("look", {})
    phone = None
    if cut.get("desk"):
        from desk import Desk
        ss = cut.get("ss", 1 if look.get("kind") == "phone" else 2)
        taskbar = sh - (head["area"][1] - sy + head["area"][3])
        desk = Desk(cut["desk"], (sw, sh), taskbar=max(0, taskbar), ss=ss)
        back = desk.base
    else:
        ss = cut.get("ss", 1)
        back = (studio_backdrop(sw, sh, rng) if bd == "studio"
                else Image.open(bd).convert("RGB") if bd
                else mock_backdrop(sw, sh, [head["area"][0] - sx, head["area"][1] - sy, head["area"][2], head["area"][3]]))
        back = back.resize((round(sw * ss), round(sh * ss)), Image.LANCZOS) if back.size != (round(sw * ss), round(sh * ss)) else back
    back_px = np.asarray(back, dtype=np.float32)
    SW, SH = back_px.shape[1], back_px.shape[0]
    if look.get("kind") == "phone":
        from phone import PhoneLook
        phone = PhoneLook((sw, sh), wall=look.get("wall", "#d8c8b8"))
        zkeys = look.get("zoom", [[0, 1.0], [99, 1.0]])
        phone_zoom = lambda t_: float(np.interp(t_, [k[0] for k in zkeys], [k[1] for k in zkeys]))  # noqa: E731
    surround = np.array(cut.get("surround", [14, 12, 20]), dtype=np.float32)

    cam_cfg = cut.get("camera", {})
    full_t = sw * H / W / sh                     # tight at which the whole width fits
    tval = lambda v: full_t if v == "full" else float(v)  # noqa: E731
    base_tight = tval(cam_cfg.get("tight", 0.55))
    intro = cam_cfg.get("intro")
    ease = cam_cfg.get("ease", 0.12)
    pushes = []
    for p in cam_cfg.get("push", []):
        e = {"t": None} if "at" in p else pick(events, p)
        if e:
            t0 = p["at"] if "at" in p else out_at(e["t"])
            pushes.append((t0, p.get("hold", 2.0), tval(p.get("tight", 0.38))))

    bursts, flashes, spots, darks = [], [], [], []
    for f in cut.get("fx", []):
        if f["kind"] == "dark":
            darks.append((f.get("t", 0.0), f.get("dur", 1.5)))
            continue
        e = pick(events, f)
        if not e:
            continue
        t_out = out_at(e["t"])
        k = f["kind"]
        if k == "flash":
            flashes.append((t_out, f.get("dur", 0.5)))
        elif k == "spotlight":
            spots.append((t_out - f.get("lead", 0.6), t_out + f.get("dur", 2.0)))
        else:
            # A fixed-time event has no place: the burst then starts wherever
            # the camera's subject is at that moment.
            pts = e["pos"]
            who = f.get("who", "pair")
            o = None
            if pts:
                o = pts[0] if who == "a" else pts[-1] if who == "b" else tuple(np.mean(pts, axis=0))
                o = (o[0] - sx + f.get("dx", 0), o[1] - sy + f.get("dy", -40))
            b = Burst(k, t_out, o or (0, 0), f.get("dur", 1.6), rng)
            b.anchor = None if o else (f.get("dx", 0), f.get("dy", -40))
            bursts.append(b)

    cards = []
    for c in cut.get("cards", []):
        e = pick(events, c) if "on" in c else {"t": None}
        if e:
            t0 = (out_at(e["t"]) if e["t"] is not None else c.get("t", 0)) + c.get("delay", 0.0)
            cards.append((t0, c.get("dur", 3.0), c.get("pos", "card"), card_img(c["name"], c.get("sub", ""), c.get("tier", "common")), None))
    titles = []
    for ti in cut.get("titles", []):
        t0 = ti.get("t", 0)
        if "on" in ti:
            e = pick(events, ti)
            if not e:
                continue
            t0 = out_at(e["t"]) + ti.get("delay", 0.0)
        im = text_img(ti["text"], ti.get("size", 84))
        titles.append((t0, ti.get("dur", 2.5), ti.get("pos", "top"), plate(im) if ti.get("plate") else im, ti.get("x")))
    for o in cut.get("overlays", []):
        im = Image.open(o["image"]).convert("RGBA")
        if "w" in o:
            im = im.resize((o["w"], round(im.height * o["w"] / im.width)), Image.LANCZOS)
        titles.append((o.get("t", 0), o.get("dur", 3.0), o.get("y", H // 2), im, o.get("x")))

    spl = cut.get("split")
    split_h = round(H * spl.get("ratio", 0.5)) if spl else 0
    split_top = None
    if spl and "top" in spl:
        im = Image.open(a.sounds / spl["top"]).convert("RGBA")
        k = max(W / im.width, split_h / im.height)          # cover the pane, crop the rest
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        split_top = im.crop(((im.width - W) // 2, (im.height - split_h) // 2,
                             (im.width - W) // 2 + W, (im.height - split_h) // 2 + split_h))
    elif spl:
        card = spl.get("card", {})
        split_top = story_card(W, split_h, card.get("title", ""), card.get("tag", "story time"), rng)
    cap_y = (capcfg or {}).get("y", split_h if spl else round(H * 0.65))
    cap_cache = {}

    yy, xx = np.mgrid[0:H, 0:W]
    vign = 1 - 0.32 * np.clip(((xx - W / 2) ** 2 / (W * 0.62) ** 2 + (yy - H / 2) ** 2 / (H * 0.6) ** 2) - 0.35, 0, 1)
    vign = vign[..., None].astype(np.float32)

    cur_cfg = cut.get("cursor")
    if cur_cfg:
        from desk import cursor_sprite
        cur_im = cursor_sprite(ss * cur_cfg.get("scale", 1.0))
        cur_small = cur_im.resize((max(1, int(cur_im.width * 0.86)), max(1, int(cur_im.height * 0.86))), Image.LANCZOS)
        # Presses, in output seconds, for the rings.
        presses, was = [], False
        for i, fr in enumerate(frames):
            c = fr.get("cursor")
            if c and c[2] and not was:
                presses.append((out_at(i / fps_in), c[0], c[1]))
            was = bool(c and c[2])

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        sys.exit("ffmpeg is not on PATH")
    silent = a.out.with_suffix(".video.mp4")
    enc = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt",
                            "yuv420p", "-crf", "17", "-preset", "slow", str(silent)], stdin=subprocess.PIPE)

    mode = cam_cfg.get("mode", "pair")
    cam = None
    tight = tval(intro["tight"]) if intro else base_tight
    for i, ts in enumerate(src):
        t_out = i / fps
        fi = ts * fps_in
        f0 = int(fi)
        fr = frames[min(f0, len(frames) - 1)]
        # subject: the pair if one is running, else everyone, else the nearest
        centres = {w["id"]: (w["x"] - sx + wsz / 2, w["y"] - sy + wsz / 2) for w in fr["wins"] if "id" in w}
        # targets: the camera watches only critters of one tier, and jumps
        # (no easing) when the target changes, so hide the change under a flash
        tgt = [g for g in cam_cfg.get("targets", []) if g["t"] <= t_out]
        if tgt:
            tier = tgt[-1]["tier"]
            keep = {w["id"] for w in fr["wins"] if w.get("tier") == tier}
            centres = {k: v for k, v in centres.items() if k in keep} or centres
            if tgt[-1] is not getattr(main, "_last_tgt", None):
                main._last_tgt = tgt[-1]
                cam = None
        subj, fit = None, 0.0
        cur = fr.get("cursor") if mode == "cursor" else None   # in the Studio or Settings (the Shop)
        if cur and any(w.get("ui") in ("studio", "settings") for w in fr["wins"]):
            subj = (cur[0] - sx, cur[1] - sy)       # the Studio is up: watch the pointer
        else:
            cmode = "pair" if mode == "cursor" else mode
            if cmode == "pair" and fr.get("pairs"):
                ids = [fr["pairs"][0]["a"], fr["pairs"][0]["b"]]
                pts = [centres[k] for k in ids if k in centres]
                subj = tuple(np.mean(pts, axis=0)) if pts else None
            if cmode in ("pair", "all") and centres:
                pts = [centres[k] for k in ids if k in centres] if subj else list(centres.values())
                xs = [p[0] for p in pts]
                # never crop a critter: the frame is at least as wide as the group
                fit = (max(xs) - min(xs) + wsz * 0.9) * H / W / sh
            if subj is None and centres:
                pts = list(centres.values())
                if cmode == "follow" and cam is not None:
                    subj = min(pts, key=lambda p: (p[0] - cam[0]) ** 2 + (p[1] - cam[1]) ** 2)
                else:
                    subj = tuple(np.mean(pts, axis=0))
        if mode == "fixed":
            # a set place on the screen (fractions), for an edge or a corner
            # "x" or "y" may be keys [[output s, fraction], ...]: a pan
            fx_, fy_ = cam_cfg.get("x", 0.5), cam_cfg.get("y", 0.5)
            fx_ = float(np.interp(t_out, [k[0] for k in fx_], [k[1] for k in fx_])) if isinstance(fx_, list) else fx_
            fy_ = float(np.interp(t_out, [k[0] for k in fy_], [k[1] for k in fy_])) if isinstance(fy_, list) else fy_
            subj, fit = (fx_ * sw, fy_ * sh), 0.0
        subj = subj or (sw / 2, sh / 2)
        want_t = base_tight
        if intro and t_out < intro.get("hold", 1.5):
            want_t = tval(intro["tight"])
        for t0, hold, tt in pushes:
            if t0 <= t_out <= t0 + hold:
                want_t = tt
        lag = cam_cfg.get("lag", 0.08)
        cam = subj if cam is None else (cam[0] + (subj[0] - cam[0]) * lag, cam[1] + (subj[1] - cam[1]) * lag)
        want_t = min(full_t, max(want_t, fit))
        tight += (want_t - tight) * ease
        ch = sh * tight
        cw = ch * W / H
        # wider or taller than the screen: centre it, with surround around it
        left = (sw - cw) / 2 if cw >= sw else min(max(cam[0] - cw / 2, 0), sw - cw)
        top = (sh - ch) / 2 if ch >= sh else sh - ch if cam_cfg.get("anchor") == "bottom" else min(max(cam[1] - ch * 0.6, 0), sh - ch)

        # composite only the screen inside the crop, at ss, from the nearest capture frame
        L, T, CW, CH = (0, 0, SW, SH) if phone else (left * ss, top * ss, cw * ss, ch * ss)
        x0, y0 = max(0, int(L)), max(0, int(T))
        x1, y1 = min(SW, int(math.ceil(L + CW))), min(SH, int(math.ceil(T + CH)))
        buf = back_px[y0:y1, x0:x1].copy()
        if desk and (desk.toasts or desk.types):
            img = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8))
            desk.layers_below(img, t_out, (x0, y0))
            buf = np.asarray(img, dtype=np.float32).copy()
        # "shutter": N blends the capture frames up to the next output frame
        # (at most N), as a camera's open shutter would: a fast throw smears
        # instead of jumping. Film fast shots at 240 fps for it.
        span = 1
        if cut.get("shutter") and i + 1 < len(src):
            span = max(1, min(int(cut["shutter"]), int(round(src[i + 1] * fps_in - fi))))
        acc = None
        for k in range(span):
            sub = buf.copy() if span > 1 else buf
            for w in frames[min(f0 + k, len(frames) - 1)]["wins"]:
                im = scale_premultiplied(Image.open(a.capture / w["png"]).convert("RGBA"), ss)
                paste_premultiplied(sub, im, round((w["x"] - sx) * ss) - x0, round((w["y"] - sy) * ss) - y0)
            acc = sub if acc is None else acc + sub
        buf = acc / span if span > 1 else acc
        shot = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8))
        if desk:
            desk.layers_above(shot, t_out, (x0, y0))
        if cur_cfg and fr.get("cursor"):
            draw_cursor(shot, frames, fi, src[i - 1] * fps_in if i else fi, cur_cfg, cur_im, cur_small,
                        presses, t_out, (sx, sy), ss, (x0, y0))
        if phone:
            z = phone_zoom(t_out)
            frame = phone.frame(shot, t_out, z, focus=(cam[0] / sw, cam[1] / sh))
            rx, ry, rw, _ = phone.rect
            cw = W / (z * rw / sw)                    # so effects land near the right place
            left = -(W / 2 + z * (rx - W / 2)) / (z * rw / sw)
            top = -(H / 2 + z * (ry - H / 2)) / (z * rw / sw)
        elif x0 <= L and y0 <= T and x1 >= L + CW and y1 >= T + CH:
            frame = shot.resize((W, H), Image.LANCZOS, box=(L - x0, T - y0, L - x0 + CW, T - y0 + CH))
        else:
            k = W / CW
            frame = Image.new("RGB", (W, H), tuple(int(v) for v in surround))
            dw, dh = max(1, round((x1 - x0) * k)), max(1, round((y1 - y0) * k))
            frame.paste(shot.resize((dw, dh), Image.LANCZOS), (round((x0 - L) * k), round((y0 - T) * k)))
        scale = W / cw

        px = np.asarray(frame, dtype=np.float32)
        for s0, s1 in spots:
            if s0 <= t_out <= s1:
                k = min(1.0, (t_out - s0) / 0.4, (s1 - t_out) / 0.4)
                cx, cy = (subj[0] - left) * scale, (subj[1] - top) * scale
                d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (330.0 ** 2)
                dim = 1 - 0.62 * k * np.clip(d2 - 0.6, 0, 1)[..., None]
                px = px * dim
        if not phone:
            px = px * vign
        frame = Image.fromarray(np.clip(px, 0, 255).astype(np.uint8)).convert("RGBA")

        over = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(over)
        for b in bursts:
            if getattr(b, "anchor", None) is not None and t_out >= b.t0:
                b.shift(subj[0] + b.anchor[0], subj[1] + b.anchor[1])
                b.anchor = None
            b.draw(d, t_out, (left, top), scale)
        frame.alpha_composite(over)
        for t0, dur in darks:
            if t0 <= t_out <= t0 + dur:
                k = min(1.0, (t0 + dur - t_out) / 0.2)
                frame.alpha_composite(Image.new("RGBA", (W, H), (22, 14, 34, int(248 * k))))
        for t0, dur in flashes:
            if t0 <= t_out <= t0 + dur:
                k = 1 - (t_out - t0) / dur
                frame.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(235 * k * k))))
        if spl:
            # the band below shows the part of the frame around the camera's subject,
            # with the subject in its upper part: the feeds' captions cover the bottom 480 px
            bh = H - split_h
            yb = int(min(max((cam[1] - top) * scale - bh * 0.35, 0), H - bh))
            canvas = Image.new("RGBA", (W, H))
            canvas.alpha_composite(split_top, (0, 0))
            canvas.alpha_composite(frame.crop((0, yb, W, yb + bh)), (0, split_h))
            frame = canvas
        for t0, dur, pos, im, cx in titles + cards:
            if not (t0 <= t_out <= t0 + dur):
                continue
            k_in = min(1.0, (t_out - t0) / 0.28)
            k_out = min(1.0, (t0 + dur - t_out) / 0.22)
            s = max(0.05, ease_out_back(k_in) * (0.9 + 0.1 * k_out))
            t_im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
            if k_out < 1:
                t_im.putalpha(t_im.getchannel("A").point(lambda v: int(v * k_out)))
            y = (pos if isinstance(pos, int) else ({"top": 260, "bottom": H - 560, "centre": H // 2, "card": H - 600} if H > W else
                  {"top": 150, "bottom": H - 170, "centre": H // 2, "card": H - 200})[pos]) - t_im.height // 2
            frame.alpha_composite(t_im, ((W - t_im.width) // 2 if cx is None else int(cx) - t_im.width // 2, max(0, y)))
        for ci, (c0, c1, ws) in enumerate(chunks):
            if not (c0 <= t_out < c1):
                continue
            act = max([k for k, (_, wt) in enumerate(ws) if wt <= t_out] or [0])
            if (ci, act) not in cap_cache:
                cap_cache[(ci, act)] = caption_img([w for w, _ in ws], act, capcfg.get("size", 96),
                                                   capcfg.get("accent", [255, 206, 84]))
            im = cap_cache[(ci, act)]
            s = (0.86 + 0.14 * ease_out_back(min(1.0, (t_out - c0) / 0.14))) * min(1.0, 820 / im.width)
            c_im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
            frame.alpha_composite(c_im, ((W - c_im.width) // 2, max(0, cap_y - c_im.height // 2)))
        enc.stdin.write(frame.convert("RGB").tobytes())
    enc.stdin.close()
    if enc.wait():
        sys.exit("ffmpeg failed")

    cues = []
    for s in cut.get("sfx", []):
        if "at" in s:
            cues.append((s["at"], s["sound"], s.get("gain", 0.8)))
            continue
        e = pick(events, s)
        if e:
            cues.append((max(0.0, out_at(e["t"]) + s.get("delay", 0.0)), s["sound"], s.get("gain", 0.8)))
    audio = a.out.with_suffix(".wav")
    write_wav(audio, mix_audio(len(src) / fps, cues, cut.get("music"), rng, voice))
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(silent), "-i", str(audio), "-c:v", "copy",
                    # social feeds play at about -14 LUFS; match them so clips aren't quiet
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(a.out)], check=True)
    silent.unlink()
    audio.unlink()
    print(f"{a.out}: {len(src)} frames, {len(src) / fps:.1f} s, {len(cues)} sound cues")


if __name__ == "__main__":
    main()
