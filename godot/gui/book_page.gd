extends RefCounted
## The Little Beast Behaviour Book: the Collection's second tab
## (design/behaviour-book, direction A, "the open book").
##
## Its front is the cover beside the contents: the chapters, the critters and
## the stamps. Whatever is clicked there opens the book at two facing pages:
## on the left the list of what was asked for, on the right one page of it. A
## page seen plays its scene with the real critters that earned its stamp, one
## not seen is their shadows and a hint, and one that needs a full-edition
## critter says so to a free player.
##
## Everything is read from book.gd (the pages, their words and tiers) and
## economy.book (what was seen), so a new move or pair has its page by itself.
## Only one scene is ever built, and closing the page or the window lets it
## go (book_stage.gd _exit_tree).

const K := preload("res://gui/controls.gd")
const UI := preload("res://gui/ui.gd")
const Icons := preload("res://gui/icons.gd")
const Light := preload("res://gui/light.gd")
const Palette := preload("res://gui/palette.gd")
const Stamp := preload("res://gui/stamp.gd")
const Collection := preload("res://gui/collection.gd")
const CritterView := preload("res://gui/critter_view.gd")
const Stage := preload("res://gui/book_stage.gd")
const Book := preload("res://book.gd")
const Species := preload("res://species.gd")

const LIST_W := 262
const STAGE := Vector2(482, 236)
const HIGH := 600                  # px, the two facing pages

var w: Window                      # settings_window.gd
var by := {}                       # what the open list is of (book.gd find); "" of everything
var id := ""                       # the page it is open at, "" for the front
var stage = null                   # the scene on show
var _list_y := 0                   # where the list was scrolled to
var _heard := false


func _init(window: Window) -> void:
	w = window
	w.visibility_changed.connect(func():
		if not w.visible:
			let_go())


func seen() -> Dictionary:
	return w.main.economy.book


func turn_to(page: String) -> void:
	# main.open_settings("book", page): a pop-up clicked. "" is the front.
	id = page if Book.has(page) else ""
	by = {"chapter": Book.page(id).chapter} if id != "" else {}
	_list_y = 0


func open_list(what: Dictionary) -> void:
	by = what
	_list_y = 0
	var found := Book.find(seen(), by)
	var fresh := found.filter(func(p): return seen().get(p.id, {}).get("new", false) == true)
	id = "" if found.is_empty() else (found[0] if fresh.is_empty() else fresh[0]).id
	w.rebuild(false)


func let_go() -> void:
	if is_instance_valid(stage):
		stage.queue_free()
	stage = null


func build(body: VBoxContainer) -> void:
	let_go()
	if not _heard and "book_watch" in w.main:
		_heard = true
		w.main.book_watch.kept.connect(_on_kept)
	body.add_child(tabs(w, 1))
	if id == "":
		body.add_child(_front())
	else:
		body.add_child(_spread())


func _on_kept(page: String, _how: String) -> void:
	# Seen while the book is open: the front counts it, its own page fills in.
	if w.visible and w.page == "book" and (id == "" or id == page):
		w.rebuild()


static func tabs(win: Window, on: int) -> Control:
	# "Collection" and its two halves, on both.
	var h := K.hbox(18)
	h.add_child(UI.label("Collection", 32, K.c.ink, 600, true))
	var s := K.seg(["Critters", "Behaviour Book"], on, func(i): win.go("collection" if i == 0 else "book"))
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(s)
	return h


# ------------------------------------------------------------ the front

func _front() -> Control:
	var c := K.c
	var all := Book.pages()
	var got := Book.find(seen(), {"seen": "seen"}).size()
	var out := K.vbox(20)
	var top := K.hbox(24)
	out.add_child(top)
	var left := K.vbox(14)
	left.add_child(_cover())
	top.add_child(left)

	var right := K.vbox(10)
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(right)
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", K.box(c.surface, 16))
	var rows := K.vbox(2)
	card.add_child(K.margins(rows, 10, 14, 10, 10))
	right.add_child(card)
	var says := "Nothing seen yet. Leave a few critters out: each page fills in once you have watched it happen on your desk."
	if got > 0:
		says = "%d of %d pages seen. Each fills in once you have watched it happen on your desk." % [got, all.size()]
	rows.add_child(K.margins(UI.wrap(says, 13, c.ink2, 440), 12, 0, 12, 6))
	for ch in Book.CHAPTERS:
		rows.add_child(_chapter(ch[0], ch[1]))
	left.add_child(_look_out())

	# The other ways in: by what is new or missing, by stamp, by critter.
	var ways := HFlowContainer.new()
	ways.add_theme_constant_override("h_separation", 8)
	ways.add_theme_constant_override("v_separation", 8)
	var fresh := Book.find(seen(), {"seen": "new"}).size()
	if fresh > 0:
		ways.add_child(_way("New  %d" % fresh, null, {"seen": "new"}))
	ways.add_child(_way("Not seen yet  %d" % (all.size() - got), null, {"seen": "not"}))
	for t in Book.TIERS:
		var n := Book.find(seen(), {"stamp": t}).size()
		if n > 0:
			ways.add_child(_way("%s stamps  %d" % [t.capitalize(), n], Icons.badge(t, 14, Palette.tier(t, w.dark).fill, c.badge_line), {"stamp": t}))
	right.add_child(K.margins(ways, 0, 6, 0, 0))

	var who := K.vbox(10)
	who.add_child(UI.label("What each critter does", 19, c.ink, 600, true))
	var faces := HFlowContainer.new()
	faces.add_theme_constant_override("h_separation", 8)
	faces.add_theme_constant_override("v_separation", 8)
	for sp in Species.DATA:
		if Book.pages().any(func(p): return Book.can_be_in(p, sp)):
			faces.add_child(_face(sp))
	who.add_child(faces)
	out.add_child(who)
	return out


func _cover() -> Control:
	# The book itself. A click opens it at its first page, or its newest.
	var b := Button.new()
	b.custom_minimum_size = Vector2(252, 300)
	b.focus_mode = Control.FOCUS_ALL
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var board := Color("#5A3EA0") if w.dark else Color("#7A5BC8")
	for st in ["normal", "hover", "pressed"]:
		var s := UI.box(board.lightened(0.05) if st == "hover" else board, 12)
		b.add_theme_stylebox_override(st, s)
	b.add_theme_stylebox_override("focus", K.box(Color.TRANSPARENT, 12, K.c.acc_ink, 2))
	var art := Cover.new()
	art.board = board
	art.set_anchors_preset(Control.PRESET_FULL_RECT)
	b.add_child(art)
	b.pressed.connect(func(): open_list({}))
	return b


class Cover extends Control:
	# The boards' spine, ruled border, ribbon and title, drawn.
	var board := Color.BLACK

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var paper := Color("#EFE7FF")
		draw_style_box(UI.box(board.darkened(0.28), 12), Rect2(0, 0, 26, size.y))
		draw_rect(Rect2(14, 0, 12, size.y), board.darkened(0.28))
		draw_style_box(_rule(paper), Rect2(40, 16, size.x - 56, size.y - 32))
		var x := size.x - 52.0
		draw_colored_polygon(PackedVector2Array([Vector2(x, 0), Vector2(x + 18, 0), Vector2(x + 18, 54), Vector2(x + 9, 44), Vector2(x, 54)]), Color("#F590B4"))
		var mid := 40.0 + (size.x - 56.0) * 0.5
		var f: Font = UI.font(600, true)
		var y := 104.0
		for l in [["The", 17], ["Little Beast", 29], ["Behaviour", 29], ["Book", 29]]:
			var tw := f.get_string_size(l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, l[1]).x
			draw_string(f, Vector2(mid - tw * 0.5, y), l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, l[1], paper)
			y += 34.0
		var star := Icons.badge("epic", 30, Color("#C9B6F5"), Color("#C9B6F5"))
		draw_texture_rect(star, Rect2(mid - 15, size.y - 74, 30, 30), false)

	func _rule(ink: Color) -> StyleBoxFlat:
		return UI.box(Color.TRANSPARENT, 8, Color(ink, 0.35), 1)


func _row_button(on := false, high := 44) -> Button:
	# A row to click: its own content laid over it.
	var c := K.c
	var b := Button.new()
	b.custom_minimum_size.y = high
	b.focus_mode = Control.FOCUS_ALL
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.add_theme_stylebox_override("normal", K.box(c.nav_sel if on else Color.TRANSPARENT, 11))
	b.add_theme_stylebox_override("hover", K.box(c.nav_sel if on else c.nav_h, 11))
	b.add_theme_stylebox_override("pressed", K.box(c.nav_sel, 11))
	b.add_theme_stylebox_override("focus", K.box(Color.TRANSPARENT, 11, c.acc_ink, 2))
	return b


func _lay(b: Button, row: Control, side := 12) -> void:
	var m := K.margins(row, side, 0, side, 0)
	m.set_anchors_preset(Control.PRESET_FULL_RECT)
	b.add_child(m)
	_through(m)


func _through(n: Node) -> void:
	# Clicks go to the button beneath.
	if n is Control:
		n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for ch in n.get_children():
		_through(ch)


func _chapter(key: String, name: String) -> Control:
	var c := K.c
	var of := Book.find(seen(), {"chapter": key})
	var got := of.filter(func(p): return seen().has(p.id)).size()
	var b := _row_button()
	var h := K.hbox(12)
	h.add_child(UI.label(name, 17, c.ink, 600, true))
	if of.any(func(p): return seen().get(p.id, {}).get("new", false) == true):
		h.add_child(_new_chip())
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(gap)
	var bar := UI.bar(float(got) / maxf(1.0, of.size()), c.track, c.accent)
	bar.custom_minimum_size.x = 104
	bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(bar)
	var n := UI.label("%d of %d" % [got, of.size()], 13, c.ink2, 700)
	n.custom_minimum_size.x = 60
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	h.add_child(n)
	h.add_child(UI.icon(Icons.line("right", 16, c.ink2)))
	_lay(b, h)
	b.pressed.connect(func(): open_list({"chapter": key}))
	return b


func _new_chip() -> Control:
	var t := Palette.tier("fresh", w.dark)
	var chip := UI.chip("New", t.ink, t.tint)
	chip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return chip


func _way(text: String, icon: Texture2D, what: Dictionary) -> Button:
	var b := K.chip(text, false, func(): open_list(what))
	if icon != null:
		b.icon = icon
	return b


func _met(sp: String) -> bool:
	return Collection.seen_of(w.main.economy, sp) > 0


func _face(sp: String) -> Control:
	var c := K.c
	var b := _row_button(false, 88)
	b.custom_minimum_size.x = 71
	var v := K.vbox(3)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	var well := PanelContainer.new()
	well.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	if _met(sp):
		Light.put(well, w.dark, 12)
	else:
		well.add_theme_stylebox_override("panel", K.box(c.ph_bg, 12))
	var view := CritterView.make(sp, 58, 54, 0.5, "sit", false, -1, [], true)
	if not _met(sp):
		view.material = Light.shadow(c.sil)
	well.add_child(view)
	v.add_child(well)
	var n := UI.label(Collection.species_name(sp), 12, c.ink if _met(sp) else c.ink2, 700)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(n)
	_lay(b, v, 0)
	b.pressed.connect(func(): open_list({"critter": sp}))
	return b


func look_out_for() -> String:
	# The day's prompt: an unseen page of the lowest tier left, of kinds the
	# player has met if there is one; another each day.
	var left := Book.find(seen(), {"seen": "not"}).filter(func(p): return not Book.locked(p, w.pages._full()))
	if left.is_empty():
		return ""
	var known := left.filter(func(p): return p.who.all(func(side): return side.any(_met)))
	var of: Array = left if known.is_empty() else known
	var least: int = of.map(func(p): return int(p.points)).min()
	of = of.filter(func(p): return p.points == least)
	return of[int(w.main.economy.now() / 86400.0) % of.size()].id


func _look_out() -> Control:
	var c := K.c
	var of := look_out_for()
	var b := _row_button(false, 92)
	b.custom_minimum_size.x = 252
	b.add_theme_stylebox_override("normal", K.box(c.surface, 16))
	b.add_theme_stylebox_override("hover", K.box(c.nav_h, 16))
	if of == "":
		b.visible = false
		return b
	var p := Book.page(of)
	var v := K.vbox(2)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(UI.label("Look out for", 12, c.ink2, 700))
	v.add_child(UI.label(p.name, 16, c.ink, 600, true))
	v.add_child(UI.wrap(p.hint, 13, c.ink2, 224))
	_lay(b, v, 14)
	b.pressed.connect(func():
		turn_to(of)
		w.rebuild(false))
	return b


# ------------------------------------------------------------ two facing pages

func list_name() -> String:
	if by.has("chapter"):
		return Book.chapter_name(by.chapter)
	if by.has("critter"):
		return Collection.species_name(by.critter)
	if by.has("stamp"):
		return "%s stamps" % str(by.stamp).capitalize()
	return "New" if by.get("seen", "") == "new" and not by.has("whole") else "Every page"


func _spread() -> Control:
	var c := K.c
	var both := K.hbox(0)
	both.custom_minimum_size.y = HIGH
	var found := Book.find(seen(), by)
	if by.get("seen", "") == "new" and not found.any(func(p): return p.id == id):
		found.append(Book.page(id))   # looked at just now, so no longer new
	if not found.is_empty() and not found.any(func(p): return p.id == id):
		id = found[0].id

	var l := PanelContainer.new()
	l.custom_minimum_size.x = LIST_W
	var ls := K.box(c.surface, 16)
	ls.corner_radius_top_right = 0
	ls.corner_radius_bottom_right = 0
	l.add_theme_stylebox_override("panel", ls)
	l.add_child(K.margins(_list(found), 12, 14, 8, 12))
	both.add_child(l)

	var r := PanelContainer.new()
	r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var rs := K.box(c.thing, 16)
	rs.corner_radius_top_left = 0
	rs.corner_radius_bottom_left = 0
	r.add_theme_stylebox_override("panel", rs)
	var inner: Control = _none() if found.is_empty() else _page(Book.page(id), found)
	r.add_child(K.margins(inner, 22, 18, 22, 14))
	both.add_child(r)
	return both


func _none() -> Control:
	return UI.wrap({"seen": "None of these seen yet.", "not": "All of these seen. The rarer the critters in a scene, the better its stamp."}.get(by.get("seen", ""), "Nothing here yet."), 15, K.c.ink2, 460)


func _list(found: Array) -> Control:
	var c := K.c
	var v := K.vbox(8)
	var back := K.button("Contents", "bq", "left", true, func():
		id = ""
		w.rebuild(false))
	back.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(back)
	v.add_child(K.margins(UI.label(list_name(), 20, c.ink, 600, true), 6, 0, 0, 0))
	var of := by.duplicate()
	of.erase("seen")
	if not by.has("stamp") and by.get("seen", "") != "new":
		var all := Book.find(seen(), of)
		var got := all.filter(func(p): return seen().has(p.id)).size()
		v.add_child(K.margins(UI.label("%d of %d seen" % [got, all.size()], 13, c.ink2, 700), 6, 0, 0, 0))
		var kinds := ["", "seen", "not"]
		v.add_child(K.seg(["All", "Seen", "Not yet"], kinds.find(by.get("seen", "")), func(i):
			of["seen"] = kinds[i]
			by = of
			_list_y = 0
			w.rebuild(false)))
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var rows := K.vbox(1)
	rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(rows)
	v.add_child(sc)
	var chapter := ""
	var here: Control = null
	for p in found:
		if not by.has("chapter") and p.chapter != chapter:
			chapter = p.chapter
			rows.add_child(K.margins(UI.label(Book.chapter_name(chapter), 12, c.ink2, 800), 8, 10, 0, 2))
		var row := _list_row(p)
		rows.add_child(row)
		if p.id == id:
			here = row
	sc.get_v_scroll_bar().value_changed.connect(func(y): _list_y = int(y))
	_settle(sc, here, _list_y)
	return v


func _settle(sc: ScrollContainer, here: Control, y: int) -> void:
	# The list where it was, and the open page's row in sight.
	await w.get_tree().process_frame
	await w.get_tree().process_frame
	if is_instance_valid(sc) and is_instance_valid(here):
		sc.scroll_vertical = y
		sc.ensure_control_visible(here)


func _list_row(p: Dictionary) -> Control:
	var c := K.c
	var got: bool = seen().has(p.id)
	var b := _row_button(p.id == id, 34)
	var h := K.hbox(9)
	if Book.locked(p, w.pages._full()):
		h.add_child(UI.icon(Icons.line("lock", 15, c.ink2)))
	else:
		h.add_child(UI.icon(_badge(Book.tier_of(int(seen()[p.id].best)) if got else p.tier, got)))
	var n := UI.label(p.name, 14, c.ink if got or p.id == id else c.ink2, 800 if got else 600)
	n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	n.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	h.add_child(n)
	if got and seen()[p.id].get("new", false) == true and p.id != id:
		h.add_child(_new_chip())
	_lay(b, h, 8)
	b.pressed.connect(func():
		id = p.id
		w.rebuild(false))
	return b


func _badge(tier: String, got: bool) -> Texture2D:
	var c := K.c
	return Icons.badge(tier, 15, Palette.tier(tier, w.dark).fill, c.badge_line) if got else Icons.badge(tier, 15, c.surface, c.dash, true)


func _page(p: Dictionary, found: Array) -> Control:
	var c := K.c
	var got: bool = seen().has(p.id)
	var shut: bool = Book.locked(p, w.pages._full())
	var v := K.vbox(10)
	v.add_child(_scene(p, got and not shut))
	if shut:
		_shut(v, p)
	elif got:
		_found(v, p, seen()[p.id])
		seen()[p.id]["new"] = false
	else:
		_unfound(v, p)
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(gap)
	v.add_child(_turner(found))
	return v


func _scene(p: Dictionary, got: bool) -> Control:
	var c := K.c
	var well := PanelContainer.new()
	well.custom_minimum_size = STAGE
	if got:
		Light.put(well, w.dark, 14, false, "stage")
	else:
		well.add_theme_stylebox_override("panel", K.box(c.ph_bg, 14))
	var cast: Array = seen()[p.id].get("cast", []) if got else []
	if cast.size() != p.who.size() or not cast.all(func(k): return Species.has(Book.unpack(str(k))[0])):
		cast = Book.default_cast(p)
	if not cast.all(func(k): return Species.has(Book.unpack(str(k))[0])):
		return well   # a kind this version does not have
	stage = Stage.make(p.act, cast.map(func(k): return Book.unpack(str(k))), int(STAGE.x), int(STAGE.y), p.who.size() > 1)
	well.add_child(stage)
	if got:
		stage.ready.connect(stage.play)
	else:
		stage.material = Light.shadow(c.sil)
		stage.ready.connect(stage.freeze.bind(float(Book.POSES.get(p.id, 0.5))))
	return well


func _found(v: VBoxContainer, p: Dictionary, e: Dictionary) -> void:
	var c := K.c
	var tier := Book.tier_of(int(e.get("best", 0)))
	var h := K.hbox(12)
	var words := K.vbox(6)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.add_child(UI.label(p.name, 24, c.ink, 600, true))
	var note := UI.wrap(p.line, 16, c.ink_body, 340)
	note.add_theme_font_override("font", slanted())
	words.add_child(note)
	var again := K.button("Watch again", "bs", "play", true, func():
		if is_instance_valid(stage):
			stage.play())
	again.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	words.add_child(again)
	h.add_child(words)
	var s := Stamp.make(tier, day(int(e.get("first", 0))))
	s.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	h.add_child(s)
	if e.get("new", false) == true:
		s.press()
	v.add_child(h)
	var facts := K.hbox(34)
	var cast: Array = e.get("cast", [])
	var who := ", ".join(cast.map(func(k):
		var u := Book.unpack(str(k))
		return Collection.critter_name(u[0], str(k).get_slice(":", 1), u[1])))
	for f in [["First seen", day(int(e.get("first", 0)))], ["Times seen", str(int(e.get("count", 1)))], ["Stamped for", who]]:
		var f_v := K.vbox(1)
		f_v.add_child(UI.label(f[0], 12, c.ink2, 700))
		f_v.add_child(UI.label(f[1], 14, c.ink, 800))
		facts.add_child(f_v)
	v.add_child(facts)
	v.add_child(_ladder(p, tier))
	var next := Book.next_stamp(p, int(e.get("best", 0)))
	v.add_child(UI.wrap(next if next != "" else "This is the best stamp it can have.", 13, c.ink2, 470))


func _unfound(v: VBoxContainer, p: Dictionary) -> void:
	var c := K.c
	v.add_child(UI.label(p.name, 24, c.ink, 600, true))
	v.add_child(UI.label("Not seen yet", 13, c.ink2, 700))
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", K.box(c.surface, 12))
	var how := K.vbox(3)
	how.add_child(UI.label("How to see it", 14, c.ink, 800))
	how.add_child(UI.wrap(p.hint, 14, c.ink_body, 440))
	card.add_child(K.margins(how, 14, 11, 14, 12))
	v.add_child(card)
	v.add_child(_ladder(p, ""))
	v.add_child(UI.wrap("The rarer the critters in it, the better the stamp." if Book.rungs(p).size() > 1 else "It comes with one kind of stamp.", 13, c.ink2, 470))


func _shut(v: VBoxContainer, p: Dictionary) -> void:
	var c := K.c
	var h := K.hbox(10)
	h.add_child(UI.label(p.name, 24, c.ink, 600, true))
	var chip := K.lock_chip()
	chip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(chip)
	v.add_child(h)
	var kinds: Array = p.who.filter(func(side): return side.all(func(sp): return Species.full_only(sp)))
	var kind := Collection.species_name(kinds[0][0]).to_lower() if not kinds.is_empty() else "critter"
	v.add_child(UI.wrap("A page for the %s, which only visits in the full edition." % kind, 14, c.ink_body, 440))
	var b := K.button("Get the full edition", "bp", "", false, func(): w.go("codes"))
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(b)


func _ladder(p: Dictionary, now: String) -> Control:
	# The stamps the page can carry, those it has reached filled in.
	var c := K.c
	var h := K.hbox(14)
	h.add_child(UI.label("Stamps", 13, c.ink2, 700))
	for t in Book.rungs(p):
		var got: bool = now != "" and Book.TIERS.find(t) <= Book.TIERS.find(now)
		var one := K.hbox(5)
		one.add_child(UI.icon(_badge(t, got)))
		one.add_child(UI.label(str(t).capitalize(), 13, Palette.tier(t, w.dark).ink if got else c.ink2, 800 if t == now else 600))
		h.add_child(one)
	return h


func _turner(found: Array) -> Control:
	var c := K.c
	var at := 0
	for i in found.size():
		if found[i].id == id:
			at = i
	var h := K.hbox(8)
	for d in [-1, 1]:
		var b := K.button("Previous" if d < 0 else "Next", "bq", "left" if d < 0 else "right", true, func():
			id = found[at + d].id
			w.rebuild(false))
		b.disabled = at + d < 0 or at + d >= found.size()
		if d > 0:
			b.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			var n := UI.label("%d of %d" % [at + 1, found.size()], 13, c.ink2, 700)
			n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			h.add_child(n)
		h.add_child(b)
	return h


static var _slant: FontVariation

static func slanted() -> Font:
	# The keeper's own hand: Nunito leaning over (it has no italic here).
	if _slant == null:
		_slant = FontVariation.new()
		_slant.base_font = UI.font(700)
		_slant.variation_transform = Transform2D(Vector2(1, 0.0), Vector2(0.18, 1), Vector2.ZERO)
	return _slant


static func day(unix: int) -> String:
	var d := Time.get_datetime_dict_from_unix_time(unix + int(Time.get_time_zone_from_system().get("bias", 0)) * 60)
	return "%d %s" % [d.day, ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][d.month - 1]]
