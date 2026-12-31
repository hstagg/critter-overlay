extends "res://gui/book_page.gd"
## The Behaviour Book as a sticker album. Its first page is the book's cover
## and contents, what is new and what the critters on the desk could do now;
## every way in opens on picture cards laid over its two pages, one to a page of
## the book, each a still of its scene (book_picture.gd) that plays while the
## pointer is on it, with a shadow in the place of each not seen yet. A click on
## one opens the page itself on the right, the cards beside it on the left, small.
##
## Over the cards are the ways to cut them down: a chapter, a critter, seen or
## not, a stamp, typed words; the head of the pages says which.
##
## How it came about (three layouts, twelve players): design/behaviour-book.
## Two that lost live on it for the Admin page, and have no first page of their
## own (`fronted`): book_cards.gd and book_ticks.gd.
##
## The pages, their words, stamps and replays are book_page.gd's. Like its
## list, only the cards that show are ever built, so 400 open as fast as 40.

const Picture := preload("res://gui/book_picture.gd")

const GAP := 12
const TITLE := 34                  # px a group's name takes
const AFTER := 10                  # and what is left clear under a group
const FACE := 76
const HEAD_HIGH := 44               # px, the strip that says what the cards are cut down to
const NOW := "You could see now"
const SMALL := Vector2(84, 46)     # a card's picture beside an open page

var fronted := true                # a first page of its own, before the cards
var _whole := false                # every card, asked for by name: not the first page
var _next: Control = null          # the first page's row of cards: new, and to see now
var _across := 4                   # cards to a row
var _tall := 146                   # px a card is high
var _room := 752.0                 # px they have across, the scroll bar left out
var _wall_y := 0                   # where the cards were when a page was opened from them
var _wall_for := {}                # and what they were cut down to
var _across_page := 788.0          # px the page was laid out for: a maximised window has more
var _wider := 0.0                  # s the window has had another width
var _says: HBoxContainer = null    # what the cards are cut down to, over them
var _sc: ScrollContainer = null
var _now_for := []                 # who was out when "You could see now" was last laid out
var _hot: Control = null           # the card the pointer is on, whose scene plays


func _init(window: Window) -> void:
	super(window)
	row_high = 32
	w.visibility_changed.connect(func():
		if not w.visible:
			Picture.forget())


func _beside() -> bool:
	# A page is open, with the cards small beside it.
	return fronted and id != ""


func build(body: VBoxContainer) -> void:
	_says = null
	if fronted:
		_across_page = _page_wide()
		_room = 217.0 if _beside() else _across_page - 36.0
		_across = 1 if _beside() else _to_a_row()
		_tall = 56 if _beside() else 146
	super(body)


func _page_wide() -> float:
	return maxf(780.0, floorf(w.size.x / w.content_scale_factor) - w.SIDE_W - 80)   # 788, or a pixel less where the scale rounds down


func _to_a_row() -> int:
	return 2 * maxi(2, int((_across_page - 36.0) / 380.0))   # as many on either page of the book


func turn_to(page: String) -> void:
	super(page)
	by = {}
	_whole = false
	_wall_y = 0


func open_list(what: Dictionary) -> void:
	by = what.duplicate()
	_whole = true
	if by.get("seen", "") == "new":
		by = {"ids": _in_list().map(func(p): return p.id)}   # the list stands while each is looked at
	id = ""
	_list_y = 0
	w.rebuild(false)


func let_go() -> void:
	_hot = null
	super()


# ------------------------------------------------------------ the wall

func _at_front() -> bool:
	return fronted and not _whole and not _asked()


func _front() -> Control:
	return _first_page() if _at_front() else _cards()


func _first_page() -> Control:
	var all := Book.pages()
	var got := Book.find(seen(), {"seen": "seen"}).size()
	var shut := all.filter(_beyond).size()
	# Seven of seven new players called it crammed: until the book is half full it has no row of ways to cut it down,
	# and until they have met more than a few, only the critters they know.
	var ways := _ways(got, all.size() - shut) if got * 2 >= all.size() - shut else null
	var out := K.vbox(5 if ways != null else 9)
	out.custom_minimum_size.y = HIGH + EDGE
	var top := K.hbox(20)
	top.add_child(_cover())
	top.add_child(_contents(got, all.size() - shut, shut))
	out.add_child(top)
	_next = _new_and_now()
	out.add_child(_next)
	if ways != null:
		out.add_child(ways)
	var met := _kinds().filter(_met)
	var few := ways == null and not met.is_empty() and met.size() <= 6
	var who := K.vbox(0)
	who.add_child(UI.label("What each critter does", 17 if few else 14, K.c.ink, 600, true))
	who.add_child(_known(met) if few else _filters())
	out.add_child(who)
	if got == 0:   # an empty book has no Every page button to do the same
		top.get_child(0).focus_mode = Control.FOCUS_ALL
	return out


func _to_all(got: int) -> Control:
	if got == 0:
		return null
	var b := _way("Every page", null, {})
	b.set_meta("book", "open")
	return b


func _known(met: Array) -> Control:
	# The critters they have met, big enough to know their own.
	var h := K.hbox(4)
	for sp in met:
		var b := _small_face(sp, true)
		b.custom_minimum_size.x = minf(112.0, 600.0 / met.size())
		h.add_child(b)
	var more := _kinds().filter(func(sp): return not _met(sp) and not Species.meetable([sp], w.pages._full()).is_empty()).size()   # free never meets the dragon
	var rest := UI.label("%d more to meet" % more, 13, K.c.ink2, 700)
	rest.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(K.margins(rest, 8, 0, 0, 0))
	return h


func _first_ways(_row: Control) -> void:
	pass   # Every page is beside the count (_to_all)


func _how(got: int, to_see: int, shut: int) -> String:
	var says := super(got, to_see, shut)
	if Customs.ids().is_empty() or got == to_see or not w.main.economy.seen_log_enabled:
		return says
	return "Your critters fill these in while you are at your PC. Those you made don't."


func _new_and_now() -> Control:
	# What was filled in since they last looked, and beside it what the critters
	# on the desk could do at this moment.
	var row := K.hbox(GAP)
	row.custom_minimum_size.y = TITLE + _tall
	var fresh := Book.find(seen(), {"seen": "new"})
	var now := _could_now()
	var n: int = _across if now[1].is_empty() else 2
	var wide := floorf((_across_page - GAP * (_across - 1)) / _across)
	var parts := []
	if not fresh.is_empty():
		n = mini(n, fresh.size())
		parts.append(["New", "", fresh.slice(0, n), {"seen": "new"} if fresh.size() > n else {}])
	else:
		n = 0
	if not now[1].is_empty():
		parts.append([now[0], now[2], now[1].slice(0, _across - n), {}])
	row.visible = not parts.is_empty()
	for g in parts:
		var v := K.vbox(0)
		var head := _title({"head": g[0], "note": g[1], "ask": g[3], "wide": (wide + GAP) * (_across - n) - GAP})
		head.custom_minimum_size.y = TITLE
		v.add_child(head)
		var cards := K.hbox(GAP)
		for p in g[2]:
			var b := _card(p, wide, g[0] == NOW)
			b.custom_minimum_size = Vector2(wide, _tall)
			cards.add_child(b)
		v.add_child(cards)
		row.add_child(v)
	return row


func _cards() -> Control:
	var v := K.vbox(10)
	v.custom_minimum_size.y = HIGH + EDGE
	v.add_child(_chapters())
	v.add_child(_filters())
	var inside := K.vbox(0)
	inside.add_child(_top_strip())
	inside.add_child(_wall())
	v.add_child(_bound(inside, 14))
	return v


func _bound(inside: Control, side: int) -> Control:
	# The book lying open: its cover and leaves under the two pages, the dip
	# between them and the ribbon that keeps the place.
	var open := PanelContainer.new()
	open.size_flags_vertical = Control.SIZE_EXPAND_FILL
	open.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	var under := Under.new()
	under.board = _board()
	under.mouse_filter = Control.MOUSE_FILTER_IGNORE
	open.add_child(under)
	var sheet := PanelContainer.new()
	sheet.add_theme_stylebox_override("panel", K.box(K.c.surface, 16))
	var dip := Dip.new()
	dip.under = HEAD_HIGH + 4.0 if fronted else 0.0
	dip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sheet.add_child(dip)
	sheet.add_child(K.margins(inside, side, 0, side - 8 if side < 20 else side, 0))
	open.add_child(K.margins(sheet, 0, 0, EDGE, EDGE))
	return open


class Dip extends Control:
	var under := 0.0   # px at the top it leaves clear, for the words there

	func _draw() -> void:
		var dark := Color(0.05, 0.0, 0.12, 0.34 if Palette.is_dark() else 0.10)
		var none := Color(dark, 0.0)
		var x := size.x * 0.5
		var wide := GAP * 0.5 + 2.0   # it lies between the cards, not behind them
		for s in [-wide, wide]:
			draw_polygon(PackedVector2Array([Vector2(x, under), Vector2(x + s, under), Vector2(x + s, size.y), Vector2(x, size.y)]),
				PackedColorArray([dark, none, none, dark]))
		# The ribbon hangs out at the foot, clear of the words.
		var y := size.y + EDGE
		draw_colored_polygon(PackedVector2Array([Vector2(x + 40, y), Vector2(x + 54, y), Vector2(x + 54, y + 18), Vector2(x + 47, y + 12), Vector2(x + 40, y + 18)]), Color("#F590B4"))


func _top_strip() -> Control:
	# Never scrolled away: what the cards are, and all, seen or not.
	var h := K.hbox(12)
	h.custom_minimum_size.y = HEAD_HIGH
	if fronted:
		var back := K.button("Contents", "bq", "left", true, home)
		back.set_meta("book", "contents")
		back.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(back)
	_says = K.hbox(10)
	_says.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(_says)
	var pick := _seen_or_not()
	pick.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(pick)
	return K.margins(h, -4 if fronted else 4, 4, 8, 0)


func home() -> void:
	by = {}
	id = ""
	_whole = false
	_list_y = 0
	w.rebuild(false)


func _say(found: Array) -> void:
	if not is_instance_valid(_says):
		return
	if _beside():
		_says.get_child(0).text = _asked_for() if _asked() else "Every page"
		_says.get_child(0).tooltip_text = _says.get_child(0).text
		_says.get_child(1).text = _how_many(found.size()).trim_suffix(" seen")
		return
	for ch in _says.get_children():
		_says.remove_child(ch)
		ch.queue_free()
	var c := K.c
	if _asked():
		var told := _told(found.size(), _how_many(found.size()))
		told.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_says.add_child(told)
		return
	var got := Book.find(seen(), {"seen": "seen"}).size()
	var to_see := Book.pages().size() - Book.pages().filter(_beyond).size()
	_says.add_child(UI.label("%d of %d pages seen" % [got, to_see] if got > 0 else "No pages seen yet", 20, c.ink, 600, true))
	_says.add_child(_bar_of(got, to_see))


func _bar_of(got: int, of: int) -> Control:
	var bar := UI.bar(float(got) / maxf(1.0, of), K.c.track, K.c.accent)
	bar.custom_minimum_size.x = 104
	bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return bar


func _top() -> Control:
	var h: Control = super()
	if fronted or id == "" or not _opens():
		var gap := Control.new()
		gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(gap)
		_field = K.text_field(by.get("words", ""), "Find a page", 40, func(t: String):
			var front := _at_front() or _beside()   # an open page gives way to the cards found
			_whole = true
			_wall_y = 0
			if fronted:
				id = ""
			if front or t == "" or by.keys() != ["words"] or not is_instance_valid(_sc):   # Find looks in the whole book, whatever was picked
				by = {"words": t} if t != "" else {}
				_list_y = 0
				w.rebuild.call_deferred(false)
				return
			by = {"words": t}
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


func escape() -> bool:
	# Esc goes back from an open page to the cards it was among; there it
	# empties Find, and then goes to the first page.
	if _beside():
		_back()
		return true
	if super():
		return true
	if not _opens() or (id == "" and (_at_front() or not fronted)):
		return false
	if id == "":
		home()
	else:
		_back()
	return true


func _back() -> void:
	# To the cards as they were left; from the top, if they are others by now.
	var on := w.gui_get_focus_owner()
	if on != null and on != _field:   # the keyboard stays on the page's card
		on.set_meta("book", "page:" + id)
	id = ""
	_list_y = _wall_y if by == _wall_for else 0
	w.rebuild(false)


func _opens() -> bool:
	# Whether a page takes the wall's place.
	return true


func _open(page: String) -> void:
	if id == "":
		_wall_y = _list_y
		_wall_for = by.duplicate()
		_list_y = 0
	id = page
	w.rebuild(false)


func _ask(what: String, of: String) -> void:
	# One of the ways to cut the wall down, put on or taken off. "Every page"
	# takes all of them off; what was typed, or picked where it no longer
	# shows, never stays behind unseen.
	_whole = true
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
	var faces := HFlowContainer.new()
	faces.add_theme_constant_override("h_separation", 0)
	faces.add_theme_constant_override("v_separation", 4)
	var kinds := _kinds()
	var wide := clampi(int(_across_page) / maxi(kinds.size(), 1), 62, 70)   # one row to a dozen kinds, then two
	for sp in kinds:
		var b := _small_face(sp)
		b.custom_minimum_size.x = wide
		faces.add_child(b)
	# Its height from the start: a flow knows it only once it has been laid out.
	var lines := ceili(float(kinds.size()) / (int(_across_page) / wide))
	faces.custom_minimum_size.y = lines * FACE + (lines - 1) * 4
	return faces


func _kinds() -> Array:
	return Species.DATA.keys().filter(func(sp): return Book.pages().any(func(p): return Book.can_be_in(p, sp)))


func _small_face(sp: String, big := false) -> Button:
	var c := K.c
	var on: bool = by.get("critter", "") == sp
	var b := _row_button(on, 102 if big else FACE)
	if on:
		for k in ["normal", "hover", "pressed"]:
			b.add_theme_stylebox_override(k, K.box(c.chip_sel, 11, c.acc_ink, 2))
	b.tooltip_text = "Every critter" if on else "What the %s does" % Collection.species_name(sp).to_lower()
	b.set_meta("book", "face:" + sp)
	var room := Vector2(84, 62) if big else Vector2(50, 42)
	var view := CritterView.make(sp, int(room.x), int(room.y), 0.55 if big else 0.37, "sit", false, -1, [], true, {}, _colour(sp))
	if not _met(sp):
		view.material = Light.shadow(_dusk())
	var at := Control.new()   # a still swaps itself for its picture, which keeps this place
	at.custom_minimum_size = room
	at.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	at.add_child(view)
	var v := K.vbox(0)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(at)
	var name := UI.label(Collection.species_name(sp), 13 if big else 11, c.ink if on or _met(sp) else c.ink2, 700)
	name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(name)
	var of := Book.find(seen(), {"critter": sp}).filter(func(p): return not _beyond(p))
	var count := UI.label("%d of %d" % [of.filter(func(p): return Book.did(seen(), p.id, sp)).size(), of.size()] if _met(sp) else "", 12 if big else 10, c.ink2, 600)
	count.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(count)
	_lay(b, v, 0)
	b.pressed.connect(func(): _ask("critter", "" if on else sp))
	return b


func _focus_again(body: Control, key: String, ring: bool) -> void:
	# The keyboard's card may be out of sight: the cards don't jump to it.
	var y := _list_y
	super(body, key, ring)
	if id == "" and is_instance_valid(_sc):
		_sc.scroll_vertical = y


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
	if not _asked() and not fronted:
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
	return 1000000 if _beside() else _across * 2   # a list shows all of it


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
	var got := mine.filter(_did).size()
	if mine.is_empty():
		return "in the full edition"
	return "%d of %d %s" % [got, mine.size(), _seen_word()] + (", %d in the full edition" % (all.size() - mine.size()) if all.size() > mine.size() else "")


func _seen_word() -> String:
	return "done" if by.get("critter", "") != "" else "seen"   # a critter's count is what it did itself


func _could_now() -> Array:
	# [name, pages, who is out]: unseen pages the critters on the desk could do
	# at this moment, those for two first; else ones to look out for.
	_coming_kinds = {}
	var out := _now_out()
	_now_for = [out, w.main.paused]
	if not w.main.economy.seen_log_enabled:
		return ["", [], ""]
	var left := Book.find(seen(), {"seen": "not"}).filter(func(p): return p.chapter != "yours" and not _beyond(p) and _held_up(p).is_empty())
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
	_say(found)
	var y := 0
	if not _asked() and not fronted:
		_lines.append({"y": 0, "high": _sum_high(), "sum": true})
		y = _sum_high() + AFTER
	elif not fronted and by.get("words", "") == "" and not is_instance_valid(_says):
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
		if fronted and of.size() == 1 and by.get("chapter", "") != "":   # its name is over it already
			y = _lay_group(g[2], y + 4)
			break
		_lines.append({"y": y, "high": TITLE, "head": g[0], "note": g[1], "ask": g[3]})
		y = _lay_group(g[2], y + TITLE, g[0] == NOW) + AFTER
	if found.is_empty():
		var top := y
		var why := "No page like that. Try a critter, or what it does." if by.get("words", "") != "" else "None left here." if by.get("seen", "") == "not" else "None yet."
		var say := K.margins(UI.wrap(why, 15, K.c.ink2, minf(460, _room - 8)), 4, 12, 0, 0)
		say.position.y = top
		_rows.add_child(say)
		y += 80
	_rows.custom_minimum_size.y = y


func _lay_group(pages: Array, y: int, now := false) -> int:
	var wide := floorf((_room - GAP * (_across - 1)) / _across)
	var step := _tall + (2 if _beside() else GAP)
	for i in pages.size():
		_lines.append({"y": y + (i / _across) * step, "high": _tall, "x": (i % _across) * (wide + GAP), "wide": wide, "page": pages[i], "now": now})
	return y + ceili(float(pages.size()) / _across) * step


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


func _asked_for() -> String:
	# What the cards were cut down to, in words.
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
	if by.get("words", "") != "":
		says.append("\u201c%s\u201d" % by.words)
	return ", ".join(says)


func _how_many(n: int) -> String:
	# How far through them the player is, or how many there are of what is
	# only part of a chapter's or a critter's.
	if by.get("critter", "") != "" and not _met(by.critter):
		return "not met yet"
	if ["seen", "stamp", "ids", "words"].any(func(k): return not by.get(k, "") in ["", []]):
		return _of_n(n)
	var mine := Book.find(seen(), by).filter(func(p): return not _beyond(p))
	return "%d of %d %s" % [mine.filter(_did).size(), mine.size(), _seen_word()] if not mine.is_empty() else _of_n(n)


func _told(n: int, many := "") -> Control:
	# That, how many there are, and the way back to all of them.
	var c := K.c
	var h := K.hbox(10)
	var what := UI.label(_asked_for(), 17, c.ink, 600, true)
	what.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	what.custom_minimum_size.x = minf(what.get_theme_font("font").get_string_size(what.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x + 2, 210)
	h.add_child(what)
	h.add_child(UI.label(many if many != "" else _of_n(n), 13, c.ink2, 700))
	var all := K.button("Show every page", "bq", "close", true, func(): _ask("chapter", ""))
	all.set_meta("book", "every")
	h.add_child(all)
	return h


func _title(l: Dictionary) -> Control:
	var c := K.c
	if _beside():
		return K.margins(UI.label(_heading(_key_of(l.head)), 14, c.ink, 600, true), 6, 6, 0, 0)
	var h := K.hbox(10)
	h.add_child(UI.label(l.head, 17, c.ink, 600, true))
	var note := UI.label(l.note, 13, c.ink2, 700)
	for ch in Book.CHAPTERS:
		if ch[1] == l.head and l.note.ends_with(_seen_word()) and by.get("seen", "") == "":
			var ask := by.duplicate()
			ask["chapter"] = ch[0]
			var of := Book.find(seen(), ask)
			var bar := _bar_of(of.filter(_did).size(), of.filter(func(p): return not _beyond(p)).size())
			h.add_child(K.margins(bar, 2, 3, 0, 0))
	h.add_child(K.margins(note, 0, 3, 0, 0))
	if l.head == NOW and l.has("wide"):   # over two cards there is no room for two long names
		var room: float = l.wide - 12.0 - h.get_child(0).get_minimum_size().x
		for says in [l.note, l.note.replace(" both", ""), "Two critters are out.", ""]:
			note.text = says
			if UI.font(700).get_string_size(says, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x < room - 2.0:
				break
	if not l.ask.is_empty():
		var gap := Control.new()
		gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(gap)
		var all := K.button("Show all %d" % Book.find(seen(), l.ask).size(), "bq", "right", true, func(): open_list(l.ask))
		all.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		all.custom_minimum_size.y = TITLE - 4   # the line has 4 px under it: taller, and the cards below stand lower than those beside them
		h.add_child(all)
	return K.margins(h, 2, 0, 0, 4)


static func _key_of(name: String) -> String:
	for ch in Book.CHAPTERS:
		if ch[1] == name:
			return ch[0]
	return name


func _sum_high() -> int:
	return 76


func _sum() -> Control:
	# How far through the book the player is, and the stamps they have.
	var c := K.c
	var got := Book.find(seen(), {"seen": "seen"}).size()
	var h := K.hbox(16)
	var small := Control.new()   # the book itself, a third of its size
	small.custom_minimum_size = Vector2(54, 68)
	small.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var cover := _cover()
	cover.scale = Vector2(0.25, 0.25)
	small.add_child(cover)
	_through(small)
	h.add_child(small)
	var how := "Pages fill in while you are at your PC." if got > 0 else "Each new thing your critters do fills in a page, as long as you are at your PC."
	if not w.main.economy.seen_log_enabled:
		how = "Nothing new goes in: Record what you meet is off, in Settings, App."
	var tell := UI.wrap(how, 14, c.ink2, 250 if got > 0 else 560)
	tell.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tell.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(tell)
	if got > 0:
		h.add_child(_stamps())
	return K.margins(h, 4, 0, 0, 0)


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
	var did := _did(p)   # in a critter's list a page only others have done keeps its shadow
	var shut := _beyond(p)
	if _beside():
		return _small_card(p, got, shut)
	var b := _row_button(false, _tall)
	b.clip_contents = false
	for s in [["normal", c.thing], ["hover", c.nav_sel], ["pressed", c.nav_sel]]:
		b.add_theme_stylebox_override(s[0], K.box(s[1], 14) if got else K.box(Color.TRANSPARENT if s[0] == "normal" else c.nav_h, 14, c.track, 2))   # an empty place for it
	b.add_theme_stylebox_override("focus", K.box(Color.TRANSPARENT, 14, c.acc_ink, 2))
	b.set_meta("book", "page:" + str(p.id))
	var pic := Vector2(wide, _tall - 48)
	var well := PanelContainer.new()
	well.custom_minimum_size = pic
	Light.put(well, w.dark, 14, true, "stage")
	if not did:
		well.get_child(0).modulate.a = 0.35
	var who := _players(p, did)
	if now and not got and not Book.could(p, _now_out()).is_empty():   # the ones on the desk, about to do it
		who = Book.could(p, _now_out()).map(func(sp): return [sp, "", _colour(sp)])
	if not who.is_empty():
		well.add_child(Picture.make(p, who, did, _dusk(), pic, w.content_scale_factor))
	well.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	b.add_child(well)
	var v := K.vbox(0)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.offset_left = 11
	v.offset_right = -8
	v.offset_top = pic.y + 4
	var name := UI.label(p.name, 14, c.ink if got or shut else c.ink2, 800)   # locked stays bright, as everywhere (locks_test.gd)
	name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	name.custom_minimum_size.x = wide - 19
	name.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(name)
	var under := K.hbox(6)
	if shut:
		under.add_child(UI.icon(Icons.line("lock", 13, c.acc_ink)))
	var times := int(seen()[p.id].get("count", 1)) if got else 0
	var says := UI.label("Full edition" if shut else _not_by(by.critter) if got and not did else "Seen %d time%s" % [times, "" if times == 1 else "s"] if got else "Not seen yet", 12, c.acc_ink if shut else c.ink2, 600)
	under.add_child(says)
	if did and seen()[p.id].get("new", false) == true:
		under.add_child(_new_chip())
	v.add_child(under)
	b.add_child(v)
	if did:   # a kitten's card has no stamp till a kitten has earned one; the page itself says whose it is
		var s := Stamp.make(Book.tier_of(int(seen()[p.id].best)), "", 40.0)
		s.position = Vector2(wide - 46, pic.y - 34)
		b.add_child(s)
	_through(well)
	_through(v)
	b.pressed.connect(func(): _open(p.id))
	if did:
		b.mouse_entered.connect(func(): _warm(b, well, p, who, pic))
		b.mouse_exited.connect(func(): _cool(b))
	return b


func _small_card(p: Dictionary, got: bool, shut: bool) -> Button:
	# Beside an open page: the same picture, small, and the page's name.
	var c := K.c
	var on: bool = p.id == id
	var b := _row_button(on, _tall)
	b.set_meta("book", "page:" + str(p.id))
	var well := PanelContainer.new()
	well.custom_minimum_size = SMALL
	well.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	Light.put(well, w.dark, 10, true, "stage")
	var did := _did(p)
	if not did:
		well.get_child(0).modulate.a = 0.35
	var who := _players(p, did)
	if not who.is_empty():
		var full := Vector2(floorf((_across_page - 36.0 - GAP * (_to_a_row() - 1)) / _to_a_row()), 98)   # as the big card has it: drawn once for both
		well.add_child(Picture.make(p, who, did, _dusk(), full, w.content_scale_factor, SMALL))
	var h := K.hbox(9)
	h.add_child(well)
	var v := K.vbox(1)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var name := UI.wrap(p.name, 13, c.ink if got or on or shut else c.ink2, _room - SMALL.x - 25)
	name.add_theme_font_override("font", UI.font(800 if did else 600))
	name.max_lines_visible = 2
	name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	v.add_child(name)
	h.add_child(v)
	_lay(b, h, 5)
	if did or shut:   # on the picture's corner
		var mark := UI.icon(Icons.line("lock", 14, c.acc_ink) if shut else _badge(Book.tier_of(int(seen()[p.id].best)), true))
		mark.position = Vector2(SMALL.x - 12, _tall - 22)
		mark.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(mark)
	if did and not on and seen()[p.id].get("new", false) == true:
		name.max_lines_visible = 1
		var chip := _new_chip()
		chip.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		v.add_child(chip)
		_through(chip)
	b.pressed.connect(func(): _open(p.id))
	return b


func _warm(b: Control, well: Control, p: Dictionary, who: Array, pic: Vector2) -> void:
	# The pointer rests on a card: its scene plays in it.
	_hot = b
	await b.get_tree().create_timer(0.2).timeout
	while _hot == b and is_instance_valid(well) and not Stage.ready_for(who):
		await w.get_tree().process_frame
	if _hot != b or not is_instance_valid(well):
		return
	if is_instance_valid(stage):
		stage.queue_free()
	stage = Stage.make(p.act, who, int(pic.x), int(pic.y), p.who.size() > 1)
	stage.promised = Book.flag_of(p)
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
	if fronted:
		return super()
	var v := K.vbox(6)
	var back := K.button("Back to the cards" if _asked() else "All pages", "bq", "left", true, _back)
	back.set_meta("book", "contents")
	back.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(K.margins(back, -14, 0, 0, 0))
	var inner := _page(Book.page(id)) if Book.has(id) else _none()
	inner.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(inner)
	var open := _bound(K.margins(v, 0, 6, 0, 10), 24)
	open.custom_minimum_size.y = HIGH + EDGE
	return open


func _list(_found: Array) -> Control:
	# The left page while one is open: the cards it was among.
	var c := K.c
	var v := K.vbox(4)
	var back := K.button("Contents" if _at_front() else "Back to the cards", "bq", "left", true, _back)
	back.set_meta("book", "contents")
	back.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(back)
	var says := K.hbox(8)
	var what := UI.label("", 17, c.ink, 600, true)
	what.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	what.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	what.mouse_filter = Control.MOUSE_FILTER_PASS
	says.add_child(what)
	says.add_child(UI.label("", 12, c.ink2, 700))
	_says = says
	v.add_child(K.margins(says, 6, 0, 14, 4))
	if not _at_front() and not by.has("ids") and by.get("words", "") == "" and by.get("stamp", "") == "":
		var pick := _seen_or_not()
		pick.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		v.add_child(pick)
	v.add_child(_wall())
	return v


func _recount() -> void:
	pass   # each group says its own


func tend(delta: float) -> void:
	super(delta)
	_wider = _wider + delta if fronted and _page_wide() != _across_page else 0.0
	if _wider > 0.2:   # maximised, or put back: once it has stopped changing
		_wider = 0.0
		w.rebuild()
		return
	if (id != "" and _opens()) or _asked() or _hot != null or _now_for == [_now_out(), w.main.paused]:
		return
	if _at_front():
		var on := w.gui_get_focus_owner()
		if is_instance_valid(_next) and not (on != null and _next.is_ancestor_of(on)):
			var was := _next
			_next = _new_and_now()
			was.add_sibling(_next)
			was.queue_free()
	elif not fronted and is_instance_valid(_rows):
		_lay_lines(_in_list())
		_show_lines(_list_y)
