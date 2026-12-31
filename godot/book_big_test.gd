extends SceneTree
## The Behaviour Book at 400 pages: it grows with every move and scene the
## game gets, so it has to stay quick and findable at a size it will not have
## for years. The Admin page makes such a book out of the real one (admin.gd
## fill_book: in no player's build); this proves what a player would find in it.
## Run: godot --headless --path godot --script res://book_big_test.gd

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

const ROOT := "user://book_big_test"
var fails := 0
var checks := 0
var w
var book                          # gui/book_page.gd
var game


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func some_seen() -> Dictionary:
	# Two pages in three seen, a few of them new.
	var got := {}
	for p in Book.pages():
		if int(p.n) % 3 != 0:
			got[p.id] = {"first": 1766000000, "count": 2, "best": p.points, "cast": Book.default_cast(p), "new": int(p.n) % 40 == 1}
	return got


func listed() -> Array:
	return book._lines.filter(func(l): return l.has("page")).map(func(l): return l.page.id)


func heads() -> Array:
	return book._lines.filter(func(l): return l.has("head")).map(func(l): return l.head)


func press(n: Button) -> void:
	n.pressed.emit()


func head(group: String) -> Button:
	for i in book._lines.size():
		if book._lines[i].get("head", "") == group:
			book._show_lines(book._lines[i].y)
			return book._up[i]
	return null


func nodes(n: Node) -> int:
	var c := 1
	for ch in n.get_children():
		if not ch.is_queued_for_deletion():
			c += nodes(ch)
	return c


func front() -> int:
	# Without the page to look out for: another each hour, and one for two
	# critters takes about 50 controls more than one for one. That is the hour,
	# not the size of the book (it failed for the hour from 16:00 on 2026-12-26).
	return nodes(w) - nodes(book._strip)


func typed(words: String) -> void:
	book._field.text = words
	book._field.text_changed.emit(words)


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
	book = load("res://gui/book_page.gd").new(w)   # the album is book_layouts_test.gd's
	w.pages.book = book
	root.add_child(w)
	w._closed = -INF   # never shown, and a slow PC takes over a minute: the page is not let go (settings_window.gd KEEP)

	# As it is today: everything unfolded, as it always was.
	Book.rebuild()
	var today := Book.pages().size()
	game.economy.book = some_seen()
	w.go("book")
	var front_today := front()
	book.open_list({})
	await process_frame
	var list_today := nodes(w)
	check(today < book.LONG and listed().size() == today, "today's book opens with every page in the list: %d of %d" % [listed().size(), today])
	press(head(heads()[0]))
	check(listed().size() < today and listed().all(func(id): return Book.page(id).chapter != heads()[0]), "and its chapters fold")
	press(head(heads()[0]))
	check(listed().size() == today, "and unfold")

	Admin.fill_book(400)
	var all: Array = Book.pages()
	check(all.size() == 400 and Book._by_id.size() == 400, "a book of 400 pages: %d" % all.size())
	var got := some_seen()
	game.economy.book = got

	# The front: the same size, whatever the book holds.
	book.id = ""
	w.go("book")
	await process_frame
	await process_frame
	check(absi(front() - front_today) < 60, "the front builds no more than it did: %d controls, %d" % [front(), front_today])
	check(w.overflow() == 0, "and is no wider than its room: %d over" % w.overflow())
	for i in all.size():   # hundreds of every stamp, and of what is new and not seen
		got[all[i].id] = {"first": 1766000000, "count": 2, "best": [0, 1, 2, 3, 6][i % 5], "cast": [], "new": i % 3 == 0}
		if i % 4 == 3:
			got.erase(all[i].id)
	w.rebuild(false)
	await process_frame
	check(w.overflow() == 0, "with a long count on every chip too: %d over" % w.overflow())
	got = some_seen()
	game.economy.book = got
	w.rebuild(false)
	await process_frame
	check(w._body.get_child(-1).get_combined_minimum_size().y <= book.HIGH + book.EDGE, "nor taller")

	# The whole book: folded but for the chapter it is open at.
	book.open_list({})
	await process_frame
	check(heads().size() == Book.CHAPTERS.size(), "every chapter's name is in the list: %d" % heads().size())
	var first: String = Book.page(book.id).chapter
	check(listed() == Book.find(got, {"chapter": first}).map(func(p): return p.id), "and only the pages of the one it is open at")
	check(absi(nodes(w) - list_today) < 60, "it builds no more than today's list: %d controls, %d" % [nodes(w), list_today])
	for ch in Book.CHAPTERS:
		if book._folded.has(ch[0]):
			press(head(ch[0]))
	check(listed() == all.map(func(p): return p.id), "every chapter unfolded, the list is the book in its order")
	check(book._up.size() < 45, "and only what shows of it is built: %d lines of %d" % [book._up.size(), book._lines.size()])
	# Down the list from end to end: every line is there when it is come to,
	# where it should be, once, and in the order Tab goes.
	var met := {}
	var wrong := 0
	var y := 0
	while y < book._rows.custom_minimum_size.y:
		book._show_lines(y)
		var up: Array = book._rows.get_children().filter(func(n): return not n.is_queued_for_deletion())
		for i in up.size():
			if i > 0 and up[i].offset_top <= up[i - 1].offset_top:
				wrong += 1
		for i in book._up:
			met[i] = true
			if book._up[i].offset_top != book._lines[i].y:
				wrong += 1
		y += 400
	check(met.size() == book._lines.size() and wrong == 0, "scrolled from end to end it all comes by, in order: %d of %d, %d out of place" % [met.size(), book._lines.size(), wrong])

	# The open page's line is in sight as soon as the page is, at any depth.
	for n in [3, 180, 399]:
		book.id = all[n].id
		w.rebuild(false)
		for wait in 2:
			var line: Dictionary = book._lines.filter(func(l): return l.has("page") and l.page.id == book.id)[0]
			check(line.y >= book._list_y and line.y + line.high <= book._list_y + book._view, "page %d is in sight in its list, %s" % [n, "once laid out" if wait else "at once"])
			await process_frame
			await process_frame
		var bar: ScrollBar = book._rows.get_parent().get_parent().get_v_scroll_bar()
		check(int(bar.value) == book._list_y, "and the list stands there: %d, %d" % [bar.value, book._list_y])

	# By name: its own name finds a page, first in the list, from wherever.
	var lost := []
	for p in all:
		var found: Array = Book.find(got, {"words": p.name})
		if found.is_empty() or found[0].name != p.name:
			lost.append(p.name)
	check(lost.is_empty(), "every page is first in the list for its own name: %s" % [lost.slice(0, 5)])
	typed("nap")
	var ids := listed()
	var names := ids.map(func(id): return "nap" in Book.page(id).name.to_lower())
	check(names[0] and not names[-1] and names.find(false) == names.count(true), "typed words put the pages of that name first")
	check(heads() == ["In the name", "Other matches"], "and say which are which: %s" % [heads()])
	typed("kit")
	check(heads()[0] == "In the name" and heads().size() > 3 and "friends" in heads(), "hundreds of others keep their chapters: %s" % [heads()])
	typed("nap")
	book.id = ids[0]
	w.rebuild(false)
	for b in book._foot.get_children():
		if b is Button and b.text == "Next":
			press(b)
			break
	check(book.id == ids[1], "Next goes down the list as it stands")
	typed("")
	check(heads().size() == Book.CHAPTERS.size(), "the words taken out, the chapters are back")

	# By critter and by stamp, from the front.
	for sp in ["kitten", "turtle", "dragon"]:
		book.open_list({"critter": sp})
		var hers := Book.find(got, {"critter": sp}).map(func(p): return p.id)
		for ch in book._folded.keys():
			var h := head(ch)
			if h != null:
				press(h)
		check(listed() == hers and hers.size() > 0, "every page a %s can be in: %d" % [sp, hers.size()])
	for t in Book.TIERS:
		book.open_list({"stamp": t})
		var of := Book.find(got, {"stamp": t}).size()
		check(heads().size() > 0 and book._folded.size() == (0 if of <= book.LONG else Book.CHAPTERS.size() - 1), "%s stamps: %d, folded only when they are many" % [t, of])
		check(book._heading(heads()[0]).ends_with("   %d" % Book.find(got, {"stamp": t, "chapter": heads()[0]}).size()), "its chapters say how many: " + book._heading(heads()[0]))

	# Turning into a folded chapter unfolds it, and folds none.
	book.open_list({})
	first = Book.page(book.id).chapter
	book.id = Book.find(got, {"chapter": first})[-1].id
	w.rebuild(false)
	for b in book._foot.get_children():
		if b is Button and b.text == "Next":
			press(b)
			break
	var into: String = Book.page(book.id).chapter
	check(into != first and book.id in listed() and Book.find(got, {"chapter": first})[0].id in listed(), "Next goes on into the next chapter, which unfolds, and the last stays")
	book._folded[into] = true
	w.rebuild(false)
	check(not book.id in listed(), "folded by hand, it stays folded when the page is drawn again")

	Book.rebuild()
	print("book_big_test: %d checks, %d failed" % [checks, fails])
	preload("res://critters/dragon.gd").finish_reading()   # none may outlive the scripts
	quit(1 if fails > 0 else 0)
