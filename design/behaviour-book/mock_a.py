# Direction A, the open book (picked). Its front is the cover beside the contents; anything clicked
# opens two facing pages: the list on the left, the page itself on the right. (Read by mock.py.)
# Second round: README.md says what the first-time players got stuck on and what changed.

ICONS["find"] = '<circle cx="7.5" cy="7.5" r="4.5"/><path d="M11 11l3.5 3.5"/>'
FIELD = ('<span style="display:flex;align-items:center;gap:8px;height:36px;padding:0 12px;border-radius:12px;background:var(--track);color:var(--ink2);'
         'font-size:14px;font-weight:600;%s">%s%s</span>')


def a_front(seen=None, whole=None):
    """seen, whole: figures for a bigger book, to see the front hold up (a7)."""
    k = 1 if whole is None else whole / total()
    rows = ""
    for cid, nm, about in CHAPTERS:
        n, t = round(ch_seen(cid) * k), round(ch_total(cid) * k)
        rows += ('<div style="display:flex;align-items:center;gap:14px;height:39px;padding:0 12px">'
                 '<div style="flex:1;font:600 17px Fredoka">%s</div>'
                 '<div style="width:104px;height:7px;border-radius:4px;background:var(--track)"><u style="display:block;height:7px;border-radius:4px;background:var(--accfill);width:%d%%"></u></div>'
                 '<div class="sm" style="width:66px;text-align:right">%d of %d</div><span style="color:var(--ink2)">%s</span></div>'
                 % (nm + ("&ensp;<span class='new'>New</span>" if cid == "friends" else "&ensp;<span class='lock' style='font:800 11px Nunito'>%s 6 in the full edition</span>" % ic("lock", 11) if cid == "legends" and whole is None else ""), 100 * n // t, n, t, ic("right", 14)))
    got, of = seen or len(SEEN), whole or total()
    names = {"golden_kitten": "Golden kitten"}
    faces = "".join('<span style="width:71px;text-align:center">%s<div style="font-size:12px;font-weight:700;margin-top:2px;line-height:1.1;color:var(--ink%s)">%s</div></span>'
                    % (face(s, m, 56), "" if m else "2", names.get(s, s.capitalize())) for s, m in FACES)
    tally = {t: round(k * sum(1 for v in SEEN.values() if v[0] == t)) for t in TIERS}
    pill = '<span class="pill" style="gap:6px;padding:0 11px;height:32px;white-space:nowrap;color:var(--ink)">%s</span>'
    ways = pill % "New&ensp;<b>1</b>" + pill % ("Not seen&ensp;<b>%d</b>" % (of - got))
    stamps = "".join(pill % ("%s%s&ensp;<b>%d</b>" % (badge(t, 14, tally[t] > 0), t.capitalize(), tally[t])) for t in TIERS)
    ways = '<span style="display:flex;gap:7px">%s</span><span style="flex:1"></span><b class="sm" style="align-self:center">Stamps</b><span style="display:flex;gap:7px">%s</span>' % (ways, stamps)
    return header() + (
        '<div style="display:flex;gap:24px"><div style="width:216px;flex:none;display:flex;flex-direction:column;justify-content:space-between">%s'
        '<div class="bs" style="width:100%%;justify-content:center;box-sizing:border-box">Open the book</div></div>'
        '<div style="flex:1;min-width:0"><div class="card" style="padding:12px 10px 8px"><div style="display:flex;align-items:center;justify-content:space-between;padding:0 4px 8px 12px"><div><b style="font:600 17px Fredoka">%d of %d pages seen</b>'
        '<div class="sm">Each fills in once you watch it happen.</div></div></div>%s</div></div></div>'
        '<div style="display:flex;gap:7px;margin-top:14px">%s</div>'
        '<div class="card" style="margin-top:14px;padding:12px 12px 10px"><div style="margin:0 0 8px 6px;font:600 17px Fredoka">What each critter does</div><div style="display:flex;gap:5px">%s</div></div>'
        '<div class="card" style="margin-top:12px;padding:9px 14px 9px 10px;display:flex;gap:14px;align-items:center">%s<div style="flex:1"><div class="sm" style="font-size:12px">You could see this now</div>'
        '<div style="font:600 17px Fredoka">%s</div></div><div class="sm" style="font-size:14px">%s</div><span style="color:var(--ink2)">%s</span></div>'
        % (cover(212, 268), got, of, rows, ways, faces,
           pic("pair:stare_contest", 84, 50, False), name("pair:stare_contest"), "The kitten and the otter are both out.", ic("right", 14)))


def a_list(title, groups, sel, says, on=0, filters=True, bar=None):
    """groups: [(heading or "", [ids])]; bar: (top, height) of a scroll bar, parts of the list."""
    rows = ""
    for head, ids in groups:
        if head:
            rows += '<div style="font-size:12px;font-weight:800;color:var(--ink2);padding:9px 8px 3px">%s</div>' % head
        for i in ids:
            got, lock = i in SEEN, i not in PAGES
            mark = '<span style="color:var(--ink2);display:flex">%s</span>' % ic("lock", 15) if lock else badge(SEEN[i][0] if got else PAGES[i]["tier"], 15, got)
            rows += ('<div style="display:flex;align-items:center;gap:9px;height:34px;padding:0 8px;border-radius:9px;%scolor:var(--ink%s);font-weight:%d;font-size:14px">%s'
                     '<span style="flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">%s</span></div>'
                     % ("background:var(--navsel);" if i == sel else "", "" if got or i == sel else "2", 800 if got else 600, mark, name(i)))
    thumb = "" if bar is None else '<i style="position:absolute;right:0;top:%d%%;height:%d%%;width:6px;border-radius:3px;background:var(--navsel)"></i>' % bar
    return ('<div style="width:262px;box-sizing:border-box;flex:none;padding:12px 8px 12px 12px;background:var(--panel);border-radius:16px 0 0 16px;display:flex;flex-direction:column">'
            '<a style="display:flex;gap:4px;align-items:center;font-size:13px;height:28px">%s Contents</a>'
            '<h3 style="font-size:20px;padding:6px 6px 0">%s</h3><div class="sm" style="padding:3px 6px 9px">%s</div>%s%s'
            '<div style="position:relative;flex:1;overflow:hidden;margin-top:8px;padding-right:%dpx">%s%s</div></div>'
            % (ic("left", 14), title, says, '<div style="margin-bottom:8px">%s</div>' % seg(["All", "Seen", "Not yet"], on) if filters else "",
               FIELD % ("", ic("find", 15), "Find a page"), 12 if bar else 0, rows, thumb))


def a_right(inner):
    return '<div style="flex:1;min-width:0;padding:18px 22px 14px;background:linear-gradient(90deg,var(--ground) 0,var(--thing) 22px);border-radius:0 16px 16px 0;display:flex;flex-direction:column">%s</div>' % inner


def turner(at, of):
    return ('<div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;padding-top:8px" class="sm"><span class="bs" style="height:32px">%s Previous</span><span>Page %d of %d</span><span class="bs" style="height:32px">Next %s</span></div>'
            % (ic("left", 14), at, of, ic("right", 14)))


def spread(left, right):
    return header() + '<div style="display:flex;height:612px">%s%s</div>' % (left, right)


def a_next(tier, says):
    return '<div style="display:flex;gap:10px;align-items:center;margin-top:16px;padding:10px 14px;border-radius:12px;background:var(--panel);font-size:14px;font-weight:600">%s<span>%s</span></div>' % (badge(tier, 18, False).replace("var(--ink3)", INK[tier]), says)


def a_seen_page(s, first, who, tier, says, at, of):
    t, n, day, _ = SEEN[s]
    facts = "".join('<div><div class="xs" style="color:var(--ink2)">%s</div><b style="font-size:14px">%s</b></div>' % f for f in (("First seen", first), ("Times seen", n), ("Best sighting", who)))
    return a_right('%s<div style="display:flex;gap:12px;margin-top:14px"><div style="flex:1"><h3>%s</h3><p class="note" style="margin-top:7px;max-width:350px">%s</p>'
                   '<span class="bs" style="margin-top:11px;height:34px">%s Watch again</span></div>%s</div>'
                   '<div style="display:flex;gap:34px;margin-top:14px">%s</div>%s%s'
                   % (pic(s, 482, 262), name(s), PAGES[s]["line"], ic("play", 14), stamp(t, day, 112), facts, a_next(tier, says), turner(at, of)))


def a_found():
    s = "pair:near_miss"
    return spread(a_list("Friends and rivals", [("", chapter("friends"))], s, "%d of 5 seen" % ch_seen("friends")),
                  a_seen_page(s, "23 Dec", "Calico kitten and rabbit", "epic", "For an Epic stamp, see it with an Epic critter or two Rare ones.", 2, 5))


def a_unseen_page(s, at, of):
    return a_right('%s<h3 style="margin-top:16px">%s</h3><div class="sm" style="margin-top:3px">Not seen yet</div>'
                   '<div style="margin-top:13px;padding:12px 15px;border-radius:12px;background:var(--panel)"><b style="font-size:14px">How to see it</b><div style="margin-top:3px;font-size:14px;font-weight:600">%s</div></div>%s%s'
                   % (pic(s, 482, 322, False), name(s), PAGES[s]["hint"], a_next("legendary", "The rarer the critters in it, the better its stamp: up to Legendary."), turner(at, of)))


def a_unfound():
    s = "pair:hedgehog_defence"
    return spread(a_list("Friends and rivals", [("", chapter("friends"))], s, "1 of 5 seen"), a_unseen_page(s, 4, 5))


def a_locked():
    ids = chapter("legends")
    body = ('%s<div style="display:flex;align-items:center;gap:10px;margin-top:16px"><h3>Campfire</h3><span class="lock">%s Full edition</span></div>'
            '<p style="font-size:14px;font-weight:600;margin-top:8px;max-width:440px">A dragon and a panda are in this one. The dragon only visits in the full edition.</p>'
            '<div style="margin-top:14px"><span class="bp">Get the full edition</span></div>%s'
            % (pic("dragon_campfire", 482, 322, False), ic("lock", 13), turner(2, len(ids))))
    return spread(a_list("Legends", [("", ids)], "pair:dragon_campfire", "0 of %d seen" % len(ids)), a_right(body))


RABBIT = ["move:stretch", "move:yawn", "move:sit_and_look", "move:nap", "move:groom", "move:listen", "move:nose_twitch", "move:stand_lookout",
          "pair:sniff", "pair:play_bow", "pair:sit_together", "pair:near_miss"]


def by_chapter(ids):
    return [(nm, [i for i in ids if PAGES.get(i, {"chapter": "legends"})["chapter"] == cid]) for cid, nm, _ in CHAPTERS if any(PAGES.get(i, {"chapter": "legends"})["chapter"] == cid for i in ids)]


def a_critter():
    s = "move:nose_twitch"
    return spread(a_list("Rabbit", by_chapter(RABBIT), s, "9 of 23 seen", bar=(0, 55)),
                  a_seen_page(s, "4 Dec", "Rabbit", "rare", "For a Rare stamp, see a Rare critter do it.", 9, 23))


def a_missing():
    """A book of 312 pages: everything not seen yet, under its chapters."""
    ids = [i for i in ORDER if i not in SEEN]
    s = "move:tail_swish" if "move:tail_swish" in ids else ids[1]
    return spread(a_list("Every page", by_chapter(ids), s, "91 of 312 seen", on=2, bar=(0, 9)), a_unseen_page(s, 2, 221))


def screens_a():
    return [("a1-front", a_front()), ("a2-seen", a_found()), ("a3-not-yet", a_unfound()), ("a4-locked", a_locked()), ("a5-by-critter", a_critter()),
            ("a6-front-at-312", a_front(91, 312)), ("a7-not-seen-at-312", a_missing())]
