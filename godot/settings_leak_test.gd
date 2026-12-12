extends SceneTree
## Headless check that building a Settings page leaves nothing behind. Each
## setting changed in Settings builds its page again, so a control built and
## never added to the page (never freed either) piled up for as long as the
## app ran: the admin-only odds and tier ranges did, in the player build.
## Builds a critter's page and the World tab several times, in the player
## build and the admin build, and counts the nodes left with no parent.
## Run: godot --headless --path godot --script res://settings_leak_test.gd

const Settings := preload("res://settings.gd")
const Economy := preload("res://economy.gd")
const Pages := preload("res://gui/settings_pages.gd")
const Customs := preload("res://customs.gd")
const Palette := preload("res://gui/palette.gd")
const K := preload("res://gui/controls.gd")

const PAGES := ["critter", "world"]

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class StubMain extends Node:
	# What a critter's page and the World tab ask of main.gd.
	var settings: Node
	var economy: Node
	func desktop_ok() -> bool:
		return true
	func met_variant(_sp: String) -> String:
		return ""
	func preview_sound(_sp: String) -> void:
		pass


class StubWin extends Window:
	# What settings_pages.gd asks of settings_window.gd.
	var main = null
	var pages: RefCounted
	var selected_species := "kitten"
	var dark := false
	func rebuild(_keep := true) -> void:
		pass
	func go(_page: String) -> void:
		pass
	func confirm(_t: String, _b: String, _ok: String, _f: Callable) -> void:
		pass


func orphans() -> int:
	return int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))


func _init() -> void:
	Customs.dir = "user://test_settings_leak_custom"   # never the player's homemade critters
	K.c = Palette.colours(false)
	K.dark = false
	var main := StubMain.new()
	main.settings = Settings.new()
	main.settings.path = "user://test_settings_leak.json"
	main.economy = Economy.new()
	main.economy.save_path = "user://test_settings_leak_economy.json"   # never written: nothing here buys or earns
	main.economy.collection = {"kitten:common": {"first": 1, "count": 3}}
	var win := StubWin.new()
	win.main = main
	win.pages = Pages.new(win)

	for admin in [false, true]:
		main.settings.tuning = admin
		var build := "admin" if admin else "player"
		for page in PAGES:
			var before := orphans()
			for i in 4:
				var body := VBoxContainer.new()
				win.pages.build(page, body)
				check(body.get_child_count() > 0, "the %s page builds (%s build)" % [page, build])
				body.free()
			var left := orphans() - before
			check(left == 0, "building the %s page four times leaves no node behind in the %s build (%d left)" % [page, build, left])

	win.pages = null
	win.free()
	main.settings.free()
	main.economy.free()
	main.free()
	print("%d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
