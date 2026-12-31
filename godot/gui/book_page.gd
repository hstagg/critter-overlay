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
const Customs := preload("res://customs.gd")

const LIST_W := 251
const EDGE := 6                    # px of cover and leaves showing past the open pages
const STAGE := Vector2(478, 240)   # the same on every page: the name under it holds still as they turn
const NONE := "none"               # `id` when a list is open and holds nothing
const SHORT := 8                   # a list no longer than this needs no filters
const HIGH := 598                  # px, the two facing pages: the fullest of them, in a window that does not scroll
const ROW := 35                    # px a line of the list takes, the px between it and the next included
const TREAT := " Missing one? A Shop treat calls it."   # the end of a hint (book.gd)
const HEAD := 34                   # and a chapter's name over its part of the list
const SPARE := 6                   # lines built past each end of what shows, so Tab and the wheel find them there
const LONG := 100                  # a list longer than this opens with its chapters folded, but the open page's

var w: Window                      # settings_window.gd
var by := {}                       # what the open list is of (book.gd find); "" of everything
var id := ""                       # the page it is open at, "" for the front
var stage = null                   # the scene on show
var _list_y := 0                   # where the list was scrolled to
var _view := 400.0                 # px of it that show, as last laid out
var _lines := []                   # what the list holds: {y, high} and a "page" or a "head" (_lay_lines)
var _up := {}                      # those of them built, by their number: only what shows is
var _rows: Control = null          # they stand on it
var _folded := {}                    # the chapters folded away
var _shut_away := false            # the window closed since the page was built
var _heard := false
var _to_field := false             # open the list with the caret in its field
var _field: LineEdit = null        # "Find a page", and the page's foot, which follows it
var _foot: Control = null
var _count: Label = null           # how many the list holds, and how many are seen
var _counts := ""
var _nothing: Label = null         # said where a page would be, when the list is empty
var _coming := Callable()          # its scene, while the dragon's first sheet is still being read
var _coming_who := []
var _coming_kinds := {}            # kind -> whether the settings let it visit, looked up afresh by build() and look_out_for()
var _stale := {}                   # pages seen since it was drawn (tend)
var _behind := false               # drawn again while the player works in another window: nobody has looked at it
var here := func() -> bool: return w.has_focus()   # whether the player is in this window (a test says so for them)
var _strip: Control = null         # "A page you could see now"
var _strip_says := ""              # and what it says
var _strip_for := []               # who was out, and the hour, when it was last thought about
var _body: VBoxContainer = null
var stage_size := STAGE            # what a page's scene is drawn at (another layout's may be another size)
var row_high := 38                 # px a chapter's line on the front takes
var spare := 0.0                   # px its words may run on past the open book's
var _strip_in := 0.0               # s until it is looked at again


func _init(window: Window) -> void:
	w = window
	w.visibility_changed.connect(func():
		if not w.visible:
			let_go()
			_shut_away = true
		elif _shut_away and w.page == "book":
			w.rebuild.call_deferred())   # shown again as it was: its scene again
	w.focus_entered.connect(func():
		if w.page == "book" and is_instance_valid(stage) and seen().has(id):   # filled in while they were elsewhere: they see it now
			seen()[id]["new"] = false)


func seen() -> Dictionary:
	return w.main.economy.book


func turn_to(page: String) -> void:
	# main.open_settings("book", page): a pop-up clicked. "" is the front.
	id = page if Book.has(page) else ""
	by = {"chapter": Book.page(id).chapter} if id != "" else {}
	_list_y = 0
	_folded = {}


func open_list(what: Dictionary) -> void:
	by = what.duplicate()
	_list_y = 0
	var found := _in_list()
	if by.get("seen", "") == "new":
		by = {"ids": found.map(func(p): return p.id)}   # the list stands while each is looked at
	var fresh := found.filter(func(p): return seen().get(p.id, {}).get("new", false) == true)
	id = "" if found.is_empty() else (found[0] if fresh.is_empty() else fresh[0]).id
	_folded = {}
	if found.size() > LONG:
		for ch in Book.CHAPTERS:
			_folded[ch[0]] = true
		_unfold()
	w.rebuild(false)


func _unfold() -> void:
	# The open page's own line is never folded away as it is turned to.
	_folded.erase(Book.page(id).get("chapter", ""))


func let_go() -> void:
	if is_instance_valid(stage):
		stage.queue_free()
	stage = null


func build(body: VBoxContainer) -> void:
	let_go()
	if not _heard and "book_watch" in w.main:
		_heard = true
		w.main.book_watch.kept.connect(_on_kept)
	_shut_away = false
	_stale = {}
	_coming = Callable()
	_coming_kinds = {}
	_strip = null
	_strip_for = []
	_body = body
	# The keyboard stays on what was pressed, or goes to the open page's line.
	var on := w.gui_get_focus_owner()
	var key: String = on.get_meta("book", "") if on != null else ""
	var ring := on != null and on.has_focus(true)
	# Typing goes on where it was (a sighting, Pause and the theme draw the
	# page again).
	var caret := _field.caret_column if is_instance_valid(_field) and _field.has_focus() else -1
	_field = null
	_foot = null
	body.add_child(_top())
	if id == "":
		body.add_child(_front())
	else:
		body.add_child(_spread())
	if _to_field:
		caret = 0
		_to_field = false
	if caret >= 0 and _field != null:
		_field.grab_focus.call_deferred()
		_field.set_deferred("caret_column", caret)
	elif key != "":
		_focus_again.call_deferred(body, key, ring)


func _focus_again(body: Control, key: String, ring: bool) -> void:
	if not is_instance_valid(body) or not body.is_inside_tree():
		return
	var to: Control = null
	var left: Array = body.get_children()
	while not left.is_empty():
		var n: Node = left.pop_back()
		var k: String = n.get_meta("book", "")
		if k == key and not (n is Button and n.disabled):
			to = n
			break
		if k == "page:" + id or k == "open":   # next best: the open page's line, or the front's button
			to = n
		left.append_array(n.get_children())
	if to != null:
		to.grab_focus(not ring)


func _on_kept(page: String, how: String) -> void:
	_stale[page] = _stale.get(page, true) and how == "who"   # whether it can wait
	if page == id and w.page == "book" and here.call():   # they are looking at it: no note of it (book_watch.gd asks before tend() comes round)
		seen()[page]["new"] = false


func tend(delta: float) -> void:
	# Once a frame while the book is on show, not minimised (settings_window.gd).
	# What was seen on the desk meanwhile: the front counts it, an empty list may
	# not be empty any more, its own page fills in; any other only changes the
	# list. Once, however many came, and not in the middle of the scene that did it.
	if not _stale.is_empty() and not (_stale.get(id, false) and is_instance_valid(stage) and stage.playing):   # another kind at the page they are watching: once its scene is over
		if id in ["", NONE] or _stale.has(id):
			_behind = not here.call()
			w.rebuild()
			_behind = false
		else:
			_stale = {}
			var on := w.gui_get_focus_owner()
			var ring := on != null and on.has_focus(true)
			_recount()
			_lay_lines(_in_list())
			_show_lines(_list_y)
			_turner()
			if on != null and not on.is_inside_tree():   # it was on a line, or on Next: made again
				_focus_again(_body, on.get_meta("book", ""), ring)
	_come()
	_strip_in -= delta
	if id == "" and _strip_in <= 0.0:
		_strip_in = 3.0
		var now_out := [out_now(), w.main.paused, int(Time.get_unix_time_from_system() / 3600.0)]
		if now_out != _strip_for and is_instance_valid(_strip) and not _strip.has_focus():
			_strip_for = now_out
			if _strip_text(look_out_for()) == _strip_says:
				return
			var was := _strip
			_strip = null
			var now := _look_out()
			if now != null:
				was.add_sibling(now)
			was.queue_free()


func escape() -> bool:
	# Esc in "Find a page" empties it first; with nothing in it, it closes the
	# window like anywhere else (settings_window.gd).
	if not is_instance_valid(_field) or not _field.has_focus() or _field.text == "":
		return false
	_field.text = ""
	_field.text_changed.emit("")
	return true


func _top() -> Control:
	return tabs(w, 1)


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
	var shut := all.filter(_beyond).size()
	var to_see := all.size() - shut   # a free player's count can be finished
	var out := K.vbox(12)
	var top := K.hbox(24)
	out.add_child(top)
	var left := K.vbox(8)
	left.add_child(_cover())
	var open := K.button("Open the book", "bs", "", false, func(): open_list({}))
	open.set_meta("book", "open")
	left.add_child(open)
	top.add_child(left)

	top.add_child(_contents(got, to_see, shut))

	var look := _look_out()
	if look != null:
		out.add_child(look)

	# The other ways in: what is new or missing, and the stamps.
	var ways := _ways(got, to_see)
	if ways != null:
		out.add_child(ways)

	var who := PanelContainer.new()
	who.add_theme_stylebox_override("panel", K.box(c.surface, 16))
	var who_v := K.vbox(4)
	var head := K.hbox(0)
	var what := UI.label("What each critter does", 17, c.ink, 600, true)
	head.add_child(what)
	var own := UI.label("Critters of your own don't fill in pages." if not Customs.ids().is_empty() else "", 13, c.ink2, 600)
	own.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	own.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(K.margins(own, 14, 2, 0, 0))
	head.get_child(-1).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(K.button("Find a page", "bq", "search", true, func():
		_to_field = true
		open_list({})))
	who_v.add_child(K.margins(head, 6, 0, 0, 0))
	var faces := HFlowContainer.new()
	faces.add_theme_constant_override("h_separation", 0)
	faces.add_theme_constant_override("v_separation", 4)
	var kinds := Species.DATA.keys().filter(func(sp): return all.any(func(p): return Book.can_be_in(p, sp)))
	var wide := clampi(745 / kinds.size(), 62, 90)   # one row to a dozen kinds, then two
	for sp in kinds:
		faces.add_child(_face(sp, wide))
	# Its height from the start: a flow knows it only once it has been laid out,
	# and the page would settle after it had opened.
	var lines := ceili(float(kinds.size()) / (745 / wide))
	faces.custom_minimum_size.y = lines * faces.get_child(0).custom_minimum_size.y + (lines - 1) * 4
	who_v.add_child(faces)
	who.add_child(K.margins(who_v, 16, 8, 16, 8))
	out.add_child(who)
	return out


func _contents(got: int, to_see: int, shut: int) -> Control:
	# How far through the book they are, and through each chapter.
	var c := K.c
	var card := PanelContainer.new()
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.add_theme_stylebox_override("panel", K.box(c.surface, 16))
	var rows := K.vbox(1)
	var says := K.vbox(1)
	var count := UI.label("%d of %d pages seen" % [got, to_see] if got > 0 else "No pages seen yet", 17, c.ink, 600, true)
	var to_all := _to_all(got)
	card.add_child(K.margins(rows, 10, 14 if to_all == null else 8, 10, 8))
	if to_all == null:
		says.add_child(count)
	else:
		var line := K.hbox(10)
		count.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		line.add_child(count)
		line.add_child(to_all)
		says.add_child(line)
	says.add_child(UI.label(_how(got, to_see, shut), 13, c.ink2, 600))
	rows.add_child(K.margins(says, 12, 0, 12, 6))
	for ch in Book.CHAPTERS:
		rows.add_child(_chapter(ch[0], ch[1]))
	return card


func _to_all(_got: int) -> Control:
	return null   # a button beside the count, in book_album.gd


func _how(got: int, to_see: int, shut: int) -> String:
	if not w.main.economy.seen_log_enabled:
		return "Nothing new goes in: Record what you meet is off, in Settings, App."
	if got == to_see:
		return "All of them, until the critters think of something new." if shut == 0 else "All of them. The full edition has %d more." % shut
	if got == 0:
		return "Each new thing your critters do fills in a page, as long as you are at your PC."
	return "Your critters fill these in while you are at your PC."


func _ways(got: int, to_see: int) -> Control:
	var c := K.c
	var ways := K.hbox(5)
	_first_ways(ways)
	if got > 0 and got < to_see:   # on the first day that is the whole book
		ways.add_child(_way("Not seen  %d" % (to_see - got), null, {"seen": "not"}))
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ways.add_child(gap)
	var over := UI.label("Best stamps", 13, c.ink2, 800)   # "Epic 17" is pages, not critters
	over.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if got > 0:   # five empty stamps say nothing on the first day
		ways.add_child(over)
	else:
		over.free()
	for t in Book.TIERS if got > 0 else []:
		var n := Book.find(seen(), {"stamp": t}).size()
		var b := _way("%s  %d" % [t.capitalize(), n] if n > 0 else t.capitalize(), _badge(t, n > 0), {"stamp": t})
		b.tooltip_text = {"common": "Everyday critters", "rare": "A Rare critter in it", "epic": "An Epic critter in it, or two Rare ones",
			"legendary": "A Legendary visitor in it, or an Epic critter and a Rare one", "mythic": "Two Legendary visitors in one scene"}[t]
		if n == 0:
			_off(b)
			var none := K.box(c.surface, 16)
			none.content_margin_left = 9
			none.content_margin_right = 9
			b.add_theme_stylebox_override("disabled", none)
			b.icon = Icons.badge(t, 15, c.surface, Palette.tier(t, w.dark).ink, true)
		ways.add_child(b)
	if got == 0:
		ways.free()
		return null
	over.visible = Book.pages().size() < 200   # counts in the hundreds need its place: the badges say it
	return ways


func _first_ways(ways: Control) -> void:
	var fresh := Book.find(seen(), {"seen": "new"}).size()
	if fresh > 0:
		ways.add_child(_way("New  %d" % fresh, null, {"seen": "new"}))


func _cover() -> Control:
	# The book itself. A click opens it at its newest page, or its first.
	var b := Button.new()
	b.custom_minimum_size = Vector2(216, 272)
	b.focus_mode = Control.FOCUS_NONE   # the button under it does the same
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var board := _board()
	for st in ["normal", "hover", "pressed"]:
		b.add_theme_stylebox_override(st, StyleBoxEmpty.new())
	var art := Cover.new()
	art.board = board
	art.set_anchors_preset(Control.PRESET_FULL_RECT)
	b.add_child(art)
	# Two of them at its foot, over the border: it is their book.
	for i in 2:
		var beast := CritterView.make(["kitten", "rabbit"][i], 88, 112, 0.92, "sit", false, 1 if i == 0 else -1, [], true)
		# In a holder: a still swaps itself for its picture, and that keeps
		# the holder's place, not its own.
		var at := Control.new()
		at.position = Vector2(30 + 80 * i, 146)
		at.size = Vector2(88, 112)
		at.add_child(beast)
		art.add_child(at)
	b.mouse_entered.connect(func():
		art.lift = 0.06
		art.queue_redraw())
	b.mouse_exited.connect(func():
		art.lift = 0.0
		art.queue_redraw())
	_through(art)
	b.pressed.connect(func(): open_list({}))
	return b


class Cover extends Control:
	# The boards, the leaves between them, spine, ruled border, ribbon and
	# title, drawn.
	var board := Color.BLACK
	var lift := 0.0

	func _draw() -> void:
		var up := board.lightened(lift)
		var spine := up.darkened(0.26)
		var front := Rect2(0, 0, size.x - 6, size.y - 8)
		draw_style_box(UI.box(spine, 8), Rect2(6, 6, size.x - 6, size.y - 6))
		draw_style_box(UI.box(Color("#EADFF7"), 4), Rect2(8, 4, size.x - 11, size.y - 7))
		draw_style_box(UI.box(up, 8), front)
		var back := UI.box(spine, 8)
		back.corner_radius_top_right = 0
		back.corner_radius_bottom_right = 0
		draw_style_box(back, Rect2(0, 0, 24, front.size.y))
		draw_style_box(UI.box(Color.TRANSPARENT, 6, Color("#CDB4FF", 0.5), 1), Rect2(34, 12, front.size.x - 46, front.size.y - 24))
		var x := front.size.x - 42.0
		draw_colored_polygon(PackedVector2Array([Vector2(x, 0), Vector2(x + 14, 0), Vector2(x + 14, 42), Vector2(x + 7, 34), Vector2(x, 42)]), Color("#F590B4"))
		var mid := 34.0 + (front.size.x - 46.0) * 0.5
		var f: Font = UI.font(600, true)
		var y := 50.0
		for l in [["The", 14, Color("#DCC9FF")], ["Little Beast", 25, Color.WHITE], ["Behaviour", 25, Color.WHITE], ["Book", 25, Color.WHITE]]:
			var tw := f.get_string_size(l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, l[1]).x
			draw_string(f, Vector2(mid - tw * 0.5, y), l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, l[1], l[2])
			y += 26.0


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


func _lay(b: Button, row: Control, side := 12, right := -1) -> void:
	var m := K.margins(row, side, 0, side if right < 0 else right, 0)
	m.set_anchors_preset(Control.PRESET_FULL_RECT)
	b.add_child(m)
	_through(m)


func _colour(sp: String) -> String:
	# A visitor is always drawn in the same one of its colours (a random one
	# each time loaded another set of art at every visit, about 30 MB): one the
	# player has met, or the first, which only a shadow is made of.
	var met: String = w.main.met_variant(sp)
	return met if met != "" or Species.variants(sp).is_empty() else Species.variants(sp)[0]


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
	var shut := of.filter(_beyond).size()
	var to_see := of.size() - shut
	var b := _row_button(false, row_high)
	b.set_meta("book", "chapter:" + key)
	var h := K.hbox(10)
	h.add_child(UI.label(name, 17, c.ink, 600, true))
	if of.any(func(p): return seen().get(p.id, {}).get("new", false) == true):
		h.add_child(_new_chip())
	if shut > 0:
		h.add_child(UI.chip("%d in the full edition" % shut, c.acc_ink, c.chip_sel))
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(gap)
	var bar := UI.bar(float(got) / maxf(1.0, to_see), c.track, c.accent)
	bar.custom_minimum_size.x = 104
	bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bar.modulate.a = 1.0 if to_see > 0 else 0.0
	h.add_child(bar)
	var n := UI.label("%d of %d" % [got, to_see] if to_see > 0 else "", 13, c.ink2, 700)
	n.custom_minimum_size.x = 64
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
	for k in ["normal", "hover", "pressed"]:   # seven in a row, with two figures each, fit the page
		var snug: StyleBox = b.get_theme_stylebox(k).duplicate()
		snug.content_margin_left = 9
		snug.content_margin_right = 9
		b.add_theme_stylebox_override(k, snug)
	return b


static func _off(b: Button) -> void:
	# Nothing behind it for now, and still readable in either theme.
	b.disabled = true
	b.mouse_default_cursor_shape = Control.CURSOR_ARROW
	b.add_theme_color_override("font_disabled_color", K.c.ink2)
	b.add_theme_color_override("icon_disabled_color", Color(1, 1, 1, 0.8))


func _beyond(p: Dictionary) -> bool:
	# A page the free edition can't fill in. One seen while it was the full
	# edition is the player's own and stays.
	return Book.locked(p, w.pages._full()) and not seen().has(p.id)


func _did(p: Dictionary) -> bool:
	# Whether a page is done: by the critter whose list this is, else by anybody.
	return Book.did(seen(), p.id, by.get("critter", ""))


func _in_list() -> Array:
	# The pages of the list as it stands. What is not seen yet leaves out what
	# this edition can't show: the front counts it so.
	var found := Book.find(seen(), by)
	if found.is_empty() and by.get("words", "") != "":   # not in this list: the page is wanted all the same
		return Book.find(seen(), {"words": by.words})
	return found.filter(func(p): return not _beyond(p)) if by.get("seen", "") == "not" else found


func _comes(sp: String) -> bool:
	# Whether the player's settings let a kind visit.
	if not _coming_kinds.has(sp):
		_coming_kinds[sp] = _may_come(sp)
	return _coming_kinds[sp]


func _may_come(sp: String) -> bool:
	var s = w.main.settings
	return s.sp(sp, "enabled") and not Species.meetable([sp], w.pages._full()).is_empty() \
		and (s.value("world.rarity") or not Species.is_special(sp))


func _held_up(p: Dictionary) -> Array:
	# The setting that keeps a page from happening, in words, with the button
	# that goes there; [] if none does.
	if not Book.could(p, out_now()).is_empty() and (p.kind == "move" or w.main.settings.value("world.pairs")):
		return []
	var s = w.main.settings
	if p.who.size() > 1:
		if not s.value("world.pairs"):
			return ["Pair interactions are off, so this can't happen yet.", "Open Settings", "world"]
		if s.value("focus.mode") != "timer" and int(s.value("focus.max_out")) < 2:
			return ["Only one critter at a time may be out, so this can't happen yet.", "Open Settings", "focus"]
	for side in p.who:
		var can: Array = Species.meetable(side, w.pages._full())
		if can.is_empty() or side.any(_comes):
			continue
		if not s.value("world.rarity") and can.any(func(sp): return s.sp(sp, "enabled")):
			return ["Rarity tiers are off, so no Legendary visitor comes.", "Open Settings", "world"]
		if can.size() == 1:
			return ["The %s is switched off, so this can't happen yet." % Collection.species_name(can[0]).to_lower(), "Open Critters", "collection"]
		return ["Everyone who does it is switched off.", "Open Critters", "collection"]
	return []


func _met(sp: String) -> bool:
	return Collection.seen_of(w.main.economy, sp) > 0


func _face(sp: String, wide: int) -> Control:
	var c := K.c
	var pages := Book.find(seen(), {"critter": sp}).filter(func(p): return not _beyond(p))
	var got := pages.filter(func(p): return Book.did(seen(), p.id, sp)).size()
	var b := _row_button(false, 94 if not seen().is_empty() else 88)
	b.custom_minimum_size.x = wide
	var v := K.vbox(3)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	var well := PanelContainer.new()
	well.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	if _met(sp):
		Light.put(well, w.dark, 12)
	else:
		well.add_theme_stylebox_override("panel", K.box(c.ph_bg, 12))
	var view := CritterView.make(sp, 58, 54, 0.5, "sit", false, -1, [], true, {}, _colour(sp))
	if not _met(sp):
		view.material = Light.shadow(_dusk())
	well.add_child(view)
	v.add_child(well)
	var n := UI.label(Collection.species_name(sp), 12, c.ink if _met(sp) else c.ink2, 700)
	var under := Control.new()   # a long name hangs out over its neighbours' short ones
	under.custom_minimum_size.y = 17
	n.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	n.grow_horizontal = Control.GROW_DIRECTION_BOTH
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	under.add_child(n)
	v.add_child(under)
	if not seen().is_empty():
		# How many of its pages it has done itself, once it has been met.
		var n_of := UI.label("%d of %d" % [got, pages.size()] if _met(sp) and not pages.is_empty() else "", 11, Palette.tier("legendary", w.dark).ink if got == pages.size() else c.ink2, 700)
		n_of.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		n_of.custom_minimum_size.y = 14
		v.add_child(n_of)
	_lay(b, v, 0)
	b.pressed.connect(func(): open_list({"critter": sp}))
	return b


func out_now() -> Array:
	# The kinds on the desk at this moment, one entry each. Not those creator mode called: they fill in nothing.
	if not "hosts" in w.main:
		return []
	return w.main.hosts.filter(func(h): return h.kind == "roam" and h.state == "live" and not h.called and Species.has(h.species) and not h.species.begins_with("custom:")).map(func(h): return h.species)


func look_out_for() -> Array:
	# [page, who is out for it]: an unseen page the critters on the desk could
	# do now, else one of kinds the player has met, else any; the easiest tier
	# first, and another each hour. None that a setting keeps from happening.
	_coming_kinds = {}
	var left := Book.find(seen(), {"seen": "not"}).filter(func(p): return not _beyond(p) and _held_up(p).is_empty())
	if left.is_empty() or not w.main.economy.seen_log_enabled:
		return []
	var out := [] if w.main.paused else out_now()
	var now := left.filter(func(p): return p.chapter != "yours" and not Book.could(p, out).is_empty())
	var two := now.filter(func(p): return p.who.size() > 1)
	var known := left.filter(func(p): return p.who.all(func(side): return side.any(_met)))
	var of: Array = left
	for better in [two, now, known.filter(func(p): return p.who.all(func(side): return side.any(func(sp): return _met(sp) and _comes(sp)))), known]:
		if not better.is_empty():
			of = better
			break
	if seen().is_empty():
		var easy := of.filter(func(p): return p.chapter == "habits")   # something any critter does, to begin with
		of = of if easy.is_empty() else easy
	var least: int = of.map(func(p): return int(p.points)).min()
	of = of.filter(func(p): return p.points == least)
	var p: Dictionary = of[int(w.main.economy.now() / 3600.0) % of.size()]
	return [p, Book.could(p, out) if p in now else []]


static func out_text(who: Array) -> String:
	# "The kitten and the otter are both out."
	var names := who.map(func(sp): return Collection.species_name(sp).to_lower())
	if names.size() < 2:
		return "The %s is out." % names[0]
	return "Two %ss are out." % names[0] if names[0] == names[1] else "The %s and the %s are both out." % names


func _look_out() -> Control:
	var c := K.c
	var found := look_out_for()
	if found.is_empty():
		return null
	_strip_says = _strip_text(found)
	var p: Dictionary = found[0]
	var b := _row_button(false, 66)
	b.add_theme_stylebox_override("normal", K.box(c.surface, 16))
	b.add_theme_stylebox_override("hover", K.box(c.nav_h, 16))
	var h := K.hbox(14)
	# Who would be in it, side by side: a scene this small is only a smudge.
	var well := PanelContainer.new()
	well.add_theme_stylebox_override("panel", K.box(c.ph_bg, 12))
	well.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var pair := K.hbox(0)
	var cast: Array = found[1]
	if cast.is_empty():   # the first of its kinds, a kitten where any will do: the clearest shape
		for side in p.who:
			cast = cast + [side[0]]
	for i in cast.size():
		if Species.has(cast[i]):
			var view := CritterView.make(cast[i], 42, 48, 0.42, "sit", false, 1 if i == 0 and cast.size() > 1 else -1, [], true, {}, _colour(cast[i]))
			view.material = Light.shadow(_dusk())
			pair.add_child(view)
	well.add_child(K.margins(pair, 6, 0, 6, 0))
	h.add_child(well)
	var v := K.vbox(0)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(UI.label("A page you could see now" if not found[1].is_empty() else "A page to look out for", 12, c.ink2, 700))
	v.add_child(UI.label(p.name, 17, c.ink, 600, true))
	h.add_child(v)
	var says := UI.label(out_text(found[1]) if not found[1].is_empty() else p.hint, 14, c.ink2, 600)
	says.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	says.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	says.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	says.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	says.max_lines_visible = 2
	h.add_child(says)
	h.add_child(UI.icon(Icons.line("right", 16, c.ink2)))
	_lay(b, h, 10, 22)
	b.pressed.connect(func():
		turn_to(p.id)
		w.rebuild(false))
	b.set_meta("book", "strip")
	_strip = b
	return b


static func _strip_text(found: Array) -> String:
	return "" if found.is_empty() else "%s %s" % [found[0].id, found[1]]


# ------------------------------------------------------------ two facing pages

func list_name() -> String:
	if by.has("chapter"):
		return Book.chapter_name(by.chapter)
	if by.has("critter"):
		return Collection.species_name(by.critter)
	if by.has("stamp"):
		return "%s stamps" % str(by.stamp).capitalize()
	return "New" if by.has("ids") else "Every page"


func _spread() -> Control:
	var c := K.c
	var both := K.hbox(0)
	both.custom_minimum_size.y = HIGH
	var found := _in_list()

	var l := PanelContainer.new()
	l.custom_minimum_size.x = LIST_W
	var ls := K.box(c.surface, 16)
	ls.corner_radius_top_right = 0
	ls.corner_radius_bottom_right = 0
	l.add_theme_stylebox_override("panel", ls)
	l.add_child(K.margins(_list(found), 12, 12, 10, 12))
	both.add_child(l)

	var r := PanelContainer.new()
	r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var rs := K.box(c.thing, 16)
	rs.corner_radius_top_left = 0
	rs.corner_radius_bottom_left = 0
	r.add_theme_stylebox_override("panel", rs)
	var inner: Control = _page(Book.page(id)) if Book.has(id) else _none()
	r.add_child(K.margins(inner, 21, 18, 21, 14))
	both.add_child(r)
	# The open book under them: its cover and the leaves still to turn show
	# past the right and the foot, as on the front.
	var open := PanelContainer.new()
	open.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	var under := Under.new()
	under.board = _board()
	under.mouse_filter = Control.MOUSE_FILTER_IGNORE
	open.add_child(under)
	open.add_child(K.margins(both, 0, 0, EDGE, EDGE))
	var fold := Fold.new()
	fold.mouse_filter = Control.MOUSE_FILTER_IGNORE
	open.add_child(fold)
	return open


class Under extends Control:
	var board := Color.BLACK

	func _draw() -> void:
		draw_style_box(UI.box(board.darkened(0.26), 16), Rect2(0, 8, size.x, size.y - 8))
		# Two leaves, in the shade of paper the pages are: one white line past a
		# dark page was taken for a fault in the drawing.
		var leaves := ["#6F5BA6", "#4F3E80"] if Palette.is_dark() else ["#EADFF7", "#D3C2EA"]
		draw_style_box(UI.box(Color(leaves[0]), 16), Rect2(3, 6, size.x - 5, size.y - 8))
		draw_style_box(UI.box(Color(leaves[1]), 16), Rect2(3, 4, size.x - 7, size.y - 8))


class Fold extends Control:
	# The dip between the two pages, and the ribbon that keeps the place.
	func _draw() -> void:
		var dark := Color(0.05, 0.0, 0.12, 0.30 if Palette.is_dark() else 0.10)
		var none := Color(dark, 0.0)
		var high := size.y - EDGE
		for side in [-18.0, 24.0]:
			draw_polygon(PackedVector2Array([Vector2(LIST_W, 0), Vector2(LIST_W + side, 0), Vector2(LIST_W + side, high), Vector2(LIST_W, high)]),
				PackedColorArray([dark, none, none, dark]))
		var x := LIST_W - 36.0
		draw_colored_polygon(PackedVector2Array([Vector2(x, 0), Vector2(x + 14, 0), Vector2(x + 14, 42), Vector2(x + 7, 34), Vector2(x, 42)]), Color("#F590B4"))


func _board() -> Color:
	return Color("#5A3FA0") if w.dark else Color("#7C5BC4")


func _none() -> Control:
	_nothing = UI.wrap("", 15, K.c.ink2, 460)
	_say_nothing(_in_list())
	return _nothing


func _say_nothing(found: Array) -> void:
	# Where a page would be, while none is open: why the list is empty, or
	# that it no longer is (the words that emptied it were taken out).
	if not is_instance_valid(_nothing):
		return
	if not found.is_empty():
		_nothing.text = "Pick a page from the list."
	elif by.get("words", "") != "":
		_nothing.text = "No page here has those words in it."
	else:
		_nothing.text = {"seen": "None of these seen yet.", "not": "All of these seen. The rarer the critters in a scene, the better its stamp."}.get(by.get("seen", ""), "Nothing here yet.")


func _list(found: Array) -> Control:
	var c := K.c
	var v := K.vbox(8)
	var back := K.button("Contents", "bq", "left", true, func():
		id = ""
		w.rebuild(false))
	back.set_meta("book", "contents")
	back.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(back)
	v.add_child(K.margins(UI.label(list_name(), 20, c.ink, 600, true), 12, 0, 0, 0))
	var of := by.duplicate()
	of.erase("seen")
	of.erase("words")
	if not by.has("stamp") and not by.has("ids"):
		var all := Book.find(seen(), of)
		_count = UI.label("", 13, c.ink2, 700)
		_recount()
		v.add_child(K.margins(_count, 12, 0, 0, 0))
		var kinds := ["", "seen", "not"]
		var pick := K.seg(["All", "Seen", "Not seen"], kinds.find(by.get("seen", "")), func(i):
			by["seen"] = kinds[i]
			_list_y = 0
			var now := _in_list()
			if not now.any(func(p): return p.id == id):
				id = NONE if now.is_empty() else now[0].id
				_unfold()
			w.rebuild(false))
		pick.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		for i in 3:
			pick.get_child(0).get_child(i).set_meta("book", "pick:%d" % i)
		if all.size() > SHORT or by.get("seen", "") != "":
			v.add_child(pick)
		else:
			pick.free()
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.follow_focus = true
	_rows = Control.new()
	_rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	# Typed words narrow the list as they are typed; the page stays put.
	_field = K.text_field(by.get("words", ""), "Find a page", 40, func(t: String):
		by["words"] = t
		var now := _in_list()
		_lay_lines(now)
		_say_nothing(now)
		_turner()
		sc.scroll_vertical = 0
		_show_lines(0))
	_field.text_submitted.connect(func(_t):   # Enter opens the first of them
		var now := _in_list()
		if not now.is_empty() and by.get("words", "") != "":
			id = now[0].id
			_unfold()
			w.rebuild(false))
	if of.is_empty() or Book.find(seen(), of).size() > SHORT or by.get("words", "") != "":
		v.add_child(K.margins(_field, 0, 0, 10, 0))
	else:
		_field.free()
		_field = null
	_bar(sc)
	sc.add_child(K.margins(_rows, 0, 0, 10, 0))
	sc.get_child(-1).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_child(sc)
	_lay_lines(found)
	_settle(sc, _list_y)
	sc.get_v_scroll_bar().value_changed.connect(func(y):
		_list_y = int(y)
		_show_lines(_list_y))
	sc.resized.connect(func():   # its height is known only now: the open page's line may be under the edge of it
		if sc.size.y > 0.0 and sc.size.y != _view:
			_view = sc.size.y
			_settle(sc, _list_y))
	return v


func _recount() -> void:
	var of := by.duplicate()
	of.erase("seen")
	of.erase("words")
	var all := Book.find(seen(), of).filter(func(p): return not _beyond(p))
	var got := all.filter(_did).size()
	_counts = "It can fill %d pages: %d done" % [all.size(), got] if by.has("critter") else "%d of %d seen" % [got, all.size()]
	var shut := Book.find(seen(), of).size() - all.size()
	if shut > 0:   # or "0 of 1" stands over a list of fifteen
		_counts += ", %d locked" % shut


func _lay_lines(found: Array) -> void:
	# What stands where in the list, folded chapters left out. No more than
	# what shows is ever built (_show_lines), so a list of hundreds opens as
	# fast as one of ten.
	_lines = []
	_up = {}
	for r in _rows.get_children():
		_rows.remove_child(r)
		r.queue_free()
	var words: String = by.get("words", "")
	if is_instance_valid(_count):
		_count.text = _counts if words == "" else "%d page%s found" % [found.size(), "" if found.size() == 1 else "s"]
	# Typed words: the pages with them in their names stand first (book.gd find).
	var named := found.filter(func(p): return Book.named(p, words)).size() if words != "" else 0
	var apart := named > 0 and named < found.size()
	var group := ""
	var y := 0
	for i in found.size():
		var p: Dictionary = found[i]
		var of: String = "" if by.has("chapter") else str(p.chapter)
		if apart and i < named:
			of = "In the name"
		elif apart and (of == "" or found.size() - named <= LONG):   # more than that keep their chapters
			of = "Other matches"
		if of != group:
			group = of
			_lines.append({"y": y, "high": HEAD, "head": group})
			y += HEAD
		if words == "" and _folded.has(group):
			continue
		_lines.append({"y": y, "high": ROW, "page": p})
		y += ROW
	if found.is_empty():
		var why := "No page like that. Try a critter, or what it does." if words != "" else "None left." if by.get("seen", "") == "not" else "None yet."
		_rows.add_child(K.margins(UI.wrap(why, 13, K.c.ink2, LIST_W - 50), 8, 6, 0, 0))
		y = 80
	_rows.custom_minimum_size.y = y


func _show_lines(top: float) -> void:
	# The lines that show from `top` down are built, those far out of sight let
	# go, but for one the keyboard is on.
	if not is_instance_valid(_rows):
		return
	var from := top - SPARE * ROW
	var to := top + maxf(_view, HIGH) + SPARE * ROW
	var changed := false
	for i in _up.keys():
		var l: Dictionary = _lines[i]
		if (l.y + l.high < from or l.y > to) and not _up[i].has_focus():
			_up[i].queue_free()
			_up.erase(i)
	for i in _lines.size():
		var l: Dictionary = _lines[i]
		if _up.has(i) or l.y + l.high < from or l.y > to:
			continue
		var n := _line(l)
		_rows.add_child(n)
		_up[i] = n
		changed = true
	if changed:   # Tab goes down the list, whichever were built first
		var order := _up.keys()
		order.sort()
		for i in order:
			_up[i].move_to_front()


func _line(l: Dictionary) -> Control:
	var n: Control = _list_row(l.page) if l.has("page") else _head(l.head)
	n.set_anchors_preset(Control.PRESET_TOP_WIDE)
	n.offset_top = l.y
	n.offset_bottom = l.y + l.high - (1 if l.has("page") else 0)
	return n


func _head(group: String) -> Control:
	# The name over a chapter's part of the list. A click folds it away, or out.
	var c := K.c
	var chapters: bool = by.get("words", "") == "" and Book.CHAPTERS.any(func(ch): return ch[0] == group)
	var l := UI.label(_heading(group), 15, c.ink, 600, true)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	l.size_flags_vertical = Control.SIZE_EXPAND_FILL
	if not chapters:
		return K.margins(l, 12, 4, 0, 4)
	var b := _row_button(false, HEAD)
	var h := K.hbox(6)
	h.add_child(K.margins(l, 0, 0, 0, 4))
	h.get_child(0).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var way := UI.icon(Icons.line("right" if _folded.has(group) else "down", 14, c.ink2))
	way.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(way)
	b.tooltip_text = "Show this chapter" if _folded.has(group) else "Fold this chapter away"
	_lay(b, h, 12, 8)
	b.pressed.connect(func():
		if not _folded.erase(group):
			_folded[group] = true
		_lay_lines(_in_list())
		_show_lines(_list_y)
		for i in _up:
			if _lines[i].get("head", "") == group:
				_up[i].grab_focus())
	return b


func _heading(chapter: String) -> String:
	# A chapter's name over its part of a list, with how far through that part
	# is, or how many the list has of it.
	if not Book.CHAPTERS.any(func(ch): return ch[0] == chapter):
		return chapter
	if by.get("words", "") != "":
		return Book.chapter_name(chapter)
	var here := by.duplicate()
	here.erase("seen")
	here["chapter"] = chapter
	var all := Book.find(seen(), here).filter(func(p): return not _beyond(p))
	if by.has("stamp") or by.has("ids"):   # only some of the chapter: no "of"
		return "%s   %d" % [Book.chapter_name(chapter), all.size()]
	var got := all.filter(_did).size()
	var says: String = {"seen": "%d seen" % got, "not": "%d to see" % (all.size() - got)}.get(by.get("seen", ""), "%d of %d" % [got, all.size()])
	return "%s   %s" % [Book.chapter_name(chapter), says]


func _settle(sc: ScrollContainer, y: int) -> void:
	# The list where it was, and the open page's line in sight.
	var high := 0
	for l in _lines:
		high = l.y + l.high
		if l.has("page") and l.page.id == id and (l.y < y or high > y + _view):
			# With what is round it, and a whole line at the top.
			var top: float = l.y - _view * 0.4
			for o in _lines:
				if o.y >= top:
					y = o.y
					break
	var bar := sc.get_v_scroll_bar()
	bar.max_value = maxf(bar.max_value, high)   # it learns how long the list is only when it is laid out
	bar.page = _view
	sc.scroll_vertical = y
	_list_y = clampi(y, 0, maxi(0, high - int(_view)))
	_show_lines(_list_y)


func _bar(sc: ScrollContainer) -> void:
	# The list's scroll bar in the page's own colours.
	var bar := sc.get_v_scroll_bar()
	var c := K.c
	bar.custom_minimum_size.x = 6
	bar.add_theme_stylebox_override("scroll", K.box(Color.TRANSPARENT, 3))
	for k in ["grabber", "grabber_highlight", "grabber_pressed"]:
		bar.add_theme_stylebox_override(k, K.box(c.track if k == "grabber" else c.sec_line, 3))


func _list_row(p: Dictionary) -> Control:
	var c := K.c
	var got: bool = seen().has(p.id)
	var b := _row_button(p.id == id, 34)
	var h := K.hbox(9)
	if _beyond(p):
		h.add_child(UI.icon(Icons.line("lock", 15, c.ink2)))
	else:
		h.add_child(UI.icon(_badge(Book.tier_of(int(seen()[p.id].best)) if got else p.tier, got, p.id == id)))
	var n := UI.label(p.name, 14, c.ink if got or p.id == id else c.ink2, 800 if _did(p) else 600)
	n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	n.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	h.add_child(n)
	if got and seen()[p.id].get("new", false) == true and p.id != id:
		h.add_child(_new_chip())
	_lay(b, h, 8)
	b.set_meta("book", "page:" + str(p.id))
	b.pressed.connect(func():
		id = p.id
		_unfold()   # found by its name in a folded chapter
		w.rebuild(false))
	return b


func _badge(tier: String, got: bool, on := false) -> Texture2D:
	var c := K.c
	return Icons.badge(tier, 15, Palette.tier(tier, w.dark).fill, c.badge_line) if got else Icons.badge(tier, 15, c.nav_sel if on else c.surface, c.ink2 if on else c.ink3, true)


func _page(p: Dictionary) -> Control:
	var c := K.c
	var got: bool = seen().has(p.id)
	var shut := _beyond(p)
	var v := K.vbox(8)
	v.add_child(_scene(p, _did(p)))   # in a critter's list a page only others have done is its shadow still
	if shut:
		_shut(v, p)
	elif got:
		_found(v, p, seen()[p.id])
	else:
		_unfound(v, p)
	if got and not _behind:
		seen()[p.id]["new"] = false
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(gap)
	_foot = K.hbox(8)
	_turner()
	v.add_child(K.margins(_foot, -14, 0, -14, 0))   # their words, not their buttons' edges, in line with the page
	return v


func _scene(p: Dictionary, got: bool) -> Control:
	var well := PanelContainer.new()
	well.custom_minimum_size = stage_size
	if got:
		Light.put(well, w.dark, 14, false, "stage")
	else:
		# The same stage with its lamp turned down.
		Light.put(well, w.dark, 14, false, "stage")
		well.get_child(0).modulate.a = 0.35
	var who := _players(p, got)
	if not got and not by.has("critter"):   # those on the desk now, if they could do it: "you could see now" shows them
		var could := [] if w.main.paused else Book.could(p, out_now())
		if not could.is_empty():
			who = could.map(func(sp): return [sp, "", _colour(sp)])
	if who.is_empty():
		return well   # a kind this version does not have
	_coming = _put_stage.bind(well, p, got, who)
	_coming_who = who
	_come()
	return well


func _players(p: Dictionary, got: bool) -> Array:
	# Who plays a page's scene, as book_stage.gd takes them: those that earned
	# its stamp, or for one not seen whoever would do it. [] if one of them is
	# a kind this version does not have.
	var cast: Array = seen()[p.id].get("cast", []) if got else []
	if not Book.fits(p, cast):
		cast = Book.default_cast(p)
	if by.has("critter") and (not got or _did(p)):
		cast = _with(p, cast, str(by.critter))
	if not cast.all(func(k): return Species.has(Book.unpack(str(k))[0])):
		return []
	var who := cast.map(func(k): return Book.unpack(str(k)))
	for u in who:
		if u[2] == "":
			u[2] = _colour(u[0])
	return who


static func _with(p: Dictionary, cast: Array, sp: String) -> Array:
	# In one critter's own list its pages are played by that critter, though
	# another earned the stamp: a squirrel clicked is a squirrel shown.
	if cast.any(func(k): return str(k).get_slice(":", 0) == sp):
		return cast
	for i in p.who.size():
		if sp in p.who[i]:
			cast = cast.duplicate()
			cast[i] = Book.cast_key(sp, "legendary" if Species.is_special(sp) else "common")
			break
	return cast


func _come() -> void:
	if _coming.is_valid() and Stage.ready_for(_coming_who):
		var put := _coming
		_coming = Callable()
		put.call()


func _put_stage(well: Control, p: Dictionary, got: bool, who: Array) -> void:
	if not is_instance_valid(well):
		return
	stage = Stage.make(p.act, who, int(stage_size.x), int(stage_size.y), p.who.size() > 1)
	stage.promised = Book.flag_of(p)
	stage.size_flags_horizontal = Control.SIZE_SHRINK_CENTER   # never stretched: a wider page is more stage around it
	stage.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if got:
		stage.ready.connect(stage.play)
	else:
		stage.shade(_dusk())
		stage.ready.connect(stage.freeze_soon.bind(float(Book.POSES.get(p.id, 0.5))))
	well.add_child(stage)


static func _dusk() -> Color:
	# A shadow on the page's stage: further from its ground than the
	# Collection's (Palette `sil`), so what it is up to can be made out.
	return K.c.sil.lerp(K.c.accent, 0.5)


func _found(v: VBoxContainer, p: Dictionary, e: Dictionary) -> void:
	var c := K.c
	var tier := Book.tier_of(int(e.get("best", 0)))
	var h := K.hbox(12)
	var words := K.vbox(4)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.add_child(UI.label(p.name, 24, c.ink, 600, true))
	var note := UI.wrap(p.line, 16, c.ink, 340 + spare)
	note.add_theme_font_override("font", slanted())
	words.add_child(note)
	var again := K.button("Watch again", "bs", "play", true, func():
		if is_instance_valid(stage) and stage._shade:
			_come_out(p)
		elif is_instance_valid(stage):
			stage.play())
	var row := K.hbox(12)
	row.add_child(again)
	if not _did(p):
		row.add_child(UI.label(_not_by(by.critter), 13, c.ink2, 700))
	words.add_child(K.margins(row, 0, 5, 0, 2))
	h.add_child(words)
	var on = e.get("best_at")   # a better stamp has the day it was bettered
	var s := Stamp.make(tier, day(int(on if on is int or on is float else e.get("first", 0))))
	s.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	h.add_child(s)
	if e.get("new", false) == true:
		s.press()
	v.add_child(h)
	var facts := K.hbox(34)
	var who := _by_whom(p, e)
	var times := int(e.get("count", 1))
	for f in [["First seen", day(int(e.get("first", 0)))], ["Seen", "%d time%s" % [times, "" if times == 1 else "s"]], ["Stamp earned by", who]]:
		if f[1] == "":
			continue
		var f_v := K.vbox(1)
		f_v.add_child(UI.label(f[0], 12, c.ink2, 700))
		var says := UI.label(f[1], 14, c.ink, 800)
		if says.get_combined_minimum_size().x > 230.0:   # a kind of another version's may be called anything
			says.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			says.custom_minimum_size.x = 230
		f_v.add_child(says)
		facts.add_child(f_v)
	v.add_child(facts)
	var up := _better(p, e)
	v.add_child(_next_line(up[0], up[1], up[2]))
	var all := _done_by(p)
	if all != null:
		v.add_child(all)


static func _not_by(sp: String) -> String:
	return "Not by %s yet" % UI.a(Collection.species_name(sp).to_lower())


func _come_out(p: Dictionary) -> void:
	# A critter's shadow on a page others have done: they come and do it.
	var well: Control = stage.get_parent()
	well.remove_child(stage)
	let_go()
	well.get_child(0).modulate.a = 1.0
	var list := by
	by = {}
	var who := _players(p, true)
	by = list
	if who.is_empty():
		return
	_coming = _put_stage.bind(well, p, true, who)
	_coming_who = who
	_come()


func _done_by(p: Dictionary) -> Control:
	# Every kind that can be on this page: those that have done it, and the
	# shadows of those still to come. Free leaves out who it can never meet.
	var all := Species.DATA.keys().filter(func(sp): return Book.can_be_in(p, sp) and (Book.did(seen(), p.id, sp) or not Species.meetable([sp], w.pages._full()).is_empty()))
	if all.size() < 2:
		return null
	var c := K.c
	var h := K.hbox(10)
	var says := K.vbox(1)
	says.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	says.add_child(UI.label("Done by", 12, c.ink2, 700))
	var done := all.filter(func(sp): return Book.did(seen(), p.id, sp)).size()
	says.add_child(UI.label("%d of %d" % [done, all.size()], 14, Palette.tier("legendary", w.dark).ink if done == all.size() else c.ink, 800))
	says.custom_minimum_size.x = 56
	h.add_child(says)
	var faces := K.hbox(0)
	for sp in all:
		var at := Control.new()   # a still swaps itself for its picture, which keeps this place
		at.custom_minimum_size = Vector2(minf(38.0, 400.0 / all.size()), 34)
		at.tooltip_text = Collection.species_name(sp) if Book.did(seen(), p.id, sp) else _not_by(sp)
		var view := CritterView.picture(sp, 44, 34, 0.3, [], _colour(sp))   # kept: there at once on the next page
		view.position.x = (at.custom_minimum_size.x - 44) / 2
		view.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if not Book.did(seen(), p.id, sp):
			view.material = Light.shadow(_dusk())
		at.add_child(view)
		faces.add_child(at)
	h.add_child(faces)
	return h


func _by_whom(p: Dictionary, e: Dictionary) -> String:
	# Who earned the stamp, by name.
	var cast: Array = e.get("cast", [])
	if cast.size() > p.who.size():
		cast = []
	var who := ", ".join(cast.map(func(k):
		var u := Book.unpack(str(k))
		return Collection.critter_name(u[0], str(k).get_slice(":", 1), u[1])))
	if cast.size() == 2 and who.get_slice(", ", 0) == who.get_slice(", ", 1):   # one long name twice is wider than the page
		who = who.get_slice(", ", 0)
		who = "Two %ss" % (who.to_lower() if str(cast[0]).ends_with(":common") else who)   # "Two kittens", "Two Calico kittens"
	return who


func _better(p: Dictionary, e: Dictionary) -> Array:
	# [the stamp there is still to get, how to get it in a sentence, whether it has the best].
	var tier := Book.tier_of(int(e.get("best", 0)))
	var ladder := Book.rungs(p)
	var next := Book.next_stamp(p, int(e.get("best", 0)))
	var up: String = ladder[mini(ladder.find(tier) + 1, ladder.size() - 1)] if next != "" else ladder[-1]
	var such := _such_as(p, up)
	if next != "" and such != "":
		such = UI.a(such)
		next = "%s would earn this page %s stamp." % [such.left(1).to_upper() + such.substr(1), UI.a(up.capitalize())]
		if p.who.size() > 1 and up in ["epic", "legendary"]:   # one line, or the page is taller than the book
			next = "For %s stamp: %s, or %s." % [UI.a(up.capitalize()), such, "two Rare critters" if up == "epic" else "an Epic with a Rare"]
	elif next != "" and up == "legendary" and p.who.size() > 1 and not p.who.any(func(side): return side.any(Species.is_special)):
		next = "For a Legendary stamp: an Epic critter with a Rare one."   # no visitor has a part in it
	if next != "" and not w.main.settings.value("world.rarity"):
		next = "No better stamps come while Rarity tiers are off, in Settings."
	return [up, next if next != "" else "This is the best stamp it can have.", next == ""]


const NO_TIERS := "Seeing it earns a stamp. Better ones come when Rarity tiers are on, in Settings, World."


func _such_as(p: Dictionary, tier: String) -> String:
	# A critter that would earn it, by name ("Snow kitten"), or "": no one
	# critter makes a Mythic, and free is not told of one it can't have.
	for side in p.who:
		for sp in side:
			if not _comes(sp):
				continue
			if tier == "legendary" and str(Species.row(sp).get("rarity_max", "")) == "legendary":
				return Collection.species_name(sp).to_lower()
			if tier in ["rare", "epic"] and Species.version_for(sp, tier) != "" and Book.TIERS.find(w.main.settings.sp(sp, "tier_max")) >= Book.TIERS.find(tier):
				return Collection.critter_name(sp, tier)
	return ""


func _unfound(v: VBoxContainer, p: Dictionary) -> void:
	var c := K.c
	v.add_child(UI.label(p.name, 24, c.ink, 600, true))
	v.add_child(UI.label("Not seen yet", 13, c.ink2, 700))
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", K.box(c.surface, 12))
	var how := K.vbox(3)
	how.add_child(UI.label("How to see it", 14, c.ink, 800))
	var held := _held_up(p)
	var to: Array = held if not held.is_empty() else ["", "Open the Shop", "shop"] if "Shop" in p.hint else []   # what is in the Shop is no help while a setting is in the way
	if not held.is_empty():   # what is in the way first: a treat is no help until it is gone
		how.add_child(UI.wrap(held[0], 14, c.acc_ink, 310 + spare))
	how.add_child(UI.wrap(p.hint if held.is_empty() else str(p.hint).trim_suffix(TREAT), 14, c.ink_body, (440.0 if to.is_empty() else 310.0) + spare))
	if held.is_empty() and p.chapter != "yours":   # the rest need nothing from the player
		how.add_child(UI.wrap(("Nothing to do: it" if to.is_empty() else "It") + " comes by itself, and fills in even if you miss it.", 13, c.ink2, (440.0 if to.is_empty() else 310.0) + spare))
	var row := K.hbox(12)
	how.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(how)
	if not to.is_empty():
		var go := K.button(to[1], "bs", "", true, func(): w.go(to[2]))
		go.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(go)
	card.add_child(K.margins(row, 14, 11, 14, 12))
	v.add_child(card)
	v.add_child(_stamp_to_come(p))


func _stamp_to_come(p: Dictionary) -> Control:
	var top: String = Book.rungs(p)[-1]
	var says := "Seeing it earns a stamp: the rarer the critter, the better, up to %s." % top.capitalize()
	if Book.rungs(p).size() == 1:
		says = "Always %s stamp." % UI.a(top.capitalize())
		for side in p.who:
			if side.all(Species.is_special) and Species.meetable(side, w.pages._full()).size() > 0:
				says += " %s can't be called: it turns up on its own." % ("The " + Collection.species_name(side[0]).to_lower() if side.size() == 1 else "A Legendary visitor")
				break
	elif not w.main.settings.value("world.rarity"):
		says = NO_TIERS
	return _next_line(top, says)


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
	var who := UI.a(kind)
	v.add_child(UI.wrap("The %s only visits in the full edition. %s" % [kind, str(p.hint).trim_prefix(who.left(1).to_upper() + who.substr(1) + ". ")], 14, c.ink_body, 440 + spare))
	var b := K.button("Get the full edition", "bp", "", false, func(): w.go("codes"))
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(K.margins(b, 0, 2, 0, 6))
	v.add_child(_stamp_to_come(p))


func _next_line(tier: String, says: String, got := false) -> Control:
	# The stamp there is still to get, in a sentence.
	var c := K.c
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", K.box(c.surface, 12))
	var h := K.hbox(10)
	h.add_child(UI.icon(Icons.badge(tier, 18, Palette.tier(tier, w.dark).fill, c.badge_line) if got else Icons.badge(tier, 18, c.surface, Palette.tier(tier, w.dark).ink, true)))   # dotted: still to get
	var l := UI.wrap(says, 14, c.ink_body, 420 + spare)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	card.add_child(K.margins(h, 14, 7, 14, 7))
	return card


func _turner() -> void:
	# Previous and Next through the list as it stands, typed words and all. A
	# chapter read from end to end runs on into the next: it is one book.
	# The open page need not be in it: a sighting can move it to another list
	# while it is being read, and the page stays.
	if not is_instance_valid(_foot):
		return
	for ch in _foot.get_children():
		_foot.remove_child(ch)
		ch.queue_free()
	var found := _in_list()
	var here := int(Book.page(id).n)
	var at := -1
	for i in found.size():
		if found[i].id == id:
			at = i
	for d in [-1, 1]:
		var to := ""
		if at >= 0:   # as the list stands: typed words put names first
			to = found[at + d].id if at + d >= 0 and at + d < found.size() else ""
		else:
			var side := found.filter(func(p): return (int(p.n) - here) * d > 0)
			side.sort_custom(func(a, b): return (int(a.n) - int(b.n)) * d < 0)
			to = "" if side.is_empty() else side[0].id
		var says := "Previous" if d < 0 else "Next"
		var into := ""
		if to == "" and by.has("chapter") and by.get("seen", "") == "" and by.get("words", "") == "":
			var on := Book.pages().filter(func(p): return (int(p.n) - here) * d > 0)
			if not on.is_empty():
				var p: Dictionary = on[0 if d > 0 else -1]
				to = p.id
				into = p.chapter
				says = Book.chapter_name(into)
		var b := K.button(says, "bq", "left" if d < 0 else "right", true, func():
			if into != "":
				by = {"chapter": into}
				_list_y = 0
			id = to
			_unfold()
			w.rebuild(false))
		b.set_meta("book", "turn:%d" % d)
		if to == "":
			_off(b)
			b.modulate.a = 0.45
		if d > 0:
			b.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			var n := UI.label("Page %d of %d" % [at + 1, found.size()] if at >= 0 else "", 13, K.c.ink2, 700)
			n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			_foot.add_child(n)
		_foot.add_child(b)


static var _slant: FontVariation

static func slanted() -> Font:
	# The keeper's own hand: Nunito leaning over (it has no italic here).
	if _slant == null:
		_slant = FontVariation.new()
		var plain: Font = UI.font(600)
		_slant.base_font = plain
		if plain is FontVariation:   # a variation of a variation starts from the file: its weight again
			_slant.base_font = plain.base_font
			_slant.variation_opentype = plain.variation_opentype
		_slant.variation_transform = Transform2D(Vector2(1, 0.0), Vector2(0.18, 1), Vector2.ZERO)
	return _slant


static func day(unix: int) -> String:
	if unix <= 0:   # not in the save
		return ""
	var d := Time.get_datetime_dict_from_unix_time(unix + int(Time.get_time_zone_from_system().get("bias", 0)) * 60)
	var says := "%d %s" % [d.day, ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][d.month - 1]]
	return says if d.year == Time.get_date_dict_from_system().year else "%s %d" % [says, d.year]
