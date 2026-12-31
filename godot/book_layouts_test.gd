extends SceneTree
## The Behaviour Book as the player meets it (gui/book_album.gd), and the two
## layouts of cards and ticks the Admin page can put in its place: each holds
## the same pages, asked for in the same ways, and stays as quick at 400 of
## them. The open book they are all built on is book_page_test.gd's.
## Run: godot --headless --path godot --script res://book_layouts_test.gd

const Kept := preload("res://ui_kept_test.gd")
const Pages := preload("res://gui/settings_pages.gd")
const Settings := preload("res://settings.gd")
const Economy := preload("res://economy.gd")
const Codes := preload("res://codes.gd")
const Customs := preload("res://customs.gd")
const Palette := preload("res://gui/palette.gd")
const K := preload("res://gui/controls.gd")
const Book := preload("res://book.gd")
const Admin := preload("res://admin.gd")
const Stamp := preload("res://gui/stamp.gd")

const ROOT := "user://book_layouts_test"
var fails := 0
var checks := 0
var w
var book
var game


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func ids(of: Array) -> Array:
	return of.map(func(p): return p.id)


func listed() -> Array:
	var out := {}   # once each: a page can be under New and in its chapter
	for l in book._lines:
		if l.has("page"):
			out[l.page.id] = true
	return out.keys()


func same(a: Array, b: Array) -> bool:
	a = a.duplicate()
	b = b.duplicate()
	a.sort()
	b.sort()
	return a == b


func all_in(n: Node) -> Array:
	var out := []
	for ch in n.get_children():
		if not ch.is_queued_for_deletion():
			out.append(ch)
			out.append_array(all_in(ch))
	return out


func tagged(what: String) -> Button:
	for n in all_in(w):
		if n is Button and str(n.get_meta("book", "")) == what:
			return n
	return null


func press(what: String, called: String) -> void:
	var b := tagged(what)
	check(b != null, "%s: there is a button for %s" % [called, what])
	if b != null:
		b.pressed.emit()
	await process_frame
	await process_frame


func _initialize() -> void:
	await process_frame
	DirAccess.make_dir_recursive_absolute(ROOT)
	Customs.dir = ROOT.path_join("custom")
	K.c = Palette.colours(true)
	game = load("res://book_page_test.gd").Game.new()
	game.settings = Settings.new()
	game.settings.path = ROOT.path_join("settings.json")
	game.codes = Codes.new()
	game.codes.path = ROOT.path_join("codes.json")
	game.economy = Economy.new()
	game.economy.save_path = ROOT.path_join("economy.json")
	w = Kept.Win.new()
	w.main = game
	w.pages = Pages.new(w)
	root.add_child(w)
	w._closed = -INF   # never shown, and a slow PC takes over a minute: the page is not let go (settings_window.gd KEEP)
	check(Admin.BOOK_LAYOUTS[0][1] == w.pages.book.get_script().resource_path, "Admin's first layout is the one the game starts with")
	for size in [0, 400]:
		if size > 0:
			Admin.fill_book(size)
		else:
			Book.rebuild()
		for l in Admin.BOOK_LAYOUTS.filter(func(x): return not x[1].ends_with("book_page.gd")):
			await _layout(l[0] + (" at %d" % size if size > 0 else ""), l[1])
	Book.rebuild()
	w.queue_free()
	game.free()
	preload("res://critters/dragon.gd").finish_reading()
	print("book_layouts_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)


func _layout(called: String, script: String) -> void:
	check(load(script).can_instantiate(), "%s: its script loads" % called)
	if not load(script).can_instantiate():
		return
	w.pages.book = load(script).new(w)
	book = w.pages.book
	# An empty book, a full one, and one begun.
	for much in [0, 1, 2]:
		var got := {}
		for p in Book.pages():
			if much == 1 or (much == 2 and int(p.n) % 3 != 0):
				got[p.id] = {"first": 1766000000, "count": 2, "best": p.points, "cast": Book.default_cast(p), "new": int(p.n) % 40 == 1}
		game.economy.book = got
		book.id = ""
		book.by = {}
		w.go("book")
		await process_frame
		await process_frame
		check(w.overflow() == 0, "%s, %s: no wider than its room, %d over" % [called, ["empty", "full", "begun"][much], w.overflow()])
		check(w._body.get_combined_minimum_size().y <= book.HIGH + 120, "%s: nor taller, %d" % [called, w._body.get_combined_minimum_size().y])
	var got: Dictionary = game.economy.book
	if book.fronted:
		await _first_page(called, got)
	if book.fronted:   # past its first page, to its cards
		await press("open", called)
	check(book._up.size() < 90, "%s: only what shows of it is built: %d of %d" % [called, book._up.size(), book._lines.size()])
	# Every line is met on the way down, where it belongs.
	var met := {}
	var wrong := 0
	var y := 0
	while y < book._rows.custom_minimum_size.y:
		book._show_lines(y)
		for i in book._up:
			met[i] = true
			wrong += int(absf(book._up[i].position.y - book._lines[i].y) > 0.5)
		y += 300
	check(met.size() == book._lines.size() and wrong == 0, "%s: scrolled to its end it all comes by: %d of %d, %d out of place" % [called, met.size(), book._lines.size(), wrong])
	# Each way of asking gets the pages the book itself finds.
	for ask in [{"chapter": Book.CHAPTERS[1][0]}, {"seen": "yes"}, {"seen": "no"}, {"species": "otter"}, {"words": "nap"}, {"chapter": Book.CHAPTERS[0][0], "seen": "no", "species": "kitten"}]:
		book.id = ""
		book.by = ask.duplicate()
		w.rebuild(false)
		await process_frame
		var want := ids(Book.find(got, ask))
		check(same(listed(), want) or (want.size() > book._most() and listed().all(func(i): return i in want)), "%s: asked for %s it lists those: %d, %d" % [called, ask, listed().size(), want.size()])
		check(w.overflow() == 0, "%s: and fits, %d over" % [called, w.overflow()])
	# Nothing picked stays on unseen: what was typed goes when something is
	# picked, typing looks in the whole book, and Every page brings it all back.
	book.by = {"words": "nap"}
	w.rebuild(false)
	await press("chapter:" + Book.CHAPTERS[1][0], called)
	check(book.by == {"chapter": Book.CHAPTERS[1][0]}, "%s: a chapter picked, what was typed is gone: %s" % [called, book.by])
	book.by = {"stamp": "rare", "seen": "not"}
	w.rebuild(false)
	book._field.text = "nap"
	book._field.text_changed.emit("nap")
	await process_frame
	await process_frame
	check(book.by == {"words": "nap"} and same(listed(), ids(Book.find(got, {"words": "nap"}))), "%s: typing looks in the whole book: %s" % [called, book.by])
	for way in ["chapter:", "every"]:
		book.by = {"critter": "otter", "seen": "not"}
		w.rebuild(false)
		await press(way, called)
		check(book.by.is_empty() and tagged("every") == null, "%s: %s brings every page back" % [called, way])
	# A page opens from the list, and what is new stops being so.
	book.by = {}
	book.id = ""
	w.rebuild(false)
	await process_frame
	var fresh: Array = Book.pages().filter(func(p): return got.get(p.id, {}).get("new", false))
	check(not fresh.is_empty(), "there are new pages")
	await press("page:" + fresh[0].id, called)
	check(book.id == fresh[0].id and not got[fresh[0].id].new, "%s: a click on a new page opens it, and it is new no more" % called)
	if book.fronted:
		check(listed().size() == Book.pages().size() and w.overflow() == 0, "%s: every page is beside the open one, and it fits: %d, %d over" % [called, listed().size(), w.overflow()])
		await _stamps_of_its_own(called, got, fresh[0].id)
		book._field.text = "nap"
		book._field.text_changed.emit("nap")
		await process_frame
		await process_frame
		check(book.id == "" and same(listed(), ids(Book.find(got, {"words": "nap"}))), "%s: typed words put the cards found in the open page's place" % called)
		book._field.grab_focus()
		check(book.escape() and not book._asked(), "%s: Esc empties Find first" % called)
		await process_frame
		await process_frame
		await press("page:" + fresh[0].id, called)
		check(book.escape() and book.id == "" and not book._at_front(), "%s: and from a page goes back to the cards" % called)
		# Esc is one step at a time from a page found by typing, too.
		book.by = {"words": "nap"}
		book.id = fresh[0].id
		w.rebuild(false)
		await process_frame
		book._field.grab_focus()
		check(book.escape() and book.id == "" and book.by == {"words": "nap"}, "%s: Esc from a page found by typing goes back to those found: %s" % [called, book.by])
		await process_frame
		book._field.text = ""
		book._field.text_changed.emit("")
		await process_frame
		await process_frame
		check(not book._asked() and tagged("every") == null and not book._at_front(), "%s: Find emptied, it is every page again" % called)
		# Back finds the cards where they were, but not at another lot's place.
		for other in [false, true]:
			book.by = {}
			book.id = ""
			book._list_y = 300
			w.rebuild(false)
			await process_frame
			await process_frame
			book._list_y = 300
			book._open(fresh[0].id)
			await process_frame
			if other:
				await press("pick:2", called)
			book._back()
			check(book._list_y == (0 if other else 300), "%s: back to the cards%s: %d" % [called, ", others by now, at their top" if other else " where they were", book._list_y])
			await process_frame
		# A wider window (maximised) has the cards fill the book, as many on each side.
		var was: Vector2i = w.size
		book.by = {}
		# A small screen has the same design drawn smaller, where a rounded pixel can go missing:
		# with a page wider than its room, the wheel pushed it sideways (seen at 150% on 1280 x 800).
		var scale_was: float = w.content_scale_factor
		for small in [Vector2i(1034, 714), Vector2i(1017, 703)]:
			w.content_scale_factor = small.y / 760.0
			w.size = small
			w.rebuild()
			check(w.overflow() == 0, "%s: on a small screen, %s, no wider than its room: %d over" % [called, small, w.overflow()])
		w.content_scale_factor = scale_was
		for wide in [1100, 1400, 1900]:
			w.size = Vector2i(int(wide * w.content_scale_factor), was.y)
			for i in 4:
				book.tend(0.1)
				await process_frame
			var on_it: Array = book._lines.filter(func(l): return l.has("page"))
			var right: float = on_it.map(func(l): return l.x + l.wide).max()
			check(absf(right - book._room) < book._across + 1.0 and book._across % 2 == 0 and absf(book._room - (wide - 348.0)) < 2.0 and w.overflow() == 0, "%s: %d wide, the cards fill it: %d of %d, %d to a row, %d over" % [called, wide, right, book._room, book._across, w.overflow()])
		w.size = was
		for i in 4:
			book.tend(0.1)
			await process_frame
		check(book.escape() and book._at_front() and not book.escape(), "%s: then to the first page, and only then shuts the window" % called)
	elif book._opens():
		check(book.escape() and book.id == "" and not book.escape(), "%s: Esc goes back to the cards, and only then shuts the window" % called)
	# A note's click lands on its page.
	var last: Dictionary = Book.pages()[-1]
	book.turn_to(last.id)
	w.go("book")
	await process_frame
	check(book.id == last.id and w.overflow() == 0, "%s: a note opens its own page" % called)


func _stamps_of_its_own(called: String, got: Dictionary, back: String) -> void:
	# In a critter's own list a card has a stamp once that critter has done the
	# page, not before; in every other list, once anybody has.
	for sp in ["kitten", ""]:
		for open in ["", back]:   # the cards, and the small ones beside an open page
			book.by = {} if sp == "" else {"critter": sp}
			book.id = open
			w.rebuild(false)
			await process_frame
			await process_frame
			var with := 0
			var without := 0
			var wrong := []
			for p in Book.pages():
				var b := tagged("page:" + str(p.id))
				if b == null or not got.has(p.id):
					continue
				var marked: bool = b.get_children().any(func(n): return n is TextureRect or n.get_script() == Stamp)
				with += int(marked)
				without += int(not marked)
				if marked != Book.did(got, p.id, sp):
					wrong.append(p.id)
			check(wrong.is_empty() and with > 0 and (sp == "" or without > 0), "%s: %s, %s: stamps on what it did and nowhere else: %d with, %d without, wrong %s" % [called, sp if sp != "" else "every page", "beside a page" if open != "" else "the cards", with, without, wrong])
	book.by = {}
	book.id = back
	w.rebuild(false)
	await process_frame


func _first_page(called: String, got: Dictionary) -> void:
	# It holds still while nothing changes, whatever the settings say, and with
	# nothing new or left to see keeps no room for it.
	for on in [true, false]:
		game.economy.seen_log_enabled = on
		book._now_for = []   # as when the window is first opened
		w.rebuild(false)
		book.tend(0.1)
		var row: Control = book._next
		for i in 3:
			book.tend(0.1)
		check(is_instance_valid(row) and book._next == row, "%s: its cards hold still%s" % [called, "" if on else " with nothing being recorded"])
	game.economy.seen_log_enabled = true
	w.rebuild(false)
	await process_frame
	var high: float = w._body.get_child(-1).get_combined_minimum_size().y
	check(high <= book.HIGH + book.EDGE, "%s: the first page is no taller than its window has room for: %d" % [called, high])
	var all := {}
	for p in Book.pages():
		all[p.id] = {"first": 1766000000, "count": 2, "best": p.points, "cast": Book.default_cast(p), "new": false}
	game.economy.book = all
	w.rebuild(false)
	await process_frame
	check(not book._next.visible, "%s: every page seen, no empty row" % called)
	# Two new pages, and beside them who is out: long names are said shorter, not over the edge.
	var two := {}
	for p in Book.pages().slice(0, 2):
		two[p.id] = {"first": 1766000000, "count": 1, "best": p.points, "cast": Book.default_cast(p), "new": true}
	game.economy.book = two
	for names in [["kitten", "otter"], ["hedgehog", "rabbit"], ["golden_kitten", "hedgehog"], ["golden_kitten", "squirrel"]]:
		game.hosts = names.map(func(sp): return load("res://book_page_test.gd").Out.new(sp))
		w.rebuild(false)
		await process_frame
		var says := all_in(book._next).filter(func(n): return n is Label and n.text.ends_with(" out."))
		check(w.overflow() == 0 and says.size() == 1, "%s: two new pages, %s out: it fits, and says so: %d over, %s" % [called, names, w.overflow(), says.map(func(n): return n.text)])
	# With more new pages than fit, Show all stands in one heading and not the other: the cards under them still line up.
	game.hosts = ["kitten", "otter"].map(func(sp): return load("res://book_page_test.gd").Out.new(sp))
	for p in Book.pages().slice(2, 4):
		game.economy.book[p.id] = two.values()[0].duplicate(true)
	w.rebuild(false)
	await process_frame
	var heads: Array = book._next.get_children().map(func(v): return v.get_child(0).get_combined_minimum_size().y)
	check(heads.size() == 2 and heads[0] == heads[1] and all_in(book._next).any(func(n): return n is Button and n.text == "Show all 4"), "%s: four new pages, the cards under both headings stand in one line: %s" % [called, heads])
	# With one page left to see the words have the empty room beside its card.
	var left: Dictionary = Book.pages().filter(func(p): return p.who.size() > 1 and not Book.could(p, ["kitten", "panda"]).is_empty())[0]
	game.hosts = ["kitten", "panda"].map(func(sp): return load("res://book_page_test.gd").Out.new(sp))
	game.economy.book = {}
	for p in Book.pages():
		if p.id != left.id:
			game.economy.book[p.id] = {"first": 1766000000, "count": 1, "best": p.points, "cast": Book.default_cast(p), "new": two.has(p.id)}
	w.rebuild(false)
	await process_frame
	check(w.overflow() == 0 and all_in(book._next).any(func(n): return n is Label and n.text.begins_with("The kitten and the panda are ")), "%s: one page left to see, and who is out is said beside it" % called)
	game.hosts = []
	# It begins calm: the critters they know and no row of ways to cut the book down, until they know more and it is half full.
	var kinds: Array = book._kinds()
	var known: Dictionary = game.economy.collection.duplicate()
	for met in [1, 6, 7, kinds.size()]:
		for part in [0.3, 0.6]:
			game.economy.collection = {}
			for sp in kinds.slice(0, met):
				game.economy.collection[sp + ":common"] = {"first": 1, "count": 3}
			game.economy.book = {}
			for p in Book.pages().slice(0, int(Book.pages().size() * part)):
				game.economy.book[p.id] = {"first": 1766000000, "count": 2, "best": p.points, "cast": Book.default_cast(p), "new": p.n < 9}
			w.rebuild(false)
			await process_frame
			var shown := all_in(w._body)
			var faces := shown.filter(func(n): return str(n.get_meta("book", "")).begins_with("face:"))
			var tools := shown.any(func(n): return n is Label and n.text == "Best stamps")
			var tall: float = w._body.get_child(-1).get_combined_minimum_size().y
			check(faces.size() == (met if met <= 6 and part < 0.5 else kinds.size()) and tools == (part > 0.5) and tagged("open") != null, "%s: %d met, %.1f of it seen: %d faces, the ways %s" % [called, met, part, faces.size(), tools])
			check(w.overflow() == 0 and tall <= book.HIGH + book.EDGE, "%s: %d met, %.1f of it seen, it fits: %d over, %d tall" % [called, met, part, w.overflow(), tall])
	game.economy.collection = known
	game.economy.book = got
	w.rebuild(false)
	await process_frame


func _process(_d: float) -> bool:
	return false
