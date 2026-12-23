# Direction A, the open book. Its front is the cover beside the contents; anything clicked opens
# two facing pages: the list on the left, the page itself on the right. (Read by mock.py.)

def a_front():
    rows = ""
    for cid, nm, about in CHAPTERS:
        n, t = ch_seen(cid), ch_total(cid)
        rows += ('<div style="display:flex;align-items:center;gap:14px;height:47px;padding:0 12px;border-radius:11px;%s">'
                 '<div style="flex:1"><div style="font:600 17px Fredoka">%s</div></div>'
                 '<div style="width:112px;height:7px;border-radius:4px;background:var(--track)"><u style="display:block;height:7px;border-radius:4px;background:var(--accfill);width:%d%%"></u></div>'
                 '<div class="sm" style="width:58px;text-align:right">%d of %d</div><span style="color:var(--ink3)">%s</span></div>'
                 % ("background:var(--thing)" if cid == "friends" else "", nm + ("&ensp;<span class='new'>New</span>" if cid == "friends" else ""), 100 * n // t, n, t, ic("right", 14)))
    faces = "".join(face(s, m, 42) for s, m in FACES)
    tally = {t: sum(1 for v in SEEN.values() if v[0] == t) for t in TIERS}
    stamps = "".join('<span class="pill" style="gap:6px;padding:0 10px;height:30px">%s%s<b style="color:var(--ink)">%d</b></span>' % (badge(t, 14, tally[t] > 0), t.capitalize(), tally[t]) for t in TIERS)
    return header() + (
        '<div style="display:flex;gap:28px"><div style="width:268px;flex:none">%s'
        '<div class="thing" style="margin-top:14px;padding:12px;display:flex;gap:12px;align-items:center">%s<div><div class="xs">Look out for</div><div style="font:600 16px Fredoka">%s</div>'
        '<div class="sm" style="font-size:12.500px;line-height:1.300">%s</div></div></div></div>'
        '<div style="flex:1;min-width:0"><div class="card" style="padding:14px 10px 10px"><div style="padding:0 12px 6px" class="sm">%d of %d pages seen. Each fills in once you have watched it happen on your desk.</div>%s</div>'
        '<div style="margin:16px 2px 8px;font:600 16px Fredoka">Find a page by critter</div><div style="display:flex;gap:7px">%s</div>'
        '<div style="margin:16px 2px 8px;font:600 16px Fredoka">Or by its stamp</div><div style="display:flex;gap:7px;flex-wrap:wrap">%s</div></div></div>'
        % (cover(268, 377), pic("pair:hedgehog_defence", 84, 62, False), name("pair:hedgehog_defence"), "A hedgehog and a kitten out at once.", len(SEEN), total(), rows, faces, stamps))


def a_list(title, ids, sel, seen, tot):
    rows = ""
    for i in ids:
        got = i in SEEN
        lock = i not in PAGES
        rows += ('<div style="display:flex;align-items:center;gap:10px;height:35px;padding:0 10px;border-radius:9px;%scolor:%s;font-weight:%d;font-size:14px">%s<span style="flex:1;white-space:nowrap;overflow:hidden">%s</span>%s</div>'
                 % ("background:var(--navsel);" if i == sel else "", "var(--ink)" if got or i == sel else "var(--ink3)", 800 if got else 700,
                    '<span style="color:var(--acc);display:flex">%s</span>' % ic("lock", 15) if lock else badge(SEEN[i][0] if got else PAGES[i]["tier"], 15, got), name(i), '<span class="new">New</span>' if i in NEW else ""))
    return ('<div style="width:254px;flex:none;padding:16px 12px 12px 14px;background:var(--panel);border-radius:16px 0 0 16px;display:flex;flex-direction:column">'
            '<div style="display:flex;align-items:center;justify-content:space-between;padding:0 2px 10px"><a style="display:flex;gap:4px;align-items:center;font-size:13px">%s Contents</a>'
            '<span style="display:flex;gap:4px;color:var(--ink2)">%s</span></div>'
            '<h3 style="font-size:20px;padding:0 6px">%s</h3><div class="sm" style="padding:3px 6px 10px">%d of %d seen</div>%s<div style="height:10px"></div>%s</div>'
            % (ic("left", 14), "", title, seen, tot, '<div>%s</div>' % seg(["All", "Seen", "Not yet"], 0), rows))


def a_right(inner):
    return ('<div style="flex:1;min-width:0;position:relative;padding:18px 20px 16px 26px;background:linear-gradient(90deg,var(--ground) 0,var(--thing) 26px);border-radius:0 16px 16px 0;display:flex;flex-direction:column">%s</div>' % inner)


def turner(prev, nxt):
    return ('<div style="margin-top:auto;display:flex;justify-content:space-between;padding-top:10px" class="sm"><a style="display:flex;gap:5px;align-items:center">%s %s</a><a style="display:flex;gap:5px;align-items:center">%s %s</a></div>'
            % (ic("left", 14), prev, nxt, ic("right", 14)))


def spread(left, right):
    return header() + '<div style="display:flex;height:606px">%s%s</div>' % (left, right)


def a_found():
    s = "pair:near_miss"
    t, n, first, who = SEEN[s]
    body = ('%s<div style="position:absolute;right:26px;top:212px">%s</div>'
            '<div style="display:flex;margin-top:12px"><span class="bs">%s Watch again</span></div>'
            '<h3 style="margin-top:14px">%s</h3><p class="note" style="margin-top:8px;max-width:400px">%s</p>'
            '<div style="display:flex;gap:40px;margin-top:16px"><div><div class="xs">First seen</div><b>23 Dec, 14:06</b></div><div><div class="xs">Times seen</div><b>%d</b></div><div><div class="xs">Best cast so far</div><b>%s</b></div></div>'
            '<div style="margin-top:18px">%s</div><div class="sm" style="margin-top:7px">For an Epic stamp: see it with an Epic critter, or two Rare ones.</div>%s'
            % (pic(s, 488, 240), stamp(t, first, 108), ic("play", 14), name(s), PAGES[s]["line"], n, "Calico kitten, rabbit", ladder(TIERS[:4], t, 4), turner("The kitten tussle", "Splashing about")))
    return spread(a_list("Friends and rivals", chapter("friends"), s, ch_seen("friends"), 5), a_right(body))


def a_unfound():
    s = "pair:hedgehog_defence"
    body = ('%s<h3 style="margin-top:18px;color:var(--ink2)">%s</h3><div class="sm" style="margin-top:4px">Not seen yet</div>'
            '<div style="margin-top:18px;padding:14px 16px;border-radius:12px;background:var(--panel)"><div style="font:600 15px Fredoka">How to see it</div><div class="sm" style="margin-top:4px;font-size:14px">%s</div></div>'
            '<div style="margin-top:18px">%s</div><div class="sm" style="margin-top:7px">The rarer the critters in it, the better the stamp.</div>%s'
            % (pic(s, 488, 240, False), name(s), PAGES[s]["hint"], ladder(TIERS[:4], None, 4), turner("Splashing about", "Is this seat taken")))
    return spread(a_list("Friends and rivals", chapter("friends"), s, 1, 5), a_right(body))


def a_locked():
    s = "pair:dragon_campfire"
    body = ('%s<div style="display:flex;align-items:center;gap:10px;margin-top:18px"><h3>Campfire</h3><span class="lock">%s Full edition</span></div>'
            '<p class="sm" style="font-size:14px;margin-top:8px;max-width:420px">A page for a dragon and a panda. Dragons only visit in the full edition.</p>'
            '<div style="margin-top:16px"><span class="bp">Get the full edition</span></div>%s'
            % (pic("dragon_campfire", 488, 240, False), ic("lock", 13), turner("The prance", "Lightly toasted")))
    return spread(a_list("Legends", chapter("legends"), s, 0, ch_total("legends")), a_right(body))


def a_critter():
    ids = [i for i in ORDER if any(c.startswith("rabbit") for c in PAGES[i]["cast"])] + ["pair:near_miss", "move:nose_twitch", "move:stand_lookout", "move:stretch", "move:listen"]
    ids = sorted(set(ids), key=ORDER.index)[:12]
    s = "move:nose_twitch"
    t, n, first, who = SEEN[s]
    body = ('%s<div style="position:absolute;right:26px;top:212px">%s</div><div style="display:flex;margin-top:12px"><span class="bs">%s Watch again</span></div>'
            '<h3 style="margin-top:14px">%s</h3><p class="note" style="margin-top:8px;max-width:400px">%s</p>'
            '<div style="display:flex;gap:40px;margin-top:16px"><div><div class="xs">First seen</div><b>4 Dec, 09:41</b></div><div><div class="xs">Times seen</div><b>%d</b></div><div><div class="xs">Best cast so far</div><b>Rabbit</b></div></div>'
            '<div style="margin-top:18px">%s</div><div class="sm" style="margin-top:7px">For a Rare stamp: see a Rare rabbit do it.</div>%s'
            % (pic(s, 488, 240), stamp(t, first, 108), ic("play", 14), name(s), PAGES[s]["line"], n, ladder(TIERS[:3], t, 2), turner("The hunt", "On lookout")))
    return spread(a_list("Rabbits", ids, s, sum(i in SEEN for i in ids), 27), a_right(body))


def screens_a():
    return [("a1-front", a_front()), ("a2-seen", a_found()), ("a3-not-yet", a_unfound()), ("a4-locked", a_locked()), ("a5-by-critter", a_critter())]
