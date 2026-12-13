extends SceneTree
## Settings and the Studio are never a black box for a frame: whenever one is
## shown, or sized, Windows is painting it in its own background colour, and
## black is back before anything else can happen.
##
## Windows paints a window that appears or grows with the game's default
## clear colour until the game's next frame. That colour is black at rest,
## because on a see-through window (every critter, every note) black adds
## nothing and shows as nothing (blank_frame_test.gd). An ordinary window
## painted black is a black box: Settings and the Studio were, each time one
## opened, was maximised or came back (six times in one settings tour on the
## test VM, 2026-12-07, a tenth of a second each on that machine). UI.painted
## changes the colour for just as long as the window is being shown or sized.
##
## Windows' own part cannot be seen headless, so this checks the rule:
##   - UI.painted paints in the colour it is given, opaque, and ends on
##     UI.UNDRAWN, which is black and is not exactly Color(0, 0, 0, 0)
##     (Godot ignores a change to that colour: ui.gd);
##   - each time Settings or the Studio becomes visible or changes size
##     (opening, Maximise, the way back, the way back once Windows counts it
##     as maximised, the Studio's resize grip), the colour then is its ground
##     colour, light or dark, and afterwards it is UI.UNDRAWN;
##   - neither script shows its window anywhere else;
##   - after every show, the game's own Minimise too, the native layer is
##     given the window's ground colour (UI.keep_painted), for when Windows
##     itself brings the window back onto the screen: its taskbar button.
## The release check's tour row watches the real screen for a black box, and
## its restore row brings Settings back as the taskbar does.
## Run: godot --headless --path godot --script res://first_frame_test.gd

const UI := preload("res://gui/ui.gd")
const Palette := preload("res://gui/palette.gd")
const K := preload("res://gui/controls.gd")

var fails := 0
var checks := 0
var seen := []                 # [what, the paint colour then] at each show and size change


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


class FakeMain extends Node:
	var settings: Node = null
	var native = null


class FakeNative extends RefCounted:
	var painted := []            # the colour of each paint_window call
	func paint_window(_hwnd: int, colour: Color) -> bool:
		painted.append(colour)
		return true
	func show_in_taskbar(_hwnd: int) -> bool:
		return true


class SettingsOnSecondScreen extends "res://gui/settings_window.gd":
	const AREA := Rect2i(1920, 0, 1600, 860)
	func _work_area() -> Rect2i:
		return AREA


class StudioOnSecondScreen extends "res://gui/studio/studio_window.gd":
	const AREA := Rect2i(1920, 0, 1600, 860)
	func _work_area() -> Rect2i:
		return AREA


func now() -> Color:
	return RenderingServer.get_default_clear_color()


func watch(w: Window) -> void:
	if not w.visibility_changed.is_connected(_note.bind(w, "visible")):
		w.visibility_changed.connect(_note.bind(w, "visible"))
		w.size_changed.connect(_note.bind(w, "size"))
	seen.clear()


func _note(w: Window, what: String) -> void:
	if what == "size" or w.visible:
		seen.append([what, now()])


func all_painted(fill: Color, what: String) -> bool:
	# Something was seen, of this kind, and every time the colour was `fill`.
	var of_kind := 0
	for s in seen:
		if s[1] != fill:
			return false
		if s[0] == what:
			of_kind += 1
	return of_kind > 0


func _initialize() -> void:
	await process_frame   # the root is in the tree from the first frame
	_painted()
	for dark in [false, true]:
		K.c = Palette.colours(dark)
		K.dark = dark
		_window(SettingsOnSecondScreen.new(), "Settings", dark)
		_window(StudioOnSecondScreen.new(), "the Studio", dark)
	_grip()
	_one_show()
	print("FIRST FRAME TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(1 if fails else 0)


func _painted() -> void:
	check(UI.UNDRAWN.r == 0.0 and UI.UNDRAWN.g == 0.0 and UI.UNDRAWN.b == 0.0, "the colour at rest has no red, green or blue to add to the screen")
	check(UI.UNDRAWN.to_argb32() != 0, "and is not exactly Color(0, 0, 0, 0), a change to which Godot ignores")
	var during := []
	UI.painted(Color(0.2, 0.4, 0.6, 0.0), func() -> void: during.append(now()))
	check(during == [Color(0.2, 0.4, 0.6, 1.0)], "UI.painted paints in the colour it is given, opaque, while the change is made: %s" % [during])
	check(now() == UI.UNDRAWN, "and ends on the colour at rest: %s" % now())
	UI.painted(Color(0, 0, 0, 0), func() -> void: during.append(now()))
	check(during[1].to_argb32() != 0, "even asked for clear black it never sets exactly Color(0, 0, 0, 0): %s" % during[1])


func _window(w: Window, name: String, dark: bool) -> void:
	var ground: Color = K.c.ground
	var theme := "dark" if dark else "light"
	w.main = FakeMain.new()
	var native := FakeNative.new()
	w.main.native = native
	root.add_child(w)
	w.position = Vector2i(2000, 40)
	watch(w)
	w._show()
	check(w.visible and all_painted(ground, "visible"), "%s (%s) is shown painted in its ground colour: %s" % [name, theme, seen])
	check(native.painted == [Color(ground, 1.0)], "and the native layer is given that colour, for when Windows brings the window back: %s" % [native.painted])
	UI.keep_painted(w, null, ground)                # no native layer: nothing to do, and no error
	UI.keep_painted(w, RefCounted.new(), ground)    # an older one without paint_window: the same
	check(native.painted.size() == 1, "nothing is asked of a native layer that is missing or older")
	check(now() == UI.UNDRAWN, "and the colour at rest is back straight after")
	var stood := Rect2i(w.position, w.size)
	watch(w)
	w.toggle_maximise()
	check(w.maximised() and all_painted(ground, "size"), "%s (%s) grows to fill its screen painted in its ground colour: %s" % [name, theme, seen])
	check(now() == UI.UNDRAWN, "and the colour at rest is back")
	watch(w)
	w.toggle_maximise()
	check(not w.maximised() and Rect2i(w.position, w.size) == stood and all_painted(ground, "size"), "and comes back painted the same: %s" % [seen])
	check(now() == UI.UNDRAWN, "and the colour at rest is back")
	# On Windows the window that fills the work area reads as maximised and
	# is hidden, made a window and shown again on the way back
	# (window_mode_test.gd; UI.set_mode stands in for Windows here).
	w.toggle_maximise()
	UI.set_mode(w, Window.MODE_MAXIMIZED)
	watch(w)
	w.toggle_maximise()
	check(w.visible and not w.maximised() and all_painted(ground, "visible"), "counted as maximised by Windows, %s (%s) is shown again painted in its ground colour: %s" % [name, theme, seen])
	check(now() == UI.UNDRAWN, "and the colour at rest is back")
	check(native.painted.size() == 2, "and the new Windows window that makes is given the colour too (%d times so far)" % native.painted.size())
	# Its own Minimise shows it again, minimised: a new Windows window, and
	# the one its taskbar button brings back.
	w.minimise()
	check(w.mode == Window.MODE_MINIMIZED and native.painted.size() == 3, "minimised by its own button, %s (%s) is given the colour again: mode %d, %d times" % [name, theme, w.mode, native.painted.size()])
	check(native.painted.all(func(c: Color) -> bool: return c == Color(ground, 1.0)), "always its ground colour, opaque: %s" % [native.painted])
	w.main.free()
	w.free()


func _grip() -> void:
	# The Studio's resize grip: each step of a drag.
	K.c = Palette.colours(false)
	K.dark = false
	var w := StudioOnSecondScreen.new()
	w.main = FakeMain.new()
	root.add_child(w)
	w._show()
	var g: Control = w._grip()
	w.add_child(g)
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	g.gui_input.emit(press)
	var before := w.size
	w._resize_size = before + Vector2i(40, 30)   # as if dragged 40 right, 30 down (the pointer does not move headless)
	watch(w)
	g.gui_input.emit(InputEventMouseMotion.new())
	check(w.size == before + Vector2i(40, 30) and all_painted(K.c.ground, "size"), "the Studio's resize grip sizes it painted in its ground colour: %s to %s, %s" % [before, w.size, seen])
	check(now() == UI.UNDRAWN, "and the colour at rest is back")
	w.main.free()
	w.free()


func _one_show() -> void:
	# A show() added anywhere else would be painted black. The one in each
	# script is inside _show(); toggle_maximise's is inside the change that
	# UI.painted makes.
	var shows := RegEx.create_from_string("(?m)^\\s*show\\(\\)")
	for path in ["res://gui/settings_window.gd", "res://gui/studio/studio_window.gd"]:
		var src := FileAccess.get_file_as_string(path).replace("\r\n", "\n")
		check(src.contains("\tUI.painted(K.c.ground, func() -> void:\n\t\tshow()\n\t\t_shown())\n"), "%s shows its window through UI.painted" % path)
		check(src.contains("func toggle_maximise() -> void:") and src.contains("\tUI.painted(K.c.ground, _toggle_maximise)\n"), "%s: Maximise is made through UI.painted" % path)
		var body := src.get_slice("\nfunc _toggle_maximise() -> void:\n", 1).get_slice("\n\n\nfunc ", 0)
		var outside := shows.search_all(src).size() - shows.search_all(body).size()
		check(outside == 1, "%s shows its window in one place besides Maximise's way back: %d" % [path, outside])
		# _shown() follows every show, and gives the native layer the colour;
		# so does the place the colours are set, for a theme changed while
		# the window is showing.
		check(src.contains("\tUI.keep_painted(self, main.native, K.c.ground)\n\t_framed = UI.frame(self, main.native)\n\tif not _taskbar_done"), "%s: _shown() gives the native layer the window's colour" % path)
		check(src.contains("\tif visible and main != null:\n\t\tUI.keep_painted(self, main.native, K.c.ground)"), "%s: and so does a change of colours while it shows" % path)
