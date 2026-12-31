"""The pictures for the Studio's first starter-set design session (README.md).

Four things, each with a picture of today and two or three options drawn as
mock-ups: the starter looks washed out (review fault 1), recolouring is one
shape at a time (fault 2), a part can't be resized as a whole (fault 4), and
the blush can't be moved or put on one cheek.

    python design/studio/starter-set/draw.py [EDGE_EXE]

Every picture is an HTML page drawn by Microsoft Edge, headless, as
design/ui-3.5/layouts.py does. The window is drawn in the app's dark theme
(the DARK table in godot/gui/palette.gd), laid out as the review's screenshots
of the Studio (design/studio/review/), with the round cat from
godot/studio/starters/round-cat.json drawn the way godot/studio/shape_svg.gd
draws it. The "today" pictures for faults 1, 2 and 4 hold the review's own
screenshots. The numbered PNGs and 00-all-pictures.png land beside this file;
the HTML is made in a temporary folder and not kept.
"""
import json, math, pathlib, subprocess, sys, tempfile, time

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT.parent.parent.parent
REVIEW = ROOT.parent / "review"
FONTS = REPO / "godot" / "fonts"
CAT = json.loads((REPO / "godot" / "studio" / "starters" / "round-cat.json").read_text(encoding="utf-8"))
EDGE = sys.argv[1] if len(sys.argv) > 1 else r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# The dark theme (godot/gui/palette.gd DARK), and the yellow that marks what a mock-up changes.
C = {"ground": "#211838", "side": "#1A1230", "surface": "#2A2046", "thing": "#342859", "raised": "#4C3D84",
     "div": "#3E3266", "track": "#3F3369", "ink": "#F6F1FF", "ink2": "#CFC3E8", "ink3": "#AC9ECC", "acc": "#CDB4FF",
     "btn": "#7C4DD6", "lip": "#4B2A8C", "accent": "#A98BF5", "navsel": "#3B2D6A", "seg": "#4C3D84", "knob": "#F5EFFC",
     "dash": "#5B4C8A", "dng": "#FF9DB0", "dngbg": "#3A1A26", "tipbg": "#F0E8FB", "tipink": "#251A35", "new": "#FFD77A"}
W, H = 1142, 714                       # the window, as the review's screenshots
S = 4 / 3                              # canvas: px per frame unit (150% at the review's 89%)
OX, OY = 370, 130 + 120 * S            # where the frame's (0, 0) is on the canvas
LINE, BLUSH = "#5B3A29", "#F29C9C"
FUR, BELLY, STRIPE = "#F6C28F", "#FFF1E2", "#E0823F"
GREY = {FUR: "#B9B3C6", STRIPE: "#857C98"}     # the grey cat of the recolour pictures


def px(x, y):
    return OX + x * S, OY + y * S


# --- The critter, as shape_svg.gd draws it ---------------------------------------------

def f(n):
    return ("%.2f" % n).rstrip("0").rstrip(".")


def curve(pts):
    n = len(pts)
    P = lambda i: pts[max(0, min(n - 1, i))]
    d = "M%s %s" % (f(pts[0][0]), f(pts[0][1]))
    for i in range(n - 1):
        p0, p1, p2, p3 = P(i - 1), P(i), P(i + 1), P(i + 2)
        d += " C%s %s %s %s %s %s" % (f(p1[0] + (p2[0] - p0[0]) / 6), f(p1[1] + (p2[1] - p0[1]) / 6),
                                      f(p2[0] - (p3[0] - p1[0]) / 6), f(p2[1] - (p3[1] - p1[1]) / 6), f(p2[0]), f(p2[1]))
    return d


def el(s, attrs):
    w, h = s["w"] / 2 if "w" in s else 0, s["h"] / 2 if "h" in s else 0
    t = s["t"]
    if t == "stroke":
        return '<path d="%s" %s/>' % (curve(s["pts"]), attrs)
    if t == "ellipse":
        g = '<ellipse cx="0" cy="0" rx="%s" ry="%s"' % (f(w), f(h))
    elif t == "rect":
        g = '<rect x="%s" y="%s" width="%s" height="%s" rx="%s"' % (f(-w), f(-h), f(s["w"]), f(s["h"]), f(s.get("r", 0)))
    elif t == "tri":
        ax = -w + s.get("apex", 0.5) * s["w"]
        g = '<path d="M%s %s L%s %s L%s %s Z" stroke-linejoin="round"' % (f(ax), f(-h), f(w), f(h), f(-w), f(h))
    elif t == "heart":
        g = ('<path d="M0 {a} C{b} {c} {d} {e} {g} {e} C{h} {e} 0 {i} 0 {j} C0 {i} {k} {e} {l} {e} C{m} {e} {n} {c} 0 {a}Z"'
             .format(a=f(h * .9), b=f(-w * 1.1), c=f(h * .1), d=f(-w * .9), e=f(-h), g=f(-w * .45), h=f(-w * .2),
                     i=f(-h * .8), j=f(-h * .5), k=f(w * .2), l=f(w * .45), m=f(w * .9), n=f(w * 1.1)))
    tf = ' transform="translate(%s %s)%s"' % (f(s["x"]), f(s["y"]), " rotate(%s)" % f(s["rot"]) if s.get("rot") else "")
    return g + tf + " " + attrs + "/>"


def eye(s):
    x, y, w, h, fill = s["x"], s["y"], s["w"] / 2, s["h"] / 2, s["fill"]
    return ('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"/>' % (f(x), f(y), f(w), f(h), fill)
            + '<circle cx="%s" cy="%s" r="%s" fill="#FFFFFF"/>' % (f(x + w * .28), f(y - h * .38), f(min(w, h) * .38))
            + '<circle cx="%s" cy="%s" r="%s" fill="#FFFFFF" opacity="0.8"/>' % (f(x - w * .3), f(y + h * .35), f(min(w, h) * .16)))


def cheek(x, y, w, h, fill=BLUSH, op=0.7):
    return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" opacity="%s"/>' % (f(x), f(y), f(w), f(h), fill, op)


def auto_cheeks(eyes, sides=(0, 1)):
    # shape_svg.gd _blush(): a rosy mark under each eye.
    return "".join(cheek(s["x"], s["y"] + s["h"] * .75, s["w"] * .55, s["w"] * .3) for i, s in enumerate(eyes) if i in sides)


UID = [0]


def layer(shapes, extra=""):
    outlined = [s for s in shapes if s.get("line", True) and not s.get("inside") and s["t"] != "eye"]
    plain = [s for s in shapes if not s.get("inside") and s["t"] != "eye"]
    marks = [s for s in shapes if s.get("inside") and s["t"] != "eye"]
    out = ""
    if outlined:
        out += "<g>"
        for s in outlined:
            if s["t"] == "stroke":
                out += el(s, 'fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"' % (LINE, f(s["width"] + 12)))
            else:
                out += el(s, 'fill="%s" stroke="%s" stroke-width="12" stroke-linejoin="round"' % (LINE, LINE))
        out += "</g>"
    for s in plain:
        if s["t"] == "stroke":
            out += el(s, 'fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"' % (s["fill"], f(s["width"])))
        else:
            out += el(s, 'fill="%s"' % s["fill"])
    if marks or extra:
        UID[0] += 1
        cid = "cl%d" % UID[0]
        out += '<defs><clipPath id="%s">%s</clipPath></defs><g clip-path="url(#%s)">' % (
            cid, "".join(el(s, "") for s in plain if s["t"] != "stroke"), cid)
        out += "".join(el(s, 'fill="%s"' % s["fill"]) for s in marks) + extra + "</g>"
    return out + "".join(eye(s) for s in shapes if s["t"] == "eye")


def tint(hexc, k):
    n = int(hexc[1:], 16)
    return "#%02X%02X%02X" % tuple(round(v * k) for v in (n >> 16, (n >> 8) & 255, n & 255))


ORDER = ["tail", "leg-back-far", "leg-front-far", "walk-body", "leg-back", "leg-front", "ear-r", "ear-l", "head", "eyes", "nose"]


def cat_layers(recolour=None):
    L = {k: [dict(s, fill=(recolour or {}).get(s["fill"], s["fill"])) for s in v] for k, v in CAT["layers"].items()}
    for part in ("leg-front", "leg-back"):
        L[part + "-far"] = [dict(s, x=s["x"] + 8, fill=tint(s["fill"], .82)) for s in L[part]]
    return L


def critter(recolour=None, fade=None, blush="auto", groups=None, head_extra=""):
    """The round cat's SVG in frame units. fade: part -> opacity. blush: "auto" (both cheeks, as today), a tuple of
    which cheeks, or "" for none. groups: [(parts, transform)] to move a set of parts together. head_extra: more
    marks clipped inside the head (the blush as shapes)."""
    L = cat_layers(recolour)
    fade = fade or {}
    cheeks = auto_cheeks(L["eyes"]) if blush == "auto" else (auto_cheeks(L["eyes"], blush) if blush else "")
    tf = {}
    for parts, t in groups or []:
        for p in parts:
            tf[p] = t
    out = ""
    for part in ORDER:
        body = layer(L[part], cheeks + head_extra if part == "head" else "")
        op = ' opacity="%s"' % fade[part] if part in fade else ""
        t = ' transform="%s"' % tf[part] if part in tf else ""
        out += '<g%s%s>%s</g>' % (op, t, body)
    return out


def scale_about(x, y, k):
    return "translate(%s %s) scale(%s) translate(%s %s)" % (f(x), f(y), f(k), f(-x), f(-y))


# --- The window ------------------------------------------------------------------------

def font_css():
    return ("@font-face{font-family:Fredoka;src:url(%s)}@font-face{font-family:Nunito;src:url(%s)}"
            % ((FONTS / "Fredoka.ttf").as_uri(), (FONTS / "Nunito.ttf").as_uri()))


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#120C1E;font-family:Nunito,sans-serif;color:%(ink)s;padding:34px 40px 30px;width:1222px}
.hd{display:flex;align-items:center;gap:18px}
.n{background:%(btn)s;color:#fff;border-radius:16px;min-width:62px;height:62px;display:inline-flex;align-items:center;justify-content:center;font-family:Fredoka;font-weight:600;font-size:34px;padding:0 12px;box-shadow:0 4px 0 %(lip)s}
.t{font-family:Fredoka;font-weight:600;font-size:34px;color:%(ink)s}
.k{margin-left:auto;font-size:14px;font-weight:900;letter-spacing:.12em;color:%(tipink)s;background:%(new)s;border-radius:10px;padding:6px 12px}
.k.today{background:%(track)s;color:%(ink2)s}
.lede{font-size:19px;font-weight:700;color:%(ink2)s;margin:12px 0 20px 80px;line-height:1.4}
.notes{display:flex;gap:26px;margin-top:18px;font-size:17px;font-weight:700;color:%(ink2)s;line-height:1.45}
.notes div{flex:1}
.notes b{color:%(ink)s;font-weight:900}
.key{display:inline-block;width:18px;height:12px;border:2.5px dashed %(new)s;border-radius:4px;vertical-align:-1px;margin-right:6px}
.shot{width:1142px;height:714px;border-radius:14px;overflow:hidden;box-shadow:0 14px 40px rgba(0,0,0,.55);position:relative}
.shot img{display:block;width:1142px;height:714px}
.win{position:relative;width:1142px;height:714px;border-radius:14px;overflow:hidden;background:%(ground)s;box-shadow:0 14px 40px rgba(0,0,0,.55);font-size:13px;font-weight:800;color:%(ink)s}
.ab{position:absolute}
.top{left:0;top:0;width:1142px;height:54px;background:%(side)s;border-bottom:2px solid %(div)s}
.lay{left:0;top:54px;width:228px;height:660px;background:%(side)s;padding:12px 10px}
.rail{left:228px;top:54px;width:58px;height:660px;background:%(ground)s;border-right:2px solid %(div)s;border-left:2px solid %(div)s}
.right{left:856px;top:54px;width:286px;height:660px;background:%(side)s;border-left:2px solid %(div)s;padding:12px 12px}
.btn{display:inline-flex;align-items:center;gap:6px;background:%(raised)s;color:%(ink)s;border-radius:11px;padding:6px 12px;font-size:13px;font-weight:800;white-space:nowrap}
.save{background:%(btn)s;color:#fff;border-radius:13px;padding:10px 16px;font-size:15px;box-shadow:0 3px 0 %(lip)s}
.seg{display:inline-flex;background:%(track)s;border-radius:13px;padding:4px;gap:2px}
.seg span{padding:6px 12px;font-size:13px;font-weight:800;color:%(ink2)s;border-radius:10px;white-space:nowrap}
.seg span.on{background:%(seg)s;color:%(ink)s;outline:2px solid %(acc)s}
.tog{display:inline-block;width:40px;height:23px;border-radius:23px;background:%(track)s;position:relative;vertical-align:middle;flex:none}
.tog:after{content:"";position:absolute;left:4px;top:4px;width:15px;height:15px;border-radius:15px;background:%(ink3)s}
.tog.on{background:%(btn)s}.tog.on:after{left:21px;background:%(knob)s}
.h2{font-family:Fredoka;font-weight:600;font-size:17px;color:%(ink)s}
.h3{font-size:11.5px;font-weight:800;color:%(ink2)s;margin:9px 0 5px}
.sec{font-size:11px;font-weight:900;letter-spacing:.07em;color:%(acc)s;margin:10px 0 4px 4px;display:flex;justify-content:space-between}
.sec i{font-style:normal;letter-spacing:0;font-weight:700;color:%(ink3)s}
.row{display:flex;align-items:center;height:29px;padding:0 8px;border-radius:10px;margin-bottom:2px;font-size:13px;font-weight:800;color:%(ink)s}
.row .c{margin-left:auto;color:%(ink3)s;font-size:12px;width:22px}
.row svg{width:14px;height:14px;margin-left:8px;stroke:%(ink3)s;fill:none;stroke-width:1.7}
.row.sel{background:%(navsel)s;outline:2px solid %(acc)s}
.row.auto{color:%(ink3)s;font-weight:700;font-size:12.5px}
.row.empty{height:38px;border:1.6px dashed %(dash)s;flex-direction:column;align-items:flex-start;justify-content:center;padding-left:26px;line-height:1.2}
.row.empty small{font-size:11px;color:%(ink3)s;font-weight:700}
.chip{font-size:11px;font-weight:900;border-radius:9px;padding:3px 8px;background:%(navsel)s;color:%(acc)s}
.tool{width:40px;height:40px;margin:8px auto 0;border-radius:11px;display:flex;align-items:center;justify-content:center;position:relative}
.tool svg{width:20px;height:20px;stroke:%(ink2)s;fill:none;stroke-width:1.8;stroke-linejoin:round;stroke-linecap:round}
.tool b{position:absolute;right:1px;bottom:-1px;font-size:9px;color:%(ink3)s;font-weight:800}
.tool.on{background:%(navsel)s;outline:2px solid %(acc)s}
.sw{display:inline-block;width:25px;height:25px;border-radius:8px;margin:0 3px 4px 0;vertical-align:top}
.sw.ring{outline:2.5px solid %(acc)s;outline-offset:2px}
.sq{height:86px;border-radius:10px;background:linear-gradient(to top,#000,transparent),linear-gradient(to right,#fff,#E0823F)}
.hue{height:13px;border-radius:7px;margin-top:9px;background:linear-gradient(to right,red,#ff0,lime,cyan,blue,#f0f,red)}
.hex{display:flex;gap:8px;margin-top:9px;align-items:center}
.hex i{width:34px;height:30px;border-radius:9px;display:block}
.hex span{flex:1;height:30px;border-radius:9px;background:%(ground)s;color:%(ink3)s;font-weight:700;padding:6px 10px;border:1.5px solid %(div)s}
.opt{flex:1;background:%(ground)s;border-radius:12px;padding:6px 8px 6px 10px;display:flex;align-items:center;gap:6px}
.opt div{flex:1;font-size:13px;line-height:1.2}.opt small{display:block;font-size:11px;color:%(ink3)s;font-weight:700}
.prev{height:118px;border-radius:14px;background:%(surface)s;position:relative;overflow:hidden}
.mv{display:flex;gap:5px;margin-top:8px}.mv .btn{flex:1;justify-content:center;padding:8px 4px}
.eyes{display:flex;gap:6px;margin-top:8px}.eyes div{flex:1;height:52px;border-radius:11px;background:%(raised)s;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;font-size:11px}
.eyes div.on{outline:2px solid %(acc)s;background:%(navsel)s}
.eyes i{width:11px;height:13px;border-radius:50%%;background:#1A1020;display:block;box-shadow:inset 3px -3px 0 -1px #1A1020,inset -2px 3px 0 0 #fff}
.new{outline:2.5px dashed %(new)s;outline-offset:3px;border-radius:12px}
.tag{position:absolute;background:%(new)s;color:%(tipink)s;font-size:11px;font-weight:900;border-radius:8px;padding:2px 7px;white-space:nowrap}
.note{font-size:12px;font-weight:700;color:%(ink2)s;line-height:1.35}
.bar{background:%(navsel)s;border-radius:12px;padding:9px 10px;margin-top:8px;font-size:12.5px;font-weight:800;line-height:1.3;color:%(ink)s}
.bar .btn{background:%(btn)s;color:#fff;margin-top:7px;box-shadow:0 2px 0 %(lip)s}
.big{display:inline-flex;flex-direction:column;align-items:center;gap:7px;margin:0 3px 2px 0;font-size:10.5px;font-weight:800;color:%(ink2)s;width:39px;text-align:center;line-height:1.1}
.big i{width:32px;height:32px;border-radius:12px;display:block}
.big.ring i{outline:3px solid %(acc)s;outline-offset:2px}
.slider{height:8px;border-radius:8px;background:%(track)s;position:relative;margin:10px 4px 4px}
.slider i{position:absolute;left:0;top:0;height:8px;width:55%%;border-radius:8px;background:%(btn)s}
.slider b{position:absolute;left:52%%;top:-5px;width:18px;height:18px;border-radius:18px;background:%(knob)s}
.stamp{position:absolute;right:14px;bottom:12px;font-size:11px;font-weight:900;letter-spacing:.14em;color:%(ink3)s;opacity:.8}
""" % C

ICONS = {
    "move": '<path d="M5 3l11 6-5 1.5L9 16z"/>', "oval": '<ellipse cx="10" cy="10" rx="7.5" ry="5.5"/>',
    "rect": '<rect x="3" y="5" width="14" height="10" rx="3"/>', "tri": '<path d="M10 3.5 17 16H3z"/>',
    "drop": '<path d="M10 3c3 4 5 6.5 5 9a5 5 0 0 1-10 0c0-2.5 2-5 5-9z"/>',
    "heart": '<path d="M10 16S3 11.6 3 7.4A3.6 3.6 0 0 1 10 6a3.6 3.6 0 0 1 7 1.4C17 11.6 10 16 10 16z"/>',
    "star": '<path d="m10 2.8 2.2 4.6 5 .7-3.6 3.5.9 5-4.5-2.4-4.5 2.4.9-5L2.8 8.1l5-.7z"/>',
    "blob": '<path d="M4 9c0-4 4-6 7-5s6 3 5 7-4 6-8 5-4-3-4-7z"/>', "line": '<path d="M3 13c3-7 5 3 8-3s4-2 6-4"/>',
    "eye": '<ellipse cx="10" cy="10" rx="5" ry="6.5"/><circle cx="11.5" cy="7.5" r="1.6" fill="currentColor"/>',
    "blush": '<ellipse cx="6" cy="11" rx="3.6" ry="2.2" fill="#F29C9C" stroke="none"/><ellipse cx="14.5" cy="11" rx="3.6" ry="2.2" fill="#F29C9C" stroke="none"/><path d="M4.5 6.5h3M13 6.5h3"/>',
    "hand": '<path d="M7 10V5a1.3 1.3 0 0 1 2.6 0v4M9.6 9V3.8a1.3 1.3 0 0 1 2.6 0V9M12.2 9V5a1.3 1.3 0 0 1 2.6 0v6c0 3-2 5-5 5s-4-1-5.5-3.5L3 10a1.3 1.3 0 0 1 2.2-1.3L7 11"/>',
    "eye-o": '<path d="M2 10s3-5 8-5 8 5 8 5-3 5-8 5-8-5-8-5z"/><circle cx="10" cy="10" r="2.2"/>',
    "lock": '<rect x="4.5" y="9" width="11" height="8" rx="2"/><path d="M7 9V6.5a3 3 0 0 1 6 0V9"/>',
}
KEYS = {"move": "V", "oval": "E", "rect": "R", "tri": "T", "drop": "D", "heart": "H", "star": "S", "blob": "B", "line": "L",
        "eye": "I", "blush": "U"}


def ic(name, size=20):
    return '<svg viewBox="0 0 20 20" width="%d" height="%d">%s</svg>' % (size, size, ICONS[name])


def topbar():
    return ('<div class="ab top">'
            '<div class="ab" style="left:20px;top:17px;font-size:14px;color:%(ink2)s">&lsaquo;&nbsp; My critters</div>'
            '<div class="ab" style="left:122px;top:9px;width:2px;height:36px;background:%(div)s"></div>'
            '<div class="ab" style="left:138px;top:10px;width:34px;height:34px;border-radius:10px;background:%(raised)s;outline:2px solid %(acc)s"></div>'
            '<div class="ab" style="left:146px;top:18px;width:18px;height:18px;border-radius:18px;border:2.5px solid %(acc)s"></div>'
            '<div class="ab" style="left:182px;top:9px;font-family:Fredoka;font-weight:600;font-size:17px">Critter Studio</div>'
            '<div class="ab" style="left:182px;top:31px;font-size:11px;color:%(ink3)s;font-weight:700">Built from shapes</div>'
            '<div class="ab" style="left:344px;top:19px;font-size:12px;color:%(ink3)s">Name</div>'
            '<div class="ab" style="left:384px;top:11px;width:150px;height:32px;border-radius:11px;background:%(ground)s;border:1.5px solid %(div)s;padding:6px 10px;color:%(ink3)s;font-weight:700">Name it</div>'
            '<div class="ab seg" style="left:594px;top:9px"><span class="on">Shapes</span><span>Pins</span></div>'
            '<div class="ab" style="left:814px;top:17px;color:%(ink3)s;font-size:16px">&#8630;&nbsp;&nbsp;&nbsp;&nbsp;&#8631;&nbsp;&nbsp;&nbsp;&nbsp;&#9432;</div>'
            '<div class="ab btn save" style="left:933px;top:8px">Save</div>'
            '<div class="ab" style="left:1022px;top:14px;color:%(ink3)s;font-size:17px;letter-spacing:22px">&#8211;&#9744;&#10005;</div>'
            '</div>') % C


EYE_O = ICONS["eye-o"]
LOCK = ICONS["lock"]


def lrow(name, count="", sel=False, extra=""):
    icons = '<svg viewBox="0 0 20 20">%s</svg><svg viewBox="0 0 20 20">%s</svg>' % (EYE_O, LOCK)
    return '<div class="row%s"%s>%s<span class="c">%s</span>%s</div>' % (" sel" if sel else "", extra, name, count, icons)


def layers(sel=(), counts=None, newrows=None):
    counts = dict({"Head": 5, "Eyes": 2, "Ear": 2, "Far ear": 2, "Tail": 1, "Nose": 1, "Body": 2, "Front leg": 1, "Back leg": 1}, **(counts or {}))
    newrows = newrows or set()
    r = lambda n: lrow(n, counts[n], n in sel, ' style="outline:2.5px dashed %s;outline-offset:1px"' % C["new"] if n in newrows else "")
    return ('<div class="ab lay"><div style="display:flex;align-items:center;justify-content:space-between">'
            '<span class="h2" style="font-size:18px">Layers</span><span class="chip">Side-on, walks on four</span></div>'
            '<div class="sec">EVERY POSE <i>head and face</i></div>' + "".join(r(n) for n in ["Head", "Eyes", "Ear", "Far ear", "Tail", "Nose"]) +
            '<div class="row empty">Open mouth<small>Without one: no yawn...</small></div>'
            '<div class="row auto">&#10042;&nbsp; Closed eyes &middot; auto...</div>'
            '<div class="sec">WALKING <i>needed</i></div>' + "".join(r(n) for n in ["Body", "Front leg", "Back leg"]) +
            '<div class="row auto">&#10042;&nbsp; Far front leg &middot; auto...</div>'
            '<div class="row auto">&#10042;&nbsp; Far back leg &middot; auto...</div>'
            '<div class="sec">SITTING</div><div class="row auto">&#10042;&nbsp; Sitting body &middot; Automatic</div></div>')


def rail(on="move", extra=None):
    tools = ["move", None, "oval", "rect", "tri", "drop", "heart", "star", "blob", "line", "eye"] + ([extra] if extra else []) + [None, "hand"]
    out = '<div class="ab rail">'
    for t in tools:
        if t is None:
            out += '<div style="height:1.5px;background:%s;margin:8px 10px 0"></div>' % C["div"]
            continue
        cls = "tool" + (" on" if t == on else "") + (" new" if t == extra else "")
        out += '<div class="%s">%s<b>%s</b></div>' % (cls, ic(t), KEYS.get(t, ""))
    return out + "</div>"


def canvas_bar(label, sub, switches=None, newswitch=None):
    sw = switches if switches is not None else ['<span class="btn">&#8681; Snap</span>', '<span class="btn">%s Other layers</span>' % ic("eye-o", 14)]
    acts = "".join('<span style="opacity:%s">%s</span>' % (".9" if sub != "nothing picked" else ".35", s) for s in
                   ["&#10697;", "&#10696;", "&#9651;", "&#10063;", '<span style="color:%s">&#128465;</span>' % C["dng"]])
    return ('<div class="ab" style="left:298px;top:64px;display:flex;align-items:center;gap:14px;font-size:13px">'
            '<b>%s</b><span style="color:%s;font-weight:700">%s</span><span style="display:flex;gap:16px;color:%s;font-size:14px;margin-left:6px">%s</span></div>'
            '<div class="ab" style="right:298px;top:60px;display:flex;gap:8px">%s</div>'
            '<div class="ab btn" style="left:298px;top:93px">&#9649; Guide</div>') % (label, C["ink3"], sub, C["ink2"], acts, "".join(sw))


def canvas(art, overlay="", cursor=None):
    # The frame (300 x 400 with 120 of headroom), the middle and ground lines, the critter, then overlay in px.
    x0, y0 = px(0, -120)
    x1, y1 = px(300, 280)
    gx0, gy = px(-30, 262)
    gx1, _ = px(330, 262)
    cur = ""
    if cursor:
        cx, cy = cursor
        cur = ('<path d="M{x} {y} l0 19 l5 -4.5 l3.6 7.5 l3.2 -1.5 l-3.5 -7.2 l6.4 -.4z" fill="#fff" stroke="#111" stroke-width="1.3" stroke-linejoin="round"/>'
               .format(x=f(cx), y=f(cy)))
    return ('<svg class="ab" style="left:0;top:0" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, H, W, H) +
            '<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (f(x0), f(y0), f(x1 - x0), f(y1 - y0), C["surface"]) +
            '<rect x="%s" y="%s" width="%s" height="%s" fill="%s" opacity=".7"/>' % (f(x0), f(y0), f(x1 - x0), f(120 * S), C["ground"]) +
            '<text x="%s" y="%s" font-size="11" font-weight="700" fill="%s" font-family="Nunito">Room for hats</text>' % (f(x0 + 10), f(y0 + 16), C["ink3"]) +
            '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-dasharray="4 4"/>' % (f(x0), f(px(0, 0)[1]), f(x1), f(px(0, 0)[1]), C["dash"]) +
            '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-dasharray="3 4"/>' % (f(px(150, 0)[0]), f(y0), f(px(150, 0)[0]), f(y1), C["dash"]) +
            '<g transform="translate(%s %s) scale(%s)">%s</g>' % (f(OX), f(OY), f(S), art) +
            '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="1.6" stroke-dasharray="8 8"/>' % (f(gx0), f(gy), f(gx1), f(gy), C["acc"]) +
            '<text x="%s" y="%s" font-size="11" font-weight="700" fill="%s" text-anchor="end" font-family="Nunito">Ground</text>' % (f(x1 - 6), f(gy + 16), C["acc"]) +
            overlay + cur + "</svg>" +
            '<div class="ab" style="left:298px;top:668px;display:flex;align-items:center;gap:4px" >'
            '<span class="btn">&minus;</span><span class="btn" style="background:none">150%%</span><span class="btn">+</span><span class="btn">Fit</span></div>'
            '<div class="ab note" style="left:490px;top:680px;color:%s">Hold Space and drag to move around. Ctrl and the wheel zoom.</div>' % C["ink3"])


def handles(x0, y0, x1, y1, size=8, turn=True, tag=None):
    a = C["acc"]
    out = '<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="%s" stroke-width="1.3" stroke-dasharray="4 3"/>' % (f(x0), f(y0), f(x1 - x0), f(y1 - y0), a)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    for hx, hy in [(x0, y0), (mx, y0), (x1, y0), (x1, my), (x1, y1), (mx, y1), (x0, y1), (x0, my)]:
        out += '<rect x="%s" y="%s" width="%d" height="%d" fill="%s" stroke="%s" stroke-width="1.4"/>' % (f(hx - size / 2), f(hy - size / 2), size, size, C["knob"], a)
    if turn:
        out += '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="1.3"/><circle cx="%s" cy="%s" r="5" fill="%s" stroke="%s" stroke-width="1.4"/>' % (
            f(mx), f(y0), f(mx), f(y0 - 18), a, f(mx), f(y0 - 23), C["knob"], a)
    if tag:
        out += ('<rect x="%s" y="%s" width="64" height="17" rx="3" fill="%s"/><text x="%s" y="%s" font-size="10.5" font-weight="800" fill="%s" text-anchor="middle" font-family="Nunito">%s</text>'
                % (f(mx - 32), f(y1 + 8), C["tipbg"], f(mx), f(y1 + 20), C["tipink"], tag))
    return out


def unit_box(x0, y0, x1, y1):
    a, b = px(x0, y0)
    c, d = px(x1, y1)
    return a, b, c, d


def new_ring(x, y, w, h, label=None, lx=None, ly=None, rx=12):
    out = '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="none" stroke="%s" stroke-width="2.5" stroke-dasharray="7 5"/>' % (f(x), f(y), f(w), f(h), rx, C["new"])
    if label:
        lx = x if lx is None else lx
        ly = y - 22 if ly is None else ly
        wdt = 8 + 6.4 * len(label)
        out += ('<rect x="%s" y="%s" width="%s" height="18" rx="8" fill="%s"/><text x="%s" y="%s" font-size="11" font-weight="900" fill="%s" font-family="Nunito">%s</text>'
                % (f(lx), f(ly), f(wdt), C["new"], f(lx + 6), f(ly + 13), C["tipink"], label))
    return out


# --- The right-hand column ---------------------------------------------------------------

SWATCHES = ["#FFFFFF", "#FFF1E2", "#FBEFE6", "#E5DDD3", "#FFD9B0", "#FFD45C", "#F6C28F", "#F59A3C",
            "#E0823F", "#F7A9A2", "#F29C9C", "#A8D8A0", "#7DBE6A", "#A87B5A", "#6A4532", "#2E2530"]


def swatches(ring=None, cols=8):
    return "".join('<span class="sw%s" style="background:%s"></span>%s' % (" ring" if c == ring else "", c, "<br>" if i == cols - 1 else "")
                   for i, c in enumerate(SWATCHES))


def in_critter(cols, ring=None):
    return "".join('<span class="sw%s" style="background:%s"></span>' % (" ring" if c == ring else "", c) for c in cols)


CAT_COLS = [FUR, STRIPE, "#3A2A22", "#F7A9A2", BELLY, "#F59C9C"]


def colour_panel(target, ring=None, cols=CAT_COLS, cols_ring=None, square=True, after="", flags=(True, False), lede=None):
    out = ('<div style="display:flex;justify-content:space-between;align-items:baseline"><span class="h2">Colour</span>'
           '<span class="note" style="color:%s">%s</span></div>' % (C["ink3"], target))
    if lede:
        out += lede
    out += '<div class="h3">From the critters</div><div>%s</div>' % swatches(ring)
    out += '<div class="h3" style="margin-top:4px">In this critter</div><div>%s</div>' % in_critter(cols, cols_ring)
    out += after
    if square:
        out += '<div class="sq" style="margin-top:6px"></div><div class="hue"></div>'
    if flags:
        out += ('<div style="display:flex;gap:6px;margin-top:9px">'
                '<div class="opt"><div>Outline<small>Brown edge</small></div><span class="tog%s"></span></div>'
                '<div class="opt"><div>Marking<small>Stays inside</small></div><span class="tog%s"></span></div></div>') % (
            " on" if flags[0] else "", " on" if flags[1] else "")
    return out


def whole_critter(blush_on=True, extra="", blush_html=None):
    bl = blush_html if blush_html is not None else '<span class="note" style="color:%s;font-weight:800">Blush</span> <span class="tog%s"></span>' % (C["ink2"], " on" if blush_on else "")
    return ('<div style="height:2px;background:%s;margin:12px 0 10px"></div>'
            '<div style="display:flex;align-items:center;gap:8px"><span class="h2" style="font-size:15px">The whole critter</span><span style="margin-left:auto;display:flex;align-items:center;gap:7px">%s</span></div>%s'
            '<div class="eyes"><div class="on"><i></i>Big</div><div><i></i>Round</div><div><i></i>Dot</div><div><i></i>Lash</div></div>') % (C["div"], bl, extra)


def preview(recolour=None, blush="auto", groups=None, head_extra=""):
    art = critter(recolour, blush=blush, groups=groups, head_extra=head_extra)
    return ('<div class="ab" style="left:868px;top:%dpx;width:262px">'
            '<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px"><span class="h2">How it moves</span>'
            '<span class="seg"><span class="on">Walk</span><span>Sit</span><span>Nap</span></span></div>'
            '<div class="prev"><svg width="262" height="118" viewBox="-160 40 620 260" preserveAspectRatio="xMinYMax meet">'
            '<g transform="translate(-130 0)">%s</g></svg></div>'
            '<div class="mv"><span class="btn">Blink</span><span class="btn">Look around</span><span class="btn">Swish tail</span></div></div>') % (H - 236, art)


def right(content, with_preview=True, **pv):
    return '<div class="ab right">%s</div>%s' % (content, preview(**pv) if with_preview else "")


def window(*parts, stamp="MOCK-UP &middot; NOT BUILT"):
    return '<div class="win">%s<div class="stamp">%s</div></div>' % ("".join(parts), stamp)


# --- Boards ---------------------------------------------------------------------------------

def board(n, title, lede, body, notes, kind="option"):
    k = '<span class="k today">TODAY</span>' if kind == "today" else '<span class="k">MOCK-UP</span>'
    return ('<!DOCTYPE html><html><head><meta charset="utf-8"><style>%s%s</style></head><body>'
            '<div class="hd"><span class="n">%d</span><span class="t">%s</span>%s</div><div class="lede">%s</div>%s'
            '<div class="notes">%s</div></body></html>') % (font_css(), CSS, n, title, k, lede, body, "".join("<div>%s</div>" % x for x in notes))


def review_shot(name):
    return '<div class="shot"><img src="%s"></div>' % (REVIEW / name).as_uri()


KEY = '<span class="key"></span>'


# --- 1: the starter looks washed out ---------------------------------------------------------

EVERY = ["tail", "leg-back-far", "leg-front-far", "leg-back", "leg-front", "ear-r", "ear-l", "head", "eyes", "nose"]


def p1():
    return board(1, "Today: the starter opens washed out", "The round cat just after it is picked. Only the Body is at full strength; "
                 "the head, ears, legs and tail are ghosts, and the body shows through the head.",
                 review_shot("08-starter-opens.png"),
                 ["Review picture 8, taken on the test VM in 3.4 (light theme). The Studio is the same on <b>main</b> today.",
                  "The only places the cat is ever whole are the small preview and Pins mode."], "today")


def p2():
    fade = {p: .8 for p in EVERY}
    bx = unit_box(85 - 3, 161 - 3, 235 + 3, 239 + 3)
    body = window(topbar(), layers(sel=["Body"]), rail(), canvas_bar("Body", "nothing picked"),
                  canvas(critter(fade=fade), '<path d="" />'),
                  right(colour_panel("pick a shape to colour it", square=False, flags=None,
                                     lede='<div class="note" style="margin-top:8px">Click a shape on the canvas, then pick its colour here.</div>') + whole_critter()))
    return board(2, "Option 1A: fade the other parts much less", "The same moment, with the parts that aren't picked at 80% "
                 "instead of a third. One number changes in the code.", body,
                 ["<b>What the player sees:</b> a cat that is nearly whole. Which part is picked is told by the Layers row only, "
                  "and by a faint difference that is easy to miss.",
                  "<b>Cost:</b> tiny. <b>Risk:</b> the picture still looks a little grey, and a new shape still lands in a part the player can't see "
                  "is picked."])


def p3():
    # Body picked: everything at full strength; the body gets a soft purple edge on the canvas.
    x0, y0, x1, y1 = unit_box(85 - 7, 161 - 7, 235 + 7, 239 + 7)
    cx, cy = px(160, 200)
    edge = ('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="none" stroke="%s" stroke-width="7" opacity=".35"/>'
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="none" stroke="%s" stroke-width="2"/>') % (
        f(cx), f(cy), f((75 + 9) * S), f((39 + 9) * S), C["acc"], f(cx), f(cy), f((75 + 9) * S), f((39 + 9) * S), C["acc"])
    tag = ('<rect x="%s" y="%s" width="44" height="19" rx="9" fill="%s"/><text x="%s" y="%s" font-size="11" font-weight="900" fill="%s" font-family="Nunito" text-anchor="middle">Body</text>'
           % (f(cx + 60), f(cy + 50), C["btn"], f(cx + 82), f(cy + 63.5), "#fff"))
    sw = ['<span class="btn">&#8681; Snap</span>', '<span class="btn new" style="background:%s">%s Fade other parts <span class="tog" style="transform:scale(.8);margin:-4px -4px"></span></span>' % (C["raised"], ic("eye-o", 14))]
    ring = new_ring(cx - 84 * S - 10, cy - 48 * S - 10, 168 * S + 20, 96 * S + 20, "picked: a purple edge, not a fade", cx - 84 * S - 10, px(0, 262)[1] + 6, rx=60)
    body = window(topbar(), layers(sel=["Body"]), rail(), canvas_bar("Body", "nothing picked", sw),
                  canvas(critter(), edge + tag + ring),
                  right(colour_panel("pick a shape to colour it", square=False, flags=None,
                                     lede='<div class="note" style="margin-top:8px">Click a shape on the canvas, then pick its colour here.</div>') + whole_critter()))
    return board(3, "Option 1B: always whole, the picked part edged in purple", "Everything at full strength, all the time. The picked part "
                 "has a soft purple edge and a small name tag on the canvas, as well as its row in Layers. <i>Other layers</i> becomes "
                 "<i>Fade other parts</i>, off to begin with.", body,
                 [KEY + "<b>Changed:</b> the purple edge and tag, and the switch above the canvas.",
                  "<b>Cost:</b> small to medium: an edge drawn round a part, and the switch renamed. "
                  "<b>Risk:</b> on a blank start, drawing a part in place over the others is a little harder; the switch is there for that."])


# --- 2: recolouring ------------------------------------------------------------------------

def p4():
    return board(4, "Today: one swatch click, one shape", "The head oval was picked and a green swatch clicked: the head went green and "
                 "nothing else did. The cat's fur colour is on seven shapes in seven parts, so a grey cat is about fourteen clicks.",
                 review_shot("11-one-shape-recoloured.png"),
                 ["Review picture 11 (light theme, 3.4).",
                  "For a player who only uses starters, recolouring is likely the first thing they try."], "today")


FUR_SHAPES = [("walk-body", 0), ("head", 0), ("ear-l", 0), ("ear-r", 0), ("leg-front", 0), ("leg-back", 0)]


def shape_outline_px(part, i, colour, dash="5 4", width=2):
    s = CAT["layers"][part][i]
    if s["t"] == "ellipse":
        cx, cy = px(s["x"], s["y"])
        return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="none" stroke="%s" stroke-width="%s" stroke-dasharray="%s"/>' % (
            f(cx), f(cy), f((s["w"] / 2 + 7) * S), f((s["h"] / 2 + 7) * S), colour, width, dash)
    x0, y0 = px(s["x"] - s["w"] / 2 - 7, s["y"] - s["h"] / 2 - 7)
    return '<rect x="%s" y="%s" width="%s" height="%s" rx="8" fill="none" stroke="%s" stroke-width="%s" stroke-dasharray="%s"/>' % (
        f(x0), f(y0), f((s["w"] + 14) * S), f((s["h"] + 14) * S), colour, width, dash)


def tail_outline(colour):
    # A soft band along the tail (a line has no box to dash round).
    pts = CAT["layers"]["tail"][0]["pts"]
    return '<g transform="translate(%s %s) scale(%s)"><path d="%s" fill="none" stroke="%s" stroke-width="26" stroke-linecap="round" opacity=".22"/></g>' % (
            f(OX), f(OY), f(S), curve(pts), colour)


def p5():
    # Head oval picked, grey clicked: the head is grey, and the offer appears under the swatches.
    L = cat_layers()
    # Only the head oval goes grey: draw the cat, then the grey head on top (same layer markup with the head recoloured).
    head = [dict(s) for s in L["head"]]
    head[0]["fill"] = GREY[FUR]
    art_head = critter_custom_head(head)
    hx0, hy0, hx1, hy1 = unit_box(41, 97, 159, 199)
    ov = handles(hx0, hy0, hx1, hy1, tag="118 x 102")
    for part, i in FUR_SHAPES[2:]:
        ov += shape_outline_px(part, i, C["new"])
    ov += shape_outline_px("walk-body", 0, C["new"]) + tail_outline(C["new"])
    offer = ('<div class="bar new" style="margin-top:9px">6 more shapes are the old orange.<br>'
             '<span class="btn">Change all 7 to grey</span></div>')
    body = window(topbar(), layers(sel=["Head"]), rail(), canvas_bar("Head", "oval, 1 of 5"),
                  canvas(art_head, ov),
                  right(colour_panel("for the head oval", ring=GREY[FUR], cols=[GREY[FUR]] + CAT_COLS, after=offer, square=False)))
    return board(5, "Option 2A: offer to change the rest", "The head was picked and a grey picked for it. Because six other shapes "
                 "had the same orange, a button appears under the swatches: <i>Change all 7 to grey</i>. One more click, and one undo "
                 "step. The shapes it would change are marked on the canvas while it shows.", body,
                 [KEY + "<b>Changed:</b> the offer under the swatches, and the dashed marks on the shapes it would change.",
                  "<b>Cost:</b> small. <b>Risk:</b> the player has to recolour one shape first to find it; the offer goes away at the next click."])


def critter_custom_head(head_shapes, **kw):
    # The cat with its head layer swapped (for a one-shape recolour).
    global CAT
    keep = CAT
    CAT = dict(CAT, layers=dict(CAT["layers"], head=head_shapes))
    try:
        return critter(**kw)
    finally:
        CAT = keep


def p6():
    rec = dict(GREY)
    chips = ('<div class="h3" style="margin-top:10px">This critter&#8217;s colours <span style="color:%s;font-weight:700">&middot; shapes using each</span></div>'
             '<div style="display:flex;flex-wrap:wrap">%s</div>') % (C["ink3"], "".join(
        '<span class="big%s"><i style="background:%s"></i>%s</span>' % (" ring" if c == GREY[FUR] else "", c, n) for c, n in
        [(GREY[FUR], "7"), (BELLY, "2"), (GREY[STRIPE], "3"), ("#F7A9A2", "2"), ("#F59C9C", "1"), ("#3A2A22", "2")]))
    lede = '<div class="new" style="padding:2px 4px 6px;margin-top:12px">%s</div>' % chips
    ov = ""
    for part, i in FUR_SHAPES:
        ov += shape_outline_px(part, i, C["acc"], "3 4", 1.6)
    ov += tail_outline(C["acc"])
    panel = ('<div style="display:flex;justify-content:space-between;align-items:baseline"><span class="h2">Colour</span>'
             '<span class="note" style="color:%s">nothing picked</span></div>%s'
             '<div class="h3" style="margin-top:12px">Change the 7 grey shapes to</div><div>%s</div>'
             '<div class="sq" style="margin-top:6px;height:64px;background:linear-gradient(to top,#000,transparent),linear-gradient(to right,#fff,#7B6FA8)"></div><div class="hue"></div>') % (
        C["ink3"], lede, swatches(GREY[FUR]))
    body = window(topbar(), layers(), rail(), canvas_bar("Head", "nothing picked"), canvas(critter(rec), ov),
                  right(panel, recolour=rec))
    return board(6, "Option 2B: the critter's own colours, changed in one go", "Nothing needs picking first. The top of the colour "
                 "panel lists the critter's colours, each with how many shapes use it. Click one and every shape in that colour is "
                 "lit on the canvas; pick a new colour and they all change. The grey cat here is three clicks: fur, grey, stripes.", body,
                 [KEY + "<b>Changed:</b> <i>In this critter</i> moves to the top, grows, and says how many shapes each colour is on. "
                  "It shows even with nothing picked, which is how a starter opens.",
                  "<b>Cost:</b> medium. <b>Risk:</b> two parts that share a colour by chance change together; picking one shape and a "
                  "swatch still changes just that shape."])


# --- 4: a part as one thing --------------------------------------------------------------------

def p7():
    return board(7, "Today: a whole part picked has no handles", "All five head shapes picked (the head, three stripes and the "
                 "muzzle): a dashed box and no handles. They can be moved, but not resized or turned together. And the eyes, ears "
                 "and nose are parts of their own, so they are not in the box at all.", review_shot("12-whole-part-picked.png"),
                 ["Review picture 12 (light theme, 3.4).",
                  "Picking all five takes Ctrl+A, which is only on the shortcut sheet, or dragging a box round them."], "today")


def p8():
    k = 1.25
    groups = [(["head"], scale_about(100, 148, k))]
    hx0, hy0, hx1, hy1 = unit_box(100 - 59 * k, 148 - 51 * k, 100 + 59 * k, 148 + 51 * k)
    ov = handles(hx0, hy0, hx1, hy1, tag="148 x 128")
    ov += new_ring(hx0 - 12, hy0 - 40, hx1 - hx0 + 24, hy1 - hy0 + 76, "handles on several shapes")
    pointer = (hx1 + 2, hy1 + 2)
    body = window(topbar(), layers(sel=["Head"], newrows={"Head"}), rail(), canvas_bar("Head", "all 5 shapes"),
                  canvas(critter(groups=groups), ov, pointer),
                  right(colour_panel("for the 5 head shapes", cols_ring=None, square=True, flags=(True, False)) , groups=groups))
    return board(8, "Option 4A: click a part's row, pull a corner", "Clicking <i>Head</i> in Layers picks all five head shapes, and "
                 "several picked shapes get the same handles as one. Here a corner has been pulled: the head is bigger. The eyes, ears "
                 "and nose are parts of their own, so they stay where they were.", body,
                 [KEY + "<b>Changed:</b> handles on a group of shapes, and a click on a row picks the whole part.",
                  "<b>Cost:</b> small to medium. <b>Risk:</b> &#8220;make the head bigger&#8221; still means four parts, one at a time: the "
                  "player sees the ears sink into the head and has to fix them by hand."])


HEAD_PIECE = ["head", "eyes", "nose", "ear-l", "ear-r"]


def p9():
    k = 1.25
    ax, ay = 100, 199
    groups = [(HEAD_PIECE, scale_about(ax, ay, k))]
    bx0, by0, bx1, by1 = 41, 79, 159, 199
    sx = lambda x: ax + (x - ax) * k
    sy = lambda y: ay + (y - ay) * k
    hx0, hy0, hx1, hy1 = unit_box(sx(bx0), sy(by0), sx(bx1), sy(by1))
    ov = handles(hx0, hy0, hx1, hy1, tag="whole head")
    pointer = (hx1 + 2, hy0 + 2)
    sw = ['<span class="seg new" style="padding:3px"><span class="on">Whole pieces</span><span>One shape</span></span>',
          '<span class="btn">&#8681; Snap</span>']
    lay = layers(sel=["Head", "Eyes", "Ear", "Far ear", "Nose"])
    body = window(topbar(), lay, rail(), canvas_bar("Head", "5 parts, 12 shapes", sw),
                  canvas(critter(groups=groups), ov, pointer),
                  right(colour_panel("for the whole head", square=True), groups=groups))
    return board(9, "Option 4B: head, body, legs and tail as whole pieces", "A starter opens on <i>Whole pieces</i>. One click on the "
                 "head picks the whole head as the player sees it: the head, eyes, nose and both ears, all lit in Layers. Pull a corner and "
                 "it all grows together; the neck stays on the body. Double-click goes in to one shape, as in Canva or PowerPoint groups.", body,
                 [KEY + "<b>Changed:</b> the <i>Whole pieces / One shape</i> switch. Pieces: head, body, legs, tail. This is the tester&#8217;s "
                  "&#8220;body, head, legs, tail&#8221; idea, on top of today&#8217;s parts.",
                  "<b>Cost:</b> the largest here. <b>Risk:</b> the joints (pins) must follow when a piece grows; and two ways of picking "
                  "is one more thing to understand, which the switch has to make plain."])


# --- The blush -------------------------------------------------------------------------------

EYES = CAT["layers"]["eyes"]
CHEEKS = [(s["x"], s["y"] + s["h"] * .75, s["w"] * .55, s["w"] * .3) for s in EYES]     # cx, cy, rx, ry, frame units


def cheek_box(i, k=1.0, dx=0, dy=0):
    x, y, rx, ry = CHEEKS[i]
    return unit_box(x + dx - rx * k, y + dy - ry * k, x + dx + rx * k, y + dy + ry * k)


def p10():
    hx0, hy0, hx1, hy1 = unit_box(41, 97, 159, 199)
    cx, cy = px(CHEEKS[0][0], CHEEKS[0][1])
    ov = handles(hx0, hy0, hx1, hy1, tag="118 x 102")
    wc = '<div style="outline:2.5px dashed %s;outline-offset:4px;border-radius:12px">%s</div>' % (C["new"], whole_critter())
    body = window(topbar(), layers(sel=["Head"]), rail(), canvas_bar("Head", "oval, 1 of 5"),
                  canvas(critter(), ov, (cx - 2, cy - 2)),
                  right(colour_panel("for the head oval", ring=FUR, cols_ring=FUR, square=False) + wc),
                  stamp="DRAWN, NOT A SCREENSHOT")
    return board(10, "Today: the blush is one switch for the whole critter", "Blush is a switch under <i>The whole critter</i>. When it is "
                 "on, the game draws a rosy mark under each eye by itself. Clicking a cheek picks the head oval under it: the cheeks "
                 "can't be picked, moved, resized or taken off one side.", body,
                 ["Drawn in the dark theme from the code on <b>main</b>; the review has no picture of this. "
                  "The pointer is on the left cheek; the click picked the head.",
                  "A saved critter keeps only <i>blush: on or off</i>. The marks are worked out from where the eyes are each time it is drawn."],
                 "today")


def p11():
    # A Blush tool on the rail; the cheeks are blush shapes in the head part. The right one deleted, the left one moved and made bigger.
    k, dx, dy = 1.5, -5, 9
    x, y, rx, ry = CHEEKS[0]
    marks = cheek(x + dx, y + dy, rx * k, ry * k)
    art = critter(blush="", head_extra=marks)
    bx0, by0, bx1, by1 = cheek_box(0, k, dx, dy)
    ov = handles(bx0 - 3, by0 - 3, bx1 + 3, by1 + 3, size=7, tag="30 x 16")
    panel = (colour_panel("for the blush", ring=BLUSH, cols=CAT_COLS + [BLUSH], cols_ring=BLUSH, square=False, flags=None) +
             '<div class="opt" style="margin-top:9px"><div>See-through<small>How strong the blush is</small></div></div><div class="slider"><i style="width:70%%"></i><b style="left:66%%"></b></div>' +
             whole_critter(blush_html=""))
    body = window(topbar(), layers(sel=["Head"], counts={"Head": 6}), rail("move", "blush"), canvas_bar("Head", "blush, 6 of 6"),
                  canvas(art, ov),
                  right(panel, blush="", head_extra=marks))
    return board(11, "Blush option A: a Blush shape on the tool rail", "Blush becomes a shape of its own, on the rail under Eye, placed the "
                 "same way: pick it, click a cheek. A starter's two cheeks are already Blush shapes, so a click on a cheek picks it. Here "
                 "the right cheek has been deleted and the left one moved and made bigger. The Blush switch goes.", body,
                 [KEY + "<b>Changed:</b> a Blush tool on the rail (key U), a <i>See-through</i> slider for it, and no Blush switch.",
                  "<b>Saved file:</b> changes. Blush is a new kind of shape, so a critter saved this way loses its blush if it is shared "
                  "with someone on an older version. Critters already saved open and look the same (their switch turns into two Blush shapes)."])


MIXED = "#F3A798"   # the blush at 70% over the cat's fur, as one solid colour


def p12():
    k, dx, dy = 1.5, -5, 9
    x, y, rx, ry = CHEEKS[0]
    marks = cheek(x + dx, y + dy, rx * k, ry * k, MIXED, 1)
    art = critter(blush="", head_extra=marks)
    bx0, by0, bx1, by1 = cheek_box(0, k, dx, dy)
    ov = handles(bx0 - 3, by0 - 3, bx1 + 3, by1 + 3, size=7, tag="30 x 16")
    add = ('<span class="btn new" style="background:%s">+ Add cheeks</span>' % C["raised"])
    panel = (colour_panel("for the head oval", ring=MIXED, cols=CAT_COLS + [MIXED], cols_ring=MIXED, square=False, flags=(False, True)) +
             whole_critter(blush_html=add, extra='<div class="note" style="margin-top:6px;color:%s">Cheeks are ovals on the head. <i>Add cheeks</i> puts a pair under the eyes.</div>' % C["ink3"]))
    body = window(topbar(), layers(sel=["Head"], counts={"Head": 6}), rail(), canvas_bar("Head", "oval, 6 of 6"),
                  canvas(art, ov),
                  right(panel, blush="", head_extra=marks))
    return board(12, "Blush option B: the cheeks are ordinary shapes", "A starter's cheeks are two pink ovals on the head, set to "
                 "<i>Marking</i> so they stay inside it. They are picked, moved, resized and deleted like any shape: no new tool and nothing new "
                 "to learn. The switch becomes <i>Add cheeks</i>, which puts a fresh pair under the eyes. Here the right cheek is gone and the "
                 "left one moved and made bigger.", body,
                 [KEY + "<b>Changed:</b> the cheeks can be clicked; the Blush switch becomes the <i>Add cheeks</i> button.",
                  "<b>Saved file:</b> nothing new in it; it holds two ovals where it held <i>blush: on</i>, so older versions read it. "
                  "Critters already saved open and look the same, or as near as makes no odds (the see-through pink becomes a solid one)."])


def p13():
    art = critter(blush=(0,))
    seg = ('<div class="new" style="margin-top:10px;padding:2px 2px 4px">'
           '<div class="h3" style="margin-top:0">Blush</div><span class="seg" style="display:flex"><span>Off</span><span class="on">Left</span><span>Right</span><span>Both</span></span>'
           '<div class="h3">Size</div><div class="slider"><i></i><b></b></div>'
           '<div class="h3">Higher or lower</div><div class="slider"><i style="width:40%%"></i><b style="left:37%%"></b></div></div>')
    panel = ('<div style="display:flex;justify-content:space-between;align-items:baseline"><span class="h2">Colour</span>'
             '<span class="note" style="color:%s">pick a shape to colour it</span></div>'
             '<div class="note" style="margin-top:8px">Click a shape on the canvas, then pick its colour here.</div>' % C["ink3"]) + \
        whole_critter(blush_html="", extra=seg)
    body = window(topbar(), layers(), rail(), canvas_bar("Body", "nothing picked"), canvas(art, ""),
                  right(panel, blush=(0,)))
    return board(13, "Blush option C: keep it automatic, with choices", "The game still draws the blush from where the eyes are, but "
                 "<i>The whole critter</i> gets choices: Off, Left, Right or Both, a size, and higher or lower. Here it is on the left only.", body,
                 [KEY + "<b>Changed:</b> the Blush switch becomes a row of four choices and two sliders.",
                  "<b>Saved file:</b> changes a little (which side, the size, the height). Critters already saved open and look the same. "
                  "It does not let a cheek be dragged: clicking a cheek still picks the head."])


BOARDS = [("01-today-washed-out", p1), ("02-fade-less", p2), ("03-always-whole", p3),
          ("04-today-one-shape-recoloured", p4), ("05-change-all-offer", p5), ("06-critter-colours", p6),
          ("07-today-part-no-handles", p7), ("08-part-handles", p8), ("09-whole-pieces", p9),
          ("10-today-blush", p10), ("11-blush-tool", p11), ("12-blush-ovals", p12), ("13-blush-choices", p13)]
BOARD_W, BOARD_H = 1222, 1060


def render(tmp, name, html):
    page = pathlib.Path(tmp) / (name + ".html")
    page.write_text(html, encoding="utf-8")
    png = ROOT / (name + ".png")
    png.unlink(missing_ok=True)
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--user-data-dir=%s" % (pathlib.Path(tmp) / ("profile-" + name)), "--allow-file-access-from-files",
                    "--window-size=%d,%d" % (BOARD_W, BOARD_H), "--screenshot=%s" % png, page.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(120):
        if png.exists() and png.stat().st_size > 0:
            break
        time.sleep(0.25)
    else:
        sys.exit("no picture for " + name)
    # Cut the page's empty foot off.
    im = Image.open(png).convert("RGB")
    bg = im.getpixel((5, im.height - 5))
    y = im.height - 1
    while y > 900 and all(im.getpixel((x, y)) == bg for x in range(0, im.width, 7)):
        y -= 1
    im.crop((0, 0, im.width, min(im.height, y + 30))).save(png)
    return png


def sheet(pngs):
    # Every picture on one sheet, three across, numbered.
    tw = 600
    thumbs = []
    for p in pngs:
        im = Image.open(p).convert("RGB")
        thumbs.append(im.resize((tw, round(im.height * tw / im.width)), Image.LANCZOS))
    th = max(t.height for t in thumbs)
    pad, cols = 24, 3
    rows = (len(thumbs) + cols - 1) // cols
    head = 90
    out = Image.new("RGB", (pad + cols * (tw + pad), head + rows * (th + pad) + pad), (18, 12, 30))
    d = ImageDraw.Draw(out)
    big = ImageFont.truetype(str(FONTS / "Fredoka.ttf"), 40)
    d.text((pad, 26), "Studio starter set: every picture", fill=(246, 241, 255), font=big)
    for i, t in enumerate(thumbs):
        x = pad + (i % cols) * (tw + pad)
        y = head + (i // cols) * (th + pad)
        out.paste(t, (x, y))
    path = ROOT / "00-all-pictures.png"
    out.save(path)
    return path


def main():
    if not pathlib.Path(EDGE).exists():
        sys.exit(__doc__)
    pngs = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for name, fn in BOARDS:
            pngs.append(render(tmp, name, fn()))
            print(name)
    print(sheet(pngs))


if __name__ == "__main__":
    main()
