extends Node
## The tray icon and its panel (design: "Tray panel and icon" artboard).
##
## The icon sits in the Windows notification area and shows the state:
## working, paused (grey, a pause badge) or napping (closed eyes, a zz badge).
## A left or right click opens the panel just above it; a double click opens
## Settings. The panel is a small borderless popup window that closes when
## anything else is clicked, and follows Windows' light or dark mode.
##
## Opened from behind the taskbar's arrow it never has Windows' focus, though
## Godot says it does, so there is no focus to lose and it stayed up whatever
## you clicked. So while it is open it also watches whose window is in front:
## the arrow's flyout stays there while you read, and only a click elsewhere
## changes it (measured on the test VM, 2026-12-24).
##
## main.gd feeds it with update() and listens to the signals.

signal spawn_pressed
signal pause_pressed
signal collection_pressed
signal shop_pressed
signal settings_pressed
signal desktop_pressed
signal app_pressed           # a double click on the icon: the app's window, on Home (Settings opens the settings)
signal call_pressed          # creator mode: Settings > App > Creator
signal quit_pressed
signal clicked_away(at: Vector2i)   # a click on another of our windows closed the panel, and got no further

const UI := preload("res://gui/ui.gd")
const Palette := preload("res://gui/palette.gd")
const Icons := preload("res://gui/icons.gd")

const PANEL_W := 312
const MARGIN := 12             # px between the panel and the taskbar
const DOUBLE_CLICK_S := 0.35

var info := {
	"mode": "running",         # running | paused | napping
	"out": 0,                  # critters on screen
	"next": "",                # "Next critter in 9 min", while nobody is out
	"focus_min": 0.0,          # session focus time
	"gift_min": 0.0,           # minutes to the next gift, or -1 when none are left
	"gift_progress": 0.0,      # 0..1 for the bar
	"away_min": 0.0,
	"found": 0,
	"found_total": 48,
	"berries": 0,
	"rare_hour_until": "",      # "22:00" while Rare Hour is on
}

var native: RefCounted = null  # CritterNative, or null (main.gd)
var indicator: StatusIndicator
var panel: Window
var _last_click := -10.0
var _dark := false
var _card: PanelContainer      # the panel's one child; the build before it may be on its way out beside it
var _drawn_from := {}          # what the open panel was built from (_drawn)
var _gift_bar: ProgressBar     # its gift bar, moved where it stands
var _icon := Rect2i()          # where the icon was when the panel opened: it stays by that
var _gone := false             # Windows had no icon of the game's at the last look
var _front := 0                # the window in front since it opened, 0 before the first look
var _stale := false            # the icon needs its picture and tooltip again


func _ready() -> void:
	indicator = StatusIndicator.new()
	add_child(indicator)
	indicator.pressed.connect(_on_pressed)
	_refresh_icon()


func _keep_icon() -> void:
	# Explorer ending (a crash, some updates to Windows) takes every tray icon
	# with it. The new taskbar asks each app to put its own back, and Godot 4.7
	# doesn't hear it: the icon, the way into the app, stayed gone until the
	# next start. The native layer looks, and adds the one that is missing;
	# once it is there it gets its picture.
	if native == null or not native.has_method("keep_icon"):
		return
	var there: bool = native.keep_icon(DisplayServer.window_get_native_handle(DisplayServer.WINDOW_HANDLE, 0))
	if there and _gone:
		_stale = true
	_gone = not there


func update(new_info: Dictionary) -> void:
	_stale = _stale or new_info.get("mode", info.mode) != info.mode
	info.merge(new_info, true)
	# While Explorer hangs, whatever is said to the taskbar holds the game
	# still until it goes on, critters and all: the icon waits instead.
	if native == null or not native.has_method("taskbar_answers") or native.taskbar_answers():
		_keep_icon()
		if _stale:
			_refresh_icon()
		_stale = false
		if indicator.tooltip != _tooltip():
			indicator.tooltip = _tooltip()
	else:
		_stale = true   # the last thing said may not have been heard
	if panel != null and panel.visible:
		# main.gd sends this twice a second. The panel is built again only
		# when something it shows has changed: a button built again between
		# the press and the release of a click never hears the click.
		# Not while a mouse button is down either: a gift landing in the
		# middle of a click on Pause lost the click.
		if _drawn() != _drawn_from:
			if not _held():
				_build()
		elif is_instance_valid(_gift_bar):
			_gift_bar.value = info.gift_progress


func _process(_delta: float) -> void:
	if panel == null or not panel.visible or native == null or not native.has_method("front_window"):
		return
	var f: Dictionary = native.front_window()
	if f.is_empty() or f.id == _front:   # none: Windows is between two
		return
	if _front != 0 and not f.own:
		close()
	_front = f.id


func _held() -> bool:
	# A click on the panel is under way (on its own for tray_test.gd).
	return Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)


func covers() -> Rect2i:
	# The open panel's place on the screen: the notes stand beside it.
	return Rect2i(panel.position, panel.size) if panel != null and panel.visible else Rect2i()


func _drawn() -> Dictionary:
	# info as the panel shows it: times as their words (so a new minute
	# counts and a new second does not), without the gift bar's place, which
	# update() moves, and the version, which only the tooltip has.
	var d := info.duplicate()
	for k in ["focus_min", "gift_min", "away_min"]:
		d[k] = _mins(d[k]) if d[k] >= 0.0 else ""
	d.erase("gift_progress")
	d.erase("version")
	return d


func _tooltip() -> String:
	# With the version, so a tester can tell builds apart at a glance.
	var name := "Critter Overlay %s" % info.get("version", "")
	match info.mode:
		"paused":
			return "%s · paused" % name
		"napping":
			return "%s · napping" % name
	return "%s · %s" % [name, _out_text()]


func _out_text() -> String:
	# "0 critters out" said nothing a new player could use: with nobody out
	# it says when that changes.
	if info.out == 0 and info.next != "":
		return "Nobody out · %s" % (info.next[0].to_lower() + info.next.substr(1)).replace("next critter in", "next in")
	return "%d critter%s out" % [info.out, "" if info.out == 1 else "s"]


func _refresh_icon() -> void:
	# 32 px: Windows scales the notification icon for the display.
	indicator.icon = Icons.tray(info.mode, 32)
	indicator.tooltip = _tooltip()


func _on_pressed(_button: int, _pos: Vector2i) -> void:
	var now := Time.get_ticks_msec() / 1000.0
	if now - _last_click < DOUBLE_CLICK_S:
		_last_click = -10.0
		close()
		app_pressed.emit()
		return
	_last_click = now
	if panel != null and panel.visible:
		close()
	else:
		open()


# --- The panel ------------------------------------------------------------------

func open() -> void:
	_dark = Palette.is_dark()
	if panel == null:
		panel = Window.new()
		panel.borderless = true
		panel.transparent = true
		panel.transparent_bg = true
		panel.always_on_top = true
		panel.popup_window = true
		panel.unresizable = true
		panel.close_requested.connect(func():
			close()
			clicked_away.emit(DisplayServer.mouse_get_position()))
		panel.focus_exited.connect(close)
		add_child(panel)
	_icon = _icon_rect()
	_front = 0
	_build()
	panel.show()
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED, panel.get_window_id())   # one vsync'd window only
	_place()
	panel.grab_focus()


func close() -> void:
	if panel != null:
		panel.hide()


func _place() -> void:
	var f := UI.scale()   # the display scale
	panel.content_scale_factor = f
	var size := Vector2i(Vector2(PANEL_W + 8, int(_card.position.y + _card.get_combined_minimum_size().y) + 10) * f)
	panel.size = size
	panel.position = place(_icon, _usable(_icon), size)


func _icon_rect() -> Rect2i:
	# Where Windows has the icon now. This and _usable are on their own so
	# that tray_test.gd, with no taskbar, can say where things are.
	return Rect2i(indicator.get_rect())


func _usable(icon: Rect2i) -> Rect2i:
	var scr := DisplayServer.get_screen_from_rect(Rect2(icon)) if icon.size.x > 0 else DisplayServer.get_primary_screen()
	return DisplayServer.screen_get_usable_rect(scr)


static func place(icon: Rect2i, usable: Rect2i, size: Vector2i) -> Vector2i:
	# Where the panel goes: just above the taskbar, right-aligned to the
	# icon, kept on its screen. No size to the icon: Windows did not say
	# where it is, and the panel goes in the corner.
	#
	# Never over the icon. Behind the taskbar's arrow, where Windows 11 keeps
	# a new one, the icon is above the taskbar: the panel came up on top of
	# it with Quit under the pointer, and the second click of a double click
	# quit the app. There it stands above the icon instead, or to its left
	# when the screen is too short, or to its right where the icon is near
	# the left of the screen.
	#
	# The icon is where it was when the panel opened (_icon). Behind the arrow
	# its place is only true while the arrow's flyout is open: asked again for
	# each new berry, the panel jumped down when the flyout closed, and a
	# click meant for Quit landed on Settings.
	var pos := Vector2i(icon.end.x - size.x + 16, usable.end.y - size.y - MARGIN)
	if icon.size.x <= 0:
		pos.x = usable.end.x - size.x - MARGIN
	pos.x = clampi(pos.x, usable.position.x + MARGIN, usable.end.x - size.x - MARGIN)
	if Rect2i(pos, size).intersects(icon):
		var above := icon.position.y - size.y - MARGIN
		if above >= usable.position.y:
			pos.y = above
		else:
			pos.x = icon.position.x - size.x - MARGIN
			if pos.x < usable.position.x:
				pos.x = icon.end.x + MARGIN
	return pos


func _build() -> void:
	for c in panel.get_children():
		c.queue_free()
	_drawn_from = _drawn()
	_gift_bar = null
	var c := Palette.colours(_dark)

	var card := PanelContainer.new()
	card.position = Vector2(4, 2)
	card.custom_minimum_size.x = PANEL_W
	card.add_theme_stylebox_override("panel", _box(c.surface, 22, c.outline, 2, 12, Color(0.17, 0.13, 0.11, 0.35)))
	panel.add_child(card)
	_card = card

	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 10)
	card.add_child(col)

	# Header: the kitten, the name, the state.
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	var avatar := PanelContainer.new()
	avatar.custom_minimum_size = Vector2(46, 46)
	avatar.add_theme_stylebox_override("panel", _box(c.sp_kitten, 15, c.outline, 2, 3))
	var face := TextureRect.new()
	face.texture = Icons.tray("napping" if info.mode == "napping" else "running", 36)
	face.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	avatar.add_child(face)
	head.add_child(avatar)
	var titles := VBoxContainer.new()
	titles.add_theme_constant_override("separation", 2)
	titles.add_child(_label("Critter Overlay", 17, c.ink, 600, true))
	var status := HBoxContainer.new()
	status.add_theme_constant_override("separation", 6)
	var dot := Panel.new()
	dot.custom_minimum_size = Vector2(8, 8)
	dot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	dot.add_theme_stylebox_override("panel", _box(Color(Palette.STATUS[info.mode]), 4))
	status.add_child(dot)
	status.add_child(_label(_status_text(), 13, c.ink2, 700))
	titles.add_child(status)
	head.add_child(titles)
	col.add_child(head)

	# The box: focus and the next gift, or what is happening instead.
	var box := PanelContainer.new()
	box.add_theme_stylebox_override("panel", _box(c.ground, 14, Color.TRANSPARENT, 0, 10))
	var bc := VBoxContainer.new()
	bc.add_theme_constant_override("separation", 6)
	box.add_child(bc)
	match info.mode:
		"running":
			var row := HBoxContainer.new()
			var left := _label("At your desk %s" % _mins(info.focus_min), 13, c.ink, 800)
			left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(left)
			if info.gift_min >= 0.0:
				row.add_child(_label("Gift in %s" % _mins(info.gift_min), 13, c.ink2, 700))
			bc.add_child(row)
			_gift_bar = _bar(info.gift_progress, c)
			bc.add_child(_gift_bar)
			if info.rare_hour_until != "":
				var rh := HBoxContainer.new()
				rh.add_theme_constant_override("separation", 6)
				var moon := TextureRect.new()
				moon.texture = Icons.line("moon", 16, c.rh_ink)
				moon.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
				rh.add_child(moon)
				rh.add_child(_label("Rare Hour until %s" % info.rare_hour_until, 13, c.rh_ink, 800))
				bc.add_child(rh)
		"paused":
			bc.add_child(_wrap("Everyone stays hidden, notes too, until you resume. " + ("Your time still counts towards the next gift." if info.gift_min >= 0.0 else "Your time still counts."), 13, c.ink2))
		_:
			bc.add_child(_wrap("Away for %s. %s curled up asleep." % [_mins(info.away_min), _sleepers()], 13, c.ink2))
	# The berries, whatever else the box says: they used to show only when no
	# gift was counting down.
	var purse := HBoxContainer.new()
	purse.add_theme_constant_override("separation", 6)
	var berry := TextureRect.new()
	berry.texture = Icons.berry(16)
	berry.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	purse.add_child(berry)
	purse.add_child(_label("%d berries" % int(info.get("berries", 0)), 13, c.ink, 800))
	bc.add_child(purse)
	col.add_child(box)

	# The actions.
	var items := VBoxContainer.new()
	items.add_theme_constant_override("separation", 2)
	var hint: Control = _chip(str(info.get("pause_key", "")), c.ink2, c.raised, c.sec_line) if str(info.get("pause_key", "")) != "" else null
	# "30 berries" read as what you have, and "costs 30" as money: the word
	# and the berry together.
	var price := _chip("costs %d" % int(info.get("spawn_price", 0)), c.ink2, c.raised, c.sec_line, Icons.berry(14))
	var count := _chip("%d/%d" % [info.found, info.found_total], Palette.tier("legendary", _dark).ink, Palette.tier("legendary", _dark).tint, Color.TRANSPARENT)
	if info.mode == "paused":
		items.add_child(_item("play", "Resume critters", c, pause_pressed, hint, true))
		items.add_child(_item("sparkle", "Spawn and resume", c, spawn_pressed, price))   # main.gd spawn_now: it brings everyone back
	else:
		items.add_child(_item("sparkle", "Spawn a critter", c, spawn_pressed, price))
		items.add_child(_item("pause", "Pause and hide", c, pause_pressed, hint))
	if info.get("creator", false):
		items.add_child(_item("paw", "Call a critter", c, call_pressed))
	items.add_child(_item("star", "Collection", c, collection_pressed, count))
	items.add_child(_item("heart", "Shop", c, shop_pressed))   # the berries are counted above, and this is where they go
	if info.get("desktop_ok", false):
		# Always here, so critters kept behind your windows can be brought back.
		var on: bool = info.get("on_desktop", false)
		items.add_child(_item("monitor", "Stay behind windows", c, desktop_pressed,
			_chip("On" if on else "Off", c.ink if on else c.ink2, c.raised, c.sec_line)))
	items.add_child(_item("sliders", "Settings", c, settings_pressed))
	col.add_child(items)

	var sep := Panel.new()
	sep.custom_minimum_size = Vector2(0, 2)
	sep.add_theme_stylebox_override("panel", _box(c.div, 1))
	col.add_child(sep)
	col.add_child(_item("power", "Quit", c, quit_pressed, null, false, c.dng_ink))

	if panel.visible:
		_place.call_deferred()


func _status_text() -> String:
	match info.mode:
		"paused":
			return "Paused · critters are hiding"
		"napping":
			return "Napping · back when you are"
	return _out_text() if info.out == 0 and info.next != "" else "Gathering · %s" % _out_text()


func _sleepers() -> String:
	var n: int = info.out
	if n <= 0:
		return "Nobody is"
	var words := ["", "One critter is", "Two critters are", "Three critters are", "Four critters are",
		"Five critters are", "Six critters are", "Seven critters are", "Eight critters are"]
	return words[n] if n < words.size() else "%d critters are" % n


static func _mins(m: float) -> String:
	var whole := int(round(m))
	if whole < 60:
		return "%d min" % maxi(whole, 1) if m > 0.0 else "0 min"
	return "%d h %02d min" % [whole / 60, whole % 60]


# --- Building blocks --------------------------------------------------------------

static func _box(bg: Color, radius: int, border := Color.TRANSPARENT, bw := 0, pad := 0, shadow := Color.TRANSPARENT) -> StyleBoxFlat:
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


static func font(weight: int, display := false) -> Font:
	return UI.font(weight, display)   # the bundled fonts (ui.gd)


func _label(text: String, size: int, colour: Color, weight := 400, display := false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font(weight, display))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", colour)
	return l


func _wrap(text: String, size: int, colour: Color) -> Label:
	var l := _label(text, size, colour)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = PANEL_W - 48
	return l


func _bar(value: float, c: Dictionary) -> ProgressBar:
	var b := ProgressBar.new()
	b.show_percentage = false
	b.max_value = 1.0
	b.value = value
	b.custom_minimum_size.y = 7
	b.add_theme_stylebox_override("background", _box(c.track, 4))
	b.add_theme_stylebox_override("fill", _box(c.accent, 4))
	return b


func _chip(text: String, ink: Color, bg: Color, border: Color, icon: Texture2D = null) -> PanelContainer:
	var p := PanelContainer.new()
	var s := _box(bg, 8, border, 1 if border.a > 0.0 else 0)
	s.content_margin_left = 7
	s.content_margin_right = 7
	s.content_margin_top = 1
	s.content_margin_bottom = 1
	p.add_theme_stylebox_override("panel", s)
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := _label(text, 12, ink, 800)
	if icon == null:
		p.add_child(l)
		return p
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(l)
	var ic := TextureRect.new()
	ic.texture = icon
	ic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(ic)
	p.add_child(row)
	return p


func _item(icon: String, text: String, c: Dictionary, sig: Signal, right: Control = null, primary := false, colour := Color.TRANSPARENT) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(0, 42)
	b.focus_mode = Control.FOCUS_NONE
	var ink: Color = c.btn_ink if primary else (colour if colour.a > 0.0 else c.ink)
	var icon_ink: Color = c.btn_ink if primary else (colour if colour.a > 0.0 else c.acc_ink)
	if primary:
		var s := _box(c.btn, 12, c.btn_lip, 2)
		s.border_width_bottom = 4   # the chunky toy-button lip
		b.add_theme_stylebox_override("normal", s)
		b.add_theme_stylebox_override("hover", s)
		b.add_theme_stylebox_override("pressed", _box(c.btn_lip, 12, c.btn_lip, 2))
	else:
		b.add_theme_stylebox_override("normal", _box(Color.TRANSPARENT, 12))
		b.add_theme_stylebox_override("hover", _box(c.div, 12))
		b.add_theme_stylebox_override("pressed", _box(c.track, 12))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	row.offset_left = 12
	row.offset_right = -12
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var ic := TextureRect.new()
	ic.texture = Icons.line(icon, 20, icon_ink)
	ic.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(ic)
	var l := _label(text, 15, ink, 800)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(l)
	if right != null:
		row.add_child(right)
	b.add_child(row)
	b.pressed.connect(func():
		close()
		sig.emit())
	return b
