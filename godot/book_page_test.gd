extends SceneTree
## Headless checks for gui/book_page.gd, the Collection's Behaviour Book tab:
## its front, its lists and its pages (seen, unseen, locked), built in the
## real Settings window with a stand-in game behind it (ui_kept_test.gd's).
## Run: godot --headless --path godot --script res://book_page_test.gd

const Kept := preload("res://ui_kept_test.gd")
const Pages := preload("res://gui/settings_pages.gd")
const Toasts := preload("res://gui/toast.gd")
const Settings := preload("res://settings.gd")
const Economy := preload("res://economy.gd")
const Codes := preload("res://codes.gd")
const Customs := preload("res://customs.gd")
const Species := preload("res://species.gd")
const Palette := preload("res://gui/palette.gd")
const Critter := preload("res://critters/critter.gd")
const K := preload("res://gui/controls.gd")
const Book := preload("res://book.gd")

const ROOT := "user://book_page_test"

var fails := 0
var checks := 0
var w
var book                          # gui/book_page.gd
var game


class Game extends "res://ui_kept_test.gd".StubGame:
	var hosts := []
	var all := true
	func full() -> bool:
		return all
	func met_variant(sp: String) -> String:   # main.gd's
		for v in Species.variants(sp):
			if economy.collection.has("%s:legendary:%s" % [sp, v]):
				return v
		return ""


class Out:
	var kind := "roam"
	var state := "live"
	var species := ""
	var called := false
	func _init(sp: String) -> void:
		species = sp


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func words() -> Array:
	return _walk(w).filter(func(n): return (n is Label or n is Button) and n.text != "" and not n.is_queued_for_deletion()).map(func(n): return n.text)


func _walk(n: Node) -> Array:
	var out := []
	for ch in n.get_children():
		if ch.is_queued_for_deletion():
			continue
		out.append(ch)
		out.append_array(_walk(ch))
	return out


func says(t: String) -> bool:
	return words().any(func(x): return t in x)


func press(t: String) -> bool:
	# The button of these words, or the row whose label they are, scrolled to if
	# it is a line of the list that does not show (only those that do are built).
	for l in book._lines if book.id != "" else []:
		if l.has("page") and l.page.name == t:
			book._show_lines(l.y)
	for n in _walk(w):
		if n is Button and not n.disabled and (n.text == t or _walk(n).any(func(l): return l is Label and l.text == t)):
			n.pressed.emit()
			return true
	return false


func list_rows() -> int:
	return book._lines.filter(func(l): return l.has("page")).size()


func come() -> void:
	# A dragon's page: its scene comes when its first sheet has been read.
	for i in 2000:
		if is_instance_valid(book.stage) and not book.stage.is_queued_for_deletion():
			return
		book.tend(0.01)
		await process_frame


func on_key() -> String:
	var f = w.gui_get_focus_owner()
	return f.get_meta("book", "") if f != null else ""


func _allowed(eco) -> void:
	# What the settings and the edition keep from happening is not asked for,
	# counted or advised.
	var had: Dictionary = eco.book
	var s = game.settings
	var asked := func() -> Array:
		# Everything the front would ask for, hour by hour.
		var out := []
		eco.book = {"move:nap": {"first": 1, "count": 1, "best": 0, "cast": ["kitten:common"], "new": false}}
		while true:
			var next: Array = book.look_out_for()
			if next.is_empty():
				eco.book = {"move:nap": eco.book["move:nap"]}
				return out
			out.append(next[0].id)
			eco.book[next[0].id] = {"first": 1, "count": 1, "best": 0, "cast": [], "new": false}
		return out
	game.hosts = []
	var every: int = asked.call().size()
	check(every == Book.pages().size() - 1, "with nothing off, every page is asked for in the end (%d)" % every)
	for f in [["species.panda.enabled", false, "pair:panda_snuggle", "The panda is switched off"], ["world.rarity", false, "move:prance", "Rarity tiers are off"],
			["world.pairs", false, "pair:near_miss", "Pair interactions are off"], ["focus.max_out", 1, "pair:sniff", "Only one critter at a time"]]:
		var was = s.value(f[0]) if not str(f[0]).begins_with("species") else true
		s.set_value(f[0], f[1])
		var left: Array = asked.call()
		check(not f[2] in left and left.size() < every and "move:stretch" in left, "%s = %s: %s is not asked for" % [f[0], f[1], f[2]])
		book.turn_to(f[2])
		w.rebuild(false)
		check(says(f[3]) and not says("Open the Shop") and not says("A Shop treat") and w.overflow() == 0, "and its page says why not (%s)" % f[3])
		if f[0] == "world.rarity":
			book.turn_to("move:nap")
			w.rebuild(false)
			check(says("No better stamps come while Rarity tiers are off"), "no better stamp is promised")
		s.set_value(f[0], was)
	var tuned: bool = s.tuning   # tier ranges are the admin build's
	s.tuning = true
	s.set_value("species.kitten.tier_max", "common")
	s.set_value("species.unicorn.enabled", false)
	book.turn_to("move:nap")
	w.rebuild(false)
	check(not says("Calico kitten would") and says("would earn this page"), "nor by a critter that never comes as one (%s)" % [words().filter(func(t): return "would earn" in t)])
	s.set_value("species.kitten.tier_max", "epic")
	s.tuning = tuned
	s.set_value("species.unicorn.enabled", true)

	# Free: a count that can be finished, and what the full edition brought stays.
	game.all = false
	var open := Book.pages().filter(func(p): return not Book.locked(p, false))
	var more: int = Book.pages().size() - open.size()
	eco.book = {}
	for p in open:
		eco.book[p.id] = {"first": 1766000000, "count": 1, "best": p.points, "cast": Book.default_cast(p), "new": false}
	book.id = ""
	w.rebuild(false)
	check(more > 0 and says("%d of %d pages seen" % [open.size(), open.size()]) and says("The full edition has %d more." % more), "free can finish its count")
	check(not says("Not seen"), "and has nothing left it can't see")
	eco.book.erase("move:nap")
	w.rebuild(false)
	check(press("Not seen  1") and list_rows() == 1, "Not seen lists what free can still see")
	eco.book["move:fire"] = {"first": 1766000000, "count": 3, "best": 3, "cast": ["dragon:legendary:jade"], "new": false}
	book.turn_to("move:fire")
	w.rebuild(false)
	check(says("First seen") and not says("Get the full edition"), "a dragon met before is still the player's own")
	game.all = true
	eco.book = had


func _steady(eco) -> void:
	# What is seen on the desk while the book lies open, and the keyboard in it.
	var had: Dictionary = eco.book
	eco.book = {"pair:sniff": {"first": 1766000000, "count": 1, "best": 0, "cast": ["kitten:common", "rabbit:common"], "new": false}}
	book.turn_to("pair:near_miss")
	w.rebuild(false)
	await process_frame
	var stage = book.stage
	eco.record_page("move:nap", ["kitten:common"], 0)
	book._on_kept("move:nap", "first")
	book.tend(0.1)
	check(book.stage == stage and is_instance_valid(stage) and not stage.is_queued_for_deletion(), "another page's sighting leaves the open one alone")
	check(eco.book["move:nap"].new == true, "and it stays New")
	eco.record_page("pair:near_miss", ["kitten:common", "rabbit:common"], 0)
	book._on_kept("pair:near_miss", "first")
	book._on_kept("pair:near_miss", "")
	check(book.stage == stage, "nothing is drawn in the middle of the scene that did it")
	book.tend(0.1)
	await process_frame
	check(book.stage != stage and says("First seen"), "its own page fills in")
	check(eco.book["pair:near_miss"].new == true, "read only if the player is in this window")
	w.focus_entered.emit()
	check(eco.book["pair:near_miss"].new == false, "or once they come back to it")
	var was_here: Callable = book.here
	book.here = func(): return true
	eco.book.erase("pair:near_miss")
	eco.record_page("pair:near_miss", ["kitten:common", "rabbit:common"], 0)
	book._on_kept("pair:near_miss", "first")
	check(not "pair:near_miss" in eco.book_new(), "looked at as it fills in, it is read at once: no note comes of it")
	eco.book["move:nap"].new = true
	book._on_kept("move:nap", "first")
	check("move:nap" in eco.book_new(), "and another page is not")
	book.tend(0.1)
	await process_frame
	book.here = was_here

	# Dates: a better stamp has its own day; one not in the save has none.
	eco.record_page("pair:near_miss", ["kitten:epic", "rabbit:common"], 2)
	check(eco.book["pair:near_miss"].has("best_at") and not eco.book["move:nap"].has("best_at"), "the day a stamp was bettered is kept")
	check(book.day(0) == "" and book.day(-5) == "" and book.day(1766000000).ends_with("2025") and not book.day(int(Time.get_unix_time_from_system())).contains(" 20"), "a day of another year says which, and no day says nothing")
	eco.book["move:nap"] = {"first": 0, "count": 1, "best": 0, "cast": [], "new": false}   # as economy.gd loads an empty one
	book.turn_to("move:nap")
	w.rebuild(false)
	check(not says("First seen") and says("Seen"), "a page with no day in the save")

	# Casts it cannot play: their own scene's default instead.
	check(not Book.fits(Book.page("pair:dragon_acorn"), ["turtle:common", "kitten:common"]) and Book.fits(Book.page("pair:sniff"), ["kitten:epic", "rabbit:common"]), "a cast is known by the sides it can take")
	for cast in [["turtle:common", "kitten:common"], range(300).map(func(_i): return "golden_kitten:legendary"), ["dragon:legendary:jade", "kitten:common"]]:
		for page in ["pair:dragon_acorn", "pair:bump"]:
			eco.book[page] = {"first": 1766000000, "count": 2, "best": Book.page(page).points, "cast": cast, "new": false}
			book.turn_to(page)
			w.rebuild(false)
			await come()
			check(w.overflow() == 0 and Book.fits(Book.page(page), book.stage.stands.map(func(s): return s.species)), "%s with %d of the wrong ones: played by its own" % [page, cast.size()])
	eco.book["pair:sniff"].cast = ["griffin:epic", "kitten:common"]
	book.turn_to("pair:sniff")
	w.rebuild(false)
	check(not words().any(func(t): return "Snow griffin" in t), "a kind this version has not is not given a kitten's name")

	# The keyboard: it stays where it was, and Esc and Enter do what they say.
	for l in _walk(w).filter(func(n): return n.get_meta("book", "") == "turn:1"):
		l.grab_focus()
		l.pressed.emit()
	await process_frame
	await process_frame
	check(on_key() == "turn:1", "Next keeps the keyboard, page after page (%s)" % on_key())
	var elsewhere: String = Book.find(eco.book, {"seen": "not"}).filter(func(p): return p.id != book.id)[0].id
	var kept_book: Dictionary = eco.book.duplicate(true)
	eco.record_page(elsewhere, Book.default_cast(Book.page(elsewhere)), 0)
	book._on_kept(elsewhere, "new")
	book.tend(0.0)
	check(on_key() == "turn:1", "and when a critter earns another page meanwhile (%s)" % on_key())
	eco.book = kept_book
	book.open_list({})
	await process_frame
	book._field.grab_focus()
	book._field.text = "nap"
	book._field.text_changed.emit("nap")
	check(book.escape() and book._field.text == "" and book.by.words == "", "Esc empties the search")
	check(not book.escape(), "and with nothing in it closes the window as ever")
	book._field.text = "seat"
	book._field.text_changed.emit("seat")
	book._field.text_submitted.emit("seat")
	await process_frame
	check(book.id == "pair:panda_snuggle", "Enter opens the first one found (%s)" % book.id)
	eco.book = had


func _initialize() -> void:
	await process_frame
	DirAccess.make_dir_recursive_absolute(ROOT)
	Customs.dir = ROOT.path_join("custom")
	K.c = Palette.colours(true)
	game = Game.new()
	game.settings = Settings.new()
	game.settings.path = ROOT.path_join("settings.json")
	game.codes = Codes.new()
	game.codes.path = ROOT.path_join("codes.json")
	game.economy = Economy.new()
	game.economy.save_path = ROOT.path_join("economy.json")
	var eco = game.economy
	w = Kept.Win.new()
	w.main = game
	w.pages = Pages.new(w)
	book = load("res://gui/book_page.gd").new(w)   # the pages and the list themselves; the album over them is book_layouts_test.gd's
	w.pages.book = book
	root.add_child(w)
	w._closed = -INF   # never shown, and a slow PC takes over a minute: the page is not let go (settings_window.gd KEEP)

	# The way in: a tab of the Collection, both ways.
	w.go("collection")
	check(says("Behaviour Book"), "the Collection has the tab")
	check(press("Behaviour Book") and w.page == "book", "and it opens the book")

	# An empty book.
	var all := Book.pages().size()
	check(says("No pages seen yet") and not says("Best stamps"), "an empty book says so")
	check(not says("Not seen  %d" % all) and says("as long as you are at your PC"), "and how a page is earned, with no second count of nothing")
	check(book.id == "", "it opens at its front")
	check(says("A page to look out for"), "with nobody out, something to look out for")
	check(w.overflow() == 0, "the front fits its page (%d over)" % w.overflow())

	# What could be seen now, by who is out.
	game.hosts = [Out.new("kitten"), Out.new("rabbit")]
	w.rebuild()
	var now: Array = book.look_out_for()
	check(now[0].who.size() == 2 and now[1].size() == 2 and says("A page you could see now"), "two are out: a scene for two (%s)" % now[0].id)
	check(book.out_text(["kitten", "rabbit"]) == "The kitten and the rabbit are both out." and book.out_text(["otter", "otter"]) == "Two otters are out.", "said in words")
	check(Book.could(Book.page("pair:hedgehog_defence"), ["kitten", "rabbit"]).is_empty(), "no hedgehog, no hedgehog scene")
	check(Book.could(Book.page("pair:kitten_tussle"), ["kitten"]).is_empty(), "one kitten is not two")
	check(Book.could(Book.page("pair:kitten_tussle"), ["kitten", "kitten"]).size() == 2, "two are")

	game.hosts[0].called = true
	check(book.out_now() == ["rabbit"], "one creator mode called fills in nothing, so it is not counted as out")
	game.hosts[0].called = false

	# A sighting fills its page in.
	eco.record_page("pair:near_miss", ["kitten:rare", "rabbit:common"], 1)
	w.rebuild()
	check(says("1 of %d pages seen" % all) and says("New  1"), "the front counts it, and has it as new")
	check(press("Friends and rivals"), "its chapter opens")
	check(book.id == "pair:near_miss", "at the new page: %s" % book.id)
	check(says("Calico kitten, Rabbit") and says("Watch again") and says("For an Epic stamp: a Snow kitten, or two Rare critters."), "a seen page: who, watch again, what next")
	check(not eco.book["pair:near_miss"].new, "looked at, it is new no more")
	check(is_instance_valid(book.stage) and book.stage.playing, "and its scene plays")
	check(w.overflow() == 0, "a page fits (%d over)" % w.overflow())

	check(not says("Not seen") and not _walk(w).any(func(n): return n is LineEdit), "five pages need no filters")

	# An unseen page.
	check(press("Not today, kitten") and book.id == "pair:hedgehog_defence", "another page of the list")
	await process_frame
	check(says("Not seen yet") and says("How to see it") and not says("Watch again"), "an unseen page has its hint and no replay")
	check(not says(Book.page("pair:hedgehog_defence").line), "and keeps its line to itself")
	check(press("Open the Shop") and w.page == "shop", "a hint that needs the Shop goes there")
	w.go("book")
	await process_frame
	for i in 600:
		if not book.stage.frozen:
			book.stage._go_on(1199)
	check(book.stage.frozen and book.stage._shade and _in_shadow(book.stage.stands[0].critter), "its scene is a still shadow, but for the eyes")
	check(press("Previous") and book.id != "pair:hedgehog_defence", "Previous turns back")

	# Lists: by critter, by stamp, seen and not, by words.
	check(press("Contents") and book.id == "", "back to the front")
	check(press("Rabbit") and book._lines.any(func(l): return l.has("page") and l.page.name == "How do you do"), "what a rabbit does")
	check(list_rows() == Book.find(eco.book, {"critter": "rabbit"}).size(), "every page it can be in, a line each")
	var part := Book.find(eco.book, {"critter": "rabbit", "chapter": "tricks"})
	check(part.size() < Book.find(eco.book, {"chapter": "tricks"}).size() and book._heading("tricks").ends_with("%d of %d" % [part.filter(func(p): return eco.book.has(p.id)).size(), part.size()]), "a chapter's count over its list is of the rabbit's pages: " + book._heading("tricks"))
	check(says("It can fill %d pages: 1 done" % list_rows()), "and how many of them it has done")
	press("Seen")
	check(list_rows() == 1 and book.id == "pair:near_miss", "of those, the one seen")
	# A page another critter earned is played by the one whose list it is in.
	eco.book["move:nap"] = {"first": 1766000000, "count": 2, "best": 2, "cast": ["hedgehog:epic"], "new": false}
	book.open_list({"critter": "squirrel"})
	book.turn_to("move:nap")
	w.rebuild(false)
	await come()
	var where: Dictionary = book.by.duplicate()
	book.by = {"critter": "squirrel"}
	w.rebuild(false)
	await come()
	check(book.stage.stands[0].species == "squirrel" and book.stage._shade and says("Not by a squirrel yet"), "a page only others have done is its shadow still")
	eco.collection["squirrel:common"] = {"count": 1, "first": 1766000000}
	w.rebuild(false)
	await come()
	check(book.stage.stands[0].species == "squirrel" and book.stage._shade and says("Albino hedgehog"), "met or not, and the stamp says who earned it")
	check(says("Done by") and says("1 of %d" % Species.meetable(Species.DATA.keys().filter(func(sp): return Book.can_be_in(Book.page("move:nap"), sp)), w.pages._full()).size()), "with how many kinds have done it")
	check(says("It can fill %d pages: 0 done" % list_rows()), "the squirrel's count is what it did itself")
	check(press("Watch again"), "those who did it can be watched")
	await come()
	check(book.stage.stands[0].species == "hedgehog" and not book.stage._shade and book.by == {"critter": "squirrel"}, "and it is the hedgehog that comes")
	# Another does the same on the desk meanwhile: the scene is watched to its end first.
	var watched = book.stage
	await process_frame
	if not watched.playing:
		watched.play()
	eco.record_page("move:nap", ["squirrel:common"], 0)
	book._on_kept("move:nap", "who")
	book.tend(0.1)
	check(book.stage == watched and not book._stale.is_empty(), "another kind at the page being watched does not break into its scene")
	watched.playing = false
	book.tend(0.1)
	await come()
	check(book.stage != watched and book._stale.is_empty(), "the page has it once that is over")
	await come()
	check(book.stage.stands[0].species == "squirrel" and not book.stage._shade and not says("Not by a squirrel yet") and says("Albino hedgehog"), "once it has, a squirrel clicked is a squirrel shown")
	check(says("It can fill %d pages: 1 done" % list_rows()), "and its count goes up")
	press("Seen")
	check(list_rows() == 1 and book.id == "move:nap", "Seen is what the squirrel has done")
	press("All")
	check(book._with(Book.page("pair:sniff"), ["kitten:rare", "rabbit:common"], "otter")[1] == "rabbit:common" and book._with(Book.page("pair:sniff"), ["kitten:rare", "rabbit:common"], "rabbit")[0] == "kitten:rare", "in a scene for two it takes one place, or the one it has")
	eco.book.erase("move:nap")
	book.by = where
	book.open_list({"critter": "rabbit"})
	press("Not seen")
	check(book.id != "pair:near_miss" and list_rows() == Book.find(eco.book, {"critter": "rabbit", "seen": "not"}).size(), "and the rest")
	check(book._heading("tricks").ends_with("%d to see" % part.size()), "its chapters count what is in the list: " + book._heading("tricks"))
	check(says("Seeing it earns a stamp: the rarer the critter, the better, up to ") and says("How to see it"), "an unseen page says the best stamp it can have")
	press("Contents")
	check(press("Rare  1") and list_rows() == 1, "by its stamp")
	press("Contents")
	check(press("Find a page") and list_rows() == all, "Find a page is on the front")
	await process_frame
	check(w.gui_get_focus_owner() is LineEdit, "with the caret in its field")
	press("Contents")
	press("Open the book")
	check(list_rows() == all, "the whole book")
	var field: LineEdit = _walk(w).filter(func(n): return n is LineEdit)[0]
	field.text_changed.emit("hedgehog kitten defence")
	check(list_rows() == 1, "words narrow it: %d" % list_rows())
	check(says("1 page found"), "and it says how many")
	field.text_changed.emit("zzz")
	check(list_rows() == 0 and says("No page like that"), "none like that is said")
	check(Book.find({}, {"words": Book.page("pair:near_miss").line.split(" ")[0] + " " + Book.page("pair:near_miss").line}).is_empty(), "a line is not given away by a search")
	field.text_changed.emit("")
	check(list_rows() == all, "and back")

	# What the review found (2026-12-24): the place is kept while things change.
	eco.record_page("move:yawn", ["rabbit:common"], 0)
	press("Contents")
	press("Not seen  %d" % (all - 2))
	press(Book.page("move:dance").name)
	eco.record_page("move:dance", ["kitten:common"], 0)
	w.rebuild()
	check(book.id == "move:dance" and says("Watch again"), "seen while its page is open, it stays open and fills in (%s)" % book.id)
	check(press("Next") and int(Book.page(book.id).n) > int(Book.page("move:dance").n), "and Next goes on from there")
	press("Contents")
	press("Open the book")
	press(Book.page("move:hunt").name)
	field = _walk(w).filter(func(n): return n is LineEdit)[0]
	field.text = "sniff"
	field.text_changed.emit("sniff")
	w.rebuild()
	check(book.id == "move:hunt", "words typed do not turn the page")
	field = _walk(w).filter(func(n): return n is LineEdit)[0]
	check(field.text == "sniff", "and are still there")
	check(press("Next") and book.id in Book.find(eco.book, {"words": "sniff"}).map(func(p): return p.id), "Next goes to one that matches")
	press("Contents")
	eco.book["move:yawn"].new = true
	eco.book["move:dance"].new = true
	w.rebuild()
	check(press("New  2") and list_rows() == 2 and press("Next") and list_rows() == 2, "the new ones stay listed while each is looked at")
	check(book.stage.size_flags_horizontal == Control.SIZE_SHRINK_CENTER, "a wider page does not stretch the scene")

	# Looked for in a chapter that has it not, a page is found in the others.
	book.open_list({"chapter": "habits"})
	field = _walk(w).filter(func(n): return n is LineEdit)[0]
	field.text_changed.emit("take-off")
	check(list_rows() > 0 and says(Book.page("move:takeoff").name) if Book.has("move:takeoff") else list_rows() > 0, "Find goes past the chapter it is typed in when that has none")

	# A list the words emptied says so, and says when it is no longer empty.
	book.open_list({})
	field = _walk(w).filter(func(n): return n is LineEdit)[0]
	field.text = "zzz"
	field.text_changed.emit("zzz")
	press("Not seen")
	check(says("No page here has those words") and not says("All of these seen"), "nothing found is not everything seen")
	field = _walk(w).filter(func(n): return n is LineEdit)[0]
	field.text = ""
	field.text_changed.emit("")
	check(says("Pick a page from the list") and list_rows() > 1, "the words taken out, the list is back and the page says to pick")

	# The widest names, a stamp above what its page can have, a colour of
	# another version's, and a book not being kept.
	var before_odd: Dictionary = eco.book.duplicate(true)
	eco.book["pair:sniff"] = {"first": 1, "count": 9999, "best": 6, "cast": ["golden_kitten:legendary", "golden_kitten:legendary"], "new": false}
	book.open_list({})
	book.turn_to("pair:sniff")
	w.rebuild()
	await process_frame
	check(says("Two Legendary golden kittens") and w.overflow() == 0, "two of the longest name fit the page (%d over)" % w.overflow())
	eco.book["move:yawn"] = {"first": 1, "count": 1, "best": 6, "cast": ["kitten:epic"], "new": false}
	book.turn_to("move:yawn")
	w.rebuild()
	check(says("This is the best stamp it can have") and not says("see it ."), "a stamp above the page's best is its best")
	eco.book["move:prance"] = {"first": 1, "count": 1, "best": 3, "cast": ["unicorn:legendary:no_such_colour"], "new": false}
	book.turn_to("move:prance")
	w.rebuild()
	check(not Critter._textures.values().any(func(set_of): return set_of.values().has(null)), "a colour this version lacks is not looked for")
	var met_so_far: Dictionary = eco.collection.duplicate()
	for v in Species.variants("dragon"):
		eco.collection.erase("dragon:legendary:" + v)
	var first: String = Species.variants("dragon")[0]
	check(book._colour("dragon") == first and book._colour("kitten") == "", "a visitor not met yet is a shadow of its first colour")
	eco.collection["dragon:legendary:midnight"] = {"first": 1, "count": 1}
	check(book._colour("dragon") == "midnight" and book._players(Book.page("move:fire"), false)[0][2] == "midnight",
		"met, it is drawn in a colour they have met: any other is a secret still")
	eco.collection = met_so_far
	book.id = ""
	eco.seen_log_enabled = false
	w.rebuild()
	check(says("Record what you meet is off") and book.look_out_for().is_empty(), "with the Collection not recording, the book says so and promises nothing")
	eco.seen_log_enabled = true
	eco.book.erase("pair:near_miss")
	eco.book.erase("pair:sniff")
	check(not book.look_out_for().is_empty(), "recording again, it does")
	game.settings.set_value("world.pairs", false)
	check(book.look_out_for().is_empty() or book.look_out_for()[0].kind == "move", "scenes for two switched off: none is looked out for")
	game.settings.set_value("world.pairs", true)
	game.paused = true
	check(book.look_out_for().is_empty() or book.look_out_for()[1].is_empty(), "paused: nothing could be seen now")
	game.paused = false
	eco.book = before_odd
	book.open_list({})
	for bad in [{}, {"best": null, "count": "x", "cast": "x"}, {"first": [], "cast": [1, null]}, {"new": "yes"}, {"new": 1}, {"new": []}, {"cast": ["", ":rare"]}]:
		var e2 = Economy.new()
		e2.from_dict({"version": 1, "book": {"pair:sniff": bad.merged({"later": 7}), "move:nap": 3}})
		check(e2.book.size() == 1 and e2.book["pair:sniff"].later == 7, "a broken entry loads as an empty one, its unknown keys kept")
		var was = eco.book
		eco.book = e2.book
		book.turn_to("pair:sniff")
		w.rebuild()
		check(says("Watch again") and list_rows() > 1, "and its page builds: %s" % bad)
		eco.book = was
	book.id = ""
	w.rebuild()

	# No page is taller than the book, or the window gets a second scroll bar.
	var kept: Dictionary = eco.book
	for got in [false, true]:
		eco.book = {}
		var tall := []
		for p in Book.pages():
			if got:
				eco.record_page(p.id, Book.default_cast(p), p.points)
			book.turn_to(p.id)
			w.rebuild()
			await process_frame
			await come()
			var spread: Control = book.stage
			while spread.custom_minimum_size.y != book.HIGH:
				spread = spread.get_parent()
			if spread.get_combined_minimum_size().y > book.HIGH:
				tall.append("%s %d" % [p.id, spread.get_combined_minimum_size().y])
		check(tall.is_empty(), "every page fits, %s: %s" % ["seen" if got else "unseen", tall])
	eco.book = kept
	book.id = ""
	w.rebuild()

	# The free edition: a page that needs a full-only kind.
	press("Contents")
	Species.marked["unicorn"] = true
	Book.rebuild()
	game.all = false
	w.rebuild()
	check(says("in the full edition"), "Legends says how many")
	book.turn_to("move:prance")
	w.rebuild()
	check(says("Get the full edition") and not says("How to see it"), "its page is locked")
	check(says(" locked"), "and its chapter counts the pages that are")
	check(press("Get the full edition") and w.page == "codes", "and its button goes to the codes tab")
	for x in 24:
		check(not Book.locked(book.look_out_for()[0], false), "nothing locked is asked for")
		eco.book[book.look_out_for()[0].id] = {"first": 1, "count": 1, "best": 0, "cast": []}
	game.all = true
	Species.marked.clear()
	Book.rebuild()

	# A pop-up's click opens its page; a page that is not there, the front.
	w.pages.book.turn_to("pair:sniff")
	w.go("book")
	check(says(Book.page("pair:sniff").name) and says("Friends and rivals") == false, "a pop-up opens its page in its own chapter")
	book.turn_to("pair:gone")
	check(book.id == "", "a page this version has not opens the front")

	# Every page builds, seen at its best and with a cast it cannot read.
	for p in Book.pages():
		for cast in [Book.default_cast(p), ["newcomer:epic", "x"]]:
			eco.book[p.id] = {"first": 1766000000, "count": 2, "best": Book.best_points(p), "cast": cast, "new": false}
			book.turn_to(p.id)
			w.rebuild(false)
			check(says(p.name) and says("best stamp it can have") and w.overflow() == 0, "%s: builds, seen (%s)" % [p.id, cast])
	# What would better a stamp is only ever somebody who can be in the scene.
	for ask in [["pair:near_miss", 2, "For a Legendary stamp: an Epic critter with a Rare one."], ["pair:sniff", 2, "For a Legendary stamp: a unicorn, or an Epic with a Rare."], ["pair:sniff", 3, "two Legendary visitors"]]:
		eco.book[ask[0]] = {"first": 1766000000, "count": 2, "best": ask[1], "cast": Book.default_cast(Book.page(ask[0])), "new": false}
		book.turn_to(ask[0])
		w.rebuild(false)
		check(says(ask[2]), "%s at %d: %s" % ask)
	# One book: a chapter's last page turns to the next chapter's first, and back.
	book.turn_to("move:wake_up")
	w.rebuild(false)
	var last: Dictionary = Book.find({}, {"chapter": "habits"})[-1]
	book.turn_to(last.id)
	w.rebuild(false)
	check(press("Party tricks") and Book.page(book.id).chapter == "tricks" and book.by == {"chapter": "tricks"}, "the last page of a chapter turns into the next one")
	check(press("Everyday habits") and book.id == last.id, "and back again")
	check(press("Not seen") or press("Seen"), "a chapter can be filtered")
	check(press("All"), "and shown whole again")
	book.id = last.id
	w.rebuild(false)
	check(press("Party tricks") and Book.page(book.id).chapter == "tricks", "it still turns into the next one after that")
	book.turn_to(Book.pages()[-1].id)
	w.rebuild(false)
	check(not press("Next") or book.id == Book.pages()[-1].id, "the book's last page is its last")
	# The front does not make the window scroll either.
	var few := {}
	for k in ["pair:sniff", "move:nap"]:
		few[k] = eco.book[k].duplicate()
		few[k]["new"] = true
	for got in [{}, few]:   # with some seen it has every row there is
		var had: Dictionary = eco.book
		eco.book = got
		book.id = ""
		w.rebuild(false)
		await process_frame
		await process_frame
		var tall: float = w._body.get_child(-1).get_combined_minimum_size().y
		check(tall <= book.HIGH + book.EDGE, "the front fits: %d px" % tall)
		var name_l = _walk(w).filter(func(n): return n is Label and n.text == "Turtle")
		check(name_l.size() == 1 and name_l[0].horizontal_alignment == HORIZONTAL_ALIGNMENT_CENTER, "a critter's name is in the middle under it")
		eco.book = had
	# The widest its row of ways in comes: some new, some not seen, and two figures on every stamp.
	var before_wide: Dictionary = eco.book
	eco.book = {}
	var ps := Book.pages()
	for i in 46:
		eco.book[ps[i].id] = {"first": 1766000000, "count": 1, "best": [0, 1, 2, 3, 6][i / 10] if i < 50 else 0, "cast": [], "new": i < 12}
	w.rebuild(false)
	await process_frame
	await process_frame
	check(w.overflow() == 0, "and its widest row does (%d over)" % w.overflow())
	eco.book = before_wide
	# The fullest page is no taller than the rest, or the window grows a scroll
	# bar on it and the book moves as it is turned.
	for p in Book.pages():
		for best in range(int(p.points), Book.best_points(p) + 1):
			eco.book[p.id] = {"first": 1766000000, "count": 12, "best": best, "cast": Book.default_cast(p), "new": false}
			book.turn_to(p.id)
			w.rebuild(false)
			await process_frame
			await process_frame
			var high: float = w._body.get_child(-1).get_combined_minimum_size().y
			check(high == book.HIGH + book.EDGE, "%s at %d is as tall as the rest: %d px" % [p.id, best, high])
	# The front draws the visitors in one colour, whoever comes back to it.
	book.id = ""
	w.rebuild(false)
	var sets: Array = Critter._textures.keys()
	for i in 12:
		w.rebuild(false)
	check(Critter._textures.keys() == sets, "the front loads no more art each time: %d sets, was %d" % [Critter._textures.size(), sets.size()])
	await _steady(eco)
	_allowed(eco)
	# Nothing drawn for a page is kept once it closes, a page turned to twice
	# and one sharing a critter with the last included.
	for k in ["pair:sniff", "move:groom", "move:nap"]:
		eco.book[k].cast = ["kitten:epic", "rabbit:common"].slice(0, Book.page(k).who.size())
	w.go("home")
	await process_frame
	await process_frame
	var before: int = Critter._textures.size()
	for id in ["pair:sniff", "pair:sniff", "move:groom", "move:nap", "pair:panda_snuggle", "move:head_tuck", "pair:splash_play"]:
		book.turn_to(id)
		w.go("book")
		await process_frame
	w.go("home")
	await process_frame
	await process_frame
	check(not is_instance_valid(book.stage), "the scene goes with its page")
	check(Critter._textures.size() <= before, "and so does its art (%d, was %d)" % [Critter._textures.size(), before])
	print("book_page_test: %d checks, %d failed" % [checks, fails])
	preload("res://critters/dragon.gd").finish_reading()   # none may outlive the scripts
	quit(1 if fails > 0 else 0)


func _in_shadow(k) -> bool:
	if k.get("pic") != null and k.has_method("can_draw"):      # drawn anew: its own shader has the shadow, and the eyes in it
		return k.pic.body.material.get_shader_parameter("shade").a > 0.0
	return k.material != null and not k.eyes.use_parent_material
