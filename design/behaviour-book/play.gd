extends SceneTree
## The Behaviour Book, played by somebody somewhere else: the real Settings
## window, one to each player, worked by clicks, hovers, scrolling and typing
## sent over a local port, with the screen sent back after each. It is how the
## layouts were compared (README.md, "Three layouts, played").
##
##   godot --path godot --position 6000,200 --script <repo>/design/behaviour-book/play.gd -- PORT LOG
##
## It draws, so it runs on the test VM, off the edge of its screen. Start it with
## the plain Godot, not the one called _console: that one's own window opens in
## front of whatever else is being checked there. LOG has all it says. One line of
## JSON in, {"who", "layout", "pages", "story", "do": [...]}; one line of JSON
## out, with "png" the length of the picture that follows it. PAGES is 0 for the
## book as it is, as a free player has it, or how many to make it (admin.gd
## fill_book). An "n" already answered gets that answer again. One player's action at a time: the rest stand still, undrawn.
## LOG gets a line for each. play.py is the other end.
##
## With a file of such lines in PORT's place it plays those by itself and quits,
## a picture of each beside LOG (001.webp, 002.webp...).

const Tested := preload("res://book_page_test.gd")
const Admin := preload("res://admin.gd")
const Kept := preload("res://ui_kept_test.gd")
const Pages := preload("res://gui/settings_pages.gd")
const Settings := preload("res://settings.gd")
const Economy := preload("res://economy.gd")
const Codes := preload("res://codes.gd")
const Customs := preload("res://customs.gd")
const Palette := preload("res://gui/palette.gd")
const Book := preload("res://book.gd")
const Species := preload("res://species.gd")

const DAY := 86400
const AWAY := Vector2i(20000, 0)   # where a player's window waits while another's is worked
const LAYOUTS := {"open": "res://gui/book_page.gd", "album": "res://gui/book_album.gd", "cards": "res://gui/book_cards.gd", "ticks": "res://gui/book_ticks.gd"}
const COMMON := [   # what every player has seen: page, cast, times, days ago
	["move:stretch", ["kitten:rare"], 31, 21], ["move:yawn", ["rabbit:common"], 12, 21], ["move:sit_and_look", ["otter:rare"], 44, 21],
	["move:nap", ["kitten:common"], 9, 20], ["move:groom", ["kitten:epic"], 17, 21], ["move:look_at_cursor", ["otter:common"], 26, 21],
	["move:sneeze", ["panda:common"], 5, 14], ["move:listen", ["rabbit:common"], 14, 19], ["move:hunt", ["kitten:rare"], 8, 20],
	["move:nose_twitch", ["rabbit:common"], 19, 19], ["move:tickle", ["kitten:common"], 6, 21],
	["move:dizzy", ["panda:common"], 1, 5], ["pair:sit_together", ["otter:common", "panda:common"], 3, 12]]
# Three players' books, so that nobody is asked the same thing twice: the page
# with the one Legendary stamp, the page just found, who is out.
const STORIES := [
	{"more": [["move:prance", ["unicorn:legendary"], 1, 6], ["pair:sniff", ["kitten:epic", "rabbit:common"], 11, 20]], "found": ["pair:near_miss", ["kitten:rare", "rabbit:common"]], "out": ["kitten", "otter"]},
	{"more": [["pair:sniff", ["kitten:epic", "rabbit:rare"], 11, 6], ["move:belly_roll", ["otter:rare"], 2, 3]], "found": ["pair:splash_play", ["otter:common", "duckling:rare"]], "out": ["rabbit", "panda"]},
	{"more": [["pair:stare_contest", ["otter:epic", "kitten:rare"], 2, 6], ["move:chitter", ["squirrel:common"], 4, 9]], "found": ["pair:hedgehog_defence", ["hedgehog:common", "kitten:rare"]], "out": ["hedgehog", "duckling"]},
]

var server := TCPServer.new()
var busy := false
var books := {}                    # how many pages -> [Book._pages, Book._by_id]
var log_to: FileAccess
var players := {}                  # who -> {w, game, acts}
var tmp := ""


func _initialize() -> void:
	await process_frame
	var a := OS.get_cmdline_user_args()
	log_to = FileAccess.open(a[1], FileAccess.READ_WRITE if FileAccess.file_exists(a[1]) else FileAccess.WRITE)
	log_to.seek_end()
	tmp = a[1].get_basename() + "-data"
	DirAccess.make_dir_recursive_absolute(tmp)
	Customs.dir = tmp.path_join("custom")
	Palette.theme = "dark"
	root.gui_embed_subwindows = true
	root.set_flag(Window.FLAG_NO_FOCUS, true)
	root.position = Vector2i(6000, 200)
	root.size = Vector2i(1100, 760)
	root.title = "Behaviour Book: being played"
	if FileAccess.file_exists(a[0]):
		var n := 0
		for line in FileAccess.get_file_as_string(a[0]).split("\n", false):
			n += 1
			Palette.theme = JSON.parse_string(line).get("theme", "dark")
			var out: Dictionary = await _do(JSON.parse_string(line))
			var f := FileAccess.open(a[1].get_base_dir().path_join("%03d.webp" % n), FileAccess.WRITE)
			f.store_buffer(out.get("png", PackedByteArray()))
			f.close()
			print("PLAY %03d %s" % [n, line])
		preload("res://critters/dragon.gd").finish_reading()
		quit()
		return
	if server.listen(int(a[0]), "127.0.0.1") != OK:
		print("PLAY no port")
		quit(1)
		return
	RenderingServer.viewport_set_update_mode(root.get_viewport_rid(), RenderingServer.VIEWPORT_UPDATE_DISABLED)   # nobody looks at it
	print("PLAY ready")
	while not FileAccess.file_exists(tmp.path_join("stop")):
		while server.is_connection_available():
			_serve(server.take_connection())
		await process_frame
	print("PLAY stopped")
	preload("res://critters/dragon.gd").finish_reading()
	quit()


func _serve(s: StreamPeerTCP) -> void:
	var text := ""
	var until := Time.get_ticks_msec() + 5000
	while not text.ends_with("\n") and Time.get_ticks_msec() < until:
		s.poll()
		var n := s.get_available_bytes()
		if n > 0:
			text += s.get_utf8_string(n)
		else:
			await process_frame
	var ask = JSON.parse_string(text)
	if not ask is Dictionary:
		s.disconnect_from_host()
		return
	while busy:
		await process_frame
	busy = true
	var last: Dictionary = players.get(str(ask.who), {}).get("last", {})
	var out: Dictionary
	if ask.has("n") and last.get("n") == ask.n:   # asked again, its answer lost on the way: not done twice
		out = last.out.duplicate()
	else:
		out = await _do(ask)
		if players.has(str(ask.who)):
			players[str(ask.who)]["last"] = {"n": ask.get("n"), "out": out.duplicate()}
	busy = false
	var png: PackedByteArray = out.get("png", PackedByteArray())
	out["png"] = png.size()
	s.put_data((JSON.stringify(out) + "\n").to_utf8_buffer())
	if not png.is_empty():
		s.put_data(png)
	while s.get_status() == StreamPeerTCP.STATUS_CONNECTED and Time.get_ticks_msec() < until + 20000:
		s.poll()
		await process_frame
	s.disconnect_from_host()


func _new(ask: Dictionary) -> Dictionary:
	var many := int(ask.get("pages", 0))
	var dir := tmp.path_join(str(ask.who).validate_filename())
	DirAccess.make_dir_recursive_absolute(dir)
	var game = Tested.Game.new()
	game.native = null
	game.all = many > 0
	game.settings = Settings.new()
	game.settings.path = dir.path_join("settings.json")
	game.codes = Codes.new()
	game.codes.path = dir.path_join("codes.json")
	var eco = Economy.new()
	game.economy = eco
	eco.save_path = dir.path_join("economy.json")
	eco.berries = 4371
	root.add_child(game)
	var story: Dictionary = STORIES[maxi(0, int(ask.story))]
	var now := int(Time.get_unix_time_from_system())
	eco.book.clear()
	if many > 0:
		var tiers := ["common", "common", "common", "rare", "common", "rare", "common", "epic"]
		for p in Book.pages():
			if str(p.id).begins_with("made:") and int(p.n) % 3 != 0 and p.points == 0:
				var cast: Array = Book.default_cast(p)
				cast[0] = Book.cast_key(str(cast[0]).get_slice(":", 0), tiers[(int(p.n) / 3) % tiers.size()])
				eco.book[p.id] = {"first": now - (int(p.n) % 90 + 1) * DAY, "count": int(p.n) % 23 + 1, "best": Book.cast_points(cast), "cast": cast, "new": false}
	for s in COMMON + story.more:
		eco.book[s[0]] = {"first": now - s[3] * DAY, "count": s[2], "best": Book.cast_points(s[1]), "cast": s[1], "new": false}
	eco.book[story.found[0]] = {"first": now - 60, "count": 1, "best": Book.cast_points(story.found[1]), "cast": story.found[1], "new": true}
	for sp in Species.DATA:
		if eco.book.values().any(func(e): return e.cast.any(func(k): return str(k).begins_with(sp + ":"))):
			eco.collection[sp + (":legendary" if Species.is_special(sp) else ":common")] = {"first": 1, "count": 3}
	if int(ask.story) < 0:   # the first day: nothing seen or met
		eco.book.clear()
		eco.collection.clear()
	game.hosts = story.out.map(func(sp): return Tested.Out.new(sp))
	var w = Kept.Win.new()
	w.main = game
	w.pages = Pages.new(w)
	w.pages.book = load(LAYOUTS[ask.layout]).new(w)
	w.pages.book.here = func(): return true
	root.add_child(w)
	w.size = Vector2i(int(ask.get("wide", 1100)), 760)   # `wide`: a maximised window's shape
	w.borderless = true
	w.gui_embed_subwindows = true   # an open list is in its picture
	w.position = AWAY
	w.page = "book"
	w.rebuild(false)
	w.show()
	return {"w": w, "game": game, "acts": 0, "pages": many, "layout": ask.layout, "story": ask.story, "began": Time.get_ticks_msec()}


func _mouse(at: Vector2, button := 0, down := false) -> void:
	var e: InputEventMouse
	if button == 0:
		e = InputEventMouseMotion.new()
	else:
		e = InputEventMouseButton.new()
		e.button_index = button
		e.pressed = down
		e.button_mask = MOUSE_BUTTON_MASK_LEFT if down and button == MOUSE_BUTTON_LEFT else 0
	e.position = at   # through the window it is in: only so does a button know the pointer is on it
	e.global_position = at
	root.push_input(e, true)


func _key(code: int, unicode := 0) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.keycode = code
		e.physical_keycode = code
		e.unicode = unicode if down else 0
		e.pressed = down
		root.push_input(e, true)


func _do(ask: Dictionary) -> Dictionary:
	var who := str(ask.who)
	var many := int(ask.get("pages", 0))
	if not books.has(many):
		if many > 0:
			Admin.fill_book(many)
		else:
			Book.rebuild()
			Book.pages()
		books[many] = [Book._pages, Book._by_id]
	Book._pages = books[many][0]
	Book._by_id = books[many][1]
	if not players.has(who) or ask.get("again", false):
		if players.has(who):
			players[who].w.queue_free()
			players[who].game.queue_free()
		players[who] = _new(ask)
	var pl: Dictionary = players[who]
	var w: Window = pl.w
	var from := Time.get_ticks_msec()
	var frames := Engine.get_process_frames()
	w.process_mode = Node.PROCESS_MODE_INHERIT
	w.position = Vector2i.ZERO
	w.grab_focus()
	await process_frame
	if pl.get("waiting", false):   # its pictures gave up their turn when it stood still
		w.rebuild(false)
		await process_frame
	if is_instance_valid(pl.get("list")) and not pl.list.get_popup().visible:   # an open list closes when another plays
		pl.list.show_popup()
		await process_frame
	var act: Array = ask.get("do", [])
	if not act.is_empty() and act[0] == "bye":   # done with: its window goes
		w.queue_free()
		pl.game.queue_free()
		players.erase(who)
		return {"state": {}}
	if not act.is_empty() and act[0] != "look" and act[0] != "answer":
		pl.acts += 1
	var at := Vector2(float(act[1]), float(act[2])) if act.size() > 2 and act[0] in ["click", "hover", "scroll"] else Vector2.ZERO
	match str(act[0]) if not act.is_empty() else "":
		"click":
			_mouse(at)
			await process_frame
			_mouse(at, MOUSE_BUTTON_LEFT, true)
			await process_frame
			_mouse(at, MOUSE_BUTTON_LEFT, false)
		"hover":
			_mouse(at)
		"scroll":
			_mouse(at)
			var way := MOUSE_BUTTON_WHEEL_DOWN if float(act[3]) > 0 else MOUSE_BUTTON_WHEEL_UP
			for i in absi(int(act[3])):
				_mouse(at, way, true)
				_mouse(at, way, false)
				await process_frame
		"type":
			for ch in str(act[1]):
				_key(KEY_NONE, ch.unicode_at(0))
			await process_frame
		"key":
			_key({"enter": KEY_ENTER, "esc": KEY_ESCAPE, "backspace": KEY_BACKSPACE, "tab": KEY_TAB}.get(str(act[1]), KEY_NONE))
	await create_timer(0.5).timeout
	var shut := not w.visible   # Esc or the cross: Settings closes; here it is opened again
	if shut:
		w.show()
		await create_timer(0.4).timeout
	var Picture = load("res://gui/book_picture.gd")
	var late := Time.get_ticks_msec() + 9000
	while pl.layout in ["cards", "album"] and Time.get_ticks_msec() < late and _any_waiting(w, Picture):
		await process_frame
	if str(act[0] if not act.is_empty() else "") in ["click", "hover"]:
		await create_timer(float(ask.get("wait", 0.5))).timeout   # so a scene is under way
	var img: Image = null
	if DisplayServer.get_name() != "headless":   # nothing is drawn there: only what was pressed can be tried
		RenderingServer.viewport_set_update_mode(w.get_viewport_rid(), RenderingServer.VIEWPORT_UPDATE_ALWAYS)   # one frame of it, not all: the VM draws slowly
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		img = w.get_texture().get_image()
	var book = w.pages.book
	var state := {"page": w.page, "id": book.id, "name": Book.page(book.id).get("name", ""), "by": book.by, "acts": pl.acts, "closed": shut}
	log_to.store_line(JSON.stringify({"t": Time.get_datetime_string_from_system(), "ms": Time.get_ticks_msec() - pl.began, "who": who, "layout": pl.layout, "story": pl.story, "pages": Book.pages().size(), "task": ask.get("task", ""), "do": act, "took": Time.get_ticks_msec() - from, "frames": Engine.get_process_frames() - frames, "state": state}))
	log_to.flush()
	pl["list"] = null
	for o in w.find_children("*", "OptionButton", true, false):
		if o.get_popup().visible:
			pl["list"] = o
	pl["waiting"] = _any_waiting(w, Picture)
	for n in w.find_children("*", "Control", true, false):
		if n.get_script() == Picture:
			n._let_go()   # or it holds up the next player's
	w.position = AWAY
	RenderingServer.viewport_set_update_mode(w.get_viewport_rid(), RenderingServer.VIEWPORT_UPDATE_DISABLED)
	w.process_mode = Node.PROCESS_MODE_DISABLED
	return {"state": state, "png": img.save_webp_to_buffer(true, 0.86) if img != null else PackedByteArray()}


func _any_waiting(n: Node, kind) -> bool:
	for ch in n.get_children():
		if ch.get_script() == kind and ch.get_child_count() + int(ch.is_processing()) > 0 and ch.is_processing() or _any_waiting(ch, kind):
			return true
	return false
