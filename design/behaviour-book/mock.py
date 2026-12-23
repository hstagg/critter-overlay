"""Mock-ups of the Behaviour Book, dark theme first: three directions.

    python design/behaviour-book/mock.py STILLS_DIR [dark|light] [a|b|c ...]

Each screen is the app's own Settings window at its real size (1100 x 760), in
the colours of gui/palette.gd, with the words of godot/book.gd and pictures of
the real critters playing each scene (stills.gd, on the test VM: STILLS_DIR).
Pictures land in design/behaviour-book/mock/. README.md says what each
direction is and which was picked.
"""
import base64, html, json, pathlib, re, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT.parent.parent
STILLS = pathlib.Path(sys.argv[1]).resolve()
THEME = sys.argv[2] if len(sys.argv) > 2 else "dark"
ONLY = sys.argv[3:] or ["a", "b", "c"]
sys.argv = sys.argv[:1]
sys.path.insert(0, str(REPO / "design" / "ui-3.5"))
import look_dark as L                                                      # its colours, icons and sidebar

OUT = ROOT / "mock"
W, H = 1100, 760
DATA = json.loads((STILLS / "pages.json").read_text(encoding="utf-8"))
PAGES = {p["id"]: p for p in DATA["pages"]}
ORDER = [p["id"] for p in DATA["pages"]]
CHAPTERS = DATA["chapters"]
LOOK = "dusklit" if THEME == "dark" else "light"
TIERS = ["common", "rare", "epic", "legendary", "mythic"]
FILL = dict(L.TIER, mythic="#FF8A5C")
INK = {t: L.LOOKS[LOOK]["t" + t] for t in TIERS[:4]}
INK["mythic"] = "#FFB08F" if THEME == "dark" else "#A83A12"
TINT = {"common": "#3A3330", "rare": "#182D47", "epic": "#45192C", "legendary": "#3D2E0C", "mythic": "#4A1E12"} if THEME == "dark" else \
       {"common": "#F3EEE8", "rare": "#E1EFFD", "epic": "#FDE7EF", "legendary": "#FFF2CC", "mythic": "#FFE6DB"}
MARK = dict(L.MARK, mythic='<path d="M7 .9c.3 2.200 3.900 3 3.900 6.700 0 .5-.1 1-.2 1.400.6-.4 1-1 1.200-1.700.7 3.300-1.700 5.900-4.900 5.900S1.400 10.600 2.100 7.300c.3.900.8 1.500 1.500 1.800C3.100 5.700 6.700 4.700 7 .9z" %s/>')
# What this player has seen: page -> (tier, count, first seen, who, new).
SEEN = {
    "move:stretch": ("rare", 31, "2 Dec", "a Calico kitten"), "move:yawn": ("common", 12, "2 Dec", "a rabbit"),
    "move:sit_and_look": ("rare", 44, "2 Dec", "a Sea otter"), "move:nap": ("common", 9, "3 Dec", "a kitten"),
    "move:groom": ("epic", 17, "2 Dec", "a Snow kitten"), "move:look_at_cursor": ("common", 26, "2 Dec", "an otter"),
    "move:sneeze": ("common", 5, "9 Dec", "a panda"), "move:listen": ("common", 14, "4 Dec", "a rabbit"),
    "move:hunt": ("rare", 8, "3 Dec", "a Calico kitten"), "move:nose_twitch": ("common", 19, "4 Dec", "a rabbit"),
    "move:belly_roll": ("rare", 2, "20 Dec", "a Sea otter"), "move:tickle": ("common", 6, "2 Dec", "a kitten"),
    "move:dizzy": ("common", 1, "18 Dec", "a panda"), "pair:sniff": ("epic", 11, "3 Dec", "a Snow kitten and a rabbit"),
    "pair:sit_together": ("common", 3, "11 Dec", "an otter and a panda"), "pair:near_miss": ("rare", 1, "23 Dec", "a Calico kitten and a rabbit"),
}
NEW = {"pair:near_miss"}
LOCKED = [("pair:dragon_campfire", "Campfire"), ("pair:dragon_acorn", "Lightly toasted"), ("pair:dragon_surf", "Good waves today"),
          ("pair:dragon_ride", "A turtle, at speed"), ("pair:dragon_hoard", "Finders keepers"), ("pair:dragon_ring", "Two dragons")]
AT = {"pair:sniff": 50, "pair:near_miss": 50, "move:groom": 50, "move:hunt": 65}
CSS = L.CSS + """
body{padding:0;background:#15101F}
.w{width:1100px;height:760px;border-radius:0;box-shadow:none}
.side{width:232px}.main{padding:52px 40px 0}
.hrow{display:flex;align-items:center;gap:18px;margin-bottom:16px}.hrow h2{font:600 30px Fredoka;letter-spacing:-.01em}
.big.seg{border-radius:13px;padding:4px}.big.seg span{padding:7px 16px;font-size:14px;display:inline-flex;gap:8px;align-items:center}
.cnt{font-size:12px;opacity:.8;font-weight:700}
.pic{position:relative;overflow:hidden;border-radius:12px;background:var(--stage)}
.pic.off{background:var(--wellun)}
.pic img,.pic .sil{position:absolute;left:0;right:0;bottom:0;margin:auto;display:block}
.pic .sil{background:var(--sil);-webkit-mask-position:center bottom;-webkit-mask-repeat:no-repeat}
.note{font:italic 700 17px/1.45 Nunito;color:var(--ink)}
.sm{font-size:13px;color:var(--ink2);font-weight:600}.xs{font-size:12px;color:var(--ink3);font-weight:700}
h3{font:600 25px/1.15 Fredoka}
a{color:var(--acc);font-weight:800}
.new{font:800 11px Nunito;padding:2px 8px;border-radius:99px;background:var(--newbg);color:var(--newink)}
"""


def data_uri(name):
    return (STILLS / name).as_uri()


def still(pid, part=None):
    part = part or AT.get(pid, 50)
    return data_uri("%s-%d.png" % (pid.replace(":", "_"), part))


def ink(uri):
    """Where a still's critters are, as parts of its width, and how close to stand."""
    from PIL import Image
    from urllib.request import url2pathname
    im = Image.open(url2pathname(uri[7:].lstrip("/") if uri[9:10] == ":" else uri[7:]))
    x0, y0, x1, y1 = im.getchannel("A").getbbox()
    return x0 / im.width, x1 / im.width, min(1.75, .8 * im.height / (y1 - y0), .8 * im.width / (x1 - x0))


def pic(pid, w, h, on=True, extra="", part=None):
    """A scene on its stage: lit once seen, a shadow until then."""
    src = still(pid, part) if pid in PAGES else data_uri("locked_%s.png" % pid.split("_")[-1])
    # Drawn as gui/book_stage.gd frames it: the act in the middle, and close.
    l, r, big = ink(src)
    iw = round(max(w, h * 440 / 230) * (1.0 if pid not in PAGES else big))
    ih = round(iw * 230 / 440)
    left = round(w / 2 - (l + r) / 2 * iw)
    body = '<img src="%s" style="width:%dpx;height:%dpx;left:%dpx;right:auto;margin:0">' % (src, iw, ih, left) if on else \
        '<i class="sil" style="width:%dpx;height:%dpx;left:%dpx;right:auto;margin:0;-webkit-mask-image:url(%s);-webkit-mask-size:%dpx %dpx"></i>' % (iw, ih, left, src, iw, ih)
    return '<div class="pic%s" style="width:%dpx;height:%dpx;%s">%s</div>' % ("" if on else " off", w, h, extra, body)


def badge(t, size=15, on=True):
    how = 'fill="%s"' % FILL[t] if on else 'fill="none" stroke="var(--ink3)" stroke-width="1.3" stroke-dasharray="2 1.6"'
    return '<svg viewBox="0 0 14 14" width="%d" height="%d" style="flex:none">%s</svg>' % (size, size, MARK[t] % how)


def stamp(t, date, size=104, turn=-11):
    """The keeper's stamp: the tier it was seen at, inked over the page."""
    i = INK[t]
    return ('<svg viewBox="0 0 104 104" width="%d" height="%d" style="transform:rotate(%ddeg);display:block">'
            '<circle cx="52" cy="52" r="50" fill="%s"/><circle cx="52" cy="52" r="47" fill="none" stroke="%s" stroke-width="3"/>'
            '<circle cx="52" cy="52" r="41.500" fill="none" stroke="%s" stroke-width="1.200"/>'
            '<g transform="translate(41 15) scale(1.570)">%s</g>'
            '<text x="52" y="62" text-anchor="middle" font-family="Fredoka" font-weight="600" font-size="16" fill="%s">%s</text>'
            '<text x="52" y="77" text-anchor="middle" font-family="Nunito" font-weight="800" font-size="11.500" fill="%s">%s</text></svg>'
            % (size, size, turn, TINT[t], i, i, MARK[t] % ('fill="%s"' % i), i, t.capitalize(), i, date))


def cover(w, h, back=False):
    """The book shut: plum cloth, a spine, a label, the shadows of two little beasts at a corner."""
    dark = THEME == "dark"
    cloth, spine, foil = ("#5A3FA0", "#432C80", "#CDB4FF") if dark else ("#7C5BC4", "#6243A6", "#EFE4FF")
    title = "".join('<text x="146" y="%d" text-anchor="middle" font-family="Fredoka" font-weight="600" font-size="%d" fill="%s">%s</text>' % (y, s, c, t)
                    for y, s, c, t in ((88, 19, foil, "The"), (124, 33, "#FFFFFF", "Little Beast"), (160, 33, "#FFFFFF", "Behaviour"), (196, 33, "#FFFFFF", "Book")))
    return ('<div style="position:relative;width:%dpx;height:%dpx"><svg viewBox="0 0 270 380" width="%d" height="%d" style="display:block">'
            '<path d="M8 10h252a6 6 0 0 1 6 6v350a6 6 0 0 1-6 6H8z" fill="%s"/><path d="M12 6h246a4 4 0 0 1 4 4v354H12z" fill="#EADFF7"/><path d="M12 366h250M12 369h250" stroke="#B9A6D6" stroke-width="1"/>'
            '<rect x="2" y="2" width="258" height="362" rx="8" fill="%s"/><path d="M10 2h22v362H10a8 8 0 0 1-8-8V10a8 8 0 0 1 8-8z" fill="%s"/>'
            '<rect x="44" y="16" width="202" height="334" rx="7" fill="none" stroke="%s" stroke-opacity=".55" stroke-width="1.500"/>%s'
            '<path d="M212 2h16v54l-8-9-8 9z" fill="%s"/></svg>'
            '<i class="sil" style="position:absolute;left:%dpx;bottom:%dpx;width:%dpx;height:%dpx;background:%s;-webkit-mask:url(%s) center bottom/cover no-repeat"></i></div>'
            % (w, h, w, h, spine, cloth, spine, foil, title, FILL["epic"], int(w * .19), int(h * .115), int(w * .7), int(h * .30), foil, still("pair:stare_contest", 50)))


ICONS = {"play": '<path d="M5.500 3.500v10l8-5z" fill="currentColor"/>', "left": '<path d="M10.500 3.500 5.500 8.500l5 5"/>', "right": '<path d="M6.500 3.500l5 5-5 5"/>',
         "lock": '<rect x="3.500" y="7.500" width="10" height="7" rx="1.600"/><path d="M5.500 7.500V5.500a3 3 0 0 1 6 0v2"/>', "tick": '<path d="M3.500 9l3.500 3.500 6.500-8"/>', "down": '<path d="M4 6.500l4.500 4.500L13 6.500"/>'}


def ic(n, s=15, c="currentColor"):
    return '<svg viewBox="0 0 17 17" width="%d" height="%d" fill="none" stroke="%s" stroke-width="1.700" stroke-linecap="round" stroke-linejoin="round" style="flex:none">%s</svg>' % (s, s, c, ICONS[n])


def seg(names, on, cls=""):
    return '<span class="seg %s">%s</span>' % (cls, "".join('<span%s>%s</span>' % (' class="on"' if i == on else "", n) for i, n in enumerate(names)))


def header(right=""):
    return ('<div class="hrow"><h2>Collection</h2>%s<span style="flex:1"></span>%s</div>'
            % (seg(['Critters <i class="cnt" style="font-style:normal">6/32</i>', 'Behaviour Book <i class="cnt" style="font-style:normal">%d/%d</i>' % (len(SEEN), total())], 1, "big"), right))


def total():
    return len(PAGES) + 12          # with the dragon's pages, which are not on this branch


def chapter(cid):
    ids = [i for i in ORDER if PAGES[i]["chapter"] == cid]
    if cid == "legends":
        ids += [l[0] for l in LOCKED]
    return ids


def ch_total(cid):
    return len(chapter(cid)) + (6 if cid == "legends" else 0)


def name(pid):
    return PAGES[pid]["name"] if pid in PAGES else dict(LOCKED)[pid]


def ch_seen(cid):
    return sum(1 for i in chapter(cid) if i in SEEN)


def window(body):
    side = L.sidebar("Collection").replace("6/32", "22/%d" % (32 + total()))
    return ('<div class="w" style="%s">%s<div class="main"><div class="tb"><span>&minus;</span><span>&#9744;</span><span>&times;</span></div>%s</div></div>'
            % (L.var(LOOK), side, body))


def ladder(rungs, got, best):
    """The stamps this page can take, filled up to the best so far."""
    n = TIERS.index(got) if got else -1
    return '<div style="display:flex;gap:16px">%s</div>' % "".join(
        '<span class="xs" style="display:flex;align-items:center;gap:5px;color:%s">%s%s</span>' % (INK[t] if TIERS.index(t) <= n else "var(--ink3)", badge(t, 15, TIERS.index(t) <= n), t.capitalize()) for t in rungs)


FACES = [("kitten", 1), ("rabbit", 1), ("duckling", 0), ("hedgehog", 0), ("turtle", 0), ("squirrel", 0), ("otter", 1), ("panda", 1), ("unicorn", 0), ("golden_kitten", 0)]


def face(sp, met, s=42, sel=False):
    who = {"kitten": "move:nap", }.get(sp, "")
    src = data_uri("face_%s.png" % sp)
    inner = '<img src="%s" style="width:100%%;height:100%%;object-fit:contain;object-position:center bottom">' % src if met else \
        '<i class="sil" style="width:100%%;height:100%%;-webkit-mask:url(%s) center bottom/contain no-repeat"></i>' % src
    return ('<span style="width:%dpx;height:%dpx;border-radius:12px;background:%s;overflow:hidden;display:inline-block;padding:4px 3px 0;%s">%s</span>'
            % (s, s, "var(--well)" if met else "var(--wellun)", "box-shadow:0 0 0 2px var(--acc)" if sel else "", inner))


exec((ROOT / "mock_a.py").read_text(encoding="utf-8"))
exec((ROOT / "mock_b.py").read_text(encoding="utf-8"))
exec((ROOT / "mock_c.py").read_text(encoding="utf-8"))


def toasts():
    """The three pop-ups: a new page, a better stamp, and several at once."""
    def one(kick, title, sub, left, edge):
        return ('<div style="width:360px;background:var(--panel);border-radius:20px;box-shadow:0 0 0 2px %s;padding:12px 12px 10px 14px;margin-bottom:12px"><div style="display:flex;gap:14px;align-items:center">%s'
                '<div style="flex:1;min-width:0"><div style="font:600 12.5px Fredoka;color:%s">%s</div><div style="font-weight:800;font-size:15px">%s</div><div class="sm" style="line-height:1.35">%s</div></div>'
                '<span style="align-self:flex-start;color:var(--ink2);font-size:18px">&times;</span></div><div style="height:4px;border-radius:2px;background:var(--track);margin-top:9px"><u style="display:block;width:64%%;height:4px;border-radius:2px;background:%s"></u></div></div>'
                % (edge, left, edge, kick, title, sub, edge))
    return ('<div style="%s;width:392px;height:330px;padding:16px;background:linear-gradient(160deg,#36506B,#1F2C40);color:var(--ink)">' % L.var(LOOK)
            + one("New in the Behaviour Book", name("pair:near_miss"), "Click to turn to its page.", '<div style="margin:-2px -4px">%s</div>' % stamp("rare", "23 Dec", 66, -9), FILL["rare"])
            + one("Better stamp", name("pair:sniff"), "Now Epic: a Snow kitten was in it.", '<div style="margin:-2px -4px">%s</div>' % stamp("epic", "23 Dec", 66, -9), FILL["epic"])
            + one("Behaviour Book", "3 new stamps", "Shall we play, The nap and 1 more.", '<div style="width:60px;display:flex;justify-content:center">%s</div>' % cover(44, 62), "var(--acc)")
            + "</div>")


def shoot(items, tmp):
    """All the screens on one page, one browser start, cut apart after."""
    from PIL import Image
    y, body, cuts = 0, [], []
    for n, h, (w, ht) in items:
        body.append('<div style="position:absolute;left:0;top:%dpx;width:%dpx;height:%dpx;overflow:hidden">%s</div>' % (y, w, ht, h))
        cuts.append((n, w, ht, y))
        y += ht
    f = pathlib.Path(tmp) / "all.html"
    fonts = CSS.replace("FREDOKA", (L.FONTS / "Fredoka.ttf").as_uri()).replace("NUNITO", (L.FONTS / "Nunito.ttf").as_uri())
    f.write_text('<meta charset="utf-8"><style>%s</style><body>%s' % (fonts, "".join(body)), encoding="utf-8")
    png = pathlib.Path(tmp) / "all.png"
    subprocess.run([L.EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--allow-file-access-from-files",
                    "--user-data-dir=%s" % (pathlib.Path(tmp) / "p"), "--window-size=%d,%d" % (W, y), "--screenshot=%s" % png, f.as_uri()], capture_output=True, timeout=120)
    for _ in range(40):
        if png.exists() and png.stat().st_size:
            break
        time.sleep(0.25)
    im = Image.open(png).convert("RGB")
    OUT.mkdir(exist_ok=True)
    for n, w, ht, top in cuts:
        im.crop((0, top, w, top + ht)).save(OUT / ("%s%s.png" % (n, "" if THEME == "dark" else "-light")))
        print(n)


if __name__ == "__main__":
    L.TOUR = None
    from PIL import Image
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for src in L.ART.glob("*.png"):
            im = Image.open(src).convert("RGBA")
            o = pathlib.Path(tmp) / src.name
            im.crop(im.getchannel("A").getbbox()).save(o)
            L.CUT[src.stem] = o.as_uri()
        items = []
        for d in ONLY:
            for n, h in {"a": screens_a, "b": screens_b, "c": screens_c}[d]():
                items.append((n, window(h), (W, H)))
        items.append(("popups", toasts(), (392, 330)))
        shoot(items, tmp)
