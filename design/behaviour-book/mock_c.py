# Direction C, the spotting sheet: every page as a line to tick, all chapters in view, and the
# page you point at on a card beside them. (Read by mock.py.)

def c_line(i, sel):
    got = i in SEEN
    lock = i not in PAGES
    box = '<span style="width:19px;height:19px;border-radius:6px;background:%s;display:inline-flex;align-items:center;justify-content:center;flex:none">%s</span>' % (
        TINT[SEEN[i][0]] if got else "var(--track)", badge(SEEN[i][0], 13) if got else (ic("lock", 12, "var(--acc)") if lock else ""))
    return '<div style="display:flex;gap:8px;align-items:center;height:27px;padding:0 6px;border-radius:7px;white-space:nowrap;font-size:13.500px;font-weight:%d;color:%s;%s">%s%s</div>' % (
        800 if got else 600, "var(--ink)" if got or i == sel else "var(--ink3)", "background:var(--navsel);" if i == sel else "", box, name(i))


def c_sheet(sel):
    cols = [["habits", "legends"], ["tricks", "yours"], ["meetings", "friends"]]
    out = ""
    for c in cols:
        out += '<div style="width:166px">'
        for cid in c:
            nm = [x[1] for x in CHAPTERS if x[0] == cid][0]
            out += '<div style="display:flex;justify-content:space-between;align-items:baseline;padding:0 6px 5px"><b style="font:600 14.500px Fredoka">%s</b><span class="xs">%d/%d</span></div>%s<div style="height:16px"></div>' % (nm, ch_seen(cid), ch_total(cid), "".join(c_line(i, sel) for i in chapter(cid)))
        out += "</div>"
    return out


def c_screen(s, how):
    if how == "seen":
        t, n, first, who = SEEN[s]
        card = ('<div style="position:relative">%s<div style="position:absolute;right:6px;bottom:-40px">%s</div></div><h3 style="margin-top:22px;font-size:21px;max-width:150px">%s</h3><p class="note" style="font-size:15px;margin:10px 0 14px">%s</p>'
                '<div class="sm">Seen %d times, first on %s. Best cast: %s.</div><div style="margin:14px 0"><span class="bs">%s Watch again</span></div>' % (pic(s, 220, 150), stamp(t, first, 88), name(s), PAGES[s]["line"], n, first, who, ic("play", 14)))
    elif how == "not":
        card = '%s<h3 style="margin-top:16px;font-size:21px;color:var(--ink2)">%s</h3><div class="sm" style="margin:6px 0 12px">Not seen yet</div><div class="sm" style="font-size:14px;color:var(--ink)">%s</div>' % (pic(s, 220, 150, False), name(s), PAGES[s]["hint"])
    else:
        card = '%s<h3 style="margin:16px 0 8px;font-size:21px">Campfire</h3><span class="lock">%s Full edition</span><p class="sm" style="margin:12px 0 16px">A page for a dragon and a panda. Dragons only visit in the full edition.</p><span class="bp">Get the full edition</span>' % (pic("dragon_campfire", 220, 150, False), ic("lock", 13))
    return header(seg(["All", "Seen", "Not yet"], 0)) + (
        '<div style="display:flex;gap:16px"><div class="card" style="flex:1;padding:16px 10px;height:606px;overflow:hidden"><div style="display:flex;align-items:center;justify-content:space-between;padding:0 6px 14px"><b style="font:600 21px Fredoka">The Little Beast Behaviour Book</b><b style="font:600 21px Fredoka">%d/%d</b></div>'
        '<div style="display:flex;gap:6px">%s</div></div><div class="thing" style="width:248px;flex:none;padding:14px;height:606px">%s</div></div>' % (len(SEEN), total(), c_sheet(s), card))


def screens_c():
    return [("c1-seen", c_screen("pair:near_miss", "seen")), ("c2-not-yet", c_screen("pair:hedgehog_defence", "not")), ("c3-locked", c_screen("pair:dragon_campfire", "lock"))]
