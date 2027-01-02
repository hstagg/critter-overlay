extends SceneTree
## Headless check that a Settings page cannot make the window's contents
## wider than the window. The title bar's Minimise and Close buttons stand at
## the right end of the row the page is in, so a page too wide pushed them
## off the window's edge. Home did, with several Rare or better critters out:
## the label over each ("Epic squirrel") widened its place on the desk strip.
##   - Home fits its room with the worst desks; the labels name the critter
##     while that fits and say the tier alone when it does not;
##   - whatever a page asks for, the window's row stays the window's width;
##   - Maximise (the title bar's button) draws the same design bigger to fill
##     the screen the window is on, and the page fits there too;
##   - the Admin page fits: its longest check title once made it too wide,
##     and the version numbers at its right edge were cut in half;
##   - on a PC set to Arabic or Hebrew it is laid out from the left, as
##     everywhere: Godot turned every row round there, with English words.
## Run: godot --headless --path godot --script res://settings_fit_test.gd

const Settings := preload("res://settings.gd")
const SettingsWindow := preload("res://gui/settings_window.gd")
const Pages := preload("res://gui/settings_pages.gd")
const Admin := preload("res://admin.gd")
const Collection := preload("res://gui/collection.gd")
const Economy := preload("res://economy.gd")
const Species := preload("res://species.gd")
const Palette := preload("res://gui/palette.gd")
const K := preload("res://gui/controls.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class StubEconomy extends RefCounted:
	signal berries_changed(total)
	var berries := 120
	var sightings := []
	var infinite := false


class StubUpdater extends RefCounted:
	signal changed
	var release := {"version": "3.5.0"}
	var _store := {"last_net": 1798300000}
	func version_name(v: String) -> String:
		return v


class StubSession extends RefCounted:
	# The codes, or the edition, of this session (the Admin page's switches).
	var session
	func _init(s) -> void:
		session = s


class StubMain extends Node:
	# What the sidebar, the title bar, the Home and the Admin page ask of main.gd.
	const VERSION := "9.9.9"
	var settings: Node
	var economy = StubEconomy.new()
	var updater := StubUpdater.new()
	var native = null
	var admin = null
	var settings_win: Window = null
	var codes := StubSession.new({})
	var edition := StubSession.new("")
	var paused := false
	var desk := []
	var is_admin := false
	func admin_on() -> bool:
		return is_admin
	func collection_counts() -> Array:
		return [3, 40]
	func reports_on() -> bool:
		return true
	func spawn_now() -> void:
		pass
	var mode := "running"
	func toggle_pause() -> void:
		pass
	func status() -> Dictionary:
		var out := []
		for d in desk:
			out.append(d.species)
		return {"mode": mode, "focus_min": 12, "out": desk.size(), "max_out": 8,
			"next_text": "Next critter in 3 min", "next_progress": 0.4, "luck": 1.6, "gift_text": "Next gift in 8 min",
			"desk": desk, "species_out": out,
			"rare_hour": {"enabled": true, "on": false, "start": "21:00", "end": "22:00", "start_h": 21,
				"how": "twice as likely", "starts_in_min": 90, "ends_in_min": 150}}


class BigScreen extends "res://gui/settings_window.gd":
	# Settings on a 2560 x 1400 work area, right of a 1920 px main screen.
	const AREA := Rect2i(1920, 0, 2560, 1400)
	func _work_area() -> Rect2i:
		return AREA


class WidePages extends "res://gui/settings_pages.gd":
	# A page that asks for far more width than the window has.
	var wide := 3000
	func build(_page: String, body: VBoxContainer) -> void:
		var c := Control.new()
		c.custom_minimum_size = Vector2(wide, 40)
		body.add_child(c)
	func refresh(_live: Dictionary, _s: Dictionary) -> void:
		pass


func out(list: Array) -> Array:
	var desk := []
	for e in list:
		desk.append({"species": e[0], "tier": e[1], "napping": false})
	return desk


func texts(n: Node, into: Array) -> Array:
	if n is Label:
		into.append(n.text)
	for ch in n.get_children():
		texts(ch, into)
	return into


func _initialize() -> void:
	await process_frame   # the root is in the tree from the first frame
	K.c = Palette.colours(false)
	K.dark = false
	var main := StubMain.new()
	main.settings = Settings.new()
	main.settings.path = "user://test_settings_fit.json"
	var w: Window = BigScreen.new()
	w.main = main
	w.pages = Pages.new(w)
	root.add_child(w)             # never shown
	for l in ["ar", "he_IL"]:
		TranslationServer.set_locale(l)
		check(not root.is_layout_rtl() and not w.is_layout_rtl(), "laid out from the left on a PC set to %s" % l)
	TranslationServer.set_locale("en")

	var seven := func(sp: String, tier: String) -> Array:
		var l := []
		for i in 7:
			l.append([sp, tier])
		return l
	var crowded := [
		["seven Legendary golden kittens", seven.call("golden_kitten", "legendary"), "Legendary"],
		["seven Epic squirrels", seven.call("squirrel", "epic"), ""],        # whichever label fits
		["seven Epic hedgehogs", seven.call("hedgehog", "epic"), "Epic"],
		["seven Rare hedgehogs", seven.call("hedgehog", "rare"), "Rare"],
		["a mixed full desk", [["unicorn", "legendary"], ["hedgehog", "epic"], ["duckling", "rare"], ["kitten", "common"],
			["golden_kitten", "legendary"], ["squirrel", "epic"], ["otter", "rare"], ["panda", "epic"]], "Epic"],
	]
	for t in crowded:
		main.desk = out(t[1])
		w.page = "home"
		w.rebuild()
		check(w.overflow() == 0, "Home with %s fits the page: %d px too wide" % [t[0], w.overflow()])
		var row: Control = w.get_child(w.get_child_count() - 1)   # (no question is open here: rebuild keeps those)
		check(row.get_combined_minimum_size().x <= SettingsWindow.W,
			"and the window's row, with the Close button at its end, is no wider than the window: %d of %d" % [row.get_combined_minimum_size().x, SettingsWindow.W])
		var said := texts(w._body, [])
		if t[2] != "":
			check(said.has(t[2]), "%s: the labels say the tier alone (%s)" % [t[0], t[2]])
		await process_frame       # the page before it is freed

	# The everyday desk keeps the design's label, in the critter's own name.
	main.desk = out([["kitten", "common"], ["rabbit", "common"], ["otter", "rare"], ["kitten", "common"], ["golden_kitten", "legendary"]])
	w.rebuild()
	var said := texts(w._body, [])
	check(said.has("Sea otter") and not said.has("Rare otter"), "with room, a label names the critter by its own name: Sea otter")
	check(said.has("Legendary golden kitten") and not said.has("Legendary golden_kitten"), "in words, not the game's own name for it")
	check(w.overflow() == 0, "and that desk fits the page too")
	await process_frame

	# The sidebar's card pictures the critters out. With those, a gift on
	# its way and the admin build's extra row, the sidebar is still no
	# taller than the window (its buttons at the foot would be cut off).
	main.is_admin = true
	main.desk = out(crowded[4][1])
	w.rebuild()
	check(w.live.faces.visible and w.live.faces.get_child_count() == SettingsWindow.FACES, "the sidebar's card pictures the critters out, %d at most: %d" % [SettingsWindow.FACES, w.live.faces.get_child_count()])
	check(texts(w._side, []).has("8 of 8 out"), "and counts them beside the pictures")
	check(w._side.get_combined_minimum_size().x <= SettingsWindow.SIDE_W, "nor wider than its place, which would take it from every page: %d of %d" % [w._side.get_combined_minimum_size().x, SettingsWindow.SIDE_W])
	check(w._side.get_combined_minimum_size().y <= SettingsWindow.H, "the sidebar is no taller than the window: %d of %d" % [w._side.get_combined_minimum_size().y, SettingsWindow.H])
	await process_frame
	main.desk = []
	w.rebuild()
	check(not w.live.faces.visible and texts(w._side, []).has("0 of 8 critters out"), "with nobody out there are no pictures, and the line says what it counts")
	main.is_admin = false
	await process_frame

	# Paused: everyone is hidden and nobody comes, and the card says so.
	main.desk = out(crowded[4][1])
	w.rebuild()
	var wide: float = w._side.get_combined_minimum_size().x
	await process_frame
	main.mode = "paused"
	w.rebuild()
	var card := texts(w._side, [])
	check(card.has("Paused") and card.has("8 hiding") and card.has("Nobody new until you resume") and card.has("Your time still counts"), "paused, the card says who is hiding, that nobody comes and that the time counts: %s" % [card])
	check(w._side.get_combined_minimum_size().x <= wide, "and the sidebar is no wider for it: %d, %d before" % [w._side.get_combined_minimum_size().x, wide])
	await process_frame
	main.desk = []
	w.rebuild()
	check(texts(w._side, []).has("0 of 8 critters out"), "paused with nobody out, nobody is hiding")
	main.mode = "running"
	await process_frame

	# Maximise: the 1100 x 760 design grown to fill the work area.
	check(is_equal_approx(SettingsWindow.max_scale(Vector2(1920, 1032)), 1032.0 / 760.0), "on a 1920 x 1032 work area the design grows until it is as tall as it")
	check(is_equal_approx(SettingsWindow.max_scale(Vector2(1080, 1880)), 1080.0 / 1100.0), "on an upright screen, until it is as wide")
	w.position = Vector2i(2100, 60)
	main.desk = out(crowded[3][1])
	w.rebuild()
	var maxb: Button = null
	for b in w.find_children("*", "Button", true, false):
		if b.tooltip_text == "Maximise" and not b.is_queued_for_deletion():
			maxb = b
	check(maxb != null, "the title bar has a Maximise button")
	if maxb != null:
		maxb.pressed.emit()
		check(w.maximised() and Rect2i(w.position, w.size) == BigScreen.AREA, "it fills the work area of the screen the window is on: %s %s" % [w.position, w.size])
		check(is_equal_approx(w.content_scale_factor, 1400.0 / 760.0), "drawn bigger: %.2f" % w.content_scale_factor)
		check(w.overflow() == 0, "the page fits its wider room (%d px too wide)" % w.overflow())
		maxb.pressed.emit()
		check(not w.maximised() and w.position == Vector2i(2100, 60) and w.size == Vector2i(SettingsWindow.W, SettingsWindow.H) and is_equal_approx(w.content_scale_factor, 1.0),
			"pressed again, it is back where it stood at its own scale: %s %s %.2f" % [w.position, w.size, w.content_scale_factor])
	await process_frame

	# The Collection with everybody met in every colour: a visitor met shows a
	# pip for each of its colours, and the unicorn's seven once made its card,
	# and the page, too wide.
	var stub = main.economy
	var eco := Economy.new()
	eco.save_path = "user://test_settings_fit_economy.json"   # never written: nothing here earns
	for sp in Species.DATA:
		for t in Collection.TIERS:
			eco.collection["%s:%s" % [sp, t]] = {"count": 120, "first": 1798300000}
		for v in Species.variants(sp) if Species.is_special(sp) else []:
			eco.collection["%s:legendary:%s" % [sp, v]] = {"count": 120, "first": 1798300000}
	eco.sightings = [{"species": "unicorn", "t": 1798300000, "tier": "legendary", "variant": "starry_night"}]
	main.economy = eco
	w.page = "collection"
	w.rebuild()
	check(w.overflow() == 0, "the Collection with everybody met fits the page: %d px too wide" % w.overflow())
	var album = null
	for n in w._body.find_children("*", "", true, false):
		if n.get_script() == Collection:
			album = n
	check(album != null and album.cards.size() == Species.DATA.size(), "with a card for each")
	for sp in album.cards if album != null else {}:
		var card_w: float = album.cards[sp].get_combined_minimum_size().x
		check(card_w <= Collection.CARD_W, "the %s's card is as wide as the others: %d px" % [sp, card_w])
	main.economy = stub
	w.page = "home"
	w.rebuild()
	await process_frame
	eco.free()

	# The Admin page, whole: from its title to the box for ideas at its end.
	main.is_admin = true
	main.admin = Admin.new(main)
	main.settings_win = w
	w.page = "admin"
	w.rebuild()
	said = texts(w._body, [])
	check(said.has("Public now") and said.has("Pairs, clothes, events") and said.has("Ideas and anything else"), "the Admin page is built to its end")
	check(w.overflow() == 0, "and fits the page: %d px too wide" % w.overflow())
	main.is_admin = false
	main.admin = null
	main.settings_win = null
	await process_frame

	# Whatever a page asks for, the title bar's buttons stay in the window.
	w.pages = WidePages.new(w)
	w.rebuild()
	var row: Control = w.get_child(w.get_child_count() - 1)
	check(row.get_combined_minimum_size().x <= SettingsWindow.W,
		"a page 3000 px wide leaves the window's row at the window's width: %d of %d" % [row.get_combined_minimum_size().x, SettingsWindow.W])
	check(w.overflow() > 2000, "and the tour is told the page is too wide (%d px)" % w.overflow())

	# Drawn smaller, as on 1366 x 768 at 125%, the window is 973 px across, not
	# the 973.5 of the design. A page as wide as its room is not too wide then.
	var f := 708.0 * 0.95 / SettingsWindow.H
	w.content_scale_factor = f
	w.size = Vector2i(Vector2(SettingsWindow.W, SettingsWindow.H) * f)
	check(w.size.x == 973, "the smaller window is %d px across" % w.size.x)
	var room: int = SettingsWindow.W - SettingsWindow.SIDE_W - 80
	w.pages.wide = room
	w.rebuild()
	check(w.overflow() == 0, "part of a pixel is not too wide: %d px" % w.overflow())
	w.pages.wide = room + 2
	w.rebuild()
	check(w.overflow() > 0, "two are: %d px" % w.overflow())

	w.pages = null
	w.free()
	main.settings.free()
	main.free()
	print("SETTINGS FIT TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
