# Direction B, the stamp album: chapters as tabs, a grid of picture cards, and a page that takes
# the whole width. (Read by mock.py.)

def b_card(i):
    got = i in SEEN
    lock = i not in PAGES
    foot = ('<span class="sm" style="font-size:12.500px">Seen %d</span>' % SEEN[i][1]) if got else '<span class="xs">%s</span>' % ("Full edition" if lock else "Not yet seen")
    return ('<div class="thing" style="width:252px;overflow:hidden;position:relative">%s%s<div style="padding:9px 13px 11px"><div style="font:600 15.500px Fredoka;color:%s;white-space:nowrap">%s</div>%s</div></div>'
            % (pic(i, 252, 118, got, "border-radius:0"), '<div style="position:absolute;right:8px;top:80px">%s</div>' % stamp(SEEN[i][0], SEEN[i][2], 62, -9) if got else "", "var(--ink)" if got else "var(--ink2)", name(i), foot))


def b_tabs(on):
    return '<div style="display:flex;gap:7px;margin-bottom:14px">%s</div>' % "".join('<span class="pill%s" style="padding:0 11px">%s&ensp;%d/%d</span>' % (" on" if c[0] == on else "", c[1], ch_seen(c[0]), ch_total(c[0])) for c in CHAPTERS)


def b_front(on="habits"):
    top = ('<div class="card" style="display:flex;gap:20px;align-items:center;margin-bottom:16px;padding:12px 18px">%s<div style="flex:1"><div class="v" style="margin:0 0 6px">%d of %d seen</div>'
           '<div class="sm">Everything the critters do, stamped once you have watched it happen.</div></div><div style="display:flex;gap:8px">%s</div></div>'
           % (cover(74, 104), len(SEEN), total(), "".join('<span style="text-align:center;width:62px" class="xs">%s<br><b style="font-size:15px;color:var(--ink)">%d</b><br>%s</span>' % (badge(t, 20, any(v[0] == t for v in SEEN.values())), sum(v[0] == t for v in SEEN.values()), t.capitalize()) for t in TIERS)))
    return header(seg(["All", "Seen", "Not yet"], 0)) + top + b_tabs(on) + '<div style="display:grid;grid-template-columns:repeat(3,252px);gap:14px 16px">%s</div>' % "".join(b_card(i) for i in chapter(on)[:9])


def b_page(s, got=True, lock=False):
    head = '<div style="display:flex;justify-content:space-between;margin:-2px 0 12px" class="sm"><a style="display:flex;gap:4px;align-items:center">%s %s</a><span style="display:flex;gap:14px"><a>Previous</a><a>Next</a></span></div>' % (ic("left", 14), "All of this chapter")
    if lock:
        low = '<div style="display:flex;gap:10px;align-items:center"><h3>Campfire</h3><span class="lock">%s Full edition</span></div><p class="sm" style="font-size:14px;margin:8px 0 16px">A page for a dragon and a panda. Dragons only visit in the full edition.</p><span class="bp">Get the full edition</span>' % ic("lock", 13)
        return header() + head + pic("dragon_campfire", 788, 330, False) + '<div style="padding:18px 4px">%s</div>' % low
    p = PAGES[s]
    if not got:
        low = '<h3 style="color:var(--ink2)">%s</h3><p class="sm" style="font-size:14px;margin:8px 0 16px"><b style="color:var(--ink)">Not yet seen.</b> %s</p>%s' % (p["name"], p["hint"], ladder(TIERS[:4], None, 4))
        return header() + head + pic(s, 788, 330, False) + '<div style="padding:18px 4px">%s</div>' % low
    t, n, first, who = SEEN[s]
    low = ('<div style="display:flex;gap:26px;align-items:flex-start"><div style="flex:1"><h3>%s</h3><p class="note" style="margin:8px 0 14px">%s</p><span class="bs">%s Watch again</span></div>'
           '<div style="width:300px" class="sm">First seen <b style="color:var(--ink)">%s</b>, and <b style="color:var(--ink)">%d</b> times in all. The best cast was %s.<div style="margin-top:14px">%s</div></div></div>' % (p["name"], p["line"], ic("play", 14), first, n, who, ladder(TIERS[:4], t, 4)))
    return header() + head + '<div style="position:relative">%s<div style="position:absolute;right:28px;bottom:-34px">%s</div></div>' % (pic(s, 788, 330), stamp(t, first, 116)) + '<div style="padding:22px 4px">%s</div>' % low


def screens_b():
    return [("b1-front", b_front()), ("b2-seen", b_page("pair:near_miss")), ("b3-not-yet", b_page("pair:hedgehog_defence", False)), ("b4-locked", b_page("", False, True)), ("b5-friends", b_front("friends"))]
