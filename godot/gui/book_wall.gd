extends "res://gui/book_page.gd"
## The Behaviour Book as a wall of picture cards, one to a page, every one a
## still of its scene (book_picture.gd) that plays while the pointer is on it.
## A click opens the page itself, the size of the wall.
##
## Over the wall are the ways to cut it down: a chapter, a critter, seen or
## not, a stamp, typed words. With none of them it opens on what is new, then
## what the critters now on the desk could do, then every chapter in turn.
##
## The pages, their words, stamps and replays are book_page.gd's. Like its
## list, only the cards that show are ever built, so 400 open as fast as 40.

const Picture := preload("res://gui/book_picture.gd")

const GAP := 12
const TITLE := 34                  # px a group's name takes
const AFTER := 10                  # and what is left clear under a group
const FACE := 38
const NOW := "You could see now"

var _across := 4                   # cards to a row
var _tall := 146                   # px a card is high
var _room := 772.0                 # px they have across, the scroll bar left out
var _sc: ScrollContainer = null
var _now_for := []                 # who was out when "You could see now" was last laid out
var _hot: Control = null           # the card the pointer is on, whose scene plays


func _init(window: Window) -> void:
	super(window)
	stage_size = Vector2(736, 250)
	spare = 230.0


func turn_to(page: String) -> void:
	super(page)
	by = {}


func open_list(what: Dictionary) -> void:
	by = what.duplicate()
	if by.get("seen", "") == "new":
		by = {"ids": _in_list().map(func(p): return p.id)}   # the list stands while each is looked at
	id = ""
	_list_y = 0
	w.rebuild(false)


func let_go() -> void:
	_hot = null
	super()


# ------------------------------------------------------------ the wall

func _front() -> Control:
	var v := K.vbox(10)
	v.custom_minimum_size.y = HIGH + EDGE
	v.add_child(_chapters())
	v.add_child(_filters())
	v.add_child(_wall())
	return v


func _top() -> Control:
	var h: Control = super()
	if id == "" or not _opens():
		var gap := Control.new()
		gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(gap)
		_field = K.text_field(by.get("words", ""), "Find a page", 40, func(t: String):
			if by.keys() != ["words"] and _asked():   # Find looks in the whole book, whatever was picked
				by = {"words": t}
				w.rebuild.call_deferred(false)
				return
			by = {"words": t} if t != "" else {}
			_list_y = 0
			_lay_lines(_in_list())
			_sc.scroll_vertical = 0
			_show_lines(0))
		_field.custom_minimum_size.x = 190
		_field.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_field.text_submitted.connect(func(_t):   # Enter opens the first of them
			var now := _in_list()
			if not now.is_empty() and by.get("words", "") != "":
				_open(now[0].id))
		h.add_child(_field)
	return h


func _opens() -> bool:
	# Whether a page takes the wall's place.
	return true


func _open(page: String) -> void:
	id = page
	w.rebuild(false)


func _ask(what: String, of: String) -> void:
	# One of the ways to cut the wall down, put on or taken off. "Every page"
	# takes all of them off; what was typed, or picked where it no longer
	# shows, never stays behind unseen.
	by.erase("words")
	by.erase("ids")
	if not _stamps_show() and what != "stamp":
		by.erase("stamp")
	if what == "chapter" and of == "":
		by = {}
	elif of == "":
		by.erase(what)
	else:
		by[what] = of
	_list_y = 0
	w.rebuild(false)


func _stamps_show() -> bool:
	# Whether the stamp asked for can be seen, and changed, beside the others.
	return false


func _chapters() -> Control:
	var h := HFlowContainer.new()
	h.add_theme_constant_override("h_separation", 5)
	h.add_theme_constant_override("v_separation", 6)
	for ch in [["", "Every page"]] + Book.CHAPTERS:
		var b := K.chip(ch[1], by.get("chapter", "") == ch[0] if ch[0] != "" else not _asked(), func(): _ask("chapter", ch[0]))
		b.set_meta("book", "chapter:" + ch[0])
		for k in ["normal", "hover", "pressed"]:   # all seven on one line
			var snug: StyleBox = b.get_theme_stylebox(k).duplicate()
			snug.content_margin_left = 10
			snug.content_margin_right = 10
			b.add_theme_stylebox_override(k, snug)
		h.add_child(b)
	return h


func _seen_or_not() -> Control:
	var kinds := ["", "seen", "not"]
	var s := K.seg(["All", "Seen", "Not seen"], maxi(0, kinds.find(by.get("seen", ""))), func(i): _ask("seen", kinds[i]))
	for i in 3:
		s.get_child(0).get_child(i).set_meta("book", "pick:%d" % i)
	return s


func _filters() -> Control:
	var h := K.hbox(12)
	var faces := HFlowContainer.new()
	faces.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	faces.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	faces.add_theme_constant_override("h_separation", 4)
	faces.add_theme_constant_override("v_separation", 4)
	for sp in _kinds():
		faces.add_child(_small_face(sp))
	h.add_child(faces)
	h.add_child(_seen_or_not())
	return h


func _kinds() -> Array:
	return Species.DATA.keys().filter(func(sp): return Book.pages().any(func(p): return Book.can_be_in(p, sp)))


func _small_face(sp: String) -> Button:
	var c := K.c
	var on: bool = by.get("critter", "") == sp
	var b := _row_button(on, FACE)
	b.custom_minimum_size.x = FACE
	b.add_theme_stylebox_override("normal", K.box(c.chip_sel if on else c.surface, 11, c.acc_ink if on else c.surface, 2))
	b.tooltip_text = "Every critter" if on else "What the %s does" % Collection.species_name(sp).to_lower()
	b.set_meta("book", "face:" + sp)
	var view := CritterView.make(sp, 34, 34, 0.3, "sit", false, -1, [], true, {}, _colour(sp))
	if not _met(sp):
		view.material = Light.shadow(_dusk())
	_lay(b, view, 2)
	b.pressed.connect(func(): _ask("critter", "" if on else sp))
	return b


func _wall() -> Control:
	_sc = ScrollContainer.new()
	_sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_sc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_sc.follow_focus = true
	_rows = Control.new()
	_rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_bar(_sc)
	var m := K.margins(_rows, 0, 0, 10, 0)
	m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_sc.add_child(m)
	_lay_lines(_in_list())
	_settle(_sc, _list_y)
	var sc := _sc
	sc.get_v_scroll_bar().value_changed.connect(func(y):
		_list_y = int(y)
		_show_lines(_list_y))
	sc.resized.connect(func():
		if sc.size.y > 0.0 and sc.size.y != _view:
			_view = sc.size.y
			_settle(sc, _list_y))
	return _sc


# ------------------------------------------------------------ what is on it

func _asked() -> bool:
	return by.values().any(func(x): return not x in ["", []])


func _groups(found: Array) -> Array:
	# [name, what is said beside it, its pages, what its button asks for].
	var out := []
	var words: String = by.get("words", "")
	if words != "":
		var named := found.filter(func(p): return Book.named(p, words))
		var rest := found.filter(func(p): return not p in named)
		if not named.is_empty():
			out.append(["In the name", _of_n(named.size()), named, {}])
		if not rest.is_empty():
			out.append(["Other matches" if not named.is_empty() else "Found", _of_n(rest.size()), rest, {}])
		return out
	if not _asked():
		var fresh := found.filter(func(p): return seen().get(p.id, {}).get("new", false) == true)
		if not fresh.is_empty():
			out.append(["New", "" if fresh.size() <= _few() else "%d of them" % fresh.size(), fresh.slice(0, _few()), {"seen": "new"} if fresh.size() > _few() else {}])
		var now := _could_now()
		if not now[1].is_empty():
			out.append([now[0], now[2], now[1], {}])
	for ch in Book.CHAPTERS:
		var of := found.filter(func(p): return p.chapter == ch[0])
		if of.is_empty():
			continue
		var cut: bool = not _asked() and found.size() > LONG and of.size() > _most()
		out.append([ch[1], _tally(ch[0], of), of.slice(0, _most()) if cut else of, {"chapter": ch[0]} if cut else {}])
	return out


func _few() -> int:
	return _across


func _most() -> int:
	# Pages of a chapter shown on the whole wall, once the book is a long one.
	return _across * 2


static func _of_n(n: int) -> String:
	return "%d page%s" % [n, "" if n == 1 else "s"]


func _tally(chapter: String, of: Array) -> String:
	if by.has("stamp") or by.has("ids"):
		return _of_n(of.size())
	var ask := by.duplicate()
	ask.erase("seen")
	ask["chapter"] = chapter
	var all := Book.find(seen(), ask)
	var mine := all.filter(func(p): return not _beyond(p))
	var got := mine.filter(func(p): return seen().has(p.id)).size()
	if mine.is_empty():
		return "in the full edition"
	return "%d of %d seen" % [got, mine.size()] + (", %d in the full edition" % (all.size() - mine.size()) if all.size() > mine.size() else "")


func _could_now() -> Array:
	# [name, pages, who is out]: unseen pages the critters on the desk could do
	# at this moment, those for two first; else ones to look out for.
	_coming_kinds = {}
	if not w.main.economy.seen_log_enabled:
		return ["", [], ""]
	var left := Book.find(seen(), {"seen": "not"}).filter(func(p): return p.chapter != "yours" and not _beyond(p) and _held_up(p).is_empty())
	var out := _now_out()
	_now_for = [out, w.main.paused]
	var now := left.filter(func(p): return not Book.could(p, out).is_empty())
	if not now.is_empty():
		now = now.filter(func(p): return p.who.size() > 1) + now.filter(func(p): return p.who.size() == 1)
		return [NOW, now.slice(0, _few()), _who_is_out(out)]
	var known := left.filter(func(p): return p.who.all(func(side): return side.any(func(sp): return _met(sp) and _comes(sp))))
	if known.is_empty():
		known = left
	known = known.filter(func(p): return p.points == 0)
	return ["To look out for", known.slice(0, _few()), ""]


func _now_out() -> Array:
	return [] if w.main.paused else out_now()


static func _who_is_out(out: Array) -> String:
	if out.size() <= 2:
		return out_text(out)
	return "%s critters are out." % ["Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"][mini(out.size() - 3, 7)]


func _lay_lines(found: Array) -> void:
	# Where every card stands. Only those that show are built (_show_lines).
	_lines = []
	_up = {}
	if not is_instance_valid(_rows):
		return
	for r in _rows.get_children():
		_rows.remove_child(r)
		r.queue_free()
	var y := 0
	if not _asked():
		_lines.append({"y": 0, "high": _sum_high(), "sum": true})
		y = _sum_high() + AFTER
	elif by.get("words", "") == "":
		_lines.append({"y": 0, "high": TITLE + 6, "told": found.size()})
		y = TITLE + 6 + AFTER
	var of := _groups(found)
	if _across == 4 and of.size() > 1 and of[0][0] == "New" and of[1][2].any(func(p): return not seen().has(p.id)) and of[0][2].size() <= 2:
		# One or two new pages leave room beside them for those to see next.
		var n: int = of[0][2].size()
		var step := (_room + GAP) / _across
		_lines.append({"y": y, "high": TITLE, "head": of[0][0], "note": "", "ask": {}, "x": 0, "wide": step * n - GAP})
		_lines.append({"y": y, "high": TITLE, "head": of[1][0], "note": of[1][1], "ask": {}, "x": step * n, "wide": step * (_across - n) - GAP})
		y = _lay_group(of[0][2] + of[1][2].slice(0, _across - n), y + TITLE, true) + AFTER
		of = of.slice(2)
	for g in of:
		_lines.append({"y": y, "high": TITLE, "head": g[0], "note": g[1], "ask": g[3]})
		y = _lay_group(g[2], y + TITLE, g[0] == NOW) + AFTER
	if found.is_empty():
		var top := y
		var why := "No page like that. Try a critter, or what it does." if by.get("words", "") != "" else "None left here." if by.get("seen", "") == "not" else "None yet."
		var say := K.margins(UI.wrap(why, 15, K.c.ink2, 460), 4, 12, 0, 0)
		say.position.y = top
		_rows.add_child(say)
		y += 80
	_rows.custom_minimum_size.y = y


func _lay_group(pages: Array, y: int, now := false) -> int:
	var wide := floorf((_room - GAP * (_across - 1)) / _across)
	for i in pages.size():
		_lines.append({"y": y + (i / _across) * (_tall + GAP), "high": _tall, "x": (i % _across) * (wide + GAP), "wide": wide, "page": pages[i], "now": now})
	return y + ceili(float(pages.size()) / _across) * (_tall + GAP)


func _line(l: Dictionary) -> Control:
	var n: Control
	if l.has("page"):
		n = _card(l.page, l.wide, l.get("now", false))
		n.position = Vector2(l.x, l.y)
		n.size = Vector2(l.wide, l.high)
		return n
	n = _sum() if l.has("sum") else _told(l.told) if l.has("told") else _title(l)
	if l.has("x"):
		n.position = Vector2(l.x, l.y)
		n.size = Vector2(l.wide, l.high)
		return n
	n.set_anchors_preset(Control.PRESET_TOP_WIDE)
	n.offset_top = l.y
	n.offset_bottom = l.y + l.high
	return n


func _told(n: int) -> Control:
	# What the wall was cut down to, in words, and the way back to all of it.
	var c := K.c
	var says := []
	if by.has("ids"):
		says.append("New pages")
	if by.get("stamp", "") != "":
		says.append("%s stamps" % str(by.stamp).capitalize())
	if by.get("critter", "") != "":
		says.append(Collection.species_name(by.critter))
	if by.get("chapter", "") != "":
		says.append(Book.chapter_name(by.chapter))
	if by.get("seen", "") in ["seen", "not"]:
		says.append("seen" if by.seen == "seen" else "not seen yet")
	var h := K.hbox(10)
	h.add_child(UI.label(", ".join(says), 15, c.ink, 800))
	h.add_child(UI.label(_of_n(n), 13, c.ink2, 700))
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(gap)
	var all := K.button("Show every page", "bq", "close", true, func(): _ask("chapter", ""))
	all.set_meta("book", "every")
	h.add_child(all)
	return K.margins(h, 2, 0, 0, 4)


func _title(l: Dictionary) -> Control:
	var c := K.c
	var h := K.hbox(10)
	h.add_child(UI.label(l.head, 17, c.ink, 600, true))
	var note := UI.label(l.note, 13, c.ink2, 700)
	h.add_child(K.margins(note, 0, 3, 0, 0))
	if not l.ask.is_empty():
		var gap := Control.new()
		gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(gap)
		var all := K.button("Show all %d" % Book.find(seen(), l.ask).size(), "bq", "right", true, func(): open_list(l.ask))
		all.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		h.add_child(all)
	return K.margins(h, 2, 0, 0, 4)


func _sum_high() -> int:
	return 84


func _sum() -> Control:
	# How far through the book the player is, and the stamps they have.
	var c := K.c
	var all := Book.pages()
	var got := Book.find(seen(), {"seen": "seen"}).size()
	var shut := all.filter(_beyond).size()
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", K.box(c.surface, 16))
	var h := K.hbox(16)
	var small := Control.new()   # the book itself, a third of its size
	small.custom_minimum_size = Vector2(54, 68)
	small.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var cover := _cover()
	cover.scale = Vector2(0.25, 0.25)
	small.add_child(cover)
	_through(small)
	h.add_child(small)
	var v := K.vbox(2)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_child(UI.label("%d of %d pages seen" % [got, all.size() - shut] if got > 0 else "No pages seen yet", 20, c.ink, 600, true))
	var how := "Pages fill in while you are at your PC." if got > 0 else "Each new thing your critters do fills in a page, as long as you are at your PC."
	if not w.main.economy.seen_log_enabled:
		how = "Nothing new goes in: Record what you meet is off, in Settings, App."
	v.add_child(UI.label(how, 13, c.ink2, 600))
	h.add_child(v)
	if got > 0:
		h.add_child(_stamps())
	card.add_child(K.margins(h, 14, 0, 14, 0))
	return card


func _stamps() -> Control:
	# The five stamps and how many of each: a click shows those pages.
	var c := K.c
	var h := K.hbox(2)
	h.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	for t in Book.TIERS:
		var n := Book.find(seen(), {"stamp": t}).size()
		var b := _row_button(by.get("stamp", "") == t, 60)
		b.custom_minimum_size.x = 66
		var v := K.vbox(0)
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		v.add_child(UI.icon(Icons.badge(t, 18, Palette.tier(t, w.dark).fill, c.badge_line) if n > 0 else Icons.badge(t, 18, c.surface, Palette.tier(t, w.dark).ink, true)))
		for line in [[str(n), 14, c.ink], [t.capitalize(), 11, c.ink2]]:
			var l := UI.label(line[0], line[1], line[2], 800 if line[1] > 12 else 700)
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			v.add_child(l)
		_lay(b, v, 0)
		if n == 0:
			b.disabled = true
			b.mouse_default_cursor_shape = Control.CURSOR_ARROW
			b.add_theme_stylebox_override("disabled", StyleBoxEmpty.new())
		b.tooltip_text = "" if n == 0 else "The pages with %s stamp" % UI.a(t.capitalize())
		b.pressed.connect(func(): _ask("stamp", t))
		h.add_child(b)
	return h


func _card(p: Dictionary, wide: float, now := false) -> Button:
	var c := K.c
	var got: bool = seen().has(p.id)
	var shut := _beyond(p)
	var b := _row_button(false, _tall)
	b.clip_contents = false
	for s in [["normal", c.thing], ["hover", c.nav_sel], ["pressed", c.nav_sel]]:
		b.add_theme_stylebox_override(s[0], K.box(s[1] if got else c.surface if s[0] == "normal" else c.nav_h, 14))
	b.add_theme_stylebox_override("focus", K.box(Color.TRANSPARENT, 14, c.acc_ink, 2))
	b.set_meta("book", "page:" + str(p.id))
	var pic := Vector2(wide, _tall - 48)
	var well := PanelContainer.new()
	well.custom_minimum_size = pic
	Light.put(well, w.dark, 14, true, "stage")
	if not got:
		well.get_child(0).modulate.a = 0.35
	var who := _players(p, got)
	if now and not got and not Book.could(p, _now_out()).is_empty():   # the ones on the desk, about to do it
		who = Book.could(p, _now_out()).map(func(sp): return [sp, "", _colour(sp)])
	if not who.is_empty():
		well.add_child(Picture.make(p, who, got, _dusk(), pic, w.content_scale_factor))
	well.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	b.add_child(well)
	var v := K.vbox(0)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.offset_left = 11
	v.offset_right = -8
	v.offset_top = pic.y + 4
	var name := UI.label(p.name, 14, c.ink if got else c.ink2, 800)
	name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	name.custom_minimum_size.x = wide - 19
	name.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(name)
	var under := K.hbox(6)
	if shut:
		under.add_child(UI.icon(Icons.line("lock", 13, c.acc_ink)))
	var times := int(seen()[p.id].get("count", 1)) if got else 0
	var says := UI.label("Full edition" if shut else "Seen %d time%s" % [times, "" if times == 1 else "s"] if got else "Not seen yet", 12, c.acc_ink if shut else c.ink2, 600)
	under.add_child(says)
	if got and seen()[p.id].get("new", false) == true:
		under.add_child(_new_chip())
	v.add_child(under)
	b.add_child(v)
	if got:
		var s := Stamp.make(Book.tier_of(int(seen()[p.id].best)), "", 40.0)
		s.position = Vector2(wide - 46, pic.y - 34)
		b.add_child(s)
	_through(well)
	_through(v)
	b.pressed.connect(func(): _open(p.id))
	if got:
		b.mouse_entered.connect(func(): _warm(b, well, p, who, pic))
		b.mouse_exited.connect(func(): _cool(b))
	return b


func _warm(b: Control, well: Control, p: Dictionary, who: Array, pic: Vector2) -> void:
	# The pointer rests on a card: its scene plays in it.
	_hot = b
	await b.get_tree().create_timer(0.2).timeout
	if _hot != b or not is_instance_valid(well) or not Stage.ready_for(who):
		return
	if is_instance_valid(stage):
		stage.queue_free()
	stage = Stage.make(p.act, who, int(pic.x), int(pic.y), p.who.size() > 1)
	stage.ready.connect(stage.play)
	well.add_child(stage)
	for ch in well.get_children():
		if ch.get_script() == Picture:
			ch.visible = false


func _cool(b: Control) -> void:
	if _hot != b:
		return
	_hot = null
	if id != "" and _opens():
		return
	if is_instance_valid(stage):
		for ch in stage.get_parent().get_children():
			if ch.get_script() == Picture:
				ch.visible = true
		stage.queue_free()
	stage = null


# ------------------------------------------------------------ one page

func _spread() -> Control:
	var card := PanelContainer.new()
	card.custom_minimum_size.y = HIGH
	card.add_theme_stylebox_override("panel", K.box(K.c.thing, 16))
	var v := K.vbox(8)
	var back := K.button("All pages" if not _asked() else "Back to the pages", "bq", "left", true, func():
		id = ""
		w.rebuild(false))
	back.set_meta("book", "contents")
	back.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(K.margins(back, -14, 0, 0, 0))
	var inner := _page(Book.page(id)) if Book.has(id) else _none()
	inner.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(inner)
	card.add_child(K.margins(v, 26, 10, 26, 12))
	return card


func _recount() -> void:
	pass   # each group says its own


func tend(delta: float) -> void:
	super(delta)
	if (id != "" and _opens()) or _asked() or not is_instance_valid(_rows):
		return
	if _now_for != [_now_out(), w.main.paused] and _hot == null:
		_lay_lines(_in_list())
		_show_lines(_list_y)
