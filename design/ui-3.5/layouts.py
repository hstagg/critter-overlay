"""The candidate layouts for the 3.5.0 UI update, as numbered pictures.

Each picture is a board of windows. A window is one of today's screenshots
(the settings tour's pictures of 3.4.0, 1034 x 714) with the parts that would
change drawn over it in HTML, in today's colours and fonts. They are layout
sketches: where things live, not the final look (that is step 3).

    python design/ui-3.5/layouts.py TOUR_DIR [EDGE_EXE]

TOUR_DIR holds the settings tour's PNGs (home-0.png, critters-1.png, ...):
`godot --path godot -- --settings-tour=DIR` at tag v3.4.0, on the test VM.
The boards are written to design/ui-3.5/layouts/ as PNG. Each is an HTML page
drawn by Microsoft Edge, headless; the page holds the full path of TOUR_DIR,
so it is made in a temporary folder and not kept.
"""
import pathlib, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "layouts"
FONTS = ROOT.parent.parent / "godot" / "fonts"
TOUR = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
EDGE = sys.argv[2] if len(sys.argv) > 2 else r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

W, H, SIDE = 1034, 714, 228          # a tour picture, and its sidebar's width


def shot(name):
    return (TOUR / name).as_uri()


CSS = """
@font-face{font-family:Fredoka;src:url(%(fredoka)s)}
@font-face{font-family:Nunito;src:url(%(nunito)s)}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#F4EFE8;font-family:Nunito,sans-serif;color:#251A35;padding:36px 44px 44px}
h1{font-family:Fredoka;font-weight:600;font-size:44px;color:#3A2A22;display:flex;align-items:center;gap:18px}
h1 .n{background:#4A3466;color:#fff;border-radius:16px;min-width:64px;height:64px;display:inline-flex;align-items:center;justify-content:center;font-size:36px;padding:0 14px}
.lede{font-size:21px;font-weight:600;color:#5D5173;margin:10px 0 26px;max-width:1500px;line-height:1.45}
.row{display:flex;gap:34px;align-items:flex-start;flex-wrap:nowrap}
.col{display:flex;flex-direction:column;gap:12px}
.cap{font-family:Fredoka;font-weight:600;font-size:26px;color:#3A2A22}
.cap small{font-family:Nunito;font-weight:700;font-size:17px;color:#6A5F83;margin-left:10px}
.note{font-size:18px;font-weight:600;color:#3D3152;line-height:1.5;max-width:720px}
.note li{margin:0 0 6px 22px}
.note b{font-weight:900;color:#251A35}
.zoom{zoom:.68}
.win{position:relative;width:1034px;height:714px;border-radius:14px;overflow:hidden;background:#F7F3FC;box-shadow:0 14px 34px rgba(74,52,102,.28);flex:none}
.ab{position:absolute}
.side{position:absolute;left:0;top:0;width:228px;height:714px;background:#EDE5F8}
.card{background:#fff;border:1.5px solid #E4DAF2;border-radius:18px}
.status{position:absolute;left:14px;top:80px;width:200px;padding:11px 12px 10px;border-radius:16px;background:#fff;border:1.5px solid #E4DAF2;font-size:12px;font-weight:700;color:#5D5173}
.status .l1{display:flex;align-items:center;gap:7px;font-size:14px;font-weight:800;color:#251A35}
.status .dot{width:9px;height:9px;border-radius:9px;background:#4FB286}
.status .r{margin-left:auto;font-size:12px;font-weight:700;color:#251A35}
.status .bar{height:7px;border-radius:7px;background:#ECE3F7;margin:8px 0 7px;overflow:hidden}
.status .bar i{display:block;height:100%%;width:3%%;background:#A07EEA;border-radius:7px}
.status .sub{color:#6A5F83;font-weight:600}
.status .berries{display:flex;align-items:center;gap:6px;border-top:1.5px solid #F1EBF9;margin-top:9px;padding-top:8px;font-size:13.5px;font-weight:800;color:#251A35}
.berry{width:13px;height:13px;border-radius:13px;background:#E2475B;box-shadow:inset -2px -2px 0 rgba(0,0,0,.12);position:relative;flex:none}
.berry:after{content:"";position:absolute;left:4px;top:-3px;width:6px;height:4px;border-radius:4px 4px 0 0;background:#4FB286}
.nav{position:absolute;left:14px;width:200px}
.nav .it{display:flex;align-items:center;gap:13px;height:37px;margin-bottom:4px;padding:0 13px;border-radius:14px;font-size:15px;font-weight:800;color:#5D5173}
.nav.tight .it{height:34px;margin-bottom:3px}
.nav .it.sel{background:#fff;color:#251A35;outline:2px solid #4A3466;box-shadow:0 3px 0 #4A3466}
.nav .it svg{width:17px;height:17px;flex:none;stroke:currentColor;fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.nav .hd{font-size:10.5px;font-weight:900;letter-spacing:.09em;color:#6B3FC0;padding:9px 13px 5px}
.chip{margin-left:auto;font-size:11px;font-weight:900;border-radius:9px;padding:2px 7px}
.chip.gold{background:#FFF2CC;color:#8C5A00}
.chip.new{background:#DDF3E8;color:#22795A}
.chip.plain{background:#fff;color:#251A35;border:1px solid #E4DAF2}
.chip.dot{background:#7C4DD6;color:#fff}
.page{position:absolute;left:228px;top:0;width:806px;height:714px;background:#F7F3FC}
.title{position:absolute;left:38px;top:42px;font-family:Fredoka;font-weight:600;font-size:31px;color:#251A35}
.subtitle{position:absolute;left:38px;top:89px;font-size:15px;font-weight:600;color:#5D5173}
.back{position:absolute;left:38px;top:50px;font-size:14px;font-weight:800;color:#251A35;background:#fff;border:1.5px solid #D5C8E8;border-radius:12px;padding:6px 14px;box-shadow:0 2px 0 #D5C8E8}
.seg{position:absolute;display:inline-flex;background:#ECE3F7;border-radius:14px;padding:4px;gap:2px}
.seg span{padding:7px 15px;font-size:13px;font-weight:800;color:#5D5173;border-radius:11px;white-space:nowrap}
.seg span.sel{background:#fff;color:#251A35;outline:2px solid #4A3466;box-shadow:0 2px 0 #4A3466}
.sec{font-size:11px;font-weight:900;letter-spacing:.07em;color:#6B3FC0;margin:0 0 7px 6px}
.sec em{font-style:normal;letter-spacing:0;font-weight:800;color:#22795A;background:#DDF3E8;border-radius:8px;padding:1px 7px;margin-left:8px;font-size:10.5px}
.rowi{display:flex;align-items:center;gap:14px;padding:11px 20px;border-top:1.5px solid #F1EBF9}
.rowi:first-child{border-top:0}
.rowi b{font-size:14.5px;font-weight:800;color:#251A35;display:block}
.rowi span.h{font-size:12.5px;font-weight:600;color:#6A5F83}
.rowi .ctl{margin-left:auto;flex:none}
.btn{display:inline-block;font-size:13px;font-weight:800;border-radius:12px;padding:7px 14px;background:#fff;color:#251A35;border:1.5px solid #D5C8E8;box-shadow:0 2px 0 #D5C8E8;white-space:nowrap}
.btn.p{background:#7C4DD6;color:#fff;border-color:#4B2A8C;box-shadow:0 3px 0 #4B2A8C}
.tog{display:inline-block;width:44px;height:25px;border-radius:25px;background:#A07EEA;outline:2px solid #4A3466;position:relative}
.tog:after{content:"";position:absolute;right:3px;top:3px;width:19px;height:19px;border-radius:19px;background:#fff;outline:2px solid #4A3466}
.lockchip{display:inline-flex;align-items:center;gap:6px;background:#F2EBFD;color:#6B3FC0;border:1.5px solid #DCD0EC;border-radius:10px;padding:3px 10px 3px 8px;font-size:12px;font-weight:900;white-space:nowrap}
.lockchip svg{width:12px;height:12px;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.mark{position:absolute;width:30px;height:30px;border-radius:30px;background:#E2475B;color:#fff;font-weight:900;font-size:17px;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 6px rgba(0,0,0,.3);border:2px solid #fff}
.hi{position:absolute;border:4px solid #E2475B;border-radius:18px;background:rgba(226,71,91,.08)}
table.clicks{border-collapse:collapse;font-size:19px;font-weight:700;background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 8px 22px rgba(74,52,102,.16)}
table.clicks th{font-family:Fredoka;font-weight:600;font-size:21px;background:#4A3466;color:#fff;padding:12px 18px;text-align:center}
table.clicks th:first-child,table.clicks td:first-child{text-align:left}
table.clicks td{padding:10px 18px;border-top:1.5px solid #F1EBF9;text-align:center;color:#3D3152}
table.clicks td.better{color:#22795A;font-weight:900}
table.clicks td.worse{color:#A3283F;font-weight:900}
table.clicks td small{display:block;font-size:14px;font-weight:600;color:#6A5F83}
"""

ICON = {
    "home": '<path d="M2.5 8.5 8.5 3l6 5.5V14.5h-12z"/>',
    "paw": '<circle cx="4.5" cy="6.5" r="1.4"/><circle cx="8.5" cy="4.5" r="1.4"/><circle cx="12.5" cy="6.5" r="1.4"/><ellipse cx="8.5" cy="11.5" rx="3.6" ry="2.8"/>',
    "plus": '<path d="M8.5 3v11M3 8.5h11"/>',
    "mug": '<path d="M3 6h8v5a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3zM11 7.5h1.5a1.8 1.8 0 0 1 0 3.6H11M5.5 2.5v1.5M8 2.5v1.5"/>',
    "leaf": '<path d="M3 14c0-7 4-10.5 11-11 0 7-3.5 11-11 11zM3 14l6-6"/>',
    "sound": '<path d="M2.5 6.5h2.5l3.5-3v10l-3.5-3H2.5zM11 6a3.5 3.5 0 0 1 0 5M13 4a6.5 6.5 0 0 1 0 9"/>',
    "star": '<path d="m8.5 2.5 1.9 3.9 4.3.6-3.1 3 .7 4.3-3.8-2-3.8 2 .7-4.3-3.1-3 4.3-.6z"/>',
    "heart": '<path d="M8.5 14S2.5 10.3 2.5 6.4A3.2 3.2 0 0 1 8.5 5a3.2 3.2 0 0 1 6 1.4c0 3.9-6 7.6-6 7.6z"/>',
    "sliders": '<path d="M2.5 5.5h12M2.5 11.5h12"/><circle cx="6" cy="5.5" r="1.7" fill="#EDE5F8"/><circle cx="11" cy="11.5" r="1.7" fill="#EDE5F8"/>',
    "cog": '<circle cx="8.5" cy="8.5" r="2.4"/><path d="M8.5 2v2M8.5 13v2M2 8.5h2M13 8.5h2M3.9 3.9l1.4 1.4M11.7 11.7l1.4 1.4M3.9 13.1l1.4-1.4M11.7 5.3l1.4-1.4"/>',
    "lock": '<rect x="2.5" y="5.5" width="7" height="5" rx="1.2"/><path d="M4 5.5V4a2 2 0 0 1 4 0v1.5"/>',
}


def icon(name):
    return '<svg viewBox="0 0 17 17">%s</svg>' % ICON[name]


def lock_chip(text="Full edition"):
    return '<span class="lockchip"><svg viewBox="0 0 12 12">%s</svg>%s</span>' % (ICON["lock"], text)


def crop(name, sx, sy, w, h, left, top, extra=""):
    return '<div class="ab" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:url(%s) -%dpx -%dpx;%s"></div>' % (
        left, top, w, h, shot(name), sx, sy, extra)


# --- The sidebar --------------------------------------------------------------

TODAY_NAV = [("Home", "home"), ("Critters", "paw"), ("My critters", "plus", "new"), ("Focus", "mug"), ("World", "leaf"),
             ("Sound", "sound"), ("Collection", "star", "gold"), ("Shop", "heart", "berries"), ("System", "sliders")]
NAV_A = [("Home", "home"), ("Collection", "star", "gold"), ("Shop", "heart"), ("Critters", "paw"), ("My critters", "plus", "new"),
         ("SETTINGS",), ("Focus", "mug"), ("World", "leaf"), ("Sound", "sound"), ("System", "sliders")]
NAV_B = [("Home", "home"), ("Collection", "star", "gold"), ("Shop", "heart"), ("Critters", "paw"), ("My critters", "plus", "new")]
NAV_C = [("Home", "home"), ("Collection", "star", "gold"), ("My critters", "plus", "new"), ("Shop", "heart")]
BADGE = {"gold": '<span class="chip gold">2/26</span>', "new": '<span class="chip new">New</span>',
         "berries": '<span class="chip plain">55</span>'}


def nav_items(items, sel):
    out = []
    for it in items:
        if len(it) == 1:
            out.append('<div class="hd">%s</div>' % it[0])
            continue
        out.append('<div class="it%s">%s%s%s</div>' % (" sel" if it[0] == sel else "", icon(it[1]), it[0],
                                                     BADGE[it[2]] if len(it) > 2 else ""))
    return "".join(out)


def sidebar(items, sel, settings_row=False, tight=False):
    """The sidebar drawn new: the status card now carries the berries and the
    next gift; `settings_row` puts one Settings row above the two buttons."""
    s = ['<div class="side">', crop("home-0.png", 0, 0, SIDE, 76, 0, 0), crop("home-0.png", 0, 596, SIDE, 118, 0, 596)]
    s.append('<div class="status"><div class="l1"><span class="dot"></span>Gathering<span class="r">0 min</span></div>'
             '<div style="margin-top:4px">2 of 8 critters out</div><div class="bar"><i></i></div>'
             '<div class="sub">Next critter in 20 min</div>'
             '<div class="berries"><span class="berry"></span>55 berries<span class="r sub" style="font-size:11.5px">Gift in 25 min</span></div></div>')
    s.append('<div class="nav%s" style="top:%dpx">%s</div>' % (" tight" if tight else "", 222, nav_items(items, sel)))
    if settings_row:
        s.append('<div class="nav" style="top:552px">%s</div>' % nav_items([("Settings", "cog")], sel))
    s.append("</div>")
    return "".join(s)


def win(base, *layers):
    bg = "background-image:url(%s)" % shot(base) if base else ""
    return '<div class="win" style="%s">%s</div>' % (bg, "".join(layers))


def page(*inner):
    return '<div class="page">%s%s</div>' % (crop("home-0.png", 915, 0, 119, 40, 687, 0), "".join(inner))


def seg(items, sel, left, top):
    return '<div class="seg" style="left:%dpx;top:%dpx">%s</div>' % (
        left, top, "".join('<span class="%s">%s</span>' % ("sel" if i == sel else "", i) for i in items))


def mark(n, x, y):
    return '<div class="mark" style="left:%dpx;top:%dpx">%s</div>' % (x, y, n)


def section(title, rows, tag=""):
    body = "".join('<div class="rowi"><div><b>%s</b><span class="h">%s</span></div><div class="ctl">%s</div></div>' % r for r in rows)
    return '<div style="margin-bottom:14px"><div class="sec">%s%s</div><div class="card">%s</div></div>' % (
        title, "<em>%s</em>" % tag if tag else "", body)


SETTINGS_TABS = ["Desk", "World", "Sound", "App", "Edition and codes"]


def settings_desk(sel_nav, nav, **kw):
    """Settings, on its first tab: today's Focus page under a row of tabs."""
    return win("focus-0.png", sidebar(nav, sel_nav, **kw),
               page('<div class="title">Settings</div>', seg(SETTINGS_TABS, "Desk", 38, 98),
                    crop("focus-0.png", SIDE, 124, 806, 552, 0, 162)))


def settings_edition(sel_nav, nav, **kw):
    """Settings > Edition and codes: the one home for everything that is bought."""
    inner = '<div class="ab" style="left:38px;top:160px;width:722px">%s%s%s</div>' % (
        section("YOUR EDITION", [("Free edition", "The full edition adds every way to make a critter, as many as you like, and each new kind of critter.",
                                  '<span class="btn p">Get the full edition</span>')], "arrives with 3.6.0"),
        '<div class="sec">CODES</div><div style="height:160px"></div>',
        section("PACKS", [("Supporter Pack", "Starry clothes, a moon cradle and a new dye, for looks only.", '<span class="btn">See the pack</span>'),
                          ("Seasonal packs", "Each one gets a row here when it exists.", "")], "room to grow"))
    return win(None, sidebar(nav, sel_nav, **kw),
               page('<div class="title">Settings</div>', seg(SETTINGS_TABS, "Edition and codes", 38, 98), inner,
                    crop("system-1.png", 266, 250, 724, 160, 38, 288)))


# --- The boards -----------------------------------------------------------------

def board(n, title, lede, body, width):
    css = CSS % {"fredoka": (FONTS / "Fredoka.ttf").as_uri(), "nunito": (FONTS / "Nunito.ttf").as_uri()}
    return ('<!doctype html><meta charset="utf-8"><style>%s</style><body style="width:%dpx">'
            '<h1><span class="n">%s</span>%s</h1><p class="lede">%s</p>%s</body>') % (css, width, n, title, lede, body)


def col(cap, small, window, notes):
    return ('<div class="col"><div class="cap">%s<small>%s</small></div><div class="zoom">%s</div>'
            '<ul class="note" style="max-width:%dpx">%s</ul></div>') % (
        cap, small, window, int(W * .68), "".join("<li>%s</li>" % x for x in notes))


def board_four_lists():
    def w(base, x, y, ww, hh):
        return win(base, '<div class="hi" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx"></div>' % (x, y, ww, hh))
    z = '<div class="col"><div class="cap">%s<small>%s</small></div><div style="zoom:.5">%s</div></div>'
    body = '<div class="row">%s%s%s%s</div>' % (
        z % ("Critters", "its settings", w("critters-0.png", 256, 300, 742, 190)),
        z % ("Collection", "its progress", w("collection-0.png", 256, 296, 742, 418)),
        z % ("Shop", "its clothes and treats", w("shop-0.png", 256, 148, 640, 82)),
        z % ("Sound", "its sound, again", w("sound-0.png", 256, 430, 742, 284)))
    return board(4, "Today: one kitten, four pages",
                 "The same ten critters are listed four times, and each list does one job. The Collection's cards, the list a player "
                 "would click first, do nothing when clicked. A homemade critter already has one page with everything on it.", body, 2260)


def board_sidebars():
    def bar(inner):
        return '<div class="win" style="width:228px;background:#EDE5F8">%s</div>' % inner
    today = '<div class="win" style="width:228px;background:url(%s)"></div>' % shot("home-0.png")
    z = '<div class="col" style="width:%dpx"><div class="cap">%s</div><div>%s</div><ul class="note">%s</ul></div>'
    def li(*xs): return "".join("<li>%s</li>" % x for x in xs)
    body = '<div class="row" style="gap:46px">%s%s%s%s</div>' % (
        z % (300, "Today", today, li("Nine pages in one list.", "The daily pages are 7th and 8th.", "Berries are a bare number by Shop.", "No room for a tenth page.")),
        z % (300, "A. Tidy", bar(sidebar(NAV_A, "Home", tight=True)),
             li("The <b>same nine pages</b>, same names.", "Daily pages first, then a <b>Settings</b> group.", "Berries and the next gift in the card.", "Still full: no room to add.")),
        z % (300, "B. Two shelves", bar(sidebar(NAV_B, "Home", settings_row=True)),
             li("The game's pages in the list.", "<b>Focus, World, Sound and System</b> become tabs inside one <b>Settings</b>.", "Room for three or four new pages.")),
        z % (300, "C. One page per critter", bar(sidebar(NAV_C, "Home", settings_row=True)),
             li("B, and <b>Critters joins the Collection</b>: click a critter to open its page.", "Four pages and Settings.", "The most room, and the most change.")))
    return board(5, "The sidebar, four ways",
                 "Today's on the left, then the three candidates. In all three the status card gains the berry count and the next gift, "
                 "which today are a bare number beside Shop and a line in the tray.", body, 1480)


def board_a():
    system = '<div class="ab" style="left:38px;top:124px;width:722px">%s%s%s%s</div>' % (
        section("EDITION AND CODES", [("Paste your code here", "The code box, and from 3.6.0 the edition and Get the full edition.", '<span class="btn p">Redeem</span>')], "moved to the top"),
        section("UPDATES", [("Version 3.5.0", "You are up to date.", '<span class="btn">Check now</span>'),
                            ("Automatic updates", "", '<span class="btn">Download for me</span>')], "moved up"),
        section("STARTUP AND SHORTCUTS", [("Start with Windows", "", '<span class="tog"></span>'), ("Pause or resume", "Ctrl + Shift + P", '<span class="btn">Change</span>')]),
        section("DISPLAY &nbsp;·&nbsp; HELP &nbsp;·&nbsp; RESET AND QUIT &nbsp;·&nbsp; ABOUT", [("As today", "The row that only points at My critters goes.", "")]))
    body = '<div class="row">%s%s%s</div>' % (
        col("A1", "Home, with the new sidebar", win("home-0.png", sidebar(NAV_A, "Home", tight=True), mark(1, 210, 150), mark(2, 210, 258), mark(3, 210, 408)),
            ["<b>1</b> Berries and the next gift, always in view.", "<b>2</b> Collection and Shop move up beside Home.",
             "<b>3</b> A small heading marks where the settings pages begin. Nothing is renamed."]),
        col("A2", "System, put in order", win(None, sidebar(NAV_A, "System", tight=True), page('<div class="title">System</div>', system)),
            ["Codes go to the top, with room for the edition line in 3.6.0.", "Updates move up from ninth place.", "The pointer row to My critters goes."]),
        col("A3", "Shop, with a Mine filter", win("shop-0.png", sidebar(NAV_A, "Shop", tight=True),
            crop("shop-0.png", 588, 286, 400, 10, 588, 244, "background:#F7F3FC"), '<div class="ab" style="left:586px;top:246px;width:404px;height:44px;background:#F7F3FC"></div>',
            seg(["All", "Mine", "Hats", "Neck", "Face", "Showpieces"], "Mine", 586, 248), mark(1, 628, 232)),
            ["<b>1</b> One click shows only what you own, to change an outfit without hunting through 88 tiles.",
             "In every candidate: the Collection's cards open the critter, Sound loses its repeated grid, the tray panel shows the berry count."]))
    return board(6, "Layout A: Tidy",
                 "Today's layout with only the clear faults fixed. Same nine pages, same names, same contents. Players who know the app find everything "
                 "where it was, two rows higher or lower. Its weakness: the list stays full, so there is nowhere to add a page later.", body, 2260)


def board_b():
    body = '<div class="row">%s%s%s</div>' % (
        col("B1", "Home", win("home-0.png", sidebar(NAV_B, "Home", settings_row=True), mark(1, 210, 300), mark(2, 210, 556)),
            ["<b>1</b> The list is the game: what you have and what you do. Room below for three or four more.",
             "<b>2</b> Everything you set once is behind one door."]),
        col("B2", "Settings opens on Desk", settings_desk("Settings", NAV_B, settings_row=True),
            ["Focus, World, Sound and System become four tabs. Each tab is today's page, unchanged.",
             "Desk is first because its sliders (how many, how often) are the settings changed most."]),
        col("B3", "Edition and codes", settings_edition("Settings", NAV_B, settings_row=True),
            ["One home for everything that is bought: the edition, the code box, the packs.",
             "Every lock's <b>Get the full edition</b> button and the Shop's <b>Have a code?</b> lead here.",
             "It is a tab, not a row in the list, so nothing sells at the player all day."]))
    return board(7, "Layout B: Two shelves",
                 "The sidebar keeps the game; the settings move behind one Settings row, as tabs. Five pages keep their names and contents. "
                 "What moves: Focus, World, Sound and System go one click deeper, and codes get a proper home.", body, 2260)


def board_c():
    versions = "".join(
        '<div class="card" style="width:112px;padding:8px 8px 9px;text-align:center">%s<b style="display:block;font-size:13px;font-weight:800;margin-top:5px">%s</b>'
        '<span style="font-size:11.5px;font-weight:700;color:%s">%s</span></div>' % v for v in [
            ('<div style="height:62px;border-radius:12px;background:url(%s) -322px -316px"></div>' % shot("collection-0.png"), "Kitten", "#66594C", "Common · seen 1"),
            ('<div style="height:62px;border-radius:12px;background:#F5F0FB;display:flex;align-items:center;justify-content:center;font-family:Fredoka;font-size:26px;color:#B1A3C8">?</div>', "Not yet met", "#2363A8", "Rare"),
            ('<div style="height:62px;border-radius:12px;background:#F5F0FB;display:flex;align-items:center;justify-content:center;font-family:Fredoka;font-size:26px;color:#B1A3C8">?</div>', "Not yet met", "#A62A5C", "Epic")])
    kitten = page('<div class="back">&lsaquo;&nbsp; Collection</div>',
                  '<div class="ab" style="left:38px;top:92px;display:flex;gap:10px">%s</div>' % versions,
                  '<div class="ab card" style="left:410px;top:92px;width:350px;height:117px;padding:4px 0">'
                  '<div class="rowi" style="padding:9px 16px"><div><b>Wearing</b><span class="h">Nothing yet</span></div><div class="ctl"><span class="btn">Dress up</span></div></div>'
                  '<div class="rowi" style="padding:9px 16px"><div><b>Bond</b><span class="h">Two hearts to earn</span></div><div class="ctl"><span class="btn">Call one · 40</span></div></div></div>',
                  crop("critters-1.png", 266, 196, 724, 482, 38, 222))
    body = '<div class="row">%s%s%s</div>' % (
        col("C1", "The Collection is the list of critters", win("collection-0.png", sidebar(NAV_C, "Collection", settings_row=True), mark(1, 480, 300)),
            ["<b>1</b> Every card opens. The page is otherwise today's Collection.", "The Critters page goes: its picker was a second copy of this grid."]),
        col("C2", "One page for the kitten", win(None, sidebar(NAV_C, "Collection", settings_row=True), kitten, mark(1, 250, 84), mark(2, 990, 84), mark(3, 250, 240)),
            ["<b>1</b> Its versions, each with its own picture and name once met.", "<b>2</b> Its outfit and treat, with a button into the Shop.",
             "<b>3</b> Its settings: today's card from the Critters page, unchanged.", "A locked kind in 3.6.0 opens the same way and explains itself here."]),
        col("C3", "Settings", settings_desk("Settings", NAV_C, settings_row=True),
            ["As in B. Size and opacity, which sat above the picker on Critters, move to the top of Desk.", "Edition and codes as in B."]))
    return board(8, "Layout C: One page per critter",
                 "B, plus the one merge the map argues for: the kitten's progress, settings, outfit and sound on one page, reached by clicking it "
                 "in the Collection. Homemade critters already work this way. It is the biggest change for someone who knows today's app.", body, 2260)


def board_clicks():
    rows = [
        ("See your berries and the next gift", "0 and 1<small>a bare number by Shop; the gift only in the tray</small>", "0", "0", "0", "bbb"),
        ("Pause, or Spawn now", "0 to 2", "0 to 2", "0 to 2", "0 to 2", "..."),
        ("Open the Collection", "1", "1", "1", "1", "..."),
        ("From a sighting note to that critter", "1", "1", "1", "1", "..."),
        ("Try on a hat and buy it", "3", "3", "3", "3", "..."),
        ("Change an outfit to something you own", "3 + hunting<small>through 88 tiles, dearest first</small>", "4<small>no hunting</small>", "4<small>no hunting</small>", "4<small>no hunting</small>", "bbb"),
        ("Switch the rabbit off", "3", "3", "3", "3", "..."),
        ("See the kitten's versions by name and picture", "cannot", "cannot", "cannot", "2", "..b"),
        ("Make the desk busier (At most)", "2", "2", "2", "2", "..."),
        ("Mute the pop sounds", "2", "2", "3", "3", ".ww"),
        ("Make a critter", "3", "3", "3", "3", "..."),
        ("Redeem a code", "2 + scrolling", "2", "3", "3", "b.."),
        ("Install a waiting update", "2 + scrolling<small>or 1 from its note</small>", "2", "3", "3", "b.."),
    ]
    cls = {"b": ' class="better"', "w": ' class="worse"', ".": ""}
    trs = "".join("<tr><td>%s</td><td>%s</td><td%s>%s</td><td%s>%s</td><td%s>%s</td></tr>" % (
        r[0], r[1], cls[r[5][0]], r[2], cls[r[5][1]], r[3], cls[r[5][2]], r[4]) for r in rows)
    body = ('<table class="clicks"><tr><th>Task (clicks with the window open on Home)</th><th>Today</th><th>A. Tidy</th><th>B. Two shelves</th>'
            '<th>C. One page per critter</th></tr>%s</table>'
            '<p class="lede" style="margin-top:22px">Green is better than today, red is worse. The count of clicks hardly changes in any of them: the pages are already '
            'shallow. What changes is how much hunting there is, how many places one thing lives in, and how much room is left to add to.</p>') % trs
    return board(9, "Clicks for the common tasks", "Counted from the code, not timed. Pause, Spawn and the Collection are also one or two clicks from the tray in every layout.", body, 1700)


def board_locks():
    lk = lock_chip()
    make = win("my_critters-0.png", '<div class="ab" style="left:864px;top:330px;width:112px;height:62px;background:#fff"></div>',
               '<div class="ab" style="left:452px;top:328px">%s</div><div class="ab" style="left:850px;top:346px"><span class="btn">See what it does</span></div>' % lk,
               '<div class="ab" style="left:876px;top:459px;width:100px;height:62px;background:#fff"></div>',
               '<div class="ab" style="left:434px;top:457px">%s</div><div class="ab" style="left:850px;top:475px"><span class="btn">See what it does</span></div>' % lk,
               mark(1, 560, 322))
    explain = win(None, crop("my_critters-0.png", 0, 0, SIDE, 714, 0, 0), page(
        '<div class="back">&lsaquo;&nbsp; Make a critter</div>',
        '<div class="ab" style="left:38px;top:100px;font-family:Fredoka;font-weight:600;font-size:29px">Draw in your own app &nbsp;%s</div>' % lk,
        '<div class="ab card" style="left:38px;top:160px;width:340px;height:300px;background:#F3E6D6;border-color:#F3E6D6;display:flex;align-items:flex-end;justify-content:center;padding-bottom:22px;font-size:13px;font-weight:800;color:#8A6B4E">a drawn critter walks here</div>',
        '<div class="ab" style="left:410px;top:166px;width:350px;font-size:15px;font-weight:600;color:#3D3152;line-height:1.6">'
        '<b style="font-weight:900;color:#251A35">In the full edition</b><br>Get a template, draw each part on its own layer in Procreate, Krita or Photoshop, and bring it back. '
        'It walks, sits and naps like the others.<br><br><span class="btn p" style="font-size:15px;padding:10px 20px">Get the full edition</span>'
        '<br><br><span style="font-size:13.5px;font-weight:800;color:#6B3FC0">Have a code?</span></div>'), mark(2, 232, 146), mark(3, 868, 276))
    coll_card = ('<div class="card" style="width:232px;overflow:hidden"><div style="height:104px;background:#F5F0FB;position:relative">'
                 '<div style="position:absolute;left:50%%;top:22px;margin-left:-34px;width:68px;height:62px;border-radius:40px 40px 30px 30px;background:#251A35;opacity:.16"></div>'
                 '<div style="position:absolute;right:8px;top:8px">%s</div></div>'
                 '<div style="padding:10px 12px 12px"><b style="font-family:Fredoka;font-weight:600;font-size:17px">Fox <span style="font-family:Nunito;font-size:12px;font-weight:700;color:#6A5F83">(an example)</span></b>'
                 '<div style="font-size:12px;font-weight:700;color:#6A5F83;margin-top:3px">Visits in the full edition</div></div></div>') % lk
    shop_tile = ('<div class="card" style="width:124px;overflow:hidden"><div style="height:80px;background:url(%s) -590px -452px"></div>'
                 '<div style="padding:8px 10px 10px"><b style="font-size:13px;font-weight:800;display:block">Lantern hat</b><div style="margin-top:5px">%s</div></div></div>') % (shot("shop-0.png"), lk)
    about = ('<div class="card" style="padding:14px 18px;width:330px"><b style="font-family:Fredoka;font-weight:600;font-size:19px">Critter Overlay 3.6.0</b>'
             '<div style="font-size:13px;font-weight:700;color:#6A5F83;margin-top:2px">Free edition &nbsp;·&nbsp; <span style="color:#6B3FC0;font-weight:800">Get the full edition</span></div></div>')
    small = '<div class="col" style="gap:18px"><div class="cap">The same chip everywhere<small>Collection, Shop, About</small></div><div class="row" style="gap:22px;align-items:flex-start">%s%s</div>%s<ul class="note" style="max-width:520px">%s</ul></div>' % (
        coll_card, shop_tile, about, "".join("<li>%s</li>" % x for x in [
            "A <b>full-only kind</b> in the Collection: a silhouette, the chip, and its name. Never mixed up with <i>not yet met</i>. (The fox and the hat are made-up examples.)",
            "A <b>full-only item</b> in the Shop: the chip where the price would be. The picture stays in full colour, because it is the advert.",
            "<b>About</b> says which edition this is. Founders read <b>Founder</b>."]))
    body = '<div class="row">%s%s%s</div>' % (
        col("Where you would use it", "Make a critter", make, ["<b>1</b> One quiet purple chip, a small padlock and the words <b>Full edition</b>. The card stays as bright as the free one beside it.",
                                                               "Its button reads <b>See what it does</b>, not Buy."]),
        col("When opened", "the lock explains itself", explain, ["<b>2</b> A page of its own showing the thing working, in the full edition's own words.",
                                                                  "<b>3</b> One button. It always leads to the same place (Edition and codes), where Steam, itch and the code box are.",
                                                                  "No pop-ups, no timers, no reminders, no red, no greyed-out pictures."]),
        small)
    return board(10, "How a lock looks (for 3.6.0)",
                 "Needed early: the free and full editions are being built from 13 Dec and have to know this. It follows the rule in the editions plan: "
                 "the app looks the same in both editions; a locked thing is visible, marked, and explains itself when opened.", body, 2260)


BOARDS = [("4-one-kitten-four-pages", board_four_lists, 2350, 640), ("5-sidebars", board_sidebars, 1570, 1230),
          ("6-layout-a", board_a, 2350, 880), ("7-layout-b", board_b, 2350, 900), ("8-layout-c", board_c, 2350, 920),
          ("9-clicks", board_clicks, 1790, 1010), ("10-locks", board_locks, 2350, 900)]


def main():
    if TOUR is None or not (TOUR / "home-0.png").exists() or not pathlib.Path(EDGE).exists():
        sys.exit(__doc__)
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for name, fn, w, h in BOARDS:
            html = pathlib.Path(tmp) / (name + ".html")
            html.write_text(fn(), encoding="utf-8")
            png = OUT / (name + ".png")
            png.unlink(missing_ok=True)
            # A profile folder per board: a second Edge on the same profile hands its job to the
            # first and writes nothing. Edge can also return before the picture is on disk.
            subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                            "--user-data-dir=%s" % (pathlib.Path(tmp) / ("profile-" + name)),
                            "--window-size=%d,%d" % (w, h), "--screenshot=%s" % png, html.as_uri()],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for _ in range(120):
                if png.exists() and png.stat().st_size > 0:
                    break
                time.sleep(0.25)
            else:
                sys.exit("no picture for " + name)
            print(name)


if __name__ == "__main__":
    main()
