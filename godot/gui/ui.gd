extends RefCounted
## Building blocks shared by the GUI windows: the design's rounded panels,
## its two typefaces, labels and chips.


static func a(name: String) -> String:
	# "a kitten", "an otter": the name with the article its first sound takes.
	# The first letter decides, but for the few beginnings that mislead it.
	var w := name.strip_edges().to_lower()
	var an := w.left(1) in "aeiou"
	for start in ["uni", "use", "usu", "ute", "eu", "one", "once"]:
		if w.begins_with(start):
			an = false
	for start in ["hour", "honest", "heir"]:
		if w.begins_with(start):
			an = true
	return ("an " if an else "a ") + name


static func scale() -> float:
	# The primary screen's display scale: Windows reports 96 dpi for 100%,
	# 144 for 150%. Critters and windows are drawn this much larger, so a
	# size setting looks the same on every screen.
	return scale_of(DisplayServer.get_primary_screen())


static func scale_of(screen: int) -> float:
	# One screen's display scale (the critters' screen may not be the main one).
	return clampf(DisplayServer.screen_get_dpi(screen) / 96.0, 1.0, 3.0)


static func fit(base: Vector2, room := 0.95) -> float:
	# The scale for a window this size: the display scale, smaller if that
	# would not fit the work area (a small or low-resolution screen).
	var u := Vector2(DisplayServer.screen_get_usable_rect(DisplayServer.get_primary_screen()).size)
	return minf(scale(), minf(u.x * room / base.x, u.y * room / base.y))


static func set_mode(win: Window, mode: Window.Mode) -> void:
	# Minimise, maximise or restore one of the app's own windows. `mode` is
	# never set on a window that is showing: Godot then writes the window's
	# styles again without Windows' visible flag, and a borderless window is
	# left on screen as a dead grey box, with no taskbar button, that takes
	# no clicks until the app is restarted (Settings after Minimise, the
	# Studio after Maximise; reproduced on the VM, 2026-12-06). A window
	# shown in a mode is healthy, and so is one Windows itself minimises or
	# restores (its taskbar button). So the window is hidden, given its mode
	# while hidden, and shown again. Showing makes a new Windows window: the
	# caller sets again what it keeps on one (its vsync).
	# window_mode_test.gd checks that nothing else sets a window's mode.
	if win.mode == mode:
		return
	var showing := win.visible
	if showing:
		win.hide()
	win.mode = mode
	if showing:
		win.show()


# What Windows paints a window with from the moment it appears, or grows,
# until the game has drawn it: Godot hands Windows the red, green and blue of
# the default clear colour (WM_ERASEBKGND in its display_server_windows.cpp).
# On a see-through window that is added to whatever is behind, so the colour
# at rest is black, which adds nothing (win_pool.gd has the measurements).
# Opaque black, and never Color(0, 0, 0, 0): Godot 4.7 makes its paint brush
# again only when the colour is not exactly that one, so a change to it
# leaves the colour painted last (blank_frame_test.gd holds project.godot to
# the same colour).
const UNDRAWN := Color(0, 0, 0, 1)


static func painted(fill: Color, change: Callable) -> void:
	# Show, size or move an ordinary window (Settings, the Studio) while
	# Windows paints it in `fill`, its own background. Painted black, the
	# window, or the room it gains, is a black box until the game's next
	# frame; in its own colour it is the window, a frame before what is on
	# it (every opening, Maximise and way back in the settings tour on the
	# test VM, 2026-12-07; the release check's tour row watches the screen).
	# All that `change` does is over before this returns: no critter's
	# window can come onto the screen in between and be painted this colour.
	# So `change` must not wait (await), and these are not nested.
	RenderingServer.set_default_clear_color(Color(fill, 1.0))
	change.call()
	RenderingServer.set_default_clear_color(UNDRAWN)


static func keep_painted(win: Window, native: RefCounted, fill: Color) -> void:
	# After every show of an ordinary window (Settings, the Studio), each of
	# which makes a new Windows window: from then on Windows paints that
	# window in `fill` whenever part of it comes onto the screen before the
	# game has drawn it. painted() covers what the game does to the window
	# itself. This covers what Windows does without the game: its taskbar
	# button bringing it back, Win+D, a snap. Brought back that way it was a
	# black box until the game's next frame (8 of 8 times with 30 critters
	# out, the test VM, 2026-12-07; the release check's restore row). The
	# native layer does it (paint_window in native/), for that one window, so
	# the critters' windows keep black. Without the native layer, or with an
	# older one, those moments stay black.
	if native != null and native.has_method("paint_window"):
		native.paint_window(DisplayServer.window_get_native_handle(DisplayServer.WINDOW_HANDLE, win.get_window_id()), Color(fill, 1.0))


const MINIMISE := 0
const MAXIMISE := 1
const RESTORE := 2


static var _left := {}   # the folder each kind of file window was last used in, by the place it starts from


static func start_in(fd: FileDialog, place: OS.SystemDir) -> void:
	# Where a file window opens: the player's own folder for that kind of file
	# (Pictures, Downloads), then wherever they last picked. Left alone it is
	# the app's own folder: nothing to pick there, and whatever was saved into
	# it would go when the app is uninstalled.
	var dir: String = _left.get(place, "")
	if dir == "" or not DirAccess.dir_exists_absolute(dir):
		dir = OS.get_system_dir(place)
	if dir != "":
		fd.current_dir = dir
	fd.file_selected.connect(func(p: String): _left[place] = p.get_base_dir())
	fd.dir_selected.connect(func(p: String): _left[place] = p)


static func handle(win: Window) -> int:
	return DisplayServer.window_get_native_handle(DisplayServer.WINDOW_HANDLE, win.get_window_id())


static func frame(win: Window, native: RefCounted) -> bool:
	# After every show of an ordinary window (Settings, the Studio), each of
	# which makes a new Windows window: the native layer gives it Windows'
	# own frame with none of it drawn (frame_window in native/). Windows then
	# treats it as any other window: dragged to the top of a screen it fills
	# it, to a side it takes half, pulled down from there it goes back, and
	# minimise, maximise and restore are animated. A borderless window, which
	# is all Godot offers, gets none of that, and the game doing it by hand
	# (hide, change, show: set_mode) looked it. The window says what it does
	# with a new size itself. False without the native layer or with an older
	# one: the window then works as it did.
	return native != null and native.has_method("frame_window") and native.frame_window(handle(win))


static func command(win: Window, native: RefCounted, what: int) -> bool:
	# Minimise, maximise or restore a framed window as its title bar buttons
	# would: Windows does it to the showing window, with its animation. (Not
	# Window.mode, which may not be set on a showing window: set_mode.)
	return native != null and native.has_method("window_command") and native.window_command(handle(win), what)


static func box(bg: Color, radius: int, border := Color.TRANSPARENT, bw := 0, pad := 0, shadow := Color.TRANSPARENT) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.set_corner_radius_all(radius)
	s.border_color = border
	s.set_border_width_all(bw)
	s.set_content_margin_all(pad)
	s.anti_aliasing = true
	if shadow.a > 0.0:
		s.shadow_color = shadow
		s.shadow_size = 1
		s.shadow_offset = Vector2(0, 4)
	return s


static var _fonts := {}


static func font(weight: int, display := false) -> Font:
	# The design's fonts, bundled in godot/fonts (SIL Open Font License):
	# Fredoka for headings, Nunito for text, at the weight asked for. Segoe UI
	# draws any character they lack.
	var key := "%s%d" % ["d" if display else "t", weight]
	if not _fonts.has(key):
		var segoe := SystemFont.new()
		segoe.font_names = PackedStringArray(["Segoe UI"])
		segoe.font_weight = weight
		var file: FontFile = load("res://fonts/Fredoka.ttf" if display else "res://fonts/Nunito.ttf")
		if file == null:
			push_warning("ui: a bundled font did not load; using Segoe UI")
			_fonts[key] = segoe
			return segoe
		if file.fallbacks.is_empty():
			file.fallbacks = [segoe]
		var v := FontVariation.new()
		v.base_font = file
		v.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): weight}
		_fonts[key] = v
	return _fonts[key]


static func label(text: String, size: int, colour: Color, weight := 400, display := false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font(weight, display))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", colour)
	return l


static func wrap(text: String, size: int, colour: Color, width: float) -> Label:
	var l := label(text, size, colour)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = width
	return l


static func chip(text: String, ink: Color, bg: Color, border := Color.TRANSPARENT, size := 12) -> PanelContainer:
	var p := PanelContainer.new()
	var s := box(bg, 8, border, 1 if border.a > 0.0 else 0)
	s.content_margin_left = 7
	s.content_margin_right = 7
	s.content_margin_top = 1
	s.content_margin_bottom = 1
	p.add_theme_stylebox_override("panel", s)
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(label(text, size, ink, 800))
	return p


static func bar(value: float, track: Color, fill: Color, height := 7) -> ProgressBar:
	var b := ProgressBar.new()
	b.show_percentage = false
	b.max_value = 1.0
	b.value = value
	b.custom_minimum_size.y = height
	b.add_theme_stylebox_override("background", box(track, height / 2))
	b.add_theme_stylebox_override("fill", box(fill, height / 2))
	return b


static func icon(tex: Texture2D) -> TextureRect:
	var r := TextureRect.new()
	r.texture = tex
	r.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r
