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
const Economy := preload("res://economy.gd")
const Settings := preload("res://settings.gd")
const Species := preload("res://species.gd")
const Wear := preload("res://wear.gd")
const Collection := preload("res://gui/collection.gd")
const Prop := preload("res://prop.gd")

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
	var economy: Node
	var settings: Node
	func met_variant(_sp: String) -> String:
		return ""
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
	var went := []
	var live := {}
	func rebuild(_keep := true) -> void:
		pass
	func go(page: String) -> void:
		went.append(page)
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
		check(words(b).has("READY TO USE NOW") and not words(b).has("NO DRAWING APP? START HERE"), "%s: it says so, and no locked way says Start here" % theme)
		check(words(b).find("Use a picture") < words(b).find("Build from shapes"), "%s: and it comes before the locked ones" % theme)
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
			check(words(b).has("Start building") and words(b).count("Get started") == 2 and words(b).has("Pick a picture"), "%s, %s: every way opens" % [theme, which])
			b.free()

		# --- Free keeps 3: the note says so before a 4th, nothing goes.
		main.edition.session = "full"
		for i in 3:
			Customs.add("Pic %d" % i, [picture()])
		main.edition.session = "free"
		var src := root.path_join("kitten.png")
		picture().save_png(src)
		Customs.remove(Customs.ids()[0])
		my.importer.open_file(src)     # the page's own way in, its preview showing
		var form: Control = my.importer.editor()
		check(chips(form) == 1, "%s, free: legs that move are the full edition's, and it says so beside them (%d)" % [theme, chips(form)])
		form.free()
		my.importer.keep()
		check(Customs.ids().size() == 3 and my.importer.editing == "", "%s, free: the third picture is kept, preview and all (%d)" % [theme, Customs.ids().size()])
		check(my.drop(src) == "picture" and my.importer.editing == "" and my.view == "list", "%s, free with 3: a dropped picture goes to the list and its note, not into an editor that can't keep it" % theme)
		my.importer.cancel()
		my.view = "detail"
		my.selected = Customs.ids()[0]
		b = built(my)
		check(press(b, "Make a copy") and my.view == "list" and Customs.ids().size() == 3, "%s, free with 3: so does Make a copy" % theme)
		b.free()
		for f in [["walk.gif", "frames"], ["drawing.svg", "kit"]]:
			my.view = "list"
			check(my.drop(f[0]) == f[1] and my.view == "lock" and my.selected == f[1] and not my.kit_screen.active and not my.frames_screen.active,
				"%s, free: a dropped %s opens that way's lock page, not the way" % [theme, f[0]])
		main.edition.session = "full"  # and the full edition bought from there
		b = built(my)
		check(b.find_children("LockPage", "", true, false).is_empty() and words(b).has("Get started"), "%s: bought, the lock page is gone and the ways are there" % theme)
		b.free()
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

	tables_checks(root)
	settings_checks(root)
	clear_dir(root)
	print("locks_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)


func tables_checks(root: String) -> void:
	# Step 4b: a full-only kind in the Collection and on its own page, and a
	# full-only item and showpiece in the Shop. No real kind or item is
	# full-only yet (the dragon is the first), so the test marks the unicorn
	# and an item for itself.
	var kind := "unicorn"
	var item := "bow"
	var prop: String = Prop.PROPS.keys()[0]
	Species.marked[kind] = true
	Wear.EDITIONS[item] = "full"
	Wear.EDITIONS[prop] = "full"
	for dark in [true, false]:
		K.c = Palette.colours(dark)
		K.dark = dark
		var theme := "dark" if dark else "light"
		var main := StubMain.new()
		main.economy = Economy.new()
		main.economy.save_path = root.path_join("eco.json")
		main.economy.infinite_flag = root.path_join("no_infinite_flag")
		main.economy.full_fn = main.full
		main.economy.berries = 100000
		main.settings = Settings.new()
		main.settings.path = root.path_join("settings.json")
		var w := StubWin.new()
		w.main = main
		w.dark = dark
		var pages = Pages.new(w)
		w.pages = pages
		for which in ["free", "full"]:
			main.edition.session = which
			var free: bool = which == "free"

			# The Collection: the chip on its card, its name, never "Not yet met".
			var col = Collection.new()
			col.full = main.full()
			col.setup(main.economy)
			var card: Control = col.cards.get(kind)
			check(card != null, "%s, %s: the kind has its card" % [theme, which])
			if card != null:
				check((chips(card) == 1) == free, "%s, %s: its card carries the chip: %s" % [theme, which, chips(card)])
				check(words(card).has("Not yet met") != free, "%s, %s: Not yet met only when it can be met" % [theme, which])
				check(words(card).has("Unicorn"), "%s, %s: and says its name" % [theme, which])
			check(chips(col.cards["kitten"]) == 0, "%s, %s: an everyday kind has no chip" % [theme, which])
			# What there is to find counts only the kinds this edition can meet,
			# on the page as in the tray panel and Settings' side.
			var slots := 0
			for s in Species.DATA:
				if not free or not Species.full_only(s):
					slots += Collection.slots_of(main.economy, s).size()
			check(words(col).has("0 of %d found" % slots), "%s, %s: the page counts to %d" % [theme, which, slots])
			var game = load("res://main.gd").new()   # never in the tree: its functions only
			game.economy = main.economy
			game.edition = main.edition
			check(game.collection_counts() == [0, slots], "%s, %s: and so does the tray: %s" % [theme, which, game.collection_counts()])
			game.free()
			col.free()

			# The dragon has no clothes drawn: neither its page nor the Shop offers any.
			w.selected_species = "dragon"
			var dp := VBoxContainer.new()
			pages._critter(dp)
			check(not words(dp).has("Dress up") and not words(dp).has("Clothes"), "%s, %s: nothing offers to dress the dragon" % [theme, which])
			dp.free()
			var shop := VBoxContainer.new()
			pages._shop(shop)
			check(words(shop).has("Kitten") and words(shop).has("Unicorn") and not words(shop).has("Dragon"), "%s, %s: nor does the Shop's row of who to dress" % [theme, which])
			shop.free()

			# Its page: what it is, and the one button, to the codes tab.
			w.selected_species = kind
			var body := VBoxContainer.new()
			pages._critter(body)
			var lock := body.find_children("KindLock", "", true, false)
			check(lock.size() == (1 if free else 0), "%s, %s: the kind's page says it visits the full edition" % [theme, which])
			if free and lock.size() == 1:
				w.went.clear()
				check(press(lock[0], "Get the full edition") and w.went == ["codes"], "%s: its button opens the codes tab" % theme)
			check(words(body).has("Visits your desk") != free, "%s, %s: it has its settings only when it can come" % [theme, which])
			body.free()

			# The Shop: the chip where the price would be, and the try-on panel's button.
			var tile: Control = pages._tile_item(item, "kitten", [])
			check((chips(tile) == 1) == free, "%s, %s: the item's tile carries the chip" % [theme, which])
			check(words(tile).has("%s berries" % pages._thousands(Wear.price(item))) != free, "%s, %s: and a price only when it is sold" % [theme, which])
			tile.free()
			var other: Control = pages._tile_item("glasses", "kitten", [])
			check(chips(other) == 0, "%s, %s: an ordinary item has no chip" % [theme, which])
			other.free()
			var pt: Control = pages._tile_prop(prop)
			check((chips(pt) == 1) == free, "%s, %s: the showpiece's tile carries the chip" % [theme, which])
			pt.free()
		main.economy.free()
		main.settings.free()
		main.free()
		w.free()
	Species.marked.erase(kind)
	Wear.EDITIONS.erase(item)
	Wear.EDITIONS.erase(prop)


func settings_checks(root: String) -> void:
	# Step 4c: Creator for everyone, locked for free; the edition line on
	# Edition and codes; the Founder thank-you once.
	var src := FileAccess.get_file_as_string("res://gui/settings_pages.gd")
	check(src.contains("_creator_section() if _full() else _creator_locked()"), "App shows Creator to all: the switch for full, the lock for free")
	check(src.contains('["codes", "Edition and codes"]'), "the codes tab is called Edition and codes")
	# What the words count is still so: free's kinds, and the Studio's starters.
	var kinds: int = Species.DATA.keys().filter(func(s): return not bool(Species.DATA[s].get("full", false))).size()
	check(kinds == 10 and src.contains("\"Ten kinds of critter, the whole Shop"), "Free edition says how many kinds it has: %d" % kinds)
	check(src.contains("The full edition adds the dragon") and src.contains("\"The dragon. It visits about once a week"), "and both name the dragon, which comes about once a week (edition.gd)")
	var starters: int = load("res://gui/studio/start_page.gd").STARTERS.size()
	check(starters == 17 and str(load("res://gui/my_critters.gd").LOCKED.shapes[2][0]).begins_with("Seventeen starters"), "Build from shapes' lock says how many starters: %d" % starters)
	# Where it is sold and for how much: the page of its own, and the price the README gives.
	check(Pages.BUY == "https://critteroverlay.itch.io/full-edition" and Pages.BUY != Pages.HOME, "the button opens the page that sells the code, not the app's own")
	var readme := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../README.md"))
	check(Pages.PRICE == "$4.99" and readme.contains("The full edition is %s, paid once" % Pages.PRICE), "the README gives the same price as the app")
	for dark in [true, false]:
		K.c = Palette.colours(dark)
		K.dark = dark
		var theme := "dark" if dark else "light"
		var main := StubMain.new()
		var w := StubWin.new()
		w.main = main
		w.dark = dark
		var pages = Pages.new(w)
		w.pages = pages
		var cl: Control = pages._creator_locked()
		check(chips(cl) == 1 and words(cl).has("Creator mode") and words(cl).has("Get the full edition"), "%s: Creator, locked, says what it is with the chip and the button" % theme)
		w.went.clear()
		press(cl, "Get the full edition")
		check(w.went == ["codes"], "%s: and the button opens Edition and codes" % theme)
		cl.free()
		for which in ["free", "full", "founder"]:
			main.edition.session = which
			var e: Control = pages._edition_section()
			var name: String = {"free": "Free edition", "full": "Full edition", "founder": "Founder"}[which]
			check(words(e).has(name), "%s, %s: the edition line says %s" % [theme, which, name])
			check(words(e).has("Buy it on itch.io") == (which == "free"), "%s, %s: the button only for free" % [theme, which])
			check(words(e).any(func(t): return str(t).contains("One payment of $4.99, yours for good.")) == (which == "free"), "%s, %s: the price only for free" % [theme, which])
			e.free()
		main.free()
		w.free()

	# The Founder thank-you: on the start that writes edition.json, never after.
	var save := root.path_join("old_settings.json")
	var f := FileAccess.open(save, FileAccess.WRITE)
	f.store_string("{}")
	f.close()
	var ed := Edition.new()
	ed.path = root.path_join("edition.json")
	ed.decide([save], [], false, "3.6.0")
	check(ed.fresh and ed.founder, "a Founder's first 3.6.0 start: fresh, Founder")
	var again := Edition.new()
	again.path = ed.path
	again.decide([save], [], false, "3.6.0")
	check(not again.fresh and again.founder, "the next start: still Founder, not fresh, so no second thank-you")
	var msrc := FileAccess.get_file_as_string("res://main.gd")
	check(msrc.contains("edition.fresh and edition.founder") and msrc.contains("founder_thanks()"), "main shows the thank-you only then")
	check(msrc.get_slice("func _welcome() -> void:", 1).get_slice("\nfunc ", 0).contains("_founder_note()"), "after the welcome too, which everybody straight from v2.0 gets")
