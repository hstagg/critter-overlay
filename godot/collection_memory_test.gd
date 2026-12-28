extends SceneTree
## Settings, closed for a minute, gives back what its page drew
## (settings_window.gd _let_go, critter.gd trim_art).
##
## The Collection draws every critter at once, about 5 MB of art each, and a
## visitor not yet met in any of its colours. All of it was kept until the
## app quit, and the closed window kept its page too. On the test VM the
## game stood at 204 MB with Settings closed, 337 MB once the Collection had
## been opened and closed, and drew more at each opening (2026-12-23).
##   - closed for a minute, the page is let go and the art only it drew, and a
##     critter on the desk keeps its own;
##   - closed for less, it is all still there, so opening it again is quick
##     (drawing it all again takes over half a second there);
##   - opened again and again, it never holds more than the first time;
##   - opened again, the page is scrolled where it stood;
##   - Godot's own drawing buffers are small (BUFFER_ITEMS).
## The critters drawn anew (critters/drawn.gd) keep files of pictures, cleaned up
## as the dragon's are: looked at last, by themselves, where they are here.
## The dragon's art is not a set like the others' but sheets of frames, with a
## clean-up of their own (dragon.gd sweep(), called by main.gd), so it is
## looked at beside them.
## Headless, Godot's stand-in renderer keeps each texture's picture in
## ordinary memory, so the art is in the megabytes counted here.
## Run: godot --headless --path godot --script res://collection_memory_test.gd

const Settings := preload("res://settings.gd")
const Economy := preload("res://economy.gd")
const SettingsWindow := preload("res://gui/settings_window.gd")
const Pages := preload("res://gui/settings_pages.gd")
const Critter := preload("res://critters/critter.gd")
const CritterView := preload("res://gui/critter_view.gd")
const DragonArt := preload("res://critters/dragon.gd")
const Species := preload("res://species.gd")
const Customs := preload("res://customs.gd")

const GROWN_MB := 1.0       # and what opening and closing it again may add
# project.godot's item_buffer_size. Godot draws through a ring of buffers, the
# next one for each window and each critter pictured in a page; while the next
# is still in use it adds another, and it never gives one back. At its default,
# 16384 items (2 MB each), Settings left 80 MB behind it once the Collection
# had been open on the test VM; at 4096, 40 MB (2026-12-24). Godot's own help
# says that what does not fit is left out. It is not: it goes on into another
# buffer (its _add_to_batch; every page was drawn whole at 128).
const BUFFER_ITEMS := 4096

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


func anew(w: Window) -> void:
	var Drawn = load("res://critters/drawn.gd")
	if not Drawn.have("kitten"):
		return
	w.hide()
	w._process(w.KEEP)
	Species.redraw(true)
	await open(w)
	var shapes := {}
	for k in Drawn._files:
		shapes[k.get_slice("/", 0)] = true
	check(shapes.size() >= Species.swapped.size(), "open, it draws every critter drawn anew: %s" % [shapes.keys()])
	var held := mb()
	var first := 0.0
	for i in 5:
		if i > 0:
			await open(w)
		w.hide()
		w._process(w.KEEP)
		Drawn.sweep(Drawn.now_s() + Drawn.RELEASE_AFTER)
		check(Drawn._files.is_empty() and Drawn._hangs.is_empty(), "closed for a while, their pictures go: %s" % [Drawn._files.keys()])
		if i == 0:
			first = mb()
			print("  their pictures: %.1f MB given back of %.1f" % [held - first, held])
	check(mb() - first < GROWN_MB, "opened and closed four times more, it holds no more of them: %+.1f MB" % (mb() - first))


func _initialize() -> void:
	await process_frame
	Species.redraw(false)      # the old drawings first: homemade critters are kept the same way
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
	var drew := Critter._textures.keys()
	check(Critter._textures.size() >= Species.DATA.size() - 1, "open, it draws every critter: %d sets of art for %d, the dragon's apart" % [Critter._textures.size(), Species.DATA.size()])
	var sheets := DragonArt.loaded()
	check(not sheets.is_empty(), "and the dragon")
	var held := mb()
	w.close_requested.emit()
	w._process(w.KEEP - 1.0)
	check(not w.visible and Critter._textures.keys() == drew, "just closed, it keeps the art")
	for i in 8:   # a visitor not yet met was drawn in another of its colours each time
		await open(w)
		w.close_requested.emit()
		w._process(w.KEEP - 1.0)
	check(Critter._textures.keys() == drew, "opened eight times more, it draws nothing new: %s" % [Critter._textures.keys().filter(func(k): return k not in drew)])
	check(DragonArt.loaded() == sheets, "nor another of the dragon's sheets: %s, not %s" % [DragonArt.loaded(), sheets])
	w._process(1.0)
	# Looked at in the same instant: a page left for the end of the frame
	# still held its art when that was trimmed.
	var first := mb()
	check(held - first > 40.0, "closed for a minute, it gives back the art: %.1f MB of %.1f" % [held - first, held])
	check(Critter._textures.keys() == ["kitten"], "only the desk's kitten keeps its art: %s" % [Critter._textures.keys()])
	DragonArt.sweep(DragonArt.now_s() + DragonArt.RELEASE_AFTER)
	check(DragonArt.loaded().is_empty(), "the dragon's sheets go when none has drawn them for a while: %s" % [DragonArt.loaded()])
	first = mb()
	for i in 4:
		await open(w)
		w.hide()
		w._process(w.KEEP)
		DragonArt.sweep(DragonArt.now_s() + DragonArt.RELEASE_AFTER)
	check(mb() - first < GROWN_MB, "opened and closed four times more, it holds no more: %+.1f MB" % (mb() - first))

	# Opened again, it is where it stood.
	await open(w)
	w._scroll.scroll_vertical = 300
	check(w._scroll.scroll_vertical == 300, "the Collection scrolls")
	w.hide()
	w._process(w.KEEP)
	w._process(w.KEEP)      # let go twice is let go once
	await frames()
	await open(w)
	check(w._scroll.scroll_vertical == 300, "opened again, it is scrolled where it stood: %d" % w._scroll.scroll_vertical)

	await anew(w)

	var items := int(ProjectSettings.get_setting("rendering/gl_compatibility/item_buffer_size"))
	check(items <= BUFFER_ITEMS, "the drawing buffers are small: %d items each" % items)

	w.pages = null
	w.free()
	desk.free()
	main.settings.free()
	main.economy.free()
	main.free()
	print("%d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)
