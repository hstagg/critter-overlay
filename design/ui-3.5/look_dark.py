"""The look for the 3.5.0 UI update, round 2: dark first (pictures 23 to 30).

The developer's answer to round 1 (look.py, all light) was that the app is a
dark-mode app: design it dark, with purple as the colour and the critters as
the subject, and let the light theme follow. So every window here is the dark
theme, drawn afresh in HTML on the pages as layout C built them. A look is a
set of colours, sizes and rules (the CSS variables below), which is what
gui/palette.gd, gui/theme.gd and gui/controls.gd would take on.

Pictures 23 to 26 are the looks offered. He picked Dusk with lights, so 27 to
30 show that look page by page, each beside the light theme that follows it.

    python design/ui-3.5/look_dark.py TOUR_DIR [EDGE_EXE]

TOUR_DIR holds a settings tour of main in the dark theme (home-0.png is the
"today" window in picture 23). The critters are the press kit's own pictures
(site/press/media/art). Pictures land in design/ui-3.5/look/. The script
stops if any pair of colours in a look is too close to read (CHECKS).
"""
import pathlib, subprocess, sys, tempfile, time

from PIL import Image, ImageDraw

from layouts import ICON, EDGE, FONTS

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "look"
ART = ROOT.parent.parent / "site" / "press" / "media" / "art"
TOUR = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
CUT = {}          # name -> file URI of the picture with its empty margin cut off, filled by cut_art()

# What the dark looks share: the chips, the Rare Hour card, the knobs, the quiet button and rarity's own inks.
DARK = {"goldbg": "#3D2E0C", "goldink": "#FFD77A", "newbg": "#183A2E", "newink": "#8FE3BA", "rhbg": "#1D2442", "rhtext": "#B8C5EE",
        "rhink": "#A9BBFF", "rhmoon": "#2A3360", "knob": "#F5EFFC", "knoboff": "var(--ink3)", "knobring": "none", "togoff": "var(--track)",
        "lift": "none", "bson": "var(--segon)", "bsonink": "var(--ink)", "chipplain": "var(--track)",
        "tcommon": "#DCCFC2", "trare": "#9CCBFA", "tepic": "#FFA6C6", "tlegendary": "#FFD77A"}
# A look: colours first, then the rule for the tile a critter stands on.
LOOKS = {
    # Dusk: the purple is in the surfaces; every critter stands on a lilac tile.
    "dusk": {
        "ground": "#211838", "side": "#1A1230", "panel": "#2A2046", "thing": "#342859", "line": "#3E3266",
        "thingline": "#44376F", "track": "#3F3369", "ink": "#F6F1FF", "ink2": "#CFC3E8", "ink3": "#AC9ECC",
        "acc": "#CDB4FF", "accfill": "#A98BF5", "btn": "#7C4DD6", "lip": "#4B2A8C", "navsel": "#3B2D6A",
        "navselink": "#F3EBFF", "segon": "#4C3D84", "wellun": "#2F2450", "sil": "#51437F", "tint": "#3A2C66",
        "well": "#BCA9EC", "stage": "#BCA9EC", "tagbg": "#2A2046", "wellink": "#2B1F4A",
    },
    # Midnight: the window is nearly black; the purple is the light each critter stands in.
    "midnight": {
        "ground": "#14101E", "side": "#0F0B17", "panel": "#1C162E", "thing": "#251C3B", "line": "#2D2346",
        "thingline": "#33284F", "track": "#2F2548", "ink": "#F4EEFF", "ink2": "#C6BADC", "ink3": "#9F92BB",
        "acc": "#BFA3FF", "accfill": "#9C7BF2", "btn": "#7F52E6", "lip": "#47289A", "navsel": "#2A1F47",
        "navselink": "#EADDFF", "segon": "#3A2D5E", "wellun": "#191326", "sil": "#35295A", "tint": "#2A1F47",
        "well": "radial-gradient(ellipse 72% 80% at 50% 64%,#9079DE 0%,#5B42A2 52%,#2A1F4A 100%)",
        "stage": "radial-gradient(ellipse 46% 120% at 50% 100%,#8770D6 0%,#4C3790 45%,#1C162E 100%)",
        "tagbg": "#14101E", "wellink": "#F4EEFF",
    },
}
LOOKS["dusklit"] = dict(LOOKS["dusk"], well="radial-gradient(ellipse 72% 80% at 50% 64%,#9E88E6 0%,#6A50B4 52%,#3A2C66 100%)",
                        stage="radial-gradient(ellipse 46% 120% at 50% 100%,#9A84E2 0%,#5E46A8 45%,#2A2046 100%)", tagbg="#211838",
                        wellun="#241B3E", sil="#43366F")
for _look in LOOKS.values():
    for _k, _v in DARK.items():
        _look.setdefault(_k, _v)
# The light theme that follows Dusk with lights (the look picked): the same rules with the lights up. A lilac
# window, panels nearly white, and the same purple light behind a critter that has been met.
LOOKS["light"] = {
    "ground": "#EEE6FB", "side": "#E3D7F6", "panel": "#FAF7FF", "thing": "#FFFFFF", "line": "#E9E0F5",
    "thingline": "#DCD0EE", "track": "#E0D5F3", "ink": "#261B3A", "ink2": "#564A6E", "ink3": "#6C6086",
    "acc": "#6B3FC0", "accfill": "#8B62E0", "btn": "#7C4DD6", "lip": "#4B2A8C", "navsel": "#D5C6F2",
    "navselink": "#2F1D5E", "segon": "#FFFFFF", "wellun": "#EFE9F8", "sil": "#CDBFE8", "tint": "#EBE1FB",
    "well": "radial-gradient(ellipse 72% 80% at 50% 64%,#BBA4EE 0%,#D6C7F5 52%,#EDE5FB 100%)",
    "stage": "radial-gradient(ellipse 46% 120% at 50% 100%,#B49CEC 0%,#D3C3F4 45%,#EFE8FC 100%)", "tagbg": "#FFFFFF",
    "goldbg": "#FFF2CC", "goldink": "#8C5A00", "newbg": "#E0F6EB", "newink": "#22795A", "rhbg": "#E6ECFC", "rhtext": "#3F4C78",
    "rhink": "#33479A", "rhmoon": "#D3DCF9", "knob": "#FFFFFF", "knoboff": "#FFFFFF", "knobring": "0 1px 3px rgba(60,40,100,.4)",
    "togoff": "#C9BCE0", "lift": "0 1px 2px rgba(74,52,102,.12)", "bson": "#E9DFFA", "bsonink": "#2F1D5E", "chipplain": "#FFFFFF",
    "tcommon": "#66594C", "trare": "#2363A8", "tepic": "#A62A5C", "tlegendary": "#8C5A00",
}
PICK = "dusklit"
# Each pair must be this easy to read (WCAG contrast): words on what they sit on.
CHECKS = [("ink", "ground", 7), ("ink", "panel", 7), ("ink", "thing", 7), ("ink2", "ground", 4.5), ("ink2", "panel", 4.5),
          ("ink2", "thing", 4.5), ("ink3", "panel", 4.5), ("ink3", "thing", 4.5), ("ink2", "side", 4.5), ("acc", "panel", 4.5),
          ("acc", "thing", 4.5), ("acc", "tint", 4.5), ("navselink", "navsel", 7), ("ink", "segon", 7), ("ink2", "wellun", 4.5),
          ("#FFFFFF", "btn", 4.5), ("sil", "wellun", 1.2), ("thing", "ground", 1.12), ("panel", "ground", 1.06),
          ("goldink", "goldbg", 4.5), ("newink", "newbg", 4.5), ("rhtext", "rhbg", 4.5), ("rhink", "rhbg", 4.5),
          ("trare", "thing", 4.5), ("tepic", "thing", 4.5), ("tlegendary", "panel", 4.5), ("tcommon", "panel", 4.5)]
TIER = {"common": "#D9CEC2", "rare": "#7FBCF5", "epic": "#F590B4", "legendary": "#FFCF5C"}      # rarity's fills, the same in every look


def lum(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def solid(look, name):
    """A look's colour by name, followed through one var(--other); a plain #hex is itself."""
    v = look.get(name, name)
    return look[v[6:-1]] if v.startswith("var(--") else v


def check():
    bad = []
    for name, look in LOOKS.items():
        for fg, bg, need in CHECKS:
            got = contrast(solid(look, fg), solid(look, bg))
            if got < need:
                bad.append("%s: %s on %s is %.2f, needs %s" % (name, fg, bg, got, need))
    return bad


def var(look):
    return ";".join("--%s:%s" % kv for kv in LOOKS[look].items())


CSS = """
@font-face{font-family:Fredoka;src:url(FREDOKA)}
@font-face{font-family:Nunito;src:url(NUNITO)}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#2E3442;font-family:Nunito;font-weight:600;color:#E9ECF3;padding:36px 44px 44px}
.hd{display:flex;align-items:center;gap:18px}
.hd i{font:600 36px Fredoka;font-style:normal;color:#1C1530;background:#CDB4FF;min-width:64px;height:64px;border-radius:16px;display:flex;align-items:center;justify-content:center;padding:0 12px}
.hd h1{font:600 44px Fredoka;color:#fff}
.lede{font-size:21px;color:#C3C9D6;margin:14px 0 30px;max-width:1560px;line-height:1.42}
.cols{display:flex;gap:36px;align-items:flex-start}
.cap{font:600 30px Fredoka;margin-bottom:12px;color:#fff}.cap small{font:700 18px Nunito;color:#C3C9D6;margin-left:12px}
.notes{margin:18px 0 0 22px;font-size:18.5px;line-height:1.5;color:#E9ECF3}.notes li{margin-bottom:6px;padding-left:4px}
.notes b{font-weight:800;color:#fff}

.w{position:relative;width:1034px;display:flex;overflow:hidden;background:var(--ground);color:var(--ink);font-size:14px;border-radius:14px;box-shadow:0 26px 60px rgba(8,6,16,.55),0 3px 10px rgba(8,6,16,.4);line-height:1.35}
.w.real{display:block;border-radius:0;box-shadow:0 0 0 1px #4A4458}
.w.real img{display:block;width:1034px}
.side{width:228px;flex:none;background:var(--side);padding:14px 12px 14px;display:flex;flex-direction:column}
.brand{display:flex;align-items:center;gap:10px;padding:0 4px 12px}
.brand img{width:38px;height:38px}.brand b{font:600 15.5px Fredoka;display:block}.brand span{font-size:11.5px;color:var(--ink2)}
.status{background:var(--thing);border-radius:16px;padding:12px 12px 11px;margin-bottom:12px;box-shadow:var(--lift)}
.status .l1{display:flex;justify-content:space-between;font-weight:800}
.status .l1 em{font-style:normal;display:flex;align-items:center;gap:7px}
.dot{width:8px;height:8px;border-radius:50%;background:#4FB286;display:inline-block}
.status p{color:var(--ink2);font-size:12.5px}
.out{display:flex;align-items:center;gap:8px;margin-top:8px}
.av{width:26px;height:26px;border-radius:50%;background:var(--well) center/cover;overflow:hidden;flex:none;margin-right:-12px;box-shadow:0 0 0 2px var(--thing)}
.av+p{margin-left:10px}
.av img{width:34px;margin:1px 0 0 -4px;display:block}
.bar{height:6px;border-radius:3px;background:var(--track);margin:9px 0 7px;overflow:hidden}.bar u{display:block;height:100%;background:var(--accfill);border-radius:3px}
.status .l2{display:flex;justify-content:space-between;align-items:center;border-top:1px solid var(--thingline);margin-top:10px;padding-top:9px;font-size:12.5px}
.status .l2 b{display:flex;align-items:center;gap:6px;font-weight:800;color:var(--ink);font-size:13.5px}.status .l2 span{color:var(--ink2)}
.berry{width:11px;height:11px;border-radius:50%;background:#E5484D;display:inline-block;position:relative}
.berry:after{content:"";position:absolute;left:4px;top:-3px;width:5px;height:4px;border-radius:3px 3px 0 3px;background:#4FB286}
.nav{display:flex;align-items:center;gap:11px;height:38px;padding:0 12px;border-radius:12px;font:500 15px Fredoka;color:var(--ink2);margin-bottom:3px}
.nav svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;flex:none}
.nav.sel{background:var(--navsel);color:var(--navselink);font-weight:600}
.nav .chip{margin-left:auto}
.chip{font:800 11px Nunito;padding:2px 8px;border-radius:99px}
.chip.gold{background:var(--goldbg);color:var(--goldink)}.chip.new{background:var(--newbg);color:var(--newink)}.chip.plain{background:var(--chipplain);color:var(--ink)}
.grow{flex:1}
.sbtn{display:flex;align-items:center;justify-content:center;gap:8px;height:36px;border-radius:11px;background:var(--thing);border:1px solid var(--thingline);font-weight:800;font-size:13px;margin-top:9px;color:var(--ink)}
.main{flex:1;padding:44px 30px 26px 30px;position:relative;min-width:0}
.tb{position:absolute;right:16px;top:12px;display:flex;gap:22px;color:var(--ink2);font:600 13px Nunito}
h2.pg{font:600 27px Fredoka;letter-spacing:-.01em}
.sub{color:var(--ink2);font-size:13.5px;margin-top:4px}
.lbl{font:600 15.5px Fredoka;color:var(--ink);margin:18px 0 8px}
.card{background:var(--panel);border-radius:16px;padding:14px 16px;box-shadow:var(--lift)}
.thing{background:var(--thing);border-radius:16px;box-shadow:var(--lift)}
.flex{display:flex;gap:16px}.flex>*{flex:1;min-width:0}
.k{font-size:12.5px;color:var(--ink2);font-weight:700}.v{font:600 26px Fredoka;margin:6px 0 4px}
.d{font-size:12.5px;color:var(--ink2)}
.t{font:600 16px Fredoka}
.bp{display:inline-flex;align-items:center;gap:7px;height:34px;padding:0 15px;border-radius:10px;background:var(--btn);color:#fff;font-weight:800;font-size:13px;box-shadow:0 3px 0 var(--lip);white-space:nowrap}
.bs{display:inline-flex;align-items:center;gap:7px;height:34px;padding:0 13px;border-radius:10px;background:var(--thing);border:1px solid var(--thingline);font-weight:800;font-size:13px;white-space:nowrap;color:var(--ink)}
.card .bs,.thing .bs,.key{background:var(--bson);border-color:transparent;color:var(--bsonink)}
.key{display:inline-flex;align-items:center;height:30px;padding:0 10px;border-radius:9px;font-weight:800;font-size:12.5px}
.link{color:var(--acc);font-weight:800;font-size:13px}
.stage{height:292px;border-radius:14px;background:var(--stage);margin-top:12px;display:flex;align-items:flex-end;justify-content:center;gap:70px;padding-bottom:16px;position:relative;overflow:hidden}
.stage figure{display:flex;flex-direction:column;align-items:center;gap:8px}
.stage img{height:168px;display:block}
.tag{font:800 12px Nunito;background:var(--tagbg);padding:3px 10px;border-radius:99px;color:var(--ink)}
.rh{background:var(--rhbg);border-radius:16px;padding:14px 16px;display:flex;gap:13px;align-items:center;color:var(--rhtext);font-size:12.5px}
.rh .moon{width:40px;height:40px;border-radius:12px;background:var(--rhmoon);flex:none;display:flex;align-items:center;justify-content:center;color:var(--rhink)}
.rh b{color:var(--rhink);font:600 16px Fredoka;display:block}
.row{display:flex;align-items:center;justify-content:space-between;gap:18px;padding:12px 0;border-top:1px solid var(--line)}
.row:first-child{border-top:0;padding-top:2px}.row:last-child{padding-bottom:2px}
.row b{font-weight:800;display:block}.row .d{margin-top:2px}
.tog{width:40px;height:23px;border-radius:12px;background:var(--btn);position:relative;flex:none}.tog:after{content:"";position:absolute;right:3px;top:3px;width:17px;height:17px;border-radius:50%;background:var(--knob)}
.tog.off{background:var(--togoff)}.tog.off:after{right:auto;left:3px;background:var(--knoboff)}
.seg{display:inline-flex;background:var(--track);border-radius:11px;padding:3px;gap:2px}
.seg span{padding:6px 13px;border-radius:9px;font-weight:800;font-size:12.5px;color:var(--ink2);white-space:nowrap}.seg .on{background:var(--segon);color:var(--ink)}
.sl{width:250px;height:6px;border-radius:3px;background:var(--track);position:relative;flex:none}
.sl u{position:absolute;left:0;top:0;bottom:0;border-radius:3px;background:var(--accfill)}
.sl i{position:absolute;top:-6px;width:18px;height:18px;border-radius:50%;background:var(--knob);margin-left:-9px;box-shadow:var(--knobring)}
.val{font-weight:800;color:var(--acc);width:78px;text-align:right;font-size:12.5px}
.pill{display:inline-flex;align-items:center;height:27px;padding:0 12px;border-radius:99px;background:var(--track);font-weight:800;font-size:12.5px;color:var(--ink2)}
.pill.on{background:var(--tint);color:var(--acc);box-shadow:inset 0 0 0 1.5px var(--acc)}
.well{background:var(--well);display:flex;align-items:flex-end;justify-content:center;overflow:hidden}
.well img{display:block;max-width:92%;object-fit:contain;object-position:bottom}
.well.un{background:var(--wellun)}
.sil{display:block;background:var(--sil);-webkit-mask:var(--m) center bottom/contain no-repeat}
.lock{display:inline-flex;align-items:center;gap:5px;height:23px;padding:0 10px 0 8px;border-radius:99px;background:var(--tint);color:var(--acc);font:800 11.5px Nunito;vertical-align:middle;box-shadow:inset 0 0 0 1px var(--thingline)}
.lock svg{width:12px;height:12px;fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}
.ver{width:134px;flex:none;padding:8px 8px 11px;text-align:center}
.ver .well{height:92px;border-radius:11px}.ver .well img,.ver .sil{height:82px}.ver .sil{width:100%}
.ver b{font:600 14px Fredoka;display:block;margin-top:8px}.ver span{font-size:12px;font-weight:800;display:inline-flex;align-items:center;gap:5px}
.ver span svg{width:11px;height:11px}
.back{display:inline-flex;align-items:center;gap:6px;height:30px;padding:0 12px 0 9px;border-radius:10px;font-weight:800;font-size:13px;margin-bottom:14px;color:var(--ink2)}
.cc{overflow:hidden;padding-bottom:13px}.cc .well{height:138px}.cc .well img,.cc .sil{height:122px}.cc .sil{width:100%}
.cc b{font:600 16px Fredoka}
.cc .n{display:flex;justify-content:space-between;align-items:baseline;margin:11px 14px 6px;font-size:12.5px;color:var(--ink2);font-weight:700}
.cc .m{display:flex;justify-content:space-between;align-items:center;margin:0 14px;font-size:12px;color:var(--ink3);font-weight:700}
.cc.unmet b{color:var(--ink2)}
.marks{display:flex;gap:7px;align-items:center}.marks svg{width:14px;height:14px}
.hearts{display:flex;gap:5px;align-items:center}.hearts svg{width:13px;height:13px}
"""

MARK = {"common": '<circle cx="7" cy="7" r="5" %s/>', "rare": '<path d="M7 1.5 12.5 7 7 12.5 1.5 7z" %s/>',
        "epic": '<path d="m7 1.2 1.7 3.6 3.9.5-2.9 2.7.8 3.9L7 10l-3.5 1.9.8-3.9L1.4 5.3l3.9-.5z" %s/>',
        "legendary": '<path d="M1.5 11.5 2.3 4l3 2.8L7 2.5l1.7 4.3 3-2.8.8 7.5z" %s/>'}
HEART = '<path d="M7 12S2 8.9 2 5.6A2.7 2.7 0 0 1 7 4.4a2.7 2.7 0 0 1 5 1.2C12 8.9 7 12 7 12z" %s/>'


def cut_art(tmp):
    for src in ART.glob("*.png"):
        im = Image.open(src).convert("RGBA")
        out = pathlib.Path(tmp) / src.name
        im.crop(im.getchannel("A").getbbox()).save(out)
        CUT[src.stem] = out.as_uri()
    # The kitten asleep is not in the press kit: it is cut from the tour's picture of Settings.
    nap = Image.open(TOUR / "focus-0.png").convert("RGBA").crop((540, 216, 716, 312))
    mark = (255, 0, 255, 255)
    for xy in ((0, 0), (nap.width - 1, 0), (0, nap.height - 1), (nap.width - 1, nap.height - 1)):
        ImageDraw.floodfill(nap, xy, mark, thresh=26)
    px = nap.load()
    for y in range(nap.height):
        for x in range(nap.width):
            if px[x, y] == mark:
                px[x, y] = (0, 0, 0, 0)
    out = pathlib.Path(tmp) / "kitten-nap.png"
    nap.crop(nap.getchannel("A").getbbox()).save(out)
    CUT["kitten-nap"] = out.as_uri()


def art(name):
    return CUT[name]


def icon(name):
    return '<svg viewBox="0 0 17 17">%s</svg>' % ICON[name].replace('fill="#EDE5F8"', 'fill="var(--side)"')


def mark(tier, on=True, size=14):
    return '<svg viewBox="0 0 14 14" width="%d" height="%d">%s</svg>' % (size, size, MARK[tier] % ('fill="%s"' % TIER[tier] if on else 'fill="none" stroke="var(--ink3)" stroke-width="1.3" stroke-dasharray="2 1.6"'))


def marks(met):
    return '<span class="marks">%s</span>' % "".join(mark(t, on) for t, on in zip(("common", "rare", "epic"), met))


def hearts(n):
    return '<span class="hearts">%s Bond</span>' % "".join(
        '<svg viewBox="0 0 14 14">%s</svg>' % (HEART % ('fill="#F590B4"' if i < n else 'fill="none" stroke="var(--ink3)" stroke-width="1.3"')) for i in range(2))


def avatar(name):
    return '<span class="av"><img src="%s"></span>' % art(name)


def sidebar(sel):
    nav = [("Home", "home", ""), ("Collection", "star", '<span class="chip gold">6/32</span>'),
           ("My critters", "plus", '<span class="chip plain">1</span>'), ("Shop", "heart", "")]
    rows = "".join('<div class="nav%s">%s%s%s</div>' % (" sel" if n == sel else "", icon(i), n, b) for n, i, b in nav)
    return ('<div class="side"><div class="brand"><img src="%s"><div><b>Critter Overlay</b><span>Version 3.5.0</span></div></div>'
            '<div class="status"><div class="l1"><em><span class="dot"></span>Gathering</em><span>42 min</span></div>'
            '<div class="out">%s%s<p>2 of 8 out</p></div><div class="bar"><u style="width:62%%"></u></div><p>Next critter in 8 min</p>'
            '<div class="l2"><b><span class="berry"></span>4,371 berries</b><span>Gift in 8 min</span></div></div>'
            '%s<div class="grow"></div><div class="nav%s">%s Settings</div>'
            '<div class="sbtn">Spawn now, 30 berries</div><div class="sbtn">Pause critters</div></div>'
            % (art("icon-256"), avatar("otter"), avatar("kitten"), rows, " sel" if sel == "Settings" else "", icon("sliders")))


def window(look, sel, body, height=714):
    return ('<div class="w" style="%s;height:%dpx">%s<div class="main"><div class="tb"><span>&minus;</span><span>&#9744;</span><span>&times;</span></div>%s</div></div>'
            % (var(look), height, sidebar(sel), body))


def real(name):
    return '<div class="w real"><img src="%s"></div>' % (TOUR / name).as_uri()


def home():
    stage = ('<div class="card"><div style="display:flex;justify-content:space-between;align-items:center"><span class="t">On your desk now</span>'
             '<span style="display:flex;gap:8px"><span class="bs">Spawn now, 30 berries</span><span class="bs">Pause</span></span></div>'
             '<div class="stage"><figure><img src="%s"><span class="tag" style="color:%s">Sea otter</span></figure>'
             '<figure><img src="%s" style="height:146px"><span class="tag">Kitten</span></figure></div></div>' % (art("otter"), "var(--trare)", art("kitten")))
    luck = '<div class="card" style="flex:0 0 186px"><div class="k">Rare luck</div><div class="v">x1.4</div><div class="d">Grows the longer you stay</div></div>'
    rare = ('<div class="rh"><span class="moon"><svg viewBox="0 0 20 20" width="20" height="20"><path d="M14.5 12.6A6.5 6.5 0 0 1 7.4 3.5a6.6 6.6 0 1 0 7.1 9.1z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg></span>'
            '<div><b>Rare Hour today</b>15:00 to 16:00. Rare and better are twice as likely.<b style="margin-top:3px">Starts in 1 h 20 min</b></div></div>')
    seen = ('<div class="card"><div style="display:flex;justify-content:space-between;align-items:baseline"><span class="t">Recent sightings</span>'
            '<span class="link">Open collection</span></div><div class="row" style="margin-top:8px"><b style="color:%s">Sea otter</b><span class="d">Today, 18:23</span></div>'
            '<div class="row"><b>Kitten</b><span class="d">Today, 16:40</span></div></div>' % "var(--trare)")
    return ('<h2 class="pg">Good evening</h2><p class="sub">Your critters have been gathering while you work.</p><div style="height:18px"></div>%s'
            '<div class="flex" style="margin-top:16px">%s%s%s</div>' % (stage, luck, rare, seen))


def collection():
    def card(name, pic, seen, met, bond=0):
        if seen:
            well = '<div class="well"><img src="%s"></div>' % art(pic)
        else:
            well = '<div class="well un"><i class="sil" style="--m:url(%s)"></i></div>' % art(pic)
        return ('<div class="thing cc%s">%s<div class="n"><b>%s</b><span>%s</span></div><div class="m">%s%s</div></div>'
                % ("" if seen else " unmet", well, name, "Seen %d" % seen if seen else "Not yet met", hearts(bond), marks(met)))
    grid = (card("Kitten", "kitten", 14, (1, 1, 0), 1) + card("Rabbit", "rabbit", 5, (1, 0, 0)) + card("Duckling", "duckling", 0, (0, 0, 0))
            + card("Hedgehog", "hedgehog", 0, (0, 0, 0)) + card("Otter", "otter", 3, (1, 1, 0)) + card("Panda", "panda", 0, (0, 0, 0)))
    tiers = "".join('<span>%s<b style="display:block;color:var(--t%s);margin-top:2px;font-size:14px">%s</b>%s</span>' % (mark(t, True, 19), t, n, t.capitalize())
                    for t, n in (("common", "3/8"), ("rare", "2/8"), ("epic", "0/8"), ("legendary", "1/8")))
    return ('<div style="display:flex;justify-content:space-between;align-items:flex-start"><div><h2 class="pg">Collection</h2>'
            '<p class="sub">Everyone you have met so far. Click a critter to open its page.</p></div>'
            '<span class="seg"><span class="on">All</span><span>Found</span><span>Missing</span></span></div>'
            '<div class="card" style="margin-top:16px;display:flex;align-items:center;gap:26px"><div style="flex:1"><div class="v" style="margin:0 0 8px">6 of 32 found</div>'
            '<div class="bar" style="margin:0 0 8px;height:7px"><u style="width:19%%"></u></div><div class="d">Newest: a Sea otter, today at 18:23.</div></div>'
            '<div style="display:flex;gap:24px;text-align:center" class="d">%s</div></div>'
            '<div class="lbl">Critters</div><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px">%s</div>' % (tiers, grid))


def kitten_page():
    def ver(name, pic, tier, seen):
        if seen:
            well = '<div class="well"><img src="%s"></div>' % art(pic)
        else:
            well = '<div class="well un"><i class="sil" style="--m:url(%s)"></i></div>' % art(pic)
        return ('<div class="thing ver">%s<b%s>%s</b><span style="color:var(--t%s)">%s%s</span><div class="d" style="margin-top:2px">%s</div></div>'
                % (well, "" if seen else ' style="color:var(--ink2)"', name, tier, mark(tier, bool(seen)), tier.capitalize(), seen or "&nbsp;"))
    vers = ver("Kitten", "kitten", "common", "Seen 12 times") + ver("Calico kitten", "kitten-calico-pounce", "rare", "Seen twice") + ver("Not yet met", "kitten", "epic", "")
    head = ('<div style="display:flex;gap:24px;align-items:flex-start"><div class="well" style="width:214px;height:206px;flex:none;border-radius:20px"><img src="%s" style="height:176px"></div>'
            '<div style="flex:1;min-width:0"><h2 class="pg" style="font-size:31px">Kitten</h2><p class="sub">Walks with a pounce-pause</p>'
            '<p class="d" style="margin-top:9px;display:flex;gap:9px">%s<span>Dress it, give it treats and play with it. A bonded critter greets your pointer, then curls up beside it.</span></p>'
            '<div class="lbl" style="margin-top:14px">Its versions</div><div style="display:flex;gap:11px">%s</div></div></div>' % (art("kitten"), hearts(1).replace(" Bond", ""), vers))
    wear = ('<div class="lbl">Clothes and treats</div><div class="card"><div class="row"><div><b>Wearing</b><div class="d">Aviator cap</div></div><span class="bs">Dress up</span></div>'
            '<div class="row"><div><b>Treat</b><div class="d">Buy it a treat and a kitten is the next critter to visit you. 40 berries.</div></div><span class="bs">Call a kitten</span></div></div>')
    sett = ('<div class="lbl">How the kitten behaves</div><div class="card">'
            '<div class="row"><div><b>Visits your desk</b><div class="d">Turn it off and no kitten comes.</div></div><span class="tog"></span></div>'
            '<div class="row"><div><b>How often it visits</b></div><span class="seg"><span>Seldom</span><span class="on">Normal</span><span>Often</span><span>Constant</span></span></div>'
            '<div class="row"><div><b>Speed</b></div><span style="display:flex;align-items:center;gap:14px"><span class="sl"><u style="width:40%"></u><i style="left:40%"></i></span><span class="val">average</span></span></div>'
            '<div class="row"><div><b>Trail</b></div><span style="display:flex;gap:6px"><span class="pill on">None</span><span class="pill">Dots</span><span class="pill">Stars</span><span class="pill">Sparkles</span><span class="pill">Bubbles</span><span class="pill">Hearts</span></span></div>'
            '<div class="row"><div><b>Pop sound</b></div><span style="display:flex;align-items:center;gap:10px"><span class="bs" style="padding:0 11px">&#9654;</span><span class="tog"></span></span></div></div>')
    return '<div class="back">&lsaquo; Collection</div>' + head + wear + sett


def tabs(sel):
    return '<div style="margin-top:12px"><span class="seg">%s</span></div>' % "".join(
        '<span%s>%s</span>' % (' class="on"' if t == sel else "", t) for t in ("Desk", "World", "Sound", "App", "Codes and packs"))


def settings_desk():
    def slider(title, desc, pct, val):
        return ('<div class="row"><div><b>%s</b>%s</div><span style="display:flex;align-items:center;gap:14px"><span class="sl"><u style="width:%d%%"></u><i style="left:%d%%"></i></span><span class="val">%s</span></span></div>'
                % (title, '<div class="d">%s</div>' % desc if desc else "", pct, pct, val))
    def panel(pics, title, says):
        return ('<div style="flex:1;min-width:0"><div class="well" style="height:108px;border-radius:12px;gap:4px;padding-bottom:6px">%s</div>'
                '<b style="font:600 15px Fredoka;margin-top:10px;display:block">%s</b><div class="d" style="margin-top:3px">%s</div></div>'
                % ("".join('<img src="%s" style="height:%dpx">' % (art(p), h) for p, h in pics), title, says))
    arrow = '<span style="color:var(--ink3);font-size:18px;margin-top:44px">&rarr;</span>'
    how = ('<div class="card" style="margin-top:14px;display:flex;gap:12px;align-items:flex-start">%s%s%s%s%s</div>' % (
        panel([("rabbit", 70), ("kitten", 78), ("duckling", 60)], "While you work", "Critters gather. One more every 12 min, up to 8."), arrow,
        panel([("kitten-nap", 54)], "When you step away", "After 3 minutes quiet they curl up and nap."), arrow,
        panel([("kitten", 78), ("rabbit", 70)], "When you come back", "They wake with a stretch and carry on. Your luck keeps building.")))
    return ('<h2 class="pg">Settings</h2>' + tabs("Desk")
            + '<p class="sub" style="margin-top:12px">Critters gather while you work and curl up for a nap when you step away.</p>' + how
            + '<div class="lbl">Every critter</div><div class="card">' + slider("Size", "Applies to every critter.", 33, "120 px") + slider("Opacity", "Lower it if they distract you.", 100, "100%") + '</div>'
            + '<div class="lbl">While you work</div><div class="card">'
            '<div class="row"><div><b>How critters arrive</b></div><span class="seg"><span class="on">Gather while I work</span><span>On a timer</span></span></div></div>')


def settings_app(theme):
    """Settings > App as built, down to the Theme row. theme is the choice that is on."""
    plus = '<span class="d">+</span>'
    seg = lambda names, on: '<span class="seg">%s</span>' % "".join('<span%s>%s</span>' % (' class="on"' if n == on else "", n) for n in names)
    row = lambda title, desc, right, chip="": ('<div class="row"><div><div style="display:flex;align-items:center;gap:8px"><b>%s</b>%s</div><div class="d">%s</div></div>'
                                               '<span style="display:flex;align-items:center;gap:7px">%s</span></div>' % (title, chip, desc, right))
    return ('<h2 class="pg">Settings</h2>' + tabs("App") + '<p class="sub" style="margin-top:12px">Startup, shortcuts, updates and the small print.</p>'
            + '<div class="lbl">Startup</div><div class="card">' + row("Start with Windows", "Your critters are ready when you log in.", '<span class="tog off"></span>') + '</div>'
            + '<div class="lbl">Shortcuts</div><div class="card">'
            + row("Pause or resume", "Works from any app.", '<span class="key">Ctrl</span>%s<span class="key">Shift</span>%s<span class="key">P</span><span class="bs" style="margin-left:8px">Change</span>' % (plus, plus))
            + row("Spawn a critter", "Optional.", '<span class="d" style="margin-right:6px">Not set</span><span class="bs">Set</span>', '<span class="chip new">New</span>') + '</div>'
            + '<div class="lbl">Display</div><div class="card">'
            + row("Theme", "Dark to start with. Pick Light, or let it follow Windows.", seg(("Match Windows", "Light", "Dark"), theme))
            + row("Animation detail", "Simple uses fewer animation layers, for slower computers.", seg(("Detailed", "Simple"), "Detailed")) + '</div>')


def lock_panel(look, width=560):
    lock = '<span class="lock"><svg viewBox="0 0 12 12">%s</svg>Full edition</span>' % ICON["lock"]
    return ('<div class="w" style="%s;width:%dpx;display:block;padding:22px 24px"><div class="t" style="margin-bottom:12px">The lock</div>'
            '<div class="thing" style="padding:14px 16px;display:flex;justify-content:space-between;align-items:center;gap:14px"><div><b style="font:600 16px Fredoka">Draw in your own app</b> %s'
            '<div class="d" style="margin-top:4px">Get a template, draw each part on its own layer, then bring the file back.</div></div><span class="bs">See what it does</span></div>'
            '<div style="margin-top:16px"><span class="bp">Get the full edition</span><span class="bs" style="margin-left:8px">Not now</span></div>'
            '<p class="d" style="margin-top:14px">A locked thing stays bright and says what it is. Only the chip and its button differ.</p></div>'
            % (var(look), width, lock))


def board(n, title, lede, body):
    return ('<!doctype html><meta charset="utf-8"><style>%s</style><div class="hd"><i>%d</i><h1>%s</h1></div><p class="lede">%s</p>%s'
            % (CSS.replace("FREDOKA", (FONTS / "Fredoka.ttf").as_uri()).replace("NUNITO", (FONTS / "Nunito.ttf").as_uri()), n, title, lede, body))


def col(cap, small, inner, notes, zoom=1.0, width=1034):
    return ('<div style="width:%dpx"><div class="cap">%s<small>%s</small></div><div style="zoom:%s">%s</div><ul class="notes">%s</ul></div>'
            % (round(width * zoom), cap, small, zoom, inner, "".join("<li>%s</li>" % x for x in notes)))


def board_home():
    z = 0.72
    body = '<div class="cols">%s%s%s</div>' % (
        col("Today", "the dark theme as it ships", real("home-0.png"), [
            "A real picture of the app, from the test machine.", "<b>Hardly any purple:</b> the window is nearly black.",
            "The critters stand on a grey strip.", "Small words, and an outline round everything."], z),
        col("Dusk", "purple in the surfaces", window("dusk", "Home", home()), [
            "<b>The whole window is purple,</b> deep but plainly not black.", "<b>Critters stand on lilac,</b> here and on every page.",
            "Bigger words. Groups are soft panels with no outline.", "The two critters out show in the status card, on every page.",
            "The softer of the two. Closest to the lilac app the trailer and store pictures show."], z),
        col("Midnight", "purple as the light", window("midnight", "Home", home()), [
            "<b>The window is nearly black;</b> purple is the light the critters stand in.", "<b>Critters are the brightest thing</b> on every page.",
            "The same bigger words and soft panels as Dusk.", "More contrast, more like a game. Further from today's lilac."], z))
    return board(23, "The look, dark first: Home three ways", "The same Home page in layout C. Left is today's dark theme. Dusk and Midnight are the two new "
                 "looks: both keep the fonts, the chunky purple button and the layout, and differ in where the purple goes. Both drop the two boxes on Home that repeat the status card.", body)


def board_collection():
    z = 0.72
    body = '<div class="cols">%s%s%s</div>' % (
        col("Dusk", "every critter on a lilac tile", window("dusk", "Collection", collection()), [
            "A critter you have met is a bright lilac tile, the same lilac everywhere.",
            "<b>One not yet met is a shadow you can still see</b> (today it nearly vanishes).",
            "A critter of any colour shows up on lilac, a homemade one included."], z),
        col("Dusk with lights", "the purple window, Midnight's tiles", window("dusklit", "Collection", collection()), [
            "The two can be mixed: Dusk's purple window, with a light behind each critter in place of the tile.",
            "Softer than Dusk's tiles. A dark homemade critter would be harder to see."], z),
        col("Midnight", "a light comes on when you meet one", window("midnight", "Collection", collection()), [
            "A critter you have met stands in a purple light.", "<b>One not yet met is in the dark:</b> meeting it turns its light on.",
            "The page is mostly dark, so the ones you have found stand out most."], z))
    return board(24, "The Collection, three ways", "Where the looks differ most: what is behind each critter. Rarity keeps its own colours in all of them (grey, blue, pink, gold). "
                 "The critters here are the press kit's pictures; the app draws its own, in the same style.", body)


def board_critter():
    z = 0.86
    body = '<div class="cols">%s%s</div>' % (
        col("Dusk", "", window("dusk", "Collection", kitten_page(), 905), [
            "The kitten and each version it has been met in, on lilac.", "Switches, sliders and choices in the same purples."], z),
        col("Midnight", "", window("midnight", "Collection", kitten_page(), 905), [
            "The same page: each version met has its light on.", "The Epic kitten is still in the dark."], z))
    return board(25, "One critter's page, both ways", "The page built in step 5, in each look. Drawn taller than the window to show the controls; the real page scrolls.", body)


def board_settings():
    z = 0.72
    side = lambda look, cap: '<div style="width:560px"><div class="cap">%s<small>the lock, buttons</small></div>%s</div>' % (cap, lock_panel(look))
    body = '<div class="cols">%s%s<div style="display:flex;flex-direction:column;gap:30px">%s%s</div></div>' % (
        col("Dusk", "Settings, Desk", window("dusk", "Settings", settings_desk()), [
            "Today's page, row for row, in the new colours.", "The pictures that explain the app use the same lilac tile."], z),
        col("Midnight", "Settings, Desk", window("midnight", "Settings", settings_desk()), [
            "The same page. Away from the critters it is the darkest of the pages."], z),
        side("dusk", "Dusk"), side("midnight", "Midnight"))
    return board(26, "Settings and the lock, both ways", "A Settings tab, and the lock the free and full editions will need in 3.6.0: one small purple chip with a padlock. The thing it locks stays bright.", body)


def pair(sel, page, dark_notes, light_notes, height=714, z=0.86):
    """One page in the look picked and in its light theme, side by side."""
    return '<div class="cols">%s%s</div>' % (
        col("Dark", "Dusk with lights: how the app starts", window(PICK, sel, page("Dark"), height), dark_notes, z),
        col("Light", "for a player who switches", window("light", sel, page("Light"), height), light_notes, z))


def board_pick_home():
    return board(27, "Your pick, and its light theme: Home", "Dusk with lights is the dark theme, and the one a fresh install starts in. The light theme follows the same rules "
                 "with the lights up: a lilac window, panels nearly white, and the same purple light where the critters stand.", pair("Home", lambda t: home(), [
                     "<b>Dusk's purple window,</b> with a purple light where the critters stand.", "The critters out show as faces in the status card, on every page.",
                     "Home no longer repeats the status card: the desk comes first."], [
                     "<b>The same page, same places, same sizes.</b> Only the colours change.", "Purple is still the colour: lilac window, purple light, purple button.",
                     "Rarity keeps its colours, in darker inks so the words read on white."]))


def board_pick_collection():
    return board(28, "The Collection, dark and light", "A critter you have met stands in a purple light. One not yet met has no light, in either theme.",
                 pair("Collection", lambda t: collection(), [
                     "Met: the light is on.", "<b>Not yet met: a shadow on a dark tile,</b> still easy to see."], [
                     "Met: the same purple light, softer, on a white card.", "<b>Not yet met: a pale shadow on a pale tile.</b>"]))


def board_pick_critter():
    return board(29, "One critter's page, dark and light", "Drawn taller than the window to show the controls; the real page scrolls.",
                 pair("Collection", lambda t: kitten_page(), [
                     "The kitten and each version met stand in the light.", "The Epic kitten is still in the dark."], [
                     "The same page in light.", "Switches, sliders and choices keep the one purple."], 905))


def board_pick_settings():
    under = lambda look, cap: '<div style="width:889px"><div class="cap">%s<small>the lock chip and its buttons</small></div>%s</div>' % (cap, lock_panel(look, 889))
    body = pair("Settings", settings_app, [
        "<b>Theme starts on Dark</b> for a fresh install.", "A player who already has the app keeps what they chose."], [
        "<b>One click on Light</b> and the whole app changes at once.", "Match Windows is still there for a player who wants it."])
    body += '<div class="cols" style="margin-top:30px">%s%s</div>' % (under(PICK, "Dark"), under("light", "Light"))
    return board(30, "Where the player switches, and the lock", "The Theme row is already in Settings, under App. It starts on Dark; Light and Match Windows are one click. "
                 "Below, the lock chip the free and full editions need in 3.6.0, in both themes.", body)


BOARDS = [("23-dark-home", board_home, 2390, 1010), ("24-dark-collection", board_collection, 2390, 960),
          ("25-dark-critter-page", board_critter, 1930, 1110), ("26-dark-settings-lock", board_settings, 2230, 860),
          ("27-pick-home", board_pick_home, 1930, 1010), ("28-pick-collection", board_pick_collection, 1930, 960),
          ("29-pick-critter-page", board_pick_critter, 1930, 1110), ("30-pick-settings-lock", board_pick_settings, 1930, 1330)]


def main():
    bad = check()
    if bad:
        sys.exit("too close to read:\n  " + "\n  ".join(bad))
    if TOUR is None or not (TOUR / "home-0.png").exists() or not pathlib.Path(EDGE).exists():
        sys.exit(__doc__)
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        cut_art(tmp)
        for name, fn, w, h in BOARDS:
            html = pathlib.Path(tmp) / (name + ".html")
            html.write_text(fn(), encoding="utf-8")
            png = OUT / (name + ".png")
            png.unlink(missing_ok=True)
            subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                            "--user-data-dir=%s" % (pathlib.Path(tmp) / ("profile-" + name)), "--allow-file-access-from-files",
                            "--window-size=%d,%d" % (w, h), "--screenshot=%s" % png, html.as_uri()],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for _ in range(160):
                if png.exists() and png.stat().st_size > 0:
                    break
                time.sleep(0.25)
            else:
                sys.exit("no picture for " + name)
            print(name)


if __name__ == "__main__":
    main()
