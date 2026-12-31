extends Node
## Rare-sighting toasts (design: "Rare sighting toasts" artboard).
##
## Bottom right of the main screen, 16 px in from the edge and 16 px above
## the taskbar. Up to three: the newest sits nearest the corner and older ones
## move up. Each stays six seconds, shown by the bar running down; hovering
## pauses it, for HOLD seconds at most: a toast that slides in under a pointer
## left resting in the corner would otherwise never go, and while any toast is
## up the app draws at full speed (main.gd _pace_frames). A toast never takes
## keyboard focus. Clicking one opens the Collection (an update note does what
## it says instead); the cross dismisses it.
##
## main.gd decides when to show one (and stays quiet while paused or while a
## full-screen app has the screen); this file only draws and stacks them.

signal open_collection(species: String)
signal open_page(id: String)      # a page of the Behaviour Book, "" for its cover

const Palette := preload("res://gui/palette.gd")
const Icons := preload("res://gui/icons.gd")
const UI := preload("res://gui/ui.gd")
const Species := preload("res://species.gd")
const WinPool := preload("res://win_pool.gd")
const Book := preload("res://book.gd")
const Stamp := preload("res://gui/stamp.gd")
const Collection := preload("res://gui/collection.gd")
const CritterView := preload("res://gui/critter_view.gd")

const W := 360
const EDGE := 16
const GAP := 12
const LIFE := 6.0
const HOLD := 20.0             # s the pointer on a toast keeps it up, at most
const MAX_SHOWN := 3
const SLIDE := 0.22            # s to slide in from the right
const LEGENDARY_EDGE := "#E3A72F"

var toasts := []               # Toast, oldest first
var pool := WinPool.new()      # their windows, used again (win_pool.gd)
var beside := Callable()       # the open tray panel's place, or no size (tray.gd covers)
var screen := Rect2i()         # stands in for the screen's usable part (first_minutes_test.gd has none)


func _ready() -> void:
	pool.keep = MAX_SHOWN
	add_child(pool)


class Floor extends Node:
	var floor_y := 0.0
	var left_x := -INF
	var right_x := INF
	func mouse_local() -> Vector2:
		return Vector2(-9999, -9999)


class Toast extends RefCounted:
	var win: Window
	var cross: Button
	var bar: ProgressBar
	var critter: Node2D
	var species := ""
	var click := Callable()      # an update note does this instead
	var on_close := Callable()   # and this when closed with the cross
	var left := LIFE
	var life := LIFE             # how long this one shows (an update note longer)
	var hovered := false
	var held := 0.0              # s the pointer has kept it up so far (HOLD)
	var age := 0.0
	var y := 0.0               # where it is heading
	var y_now := -1.0
	var right := 0             # its right edge on the screen (0: not placed yet)
	var aside := false         # beside the tray panel, not in the corner


func show_sighting(species: String, tier: String, kicker: String, title: String, sub: String, version := "", variant := "") -> void:
	# `version` and `variant`: the critter the note is about, as it is on the
	# desk (its Rare or Epic version, a Legendary visitor's colour). Without
	# them every note drew the Common one, and a visitor in a random colour.
	var dark := Palette.is_dark()
	var c := Palette.colours(dark)
	var tc := Palette.tier(tier, dark)
	var legendary := tier == "legendary"
	var edge: Color = Color(LEGENDARY_EDGE) if legendary else tc.fill

	var t := Toast.new()
	t.species = species
	var well := _portrait(t, species, tier, version, variant)

	var kick := UI.label(kicker.to_upper(), 12, tc.ink, 600, true)
	_build(t, c, c.surface, edge, 3 if legendary else 2, well, kick, title, sub, c.ink2, tc.tint)
	if legendary:
		for s in [[Vector2(6, 6), 16], [Vector2(62, 4), 11]]:
			var star := UI.icon(Icons.sparkle(s[1]))
			star.position = s[0]
			t.win.add_child(star)
	_push(t)


func _portrait(t: Toast, species: String, tier: String, version: String, variant: String) -> Control:
	# The critter a note is about, at home in its well, with its badge.
	var c := Palette.colours(Palette.is_dark())
	var tc := Palette.tier(tier, Palette.is_dark())
	var well := _well(tc.tint)
	# The critter itself, sitting in the well and idling.
	var view := SubViewportContainer.new()
	view.stretch = true
	view.size = Vector2(60, 60)
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var vp := SubViewport.new()
	vp.transparent_bg = true
	vp.size = Vector2i(60, 60)
	view.add_child(vp)
	var shrink := Node2D.new()     # the critter at 60% in a 60 px well, or smaller to fit it whole
	shrink.scale = Vector2(0.6, 0.6)
	vp.add_child(shrink)
	var floor := Floor.new()
	floor.floor_y = 60.0 / 0.6 - 4.0
	vp.add_child(floor)
	if Species.has(species):
		var k = Species.script_for(species, version).new()
		k.idles = Species.row(species)["idles"]
		k.version = version
		if variant != "" and k.has_method("set_variant"):
			k.set_variant(variant)
		shrink.add_child(k)
		k.setup(floor, 30.0 / 0.6, -1, "sit")
		k.mode_left = INF
		k.tick(1.0 / 30.0)
		# On a screen set to 150% the otter and the panda had no face in here,
		# and the rabbit no ears: they are as big as on the desk until fitted.
		CritterView.fit(k, shrink, floor, 60.0, 60.0)
		t.critter = k
	well.add_child(view)
	# The tier badge on the well's corner.
	var pip := PanelContainer.new()
	pip.add_theme_stylebox_override("panel", UI.box(c.surface, 12, Color.TRANSPARENT, 0, 2))
	pip.add_child(UI.icon(Icons.badge(tier, 20, tc.fill, c.badge_line)))
	pip.position = Vector2(42, 40)
	pip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	well.add_child(pip)
	return well


func show_pages(pages: Array, seen: Dictionary, better := []) -> void:
	# New in the Behaviour Book, or a better stamp in it (book_watch.gd).
	# Several at once are one note, about the best of them; the rest wait in
	# the book, marked New.
	var dark := Palette.is_dark()
	var c := Palette.colours(dark)
	var id := best_of(pages, seen)   # settled now: the book goes on filling in while the note is up
	var tier := Book.tier_of(int(seen[id].best))
	var tc := Palette.tier(tier, dark)
	var words := pages_text(pages, seen, better)
	var t := Toast.new()
	var well: Control
	var cast: Array = seen[id].get("cast", [])
	if cast.is_empty():
		well = Control.new()
		well.custom_minimum_size = Vector2(60, 60)
		well.mouse_filter = Control.MOUSE_FILTER_IGNORE
		well.add_child(Stamp.make(tier, "", 60))
	else:   # who did it says more than the stamp alone: its badge is on the corner
		var u := Book.unpack(str(cast[0]))
		well = _portrait(t, u[0], tier, u[1], u[2])
	t.click = func(): open_page.emit(id)
	_build(t, c, c.surface, tc.fill, 2, well, UI.label(words[0], 13, tc.ink, 600, true), words[1], words[2], c.ink2, tc.tint)
	_push(t)


static func best_of(pages: Array, seen: Dictionary) -> String:
	# The one with the best stamp, the first of them if several have it.
	var id: String = pages[0]
	for p in pages:
		if int(seen[p].best) > int(seen[id].best):
			id = p
	return id


static func pages_text(pages: Array, seen: Dictionary, better := []) -> Array:
	# [heading, title, line] for show_pages(). `better`: those of them seen
	# before, that have a better stamp now.
	var id := best_of(pages, seen)
	var who := who_text(seen[id].get("cast", []))
	if id in better and pages.size() == 1:
		return ["A better stamp in the book", Book.page(id).name, "Now %s%s. Click to see its page." % [Book.tier_of(int(seen[id].best)).capitalize(), ", thanks to " + who if who != "" else ""]]
	# The page's own words: they say what happened to somebody who has never opened the book, and its picture who it was.
	return ["New in the Behaviour Book", Book.page(id).name, ("%s %s" % [Book.page(id).line, "Click to see it." if pages.size() == 1 else "Click for this and %d more." % (pages.size() - 1)]).strip_edges()]


static func who_text(cast: Array) -> String:
	# "a kitten and a Snow rabbit", or "" if the save does not say.
	return " and ".join(cast.map(func(k):
		var u := Book.unpack(str(k))
		var tier := str(k).get_slice(":", 1) if ":" in str(k) else "common"
		var n: String = Collection.critter_name(u[0], tier, u[1])
		return UI.a(n.to_lower() if tier == "common" else n)))


func show_rare_hour(until: String, boost: float) -> void:
	var dark := Palette.is_dark()
	var c := Palette.colours(dark)
	var t := Toast.new()
	var well := _well(c.surface, c.outline)
	var moon := UI.icon(Icons.line("moon", 28, c.rh_ink))
	moon.size = Vector2(60, 60)
	well.add_child(moon)
	var how: String = {1.5: "half as likely again", 2.0: "twice as likely", 3.0: "three times as likely"}.get(boost, "%.1f times as likely" % boost)
	_build(t, c, c.rh_bg, c.rh_line, 2, well, UI.label("RARE HOUR", 12, c.rh_ink, 600, true),
		"Rare Hour has begun", "Rare and better are %s until %s." % [how, until], c.rh_text, Color.TRANSPARENT)
	_push(t)


func show_update(kicker: String, title: String, sub: String, click: Callable, on_close := Callable()) -> void:
	# About a new version: ready to install, out, installed, or not. Clicking
	# does click; main.gd uses on_close to not tell of that version again.
	var dark := Palette.is_dark()
	var c := Palette.colours(dark)
	var t := Toast.new()
	t.click = click
	t.on_close = on_close
	t.life = LIFE * 3.0
	t.left = t.life
	var well := _well(c.surface, c.outline)
	var ic := UI.icon(Icons.line("update", 28, c.acc_ink))
	ic.size = Vector2(60, 60)
	well.add_child(ic)
	_build(t, c, c.surface, c.accent, 2, well, UI.label(kicker.to_upper(), 12, c.acc_ink, 600, true),
		title, sub, c.ink2, c.track)
	_push(t)


func show_note(icon: Texture2D, kicker: String, title: String, sub: String, accent := "", click := Callable(), life := LIFE) -> void:
	# A plain note: gifts, welcome-backs, a completed Collection row.
	# Clicking does click (a gift opens the Shop), if there is one.
	var dark := Palette.is_dark()
	var c := Palette.colours(dark)
	var t := Toast.new()
	t.click = click
	t.life = life
	t.left = life
	var edge: Color = Color(accent) if accent != "" else c.accent
	var well := _well(c.surface, c.outline)
	var ic := UI.icon(icon)
	if icon != null and maxi(icon.get_width(), icon.get_height()) > 60:
		# A critter's own picture (the Studio's Saved note) is far bigger than
		# the ring, and covered the words: it fits inside.
		ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		ic.position = Vector2(7, 7)
		ic.size = Vector2(46, 46)
	else:
		ic.size = Vector2(60, 60)
	well.add_child(ic)
	_build(t, c, c.surface, edge, 2, well, UI.label(kicker.to_upper(), 12, c.acc_ink, 600, true), title, sub, c.ink2, c.track)
	_push(t)


func _well(bg: Color, border := Color.TRANSPARENT) -> Control:
	var well := Control.new()
	well.custom_minimum_size = Vector2(60, 60)
	well.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var disc := Panel.new()
	disc.size = Vector2(60, 60)
	disc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	disc.add_theme_stylebox_override("panel", UI.box(bg, 30, border, 2 if border.a > 0.0 else 0))
	well.add_child(disc)
	return well


func _build(t: Toast, c: Dictionary, bg: Color, edge: Color, bw: int, well: Control, kick: Label,
		title: String, sub: String, sub_ink: Color, track: Color) -> void:
	var win := pool.take()
	t.win = win

	var card := PanelContainer.new()
	card.custom_minimum_size.x = W
	card.add_theme_stylebox_override("panel", UI.box(bg, 20, edge, bw, 0, edge))
	card.mouse_filter = Control.MOUSE_FILTER_STOP
	card.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	card.mouse_entered.connect(func(): t.hovered = true)
	card.mouse_exited.connect(func(): t.hovered = false)
	card.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			_clicked(t))
	win.add_child(card)

	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 0)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_child(col)
	var pad := MarginContainer.new()
	pad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for m in [["left", 14], ["right", 12], ["top", 12], ["bottom", 12 if track.a == 0.0 else 8]]:
		pad.add_theme_constant_override("margin_" + m[0], m[1])
	col.add_child(pad)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pad.add_child(row)
	row.add_child(well)

	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", 1)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	words.add_child(kick)
	# Both go on to a second line: a long name ("A Calico kitten brought you
	# something") made the note wider than its window, and the close button
	# was off the edge of it.
	var room := W - 14 - 60 - 14 - 14 - 30 - 12
	var t1 := UI.wrap(title, 15, c.ink, room)
	t1.add_theme_font_override("font", UI.font(800))
	var s := UI.wrap(sub, 13, sub_ink, room)
	words.add_child(t1)
	words.add_child(s)
	for l in [kick, t1, s]:
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(words)

	var close := Button.new()
	t.cross = close
	close.flat = true
	close.focus_mode = Control.FOCUS_NONE
	close.icon = Icons.line("close", 16, c.ink2)
	close.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	close.custom_minimum_size = Vector2(30, 30)
	close.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	close.tooltip_text = "Dismiss"
	close.add_theme_stylebox_override("hover", UI.box(c.div, 15))
	close.add_theme_stylebox_override("pressed", UI.box(c.track, 15))
	close.pressed.connect(func():
		if t.on_close.is_valid():
			t.on_close.call()
		_dismiss(t))
	row.add_child(close)

	# The time left, running down. Inset and rounded, inside the card.
	if track.a > 0.0:
		var bar_pad := MarginContainer.new()
		bar_pad.mouse_filter = Control.MOUSE_FILTER_IGNORE
		for m in [["left", 14], ["right", 14], ["bottom", 10]]:
			bar_pad.add_theme_constant_override("margin_" + m[0], m[1])
		t.bar = UI.bar(1.0, track, edge, 4)
		t.bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		bar_pad.add_child(t.bar)
		col.add_child(bar_pad)

	var f := UI.scale()   # the display scale
	win.content_scale_factor = f
	win.size = Vector2i(Vector2(W, int(card.get_combined_minimum_size().y) + 6) * f)


func _push(t: Toast) -> void:
	toasts.append(t)
	while toasts.size() > MAX_SHOWN:
		_dismiss(toasts[0])
	_restack()
	t.y_now = t.y
	pool.put_out(t.win, WinPool.AWAY)   # without vsync: one vsync'd window only
	_place(t, 1.0)   # where it goes once drawn (win_pool.gd: no white flash)


func _usable() -> Rect2i:
	return screen if screen.has_area() else DisplayServer.screen_get_usable_rect(DisplayServer.get_primary_screen())


func _restack() -> void:
	# Newest nearest the corner; older ones above it.
	var usable := _usable()
	var y := float(usable.end.y - EDGE)
	for i in range(toasts.size() - 1, -1, -1):
		var t: Toast = toasts[i]
		y -= t.win.size.y
		t.y = y
		y -= GAP


func _place(t: Toast, slide: float) -> void:
	var usable := _usable()
	var w := t.win.size.x
	# Beside the tray panel when that is open, not over it: a gift covered
	# Quit and Settings, and took the click meant for them. It stays there
	# for its time, so it never moves back under the pointer.
	if t.right == 0:
		t.right = usable.end.x - EDGE
	if beside.is_valid():
		var panel: Rect2i = beside.call()
		if panel.size.x > 0 and Rect2i(t.right - w, int(t.y), w, t.win.size.y).intersects(panel) and panel.position.x - GAP - w > usable.position.x:
			t.right = panel.position.x - GAP
			t.aside = true
	var x := t.right - w + (0 if t.aside else int((1.0 - slide) * (w + EDGE)))
	pool.move(t.win, Vector2i(x, int(round(t.y_now))))


func clear() -> void:
	# A full-screen app has taken the screen, or the player has pressed Pause
	# and hide: nothing of the game stays on it.
	# Not closed by the player, so an update note is offered again later.
	for t in toasts.duplicate():
		_dismiss(t)


func _clicked(t: Toast) -> void:
	if t.click.is_valid():
		t.click.call()
	elif t.species != "":
		open_collection.emit(t.species)
	_dismiss(t)


func click_under(at: Vector2i) -> void:
	# The click that closes the tray panel reaches nobody else: Godot keeps it
	# when it closes a popup. So "Click here" on a gift standing beside the
	# open panel only shut the panel (test VM, 2026-12-24). main.gd passes the
	# click on, with where it was on the screen.
	for t in toasts.duplicate():
		if Rect2i(t.win.position, t.win.size).has_point(at):
			if t.cross.get_global_rect().has_point(Vector2(at - t.win.position) / t.win.content_scale_factor):
				t.cross.pressed.emit()
			else:
				_clicked(t)
			return


func _dismiss(t: Toast) -> void:
	if not t in toasts:
		return
	toasts.erase(t)
	pool.give_back(t.win)
	_restack()


func _process(delta: float) -> void:
	for t in toasts.duplicate():
		t.age += delta
		if t.hovered and t.held < HOLD:
			t.held += delta
		else:
			t.left -= delta
		if t.left <= 0.0:
			_dismiss(t)
			continue
		if t.bar != null:
			t.bar.value = t.left / t.life
		if t.critter != null and is_instance_valid(t.critter):
			t.critter.tick(delta)
		t.y_now = lerpf(t.y_now, t.y, minf(1.0, delta * 14.0))
		var s := clampf(t.age / SLIDE, 0.0, 1.0)
		_place(t, 1.0 - pow(1.0 - s, 3.0))
