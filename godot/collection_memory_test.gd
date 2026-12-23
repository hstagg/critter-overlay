extends SceneTree
## Closing Settings gives back what its page drew (settings_window.gd close,
## critter.gd trim_art).
##
## The Collection draws every critter at once, about 5 MB of art each, and a
## visitor not yet met in any of its colours. All of it was kept until the
## app quit, and the closed window kept its page too. On the test VM the
## game stood at 204 MB with Settings closed, 337 MB once the Collection had
## been opened and closed, and drew more at each opening (2026-12-23).
##   - closed, by the cross, the title bar's Close or Esc, the page is let go
##     and the art only it drew, and a critter on the desk keeps its own;
##   - opened and closed again, it holds no more than the first time;
##   - opened again, the page is scrolled where it stood.
## Headless, Godot's stand-in renderer keeps each texture's picture in
## ordinary memory, so the art is in the megabytes counted here.
## Run: godot --headless --path godot --script res://collection_memory_test.gd

const Settings := preload("res://settings.gd")
const Economy := preload("res://economy.gd")
const SettingsWindow := preload("res://gui/settings_window.gd")
const Pages := preload("res://gui/settings_pages.gd")
const Critter := preload("res://critters/critter.gd")
const CritterView := preload("res://gui/critter_view.gd")
const Species := preload("res://species.gd")
const Customs := preload("res://customs.gd")

const GROWN_MB := 1.0       # and what opening and closing it again may add

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class StubUpdater extends RefCounted:
	func version_name(v: String) -> String:
		return v


class StubMain extends Node:
	# What the window, its sidebar and the Collection ask of main.gd.
	const VERSION := "9.9.9"
	var settings: Node
	var economy: Node
	var updater := StubUpdater.new()
	var native = null
	var paused := false
	func admin_on() -> bool:
		return false
	func collection_counts() -> Array:
		return [8, 40]
	func status() -> Dictionary:
		return {"mode": "running", "focus_min": 12, "out": 1, "max_out": 8, "next_text": "", "next_progress": 0.4,
			"luck": 1.0, "desk": [], "species_out": []}


func mb() -> float:
	return OS.get_static_memory_usage() / 1048576.0


func frames(n := 4) -> void:
	for i in n:
		await process_frame


func open(w: Window) -> void:
	# As open() does, without its part with Windows.
	w.page = "collection"
	w.rebuild()
	w.show()
	await frames()


func _initialize() -> void:
	await process_frame
	Customs.dir = "user://test_collection_memory_custom"   # never the player's homemade critters
	var main := StubMain.new()
	main.settings = Settings.new()
	main.settings.path = "user://test_collection_memory.json"
	main.economy = Economy.new()
	main.economy.save_path = "user://test_collection_memory_economy.json"   # never written: nothing here earns
	var desk := CritterView.make("kitten", 120, 84)   # a kitten out on the desk, whatever Settings does
	root.add_child(desk)
	var w = SettingsWindow.new()
	w.main = main
	w.pages = Pages.new(w)
	root.add_child(w)

	# Once round first: icons and fonts are drawn once and kept, a few MB.
	await open(w)
	check(Critter._textures.size() >= Species.DATA.size(), "open, it draws every critter: %d sets of art for %d" % [Critter._textures.size(), Species.DATA.size()])
	var held := mb()
	w.close_requested.emit()
	# Looked at in the same instant, here and below: a page left for the end
	# of the frame still held its art when that was trimmed.
	var first := mb()
	check(held - first > 40.0, "closed, it gives back the art: %.1f MB of %.1f" % [held - first, held])
	check(Critter._textures.keys() == ["kitten"], "only the desk's kitten keeps its art: %s" % [Critter._textures.keys()])
	for i in 4:
		await open(w)
		w.close_requested.emit()
	check(mb() - first < GROWN_MB, "opened and closed four times more, it holds no more: %+.1f MB" % (mb() - first))

	# The title bar's Close and Esc let it go too.
	await open(w)
	for b in w.find_children("*", "Button", true, false).filter(func(x): return x.tooltip_text == "Close to tray"):
		b.pressed.emit()
	check(Critter._textures.keys() == ["kitten"], "so does the title bar's Close")
	await open(w)
	var esc := InputEventKey.new()
	esc.keycode = KEY_ESCAPE
	esc.pressed = true
	w._input(esc)
	check(Critter._textures.keys() == ["kitten"], "and Esc")

	# Opened again, it is where it stood.
	await open(w)
	w._scroll.scroll_vertical = 300
	check(w._scroll.scroll_vertical == 300, "the Collection scrolls")
	w.close_requested.emit()
	w.close_requested.emit()      # closed twice is closed once
	await frames()
	await open(w)
	check(w._scroll.scroll_vertical == 300, "opened again, it is scrolled where it stood: %d" % w._scroll.scroll_vertical)

	w.pages = null
	w.free()
	desk.free()
	main.settings.free()
	main.economy.free()
	main.free()
	print("%d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
