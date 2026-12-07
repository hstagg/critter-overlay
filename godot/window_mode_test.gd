extends SceneTree
## Headless checks that the app never changes the mode of a window that is
## showing (minimise, maximise, restore). Godot then writes the window's
## styles again without Windows' visible flag, and a borderless window is
## left as a dead grey box with no taskbar button: Settings after Minimise
## then Settings in the tray, and the Studio after Maximise, until the app
## was restarted (found 2026-12-06; ui.gd set_mode has the whole story).
## The window is hidden, given its mode and shown again instead.
##
## Windows' own part cannot be seen headless, so this checks the rule:
##   - UI.set_mode hides, sets the mode, and shows, in that order;
##   - Settings' and the Studio's Minimise go through it;
##   - the Studio's Maximise sets no mode: it moves and sizes the window to
##     the work area of the screen it is on (shown again in Windows' maximised
##     mode it came up on the main screen, whichever screen it had been
##     dragged to). On Windows such a window then counts as maximised by
##     itself and will not be moved or sized, so the way back hides it, makes
##     it an ordinary window and shows it;
##   - Settings' Maximise does the same, drawn bigger;
##   - no script sets a window's mode except on the line after hide().
## The settings tour (main.gd _tour) checks the real windows on a desktop.
## Run: godot --headless --path godot --script res://window_mode_test.gd

const UI := preload("res://gui/ui.gd")
const SettingsWindow := preload("res://gui/settings_window.gd")
const StudioWindow := preload("res://gui/studio/studio_window.gd")
const Palette := preload("res://gui/palette.gd")
const K := preload("res://gui/controls.gd")

var fails := 0
var checks := 0
var seen := []                 # [visible, mode] at each visibility change


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class FakeMain extends Node:
	var settings: Node = null
	var native = null


class SettingsOnSecondScreen extends "res://gui/settings_window.gd":
	const AREA := Rect2i(1920, 0, 1600, 860)
	func _work_area() -> Rect2i:
		return AREA


class OnSecondScreen extends "res://gui/studio/studio_window.gd":
	# A Studio dragged to a second screen, right of a 1920 px main one.
	const AREA := Rect2i(1920, 0, 1600, 860)
	func _work_area() -> Rect2i:
		return AREA


func watch(w: Window) -> void:
	seen.clear()
	if not w.visibility_changed.is_connected(_note.bind(w)):
		w.visibility_changed.connect(_note.bind(w))


func _note(w: Window) -> void:
	seen.append([w.visible, w.mode])


func scripts(dir: String) -> Array:
	var out := []
	for d in DirAccess.get_directories_at(dir):
		if not d.begins_with("."):
			out.append_array(scripts(dir.path_join(d)))
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".gd") and not f.ends_with("_test.gd"):
			out.append(dir.path_join(f))
	return out


func _initialize() -> void:
	await process_frame   # the root is in the tree from the first frame
	K.c = Palette.colours(false)   # as an opened window has: Maximise paints in its ground colour
	_set_mode()
	_settings()
	_studio()
	_no_bare_mode_changes()
	print("%d checks, %d failed" % [checks, fails])
	quit(1 if fails > 0 else 0)


func _set_mode() -> void:
	var w := Window.new()
	w.visible = false
	root.add_child(w)
	w.show()
	watch(w)
	UI.set_mode(w, Window.MODE_MINIMIZED)
	check(seen == [[false, Window.MODE_WINDOWED], [true, Window.MODE_MINIMIZED]],
		"a showing window is hidden before its mode changes and shown after: %s" % [seen])
	check(w.visible and w.mode == Window.MODE_MINIMIZED, "and ends showing, in the new mode")
	watch(w)
	UI.set_mode(w, Window.MODE_MINIMIZED)
	check(seen.is_empty(), "the mode it already has changes nothing")
	w.hide()
	watch(w)
	UI.set_mode(w, Window.MODE_WINDOWED)
	check(seen.is_empty() and not w.visible and w.mode == Window.MODE_WINDOWED, "a hidden window takes its mode and stays hidden")
	w.free()


func _settings() -> void:
	var main := FakeMain.new()
	var w: Window = SettingsOnSecondScreen.new()
	w.main = main
	root.add_child(w)
	w.show()
	watch(w)
	w.minimise()
	check(seen == [[false, Window.MODE_WINDOWED], [true, Window.MODE_MINIMIZED]],
		"Settings' Minimise hides it, minimises it and shows it: %s" % [seen])
	UI.set_mode(w, Window.MODE_WINDOWED)
	w.position = Vector2i(2000, 40)
	w.size = Vector2i(SettingsWindow.W, SettingsWindow.H)
	watch(w)
	w.toggle_maximise()
	check(seen.is_empty() and w.mode == Window.MODE_WINDOWED,
		"Settings' Maximise changes no mode and never hides the window: %s" % [seen])
	check(w.maximised() and Rect2i(w.position, w.size) == SettingsOnSecondScreen.AREA,
		"it fills the work area of the screen it is on: %s %s" % [w.position, w.size])
	watch(w)
	w.toggle_maximise()
	check(seen.is_empty() and not w.maximised() and w.position == Vector2i(2000, 40) and w.size == Vector2i(SettingsWindow.W, SettingsWindow.H),
		"and again puts it back where it stood, with no mode change: %s %s %s" % [seen, w.position, w.size])
	# On Windows the window that fills the work area reads as maximised and
	# will not be moved or sized: the way back is hide, mode, show
	# (UI.set_mode stands in for Windows here).
	w.toggle_maximise()
	UI.set_mode(w, Window.MODE_MAXIMIZED)
	watch(w)
	w.toggle_maximise()
	check(seen == [[false, Window.MODE_MAXIMIZED], [true, Window.MODE_WINDOWED]],
		"counted as maximised by Windows, Settings is hidden, made a window and shown: %s" % [seen])
	check(not w.maximised() and w.position == Vector2i(2000, 40) and w.size == Vector2i(SettingsWindow.W, SettingsWindow.H),
		"and is back where it stood: %s %s" % [w.position, w.size])
	var src := FileAccess.get_file_as_string("res://gui/settings_window.gd").replace("
", "
")
	var open_fn := src.get_slice("
func open(", 1).get_slice("
func ", 0)
	check(open_fn.contains("not (_maxed and visible and mode == Window.MODE_MAXIMIZED)"),
		"opened again while it shows maximised (the tray, a second launch), it stays maximised")
	w.free()
	main.free()


func _studio() -> void:
	var main := FakeMain.new()
	var w: Window = OnSecondScreen.new()
	w.main = main
	root.add_child(w)
	w.position = Vector2i(40, 30)
	w.size = Vector2i(900, 600)
	w.show()
	watch(w)
	w.minimise()
	check(seen == [[false, Window.MODE_WINDOWED], [true, Window.MODE_MINIMIZED]],
		"the Studio's Minimise hides it, minimises it and shows it: %s" % [seen])
	UI.set_mode(w, Window.MODE_WINDOWED)
	w.position = Vector2i(2100, 30)
	w.size = Vector2i(900, 600)
	watch(w)
	w.toggle_maximise()
	check(seen.is_empty() and w.mode == Window.MODE_WINDOWED,
		"the Studio's Maximise changes no mode and never hides the window: %s" % [seen])
	check(w.maximised() and Rect2i(w.position, w.size) == OnSecondScreen.AREA,
		"it fills the work area of the screen it is on: %s %s" % [w.position, w.size])
	watch(w)
	w.toggle_maximise()
	check(seen.is_empty() and not w.maximised(), "and again changes no mode either: %s" % [seen])
	check(w.position == Vector2i(2100, 30) and w.size == Vector2i(900, 600),
		"back where it stood before Maximise: %s %s" % [w.position, w.size])
	# Closed while it filled the screen, it opens as new.
	var src := FileAccess.get_file_as_string("res://gui/studio/studio_window.gd").replace("\r\n", "\n")
	var area := src.get_slice("\nfunc _work_area() -> Rect2i:", 1).get_slice("\nfunc ", 0)
	check(area.contains("window_get_current_screen(get_window_id())") and not area.contains("get_primary_screen"),
		"the work area is asked of the window's own screen, not the main one")
	# Closed while it filled the screen, it opens as new (headless has no
	# screen to place it on, so this is read from the source).
	var place := src.get_slice("
func _default_place() -> void:", 1).get_slice("
func ", 0)
	check(place.contains("_set_maxed(false)"), "placed as new, it no longer counts as maximised")
	# On Windows the window that fills the work area reads as maximised, and
	# coming back goes by hide, mode, show (UI.set_mode stands in for Windows).
	w.toggle_maximise()
	UI.set_mode(w, Window.MODE_MAXIMIZED)
	watch(w)
	w.toggle_maximise()
	check(seen == [[false, Window.MODE_MAXIMIZED], [true, Window.MODE_WINDOWED]],
		"counted as maximised by Windows, it is hidden, made a window and shown: %s" % [seen])
	check(not w.maximised() and w.position == Vector2i(2100, 30) and w.size == Vector2i(900, 600),
		"and is back where it stood: %s %s" % [w.position, w.size])
	# The resize grip is hidden while it fills the screen, and is back after:
	# also when the Studio was built while maximised and placed as new after
	# (opened again from the tray after Maximise, then Minimise).
	w.toggle_maximise()
	w.load_doc({})
	w.build()
	check(w._grip_c != null and not w._grip_c.visible, "built while maximised, the resize grip is hidden")
	w._set_maxed(false)
	check(w._grip_c.visible, "and placed as new after that, it has its grip again")
	w.free()
	main.free()


func _no_bare_mode_changes() -> void:
	# `mode = Window.MODE_...` anywhere but the line after hide() is the bug.
	# UI.set_mode is the one place that sets a mode it is handed.
	var re := RegEx.create_from_string("\\bmode\\s*=\\s*Window\\.MODE_")
	var found := 0
	for path in scripts("res://"):
		var lines := FileAccess.get_file_as_string(path).split("\n")
		var before := ""
		for i in lines.size():
			var line := lines[i].strip_edges()
			if line == "" or line.begins_with("#"):
				continue
			if re.search(line) != null:
				found += 1
				check(before.get_slice("#", 0).strip_edges() in ["hide()", "win.hide()"],
					"%s:%d sets a window's mode without hiding it first (use UI.set_mode): %s" % [path, i + 1, line])
			before = line
	check(found >= 2, "the scan reads the scripts (it found %d mode changes; Settings' and the Studio's open() each have one)" % found)
