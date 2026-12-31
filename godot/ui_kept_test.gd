extends SceneTree
## Headless check that moving the Settings window's pages about loses nothing
## (the UI update, design/ui-3.5/build-plan.md, section 2). It builds every
## page in every state it has, with a stand-in for the game behind it, and:
##
##   1. Nothing lost. Every control a player can work (button, switch,
##      slider, list, text box) is written down by its words. The list as it
##      was in 3.4.0 is kept in test_data/ui_kept.json, and every control in
##      it must still be found somewhere. The ones meant to go are in GONE.
##   2. Every setting still saves. On the settings pages each switch, slider,
##      list and choice is worked, and what it writes ("focus.max_out") must
##      be what a control of that name wrote in 3.4.0.
##   3. Every old door still opens. Each page name the code opens Settings by
##      (notes, the tray, the Studio's back button) builds a page.
##   4. The Studio's doors. Start building and Edit shapes, pressed on My
##      critters, each ask the game for the Studio.
##   5. No view is wider than its page (settings_window.gd overflow), and
##      the sidebar is never taller than the window.
##   6. Where things live (design/ui-3.5, layout C): the sidebar lists the
##      game's pages with Settings alone at its foot; Settings is one page
##      with a tab for each page of settings there was, and one for codes,
##      which the Shop's link opens; the sidebar's card shows the berries,
##      changed in place, and the next gift. Each critter has a page, opened
##      from its card in the Collection, holding everything the Critters page
##      held for it; Size and Opacity are on the Desk tab.
##   7. Start over, pressed and agreed to, closes the window, and the page it
##      was pressed on can go, with no error. The Shop and My critters stay
##      when Settings is closed, and the cast drawn before them goes.
## And, as the Shop needs the whole game stood in behind it, the Shop's Mine
## filter is checked here too.
##
## A control is known by its own words, or its tooltip, or what a screen
## reader calls it, or failing those the title of the row it is in; one of
## a row's choices by the row's title and its own words. Numbers are written
## as #, so a price can change.
## Adding a control never fails this test. Renaming or removing one does:
## if that was meant, record the list again and commit it:
##   godot --headless --path godot --script res://ui_kept_test.gd -- --record
## Run: godot --headless --path godot --script res://ui_kept_test.gd

const Settings := preload("res://settings.gd")
const Economy := preload("res://economy.gd")
const Codes := preload("res://codes.gd")
const Edition := preload("res://edition.gd")
const Customs := preload("res://customs.gd")
const Species := preload("res://species.gd")
const Wear := preload("res://wear.gd")
const Prop := preload("res://prop.gd")
const Share := preload("res://share.gd")
const Fixtures := preload("res://critters/kit/fixtures.gd")
const Palette := preload("res://gui/palette.gd")
const K := preload("res://gui/controls.gd")
const Collection := preload("res://gui/collection.gd")
const CritterView := preload("res://gui/critter_view.gd")
const Critter := preload("res://critters/critter.gd")

const KEPT := "res://test_data/ui_kept.json"
const ROOT := "user://ui_kept_test"
# The page names of 3.4.0: each must go on opening a page, whatever the
# sidebar lists.
const OLD_PAGES := ["home", "critters", "my_critters", "focus", "world", "sound", "collection", "shop", "system"]
# Controls of 3.4.0 that were meant to go, by name, each with the change that
# took it.
# Still there under a plainer name (3.7, the first ten minutes): first-time
# players did not know that Pause hides, took "Stay on the desktop" for the way
# to bring critters back, and feared "Reset kitten" would lose the kitten.
# "Rare sighting notes" had no Off for gifts, and nobody after fewer notes
# looked there.
const RENAMED := {
	"button: Pause": "button: Pause and hide",
	"button: Pause critters": "button: Pause and hide",
	"switch: Stay on the desktop": "switch: Stay behind windows",
	"button: My critters": "button: Make your own",
	"button: Open My critters": "button: Go to Make your own",
	"choice: Rare sighting notes = Off": "choice: Notes in the corner = Off",
	"choice: Rare sighting notes = Rare and up": "choice: Notes in the corner = All",
	"choice: Rare sighting notes = Epic and up": "choice: Notes in the corner = Epic and up",
	"choice: Rare sighting notes = Legendary": "choice: Notes in the corner = Legendary",
}
const GONE := [
	# Sound's second list of critters (step 2). Each one's switch stays on its
	# own card ("Kitten pop sound"), writing the same setting.
	"switch: Duckling sound", "switch: Golden kitten sound", "switch: Hedgehog sound", "switch: Kitten sound",
	"switch: Otter sound", "switch: Panda sound", "switch: Rabbit sound", "switch: Squirrel sound",
	"switch: Turtle sound", "switch: Unicorn sound",
	# Their rows in the sidebar (step 3). Each is a tab of Settings now, with
	# everything it held, and its page name still opens it (check 3).
	"button: Focus", "button: World", "button: Sound", "button: System",
	# The Critters page (step 5). Its row in the sidebar goes with it: each
	# critter's card in the Collection is the button that chose it ("button:
	# Kitten", still found), and opens a page with every control its card
	# had. The picker's last tile opened My critters, as the sidebar's row
	# and each homemade critter's card do. Reset all critters is a row of
	# Settings > App, beside Reset all settings, its button worded Reset.
	"button: Critters", "button: Your own critters", "button: Make a critter of your own", "button: Reset all critters",
	# Bring an animation's button on Make a critter reads Get started, as
	# Draw in your own app's does: it opens a page, which has the Pick a file
	# that opens the file window.
	"button: Pick a file",
]

var fails := 0
var checks := 0
var found := {}                    # a control's name -> the most of it on one view
var wrote := {}                    # a control's name -> what working it writes
var seen_views := []


func now_called(name: String) -> String:
	# The name a control of 3.4.0 has now: each critter's own Reset says what
	# it resets instead of naming the critter.
	if name.begins_with("button: Reset ") and name != "button: Reset all critters":
		return "button: Reset these settings"
	return RENAMED.get(name, name)


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


# --- The game behind the window ----------------------------------------------------

class StubUpdater extends RefCounted:
	var state := "idle"
	var note := ""
	var release := {}
	var fetch = null
	var click := true
	var steam := false
	func version_name(v: String) -> String:
		return v
	func newer(_a: String, _b: String) -> bool:
		return true
	func one_click() -> bool:
		return click
	func progress() -> Vector2i:
		return Vector2i(1048576, 4194304)
	func download() -> void:
		pass
	func cancel() -> void:
		pass
	func retry() -> void:
		pass


class StubGame extends Node:
	# What the window and its pages ask of main.gd. `said` is what they asked
	# it to do; `studio` is each time they asked for the Studio.
	const VERSION := "9.9.9"
	const HARD_MAX := 25
	var settings: Node
	var economy: Node
	var codes: RefCounted
	var edition := Edition.new()       # never decided: free, and no file written
	var updater := StubUpdater.new()
	var native = RefCounted.new()      # only ever asked whether it is there
	var admin = null
	var paused := false
	var with_admin := false            # the admin build's row in the sidebar (never its page)
	var gift := "Next gift in 5 min"
	var said := []
	var studio := []
	var dressed := []                  # who was last dressed, and in what
	var settings_win: Window
	func admin_on() -> bool:
		return with_admin
	var met := 3
	func collection_counts() -> Array:
		return [met, 40]
	func reports_on() -> bool:
		return true
	func desktop_ok() -> bool:
		return true
	func met_variant(_sp: String) -> String:
		return ""
	func is_startup() -> bool:
		return false
	func shortcut_state(_slot: int) -> int:
		return 1
	func diagnostics() -> String:
		return ""
	func status() -> Dictionary:
		var desk := [{"species": "kitten", "tier": "common", "napping": false},
			{"species": "otter", "tier": "rare", "napping": true}]
		return {"mode": "running", "focus_min": 12, "out": 2, "max_out": 8,
			"next_text": "Next critter in 3 min", "next_progress": 0.4, "luck": 1.6, "gift_text": gift,
			"desk": desk, "species_out": ["kitten", "otter"],
			"rare_hour": {"enabled": true, "on": false, "start": "21:00", "end": "22:00", "start_h": 21,
				"how": "twice as likely", "starts_in_min": 90, "ends_in_min": 150}}
	func full() -> bool:
		return true                   # a full player, as when it held a creator code (step 3)
	func open_studio(doc := {}, id := "") -> void:
		studio.append([doc, id])
	func set_startup(_on: bool) -> void:
		said.append("set_startup")
	func spawn_now() -> void:
		said.append("spawn_now")
	func toggle_pause() -> void:
		said.append("toggle_pause")
	func preview_sound(_sp: String) -> void:
		said.append("preview_sound")
	func set_worn(sp: String, items: Array) -> void:
		said.append("set_worn")
		dressed = [sp, items]
	func set_dye(_sp: String, _id: String, _dye: String) -> void:
		said.append("set_dye")
	func put_out(_pid: String, _out: bool) -> void:
		said.append("put_out")
	func spawn_homemade(_id: String) -> void:
		said.append("spawn_homemade")
	func remove_homemade(_id: String) -> void:
		said.append("remove_homemade")
	func set_shortcut(_slot: int, _key: Dictionary) -> void:
		said.append("set_shortcut")
	func reregister_shortcuts() -> void:
		said.append("reregister_shortcuts")
	func redeem_code(_text: String) -> Dictionary:
		return {"result": "wrong"}
	func call_critter(_sp: String, _tier: String) -> bool:
		return true
	func check_updates_now() -> void:
		said.append("check_updates_now")
	func install_update() -> void:
		said.append("install_update")
	func open_report(_why: String) -> void:
		said.append("open_report")
	func start_over() -> void:
		said.append("start_over")
		settings_win.hide()   # as main.gd does
	func quit_app() -> void:
		said.append("quit_app")


class Win extends "res://gui/settings_window.gd":
	# The window, which can be held still while its controls are worked.
	var still := false
	func rebuild(keep_scroll := true) -> void:
		if not still:
			super(keep_scroll)
	func go(which: String) -> void:
		if not still:
			super(which)


class Watched extends "res://gui/settings_pages.gd":
	# The pages. While `quiet`, a control's write is noted and not made.
	var quiet := false
	var keys := []
	func set_value(key: String, v, rebuild := false) -> void:
		if quiet:
			keys.append(key)
		else:
			super(key, v, rebuild)


class Errors extends Logger:
	# Whatever Godot itself reports while it is listening.
	var seen := []
	func _log_error(_function: String, file: String, line: int, code: String, why: String, _notify: bool, _type: int, _traces: Array[ScriptBacktrace]) -> void:
		seen.append("%s:%d %s %s" % [file, line, code, why])


var game: StubGame
var w: Win
var pages: Watched


# --- A control's name --------------------------------------------------------------

static func plain(text: String) -> String:
	# One line, with every number as #.
	var re := RegEx.new()
	re.compile("[0-9][0-9,.]*")
	return re.sub(" ".join(text.split("\n")).strip_edges(), "#", true)


func _first_label(n: Node, stop: Node):
	# The first label under n, or `stop` itself if that comes first, or null.
	if n == stop:
		return stop
	if n is Label and n.text.strip_edges() != "":
		return n
	for ch in n.get_children():
		var got = _first_label(ch, stop)
		if got != null:
			return got
	return null


func title_of(ctl: Control, top: Node) -> String:
	# The title of the row a control is in: the nearest label that comes
	# before it on the page.
	var a := ctl.get_parent()
	while a != null:
		var got = _first_label(a, ctl)
		if got is Label:
			return got.text
		if a == top:
			break
		a = a.get_parent()
	return ""


static func choice_of(b: Node) -> Array:
	# The buttons of the segmented choice b is one of (controls.gd seg: a
	# panel, a row, nothing but worded buttons), or [].
	if not (b is Button) or b is OptionButton:
		return []
	var row := b.get_parent()
	if not (row is HBoxContainer) or not (row.get_parent() is PanelContainer) or row.get_child_count() < 2:
		return []
	for s in row.get_children():
		if not (s is Button) or s.text == "" or s.icon != null:
			return []
	return row.get_children()


static func picks(b: Node) -> bool:
	# A button that only ever picks a value, so it can be pressed here: one of
	# a segmented choice, a chip in a wrapping row (a trail), or a stepper's
	# Fewer and More (controls.gd seg, chip, stepper).
	if not choice_of(b).is_empty():
		return true
	if not (b is Button) or b is OptionButton:
		return false
	var p := b.get_parent()
	if p is HFlowContainer:
		return b.text != "" and b.icon == null
	return p is HBoxContainer and p.get_parent() is PanelContainer and p.get_child_count() == 3 \
		and p.get_child(1) is Label and b.text == "" and b.icon != null


func name_of(n: Node, top: Node) -> String:
	if n is K.Toggle:
		return "switch: " + plain(str(n.get_meta("aria", "")))
	if n is OptionButton:
		return "list: " + plain(title_of(n, top))
	if n is Slider:
		return "slider: " + plain(title_of(n, top))
	if n is LineEdit or n is TextEdit:
		return "box: " + plain(n.placeholder_text)
	if n is BaseButton:
		var options := choice_of(n)
		if not options.is_empty():
			# By its row's title ("Theme = Dark"), so a choice that gains an
			# option keeps its name. One with no row of its own (the Shop's
			# filter) is known by its first option.
			var panel: Node = n.get_parent().get_parent()
			var title := title_of(panel, panel.get_parent())
			if title != "":
				return "choice: %s = %s" % [plain(title), plain(n.text)]
			return "choice (%s...): %s" % [plain(options[0].text), plain(n.text)]
		var t: String = str(n.get("text")) if "text" in n else ""
		if t.strip_edges() == "":
			t = n.tooltip_text if n.tooltip_text != "" else n.accessibility_name
		if t.strip_edges() == "":
			var inner = null
			for ch in n.get_children():
				inner = _first_label(ch, null) if inner == null else inner
			t = inner.text if inner is Label else "(no words) " + title_of(n, top)
		return "button: " + plain(t)
	return ""


func controls(n: Node, into: Array) -> Array:
	# Every control under n that is staying (a page just replaced is still
	# there, waiting to be freed).
	if n.is_queued_for_deletion():
		return into
	if n is K.Toggle or n is BaseButton or n is Slider or n is LineEdit or n is TextEdit:
		into.append(n)
	for ch in n.get_children():
		controls(ch, into)
	return into


func note(tops: Array, work: bool) -> void:
	# Write down the controls under these nodes: how many of each name, and,
	# on a settings page, what working each one writes.
	var here := {}
	for top in tops:
		for ctl in controls(top, []):
			var name := name_of(ctl, top)
			here[name] = int(here.get(name, 0)) + 1
			if work:
				var did := _work(ctl)
				if not did.is_empty():
					var all: Array = wrote.get(name, [])
					for d in did:
						if not d in all:
							all.append(d)
					all.sort()
					wrote[name] = all
	for name in here:
		found[name] = maxi(int(found.get(name, 0)), here[name])


func _work(ctl: Control) -> Array:
	# Work a switch, slider, list or choice where it stands, and say what it
	# wrote: setting keys, and what it asked of the game. Nothing is saved and
	# no page is built again while this goes on. Other buttons are not
	# pressed: some open a web page or a folder.
	w.still = true
	pages.quiet = true
	pages.keys = []
	game.said = []
	if ctl is K.Toggle:
		ctl.toggled.emit(ctl.on)
	elif ctl is OptionButton:
		ctl.item_selected.emit(ctl.selected)
	elif ctl is Slider:
		ctl.value_changed.emit(ctl.value)
	elif picks(ctl):
		ctl.pressed.emit()
	var did: Array = pages.keys.duplicate()
	for s in game.said:
		did.append("game: " + s)
	pages.quiet = false
	w.still = false
	return did


# --- The views ---------------------------------------------------------------------

func reset() -> void:
	# Everything a view can depend on, as on a first run with plenty of berries.
	var eco := game.economy
	eco.berries = 500000
	eco.owned = []
	eco.worn = {}
	eco.dyes_owned = {}
	eco.dyed = {}
	eco.treats = []
	eco.props_out = {}
	eco.collection = {"kitten:common": {"first": 1, "count": 3}, "otter:rare": {"first": 2, "count": 1}}
	eco.sightings = [{"t": 1760000000, "species": "otter", "tier": "rare"}]
	game.settings.tuning = false
	game.settings.data = Settings.DEFAULTS.duplicate(true)
	game.updater.state = "idle"
	game.updater.release = {}
	game.updater.click = true
	game.updater.steam = false
	game.codes.session = {}
	game.codes.refresh()
	game.paused = false
	game.with_admin = false
	game.gift = "Next gift in 5 min"
	w.tab = "focus"
	w.selected_species = "kitten"
	w.focus_species = ""
	w.capturing = -1
	pages.shop_slot = "all"
	pages.shop_try = ""
	pages.shop_dye = ""
	pages.code_text = ""
	pages.code_note = ""
	pages.jump = ""
	pages.shortcut_note = ""
	pages.creator_note = ""
	pages.my.view = "list"
	pages.my.selected = ""
	pages.my.filter = "All"
	pages.my.sharing = false
	pages.my.share_note = ""


func show_view(name: String, page: String, work: bool, setup := Callable()) -> void:
	reset()
	if setup.is_valid():
		setup.call()
	w.page = page
	w.rebuild(false)
	check(w._body.get_child_count() > 0, "the view builds: " + name)
	check(w.overflow() == 0, "the view fits its page: %s (%d px too wide)" % [name, w.overflow()])
	var tall := ceili(w._side.get_combined_minimum_size().y)
	check(tall <= w.H, "the sidebar is no taller than the window: %s (%d of %d px)" % [name, tall, w.H])
	# The page, the sidebar and the title bar.
	var tops: Array = [w._body, w._side, w._scroll.get_parent().get_child(0)]
	seen_views.append(name)
	note(tops, work)
	await process_frame       # the page before it is freed


func picture(path: String) -> void:
	var img := Image.create(160, 120, false, Image.FORMAT_RGBA8)
	img.fill(Color(0.8, 0.8, 0.8))
	img.fill_rect(Rect2i(40, 30, 80, 60), Color(0.9, 0.5, 0.3))
	img.save_png(path)


func clear_dir(path: String) -> void:
	if not DirAccess.dir_exists_absolute(path):
		return
	for d in DirAccess.get_directories_at(path):
		clear_dir(path.path_join(d))
	for f in DirAccess.get_files_at(path):
		DirAccess.remove_absolute(path.path_join(f))
	DirAccess.remove_absolute(path)


func button(text: String) -> Button:
	# The showing page's button with these words.
	for b in controls(w._body, []):
		if b is Button and b.text == text:
			return b
	return null


func _initialize() -> void:
	await process_frame       # the root is in the tree from the first frame
	clear_dir(ROOT)
	DirAccess.make_dir_recursive_absolute(ROOT)
	Customs.dir = ROOT.path_join("custom")     # never the player's own critters
	Customs.all_ways_on()
	Customs.load_all()
	K.c = Palette.colours(false)
	K.dark = false

	game = StubGame.new()
	game.settings = Settings.new()
	game.settings.path = ROOT.path_join("settings.json")
	game.codes = Codes.new()
	game.codes.path = ROOT.path_join("codes.json")
	game.economy = Economy.new()
	game.economy.save_path = ROOT.path_join("economy.json")
	game.economy.infinite_flag = ROOT.path_join("no_infinite_flag")   # not the developer's own flag
	game.economy.codes = game.codes
	for sp in Species.DATA:
		game.economy.row_caps[sp] = Species.row(sp).get("rarity_max", "epic")
		if Species.row(sp).get("special", false):
			game.economy.row_variants[sp] = Species.variants(sp)
	w = Win.new()
	w.main = game
	pages = Watched.new(w)
	w.pages = pages
	root.add_child(w)             # never shown

	var eco := game.economy
	var S := game.settings
	var all_species: Array = Species.DATA.keys()

	# --- Home, and the frame around every page.
	await show_view("home", "home", true)
	await show_view("home, paused", "home", true, func(): game.paused = true)
	await show_view("home, the admin build's sidebar", "home", true, func(): game.with_admin = true)

	# --- Each critter's page, in every state it has, and the admin build's
	# extra row.
	for sp in all_species:
		await show_view("critter, " + sp, "critter", true, func(): w.selected_species = sp)
	await show_view("critter, admin build", "critter", true, func(): S.tuning = true)
	await show_view("critter, switched off", "critter", true, func(): S.set_value("species.kitten.enabled", false))
	await show_view("critter, the last one on", "critter", true, func():
		for sp in all_species:
			S.set_value("species.%s.enabled" % sp, sp == "kitten"))
	await show_view("critter, a treat bought", "critter", true, func(): eco.treats = ["kitten"])
	var hat: String = Wear.ITEMS.keys().filter(func(i): return Wear.fits(i, "kitten"))[0]
	await show_view("critter, dressed", "critter", true, func():
		eco.owned = [hat]
		eco.worn = {"kitten": [hat]})
	await show_view("critter, every version met", "critter", true, func():
		for t in ["rare", "epic"]:
			eco.collection["kitten:" + t] = {"first": 3, "count": 2})
	var visitor: String = all_species.filter(func(s): return Species.is_special(s))[0]
	await show_view("critter, a visitor met", "critter", true, func():
		w.selected_species = visitor
		eco.collection[visitor + ":legendary"] = {"first": 4, "count": 1}
		eco.collection["%s:legendary:%s" % [visitor, Species.variants(visitor)[0]]] = {"first": 4, "count": 1})

	# --- Focus, World, Sound.
	await show_view("focus", "focus", true)
	await show_view("focus, on a timer", "focus", true, func(): S.set_value("focus.mode", "timer"))
	await show_view("world", "world", true)
	await show_view("world, admin build", "world", true, func(): S.tuning = true)
	await show_view("sound", "sound", true)

	# --- System: each state of the updater, and creator mode.
	await show_view("system", "system", true)
	for st in ["available", "downloading", "ready", "failed"]:
		await show_view("system, update " + st, "system", true, func():
			game.updater.state = st
			game.updater.release = {"version": "9.9.10"})
	await show_view("system, update to fetch by hand", "system", true, func():
		game.updater.state = "available"
		game.updater.release = {"version": "9.9.10"}
		game.updater.click = false)
	# The Steam build (updater.gd steam): one line, and nothing to press.
	await show_view("system, the Steam build", "system", true, func():
		game.updater.steam = true
		game.updater.state = "available"
		game.updater.release = {"version": "9.9.10"})
	check(w._body.find_children("*", "Label", true, false).any(func(l): return l.text == "Steam keeps Critter Overlay up to date."),
		"the Steam build's Updates row says Steam updates it")
	for b in ["What is new", "Check now", "Download", "Get it", "Off", "Tell me", "Download for me"]:
		var there := w._body.find_children("*", "Button", true, false).filter(func(x): return x.text == b).size()
		check(there == (1 if b == "Off" else 0), "the Steam build's Updates row has no %s button (Off is the notes' own)" % b)
	await show_view("system, creator mode", "system", true, func():
		game.codes.set_session("creator", true)
		S.set_value("system.creator_mode", true))
	# The code box, which was a section of System (step 4).
	await show_view("codes", "codes", true)
	await show_view("codes, a pack held", "codes", true, func(): game.codes.set_session("creator", true))

	# --- The Shop: nothing picked, clothes at each stage, a showpiece.
	var item := ""
	for id in Wear.ITEMS:
		if item == "" and Wear.fits(id, "kitten") and Wear.unlocked(id, {}) and Codes.pack_of(id) == "" and Wear.dyeable(id):
			item = id
	var dye := ""
	for d in Wear.DYES:
		if dye == "" and Codes.pack_of(d) == "":
			dye = d
	var prop: String = Prop.PROPS.keys().filter(func(p): return Codes.pack_of(p) == "")[0]
	check(item != "" and dye != "", "there is a dyeable thing for a kitten to try on, and a dye (the test's own ground)")
	await show_view("shop", "shop", false)
	await show_view("shop, trying on", "shop", false, func(): pages.shop_try = item)
	await show_view("shop, too dear", "shop", false, func():
		pages.shop_try = item
		eco.berries = 0)
	await show_view("shop, owned", "shop", false, func():
		pages.shop_try = item
		eco.owned = [item])
	await show_view("shop, a dye tried", "shop", false, func():
		pages.shop_try = item
		pages.shop_dye = dye
		eco.owned = [item])
	await show_view("shop, worn, a dye owned", "shop", false, func():
		pages.shop_try = item
		pages.shop_dye = dye
		eco.owned = [item]
		eco.worn = {"kitten": [item]}
		eco.dyes_owned = {item: [dye]})
	await show_view("shop, dressed", "shop", false, func():
		eco.owned = [item]
		eco.worn = {"kitten": [item]})
	await show_view("shop, a showpiece", "shop", false, func(): pages.shop_try = "prop:" + prop)
	await show_view("shop, a showpiece too dear", "shop", false, func():
		pages.shop_try = "prop:" + prop
		eco.berries = 0)
	await show_view("shop, a showpiece owned", "shop", false, func():
		pages.shop_try = "prop:" + prop
		eco.owned = [prop])
	await show_view("shop, a showpiece out", "shop", false, func():
		pages.shop_try = "prop:" + prop
		eco.owned = [prop]
		eco.props_out = {prop: 0.5})
	await show_view("shop, showpieces only", "shop", false, func(): pages.shop_slot = "showpiece")

	# --- The Shop's Mine filter: only what you own, and a line with nothing yet.
	await show_view("shop, mine, nothing owned", "shop", false, func(): pages.shop_slot = "mine")
	var tiles := controls(w.live.shop_rail, [])
	var words := []
	for l in w._body.find_children("*", "Label", true, false):
		if not l.is_queued_for_deletion():
			words.append(l.text)
	check(tiles.is_empty() and words.any(func(t): return t.begins_with("Nothing of yours yet")), "Mine with nothing owned lists nothing and says so: %d tiles" % tiles.size())
	await show_view("shop, mine", "shop", false, func():
		pages.shop_slot = "mine"
		eco.owned = [item, prop])
	tiles = controls(w.live.shop_rail, []).map(func(t): return name_of(t, w._body))
	check(tiles.size() == 2 and tiles.has("button: Try on the " + Wear.item_name(item).to_lower()) and tiles.has("button: " + Prop.prop_name(prop)),
		"Mine lists what you own, clothes and showpieces, and nothing else: %s" % [tiles])

	# --- The Collection and My critters, with none of your own, then some.
	await show_view("collection", "collection", false)
	await show_view("collection, one switched off", "collection", false, func(): S.set_value("species.otter.enabled", false))
	await show_view("my critters, none yet", "my_critters", false)
	var pic := ROOT.path_join("photo.png")
	picture(pic)
	pages.my.importer.open_file(ProjectSettings.globalize_path(pic))
	await show_view("my critters, a picture being made", "my_critters", false)
	pages.my.importer.name = "Toffee"
	pages.my.importer.keep()
	var sticker: String = Customs.ids()[0]
	var kit := Customs.add_folder(Fixtures.kitten_kit(ROOT.path_join("src/kitten_side")))
	var lilac := Customs.add_folder(Share.write_builder_kit(Fixtures.LILAC, "Lilac", ROOT.path_join("src/lilac")))
	check(sticker != "" and kit != "" and lilac != "" and Customs.badge(Customs.all[lilac]) == "Shapes",
		"a picture, a drawn critter and one built from shapes are made (the test's own ground)")
	await show_view("collection, with your own", "collection", false)
	await show_view("my critters", "my_critters", false)
	await show_view("my critters, make", "my_critters", false, func(): pages.my.view = "make")
	for id in [sticker, kit, lilac]:
		await show_view("my critters, one: " + Customs.badge(Customs.all[id]), "my_critters", false, func():
			pages.my.view = "detail"
			pages.my.selected = id)
		await show_view("my critters, sharing: " + Customs.badge(Customs.all[id]), "my_critters", false, func():
			pages.my.view = "detail"
			pages.my.selected = id
			pages.my.sharing = true)
	await show_view("shop, one of your own", "shop", false, func(): w.selected_species = kit)

	# --- 1 and 2: against the list kept from 3.4.0.
	if "--record" in OS.get_cmdline_user_args():
		var f := FileAccess.open(KEPT, FileAccess.WRITE)
		f.store_string(JSON.stringify({"controls": found, "writes": wrote}, "\t", true) + "\n")
		f.close()
		print("RECORDED %d controls on %d views, %d of them with what they write, to %s" % [found.size(), seen_views.size(), wrote.size(), KEPT])
	var kept = JSON.parse_string(FileAccess.get_file_as_string(KEPT))
	check(typeof(kept) == TYPE_DICTIONARY and kept.get("controls", {}).size() > 100, "the list kept from 3.4.0 is there: " + KEPT)
	if typeof(kept) == TYPE_DICTIONARY:
		for name in kept.get("controls", {}):
			if name in GONE:
				continue
			var had := int(kept.controls[name])
			var have := int(found.get(now_called(name), 0))
			check(have >= had, "still there: %s (%d on a page in 3.4.0, %d now)" % [name, had, have])
		for name in kept.get("writes", {}):
			if name in GONE:
				continue
			for key in kept.writes[name]:
				check(key in wrote.get(now_called(name), []), "%s still writes %s (now: %s)" % [name, key, wrote.get(now_called(name), [])])
		var written := []
		for name in wrote:
			written += wrote[name]
		for name in GONE:
			check(not found.has(name), "meant to go, and gone: " + name)
			for key in kept.get("writes", {}).get(name, []):
				check(key in written, "what it wrote, another control still writes: " + key)

	# --- 3: every page name the code opens Settings by builds a page.
	var names := OLD_PAGES.duplicate()
	var re := RegEx.new()
	re.compile("(?:open_settings|open_settings_at|\\.go)\\(\"([a-z_]+)\"")
	var files := ["res://main.gd", "res://admin.gd"]
	for dir in ["res://gui", "res://gui/studio"]:
		for f in DirAccess.get_files_at(dir):
			if f.ends_with(".gd"):
				files.append(dir.path_join(f))
	for f in files:
		for m in re.search_all(FileAccess.get_file_as_string(f)):
			if not m.get_string(1) in names:
				names.append(m.get_string(1))
	check(names.has("my_critters") and names.has("system") and names.has("collection"), "the code's page names are found: %s" % [names])
	for name in names:
		if name == "admin":
			continue          # the admin build's own page
		reset()
		w.go(name)
		check(w.page != "" and w._body.get_child_count() > 0, "Settings opened on \"%s\" shows a page" % name)
		await process_frame

	# --- 6: where things live. The sidebar: the game's pages, then Settings.
	reset()
	w.go("home")
	var rows: Array = controls(w._side, []).filter(func(b): return b is Button).map(func(b): return b.text)
	check(rows.slice(0, 6) == ["Home", "Collection", "Behaviour Book", "Make your own", "Shop", "Settings"],
		"the sidebar lists the game's pages, then Settings: %s" % [rows])
	# A count at the end of a row leaves its name be ("Make your own" ran into its New).
	for b in controls(w._side, []).filter(func(x): return x is Button and x.get_child_count() > 0 and x.get_child(0) is PanelContainer):
		var wide: float = 14.0 + 20.0 + 12.0 + b.get_theme_font("font").get_string_size(b.text, HORIZONTAL_ALIGNMENT_LEFT, -1, b.get_theme_font_size("font_size")).x
		check(wide + b.get_child(0).get_combined_minimum_size().x + 10.0 <= w.SIDE_W - 28.0, "the count on %s leaves its name be: %d px and %d" % [b.text, wide, b.get_child(0).get_combined_minimum_size().x])
	# Its card: the berries, changed where they stand, and the next gift.
	check(w.live.berries.text == "500,000 berries", "the sidebar's card shows the berries: " + w.live.berries.text)
	check(w.live.gift.visible and w.live.gift.text == "Next gift in 5 min", "and the next gift, as the game words it: " + w.live.gift.text)
	var page_was: Node = w._body
	w.show()                  # a berry changes nothing while the window is closed
	w._on_berries(1)
	check(w.live.berries.text == "1 berry" and w._body == page_was and not page_was.is_queued_for_deletion(),
		"a berry changes the count in place, the page left as it is: " + w.live.berries.text)
	game.gift = ""
	w._refresh()
	check(not w.live.gift.visible, "with every gift had, the card has no gift line")
	game.met = 4
	w._refresh()
	var found := (w._side as Node).find_children("*", "Label", true, false).filter(func(l): return l.text == "4/40")
	check(found.size() == 1 and w._body == page_was, "somebody new walks in, and the Collection's count beside its name goes up with the page left as it is")
	game.met = 3
	# What lies over a picture or a card says its name to a screen reader, and
	# to no one else: a label at the pointer hid the very thing pointed at.
	for name in ["shop", "collection"]:
		w.go(name)
		var over: Array = controls(w._body, []).filter(func(b): return b.accessibility_name != "")
		check(over.size() > 5 and over.all(func(b): return b.tooltip_text == ""), "%s: no label comes up over a picture (%d of them)" % [name, over.size()])
	w.go("home")
	w.hide()
	await process_frame
	# Settings: one page, a tab for each page of settings there was.
	var tab_names: Array = w.TABS.map(func(t): return t[1])
	check(tab_names == ["Desk", "World", "Sound", "App", "Edition and codes"], "Settings' tabs are Desk, World, Sound, App, and Edition and codes: %s" % [tab_names])
	for i in w.TABS.size():
		reset()
		w.go(w.TABS[(i + 1) % w.TABS.size()][0])       # from another tab
		var tabs: Array = controls(w._body, []).filter(func(b): return name_of(b, w._body).begins_with("choice: Settings = "))
		check(tabs.map(func(b): return b.text) == tab_names, "every tab is offered on %s: %s" % [w.page, tabs.map(func(b): return b.text)])
		if tabs.size() == tab_names.size():
			tabs[i].pressed.emit()
			check(w.page == w.TABS[i][0] and w._body.get_child_count() > 1, "the %s tab shows what \"%s\" showed" % [tab_names[i], w.TABS[i][0]])
		await process_frame
	reset()
	w.go("system")
	w.go("home")
	w.go("settings")
	check(w.page == "system", "the sidebar's Settings row opens the tab last shown: " + w.page)
	# The code box is in its own tab, the one place a lock sends the player.
	var boxes := func() -> int:
		return controls(w._body, []).filter(func(b): return name_of(b, w._body) == "box: Paste your code here").size()
	check(boxes.call() == 0, "the App tab no longer holds the code box")
	await process_frame
	w.go("codes")
	check(boxes.call() == 1 and button("Redeem") != null, "the Edition and codes tab holds the code box and Redeem")
	await process_frame
	w.go("shop")
	var have: Array = controls(w._body, []).filter(func(b): return b is LinkButton and b.text == "Have a code?")
	check(have.size() == 1, "the Shop has its Have a code? link")
	if have.size() == 1:
		have[0].pressed.emit()
		check(w.page == "codes" and boxes.call() == 1, "and it opens the code box: " + w.page)
	await process_frame

	# One page per critter. Its card in the Collection names it, met or not,
	# and opens its page; "critters", a page until 3.5.0, opens the Collection.
	reset()
	S.set_value("species.otter.enabled", false)
	w.go("critters")
	check(w.page == "collection", "what opened the Critters page opens the Collection: " + w.page)
	var texts := func() -> Array:
		return w._body.find_children("*", "Label", true, false).filter(func(l): return not l.is_queued_for_deletion()).map(func(l): return l.text)
	var labels: Array = texts.call()
	check(all_species.all(func(sp): return Collection.species_name(sp) in labels), "every critter's card names it, met or not: %s" % [labels])
	check("Not yet met" in labels and "Seen 3" in labels and "Off" in labels, "a card says whether its critter has been met, and if it is switched off")
	# Its picture is the most everyday look that has been met: only the calico
	# met, and the kitten's card shows the calico.
	var looks := func() -> Dictionary:
		var out := {}
		for p in w._body.find_children("*", "VBoxContainer", true, false):
			if p is Collection and not p.is_queued_for_deletion():
				for cr in p._previews:
					out[cr.species] = cr.version
		return out
	var shown: Dictionary = looks.call()
	check(shown.get("kitten") == "" and shown.get("otter") == Species.version_for("otter", "rare") and shown.get("rabbit") == "",
		"a card shows the everyday kitten that was met, the Rare otter that was met, and the shadow of an everyday rabbit: %s" % [shown])
	game.economy.collection = {"otter:common": {"first": 3, "count": 1}, "otter:rare": {"first": 2, "count": 1}, "rabbit:epic": {"first": 1, "count": 1}}
	w.go("home")
	w.go("collection")
	shown = looks.call()
	check(shown.get("otter") == "" and shown.get("rabbit") == Species.version_for("rabbit", "epic"),
		"once the everyday otter has come too its card shows that one, and a rabbit met only as an Epic is that Epic: %s" % [shown])
	reset()
	S.set_value("species.otter.enabled", false)
	w.go("home")
	w.go("collection")
	var card_of := func(tip: String) -> Button:
		for b in controls(w._body, []):
			if b is Button and b.accessibility_name == tip:
				return b
		return null
	check(card_of.call("Otter, off") != null, "a switched-off critter's card says so to a screen reader too")
	var kitten_card: Button = card_of.call("Kitten")
	check(kitten_card != null, "the kitten's card is a button")
	var finder = load("res://main.gd").new()
	check(kitten_card != null and finder._find_tooltip(w._body, "Kitten") == kitten_card, "and the filming tools find it by its name")
	finder.free()
	await process_frame
	if kitten_card != null:
		w.selected_species = "otter"
		kitten_card.pressed.emit()
		check(w.page == "critter" and w.selected_species == "kitten", "and it opens the kitten's page: %s, %s" % [w.page, w.selected_species])
		labels = texts.call()
		check("Kitten" in labels and "Its versions" in labels and labels.count("Not yet met") == 2 and "Seen 3 times" in labels,
			"the page shows its versions, the one met by name and the rest unseen: %s" % [labels])
		var does: Button = w._body.find_child("WhatItDoes", true, false)
		check(does != null and "What it does" in labels and "In the Behaviour Book" in labels, "under its picture, the way to its pages in the Book")
		if does != null:
			check(does.get_child(0).get_combined_minimum_size().x <= 220.0 and does.get_child(0).get_combined_minimum_size().y <= does.custom_minimum_size.y, "its words fit in it: %s" % does.get_child(0).get_combined_minimum_size())
		var names_here: Array = controls(w._body, []).map(func(b): return name_of(b, w._body))
		for needs in ["switch: Kitten visits your desk", "choice: How often it visits = Often", "slider: Speed", "slider: Activity",
				"button: Hearts", "switch: Kitten pop sound", "button: Play kitten sound", "button: Reset these settings", "button: Dress up", "button: Call a kitten"]:
			check(needs in names_here, "the kitten's page has " + needs)
		check(not "slider: Size" in names_here and not "slider: Opacity" in names_here, "and nothing that is every critter's")
		w.selected_species = "unicorn"
		w.go("critter")
		await process_frame
		names_here = controls(w._body, []).map(func(b): return name_of(b, w._body))
		check("switch: Unicorn visits your desk" in names_here and "slider: Speed" in names_here
			and names_here.filter(func(n): return "How often it visits" in n).is_empty(), "a Legendary visitor's page has no How often it visits, which would do nothing: %s" % [names_here])
		w.selected_species = "kitten"
		w.go("critter")
		await process_frame
		await process_frame
		button("Dress up").pressed.emit()
		check(w.page == "shop" and w.selected_species == "kitten", "Dress up opens the Shop on that critter: %s, %s" % [w.page, w.selected_species])
		await process_frame
		w.go("critter")
		await process_frame
		if w._body.find_child("WhatItDoes", true, false) != null:
			w._body.find_child("WhatItDoes", true, false).pressed.emit()
			check(w.page == "book" and pages.book.by == {"critter": "kitten"}, "a click on it opens the Book at the kitten's: %s, %s" % [w.page, pages.book.by])
			await process_frame
			pages.book.by = {}
			w.go("critter")
			await process_frame
		button("Back to the Collection").pressed.emit()
		check(w.page == "collection", "Collection, at the top of the page, goes back: " + w.page)
		await process_frame
	# A Legendary visitor's colours stand four to a row beside its picture.
	# The window here is never shown and wraps nothing, so the tiles are
	# measured against the room the page gives them.
	reset()
	w.selected_species = visitor
	eco.collection[visitor + ":legendary"] = {"first": 4, "count": 1}
	eco.collection["%s:legendary:%s" % [visitor, Species.variants(visitor)[0]]] = {"first": 4, "count": 1}
	w.go("critter")
	var flows: Array = w._body.find_children("*", "HFlowContainer", true, false).filter(func(f):
		return f.get_child_count() == Species.variants(visitor).size() and f.get_child(0) is PanelContainer)   # not the Trail's chips
	check(flows.size() == 1, "a visitor met has a tile for each of its colours: %d rows of tiles found" % flows.size())
	if flows.size() == 1:
		var head: Node = flows[0].get_parent().get_parent().get_parent()   # the picture, then the name and the tiles
		var room: float = (w.W - w.SIDE_W - 80) - head.get_child(0).get_combined_minimum_size().x - head.get_theme_constant("separation")
		var widest: float = flows[0].get_children().map(func(t): return t.get_combined_minimum_size().x).max()
		var four: float = 4 * widest + 3 * flows[0].get_theme_constant("h_separation")
		check(head is HBoxContainer and four <= room, "four of them fit a row beside the picture: %d px of %d" % [four, room])
	await process_frame
	# A version met is shown by its own name.
	reset()
	w.selected_species = "otter"
	w.go("critter")
	check(Collection.critter_name("otter", "rare") in texts.call() and Collection.critter_name("otter", "rare") != "Otter",
		"a Rare otter met is on the otter's page by its own name: " + Collection.critter_name("otter", "rare"))
	await process_frame
	# A homemade critter's card opens it in My critters.
	reset()
	w.go("collection")
	var mine_card: Button = card_of.call(str(Customs.all[lilac].get("name", "")))
	check(mine_card != null, "a homemade critter's card is a button")
	if mine_card != null:
		mine_card.pressed.emit()
		check(w.page == "my_critters" and pages.my.view == "detail" and pages.my.selected == lilac, "and it opens that critter in Make your own: %s, %s" % [w.page, pages.my.view])
	await process_frame
	# Its Open the Shop dresses that critter. The Shop knew only the game's
	# own and showed the kitten instead (found 2026-12-24).
	reset()
	pages.my.view = "detail"
	pages.my.selected = lilac
	w.go("my_critters")
	button("Open the Shop").pressed.emit()
	var on_stage: Callable = func() -> Array:   # who is drawn on the page, the dressing room's first
		return w._body.find_children("*", "SubViewportContainer", true, false).filter(func(v): return v is CritterView and v.critter != null and not v.is_queued_for_deletion()).map(func(v): return v.critter.species)
	check(w.page == "shop" and on_stage.call()[0] == lilac, "a homemade critter's Open the Shop dresses it: %s" % [on_stage.call().slice(0, 1)])
	check(on_stage.call().all(func(s): return s == lilac), "and every tile drawn so far is of it: %s" % [on_stage.call()])
	check(button("Lilac") != null and button("Kitten") != null, "its name stands with the others who can be dressed")
	pages.shop_try = item
	eco.owned = [item]
	w.rebuild()
	game.dressed = []
	button("Wear it").pressed.emit()
	check(game.dressed == [lilac, [item]], "and Wear it puts the thing on that critter: %s" % [game.dressed])
	await process_frame
	button("Kitten").pressed.emit()
	check(on_stage.call()[0] == "kitten" and button("Lilac") != null, "the kitten can be picked, and Lilac is still there to go back to")
	await process_frame
	var cat := Customs.add_folder(Fixtures.pixel_cat(ROOT.path_join("src/cat")))
	w.rebuild()
	button(str(Customs.all[cat].name)).pressed.emit()
	check(on_stage.call() == [cat] and texts.call().any(func(t): return t.begins_with("Its head isn't marked")), "one drawn frame by frame with no head marked is told why there is nothing for it")
	await process_frame
	check(button(str(Customs.all[sticker].name)) == null, "a picture, which can never wear anything, is not listed")
	for gone in [sticker, "custom:deleted"]:
		w.selected_species = gone
		w.rebuild()
		check(on_stage.call()[0] == "kitten", "come to with one it can't dress (%s), it is the kitten" % gone)
		await process_frame
	# What was every critter's is in Settings.
	reset()
	w.go("focus")
	var desk_has: Array = controls(w._body, []).map(func(b): return name_of(b, w._body))
	check("slider: Size" in desk_has and "slider: Opacity" in desk_has, "Size and Opacity are on the Desk tab")
	await process_frame
	w.go("system")
	check("Reset all critters" in texts.call(), "Reset all critters is a row of the App tab")
	await process_frame

	# --- 7: Start over, by its own button and its question's.
	game.settings_win = w
	w.show()
	await process_frame
	var errors := Errors.new()
	OS.add_logger(errors)
	button("Start over").pressed.emit()
	var asked: Array = w.get_children().filter(func(ch): return ch is ConfirmationDialog and not ch.is_queued_for_deletion())
	check(asked.size() == 1 and not "start_over" in game.said, "Start over asks first, in a window that is no part of the page")
	asked[0].get_ok_button().pressed.emit()
	check("start_over" in game.said and not w.visible, "agreed to, it starts over and Settings closes")
	w._process(w.KEEP)   # and the page goes, at the soonest it ever could
	check(w._body.get_child_count() == 0, "the page it was pressed on is let go")
	await process_frame
	await process_frame
	OS.remove_logger(errors)
	check(errors.seen.is_empty(), "with no error: %s" % [errors.seen])
	for pg in ["shop", "my_critters"]:
		w.go("collection")
		w.show()
		await process_frame
		w.go(pg)
		await process_frame
		await process_frame
		var cast := Critter._textures.size()
		w.hide()
		w._process(w.KEEP)
		check(w._body.get_child_count() > 0 and Critter._textures.size() < 5 and cast >= Species.DATA.size(),
			"%s stays when Settings is closed, and the cast the Collection drew goes: %d sets of art, then %d" % [pg, cast, Critter._textures.size()])

	# --- 4: the Studio's two doors.
	reset()
	pages.my.view = "make"
	w.go("my_critters")
	var start := button("Start building")
	check(start != null, "Make a critter has Start building")
	if start != null:
		start.pressed.emit()
		check(game.studio.size() == 1 and game.studio[0][1] == "" and game.studio[0][0].is_empty(), "and it asks for the Studio, empty: %s" % [game.studio])
	await process_frame
	reset()
	pages.my.view = "detail"
	pages.my.selected = lilac
	w.go("my_critters")
	var edit := button("Edit shapes")
	check(edit != null, "a critter built from shapes has Edit shapes")
	if edit != null:
		game.studio = []
		edit.pressed.emit()
		check(game.studio.size() == 1 and game.studio[0][1] == lilac and typeof(game.studio[0][0]) == TYPE_DICTIONARY and not game.studio[0][0].is_empty(),
			"and it asks for the Studio with that critter's shapes")
	await process_frame

	# --- The sidebar's My critters opens the grid from every page inside My
	# critters: it did nothing on them, and the way back is small and above.
	for inner in ["make", "detail"]:
		reset()
		pages.my.view = inner
		pages.my.selected = lilac
		pages.my.sharing = inner == "detail"
		w.go("my_critters")
		var nav: Array = w._side.find_children("*", "Button", true, false).filter(func(b): return b.text == "Make your own")
		check(nav.size() == 1, "the sidebar has one Make your own (%s)" % inner)
		if nav.size() == 1:
			nav[0].pressed.emit()
			check(w.page == "my_critters" and pages.my.view == "list" and not pages.my.sharing, "and it leaves the %s page for the grid" % inner)
		await process_frame
	# Draw in your own app and Bring an animation, with nothing brought in.
	for way in ["kit_screen", "frames_screen"]:
		reset()
		pages.my.view = "make"
		w.go("my_critters")
		pages.my.get(way).start()
		check(pages.my.get(way).active, "%s is open" % way)
		w._side.find_children("*", "Button", true, false).filter(func(b): return b.text == "Make your own")[0].pressed.emit()
		check(pages.my.view == "list" and not pages.my.get(way).active, "and the sidebar leaves it for the grid too")
		# With something brought in, it stays, and so does the page under it.
		pages.my.view = "make"
		pages.my.get(way).active = true
		pages.my.get(way).staged = {"name": "half made"}
		var on: Array = [w.page, pages.my.get(way).active]
		pages.my._home_view()
		check(pages.my.view == "make" and pages.my.get(way).active == on[1], "one with something brought in to it stays")
		pages.my.get(way).staged = {}
		pages.my.get(way).active = false
		await process_frame
	# Share opens its card under the actions: the page moves to show it.
	reset()
	pages.my.view = "detail"
	pages.my.selected = lilac
	w.go("my_critters")
	w.show()                  # laid out only while it shows
	for i in 3:
		await process_frame
	w._body.find_children("*", "Button", true, false).filter(func(b): return b.text == "Share")[0].pressed.emit()
	for i in 4:
		await process_frame
	var card: Control = pages.my._share_at
	check(is_instance_valid(card) and card.get_global_rect().end.y <= w._scroll.get_global_rect().end.y + 1.0, "pressing Share shows its card whole: %s in %s" % [card.get_global_rect(), w._scroll.get_global_rect()])
	w.hide()

	w.pages = null
	w.free()
	game.economy.free()
	game.settings.free()
	game.free()
	clear_dir(ROOT)
	print("UI KEPT TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
