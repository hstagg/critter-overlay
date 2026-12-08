extends SceneTree
## The Shop while berries arrive (gui/settings_window.gd rebuild). Its prices
## and buttons depend on what you have, so it is drawn again for every berry:
## about twice a minute while you work. That used to
##   - send the rail of things to buy back to its top each time, and
##   - throw away an open question ("Buy the bed?") with the page
## (found by reading, 2026-12-06). Now the rail keeps its place while it shows
## the same things, and a question that is open stays open.
##
## The Shop page needs the whole game behind it, so a stand-in page with a
## rail is built here; the real page is checked to register its rail.
## Run: godot --headless --path godot --script res://shop_keep_test.gd

const Settings := preload("res://settings.gd")
const SettingsWindow := preload("res://gui/settings_window.gd")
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


class StubUpdater extends RefCounted:
	func version_name(v: String) -> String:
		return v


class StubMain extends Node:
	const VERSION := "9.9.9"
	var settings: Node
	var economy := StubEconomy.new()
	var updater := StubUpdater.new()
	var native = null
	var admin = null
	var paused := false
	func admin_on() -> bool:
		return false
	func collection_counts() -> Array:
		return [3, 40]
	func reports_on() -> bool:
		return true
	func status() -> Dictionary:
		return {"mode": "running", "focus_min": 12, "out": 0, "max_out": 8,
			"next_text": "Next critter in 3 min", "next_progress": 0.4, "luck": 1.6, "desk": [], "species_out": [],
			"rare_hour": {"enabled": true, "on": false, "start": "21:00", "end": "22:00", "start_h": 21,
				"how": "twice as likely", "starts_in_min": 90, "ends_in_min": 150}}


class RailPages extends "res://gui/settings_pages.gd":
	# A page with a rail as the Shop's: a scroller of its own, registered.
	var showing := ["kitten", "all"]
	func build(_page: String, body: VBoxContainer) -> void:
		var sc := ScrollContainer.new()
		sc.custom_minimum_size = Vector2(300, 200)
		var tall := Control.new()
		tall.custom_minimum_size = Vector2(280, 3000)
		sc.add_child(tall)
		body.add_child(sc)
		w.live["shop_rail"] = sc
		w.live["shop_rail_of"] = showing.duplicate()
	func refresh(_live: Dictionary, _s: Dictionary) -> void:
		pass


func _initialize() -> void:
	await process_frame   # the root is in the tree from the first frame
	K.c = Palette.colours(false)
	K.dark = false
	var main := StubMain.new()
	main.settings = Settings.new()
	main.settings.path = "user://test_shop_keep.json"
	var w: Window = SettingsWindow.new()
	w.main = main
	var pages := RailPages.new(w)
	w.pages = pages
	root.add_child(w)
	w.page = "shop"
	w.rebuild()
	w.show()
	await process_frame
	await process_frame

	# A berry arrives: the page is drawn again, the rail where it stood.
	var rail: ScrollContainer = w.live.shop_rail
	rail.scroll_vertical = 640
	check(rail.scroll_vertical == 640, "the rail scrolls (the test's own ground)")
	w._on_berries(121)
	w._process(0.1)
	check(w.live.shop_rail != rail, "a berry draws the Shop again")
	await process_frame
	await process_frame
	check(w.live.shop_rail.scroll_vertical == 640, "and its rail is where it stood: %d" % w.live.shop_rail.scroll_vertical)

	# Another critter, or another filter: other things, from the top.
	w.live.shop_rail.scroll_vertical = 640
	pages.showing = ["otter", "all"]
	w.rebuild()
	await process_frame
	await process_frame
	check(w.live.shop_rail.scroll_vertical == 0, "another critter's things start at the top: %d" % w.live.shop_rail.scroll_vertical)
	w.live.shop_rail.scroll_vertical = 640
	pages.showing = ["otter", "head"]
	w.rebuild()
	await process_frame
	await process_frame
	check(w.live.shop_rail.scroll_vertical == 0, "and another filter's: %d" % w.live.shop_rail.scroll_vertical)

	# A question that is open stays open through it.
	var bought := [0]
	w.confirm("Buy the bed?", "8,000 berries.", "Buy it", func(): bought[0] += 1)
	var asked: ConfirmationDialog = null
	for ch in w.get_children():
		if ch is ConfirmationDialog:
			asked = ch
	check(asked != null, "a question is asked")
	w._on_berries(122)
	w._process(0.1)
	await process_frame
	check(is_instance_valid(asked) and not asked.is_queued_for_deletion() and asked.get_parent() == w, "a berry arriving leaves the question open")
	if is_instance_valid(asked):
		asked.confirmed.emit()
	check(bought[0] == 1, "and its answer is heard")
	await process_frame
	check(not is_instance_valid(asked), "answered, it goes")

	# The real Shop registers its rail, and what the rail shows.
	var src := FileAccess.get_file_as_string("res://gui/settings_pages.gd").replace("\r\n", "\n")
	var rail_src := src.get_slice("\nfunc _rail(sp: String, worn: Array) -> Control:", 1).get_slice("\nfunc ", 0)
	check(rail_src.contains("w.live[\"shop_rail\"] = sc") and rail_src.contains("w.live[\"shop_rail_of\"] = [sp, shop_slot]"),
		"the Shop's rail is registered with the critter and the filter it shows")

	w.hide()
	w.free()
	main.settings.free()
	main.free()
	print("SHOP KEEP TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)
