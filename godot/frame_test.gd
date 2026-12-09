extends SceneTree
## Settings and the Studio behave as ordinary Windows windows.
##
## A borderless window, which is all Godot offers, is not one to Windows:
## dragged to the top of a screen it does not fill it, to a side it does not
## take half, and minimising it has no animation. The game did those by hand
## (hide, change, show), and it looked it (2026-12-08). The native layer now
## gives each window Windows' own frame with none of it drawn (ui.gd frame),
## and Windows does the moving, snapping, minimising and maximising.
##
## Windows' own part cannot be seen headless, so this checks what the game
## asks for:
##   - after every show the window is framed;
##   - Minimise and Maximise ask Windows, and never hide the window to do it;
##   - a size Windows gives Settings is drawn at the scale that fits;
##   - dragging the title area asks Windows to move the window;
##   - without the native layer, or with an older one, they work as before.
## The settings tour presses the real buttons on the real screen.
## Run: godot --headless --path godot --script res://frame_test.gd

const UI := preload("res://gui/ui.gd")
const Palette := preload("res://gui/palette.gd")
const K := preload("res://gui/controls.gd")
const SettingsWindow := preload("res://gui/settings_window.gd")
const StudioWindow := preload("res://gui/studio/studio_window.gd")

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class FakeMain extends Node:
	var settings: Node = null
	var native = null


class OldNative extends RefCounted:
	# The native layer before frame_window.
	var painted := 0
	func paint_window(_hwnd: int, _colour: Color) -> bool:
		painted += 1
		return true
	func show_in_taskbar(_hwnd: int) -> bool:
		return true


class FakeNative extends OldNative:
	var framed := 0
	var commands := []
	func frame_window(_hwnd: int) -> bool:
		framed += 1
		return true
	func window_command(_hwnd: int, what: int) -> bool:
		commands.append(what)
		return true


func _initialize() -> void:
	await process_frame
	K.c = Palette.colours(false)
	K.dark = false
	_window(SettingsWindow.new(), "Settings")
	_window(StudioWindow.new(), "the Studio")
	_old(SettingsWindow.new(), "Settings")
	_old(StudioWindow.new(), "the Studio")
	_fit()
	_source()
	print("FRAME TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)


func _window(w: Window, name: String) -> void:
	w.main = FakeMain.new()
	var native := FakeNative.new()
	w.main.native = native
	root.add_child(w)
	w._show()
	check(w.visible and native.framed == 1 and w._framed, "%s is framed when it is shown" % name)
	w.minimise()
	check(native.commands == [UI.MINIMISE], "%s: Minimise asks Windows: %s" % [name, native.commands])
	check(w.visible and native.painted == 1 and native.framed == 1, "and the window is not hidden and shown again to do it")
	w.toggle_maximise()
	check(native.commands == [UI.MINIMISE, UI.MAXIMISE], "%s: Maximise asks Windows: %s" % [name, native.commands])
	check(w.visible and native.painted == 1, "and the window is not hidden and shown again to do it")
	w.hide()
	w._show()
	check(native.framed == 2, "%s shown again is a new window, framed again" % name)
	w.hide()
	w.main.free()
	w.free()


func _old(w: Window, name: String) -> void:
	w.main = FakeMain.new()
	var native := OldNative.new()
	w.main.native = native
	root.add_child(w)
	w._show()
	check(w.visible and not w._framed, "%s with an older native layer is not framed" % name)
	w.minimise()
	check(native.painted == 2, "%s: Minimise then works as before (hidden, minimised, shown)" % name)
	w.hide()
	w.main.free()
	w.free()


func _fit() -> void:
	var w := SettingsWindow.new()
	w.main = FakeMain.new()
	w.main.native = FakeNative.new()
	root.add_child(w)
	w._show()
	check(w.size_changed.is_connected(w._fit), "Settings hears of a new size")
	w.size = Vector2i(550, 760)                      # snapped to half of a small screen
	w._fit()
	check(is_equal_approx(w.content_scale_factor, 0.5), "a size Windows gives Settings is drawn at the scale that fits: %.3f" % w.content_scale_factor)
	w.size = Vector2i(2200, 1000)
	w._fit()
	check(is_equal_approx(w.content_scale_factor, 1000.0 / 760.0), "wider than tall, the height decides: %.3f" % w.content_scale_factor)
	w._framed = false
	w.size = Vector2i(550, 760)
	w._fit()
	check(is_equal_approx(w.content_scale_factor, 1000.0 / 760.0), "not framed, the game sets the scale itself as before")
	w.hide()
	w.main.free()
	w.free()


func _source() -> void:
	for path in ["res://gui/settings_window.gd", "res://gui/studio/studio_window.gd"]:
		var src := FileAccess.get_file_as_string(path).replace("\r\n", "\n")
		check(src.contains("\t_framed = UI.frame(self, main.native)\n\tif not _taskbar_done"), "%s: _shown() frames the window after every show" % path)
		var drag := src.get_slice("\nfunc _draggable(node: Control) -> void:\n", 1).get_slice("\n\n\nfunc ", 0)
		check(drag.contains("e.pressed and _framed:") and drag.contains("start_drag()") and drag.contains("toggle_maximise()"),
			"%s: dragging its title area asks Windows to move it, two clicks maximise" % path)
