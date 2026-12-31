extends SceneTree
## Pictures and a short film of the built Behaviour Book, in the real Settings
## window with a stand-in game behind it (godot/book_page_test.gd's), part-way
## through being filled. It opens a window, so it runs on the test VM:
##   godot --path godot --script <repo>/design/behaviour-book/shots.gd -- OUT [film|big|found|quick]
## Writes OUT/<theme>-<view>.png, and with film OUT/film/NNNN.jpg at 24 a second:
## for the film add --fixed-fps 48 to Godot's own flags, so it is at true speed
## however slowly the machine draws. With big: only the times and memory of
## the book as it is and at 400 pages, and pictures of the large one.

const Tested := preload("res://book_page_test.gd")
const Admin := preload("res://admin.gd")
const Kept := preload("res://ui_kept_test.gd")
const Pages := preload("res://gui/settings_pages.gd")
const Toasts := preload("res://gui/toast.gd")
const Settings := preload("res://settings.gd")
const Economy := preload("res://economy.gd")
const Codes := preload("res://codes.gd")
const Customs := preload("res://customs.gd")
const Critter := preload("res://critters/critter.gd")
const Species := preload("res://species.gd")
const Palette := preload("res://gui/palette.gd")
const Book := preload("res://book.gd")

const DAY := 86400
const SEEN := [   # page, cast, times, days ago
	["move:stretch", ["kitten:rare"], 31, 21], ["move:yawn", ["rabbit:common"], 12, 21], ["move:sit_and_look", ["otter:rare"], 44, 21],
	["move:nap", ["kitten:common"], 9, 20], ["move:groom", ["kitten:epic"], 17, 21], ["move:look_at_cursor", ["otter:common"], 26, 21],
	["move:sneeze", ["panda:common"], 5, 14], ["move:listen", ["rabbit:common"], 14, 19], ["move:hunt", ["kitten:rare"], 8, 20],
	["move:nose_twitch", ["rabbit:common"], 19, 19], ["move:belly_roll", ["otter:rare"], 2, 3], ["move:tickle", ["kitten:common"], 6, 21],
	["move:dizzy", ["panda:common"], 1, 5], ["pair:sniff", ["kitten:epic", "rabbit:common"], 11, 20],
	["pair:sit_together", ["otter:common", "panda:common"], 3, 12], ["pair:near_miss", ["kitten:rare", "rabbit:common"], 1, 0]]

var out := ""
var w
var game
var shot := 0


func _initialize() -> void:
	await process_frame
	out = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out.path_join("film"))
	var tmp := out.path_join("data")
	DirAccess.make_dir_recursive_absolute(tmp)
	Customs.dir = tmp.path_join("custom")
	game = Tested.Game.new()
	game.native = null
	game.settings = Settings.new()
	game.settings.path = tmp.path_join("settings.json")
	game.codes = Codes.new()
	game.codes.path = tmp.path_join("codes.json")
	game.economy = Economy.new()
	game.economy.save_path = tmp.path_join("economy.json")
	game.economy.berries = 4371
	root.add_child(game)
	if "big" in OS.get_cmdline_user_args() or "found" in OS.get_cmdline_user_args():
		Palette.theme = "dark"
		if "big" in OS.get_cmdline_user_args():
			await _big()
		else:
			await _found()
		print("SHOTS done, %d" % shot)
		quit()
		return
	if "quick" in OS.get_cmdline_user_args():   # the dark pictures alone
		Palette.theme = "dark"
		await _theme("dark")
		preload("res://critters/dragon.gd").finish_reading()
		quit()
		return
	for t in ["dark", "light"]:
		Palette.theme = t
		await _theme(t)
	Palette.theme = "dark"
	await _memory()
	if OS.get_cmdline_user_args().size() > 1:
		Palette.theme = "dark"
		await _film()
	game.economy.save()   # for the real app: --save=OUT/data/economy.json
	print("SHOTS done, %d" % shot)
	preload("res://critters/dragon.gd").finish_reading()
	quit()


func _fill() -> void:
	var eco = game.economy
	eco.book.clear()
	for s in SEEN:
		var pts := Book.cast_points(s[1])
		eco.record_page(s[0], s[1], pts)
		eco.book[s[0]].count = s[2]
		eco.book[s[0]].by.append_array({"move:nap": ["rabbit", "otter"], "move:yawn": ["kitten"], "move:stretch": ["panda", "rabbit"]}.get(s[0], []))
		eco.book[s[0]].first = int(Time.get_unix_time_from_system()) - s[3] * DAY
		eco.book[s[0]].new = s[0] == "pair:near_miss"
	for sp in ["kitten", "rabbit", "otter", "panda"]:
		eco.collection[sp + ":common"] = {"first": 1, "count": 3}
	game.hosts = [Tested.Out.new("kitten"), Tested.Out.new("otter")]


func _window() -> void:
	if w != null:
		w.queue_free()
		await process_frame
	w = Kept.Win.new()
	w.main = game
	w.pages = Pages.new(w)
	root.add_child(w)
	w.size = Vector2i(1100, 760)
	w.position = Vector2i(60, 30)


func _theme(name: String) -> void:
	game.economy.book.clear()
	game.economy.collection.clear()
	game.hosts = []
	await _window()
	w.page = "book"
	w.rebuild(false)
	w.show()
	await _snap(name + "-0-empty", 2.5)
	_fill()
	var b = w.pages.book
	b.id = ""
	w.rebuild(false)
	await _snap(name + "-1-front", 1.2)
	b.open_list({"chapter": "friends"})
	while b.stage._progress() < 0.62:   # the chase itself
		await process_frame
	await _snap(name + "-2-seen", 0.0)
	b.turn_to("pair:hedgehog_defence")
	w.rebuild(false)
	await _snap(name + "-3-not-seen", 0.8)
	b.open_list({"critter": "rabbit"})
	b.id = "move:nose_twitch"
	w.rebuild(false)
	await _snap(name + "-5-rabbit", 1.4)
	b.id = ""
	b.by = {"critter": "kitten"}
	w.rebuild(false)
	await _snap(name + "-7-kitten-cards", 1.4)
	b.id = "move:sit_and_look"
	w.rebuild(false)
	await _snap(name + "-7-not-by-a-kitten", 1.4)
	b.open_list({"chapter": "habits"})
	b.id = "move:nap"
	w.rebuild(false)
	await _snap(name + "-7-done-by", 1.4)
	b.open_list({"seen": "not"})
	b.id = "move:tail_swish"
	w.rebuild(false)
	await _snap(name + "-6-all-not-seen", 0.8)
	b.open_list({"words": "kitten"})
	await _snap(name + "-7-find", 1.0)
	b.turn_to("pair:dragon_acorn")
	w.rebuild(false)
	await _snap(name + "-10-dragon-not-seen", 3.0)
	game.economy.book["pair:dragon_campfire"] = {"first": int(Time.get_unix_time_from_system()), "count": 1, "best": 3, "cast": ["panda:common", "dragon:legendary:jade"], "new": true}
	b.turn_to("pair:dragon_campfire")
	w.rebuild(false)
	await _snap(name + "-11-dragon-seen", 6.0)
	game.economy.book.erase("pair:dragon_campfire")
	game.settings.set_value("world.pairs", false)
	b.turn_to("pair:hedgehog_defence")
	w.rebuild(false)
	await _snap(name + "-12-setting-off", 0.8)
	game.settings.set_value("world.pairs", true)
	game.all = false
	b.turn_to("move:fire")
	w.rebuild(false)
	await _snap(name + "-4-locked", 3.0)
	b.id = ""
	w.rebuild(false)
	await _snap(name + "-8-front-free", 0.8)
	game.all = true
	w.go("collection")
	await _snap(name + "-9-critters", 1.2)


func _snap(name: String, after: float) -> void:
	await create_timer(after).timeout
	w.get_texture().get_image().save_png(out.path_join(name + ".png"))
	shot += 1
	if w.overflow() > 0:
		print("SHOTS %s: %d px too wide" % [name, w.overflow()])


func _mem(where: String) -> void:
	await create_timer(1.5).timeout
	print("SHOTS MEM %-34s textures %6.1f MB  static %6.1f MB  nodes %d" % [where, Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0,
		OS.get_static_memory_usage() / 1048576.0, Performance.get_monitor(Performance.OBJECT_NODE_COUNT)])


func _memory() -> void:
	# What the book adds, and whether it gives it back.
	_fill()
	await _window()
	w.page = "home"
	w.rebuild(false)
	w.show()
	await _mem("Home")
	w.go("collection")
	await _mem("Collection, Critters")
	w.go("home")
	await _mem("Home again")
	var b = w.pages.book
	for i in 2:
		b.id = ""
		w.go("book")
		await _mem("the book's front, time %d" % (i + 1))
		for s in SEEN:
			_turn(s[0])
			await create_timer(0.4).timeout
		await _mem("after turning %d pages" % SEEN.size())
		w.go("home")
		await _mem("Home after the book")
	w.hide()
	await _mem("closed")


func _took(what: Callable) -> String:
	# The longest frame of the half second after something is pressed, and
	# how long until it was on the screen.
	await create_timer(0.6).timeout
	var from := Time.get_ticks_usec()
	what.call()
	await process_frame
	await RenderingServer.frame_post_draw
	var first := (Time.get_ticks_usec() - from) / 1000.0
	var worst := first
	while Time.get_ticks_usec() - from < 500000:
		var at := Time.get_ticks_usec()
		await process_frame
		worst = maxf(worst, (Time.get_ticks_usec() - at) / 1000.0)
	return "%4.0f ms (longest frame after %4.0f)" % [first, worst]


func _big() -> void:
	await _window()
	for size in [Book.pages().size(), 400]:
		if size == 400:
			Admin.fill_book(400)
		_fill()
		for p in Book.pages():
			if int(p.n) % 3 == 0 and not game.economy.book.has(p.id):
				game.economy.book[p.id] = {"first": 1766000000, "count": 2, "best": p.points, "cast": Book.default_cast(p), "new": false}
		w.page = "home"
		w.rebuild(false)
		w.show()
		await _mem("%d pages: Home" % size)
		var b = w.pages.book
		b.id = ""
		for i in 2:
			b.id = ""
			print("SHOTS TIME %d the front, time %d: %s" % [size, i + 1, await _took(func(): w.go("book"))])
		await _mem("%d pages: the front" % size)
		await _snap("big-%d-front" % size, 0.5)
		print("SHOTS TIME %d open the whole book: %s" % [size, await _took(func(): b.open_list({}))])
		await _mem("%d pages: the whole list" % size)
		await _snap("big-%d-list" % size, 1.0)
		for id in ["move:groom", "pair:sniff", "move:yawn", "pair:dragon_acorn", "pair:dragon_aurora", "pair:dragon_acorn"]:
			print("SHOTS TIME %d turn to %s: %s" % [size, id, await _took(func(): _turn(id))])
		b.open_list({})
		print("SHOTS TIME %d type a word: %s" % [size, await _took(func():
			b._field.text = "kit"
			b._field.text_changed.emit("kit"))])
		await _snap("big-%d-find" % size, 0.5)
		b.open_list({})
		for ch in Book.CHAPTERS:
			if ch[0] != "habits":
				b._folded[ch[0]] = true
		w.rebuild(false)
		await _snap("big-%d-folded" % size, 0.6)
		b._folded.clear()
		for i in 12:
			var ps := Book.pages()
			_turn(ps[(i * 5 + 1) % ps.size()].id)
			await create_timer(0.5).timeout
		await _mem("%d pages: after turning 12" % size)
		w.go("home")
		await _mem("%d pages: Home after the book" % size)


func _film() -> void:
	# The front, the new page opened (its stamp comes down), three more.
	_fill()
	await _window()
	var b = w.pages.book
	w.page = "book"
	w.rebuild(false)
	w.show()
	var n := 0
	for part in [[func(): pass, 1.6], [func(): b.open_list({"chapter": "friends"}), 8.5], [func(): _turn("pair:hedgehog_defence"), 2.4],
			[func(): _turn("move:belly_roll"), 4.0], [func(): _turn("pair:sniff"), 6.0]]:
		part[0].call()
		for i in int(part[1] * 24.0):
			await process_frame
			await process_frame
			w.get_texture().get_image().save_jpg(out.path_join("film/%04d.jpg" % n), 0.92)
			n += 1


func _found() -> void:
	# The page a note about the kitten and the rabbit opens: OUT/found/NNNN.jpg.
	_fill()
	game.economy.book["pair:near_miss"] = {"first": int(Time.get_unix_time_from_system()), "count": 1, "best": 1, "cast": ["kitten:rare", "rabbit:common"], "new": true}
	await _window()
	w.page = "book"
	w.pages.book.turn_to("pair:near_miss")
	w.rebuild(false)
	w.show()
	DirAccess.make_dir_recursive_absolute(out.path_join("found"))
	for n in 9 * 24:
		await process_frame
		await process_frame
		w.get_texture().get_image().save_jpg(out.path_join("found/%04d.jpg" % n), 0.94)


func _turn(page: String) -> void:
	w.pages.book.turn_to(page)
	w.rebuild(false)
