extends Window
## The Settings window (design: "Critter Overlay v3 GUI" canvas, and
## design/ui-3.5 for where things live). Borderless, 1100 x 760, with its own
## title bar: a sidebar with the live status, the game's pages (NAV) and, at
## its foot, one row for Settings, which is one page with tabs (TABS). The
## page is on the right, scrolling.
##
## Every control writes straight to settings.gd; main.gd listens and applies
## the change. Closing the window keeps the critters running in the tray.
## The pages themselves are in settings_pages.gd.

const Palette := preload("res://gui/palette.gd")
const Economy := preload("res://economy.gd")
const Icons := preload("res://gui/icons.gd")
const UI := preload("res://gui/ui.gd")
const K := preload("res://gui/controls.gd")
const Pages := preload("res://gui/settings_pages.gd")
const CritterView := preload("res://gui/critter_view.gd")

const W := 1100
const H := 760
const SIDE_W := 232
const FACES := 4                   # critters pictured on the sidebar's card, at most
const FACE := 20                   # px, each of those pictures
const KEEP := 60.0                 # s closed before the page is let go (_let_go)
const NAV := [["home", "Home", "home"], ["collection", "Collection", "star"], ["book", "Behaviour Book", "book"],
	["my_critters", "Make your own", "plus"], ["shop", "Shop", "heart"]]
const TABS := Pages.TABS            # Settings' tabs; "settings" itself opens the one last shown

var main: Node                     # main.gd
var page := "home"
var tab := "focus"                 # the Settings tab last shown, where the sidebar's Settings row goes
var dark := false
var live := {}                     # labels and bars the once-a-second refresh updates
var pages: RefCounted
var selected_species := "kitten"
var focus_species := ""            # the Collection scrolls to this critter (from a toast)
var capturing := -1                # shortcut slot waiting for keys, or -1
var _scroll: ScrollContainer
var _body: VBoxContainer
var _side: Control
var _drag_from := Vector2i(-1, -1)
var _refresh_in := 0.0
var _faces_for := ""               # who the sidebar's faces were drawn for (settings_pages.gd desk_key)
var _taskbar_done := false
var _shop_stale := false           # berries changed while the Shop is showing: build it again
var _maxed := false                # filling its screen's work area, drawn bigger (toggle_maximise)
var _windowed := Rect2i()          # where it stood before Maximise
var _scale_was := 1.0              # and the scale it was drawn at
var _framed := false               # Windows moves, snaps, minimises and maximises it (ui.gd frame)
var _closed := 0.0                 # s since it was closed (minimised is not closed)


func _init() -> void:
	title = "Critter Overlay"
	borderless = true
	unresizable = true
	size = Vector2i(W, H)
	wrap_controls = false
	visible = false
	initial_position = Window.WINDOW_INITIAL_POSITION_ABSOLUTE
	close_requested.connect(hide)
	size_changed.connect(_fit)


func open(main_ref: Node, which := "", species := "") -> void:
	main = main_ref
	if which != "":
		page = _named(which)
	if species != "" and which != "book":
		selected_species = species
	focus_species = species if which == "collection" else ""
	if pages == null:
		pages = Pages.new(self)
	if which == "book":
		pages.book.turn_to(species)
	if not main.economy.berries_changed.is_connected(_on_berries):
		main.economy.berries_changed.connect(_on_berries)
	rebuild()
	# Minimised (its own button, the taskbar, or closed from the taskbar
	# while minimised): opened as new. Setting the mode on a window that is
	# showing leaves a dead grey box (ui.gd set_mode). Maximised and showing
	# (toggle_maximise), it stays as it is.
	if _framed and visible:
		# Windows brings it back as it was (maximised, or snapped to a side).
		if mode == Window.MODE_MINIMIZED:
			UI.command(self, main.native, UI.RESTORE)
	elif mode != Window.MODE_WINDOWED and not (_maxed and visible and mode == Window.MODE_MAXIMIZED):
		hide()
		mode = Window.MODE_WINDOWED
	if not visible:
		# Drawn at the display scale, or smaller if the screen is too small.
		var f := UI.fit(Vector2(W, H))
		content_scale_factor = f
		size = Vector2i(Vector2(W, H) * f)
		var usable := DisplayServer.screen_get_usable_rect(DisplayServer.get_primary_screen())
		position = usable.position + (usable.size - size) / 2
		_maxed = false
		_show()
	grab_focus()


func _show() -> void:
	# Windows paints the new window in the page's colour until its first
	# frame, not black (ui.gd painted). _shown() is inside: the first time,
	# the taskbar button hides the window and shows it again.
	UI.painted(K.c.ground, func() -> void:
		show()
		_shown())


func _shown() -> void:
	# After every show, which makes a new Windows window. Only one window
	# may wait for vsync (see host.gd); a second halves the frame rate of
	# every critter.
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED, get_window_id())
	# Brought back by Windows (its taskbar button), it is painted in the
	# page's colour until it is drawn, as when the game shows it (ui.gd).
	UI.keep_painted(self, main.native, K.c.ground)
	_framed = UI.frame(self, main.native)
	if not _taskbar_done and main.native != null:
		_taskbar_done = true
		main.native.show_in_taskbar(DisplayServer.window_get_native_handle(DisplayServer.WINDOW_HANDLE, get_window_id()))


func minimise() -> void:
	# To the taskbar: its button there brings it back, as does Settings in
	# the tray (open()). Framed, Windows does it, with its animation.
	if _framed and visible and UI.command(self, main.native, UI.MINIMISE):
		return
	UI.set_mode(self, Window.MODE_MINIMIZED)
	_shown()


func maximised() -> bool:
	return _maxed or (_framed and visible and mode == Window.MODE_MAXIMIZED)


func _fit() -> void:
	# Windows gave a framed window a new size (dragged to the top of a
	# screen or to a side, Maximise, back again): it is drawn at the scale
	# that fits, as max_scale says for a whole work area.
	if _framed and visible and mode != Window.MODE_MINIMIZED and size.x > 0 and size.y > 0:
		content_scale_factor = max_scale(Vector2(size))


func _work_area() -> Rect2i:
	# Of the screen the window is on now, which need not be the main one.
	return DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen(get_window_id()))


static func max_scale(area: Vector2) -> float:
	# The scale Settings is drawn at to fill a work area: its 1100 x 760
	# design grown until it is as wide or as tall as the area. Whatever is
	# left over the other way goes to the page (wider) or the lists (taller).
	return minf(area.x / W, area.y / H)


func toggle_maximise() -> void:
	# Fills the work area of the screen it is on with everything drawn
	# bigger, or goes back to where it stood. The room it gains, or the
	# window shown again, is painted in the page's colour until it is drawn
	# (ui.gd painted). Framed, Windows does both ways, with its animation,
	# and _fit() draws it at the new size.
	if _framed and visible:
		UI.command(self, main.native, UI.RESTORE if mode == Window.MODE_MAXIMIZED else UI.MAXIMISE)
		return
	UI.painted(K.c.ground, _toggle_maximise)


func _toggle_maximise() -> void:
	# Going up, the window is only moved and sized: no mode is set on a
	# showing window (ui.gd set_mode). A borderless window that fills the
	# work area then counts as maximised by itself (its mode reads
	# MODE_MAXIMIZED, and it stays healthy), and a maximised window will not
	# be moved or sized. So coming back it is hidden, made an ordinary
	# window, placed and shown again. Sized back while showing, it stayed
	# full size with the small picture in its corner (the settings tour on
	# the VM, 2026-12-06).
	if _maxed:
		_maxed = false
		var showing := visible
		if mode != Window.MODE_WINDOWED:
			hide()
			mode = Window.MODE_WINDOWED
		content_scale_factor = _scale_was
		position = _windowed.position
		size = _windowed.size
		if showing and not visible:
			show()
			_shown()
		return
	var area := _work_area()
	if area.size.x <= 0 or area.size.y <= 0:
		return
	_windowed = Rect2i(position, size)
	_scale_was = content_scale_factor
	_maxed = true
	content_scale_factor = max_scale(Vector2(area.size))
	position = area.position
	size = area.size


func go(which: String) -> void:
	page = _named(which)
	rebuild(false)


func _named(which: String) -> String:
	# The page a name opens: its own, but for "settings", which is whichever
	# of its tabs was last shown, and "critters", a page until 3.5.0: each
	# critter's card in the Collection opens what it held ("critter", for
	# selected_species).
	return tab if which == "settings" else ("collection" if which == "critters" else which)


static func is_tab(which: String) -> bool:
	return TABS.any(func(t): return t[0] == which)


static func berries_text(n: int) -> String:
	return "%s %s" % [_thousands(n), "berry" if n == 1 else "berries"]


static func _thousands(n: int) -> String:
	var t := str(n)
	var out := ""
	while t.length() > 3:
		out = "," + t.right(3) + out
		t = t.left(t.length() - 3)
	return t + out


func rebuild(keep_scroll := true) -> void:
	# The page is drawn again where it stood. The Shop is drawn again for
	# every berry (_on_berries), about twice a minute while you work, so:
	#   - its rail of things to buy, which scrolls by itself, keeps its place
	#     too while it shows the same things (settings_pages.gd _rail);
	#   - a question that is open (confirm, notice) stays open: "Buy the
	#     bed?" used to vanish when a berry arrived.
	var scroll_y := _scroll.scroll_vertical if keep_scroll and _scroll != null else 0
	var rail = live.get("shop_rail")
	var rail_y: int = rail.scroll_vertical if keep_scroll and is_instance_valid(rail) else 0
	var rail_of = live.get("shop_rail_of")
	for ch in get_children():
		if not ch is AcceptDialog:
			ch.queue_free()
	live.clear()
	if is_tab(page):
		tab = page
	dark = Palette.is_dark()
	K.c = Palette.colours(dark)
	K.dark = dark
	var c := K.c
	if visible and main != null:
		UI.keep_painted(self, main.native, K.c.ground)   # the theme may have changed

	var bg := Panel.new()
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.add_theme_stylebox_override("panel", K.box(c.ground, 0, c.div, 1))
	add_child(bg)
	var row := K.hbox(0)
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(row)
	_side = _sidebar()
	row.add_child(_side)

	var main_col := K.vbox(0)
	main_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(main_col)
	main_col.add_child(_titlebar())
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	# Never a bar across, but not "disabled": a scroller with that way
	# disabled is as wide as its page, so a page too wide made this whole
	# column wider than the window and pushed the title bar's Minimise and
	# Close buttons off its right edge (settings_fit_test.gd).
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	main_col.add_child(_scroll)
	_body = K.vbox(26)
	_body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var pad := K.margins(_body, 40, 0, 40, 40)
	pad.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(pad)
	pages.build(page, _body)
	if scroll_y > 0:
		_scroll.set_deferred("scroll_vertical", scroll_y)
	if rail_y > 0 and live.has("shop_rail") and live.get("shop_rail_of") == rail_of:
		live.shop_rail.set_deferred("scroll_vertical", rail_y)
	# Next frame, when the page just replaced has gone: the clothes textures
	# only it was drawing are let go (critter.gd trim_wear). The page just
	# built is drawing its own by then, so those stay.
	if is_inside_tree() and not get_tree().process_frame.is_connected(_trim_wear):
		get_tree().process_frame.connect(_trim_wear, CONNECT_ONE_SHOT)
	_refresh()


# --- Sidebar and title bar -------------------------------------------------------------

func _sidebar() -> Control:
	var c := K.c
	var p := PanelContainer.new()
	p.custom_minimum_size.x = SIDE_W
	var s := K.box(c.side, 0)
	s.set_content_margin_all(14)
	s.content_margin_top = 18
	p.add_theme_stylebox_override("panel", s)
	var v := K.vbox(18)
	p.add_child(v)

	# The kitten, the name, the version. Dragging here moves the window.
	var head := K.hbox(10)
	var avatar := PanelContainer.new()
	avatar.custom_minimum_size = Vector2(46, 46)
	avatar.add_theme_stylebox_override("panel", K.box(c.thing, 15, c.thing, 2))
	var face := UI.icon(Icons.tray("running", 36))
	avatar.add_child(face)
	head.add_child(avatar)
	var names := K.vbox(2)
	names.add_child(UI.label("Critter Overlay", 18, c.ink, 600, true))
	names.add_child(UI.label("Version %s%s" % [main.updater.version_name(main.VERSION), " · admin" if main.admin_on() else ""], 12, c.ink3, 600))
	head.add_child(names)
	_draggable(head)
	v.add_child(K.margins(head, 6, 2, 0, 0))

	# The live status.
	var st := PanelContainer.new()
	var ss := K.box(c.thing, 18, c.thing, 2)
	ss.content_margin_left = 14
	ss.content_margin_right = 14
	ss.content_margin_top = 12
	ss.content_margin_bottom = 12
	st.add_theme_stylebox_override("panel", ss)
	var sv := K.vbox(7)
	st.add_child(sv)
	var top := K.hbox(8)
	var dot := Panel.new()
	dot.custom_minimum_size = Vector2(10, 10)
	dot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(dot)
	live["dot"] = dot
	var mode_l := UI.label("", 14, c.ink, 800)
	mode_l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(mode_l)
	live["mode"] = mode_l
	live["focus"] = UI.label("", 12, c.ink2, 700)
	top.add_child(live["focus"])
	sv.add_child(top)
	# Who is out: their faces, then how many of how many.
	var out_row := K.hbox(6)
	live["faces"] = K.hbox(-6)
	out_row.add_child(live["faces"])
	live["out"] = UI.label("", 13, c.ink2, 400)
	live["out"].size_flags_vertical = Control.SIZE_SHRINK_CENTER
	out_row.add_child(live["out"])
	sv.add_child(out_row)
	_faces_for = "?"   # nobody's yet: the first _refresh draws them
	live["bar"] = UI.bar(0.0, c.track, c.accent, 8)
	sv.add_child(live["bar"])
	live["next"] = UI.label("", 12, c.ink2, 400)
	sv.add_child(live["next"])
	# What you have and when more comes. The berries were a bare number
	# beside Shop, and the next gift was only in the tray.
	sv.add_child(K.divider())
	var purse := K.hbox(6)
	purse.add_child(UI.icon(Icons.berry(16)))
	live["berries"] = UI.label(berries_text(main.economy.berries), 13, c.ink, 800)
	purse.add_child(live["berries"])
	sv.add_child(purse)
	live["gift"] = UI.label("", 12, c.ink2, 400)
	sv.add_child(live["gift"])
	v.add_child(st)

	# The game's pages, and room under them for more.
	var nav := K.vbox(3)
	for n in NAV:
		nav.add_child(_nav_button(n[0], n[1], n[2]))
	if main.admin_on():
		nav.add_child(_nav_button("admin", "Admin", "sliders"))
	for b in nav.get_children():
		b.custom_minimum_size.y = 40 if nav.get_child_count() < 6 else 33   # so that the sidebar is no taller than the window
	v.add_child(nav)

	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(spacer)
	# Settings stands apart, at the foot: where things are set, not the game.
	v.add_child(_nav_button("settings", "Settings", "sliders"))
	var spawn := K.button("Spawn now · %d berries" % Economy.SPAWN_PRICE, "bt", "sparkle", false, func(): main.spawn_now())
	v.add_child(spawn)
	var pause := K.button("Resume critters" if main.paused else "Pause and hide", "bt", "play" if main.paused else "pause", false, func():
		main.toggle_pause()
		rebuild())
	var keys := "+".join(main.settings.key_text(main.settings.value("system.pause_key")))
	if keys != "":   # before a call nobody remembers them: "I'd have clicked each one home"
		pause.tooltip_text = ("%s brings them back from any app." if main.paused else "%s does this from any app. No notes come either, until you resume.") % keys
	v.add_child(pause)
	return p


func _nav_button(key: String, label: String, icon: String) -> Button:
	var c := K.c
	var on := key == page or (key == "settings" and is_tab(page)) or (key == "collection" and page == "critter")
	var b := Button.new()
	b.text = label
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.icon = Icons.line(icon, 20, c.nav_sel_ink if on else c.ink2)
	b.add_theme_constant_override("h_separation", 12)
	b.custom_minimum_size.y = 44
	b.focus_mode = Control.FOCUS_ALL
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var n := K.box(c.nav_sel if on else Color.TRANSPARENT, 14, c.nav_sel if on else Color.TRANSPARENT, 2)   # the row you are on: a soft fill
	n.content_margin_left = 14
	n.content_margin_right = 14
	var hv := n.duplicate()
	if not on:
		hv.bg_color = c.nav_h
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", hv)
	b.add_theme_stylebox_override("pressed", n)
	b.add_theme_stylebox_override("focus", K.box(Color.TRANSPARENT, 14, c.acc_ink, 2))
	b.add_theme_font_override("font", UI.font(800))
	b.add_theme_font_size_override("font_size", 15)
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
		b.add_theme_color_override(k, c.nav_sel_ink if on else c.ink2)
	b.pressed.connect(pages.my.home if key == "my_critters" else go.bind(key))
	if key == "my_critters" and pages.my.count() > 0:
		# How many. With none yet it said New (A0), which "Make your own" has
		# no room for, and says by itself.
		var mc := UI.chip("%d" % pages.my.count(), c.ink, c.thing)
		mc.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_at_right(mc)
		b.add_child(mc)
	if key == "collection":
		# The found count, in Legendary's colours.
		var t := Palette.tier("legendary", dark)
		var chip := UI.chip("%d/%d" % main.collection_counts(), t.ink, t.tint)
		live.found = chip.get_child(0)   # kept up to date (_refresh)
		_at_right(chip)
		b.add_child(chip)
	return b


static func _at_right(chip: Control) -> void:
	# A count at the right of a sidebar row, 10 px in, whatever its width:
	# it grows leftwards from there. Placed by its size before it had one,
	# a short count ("1") stuck out past the row's fill.
	chip.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
	chip.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	chip.grow_vertical = Control.GROW_DIRECTION_BOTH
	chip.offset_left = -10
	chip.offset_right = -10
	chip.offset_top = 0
	chip.offset_bottom = 0


func scroll_to(c: Control) -> void:
	# Bring a control into view (after layout has placed it).
	await get_tree().process_frame
	await get_tree().process_frame
	if is_instance_valid(c) and is_instance_valid(_scroll):
		_scroll.ensure_control_visible(c)


func overflow() -> int:
	# How many px wider the page wants to be than its room: 0 when it fits.
	# Too wide, its right side is cut off (it once pushed the title bar's
	# buttons off the window instead). The settings tour asks every page.
	# Under one of the screen's own pixels is no fault: at most scales the
	# window is that much narrower than the design, as its size is whole.
	var over: float = _body.get_combined_minimum_size().x - (size.x / content_scale_factor - maxf(SIDE_W, _side.get_combined_minimum_size().x) - 80)
	return ceili(over) if over * content_scale_factor >= 1.0 else 0


func _titlebar() -> Control:
	var c := K.c
	var bar := K.hbox(2)
	bar.custom_minimum_size.y = 44
	var grip := Control.new()
	grip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grip.mouse_filter = Control.MOUSE_FILTER_STOP
	_draggable(grip)
	bar.add_child(grip)
	for w in [["min", "Minimise", minimise], ["max", "Maximise", toggle_maximise], ["close", "Close to tray", hide]]:
		var b := Button.new()
		b.icon = Icons.line(w[0], 18, c.ink2)
		b.tooltip_text = w[1]
		b.custom_minimum_size = Vector2(36, 32)
		b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.focus_mode = Control.FOCUS_ALL
		b.add_theme_stylebox_override("normal", K.box(Color.TRANSPARENT, 10))
		b.add_theme_stylebox_override("hover", K.box(c.track, 10))
		b.add_theme_stylebox_override("pressed", K.box(c.track, 10))
		b.add_theme_stylebox_override("focus", K.box(Color.TRANSPARENT, 10, c.acc_ink, 2))
		b.pressed.connect(w[2])
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		bar.add_child(b)
	bar.add_child(Control.new())
	return K.margins(bar, 0, 0, 8, 0)


func _draggable(node: Control) -> void:
	# The window moves when its title area is dragged. Framed, Windows moves
	# it (to the top of a screen fills it, to a side takes half, a maximised
	# one pulled down goes back), and two clicks maximise it or put it back.
	# Otherwise the game moves it.
	node.mouse_filter = Control.MOUSE_FILTER_STOP
	node.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed and _framed:
			if e.double_click:
				toggle_maximise()
			else:
				start_drag()
		elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			_drag_from = DisplayServer.mouse_get_position() - position if e.pressed else Vector2i(-1, -1)
		elif e is InputEventMouseMotion and _drag_from.x >= 0 and not _maxed:
			position = DisplayServer.mouse_get_position() - _drag_from)


func _let_go() -> void:
	# Closed for a while: the page goes, and the art nothing draws. The hidden
	# window kept every critter the Collection had drawn for as long as the
	# app ran (collection_memory_test.gd). open() builds the page again, but
	# has the art to draw again, about half a second, so not at once: closed
	# and opened again soon, it is as quick as ever. The Shop's page and My
	# critters' stay: they draw few, and would lose the place in the Shop's
	# list and the preview of a critter half made.
	if _body != null and not page in ["shop", "my_critters"]:
		for ch in _body.get_children():
			ch.free()   # now, not queued: queued, it still holds its art below
	load("res://critters/critter.gd").trim_art()
	_trim_wear()


func _trim_wear() -> void:
	load("res://critters/critter.gd").trim_wear()


# --- Live values ---------------------------------------------------------------------

func _on_berries(total: int) -> void:
	# Every change shows at once: the count on the sidebar's card, in place,
	# and the Shop, whose prices and buttons depend on what you have, is
	# built again.
	if not visible:
		return
	if live.has("berries") and is_instance_valid(live.berries):
		live.berries.text = berries_text(total)
	if page == "shop":
		_shop_stale = true


func _process(delta: float) -> void:
	var was := _closed
	_closed = 0.0 if visible else _closed + delta
	if was < KEEP and _closed >= KEEP:
		_let_go()
	if not visible or mode == Window.MODE_MINIMIZED:
		return
	if _shop_stale:
		_shop_stale = false   # once a frame at most, however many changes came
		if page == "shop":
			rebuild()
	if page == "book":
		pages.book.tend(delta)
	if live.has("admin_now") and is_instance_valid(live.admin_now):
		var now: String = main.admin.now_playing
		live.admin_now.text = "Now: " + now if now != "" else ""
	_refresh_in -= delta
	if _refresh_in <= 0.0:
		_refresh_in = 1.0
		_refresh()


func _refresh() -> void:
	# Once a second: the sidebar status and whatever the page shows live.
	if live.is_empty() or main == null:
		return
	var c := K.c
	var s: Dictionary = main.status()
	var colour: Color = Color(Palette.STATUS[s.mode])
	live.dot.add_theme_stylebox_override("panel", K.box(colour, 5, K.c.ok_ring if s.mode == "running" else Color.TRANSPARENT, 0))
	var running := "Timer" if main.settings.value("focus.mode") == "timer" else "Gathering"
	live.mode.text = {"running": running, "paused": "Paused", "napping": "Napping"}[s.mode]
	live.focus.text = _mins(s.focus_min)
	var who: String = Pages.desk_key(s)
	if who != _faces_for:
		_faces_for = who
		_faces(s.get("desk", []))
	live.out.text = ("%d of %d out" if live.faces.visible else "%d of %d critters out") % [s.out, s.max_out]
	live.bar.value = s.next_progress
	live.next.text = s.next_text
	if s.mode == "paused":   # "2 of 8 out" and "Next critter in 13 min", with everyone hidden and nobody coming
		if s.out > 0:
			live.out.text = "%d hiding" % s.out
		live.next.text = "Nobody new until you resume"
	var gift: String = s.get("gift_text", "")
	if gift != "" and s.mode == "paused":
		gift = "Your time still counts"   # "Next gift in 10 min": "is it coming or not?"
	live.gift.text = gift
	live.gift.visible = gift != ""   # every gift had: no line
	live.found.text = "%d/%d" % main.collection_counts()   # somebody new can walk in with the window open
	pages.refresh(live, s)


func _faces(desk: Array) -> void:
	# The critters out, on the sidebar's card on every page: a small still
	# of each as it is (its version, a visitor's own colour). Drawn again
	# only when who is out changes.
	var c := K.c
	for ch in live.faces.get_children():
		live.faces.remove_child(ch)
		ch.queue_free()
	for d in desk.slice(0, FACES):
		var ring := PanelContainer.new()
		ring.add_theme_stylebox_override("panel", K.box(c.well, FACE / 2 + 2, c.thing, 2))
		ring.add_child(CritterView.make(d.species, FACE, FACE, 0.23, "sit", false, -1, [], true, {}, d.get("variant", ""), d.get("version", "")))
		live.faces.add_child(ring)
	live.faces.visible = not desk.is_empty()


static func _mins(m: float) -> String:
	var whole := int(m)
	if whole < 60:
		return "%d min" % whole
	return "%d h %02d min" % [whole / 60, whole % 60]


# --- Shortcut capture ------------------------------------------------------------------

func capture(slot: int) -> void:
	capturing = slot
	rebuild()


func _input(e: InputEvent) -> void:
	if capturing < 0 and e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_ESCAPE:
		get_viewport().set_input_as_handled()
		if page == "book" and pages.book.escape():
			return   # it emptied "Find a page"
		hide()   # Esc closes Settings, as the cross does (the critters keep running)
		return
	if capturing < 0 or not (e is InputEventKey) or not e.pressed or e.echo:
		return
	var slot := capturing
	var key: int = e.keycode
	if key in [KEY_CTRL, KEY_SHIFT, KEY_ALT, KEY_META]:
		return   # wait for the key itself
	get_viewport().set_input_as_handled()
	capturing = -1
	if key == KEY_ESCAPE:
		rebuild()
		return
	if key in [KEY_BACKSPACE, KEY_DELETE] and slot == 1:
		main.set_shortcut(slot, {"mods": 0, "vk": 0})
		rebuild()
		return
	var vk := 0
	if key >= KEY_A and key <= KEY_Z:
		vk = key            # Godot's letter codes are the ASCII capitals, as are Windows'
	elif key >= KEY_0 and key <= KEY_9:
		vk = key
	elif key >= KEY_F1 and key <= KEY_F24:
		vk = 0x70 + (key - KEY_F1)
	var mods := (2 if e.ctrl_pressed else 0) | (1 if e.alt_pressed else 0) | (4 if e.shift_pressed else 0) | (8 if e.meta_pressed else 0)
	if vk == 0 or (mods == 0 and not (vk >= 0x70 and vk <= 0x87)):
		pages.shortcut_note = "Use a letter, number or F key, with Ctrl, Alt or Shift."
		rebuild()
		return
	main.set_shortcut(slot, {"mods": mods, "vk": vk})
	rebuild()


# --- Dialogs -------------------------------------------------------------------------

func confirm(title_text: String, body: String, ok_text: String, on_ok: Callable) -> void:
	var c := K.c
	var d := ConfirmationDialog.new()
	d.title = title_text
	d.dialog_text = body
	d.ok_button_text = ok_text
	d.cancel_button_text = "Cancel"
	d.dialog_autowrap = true
	d.min_size = Vector2i(420, 160)
	d.add_theme_stylebox_override("panel", K.box(c.surface, 0))
	d.confirmed.connect(on_ok)
	d.confirmed.connect(d.queue_free)
	d.canceled.connect(d.queue_free)
	add_child(d)
	d.popup_centered()


func notice(title_text: String, body: String) -> void:
	var c := K.c
	var d := AcceptDialog.new()
	d.title = title_text
	d.min_size = Vector2i(640, 460)
	d.add_theme_stylebox_override("panel", K.box(c.surface, 0))
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(600, 380)
	var l := UI.label(body, 13, c.ink_body, 400)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 580
	scroll.add_child(l)
	d.add_child(scroll)
	d.confirmed.connect(d.queue_free)
	d.canceled.connect(d.queue_free)
	add_child(d)
	d.popup_centered()
