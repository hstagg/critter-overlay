extends "res://gui/book_album.gd"
## The Behaviour Book as a tick list: every page a line, in three columns under
## its chapter, ticked with the stamp it has. The page a line is of opens beside
## the list, its scene playing, and the list stays where it is.
##
## The ways to cut it down, the groups and the building of only what shows are
## book_album.gd's.

const SIDE := 256.0                # px the open page has
const LINE := 27


func _init(window: Window) -> void:
	super(window)
	fronted = false
	_across = 3
	_tall = LINE
	_room = 788.0 - SIDE - 12.0 - 26.0
	spare = 230.0
	stage_size = Vector2(SIDE - 28.0, 138)


func _opens() -> bool:
	return false


func _front() -> Control:
	return _both()


func _spread() -> Control:
	return _both()


func open_list(what: Dictionary) -> void:
	var at := id
	super(what)
	if at != "":
		id = at
		w.rebuild(false)


func _both() -> Control:
	var c := K.c
	var v := K.vbox(10)
	v.custom_minimum_size.y = HIGH + EDGE
	v.add_child(_chapters())
	v.add_child(_filters())
	var h := K.hbox(12)
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var list := PanelContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_stylebox_override("panel", K.box(c.surface, 16))
	list.add_child(K.margins(_wall(), 10, 10, 6, 10))
	h.add_child(list)
	var side := PanelContainer.new()
	side.custom_minimum_size.x = SIDE
	side.add_theme_stylebox_override("panel", K.box(c.thing, 16))
	side.add_child(K.margins(_side(Book.page(id)) if Book.has(id) else _start(), 14, 14, 14, 12))
	h.add_child(side)
	v.add_child(h)
	return v


func _filters() -> Control:
	var h := K.hbox(10)
	h.add_child(_seen_or_not())
	var kinds := _kinds()
	var who := K.dropdown(["Every critter"] + kinds.map(func(sp): return Collection.species_name(sp)), kinds.find(by.get("critter", "")) + 1,
		func(i): _ask("critter", "" if i == 0 else kinds[i - 1]))
	h.add_child(who)
	var stamps := Book.TIERS.filter(func(t): return not Book.find(seen(), {"stamp": t}).is_empty())
	if not stamps.is_empty():
		h.add_child(K.dropdown(["Every stamp"] + stamps.map(func(t): return "%s stamps" % t.capitalize()), stamps.find(by.get("stamp", "")) + 1,
			func(i): _ask("stamp", "" if i == 0 else stamps[i - 1]),
			[null] + stamps.map(func(t): return Icons.badge(t, 15, Palette.tier(t, w.dark).fill, K.c.badge_line))))
	return h


func _stamps_show() -> bool:
	return true


func _told(n: int, _many := "") -> Control:
	# The narrow list: how many, and the way back. What was picked shows above it.
	var h := K.hbox(10)
	h.add_child(UI.label(_of_n(n), 14, K.c.ink, 800))
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(gap)
	var all := K.button("Show every page", "bq", "close", true, func(): _ask("chapter", ""))
	all.set_meta("book", "every")
	h.add_child(all)
	return K.margins(h, 8, 0, 0, 4)


func _few() -> int:
	return 6


func _most() -> int:
	return 1000000   # a list shows all of it


func _sum_high() -> int:
	return 46


func _sum() -> Control:
	var c := K.c
	var all := Book.pages()
	var got := Book.find(seen(), {"seen": "seen"}).size()
	var to_see := all.size() - all.filter(_beyond).size()
	var v := K.vbox(6)
	v.add_child(UI.label("%d of %d pages seen" % [got, to_see] if got > 0 else "No pages seen yet", 17, c.ink, 600, true))
	v.add_child(UI.bar(float(got) / maxf(1.0, to_see), c.track, c.accent))
	return K.margins(v, 8, 0, 10, 0)


func _lay_group(pages: Array, y: int, _now := false) -> int:
	# Read down, then across, as a list is.
	var wide := floorf((_room - 4 * (_across - 1)) / _across)
	var deep := ceili(float(pages.size()) / _across)
	for i in pages.size():
		_lines.append({"y": y + (i % deep) * _tall, "high": _tall, "x": (i / deep) * (wide + 4), "wide": wide, "page": pages[i]})
	return y + deep * _tall


func _title(l: Dictionary) -> Control:
	return K.margins(super(l), 6, 0, 0, 0)


func _card(p: Dictionary, wide: float, _now := false) -> Button:
	var c := K.c
	var got: bool = seen().has(p.id)
	var b := _row_button(p.id == id, _tall)
	var h := K.hbox(7)
	h.add_child(UI.icon(Icons.line("lock", 15, c.ink2) if _beyond(p) else _badge(Book.tier_of(int(seen()[p.id].best)), true, p.id == id) if got else _box(p.id == id)))
	var fresh: bool = got and seen()[p.id].get("new", false) == true and p.id != id
	var n := UI.label(p.name, 13, c.ink if got or p.id == id else c.ink2, 800 if got else 600)
	n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	n.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	h.add_child(n)
	if fresh and _wide(p.name) < wide - 72.0:
		h.add_child(_new_chip())
	elif fresh:   # a long name keeps its room, in the chip's green
		n.add_theme_color_override("font_color", Palette.tier("fresh", w.dark).ink)
	_lay(b, h, 6, 2)
	b.tooltip_text = p.name if _wide(p.name) > wide - 30.0 else ""
	b.set_meta("book", "page:" + str(p.id))
	b.pressed.connect(func(): _open(p.id))
	return b


static func _wide(words: String) -> float:
	return UI.font(800).get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x


func _box(on: bool) -> Texture2D:
	# Not ticked yet.
	var key := "box%s%s" % [on, w.dark]
	if not _boxes.has(key):
		var svg := '<svg xmlns="http://www.w3.org/2000/svg" width="15" height="15"><rect x="1.5" y="1.5" width="12" height="12" rx="3.5" fill="none" stroke="#%s" stroke-width="1.6"/></svg>' % (K.c.ink2 if on else K.c.ink3).to_html(false)
		var img := Image.new()
		img.load_svg_from_string(svg, 1.0)
		_boxes[key] = ImageTexture.create_from_image(img)
	return _boxes[key]


static var _boxes := {}


func _start() -> Control:
	# Beside the list while no page is open: the book, and what to do.
	var c := K.c
	var v := K.vbox(12)
	var holder := Control.new()
	holder.custom_minimum_size = Vector2(162, 204)
	holder.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var cover := _cover()
	cover.scale = Vector2(0.75, 0.75)
	holder.add_child(cover)
	_through(holder)
	v.add_child(holder)
	v.add_child(UI.wrap("Pick a page to watch it, or to find out how to see it.", 14, c.ink, SIDE - 28.0))
	v.add_child(UI.wrap("Pages are ticked by themselves while you are at your PC. Rarer critters leave better stamps.", 13, c.ink2, SIDE - 28.0))
	return v


func _side(p: Dictionary) -> Control:
	var c := K.c
	var wide := SIDE - 28.0
	var got: bool = seen().has(p.id)
	var v := K.vbox(8)
	v.add_child(_scene(p, got))
	var name := UI.wrap(p.name, 19, c.ink, wide)
	name.add_theme_font_override("font", UI.font(600, true))
	v.add_child(name)
	if _beyond(p):
		v.add_child(K.lock_chip())
		v.get_child(-1).size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		v.add_child(UI.wrap(str(p.hint), 13, c.ink_body, wide))
		v.add_child(K.button("Get the full edition", "bp", "", false, func(): w.go("codes")))
	elif got:
		var e: Dictionary = seen()[p.id]
		var line := UI.wrap(p.line, 14, c.ink, wide)
		line.add_theme_font_override("font", slanted())
		v.add_child(line)
		var h := K.hbox(12)
		var on = e.get("best_at")
		var s := Stamp.make(Book.tier_of(int(e.get("best", 0))), day(int(on if on is int or on is float else e.get("first", 0))), 84.0)
		h.add_child(s)
		if e.get("new", false) == true:
			s.press()
		var facts := K.vbox(1)
		facts.alignment = BoxContainer.ALIGNMENT_CENTER
		facts.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var times := int(e.get("count", 1))
		facts.add_child(UI.label("Seen %d time%s" % [times, "" if times == 1 else "s"], 13, c.ink, 800))
		facts.add_child(UI.label("First on %s" % day(int(e.get("first", 0))), 12, c.ink2, 700))
		facts.add_child(UI.wrap("Stamp earned by %s" % _by_whom(p, e), 12, c.ink2, wide - 98.0))
		h.add_child(facts)
		v.add_child(h)
		var again := K.button("Watch again", "bs", "play", true, func():
			if is_instance_valid(stage):
				stage.play())
		again.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		v.add_child(again)
		v.add_child(UI.wrap(_better(p, e)[1], 12, c.ink2, wide))
		if not _behind:
			e["new"] = false
	else:
		v.add_child(UI.label("Not seen yet", 13, c.ink2, 700))
		var held := _held_up(p)
		v.add_child(UI.label("How to see it", 14, c.ink, 800))
		if not held.is_empty():
			v.add_child(UI.wrap(held[0], 13, c.acc_ink, wide))
		v.add_child(UI.wrap(p.hint if held.is_empty() else str(p.hint).trim_suffix(TREAT), 13, c.ink_body, wide))
		if held.is_empty() and p.chapter != "yours":
			v.add_child(UI.wrap("It comes by itself, and fills in even if you miss it.", 12, c.ink2, wide))
		var to: Array = held if not held.is_empty() else ["", "Open the Shop", "shop"] if "Shop" in p.hint else []
		if not to.is_empty():
			var go := K.button(to[1], "bs", "", true, func(): w.go(to[2]))
			go.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
			v.add_child(go)
	return v
