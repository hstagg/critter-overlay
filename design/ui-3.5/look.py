"""The look for the 3.5.0 UI update, round 1, as numbered pictures (11 to 13).

Unlike layouts.py these are not screenshots with parts drawn over them: each
window is drawn afresh in HTML, so the same page can be shown in more than one
look. A look is a set of colours, sizes and corner rules (the CSS variables
below), which is what gui/theme.gd and gui/controls.gd would take on. Only the
critters and the app's icon are cut from the settings tour's pictures.

    python design/ui-3.5/look.py TOUR_DIR [EDGE_EXE]

Pictures land in design/ui-3.5/look/. The HTML is made in a temporary folder
(it holds the full path of TOUR_DIR) and not kept.
"""
import pathlib, subprocess, sys, tempfile, time

from PIL import Image, ImageDraw

from layouts import ICON, EDGE, FONTS

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "look"
TOUR = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
ART = {}          # name -> file URI, filled by cut_art()

LOOKS = {
    # Today's tokens (design/gui/theme.py LIGHT) and sizes.
    "today": "--ground:#F7F3FC;--side:#EDE5F8;--card:#FFFFFF;--cardline:1.5px solid #E4DAF2;--cardlip:0 2px 0 #E4DAF2;"
             "--thing:#FFFFFF;--thingline:1.5px solid #E4DAF2;--thingshadow:0 2px 0 #E4DAF2;--line:#E4DAF2;--track:#ECE3F7;"
             "--ink:#251A35;--ink2:#5D5173;--acc:#6B3FC0;--btn:#7C4DD6;--lip:#4B2A8C;--tint:#F2EBFD;"
             "--navsel:#FFFFFF;--navselink:#251A35;--navselline:2px solid #4A3466;--navsellip:0 3px 0 #4A3466;"
             "--bsline:1.5px solid #D5C8E8;--bslip:0 3px 0 #D5C8E8;--fs:12.5px;--fsd:10.5px;--h1:22px;--h2:13px;"
             "--lblsize:9px;--lblcase:uppercase;--lblspace:.09em;--lblfont:Nunito;--lblink:#6B3FC0;--lblweight:800;"
             "--wr:0px;--wshadow:0 0 0 1px #D5C8E8;--r:14px;--gap:14px",
    # Calmer: bigger words, fewer outlines, one quiet heading per group.
    "calm": "--ground:#FDFCFF;--side:#F1EBFA;--card:#F6F2FC;--cardline:0 solid transparent;--cardlip:none;"
            "--thing:#FFFFFF;--thingline:1px solid #E9E1F4;--thingshadow:0 1px 3px rgba(74,52,102,.08);--line:#E7DEF3;--track:#E6DCF5;"
            "--ink:#2A1F3D;--ink2:#574B6E;--acc:#6B3FC0;--btn:#7C4DD6;--lip:#4B2A8C;--tint:#EFE7FC;"
            "--navsel:#E3D7F7;--navselink:#3F2380;--navselline:0 solid transparent;--navsellip:none;"
            "--bsline:1px solid #D9CEEB;--bslip:none;--fs:14px;--fsd:12.5px;--h1:27px;--h2:16px;"
            "--lblsize:15px;--lblcase:none;--lblspace:0;--lblfont:Fredoka;--lblink:#2A1F3D;--lblweight:600;"
            "--wr:14px;--wshadow:0 26px 60px rgba(60,40,100,.30),0 3px 10px rgba(60,40,100,.18);--r:16px;--gap:18px",
    # Warmer: the same rules on the critters' own paper colour, violet kept as the one accent.
    "warm": "--ground:#FFFDF9;--side:#F5EEE5;--card:#FAF4EB;--cardline:0 solid transparent;--cardlip:none;"
            "--thing:#FFFFFF;--thingline:1px solid #EDE3D6;--thingshadow:0 1px 3px rgba(90,60,30,.08);--line:#EBE0D2;--track:#EDE2D4;"
            "--ink:#3A2A22;--ink2:#6A594D;--acc:#6B3FC0;--btn:#7C4DD6;--lip:#4B2A8C;--tint:#F0E8FB;"
            "--navsel:#E9DDF8;--navselink:#3F2380;--navselline:0 solid transparent;--navsellip:none;"
            "--bsline:1px solid #E0D3C3;--bslip:none;--fs:14px;--fsd:12.5px;--h1:27px;--h2:16px;"
            "--lblsize:15px;--lblcase:none;--lblspace:0;--lblfont:Fredoka;--lblink:#3A2A22;--lblweight:600;"
            "--wr:14px;--wshadow:0 26px 60px rgba(80,55,30,.28),0 3px 10px rgba(80,55,30,.16);--r:16px;--gap:18px",
}

CSS = """
@font-face{font-family:Fredoka;src:url(FREDOKA)}
@font-face{font-family:Nunito;src:url(NUNITO)}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#F4EFE8;font-family:Nunito;font-weight:600;color:#3A2A22;padding:36px 44px 44px}
.hd{display:flex;align-items:center;gap:18px}
.hd i{font:600 36px Fredoka;font-style:normal;color:#fff;background:#4A3466;min-width:64px;height:64px;border-radius:16px;display:flex;align-items:center;justify-content:center;padding:0 12px}
.hd h1{font:600 44px Fredoka}
.lede{font-size:21px;color:#5D5173;margin:14px 0 30px;max-width:1500px;line-height:1.42}
.cols{display:flex;gap:36px;align-items:flex-start}
.cap{font:600 26px Fredoka;margin-bottom:12px}.cap small{font:700 17px Nunito;color:#5D5173;margin-left:10px}
.notes{margin:18px 0 0 22px;font-size:18px;line-height:1.5;color:#3A2A22}.notes li{margin-bottom:6px;padding-left:4px}
.notes b{font-weight:800}
.stage{padding:26px;border-radius:18px;background:linear-gradient(160deg,#C9D6E8,#B9C4DC)}

.w{position:relative;width:1034px;display:flex;overflow:hidden;background:var(--ground);color:var(--ink);font-size:var(--fs);border-radius:var(--wr);box-shadow:var(--wshadow);line-height:1.35}
.side{width:228px;flex:none;background:var(--side);padding:14px 12px 14px;display:flex;flex-direction:column}
.brand{display:flex;align-items:center;gap:10px;padding:0 4px 12px}
.brand img{width:36px;height:36px}.brand b{font:600 15px Fredoka;display:block}.brand span{font-size:10.5px;color:var(--ink2)}
.status{background:#fff;border:var(--thingline);box-shadow:var(--thingshadow);border-radius:var(--r);padding:11px 12px;margin-bottom:12px}
.status .l1{display:flex;justify-content:space-between;font-weight:800}
.status .l1 em{font-style:normal;display:flex;align-items:center;gap:7px}
.dot{width:8px;height:8px;border-radius:50%;background:#3DAA7A;display:inline-block}
.status p{color:var(--ink2);font-size:var(--fsd);margin-top:3px}
.bar{height:5px;border-radius:3px;background:var(--track);margin:8px 0 7px;overflow:hidden}.bar u{display:block;height:100%;background:#A07EEA;border-radius:3px}
.status .l2{display:flex;justify-content:space-between;align-items:center;border-top:1px solid var(--line);margin-top:9px;padding-top:9px;font-size:var(--fsd)}
.status .l2 b{display:flex;align-items:center;gap:6px;font-weight:800;color:var(--ink);font-size:calc(var(--fsd) + 1px)}.status .l2 span{color:var(--ink2)}
.berry{width:11px;height:11px;border-radius:50%;background:#E5484D;display:inline-block;position:relative}
.berry:after{content:"";position:absolute;left:4px;top:-3px;width:5px;height:4px;border-radius:3px 3px 0 3px;background:#3DAA7A}
.nav{display:flex;align-items:center;gap:11px;height:38px;padding:0 12px;border-radius:12px;font:500 calc(var(--fs) + .5px) Fredoka;color:var(--ink2);margin-bottom:3px}
.nav svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;flex:none}
.nav.sel{background:var(--navsel);color:var(--navselink);border:var(--navselline);box-shadow:var(--navsellip);font-weight:600}
.nav .chip{margin-left:auto}
.chip{font:800 10px Nunito;padding:2px 7px;border-radius:99px}
.chip.gold{background:#FFF2CC;color:#8C5A00}.chip.new{background:#E0F6EB;color:#22795A}
.grow{flex:1}
.sbtn{display:flex;align-items:center;justify-content:center;gap:8px;height:34px;border-radius:11px;background:#fff;border:var(--bsline);box-shadow:var(--bslip);font-weight:800;font-size:var(--fsd);margin-top:9px;color:var(--ink)}
.main{flex:1;padding:44px 30px 26px 30px;position:relative;min-width:0}
.tb{position:absolute;right:16px;top:12px;display:flex;gap:22px;color:var(--ink2);font:600 13px Nunito}
h2.pg{font:600 var(--h1) Fredoka;letter-spacing:-.01em}
.sub{color:var(--ink2);font-size:var(--fsd);margin-top:4px}
.lbl{font:var(--lblweight) var(--lblsize) var(--lblfont);text-transform:var(--lblcase);letter-spacing:var(--lblspace);color:var(--lblink);margin:var(--gap) 0 8px}
.card{background:var(--card);border:var(--cardline);box-shadow:var(--cardlip);border-radius:var(--r);padding:14px 16px}
.thing{background:var(--thing);border:var(--thingline);box-shadow:var(--thingshadow);border-radius:var(--r)}
.flex{display:flex;gap:var(--gap)}.flex>*{flex:1;min-width:0}
.k{font-size:var(--fsd);color:var(--ink2);font-weight:700}.v{font:600 calc(var(--h1) - 1px) Fredoka;margin:6px 0 4px}
.d{font-size:var(--fsd);color:var(--ink2)}
.t{font:600 var(--h2) Fredoka}
.bp{display:inline-flex;align-items:center;gap:7px;height:32px;padding:0 14px;border-radius:10px;background:var(--btn);color:#fff;font-weight:800;font-size:var(--fsd);box-shadow:0 3px 0 var(--lip);white-space:nowrap}
.bs{display:inline-flex;align-items:center;gap:7px;height:32px;padding:0 13px;border-radius:10px;background:#fff;border:var(--bsline);box-shadow:var(--bslip);font-weight:800;font-size:var(--fsd);white-space:nowrap;color:var(--ink)}
.link{color:var(--acc);font-weight:800;font-size:var(--fsd)}
.desk{height:150px;border-radius:14px;background:#DCE3EA center/cover;margin-top:12px}
.rh{background:#E9EEFC;border-radius:var(--r);padding:14px 16px;display:flex;gap:13px;align-items:center;color:#3F4C78}
.rh .moon{width:38px;height:38px;border-radius:11px;background:#fff;flex:none;display:flex;align-items:center;justify-content:center;color:#33479A;font:600 18px Fredoka}
.rh b{color:#33479A;font:600 var(--h2) Fredoka;display:block}
.row{display:flex;align-items:center;justify-content:space-between;gap:18px;padding:11px 0;border-top:1px solid var(--line)}
.row:first-child{border-top:0;padding-top:2px}.row:last-child{padding-bottom:2px}
.row b{font-weight:800;display:block}.row .d{margin-top:2px}
.tog{width:38px;height:22px;border-radius:11px;background:var(--btn);position:relative;flex:none}.tog:after{content:"";position:absolute;right:3px;top:3px;width:16px;height:16px;border-radius:50%;background:#fff}
.seg{display:inline-flex;background:var(--track);border-radius:11px;padding:3px;gap:2px}
.seg span{padding:5px 12px;border-radius:9px;font-weight:800;font-size:var(--fsd);color:var(--ink2);white-space:nowrap}.seg .on{background:#fff;color:var(--ink);box-shadow:0 1px 2px rgba(60,40,100,.18)}
.sl{width:250px;height:6px;border-radius:3px;background:var(--track);position:relative;flex:none}
.sl u{position:absolute;left:0;top:0;bottom:0;border-radius:3px;background:#A07EEA}
.sl i{position:absolute;top:-6px;width:18px;height:18px;border-radius:50%;background:#fff;border:2px solid var(--lip);margin-left:-9px}
.val{font-weight:800;color:var(--acc);width:74px;text-align:right;font-size:var(--fsd)}
.pill{display:inline-flex;align-items:center;height:26px;padding:0 11px;border-radius:99px;border:var(--bsline);background:#fff;font-weight:800;font-size:var(--fsd);color:var(--ink2)}
.pill.on{background:var(--tint);color:var(--acc);border-color:var(--acc)}
.tile{border-radius:13px;background:#F3E6D6 center/contain no-repeat}
.tabs{display:flex;gap:4px;border-bottom:1px solid var(--line);margin-top:14px}
.tabs span{padding:8px 13px 10px;font:500 calc(var(--fs) + .5px) Fredoka;color:var(--ink2)}
.tabs .on{color:var(--navselink);box-shadow:inset 0 -3px 0 var(--btn);font-weight:600}
.lock{display:inline-flex;align-items:center;gap:5px;height:22px;padding:0 9px 0 7px;border-radius:99px;background:#F2EBFD;border:1px solid #DCD0EC;color:#6B3FC0;font:800 11px Nunito;vertical-align:middle}
.lock svg{width:12px;height:12px;fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}
.inp{flex:1;height:38px;border-radius:11px;border:var(--bsline);background:#fff;padding:0 13px;display:flex;align-items:center;color:var(--ink2);font-size:var(--fsd)}
.ver{width:150px;flex:none;padding:9px 9px 11px;text-align:center}
.ver .tile{height:92px}.ver b{font:600 14px Fredoka;display:block;margin-top:8px}.ver span{font-size:11.5px;font-weight:800}
.back{display:inline-flex;align-items:center;gap:6px;height:30px;padding:0 12px 0 9px;border-radius:10px;background:#fff;border:var(--bsline);font-weight:800;font-size:var(--fsd);margin-bottom:14px}
.cc{padding:0 0 12px;overflow:hidden}.cc .tile{height:104px;border-radius:0}.cc b{font:600 15px Fredoka;display:block;margin:10px 13px 2px}
.cc p{margin:0 13px;display:flex;justify-content:space-between;align-items:center;font-size:11.5px;color:var(--ink2);font-weight:700}
.marks{display:flex;gap:6px;align-items:center}.marks svg{width:14px;height:14px}
"""


def icon(name):
    return '<svg viewBox="0 0 17 17">%s</svg>' % ICON[name]


def cut_art(tmp):
    """The critters and the app's icon, cut from the tour's pictures. The icon and the
    silhouette have their background taken out, so they can sit on any colour."""
    def save(name, im):
        p = pathlib.Path(tmp) / (name + ".png")
        im.save(p)
        ART[name] = p.as_uri()

    def keyed(im, fill=None):
        im = im.convert("RGBA")
        mark = (255, 0, 255, 255)
        for xy in ((0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)):
            ImageDraw.floodfill(im, xy, mark, thresh=28)
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y] == mark:
                    px[x, y] = (0, 0, 0, 0)
                elif fill:
                    px[x, y] = fill
        return im

    shop = Image.open(TOUR / "shop-0.png").convert("RGB")
    coll = Image.open(TOUR / "collection-0.png").convert("RGB")
    home = Image.open(TOUR / "home-0.png").convert("RGB")
    big = shop.crop((330, 355, 505, 528))
    save("kitten", big)
    save("kitten_sil", keyed(big, (177, 163, 200, 150)))
    save("kitten_small", coll.crop((300, 312, 464, 409)))
    save("hedgehog_small", coll.crop((300, 540, 464, 640)))
    save("rabbit_sil", coll.crop((546, 310, 710, 409)))
    save("desk", home.crop((297, 397, 956, 543)))
    save("logo", keyed(home.crop((14, 10, 66, 64))))


def sidebar(sel):
    nav = [("Home", "home", ""), ("Collection", "star", '<span class="chip gold">4/26</span>'),
           ("My critters", "plus", '<span class="chip new">New</span>'), ("Shop", "heart", "")]
    rows = "".join('<div class="nav%s">%s%s%s</div>' % (" sel" if n == sel else "", icon(i), n, b) for n, i, b in nav)
    return ('<div class="side"><div class="brand"><img src="%s"><div><b>Critter Overlay</b><span>Version 3.5.0</span></div></div>'
            '<div class="status"><div class="l1"><em><span class="dot"></span>Gathering</em><span>42 min</span></div>'
            '<p>2 of 8 critters out</p><div class="bar"><u style="width:62%%"></u></div><p>Next critter in 8 min</p>'
            '<div class="l2"><b><span class="berry"></span>55 berries</b><span>Gift in 8 min</span></div></div>'
            '%s<div class="grow"></div><div class="nav%s">%s Settings</div>'
            '<div class="sbtn">Spawn now, 30 berries</div><div class="sbtn">Pause critters</div></div>'
            % (ART["logo"], rows, " sel" if sel == "Settings" else "", icon("cog")))


def window(look, sel, body, height=714):
    return ('<div class="w" style="%s;height:%dpx">%s<div class="main"><div class="tb"><span>&minus;</span><span>&#9744;</span><span>&times;</span></div>%s</div></div>'
            % (LOOKS[look], height, sidebar(sel), body))


def home(look):
    desk = ('<div class="card"><div style="display:flex;justify-content:space-between;align-items:center"><span class="t">On your desk now</span>'
            '<span style="display:flex;gap:8px"><span class="bs">Spawn now, 30 berries</span><span class="bs">Pause</span></span></div>'
            '<div class="desk" style="background-image:url(%s);%s"></div></div>' % (ART["desk"], "height:262px" if look != "today" else ""))
    rare = ('<div class="rh"><span class="moon"><svg viewBox="0 0 20 20" width="20" height="20"><path d="M14.5 12.6A6.5 6.5 0 0 1 7.4 3.5a6.6 6.6 0 1 0 7.1 9.1z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg></span><div><b>Rare Hour today</b>15:00 to 16:00. Rare and better are twice as likely.'
            '<b style="margin-top:3px">Starts in 1 h 20 min</b></div></div>')
    seen = ('<div class="card"><div style="display:flex;justify-content:space-between;align-items:baseline"><span class="t">Recent sightings</span>'
            '<span class="link">Open collection</span></div><div class="row" style="margin-top:8px"><b style="color:#2363A8">Blonde hedgehog</b><span class="d">Today, 01:02</span></div>'
            '<div class="row"><b>Kitten</b><span class="d">Yesterday, 16:40</span></div></div>')
    head = '<h2 class="pg">Good evening</h2><p class="sub">Your critters have been gathering while you work.</p>'
    if look == "today":
        stats = "".join('<div class="card"><div class="k">%s</div><div class="v">%s</div><div class="d">%s</div></div>' % s for s in [
            ("Focused for", "42 min", "Next critter in 8 min"), ("On your desk", "2 of 8", "Room for six more"), ("Rare luck", "x1.4", "Grows the longer you stay")])
        return head + '<div class="flex" style="margin-top:16px">%s</div><div style="height:14px"></div>%s<div class="flex" style="margin-top:14px">%s%s</div>' % (stats, desk, rare, seen)
    luck = ('<div class="card" style="flex:0 0 190px"><div class="k">Rare luck</div><div class="v">x1.4</div><div class="d">Grows the longer you stay</div></div>')
    return head + '<div style="height:18px"></div>%s<div class="flex" style="margin-top:18px">%s%s%s</div>' % (desk, luck, rare, seen)


MARK = {"common": ('<circle cx="7" cy="7" r="5" %s/>', "#B9AC9E"), "rare": ('<path d="M7 1.5 12.5 7 7 12.5 1.5 7z" %s/>', "#5FA3E6"),
        "epic": ('<path d="m7 1.2 1.7 3.6 3.9.5-2.9 2.7.8 3.9L7 10l-3.5 1.9.8-3.9L1.4 5.3l3.9-.5z" %s/>', "#E86C9A")}


def marks(met):
    out = ""
    for tier, on in zip(("common", "rare", "epic"), met):
        shape, col = MARK[tier]
        out += '<svg viewBox="0 0 14 14">%s</svg>' % (shape % ('fill="%s"' % col if on else 'fill="none" stroke="#B1A3C8" stroke-width="1.4"'))
    return '<span class="marks">%s</span>' % out


def collection():
    def card(name, art, seen, met, bg="#F3E6D6"):
        return ('<div class="thing cc"><div class="tile" style="background-image:url(%s);background-color:%s"></div><b>%s</b><p><span>%s</span>%s</p></div>'
                % (ART[art], bg, name, seen, marks(met)))
    grid = "".join([card("Kitten", "kitten_small", "Seen 14", (1, 1, 0)), card("Not yet met", "rabbit_sil", "Seen 0", (0, 0, 0), "#F5F0FB"),
                    card("Not yet met", "rabbit_sil", "Seen 0", (0, 0, 0), "#F5F0FB"), card("Hedgehog", "hedgehog_small", "Seen 3", (1, 1, 0), "#F1E3D6"),
                    card("Not yet met", "rabbit_sil", "Seen 0", (0, 0, 0), "#F5F0FB"), card("Not yet met", "rabbit_sil", "Seen 0", (0, 0, 0), "#F5F0FB")]
                   + [card("Not yet met", "rabbit_sil", "Seen 0", (0, 0, 0), "#F5F0FB")] * 3)
    return ('<div style="display:flex;justify-content:space-between;align-items:flex-start"><div><h2 class="pg">Collection</h2>'
            '<p class="sub">Everyone you have met so far. Click a critter to open its page.</p></div>'
            '<span class="seg"><span class="on">All</span><span>Found</span><span>Missing</span></span></div>'
            '<div class="card" style="margin-top:16px;display:flex;align-items:center;gap:26px"><div style="flex:1"><div class="v" style="margin:0 0 8px">4 of 26 found</div>'
            '<div class="bar" style="margin:0 0 8px;height:7px"><u style="width:15%%"></u></div><div class="d">Newest: a Blonde hedgehog, today at 01:02.</div></div>'
            '<div style="display:flex;gap:22px;text-align:center" class="d"><span><b style="display:block;color:var(--ink)">2/8</b>Common</span><span><b style="display:block;color:#2363A8">2/8</b>Rare</span>'
            '<span><b style="display:block;color:#A62A5C">0/8</b>Epic</span><span><b style="display:block;color:#8C5A00">0/2</b>Legendary</span></div></div>'
            '<div class="lbl">Critters</div><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px">%s</div>' % grid)


def kitten_page():
    def ver(name, art, tier, col, seen, bg="#F3E6D6"):
        return ('<div class="thing ver"><div class="tile" style="background-image:url(%s);background-color:%s"></div><b>%s</b><span style="color:%s">%s</span>'
                '<div class="d" style="margin-top:2px">%s</div></div>' % (ART[art], bg, name, col, tier, seen))
    vers = (ver("Kitten", "kitten", "Common", "#66594C", "Seen 12 times") + ver("Calico kitten", "kitten", "Rare", "#2363A8", "Seen twice")
            + ver("Not yet met", "kitten_sil", "Epic", "#A62A5C", "&nbsp;", "#F5F0FB"))
    hero = ('<div style="display:flex;gap:22px;align-items:stretch"><div class="tile" style="width:210px;height:200px;flex:none;border-radius:18px;background-image:url(%s)"></div>'
            '<div style="flex:1;min-width:0"><h2 class="pg">Kitten</h2><p class="sub">Walks with a pounce and a pause. Bond: one heart of two.</p>'
            '<div class="lbl" style="margin-top:14px">Its versions</div><div style="display:flex;gap:12px">%s</div></div></div>' % (ART["kitten"], vers))
    wear = ('<div class="flex" style="margin-top:18px"><div class="card"><div class="row"><div><b>Wearing</b><div class="d">Aviator cap, red scarf</div></div><span class="bs">Dress up</span></div></div>'
            '<div class="card"><div class="row"><div><b>Treat</b><div class="d">Makes a kitten the next to visit</div></div><span class="bs">Call one, 40 berries</span></div></div></div>')
    sett = ('<div class="lbl">How the kitten behaves</div><div class="card">'
            '<div class="row"><div><b>Visits your desk</b><div class="d">Off, and no kitten comes.</div></div><span class="tog"></span></div>'
            '<div class="row"><div><b>How often it visits</b></div><span class="seg"><span>Seldom</span><span>Normal</span><span class="on">Often</span><span>Constant</span></span></div>'
            '<div class="row"><div><b>Speed</b></div><span style="display:flex;align-items:center;gap:14px"><span class="sl"><u style="width:40%"></u><i style="left:40%"></i></span><span class="val">average</span></span></div>'
            '<div class="row"><div><b>Activity</b></div><span style="display:flex;align-items:center;gap:14px"><span class="sl"><u style="width:40%"></u><i style="left:40%"></i></span><span class="val">normal</span></span></div>'
            '<div class="row"><div><b>Trail</b></div><span style="display:flex;gap:6px"><span class="pill on">None</span><span class="pill">Dots</span><span class="pill">Stars</span><span class="pill">Sparkles</span><span class="pill">Bubbles</span><span class="pill">Hearts</span></span></div>'
            '<div class="row"><div><b>Pop sound</b></div><span style="display:flex;align-items:center;gap:10px"><span class="bs" style="padding:0 11px">&#9654;</span><span class="tog"></span></span></div>'
            '</div><p class="link" style="margin-top:12px">Reset kitten</p>')
    return '<div class="back">&lsaquo; Collection</div>' + hero + wear + sett


def tabs(sel):
    return '<div class="tabs">%s</div>' % "".join('<span%s>%s</span>' % (' class="on"' if t == sel else "", t) for t in ("Desk", "World", "Sound", "App", "Codes and packs"))


def settings_desk():
    def slider(title, desc, pct, val):
        return ('<div class="row"><div><b>%s</b>%s</div><span style="display:flex;align-items:center;gap:14px"><span class="sl"><u style="width:%d%%"></u><i style="left:%d%%"></i></span><span class="val">%s</span></span></div>'
                % (title, '<div class="d">%s</div>' % desc if desc else "", pct, pct, val))
    return ('<h2 class="pg">Settings</h2>' + tabs("Desk")
            + '<div class="lbl">Every critter</div><div class="card">' + slider("Size", "", 33, "120 px") + slider("Opacity", "Lower it if they distract you.", 100, "100%") + '</div>'
            + '<div class="lbl">While you work</div><div class="card">'
            '<div class="row"><div><b>How critters arrive</b><div class="d">One at a time while you keep working, or on a timer.</div></div><span class="seg"><span class="on">Gather while I work</span><span>On a timer</span></span></div>'
            + slider("One more every", "", 30, "10 min") + slider("At most", "The desk never gets busier than this.", 30, "8 critters")
            + '</div><div class="lbl">When you step away</div><div class="card">' + slider("Nap after", "Only the time since your last key press or mouse movement is checked.", 20, "3 min") + '</div>')


def settings_codes():
    return ('<h2 class="pg">Settings</h2>' + tabs("Codes and packs")
            + '<div class="lbl">Have a code?</div><div class="card"><div style="display:flex;gap:10px"><span class="inp">Paste your code here</span><span class="bp">Redeem</span></div>'
            '<p class="d" style="margin-top:10px">A code unlocks the Supporter Pack: starry clothes, a moon cradle and a new dye, for looks only. It is how you can support Critter Overlay.</p></div>'
            '<div class="lbl">Packs</div><div class="card">'
            '<div class="row"><div><b>Supporter Pack</b><div class="d">Not yours yet.</div></div><span class="bs">See the Supporter Pack</span></div></div>'
            '<div class="lbl">From 3.6.0, the same tab</div><div class="card" style="border:1.5px dashed #C8BBDC;background:transparent">'
            '<div class="row"><div><b>Free edition</b><div class="d">The full edition adds every way to make a critter, and each new kind.</div></div><span class="bp">Get the full edition</span></div></div>')


def lock_panel():
    lock = '<span class="lock"><svg viewBox="0 0 12 12">%s</svg>Full edition</span>' % ICON["lock"]
    return ('<div class="w" style="%s;width:520px;display:block;padding:22px 24px"><div class="t" style="margin-bottom:12px">The lock, in this look</div>'
            '<div class="thing" style="padding:14px 16px;display:flex;justify-content:space-between;align-items:center;gap:14px"><div><b style="font:600 16px Fredoka">Draw in your own app</b> %s'
            '<div class="d" style="margin-top:4px">Get a template, draw each part on its own layer, then bring the file back.</div></div><span class="bs">See what it does</span></div>'
            '<div style="display:flex;gap:12px;margin-top:12px"><div class="thing ver" style="width:160px"><div class="tile" style="background-image:url(%s);background-color:#F5F0FB"></div><b>Fox</b>%s</div>'
            '<div class="thing ver" style="width:160px"><div class="tile" style="background-image:url(%s)"></div><b>Lantern hat</b>%s</div></div>'
            '<p class="d" style="margin-top:12px">The fox and the hat are made-up examples.</p></div>' % (LOOKS["calm"], lock, ART["kitten_sil"], lock, ART["kitten_small"], lock))


def board(n, title, lede, body):
    return ('<!doctype html><meta charset="utf-8"><style>%s</style><div class="hd"><i>%d</i><h1>%s</h1></div><p class="lede">%s</p>%s'
            % (CSS.replace("FREDOKA", (FONTS / "Fredoka.ttf").as_uri()).replace("NUNITO", (FONTS / "Nunito.ttf").as_uri()), n, title, lede, body))


def col(cap, small, inner, notes, zoom=1.0, width=1034):
    return ('<div style="width:%dpx"><div class="cap">%s<small>%s</small></div><div style="zoom:%s">%s</div><ul class="notes">%s</ul></div>'
            % (round(width * zoom), cap, small, zoom, inner, "".join("<li>%s</li>" % x for x in notes)))


def board_looks():
    z = 0.72
    body = '<div class="cols">%s%s%s</div>' % (
        col("L1", "As today", window("today", "Home", home("today")), [
            "Today's colours, sizes and outlines, on the new sidebar.", "Small words: descriptions are about 10 px.",
            "Every group is a white box with an outline, inside a lilac page.", "Costs nothing to build."], z),
        col("L2", "Calmer", window("calm", "Home", home("calm")), [
            "<b>Bigger words</b> throughout, about a fifth larger.", "<b>Fewer outlines:</b> groups are soft panels; only things you pick up (a critter, a Shop item, the status card) are white cards.",
            "<b>One quiet heading per group</b> in place of the small capitals.", "<b>The selected row</b> is a soft fill, not the heaviest box on screen.",
            "Home drops the two boxes that repeat the status card, and the desk gets the room.", "Same colours, same buttons, same fonts."], z),
        col("L3", "Warmer", window("warm", "Home", home("warm")), [
            "Everything in L2, on the cream the critters are drawn on, with purple kept for buttons and links.",
            "Ties the window to the art. But it changes the app's colour, which the trailer, the store pictures and the website all show today."], z))
    return board(11, "The look: three ways", "The same Home page in layout C, drawn three ways. Only colours, sizes and outlines differ, so any of them is a change to "
                 "the app's theme, not new kinds of control. The windows in L2 and L3 are shown with rounded corners and a shadow; picture 13 shows that choice by itself.", body)


def board_critter():
    z = 0.86
    body = '<div class="cols">%s%s</div>' % (
        col("C1", "The Collection", window("calm", "Collection", collection(), 910), [
            "Each card opens the critter's page.", "The three marks are its versions: filled once met (circle Common, diamond Rare, star Epic).",
            "Today's filter and progress stay as they are."], z),
        col("C2", "The kitten's page", window("calm", "Collection", kitten_page(), 910), [
            "<b>Its versions,</b> each with its picture and name once met. Until then, a shadow and its rarity.",
            "<b>Wearing and Treat</b> lead into the Shop with the kitten already chosen.",
            "<b>How it behaves</b> is today's card from the Critters page, control for control.",
            "The Calico's picture here is a stand-in: the real page shows each version's own art."], z))
    return board(12, "One page per critter, in the calmer look", "The main new screen in layout C. Drawn in look L2; it would take L1's or L3's colours the same way. "
                 "Both pages scroll; they are drawn taller than the window to show everything.", body)


def board_settings():
    z = 0.8
    square = LOOKS["calm"].replace("--wr:14px", "--wr:0px").replace("--wshadow:0 26px 60px rgba(60,40,100,.30),0 3px 10px rgba(60,40,100,.18)", "--wshadow:none")
    mini = lambda style: ('<div class="stage"><div class="w" style="%s;width:400px;height:230px"><div class="side" style="width:120px"></div>'
                          '<div class="main" style="padding:34px 18px"><div class="tb"><span>&minus;</span><span>&#9744;</span><span>&times;</span></div><h2 class="pg" style="font-size:19px">Settings</h2></div></div></div>' % style)
    side = ('<div style="width:572px"><div class="cap">S3<small>The lock chip</small></div>%s'
            '<div class="cap" style="margin-top:30px">S4<small>The window on the desktop</small></div><div style="display:flex;gap:14px;zoom:.62">%s%s</div>'
            '<ul class="notes"><li><b>Left, as today:</b> square, no shadow.</li><li><b>Right:</b> rounded corners and a soft shadow, for Settings and the Studio.</li>'
            '<li>This one is not only paint: see the note with these pictures.</li></ul></div>' % (lock_panel(), mini(square), mini(LOOKS["calm"])))
    body = '<div class="cols">%s%s%s</div>' % (
        col("S1", "Settings, Desk", window("calm", "Settings", settings_desk()), [
            "Five tabs. Each of the first four is today's page.", "Size and Opacity come here from the Critters page."], z),
        col("S2", "Settings, Codes and packs", window("calm", "Settings", settings_codes()), [
            "In 3.5.0: the code box and the packs.", "In 3.6.0 the edition line joins it (dashed), and the tab becomes Edition and codes."], z),
        side)
    return board(13, "Settings, the lock and the window, in the calmer look", "The other new pieces in layout C, in look L2.", body)


BOARDS = [("11-looks", board_looks, 2390, 1010), ("12-critter-page", board_critter, 1930, 1180), ("13-settings-lock-window", board_settings, 2390, 1000)]


def main():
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
