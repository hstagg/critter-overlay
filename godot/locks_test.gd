extends SceneTree
## Headless checks for the locks you can see (docs/split-build-plan.md, step
## 4, design/ui-3.5/look/30-pick-settings-lock.png): each page built as free,
## full and Founder shows the lock chip and its button, or doesn't. A locked
## thing stays bright and says what it is; every "Get the full edition" and
## "Have a code?" goes to the codes tab.
## Run: godot --headless --path godot --script res://locks_test.gd

const Customs := preload("res://customs.gd")
const Fixtures := preload("res://critters/kit/fixtures.gd")
const Edition := preload("res://edition.gd")
const Palette := preload("res://gui/palette.gd")
const K := preload("res://gui/controls.gd")
const Pages := preload("res://gui/settings_pages.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class StubMain extends Node:
	# What the pages ask of main.gd about the edition.
	var edition := Edition.new()
	var opened := []
	func full() -> bool:
		return edition.is_full()
	func open_settings(page := "", _sp := "") -> void:
		opened.append(page)
	func remove_homemade(id: String) -> void:
		Customs.remove(id)


class StubWin extends Window:
	var main = null
	var pages: RefCounted
	var selected_species := ""
	var dark := true
	func rebuild(_keep := true) -> void:
		pass
	func go(_page: String) -> void:
		pass
	func confirm(_t: String, _b: String, _ok: String, _f: Callable) -> void:
		pass


func clear_dir(path: String) -> void:
	if not DirAccess.dir_exists_absolute(path):
		return
	for d in DirAccess.get_directories_at(path):
		clear_dir(path.path_join(d))
	for f in DirAccess.get_files_at(path):
		DirAccess.remove_absolute(path.path_join(f))
	DirAccess.remove_absolute(path)


func built(my: RefCounted) -> VBoxContainer:
	var body := VBoxContainer.new()
	my.build(body, func(b: VBoxContainer, title: String, _sub: String, right: Control = null):
		var l := Label.new()
		l.text = title
		b.add_child(l)
		if right != null:
			b.add_child(right))
	return body


func chips(n: Node) -> int:
	return n.find_children("LockChip", "", true, false).size()


func words(n: Node) -> Array:
	var out := []
	for x in n.find_children("*", "", true, false):
		if x is Label or x is Button:
			out.append(x.text)
	return out


func press(n: Node, text: String) -> bool:
	for b in n.find_children("*", "Button", true, false):
		if b.text == text:
			b.pressed.emit()
			return true
	return false


func picture() -> Image:
	var img := Image.create(120, 120, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	img.fill_rect(Rect2i(30, 30, 60, 60), Color(0.9, 0.5, 0.3))
	return img


func _init() -> void:
	var root := "user://locks_test"
	clear_dir(root)
	Customs.dir = root.path_join("custom")
	Customs.all_ways_on()
	Customs.load_all()
	for dark in [true, false]:                  # dark first: how the app starts
		K.c = Palette.colours(dark)
		var main := StubMain.new()
		Customs.full_fn = main.full
		var w := StubWin.new()
		w.main = main
		w.dark = dark
		w.pages = Pages.new(w)
		var my: RefCounted = w.pages.my
		var theme := "dark" if dark else "light"

		# --- Make a critter, free: three locked ways, bright, with the chip.
		main.edition.session = "free"
		my.view = "make"
		var b := built(my)
		check(chips(b) == 3, "%s, free: Make a critter shows 3 locks (got %d)" % [theme, chips(b)])
		check(words(b).count("See what it does") == 3, "%s: each reads See what it does" % theme)
		check(words(b).has("Pick a picture"), "%s: a picture is still free" % theme)
		check(press(b, "See what it does") and my.view == "lock", "%s: See what it does opens the lock page" % theme)
		b.free()

		# --- The lock page: what it is, the chip, the two buttons, to the codes tab.
		b = built(my)
		check(b.find_children("LockPage", "", true, false).size() == 1 and chips(b) >= 1, "%s: the lock page shows the chip" % theme)
		check(words(b).has("Get the full edition") and words(b).has("Have a code?"), "%s: and its buttons" % theme)
		main.opened.clear()
		press(b, "Get the full edition")
		press(b, "Have a code?")
		check(main.opened == ["codes", "codes"], "%s: both open the codes tab (got %s)" % [theme, main.opened])
		b.free()

		# --- Full and Founder: no locks, the ways' own buttons.
		for which in ["full", "founder"]:
			main.edition.session = which
			my.view = "make"
			b = built(my)
			check(chips(b) == 0 and not words(b).has("See what it does"), "%s, %s: no locks" % [theme, which])
			check(words(b).has("Start building") and words(b).has("Get started") and words(b).has("Pick a file"), "%s, %s: every way opens" % [theme, which])
			b.free()

		# --- Free keeps 3: the note says so before a 4th, nothing goes.
		main.edition.session = "full"
		for i in 3:
			Customs.add("Pic %d" % i, [picture()])
		main.edition.session = "free"
		my.view = "list"
		b = built(my)
		check(b.find_children("RoomNote", "", true, false).size() == 1, "%s, free with 3: the grid says free keeps 3" % theme)
		b.free()
		main.edition.session = "full"
		b = built(my)
		check(b.find_children("RoomNote", "", true, false).is_empty(), "%s, full with 3: no note" % theme)
		b.free()

		# --- A drawn critter's Edit, as free: the chip, and it opens the lock page.
		for x in Customs.all.keys():
			Customs.remove(x)
		main.edition.session = "full"
		var kid := Customs.add_folder(Fixtures.kitten_kit(root.path_join("kit")))
		main.edition.session = "free"
		my.view = "detail"
		my.selected = kid
		b = built(my)
		check(chips(b) == 1 and words(b).has("Bring in a new version"), "%s, free: a drawn critter's Edit carries the chip" % theme)
		check(press(b, "Bring in a new version") and my.view == "lock" and my.selected == "kit", "%s: and opens the lock page" % theme)
		b.free()
		main.edition.session = "full"
		my.view = "detail"
		my.selected = kid
		b = built(my)
		check(chips(b) == 0, "%s, full: no chip on Edit" % theme)
		b.free()
		for x in Customs.all.keys():
			Customs.remove(x)
		main.free()
		w.free()

	clear_dir(root)
	print("locks_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
