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
##   - Settings' and the Studio's buttons go through it;
##   - no script sets a window's mode except on the line after hide().
## The settings tour (main.gd _tour) checks the real windows on a desktop.
## Run: godot --headless --path godot --script res://window_mode_test.gd

const UI := preload("res://gui/ui.gd")
const SettingsWindow := preload("res://gui/settings_window.gd")
const StudioWindow := preload("res://gui/studio/studio_window.gd")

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
	var w: Window = SettingsWindow.new()
	w.main = main
	root.add_child(w)
	w.show()
	watch(w)
	w.minimise()
	check(seen == [[false, Window.MODE_WINDOWED], [true, Window.MODE_MINIMIZED]],
		"Settings' Minimise hides it, minimises it and shows it: %s" % [seen])
	w.free()
	main.free()


func _studio() -> void:
	var main := FakeMain.new()
	var w: Window = StudioWindow.new()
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
	w.position = Vector2i(40, 30)
	w.size = Vector2i(900, 600)
	watch(w)
	w.toggle_maximise()
	check(seen == [[false, Window.MODE_WINDOWED], [true, Window.MODE_MAXIMIZED]],
		"the Studio's Maximise hides it, maximises it and shows it: %s" % [seen])
	watch(w)
	w.toggle_maximise()
	check(seen == [[false, Window.MODE_MAXIMIZED], [true, Window.MODE_WINDOWED]],
		"and again hides it, makes it a window and shows it: %s" % [seen])
	check(w.position == Vector2i(40, 30) and w.size == Vector2i(900, 600),
		"back where it stood before Maximise: %s %s" % [w.position, w.size])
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
